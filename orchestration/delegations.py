"""Who really delegated to whom in a run (`R-OG-64`).

While a step runs, each delegation the agent reports is one row: the run, the phase (the step), who
delegated, the role it went to, the time and whether it answered, failed or never answered. What was
said is never stored: the tracker reads the tool call only to find the role, and keeps no prompt, no
description and no result text. A role the console cannot tell is recorded as ``unidentified``.

Only Claude's stream-json reports delegations as tool calls (`Task` or `Agent`, measured on the
captured transcripts of 2026-12-14); another agent kind reports none, and the map says so.

The table is additive and created by the first record, so a store of an earlier release opens as it
was; a run that predates it is filled from its transcripts, marked ``transcript``.
"""

import re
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
#: The role that holds the step's own session: the prompts of every step ask it to act as the Project Lead.
STEP_DELEGATOR = "team_lead"
OUTCOMES = ("answered", "failed", "never answered")
ROLE_FILE = re.compile(r"agents/([a-z][a-z0-9_]*)\.md")
WORD = re.compile(r"[a-z][a-z0-9_]*")
#: Records read per transcript file when a run is filled from its transcripts.
TRANSCRIPT_RECORD_LIMIT = 200000


def ensure_schema(db):
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if TABLE in tables:
        return
    with db:
        db.execute("BEGIN IMMEDIATE")
        for statement in SCHEMA:
            db.execute(statement)


def has_table(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (TABLE,)).fetchone() is not None


def record(db, run_id, phase, delegator, target, started, outcome, source="recorded"):
    """Store one delegation. No text of the delegation is accepted: only the five fields."""

    if outcome not in OUTCOMES:
        raise WorkflowError("A delegation ends answered, failed or never answered.")
    ensure_schema(db)
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "INSERT INTO delegations (run_id, phase, delegator, target, started, outcome, source)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (run_id, phase, delegator, target, started, outcome, source))


def rows(db, run_id):
    """One run's recorded delegations, oldest first; none for a store of an earlier release."""

    if not has_table(db):
        return []
    return [dict(row) for row in db.execute(
        "SELECT phase, delegator, target, started, outcome, source FROM delegations"
        " WHERE run_id = ? ORDER BY id", (str(run_id),))]


def first_recorded(db):
    """The start of the store's oldest delegation recorded while a step ran, or ``None``."""

    if not has_table(db):
        return None
    return db.execute("SELECT MIN(started) FROM delegations WHERE source = 'recorded'").fetchone()[0]


def identify(arguments, roles):
    """The role a delegation went to, from the tool call's own fields, else ``unidentified``.

    The subagent type when it is a role id, else the first ``agents/<id>.md`` the prompt names, else
    a role id that is a whole word of the description. Nothing of the prompt is kept.
    """

    if not isinstance(arguments, dict):
        return UNIDENTIFIED
    roles = set(roles)
    kind = arguments.get("subagent_type")
    if isinstance(kind, str) and kind in roles:
        return kind
    prompt = arguments.get("prompt")
    if isinstance(prompt, str):
        for found in ROLE_FILE.findall(prompt):
            if found in roles:
                return found
    description = arguments.get("description")
    if isinstance(description, str):
        for word in WORD.findall(description.lower()):
            if word in roles:
                return word
    return UNIDENTIFIED


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Tracker:
    """Reads Claude stream-json records and reports each delegation once it ends.

    ``emit(delegator, target, started, outcome)`` is called per delegation. A tool call that gets a
    result is ``answered`` (``failed`` when the result is an error); one still open at
    :meth:`finish` is ``never answered``. A delegation made by a subagent (a record that carries a
    ``parent_tool_use_id``) is attributed to the role its parent went to.
    """

    def __init__(self, roles, emit, delegator=STEP_DELEGATOR):
        self.roles = set(roles)
        self.emit = emit
        self.delegator = delegator
        self.open = {}
        self.targets = {}

    def feed(self, message, when=None):
        if not isinstance(message, dict):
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
                target = identify(block.get("input"), self.roles)
                ident = str(block.get("id"))
                self.open[ident] = (self.targets.get(parent, self.delegator) if parent else self.delegator,
                                    target, when or _now())
                self.targets[ident] = target
            elif kind == "user" and block.get("type") == "tool_result":
                ident = str(block.get("tool_use_id"))
                found = self.open.pop(ident, None)
                if found is not None:
                    self.emit(*found, "failed" if block.get("is_error") else "answered")

    def finish(self):
        for delegator, target, started in self.open.values():
            self.emit(delegator, target, started, "never answered")
        self.open = {}


def step_tracker(db, run_id, phase, roles):
    """The tracker a running step feeds: each ended delegation becomes one row, and a row that
    cannot be written never fails the step (the record is a view, not a gate)."""

    import sqlite3

    def emit(delegator, target, started, outcome):
        try:
            record(db, run_id, phase, delegator, target, started, outcome)
        except (sqlite3.Error, WorkflowError):
            pass

    return Tracker(roles, emit)


def from_transcripts(directory, run_id, roles, read, listing):
    """The delegations of an older run, read back from its transcripts.

    ``listing(run_id)`` yields ``(phase, path)`` and ``read(path)`` the records of one file; both are
    seams so the tier that calls this keeps its own path checks. Returns ``(rows, found)`` where
    ``found`` says whether any transcript was present.
    """

    out, found = [], False
    for phase, path in listing(run_id):
        try:
            records = read(path)
        except WorkflowError:
            continue
        found = True

        def emit(delegator, target, started, outcome, phase=phase):
            out.append({"phase": phase, "delegator": delegator, "target": target,
                        "started": started, "outcome": outcome, "source": "transcript"})

        tracker = Tracker(roles, emit)
        for entry in records[:TRANSCRIPT_RECORD_LIMIT]:
            if isinstance(entry, dict) and entry.get("dir") == "in":
                tracker.feed(entry, when=entry.get("ts"))
        tracker.finish()
    return out, found
