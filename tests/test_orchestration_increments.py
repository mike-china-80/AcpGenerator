"""A split run continues to its last increment (spec Part A 11.7, ``R-A-55``).

The agent is replaced by a scripted ``execute_step``: no process, no network.
"""

import contextlib
import io
import json
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestration import __main__ as main_module
from orchestration.state import Store

CYCLE = ("implement", "review", "validate")


def message(*remaining):
    return "OUTCOME: " + json.dumps({"ok": True, "summary": "s", "remaining": list(remaining)})


class IncrementTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="increments-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.steps = []

    def run_console(self, remaining_per_validate, retries=0, stop_at_validate=False):
        script = list(remaining_per_validate)

        def fake_execute_step(store, workspace, run, step, attempt_id, operator_answers=None):
            self.steps.append(step["name"])
            if step["name"] != "validate":
                return "passed", "done", []
            if stop_at_validate:
                store.stop(run["id"])
            status, result = main_module.with_remaining("passed", "s", message(*script.pop(0)))
            return status, result, []

        store = Store(self.root / ".acp-orchestrator")
        self.addCleanup(store.close)
        # The steps after the approved plan are the ones an increment repeats.
        run_id = store.create("vibe", "a request", [(name, []) for name in CYCLE], phase="dev")
        args = types.SimpleNamespace(
            run=run_id, action="start", max_retries=retries,
            acknowledge_uncertain=False, no_deliver=True, stdin=False,
        )
        out = io.StringIO()
        with mock.patch.object(main_module, "execute_step", fake_execute_step), \
                contextlib.redirect_stdout(out):
            code = main_module.run_steps(store, self.root, args)
        return code, store.current(run_id), out.getvalue()

    def test_it_goes_on_until_nothing_remains(self):
        code, current, _ = self.run_console([("W2", "W3"), ("W3",), ()])
        self.assertEqual(code, 0)
        self.assertIsNone(current, "the run is complete")
        self.assertEqual(self.steps.count("implement"), 3)
        self.assertEqual(self.steps, list(CYCLE) * 3)

    def test_a_list_that_does_not_shrink_stops_the_run(self):
        code, current, output = self.run_console([("W2",), ("W2",)])
        self.assertEqual(code, 1)
        self.assertEqual(current["name"], "validate")
        self.assertIn("no increment gained", output)

    def test_a_stop_request_is_honoured(self):
        code, current, _ = self.run_console([("W2",)], stop_at_validate=True)
        self.assertEqual(code, 0)
        self.assertEqual(self.steps.count("implement"), 1)
        self.assertEqual(current["name"], "validate")

    def test_an_empty_or_absent_list_changes_nothing(self):
        for text in (message(), 'OUTCOME: {"ok": true, "summary": "s"}', ""):
            with self.subTest(text=text):
                self.assertEqual(main_module.with_remaining("passed", "s", text), ("passed", "s"))


if __name__ == "__main__":
    unittest.main()
