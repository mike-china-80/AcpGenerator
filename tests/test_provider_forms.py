"""The usage form of each installed provider CLI, and the UTF-8 boundary of the reading.

`R-OG-39.4`: one synthetic fixture per provider, in the form measured on the installed
client (`docs/tasks/v2.8.0-determinism.md`), renders the values it states and no other.
`R-OG-39.5`: a window line with further segments before the reset. `R-OG-39.7`: no result
depends on the date: every clock here is passed, never read. `R-OG-44.1`: a report and a
request holding `·`, accents and CJK come back unchanged under a host locale that is not
UTF-8.
"""

import datetime
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: E402,F401  (the hermetic base, `R-OG-45.4`)
from support.hermetic import FROZEN_NOW, scratch_home  # noqa: E402
from orchestration import bridge  # noqa: E402

#: The line of `R-OG-39.5`, with the segment the CLI prints between percentage and reset.
SESSION_LINE = "Current session: 25% used · 32m of 5h · resets Dec 14, 1am (Europe/Brussels)"
#: A host that is neither UTF-8 nor English: the checks below must not notice.
LEGACY_LOCALE = {"LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
#: One text with the three kinds of character R-OG-44.1 names. Escapes keep this file ASCII.
SAMPLE_TEXT = "café · naïve · 日本語 · 中文"


class FormStub:
    """A ``Popen`` stand-in that answers each argv's tail from a table and records every call."""

    class Child:
        def __init__(self, output):
            self.output = output

        def communicate(self, timeout=None):
            return self.output, None

        def kill(self):
            return None

    def __init__(self, answers):
        self.answers = answers
        self.calls = []

    def __call__(self, argv, **kwargs):
        self.calls.append(list(argv))
        return self.Child(self.answers.get(tuple(argv[1:]), b""))


def reading(slug, answers, now=FROZEN_NOW):
    """The reading the console takes of ``slug`` from a stub answering ``answers``."""

    stub = FormStub(answers)
    result = bridge.usage_reading(
        slug, spawn=stub, home=str(scratch_home() / "no-cli-data"), clock=now.timestamp()
    )
    return result, stub


class ClaudeFormTests(unittest.TestCase):
    """`claude`: `--version` prints `2.1.341 (Claude Code)`; the report is `R-OG-36.1`'s text."""

    ANSWERS = {
        ("-p", "/usage"): (SESSION_LINE + "\n").encode("utf-8"),
        ("--version",): b"2.1.341 (Claude Code)\n",
    }

    def test_a_line_with_a_middle_segment_gives_a_bar_at_25_with_its_reset(self):
        result, _stub = reading("anthropic", self.ANSWERS)
        self.assertEqual(result["source"], bridge.SOURCE_CLI)
        self.assertEqual(len(result["windows"]), 1)
        window = result["windows"][0]
        self.assertEqual(window["name"], "Current session")
        self.assertEqual(window["percent"], 25)
        self.assertEqual(window["reset"], "Dec 14, 1am (Europe/Brussels)")
        self.assertEqual(window["reset_at"], "2026-12-14T00:00:00Z")
        self.assertEqual(result["cli_version"], "2.1.341")
        self.assertEqual(result["notices"], [], "the middle segment is not a notice")

    def test_every_further_segment_is_skipped_and_none_is_read_as_the_reset(self):
        line = "Current session: 25% used · 32m of 5h · on track · resets Dec 14, 1am (Europe/Brussels)"
        window = bridge.parse_status(line, now=FROZEN_NOW)["windows"][0]
        self.assertEqual(window["reset"], "Dec 14, 1am (Europe/Brussels)")

    def test_a_middle_segment_with_no_reset_states_no_reset(self):
        window = bridge.parse_status(
            "Current session: 25% used · 32m of 5h", now=FROZEN_NOW
        )["windows"][0]
        self.assertEqual((window["percent"], window["reset"], window["reset_at"]), (25, "", ""))


class ResetClockTests(unittest.TestCase):
    """`R-OG-39.7`: the reset is placed against the clock the caller passes, across a new year."""

    def instant(self, text, now):
        return bridge.resolve_reset(text, now=now)

    def test_a_december_reset_is_this_year_before_the_change_of_year(self):
        now = datetime.datetime(2026, 12, 13, 23, 0, tzinfo=datetime.timezone.utc)
        self.assertEqual(
            self.instant("Dec 14, 1am (Europe/Brussels)", now), "2026-12-14T00:00:00Z"
        )

    def test_a_december_reset_rolls_to_next_year_once_it_has_passed(self):
        now = datetime.datetime(2027, 1, 2, 0, 0, tzinfo=datetime.timezone.utc)
        self.assertEqual(
            self.instant("Dec 14, 1am (Europe/Brussels)", now), "2027-12-14T00:00:00Z"
        )

    def test_a_january_reset_read_in_december_is_the_next_year(self):
        now = datetime.datetime(2026, 12, 31, 23, 30, tzinfo=datetime.timezone.utc)
        self.assertEqual(
            self.instant("Jan 1, 1am (Europe/Brussels)", now), "2027-01-01T00:00:00Z"
        )

    def test_the_zone_of_the_host_does_not_move_the_instant(self):
        # The same text under two process zones: `TZ` is not read by the console.
        script = (
            "import datetime, time, sys\n"
            "from orchestration import bridge\n"
            "now = datetime.datetime(2026, 12, 9, 12, 0, tzinfo=datetime.timezone.utc)\n"
            "sys.stdout.write(bridge.resolve_reset('Dec 14, 2am (Europe/Brussels)', now))\n"
        )
        answers = set()
        for zone in ("Pacific/Kiritimati", "America/Los_Angeles", "UTC"):
            environment = dict(os.environ, TZ=zone, PYTHONPATH=str(REPO_ROOT))
            completed = subprocess.run(
                [sys.executable, "-c", script], env=environment, cwd=str(REPO_ROOT),
                capture_output=True, text=True, encoding="utf-8", timeout=60,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            answers.add(completed.stdout)
        self.assertEqual(answers, {"2026-12-14T01:00:00Z"})


class GoogleFormTests(unittest.TestCase):
    """`agy usage` (1.5.30), signed out: `Error: Please sign in ...` on stderr, exit 1, no stdout."""

    def test_a_signed_out_client_states_no_window_and_no_number(self):
        result, stub = reading("google", {("--version",): b"1.5.30\n"})
        self.assertEqual(result["windows"], [])
        self.assertEqual(result["source"], bridge.NO_SOURCE)
        self.assertEqual(result["reason"], bridge.REFUSAL_NO_READING)
        self.assertEqual(result["cli_version"], "1.5.30")
        self.assertIn(["usage"], [call[1:] for call in stub.calls])

    def test_a_report_in_the_status_form_renders_the_values_it_states(self):
        answers = {("usage",): b"Current session: 3% used \xc2\xb7 resets Dec 14, 2am (Europe/Brussels)\n"}
        result, _stub = reading("google", answers)
        self.assertEqual([(w["name"], w["percent"]) for w in result["windows"]],
                         [("Current session", 3)])


class NoUsageCommandTests(unittest.TestCase):
    """`codex` 0.172.0 and `vibe` 3.2.2 carry no `usage` subcommand: the word is a model prompt."""

    CASES = (
        ("openai", b"codex-cli 0.172.0\n", "0.172.0"),
        ("mistral", b"vibe 3.2.2\n", "3.2.2"),
    )

    def test_no_usage_child_is_spawned_and_the_card_keeps_its_reason(self):
        for slug, version_output, version in self.CASES:
            with self.subTest(provider=slug):
                self.assertEqual(bridge.PROVIDER_PARSERS[slug], bridge.UNREADABLE_FORM)
                answers = {("--version",): version_output, ("usage",): b"Current session: 99% used\n"}
                result, stub = reading(slug, answers)
                self.assertEqual([call[1:] for call in stub.calls], [["--version"]])
                self.assertEqual(result["windows"], [], "no number is invented")
                self.assertEqual(result["source"], bridge.NO_SOURCE)
                self.assertEqual(result["reason"], bridge.REFUSAL_NO_READING)
                self.assertEqual(result["cli_version"], version)

    def test_a_metered_form_is_never_in_the_closed_set_of_unreadable_providers(self):
        self.assertEqual(bridge.PROVIDER_PARSERS["anthropic"], "status")


class Utf8BoundaryTests(unittest.TestCase):
    """`R-OG-44.1`: the report and the request survive a host locale that is not UTF-8."""

    SCRIPT = r"""
import json, sys
from pathlib import Path
from orchestration import bridge

text = json.loads(sys.argv[2])
dot = chr(0xB7)
line = "Current session: 25% used " + dot + " " + text + " " + dot + " resets Dec 14, 1am (Europe/Brussels)"

class Child:
    def __init__(self, output):
        self.output = output
        self.stdout = None
    def communicate(self, timeout=None):
        return self.output, None
    def kill(self):
        pass

def spawn(argv, **kwargs):
    return Child((line + "\nNote: " + text + "\n").encode("utf-8"))

root = Path(sys.argv[1])
report = bridge.usage_reading(
    "anthropic", spawn=spawn, resolve=lambda name: sys.executable, home=str(root / "none")
)
bridge.write_json_owner_only(bridge.reading_path(root, "anthropic"), report)
stored = bridge._reading_payload(root, "anthropic")

workspace = root / "workspace"
(workspace / "spec").mkdir(parents=True)
captured = {}
class Launched:
    def __init__(self):
        self.stdout = type("Pipe", (), {"readline": lambda self: b"0123456789ab\n"})()
def launch_spawn(argv, **kwargs):
    captured["argv"] = argv
    return Launched()
outcome = bridge.launch(root, {"request": text, "phase": "dev"}, workspace, spawn=launch_spawn)
written = next((workspace / ".acp-orchestrator" / "requests").glob("*.md"))
sys.stdout.buffer.write(json.dumps({
    "windows": stored["windows"], "notices": stored["notices"],
    "request": written.read_text(encoding="utf-8"), "launch": outcome["code"],
}, ensure_ascii=False).encode("utf-8"))
"""

    def run_child(self, locale):
        with tempfile.TemporaryDirectory() as directory:
            environment = dict(os.environ, PYTHONPATH=str(REPO_ROOT), **locale)
            completed = subprocess.run(
                [sys.executable, "-c", self.SCRIPT, directory, json.dumps(SAMPLE_TEXT)],
                env=environment, cwd=str(REPO_ROOT), capture_output=True, timeout=120,
            )
        self.assertEqual(completed.returncode, 0, completed.stderr.decode("utf-8", "replace"))
        return json.loads(completed.stdout.decode("utf-8"))

    def test_a_report_and_a_request_render_unchanged_under_a_non_utf8_locale(self):
        for label, locale in (("legacy", LEGACY_LOCALE), ("utf8", {"LC_ALL": "C.UTF-8"})):
            with self.subTest(locale=label):
                answer = self.run_child(locale)
                self.assertEqual(answer["request"], SAMPLE_TEXT)
                self.assertEqual(answer["launch"], bridge.OK)
                self.assertEqual(answer["notices"], ["Note: " + SAMPLE_TEXT])
                self.assertEqual(answer["windows"][0]["percent"], 25)
                self.assertEqual(answer["windows"][0]["reset"], "Dec 14, 1am (Europe/Brussels)")

    def test_the_locale_the_check_plants_really_is_not_utf8(self):
        completed = subprocess.run(
            [sys.executable, "-c",
             "import locale, sys; sys.stdout.write(locale.getpreferredencoding(False))"],
            env=dict(os.environ, **LEGACY_LOCALE), capture_output=True, timeout=60,
        )
        self.assertNotEqual(completed.stdout.decode("ascii").lower().replace("-", ""), "utf8")


if __name__ == "__main__":
    unittest.main()
