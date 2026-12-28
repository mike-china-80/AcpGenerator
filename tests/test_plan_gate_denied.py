"""R-OG-90: the plan gate refuses a task that owns a file the console never merges.

Red on v2.9.7: ``validate_plan_coverage`` accepted a block whose task owned
``orchestration/pins.py`` and the merge then refused it 17 times.
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orchestration import __main__ as main_module  # noqa: E402
from orchestration import parallel  # noqa: E402


def plan_text(tasks):
    return "## Plan\n\n```acp-tasks\n" + json.dumps(tasks) + "\n```\n"


BAD = [
    {"id": "S0-spec", "depends_on": [], "files": ["spec/a.md", "orchestration/pins.py"]},
    {"id": "T1", "depends_on": ["S0-spec"], "files": ["tests/test_a.py"]},
]
GOOD = [
    {"id": "S0-spec", "depends_on": [], "files": ["spec/a.md", "docs/tasks/S0.md"]},
    {"id": "T1", "depends_on": ["S0-spec"], "files": ["tests/test_a.py"]},
]


class PlanGateDeniedTests(unittest.TestCase):
    def errors(self, tasks):
        text = plan_text(tasks)
        return parallel.validate_plan_coverage(text, parallel.parse_tasks(text))

    def test_pins_py_is_refused_by_task_and_file(self):
        errors = self.errors(BAD)
        self.assertEqual(len(errors), 1)
        self.assertIn("S0-spec", errors[0])
        self.assertIn("orchestration/pins.py", errors[0])
        self.assertTrue(errors[0].startswith("Error:"))

    def test_every_denied_prefix_is_refused(self):
        for path in ("AGENTS.md", "agents/dev.md", ".claude/x", ".acp-orchestrator/s", "orchestration/web/server.py",
                     ".github/workflows/ci.yml", "./orchestration/pins.py", "orchestration\\pins.py"):
            tasks = [{"id": "T", "depends_on": [], "files": [path]}]
            errors = self.errors(tasks)
            self.assertEqual(len(errors), 1, path)
            self.assertIn(path, errors[0])

    def test_a_plan_without_a_denied_file_is_accepted(self):
        self.assertEqual(self.errors(GOOD), [])

    def test_the_gate_and_the_merge_use_one_function(self):
        import inspect
        from orchestration import implementation

        self.assertIn("denied_paths", inspect.getsource(parallel.unmerged_file_errors))
        self.assertIn("parallel.denied_paths", inspect.getsource(implementation))

    def test_the_recorded_plan_is_refused_before_approval(self):
        root = Path(tempfile.mkdtemp(prefix="gate-"))
        self.addCleanup(shutil.rmtree, root, True)
        (root / "docs" / "plans").mkdir(parents=True)
        (root / "docs" / "plans" / "run-abc-plan.md").write_text(plan_text(BAD), encoding="utf-8")
        errors = main_module.plan_coverage_errors(root, {"id": "abc"})
        self.assertEqual(len(errors), 1)
        self.assertIn("S0-spec", errors[0])
        self.assertIn("orchestration/pins.py", errors[0])


if __name__ == "__main__":
    unittest.main()
