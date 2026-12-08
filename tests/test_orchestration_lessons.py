"""Planning starts from earlier findings (spec Part A 11.9, ``R-A-57``)."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestration import backends
from orchestration.state import Store

STEPS = ("plan", "plan-review", "implement", "review", "validate")


class LessonsTests(unittest.TestCase):
    def setUp(self):
        root = Path(tempfile.mkdtemp(prefix="lessons-"))
        self.addCleanup(shutil.rmtree, root, True)
        self.store = Store(root / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def create(self, request):
        return self.store.create("vibe", request, [(name, []) for name in STEPS], phase="dev")

    def finish_run(self, results):
        run_id = self.create("earlier")
        for name in STEPS:
            _step, attempt = self.store.claim(run_id)
            status, text = results.get(name, ("passed", f"{name} fine"))
            self.store.finish(run_id, attempt, status, text)
            if status == "failed":
                return

    def prompt(self, name):
        run_id = self.create("new")
        step = next(s for s in self.store.steps(run_id) if s["name"] == name)
        return backends.step_prompt(self.store, self.store.run(run_id), step)

    def test_planning_carries_what_another_run_was_refused_for(self):
        self.finish_run({"review": ("failed", "COUNT-MISMATCH in the release note")})
        for name in ("plan", "plan-review"):
            with self.subTest(step=name):
                text = self.prompt(name)
                self.assertIn("COUNT-MISMATCH", text)
                self.assertNotIn("review fine", text)
        self.assertNotIn("COUNT-MISMATCH", self.prompt("implement"))

    def test_remaining_increments_are_not_errors(self):
        self.finish_run({"validate": ("failed", 'Increments still to deliver: ["W2"]')})
        self.assertNotIn("Lessons from earlier reviews", self.prompt("plan"))

    def test_the_size_is_bounded(self):
        self.finish_run({"review": ("failed", "x" * (backends.LESSONS_LIMIT + 1))})
        self.assertNotIn("xxxx", self.prompt("plan"))


if __name__ == "__main__":
    unittest.main()
