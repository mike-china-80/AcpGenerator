"""The store gate: presence first, then the verdict, fail closed (`R-OG-4.9`).

The gate answers one question - may the read tier serve this console state? -
with three verdicts and no fourth:

``UNMEASURED``
    the root is absent, the state file is absent, or the file carries no console
    ``application_id``. Nothing is served; the caller refuses **before** it binds.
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
# Beyond the owner, in the POSIX permission sense the mode records.
GROUP_AND_OTHER_BITS = 0o077

REFUSAL_ABSENT = "The console state is absent (UNMEASURED); refusing to serve it."
REFUSAL_UNSTAMPED = "The console state carries no console application id (UNMEASURED); refusing to serve it."
REFUSAL_DEGRADED = (
    "The console state is not mode-restricted (DEGRADED); set "
    f"{DEGRADED_ENV}=1 to admit it on loopback."
)
REFUSAL_FLAG = f"{DEGRADED_ENV} admits the literal 1 only."
REFUSAL_VERBOSE = f"{VERBOSE_ENV} admits the literal 1 only."
REFUSAL_BIND = f"{BIND_ENV} admits the loopback authority only."


class GateError(WorkflowError):
    """A refusal the console prints as one `Error: ` line and exits 1 on."""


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


def application_id_of(state_file):
    """The state file's ``application_id``, read read-only; ``None`` if unreadable."""

    try:
        connection = sqlite3.connect(f"file:{Path(state_file).as_posix()}?mode=ro", uri=True)
    except sqlite3.Error:
        return None
    try:
        return connection.execute("PRAGMA application_id").fetchone()[0]
    except sqlite3.Error:
        return None
    finally:
        connection.close()


def measure(root):
    """Measure ``root`` and return its :class:`Gate`. Never writes, never creates."""

    root = Path(root)
    state_file = root / STATE_FILE_NAME
    if not root.is_dir() or not state_file.is_file():
        return Gate(root, UNMEASURED, reason=REFUSAL_ABSENT)
    # Presence before the verdict: an absent or unstamped file is measured as
    # absent, never as a permissive store that the opt-in could then admit.
    if application_id_of(state_file) != APPLICATION_ID:
        return Gate(root, UNMEASURED, reason=REFUSAL_UNSTAMPED)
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
