import unittest

from orchestration.delivery import usage_limit_message


class UsageLimitMessageTest(unittest.TestCase):
    def test_detects_the_five_hour_limit_line(self):
        result = "plan failed: You've hit your 5-hour limit · resets 5:40pm (Europe/Brussels)"
        self.assertEqual(
            usage_limit_message(result),
            "You've hit your 5-hour limit · resets 5:40pm (Europe/Brussels)",
        )

    def test_ignores_ordinary_results(self):
        self.assertIsNone(usage_limit_message("Plan ready"))
        self.assertIsNone(usage_limit_message(None))


class RecordPlanTest(unittest.TestCase):
    def test_a_usage_limit_notice_never_overwrites_the_plan(self):
        import tempfile
        from pathlib import Path
        from orchestration import delivery

        run = {"id": "r1", "phase": "dev", "request": "req"}
        with tempfile.TemporaryDirectory() as tmp:
            first = delivery.record_plan(tmp, run, "plan", "ok", "Real plan\nOUTCOME: {}", log=lambda *_: None)
            self.assertIsNotNone(first)
            self.assertIsNone(delivery.record_plan(
                tmp, run, "plan-review", "failed",
                "You've hit your 5-hour limit \u00b7 resets 5:40pm", log=lambda *_: None))
            self.assertIn("Real plan", (Path(tmp) / first).read_text(encoding="utf-8"))


class PlanCostRulesTest(unittest.TestCase):
    """The prompts of the read-only steps carry the cost rules."""

    def prompt(self, step_name, agent, phase="dev", plan_passed=False):
        from pathlib import Path
        import tempfile
        from orchestration import backends
        from orchestration.state import Store

        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / ".acp-orchestrator")
            try:
                steps = [(n, []) for n in ("plan", "plan-review", "implement", "review", "validate")]
                run_id = store.create("vibe", "a request", steps, phase=phase)
                if plan_passed:
                    _step, attempt = store.claim(run_id)
                    store.finish(run_id, attempt, "passed", "plan fine")
                    store.retry(run_id, "plan", False)
                step = next(r for r in store.steps(run_id) if r["name"] == step_name)
                return backends.step_prompt(store, store.run(run_id), step, agent=agent), run_id
            finally:
                store.close()

    def test_review_reads_the_recorded_plan_and_names_no_missing_tool_for_other_agents(self):
        text, run_id = self.prompt("plan-review", "claude")
        self.assertIn(f"docs/plans/run-{run_id}-plan.md", text)
        self.assertIn("ExitPlanMode", text)
        self.assertIn("model haiku", text)
        other, _ = self.prompt("plan-review", "vibe")
        self.assertNotIn("ExitPlanMode", other)
        self.assertIn("model glm-4.7-flash", other)
        self.assertNotIn("haiku", other)
        codex, _ = self.prompt("plan-review", "codex")
        self.assertNotIn("exploration subagents with model", codex)

    def test_a_dev_plan_consults_only_the_roles_it_touches(self):
        text, _ = self.prompt("plan", "claude")
        self.assertIn("only the roles the request touches", text)

    def test_an_accepted_plan_is_updated_not_redone(self):
        redo, _ = self.prompt("plan", "claude", plan_passed=True)
        self.assertIn("already accepted", redo)
        first, _ = self.prompt("plan", "claude")
        self.assertNotIn("already accepted", first)


# --- R-OG-37.1 through the retry loop, R-OG-37.2 on a real branch, R-OG-37.3 plants ---

import contextlib  # noqa: E402
import io  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
import types  # noqa: E402
import unittest.mock as mock  # noqa: E402
from pathlib import Path  # noqa: E402

import orchestration.__main__ as main_module  # noqa: E402
from orchestration import delivery  # noqa: E402
from orchestration.state import Store  # noqa: E402

LIMIT_LINE = "You've hit your 5-hour limit · resets 5:40pm (Europe/Brussels)"
LIMIT_RESULT = f"plan failed: {LIMIT_LINE}"


def retry_loop(test, result, *, max_retries=3):
    """Drive `run_steps` with a stub step that always fails with `result`.

    Returns (exit status, console output, stub calls, attempts recorded for the step).
    """
    root = Path(tempfile.mkdtemp(prefix="usage-limit-loop-"))
    test.addCleanup(shutil.rmtree, root, True)
    (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    store = Store(root / ".acp-orchestrator")
    test.addCleanup(store.close)
    run_id = store.create("vibe", "a request", [("plan", [])], phase="dev")
    args = types.SimpleNamespace(
        run=run_id, action="start", max_retries=max_retries,
        acknowledge_uncertain=False, no_deliver=True, stdin=False,
    )
    calls = []

    def stub_step(store, workspace, run, step, attempt_id, operator_answers=None):
        calls.append(step["name"])
        return "failed", result, []

    out = io.StringIO()
    with mock.patch.object(main_module, "execute_step", stub_step), \
            contextlib.redirect_stdout(out):
        code = main_module.run_steps(store, root, args)
    return code, out.getvalue(), len(calls), len(store.history(run_id, "plan"))


def check_limit_stops_the_loop(test):
    """R-OG-37.1: exit 1 at once, the line named, no retry spent."""
    code, out, calls, attempts = retry_loop(test, LIMIT_RESULT, max_retries=3)
    test.assertEqual(code, 1)
    test.assertEqual(calls, 1, "a usage-limit notice must not be retried")
    test.assertEqual(attempts, 1)
    test.assertIn(LIMIT_LINE, out)
    test.assertIn("Resume the run after the reset", out)
    test.assertNotIn("auto-retry", out)


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True,
    ).stdout.strip()


def task_branch_repo(test):
    """A real repository on a `task/*` branch with one commit."""
    repo = Path(tempfile.mkdtemp(prefix="usage-limit-repo-"))
    test.addCleanup(shutil.rmtree, repo, True)
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Synthetic Tester")
    git(repo, "config", "user.email", "tester@example.invalid")
    git(repo, "config", "commit.gpgsign", "false")
    git(repo, "checkout", "-q", "-b", "task/usage-limit")
    (repo / ".gitignore").write_text(".acp-orchestrator/\n", encoding="utf-8")
    (repo / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    git(repo, "add", "--", ".gitignore", "AGENTS.md")
    git(repo, "commit", "-q", "-m", "initial")
    return repo


def check_plan_survives_on_a_branch(test):
    """R-OG-37.2 through `record_plan` with the real git."""
    repo = task_branch_repo(test)
    run = {"id": "r37", "phase": "dev", "request": "a request"}
    relative = delivery.record_plan(
        repo, run, "plan", "passed", "Real plan\nOUTCOME: {\"ok\": true}", log=lambda *_: None)
    test.assertIsNotNone(relative)
    plan = repo / relative
    before, head = plan.read_bytes(), git(repo, "rev-parse", "HEAD")
    test.assertIn(b"Real plan", before)
    delivery.record_plan(repo, run, "plan-review", "failed", LIMIT_RESULT, log=lambda *_: None)
    test.assertEqual(plan.read_bytes(), before, "the plan must be left byte for byte")
    test.assertEqual(git(repo, "rev-parse", "HEAD"), head, "no commit for a limit notice")
    test.assertEqual(git(repo, "status", "--porcelain"), "")


class UsageLimitLoopTest(unittest.TestCase):
    """R-OG-37.1 through the retry loop of `run_steps`, with a stub step."""

    def test_a_usage_limit_notice_ends_the_run_without_a_retry(self):
        check_limit_stops_the_loop(self)

    def test_any_other_failure_still_retries(self):
        code, out, calls, attempts = retry_loop(self, "plan failed: tests are red", max_retries=2)
        self.assertEqual(code, 1)
        self.assertEqual(calls, 3)
        self.assertEqual(attempts, 3)
        self.assertIn("auto-retry 2/2", out)
        self.assertNotIn("usage limit reached", out)


class PlanOnBranchTest(unittest.TestCase):
    """R-OG-37.2 on a real `task/*` branch."""

    def test_record_plan_leaves_the_plan_and_the_branch(self):
        check_plan_survives_on_a_branch(self)

    def test_execute_step_leaves_the_plan_and_the_branch(self):
        """The real `execute_step`, a fake backend: plan, then a limit notice."""
        repo = task_branch_repo(self)
        store = Store(repo / ".acp-orchestrator")
        self.addCleanup(store.close)
        run_id = store.create("codex", "a request", [("plan", []), ("plan-review", [])],
                              phase="dev")
        replies = iter([
            ("passed", "Plan ready", "Real plan\nOUTCOME: {\"ok\": true, \"summary\": \"plan\"}"),
            ("failed", LIMIT_RESULT, LIMIT_RESULT),
        ])

        class FakeBackend:
            def __init__(self, workspace, command=None, transcript=None, env=None, **_):
                self.command = ["fake-agent"]
                self.process = types.SimpleNamespace(pid=None)
                self.last_questions = []
                self.last_message = ""

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def start_or_resume(self, previous_session, write):
                return "session-1"

            def run(self, session_id, prompt, stopped, record_turn):
                status, result, self.last_message = next(replies)
                return status, result

        def step_once(expected):
            step, attempt_id = store.claim(run_id)
            self.assertEqual(step["name"], expected)
            with mock.patch.object(main_module, "Codex", FakeBackend), \
                    contextlib.redirect_stdout(io.StringIO()):
                status, result, _ = main_module.execute_step(
                    store, repo, store.run(run_id), step, attempt_id)
            store.finish(run_id, attempt_id, status, result)
            return status

        self.assertEqual(step_once("plan"), "passed")
        plan = repo / "docs" / "plans" / f"run-{run_id}-plan.md"
        before, head = plan.read_bytes(), git(repo, "rev-parse", "HEAD")
        self.assertIn(b"Real plan", before)
        self.assertEqual(step_once("plan-review"), "failed")
        self.assertEqual(plan.read_bytes(), before)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)


class _ProxyDelivery:
    """The delivery module as `run_steps` sees it, with its limit detection removed."""

    def __getattr__(self, name):
        if name == "usage_limit_message":
            return lambda _result: None
        return getattr(delivery, name)


class PlantTest(unittest.TestCase):
    """R-OG-37.3: each plant reddens its check."""

    def test_plant_retry_on_a_usage_limit_notice_reddens_the_loop_check(self):
        with mock.patch.object(main_module, "delivery_module", _ProxyDelivery()), \
                self.assertRaises(AssertionError):
            check_limit_stops_the_loop(self)

    def test_plant_notice_overwrites_the_plan_reddens_the_branch_check(self):
        with mock.patch.object(delivery, "usage_limit_message", lambda _result: None), \
                self.assertRaises(AssertionError):
            check_plan_survives_on_a_branch(self)


if __name__ == "__main__":
    unittest.main()
