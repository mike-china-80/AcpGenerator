"""The console's security surface: static scans, sanitised errors, logs, routes.

The measurements, each with the plant that proves it can fail:

* `R-OG-14.1` / `R-OG-8.2`: no `Store(` open, no `worker_lock`, no `os.kill` and no
  `signal.` call under `orchestration/web/`, with a planted call in a copy of one
  module reddening the same scan;
* `R-OG-10.7`: no token mint and no token spend under `orchestration/web/`, while
  the service's own mint is found in its module - the paired control the clause
  asks for;
* `R-OG-8.4`: a forced error is one sanitised `Error: ` line, with the demoted
  masking putting the path back;
* `R-OG-8.7`: no suffix of four or more characters of a planted key in a served
  body, a log line, an `audit` row or the store bytes, and none of the nine key
  names tracked by git;
* `R-OG-9.1` / `R-OG-9.2`: exactly three environment names, each admitting the
  literal `1`, and exit `1` with one `Error: ` line on a bind refusal;
* `R-OG-10.6`: the route table's mutating entries are exactly the three actions,
  and every hub row is a read.
"""

import ast
import inspect
import json
import io
import os
import re
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import bridge, state  # noqa: E402
from orchestration.state import WorkflowError  # noqa: E402
from orchestration.web import gate, reader, server, views_json  # noqa: E402

WEB_ROOT = REPO_ROOT / "orchestration" / "web"
ENVIRONMENT_NAMES = (
    "ORCHESTRATOR_GUI_BIND",
    "ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE",
    "ORCHESTRATOR_GUI_VERBOSE",
)


def web_sources():
    return {path.name: path.read_text(encoding="utf-8") for path in sorted(WEB_ROOT.glob("*.py"))}


def calls_in(text, name):
    """The line numbers of ``text`` that call or import ``name``, from the AST."""

    tree = ast.parse(text)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            target = node.func
            if isinstance(target, ast.Name) and target.id == name:
                found.append(node.lineno)
            elif isinstance(target, ast.Attribute):
                if target.attr == name:
                    found.append(node.lineno)
    return found


class NoWritableOpenerTests(unittest.TestCase):
    """`R-OG-14.1`, `R-OG-8.2`: the served tier opens nothing for writing."""

    def test_no_web_module_opens_a_store_or_takes_a_worker_lock(self):
        for name, source in web_sources().items():
            with self.subTest(module=name):
                self.assertEqual(calls_in(source, "Store"), [])
                self.assertEqual(calls_in(source, "worker_lock"), [])
                self.assertEqual(calls_in(source, "audit"), [])

    def test_no_web_module_can_kill_a_process(self):
        for name, source in web_sources().items():
            with self.subTest(module=name):
                self.assertEqual(calls_in(source, "kill"), [])
                self.assertEqual(calls_in(source, "popen"), [])
                imported = {
                    alias.name
                    for node in ast.walk(ast.parse(source))
                    if isinstance(node, ast.Import)
                    for alias in node.names
                } | {
                    alias.name
                    for node in ast.walk(ast.parse(source))
                    if isinstance(node, ast.ImportFrom)
                    for alias in node.names
                }
                self.assertNotIn("signal", imported)
                self.assertNotIn("control", imported)

    def test_the_scan_bites_on_a_planted_call(self):
        planted = "from ..state import Store\nStore(1)\n"
        self.assertEqual(calls_in(planted, "Store"), [2])
        self.assertEqual(calls_in("os.kill(1, 2)\n", "kill"), [1])

    def test_the_host_side_service_is_the_only_writable_opener(self):
        service = (REPO_ROOT / "orchestration" / "bridge.py").read_text(encoding="utf-8")
        # Three mutation paths from v2.6.0: run control, transcript rotation, and
        # the provider choice that writes its one `audit` row (`R-OG-22.1`). v2.9.2 adds
        # the fourth: the `launch-bugfix` audit row that names the launched answers
        # (`R-OG-56.3`); the launch reads the pending answers through the read-only opener.
        # v2.9.8 (`R-OG-91.1`) adds the seventh: the step choice, one transaction with its audit row.
        self.assertEqual(len(calls_in(service, "Store")), 7, "one open per mutation path")
        self.assertEqual(len(calls_in(service, "lock")), 3, "one run lock per mutation path")  # + the step choice
        # The lock is the store's own, so the tier never names `worker_lock` and
        # the seam the check looks for stays where `state.py` declares it.
        self.assertEqual(calls_in(service, "worker_lock"), [])

    def test_the_only_mint_and_spend_sit_in_the_service(self):
        for name, source in web_sources().items():
            with self.subTest(module=name):
                self.assertEqual(calls_in(source, "issue_token"), [])
                self.assertEqual(calls_in(source, "consume_token"), [])
        service = (REPO_ROOT / "orchestration" / "bridge.py").read_text(encoding="utf-8")
        self.assertEqual(len(calls_in(service, "issue_token")), 1)
        self.assertEqual(len(calls_in(service, "consume_token_in_transaction")), 1)


class RouteShapeTests(unittest.TestCase):
    """`R-OG-10.6`, `R-OG-10.7`: the enumerated mutating rows, hub rows all reads."""

    def test_the_mutating_rows_are_exactly_the_enumerated_actions(self):
        """`S1-45`: the set is enumerated, so a new mutation reddens here."""

        mutating = sorted(row[0] for row in server.ROUTE_TABLE if "POST" in row[1])
        self.assertEqual(
            mutating,
            [
                "/api/alerts",
                "/api/catalogue/{id}/action",
                "/api/consult",
                "/api/flows",
                "/api/ollama/models/{name}/action",
                "/api/projects",
                "/api/providers/{id}/action",
                "/api/providers/{id}/usage",
                "/api/runs/{id}/control",
                "/api/transcripts/rotate",
            ],
        )
        self.assertEqual(len(mutating), 10)

    def test_every_hub_row_is_a_read(self):
        for row in server.ROUTE_TABLE:
            if row[0].startswith("/api/hub"):
                with self.subTest(row=row[0]):
                    self.assertEqual(set(row[1]), {"HEAD", "GET"})

    def test_no_row_mints_or_spends_a_token(self):
        for row in server.ROUTE_TABLE:
            with self.subTest(row=row[0]):
                self.assertNotIn("token", row[0])

    def test_no_row_answers_a_question(self):
        for row in server.ROUTE_TABLE:
            with self.subTest(row=row[0]):
                self.assertNotIn("answer", row[0])

    def test_every_protocol_code_has_a_status(self):
        """`R-OG-8.6`: a code with no status would reach the client as a `502`.

        `no_state` is the one this fix round adds (`RS-127`); the equality is what
        makes the next code a mapped one rather than a guessed one, and it reads
        the table the tier answers from, not a copy of it.
        """

        self.assertEqual(set(server.STATUS_FOR_CODE), set(bridge.CODES))
        self.assertEqual(server.STATUS_FOR_CODE[bridge.NO_STATE], 503)
        self.assertEqual(server.STATUS_FOR_CODE[bridge.NO_VALUE], 502)

    def test_the_route_table_is_a_closed_set_of_reads_and_ten_writes(self):
        """`R-OG-10.6` as amended (`S1-45`): the count is an identity, not a floor.

        The reads grew by one at `I5` - the launch page of `R-OG-20.1` - and the
        writes stayed at six: the launch posts to the row that already existed, so
        no new mutating surface was added with the new page. `v2.7.1` adds one read,
        the favicon route `/favicon/{name}` of `R-OG-34.5`, which serves three files
        from a closed allow-list and no other path; the writes do not move. `v2.9.4`
        (`R-OG-71.1`) adds one write, `/api/projects`, for adding a target project
        from the Launch page. `v2.9.9` (`R-OG-93.2`) adds one write, `/api/alerts`,
        for one Alerts-card toggle.
        """

        reads = [row for row in server.ROUTE_TABLE if "POST" not in row[1]]
        writes = [row for row in server.ROUTE_TABLE if "POST" in row[1]]
        self.assertEqual(len(writes), 10)
        # v2.9.6 (`R-OG-77.5`) adds one read, a run's plan or decisions file.
        # v2.9.8 (`R-OG-86.1`) adds one read, a run's timeline.
        self.assertEqual(len(reads), 32)
        self.assertEqual(len(server.ROUTE_TABLE), 42)

    def test_a_foreign_origin_on_a_mutating_row_is_refused_before_the_route(self):
        running = fixtures.RunningServer(runs=1, running=True, questions=False)
        try:
            status, _headers, body = running.request(
                "POST", "/api/transcripts/rotate",
                headers={"Origin": "http://elsewhere.example"},
            )
        finally:
            running.close()
        self.assertEqual(status, 403)
        self.assertEqual(body, server.BODY_FORBIDDEN)


class SanitisedErrorTests(unittest.TestCase):
    """`R-OG-8.4`: one sanitised line, no path, no credential, no env value."""

    def test_a_bind_refusal_is_one_line_and_names_no_value(self):
        from orchestration.web import server as web_server

        stream = io.StringIO()
        with mock.patch.dict(os.environ, {"ORCHESTRATOR_GUI_BIND": "0.0.0.0"}), \
             redirect_stderr(stream), redirect_stdout(io.StringIO()):
            status = web_server.main(_args(root=None), REPO_ROOT)
        self.assertEqual(status, 1)
        lines = [line for line in stream.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertNotIn("0.0.0.0", lines[0])

    def test_an_absent_store_exits_one_with_one_line(self):
        from orchestration.web import server as web_server

        stream = io.StringIO()
        with tempfile.TemporaryDirectory() as directory, redirect_stderr(stream), \
             redirect_stdout(io.StringIO()):
            status = web_server.main(_args(root=str(Path(directory) / "absent")), REPO_ROOT)
        self.assertEqual(status, 1)
        lines = [line for line in stream.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])

    def test_the_missing_mount_creates_nothing(self):
        from orchestration.web import server as web_server

        with tempfile.TemporaryDirectory() as directory:
            absent = Path(directory) / "absent"
            with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
                web_server.main(_args(root=str(absent)), REPO_ROOT)
            self.assertFalse(absent.exists())


def _args(root=None, port=0):
    class Args:
        pass

    values = Args()
    values.root = root
    values.port = port
    return values


class EnvironmentTests(unittest.TestCase):
    """`R-OG-9.1`: three names, each admitting the literal `1` only."""

    def test_exactly_three_environment_names_are_read(self):
        names = set()
        for source in web_sources().values():
            names.update(re.findall(r'"(ORCHESTRATOR_GUI_[A-Z_]+)"', source))
        self.assertEqual(names, set(ENVIRONMENT_NAMES))

    def test_the_two_flags_admit_the_literal_one_only(self):
        for name in ("ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE", "ORCHESTRATOR_GUI_VERBOSE"):
            with self.subTest(name=name):
                with mock.patch.dict(os.environ, {name: "2"}):
                    with self.assertRaises(gate.GateError):
                        _read(name)
                with mock.patch.dict(os.environ, {name: "1"}):
                    self.assertTrue(_read(name))
                with mock.patch.dict(os.environ, {}, clear=False):
                    os.environ.pop(name, None)
                    self.assertFalse(_read(name))

    def test_the_bind_name_admits_the_loopback_authority_only(self):
        with mock.patch.dict(os.environ, {"ORCHESTRATOR_GUI_BIND": "10.0.0.1"}):
            with self.assertRaises(gate.GateError):
                gate.bind_address()
        with mock.patch.dict(os.environ, {"ORCHESTRATOR_GUI_BIND": "127.0.0.1"}):
            self.assertEqual(gate.bind_address(), gate.HOST_ADDRESS)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ORCHESTRATOR_GUI_BIND", None)
            self.assertEqual(gate.bind_address(), gate.HOST_ADDRESS)

    def test_a_planted_fourth_name_changes_no_served_value(self):
        running = fixtures.RunningServer(runs=1, running=True, questions=False)
        try:
            with mock.patch.dict(os.environ, {"ORCHESTRATOR_GUI_PLANTED": "1"}):
                before = running.get("/")[2]
            after = running.get("/")[2]
        finally:
            running.close()
        self.assertEqual(before, after)

    def test_a_misused_verbose_flag_exits_one_before_the_bind(self):
        from orchestration.web import server as web_server

        stream = io.StringIO()
        with mock.patch.dict(os.environ, {"ORCHESTRATOR_GUI_VERBOSE": "2"}), \
             redirect_stderr(stream), redirect_stdout(io.StringIO()):
            status = web_server.main(_args(root=None), REPO_ROOT)
        self.assertEqual(status, 1)
        self.assertEqual(len([line for line in stream.getvalue().splitlines() if line.strip()]), 1)


def _read(name):
    if name == "ORCHESTRATOR_GUI_BIND":
        gate.bind_address()
        return True
    if name == "ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE":
        return gate.allow_degraded()
    return gate.verbose()


class KeyAbsenceTests(unittest.TestCase):
    """`R-OG-8.7`: no key character, and none of the nine names tracked."""

    def test_no_suffix_of_a_planted_key_reaches_a_body_log_or_audit_row(self):
        def build(root):
            run_ids = seeder.seed(root, runs=1, running=True, questions=False)
            fixtures.sentinel_transcript(root, run_ids[0], step="plan", attempt=1)
            return run_ids

        running = fixtures.RunningServer(build=build)
        try:
            run_id = running.run_ids[0]
            stream = io.StringIO()
            bodies = []
            with redirect_stderr(stream):
                for path in ("/", f"/runs/{run_id}", f"/api/runs/{run_id}/transcript",
                             f"/api/runs/{run_id}/transcript?raw=1", "/api/runs"):
                    bodies.append(running.get(path)[2])
            reply = bridge.handle(
                running.root,
                {"action": "control", "verb": "stop", "run": run_id, "confirm": True},
            )
            bodies.append(str(reply))
        finally:
            running.close()
        corpus = "\n".join(bodies) + stream.getvalue()
        for length in (8, 4):
            with self.subTest(suffix=length):
                self.assertNotIn(fixtures.PLANTED_KEY[-length:], corpus)

    def test_the_paired_planted_key_in_a_body_is_found(self):
        """The control: the same scan finds the key where it is present."""

        corpus = f"<p>{fixtures.PLANTED_KEY}</p>"
        self.assertIn(fixtures.PLANTED_KEY[-8:], corpus)

    def test_the_audit_row_carries_the_prefix_and_never_the_token(self):
        directory = tempfile.TemporaryDirectory()
        try:
            root = Path(directory.name) / "state"
            run_id = seeder.seed(root, runs=1, running=True, questions=False)[0]
            reply = bridge.handle(
                root, {"action": "control", "verb": "stop", "run": run_id, "confirm": True}
            )
            self.assertEqual(reply["code"], bridge.OK, reply)
            import sqlite3

            connection = sqlite3.connect(root / "state.sqlite3")
            try:
                rows = connection.execute("SELECT token_prefix FROM audit").fetchall()
            finally:
                connection.close()
        finally:
            directory.cleanup()
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0][0]), 8)
        self.assertIsNone(re.search(r"[A-Za-z0-9_-]{20,}", rows[0][0]))

    def test_no_key_name_is_tracked_by_git(self):
        result = subprocess.run(
            ["git", "ls-files"], cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        tracked = result.stdout.splitlines()
        self.assertTrue(tracked, "an empty file list would pass vacuously")
        for name in fixtures.KEY_NAMES:
            with self.subTest(name=name):
                self.assertEqual([path for path in tracked if name in path], [])

    def test_the_store_bytes_carry_the_stored_masked_value(self):
        directory = tempfile.TemporaryDirectory()
        try:
            root = Path(directory.name) / "state"
            run_id = seeder.seed(root, runs=1, running=True, questions=False)[0]
            fixtures.sentinel_transcript(root, run_id, step="plan", attempt=1)
            raw = (root / "transcripts" / run_id / "plan" / "1.jsonl").read_bytes()
        finally:
            directory.cleanup()
        self.assertIn(fixtures.PLANTED_KEY.encode("utf-8"), raw, "the fixture stores the key")
        self.assertNotIn(b"***REDACTED***", raw, "redaction happens at read, not at write")


class ExitCodeTests(unittest.TestCase):
    """`R-OG-9.2`: `0` on clean shutdown, `1` with one line on a refusal."""

    def test_the_help_exits_zero(self):
        from orchestration.web import server as web_server

        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as caught:
            web_server.main.__doc__  # the entry point is exercised through the CLI parser
            import orchestration.__main__ as cli

            cli.main(["web", "--help"])
        self.assertEqual(caught.exception.code, 0)

    def test_a_clean_serve_returns_zero(self):
        running = fixtures.RunningServer(runs=1, running=True, questions=False)
        try:
            server_object = running.server
        finally:
            running.close()
        with mock.patch.object(type(server_object), "serve_forever", side_effect=KeyboardInterrupt), \
             redirect_stdout(io.StringIO()):
            from orchestration.web import server as web_server

            self.assertEqual(web_server.serve(server_object), 0)


class HeaderTotalityTests(unittest.TestCase):
    """`RD-68`, `R-A-50`/`R-A-51`: the five headers on **every** status."""

    LIBRARY_STATUSES = (400, 414, 501, 505)

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def headers_of(self, payload):
        import http.client

        connection = http.client.HTTPConnection("127.0.0.1", self.running.port, timeout=10)
        try:
            connection.putrequest("GET", "/", skip_host=True, skip_accept_encoding=True)
            connection.putheader("Host", self.running.authority)
            connection.endheaders(payload)
            response = connection.getresponse()
            return response.status, dict(response.getheaders())
        finally:
            connection.close()

    def test_a_library_generated_status_carries_the_five_headers(self):
        status, headers = self.headers_of(b"GET / HTTP/1.1\r\nHost: " +
                                         self.running.authority.encode() + b"\r\n")
        self.assertEqual(status, 200)
        for name in ("Content-Security-Policy", "X-Content-Type-Options",
                     "Referrer-Policy", "Cache-Control", "X-Frame-Options"):
            with self.subTest(header=name):
                self.assertIn(name, headers)

    def test_every_library_status_carries_the_same_five_headers(self):
        """`RD-68`: `414`, `501` and `505` are measured, not assumed.

        The base class picks the status itself in all four cases; the override is
        only worth its name if each one is read off the wire.
        """

        authority = self.running.authority.encode()
        host = b"Host: " + authority + b"\r\n"
        cases = {
            414: b"GET /" + b"a" * 70000 + b" HTTP/1.1\r\n" + host + b"\r\n",
            501: b"TRACE / HTTP/1.1\r\n" + host + b"\r\n",
            505: b"GET / HTTP/9.9\r\n" + host + b"\r\n",
        }
        for expected, payload in cases.items():
            with self.subTest(status=expected):
                head = self.running.raw(payload).split("\r\n\r\n", 1)[0]
                status_line = head.splitlines()[0]
                self.assertEqual(int(status_line.split(" ")[1]), expected, status_line)
                for name in ("Content-Security-Policy", "X-Content-Type-Options",
                             "Referrer-Policy", "Cache-Control", "X-Frame-Options"):
                    self.assertIn(f"{name}:", head)
                self.assertNotIn("Server:", head)

    def test_a_malformed_request_line_answers_one_status_with_the_headers(self):
        raw = self.running.raw(b"BADLINE\r\n\r\n")
        head = raw.split("\r\n\r\n", 1)[0]
        status_line = head.splitlines()[0]
        status = int(status_line.split(" ")[1])
        self.assertIn(status, self.LIBRARY_STATUSES, status_line)
        self.assertIn("X-Content-Type-Options: nosniff", head)
        self.assertIn("X-Frame-Options: DENY", head)
        self.assertNotIn("Server:", head)

    def test_a_versionless_request_line_answers_a_status_and_the_headers(self):
        """`R-A-51`, `RG-37`: the shapes the library answers for itself.

        `BaseHTTPRequestHandler` reads a two-word request line as `HTTP/0.9`, and
        both `send_response_only` and `send_header` skip that version - so the
        shipped code answered the fixed body alone, ten bytes, with no status line
        and none of the five headers, which is what refuted the totality claim.
        The library's own `parse_request` is the plant: put back on the shipped
        handler, the same three lines answer a bare body again.
        """

        from http.server import BaseHTTPRequestHandler

        cases = (
            b"GET /\r\n\r\n",
            b"GET / HTTP/0.9\r\n\r\n",
            b"POST /api/transcripts/rotate HTTP/0.9\r\n\r\n",
        )
        for payload in cases:
            with self.subTest(payload=payload):
                head = self.running.raw(payload).split("\r\n\r\n", 1)[0]
                status_line = head.splitlines()[0] if head.splitlines() else ""
                self.assertTrue(status_line.startswith("HTTP/"), head)
                self.assertEqual(int(status_line.split(" ")[1]), 400, status_line)
                for name in ("Content-Security-Policy", "X-Content-Type-Options",
                             "Referrer-Policy", "Cache-Control", "X-Frame-Options"):
                    self.assertIn(f"{name}:", head)
                self.assertNotIn("Server:", head)
        with mock.patch.object(
            server.ConsoleHandler, "parse_request", BaseHTTPRequestHandler.parse_request
        ):
            bare = self.running.raw(cases[0])
        self.assertFalse(bare.startswith("HTTP/"), bare)
        self.assertNotIn("X-Frame-Options:", bare)

    def test_a_refused_header_block_answers_one_status_for_a_version_suppressing_line(self):
        """`R-A-51`, `RS-195`: one request line, one answer, whatever the library refuses.

        `ConsoleHandler.parse_request` ran its `HTTP/0.9` guard *after*
        `super().parse_request()` returned, and the base class writes `431` for a
        header block over its own cap while the version still suppresses the
        status line and every header - so the guard answered on a path that had
        already answered. Measured before this check: a `GET / HTTP/0.9` line with
        101 headers, or with a 65 536-byte header line, read 475 bytes - a 30-byte
        bare body and then a complete `400` - and two access lines, where the same
        shape answered 30 bytes and one line before the guard existed. The
        normalisation now sits in `send_error`, before the first byte, and the
        plant removes it, which restores both the bare head and the second answer.
        """

        header_block = b"".join(b"X-Header-%d: y\r\n" % index for index in range(101))
        cases = {
            "101 headers": b"GET / HTTP/0.9\r\n" + header_block + b"\r\n",
            "65536-byte header line": b"GET / HTTP/0.9\r\nX-Long: " + b"a" * 65536 + b"\r\n\r\n",
        }
        for label, payload in cases.items():
            with self.subTest(label=label):
                access = io.StringIO()
                with redirect_stdout(access):
                    raw = self.running.raw(payload)
                head = raw.split("\r\n\r\n", 1)[0]
                status_line = head.splitlines()[0] if head.splitlines() else ""
                self.assertTrue(status_line.startswith("HTTP/"),
                                f"{label}: the answer carries no status line: {raw[:60]!r}")
                self.assertEqual(int(status_line.split(" ")[1]), 431, status_line)
                self.assertEqual(raw.count("HTTP/"), 1,
                                 f"{label}: {raw.count('HTTP/')} responses for one request")
                for name in ("Content-Security-Policy", "X-Content-Type-Options",
                             "Referrer-Policy", "Cache-Control", "X-Frame-Options"):
                    self.assertIn(f"{name}:", head)
                self.assertNotIn("Server:", head)
                logged = access.getvalue().splitlines()
                self.assertEqual(len(logged), 1,
                                 f"{label}: {len(logged)} access lines for one request: {logged}")
        for label, payload in cases.items():
            with self.subTest(planted=label):
                access = io.StringIO()
                with mock.patch.object(server.ConsoleHandler, "_declared_version", lambda handler: None), \
                     redirect_stdout(access):
                    planted = self.running.raw(payload)
                self.assertNotEqual(planted.count("HTTP/"), 1, planted)

    def test_an_empty_request_line_is_answered_once_with_the_five_headers(self):
        """`RD-185`'s premise, which no item asserted (`RG-44`).

        `RD-185` rejected gating the version guard on the parsed result because the
        base class writes nothing for a line with no word, so under that fix an
        empty request line would answer nothing at all. That property is the reason
        the `send_error` normalisation was chosen, and the review found no item
        behind it: it could regress unobserved. Measured: 445 bytes, one
        `HTTP/1.0 400`, the five headers, one access line `- - 400`; with
        `_declared_version` planted out, 30 bytes and zero status lines.
        """

        access = io.StringIO()
        with redirect_stdout(access):
            raw = self.running.raw(b"\r\n\r\n")
        head = raw.split("\r\n\r\n", 1)[0]
        status_line = head.splitlines()[0] if head.splitlines() else ""
        self.assertTrue(status_line.startswith("HTTP/"),
                        f"the answer carries no status line: {raw[:60]!r}")
        self.assertEqual(int(status_line.split(" ")[1]), 400, status_line)
        self.assertEqual(raw.count("HTTP/"), 1,
                         f"{raw.count('HTTP/')} responses for one empty request line")
        for name in ("Content-Security-Policy", "X-Content-Type-Options",
                     "Referrer-Policy", "Cache-Control", "X-Frame-Options"):
            self.assertIn(f"{name}:", head)
        self.assertNotIn("Server:", head)
        logged = access.getvalue().splitlines()
        self.assertEqual(len(logged), 1,
                         f"{len(logged)} access lines for one request: {logged}")
        with mock.patch.object(server.ConsoleHandler, "_declared_version", lambda handler: None), \
             redirect_stdout(io.StringIO()):
            planted = self.running.raw(b"\r\n\r\n")
        self.assertFalse(planted.startswith("HTTP/"), planted)

    def missing_headers(self, payload):
        """The five headers absent from one reply's head, in the clause's order."""

        head = self.running.raw(payload).split("\r\n\r\n", 1)[0]
        return [
            name for name in ("Content-Security-Policy", "X-Content-Type-Options",
                              "Referrer-Policy", "Cache-Control", "X-Frame-Options")
            if f"{name}:" not in head
        ]

    def test_a_planted_send_error_without_the_headers_reddens_the_same_check(self):
        """The control, planted on the shipped handler (`RS-129`, `RG-03`).

        The escape `RD-68` closes is the library's own `send_error`, which writes
        neither the five headers nor a masked body. Planting it back on
        `ConsoleHandler` - the override removed, nothing else changed - must make
        the five-header check fail on the same request the shipped handler answers
        with all five. The earlier control built a bare class and asserted that the
        dictionary it never filled lacked a header, which could not redden.
        """

        from http.server import BaseHTTPRequestHandler

        payload = b"TRACE / HTTP/1.1\r\nHost: " + self.running.authority.encode() + b"\r\n\r\n"
        self.assertEqual(self.missing_headers(payload), [], "the shipped handler carries all five")
        with mock.patch.object(
            server.ConsoleHandler, "send_error", BaseHTTPRequestHandler.send_error
        ):
            missing = self.missing_headers(payload)
        self.assertTrue(missing, "the same check must redden without the override")
        self.assertIn("X-Frame-Options", missing)

    def test_every_status_in_the_table_answers_with_headers(self):
        for path in ("/", "/api/runs", "/api/nothing"):
            with self.subTest(path=path):
                status, headers, _body = self.running.get(path)
                self.assertIn(status, (200, 404))
                self.assertEqual(headers.get("Cache-Control"), "no-store")


def host_discards_an_answer_after_reset():
    """``True`` when this host's TCP stack drops an answer a reset overtakes.

    Measured on loopback, not assumed from the platform name: a listener writes one
    byte, closes with a byte of the peer's still unread, and the client reads late.
    """

    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    client = socket.create_connection(listener.getsockname(), timeout=5)
    peer, _address = listener.accept()
    try:
        peer.sendall(b"x")
        client.sendall(b"y")
        time.sleep(0.1)
        peer.close()
        time.sleep(0.3)
        try:
            return client.recv(1) != b"x"
        except OSError:
            return True
    finally:
        client.close()
        listener.close()


class MutatingRouteTests(unittest.TestCase):
    """`R-OG-8.5`, `R-OG-8.6`, `R-OG-11`, `R-OG-14.2`: the three actions.

    On this host the service cannot bind (`RS-72`), so the live answer is `503` -
    the spec's own absent-service limb. The refusal is measured for all three
    actions, one `Error: ` line each, with the store digest unchanged.
    """

    #: How long the two stalled-body items pause before sending the declared
    #: remainder (`RG-29`, `RS-193`). The answer is kept at 1.7 s and lost from
    #: 1.8 s, so 1.2 s sits 0.55 s inside the budget plus the close allowance
    #: (`1.0 + 0.75 s`) where 1.5 s sat 0.25 s inside it, and a miss is that much
    #: less likely. A miss has two shapes, not one: the reset discards the answer
    #: and the client reads status `0` (which is what the 1.9 s plant measures), or
    #: the serving thread's budget starts late enough that the tail lands inside it
    #: and the tier answers the shape's own status - `200` where these items expect
    #: `400`/`403`, measured at 1.00, 0.90 and 0.60 s, so at 1.2 s its lower margin
    #: is ≤0.20 s (`RS-193`, `RG-40`). Both items therefore hand their failure to
    #: :meth:`stall_message`, which names the mode that happened.
    STALL_PAUSE = 1.2

    #: A pause that lands the declared tail **inside** the one-second budget, so the
    #: tier reads the body all at once - the mode `RD-186` used to call unreachable
    #: (`RG-42`). Measured on this fixture: the rotating shape answers `200` from
    #: 0.50 to 1.00 s and `400` from 1.05 s, so 0.6 s sits 0.4 s below the budget
    #: boundary, the safer half of the band.
    EARLY_TAIL_PAUSE = 0.6

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def post(self, path, body, origin=True):
        headers = {"Content-Type": "application/json"}
        if origin:
            headers["Origin"] = self.running.origin
        return self.running.request("POST", path, headers=headers, body=body)

    def test_each_mutating_route_answers_503_with_one_line_and_no_change(self):
        targets = (
            (f"/api/runs/{self.run_id}/control", {"verb": "stop", "confirm": True}),
            ("/api/transcripts/rotate", {"max_bytes": 1, "confirm": True}),
            ("/api/flows", {"spec": "spec/orchestrator_gui.md", "phase": "dev",
                            "confirm": True}),
        )
        before = fixtures.snapshot(self.running.root)
        for path, payload in targets:
            with self.subTest(path=path):
                stream = io.StringIO()
                with redirect_stderr(stream):
                    status, _headers, body = self.post(path, json.dumps(payload))
                self.assertEqual(status, 503, body)
                failures = [
                    line for line in stream.getvalue().splitlines()
                    if line.startswith("Error: ")
                ]
                self.assertEqual(len(failures), 1, failures)
                self.assertNotIn(str(self.running.root), failures[0])
                self.assertIn("host-side write service", failures[0])
        self.assertEqual(fixtures.snapshot(self.running.root), before)

    def test_a_refused_mutation_writes_no_warning_line(self):
        """`R-OG-9.1`'s `WARNING` limb is not run: `RS-113`, `RD-108`.

        The clause's check asks that "a refused mutation writes one `WARNING`
        line", while `R-OG-8.4` and `R-OG-8.6` impose one sanitised `Error: `
        line. The seven-clause-correction register carries the demotion, so this
        item measures what the landed discipline actually is: the `Error: ` line,
        and no `WARNING` on the refusal path.
        """

        request = {"verb": "stop", "confirm": True}
        before = fixtures.snapshot(self.running.root)
        stream = io.StringIO()
        with redirect_stderr(stream):
            status, _headers, _body = self.post(
                f"/api/runs/{self.run_id}/control", json.dumps(request)
            )
        self.assertEqual(status, 503)
        lines = stream.getvalue().splitlines()
        self.assertEqual(server.warning_lines(lines), [])
        self.assertEqual(len([line for line in lines if line.startswith("Error: ")]), 1)
        self.assertEqual(fixtures.snapshot(self.running.root), before)

    def test_the_warning_filter_catches_the_lower_case_line_the_tier_writes(self):
        """The control `RG-10` asked for: the filter can redden (`RS-139`).

        Every warning this tier writes is lower case, so the previous
        `startswith("WARNING")` filter matched nothing the tier produces and a
        planted warning line left the item green. This item takes the planted line
        from the shipped writer - `ConsoleServer.handle_error`, the one path that
        writes a warning outside a read - and asserts that the same filter catches
        it and that a refusal's own lines are not caught.
        """

        stream = io.StringIO()
        try:
            raise RuntimeError("planted upstream failure")
        except RuntimeError:
            with redirect_stderr(stream):
                self.running.server.handle_error(None, None)
        planted = server.warning_lines(stream.getvalue().splitlines())
        self.assertEqual(len(planted), 1, planted)
        self.assertTrue(planted[0].startswith("warning "), planted[0])
        self.assertIn("RuntimeError", planted[0])
        self.assertEqual(server.warning_lines(["Error: the host-side write service is unavailable."]), [])
        self.assertEqual(server.warning_lines(["WARNING spelled in upper case"]),
                         ["WARNING spelled in upper case"])

    def test_a_refused_post_that_carries_a_body_keeps_its_answer(self):
        """`R-OG-8.5`, `RG-07`: the refusal is read, not reset.

        The tier answers `403`, `404` and `405` from the headers alone, so before
        this fix the close carried the declared body unread; on Windows that is a
        reset, and the client could lose the answer it had not read - two of five
        full-discover runs were red with `ConnectionAbortedError`. The body is now
        drained before the answer, and each of the early refusals is measured 200,
        50 and 50 times.
        """

        body = json.dumps({"verb": "stop", "confirm": True})
        cases = (
            (f"/api/runs/{self.run_id}/control", {"Origin": "http://evil.example"},
             403, server.BODY_FORBIDDEN, 200),
            ("/api/nothing", {"Origin": self.running.origin}, 404, server.BODY_NOT_FOUND, 50),
            ("/api/runs", {"Origin": self.running.origin}, 405, server.BODY_METHOD, 50),
        )
        for path, extra, expected, sentence, attempts in cases:
            with self.subTest(path=path, status=expected):
                headers = {"Content-Type": "application/json"} | extra
                for _attempt in range(attempts):
                    status, _headers, received = self.running.request(
                        "POST", path, headers=headers, body=body
                    )
                    self.assertEqual(status, expected, received)
                    self.assertEqual(received, sentence)

    def test_a_foreign_origin_answers_403_without_a_service_call(self):
        before = fixtures.snapshot(self.running.root)
        with mock.patch("orchestration.web.client.request",
                        side_effect=AssertionError("a service call")) as called:
            status, _headers, body = self.running.request(
                "POST", f"/api/runs/{self.run_id}/control",
                headers={"Origin": "http://evil.example", "Content-Type": "application/json"},
                body=json.dumps({"verb": "stop", "confirm": True}),
            )
        self.assertEqual(status, 403)
        self.assertEqual(body, server.BODY_FORBIDDEN)
        self.assertEqual(called.call_count, 0)
        self.assertEqual(fixtures.snapshot(self.running.root), before)

    def test_the_page_origin_is_admitted_and_the_call_reaches_the_connector(self):
        with mock.patch(
            "orchestration.web.client.request",
            return_value={"code": bridge.OK, "action": "stop"},
        ) as called:
            status, _headers, body = self.post(
                f"/api/runs/{self.run_id}/control",
                json.dumps({"verb": "stop", "confirm": True}),
            )
        self.assertEqual(status, 200, body)
        self.assertEqual(called.call_count, 1)
        payload = json.loads(body)
        self.assertEqual(payload["code"], bridge.OK)

    def test_a_project_preview_and_a_confirmed_add_reach_the_page_over_http(self):
        """`R-OG-71.1`: `preview` and `project` are forwarded, not dropped.

        The forwarding list above `F13`-style silently blanks any key the service
        answers that this row does not name - the defect `F13` itself was, for
        `catalogue`. `preview` and `project` are `project_action`'s own two reply
        keys (`bridge.project_action`), so a route that forwarded only the older
        keys would send the page `{"code": "ok"}` with no path to echo and no
        project to add, while every unit test of `projects.py`/`bridge.handle`
        stayed green, since none of them cross this HTTP boundary.
        """

        with mock.patch(
            "orchestration.web.client.request",
            return_value={"code": bridge.OK, "preview": {"path": "/tmp/x", "digest": "abc"}},
        ):
            status, _headers, body = self.post(
                "/api/projects", json.dumps({"verb": "preview", "path": "/tmp/x"})
            )
        self.assertEqual(status, 200, body)
        self.assertEqual(json.loads(body)["preview"], {"path": "/tmp/x", "digest": "abc"})
        with mock.patch(
            "orchestration.web.client.request",
            return_value={"code": bridge.OK, "project": "/tmp/x"},
        ):
            status, _headers, body = self.post(
                "/api/projects",
                json.dumps({"verb": "add", "confirm": True, "path": "/tmp/x", "digest": "abc"}),
            )
        self.assertEqual(status, 200, body)
        self.assertEqual(json.loads(body)["project"], "/tmp/x")

    def test_the_clause_query_shape_reaches_the_service_over_http(self):
        """`R-OG-5.7`: `POST /api/transcripts/rotate?max_bytes=1&dry_run=1`.

        The route is exercised on the wire with the clause's own query string and
        with no body field, so the plumbing between `parse_query` and the service
        request is measured, not inferred: the request the connector receives
        carries both parameters, and `dry_run` arrives as a boolean.
        """

        with mock.patch(
            "orchestration.web.client.request",
            return_value={"code": bridge.OK, "dry_run": True},
        ) as called:
            status, _headers, body = self.post(
                "/api/transcripts/rotate?max_bytes=1&dry_run=1",
                json.dumps({"confirm": True}),
            )
        self.assertEqual(status, 200, body)
        sent = called.call_args[0][1]
        self.assertEqual(sent["action"], "rotate")
        self.assertEqual(sent["max_bytes"], "1")
        self.assertIs(sent["dry_run"], True)
        self.assertEqual(json.loads(body)["code"], bridge.OK)

    def test_a_declined_request_is_refused_and_moves_nothing(self):
        with mock.patch(
            "orchestration.web.client.request",
            return_value={"code": bridge.DECLINED, "reason": "unconfirmed"},
        ):
            status, _headers, body = self.post(
                f"/api/runs/{self.run_id}/control", json.dumps({"verb": "stop"})
            )
        self.assertEqual(status, 403)
        self.assertIn("error", json.loads(body))

    def test_the_route_table_has_no_token_route_with_the_page_origin(self):
        for path in ("/api/tokens", "/api/hub/tokens"):
            with self.subTest(path=path):
                status, _headers, body = self.post(path, "{}")
                self.assertEqual(status, 404, body)

    def test_a_mutating_row_answers_405_to_a_get_with_its_own_allow(self):
        status, headers, _body = self.running.get("/api/transcripts/rotate")
        self.assertEqual(status, 405)
        self.assertEqual(headers.get("Allow"), "POST")

    def test_an_unparsable_body_is_a_400_and_reaches_no_service(self):
        with mock.patch("orchestration.web.client.request",
                        side_effect=AssertionError("a service call")) as called:
            status, _headers, _body = self.post("/api/transcripts/rotate", "{not json")
        self.assertEqual(status, 400)
        self.assertEqual(called.call_count, 0)

    def partial(self, head, tail):
        """Send ``head`` then ``tail``, then read the answer: ``(status, text)``.

        The bytes go out on a bare socket because `http.client` will not send a
        request whose declared `Content-Length` it does not intend to satisfy - and
        a peer that under-delivers its own declaration is exactly the shape `RG-18`
        and `RG-22` are about.
        """

        with socket.create_connection(("127.0.0.1", self.running.port), timeout=10) as connection:
            connection.sendall(head)
            if tail:
                connection.sendall(tail)
            chunks = []
            while True:
                try:
                    chunk = connection.recv(65536)
                except (ConnectionResetError, ConnectionAbortedError):
                    break
                if not chunk:
                    break
                chunks.append(chunk)
        text = b"".join(chunks).decode("latin-1")
        status_line = text.split("\r\n", 1)[0]
        return int(status_line.split(" ")[1]), text

    def test_a_refused_post_whose_body_never_arrives_answers_within_the_budget(self):
        """`RG-18`: one inbound deadline, so a starving peer costs the budget.

        Measured before this check: a peer that declared 60 000 bytes and sent ten
        held the single serving thread for the whole 10 s connect timeout, because
        every successful read re-armed the per-operation timeout. The budget is now
        one deadline from the request's first byte, and the plant below - the same
        call with that budget widened - is what proves this item can redden.
        """

        body = json.dumps({"verb": "stop", "confirm": True}).encode()
        head = (
            b"POST /api/runs/" + self.run_id.encode() + b"/control HTTP/1.0\r\n"
            b"Host: " + self.running.authority.encode() + b"\r\n"
            b"Origin: http://evil.example\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: 60000\r\n\r\n"
        )
        started = time.monotonic()
        status, text = self.partial(head, body[:10])
        elapsed = time.monotonic() - started
        self.assertEqual(status, 403, text)
        self.assertIn(server.BODY_FORBIDDEN, text)
        self.assertLess(elapsed, 2.5, f"the refusal waited {elapsed:.2f} s for a body that never came")

        # The control: with the budget widened the same call waits for it, which is
        # the latency this item refuses.
        with mock.patch.object(server, "BODY_TIMEOUT_SECONDS", 3.0):
            started = time.monotonic()
            status, text = self.partial(head, body[:10])
            planted = time.monotonic() - started
        self.assertEqual(status, 403, text)
        self.assertGreater(planted, 2.5, "the budget, not the peer, is what bounds the refusal")

    def test_a_header_refusal_that_carries_a_body_keeps_its_answer(self):
        """`RG-22`: `RG-07` named `431` and no body-carrying attempt existed.

        The header cap is decided from the headers alone, so the body declared
        beside them is inbound when the answer is written - the same reset hazard
        as `403`/`404`/`405`, measured 20 times on the shipped tier.
        """

        body = json.dumps({"verb": "stop", "confirm": True}).encode()
        head = (
            b"POST /api/runs HTTP/1.0\r\n"
            b"Host: " + self.running.authority.encode() + b"\r\n"
            b"Origin: " + self.running.origin.encode() + b"\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: " + str(len(body)).encode() + b"\r\n"
            b"X-Pad: " + b"a" * (server.MAX_HEADER_BYTES + 1024) + b"\r\n\r\n"
        )
        for _attempt in range(20):
            status, text = self.partial(head, body)
            self.assertEqual(status, 431, text)
            self.assertIn(server.BODY_TOO_LARGE, text)

    # -- `RG-23` and `RG-24`: the budget, the drip and the unread body ----------

    @staticmethod
    def per_call_read(handler, count, deadline=None):
        """The pre-fix read (`RG-23`'s plant): one `stream.read` per call.

        It recomputes the budget once per **call** while one ``rfile.read(count)``
        spans many socket operations that each re-arm the socket timeout, so a peer
        that keeps sending is never timed out. ``deadline`` is accepted and ignored
        so the plant can stand in for the shipped reader.
        """

        stream = getattr(handler, "rfile", None)
        if stream is None:
            return b""
        if handler.body_deadline is None:
            handler.body_deadline = time.monotonic() + server.BODY_TIMEOUT_SECONDS
        remaining = handler.body_deadline - time.monotonic()
        if remaining <= 0:
            return b""
        connection = getattr(handler, "connection", None)
        if connection is not None:
            connection.settimeout(max(remaining, server.MIN_READ_SECONDS))
        try:
            return stream.read(count)
        except OSError:
            return b""

    @staticmethod
    def pre_fix_body_read(handler):
        """The pre-fix body reader (`RG-24`'s plant): a short read becomes `{}`."""

        try:
            length = int(handler.headers.get("Content-Length") or 0)
        except (TypeError, ValueError):
            return None
        if length < 0 or length > server.MAX_BODY_BYTES:
            return None
        raw = b""
        while len(raw) < length:
            chunk = handler._body_read(length - len(raw))
            if not chunk:
                break
            raw += chunk
        handler.body_consumed = len(raw) >= length
        if not raw:
            return {}
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return None
        return payload if isinstance(payload, dict) else None

    def drip(self, head, count, interval, answers):
        """Send ``head``, then one byte every ``interval``: the drip shape."""

        with socket.create_connection(("127.0.0.1", self.running.port), timeout=30) as connection:
            connection.sendall(head)
            sent = 0
            while sent < count:
                try:
                    connection.sendall(b"x")
                except OSError:
                    break
                sent += 1
                time.sleep(interval)
            answers["sent"] = sent

    def test_a_drip_cannot_extend_the_inbound_budget(self):
        """`RG-23`: progress cannot extend the one deadline, and the item now exists.

        Measured before this check: the remaining budget was recomputed only
        *between* `_body_read` calls, while one `rfile.read(count)` spans many
        socket operations that each re-arm the socket timeout - so a 25-byte drip
        at 400 ms held the single serving thread for 9.13 s against a 1.0 s budget
        and kept a concurrent `GET /` waiting exactly that long. The drip also
        reaches a cross-origin page, because the drain runs before the `403`. The
        plant below restores the per-call read and is what proves this can redden.
        """

        budget = server.BODY_TIMEOUT_SECONDS
        head = (
            b"POST /api/runs/" + self.run_id.encode() + b"/control HTTP/1.0\r\n"
            b"Host: " + self.running.authority.encode() + b"\r\n"
            b"Origin: http://evil.example\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: 25000\r\n\r\n"
        )
        for label, patcher in (
            ("shipped", None),
            ("planted", mock.patch.object(server.ConsoleHandler, "_body_read",
                                          self.per_call_read)),
        ):
            with self.subTest(state=label):
                answers = {}
                if patcher is not None:
                    patcher.start()
                try:
                    worker = threading.Thread(
                        target=self.drip,
                        args=(head, 10, budget / 2, answers),
                        daemon=True,
                    )
                    worker.start()
                    time.sleep(0.3)
                    started = time.monotonic()
                    status, _headers, _body = self.running.get("/")
                    waited = time.monotonic() - started
                    worker.join(timeout=60)
                finally:
                    if patcher is not None:
                        patcher.stop()
                self.assertEqual(status, 200)
                if label == "shipped":
                    self.assertLess(
                        waited, 2 * budget,
                        f"a drip held a concurrent client {waited:.2f} s against a "
                        f"{budget:.1f} s budget",
                    )
                else:
                    self.assertGreater(
                        waited, 2 * budget,
                        "the plant, not the tier, is what bounds the wait",
                    )

    def stall_message(self, expected, status, text, pause=None):
        """Name the miss that happened, not the one the round measured (`RG-40`).

        A stalled shape misses in one of two ways, and they read differently. The
        reset discards the answer, which arrives as status `0`. Or the serving
        thread's one-second budget starts late enough that the tail lands *inside*
        it, so the tier read the body all at once and answered the shape's own
        status - the `200 != 400` the tester measured at pauses of 1.00, 0.90 and
        0.60 s. Explaining both with the close allowance would name the wrong cause
        for the second, which is `RG-34`'s defect in a narrower form.

        ``pause`` defaults to the shipped :attr:`STALL_PAUSE`; the item that
        observes the early-tail mode on purpose passes its own, so the sentence
        prints the pause it actually used (`RG-42`).
        """

        pause = self.STALL_PAUSE if pause is None else pause
        if status == 0:
            return (
                f"no answer {pause:.1f} s after the first half: the reset "
                f"discarded it, so the pause landed outside the close allowance and "
                f"this is not `RG-24` returning; body {text[:40]!r}"
            )
        return (
            f"the tail landed inside the one-second budget rather than past it: the "
            f"tier read the body all at once and answered {status} where this item "
            f"expects {expected}, so {pause:.1f} s was not past the "
            f"budget; body {text[:40]!r}"
        )

    def early_tail_message(self, status, text):
        """Name why the inside-the-budget shape did not reach that mode (`RG-42`).

        The probe at :attr:`EARLY_TAIL_PAUSE` asserts a status the shipped tier only
        answers when it read the declared body all at once, so a miss is either the
        reset (the fixture's own latency, not the tier's behaviour) or a tail that
        was past the budget anyway. Neither is "the tier forwards an unread body",
        and saying so would be `RG-34`'s defect once more.
        """

        if status == 0:
            return (
                f"no answer {self.EARLY_TAIL_PAUSE:.1f} s after the first half: the "
                f"reset discarded it, so this host is slower than the probe assumes "
                f"rather than the mode being unreachable; body {text[:40]!r}"
            )
        return (
            f"the tail was past the one-second budget after all: the tier answered "
            f"{status} where the all-at-once mode answers 200, so "
            f"{self.EARLY_TAIL_PAUSE:.1f} s was not inside the budget; "
            f"body {text[:40]!r}"
        )

    def plant_message(self, status, text):
        """Name which way a *plant* missed, rather than guessing (`RG-43`, `RS-201`).

        The refused-route item's planted limb asserted one cause for two misses.
        The plant restoring the pre-fix read loses the answer because nothing was
        discarded and the tail landed *inside* the budget, in which case the plant
        kept it (`403` here); or it answers nothing either, in which case the plant
        no longer separates the shipped read from the pre-fix one. The two need
        different sentences for the same reason the subjects do (`RG-40`).
        """

        if status == 0:
            return (
                f"the plant answered nothing either, so it no longer separates the "
                f"shipped read from the pre-fix one: the pause was past the budget "
                f"and the pre-fix read drained the tail anyway; body {text[:40]!r}"
            )
        return (
            f"the plant kept the answer ({status}) and nothing was discarded: the "
            f"tail landed inside the one-second budget, so the pre-fix read drained "
            f"it and the deadline was never spent; body {text[:40]!r}"
        )

    def stalled(self, head, tail, stall):
        """Send ``head``, wait ``stall``, send ``tail``, then read the answer.

        The pause before the read is deliberate: an answer written into a reset is
        discarded before the client reads it, and reading late is what makes
        "the answer was lost" a deterministic observation rather than a race.
        """

        with socket.create_connection(("127.0.0.1", self.running.port), timeout=30) as connection:
            connection.sendall(head)
            time.sleep(stall)
            try:
                connection.sendall(tail)
            except OSError:
                pass
            time.sleep(0.2)
            chunks = []
            while True:
                try:
                    chunk = connection.recv(65536)
                except (ConnectionResetError, ConnectionAbortedError):
                    break
                if not chunk:
                    break
                chunks.append(chunk)
        text = b"".join(chunks).decode("latin-1")
        status_line = text.split("\r\n", 1)[0]
        status = int(status_line.split(" ")[1]) if status_line.startswith("HTTP/") else 0
        return status, text

    def test_a_body_that_outlives_the_budget_is_a_400_and_keeps_its_answer(self):
        """`RG-24`: a body the tier did not read is a body it may not forward.

        Measured before this check, on the same fixture at two commits: a 466-byte
        body whose second half arrived past the one-second budget was forwarded as
        `{"action": "rotate", "confirm": false}` - `confirm` silently flipped, a
        field dropped - and the answer never arrived (0 bytes, where the pre-budget
        code delivered 477). The plant restores both pre-fix halves and is what
        proves each limb can redden. The pause is :attr:`STALL_PAUSE`, not the
        1.5 s of the round that closed `RG-24` (`RG-29`).
        """

        payload = json.dumps({"action": "rotate", "confirm": True, "max_bytes": 1}).encode()
        half = len(payload) // 2
        head = (
            b"POST /api/transcripts/rotate HTTP/1.0\r\n"
            b"Host: " + self.running.authority.encode() + b"\r\n"
            b"Origin: " + self.running.origin.encode() + b"\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: " + str(len(payload)).encode() + b"\r\n\r\n" + payload[:half]
        )
        planted = (
            mock.patch.object(server.ConsoleHandler, "_body_read", self.per_call_read),
            mock.patch.object(server.ConsoleHandler, "_read_body", self.pre_fix_body_read),
        )
        with mock.patch("orchestration.web.client.request",
                        return_value={"code": bridge.OK, "action": "rotate"}) as called:
            status, text = self.stalled(head, payload[half:], self.STALL_PAUSE)
        self.assertEqual(
            status, 400,
            self.stall_message(400, status, text),
        )
        self.assertIn(server.BODY_MALFORMED, text)
        self.assertEqual(called.call_count, 0, "an unread body reached the service")
        for patcher in planted:
            patcher.start()
        try:
            with mock.patch("orchestration.web.client.request",
                            return_value={"code": bridge.OK, "action": "rotate"}) as called:
                self.stalled(head, payload[half:], self.STALL_PAUSE)
        finally:
            for patcher in planted:
                patcher.stop()
        self.assertEqual(
            called.call_count, 1,
            "the plant did not forward the body: this item could not redden",
        )
        self.assertIs(called.call_args[0][1]["confirm"], False, "the plant rewrote confirm")
        self.assertNotIn("max_bytes", called.call_args[0][1], "the plant dropped a field")

    def test_a_tail_inside_the_budget_is_the_mode_the_control_reasons_about(self):
        """`RD-186`'s premise measured, not assumed (`RG-42`).

        `RD-186` recorded that no shipped pause can reach the early-tail mode
        deterministically, which is why the control item reads the helper's strings
        and the two call sites instead of the behaviour. The tester measured that
        mode as deterministic - the rotating shape answers `200` in 3 of 3 repeats
        at 0.60, 0.90 and 1.00 s - so the stated reason was false and the mode is
        reachable. This item runs the shipped rotating shape at
        :attr:`EARLY_TAIL_PAUSE` rather than at the class constant, and asserts both
        halves of what a miss would report: the status the tier actually answered
        after reading the declared body all at once, and the sentence the failure
        would carry.
        """

        payload = json.dumps({"action": "rotate", "confirm": True, "max_bytes": 1}).encode()
        half = len(payload) // 2
        head = (
            b"POST /api/transcripts/rotate HTTP/1.0\r\n"
            b"Host: " + self.running.authority.encode() + b"\r\n"
            b"Origin: " + self.running.origin.encode() + b"\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: " + str(len(payload)).encode() + b"\r\n\r\n" + payload[:half]
        )
        with mock.patch("orchestration.web.client.request",
                        return_value={"code": bridge.OK, "action": "rotate"}) as called:
            status, text = self.stalled(head, payload[half:], self.EARLY_TAIL_PAUSE)
        self.assertEqual(status, 200, self.early_tail_message(status, text))
        self.assertEqual(
            called.call_count, 1,
            "the tier read the whole declared body, so it forwarded it",
        )
        sentence = self.stall_message(400, status, text, pause=self.EARLY_TAIL_PAUSE)
        self.assertIn("budget", sentence)
        self.assertIn("200", sentence)
        self.assertIn(f"{self.EARLY_TAIL_PAUSE:.1f} s", sentence)
        self.assertNotIn("close allowance", sentence)

    def test_a_refused_route_whose_body_outlives_the_budget_keeps_its_answer(self):
        """`RG-24`'s second shape: `403` decided from the headers, body still inbound.

        The same fixture as the shipped `403` item, with the declared body arriving
        in two halves a budget apart: measured before this check, the answer was
        lost to the reset (0 bytes) where the all-at-once shape answers `403`.
        """

        payload = json.dumps({"verb": "stop", "confirm": True}).encode()
        head = (
            b"POST /api/runs/" + self.run_id.encode() + b"/control HTTP/1.0\r\n"
            b"Host: " + self.running.authority.encode() + b"\r\n"
            b"Origin: http://evil.example\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: " + str(len(payload)).encode() + b"\r\n\r\n" + payload[:10]
        )
        with mock.patch("orchestration.web.client.request",
                        side_effect=AssertionError("a service call")) as called:
            status, text = self.stalled(head, payload[10:], self.STALL_PAUSE)
        self.assertEqual(
            status, 403,
            self.stall_message(403, status, text),
        )
        self.assertIn(server.BODY_FORBIDDEN, text)
        self.assertEqual(called.call_count, 0)
        with mock.patch.object(server.ConsoleHandler, "_body_read", self.per_call_read):
            with mock.patch("orchestration.web.client.request",
                            side_effect=AssertionError("a service call")):
                planted_status, planted_text = self.stalled(head, payload[10:], self.STALL_PAUSE)
        # Two assertions, not one tuple: `unittest` renders a tuple comparison as a
        # diff and appends the sentence after it, so no carrier could quote the
        # `403 != 0 : …` line the shipped item actually emits (`RG-50`).
        if host_discards_an_answer_after_reset():
            self.assertEqual(planted_status, 0,
                             self.plant_message(planted_status, planted_text))
            self.assertEqual(planted_text, "",
                             self.plant_message(planted_status, planted_text))
        else:
            # A TCP stack that hands the client the answer written before the reset
            # (Linux) cannot show the plant's loss, so the plant keeps `403` there;
            # the shipped limb above is the measurement (`R-OG-45.4`: the result
            # does not depend on the host's TCP stack).
            self.assertIn(planted_status, (0, 403))

    def test_both_stall_misses_name_their_own_cause(self):
        """`RG-40`: the message branches on what the client saw, and both items use it.

        One sentence for both misses would explain a tail that landed inside the
        one-second budget with the close allowance's cause - the tester measured
        that mode as `200 != 400` at 1.00, 0.90 and 0.60 s, so at the shipped pause
        it needs a serving thread whose budget starts late rather than a reset.
        This item reads the two sentences the helper returns and the two call
        sites, and reddens if either is spelled as the single sentence `RG-34`
        closed.
        """

        lost = self.stall_message(400, 0, "")
        early = self.stall_message(400, 200, "")
        self.assertNotEqual(lost, early, "one sentence for two different misses")
        self.assertIn("reset", lost)
        self.assertIn("close allowance", lost)
        self.assertIn("budget", early)
        self.assertIn("200", early)
        self.assertNotIn("close allowance", early)
        self.assertIn("0.6 s", self.stall_message(400, 200, "", pause=0.6),
                      "the sentence prints the pause the observation used")
        kept = self.plant_message(403, "")
        vacuous = self.plant_message(0, "")
        self.assertNotEqual(kept, vacuous, "one sentence for two different plant misses")
        self.assertIn("budget", kept)
        self.assertIn("403", kept)
        self.assertIn("plant", vacuous)
        for name in (
            "test_a_body_that_outlives_the_budget_is_a_400_and_keeps_its_answer",
            "test_a_refused_route_whose_body_outlives_the_budget_keeps_its_answer",
        ):
            with self.subTest(item=name):
                source = inspect.getsource(getattr(MutatingRouteTests, name))
                self.assertIn("stall_message", source, f"{name} states one miss for both")
        refused = inspect.getsource(
            MutatingRouteTests.test_a_refused_route_whose_body_outlives_the_budget_keeps_its_answer
        )
        self.assertIn("plant_message", refused, "the refused plant states one miss for both")


class TierAgreementTests(unittest.TestCase):
    """`RG-20`: the gate, the opener and the write service answer one root one way.

    Measured before this check: the gate applied **presence, a hot journal and the
    `application_id`**, so a stamped schema-less root, a WAL store and a stale
    `-wal` root measured `DEGRADED` and were **admitted** with the opt-in while the
    other two tiers refused them. The gate now applies the same predicate before
    its mode measurement, and this item reads the three verdicts side by side on
    five adversary roots plus the served control.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.workspace = Path(self.directory.name)
        self.seeded = self.workspace / "seeded"
        seeder.seed(self.seeded, runs=1, running=False, questions=False)

    def tearDown(self):
        self.directory.cleanup()

    def verdicts(self, root):
        """``(gate verdict, opener sentence, service sentence)`` for one root."""

        measured = gate.measure(root)
        opener = None
        try:
            reader.ReadOnlyStore(root).close()
        except WorkflowError as refused:
            opener = str(refused)
        return measured.verdict, opener, bridge.state_refusal(root)

    def test_the_three_tiers_agree_on_the_five_adversary_roots(self):
        stamped = self.workspace / "stamped"
        stamped.mkdir()
        connection = sqlite3.connect(stamped / gate.STATE_FILE_NAME)
        try:
            connection.execute(f"PRAGMA application_id = {state.APPLICATION_ID}")
            connection.commit()
        finally:
            connection.close()

        wal = self.workspace / "wal"
        seeder.seed(wal, runs=1, running=False, questions=False)
        connection = sqlite3.connect(wal / gate.STATE_FILE_NAME)
        try:
            connection.execute("PRAGMA journal_mode = wal").fetchone()
        finally:
            connection.close()

        stale = self.workspace / "stale"
        seeder.seed(stale, runs=1, running=False, questions=False)
        fixtures.write_stale_wal(stale)

        foreign = self.workspace / "foreign"
        seeder.seed(foreign, runs=1, running=False, questions=False)
        connection = sqlite3.connect(foreign / gate.STATE_FILE_NAME)
        try:
            connection.execute("PRAGMA application_id = 7")
            connection.commit()
        finally:
            connection.close()

        hot = self.workspace / "hot"
        seeder.seed(hot, runs=1, running=False, questions=False)
        (hot / gate.JOURNAL_SIDECAR).write_bytes(b"\0" * 512)

        adversaries = {
            "stamped-empty": stamped, "wal": wal, "stale-wal": stale,
            "foreign-id": foreign, "hot-journal": hot,
        }
        for name, root in adversaries.items():
            with self.subTest(root=name):
                verdict, opener, service = self.verdicts(root)
                self.assertEqual(verdict, gate.UNMEASURED, name)
                self.assertIsNotNone(opener, f"{name}: the opener served it")
                self.assertIsNotNone(service, f"{name}: the write service served it")
                with self.assertRaises(gate.GateError):
                    gate.admit(gate.measure(root), allow_degraded=True)

        # The control: the same three tiers serve the seeded store, so none of the
        # assertions above is satisfied by a tier that refuses everything.
        verdict, opener, service = self.verdicts(self.seeded)
        self.assertEqual(verdict, gate.DEGRADED)
        self.assertIsNone(opener)
        self.assertIsNone(service)
        self.assertTrue(gate.admit(gate.measure(self.seeded), allow_degraded=True))

    def test_all_three_tiers_name_a_lone_wal_index_and_not_a_hot_journal(self):
        """`RG-25`, `R-OG-4.9`: one cause per sidecar, and the same one at each tier.

        Measured before this check: a healthy `delete`-mode store carrying only a
        32 768-byte `-shm` was refused as "carrying a hot journal" - a transaction
        a wal-index cannot hold - at every tier that names a cause. The refusal
        itself is `RD-147`'s to re-take (`RS-171`); this item pins the *cause*, on
        the three tiers the shared predicate feeds, plus the paired control that
        the same root is served once the residual index is gone. The write
        service's own sentence is asserted, not merely its refusal: before
        `RG-28` it collapsed the three causes into "not a console store" while
        five carriers said it named one.
        """

        root = self.workspace / "wal-index"
        seeder.seed(root, runs=1, running=False, questions=False)
        sidecar = root / gate.SHM_SIDECAR
        sidecar.write_bytes(b"\0" * 32768)
        before = fixtures.census(root)
        verdict, opener, service = self.verdicts(root)
        self.assertEqual(verdict, gate.UNMEASURED)
        self.assertEqual(gate.measure(root).reason, gate.REFUSAL_STALE_WAL_INDEX)
        self.assertNotEqual(gate.measure(root).reason, gate.REFUSAL_HOT_JOURNAL)
        self.assertEqual(opener, reader.REFUSAL_STALE_WAL_INDEX)
        self.assertEqual(service, bridge.REFUSAL_STALE_WAL_INDEX,
                         "the write service named no cause")
        self.assertNotEqual(service, bridge.REFUSAL_HOT_JOURNAL)
        self.assertEqual(fixtures.census(root), before, "a refusal created a byte")
        # The control: one file fewer, and all three tiers serve the same store.
        sidecar.unlink()
        verdict, opener, service = self.verdicts(root)
        self.assertEqual(verdict, gate.DEGRADED)
        self.assertIsNone(opener)
        self.assertIsNone(service)


if __name__ == "__main__":
    unittest.main()
