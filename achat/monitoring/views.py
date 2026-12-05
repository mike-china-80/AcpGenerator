"""Text renderers shared by the CLI, the GUI view-model and the MCP server.

Every function returns plain text and takes its clock as an argument, so the
derived ``uncertain`` state (``I-3``) is testable at 899, 900 and 901 seconds
without freezing anything. A renderer never writes: the state it reads is
``running`` until a writer changes it, and the display is the only thing that
can differ between two readers.
"""

from datetime import datetime, timezone
import json
from typing import NamedTuple

from .. import errors
from ..presentation import clock, printable
from . import redact, state, transcripts

NO_RUNS = "No runs."
NO_TRANSCRIPTS = "No transcript captured."
NO_OUTCOME = "(no outcome after {threshold} s)"
NO_OUTCOME_WARNING = "attempt {ordinal} of {step} has recorded no outcome after {threshold} s."
NO_OUTCOME_NEXT = "check for partial effects with achat show {run} {step}, then retry."
NO_OUTCOME_SHOW = "No outcome recorded at {at}; the worker may have stopped silently."
NO_OUTCOME_TRANSCRIPT = "Note: this attempt has no recorded outcome; records above are all."


class Rendered(NamedTuple):
    """What a verb prints, and the warnings and next steps that accompany it."""

    lines: list
    warnings: list
    nexts: list

    def extend(self, other):
        return Rendered(self.lines + other.lines, self.warnings + other.warnings, self.nexts + other.nexts)


def is_uncertain(started, moment, threshold=state.UNCERTAIN_AFTER_SECONDS):
    """True when a running attempt's start is at least ``threshold`` seconds old.

    An unparseable, absent or future start is never uncertain: the display must
    degrade to ``running`` rather than invent a crash.
    """

    try:
        parsed = datetime.fromisoformat(str(started))
    except (TypeError, ValueError):
        return False
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return (moment - parsed).total_seconds() >= threshold


def runs_lines(store):
    """``runs list``: id, kind, intention and creation time, four columns."""

    runs = store.runs()
    if not runs:
        return [NO_RUNS]
    return [
        "  ".join(
            (
                printable(run["id"]),
                printable(run["kind"]),
                printable(redact.redact_text(run["intention"])),
                printable(run["created"]),
            )
        )
        for run in runs
    ]


def run_state(rows, stopped):
    """The run's one-word state, derived from its steps and its stop request."""

    statuses = [row["step_status"] for row in rows]
    if statuses and all(status == "passed" for status in statuses):
        return "completed"
    for visible in ("uncertain", "failed", "running", "stopping"):
        if visible in statuses:
            return "stopping" if visible == "stopping" and not stopped else visible
    if stopped:
        return "stopped"
    return "pending"


def latest_rows(rows):
    """The newest attempt row of each step, in step order."""

    grouped = {}
    for row in rows:
        name = row["step"]
        if row["ordinal"] is None:
            grouped.setdefault(name, row)
            continue
        current = grouped.get(name)
        if current is None or current["ordinal"] is None or row["ordinal"] >= current["ordinal"]:
            grouped[name] = row
    ordered = []
    seen = set()
    for row in rows:
        if row["step"] in seen:
            continue
        seen.add(row["step"])
        ordered.append(grouped[row["step"]])
    return ordered


def status(run_id, store, moment, permissions=None, watch=False):
    """``status``: one header line and one three-field block per step."""

    run = store.run(run_id)
    if run is None:
        raise errors.StoreError(f"unknown run {run_id}")
    rows = latest_rows(store.status_rows(run_id))
    lines = []
    header = f"{printable(run['id'])}  {printable(run['kind'])}  {run_state(rows, run['stopped'])}"
    if permissions:
        header += f"  Permissions: {permissions}"
    if watch:
        header += f"  refreshed {clock(state.now(moment)) or '--:--:--'}  (Ctrl+C to exit)"
    lines.append(header)
    warnings, nexts = [], []
    for row in rows:
        name = printable(row["step"])
        if row["ordinal"] is None:
            lines.append(f"  {name}  pending  attempt -  not started")
            continue
        ordinal = int(row["ordinal"])
        status_word = printable(row["attempt_status"])
        if status_word == "running" and is_uncertain(row["started"], moment):
            at = clock(row["started"]) or "--:--:--"
            lines.append(
                f"  {name}  uncertain  attempt {ordinal}  {at}"
                f"  {NO_OUTCOME.format(threshold=state.UNCERTAIN_AFTER_SECONDS)}"
            )
            warnings.append(
                NO_OUTCOME_WARNING.format(
                    ordinal=ordinal, step=name, threshold=state.UNCERTAIN_AFTER_SECONDS
                )
            )
            nexts.append(NO_OUTCOME_NEXT.format(run=printable(run_id), step=name))
            continue
        lines.append(f"  {name}  {status_word}  attempt {ordinal}  {printable(row['started'])}")
    return Rendered(lines, warnings, nexts)


def watch_frame(run_id, store, moment, permissions=None):
    """One frame of ``status --watch``: the same block with the watch header."""

    return status(run_id, store, moment, permissions=permissions, watch=True)


def attempt_transcript_state(root, run_id, step, ordinal):
    """``Transcript: <relative path>`` or ``Transcript: not captured``."""

    path = transcripts.transcript_path(root, run_id, step, ordinal)
    if path.is_file() and path.stat().st_size >= 0 and _has_records(path):
        relative = transcripts.state_relative(root, path)
        if relative:
            return f"Transcript: {relative}"
    return "Transcript: not captured"


def _has_records(path):
    try:
        return bool(path.read_text(encoding="utf-8", errors="replace").strip())
    except OSError:
        return False


def show_lines(run_id, step, store, root, moment, ordinal=None):
    """``show``: every attempt of a step, newest last, with its transcript state."""

    run = store.run(run_id)
    if run is None:
        raise errors.StoreError(f"unknown run {run_id}")
    known = [row["name"] for row in store.steps(run_id)]
    if step not in known:
        raise errors.StoreError(f"unknown step {step}")
    history = store.attempts(run_id, step)
    if ordinal is not None:
        history = [row for row in history if int(row["ordinal"]) == int(ordinal)]
        if not history:
            raise errors.StoreError("no such attempt for this step")
    if not history:
        return Rendered(["No attempts."], [], [])
    lines = []
    warnings, nexts = [], []
    for row in history:
        attempt = int(row["ordinal"])
        lines.append(f"Attempt {attempt}")
        lines.append(f"  {printable(row['status'])}  {printable(row['started'])}")
        if row["finished"]:
            lines.append(f"  Finished: {printable(row['finished'])}")
        lines.append("  " + attempt_transcript_state(root, run_id, step, row["ordinal"]))
        if row["result"]:
            lines.extend(transcripts.wrap_result(redact.redact_text(row["result"])))
        if row["status"] == "running" and is_uncertain(row["started"], moment):
            at = clock(row["started"]) or "--:--:--"
            lines.append("  " + NO_OUTCOME_SHOW.format(at=at))
            warnings.append(
                NO_OUTCOME_WARNING.format(
                    ordinal=attempt, step=printable(step), threshold=state.UNCERTAIN_AFTER_SECONDS
                )
            )
            nexts.append(NO_OUTCOME_NEXT.format(run=printable(run_id), step=printable(step)))
    return Rendered(lines, warnings, nexts)


def resolve_ordinal(store, run_id, step, ordinal=None):
    """The ordinal of the selected attempt: the given one, else the latest."""

    history = store.attempts(run_id, step)
    if not history:
        return None
    if ordinal is None:
        return int(history[-1]["ordinal"])
    known = {int(row["ordinal"]) for row in history}
    if int(ordinal) not in known:
        raise errors.UsageError("no such attempt for this step")
    return int(ordinal)


def transcript_lines(run_id, step, store, root, ordinal=None, raw=False, last=None):
    """``transcript``: the redacted timeline of one attempt, or its raw JSONL."""

    if last is not None and int(last) < 1:
        raise errors.UsageError("--last must be a positive record count")
    if store.run(run_id) is None:
        return Rendered([f"No transcripts for run {run_id}."], [], [])
    if step is None:
        steps = [row["name"] for row in store.steps(run_id)]
        step = next(
            (name for name in reversed(steps) if store.attempt_count(run_id, name)),
            steps[0] if steps else None,
        )
    if step is None:
        return Rendered([f"No transcripts for run {run_id}."], [], [])
    known = [row["name"] for row in store.steps(run_id)]
    if step not in known:
        raise errors.StoreError(f"unknown step {step}")
    selected = resolve_ordinal(store, run_id, step, ordinal)
    if selected is None:
        return Rendered([NO_TRANSCRIPTS], [], [])
    path = transcripts.transcript_path(root, run_id, step, selected)
    records = transcripts.read_transcript(path)
    if not records:
        return Rendered([NO_TRANSCRIPTS], [], [])
    history = {int(row["ordinal"]): row for row in store.attempts(run_id, step)}
    row = history.get(selected)
    lines = [f"{printable(run_id)}  {printable(step)}  attempt {selected}"]
    if raw:
        lines.extend(json.dumps(record) for record in records)
    else:
        lines.extend(transcripts.render(records, last))
    warnings, nexts = [], []
    if (
        row is not None
        and row["status"] == "running"
        and is_uncertain(row["started"], datetime.now(timezone.utc))
    ):
        lines.append(NO_OUTCOME_TRANSCRIPT)
        warnings.append(
            NO_OUTCOME_WARNING.format(
                ordinal=selected, step=printable(step), threshold=state.UNCERTAIN_AFTER_SECONDS
            )
        )
    return Rendered(lines, warnings, nexts)


def protected_attempts(store):
    """``(run, step, ordinal)`` of every attempt a live worker may still write."""

    protected = set()
    for run in store.runs():
        for row in store.status_rows(run["id"]):
            if row["ordinal"] is None:
                continue
            if row["attempt_status"] in ("running", "stopping"):
                protected.add((str(run["id"]), str(row["step"]), str(int(row["ordinal"]))))
    return protected
