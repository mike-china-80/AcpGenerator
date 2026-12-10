"""`R-OG-38.4`: a task costs no more controls than its budget says.

The budget file is `docs/design/journeys.json`. The count is read from the served page, so it
needs no browser: the focusable controls before the task's primary action.
"""

import json
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO_ROOT), str(REPO_ROOT / "tests")]

import support.seed_orchestration as seeder  # noqa: E402
from orchestration.web import server  # noqa: E402

BUDGETS = REPO_ROOT / "docs" / "design" / "journeys.json"
FOCUSABLE = {"a", "button", "input", "select", "textarea"}


class ControlCounter(HTMLParser):
    """Counts the enabled, visible controls met before the one carrying the marker."""

    def __init__(self, marker):
        super().__init__()
        key, _, value = marker.partition("=")
        self.key, self.value = key, value
        self.count = 0
        self.before = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in FOCUSABLE or "disabled" in attrs or attrs.get("type") == "hidden":
            return
        if self.before is None and attrs.get(self.key) == self.value:
            self.before = self.count
        self.count += 1


def controls_before(body, marker):
    counter = ControlCounter(marker)
    counter.feed(body)
    return counter.before


class JourneyBudgetTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        seeder.seed(self.root, runs=1, running=False, questions=False)
        self.budgets = json.loads(BUDGETS.read_text(encoding="utf-8"))["journeys"]

    def body(self, page):
        self.assertEqual(page, "/launch", "add the renderer of a new page here")
        return server.render_launch_page("127.0.0.1:1", "OK", root=self.root)

    def test_every_task_stays_within_its_current_budget(self):
        self.assertTrue(self.budgets, "the budget file must name at least one task")
        for journey in self.budgets:
            with self.subTest(task=journey["id"]):
                cost = controls_before(self.body(journey["page"]), journey["primary_action"])
                self.assertIsNotNone(cost, "the primary action is not on the page")
                self.assertLessEqual(
                    cost, journey["controls_before"]["current"],
                    "the task costs more controls than its budget: lower the page, or raise "
                    "the budget with a reason in the task note",
                )
                self.assertLessEqual(
                    journey["controls_before"]["target"], journey["controls_before"]["current"]
                )

    def test_a_page_with_a_longer_path_reddens_the_check(self):
        """The plant: twenty extra controls before the button push the count over."""

        body = self.body("/launch")
        planted = body.replace("<main", "<main>" + "<input>" * 20 + "<span", 1)
        budget = self.budgets[0]
        self.assertGreater(
            controls_before(planted, budget["primary_action"]),
            budget["controls_before"]["current"],
        )


if __name__ == "__main__":
    unittest.main()
