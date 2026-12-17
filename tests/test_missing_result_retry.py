"""A step that judged nothing is run again, and its question goes to the Project Lead."""

import tempfile
import unittest
from pathlib import Path

from orchestration import backends, delivery
from orchestration.__main__ import retry_fix_target


class MissingResultRetryTests(unittest.TestCase):
    def test_a_review_with_no_structured_result_runs_again_itself(self):
        for message in (backends.NO_STRUCTURED_RESULT, "Vibe did not return a structured result."):
            self.assertIsNone(retry_fix_target("review", message))

    def test_a_review_that_refused_the_work_still_goes_to_implement(self):
        self.assertEqual(retry_fix_target("review", "Blocking finding: a test is missing."),
                         "implement")

    def test_the_rule_names_the_project_lead_and_the_outcome(self):
        self.assertIn("team_lead", backends.ASK_TEAM_LEAD_RULE)
        self.assertIn("OUTCOME", backends.ASK_TEAM_LEAD_RULE)


class ConsultationRecordTests(unittest.TestCase):
    def test_a_question_and_its_answer_are_written_to_the_decisions_file(self):
        run = {"id": "r1"}
        with tempfile.TemporaryDirectory() as tmp:
            delivery.record_consultations(
                tmp, run, "review", [{"question": "Scope?", "answer": "All tasks."}],
                log=lambda *_: None)
            text = (Path(tmp) / "docs" / "tasks" / "run-r1-decisions.md").read_text(encoding="utf-8")
        self.assertIn("Question: Scope?", text)
        self.assertIn("Answer: All tasks.", text)

    def test_no_question_writes_no_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            for entries in (None, [], "text", [{}]):
                delivery.record_consultations(tmp, {"id": "r1"}, "review", entries)
            self.assertFalse((Path(tmp) / "docs").exists())


if __name__ == "__main__":
    unittest.main()
