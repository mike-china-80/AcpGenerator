"""Text renderers shared by the CLI and the MCP server (spec sections 5-8).

Every function returns a plain-ASCII string; the CLI prints it and MCP tools
wrap the same text into content blocks, so both surfaces render identically.
"""

import json

from . import agents as agents_module
from .state import WorkflowError
from .transcripts import (
    backing_file, check_transcript_path, read_transcript, read_transcript_from, redact, render,
    transcript_path,
)


def runs_text(store):
    return "\n".join(
        f"{run['id']}  {run['kind']}  {run['created']}" for run in store.list_runs()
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
    lines = [f"{run_id}  {run['kind']}  {state}"]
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


def transcript_text(store, run_id, step_name, attempt, raw, last):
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
    records = read_transcript(path)
    if raw:
        return "\n".join(json.dumps(record) for record in records)
    header = f"{run_id}  {step_name}  attempt {attempt_id}"
    lines = render(records, last)
    if not lines:
        return f"{header}\nNo transcript for {run_id} {step_name} attempt {attempt_id}."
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


def follow_transcript(store, run_id, step_name, attempt, last, poll=1.0, sleep=None):
    """`transcript --follow` (spec §5.2/§16.9.2): print the tail, then stream new lines.

    Prints the header plus the last 10 rendered lines (or --last N), then polls
    the backing file every `poll` seconds and prints each new complete line
    (pretty-rendered, redacted at read time). A torn trailing line is held back
    by the offset reader; truncation/rotation triggers a full reload of the last
    10 lines. KeyboardInterrupt propagates to the CLI, which exits 130.
    """
    if sleep is None:
        import time
        sleep = time.sleep
    attempt_id = resolve_transcript_attempt(store, run_id, step_name, attempt)
    if last is not None and last < 1:
        raise WorkflowError("--last must be a positive record count.")
    window = last if last is not None else 10
    path = transcript_path(store.directory, run_id, step_name, attempt_id)
    header = f"{run_id}  {step_name}  attempt {attempt_id}"
    records = [redact(record) for record in read_transcript(path)]  # redacted at read time
    lines = render(records, window)
    if not lines:
        print(f"{header}\nNo transcript for {run_id} {step_name} attempt {attempt_id}.", flush=True)
    else:
        print(header + "\n" + "\n".join(lines), flush=True)
    offset = backing_file(check_transcript_path(path)).stat().st_size
    while True:
        sleep(poll)
        text, new_offset, truncated = read_transcript_from(path, offset)
        if truncated:
            # Rotation/truncation: full reload of the last window lines.
            records = [redact(record) for record in read_transcript(path)]
            lines = render(records, window)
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
            lines = render(new_records)
            if lines:
                print("\n".join(lines), flush=True)
            offset = new_offset


def external_text(source, thread, raw, last, home=None):
    from . import external as external_module  # lazy: L3 module, absent in an L2-only tree
    return external_module.external_text(source, thread, raw, last, home)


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
