"""Offline coverage of the idle watchdog (`R-OG-46.1` to `R-OG-46.4`).

Every agent here is ``[sys.executable, "-c", PROGRAM]``, a stub that speaks the headless
stream-json shape of the Claude Code CLI. No real agent, no network. Limits are injected
and small so the suite stays fast.
"""

import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
from time import monotonic
import unittest
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration import backends  # noqa: E402
from orchestration.state import WorkflowError  # noqa: E402

PREAMBLE = (
    "import json, sys, time, subprocess\n"
    "def emit(o):\n"
    "    print(json.dumps(o), flush=True)\n"
    "sys.stdin.readline()\n"
    "emit({'type': 'system', 'subtype': 'init', 'model': 'stub'})\n"
    "OK = {'type': 'result', 'subtype': 'success', 'is_error': False, "
    "'result': 'done\\nOUTCOME: {\"ok\": true, \"summary\": \"fine\"}'}\n"
    "TASK = {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Task', 'id': 'a'}]}}\n"
)
WAITS_FOR_EVER = PREAMBLE + "emit(TASK)\ntime.sleep(600)\n"
# A real agent starts a command after `init`, and names it in a record first: the console has
# taken its baseline of processes by then.
LONG_COMMAND = PREAMBLE + (
    "time.sleep(3)\n"
    "emit(TASK)\n"
    "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(7)'])\n"
    "child.wait()\nemit(OK)\n"
)
#: A helper that is already running when the turn starts (`R-OG-74.6`); it ends by itself.
HELPER = (
    "helper = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'], "
    "stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
)
HELPER_BEFORE_INIT = PREAMBLE.replace("emit({'type': 'system'", HELPER + "emit({'type': 'system'", 1) + (
    "emit(TASK)\ntime.sleep(600)\n"
)
NO_RECORD = "import subprocess, sys, time\n" + HELPER + "time.sleep(600)\n"
#: A silent ACP server (Codex and Vibe) with a helper started before the prompt; on the prompt
#: it sends one record, then either starts a command and answers, or says nothing more.
ACP_SERVER = (
    "import json, subprocess, sys, time\n"
    "def emit(o):\n"
    "    print(json.dumps(o), flush=True)\n"
    + HELPER +
    "for line in sys.stdin:\n"
    "    request = json.loads(line)\n"
    "    if request['method'] == 'initialize':\n"
    "        emit({'id': request['id'], 'result': {}})\n"
    "    elif request['method'] == 'session/new':\n"
    "        emit({'id': request['id'], 'result': {'sessionId': 's'}})\n"
    "    elif request['method'] == 'session/prompt':\n"
    "        emit({'method': 'session/update', 'params': {'sessionId': 's', 'update': "
    "{'sessionUpdate': 'agent_message_chunk', 'content': {'type': 'text', "
    "'text': 'OUTCOME: {\"ok\": true, \"summary\": \"fine\"}'}}}})\n"
    "        if 'RUNS_COMMAND' in sys.argv:\n"
    "            time.sleep(1)\n"
    "            subprocess.run([sys.executable, '-c', 'import time; time.sleep(8)'])\n"
    "            emit({'id': request['id'], 'result': {'stopReason': 'end_turn'}})\n"
)
RESTARTS_SUBAGENT = PREAMBLE + (
    "emit(TASK)\n"
    "emit({'type': 'user', 'message': {'content': [{'type': 'tool_result', 'is_error': True, "
    "'content': 'subagent interrupted'}]}})\n"
    "emit(TASK)\n"
    "emit({'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': 'report'}]}})\n"
    "emit(OK)\n"
)
# Long enough to outlast the baseline scan of processes taken at `init` (1.5 s on Windows).
SLOW_THEN_DONE = PREAMBLE + "emit(TASK)\ntime.sleep(4)\nemit(OK)\n"


def run_stub(program, idle_limit=1, **kwargs):
    """Run one Claude turn against ``program``; returns ``(status, result, agent, seen)``."""

    seen = []
    with tempfile.TemporaryDirectory() as scratch:
        agent = backends.Claude(
            Path(scratch), command=[sys.executable, "-c", program], env={},
            idle_limit=idle_limit, on_activity=lambda stamp, doing: seen.append(doing), **kwargs,
        )
        with agent:
            session = agent.start_or_resume(None, write=False)
            status, result = agent.run(session, "go", stopped=lambda: False, record_turn=lambda t: None)
    return status, result, agent, seen


class LimitTests(unittest.TestCase):
    def test_default_flag_and_environment(self):
        self.assertEqual(backends.resolve_idle_limit({}), 300)
        self.assertEqual(backends.resolve_idle_limit({backends.IDLE_LIMIT_ENV: "120"}), 120)
        self.assertEqual(backends.resolve_idle_limit({backends.IDLE_LIMIT_ENV: "120"}, "45"), 45)

    def test_refused_values(self):
        for bad in ("0", "-5", "29", "86401", "abc", "1.5", True):
            with self.subTest(bad=bad), self.assertRaises(WorkflowError):
                backends.resolve_idle_limit({}, bad)

    def test_retries_are_capped(self):
        reason = backends.IDLE_REASON_PREFIX + " x"
        self.assertTrue(backends.idle_retries_left([reason] * backends.IDLE_RETRIES_MAX))
        self.assertFalse(backends.idle_retries_left([reason] * (backends.IDLE_RETRIES_MAX + 1)))


class ClockTests(unittest.TestCase):
    def test_fake_clock_expires_unless_a_child_runs(self):
        now = [0.0]
        alive = [False]
        clock = backends.ActivityClock(10, clock=lambda: now[0], children_alive=lambda: alive[0])
        now[0] = 9
        clock.check()
        now[0] = 10
        alive[0] = True
        clock.check()  # a running command is work
        self.assertEqual(clock.age(), 0)
        now[0] = 25
        alive[0] = False
        with self.assertRaises(backends.IdleTimeout):
            clock.check()

    def test_age_text_and_throttled_hook(self):
        now = [0.0]
        stamps = []
        clock = backends.ActivityClock(
            None, clock=lambda: now[0], on_activity=lambda stamp, doing: stamps.append(doing))
        clock.touch("waiting on subagent")
        clock.touch("writing")
        self.assertEqual(stamps, ["waiting on subagent"], "the second touch is throttled")
        now[0] = 252
        self.assertEqual(clock.describe(), "last activity 4m12s ago (writing)")

    def test_descendants(self):
        procs = [{"pid": 2, "ppid": 1}, {"pid": 3, "ppid": 2}, {"pid": 9, "ppid": 8}]
        self.assertEqual(backends.descendant_pids(1, procs), [2, 3])


class TurnTests(unittest.TestCase):
    def test_a_turn_that_waits_for_ever_is_ended_and_fails_with_the_reason(self):
        status, result, agent, _ = run_stub(WAITS_FOR_EVER, idle_limit=1)
        self.assertEqual(status, "failed")
        self.assertTrue(result.startswith(backends.IDLE_REASON_PREFIX), result)
        self.assertIn("waiting on subagent", result)
        self.assertIsNotNone(agent.process.poll(), "the process tree was ended")
        self.assertTrue(backends.idle_retries_left([result]))

    def test_the_reason_is_masked(self):
        secret = "sk-" + "a" * 40
        with mock.patch.object(backends.ActivityClock, "check",
                               side_effect=backends.IdleTimeout(f"IdleTimeout: token {secret}")):
            _, result, _, _ = run_stub(WAITS_FOR_EVER)
        self.assertNotIn(secret, result)

    def test_a_long_command_is_work_and_is_not_ended(self):
        status, result, _, _ = run_stub(LONG_COMMAND, idle_limit=5)
        self.assertEqual(status, "passed", result)

    def test_an_interrupted_subagent_is_restarted_not_waited_on(self):
        status, result, _, seen = run_stub(RESTARTS_SUBAGENT, idle_limit=1)
        self.assertEqual(status, "passed", result)
        self.assertEqual(seen[0], "starting")

    def test_a_silent_wait_on_the_subagent_is_a_recorded_gap(self):
        status, result, _, _ = run_stub(WAITS_FOR_EVER, idle_limit=1)
        self.assertEqual((status, result.startswith("IdleTimeout:")), ("failed", True))

    def test_the_heartbeat_shows_what_and_how_long(self):
        out = io.StringIO()
        with mock.patch.object(backends, "HEARTBEAT_SECONDS", 0.3), redirect_stdout(out):
            status, result, _, _ = run_stub(SLOW_THEN_DONE, idle_limit=30)
        self.assertEqual(status, "passed", result)
        self.assertRegex(out.getvalue(), r"still running \(\d+s elapsed\), last activity \d+s ago \(waiting on subagent\)")


class BaselineTests(unittest.TestCase):
    """`R-OG-74.6`: processes that run before the turn do not count as a running command."""

    def claude_status(self, program, give_up_after=10.0):
        started = monotonic()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
            agent = backends.Claude(
                Path(scratch), command=[sys.executable, "-c", program], env={}, idle_limit=1)
            with agent:
                session = agent.start_or_resume(None, write=False)
                status, _ = agent.run(
                    session, "go", stopped=lambda: monotonic() - started > give_up_after,
                    record_turn=lambda t: None)
        return status

    def vibe_status(self, *arguments, give_up_after=25.0):
        started = monotonic()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
            agent = backends.VibeAcp(
                Path(scratch), command=[sys.executable, "-c", ACP_SERVER, *arguments],
                idle_limit=5)  # the command (1 s to 9 s) spans the first check, whatever the scan costs
            with agent:
                session = agent.start_or_resume(None, write=False)
                status, _ = agent.run(
                    session, "go", stopped=lambda: monotonic() - started > give_up_after,
                    record_turn=lambda t: None)
        return status

    def test_a_helper_running_at_init_does_not_keep_a_silent_turn_alive(self):
        self.assertEqual(self.claude_status(HELPER_BEFORE_INIT), "failed")

    def test_no_child_counts_in_a_turn_that_brings_no_record(self):
        self.assertEqual(self.claude_status(NO_RECORD), "failed")

    def test_a_helper_running_before_the_prompt_does_not_keep_an_acp_turn_alive(self):
        self.assertEqual(self.vibe_status(), "failed")

    def test_a_command_an_acp_turn_starts_is_work(self):
        self.assertEqual(self.vibe_status("RUNS_COMMAND"), "passed")


class PromptRuleTests(unittest.TestCase):
    def test_the_rule_is_in_the_delivery_prompt_and_the_team_lead_profile(self):
        text = backends.SUBAGENT_REPORT_RULE
        for fragment in ("interrupted", "without a report", "Never sleep on a timer"):
            self.assertIn(fragment, text)
        profile = (REPO_ROOT / "agents" / "team_lead.md").read_text(encoding="utf-8")
        self.assertIn(text, profile)
        source = (REPO_ROOT / "orchestration" / "backends.py").read_text(encoding="utf-8")
        self.assertIn("+ SUBAGENT_REPORT_RULE", source)


class PlantTests(unittest.TestCase):
    """`R-OG-46.4`: with the limit removed the waiting stub is never ended, so the check reddens."""

    def waiting_stub_status(self, limit, give_up_after=15.0):  # outlasts two process scans
        started = monotonic()
        with tempfile.TemporaryDirectory() as scratch:
            agent = backends.Claude(
                Path(scratch), command=[sys.executable, "-c", WAITS_FOR_EVER], env={}, idle_limit=limit)
            with agent:
                session = agent.start_or_resume(None, write=False)
                status, _ = agent.run(
                    session, "go", stopped=lambda: monotonic() - started > give_up_after,
                    record_turn=lambda t: None)
        return status

    def test_the_limit_ends_the_wait(self):
        self.assertEqual(self.waiting_stub_status(1), "failed")

    def test_removing_the_limit_reddens_that_check(self):
        with mock.patch.object(backends, "IDLE_LIMIT_SECONDS_DEFAULT", None):
            status = self.waiting_stub_status(None)
        self.assertNotEqual(status, "failed", "the plant must make the wait outlive the limit")
        with self.assertRaises(AssertionError):
            self.assertEqual(status, "failed")  # the check of the test above, now red


if __name__ == "__main__":
    unittest.main()
