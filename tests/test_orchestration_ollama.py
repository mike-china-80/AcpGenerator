"""The local model as an agent of the console (`R-OG-73`), and the model name a page sends."""

import http.client
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

for _entry in (Path(__file__).resolve().parent, Path(__file__).resolve().parents[1]):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
from orchestration import backends, bridge, consult  # noqa: E402
from orchestration.state import WorkflowError  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

PROBE = {"version": "0.40.21", "models": [
    {"name": "qwen4:35b-a3b", "size": "37.0 GB", "quantization": "Q4_K_M", "vision": True},
    {"name": "small:7b", "size": "4.0 GB", "quantization": "Q4_0"},
]}


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        patcher = mock.patch.object(bridge, "ollama_probe", return_value=PROBE)
        patcher.start()
        self.addCleanup(patcher.stop)
        context = mock.patch.object(bridge, "ollama_context", return_value=65536)
        context.start()
        self.addCleanup(context.stop)

    def enter(self, model):
        agent = backends.OllamaAcp(
            self.directory.name, command=["vibe-acp"], model=model, home=self.directory.name)
        with mock.patch.object(backends.VibeAcp, "__enter__", lambda self: self):
            return agent.__enter__()

    def test_the_agent_runs_the_model_on_its_own_vibe_home(self):
        agent = self.enter("qwen4:35b-a3b")
        config = (Path(agent.env["VIBE_HOME"]) / "config.toml").read_text(encoding="utf-8")
        self.assertIn('name = "qwen4:35b-a3b"', config)
        self.assertIn('api_base = "http://127.0.0.1:11434/v1"', config)
        self.assertIn("supports_images = true", config)
        self.assertIn("max_context_length = 65536", config)
        self.assertIn('disabled_tools = ["web_search", "web_fetch"]', config)

    def test_no_model_takes_the_first_installed(self):
        self.assertEqual(self.enter(None).model_served, "qwen4:35b-a3b")

    def test_a_model_that_is_not_installed_fails_by_name(self):
        with self.assertRaisesRegex(WorkflowError, "absent:1b"):
            self.enter("absent:1b")

    def test_every_picker_lists_the_installed_models(self):
        self.assertEqual(views_json.model_choices(self.directory.name, "ollama"),
                         ["qwen4:35b-a3b", "small:7b"])
        self.assertEqual(backends.select_model("ollama", "small:7b", available=None)[1], None)

    def test_a_consultation_says_it_stays_on_this_machine(self):
        listed = consult.plan(Path(self.directory.name), {
            "agent": "ollama", "question": "hello?", "pages": ["Ollama"]})
        self.assertTrue(listed["summary"].startswith("This stays on this machine"))


class EncodedNameTests(unittest.TestCase):
    """The page percent-encodes the name; the service must receive the name itself."""

    def test_the_service_receives_the_decoded_name(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / "state"
        seeder.seed(root, runs=1, running=False, questions=False)
        console = server.build_server(root, 0, allow_degraded=True)
        thread = threading.Thread(target=console.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(console.server_close)
        self.addCleanup(console.shutdown)
        with mock.patch.object(server.client, "request", return_value={"code": "ok", "record": {"activity": "running"}}) as sent:
            connection = http.client.HTTPConnection("127.0.0.1", console.server_address[1], timeout=10)
            try:
                connection.request(
                    "POST", "/api/ollama/models/qwen4%3A35b-a3b/action",
                    body=json.dumps({"verb": "measure", "confirm": True}),
                    headers={"Host": console.authority, "Content-Type": "application/json",
                             "Origin": f"http://{console.authority}"})
                response = connection.getresponse()
                status, answer = response.status, json.loads(response.read())
            finally:
                connection.close()
        self.assertEqual(status, 200)
        # The page reloads on `record`; without it the click reads "could not act: ok".
        self.assertEqual(answer["record"], {"activity": "running"})
        self.assertEqual(sent.call_args[0][1]["model"], "qwen4:35b-a3b")

    def test_the_header_of_another_page_says_ollama_is_enabled(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / "state"
        seeder.seed(root, runs=1, running=False, questions=False)
        console = server.build_server(root, 0, allow_degraded=True)
        thread = threading.Thread(target=console.serve_forever, daemon=True)
        with mock.patch.object(bridge, "ollama_probe", return_value=PROBE):
            thread.start()
            self.addCleanup(console.server_close)
            self.addCleanup(console.shutdown)
            connection = http.client.HTTPConnection("127.0.0.1", console.server_address[1], timeout=10)
            try:
                connection.request("GET", "/consult", headers={"Host": console.authority})
                body = connection.getresponse().read().decode("utf-8")
            finally:
                connection.close()
        self.assertIn("Ollama enabled", body)
        self.assertIn('<option value="ollama"', body)


if __name__ == "__main__":
    unittest.main()
