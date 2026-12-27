"""An operator interrupt is never retried (`R-OG-74`), offline with a stub agent.

The signals are real: ``signal.raise_signal`` runs the handler the console installed,
and :class:`SignalTests` sends one to a child console and its own agent child.
"""

import contextlib
import io
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import __main__ as main_module  # noqa: E402
from orchestration import backends, consult, control, delivery, parallel, testrun  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import reader, server  # noqa: E402

RETRY_FOREVER = ["--max-retries", "50", "--acknowledge-uncertain"]
STEPS = ("plan", "plan-review")
LIMIT_RESULT = "usage_limit: out of allowance, resetAt: 2999-01-01T00:00:00+00:00"


def stub_backend(turn, enter=None):
    """A backend class whose every turn is ``turn(stopped) -> (status, result)``."""

    class Stub:
        def __init__(self, workspace, command=None, transcript=None, env=None, **_):
            self.command = ["fake-agent"]
            self.process = types.SimpleNamespace(pid=None)
            self.last_questions = []
            self.last_message = ""

        def __enter__(self):
            if enter:
                enter()
            return self

        def __exit__(self, *_exc):
            return False

        def start_or_resume(self, previous_session, write):
            return "session-1"

        def run(self, session_id, prompt, stopped, record_turn):
            return turn(stopped)

    return Stub


def press():
    """One Ctrl+C, delivered to the handler installed at this moment."""

    signal.raise_signal(signal.SIGINT)
    time.sleep(0.05)  # the handler runs between two bytecodes of the main thread
    return "passed", "the stub was not interrupted"


def passed(_stopped=None):
    return "passed", "done"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True)


def task_branch_repo(root):
    """A real repository on a ``task/*`` branch with one commit."""

    git(root, "init", "-q")
    for setting, value in (("user.name", "Synthetic Tester"),
                           ("user.email", "tester@example.invalid"), ("commit.gpgsign", "false")):
        git(root, "config", setting, value)
    git(root, "checkout", "-q", "-b", "task/interrupt")
    (root / ".gitignore").write_text(".acp-orchestrator/\n", encoding="utf-8")
    (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    git(root, "add", "--", ".gitignore", "AGENTS.md")
    git(root, "commit", "-q", "-m", "initial")
    return root


class Console(unittest.TestCase):
    """One run of the console on a scratch workspace with a stub ``Codex``."""

    steps = STEPS

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="interrupt-", ignore_cleanup_errors=True)
        self.addCleanup(temporary.cleanup)
        self.workspace = self.make_workspace(Path(temporary.name))
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)
        self.run_id = self.store.create(
            "codex", "a request", [(name, []) for name in self.steps], phase="dev")

    def make_workspace(self, root):
        (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
        return root

    def console(self, argv, turn, enter=None):
        out = io.StringIO()
        with mock.patch.object(main_module, "Codex", stub_backend(turn, enter)), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = main_module.main(argv, workspace=self.workspace)
        return code, out.getvalue()

    def start(self, turn, *options, enter=None):
        return self.console(["start", self.run_id, *(options or RETRY_FOREVER)], turn, enter)

    def attempts(self, step="plan"):
        return self.store.history(self.run_id, step)


class InterruptTests(Console):
    def interrupted_line(self, step="plan", attempt=None):
        attempt = attempt or self.attempts(step)[-1]["id"]
        return (f"{step}: interrupted by the operator (attempt {attempt}). Not retried. Check for "
                "partial work, then run: python -m orchestration retry "
                f"{self.run_id} {step} --acknowledge-uncertain")

    def test_one_interrupt_gives_one_attempt_and_the_printed_command_continues(self):
        pressed = []

        def turn(_stopped):
            if not pressed:
                pressed.append(True)
                return press()
            return passed()

        code, out = self.start(turn)
        self.assertEqual(len(self.attempts()), 1, out)
        self.assertEqual(code, 130)
        attempt = self.attempts()[0]
        self.assertEqual(attempt["status"], "uncertain")
        self.assertEqual(attempt["result"], "Interrupted by the operator at step plan; not retried. "
                                            "Check for partial work before retrying.")
        self.assertIn("Interrupt received: stopping at step plan "
                      f"(attempt {attempt['id']}) and recording it. Press Ctrl+C again after 2 "
                      "seconds to force exit.", out)
        self.assertIn(self.interrupted_line(), out)
        self.assertNotIn("resume", out)
        self.assertEqual(self.attempts("plan-review"), [])
        code, out = self.console(
            ["retry", self.run_id, "plan", "--acknowledge-uncertain"], turn)
        self.assertEqual((code, self.attempts()[-1]["status"]), (0, "passed"), out)

    def test_a_key_held_down_gives_one_attempt(self):
        code, out = self.start(lambda _stopped: press())
        self.assertEqual(len(self.attempts()), 1, out)
        self.assertEqual(code, 130)

    def test_an_agent_that_dies_before_the_signal_arrives_is_still_an_interrupt(self):
        def turn(_stopped):
            timer = threading.Timer(0.15, signal.raise_signal, [signal.SIGINT])
            timer.start()
            self.addCleanup(timer.join)
            raise OSError("the agent's pipe closed")

        code, out = self.start(turn)
        self.assertEqual(len(self.attempts()), 1, out)
        self.assertEqual(code, 130)
        self.assertIn(self.interrupted_line(), out)

    def test_signals_while_the_attempt_is_recorded_do_not_cut_the_record(self):
        original = Store._finish

        def slow_finish(store, *args):
            signal.raise_signal(signal.SIGINT)
            signal.raise_signal(signal.SIGINT)
            original(store, *args)

        with mock.patch.object(Store, "_finish", slow_finish):
            code, out = self.start(lambda _stopped: press())
        self.assertEqual([a["status"] for a in self.attempts()], ["uncertain"], out)
        self.assertEqual(code, 130)
        self.assertNotIn("Forced exit", out)

    def test_a_signal_after_two_seconds_forces_the_exit_and_still_records(self):
        clock = [100.0]
        original = Store._finish

        def late_signal(store, *args):
            original_args = args
            if clock[0] == 100.0:
                clock[0] += 3.0
                signal.raise_signal(signal.SIGINT)
                time.sleep(0.05)
            original(store, *original_args)

        with mock.patch.object(control.INTERRUPT, "clock", lambda: clock[0]), \
                mock.patch.object(Store, "_finish", late_signal):
            code, out = self.start(lambda _stopped: press())
        attempt = self.attempts()[-1]
        self.assertIn(f"Forced exit: attempt {attempt['id']} may not be recorded. Check: "
                      f"python -m orchestration status {self.run_id}", out)
        self.assertEqual([a["status"] for a in self.attempts()], ["uncertain"], out)
        self.assertEqual(code, 130)

    def test_an_interrupt_between_two_steps_names_the_next_one_and_start_continues(self):
        original = Store.finish
        pressed = []

        def finish(store, *args):
            original(store, *args)
            if not pressed:
                pressed.append(True)
                signal.raise_signal(signal.SIGINT)
                time.sleep(0.05)

        with mock.patch.object(Store, "finish", finish):
            code, out = self.start(passed)
        self.assertEqual(code, 130, out)
        self.assertIn("Interrupted before step plan-review. To continue: python -m orchestration "
                      f"start {self.run_id}", out)
        self.assertEqual(self.attempts("plan-review"), [])
        code, out = self.console(["start", self.run_id], passed)
        self.assertEqual(self.attempts("plan-review")[-1]["status"], "passed", out)

    def test_an_interrupt_in_a_usage_wait_prints_the_retry_without_the_flag(self):
        with mock.patch.object(main_module, "sleep", lambda _seconds: press()):
            code, out = self.start(lambda _stopped: ("failed", LIMIT_RESULT),
                                   "--max-limit-wait", "99999999999")
        self.assertEqual(code, 130, out)
        self.assertEqual(len(self.attempts()), 1)
        command = f"python -m orchestration retry {self.run_id} plan"
        self.assertIn(command, out)
        self.assertNotIn(command + " --acknowledge-uncertain", out)
        self.assertIsNone(self.store.run(self.run_id)["resume_at"])
        code, out = self.console(["retry", self.run_id, "plan"], passed)
        self.assertEqual((code, self.attempts()[-1]["status"]), (0, "passed"), out)

    def test_the_served_run_page_holds_the_sentence(self):
        self.start(lambda _stopped: press())
        handle = reader.ReadOnlyStore(self.store.directory)
        self.addCleanup(handle.close)
        page = server.render_run_page(handle, self.run_id, "spec", None, root=self.store.directory)
        self.assertIn("Interrupted by the operator at step plan; not retried. Check for partial "
                      "work before retrying.", page)


class NoRetryTests(Console):
    """`R-OG-74.3`: a stop, a turn interrupt and a refused model; `R-OG-74.6`: the rest retries."""

    def test_a_web_stop_the_agent_does_not_confirm_is_not_retried(self):
        def turn(_stopped):
            self.store.stop(self.run_id)
            raise backends.WorkflowError("Codex did not confirm interruption.")

        code, out = self.start(turn)
        self.assertEqual(len(self.attempts()), 1, out)
        self.assertEqual(code, 1)

    def test_a_turn_interrupt_of_the_agent_client_is_not_retried(self):
        code, out = self.start(lambda _stopped: ("stopped", "Codex confirmed interruption."))
        self.assertEqual((len(self.attempts()), code), (1, 0), out)

    def test_a_model_the_catalogue_refuses_is_not_retried(self):
        with mock.patch.object(backends, "select_model", lambda *a, **k: ([], "Refused model m.")), \
                mock.patch.object(main_module, "_chosen",
                                  lambda _attempt, column: "m" if column == "model" else None):
            code, out = self.start(passed)
        self.assertEqual((len(self.attempts()), code), (1, 1), out)

    def test_a_model_the_agent_refuses_on_entry_is_not_retried(self):
        def refuse():
            raise backends.ModelRefused("Refused model m.")

        code, out = self.start(passed, enter=refuse)
        self.assertEqual((len(self.attempts()), code), (1, 1), out)

    def test_a_crash_and_an_idle_end_keep_their_retries(self):
        def crash(_stopped):
            raise OSError("the agent crashed")

        def idle(_stopped):
            return "failed", f"{backends.IDLE_REASON_PREFIX} no new record."

        for turn in (crash, idle):
            with self.subTest(turn=turn.__name__):
                before = len(self.attempts())
                self.start(turn, "--max-retries", "3", "--acknowledge-uncertain")
                self.assertEqual(len(self.attempts()) - before, 4)
                self.assertFalse(control.INTERRUPT.requested)


class DeclaredTaskTests(Console):
    """The parallel wave of a plan that declares tasks, on a real repository."""

    steps = ("implement", "review")

    def make_workspace(self, root):
        return task_branch_repo(root)

    def setUp(self):
        super().setUp()
        self.store.drop_run(self.run_id)
        self.run_id = self.store.create(
            "codex", "a request", [(name, []) for name in self.steps], phase="dev",
            branch="task/interrupt", branch_source="derived", checkout=str(self.workspace),
            max_parallel=1)
        plan = self.workspace / "docs" / "plans" / f"run-{self.run_id}-plan.md"
        plan.parent.mkdir(parents=True)
        plan.write_text(
            "```acp-tasks\n[{\"id\": \"A\", \"files\": [\"a/\"]}, "
            "{\"id\": \"B\", \"files\": [\"b/\"]}, "
            "{\"id\": \"C\", \"depends_on\": [\"A\"], \"files\": [\"c/\"]}]\n```\n",
            encoding="utf-8")
        git(self.workspace, "add", "--", "docs")
        git(self.workspace, "commit", "-q", "-m", "plan")

    def test_one_interrupt_gives_one_attempt_and_starts_no_later_task(self):
        turns = []

        def turn(stopped):
            turns.append(True)
            if len(turns) == 1:
                signal.raise_signal(signal.SIGINT)
                deadline = time.monotonic() + 5
                while not stopped() and time.monotonic() < deadline:
                    time.sleep(0.05)
                return "stopped", "cancelled"
            return passed()

        code, out = self.start(turn)
        self.assertEqual(len(self.attempts("implement")), 1, out)
        self.assertEqual(code, 130, out)
        self.assertEqual(len(turns), 1, "no queued or later task started")

    def test_a_web_stop_reaches_a_task_turn_and_is_not_retried(self):
        seen = []

        def turn(stopped):
            other = Store(self.store.directory)
            try:
                other.stop(self.run_id)
            finally:
                other.close()
            seen.append(stopped())
            return "stopped", "cancelled"

        code, out = self.start(turn)
        self.assertEqual(seen[:1], [True], out)
        self.assertEqual(len(self.attempts("implement")), 1, out)


class ElsewhereTests(unittest.TestCase):
    def requested(self):
        patcher = mock.patch.object(control.INTERRUPT, "requested", True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_a_delivery_starts_no_git_operation_after_the_interrupt(self):
        calls = []

        def git_fn(workspace, *args, check=True):
            calls.append(args)
            return types.SimpleNamespace(stdout="task/x\n", returncode=0)

        self.requested()
        with self.assertRaises(KeyboardInterrupt):
            delivery.deliver(REPO_ROOT, git_fn=git_fn, log=lambda _line: None)
        self.assertEqual(calls, [])

    def test_a_queued_parallel_task_does_not_start(self):
        ran = []
        self.requested()
        plan = parallel.schedule(parallel.parse_tasks(
            '```acp-tasks\n[{"id": "A", "files": ["a/"]}]\n```\n'))
        with self.assertRaises(KeyboardInterrupt):
            parallel.run_waves(plan, 1, lambda task: ran.append(task) or (True, ""),
                               lambda task: (True, ""))
        self.assertEqual(ran, [])

    def test_a_queued_test_shard_does_not_start(self):
        self.requested()
        with mock.patch.object(testrun.subprocess, "run") as run:
            report = testrun.run_shard(testrun.Shard(0, ["test_x"], "t", "s", 0))
        run.assert_not_called()
        self.assertTrue(report.reason)


class ConsultationTests(Console):
    def test_an_interrupted_consultation_is_failed(self):
        def interrupted(_stopped):
            raise KeyboardInterrupt

        request = {"agent": "agy", "model": "", "question": "What is unclear?",
                   "pages": [], "files": ["AGENTS.md"]}
        digest = consult.plan(self.workspace, request)["digest"]
        consult_id = consult.create(self.store.db, self.workspace, dict(request, digest=digest))
        with self.assertRaises(KeyboardInterrupt):
            consult.execute(self.store.db, self.workspace, consult_id, ("127.0.0.1", 1),
                            make_agent=lambda *a, **k: stub_backend(interrupted)(None))
        self.assertEqual(consult.get(self.store.db, consult_id)["status"], "failed")


DRIVER = """
import subprocess, sys, types
from orchestration import __main__ as console


class Stub:
    def __init__(self, workspace, **_):
        self.command = ["fake-agent"]
        self.process = types.SimpleNamespace(pid=None)
        self.last_questions, self.last_message = [], ""

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def start_or_resume(self, previous_session, write):
        return "session-1"

    def run(self, session_id, prompt, stopped, record_turn):
        child = subprocess.Popen(
            [sys.executable, "-c", "import time; print('up', flush=True); time.sleep(60)"],
            stdout=subprocess.PIPE, text=True)
        print(child.stdout.readline(), end="", flush=True)
        if child.stdout.readline() == "":
            child.wait()
        raise OSError("the agent's pipe closed")


console.Codex = Stub
sys.exit(console.main(sys.argv[1:], workspace=__import__("pathlib").Path.cwd()))
"""


class SignalTests(Console):
    """One real signal to the console's process group, its agent child included."""

    def test_a_real_signal_gives_one_attempt_and_exit_130(self):
        windows = os.name == "nt"
        options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if windows
                   else {"start_new_session": True})
        environment = dict(os.environ, PYTHONPATH=str(REPO_ROOT), PYTHONUNBUFFERED="1")
        child = subprocess.Popen(
            [sys.executable, "-c", DRIVER, "start", self.run_id, *RETRY_FOREVER],
            cwd=self.workspace, env=environment, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, **options)
        watchdog = threading.Timer(40, child.kill)
        watchdog.start()
        self.addCleanup(watchdog.cancel)
        lines = []
        for line in child.stdout:
            lines.append(line)
            if line.strip() == "up":
                break
        if windows:
            os.kill(child.pid, signal.CTRL_BREAK_EVENT)
        else:
            os.killpg(child.pid, signal.SIGINT)
        lines.append(child.communicate()[0])
        out = "".join(lines)
        self.assertEqual(len(self.attempts()), 1, out)
        self.assertEqual(child.returncode, 130, out)
        self.assertIn("Interrupt received: stopping at step plan", out)
        self.assertEqual(self.attempts()[0]["status"], "uncertain")


if __name__ == "__main__":
    unittest.main()
