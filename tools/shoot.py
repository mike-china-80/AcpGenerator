"""Render the console's pages to PNG at the five reference widths (`R-OG-38.3`).

    python tools/shoot.py [--pages /,/launch,/providers] [--themes system,dark] [--out build/shots]
                          [--extra-css build/previews/themes/agentos.css] [--height 0]

A synthetic console (the suite's seeded fixture, no real run, no provider, no secret) is
started on loopback and each page is rendered with the headless Chrome or Edge the host
already has: no browser driver and no package to install. One file per page, theme and
width: ``<out>/<page>-<theme>-<width>.png``. The browser is driven over the DevTools
protocol with the standard library, because headless Chrome does not open a window
narrower than about 500 px: the width is emulated, and the ``window.innerWidth`` the page
saw is printed beside each file. The two system schemes (and reduced motion, with
``--reduced-motion``) are emulated media features. A named palette is chosen by the
page's own ``?theme=<id>`` query (the picker's ids), which a screenshot cannot click.
A palette that is offered and not adopted (``agentos``) is rendered with
``--extra-css``, and a script that sets up what a screenshot cannot reach (an opened
list, a clicked button) with ``--extra-js``: a tiny loopback proxy serves the console's
own pages and appends those files to ``app.css`` and ``app.js``, so nothing under
``orchestration/`` changes. ``--dump-dom`` also writes each page's DOM. ``{run}`` in a page
stands for the first seeded run. The capture is full height (``--height 0``, the
default) by width, so nothing below the fold is left out of the image.
"""

import argparse
import base64
import http.server
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

WIDTHS = (320, 768, 1024, 1440, 2560)
HEIGHT = 1600
#: Tall enough for the whole page at each width (a narrow page is a long one).
HEIGHT_BY_WIDTH = {320: 5200, 768: 3200, 1024: 2600, 1440: 2000, 2560: 1600}
DEFAULT_PAGES = ("/", "/launch", "/questions", "/providers", "/ollama", "/runs/{run}")
CANDIDATES = (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "chromium-browser", "microsoft-edge",
)


def find_browser():
    """The first headless-capable browser this host has, or ``None``."""

    mine = (str(Path.home() / ".local" / "bin" / "chromium"), os.environ.get("CHROME"))
    for candidate in mine + CANDIDATES:
        if candidate and (Path(candidate).is_file() or shutil.which(candidate)):
            return candidate
    return None


def file_name(page, theme, width):
    slug = re.sub(r'[/?*:"<>|\\]+', "-", page.strip("/")) or "runs"
    return f"{slug}-{theme}-{width}.png"


def missing_images(out, pages, themes=("system",), widths=WIDTHS):
    """The images a design owes (`R-OG-38.3`): one per page and width, none absent or empty."""

    out = Path(out)
    owed = [out / file_name(page, theme, width)
            for page in pages for theme in themes for width in widths]
    return [str(path) for path in owed if not path.is_file() or path.stat().st_size == 0]


def page_height(width, override=0):
    """The capture height: ``override`` when positive, else the table's, else :data:`HEIGHT`."""

    return override if override and override > 0 else HEIGHT_BY_WIDTH.get(width, HEIGHT)


def themed(url, theme):
    """``url`` with the picker's ``?theme=`` for a named palette, unchanged for system/dark.

    The query goes before the fragment: after a ``#`` the page would never receive it.
    """

    if theme in ("system", "dark"):
        return url
    parts = urllib.parse.urlsplit(url)
    query = parts.query + ("&" if parts.query else "") + "theme=" + theme
    return urllib.parse.urlunsplit(parts._replace(query=query))


class _Proxy(http.server.BaseHTTPRequestHandler):
    """Forward GETs to the console; append the extra text to the stylesheet and the script."""

    upstream = ""
    extra: dict = {}

    def do_GET(self):  # noqa: N802 - the stdlib's name
        request = urllib.request.Request(self.upstream + self.path)
        with urllib.request.urlopen(request, timeout=30) as reply:  # loopback only
            body = reply.read()
            status = reply.status
            kind = reply.headers.get("Content-Type", "application/octet-stream")
            csp = reply.headers.get("Content-Security-Policy")
        name = self.path.split("?")[0].rsplit("/", 1)[-1]
        if self.extra.get(name):
            body = body + b"\n" + self.extra[name].encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        if csp:
            self.send_header("Content-Security-Policy", csp)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def start_proxy(upstream, css_path="", js_path=""):
    """A loopback proxy in a thread; ``(server, origin)``. The caller closes it."""

    extra = {name: Path(path).read_text(encoding="utf-8")
             for name, path in (("app.css", css_path), ("app.js", js_path)) if path}
    handler = type("Proxy", (_Proxy,), {"upstream": upstream, "extra": extra})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


class DevTools:
    """One DevTools protocol session over a WebSocket (RFC 6455), standard library only.

    Args:
        url: the ``webSocketDebuggerUrl`` of a page target on loopback.
        timeout: seconds any single read may take.

    Raises:
        OSError: the browser closed the connection, refused it or did not answer in time.
        RuntimeError: the browser answered a command with an error.
    """

    def __init__(self, url, timeout=30):
        parts = urllib.parse.urlsplit(url)
        self.socket = socket.create_connection((parts.hostname, parts.port), timeout=timeout)
        self.stream = self.socket.makefile("rb")
        self.events = []
        self.last_id = 0
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        self.socket.sendall((
            f"GET {parts.path} HTTP/1.1\r\nHost: {parts.netloc}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n").encode("ascii"))
        status = self.stream.readline()
        while self.stream.readline() not in (b"\r\n", b""):
            pass
        if b" 101 " not in status:
            self.close()
            raise OSError(f"the browser refused the DevTools socket: {status!r}")

    def close(self):
        self.stream.close()
        self.socket.close()

    def _read(self, size):
        data = self.stream.read(size)
        if len(data) != size:
            raise OSError("the browser closed the DevTools socket")
        return data

    def _write_frame(self, opcode, payload):
        """One final, masked frame, as a client must send it."""

        size = len(payload)
        if size < 126:
            head = struct.pack("!BB", 0x80 | opcode, 0x80 | size)
        elif size < 1 << 16:
            head = struct.pack("!BBH", 0x80 | opcode, 0x80 | 126, size)
        else:
            head = struct.pack("!BBQ", 0x80 | opcode, 0x80 | 127, size)
        mask = os.urandom(4)
        masked = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
        self.socket.sendall(head + mask + masked)

    def _read_message(self):
        """The next text message, fragments joined, pings answered."""

        message = b""
        while True:
            first, second = self._read(2)
            opcode, size = first & 0x0F, second & 0x7F
            if size == 126:
                size = struct.unpack("!H", self._read(2))[0]
            elif size == 127:
                size = struct.unpack("!Q", self._read(8))[0]
            payload = self._read(size)
            if opcode == 0x8:
                raise OSError("the browser closed the DevTools socket")
            if opcode == 0x9:
                self._write_frame(0xA, payload)
            elif opcode in (0x0, 0x1):
                message += payload
                if first & 0x80:
                    return json.loads(message)

    def call(self, method, **params):
        """Send one command and return its result; events seen meanwhile are kept."""

        self.last_id += 1
        self._write_frame(0x1, json.dumps(
            {"id": self.last_id, "method": method, "params": params}).encode("utf-8"))
        while True:
            message = self._read_message()
            if message.get("id") == self.last_id:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error'].get('message')}")
                return message.get("result", {})
            self.events.append(message)

    def wait_for(self, event):
        """Block until ``event`` has been received."""

        while not any(message.get("method") == event for message in self.events):
            self.events.append(self._read_message())
        self.events.clear()

    def evaluate(self, expression):
        """The value of a JavaScript ``expression``; a promise is awaited."""

        reply = self.call("Runtime.evaluate", expression=expression,
                          awaitPromise=True, returnByValue=True)
        return reply["result"].get("value")


def debugger_url(profile, deadline=30):
    """The page target's socket of the browser that writes its port into ``profile``."""

    port_file = Path(profile) / "DevToolsActivePort"
    end = time.monotonic() + deadline
    while time.monotonic() < end:
        lines = port_file.read_text(encoding="ascii").split() if port_file.is_file() else []
        if lines:
            with urllib.request.urlopen(f"http://127.0.0.1:{lines[0]}/json/list", timeout=10) as reply:
                for target in json.load(reply):
                    if target.get("type") == "page":
                        return target["webSocketDebuggerUrl"]
        time.sleep(0.1)
    raise OSError("the browser did not open its DevTools port")


def media_features(scheme, reduced_motion):
    """The emulated media features of one capture."""

    return [{"name": "prefers-color-scheme", "value": scheme},
            {"name": "prefers-reduced-motion",
             "value": "reduce" if reduced_motion else "no-preference"}]


def render(page, url, target, width, scheme, height, reduced_motion, dump_dom):
    """Load ``url`` in ``page`` at an emulated width and write the PNG (and DOM).

    Returns the ``window.innerWidth`` the page saw.
    """

    page.call("Emulation.setDeviceMetricsOverride",
              width=width, height=height, deviceScaleFactor=1, mobile=False)
    page.call("Emulation.setEmulatedMedia", features=media_features(scheme, reduced_motion))
    page.call("Page.enable")
    page.call("Page.navigate", url=url)
    page.wait_for("Page.loadEventFired")
    # Scripts that fill the page after `load` get the time the console's refresh needs.
    page.evaluate("new Promise(done => setTimeout(done, 1500))")
    inner_width = page.evaluate("window.innerWidth")
    image = page.call("Page.captureScreenshot", format="png")["data"]
    Path(target).write_bytes(base64.b64decode(image))
    if dump_dom:
        Path(target).with_suffix(".html").write_text(
            page.evaluate("document.documentElement.outerHTML"), encoding="utf-8")
    return inner_width


def shoot(browser, url, target, width, scheme, height=HEIGHT, reduced_motion=False, dump_dom=False,
          environment=None):
    """One screenshot, the browser started with ``environment`` (``None``: this process's).

    Returns the ``window.innerWidth`` of the page, or ``None`` when no image could be
    written; the reason is printed on stderr.
    """

    profile = tempfile.mkdtemp(prefix="acp-shoot-")
    process = None
    try:
        process = subprocess.Popen([
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            f"--user-data-dir={profile}", "--remote-debugging-port=0", "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=environment)
        page = DevTools(debugger_url(profile))
        try:
            inner_width = render(page, url, target, width, scheme, height, reduced_motion, dump_dom)
            page.call("Browser.close")
        finally:
            page.close()
        return inner_width
    except (OSError, RuntimeError) as exc:
        print(f"Error: {url}: {exc}", file=sys.stderr)
        return None
    finally:
        if process is not None:
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        shutil.rmtree(profile, ignore_errors=True)


#: The pages the v2.9.10 screenshots owe: the list, the run pages of items 3 and 5, Providers, Launch.
V2910_PAGES = ("/", "/runs/{run}", "/runs/{run2}", "/runs/{run3}", "/providers", "/launch", "/ollama")
#: The click that opens the uncertain-step confirmation (item 5) on the third run's page.
V2910_CLICK = (
    "window.addEventListener('load', function () { var b = document.querySelector("
    "'[data-action=choose]'); if (b && !/runs$/.test(location.pathname)) { "
    "var m = document.getElementById('choose-model'); if (m) { m.value = 'claude-sonnet-5-5'; } "
    "b.click(); } });")


def v2910_build(root):
    """Seed the screenshots of v2.9.10 (items 2, 3, 5): a real temporary git repository for the
    delivered-by-hand run, an uncertain step, and one stored reading per state. No secret."""

    import subprocess
    from datetime import datetime, timedelta, timezone

    from orchestration import bridge
    from orchestration.state import Store
    from orchestration.views import WAITING_COMMIT_MARK

    workspace = Path(root).parent

    def git(*args):
        return subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
             *args], cwd=workspace, capture_output=True, text=True, check=True).stdout.strip()

    git("init", "-q", "-b", "main")
    (workspace / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "base")
    git("checkout", "-q", "-b", "task/v9")
    (workspace / "work.txt").write_text("merged by hand\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "task work")
    merged_tip = git("rev-parse", "HEAD")
    git("checkout", "-q", "main")
    git("merge", "-q", "--no-ff", "-m", "Merge task/v9", "task/v9")
    git("checkout", "-q", "-b", "task/v10")
    (workspace / "other.txt").write_text("not merged\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "other work")
    waiting_tip = git("rev-parse", "HEAD")
    store = Store(Path(root))
    try:
        steps = [("plan", []), ("implement", []), ("review", [])]
        by_hand = store.create("vibe", "Release v9: delivered by hand", steps, phase="dev")
        failed = store.create("vibe", "Release v10: delivery refused", steps, phase="dev")
        uncertain = store.create("vibe", "Release v11: implement is uncertain", steps,
                                 choices={"implement": ("vibe", "mistral-large-4-0")}, phase="dev")
        with store.write():
            store.db.execute("UPDATE steps SET status = 'passed' WHERE run_id IN (?, ?)", (by_hand, failed))
            store.db.execute("UPDATE steps SET status = 'passed' WHERE run_id = ? AND name = 'plan'", (uncertain,))
            store.db.execute("UPDATE steps SET status = 'uncertain' WHERE run_id = ? AND name = 'implement'",
                             (uncertain,))
        store.set_delivery_error(by_hand, f"Delivery refused: the tree was not clean.\n{WAITING_COMMIT_MARK}{merged_tip}")
        store.set_delivery_error(failed, f"Delivery refused: the tree was not clean.\n{WAITING_COMMIT_MARK}{waiting_tip}")
    finally:
        store.close()

    def stamp(delta):
        return (datetime.now(timezone.utc) - delta).strftime("%Y-%m-%dT%H:%M:%SZ")

    def window(percent, name, days=2):
        reset = (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {"name": name, "percent": percent, "reset": "", "reset_at": reset,
                "exhausted": percent == 100, "refused": ""}

    readings = {
        "anthropic": dict(windows=[window(73, "Current session", 0)], read_at=stamp(timedelta(minutes=12))),
        "openai": dict(windows=[window(100, "Weekly", 3)], read_at=stamp(timedelta(minutes=3))),
        "google": dict(windows=[window(40, "Gemini weekly limit", 5)], read_at=stamp(timedelta(days=2))),
        "mistral": dict(windows=[window(10, "5h window", 0)], read_at=stamp(timedelta(minutes=30)),
                        plan="Pro", payg="on"),
    }
    for slug, extra in readings.items():
        path = bridge.reading_path(Path(root), slug)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "version": bridge.READING_VERSION, "provider": slug, "source": bridge.SOURCE_CLI,
            "notices": [], "cli_version": "1.0", "reason": "", "plan": "", "payg": "", **extra}), encoding="utf-8")
    return [by_hand, failed, uncertain]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pages", default=",".join(DEFAULT_PAGES))
    parser.add_argument("--themes", default="system,dark",
                        help="system (light) or dark; a palette is rendered by its picker value")
    parser.add_argument("--widths", default=",".join(map(str, WIDTHS)))
    parser.add_argument("--out", default=str(ROOT / "build" / "shots"))
    parser.add_argument("--extra-css", default="",
                        help="a stylesheet appended to app.css (a theme offered, not adopted)")
    parser.add_argument("--extra-js", default="",
                        help="a script appended to app.js (to reach what a screenshot cannot)")
    parser.add_argument("--scenario", default="", choices=("", "v2910"),
                        help="v2910: the seed of the v2.9.10 screenshots (delivered by hand, an uncertain step, "
                             "one usage reading per state); its pages default to V2910_PAGES")
    parser.add_argument("--dump-dom", action="store_true", help="write each page's DOM too")
    parser.add_argument("--reduced-motion", action="store_true",
                        help="emulate prefers-reduced-motion: reduce")
    parser.add_argument("--height", type=int, default=0,
                        help="capture height in px; 0 is full height by width")
    args = parser.parse_args(argv)
    browser = find_browser()
    if browser is None:
        print("Error: no Chrome, Edge or Chromium found; set CHROME to its path.", file=sys.stderr)
        return 1

    # The fixtures' hermetic base empties the environment, which a browser needs to start.
    environment = dict(os.environ)
    import support.web_fixtures as fixtures

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.scenario == "v2910":
        running = fixtures.RunningServer(
            build=v2910_build, running=False, questions=False,
            ollama=fixtures.LoopbackOllama(fixtures.ollama_stub_answers()))
        if args.pages == ",".join(DEFAULT_PAGES):
            args.pages = ",".join(V2910_PAGES)
        if args.extra_js == "":
            click = Path(tempfile.mkdtemp(prefix="acp-v2910-")) / "click.js"
            click.write_text(V2910_CLICK, encoding="utf-8")
            args.extra_js = str(click)
    else:
        running = fixtures.RunningServer(runs=3, running=True, questions=True)
    failed = []
    proxy = None
    origin = running.origin
    if args.extra_css or args.extra_js:
        proxy, origin = start_proxy(running.origin, args.extra_css, args.extra_js)
    try:
        for page in args.pages.split(","):
            served = page.replace("{run}", running.run_ids[0])
            for number in (2, 3):
                if len(running.run_ids) >= number:
                    served = served.replace("{run%d}" % number, running.run_ids[number - 1])
            for theme in args.themes.split(","):
                for width in map(int, args.widths.split(",")):
                    target = out / file_name(
                        page.replace("{run}", "run").replace("{run2}", "run2").replace("{run3}", "run3"),
                        theme, width)
                    scheme = "dark" if theme == "dark" else "light"
                    seen = shoot(browser, themed(origin + served, theme), target, width, scheme,
                                 page_height(width, args.height), args.reduced_motion,
                                 args.dump_dom, environment)
                    if seen is None:
                        failed.append(str(target))
                    else:
                        print(f"{target} (window.innerWidth {seen})")
    finally:
        if proxy is not None:
            proxy.shutdown()
        running.close()
    for name in failed:
        print(f"Error: no image written for {name}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
