"""Forced continuation in dev (spec Part A 11.8, ``R-A-56``)."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestration import __main__ as main_module
from orchestration import delivery

LEFT = main_module.REMAINING_PREFIX + '["W2"]\nrest'


class History:
    def __init__(self, *attempts):
        self.attempts = [{"status": status, "result": result} for status, result in attempts]

    def history(self, run_id, name):
        return self.attempts


def decide(history, phase="dev", name="review", result="finding"):
    run = {"id": "r1", "phase": phase}
    return main_module.dev_acceptance(history, run, name, "failed", result)[0]


class DevForceTests(unittest.TestCase):
    TWO = (("failed", "a"), ("failed", "b"), ("running", ""))

    def test_the_third_refusal_in_a_row_is_accepted_in_dev_only(self):
        for name in ("review", "validate"):
            self.assertEqual(decide(History(*self.TWO), name=name), "passed")
        self.assertEqual(decide(History(("failed", "a"), ("running", ""))), "failed")
        self.assertEqual(decide(History(*self.TWO), phase="prod"), "failed")
        self.assertEqual(decide(History(*self.TWO), name="implement"), "failed")

    def test_a_pass_restarts_the_count(self):
        history = History(("failed", "a"), ("failed", "b"), ("passed", "ok"), ("failed", "c"))
        self.assertEqual(decide(history), "failed")

    def test_remaining_increments_are_never_accepted_away(self):
        self.assertEqual(decide(History(*self.TWO), name="validate", result=LEFT), "failed")
        history = History(("failed", LEFT), ("failed", LEFT))
        self.assertEqual(decide(history, name="validate"), "failed")

    def test_the_findings_are_recorded(self):
        root = Path(tempfile.mkdtemp(prefix="dev-force-"))
        self.addCleanup(shutil.rmtree, root, True)
        delivery.record_reservation(
            root, {"id": "r1"}, "review", "RG-61 count is wrong", log=lambda _: None)
        text = (root / "docs" / "tasks" / "run-r1-decisions.md").read_text(encoding="utf-8")
        self.assertIn("RG-61 count is wrong", text)


if __name__ == "__main__":
    unittest.main()
