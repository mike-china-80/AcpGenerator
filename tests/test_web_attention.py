"""The attention banner of `R-OG-92` (v2.9.9): one hidden container per page, script-driven.

There is no JS runtime in the suite, so the banner is asserted the way the usage page
asserts its script: the served markup carries the one hidden container with the served
alert preferences in `data-alerts`, and the script's contract (rise from zero, live
region, session dismiss, auto-hide, sound gate, row chip) is read from its source,
with plants that redden.
"""

import json
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.web import server  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"
CONTAINER = re.compile(r'<div id="attention" class="attention" hidden data-alerts="([^"]*)">')

#: The pinned CSP (`R-OG-92.3`): the banner adds no asset and no inline script.
CSP_PINNED = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
    "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)


def script():
    return (ASSETS / "app.js").read_text(encoding="utf-8")


def function_body(source, name):
    start = source.index(f"function {name}(")
    end = source.index("\n  }\n", start) + len("\n  }\n")
    return source[start:end]


class ServedBannerTests(unittest.TestCase):
    """Every polled page serves exactly one hidden banner container with the prefs."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=2, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def pages(self):
        paths = ["/", "/questions", "/providers", "/launch", "/ollama", "/map",
                 "/profiles", "/consult", f"/runs/{self.run_id}",
                 f"/runs/{self.run_id}/steps/plan"]
        return {path: self.running.get(path)[2] for path in paths}

    def test_every_page_carries_one_hidden_container_with_served_prefs(self):
        for path, body in self.pages().items():
            with self.subTest(page=path):
                found = CONTAINER.findall(body)
                self.assertEqual(len(found), 1, "one banner container per page")
                prefs = json.loads(found[0].replace("&quot;", '"').replace("&amp;", "&"))
                self.assertEqual(sorted(prefs["events"]), sorted(bridge.ALERT_EVENTS))
                self.assertIn('id="attention"', body)
                self.assertIn("hidden", CONTAINER.search(body).group(0))

    def test_a_page_without_the_container_reddens(self):
        body = self.running.get("/")[2]
        planted = body.replace('<div id="attention"', '<div id="xattention"', 1)
        self.assertEqual(CONTAINER.findall(planted), [])


class ScriptContractTests(unittest.TestCase):
    """The banner's behaviour, asserted through the script's own contract."""

    def setUp(self):
        self.source = script()

    def test_the_rise_from_zero_drives_the_banner_and_the_live_region(self):
        body = function_body(self.source, "patchAttention")
        self.assertIn("previous === 0", body)
        self.assertIn("waits for your answer", body)
        self.assertIn("attention.hidden = false", body)
        self.assertIn("return sentence", body)

    def test_dismiss_is_session_scoped_and_auto_hide_clears_it(self):
        body = function_body(self.source, "patchAttention")
        self.assertIn("ATTENTION_DISMISSED", body)
        self.assertIn("sessionStorage", body)
        self.assertIn("count === 0 && previous > 0", body)

    def test_the_sound_is_gated_by_the_served_prefs_and_needs_no_asset(self):
        self.assertIn('alertPref("question", "sound")', self.source)
        tone = function_body(self.source, "alertTone")
        self.assertIn("AudioContext", tone)
        self.assertNotIn("new Audio(", self.source)
        self.assertNotIn("<audio", self.source)

    def test_run_rows_carry_the_chip_from_the_poll(self):
        body = function_body(self.source, "patchRunExtras")
        self.assertIn('data-attention', body)

    def test_the_csp_stays_byte_identical_and_no_new_asset_is_served(self):
        self.assertEqual(server.CSP_LITERAL, CSP_PINNED)
        assets = [row for row in server.ROUTE_TABLE
                  if row[2].startswith("asset:") or row[2] == "favicon"]
        self.assertEqual(
            sorted(row[2] for row in assets),
            ["asset:app.css", "asset:app.js", "favicon"],
        )


if __name__ == "__main__":
    unittest.main()
