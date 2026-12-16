"""The measured pins of the release authority, in one place (`R-OG-25`).

The release authority is the working specification pair `spec/orchestrator_gui.md`
(English) and `spec/orchestrator_gui.fr.md` (French mirror). It is named by
:data:`AUTHORITY_PATH` and :data:`MIRROR_PATH`, and :mod:`orchestration.delivery`
reads the release version from the first row of its version table only
(`R-OG-25.1`). The blob pin binds the **pair**: each file has its own
sha256 and line count, and a write to either one voids the verdict until the pair
is re-pinned (`R-OG-25.2`, `AGENTS.md`, "Specification custodianship and the blob
pin").

The formal text of the earlier release, :data:`LEGACY_AUTHORITY_PATH`
(`old_spec/acpgen_and_monitor.spec`), is no longer the version authority and its
blob is no longer pinned (`S1-57`). It is still read as text: the masked key set of
`R-A-03` is derived from it (:mod:`orchestration.transcripts`), and the security
heading set is checked against it. Its security clause set therefore keeps the
review owed at the pair's blob, not at its own.

A pin is a measurement, not a verdict: :func:`verdict` says only whether a file on
disk still hashes and measures to its pin. It never says the text is adequate -
that is the specification gate's reading and, for the security clause set, the
ITSO's, and neither carries over from a previous blob.

The pin moves in its own commit, after the write it pins: a commit cannot carry
its own digest.
"""

import hashlib
from pathlib import Path

# The release authority and its mirror (`R-OG-25.1`, `R-OG-25.2`).
AUTHORITY_PATH = Path("spec") / "orchestrator_gui.md"
MIRROR_PATH = Path("spec") / "orchestrator_gui.fr.md"
# The formal text the security and key-set checks still read (`S1-57`).
LEGACY_AUTHORITY_PATH = Path("old_spec") / "acpgen_and_monitor.spec"

# The commit that carries the pinned pair (the v2.9.3 sections 59 to 65 and R-OG-58.6).
PINNED_COMMIT = "d83401c6761c48534b0ef6a3dc779b409cc0c204"
#: The pins of the pair, keyed by the file name: ``(sha256, line count)``.
PINS = {
    "orchestrator_gui.md": (
        "aff7b6e7f81fecd3693b1ca1d2fe6a47888288867308ad70e882dff38b7d41e4",
        2055,
    ),
    "orchestrator_gui.fr.md": (
        "190be8939f944f8cb39353d1f99ad38338967834dbc798eb223796016dbf4010",
        2083,
    ),
}
PINNED = "pinned"
MOVED = "moved"


def measure(path=None):
    """``{"sha256", "lines"}`` for ``path`` (default :data:`AUTHORITY_PATH`), or ``None``s."""

    authority = Path(path) if path is not None else Path(AUTHORITY_PATH)
    try:
        data = authority.read_bytes()
    except OSError:
        return {"sha256": None, "lines": None}
    return {"sha256": hashlib.sha256(data).hexdigest(), "lines": len(data.decode("utf-8").splitlines())}


def verdict(path=None):
    """``PINNED`` when ``path`` still measures to its own pin, else ``MOVED``.

    A file outside :data:`PINS` has no pin and is always ``MOVED``.
    """

    target = Path(path) if path is not None else Path(AUTHORITY_PATH)
    pin = PINS.get(target.name)
    if pin is None:
        return MOVED
    measured = measure(target)
    if measured["sha256"] == pin[0] and measured["lines"] == pin[1]:
        return PINNED
    return MOVED


def pair_verdict(root):
    """``PINNED`` only when both files of the pair under ``root`` measure to their pins."""

    root = Path(root)
    checks = (verdict(root / AUTHORITY_PATH), verdict(root / MIRROR_PATH))
    return PINNED if all(state == PINNED for state in checks) else MOVED
