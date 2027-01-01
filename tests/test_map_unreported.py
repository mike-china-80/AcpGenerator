"""`R-OG-64.5` and `R-OG-100.2`: a run that reports no delegation has no "declared, not used" link.

Offline, `overlay_flow(reported=False)` marks every declared link `unreported`; served, the
`reported` flag is keyed off `REPORTING_KINDS` (`R-OG-70.5`): a vibe run with records shows zero
`unreported` rows and the recorded sentence, a vibe run with an ACP transcript is marked
`data-source="transcript"`, a vibe run with an empty transcript gets the none-reported sentence -
never case 5 - and a codex run keeps `unreported` and the "does not report delegations" sentence.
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
from support import web_fixtures as fixtures  # noqa: E402
from orchestration import delegations  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server  # noqa: E402

FLOW = {"phases": ["plan"], "roles": ["team_lead", "tester"],
        "rows": [{"n": 1, "phase": "plan", "from": "team_lead", "to": "tester", "kind": "assigns", "source": "t"}]}

STEPS = ("plan", "plan-review", "implement", "review", "validate")
SECRET = "SECRET-PROMPT-TEXT-DO-NOT-STORE"


def acp_transcript_lines():
    """One answered `task` delegation (implement, team_lead to developer), ACP-shaped."""

    def line(update, seq):
        return {"ts": f"2026-12-16T10:00:0{seq}+00:00", "seq": seq, "dir": "in",
                "jsonrpc": "2.0", "method": "session/update",
                "params": {"sessionId": "s", "update": update}}

    return [
        line({"sessionUpdate": "tool_call", "toolCallId": "tc1", "kind": "task", "status": "pending",
              "rawInput": {"agent": "developer", "prompt": f"Read agents/developer.md. {SECRET}"}}, 1),
        line({"sessionUpdate": "tool_call_update", "toolCallId": "tc1", "status": "completed"}, 2),
    ]


def empty_transcript_lines():
    return [{"ts": "2026-12-16T10:00:00+00:00", "seq": 1, "dir": "in",
             "jsonrpc": "2.0", "method": "session/update",
             "params": {"sessionId": "s", "update": {"sessionUpdate": "agent_message_chunk",
                                                     "content": {"type": "text", "text": "hi"}}}}]


def write_transcript(root, run_id, step, lines):
    path = root / "transcripts" / run_id / step
    path.mkdir(parents=True, exist_ok=True)
    (path / "1.jsonl").write_text("\n".join(json.dumps(line) for line in lines) + "\n", encoding="utf-8")


def seed_passed_run(store, kind, request):
    """A run whose `plan` and `implement` steps each passed with one attempt of this kind."""

    run_id = store.create(kind, request, [(name, []) for name in STEPS])
    with store.db:
        for name in ("plan", "implement"):
            cursor = store.db.execute(
                "INSERT INTO attempts (run_id, step, status, started, finished, agent)"
                " VALUES (?, ?, 'passed', ?, ?, ?)",
                (run_id, name, "2026-12-20T09:00:00+00:00", "2026-12-20T09:00:00+00:00", kind))
            store.db.execute(
                "UPDATE steps SET status = 'passed', current_attempt = ? WHERE run_id = ? AND name = ?",
                (cursor.lastrowid, run_id, name))
    return run_id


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


class ServedVibeTests(unittest.TestCase):
    """The served `/map` and `/runs/<id>` pages for vibe and codex runs (`R-OG-100.2`, `R-OG-100.3`)."""

    @classmethod
    def setUpClass(cls):
        server.load_flow(REPO_ROOT)
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)
        store = Store(cls.running.root)
        try:
            # The seeded run is a vibe run (`tests/support/seed_orchestration.py`): give it one record.
            cls.vibe_recorded = cls.running.run_ids[0]
            delegations.record(store.db, cls.vibe_recorded, "implement", "team_lead", "developer",
                               "2026-12-16T10:00:00+00:00", "answered")
            cls.vibe_transcript = seed_passed_run(store, "vibe", "vibe run with an ACP transcript")
            cls.vibe_empty = seed_passed_run(store, "vibe", "vibe run with an empty transcript")
            cls.codex = seed_passed_run(store, "codex", "codex run with an empty transcript")
        finally:
            store.close()
        write_transcript(cls.running.root, cls.vibe_transcript, "implement", acp_transcript_lines())
        write_transcript(cls.running.root, cls.vibe_empty, "plan", empty_transcript_lines())
        write_transcript(cls.running.root, cls.codex, "plan", empty_transcript_lines())
        cls.link_number = next(r["n"] for r in server.FLOW["flow"]["rows"]
                               if (r["phase"], r["from"], r["to"]) == ("implement", "team_lead", "developer"))

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def get(self, path):
        status, _headers, body = self.running.get(path)
        self.assertEqual(status, 200, body[:300])
        return body

    @staticmethod
    def sentence(body):
        return re.search(r'<p id="run-sentence"[^>]*>(.*?)</p>', body, re.S).group(1)

    @staticmethod
    def unreported_links(body):
        """The link groups of the 2D map, the 3D view and the list that carry `unreported`."""

        return re.findall(r'class="link3? [^"]*unreported[^"]*"', body)

    def test_a_vibe_run_with_records_has_no_unreported_row_and_the_recorded_sentence(self):
        body = self.get(f"/map?run={self.vibe_recorded}")
        self.assertIn("Recorded while this run ran: 1 delegation.", self.sentence(body))
        self.assertIn('data-source="recorded"', body)
        self.assertEqual(self.unreported_links(body), [])

    def test_a_vibe_run_with_an_acp_transcript_is_marked_transcript(self):
        body = self.get(f"/map?run={self.vibe_transcript}")
        self.assertIn("Read from the transcript", self.sentence(body))
        self.assertIn('data-source="transcript"', body)
        run_page = self.get(f"/runs/{self.vibe_transcript}")
        self.assertIn("Read from the transcript", run_page)
        self.assertIn("developer", run_page)

    def test_a_vibe_run_with_an_empty_transcript_gets_none_reported_never_case_5(self):
        body = self.get(f"/map?run={self.vibe_empty}")
        sentence = self.sentence(body)
        self.assertIn("reported no delegation", sentence)
        self.assertNotIn("does not report delegations", sentence)
        # The `unreported` marking is retained, never read as "declared, not used".
        self.assertTrue(self.unreported_links(body))
        self.assertIn("declared, not reported for this run", body)
        self.assertEqual(re.findall(r'class="link3? [^"]*unused', body), [])

    def test_a_codex_run_keeps_unreported_and_the_case_5_sentence(self):
        body = self.get(f"/map?run={self.codex}")
        sentence = self.sentence(body)
        self.assertIn("does not report delegations", sentence)
        self.assertIn("codex", sentence)
        self.assertTrue(self.unreported_links(body))
        run_page = self.get(f"/runs/{self.codex}")
        self.assertIn("The agent codex does not report delegations.", run_page)
        self.assertIn("The agent codex does not report delegations.", body)

    def test_the_reason_sentence_is_byte_identical_on_all_four_surfaces(self):
        """R-OG-100.3: one deriving function, byte-identical on 2D, 3D, list and analysis."""

        expected = server.explain_difference("used", "answered", "transcript")
        escaped = server._escape(expected)
        number = self.link_number
        body = self.get(f"/map?run={self.vibe_transcript}")
        flat = body.split('id="map-2d">', 1)[1].split('id="map-3d">', 1)[0]
        solid = body.split('id="map-3d">', 1)[1].split('id="flow-list"', 1)[0]
        listing = body.split('id="flow-list"', 1)[1]
        for surface, pattern in ((flat, rf'<g class="link [^>]*data-link="{number}".*?</g>'),
                                 (solid, rf'<g class="link3 [^>]*data-link="{number}".*?</g>'),
                                 (listing, rf'<tr [^>]*data-link="{number}".*?</tr>')):
            self.assertIn(escaped, re.search(pattern, surface, re.S).group(0))
        run_page = self.get(f"/runs/{self.vibe_transcript}")
        section = run_page.split('<section class="card card-analysis"', 1)[1]
        self.assertIn(f'<td data-field="analysis-why">{escaped}</td>', section)

    def test_no_prompt_text_reaches_any_served_page(self):
        for run_id in (self.vibe_recorded, self.vibe_transcript, self.vibe_empty, self.codex):
            with self.subTest(run=run_id):
                self.assertNotIn(SECRET, self.get(f"/map?run={run_id}"))
                self.assertNotIn(SECRET, self.get(f"/runs/{run_id}"))


if __name__ == "__main__":
    unittest.main()
