""""Test" reads and stores each provider's models, and the card says what the client reports
(`R-OG-78`), on synthetic vibe 3.2.2 and 3.2.9 outputs."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orchestration import backends, bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402
from support import web_fixtures as fixtures  # noqa: E402

FIXTURES = REPO_ROOT / "tests" / "fixtures" / "vibe"
NEWEST = ["mistral-large-4-0", "mistral-5-0-flash", "mistral-5-0-nano", "zai-glm-5-3",
          "zai-glm-5-3-flash", "deepseek-v4-1-flash-1017"]


def fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class ClaudeListing:
    """A claude child answering the one control line of the catalogue read."""

    def __init__(self, *models):
        self.models, self.calls = models, []

    def __call__(self, argv, **_kwargs):
        self.calls.append(argv)
        reply = json.dumps({"type": "control_response", "response": {"response": {
            "models": [{"value": name} for name in self.models]}}}).encode("utf-8")

        class Child:
            returncode = 0

            def communicate(self, input=None, timeout=None):
                return reply, b""

        return Child()


class Home(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name) / "home"
        self.root = Path(directory.name) / "state"
        self.root.mkdir(parents=True)
        # Test reads the usage too (`R-OG-96.3`); these tests are about the models.
        patcher = mock.patch.object(bridge, "probe_usage")
        self.usage_read = patcher.start()
        self.addCleanup(patcher.stop)

    def cache(self, version):
        path = self.home.joinpath(*bridge.AGENT_MODEL_FILES["vibe"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(fixture(f"model_catalog_cache_{version}.json")),
                        encoding="utf-8")
        return path

    def ask(self, slug, spawn=None, resolve=None):
        return bridge.provider_action(
            self.root, {"provider": slug, "verb": "test"}, home=self.home,
            spawn=spawn or (lambda *a, **k: self.fail("a child was started")),
            resolve=resolve or (lambda _name: sys.executable))

    def page(self, readings=None):
        snapshot = {"providers": {slug: {"installed": True} for slug in bridge.PROVIDERS}}
        return server.render_providers_page(
            snapshot, readings or {}, "127.0.0.1:1", "ENFORCED",
            catalogues=views_json.provider_catalogues(self.root))


class TestReadsAndStores(Home):
    def test_vibe_stores_the_newest_list_and_the_card_counts_it(self):
        for version, names in (("3_2_2", ["mistral-large-latest", "devstral-latest"]),
                               ("3_2_9", NEWEST)):
            with self.subTest(version=version):
                self.cache(version)
                reply = self.ask("mistral")
                self.assertEqual((reply["code"], reply["count"], reply["models"]),
                                 (bridge.OK, len(names), names))
                self.assertEqual(backends.catalogue_models(self.root, "vibe"), names)
                self.assertIn(f"{len(names)} models detected.", self.page())
        self.assertIn("<li>mistral-large-4-0 (recommended)</li>", self.page())
        self.assertNotIn("<li>mistral-large-4</li>", self.page())

    def test_claude_is_read_by_its_listing_and_no_models_command(self):
        spawn = ClaudeListing("opus", "sonnet")
        reply = self.ask("anthropic", spawn=spawn)
        self.assertEqual((reply["code"], reply["count"]), (bridge.OK, 2), reply)
        self.assertNotIn("models", spawn.calls[0][1:])

    def test_a_test_reads_the_usage_again_too(self):
        self.cache("3_2_9")
        self.ask("mistral")
        self.assertEqual(self.usage_read.call_args.args[1], {"provider": "mistral", "confirm": True})

    def test_codex_is_read_from_its_cache(self):
        path = self.home.joinpath(*bridge.AGENT_MODEL_FILES["codex"])
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"models": [{"slug": "gpt-a", "visibility": "list"}]}),
                        encoding="utf-8")
        self.assertEqual(self.ask("openai")["models"], ["gpt-a"])

    def test_a_failed_read_names_the_source_and_keeps_the_old_list(self):
        path = self.cache("3_2_9")
        read_at = self.ask("mistral")["read_at"]
        path.unlink()
        reply = self.ask("mistral")
        self.assertEqual(reply["code"], bridge.NO_VALUE)
        self.assertEqual(reply["reason"], "~/.vibe/model_catalog_cache.json was not found.")
        self.assertEqual((reply["models"], reply["read_at"]), (NEWEST, read_at))

    def test_a_cache_dated_beyond_the_clock_is_refused_not_raised(self):
        path = self.cache("3_2_9")
        data = json.loads(path.read_text(encoding="utf-8"))
        for entry in data.values():
            entry["stored_at_timestamp"] = 1e18
        path.write_text(json.dumps(data), encoding="utf-8")
        reply = self.ask("mistral")
        self.assertEqual(reply["code"], bridge.NO_VALUE, reply)
        self.assertIn("is not a readable model list", reply["reason"])

    def test_a_client_that_is_not_installed_and_one_without_a_source(self):
        self.assertEqual(self.ask("qwen", resolve=lambda _n: "")["reason"], "Not installed.")
        for slug in ("qwen", "kimi"):
            self.assertEqual(self.ask(slug)["reason"],
                             "no agent; no verified model source; nothing stored")

    def test_openrouter_says_no_agent_uses_its_list(self):
        with mock.patch.object(bridge, "listing_reading",
                               return_value=(["openrouter/a"], 0, bridge.LISTING_ANSWERED)):
            self.assertEqual(self.ask("openrouter")["count"], 1)
        self.assertIn("1 models detected. No agent of this console uses this list.", self.page())


class DefaultModelTests(Home):
    def stored(self, models, recommended):
        bridge.write_json_owner_only(backends.catalogue_path(self.root, "vibe"), {
            "version": backends.CATALOGUE_VERSION, "kind": "vibe", "read_at": "x",
            "source": "stub", "models": models, "recommended": recommended})
        return views_json.default_model("vibe", self.root)

    def test_recommended_then_the_table_then_the_first(self):
        self.assertEqual(views_json.default_model("vibe", self.root), "mistral-large-latest")
        self.assertEqual(self.stored(["a", "b"], ["b"]), "b")
        self.assertEqual(self.stored(["a", "mistral-large-latest"], []), "mistral-large-latest")
        self.assertEqual(self.stored(["a", "b"], []), "a")

    def test_after_one_test_every_picker_offers_the_list(self):
        for patcher in (
                mock.patch.object(backends, "agent_server_command", lambda _kind: ["agent"]),
                mock.patch.object(views_json, "_installed_local_models", return_value=[])):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.cache("3_2_9")
        running = fixtures.RunningServer(runs=1)
        self.addCleanup(running.close)
        self.root = running.root
        self.ask("mistral")
        option = ('<option value="mistral-large-4-0" selected>'
                  'mistral-large-4-0 (recommended)</option>')
        for route in ("/launch", "/consult"):
            body = running.get(route)[2]
            body = body.decode("utf-8") if isinstance(body, bytes) else body
            self.assertIn(option, body, route)
            for name in NEWEST:
                self.assertIn(f'<option value="{name}"', body, route)
            self.assertNotIn('value="mistral-large-latest"', body, route)
        self.assertEqual(views_json.model_choices(self.root, "vibe"), NEWEST)


class RouteTests(Home):
    """The write route hands the page what it renders (`R-OG-78.4`)."""

    def post(self, reply):
        running = fixtures.RunningServer(runs=1)
        self.addCleanup(running.close)
        with mock.patch.object(server.client, "request", return_value=reply):
            status, _headers, body = running.request(
                "POST", "/api/providers/mistral/action",
                headers={"Content-Type": "application/json", "Origin": running.origin},
                body=json.dumps({"verb": "test", "confirm": True}))
        return status, json.loads(body)

    def test_the_list_and_its_source_reach_the_page(self):
        listed = {"models": ["a"], "recommended": ["a"], "source": "s", "read_at": "t"}
        status, body = self.post({"code": bridge.OK, "count": 1, **listed})
        self.assertEqual(status, 200, body)
        self.assertEqual({key: body[key] for key in listed}, listed)

    def test_a_failed_read_keeps_the_date_of_the_old_list(self):
        status, body = self.post({"code": bridge.NO_VALUE, "reason": "gone.", "read_at": "t"})
        self.assertEqual((status, body["error"], body["read_at"]), (502, "gone.", "t"))


class CardPlanTests(Home):
    def card(self, version):
        parsed = bridge.parse_vibe(fixture(f"account_read_{version}.json"))
        reading = {"source": "cli status", "read_at": "2026-12-27T00:00:00Z",
                   "cli_version": version, **parsed}
        page = self.page({"mistral": reading})
        self.assertNotIn("sentinel-identity", json.dumps(parsed) + page)
        return page

    def test_the_plan_and_pay_as_you_go_beside_the_authentication(self):
        page = self.card("3_2_9")
        self.assertIn("Authentication: api_key.", page)
        self.assertIn("Plan: Vibe Pro. Pay-as-you-go: off.", page)

    def test_what_the_server_does_not_report_says_so(self):
        self.assertIn("Plan: not given by the client. Pay-as-you-go: not given by the client.", self.card("3_2_2"))


if __name__ == "__main__":
    unittest.main()
