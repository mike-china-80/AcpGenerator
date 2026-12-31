"""Release v2.9.1, offline: the theme picker at the top, usage bars and Auto-refresh for every
provider, one console per port and a page that matches its server.

`R-OG-51` (the picker is in the header), `R-OG-52.4`/`52.5`/`52.6` (every percentage has its
bar, Providers has Auto-refresh, the notices are collapsed after the bars) and `R-OG-53`
(a listener on the port refuses the start, a template changed under a running server serves
no placeholder, the no-AF_UNIX reason names WSL). Each check carries a plant: the change
that must redden it, applied to a copy and asserted red (`R-OG-53.4`).
"""

import contextlib
import io
import json
import re
import socket
import sys
import tempfile
import types
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO_ROOT), str(REPO_ROOT / "tests")]

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import bridge, state  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"
SCRIPT = (ASSETS / "app.js").read_text(encoding="utf-8")


def picker_precedes_main(body):
    """True when the theme picker comes before `<main` and outside `<footer>` (`R-OG-51.1`)."""

    picker = body.find('id="theme"')
    main = body.find("<main")
    footer = body.find("<footer")
    return -1 < picker < main and (footer == -1 or picker < footer)


class PickerInTheHeaderTests(unittest.TestCase):
    """`R-OG-51.1`: on every page the picker is in the header, before the main content."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer()
        run = cls.running.run_ids[0]
        cls.paths = ("/", "/launch", "/questions", "/profiles", "/profiles/developer",
                     "/providers", "/ollama", f"/runs/{run}", f"/runs/{run}/steps/plan")

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_page_carries_the_picker_inside_the_header(self):
        for path in self.paths:
            with self.subTest(path=path):
                _status, _headers, body = self.running.get(path)
                header = body[body.index("<header"):body.index("</header>")]
                self.assertEqual(header.count('id="theme"'), 1)
                self.assertTrue(picker_precedes_main(body))
                self.assertNotIn("theme-picker", body[body.index("<footer"):])

    def test_plant_a_picker_in_the_footer_reddens_the_check(self):
        _status, _headers, body = self.running.get("/")
        picker = re.search(r'<p class="theme-picker">.*?</p>', body, re.S).group(0)
        planted = body.replace(picker, "", 1).replace("</footer>", picker + "</footer>", 1)
        self.assertNotEqual(planted, body)
        self.assertFalse(picker_precedes_main(planted))

    def test_the_header_does_not_lose_the_picker_at_a_narrow_width(self):
        """The CSS lets the picker wrap with the bar instead of leaving the viewport."""

        css = (ASSETS / "app.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"\.topbar \.theme-picker\s*\{[^}]*flex:\s*0 0 auto")
        self.assertRegex(css, r"\.bar\s*\{[^}]*flex-wrap:\s*wrap")


class EveryPercentageHasItsBarTests(unittest.TestCase):
    """`R-OG-52.4`, `R-OG-52.6`: a percentage never stands without its bar; notices are collapsed."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        seeder.seed(self.root, runs=1, running=False, questions=False)
        fixtures.write_host_state(self.root)

    def reading(self, slug, windows, notices=()):
        path = self.root / bridge.USAGE_DIRECTORY / f"{slug}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "version": bridge.READING_VERSION, "provider": slug, "source": bridge.SOURCE_CLI,
            "read_at": "2026-12-14T12:00:00Z", "windows": windows, "notices": list(notices),
            "cli_version": "1.0", "reason": "",
        }), encoding="utf-8")

    def window(self, name, percent, reset_at="2026-12-21T18:40:14Z"):
        return {"name": name, "percent": percent, "reset": "", "reset_at": reset_at,
                "exhausted": False, "refused": ""}

    def providers_page(self):
        return server.render_providers_page(
            views_json.host_snapshot(self.root), views_json.usage_readings(self.root),
            "127.0.0.1:1", "OK", service=(server.SERVICE_AVAILABLE, ""))

    def launch_page(self):
        with mock.patch("orchestration.backends.agent_server_command",
                        lambda kind: f"/usr/bin/{kind}"):
            return server.render_launch_page("127.0.0.1:1", "OK", root=self.root)

    def test_every_percentage_served_carries_a_meter_on_both_pages(self):
        self.reading("anthropic", [self.window("Current session", 7)])
        self.reading("google", [self.window("Gemini Models Weekly Limit", 0)])
        self.reading("openai", [self.window("Monthly", 100)])
        self.reading("mistral", [self.window("Monthly allowance", 100)])
        # v2.9.3 (R-OG-61.5) changed this test: `agy` is now a launch agent, so the launch panel
        # draws four bars like Providers (it drew three while Antigravity was no launch agent).
        for name, body, expected in (("providers", self.providers_page(), 4),
                                     ("launch", self.launch_page(), 4)):
            with self.subTest(page=name):
                lines = re.findall(r'<p class="usage[^"]*" data-window[^>]*>.*?</p>', body, re.S)
                self.assertEqual(len(lines), expected)
                for line in lines:
                    if "% used" in line:
                        self.assertIn('role="meter"', line)
                # No percentage outside a usage line, in option text or elsewhere.
                rest = re.sub(r'<p class="usage[^"]*" data-window[^>]*>.*?</p>', "", body, flags=re.S)
                self.assertNotRegex(rest, r"\d+% used")

    def test_the_launch_page_shows_the_bar_of_agy_with_its_reading(self):
        """R-OG-61.5: `agy` is listed beside the other agents with a bar per window of its reading."""

        self.reading("google", [self.window("Gemini Models Weekly Limit", 42)])
        body = self.launch_page()
        usage = body[body.index("Usage of the agents"):]
        line = re.search(r"<li[^>]*>(?:(?!</li>).)*<strong>agy</strong>.*?</li>", usage, re.S)
        self.assertIsNotNone(line, "agy is listed in the usage panel")
        self.assertIn("Gemini Models Weekly Limit", line.group(0))
        self.assertIn('role="meter"', line.group(0))

    def test_the_four_providers_draw_their_bars_with_their_resets(self):
        self.reading("google", [self.window("Gemini Models Weekly Limit", 0)])
        self.reading("openai", [self.window("Monthly", 100, "2026-12-28T09:41:39Z")])
        body = self.providers_page()
        self.assertRegex(body, r'data-window="Gemini Models Weekly Limit"[^>]*>[^<]*0% used '
                               r'<meter[^>]*value="0"')
        self.assertRegex(body, r'data-window="Monthly"[^>]*>[^<]*100% used <meter[^>]*value="100"')
        self.assertIn('<time data-utc="2026-12-28T09:41:39Z"', body)

    def test_a_reset_is_a_time_element_and_never_raw_iso_text(self):
        self.reading("google", [self.window("Gemini Models Weekly Limit", 0)])
        body = self.providers_page()
        visible = re.sub(r"<[^>]+>", " ", body)
        self.assertNotIn("2026-12-21T18:40:14Z", visible)
        self.assertIn('data-utc="2026-12-21T18:40:14Z"', body)

    def test_the_card_holds_its_notices_in_a_collapsed_block_after_its_bars(self):
        self.reading("google", [self.window("Gemini Models Weekly Limit", 0)],
                     notices=["Signed in as someone"])
        body = self.providers_page()
        box = re.search(r'<div class="usage-windows" data-usage-windows="google">(.*?)</div>',
                        body, re.S).group(1)
        self.assertLess(box.index("<meter"), box.index("<details"))
        self.assertNotIn(" open", box[box.index("<details"):box.index("<summary")])
        self.assertLess(box.index("<details"), box.index("Signed in as someone"))
        self.assertLess(box.index("<details"), box.index("CLI version"))

    def test_plant_a_notice_before_the_bars_reddens_the_order_check(self):
        self.reading("google", [self.window("Gemini Models Weekly Limit", 0)],
                     notices=["Signed in as someone"])
        body = self.providers_page()
        notice = re.search(r'<details.*?</details>', body, re.S).group(0)
        planted = body.replace(notice, "", 1).replace(
            '<p class="usage" data-window="Gemini', notice + '<p class="usage" data-window="Gemini', 1)
        box = re.search(r'<div class="usage-windows" data-usage-windows="google">(.*?)</div>',
                        planted, re.S).group(1)
        self.assertGreater(box.index("<meter"), box.index("<details"), "the plant is detected")

    def test_a_provider_with_no_reading_keeps_its_reason_and_no_bar(self):
        body = self.providers_page()
        self.assertNotIn("<meter", body)
        self.assertIn("the source could not be read: no usage reading is recorded yet.", body)

    def test_plant_a_percentage_in_a_launch_option_reddens_the_check(self):
        self.reading("anthropic", [self.window("Current session", 7)])
        body = self.launch_page()
        self.assertNotRegex(body, r"<option[^>]*>[^<]*\d+% used")
        planted = re.sub(r'(<option value="claude"[^>]*>)claude', r"\1claude - 7% used", body, count=1)
        self.assertNotEqual(planted, body)
        self.assertRegex(planted, r"<option[^>]*>[^<]*\d+% used")


class AutoRefreshOnProvidersTests(unittest.TestCase):
    """`R-OG-52.5`: the toggle, the 30-second gate and a failed poll that keeps its bars."""

    def function(self, name):
        start = SCRIPT.index(f"function {name}(")
        return SCRIPT[start:SCRIPT.index("\n  }\n", start)]

    def test_providers_is_a_refresh_route_and_serves_the_pressed_toggle(self):
        self.assertIn("/providers", server.REFRESH_ROUTES)
        body = server.render_document(
            (ASSETS / "index.html").read_text(encoding="utf-8"), "/providers", "<p>x</p>")
        self.assertIn('id="auto-refresh" aria-pressed="true" data-poll="/providers"', body)

    def test_the_poll_reads_again_only_after_the_gap(self):
        refresh = self.function("refresh")
        gate = refresh.index("USAGE_GAP_MS")
        self.assertLess(gate, refresh.index("primeUsage()"))
        self.assertIn("USAGE_GAP_MS = 30000", SCRIPT)
        # The service's own throttle is the second gate: two reads, one probe.
        self.assertEqual(bridge.USAGE_INTERVAL_SECONDS, 30.0)

    def test_plant_a_poll_without_the_gap_reddens_the_check(self):
        refresh = self.function("refresh")
        planted = refresh.replace("Date.now() - lastUsageRead < USAGE_GAP_MS", "false")
        self.assertNotEqual(planted, refresh)
        self.assertLess(planted.find("USAGE_GAP_MS"), 0, "the gate is gone and the check sees it")

    def test_a_reading_that_states_nothing_never_blanks_the_card(self):
        body = self.function("renderUsage")
        self.assertRegex(body, r"if \(!box \|\| !reading \|\| !\(reading\.windows \|\| \[\]\)\.length\)"
                               r" \{\s*return;")

    def test_a_poll_where_no_provider_answered_says_retrying_and_keeps_the_bars(self):
        body = self.function("primeUsage")
        self.assertRegex(body, r"answered === 0\) \{\s*retrying\(\);\s*return;")

    def test_a_second_read_inside_the_interval_starts_no_probe(self):
        """The service side: a stored reading younger than the interval is answered, not read."""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            calls = []

            def spawn(argv, **kwargs):
                calls.append(list(argv))
                raise OSError("no child in this test")

            first = bridge.probe_usage(root, {"provider": "google"}, spawn=spawn, now=1000.0,
                                       resolve=lambda name: "/x/" + name)
            self.assertIn(first["code"], (bridge.OK, bridge.NO_VALUE))
            before = len(calls)
            second = bridge.probe_usage(root, {"provider": "google"}, spawn=spawn, now=1010.0,
                                        resolve=lambda name: "/x/" + name)
            self.assertEqual(len(calls), before, "ten seconds later nothing is spawned")
            self.assertIs(second["spawned"], False)


class OneConsolePerPortTests(unittest.TestCase):
    """`R-OG-53.1`: a listener on the port refuses the start with one sentence."""

    def run_main(self, port):
        err = io.StringIO()
        args = types.SimpleNamespace(root=None, port=port)
        with tempfile.TemporaryDirectory() as workspace, contextlib.redirect_stderr(err):
            code = server.main(args, workspace)
        return code, err.getvalue()

    def test_a_listener_on_the_port_refuses_the_start_and_names_the_port(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            port = listener.getsockname()[1]
            code, text = self.run_main(port)
        self.assertNotEqual(code, 0)
        self.assertEqual(len(text.strip().splitlines()), 1)
        self.assertIn(str(port), text)
        self.assertIn("Stop the other console or choose another port", text)
        self.assertNotIn("Traceback", text)
        self.assertNotIn(str(REPO_ROOT), text)

    def test_a_free_port_is_not_refused_by_the_probe(self):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        self.assertFalse(server.port_answers(port))

    def test_the_probe_is_a_plain_connect_with_a_short_timeout_and_no_bytes(self):
        with mock.patch("socket.create_connection") as connect:
            connect.return_value.__enter__.return_value = mock.Mock()
            self.assertTrue(server.port_answers(4321))
        connect.assert_called_once_with(("127.0.0.1", 4321), timeout=server.PROBE_TIMEOUT_SECONDS)
        self.assertLessEqual(server.PROBE_TIMEOUT_SECONDS, 1.0)

    def test_plant_main_without_the_probe_reddens_the_check(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            port = listener.getsockname()[1]
            with mock.patch.object(server, "port_answers", lambda *a, **k: False), \
                    mock.patch.object(server, "build_server",
                                      side_effect=OSError("planted")) as build:
                code, text = self.run_main(port)
        build.assert_called_once()
        self.assertNotIn("choose another port", text, "without the probe the sentence is gone")

    def test_the_server_that_started_is_the_one_that_answers_a_probe(self):
        running = fixtures.RunningServer()
        self.addCleanup(running.close)
        self.assertTrue(server.port_answers(running.port))


class PageMatchesItsServerTests(unittest.TestCase):
    """`R-OG-53.2`: a template changed under a running server serves no placeholder.

    The server runs on a **copy** of the assets, so the check never writes a file of the tree.
    """

    def setUp(self):
        import shutil

        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.assets = Path(scratch.name) / "assets"
        shutil.copytree(ASSETS, self.assets)
        patch = mock.patch.object(server, "ASSETS", self.assets)
        patch.start()
        self.addCleanup(patch.stop)
        self.template = self.assets / "index.html"
        self.original = self.template.read_bytes()
        self.running = fixtures.RunningServer()
        self.addCleanup(self.running.close)

    def test_a_template_with_a_new_slot_written_under_a_running_server_is_not_served(self):
        newer = self.original.replace(b"{{THEME}}", b"{{THEME}}\n{{NEWSLOT}}", 1)
        self.assertNotEqual(newer, self.original)
        self.template.write_bytes(newer)
        for path in ("/", "/providers", "/launch"):
            with self.subTest(path=path):
                status, _headers, body = self.running.get(path)
                self.assertEqual(status, 200)
                self.assertNotIn("{{", body)
                self.assertNotIn("NEWSLOT", body)

    def test_the_assets_are_the_ones_the_server_started_with(self):
        status, _headers, before = self.running.get("/app.js")
        self.assertEqual(status, 200)
        script = self.assets / "app.js"
        script.write_bytes(script.read_bytes() + b"\n/* newer */\n")
        _status, _headers, after = self.running.get("/app.js")
        self.assertEqual(before, after)
        self.assertNotIn("newer", after)

    def test_plant_a_server_that_reads_the_template_each_time_serves_the_slot(self):
        """Without the pin the new slot would be served raw: the guard makes it a refusal."""

        newer = self.original.replace(b"{{THEME}}", b"{{THEME}}\n{{NEWSLOT}}", 1)
        self.template.write_bytes(newer)
        with mock.patch.object(server, "_asset_bytes", lambda path: Path(path).read_bytes()):
            status, _headers, body = self.running.get("/")
        self.assertEqual(status, 500, "the guard refuses a slot this code does not fill")
        self.assertNotIn("{{", body)
        self.assertEqual(body, server.REFUSAL_MISMATCH)
        self.assertEqual(len(body.splitlines()), 1)
        self.assertNotIn("Traceback", body)

    def test_render_document_refuses_an_unknown_slot_and_not_a_literal_in_text(self):
        template = self.original.decode("utf-8")
        with self.assertRaises(server.TemplateMismatch):
            server.render_document(template + "{{OTHER}}", "/", "<p>x</p>")
        page = server.render_document(template, "/", "<p>{{ENV}} and {{ANYTHING}}</p>")
        self.assertIn("{{ENV}} and {{ANYTHING}}", page, "a literal in a run's text still renders")

    def test_a_run_whose_request_holds_a_placeholder_still_renders(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / "state"
        root.mkdir()
        seeder.seed(root, runs=1, running=False, questions=False, request="use {{ENV}} {{HEALTH}}")
        store = state.Store(root)
        try:
            page = server.render_page(store, "127.0.0.1:1", "OK")
        finally:
            store.close()
        self.assertIn("{{ENV}}", page)


class NoAfUnixNamesWslTests(unittest.TestCase):
    """`R-OG-53.3`: the disabled reason says what to do."""

    def test_the_reason_names_wsl(self):
        self.assertIn("WSL", bridge.REFUSAL_FAMILY)
        self.assertIn("no AF_UNIX", bridge.REFUSAL_FAMILY)

    def test_the_served_sentence_names_wsl(self):
        body = server.render_providers_page(
            {}, {}, "127.0.0.1:1", "OK",
            service=(server.SERVICE_UNAVAILABLE, bridge.REFUSAL_FAMILY))
        self.assertRegex(body, r"Disabled: [^<]*no AF_UNIX\. Start the console from WSL")

    def test_plant_the_old_sentence_reddens_the_check(self):
        old = "The host-side write service is unavailable: this host has no AF_UNIX."
        self.assertNotIn("WSL", old)


if __name__ == "__main__":
    unittest.main()
