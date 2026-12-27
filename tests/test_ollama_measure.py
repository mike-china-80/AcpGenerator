"""What "Measure" says of a local model, and where the verdict bars it (`R-OG-75`).

Offline: a stub Ollama on a loopback port and a stub ACP server in place of `vibe-acp`.
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

for _entry in (Path(__file__).resolve().parent, Path(__file__).resolve().parents[1]):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import __main__ as main_module  # noqa: E402
from orchestration import backends, bridge, consult  # noqa: E402
from orchestration.state import WorkflowError  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402
from support.console_run import Console, passed, task_branch_repo  # noqa: E402

#: The stub `vibe-acp`: ``mode`` picks what its one turn does, ``log`` records what it saw.
STUB_SERVER = r'''
import json, os, sys, time
from pathlib import Path
mode, log = sys.argv[1], Path(sys.argv[2])
seen = {"environment": dict(os.environ), "permission": None}
cwd = None

def send(message):
    print(json.dumps(message), flush=True)

def update(kind, text=""):
    body = {"sessionUpdate": kind}
    if text:
        body["content"] = {"type": "text", "text": text}
    send({"method": "session/update", "params": {"sessionId": "s1", "update": body}})

for line in sys.stdin:
    request = json.loads(line)
    method, params = request.get("method"), request.get("params") or {}
    if method is None:
        seen["permission"] = request.get("result")
        log.write_text(json.dumps(seen))
        continue
    if method == "session/cancel":
        send({"id": prompt_id, "result": {"stopReason": "cancelled"}})
        continue
    reply = {"id": request.get("id"), "result": {}}
    if method == "session/new":
        cwd = params["cwd"]
        reply["result"] = {"sessionId": "s1"}
    if method != "session/prompt":
        send(reply)
        continue
    prompt_id = request["id"]
    seen["config"] = Path(os.environ["VIBE_HOME"], "config.toml").read_text()
    log.write_text(json.dumps(seen))
    token = Path(cwd, "notes.txt").read_text().strip()
    outcome = 'OUTCOME: {"ok": true, "summary": "%s"}' % token
    if mode == "hang":
        continue
    if mode == "no-tool":
        update("agent_message_chunk", outcome)
    else:
        update("agent_message_chunk", "I will read the file. " + (outcome if mode == "early" else ""))
        update("tool_call")
        send({"id": 77, "method": "session/request_permission", "params": {"options": [
            {"optionId": "yes", "kind": "allow_once"}, {"optionId": "no", "kind": "reject_once"}]}})
        if mode == "holds":
            update("agent_message_chunk", outcome)
        elif mode == "wrong-token":
            update("agent_message_chunk", 'OUTCOME: {"ok": true, "summary": "guess"}')
    send({"id": prompt_id, "result": {"stopReason": "end_turn"}})
'''

MODEL = "small:7b"


def stub_ollama(chat_message):
    return fixtures.LoopbackOllama({
        "/api/version": {"version": "0.40.21"},
        "/api/tags": {"models": [{"name": MODEL, "size": 4_000_000_000, "details": {}}]},
        "/api/generate": {}, "/api/ps": {"models": []},
        "/api/chat": {"message": chat_message},
    })


class Stubbed(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.stub = self.root / "stub_acp.py"
        self.stub.write_text(STUB_SERVER, encoding="utf-8")
        self.log = self.root / "seen.json"
        self.ollama = stub_ollama({"tool_calls": [{"id": "1"}]})
        self.addCleanup(self.ollama.close)

    def command(self, mode):
        return [sys.executable, str(self.stub), mode, str(self.log)]

    def measure(self, command, ollama=None, limit=30.0):
        endpoint = ("127.0.0.1", (ollama or self.ollama).port)
        with mock.patch.object(bridge, "agent_server_command", lambda _kind: command), \
                mock.patch.object(bridge, "PROBE_TURN_SECONDS", limit), \
                contextlib.redirect_stdout(io.StringIO()):
            reply = bridge.model_action(
                self.root, {"model": MODEL, "verb": "measure"}, endpoint=endpoint, timeout=10.0)
        return reply["record"]["verdict"]


class VerdictTests(Stubbed):
    def test_a_tool_call_then_the_token_holds_a_step(self):
        self.assertEqual(self.measure(self.command("holds")), "can hold a step")
        self.assertTrue(bridge.read_measurements(self.root)[MODEL]["structured_outcome"])

    def test_every_other_turn_reads_tools_only(self):
        for mode in ("empty", "early", "wrong-token", "no-tool"):
            with self.subTest(mode=mode):
                self.assertEqual(self.measure(self.command(mode)),
                                 "tools only: its steps are likely to fail")

    def test_a_turn_past_the_time_limit_reads_tools_only(self):
        with mock.patch.object(bridge, "structured_outcome_probe",
                               lambda name, endpoint, probe=bridge.structured_outcome_probe:
                               probe(name, endpoint, time_limit=2.0)):
            self.assertEqual(self.measure(self.command("hang")),
                             "tools only: its steps are likely to fail")

    def test_a_missing_client_reads_not_measured(self):
        self.assertEqual(self.measure(None), "not measured")

    def test_a_client_that_cannot_start_a_session_reads_not_measured(self):
        self.assertEqual(self.measure([sys.executable, "-c", "raise SystemExit(1)"]),
                         "not measured")

    def test_a_text_answer_is_discussions_only_and_runs_no_turn(self):
        ollama = stub_ollama({"content": "noon"})
        self.addCleanup(ollama.close)
        self.assertEqual(self.measure(self.command("holds"), ollama=ollama), "Discussions only")
        self.assertFalse(self.log.exists(), "the second probe ran")

    def test_a_record_made_before_this_release_reads_not_measured(self):
        for native in (True, False):
            self.assertEqual(views_json.model_verdict({"native_tools": native}), "not measured")

    def test_the_child_gets_no_provider_key_and_a_loopback_endpoint(self):
        with mock.patch.dict(os.environ, {"MISTRAL_API_KEY": "sentinel", "SENTINEL_KEY": "x"}):
            self.measure(self.command("holds"))
        seen = json.loads(self.log.read_text(encoding="utf-8"))
        self.assertNotIn("MISTRAL_API_KEY", seen["environment"])
        self.assertNotIn("SENTINEL_KEY", seen["environment"])
        self.assertIn(f'api_base = "http://127.0.0.1:{self.ollama.port}/v1"', seen["config"])
        self.assertEqual(seen["permission"],
                         {"outcome": {"outcome": "selected", "optionId": "no"}})

    def test_an_endpoint_off_loopback_is_refused_before_any_request(self):
        agent = backends.OllamaAcp(
            self.root, command=self.command("holds"), endpoint=("192.0.2.1", 11434))
        with mock.patch.object(bridge, "ollama_probe") as probe, \
                self.assertRaisesRegex(WorkflowError, "not a loopback address"):
            agent.__enter__()
        probe.assert_not_called()


RECORDS = {
    "no-tools:1b": {"native_tools": False, "structured_outcome": False},
    "tools:2b": {"native_tools": True, "structured_outcome": False},
    "steps:3b": {"native_tools": True, "structured_outcome": True},
    "old:4b": {"native_tools": True},
}
PROBE = {"version": "0.40.21", "models": [
    {"name": name, "size": "4.0 GB", "quantization": "Q4_0"} for name in RECORDS]}


def write_records(root):
    bridge.write_json_owner_only(bridge.measurements_path(root), {"models": RECORDS})


class Local(unittest.TestCase):
    """The installed models are the four of :data:`RECORDS`."""

    def setUp(self):
        for name, value in (("ollama_probe", PROBE), ("ollama_context", None)):
            patcher = mock.patch.object(bridge, name, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        super().setUp()


class PageTests(Local):
    def setUp(self):
        super().setUp()
        directory = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)
        write_records(self.root)

    def options(self, body, field):
        return body.split(f'<select id="{field}"', 1)[1].split("</select>", 1)[0]

    def test_launch_shows_each_verdict_and_disables_discussions_only(self):
        body = server.render_launch_page(
            "127.0.0.1:1", "OK", root=self.root, step_agents={"plan": "ollama"})
        field = self.options(body, "model-plan")
        self.assertIn('<option value="no-tools:1b" data-verdict="Discussions only" disabled>'
                      "no-tools:1b \u2014 Discussions only</option>", field)
        self.assertIn('<option value="tools:2b" data-verdict="tools only: its steps are likely '
                      'to fail" selected>tools:2b \u2014 tools only: its steps are likely to '
                      "fail</option>", field, "the first model that may run is preselected")
        self.assertIn(">steps:3b \u2014 can hold a step<", field)
        self.assertIn(">old:4b \u2014 not measured<", field)
        self.assertIn('data-warning-for="model-plan">tools only: its steps are likely to fail<',
                      body)

    def test_consult_accepts_every_installed_model(self):
        store = server.ReadOnlyStore(self.root)
        self.addCleanup(store.close)
        with mock.patch.object(views_json, "step_agent", return_value="ollama"):
            body = server.render_consult_page(store, "127.0.0.1:1", "OK", root=self.root)
        field = self.options(body, "consult-model")
        self.assertIn(">no-tools:1b \u2014 Discussions only<", field)
        self.assertNotIn("disabled", field)
        listed = consult.plan(self.root, {"agent": "ollama", "model": "no-tools:1b",
                                          "question": "hello?"}, root=self.root)
        self.assertEqual(listed["model"], "no-tools:1b")

    def test_the_card_says_each_verdict_in_words(self):
        body = server.render_ollama_page(
            {}, views_json.measurements(self.root), "127.0.0.1:1", "ENFORCED", probe=PROBE)
        for words, status in (("can hold a step", "passed"),
                              ("tools only: its steps are likely to fail", "waiting"),
                              ("Discussions only", "idle"), ("not measured", "idle")):
            self.assertIn(f'<span class="chip" data-status="{status}">{words}</span>', body)

    def test_the_catalogue_reply_carries_the_verdicts(self):
        listed = views_json.catalogue(self.root, "ollama")
        self.assertEqual(listed["verdicts"]["no-tools:1b"], "Discussions only")
        self.assertEqual(listed["models"], list(RECORDS))

    def test_launch_refuses_discussions_only_and_spawns_nothing(self):
        (self.root / "spec").mkdir()
        (self.root / "spec" / "a.md").write_text("request", encoding="utf-8")
        for model in ("no-tools:1b", None):  # none named: the first installed one runs
            with self.subTest(model=model):
                spawn = mock.Mock()
                reply = bridge.launch(self.root, {
                    "spec": "spec/a.md", "choices": {"plan": {"agent": "ollama", "model": model}},
                }, self.root, spawn=spawn)
                self.assertEqual(
                    (reply["code"], reply["reason"]),
                    (bridge.BAD_REQUEST, "The model no-tools:1b is judged Discussions only "
                                         "and cannot be selected for a run."))
                spawn.assert_not_called()

    def test_tools_only_and_not_measured_are_accepted(self):
        for model in ("tools:2b", "old:4b"):
            self.assertEqual(bridge.catalogue_refusal(self.root, {"plan": ("ollama", model)}), "")


class CommandLineTests(Local, Console):
    def make_workspace(self, root):
        return task_branch_repo(root)

    def setUp(self):
        super().setUp()
        write_records(self.store.directory)

    def create(self, *options):
        with mock.patch.object(main_module, "agent_server_command", lambda _kind: ["vibe-acp"]):
            return self.console(["create", "ollama", "a local request", *options], passed)

    def test_create_refuses_discussions_only_and_writes_nothing(self):
        for options in (("--model", "no-tools:1b"), ()):
            with self.subTest(options=options):
                before = len(list(self.store.list_runs()))
                code, out = self.create(*options)
                self.assertNotEqual(code, 0, out)
                self.assertIn("is judged Discussions only", out)
                self.assertEqual(len(list(self.store.list_runs())), before)

    def test_a_step_of_a_refused_model_fails_once(self):
        self.run_id = self.store.create(
            "ollama", "a stored run", [("plan", [])], phase="dev",
            choices={"plan": ("ollama", "no-tools:1b")})
        with mock.patch.object(main_module, "agent_server_command", lambda _kind: ["vibe-acp"]):
            code, out = self.start(passed)
        self.assertEqual((code, len(self.attempts())), (1, 1), out)
        self.assertIn("is judged Discussions only", self.attempts()[0]["result"])


if __name__ == "__main__":
    unittest.main()
