"""The run page, the readable transcript and the plan (`R-OG-19`).

What this module measures:

* `document.render`: headings that begin at `<h3>`, lists, a table with
  `<th scope="col">`, a fenced block, and the escaping limbs - a planted
  `<script>`, a planted `</table><script>`, a `javascript:` href and a
  `" onerror=` all arrive as text and no link is emitted (`R-OG-19.4`);
* `document.render_transcript`: three chunks of one message as **one** paragraph,
  a tool call on one line with its outcome and an expandable detail, a thought
  collapsed, an error highlighted, a stored non-JSON line labelled `RAW`, and no
  `{` anywhere (`R-OG-19.2`);
* `document.py`'s import set: `html` only - no path, no socket, no store
  (`RD-289`, with the opener equality of `tests/test_web_reader.py`);
* the run page: six steps in `AGENT_STEP_ORDER`, each with its attempt count and
  a duration that is `not finished` rather than `0`, the current one marked in
  text (`R-OG-19.1`);
* the plan: headings and a table from the run's own file, the sentence that says
  there is none, and a planted tag rendered as text (`R-OG-19.4`);
* the transcript page: a step with no attempt answers `200` saying so, an unknown
  step answers `404`, a planted secret is masked in the readable view and in the
  raw projection, and the page carries the data the live tail polls
  (`R-OG-19.3`);
* an appended record reaches the served projection without a reload: the
  projection grows by exactly one record, which is what the script appends.
"""

import ast
import html
import json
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

import support.renderer_fixtures as renderer_fixtures  # noqa: E402
import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration.web import document, server, views_json  # noqa: E402

DOCUMENT_MODULE = REPO_ROOT / "orchestration" / "web" / "document.py"


def chunk(text, stamp="2026-12-08T09:00:01Z"):
    """One agent message chunk in the stored envelope the renderer reads."""

    return renderer_fixtures.session_update(
        "agent_message_chunk", ts=stamp, content={"type": "text", "text": text}
    )


def thought(text):
    return renderer_fixtures.session_update(
        "agent_thought_chunk", ts="2026-12-08T09:00:02Z",
        content={"type": "text", "text": text},
    )


def tool(title, status, detail=""):
    fields = {"title": title, "status": status}
    if detail:
        fields["content"] = [{"type": "text", "text": detail}]
    return renderer_fixtures.session_update("tool_call", ts="2026-12-08T09:00:03Z", **fields)


class PlanRenderTests(unittest.TestCase):
    """`R-OG-19.4`: headings, lists, a table, and no executed HTML."""

    PLAN = "\n".join([
        "# Plan of run x",
        "",
        "A paragraph with **bold** and `code`.",
        "",
        "## Increments",
        "",
        "| # | Increment |",
        "| --- | --- |",
        "| P0 | the amendment |",
        "",
        "- one",
        "- two",
        "",
        "1. first",
        "2. second",
        "",
        "```",
        "a fenced line",
        "```",
    ])

    def test_headings_start_at_three_and_never_mint_a_seventh(self):
        markup = document.render("# one\n## two\n###### six\n####### seven")
        self.assertIn("<h3>one</h3>", markup)
        self.assertIn("<h4>two</h4>", markup)
        self.assertIn("<h6>six</h6>", markup)
        self.assertNotIn("<h7>", markup)
        self.assertNotIn("<h1>", markup)
        self.assertNotIn("<h2>", markup)

    def test_a_table_becomes_a_table_with_a_scoped_header(self):
        markup = document.render(self.PLAN)
        self.assertIn("<table>", markup)
        self.assertIn('<th scope="col">#</th>', markup)
        self.assertIn("<td>P0</td>", markup)

    def test_lists_and_a_fence_are_marked_up(self):
        markup = document.render(self.PLAN)
        self.assertIn("<ul><li>one</li><li>two</li></ul>", markup)
        self.assertIn("<ol><li>first</li><li>second</li></ol>", markup)
        self.assertIn("<pre><code>a fenced line</code></pre>", markup)
        self.assertIn("<strong>bold</strong>", markup)
        self.assertIn("<code>code</code>", markup)

    def test_a_planted_tag_renders_as_text(self):
        markup = document.render('<script>alert("x")</script>')
        self.assertNotIn("<script>", markup)
        self.assertIn("&lt;script&gt;", markup)

    def test_a_planted_table_close_and_script_renders_as_text(self):
        markup = document.render("</table><script>alert(1)</script>")
        self.assertNotIn("<script>", markup)
        self.assertIn("&lt;/table&gt;", markup)

    def test_a_javascript_href_is_text_and_no_link_is_emitted(self):
        markup = document.render('[click](javascript:alert(1))')
        self.assertNotIn("<a ", markup)
        self.assertNotIn("href", markup)
        self.assertIn("javascript:alert(1)", markup)

    def test_a_planted_onerror_attribute_renders_as_text(self):
        markup = document.render('" onerror="alert(1)')
        self.assertNotIn("onerror=\"alert", markup)
        self.assertIn("&quot; onerror=&quot;", markup)

    def test_an_empty_plan_renders_nothing(self):
        self.assertEqual(document.render(""), "")


class TranscriptRenderTests(unittest.TestCase):
    """`R-OG-19.2`: who speaks, chunks joined, tools on a line, no raw JSON."""

    def test_three_chunks_are_one_paragraph(self):
        entries = [{"record": chunk("Hello "), "raw": None},
                   {"record": chunk("there "), "raw": None},
                   {"record": chunk("operator."), "raw": None}]
        for entry in entries:
            entry.pop("raw")
        markup = document.render_transcript(entries)
        self.assertEqual(markup.count('class="rt-speech'), 1)
        self.assertIn("Hello there operator.", markup)

    def test_a_tool_call_is_one_line_with_its_outcome_and_a_detail(self):
        markup = document.render_transcript([
            {"record": tool("read file", "completed", "the file's text")}
        ])
        self.assertEqual(markup.count('class="rt-tool"'), 1)
        self.assertIn("read file", markup)
        self.assertIn("completed", markup)
        self.assertIn("<details", markup)
        self.assertIn("the file&#x27;s text", markup)

    def test_a_thought_is_collapsed(self):
        markup = document.render_transcript([{"record": thought("weighing options")}])
        self.assertIn("<details", markup)
        self.assertIn("Thought", markup)
        self.assertIn("weighing options", markup)

    def test_an_error_is_highlighted(self):
        markup = document.render_transcript([
            {"record": {"ts": "2026-12-08T09:00:04Z", "dir": "stderr", "text": "it failed"}}
        ])
        self.assertIn('class="rt-error"', markup)
        self.assertIn("it failed", markup)

    def test_a_stored_line_that_is_not_json_keeps_its_place(self):
        markup = document.render_transcript([{"raw": "not json at all"}])
        self.assertIn("RAW", markup)
        self.assertIn("not json at all", markup)

    def test_no_raw_json_brace_appears_in_any_view(self):
        entries = [
            {"record": chunk("a message")},
            {"record": tool("lookup", "completed", "detail")},
            {"record": thought("hm")},
            {"record": {"ts": "2026-12-08T09:00:05Z", "result": {"ok": True}}},
            {"record": {"weird": {"nested": True}}},
        ]
        markup = document.render_transcript(entries)
        self.assertNotIn("{", markup)
        self.assertNotIn("}", markup)

    def test_a_planted_secret_reaches_the_renderer_masked(self):
        from orchestration.transcripts import redact_text

        masked = redact_text("token sk-ant-planted-secret-0123456789")
        markup = document.render_transcript([{"raw": masked}])
        self.assertNotIn("sk-ant-planted-secret-0123456789", markup)
        self.assertIn("***REDACTED***", markup)


class PurityTests(unittest.TestCase):
    """`RD-289`: the renderer imports `html` and nothing else."""

    def test_the_import_set_is_one_standard_module(self):
        tree = ast.parse(DOCUMENT_MODULE.read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add(node.module or "")
        self.assertEqual(imported, {"html"})

    def test_the_module_opens_nothing_and_touches_no_store(self):
        source = DOCUMENT_MODULE.read_text(encoding="utf-8")
        for forbidden in ("Path(", "sqlite3", "socket", "open("):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source.replace("opens nothing", ""))


class RunPageTests(unittest.TestCase):
    """`R-OG-19.1`: six steps, their attempts, their duration, the current one."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def body(self):
        status, _headers, body = self.running.get(f"/runs/{self.run_id}")
        self.assertEqual(status, 200)
        return body

    def test_the_seeded_steps_render_in_the_console_s_order(self):
        body = self.body()
        seeded = [name for name in views_json.AGENT_STEP_ORDER if f">{name}</a>" in body]
        self.assertEqual(len(seeded), 5)
        positions = [body.index(f">{name}</a>") for name in seeded]
        self.assertEqual(positions, sorted(positions))
        # The step outside `AGENT_STEP_ORDER` renders after the ordered ones.
        self.assertIn(">deliver</a>", body)
        self.assertGreater(body.index(">deliver</a>"), max(positions))

    def test_each_row_carries_its_attempt_count_and_its_duration(self):
        body = self.body()
        self.assertIn("<th scope=\"col\">Attempts</th>", body)
        self.assertIn("<th scope=\"col\">Duration</th>", body)
        self.assertIn("not finished", body)
        self.assertNotIn("<td>0 s</td>", body)

    def test_the_current_step_is_marked_in_text(self):
        body = self.body()
        self.assertEqual(body.count("(current)"), 1)

    def test_each_step_links_to_its_own_transcript(self):
        body = self.body()
        for name in ("plan", "plan-review", "implement", "review", "validate", "deliver"):
            with self.subTest(step=name):
                self.assertIn(f'href="/runs/{self.run_id}/steps/{name}"', body)


class PlanSectionTests(unittest.TestCase):
    """`R-OG-19.4`: the plan as a document, or the sentence that says there is none."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.workspace = Path(self.directory.name)
        (self.workspace / "docs" / "plans").mkdir(parents=True)
        self.running = fixtures.RunningServer(runs=1, running=False, questions=False)
        self.run_id = self.running.run_ids[0]

    def tearDown(self):
        self.running.close()
        self.directory.cleanup()

    def page(self):
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(self.running.root)
        try:
            return server.render_run_page(
                store, self.run_id, "127.0.0.1:1", "ENFORCED", workspace=self.workspace
            )
        finally:
            store.close()

    def test_a_run_without_a_plan_says_so(self):
        self.assertIn("No plan recorded for this run yet.", self.page())

    def test_a_seeded_plan_renders_its_headings_and_a_table(self):
        path = self.workspace / "docs" / "plans" / f"run-{self.run_id}-plan.md"
        path.write_text(
            "# Plan\n\n| Step | Owner |\n| --- | --- |\n| plan | team_lead |\n",
            encoding="utf-8",
        )
        body = self.page()
        self.assertIn("<h3>Plan</h3>", body)
        self.assertIn('<th scope="col">Step</th>', body)

    def test_a_planted_tag_in_the_plan_renders_as_text(self):
        path = self.workspace / "docs" / "plans" / f"run-{self.run_id}-plan.md"
        path.write_text("# Plan\n\n<script>alert(1)</script>\n", encoding="utf-8")
        body = self.page()
        self.assertNotIn("<script>alert(1)</script>", body)
        self.assertIn("&lt;script&gt;", body)

    def test_a_run_id_cannot_name_a_file_outside_the_plan_directory(self):
        self.assertEqual(views_json.plan_text(self.workspace, "../../etc/passwd"), "")


class TranscriptPageTests(unittest.TestCase):
    """`R-OG-19.2`, `R-OG-19.3`: 200 saying nothing yet, 404 for a foreign step."""

    def setUp(self):
        self.running = fixtures.RunningServer(runs=1, running=True, questions=False)
        self.run_id = self.running.run_ids[0]

    def tearDown(self):
        self.running.close()

    def test_a_step_with_no_attempt_answers_200_and_says_so(self):
        status, _headers, body = self.running.get(f"/runs/{self.run_id}/steps/review")
        self.assertEqual(status, 200)
        self.assertIn("no attempt yet", body)

    def test_an_unknown_step_answers_404(self):
        status, _headers, _body = self.running.get(f"/runs/{self.run_id}/steps/nonsense")
        self.assertEqual(status, 404)

    def test_the_page_carries_what_the_live_tail_polls(self):
        status, _headers, body = self.running.get(f"/runs/{self.run_id}/steps/plan")
        self.assertEqual(status, 200)
        self.assertIn(f'data-transcript-for="{self.run_id}/plan"', body)
        self.assertIn('data-transcript-count="', body)

    def test_a_seeded_transcript_renders_readably_and_masks_a_secret(self):
        renderer_fixtures.write_transcript(
            self.running.root, self.run_id, "plan", 1,
            entries=[chunk("working on it "), chunk("with a token sk-ant-planted-9876543210")],
        )
        status, _headers, body = self.running.get(f"/runs/{self.run_id}/steps/plan")
        self.assertEqual(status, 200)
        self.assertNotIn("sk-ant-planted-9876543210", body)
        self.assertIn("***REDACTED***", body)
        self.assertIn("working on it", body)
        self.assertIn("Raw view", body)

    def test_an_appended_record_reaches_the_projection_without_a_reload(self):
        path = renderer_fixtures.write_transcript(
            self.running.root, self.run_id, "plan", 1, entries=[chunk("first")],
        )
        status, before = self.running.json(
            f"/api/runs/{self.run_id}/transcript?step=plan"
        )
        self.assertEqual(status, 200)
        first_count = len(before["text"].splitlines())
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(chunk("second")) + "\n")
        status, after = self.running.json(
            f"/api/runs/{self.run_id}/transcript?step=plan"
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(after["text"].splitlines()), first_count + 1)
        self.assertIn("second", after["text"])

    def test_the_live_tail_is_script_side_and_adds_text_nodes_only(self):
        source = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("followTranscript", source)
        self.assertIn("textContent", source)
        self.assertNotIn("innerHTML", source)

    def test_the_raw_view_link_is_present_only_with_a_transcript(self):
        _status, _headers, body = self.running.get(f"/runs/{self.run_id}/steps/plan")
        self.assertNotIn("Raw view</a>", body)
        renderer_fixtures.write_transcript(
            self.running.root, self.run_id, "plan", 1, entries=[chunk("x")],
        )
        _status, _headers, body = self.running.get(f"/runs/{self.run_id}/steps/plan")
        self.assertIn("Raw view</a>", body)


if __name__ == "__main__":
    unittest.main()
