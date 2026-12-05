"""The writer: the only module under ``achat`` that opens a read-write database.

Four jobs, and nothing else may do them:

- create the state root and its schema once, under ``umask 077``, with the
  identity of :mod:`achat.monitoring.state`;
- insert and update rows inside ``BEGIN IMMEDIATE`` - including the per-step
  ordinal, computed in the same transaction that inserts the attempt, so the
  transcript stem can never disagree with the row;
- take a run's lock (``<run_id>.lock``) for the worker and for nothing on a read
  path;
- recover a *hot* journal, in one function, with one hard-coded statement and no
  interpolation, reachable only from :func:`store_factory` and only when the
  caller passed ``allow_recovery=True``.

Redaction is applied here, before persistence: a result, an intention and a
transcript payload are stored redacted, so deleting a row later is not the
thing that protects it (``G54``).
"""

from contextlib import contextmanager
from datetime import datetime, timedelta
import logging
import os
from pathlib import Path
import sqlite3
import stat as stat_module
import uuid

from .. import LOGGER_NAME, errors
from . import redact, state, transcripts

WRITE_BUSY_TIMEOUT_MS = state.WRITE_BUSY_TIMEOUT_MS
RECOVERY_STATEMENT = "PRAGMA journal_mode = DELETE"
RECOVERY_ERROR_CODE = 776  # SQLITE_READONLY_ROLLBACK
JOURNAL_MINIMUM_BYTES = 512
PROBE_PREFIX = ".probe-"

logger = logging.getLogger(LOGGER_NAME)


@contextmanager
def _umask(mask):
    previous = os.umask(mask)
    try:
        yield
    finally:
        os.umask(previous)


def probe_modes(directory):
    """Probe whether a directory honours ``0600``: the write-side only test.

    This chmods and reads back, so it must never run on a read path; the read
    verbs decide the same question from ``stat`` alone
    (:func:`achat.monitoring.state.measure_permissions`). Returns ``True`` when
    the mode was obtained.
    """

    target = Path(directory) / f"{PROBE_PREFIX}{os.getpid()}"
    handle = None
    try:
        with _umask(0o077):
            handle = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except OSError:
        return False
    try:
        try:
            os.chmod(target, 0o600)
        except OSError:
            return False
        details = target.stat()
        return stat_module.S_IMODE(details.st_mode) & 0o077 == 0
    finally:
        if handle is not None:
            try:
                os.close(handle)
            except OSError:
                pass
        try:
            target.unlink()
        except OSError:
            pass


class Store:
    """The read-write store: schema, writer methods and the run lock."""

    def __init__(self, root):
        self.root = Path(root)
        self.path = state.database_path(self.root)
        existed = self.path.exists() and self.path.stat().st_size > 0
        created_directory = not self.root.exists()
        with _umask(0o077):
            if created_directory:
                self.root.mkdir(parents=True, exist_ok=True)
        _chmod(self.root, 0o700)
        self.db = sqlite3.connect(
            str(self.path), timeout=WRITE_BUSY_TIMEOUT_MS / 1000
        )
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA busy_timeout = %d" % WRITE_BUSY_TIMEOUT_MS)
        self.db.execute("PRAGMA synchronous = FULL")
        self.db.execute(RECOVERY_STATEMENT)
        _chmod(self.path, 0o600)
        try:
            if existed:
                state.check_identity(self.db)
                self._ensure_append_only()
            else:
                self.db.execute("PRAGMA application_id = %d" % state.APPLICATION_ID)
                self.db.execute("PRAGMA user_version = %d" % state.USER_VERSION)
                self.db.executescript(state.SCHEMA)
                self.db.commit()
                _chmod(self.path, 0o600)
        except BaseException:
            self.db.close()  # a refused open must not leak its handle
            raise

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *exception):
        self.close()
        return False

    @contextmanager
    def write(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            yield

    @contextmanager
    def lock(self, run_id):
        """Hold a run's lock exclusively for the worker; non-blocking."""

        path = state.lock_path(self.root, run_id)
        with _umask(0o077):
            handle = open(path, "a+b")
        _chmod(path, 0o600)
        try:
            try:
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise errors.StoreError("this run already has an active worker") from error
            yield
        finally:
            handle.close()

    def create_run(self, kind, intention, steps, created=None):
        """Insert a run and its ordered steps; step names are casefold-unique."""

        identifier = uuid.uuid4().hex[:12]
        names = []
        folded = set()
        for name in steps:
            checked = state.validate_component(name, "step name")
            if checked.casefold() in folded:
                raise errors.PathError("step names must differ, ignoring case")
            folded.add(checked.casefold())
            names.append(checked)
        if not names:
            raise errors.UsageError("a run needs at least one step")
        with self.write():
            self.db.execute(
                "INSERT INTO runs (id, kind, intention, created) VALUES (?, ?, ?, ?)",
                (
                    identifier,
                    redact.redact_text(str(kind)),
                    redact.redact_text(str(intention)),
                    created or state.now(),
                ),
            )
            self.db.executemany(
                "INSERT INTO steps (run_id, name, ordinal, status) VALUES (?, ?, ?, 'pending')",
                [(identifier, name, index) for index, name in enumerate(names)],
            )
        return identifier

    def start_attempt(self, run_id, step, started=None):
        """Insert one attempt and return ``(attempt_id, ordinal)`` atomically.

        The ordinal is the row's rank among the step's attempts, counted inside
        the transaction that inserts it: a window function over the whole
        partition would need a second pass, and ranking a single inserted row
        would always yield 1.
        """

        self._require_run(run_id)
        with self.write():
            self._refuse_occupied_stem(run_id, step)
            self.db.execute(
                "INSERT INTO attempts (run_id, step, status, started) VALUES (?, ?, 'running', ?)",
                (str(run_id), str(step), started or state.now()),
            )
            inserted = self.db.execute(
                "SELECT id FROM attempts WHERE id = last_insert_rowid()"
            ).fetchone()
            ranked = self.db.execute(
                "SELECT COUNT(*) AS ordinal FROM attempts WHERE run_id = ? AND step = ?",
                (str(run_id), str(step)),
            ).fetchone()
            attempt_id, ordinal = int(inserted["id"]), int(ranked["ordinal"])
            self.db.execute(
                "UPDATE steps SET status = 'running' WHERE run_id = ? AND name = ?",
                (str(run_id), str(step)),
            )
        return attempt_id, ordinal

    def _ensure_append_only(self):
        """Re-assert the append-only trigger on a store created before it existed.

        Creation installs the object, because it is part of ``state.SCHEMA``; a
        store written by an earlier build has the table but not the trigger, and
        the identity gate refuses migration rather than repairing. Asserting one
        object the schema already declares is idempotent, adds no column and
        leaves ``user_version`` alone, so ``R26`` holds on every store the writer
        opens instead of only on the ones created from now on.
        """

        present = self.db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'trigger' AND name = ?",
            (state.APPEND_ONLY_TRIGGER,),
        ).fetchone()
        if present is None:
            self.db.executescript(state.APPEND_ONLY_TRIGGER_SQL)
            self.db.commit()

    def finish_attempt(self, run_id, step, status, result=None, finished=None):
        """Close the latest attempt of a step and mirror its status on the step."""

        self._require_run(run_id)
        with self.write():
            row = self.db.execute(
                "SELECT id FROM attempts WHERE run_id = ? AND step = ? ORDER BY id DESC LIMIT 1",
                (str(run_id), str(step)),
            ).fetchone()
            if row is None:
                raise errors.StoreError("no attempt is open for that step")
            self.db.execute(
                "UPDATE attempts SET status = ?, finished = ?, result = ? WHERE id = ?",
                (
                    str(status),
                    finished or state.now(),
                    redact.redact_text(result) if result is not None else None,
                    int(row["id"]),
                ),
            )
            self.db.execute(
                "UPDATE steps SET status = ? WHERE run_id = ? AND name = ?",
                (str(status), str(run_id), str(step)),
            )

    def request_stop(self, run_id):
        """Record a stop request; the worker observes it at its next milestone."""

        self._require_run(run_id)
        with self.write():
            self.db.execute("UPDATE runs SET stopped = 1 WHERE id = ?", (str(run_id),))
            running = self.db.execute(
                "SELECT name FROM steps WHERE run_id = ? AND status = 'running'",
                (str(run_id),),
            ).fetchall()
            for row in running:
                self.db.execute(
                    "UPDATE attempts SET status = 'stopping' "
                    "WHERE id = (SELECT MAX(id) FROM attempts WHERE run_id = ? AND step = ?)",
                    (str(run_id), row["name"]),
                )
                self.db.execute(
                    "UPDATE steps SET status = 'stopping' WHERE run_id = ? AND name = ?",
                    (str(run_id), row["name"]),
                )

    def resume(self, run_id):
        """Clear a stop request and return the first unfinished step name."""

        self._require_run(run_id)
        with self.write():
            self.db.execute("UPDATE runs SET stopped = 0 WHERE id = ?", (str(run_id),))
        return self.first_unfinished(run_id)

    def first_unfinished(self, run_id):
        self._require_run(run_id)
        row = self.db.execute(
            "SELECT name FROM steps WHERE run_id = ? AND status != 'passed' ORDER BY ordinal LIMIT 1",
            (str(run_id),),
        ).fetchone()
        return None if row is None else row["name"]

    def retry(self, run_id, step):
        """Reopen one step, invalidate every downstream result, schedule an attempt."""

        self._require_run(run_id)
        with self.write():
            position = self.db.execute(
                "SELECT ordinal FROM steps WHERE run_id = ? AND name = ?",
                (str(run_id), str(step)),
            ).fetchone()
            if position is None:
                raise errors.StoreError("unknown step for this run")
            self._refuse_occupied_stem(run_id, step)
            self.db.execute(
                "INSERT INTO attempts (run_id, step, status, started) VALUES (?, ?, 'pending', ?)",
                (str(run_id), str(step), state.now()),
            )
            self.db.execute(
                "UPDATE steps SET status = 'pending' WHERE run_id = ? AND name = ?",
                (str(run_id), str(step)),
            )
            downstream = self.db.execute(
                "SELECT name FROM steps WHERE run_id = ? AND ordinal > ?",
                (str(run_id), int(position["ordinal"])),
            ).fetchall()
            for row in downstream:
                self.db.execute(
                    "UPDATE steps SET status = 'pending' WHERE run_id = ? AND name = ?",
                    (str(run_id), row["name"]),
                )
                self.db.execute(
                    "UPDATE attempts SET status = 'invalidated' WHERE run_id = ? AND step = ?",
                    (str(run_id), row["name"]),
                )

    def issue_token(self, digest, run_id, action, step=None, ttl=300, created=None):
        """Store the sha256 of a single-use token; the value is never stored."""

        self._require_run(run_id)
        moment = created or state.now()
        expires = state.now(datetime.fromisoformat(moment) + timedelta(seconds=int(ttl)))
        with self.write():
            issued = self.db.execute(
                "SELECT id FROM tokens WHERE id = ?", (str(digest),)
            ).fetchone()
            if issued is not None:
                raise errors.TokenError("a token was already issued for this digest")
            self.db.execute(
                "INSERT INTO tokens (id, run_id, action, step, created, expires, used) "
                "VALUES (?, ?, ?, ?, ?, ?, 0)",
                (
                    str(digest),
                    str(run_id),
                    str(action),
                    None if step is None else str(step),
                    created or moment,
                    expires,
                ),
            )

    def consume_token(self, digest, run_id, action, step=None):
        """Mark a valid, unused, unexpired, in-scope token used; else refuse."""

        self._require_run(run_id)
        with self.write():
            row = self.db.execute(
                "SELECT id, run_id, action, step, expires, used FROM tokens WHERE id = ?",
                (str(digest),),
            ).fetchone()
            if row is None:
                raise errors.refusal(action)
            if int(row["used"]) or row["action"] != str(action):
                raise errors.refusal(action)
            if str(row["run_id"]) != str(run_id):
                raise errors.refusal(action)
            if (row["step"] or None) != (None if step is None else str(step)):
                raise errors.refusal(action)
            if str(row["expires"]) <= state.now():
                raise errors.refusal(action)
            self.db.execute("UPDATE tokens SET used = 1 WHERE id = ?", (str(digest),))

    def consume_rotation_token(self, digest):
        """Rotation is not run-scoped, so its token is checked by digest alone."""

        with self.write():
            row = self.db.execute(
                "SELECT action, expires, used FROM tokens WHERE id = ?", (str(digest),)
            ).fetchone()
            if row is None or int(row["used"]) or str(row["expires"]) <= state.now():
                raise errors.refusal("rotate-transcripts")
            if row["action"] != "rotate-transcripts":
                raise errors.refusal("rotate-transcripts")
            self.db.execute("UPDATE tokens SET used = 1 WHERE id = ?", (str(digest),))

    def attempt_count(self, run_id, step):
        """How many attempts a step has recorded, which is the rank of its newest."""

        row = self.db.execute(
            "SELECT COUNT(*) AS total FROM attempts WHERE run_id = ? AND step = ?",
            (str(run_id), str(step)),
        ).fetchone()
        return int(row["total"]) if row else 0

    def latest_ordinal(self, run_id, step):
        """The rank of a step's newest attempt, for the audit line only."""

        self._require_run(run_id)
        return self.attempt_count(run_id, step) or None

    def _refuse_occupied_stem(self, run_id, step):
        """Refuse an insert whose transcript stem another attempt already owns.

        The stem is the rank the new row is about to take, so the rank's file can
        exist only when the step's attempt history was perturbed from outside the
        writer: the schema's ``attempts_append_only`` trigger forbids the delete
        that would shift a survivor's stem (``R26``). Appending into that file
        would mix two attempts in one transcript, so the insert is refused and
        the transaction rolls back.
        """

        path = transcripts.transcript_path(
            self.root, run_id, step, self.attempt_count(run_id, step) + 1
        )
        if path.exists():
            raise errors.StoreError(
                "the attempt history of this step was perturbed; refusing to append "
                "into a transcript another attempt owns"
            )

    def _require_run(self, run_id):
        row = self.db.execute("SELECT id FROM runs WHERE id = ?", (str(run_id),)).fetchone()
        if row is None:
            raise errors.StoreError("unknown run")


def _chmod(path, mode):
    try:
        os.chmod(path, mode)
    except OSError:
        pass


@contextmanager
def try_run_lock(root, run_id, create=True):
    """Yield True when the run's lock was taken, False when a worker holds it.

    Rotation takes this lock non-blocking: a held lock is a live worker, which
    is a skip with its reason, never a truncation. ``create=False`` never
    creates the lock file, which is what keeps ``--dry-run`` from writing an
    entry into the state root.
    """

    path = state.lock_path(root, run_id)
    if not create and not path.exists():
        yield True
        return
    handle = None
    acquired = False
    with _umask(0o077):
        handle = open(path, "a+b")
    _chmod(path, 0o600)
    try:
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired = True
        except OSError:
            acquired = False
        yield acquired
    finally:
        handle.close()


def _journal(root):
    return state.database_path(root).with_name(state.DB_NAME + "-journal")


def journal_is_plausible(database, journal):
    """A journal worth rolling back: a regular, owned, non-group-writable file."""

    try:
        details = journal.stat()
        database_details = database.stat()
    except OSError:
        return False
    if not stat_module.S_ISREG(details.st_mode):
        return False
    if details.st_size > database_details.st_size:
        return False
    if hasattr(os, "getuid") and details.st_uid != os.getuid():
        return False
    if stat_module.S_IMODE(details.st_mode) & 0o022:
        return False
    return True


def recovery_disabled(environ=None):
    source = os.environ if environ is None else environ
    return source.get(state.NO_RECOVER_VARIABLE) == "1"


def recover_hot_journal(root):
    """Roll back one hot journal with one constant statement, then close.

    No schema script, no directory creation, no ``recover()`` analogue, no
    interpolation from argv, JSON-RPC or the environment, one attempt, no loop,
    no writer lock. ``mode=rw`` and never ``rwc``: a database that does not
    exist must not be created here.
    """

    database = state.database_path(root)
    journal = _journal(root)
    if not journal_is_plausible(database, journal):
        raise errors.StoreError("the store needs recovery but its journal is not trustworthy")
    connection = sqlite3.connect(
        state.uri_path(database) + "?mode=rw", uri=True, timeout=WRITE_BUSY_TIMEOUT_MS / 1000
    )
    try:
        connection.execute(RECOVERY_STATEMENT)
        connection.commit()
    except sqlite3.Error as error:
        raise errors.StoreError("the store could not be recovered") from error
    finally:
        connection.close()


def _is_hot_journal_error(error):
    code = getattr(error, "sqlite_errorcode", None)
    if code is not None:
        return int(code) == RECOVERY_ERROR_CODE
    return "readonly database" in str(error).lower()


def store_factory(root, read_only=False, allow_recovery=False, busy_timeout=None):
    """Open the store: a writer by default, a reader on request.

    ``allow_recovery`` defaults to ``False``, so the GUI and the MCP server
    refuse a hot journal instead of clearing it; only the four CLI read verbs
    pass ``True``.
    """

    root = Path(root)
    if not read_only:
        return Store(root)
    timeout = state.READ_BUSY_TIMEOUT_MS if busy_timeout is None else int(busy_timeout)
    database = state.database_path(root)
    try:
        return state.ReadStore(database, busy_timeout=timeout)
    except sqlite3.OperationalError as error:
        if not _is_hot_journal_error(error):
            raise errors.StoreError("the store could not be read") from error
        if not allow_recovery or recovery_disabled():
            raise errors.StoreError(
                "the store was left mid-write and has not been recovered"
            ) from error
        recover_hot_journal(root)
        logger.warning("recovery: rolled back an interrupted write before reading")
        try:
            return state.ReadStore(database, busy_timeout=timeout)
        except sqlite3.OperationalError as second:
            raise errors.StoreError("the store could not be read after recovery") from second
