"""A declared task states the OUTCOME format and survives a missing structured result.

Regression: a developer that did the work but ended with a free-text OUTCOME line made the
step fail 17 times in a row (`did not return a structured result.`). The prompt now carries the
exact JSON line with an example, and a turn that fails only on that point is accepted when the
task worktree holds work (the commit, merge and gates that follow still decide).
"""

import importlib
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import implementation, parallel  # noqa: E402

repo = importlib.import_module("test_implement_parallel_repo")
Scratch, plan_with = repo.Scratch, repo.plan_with

NO_RESULT = "Mistral did not return a structured result."


class OutcomeFormatTests(unittest.TestCase):
    def test_prompts_state_the_json_outcome_line_with_an_example(self):
        task = parallel.parse_tasks(plan_with([{"id": "A", "files": ["a.txt"]}]))[0]
        for prompt in (implementation._developer_prompt(task, "task/v1"),
                       implementation._conflict_prompt(task, "b", ["x"])):
            self.assertIn('OUTCOME: {"ok": true, "summary": "', prompt)
            self.assertIn("Example:", prompt)

    def run_one(self, behaviour):
        scratch = Scratch(self, [{"id": "A", "files": ["a.txt"]}])
        run = dict(scratch.store.run(scratch.run_id))
        tasks = parallel.parse_tasks(plan_with([{"id": "A", "files": ["a.txt"]}]))

        def turn(path, task, prompt):
            return behaviour(path)

        status, result = implementation.run_implementation(
            scratch.store, scratch.workspace, run, tasks, 1, turn, lambda p: (True, ""),
            log=lambda text: None, agent_kind="claude")
        return scratch, status, result

    def test_free_text_outcome_with_work_is_accepted(self):
        def behaviour(path):
            (path / "a.txt").write_text("done\n", encoding="utf-8")
            return False, NO_RESULT

        scratch, status, result = self.run_one(behaviour)
        self.assertEqual(status, "passed", result)
        self.assertEqual(scratch.store.tasks(scratch.run_id)[0]["agent"], "claude")

    def test_missing_outcome_without_work_still_fails(self):
        scratch, status, result = self.run_one(lambda path: (False, NO_RESULT))
        self.assertEqual(status, "failed")

    def test_other_failures_with_work_still_fail(self):
        def behaviour(path):
            (path / "a.txt").write_text("done\n", encoding="utf-8")
            return False, "Claude was cut off."

        scratch, status, result = self.run_one(behaviour)
        self.assertEqual(status, "failed")


if __name__ == "__main__":
    unittest.main()
