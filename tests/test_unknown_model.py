"""A model the stored catalogue does not know (`R-OG-80`), offline with stub catalogues and agents.

The stale catalogue is a stored one; the "fresh" list is the codex cache file of a throwaway home,
which the console reads without starting anything.
"""

import contextlib
import json
import sys
import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import __main__ as main_module  # noqa: E402
from orchestration import backends, bridge, consult  # noqa: E402
from orchestration.web import views_json  # noqa: E402
from test_operator_interrupt import Console, git, passed, task_branch_repo  # noqa: E402

#: The turn claude 2.1.341 ends when it refuses ``--model`` (captured, trimmed).
CLAUDE_REFUSAL = {
    "type": "result", "subtype": "success", "is_error": True, "api_error_status": 404,
    "result": "There's an issue with the selected model (claude-new-9). It may not exist or you "
              "may not have access to it.",
}


def store_catalogue(root, kind, models, read_at="2026-12-09T10:00:00Z"):
    bridge.write_json_owner_only(backends.catalogue_path(root, kind), {
        "version": backends.CATALOGUE_VERSION, "kind": kind, "read_at": read_at,
        "source": "stub list", "models": models, "exit_status": None, "reason": "",
    })


class Home:
    """A throwaway home whose codex cache is the list a refresh finds."""

    def fresh(self, *models):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        home = Path(directory.name)
        if models:
            cache = home / ".codex" / "models_cache.json"
            cache.parent.mkdir(parents=True)
            cache.write_text(json.dumps(
                {"models": [{"slug": name, "visibility": "list"} for name in models]}),
                encoding="utf-8")
        patcher = mock.patch.object(Path, "home", return_value=home)
        patcher.start()
        self.addCleanup(patcher.stop)


class StepStartTests(Home, Console):
    def setUp(self):
        super().setUp()
        self.run_id = self.store.create(
            "codex", "another request", [("plan", [])], phase="dev",
            choices={"plan": ("codex", "gpt-new")})
        store_catalogue(self.store.directory, "codex", ["gpt-old"])

    def test_a_stale_catalogue_is_refreshed_and_the_step_passes(self):
        self.fresh("gpt-new")
        code, out = self.start(passed)
        self.assertEqual((code, [a["status"] for a in self.attempts()]), (0, ["passed"]), out)
        self.assertEqual(backends.catalogue_models(self.store.directory, "codex"), ["gpt-new"])

    def test_a_model_absent_after_the_refresh_fails_once(self):
        self.fresh("gpt-other")
        code, out = self.start(passed)
        self.assertEqual((code, len(self.attempts())), (1, 1), out)
        self.assertRegex(self.attempts()[0]["result"],
                         r"^The model gpt-new is not in the codex catalogue \(source "
                         r"~/\.codex/models_cache\.json, read \d{4}-\d\d-\d\dT[\d:]+Z\)\.$")

    def test_an_impossible_refresh_starts_the_step_with_the_warning(self):
        self.fresh()
        code, out = self.start(passed)
        self.assertEqual((code, [a["status"] for a in self.attempts()]), (0, ["passed"]), out)
        self.assertIn(
            "Warning: the catalogue of codex (source stub list, read 2026-12-09T10:00:00Z) does "
            "not list gpt-new and could not be refreshed: ~/.codex/models_cache.json was not "
            "found. The step starts.", out)

    def test_a_refusal_of_the_claude_client_is_not_retried(self):
        self.fresh()
        stub = self.workspace / "claude_stub.py"
        stub.write_text(
            "import sys, json\nsys.stdin.readline()\n"
            "print(json.dumps({'type': 'system', 'subtype': 'init', 'session_id': 's'}))\n"
            f"print({json.dumps(json.dumps(CLAUDE_REFUSAL))})\nsys.stdout.flush()\n"
            "sys.stdin.read()\n", encoding="utf-8")
        self.run_id = self.store.create(
            "claude", "a claude request", [("plan", [])], phase="dev",
            choices={"plan": ("claude", "claude-new-9")})
        backend = partial(backends.Claude, command=[sys.executable, str(stub)])
        with mock.patch.object(main_module, "Claude", backend), \
                mock.patch.object(main_module, "agent_server_command", lambda _kind: ["claude"]), \
                mock.patch.object(bridge, "listing_reading",
                                  lambda *a, **k: (None, None, bridge.LISTING_TIMEOUT)):
            code, out = self.start(passed)
        self.assertEqual((code, len(self.attempts())), (1, 1), out)
        self.assertIn("issue with the selected model", self.attempts()[0]["result"])


class CreateTests(Home, Console):
    def make_workspace(self, root):
        (root / ".codex").mkdir()
        (root / ".codex" / "config.toml").write_text("", encoding="utf-8")
        return super().make_workspace(root)

    def run_count(self):
        return self.store.db.execute("SELECT COUNT(*) FROM runs").fetchone()[0]

    def create(self, request):
        return self.console(["create", "codex", request, "--model", "gpt-new"], passed)

    def test_create_judges_the_model_before_a_run_exists(self):
        store_catalogue(self.store.directory, "codex", ["gpt-old"])
        self.fresh("gpt-other")
        before = self.run_count()
        code, out = self.create("refused request")
        self.assertEqual((code, self.run_count()), (1, before), out)
        self.assertIn("The model gpt-new is not in the codex catalogue", out)

    def test_create_accepts_a_model_the_refresh_finds(self):
        store_catalogue(self.store.directory, "codex", ["gpt-old"])
        self.fresh("gpt-new")
        before = self.run_count()
        code, out = self.create("accepted request")
        self.assertEqual((code, self.run_count()), (0, before + 1), out)


class LaunchAndConsultTests(Home, unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "state"
        self.workspace = Path(directory.name)
        store_catalogue(self.root, "codex", ["gpt-old"])

    def request(self):
        return {"agent": "codex", "model": "gpt-new", "question": "Why?"}

    def test_launch_refuses_a_model_absent_after_the_refresh(self):
        self.fresh("gpt-other")
        reply = bridge.launch(
            self.root, {"choices": {"plan": ["codex", "gpt-new"]}}, self.workspace,
            spawn=lambda *a, **k: self.fail("a child was spawned"))
        self.assertIn("is not in the codex catalogue", reply["reason"])

    def test_launch_does_not_refuse_when_the_refresh_is_impossible(self):
        self.fresh()
        self.assertEqual(bridge.catalogue_refusal(self.root, {"plan": ("codex", "gpt-new")}), "")

    def test_consult_judges_at_creation(self):
        self.fresh("gpt-other")
        with self.assertRaisesRegex(consult.ConsultRefusal, "is not in the codex catalogue"):
            consult.plan(self.workspace, self.request(), self.root)
        self.fresh("gpt-new")
        self.assertEqual(consult.plan(self.workspace, self.request(), self.root)["model"],
                         "gpt-new")


class DeclaredTaskModelTests(Home, Console):
    """A plan that declares tasks: the model is judged first and reaches the task's agent."""

    steps = ("implement",)

    def make_workspace(self, root):
        return task_branch_repo(root)

    def setUp(self):
        super().setUp()
        self.run_id = self.store.create(
            "codex", "a parallel request", [("implement", [])], phase="dev",
            branch="task/interrupt", branch_source="derived", checkout=str(self.workspace),
            choices={"implement": ("codex", "gpt-new")})
        plan = self.workspace / "docs" / "plans" / f"run-{self.run_id}-plan.md"
        plan.parent.mkdir(parents=True)
        plan.write_text("```acp-tasks\n[{\"id\": \"A\", \"files\": [\"a/\"]}]\n```\n",
                        encoding="utf-8")
        git(self.workspace, "add", "--", "docs")
        git(self.workspace, "commit", "-q", "-m", "plan")
        store_catalogue(self.store.directory, "codex", ["gpt-old"])

    def implement(self):
        given = []
        stub = recording_stub(given)
        with mock.patch.object(main_module, "Codex", stub), \
                contextlib.redirect_stdout(sys.stderr):
            code = main_module.main(["start", self.run_id, "--max-retries", "0"],
                                    workspace=self.workspace)
        return code, given

    def test_the_task_turn_receives_the_model(self):
        self.fresh("gpt-new")
        _code, given = self.implement()
        self.assertEqual(given[:1], ["gpt-new"])

    def test_an_unknown_model_starts_no_task(self):
        self.fresh("gpt-other")
        code, given = self.implement()
        self.assertEqual((code, given), (1, []))
        self.assertIn("is not in the codex catalogue", self.attempts("implement")[0]["result"])


def recording_stub(given):
    """A backend that records the model it was built with, and fails its turn."""

    class Stub:
        def __init__(self, workspace, model=None, **_):
            given.append(model)
            self.command, self.process = ["fake-agent"], None
            self.last_questions, self.last_message = [], ""

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def start_or_resume(self, previous_session, write):
            return "session-1"

        def run(self, session_id, prompt, stopped, record_turn):
            return "failed", "the stub does no work"

    return Stub


class LaunchPageTests(unittest.TestCase):
    """`R-OG-80.5`, `80.6`: the served page marks a list older than 24 hours and starts nothing."""

    def serve(self, read_at):
        for patcher in (
                mock.patch.object(backends, "agent_server_command", lambda _kind: ["agent"]),
                mock.patch.object(views_json, "_installed_local_models", return_value=[])):
            patcher.start()
            self.addCleanup(patcher.stop)
        running = fixtures.RunningServer(runs=1)
        self.addCleanup(running.close)
        kind = backends.AGENT_KINDS[0]
        store_catalogue(running.root, kind, ["one-model"], read_at=read_at)
        with mock.patch.object(bridge.subprocess, "Popen",
                               side_effect=AssertionError("a GET started a client")):
            status, _headers, body = running.get("/launch")
            _status, _headers, projection = running.get(f"/api/catalogue/{kind}")
        self.assertEqual(status, 200)
        return kind, body, json.loads(projection)

    def test_a_list_older_than_a_day_is_marked_for_the_script(self):
        kind, page, projection = self.serve("2026-01-01T00:00:00Z")
        self.assertIn(f'data-stale="{kind}"', page)
        self.assertIn('role="status" data-stale-notice', page)
        self.assertTrue(projection["stale"])

    def test_a_list_of_today_is_not(self):
        _kind, page, projection = self.serve(bridge._utc_now())
        self.assertNotIn("data-stale=", page)
        self.assertFalse(projection["stale"])

    def test_the_script_posts_once_per_agent_and_says_what_happened(self):
        script = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.js").read_text(
            encoding="utf-8")
        self.assertIn("function refreshStale(", script)
        self.assertIn(" was older than 24 hours and was refreshed.", script)
        self.assertIn(" is older than 24 hours and could not be refreshed: ", script)
        self.assertIn(". It shows the list of ", script)


if __name__ == "__main__":
    unittest.main()
