"""The replay of a whole run (`R-OG-86`), offline: the seeded cases, the served data, the markup.

The page's script (clock, speed, step) runs in a browser and is checked by the screenshots and the
CDP drive recorded in `docs/tasks/v2.9.8-replay.md`; what is checked here is everything the server
hands it: the timeline of each case, the frame at chosen instants, and the markup each node carries.
"""

import json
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
from support import seed_replay  # noqa: E402
from support import web_fixtures as fixtures  # noqa: E402
from orchestration import timeline  # noqa: E402

CASES = ("serial", "parallel", "failed")


class ReplayServedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ids = {}

        def build(root):
            for case in CASES:
                cls.ids[case] = seed_replay.seed(root, case)

        cls.running = fixtures.RunningServer(runs=0, build=build, running=False, questions=False)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def timeline(self, case):
        status, _headers, body = self.running.get(f"/api/runs/{self.ids[case]}/timeline")
        self.assertEqual(status, 200)
        return json.loads(body)

    def page(self, case):
        status, _headers, body = self.running.get(f"/map?run={self.ids[case]}")
        self.assertEqual(status, 200)
        return body

    def test_every_case_is_served_with_its_duration_and_six_steps_in_order(self):
        for case in CASES:
            with self.subTest(case=case):
                data = self.timeline(case)
                self.assertEqual(data["duration"], 200.0)
                self.assertEqual([step["name"] for step in data["steps"]], list(seed_replay.STEPS))

    def test_the_serial_case_runs_three_roles_one_after_the_other(self):
        data = self.timeline("serial")
        implement = next(step for step in data["steps"] if step["name"] == "implement")
        self.assertEqual([(e["role"], e["parallel"]) for e in implement["events"]],
                         [("developer", False), ("tester", False), ("documentalist", False)])
        self.assertEqual(timeline.frame_at(data, 60)["roles"], ["developer"])
        self.assertEqual(timeline.frame_at(data, 90)["roles"], ["tester"])
        self.assertEqual(timeline.frame_at(data, 125)["roles"], ["documentalist"])

    def test_the_parallel_case_lights_three_roles_together_and_a_join(self):
        data = self.timeline("parallel")
        frame = timeline.frame_at(data, 60)
        self.assertEqual(frame["roles"], ["architect", "developer", "tester"])
        self.assertEqual(frame["phase"], "implement")
        implement = next(step for step in data["steps"] if step["name"] == "implement")
        self.assertEqual(sorted(e["lane"] for e in implement["events"] if e["parallel"]), [0, 1, 2])
        # After the parallel branches end, the one that follows runs alone.
        self.assertEqual(timeline.frame_at(data, 135)["roles"], ["documentalist"])
        body = self.page("parallel")
        self.assertIn('class="join"', body)
        self.assertIn('class="fork"', body)

    def test_the_failed_case_says_failed_and_keeps_the_never_answered_one_uncertain(self):
        data = self.timeline("failed")
        statuses = {step["name"]: step["status"] for step in data["steps"]}
        self.assertEqual(statuses["validate"], "failed")
        implement = next(step for step in data["steps"] if step["name"] == "implement")
        self.assertIn("failed", [event["status"] for event in implement["events"]])
        self.assertEqual(next(s for s in data["steps"] if s["name"] == "validate")["attempts"].__len__(), 2)
        body = self.page("failed")
        self.assertIn('data-status="failed"', body)
        self.assertRegex(body, r'class="rp-node st-failed')

    def test_every_node_carries_a_shape_and_a_word_never_a_colour_alone(self):
        for case in CASES:
            with self.subTest(case=case):
                body = self.page(case)
                nodes = [chunk.split("</svg>")[0] for chunk in body.split('<g class="rp-node st-')[1:]]
                self.assertTrue(nodes)
                for chunk in nodes:
                    status = re.match(r"(\w+)", chunk).group(1)
                    self.assertIn(f'<text class="state" x="32" y="33">{status}</text>', chunk)
                    self.assertIn('class="glyph"', chunk)

    def test_the_page_carries_the_controls_the_request_names(self):
        body = self.page("serial")
        for token in ('id="rp-play"', 'id="rp-back"', 'id="rp-forward"', 'id="rp-time"', 'id="rp-elapsed"',
                      'id="rp-now"', 'data-speed="1"', 'data-speed="4"', 'data-speed="16"', 'id="rp-list"'):
            with self.subTest(token=token):
                self.assertIn(token, body)
        self.assertIn('data-duration="200.000"', body)
        self.assertNotRegex(body, r"<[^>]+ style=")

    def test_the_list_holds_the_same_events_as_the_drawing(self):
        for case in CASES:
            with self.subTest(case=case):
                body = self.page(case)
                drawn = set(re.findall(r'<g class="rp-node[^>]*data-ev="([^"]+)"', body))
                listed = set(re.findall(r'<tr data-ev="([^"]+)"', body))
                self.assertEqual(drawn, listed)

    def test_a_run_with_no_time_says_so_instead_of_an_empty_panel(self):
        self.assertIn("recorded no time to replay", self.page_without_time())

    def page_without_time(self):
        from orchestration.web import server
        return server.render_replay({"empty": True, "steps": [], "duration": 0, "boundaries": []}, "x")


if __name__ == "__main__":
    unittest.main()
