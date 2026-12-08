"""The console writes the run plan file (spec Part A section 11.6, ``R-A-54``).

Real ``git`` in a temporary directory: no remote, no network, no credential.
"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestration import delivery

RUN = {"id": "abc123", "phase": "dev", "request": "Implement W2 to W8."}
MESSAGE = '## Increments\n\n- W2: status page\n\nOUTCOME: {"ok": true, "summary": "short"}\n'
PLAN = "docs/plans/run-abc123-plan.md"


class PlanFileTests(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix="plan-file-"))
        self.addCleanup(shutil.rmtree, self.work, True)
        self.git("init", "-b", "task/plan")
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid"),
                           ("commit.gpgsign", "false")):
            self.git("config", key, value)
        self.git("commit", "--allow-empty", "-m", "base")

    def git(self, *args):
        return delivery.default_git(self.work, *args).stdout.strip()

    def record(self, step="plan", message=MESSAGE):
        return delivery.record_plan(self.work, RUN, step, "passed", message, log=lambda _: None)

    def read(self):
        return (self.work / PLAN).read_text(encoding="utf-8")

    def test_each_plan_step_writes_the_request_and_the_plan(self):
        for step in ("plan", "plan-review"):
            with self.subTest(step=step):
                self.record(step)
                text = self.read()
                self.assertIn(RUN["request"], text)
                self.assertIn("- W2: status page", text)
                self.assertIn(f"`{step}`", text)
                self.assertNotIn("OUTCOME:", text)

    def test_only_the_plan_is_committed(self):
        (self.work / "unrelated").write_text("x", encoding="utf-8")
        self.git("add", "unrelated")
        self.record()
        self.assertEqual(self.git("show", "--name-only", "--format=", "HEAD"), PLAN)
        self.assertEqual(self.git("status", "--porcelain"), "A  unrelated")

    def test_no_commit_outside_a_task_branch(self):
        self.git("checkout", "-b", "trunk")
        before = self.git("rev-parse", "HEAD")
        self.record()
        self.assertTrue((self.work / PLAN).is_file())
        self.assertEqual(self.git("rev-parse", "HEAD"), before)

    def test_an_empty_message_writes_nothing(self):
        self.assertIsNone(self.record(message='OUTCOME: {"ok": false, "summary": "x"}'))
        self.assertFalse((self.work / PLAN).exists())


if __name__ == "__main__":
    unittest.main()
