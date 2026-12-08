"""The store gate: presence first, then the verdict, fail closed (`R-OG-4.9`).

The gate answers one question - may the read tier serve this console state? -
with three verdicts and no fourth:

``UNMEASURED``
    the root is absent, the state file is absent, the file carries no console
    ``application_id`` or no console schema, a non-empty sidecar sits beside it,
    or a writer still holds it. Each cause names itself in ``reason``, so
    "locked" is never reported as "unstamped". Nothing is served; the caller
    refuses **before** it binds.
``DEGRADED``
    the state is a console store, and its directory or file mode leaves it
    reachable beyond the owning account. This host is such a mount (the mode is
    ``0777``/``0666`` and ``chmod`` is inert), so ``DEGRADED`` is its standing
    verdict and the operator admits it explicitly through the opt-in below.
``ENFORCED``
    the directory and the file are reachable by their owner only.

The opt-in is ``ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE`` and it admits exactly
the literal ``1``: any other value is a usage error reported before the bind, so
a typo can never be read as consent. It never lifts ``UNMEASURED``.

Two environment names are read here and nowhere else. ``ORCHESTRATOR_GUI_BIND``
is read once, before the bind, only to refuse a value that is not the loopback
authority, and it is never echoed - the refusal is one fixed sentence. The third
name, ``ORCHESTRATOR_GUI_VERBOSE``, is read by the server for its log level.

One predicate and one URI are shared with the other two tiers that read the store
(`RG-08`, `RG-09`, `RG-20`): :func:`probe_refusal` is the read tier's, the write
service's **and** this gate's single answer to "is this root a console store", and
:func:`read_only_uri` is the one percent-encoded ``file:`` URI this tree opens.
:func:`measure` applies that predicate first and the mode measurement on top, so a
root the other two tiers refuse is never measured as a store the opt-in could
admit.
"""

import os
import sqlite3
import stat
from pathlib import Path

from ..state import APPLICATION_ID, WorkflowError

ENFORCED = "ENFORCED"
DEGRADED = "DEGRADED"
UNMEASURED = "UNMEASURED"

BIND_ENV = "ORCHESTRATOR_GUI_BIND"
DEGRADED_ENV = "ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE"
VERBOSE_ENV = "ORCHESTRATOR_GUI_VERBOSE"

# The bind authority is a module literal: no environment value sets an address,
# and `ORCHESTRATOR_GUI_BIND` can only take it away (`R-OG-4.2`).
HOST_ADDRESS = "127.0.0.1"
LOOPBACK_TEXT = "127.0.0.1"

# `1` is the only admitted value, and it is compared as text, never coerced.
FLAG_VALUE = "1"

STATE_FILE_NAME = "state.sqlite3"
# A journal beside the state file is a transaction a writer did not finish. The
# read tier never rolls one back, so a non-empty one is refused (`RD-27`).
JOURNAL_SIDECAR = f"{STATE_FILE_NAME}-journal"
# A WAL file is the same transaction in the other journal mode: frames a writer
# had not checkpointed, which the read tier may not replay either (`RG-16`).
WAL_SIDECAR = f"{STATE_FILE_NAME}-wal"
# The wal-index beside it is **derived, disposable state** and carries no frame
# (`RG-25`): SQLite recreates it from the `-wal`, so it is named as a wal-index
# and never as an unfinished transaction (`R-OG-4.9`). It is still refused while
# `RD-147`'s limb stands - the refusal is the operator's to re-take, its *cause*
# is this module's to name straight (`RS-171`).
SHM_SIDECAR = f"{STATE_FILE_NAME}-shm"
WAL_SIDECARS = (WAL_SIDECAR, SHM_SIDECAR)
SIDECARS = (JOURNAL_SIDECAR,) + WAL_SIDECARS
# The one journal mode a store may be read in: a WAL or memory store carries a
# sidecar a read could bring into existence.
JOURNAL_MODE_REQUIRED = "delete"
# SQLite records the journal mode in the file header's two version bytes, at
# offset 18: `1`/`1` is the rollback journal and `2`/`2` is WAL. The limb is read
# from those bytes because **opening** a WAL store - even `mode=ro` - creates its
# `-wal` and `-shm` files, and a check that creates nothing may not do that.
JOURNAL_HEADER_OFFSET = 18
LEGACY_JOURNAL_BYTE = 1
# The one table whose presence makes a stamped file a console store (`RG-08`).
CONSOLE_TABLE = "runs"
# The columns that make that table the console's own (`RG-17`): a run's identity
# and the phase record the store was built with. A one-statement forgery -
# `PRAGMA application_id=…; CREATE TABLE runs (tag TEXT)` - satisfies a name and
# not this set, and the confirmed dry run it reached wrote ten tables into it.
# `kind` is deliberately outside the set: `tests/test_web_server.drifted_schema_store`
# drops that one column to prove the read path answers a status line for a drifted
# store (`TS-5-01`), so the limb must leave that drift open.
CONSOLE_COLUMNS = ("created", "id", "paused", "phase", "phase_source", "request")

# The reasons one read-only probe refuses a root (`RG-08`), one per limb, named
# here so the two tiers that share the predicate can answer each in their own
# sentence rather than by a path or a SQLite message.
PROBE_ABSENT = "absent"
PROBE_SYMLINK = "symlink"
PROBE_NOT_A_FILE = "not-a-file"
PROBE_HOT_JOURNAL = "hot-journal"
PROBE_UNFINISHED_WAL = "unfinished-wal"
PROBE_STALE_WAL_INDEX = "stale-wal-index"
PROBE_JOURNAL_MODE = "journal-mode"
PROBE_NOT_A_DATABASE = "not-a-database"
PROBE_APPLICATION = "application-id"
PROBE_NO_SCHEMA = "no-schema"

#: One cause per sidecar name (`R-OG-4.9`, `RG-25`): a refusal names the file it
#: met. Before this tuple the three names collapsed into :data:`PROBE_HOT_JOURNAL`,
#: so a healthy `delete`-mode store carrying a residual 32 768-byte `-shm` was
#: refused as "carrying a hot journal" - a transaction it does not have.
SIDECAR_CAUSES = (
    (JOURNAL_SIDECAR, PROBE_HOT_JOURNAL),
    (WAL_SIDECAR, PROBE_UNFINISHED_WAL),
    (SHM_SIDECAR, PROBE_STALE_WAL_INDEX),
)
# Beyond the owner, in the POSIX permission sense the mode records.
GROUP_AND_OTHER_BITS = 0o077
# The gate waits no longer than the read tier before it calls a held store
# unmeasurable: 250 ms, the budget `reader.BUSY_TIMEOUT_MS` gives a read.
BUSY_TIMEOUT_SECONDS = 0.25
# SQLite's own words for "a writer holds this file"; nothing else is read as one.
LOCKED_WORDS = ("locked", "busy")

REFUSAL_ABSENT = "The console state is absent (UNMEASURED); refusing to serve it."
REFUSAL_UNSTAMPED = "The console state carries no console application id (UNMEASURED); refusing to serve it."
REFUSAL_HOT_JOURNAL = "The console state carries a hot journal (UNMEASURED); refusing to serve it."
REFUSAL_UNFINISHED_WAL = "The console state carries an abandoned write-ahead log (UNMEASURED); refusing to serve it."
REFUSAL_STALE_WAL_INDEX = "The console state carries a residual wal-index (UNMEASURED); refusing to serve it."
REFUSAL_NOT_A_STORE = "The console state cannot be read as a console store (UNMEASURED); refusing to serve it."
REFUSAL_LOCKED = "The console state is held by a writer (UNMEASURED); refusing to serve it."
REFUSAL_DEGRADED = (
    "The console state is not mode-restricted (DEGRADED); set "
    f"{DEGRADED_ENV}=1 to admit it on loopback."
)
REFUSAL_FLAG = f"{DEGRADED_ENV} admits the literal 1 only."
REFUSAL_VERBOSE = f"{VERBOSE_ENV} admits the literal 1 only."
REFUSAL_BIND = f"{BIND_ENV} admits the loopback authority only."

#: One gate sentence per :func:`probe_refusal` limb (`RG-20`): the two causes the
#: gate has always named keep their own words, and the shape limbs - a symlink, a
#: directory, a file that is not a database, a foreign journal mode, a missing
#: schema - answer the one sentence the read tier collapses four of them into.
PROBE_REFUSAL_REASONS = {
    PROBE_ABSENT: REFUSAL_ABSENT,
    PROBE_SYMLINK: REFUSAL_NOT_A_STORE,
    PROBE_NOT_A_FILE: REFUSAL_NOT_A_STORE,
    PROBE_HOT_JOURNAL: REFUSAL_HOT_JOURNAL,
    PROBE_UNFINISHED_WAL: REFUSAL_UNFINISHED_WAL,
    PROBE_STALE_WAL_INDEX: REFUSAL_STALE_WAL_INDEX,
    PROBE_JOURNAL_MODE: REFUSAL_NOT_A_STORE,
    PROBE_NOT_A_DATABASE: REFUSAL_NOT_A_STORE,
    PROBE_APPLICATION: REFUSAL_UNSTAMPED,
    PROBE_NO_SCHEMA: REFUSAL_NOT_A_STORE,
}


class GateError(WorkflowError):
    """A refusal the console prints as one `Error: ` line and exits 1 on."""


class StateLocked(Exception):
    """The state file could not be read because a writer held it.

    Raised by :func:`probe_refusal` and by :func:`application_id_of` so
    :func:`measure` can name the cause instead of reporting a held store as an
    unstamped one.
    """


class Gate:
    """The measured verdict for one root, with the facts it was drawn from.

    ``facts`` records the two modes as integers, so a caller or a test reads the
    measurement rather than the sentence. ``reason`` is a fixed literal: a
    refusal never carries a path, a mode string or an environment value.
    """

    def __init__(self, root, verdict, facts=None, reason=None):
        self.root = Path(root)
        self.verdict = verdict
        self.facts = dict(facts or {})
        self.reason = reason

    def __repr__(self):
        return f"Gate({self.verdict!r}, {self.facts!r})"


def mode_of(path):
    """The permission bits of ``path``; a seam, so a test can plant a mode.

    The plant is the only way this host produces an ``ENFORCED`` verdict: the
    mount here reports ``0777``/``0666`` and ignores ``chmod``, so a restrictive
    mode has to be planted to prove the branch that reads it.
    """

    return stat.S_IMODE(os.stat(path).st_mode)


def is_locked(error):
    """``True`` when ``error`` is SQLite's own "a writer holds this file" signal."""

    text = str(error).lower()
    return any(word in text for word in LOCKED_WORDS)


def sidecar_cause(root):
    """The ``PROBE_*`` reason a sidecar beside the state file gives, or ``None``.

    Three sidecars, three causes, each named for the file it met (`R-OG-4.9`,
    `RG-25`): an abandoned rollback journal, an abandoned write-ahead log, and a
    residual wal-index. A non-empty one of the three is still refused before the
    store is opened (`RG-16`): with only `-journal` covered, a stale 256-byte
    `-wal` beside a `delete`-mode store passed the header limb, the `mode=ro` open
    promoted the connection to WAL because of the leftover file, and SQLite wrote
    a 32 768-byte `-shm` - on every tier's refusal path.

    The wal-index's *cause* is derived state, not a transaction: it holds no frame
    and SQLite recreates it, so a root whose only sidecar is a `-shm` is named a
    residual wal-index and never a hot journal. Whether such a root is refused at
    all is `RD-147`'s opt-in limb (`RS-171`); this function only names it straight.
    An empty sidecar is what a clean writer leaves behind and cannot be rolled
    back; an unreadable one is measured as unfinished, because a refusal is the
    safe answer.
    """

    for name, cause in SIDECAR_CAUSES:
        sidecar = Path(root) / name
        try:
            if sidecar.is_file() and sidecar.stat().st_size > 0:
                return cause
        except OSError:
            return cause
    return None


def read_only_uri(state_file):
    """The one ``file:`` URI a read-only open uses, percent-encoded (`RG-09`).

    Built from `Path.as_uri`, so a `#` or a `?` in the root's own path stays an
    escape instead of becoming a fragment or a query. The unencoded form moved
    `?mode=ro` into the fragment, the open then defaulted to read-write-create,
    and a refusal path created a zero-byte file at the truncated prefix - in this
    module, in :mod:`orchestration.web.reader` and in :mod:`orchestration.bridge`.
    """

    return Path(os.path.abspath(state_file)).as_uri() + "?mode=ro"


def probe_refusal(root):
    """The reason ``root`` is not a console store, or ``None``; creates nothing.

    The one predicate the read tier, the write service and the gate share
    (`RG-08`, `RS-137`, `RG-20`): the root's own ``state.sqlite3`` must be present,
    a regular file and not a symlink; no non-empty sidecar may sit beside it
    (`-journal`, `-wal` or `-shm`, `RG-16`); and the file must open ``mode=ro`` as
    a database in ``delete`` journal mode, carrying the console's
    ``application_id`` **and** the console's ``runs`` columns (`RG-17`). The stamp
    alone was the first hole: an `application_id`-stamped file with no tables was
    accepted by the write service, and the dry run wrote ten tables into it. The
    table name alone was the second: a one-statement forgery carrying
    ``runs (tag TEXT)`` was accepted by both tiers and the same dry run wrote the
    schema into it.

    A refusal answers a :data:`PROBE_*` reason rather than a sentence, so each
    caller names the cause in its own vocabulary; a root a writer holds raises
    :class:`StateLocked` so the caller can answer that limb too.
    """

    root = Path(root)
    state_file = root / STATE_FILE_NAME
    if state_file.is_symlink():
        return PROBE_SYMLINK
    if not state_file.exists():
        return PROBE_ABSENT
    if not state_file.is_file():
        return PROBE_NOT_A_FILE
    cause = sidecar_cause(root)
    if cause is not None:
        return cause
    try:
        with open(state_file, "rb") as stream:
            stream.seek(JOURNAL_HEADER_OFFSET)
            version = stream.read(2)
    except OSError:
        return PROBE_NOT_A_DATABASE
    if len(version) == 2 and version != bytes((LEGACY_JOURNAL_BYTE, LEGACY_JOURNAL_BYTE)):
        return PROBE_JOURNAL_MODE
    try:
        connection = sqlite3.connect(
            read_only_uri(state_file), uri=True, timeout=BUSY_TIMEOUT_SECONDS
        )
    except sqlite3.OperationalError as exc:
        if is_locked(exc):
            raise StateLocked(str(exc)) from exc
        return PROBE_NOT_A_DATABASE
    except sqlite3.Error:
        return PROBE_NOT_A_DATABASE
    try:
        journal = connection.execute("PRAGMA journal_mode").fetchone()[0]
        if str(journal).lower() != JOURNAL_MODE_REQUIRED:
            return PROBE_JOURNAL_MODE
        if connection.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
            return PROBE_APPLICATION
        present = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
            (CONSOLE_TABLE,),
        ).fetchone()
        if present is None:
            return PROBE_NO_SCHEMA
        columns = {
            row[1]
            for row in connection.execute(f"PRAGMA table_info({CONSOLE_TABLE})")
        }
        if not set(CONSOLE_COLUMNS) <= columns:
            return PROBE_NO_SCHEMA
    except sqlite3.OperationalError as exc:
        if is_locked(exc):
            raise StateLocked(str(exc)) from exc
        return PROBE_NOT_A_DATABASE
    except sqlite3.Error:
        return PROBE_NOT_A_DATABASE
    finally:
        connection.close()
    return None


def application_id_of(state_file):
    """The state file's ``application_id``, read read-only; ``None`` if unreadable.

    The standalone read of the stamp: :func:`probe_refusal` reads it inside its own
    connection and :func:`measure` now applies that predicate, so this helper is
    what an item uses to prove the **encoded** URI reaches the named file
    (`RG-09`, `RG-22`). A read that fails because a writer holds the file raises
    :class:`StateLocked` rather than returning ``None``, so the cause is named.
    """

    try:
        connection = sqlite3.connect(
            read_only_uri(state_file),
            uri=True,
            timeout=BUSY_TIMEOUT_SECONDS,
        )
    except sqlite3.OperationalError as exc:
        if is_locked(exc):
            raise StateLocked(str(exc)) from exc
        return None
    except sqlite3.Error:
        return None
    try:
        return connection.execute("PRAGMA application_id").fetchone()[0]
    except sqlite3.OperationalError as exc:
        if is_locked(exc):
            raise StateLocked(str(exc)) from exc
        return None
    except sqlite3.Error:
        return None
    finally:
        connection.close()


def measure(root):
    """Measure ``root`` and return its :class:`Gate`. Never writes, never creates.

    The predicate comes first (`RG-20`), then the mode: a root the opener or the
    write service refuses is ``UNMEASURED`` here too, so the three tiers cannot
    answer one root differently and the opt-in cannot admit a store the other two
    refuse. What is left to measure on a root that passes is the mode pair, and
    that is the only thing that makes this tier stricter or looser than the two.
    """

    root = Path(root)
    state_file = root / STATE_FILE_NAME
    if not root.is_dir() or not state_file.is_file():
        return Gate(root, UNMEASURED, reason=REFUSAL_ABSENT)
    # A store a writer did not close is refused before its header is read, and a
    # store a writer still holds is refused rather than waited on.
    cause = sidecar_cause(root)
    if cause is not None:
        return Gate(root, UNMEASURED, reason=PROBE_REFUSAL_REASONS[cause])
    try:
        refusal = probe_refusal(root)
    except StateLocked:
        return Gate(root, UNMEASURED, reason=REFUSAL_LOCKED)
    if refusal is not None:
        return Gate(root, UNMEASURED, reason=PROBE_REFUSAL_REASONS[refusal])
    try:
        directory_mode = mode_of(root)
        file_mode = mode_of(state_file)
    except OSError:
        return Gate(root, UNMEASURED, reason=REFUSAL_ABSENT)
    facts = {"directory_mode": directory_mode, "file_mode": file_mode}
    restrictive = not (
        directory_mode & GROUP_AND_OTHER_BITS or file_mode & GROUP_AND_OTHER_BITS
    )
    return Gate(root, ENFORCED if restrictive else DEGRADED, facts=facts)


def admit(gate, allow_degraded):
    """Return ``True`` when the verdict may be served; raise :class:`GateError`.

    ``allow_degraded`` is the operator's opt-in, already parsed to a boolean by
    :func:`flag`. ``UNMEASURED`` is never admitted, with or without it.
    """

    if gate.verdict == ENFORCED:
        return True
    if gate.verdict == DEGRADED and allow_degraded:
        return True
    if gate.verdict == DEGRADED:
        raise GateError(REFUSAL_DEGRADED)
    raise GateError(gate.reason or REFUSAL_ABSENT)


def flag(environ, name, refusal):
    """Read one literal-``1`` flag. Absent means off; anything else is misuse."""

    value = environ.get(name)
    if value is None:
        return False
    if value != FLAG_VALUE:
        raise GateError(refusal)
    return True


def allow_degraded(environ=None):
    """The degraded-store opt-in, exactly as the ITSO admitted it."""

    return flag(os.environ if environ is None else environ, DEGRADED_ENV, REFUSAL_FLAG)


def verbose(environ=None):
    """The console's own DEBUG switch; stdout logs at INFO without it."""

    return flag(os.environ if environ is None else environ, VERBOSE_ENV, REFUSAL_VERBOSE)


def bind_address(environ=None):
    """The loopback authority, or a refusal naming no value.

    The variable can only *remove* the address: an unset or loopback value keeps
    the module literal, and any other value is refused before the socket exists,
    so a typosquatted bind can never be attempted.
    """

    environ = os.environ if environ is None else environ
    value = environ.get(BIND_ENV)
    if value is None:
        return HOST_ADDRESS
    if value != LOOPBACK_TEXT:
        raise GateError(REFUSAL_BIND)
    return HOST_ADDRESS
