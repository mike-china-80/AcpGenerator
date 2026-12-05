"""Read-only readers for external agent transcripts (spec section 8, L3).

Codex rollouts are resolved through `~/.codex/session_index.jsonl` entries and
matched by the exact `rollout-*-<id>.jsonl` filename suffix; Vibe sessions are
the uuid-shaped directories under `~/.vibe/logs/session/unified/<id>/` whose
`journal/*.jsonl` files form the record stream. Raw `--thread` input is
validated against a safe pattern before any filesystem access and is never
joined into a path; resolved paths get a containment check. Readers never write
to the external locations, skip undecodable lines (schema drift), and redact
output with the same pattern filter as console transcripts.
"""

from collections import deque
import json
import os
from pathlib import Path

from .agents import default_home
from .state import WorkflowError
from .transcripts import SAFE_COMPONENT, clip, read_lines_from, redact, render_text_line

READER_NAMES = ("codex", "vibe")


def _check_thread(thread):
    if not thread or not SAFE_COMPONENT.match(str(thread)):
        raise WorkflowError(f"Unsafe thread id: {thread!r}.")


def _tail_lines(path: Path, last):
    """Read a JSONL file, keeping at most the last `last` non-blank lines."""
    if last is None:
        return [line for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
    buffer = deque(maxlen=last)
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.strip():
                buffer.append(line)
    return list(buffer)


def _records_from_lines(lines):
    records = []
    for line in lines:
        try:
            data = json.loads(line)
        except ValueError:
            continue  # schema drift: skip undecodable lines
        clean = redact(data)
        records.append({"raw": json.dumps(clean), "data": clean})
    return records


def list_codex_sessions(home: Path):
    index = home / ".codex" / "session_index.jsonl"
    sessions = []
    if index.is_file():
        for line in index.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict) and row.get("id") and SAFE_COMPONENT.match(str(row["id"])):
                sessions.append({
                    "id": str(row["id"]),
                    "thread_name": str(row.get("thread_name", "")),
                    "updated_at": str(row.get("updated_at", "")),
                })
    sessions.sort(key=lambda session: session["id"])
    return sessions


def _resolve_codex_rollout(home: Path, thread) -> Path:
    """Resolve a rollout path through the index, exact suffix, tie-break, containment."""
    _check_thread(thread)
    known = {session["id"] for session in list_codex_sessions(home)}
    if thread not in known:
        raise WorkflowError(f"Unknown codex thread {thread}.")
    root = (home / ".codex" / "sessions").resolve()
    if not root.is_dir():
        raise WorkflowError("No codex sessions directory.")
    matches = [path for path in root.rglob("rollout-*.jsonl") if path.name.endswith(thread + ".jsonl")]
    if not matches:
        raise WorkflowError(f"No rollout file for codex thread {thread}.")
    path = max(matches)  # deterministic tie-break: greatest filename
    real = Path(os.path.realpath(path))
    if real != Path(os.path.abspath(path)) or root not in real.parents:
        raise WorkflowError("The rollout path escapes the sessions directory.")
    return real


def read_codex(home: Path, thread, last=None):
    path = _resolve_codex_rollout(home, thread)
    return _records_from_lines(_tail_lines(path, last))


def read_from_codex(home: Path, thread, offset: int):
    """Byte-offset delta read of the rollout (spec §16.8); path cached per tail key by the caller."""
    return read_lines_from(_resolve_codex_rollout(home, thread), offset)


def list_vibe_sessions(home: Path):
    unified = home / ".vibe" / "logs" / "session" / "unified"
    sessions = []
    if unified.is_dir():
        for entry in sorted(unified.iterdir()):
            if not entry.is_dir() or not SAFE_COMPONENT.match(entry.name):
                continue
            meta = {}
            meta_path = entry / "meta.json"
            if meta_path.is_file():
                try:
                    loaded = json.loads(meta_path.read_text(encoding="utf-8", errors="replace"))
                    if isinstance(loaded, dict):
                        meta = loaded
                except ValueError:
                    meta = {}
            sessions.append({
                "id": entry.name,
                "name": str(meta.get("name", "")),
                "cwd": str(meta.get("cwd", "")),
            })
    sessions.sort(key=lambda session: session["id"])
    return sessions


def read_vibe(home: Path, thread, last=None):
    _check_thread(thread)
    known = {session["id"] for session in list_vibe_sessions(home)}
    if thread not in known:
        raise WorkflowError(f"Unknown vibe session {thread}.")
    root = (home / ".vibe" / "logs" / "session" / "unified").resolve()
    session_dir = (root / thread).resolve()
    if root not in session_dir.parents:
        raise WorkflowError("The session path escapes the unified directory.")
    journal = session_dir / "journal"
    files = sorted(journal.glob("*.jsonl")) if journal.is_dir() else []
    if not files:
        raise WorkflowError(f"No journal for vibe session {thread}.")
    buffer = deque(maxlen=last) if last is not None else None
    lines = []
    for file in files:
        file_lines = [line for line in file.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
        if buffer is not None:
            buffer.extend(file_lines)
        else:
            lines.extend(file_lines)
    return _records_from_lines(list(buffer) if buffer is not None else lines)


def _vibe_journal_files(home: Path, thread) -> list:
    _check_thread(thread)
    known = {session["id"] for session in list_vibe_sessions(home)}
    if thread not in known:
        raise WorkflowError(f"Unknown vibe session {thread}.")
    root = (home / ".vibe" / "logs" / "session" / "unified").resolve()
    session_dir = Path(os.path.realpath(root / thread))
    if session_dir != (root / thread).resolve() or root not in session_dir.parents:
        raise WorkflowError("The session path escapes the unified directory.")
    journal = session_dir / "journal"
    files = []
    if journal.is_dir():
        for entry in sorted(journal.glob("*.jsonl")):
            real = Path(os.path.realpath(entry))
            if real != Path(os.path.abspath(entry)) or journal.resolve() not in real.parents:
                raise WorkflowError("A journal file escapes the journal directory.")
            files.append(real)
    if not files:
        raise WorkflowError(f"No journal for vibe session {thread}.")
    return files


def read_from_vibe(home: Path, thread, offset: int):
    """Cumulative byte-cursor delta over the sorted journal/*.jsonl stream (spec §16.8).

    A file-list change that shrinks the stream surfaces as truncated=True.
    """
    files = _vibe_journal_files(home, thread)
    remaining = offset
    texts = []
    cursor = offset
    for file in files:
        try:
            size = file.stat().st_size
        except OSError:
            return "", 0, True
        if remaining >= size and remaining > 0:
            remaining -= size
            continue
        text, new_offset, truncated = read_lines_from(file, remaining)
        texts.append(text)
        cursor += new_offset - remaining
        remaining = 0
        if truncated or new_offset < size:
            # Stream-level truncation, or a torn line held back mid-file:
            # stop here so the next delta resumes inside this file.
            return "".join(texts), cursor, truncated
    if remaining > 0:
        return "", 0, True  # offset beyond the stream: file list shrank
    return "".join(texts), cursor, False


def _codex_stream_size(home: Path, thread) -> int:
    return _resolve_codex_rollout(home, thread).stat().st_size


def _vibe_stream_size(home: Path, thread) -> int:
    return sum(file.stat().st_size for file in _vibe_journal_files(home, thread))


READERS = {
    "codex": {"list": list_codex_sessions, "read": read_codex, "read_from": read_from_codex,
              "size": _codex_stream_size},
    "vibe": {"list": list_vibe_sessions, "read": read_vibe, "read_from": read_from_vibe,
             "size": _vibe_stream_size},
}


def render_external(source, records):
    """Plain-ASCII timeline for external records; tolerant of unknown shapes."""
    lines = []
    for record in records:
        data = record["data"]
        if not isinstance(data, dict):
            lines.append(clip(data))
            continue
        stamp = str(data.get("timestamp", ""))[11:19] if source == "codex" else str(data.get("sequence", ""))
        label = str(data.get("type", "record")).upper()
        payload = data.get("payload", data)
        lines.append(f"{stamp} {label} {clip(json.dumps(payload, ensure_ascii=True))}")
    return lines


def render_external_text(source, text, last=None):
    """Human-readable lines for a raw external JSONL delta (v1.12).

    Lines carrying the console capture envelope (dir/seq/method) render
    through the shared `transcripts.render_text_line`; every other line goes
    through `render_external` as a single record.
    """
    lines = [line for line in text.splitlines() if line.strip()]
    if last is not None:
        lines = lines[-last:]
    out = []
    for line in lines:
        try:
            data = json.loads(line)
        except ValueError:
            data = None
        if isinstance(data, dict) and ("method" in data or "dir" in data):
            out.append(render_text_line(line))
        else:
            out.append(render_external(source, [{"raw": line, "data": data}])[0])
    return out


def _format_session(source, session):
    if source == "codex":
        return f"{session['id']}  {session.get('thread_name') or '-'}  {session.get('updated_at') or '-'}"
    return f"{session['id']}  {session.get('name') or '-'}  {session.get('cwd') or '-'}"


def external_text(source, thread, raw, last, home=None):
    """Render an external transcript, or list sessions when thread is None."""
    if source not in READERS:
        raise WorkflowError(f"Unknown external source {source!r}.")
    home = Path(home) if home is not None else default_home()
    if thread is None:
        sessions = READERS[source]["list"](home)
        if not sessions:
            return f"No {source} sessions found."
        return "\n".join(_format_session(source, session) for session in sessions)
    records = READERS[source]["read"](home, thread, last)
    if raw:
        return "\n".join(record["raw"] for record in records)
    lines = render_external(source, records)
    if not lines:
        return f"No records for {source} session {thread}."
    return f"{source}  {thread}\n" + "\n".join(lines)
