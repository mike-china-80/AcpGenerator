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
# `S1-50`..`S1-56` (release v2.6.0, `W1a`), which amends `R-A-24`, `R-A-32`,
# `R-A-58`, `R-A-59` and `R-A-60`, mints `R-A-61` and `R-A-62` in a new section
# 11.10, and lands Part D's sections D.17 to D.23. The `S1-49` pin (4709 lines,
# `6bb59f0a…a60bf4`) precedes it, and every pin's verdict is owed at the blob it
# pins - no earlier verdict carries over to this one.
PINNED_COMMIT = "2bdbf77a309b1f7ff478b944612dc1209a41e7ac"
AUTHORITY_SHA256 = "9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116"
AUTHORITY_LINE_COUNT = 4993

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
