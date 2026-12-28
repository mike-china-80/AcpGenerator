"""Drive the replay of a seeded run in a real browser and shoot it (`R-OG-86`).

    python tools/drive_replay.py [--out build/shots/replay] [--widths 390,1024,1440]

Seeds the serial, parallel and failed runs of `tests/support/seed_replay.py` on a synthetic console, then
for each case, width and scheme: loads `/map?run=<id>`, sets the clock with the time bar, presses Play at x16
and Step forward, and records what the page said (`#rp-now`, `#rp-elapsed`, the lit nodes) beside the PNG.
Real input goes through the DevTools protocol (`Input.dispatchMouseEvent`, `Input.dispatchKeyEvent`).
"""

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import shoot  # noqa: E402

CASES = ("serial", "parallel", "failed")
STATE_JS = """JSON.stringify({now: document.getElementById('rp-now').textContent,
 elapsed: document.getElementById('rp-elapsed').textContent,
 lit: Array.from(document.querySelectorAll('#rp-flow .rp-lit')).map(n => n.getAttribute('data-ev')),
 pressed: document.getElementById('rp-play').getAttribute('aria-pressed'),
 overflow: document.documentElement.scrollWidth > window.innerWidth})"""


def click(page, selector):
    box = json.loads(page.evaluate(
        f"(function(){{var e=document.querySelector('{selector}');e.scrollIntoView({{block:'center'}});"
        "var r=e.getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2});})()"))
    for kind in ("mousePressed", "mouseReleased"):
        page.call("Input.dispatchMouseEvent", type=kind, x=box["x"], y=box["y"], button="left", clickCount=1)


def snap(page, path):
    Path(path).write_bytes(base64.b64decode(page.call("Page.captureScreenshot", format="png")["data"]))


def pause(page, seconds):
    page.evaluate(f"new Promise(done => setTimeout(done, {int(seconds * 1000)}))")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "build" / "shots" / "replay"))
    parser.add_argument("--widths", default="390,1024,1440")
    parser.add_argument("--schemes", default="light,dark")
    args = parser.parse_args(argv)
    browser = shoot.find_browser()
    if browser is None:
        print("Error: no browser found.", file=sys.stderr)
        return 1
    import support.web_fixtures as fixtures
    from support import seed_replay

    ids = {}

    def build(root):
        for case in CASES:
            ids[case] = seed_replay.seed(root, case)

    running = fixtures.RunningServer(runs=0, build=build, running=False, questions=False)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    report = []
    profile = tempfile.mkdtemp(prefix="acp-replay-")
    process = subprocess.Popen([
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
        f"--user-data-dir={profile}", "--remote-debugging-port=0", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ))
    try:
        page = shoot.DevTools(shoot.debugger_url(profile))
        page.call("Page.enable")
        for case in CASES:
            for width in map(int, args.widths.split(",")):
                for scheme in args.schemes.split(","):
                    page.call("Emulation.setDeviceMetricsOverride", width=width, height=1400,
                              deviceScaleFactor=1, mobile=width < 500)
                    page.call("Emulation.setEmulatedMedia", features=shoot.media_features(scheme, False))
                    page.call("Page.navigate", url=f"{running.origin}/map?run={ids[case]}")
                    page.wait_for("Page.loadEventFired")
                    pause(page, 1.0)
                    tag = f"{case}-{width}-{scheme}"
                    row = {"case": case, "width": width, "scheme": scheme,
                           "inner": page.evaluate("window.innerWidth")}
                    row["start"] = json.loads(page.evaluate(STATE_JS))
                    # A real drag-free input: the time bar by keyboard, then Play at x16, then Step forward.
                    page.evaluate("document.getElementById('rp-time').focus()")
                    for _ in range(3):
                        for kind in ("keyDown", "keyUp"):
                            page.call("Input.dispatchKeyEvent", type=kind, key="End", code="End",
                                      windowsVirtualKeyCode=35)
                    pause(page, 0.2)
                    row["after_end_key"] = json.loads(page.evaluate(STATE_JS))
                    page.evaluate("window.replayStateProbe = null")
                    click(page, '.rp-speed[data-speed="16"]')
                    page.evaluate("document.getElementById('rp-time').value = 0;"
                                  "document.getElementById('rp-time').dispatchEvent(new Event('input'))")
                    click(page, "#rp-play")
                    samples = []
                    for _ in range(4):
                        pause(page, 0.45)
                        samples.append(json.loads(page.evaluate(STATE_JS)))
                    row["playing"] = samples
                    pause(page, 1.0)
                    row["finished"] = json.loads(page.evaluate(STATE_JS))
                    click(page, "#rp-back")
                    row["after_back"] = json.loads(page.evaluate(STATE_JS))
                    click(page, "#rp-forward")
                    row["after_forward"] = json.loads(page.evaluate(STATE_JS))
                    # Mid-run frame for the picture: the clock at 60 s of 200.
                    page.evaluate("document.getElementById('rp-time').value = 600;"
                                  "document.getElementById('rp-time').dispatchEvent(new Event('input'))")
                    page.evaluate("document.getElementById('replay').scrollIntoView()")
                    pause(page, 0.3)
                    row["at_60s"] = json.loads(page.evaluate(STATE_JS))
                    snap(page, out / f"replay-{tag}.png")
                    report.append(row)
                    print(tag, row["inner"], row["at_60s"]["now"], "|", row["at_60s"]["elapsed"],
                          "overflow" if row["at_60s"]["overflow"] else "no sideways scroll")
        page.call("Browser.close")
        page.close()
    finally:
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
        shutil.rmtree(profile, ignore_errors=True)
        running.close()
    (out / "drive.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
