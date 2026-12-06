"""The loopback web front-end of acpgen (spec Part B section 20.2, increment L7).

``acpgen gui [--port 8734]`` serves two static pages, ``/`` and ``/about``, on
the literal ``127.0.0.1`` and nothing else. This module is the single declared
socket exception of the package: it is the only module that imports
``http.server``, ``socket``, ``socketserver`` or ``ssl``, and it imports no
``oracledb``, no ``discovery``, no ``deploy``, no ``odt_api``, no ``generate``,
no ``sqlgen`` and no ``odtgen`` (V15). The CLI reaches it lazily through
``acpgen.cli.COMMANDS``, so importing the parser still starts no socket.

The control set is the whole permitted surface (V7-V15):

- **V7 bind.** :data:`HOST_ADDRESS` is the literal ``127.0.0.1``; ``--port`` is
  range-checked by :func:`validate_port` into ``1..65535`` *before* the socket
  is created, and an out-of-range value is an :class:`acpgen.errors.UsageError`
  (exit 2, one ``Error: `` line). ``allow_reuse_address`` is ``False``, so a
  second run on a busy port fails instead of sharing it.
- **V8 Host, V9 token, V10 routes, V11 headers, V12 structure, V13 errors.**
  :func:`resolve_request` is the whole gate and applies it in one fixed order -
  ``Host``, then method, then token, then path - so every combination answers
  the same way: a foreign ``Host`` is 403 even when the method is wrong, a wrong
  method is 405 even without a token, and an unknown path is 403 without a
  token but 404 with one.
- **V14 no side effects.** No route reaches a command: the pages are built from
  constants, no handler opens a file, queries a database or spawns a process,
  and ``webbrowser.open`` is never called. The operator opens the printed URL.
- **V15 lifecycle.** The socket is closed in a ``finally``, so an interrupt
  leaves no listener: :meth:`socketserver.TCPServer.fileno` then reports ``-1``
  and a further connection is refused.

The token is the one value that must reach the operator and must never reach a
page: it is in the URL that :func:`startup_lines` prints once, and no rendered
page carries it or a link containing it (V9). That is why the navigation link of
``/`` is ``/about`` alone: following it in a browser answers 403 until the
operator appends the token, and the alternative - a token in a link - is
forbidden by V9.

Rendered contrast, fonts, zoom, 200 percent text, 320 px reflow, screen-reader
traversal and browser-side DNS-rebinding are not provable in process. They are
``BLK-WEB-RENDER`` (owner ``product_designer``) and this module claims none of
them; ``docs/tasks/L7.md`` records the limit.
"""

import hmac
import html
import http.server
import secrets
import socketserver
from typing import NamedTuple

from . import __version__, errors, presentation

APP_NAME = "AcpGenerator"
#: V12 writes this line byte for byte; a test reads it out of the authority.
CONSTRUCTOR_LINE = "Constructor: FPS Mobility and Transports - DBBI"

ROOT_PATH = "/"
ABOUT_PATH = "/about"
ROOT_TITLE = "AcpGenerator loopback front-end"
ABOUT_TITLE = "About AcpGenerator"

HOST_ADDRESS = "127.0.0.1"
HOST_NAMES = ("127.0.0.1", "localhost")
MIN_PORT = 1
MAX_PORT = 65535
DEFAULT_PORT = 8734
#: A port of ``0`` means "the operating system chooses" and is for the test
#: suite only: :func:`validate_port` refuses everything outside 1..65535, so the
#: CLI can never pass it.

TOKEN_PARAM = "token"
TOKEN_BYTES = 16
#: One second of granularity for the loop's own shutdown check; tests lower it.
POLL_INTERVAL = 0.5

STATUS_OK = 200
STATUS_FORBIDDEN = 403
STATUS_NOT_FOUND = 404
STATUS_METHOD_NOT_ALLOWED = 405

ALLOWED_METHODS = ("GET", "HEAD")
ALLOW_HEADER = ("Allow", "GET, HEAD")
#: The five V11 headers, set on every response, refusals included.
SECURITY_HEADERS = (
    ("Content-Security-Policy", "default-src 'none'"),
    ("X-Content-Type-Options", "nosniff"),
    ("X-Frame-Options", "DENY"),
    ("Referrer-Policy", "no-referrer"),
    ("Cache-Control", "no-store"),
)
HTML_CONTENT_TYPE = "text/html; charset=utf-8"
TEXT_CONTENT_TYPE = "text/plain; charset=utf-8"

URL_PREFIX = "Serving "
STOP_HINT = "Stop it with the interrupt key (Ctrl+C) in this terminal."


class Identity(NamedTuple):
    """The three values of the identity block, read from one declared source."""

    name: str
    version: str
    constructor: str


class Verdict(NamedTuple):
    """The gate's answer for one request: the status, and the route when served."""

    status: int
    path: str = ""


def identity():
    """Return the identity of section 20.2 V12: one name, one version, one line.

    ``version`` is the imported literal of :mod:`acpgen`, never a second copy of
    it, so the page cannot drift from ``acpgen --version`` (V3).
    """

    return Identity(APP_NAME, __version__, CONSTRUCTOR_LINE)


def identity_lines(identity_value):
    """Return the three identity lines of ``/about`` as label/value pairs."""

    return (
        f"Name: {identity_value.name}",
        f"Version: {identity_value.version}",
        identity_value.constructor,
    )


def validate_port(value):
    """Return ``value`` as a port number in ``1..65535``, or raise a usage error.

    Args:
        value: the ``--port`` argument, as an ``int`` or its string form.

    Returns:
        The port as an ``int``.

    Raises:
        acpgen.errors.UsageError: the value is not an integer in the range; the
            CLI reports it as usage misuse, exit 2, one ``Error: `` line.
    """

    try:
        port = int(value)
    except (TypeError, ValueError):
        raise errors.UsageError(
            "GUI_PORT_NOT_A_NUMBER",
            f"--port must be a number between {MIN_PORT} and {MAX_PORT}",
        ) from None
    if not MIN_PORT <= port <= MAX_PORT:
        raise errors.UsageError(
            "GUI_PORT_OUT_OF_RANGE",
            f"--port must be between {MIN_PORT} and {MAX_PORT}; got {port}",
        )
    return port


def new_token():
    """Return the one per-run request token of V9: 16 random bytes, hex encoded."""

    return secrets.token_hex(TOKEN_BYTES)


def _document(title, navigation, body):
    """Assemble one V12 document: one title, one h1, one nav, one main, no style.

    The ``<title>`` and the ``<h1>`` are the same argument, so V12's equality of
    the two cannot drift, and neither page carries a ``style``, a stylesheet, a
    script, a form or an image.
    """

    target, label = navigation
    return "\n".join(
        [
            "<!DOCTYPE html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="utf-8">',
            f"<title>{title}</title>",
            "</head>",
            "<body>",
            f"<h1>{title}</h1>",
            '<nav aria-label="Main">',
            f'<a href="{target}">{label}</a>',
            "</nav>",
            "<main>",
            *body,
            "</main>",
            "</body>",
            "</html>",
            "",
        ]
    )


def render_root():
    """Return the ``/`` document of V12: what the server is, and how to drive it."""

    return _document(
        ROOT_TITLE,
        (ABOUT_PATH, "About this application"),
        (
            "<h2>What this page is</h2>",
            "<p>AcpGenerator serves these two pages from the loopback address "
            "127.0.0.1 only.</p>",
            "<p>No page runs a command, reads conn.yaml, contacts a database "
            "or starts a process.</p>",
            "<h2>How to use it</h2>",
            "<p>Start the server with acpgen gui --port 8734 in its own "
            "terminal, open the URL it prints, and stop it with the "
            "interrupt key.</p>",
            "<p>Add the printed token to the address of the About page.</p>",
        ),
    )


def render_about():
    """Return the ``/about`` document of V12: the identity block, and nothing else."""

    lines = [
        f"<p>{html.escape(line)}</p>" for line in identity_lines(identity())
    ]
    return _document(ABOUT_TITLE, (ROOT_PATH, "Front page"), ("<h2>Application</h2>", *lines))


#: The two routes of V10; any other path answers 404 once the token is right.
ROUTES = {ROOT_PATH: render_root, ABOUT_PATH: render_about}


def refusal_body(status):
    """Return the generic body of V13: the status code and nothing else."""

    return f"{status}\n"


def _split_target(target):
    """Return ``(path, query)`` of one request target, without importing urllib."""

    base = str(target).split("#", 1)[0]
    path, _, query = base.partition("?")
    return path, query


def _host_allowed(host, port):
    """True when ``host`` names the loopback address on the port actually bound."""

    if not host:
        return False
    name, separator, port_text = str(host).strip().rpartition(":")
    if not separator:
        return False
    if name.strip("[]").lower() not in HOST_NAMES:
        return False
    return port_text == str(port)


def _token_matches(query, expected_token):
    """True when the query carries the run token, compared in constant time (V9)."""

    candidate = ""
    for pair in str(query).split("&"):
        name, _, value = pair.partition("=")
        if name == TOKEN_PARAM:
            candidate = value
            break
    if not candidate:
        return False
    supplied = candidate.encode("utf-8", "replace")
    return hmac.compare_digest(supplied, expected_token.encode("utf-8"))


def resolve_request(method, host, target, expected_token, port):
    """Return the :class:`Verdict` of one request, in the order Host, method, token, path.

    Args:
        method: the request method as received.
        host: the ``Host`` header value, or ``None`` when the request has none.
        target: the request target as received, for example ``/about?token=...``.
        expected_token: the token of this run.
        port: the port actually bound.

    Returns:
        ``STATUS_OK`` with the route for one of the two served shapes, otherwise
        ``STATUS_FORBIDDEN`` (Host or token), ``STATUS_METHOD_NOT_ALLOWED`` or
        ``STATUS_NOT_FOUND``. The order is the contract: a caller never learns
        that a path exists when its token was wrong.
    """

    if not _host_allowed(host, port):
        return Verdict(STATUS_FORBIDDEN)
    if method not in ALLOWED_METHODS:
        return Verdict(STATUS_METHOD_NOT_ALLOWED)
    path, query = _split_target(target)
    if not _token_matches(query, expected_token):
        return Verdict(STATUS_FORBIDDEN)
    if path not in ROUTES:
        return Verdict(STATUS_NOT_FOUND)
    return Verdict(STATUS_OK, path)


class _LoopbackHandler(http.server.BaseHTTPRequestHandler):
    """One request, routed through the gate and answered with the V11 headers."""

    def do_GET(self):
        """Serve a ``GET`` through the gate."""

        self._serve()

    def do_HEAD(self):
        """Serve a ``HEAD`` through the gate: the same headers, no body."""

        self._serve()

    def __getattr__(self, name):
        """Send every other verb to the gate, so an undeclared method answers 405.

        :meth:`http.server.BaseHTTPRequestHandler.handle_one_request` looks the
        method up as ``do_<METHOD>``; without this fallback an undeclared verb
        would answer the standard library's 501 and break V10's 405 rule.
        """

        if name.startswith("do_"):
            return self._serve
        raise AttributeError(name)

    def _serve(self):
        """Resolve the request and write the answer."""

        verdict = resolve_request(
            self.command,
            self.headers.get("Host"),
            self.path,
            self.server.token,
            self.server.port,
        )
        self._respond(verdict)

    def _respond(self, verdict):
        """Write the status, the headers and, unless this is a ``HEAD``, the body."""

        if verdict.status == STATUS_OK:
            body = ROUTES[verdict.path]().encode("ascii")
            content_type = HTML_CONTENT_TYPE
        else:
            body = refusal_body(verdict.status).encode("ascii")
            content_type = TEXT_CONTENT_TYPE
        self.send_response(verdict.status)
        for name, value in SECURITY_HEADERS:
            self.send_header(name, value)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if verdict.status == STATUS_METHOD_NOT_ALLOWED:
            self.send_header(*ALLOW_HEADER)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_response(self, code, message=None):
        """Write the status line and ``Date`` only: V11 allows no ``Server`` banner."""

        self.log_request(code)
        self.send_response_only(code, message)
        self.send_header("Date", self.date_time_string())

    def log_message(self, format, *args):
        """Write no request log: the console carries the two startup lines only."""

        return


class LoopbackServer(socketserver.ThreadingTCPServer):
    """The loopback server of V7, V8 and V15: one run token, no address reuse."""

    allow_reuse_address = False
    daemon_threads = True

    def __init__(self, port, token):
        self.token = str(token)
        super().__init__((HOST_ADDRESS, int(port)), _LoopbackHandler)

    @property
    def port(self):
        """The port actually bound; the system picks it when ``port`` is 0."""

        return self.server_address[1]

    @property
    def url(self):
        """The one URL the startup line prints: loopback host, bound port, token."""

        return f"http://{HOST_ADDRESS}:{self.port}/?{TOKEN_PARAM}={self.token}"


def create_server(port):
    """Bind the loopback server on ``port`` with a fresh token for this run."""

    return LoopbackServer(port, new_token())


def startup_lines(server):
    """Return the two startup console lines: the URL once, then how to stop it.

    Both lines pass :func:`acpgen.presentation.assert_line`, so the ASCII and
    80-column rules of section 5.2 items 5 and 8 hold for the one surface this
    command prints; a token or port shape that broke them would raise instead of
    writing a line.
    """

    return (
        presentation.assert_line(f"{URL_PREFIX}{server.url}"),
        presentation.assert_line(STOP_HINT),
    )


def run_gui(args):
    """Serve the loopback front-end on ``args.port`` until the operator interrupts it.

    Args:
        args: the parsed command namespace; only ``port`` is read.

    Returns:
        ``0`` once the loop has stopped.

    Raises:
        acpgen.errors.UsageError: ``--port`` is out of range or not a number.
    """

    port = validate_port(getattr(args, "port", DEFAULT_PORT))
    server = create_server(port)
    try:
        presentation.emit_lines(startup_lines(server))
        server.serve_forever(POLL_INTERVAL)
    finally:
        server.server_close()
    return errors.EXIT_OK
