"""v2.9.3 (R-OG-60.2, R-OG-60.4): a run shows its request first, a profile is drawn, and the
run search is on the Runs page only. Offline, on one seeded console."""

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
from orchestration.web import server  # noqa: E402


class ReviewScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_request_comes_before_the_first_step(self):
        """R-OG-60.2."""

        _s, _h, body = self.running.get(f"/runs/{self.run_id}")
        self.assertIn('id="request-title"', body)
        self.assertLess(body.index('id="request-title"'), body.index('id="steps-title"'))
        self.assertIn("seed the console state", body)

    def test_a_request_is_escaped(self):
        card = server.request_card({"request": "<script>alert(1)</script>"})
        self.assertNotIn("<script>", card)

    def test_a_profile_holds_no_markdown_source_and_every_profile_has_a_way_back(self):
        for profile in ("developer", "architect", "team_lead"):
            with self.subTest(profile=profile):
                _s, _h, body = self.running.get(f"/profiles/{profile}")
                main = body[body.index("<main"):body.index("</main>")]
                self.assertNotIn("**", main)
                self.assertNotRegex(main, r"(?m)^#{1,6} ")
                self.assertIn('href="/profiles"', main)

    def test_the_markdown_draws_no_link_no_image_and_no_raw_html(self):
        html = server.markdown_blocks("## A\n\n[x](javascript:alert(1)) <img src=x onerror=1> **b**\n")
        self.assertNotIn("<img", html)
        self.assertNotIn("<a ", html)
        self.assertIn("&lt;img", html)
        self.assertIn("<strong>b</strong>", html)

    def test_the_run_search_is_on_the_runs_page_only(self):
        """R-OG-60.4."""

        for path in ("/", "/launch", "/questions", "/profiles", "/providers", "/ollama",
                     f"/runs/{self.run_id}", "/profiles/developer"):
            with self.subTest(path=path):
                _s, _h, body = self.running.get(path)
                self.assertEqual('id="find"' in body, path == "/")

    def test_the_tabs_hold_on_one_scrolling_row_on_a_phone(self):
        css = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.css").read_text(encoding="utf-8")
        blocks = re.findall(r"@media \(max-width: 40rem\) \{(?:(?!\n\}).)*?\n  nav ul \{([^}]*)\}", css, re.S)
        self.assertTrue(blocks)
        self.assertIn("flex-wrap: nowrap", blocks[-1])
        self.assertIn("overflow-x: scroll", blocks[-1])


if __name__ == "__main__":
    unittest.main()
