"""Screenshots of the v2.9.8 pages that need a seeded state (`R-OG-85`, `87`, `89`, `91`).

    python tools/shoot_v298.py [--out build/shots/v298] [--widths 390,1024,1440]

Seeds: a run whose delivery failed, a run with a 120-message transcript in two attempts, a run with a
failed step (the retry panel). Pages: the runs list, the failed-delivery run, the step page (first
page, last page), the retry panel, the Launch and Providers usage cards. Synthetic data only.
"""

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import shoot  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "build" / "shots" / "v298"))
    parser.add_argument("--widths", default="390,1024,1440")
    parser.add_argument("--themes", default="system,dark")
    args = parser.parse_args(argv)
    browser = shoot.find_browser()
    if browser is None:
        print("Error: no browser found.", file=sys.stderr)
        return 1
    import support.web_fixtures as fixtures
    from support import seed_replay
    from orchestration import transcripts
    from orchestration.state import Store

    ids = {}

    def build(root):
        ids["delivery"] = seed_replay.seed(root, "serial")
        ids["failed"] = seed_replay.seed(root, "failed")
        store = Store(root)
        try:
            store.set_delivery_error(
                ids["delivery"], "push refused: remote rejected the update (synthetic)\n"
                "waiting commit: 0123456789abcdef0123456789abcdef01234567")
            ids["pages"] = store.create("claude", "a long transcript", [("plan", [])])
            _step, attempt = store.claim(ids["pages"])
        finally:
            store.close()
        for number in (attempt,):
            path = transcripts.transcript_path(root, ids["pages"], "plan", number)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("\n".join(json.dumps({"result": f"synthetic message {n:03d}"})
                                      for n in range(1, 121)) + "\n", encoding="utf-8")

    running = fixtures.RunningServer(runs=0, build=build, running=False, questions=False)
    pages = {
        "runs": "/", "delivery-failed": f"/runs/{ids['delivery']}",
        "transcript-first": f"/runs/{ids['pages']}/steps/plan",
        "transcript-last": f"/runs/{ids['pages']}/steps/plan?page=3",
        "retry-panel": f"/runs/{ids['failed']}", "launch": "/launch", "providers": "/providers"}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ)
    failed = 0
    try:
        for name, path in pages.items():
            for theme in args.themes.split(","):
                for width in map(int, args.widths.split(",")):
                    target = out / f"{name}-{theme}-{width}.png"
                    seen = shoot.shoot(browser, shoot.themed(running.origin + path, theme), target, width,
                                       "dark" if theme == "dark" else "light", shoot.page_height(width, 0), False,
                                       False, environment)
                    failed += seen is None
                    print(target.name, seen)
    finally:
        running.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
