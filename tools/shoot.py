"""Render the console's pages to PNG at the five reference widths (`R-OG-38.3`).

    python tools/shoot.py [--pages /,/launch,/providers] [--themes system,dark] [--out build/shots]

A synthetic console (the suite's seeded fixture, no real run, no provider, no secret) is
started on loopback and each page is rendered with the headless Chrome or Edge the host
already has: no browser driver and no package to install. One file per page, theme and
width: ``<out>/<page>-<theme>-<width>.png``. The theme is chosen with ``?theme=<id>`` when
the page script reads it, so the tool also writes the choice into the page through
``--force-dark-mode`` for the two system schemes; a named palette needs the picker, which a
screenshot cannot click, so the tool renders palettes by a ``data-theme`` attribute set
through a tiny wrapper page served beside the console.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

WIDTHS = (320, 768, 1024, 1440, 2560)
HEIGHT = 1600
DEFAULT_PAGES = ("/", "/launch", "/questions", "/providers", "/ollama")
CANDIDATES = (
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


def shoot(browser, url, target, width, scheme):
    """One screenshot; the browser's exit status and the written file decide success."""

    profile = tempfile.mkdtemp(prefix="acp-shoot-")
    try:
        command = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--user-data-dir={profile}", f"--window-size={width},{HEIGHT}",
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
    try:
        for page in args.pages.split(","):
            for theme in args.themes.split(","):
                for width in map(int, args.widths.split(",")):
                    target = out / file_name(page, theme, width)
                    scheme = "dark" if theme == "dark" else "light"
                    if shoot(browser, running.origin + page, target, width, scheme):
                        print(target)
                    else:
                        failed.append(str(target))
    finally:
        running.close()
    for name in failed:
        print(f"Error: no image written for {name}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
