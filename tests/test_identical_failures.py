"""R-OG-95 / L3: a step that fails three times with the same text stops, quoting it.

Red-first (P2-tests). Run e3e23116f488 retried plan-review 24 times with one
refusal. Item 1 of run 804a21a90a58: the retry loop of ``run_steps`` counts
identical failures (paths and timestamps stripped) and stops at 3, independent
of ``--max-retries``; a different text resets the count.
"""

import contextlib
import io
import shutil
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import orchestration.__main__ as main_module
from orchestration.state import Store

REFUSAL = ('Error: the acp-tasks block must be a non-empty JSON list of task objects '
           '(a bare [ ... ], or {"tasks": [ ... ]} with no other key).')
STOP = "stopped after 3 identical failures"


def drive(test, results, *, max_retries=50, step="plan-review"):
    """Run the loop with a stub step whose n-th call fails with ``results[n]`` (the last repeats).

    Returns ``(exit code, output, number of calls)``.
    """

    root = Path(tempfile.mkdtemp(prefix="acp-identical-"))
    test.addCleanup(shutil.rmtree, root, True)
    (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    store = Store(root / ".acp-orchestrator")
    test.addCleanup(store.close)
    run_id = store.create("vibe", "a request", [(step, [])], phase="dev")
    args = types.SimpleNamespace(
        run=run_id, action="start", max_retries=max_retries,
        acknowledge_uncertain=False, no_deliver=True, stdin=False, max_limit_wait=0)
    calls = []

    def stub(store, workspace, run, step, attempt_id, operator_answers=None):
        calls.append(attempt_id)
        return "failed", results[min(len(calls) - 1, len(results) - 1)], []

    out = io.StringIO()
    with mock.patch.object(main_module, "execute_step", stub), contextlib.redirect_stdout(out):
        code = main_module.run_steps(store, root, args)
    return code, out.getvalue(), len(calls)


class IdenticalFailureStop(unittest.TestCase):
    def test_a_model_that_keeps_the_wrong_shape_is_stopped_at_three_not_twenty_four(self):
        code, out, calls = drive(self, [REFUSAL])
        self.assertEqual(code, 1)
        self.assertEqual(calls, 3, out)
        self.assertIn(STOP, out)
        self.assertEqual(out.count(REFUSAL), 4, "three attempt lines and the one stop line quote it")

    def test_the_stop_quotes_the_result(self):
        _code, out, _calls = drive(self, [REFUSAL])
        stop_line = next(line for line in out.splitlines() if STOP in line)
        self.assertIn(REFUSAL, stop_line)

    def test_the_stop_does_not_depend_on_the_retry_budget(self):
        for budget in (3, 10, 50):
            with self.subTest(budget=budget):
                self.assertEqual(drive(self, [REFUSAL], max_retries=budget)[2], 3)

    def test_a_smaller_budget_still_wins(self):
        code, out, calls = drive(self, [REFUSAL], max_retries=1)
        self.assertEqual((code, calls), (1, 2))
        self.assertNotIn(STOP, out)

    def test_paths_and_timestamps_do_not_make_two_failures_different(self):
        results = [f"{REFUSAL} See /tmp/run-{n}/plan.md at 2026-01-0{n}T10:0{n}:00Z" for n in (1, 2, 3, 4, 5)]
        code, out, calls = drive(self, results)
        self.assertEqual((code, calls), (1, 3), out)
        self.assertIn(STOP, out)


class ADifferentFailureResetsTheCount(unittest.TestCase):
    def test_alternating_texts_never_reach_three_in_a_row(self):
        results = ["first failure", "first failure", "second failure", "first failure", "first failure",
                   "second failure", "second failure", "third failure"]
        code, out, calls = drive(self, results, max_retries=7)
        self.assertEqual(code, 1)
        self.assertEqual(calls, 8, "the budget ends it, not the identical-failure rule")
        self.assertNotIn(STOP, out)

    def test_two_then_a_change_then_three_stops_on_the_second_run_of_three(self):
        results = ["A", "A", "B", "B", "B"]
        code, out, calls = drive(self, results)
        self.assertEqual((code, calls), (1, 5), out)
        stop_line = next(line for line in out.splitlines() if STOP in line)
        self.assertIn("B", stop_line)


class AConsoleRefusalIsComparedOnItsOwnLines(unittest.TestCase):
    def test_reworded_prose_under_the_same_refusal_still_stops_at_three(self):
        results = [f"{REFUSAL}\nThe reviewer says it differently, take {n}." for n in range(1, 9)]
        code, out, calls = drive(self, results)
        self.assertEqual((code, calls), (1, 3), out)
        self.assertIn(STOP, out)


class TheCountIsPerStep(unittest.TestCase):
    def test_a_fix_loop_through_a_passing_implement_still_stops_at_three(self):
        root = Path(tempfile.mkdtemp(prefix="acp-identical-"))
        self.addCleanup(shutil.rmtree, root, True)
        (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
        store = Store(root / ".acp-orchestrator")
        self.addCleanup(store.close)
        run_id = store.create("vibe", "a request", [("implement", []), ("review", [])], phase="prod")
        args = types.SimpleNamespace(
            run=run_id, action="start", max_retries=20, acknowledge_uncertain=False,
            no_deliver=True, stdin=False, max_limit_wait=0)
        reviews = []

        def stub(store, workspace, run, step, attempt_id, operator_answers=None):
            if step["name"] == "implement":
                return "passed", "ok", []
            reviews.append(attempt_id)
            return "failed", "the same finding", []

        out = io.StringIO()
        with mock.patch.object(main_module, "execute_step", stub), contextlib.redirect_stdout(out):
            code = main_module.run_steps(store, root, args)
        self.assertEqual((code, len(reviews)), (1, 3), out.getvalue())
        self.assertIn(STOP, store.history(run_id, "review")[-1]["result"])


class APassingStepIsUnaffected(unittest.TestCase):
    def test_a_step_that_passes_on_the_third_attempt_passes(self):
        root = Path(tempfile.mkdtemp(prefix="acp-identical-"))
        self.addCleanup(shutil.rmtree, root, True)
        (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
        store = Store(root / ".acp-orchestrator")
        self.addCleanup(store.close)
        run_id = store.create("vibe", "a request", [("plan", [])], phase="dev")
        args = types.SimpleNamespace(
            run=run_id, action="start", max_retries=5, acknowledge_uncertain=False,
            no_deliver=True, stdin=False, max_limit_wait=0)
        calls = []

        def stub(store, workspace, run, step, attempt_id, operator_answers=None):
            calls.append(attempt_id)
            return ("passed", "ok", []) if len(calls) == 3 else ("failed", "same", [])

        out = io.StringIO()
        with mock.patch.object(main_module, "execute_step", stub), contextlib.redirect_stdout(out):
            code = main_module.run_steps(store, root, args)
        self.assertEqual((code, len(calls)), (0, 3), out.getvalue())
        self.assertNotIn(STOP, out.getvalue())


if __name__ == "__main__":
    unittest.main()
