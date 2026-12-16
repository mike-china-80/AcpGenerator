"""`R-OG-47` to `R-OG-49.3`: the mission-control console, measured offline.

Subjects, each with a plant that reddens its check (`R-OG-49.3`):

* **the state of the environment** (`R-OG-48.1`): each figure of the Runs page equals the
  store's own count, written here independently of the view that serves it;
* **the Agent Activity Map** (`R-OG-48.2`): one node per agent and model in use, a link only
  for a pair a step records, a state that is a word and a shape, and a store changed under a
  loaded page that changes the map in the next poll and in the reload;
* **the filter and the search** (`R-OG-48.1`, `R-OG-47.3`): a row is kept or hidden by the typed
  words and by the state group, and the script's groups are the server's;
* **the inspection panel** (`R-OG-48.2`): runs, steps, errors and the transcript link;
* **the persistent navigation** (`R-OG-47.3`): every page carries it and marks itself once;
* **one design system** (`R-OG-47.2`, `R-OG-47.5`): no custom property defined twice for one
  theme, no gradient, glow or glass, motion under `prefers-reduced-motion`.
"""

import inspect
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import views  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"
CSS = (ASSETS / "app.css").read_text(encoding="utf-8")
SCRIPT = (ASSETS / "app.js").read_text(encoding="utf-8")

STEPS = [(name, []) for name in ("plan", "plan-review", "implement")]


def build(root):
    """Four runs: one completed, one failed, one running with a question, one pending."""

    store = Store(root)
    try:
        done = store.create("claude", "a finished request", STEPS,
                            choices={"plan": ("claude", "opus-x"), "plan-review": ("claude", "opus-x"),
                                     "implement": ("claude", "opus-x")})
        for _ in STEPS:
            _step, attempt = store.claim(done)
            store.finish(done, attempt, "passed", "ok")
        bad = store.create("codex", "a failing request", STEPS,
                           choices={"plan": ("codex", "gpt-y")})
        _step, attempt = store.claim(bad)
        store.finish(bad, attempt, "failed", "the plan did not hold: syntax error near line 4")
        live = store.create("vibe", "a request in progress", STEPS)
        store.claim(live)
        store.record_questions(live, store.current(live)["current_attempt"], [
            {"question": "Which store?", "choices": ["one", "two"], "recommended": 1}])
        store.create("codex", "a request not started", STEPS)
        return [done, bad, live]
    finally:
        store.close()


def own_counts(store):
    """The figures of `R-OG-48.1`, counted from the store here and not by the view."""

    states = [views.run_state(store, run["id"])[0] for run in store.list_runs()]
    waiting = sum(
        1 for run in store.list_runs()
        if store.questions(run["id"]) or views.run_state(store, run["id"])[0] in
        ("awaiting approval", "waiting for usage limit"))
    return {
        "active": sum(1 for s in states if s in ("running", "stop requested")),
        "completed": sum(1 for s in states if s == "completed"),
        "failed": sum(1 for s in states if s in ("failed", "needs inspection")),
        "waiting": waiting,
    }


def figure(body, name):
    return int(re.search(rf'data-overview="{name}">(\d+)<', body).group(1))


def colour_only_states(markup):
    """The map nodes that carry no shape or no word: a state a colour alone would carry."""

    bad = []
    for group in re.findall(r'<g class="map-node".*?</g>', markup, re.S):
        has_shape = re.search(r'class="shape"', group) is not None
        word = re.search(r'class="state"[^>]*>([a-z]+) ', group)
        if not (has_shape and word):
            bad.append(group[:60])
    return bad


class MissionControlTests(unittest.TestCase):
    def setUp(self):
        self.running = fixtures.RunningServer(build=build)
        self.addCleanup(self.running.close)
        self.ids = self.running.run_ids
        self.store = Store(self.running.root)
        self.addCleanup(self.store.close)

    def recorded_pairs(self):
        """The agent-model pairs the steps of the store record (agent of the run's kind)."""

        pairs = set()
        for run in self.store.list_runs():
            for step in self.store.steps(run["id"]):
                agent = step["agent"] or run["kind"]
                if step["model"]:
                    pairs.add((f"agent:{agent}", f"model:{step['model']}"))
        return pairs

    # R-OG-48.1 -----------------------------------------------------------------------
    def test_each_figure_equals_the_stores_own_count(self):
        _s, _h, body = self.running.get("/")
        wanted = own_counts(self.store)
        for name, value in wanted.items():
            self.assertEqual(figure(body, name), value, name)
        self.assertEqual(wanted["completed"], 1)
        self.assertEqual(wanted["failed"], 1)
        _status, payload = self.running.json("/api/runs")
        for name, value in wanted.items():
            self.assertEqual(payload["overview"][name], value, name)

    def test_the_average_duration_is_the_mean_of_the_completed_runs_only(self):
        _status, payload = self.running.json("/api/runs")
        done = next(r for r in payload["runs"] if r["id"] == self.ids[0])
        self.assertEqual(payload["overview"]["average_duration"], done["duration"])
        _s, _h, body = self.running.get("/")
        self.assertIn('data-overview="average">', body)

    def test_the_run_that_needs_the_operator_first_is_the_one_with_a_question(self):
        _s, _h, body = self.running.get("/")
        found = re.search(r'<a data-journey="open-run" href="/runs/([0-9a-f]+)" data-needs-first>', body)
        self.assertEqual(found.group(1), self.ids[2])
        _status, payload = self.running.json("/api/runs")
        self.assertEqual(payload["overview"]["first"], {"id": self.ids[2], "reason": "has an open question"})

    def test_the_executions_show_run_request_agent_model_state_and_duration(self):
        """`R-OG-54.2`: a run's row shows state, request and id, step and agent, blocker, time.

        v2.9.2 changed this test: the row no longer carries the model, kind or phase columns
        (the clause names the state, the request and id, the step and agent, what blocks the
        run, and its time and duration); the model stays in the JSON of the run.
        """

        _s, _h, body = self.running.get("/")
        row = re.search(rf'<tr data-run-row="{self.ids[0]}"[^>]*>(.*?)</tr>', body, re.S).group(1)
        for field in ("state", "request", "step", "agent", "blocker", "created", "duration"):
            self.assertIn(f'data-field="{field}"', row)
        for gone in ("model", "phase"):
            self.assertNotIn(f'data-field="{gone}"', row)
        self.assertIn("a finished request", row)
        _status, payload = self.running.json("/api/runs")
        done = next(r for r in payload["runs"] if r["id"] == self.ids[0])
        self.assertEqual(done["model"], "opus-x")

    # R-OG-48.2 -----------------------------------------------------------------------
    def test_the_map_has_a_node_per_agent_and_model_in_use(self):
        _status, payload = self.running.json("/api/runs")
        ids = {node["id"] for node in payload["map"]["nodes"]}
        self.assertTrue({"agent:claude", "agent:codex", "agent:vibe", "model:opus-x", "model:gpt-y"} <= ids)

    def test_a_link_exists_only_for_a_pair_a_step_records(self):
        _status, payload = self.running.json("/api/runs")
        links = {(link["from"], link["to"]) for link in payload["map"]["links"]}
        self.assertEqual(links, self.recorded_pairs())

    def test_a_plant_that_draws_an_unrecorded_link_reddens_the_check(self):
        _status, payload = self.running.json("/api/runs")
        planted = {(link["from"], link["to"]) for link in payload["map"]["links"]}
        planted.add(("agent:vibe", "model:opus-x"))
        self.assertNotEqual(planted, self.recorded_pairs(), "the plant must be seen")

    def test_no_state_is_a_colour_alone(self):
        _s, _h, body = self.running.get("/")
        self.assertEqual(colour_only_states(body), [])
        self.assertIn('data-status="failed"', body)
        self.assertIn('<polygon class="shape"', body, "a failed node is a triangle")

    def test_a_plant_with_a_colour_only_state_reddens_the_check(self):
        _s, _h, body = self.running.get("/")
        planted = body.replace('<circle class="shape"', '<circle class="decor"').replace(
            '<polygon class="shape"', '<polygon class="decor"')
        self.assertTrue(colour_only_states(planted))

    def test_failures_sort_first_in_their_column(self):
        _status, payload = self.running.json("/api/runs")
        agents = [n for n in payload["map"]["nodes"] if n["kind"] == "agent"]
        self.assertEqual(agents[0]["state"], "failed")
        self.assertEqual(agents[0]["id"], "agent:codex")

    def test_a_store_changed_under_a_loaded_page_changes_the_map_in_the_next_poll(self):
        _status, before = self.running.json("/api/runs")
        node = next(n for n in before["map"]["nodes"] if n["id"] == "agent:claude")
        self.assertEqual(node["state"], "passed")
        # The run's last step is retried and fails: the node must say so on the next poll.
        self.store.retry(self.ids[0], "implement", True)
        step, attempt = self.store.claim(self.ids[0])
        self.store.finish(self.ids[0], attempt, "failed", "now broken")
        _status, after = self.running.json("/api/runs")
        changed = next(n for n in after["map"]["nodes"] if n["id"] == "agent:claude")
        self.assertEqual(changed["state"], "failed")
        _s, _h, body = self.running.get("/")
        self.assertRegex(body, r'data-node="agent:claude" data-status="failed"')

    def test_the_map_is_reachable_and_operable_by_keyboard(self):
        _s, _h, body = self.running.get("/")
        for group in re.findall(r'<g class="map-node"[^>]*>', body):
            self.assertIn('role="button"', group)
            self.assertIn('tabindex="0"', group)
            self.assertIn("aria-pressed", group)
        self.assertIn('event.key === "Enter"', SCRIPT)
        self.assertIn('event.key === " "', SCRIPT)
        self.assertIn("<details", body)
        self.assertIn("<summary>Agent Activity Map</summary>", body)

    def test_the_narrow_list_gives_the_same_nodes(self):
        _s, _h, body = self.running.get("/")
        listed = set(re.findall(r'data-node-item="([^"]+)"', body))
        drawn = set(re.findall(r'<g class="map-node"[^>]*data-node="([^"]+)"', body))
        self.assertEqual(listed, drawn)
        self.assertRegex(CSS, r"@media \(max-width: 40rem\)[\s\S]*\.map-list \{\s*display: block;")

    # The inspection panel ----------------------------------------------------------------
    def test_a_node_names_its_runs_steps_errors_and_transcript_links(self):
        _status, payload = self.running.json("/api/runs")
        node = next(n for n in payload["map"]["nodes"] if n["id"] == "agent:codex")
        self.assertIn(self.ids[1], node["runs"])
        self.assertTrue(any(e["text"].startswith("the plan did not hold") for e in node["errors"]))
        detail = server.node_detail(node)
        self.assertIn(f'/runs/{self.ids[1]}/steps/plan', detail)
        self.assertIn("syntax error", detail)
        self.assertIn("<dt>Errors</dt>", detail)

    def test_a_node_with_no_error_says_none_recorded(self):
        _status, payload = self.running.json("/api/runs")
        node = next(n for n in payload["map"]["nodes"] if n["id"] == "agent:claude")
        self.assertIn("none recorded", server.node_detail(node))

    # The filter and the search ------------------------------------------------------------------
    def test_the_search_hides_the_rows_that_do_not_hold_it(self):
        _s, _h, body = self.running.get("/?q=gpt-y")
        hidden = re.findall(r'<tr data-row-hidden data-run-row="([0-9a-f]+)"', body)
        self.assertEqual(sorted(hidden), sorted(i for i in fixtures.read_run_ids(self.running.root) if i != self.ids[1]))
        self.assertIn('value="gpt-y"', body)

    def test_the_search_keeps_every_row_when_it_is_empty(self):
        _s, _h, body = self.running.get("/")
        self.assertNotIn("data-row-hidden data-run-row", body)

    def test_the_script_groups_are_the_servers(self):
        for value, _label, words in server.STATE_FILTERS:
            if words is None:
                continue
            if value == "waiting":
                # v2.9.2: `waiting` is the overview's own count (an open question or a waiting
                # state), which no list of state words can express: the row carries
                # `data-waiting` and the script filters on that attribute (R-OG-54.3).
                self.assertIn('waiting: "attribute"', SCRIPT)
                self.assertIn("data-waiting", inspect.getsource(server.run_row))
                continue
            found = re.search(rf"{value}: \[([^\]]*)\]", SCRIPT)
            self.assertIsNotNone(found, value)
            listed = set(re.findall(r'"([^"]+)"', found.group(1)))
            self.assertTrue(set(words) <= listed, value)

    # R-OG-47.3 -----------------------------------------------------------------------------
    def test_every_page_carries_the_navigation_and_marks_itself_once(self):
        for path in ("/", "/launch", "/questions", "/profiles", "/providers", "/ollama"):
            with self.subTest(page=path):
                _s, _h, body = self.running.get(path)
                self.assertEqual(body.count('aria-current="page"'), 1)
                self.assertRegex(body, rf'<a href="{re.escape(path)}" aria-current="page">')
                for label in ("Runs", "Launch", "Questions", "Profiles", "Providers", "Ollama"):
                    self.assertIn(f">{label}", body)
                self.assertIn('class="env"', body)
                self.assertIn('aria-label="Health"', body)
                # v2.9.3 (R-OG-60.4): the run search is on the Runs page only.
                self.assertEqual('id="find"' in body, path == "/")
                self.assertIn("Mission control", body)

    def test_the_questions_that_wait_are_counted_beside_the_entry(self):
        _s, _h, body = self.running.get("/launch")
        self.assertRegex(body, r'Questions <span class="badge" data-open-questions-badge>1<')

    def test_the_environment_names_the_project_and_the_phase(self):
        _s, _h, body = self.running.get("/")
        self.assertRegex(body, r'project <b>[^<]+</b> · phase <b>dev</b>')


class DesignSystemTests(unittest.TestCase):
    """`R-OG-47.2`, `R-OG-47.5`: one system, defined once, with nothing decorative."""

    def declarations(self, text):
        return re.findall(r"^\s*(--[a-z0-9-]+):", text, re.M)

    def test_no_custom_property_is_defined_twice_for_one_theme(self):
        blocks = re.findall(r'(?:\[data-theme="[a-z-]+"\]|:root:not\(\[data-theme\]\)|:root,)\s*'
                            r'(?:\[data-theme="[a-z-]+"\])?\s*\{([^}]*)\}', CSS)
        self.assertGreaterEqual(len(blocks), 10)
        for body in blocks:
            names = self.declarations(body)
            self.assertEqual(len(names), len(set(names)), "a token defined twice in one theme block")

    def test_the_scales_and_semantic_colours_are_defined_once_outside_the_themes(self):
        stripped = re.sub(r'(?:\[data-theme="[a-z-]+"\]|:root:not\(\[data-theme\]\)|:root,)\s*'
                          r'(?:\[data-theme="[a-z-]+"\])?\s*\{[^}]*\}', "", CSS)
        names = self.declarations(re.sub(r"/\*.*?\*/", "", stripped, flags=re.S))
        self.assertEqual(len(names), len(set(names)), sorted(n for n in names if names.count(n) > 1))

    def test_a_plant_that_redefines_a_token_reddens_the_check(self):
        planted = CSS + "\nbody {\n  --surface: red;\n}\n"
        stripped = re.sub(r'(?:\[data-theme="[a-z-]+"\]|:root:not\(\[data-theme\]\)|:root,)\s*'
                          r'(?:\[data-theme="[a-z-]+"\])?\s*\{[^}]*\}', "", planted)
        names = self.declarations(re.sub(r"/\*.*?\*/", "", stripped, flags=re.S))
        self.assertNotEqual(len(names), len(set(names)))

    def test_nothing_decorative_is_declared(self):
        code = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
        for forbidden in ("gradient(", "backdrop-filter", "blur(", "@keyframes", "text-shadow"):
            self.assertNotIn(forbidden, code, forbidden)

    def test_a_plant_that_adds_a_gradient_reddens_the_check(self):
        planted = re.sub(r"/\*.*?\*/", "", CSS + "\n.x { background: linear-gradient(red, blue); }", flags=re.S)
        self.assertIn("gradient(", planted)

    def test_motion_is_under_the_reduced_motion_rule(self):
        self.assertIn("@media (prefers-reduced-motion: reduce)", CSS)
        self.assertNotRegex(re.sub(r"/\*.*?\*/", "", CSS, flags=re.S), r"animation:\s*(?!none)[a-z]")


if __name__ == "__main__":
    unittest.main()


class DesignNoteTest(unittest.TestCase):
    """`R-OG-49.2`: the note records three roles, at least two rounds, a score and five
    weaknesses per round."""

    @classmethod
    def setUpClass(cls):
        cls.text = (Path(__file__).resolve().parent.parent / "docs" / "design"
                    / "mission-control.md").read_text(encoding="utf-8")

    def test_rounds_are_recorded(self):
        rounds = re.findall(r"^### Round \d+\n(.*?)(?=^### |\Z)", self.text, re.S | re.M)
        self.assertGreaterEqual(len(rounds), 2)
        for body in rounds:
            self.assertRegex(body, r"\*\*\d+(\.\d)? / 10\*\*")
            self.assertEqual(len(re.findall(r"^[1-5]\. ", body, re.M)), 5)
            self.assertIn("PNGs:", body)

    def test_the_critic_is_separate(self):
        self.assertIn("separate subagent with a fresh context", self.text)
