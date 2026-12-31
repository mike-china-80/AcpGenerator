"""Read each client's real usage on this machine and write masked fixtures (R-OG-96.2, 96.5).

    python tools/read_usage.py [--out DIR] [--only claude,codex,...]

One file per client, ``<client>-<version>.txt`` under ``tests/fixtures/usage/``. A file states
its source and the client version, then the reading, or ``not run: <reason>``. Nothing is
invented: a client that cannot be read non-interactively, or is absent, says so.

The writer is an **allowlist**: a reading is rebuilt from closed fields (window label, used
percent, window length, reset *date*, plan name from a closed set, pay-as-you-go state). No
captured text is copied through, so an account id, email, token, home path, session id, exact
timestamp or reset identifier cannot reach a file. :func:`scan` is the independent check.

Windows and WSL: the probe runs the client found on ``PATH`` of the host it runs on (use
``wsl`` or ``cmd`` to run it on the other); the host is recorded as ``host: windows|linux``.
The openrouter, qwen and kimi cards have no client to run: they are recorded as ``not run``.
A Windows reading is written as ``<client>-<version>.windows.txt``, beside the Linux one.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestration import bridge  # noqa: E402

DEFAULT_OUT = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "usage"
CLIENTS = ("claude", "codex", "agy", "vibe", "ollama", "openrouter", "qwen", "kimi")
CARDS = {
    "openrouter": "a provider card with no client; its usage is a key-status HTTP read that needs a secret",
    "qwen": "a provider card with no client on this machine",
    "kimi": "a provider card with no client on this machine",
}
PLANS = ("free", "plus", "pro", "team", "business", "enterprise", "individual", "max")
TIMEOUT = 45

VERSION = re.compile(r"\d+(?:\.\d+){1,3}")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SAFE_LABEL = re.compile(r"^[A-Za-z][A-Za-z ()/-]{0,40}$")
MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


# --- the allowlist writer -------------------------------------------------------------------

def window_line(label, percent=None, minutes=None, reset_date=None):
    """One reading line from allowlisted fields; a field outside its shape is dropped."""

    parts = [label if isinstance(label, str) and SAFE_LABEL.match(label) else "window"]
    if isinstance(percent, (int, float)) and not isinstance(percent, bool) and 0 <= percent <= 100:
        parts.append(f"{percent:g}% used")
    if isinstance(minutes, int) and not isinstance(minutes, bool) and 0 < minutes < 10**6:
        parts.append(f"window {minutes} min")
    if isinstance(reset_date, str) and DATE.match(reset_date):
        parts.append(f"resets {reset_date}")
    return "; ".join(parts)


def plan_line(plan, payg=None):
    name = plan.lower() if isinstance(plan, str) else ""
    parts = ["plan " + (name if name in PLANS else "other")]
    if payg in (True, False):
        parts.append("pay-as-you-go " + ("on" if payg else "off"))
    return "; ".join(parts)


def render(host, source, version, lines=None, reason=None):
    """The whole fixture text: header, then the reading or ``not run: <reason>``."""

    version = version if isinstance(version, str) and VERSION.fullmatch(version) else "unknown"
    head = [f"source: {source}", f"client version: {version}", f"host: {host}"]
    if reason is not None:
        return "\n".join(head + [f"not run: {reason}"]) + "\n"
    return "\n".join(head + list(lines or ["reading: none reported"])) + "\n"


# --- the independent leak scan (R-OG-96.5) --------------------------------------------------

LEAKS = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "home path": re.compile(r"(?:/home/|/Users/|[A-Za-z]:[\\/]+Users[\\/]|/mnt/[a-z]/)", re.I),
    "uuid / session id": re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I),
    "token": re.compile(r"\b(?:sk-|ghp_|xox[a-z]-|Bearer\s)[\w.-]{6,}|\b[A-Za-z0-9_-]{32,}\b"),
    "exact timestamp": re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}|\b\d{2}:\d{2}:\d{2}\b|\b1[5-9]\d{8}\b"),
    "account / org / install id": re.compile(r"\b(?:account|org(?:anization)?|install(?:ation)?|environment|user)[ _-]?id\b", re.I),
}


def scan(text):
    """The names of the leak classes found in ``text`` (empty when clean)."""

    return [name for name, pattern in LEAKS.items() if pattern.search(text)]


# --- probes ---------------------------------------------------------------------------------

def host_name():
    return "windows" if sys.platform.startswith("win") else "linux"


def run(argv, stdin=None, timeout=TIMEOUT):
    """(returncode, stdout) of a child; never raises; stderr is dropped, never copied."""

    try:
        done = subprocess.run(argv, input=stdin, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError) as error:
        return None, type(error).__name__
    return done.returncode, done.stdout


def client_version(exe):
    code, out = run([exe, "--version"], timeout=20)
    match = VERSION.search(out or "") if code == 0 else None
    return match.group(0) if match else "unknown"


def month_date(month, day, year=None, today=None):
    """ISO date of a "Mon D[, YYYY]" reset; a year-less date is the next such day."""

    today = today or dt.date.today()
    try:
        date = dt.date(year or today.year, MONTHS[month], day)
        if year is None and date < today - dt.timedelta(days=1):
            date = date.replace(year=date.year + 1)
    except (KeyError, ValueError):
        return None
    return date.isoformat()


CLAUDE_LINE = re.compile(
    r"^(Current [A-Za-z ()]+?): (\d{1,3})% used.*?resets ([A-Z][a-z]{2}) (\d{1,2})(?:, (\d{4}))?")


def parse_claude(text, today=None):
    lines = []
    for raw in text.splitlines():
        match = CLAUDE_LINE.match(raw.strip())
        if match:
            label, percent, month, day, year = match.groups()
            lines.append(window_line(
                label, int(percent), reset_date=month_date(month, int(day), int(year) if year else None, today)))
    return lines


def probe_claude(exe):
    code, out = run([exe, "-p", "/usage"])
    if code is None:
        return None, f"the source could not be read: claude -p /usage, {out}"
    lines = parse_claude(out)
    if lines:
        return lines, None
    if "API key" in out or "not logged in" in out.lower() or "/login" in out:
        return ["reading: none reported (API key or signed out)"], None
    return None, "the source could not be read: claude -p /usage, no window line in its output"


def parse_codex(text):
    for raw in text.splitlines():
        try:
            message = json.loads(raw)
        except ValueError:
            continue
        if isinstance(message, dict) and message.get("id") == 2:
            limits = (message.get("result") or {}).get("rateLimits")
            if not isinstance(limits, dict):
                return ["reading: none reported"]
            lines = []
            for key in ("primary", "secondary"):
                window = limits.get(key)
                if not isinstance(window, dict):
                    continue
                reset = window.get("resetsAt")
                date = (dt.datetime.fromtimestamp(reset, dt.timezone.utc).date().isoformat()
                        if isinstance(reset, int) and not isinstance(reset, bool) and reset > 0 else None)
                lines.append(window_line(key, window.get("usedPercent"),
                                         window.get("windowDurationMins"), date))
            plan = limits.get("planType")
            if plan:
                lines.append(plan_line(plan))
            return lines or ["reading: none reported"]
    return None


def probe_codex(exe):
    requests = "\n".join(json.dumps(m) for m in (
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"clientInfo": {"name": "usage-probe", "version": "0"}}},
        {"jsonrpc": "2.0", "method": "initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "account/rateLimits/read"},
    )) + "\n"
    # stdin must stay open until the reply arrives, so feed it through a live pipe.
    try:
        child = subprocess.Popen([exe, "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace")
    except OSError as error:
        return None, f"the source could not be read: codex app-server, {type(error).__name__}"
    try:
        child.stdin.write(requests)
        child.stdin.flush()
        deadline = dt.datetime.now() + dt.timedelta(seconds=TIMEOUT)
        seen = ""
        while dt.datetime.now() < deadline:
            line = child.stdout.readline()
            if not line:
                break
            seen += line
            lines = parse_codex(seen)
            if lines is not None:
                return lines, None
    except OSError:
        pass
    finally:
        child.kill()
        child.wait()
    return None, "the source could not be read: codex app-server account/rateLimits/read, no reply"


def probe_console(name):
    """The console's own reader, the one behind "Read usage", rebuilt from closed fields."""

    reading = bridge.usage_reading({"agy": "google", "vibe": "mistral"}[name])
    lines = [window_line(window.get("name"), window.get("percent"),
                         reset_date=str(window.get("reset_at") or "")[:10])
             for window in reading["windows"]]
    if reading.get("plan"):
        lines.append(plan_line(reading["plan"], {"on": True, "off": False}.get(reading.get("payg"))))
    if lines:
        return lines, None
    said = str(reading.get("reason") or "").lower()
    signed_out = any(word in said for word in ("unauthorized", "missing", "not signed in", "log in", "sign in"))
    return None, "not signed in" if signed_out else "the source could not be read: the console's reader got no value"


def probe(name, exe):
    if name == "claude":
        return probe_claude(exe)
    if name == "codex":
        return probe_codex(exe)
    if name in ("agy", "vibe"):
        return probe_console(name)
    return None, "unsupported"


MODEL_NAME = re.compile(r"^[a-z0-9._-]{1,40}(?::[a-z0-9._-]{1,30})?$")


def probe_ollama():
    """The local models and the context served, from the loopback API (`R-OG-96.4`)."""

    found = bridge.ollama_probe()
    if found is None:
        return None, "the source could not be read: Ollama on loopback does not answer"
    names = [row["name"] for row in found["models"] if MODEL_NAME.match(row["name"])]
    served = [f"{row['name']} {int(row['context_length'])} tokens"
              for row in found["loaded"] if MODEL_NAME.match(row["name"])]
    return [f"models: {', '.join(names) or 'none listed'}",
            f"context served: {', '.join(served) or 'no model loaded'}",
            "allowance: none (local models)"], None


def read_one(name):
    """(version, text) of one client's fixture."""

    host = host_name()
    if name in CARDS:
        return "unknown", render(host, "none (card)", None, reason=CARDS[name])
    if name == "ollama":  # the API is what is read; no client binary is needed on the host
        lines, reason = probe_ollama()
        return "unknown", render(host, "ollama loopback /api/tags and /api/ps", None, lines=lines, reason=reason)
    exe = bridge.spawnable_executable(name)
    if not exe:
        return "unknown", render(host, f"{name} (not on PATH)", None, reason="not installed")
    version = client_version(exe)
    lines, reason = probe(name, exe)
    source = {"claude": "claude -p /usage", "codex": "codex app-server account/rateLimits/read",
              "agy": "the console's usage reader (agy)", "vibe": "the console's usage reader (vibe)"}.get(name, name)
    return version, render(host, source, version, lines=lines, reason=reason)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--only", default=",".join(CLIENTS))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    status = 0
    for name in [n for n in args.only.split(",") if n in CLIENTS]:
        version, text = read_one(name)
        leaks = scan(text)
        if leaks:  # defence in depth: the allowlist cannot emit these, but never write them
            print(f"{name}: refused, text matched {leaks}", file=sys.stderr)
            status = 1
            continue
        suffix = ".windows" if host_name() == "windows" else ""
        target = args.out / f"{name}-{version}{suffix}.txt"
        target.write_text(text, encoding="utf-8", newline="\n")
        print(f"{name}: wrote {target.name}")
    return status


if __name__ == "__main__":
    sys.exit(main())
