"""``orchestration/__main__.py``: the console never waits on stdin (``R-A-20``).

Only ``start --stdin`` on a terminal prompts. Every other path prints the
questions (``print_questions``) and exits 1; the control is a planted
``ask_operator`` or ``input`` that raises if called.

* ``AC-NS-1`` - no flag + TTY: questions printed, exit 1, zero stdin reads;
* ``AC-NS-2`` - no flag + non-TTY: same behavior;
* ``AC-NS-3`` - ``--stdin`` + TTY: ``ask_operator`` is called;
* ``AC-NS-4`` - ``--stdin`` + non-TTY: zero stdin reads;
* ``AC-NS-5`` - the withdrawn ``--no-stdin`` is refused by the parser;
* ``AC-NS-6`` - ``create`` on an already-known request never asks;
* ``AC-NS-7`` - phase ``dev``: the step is retried instead of stopping.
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

    def _run_steps(self, *, isatty, phase="prod", stdin=False, max_retries=3, ask_operator=None):
        run_id = self.store.create("vibe", "a request", [("plan", [])], phase=phase)
        args = types.SimpleNamespace(
            run=run_id, action="start", max_retries=max_retries,
            acknowledge_uncertain=False, no_deliver=True, stdin=stdin,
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

    def assert_printed_and_not_asked(self, code, out, ask):
        self.assertEqual(code, 1)
        self.assertIn("The agent needs operator decisions", out)
        self.assertIn("Decide the thing?", out)
        ask.assert_not_called()

    def test_a_terminal_without_a_flag_never_reads_stdin(self):
        """`AC-NS-1`: the default, in an interactive terminal."""
        self.assert_printed_and_not_asked(*self._run_steps(isatty=True))

    def test_non_tty_keeps_the_same_behavior(self):
        """`AC-NS-2`."""
        self.assert_printed_and_not_asked(*self._run_steps(isatty=False))

    def test_stdin_flag_on_a_tty_prompts(self):
        """`AC-NS-3`: skip answers abort after the one-shot escalation."""
        ask = mock.Mock(return_value=[("Decide the thing?", None)])
        code, out, _ = self._run_steps(
            isatty=True, stdin=True, max_retries=1, ask_operator=ask)
        self.assertEqual(code, 1)
        self.assertIn("auto-retry 1/1", out)
        self.assertEqual(ask.call_count, 2)  # retry loop, then the one-shot escalation

    def test_stdin_flag_without_a_terminal_never_reads_stdin(self):
        """`AC-NS-4`."""
        self.assert_printed_and_not_asked(*self._run_steps(isatty=False, stdin=True))

    def test_dev_runs_the_step_again_instead_of_stopping(self):
        """`AC-NS-7`: in dev, questions never end the run before the budget."""
        code, out, ask = self._run_steps(isatty=True, phase="dev", max_retries=2)
        self.assertEqual(code, 1)  # the fake step never passes
        self.assertIn("auto-retry 2/2", out)
        ask.assert_not_called()

    def test_the_withdrawn_flag_is_refused(self):
        """`AC-NS-5`."""
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main_module.parser().parse_args(["start", "run", "--no-stdin"])

    def test_create_on_a_known_request_never_asks(self):
        """`AC-NS-6`: a fresh run is created, and the resume command printed."""
        first = self.store.create("codex", "a request", [("plan", [])])
        (self.workspace / ".codex").mkdir()
        (self.workspace / ".codex" / "config.toml").write_text("", encoding="utf-8")
        fake_stdin = types.SimpleNamespace(isatty=lambda: True)
        out = io.StringIO()
        with mock.patch("builtins.input", side_effect=AssertionError("stdin must not be read")), \
                mock.patch.object(main_module.sys, "stdin", fake_stdin), \
                contextlib.redirect_stdout(out):
            code = main_module.main(["create", "codex", "a request"], workspace=self.workspace)
        self.assertEqual(code, 0)
        self.assertIn(f"python -m orchestration start {first}", out.getvalue())
        self.assertIn("Starting a fresh run.", out.getvalue())

if __name__ == "__main__":
    unittest.main()
