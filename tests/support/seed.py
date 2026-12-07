"""Synthetic run state for the ``achat`` tests: the real store, never raw SQL.

Seeding is a test fixture, never a product verb - the twelve verbs stay twelve
and ``achat --help`` never shows a seeding command. Every helper drives
``achat.monitoring.record`` and ``achat.monitoring.transcripts``, so the fixture
cannot drift away from the writer's own validation and redaction.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile

from achat.monitoring import record, state, transcripts

DEFAULT_STEPS = ("Fetch", "Parse", "Checkout")


def iso(seconds_ago=0, moment=None):
    """An ISO-8601 UTC timestamp ``seconds_ago`` before ``moment`` (default: now)."""

    base = datetime.now(timezone.utc) if moment is None else moment
    return (base - timedelta(seconds=int(seconds_ago))).isoformat(timespec="seconds")


def new_root(prefix="achat-"):
    """An isolated, private state root under the system temporary directory."""

    directory = Path(tempfile.mkdtemp(prefix=prefix))
    directory.chmod(0o700)
    return directory


def seed_run(root, steps=DEFAULT_STEPS, kind="purchase", intention="buy a kettle", created=None):
    """Create one run with its ordered steps and return its id."""

    with record.store_factory(root) as store:
        return store.create_run(kind, intention, list(steps), created=created)


def seed_attempt(root, run_id, step, status="running", started=None, result=None, transcript=None):
    """Start one attempt, optionally finish it, and capture its transcript.

    Returns ``(attempt_id, ordinal)``. ``transcript`` is a sequence of record
    payloads appended through the product writer, so redaction at write applies.
    """

    with record.store_factory(root) as store:
        attempt, ordinal = store.start_attempt(run_id, step, started=started)
        if status != "running" or result is not None:
            store.finish_attempt(run_id, step, status, result=result)
    for payload in transcript or ():
        transcripts.capture(root, run_id, step, ordinal, payload)
    return attempt, ordinal


def seed_text(root, run_id, step, ordinal, line):
    """Write one raw line, unredacted, to prove the read-side redaction."""

    path = transcripts.transcript_path(root, run_id, step, ordinal, create=True)
    path.write_text(line + "\n", encoding="utf-8")
    path.chmod(0o600)
    return path


def hold_lock(root, run_id):
    """Take a run lock like a live worker would, for the rotation skip row."""

    return record.try_run_lock(root, run_id)


def permissions(root):
    """The stored permission verdict of a fixture root."""

    return state.measure_permissions(root)
