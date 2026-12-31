"""Parallel implementation: the task plan, its waves and one bounded run (`R-OG-23`).

The plan declares, per implementation task, an identifier, the tasks it depends
on and the files it owns, in one fenced ``acp-tasks`` JSON block of the run's plan
file (`docs/plans/run-<RUN_ID>-plan.md`, decision `D-1`):

    ```acp-tasks
    [{"id": "I1", "depends_on": [], "files": ["orchestration/x.py"]}]
    ```

This module holds the pure part of the engine, so it runs offline and is tested
with stub callables:

* :func:`parse_tasks` reads the block; a missing identifier, a dependency on an
  unknown task, a task without owned files, or a dependency cycle is refused with
  one ``Error:`` line naming the task (`R-OG-23.1`);
* :func:`validate_plan_coverage` checks that a plan with several increments
  declares how they run: one ``acp-tasks`` block covering each increment, or the
  shared serial file that forces serial work (`R-OG-81.2`);
* :func:`schedule` serializes two tasks whose owned files overlap, in plan order
  (`D-2`), and computes the **waves** of tasks with no unmet dependency
  (`R-OG-23.1`);
* :func:`parse_max_parallel` accepts an integer of at least 1 and refuses anything
  else before a run is created (`R-OG-23.2`);
* :func:`run_waves` runs each wave concurrently on a pool of at most ``limit``
  workers, merges each finished task one at a time through the caller's ``merge``
  (`R-OG-23.4`), blocks only the dependents of a failed task (`R-OG-23.5`), and
  skips the tasks already merged (`R-OG-23.6`).

The console's git work (worktrees, sub-branches, ``--no-ff`` merges, the Project
Lead's conflict hand-off) is supplied by the caller; see
``orchestration/__main__.py``.
"""

import concurrent.futures
import json
import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from .control import INTERRUPT

#: The fenced block the plan declares its tasks in.
TASKS_BLOCK_RE = re.compile(r"^```acp-tasks[ \t]*\n(.*?)\n```[ \t]*$", re.M | re.S)

#: The one literal example of the block (`R-OG-95.1`): every place a model is told to
#: write the block carries exactly this text, so the instructions cannot drift.
TASKS_BLOCK_EXAMPLE = (
    "```acp-tasks\n"
    "[\n"
    '  {"id": "T1", "depends_on": [], "files": ["src/a.py", "tests/test_a.py"]},\n'
    '  {"id": "T2", "depends_on": ["T1"], "files": ["docs/a.md"]}\n'
    "]\n"
    "```"
)

#: The sentence that says what the block is, shared by every prompt and profile.
TASKS_BLOCK_RULE = (
    "The acp-tasks block is a fenced JSON list, written exactly like this example "
    '(a bare list, or {"tasks": [ ... ]} with no other key):\n\n' + TASKS_BLOCK_EXAMPLE
)

#: The default number of developers working at once (`R-OG-23.2`).
DEFAULT_MAX_PARALLEL = 20

#: Statuses a task reports (`R-OG-23.6`).
QUEUED = "queued"
RUNNING = "running"
DONE = "done"
MERGED = "merged"
FAILED = "failed"
BLOCKED = "blocked"


class PlanError(ValueError):
    """A plan the engine refuses. The message is one ``Error:`` line."""


@dataclass(frozen=True)
class Task:
    """One declared implementation task."""

    id: str
    depends_on: tuple = ()
    files: tuple = ()
    index: int = 0


@dataclass
class Schedule:
    """The tasks, their waits (declared and serialized) and their waves."""

    tasks: dict
    waits: dict
    waves: list = field(default_factory=list)

    @property
    def order(self):
        return [task_id for wave in self.waves for task_id in wave]


def _text_list(value, name, task_id):
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise PlanError(f"task {task_id} has an invalid {name}: a list of non-empty strings is required.")
    return tuple(item.strip() for item in value)


def parse_tasks(plan_text):
    """The tasks of a plan, in declaration order; ``[]`` when it declares none.

    Raises :class:`PlanError` for a malformed block, a duplicate or missing
    identifier, an unknown dependency, or a task without owned files.
    """

    blocks = TASKS_BLOCK_RE.findall(plan_text or "")
    if not blocks:
        return []
    if len(blocks) > 1:
        raise PlanError("the plan declares its tasks in more than one acp-tasks block.")
    try:
        items = json.loads(blocks[0])
    except ValueError as exc:
        raise PlanError(f"the acp-tasks block is not valid JSON ({exc.msg}).") from exc
    if isinstance(items, dict) and set(items) == {"tasks"}:
        items = items["tasks"]  # the natural wrapper {"tasks": [...]} is the same list
    if not isinstance(items, list) or not items:
        raise PlanError(
            "the acp-tasks block must be a non-empty JSON list of task objects "
            '(a bare [ ... ], or {"tasks": [ ... ]} with no other key).'
        )
    tasks = {}
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise PlanError(f"acp-tasks entry {index + 1} is not an object.")
        task_id = item.get("id")
        if not isinstance(task_id, str) or not task_id.strip():
            raise PlanError(f"acp-tasks entry {index + 1} has no identifier.")
        task_id = task_id.strip()
        if task_id in tasks:
            raise PlanError(f"task {task_id} is declared twice.")
        depends = _text_list(item.get("depends_on", []), "depends_on", task_id)
        files = _text_list(item.get("files", []), "files", task_id) if item.get("files") is not None else ()
        if not files:
            raise PlanError(f"task {task_id} owns no files; every task declares its files.")
        tasks[task_id] = Task(task_id, depends, files, index)
    for task in tasks.values():
        for dependency in task.depends_on:
            if dependency not in tasks:
                raise PlanError(f"task {task.id} depends on {dependency}, which the plan does not declare.")
            if dependency == task.id:
                raise PlanError(f"task {task.id} depends on itself.")
    return list(tasks.values())


#: A task-style identifier of a prose increment (`L0`, `L1b`, `P1-plan-gate`): it
#: starts with a letter and carries a digit or a hyphen, which the structural
#: headings of a plan (`Context`, `Waves`, `Shared files ...`) never carry.
INCREMENT_ID_RE = r"[A-Za-z][A-Za-z0-9]*(?:[-.][A-Za-z0-9]+)*"

#: A heading whose first token is a task-style identifier (`### P1-plan-gate — ...`).
INCREMENT_HEADING_RE = re.compile(
    rf"^#{{1,6}}[ \t]+({INCREMENT_ID_RE})(?=[ \t—:.)\]]|$)", re.M)

#: A bold paragraph lead whose first token is a task-style identifier (`**L0. Spec and pins.**`).
INCREMENT_BOLD_RE = re.compile(rf"^\*\*({INCREMENT_ID_RE})[.:][^*\n]*\*\*", re.M)

#: The phrase that names a shared file (`shared file`, `shared serial file`).
SHARED_FILE_RE = re.compile(r"shared[ \t]+(?:serial[ \t]+)?files?", re.IGNORECASE)

#: A concrete file named near the phrase: a backticked token, a path, or a name with an extension.
FILE_TOKEN_RE = re.compile(r"`[^`\n]+`|[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]*|[A-Za-z0-9_-]+\.[A-Za-z0-9]+")

#: The words that negate a shared-file mention: `no shared file` names nothing.
NEGATED_SHARED_RE = re.compile(r"(?:^|\W)(?:no|not|without|neither|nor)\W*$", re.IGNORECASE)


def plan_increments(plan_text):
    """The task-style identifiers of the increments a plan declares in prose, in order.

    An increment is a heading or a bold paragraph lead whose first token is a
    task-style identifier: it starts with a letter and carries a digit
    (`L0`, `L1b`, `P1-plan-gate`), which the structural headings of a plan
    (`Context`, `Shared files that force serial work`, `Required-role gaps`) never
    carry. A hyphen alone is an ordinary compound word.
    """

    found = []
    for pattern in (INCREMENT_HEADING_RE, INCREMENT_BOLD_RE):
        for match in pattern.finditer(plan_text or ""):
            identifier = match.group(1)
            if not any(char.isdigit() for char in identifier):
                continue
            if identifier not in found:
                found.append(identifier)
    return found


def names_shared_serial_file(plan_text):
    """Whether the plan names a concrete shared file that forces serial work (`R-OG-81.2`).

    The phrase `shared file` or `shared serial file` must appear, and a concrete
    file (a backticked token, a path, or a name with an extension) must be named
    with it, on the same line or in the lines that follow up to the next heading.
    A negated mention (`no shared file`) names nothing.
    """

    text = plan_text or ""
    for match in SHARED_FILE_RE.finditer(text):
        before = text[max(0, match.start() - 12):match.start()]
        if NEGATED_SHARED_RE.search(before):
            continue
        window = text[match.start():match.start() + 600]
        heading = re.search(r"\n#{1,6} ", window)
        if heading:
            window = window[:heading.start()]
        if FILE_TOKEN_RE.search(window):
            return True
    return False


def unmerged_file_errors(tasks):
    """The `R-OG-90.1` errors: one ``Error:`` line per task file the console never merges.

    A declared task that owns a path :func:`denied_paths` denies (`R-OG-24.8`:
    ``orchestration/pins.py``, anything under ``orchestration/``, ``agents/``,
    ``AGENTS.md`` ...) can never land, because the merge refuses it with the same
    function (`R-OG-90.2`); the v2.9.7 run burned 17 retries on such a task. The
    line names the task and the file so the plan is corrected before approval.
    """

    errors = []
    for task in tasks or ():
        for path in denied_paths(task.files):
            errors.append(
                f"Error: task {task.id} owns {path}, a file the console never merges "
                "(R-OG-24.8, R-OG-90.1); give it to no declared task and land it outside the block."
            )
    return errors


def validate_plan_coverage(plan_text, tasks):
    """The `R-OG-81.2` coverage errors of a plan, one ``Error:`` line per problem.

    A plan that declares several increments in prose must say how they run: either
    one ``acp-tasks`` block whose declared tasks cover every increment, or the
    shared serial file that forces the increments to run one at a time. A plan
    with a single increment needs no declaration: it runs serially by nature.
    ``tasks`` is what :func:`parse_tasks` read from the plan; an empty list means
    the plan declares no block.

    Returns the list of ``Error:`` lines; an empty list means the plan passes.
    """

    errors = unmerged_file_errors(tasks)
    increments = plan_increments(plan_text)
    declared = {task.id for task in tasks or ()}
    if declared:
        for identifier in increments:
            if identifier not in declared:
                errors.append(
                    f"Error: increment {identifier} is declared in prose but not in the acp-tasks block."
                )
        return errors
    if len(increments) < 2 or names_shared_serial_file(plan_text):
        return errors
    errors.append(
        "Error: the plan declares several increments (" + ", ".join(increments) + ") in prose but "
        "neither an acp-tasks block nor a shared serial file; declare one acp-tasks block with id, "
        "depends_on and files for each task, or name the shared file that forces serial work."
    )
    return errors


def _prefix(path):
    """The part of an owned path that names its place: the text before any glob."""

    head = path.split("*", 1)[0].rstrip("/")
    return PurePosixPath(head).as_posix() if head else ""


def overlaps(first, second):
    """Whether two owned paths can name one file (`D-2`): a glob overlaps when its prefix does."""

    left, right = _prefix(first), _prefix(second)
    if not left or not right:
        return True
    return left == right or left.startswith(right + "/") or right.startswith(left + "/")


def schedule(tasks):
    """The schedule of ``tasks`` (from :func:`parse_tasks`): waits, waves, or :class:`PlanError`.

    A later task whose files overlap an earlier one's waits for it (`D-2`), so no
    two overlapping tasks ever share a wave. A cycle through declared or serialized
    waits is refused naming a task on it.
    """

    by_id = {task.id: task for task in tasks}
    waits = {task.id: set(task.depends_on) for task in tasks}
    ordered = sorted(tasks, key=lambda task: task.index)
    for position, later in enumerate(ordered):
        for earlier in ordered[:position]:
            if any(overlaps(a, b) for a in earlier.files for b in later.files):
                waits[later.id].add(earlier.id)
    level = {}
    remaining = {task_id: set(deps) for task_id, deps in waits.items()}
    while remaining:
        ready = sorted(
            (task_id for task_id, deps in remaining.items() if deps <= set(level)),
            key=lambda task_id: by_id[task_id].index,
        )
        if not ready:
            cyclic = sorted(remaining, key=lambda task_id: by_id[task_id].index)[0]
            raise PlanError(f"task {cyclic} is part of a dependency cycle.")
        for task_id in ready:
            level[task_id] = 1 + max((level[dep] for dep in waits[task_id]), default=-1)
            del remaining[task_id]
    depth = max(level.values()) + 1 if level else 0
    waves = [
        [task.id for task in ordered if level[task.id] == number]
        for number in range(depth)
    ]
    return Schedule(by_id, {key: sorted(value) for key, value in waits.items()}, waves)


def parse_max_parallel(value):
    """``value`` as a number of developers, at least 1; anything else is refused (`R-OG-23.2`).

    ``None`` means the default of :data:`DEFAULT_MAX_PARALLEL`. A boolean, a float
    or a text that is not a whole number is refused with one ``Error:`` line.
    """

    if value is None:
        return DEFAULT_MAX_PARALLEL
    if isinstance(value, bool):
        raise PlanError("--max-parallel must be an integer of at least 1.")
    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and re.fullmatch(r"\s*[+]?\d+\s*", value):
        number = int(value)
    else:
        raise PlanError(f"--max-parallel must be an integer of at least 1, not {value!r}.")
    if number < 1:
        raise PlanError(f"--max-parallel must be an integer of at least 1, not {number}.")
    return number


@dataclass
class Outcome:
    """What a run of the schedule ended with: per task, its status and its message."""

    status: dict
    message: dict
    peak: int = 0

    @property
    def ok(self):
        return all(status in (MERGED,) for status in self.status.values())

    def names(self, *statuses):
        return [task_id for task_id, status in self.status.items() if status in statuses]


def run_waves(plan, limit, run_task, merge, done=(), executor_factory=None, log=None, observe=None):
    """Run the schedule's waves; return an :class:`Outcome`.

    ``run_task(task)`` runs in a worker thread and returns ``(ok, message)``; it is
    the developer's work in the task's own worktree, checks included. ``merge(task)``
    runs in the coordinating thread, **one call at a time**, and returns
    ``(ok, message)``; a task is ``merged`` only after its merge succeeds.
    ``done`` names the tasks already merged by an earlier attempt, which are not run
    again (`R-OG-23.6`). A failed task blocks its dependents only; independent tasks
    carry on. ``peak`` records the most tasks that ran at once.
    """

    tasks = plan.tasks
    status = {task_id: MERGED for task_id in done if task_id in tasks}
    message = {task_id: "" for task_id in status}
    emit = log or (lambda text: None)
    # Every status change is reported from this thread, never from a worker: a
    # store connection belongs to the thread that opened it.
    watch = observe or (lambda task_id, state, text: None)
    factory = executor_factory or (lambda workers: concurrent.futures.ThreadPoolExecutor(max_workers=workers))
    running_now = {"count": 0, "peak": 0}

    def tracked(task):
        INTERRUPT.check()  # a queued task never starts after an interrupt (`R-OG-74.1`)
        running_now["count"] += 1
        running_now["peak"] = max(running_now["peak"], running_now["count"])
        try:
            return run_task(task)
        finally:
            running_now["count"] -= 1

    with factory(limit) as pool:
        for wave in plan.waves:
            INTERRUPT.check()
            pending = []
            for task_id in wave:
                if task_id in status:
                    continue
                blockers = [dep for dep in plan.waits[task_id] if status.get(dep) in (FAILED, BLOCKED)]
                if blockers:
                    status[task_id] = BLOCKED
                    message[task_id] = "blocked by " + ", ".join(sorted(blockers))
                    watch(task_id, BLOCKED, message[task_id])
                    emit(f"{task_id}: blocked by {', '.join(sorted(blockers))}")
                    continue
                pending.append(task_id)
            futures = {}
            for task_id in pending:
                status[task_id] = RUNNING
                watch(task_id, RUNNING, "")
                emit(f"{task_id}: running")
                futures[pool.submit(tracked, tasks[task_id])] = task_id
            for future in _completed(pool, futures):
                task_id = futures[future]
                try:
                    ok, text = future.result()
                except Exception as exc:  # a crashed task is a failed task, not a crashed run
                    ok, text = False, f"the task raised {type(exc).__name__}"
                if not ok:
                    status[task_id] = FAILED
                    message[task_id] = text
                    watch(task_id, FAILED, text)
                    emit(f"{task_id}: failed. {text}")
                    continue
                status[task_id] = DONE
                INTERRUPT.check()
                try:
                    merged, merge_text = merge(tasks[task_id])
                except Exception as exc:
                    merged, merge_text = False, f"the merge raised {type(exc).__name__}"
                if merged:
                    status[task_id] = MERGED
                    message[task_id] = ""
                    watch(task_id, MERGED, "")
                    emit(f"{task_id}: merged")
                else:
                    status[task_id] = FAILED
                    message[task_id] = merge_text
                    watch(task_id, FAILED, merge_text)
                    emit(f"{task_id}: failed. {merge_text}")
    for task_id in tasks:
        if task_id not in status:
            status[task_id] = BLOCKED
            message[task_id] = "not reached"
            watch(task_id, BLOCKED, message[task_id])
        message.setdefault(task_id, "")
    return Outcome(status=status, message=message, peak=running_now["peak"])


def _completed(pool, futures):
    """``as_completed``, cancelling the queued tasks when the wait is interrupted.

    The wait wakes by itself: a signal delivered to a worker thread, or on Windows,
    runs its handler only once the coordinating thread runs again.
    """

    pending = set(futures)
    try:
        while pending:
            done, pending = concurrent.futures.wait(
                pending, timeout=0.2, return_when=concurrent.futures.FIRST_COMPLETED)
            yield from done
    except KeyboardInterrupt:
        pool.shutdown(wait=False, cancel_futures=True)
        raise


#: Paths no developer may change in a target project (`R-OG-24.8`), as prefixes.
DENIED_PREFIXES = (
    "AGENTS.md", "CLAUDE.md", "agents/", ".claude/", ".acp-orchestrator/",
    "orchestration/", ".github/workflows/",
)


def denied_paths(paths):
    """The paths of ``paths`` the console never lets a merge or a commit carry (`R-OG-24.8`)."""

    found = []
    for path in paths:
        normal = str(path).replace("\\", "/")
        while normal.startswith("./"):
            normal = normal[2:]
        if any(normal == prefix.rstrip("/") or normal.startswith(prefix) for prefix in DENIED_PREFIXES):
            found.append(path)
    return found
