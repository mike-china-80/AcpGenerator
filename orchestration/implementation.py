"""The git side of parallel implementation (`R-OG-23.3`, `R-OG-23.4`, `R-OG-24.8`).

:mod:`orchestration.parallel` decides what runs when; this module does the work of
one run of the schedule in the repository:

* each task works in its own worktree ``<store>/projects/<key>/worktrees/<run>/<task>``
  on its own sub-branch ``task/<id>/<task>``, created from the tip of the run's
  task branch (`R-OG-23.3`);
* the developer's work is committed on the sub-branch, and a commit whose diff
  names a console path (`R-OG-24.8`, :func:`parallel.denied_paths`) is refused
  before it can be merged;
* a finished task is merged into the task branch with ``--no-ff``, one merge at a
  time (`R-OG-23.4`); a conflict goes to the Project Lead through ``conflict_turn``,
  and its resolution is committed and recorded; a refused resolution aborts the
  merge and leaves the task branch clean;
* a merged task's worktree is removed; a failed one is kept for inspection
  (`R-OG-23.6`);
* the console's state of a target project lives under the console store, never in
  the target (`R-OG-24.2`); a merge whose diff names a console path is refused
  before it runs (`R-OG-24.8`).

The agent turns are supplied by the caller (``turn`` for a developer in a worktree,
``conflict_turn`` for the Project Lead in the task branch checkout), so the module
runs offline with stub turns and real scratch repositories.
"""

from pathlib import Path

from . import parallel, projects

#: The directory under a project's state directory that holds the task worktrees.
WORKTREE_DIRECTORY = "worktrees"


def worktree_path(store_directory, workspace, run_id, task_id):
    """``<store>/projects/<key>/worktrees/<run>/<task>`` (`R-OG-23.3`, `R-OG-24.2`)."""

    return projects.state_directory(store_directory, workspace) / WORKTREE_DIRECTORY / run_id / task_id


def sub_branch(run_id, task_id):
    """The sub-branch of a task: ``task/<run>/<task>`` (`R-OG-23.3`).

    The namespace is the run's id rather than its task branch: a git ref cannot be
    both ``task/v2.7.0`` and a directory ``task/v2.7.0/``, so a sub-branch nested
    under the task branch could never be created.
    """

    return f"task/{run_id}/{task_id}"


def _git(cwd, *args):
    from .delivery import default_git

    return default_git(cwd, *args, check=False)


def _ok(completed):
    return completed.returncode == 0


def _denied_in_diff(workspace, base, branch):
    """The console paths the sub-branch changes against ``base`` (`R-OG-24.8`), checked before a merge."""

    diff = _git(workspace, "diff", "--name-only", f"{base}...{branch}")
    if not _ok(diff):
        return []
    return parallel.denied_paths([line for line in diff.stdout.splitlines() if line.strip()])


def _commit_developer_work(path, task_id, base_branch):
    """Commit what the developer left in the worktree; refuse a console path.

    Returns ``(ok, message)``. Nothing is committed when a console path is changed,
    and the task then fails naming the path (`R-OG-24.8`).
    """

    _git(path, "add", "-A")
    staged = _git(path, "diff", "--cached", "--name-only")
    names = [line for line in staged.stdout.splitlines() if line.strip()]
    denied = parallel.denied_paths(names)
    if denied:
        _git(path, "reset", "-q")
        return False, f"the task changed {denied[0]}, which the console never merges"
    if not names:
        return True, "no change"
    committed = _git(path, "commit", "-q", "-m", f"Task {task_id}: implementation (orchestration console)")
    if not _ok(committed):
        return False, "the task's commit failed"
    return True, "committed"


def run_implementation(store, workspace, run, tasks, limit, turn, conflict_turn, log=print,
                       agent_kind=None):
    """Run the declared tasks of ``run`` and merge them; return ``(status, result)``.

    ``tasks`` is :func:`parallel.parse_tasks`'s list. ``turn(path, task, prompt)``
    runs the developer agent in ``path`` and returns ``(ok, text)``.
    ``conflict_turn(prompt)`` runs the Project Lead in the task branch checkout and
    returns ``(ok, text)``. The step passes when every task is merged; otherwise it
    fails and names every failed and blocked task (`R-OG-23.5`).
    """

    run_id = run["id"]
    workspace = Path(workspace)
    base = run["branch"] or ""
    if not base.startswith("task/"):
        return "failed", "The run has no task branch to implement on; no task was started."
    schedule = parallel.schedule(tasks)
    store_directory = store.directory
    merged_before = {row["task"] for row in store.tasks(run_id) if row["status"] == "merged"}
    for task in tasks:
        store.task_put(run_id, task.id,
                       worktree=worktree_path(store_directory, workspace, run_id, task.id)
                       .relative_to(store_directory).as_posix(),
                       branch=sub_branch(run_id, task.id), agent=agent_kind or kind_of(run))

    def run_task(task):
        path = worktree_path(store_directory, workspace, run_id, task.id)
        branch = sub_branch(run_id, task.id)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            _git(workspace, "worktree", "remove", "--force", str(path))
        added = _git(workspace, "worktree", "add", "-B", branch, str(path), base)
        if not _ok(added):
            return False, "the task worktree could not be created"
        ok, text = turn(path, task, _developer_prompt(task, base, _profile_hint(store, workspace)))
        if not ok and not (_only_missing_outcome(text) and _has_work(path, base)):
            return False, text or "the developer did not finish the task"
        if not ok:
            log(f"task {task.id}: no structured result, but the worktree holds work; "
                "the console's own checks decide")
        committed, message = _commit_developer_work(path, task.id, base)
        if not committed:
            return False, message
        return True, ""

    def merge(task):
        branch = sub_branch(run_id, task.id)
        denied = _denied_in_diff(workspace, base, branch)
        if denied:
            # Refused before the merge runs: the task fails naming the path (`R-OG-24.8`).
            return False, f"the task changed {denied[0]}, which the console never merges"
        merged = _git(workspace, "merge", "--no-ff", "-m",
                      f"Merge {branch}: task {task.id} (orchestration console)", branch)
        if _ok(merged):
            return _finish_merge(store_directory, workspace, run_id, task)
        conflicted = _git(workspace, "diff", "--name-only", "--diff-filter=U").stdout.split()
        ok, text = conflict_turn(_conflict_prompt(task, branch, conflicted))
        unresolved = _git(workspace, "diff", "--name-only", "--diff-filter=U").stdout.strip()
        if ok and not unresolved:
            _git(workspace, "add", "-A")
            if _ok(_git(workspace, "commit", "-q", "--no-edit")):
                _record_resolution(workspace, run_id, task, conflicted, text)
                return _finish_merge(store_directory, workspace, run_id, task)
        _git(workspace, "merge", "--abort")
        return False, "a conflict the Project Lead could not resolve; the merge was aborted"

    def observe(task_id, state, text):
        store.task_put(run_id, task_id, status=state, message=text or "")

    outcome = parallel.run_waves(
        schedule, limit, run_task, merge, done=merged_before, log=log, observe=observe,
    )
    if outcome.ok:
        return "passed", f"{len(schedule.tasks)} tasks merged into {base} (peak {outcome.peak} at once)."
    failed = outcome.names(parallel.FAILED)
    blocked = outcome.names(parallel.BLOCKED)
    parts = []
    if failed:
        parts.append("failed: " + "; ".join(
            f"{task_id} ({outcome.message[task_id] or 'no reason given'})" for task_id in failed))
    if blocked:
        parts.append("blocked: " + ", ".join(blocked))
    return "failed", "; ".join(parts) + "."


def full_suite_gate(store, workspace, run, jobs, log=print):
    """Run the full suite once on the integrated branch; return ``(status, text)`` (`R-OG-26.3`).

    The project's own ``tests/`` is run from its own checkout, sharded over ``jobs``
    (`R-OG-26.2`). A project without a ``tests/`` directory has nothing to gate. A red
    gate is recorded in the run's decisions file and fails the step only in ``prod``;
    in ``dev`` nothing blocks, so the failure is a recorded reservation
    (`agents/team_lead.md` rule 10).
    """

    from . import testrun

    tests = Path(workspace) / "tests"
    if not tests.is_dir():
        return "passed", "no tests directory in the project; the full-suite gate has nothing to run."
    phase = run["phase"] if "phase" in run.keys() and run["phase"] else "dev"
    try:
        status, merged = testrun.run(jobs, tests=tests, log=log, root=Path(workspace))
    except testrun.TestPlanError as exc:
        return "failed", f"the full-suite gate could not be planned: {exc}"
    if status == 0:
        return "passed", (f"the full suite ran once on the integrated branch: {merged['tests']} tests "
                          f"in {merged['shards']} shard(s).")
    failed = ", ".join(f"shard {index + 1}" for index in merged["failed"]) or "no shard report"
    text = f"the full suite is red on the integrated branch ({failed})"
    _record_gate(workspace, run["id"], f"{text}. Phase {phase}.")
    if phase == "prod":
        return "failed", text
    return "passed", f"{text}. Recorded as a reservation: nothing blocks in dev."


def _record_gate(workspace, run_id, text):
    """Append a gate result to the run's decisions file in the project (`R-OG-24.6`)."""

    decisions = Path(workspace) / "docs" / "tasks" / f"run-{run_id}-decisions.md"
    try:
        decisions.parent.mkdir(parents=True, exist_ok=True)
        with decisions.open("a", encoding="utf-8") as handle:
            handle.write(f"\n- **Full-suite gate.** {text}\n")
    except OSError:
        pass


def kind_of(run):
    """The agent the run's tasks are recorded with."""

    return run["kind"] if "kind" in run.keys() else None


def _finish_merge(store_directory, workspace, run_id, task):
    """A merged task's worktree is removed; a failed one is kept (`R-OG-23.6`)."""

    worktree = worktree_path(store_directory, workspace, run_id, task.id)
    if worktree.exists():
        _git(workspace, "worktree", "remove", "--force", str(worktree))
    return True, ""


def _record_resolution(workspace, run_id, task, files, text):
    """Record the Project Lead's resolution in the run's decisions file (`R-OG-23.4`)."""

    decisions = workspace / "docs" / "tasks" / f"run-{run_id}-decisions.md"
    try:
        decisions.parent.mkdir(parents=True, exist_ok=True)
        with decisions.open("a", encoding="utf-8") as handle:
            handle.write(
                f"\n- **Merge conflict resolved, task {task.id}.** Files: "
                f"{', '.join(files) or 'none listed'}. Resolution: {text or 'committed by the Project Lead'}.\n"
            )
    except OSError:
        pass


def _profile_hint(store, workspace):
    """Where the run's ``AGENTS.md`` and developer profile are read (`R-OG-24.4`)."""

    console = store.directory.parent
    project = None if Path(workspace).resolve() == console.resolve() else workspace
    profile, source = projects.role_profile(console, project, "developer")
    agents, agents_source = projects.profile_source(console, project, projects.CONSOLE_PROFILE_FILE)
    return (f"the developer profile {profile} ({source}) and AGENTS.md {agents} ({agents_source})")


OUTCOME_FORMAT = (
    'Your very last line MUST be exactly this, as JSON on one line: '
    'OUTCOME: {"ok": true, "summary": "<one sentence>"} '
    '(use "ok": false and say why when you could not finish). '
    'Example: OUTCOME: {"ok": true, "summary": "wrote docs/spec.md, acceptance checks pass"}. '
    "Plain text after OUTCOME: is not read."
)


def _only_missing_outcome(text):
    """True when the turn failed only because no structured OUTCOME came back."""
    return (text or "").rstrip().endswith("did not return a structured result.")


def _has_work(path, base):
    """True when the task worktree holds uncommitted changes or commits ahead of ``base``."""
    status = _git(path, "status", "--porcelain")
    if _ok(status) and (status.stdout or "").strip():
        return True
    ahead = _git(path, "rev-list", "--count", f"{base}..HEAD")
    return _ok(ahead) and (ahead.stdout or "0").strip() not in ("", "0")


def _developer_prompt(task, base, profile_hint="agents/developer.md"):
    return (
        f"Implement task {task.id} only, in this worktree. Follow {profile_hint} "
        f"from this worktree. Own exactly these files: {', '.join(task.files)}. Do not change any other "
        "file, and do not delegate further. Run the acceptance checks of this task in this worktree "
        f"before you report done. Your work is merged into {base} by the console; leave it uncommitted "
        "or committed on this branch, whichever is simpler. " + OUTCOME_FORMAT
    )


def _conflict_prompt(task, branch, files):
    return (
        f"A merge of {branch} (task {task.id}) into the task branch conflicts in: "
        f"{', '.join(files) or 'files not listed'}. As Project Lead, resolve the conflict in this checkout "
        "keeping both tasks' intent, stage the resolved files and say what you decided in one line, then "
        "do not commit; the console commits the resolution. " + OUTCOME_FORMAT
    )
