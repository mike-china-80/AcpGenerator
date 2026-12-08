"""The measured pins of the release authority, in one place (`Part B §20.1 V4`).

The authority is named by **one** path literal in this tree, :data:`AUTHORITY_PATH`:
:mod:`orchestration.delivery` aliases it and :mod:`orchestration.transcripts` folds
its own copy into it, so the served tier and the writer read the same string. A
second literal under ``orchestration/`` is what ``V4`` forbids, and
``tests/test_spec_blob_pin.py`` reads the three pin constants from here rather
than typing them again.

A pin is a measurement, not a verdict: :func:`verdict` says only whether the file
on disk still hashes and measures to the pinned blob. It never says the text is
adequate - that is the specification gate's reading and, for the security clause
set, the ITSO's, and neither carries over from a previous blob.

The pin moves in its own commit, after the write it pins: a commit cannot carry
its own digest.
"""

import hashlib
from pathlib import Path

# The one authority-path literal (`D-33`, `Part B §20.1 V4`).
AUTHORITY_PATH = Path("old_spec") / "acpgen_and_monitor.spec"

# The blob the specification gate and the ITSO review are owed at: the write of
# `S1-31` (delivery merge source, release v2.3.1).
PINNED_COMMIT = "b2ff11c3430e912f8170b996f569bfa671642320"
AUTHORITY_SHA256 = "e54677c7930331dc857c5a8f2f67cb4231ea1f45bb3bec03d6f4057e22de84be"
AUTHORITY_LINE_COUNT = 4563

PINNED = "pinned"
MOVED = "moved"


def measure(path=None):
    """``{"sha256", "lines"}`` for ``path``, or the same shape with ``None``s."""

    authority = Path(path) if path is not None else Path(AUTHORITY_PATH)
    try:
        data = authority.read_bytes()
    except OSError:
        return {"sha256": None, "lines": None}
    return {"sha256": hashlib.sha256(data).hexdigest(), "lines": len(data.decode("utf-8").splitlines())}


def verdict(path=None):
    """``PINNED`` when the file still measures to the pin, else ``MOVED``."""

    measured = measure(path)
    if (
        measured["sha256"] == AUTHORITY_SHA256
        and measured["lines"] == AUTHORITY_LINE_COUNT
    ):
        return PINNED
    return MOVED
