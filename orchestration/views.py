"""Text renderers shared by the CLI and the MCP server (spec sections 5-8).

Every function returns a printable string; the CLI prints it and MCP tools wrap
the same text into content blocks, so both surfaces render identically. One
surface is UTF-8 and says so: the questions block of `R-A-24`, which prints a
French question with its accents (`S1-54`). Its width is measured in display
columns, not in code points (`RD-473`).

The transcript producers call the shared renderer of `transcripts` (`R-A-01`,
`R-A-02`, `R-A-03` in Part A section 5.2 and 16.8): they redact what they read
and pass the console width, so the CLI pretty mode, `--follow`, the MCP tool
and the GUI live tail print the same bytes for the same record.
"""

import datetime
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

from . import agents as agents_module
from . import textsafe
from .state import PHASES, WorkflowError, heartbeat_is_fresh
from .transcripts import (
    ELLIPSIS, TRANSCRIPT_WIDTH, backing_file, check_transcript_path, clip,
    read_transcript_details, read_transcript_from, redact, redact_text,
    render_stream, transcript_path, truncate,
)

# v1.17 (§11.2, `R-A-12`): the closed render set of the run entry phase.
PHASE_UNKNOWN = "unknown"
PHASE_ABSENT = "-"
# The provenance marker prints on `status` line 1 only, and only for these
# sources: an `explicit` operand carries no marker because the phase value alone
# already says what the operator chose.
MARKED_SOURCES = ("default", "unrecorded")

# v2.3.0 (§11.5 `R-A-24`, `PD-R-15`/`PD-R-40`): the questions block. One width
# for every line the console prints in that block, one header that fills it
# exactly, one literal marker, and a closing pair of two lines that says where an
# answer is given - the operator delegate in the primary thread, never this
# command. The width is the block's own constant, not the transcript's
# (`S1-54`): the two are different surfaces and nothing binds them together.
QUESTIONS_WIDTH = 80
QUESTIONS_HEADER = "Open operator questions".ljust(QUESTIONS_WIDTH, "-")
RECOMMENDED_MARKER = " (recommended)"
# `R-A-24`'s closing pair, printed at column 0 as two lines of 59 and 38 columns
# (`RD-474`): the sentence is 98 code points and the two halves recover it by
# joining this clause's own line break with one space, so a transcription that
# reads that break as a newline is a defect in the transcription.
QUESTIONS_CLOSING_FIRST = "Answer through the operator_delegate in the primary thread;"
QUESTIONS_CLOSING_SECOND = "nothing is answered from this command."
QUESTIONS_CLOSING = f"{QUESTIONS_CLOSING_FIRST} {QUESTIONS_CLOSING_SECOND}"
QUESTIONS_EMPTY = "No open questions for {}."
# `R-A-24`'s ordinal rule: an integer inside this range prints itself, and any
# other stored value prints the dash rather than being echoed.
ORDINAL_FIRST = 1
ORDINAL_LAST = 999
ORDINAL_ABSOLUTE = "-"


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


def _printable(text) -> str:
    """Printable UTF-8 for the questions block (`R-A-24`, `S1-54`, `R-OG-30.3`).

    The one rule of :mod:`orchestration.textsafe`: a French question keeps its
    accents, and a control, a format character or a bidirectional override renders
    `?`, so an operator question cannot reorder its own row (`RD-472`).
    """

    return textsafe.printable(text)


def display_columns(text) -> int:
    """The width of ``text`` in display columns (`R-A-24`, `RD-473`, `R-OG-30.4`)."""

    return textsafe.display_columns(text)


def _ordinal(value) -> str:
    """One option's ordinal, printed `-` outside `1..999` (`R-A-24`).

    A stored ordinal is never echoed unvalidated: a forged or `TEXT` value prints
    the dash, so no row can widen itself with an operand the clause never
    allowed.
    """
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        return ORDINAL_ABSOLUTE
    return str(number) if ORDINAL_FIRST <= number <= ORDINAL_LAST else ORDINAL_ABSOLUTE


def _without_marker(text) -> str:
    """`text` with every literal ` (recommended)` removed (`R-A-24`).

    The removal is a print-time rule, so a label that carries the marker's own
    text - with or without its leading space, at any position or at its opening
    - cannot print a second occurrence and make one question look endorsed
    twice. It runs after masking and before the budget, so the removal is never
    what truncation did.
    """
    cleaned = str(text).replace(RECOMMENDED_MARKER, "")
    bare = RECOMMENDED_MARKER.strip()
    while bare and cleaned.startswith(bare):
        cleaned = cleaned[len(bare):]
    return cleaned


def _fit(text, budget, strip_marker=False) -> str:
    """Mask, strip a marker, clip, truncate to `budget` columns; then drop `?`.

    The order is the clause's: the mask runs first so a shaped secret is masked
    before any cut can split it, the label's own marker text is removed next
    (`R-A-24`), `clip()` collapses whitespace and drops control bytes so one
    field stays one line, and only then is the field truncated - so the marker a
    caller appends afterwards is never the part that gets cut. The cut goes
    through `transcripts.truncate` measured in display columns, which is the
    tree's one truncation rule: a cut landing inside `***REDACTED***` keeps the
    masked value whole, so no line this block prints shows a fragment of a
    masked value.
    """
    masked = redact_text(text)
    if strip_marker:
        masked = _without_marker(masked)
    return _printable(truncate(clip(masked), budget, measure=display_columns))


def questions_text(store, run_id) -> str:
    """The open questions of one run, in the block of §11.5 `R-A-24`.

    One question line prefixed `Q{j}/{n} `, one option row per option shaped
    `  {j}) {label}`, the endorsed row (and only it) appending the literal marker,
    and the closing pair naming the operator delegate. A register with nothing
    open prints the empty-state sentence and no header. The width of every line
    is measured in display columns, and the text is printable UTF-8 (`S1-54`).
    """
    questions = store.questions(run_id)
    if not questions:
        return QUESTIONS_EMPTY.format(run_id)
    lines = [QUESTIONS_HEADER]
    total = len(questions)
    for index, item in enumerate(questions, 1):
        prefix = f"Q{index}/{total} "
        lines.append(prefix + _fit(item["question"]["text"],
                                   QUESTIONS_WIDTH - display_columns(prefix)))
        for option in item["options"]:
            option_prefix = f"  {_ordinal(option['option_ordinal'])}) "
            marker = RECOMMENDED_MARKER if option["recommended"] else ""
            budget = (QUESTIONS_WIDTH - display_columns(option_prefix)
                      - display_columns(marker))
            lines.append(option_prefix
                         + _fit(option["label"], budget, strip_marker=True)
                         + marker)
    lines.extend((QUESTIONS_CLOSING_FIRST, QUESTIONS_CLOSING_SECOND))
    return "\n".join(lines)


def runs_text(store):
    return "\n".join(
        f"{run['id']}  {run['kind']}  {run['created']}{phase_token(run)}"
        for run in store.list_runs()
    )


#: `R-OG-85.2`: the word of a run whose steps all passed but whose delivery failed.
#: It never reads plain "completed": nothing was merged.
DELIVERY_FAILED_STATE = "completed, delivery failed"


#: The exact command that retries a delivery (`R-OG-83.4`, `R-OG-85.2`).
DELIVERY_RETRY_COMMAND = "python -m orchestration deliver --release"
WAITING_COMMIT_MARK = "waiting commit: "


def delivery_failure(run):
    """What a run's recorded delivery error says (`R-OG-85.2`), or ``None``.

    ``reason`` is the masked git message, ``commit`` the commit waiting to be
    delivered (the stored error carries it after a newline, so no column is
    added, D-3), ``command`` the exact retry command.
    """

    error = run["delivery_error"] if "delivery_error" in run.keys() else None
    if not error:
        return None
    reason, mark, commit = str(error).rpartition("\n" + WAITING_COMMIT_MARK)
    if not mark:
        reason, commit = str(error), None
    return {"reason": reason, "commit": commit or None, "command": DELIVERY_RETRY_COMMAND}


#: `R-OG-97` (L10): the word of a run whose delivery failed in the console but whose waiting
#: commit is already on the default branch (merged by hand or by `deliver`).
DELIVERED_BY_HAND_STATE = "completed, delivered by hand"


def _git_text(workspace, *args):
    # The delivery's own launcher: resolved executable and minimal environment (`R-A-62`),
    # so a `git` planted in the checkout never runs and no token is handed to the child.
    from . import delivery

    try:
        done = delivery.default_git(workspace, *args, check=False)
    except (delivery.DeliveryError, OSError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def _release_published(workspace, reason, commit):
    """Whether a release the delivery failed to publish exists now, tag and remote branch."""

    from . import delivery

    found = re.match(re.escape(delivery.RELEASE_FAILED_MARK) + r"(v\d+\.\d+\.\d+):", reason)
    if not found:
        return True
    return all(
        _git_text(workspace, "merge-base", "--is-ancestor", commit, ref) is not None
        for ref in (f"refs/tags/{found.group(1)}", f"refs/remotes/origin/{found.group(1)}"))


def delivered_by_hand(store, run):
    """``{"commit", "merged_as", "branch"}`` when the waiting commit is already on the default branch.

    Derived from git alone (`merge-base --is-ancestor`), read-only and local: the commit is the one the
    delivery error recorded, never a value the run supplies in free text. ``None`` otherwise.
    """

    failure = delivery_failure(run)
    commit = failure["commit"] if failure else None
    if not commit or not re.fullmatch(r"[0-9a-f]{7,64}", commit):
        return None
    workspace = Path(store.directory).parent
    if _git_text(workspace, "rev-parse", "--verify", "-q", commit + "^{commit}") is None:
        return None
    candidates = []
    head = _git_text(workspace, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        candidates.append(head)
    candidates += ["main", "master"]
    for branch in candidates:
        if _git_text(workspace, "rev-parse", "--verify", "-q", branch + "^{commit}") is None:
            continue
        if _git_text(workspace, "merge-base", "--is-ancestor", commit, branch) is None:
            continue
        if not _release_published(workspace, failure["reason"], commit):
            return None
        # Oldest first, with no `-1`: git limits before it reverses, which would name the
        # newest merge instead of the one that brought the commit in.
        merges = (_git_text(workspace, "log", "--merges", "--first-parent", "--ancestry-path",
                            "--reverse", "--format=%H", f"{commit}..{branch}") or "").split()
        merge = merges[0] if merges else None
        if merge and _git_text(workspace, "merge-base", "--is-ancestor", commit, merge + "^1") is not None:
            merge = None  # the commit was already on the branch before that merge
        merged = merge or _git_text(workspace, "rev-parse", commit + "^{commit}") or commit
        return {"commit": commit, "merged_as": merged[:7], "branch": branch}
    return None


def delivered_by_hand_text(found):
    return f"merged as {found['merged_as']} outside the console (on {found['branch']})."


def delivery_failure_text(failure):
    """The one sentence the list and the run page print for a failed delivery."""

    commit = failure["commit"] or "not recorded"
    return (f"{failure['reason']} Waiting commit: {commit}. Retry: {failure['command']}")


def run_state(store, run_id):
    """The run's state word **and** its current step, decided once (`R-OG-5.2`).

    One decision, two renderers: :func:`status_lines` prints the word and the
    served tier projects the same word into JSON, so the page and the command
    line cannot disagree about a run neither of them changed. The order of the
    limbs is the console's own, and each of the five words has one cause: a
    finished step list is `completed`, an `uncertain` attempt is `needs
    inspection` whatever the pause says, a paused run is `stop requested` while
    its attempt still runs and `stopped` otherwise, and an `approval` step is
    `awaiting approval` rather than its own stored status.
    """

    run = store.run(run_id)
    steps = store.steps(run_id)
    current = next((step for step in steps if step["status"] != "passed"), None)
    if current is None:
        # `R-OG-83.2`: a failed delivery marks the run `delivery failed` even
        # though every step passed; a successful retry clears the error.
        delivery_error = run["delivery_error"] if "delivery_error" in run.keys() else None
        if delivery_error:
            if delivered_by_hand(store, run) is not None:
                return DELIVERED_BY_HAND_STATE, None
            return DELIVERY_FAILED_STATE, None
        return "completed", None
    if current["status"] == "uncertain":
        return "needs inspection", current
    if run["paused"]:
        if current["status"] != "running":
            return "stopped", current
        # `R-OG-16.5`: "stop requested" is a promise that something will stop. A
        # run whose recorded worker is gone reads `stopped` at once, so the page
        # never shows a request nothing will answer. The read decides the word and
        # writes nothing: the row is closed by the next mutation (`RD-463`), and
        # `heartbeat_is_fresh` is the one predicate for "a worker is alive".
        if not worker_is_live(store, run_id, current):
            return "stopped", current
        return "stop requested", current
    if current["name"] == "approval" and current["status"] != "failed":
        return "awaiting approval", current
    if current["status"] == "failed" and waiting_until(run) is not None:
        return WAITING_STATE, current
    return current["status"], current


def duration_words(seconds):
    """A duration in hours, minutes and seconds, never a bare number (`R-OG-54.3`).

    ``16959`` reads ``4 h 42 min``; under an hour the seconds stay (``3 min 20 s``),
    under a minute it is ``45 s``; ``None`` is ``not finished`` and is never a ``0``.
    """

    if seconds is None:
        return "not finished"
    seconds = max(0, int(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours} h {minutes} min"
    if minutes:
        return f"{minutes} min {secs} s"
    return f"{secs} s"


#: `R-OG-50.4`: the run's state word while it waits for a usage limit to reset.
WAITING_STATE = "waiting for usage limit"
#: A recorded resume time this long past is stale (the console that waited is gone).
WAITING_GRACE_SECONDS = 300


def waiting_until(run, at=None):
    """The aware datetime a run waits until, or ``None`` when it is not waiting.

    A run row read from a store that predates `resume_at` is not waiting. A resume
    time more than :data:`WAITING_GRACE_SECONDS` in the past is a console that died
    while it waited, so the run reads `failed` again instead of waiting for ever.
    """

    stamp = run["resume_at"] if "resume_at" in run.keys() else None
    if not stamp:
        return None
    try:
        moment = datetime.datetime.fromisoformat(stamp)
    except ValueError:
        return None
    at = at or datetime.datetime.now(datetime.timezone.utc)
    if (at - moment).total_seconds() > WAITING_GRACE_SECONDS:
        return None
    return moment


def worker_is_live(store, run_id, step):
    """Whether the attempt the current step names still has a live worker.

    One predicate, the console's own: the attempt's recorded heartbeat is within
    `HEARTBEAT_GRACE_SECONDS` (`R-OG-16.4`, `R-OG-16.5`). An attempt with no
    heartbeat - every row a v2.4.0 store carries, and a worker that never beat -
    is not live, which is what lets a stranded "stop requested" close.
    """

    attempt_id = step["current_attempt"] if "current_attempt" in step.keys() else None
    if not attempt_id:
        return False
    try:
        history = store.history(run_id, step["name"])
    except WorkflowError:
        return False
    row = next((item for item in history if item["id"] == attempt_id), None)
    if row is None or row["status"] != "running":
        return False
    stamp = row["heartbeat"] if "heartbeat" in row.keys() else None
    return heartbeat_is_fresh(stamp)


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
    state, current = run_state(store, run_id)
    lines = [f"{run_id}  {run['kind']}  {state}{phase_token(run, marker=True)}"]
    if state == DELIVERED_BY_HAND_STATE:
        lines.append("  " + delivered_by_hand_text(delivered_by_hand(store, run)))
    if state == WAITING_STATE:
        lines.append(f"  resumes at {waiting_until(run).astimezone().isoformat(timespec='seconds')} "
                     "(the usage limit resets; no retry is spent)")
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
