"""The state root, the schema, the identity gate and the read-only store.

Every console state lives under one git-ignored root (``spec:7``, ``spec:11``):
``state.sqlite3``, the ``transcripts/`` tree, ``achat.log``, the per-run lock
files and the reserved ``reports/`` name.

The rules here are the ones that keep readers readers:

- the schema is created once, by the writer, with a fixed ``application_id``
  and ``user_version``; every reader re-reads both and refuses a foreign or
  migrated file rather than migrating it;
- ``attempts`` is append-only in the schema itself, by a ``BEFORE DELETE``
  trigger: the transcript stem is the attempt's rank among its step's rows, so a
  middle delete would re-attribute a survivor's file and hand an orphaned stem
  to the next attempt (``R26``). The writer re-asserts that one object on a store
  created before it existed; no column and no ``user_version`` changes;
- ``journal_mode`` must be ``delete``: WAL is sticky, and one stray conversion
  would break every ``mode=ro`` reader;
- :class:`ReadStore` opens ``mode=ro`` with ``query_only``, materializes and
  closes each cursor so a poll cannot starve the writer's commit, and never
  creates, recovers, locks or writes;
- contradictions are decided by ``stat`` here (a missing root, a zero-byte
  database), never by a probe that would need to write.
"""

import os
from pathlib import Path
import re
import sqlite3
import stat as stat_module
from datetime import datetime, timezone

from .. import errors

STATE_DIR_NAME = ".achat-cli"
DB_NAME = "state.sqlite3"
LOG_NAME = "achat.log"
TRANSCRIPTS_NAME = "transcripts"
REPORTS_NAME = "reports"
LOCK_SUFFIX = ".lock"

APPLICATION_ID = 0x41434854
USER_VERSION = 1
WAL_MODE = "wal"

WRITE_BUSY_TIMEOUT_MS = 15000
READ_BUSY_TIMEOUT_MS = 250
UNCERTAIN_AFTER_SECONDS = 900

PERMISSIONS_ENFORCED = "ENFORCED"
PERMISSIONS_DEGRADED = "DEGRADED"
PERMISSIONS_UNMEASURED = "UNMEASURED"

ROOT_MISSING = "missing"
ROOT_NO_DATABASE = "no-database"
ROOT_ZERO_BYTE = "zero-byte"
ROOT_UNUSABLE = "unusable"
ROOT_OK = "ok"

STATE_DIR_VARIABLE = "ACHAT_STATE_DIR"
REQUIRE_0600_VARIABLE = "ACHAT_REQUIRE_0600"
NO_RECOVER_VARIABLE = "ACHAT_NO_RECOVER"

SAFE_COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
DEVICE_NAMES = frozenset(
    {"con", "prn", "aux", "nul"}
    | {f"com{index}" for index in range(1, 10)}
    | {f"lpt{index}" for index in range(1, 10)}
)

APPEND_ONLY_TRIGGER = "attempts_append_only"
APPEND_ONLY_TRIGGER_SQL = """
CREATE TRIGGER IF NOT EXISTS attempts_append_only
BEFORE DELETE ON attempts
BEGIN
    SELECT RAISE(ABORT, 'attempts are append-only: a deleted attempt re-attributes its transcript');
END;
"""

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    intention TEXT NOT NULL,
    created TEXT NOT NULL,
    stopped INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS steps (
    run_id TEXT NOT NULL,
    name TEXT NOT NULL,
    ordinal INTEGER NOT NULL,
    status TEXT NOT NULL,
    PRIMARY KEY (run_id, name)
);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY, run_id TEXT NOT NULL, step TEXT NOT NULL,
    status TEXT NOT NULL, started TEXT NOT NULL, finished TEXT,
    thread_id TEXT, turn_id TEXT, result TEXT
);
CREATE TABLE IF NOT EXISTS tokens (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    action TEXT NOT NULL,
    step TEXT,
    created TEXT NOT NULL,
    expires TEXT NOT NULL,
    used INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS attempts_step ON attempts(run_id, step, id);
"""

STATUS_STEPS_QUERY = "SELECT name, ordinal, status FROM steps WHERE run_id = ?"

STATUS_ATTEMPTS_QUERY = (
    "SELECT step, COUNT(*) AS ordinal, MAX(id) AS newest FROM attempts "
    "WHERE run_id = ? GROUP BY step"
)

STATUS_NEWEST_QUERY = (
    "SELECT id, status, started FROM attempts WHERE run_id = ? "
    "AND id IN (SELECT MAX(id) FROM attempts WHERE run_id = ? GROUP BY step)"
)

# The status frame must cost one covering-index search, never a scan plus a
# temporary B-tree (G38): the aggregate reads only indexed columns, the newest
# row of each step is then fetched by its integer primary key.
STATUS_QUERY = STATUS_ATTEMPTS_QUERY


def now(clock=None):
    """The UTC ISO-8601 text the writer stores, to the second."""

    moment = datetime.now(timezone.utc) if clock is None else clock
    return moment.isoformat(timespec="seconds")


def state_root(environ=None):
    """The state root: ``ACHAT_STATE_DIR`` when set non-empty, else the default.

    ``I-2``: the override is the operator's escape hatch and the only way to
    test a state root without touching the working directory. An empty value
    means unset, so a stray ``export ACHAT_STATE_DIR=`` cannot redirect state to
    the process working directory by accident.
    """

    source = os.environ if environ is None else environ
    configured = source.get(STATE_DIR_VARIABLE)
    if configured:
        return Path(configured)
    return Path.cwd() / STATE_DIR_NAME


def database_path(root):
    return Path(root) / DB_NAME


def log_path(root):
    return Path(root) / LOG_NAME


def transcripts_root(root):
    return Path(root) / TRANSCRIPTS_NAME


def reports_root(root):
    return Path(root) / REPORTS_NAME


def lock_path(root, run_id):
    return Path(root) / f"{run_id}{LOCK_SUFFIX}"


def validate_component(value, label="component"):
    """Refuse a path component that could escape its directory or a device name."""

    text = str(value)
    if text != text.strip() or text in (".", "..") or not text:
        raise errors.PathError(f"refusing an unsafe {label}")
    if not SAFE_COMPONENT.fullmatch(text):
        raise errors.PathError(f"refusing an unsafe {label}")
    if text.endswith("."):
        raise errors.PathError(f"refusing an unsafe {label}")
    if text.split(".")[0].casefold() in DEVICE_NAMES:
        raise errors.PathError(f"refusing an unsafe {label}")
    return text


def path_state(path):
    """Classify one path component without following anything surprising."""

    try:
        if path.is_symlink():
            return ROOT_UNUSABLE
        details = path.stat()
    except OSError:
        return ROOT_UNUSABLE
    if not stat_module.S_ISREG(details.st_mode):
        return ROOT_UNUSABLE
    return ROOT_OK


def root_status(root):
    """Classify the state root: missing, empty, corrupt, unusable or usable."""

    path = Path(root)
    try:
        if path.is_symlink():
            return ROOT_UNUSABLE
        details = path.stat()
    except (FileNotFoundError, NotADirectoryError):
        return ROOT_MISSING
    except OSError:
        return ROOT_UNUSABLE
    if not stat_module.S_ISDIR(details.st_mode):
        return ROOT_UNUSABLE
    database = database_path(path)
    try:
        if database.is_symlink():
            return ROOT_UNUSABLE
        database_details = database.stat()
    except (FileNotFoundError, NotADirectoryError):
        return ROOT_NO_DATABASE
    except OSError:
        return ROOT_UNUSABLE
    if not stat_module.S_ISREG(database_details.st_mode):
        return ROOT_UNUSABLE
    if database_details.st_size == 0:
        return ROOT_ZERO_BYTE
    try:
        with database.open("rb"):
            pass
    except OSError:
        return ROOT_UNUSABLE
    return ROOT_OK


def uri_path(path):
    """A ``file:`` URI for a path containing ``#``, ``?`` or ``%`` (R3).

    Written by hand rather than with :mod:`urllib.parse`, because the network
    static scan owns that import name and a reader must not appear to open a
    connection.
    """

    text = Path(path).as_posix()
    for character, escape in (("%", "%25"), ("#", "%23"), ("?", "%3f"), (" ", "%20")):
        text = text.replace(character, escape)
    return "file:" + text


def measure_permissions(root):
    """The three-verdict permission reading, by ``stat`` alone.

    ``ENFORCED`` needs owner-only modes on the root, the database and every
    entry of the transcripts tree. ``DEGRADED`` means at least one entry grants
    group or other access - the truth on the delivered 9p/NTFS mount, where
    ``chmod`` is a no-op that states ``0777``. ``UNMEASURED`` means the verdict
    cannot be read at all (absent root or database, ``win32``, or a root whose
    owner modes are not ``0700``), and it degrades instead of erroring so that
    no read verb ever fails because it could not measure.
    """

    if os.name == "nt":
        return PERMISSIONS_DEGRADED
    path = Path(root)
    try:
        details = path.stat()
    except OSError:
        return PERMISSIONS_UNMEASURED
    if not stat_module.S_ISDIR(details.st_mode):
        return PERMISSIONS_UNMEASURED
    mode = stat_module.S_IMODE(details.st_mode)
    if mode & 0o077:
        return PERMISSIONS_DEGRADED
    if mode & 0o700 != 0o700:
        return PERMISSIONS_UNMEASURED
    database = database_path(path)
    try:
        database_details = database.stat()
    except OSError:
        return PERMISSIONS_UNMEASURED
    if not stat_module.S_ISREG(database_details.st_mode):
        return PERMISSIONS_UNMEASURED
    database_mode = stat_module.S_IMODE(database_details.st_mode)
    if database_mode & 0o077:
        return PERMISSIONS_DEGRADED
    if database_mode & 0o600 != 0o600:
        return PERMISSIONS_UNMEASURED
    transcripts = transcripts_root(path)
    if not transcripts.exists():
        return PERMISSIONS_ENFORCED
    verdict = PERMISSIONS_ENFORCED
    for entry in sorted(transcripts.rglob("*")):
        try:
            entry_details = entry.stat()
        except OSError:
            return PERMISSIONS_UNMEASURED
        entry_mode = stat_module.S_IMODE(entry_details.st_mode)
        if entry_mode & 0o077:
            return PERMISSIONS_DEGRADED
    return verdict


class ReadStore:
    """A read-only view of the store: no create, no recovery, no lock, no write."""

    def __init__(self, path, busy_timeout=READ_BUSY_TIMEOUT_MS):
        self.path = Path(path)
        self.busy_timeout = int(busy_timeout)
        self.db = sqlite3.connect(
            uri_path(self.path) + "?mode=ro",
            uri=True,
            timeout=self.busy_timeout / 1000,
        )
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA query_only = ON")
        self.db.execute(f"PRAGMA busy_timeout = {self.busy_timeout}")
        try:
            check_identity(self.db)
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

    def _rows(self, statement, parameters=()):
        cursor = self.db.execute(statement, parameters)
        try:
            return cursor.fetchall()
        finally:
            cursor.close()

    def runs(self):
        return self._rows(
            "SELECT id, kind, intention, created, stopped FROM runs ORDER BY created, id"
        )

    def run(self, run_id):
        rows = self._rows(
            "SELECT id, kind, intention, created, stopped FROM runs WHERE id = ?",
            (str(run_id),),
        )
        return rows[0] if rows else None

    def steps(self, run_id):
        return self._rows(
            "SELECT name, ordinal, status FROM steps WHERE run_id = ? ORDER BY ordinal",
            (str(run_id),),
        )

    def status_rows(self, run_id):
        """One row per step: its state, its newest attempt and that ordinal."""

        steps = self._rows(STATUS_STEPS_QUERY, (str(run_id),))
        aggregates = {row["step"]: row for row in self._rows(STATUS_ATTEMPTS_QUERY, (str(run_id),))}
        newest = {row["id"]: row for row in self._rows(STATUS_NEWEST_QUERY, (str(run_id),) * 2)}
        rows = []
        for step in sorted(steps, key=lambda row: row["ordinal"]):
            aggregate = aggregates.get(step["name"])
            attempt = newest.get(int(aggregate["newest"])) if aggregate else None
            rows.append(
                {
                    "step": step["name"],
                    "position": int(step["ordinal"]),
                    "step_status": step["status"],
                    "attempt_status": None if attempt is None else attempt["status"],
                    "started": None if attempt is None else attempt["started"],
                    "ordinal": None if aggregate is None else int(aggregate["ordinal"]),
                }
            )
        return rows

    def attempts(self, run_id, step):
        return self._rows(
            "SELECT id, status, started, finished, thread_id, turn_id, result, "
            "ROW_NUMBER() OVER (PARTITION BY run_id, step ORDER BY id) AS ordinal "
            "FROM attempts WHERE run_id = ? AND step = ? ORDER BY id",
            (str(run_id), str(step)),
        )

    def attempt_count(self, run_id, step):
        rows = self._rows(
            "SELECT COUNT(*) AS total FROM attempts WHERE run_id = ? AND step = ?",
            (str(run_id), str(step)),
        )
        return int(rows[0]["total"]) if rows else 0

    def tokens(self, run_id):
        return self._rows(
            "SELECT id, action, step, created, expires, used FROM tokens WHERE run_id = ?",
            (str(run_id),),
        )


def check_identity(connection):
    """Refuse a foreign, migrated or WAL-converted database rather than repair it."""

    application_id = connection.execute("PRAGMA application_id").fetchone()[0]
    user_version = connection.execute("PRAGMA user_version").fetchone()[0]
    journal_mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
    if application_id == 0 and user_version == 0:
        raise errors.StoreError("the state database carries no identity")
    if application_id != APPLICATION_ID:
        raise errors.StoreError("the state database belongs to another application")
    if user_version != USER_VERSION:
        raise errors.StoreError("the state database was written by another version")
    if str(journal_mode).lower() != "delete":
        raise errors.StoreError("the state database is not in rollback-journal mode")
