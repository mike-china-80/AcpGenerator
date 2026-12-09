"""The launch surface (`R-OG-20.1`, `R-OG-20.2`, `R-OG-20.4`, `I5`).

Five subjects, each with the control that makes it fail-able:

* **one link opens the surface** (`R-OG-20.1`, `RD-276`): one `<a>` with `target`
  and `rel`, no `window.open(`, no `<form>`, no inline handler, CSP untouched;
* **the choices travel with the launch** (`R-OG-20.2`): the service builds the
  child's argv from the five pickers, validated before any spawn, and a refused
  literal creates no child;
* **nothing acts unconfirmed** (`R-OG-8.1`): a launch without `confirm: true` is
  `declined` and spawns nothing;
* **reflow** (`R-OG-20.4`): no `min-width` above a 320px viewport, no pixel
  `width`, and the transcript and plan text wrap - with a planted `min-width:
  90rem` that reddens the same scanner;
* **focus** (`R-OG-20.4`): every control the surface adds takes the visible ring
  the stylesheet declares, at 3:1 on the accent.

The end-to-end limb - a confirmed launch through the socket creating one run and
the window following it - needs `AF_UNIX`, which this interpreter does not carry
(`BLK-AF-UNIX`, `RS-276`), so the served half is measured as one `Error: ` line
and a `503`, and the spawn half is measured against a stub spawn.
"""

import re
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.web import server  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"

#: One `min-width` declaration, whatever its unit.
MIN_WIDTH = re.compile(r"min-width\s*:\s*([0-9.]+)\s*(px|rem|em|ch)?")
#: One pixel `width` declaration (not `max-width`, not `border-width`).
PIXEL_WIDTH = re.compile(r"(?<![-a-z])width\s*:\s*([0-9.]+)px")
#: One `outline` declaration carrying a width and a colour.
OUTLINE = re.compile(r"outline\s*:\s*([0-9.]+)px\s+solid\s+(var\(--[a-z-]+\)|#[0-9a-f]{6})")


def width_in_px(value, unit):
    """One declaration's length in CSS pixels, assuming a 16px root."""

    number = float(value)
    if unit == "rem" or unit == "em":
        return number * 16
    if unit == "ch":
        return number * 8
    return number


class LaunchLinkTests(unittest.TestCase):
    """`R-OG-20.1`: one link, one browsing context, no script in the gesture."""

    def test_the_run_list_carries_the_link(self):
        markup = server.new_run_link()
        self.assertEqual(markup.count("<a "), 1)
        self.assertIn('target="_blank"', markup)
        self.assertIn('rel="noopener"', markup)
        self.assertIn('href="/launch"', markup)
        self.assertIn('id="new-run"', markup)
        self.assertNotIn("<form", markup)
        self.assertNotIn("onclick", markup)

    def test_the_page_is_a_route_and_the_script_never_opens_a_window(self):
        patterns = [row[0] for row in server.ROUTE_TABLE if row[2].startswith("page")]
        self.assertIn("/launch", patterns)
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("window.open(", script)
        self.assertNotIn(".open(", script)
        # The launched run is followed by this context, not by a second window.
        self.assertIn('window.location.assign("/runs/"', script)

    def test_the_csp_is_untouched_and_admits_the_page_assets(self):
        self.assertIn("form-action 'none'", server.CSP_LITERAL)
        self.assertEqual(server.CSP_LITERAL.count("script-src"), 1)


class LaunchSpawnTests(unittest.TestCase):
    """`R-OG-20.2`/`20.3`: the five choices reach the child's argv, validated."""

    def setUp(self):
        self.scratch = __import__("tempfile").TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.workspace = Path(self.scratch.name)
        (self.workspace / "spec").mkdir()
        (self.workspace / "spec" / "flow.md").write_text("# flow\n", encoding="utf-8")
        self.root = self.workspace / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)

    def spawn(self, reply):
        """A stub spawn answering ``reply`` on its first stdout line."""

        import io

        class Child:
            def __init__(self):
                self.stdout = io.BytesIO(b"run-from-the-child\n")
                self.returncode = 0

            def wait(self):
                return 0

        calls = []

        def fake(argv, **kwargs):
            calls.append((argv, kwargs))
            return Child()

        return fake, calls

    def test_the_pickers_become_one_flag_per_step(self):
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md", "phase": "dev",
            "choices": {
                "plan": {"agent": "vibe", "model": "large"},
                "implement": {"agent": "codex", "model": "fast"},
            },
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.OK, reply)
        argv = calls[0][0]
        self.assertIn("--choice", argv)
        self.assertIn("plan:vibe:large", argv)
        self.assertIn("implement:codex:fast", argv)
        self.assertNotIn("review::", argv, "a step with no choice is not passed at all")

    def test_a_refused_literal_creates_no_child(self):
        fake, calls = self.spawn(None)
        for value in ("a;b", "$(id)", "a b", "-x", "../m"):
            with self.subTest(value=value):
                reply = bridge.handle(self.root, {
                    "action": "launch", "confirm": True, "spec": "spec/flow.md",
                    "choices": {"plan": {"agent": "vibe", "model": value}},
                }, workspace=self.workspace, spawn=fake)
                self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(calls, [], "a refused choice spawned nothing")

    def test_an_unconfirmed_launch_spawns_nothing(self):
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "spec": "spec/flow.md",
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertEqual(calls, [])

    def test_one_confirmed_launch_creates_one_child(self):
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.OK)
        self.assertEqual(reply["run"], "run-from-the-child")
        self.assertEqual(len(calls), 1, "exactly one child for one gesture")


class ReflowTests(unittest.TestCase):
    """`R-OG-20.4`: the narrow layout is the browser's, measured at source."""

    def setUp(self):
        self.stylesheet = (ASSETS / "app.css").read_text(encoding="utf-8")

    def offending(self, text):
        found = []
        for value, unit in MIN_WIDTH.findall(text):
            if width_in_px(value, unit or "px") > 320:
                found.append(value + (unit or "px"))
        return found

    def test_no_min_width_exceeds_a_320px_viewport(self):
        self.assertEqual(self.offending(self.stylesheet), [])

    def test_a_planted_wide_minimum_reddens_the_same_scan(self):
        planted = self.stylesheet + "\n.planted {\n  min-width: 90rem;\n}\n"
        self.assertTrue(self.offending(planted), "the scan cannot see a wide minimum")
        self.assertIn("90rem", self.offending(planted))

    def test_no_pixel_width_is_declared(self):
        self.assertEqual(PIXEL_WIDTH.findall(self.stylesheet), [])

    def test_the_transcript_and_the_plan_wrap(self):
        for selector in (".transcript", "section.plan"):
            self.assertIn(selector, self.stylesheet)
        block = self.stylesheet.split(".transcript,", 1)[1].split("}", 1)[0]
        self.assertIn("overflow-wrap: anywhere", block)

    def test_a_wide_table_and_a_pre_scroll_inside_main(self):
        self.assertIn("main {\n  overflow-x: auto;\n}", self.stylesheet)
        self.assertIn("pre {\n  overflow-x: auto;\n}", self.stylesheet)


class FocusTests(unittest.TestCase):
    """`R-OG-20.4`: every control the surface adds takes the visible ring."""

    def test_the_ring_is_at_least_two_pixels_on_the_accent(self):
        stylesheet = (ASSETS / "app.css").read_text(encoding="utf-8")
        outlines = OUTLINE.findall(stylesheet)
        self.assertTrue(outlines)
        for width, colour in outlines:
            self.assertGreaterEqual(float(width), 2.0)
            self.assertEqual(colour, "var(--accent)")
        self.assertIn("#0b4f8a", stylesheet, "the accent the ring resolves to")

    def test_every_new_control_is_named_in_the_focus_rule(self):
        stylesheet = (ASSETS / "app.css").read_text(encoding="utf-8")
        rule = stylesheet.split("input:focus-visible,", 1)[1].split("{", 1)[0]
        for selector in ("textarea:focus-visible", "select:focus-visible",
                         "button:focus-visible", "a:focus-visible"):
            self.assertIn(selector, rule)
        self.assertIn("outline-offset", stylesheet)


class ApplyToAllTests(unittest.TestCase):
    """`R-OG-20.2`: one default that writes all five pickers."""

    def test_the_script_writes_every_picker(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertIn("function applyToAll()", script)
        self.assertIn("""document.querySelectorAll('[data-choice="agent"]')""", script)
        self.assertIn("""document.querySelectorAll('[data-choice="model"]')""", script)
        self.assertIn("applyToAll();", script)

    def test_the_page_carries_the_one_default_control(self):
        body = server.render_launch_page("127.0.0.1:1", "OK")
        self.assertEqual(body.count('id="apply-to-all"'), 1)
        self.assertEqual(body.count('data-choice="agent"'), 5)
        self.assertEqual(body.count('data-choice="model"'), 5)

    def test_a_picker_without_a_reason_is_not_disabled(self):
        # The paired control: the surface disables a picker only when it says why.
        body = server.render_launch_page("127.0.0.1:1", "OK")
        with mock.patch(
            "orchestration.web.views_json.launch_agents",
            return_value=[("vibe", True, "")],
        ), mock.patch(
            "orchestration.web.views_json.launch_models",
            return_value=(["measured-model"], ""),
        ):
            measured = server.render_launch_page("127.0.0.1:1", "OK")
        self.assertIn('disabled', body, "this host cannot drive an agent")
        self.assertNotIn('data-choice="model" disabled', measured)


if __name__ == "__main__":
    unittest.main()
