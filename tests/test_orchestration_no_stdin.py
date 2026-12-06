"""``orchestration/__main__.py``: the ``--no-stdin`` flag on ``start``.

Without the flag, ``run_steps`` prompts the operator on stdin when a failed
step reports open ``questions`` and stdin is a TTY (the ``--max-retries``
loop calls ``ask_operator``). With ``--no-stdin`` the console behaves exactly
as on a non-TTY: it prints the questions (``print_questions``) and exits 1
without ever reading stdin — the control is a planted ``ask_operator`` that
raises if called while the flag is set on a TTY.

* ``AC-NS-1`` - ``--no-stdin`` + TTY: questions printed, exit 1, zero stdin reads;
* ``AC-NS-2`` - no flag + non-TTY: same behavior (the pre-existing path);
* ``AC-NS-3`` - no flag + TTY: ``ask_operator`` is still called (regression
  guard that the flag, not the TTY alone, switches the behavior).
"""

import contextlib
import io
import shutil
import sys
import tempfile
import types
import unittest
import unittest.mock as mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import orchestration.__main__ as main_module  # noqa: E402
from orchestration.state import Store  # noqa: E402

QUESTIONS = [{"question": "Decide the thing?", "choices": ["a", "b"]}]


def workspace():
    root = Path(tempfile.mkdtemp(prefix="no-stdin-"))
    (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    return root


class NoStdinTests(unittest.TestCase):
    def setUp(self):
        self.workspace = workspace()
        self.addCleanup(shutil.rmtree, self.workspace, True)
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def _run_steps(self, *, no_stdin, isatty, max_retries=3, ask_operator=None):
        run_id = self.store.create("vibe", "a request", [("plan", [])])
        args = types.SimpleNamespace(
            run=run_id, action="start", max_retries=max_retries,
            acknowledge_uncertain=False, no_deliver=True, no_stdin=no_stdin,
        )

        def fake_execute_step(store, workspace, run, step, attempt_id, operator_answers=None):
            return "failed", "needs a decision", QUESTIONS

        if ask_operator is None:
            ask_operator = mock.Mock(side_effect=AssertionError("stdin must not be read"))
        fake_stdin = types.SimpleNamespace(isatty=lambda: isatty)
        out = io.StringIO()
        with mock.patch.object(main_module, "execute_step", fake_execute_step), \
                mock.patch.object(main_module, "ask_operator", ask_operator), \
                mock.patch.object(main_module.sys, "stdin", fake_stdin), \
                contextlib.redirect_stdout(out):
            code = main_module.run_steps(self.store, self.workspace, args)
        return code, out.getvalue(), ask_operator

    def test_no_stdin_on_a_tty_prints_and_exits_without_reading_stdin(self):
        """`AC-NS-1`: the flag forces the non-TTY behavior in an interactive terminal."""
        code, out, ask = self._run_steps(no_stdin=True, isatty=True)
        self.assertEqual(code, 1)
        self.assertIn("The agent needs operator decisions", out)
        self.assertIn("Decide the thing?", out)
        ask.assert_not_called()

    def test_non_tty_without_the_flag_keeps_the_same_behavior(self):
        """`AC-NS-2`: the pre-existing non-TTY path is unchanged."""
        code, out, ask = self._run_steps(no_stdin=False, isatty=False)
        self.assertEqual(code, 1)
        self.assertIn("The agent needs operator decisions", out)
        ask.assert_not_called()

    def test_tty_without_the_flag_still_prompts(self):
        """`AC-NS-3`: without the flag a TTY still prompts (skip answers abort)."""
        ask = mock.Mock(return_value=[("Decide the thing?", None)])
        code, out, _ = self._run_steps(no_stdin=False, isatty=True, max_retries=1, ask_operator=ask)
        self.assertEqual(code, 1)
        self.assertIn("auto-retry 1/1", out)
        self.assertEqual(ask.call_count, 2)  # retry loop, then the one-shot escalation


if __name__ == "__main__":
    unittest.main()
