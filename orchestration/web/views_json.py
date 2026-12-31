"""Every projection the served tier answers, in one module (`R-OG-5.9`).

One source of field names, and one source of decision-bearing values: this
module projects what :mod:`orchestration.views` decided and never re-decides it.
The state word of a run comes from :func:`orchestration.views.run_state`, the
step history text from :func:`orchestration.views.history_text`, the transcript
from :func:`orchestration.views.transcript_text`, and the questions block from
:func:`orchestration.views.questions_text` - so a page, an `/api/*` consumer and
the console verb print the same bytes for the same row.

**It receives an opener and never opens one.** Every function takes a
:class:`orchestration.web.reader.ReadOnlyStore`; no module here imports
`sqlite3`, `socket`, `http`, `state` or `mcp`, and `tests/test_web_read_api.py`
asserts that set with an AST scan rather than with a grep. The refusal class it
catches is reached through :mod:`orchestration.views`, which is where the console
publishes it - never by importing the writable store's module.

**Redaction happens here too** (`R-OG-8.3`): every free-text value is masked at
projection, on top of the masking the writer already applied, because a
transcript or a question row written before a rule landed still carries its
secret in its record.

The four mirror slugs of `R-OG-5.8` are :data:`MIRROR_SLUGS`: they are the
read-only MCP tools of :mod:`orchestration.mcp`, served from the same opener with
the same redaction. The ten tools this surface does not mirror are not route
rows at all - `/api/mcp/<other>` answers `404`.
"""

import calendar
import datetime
import html
import json
import os
import re
import time
from pathlib import Path

from .. import pins, views
from ..transcripts import redact_text

WorkflowError = views.WorkflowError

#: The four read-only MCP tools this surface mirrors (`R-OG-5.8`), with the
#: parameter each one needs. A name outside this map is `404`.
MIRROR_SLUGS = {
    "runs_list": (),
    "status": ("run",),
    "show": ("run", "step"),
    "transcript": ("run",),
}

#: The MCP tool each mirror slug stands for (`R-OG-5.8`). The slug is the short
#: name a route carries; the tool name is what `orchestration.mcp.TOOLS` declares,
#: and the four are read-only.
MIRROR_TOOL_NAMES = {
    "runs_list": "orchestration_list_runs",
    "status": "orchestration_status",
    "show": "orchestration_show",
    "transcript": "orchestration_transcript",
}

#: The field names of one `runs` row, in print order (`R-OG-5.1`).
RUN_FIELDS = ("id", "kind", "request", "phase", "phase_source", "created", "paused",
              # `R-OG-21.3`: the branch the run began on, and how it was named.
              "branch", "branch_source", "checkout")

#: The field names of one step in a run's status (`R-OG-5.2`).
STEP_FIELDS = (
    "name", "ordinal", "status", "current_attempt", "started", "thread_id",
    "turn_id", "finished", "result", "agent", "model",
)

#: The field names of one attempt row (`R-OG-5.3`).
ATTEMPT_FIELDS = (
    "id", "step", "status", "started", "finished", "thread_id", "turn_id",
    "result", "agent", "model",
)

#: The seven provider cards of `R-OG-12.1`, in the order the page renders them.
PROVIDER_SLUGS = (
    "anthropic", "google", "openai", "mistral", "openrouter", "qwen", "kimi",
)

#: The label each card carries, in the words of the specification.
PROVIDER_LABELS = {
    "anthropic": "Anthropic (Claude Code)",
    "google": "Google (Antigravity)",
    "openai": "OpenAI (Codex CLI)",
    "mistral": "Mistral (Vibe CLI)",
    "openrouter": "OpenRouter (through OpenCode)",
    "qwen": "Qwen Code (Alibaba)",
    "kimi": "Kimi Code (Moonshot AI)",
}

#: The two authentication modes of `R-OG-12.2`, and the one the Codex CLI admits.
AUTH_SUBSCRIPTION = "subscription"
AUTH_KEY = "api_key"
AUTH_MODES = (AUTH_SUBSCRIPTION, AUTH_KEY)
SUBSCRIPTION_ONLY = ("openai",)

#: The operator's two provider choices (`R-OG-22.1`), one owner-only sidecar per
#: card plus the selection, under the console root and never in a provider CLI's
#: own configuration file. The layout is stated once, here; the write service
#: writes through `choice_path`/`selection_path` so reader and writer agree.
PROVIDER_CHOICE_DIRECTORY = "providers"
PROVIDER_SELECTION_FILE = "selected.json"
PROVIDER_CHOICE_VERSION = 1

#: The two state words of `R-OG-12.1`.
PROVIDER_CONNECTED = "Connected"
PROVIDER_READY = "Ready for agents"

#: The key area's masked form: one literal for every seeded key state (`12.3`).
KEY_MASK = "********"

#: What a card renders where nothing is measured (`R-OG-35.4`, `R-OG-36.4`): the
#: words, never a bare dash and never an image the host does not run.
NOT_REPORTED = "not reported"

#: The host command a card shows as inert text - a placeholder, never a value.
PROVIDER_KEY_COMMANDS = {
    "anthropic": "export ANTHROPIC_API_KEY=" + KEY_MASK,
    "google": "export GOOGLE_API_KEY=" + KEY_MASK,
    "mistral": "export MISTRAL_API_KEY=" + KEY_MASK,
    "openrouter": "export OPENROUTER_API_KEY=" + KEY_MASK,
    "qwen": "export DASHSCOPE_API_KEY=" + KEY_MASK,
    "kimi": "export MOONSHOT_API_KEY=" + KEY_MASK,
}

#: The sign-in instructions of a card that is not connected yet (`R-OG-12.7`).
PROVIDER_SIGN_IN = {
    "qwen": "Run qwen in a WSL terminal to sign in.",
    "kimi": "Run kimi login --region global in a WSL terminal to sign in.",
}

#: The Ollama API address, rendered as text: no scheme, because it is loopback
#: only and carries no authentication (`R-OG-13.2`).
OLLAMA_API_TEXT = "127.0.0.1:11434/v1"

#: The two scope words of `R-OG-13.4`.
#: What "Measure" says of a local model, in the words of `R-OG-75`.
VERDICT_STEP = "can hold a step"
VERDICT_TOOLS = "tools only: its steps are likely to fail"
VERDICT_DISCUSSION = "Discussions only"
VERDICT_UNMEASURED = "not measured"

#: The reading sidecars (`RD-273`): one directory, one file per provider, and the
#: version a file must carry to be a reading of this build rather than a forgery.
USAGE_DIRECTORY = "usage"
READING_VERSION = 2
#: The closed window set of the on-disk data file (`R-OG-17.1`). A CLI-sourced reading
#: carries any label the CLI states (`R-OG-36.1`), so this set gates the disk source only.
USAGE_WINDOWS = ("session", "weekly_all", "seven_day", "monthly")
#: The source word a CLI reading carries; the same text as `bridge.SOURCE_CLI`, which a
#: test compares, because this module imports no path or process module (`R-OG-17.1`).
CLI_SOURCE = "cli status"
OLLAMA_MEASUREMENTS = "ollama"
MEASUREMENTS_FILE = "models.json"

#: What a card says when no reading was recorded (`R-OG-17.3`), and the label the
#: hub's own measure carries (`R-OG-12.5`).
NO_READING = "the source could not be read: no usage reading is recorded yet."
ESTIMATE_LABEL = "estimate"
ESTIMATE_SOURCE = "the hub's own measure"
ESTIMATE_FIELDS = ("tokens_used", "estimate", "runs")

#: The seeded host snapshot's file name under the console state root (`RD-73`).
HOST_STATE_FILE = "host_state.json"

#: The card's reason while Ollama does not answer on loopback (`R-OG-35.1`); the
#: probe in `bridge.py` carries the same sentence.
OLLAMA_CLOSED_REASON = "Ollama does not answer on 127.0.0.1:11434 (loopback only)."

#: The five refusal rows of `R-OG-13.5` that v2.4.0 carried, retired by `S1-46`:
#: each clause now renders a measured value or a disabled control with its reason,
#: so no row names it any more. The tuple stays, empty, because the scan that
#: proves a planted row reddens compares against it (`R-OG-13.5`'s Check).
REFUSAL_CLAUSES = ()

REFUSAL_LITERAL = "not in this build"

#: The banner `R-OG-7.4` fixes: read-only, shown only when the pin moved.
PIN_MOVED_TEXT = "pin: moved (re-pin required)"

#: The quality dimension each `agents/<id>.md` profile gates, in the words of the
#: role table of `AGENTS.md`. One source, so the page and the API agree, and an
#: id outside the table renders `not declared` rather than a silent guess.
PROFILE_DIMENSIONS = {
    "team_lead": "delivery",
    "analyst": "requirements",
    "architect": "architecture",
    "spec_specialist": "specification",
    "itso": "security",
    "dba_dwh_specialist": "data",
    "developer": "implementation",
    "tester": "verification",
    "documentalist": "documentation",
    "ux_analyst": "UX",
    "ui_designer": "UI",
    "operator_delegate": "delivery",
}

#: What a profile whose id the table does not know renders.
PROFILE_UNDECLARED = "not declared"

#: The state word a card reads when its CLI was not found (`R-OG-12.8`).
PROVIDER_NOT_INSTALLED = "Not installed"
#: Where the detection looked, in the clause's own order, as one sentence the card
#: prints. The service does not run in an interactive shell, so `~/.local/bin` is
#: searched beside `PATH` or a stub installed there would never be found.
PROVIDER_LOOKED = (
    "the service's PATH and the user's standard install directories "
    "(~/.local/bin, /usr/local/bin)"
)
#: The executable the detection looks for, one per card (`R-OG-12.1`, `R-OG-12.8`).
#: **One literal for the three tables** that name a client's executable - detection
#: here, the usage probe and "Test" in `orchestration/bridge` - so a rename lands in
#: one place (`F18`: `google`'s model command still named `antigravity`, which no
#: vendor ships, while its card read "installed" through `agy`).
PROVIDER_EXECUTABLES = {
    "anthropic": "claude",
    "google": "agy",
    "openai": "codex",
    "mistral": "vibe",
    "openrouter": "opencode",
    "qwen": "qwen",
    "kimi": "kimi",
}
#: The other names a client ships under, searched after the one above. `google`'s
#: client ships as `agy` on this host (a single ELF binary whose own strings name
#: Antigravity), and the older `antigravity` name is still searched so a machine
#: that has that one installed reads "installed" (`RS-445`).
PROVIDER_ALIASES = {"google": ("antigravity",)}
#: The executable name(s) of each provider's CLI, in the order detection tries
#: them: the provider's own executable first, then its aliases.
PROVIDER_CLI_NAMES = {
    slug: (name,) + PROVIDER_ALIASES.get(slug, ())
    for slug, name in PROVIDER_EXECUTABLES.items()
}
#: How to install each CLI, in one sentence the card prints when it is absent
#: (`R-OG-12.8`'s "how to install it"). A card with no entry says where to read the
#: provider's own instructions rather than inventing a command.
PROVIDER_INSTALL = {
    "anthropic": "npm install -g @anthropic-ai/claude-code",
    "google": "npm install -g antigravity",
    "openai": "npm install -g @openai/codex",
    "mistral": "pip install mistral-vibe",
    "openrouter": "npm install -g opencode-ai",
    "qwen": "npm install -g @qwen-code/qwen-code",
    "kimi": "pip install kimi-cli",
}
PROVIDER_INSTALL_FALLBACK = "see the provider's own installation instructions"


def detect_cli(slug, environ=None, home=None):
    """The path of one provider's CLI, or ``""`` when it is not on this machine.

    `R-OG-12.8`: `PATH` of the service's own environment **and** the user's
    standard install directories, because the service does not run in an
    interactive shell and so never sees a shell profile's additions. One stat per
    candidate directory: nothing is executed and nothing leaves the machine.
    """

    names = PROVIDER_CLI_NAMES.get(slug) or ()
    if not names:
        return ""
    environ = os.environ if environ is None else environ
    base = Path(home) if home else Path.home()
    directories = [str(entry) for entry in environ.get("PATH", "").split(os.pathsep) if entry]
    directories += [str(base / ".local" / "bin"), "/usr/local/bin", "/opt/homebrew/bin"]
    suffixes = ("", ".exe") if os.name == "nt" else ("",)
    for name in names:
        for directory in directories:
            for suffix in suffixes:
                candidate = Path(directory) / f"{name}{suffix}"
                try:
                    if candidate.is_file():
                        return str(candidate)
                except OSError:
                    continue
    return ""


def mask(value):
    """One free-text value, masked at read (`R-OG-8.3`); `None` stays `None`."""

    if value is None:
        return None
    return redact_text(str(value))


def _row(row, fields):
    """The named fields of one SQLite row, masked where they are free text.

    A field the row does not carry is omitted rather than invented: the read tier
    opens a store without migrating it (`R-OG-5.10`), so a row written by an
    earlier release has no branch column and the page says `not recorded` instead
    of this projection claiming a value nobody wrote.
    """

    return {name: mask(row[name]) if name in FREE_TEXT else row[name]
            for name in fields if name in row.keys()}


#: The fields whose value is operator or agent text, so redaction applies.
FREE_TEXT = frozenset({"request", "result", "text", "label", "thread_id", "turn_id"})


def escaped(value):
    """The one HTML escaper of this module: quote-safe, `None` becomes empty."""

    return html.escape("" if value is None else str(value), quote=True)


#: The state words of one run that the overview counts together (`R-OG-48.1`, D6).
def backends_kinds():
    """The agent kinds a run can be driven by, from the one closed set (`R-OG-40.1`)."""

    from .. import backends

    return backends.AGENT_KINDS


ACTIVE_STATES = ("running", "stop requested")
FAILED_STATES = ("failed", "needs inspection", views.DELIVERY_FAILED_STATE)
WAITING_STATES = ("awaiting approval", views.WAITING_STATE)
#: The five node states of the Agent Activity Map (`R-OG-48.2`): a word, a shape and a colour.
NODE_STATES = ("failed", "running", "waiting", "passed", "idle")
#: Longest request or error text a table cell or a panel shows, in characters.
EXCERPT = 120
#: The most nodes one column of the map draws; the rest are counted, never hidden silently.
MAP_COLUMN_CAP = 12
NOT_RECORDED_WORD = "not recorded"


def _get(row, key):
    """One column of a row, or ``None`` when an older store has not got it."""

    return row[key] if key in row.keys() else None


def _excerpt(text, limit=EXCERPT):
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "\u2026"


def _step_node_state(status):
    """The map's state word of one step: failed, running, waiting, passed or idle."""

    if status in ("failed", "uncertain"):
        return "failed"
    if status == "running":
        return "running"
    if status in ("passed",):
        return "passed"
    if status in ("pending", "stopped"):
        return "idle"
    return "waiting"


def _merge_state(states):
    """One node's state from its steps: the most urgent wins (failures first)."""

    for word in NODE_STATES:
        if word in states:
            return word
    return "idle"


def project_label(run):
    """The project a run belongs to as the list and the page name it (`R-OG-88.3`)."""

    from .. import projects

    return mask(projects.label(run["project"] if "project" in run.keys() else None))


def run_facts(store, run):
    """What one run's row of the overview shows, all of it read from the store (`R-OG-48.1`).

    The agent and the model are those of the step the run is at (the current step, or the
    last one of a finished run), by the rule of :func:`attempt_choice_text`. The duration
    is the span from the first recorded start to the last recorded finish, never the real
    clock, so a figure is a function of the store alone.
    """

    state, current = views.run_state(store, run["id"])
    steps = store.steps(run["id"])
    started = [step["started"] for step in steps if step["started"]]
    finished = [step["finished"] for step in steps if step["finished"]]
    duration = elapsed_seconds(min(started), finished) if started and finished else None
    at = current if current is not None else (steps[-1] if steps else None)
    agent = model = None
    if at is not None:
        attempt = store.attempt(at["current_attempt"]) if at["current_attempt"] else None
        attempt = attempt or {}
        agent = attempt.get("agent") or _get(at, "agent") or (
            run["kind"] if run["kind"] in backends_kinds() else None)
        model = attempt.get("model") or _get(at, "model") or attempt.get("model_resolved")
    questions = len(store.questions(run["id"]))
    step_name = at["name"] if at is not None else None
    return {
        "id": run["id"], "kind": run["kind"], "phase": views.phase_label(run["phase"]),
        "created": run["created"], "state": state, "steps": steps,
        # `R-OG-88.3`: the project each run belongs to, by folder name only.
        "project": project_label(run),
        "request": _excerpt(mask(run["request"])),
        "agent": agent or NOT_RECORDED_WORD,
        "model": model or (MODEL_NOT_REPORTED if agent else NOT_RECORDED_WORD),
        "duration": duration,
        "duration_text": views.duration_words(duration),
        "questions": questions,
        "step": step_name or NOT_RECORDED_WORD,
        "blocker": blocker_text(state, questions, step_name, views.delivery_failure(run)),
    }


def delivery_detail(store, run, state):
    """`R-OG-85.2` for a failed delivery; `R-OG-97` for one already on the default branch (no retry command)."""

    if state == views.DELIVERY_FAILED_STATE:
        return views.delivery_failure(run)
    if state == views.DELIVERED_BY_HAND_STATE:
        found = views.delivered_by_hand(store, run)
        failure = views.delivery_failure(run) or {}
        return {"reason": failure.get("reason"), "commit": found["commit"], "merged_as": found["merged_as"],
                "branch": found["branch"], "command": None}
    return None


def blocker_text(state, questions, step, delivery=None):
    """What blocks a run, in words (`R-OG-54.2`); ``none`` when nothing does."""

    if questions:
        return f"{questions} open question" + ("" if questions == 1 else "s")
    if state == "awaiting approval":
        return "awaits your approval"
    if state == views.WAITING_STATE:
        return "waits for the usage limit to reset"
    if state == views.DELIVERY_FAILED_STATE:
        if delivery:
            return f"{state}: {views.delivery_failure_text(delivery)}"
        return f"{state}; run: {views.DELIVERY_RETRY_COMMAND}"
    if state == "failed":
        return f"step {step} failed" if step else "failed"
    if state == "needs inspection":
        return f"step {step} needs inspection" if step else "needs inspection"
    if state in ("stopped", "stop requested"):
        return state
    return "none"


def run_rank(fact):
    """The order group of `R-OG-54.2`: running or waiting (0), failed (1), completed (2)."""

    if fact["questions"]:
        return 0
    if fact["state"] in FAILED_STATES:
        return 1
    return 2 if fact["state"] in ("completed", views.DELIVERED_BY_HAND_STATE) else 0


#: The urgency of a state, most urgent first, for the State column's sort (`R-OG-65.2`).
STATE_URGENCY = (
    "needs inspection", "failed", views.DELIVERY_FAILED_STATE, "awaiting approval", views.WAITING_STATE,
    "running", "stop requested", "pending", "stopped", "completed",
)
#: A cell that says only that it holds no value sorts after every value (`R-OG-65.2`).
NO_VALUE_WORDS = ("", "none", "not recorded", "not finished", "-")
#: The columns of the Runs list that sort, in column order, and the ones sorted by number.
SORT_COLUMNS = (
    ("state", "State"), ("run", "Run"), ("request", "Request"), ("step", "Step"),
    ("agent", "Agent"), ("blocker", "Blocked by"), ("created", "Created"),
    ("duration", "Duration"),
)
NUMERIC_SORT = ("state", "duration")
#: `R-OG-65.1`: the order the page and the poll serve, before any column is chosen.
DEFAULT_SORT = ("created", "descending")


def state_urgency(fact):
    """The urgency rank of a run: an open question counts as awaiting the operator."""

    state = "awaiting approval" if fact["questions"] else fact["state"]
    return STATE_URGENCY.index(state) if state in STATE_URGENCY else len(STATE_URGENCY)


def sort_keys(fact):
    """``{column: value}`` for the sort of the Runs list (`R-OG-65.2`), as strings.

    The server writes them on the cells (`data-sort`) and the poll carries them, so the page
    and the script sort by the same values: a duration by its seconds (``59 min 20 s`` before
    ``1 h 5 min``), a date by its instant, the state by urgency; a missing value is ``""``.
    """

    def text(value):
        value = str(value or "").strip().lower()
        return "" if value in NO_VALUE_WORDS else value

    duration = fact["duration"]
    return {
        "state": str(state_urgency(fact)),
        "run": text(fact["id"]),
        "request": text(fact["request"]),
        "step": text(fact["step"]),
        "agent": text(fact["agent"]),
        "blocker": text(fact["blocker"]),
        "created": text(fact["created"]),
        "duration": "" if duration is None else str(int(duration)),
    }


def is_waiting(fact):
    """Whether the overview counts the run as waiting: an open question or a waiting state."""

    return bool(fact["questions"] or fact["state"] in WAITING_STATES)


def runs_overview(facts):
    """The state of the whole environment (`R-OG-48.1`), counted from ``facts``.

    * active: runs whose state is `running` or `stop requested`; completed: `completed`;
      failed: every word of `FAILED_STATES` (`failed`, `needs inspection`, `completed, delivery failed`);
    * waiting: runs with an open question, or `awaiting approval`, or `waiting for usage limit`
      (D6 of run 9044db6c9e39: "pending" is waiting for the operator or on a usage limit);
    * average duration: the mean of the durations of the completed runs, whole seconds, or
      `None` when no run has completed;
    * first: the run that needs the operator first, by creation order: one with an open
      question, else one awaiting approval or a reset, else a failed one.
    """

    states = [fact["state"] for fact in facts]
    done = [fact["duration"] for fact in facts
            if fact["state"] == "completed" and fact["duration"] is not None]
    first = None
    for reason, test in (
        ("has an open question", lambda f: f["questions"] > 0),
        ("awaits your approval", lambda f: f["state"] == "awaiting approval"),
        ("waits for a usage limit to reset", lambda f: f["state"] == views.WAITING_STATE),
        ("failed", lambda f: f["state"] in FAILED_STATES),
    ):
        match = next((f for f in facts if test(f)), None)
        if match is not None:
            first = {"id": match["id"], "reason": reason}
            break
    return {
        "total": len(facts),
        "active": sum(1 for s in states if s in ACTIVE_STATES),
        "completed": sum(1 for s in states if s in ("completed", views.DELIVERED_BY_HAND_STATE)),
        "failed": sum(1 for s in states if s in FAILED_STATES),
        "waiting": sum(1 for f in facts if f["questions"] or f["state"] in WAITING_STATES),
        "average_duration": int(sum(done) / len(done)) if done else None,
        "average_text": views.duration_words(int(sum(done) / len(done))) if done else None,
        "first": first,
    }


#: The Agent Activity Map is drawn on a fixed grid so the server and the script place a
#: node the same way: three columns, a box of 224 x 40 units and a 12 unit gap.
MAP_COLUMNS = (("agent", "Agents", 0), ("model", "Models", 268), ("provider", "Providers", 536))
MAP_BOX = (224, 40)
MAP_GAP = 12
MAP_TOP = 24


def activity_map(facts, selected_provider=None):
    """The Agent Activity Map of ``facts`` (`R-OG-48.2`): nodes, links, never a guess.

    A node is an agent, a model or a provider in use. A link joins an agent and a model
    **only** where one step of the store records that pair; a provider is drawn when the
    console's own choice names it, and carries no link, because no table records which
    provider served a step. A node's state is the most urgent of its steps (failures sort
    first), its runs and steps are listed for the inspection panel, and a failed step shows
    the start of its error with the link to its transcript.
    """

    nodes, pairs = {}, {}

    def node(kind, name):
        key = f"{kind}:{name}"
        return nodes.setdefault(key, {
            "id": key, "kind": kind, "label": name, "states": [], "runs": [], "steps": [],
            "errors": [],
        })

    for fact in facts:
        for step in fact["steps"]:
            agent = _get(step, "agent") or (
                fact["kind"] if fact["kind"] in backends_kinds() else None)
            model = _get(step, "model")
            if not agent:
                continue
            state = _step_node_state(step["status"])
            used = [node("agent", agent)]
            if model:
                used.append(node("model", model))
                link = pairs.setdefault((f"agent:{agent}", f"model:{model}"), [])
                link.append(state)
            for item in used:
                item["states"].append(state)
                if fact["id"] not in item["runs"]:
                    item["runs"].append(fact["id"])
                item["steps"].append({"run": fact["id"], "step": step["name"],
                                      "status": step["status"], "state": state})
                if state == "failed":
                    item["errors"].append({
                        "run": fact["id"], "step": step["name"],
                        "text": _excerpt(mask(_get(step, "result")), 160) or NOT_RECORDED_WORD,
                    })
    if selected_provider:
        item = node("provider", selected_provider)
        item["states"].append("idle")
    columns = {}
    for kind, _title, x in MAP_COLUMNS:
        members = [n for n in nodes.values() if n["kind"] == kind]
        members.sort(key=lambda n: (NODE_STATES.index(_merge_state(n["states"])), n["label"]))
        columns[kind] = (members[:MAP_COLUMN_CAP], len(members) - len(members[:MAP_COLUMN_CAP]))
    out_nodes = []
    for kind, _title, x in MAP_COLUMNS:
        for index, item in enumerate(columns[kind][0]):
            out_nodes.append({
                "id": item["id"], "kind": kind, "label": item["label"],
                "state": _merge_state(item["states"]),
                "x": x, "y": MAP_TOP + index * (MAP_BOX[1] + MAP_GAP),
                "w": MAP_BOX[0], "h": MAP_BOX[1],
                "runs": item["runs"], "steps": item["steps"], "errors": item["errors"],
            })
    placed = {n["id"]: n for n in out_nodes}
    links = []
    for (source, target), states in sorted(pairs.items()):
        if source in placed and target in placed:
            a, b = placed[source], placed[target]
            links.append({
                "from": source, "to": target, "state": _merge_state(states),
                "d": f"M{a['x'] + a['w']} {a['y'] + a['h'] // 2} C{a['x'] + a['w'] + 22} "
                     f"{a['y'] + a['h'] // 2} {b['x'] - 22} {b['y'] + b['h'] // 2} "
                     f"{b['x']} {b['y'] + b['h'] // 2}",
            })
    rows = max([len(columns[kind][0]) for kind, _t, _x in MAP_COLUMNS] or [0])
    return {
        "columns": [{"kind": kind, "title": title if columns[kind][0] else f"{title}: none recorded",
                     "x": x, "more": columns[kind][1]}
                    for kind, title, x in MAP_COLUMNS],
        "nodes": out_nodes, "links": links,
        "width": MAP_COLUMNS[-1][2] + MAP_BOX[0],
        "height": MAP_TOP + max(rows, 1) * (MAP_BOX[1] + MAP_GAP),
    }


def runs(store, provider=None):
    """`GET /api/runs`: see :func:`runs_data`; this is its JSON payload."""

    return runs_data(store, provider)[1]


def runs_data(store, provider=None):
    """``(facts, payload)``: the one computation behind `GET /api/runs` and the Runs page.

    `GET /api/runs`: every run with its id, kind, intention, phase, state and date.

    The state word is the one :func:`orchestration.views.run_state` decides, so a
    poll that rewrites the page's State column writes the value the server
    rendered and never the phase word (`R-OG-6.1`). v2.9.0 adds read-only values
    computed from the store: the request, the agent and model of the run's current step,
    its duration, the overview of the whole environment (`R-OG-48.1`) and the Agent
    Activity Map (`R-OG-48.2`); nothing is written and nothing is simulated.
    """

    # `R-OG-65.1` (amending `R-OG-54.2`): newest created first whatever the state; the page and
    # the poll read this one order, and the column sort of `R-OG-65.2` works on top of it.
    pairs = [(run, run_facts(store, run)) for run in store.list_runs()]
    pairs.sort(key=lambda pair: (pair[1]["created"] or "", pair[1]["id"]), reverse=True)
    facts = [fact for _run, fact in pairs]
    rows = []
    for run, fact in pairs:
        rows.append(_row(run, RUN_FIELDS) | {
            "phase": fact["phase"],
            "project": fact["project"],
            "state": fact["state"],
            "request": fact["request"],
            "step": fact["step"],
            "agent": fact["agent"],
            "model": fact["model"],
            "blocker": fact["blocker"],
            "duration": fact["duration"],
            "duration_text": fact["duration_text"],
            "questions": fact["questions"],
            "waiting": is_waiting(fact),
            "sort": sort_keys(fact),
        })
    return facts, {
        "count": len(rows), "runs": rows,
        "overview": runs_overview(facts),
        "map": activity_map(facts, provider),
    }


def role_pairs(run):
    """``[{"role", "agent", "model", "choice_text"}]`` for one run (`R-OG-20.7`).

    Each role the run was launched with, in role order, with the pair it carries.
    A run that named no role answers an empty list, so the page renders no table
    at all rather than an empty one - and a role a later run does not name reads
    "uses the step's pair" on the page, which is the clause's own fallback.
    """

    raw = run["role_choices"] if "role_choices" in run.keys() else None
    if not raw:
        return []
    try:
        pairs = json.loads(raw)
    except (TypeError, ValueError):
        return []
    if not isinstance(pairs, dict):
        return []
    rows = []
    for role in sorted(pairs):
        pair = pairs[role] if isinstance(pairs[role], list) else []
        agent = pair[0] if len(pair) > 0 else None
        model = pair[1] if len(pair) > 1 else None
        rows.append({
            "role": role,
            "agent": agent,
            "model": model,
            "choice_text": choice_text(agent, model),
        })
    return rows


def run_detail(store, run_id):
    """`GET /api/runs/{id}`: the state word plus every step, decision included.

    Each step carries its attempt count, its derived duration and whether it is
    the current one (`R-OG-19.1`), and the rows are ordered by
    :data:`AGENT_STEP_ORDER` - the console's own six steps - rather than by the
    order a listing happens to return. A duration with no finished timestamp is
    `None`, never `0`.
    """

    state, current = views.run_state(store, run_id)
    run = store.run(run_id)
    steps = []
    for step in store.steps(run_id):
        row = {name: step[name] for name in STEP_FIELDS if name in step.keys()}
        row["attempt_count"] = len(store.history(run_id, step["name"]))
        row["duration"] = step_duration(row)
        row["duration_text"] = views.duration_words(row["duration"])
        row["current"] = current is not None and current["name"] == step["name"]
        steps.append(row)
    for row in steps:
        row["choice_text"] = (NO_AGENT if row["name"] == "approval" and not row.get("agent") else choice_text(row.get("agent"), row.get("model")))
        attempt_id = row.get("current_attempt")
        attempt = store.attempt(attempt_id) if attempt_id else None
        if attempt is not None and row["name"] != "approval":
            row["choice_text"] = attempt_choice_text(attempt, row, run)
    steps.sort(key=lambda row: (
        AGENT_STEP_ORDER.index(row["name"]) if row["name"] in AGENT_STEP_ORDER
        else len(AGENT_STEP_ORDER),
        row.get("ordinal") if isinstance(row.get("ordinal"), int) else 0,
    ))
    return {
        "run": _row(run, RUN_FIELDS) | {"phase": views.phase_label(run["phase"])},
        "state": state,
        # `R-OG-50.4`: when a run waiting on a usage limit resumes, else `None`.
        "resume_at": (views.waiting_until(run).astimezone(datetime.timezone.utc)
                      .isoformat(timespec="seconds")
                      if state == views.WAITING_STATE else None),
        # `R-OG-85.2`: the masked git message, the waiting commit and the retry command.
        "delivery": delivery_detail(store, run, state),
        "project": project_label(run),
        "role_pairs": role_pairs(run),
        "current_step": current["name"] if current is not None else None,
        "steps": steps,
    }


#: What a step or an attempt that recorded no agent and model says. `R-OG-20.3`
#: asks the page to show who produced each attempt; a run created before the pair
#: existed answers `not recorded` rather than showing a choice it never had.
NOT_RECORDED = "not recorded"
#: The approval step is a decision, not agent work, so it names no agent.
NO_AGENT = "decision, no agent"


def interface_text(interface, model_resolved):
    """The second line of an attempt's origin (`R-OG-32.2`): how it was driven.

    ``Interface used: headless stream-json · model served: claude-opus-5-5``. An
    attempt that recorded neither (a legacy one, or a backend that names none) is
    `not recorded`, never an invented interface; the model part is left out when
    the agent reported none.
    """

    if not interface:
        return NOT_RECORDED
    text = f"Interface used: {interface}"
    if model_resolved:
        text += f" · model served: {model_resolved}"
    return text


MODEL_NOT_REPORTED = "model not reported"


def attempt_choice_text(attempt, step, run):
    """What one attempt shows for its agent and model (`R-OG-40.1`), the one place.

    Agent: the attempt's own record, else the step's choice, else the run's agent.
    Model: the step's chosen model, else the one the agent reports serving, else
    `model not reported`. `not recorded` stays only for an attempt stored before
    the rule, with no agent to name.
    """

    agent = attempt.get("agent") or step.get("agent") or (
        run["kind"] if run is not None and run["kind"] in backends_kinds() else None
    )
    if not agent:
        return choice_text(None, attempt.get("model") or step.get("model"))
    model = attempt.get("model") or step.get("model") or attempt.get("model_resolved")
    return f"agent {agent}, " + (f"model {model}" if model else MODEL_NOT_REPORTED)


def choice_text(agent, model):
    """The one phrase a page shows for a stored pair (`R-OG-20.3`).

    Both parts are named, in that order, because they answer two different
    questions - which agent, and which model - and an absent part is `not
    recorded`. A pair with no part recorded is `not recorded` once, not twice.
    """

    parts = [
        f"agent {agent}" if agent else "",
        f"model {model}" if model else "",
    ]
    text = ", ".join(part for part in parts if part)
    return text or NOT_RECORDED


def launch_steps():
    """The five steps the launch form picks for (`R-OG-20.2`), from one home."""

    from ..backends import LAUNCH_STEPS

    return LAUNCH_STEPS


def launch_agents():
    """``[(name, available, reason)]`` for the launch form's agent pickers.

    `R-OG-20.4`: only an agent this machine can drive is selectable, and the rest
    render disabled **with the reason**. Availability is measured, not assumed:
    :func:`orchestration.backends.agent_server_command` is what a spawn would use.
    """

    from .. import backends

    rows = []
    for kind in backends.AGENT_KINDS:
        command = backends.agent_server_command(kind)
        rows.append((
            kind,
            command is not None,
            "" if command is not None else
            f"the {'vibe-acp' if kind == 'ollama' else kind} executable is not on PATH",
        ))
    return rows


def step_agent(step, chosen=None, agents=None):
    """The agent **one step's** controls name (`R-OG-20.5`, `F21`).

    A step's model list, its reading time and its Refresh are that step's agent's,
    never the first agent's: the served body names the agent its own `<select>`
    shows, and the script keeps them in step when the agent changes. ``chosen``
    overrides the default for a step - the seam a caller uses when the form is
    filled from a decided selection, and the one a test drives (the git function of
    `create_task_branch` is the same kind of seam). Absent one, the default is the
    first agent a person can actually pick, so a disabled first option never
    decides which catalogue the page renders.
    """

    rows = launch_agents() if agents is None else agents
    if chosen:
        candidate = str(chosen)
        if any(name == candidate for name, _available, _reason in rows):
            return candidate
    for name, available, _reason in rows:
        if available:
            return name
    return rows[0][0] if rows else ""


def catalogue(root, kind):
    """`GET /api/catalogue/{kind}`: one agent's measured catalogue (`R-OG-20.5`).

    The combo box is filled from this projection and never from a list a builder
    typed. ``models`` is the measured list - possibly empty - and ``measured`` is
    false when no catalogue was read at all, in which case the field offers the
    agent's default model and states ``reason``. ``default`` is that agent's
    provider's own default model (`default_model`, `R-OG-67.2`): the browser-side
    change handler fills the model field with it on every agent change, on all
    three pickers alike.

    `R-A-62`: the kind is one of the closed set of agents this console drives,
    checked here **and** at the store's own path constructor, so a `..\\..\\` kind
    answers `400` instead of reading JSON outside `<root>/catalogue/` (`F10`).
    """

    from .. import backends, bridge

    if kind not in backends.CATALOGUE_KINDS:
        raise ValueError("Unknown agent.")
    default = default_model(kind, root)
    if kind == "ollama":
        # The local list is read live: it costs nothing and needs no Refresh.
        installed = [mask(name) for name in _installed_local_models()]
        return {"kind": kind, "measured": bool(installed), "models": installed,
                "source": "Ollama", "read_at": "", "reason": "", "default": default,
                "stale": False, "verdicts": local_verdicts(root, installed)}
    payload = bridge.read_catalogue(root, kind)
    if payload is None:
        return {
            "kind": kind,
            "measured": False,
            "models": [],
            "source": "",
            "read_at": "",
            "reason": bridge.REFUSAL_NO_CATALOGUE,
            "default": default,
            "stale": False,
        }
    return {
        "kind": kind,
        "measured": payload.get("source") != bridge.NO_CATALOGUE,
        "models": [mask(str(model)) for model in payload.get("models") or []],
        "source": mask(str(payload.get("source") or "")),
        "recommended": [mask(str(model)) for model in payload.get("recommended") or []],
        "read_at": mask(str(payload.get("read_at") or "")),
        "reason": mask(str(payload.get("reason") or "")),
        "default": default,
        "stale": _older_than_a_day(payload.get("read_at")),
    }


#: A list older than this is refreshed by the Launch page's script (`R-OG-80.6`).
CATALOGUE_STALE_SECONDS = 24 * 3600


def _older_than_a_day(read_at):
    """Whether a catalogue read at ``read_at`` is stale; a list never read is not one."""

    try:
        read = calendar.timegm(time.strptime(str(read_at), "%Y-%m-%dT%H:%M:%SZ"))
    except ValueError:
        return False
    return time.time() - read > CATALOGUE_STALE_SECONDS


def step_duration(step):
    """A step's elapsed seconds, or ``None`` when it has not finished (`19.1`).

    The subtraction is :func:`elapsed_seconds`' own, so the run page and the hub's
    job list cannot disagree about what a duration is.
    """

    finished = step.get("finished")
    if not finished:
        return None
    return elapsed_seconds(step.get("started"), [finished])


def plan_text(workspace, run_id):
    """The run's plan, masked, or ``""`` when no file exists (`R-OG-19.4`, `R-A-54`).

    The path is the console's own: ``docs/plans/run-<RUN_ID>-plan.md`` under the
    workspace. A run id that is not one segment cannot name a file - the check is
    :func:`_safe_component`'s - so a served run id never escapes that directory.
    """

    root = _as_path(workspace)
    if root is None or not _safe_component(str(run_id)):
        return ""
    try:
        text = (root / PLAN_DIRECTORY / f"run-{run_id}-plan.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    return mask(text)


#: The two files of a run that hold the "no impact" reasons (`R-OG-77.5`), and no other.
EVIDENCE_FILES = {
    "plan": "docs/plans/run-{}-plan.md",
    "decisions": "docs/tasks/run-{}-decisions.md",
}
#: The most of one evidence file that is read.
EVIDENCE_LIMIT = 512 * 1024


def evidence_lines(project, run_id, name):
    """``(status, lines, truncated)`` for one evidence file of one run (`R-OG-77.5`).

    ``status`` is ``"ok"``, ``"missing"`` or ``"refused"``. The file is one of
    :data:`EVIDENCE_FILES` under ``project``; a run id that is not one segment, an
    unknown name and a path that a link takes elsewhere are refused unread. At most
    :data:`EVIDENCE_LIMIT` bytes are read and the text is masked before it is split.
    """

    root = _as_path(project)
    if root is None or name not in EVIDENCE_FILES or not _safe_component(str(run_id)):
        return "refused", [], False
    try:
        root = root.resolve()
        path = root / EVIDENCE_FILES[name].format(run_id)
        if path.resolve() != path:
            return "refused", [], False
        if not path.is_file():
            return "missing", [], False
        with path.open("rb") as handle:
            data = handle.read(EVIDENCE_LIMIT + 1)
    except OSError:
        return "missing", [], False
    text = mask(data[:EVIDENCE_LIMIT].decode("utf-8", errors="replace"))
    lines = [line.rstrip("\r") for line in text.split("\n")]
    if lines and not lines[-1]:
        lines.pop()
    return "ok", lines, len(data) > EVIDENCE_LIMIT


#: The console's six steps, in the order `R-OG-19.1` names them.
AGENT_STEP_ORDER = ("plan", "plan-review", "approval", "implement", "review", "validate")

#: Where the console writes each run's plan (`R-A-54`).
PLAN_DIRECTORY = "docs/plans"


def step_history(store, run_id, step):
    """`GET /api/runs/{id}/steps/{step}`: the attempts of one step, `show`-equal."""

    attempts = [_row(row, ATTEMPT_FIELDS) for row in store.history(run_id, step)]
    return {
        "run_id": run_id,
        "step": step,
        "count": len(attempts),
        "attempts": attempts,
        "text": views.history_text(store, run_id, step),
    }


def current_step_name(store, run_id):
    """The step a transcript read is about when the caller names none.

    The run's current step while it has one, and its last step once every step
    has passed - so a completed run's transcript stays reachable without the
    caller having to know which step ended it. A run whose step list is empty
    raises, because there is nothing to read.
    """

    _state, current = views.run_state(store, run_id)
    if current is not None:
        return current["name"]
    steps = store.steps(run_id)
    if not steps:
        raise WorkflowError(f"Run {run_id} has no step to read a transcript for.")
    return steps[-1]["name"]


def transcript(store, run_id, step=None, raw=False, last=None):
    """`GET /api/runs/{id}/transcript?step=&raw=&last=`: the console's rendering.

    The text is :func:`orchestration.views.transcript_text`, which is the same
    function the console verb prints: redaction, the attempt resolution and the
    empty-transcript sentence are therefore identical on both surfaces, and the
    differential is a byte comparison rather than a field-by-field one.
    """

    step = step or current_step_name(store, run_id)
    attempt_id = views.resolve_transcript_attempt(store, run_id, step, None)
    text = views.transcript_text(store, run_id, step, None, bool(raw), last)
    count = None
    if last is not None and not raw:
        # `R-OG-87.1`: a poll asks for the tail only; the count of rendered lines is the whole's, so the
        # page appends what arrived without receiving the whole transcript every few seconds.
        whole = views.transcript_text(store, run_id, step, None, False, None)
        count = max(0, len([line for line in whole.split("\n") if line.strip() and "/" in line]) - 1)
    return {
        "count": count,
        "run_id": run_id,
        "step": step,
        "attempt": attempt_id,
        "raw": bool(raw),
        "last": last,
        "text": text,
    }


#: A question number the text already carries (`Q1`, `Q2:`, `Q3 -`): the page writes the
#: number once (`R-OG-55.2`).
QUESTION_NUMBER = re.compile(r"^\s*Q\d+\s*[:.)\-\u2013\u2014]*\s*")


def question_text(text):
    """A question's text without the number it already carries, masked (`R-OG-55.2`)."""

    cleaned = QUESTION_NUMBER.sub("", mask(text or ""), count=1).strip()
    return cleaned or mask(text or "")


def pending_answers(store):
    """The answers not launched yet, masked, as the page lists them (`R-OG-56.2`)."""

    items = [{
        "ref": item["ref"], "run_id": item["run_id"], "attempt_id": item["attempt_id"],
        "ordinal": item["ordinal"], "text": question_text(item["question"]),
        "choice": item["choice"], "choice_label": mask(item["choice_label"] or "") or None,
        "answer": mask(item["text"] or ""), "answered_at": item["answered_at"],
        "answered_by": item["answered_by"], "kind": "answer",
    } for item in store.pending_answers()]
    # `R-OG-59.3`: a kept finding of a consultation joins the same list, with its source.
    reader = getattr(store, "pending_findings", None)
    for item in (reader() if reader else []):
        items.append({
            "ref": item["ref"], "kind": "finding", "consult_id": item["consult_id"],
            "ordinal": item["ordinal"], "text": mask(item["text"]),
            "source": mask(item["source"]), "answered_at": item["created"],
        })
    return items


def questions(store, run_id):
    """One run's open questions: numbered options, one recommended marker."""

    items = []
    for entry in store.questions(run_id):
        question = entry["question"]
        options = [
            {
                "ordinal": option["option_ordinal"],
                "label": mask(option["label"]),
                "recommended": bool(option["recommended"]),
                "marker": views.RECOMMENDED_MARKER if option["recommended"] else "",
            }
            for option in entry["options"]
        ]
        items.append({
            "ordinal": question["ordinal"],
            "attempt_id": question["attempt_id"],
            "text": question_text(question["text"]),
            "state": question["state"],
            "options": options,
        })
    return {
        "run_id": run_id,
        "count": len(items),
        "questions": items,
        "text": views.questions_text(store, run_id),
    }


def od_report(store):
    """`GET /api/od-report`: one row per open OD entry, across every run."""

    rows = []
    for run in store.list_runs():
        for entry in store.questions(run["id"]):
            question = entry["question"]
            attempt = store.attempt(question["attempt_id"]) if question["attempt_id"] else None
            attempt = attempt or {}
            rows.append({
                "run_id": run["id"],
                "kind": run["kind"],
                # `R-OG-48.5`: the step and the agent that asked, beside the question.
                "step": attempt.get("step") or NOT_RECORDED_WORD,
                "agent": attempt.get("agent") or (
                    run["kind"] if run["kind"] in backends_kinds() else NOT_RECORDED_WORD),
                "ordinal": question["ordinal"],
                "attempt_id": question["attempt_id"],
                "text": question_text(question["text"]),
                "options": [
                    {
                        "ordinal": option["option_ordinal"],
                        "label": mask(option["label"]),
                        "recommended": bool(option["recommended"]),
                    }
                    for option in entry["options"]
                ],
            })
    return {"count": len(rows), "entries": rows, "pending": pending_answers(store)}


def hub_questions(store):
    """`GET /api/hub/questions`: every pending question, whole, with its run."""

    return od_report(store)


def hub_status(store, authority=None):
    """`GET /api/hub/status`: the aggregated status, counted from the register."""

    runs_rows = store.list_runs()
    states, phases = {}, {}
    open_questions = 0
    for run in runs_rows:
        state, _ = views.run_state(store, run["id"])
        states[state] = states.get(state, 0) + 1
        phase = views.phase_label(run["phase"])
        phases[phase] = phases.get(phase, 0) + 1
        open_questions += len(store.questions(run["id"]))
    return {
        "runs": len(runs_rows),
        "paused": sum(1 for run in runs_rows if run["paused"]),
        "states": dict(sorted(states.items())),
        "phases": dict(sorted(phases.items())),
        "open_questions": open_questions,
        "pin": pin_verdict(authority),
    }


def hub_jobs(store):
    """`GET /api/hub/jobs`: steps, attempts, retries, elapsed time and decisions."""

    jobs = []
    for run in store.list_runs():
        steps = store.steps(run["id"])
        attempts = 0
        retries = 0
        finished = []
        for step in steps:
            history = store.history(run["id"], step["name"])
            attempts += len(history)
            retries += max(0, len(history) - 1)
            finished.extend(row["finished"] for row in history if row["finished"])
        state, current = views.run_state(store, run["id"])
        jobs.append({
            "run_id": run["id"],
            "kind": run["kind"],
            "state": state,
            "current_step": current["name"] if current is not None else None,
            "created": run["created"],
            "steps": len(steps),
            "attempts": attempts,
            "retries": retries,
            "elapsed_seconds": elapsed_seconds(run["created"], finished),
            "decisions": [
                {
                    "ordinal": entry["question"]["ordinal"],
                    "text": mask(entry["question"]["text"]),
                }
                for entry in store.questions(run["id"])
            ],
        })
    return {"count": len(jobs), "jobs": jobs}


def elapsed_seconds(created, finished):
    """Wall-clock seconds between creation and the last finish, or `None`.

    A single instantaneous read for the tests would make every figure drift with
    the clock, so the caller passes the two timestamps it already read and this
    function only subtracts them. A run with no finished attempt has no elapsed
    figure at all, which is the honest answer rather than a zero.
    """

    if not finished:
        return None
    from datetime import datetime

    try:
        start = datetime.fromisoformat(str(created))
        end = max(datetime.fromisoformat(str(value)) for value in finished)
    except ValueError:
        return None
    return max(0, int((end - start).total_seconds()))


def mcp_mirror(store, slug, params):
    """One mirror slug, with the console's own rows (`R-OG-5.8`).

    A slug outside :data:`MIRROR_SLUGS` raises :class:`KeyError`; the server
    answers `404` from it without consulting the store, so a foreign tool name
    cannot become a read.
    """

    required = MIRROR_SLUGS[slug]
    missing = [name for name in required if not params.get(name)]
    if missing:
        raise WorkflowError(f"The mirror {slug} needs {', '.join(missing)}.")
    if slug == "runs_list":
        return runs(store)
    if slug == "status":
        return run_detail(store, params["run"])
    if slug == "show":
        return step_history(store, params["run"], params["step"])
    return transcript(
        store,
        params["run"],
        params.get("step"),
        raw=params.get("raw", False),
        last=params.get("last"),
    )


def as_json(payload):
    """One JSON body: UTF-8, escaped, one trailing newline, no NaN."""

    return json.dumps(payload, ensure_ascii=True, sort_keys=False, allow_nan=False) + "\n"


def loads(text):
    """One JSON document from a request body; raises `ValueError` when it is not one."""

    return json.loads(text)


def role_ids(directory):
    """The role ids one `agents/` directory carries, sorted (`R-OG-20.6`).

    The served section offers exactly the profiles this worktree has, so a role the
    console accepts and a role the page offers cannot differ.
    """

    directory = _as_path(directory)
    if directory is None or not directory.is_dir():
        return ()
    return tuple(sorted(path.stem for path in directory.glob("*.md")))


def profiles(directory):
    """`GET /api/profiles`: every `agents/*.md` profile and the dimension it gates.

    The directory is handed in by the caller - this module imports no path
    library - and the ids are the file stems, so the served id set **is** the
    file set (`R-OG-7.1`). A profile whose dimension this table does not know
    renders the honest `not declared` rather than a guess.
    """

    directory = _as_path(directory)
    if directory is None or not directory.is_dir():
        return {"count": 0, "profiles": []}
    rows = []
    for path in sorted(directory.glob("*.md")):
        rows.append({
            "id": path.stem,
            "dimension": PROFILE_DIMENSIONS.get(path.stem, PROFILE_UNDECLARED),
            "title": _first_heading(path.read_text(encoding="utf-8")) or path.stem,
        })
    return {"count": len(rows), "profiles": rows}


def profile_text(directory, profile_id):
    """`GET /api/profiles/{id}`: the profile's full text, byte for byte (`R-OG-7.2`).

    The id is a file stem and never a path: an id carrying a separator, a drive
    letter, a `..` segment or a leading dot is refused before any open, and
    :func:`orchestration.web.reader`'s containment is not the only guard.
    """

    if not _safe_component(profile_id):
        raise WorkflowError(f"Unknown profile {profile_id!r}.")
    directory = _as_path(directory)
    path = None if directory is None else directory / f"{profile_id}.md"
    if path is None or not path.is_file():
        raise WorkflowError(f"Unknown profile {profile_id!r}.")
    text = path.read_text(encoding="utf-8")
    return {
        "id": profile_id,
        "dimension": PROFILE_DIMENSIONS.get(profile_id, PROFILE_UNDECLARED),
        "text": text,
    }


def _safe_component(value):
    """A file stem and nothing else: no separator, no dot segment, no drive."""

    text = "" if value is None else str(value)
    if not text or text.startswith(".") or ".." in text:
        return False
    return not any(character in text for character in ("/", "\\", ":", "\x00"))


def _as_path(value):
    """The caller's path, or ``None``: this module imports no path library."""

    return value if hasattr(value, "is_dir") else None


def _first_heading(text):
    """The first `# ` heading of a profile, for a page label and nothing else."""

    for line in str(text).splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def host_snapshot(root):
    """The seeded host state the provider and Ollama cards read (`RD-73`).

    No probe leaves the machine: the snapshot is a JSON file under the console
    state root, and an absent or unparsable file reads as an empty snapshot. Only
    the fields this module projects are read; a `key_secret` or any other value a
    fixture happens to carry is never touched, so no key character can reach a
    body through this path.
    """

    root = _as_path(root)
    if root is None:
        return {}
    snapshot = root / HOST_STATE_FILE
    try:
        text = snapshot.read_text(encoding="utf-8")
    except OSError:
        return {}
    try:
        payload = json.loads(text)
    except ValueError:
        return {}
    return payload if isinstance(payload, dict) else {}


def _provider_entry(snapshot, slug):
    providers = snapshot.get("providers")
    entry = providers.get(slug) if isinstance(providers, dict) else None
    return entry if isinstance(entry, dict) else {}


def _reading_file(root, slug):
    """One recorded reading under ``root``, or ``None`` (`RD-273`).

    A file that is absent, unparsable, carries another version, or states no
    window is no reading: the card then says so instead of drawing a gauge from
    something this build did not write (`R-OG-17.3`).
    """

    root = _as_path(root)
    if root is None:
        return None
    try:
        text = (root / USAGE_DIRECTORY / f"{slug}.json").read_text(encoding="utf-8")
    except OSError:
        return None
    try:
        payload = json.loads(text)
    except ValueError:
        return None
    if not isinstance(payload, dict) or payload.get("version") != READING_VERSION:
        return None
    windows = payload.get("windows")
    notices = payload.get("notices")
    stated = (
        (isinstance(windows, list) and windows)
        or (isinstance(notices, list) and notices)
        or payload.get("cli_version")
    )
    return payload if stated else None


def usage_readings(root):
    """Every recorded reading under ``root``, by provider slug (`RD-273`)."""

    readings = {}
    for slug in PROVIDER_SLUGS:
        reading = _reading_file(root, slug)
        if reading is not None:
            readings[slug] = reading
    return readings


def alert_prefs(root):
    """The alert preferences sidecar, read-only (`R-OG-93.2`, v2.9.9).

    The pages render the toggles' pressed state from this one read; the only writer is
    the write service (:func:`orchestration.bridge.alerts_action`), which persists the
    sidecar owner-only.
    """

    from .. import bridge

    return bridge.read_alerts(root)


def _percent_or_none(value):
    """An integer percentage as stored (out of range included), or ``None``."""

    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def reading_summary(reading, slug):
    """One card's usage block: windows, notices, CLI version, source, time - or the reason.

    A CLI-sourced reading carries the CLI's own labels (`R-OG-36.1`); the closed
    :data:`USAGE_WINDOWS` set gates only the on-disk source. A percentage outside
    ``0..100`` is kept with its sentence and no gauge (`R-OG-36.2`); a notice is text
    (`R-OG-36.3`). Every free string is masked like every other projected string.
    """

    if reading is None:
        return {
            "provider": slug,
            "age": "",
            "stale": False,
            "age_text": "",
            "windows": [],
            "notices": [],
            "cli_version": NOT_REPORTED,
            "source": "",
            "read_at": "",
            "reason": NO_READING,
            "plan": "",
            "payg": "",
            "plan_line": "",
        }
    from_cli = reading.get("source") == CLI_SOURCE
    windows = []
    for window in reading.get("windows") or []:
        if not isinstance(window, dict) or not isinstance(window.get("name"), str):
            continue
        if not from_cli and window.get("name") not in USAGE_WINDOWS:
            continue
        percent = _percent_or_none(window.get("percent"))
        if window.get("percent") is not None and percent is None:
            continue
        windows.append({
            "name": mask(window["name"]),
            "percent": percent,
            "in_range": percent is not None and 0 <= percent <= 100,
            "reset": mask(window.get("reset") or ""),
            "reset_at": mask(window.get("reset_at") or ""),
            "exhausted": bool(window.get("exhausted")),
            "refused": mask(window.get("refused") or ""),
        })
        windows[-1].update(usage_window_fields(windows[-1]))
    notices = [
        mask(line) for line in (reading.get("notices") or [])
        if isinstance(line, str) and line.strip()
    ]
    version = reading.get("cli_version")
    age, stale = usage_age(reading.get("read_at"))
    summary = {
        "provider": slug,
        "age": age,
        "stale": stale,
        "age_text": (f"stale: read {age}; press Read usage to refresh" if stale else f"read {age}"),
        "windows": windows,
        "notices": notices,
        "cli_version": mask(version) if isinstance(version, str) and version else NOT_REPORTED,
        "source": mask(reading.get("source") or ""),
        "read_at": mask(reading.get("read_at") or ""),
        # `R-OG-89.1`: never empty - the client's own stored reason, else its first notice,
        # else the sentence that nothing was recorded. A reading with windows needs none.
        "reason": "" if windows else closed_reason(
            mask(reading.get("reason") or "") or (notices[0] if notices else ""), slug),
        "plan": mask(reading.get("plan") or ""),
        "payg": reading.get("payg") if reading.get("payg") in ("on", "off") else "",
    }
    summary["plan_line"] = usage_line(summary, card=True)
    return summary


def usage_age(read_at, now=None):
    """``(words, stale)``: how old a reading is, and whether it is older than a day (`R-OG-96.3`)."""

    moment = _usage_moment(read_at)
    if moment is None:
        return "at a time the reading did not record", False
    now = now or datetime.datetime.now(datetime.timezone.utc)
    seconds = max(0, int((now - moment).total_seconds()))
    if seconds < 45:
        words = "just now"
    elif seconds < 3600:
        words = f"{max(1, round(seconds / 60))} min ago"
    elif seconds < 86400:
        words = f"{seconds // 3600} h ago"
    else:
        days = seconds // 86400
        words = f"{days} day{'s' if days != 1 else ''} ago"
    return words, seconds >= 86400


def _usage_moment(stored):
    if not isinstance(stored, str) or not stored.strip():
        return None
    text = stored.strip().replace("Z", "+00:00")
    try:
        moment = datetime.datetime.fromisoformat(text)
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=datetime.timezone.utc)


def usage_reset_words(window):
    """``resets <instant>`` in the operator's own time zone, or the CLI's words, or ``""`` (`R-OG-96.3`)."""

    moment = _usage_moment(window.get("reset_at"))
    if moment is not None:
        return "resets " + moment.astimezone().strftime("%Y-%m-%d %H:%M %Z").strip()
    if window.get("reset"):
        return f"resets {window['reset']}, as the CLI wrote it"
    return ""


def usage_sentence(window):
    """One window as text: its label and percentage, never a bare figure (`R-OG-96.1`)."""

    name = window["name"]
    if window.get("exhausted") and window.get("percent") is None:
        return f"{name} exhausted, refused {window.get('refused') or '-'}"
    if not window.get("in_range", True):
        return f"{name}: {window['percent']}% used. Outside 0 to 100, so no gauge is drawn"
    return f"{name}: {window['percent']}% used"


#: The word the stored window uses for a full allowance, and the class a full window is drawn with.
EXHAUSTED_KEY = "exhausted"
ESTIMATE_PHRASE = "drawn from exhausted windows"
FULL_CLASS = "usage exhausted"


def usage_window_fields(window):
    """The words of one window, computed once: ``text``, ``reset_text``, ``limit_text``, ``level``, ``word``."""

    value = 100 if window.get(EXHAUSTED_KEY) else window.get("percent")
    level, word = usage_level(value) if isinstance(value, int) and not isinstance(value, bool) else ("ok", "")
    reached = isinstance(value, int) and not isinstance(value, bool) and value >= 100
    reset = usage_reset_words(window)
    return {
        "css": FULL_CLASS if window.get("percent") is None else "usage",
        "text": usage_sentence(window),
        "reset_text": reset,
        "level": level,
        "word": word,
        "limit_text": usage_text() if reached else "",
    }


def usage_text():
    """What the console does when a window is full (`R-OG-96.3`): the usage-limit stop."""

    # The reset is written once, beside the figure (`reset_text`); it is not repeated here.
    return (
        "Limit reached. A run that meets this limit stops with the usage-limit notice and resumes "
        "after the reset (the console's usage-limit stop)."
    )


def usage_line(usage, card=False):
    """The plan and the pay-as-you-go state of one reading (`R-OG-96.4`).

    ``card`` gives the card's own two sentences (``Plan: Pro. Pay-as-you-go: on``, no final stop);
    otherwise one clause for the usage sentence (``plan Pro; pay-as-you-go on``).
    """

    plan = usage.get("plan") or ""
    payg = usage.get("payg") or ""
    if usage.get("provider") != "mistral" and not (plan or payg):
        return ""
    if card:
        return (f"Plan: {plan or 'not given by the client'}. "
                f"Pay-as-you-go: {payg or 'not given by the client'}")
    parts = [f"plan {plan}" if plan else "the plan was not given by the client",
             f"pay-as-you-go {payg}" if payg else "pay-as-you-go state not given by the client"]
    return "; ".join(parts)


#: The provider whose stored usage an agent of the launch window shows (`R-OG-36.6`).
#: The three clients this console drives itself; an agent outside the map shows
#: `usage not reported`.
AGENT_PROVIDER = {"claude": "anthropic", "vibe": "mistral", "codex": "openai", "agy": "google"}
#: How a provider's client is named in a reason (`R-OG-89.1`).
AGENT_NAME = {"anthropic": "Claude", "mistral": "Vibe", "openai": "Codex", "google": "Antigravity"}
#: `R-OG-89.1`: the agents whose client truly reports no usage, with the reason. Ollama runs
#: its models on this machine and publishes no allowance; the sentence is the same on the
#: Launch page and the Providers page.
NO_USAGE_REASON = "this client reports no usage"
NO_USAGE_CLIENTS = {"ollama": NO_USAGE_REASON + ": Ollama runs models on this machine and has no allowance."}
UNREADABLE_USAGE = "the source could not be read: the stored usage reading is damaged."

#: `R-OG-96.2`: every reason starts with one of these.
CLOSED_REASONS = (NO_USAGE_REASON, "not installed", "not signed in", "the source could not be read:", "older than ")
_SIGNED_OUT_RE = re.compile(r"not signed in|not logged in|sign[ -]?in|log[ -]?in\b|signed out|logged out|unauthori[sz]ed|\b401\b", re.I)


def closed_reason(text, provider=""):
    """A client's or a source's own words as one of the closed reasons (`R-OG-96.2`)."""

    text = (text or "").strip()
    if not text:
        return NO_READING
    if text.startswith(CLOSED_REASONS):
        return text
    if "not installed" in text.lower():
        return f"not installed: {text}"
    if _SIGNED_OUT_RE.search(text):
        return f"not signed in: {text}"
    name = AGENT_NAME.get(provider)
    return f"the source could not be read: {name + ': ' if name else ''}{text}"


def usage_reason(summary):
    """The one sentence both pages print when a provider has no window to draw (`R-OG-89.1`)."""

    return (summary.get("reason") if isinstance(summary, dict) else "") or NO_READING


def client_installed(name, snapshot=None):
    """Whether the client of one agent or provider card is on this machine, or ``None`` when it has none."""

    slug = AGENT_PROVIDER.get(name, name)
    if slug not in PROVIDER_SLUGS:
        return None
    installed = _provider_entry(snapshot or {}, slug).get("installed")
    return installed if isinstance(installed, bool) else bool(detect_cli(slug))


def usage_warning_text(value):
    """The warning beside a window at or above :data:`USAGE_WARNING_PERCENT` (`R-OG-36.6`)."""

    if value is None or value < USAGE_WARNING_PERCENT:
        return ""
    return f"Warning: at or above {USAGE_WARNING_PERCENT} percent of this window."


ALLOWANCE_WARNING_TEMPLATE = "Warning: {agents} has no allowance left in its current window."


def usage_exhausted(name, readings):
    """Whether the agent's most consumed window is at 100 percent or more (`R-OG-60.1`)."""

    state = usage_state(name, readings)
    return state["value"] is not None and state["value"] >= 100


def usage_state(name, readings, ollama=None, now=None, installed=None):
    """What one agent's usage is: a value or a reason, never empty (`R-OG-89.1`, `R-OG-96`).

    ``name`` is an agent of the launch window (`claude`, `vibe`, `codex`, `agy`, `ollama`) or a
    provider id of the Providers page; ``readings`` maps a provider id to its stored reading.
    **Every** place that shows a usage calls this one function (`R-OG-96.1`), so the sentence
    is the same on the Providers page, the Launch page, the run page, the command line and the
    JSON routes. It returns ``{"name", "provider", "kind", "text", "window", "value", "age",
    "stale"}``: ``kind`` is ``"value"`` (a window was read) or ``"reason"`` (the sentence says why
    not: a client that reports none, no reading yet, the client's own refusal, or an unreadable
    file). A value carries its percentage, its window, its reset in the operator's zone, the age
    of the reading (and ``stale`` over a day), and for Vibe the plan and the pay-as-you-go state.
    ``ollama`` is the Ollama card, for the sentence of the local models (no percent).
    """

    provider = AGENT_PROVIDER.get(name) or (name if name in AGENT_NAME else None)
    state = {"name": name, "provider": provider, "kind": "reason", "text": "", "window": None,
             "value": None, "age": "", "stale": False}
    stored = (readings or {}).get(provider) if provider else None
    # A figure this state directory holds is shown (the other system may have read it); with
    # none, an absent client is the reason.
    if installed is False and not (isinstance(stored, dict) and stored.get("windows")):
        state["text"] = "not installed: this client is not on this machine, so there is no usage to read."
        return state
    if provider is None:
        state["text"] = usage_ollama_text(ollama) if (name == "ollama" and ollama) else NO_USAGE_CLIENTS.get(
            name, NO_USAGE_REASON + ".")
        return state
    reading = (readings or {}).get(provider)
    if reading is not None and not isinstance(reading, dict):
        state["text"] = UNREADABLE_USAGE
        return state
    summary = reading_summary(reading, provider) or {}
    best = most_consumed_window(summary)
    tail = []
    if reading is not None:
        age, stale = usage_age(summary["read_at"], now)
        state.update(age=age, stale=stale)
        tail.append(f"stale: read {age}; press Read usage to refresh" if stale else f"read {age}")
    plan = usage_line(summary) if provider == "mistral" and reading is not None else ""
    if best is None:
        reason = usage_reason(summary)
        moment = _usage_moment(summary.get("read_at"))
        if state["stale"] and moment is not None:
            stamp = moment.astimezone().strftime("%Y-%m-%d %H:%M %Z").strip()
            reason = f"older than {stamp}: the last read gave no value ({reason.rstrip('.')})"
        state["text"] = " ".join([reason if reason.endswith(".") else reason + ".",
                                  *([plan + "."] if plan else []),
                                  *([tail[0][0].upper() + tail[0][1:] + "."] if tail else [])])
        return state
    window, value = best
    window = {**usage_window_fields(window), **window}
    parts = [window["text"]]
    if window["reset_text"]:
        parts.append(window["reset_text"])
    parts += [part for part in (plan,) if part] + tail
    text = "; ".join(parts) + "."
    if window["limit_text"]:
        text += " " + window["limit_text"]
    state.update(kind="value", window=window, value=value, text=text)
    return state


def usage_ollama_text(card):
    """The local models, the container and the context actually served: no percent (`R-OG-96.4`)."""

    names = [model["name"] for model in card.get("models") or []]
    models = (f"{len(names)} local model{'s' if len(names) != 1 else ''} ({', '.join(names[:6])}"
              + (", ..." if len(names) > 6 else "") + ")") if names else "no local model listed"
    container = card.get("container") or "no container of the console is recorded"
    served = card.get("context_served") or []
    context = ("context served: " + ", ".join(f"{row['name']} {row['context_length']} tokens" for row in served)
               if served else "context served: no model is loaded, so none is served now")
    state = "answering" if card.get("enabled") else "not answering"
    return f"This client has no allowance to read. Ollama is {state}; {models}; container: {container}; {context}."


def _installed_local_models():
    """The names Ollama on loopback lists now, or none."""

    from .. import bridge

    probe = bridge.ollama_probe()
    return [row["name"] for row in probe["models"]] if probe else []


def default_model(kind, root=None):
    """The default model `kind`'s model field fills with (`R-OG-67.2`): its provider's own.

    For vibe with a stored catalogue under ``root`` (`R-OG-78.5`): the first model marked
    recommended, else the table entry when listed, else the first of the list.

    Every one of the three pickers (Launch's single pair, a per-step picker, Consult's) calls
    this one function rather than re-deriving the provider from `AGENT_PROVIDER` itself, so the
    default can never read differently on one picker than another (`R-OG-67.4`). An agent kind
    outside `AGENT_PROVIDER` (none exist today, but a picker must not crash on one) resolves to
    no default.
    """

    from .. import bridge

    if kind == "ollama":
        installed = _installed_local_models()
        return installed[0] if installed else ""
    provider = AGENT_PROVIDER.get(kind)
    table = bridge.provider_default_model(provider) if provider else ""
    stored = bridge.read_catalogue(root, kind) if (kind == "vibe" and root) else None
    listed = stored["models"] if stored else []
    if not listed:
        return table
    recommended = [name for name in stored.get("recommended") or [] if name in listed]
    return recommended[0] if recommended else (table if table in listed else listed[0])


def model_choices(root, kind):
    """The model names `kind`'s field offers and may submit (`R-OG-67.3`): catalogue ∪ default.

    The measured catalogue (`catalogue`, the same projection Launch's per-step pickers already
    read, keyed on `root` rather than `launch_models`'s always-unmeasured
    `backends.available_models`) together with the provider's own default (`default_model`), so
    the set returned here is never empty even when nothing was measured - the one property
    `R-OG-67.3` requires of every picker, and the one function all three share (`R-OG-67.4`).
    """

    measured = catalogue(root, kind) if (kind and root) else None
    choices = list(measured["models"]) if measured and measured["measured"] else []
    if kind == "ollama":
        # Read live: the local list costs nothing and needs no Refresh.
        choices += [name for name in _installed_local_models() if name not in choices]
    default = default_model(kind, root)
    if default and default not in choices:
        choices.append(default)
    return choices


#: At or above this percentage the launch line carries a warning in text (`R-OG-36.6`).
USAGE_WARNING_PERCENT = 80
#: `R-OG-58.2`: at or above this a window reads `almost exhausted`, at 100 `exhausted`.
USAGE_CRITICAL_PERCENT = 95


def usage_level(percent):
    """``(level, word)`` of one window (`R-OG-58.2`): ok, high (attention) or critical (failure)."""

    if percent >= 100:
        return "critical", "exhausted"
    if percent >= USAGE_CRITICAL_PERCENT:
        return "critical", "almost exhausted"
    if percent >= USAGE_WARNING_PERCENT:
        return "high", "high usage"
    return "ok", ""


def most_consumed_window(summary):
    """``(window, value)`` of the most consumed window of a usage summary, or ``None``.

    An exhausted window ranks as 100 percent; a window with no percentage is not
    ranked. A percentage over 100 ranks by its own value and is drawn as text only.
    """

    best = None
    for window in (summary or {}).get("windows") or []:
        value = 100 if window.get("exhausted") else window.get("percent")
        if not isinstance(value, int) or isinstance(value, bool):
            continue
        if best is None or value > best[1]:
            best = (window, value)
    return best


def estimate(snapshot, slug):
    """`R-OG-12.5`'s three values, or ``None`` when the host publishes none.

    A provider that publishes no percentage gets the hub's own measure instead:
    the tokens used in the current window, an estimate drawn from exhausted
    windows, and the number of runs behind it - always labelled as an estimate,
    never presented as a reading the provider gave.
    """

    entry = _provider_entry(snapshot, slug)
    value = entry.get("estimate")
    if not isinstance(value, dict):
        return None
    fields = {}
    for name in ESTIMATE_FIELDS:
        item = value.get(name)
        if not isinstance(item, int) or isinstance(item, bool):
            return None
        fields[name] = item
    return fields | {"label": ESTIMATE_LABEL, "source": ESTIMATE_SOURCE}


def choice_path(root, slug):
    """One card's authentication mode under ``root`` (`R-OG-22.1`)."""

    return _as_path(root) / PROVIDER_CHOICE_DIRECTORY / f"{slug}.json"


def selection_path(root):
    """The console's selected provider under ``root`` (`R-OG-22.1`)."""

    return _as_path(root) / PROVIDER_CHOICE_DIRECTORY / PROVIDER_SELECTION_FILE


def provider_choices(root):
    """``{"provider": slug, "modes": {slug: mode}}``, read from the sidecars.

    The two choices `R-OG-22.1` gives the provider cards: which provider this
    console uses, and each card's authentication mode. They are the console's own
    files - never a provider CLI's configuration - so a choice recorded here is a
    choice no other program made. A file that is absent, unparsable or carries
    another version states nothing, and the card renders the seeded state.
    """

    root = _as_path(root)
    if root is None:
        return {"provider": "", "modes": {}}
    modes = {}
    for slug in PROVIDER_SLUGS:
        try:
            payload = json.loads(choice_path(root, slug).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(payload, dict):
            continue
        if payload.get("version") != PROVIDER_CHOICE_VERSION:
            continue
        mode = payload.get("mode")
        if mode in AUTH_MODES:
            modes[slug] = mode
    try:
        payload = json.loads(selection_path(root).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        payload = None
    selection = ""
    if isinstance(payload, dict) and payload.get("provider") in PROVIDER_SLUGS:
        selection = payload["provider"]
    return {"provider": selection, "modes": modes}


def provider_catalogues(root):
    """The stored model list of each provider's client, by provider slug (`R-OG-78.4`)."""

    from .. import bridge

    return {slug: catalogue(root, bridge.PROVIDER_CATALOGUE_KINDS[slug]) for slug in PROVIDER_SLUGS}


def providers(snapshot, readings=None, choices=None, catalogues=None):
    """`GET /api/providers`: seven cards, and not one key character (`R-OG-12.1`).

    Each card carries the installed version, the state word, its authentication
    mode, the **constant** masked form and, when the mode is `api_key`, the host
    command as inert text. The key area's masked form is :data:`KEY_MASK` for
    every seeded key state: it is a literal, never a function of a value.

    Every card also carries what the page may say about usage (`R-OG-12.4`,
    `12.5`): the recorded reading with its source and time, or the reason there is
    none, and the hub's own estimate where the provider publishes no percentage.
    """

    readings = readings or {}
    catalogues = catalogues or {}
    choices = choices or {"provider": "", "modes": {}}
    modes = choices.get("modes") or {}
    selected = choices.get("provider") or ""
    cards = []
    for slug in PROVIDER_SLUGS:
        entry = _provider_entry(snapshot, slug)
        usage = reading_summary(readings.get(slug), slug)
        label = PROVIDER_LABELS[slug]
        mode = entry.get("auth") if entry.get("auth") in AUTH_MODES else AUTH_KEY
        if slug in SUBSCRIPTION_ONLY:
            # `R-OG-12.2`: the Codex CLI is subscription only, so its card carries
            # no key area whatever a snapshot or a stale sidecar says.
            mode = AUTH_SUBSCRIPTION
        elif modes.get(slug) in AUTH_MODES:
            mode = modes[slug]
        connected = bool(entry.get("connected"))
        # `R-OG-12.8`: a card whose CLI is absent is still listed and reads "Not
        # installed", says where the detection looked and how to install it. The
        # snapshot may state the fact; when it states nothing, the detection
        # decides, so a stub installed under `~/.local/bin` is found.
        installed = client_installed(slug, snapshot)
        state = (
            PROVIDER_CONNECTED if connected
            else (PROVIDER_READY if installed else PROVIDER_NOT_INSTALLED)
        )
        card = {
            "id": slug,
            "label": label,
            # The version the CLI reports with `--version` (`R-OG-36.4`), never a
            # seeded one: a card states what was measured, and `not reported` otherwise.
            "version": usage["cli_version"],
            "connected": connected,
            "installed": installed,
            "state": state,
            "looked": "" if installed else PROVIDER_LOOKED,
            "install": "" if installed else PROVIDER_INSTALL.get(
                slug, PROVIDER_INSTALL_FALLBACK
            ),
            "auth": mode,
            "chosen": bool(modes) and slug in modes,
            "selected": slug == selected,
            "subscription_only": slug in SUBSCRIPTION_ONLY,
            "key_field": mode == AUTH_KEY,
            "key_present": bool(entry.get("key_present")),
            "key_mask": KEY_MASK if mode == AUTH_KEY else "",
            "host_command": (
                PROVIDER_KEY_COMMANDS.get(slug, "") if mode == AUTH_KEY else ""
            ),
            "sign_in": PROVIDER_SIGN_IN.get(slug, ""),
            "usage": usage,
            "usage_state": usage_state(slug, readings, installed=installed),
            "estimate": estimate(snapshot, slug),
            "catalogue": catalogues.get(slug),
        }
        cards.append(card)
    return {"count": len(cards), "providers": cards, "selected": selected}


def measurements(root):
    """The measured models under ``root``, or ``{}`` (`R-OG-13.3`, `13.4`).

    The write service records what a Measure, Download or Uninstall actually did;
    this reads that record and never invents one, so a card that has been measured
    states the verdict it got and a card that has not states the seeded value.
    """

    root = _as_path(root)
    if root is None:
        return {}
    try:
        text = (root / OLLAMA_MEASUREMENTS / MEASUREMENTS_FILE).read_text(encoding="utf-8")
    except OSError:
        return {}
    try:
        payload = json.loads(text)
    except ValueError:
        return {}
    models = payload.get("models") if isinstance(payload, dict) else None
    return models if isinstance(models, dict) else {}


def model_verdict(record):
    """The verdict of one model's record (`R-OG-75.1` to `75.3`).

    A record without ``structured_outcome`` was made before the second probe, or holds no
    measurement at all, and reads ``not measured``.
    """

    if not isinstance(record, dict) or "structured_outcome" not in record:
        return VERDICT_UNMEASURED
    if not record.get("native_tools"):
        return VERDICT_DISCUSSION
    if record["structured_outcome"] is None:
        return VERDICT_UNMEASURED
    return VERDICT_STEP if record["structured_outcome"] else VERDICT_TOOLS


def local_verdicts(root, names):
    """``{name: verdict}`` of the local models ``names`` measured under ``root``."""

    measured = measurements(root)
    return {name: model_verdict(measured.get(name)) for name in names}


def run_default_model(kind, root=None):
    """The model a run picker fills with: the default, unless it is barred (`R-OG-75.4`)."""

    default = default_model(kind, root)
    if kind != "ollama":
        return default
    choices = model_choices(root, kind)
    verdicts = local_verdicts(root, choices)
    allowed = [name for name in choices if verdicts[name] != VERDICT_DISCUSSION]
    return default if default in allowed else next(iter(allowed), "")


def _model_activity(record):
    """What a model action is doing, or why it failed, in words."""

    state = record.get("activity")
    verb = str(record.get("action") or "")
    if state == "running":
        text = {"measure": "Measuring", "download": "Downloading",
                "uninstall": "Uninstalling"}.get(verb, "Working")
        return {"busy": True, "activity": f"{text}\u2026 this can take several minutes."}
    if state == "failed":
        return {"busy": False, "activity": mask(
            f"{verb.capitalize()} failed: {record.get('error') or 'no reason recorded'}")}
    return {"busy": False, "activity": ""}


def ollama(snapshot, measured=None, probe=None):
    """`GET /api/ollama`: the local model card and the delivered selection rule.

    ``probe`` is what the Ollama on loopback reported on this load (`R-OG-35.1`,
    :func:`orchestration.bridge.ollama_probe`), or ``None`` when it did not answer.
    While it answers, the card reads "Enabled" with the version and the models
    Ollama reported, and a model carries the size and quantization Ollama gave; a
    closed port reads "Disabled" with its reason and no model. Nothing is read
    from the seeded snapshot's models or version any more: a card states what is
    measured, and says `not reported` for the rest (`R-OG-35.4`). The image comes
    only from the console's own container record, and the GPU from nowhere the
    console measures. Each model carries the verdict of its record
    (:func:`model_verdict`), and only `Discussions only` bars it from a run
    (`R-OG-75.4`).
    """

    measured = measured or {}
    entry = snapshot.get("ollama")
    entry = entry if isinstance(entry, dict) else {}
    seeded = {
        model["name"]: model
        for model in entry.get("models") or []
        if isinstance(model, dict) and isinstance(model.get("name"), str)
    }
    answering = isinstance(probe, dict)
    # While Ollama answers the list is the one it reports; while it does not, the
    # rows are the ones the console recorded before, kept and shown disabled (`R-OG-13.5`,
    # `R-OG-35.3`), so no list is ever shown as live when it is not.
    listed = probe.get("models") or [] if answering else list(seeded.values())
    models = []
    for model in listed:
        name = mask(model.get("name") or "")
        record = measured.get(model.get("name")) if isinstance(measured, dict) else None
        record = record if isinstance(record, dict) else {}
        verdict = model_verdict(record)
        models.append({
            "name": name,
            "size": mask(model.get("size") or "") or NOT_REPORTED,
            "quantization": mask(model.get("quantization") or "") or NOT_REPORTED,
            "native_tools": bool(record.get("native_tools")),
            # A run can use a model only while Ollama answers (`R-OG-75.4`).
            "selectable": answering and verdict != VERDICT_DISCUSSION,
            "state": mask(record.get("state") or "") or "present",
            "verdict": verdict,
            "progress": mask(record.get("progress") or ""),
            **_model_activity(record),
        })
    image = mask(entry.get("image") or "") if entry.get("container") else ""
    loaded = probe.get("loaded") if answering and isinstance(probe.get("loaded"), list) else []
    return {
        "container": ("the console's own container" + (f" ({image})" if image else "")
                      if entry.get("container") else ""),
        "context_served": [
            {"name": mask(row["name"]), "context_length": row["context_length"]}
            for row in loaded if isinstance(row, dict) and isinstance(row.get("name"), str)
            and isinstance(row.get("context_length"), int)],
        "enabled": answering,
        "listed": "reported" if answering else "recorded",
        "reason": "" if answering else OLLAMA_CLOSED_REASON,
        "image": image or NOT_REPORTED,
        "version": mask(probe["version"]) if answering else NOT_REPORTED,
        # No GPU is measured by this build: the line says so (`R-OG-35.4`).
        "gpu": NOT_REPORTED,
        "api": OLLAMA_API_TEXT,
        "models": models,
        "selectable": [model["name"] for model in models if model["selectable"]],
        # A download of a model not listed yet has no row: it is reported apart.
        "pending": [
            {"name": mask(name), **_model_activity(record)}
            for name, record in sorted(measured.items())
            if isinstance(record, dict) and record.get("activity")
            # A record kept under an encoded name (`%3A`) names no model.
            and "%" not in name
            and name not in {model.get("name") for model in listed}
        ],
        "stop_is_deferred": True,
    }


def selectable_for_run(snapshot, model_name, measured=None, probe=None):
    """May ``model_name`` serve a run? `R-OG-75.4`, read from the card.

    A model the card does not list, and a model judged `Discussions only`, are both refused.
    """

    for model in ollama(snapshot, measured, probe)["models"]:
        if model["name"] == model_name:
            return model["selectable"]
    return False


def pin_verdict(authority=None):
    """``pinned`` or ``moved`` for the authority on disk (`R-OG-7.4`).

    The path is handed in by the caller: this module imports no path library, and
    a verdict measured against the process's working directory would answer for
    whatever directory the console happened to be started from. An authority the
    caller named no path for measures ``moved``, because a banner that asks for a
    consultation is the safe rendering of an unmeasured pin.
    """

    if authority is None:
        return pins.MOVED
    return pins.verdict(authority)


def pin_banner(authority=None):
    """The one literal the page shows when the pin moved, and nothing otherwise."""

    return PIN_MOVED_TEXT if pin_verdict(authority) == pins.MOVED else ""
