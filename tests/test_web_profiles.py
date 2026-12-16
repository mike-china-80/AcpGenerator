"""The read-only profile surface and the pin banner (`W3`, `R-OG-7`).

Four subjects:

* the served id set **is** the `agents/*.md` file set, and each body is the file's
  own bytes (`R-OG-7.1`, `R-OG-7.2`);
* the surface is read-only: every non-safe method under `/api/profiles` answers
  `405` with its own `Allow`, no page carries an edit, save, upload or draft
  control, and a walk over every served document leaves the profile files
  untouched and `git status --porcelain -- agents/` empty (`R-OG-7.5`);
* the pin banner appears when the authority moved on disk and **not** when it did
  not - proved on a perturbed copy and on the real file (`R-OG-7.4`);
* a profile id is a file stem: a separator, a `..` segment or a leading dot is
  refused before any open.
"""

import hashlib
import re
import subprocess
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
from orchestration import pins  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

AGENTS = REPO_ROOT / "agents"
AUTHORITY = REPO_ROOT / pins.AUTHORITY_PATH


def profile_files():
    return sorted(path.stem for path in AGENTS.glob("*.md"))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class ProfileListTests(unittest.TestCase):
    """`R-OG-7.1`: the id set equals the files, and each carries its dimension."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_id_set_equals_the_agents_directory(self):
        status, payload = self.running.json("/api/profiles")
        self.assertEqual(status, 200)
        self.assertEqual([row["id"] for row in payload["profiles"]], profile_files())
        self.assertEqual(payload["count"], len(profile_files()))

    def test_every_profile_carries_a_declared_dimension(self):
        _status, payload = self.running.json("/api/profiles")
        for row in payload["profiles"]:
            with self.subTest(profile=row["id"]):
                self.assertIn(row["id"], views_json.PROFILE_DIMENSIONS)
                self.assertNotEqual(row["dimension"], views_json.PROFILE_UNDECLARED)

    def test_an_unknown_profile_id_renders_not_declared(self):
        """The control: the table is a lookup, so a missing id is visible."""

        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            (target / "developer.md").write_text("# Developer\n", encoding="utf-8")
            (target / "unlisted_role.md").write_text("# Unlisted\n", encoding="utf-8")
            report = views_json.profiles(target)
        dimensions = {row["id"]: row["dimension"] for row in report["profiles"]}
        self.assertEqual(dimensions["developer"], "implementation")
        self.assertEqual(dimensions["unlisted_role"], views_json.PROFILE_UNDECLARED)

    def test_the_page_lists_every_profile_with_a_link(self):
        _status, _headers, body = self.running.get("/profiles")
        for stem in profile_files():
            with self.subTest(profile=stem):
                self.assertIn(f'href="/profiles/{stem}"', body)


class ProfileBodyTests(unittest.TestCase):
    """`R-OG-7.2`: the body is the file, byte for byte."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_body_equals_its_file(self):
        for stem in profile_files():
            with self.subTest(profile=stem):
                status, payload = self.running.json(f"/api/profiles/{stem}")
                self.assertEqual(status, 200)
                self.assertEqual(payload["text"], (AGENTS / f"{stem}.md").read_text(encoding="utf-8"))

    def test_the_dimension_travels_with_the_body(self):
        _status, payload = self.running.json("/api/profiles/tester")
        self.assertEqual(payload["dimension"], "verification")

    def test_an_unknown_profile_answers_404_with_one_sentence(self):
        status, _headers, body = self.running.get("/api/profiles/no_such_role")
        self.assertEqual(status, 404)
        self.assertIn("error", body)
        self.assertNotIn(str(REPO_ROOT), body)

    def test_a_separator_or_a_dot_segment_is_refused_before_any_open(self):
        for candidate in ("..", ".git", "..%2Fagents", "sub%2Frole", "devel..oper"):
            with self.subTest(candidate=candidate):
                status, _headers, _body = self.running.get(f"/api/profiles/{candidate}")
                self.assertEqual(status, 404, candidate)

    def test_an_absolute_path_is_not_a_profile_id(self):
        for candidate in ("C%3A%5CWindows", "%2Fetc%2Fpasswd"):
            with self.subTest(candidate=candidate):
                status, _headers, _body = self.running.get(f"/api/profiles/{candidate}")
                self.assertEqual(status, 404, candidate)

    def test_the_profile_page_carries_the_text_and_no_control(self):
        """A profile page is text: no answer control, no action, no editing.

        One `<select>` is on every page since `I6` - the theme picker of
        `R-OG-18.1` - so the row names it: it is the only control this document
        may carry, and the profile's own text is not one.
        """

        _status, _headers, body = self.running.get("/profiles/developer")
        self.assertIn("Developer", body)
        # v2.9.3 (R-OG-60.2) changed this test: a profile is rendered, with its name as title
        # and a way back, and none of its Markdown source (`**`, `##`) is shown.
        self.assertIn("<h2>Developer</h2>", body)
        self.assertIn('id="profiles-back" href="/profiles"', body)
        self.assertNotIn("**", body)
        self.assertNotRegex(body, r"(?m)^#{1,6} ")
        self.assertIn("<strong>", body)
        # v2.9.0 (R-OG-47.3, D10): the navigation carries one search field on every page;
        # it is the shell's, not the profile's, so the scan reads the page without it.
        body = re.sub(r'<div class="finder".*?</div>', "", body, flags=re.S)
        for forbidden in ("<form", "<input", "<textarea", "contenteditable", "<button"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, body)
        self.assertEqual(body.count("<select"), 1, "the theme picker and nothing else")
        self.assertIn('<select id="theme">', body)

    def test_the_profile_page_has_one_h1_equal_to_its_title(self):
        _status, _headers, body = self.running.get("/profiles/developer")
        self.assertEqual(body.count("<h1>"), 1)
        self.assertIn("<title>Role profile</title>", body)
        self.assertIn("<h1>Role profile</h1>", body)
        levels = [int(level) for level in re.findall(r"<h([1-6])[ >]", body)]
        previous = 0
        for level in levels:
            self.assertLessEqual(level - previous, 1, levels)
            previous = level

    def test_an_unknown_profile_page_answers_404(self):
        status, _headers, body = self.running.get("/profiles/no_such_role")
        self.assertEqual(status, 404)
        self.assertEqual(body, server.BODY_NOT_FOUND)


class ReadOnlySurfaceTests(unittest.TestCase):
    """`R-OG-7.5`: every non-safe method answers 405, and a walk moves no file."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_non_safe_method_answers_405_with_its_own_allow(self):
        for path in ("/api/profiles", "/api/profiles/developer"):
            for method in ("POST", "PUT", "PATCH", "DELETE"):
                with self.subTest(path=path, method=method):
                    status, headers, _body = self.running.request(
                        method, path, headers={"Origin": self.running.origin}
                    )
                    self.assertEqual(status, 405, path)
                    self.assertEqual(headers.get("Allow"), "HEAD, GET")

    def test_the_same_post_without_an_origin_is_403_before_any_route(self):
        status, _headers, body = self.running.request("POST", "/api/profiles/developer")
        self.assertEqual(status, 403)
        self.assertEqual(body, server.BODY_FORBIDDEN)

    def test_a_walk_over_every_document_moves_no_profile(self):
        before = {stem: digest(AGENTS / f"{stem}.md") for stem in profile_files()}
        for stem in profile_files():
            self.running.get(f"/profiles/{stem}")
            self.running.get(f"/api/profiles/{stem}")
        self.running.get("/profiles")
        self.running.get("/api/profiles")
        after = {stem: digest(AGENTS / f"{stem}.md") for stem in profile_files()}
        self.assertEqual(after, before)

    def test_git_sees_no_change_under_agents(self):
        result = subprocess.run(
            ["git", "status", "--porcelain", "--", "agents"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "", "the profile walk wrote a file")

    def test_the_route_table_carries_no_mutating_profile_row(self):
        for row in server.ROUTE_TABLE:
            if row[0].startswith("/api/profiles"):
                with self.subTest(row=row[0]):
                    self.assertEqual(set(row[1]), {"HEAD", "GET"})


class PinBannerTests(unittest.TestCase):
    """`R-OG-7.4`: the banner on a moved pin, and silence on a pinned one."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_shipped_authority_is_pinned(self):
        self.assertEqual(pins.verdict(AUTHORITY), pins.PINNED)

    def test_the_unperturbed_authority_renders_no_banner(self):
        self.assertEqual(views_json.pin_banner(AUTHORITY), "")
        _status, _headers, body = self.running.get("/profiles")
        self.assertNotIn(views_json.PIN_MOVED_TEXT, body)
        self.assertNotIn('class="pin"', body)

    def test_a_perturbed_copy_renders_the_banner(self):
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "authority.spec"
            copy.write_bytes(AUTHORITY.read_bytes() + b"\nperturbed\n")
            self.assertEqual(views_json.pin_banner(copy), views_json.PIN_MOVED_TEXT)

    def test_a_missing_authority_measures_moved_rather_than_pinned(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(
                views_json.pin_banner(Path(directory) / "absent.spec"),
                views_json.PIN_MOVED_TEXT,
            )

    def test_the_page_renders_the_banner_when_the_authority_moved(self):
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "authority.spec"
            copy.write_bytes(AUTHORITY.read_bytes() + b"\nperturbed\n")
            original = self.running.server.authority_file
            self.running.server.authority_file = copy
            try:
                _status, _headers, body = self.running.get("/profiles")
                profile_page = self.running.get("/profiles/developer")[2]
            finally:
                self.running.server.authority_file = original
        self.assertEqual(body.count(views_json.PIN_MOVED_TEXT), 1)
        self.assertIn(f'role="status">{views_json.PIN_MOVED_TEXT}', body)
        self.assertIn(views_json.PIN_MOVED_TEXT, profile_page)

    def test_the_banner_is_static_text_and_carries_no_control(self):
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "authority.spec"
            copy.write_bytes(AUTHORITY.read_bytes() + b"\nperturbed\n")
            rendered = server.pin_banner(copy)
        self.assertTrue(rendered.startswith('<p class="pin" role="status">'))
        self.assertNotIn("<button", rendered)
        self.assertNotIn("<a ", rendered)

    def test_the_hub_status_carries_the_same_verdict(self):
        status, payload = self.running.json("/api/hub/status")
        self.assertEqual(status, 200)
        self.assertEqual(payload["pin"], pins.PINNED)


if __name__ == "__main__":
    unittest.main()
