"""R-OG-95: one literal example of the acp-tasks block, in every place a model is told to write it.

Red-first (P2-tests): ``parallel.TASKS_BLOCK_EXAMPLE`` does not exist before the
implement turn of v2.9.10. Run 804a21a90a58 item 1 (L12): run e3e23116f488 failed
plan-review 24 times because no model ever saw an example of the block.
"""

import re
import shutil
import tempfile
import unittest
from pathlib import Path

from orchestration import backends, parallel
from orchestration.state import Store

ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"```acp-tasks[ \t]*\n.*?\n```", re.S)


def example():
    return getattr(parallel, "TASKS_BLOCK_EXAMPLE", None)


def places():
    """Every place a model is told to write the block, as ``(label, text)``."""

    return {
        "plan prompt": backends.STEP_TASKS["plan"],
        "plan-review prompt": backends.STEP_TASKS["plan-review"],
        "agents/developer.md": (ROOT / "agents" / "developer.md").read_text(encoding="utf-8"),
        "agents/team_lead.md": (ROOT / "agents" / "team_lead.md").read_text(encoding="utf-8"),
    }


class TheSharedConstant(unittest.TestCase):
    def test_the_constant_exists_and_is_one_fenced_block(self):
        text = example()
        self.assertIsInstance(text, str, "parallel.TASKS_BLOCK_EXAMPLE is the one shared example")
        self.assertEqual(len(FENCE.findall(text)), 1, text)
        self.assertTrue(text.strip().startswith("```acp-tasks"))

    def test_the_example_parses_into_two_tasks_with_id_depends_on_and_files(self):
        tasks = parallel.parse_tasks(example() or "")
        self.assertEqual(len(tasks), 2)
        self.assertTrue(all(task.id and task.files for task in tasks))
        self.assertEqual(tasks[1].depends_on, (tasks[0].id,), "the second task depends on the first")

    def test_the_example_is_a_bare_list_not_the_wrapper(self):
        body = FENCE.search(example() or "").group(0).split("\n", 1)[1].rsplit("\n```", 1)[0]
        self.assertTrue(body.lstrip().startswith("["), body)


class EveryPlaceCarriesIt(unittest.TestCase):
    def test_each_place_a_model_reads_contains_the_example_verbatim(self):
        text = (example() or "").strip()
        self.assertTrue(text, "no example to look for")
        for label, found in places().items():
            with self.subTest(label):
                self.assertIn(text, found, f"{label} lacks the literal acp-tasks example")

    def test_the_spec_shows_the_same_block_in_both_languages(self):
        text = (example() or "").strip()
        self.assertTrue(text)
        for name in ("orchestrator_gui.md", "orchestrator_gui.fr.md"):
            with self.subTest(name):
                spec = (ROOT / "spec" / name).read_text(encoding="utf-8")
                self.assertIn(text, spec, f"spec/{name} must carry the example of R-OG-95")
                self.assertIn("R-OG-95", spec)

    def test_the_spec_block_parses_too(self):
        """The expectation comes from the spec, not from the constant under test."""

        spec = (ROOT / "spec" / "orchestrator_gui.md").read_text(encoding="utf-8")
        blocks = FENCE.findall(spec)
        self.assertTrue(blocks, "the spec shows no acp-tasks block")
        self.assertTrue(any(parallel.parse_tasks(block) for block in blocks))


class WhatTheParserAccepts(unittest.TestCase):
    def wrap(self, body):
        return f"```acp-tasks\n{body}\n```"

    TASK = '{"id": "T1", "depends_on": [], "files": ["a.py"]}'

    def test_a_bare_list_and_the_tasks_wrapper_are_the_same_plan(self):
        bare = parallel.parse_tasks(self.wrap(f"[{self.TASK}]"))
        wrapped = parallel.parse_tasks(self.wrap('{"tasks": [' + self.TASK + "]}"))
        self.assertEqual(bare, wrapped)

    def test_the_wrapper_with_another_key_is_refused_naming_both_shapes(self):
        with self.assertRaises(parallel.PlanError) as caught:
            parallel.parse_tasks(self.wrap('{"tasks": [' + self.TASK + '], "x": 1}'))
        message = str(caught.exception)
        self.assertIn("bare", message)
        self.assertIn('{"tasks"', message)

    def test_an_empty_list_is_refused(self):
        for body in ("[]", '{"tasks": []}'):
            with self.subTest(body), self.assertRaises(parallel.PlanError):
                parallel.parse_tasks(self.wrap(body))


class TheRetryCarriesTheExactRefusal(unittest.TestCase):
    def test_the_next_attempt_prompt_quotes_the_parser_refusal(self):
        root = Path(tempfile.mkdtemp(prefix="acp-example-"))
        self.addCleanup(shutil.rmtree, root, True)
        store = Store(root / ".acp-orchestrator")
        self.addCleanup(store.close)
        run_id = store.create("vibe", "a request", [("plan-review", [])], phase="dev")
        refusal = "Error: the acp-tasks block must be a non-empty JSON list of task objects"
        claimed = store.claim(run_id)
        store.finish(run_id, claimed[1], "failed", refusal)
        run = store.run(run_id)
        step = next(s for s in store.steps(run_id) if s["name"] == "plan-review")
        prompt = backends.step_prompt(store, run, step)
        self.assertIn(refusal, prompt)


if __name__ == "__main__":
    unittest.main()
