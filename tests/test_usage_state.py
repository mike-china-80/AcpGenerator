"""R-OG-89.1: usage is a value or a reason, never empty, from one function.

Red on v2.9.7: ``vibe``'s refused ``session/start`` was swallowed (the reading said nothing),
``ollama`` had no provider and the Launch page printed a bare ``usage not reported``.
"""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "usage"
NOW = "2026-12-28T12:00:00Z"


def fixture(name):
    text = (FIXTURES / name).read_text(encoding="utf-8")
    return json.loads(text) if name.endswith(".json") else text


def reading(slug, parsed):
    """The stored shape of one reading built from one parsed client answer."""

    windows = parsed["windows"]
    return {"version": bridge.READING_VERSION, "provider": slug,
            "source": bridge.SOURCE_CLI if windows else bridge.NO_SOURCE, "read_at": NOW,
            "windows": windows, "notices": parsed["notices"], "cli_version": "1.0",
            "reason": "" if windows else (parsed.get("reason") or bridge.REFUSAL_NO_READING)}


class FakeChild:
    """A scripted app server: replays fixtures, records the error of a refused call."""

    def __init__(self, replies):
        self.replies, self.alive, self.last_error = list(replies), True, None

    def call(self, method, params=None):
        reply = self.replies.pop(0) if self.replies else None
        if isinstance(reply, dict) and "error" in reply:
            self.last_error = reply["error"]
            return None
        return reply

    def notify(self, *_):
        return True

    def close(self):
        pass


CASES = [
    # (agent, provider, fixture, parser, expected kind)
    ("claude", "anthropic", "claude_reported.txt", lambda t: bridge.parse_status(t), "value"),
    ("claude", "anthropic", "claude_not_reported.txt", lambda t: bridge.parse_status(t), "reason"),
    ("agy", "google", "agy_reported.txt", bridge.parse_agy, "value"),
    ("agy", "google", "agy_not_reported.txt", bridge.parse_agy, "reason"),
    ("codex", "openai", "codex_reported.json", bridge.parse_codex, "value"),
    ("codex", "openai", "codex_not_reported.json", bridge.parse_codex, "reason"),
    ("codex", "openai", "codex_unreadable.json", bridge.parse_codex, "reason"),
    ("vibe", "mistral", "vibe_reported.json", bridge.parse_vibe, "value"),
    ("vibe", "mistral", "vibe_not_reported.json", bridge.parse_vibe, "reason"),
    ("vibe", "mistral", "vibe_unreadable.json", bridge.parse_vibe, "reason"),
]


class UsageStateTests(unittest.TestCase):
    def test_every_client_fixture_gives_a_value_or_a_non_empty_reason(self):
        for agent, provider, name, parser, kind in CASES:
            with self.subTest(fixture=name):
                state = views_json.usage_state(agent, {provider: reading(provider, parser(fixture(name)))})
                self.assertEqual(state["kind"], kind, state)
                self.assertTrue(state["text"].strip(), state)
                self.assertNotEqual(state["text"], "usage not reported")

    def test_a_refused_vibe_session_gives_the_clients_own_reason(self):
        replies = [fixture("vibe_refused.json")]
        child = FakeChild([{"result": {}}, *replies])
        with mock.patch.object(bridge, "_RpcChild", lambda *a, **k: child), \
                mock.patch.object(bridge, "spawnable_executable", lambda name: "/bin/" + name):
            parsed = bridge._rpc_reading("mistral")
        self.assertEqual(parsed["windows"], [])
        self.assertIn("Vibe", parsed["reason"])
        self.assertIn("unauthorized", parsed["reason"])
        self.assertIn("MISTRAL_API_KEY", parsed["reason"])
        state = views_json.usage_state("vibe", {"mistral": reading("mistral", parsed)})
        self.assertEqual(state["kind"], "reason")
        self.assertIn("unauthorized", state["text"])

    def test_a_silent_or_missing_server_says_so(self):
        child = FakeChild([None])
        with mock.patch.object(bridge, "_RpcChild", lambda *a, **k: child), \
                mock.patch.object(bridge, "spawnable_executable", lambda name: "/bin/" + name):
            self.assertIn("no answer", bridge._rpc_reading("openai")["reason"])
        with mock.patch.object(bridge, "spawnable_executable", lambda name: None):
            self.assertIn("not installed", bridge._rpc_reading("mistral")["reason"])

    def test_ollama_reports_no_usage_and_says_so(self):
        state = views_json.usage_state("ollama", {})
        self.assertEqual(state["kind"], "reason")
        self.assertTrue(state["text"].startswith("this client reports no usage"))

    def test_no_reading_and_an_unreadable_file_are_reasons(self):
        self.assertEqual(views_json.usage_state("codex", {})["text"], views_json.NO_READING)
        self.assertEqual(views_json.usage_state("codex", {"openai": "garbage"})["text"],
                         views_json.UNREADABLE_USAGE)


class ServedPagesTests(unittest.TestCase):
    """The two pages print the same sentence for the same reading."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        seeder.seed(self.root, runs=1, running=False, questions=False)
        fixtures.write_host_state(self.root)
        self.refused = ("Vibe's app server refused the usage read at session/start (unauthorized): "
                        "Missing MISTRAL_API_KEY environment variable for mistral provider.")
        self.write("mistral", reading("mistral", {"windows": [], "notices": [], "reason": self.refused}))
        self.write("openai", reading("openai", bridge.parse_codex(fixture("codex_reported.json"))))

    def write(self, slug, payload):
        path = self.root / bridge.USAGE_DIRECTORY / f"{slug}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")

    def launch(self):
        with mock.patch("orchestration.backends.agent_server_command", lambda kind: f"/usr/bin/{kind}"):
            return server.render_launch_page("127.0.0.1:1", "ENFORCED", root=self.root,
                                             roles=(), step_agents=None)

    def providers(self):
        readings = {slug: bridge._reading_payload(self.root, slug) for slug in bridge.PROVIDERS}
        readings = {k: v for k, v in readings.items() if v is not None}
        with mock.patch.object(views_json, "detect_cli", lambda slug, environ=None, home=None: f"/usr/bin/{slug}"):
            return server.render_providers_page({}, readings, "127.0.0.1:1", "ENFORCED")

    def line(self, body, agent):
        match = re.search(rf'<li data-agent-usage="{agent}">(.*?)</li>', body, re.S)
        self.assertIsNotNone(match, agent)
        return match.group(1)

    def test_launch_shows_a_value_or_a_reason_for_every_agent(self):
        body = self.launch()
        for agent in ("claude", "vibe", "codex", "agy", "ollama"):
            line = self.line(body, agent)
            self.assertNotIn("usage not reported", line, agent)
            self.assertRegex(line, r"data-usage-sentence|% used", agent)
        self.assertIn("Missing MISTRAL_API_KEY", self.line(body, "vibe"))
        self.assertIn("this client reports no usage", self.line(body, "ollama"))
        self.assertIn("100% used", self.line(body, "codex"))

    def test_providers_and_launch_print_the_same_sentence_for_vibe(self):
        sentence = re.search(r"data-usage-sentence>([^<]*)<", self.line(self.launch(), "vibe")).group(1)
        self.assertIn(sentence, self.providers())

    def test_the_ollama_page_says_the_same_sentence(self):
        sentence = views_json.usage_state("ollama", {})["text"]
        self.assertTrue(sentence)
        self.assertEqual(server._escape(sentence), server._escape(views_json.NO_USAGE_CLIENTS["ollama"]))


if __name__ == "__main__":
    unittest.main()
