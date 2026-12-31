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
from orchestration.web import views_json  # noqa: E402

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


FIXTURES = TESTS_DIR / "fixtures" / "usage"


class GoogleFormTests(unittest.TestCase):
    """`agy -p "/usage"` (`R-OG-52.1`), measured on 2026-12-14: tab-separated lines, no model call.

    Changed for R-OG-52.1: the earlier tests ran `agy usage`, which the CLI answers with a
    sign-in error and no window; the measured command is `-p /usage`.
    """

    MEASURED = (FIXTURES / "agy_usage.txt").read_bytes()

    def test_a_signed_out_client_states_no_window_and_no_number(self):
        result, stub = reading("google", {("--version",): b"1.5.30\n"})
        self.assertEqual(result["windows"], [])
        self.assertEqual(result["source"], bridge.NO_SOURCE)
        self.assertEqual(result["reason"], bridge.REFUSAL_NO_READING)
        self.assertEqual(result["cli_version"], "1.5.30")
        self.assertIn(["-p", "/usage"], [call[1:] for call in stub.calls])

    def test_the_measured_line_draws_a_bar_at_zero_with_its_reset(self):
        result, _stub = reading("google", {("-p", "/usage"): self.MEASURED})
        self.assertEqual(
            [(w["name"], w["percent"], w["reset_at"]) for w in result["windows"]],
            [("Gemini Models Weekly Limit", 0, "2026-12-21T18:40:14Z")],
        )

    def test_a_line_at_25_percent_remaining_draws_75(self):
        line = b"Gemini Models\tWeekly Limit Remaining\t25%\t2026-12-21T18:40:14Z\n"
        result, _stub = reading("google", {("-p", "/usage"): line})
        self.assertEqual([w["percent"] for w in result["windows"]], [75])

    def test_a_line_that_is_not_a_window_is_a_notice_and_no_number(self):
        result, _stub = reading("google", {("-p", "/usage"): b"Please sign in.\n"})
        self.assertEqual(result["windows"], [])
        self.assertEqual(result["notices"], ["Please sign in."])


class AppServerStub:
    """A ``Popen`` stand-in for an app server: JSON-RPC lines in, scripted answers out.

    Records every method asked, so a test proves which calls were made and that none is a
    model call (`R-OG-52.3`). ``--version`` and the `vibe_cli` probe argv
    (:data:`bridge.PROVIDER_CLI_PROBES`, v2.9.9) are answered as plain children from
    ``cli_answers``; every other argv speaks JSON-RPC.
    """

    def __init__(self, answers, version=b"", cli_answers=None):
        self.answers = answers
        self.version = version
        self.cli_answers = cli_answers or {}
        self.methods = []
        self.argvs = []
        self.kwargs = []
        self.killed = 0

    def __call__(self, argv, **kwargs):
        self.argvs.append(list(argv))
        self.kwargs.append(dict(kwargs))
        tail = tuple(list(argv)[1:])
        if tail == ("--version",):
            return FormStub.Child(self.version)
        if tail in self.cli_answers:
            return FormStub.Child(self.cli_answers[tail])
        return self._Server(self)

    class _Server:
        def __init__(self, owner):
            import io
            import queue

            self.owner = owner
            self.queue = queue.Queue()
            self.stdout = self
            self.stdin = self
            self.closed = False

        # stdin
        def write(self, data):
            for line in str(data).splitlines():
                if not line.strip():
                    continue
                message = json.loads(line)
                self.owner.methods.append(message["method"])
                if "id" not in message:
                    continue
                answer = self.owner.answers.get(message["method"])
                if answer is not None:
                    reply = dict(answer)
                    reply["id"] = message["id"]
                    self.queue.put(json.dumps(reply) + "\n")

        def flush(self):
            return None

        def close(self):
            self.queue.put("")

        # stdout
        def readline(self):
            return self.queue.get()

        def kill(self):
            self.owner.killed += 1
            self.queue.put("")

        def wait(self, timeout=None):
            return 0


def rpc_reading(slug, answers, version=b"", cli_answers=None):
    stub = AppServerStub(answers, version=version, cli_answers=cli_answers)
    result = bridge.usage_reading(
        slug, spawn=stub, home=str(scratch_home() / "no-cli-data"),
        clock=FROZEN_NOW.timestamp(), resolve=lambda name: "/resolved/" + name,
    )
    return result, stub


class CodexFormTests(unittest.TestCase):
    """`codex app-server` answers `account/rateLimits/read` with no model call (`R-OG-52.2`)."""

    ANSWERS = {
        "initialize": {"result": {}},
        "account/rateLimits/read": json.loads(
            (FIXTURES / "codex_rate_limits.json").read_text(encoding="utf-8")),
    }

    def test_a_full_month_window_draws_a_full_bar_with_its_reset(self):
        result, stub = rpc_reading("openai", self.ANSWERS, b"codex-cli 0.172.0\n")
        self.assertEqual(
            [(w["name"], w["percent"], w["reset_at"]) for w in result["windows"]],
            [("Monthly", 100, "2026-12-28T09:41:39Z")],
        )
        self.assertEqual(result["source"], bridge.SOURCE_CLI)

    def test_no_model_is_called_and_the_child_is_resolved_and_killed(self):
        _result, stub = rpc_reading("openai", self.ANSWERS)
        self.assertEqual(
            stub.methods, ["initialize", "initialized", "account/rateLimits/read"])
        self.assertEqual(stub.argvs[0], ["/resolved/codex", "app-server"])
        self.assertEqual(stub.killed, 1)

    def test_one_window_per_limit_given(self):
        limit = {"limitId": "x", "primary": {"usedPercent": 10, "windowDurationMins": 300},
                 "secondary": {"usedPercent": 40, "windowDurationMins": 10080}}
        answers = dict(self.ANSWERS)
        answers["account/rateLimits/read"] = {"result": {"rateLimitsByLimitId": {"x": limit}}}
        result, _stub = rpc_reading("openai", answers)
        self.assertEqual([(w["name"], w["percent"]) for w in result["windows"]],
                         [("x 5-hour", 10), ("x Weekly", 40)])

    def test_a_server_that_does_not_answer_states_no_window(self):
        result, stub = rpc_reading("openai", {"initialize": {"result": {}}})
        self.assertEqual(result["windows"], [])
        self.assertEqual(result["reason"], "Codex's app server gave no answer to account/rateLimits/read in time.")  # R-OG-89.1: the reason names the call

    def test_a_missing_executable_spawns_nothing(self):
        stub = AppServerStub(self.ANSWERS)
        result = bridge.usage_reading(
            "openai", spawn=stub, home=str(scratch_home() / "no-cli-data"),
            clock=FROZEN_NOW.timestamp(), resolve=lambda name: "")
        self.assertEqual(result["windows"], [])
        self.assertEqual(stub.argvs, [])


class VibeFormTests(unittest.TestCase):
    """`vibe /usage` probed first, `vibe-app-server` `account/read` as in-source fallback (v2.9.9).

    Measured on 3.2.9 on 2026-12-31: `vibe /usage` without a terminal answers
    "Interactive mode needs a terminal" (fixture `vibe_usage_cli.txt`) and prints no usage,
    and `vibe -p "/usage"` is never used because the word would be a model prompt. The
    app server's `account/read` answers `conflict` until a session exists; an ephemeral
    `session/start` runs no turn and spends nothing.
    """

    ANSWERS = {
        "initialize": {"result": {"serverInfo": {"name": "vibe-app-server"}}},
        "session/start": {"result": {"state": {"session": {"id": "s-1"}}}},
        "account/read": json.loads((FIXTURES / "vibe_account.json").read_text(encoding="utf-8")),
    }
    #: The measured 3.2.9 non-interactive output of the `/usage` probe: no window line.
    MEASURED_CLI = {("/usage",): (FIXTURES / "vibe_usage_cli.txt").read_bytes()}

    def test_the_measured_allowance_draws_a_full_bar_with_its_reset(self):
        result, _stub = rpc_reading("mistral", self.ANSWERS, b"vibe 3.2.9\n", self.MEASURED_CLI)
        self.assertEqual(
            [(w["name"], w["percent"], w["reset_at"]) for w in result["windows"]],
            [("Monthly allowance", 100, "2027-01-01T00:00:00Z")],
        )
        self.assertEqual(result["source"], bridge.SOURCE_CLI)
        self.assertEqual(result["cli_version"], "3.2.9")

    def test_the_cli_probe_runs_first_with_no_stdin_and_the_app_server_falls_back(self):
        _result, stub = rpc_reading("mistral", self.ANSWERS, cli_answers=self.MEASURED_CLI)
        self.assertEqual(stub.argvs[0], ["/resolved/vibe", "/usage"])
        self.assertEqual(stub.kwargs[0]["stdin"], bridge.subprocess.DEVNULL)
        self.assertIn(["/resolved/vibe-app-server"], stub.argvs)
        self.assertEqual(
            stub.methods,
            ["initialize", "initialized", "session/start", "account/read"])
        self.assertEqual(stub.killed, 1)

    def test_a_cli_report_with_a_window_needs_no_app_server(self):
        cli = {("/usage",): b"Monthly allowance: 42% used, resets 2027-01-01T00:00:00Z\n"}
        result, stub = rpc_reading("mistral", self.ANSWERS, cli_answers=cli)
        self.assertEqual(
            [(w["name"], w["percent"], w["reset_at"]) for w in result["windows"]],
            [("Monthly allowance", 42, "2027-01-01T00:00:00Z")],
        )
        self.assertEqual(stub.methods, [], "the app server is never spawned")
        self.assertEqual([a[1:] for a in stub.argvs], [["/usage"], ["--version"]])

    def test_the_measured_cli_form_parses_to_no_window(self):
        parsed = bridge.parse_vibe_usage(self.MEASURED_CLI[("/usage",)].decode("utf-8"))
        self.assertEqual(parsed["windows"], [])

    def test_a_remaining_line_draws_100_minus_n(self):
        parsed = bridge.parse_vibe_usage("Weekly allowance: 25% remaining\n")
        self.assertEqual([w["percent"] for w in parsed["windows"]], [75])

    def test_a_silent_cli_stub_falls_back_to_the_rpc_stub(self):
        result, _stub = rpc_reading("mistral", self.ANSWERS, cli_answers={("/usage",): b""})
        self.assertEqual([w["percent"] for w in result["windows"]], [100])

    def test_a_plan_with_no_budget_says_so_and_draws_no_bar(self):
        answers = dict(self.ANSWERS)
        answers["account/read"] = {"result": {"account": {"status": "ready"}}}
        result, _stub = rpc_reading("mistral", answers, cli_answers=self.MEASURED_CLI)
        self.assertEqual(result["windows"], [])
        self.assertEqual(result["notices"], ["This Vibe plan reports no usage allowance."])


class NoUsageCommandTests(unittest.TestCase):
    """The `usage` word is never sent to a client as a prompt (`-p`): it would spend a model call.

    `codex` has no `usage` subcommand at all. Vibe carries `/usage`, but measured on 3.2.9 the
    command is interactive-only (v2.9.9, `R-OG-52.3`): the probe runs the `/usage` word with
    no stdin - never after `-p` - and the app server remains the fallback.
    """

    def test_the_word_usage_is_never_a_prompt_to_a_client_that_reads_it_as_one(self):
        for slug in ("openai", "mistral"):
            with self.subTest(provider=slug):
                self.assertNotIn("-p", bridge.PROVIDER_STATUS_COMMANDS[slug])
                probe = bridge.PROVIDER_CLI_PROBES.get(slug)
                if probe is not None:
                    self.assertNotIn("-p", probe)
                    self.assertNotIn("usage", probe[1:], "only the bare /usage word, no prompt")

    def test_vibe_is_probed_as_the_bare_usage_word_then_the_app_server(self):
        self.assertEqual(bridge.PROVIDER_PARSERS["mistral"], "vibe_cli")
        self.assertEqual(
            bridge.PROVIDER_CLI_PROBES["mistral"],
            (views_json.PROVIDER_EXECUTABLES["mistral"], "/usage"),
        )
        self.assertEqual(bridge.PROVIDER_STATUS_COMMANDS["mistral"], (bridge.VIBE_APP_SERVER,))
        self.assertEqual(bridge.PROVIDER_PARSERS["openai"], "codex")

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
