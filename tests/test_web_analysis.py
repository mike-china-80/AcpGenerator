"""A run's analysis section: who was invoked (`R-OG-68.1` to `R-OG-68.5`), offline."""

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


def sentence(body):
    match = re.search(r'<p data-field="analysis-sentence">(.*?)</p>', body, re.S)
    return match.group(1) if match else None


class AnalysisBlockTests(unittest.TestCase):
    """R-OG-68.1/68.2: the section is stacked below the role pairs, with a jump link."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=3, running=True, questions=False)
        cls.no_source = cls.running.run_ids[0]
        cls.transcript_only = cls.running.run_ids[1]
        cls.recorded = cls.running.run_ids[2]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_jump_link_precedes_the_section_which_follows_role_pairs(self):
        _status, _headers, body = self.running.get(f"/runs/{self.recorded}")
        jump = body.index('href="#run-analysis"')
        pairs = body.index("Models per role") if "Models per role" in body else body.index("</table></section>")
        section = body.index('id="run-analysis"')
        self.assertLess(jump, section, "the jump link comes before the section")
        self.assertLess(pairs, section, "the analysis section is stacked below the role pairs")

    def test_a_recorded_run_lists_its_delegations_with_all_six_fields(self):
        store = Store(self.running.root)
        try:
            delegations.record(store.db, self.recorded, "implement", "team_lead", "developer",
                               "2026-12-17T09:00:00+00:00", "answered")
            delegations.record(store.db, self.recorded, "implement", "team_lead", "tester",
                               "2026-12-17T09:05:00+00:00", "failed")
            delegations.record(store.db, self.recorded, "plan", "team_lead", "architect",
                               "2026-12-17T08:00:00+00:00", "never answered")
        finally:
            store.close()
        _status, _headers, body = self.running.get(f"/runs/{self.recorded}")
        self.assertIn("Recorded while this run ran: 3 delegations.", body)
        for field in ("implement", "team_lead", "developer", "2026-12-17T09:00:00+00:00",
                      "answered", "recorded"):
            self.assertIn(field, body)
        self.assertEqual(body.count('<table class="analysis">'), 1)

    def test_the_no_source_sentence(self):
        """R-OG-68.4: no recorded delegation and no readable transcript."""

        _status, _headers, body = self.running.get(f"/runs/{self.no_source}")
        self.assertIn("cannot say who was consulted", sentence(body))

    def test_the_transcript_reconstructed_sentence(self):
        """R-OG-68.3: readable transcripts reconstruct the rows, marked as such."""

        path = self.running.root / "transcripts" / self.transcript_only / "plan"
        path.mkdir(parents=True, exist_ok=True)
        lines = [
            {"dir": "in", "type": "assistant", "ts": "2026-12-01T10:00:00+00:00", "message": {"content": [
                {"type": "tool_use", "id": "t1", "name": "Task",
                 "input": {"description": "work", "prompt": "Read agents/developer.md.",
                           "subagent_type": "general-purpose"}}]}},
            {"dir": "in", "type": "user", "message": {"content": [
                {"type": "tool_result", "tool_use_id": "t1", "is_error": False, "content": "done"}]}},
        ]
        (path / "1.jsonl").write_text("\n".join(json.dumps(line) for line in lines) + "\n", encoding="utf-8")
        _status, _headers, body = self.running.get(f"/runs/{self.transcript_only}")
        text = sentence(body)
        self.assertIn("Read from the transcript", text)
        self.assertIn('data-field="analysis-sentence"', body)

    def test_the_recorded_but_zero_sentence(self):
        """R-OG-68.5: a recorded source (claude) with a transcript present but zero delegations."""

        store = Store(self.running.root)
        try:
            store.db.execute("UPDATE runs SET kind = 'claude' WHERE id = ?", (self.no_source,))
            store.db.commit()
        finally:
            store.close()
        path = self.running.root / "transcripts" / self.no_source / "plan"
        path.mkdir(parents=True, exist_ok=True)
        (path / "1.jsonl").write_text(json.dumps(
            {"dir": "in", "type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}}
        ) + "\n", encoding="utf-8")
        _status, _headers, body = self.running.get(f"/runs/{self.no_source}")
        self.assertIn("reported no delegation", sentence(body))

    def test_a_helper_delegation_is_labelled_and_explained(self):
        """R-OG-82.1/82.5: the analysis table shows `helper (<type>)` and the page
        serves the sentence that says what a helper is. A probe of its own, so no
        other test's seeded run is disturbed whatever the execution order."""

        probe = fixtures.RunningServer(runs=1, running=False, questions=False)
        try:
            run_id = probe.run_ids[0]
            store = Store(probe.root)
            try:
                delegations.record(store.db, run_id, "implement", "team_lead", "helper",
                                   "2026-12-17T09:10:00+00:00", "answered",
                                   subagent_type="general-purpose")
            finally:
                store.close()
            _status, _headers, body = probe.get(f"/runs/{run_id}")
        finally:
            probe.close()
        self.assertIn("helper (general-purpose)", body)
        self.assertIn('data-field="helper-note"', body)
        self.assertIn("A helper is a generic subagent doing exploration or "
                      "work for the team lead, not one of the twelve roles.", body)

    def test_the_three_sentences_are_pairwise_distinct(self):
        """R-OG-68.3/68.4/68.5's own check: pairwise distinct text, self-contained (no shared
        run id from another test method, so this does not depend on execution order).

        Mutation plant (run by hand once against a backup copy of the file, confirmed to fail,
        then the backup restored - never committed, never left in this file): making
        ``SENTENCE_NO_SOURCE`` equal to ``SENTENCE_NONE_REPORTED`` (the two constants this test's
        own first two assertions pin) turned ``test_the_no_source_sentence``'s string red; it was
        plausible that ``assertIn`` would mask the collision, so this method was written with its
        own direct substring checks before the set-size check, confirmed under that same plant to
        fail with ``'cannot say who was consulted' not found in '...not proof that nobody was
        consulted.'``. An earlier draft of this method instead diffed ``SENTENCE_NO_SOURCE``
        against ``SENTENCE_NO_REPORT_KIND`` - a pair this test never actually renders - and stayed
        green under the same plant; it was rewritten for that reason.
        """

        probe = fixtures.RunningServer(runs=3, running=True, questions=False)
        try:
            run_a, run_b, run_c = probe.run_ids
            # (a) no recorded delegation, no transcript at all: R-OG-68.4.
            _s, _h, body_a = probe.get(f"/runs/{run_a}")
            no_source = sentence(body_a)
            # (b) a transcript that itself holds a reconstructable delegation: R-OG-68.3.
            path = probe.root / "transcripts" / run_b / "plan"
            path.mkdir(parents=True, exist_ok=True)
            lines = [
                {"dir": "in", "type": "assistant", "message": {"content": [{
                    "type": "tool_use", "id": "p1", "name": "Task",
                    "input": {"description": "work", "prompt": "Read agents/tester.md.",
                             "subagent_type": "general-purpose"}}]}},
                {"dir": "in", "type": "user", "message": {"content": [{
                    "type": "tool_result", "tool_use_id": "p1", "is_error": False, "content": "done"}]}},
            ]
            (path / "1.jsonl").write_text("\n".join(json.dumps(line) for line in lines) + "\n",
                                          encoding="utf-8")
            _s, _h, body_b = probe.get(f"/runs/{run_b}")
            transcript_reconstructed = sentence(body_b)
            # (c) a claude-kind run whose only transcript holds no delegation: R-OG-68.5.
            store = Store(probe.root)
            try:
                store.db.execute("UPDATE runs SET kind = 'claude' WHERE id = ?", (run_c,))
                store.db.commit()
            finally:
                store.close()
            other_path = probe.root / "transcripts" / run_c / "plan-review"
            other_path.mkdir(parents=True, exist_ok=True)
            (other_path / "1.jsonl").write_text(json.dumps(
                {"dir": "in", "type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}}
            ) + "\n", encoding="utf-8")
            _s, _h, body_c = probe.get(f"/runs/{run_c}")
            recorded_but_zero = sentence(body_c)
        finally:
            probe.close()
        self.assertIn("cannot say who was consulted", no_source)
        self.assertIn("Read from the transcript", transcript_reconstructed)
        self.assertIn("reported no delegation", recorded_but_zero)
        self.assertEqual(
            len({no_source, transcript_reconstructed, recorded_but_zero}), 3,
            (no_source, transcript_reconstructed, recorded_but_zero))


if __name__ == "__main__":
    unittest.main()
