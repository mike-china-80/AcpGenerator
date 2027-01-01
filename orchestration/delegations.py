"""Who really delegated to whom in a run (`R-OG-64`).

While a step runs, each delegation the agent reports is one row: the run, the phase (the step), who
delegated, the role it went to, the time and whether it answered, failed or never answered. What was
said is never stored: the tracker reads the tool call only to find the role, and keeps no prompt, no
description and no result text. A delegation whose subagent type is not one of the twelve roles is
recorded as ``helper`` with its type in the additive ``subagent_type`` column (`R-OG-82.1`); a record
with no recorded type reads ``helper, type not recorded`` (`R-OG-82.2`).

Only Claude's stream-json reports delegations as tool calls (`Task` or `Agent`, measured on the
captured transcripts of 2026-12-14), and vibe reports them as ACP `task` tool calls
(`R-OG-64.6`, measured on ACP-shaped transcripts); a kind outside :data:`REPORTING_KINDS`
reports none, and the map says so.

The table is additive and created by the first record, so a store of an earlier release opens as it
was; a run that predates it is filled from its transcripts, marked ``transcript``.
"""

import re
import sqlite3
from datetime import datetime, timezone

from .backends import SUBAGENT_TOOLS
from .state import WorkflowError

TABLE = "delegations"
SCHEMA = (
    "CREATE TABLE IF NOT EXISTS delegations ("
    " id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL, phase TEXT NOT NULL,"
    " delegator TEXT NOT NULL, target TEXT NOT NULL, started TEXT NOT NULL,"
    " outcome TEXT NOT NULL CHECK (outcome IN ('answered', 'failed', 'never answered')),"
    " source TEXT NOT NULL DEFAULT 'recorded' CHECK (source IN ('recorded', 'transcript')))",
    "CREATE INDEX IF NOT EXISTS delegations_run ON delegations (run_id)",
)

UNIDENTIFIED = "unidentified"
#: The target of a delegation whose subagent type is not one of the twelve roles (`R-OG-82.1`).
HELPER = "helper"
#: The role that holds the step's own session: the prompts of every step ask it to act as the Project Lead.
STEP_DELEGATOR = "team_lead"
OUTCOMES = ("answered", "failed", "never answered")
ROLE_FILE = re.compile(r"agents/([a-z][a-z0-9_]*)\.md")
WORD = re.compile(r"[a-z][a-z0-9_]*")
#: The bound a recorded subagent type keeps (review reservation R-3): at most 64 characters
#: of letters, digits, dot, underscore and dash, so the column can never hold prompt text,
#: markup or a path, whatever a tool call sends.
SUBAGENT_TYPE_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
#: Records read per transcript file when a run is filled from its transcripts.
TRANSCRIPT_RECORD_LIMIT = 200000
#: The agent kinds whose delegations the console records and reports (`R-OG-100.1`). Declared
#: once, here; every site that decides whether a run's agent reports delegations reads this one
#: set: the tracker wiring (`R-OG-64.7`), the `reported` flag (`R-OG-70.5`), the sentence
#: cascade, case 5 of `R-OG-77.2` and the run analysis (`R-OG-68.6`).
REPORTING_KINDS = ("claude", "vibe")
#: The ACP `kind` of a `task` tool call, one of the two shapes of a delegation (`R-OG-64.6`).
TASK_TOOL = "task"
#: The other shape, and the one vibe really sends: the `_meta` of an `agents.spawn` call, whose
#: `kind` is `think` and whose `rawInput.agent` is `generic`; its title names the subagent.
SPAWN_TOOL = "agents.spawn"
SPAWN_TITLE = "Starting "


def _clean_type(kind):
    """The subagent type a record keeps, or ``None`` when it is absent or out of bounds."""

    if isinstance(kind, str):
        kind = kind.strip()
        if SUBAGENT_TYPE_RE.match(kind):
            return kind
    return None


def ensure_schema(db):
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if TABLE in tables:
        _ensure_subagent_type_column(db)
        return
    with db:
        db.execute("BEGIN IMMEDIATE")
        for statement in SCHEMA:
            db.execute(statement)
        _ensure_subagent_type_column(db)


def _ensure_subagent_type_column(db):
    """Add the additive ``subagent_type`` (`R-OG-82.1`) and ``ended`` (`R-OG-86.1`) columns when absent."""

    columns = {row[1] for row in db.execute(f"PRAGMA table_info({TABLE})")}
    for column in ("subagent_type", "ended"):
        if column not in columns:
            with db:
                db.execute(f"ALTER TABLE {TABLE} ADD COLUMN {column} TEXT")


def has_table(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (TABLE,)).fetchone() is not None


def record(db, run_id, phase, delegator, target, started, outcome, source="recorded",
           subagent_type=None, ended=None):
    """Store one delegation. No text of the delegation is accepted: only the fields.

    ``subagent_type`` is the generic subagent type when ``target`` is ``helper``
    (`R-OG-82.1`); it is ``None`` for a role attribution and for a legacy record.
    """

    if outcome not in OUTCOMES:
        raise WorkflowError("A delegation ends answered, failed or never answered.")
    subagent_type = _clean_type(subagent_type)
    ensure_schema(db)
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "INSERT INTO delegations (run_id, phase, delegator, target, started, outcome, source,"
            " subagent_type, ended) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (run_id, phase, delegator, target, started, outcome, source, subagent_type, ended))


def _display_target(target, subagent_type):
    """The label a delegation row shows (`R-OG-82.1`, `R-OG-82.2`).

    A role id reads as itself. A helper with a recorded type reads
    ``helper (<type>)``; a helper with no recorded type, and a legacy
    ``unidentified`` record, read ``helper, type not recorded``.
    """

    if target not in (HELPER, UNIDENTIFIED):
        return target
    if subagent_type:
        return f"helper ({subagent_type})"
    return "helper, type not recorded"


def rows(db, run_id):
    """One run's recorded delegations, oldest first; none for a store of an earlier release.

    Each row carries a ``display`` field: the label the page shows (`R-OG-82.1`,
    `R-OG-82.2`), derived at read time so an old record needs no rewrite.
    """

    if not has_table(db):
        return []
    columns = {row[1] for row in db.execute(f"PRAGMA table_info({TABLE})")}
    names = ["phase", "delegator", "target", "started", "outcome", "source"]
    for optional in ("subagent_type", "ended"):
        if optional in columns:
            names.append(optional)
    result = []
    for row in db.execute(
            f"SELECT {', '.join(names)} FROM delegations WHERE run_id = ? ORDER BY id",
            (str(run_id),)):
        entry = dict(zip(names, row)) if not isinstance(row, sqlite3.Row) else dict(row)
        entry["display"] = _display_target(entry["target"], entry.get("subagent_type"))
        result.append(entry)
    return result


def first_recorded(db):
    """The start of the store's oldest delegation recorded while a step ran, or ``None``."""

    if not has_table(db):
        return None
    return db.execute("SELECT MIN(started) FROM delegations WHERE source = 'recorded'").fetchone()[0]


def identify(arguments, roles):
    """The ``(target, subagent_type)`` a delegation went to, from the tool call's own fields.

    The subagent type when it is a role id, else the first ``agents/<id>.md`` the
    prompt names, else a role id that is a whole word of the description: role
    attribution wins (`R-OG-82.3`). When no role is found, the target is
    ``helper`` and the subagent type is kept in the record (`R-OG-82.1`); a call
    with no readable type records ``None`` and reads ``helper, type not
    recorded`` (`R-OG-82.2`). Nothing of the prompt is kept.
    """

    if not isinstance(arguments, dict):
        return HELPER, None
    roles = set(roles)
    kind = _clean_type(arguments.get("subagent_type"))
    if kind is not None and kind in roles:
        return kind, None
    prompt = arguments.get("prompt")
    if isinstance(prompt, str):
        for found in ROLE_FILE.findall(prompt):
            if found in roles:
                return found, None
    description = arguments.get("description")
    if isinstance(description, str):
        for word in WORD.findall(description.lower()):
            if word in roles:
                return word, None
    return HELPER, kind


def identify_acp(raw_input, roles):
    """The ``(target, subagent_type)`` an ACP `task` tool call went to (`R-OG-64.6`, `R-OG-100.4`).

    The call's `rawInput` is projected onto :func:`identify`: its `agent` names the subagent. A
    name that is a role id resolves to that role; any other agent is a helper and keeps no
    type (`R-OG-100.7`): ``(HELPER, None)``, read ``helper, type not recorded`` (`R-OG-82.2`).
    No prompt, `rawInput` or result text is read or kept.
    """

    if not isinstance(raw_input, dict):
        return HELPER, None
    target, _subagent_type = identify({"subagent_type": raw_input.get("agent")}, roles)
    if target in set(roles):
        return target, None
    return HELPER, None


def _is_delegation(call):
    """Whether one ACP tool call starts a subagent (`R-OG-64.6`)."""

    meta = call.get("_meta")
    meta = meta if isinstance(meta, dict) else {}
    return (call.get("kind") == TASK_TOOL or meta.get("tool_name") == SPAWN_TOOL
            or meta.get("effect_kind") == "subagent")


def identify_spawn(title, raw_input, roles):
    """The ``(target, subagent_type)`` of a vibe `agents.spawn` call (`R-OG-64.6`).

    Vibe names the subagent in the call's title (`Starting review-team-lead`): the longest role
    id made of whole `_`-separated words of that name wins, `-` read as `_`. Otherwise the first
    `agents/<id>.md` the task names; otherwise a helper. Nothing of the title or task is kept.
    """

    if isinstance(title, str) and title.startswith(SPAWN_TITLE):
        name = "_" + title[len(SPAWN_TITLE):].strip().lower().replace("-", "_") + "_"
        named = [role for role in roles if f"_{role}_" in name]
        if named:
            return max(named, key=lambda role: (len(role), role)), None
    task = raw_input.get("task") if isinstance(raw_input, dict) else None
    if isinstance(task, str):
        for found in ROLE_FILE.findall(task):
            if found in roles:
                return found, None
    return HELPER, None


def _identify_call(call, raw_input, roles):
    """The target of one delegating ACP call, by whichever of the two shapes it has."""

    meta = call.get("_meta")
    if isinstance(meta, dict) and meta.get("tool_name") == SPAWN_TOOL:
        return identify_spawn(call.get("title"), raw_input, roles)
    return identify_acp(raw_input, roles)


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Tracker:
    """Reads Claude stream-json records and reports each delegation once it ends.

    ``emit(delegator, target, started, outcome, subagent_type)`` is called per
    delegation. A tool call that gets a result is ``answered`` (``failed`` when
    the result is an error); one still open at :meth:`finish` is
    ``never answered``. A delegation made by a subagent (a record that carries a
    ``parent_tool_use_id``) is attributed to the role its parent went to.
    """

    def __init__(self, roles, emit, delegator=STEP_DELEGATOR):
        self.roles = set(roles)
        self.emit = emit
        self.delegator = delegator
        self.open = {}
        self.targets = {}
        self.last_ended = None
        self.permissions = {}

    def feed(self, message, when=None):
        if not isinstance(message, dict):
            return
        if self._feed_acp(message, when):
            return
        inner = message.get("message")
        if not isinstance(inner, dict):
            return  # some records carry their message as plain text: no tool call in it
        content = inner.get("content")
        if not isinstance(content, list):
            return
        kind = message.get("type")
        for block in content:
            if not isinstance(block, dict):
                continue
            if kind == "assistant" and block.get("type") == "tool_use" and block.get("name") in SUBAGENT_TOOLS:
                parent = message.get("parent_tool_use_id")
                target, subagent_type = identify(block.get("input"), self.roles)
                ident = str(block.get("id"))
                self.open[ident] = (self.targets.get(parent, self.delegator) if parent else self.delegator,
                                    target, when or _now(), subagent_type)
                self.targets[ident] = target
            elif kind == "user" and block.get("type") == "tool_result":
                ident = str(block.get("tool_use_id"))
                found = self.open.pop(ident, None)
                if found is not None:
                    delegator, target, started, subagent_type = found
                    # `R-OG-86.1`: the end of a delegation is the moment its result arrives;
                    # `last_ended` is what an emit that records it reads.
                    self.last_ended = when or _now()
                    self.emit(delegator, target, started,
                              "failed" if block.get("is_error") else "answered", subagent_type)

    def _feed_acp(self, message, when=None):
        """The ACP branch of :meth:`feed` (`R-OG-64.6`): vibe's `session/update` records and
        `session/request_permission` requests with their answers. Returns ``True`` when the
        message was an ACP record, so :meth:`feed` does not read it as stream-json.

        A `tool_call` of the `task` tool opens the call keyed on its `toolCallId`; a
        `tool_call_update` ends it (`completed` maps to answered, `failed` to failed). A
        `session/request_permission` carrying the same `toolCallId` is a fallback start, and its
        answer - a `cancelled` outcome, or a `selected` reject option - ends the call as failed.
        No prompt, `rawInput` or result text is kept: only the role is resolved, through
        :func:`identify_acp` (`R-OG-100.4`).
        """

        method = message.get("method")
        if method == "session/update":
            params = message.get("params")
            update = params.get("update") if isinstance(params, dict) else None
            if not isinstance(update, dict):
                return True
            call_id = update.get("toolCallId")
            if update.get("sessionUpdate") == "tool_call":
                if _is_delegation(update) and call_id is not None:
                    ident = str(call_id)
                    if ident not in self.open:
                        target, subagent_type = _identify_call(
                            update, update.get("rawInput"), self.roles)
                        self.open[ident] = (self.delegator, target, when or _now(), subagent_type)
                        self.targets[ident] = target
                return True
            if update.get("sessionUpdate") == "tool_call_update" and call_id is not None:
                ident = str(call_id)
                outcome = {"completed": "answered", "failed": "failed"}.get(update.get("status"))
                found = self.open.get(ident)
                if found is not None and outcome is not None:
                    delegator, target, started, subagent_type = self.open.pop(ident)
                    self.last_ended = when or _now()
                    self.emit(delegator, target, started, outcome, subagent_type)
                return True
            return True
        if method == "session/request_permission":
            params = message.get("params")
            params = params if isinstance(params, dict) else {}
            call = params.get("toolCall") if isinstance(params.get("toolCall"), dict) else {}
            call_id = params.get("toolCallId", call.get("toolCallId"))
            if (_is_delegation(call) or params.get("kind") == TASK_TOOL) and call_id is not None:
                ident = str(call_id)
                if ident not in self.open:
                    target, subagent_type = _identify_call(
                        call, call.get("rawInput", params.get("rawInput")), self.roles)
                    self.open[ident] = (self.delegator, target, when or _now(), subagent_type)
                    self.targets[ident] = target
            options = {}
            for option in params.get("options") or []:
                if isinstance(option, dict) and option.get("optionId") is not None:
                    options[str(option["optionId"])] = option.get("kind")
            if message.get("id") is not None:
                self.permissions[str(message["id"])] = (
                    None if call_id is None else str(call_id), options)
            return True
        result = message.get("result")
        if (isinstance(result, dict) and isinstance(result.get("outcome"), dict)
                and message.get("id") is not None):
            # The client's answer to a `session/request_permission` (`dir` `out` in a transcript).
            pending = self.permissions.pop(str(message["id"]), None)
            if pending is not None:
                call_id, options = pending
                decision = result["outcome"]
                refused = decision.get("outcome") == "cancelled" or (
                    decision.get("outcome") == "selected"
                    and options.get(str(decision.get("optionId"))) == "reject")
                if refused and call_id is not None:
                    found = self.open.pop(call_id, None)
                    if found is not None:
                        delegator, target, started, subagent_type = found
                        self.last_ended = when or _now()
                        self.emit(delegator, target, started, "failed", subagent_type)
            return True
        return False

    def finish(self):
        for delegator, target, started, subagent_type in self.open.values():
            self.last_ended = _now()
            self.emit(delegator, target, started, "never answered", subagent_type)
        self.open = {}


def step_tracker(db, run_id, phase, roles):
    """The tracker a running step feeds: each ended delegation becomes one row, and a row that
    cannot be written never fails the step (the record is a view, not a gate)."""

    def emit(delegator, target, started, outcome, subagent_type=None):
        try:
            record(db, run_id, phase, delegator, target, started, outcome,
                   subagent_type=subagent_type, ended=tracker.last_ended)
        except (sqlite3.Error, WorkflowError):
            pass

    tracker = Tracker(roles, emit)
    return tracker


def from_transcripts(directory, run_id, roles, read, listing):
    """The delegations of an older run, read back from its transcripts.

    ``listing(run_id)`` yields ``(phase, path)`` and ``read(path)`` the records of one file; both are
    seams so the tier that calls this keeps its own path checks. Returns ``(rows, found)`` where
    ``found`` says whether any transcript was present.

    A run recorded before this release reads ``helper, type not recorded`` (`R-OG-82.2`,
    decision D-6): the transcript path never captures the subagent type, only the role
    attribution (`R-OG-82.3`) survives reconstruction.

    ACP-shaped lines are read too (`R-OG-64.8`): a vibe run's `dir` `in` `session/update` tool
    calls and `session/request_permission` requests, plus the `dir` `out` permission results,
    yield the same records as the live path, keyed on the ACP `toolCallId` so a call and its
    update are one record (`R-OG-100.8`); unparseable lines are skipped, never stored
    (`R-OG-100.6`).
    """

    out, found = [], False
    for phase, path in listing(run_id):
        try:
            records = read(path)
        except WorkflowError:
            continue
        found = True

        def emit(delegator, target, started, outcome, _subagent_type=None, phase=phase):
            # D-6: the type an old transcript carries is not recorded; the row reads
            # `helper, type not recorded` whatever the tool call named.
            out.append({"phase": phase, "delegator": delegator, "target": target,
                        "started": started, "ended": tracker.last_ended, "outcome": outcome,
                        "source": "transcript",
                        "subagent_type": None,
                        "display": _display_target(target, None)})

        tracker = Tracker(roles, emit)
        for entry in records[:TRANSCRIPT_RECORD_LIMIT]:
            if isinstance(entry, dict):
                # `R-OG-64.8`: `dir` `in` records plus the `dir` `out` permission results;
                # anything else is ignored by the two branches of `feed` (`R-OG-100.6`).
                tracker.feed(entry, when=entry.get("ts"))
        tracker.finish()
    # `R-OG-100.8`: the recovered rows read in the order the calls started, whatever the
    # order their ends arrived in (a refused permission can end a later-started call first).
    out.sort(key=lambda row: row.get("started") or "")
    return out, found
