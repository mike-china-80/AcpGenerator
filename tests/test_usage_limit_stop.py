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


def retry_loop(test, result, *, max_retries=3, max_limit_wait=0):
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
        # R-OG-50: these checks are R-OG-37.1's stop, so the console is told never to
        # wait (`--max-limit-wait 0`); the waiting is covered by `UsageLimitResumeTest`.
        max_limit_wait=max_limit_wait,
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


# --- R-OG-50: the run resumes by itself after a usage limit --------------------------

import datetime  # noqa: E402

from orchestration import state as state_module  # noqa: E402
from orchestration import views  # noqa: E402

UTC = datetime.timezone.utc
BRUSSELS_LIMIT = "You've hit your 5-hour limit \u00b7 resets 1am (Europe/Brussels)"
DATED_LIMIT = "You've hit your 5-hour limit \u00b7 resets Dec 14, 1am (Europe/Brussels)"
STRUCTURED_LIMIT = (
    '{"type": "error", "error": {"type": "usage_limit", "message": "You are out of extra '
    'usage allowance", "resetAt": "2026-12-14T00:00:00Z"}}'
)


class FakeClock:
    """A clock and a sleeper that never touch the real time (`R-OG-50.5`)."""

    def __init__(self, now):
        self.now = now
        self.slept = []
        self.on_sleep = None

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += datetime.timedelta(seconds=seconds)
        if self.on_sleep:
            self.on_sleep(self)


def resume_loop(test, notice, *, now, max_limit_wait=24 * 3600, max_retries=0, on_sleep=None):
    """Drive `run_steps`: the step reports `notice` once, then passes.

    Returns (exit status, output, the clock reading at each call of the step, store, run id,
    the clock).
    """
    root = Path(tempfile.mkdtemp(prefix="usage-limit-resume-"))
    test.addCleanup(shutil.rmtree, root, True)
    (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    store = Store(root / ".acp-orchestrator")
    test.addCleanup(store.close)
    run_id = store.create("vibe", "a request", [("plan", [])], phase="dev")
    clock = FakeClock(now)
    clock.on_sleep = on_sleep and (lambda c: on_sleep(c, store, run_id))
    args = types.SimpleNamespace(
        run=run_id, action="start", max_retries=max_retries,
        acknowledge_uncertain=False, no_deliver=True, stdin=False,
        max_limit_wait=max_limit_wait, limit_clock=clock, limit_sleeper=clock.sleep,
    )
    calls = []

    def stub_step(store, workspace, run, step, attempt_id, operator_answers=None):
        calls.append(clock.now)
        if len(calls) == 1:
            return "failed", f"plan failed: {notice}", []
        return "passed", "Plan ready", []

    out = io.StringIO()
    with mock.patch.object(main_module, "execute_step", stub_step), \
            contextlib.redirect_stdout(out):
        code = main_module.run_steps(store, root, args)
    return code, out.getvalue(), calls, store, run_id, clock


EVENING = datetime.datetime(2026, 12, 13, 22, 30, tzinfo=UTC)  # 23:30 in Brussels
RESET = datetime.datetime(2026, 12, 14, 0, 0, tzinfo=UTC)  # 1am in Brussels


def check_resumes_after_the_reset(test):
    """R-OG-50.1: the step runs again after the reset and not before; the run completes."""
    code, out, calls, store, run_id, clock = resume_loop(test, BRUSSELS_LIMIT, now=EVENING)
    test.assertEqual(len(calls), 2, "the step runs again by itself")
    test.assertLess(calls[0], RESET)
    test.assertGreaterEqual(calls[1], RESET, "not before the reset")
    test.assertEqual(code, 0)
    test.assertIsNone(store.current(run_id), "the run completes")
    test.assertEqual(len(store.history(run_id, "plan")), 2)
    test.assertIn("waiting until 2026-12-14T01:00:00+01:00", out)
    test.assertIn("no retry is spent", out)
    test.assertNotIn("auto-retry", out)
    return out


class UsageLimitResetParserTest(unittest.TestCase):
    """R-OG-50.2: one synthetic fixture per form, across midnight and a change of year."""

    def reset(self, notice, now):
        return delivery.usage_limit_reset(notice, now)

    def test_a_clock_time_is_the_next_occurrence_across_midnight(self):
        moment, note = self.reset(BRUSSELS_LIMIT, EVENING)
        self.assertEqual(moment, RESET)
        self.assertIsNone(note)
        # Already past 1am in Brussels: the next 1am is tomorrow's.
        later = datetime.datetime(2026, 12, 14, 1, 0, 1, tzinfo=BRUSSELS_TZ)
        self.assertEqual(self.reset(BRUSSELS_LIMIT, later)[0],
                         datetime.datetime(2026, 12, 15, 0, 0, tzinfo=UTC))

    def test_a_dated_reset_reads_its_own_day_and_crosses_the_year(self):
        self.assertEqual(self.reset(DATED_LIMIT, EVENING)[0], RESET)
        new_year = datetime.datetime(2026, 12, 31, 22, 30, tzinfo=UTC)
        moment, _ = self.reset(DATED_LIMIT.replace("Dec 14", "Jan 1"), new_year)
        self.assertEqual(moment, datetime.datetime(2027, 1, 1, 0, 0, tzinfo=UTC))
        self.assertEqual(self.reset(BRUSSELS_LIMIT, new_year)[0],
                         datetime.datetime(2027, 1, 1, 0, 0, tzinfo=UTC))

    def test_the_structured_error_carries_its_reset_in_iso_8601(self):
        self.assertTrue(delivery.usage_limit_message(STRUCTURED_LIMIT))
        self.assertEqual(self.reset(STRUCTURED_LIMIT, EVENING), (RESET, None))
        offset = STRUCTURED_LIMIT.replace("2026-12-14T00:00:00Z", "2026-12-14T01:00:00+01:00")
        self.assertEqual(self.reset(offset, EVENING)[0], RESET)

    def test_minutes_and_noon_and_midnight_read(self):
        now = datetime.datetime(2026, 6, 1, 9, 0, tzinfo=UTC)
        for notice, hour, minute in (
            ("You've hit your limit \u00b7 resets 5:40pm (UTC)", 17, 40),
            ("You've hit your limit \u00b7 resets 12am (UTC)", 0, 0),
            ("You've hit your limit \u00b7 resets 12pm (UTC)", 12, 0),
        ):
            moment, _ = self.reset(notice, now)
            self.assertEqual((moment.hour, moment.minute), (hour, minute), notice)

    def test_a_zone_the_host_cannot_resolve_falls_back_to_local_time_and_says_so(self):
        moment, note = self.reset(BRUSSELS_LIMIT.replace("Europe/Brussels", "Mars/Olympus"), EVENING)
        self.assertIsNotNone(moment)
        self.assertEqual(moment.hour, 1)
        self.assertIn("Mars/Olympus", note)
        self.assertIn("local time", note)

    def test_a_limit_with_no_readable_time_has_no_reset(self):
        self.assertEqual(self.reset("You've hit your 5-hour limit", EVENING), (None, None))
        self.assertEqual(self.reset("Plan ready", EVENING), (None, None))

    def test_a_plan_that_only_talks_about_the_form_is_not_a_notice(self):
        talk = "A `usage_limit` error carries `resetAt` in ISO 8601 (`out of ... allowance`)."
        self.assertIsNone(delivery.usage_limit_message(talk))


try:
    import zoneinfo
    BRUSSELS_TZ = zoneinfo.ZoneInfo("Europe/Brussels")
except Exception:  # pragma: no cover - a host with no tz database
    BRUSSELS_TZ = datetime.timezone(datetime.timedelta(hours=1))


class UsageLimitResumeTest(unittest.TestCase):
    """R-OG-50.1, R-OG-50.3 and R-OG-50.4 through the loop of `run_steps`."""

    def test_the_step_runs_again_after_the_reset_and_not_before(self):
        out = check_resumes_after_the_reset(self)
        self.assertIn("waiting for the usage limit to reset", out, "a beat while it waits")

    def test_it_keeps_a_heartbeat_in_slices_of_at_most_a_minute(self):
        *_, clock = resume_loop(self, BRUSSELS_LIMIT, now=EVENING)
        self.assertGreater(len(clock.slept), 1)
        self.assertLessEqual(max(clock.slept), state_module.LIMIT_WAIT_SLICE_SECONDS)
        self.assertAlmostEqual(sum(clock.slept), (RESET - EVENING).total_seconds(), delta=1)

    def test_it_resumes_whatever_the_retry_budget(self):
        code, out, calls, store, run_id, _ = resume_loop(
            self, BRUSSELS_LIMIT, now=EVENING, max_retries=0)
        self.assertEqual((code, len(calls)), (0, 2))

    def test_the_structured_error_waits_too(self):
        code, _, calls, _, _, _ = resume_loop(self, STRUCTURED_LIMIT, now=EVENING)
        self.assertEqual((code, len(calls)), (0, 2))
        self.assertGreaterEqual(calls[1], RESET)

    def test_a_reset_in_three_weeks_stops_the_run_at_once(self):
        notice = "You've hit your limit \u00b7 resets Jan 3, 1am (Europe/Brussels)"
        code, out, calls, store, run_id, clock = resume_loop(self, notice, now=EVENING)
        self.assertEqual(code, 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(clock.slept, [], "it does not wait")
        self.assertIn("2027-01-03T01:00:00+01:00", out)
        self.assertIn("--max-limit-wait 86400", out)
        self.assertIsNone(store.run(run_id)["resume_at"])

    def test_the_bound_is_inclusive_at_24_hours(self):
        now = RESET - datetime.timedelta(hours=24)
        code, *_ = resume_loop(self, DATED_LIMIT, now=now)
        self.assertEqual(code, 0, "exactly 24 hours is waited for")
        code, out, calls, *_ = resume_loop(self, DATED_LIMIT, now=now - datetime.timedelta(seconds=1))
        self.assertEqual((code, len(calls)), (1, 1), "24 hours and one second is not")

    def test_a_bound_of_zero_never_waits(self):
        code, out, calls, _, _, clock = resume_loop(
            self, BRUSSELS_LIMIT, now=EVENING, max_limit_wait=0)
        self.assertEqual((code, len(calls), clock.slept), (1, 1, []))
        self.assertIn("Resume the run after the reset", out)

    def test_a_limit_with_no_readable_time_stops_as_before(self):
        code, out, calls, *_ = resume_loop(self, "You've hit your 5-hour limit", now=EVENING)
        self.assertEqual((code, len(calls)), (1, 1))
        self.assertIn("no time of reset could be read", out)

    def test_status_and_the_run_detail_show_the_waiting_state_and_the_time(self):
        seen = {}

        def look(clock, store, run_id):
            if seen:
                return
            seen["state"] = views.run_state(store, run_id)[0]
            seen["status"] = "\n".join(views.status_lines(store, run_id, recover=False))
            from orchestration.web import views_json
            seen["detail"] = views_json.run_detail(store, run_id)

        # The stored time is compared with the real clock for staleness, so the check runs
        # with a reset near the real now.
        real = datetime.datetime.now(UTC)
        notice = f'usage_limit out of extra usage allowance "resetAt": "{(real + datetime.timedelta(seconds=90)).strftime("%Y-%m-%dT%H:%M:%SZ")}"'
        resume_loop(self, notice, now=real, on_sleep=look)
        self.assertEqual(seen["state"], views.WAITING_STATE)
        self.assertIn("resumes at", seen["status"])
        self.assertEqual(seen["detail"]["state"], views.WAITING_STATE)
        self.assertTrue(seen["detail"]["resume_at"].endswith("+00:00"))

    def test_a_stop_during_the_wait_returns_without_running_the_step(self):
        def stop(clock, store, run_id):
            store.stop(run_id)

        code, out, calls, store, run_id, _ = resume_loop(
            self, BRUSSELS_LIMIT, now=EVENING, on_sleep=stop)
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 1, "the step is not run again")
        self.assertIn("stop requested while waiting", out)
        self.assertTrue(store.run(run_id)["paused"])
        self.assertIsNone(store.run(run_id)["resume_at"])

    def test_the_plan_is_not_overwritten_by_the_notice(self):
        check_plan_survives_on_a_branch(self)


class PlantResumeTest(unittest.TestCase):
    """R-OG-50.5: a plant that retries before the reset and one that never resumes."""

    def test_the_check_passes_unplanted(self):
        check_resumes_after_the_reset(self)

    def test_plant_retry_before_the_reset_reddens_the_check(self):
        # The reset is read as "now": the step runs again at once.
        with mock.patch.object(delivery, "usage_limit_reset",
                               lambda _result, now, tz_resolver=None: (now, None)), \
                self.assertRaises(AssertionError):
            check_resumes_after_the_reset(self)

    def test_plant_never_resume_reddens_the_check(self):
        with mock.patch.object(main_module, "wait_out_usage_limit",
                               lambda *_a, **_k: "refused"), \
                self.assertRaises(AssertionError):
            check_resumes_after_the_reset(self)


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
