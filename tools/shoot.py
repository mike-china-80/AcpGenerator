"""Render the console's pages to PNG at the five reference widths (`R-OG-38.3`).

    python tools/shoot.py [--pages /,/launch,/providers] [--themes system,dark] [--out build/shots]
                          [--extra-css build/previews/themes/agentos.css] [--height 0]

A synthetic console (the suite's seeded fixture, no real run, no provider, no secret) is
started on loopback and each page is rendered with the headless Chrome or Edge the host
already has: no browser driver and no package to install. One file per page, theme and
width: ``<out>/<page>-<theme>-<width>.png``. The theme is chosen with ``?theme=<id>`` when
the page script reads it, so the tool also writes the choice into the page through
``--force-dark-mode`` for the two system schemes. A named palette is chosen by the
page's own ``?theme=<id>`` query (the picker's ids), which a screenshot cannot click.
A palette that is offered and not adopted (``agentos``) is rendered with
``--extra-css``: a tiny loopback proxy serves the console's own pages and appends that
file to ``app.css``, so nothing under ``orchestration/`` changes. ``{run}`` in a page
stands for the first seeded run. The capture is full height (``--height 0``, the
default) by width, so nothing below the fold is left out of the image.
"""

import argparse
import http.server
import os
import shutil
import subprocess
import sys
import tempfile
import threading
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
    str(Path.home() / ".local" / "bin" / "chromium"),
    os.environ.get("CHROME"),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "chromium-browser", "microsoft-edge",
)


def find_browser():
    """The first headless-capable browser this host has, or ``None``."""

    for candidate in CANDIDATES:
        if candidate and (Path(candidate).is_file() or shutil.which(candidate)):
            return candidate
    return None


def file_name(page, theme, width):
    slug = page.strip("/").replace("/", "-") or "runs"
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
    """``url`` with the picker's ``?theme=`` for a named palette, unchanged for system/dark."""

    if theme in ("system", "dark"):
        return url
    return url + ("&" if "?" in url else "?") + "theme=" + theme


class _Proxy(http.server.BaseHTTPRequestHandler):
    """Forward GETs to the console; append ``extra_css`` to the stylesheet."""

    upstream = ""
    extra_css = ""

    def do_GET(self):  # noqa: N802 - the stdlib's name
        request = urllib.request.Request(self.upstream + self.path)
        with urllib.request.urlopen(request, timeout=30) as reply:  # loopback only
            body = reply.read()
            status = reply.status
            kind = reply.headers.get("Content-Type", "application/octet-stream")
            csp = reply.headers.get("Content-Security-Policy")
        if self.path.split("?")[0].endswith("app.css") and self.extra_css:
            body = body + b"\n" + self.extra_css.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        if csp:
            self.send_header("Content-Security-Policy", csp)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def start_proxy(upstream, css_path):
    """A loopback proxy in a thread; ``(server, origin)``. The caller closes it."""

    handler = type("Proxy", (_Proxy,), {
        "upstream": upstream,
        "extra_css": Path(css_path).read_text(encoding="utf-8"),
    })
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def shoot(browser, url, target, width, scheme, height=HEIGHT):
    """One screenshot; the browser's exit status and the written file decide success."""

    profile = tempfile.mkdtemp(prefix="acp-shoot-")
    try:
        command = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--user-data-dir={profile}", f"--window-size={width},{height}",
            f"--screenshot={target}", "--virtual-time-budget=3000",
        ]
        if scheme == "dark":
            command.append("--force-dark-mode")
        subprocess.run(command + [url], check=False, timeout=60,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    return Path(target).is_file() and Path(target).stat().st_size > 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pages", default=",".join(DEFAULT_PAGES))
    parser.add_argument("--themes", default="system,dark",
                        help="system (light) or dark; a palette is rendered by its picker value")
    parser.add_argument("--widths", default=",".join(map(str, WIDTHS)))
    parser.add_argument("--out", default=str(ROOT / "build" / "shots"))
    parser.add_argument("--extra-css", default="",
                        help="a stylesheet appended to app.css (a theme offered, not adopted)")
    parser.add_argument("--height", type=int, default=0,
                        help="capture height in px; 0 is full height by width")
    args = parser.parse_args(argv)
    browser = find_browser()
    if browser is None:
        print("Error: no Chrome, Edge or Chromium found; set CHROME to its path.", file=sys.stderr)
        return 1

    import support.web_fixtures as fixtures

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    running = fixtures.RunningServer(runs=3, running=True, questions=True)
    failed = []
    proxy = None
    origin = running.origin
    if args.extra_css:
        proxy, origin = start_proxy(running.origin, args.extra_css)
    try:
        for page in args.pages.split(","):
            served = page.replace("{run}", running.run_ids[0])
            for theme in args.themes.split(","):
                for width in map(int, args.widths.split(",")):
                    target = out / file_name(page.replace("{run}", "run"), theme, width)
                    scheme = "dark" if theme == "dark" else "light"
                    if shoot(browser, themed(origin + served, theme), target, width, scheme,
                             page_height(width, args.height)):
                        print(target)
                    else:
                        failed.append(str(target))
    finally:
        if proxy is not None:
            proxy.shutdown()
        running.close()
    for name in failed:
        print(f"Error: no image written for {name}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
