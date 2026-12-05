"""ACP transcript capture, exploration, and rotation for orchestration runs.

Authority: spec/acpgen_and_monitor.spec (Part A) sections 5 and 15. Capture is
best-effort: a write failure never fails the turn. Stored lines are redacted by
pattern. Rotation (L4e) archives oversized transcripts to gzip files with 0600
and truncates the live file; read_transcript falls back to the archives.

The renderer below is the single text renderer of every transcript surface
(Part A section 5.2 `R-A-01`/`R-A-02`, section 16.8): one label per record from
the closed label set, one physical line per record, one width step (`fit`), and
one redaction gate (`redact`) before a line is printed. The CLI pretty mode,
`--follow`, the MCP `orchestration_transcript` tool and the GUI live tail call
these functions; no surface owns a shape of its own.
"""

from datetime import datetime, timezone
import gzip
import json
import os
from pathlib import Path
import re
import shutil
from threading import Lock

from .state import WorkflowError

SECRET_KEYS = ("password", "passwd", "secret", "token", "api_key", "apikey", "authorization", "auth")
SAFE_COMPONENT = re.compile(r"^[A-Za-z0-9._-]+$")
MAX_TEXT = 200

# R-A-01 (Part A §5.2): the closed label set, one shape per label. `MISSING` is
# what an absent field prints - the norm says "-", never "?" and never nothing.
LABELS = ("PROMPT", "AGENT", "THOUGHT", "TOOL", "PERMISSION", "USAGE", "STATUS",
          "UPDATE", "ERROR", "WARN", "RAW")
MISSING = "-"
NO_TIMESTAMP = "--:--:--"
NON_TEXT_PLACEHOLDER = "[non-text content]"
TRANSCRIPT_WIDTH = 80

# One record is one physical line: an escape sequence is removed whole (so no
# `[31m` remnant survives), every other control byte becomes whitespace, and the
# whitespace run collapses in `clip()`.
ESCAPE_SEQUENCE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[@-Z\\-_]")
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
ELLIPSIS = "..."
MIN_DETAIL_ROOM = 4

# §16.10 (v1.10): raw-text redaction for backend stderr lines — same secret-flag
# masking as agents.mask_command, applied to free text instead of an argv.
SECRET_FLAG_TEXT = re.compile(
    r"(--?[A-Za-z0-9_]*(?:password|passwd|secret|token|api[-_]?key|authorization)[A-Za-z0-9_-]*\s*)(\S+)",
    re.I,
)
# Known-noise stderr patterns (unrecognized/deprecated configuration settings)
# classify as warn, never error (§16.10).
STDERR_NOISE = re.compile(r"unrecognized|deprecated", re.I)


def redact_text(text):
    """Mask secret-looking flag values in a raw (non-JSON) text line."""
    return SECRET_FLAG_TEXT.sub(lambda match: match.group(1) + "***", str(text or ""))


def classify_stderr(line):
    """Classify one backend stderr line (spec §16.10): error / warn / info."""
    text = str(line or "").strip()
    upper = text.upper()
    if "ERROR" in upper or "FATAL" in upper:
        return "error"
    if "WARN" in upper or STDERR_NOISE.search(text):
        return "warn"
    return "info"


def _timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def redact(value):
    """Replace values of secret-looking keys with a placeholder, recursively."""
    if isinstance(value, dict):
        return {
            key: ("***REDACTED***" if str(key).lower() in SECRET_KEYS else redact(item))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def transcript_path(directory: Path, run_id, step, attempt_id) -> Path:
    """Build and validate a transcript path under <directory>/transcripts/."""
    for label, component in (("run id", run_id), ("step", step), ("attempt id", attempt_id)):
        if not SAFE_COMPONENT.match(str(component)):
            raise WorkflowError(f"Unsafe {label} for a transcript path: {component!r}.")
    root = (directory / "transcripts").resolve()
    path = (root / str(run_id) / str(step) / f"{attempt_id}.jsonl").resolve()
    if root not in path.parents:
        raise WorkflowError("The transcript path escapes the transcripts directory.")
    return path


class TranscriptWriter:
    """Append-only JSONL capture of raw JSON-RPC lines, one writer per attempt."""

    def __init__(self, path: Path):
        self.path = path
        self.lock = Lock()
        self.seq = 0
        path.parent.mkdir(parents=True, exist_ok=True)

    def capture(self, direction: str, raw: str):
        try:
            message = json.loads(raw)
        except ValueError:
            message = None
        try:
            with self.lock:
                self.seq += 1
                record = {"ts": _timestamp(), "seq": self.seq, "dir": direction}
                if isinstance(message, dict):
                    record.update(redact(message))
                else:
                    record["payload"] = redact(message)
                with self.path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record) + "\n")
                try:
                    os.chmod(self.path, 0o600)
                except OSError:
                    pass
        except OSError:
            pass  # Best effort: a transcript failure never fails the turn.

    def capture_stderr(self, level: str, line: str):
        """Append one classified backend stderr line (spec §16.10, dir "stderr")."""
        try:
            with self.lock:
                self.seq += 1
                record = {
                    "ts": _timestamp(), "seq": self.seq, "dir": "stderr",
                    "level": level, "payload": redact_text(line.rstrip("\n")),
                }
                with self.path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record) + "\n")
                try:
                    os.chmod(self.path, 0o600)
                except OSError:
                    pass
        except OSError:
            pass  # Best effort: a transcript failure never fails the turn.


def _archives(path: Path):
    """Rotated archives for a live transcript, in numeric-suffix order."""
    archives = []
    plain = path.with_name(path.name + ".gz")
    if plain.is_file():
        archives.append((0, plain))
    for entry in path.parent.glob(path.name + ".*.gz"):
        parts = entry.name.rsplit(".", 2)
        if len(parts) == 3 and parts[1].isdigit():
            archives.append((int(parts[1]), entry))
    return [entry for _, entry in sorted(archives)]


def read_transcript_details(path: Path) -> dict:
    """Read the live transcript (or its archives) and report what it yielded.

    Returns `{"entries", "records", "unparsed", "present"}`. `entries` is the
    file order as `{"record": ...}` and `{"raw": line}` items, so the renderer
    can label a non-JSON stored line `RAW` where it stands (`R-A-01` (d));
    `records` is the parsed subset, `unparsed` counts the non-blank non-JSON
    lines, and `present` says whether the live file or a rotated archive exists
    - the difference between an absent transcript and an empty one (Part A
    §5.2). A torn trailing line (no final newline) is held back rather than
    rendered and counted, so racing a live append never prints a half record.
    It never raises for a missing file and never names a filesystem path.
    """
    archives = _archives(path)
    live = path.is_file()
    texts = [path.read_text(encoding="utf-8", errors="replace")] if live else []
    if not any(line.strip() for text in texts for line in text.splitlines()):
        texts = []
        for archive in archives:
            with gzip.open(archive, "rt", encoding="utf-8", errors="replace") as handle:
                texts.append(handle.read())
    lines = [line for text in texts for line in text.splitlines()]
    torn = bool(texts) and bool(texts[-1]) and not texts[-1].endswith("\n")
    entries = []
    records = []
    unparsed = 0
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            entry = {"record": json.loads(line)}
        except ValueError:
            if torn and index == len(lines) - 1:
                continue  # a half-written append: held back, neither rendered nor counted
            entry = {"raw": line}
            unparsed += 1
        entries.append(entry)
        if "record" in entry:
            records.append(entry["record"])
    return {"entries": entries, "records": records, "unparsed": unparsed,
            "present": live or bool(archives)}


def read_transcript(path: Path):
    """Read the live transcript, falling back to rotated .gz archives."""
    details = read_transcript_details(path)
    if not details["present"]:
        raise WorkflowError("No transcript was captured for this attempt.")
    return details["records"]


def check_transcript_path(path: Path) -> Path:
    """Re-validate an already-built transcript path: containment + no symlinks."""
    absolute = Path(os.path.abspath(path))
    real = Path(os.path.realpath(absolute))
    if real != absolute:
        raise WorkflowError("The transcript path involves a symlink.")
    root = next((parent for parent in real.parents if parent.name == "transcripts"), None)
    if root is None or root not in real.parents:
        raise WorkflowError("The transcript path escapes the transcripts directory.")
    return real


def backing_file(path: Path) -> Path:
    """The file a tail follows: the live .jsonl when it has content, else the newest archive."""
    if path.is_file() and path.stat().st_size > 0:
        return path
    archives = _archives(path)
    return archives[-1] if archives else path


def read_lines_from(path: Path, offset: int):
    """Byte-offset delta read of a JSONL file (console or external).

    Returns (new_text, new_offset, truncated). `new_offset` advances only past
    the last newline-terminated byte, so a torn trailing write is re-read on
    the next call and rendered exactly once. Lines are re-redacted at read
    time; offsets always track source-file bytes. `truncated` fires when the
    file size is smaller than `offset` (rotation/truncation).
    """
    if offset < 0:
        raise WorkflowError("Negative tail offset.")
    try:
        size = path.stat().st_size
    except OSError:
        return "", 0, offset > 0
    if size < offset:
        return "", 0, True
    if size == offset:
        return "", offset, False
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as handle:
        handle.seek(offset)
        chunk = handle.read()
    last_newline = chunk.rfind(b"\n")
    if last_newline == -1:
        return "", offset, False  # torn line: consume nothing yet
    consumed = chunk[: last_newline + 1]
    text = consumed.decode("utf-8", errors="replace")
    lines = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            lines.append(json.dumps(redact(json.loads(line))))
        except ValueError:
            continue  # undecodable complete line: bytes consumed, line skipped
    return ("\n".join(lines) + ("\n" if lines else "")), offset + len(consumed), False


def read_transcript_from(path: Path, offset: int):
    """Incremental read of a console transcript's backing file (spec §16.8).

    Validates the path on every call, then delegates to read_lines_from.
    The .gz fallback is owned by read_transcript (reset loads) only; this
    delta follows the backing file resolved by backing_file().
    """
    resolved = check_transcript_path(Path(path))
    return read_lines_from(backing_file(resolved), offset)


def _chmod600(path: Path):
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _next_archive(path: Path) -> Path:
    plain = path.with_name(path.name + ".gz")
    if not plain.exists():
        return plain
    counter = 1
    while True:
        candidate = path.with_name(f"{path.name}.{counter}.gz")
        if not candidate.exists():
            return candidate
        counter += 1


def rotate_transcripts(directory: Path, running_attempts=(), max_bytes=10_485_760, dry_run=False):
    """Gzip transcripts larger than max_bytes, then truncate the live file (crash-safe order).

    Skips running attempts, symlinks, and anything outside the transcripts root.
    Never overwrites an existing archive. dry_run performs zero writes.
    """
    root = (directory / "transcripts").resolve()
    report = {"rotated": [], "kept": [], "skipped": [], "dry_run": dry_run}
    if not root.is_dir():
        return report
    for path in sorted(root.rglob("*.jsonl")):
        resolved = path.resolve()
        if root not in resolved.parents or resolved.is_symlink() or not resolved.is_file():
            report["skipped"].append(str(path))
            continue
        if path.stem in {str(attempt) for attempt in running_attempts}:
            report["skipped"].append(str(path))
            continue
        if path.stat().st_size <= max_bytes:
            report["kept"].append(str(path))
            continue
        report["rotated"].append(str(path))
        if dry_run:
            continue
        archive = _next_archive(resolved)
        tmp = archive.with_name(archive.name + ".tmp")
        with resolved.open("rb") as src, tmp.open("wb") as raw:
            with gzip.GzipFile(filename=archive.name, mode="wb", fileobj=raw, mtime=0) as dst:
                shutil.copyfileobj(src, dst)
            raw.flush()
            os.fsync(raw.fileno())
        os.replace(tmp, archive)  # atomic archive publish
        _chmod600(archive)
        resolved.write_text("", encoding="utf-8")  # only after the archive is durable
        _chmod600(resolved)
    return report


def clip(text) -> str:
    """Collapse whitespace, drop control bytes, truncate with an ASCII ellipsis.

    One record is one physical line (`R-A-01`): an ANSI/OSC escape sequence is
    removed whole, so no `[31m` remnant survives; every remaining control byte
    (ESC, BEL, ...) becomes whitespace; the whitespace run then collapses. The
    rule lives here so that every field the renderer prints - content text,
    titles, a section 16.10 stderr payload, an unparsable stored line - obeys
    one clip.
    """
    without_escapes = ESCAPE_SEQUENCE.sub("", str(text))
    collapsed = " ".join(CONTROL_CHARS.sub(" ", without_escapes).split())
    if len(collapsed) <= MAX_TEXT:
        return collapsed
    return collapsed[: MAX_TEXT - len(ELLIPSIS)] + ELLIPSIS


# Where a rendered line's clippable detail begins. Everything before the match
# is a preserved token (timestamp, direction, method, label word, kind, title,
# `id=`, `optionId`, `USAGE` field names); everything after it is free text.
_STATUS_DETAIL = re.compile(r"STATUS ok=(?:true|false)  ")
_TEXT_LABEL_DETAIL = re.compile(r"(?:AGENT|THOUGHT|PROMPT|ERROR|WARN|RAW) ")
_UPDATE_DETAIL = re.compile(r"UPDATE \S+ ")
_ERROR_RESPONSE_DETAIL = re.compile(r"error id=\S+ ")


def _detail_start(line: str) -> int:
    """Index where a rendered line's clippable detail begins (`len(line)` if none).

    The split is derived from the line itself so `fit` stays a two-argument
    step; the format table in docs/tasks/transcript-renderer.md is the contract
    both sides follow. The label starts after the two-space separator that
    follows the method (or at column 0 for a stderr, result or `RAW` line), so
    a detail that happens to contain a label word cannot move the split.
    """
    separator = line.find("  ")
    label_start = 0 if separator == -1 else separator + 2
    tool = line.find("TOOL [", label_start)
    if tool != -1:
        marker = line.find(" -- ", tool)
        return len(line) if marker == -1 else marker + len(" -- ")
    for pattern in (_ERROR_RESPONSE_DETAIL, _STATUS_DETAIL, _UPDATE_DETAIL, _TEXT_LABEL_DETAIL):
        match = pattern.search(line, label_start)
        if match is not None:
            return match.end()
    return len(line)


def fit(line: str, width=None) -> str:
    """Fit one rendered line into `width` columns (None = no width: the default).

    The preserved head is never clipped: when the head alone fills the budget,
    the line is returned unchanged, so a line over the budget exists only when
    it carries a declared preserved token. Only the detail tail is shortened,
    with the same ASCII ellipsis `clip()` uses.
    """
    if width is None or width <= MIN_DETAIL_ROOM or len(line) <= width:
        return line
    start = _detail_start(line)
    room = width - start
    if start >= len(line) or room <= MIN_DETAIL_ROOM:
        return line
    return line[: start + room - len(ELLIPSIS)].rstrip() + ELLIPSIS


def _value(value) -> str:
    """A field's printed form: its value, or `-` when the record does not carry it."""
    if value is None or value == "":
        return MISSING
    return clip(value)


def _stamp(record) -> str:
    """The `HH:MM:SS` column, or `--:--:--` for a record with no usable timestamp."""
    raw = record.get("ts")
    text = "" if raw is None else str(raw)
    return text[11:19] if len(text) >= 19 else NO_TIMESTAMP


def _content_text(container):
    """Text of an agent chunk or item: `text` or the ACP `content` shape.

    `content` is a dict `{"type": "text", "text": ...}` or a list of such; a
    content part that carries no text renders the stated placeholder rather
    than an empty label. Returns None when the record carries neither.
    """
    text = container.get("text")
    if text:
        return str(text)
    content = container.get("content")
    if content is None:
        return None
    parts = content if isinstance(content, list) else [content]
    for part in parts:
        if isinstance(part, dict) and part.get("text"):
            return str(part["text"])
    return NON_TEXT_PLACEHOLDER


def _content_fragments(container):
    """(first text, nested tool call) of a tool content list; either may be None."""
    content = container.get("content")
    text = None
    nested = None
    if isinstance(content, list):
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("text") and text is None:
                text = str(part["text"])
            if isinstance(part.get("toolCall"), dict) and nested is None:
                nested = part["toolCall"]
    elif isinstance(content, dict):
        if content.get("text"):
            text = str(content["text"])
        if isinstance(content.get("toolCall"), dict):
            nested = content["toolCall"]
    return text, nested


def update_line(kind, payload) -> str:
    """The `UPDATE` label: any record whose kind the label set does not name.

    Shared by the console path and the external-journal path so that an
    unrecognised record has one shape, never a second label family.
    """
    try:
        detail = json.dumps(payload, ensure_ascii=True)
    except (TypeError, ValueError):
        detail = str(payload)
    return f"UPDATE {_value(kind)} {clip(detail)}"


def _tool_line(status, kind, title, tool_id, text) -> str:
    """`TOOL [<status>] <kind> <title> -- <first content text>` (`R-A-01`).

    The item path and the update path emit this one shape for the same record,
    so the two paths never disagree. Every absent field prints `-`; a title
    that resolves nowhere falls back to `id=<toolCallId>` first.
    """
    resolved_title = title or (f"id={tool_id}" if tool_id else None)
    line = f"TOOL [{_value(status)}] {_value(kind)} {_value(resolved_title)}"
    if text:
        line += f" -- {clip(text)}"
    return line


def _tool_fields(container) -> tuple:
    """(status, kind, title, toolCallId, first content text) of a tool record.

    A tool call carries the same fields at two levels - a nested `toolCall`
    object and the container itself - on the update path and on the item path,
    so one reader serves both and the two paths cannot disagree.
    """
    tool = container.get("toolCall") if isinstance(container.get("toolCall"), dict) else {}
    text, nested = _content_fragments(container)
    nested = nested or {}
    return (
        tool.get("status") or nested.get("status") or container.get("status"),
        tool.get("kind") or nested.get("kind") or container.get("kind"),
        tool.get("title") or nested.get("title") or container.get("title") or container.get("name"),
        tool.get("toolCallId") or container.get("toolCallId") or container.get("id"),
        text,
    )


def _usage_line(update) -> str:
    """`USAGE used=<used>/<size> prompt=<p> completion=<c> cached=<x> total=<t>`."""
    meta = update.get("_meta") if isinstance(update.get("_meta"), dict) else {}
    return (
        f"USAGE used={_value(update.get('used'))}/{_value(update.get('size'))}"
        f" prompt={_value(meta.get('promptTokens'))}"
        f" completion={_value(meta.get('completionTokens'))}"
        f" cached={_value(meta.get('cachedTokens'))}"
        f" total={_value(meta.get('totalTokens'))}"
    )


def _status_outcome(text):
    """The `{ok, summary}` payload of a final agent message, or None."""
    if not text:
        return None
    try:
        outcome = json.loads(text)
    except ValueError:
        return None
    if isinstance(outcome, dict) and "ok" in outcome and "summary" in outcome:
        return outcome
    return None


def _status_line(outcome) -> str:
    """`STATUS ok=<true|false>  <summary>` for the final structured agent message."""
    return f"STATUS ok={str(outcome['ok']).lower()}  {_value(outcome.get('summary'))}"


def _stderr_line(record) -> str:
    """Section 16.10 display shape: `HH:MM:SS <- <classification><payload>`.

    The payload goes through the same `clip()` as every other field, so a
    stderr line is one physical line too.
    """
    prefix = {"error": "ERROR ", "warn": "WARN "}.get(record.get("level", "info"), "")
    return f"{_stamp(record)} <- {prefix}{clip(record.get('payload', ''))}"


def _render_item(item) -> str:
    """One labelled line for an `item/completed` item - the shapes of the update path.

    The item path reads the same fields as the update path: the body comes from
    `text` or the ACP `content` shape, a tool call reads its top-level and
    nested fields, and a kind the label set does not name takes `UPDATE`.
    """
    if not isinstance(item, dict):
        return update_line(MISSING, item)
    kind = item.get("type") or item.get("kind") or "item"
    if kind == "agentMessage":
        text = _content_text(item)
        outcome = _status_outcome(text)
        if outcome is not None:
            return _status_line(outcome)
        return f"AGENT {_value(text)}"
    if kind in ("agentThought", "agent_thought", "thought"):
        return f"THOUGHT {_value(_content_text(item))}"
    if kind == "userMessage":
        return f"PROMPT {_value(_content_text(item))}"
    if kind in ("toolCall", "tool_call", "functionCall", "function_call"):
        return _tool_line(*_tool_fields(item))
    if kind == "error":
        return f"ERROR {_value(item.get('message') or _content_text(item) or json.dumps(item))}"
    if kind in ("usage", "usageUpdate"):
        return _usage_line(item)
    return update_line(kind, item)


def _render_update(update) -> str:
    """One labelled line for one `session/update` payload (`R-A-01`)."""
    if not isinstance(update, dict):
        return update_line(MISSING, update)
    kind = update.get("sessionUpdate", "update")
    if kind in ("tool_call", "tool_call_update"):
        return _tool_line(*_tool_fields(update))
    if kind == "agent_thought_chunk":
        return f"THOUGHT {_value(_content_text(update))}"
    if kind == "agent_message_chunk":
        return f"AGENT {_value(_content_text(update))}"
    if kind == "usage_update":
        return _usage_line(update)
    return update_line(kind, update)


def _permission_title(params, tool) -> str:
    """Best-effort title for a permission request: toolCall.title, then params
    title/label, then the first location path, then toolCall.kind, then the
    toolCallId - real vibe-acp shapes vary and must not render empty."""
    for candidate in (tool.get("title"), params.get("title"), params.get("label")):
        if candidate:
            return str(candidate)
    locations = tool.get("locations")
    if isinstance(locations, list):
        for loc in locations:
            if isinstance(loc, dict) and loc.get("path"):
                return str(loc["path"])
    if tool.get("kind"):
        return str(tool["kind"])
    if tool.get("toolCallId"):
        return f"id={tool['toolCallId']}"
    return ""


def _option_name(option) -> str:
    """`name` of a permission option, then its `optionId`, then `-`."""
    return str(option.get("name") or option.get("optionId") or MISSING)


def _render_permission(record, params) -> str:
    """`PERMISSION id=<id> <title> options: <names>` (`R-A-01`)."""
    tool = params.get("toolCall") if isinstance(params.get("toolCall"), dict) else {}
    options = params.get("options")
    names = ""
    if isinstance(options, list):
        names = ", ".join(_option_name(option) for option in options if isinstance(option, dict))
    line = f"PERMISSION id={_value(record.get('id'))} {_value(_permission_title(params, tool))}"
    return f"{line} options: {_value(names)}"


def _result_line(record) -> str:
    """`result id=<id>` plus the `optionId` of a permission outcome when present."""
    line = f"{_stamp(record)} {'->' if record.get('dir') == 'out' else '<-'} result id={_value(record.get('id'))}"
    result = record.get("result")
    if isinstance(result, dict):
        outcome = result.get("outcome")
        if isinstance(outcome, dict) and outcome.get("optionId"):
            line += f"  {clip(str(outcome['optionId']))}"
    return line


def _render_record(record) -> str:
    """One labelled line for one stored record, redacted immediately before print.

    `redact()` here is the last gate of the one redaction invariant (`R-A-03`):
    no surface can print a line whose fields redaction would change, because no
    surface renders a record without passing this function.
    """
    safe = redact(record)
    if not isinstance(safe, dict):
        return update_line(MISSING, safe)
    if safe.get("dir") == "stderr":
        return _stderr_line(safe)
    method = safe.get("method")
    if method:
        stamp = _stamp(safe)
        arrow = "->" if safe.get("dir") == "out" else "<-"
        line = f"{stamp} {arrow} {clip(method)}"
        params = safe.get("params") if isinstance(safe.get("params"), dict) else {}
        if method == "item/completed" and params.get("item") is not None:
            line += f"  {_render_item(params['item'])}"
        elif method == "session/update" and isinstance(params.get("update"), dict):
            line += f"  {_render_update(params['update'])}"
        elif method == "session/request_permission":
            line += f"  {_render_permission(safe, params)}"
        return line
    if "error" in safe:
        return (f"{_stamp(safe)} {'->' if safe.get('dir') == 'out' else '<-'}"
                f" error id={_value(safe.get('id'))} {clip(json.dumps(safe['error']))}")
    if "result" in safe:
        return _result_line(safe)
    return update_line(MISSING, safe)


def raw_line(text) -> str:
    """`RAW <clipped text>`: a stored line this renderer cannot parse as JSON.

    `RAW` is a label, not an absence (`R-A-01` (d)): its payload is the line
    through the same `clip()` every other field uses, so even an empty stored
    line prints `-` rather than a label-only line.
    """
    return f"RAW {clip(text) or MISSING}"


def render(records, last=None, width=None):
    """Render transcript records as one labelled line per record (`R-A-01`).

    `width` is the `fit` budget: None (the canonical default) means no width,
    `TRANSCRIPT_WIDTH` is what the CLI, `--follow` and the MCP tool pass.
    """
    if last is not None:
        records = records[-last:]
    return [fit(_render_record(record), width) for record in records]


def render_stream(entries, last=None, width=None):
    """Render a stored transcript in file order, `RAW` included (`R-A-01` (d)).

    `entries` is what `read_transcript_details` returns: `{"record": ...}` and
    `{"raw": line}` items, so a stored line this renderer cannot parse keeps
    its place in the timeline instead of vanishing from it.
    """
    lines = [fit(_render_record(entry["record"]), width) if "record" in entry
             else fit(raw_line(entry["raw"]), width) for entry in entries]
    if last is not None:
        lines = lines[-last:]
    return lines


def render_text_line(line: str, width=None) -> str:
    """Render one stored JSONL line, and label `RAW` a line that is not JSON."""
    try:
        record = json.loads(line)
    except ValueError:
        return fit(raw_line(line), width)
    return render([record], width=width)[0]


def render_text_lines(text: str, last=None, width=None):
    """Render a JSONL text blob (e.g. a live-tail delta) as readable lines."""
    lines = [line for line in text.splitlines() if line.strip()]
    if last is not None:
        lines = lines[-last:]
    return [render_text_line(line, width) for line in lines]
