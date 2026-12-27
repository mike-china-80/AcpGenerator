"""The 3D view's playback of a chosen run (`R-OG-69.1` to `R-OG-69.8`), offline.

The player's state machine (step, scrub, play/pause) runs in the browser and is not executed here -
this suite carries no browser driver (`docs/tasks/run-bd2bd1699ae8-decisions.md`, D19). What is
checked offline is everything the server renders for it to act on: the control's presence only with
a run chosen, the phase order it exposes, and that the existing declared/recorded overlay markup
(ring/faded/square) is unaffected by this section, so it stays legible whichever phase playback is
scrubbed to (`R-OG-69.4`).
"""

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: E402,F401
from support import web_fixtures as fixtures  # noqa: E402
from orchestration import delegations  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server  # noqa: E402


class ControlMarkupTests(unittest.TestCase):
    """`server.map_3d_controls` in isolation: no run, and a three-phase run."""

    def test_no_phases_means_no_playback_control_at_all(self):
        """R-OG-69.1: absent, not merely hidden, from the declared-only 3D map."""

        markup = server.map_3d_controls(None)
        self.assertNotIn("map-3d-playback", markup)
        markup = server.map_3d_controls(())
        self.assertNotIn("map-3d-playback", markup)

    def test_three_phases_render_the_scrub_step_and_play_controls(self):
        markup = server.map_3d_controls(["plan", "implement", "review"])
        self.assertIn('id="map-3d-playback"', markup)
        self.assertIn('data-phases="plan,implement,review"', markup)
        self.assertIn('id="map-3d-step-back"', markup)
        self.assertIn('id="map-3d-step-forward"', markup)
        self.assertIn('id="map-3d-play"', markup)
        self.assertRegex(markup, r'id="map-3d-scrub"[^>]*min="0"[^>]*max="2"[^>]*value="2"')
        # R-OG-69.2: the control exposes the current phase - it starts at the last one, nothing held back.
        self.assertIn('<output id="map-3d-phase-label" for="map-3d-scrub">review</output>', markup)

    def test_a_one_character_mutation_of_the_default_phase_label_reddens_this_check(self):
        """Lesson 5: the check above is not vacuous - proven by a planted one-character defect."""

        phases = ["plan", "implement", "review"]
        correct = server.map_3d_controls(phases)
        mutated = correct.replace(
            '<output id="map-3d-phase-label" for="map-3d-scrub">review</output>',
            '<output id="map-3d-phase-label" for="map-3d-scrub">plan</output>',
        )
        self.assertNotEqual(correct, mutated)
        with self.assertRaises(AssertionError):
            self.assertIn(
                '<output id="map-3d-phase-label" for="map-3d-scrub">review</output>', mutated)

    def test_the_playback_span_is_hidden_until_the_3d_view_is_shown(self):
        markup = server.map_3d_controls(["plan", "implement"])
        span = re.search(r'<span class="map-3d-playback"[^>]*>', markup).group(0)
        self.assertIn("hidden", span)
        self.assertIn('data-map3d="play"', span)


class PlaybackOverRunTests(unittest.TestCase):
    """The control as served on `/map?run=<id>`, over a seeded run of three phases."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]
        store = Store(cls.running.root)
        try:
            delegations.record(store.db, cls.run_id, "plan", "team_lead", "analyst",
                               "2026-12-17T09:00:00+00:00", "answered")
            delegations.record(store.db, cls.run_id, "implement", "team_lead", "developer",
                               "2026-12-17T09:05:00+00:00", "answered")
            delegations.record(store.db, cls.run_id, "review", "team_lead", "tester",
                               "2026-12-17T09:10:00+00:00", "answered")
            # Not a declared link of docs/team-workflow.md: forces an "undeclared" (box3) marking
            # alongside the declared-and-used (ring3) ones, so both shapes are present to assert on.
            delegations.record(store.db, cls.run_id, "review", "team_lead", "wizard",
                               "2026-12-17T09:11:00+00:00", "answered")
        finally:
            store.close()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_declared_only_map_offers_no_playback_control(self):
        _s, _h, body = self.running.get("/map")
        self.assertNotIn("map-3d-playback", body)

    def test_a_run_s_3d_map_offers_the_playback_control_over_its_own_phases(self):
        _s, _h, body = self.running.get(f"/map?run={self.run_id}")
        self.assertIn('id="map-3d-playback"', body)
        phases = re.search(r'data-phases="([^"]*)"', body).group(1).split(",")
        self.assertIn("plan", phases)
        self.assertIn("implement", phases)
        self.assertIn("review", phases)
        self.assertGreaterEqual(len(phases), 3, "R-OG-69.8: a seeded run of at least three phases")

    def test_the_overlay_markings_stay_distinct_regardless_of_this_section(self):
        """R-OG-69.4: ring/faded/square (used/unused/undeclared) are unaffected by playback markup."""

        _s, _h, body = self.running.get(f"/map?run={self.run_id}")
        self.assertIn("declared and used", body)
        self.assertIn("used, not declared", body)
        self.assertIn('class="ring3"', body)
        self.assertIn('class="box3"', body)

    def test_the_3d_view_is_offered_below_640px_too(self):
        """R-OG-69.7 as amended by R-OG-76.6: no rule hides the 3D view on a narrow screen."""

        css = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.css").read_text(encoding="utf-8")
        self.assertNotIn(".map-3d, .map-3d-controls { display: none; }", css)


class StageTests(unittest.TestCase):
    """What the server, the stylesheet and the script owe the 3D view (`R-OG-76`), offline.

    Depth, labels and input are drawn and read by the browser; they are checked there (task note).
    """

    def setUp(self):
        assets = REPO_ROOT / "orchestration" / "web" / "assets"
        self.css = (assets / "app.css").read_text(encoding="utf-8")
        self.script = (assets / "app.js").read_text(encoding="utf-8")
        flow = {"phases": ["plan", "implement"], "roles": ["team_lead", "developer"], "rows": [
            {"n": 1, "phase": "plan", "from": "team_lead", "to": "developer", "kind": "assigns",
             "source": "AGENTS.md"}]}
        self.markup = server.map_3d(flow)

    def test_the_stage_is_focusable_lit_from_a_gradient_and_holds_no_inline_style(self):
        self.assertIn('tabindex="0"', self.markup)
        self.assertIn('<radialGradient id="sphere3"', self.markup)
        for part in (self.markup, server.map_3d_controls(["plan"])):
            self.assertNotIn("style=", part)
            self.assertNotIn("http", part)
        self.assertNotRegex(self.script, r"\.style\b|setAttribute\(\"style\"")

    def test_the_colours_come_from_the_theme_and_a_vertical_swipe_stays_with_the_page(self):
        for rule in (".flow-3d .shine3", "touch-action: pan-y", ".flow-3d .fog3 { fill: var(--paper); }",
                     "min-block-size: 2.75rem", ".flow-3d .labels3 text"):
            self.assertIn(rule, self.css)

    def test_the_wheel_zooms_only_when_focused_or_with_ctrl(self):
        self.assertIn("if (!event.ctrlKey && !scene.contains(document.activeElement)) { return; }",
                      self.script)


class ScriptCompositionTests(unittest.TestCase):
    """The script stays inside the one 3D closure and reuses `reducedMotion`, not a second copy."""

    def test_playback_lives_inside_the_existing_3d_closure(self):
        script = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.js").read_text(encoding="utf-8")
        scene_at = script.index('var scene = document.getElementById("map-3d-svg")')
        playback_at = script.index('var playback = document.getElementById("map-3d-playback")')
        reduced_at = script.index("var reducedMotion", scene_at)
        project_at = script.index("var project = function (x, y, z)", playback_at)
        self.assertGreater(playback_at, scene_at)
        self.assertGreater(playback_at, reduced_at)
        self.assertGreater(project_at, playback_at, "playback setup precedes the rest of the 3D closure")

    def test_no_second_prefers_reduced_motion_read_is_added(self):
        script = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.js").read_text(encoding="utf-8")
        self.assertEqual(script.count("prefers-reduced-motion: reduce"), 1)


if __name__ == "__main__":
    unittest.main()
