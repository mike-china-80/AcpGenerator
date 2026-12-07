"""The loopback page: its route table, its five headers, its one CSP literal.

The server is started in-process on port 0, so the tests use one loopback socket
and no external address. Every "absent" or "refused" assertion is paired with a
positive control on the same socket: the page that must render is fetched, the
`Allow` that must be exact is read, and the literal that must be byte-equal is
compared with the constant the module declares.
"""

import http.client
import io
import os
import socket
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
from orchestration.web import gate, reader, server  # noqa: E402

HEADER_NAMES = tuple(name for name, _ in server.HEADERS)


class RunningServer:
    """One seeded root, one loopback server on a free port, one thread."""

    def __init__(self, runs=2):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_ids = seeder.seed(self.root, runs=runs, running=False, questions=False)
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

    def test_the_five_headers_are_on_every_status(self):
        cases = [
            ("GET", "/", {}),
            ("GET", "/", {"Host": "elsewhere.test"}),
            ("GET", "/no-such-page", {}),
            ("POST", "/", {}),
        ]
        for method, path, headers in cases:
            with self.subTest(method=method, path=path, headers=headers):
                status, received, _ = self.running.request(method, path, headers)
                self.assertNotEqual(status, 200) if headers or method == "POST" else None
                for name, value in server.HEADERS:
                    self.assertEqual(received.get(name), value)
                self.assertEqual(received["Content-Security-Policy"], server.CSP_LITERAL)

    def test_the_csp_literal_admits_the_page_assets_and_nothing_else(self):
        literal = server.CSP_LITERAL
        # The control: `acpgen gui`'s literal would pass a byte comparison and
        # make this page unrenderable, so the admitted limbs are asserted.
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
             mock.patch.object(server, "HTTPServer", side_effect=forbidden):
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
             mock.patch.object(server, "HTTPServer", side_effect=forbidden), \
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
