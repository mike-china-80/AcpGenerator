"""`R-OG-64.5`: a run that reports no delegation has no "declared, not used" link."""

import unittest

from orchestration.web import server

FLOW = {"phases": ["plan"], "roles": ["team_lead", "tester"],
        "rows": [{"n": 1, "phase": "plan", "from": "team_lead", "to": "tester", "kind": "assigns", "source": "t"}]}


class UnreportedTests(unittest.TestCase):
    def test_nothing_reported_is_not_unused(self):
        shown, classes, _counts, reasons = server.overlay_flow(FLOW, [], reported=False)
        self.assertEqual(classes, {1: "unreported"})
        self.assertEqual(reasons[1], server.UNREPORTED_REASON)
        self.assertNotIn(' unused"', server.map_svg(shown, None, classes))
        self.assertIn("declared, not reported for this run", server.map_list(shown, classes, server.OVERLAY_WORDS))
        self.assertIn("dashed ring", server.overlay_legend())

    def test_a_reporting_run_still_says_unused(self):
        self.assertEqual(server.overlay_flow(FLOW, [], reported=True)[1], {1: "unused"})
