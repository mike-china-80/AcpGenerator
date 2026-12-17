"""Offline coverage of the `claude` agent kind (`R-OG-32.1` to `R-OG-32.5`).

Every child here is ``[sys.executable, "-c", PROGRAM]``: a stub that speaks the
headless stream-json shape of the Claude Code CLI. No real `claude`, no network,
no account.
"""

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration import backends
from orchestration.backends import Claude, AGENT_KINDS, MODEL_ARGUMENT
from orchestration.transcripts import TranscriptWriter

#: Reads the one user line, then EOF; reports what it saw in the final message.
ECHO_PROGRAM = r"""
import json, os, sys
lines = [line for line in sys.stdin]
event = {"type": "system", "subtype": "init", "model": "claude-stub-1"}
print(json.dumps(event), flush=True)
seen = {"lines": len(lines), "key": "ANTHROPIC_API_KEY" in os.environ,
        "argv": sys.argv[1:]}
text = "done " + json.dumps(seen) + '\nOUTCOME: {"ok": true, "summary": "stub passed"}'
print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}), flush=True)
print(json.dumps({"type": "result", "subtype": "success", "is_error": False,
                  "result": text, "modelUsage": {"claude-stub-1": {}}}), flush=True)
"""

SLEEP_PROGRAM = r"""
import sys, time
sys.stdin.read()
time.sleep(60)
"""

NO_OUTCOME_PROGRAM = r"""
import json, sys
sys.stdin.read()
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "no verdict here"}), flush=True)
"""

#: Background subagents: a first result only announces them, the last one carries the verdict.
TWO_RESULTS_PROGRAM = r"""
import json, sys
sys.stdin.read()
first = "Three agents are running in the background; I will report back."
last = 'Review complete.\nOUTCOME: {"ok": true, "summary": "late verdict"}'
for text in (first, last):
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": text}), flush=True)
"""

ERROR_PROGRAM = r"""
import json, sys
sys.stdin.read()
print(json.dumps({"type": "result", "subtype": "error_during_execution", "is_error": True, "result": "model gone"}), flush=True)
"""


def drive(program, prompt="hello", model=None, write=False, stopped=lambda: False,
          env=None, transcript=None):
    agent = Claude(
        tempfile.gettempdir(), command=[sys.executable, "-c", program],
        transcript=transcript, env=env, model=model, write=write,
    )
    turns = []
    with agent:
        session = agent.start_or_resume(None, write=write)
        outcome = agent.run(session, prompt, stopped=stopped, record_turn=turns.append)
    return agent, outcome, turns


class KindTests(unittest.TestCase):
    def test_the_kind_is_offered_beside_the_two_others(self):
        # v2.9.3 (R-OG-61.1) changed this test: `agy` joins the three kinds it listed.
        self.assertEqual(AGENT_KINDS, ("vibe", "codex", "claude", "agy", "ollama"))
        self.assertEqual(set(MODEL_ARGUMENT), set(AGENT_KINDS))

    def test_without_the_cli_there_is_no_command_and_no_fallback(self):
        with mock.patch("orchestration.bridge.spawnable_executable", return_value=""):
            self.assertIsNone(backends.agent_server_command("claude"))
        self.assertIsNone(backends.agent_server_command("nothing-else"))

    def test_with_the_cli_the_command_is_the_headless_one(self):
        with mock.patch("orchestration.bridge.spawnable_executable", return_value="/x/claude"):
            command = backends.agent_server_command("claude")
        self.assertEqual(command[0], "/x/claude")
        self.assertEqual(command[1:], list(backends.CLAUDE_HEADLESS))
        self.assertNotIn("--dangerously-skip-permissions", command)

    def test_a_missing_cli_refuses_the_backend(self):
        with mock.patch("orchestration.bridge.spawnable_executable", return_value=""):
            with self.assertRaises(backends.WorkflowError):
                Claude(tempfile.gettempdir())


class TurnTests(unittest.TestCase):
    def test_a_stub_step_runs_and_passes(self):
        agent, (status, result), turns = drive(ECHO_PROGRAM)
        self.assertEqual((status, result), ("passed", "stub passed"))
        self.assertEqual(turns, [agent.session_id])
        self.assertEqual(agent.model_served, "claude-stub-1")

    def test_the_child_gets_one_line_then_eof_and_no_token(self):
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-planted-0000"}):
            agent, _outcome, _turns = drive(ECHO_PROGRAM)
        seen = json.loads(agent.last_message.split("done ", 1)[1].splitlines()[0])
        self.assertEqual(seen["lines"], 1)
        self.assertFalse(seen["key"])

    def test_the_environment_is_an_allowlist(self):
        environment = backends.claude_environment({
            "HOME": "/h", "PATH": "/p", "ANTHROPIC_API_KEY": "k", "GH_TOKEN": "t", "MY_SECRET": "s",
        })
        self.assertEqual(environment, {"HOME": "/h", "PATH": "/p"})

    def test_the_command_carries_model_mode_and_no_prompt(self):
        agent = Claude(
            tempfile.gettempdir(), command=["claude", "-p"], model="claude-haiku-5-5", write=True,
        )
        command = agent.command
        self.assertIn("--model", command)
        self.assertEqual(command[command.index("--model") + 1], "claude-haiku-5-5")
        self.assertEqual(command[command.index("--permission-mode") + 1], "acceptEdits")
        self.assertEqual(command[command.index("--permission-prompts") + 1], "none")
        read_only = Claude(tempfile.gettempdir(), command=["claude", "-p"])
        self.assertEqual(
            read_only.command[read_only.command.index("--permission-mode") + 1], "plan")
        self.assertNotIn("--model", read_only.command)
        self.assertNotIn("hello", " ".join(command))

    def test_a_result_without_a_verdict_fails(self):
        _agent, (status, result), _turns = drive(NO_OUTCOME_PROGRAM)
        self.assertEqual(status, "failed")
        self.assertIn("structured result", result)

    def test_a_later_result_carries_the_verdict_when_the_first_only_announces_agents(self):
        _agent, (status, result), _turns = drive(TWO_RESULTS_PROGRAM)
        self.assertEqual((status, result), ("passed", "late verdict"))

    def test_an_error_result_fails_with_its_text(self):
        _agent, (status, result), _turns = drive(ERROR_PROGRAM)
        self.assertEqual((status, result), ("failed", "model gone"))

    def test_a_stop_request_ends_a_sleeping_child(self):
        flags = iter([False, True])
        calls = {"n": 0}

        def stopped():
            calls["n"] += 1
            return calls["n"] > 2

        _agent, (status, _result), _turns = drive(SLEEP_PROGRAM, stopped=stopped)
        self.assertEqual(status, "stopped")

    def test_the_transcript_is_masked(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "transcript.jsonl"
            drive(ECHO_PROGRAM, prompt="token sk-ant-api03-ABCDEFGHIJKLMNOP1234", transcript=TranscriptWriter(path))
            text = path.read_text(encoding="utf-8")
        self.assertNotIn("sk-ant-api03-ABCDEFGHIJKLMNOP1234", text)


def control_reply(models, extra=None):
    inner = {"models": [{"value": name, "displayName": name.upper()} for name in models],
             "account": {"email": "someone@example.invalid", "organization": "Org"},
             "commands": ["x"]}
    inner.update(extra or {})
    return json.dumps({"type": "control_response",
                       "response": {"subtype": "success", "request_id": "r1", "response": inner}}) + "\n"


class FakeChild:
    def __init__(self, output, returncode=0):
        self.output, self.returncode, self.received = output, returncode, None

    def communicate(self, input=None, timeout=None):
        self.received = input
        return self.output.encode("utf-8"), b""

    def kill(self):
        pass


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        from orchestration import bridge

        self.bridge = bridge
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.executable = self.root / "claude"
        self.executable.write_text("#!/bin/sh\n", encoding="utf-8")
        os.chmod(self.executable, 0o700)

    def read(self, child, **kwargs):
        calls = []

        def spawn(argv, **options):
            calls.append((argv, options))
            return child

        result = self.bridge.listing_reading(
            "claude", spawn=spawn, resolve=lambda name: str(self.executable), **kwargs)
        return result, calls

    def test_a_three_model_stub_fills_the_catalogue_in_reply_order(self):
        child = FakeChild(control_reply(["haiku", "sonnet", "opus"]))
        (models, status, outcome), calls = self.read(child)
        self.assertEqual(models, ["haiku", "sonnet", "opus"])
        self.assertEqual(outcome, self.bridge.LISTING_ANSWERED)
        self.assertEqual(len(calls), 1)

    def test_the_child_receives_exactly_one_line_then_eof(self):
        child = FakeChild(control_reply(["haiku"]))
        self.read(child)
        self.assertEqual(child.received, self.bridge.CLAUDE_CATALOGUE_REQUEST)
        self.assertEqual(child.received.count(b"\n"), 1)

    def test_the_stored_sidecar_keeps_no_account_data(self):
        child = FakeChild(control_reply(["haiku", "sonnet"], {"stored_login_organization_uuid": "u"}))
        payload = self.bridge.agent_catalogue(
            self.root, "claude", refresh=True,
            spawn=lambda argv, **options: child, resolve=lambda name: str(self.executable))
        self.assertEqual(payload["models"], ["haiku", "sonnet"])
        stored = (self.root / "catalogue" / "claude.json").read_text(encoding="utf-8")
        for word in ("@", "account", "organization", "credential", "email"):
            self.assertNotIn(word, stored)

    def test_a_failed_read_keeps_the_previous_measurement(self):
        good = FakeChild(control_reply(["haiku"]))
        self.bridge.agent_catalogue(
            self.root, "claude", refresh=True, spawn=lambda argv, **o: good,
            resolve=lambda name: str(self.executable))
        bad = FakeChild("", returncode=3)
        payload = self.bridge.agent_catalogue(
            self.root, "claude", refresh=True, spawn=lambda argv, **o: bad,
            resolve=lambda name: str(self.executable))
        self.assertEqual(payload["models"], ["haiku"])

    def test_a_reply_with_no_model_is_not_an_answer(self):
        (models, _status, outcome), _calls = self.read(FakeChild(control_reply([])))
        self.assertIsNone(models)
        self.assertEqual(outcome, self.bridge.LISTING_EMPTY)

    def test_claude_has_no_stdin_free_listing_command(self):
        self.assertNotIn("claude", self.bridge.AGENT_MODEL_COMMANDS)

    def test_a_vanished_model_fails_the_step_naming_it(self):
        argv, refusal = backends.select_model("claude", "claude-gone-9", available=["haiku", "sonnet"])
        self.assertIsNone(argv)
        self.assertIn("claude-gone-9", refusal)
        self.assertIn("claude", refusal)
        argv, refusal = backends.select_model("claude", "haiku", available=["haiku"])
        self.assertEqual(argv, ("--model", "haiku"))


class InterfaceRecordTests(unittest.TestCase):
    """`R-OG-32.2`: the interface used is recorded per attempt and shown."""

    def setUp(self):
        from orchestration import state

        self.state = state
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.store = state.Store(self.root)
        self.addCleanup(self.store.close)
        self.run_id = self.store.create("claude", "a request", [("plan", [])])
        _step, self.attempt_id = self.store.claim(self.run_id)

    def test_a_new_attempt_reads_not_recorded(self):
        attempt = self.store.attempt(self.attempt_id)
        self.assertIsNone(attempt["interface"])
        self.assertIsNone(attempt["model_resolved"])

    def test_the_pair_is_stored_and_read_back(self):
        self.store.record_interface(self.attempt_id, "headless stream-json", "claude-opus-5-5")
        attempt = self.store.attempt(self.attempt_id)
        self.assertEqual(attempt["interface"], "headless stream-json")
        self.assertEqual(attempt["model_resolved"], "claude-opus-5-5")

    def test_an_account_shaped_value_is_refused_and_echoed_nowhere(self):
        with self.assertRaises(backends.WorkflowError) as caught:
            self.store.record_interface(self.attempt_id, "headless", "someone@example.invalid")
        self.assertNotIn("someone", str(caught.exception))
        self.assertIsNone(self.store.attempt(self.attempt_id)["model_resolved"])

    def test_the_migration_is_additive_and_idempotent(self):
        import sqlite3

        self.store.close()
        path = self.root / "state.sqlite3"
        connection = sqlite3.connect(path)
        before = {row[1] for row in connection.execute("PRAGMA table_info(attempts)")}
        connection.close()
        self.assertTrue({"interface", "model_resolved"} <= before)
        reopened = self.state.Store(self.root)
        reopened.close()
        connection = sqlite3.connect(path)
        after = {row[1] for row in connection.execute("PRAGMA table_info(attempts)")}
        connection.close()
        self.assertEqual(before, after)

    def test_the_line_names_both_parts_and_a_legacy_attempt_says_not_recorded(self):
        from orchestration.web import views_json

        self.assertEqual(
            views_json.interface_text("headless stream-json", "claude-opus-5-5"),
            "Interface used: headless stream-json · model served: claude-opus-5-5",
        )
        self.assertEqual(views_json.interface_text(None, None), views_json.NOT_RECORDED)
        self.assertEqual(
            views_json.interface_text("acp adapter", None), "Interface used: acp adapter")


class PromptTests(unittest.TestCase):
    def test_the_commit_trailer_follows_the_agent(self):
        self.assertIn("Claude", backends.commit_trailer("claude"))
        self.assertIn("Mistral Vibe", backends.commit_trailer("vibe"))
        self.assertIn("Mistral Vibe", backends.commit_trailer(None))


if __name__ == "__main__":
    unittest.main()
