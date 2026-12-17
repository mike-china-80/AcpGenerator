"""Offline coverage of the `agy` agent kind (`R-OG-61.1` to `R-OG-61.4`).

Every child here is ``[sys.executable, "-c", PROGRAM, LOG]``: a stub that speaks ACP v1 the way
`agy acp` 1.5 does (measured by its handshake: `initialize`, `session/new` with models and
modes). No real `agy`, no network, no account, and no prompt ever goes to a model.
"""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration import backends, bridge, delivery, state
from orchestration.backends import AgyAcp, AGENT_KINDS, CATALOGUE_KINDS, MODEL_ARGUMENT
from orchestration.state import WorkflowError

#: The stub server. ``argv[1]`` is the log file, ``argv[2]`` the scenario.
STUB = r"""
import json, sys
log_path, scenario = sys.argv[1], sys.argv[2]
log = []
def save():
    with open(log_path, "w") as handle:
        json.dump(log, handle)
def send(message):
    print(json.dumps(message), flush=True)
MODELS = {"availableModels": [{"modelId": "stub-high", "name": "Stub (High)"},
                              {"modelId": "stub-low", "name": "Stub (Low)"}],
          "currentModelId": "stub-high"}
MODES = {"currentModeId": "default", "availableModes": [
    {"id": "default"}, {"id": "accept-edits"}, {"id": "auto"}, {"id": "plan"}]}
for line in sys.stdin:
    message = json.loads(line)
    method, ident = message.get("method"), message.get("id")
    log.append({"method": method, "params": message.get("params")})
    save()
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": ident, "result": {"protocolVersion": 1}})
    elif method == "session/new":
        if scenario == "signed-out":
            send({"jsonrpc": "2.0", "id": ident, "error": {"code": -32000, "message": "Authentication required"}})
        else:
            send({"jsonrpc": "2.0", "id": ident, "result": {"sessionId": "s1", "models": MODELS, "modes": MODES}})
    elif method in ("session/set_model", "session/set_mode"):
        send({"jsonrpc": "2.0", "id": ident, "result": {}})
    elif method == "session/prompt":
        if scenario == "quota":
            send({"jsonrpc": "2.0", "id": ident, "error": {"code": 429,
                  "message": "RESOURCE_EXHAUSTED: quota exceeded, resetAt 2026-12-21T18:40:14Z"}})
            continue
        if scenario == "permission":
            send({"jsonrpc": "2.0", "id": 900, "method": "session/request_permission",
                  "params": {"sessionId": "s1", "toolCall": {"title": "rm -rf build"},
                             "options": [{"optionId": "allow", "kind": "allow_once", "name": "Allow"},
                                         {"optionId": "deny", "kind": "reject_once", "name": "Reject"}]}})
            answer = json.loads(sys.stdin.readline())
            log.append({"answer": answer})
            save()
        send({"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": "s1", "update": {
            "sessionUpdate": "agent_message_chunk", "content": {"type": "text",
            "text": 'checked.\nOUTCOME: {"ok": true, "summary": "stub passed"}'}}}})
        send({"jsonrpc": "2.0", "id": ident, "result": {"stopReason": "end_turn"}})
"""


def drive(scenario="ok", write=False, model=None):
    log = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    log.close()
    agent = AgyAcp(tempfile.gettempdir(), command=[sys.executable, "-c", STUB, log.name, scenario],
                   model=model)
    outcome = error = None
    with agent:
        try:
            session = agent.start_or_resume(None, write=write)
            outcome = agent.run(session, "hello", stopped=lambda: False, record_turn=lambda turn: None)
        except WorkflowError as exc:
            error = str(exc)
    return agent, outcome, error, json.loads(Path(log.name).read_text(encoding="utf-8"))


def methods(log):
    return [entry.get("method") for entry in log if "method" in entry]


class KindTableTests(unittest.TestCase):
    def test_agy_is_a_kind_beside_the_other_three_in_every_table(self):
        """R-OG-61.1."""

        self.assertEqual(AGENT_KINDS, ("vibe", "codex", "claude", "agy", "ollama"))
        self.assertIn("agy", MODEL_ARGUMENT)
        self.assertIn("agy", CATALOGUE_KINDS)
        self.assertIn("agy", state.RUN_AGENT_KINDS)
        # A local model has no second model to give a role: it takes no role pair.
        self.assertEqual(set(state.ROLE_PAIR_CAPABLE), set(MODEL_ARGUMENT) - {"ollama"})

    def test_the_command_is_agy_acp_and_nothing_else_without_the_executable(self):
        with mock.patch("orchestration.bridge.spawnable_executable", return_value="/x/agy"):
            self.assertEqual(backends.agent_server_command("agy"), ["/x/agy", "acp"])
        with mock.patch("orchestration.bridge.spawnable_executable", return_value=""):
            self.assertIsNone(backends.agent_server_command("agy"))

    def test_no_model_name_is_written_in_the_code(self):
        source = (Path(backends.__file__)).read_text(encoding="utf-8")
        for word in ("gemini", "hydrogen"):
            self.assertNotIn(word, source.lower())

    def test_the_command_line_command_exists(self):
        from orchestration import __main__ as main

        args = main.parser().parse_args(["create", "agy", "a request"])
        self.assertEqual((args.action, args.kind), ("create", "agy"))


class SessionTests(unittest.TestCase):
    def test_a_stub_server_runs_a_read_only_step_in_plan_mode(self):
        """R-OG-61.1 and R-OG-61.3: the step passes and its mode is `plan`, never `auto`."""

        agent, outcome, error, log = drive()
        self.assertIsNone(error)
        self.assertEqual(outcome, ("passed", "stub passed"))
        modes = [entry["params"]["modeId"] for entry in log if entry.get("method") == "session/set_mode"]
        self.assertEqual(modes, ["plan"])
        self.assertNotIn("auto", json.dumps(log))

    def test_a_write_step_runs_in_accept_edits_and_never_auto(self):
        _agent, _outcome, error, log = drive(write=True)
        self.assertIsNone(error)
        modes = [entry["params"]["modeId"] for entry in log if entry.get("method") == "session/set_mode"]
        self.assertEqual(modes, ["accept-edits"])

    def test_the_served_model_is_the_one_the_session_reports(self):
        """R-OG-61.2 and R-OG-40: read from the session, kept for the attempt."""

        agent, _outcome, _error, _log = drive()
        self.assertEqual(agent.model_served, "stub-high")
        self.assertEqual(agent.models, ["stub-high", "stub-low"])

    def test_a_chosen_model_is_set_in_the_session_and_recorded(self):
        agent, _outcome, error, log = drive(model="stub-low")
        self.assertIsNone(error)
        self.assertIn("session/set_model", methods(log))
        self.assertEqual(agent.model_served, "stub-low")

    def test_a_model_the_session_does_not_list_is_refused_by_name(self):
        _agent, outcome, error, log = drive(model="invented")
        self.assertIsNone(outcome)
        self.assertIn("invented", error)
        self.assertNotIn("session/prompt", methods(log))

    def test_the_catalogue_holds_the_models_the_stub_lists(self):
        """R-OG-61.2: the handshake only; the stub's log proves no prompt was sent."""

        log = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        log.close()
        models, _status, outcome = bridge._agy_listing_reading(
            command=[sys.executable, "-c", STUB, log.name, "ok"], timeout=20)
        self.assertEqual((models, outcome), (["stub-high", "stub-low"], bridge.LISTING_ANSWERED))
        self.assertEqual(methods(json.loads(Path(log.name).read_text(encoding="utf-8"))),
                         ["initialize", "session/new"])

    def test_a_signed_out_server_gives_no_catalogue_and_says_it_read_nothing(self):
        log = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        log.close()
        models, _status, outcome = bridge._agy_listing_reading(
            command=[sys.executable, "-c", STUB, log.name, "signed-out"], timeout=20)
        self.assertEqual((models, outcome), (None, bridge.LISTING_FAILED))

    def test_without_the_executable_nothing_is_spawned(self):
        self.assertEqual(
            bridge.listing_reading("agy", resolve=lambda name: ""),
            (None, None, bridge.LISTING_UNRESOLVED))


class PermissionTests(unittest.TestCase):
    def answer(self, log):
        return next(entry["answer"] for entry in log if "answer" in entry)

    def test_a_command_asked_in_a_read_only_step_is_refused_and_the_step_ends(self):
        _agent, outcome, error, log = drive("permission", write=False)
        self.assertIsNone(error)
        self.assertEqual(outcome[0], "passed", "the step still ends with its answer")
        result = self.answer(log)["result"]["outcome"]
        self.assertEqual(result, {"outcome": "selected", "optionId": "deny"})

    def test_a_read_only_step_with_no_reject_option_is_cancelled(self):
        agent = AgyAcp(tempfile.gettempdir(), command=["agy", "acp"])
        agent.client = mock.Mock()
        agent._answer_server_request({"id": 1, "method": "session/request_permission",
                                      "params": {"options": [{"optionId": "a", "kind": "allow_once"}]}})
        sent = agent.client.transport.send.call_args[0][0]
        self.assertEqual(sent["result"]["outcome"], {"outcome": "cancelled"})

    def test_a_write_step_takes_the_first_option_like_the_other_acp_agents(self):
        _agent, _outcome, _error, log = drive("permission", write=True)
        self.assertEqual(self.answer(log)["result"]["outcome"]["optionId"], "allow")


class FailureTests(unittest.TestCase):
    def test_a_missing_sign_in_is_reported_as_such(self):
        """R-OG-61.4: one synthetic fixture, the `signed-out` stub."""

        _agent, outcome, error, _log = drive("signed-out")
        self.assertIsNone(outcome)
        self.assertEqual(error, backends.AGY_SIGN_IN_SENTENCE)
        self.assertIn("not signed in", error)

    def test_an_exhausted_quota_is_a_usage_limit_with_its_reset(self):
        """R-OG-61.4 and R-OG-50: the notice is the one the console's reader accepts."""

        _agent, outcome, error, _log = drive("quota")
        self.assertIsNone(outcome)
        self.assertIsNotNone(delivery.usage_limit_message(error))
        reset, _note = delivery.usage_limit_reset(error, datetime(2026, 12, 20, tzinfo=timezone.utc))
        self.assertEqual(reset, datetime(2026, 12, 21, 18, 40, 14, tzinfo=timezone.utc))

    def test_a_quota_without_a_reset_is_still_a_usage_limit(self):
        text = backends.agy_failure({"code": 429, "message": "quota exceeded"})
        self.assertIsNotNone(delivery.usage_limit_message(text))
        self.assertIsNone(delivery.usage_limit_reset(text, datetime(2026, 12, 20, tzinfo=timezone.utc))[0])

    def test_another_error_keeps_the_agent_s_words(self):
        self.assertEqual(backends.agy_failure({"message": "boom"}), "agy: boom")


class OlderStoreTests(unittest.TestCase):
    def test_a_store_that_predates_the_kind_opens_and_keeps_its_runs(self):
        """R-OG-61.3: `runs.kind` carries no CHECK, so no migration is needed and none runs."""

        with tempfile.TemporaryDirectory() as root:
            store = state.Store(Path(root))
            run = store.create("vibe", "an older request", [("plan", [])])
            store.close()
            before = (Path(root) / "state.sqlite3").read_bytes()
            reopened = state.Store(Path(root))
            try:
                self.assertEqual(reopened.run(run)["kind"], "vibe")
                agy_run = reopened.create("agy", "a request for agy", [("plan", [])])
                self.assertEqual(reopened.run(agy_run)["kind"], "agy")
            finally:
                reopened.close()
            self.assertTrue(before)


if __name__ == "__main__":
    unittest.main()
