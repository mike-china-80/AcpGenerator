"""Plan coverage validation (`R-OG-81.1`, `R-OG-81.2`).

* a multi-increment prose-only plan with no ``acp-tasks`` block and no named
  shared serial file is rejected, with one ``Error:`` line;
* a plan whose block covers every increment passes;
* a plan that names a shared serial file passes;
* a block that leaves an increment uncovered is refused, naming the increment;
* a single-increment plan needs no declaration;
* the recorded plan of the v2.9.6 run (the failure this clause answers) is
  rejected, and the ``parse_tasks`` refusals are unchanged;
* the plan-review hook reports the ``Error:`` lines of the recorded plan.
"""

import json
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

from orchestration import __main__ as main_module  # noqa: E402
from orchestration import parallel  # noqa: E402


def plan_text(tasks):
    return "intro\n\n```acp-tasks\n" + json.dumps(tasks) + "\n```\n"


PROSE_ONLY_PLAN = """# Plan

## Increments

One developer writes at a time, commits and pushes each increment.

**L0. Spec and pins.**
- Write the clauses and re-pin in a separate commit.

**L1. Failing tests.**
- Fix the watchdog and record the baseline.

**L2. Ctrl+C.**
- One attempt, exit 130.
"""

COVERED_PLAN = """# Plan

## Scope, task order and ownership

```acp-tasks
[
  {"id": "T1", "depends_on": [], "files": ["area1/"]},
  {"id": "T2", "depends_on": ["T1"], "files": ["area2/"]}
]
```

### T1 — first increment

Does the first part.

### T2 — second increment

Does the second part.
"""

SHARED_FILE_PLAN = """# Plan

## Increments

**W1. Server.**
- Rework the server page.

**W2. Client.**
- Rework the client script.

Shared serial file: `orchestration/web/server.py` — W1 and W2 both own it, so
they run one after the other.
"""


class CoverageTests(unittest.TestCase):
    def test_a_multi_increment_prose_only_plan_is_rejected_with_one_error_line(self):
        tasks = parallel.parse_tasks(PROSE_ONLY_PLAN)
        self.assertEqual(tasks, [])
        errors = parallel.validate_plan_coverage(PROSE_ONLY_PLAN, tasks)
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith("Error:"))
        self.assertIn("L0", errors[0])
        self.assertIn("acp-tasks", errors[0])

    def test_a_plan_whose_block_covers_every_increment_passes(self):
        tasks = parallel.parse_tasks(COVERED_PLAN)
        self.assertEqual([task.id for task in tasks], ["T1", "T2"])
        self.assertEqual(parallel.validate_plan_coverage(COVERED_PLAN, tasks), [])

    def test_a_plan_naming_a_shared_serial_file_passes(self):
        tasks = parallel.parse_tasks(SHARED_FILE_PLAN)
        self.assertEqual(tasks, [])
        self.assertEqual(parallel.validate_plan_coverage(SHARED_FILE_PLAN, tasks), [])

    def test_a_block_that_leaves_an_increment_uncovered_is_refused_naming_it(self):
        text = COVERED_PLAN + "\n### T3 — a third increment never declared\n\nProse only.\n"
        tasks = parallel.parse_tasks(text)
        errors = parallel.validate_plan_coverage(text, tasks)
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith("Error:"))
        self.assertIn("T3", errors[0])

    def test_a_single_increment_plan_needs_no_declaration(self):
        text = "# Plan\n\n**L0. Spec and pins.**\n- Write the clauses.\n"
        self.assertEqual(parallel.validate_plan_coverage(text, []), [])

    def test_a_plan_without_increments_passes(self):
        self.assertEqual(parallel.validate_plan_coverage("# A plan\n\nNo increments here.\n", []), [])

    def test_a_negated_shared_file_mention_names_nothing(self):
        text = PROSE_ONLY_PLAN + "\nThis plan declares no shared file.\n"
        errors = parallel.validate_plan_coverage(text, [])
        self.assertEqual(len(errors), 1)


class RealPlanTests(unittest.TestCase):
    """The recorded plan of the v2.9.6 run is the failure `R-OG-81.2` answers."""

    def test_the_v996_prose_only_plan_is_rejected(self):
        path = REPO_ROOT / "docs" / "plans" / "run-86e31290bc59-plan.md"
        if not path.is_file():
            self.skipTest("the v2.9.6 run's plan file is not in this checkout")
        text = path.read_text(encoding="utf-8")
        tasks = parallel.parse_tasks(text)
        self.assertEqual(tasks, [])
        errors = parallel.validate_plan_coverage(text, tasks)
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith("Error:"))


class ParseRefusalTests(unittest.TestCase):
    """The `parse_tasks` refusals are unchanged (`R-OG-23.1`)."""

    def test_a_task_without_owned_files_is_refused(self):
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.parse_tasks(plan_text([{"id": "Lonely", "depends_on": []}]))
        self.assertEqual(
            str(raised.exception), "task Lonely owns no files; every task declares its files.")

    def test_an_unknown_dependency_is_refused(self):
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.parse_tasks(plan_text([{"id": "A", "depends_on": ["Z"], "files": ["a/"]}]))
        self.assertEqual(
            str(raised.exception), "task A depends on Z, which the plan does not declare.")

    def test_a_duplicate_identifier_is_refused(self):
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.parse_tasks(plan_text([
                {"id": "A", "files": ["a/"]}, {"id": "A", "files": ["b/"]},
            ]))
        self.assertEqual(str(raised.exception), "task A is declared twice.")

    def test_a_self_dependency_is_refused(self):
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.parse_tasks(plan_text([{"id": "A", "depends_on": ["A"], "files": ["a/"]}]))
        self.assertEqual(str(raised.exception), "task A depends on itself.")

    def test_two_blocks_are_refused(self):
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.parse_tasks(plan_text([{"id": "A", "files": ["a/"]}]) + plan_text([{"id": "B", "files": ["b/"]}])),
        self.assertEqual(
            str(raised.exception), "the plan declares its tasks in more than one acp-tasks block.")

    def test_a_cycle_is_refused_by_the_schedule(self):
        tasks = parallel.parse_tasks(plan_text([
            {"id": "A", "depends_on": ["B"], "files": ["a/"]},
            {"id": "B", "depends_on": ["A"], "files": ["b/"]},
        ]))
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.schedule(tasks)
        self.assertEqual(str(raised.exception), "task A is part of a dependency cycle.")

    def test_a_plan_without_a_block_declares_no_tasks(self):
        self.assertEqual(parallel.parse_tasks("# A plan with no tasks"), [])


class HookTests(unittest.TestCase):
    """The plan-review hook reports the `Error:` lines of the recorded plan."""

    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix="plan-gate-"))
        self.addCleanup(shutil.rmtree, self.work, True)
        self.plans = self.work / "docs" / "plans"
        self.plans.mkdir(parents=True)
        self.run = {"id": "abc123"}

    def record(self, text):
        (self.plans / "run-abc123-plan.md").write_text(text, encoding="utf-8")

    def test_a_prose_only_recorded_plan_reports_its_error_line(self):
        self.record(PROSE_ONLY_PLAN)
        errors = main_module.plan_coverage_errors(self.work, self.run)
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith("Error:"))

    def test_a_covered_recorded_plan_reports_no_error(self):
        self.record(COVERED_PLAN)
        self.assertEqual(main_module.plan_coverage_errors(self.work, self.run), [])

    def test_a_refused_block_keeps_its_parse_refusal_as_one_error_line(self):
        self.record(plan_text([{"id": "Lonely", "depends_on": []}]))
        errors = main_module.plan_coverage_errors(self.work, self.run)
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith("Error:"))
        self.assertIn("Lonely", errors[0])

    def test_a_missing_plan_file_reports_no_error(self):
        self.assertEqual(main_module.plan_coverage_errors(self.work, self.run), [])


if __name__ == "__main__":
    unittest.main()
