"""The loopback page: its route table, its five headers, its one CSP literal.

The server is started in-process on port 0, so the tests use one loopback socket
and no external address. Every "absent" or "refused" assertion is paired with a
positive control on the same socket: the page that must render is fetched, the
`Allow` that must be exact is read, and the header set is compared with the five
names and values **written out here from `R-A-50`/`R-A-51`**, never read from
`server.HEADERS` - a check that took its expectation from the module's own
constant would stay green while the module dropped a header (`TS-4-01`).
"""

import html
import http.client
import io
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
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
from orchestration.state import APPLICATION_ID  # noqa: E402
from orchestration.web import gate, reader, server  # noqa: E402

#: `R-A-50`'s literal, as the authority prints it, and `R-A-51`'s four
#: companions with their values: the whole set, in the test's own words.
CONSOLE_HEADERS = (
    (
        "Content-Security-Policy",
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
        "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    ),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("Cache-Control", "no-store"),
    ("X-Frame-Options", "DENY"),
)

#: Every other name a response may carry: framing, type and the one `Allow` a
#: `405` needs. Anything else is the "sixth header" `R-A-51` forbids.
PERMITTED_OTHER_HEADERS = ("Content-Type", "Content-Length", "Date", "Allow")
FORBIDDEN_HEADER_NAMES = (
    "Server",
    "X-Powered-By",
    "Set-Cookie",
    "Strict-Transport-Security",
    "Link",
)


def header_problems(received):
    """Why ``received`` is not `R-A-51`'s exact set; empty when it is the set."""

    problems = []
    for name, value in CONSOLE_HEADERS:
        if received.get(name) != value:
            problems.append(f"{name} is {received.get(name)!r}")
    permitted = {name for name, _ in CONSOLE_HEADERS} | set(PERMITTED_OTHER_HEADERS)
    beyond = sorted(set(received) - permitted)
    if beyond:
        problems.append(f"headers beyond the five: {beyond}")
    return problems


def stamped_store_without_tables(root):
    """A file carrying the console's `application_id` and no schema at all.

    The gate measures it as a console store, the open succeeds, and the first
    read of `runs` raises `sqlite3.OperationalError` inside the handler - which is
    the `ISO-4-02` path.
    """

    connection = sqlite3.connect(Path(root) / gate.STATE_FILE_NAME)
    try:
        connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
        connection.commit()
    finally:
        connection.close()


def drifted_schema_store(root):
    """A console-stamped store whose `runs` table lacks the columns the page reads.

    The stamp satisfies the gate and the open succeeds; ``kind`` is missing, so
    `render_page` raises `IndexError` on the one row the page reads and no
    enumerated catch tuple reaches it - the defect `TS-5-01` reproduced.
    """

    connection = sqlite3.connect(Path(root) / gate.STATE_FILE_NAME)
    try:
        connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
        connection.execute("CREATE TABLE runs (id TEXT, created TEXT)")
        connection.execute(
            "INSERT INTO runs (id, created) VALUES (?, ?)",
            ("run-1", "2026-01-01T00:00:00Z"),
        )
        connection.commit()
    finally:
        connection.close()


#: The two injections the page's escaping check plants: a run id the page prints
#: as a table cell, and a kind the page prints beside it.
HOSTILE_ID = "<script>alert(1)</script>"
HOSTILE_KIND = "<img src=x onerror=alert(1)>"


def seeded_with_hostile_values(root):
    """A console store whose run id and kind carry two markup injections."""

    seeder.seed(root, runs=1, running=False, questions=False)
    connection = sqlite3.connect(Path(root) / gate.STATE_FILE_NAME)
    try:
        connection.execute("UPDATE runs SET id = ?, kind = ?", (HOSTILE_ID, HOSTILE_KIND))
        connection.commit()
    finally:
        connection.close()


class RunningServer:
    """One seeded root, one loopback server on a free port, one thread."""

    def __init__(self, runs=2, build=None):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        if build is None:
            self.run_ids = seeder.seed(self.root, runs=runs, running=False, questions=False)
        else:
            self.root.mkdir()
            build(self.root)
            self.run_ids = []
        self.server = server.build_server(self.root, 0, allow_degraded=True)
        self.port = self.server.server_address[1]
        self.authority = self.server.authority
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=10)
        self.directory.cleanup()

    def request(self, method, path, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request(method, path, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read().decode("utf-8")
        finally:
            connection.close()

    def raw(self, payload):
        """Send bytes as they are, so an absent Host or a huge header is expressible."""

        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as connection:
            connection.sendall(payload)
            chunks = []
            while True:
                chunk = connection.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
        return b"".join(chunks).decode("latin-1")


class PageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.running = RunningServer(runs=3)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_page_lists_the_runs_with_their_phase(self):
        status, headers, body = self.running.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        for run_id in self.running.run_ids:
            self.assertIn(run_id, body)
        self.assertIn("dev", body)
        self.assertIn("This page is read-only in this build.", body)

    def test_the_container_is_named_once_and_no_external_url_is_served(self):
        _, _, body = self.running.request("GET", "/")
        self.assertEqual(body.count("Not in this build"), 1)
        self.assertIn("RS-01", body)
        self.assertNotIn("://", body)

    def test_the_page_carries_the_in_process_accessibility_set(self):
        """`R-OG-4.5`: the structure a keyboard and a screen reader need, in bytes."""

        _, _, body = self.running.request("GET", "/")
        self.assertIn('<html lang="en">', body)
        self.assertIn("<h1>", body)
        self.assertIn('scope="col"', body)
        self.assertIn("<th", body)
        self.assertNotIn("<script", body)
        self.assertNotIn("style=", body)

    def test_the_five_headers_are_exactly_the_spec_set_on_200_403_404_405(self):
        """`R-A-51`: the five names, their values, and no sixth header.

        Four statuses, one of them a real `405` - a `POST` carrying this page's
        own `Origin`, so the refusal comes from the route table and not from the
        `Origin` gate - and a fifth leg for the absent-`Origin` `403` of
        `R-OG-4.10`.
        """

        cases = (
            ("GET", "/", {}, 200),
            ("GET", "/", {"Host": "elsewhere.test"}, 403),
            ("POST", "/", {}, 403),
            ("GET", "/no-such-page", {}, 404),
            ("POST", "/", {"Origin": f"http://{self.running.authority}"}, 405),
        )
        for method, path, headers, expected in cases:
            with self.subTest(status=expected, method=method, path=path):
                status, received, body = self.running.request(method, path, headers)
                self.assertEqual(status, expected)
                self.assertEqual(header_problems(received), [])
                self.assertNotEqual(body, "", "a refusal still answers a body")

    def test_a_planted_dropped_name_and_a_planted_sixth_header_both_redden(self):
        """The control on the set comparison: it must be able to fail."""

        _, clean, _ = self.running.request("GET", "/")
        self.assertEqual(header_problems(clean), [], "the control must read green first")

        dropped = tuple(pair for pair in server.HEADERS if pair[0] != "X-Frame-Options")
        with mock.patch.object(server, "HEADERS", dropped):
            _, planted, _ = self.running.request("GET", "/")
        self.assertIsNone(planted.get("X-Frame-Options"))
        self.assertTrue(header_problems(planted), "a dropped name must redden the set")

        widened = server.HEADERS + (("Access-Control-Allow-Origin", "*"),)
        with mock.patch.object(server, "HEADERS", widened):
            _, planted, _ = self.running.request("GET", "/")
        self.assertEqual(planted.get("Access-Control-Allow-Origin"), "*")
        self.assertTrue(header_problems(planted), "a sixth header must redden the set")

    def test_no_response_carries_a_server_banner(self):
        """`R-A-51`: no `Server` banner, no `X-Powered-By`, on any answer."""

        cases = (
            ("GET", "/", {}),
            ("GET", "/", {"Host": "elsewhere.test"}),
            ("GET", "/no-such-page", {}),
            ("POST", "/", {"Origin": f"http://{self.running.authority}"}),
        )
        for method, path, headers in cases:
            with self.subTest(method=method, path=path, headers=headers):
                _, received, _ = self.running.request(method, path, headers)
                for forbidden in FORBIDDEN_HEADER_NAMES:
                    self.assertNotIn(forbidden, received)
        # The control: the raw status line and header block carry no banner either,
        # so the assertion above is not reading a header the client dropped.
        raw = self.running.raw(b"GET / HTTP/1.1\r\nHost: " + self.running.authority.encode() + b"\r\n\r\n")
        self.assertIn(" 200 ", raw.splitlines()[0])
        self.assertNotIn("Server:", raw)
        self.assertNotIn("orchestrator-web", raw)

    def test_the_csp_literal_is_the_spec_value_and_admits_the_page_assets(self):
        literal = server.CSP_LITERAL
        # Byte-equal to `R-A-50` as this test writes it out; the control is
        # `acpgen gui`'s literal, which would pass a weaker check and leave the
        # page unrenderable.
        self.assertEqual(literal, CONSOLE_HEADERS[0][1])
        self.assertNotEqual(literal, "default-src 'none'")
        for limb in ("script-src 'self'", "style-src 'self'", "img-src 'self'", "connect-src 'self'"):
            self.assertIn(limb, literal)
        for refused in ("*", "unsafe-inline", "unsafe-eval", "data:", "nonce-"):
            self.assertNotIn(refused, literal)

    def test_the_stylesheet_is_served_from_the_same_origin(self):
        status, headers, body = self.running.request("GET", "/app.css")
        self.assertEqual(status, 200)
        self.assertIn("text/css", headers["Content-Type"])
        self.assertIn("--ink", body)

    def test_a_foreign_host_is_refused_before_routing(self):
        status, _, body = self.running.request("GET", "/", {"Host": "elsewhere.test"})
        self.assertEqual(status, 403)
        self.assertEqual(body, server.BODY_FORBIDDEN)

    def test_an_absent_host_is_refused(self):
        raw = self.running.raw(b"GET / HTTP/1.1\r\n\r\n")
        self.assertIn(" 403 ", raw.splitlines()[0])
        self.assertIn("Content-Security-Policy", raw)

    def test_a_foreign_origin_is_refused_and_the_page_origin_is_not(self):
        status, _, _ = self.running.request("GET", "/", {"Origin": "http://elsewhere.test"})
        self.assertEqual(status, 403)
        # Positive control: the same request carrying this page's own origin.
        status, _, _ = self.running.request(
            "GET", "/", {"Origin": f"http://{self.running.authority}"}
        )
        self.assertEqual(status, 200)

    def test_post_is_405_with_the_rows_own_allow(self):
        status, headers, body = self.running.request(
            "POST", "/", {"Origin": f"http://{self.running.authority}"}
        )
        self.assertEqual(status, 405)
        self.assertEqual(headers["Allow"], "HEAD, GET")
        self.assertEqual(body, server.BODY_METHOD)

    def test_an_unknown_path_is_404(self):
        status, _, body = self.running.request("GET", "/no-such-page")
        self.assertEqual(status, 404)
        self.assertEqual(body, server.BODY_NOT_FOUND)

    def test_the_header_cap_refuses_an_oversized_request(self):
        oversized = b"X-Pad: " + b"a" * 9000 + b"\r\n"
        raw = self.running.raw(b"GET / HTTP/1.1\r\nHost: " + self.running.authority.encode() + b"\r\n" + oversized + b"\r\n")
        self.assertIn(" 431 ", raw.splitlines()[0])

    def test_serving_the_page_moves_no_byte(self):
        before = reader.status_lines(self.running.root, self.running.run_ids[0])
        digest_before = (self.running.root / "state.sqlite3").read_bytes()
        self.running.request("GET", "/")
        self.assertEqual((self.running.root / "state.sqlite3").read_bytes(), digest_before)
        self.assertEqual(
            reader.status_lines(self.running.root, self.running.run_ids[0]), before
        )


class UnreadableStoreTests(unittest.TestCase):
    """`ISO-4-02`: a read that raises after a good connect answers `503`."""

    def test_a_read_that_fails_answers_503_with_one_masked_line(self):
        running = RunningServer(build=stamped_store_without_tables)
        try:
            with redirect_stderr(io.StringIO()) as captured:
                status, received, body = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 503)
        self.assertEqual(body, server.BODY_UNAVAILABLE)
        self.assertEqual(header_problems(received), [])
        lines = [line for line in captured.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("warning "), lines[0])
        self.assertNotIn("state.sqlite3", lines[0], "the line names no path")
        self.assertNotIn("Traceback", captured.getvalue())

    def test_the_same_store_serves_normally_once_it_has_a_schema(self):
        """The control: the `503` above is the schema, not the harness."""

        def seeded(root):
            seeder.seed(root, runs=1, running=False, questions=False)

        running = RunningServer(build=seeded)
        try:
            status, received, body = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 200)
        self.assertEqual(header_problems(received), [])
        self.assertIn("This page is read-only in this build.", body)


class TotalErrorPathTests(unittest.TestCase):
    """`TS-5-01`: a failed read answers a status line and one masked line, always.

    Three limbs, one per way the defect showed: a real class the module had never
    enumerated (`IndexError` on a drifted schema), the catch narrowed back to the
    pre-fix class list - the control that proves the first check can redden - and
    a failure raised outside `_dispatch`, which the library's own printer would
    have written as a traceback naming local paths.
    """

    def test_a_drifted_schema_answers_503_with_one_masked_line(self):
        running = RunningServer(build=drifted_schema_store)
        try:
            with redirect_stderr(io.StringIO()) as captured:
                status, received, body = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 503)
        self.assertEqual(body, server.BODY_UNAVAILABLE)
        self.assertEqual(header_problems(received), [])
        text = captured.getvalue()
        lines = [line for line in text.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("warning "), lines[0])
        self.assertIn("IndexError", lines[0])
        self.assertNotIn("Traceback", text)
        self.assertNotIn(str(running.root), text)
        self.assertNotIn("state.sqlite3", text)

    def test_narrowing_the_catch_back_to_a_class_list_reddens_the_check(self):
        """The control: the pre-fix class list answers no status line at all."""

        running = RunningServer(build=drifted_schema_store)
        try:
            with mock.patch.object(server, "READ_FAILURES", (sqlite3.Error,)), \
                 redirect_stderr(io.StringIO()) as captured:
                with self.assertRaises(http.client.RemoteDisconnected):
                    running.request("GET", "/")
            text = captured.getvalue()
            lines = [line for line in text.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertIn("IndexError", lines[0])
            self.assertNotIn("Traceback", text, "the printer override still masks the backstop")
        finally:
            running.close()

    def test_the_masked_line_names_no_path_when_the_error_text_carries_one(self):
        """`TS-5-02`: the fixture's own text carries the root, so the check can fail."""

        running = RunningServer(runs=1)
        try:
            failure = sqlite3.OperationalError(str(running.root / gate.STATE_FILE_NAME))
            with mock.patch.object(server.ConsoleHandler, "_body", side_effect=failure):
                with redirect_stderr(io.StringIO()) as captured:
                    status, received, body = running.request("GET", "/")
            self.assertEqual(status, 503)
            self.assertEqual(body, server.BODY_UNAVAILABLE)
            self.assertEqual(header_problems(received), [])
            text = captured.getvalue()
            lines = [line for line in text.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertTrue(lines[0].startswith("warning "), lines[0])
            self.assertNotIn(str(running.root), text)
            self.assertNotIn("state.sqlite3", text)
            self.assertNotIn("Traceback", text)
            # The control: demoting the masking to the raw text puts the path back,
            # which is what this check refuses.
            with mock.patch.object(server, "masked", str), \
                 mock.patch.object(server.ConsoleHandler, "_body", side_effect=failure):
                with redirect_stderr(io.StringIO()) as demoted:
                    status, _, _ = running.request("GET", "/")
            self.assertEqual(status, 503)
            self.assertIn("state.sqlite3", demoted.getvalue())
        finally:
            running.close()

    def test_a_failure_outside_the_dispatch_prints_one_line_and_no_traceback(self):
        """`RD-33`: the library's printer is replaced, not only the catch tuple."""

        running = RunningServer(runs=1)
        try:
            with mock.patch.object(
                server.ConsoleHandler, "_dispatch", side_effect=RuntimeError("planted")
            ), redirect_stderr(io.StringIO()) as captured:
                with self.assertRaises(http.client.RemoteDisconnected):
                    running.request("GET", "/")
            text = captured.getvalue()
            lines = [line for line in text.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertTrue(lines[0].startswith("warning "), lines[0])
            self.assertIn("RuntimeError", lines[0])
            self.assertNotIn("Traceback", text)
            self.assertNotIn(str(running.root), text)
        finally:
            running.close()


class EscapingTests(unittest.TestCase):
    """`R-OG-4.6`: every value the page prints is escaped, and the check can fail.

    A hostile run id and a hostile kind reach the page through the read-only
    opener, so the escaping is the page's only defence behind the CSP. The
    control replaces `_escape` with the identity function: the raw tag comes back
    and this check reddens (`TS-5-03`).
    """

    def test_a_hostile_run_id_and_kind_are_escaped_and_the_raw_tag_is_absent(self):
        running = RunningServer(build=seeded_with_hostile_values)
        try:
            status, received, body = running.request("GET", "/")
            self.assertEqual(status, 200)
            self.assertEqual(header_problems(received), [])
            self.assertIn(html.escape(HOSTILE_ID), body)
            self.assertIn(html.escape(HOSTILE_KIND), body)
            self.assertNotIn(HOSTILE_ID, body)
            self.assertNotIn(HOSTILE_KIND, body)
            self.assertNotIn("<script", body)
            self.assertNotIn("<img", body)
            with mock.patch.object(
                server, "_escape", lambda value: "" if value is None else str(value)
            ):
                _, _, planted = running.request("GET", "/")
            self.assertIn(HOSTILE_ID, planted)
            self.assertIn(HOSTILE_KIND, planted)
        finally:
            running.close()


class StartupTests(unittest.TestCase):
    """Refusals happen before a socket exists; the positive control binds one."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1)

    def tearDown(self):
        self.directory.cleanup()

    def _args(self):
        return mock.Mock(root=self.root, port=0)

    def test_help_exits_zero(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "orchestration", "web", "--help"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--port", result.stdout)

    def test_the_web_action_returns_before_any_store_and_needs_no_agents_md(self):
        """The page reads the console state, never the repository guard or a Store."""

        with tempfile.TemporaryDirectory() as cwd:
            absent = Path(cwd) / "absent"
            environment = dict(os.environ, PYTHONPATH=str(REPO_ROOT))
            result = subprocess.run(
                [sys.executable, "-B", "-m", "orchestration", "web",
                 "--root", str(absent), "--port", "0"],
                cwd=cwd, capture_output=True, text=True, timeout=120, env=environment,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("UNMEASURED", result.stderr)
            self.assertNotIn("AGENTS.md", result.stderr)
            self.assertEqual(
                [path.name for path in Path(cwd).iterdir()],
                [],
                "a refused start created nothing beside the root it was given",
            )

    def test_a_non_loopback_bind_exits_one_without_a_socket(self):
        def forbidden(*args, **kwargs):
            raise AssertionError("a socket was constructed for a refused bind")

        with mock.patch.dict("os.environ", {gate.BIND_ENV: "0.0.0.0"}, clear=False), \
             mock.patch.object(server, "ConsoleServer", side_effect=forbidden):
            with redirect_stderr(io.StringIO()) as captured:
                status = server.main(self._args(), self.root.parent)
        self.assertEqual(status, 1)
        lines = [line for line in captured.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertNotIn("0.0.0.0", lines[0])

    def test_the_loopback_bind_reaches_the_serve_step(self):
        sentinel = mock.Mock(verdict=gate.DEGRADED, authority=f"127.0.0.1:1")
        with mock.patch.object(server, "build_server", return_value=sentinel) as built, \
             mock.patch.object(server, "serve", return_value=0) as served:
            with redirect_stdout(io.StringIO()):
                status = server.main(self._args(), self.root.parent)
        self.assertEqual(status, 0)
        self.assertTrue(built.called)
        self.assertTrue(served.called)

    def test_a_degraded_store_without_the_opt_in_is_refused_before_the_bind(self):
        def forbidden(*args, **kwargs):
            raise AssertionError("a socket was constructed for a refused store")

        with mock.patch.dict("os.environ", {}, clear=True), \
             mock.patch.object(server, "ConsoleServer", side_effect=forbidden), \
             mock.patch.object(server, "serve", side_effect=forbidden):
            with redirect_stderr(io.StringIO()) as captured:
                status = server.main(self._args(), self.root.parent)
        self.assertEqual(status, 1)
        self.assertIn(gate.DEGRADED_ENV, captured.getvalue())

    def test_an_absent_store_is_refused_before_the_bind(self):
        args = mock.Mock(root=Path(self.directory.name) / "absent", port=0)
        with mock.patch.dict("os.environ", {gate.DEGRADED_ENV: "1"}, clear=False), \
             mock.patch.object(server, "serve", side_effect=AssertionError("no serve")):
            with redirect_stderr(io.StringIO()) as captured:
                status = server.main(args, self.root.parent)
        self.assertEqual(status, 1)
        self.assertTrue(captured.getvalue().strip().startswith("Error: "))

    def test_the_two_banner_lines_name_the_bound_port(self):
        running = RunningServer(runs=1)
        try:
            server_verdict = running.server.verdict
            self.assertEqual(server_verdict, gate.DEGRADED)
            banner = server.BANNER_SECOND.format(authority=running.authority)
            self.assertIn(str(running.port), banner)
            self.assertTrue(server.BANNER_FIRST.isascii())
        finally:
            running.close()


if __name__ == "__main__":
    unittest.main()
