"""The declared flow and its 2D map (`R-OG-63.1` to `R-OG-63.3`), offline.

The flow is the table of `docs/team-workflow.md`; the map is drawn from it and from nothing else.
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: E402,F401
from support import web_fixtures as fixtures  # noqa: E402
from orchestration import flowmap  # noqa: E402
from orchestration.web import server  # noqa: E402

DOC = (REPO_ROOT / "docs" / "team-workflow.md").read_text(encoding="utf-8")
ROLES = flowmap.profile_ids(REPO_ROOT)


def with_row(text, row):
    """The workflow document with one more line at the end of the flow table."""

    lines = text.splitlines()
    last = max(i for i, line in enumerate(lines) if line.startswith("| ") and "AGENTS.md" in line)
    lines.insert(last + 1, row)
    return "\n".join(lines) + "\n"


class TableTests(unittest.TestCase):
    def test_the_repository_table_reads_and_names_every_role_of_agents(self):
        """R-OG-63.1: every role of agents/ appears; every end is a profile or the two ends."""

        flow = flowmap.parse(DOC, ROLES)
        self.assertEqual(set(ROLES) - set(flow["roles"]), set())
        self.assertEqual(len(ROLES), 12)
        for row in flow["rows"]:
            self.assertIn(row["from"], set(ROLES) | set(flowmap.ENDS))
            self.assertIn(row["to"], set(ROLES) | set(flowmap.ENDS))
            self.assertIn(row["kind"], flowmap.KINDS)
        self.assertEqual(flow["phases"][0], "framing")
        self.assertIn("delivery", flow["phases"])

    def test_a_plant_naming_an_unknown_role_reddens_the_check(self):
        planted = with_row(DOC, "| plan | team_lead | wizard | consults | planted |")
        with self.assertRaises(flowmap.FlowError):
            flowmap.parse(planted, ROLES)

    def test_a_role_left_out_of_the_table_is_refused(self):
        with self.assertRaises(flowmap.FlowError) as raised:
            flowmap.parse(DOC, ROLES + ["ghost_role"])
        self.assertIn("ghost_role", str(raised.exception))

    def test_an_unknown_kind_and_a_malformed_row_are_refused(self):
        for row in ("| plan | team_lead | tester | shouts | x |", "| plan | team_lead | tester |"):
            with self.subTest(row=row), self.assertRaises(flowmap.FlowError):
                flowmap.parse(with_row(DOC, row), ROLES)

    def test_a_document_without_the_table_is_refused_in_one_sentence(self):
        with self.assertRaises(flowmap.FlowError) as raised:
            flowmap.parse("# nothing\n", ROLES)
        self.assertEqual(str(raised.exception), flowmap.REFUSAL_NO_SECTION)


class DrawingTests(unittest.TestCase):
    def test_a_row_added_to_the_table_appears_on_the_map_and_in_the_list(self):
        """R-OG-63.2: the drawing is read from the table, never from a list in the code."""

        base = flowmap.parse(DOC, ROLES)
        more = flowmap.parse(with_row(DOC, "| validate | itso | developer | rejects back | planted row |"), ROLES)
        self.assertEqual(len(more["rows"]), len(base["rows"]) + 1)
        svg, listing = server.map_svg(more), server.map_list(more)
        self.assertEqual(svg.count('<g class="link '), len(more["rows"]))
        self.assertIn(f'data-link="{len(more["rows"])}"', svg)
        self.assertIn("planted row", listing)
        self.assertNotIn("planted row", server.map_list(base))

    def test_the_list_holds_one_line_per_row_of_the_table(self):
        """R-OG-63.3."""

        flow = flowmap.parse(DOC, ROLES)
        self.assertEqual(server.map_list(flow).count('<tr class="link'), len(flow["rows"]))

    def test_every_kind_has_a_word_a_shape_and_a_class(self):
        flow = flowmap.parse(DOC, ROLES)
        self.assertEqual(set(server.KIND_DRAW), set(flowmap.KINDS))
        svg = server.map_svg(flow)
        for kind in flowmap.KINDS:
            with self.subTest(kind=kind):
                self.assertIn(f'data-kind="{kind}"', svg)
                self.assertIn(f'kind-{kind.replace(" ", "-")}', svg)
                self.assertIn(f"<b>{kind}</b>", server.map_legend())
        shapes = {server.KIND_DRAW[k]["end"] for k in flowmap.KINDS}
        self.assertEqual(len(shapes), 4, "ends differ, so a kind is not told by colour alone")

    def test_the_current_phase_is_marked_in_words(self):
        flow = flowmap.parse(DOC, ROLES)
        svg = server.map_svg(flow, current="implement")
        self.assertIn("implement (this run is here)", svg)
        self.assertEqual(svg.count("(this run is here)"), 1)


class ThreeDimensionTests(unittest.TestCase):
    """`R-OG-63.4`: the 3D view holds what the 2D map holds, and is the optional one."""

    def setUp(self):
        self.flow = flowmap.parse(DOC, ROLES)
        self.flat = server.map_svg(self.flow)
        self.deep = server.map_3d(self.flow)

    def test_2d_and_3d_hold_the_same_links_and_the_same_nodes(self):
        flat_links = re.findall(r'<g class="link [^"]*" data-link="(\d+)" data-phase="([^"]+)" '
                                r'data-from="([^"]+)" data-to="([^"]+)"', self.flat)
        deep_links = re.findall(r'<g class="link3 [^"]*" data-link="(\d+)" data-phase="([^"]+)" '
                                r'data-from="([^"]+)" data-to="([^"]+)"', self.deep)
        self.assertEqual(flat_links, deep_links)
        self.assertEqual(len(deep_links), len(self.flow["rows"]))
        flat_nodes = {(role, phase) for _n, phase, a, b in flat_links for role in (a, b)}
        deep_nodes = set(re.findall(r'data-node="([^"|]+)\|([^"]+)"', self.deep))
        self.assertEqual(flat_nodes, deep_nodes)

    def test_a_row_added_to_the_table_is_a_node_pair_and_a_link_of_the_3d_view(self):
        more = flowmap.parse(with_row(DOC, "| validate | itso | developer | rejects back | planted |"), ROLES)
        deep = server.map_3d(more)
        self.assertEqual(deep.count('<g class="link3 '), len(more["rows"]))
        self.assertIn('data-node="itso|validate"', deep)

    def test_depth_is_the_model_a_run_recorded_for_the_phase(self):
        flat = server.map_3d(self.flow)
        deep = server.map_3d(self.flow, None, {"plan": "claude · sonnet", "implement": "agy · stub"})
        zs = lambda svg: sorted(set(re.findall(r'data-node="[^"]+" data-role="[^"]+" data-phase="[^"]+" '
                                              r'data-x="[^"]+" data-y="[^"]+" data-z="([^"]+)"', svg)))
        self.assertEqual(len(zs(flat)), 1, "without a recorded model every node is at one depth")
        self.assertGreater(len(zs(deep)), 1)

    def test_the_page_offers_the_3d_view_beside_the_2d_one_which_stays_the_default(self):
        running = fixtures.RunningServer(runs=1, running=True, questions=True)
        self.addCleanup(running.close)
        _s, _h, body = running.get("/map")
        two = re.search(r'<div class="map-2d" id="map-2d"([^>]*)>', body)
        self.assertNotIn("hidden", two.group(1), "2D is shown by default")
        self.assertRegex(body, r'<svg class="flow-3d" id="map-3d-svg"[^>]*hidden>')
        for ident in ("view-3d", "view-2d", "turn-left", "turn-right", "zoom-in", "zoom-out",
                      "view-back", "view-reset"):
            with self.subTest(control=ident):
                self.assertIn(f'id="{ident}"', body)
        # Nodes are focusable and named, so the keyboard reaches them.
        self.assertIn('class="n3" tabindex="0" role="button"', body)

    def test_the_script_stands_still_with_reduced_motion_and_uses_no_library(self):
        script = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.js").read_text(encoding="utf-8")
        css = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.css").read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion: reduce", script)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        self.assertIn("reducedMotion", script)
        for forbidden in ("import ", "require(", "three", "d3.", "http://", "https://"):
            self.assertNotIn(forbidden, script[script.index("R-OG-63.4"):].replace(
                "http://www.w3.org/2000/svg", ""))


class ServedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_page_says_it_is_the_declared_flow_and_has_a_link_in_the_navigation(self):
        _s, _h, body = self.running.get("/map")
        self.assertIn('id="flow-declared"', body)
        self.assertIn("not a record of who talked in a run", body)
        nav = re.search(r"<nav.*?</nav>", body, re.S).group(0)
        labels = re.findall(r">([A-Za-z]+)(?: <span|</a>)", nav)
        self.assertEqual(labels[:6], ["Runs", "Launch", "Questions", "Profiles", "Providers", "Ollama"])
        self.assertEqual(labels[6], "Map", "one more entry on the same line (R-OG-58.6)")

    def test_the_served_list_has_one_line_per_declared_row(self):
        _s, _h, body = self.running.get("/map")
        self.assertEqual(body.count('<tr class="link'), len(flowmap.load(REPO_ROOT)["rows"]))

    def test_a_row_added_to_the_document_appears_on_the_served_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "agents").mkdir()
            for role in ROLES:
                (root / "agents" / f"{role}.md").write_text("# x\n", encoding="utf-8")
            (root / "docs" / "team-workflow.md").write_text(
                with_row(DOC, "| validate | itso | developer | rejects back | planted served row |"),
                encoding="utf-8")
            saved = dict(server.FLOW)
            try:
                server.load_flow(root)
                _s, _h, body = self.running.get("/map")
            finally:
                server.FLOW.update(saved)
        self.assertIn("planted served row", body)

    def test_a_table_that_cannot_be_read_says_so_and_draws_nothing(self):
        saved = dict(server.FLOW)
        try:
            server.load_flow(Path(tempfile.gettempdir()) / "no-such-folder")
            _s, _h, body = self.running.get("/map")
        finally:
            server.FLOW.update(saved)
        self.assertIn(flowmap.REFUSAL_NO_SECTION, body)
        self.assertNotIn("<svg class=\"flow-map\"", body)

    def test_a_run_page_marks_the_current_phase_of_the_run(self):
        _s, _h, body = self.running.get(f"/runs/{self.run_id}")
        self.assertIn('id="flow-title"', body)
        self.assertIn('aria-current="step"', body)
        self.assertIn("The current phase of this run is", body)


if __name__ == "__main__":
    unittest.main()
