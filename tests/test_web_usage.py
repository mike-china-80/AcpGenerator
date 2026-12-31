"""Reading usage and driving the provider controls (`R-OG-12.4`-`12.6`, `13.3`, `13.4`, `17`).

What this module measures:

* the status report parser (`R-OG-17.1`): percentages, reset dates, an exhausted
  window and its refusal date, and a percentage outside `0..100` dropped rather
  than clamped;
* the source order the clause fixes - the CLI first, its on-disk data next, the
  documented interface last - and a reading with no value that names its reason
  and draws nothing (`R-OG-17.3`);
* the probe's environment is **set-equal** to `bridge.LAUNCH_ENV_KEYS`, so a
  parent process carrying `ANTHROPIC_API_KEY` hands the child none of it
  (`R-OG-17.2`, `R-OG-8.7`, `L13`);
* the reading is one owner-only sidecar written atomically, a no-value reading
  writes no byte at all, and a sidecar of another version is not a reading
  (`RD-273`);
* a probe that may leave the machine is refused on any non-loopback target, and
  no connection is attempted (`R-A-59`, `RS-259`);
* a CLI that never answers is killed inside a stated band, so it never holds the
  service (`R-OG-17.3`, `L6`);
* "Test" counts the models a stub CLI lists and states one sentence when it
  cannot run (`R-OG-12.6`);
* Measure, Download and Uninstall each act once against a loopback stub and
  record what they did; a stub answering in text is `Discussions only`
  (`R-OG-13.3`, `13.4`);
* the served half: a gauge with its text value, source and time per window, an
  exhausted window's refusal date, the hub's estimate for a provider that
  publishes no percentage, and the disabled-with-reason rendering when the
  service cannot act (`R-OG-13.5`), with no refusal row left;
* rendering either page spawns nothing and opens no connection (`R-OG-17.1`).

Every check runs offline: the CLIs are stubs this module writes, and the local
model interface is a loopback HTTP server this module starts.
"""

import datetime
import http.server
import json
import os
import re
import stat
import sys
import tempfile
import threading
import time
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
from orchestration import acp  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

#: The served assets, read by the rows that prove a page load schedules nothing.
ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"

# The synthetic report of `R-OG-36.1` in the CLI's own wording: a warning line on the
# end of the sign-in, then the two windows the CLI prints for `/usage`.
STATUS_REPORT = "\n".join([
    "Your sign-in ends in 3 days; run claude login to keep usage reporting.",
    "Current session: 7% used \u00b7 resets Dec 10, 6:20am (Europe/Brussels)",
    "Current week (all models): 27% used \u00b7 resets Dec 14, 2am (Europe/Brussels)",
    "",
])
#: The instant the sample's two resets are placed against (`resolve_reset`'s clock).
REPORT_NOW = datetime.datetime(2026, 12, 9, 12, 0, tzinfo=datetime.timezone.utc)


def status_calls(spawn):
    """The status child's spawns only: a read also runs `--version` (`R-OG-36.4`)."""

    return [call for call in spawn.calls if "--version" not in call[0]]


def resolved(name="", **_kwargs):
    """The absolute executable a stub child stands behind (`R-A-62`, `F16`).

    `sys.executable` is the one absolute regular file every host of this suite has,
    so a row that drives a stub child never depends on which provider CLI this
    machine happens to carry - the `F16` rows that prove the resolution itself
    inject their own resolver instead.
    """

    return sys.executable


_RESOLVER = None
#: The resolver as the module shipped it, for the row that proves the resolution
#: itself - `setUpModule` replaces the module attribute so every other row is
#: host-independent.
_REAL_RESOLVER = bridge.spawnable_executable


def setUpModule():
    """Every child driven here is resolved, as production resolves it."""

    global _RESOLVER
    _RESOLVER = mock.patch.object(bridge, "spawnable_executable", resolved)
    _RESOLVER.start()


def tearDownModule():
    _RESOLVER.stop()


class StubChild:
    """One stub child: a fixed output, or a sleep that outlives its timeout."""

    def __init__(self, output=b"", delay=0.0):
        self.output = output
        self.delay = delay
        self.killed = False

    def communicate(self, timeout=None):
        if self.delay:
            if timeout is not None and self.delay > timeout:
                time.sleep(timeout)
                raise bridge.subprocess.TimeoutExpired("stub", timeout)
            time.sleep(self.delay)
        return self.output, b""

    def kill(self):
        self.killed = True
        self.delay = 0.0


class StubSpawn:
    """A ``Popen`` stand-in: records its argv and environment, hands back a child."""

    def __init__(self, output=b"", delay=0.0, error=None):
        self.output = output
        self.delay = delay
        self.error = error
        self.calls = []

    def __call__(self, argv, **kwargs):
        self.calls.append((list(argv), dict(kwargs)))
        if self.error is not None:
            raise self.error
        return StubChild(self.output, self.delay)


class ParserTests(unittest.TestCase):
    """`R-OG-36.1`..`36.3`: the CLI's own wording, placed by its zone, nothing dropped."""

    def test_the_sample_gives_two_windows_with_their_reset_instants_and_one_notice(self):
        report = bridge.parse_status(STATUS_REPORT, now=REPORT_NOW)
        windows = report["windows"]
        self.assertEqual(
            [(window["name"], window["percent"]) for window in windows],
            [("Current session", 7), ("Current week (all models)", 27)],
        )
        self.assertEqual(windows[0]["reset_at"], "2026-12-10T05:20:00Z")
        self.assertEqual(windows[1]["reset_at"], "2026-12-14T01:00:00Z")
        self.assertEqual(windows[0]["reset"], "Dec 10, 6:20am (Europe/Brussels)")
        self.assertEqual(
            report["notices"],
            ["Your sign-in ends in 3 days; run claude login to keep usage reporting."],
        )

    def test_a_third_current_week_line_gives_a_third_window(self):
        extra = STATUS_REPORT + "Current week (Opus only): 3% used \u00b7 resets Dec 14, 2am (Europe/Brussels)\n"
        windows = bridge.parse_status(extra, now=REPORT_NOW)["windows"]
        self.assertEqual(len(windows), 3)
        self.assertEqual(windows[2]["name"], "Current week (Opus only)")

    def test_a_percentage_over_the_scale_is_kept_for_the_sentence_not_clamped(self):
        windows = bridge.parse_status("Current session: 140% used", now=REPORT_NOW)["windows"]
        self.assertEqual(len(windows), 1)
        self.assertEqual(windows[0]["percent"], 140)

    def test_an_unreadable_line_is_a_notice_and_never_dropped(self):
        report = bridge.parse_status("Something the CLI now says\n", now=REPORT_NOW)
        self.assertEqual(report["windows"], [])
        self.assertEqual(report["notices"], ["Something the CLI now says"])

    def test_a_report_says_nothing_yields_no_window_and_no_notice(self):
        self.assertEqual(bridge.parse_status("", now=REPORT_NOW), {"windows": [], "notices": []})

    def test_a_reset_in_december_placed_in_january_takes_the_next_year(self):
        at = datetime.datetime(2026, 12, 30, tzinfo=datetime.timezone.utc)
        self.assertEqual(
            bridge.resolve_reset("Jan 3, 2am (Europe/Brussels)", now=at),
            "2027-01-03T01:00:00Z",
        )

    def test_a_reset_no_zone_or_unknown_zone_is_shown_as_written(self):
        self.assertEqual(bridge.resolve_reset("Dec 14, 2am", now=REPORT_NOW), "")
        self.assertEqual(bridge.resolve_reset("Dec 14, 2am (Nowhere/Zone)", now=REPORT_NOW), "")
        report = bridge.parse_status(
            "Current week (all models): 27% used \u00b7 resets Dec 14, 2am (Nowhere/Zone)",
            now=REPORT_NOW,
        )
        self.assertEqual(report["windows"][0]["reset"], "Dec 14, 2am (Nowhere/Zone)")
        self.assertEqual(report["windows"][0]["reset_at"], "")

    def test_the_cli_version_is_the_first_version_number_it_states(self):
        self.assertEqual(bridge.parse_version("2.1.341 (Claude Code)\n"), "2.1.341")
        self.assertEqual(bridge.parse_version(""), "")


class SourceOrderTests(unittest.TestCase):
    """`R-OG-17.1`: CLI first, its data next, the interface last, then the reason."""

    def test_the_cli_report_wins_over_the_on_disk_data(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / bridge.PROVIDER_DATA_FILES["anthropic"]
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"session": 5}), encoding="utf-8")
            reading = bridge.usage_reading(
                "anthropic", spawn=StubSpawn(STATUS_REPORT.encode()), home=home
            )
        self.assertEqual(reading["source"], bridge.SOURCE_CLI)
        self.assertEqual(len(reading["windows"]), 2)

    def test_the_on_disk_data_answers_when_the_cli_cannot_run(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / bridge.PROVIDER_DATA_FILES["anthropic"]
            path.parent.mkdir(parents=True)
            path.write_text(
                json.dumps({"session": {"percent": 12, "reset": "2026-12-08"}}),
                encoding="utf-8",
            )
            reading = bridge.usage_reading(
                "anthropic", spawn=StubSpawn(error=OSError("no cli")), home=home
            )
        self.assertEqual(reading["source"], bridge.SOURCE_DISK)
        self.assertEqual(reading["windows"][0]["percent"], 12)

    def test_the_documented_interface_is_the_last_source(self):
        stub = fixtures.LoopbackOllama({"/usage": {"monthly": {"percent": 33}}})
        try:
            reading = bridge.usage_reading(
                "kimi", spawn=StubSpawn(error=OSError("no cli")), home="",
                interface=("127.0.0.1", stub.port), timeout=5.0,
            )
        finally:
            stub.close()
        self.assertEqual(reading["source"], bridge.SOURCE_INTERFACE)
        self.assertEqual(reading["windows"][0]["percent"], 33)

    def test_no_source_states_the_reason_and_no_window(self):
        reading = bridge.usage_reading(
            "qwen", spawn=StubSpawn(error=OSError("no cli")), home=""
        )
        self.assertEqual(reading["source"], bridge.NO_SOURCE)
        self.assertEqual(reading["windows"], [])
        self.assertEqual(reading["reason"], bridge.REFUSAL_NO_READING)


class ProbeEnvironmentTests(unittest.TestCase):
    """`R-OG-17.2`, `L13`: the child receives the allowlist and nothing else."""

    def test_the_probe_environment_is_set_equal_to_the_allowlist(self):
        spawn = StubSpawn(STATUS_REPORT.encode())
        with mock.patch.dict(
            os.environ,
            {"ANTHROPIC_API_KEY": "sk-ant-planted", "AWS_SECRET_ACCESS_KEY": "planted"},
        ):
            bridge.cli_reading("anthropic", spawn=spawn)
        _argv, kwargs = spawn.calls[0]
        # `R-OG-79.6`: a client start also switches the client's self-update off.
        self.assertEqual(set(kwargs["env"]), (set(bridge.LAUNCH_ENV_KEYS) & set(os.environ))
                         | set(acp.NO_SELF_UPDATE))
        self.assertNotIn("ANTHROPIC_API_KEY", kwargs["env"])
        self.assertNotIn("sk-ant-planted", json.dumps(kwargs["env"]))
        self.assertEqual(kwargs["stdin"], bridge.subprocess.DEVNULL)

    def test_a_dict_carrying_a_key_reddens_the_equality(self):
        planted = dict(bridge._environment(), ANTHROPIC_API_KEY="sk-ant-planted")
        self.assertNotEqual(set(planted), set(bridge.LAUNCH_ENV_KEYS) & set(os.environ))

    def test_the_argv_is_the_resolved_executable_and_the_status_command(self):
        """`R-A-62`/`F16`: the child is an absolute executable, not a bare name."""

        spawn = StubSpawn(STATUS_REPORT.encode())
        bridge.cli_reading("anthropic", spawn=spawn)
        command = list(bridge.PROVIDER_STATUS_COMMANDS["anthropic"])
        self.assertEqual(spawn.calls[0][0], [sys.executable] + command[1:])
        self.assertNotEqual(spawn.calls[0][0][0], command[0],
                            "the bare name is never what reaches a spawn")

    def test_an_unresolvable_command_spawns_nothing(self):
        """`F16`: an executable this machine does not carry runs no child."""

        spawn = StubSpawn(STATUS_REPORT.encode())
        windows = bridge.cli_reading("anthropic", spawn=spawn, resolve=lambda name: "")["windows"]
        self.assertEqual(windows, [])
        self.assertEqual(spawn.calls, [], "no child, so source 2 answers instead")

    def test_a_file_named_like_the_client_beside_the_service_is_not_run(self):
        """`F16`: a `claude` in the working directory is not the operator's CLI."""

        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory) / "claude"
            planted.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            planted.chmod(0o755)
            self.assertEqual(
                _REAL_RESOLVER("claude", environ={"PATH": "."}, home=directory),
                "",
                "a relative PATH entry resolves against the service's own directory",
            )
            self.assertEqual(
                _REAL_RESOLVER(
                    "claude", environ={"PATH": str(planted.parent)}, home=directory
                ),
                str(planted),
                "the paired control: an absolute entry does find it",
            )


class DeadlineBandTests(unittest.TestCase):
    """`L6`: a bound, five samples, a measured range."""

    def test_a_cli_that_never_answers_is_killed_inside_the_band(self):
        timeout = 0.1
        samples = []
        for _sample in range(5):
            started = time.monotonic()
            windows = bridge.cli_reading(
                "anthropic", spawn=StubSpawn(STATUS_REPORT.encode(), delay=5.0),
                timeout=timeout,
            )["windows"]
            samples.append(time.monotonic() - started)
            self.assertEqual(windows, [])
        self.assertLess(max(samples), 2.0, samples)
        self.assertGreaterEqual(min(samples), timeout / 2, samples)


class SidecarTests(unittest.TestCase):
    """`RD-273`: one owner-only file, written atomically, and nothing for no value."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()

    def tearDown(self):
        self.directory.cleanup()

    def test_a_reading_is_persisted_at_the_declared_path(self):
        reply = bridge.probe_usage(
            self.root, {"provider": "anthropic"},
            spawn=StubSpawn(STATUS_REPORT.encode()), home="",
        )
        self.assertEqual(reply["code"], bridge.OK)
        path = self.root / bridge.USAGE_DIRECTORY / "anthropic.json"
        self.assertTrue(path.is_file())
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(payload["version"], bridge.READING_VERSION)
        self.assertEqual(payload["provider"], "anthropic")
        self.assertEqual(len(payload["windows"]), 2)
        self.assertFalse(list(path.parent.glob("*.tmp")), "the write is atomic")

    def test_the_reading_is_owner_only(self):
        if os.name == "nt":
            self.skipTest("BLK-POSIX-MODE: the host reports no POSIX mode")
        path = bridge.reading_path(self.root, "anthropic")
        bridge.write_json_owner_only(path, {"version": 1, "windows": [1]})
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), bridge.USAGE_MODE)
        self.assertEqual(
            stat.S_IMODE(path.parent.stat().st_mode), bridge.USAGE_DIRECTORY_MODE
        )

    def test_a_reading_with_no_value_writes_no_reading_and_stamps_the_read(self):
        """`S1-50`: the reading stays absent, its stamp is written.

        The stamp is what keeps a failing CLI throttled; it carries no window, no
        source and no percentage, so nothing a later reader could mistake for a
        measurement exists.
        """

        reply = bridge.probe_usage(
            self.root, {"provider": "anthropic"},
            spawn=StubSpawn(error=OSError("no cli")), home="", now=0.0,
        )
        self.assertEqual(reply["code"], bridge.NO_VALUE)
        self.assertFalse((self.root / bridge.USAGE_DIRECTORY / "anthropic.json").exists())
        stamp = self.root / bridge.USAGE_DIRECTORY / "anthropic.read.json"
        self.assertTrue(stamp.is_file())
        self.assertEqual(sorted(bridge.json.loads(stamp.read_text(encoding="utf-8"))),
                         ["read_epoch", "version"])

    def test_an_unknown_provider_is_refused_before_any_spawn(self):
        spawn = StubSpawn(STATUS_REPORT.encode())
        reply = bridge.probe_usage(self.root, {"provider": "oracle"}, spawn=spawn, home="")
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(spawn.calls, [])


class EgressTests(unittest.TestCase):
    """`R-A-59`, `RS-259`: nothing but loopback, and no connection when refused."""

    def test_a_non_loopback_target_is_refused_without_connecting(self):
        with mock.patch.object(
            bridge.http.client, "HTTPConnection",
            side_effect=AssertionError("a refused egress connected"),
        ):
            self.assertIsNone(bridge.loopback_json(11434, "/usage", host="192.0.2.10"))
        for host in ("example.com", "10.0.0.1", "0.0.0.0"):
            with self.subTest(host=host):
                self.assertIsNotNone(bridge.loopback_refusal(host))

    def test_every_loopback_name_is_admitted(self):
        for host in bridge.LOOPBACK_NAMES:
            with self.subTest(host=host):
                self.assertIsNone(bridge.loopback_refusal(host))

    def test_a_redirect_is_never_followed(self):
        stub = fixtures.LoopbackOllama({}, status=302)
        try:
            self.assertIsNone(bridge.loopback_json(stub.port, "/usage", timeout=5.0))
        finally:
            stub.close()


class ProviderActionTests(unittest.TestCase):
    """`R-OG-12.6`: three models counted, and one sentence when nothing answers."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()

    def tearDown(self):
        self.directory.cleanup()

    def test_a_stub_listing_three_models_answers_three(self):
        with mock.patch.object(bridge, "listing_reading", return_value=(
                ["opus", "sonnet", "haiku"], 0, bridge.LISTING_ANSWERED)):
            reply = bridge.provider_action(
                self.root, {"provider": "anthropic", "verb": "test"},
                resolve=lambda _name: sys.executable)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["count"], 3)

    def test_an_unresolvable_cli_is_refused_before_any_spawn(self):
        """`F16`: "cannot be run" covers "not on this machine", with one sentence."""

        spawn = StubSpawn(b"opus\n")
        reply = bridge.provider_action(
            self.root, {"provider": "anthropic", "verb": "test"}, spawn=spawn,
            resolve=lambda name: "",
        )
        self.assertEqual(reply["code"], bridge.NO_VALUE)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NO_PROVIDER_CLI)
        self.assertEqual(spawn.calls, [])

    def test_an_unreachable_cli_states_one_sentence(self):
        reply = bridge.provider_action(
            self.root, {"provider": "anthropic", "verb": "test"},
            spawn=StubSpawn(error=OSError("absent")), resolve=lambda _name: sys.executable,
        )
        self.assertEqual(reply["code"], bridge.NO_VALUE)
        self.assertEqual(reply["reason"],
                         f"claude model listing: {bridge.REFUSAL_LISTING_NOT_STARTED}")
        self.assertNotIn("\n", reply["reason"])

    def test_an_unknown_verb_is_refused(self):
        reply = bridge.provider_action(
            self.root, {"provider": "anthropic", "verb": "delete"}, spawn=StubSpawn(b"")
        )
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], "Unknown provider action.")


class LocalModelActionTests(unittest.TestCase):
    """`R-OG-13.3`, `R-OG-13.4`: three verbs, one action each, and the two verdicts."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()

    def tearDown(self):
        self.directory.cleanup()

    def test_measure_records_the_native_tool_verdict(self):
        stub = fixtures.LoopbackOllama({"/api/chat": {"message": {"tool_calls": [{"id": "1"}]}}})
        try:
            with mock.patch.object(bridge, "structured_outcome_probe", return_value=True):
                reply = bridge.model_action(
                    self.root, {"model": "llama3:8b", "verb": "measure"},
                    endpoint=("127.0.0.1", stub.port), timeout=5.0,
                )
        finally:
            stub.close()
        self.assertEqual(reply["code"], bridge.OK)
        self.assertTrue(reply["record"]["native_tools"])
        self.assertEqual(reply["record"]["verdict"], views_json.VERDICT_STEP)
        self.assertEqual(len(stub.requests), 1)
        self.assertEqual(stub.requests[0][0], "POST")

    def test_measure_records_the_text_only_verdict(self):
        stub = fixtures.LoopbackOllama({"/api/chat": {"message": {"content": "noon"}}})
        try:
            reply = bridge.model_action(
                self.root, {"model": "mistral:7b", "verb": "measure"},
                endpoint=("127.0.0.1", stub.port), timeout=5.0,
            )
        finally:
            stub.close()
        self.assertFalse(reply["record"]["native_tools"])
        self.assertEqual(reply["record"]["verdict"], views_json.VERDICT_DISCUSSION)

    def test_download_and_uninstall_act_once_and_are_recorded(self):
        stub = fixtures.LoopbackOllama({"/api/pull": {"status": "success"},
                               "/api/delete": {"status": "success"}})
        try:
            pulled = bridge.model_action(
                self.root, {"model": "qwen2.5:7b", "verb": "download"},
                endpoint=("127.0.0.1", stub.port), timeout=5.0,
            )
            removed = bridge.model_action(
                self.root, {"model": "qwen2.5:7b", "verb": "uninstall"},
                endpoint=("127.0.0.1", stub.port), timeout=5.0,
            )
        finally:
            stub.close()
        self.assertEqual(pulled["record"]["state"], "downloaded")
        self.assertEqual(pulled["record"]["progress"], "unmeasured")
        self.assertEqual(removed["record"]["state"], "uninstalled")
        self.assertEqual(len(stub.requests), 2)
        models = bridge.read_measurements(self.root)
        self.assertIn("qwen2.5:7b", models)

    def test_an_empty_body_is_a_successful_delete(self):
        connection = mock.Mock()
        connection.getresponse.return_value.status = 200
        connection.getresponse.return_value.read.return_value = b""
        with mock.patch.object(bridge.http.client, "HTTPConnection", return_value=connection):
            reply = bridge.model_action(self.root, {"model": "llama3:8b", "verb": "uninstall"})
        self.assertEqual(reply["record"]["state"], "uninstalled")

    def test_a_started_action_answers_at_once_and_records_its_end(self):
        release = threading.Event()

        def slow(port, path, host, method, payload, timeout):
            release.wait(5)
            return None, "Ollama refused the action: out of memory"

        with mock.patch.object(bridge, "_ollama_call", slow):
            reply = bridge.start_model_action(self.root, {"model": "big:35b", "verb": "measure"})
            self.assertEqual(reply["record"]["activity"], "running")
            release.set()
            for thread in threading.enumerate():
                if thread.name == "model-action":
                    thread.join(5)
        record = bridge.read_measurements(self.root)["big:35b"]
        self.assertEqual(record["activity"], "failed")
        self.assertIn("out of memory", record["error"])

    def test_an_answer_with_no_interface_states_no_value(self):
        reply = bridge.model_action(
            self.root, {"model": "llama3:8b", "verb": "measure"},
            endpoint=("127.0.0.1", 1), timeout=0.2,
        )
        self.assertEqual(reply["code"], bridge.NO_VALUE)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NO_OLLAMA)

    def test_a_non_loopback_endpoint_is_refused_before_any_request(self):
        reply = bridge.model_action(
            self.root, {"model": "llama3:8b", "verb": "download"},
            endpoint=("192.0.2.10", 11434),
        )
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], bridge.REFUSAL_EGRESS)


class ProtocolTests(unittest.TestCase):
    """`handle`: the load-time read is admitted, every other action is not."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)

    def tearDown(self):
        self.directory.cleanup()

    def test_an_unconfirmed_usage_read_is_admitted_and_spawns_once(self):
        """`S1-50` reverses v2.5.0 here: the page load reads, the click confirms.

        The same three assertions, in the direction the clause now gives them: the
        request is admitted (`ok`), exactly one child runs, and only the reading
        sidecar is written - no run row, no audit row, nothing a mutation records.
        """

        spawn = StubSpawn(STATUS_REPORT.encode())
        reply = bridge.handle(
            self.root, {"action": "usage", "provider": "anthropic"}, spawn=spawn
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(len(status_calls(spawn)), 1)
        self.assertTrue(reply["spawned"])
        self.assertTrue((self.root / bridge.USAGE_DIRECTORY / "anthropic.json").is_file())
        stamp = self.root / bridge.USAGE_DIRECTORY / "anthropic.read.json"
        self.assertTrue(stamp.is_file(), "the throttle has a stamp to read")
        self.assertEqual(
            stamp.stat().st_mode & 0o600, 0o600, "the stamp is owner-only"
        )

    def test_a_confirmed_usage_probe_answers_and_persists(self):
        reply = bridge.handle(
            self.root,
            {"action": "usage", "provider": "anthropic", "confirm": True},
            spawn=StubSpawn(STATUS_REPORT.encode()),
        )
        self.assertEqual(reply["code"], bridge.OK)
        self.assertTrue((self.root / bridge.USAGE_DIRECTORY / "anthropic.json").is_file())

    def test_an_unknown_action_is_refused(self):
        reply = bridge.handle(
            self.root, {"action": "delete", "confirm": True}, spawn=StubSpawn(b"")
        )
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)


class AutomaticReadTests(unittest.TestCase):
    """`R-OG-17.1` as `S1-50` admits it: on each load, once per interval, two sources."""

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.root = Path(cls.directory.name) / "state"
        seeder.seed(cls.root, runs=1, running=False, questions=False)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_two_loads_inside_the_interval_spawn_once_per_provider(self):
        spawn = StubSpawn(STATUS_REPORT.encode())
        first = bridge.handle(
            self.root, {"action": "usage", "provider": "anthropic"}, spawn=spawn,
            now=1000.0,
        )
        second = bridge.handle(
            self.root, {"action": "usage", "provider": "anthropic"}, spawn=spawn,
            now=1000.0 + bridge.USAGE_INTERVAL_SECONDS / 2,
        )
        self.assertEqual(first["code"], bridge.OK)
        self.assertEqual(len(status_calls(spawn)), 1, "the second load re-read inside the window")
        self.assertEqual(second["code"], bridge.OK)
        self.assertFalse(second["spawned"], "the second load reports the stored read")
        self.assertEqual(second["reading"]["source"], first["reading"]["source"])
        self.assertEqual(second["reading"]["read_at"], first["reading"]["read_at"])

    def test_two_loads_apart_spawn_twice(self):
        spawn = StubSpawn(STATUS_REPORT.encode())
        bridge.handle(self.root, {"action": "usage", "provider": "kimi"},
                      spawn=spawn, now=2000.0)
        bridge.handle(self.root, {"action": "usage", "provider": "kimi"},
                      spawn=spawn, now=2000.0 + bridge.USAGE_INTERVAL_SECONDS + 1)
        self.assertEqual(len(status_calls(spawn)), 2)

    def test_a_failing_cli_is_throttled_too(self):
        """A provider with no CLI must not spawn a child on every single load."""

        spawn = StubSpawn(error=OSError("no cli"))
        first = bridge.handle(self.root, {"action": "usage", "provider": "qwen"},
                              spawn=spawn, now=3000.0)
        second = bridge.handle(self.root, {"action": "usage", "provider": "qwen"},
                               spawn=spawn, now=3000.0 + 1.0)
        self.assertEqual(first["code"], bridge.NO_VALUE)
        self.assertEqual(second["code"], bridge.NO_VALUE)
        self.assertEqual(len(status_calls(spawn)), 1)
        self.assertFalse(
            (self.root / bridge.USAGE_DIRECTORY / "qwen.json").is_file(),
            "a reading with no value is never persisted",
        )

    def test_the_credentialed_source_makes_no_call_without_a_click(self):
        """`R-OG-17.1`'s third form is the operator's, and a load never reaches it."""

        spawn = StubSpawn(error=OSError("no cli"))
        with mock.patch.object(
            bridge.http.client, "HTTPConnection",
            side_effect=AssertionError("a load connected to a provider"),
        ):
            reply = bridge.handle(
                self.root, {"action": "usage", "provider": "google"},
                spawn=spawn, interface=("127.0.0.1", 1), now=4000.0,
            )
        self.assertIn(reply["code"], (bridge.NO_VALUE, bridge.OK))
        self.assertNotEqual(reply.get("reading", {}).get("source"),
                            bridge.SOURCE_INTERFACE)

    def test_a_confirmed_click_is_not_throttled(self):
        spawn = StubSpawn(STATUS_REPORT.encode())
        bridge.handle(self.root, {"action": "usage", "provider": "openrouter"},
                      spawn=spawn, now=5000.0)
        reply = bridge.handle(
            self.root,
            {"action": "usage", "provider": "openrouter", "confirm": True},
            spawn=spawn, now=5000.0 + 1.0,
        )
        self.assertEqual(reply["code"], bridge.OK)
        self.assertEqual(len(status_calls(spawn)), 2, "a click reads what it asked for")

    def test_the_two_automatic_sources_are_the_two_the_clause_names(self):
        self.assertEqual(bridge.AUTO_SOURCES, (bridge.SOURCE_CLI, bridge.SOURCE_DISK))
        self.assertNotIn(bridge.SOURCE_INTERFACE, bridge.AUTO_SOURCES)
        self.assertGreater(bridge.USAGE_INTERVAL_SECONDS, 0)


class ShippedResolverTests(unittest.TestCase):
    """`F16`: the resolver that ships answers an absolute path, or nothing.

    Every other row of this module replaces `bridge.spawnable_executable` in
    `setUpModule`, so the one function that decides what a child executes was the
    one thing no row read: a build whose resolver returned the bare name it was
    given stayed green, and `R-A-62`'s absolute-executable rule rested on a patch.
    This class drives the shipped function itself (`_REAL_RESOLVER`, taken before
    that patch) against a stub executable it writes.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.bin = Path(self.directory.name) / "bin"
        self.bin.mkdir()
        self.tool = self.bin / "acp-stub-tool"
        self.tool.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        self.tool.chmod(0o755)

    def test_a_bare_name_becomes_the_absolute_file_on_the_service_path(self):
        environ = {"PATH": str(self.bin)}
        self.assertEqual(_REAL_RESOLVER("acp-stub-tool", environ=environ),
                         str(self.tool))
        self.assertNotEqual(_REAL_RESOLVER("acp-stub-tool", environ=environ),
                            "acp-stub-tool",
                            "the bare name is what F16 shipped, not what it may return")

    def test_a_name_this_machine_does_not_carry_resolves_to_nothing(self):
        self.assertEqual(
            _REAL_RESOLVER("acp-no-such-tool-anywhere", environ={"PATH": str(self.bin)}),
            "",
        )

    def test_a_group_writable_file_is_not_an_executable(self):
        self.tool.chmod(0o775)
        if os.name == "nt":
            self.skipTest("mode bits are one value per file on this platform")
        self.assertEqual(_REAL_RESOLVER("acp-stub-tool", environ={"PATH": str(self.bin)}),
                         "")


class JoinedRenderTests(unittest.TestCase):
    """`R-OG-17.1`: the read a page load starts is the one the page renders.

    The clause's Check is one sentence about two halves: a load reads the CLI's own
    report, and the page renders its percentages and reset dates with no click.
    Until this class, every row proved one half - the read answered windows, the
    page rendered a sidecar this module had written itself - so a tier that read
    into a shape the renderer could not project stayed green. This row runs the
    service's own read from a stub CLI's report and renders the page from what the
    read left behind, with no seed and no click.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        # The read is the service's (`bridge.handle`), so the root carries console
        # state as well as the machine state the page renders (`R-OG-17.1`).
        seeder.seed(self.root, runs=1, running=False, questions=False)
        fixtures.write_host_state(self.root)

    def tearDown(self):
        self.directory.cleanup()

    def page(self):
        return server.render_providers_page(
            views_json.host_snapshot(self.root), views_json.usage_readings(self.root),
            "127.0.0.1:1", "ENFORCED",
        )

    def test_a_load_s_own_read_is_what_the_page_renders(self):
        spawn = StubSpawn(STATUS_REPORT.encode())
        reply = bridge.handle(
            self.root, {"action": "usage", "provider": "anthropic"},
            spawn=spawn, now=REPORT_NOW.timestamp(),
        )
        self.assertEqual(reply["code"], bridge.OK)
        self.assertTrue(reply["spawned"], "the load itself started the read")
        self.assertEqual(len(status_calls(spawn)), 1)
        body = self.page()
        for label, percent in (("Current session", 7), ("Current week (all models)", 27)):
            with self.subTest(window=label):
                self.assertIn(f'data-window="{label}"', body)
                self.assertIn(f"{label}: {percent}% used", body)
        self.assertIn('<time data-utc="2026-12-10T05:20:00Z">', body)
        self.assertIn('<time data-utc="2026-12-14T01:00:00Z">', body)
        self.assertIn("Your sign-in ends in 3 days", body)
        self.assertIn("Read from", body)
        self.assertIn(reply["reading"]["read_at"], body,
                      "the page states the time of the read this load made")

    def test_the_seeded_page_carries_no_gauge_where_the_load_read_nothing(self):
        """The paired control: without the read, the same page draws no percentage."""

        spawn = StubSpawn(error=OSError("no cli"))
        reply = bridge.handle(
            self.root, {"action": "usage", "provider": "anthropic"},
            spawn=spawn, now=6100.0,
        )
        self.assertEqual(reply["code"], bridge.NO_VALUE)
        body = self.page()
        self.assertNotIn("% used", body)
        self.assertNotIn("<meter", body)


#: A scheduled repeat, in any of the shapes this script could carry one. The run
#: list's own poll is a different surface (`RS-401`), so the scan is scoped to the
#: load-time read's function rather than to the file.
TIMER = re.compile(r"setInterval|setTimeout|requestAnimationFrame")
#: The read's declaration, and the one place the page calls it.
READ_DECLARED = "function primeUsage() {"
READ_CALLED = "    primeUsage();"


def usage_source():
    return (ASSETS / "app.js").read_text(encoding="utf-8")


def read_body(source):
    """The text of the load-time read's own function (`R-OG-17.1`)."""

    start = source.index(READ_DECLARED)
    end = source.index("\n  }\n", start) + len("\n  }\n")
    return source[start:end]


def usage_timers(source):
    """Every timer the load-time read carries. None is allowed."""

    return TIMER.findall(read_body(source))


def calls_of_the_read(source):
    """How many times the page invokes the load-time read."""

    return len(re.findall(r"^\s*primeUsage\(\);$", source, re.M))


class NoTimerTests(unittest.TestCase):
    """`R-OG-17.1`: "a page load, not a timer" - the limb no row asserted.

    A timer would spend the operator's quota while the page sat open, and the
    clause forbids exactly that. The paired control is the same source with one
    `setInterval` inside the read's function: a plant built from a string, so the
    scan cannot pass on a script that never schedules anything either.
    """

    def test_the_read_runs_once_per_load_and_no_timer(self):
        source = usage_source()
        self.assertEqual(usage_timers(source), [], "the read carries no timer")
        # Changed for R-OG-52.5: the Auto-refresh toggle (a timer the operator presses, which
        # amends "there is no timer" of R-OG-17.1 for this page) reads again through the same
        # function, so there are two calls: one at load and one in `refresh`, behind its
        # 30-second gate. The read's own function still carries no timer.
        self.assertEqual(calls_of_the_read(source), 2, "one call at load, one gated in refresh")
        self.assertEqual(len(re.findall(r"^    primeUsage\(\);$", source, re.M)), 1,
                         "one call at load")
        self.assertIn('if (document.querySelector("article[data-provider]")) {',
                      source, "the call belongs to a page that carries cards")
        start = source.index('if (document.querySelector("article[data-provider]")) {')
        self.assertIn(READ_CALLED, source[start:start + 200],
                      "the call sits inside that guard, not in a scheduler")

    def test_the_served_page_asks_no_meta_refresh(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / "state"
        root.mkdir()
        fixtures.write_host_state(root)
        seeded_reading(root)
        body = server.render_providers_page(
            views_json.host_snapshot(root), views_json.usage_readings(root),
            "127.0.0.1:1", "ENFORCED",
        )
        self.assertNotIn("http-equiv", body, "a meta refresh is a timer by another name")

    def test_a_planted_timer_reddens_the_same_scan(self):
        source = usage_source()
        planted = source.replace(
            READ_DECLARED,
            READ_DECLARED + "\n    window.setInterval(primeUsage, 60000);",
        )
        self.assertNotEqual(planted, source, "the plant changed the script")
        self.assertEqual(usage_timers(planted), ["setInterval"])



def seeded_reading(root, slug="anthropic", payload=None):
    """Write one reading sidecar, as the service would (`RD-273`)."""

    path = Path(root) / bridge.USAGE_DIRECTORY / f"{slug}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    report = bridge.parse_status(STATUS_REPORT, now=REPORT_NOW)
    path.write_text(json.dumps(payload or {
        "version": bridge.READING_VERSION,
        "provider": slug,
        "source": bridge.SOURCE_CLI,
        "read_at": "2026-12-08T09:00:00Z",
        "windows": report["windows"],
        "notices": report["notices"],
        "cli_version": "2.1.341",
        "reason": "",
    }), encoding="utf-8")
    return path


class ServedUsageTests(unittest.TestCase):
    """`R-OG-12.4`, `12.5`, `17.3`: what a card says, and what it refuses to say."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        fixtures.write_host_state(self.root)

    def tearDown(self):
        self.directory.cleanup()

    def report(self, readings=None, service=server.SERVICE_DISABLED):
        return views_json.providers(
            views_json.host_snapshot(self.root), readings
        )

    def page(self, readings=None, service=server.SERVICE_DISABLED):
        return server.render_providers_page(
            views_json.host_snapshot(self.root), readings, "127.0.0.1:1", "ENFORCED",
            service=service,
        )

    def test_a_seeded_reading_renders_a_gauge_value_source_and_time_per_window(self):
        seeded_reading(self.root)
        body = self.page(views_json.usage_readings(self.root))
        for label, percent in (("Current session", 7), ("Current week (all models)", 27)):
            with self.subTest(window=label):
                self.assertIn(f'data-window="{label}"', body)
                self.assertIn(f'value="{percent}"', body)
                self.assertIn(f"{label}: {percent}% used", body)
        self.assertIn('role="meter"', body)
        self.assertIn("Read from cli status at", body)
        self.assertIn('<time data-utc="2026-12-08T09:00:00Z">', body)
        self.assertIn('<time data-utc="2026-12-10T05:20:00Z">', body)
        self.assertIn("CLI version 2.1.341.", body)

    def test_the_sign_in_warning_renders_as_a_notice_and_draws_no_gauge(self):
        seeded_reading(self.root)
        body = self.page(views_json.usage_readings(self.root))
        self.assertIn('<p class="usage-notice">Your sign-in ends in 3 days', body)
        self.assertEqual(body.count('role="meter"'), 2, "two windows, two gauges, no more")

    def test_an_exhausted_window_shows_its_refusal_date_and_no_gauge(self):
        seeded_reading(self.root, payload={
            "version": bridge.READING_VERSION, "provider": "anthropic",
            "source": bridge.SOURCE_CLI, "read_at": "2026-12-08T09:00:00Z",
            "windows": [{"name": "Current week (all models)", "percent": None, "reset": "",
                         "reset_at": "", "exhausted": True,
                         "refused": "2026-12-01T00:00:00Z"}],
            "notices": [], "cli_version": "", "reason": "",
        })
        body = self.page(views_json.usage_readings(self.root))
        self.assertIn("Current week (all models) exhausted, refused 2026-12-01T00:00:00Z.", body)
        self.assertNotIn('role="meter"', body)

    def test_a_percentage_over_the_scale_is_text_and_no_meter(self):
        seeded_reading(self.root, payload={
            "version": bridge.READING_VERSION, "provider": "anthropic",
            "source": bridge.SOURCE_CLI, "read_at": "2026-12-08T09:00:00Z",
            "windows": [{"name": "Current session", "percent": 140, "reset": "",
                         "reset_at": "", "exhausted": False, "refused": ""}],
            "notices": [], "cli_version": "", "reason": "",
        })
        body = self.page(views_json.usage_readings(self.root))
        self.assertIn("Current session: 140% used. Outside 0 to 100", body)
        self.assertNotIn('role="meter"', body)

    def test_a_provider_with_no_percentage_renders_the_three_values_and_the_label(self):
        fixtures.write_host_state(self.root, providers={
            **fixtures.HOST_PROVIDERS,
            "google": {"version": "1.2.3", "connected": True, "auth": "api_key",
                       "key_present": False,
                       "estimate": {"tokens_used": 4200, "estimate": 9000, "runs": 3}},
        })
        body = self.page()
        self.assertIn("4200 tokens used in the current window", body)
        self.assertIn("estimate 9000 drawn from exhausted windows", body)
        self.assertIn("3 runs behind it", body)
        self.assertIn(views_json.ESTIMATE_LABEL, body)
        self.assertNotIn('<meter', body)

    def test_no_reading_states_its_reason_and_draws_no_gauge(self):
        body = self.page()
        self.assertIn(views_json.NO_READING, body)
        self.assertNotIn("<meter", body)

    def test_a_sidecar_of_another_version_is_not_a_reading(self):
        path = seeded_reading(self.root)
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["version"] = 1  # the v2.7.0 sidecar: another version, not a reading
        path.write_text(json.dumps(payload), encoding="utf-8")
        self.assertEqual(views_json.usage_readings(self.root), {})
        self.assertNotIn("<meter", self.page())

    def test_a_corrupt_sidecar_is_not_a_reading(self):
        path = seeded_reading(self.root)
        path.write_text("{not json", encoding="utf-8")
        self.assertEqual(views_json.usage_readings(self.root), {})


class DisabledControlTests(unittest.TestCase):
    """`R-OG-13.5`: disabled with the reason in text, and no refusal row."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        fixtures.write_host_state(self.root)

    def tearDown(self):
        self.directory.cleanup()

    def test_with_the_service_absent_every_action_control_is_disabled_and_says_why(self):
        body = server.render_providers_page(
            views_json.host_snapshot(self.root), {}, "127.0.0.1:1", "ENFORCED"
        )
        buttons = re.findall(r'<button type="button" class="action"[^>]*>', body)
        # Two per card: "Use this provider" (`R-OG-22.1`) and "Test" (`R-OG-12.6`),
        # seven cards, and the page's one "Read usage" (`R-OG-39.1`).
        # R-OG-58.4 (v2.9.2): installed cards only, plus the one "Read usage".
        self.assertEqual(len(buttons), 2 * body.count('<article class="card" ') + 1)
        for button in buttons:
            with self.subTest(button=button):
                self.assertIn("disabled", button)
        self.assertIn(server.REFUSAL_NO_SERVICE, body)
        self.assertNotIn(views_json.REFUSAL_LITERAL, body)

    def test_with_the_service_present_the_controls_act_and_carry_a_scope(self):
        body = server.render_providers_page(
            views_json.host_snapshot(self.root), {}, "127.0.0.1:1", "ENFORCED",
            service=(server.SERVICE_AVAILABLE, ""),
        )
        buttons = re.findall(r'<button type="button" class="action"[^>]*>', body)
        self.assertEqual(len(buttons), 2 * body.count('<article class="card" ') + 1)
        for button in buttons:
            with self.subTest(button=button):
                self.assertNotIn("disabled", button)
                self.assertRegex(button, r'data-scope="providers?"')
                self.assertIn('data-route="/api/providers/', button)

    def test_the_model_controls_are_disabled_with_the_reason_too(self):
        body = server.render_ollama_page(
            views_json.host_snapshot(self.root), {}, "127.0.0.1:1", "ENFORCED",
            probe=fixtures.contract_probe(),
        )
        buttons = re.findall(r'<button type="button" class="action"[^>]*>', body)
        # v2.9.3 (R-OG-60.3): two per reported model (Measure, Uninstall) and the one Download
        # that names a model; the card's own "Stop" is another control, asserted just below.
        self.assertEqual(len(buttons), 5)
        for button in buttons:
            with self.subTest(button=button):
                self.assertIn("disabled", button)
                self.assertIn('data-scope="model"', button)
        # `R-OG-22.1`: the "Stop" that was inert text is a disabled control with
        # its reason, and the card no longer carries an `inert-control` span.
        self.assertEqual(body.count('<button type="button" data-action="stop"'), 1)
        self.assertIn("Disabled: stopping the local model needs a live container", body)
        self.assertNotIn("inert-control", body)

    def test_a_measured_verdict_replaces_the_seeded_one(self):
        from orchestration import bridge as writer

        writer.write_json_owner_only(
            writer.measurements_path(self.root),
            {"models": {"mistral:7b-text": {"native_tools": True,
                                            "structured_outcome": True,
                                            "state": "present"}}},
        )
        card = views_json.ollama(
            views_json.host_snapshot(self.root), views_json.measurements(self.root),
            probe=fixtures.contract_probe(),
        )
        measured = [model for model in card["models"] if model["name"] == "mistral:7b-text"]
        self.assertEqual(len(measured), 1)
        self.assertTrue(measured[0]["selectable"])
        self.assertEqual(measured[0]["verdict"], views_json.VERDICT_STEP)


class PageLoadTests(unittest.TestCase):
    """`R-OG-17.1`: a page load spawns nothing and opens no connection."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        fixtures.write_host_state(self.root)
        seeded_reading(self.root)

    def tearDown(self):
        self.directory.cleanup()

    def test_rendering_both_pages_spawns_nothing_and_connects_nowhere(self):
        snapshot = views_json.host_snapshot(self.root)
        readings = views_json.usage_readings(self.root)
        measured = views_json.measurements(self.root)
        with mock.patch.object(
            bridge.subprocess, "Popen", side_effect=AssertionError("a load spawned")
        ), mock.patch.object(
            bridge.http.client, "HTTPConnection",
            side_effect=AssertionError("a load connected"),
        ):
            providers = server.render_providers_page(
                snapshot, readings, "127.0.0.1:1", "ENFORCED"
            )
            ollama = server.render_ollama_page(
                snapshot, measured, "127.0.0.1:1", "ENFORCED"
            )
        self.assertIn("Anthropic", providers)
        self.assertIn("Ollama", ollama)


class ClosedSetTests(unittest.TestCase):
    """`RD-279`: the constants of this increment, against literal copies."""

    def test_the_seven_provider_slugs_are_one_literal_in_two_places(self):
        self.assertEqual(
            set(bridge.PROVIDERS),
            {"anthropic", "google", "openai", "mistral", "openrouter", "qwen", "kimi"},
        )
        self.assertEqual(set(bridge.PROVIDERS), set(views_json.PROVIDER_SLUGS))

    def test_every_provider_carries_the_three_tables_the_probe_needs(self):
        for slug in bridge.PROVIDERS:
            with self.subTest(slug=slug):
                self.assertIn(slug, bridge.PROVIDER_STATUS_COMMANDS)
                self.assertIn(slug, bridge.PROVIDER_DATA_FILES)
                self.assertIn(slug, bridge.PROVIDER_CATALOGUE_KINDS)
                # v2.9.9 (R-OG-52.3): `vibe_cli` joins the closed set - the `/usage` CLI probe
                # with the app-server fallback inside the CLI source.
                self.assertIn(bridge.PROVIDER_PARSERS[slug], ("status", "agy", "codex", "vibe", "vibe_cli", "none", "unverified"))
                # Changed for R-OG-52: three forms are now read (the table pinned the old five).

    def test_the_three_tables_name_one_executable_per_client(self):
        """`F18`: the client a card detects is the one the probe and "Test" run.

        The Google card read "installed" through `agy` while its "Test" spawned
        `antigravity`, an executable no vendor ships. The three tables now carry one
        literal's names, and this row compares them in both directions - a rename in
        one table alone reddens here.
        """

        self.assertEqual(set(views_json.PROVIDER_EXECUTABLES), set(bridge.PROVIDERS))
        for slug in bridge.PROVIDERS:
            with self.subTest(slug=slug):
                shared = views_json.PROVIDER_EXECUTABLES[slug]
                # Changed for R-OG-52.3: Vibe reports its allowance through the app server
                # that ships beside `vibe`, so its status row names that sibling.
                expected = bridge.VIBE_APP_SERVER if slug == "mistral" else shared
                self.assertEqual(bridge.PROVIDER_STATUS_COMMANDS[slug][0], expected)
                self.assertIn(shared, views_json.PROVIDER_CLI_NAMES[slug],
                              "detection searches the name the probe spawns")
                self.assertEqual(views_json.PROVIDER_CLI_NAMES[slug][0], shared)

    def test_the_four_windows_are_the_clause_s_own(self):
        self.assertEqual(
            bridge.USAGE_WINDOWS, ("session", "weekly_all", "seven_day", "monthly")
        )
        self.assertEqual(bridge.USAGE_WINDOWS, views_json.USAGE_WINDOWS)

    def test_the_three_model_verbs_are_the_clause_s_own(self):
        self.assertEqual(
            bridge.OLLAMA_MODEL_VERBS, ("measure", "download", "uninstall")
        )

    def test_the_local_interface_is_loopback_on_the_declared_port(self):
        self.assertEqual(bridge.OLLAMA_HOST, "127.0.0.1")
        self.assertEqual(bridge.OLLAMA_PORT, 11434)
        self.assertEqual(views_json.OLLAMA_API_TEXT, "127.0.0.1:11434/v1")
        self.assertIsNone(bridge.loopback_refusal(bridge.OLLAMA_HOST))


if __name__ == "__main__":
    unittest.main()
