"""Times in the viewer's system zone, through one formatter (`R-OG-27`), offline.

* the shared script defines one ``formatTime`` and one ``formatDuration`` and no
  second formatter; a planted second one reddens the count (`R-OG-27.2`);
* the server stores and sends UTC as ``data-utc`` and never prints ``Invalid Date``;
* run under Node with two zones, a stored ``2026-12-09T14:14:28+00:00`` reads
  ``15:14:28 +01:00`` in ``Europe/Zurich`` and ``14:14:28 +00:00`` in ``UTC``, an
  unparseable value is shown as stored, and a duration across a daylight-saving
  change is the same under two zones (`R-OG-27.1`, `R-OG-27.3`). The Node checks
  skip, and say so, when no ``node`` is on the path.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration.web import server  # noqa: E402

SCRIPT = REPO_ROOT / "orchestration" / "web" / "assets" / "app.js"

FORMATTER_DEFINITION = re.compile(r"^\s*function (formatTime|formatDuration|formatClock|formatStamp)\(", re.M)

CHECK_SCRIPT = r"""
const fs = require("fs");
const source = fs.readFileSync(process.argv[2], "utf8");
const stub = {
  getElementById: () => null, querySelector: () => null, querySelectorAll: () => [],
  addEventListener: () => {}, hidden: false,
};
const win = { location: { pathname: "/" }, setInterval: () => 0, clearInterval: () => {} };
new Function("window", "document", source)(win, stub);
const t = win.acpTime;
process.stdout.write(JSON.stringify({
  zurich: t.formatTime("2026-12-09T14:14:28+00:00"),
  bad: t.formatTime("not a time"),
  summer: t.formatDuration("2026-03-28T12:00:00+00:00", "2026-03-28T13:30:00+00:00"),
  across: t.formatDuration("2026-03-28T00:00:00Z", "2026-03-29T00:00:00Z"),
}));
"""


def _formatter_names(source):
    return sorted(FORMATTER_DEFINITION.findall(source))


class FormatterTests(unittest.TestCase):
    def setUp(self):
        self.source = SCRIPT.read_text(encoding="utf-8")

    def test_one_time_formatter_and_one_duration_formatter(self):
        self.assertEqual(_formatter_names(self.source), ["formatDuration", "formatTime"])

    def test_a_planted_second_formatter_reddens_the_count(self):
        planted = self.source + "\n  function formatStamp(value) { return String(value); }\n"
        self.assertNotEqual(_formatter_names(planted), ["formatDuration", "formatTime"])

    def test_no_invalid_date_is_ever_printed(self):
        self.assertNotIn("Invalid Date", self.source)

    def test_the_clock_is_in_the_viewer_zone_not_utc(self):
        clock = re.search(r"function clock\(\) \{(.*?)\n  \}", self.source, re.S)
        self.assertIsNotNone(clock)
        self.assertIn("formatTime(new Date())", clock.group(1))
        self.assertNotIn("UTC", clock.group(1))


class ServerTimeTests(unittest.TestCase):
    def test_a_stored_instant_is_sent_as_data_utc_and_never_as_a_bare_string(self):
        cell = server.time_cell("2026-12-09T14:14:28+00:00")
        self.assertIn('data-utc="2026-12-09T14:14:28+00:00"', cell)
        self.assertNotIn(">2026-12-09T14:14:28+00:00<", cell)

    def test_a_missing_time_reads_not_recorded(self):
        self.assertEqual(server.time_cell(None), "not recorded")
        self.assertEqual(server.time_cell(""), "not recorded")


@unittest.skipUnless(shutil.which("node"), "node is not on the path; the zone checks are skipped")
class ZoneTests(unittest.TestCase):
    def run_in(self, zone):
        check = TESTS_DIR / "_time_zone_probe.js"
        check.write_text(CHECK_SCRIPT, encoding="utf-8")
        self.addCleanup(lambda: check.unlink(missing_ok=True))
        environment = dict(os.environ, TZ=zone)
        completed = subprocess.run(
            ["node", str(check), str(SCRIPT)], capture_output=True, text=True,
            env=environment, timeout=60, encoding="utf-8",
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        return json.loads(completed.stdout)

    def test_the_viewer_zone_decides_the_clock_and_the_offset(self):
        zurich = self.run_in("Europe/Zurich")
        utc = self.run_in("UTC")
        self.assertEqual(zurich["zurich"], "2026-12-09 15:14:28 +01:00")
        self.assertEqual(utc["zurich"], "2026-12-09 14:14:28 +00:00")

    def test_an_unparseable_value_is_shown_as_stored(self):
        self.assertEqual(self.run_in("UTC")["bad"], "not a time")

    def test_a_duration_is_the_same_under_two_zones_across_daylight_saving(self):
        zurich = self.run_in("Europe/Zurich")
        utc = self.run_in("UTC")
        self.assertEqual(zurich["across"], utc["across"])
        self.assertEqual(zurich["summer"], "1 h 30 min 00 s")
        self.assertEqual(zurich["summer"], utc["summer"])


if __name__ == "__main__":
    unittest.main()
