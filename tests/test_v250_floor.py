"""The release's suite floor, measured where it can redden (`RD-291`).

``tests/test_suite_size.py`` carries ``MIN_TESTS = 55``, a floor fixed at ``L0``.
It would let a commit delete sixteen hundred tests and stay green. This module is
the release's own floor: the gate interpreter collected **1723** tests at
`762b96e` (3.14.10, `Ran 1723 ... OK`), **1802** at the `I2a`/`I2b` landing
(`Ran 1802 ... OK`), **1834** at `I3` (`Ran 1834 ... OK`), **1918** at the
landing that closes `I1`, `I4a`, `I4b`, `I5` and `I6`, 1930 at the landing that
closes the second review's five blocking findings - with the twelve tests those
closures add - **1941** at the landing that closes the four increments' own
finding rows (`VF-1`…`VF-6`: eleven tests), **1953** at the landing that
closes the review's four returned defects (`RV-1`…`RV-4`: twelve tests),
**1955** at the landing that closes the second review's two carrier defects
(`RV-5`, `RV-6`: two tests) and **1959** at the landing that closes the second
validation's three carrier defects (`RV-7`, `RV-9`, `RV-8`: four tests - the
floor's two declarations read back, the anchor a document cites, and the two
plants), and this landing raises that figure with each
increment.

Two readings, kept apart on purpose (`L8`):

* the **gate reading** is what the runner reports - `Ran N` on the 3.14.10
  interpreter. It is recorded in the note, never re-derived here;
* the **census** below counts the test methods the tree carries by scanning the
  files, so it needs no import and no second discovery. It reads `def test_`
  definitions on disk: **1723** at `762b96e`, **1834** at `c41d77c`, **1918** at
  the previous landing, **1930** at the second review's landing, **1941** at the
  landing that closed `VF-1`…`VF-6`, **1953** at the landing that closed
  `RV-1`…`RV-4`, **1955** at the landing that closed `RV-5` and `RV-6` and
  **1959** at this release's last landing
  - the same
  numbers the runner reports at those commits (`RF-8` corrected the earlier note
  that claimed a 1726/1723 gap which did not exist). A deleted test reddens it; a
  test the loader cannot import is counted here and not by the runner, and the
  gate row says which interpreter it was measured on.

The census interpreter is not a verdict (`RD-293`): `/usr/bin/python3` 3.11.16
collects fewer modules (the `ruamel` peers are absent), so a floor asserted there
would measure the environment. The floor is asserted on the gate interpreter only
and skipped elsewhere with its named reason, and the skip is recorded.
"""

import ast
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.contracts as contracts  # noqa: E402

#: The interpreter the gate is measured with, as its `major.minor` string.
GATE_INTERPRETER = "3.14"

#: The floor itself, declared in one place (`tests/support/contracts.py`).
FLOOR = contracts.SUITE_FLOOR

#: The floor of the tree as it is now (the Oracle generator's tests are deleted).
LIVE_FLOOR = contracts.LIVE_SUITE_FLOOR


def scan_test_methods(directory):
    """``(count, files)``: every ``def test_*`` a ``test_*.py`` under ``directory`` carries."""

    total = 0
    files = []
    for path in sorted(Path(directory).glob("test_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:  # pragma: no cover - a broken module reddens elsewhere
            continue
        found = sum(
            1
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        )
        total += found
        files.append((path.name, found))
    return total, files


class SuiteFloorTests(unittest.TestCase):
    """The tree carries at least the release's floor of tests."""

    def setUp(self):
        self.total, self.files = scan_test_methods(TESTS_DIR)

    def test_the_floor_is_the_release_figure(self):
        self.assertEqual(FLOOR, 1959, "the floor is the release's own count")

    def test_the_tree_carries_at_least_the_floor(self):
        if sys.version_info[:2] < tuple(int(part) for part in GATE_INTERPRETER.split(".")):
            self.skipTest(
                f"census interpreter {sys.version.split()[0]}: the floor is asserted "
                f"on {GATE_INTERPRETER} only (BLK-GATE-CENSUS)"
            )
        self.assertTrue(self.files, "the scan's file set must be non-empty first")
        self.assertGreaterEqual(
            self.total,
            LIVE_FLOOR,
            f"the tests tree carries {self.total} test methods, below the floor {LIVE_FLOOR}",
        )

    def test_a_deleted_test_lowers_the_census(self):
        # The paired control: the same scan over a copy with one test removed
        # reads one fewer, so the floor above is not a number compared with itself.
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / "tests"
            copy.mkdir()
            (copy / "test_plant.py").write_text(
                "import unittest\n\n\nclass T(unittest.TestCase):\n"
                "    def test_one(self):\n        pass\n\n"
                "    def test_two(self):\n        pass\n",
                encoding="utf-8",
            )
            before, _ = scan_test_methods(copy)
            (copy / "test_plant.py").write_text(
                "import unittest\n\n\nclass T(unittest.TestCase):\n"
                "    def test_one(self):\n        pass\n",
                encoding="utf-8",
            )
            after, _ = scan_test_methods(copy)
        self.assertEqual(before, 2, "the planted module carries two tests")
        self.assertEqual(after, 1, "removing one lowers the census by one")
