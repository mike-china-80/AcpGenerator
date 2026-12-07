"""The loopback GUI of plan task T5 (spec Part B sections 20.2, 5 and 14).

Every assertion here is offline and in-process: the server runs on an ephemeral
loopback port in a background thread, and the requests are ``http.client``
calls against ``127.0.0.1``. No browser, no child process and no route beyond
the loopback interface is involved (V14, V15).

What only a browser can prove stays unproven and is recorded as
``BLK-WEB-RENDER`` in ``docs/tasks/L7.md``: rendered contrast, fonts, zoom, 200
percent text, 320 px reflow, screen-reader traversal and browser-side
DNS-rebinding. The reflow assertions below are a **proxy** - one static document
with no stylesheet, no inline ``style``, no fixed width, no colour-bearing
markup and no unbreakable text run - not a rendering measurement.

``--port`` refuses through :class:`acpgen.errors.UsageError` (exit 2, one
``Error: `` line). The two ``--help`` assertions are **non-regression**, not
red-first: both hold before this task. The red-first proof is
``GuiDispatchTests``: before ``acpgen/gui.py`` existed, ``gui`` resolved to
``acpgen.cli._unimplemented`` and these assertions failed.
"""

import contextlib
import http.client
import io
import re
import socket
import tempfile
import threading
import unittest
from pathlib import Path

import support.staticscan as staticscan

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"

TITLE_RE = re.compile(r"<title>([^<]*)</title>")
H1_RE = re.compile(r"<h1>([^<]*)</h1>")
HEADING_RE = re.compile(r"<h([1-6])[ >]")
HREF_RE = re.compile(r'href="([^"]*)"')
#: A reference that would leave the document: a scheme or a protocol-relative
#: path in ``href``/``src``. V12 forbids an external URL on either page.
EXTERNAL_RE = re.compile(r'(?:href|src)="(?:[A-Za-z][A-Za-z0-9+.-]*:|//)')
#: The five V11 headers, lower-cased with their exact values.
V11_HEADERS = {
    "content-security-policy": "default-src 'none'",
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "no-referrer",
    "cache-control": "no-store",
}
#: V11 declares the HTML type for the two pages only.
HTML_TYPE = "text/html; charset=utf-8"
#: V10's method refusal carries exactly this allowlist.
ALLOW_VALUE = "GET, HEAD"
#: A token of the run, used to prove the run token is not the only token shape
#: the gate compares: an unrelated 32-hex value must be refused.
FOREIGN_TOKEN = "0" * 32
#: A text run longer than this cannot wrap inside a 320 px column without a
#: horizontal scrollbar, so no page may carry one (reflow proxy, V12).
MAX_TEXT_RUN = 60
#: Declarations that fix a width or carry a colour: V12 has no stylesheet, so
#: contrast and reflow come from the user agent's default rendering.
FIXED_WIDTH_TOKENS = ("style=", "<style", "width:", "width=")
COLOUR_TOKENS = ("color", "bgcolor", "<font", "rgb(", "hsl(")
TEXT_RE = re.compile(r">([^<>]+)<")


def _repo_on_path():
    import sys

    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))


def _gui():
    """Import ``acpgen.gui`` for the tests that need it."""

    _repo_on_path()
    from acpgen import gui

    return gui


def _run_main(argv):
    """Call ``acpgen.cli.main`` in process and capture both streams."""

    _repo_on_path()
    from acpgen import cli

    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def _start_server():
    """Bind an ephemeral loopback server and serve it in a background thread."""

    gui = _gui()
    server = gui.create_server(0)
    thread = threading.Thread(
        target=server.serve_forever,
        kwargs={"poll_interval": 0.01},
        name="acpgen-gui-test",
        daemon=True,
    )
    thread.start()
    return server, thread


def _stop_server(server, thread):
    """Shut the loop down, close the socket and join the serving thread."""

    server.shutdown()
    server.server_close()
    thread.join(timeout=10)


@contextlib.contextmanager
def _serving():
    """Run one server for the duration of the block."""

    server, thread = _start_server()
    try:
        yield server
    finally:
        _stop_server(server, thread)


def _probe(server, method, path, token=None, host=Ellipsis):
    """Send one request and return ``(status, headers, body)``.

    ``headers`` is lower-cased, so a header's absence is asserted the same way
    as its value. ``token=None`` sends the server's own run token, ``token=""``
    sends none, and any other value is sent verbatim. ``host`` defaults to the
    allowlisted ``127.0.0.1:<port>``; ``host=None`` omits the header entirely.
    """

    gui = _gui()
    if token is None:
        token = server.token
    target = path if not token else f"{path}?{gui.TOKEN_PARAM}={token}"
    if host is Ellipsis:
        skip_host, host_header = False, None
    elif host is None:
        skip_host, host_header = True, None
    else:
        skip_host, host_header = True, str(host)
    connection = http.client.HTTPConnection(gui.HOST_ADDRESS, server.port, timeout=10)
    try:
        connection.putrequest(method, target, skip_host=skip_host)
        if host_header is not None:
            connection.putheader("Host", host_header)
        connection.endheaders()
        response = connection.getresponse()
        headers = {name.lower(): value for name, value in response.getheaders()}
        body = response.read().decode("utf-8")
        return response.status, headers, body
    finally:
        connection.close()


def _pages():
    """The two route bodies, read from the renderers, keyed by path."""

    gui = _gui()
    return {gui.ROOT_PATH: gui.render_root(), gui.ABOUT_PATH: gui.render_about()}


def _heading_levels(page):
    """Every heading level of the page, in document order."""

    return [int(level) for level in HEADING_RE.findall(page)]


def _nav_block(page):
    """The single navigation element of the page."""

    start = page.index('<nav aria-label="Main">')
    end = page.index("</nav>", start)
    return page[start:end]


def _nav_hrefs(page):
    """Every link target of the navigation element, in document order."""

    return HREF_RE.findall(_nav_block(page))


def _longest_text_run(page):
    """The longest run of non-space characters in the page's text content."""

    text = " ".join(TEXT_RE.findall(page))
    runs = [run for run in re.split(r"\s+", text) if run]
    return max((len(run) for run in runs), default=0)


def _reflow_findings(page):
    """Every fixed-width or colour-bearing token of one page source."""

    lowered = page.lower()
    findings = [token for token in FIXED_WIDTH_TOKENS if token in lowered]
    findings.extend(token for token in COLOUR_TOKENS if token in lowered)
    if _longest_text_run(page) > MAX_TEXT_RUN:
        findings.append(f"text run longer than {MAX_TEXT_RUN}")
    return findings


class GuiDispatchTests(unittest.TestCase):
    """The red-first proof: ``gui`` is a real handler, not the default function."""

    def test_gui_resolves_to_a_real_handler_not_the_unimplemented_default(self):
        gui = _gui()
        from acpgen import cli

        spec = cli.COMMANDS["gui"]
        self.assertEqual(spec.module, "acpgen.gui")
        self.assertEqual(spec.attribute, "run_gui")
        module = cli._load_handler(spec)
        self.assertIsNotNone(module, "acpgen.gui must be importable by the CLI")
        handler = getattr(module, spec.attribute, None)
        self.assertTrue(callable(handler), "acpgen.gui must expose run_gui")
        self.assertIsNot(handler, cli._unimplemented)
        self.assertEqual(handler.__module__, "acpgen.gui")

    def test_the_cli_no_longer_reports_gui_as_unimplemented(self):
        code, out, err = _run_main(["gui", "--port", "0"])
        self.assertEqual(code, 2, "an out-of-range --port is usage misuse")
        self.assertEqual(out, "")
        self.assertNotIn("is not implemented in this build", err)
        self.assertTrue(err.startswith("Error: "), err)

    def test_help_lists_gui_and_the_port_option(self):
        # Non-regression, not red-first: both pages are correct before T5.
        code, out, err = _run_main(["--help"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("gui", out)
        self.assertIn("serve the loopback web front-end", out)
        code, out, err = _run_main(["gui", "--help"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("--port", out)
        self.assertIn("127.0.0.1", out)


class PortRefusalTests(unittest.TestCase):
    def test_out_of_range_port_prints_one_error_line_and_exits_two(self):
        for value in ("0", "-1", "65536", "70000"):
            with self.subTest(port=value):
                code, out, err = _run_main(["gui", "--port", value])
                self.assertEqual(code, 2)
                self.assertEqual(out, "", "the refusal goes to stderr only")
                lines = err.splitlines()
                self.assertEqual(len(lines), 1, err)
                self.assertTrue(lines[0].startswith("Error: "), lines[0])
                self.assertIn("--port", lines[0])
                self.assertIn("65535", lines[0])
                self.assertNotIn("Traceback", err)

    def test_a_non_numeric_port_is_argparse_misuse(self):
        code, out, err = _run_main(["gui", "--port", "eighty"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertTrue(err.splitlines()[0].startswith("usage: acpgen gui"), err)

    def test_the_port_range_comes_from_the_module_constants(self):
        gui = _gui()
        from acpgen import errors

        self.assertEqual(gui.MIN_PORT, 1)
        self.assertEqual(gui.MAX_PORT, 65535)
        self.assertEqual(gui.DEFAULT_PORT, 8734)
        self.assertEqual(gui.validate_port(gui.DEFAULT_PORT), 8734)
        for value in (0, 65536):
            with self.subTest(port=value):
                with self.assertRaises(errors.UsageError) as caught:
                    gui.validate_port(value)
                self.assertEqual(caught.exception.exit_code, 2)


class LiveProbeTests(unittest.TestCase):
    """The four curl-equivalent probes, in process, status first then body."""

    def test_the_four_curl_equivalent_probes(self):
        gui = _gui()
        with _serving() as server:
            status, _, body = _probe(server, "GET", gui.ROOT_PATH)
            self.assertEqual(status, 200)
            self.assertIn("<h1>", body)

            status, headers, body = _probe(server, "GET", gui.ABOUT_PATH)
            self.assertEqual(status, 200)
            self.assertEqual(headers.get("content-type"), HTML_TYPE)
            self.assertIn(gui.CONSTRUCTOR_LINE, body)

            status, headers, _ = _probe(server, "GET", "/not-a-route")
            self.assertEqual(status, 404)
            self.assertNotIn("allow", headers)
            self.assertEqual(headers.get("content-type"), gui.TEXT_CONTENT_TYPE)

            status, headers, _ = _probe(server, "POST", gui.ROOT_PATH)
            self.assertEqual(status, 405)
            self.assertEqual(headers.get("allow"), ALLOW_VALUE)

    def test_head_answers_the_same_headers_with_no_body(self):
        gui = _gui()
        with _serving() as server:
            for path in (gui.ROOT_PATH, gui.ABOUT_PATH):
                with self.subTest(path=path):
                    status, headers, body = _probe(server, "HEAD", path)
                    self.assertEqual(status, 200)
                    self.assertEqual(body, "")
                    self.assertEqual(headers.get("content-type"), HTML_TYPE)
                    self.assertGreater(int(headers["content-length"]), 0)


class HeaderTests(unittest.TestCase):
    def test_the_five_v11_headers_are_set_on_both_pages(self):
        gui = _gui()
        with _serving() as server:
            for method in ("GET", "HEAD"):
                for path in (gui.ROOT_PATH, gui.ABOUT_PATH):
                    with self.subTest(method=method, path=path):
                        status, headers, _ = _probe(server, method, path)
                        self.assertEqual(status, 200)
                        for name, value in V11_HEADERS.items():
                            self.assertEqual(headers.get(name), value, name)
                        self.assertEqual(headers.get("content-type"), HTML_TYPE)

    def test_no_response_announces_a_server_banner(self):
        gui = _gui()
        with _serving() as server:
            probes = (
                ("GET", gui.ROOT_PATH),
                ("GET", gui.ABOUT_PATH),
                ("GET", "/not-a-route"),
                ("POST", gui.ROOT_PATH),
            )
            for method, path in probes:
                with self.subTest(method=method, path=path):
                    status, headers, _ = _probe(server, method, path)
                    self.assertIn(status, (200, 404, 405), status)
                    self.assertNotIn("server", headers)
                    self.assertNotIn("x-powered-by", headers)

    def test_a_refusal_keeps_the_same_security_headers_and_a_generic_body(self):
        gui = _gui()
        with _serving() as server:
            status, headers, body = _probe(server, "GET", "/not-a-route")
            self.assertEqual(status, 404)
            for name, value in V11_HEADERS.items():
                self.assertEqual(headers.get(name), value, name)
            self.assertEqual(body, gui.refusal_body(404))
            for leak in (str(server.port), gui.HOST_ADDRESS, server.token, "Traceback"):
                self.assertNotIn(leak, body)


class GateOrderTests(unittest.TestCase):
    """The gate is Host, then method, then token, then path - in that order."""

    def test_a_foreign_host_is_refused_before_the_method_and_the_token(self):
        gui = _gui()
        with _serving() as server:
            status, _, body = _probe(
                server, "POST", gui.ROOT_PATH, token="", host="acpgen.example:8734"
            )
            self.assertEqual(status, 403)
            self.assertEqual(body, gui.refusal_body(403))

    def test_a_bad_method_is_refused_before_the_token(self):
        gui = _gui()
        with _serving() as server:
            status, headers, _ = _probe(server, "POST", gui.ROOT_PATH, token="")
            self.assertEqual(status, 405)
            self.assertEqual(headers.get("allow"), ALLOW_VALUE)

    def test_a_bad_token_is_refused_before_the_path(self):
        gui = _gui()
        with _serving() as server:
            status, _, _ = _probe(server, "GET", "/not-a-route", token="")
            self.assertEqual(status, 403)
            status, _, _ = _probe(server, "GET", "/not-a-route", token=FOREIGN_TOKEN)
            self.assertEqual(status, 403)

    def test_a_missing_host_header_is_refused(self):
        gui = _gui()
        with _serving() as server:
            status, _, _ = _probe(server, "GET", gui.ROOT_PATH, host=None)
            self.assertEqual(status, 403)

    def test_the_allowlisted_names_on_the_wrong_port_are_refused(self):
        gui = _gui()
        with _serving() as server:
            for host in ("127.0.0.1:1", "localhost:1", "127.0.0.1", "localhost"):
                with self.subTest(host=host):
                    status, _, _ = _probe(server, "GET", gui.ROOT_PATH, host=host)
                    self.assertEqual(status, 403)

    def test_both_allowlisted_names_on_the_bound_port_are_served(self):
        gui = _gui()
        with _serving() as server:
            for host in (f"127.0.0.1:{server.port}", f"localhost:{server.port}"):
                with self.subTest(host=host):
                    status, _, _ = _probe(server, "GET", gui.ROOT_PATH, host=host)
                    self.assertEqual(status, 200)

    def test_every_other_method_is_refused_with_the_allow_header(self):
        gui = _gui()
        with _serving() as server:
            for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS", "TRACE", "FOO"):
                with self.subTest(method=method):
                    status, headers, _ = _probe(server, method, gui.ROOT_PATH)
                    self.assertEqual(status, 405)
                    self.assertEqual(headers.get("allow"), ALLOW_VALUE)


class PageStructureTests(unittest.TestCase):
    """V12's ten properties, one subtest each, on both pages."""

    def test_both_pages_satisfy_the_ten_v12_properties(self):
        for path, page in _pages().items():
            with self.subTest(page=path, property="one static ASCII document, lang en"):
                self.assertTrue(page.isascii())
                self.assertTrue(page.startswith("<!DOCTYPE html>\n"))
                self.assertIn('<html lang="en">', page)
            with self.subTest(page=path, property="exactly one h1"):
                self.assertEqual(page.count("<h1>"), 1)
                self.assertEqual(page.count("</h1>"), 1)
                self.assertEqual(len(H1_RE.findall(page)), 1)
            with self.subTest(page=path, property="non-empty title equal to the h1"):
                titles = TITLE_RE.findall(page)
                self.assertEqual(len(titles), 1)
                self.assertTrue(titles[0].strip())
                self.assertEqual(titles[0], H1_RE.findall(page)[0])
            with self.subTest(page=path, property="exactly one main"):
                self.assertEqual(len(re.findall(r"<main[ >]", page)), 1)
                self.assertEqual(page.count("</main>"), 1)
            with self.subTest(page=path, property="one nav aria-label Main"):
                self.assertEqual(page.count('<nav aria-label="Main">'), 1)
                self.assertEqual(page.count("</nav>"), 1)
            with self.subTest(page=path, property="no skipped heading level"):
                levels = _heading_levels(page)
                self.assertEqual(levels[0], 1, "the document starts at h1")
                for previous, following in zip(levels, levels[1:]):
                    self.assertLessEqual(following, previous + 1)
            with self.subTest(page=path, property="no script"):
                self.assertNotIn("<script", page.lower())
            with self.subTest(page=path, property="no form"):
                self.assertNotIn("<form", page.lower())
            with self.subTest(page=path, property="no image"):
                self.assertNotIn("<img", page.lower())
                self.assertNotIn("<picture", page.lower())
            with self.subTest(page=path, property="no external URL"):
                self.assertEqual(EXTERNAL_RE.findall(page), [])
                self.assertNotIn("http://", page.lower())
                self.assertNotIn("https://", page.lower())

    def test_each_page_navigation_carries_exactly_one_link(self):
        pages = _pages()
        self.assert_navigation(pages["/"], "/about")
        self.assert_navigation(pages["/about"], "/")

    def assert_navigation(self, page, expected_target):
        """The nav carries exactly one link, and it points at ``expected_target``."""

        self.assertEqual(
            _nav_hrefs(page),
            [expected_target],
            f"the navigation must carry exactly one link to {expected_target}",
        )

    def test_the_nav_count_check_reddens_on_zero_and_on_two_links(self):
        root = _pages()["/"]
        anchor = re.search(r'<a href="/about">.*?</a>', root)
        self.assertIsNotNone(anchor, "the front page must link to /about")
        element = anchor.group(0)
        deleted = root.replace(element, "", 1)
        duplicated = root.replace(element, element + element, 1)

        self.assertEqual(_nav_hrefs(deleted), [])
        self.assertEqual(_nav_hrefs(duplicated), ["/about", "/about"])
        for variant, count in ((deleted, 0), (duplicated, 2)):
            with self.subTest(control=count):
                with self.assertRaises(AssertionError):
                    self.assert_navigation(variant, "/about")

    def test_the_about_page_carries_the_identity_block(self):
        gui = _gui()
        _repo_on_path()
        import acpgen

        identity = gui.identity()
        page = _pages()[gui.ABOUT_PATH]
        self.assertEqual(identity.version, acpgen.__version__)
        self.assertEqual(identity.name, gui.APP_NAME)
        self.assertEqual(identity.constructor, gui.CONSTRUCTOR_LINE)
        self.assertEqual(page.count(f"Name: {identity.name}"), 1)
        self.assertEqual(page.count(f"Version: {identity.version}"), 1)
        self.assertEqual(page.count(identity.constructor), 1)

    def test_the_constructor_line_is_byte_identical_to_the_authority(self):
        gui = _gui()
        authority = SPEC_PATH.read_text(encoding="utf-8")
        self.assertIn(
            gui.CONSTRUCTOR_LINE,
            authority,
            "the constructor line must be byte-identical to the specification",
        )
        self.assertEqual(gui.CONSTRUCTOR_LINE.count("Constructor:"), 1)


class TokenTests(unittest.TestCase):
    def test_one_token_per_run_from_secrets_token_hex(self):
        gui = _gui()
        first, second = gui.new_token(), gui.new_token()
        self.assertNotEqual(first, second)
        self.assertEqual(len(first), gui.TOKEN_BYTES * 2)
        self.assertTrue(re.fullmatch(r"[0-9a-f]+", first), first)

    def test_the_token_is_never_in_a_page_or_a_link(self):
        gui = _gui()
        with _serving() as server:
            self.assertNotIn(server.token, server.url.split("?")[0])
            for path in (gui.ROOT_PATH, gui.ABOUT_PATH):
                with self.subTest(path=path):
                    status, _, body = _probe(server, "GET", path)
                    self.assertEqual(status, 200)
                    self.assertNotIn(server.token, body)
                    for target in HREF_RE.findall(body):
                        self.assertNotIn(server.token, target)

    def test_the_startup_lines_print_the_url_once(self):
        gui = _gui()
        server = gui.create_server(0)
        try:
            lines = gui.startup_lines(server)
        finally:
            server.server_close()
        self.assertEqual(len(lines), 2)
        self.assertIn(server.url, lines[0])
        self.assertEqual(lines[0].count(server.token), 1)
        self.assertNotIn(server.token, lines[1])
        for line in lines:
            self.assertTrue(line.isascii())
            self.assertLessEqual(len(line), 80)


class ReflowProxyTests(unittest.TestCase):
    """A proxy for reflow: no stylesheet, no fixed width, no unbreakable run."""

    def test_neither_page_carries_an_inline_style_or_a_fixed_width(self):
        for path, page in _pages().items():
            with self.subTest(path=path):
                self.assertEqual(_reflow_findings(page), [])

    def test_the_reflow_proxy_reddens_on_a_fixed_width_copy(self):
        page = _pages()["/"]
        self.assertEqual(_reflow_findings(page), [])
        perturbed = page.replace("<main>", '<main style="width:960px">', 1)
        self.assertNotEqual(perturbed, page)
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "root.html"
            copy.write_text(perturbed, encoding="utf-8", newline="\n")
            findings = _reflow_findings(copy.read_text(encoding="utf-8"))
        self.assertTrue(findings, 'a copy carrying style="width:960px" must redden')
        self.assertIn("style=", findings)
        self.assertIn("width:", findings)

    def test_the_reflow_proxy_reddens_on_an_unbreakable_run(self):
        page = _pages()["/"]
        self.assertLessEqual(_longest_text_run(page), MAX_TEXT_RUN)
        broken = page.replace("</p>", "x" * 300 + "</p>", 1)
        self.assertGreater(_longest_text_run(broken), MAX_TEXT_RUN)
        self.assertIn(f"text run longer than {MAX_TEXT_RUN}", _reflow_findings(broken))

    def test_neither_page_carries_colour_bearing_markup(self):
        for path, page in _pages().items():
            with self.subTest(path=path):
                lowered = page.lower()
                for token in COLOUR_TOKENS:
                    self.assertNotIn(token, lowered)
                self.assertNotIn("style=", lowered)


class LifecycleTests(unittest.TestCase):
    def test_the_server_binds_127_0_0_1_and_never_reuses_the_address(self):
        gui = _gui()
        server = gui.create_server(0)
        try:
            self.assertEqual(server.server_address[0], "127.0.0.1")
            self.assertEqual(gui.HOST_ADDRESS, "127.0.0.1")
            self.assertIs(gui.LoopbackServer.allow_reuse_address, False)
            self.assertNotIn("0.0.0.0", server.url)
            self.assertNotIn("::", server.url)
            self.assertTrue(server.url.startswith("http://127.0.0.1:"), server.url)
        finally:
            server.server_close()

    def test_shutdown_leaves_no_listener_no_thread_and_a_refused_connect(self):
        gui = _gui()
        server, thread = _start_server()
        port = server.port
        status, _, _ = _probe(server, "GET", gui.ROOT_PATH)
        self.assertEqual(status, 200)
        _stop_server(server, thread)
        self.assertFalse(thread.is_alive(), "the serving thread must have ended")
        self.assertEqual(server.fileno(), -1, "the listening socket must be closed")
        with self.assertRaises(OSError):
            socket.create_connection((gui.HOST_ADDRESS, port), timeout=5)

    def test_no_route_reaches_a_command_and_no_browser_is_opened(self):
        gui = _gui()
        path = Path(gui.__file__)
        imported = staticscan.imported_modules(path)
        for forbidden in ("webbrowser", "subprocess"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, imported)
        for module in ("discovery", "deploy", "odt_api", "generate", "sqlgen", "odtgen", "oracledb"):
            with self.subTest(module=module):
                self.assertNotIn(f".{module}", imported)
        for call in ("webbrowser.open", "open"):
            with self.subTest(call=call):
                self.assertEqual(staticscan.calls(path, call), [])


if __name__ == "__main__":
    unittest.main()
