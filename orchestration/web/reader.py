"""The read-only opener: ten names, no lock, no recovery, no write (`R-OG-4.7`).

:class:`ReadOnlyStore` is the read tier's only handle on the console state. It
exposes the nine names :mod:`orchestration.views` reads - ``directory``, ``run``,
``list_runs``, ``steps``, ``current``, ``history``, ``attempt``, ``questions``,
``list_agents`` - plus ``transcript_path``, and it answers the three names that
would take a write with a refusal instead of an ``AttributeError``:
``lock``, ``recover`` and ``write`` raise :class:`orchestration.state.WorkflowError`.
The SQLite connection itself is ``self._db``, never public: the clause fixes the
public set, and :data:`PUBLIC_NAMES` is that set written down for the check.

Four properties make the read path read-only, and each is proved by a check:

* the connection is opened through a ``mode=ro`` URI, so no create, no
  journal write and no sidecar is possible;
* ``PRAGMA query_only = 1`` refuses a write that reaches SQLite anyway;
* a store whose ``journal_mode`` is not ``delete`` is refused, because a WAL
  store carries a sidecar file the page could bring into existence;
* a store carrying a hot journal - or one a writer still holds past
  ``busy_timeout`` - is refused before the open, because the read tier never
  rolls a journal back and never waits on a lock (`RD-27`);
* a store whose ``application_id`` is not the console's is refused, so an
  arbitrary SQLite file is never served as a console state.

The reader never calls ``views.status_lines(store, run_id)`` with its default:
that default is ``recover=True``, which takes a worker lock and finishes a dead
worker's attempt. Every call from here passes ``recover=False``.

The failure path is total on both surfaces this tier serves - the page and the
command line below: a read that raises answers one masked line whatever class it
raised, because a class list is a promise to name the next subclass in advance
and `IndexError` on a drifted `runs` row is that next subclass (`TS-6-01`).
"""

import argparse
import sqlite3
import sys
from pathlib import Path

from .. import views
from ..state import APPLICATION_ID, WorkflowError
from ..transcripts import check_transcript_path, transcript_path as build_transcript_path
from .gate import hot_journal, is_locked

STATE_FILE_NAME = "state.sqlite3"
BUSY_TIMEOUT_MS = 250
QUERY_ONLY = 1
JOURNAL_MODE_REQUIRED = "delete"

# The nine names the read tier exposes, sorted, so a missing one is a count and
# not a first-match. `transcript_path` is the tenth and is not in this tuple.
READ_NAMES = (
    "attempt",
    "current",
    "directory",
    "history",
    "list_agents",
    "list_runs",
    "questions",
    "run",
    "steps",
)

# The three names that would mutate. Each refuses; none is silently absent,
# because an `AttributeError` would be reported as a bug rather than a refusal.
WRITE_NAMES = ("lock", "recover", "write")

# The tenth name: `transcript_path`, which resolves and validates a path without
# touching the store. `directory` is one of the nine.
TRANSCRIPT_NAME = "transcript_path"

# The whole public set of the opener (`R-OG-14.4`, `RD-84`): the nine read names,
# `transcript_path`, the three refusals and `close`. The connection is
# `self._db` - private - so re-exposing it is a change this tuple notices.
PUBLIC_NAMES = READ_NAMES + (TRANSCRIPT_NAME,) + WRITE_NAMES + ("close",)

# The read tier's error path is total on both of its surfaces (`RD-33`,
# `TS-6-01`): the page catches the read by outcome, and so does this command
# line. An enumerated tuple lets the next subclass - `IndexError` from a `runs`
# row without its `kind` - reach the interpreter's traceback printer, which
# names local paths. Named so a test can narrow it back to the previous class
# list and watch the check redden.
READ_FAILURES = (Exception,)

REFUSAL_NO_ROOT = "No console state at the given root: state.sqlite3 is absent."
REFUSAL_JOURNAL = "The console state is not in journal mode delete; refusing to serve it."
REFUSAL_HOT_JOURNAL = "The console state carries a hot journal; refusing to serve it."
REFUSAL_LOCKED = "The console state is held by a writer; refusing to serve it."
REFUSAL_APPLICATION = "The console state carries no console application id; refusing to serve it."
REFUSAL_UNREADABLE = "The console state cannot be opened read-only."
REFUSAL_WRITE = "The console state is opened read-only; this name is not available here."


def masked(error):
    """The one line a failed read prints: no path, no traceback, no SQL.

    Totality is the point (`RD-33`): a class this module has never met is masked
    by its own name, never by its own text, because an exception's text can carry
    an absolute path - SQLite's messages and the file system's both do (`RS-34`).
    The refusals above are the one exception kept verbatim: they are module
    literals written here and in :mod:`orchestration.web.gate`, and each names the
    cause the operator needs to act on.
    """

    if isinstance(error, WorkflowError):
        return str(error)
    return f"the console state could not be read ({type(error).__name__})"


def _connect(root):
    """Open ``root/state.sqlite3`` read-only, or raise a fixed refusal."""

    root = Path(root)
    state_file = root / STATE_FILE_NAME
    if not state_file.is_file():
        raise WorkflowError(REFUSAL_NO_ROOT)
    if hot_journal(root):
        raise WorkflowError(REFUSAL_HOT_JOURNAL)
    try:
        connection = sqlite3.connect(f"file:{state_file.as_posix()}?mode=ro", uri=True)
    except sqlite3.OperationalError as exc:
        if is_locked(exc):
            raise WorkflowError(REFUSAL_LOCKED) from exc
        raise WorkflowError(REFUSAL_UNREADABLE) from exc
    except sqlite3.Error as exc:
        raise WorkflowError(REFUSAL_UNREADABLE) from exc
    connection.row_factory = sqlite3.Row
    try:
        connection.execute(f"PRAGMA busy_timeout = {BUSY_TIMEOUT_MS}")
        connection.execute(f"PRAGMA query_only = {QUERY_ONLY}")
        journal = connection.execute("PRAGMA journal_mode").fetchone()[0]
        if str(journal).lower() != JOURNAL_MODE_REQUIRED:
            raise WorkflowError(REFUSAL_JOURNAL)
        if connection.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
            raise WorkflowError(REFUSAL_APPLICATION)
    except sqlite3.OperationalError as exc:
        connection.close()
        if is_locked(exc):
            raise WorkflowError(REFUSAL_LOCKED) from exc
        raise WorkflowError(REFUSAL_UNREADABLE) from exc
    except sqlite3.Error as exc:
        connection.close()
        raise WorkflowError(REFUSAL_UNREADABLE) from exc
    except WorkflowError:
        connection.close()
        raise
    return connection


class ReadOnlyStore:
    """The nine read names over one ``mode=ro`` connection."""

    def __init__(self, directory):
        self.directory = Path(directory)
        self._db = _connect(self.directory)

    # -- the nine names ----------------------------------------------------

    def run(self, run_id):
        run = self._db.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        if run is None:
            raise WorkflowError(f"Unknown run {run_id}.")
        return run

    def list_runs(self):
        return self._db.execute("SELECT * FROM runs ORDER BY created, id").fetchall()

    def steps(self, run_id):
        self.run(run_id)
        return self._db.execute("""
            SELECT s.*, a.thread_id, a.turn_id, a.started, a.finished, a.result
            FROM steps s LEFT JOIN attempts a ON a.id = s.current_attempt
            WHERE s.run_id = ? ORDER BY s.ordinal
        """, (run_id,)).fetchall()

    def current(self, run_id):
        return next((step for step in self.steps(run_id) if step["status"] != "passed"), None)

    def history(self, run_id, name):
        if not any(step["name"] == name for step in self.steps(run_id)):
            raise WorkflowError(f"Unknown step {name}.")
        return self._db.execute(
            "SELECT * FROM attempts WHERE run_id = ? AND step = ? ORDER BY id",
            (run_id, name),
        ).fetchall()

    def attempt(self, attempt_id):
        row = self._db.execute("SELECT * FROM attempts WHERE id = ?", (attempt_id,)).fetchone()
        return dict(row) if row else None

    def questions(self, run_id):
        self.run(run_id)
        rows = self._db.execute(
            "SELECT * FROM questions WHERE run_id = ? AND state = 'open'"
            " ORDER BY attempt_id, ordinal",
            (run_id,),
        ).fetchall()
        questions = []
        for row in rows:
            options = self._db.execute(
                "SELECT option_ordinal, label, recommended FROM question_options"
                " WHERE run_id = ? AND attempt_id = ? AND ordinal = ?"
                " ORDER BY option_ordinal",
                (row["run_id"], row["attempt_id"], row["ordinal"]),
            ).fetchall()
            questions.append({"question": dict(row), "options": [dict(option) for option in options]})
        return questions

    def list_agents(self):
        return self._db.execute(
            "SELECT * FROM agents ORDER BY managed DESC, last_seen DESC, id"
        ).fetchall()

    # -- the tenth name, and the three refusals ---------------------------

    def transcript_path(self, run_id, step, attempt_id):
        """The validated transcript path for one attempt: containment and no symlink."""

        self.run(run_id)
        return check_transcript_path(build_transcript_path(self.directory, run_id, step, attempt_id))

    def lock(self, run_id):
        raise WorkflowError(REFUSAL_WRITE)

    def recover(self, run_id):
        raise WorkflowError(REFUSAL_WRITE)

    def write(self):
        raise WorkflowError(REFUSAL_WRITE)

    def close(self):
        self._db.close()


def runs_text(root):
    """What `list` prints, read through the read-only opener and no other handle."""

    store = ReadOnlyStore(root)
    try:
        return views.runs_text(store)
    finally:
        store.close()


def status_lines(root, run_id):
    """What `status RUN_ID` prints, with ``recover=False`` written down once."""

    store = ReadOnlyStore(root)
    try:
        return views.status_lines(store, run_id, recover=False)
    finally:
        store.close()


def main(argv=None):
    """`python -m orchestration.web.reader --root PATH`: the differential's subject.

    The root is named, never defaulted: a reader that fell back to the working
    directory would print another project's runs and call it agreement.
    """

    parser = argparse.ArgumentParser(
        prog="python -m orchestration.web.reader",
        description="Print what the console prints, read through the read-only opener.",
    )
    parser.add_argument("--root", type=Path, required=True,
                        help="Console state root carrying state.sqlite3 (required).")
    args = parser.parse_args(argv)
    try:
        print(runs_text(args.root))
    except READ_FAILURES as exc:
        print(f"Error: {masked(exc)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
