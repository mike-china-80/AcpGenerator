"""`R-OG-43.1`, `R-OG-43.4`: the interpreter floor, tested with faked versions.

The live assertion cannot be red on a host the suite cannot repair: below the floor it
skips and names the reservation (`RS-W1`, the Windows `.venv` loads SQLite 3.50.4), so the
suite stays green whoever runs it (`R-OG-45.4`).
"""

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO_ROOT), str(REPO_ROOT / "tests")]

from support import interpreter  # noqa: E402


class FloorTests(unittest.TestCase):
    def test_the_floor_is_the_specs(self):
        self.assertEqual(interpreter.PYTHON_FLOOR, (3, 14, 8))
        self.assertEqual(interpreter.SQLITE_FLOOR, (3, 54, 0))

    def test_an_interpreter_at_the_floor_has_no_shortfall(self):
        self.assertEqual(interpreter.interpreter_floor((3, 14, 8), (3, 54, 0)), [])
        self.assertEqual(interpreter.interpreter_floor((3, 14, 10), (3, 54, 1)), [])

    def test_below_the_floor_it_names_each_shortfall(self):
        """The plant: both old versions redden the function, each by name."""

        self.assertEqual(interpreter.interpreter_floor((3, 14, 7), (3, 54, 0)),
                         ["CPython 3.14.7 is below 3.14.8"])
        self.assertEqual(interpreter.interpreter_floor((3, 14, 10), (3, 50, 4)),
                         ["SQLite 3.50.4 is below 3.54.0"])
        self.assertEqual(len(interpreter.interpreter_floor((3, 13, 0), (3, 40, 0))), 2)

    def test_the_running_interpreter_meets_the_floor_or_the_reservation_is_named(self):
        python, sqlite, shortfalls = interpreter.measure()
        if shortfalls:
            self.skipTest("RS-W1: this interpreter is below the floor of R-OG-43 "
                          f"(CPython {python}, SQLite {sqlite}): " + "; ".join(shortfalls))
        self.assertEqual(shortfalls, [])


if __name__ == "__main__":
    unittest.main()
