"""The Launch page shows what will run by default (`R-OG-62`, `R-OG-60.1` order)."""

import glob
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration.web import server  # noqa: E402

APP_JS = REPO_ROOT / "orchestration" / "web" / "assets" / "app.js"
STEPS = ("plan", "plan-review", "implement", "review", "validate")
AGENTS = [("claude", True, ""), ("vibe", True, ""), ("codex", False, "the codex executable is not on PATH")]


def page():
    with mock.patch("orchestration.web.views_json.launch_agents", return_value=AGENTS):
        return server.render_launch_page("127.0.0.1:1", "OK")


class ServedDefaultsTests(unittest.TestCase):
    def setUp(self):
        self.body = page()

    def test_the_title_is_carried_once(self):
        """R-OG-62.4: the h1 holds `Launch a run` and no second heading repeats it."""

        headings = re.findall(r"<h[1-6][^>]*>([^<]*)</h[1-6]>", self.body)
        self.assertEqual(headings.count("Launch a run"), 1)

    def test_one_agent_and_model_selector_before_advanced_with_its_default_named(self):
        self.assertEqual(self.body.count('id="agent-all"'), 1)
        self.assertEqual(self.body.count('id="model-all"'), 1)
        self.assertLess(self.body.index('id="agent-all"'), self.body.index('id="launch-advanced"'))
        self.assertIn('<option value="claude" selected>claude (default)</option>', self.body)
        self.assertIn("Default: claude · claude-sonnet-5-5 (default).", self.body)

    def test_every_other_default_is_named_without_opening_advanced(self):
        summary = self.body[self.body.index("data-launch-summary"):]
        for label, value in (("Request", "the spec file spec/orchestrator_gui.md"), ("Phase", "dev"),
                             ("Developers at once", "20"), ("Delivery", "merge and release at the end"),
                             ("Branch", "task/&lt;id&gt;, derived by the console from the request")):
            with self.subTest(field=label):
                self.assertIn(f"<dt>{label}</dt><dd", summary)
                self.assertIn(f">{value}</dd>", summary)
        self.assertIn('id="launch-spec" value="orchestrator_gui.md"', self.body)

    def test_with_the_toggle_on_the_per_step_selectors_are_hidden_and_disabled(self):
        self.assertIn('<input type="checkbox" id="apply-to-all" checked>', self.body)
        self.assertIn("Same model for all steps", self.body)
        self.assertIn('<fieldset class="step-picker" id="step-picker" hidden disabled>', self.body)
        self.assertNotIn("Apply to all five steps", self.body)

    def test_the_summary_names_the_pair_and_never_a_count_of_choices(self):
        self.assertIn("all five steps: claude · claude-sonnet-5-5", self.body)
        self.assertNotIn("choices set", self.body)
        self.assertNotIn("the defaults of each step", self.body)
        self.assertNotRegex(self.body, r"\d+ choices?")

    def test_advanced_comes_before_the_summary_and_the_launch_control(self):
        """R-OG-60.1."""

        advanced = self.body.index('id="launch-advanced"')
        summary = self.body.index("data-launch-summary")
        launch = self.body.index('data-action="launch"')
        self.assertLess(advanced, summary)
        self.assertLess(summary, launch)


class AllowanceWarningTests(unittest.TestCase):
    """R-OG-60.1: a stub agent at 100 percent raises the warning, one below it does not."""

    def served(self, percent):
        window = {"name": "Current session", "percent": percent, "reset": "", "reset_at": "",
                  "exhausted": percent >= 100, "refused": "", "in_range": True}
        summary = {"windows": [window], "notices": [], "reason": "", "cli_version": "1",
                   "source": "stub", "read_at": ""}
        with mock.patch("orchestration.web.views_json.launch_agents", return_value=AGENTS), \
                mock.patch("orchestration.web.views_json.usage_readings",
                           return_value={"anthropic": {}}), \
                mock.patch("orchestration.web.views_json.reading_summary",
                           side_effect=lambda reading, slug: summary if slug == "anthropic" else None):
            return server.render_launch_page("127.0.0.1:1", "OK", root="/nonexistent")

    def test_an_agent_with_no_allowance_left_raises_the_warning(self):
        body = self.served(100)
        self.assertIn('data-allowance-full="claude"', body)
        self.assertIn("Warning: claude has no allowance left in its current window.", body)
        self.assertNotIn('data-allowance-warning role="status" hidden', body)

    def test_an_agent_below_it_raises_none(self):
        body = self.served(60)
        self.assertIn('data-allowance-full=""', body)
        self.assertIn('data-allowance-warning role="status" hidden', body)

    def test_the_script_raises_it_for_a_chosen_agent_only(self):
        script = APP_JS.read_text(encoding="utf-8")
        self.assertIn('box.getAttribute("data-allowance-full")', script)
        self.assertIn("function warnAllowance(box)", script)


class SummaryWordsTests(unittest.TestCase):
    def test_equal_pairs_are_grouped(self):
        steps = [(step, "claude", "sonnet") for step in STEPS]
        self.assertEqual(server.steps_summary(steps), "all five steps: claude · sonnet")

    def test_a_step_changed_gets_its_own_pair(self):
        steps = [(step, "claude", "sonnet") for step in STEPS]
        steps[3] = ("review", "vibe", "")
        self.assertEqual(
            server.steps_summary(steps),
            "plan, plan-review, implement, validate: claude · sonnet; "
            "review: vibe · model chosen by vibe")

    def test_a_model_the_agent_chooses_says_so_with_its_name(self):
        self.assertEqual(server.pair_words("agy", ""), "agy · model chosen by agy")


HARNESS = r"""
const fs = require('fs');
const source = fs.readFileSync(process.argv[2], 'utf8');
const input = JSON.parse(process.argv[3]);
const start = source.indexOf('  function sameForAll()');
const mid = source.indexOf('  /* `R-OG-20.6`: the closed section posts nothing');
const sumStart = source.indexOf('  var NUMBER_WORDS');
const sumEnd = source.indexOf('  /* `R-OG-60.1`: warn when a chosen agent');
function field(value, attrs) {
  return { value: value, getAttribute: function (name) { return attrs[name] || null; } };
}
const controls = [];
input.steps.forEach(function (step) {
  controls.push(field(input.own[step][0], { 'data-step': step, 'data-choice': 'agent' }));
  controls.push(field(input.own[step][1], { 'data-step': step, 'data-choice': 'model' }));
});
const els = {
  'apply-to-all': { checked: input.same },
  'agent-all': field(input.pair[0], {}),
  'model-all': field(input.pair[1], {})
};
const document = {
  getElementById: function (id) { return els[id] || null; },
  querySelectorAll: function () { return controls; }
};
function text() {}
eval(source.slice(start, mid) + source.slice(sumStart, sumEnd) +
  '\nglobalThis.out = { choices: stepChoices(), summary: stepsSummary() };');
console.log(JSON.stringify(globalThis.out));
"""


def find_node():
    found = shutil.which("node")
    if found:
        return found
    installs = sorted(glob.glob("/home/*/.nvm/versions/node/*/bin/node"))
    return installs[-1] if installs else None


@unittest.skipUnless(find_node(), "node is not installed")
class ScriptChoiceTests(unittest.TestCase):
    def run_script(self, same, pair, own=None):
        own = own or {step: ["codex", "gpt-x"] for step in STEPS}
        payload = {"steps": list(STEPS), "same": same, "pair": pair, "own": own}
        with tempfile.TemporaryDirectory() as scratch:
            harness = Path(scratch) / "harness.js"
            harness.write_text(HARNESS, encoding="utf-8")
            done = subprocess.run([find_node(), str(harness), str(APP_JS), json.dumps(payload)],
                                  capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr[-500:])
        return json.loads(done.stdout)

    def test_with_the_toggle_on_the_launch_gives_the_one_pair_to_every_step(self):
        """R-OG-62.2: the per-step values are ignored and the one pair goes to every step."""

        out = self.run_script(True, ["claude", "sonnet"])
        self.assertEqual(sorted(out["choices"]), sorted(STEPS))
        for step in STEPS:
            self.assertEqual(out["choices"][step], {"agent": "claude", "model": "sonnet"})
        self.assertEqual(out["summary"], "all five steps: claude · sonnet")

    def test_with_the_toggle_off_each_step_is_read_and_the_summary_groups(self):
        own = {step: ["claude", "sonnet"] for step in STEPS}
        own["review"] = ["vibe", ""]
        out = self.run_script(False, ["claude", "sonnet"], own)
        self.assertEqual(out["choices"]["review"], {"agent": "vibe", "model": ""})
        self.assertEqual(
            out["summary"],
            "plan, plan-review, implement, validate: claude · sonnet; "
            "review: vibe · model chosen by vibe")

    def test_the_script_and_the_server_write_the_same_words(self):
        out = self.run_script(True, ["claude", ""])
        steps = [(step, "claude", "") for step in STEPS]
        self.assertEqual(out["summary"], server.steps_summary(steps))


if __name__ == "__main__":
    unittest.main()
