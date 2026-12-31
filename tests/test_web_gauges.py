"""Usage gauges that read what the CLI reports (`R-OG-36`), offline.

Every CLI is a stub child: the synthetic report of `R-OG-36.1`, a silent
`--version`, a missing command. No provider is reached and no network is used.

* **the wording** (`R-OG-36.1`, `36.3`): the two windows of the sample, a third
  `Current week (...)` line, a line that is not a window shown as a notice;
* **the gauges** (`R-OG-36.2`): one meter per window with its value in text, none for
  a value outside 0..100, the label escaped;
* **the version** (`R-OG-36.4`): `2.1.341` rendered, a silent CLI `not reported`;
* **no command** (`R-OG-36.5`): the sentence of `R-OG-17.3` and no meter;
* **the launch window** (`R-OG-36.6`): 27 beside its agent, the warning at 85, and
  `usage not reported` without a reading; a load of the window starts no child;
* **the plants** (`R-OG-36.7`): a parser that drops one window and a gauge drawn for
  a value the report did not give, each reddening its check.
"""

import datetime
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

SAMPLE = "\n".join([
    "Your sign-in ends in 3 days; run claude login to keep usage reporting.",
    "Current session: 7% used · resets Dec 10, 6:20am (Europe/Brussels)",
    "Current week (all models): 27% used · resets Dec 14, 2am (Europe/Brussels)",
    "",
])
#: The clock the sample's resets are placed against: 2026-12-09 12:00 UTC.
CLOCK = datetime.datetime(2026, 12, 9, 12, 0, tzinfo=datetime.timezone.utc).timestamp()
METER = re.compile(
    r'<meter class="usage-meter" role="meter" min="0" max="100" value="(\d+)"[^>]*>')  # R-OG-58.2: data-level follows
#: A home with no CLI data in it, so the disk source never answers from the operator's own.
EMPTY_HOME = tempfile.mkdtemp(prefix="gauges-home-")


class CliStub:
    """A stub of the provider's CLI: its status report and its `--version` answer."""

    def __init__(self, report=SAMPLE, version="2.1.341\n"):
        self.report = report.encode("utf-8")
        self.version = version.encode("utf-8")
        self.calls = []

    def __call__(self, argv, **kwargs):
        self.calls.append(list(argv))
        output = self.version if argv[-1] == "--version" else self.report
        return _Child(output)


class _Child:
    def __init__(self, output):
        self.output = output

    def communicate(self, timeout=None):
        return self.output, b""

    def kill(self):
        return None


def status_calls(stub):
    return [argv for argv in stub.calls if argv[-1] != "--version"]


def meters(body):
    return [int(value) for value in METER.findall(body)]


def window_reading(name, percent, reset_at="", exhausted=False, refused=""):
    return {"name": name, "percent": percent, "reset": "", "reset_at": reset_at,
            "exhausted": exhausted, "refused": refused}


class ReportTests(unittest.TestCase):
    """`R-OG-36.1`, `36.3`: the sample, a third window, nothing dropped."""

    def test_the_sample_gives_two_windows_and_the_warning_as_a_notice(self):
        report = bridge.parse_status(SAMPLE, now=datetime.datetime.fromtimestamp(
            CLOCK, datetime.timezone.utc))
        self.assertEqual([w["percent"] for w in report["windows"]], [7, 27])
        self.assertEqual(report["windows"][1]["reset_at"], "2026-12-14T01:00:00Z")
        self.assertEqual(len(report["notices"]), 1)
        self.assertIn("sign-in ends in 3 days", report["notices"][0])

    def test_a_third_current_week_line_renders_a_third_gauge(self):
        stub = CliStub(SAMPLE + "Current week (Opus only): 3% used · resets Dec 14, 2am (Europe/Brussels)\n")
        reading = bridge.usage_reading("anthropic", spawn=stub, home=EMPTY_HOME, clock=CLOCK)
        self.assertEqual(len(reading["windows"]), 3)
        self.assertEqual(reading["windows"][2]["name"], "Current week (Opus only)")


class GaugeTests(unittest.TestCase):
    """`R-OG-36.2`, `36.4`, `36.5`: the card's own words and bars."""

    def card(self, readings):
        # R-OG-58.4 (v2.9.2): a not-installed card draws no usage, so the machine is
        # faked as having every CLI; the test read the real PATH before.
        with mock.patch.object(views_json, "detect_cli",
                               lambda slug, environ=None, home=None: f"/usr/bin/{slug}"):
            return server.render_providers_page(
                {},
                readings, "127.0.0.1:1", "ENFORCED",
            )

    def test_the_card_draws_one_meter_per_window_with_its_value_and_label(self):
        reading = {"source": bridge.SOURCE_CLI, "read_at": "2026-12-09T12:00:00Z",
                   "windows": [window_reading("Current session", 7),
                               window_reading("Current week (all models)", 27)],
                   "notices": [], "cli_version": "2.1.341", "reason": "", "provider": "anthropic"}
        body = self.card({"anthropic": reading})
        self.assertEqual(meters(body), [7, 27])
        self.assertIn("Current session: 7% used", body)
        self.assertIn("Current week (all models): 27% used", body)

    def test_a_value_outside_the_scale_draws_no_meter(self):
        reading = {"source": bridge.SOURCE_CLI, "read_at": "2026-12-09T12:00:00Z",
                   "windows": [window_reading("Current session", 140)],
                   "notices": [], "cli_version": "", "reason": "", "provider": "anthropic"}
        body = self.card({"anthropic": reading})
        self.assertEqual(meters(body), [])
        self.assertIn("Current session: 140% used. Outside 0 to 100", body)

    def test_the_label_is_escaped_and_never_raw_markup(self):
        reading = {"source": bridge.SOURCE_CLI, "read_at": "2026-12-09T12:00:00Z",
                   "windows": [window_reading("Current <i>week</i>", 9)],
                   "notices": [], "cli_version": "", "reason": "", "provider": "anthropic"}
        body = self.card({"anthropic": reading})
        self.assertNotIn("<i>week</i>", body)
        self.assertIn("Current &lt;i&gt;week&lt;/i&gt;", body)

    def test_the_cli_version_renders_and_a_silent_cli_says_not_reported(self):
        stub = CliStub(report=SAMPLE, version="2.1.341\n")
        reading = bridge.usage_reading("anthropic", spawn=stub, home=EMPTY_HOME, clock=CLOCK)
        self.assertIn("CLI version 2.1.341.", self.card({"anthropic": reading}))
        silent = CliStub(report=SAMPLE, version="")
        reading = bridge.usage_reading("anthropic", spawn=silent, home=EMPTY_HOME, clock=CLOCK)
        self.assertEqual(reading["cli_version"], "")
        self.assertIn("CLI version not reported.", self.card({"anthropic": reading}))

    def test_a_provider_with_no_usage_command_keeps_its_sentence_and_no_meter(self):
        reading = bridge.usage_reading(
            "qwen", spawn=CliStub(report="", version=""), home=EMPTY_HOME, clock=CLOCK)
        body = self.card({"qwen": reading})
        self.assertEqual(meters(body), [])
        self.assertIn("the source could not be read: no usage reading is recorded yet.", body)


class LaunchTests(unittest.TestCase):
    """`R-OG-36.6`: the line beside each agent, and a load that starts nothing."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        seeder.seed(self.root, runs=1, running=False, questions=False)
        fixtures.write_host_state(self.root)
        self._reading(
            "anthropic",
            [window_reading("Current session", 7),
             window_reading("Current week (all models)", 27)],
        )
        self._reading("mistral", [window_reading("Current session", 85)])

    def tearDown(self):
        self.directory.cleanup()

    def _reading(self, slug, windows):
        path = self.root / bridge.USAGE_DIRECTORY / f"{slug}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "version": bridge.READING_VERSION, "provider": slug,
            "source": bridge.SOURCE_CLI, "read_at": "2026-12-09T12:00:00Z",
            "windows": windows, "notices": [], "cli_version": "", "reason": "",
        }), encoding="utf-8")

    def page(self):
        # Availability is measured on the host; the rows assume every agent is installed.
        with mock.patch(
            "orchestration.backends.agent_server_command", lambda kind: f"/usr/bin/{kind}"
        ):
            return self._page()

    def _page(self):
        return server.render_launch_page(
            "127.0.0.1:1", "ENFORCED", root=self.root,
            roles=(), step_agents=None,
        )

    def agent_line(self, body, name):
        """The panel line of one agent (`R-OG-52.4`: a percentage never stands without its bar)."""

        match = re.search(
            rf'<li data-agent-usage="{name}">(.*?)</li>', body, re.S)
        self.assertIsNotNone(match, f"no usage line for {name}")
        return match.group(1)

    def test_the_most_consumed_window_stands_beside_its_agent(self):
        # Changed for R-OG-52.4: the option text `claude - ...: 27% used` held a percentage
        # no bar could stand beside, so the percentage moved to a panel that draws its bar.
        line = self.agent_line(self.page(), "claude")
        self.assertRegex(line, r"Current week \(all models\): 27% used")
        self.assertIn('role="meter"', line)
        self.assertIn('value="27"', line)
        self.assertNotRegex(line, r": 7% used")

    def test_no_percentage_of_the_launch_window_is_served_without_its_bar(self):
        body = self.page()
        for agent in re.findall(r'<li data-agent-usage="[^"]+">.*?</li>', body, re.S):
            if "% used" in agent:
                self.assertIn('role="meter"', agent)
        self.assertNotRegex(body, r"<option[^>]*>[^<]*\d+% used")

    def test_eighty_five_percent_carries_a_warning_and_the_agent_stays_offered(self):
        body = self.page()
        line = self.agent_line(body, "vibe")
        self.assertRegex(line, r"Current session: 85% used")
        self.assertIn("Warning: at or above 80 percent", line)
        self.assertNotIn('value="vibe" disabled', body)

    def test_an_agent_with_no_reading_says_why_not_bare_usage_not_reported(self):
        line = self.agent_line(self.page(), "codex")
        self.assertIn("the source could not be read: no usage reading is recorded yet.", line)  # R-OG-89.1: a reason
        self.assertNotIn("usage not reported", line)
        self.assertNotIn("% used", line)
        self.assertNotIn("<meter", line)

    def test_a_load_of_the_launch_window_spawns_nothing(self):
        with mock.patch.object(
            bridge.subprocess, "Popen", side_effect=AssertionError("a load spawned")
        ):
            self.page()

    def test_an_exhausted_window_ranks_as_one_hundred_percent(self):
        self._reading("anthropic", [
            window_reading("Current session", 7),
            window_reading("Current week (all models)", None, exhausted=True),
        ])
        self.assertRegex(
            self.agent_line(self.page(), "claude"),
            r"Current week \(all models\) exhausted")


class PlantTests(unittest.TestCase):
    """`R-OG-36.7`: each plant reddens its own check, and the suite sees it."""

    def honest_windows(self):
        return bridge.parse_status(SAMPLE, now=datetime.datetime.fromtimestamp(
            CLOCK, datetime.timezone.utc))["windows"]

    def test_plant_one_a_parser_that_drops_a_window_reddens_the_check(self):
        """The check: the sample's two windows arrive, by name and by value."""

        real = bridge.parse_status

        def dropping(text, now=None):
            report = real(text, now=now)
            report["windows"] = report["windows"][:1]
            return report

        honest = [(w["name"], w["percent"]) for w in self.honest_windows()]
        self.assertEqual(honest, [("Current session", 7), ("Current week (all models)", 27)])
        with mock.patch.object(bridge, "parse_status", dropping):
            planted = bridge.usage_reading(
                "anthropic", spawn=CliStub(), home=EMPTY_HOME, clock=CLOCK)
        planted_pairs = [(w["name"], w["percent"]) for w in planted["windows"]]
        self.assertNotEqual(planted_pairs, honest, "the plant must redden the check")

    def test_plant_two_a_gauge_drawn_for_a_value_the_report_did_not_give_reddens_it(self):
        """The check: an exhausted window draws no meter and states no percentage."""

        exhausted = window_reading("Current week (all models)", None, exhausted=True)
        honest_line = server.usage_window_line(exhausted)
        self.assertNotIn('role="meter"', honest_line)

        def planted_line(window):
            return (f'<p class="usage" data-window="{window["name"]}">'
                    f'<meter role="meter" min="0" max="100" value="100">100%</meter></p>')

        with mock.patch.object(server, "usage_window_line", planted_line):
            planted = server.usage_window_line(exhausted)
        self.assertIn('role="meter"', planted, "the plant must draw a meter")
        self.assertNotIn('role="meter"', honest_line)


if __name__ == "__main__":
    unittest.main()
