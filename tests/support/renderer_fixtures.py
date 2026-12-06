"""Stored transcript fixtures for the renderer evidence: stored, never captured.

A **stored** fixture is a Python record literal in this file. A reviewer reads
the exact input in the diff, an assertion that fails is reproducible from the
repository alone, on any host, at any later date, and no tool version can change
what the test asserts. A **captured** fixture would be a transcript of one run:
opaque bytes produced by one agent build on one clock, with whatever the capture
path masked at that moment already applied, so it would drift whenever the tool
drifted and it could never carry a byte the capture path removes. Two of the
fixture sets below exist only because of that difference:

- the control-byte set must **contain** `chr(27)` and `chr(7)` for the
  one-physical-line property to have anything to remove;
- the sentinel set must **contain** a secret in a stored file for the read- and
  render-time redaction to have anything to mask (`R-A-03`).

Neither could be captured through `transcripts.TranscriptWriter`, which redacts
at capture time and would strip those bytes before they reached a file.

The builder writes a file only when the subject under test reads one - the CLI
(`views.transcript_text`), the MCP `orchestration_transcript` tool and the GUI
live tail. A test that renders in memory calls :func:`records` directly, so the
fixture is a file only where a file is the thing being tested.
"""

import json
import shutil
import tempfile
from pathlib import Path

from orchestration import transcripts
from orchestration.state import Store

# One fixed stamp, so a full-line assertion is possible: `HH:MM:SS` is 14:10:43.
STAMP = "2026-12-05T14:10:43.718246+00:00"

# Twelve ASCII bytes: short enough that the 80-column fit keeps the whole
# `"api_key": "<value>"` field of the rendered `UPDATE` line, so a leak is
# visible on the fitted line as well as on the unfitted one.
SENTINEL = "SENTINEL7f3a"

# The bytes the withdrawn `clip()` (`" ".join(text.split())`) leaves in place.
ESC = chr(27)
BEL = chr(7)
ANSI_REMNANT = "[31m"

# The record keys an envelope may carry at its top level. The sentinel set is
# asserted against this set: a sentinel under one of these keys would be masked
# by the capture path of any real run, so it would prove nothing about
# rendering. Every sentinel therefore sits in a rendered field below `params`.
ENVELOPE_KEYS = frozenset({"ts", "seq", "dir", "method", "params", "id", "result",
                           "error", "level", "payload"})


def record(**fields):
    """One stored envelope: a timestamp, a sequence number, a direction."""
    base = {"ts": fields.pop("ts", STAMP), "seq": fields.pop("seq", 1),
            "dir": fields.pop("dir", "in")}
    base.update(fields)
    return base


def session_update(session_update_kind, seq=1, direction="in", **fields):
    """One `session/update` record whose `update` carries the given kind."""
    update = {"sessionUpdate": session_update_kind}
    update.update(fields)
    return record(seq=seq, dir=direction, method="session/update",
                  params={"sessionId": "fixture-session", "update": update})


def item_completed(item, seq=1):
    """One `item/completed` record carrying `item`."""
    return record(seq=seq, method="item/completed",
                  params={"sessionId": "fixture-session", "item": item})


def stderr_record(level, payload, seq=1):
    """One section 16.10 backend stderr record: `dir` stderr, a level, a payload."""
    return record(seq=seq, dir="stderr", level=level, payload=payload)


def records():
    """The stored record set: one record per row of the frozen format table.

    Frozen table: `docs/tasks/transcript-renderer.md` section 4. The order is the
    stored file order, so a window (`--last`) and a `RAW` line's position are
    asserted against a stable input.
    """
    return [
        # envelope, outbound request
        record(seq=1, dir="out", id=1, method="turn/start",
               params={"prompt": "plan the release"}),
        # PROMPT: item, kind userMessage, flat text
        item_completed({"type": "userMessage", "text": "plan the release"}, seq=2),
        # AGENT: item, kind agentMessage, flat text
        item_completed({"type": "agentMessage", "text": "reading the plan"}, seq=3),
        # AGENT: update, body from the ACP content list
        session_update("agent_message_chunk", seq=4,
                       content=[{"type": "text", "text": "one physical line, streamed"}]),
        # THOUGHT: update, body from the ACP content dict
        session_update("agent_thought_chunk", seq=5,
                       content={"type": "text", "text": "weighing the two options"}),
        # TOOL: update, nested toolCall plus a first content text
        session_update("tool_call", seq=6, toolCallId="call-1",
                       toolCall={"title": "Starting team_lead", "kind": "execute",
                                 "status": "in_progress"},
                       content=[{"type": "text", "text": "first output line"}]),
        # TOOL: item, kind functionCall, the legacy `name` title source
        item_completed({"type": "functionCall", "name": "grep", "status": "completed",
                        "kind": "search"}, seq=7),
        # PERMISSION: three named options
        record(seq=8, id=14, method="session/request_permission",
               params={"sessionId": "fixture-session",
                       "toolCall": {"toolCallId": "t1", "title": "sensitive-file read (bash)"},
                       "options": [{"optionId": "allow_once", "name": "Allow once"},
                                   {"optionId": "allow_always", "name": "Allow always"},
                                   {"optionId": "reject_once", "name": "Deny"}]}),
        # envelope: a result carrying a permission outcome
        record(seq=9, dir="out", id=14,
               result={"outcome": {"outcome": "selected", "optionId": "allow_once"}}),
        # USAGE: every counter present
        session_update("usage_update", seq=10, used=55245, size=400000,
                       _meta={"promptTokens": 529440, "completionTokens": 9549,
                              "cachedTokens": 478080, "totalTokens": 538989}),
        # USAGE: every counter absent, so the `-` form is covered as well
        session_update("usage_update", seq=11),
        # STATUS: the structured final agent message
        item_completed({"type": "agentMessage",
                        "text": json.dumps({"ok": True, "summary": "all good"})}, seq=12),
        # UPDATE: a kind the closed label set does not name
        session_update("someFutureUpdate", seq=13, detail="unrecognised kind"),
        # ERROR: an error item
        item_completed({"type": "error", "message": "the backend refused the turn"}, seq=14),
        # WARN and the unlabelled stderr form of `R-A-01` clause (e)
        stderr_record("warn", "unrecognized configuration setting", seq=15),
        stderr_record("info", "backend ready", seq=16),
        # envelope: an error response
        record(seq=17, id=2, error={"code": -32601, "message": "no such method"}),
    ]


def raw_lines():
    """The stored lines that are not JSON: `RAW` has a payload of its own."""
    return ["not json at all"]


def jsonl(entries=None):
    """The stored set as JSONL text, one record per line, newline-terminated."""
    stored = records() if entries is None else entries
    return "".join(json.dumps(entry) + "\n" for entry in stored)


def stored_lines(entries=None):
    """The stored record lines as a list, exactly as the writer would append them."""
    return [json.dumps(entry) for entry in (records() if entries is None else entries)]


def scratch_directory(testcase, prefix="renderer-fixtures-"):
    """A temporary directory registered for cleanup on the test case."""
    directory = Path(tempfile.mkdtemp(prefix=prefix))
    testcase.addCleanup(lambda: shutil.rmtree(directory, ignore_errors=True))
    return directory


def seeded_run(root, entries=None, extra_lines=(), step="plan"):
    """Create a real run, step and attempt under `root`, and store the fixture.

    The registry is the real `Store`, driven through its own public verbs, so the
    fixture cannot drift from the writer's validation. `root` is the workspace an
    operator would point the CLI or the MCP server at; the orchestrator
    directory is `root / ".acp-orchestrator"`.
    """
    directory = Path(root) / ".acp-orchestrator"
    store = Store(directory)
    try:
        run_id = store.create("plan", "stored fixture request", [(step, {})])
        attempt = store.claim(run_id)[1]
    finally:
        store.close()
    path = write_transcript(directory, run_id, step, attempt, entries, extra_lines)
    return {"root": Path(root), "directory": directory, "run": run_id, "step": step,
            "attempt": attempt, "path": path}


def write_transcript(directory, run_id, step, attempt, entries=None, extra_lines=()):
    """Write the stored set, plus any extra non-JSON lines, as one attempt's JSONL."""
    path = transcripts.transcript_path(Path(directory), run_id, step, attempt)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = jsonl(entries) + "".join(str(line) + "\n" for line in extra_lines)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def sentinel_records():
    """The sentinel set: a secret inside a rendered field of an unknown kind.

    `UPDATE <kind> <clipped JSON>` prints the payload, so this record's `api_key`
    field is a field the renderer *prints*. That makes the record a test of
    rendering rather than of capture: a secret on a top-level envelope key would
    be masked by any capture path before a surface ever saw it (`R-A-03`, frozen
    table section 4, `UPDATE` row).

    `api_key` is the payload's **first** key on purpose. `fit()` keeps only the
    head of an `UPDATE` line's detail at 80 columns, so a secret further right
    would be dropped by the width step and a leak would be invisible on the
    fitted line - the assertion would then be unable to fail. First place, the
    masked form and the unmasked value both survive the fit.
    """
    update = {"api_key": SENTINEL, "sessionUpdate": "futureKind", "note": "rendered field"}
    return [record(seq=1, method="session/update",
                   params={"sessionId": "fixture-session", "update": update})]


# The planted key of the mask-token set: a shape 8 prefixed provider key, written
# in the clear, as a line stored before the rule that masks it landed.
MASK_TOKEN = "sk-" + "A" * 20


def mask_token_lines():
    """The mask-token set: stored lines that carry a planted `sk-` key in clear.

    These are the lines a `--raw` surface prints *as stored*, and neither is
    masked by the capture path of this run: they are what a transcript written
    before shape 8 lost its left delimiter - or before any rule landed - already
    holds on disk, which is the residue the two surfaces are gated against. Two
    lines, one per kind of stored line the surfaces hand out, in this order:

    - a **JSON** line whose `detail` field carries the key: a record, so `views`'
      `--raw` arm re-serializes it through `redact()` while `external`'s prints
      the stored line of the record the reader built;
    - a line that is **not JSON**, so it is not a record at all: the unparsable
      form, whose only gate is the one the surface applies itself.

    `redact_text` masks both, so a surface that gates its stored line masks the
    key whatever shape the line has, and a surface that does not prints the key
    twice. The shared `records()` set is deliberately not touched: the
    six-producer equality test measures that set and must keep measuring it.
    """
    return [json.dumps({"method": "session/update", "detail": MASK_TOKEN}),
            f"stored line, not JSON: detail={MASK_TOKEN}"]


def sentinel_paths(entries, sentinel=SENTINEL):
    """Every path at which `sentinel` occurs in `entries`, as a key tuple."""
    found = []

    def walk(node, path):
        if isinstance(node, dict):
            for key, value in node.items():
                walk(value, path + (key,))
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, path + (index,))
        elif sentinel in str(node):
            found.append(path)

    for index, entry in enumerate(entries):
        walk(entry, (index,))
    return found


def control_byte_records():
    """The control-byte set: records whose *stored* fields carry ESC and BEL.

    The frozen table requires one physical line per record. These fields carry an
    ANSI colour sequence, a bare BEL, a tab, a carriage return and a newline, so
    a renderer that only splits on whitespace leaves both a raw control byte and
    an ANSI remnant behind.
    """
    payload = f"colour {ESC}[31mred{ESC}[0m bell{BEL} tab\there cr\rhere nl\nhere"
    return [
        session_update("agent_message_chunk", seq=1, text=payload),
        session_update("agent_thought_chunk", seq=2,
                       content={"type": "text", "text": f"thinking {ESC}[1mbold{ESC}[0m{BEL}"}),
        stderr_record("warn", f"warning {ESC}[33mnoise{ESC}[0m{BEL}", seq=3),
    ]


def control_byte_raw_line():
    """One stored line that is not JSON and carries ESC and BEL."""
    return f"garbage {ESC}[31mred{ESC}[0m{BEL}"


def flat_text_item():
    """The old flat-`text` fixture: an item body carried only in the ACP shape.

    The withdrawn body reader read `text` and nothing else, so this record
    rendered as a label with no body. The current reader also reads the ACP
    `content` shape (frozen table, `AGENT` row), so the same record renders its
    text.
    """
    return {"type": "agentMessage",
            "content": [{"type": "text", "text": "the body the flat reader never saw"}]}


def journal_records():
    """Stored external-journal records: one of the journal's own kind, one console line."""
    return [
        {"sequence": 42, "type": "user_message", "payload": {"text": "hi"}},
        session_update("usage_update", seq=1, used=1, size=2),
    ]


def journal_text():
    """The stored journal as JSONL text, in the order a journal holds it."""
    return jsonl(journal_records())
