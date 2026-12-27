"""One console run on a scratch workspace with a stub agent, shared by the tests that drive it."""

import contextlib
import io
import subprocess
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from orchestration import __main__ as main_module
from orchestration.state import Store

RETRY_FOREVER = ["--max-retries", "50", "--acknowledge-uncertain"]
STEPS = ("plan", "plan-review")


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
