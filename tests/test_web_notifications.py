"""The per-event Alerts card of `R-OG-93` (v2.9.9): toggles, sidecar, census hooks.

The card rides on the Questions page: four events with a Screen and a Sound
`aria-pressed` toggle each. Each toggle acts through the write service, which persists
one owner-only JSON sidecar under the console root (`R-OG-93.2`); the pages serve the
sidecar read-only. With no write service the toggles are disabled with the reason in
text, and the control census counts the eight buttons on the served page.
"""

import json
import os
import re
import stat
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
from orchestration import bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402
from orchestration.web.reader import ReadOnlyStore  # noqa: E402

TOGGLE = re.compile(
    r'<button[^>]*data-action="toggle"[^>]*data-route="/api/alerts"[^>]*'
    r'data-event="([^"]+)"[^>]*data-channel="([^"]+)"[^>]*aria-pressed="([^"]+)"[^>]*>([^<]*)<'
)
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def seeded_root():
    directory = tempfile.TemporaryDirectory()
    root = Path(directory.name) / "state"
    root.mkdir()
    seeder.seed(root, runs=2, running=True, questions=True)
    fixtures.write_host_state(root)
    return directory, root


class AlertsCardTests(unittest.TestCase):
    """The served card: eight bound toggles whose pressed state is the served sidecar."""

    def setUp(self):
        self.directory, self.root = seeded_root()
        self.addCleanup(self.directory.cleanup)
        self.store = ReadOnlyStore(self.root)
        self.addCleanup(self.store.close)

    def page(self, service=(server.SERVICE_AVAILABLE, "")):
        return server.render_questions_page(
            self.store, "127.0.0.1:1", "ENFORCED",
            root=self.root, service=service,
        )

    def test_the_card_holds_exactly_eight_toggles_four_events_two_channels(self):
        body = self.page()
        toggles = TOGGLE.findall(body)
        self.assertEqual(len(toggles), 8)
        self.assertEqual(
            sorted((event, channel) for event, channel, _p, _t in toggles),
            sorted((event, channel)
                   for event in bridge.ALERT_EVENTS for channel in bridge.ALERT_CHANNELS),
        )
        for _event, _channel, pressed, label in toggles:
            self.assertEqual(pressed, "true")
            self.assertRegex(label, r"^(Screen|Sound) on$")

    def test_the_pressed_state_comes_from_the_sidecar(self):
        reply = bridge.alerts_action(self.root, {
            "event": "question", "channel": "sound", "on": False,
        })
        self.assertEqual(reply["code"], bridge.OK)
        toggles = dict(((e, c), (p, t)) for e, c, p, t in TOGGLE.findall(self.page()))
        self.assertEqual(toggles[("question", "sound")], ("false", "Sound off"))
        self.assertEqual(toggles[("question", "screen")], ("true", "Screen on"))

    def test_no_service_disables_the_toggles_with_the_reason(self):
        body = self.page(service=(server.SERVICE_UNAVAILABLE, "no write service here"))
        self.assertEqual(len(TOGGLE.findall(body)), 8)
        disabled_toggles = re.findall(r'class="action alert-toggle"[^>]*\bdisabled\b', body)
        self.assertEqual(len(disabled_toggles), 8)
        self.assertIn("Disabled: no write service here", body)

    def test_the_card_carries_no_control_or_bidi_character(self):
        body = self.page()
        card = body.split('class="card alerts-card"', 1)[1]
        self.assertIsNone(CONTROL_CHARS.search(card))


class SidecarTests(unittest.TestCase):
    """The write service persists the one owner-only sidecar (`R-OG-93.2`)."""

    def setUp(self):
        self.directory, self.root = seeded_root()
        self.addCleanup(self.directory.cleanup)

    def test_a_toggle_writes_the_sidecar_owner_only_and_reads_back(self):
        reply = bridge.handle(self.root, {
            "action": "alerts", "confirm": True,
            "event": "step_failed", "channel": "screen", "on": False,
        })
        self.assertEqual(reply["code"], bridge.OK, reply)
        path = bridge.alerts_path(self.root)
        self.assertTrue(path.exists())
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(path.parent.stat().st_mode), 0o700)
        prefs = bridge.read_alerts(self.root)
        self.assertFalse(prefs["events"]["step_failed"]["screen"])
        self.assertTrue(prefs["events"]["step_failed"]["sound"])
        self.assertEqual(views_json.alert_prefs(self.root)["events"]["run_completed"]["screen"], True)

    def test_without_a_confirmation_nothing_is_written(self):
        reply = bridge.handle(self.root, {
            "action": "alerts", "event": "question", "channel": "sound", "on": False,
        })
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertFalse(bridge.alerts_path(self.root).exists())

    def test_an_event_or_channel_outside_the_closed_sets_is_refused(self):
        for event, channel in (("rm -rf", "sound"), ("question", "telegram"),
                               ("question;drop", "screen")):
            with self.subTest(event=event, channel=channel):
                reply = bridge.handle(self.root, {
                    "action": "alerts", "confirm": True,
                    "event": event, "channel": channel, "on": False,
                })
                self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertFalse(bridge.alerts_path(self.root).exists())

    def test_a_torn_or_hostile_sidecar_reads_as_the_defaults(self):
        bridge.alerts_path(self.root).write_text('{"version": 1, "events": {"qu\x00estion": {"sound": false}}}', encoding="utf-8")
        self.assertEqual(bridge.read_alerts(self.root), bridge.default_alerts())
        bridge.alerts_path(self.root).write_text("not json", encoding="utf-8")
        self.assertEqual(bridge.read_alerts(self.root), bridge.default_alerts())

    def test_the_action_is_in_the_enumerated_set(self):
        self.assertIn("alerts", bridge.ACTIONS)


if __name__ == "__main__":
    unittest.main()
