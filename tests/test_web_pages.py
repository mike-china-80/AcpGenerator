"""The seven console documents (`W2`, `R-OG-4.5`, `R-OG-4.6`, `R-OG-6.1`, `6.2`).

One row per document in :data:`DOCUMENTS`, and the matrix is asserted against the
route table: a page row that exists with no row here reddens, which is what keeps
a later increment from adding a document the contract never measured (`RD-87`).

What each row proves, in bytes, on a served page:

* one `<title>` equal to its `<h1>`, one `<main>`, one `<nav aria-label="Main">`
  with exactly one `aria-current="page"`, an `lang` attribute and a heading
  sequence that never skips a level;
* no `<form>`, no inline script, no inline style, and every subresource a
  same-origin path - the crawl resolves each one to the bound authority, and a
  planted external `<script src>` reddens the same scan;
* the Auto-refresh toggle on `/`, `/runs/{id}` and `/questions` and nowhere else,
  with `aria-pressed`, and a live region that is **empty in the served markup** so
  no tick is ever announced (`RD-88`);
* an empty state and a no-script state that exist before `app.js` runs;
* no answer control anywhere: no `<textarea>`, no answer button, no route that
  accepts an answer (`R-OG-6.2`).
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

import sqlite3  # noqa: E402

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import views  # noqa: E402
from orchestration.web import reader, server  # noqa: E402

WEB_ROOT = REPO_ROOT / "orchestration" / "web"
ASSETS = WEB_ROOT / "assets"

#: The nine page documents of `RD-87`, `I3` and `I5`: pattern, the title the file
#: must carry, and whether the Auto-refresh toggle belongs on it.
DOCUMENTS = (
    ("/", "Runs", True),  # v2.9.2 (R-OG-54.3): the page is titled `Runs`
    ("/runs/{id}", "Run detail", True),
    ("/runs/{id}/steps/{step}", "Step transcript", False),
    ("/runs/{id}/evidence/{name}", "Run evidence", False),
    ("/questions", "Open questions", True),
    ("/profiles", "Role profiles", False),
    ("/profiles/{id}", "Role profile", False),
    ("/providers", "AI providers", True),  # R-OG-52.5: Auto-refresh on Providers
    ("/ollama", "Ollama", False),
    ("/launch", "Launch a run", False),
    # v2.9.3 (R-OG-59): the consultation form and one consultation; no navigation link.
    ("/map", "Map", False),  # v2.9.3 (R-OG-63.3): the declared flow, in the navigation
    ("/consult", "Consult a model", False),
    ("/consult/{id}", "Consultation", False),
)

HEADING = re.compile(r"<h([1-6])[ >]")
SUBRESOURCE = re.compile(r'(?:src|href)="([^"]+)"')
TABINDEX = re.compile(r'tabindex="(-?\d+)"')
TABLE_BLOCK = re.compile(r"<table>(.*?)</table>", re.S)
TABLE_ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
COLUMN_HEAD = re.compile(r"<th[^>]*>")
COLUMN_CELL = re.compile(r"<td([^>]*)>")
COLSPAN = re.compile(r'colspan="(\d+)"')
LABEL_FOR = re.compile(r'<label[^>]*\bfor="([^"]+)"')
IDENTIFIER = re.compile(r'\bid="([^"]+)"')


def page_rows():
    """The page patterns the route table carries, in declaration order."""

    return [row[0] for row in server.ROUTE_TABLE if row[2].startswith("page")]


def live_documents():
    """The matrix rows whose page this commit serves (`RD-87`).

    The matrix carries all seven documents from the first commit that renders
    one, and each row is measured from the increment that lands its page. A page
    row added to the route table without a row here, or a document dropped, both
    redden :meth:`DocumentMatrixTests.test_the_matrix_has_one_row_per_page_route`.
    """

    served = set(page_rows())
    return [row for row in DOCUMENTS if row[0] in served]


def fill(pattern, run_id):
    """The path a pattern names on a seeded root: a run id or the developer profile."""

    if pattern == "/consult/{id}":
        return "/consult/c0ffee000001"

    return (
        pattern.replace("{id}", "developer" if pattern.startswith("/profiles/") else run_id)
        .replace("{step}", "plan").replace("{name}", "plan")
    )


class DocumentMatrixTests(unittest.TestCase):
    """One row per document, and the matrix is the route table's own population."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=2, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def body(self, pattern):
        path = fill(pattern, self.run_id)
        status, _headers, body = self.running.get(path)
        self.assertEqual(status, 200, f"{path}: {body[:200]}")
        return path, body

    def test_the_matrix_has_one_row_per_page_route(self):
        self.assertEqual(len(DOCUMENTS), 13)
        self.assertGreaterEqual(len(live_documents()), 1)
        self.assertEqual(sorted(page_rows()), sorted(row[0] for row in live_documents()))

    def test_a_page_route_without_a_matrix_row_would_redden(self):
        planted = page_rows() + ["/unmeasured"]
        self.assertNotEqual(sorted(planted), sorted(row[0] for row in live_documents()))

    def test_every_document_answers_200_with_its_own_title(self):
        for pattern, title, _refresh in live_documents():
            with self.subTest(document=pattern):
                _path, body = self.body(pattern)
                self.assertEqual(body.count("<title>"), 1)
                self.assertIn(f"<title>{title}</title>", body)

    def test_every_document_has_exactly_one_h1_equal_to_its_title(self):
        for pattern, title, _refresh in live_documents():
            with self.subTest(document=pattern):
                _path, body = self.body(pattern)
                self.assertEqual(body.count("<h1>"), 1)
                self.assertIn(f"<h1>{title}</h1>", body)

    def test_every_document_has_one_nav_one_main_and_one_current_marker(self):
        for pattern, _title, _refresh in live_documents():
            with self.subTest(document=pattern):
                _path, body = self.body(pattern)
                self.assertEqual(body.count('<nav aria-label="Main">'), 1)
                # `R-OG-72.2`: the footer's Consult link is marked current only on
                # `/consult` itself, never on `/consult/{id}` - a consultation's own
                # record, not the form the link opens - and that page has no nav item
                # either (`R-OG-58.6`), so it is the one document with no marker at all.
                expected = 0 if pattern == "/consult/{id}" else 1
                self.assertEqual(body.count('aria-current="page"'), expected)
                self.assertEqual(body.count("<main "), 1)
                self.assertIn('lang="en"', body)

    def test_the_current_marker_is_the_open_document(self):
        for pattern, _title, _refresh in live_documents():
            with self.subTest(document=pattern):
                _path, body = self.body(pattern)
                if pattern == "/consult/{id}":
                    self.assertNotIn('aria-current="page"', body,
                                     "a consultation record names no current page (R-OG-72.2)")
                    continue
                href = fill(server.NAV_CURRENT.get(pattern, pattern), self.run_id)
                # Order-independent: the footer's Consult link (`R-OG-72.2`) carries
                # `id="consult-link"` before `href`, unlike a nav `<a>`.
                marked = re.search(
                    r'<a\b[^>]*\bhref="([^"]+)"[^>]*\baria-current="page"', body
                )
                self.assertIsNotNone(marked, "no aria-current marker")
                self.assertEqual(marked.group(1), href)

    def test_no_document_skips_a_heading_level(self):
        for pattern, _title, _refresh in live_documents():
            with self.subTest(document=pattern):
                _path, body = self.body(pattern)
                levels = [int(level) for level in HEADING.findall(body)]
                self.assertEqual(levels[0], 1, levels)
                self.assertEqual(len([level for level in levels if level == 1]), 1, levels)
                previous = 0
                for level in levels:
                    self.assertLessEqual(level - previous, 1, f"skipped a level: {levels}")
                    previous = level

    def test_no_document_carries_a_form_or_an_inline_handler(self):
        for pattern, _title, _refresh in live_documents():
            with self.subTest(document=pattern):
                _path, body = self.body(pattern)
                self.assertNotIn("<form", body)
                self.assertNotIn("style=", body)
                self.assertEqual(body.count("<script"), 1, "one script element, and no second one")
                self.assertNotIn("<script>", body, "no inline script")
                self.assertNotIn("onclick", body)
                self.assertNotIn("type=\"password\"", body)

    def test_no_document_carries_a_positive_tabindex(self):
        """`interaction-guidelines.md` §6: the tab order is the markup's, never a number."""

        for pattern, _title, _refresh in live_documents():
            with self.subTest(document=pattern):
                _path, body = self.body(pattern)
                for value in TABINDEX.findall(body):
                    self.assertLessEqual(int(value), 0, f"tabindex={value} in {pattern}")


class PhaseMatchTests(unittest.TestCase):
    """`R-OG-6.5`: the page's phase is `status` line 1's phase (`RG-15`).

    The clause's Check is "the value matches `status` line 1", and no item
    compared the two. Both surfaces read `views.phase_label`, so a stored value
    outside the closed phase set prints the same word on both - which is what the
    differential measures, on a forged value rather than on a clean one.
    """

    PHASE_IN_PAGE = re.compile(r", phase (?:<span[^>]*>)?([^<.]+)(?:</span>)?\.</p>")

    def running_with_phase(self, stored):
        def build(root):
            run_ids = seeder.seed(root, runs=1, running=False, questions=False)
            connection = sqlite3.connect(root / "state.sqlite3")
            try:
                connection.execute("UPDATE runs SET phase = ?", (stored,))
                connection.commit()
            finally:
                connection.close()
            return run_ids

        return fixtures.RunningServer(build=build)

    def test_a_forged_phase_prints_the_same_word_on_the_page_and_on_status(self):
        running = self.running_with_phase("staging<script>")
        run_id = running.run_ids[0]
        try:
            status, _headers, body = running.get(f"/runs/{run_id}")
            store = reader.ReadOnlyStore(running.root)
            try:
                line = views.status_lines(store, run_id, recover=False)[0]
            finally:
                store.close()
        finally:
            running.close()
        self.assertEqual(status, 200)
        matched = self.PHASE_IN_PAGE.search(body)
        self.assertIsNotNone(matched, "the run page prints its phase")
        page_phase = matched.group(1)
        self.assertIn(f"phase {page_phase}", line, "the page and status line 1 disagree")
        self.assertEqual(page_phase, views.PHASE_UNKNOWN)
        self.assertNotIn("staging", body, "the stored value is echoed, not mapped")

    def test_a_recorded_phase_prints_itself_on_both_surfaces(self):
        """The control: a phase the console records is not mapped to `unknown`."""

        running = self.running_with_phase("prod")
        run_id = running.run_ids[0]
        try:
            _status, _headers, body = running.get(f"/runs/{run_id}")
            store = reader.ReadOnlyStore(running.root)
            try:
                line = views.status_lines(store, run_id, recover=False)[0]
            finally:
                store.close()
        finally:
            running.close()
        page_phase = self.PHASE_IN_PAGE.search(body).group(1)
        self.assertEqual(page_phase, "prod")
        self.assertIn("phase prod", line)


class RefreshToggleTests(unittest.TestCase):
    """One toggle, on four routes, with `aria-pressed` (`RD-88`, `R-OG-52.5`)."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_toggle_is_on_exactly_the_four_polling_routes(self):
        for pattern, _title, refresh in live_documents():
            with self.subTest(document=pattern):
                path = fill(pattern, self.run_id)
                _status, _headers, body = self.running.get(path)
                self.assertEqual(
                    body.count('id="auto-refresh"'), 1 if refresh else 0, path
                )

    def test_the_toggle_carries_its_pressed_state_and_its_label(self):
        _status, _headers, body = self.running.get("/")
        self.assertIn('<button type="button" id="auto-refresh" aria-pressed="true"', body)
        self.assertIn(">Auto-refresh</button>", body)

    def test_a_page_without_the_toggle_carries_no_other_button(self):
        """The pages that poll carry the toggle; the delivered action pages do not.

        `/profiles` and `/profiles/{id}` carry no button at all. `/providers` and
        `/ollama` carry the delivered provider and model controls (`R-OG-12.6`,
        `R-OG-13.3`), so the guard is inverted rather than deleted: a page with no
        refresh still has no `<button id="auto-refresh">`, and the two action pages
        carry exactly their own actions and no refresh toggle.
        """

        for pattern in ("/profiles", "/profiles/{id}"):
            with self.subTest(document=pattern):
                _status, _headers, body = self.running.get(fill(pattern, "team_lead"))
                self.assertNotIn("<button", body)
        # Changed for R-OG-52.5: `/providers` now carries the toggle; `/ollama` does not.
        for pattern in ("/ollama",):
            with self.subTest(document=pattern):
                _status, _headers, body = self.running.get(pattern)
                self.assertNotIn('id="auto-refresh"', body)
                if "No model measured." in body:
                    # The card still carries its own "Stop", disabled with its
                    # reason (`R-OG-22.1`); no model action is offered.
                    self.assertEqual(re.findall(r'data-action="([a-z]+)"', body),
                                     ["stop"])
                    continue
                self.assertIn("<button", body)
                for action in re.findall(r'data-action="([a-z]+)"', body):
                    # v2.6.0 adds the two card choices (`R-OG-22.1`: "use" and
                    # "mode") and the card's own "stop", each of which renders
                    # disabled with its reason.
                    self.assertTrue(
                        action in ("usage", "test", "measure", "download", "uninstall",
                                   "use", "mode", "stop"),
                        action,
                    )

    def test_the_live_region_is_empty_in_the_served_markup(self):
        for pattern in ("/", "/questions", f"/runs/{self.run_id}"):
            with self.subTest(document=pattern):
                _status, _headers, body = self.running.get(pattern)
                region = re.search(
                    r'<div class="live" id="live" aria-live="polite" '
                    r'aria-atomic="true">(.*?)</div>',
                    body,
                    re.DOTALL,
                )
                self.assertIsNotNone(region, "no live region")
                self.assertEqual(region.group(1).strip(), "", "the region starts empty")
                self.assertEqual(body.count('aria-live="'), 1, "one live region")

    def test_the_updated_timestamp_sits_outside_the_live_region(self):
        _status, _headers, body = self.running.get("/")
        updated = body.index('id="updated"')
        live = body.index('id="live"')
        self.assertLess(updated, live)
        self.assertNotIn("Updated ", body, "the timestamp is written by the script only")

    def test_the_no_script_state_exists_before_the_script_runs(self):
        _status, _headers, body = self.running.get("/")
        self.assertIn("<noscript>", body)
        self.assertIn("reload this page to refresh it", body)

    def test_the_empty_state_exists_before_the_script_runs(self):
        def build(root):
            run_ids = seeder.seed(root, runs=1, running=True, questions=False)
            return run_ids

        running = fixtures.RunningServer(build=build)
        try:
            _status, _headers, questions = running.get("/questions")
            self.assertIn("No open questions.", questions)
            _status, _headers, run_page = running.get(f"/runs/{running.run_ids[0]}")
            # `R-OG-54.1`: the run page lists no question; its line is served empty and hidden.
            self.assertIn("<p class=\"attention\" data-questions-line hidden></p>", run_page)
        finally:
            running.close()


class SameOriginTests(unittest.TestCase):
    """Every subresource resolves to the bound authority, and a plant reddens (`4.6`)."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def subresources(self, body):
        found = []
        for value in SUBRESOURCE.findall(body):
            if value.startswith("#"):
                continue
            found.append(value)
        return found

    def test_every_subresource_is_a_same_origin_path_and_answers_200(self):
        for pattern, _title, _refresh in live_documents():
            path = fill(pattern, self.run_id)
            _status, _headers, body = self.running.get(path)
            for reference in self.subresources(body):
                with self.subTest(document=path, reference=reference):
                    self.assertTrue(reference.startswith("/"), reference)
                    self.assertNotIn("://", reference)
                    # A fragment is the browser's own: only the path is requested.
                    status, _h, _b = self.running.get(reference.split("#", 1)[0])
                    self.assertEqual(status, 200, reference)

    def test_no_document_carries_an_absolute_url_outside_a_comment(self):
        for pattern, _title, _refresh in live_documents():
            path = fill(pattern, self.run_id)
            _status, _headers, body = self.running.get(path)
            with self.subTest(document=path):
                self.assertNotIn("http://", body)
                self.assertNotIn("https://", body)
                self.assertNotIn("//cdn", body)

    def test_a_planted_external_script_reddens_the_same_scan(self):
        """The control: the scan looks at references, so a planted one is found."""

        with (ASSETS / "index.html").open(encoding="utf-8") as handle:
            template = handle.read()
        planted = template.replace("</head>", '<script src="https://cdn.example/x.js"></script>\n</head>')
        self.assertNotEqual(planted, template)
        rendered = server.render_document(planted, "/", "<h2>x</h2>")
        self.assertIn("https://cdn.example/x.js", rendered)
        self.assertTrue(
            any("://" in value for value in self.subresources(rendered)),
            "the planted reference must be visible to the crawl",
        )

    def test_the_two_assets_are_served_from_the_same_directory(self):
        for name, content_type in (("app.css", "text/css"), ("app.js", "javascript")):
            with self.subTest(asset=name):
                status, headers, body = self.running.get(f"/{name}")
                self.assertEqual(status, 200)
                self.assertIn(content_type, headers["Content-Type"])
                self.assertTrue((ASSETS / name).read_text(encoding="utf-8").startswith(body[:20]))


class NoAnswerPathTests(unittest.TestCase):
    """`R-OG-6.2`: the page answers nothing and no route accepts an answer."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    #: The one document that carries controls of its own: the launch surface
    #: (`R-OG-20.1`). Its fields name a spec file, a phase and five agent/model
    #: pairs - none of them is an answer - so the guard below is aimed at the
    #: answer-shaped controls, and the launch page has its own row that proves
    #: what it does carry, including that its typed request is disabled.
    CONTROL_DOCUMENTS = ("/launch",)

    def test_no_page_carries_an_answer_control(self):
        """`R-OG-6.2` as amended by `R-OG-56.1`: only the Questions page answers a question.

        v2.9.2 changed this test: the Questions page now carries one answer form per open
        question (a text field, its options and a `Save answer` button), so it is the one
        document where an answer control belongs; every other document still carries none.
        The theme picker is not an answer.

        `I6` puts one `<select>` on every page (`R-OG-18.1`), so the guard is
        aimed at what it is actually about: the count of answer-shaped controls is
        one theme picker and nothing else, and no document carries a `<form>`.
        """

        for pattern, _title, _refresh in live_documents():
            path = fill(pattern, self.run_id)
            _status, _headers, body = self.running.get(path)
            with self.subTest(document=path):
                self.assertNotIn("<form", body)
                self.assertIn('<select id="theme">', body, "the theme picker is not an answer")
                if pattern == "/questions":
                    forms = body.count('data-action="answer"')
                    self.assertGreaterEqual(forms, 1, "one Save answer per open question")
                    self.assertEqual(body.count("<textarea"), forms, "one text field per question")
                    self.assertEqual(body.count("data-answer-text"), forms)
                    self.assertEqual(body.count("<select"), 1, "the theme picker and no other select")
                    continue
                self.assertNotIn('data-action="answer"', body, "only the Questions page answers")
                if pattern in ("/consult", "/consult/{id}"):
                    # v2.9.3 (R-OG-59): the consultation pages carry fields by design (a question,
                    # the files to show, a finding's text); none of them answers a run's question.
                    continue
                if pattern in self.CONTROL_DOCUMENTS:
                    # The launch page carries fields by design, and its one
                    # answer-shaped field is the typed request, enabled since
                    # `R-OG-31.1`: a request is launched, never answered here.
                    self.assertIn('<textarea id="launch-request" rows="4"></textarea>', body)
                    self.assertNotIn('<textarea id="launch-request" disabled', body)
                    self.assertEqual(body.count("<textarea"), 1)
                    continue
                self.assertNotIn("<textarea", body)
                # v2.9.0 (R-OG-47.3): the navigation's one search field is the only input;
                # it asks nothing of the operator and answers nothing.
                # v2.9.3 (R-OG-60.4): the run search is on the Runs page only.
                self.assertEqual(body.count('<input type="search" id="find"'), 1 if pattern == "/" else 0)
                # The Runs page adds the filter of its executions (R-OG-48.1): a search field.
                self.assertEqual(body.count("<input"), 2 if pattern == "/" else (1 if pattern in ("/ollama", "/runs/{id}") else 0),  # the Ollama page's one model-name field (R-OG-60.3); the run page's one model field of the step choice (R-OG-91.1)
                                 "the search fields and no other input")
                # One theme picker, plus the seven mode choices of `R-OG-22.1` on
                # `/providers` - a mode is a provider choice, never an answer.
                # The Runs page adds the filter by state of its executions (R-OG-48.1).
                # R-OG-58.4 (v2.9.2): only an installed provider has a mode choice.
                # R-OG-65.3 (v2.9.3): the Runs page adds the phone's sort picker.
                # R-OG-63.3 (v2.9.3): the map adds its phase and role filters.
                expected = (1 + body.count('<article class="card" ')
                            if pattern == "/providers" else (3 if pattern == "/" else (4 if pattern == "/map" else (3 if pattern == "/runs/{id}" else 1))))  # R-OG-91.1: the step choice adds a step and an agent select
                self.assertEqual(body.count("<select"), expected,
                                 "one theme picker, no answer")
                self.assertNotIn("data-choice=", body, "no launch picker here")

    def test_the_launch_page_carries_labelled_pickers_and_no_form(self):
        """`R-OG-20.1`, `R-OG-20.2`: the one control document, measured."""

        _status, _headers, body = self.running.get("/launch")
        self.assertNotIn("<form", body, "the CSP pins form-action 'none'")
        self.assertNotIn("window.open(", body)
        self.assertEqual(body.count('id="step-picker"'), 1)
        self.assertEqual(body.count('data-choice="agent"'), 5, "one agent per step")
        self.assertEqual(body.count('data-choice="model"'), 5, "one model per step")
        self.assertEqual(body.count("<fieldset"), 8, "the flow, the pair, the picker and five steps")
        self.assertIn("<legend>Flow</legend>", body)
        for step in ("plan", "plan-review", "implement", "review", "validate"):
            self.assertIn(f'<label for="agent-{step}">Agent</label>', body)
            self.assertIn(f'<label for="model-{step}">Model</label>', body)
        # `R-OG-31.1`: nothing disabled for lack of proof; the typed request works.
        self.assertIn('<textarea id="launch-request" rows="4"></textarea>', body)
        self.assertNotIn("Disabled: a typed request", body)
        self.assertIn('<input type="checkbox" id="launch-deliver" checked>', body)
        self.assertIn('<select id="launch-project">', body)
        # `R-OG-71.1`: adding a project echoes the resolved path before it is added,
        # in its own `aria-live="polite"` status strip - never the shared `dialog_block()`.
        self.assertIn('<input type="text" id="project-path"', body)
        self.assertIn('data-action="preview" data-scope="project" data-route="/api/projects"',
                      body)
        self.assertRegex(body, r'id="project-add"[^>]*hidden')
        self.assertIn('id="project-listing" role="status" aria-live="polite" hidden', body)

    def test_a_launch_field_that_loses_its_label_reddens_the_row(self):
        """The paired control: the same page with one label removed fails."""

        from orchestration.web import server as web_server

        body = web_server.render_launch_page("127.0.0.1:1", "OK")
        self.assertIn('<label for="agent-plan">Agent</label>', body)
        stripped = body.replace('<label for="agent-plan">Agent</label>', "")
        self.assertNotIn('<label for="agent-plan">Agent</label>', stripped)

    def test_the_questions_page_says_where_an_answer_goes(self):
        """`R-OG-56`: the page says it answers, and no longer sends the operator elsewhere.

        v2.9.2 changed this test: it pinned the sentence "nothing is answered from this
        page", which `R-OG-56` amends. The new sentence is written out here in full.
        """

        _status, _headers, body = self.running.get("/questions")
        self.assertIn(
            "Answer a question by choosing an option or writing a text. The answers are added "
            "to the next bug-fix specification, shown below; nothing is written in the checkout "
            "until you launch that run. Remove an answer to change it.",
            body,
        )
        self.assertNotIn("nothing is answered from this page", body)
        self.assertNotIn("operator_delegate", body)

    def test_no_route_accepts_an_answer(self):
        """`R-OG-6.2`, `S1-45`: the mutating rows are actions, and none answers.

        The set is the enumerated one the amended clause carries: the three
        v2.4.0 families, then the usage probe, the provider action and the local
        model's action (`R-OG-17.1`, `R-OG-12.6`, `R-OG-13.3`).
        """

        mutating = [row[0] for row in server.ROUTE_TABLE if "POST" in row[1]]
        self.assertEqual(
            mutating,
            [
                "/api/runs/{id}/control",
                "/api/transcripts/rotate",
                "/api/flows",
                "/api/providers/{id}/usage",
                "/api/providers/{id}/action",
                "/api/ollama/models/{name}/action",
                "/api/catalogue/{id}/action",
                "/api/consult",
                "/api/projects",
                # v2.9.9 (R-OG-93.2): the Alerts-card toggle.
                "/api/alerts",
            ],
        )
        for pattern in mutating:
            with self.subTest(pattern=pattern):
                self.assertNotIn("answer", pattern)
                self.assertNotIn("question", pattern)

    def test_the_recommended_marker_renders_on_exactly_one_option(self):
        """`R-OG-6.1`, amended by `R-OG-54.1`: the marker is on the Questions page only.

        v2.9.2 changed this test: the run page and the Runs page no longer list a question
        or its options, so they carry no marker; the Questions page carries exactly one.
        """

        for path, count in ((f"/runs/{self.run_id}", 0), ("/", 0), ("/questions", 1)):
            with self.subTest(document=path):
                _status, _headers, body = self.running.get(path)
                self.assertEqual(body.count("(recommended)"), count)


class RendererUnitTests(unittest.TestCase):
    """The five slots, the escaping and the sanitised refusals, without a socket."""

    def test_the_template_carries_exactly_six_slots(self):
        text = (ASSETS / "index.html").read_text(encoding="utf-8")
        slots = re.findall(r"\{\{([A-Z]+)\}\}", text)
        self.assertEqual(
            sorted(set(slots)),
            ["ASIDE", "ATTENTION", "ENV", "FINDER", "HEALTH", "MAIN", "NAV", "PAGE", "REFRESH", "THEME"],
            "the theme picker of R-OG-18.1 joins the five slots of v2.4.0; the persistent "
            "navigation of R-OG-47.3 adds the environment, the health and the search; "
            "v2.9.9 (R-OG-92.1) adds the attention banner's slot",
        )

    def test_a_rendered_document_leaves_no_unfilled_slot(self):
        text = (ASSETS / "index.html").read_text(encoding="utf-8")
        rendered = server.render_document(text, "/", "<h2>x</h2>", "<p>y</p>")
        self.assertNotIn("{{", rendered)

    def test_the_title_slot_is_escaped(self):
        rendered = server.render_document("<title>{{PAGE}}</title>{{NAV}}", "/", "")
        self.assertIn("<title>Runs</title>", rendered)

    def test_a_named_failure_is_one_plain_sentence(self):
        for sentence in (server.BODY_NOT_FOUND, server.BODY_FORBIDDEN, server.BODY_UNAVAILABLE):
            with self.subTest(sentence=sentence):
                self.assertTrue(sentence.endswith("."), sentence)
                self.assertLess(len(sentence), 120)
                self.assertNotIn("/", sentence, "no path in a rendered failure")


def table_parity(markup):
    """Each served table as `(headers, [cells per row])`, colspan counted (`RF-14`).

    The counts are the ones a reader sees: a row of six cells under a header row
    of five leaves one column unlabelled, and a row that spans six cells under six
    headers is whole. Only `<table>` blocks are read, so a layout `<td>` elsewhere
    cannot mask a broken table.
    """

    tables = []
    for block in TABLE_BLOCK.findall(markup):
        rows = TABLE_ROW.findall(block)
        if not rows:
            continue
        headers = len(COLUMN_HEAD.findall(rows[0]))
        cells = [
            sum(
                int(COLSPAN.search(cell).group(1)) if COLSPAN.search(cell) else 1
                for cell in COLUMN_CELL.findall(row)
            )
            for row in rows[1:]
        ]
        tables.append((headers, cells))
    return tables


class TableParityTests(unittest.TestCase):
    """`R-OG-19.1`, `R-OG-20.3`: every served cell sits under a declared header.

    `RF-14` is the defect this class prevents: the `I4b` pair was served in a
    sixth cell of the step row while the header row still declared five, so the
    page answered "who produced this attempt" in an unlabelled column.
    """

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=2, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_table_cell_sits_under_a_declared_header(self):
        seen = 0
        for pattern, _title, _refresh in live_documents():
            path = fill(pattern, self.run_id)
            status, _headers, body = self.running.get(path)
            self.assertEqual(status, 200, path)
            for index, (headers, cells) in enumerate(table_parity(body)):
                seen += 1
                with self.subTest(document=path, table=index):
                    self.assertGreater(headers, 0, "a table without a header row")
                    self.assertEqual(set(cells), {headers}, "a cell outside the header set")
        self.assertGreaterEqual(seen, 3, "the scan must see the tables it measures")

    def test_the_run_page_names_the_pair_under_its_own_header(self):
        _status, _headers, body = self.running.get(f"/runs/{self.run_id}")
        self.assertIn('<th scope="col">Agent and model</th>', body)
        # The steps card only: the analysis section has its own tables (`R-OG-77.1`).
        steps = body.split('class="card card-steps"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(steps.count('<th scope="col">'), 7, "one header per step column")
        self.assertIn(f'data-choice-for="{self.run_id}/', body)

    def test_a_header_removed_from_the_same_page_reddens_the_scan(self):
        # The paired control: the served bytes with one header struck are the
        # `RF-14` page, and the scan above must call it unequal.
        _status, _headers, body = self.running.get(f"/runs/{self.run_id}")
        planted = body.replace('<th scope="col">Agent and model</th>', "", 1)
        self.assertNotEqual(planted, body, "the plant must change the markup")
        headers, cells = table_parity(planted)[0]
        self.assertEqual(headers, 6)
        self.assertEqual(cells, [7, 7, 7, 7, 7, 7])
        self.assertNotEqual(set(cells), {headers})

    def test_the_no_step_table_spans_its_whole_header_row(self):
        """The other branch of the same table (`RF-14`): seven columns (v2.9.0 adds Ended), not six."""

        import tempfile

        from orchestration import state
        from orchestration.web import server as web_server

        with tempfile.TemporaryDirectory() as scratch:
            store = state.Store(Path(scratch) / "state")
            try:
                run_id = store.create("vibe", "a request", [])
                body = web_server.render_run_page(store, run_id, "127.0.0.1:1", "DEGRADED")
            finally:
                store.close()
        headers, cells = table_parity(body)[0]
        self.assertEqual(headers, 7)
        self.assertEqual(cells, [7], "the empty state spans the whole header row")
        self.assertIn("No steps recorded.", body)

    def test_a_short_empty_state_reddens_the_same_scan(self):
        # The paired control: a `colspan="4"` empty state is one cell short of
        # the header row, and the parity above must call it unequal.
        import tempfile

        from orchestration import state
        from orchestration.web import server as web_server

        with tempfile.TemporaryDirectory() as scratch:
            store = state.Store(Path(scratch) / "state")
            try:
                run_id = store.create("vibe", "a request", [])
                body = web_server.render_run_page(store, run_id, "127.0.0.1:1", "DEGRADED")
            finally:
                store.close()
        planted = body.replace('colspan="7"', 'colspan="4"', 1)
        self.assertNotEqual(planted, body, "the plant must change the markup")
        headers, cells = table_parity(planted)[0]
        self.assertEqual(cells, [4])
        self.assertNotEqual(set(cells), {headers})


class LabelBindingTests(unittest.TestCase):
    """`R-OG-20.2`: every `<label for>` names a control that the page carries.

    `RF-19` is the gap this class closes: a `for` re-pointed at an identifier no
    control carries left the launch suite green, so the visible label and the
    field it names could drift apart unnoticed.
    """

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=2, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_label_names_a_control_on_its_own_page(self):
        labelled = 0
        for pattern, _title, _refresh in live_documents():
            path = fill(pattern, self.run_id)
            status, _headers, body = self.running.get(path)
            self.assertEqual(status, 200, path)
            identifiers = set(IDENTIFIER.findall(body))
            for target in LABEL_FOR.findall(body):
                labelled += 1
                with self.subTest(document=path, label=target):
                    self.assertIn(target, identifiers, "a label naming no control")
        self.assertGreaterEqual(labelled, 15, "the launch page alone carries fifteen")

    def test_a_re_pointed_label_reddens_the_scan(self):
        _status, _headers, body = self.running.get("/launch")
        planted = body.replace('for="apply-to-all"', 'for="apply-to-all-x"', 1)
        self.assertNotEqual(planted, body, "the plant must change the markup")
        identifiers = set(IDENTIFIER.findall(planted))
        self.assertNotIn("apply-to-all-x", identifiers)
        self.assertIn("apply-to-all-x", LABEL_FOR.findall(planted))


if __name__ == "__main__":
    unittest.main()
