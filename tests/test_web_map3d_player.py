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


class WebGL2SceneTests(unittest.TestCase):
    """`R-OG-84`: the 3D view is a real WebGL2 scene drawn by the console's own script.

    Static and structural only - the suite carries no browser driver; the real scene is
    checked in a browser with `tools/shoot.py` and read into the task note
    (`docs/tasks/W2-webgl2-scene.md`). What is proved here is what the script and the
    stylesheet must contain for that scene to exist at all, and that the SVG painter
    stays the fallback when no WebGL2 context is had (`R-OG-84.1`).
    """

    @classmethod
    def setUpClass(cls):
        assets = REPO_ROOT / "orchestration" / "web" / "assets"
        cls.script = (assets / "app.js").read_text(encoding="utf-8")
        cls.css = (assets / "app.css").read_text(encoding="utf-8")

    def test_the_script_draws_the_scene_in_plain_webgl2_on_its_own_canvas(self):
        """`R-OG-84.1`/`R-OG-84.2`: one same-origin script, one canvas, no library."""

        self.assertIn('createElement("canvas")', self.script)
        self.assertIn('getContext("webgl2")', self.script)
        tail = self.script[self.script.index("R-OG-63.4"):]
        for forbidden in ("http://", "https://", "import ", "require(", "three", "d3."):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, tail.replace("http://www.w3.org/2000/svg", ""))

    def test_the_svg_painter_stays_the_fallback_when_webgl2_is_missing(self):
        """`R-OG-84.1`: the GL path activates only behind a null-checked context.

        The suppression class is added only inside that guard, so with
        `getContext("webgl2")` returning null the SVG paints exactly as before, and a
        lost context hands the stage back to the SVG painter.
        """

        self.assertRegex(self.script, r'var gl = canvas\.getContext\("webgl2"\);')
        guard = self.script.index("if (gl)")
        self.assertLess(guard, self.script.index('"gl-live"'),
                        "the suppression class is added only once a context exists")
        self.assertIn("webglcontextlost", self.script)

    def test_the_canvas_layer_and_the_suppression_class_are_in_the_stylesheet(self):
        for rule in (".flow-3d-gl", ".map-3d.gl-live", ".leader3"):
            with self.subTest(rule=rule):
                self.assertIn(rule, self.css)

    def test_the_camera_presets_are_served_and_wired(self):
        """`R-OG-84.4`: front, top and side presets beside the existing reset."""

        markup = server.map_3d_controls(["plan", "review"])
        for ident in ("view-front", "view-top", "view-side"):
            with self.subTest(control=ident):
                self.assertIn(f'id="{ident}"', markup)
                self.assertIn(f'"{ident}"', self.script, "the script wires the button")

    def test_the_axes_gizmo_is_labelled_phase_role_and_model(self):
        """`R-OG-84.4`: the gizmo names its three axes in words, not by colour alone."""

        for word in ("phase", "role", "model"):
            with self.subTest(axis=word):
                self.assertIn(f'gizmoLabel("{word}"', self.script)

    def test_a_failed_omission_is_marked_on_its_3d_link(self):
        """`R-OG-84.4`: used, omitted and failed stay distinct on the served markup."""

        flow = {"phases": ["plan"], "roles": ["team_lead", "developer"], "rows": [
            {"n": 1, "phase": "plan", "from": "team_lead", "to": "developer", "kind": "assigns",
             "source": "AGENTS.md"}]}
        omissions = {"links": {1: {"item": "team_lead assigns developer", "phase": "plan",
                                   "key": ("plan", "team_lead", "developer"),
                                   "why": "The delegation to developer was made but failed (failed).",
                                   "evidence": {"step": "plan"}, "failed": "failed"}},
                     "steps": []}
        marked = server.map_3d(flow, {1: "unused"}, None, None, omissions)
        self.assertIn('data-failed="failed"', marked)
        self.assertNotIn("data-failed", server.map_3d(flow))
        self.assertNotIn("data-failed", server.map_3d(flow, {1: "unused"}))

    def test_the_scene_turns_with_inertia_and_flies_to_a_double_clicked_node(self):
        """`R-OG-84.4`: inertial rotation with damping, double-click focus and fly."""

        self.assertIn("dblclick", self.script)
        self.assertIn("inertia", self.script)

    def test_the_scene_keeps_the_script_hygiene_rules(self):
        """The WebGL path adds no second reduced-motion read and no forbidden shape."""

        self.assertEqual(self.script.count("prefers-reduced-motion: reduce"), 1)
        self.assertNotRegex(self.script, r"\.style\b|setAttribute\(\"style\"")
        for forbidden in ("http://", "https://", "eval(", "document.write", "exec",
                          "child_process", "os.kill", "innerHTML"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, self.script)


class UnreportedDashedRingTests(unittest.TestCase):
    """R-UI-3.9.12-1: the `unreported` marking is drawn by BOTH 3D renderers - the SVG fallback
    element and the WebGL billboard - like the 2D map's dashed ring the shared legend promises.
    """

    FLOW3 = {"phases": ["plan"], "roles": ["team_lead", "developer"], "rows": [
        {"n": 1, "phase": "plan", "from": "team_lead", "to": "developer", "kind": "assigns",
         "source": "AGENTS.md"}]}

    @classmethod
    def setUpClass(cls):
        assets = REPO_ROOT / "orchestration" / "web" / "assets"
        cls.script = (assets / "app.js").read_text(encoding="utf-8")
        cls.css = (assets / "app.css").read_text(encoding="utf-8")

    def test_the_svg_fallback_draws_the_dashed_ring_on_the_unreported_link(self):
        marked = server.map_3d(self.FLOW3, {1: "unreported"})
        group = re.search(r'<g class="link3 [^"]*unreported[^"]*"[^>]*>.*?</g>', marked, re.S).group(0)
        self.assertIn('class="unreported3"', group)
        self.assertIn('stroke-dasharray="2 3"', group)
        self.assertIn("declared, not reported for this run", group)
        self.assertNotIn("unreported3", server.map_3d(self.FLOW3))
        self.assertNotIn("unreported3", server.map_3d(self.FLOW3, {1: "unused"}))
        self.assertNotIn("unreported3", server.map_3d(self.FLOW3, {1: "used"}))

    def test_the_webgl_billboard_shader_has_a_dashed_ring_shape(self):
        bill = self.script[self.script.index("var BILL_FS"):self.script.index("var glInit")]
        self.assertIn("uShape == 4", bill)
        self.assertIn("fract", bill, "the dashed ring dashes along its circumference")

    def test_the_webgl_dispatch_sends_unreported_links_to_that_shape(self):
        dispatch = self.script[self.script.index("var shape = -1;"):]
        self.assertIn('link.classList.contains("unreported")', dispatch)
        self.assertLess(dispatch.index('classList.contains("used")'),
                        dispatch.index('classList.contains("unreported")'))

    def test_the_svg_painter_repositions_the_ring_like_the_other_marks(self):
        self.assertIn('querySelector(".unreported3")', self.script)

    def test_the_stylesheet_styles_the_ring_and_hides_it_when_gl_is_live(self):
        self.assertIn(".flow-3d .link3 .unreported3", self.css)
        self.assertIn(".map-3d.gl-live .flow-3d .unreported3", self.css)

    def test_a_served_run_that_reports_nothing_shows_the_ring_in_the_3d_markup(self):
        running = fixtures.RunningServer(runs=2, running=True, questions=False)
        try:
            codex = running.run_ids[1]  # the seeded non-vibe run
            _status, _headers, body = running.get(f"/map?run={codex}")
            solid = body.split('id="map-3d">', 1)[1].split('id="flow-list"', 1)[0]
            self.assertIn('class="link3 kind-assigns unreported"', solid)
            self.assertIn('class="unreported3"', solid)
        finally:
            running.close()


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
