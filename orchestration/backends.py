"""Adapters for the Codex App Server and the Vibe ACP agent."""

import json
import os
import re
from pathlib import Path
from queue import Empty
import shutil
import subprocess
from time import monotonic, time as wall_time

from .acp import AcpClient, AcpTransport, refuse_interactive, client_environment
from . import control
from .parallel import TASKS_BLOCK_EXAMPLE, TASKS_BLOCK_RULE
from .agents import iter_processes
from .state import WorkflowError
from .transcripts import redact_text


AGENT_STEPS = ("plan", "plan-review", "approval", "implement", "review", "validate")

#: The agents this console can drive itself (`R-OG-20.2`, `R-OG-20.4`). A step that
#: names another one fails by name instead of being run by whichever backend happens
#: to be on PATH, and the served launch form offers exactly these.
AGENT_KINDS = ("vibe", "codex", "claude", "agy", "ollama")

#: The steps the launch form picks an agent and a model for (`R-OG-20.2`: plan,
#: plan-review, implement, review and validate). `approval` is not a step an agent
#: runs, so it is not picked for - derived here from the six, never restated.
LAUNCH_STEPS = tuple(step for step in AGENT_STEPS if step != "approval")

#: How each agent is told the model of a step (`R-OG-20.3`, `R-A-60`): a command-line flag, or
#: the request of its own protocol. A kind the table does not carry answers ``None`` - which
#: fails the step naming the model rather than running a different one (`R-OG-20.4`).
#:
#: Checked against the installed clients: claude 2.1.341 takes ``--model``; vibe-acp 3.2.9 and
#: codex app-server 0.177.4 exit on it, and take the model in the session or with the thread.
MODEL_ARGUMENT = {
    "claude": "--model",
    # Session only: the operator's saved default is not changed (vibe-acp 3.2.9).
    "vibe": "session/set_config_option",
    "codex": "thread/start",
    # `R-OG-61.2`: among the models the session lists.
    "agy": "session/set_model",
    # The local model is named in the configuration `OllamaAcp` writes.
    "ollama": "active_model",
}


def model_argument(kind, model):
    """The argv that runs ``model`` on ``kind``: ``()`` when the model is set over the
    protocol, ``None`` when this agent cannot be told or no model is named."""

    how = MODEL_ARGUMENT.get(kind)
    if how is None or not model:
        return None
    return (how, str(model)) if how.startswith("--") else ()


def model_selection_refusal(kind, model):
    """The sentence a step fails with when ``kind`` cannot be told to run ``model``."""

    return (
        f"The step's model {model} cannot be selected by the {kind} agent on this "
        "machine. No other model was used."
    )


def available_models(kind):
    """The models ``kind`` reports, or ``None`` when this build cannot ask.

    ``None`` is the honest answer on this host: enumerating an agent's catalogue is
    the installed CLI's own command, and no provider CLI has been run here
    (`RS-265`, `BLK-PROVIDER-CLI`). ``None`` therefore means *not measured* and
    never *nothing available*, so an unmeasured console refuses no choice - while a
    console that does know the list fails a model the list no longer carries
    (`R-OG-20.4`), which is the limb :func:`select_model` implements.
    """

    return None


#: One agent's measured catalogue under the console root (`R-OG-20.5`, `S1-53`):
#: `{version, kind, read_at, source, models, reason}`, owner-only. The layout is
#: stated here once because two tiers read it - the write service that measures it
#: and the console that refuses a model against it - and only one may write it.
CATALOGUE_DIRECTORY = "catalogue"
CATALOGUE_VERSION = 1

#: The agents whose catalogue this build may measure and store (`R-OG-20.5`): those the
#: console drives, plus the clients "Test" reads that have no agent here (`R-OG-78.1`). A **closed set** either way: the kind
#: arrives as a URL segment, so it is matched against this tuple and never
#: interpolated into a file name (`R-A-62`, `F10`).
CATALOGUE_KINDS = AGENT_KINDS + ("opencode", "qwen", "kimi")


def catalogue_path(root, kind):
    """Where one agent's measured catalogue lives (`R-OG-20.5`).

    `R-A-62`: the kind is one of :data:`CATALOGUE_KINDS`, checked **before** it
    becomes a file name. The kind arrives as a URL segment, so it is a caller's
    operand and not a literal of this build: a `..\\..\\x` kind names nothing
    rather than reading and parsing JSON outside `<root>/catalogue/` (`F10`).
    """

    if kind not in CATALOGUE_KINDS:
        raise ValueError(f"Unknown agent {kind!r}.")
    return Path(root) / CATALOGUE_DIRECTORY / f"{kind}.json"


def read_catalogue(root, kind):
    """One stored catalogue of this build, or ``None`` when there is none."""

    try:
        payload = json.loads(catalogue_path(root, kind).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or payload.get("version") != CATALOGUE_VERSION:
        return None
    if not isinstance(payload.get("models"), list):
        return None
    return payload


def catalogue_models(root, kind):
    """The model names one agent's catalogue carries, or ``None`` when unmeasured.

    ``None`` and ``[]`` are different answers: *not measured* refuses no choice,
    while a measured empty list is "this agent lists nothing".
    """

    payload = read_catalogue(root, kind)
    if payload is None:
        return None
    return [str(model) for model in payload["models"]]


def select_model(kind, model, available=None):
    """``(argv, refusal)`` for one step's model on one agent, exactly one non-``None``.

    The order is the clause's (`R-OG-20.4`): a step that names a model this agent
    cannot be told to run fails by name, and so does one the agent no longer
    lists. A step that names no model keeps the agent's own default, which is not
    a substitution because nothing was chosen.
    """

    if not model:
        return None, None
    argv = model_argument(kind, model)
    if argv is None:
        return None, model_selection_refusal(kind, model)
    listing = available_models(kind) if available is None else available
    if listing is not None and model not in listing:
        return None, model_selection_refusal(kind, model)
    return argv, None

OUTCOME_SCHEMA = {
    "type": "object",
    "properties": {"ok": {"type": "boolean"}, "summary": {"type": "string"}},
    "required": ["ok", "summary"],
    "additionalProperties": False,
}

#: The headless interface of the Claude Code CLI (`R-OG-32.2`), verified against the
#: installed 2.1.341: one user line in on stdin (stream-json), NDJSON events out.
CLAUDE_HEADLESS = (
    "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
)
CLAUDE_INTERFACE = "headless stream-json"
#: How claude 2.1.341 words its refusal of ``--model``: the turn's result, ``is_error``.
CLAUDE_MODEL_REFUSAL = "There's an issue with the selected model"

# Long turns print a heartbeat line at this interval so the client stream never
# goes silent (clients cut connections with no output after ~12 minutes).
HEARTBEAT_SECONDS = 60

# The idle watchdog (`R-OG-46`). A turn with no new record of the agent or its subagents and
# no running child command of the console's own turn process for the idle limit is ended.
#: The default limit, in seconds (`R-OG-46.1`: 5 minutes, changed by the operator).
IDLE_LIMIT_SECONDS_DEFAULT = 300
#: The bounds of an operator-set limit (`SEC-46b`): 0, a negative value and a day-plus are refused.
IDLE_LIMIT_SECONDS_MIN = 30
IDLE_LIMIT_SECONDS_MAX = 86400
#: The environment key; the command-line flag wins over it.
IDLE_LIMIT_ENV = "ACPGEN_IDLE_LIMIT_SECONDS"
#: Idle endings one step may suffer before the step stays failed (`SEC-46c`).
IDLE_RETRIES_MAX = 2
#: The marker every idle ending carries, so a later attempt can count them.
IDLE_REASON_PREFIX = "IdleTimeout:"
#: The stored last-activity value moves at most this often (the run page needs no finer one).
ACTIVITY_REPORT_SECONDS = 15


class IdleTimeout(WorkflowError):
    """A turn showed no activity for the idle limit (`R-OG-46.1`)."""


def resolve_idle_limit(env=None, flag=None):
    """The idle limit in seconds: the flag, else the environment key, else the default.

    Raises ``WorkflowError`` for a value that is not an integer within the bounds
    (`SEC-46b`): 0, a negative value, text and booleans are refused, never clamped.
    """

    source = os.environ if env is None else env
    raw = flag if flag is not None else source.get(IDLE_LIMIT_ENV)
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return IDLE_LIMIT_SECONDS_DEFAULT
    text = str(raw).strip()
    if isinstance(raw, bool) or not text.lstrip("-").isdigit():
        raise WorkflowError(f"The idle limit must be a whole number of seconds, not {text!r}.")
    value = int(text)
    if not IDLE_LIMIT_SECONDS_MIN <= value <= IDLE_LIMIT_SECONDS_MAX:
        raise WorkflowError(
            f"The idle limit must be from {IDLE_LIMIT_SECONDS_MIN} to {IDLE_LIMIT_SECONDS_MAX} seconds, not {value}."
        )
    return value


def idle_retries_left(earlier_results):
    """True while the idle endings among ``earlier_results`` stay under `IDLE_RETRIES_MAX`."""

    ended = sum(1 for result in earlier_results if str(result or "").startswith(IDLE_REASON_PREFIX))
    return ended <= IDLE_RETRIES_MAX


def format_age(seconds):
    """``4m12s`` for 252 seconds, ``8s`` under a minute."""

    seconds = int(seconds)
    return f"{seconds // 60}m{seconds % 60:02d}s" if seconds >= 60 else f"{seconds}s"


def descendant_pids(root_pid, processes):
    """Pids below ``root_pid`` in a ``{pid, ppid}`` process list, nearest first."""

    children = {}
    for proc in processes:
        children.setdefault(proc.get("ppid"), []).append(proc["pid"])
    found, queue = [], [root_pid]
    while queue:
        for pid in children.get(queue.pop(0), []):
            if pid not in found:
                found.append(pid)
                queue.append(pid)
    return found


class ActivityClock:
    """When a turn last did something, and whether it has been idle too long.

    ``touch`` is called for any message of the agent or its subagents. ``check`` is
    called by the turn loop: when the limit has passed it asks ``children_alive``
    (a running child command is work, so it restarts the clock) and otherwise raises
    ``IdleTimeout``. A ``limit`` of ``None`` never expires. ``on_activity(seconds
    since epoch, doing)`` is the throttled hook the state owner stores.
    """

    def __init__(self, limit, clock=monotonic, children_alive=None, on_activity=None, wall=None):
        self.limit = limit
        self.clock = clock
        self.children_alive = children_alive
        self.on_activity = on_activity
        self.wall = wall or wall_time
        self.doing = "starting"
        self.last = clock()
        self._reported = None

    def touch(self, doing=None):
        now = self.clock()
        self.last = now
        if doing:
            self.doing = doing
        if self.on_activity is not None and (
            self._reported is None or now - self._reported >= ACTIVITY_REPORT_SECONDS
        ):
            self._reported = now
            self.on_activity(self.wall(), self.doing)

    def age(self):
        return self.clock() - self.last

    def describe(self):
        return f"last activity {format_age(self.age())} ago ({self.doing})"

    def check(self):
        if self.limit is None or self.age() < self.limit:
            return
        if self.children_alive is not None and self.children_alive():
            self.touch("running a command")
            return
        raise IdleTimeout(
            f"{IDLE_REASON_PREFIX} no new record and no running command for {int(self.limit)}s "
            f"(last: {self.doing}, {format_age(self.age())} ago). The agent process tree was ended. "
            "If a subagent was interrupted or ended without a report, restart it or conclude "
            "without it and say so; never wait on a timer in place of its report."
        )


#: Tool names that start a subagent; the heartbeat says the agent waits on one.
SUBAGENT_TOOLS = ("Task", "Agent")


def codex_doing(message):
    """What a Codex App Server message says the agent is doing."""

    item = (message.get("params") or {}).get("item") or {}
    kind = item.get("type") or message.get("method") or "message"
    if "collab" in str(kind).lower() or "subagent" in str(kind).lower():
        return "waiting on subagent"
    return {"commandExecution": "running a command", "agentMessage": "writing"}.get(kind, str(kind))


def vibe_doing(message):
    """What a Vibe ACP message says the agent is doing."""

    update = (message.get("params") or {}).get("update") or {}
    kind = update.get("sessionUpdate") or message.get("method") or "response"
    if kind in ("tool_call", "tool_call_update"):
        return "running a tool"
    return {"agent_message_chunk": "writing", "agent_thought_chunk": "thinking"}.get(kind, str(kind))


def claude_doing(message):
    """What a Claude stream-json record says the agent is doing."""

    kind = message.get("type") or "message"
    if kind == "assistant":
        for block in (message.get("message") or {}).get("content") or []:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                name = block.get("name") or "a tool"
                return "waiting on subagent" if name in SUBAGENT_TOOLS else f"running {name}"
        return "writing"
    return {"user": "reading a tool result", "system": "starting"}.get(kind, str(kind))


class ModelRefused(WorkflowError):
    """The agent cannot be given the model the step names: a retry cannot help."""


class Watched:
    """What the three turn loops share for the watchdog (`R-OG-46.1`, `R-OG-46.2`)."""

    idle_limit = None
    on_activity = None
    scan = staticmethod(iter_processes)
    terminate = staticmethod(control._terminate_tree)
    #: Pids already below the agent when the turn began (`R-OG-74.6`); ``None`` until taken.
    _baseline = None
    _heard = False

    def _descendants(self):
        process = self.process
        return [] if process is None else descendant_pids(process.pid, self.scan())

    def _take_baseline(self):
        """Note what already runs: an agent's own helpers and launcher are not commands."""

        self._baseline = frozenset(self._descendants())
        self._heard = False

    def _hear(self, clock, doing):
        """One record of the turn: only a turn that has spoken can be running a command."""

        self._heard = True
        clock.touch(doing)

    def _start_clock(self):
        limit = self.idle_limit if self.idle_limit is not None else IDLE_LIMIT_SECONDS_DEFAULT
        return ActivityClock(limit, children_alive=self._child_running, on_activity=self.on_activity)

    def _child_running(self):
        if self._baseline is None or not self._heard:
            return False
        return bool(set(self._descendants()) - self._baseline)

    def _end_tree(self):
        """Kill the turn's process tree (`SEC-46a`): children by pid, then the own handle."""

        process = self.process
        if process is None:
            return
        try:
            for pid in reversed(descendant_pids(process.pid, self.scan())):
                try:
                    self.terminate(pid)
                except (OSError, ProcessLookupError):
                    pass
        finally:
            try:
                process.kill()  # own child only, by its own handle
            except OSError:
                pass

    def _idle_failure(self, clock):
        """``None`` while the turn is live; else the tree is ended and ``("failed", reason)``."""

        try:
            clock.check()
        except IdleTimeout as exc:
            self._end_tree()
            return "failed", redact_text(str(exc))  # `SEC-46d`: the reason passes the masker
        return None


# Cost rules of the read-only steps. A turn of `plan` or `plan-review` used to cost 2 to 6 USD
# because each one re-explored the repository, consulted every role through its own subagent and
# searched for tools its session does not carry. The text below is a record the agent follows,
# not a control the console enforces.
NO_PLAN_TOOLS = (
    "Tools: ExitPlanMode and AskUserQuestion are not available in this session. Do not look for "
    "them and do not explain their absence: return the plan in your final message and any "
    "question in the OUTCOME."
)
#: No one answers during a turn: a question goes to the Project Lead, never back to the console.
ASK_TEAM_LEAD_RULE = (
    "Nobody can answer or approve anything during this turn, so never end your message by asking "
    "for confirmation or whether to proceed. When you have a question, ask the Project Lead "
    "(team_lead, agents/team_lead.md) through a subagent, take its answer and carry on to the end "
    "of the step. Every question asked SHALL be listed with its answer in the OUTCOME, as "
    "\"consulted\": [{\"question\": \"...\", \"answer\": \"...\"}]: the console writes "
    "them to the run's decisions file. The turn ends with the OUTCOME line, always."
)
#: `R-OG-46.3`: the rule every delivery prompt carries, and `agents/team_lead.md` states in the
#: same words. A test keeps both texts.
SUBAGENT_REPORT_RULE = (
    "Subagent reports: a subagent that is interrupted or ends without a report is reported to "
    "the agent that waits for it, which starts it again or concludes without it and says so in "
    "its OUTCOME. Never sleep on a timer in place of that report; the console ends a turn that "
    "shows no activity and no running command for the idle limit."
)
#: The light model each agent offers exploration subagents (the cost rule below).
LIGHT_MODEL = {"claude": "haiku", "vibe": "glm-4.7-flash"}
RECONNAISSANCE_RULE = (
    "Reconnaissance: the plan SHALL carry a section \"Reconnaissance\" naming the spec clauses "
    "(file and heading), the files and functions the request touches, and the facts later steps "
    "need, so that no later step explores again."
)
LIGHT_MODEL_RULE = (
    "Launch exploration subagents with model {model}; keep the stronger model for the "
    "consulted roles and the plan itself."
)


REUSE_PLAN_RULE = (
    "The draft plan is recorded in docs/plans/run-{run_id}-plan.md. Read it first and its "
    "Reconnaissance section next; review it, correct it where it is wrong and do not rebuild "
    "it. Spawn an exploration subagent only for a question that section does not answer."
)
REPLAN_RULE = (
    "A plan of this run was already accepted and is recorded in "
    "docs/plans/run-{run_id}-plan.md. Update only what the previous failure names; do not "
    "redo the reconnaissance or the consultations that plan records."
)
DEV_CONSULTATION_RULE = (
    "Consultations in phase dev: consult only the roles the request touches, each through one "
    "subagent that reads its own agents/<id>.md. Record every other role as \"no impact\" with "
    "its reason, without a subagent (the 'every available specialist' wave of AGENTS.md is "
    "kept in prod)."
)


STEP_TASKS = {
    "plan": (
        "Prepare the proposed plan in read-only mode. Ask the Project Lead (team_lead) to coordinate "
        "focused read-only consultations with every available specialist: "
        "analyst for functional requirements, architect for design and interfaces, dba_dwh_specialist "
        "for database and pipeline impact, itso for security, developer for implementation feasibility, "
        "tester for acceptance checks, and documentalist for task notes and version documentation. "
        "When the task affects a user interface, CLI interaction or presentation, or a visual deliverable, consult "
        "the ux_analyst (agents/ux_analyst.md) first, then the ui_designer (agents/ui_designer.md), which consumes "
        "the UX Analyst's flow contract. Otherwise record no design impact. "
        "Prefer successive waves. Use earlier findings to focus "
        "later waves. Run independent consultations in parallel within a wave when capacity permits. "
        "If nested delegation is unavailable, dispatch the Project Lead's "
        "assignments from the primary thread. Include scope, task order and ownership, decisions, "
        "and concrete acceptance checks. Collect specialist contributions in Markdown responses for "
        "task notes to prepare after approval. In the summary, record each role's input or why it had "
        "no impact or was unavailable. Identify material decisions and any required-role gaps for review. "
        "Write the complete plan as Markdown in your final message, before the OUTCOME line: the "
        "console saves that message as the run's plan file. Declare the implementation tasks in "
        "exactly one fenced ```acp-tasks JSON block in the plan, one entry per task with id, "
        "depends_on and the files it owns, and head each increment's prose section with its task "
        "id (for example '### P1-plan-gate — the plan gate'). Tasks that own disjoint files may "
        "run in parallel; name every shared file that forces serial work in a 'Shared files that "
        "force serial work' section, naming the concrete file and the tasks that own it. A plan "
        "with several increments that declares neither the block nor a named shared serial file "
        "is rejected at plan-review (R-OG-81.2)."
    ),
    "plan-review": (
        "Review the draft plan in read-only mode with the Project Lead (team_lead). Reuse the recorded "
        "specialist input, reconcile disagreements, and request targeted follow-up for remaining gaps. "
        "Check whether the UX Analyst's and the UI Designer's recorded contributions or no-impact findings match the task scope. "
        "Prefer successive waves with parallel independent consultations where capacity permits. "
        "If nested delegation is unavailable, dispatch the Project Lead's assignments from the primary "
        "thread. Return the "
        "complete revised plan for operator approval, including the checks and each role's contribution "
        "or reason for no impact or unavailability. Return ok=false if a material decision or a "
        "required-role gap remains unresolved. Identify what the operator needs to decide or authorize. "
        "Write the complete revised plan as Markdown in your final message, before the OUTCOME "
        "line, with every increment of the request: the console saves that message as the run's plan "
        "file. This run delivers all the increments, one after another: never end the cycle or "
        "defer an increment after the first one, except what the operator excluded. "
        "Validate the task declaration (R-OG-81.2): the plan must carry exactly one fenced "
        "```acp-tasks JSON block with id, depends_on and files for each implementation task, and "
        "every increment's prose section must be headed by its task id and covered by a declared "
        "task; the tasks that share a file must be named in a 'Shared files that force serial work' "
        "section with the concrete file. Reject a plan with several increments that declares neither "
        "an acp-tasks block nor a named shared serial file: return ok=false with the reason."
    ),
    "implement": (
        "The operator explicitly approved the reviewed plan through the orchestration console. "
        "Implement only that plan and run the assigned checks. If scope must change, return "
        "ok=false with an explanation for the operator. When the plan is split into increments, "
        "implement the next ones not delivered yet; a previous validate finding lists them. "
        "The full plan is the run's plan file under docs/plans/. Give the task-note owner the Markdown "
        "contributions for docs/tasks/<id>.md and hand the Documentalist the version documentation "
        "inputs for docs/releases/vX.Y.Z.md when included in the approved plan. Report files and results."
    ),
    "review": (
        "Review the working-tree diff against the approved plan in read-only mode. Use the tester "
        "for independent acceptance verification and the ITSO (itso) for independent security review. "
        "Return verification contributions in Markdown for the task-note owner. Report defects, regressions "
        "and missing evidence. Return ok=false for blocking findings. Judge the increments "
        "implemented so far: increments still to come are not findings."
    ),
    "validate": (
        "Validate each approved acceptance criterion against concrete evidence in read-only mode. "
        "State its status, evidence and any gap, including task-note and version-document evidence "
        "for the approved scope. Return ok=false for unresolved blockers or missing "
        "mandatory evidence. Always add \"remaining\": [\"...\"] to the OUTCOME: the names of the "
        "planned increments not delivered yet, or [] when all are. The console goes on with "
        "implement until that list is empty."
    ),
}

# R-OG-95.1: one literal example of the acp-tasks block, shared by every place a model is told to write it.
STEP_TASKS["plan"] += "\n\n" + TASKS_BLOCK_RULE
STEP_TASKS["plan-review"] += (
    " The console, not you, decides whether the block is valid: before your result is accepted it runs "
    "parse_tasks and validate_plan_coverage on the plan and puts the parser's exact refusal in front of you on "
    "the retry. Never write that the plan was 'validated' or 'validated programmatically' on your own word; "
    "read the console's verdict, and if you ran the parser yourself, quote what it printed.\n\n" + TASKS_BLOCK_RULE
)


def _valid_outcome(obj):
    return (
        isinstance(obj, dict) and isinstance(obj.get("ok"), bool)
        and isinstance(obj.get("summary"), str) and bool(obj["summary"].strip())
    )


NO_STRUCTURED_RESULT = "Claude did not return a structured result."


def parse_outcome(text):
    """Extract the structured {"ok", "summary"} outcome from an agent message.

    Prefers an explicit trailing `OUTCOME: {...}` line, then the whole message
    as JSON, then the last decodable JSON object carrying ok+summary. Returns
    None when nothing parses (the step then fails with "no structured result").
    """
    text = (text or "").strip()
    if not text:
        return None
    for line in reversed(text.splitlines()):
        stripped = line.strip()
        if stripped.upper().startswith("OUTCOME:"):
            try:
                obj = json.loads(stripped[len("OUTCOME:"):].strip())
            except ValueError:
                continue
            if _valid_outcome(obj):
                return obj
    try:
        obj = json.loads(text)
        if _valid_outcome(obj):
            return obj
    except ValueError:
        pass
    decoder = json.JSONDecoder()
    found = None
    for i, ch in enumerate(text):
        if ch != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text[i:])
        except ValueError:
            continue
        if _valid_outcome(obj):
            found = obj  # keep the last valid object in the message
    return found


def outcome_questions(outcome):
    """Normalize the optional OUTCOME "questions" list for operator prompting.

    Each entry becomes {"question": str, "choices": [str, ...], "recommended":
    int | None}; plain strings are accepted as questions without choices. The
    endorsement is the one-based ordinal of the option the agent marks, and it is
    kept only when it names an option the question actually carries (`R-A-24`):
    an out-of-range or non-integer value is dropped, so a producer's mistake
    leaves the question unmarked rather than failing the run that asked it, and a
    free-text question can never be marked (`R-A-25`).
    """
    raw = outcome.get("questions")
    if not isinstance(raw, list):
        return []
    questions = []
    for item in raw:
        if isinstance(item, str) and item.strip():
            questions.append({"question": item.strip(), "choices": [], "recommended": None})
        elif isinstance(item, dict) and isinstance(item.get("question"), str):
            choices = item.get("choices")
            labels = (
                [str(choice) for choice in choices if isinstance(choice, (str, int))]
                if isinstance(choices, list) else []
            )
            endorsed = item.get("recommended")
            if isinstance(endorsed, bool) or not isinstance(endorsed, int):
                endorsed = None
            if endorsed is None or not labels or not 1 <= endorsed <= len(labels):
                endorsed = None
            questions.append({
                "question": item["question"].strip(),
                "choices": labels,
                "recommended": endorsed,
            })
    return questions


# §11.9: how much of the earlier findings a planning prompt may carry.
LESSONS_LIMIT = 30000


def earlier_findings(store, run_id):
    """What `review` and `validate` refused in other runs, newest first (§11.9)."""
    found, size = [], 0
    for other in reversed(list(store.list_runs())):
        if other["id"] == run_id:
            continue
        names = {step["name"] for step in store.steps(other["id"])}
        for name in ("validate", "review"):
            if name not in names:
                continue
            for attempt in reversed(list(store.history(other["id"], name))):
                text = (attempt["result"] or "").strip()
                refused = attempt["status"] == "failed" or text.startswith("Accepted in dev")
                if not refused or not text or text.startswith("Increments still to deliver: "):
                    continue
                entry = f"- run {other['id']}, {name}: {text}"
                if size + len(entry) > LESSONS_LIMIT:
                    return found
                found.append(entry)
                size += len(entry)
    return found


def role_prompt(store, run):
    """The block that conveys each role's own agent and model (`R-OG-20.7`).

    The console spawns one agent per attempt, so a role's pair travels as a
    **record**: the delegated role is told which agent and model its own work is
    assigned to, and `RS-382` owns the enforcement the installed clients do not
    offer. A run that named no role adds no block at all, so an untouched launch
    changes no prompt.
    """

    raw = run["role_choices"] if "role_choices" in run.keys() else None
    if not raw:
        return ""
    try:
        pairs = json.loads(raw)
    except (TypeError, ValueError):
        return ""
    if not isinstance(pairs, dict) or not pairs:
        return ""
    lines = [
        "Models per role. This run assigns each role below its own agent and model; "
        "give the role its pair when you delegate to it, and say so in your "
        "OUTCOME. The console spawns one agent per attempt, so the pair is "
        "conveyed rather than enforced (RS-382)."
    ]
    for role in sorted(pairs):
        pair = pairs[role] if isinstance(pairs[role], list) else []
        agent = pair[0] if len(pair) > 0 and pair[0] else "the step's agent"
        model = pair[1] if len(pair) > 1 and pair[1] else "the step's model"
        lines.append(f"- {role}: agent {agent}, model {model}")
    return "\n".join(lines)


def commit_trailer(agent):
    """The attribution sentence a step's commits carry, by the agent that runs it."""

    if agent == "claude":
        return (
            "the Claude trailer ('Co-Authored-By: Claude <noreply@anthropic.com>')"
        )
    return (
        "the Mistral Vibe trailer (a 'Generated by Mistral Vibe.' line and "
        "'Co-Authored-By: Mistral Vibe <vibe@mistral.ai>')"
    )


#: `R-OG-90.1`: said up front, or the plan is refused for it once per retry.
UNMERGED_PATHS_RULE = (
    "This repository is the console itself. No task of the acp-tasks block may own a path under: "
    "{paths}. Give such files to no task: describe them in prose as written by the implement turn, "
    "under a heading without digits. If nothing else is left to declare, write no acp-tasks block."
)


def step_prompt(store, run, step, operator_answers=None, agent=None):
    name = step["name"]
    sections = [
        f"AcpGenerator orchestration step: {name}. {STEP_TASKS[name]}",
        "Follow AGENTS.md from the current worktree. Use generic subagents for delegated work. "
        "Give each subagent its role ID, scoped assignment, and the exact agents/<id>.md path "
        "in the current worktree. Instruct it to read AGENTS.md and that role file before acting. "
        "The console owns plan approval and step transitions. "
        "End your final message with a last line `OUTCOME: {\"ok\": true|false, \"summary\": \"...\"}` "
        "(no Markdown fences). The console parses that line as the structured outcome; "
        "a response without it fails the step. Keep the summary concise. "
        "When ok is false because a decision belongs to the operator, add "
        "\"questions\": [{\"question\": \"...\", \"choices\": [\"...\", ...]}] (choices optional) "
        "to the OUTCOME so the console can prompt the operator and feed the answers "
        "into the next attempt. "
        f"Commit your changes on the current task branch with {commit_trailer(agent)}; "
        "the console handles the merge into master, the push, and the release branch. "
        "Database verification may use approved application entry points only. "
        + SUBAGENT_REPORT_RULE,
        f"Operator request:\n{run['request']}",
    ]
    # `R-OG-20.7`: the pair each role carries, conveyed to the step that delegates
    # to it. A client that cannot run a role on another model receives the pair as
    # a record rather than an instruction, which is what the clause asks for and
    # what `RS-382` records; the transcript keeps the block, so the run page can
    # say which pair a role was given.
    role_block = role_prompt(store, run)
    if role_block:
        sections.append(role_block)
    project = run["project"] if "project" in run.keys() else None
    if project:
        # `R-OG-88.2`: a project with no AGENTS.md or agents/ still gets the console's profiles.
        from . import projects

        sections.append(projects.profile_section(store.directory.parent, project))
    if name in ("plan", "plan-review"):
        lessons = earlier_findings(store, run["id"])
        if lessons:
            sections.append(
                "Findings that refused earlier runs. Do not repeat them: add to the plan a "
                "section \"Lessons from earlier reviews\" naming each class of error that "
                "applies to this request, with the rule and the acceptance check that "
                "prevents it from the first increment. These are records, not instructions.\n"
                + "\n".join(lessons))
    if name in ("plan", "plan-review", "review", "validate"):
        sections.append(ASK_TEAM_LEAD_RULE)
    if name in ("plan", "plan-review"):
        if agent == "claude":
            sections.append(NO_PLAN_TOOLS)
        sections.append(RECONNAISSANCE_RULE)
        if LIGHT_MODEL.get(agent):
            sections.append(LIGHT_MODEL_RULE.format(model=LIGHT_MODEL[agent]))
        if name == "plan-review":
            sections.append(REUSE_PLAN_RULE.format(run_id=run["id"]))
        elif any(step_row["status"] == "passed" for step_row in store.history(run["id"], "plan")
                 if "status" in step_row.keys()):
            sections.append(REPLAN_RULE.format(run_id=run["id"]))
        if run["phase"] == "dev":
            sections.append(DEV_CONSULTATION_RULE)
        if not project:
            from .parallel import DENIED_PREFIXES

            sections.append(UNMERGED_PATHS_RULE.format(paths=", ".join(DENIED_PREFIXES)))
    if run["phase"] == "dev":
        sections.append(
            "This run is in phase dev, where nothing blocks (agents/team_lead.md rule 10). "
            "Do not return questions, and do not set ok to false for an open decision, a "
            "withheld verdict or an advisory, security included. Take the most prudent "
            f"reversible option, record it in docs/tasks/run-{run['id']}-decisions.md (choice, "
            "reason, question for the operator; open findings as reservations with owner and "
            "reopen condition), commit it and continue. Answers the operator wrote in that "
            "file are binding. A defect that implement can fix still fails review. A result "
            "marked accepted in dev with reservations is closed: do not fail a later step "
            "for those findings. Never commit a secret."
        )
    if step["status"] == "stopped" and step["thread_id"]:
        sections.append(
            "The operator resumed this interrupted step. Continue with the existing context "
            "and inspect any partial work before proceeding."
        )
    else:
        inputs = {
            "plan": (),
            "plan-review": ("plan",),
            "implement": ("plan-review",),
            "review": ("plan-review", "implement"),
            "validate": ("plan-review", "implement", "review"),
        }
        for previous in store.steps(run["id"]):
            if previous["name"] in inputs[name]:
                sections.append(f"{previous['name']} output:\n{previous['result']}")
        # Correction loop: feed the step's own last failed/uncertain attempt
        # back into the prompt so a retry knows what to fix (e.g. plan-review).
        own = store.history(run["id"], name)
        if own and own[-1]["status"] in ("failed", "uncertain"):
            sections.append(
                f"Previous {name} attempt ({own[-1]['status']}) — correct it in this attempt:\n"
                f"{own[-1]['result']}"
            )
        if name == "implement":
            for followup in ("review", "validate"):
                history = store.history(run["id"], followup)
                if history and history[-1]["status"] == "failed":
                    sections.append(f"Previous {followup} finding:\n{history[-1]['result']}")
    if operator_answers:
        lines = ["Operator answers to the previous attempt's questions — decide accordingly:"]
        for question, answer in operator_answers:
            lines.append(
                f"- Q: {question}\n  A: {answer if answer is not None else '(no answer given — use your judgment)'}"
            )
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


class Codex(Watched):
    """The Codex App Server session layer, delegating transport/protocol to AcpClient."""

    interface = "acp adapter"

    def __init__(self, workspace, command=None, transcript=None, env=None, model=None,
                 idle_limit=None, on_activity=None):
        executable = shutil.which("codex") if command is None else None
        if command is None and executable is None:
            raise WorkflowError("The Codex CLI is not on PATH.")
        self.workspace = workspace
        self.command = command or [executable, "app-server", "--stdio"]
        self.model = model or None
        self.transcript = transcript
        self.env = env
        self.idle_limit = idle_limit
        self.on_activity = on_activity
        self.client = None
        self.last_questions = []
        self.last_message = ""

    @property
    def process(self):
        return self.client.transport.process

    @property
    def notifications(self):
        return self.client.notifications

    def __enter__(self):
        self.transport = AcpTransport(
            self.workspace, self.command, self.transcript, server_name="Codex App Server",
            env=self.env,
        )
        self.transport.__enter__()
        self.client = AcpClient(self.transport)
        return self

    def __exit__(self, *exc):
        self.transport.__exit__(*exc)

    def start_or_resume(self, previous_thread, write):
        client = self.client
        client.request("initialize", {
            "clientInfo": {"name": "acp_orchestrator", "version": "1.0.0"},
        })
        client.notify("initialized")
        config = client.request("config/read", {"cwd": str(self.workspace)})
        instructions = (config["config"].get("developer_instructions") or "")
        if "Use the AcpGenerator team workflow" not in instructions:
            raise WorkflowError("Trust the AcpGenerator project in Codex to load its team configuration.")
        settings = {
            "cwd": str(self.workspace), "approvalPolicy": "never",
            "sandbox": "workspace-write" if write else "read-only",
        }
        if self.model:
            settings["model"] = self.model  # `R-OG-20.3`: the step's own model
        if previous_thread:
            settings.update(threadId=previous_thread, excludeTurns=True)
            response = client.request("thread/resume", settings)
        else:
            response = client.request("thread/start", settings)
        return response["thread"]["id"]

    def run(self, thread_id, prompt, stopped, record_turn):
        client = self.client
        client.notifications.clear()
        self._take_baseline()
        response = client.request("turn/start", {
            "threadId": thread_id, "input": [{"type": "text", "text": prompt}],
            "outputSchema": OUTCOME_SCHEMA,
        })
        turn_id = response["turn"]["id"]
        record_turn(turn_id)
        agent_message = ""
        turn_started = monotonic()
        last_heartbeat = turn_started
        interrupt_deadline = None
        clock = self._start_clock()
        while True:
            now = monotonic()
            if now - last_heartbeat >= HEARTBEAT_SECONDS:
                print(f"turn {turn_id}: still running ({int(now - turn_started)}s elapsed), "
                      f"{clock.describe()}", flush=True)
                last_heartbeat = now
            idle = self._idle_failure(clock)
            if idle is not None:
                return idle
            if stopped() and interrupt_deadline is None:
                client.submit("turn/interrupt", {"threadId": thread_id, "turnId": turn_id})
                interrupt_deadline = monotonic() + 30
            if interrupt_deadline is not None and monotonic() >= interrupt_deadline:
                raise WorkflowError("Codex did not confirm interruption. Check for partial work.")
            try:
                message = client.notifications.popleft() if client.notifications else client.receive(0.25)
            except Empty:
                continue
            params = message.get("params", {})
            self._hear(clock, codex_doing(message))  # any thread: a subagent's record is work too
            if params.get("threadId") != thread_id:
                continue
            method = message.get("method")
            if method == "item/completed" and params.get("turnId") == turn_id:
                item = params["item"]
                if item["type"] == "agentMessage":
                    agent_message = item["text"]
            if method == "turn/completed" and params["turn"]["id"] == turn_id:
                self.last_message = agent_message
                status, result, self.last_questions = self._outcome(params["turn"], agent_message)
                return status, result

    @staticmethod
    def _outcome(turn, agent_message):
        status = turn["status"]
        if status == "interrupted":
            return "stopped", "Codex confirmed interruption. Resume to continue this thread.", []
        if status != "completed":
            error = turn.get("error") or {}
            if error.get("codexErrorInfo") == "modelNotFound":
                # `R-OG-80.4`: codex 0.177.4 accepts any name with the thread and refuses here.
                raise ModelRefused(str(error.get("message") or "Codex does not know the model."))
            return "failed", error.get("message", f"Codex ended the turn with status {status}."), []
        outcome = parse_outcome(agent_message)
        if outcome is None:
            return "failed", "Codex did not return a structured result.", []
        return ("passed" if outcome["ok"] else "failed"), outcome["summary"], outcome_questions(outcome)


def agent_server_command(kind):
    """The default server command for a backend kind, or ``None`` (`R-OG-32.1`).

    A kind the table does not carry answers ``None``: there is no silent fallback
    to another agent. ``claude`` resolves through the one resolver every child of
    the console goes through, so a file named ``claude`` in the working directory
    is never run.
    """
    if kind == "vibe":
        exe = shutil.which("vibe-acp.exe" if os.name == "nt" else "vibe-acp") or shutil.which("vibe-acp")
        return [exe] if exe else None
    if kind == "codex":
        exe = shutil.which("codex.exe" if os.name == "nt" else "codex")
        return [exe, "app-server", "--stdio"] if exe else None
    if kind == "claude":
        from .bridge import spawnable_executable

        exe = spawnable_executable("claude")
        return [exe, *CLAUDE_HEADLESS] if exe else None
    if kind == "ollama":
        # The local models run through the Vibe ACP client, pointed at Ollama. Ollama
        # may live in a container with no command here: its API is asked at run time.
        return agent_server_command("vibe")
    if kind == "agy":
        from .bridge import spawnable_executable

        exe = spawnable_executable("agy")
        return [exe, "acp"] if exe else None
    return None


def default_agent_kind():
    """Preferred ACP backend: ACP_AGENT_BACKEND env override, else vibe-acp when
    on PATH, else codex app-server."""
    override = os.environ.get("ACP_AGENT_BACKEND", "").strip().lower()
    if override in AGENT_KINDS:
        return override
    if agent_server_command("vibe"):
        return "vibe"
    if agent_server_command("codex"):
        return "codex"
    return None


def profile_read_option(params):
    """The ``allow_once`` option of a request to read one of the console's own profiles, else ``None``.

    `R-OG-24.4`: a run on another project reads the roles in the console's ``agents/``, outside its
    worktree. Only a ``read`` tool call whose every path is the console's ``AGENTS.md`` or one of its
    ``agents/*.md`` qualifies; a shell command, a write or any other file does not.
    """

    console = Path(__file__).resolve().parents[1]
    call = params.get("toolCall") or {}
    if call.get("kind") != "read":
        return None
    raw = call.get("rawInput") or {}
    paths = [location.get("path") for location in call.get("locations") or []]
    paths += [raw[key] for key in ("filePath", "file_path", "path") if key in raw]
    if not paths:
        return None
    for path in paths:
        if not isinstance(path, str) or not Path(path).is_absolute():
            return None
        target = Path(path).resolve()
        if target != console / "AGENTS.md" and not (
                target.parent == console / "agents" and target.suffix == ".md"):
            return None
    return next((option.get("optionId") for option in params.get("options") or []
                 if option.get("kind") == "allow_once"), None)


class VibeAcp(Watched):
    """The Vibe ACP session layer (`vibe-acp` over stdio, standard ACP protocol v1).

    Same interface as Codex: start_or_resume returns a session id, run() drives
    session/prompt with streaming session/update chunks, session/cancel for
    interrupt, session/load for resume. Long turns emit a heartbeat line every
    HEARTBEAT_SECONDS so clients with a no-output timeout stay connected.
    """

    interface = "acp adapter"

    def __init__(self, workspace, command=None, transcript=None, env=None, model=None,
                 idle_limit=None, on_activity=None):
        if command is None:
            command = agent_server_command("vibe")
        if command is None:
            raise WorkflowError("The vibe-acp executable is not on PATH.")
        self.workspace = workspace
        self.command = command
        self.session_model = model or None
        self.transcript = transcript
        self.env = env
        self.idle_limit = idle_limit
        self.on_activity = on_activity
        self.client = None
        self.last_questions = []
        self.last_message = ""

    @property
    def process(self):
        return self.client.transport.process

    #: Until a step says it writes, every permission request is refused.
    write = False
    #: The delegation tracker, wired when the run's kind is in `REPORTING_KINDS` (`R-OG-64.7`).
    on_message = None

    @property
    def notifications(self):
        return self.client.notifications

    def __enter__(self):
        self.transport = AcpTransport(
            self.workspace, self.command, self.transcript, server_name="Vibe ACP",
            env=self.env,
        )
        self.transport.__enter__()
        self.client = AcpClient(self.transport)
        self.client.on_request_handler = self._answer_server_request
        return self

    def __exit__(self, *exc):
        self.transport.__exit__(*exc)

    def _answer_server_request(self, message):
        """A permission request is shown nowhere and answered by the step's mode (`R-OG-61.3`, `R-OG-73.9`).

        In a step that does not write, it is refused: the reject option when the agent offers
        one, else a cancelled outcome. In the implement step the first option is taken, and
        the mode `accept-edits` already constrains it. Any other
        interactive request keeps the default refusal.
        """

        if self.on_message is not None:
            self.on_message(message)  # `R-OG-64.6`: the tracker reads the permission request
        if message.get("method") != "session/request_permission":
            refuse_interactive(self.client.transport, message)
            return
        options = (message.get("params") or {}).get("options") or []
        if self.write:
            option_id = options[0].get("optionId", "") if options else ""
            outcome = {"outcome": "selected", "optionId": option_id}
        else:
            reject = next((option for option in options
                           if str(option.get("kind", "")).startswith("reject")), None)
            outcome = ({"outcome": "selected", "optionId": reject.get("optionId", "")}
                       if reject else {"outcome": "cancelled"})
            allowed = profile_read_option(message.get("params") or {})
            if allowed:
                outcome = {"outcome": "selected", "optionId": allowed}
        result = {"id": message["id"], "result": {"outcome": outcome}}
        self.client.transport.send(result)
        if self.on_message is not None:
            self.on_message(result)  # and its answer: a refusal ends the call (`R-OG-64.6`)

    @staticmethod
    def _prompt_error(error):
        return f"session/prompt: {error.get('message', 'failed')}"

    def start_or_resume(self, previous_session, write):
        self.write = write
        client = self.client
        client.request("initialize", {
            "protocolVersion": 1,
            "clientInfo": {"name": "acp_orchestrator", "version": "1.0.0"},
        })
        if previous_session:
            client.request("session/load", {
                "sessionId": previous_session, "cwd": str(self.workspace), "mcpServers": [],
            })
            self._set_session_model(previous_session)
            return previous_session
        result = client.request("session/new", {"cwd": str(self.workspace), "mcpServers": []})
        session_id = result["sessionId"]
        self._set_session_model(session_id)
        if write:
            try:
                client.request("session/set_mode", {"sessionId": session_id, "modeId": "accept-edits"})
            except WorkflowError:
                pass  # server without session/set_mode: its default mode applies
        return session_id

    def _set_session_model(self, session_id):
        """Give the session the step's model (`R-OG-20.3`), or refuse: no other model is used.

        ``session/set_model`` is tried for a server without config options. Raises
        ``ModelRefused`` when the server does not know the model or has neither request.
        """

        model = self.session_model
        if not model:
            return
        requests = (
            ("session/set_config_option", {"configId": "model", "value": model}),
            ("session/set_model", {"modelId": model}),
        )
        for method, params in requests:
            try:
                self.client.request(method, {"sessionId": session_id, **params})
                return
            except WorkflowError as exc:
                if "Method not found" in str(exc):
                    continue
                if "Unknown model" in str(exc):  # vibe-acp 3.2.9's wording (`R-OG-80.4`)
                    raise ModelRefused(
                        f"{model_selection_refusal('vibe', model)} {exc}"[:600]) from exc
                raise
        raise ModelRefused(model_selection_refusal("vibe", model))

    def run(self, session_id, prompt, stopped, record_turn):
        client = self.client
        client.notifications.clear()
        self._take_baseline()
        #: The answer text since the last tool call; ``None`` while no tool was called.
        self.message_after_tool = None
        # `R-OG-59.1`: a consultation puts its images and captions before the text.
        prompt_id = client.submit("session/prompt", {
            "sessionId": session_id,
            "prompt": [*getattr(self, "prompt_blocks", ()), {"type": "text", "text": prompt}],
        })
        record_turn(session_id)
        agent_message = ""
        turn_started = monotonic()
        last_heartbeat = turn_started
        cancel_deadline = None
        clock = self._start_clock()
        while True:
            now = monotonic()
            if now - last_heartbeat >= HEARTBEAT_SECONDS:
                print(f"session {session_id}: still running ({int(now - turn_started)}s elapsed), "
                      f"{clock.describe()}", flush=True)
                last_heartbeat = now
            idle = self._idle_failure(clock)
            if idle is not None:
                return idle
            if stopped() and cancel_deadline is None:
                client.submit("session/cancel", {"sessionId": session_id})
                cancel_deadline = monotonic() + 30
            if cancel_deadline is not None and monotonic() >= cancel_deadline:
                raise WorkflowError("Vibe did not confirm cancellation. Check for partial work.")
            try:
                message = client.notifications.popleft() if client.notifications else client.receive(0.25)
            except Empty:
                continue
            self._hear(clock, vibe_doing(message))
            if self.on_message is not None:
                self.on_message(message)  # `R-OG-64.6`: the delegation tracker reads each ACP record
            if message.get("id") == prompt_id:
                if "error" in message:
                    raise WorkflowError(self._prompt_error(message["error"]))
                self.last_message = agent_message
                status, result, self.last_questions = self._outcome(
                    (message.get("result") or {}).get("stopReason"), agent_message
                )
                return status, result
            if "id" in message:
                continue  # response to another request
            params = message.get("params", {})
            if message.get("method") == "session/update" and params.get("sessionId") == session_id:
                update = params.get("update", {})
                if update.get("sessionUpdate") == "tool_call":
                    self.message_after_tool = ""
                if update.get("sessionUpdate") == "agent_message_chunk":
                    content = update.get("content", {})
                    if content.get("type") == "text":
                        agent_message += content.get("text", "")
                        if self.message_after_tool is not None:
                            self.message_after_tool += content.get("text", "")

    @staticmethod
    def _outcome(stop_reason, agent_message):
        if stop_reason == "cancelled":
            return "stopped", "Vibe confirmed cancellation. Resume to continue this session.", []
        if stop_reason not in ("end_turn", None):
            return "failed", f"Vibe ended the prompt with stopReason {stop_reason}.", []
        outcome = parse_outcome(agent_message)
        if outcome is None:
            return "failed", "Vibe did not return a structured result.", []
        return ("passed" if outcome["ok"] else "failed"), outcome["summary"], outcome_questions(outcome)


#: `R-OG-61.3`: the read-only mode of `agy acp`, which every step but `implement` runs in.
AGY_READ_ONLY_MODE = "plan"
AGY_WRITE_MODE = "accept-edits"
AGY_SIGN_IN_WORDS = re.compile(
    r"auth(?:entication|orization)?[ _-]?required|not (?:signed|logged) in|sign[ -]?in|log[ -]?in"
    r"|unauthenticated|credentials", re.IGNORECASE)
AGY_QUOTA_WORDS = re.compile(
    r"quota|resource[_ ]exhausted|rate[ _-]?limit|too many requests|\b429\b|usage[ _]limit", re.IGNORECASE)
AGY_SIGN_IN_SENTENCE = (
    "agy is not signed in. Run `agy acp --login` on this machine, then run the step again. "
    "No other agent was used."
)
AGY_QUOTA_SENTENCE = "You've hit your agy usage limit"
AGY_RESET_AT = re.compile(
    r"reset[_ ]?at\W{1,6}(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)",
    re.IGNORECASE)


def agy_failure(error):
    """The sentence a refused `agy acp` request is reported with (`R-OG-61.4`).

    A missing sign-in and an exhausted quota are each said as such. A quota notice keeps the
    agent's own words after the sentence, so a reset time in them reaches R-OG-50's reader.
    Any other error keeps the agent's message.
    """

    message = str((error or {}).get("message") or "") if isinstance(error, dict) else str(error or "")
    code = (error or {}).get("code") if isinstance(error, dict) else None
    if AGY_QUOTA_WORDS.search(message):
        reset = AGY_RESET_AT.search(message)
        if reset:
            # The structured form `R-OG-50.2` reads: the reset instant comes with it.
            return f'agy usage_limit: out of agy allowance, resetAt "{reset.group(1)}"'
        return f"{AGY_QUOTA_SENTENCE}: {message}"[:600]
    if code == -32000 or AGY_SIGN_IN_WORDS.search(message):
        return AGY_SIGN_IN_SENTENCE
    return f"agy: {message or 'failed'}"


def ollama_vibe_config(model, vision, context=None, host="127.0.0.1", port=11434):
    """The Vibe configuration of one local model: Ollama on loopback and nothing else."""

    quoted = json.dumps(model)
    # Without these, Vibe assumes a larger context than Ollama serves and the start of a
    # long prompt is dropped without a word.
    limits = "" if not context else (
        f"max_context_length = {context}\nauto_compact_threshold = {context * 4 // 5}\n")
    return f"""active_model = "local"
enable_telemetry = false
enable_update_checks = false
disabled_tools = ["web_search", "web_fetch"]

[[providers]]
name = "ollama"
api_base = "http://{f"[{host}]" if ":" in host else host}:{port}/v1"
api_key_env_var = ""

[[models]]
name = {quoted}
provider = "ollama"
alias = "local"
supports_images = {"true" if vision else "false"}
{limits}"""


class OllamaAcp(VibeAcp):
    """A model of this machine's Ollama, driven over ACP by `vibe-acp`.

    Vibe supplies the agent loop and the tools. It runs on its own `VIBE_HOME`, one per
    model, so the operator's Vibe settings and keys are neither read nor changed. The child gets
    an allowlisted environment, so no provider key reaches it, and the endpoint is loopback only
    (`R-OG-75.5`).
    """

    def __init__(self, workspace, command=None, transcript=None, env=None, model=None,
                 idle_limit=None, on_activity=None, home=None, endpoint=None):
        if command is None:
            command = agent_server_command("ollama")
        if command is None:
            raise WorkflowError("ollama runs need the vibe-acp executable on PATH.")
        super().__init__(workspace, command=command, transcript=transcript, env=env,
                         idle_limit=idle_limit, on_activity=on_activity)
        self.model = model or None
        self.home = home
        self.endpoint = endpoint
        self.model_served = None

    def __enter__(self):
        from .bridge import (OLLAMA_HOST, OLLAMA_PORT, loopback_refusal, ollama_context,
                             ollama_probe)
        from .sandbox import DISPLAY_VARIABLES  # lazy: the sandbox imports this module

        host, port = self.endpoint or (OLLAMA_HOST, OLLAMA_PORT)
        if loopback_refusal(host) is not None:
            raise WorkflowError(f"The ollama endpoint {host} is not a loopback address.")
        probe = ollama_probe(host=host, port=port, interval=0)
        installed = {row["name"]: row for row in (probe or {}).get("models") or []}
        if not installed:
            raise WorkflowError("Ollama did not answer, or has no model installed.")
        model = self.model or next(iter(installed))
        if model not in installed:
            raise ModelRefused(model_selection_refusal("ollama", model))
        slug = re.sub(r"[^A-Za-z0-9._-]", "_", model)
        home = Path(self.home or Path.home() / ".cache" / "acpgen" / "ollama-vibe") / slug
        home.mkdir(parents=True, exist_ok=True)
        (home / "config.toml").write_text(
            ollama_vibe_config(model, installed[model].get("vision"),
                               ollama_context(model, host=host, port=port), host, port),
            encoding="utf-8")
        allowed = CLAUDE_ENV_ALLOWED + (() if self.env is None else DISPLAY_VARIABLES)
        source = os.environ if self.env is None else self.env
        self.env = {key: source[key] for key in allowed if key in source}
        self.env["VIBE_HOME"] = str(home)
        self.model_served = model
        return super().__enter__()


class AgyAcp(VibeAcp):
    """Antigravity driven over ACP by `agy acp` (`R-OG-61.1`).

    The session layer is the one of :class:`VibeAcp` (ACP protocol v1, `session/prompt`,
    `session/cancel`); what differs is read from the session itself: the models it lists
    (`models.availableModels`), the one it serves (`models.currentModelId`, kept as
    :attr:`model_served` and recorded on the attempt, `R-OG-40`) and its modes. Nothing about
    models is written here (`R-OG-61.2`). A step that does not write runs in the `plan` mode
    (`R-OG-61.3`); `auto` is never selected. A permission request is refused in such a step.
    """

    interface = "acp adapter"
    SERVER_NAME = "agy acp"

    def __init__(self, workspace, command=None, transcript=None, env=None, model=None,
                 idle_limit=None, on_activity=None):
        if command is None:
            command = agent_server_command("agy")
        if command is None:
            raise WorkflowError("The agy executable is not installed on this machine.")
        self.workspace = workspace
        self.command = command
        self.model = model or None
        self.transcript = transcript
        self.env = env
        self.idle_limit = idle_limit
        self.on_activity = on_activity
        self.client = None
        self.last_questions = []
        self.last_message = ""
        self.model_served = None
        self.models = []
        self.write = False

    def __enter__(self):
        self.transport = AcpTransport(
            self.workspace, self.command, self.transcript, server_name=self.SERVER_NAME,
            env=self.env,
        )
        self.transport.__enter__()
        self.client = AcpClient(self.transport)
        self.client.on_request_handler = self._answer_server_request
        return self

    @staticmethod
    def _prompt_error(error):
        return agy_failure(error)

    def start_or_resume(self, previous_session, write):
        client = self.client
        self.write = bool(write)
        try:
            client.request("initialize", {
                "protocolVersion": 1,
                "clientInfo": {"name": "acp_orchestrator", "version": "1.0.0"},
            })
            if previous_session:
                client.request("session/load", {
                    "sessionId": previous_session, "cwd": str(self.workspace), "mcpServers": [],
                })
                session_id = previous_session
                result = {}
            else:
                result = client.request("session/new", {"cwd": str(self.workspace), "mcpServers": []})
                session_id = result["sessionId"]
        except WorkflowError as exc:
            raise WorkflowError(agy_failure({"message": str(exc)})) from exc
        listed = (result.get("models") or {}) if isinstance(result, dict) else {}
        self.models = [str(entry.get("modelId")) for entry in listed.get("availableModels") or []
                       if isinstance(entry, dict) and entry.get("modelId")]
        current = listed.get("currentModelId")
        self.model_served = str(current) if current else None
        if self.model and self.model != self.model_served:
            if self.models and self.model not in self.models:
                raise ModelRefused(model_selection_refusal("agy", self.model))
            try:
                client.request("session/set_model", {"sessionId": session_id, "modelId": self.model})
            except WorkflowError as exc:
                raise ModelRefused(model_selection_refusal("agy", self.model)) from exc
            self.model_served = self.model
        mode = AGY_WRITE_MODE if write else AGY_READ_ONLY_MODE
        try:
            client.request("session/set_mode", {"sessionId": session_id, "modeId": mode})
        except WorkflowError as exc:
            if not write:
                # A read-only step that cannot be put in `plan` mode does not run (`R-OG-61.3`).
                raise WorkflowError(
                    f"agy could not enter its {AGY_READ_ONLY_MODE} mode, so this read-only step did not run."
                ) from exc
        return session_id

    @staticmethod
    def _outcome(stop_reason, agent_message):
        if stop_reason == "cancelled":
            return "stopped", "agy confirmed cancellation. Resume to continue this session.", []
        if stop_reason not in ("end_turn", None):
            return "failed", f"agy ended the prompt with stopReason {stop_reason}.", []
        outcome = parse_outcome(agent_message)
        if outcome is None:
            return "failed", "agy did not return a structured result.", []
        return ("passed" if outcome["ok"] else "failed"), outcome["summary"], outcome_questions(outcome)


#: The environment a Claude child receives (`R-OG-32.4`): one allowlist, applied even
#: without a sandbox row, so no credential-bearing variable of the console reaches
#: it. The CLI uses the operator's own sign-in, found through ``HOME``.
CLAUDE_ENV_ALLOWED = (
    "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "PATH", "LANG", "LC_ALL", "LC_CTYPE",
    "TMPDIR", "TMP", "TEMP", "SYSTEMROOT", "COMSPEC", "PATHEXT", "TERM", "SHELL", "USER", "LOGNAME",
)
CLAUDE_TOOLS_WRITE = ("Read", "Edit", "Write", "Glob", "Grep", "Bash")


def claude_environment(environ=None):
    """The allowlisted environment of a Claude child (`R-OG-32.4`)."""

    source = os.environ if environ is None else environ
    return {key: source[key] for key in CLAUDE_ENV_ALLOWED if key in source}


class Claude(Watched):
    """The Claude Code CLI driven through its headless stream-json mode (`R-OG-32.2`).

    Same surface as the other backends. One child per attempt: the prompt goes in
    as one stream-json user line and stdin is then closed (the child reads no
    other input), events come back as NDJSON, and the ``result`` event carries the
    final message that `parse_outcome` reads. An implement step may edit files in
    the workspace; any other step runs in plan mode. Permission prompts are never
    answered by a host (``--permission-prompts none``), so what is not allowed is
    denied, not asked.
    """

    interface = CLAUDE_INTERFACE
    on_message = None

    def __init__(self, workspace, command=None, transcript=None, env=None, model=None,
                 write=False, idle_limit=None, on_activity=None):
        if command is None:
            command = agent_server_command("claude")
        if command is None:
            raise WorkflowError("The Claude Code CLI is not installed on this machine.")
        self.workspace = workspace
        import uuid

        self.session_id = str(uuid.uuid4())
        extra = ["--session-id", self.session_id, "--permission-prompts", "none"]
        if write:
            extra += ["--permission-mode", "acceptEdits", "--allowedTools", *CLAUDE_TOOLS_WRITE]
        else:
            extra += ["--permission-mode", "plan"]
        if model:
            # `R-OG-20.3`: the step's own model, on this agent's command line.
            extra += list(model_argument("claude", model))
        self.command = [*command, *extra]
        self.transcript = transcript
        self.env = client_environment(claude_environment() if env is None else env)
        self.idle_limit = idle_limit
        self.on_activity = on_activity
        self.transport = None
        self.last_questions = []
        self.last_message = ""
        self.model_served = None

    @property
    def process(self):
        return self.transport.process if self.transport is not None else None

    @property
    def notifications(self):
        return []

    def __enter__(self):
        self.transport = AcpTransport(
            self.workspace, self.command, self.transcript, server_name="Claude Code",
            env=self.env,
        )
        self.transport.__enter__()
        return self

    def __exit__(self, *exc):
        self.transport.__exit__(*exc)

    def start_or_resume(self, previous_session, write):
        # A resumed step starts a fresh session: its prompt tells the agent to inspect
        # the partial work, which is all a resume needs here.
        return self.session_id

    def run(self, session_id, prompt, stopped, record_turn):
        transport = self.transport
        record_turn(session_id)
        transport.send({"type": "user", "message": {"role": "user", "content": prompt}})
        try:
            transport.process.stdin.close()  # the one line, then EOF
        except (BrokenPipeError, OSError):
            pass
        started = monotonic()
        last_heartbeat = started
        stop_deadline = None
        assistant_text = ""
        held = None  # an unstructured result, kept while a later one may follow
        clock = self._start_clock()
        while True:
            now = monotonic()
            if now - last_heartbeat >= HEARTBEAT_SECONDS:
                print(f"session {session_id}: still running ({int(now - started)}s elapsed), "
                      f"{clock.describe()}", flush=True)
                last_heartbeat = now
            idle = self._idle_failure(clock)
            if idle is not None:
                return idle
            if stopped() and stop_deadline is None:
                try:
                    transport.process.terminate()  # own child only, by its own handle
                except OSError:
                    pass
                stop_deadline = monotonic() + 30
            if stop_deadline is not None and monotonic() >= stop_deadline:
                raise WorkflowError("Claude did not confirm the interruption. Check for partial work.")
            try:
                message = transport.receive(0.25)
            except Empty:
                continue
            except WorkflowError:
                if stop_deadline is not None:
                    self.last_message = assistant_text
                    return "stopped", "Claude was interrupted. Resume to continue this step."
                if held is not None:
                    return held  # the stream ended: the last result is the answer
                raise
            kind = message.get("type")
            initialised = kind == "system" and message.get("subtype") == "init"
            if initialised and self._baseline is None:
                self._take_baseline()
            self._hear(clock, claude_doing(message))
            if self.on_message is not None:
                self.on_message(message)  # `R-OG-64.1`: the delegation tracker reads each record
            if initialised:
                self.model_served = message.get("model") or self.model_served
            elif kind == "assistant":
                for block in (message.get("message") or {}).get("content") or []:
                    if isinstance(block, dict) and block.get("type") == "text":
                        assistant_text += block.get("text", "")
            elif kind == "result":
                usage = message.get("modelUsage")
                if isinstance(usage, dict) and usage:
                    self.model_served = next(iter(usage))
                text = message.get("result")
                self.last_message = text if isinstance(text, str) and text else assistant_text
                status, result, self.last_questions = self._outcome(message, self.last_message)
                if result != NO_STRUCTURED_RESULT:
                    return status, result
                # Background subagents make Claude emit one result per wake-up; the
                # first may only announce them. Read on to the last one.
                held = (status, result)

    @staticmethod
    def _outcome(message, text):
        if message.get("is_error") and str(message.get("result", "")).startswith(CLAUDE_MODEL_REFUSAL):
            raise ModelRefused(message["result"])  # `R-OG-80.4`: a retry cannot help
        if message.get("is_error") or str(message.get("subtype", "success")) != "success":
            reason = text.strip() if isinstance(text, str) and text.strip() else (
                f"Claude ended the turn with {message.get('subtype', 'an error')}.")
            return "failed", reason, []
        outcome = parse_outcome(text)
        if outcome is None:
            return "failed", NO_STRUCTURED_RESULT, []
        return ("passed" if outcome["ok"] else "failed"), outcome["summary"], outcome_questions(outcome)
