"""Text renderers shared by the CLI and the MCP server (spec sections 5-8).

Every function returns a plain-ASCII string; the CLI prints it and MCP tools
wrap the same text into content blocks, so both surfaces render identically.

The transcript producers call the shared renderer of `transcripts` (`R-A-01`,
`R-A-02`, `R-A-03` in Part A section 5.2 and 16.8): they redact what they read
and pass the console width, so the CLI pretty mode, `--follow`, the MCP tool
and the GUI live tail print the same bytes for the same record.
"""

import json
import sys

from . import agents as agents_module
from .state import PHASES, WorkflowError
from .transcripts import (
    TRANSCRIPT_WIDTH, backing_file, check_transcript_path, read_transcript_details,
    read_transcript_from, redact, redact_text, render_stream, transcript_path,
)

# v1.17 (§11.2, `R-A-12`): the closed render set of the run entry phase.
PHASE_UNKNOWN = "unknown"
PHASE_ABSENT = "-"
# The provenance marker prints on `status` line 1 only, and only for these
# sources: an `explicit` operand carries no marker because the phase value alone
# already says what the operator chose.
MARKED_SOURCES = ("default", "unrecorded")


def phase_label(value) -> str:
    """Map a stored phase to the printed value; the stored value is never echoed.

    A value outside `PHASES` renders `unknown` and a NULL or empty value renders
    `-`, so a forged, newline-bearing or 200-byte value changes no line and no
    line count.
    """
    if value is None or not str(value).strip():
        return PHASE_ABSENT
    return value if value in PHASES else PHASE_UNKNOWN


def phase_token(run, marker=False) -> str:
    """The `  phase <value>` token, plus ` (<source>)` where the marker is allowed."""
    value = phase_label(run["phase"])
    token = f"  phase {value}"
    if marker and value in PHASES and run["phase_source"] in MARKED_SOURCES:
        token += f" ({run['phase_source']})"
    return token


def _empty_state(run_id, step_name, attempt_id) -> str:
    """The empty-transcript sentence of Part A §5.2 (present, nothing captured)."""
    return f"No transcript for {run_id} {step_name} attempt {attempt_id}."


def _warn(message: str) -> None:
    """Write one warning line to stderr; the rendered text stays on stdout."""
    print(f"Warning: {message}", file=sys.stderr)


def _redacted(entry) -> dict:
    """Redact one stored entry: a record through `redact()`, a raw line unchanged.

    One redaction invariant (`R-A-03`): the reset load, every delta, the CLI, the
    MCP tool and the GUI pane mask alike, so no surface prints a line whose
    fields redaction would change.
    """
    if "record" in entry:
        return {"record": redact(entry["record"])}
    return entry


def runs_text(store):
    return "\n".join(
        f"{run['id']}  {run['kind']}  {run['created']}{phase_token(run)}"
        for run in store.list_runs()
    )


def status_lines(store, run_id, recover=True):
    # recover=True (CLI default) marks a dead worker's run uncertain; the L5 GUI
    # polls read-only and passes recover=False (spec section 16.2).
    current = store.current(run_id)
    if recover and current is not None and current["status"] == "running":
        try:
            with store.lock(run_id):
                store.recover(run_id)
        except WorkflowError:
            pass  # The worker is still active.
    run = store.run(run_id)
    steps = store.steps(run_id)
    current = next((step for step in steps if step["status"] != "passed"), None)
    if current is None:
        state = "completed"
    elif current["status"] == "uncertain":
        state = "needs inspection"
    elif run["paused"]:
        state = "stop requested" if current["status"] == "running" else "stopped"
    else:
        state = current["status"]
        if current["name"] == "approval":
            state = "awaiting approval"
    lines = [f"{run_id}  {run['kind']}  {state}{phase_token(run, marker=True)}"]
    for step in steps:
        status = step["status"]
        if step["name"] == "approval" and current is not None and current["name"] == "approval":
            status = "awaiting approval"
        attempt = f"  attempt {step['current_attempt']}  {step['started']}" if step["started"] else ""
        if step["turn_id"]:
            label = "ACP session"
            turn = f"  {label} {step['turn_id']}"
        else:
            turn = ""
        lines.append(f"  {step['name']:<20} {status}{attempt}{turn}")
    return lines


def history_text(store, run_id, step):
    history = store.history(run_id, step)
    if not history:
        return "No attempts."
    lines = []
    for attempt in history:
        lines.append(f"Attempt {attempt['id']}  {attempt['status']}  {attempt['started']}")
        if attempt["finished"]:
            lines.append(f"Finished: {attempt['finished']}")
        if attempt["thread_id"]:
            lines.append(f"ACP session: {attempt['thread_id']}")
        if attempt["result"]:
            lines.append(attempt["result"])
    return "\n".join(lines)


def transcript_text(store, run_id, step_name, attempt, raw, last, width=TRANSCRIPT_WIDTH):
    """The pretty timeline, or the stored redacted JSONL under `raw`.

    Four states stay distinguishable and no message names a filesystem path: an
    absent transcript raises `WorkflowError` (stderr, exit 1), a present but
    empty one returns the empty-state sentence (stdout, exit 0), a present but
    unparsable one adds a stderr warning, and a stored line that is not JSON is
    labelled `RAW` by the renderer.
    """
    if attempt is not None and attempt < 1:
        raise WorkflowError("--attempt must be a positive attempt id.")
    if last is not None and last < 1:
        raise WorkflowError("--last must be a positive record count.")
    history = store.history(run_id, step_name)
    current = next(step for step in store.steps(run_id) if step["name"] == step_name)
    attempt_id = attempt if attempt is not None else current["current_attempt"]
    if attempt_id is None:
        raise WorkflowError(f"Step {step_name} has no attempt yet, so no transcript.")
    if attempt is not None and attempt_id not in {row["id"] for row in history}:
        raise WorkflowError(f"Unknown attempt {attempt_id} for step {step_name}.")
    path = transcript_path(store.directory, run_id, step_name, attempt_id)
    details = read_transcript_details(path)
    if not details["present"]:
        raise WorkflowError(
            f"No transcript for {run_id} {step_name} attempt {attempt_id}: nothing was captured."
        )
    if raw:
        # `--raw` prints the stored JSONL through the same gate as the pretty path
        # (`R-A-03`): a transcript written before a rule landed still carries its
        # secret in its record, and no surface may print a line whose fields
        # `redact()` would change. For a file the current writer produced the
        # masking is already stored and `redact()` is idempotent on it, so this
        # output stays byte-identical to the stored text - dict order and default
        # `json.dumps` separators included. A stored line that is not JSON is not a
        # record and goes through `redact_text()` for the same reason: an
        # unparsable line is exactly the shape no capture path vouches for; a torn
        # trailing line is not a line yet and is not printed.
        return "\n".join(json.dumps(redact(entry["record"])) if "record" in entry
                         else redact_text(entry["raw"])
                         for entry in details["entries"])
    if details["unparsed"]:
        _warn(f"{details['unparsed']} stored line(s) of this transcript are not JSON; "
              f"they render as RAW.")
    header = f"{run_id}  {step_name}  attempt {attempt_id}"
    lines = render_stream([_redacted(entry) for entry in details["entries"]], last, width)
    if not lines:
        return f"{header}\n{_empty_state(run_id, step_name, attempt_id)}"
    return header + "\n" + "\n".join(lines)


def resolve_transcript_attempt(store, run_id, step_name, attempt):
    """Shared attempt resolution for transcript_text and follow_transcript (spec §5.2)."""
    if attempt is not None and attempt < 1:
        raise WorkflowError("--attempt must be a positive attempt id.")
    history = store.history(run_id, step_name)
    current = next(step for step in store.steps(run_id) if step["name"] == step_name)
    attempt_id = attempt if attempt is not None else current["current_attempt"]
    if attempt_id is None:
        raise WorkflowError(f"Step {step_name} has no attempt yet, so no transcript.")
    if attempt is not None and attempt_id not in {row["id"] for row in history}:
        raise WorkflowError(f"Unknown attempt {attempt_id} for step {step_name}.")
    return attempt_id


def follow_transcript(store, run_id, step_name, attempt, last, width=TRANSCRIPT_WIDTH,
                      poll=1.0, sleep=None):
    """`transcript --follow` (spec §5.2/§16.9.2): print the tail, then stream new lines.

    Prints the header plus the last 10 rendered lines (or --last N), then polls
    the backing file every `poll` seconds and prints each new complete line
    (rendered by the same shared renderer at the same width, redacted at read
    time). A torn trailing line is held back by the offset reader;
    truncation/rotation triggers a full reload of the last 10 lines.
    KeyboardInterrupt propagates to the CLI, which exits 130.
    """
    if sleep is None:
        import time
        sleep = time.sleep
    attempt_id = resolve_transcript_attempt(store, run_id, step_name, attempt)
    if last is not None and last < 1:
        raise WorkflowError("--last must be a positive record count.")
    window = last if last is not None else 10
    path = transcript_path(store.directory, run_id, step_name, attempt_id)
    details = read_transcript_details(path)
    if not details["present"]:
        raise WorkflowError(
            f"No transcript for {run_id} {step_name} attempt {attempt_id}: nothing was captured."
        )
    header = f"{run_id}  {step_name}  attempt {attempt_id}"
    lines = render_stream([_redacted(entry) for entry in details["entries"]], window, width)
    if not lines:
        print(f"{header}\n{_empty_state(run_id, step_name, attempt_id)}", flush=True)
    else:
        print(header + "\n" + "\n".join(lines), flush=True)
    offset = backing_file(check_transcript_path(path)).stat().st_size
    while True:
        sleep(poll)
        text, new_offset, truncated = read_transcript_from(path, offset)
        if truncated:
            # Rotation/truncation: full reload of the last window lines.
            reloaded = read_transcript_details(path)["entries"]
            lines = render_stream([_redacted(entry) for entry in reloaded], window, width)
            if lines:
                print("\n".join(lines), flush=True)
            offset = backing_file(check_transcript_path(path)).stat().st_size
            continue
        if text:
            new_records = []
            for line in text.splitlines():
                if not line.strip():
                    continue
                try:
                    new_records.append(json.loads(line))
                except ValueError:
                    continue
            lines = render(new_records, width=width)
            if lines:
                print("\n".join(lines), flush=True)
            offset = new_offset


def external_text(source, thread, raw, last, home=None, width=TRANSCRIPT_WIDTH):
    from . import external as external_module  # lazy: L3 module, absent in an L2-only tree
    return external_module.external_text(source, thread, raw, last, home, width)


def detect_text(report):
    lines = [agents_module.format_agent(row) for row in report["agents"]]
    lines.append(f"detected {report['detected']}, new {report['new']}, gone {report['gone']}")
    if not report["agents"]:
        lines.append("No agents detected.")
    return "\n".join(lines)


def prune_text(report):
    lines = [agents_module.format_agent(row) for row in report["agents"]]
    lines.append(f"gone {report['gone']}, pruned {report['pruned']}")
    if not report["agents"]:
        lines.append("No agents detected.")
    return "\n".join(lines)


def agents_list_text(rows):
    if not rows:
        return "No agents detected."
    return "\n".join(agents_module.format_agent(row) for row in rows)


def discover_text(report):
    lines = []
    if not report["servers"]:
        lines.append("No ACP servers configured.")
    for server in report["servers"]:
        state = "ok" if server["ok"] else "no"
        line = f"{server['name']:<20} {state}  threads {len(server['threads'])}"
        if not server["ok"] and server.get("error"):
            line += f"  error: {server['error']}"
        lines.append(line)
        for thread in server["threads"]:
            if isinstance(thread, dict):
                lines.append(f"  thread {thread.get('id', '?')}  {thread.get('name', thread.get('thread_name', ''))}")
    if report["agents"]:
        lines.append("")
        lines.extend(agents_module.format_agent(row) for row in report["agents"])
    else:
        lines.append("No agents detected.")
    return "\n".join(lines)


def rotate_text(report):
    if not report["rotated"] and not report["kept"] and not report["skipped"]:
        return "No transcripts to rotate."
    lines = []
    for path in report["rotated"]:
        lines.append(f"{'would rotate' if report['dry_run'] else 'rotated'}  {path}")
    for path in report["skipped"]:
        lines.append(f"skipped  {path}")
    lines.append(f"rotated {len(report['rotated'])}, kept {len(report['kept'])}, skipped {len(report['skipped'])}")
    return "\n".join(lines)
