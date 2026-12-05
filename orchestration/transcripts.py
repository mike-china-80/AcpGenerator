"""ACP transcript capture, exploration, and rotation for orchestration runs.

See spec/acpgen.spec (Part A) sections 5 and 15. Capture is best-effort: a
write failure never fails the turn. Stored lines are redacted by pattern.
Rotation (L4e) archives oversized transcripts to gzip files with 0600 and
truncates the live file; read_transcript falls back to the archives.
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


def read_transcript(path: Path):
    """Read the live transcript, falling back to rotated .gz archives."""
    archives = _archives(path)
    if not path.is_file() and not archives:
        raise WorkflowError(f"No transcript at {path}.")
    lines = []
    if path.is_file():
        lines.extend(path.read_text(encoding="utf-8", errors="replace").splitlines())
    if not any(line.strip() for line in lines):
        for archive in archives:
            with gzip.open(archive, "rt", encoding="utf-8", errors="replace") as handle:
                lines.extend(handle.read().splitlines())
    records = []
    for line in lines:
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except ValueError:
            continue  # tolerate torn lines (e.g. racing a rotation)
    return records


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
    """Collapse whitespace and truncate long text with an ASCII ellipsis."""
    text = " ".join(str(text).split())
    return text if len(text) <= MAX_TEXT else text[: MAX_TEXT - 3] + "..."


def _render_item(item) -> str:
    if not isinstance(item, dict):
        return clip(item)
    kind = item.get("type", "item")
    if kind == "agentMessage":
        text = item.get("text", "")
        try:
            outcome = json.loads(text)
            if isinstance(outcome, dict) and "ok" in outcome and "summary" in outcome:
                return f"STATUS ok={str(outcome['ok']).lower()}  {clip(outcome['summary'])}"
        except ValueError:
            pass
        return f"AGENT {clip(text)}"
    if kind in ("toolCall", "tool_call", "functionCall"):
        return f"TOOL {clip(item.get('name', ''))} {clip(json.dumps(item.get('arguments', item.get('input', ''))))}"
    if kind == "userMessage":
        return f"PROMPT {clip(item.get('text', ''))}"
    if kind == "error":
        return f"ERROR {clip(item.get('message', item))}"
    return f"{str(kind).upper()} {clip(json.dumps(item))}"


def _chunk_text(update) -> str:
    """Text of an agent chunk: v1.12 accepts `text` and the ACP `content`
    shapes (`{"type": "text", "text": ...}` dict or list of such)."""
    if update.get("text"):
        return str(update["text"])
    content = update.get("content")
    if isinstance(content, dict):
        return str(content.get("text", ""))
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict) and item.get("text"):
                return str(item["text"])
    return ""


def _render_update(update) -> str:
    """Human-readable one-liner for one `session/update` payload (v1.12)."""
    if not isinstance(update, dict):
        return clip(update)
    kind = update.get("sessionUpdate", "update")
    if kind in ("tool_call", "tool_call_update"):
        tool = update.get("toolCall") if isinstance(update.get("toolCall"), dict) else {}
        status = tool.get("status") or update.get("status") or ""
        title = tool.get("title") or ""
        tool_id = tool.get("toolCallId") or update.get("toolCallId") or ""
        content = update.get("content")
        text = ""
        if kind == "tool_call_update" and isinstance(content, list) and content:
            first = content[0]
            ctool = first.get("toolCall") if isinstance(first, dict) else None
            if isinstance(ctool, dict):
                title = title or ctool.get("title") or ""
                status = status or ctool.get("status") or ""
            texts = [str(c.get("text", "")) for c in content if isinstance(c, dict) and c.get("text")]
            text = texts[0] if texts else ""
        line = f"TOOL [{status}]"
        if tool.get("kind"):
            line += f" {tool['kind']}"
        if title:
            line += f" {clip(title)}"
        if text:
            line += f" -- {clip(text)}"
        if not title and not text and tool_id:
            line += f" id={tool_id}"
        return line
    if kind == "agent_thought_chunk":
        return f"THOUGHT {clip(_chunk_text(update))}"
    if kind == "agent_message_chunk":
        return f"AGENT {clip(_chunk_text(update))}"
    if kind == "usage_update":
        meta = update.get("_meta") if isinstance(update.get("_meta"), dict) else {}
        return (
            f"USAGE used={update.get('used', '?')}/{update.get('size', '?')}"
            f" prompt={meta.get('promptTokens', '?')} completion={meta.get('completionTokens', '?')}"
            f" cached={meta.get('cachedTokens', '?')} total={meta.get('totalTokens', '?')}"
        )
    return f"UPDATE {kind} {clip(json.dumps(update, ensure_ascii=True))}"


def _permission_title(params, tool) -> str:
    """Best-effort title for a permission request (v1.12): toolCall.title, then
    params title/label, then the first location path, then toolCall.kind, then
    the toolCallId — real vibe-acp shapes vary and must not render empty."""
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


def _render_permission(record, params) -> str:
    """Human-readable one-liner for a `session/request_permission` (v1.12)."""
    tool = params.get("toolCall") if isinstance(params.get("toolCall"), dict) else {}
    options = params.get("options")
    names = ""
    if isinstance(options, list):
        names = ", ".join(
            str(o.get("name", o.get("optionId", "?"))) for o in options if isinstance(o, dict)
        )
    line = f"PERMISSION id={record.get('id')}"
    title = _permission_title(params, tool)
    if title:
        line += f" {clip(title)}"
    if names:
        line += f" options: {names}"
    return line


def render(records, last=None):
    """Render transcript records as a plain-text timeline (v1.12 human-readable)."""
    if last is not None:
        records = records[-last:]
    lines = []
    for record in records:
        stamp = record.get("ts", "")[11:19]
        arrow = "->" if record.get("dir") == "out" else "<-"
        if record.get("dir") == "stderr":
            # §16.10 backend stderr record: same display format as the GUI pane.
            level = record.get("level", "info")
            prefix = {"error": "ERROR ", "warn": "WARN "}.get(level, "")
            lines.append(f"{stamp} <- {prefix}{record.get('payload', '')}")
            continue
        method = record.get("method")
        if method:
            line = f"{stamp} {arrow} {method}"
            params = record.get("params") if isinstance(record.get("params"), dict) else {}
            item = params.get("item")
            if method == "item/completed" and item is not None:
                line += f"  {_render_item(item)}"
            elif method == "session/update" and isinstance(params.get("update"), dict):
                line += f"  {_render_update(params['update'])}"
            elif method == "session/request_permission":
                line += f"  {_render_permission(record, params)}"
            lines.append(line)
        elif "error" in record:
            lines.append(f"{stamp} {arrow} error id={record.get('id')} {clip(json.dumps(record['error']))}")
        else:
            line = f"{stamp} {arrow} result id={record.get('id')}"
            result = record.get("result")
            if isinstance(result, dict):
                outcome = result.get("outcome")
                if isinstance(outcome, dict) and outcome.get("optionId"):
                    line += f"  {clip(str(outcome['optionId']))}"
            lines.append(line)
    return lines


def render_text_line(line: str) -> str:
    """Render one stored JSONL line; a non-JSON line passes through clipped (v1.12)."""
    try:
        record = json.loads(line)
    except ValueError:
        return clip(line)
    if not isinstance(record, dict):
        return clip(line)
    return render([record])[0]


def render_text_lines(text: str, last=None):
    """Render a JSONL text blob (e.g. a live-tail delta) as readable lines (v1.12)."""
    lines = [line for line in text.splitlines() if line.strip()]
    if last is not None:
        lines = lines[-last:]
    return [render_text_line(line) for line in lines]
