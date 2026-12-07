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

# The blob the specification gate and the ITSO review are owed at. Measured on
# the committed text of `T2a-1` (`2621e1b`), the write that admits the console's
# web surface and its two declared listeners (Part A section 22).
PINNED_COMMIT = "2621e1b805d72fe214923f2c420c85682e8b3897"
AUTHORITY_SHA256 = "47d2e0b888b9802a8f5ad92b5660b6b8bb23bb34443614c22ae08aced04df323"
AUTHORITY_LINE_COUNT = 3964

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
