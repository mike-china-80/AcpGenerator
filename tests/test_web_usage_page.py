"""One page-wide "Read usage", a reading on every load, a bar per window (`R-OG-39`).

Offline: the served page is rendered from a synthetic reading sidecar, and the
script is read as text. There is no JS runtime in the suite, so the script's
behaviour is asserted through its contract (what it posts, with what body, from
which function) and through two plants that each redden a check:

* a second "Read usage" control on the served page (`R-OG-39.6`);
* a script whose reading on load is gone (`R-OG-39.6`).
"""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from unittest import mock  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"
PROVIDERS = ("anthropic", "google", "openai", "mistral", "openrouter", "qwen", "kimi")

#: The window of the operator's own line (`R-OG-39.5`), as the reading stores it.
SESSION_WINDOW = {
    "name": "Current session", "percent": 25, "reset": "Dec 14, 1am (Europe/Brussels)",
    "reset_at": "2026-12-14T00:00:00Z", "exhausted": False, "refused": "",
}
WEEK_WINDOW = {
    "name": "Current week (all models)", "percent": 60, "reset": "",
    "reset_at": "", "exhausted": False, "refused": "",
}


def script():
    return (ASSETS / "app.js").read_text(encoding="utf-8")


def function_body(source, name):
    """The text of ``function name(`` up to its closing line at two-space indent."""

    start = source.index(f"function {name}(")
    end = source.index("\n  }\n", start) + len("\n  }\n")
    return source[start:end]


def read_usage_controls(body):
    """Every control that reads usage: a `data-action="usage"` button or the label."""

    buttons = re.findall(r"<button\b[^>]*>(.*?)</button>", body, re.S)
    labelled = [text for text in buttons if text.strip() == "Read usage"]
    verbs = re.findall(r'<button\b[^>]*data-action="usage"[^>]*>', body)
    return max(len(labelled), len(verbs))


def reads_on_load(source):
    """True when the script reads every provider on load, with no confirm and no click."""

    if "function primeUsage()" not in source:
        return False
    called = re.findall(r"^\s*primeUsage\(\);$", source, re.M)
    # Changed for R-OG-52.5: the Auto-refresh of the Providers page reads again through the
    # same function, so it is called twice: once at load (four spaces of indent, inside the
    # `if` that tests for the cards) and once by the poll, behind its 30-second gate.
    on_load = re.findall(r"^    primeUsage\(\);$", source, re.M)
    body = function_body(source, "primeUsage")
    return (
        len(called) == 2
        and len(on_load) == 1
        and "/usage" in body
        and "confirm" not in body
        and 'querySelectorAll("article[data-provider]")' in body
    )


def write_reading(root, slug, windows):
    path = Path(root) / bridge.USAGE_DIRECTORY / f"{slug}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "version": bridge.READING_VERSION, "provider": slug,
        "source": bridge.SOURCE_CLI, "read_at": "2026-12-13T09:00:00Z",
        "windows": windows, "notices": [], "cli_version": "2.1.341", "reason": "",
    }), encoding="utf-8")


class ServedPageTests(unittest.TestCase):
    """`R-OG-39.1`, `39.3`, `39.5`: the one control, and a bar per window."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        fixtures.write_host_state(self.root)

    def page(self, service=(server.SERVICE_AVAILABLE, "")):
        return server.render_providers_page(
            views_json.host_snapshot(self.root), views_json.usage_readings(self.root),
            "127.0.0.1:1", "ENFORCED", service=service,
        )

    def test_the_page_carries_exactly_one_read_usage_and_no_card_has_one(self):
        body = self.page()
        self.assertEqual(read_usage_controls(body), 1)
        self.assertEqual(body.count('data-action="usage"'), 1)
        for slug in PROVIDERS:
            card = body.split(f'data-provider="{slug}"', 1)[1].split("</article>", 1)[0]
            self.assertNotIn("Read usage", card, slug)
            self.assertNotIn('data-action="usage"', card, slug)

    def test_the_one_control_reads_every_provider_through_the_usage_row(self):
        body = self.page()
        control = re.search(r'<button[^>]*data-action="usage"[^>]*>', body).group(0)
        self.assertIn('data-scope="providers"', control)
        self.assertIn('data-route="/api/providers/{id}/usage"', control)
        self.assertNotIn("disabled", control)

    def test_a_service_that_cannot_act_disables_the_one_control_with_its_reason(self):
        body = self.page(service=(server.SERVICE_UNAVAILABLE, "no write service here"))
        self.assertEqual(read_usage_controls(body), 1)
        self.assertIn("Disabled: no write service here", body)

    def test_a_window_of_the_operators_line_draws_a_bar_at_25_with_its_reset(self):
        write_reading(self.root, "anthropic", [SESSION_WINDOW, WEEK_WINDOW])
        body = self.page()
        card = body.split('data-provider="anthropic"', 1)[1].split("</article>", 1)[0]
        bars = re.findall(r'<meter[^>]*\bvalue="(\d+)"', card)
        self.assertEqual(bars, ["25", "60"], "one bar per window, filled to its percentage")
        self.assertIn("Current session: 25% used", card)
        self.assertIn('data-utc="2026-12-14T00:00:00Z"', card)
        self.assertNotIn("style=", card, "the fill is the value, never an inline style")

    def test_a_card_with_no_reading_draws_no_bar_and_says_why(self):
        body = self.page()
        self.assertNotIn("<meter", body)
        self.assertIn("usage-none", body)

    def test_the_label_of_a_window_stays_text(self):
        window = dict(SESSION_WINDOW, name="<script>alert(1)</script>")
        write_reading(self.root, "anthropic", [window])
        body = self.page()
        self.assertNotIn("<script>alert(1)", body)
        self.assertIn("&lt;script&gt;", body)


class ScriptContractTests(unittest.TestCase):
    """`R-OG-39.1`, `39.2`, `39.3`, SEC-39a/b/f: what the script posts and how it draws."""

    def test_every_load_reads_every_provider_without_a_confirmation(self):
        source = script()
        self.assertTrue(reads_on_load(source))
        body = function_body(source, "primeUsage")
        self.assertIn("renderUsage(slug, reply.summary)", body,
                      "the card shows the reading when it arrives")

    def test_the_click_confirms_and_asks_each_provider_once(self):
        body = function_body(script(), "readAllUsage")
        self.assertEqual(body.count("window.fetch("), 1, "one request per card of the loop")
        self.assertIn('querySelectorAll("article[data-provider]")', body)
        self.assertIn("confirm: true", body)
        self.assertIn('/usage"', body)

    def test_the_page_wide_scope_opens_the_confirmation_and_then_reads_all(self):
        source = script()
        self.assertIn('pending.scope === "providers"', source)
        self.assertIn("readAllUsage();", source)

    def test_a_window_is_a_meter_with_value_attributes_and_no_inline_style(self):
        body = function_body(script(), "windowNode")
        for attribute in ('"min"', '"max"', '"value"'):
            self.assertIn(f"setAttribute({attribute}", body)
        self.assertNotIn("style", body)
        self.assertNotIn("innerHTML", body)

    def test_a_read_that_states_no_window_never_blanks_the_card(self):
        body = function_body(script(), "renderUsage")
        self.assertRegex(
            body, r"if \(!box \|\| !reading \|\| !\(reading\.windows \|\| \[\]\)\.length\) \{\s+return;")

    def test_the_script_writes_provider_text_only_through_text_content(self):
        source = script()
        for sink in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write"):
            self.assertNotIn(sink, source)

    def test_a_theme_query_is_a_one_shot_override_of_an_offered_id(self):
        source = script()
        body = function_body(source, "offeredTheme")
        self.assertIn("theme.options", body)
        self.assertNotIn("setItem", body, "the override is never stored")
        self.assertIn("offeredTheme() || storedTheme()", source)

    def test_the_stylesheet_adds_the_bar_and_the_csp_stays_closed(self):
        css = (ASSETS / "app.css").read_text(encoding="utf-8")
        self.assertIn(".usage-meter", css)
        self.assertIn("style-src 'self'", server.CSP_LITERAL)
        self.assertNotIn("unsafe-inline", server.CSP_LITERAL)


class PlantTests(unittest.TestCase):
    """`R-OG-39.6`: each plant reddens the check it targets."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / "state"
        root.mkdir()
        fixtures.write_host_state(root)
        self.body = server.render_providers_page(
            views_json.host_snapshot(root), {}, "127.0.0.1:1", "ENFORCED",
            service=(server.SERVICE_AVAILABLE, ""),
        )

    def test_a_second_read_usage_control_reddens_the_one_control_check(self):
        self.assertEqual(read_usage_controls(self.body), 1)
        planted = self.body.replace(
            "</article>",
            '<button type="button" class="action" data-action="usage" data-scope="provider"'
            ' data-name="anthropic" data-route="/api/providers/anthropic/usage">Read usage'
            "</button></article>", 1,
        )
        self.assertNotEqual(planted, self.body)
        self.assertEqual(read_usage_controls(planted), 2, "the check sees the second control")

    def test_a_script_that_stops_reading_on_load_reddens_the_on_load_check(self):
        source = script()
        self.assertTrue(reads_on_load(source))
        without_call = re.sub(r"^\s*primeUsage\(\);$", "", source, flags=re.M)
        self.assertNotEqual(without_call, source)
        self.assertFalse(reads_on_load(without_call), "no call, no reading")
        without_function = source.replace("function primeUsage()", "function primeUsageOff()")
        self.assertFalse(reads_on_load(without_function), "no function, no reading")
        confirmed = source.replace(
            'body: JSON.stringify({ sources: "auto" })',
            "body: JSON.stringify({ confirm: true })", 1,
        )
        self.assertNotEqual(confirmed, source)
        self.assertFalse(reads_on_load(confirmed), "a load that confirms is refused (D3)")


class ServedResponseTests(unittest.TestCase):
    """`R-OG-44.1`, SEC-44: every response of the served pages declares UTF-8."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer()
        run = cls.running.run_ids[0]
        cls.paths = (
            "/", "/questions", "/providers", "/ollama", "/launch", "/profiles",
            f"/runs/{run}", f"/runs/{run}/steps/plan", "/app.js", "/app.css",
            "/api/runs", f"/api/runs/{run}", "/api/hub/questions", "/api/providers",
        )

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_text_response_names_the_utf8_charset(self):
        for path in self.paths:
            with self.subTest(path=path):
                status, headers, _body = self.running.get(path)
                self.assertEqual(status, 200)
                self.assertIn("charset=utf-8", headers["Content-Type"].lower())

    def test_the_providers_page_serves_one_control_end_to_end(self):
        _status, _headers, body = self.running.get("/providers")
        self.assertEqual(read_usage_controls(body), 1)


class NoReadingSentenceTests(unittest.TestCase):
    """`R-OG-89.1` as amended by v2.9.9: one reworded sentence, on both pages, never the old one.

    The all-sources-empty sentence says `No source gave a usage value for this provider.` and
    never claims the CLI reported no percentage - a client whose CLI carries `/usage` (Vibe)
    does report one through it (`R-OG-52.3`).
    """

    OLD_SENTENCE = "The provider's CLI reported no usage percentage and no other source gave a value."

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        fixtures.write_host_state(self.root)
        seeder.seed(self.root, runs=1, running=False, questions=False)
        path = self.root / bridge.USAGE_DIRECTORY / "mistral.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "version": bridge.READING_VERSION, "provider": "mistral",
            "source": bridge.NO_SOURCE, "read_at": "2026-12-31T12:00:00Z",
            "windows": [], "notices": [], "cli_version": "3.2.9",
            "reason": bridge.REFUSAL_NO_READING,
        }), encoding="utf-8")

    def providers_page(self):
        return server.render_providers_page(
            views_json.host_snapshot(self.root), views_json.usage_readings(self.root),
            "127.0.0.1:1", "ENFORCED",
        )

    def launch_page(self):
        with mock.patch(
            "orchestration.backends.agent_server_command", lambda kind: f"/usr/bin/{kind}"
        ):
            return server.render_launch_page(
                "127.0.0.1:1", "ENFORCED", root=self.root, roles=(), step_agents=None,
            )

    def test_both_pages_carry_the_reworded_sentence_byte_identically(self):
        providers = self.providers_page()
        launch = self.launch_page()
        sentence = bridge.REFUSAL_NO_READING
        self.assertIn(sentence, providers)
        self.assertIn(sentence, launch)
        self.assertEqual(providers.count(sentence), 1)
        self.assertEqual(launch.count(sentence), 1)

    def test_the_old_sentence_is_on_no_served_page(self):
        for body in (self.providers_page(), self.launch_page()):
            self.assertNotIn(self.OLD_SENTENCE, body)
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertNotIn(self.OLD_SENTENCE, script)
        for asset in ASSETS.iterdir():
            self.assertNotIn(self.OLD_SENTENCE, asset.read_text(encoding="utf-8", errors="replace"))

    def test_a_planted_second_wording_on_one_page_reddens_the_equality(self):
        def served_sentence(body):
            found = re.findall(r'data-usage-sentence>([^<]*)<', body)
            self.assertTrue(found, "no usage sentence served")
            return found
        launch = served_sentence(self.launch_page())
        planted = self.providers_page().replace(
            bridge.REFUSAL_NO_READING, "The CLI gave nothing.", 1,
        )
        self.assertNotEqual(served_sentence(planted), launch)


if __name__ == "__main__":
    unittest.main()
