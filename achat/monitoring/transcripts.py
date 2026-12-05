"""Transcript capture, reading and gzip rotation.

The stem of a transcript is the **per-step ordinal**, never ``attempts.id``:
``transcripts/<run>/<step>/<ordinal>.jsonl``. The ordinal is computed by the
writer inside the transaction that inserts the row, so the file and the row can
never disagree, and it stays stable only because attempts are append-only.

Capture is best effort (``spec:16``): a failed write logs one warning and never
fails the execution. Redaction is applied at write *and* at read, so a
hand-written unredacted file is still safe on every surface.

Rotation writes ``<ordinal>.jsonl.N.gz`` with ``N = max(existing) + 1``, never
refills a gap, publishes the archive completely before truncating the live file,
and reports every skip with one of four phrases.
"""

import gzip
from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import shutil

from .. import LOGGER_NAME
from ..presentation import printable, wrap
from . import redact, state

MAX_TEXT = 200
DEFAULT_MAX_BYTES = 10_485_760
LIVE_SUFFIX = ".jsonl"

SKIP_LOCKED = "skipped: run lock held"
SKIP_NOT_REGULAR = "skipped: not a regular file"
SKIP_OUTSIDE = "skipped: outside the transcripts root"
SKIP_BELOW = "skipped: below threshold"
SKIP_REASONS = (SKIP_LOCKED, SKIP_NOT_REGULAR, SKIP_OUTSIDE, SKIP_BELOW)

logger = logging.getLogger(LOGGER_NAME)


def _timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _chmod(path, mode):
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def transcript_path(root, run_id, step, ordinal, create=False):
    """Build a validated transcript path under the state root's ``transcripts/``."""

    state.validate_component(run_id, "run id")
    state.validate_component(step, "step name")
    state.validate_component(ordinal, "attempt ordinal")
    base = state.transcripts_root(root)
    if create:
        directory = base / str(run_id) / str(step)
        previous = os.umask(0o077)
        try:
            directory.mkdir(parents=True, exist_ok=True)
        finally:
            os.umask(previous)
        _chmod(base / str(run_id), 0o700)
        _chmod(directory, 0o700)
    path = base / str(run_id) / str(step) / f"{ordinal}{LIVE_SUFFIX}"
    resolved_root = base.resolve() if base.exists() else base
    try:
        resolved = path.resolve()
    except OSError:
        return path
    if resolved_root.exists() and resolved_root not in resolved.parents:
        raise state.errors.PathError("the transcript path escapes the transcripts root")
    return path


def capture(root, run_id, step, ordinal, record):
    """Append one redacted JSONL record; a failure logs and never raises."""

    try:
        path = transcript_path(root, run_id, step, ordinal, create=True)
        payload = dict(record)
        payload.setdefault("ts", _timestamp())
        line = json.dumps(redact.redact(payload))
        previous = os.umask(0o077)
        try:
            with path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(line + "\n")
        finally:
            os.umask(previous)
        _chmod(path, 0o600)
        return True
    except (OSError, ValueError, TypeError):
        logger.warning("transcript capture failed; the run continues")
        return False


def archives(path):
    """Rotated archives of a live transcript, in numeric-suffix order (gaps kept)."""

    found = []
    directory = Path(path).parent
    if not directory.is_dir():
        return found
    prefix = Path(path).name + "."
    for entry in directory.glob(prefix + "*.gz"):
        suffix = entry.name[len(prefix) : -len(".gz")]
        if suffix.isdigit():
            found.append((int(suffix), entry))
    return [entry for _, entry in sorted(found)]


def next_archive(path):
    """``max(existing) + 1``: a deleted gap is never refilled."""

    existing = [int(entry.name[len(Path(path).name) + 1 : -len(".gz")]) for entry in archives(path)]
    index = (max(existing) + 1) if existing else 1
    return Path(path).with_name(f"{Path(path).name}.{index}.gz")


def _read_lines(path):
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    records = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except ValueError:
            records.append({"payload": line})
    return records


def read_transcript(path):
    """Every record of an attempt: archives first (oldest), then the live file.

    Redaction is re-applied here, so a file written by anything else is still
    safe to print or forward.
    """

    path = Path(path)
    if path.is_symlink():
        return []
    records = []
    for archive in archives(path):
        if archive.is_symlink():
            continue
        try:
            with gzip.open(archive, "rt", encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        records.append(json.loads(line))
                    except ValueError:
                        records.append({"payload": line})
        except OSError:
            continue
    records.extend(_read_lines(path))
    return [redact.redact(record) for record in records]


def clip(text, limit=MAX_TEXT):
    """Collapse whitespace and truncate with an ASCII ellipsis."""

    collapsed = " ".join(str(text).split())
    return collapsed if len(collapsed) <= limit else collapsed[: limit - 3] + "..."


def render(records, last=None):
    """Render records as operator-readable lines, redacted and printable."""

    selected = records if last is None else records[-last:]
    lines = []
    for record in selected:
        if not isinstance(record, dict):
            lines.append(printable(clip(record)))
            continue
        direction = record.get("dir") or record.get("direction") or "-"
        for key in ("prompt", "text", "payload", "message", "result", "content"):
            if key in record and record[key] not in (None, ""):
                value = record[key]
                if not isinstance(value, str):
                    value = json.dumps(redact.redact(value))
                lines.append(printable(f"{direction}  {clip(value)}"))
                break
        else:
            payload = {key: value for key, value in record.items() if key not in ("ts", "seq", "dir")}
            lines.append(printable(f"{direction}  {clip(json.dumps(payload))}"))
    return lines


def state_relative(root, path):
    """A POSIX path relative to the state root, or ``None`` when it escapes it."""

    root = Path(root)
    path = Path(path)
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except (ValueError, OSError):
        return None


def rotate(root, protected=(), locked_runs=(), max_bytes=DEFAULT_MAX_BYTES, dry_run=False):
    """Gzip every live transcript above ``max_bytes``, then truncate it.

    ``protected`` holds the ``(run, step, ordinal)`` triples whose attempt is
    ``running`` or ``stopping``; when such an attempt's run lock is *free* the
    row is stale, so the file is reported with the below-threshold phrase rather
    than truncated. ``locked_runs`` names the runs a live worker holds, and each
    of them is reported once.
    """

    base = state.transcripts_root(root)
    report = {"rotated": [], "kept": [], "skipped": [], "dry_run": bool(dry_run)}
    if not base.is_dir():
        return report
    protected = {(str(run), str(step), str(ordinal)) for run, step, ordinal in protected}
    locked = {str(run) for run in locked_runs}
    skipped_runs = set()
    for path in sorted(base.rglob("*" + LIVE_SUFFIX)):
        relative = state_relative(root, path)
        try:
            run_id, step, name = path.relative_to(base).parts
        except ValueError:
            report["skipped"].append((relative, SKIP_OUTSIDE))
            continue
        ordinal = name[: -len(LIVE_SUFFIX)]
        if run_id in locked:
            if run_id not in skipped_runs:
                skipped_runs.add(run_id)
                report["skipped"].append((relative, SKIP_LOCKED))
            continue
        if (
            path.is_symlink()
            or not path.is_file()
            or not state.SAFE_COMPONENT.fullmatch(step)
            or not ordinal.isdigit()
        ):
            report["skipped"].append((relative, SKIP_NOT_REGULAR))
            continue
        try:
            size = path.stat().st_size
        except OSError:
            report["skipped"].append((relative, SKIP_NOT_REGULAR))
            continue
        if (run_id, step, ordinal) in protected:
            report["skipped"].append((relative, SKIP_BELOW))
            continue
        if size <= max_bytes:
            report["kept"].append(relative)
            continue
        if dry_run:
            report["rotated"].append(relative)
            continue
        archive = next_archive(path)
        temporary = archive.with_name(archive.name + ".tmp")
        try:
            previous = os.umask(0o077)
            try:
                with path.open("rb") as source, temporary.open("wb") as raw:
                    with gzip.GzipFile(filename=archive.name, mode="wb", fileobj=raw, mtime=0) as sink:
                        shutil.copyfileobj(source, sink)
                    raw.flush()
                    os.fsync(raw.fileno())
            finally:
                os.umask(previous)
            os.replace(temporary, archive)
            _chmod(archive, 0o600)
            path.write_text("", encoding="utf-8")
            _chmod(path, 0o600)
        except BaseException:
            try:
                temporary.unlink()
            except OSError:
                pass
            raise
        report["rotated"].append(relative)
    return report


def report_lines(report):
    """One line per candidate transcript, plus the dry-run note.

    Every candidate is reported with one of the four phrases of the ruling: a
    file at or below the threshold is ``skipped: below threshold``, which is also
    what a protected attempt with a free lock reports.
    """

    lines = []
    for relative in report["rotated"]:
        lines.append(f"rotated: {relative}")
    for relative in report["kept"]:
        lines.append(f"{relative}: {SKIP_BELOW}")
    for relative, reason in report["skipped"]:
        lines.append(f"{relative}: {reason}")
    if report["dry_run"]:
        lines.append("--dry-run wrote nothing.")
    return lines


def wrap_result(text):
    """The ``show`` result block: 80 columns, two-space hanging indent, no clip."""

    return wrap(text, indent="  ")
