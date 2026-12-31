"""R-OG-96: usage is shown by ONE function everywhere, always a value or a sentence.

Red-first (P2-tests), item 2 of run 804a21a90a58 (L13). Five groups:

* a static scan: no code outside the one function formats a usage (with a plant);
* each client in each state (reported, none, signed out, unreadable, stale);
* the age of a reading, the reset date and the 100 percent case;
* a served-page test per place that shows usage, and the CLI ``usage`` command;
* the real client fixtures of ``tests/fixtures/usage/<client>-<version>.txt``: complete,
  and masked (with a planted leak that reddens the scan).
"""

import ast
import contextlib
import importlib.util
import io
import re
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import __main__ as console  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402
from orchestration.web.reader import ReadOnlyStore  # noqa: E402

_SPEC = importlib.util.spec_from_file_location("usage_tool", REPO_ROOT / "tools" / "read_usage.py")
read_usage = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(read_usage)

PACKAGE = REPO_ROOT / "orchestration"
FIXTURES = TESTS_DIR / "fixtures" / "usage"
ASSETS = PACKAGE / "web" / "assets"

AGENTS = ("claude", "codex", "agy", "vibe", "ollama")
CARDS = ("openrouter", "qwen", "kimi")
PROVIDER_OF = {"claude": "anthropic", "codex": "openai", "agy": "google", "vibe": "mistral"}

# --- the static scan -------------------------------------------------------------------------

#: What formats a usage for a person. A string constant (or JS literal) holding one of these,
#: outside ALLOWED, is a place that formats usage itself (R-OG-96).
FORMATTING = re.compile(r"% used|\bexhausted\b|Limit reached|pay-as-you-go|Pay-as-you-go|not reported", re.I)

#: ``(file relative to the repository, function)`` pairs that may format. The one function and
#: its helpers (``usage_*`` in views_json) are the only place; token usage is another thing.
ALLOWED_FUNCTIONS = {"usage_state", "usage_reason", "usage_text", "usage_sentence", "usage_line",
                     "reading_summary", "usage_level", "most_consumed_window"}
#: Parsers of what a client prints (bridge), token usage (transcripts), the prompt text of the
#: steps (backends) and the usage-limit stop of R-OG-37/38 (``wait_out_usage_limit``) are not
#: displays of a provider's usage.
ALLOWED_FILES = {"orchestration/transcripts.py", "orchestration/bridge.py", "orchestration/backends.py"}
ALLOWED_STOP = {"wait_out_usage_limit"}
#: Module-level constants of the one module (``NOT_REPORTED``, ``MODEL_NOT_REPORTED``).
ALLOWED_CONSTANTS = {"orchestration/web/views_json.py"}


def python_findings(source, relative):
    """``(relative, line, function)`` of every string constant that formats a usage."""

    if relative in ALLOWED_FILES:
        return []
    tree = ast.parse(source)
    findings = []

    def visit(node, function):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            function = node.name
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and FORMATTING.search(node.value):
            allowed = (function in ALLOWED_FUNCTIONS or function in ALLOWED_STOP
                       or (function is None and relative in ALLOWED_CONSTANTS))
            if not allowed and not _is_docstring(node, tree):
                findings.append((relative, node.lineno, function))
        for child in ast.iter_child_nodes(node):
            visit(child, function)

    visit(tree, None)
    return findings


def _is_docstring(node, tree):
    for parent in ast.walk(tree):
        body = getattr(parent, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and body[0].value is node:
            return True
    return False


def javascript_findings(source, relative):
    """Every JS line that builds a usage sentence itself (comments are skipped)."""

    return [(relative, number, None) for number, line in enumerate(source.splitlines(), 1)
            if FORMATTING.search(line) and not line.lstrip().startswith(("//", "*", "/*"))]


def scan():
    findings = []
    for path in sorted(PACKAGE.rglob("*.py")):
        relative = path.relative_to(REPO_ROOT).as_posix()
        findings += python_findings(path.read_text(encoding="utf-8"), relative)
    findings += javascript_findings((ASSETS / "app.js").read_text(encoding="utf-8"), "orchestration/web/assets/app.js")
    return findings


class OneFunctionFormatsUsage(unittest.TestCase):
    def test_nothing_outside_the_one_function_formats_a_usage(self):
        found = scan()
        self.assertEqual(found, [], "these places format a usage themselves; call views_json.usage_state: "
                         + ", ".join(f"{f}:{n} ({fn})" for f, n, fn in found))

    def test_a_planted_formatter_reddens_the_scan(self):
        plant = 'def card(window):\n    return f"{window}: {window}% used"\n'
        self.assertEqual(len(python_findings(plant, "orchestration/web/planted.py")), 1)
        self.assertEqual(len(javascript_findings('text(p, win.name + ": " + n + "% used");', "app.js")), 1)

    def test_the_function_itself_and_a_docstring_are_not_findings(self):
        allowed = 'def usage_state(name):\n    return "73% used"\n'
        docstring = 'def other():\n    """Says 73% used."""\n    return 1\n'
        self.assertEqual(python_findings(allowed, "orchestration/web/x.py"), [])
        self.assertEqual(python_findings(docstring, "orchestration/web/x.py"), [])


# --- each client in each state ------------------------------------------------------------------


def stamp(delta):
    return (datetime.now(timezone.utc) - delta).strftime("%Y-%m-%dT%H:%M:%SZ")


def reading(slug, *, windows=(), reason="", read_at=None, plan="", payg=""):
    return {"version": bridge.READING_VERSION, "provider": slug,
            "source": bridge.SOURCE_CLI if windows else bridge.NO_SOURCE,
            "read_at": read_at or stamp(timedelta(minutes=12)), "windows": list(windows),
            "notices": [], "cli_version": "1.0", "reason": reason, "plan": plan, "payg": payg}


def window(percent, reset_at="2026-01-03T13:00:00Z", name="5h window", exhausted=False):
    return {"name": name, "percent": percent, "reset": "", "reset_at": reset_at,
            "exhausted": exhausted or percent == 100, "refused": ""}


def providers(name):
    return PROVIDER_OF.get(name, name)


class EveryClientInEveryState(unittest.TestCase):
    def state(self, name, stored):
        readings = {} if stored is None else {providers(name): stored}
        return views_json.usage_state(name, readings)

    def assertSentence(self, state, label):
        text = state["text"]
        self.assertTrue(text and text.strip(), f"{label}: empty usage")
        self.assertNotEqual(text.strip().lower().rstrip("."), "not reported", f"{label}: a bare 'not reported'")
        self.assertNotIn("usage not reported", text.lower(), label)

    def test_no_reading_yet_is_a_sentence_for_every_client(self):
        for name in AGENTS + CARDS:
            with self.subTest(name):
                self.assertSentence(self.state(name, None), name)

    def test_an_unreadable_reading_is_a_sentence_naming_the_source(self):
        for name in ("claude", "codex", "agy", "vibe"):
            with self.subTest(name):
                state = self.state(name, "garbage")
                self.assertSentence(state, name)
                self.assertEqual(state["kind"], "reason")
                self.assertRegex(state["text"], r"could not be read|unreadable", name)

    def test_a_client_that_refuses_says_why_in_one_sentence(self):
        for name, reason in (("vibe", "not signed in"), ("claude", "not installed"), ("codex", "not signed in")):
            with self.subTest(name):
                state = self.state(name, reading(providers(name), reason=reason))
                self.assertEqual(state["kind"], "reason")
                self.assertIn(reason, state["text"].lower())
                self.assertSentence(state, name)

    def test_a_client_that_reports_no_usage_says_so(self):
        for name in ("ollama",) + CARDS:
            with self.subTest(name):
                self.assertSentence(self.state(name, None), name)

    def test_a_reported_value_carries_percent_window_reset_and_age(self):
        state = self.state("claude", reading("anthropic", windows=[window(73)]))
        self.assertEqual(state["kind"], "value")
        text = state["text"]
        for part in ("73% used", "5h window", "resets", "read 12 min ago"):
            self.assertIn(part, text)

    def test_a_reading_older_than_a_day_says_stale_and_its_age(self):
        stored = reading("anthropic", windows=[window(40)], read_at=stamp(timedelta(days=2)))
        text = self.state("claude", stored)["text"]
        self.assertIn("stale", text)
        self.assertIn("2 days ago", text)

    def test_a_fresh_reading_is_not_called_stale(self):
        self.assertNotIn("stale", self.state("claude", reading("anthropic", windows=[window(40)]))["text"])

    def test_a_window_at_100_percent_names_the_reset_and_what_the_console_does(self):
        text = self.state("codex", reading("openai", windows=[window(100)]))["text"]
        self.assertIn("Limit reached", text)
        self.assertRegex(text, r"stops this run|resumes")
        self.assertIn("resets", text)

    def test_vibe_shows_plan_and_pay_as_you_go_beside_the_authentication(self):
        text = self.state("vibe", reading("mistral", windows=[window(10)], plan="Pro", payg="on"))["text"]
        self.assertIn("plan Pro", text)
        self.assertIn("pay-as-you-go on", text)


# --- served places and the command line --------------------------------------------------------


class ServedPlaces(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        fixtures.write_host_state(self.root)

    def sentences(self, html):
        found = re.findall(r'<(?:p|span)[^>]*data-usage-sentence[^>]*>(.*?)</(?:p|span)>', html, re.S)
        return found

    def test_the_providers_page_has_a_sentence_in_every_card_without_a_reading(self):
        html = server.render_providers_page(
            views_json.host_snapshot(self.root), views_json.usage_readings(self.root),
            "127.0.0.1:1", "ENFORCED", service=(server.SERVICE_AVAILABLE, ""))
        cards = re.findall(r'<article[^>]*data-provider="([^"]+)"[^>]*>(.*?)</article>', html, re.S)
        self.assertGreaterEqual(len(cards), 7)
        for slug, card in cards:
            sentences = self.sentences(card)
            self.assertTrue(sentences, f"{slug}: no usage sentence on the card")
            for sentence in sentences:
                self.assertTrue(re.sub(r"<[^>]+>", "", sentence).strip(), f"{slug}: an empty usage")

    def test_the_launch_panel_has_a_line_for_every_agent_and_none_is_empty(self):
        agents = [(name, True, "") for name in AGENTS]
        html = server.agent_usage_panel(agents, {})
        for name in AGENTS:
            item = re.search(rf'<li data-agent-usage="{name}">(.*?)</li>', html, re.S)
            self.assertIsNotNone(item, name)
            text = re.sub(r"<[^>]+>", "", item.group(1)).replace(name, "", 1).strip()
            self.assertTrue(text, f"{name}: empty usage on Launch")

    def test_the_launch_panel_and_the_providers_card_say_the_same_sentence(self):
        stored = {"anthropic": reading("anthropic", windows=[window(73)])}
        panel = re.sub(r"<[^>]+>", "", server.agent_usage_panel([("claude", True, "")], stored))
        self.assertIn("73% used", panel)
        self.assertIn("read 12 min ago", panel)

    def test_the_ollama_page_shows_models_container_and_context_not_a_percent(self):
        html = server.render_ollama_page(views_json.host_snapshot(self.root), {}, "127.0.0.1:1", "ENFORCED").lower()
        self.assertNotIn("% used", html)
        for part in ("models", "container", "context"):
            self.assertTrue(part in html, f"the Ollama page does not show its {part}")

    def test_the_usage_command_prints_a_line_per_client_and_never_an_empty_one(self):
        workspace = Path(self.directory.name) / "ws"
        workspace.mkdir()
        (workspace / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = console.main(["usage"], workspace=workspace)
        self.assertEqual(code, 0, err.getvalue())
        self.assertEqual(err.getvalue(), "")
        lines = [line for line in out.getvalue().splitlines() if line.strip()]
        for name in AGENTS + CARDS:
            row = next((line for line in lines if line.split()[:1] == [name]), None)
            self.assertIsNotNone(row, f"no line for {name}: {lines}")
            self.assertTrue(row.split(None, 1)[1].strip("-:· "), f"{name}: an empty usage on the command line")

    def test_the_usage_command_is_listed_in_help(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            console.main(["--help"], workspace=Path(self.directory.name))
        self.assertIn("usage", out.getvalue())


class ClosedReasonsAndTheOtherPlaces(unittest.TestCase):
    def assertClosed(self, text):
        self.assertTrue(text.startswith(views_json.CLOSED_REASONS), text)

    def test_every_reason_starts_with_one_of_the_closed_sentences(self):
        for name in AGENTS + CARDS:
            with self.subTest(name):
                self.assertClosed(views_json.usage_state(name, {})["text"])
        for raw in ("Codex's app server answered something unreadable.", "vibe is not installed on this machine.",
                    "Please sign in.", "Authentication: api_key."):
            with self.subTest(raw):
                self.assertClosed(views_json.usage_state("codex", {"openai": reading("openai", reason=raw)})["text"])

    def test_a_stale_reading_without_a_figure_says_older_than(self):
        stored = reading("openai", reason="no rate limit", read_at=stamp(timedelta(days=3)))
        self.assertTrue(views_json.usage_state("codex", {"openai": stored})["text"].startswith("older than "))

    def test_a_stored_figure_is_shown_even_where_the_client_is_absent(self):
        stored = {"openai": reading("openai", windows=[window(40)])}
        self.assertEqual(views_json.usage_state("codex", stored, installed=False)["kind"], "value")
        self.assertIn("not installed", views_json.usage_state("codex", {}, installed=False)["text"])

    def test_the_full_window_names_its_reset_once(self):
        text = views_json.usage_state("codex", {"openai": reading("openai", windows=[window(100)])})["text"]
        self.assertEqual(text.count("resets 20"), 1, text)

    def test_the_run_page_draws_the_usage_of_the_agents_of_its_steps(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        store = Store(Path(directory.name) / ".acp-orchestrator")
        self.addCleanup(store.close)
        run_id = store.create("claude", "a request", [("plan", [])], phase="dev")
        reading_store = ReadOnlyStore(store.directory)
        self.addCleanup(reading_store.close)
        html = server.render_run_page(
            reading_store, run_id, "127.0.0.1:1", "ENFORCED",
            workspace=Path(directory.name), root=store.directory)
        item = re.search(r'<li data-agent-usage="claude">(.*?)</li>', html, re.S)
        self.assertIsNotNone(item)
        self.assertTrue(re.sub(r"<[^>]+>", "", item.group(1)).replace("claude", "", 1).strip())

    def test_launch_and_the_ollama_page_say_the_same_ollama_sentence(self):
        card = views_json.ollama({}, {}, {"version": "1", "models": [{"name": "m:1", "size": None,
                                                                      "quantization": None}], "loaded": []})
        sentence = views_json.usage_state("ollama", {}, ollama=card)["text"]
        panel = server.agent_usage_panel([("ollama", True, "")], {}, ollama=card)
        self.assertIn(server._escape(sentence), panel)
        self.assertIn("m:1", sentence)


# --- the real client fixtures --------------------------------------------------------------------

LEAKS = {
    "an email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "an sk- key": re.compile(r"\bsk-[A-Za-z0-9]"),
    "a bearer token": re.compile(r"Bearer\s+\S+", re.I),
    "a home path": re.compile(r"/home/|/Users/|C:\\Users\\", re.I),
    "a UUID": re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I),
    "an exact ISO timestamp": re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d"),
}


def leaks(text):
    return [label for label, pattern in LEAKS.items() if pattern.search(text)]


def client_fixtures():
    return sorted(path for path in FIXTURES.glob("*-*.txt") if re.fullmatch(r"[a-z]+-[\w.]+\.txt", path.name))


class RealClientFixtures(unittest.TestCase):
    def test_every_client_has_a_fixture_named_client_and_version(self):
        have = {path.name.split("-", 1)[0] for path in client_fixtures()}
        self.assertTrue(set(AGENTS + CARDS) <= have, f"missing: {sorted(set(AGENTS + CARDS) - have)}")

    def test_each_fixture_states_its_source_and_version_and_a_reading_or_a_reason(self):
        for path in client_fixtures():
            with self.subTest(path.name):
                text = path.read_text(encoding="utf-8")
                self.assertRegex(text, r"(?m)^source: \S")
                self.assertRegex(text, r"(?m)^client version: \S")
                self.assertTrue("not run: " in text or len(text.strip().splitlines()) > 3, "no output and no reason")
                if "not run: " in text:
                    reason = text.split("not run: ", 1)[1].strip()
                    self.assertTrue(reason, "'not run' without a reason")

    def test_no_fixture_leaks_an_identifier_or_a_secret(self):
        for path in client_fixtures():
            with self.subTest(path.name):
                self.assertEqual(leaks(path.read_text(encoding="utf-8")), [])
                self.assertEqual(read_usage.scan(path.read_text(encoding="utf-8")), [])

    def test_a_planted_leak_of_each_kind_reddens_the_scan(self):
        plants = {
            "an email": "user@example.org", "an sk- key": "sk-abc123", "a bearer token": "Bearer abc.def",
            "a home path": "/home/someone/.claude", "a UUID": "123e4567-e89b-12d3-a456-426614174000",
            "an exact ISO timestamp": "2026-12-28T12:00:01Z",
        }
        for label, plant in plants.items():
            with self.subTest(label):
                self.assertIn(label, leaks(f"source: x\n{plant}\n"))


if __name__ == "__main__":
    unittest.main()
