"""The version in the footer of every page (`R-OG-66`) and the locked header (`R-OG-58.6`)."""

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

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import delivery  # noqa: E402
from orchestration.web import server  # noqa: E402

PAGES = ("/", "/run/{id}", "/questions", "/profiles", "/profiles/developer", "/providers",
         "/ollama", "/launch", "/map", "/consult", "/consult/{id}")
HEADER = re.compile(r"<header class=\"topbar\">.*?</header>", re.S)
FOOTER = re.compile(r"<footer>(.*?)</footer>", re.S)
VERSION = re.compile(r'<footer>.*<p class="version" id="version">([^<]*)</p>.*</footer>', re.S)
#: The one link to Consult, which R-OG-72.2 puts first in every footer.
CONSULT_LINK_PREFIX = '<p class="note"><a id="consult-link" href="/consult"'


class VersionFooterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=2, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def pages(self):
        for pattern in PAGES:
            path = (
                pattern.replace("/run/{id}", f"/runs/{self.run_id}")
                .replace("/consult/{id}", f"/consult/{fixtures.CONSULTATION_ID}")
            )
            status, _headers, body = self.running.get(path)
            self.assertEqual(status, 200, path)
            yield path, body
        status, _headers, body = self.running.get(f"/runs/{self.run_id}/steps/plan")
        self.assertEqual(status, 200)
        yield "step", body

    def test_every_page_shows_the_version_of_the_first_row(self):
        expected = f"Version {delivery.spec_release(REPO_ROOT)}"
        for path, body in self.pages():
            with self.subTest(page=path):
                found = VERSION.search(body)
                self.assertIsNotNone(found, "no version in the footer")
                self.assertEqual(found.group(1), expected)
                self.assertEqual(body.count('id="version"'), 1)

    def test_the_version_is_in_the_footer_never_in_the_header(self):
        for path, body in self.pages():
            with self.subTest(page=path):
                header = HEADER.search(body).group(0)
                self.assertNotIn("Version v", header)

    def test_the_header_markup_is_the_template_bytes_around_the_slots(self):
        """R-OG-58.6: the header is the template's own; this commit did not touch it."""

        template = (REPO_ROOT / "orchestration/web/assets/index.html").read_text(encoding="utf-8")
        own = HEADER.search(template).group(0)
        self.assertIn('<p class="brand"><span class="brand-mark" aria-hidden="true"></span>'
                      'ACP Orchestrator <small>Mission control</small></p>', own)
        self.assertEqual(own.count("{{"), 5)  # ENV HEALTH FINDER THEME NAV

    def test_an_unreadable_table_says_unknown_and_still_renders(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(server.read_version(empty), "Version unknown")
            (Path(empty) / "spec").mkdir()
            (Path(empty) / "spec" / "orchestrator_gui.md").write_text("# no table\n", encoding="utf-8")
            self.assertEqual(server.read_version(empty), "Version unknown")
        saved = dict(server._VERSION)
        try:
            server._VERSION["text"] = server.VERSION_UNKNOWN
            html = server.footer("<p>x</p>")
            self.assertIn('<p class="version" id="version">Version unknown</p>', html)
        finally:
            server._VERSION.update(saved)

    def test_the_consult_link_leads_every_footer_and_is_current_only_on_consult(self):
        """`R-OG-72.2`: the Consult link is first in every footer, marked current

        only on `/consult` itself - never on `/consult/{id}`, a step page or any
        other document (`R-OG-58.6` ties this to fix #2: the nav's own fallback no
        longer names `/consult`, so the page carries exactly one current marker).
        """

        for path, body in self.pages():
            with self.subTest(page=path):
                footer_body = FOOTER.search(body).group(1)
                self.assertTrue(
                    footer_body.lstrip().startswith(CONSULT_LINK_PREFIX),
                    "the Consult link is not first in the footer",
                )
                if path == "/consult":
                    self.assertEqual(
                        body.count('aria-current="page"'), 1,
                        "/consult carries exactly one current-page marker",
                    )
                else:
                    self.assertEqual(
                        footer_body.count('aria-current="page"'), 0,
                        "only /consult marks the Consult link current",
                    )

    def test_the_version_is_read_once_not_per_request(self):
        first = server.version_text()
        saved = dict(server._VERSION)
        try:
            server._VERSION["text"] = "Version v0.0.1"
            self.assertEqual(server.version_text(), "Version v0.0.1")
        finally:
            server._VERSION.update(saved)
        self.assertEqual(server.version_text(), first)


if __name__ == "__main__":
    unittest.main()
