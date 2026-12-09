"""The console's module list: the authority names every file, and no file hides.

Part A section 4 carries the closed list of `orchestration/` modules - fifteen
delivered files plus the web surface's eight - and says that any deviation
between a generated file and that list is a defect. This module is that
predicate, in two directions so neither half passes vacuously:

* every path the authority names exists on disk **or** stands in :data:`PENDING`,
  which is the set of files the approved plan has declared and not yet landed;
* every `.py` file on disk under `orchestration/` is named by the authority, so a
  ninth module cannot appear without a clause admitting it;
* :data:`PENDING` and the disk are disjoint: the increment that lands a file
  removes it from this set in the same commit, so the set cannot rot into a list
  of names that exist.

Both limbs are proved fail-able against a **copy** of the text and of the tree:
a deleted line shortens the declared set, and an undeclared file reddens the
disk-to-list direction.
"""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import pins  # noqa: E402

AUTHORITY = REPO_ROOT / pins.LEGACY_AUTHORITY_PATH
ORCHESTRATION_ROOT = REPO_ROOT / "orchestration"

# A module path on a line of its own, inside a fenced block of the authority.
MODULE_LINE_RE = re.compile(r"^orchestration/[\w/]+\.py$", re.MULTILINE)

# The list the authority carries, measured: fifteen delivered modules and the
# web surface's nine - the last one `web/document.py`, landed with `S1-47` - so
# the count is asserted rather than implied.
DECLARED_COUNT = 24

# Declared by Part A section 4 and not yet landed. The increment that lands one
# removes it here in the same commit (`plan D-30`, `D-38`): `T2b-1` landed
# `pins.py`, `W1a` the read tier's three and `W1b` the server, `W1` of v2.4.0 the
# projection module, `W5` the host-side service and `W6` its client. The set is
# now **empty**, and it stays that way: a module the plan declares but does not
# land would have nowhere to be recorded.
PENDING = frozenset()

ORCHESTRATION_SKIP = ("__pycache__",)


def declared_modules(text):
    """The module paths the authority's own lines declare, as a set."""

    return set(MODULE_LINE_RE.findall(text))


def disk_modules(root, prefix=REPO_ROOT):
    """Every `.py` file under ``root``, repo-relative (or relative to ``prefix``)."""

    root = Path(root)
    found = set()
    for path in sorted(root.rglob("*.py")):
        if any(part in ORCHESTRATION_SKIP for part in path.parts):
            continue
        found.add(path.relative_to(prefix).as_posix())
    return found


class ModuleManifestTests(unittest.TestCase):
    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")
        self.declared = declared_modules(self.text)
        self.on_disk = disk_modules(ORCHESTRATION_ROOT)

    def test_the_authority_declares_the_whole_list(self):
        self.assertEqual(len(self.declared), DECLARED_COUNT, sorted(self.declared))
        self.assertIn("orchestration/pins.py", self.declared)
        self.assertIn("orchestration/web/server.py", self.declared)

    def test_every_declared_module_is_on_disk_or_declared_pending(self):
        absent = sorted(self.declared - self.on_disk - PENDING)
        self.assertEqual(absent, [], "a declared module is neither landed nor pending")

    def test_every_module_on_disk_is_declared(self):
        undeclared = sorted(self.on_disk - self.declared)
        self.assertEqual(undeclared, [], "a module exists that no clause admits")

    def test_the_pending_set_is_disjoint_from_the_disk(self):
        stale = sorted(PENDING & self.on_disk)
        self.assertEqual(stale, [], "a landed module is still listed as pending")

    def test_the_disk_set_is_non_empty_before_any_subset_claim(self):
        self.assertGreater(len(self.on_disk), 0)
        self.assertGreater(len(self.declared), 0)

    def test_a_deleted_line_reddens_the_count(self):
        planted = self.text.replace("orchestration/pins.py\n", "", 1)
        self.assertNotEqual(planted, self.text)
        self.assertEqual(len(declared_modules(planted)), DECLARED_COUNT - 1)

    def test_an_undeclared_file_reddens_the_disk_direction(self):
        with tempfile.TemporaryDirectory() as temporary:
            tree = Path(temporary) / "orchestration"
            shutil.copytree(ORCHESTRATION_ROOT, tree)
            (tree / "ninth_module.py").write_text("", encoding="utf-8")
            undeclared = disk_modules(tree, prefix=tree.parent) - self.declared
            self.assertIn("orchestration/ninth_module.py", undeclared)


if __name__ == "__main__":
    unittest.main()
