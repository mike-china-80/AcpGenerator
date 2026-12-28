"""Why a run differed from the declared flow (`R-OG-70`), offline.

`explain_difference` derives one fixed sentence from an `overlay_flow` marking and a delegation's
own outcome and source - nothing new is stored, and every caller reads the same sentence.
"""

import inspect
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


class FixedSentenceSetTests(unittest.TestCase):
    """R-OG-70.1: every marking kind a seeded run can produce resolves to the fixed set."""

    def test_unused_resolves_without_an_outcome(self):
        """`R-OG-77` took the omission sentences over: without the run's records it is the last case."""

        self.assertEqual(server.explain_difference("unused"), server.NO_RECORDED_REASON)

    def test_used_resolves_per_outcome(self):
        for outcome in delegations.OUTCOMES:
            with self.subTest(outcome=outcome):
                sentence = server.explain_difference("used", outcome, "recorded")
                self.assertIn("This link is declared", sentence)
                self.assertNotEqual(sentence, server.NO_RECORDED_REASON)

    def test_undeclared_resolves_per_outcome(self):
        for outcome in delegations.OUTCOMES:
            with self.subTest(outcome=outcome):
                sentence = server.explain_difference("undeclared", outcome, "transcript")
                self.assertIn("does not declare this link", sentence)
                self.assertNotEqual(sentence, server.NO_RECORDED_REASON)

    def test_every_produced_sentence_is_pairwise_distinct(self):
        produced = set()
        for classification in ("used", "undeclared"):
            for outcome in delegations.OUTCOMES:
                produced.add(server.explain_difference(classification, outcome, "recorded"))
        produced.add(server.NO_RECORDED_REASON)
        self.assertEqual(len(produced), 2 * len(delegations.OUTCOMES) + 1)


class NoRecordedReasonTests(unittest.TestCase):
    """R-OG-70.2: a marking with nothing usable to reason from names its own sentence."""

    def test_used_with_no_outcome_has_nothing_to_reason_from(self):
        self.assertEqual(server.explain_difference("used"), server.NO_RECORDED_REASON)

    def test_undeclared_with_an_unknown_outcome_has_nothing_to_reason_from(self):
        self.assertEqual(
            server.explain_difference("undeclared", "mislaid", "recorded"),
            server.NO_RECORDED_REASON,
        )

    def test_used_with_an_unknown_source_has_nothing_to_reason_from(self):
        self.assertEqual(
            server.explain_difference("used", "answered", "mislaid"),
            server.NO_RECORDED_REASON,
        )

    def test_no_recorded_reason_is_never_one_of_the_fixed_sentences(self):
        self.assertNotIn(server.NO_RECORDED_REASON, server.DIFFERENCE_SENTENCES.values())


class SingleSourceOfTruthTests(unittest.TestCase):
    """R-OG-70.4: one function, read the same way by every renderer that will call it."""

    def test_the_function_is_pure_and_deterministic(self):
        first = server.explain_difference("used", "answered", "recorded")
        second = server.explain_difference("used", "answered", "recorded")
        self.assertEqual(first, second)

    def test_two_call_sites_importing_the_same_function_agree(self):
        # Simulates two renderers (e.g. the 2D map and the R-OG-68 analysis section) each holding
        # their own reference to the one function: both must be the same object, not two copies.
        from orchestration.web.server import explain_difference as from_site_one
        from orchestration.web.server import explain_difference as from_site_two

        self.assertIs(from_site_one, from_site_two)
        self.assertEqual(
            from_site_one("undeclared", "failed", "transcript"),
            from_site_two("undeclared", "failed", "transcript"),
        )


class SchemaUnchangedTests(unittest.TestCase):
    """R-OG-70.3 added no field; R-OG-82.1 adds the additive ``subagent_type`` column."""

    def test_the_schema_is_unchanged_but_the_additive_column_is_separate(self):
        """The CREATE TABLE is byte-for-byte unchanged; the column is an ALTER."""

        self.assertEqual(
            delegations.SCHEMA,
            (
                "CREATE TABLE IF NOT EXISTS delegations ("
                " id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL, phase TEXT NOT NULL,"
                " delegator TEXT NOT NULL, target TEXT NOT NULL, started TEXT NOT NULL,"
                " outcome TEXT NOT NULL CHECK (outcome IN ('answered', 'failed', 'never answered')),"
                " source TEXT NOT NULL DEFAULT 'recorded' CHECK (source IN ('recorded', 'transcript')))",
                "CREATE INDEX IF NOT EXISTS delegations_run ON delegations (run_id)",
            ),
        )

    def test_record_s_parameter_list_carries_the_additive_subagent_type(self):
        """R-OG-82.1: ``subagent_type`` is a new keyword argument with default None."""

        signature = inspect.signature(delegations.record)
        self.assertEqual(
            list(signature.parameters),
            ["db", "run_id", "phase", "delegator", "target", "started", "outcome", "source",
             "subagent_type", "ended"],
        )
        self.assertEqual(signature.parameters["source"].default, "recorded")
        self.assertIsNone(signature.parameters["subagent_type"].default)


class WiredIntoEveryRendererTests(unittest.TestCase):
    """R-OG-70.1/70.4: the sentence is operator-visible, identically, on `/map` (2D and 3D) and on
    a run's own analysis section (`R-OG-68`) - not just derivable in isolation.
    """

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=False)
        cls.run_id = cls.running.run_ids[0]
        store = Store(cls.running.root)
        try:
            # "implement"/"team_lead"/"developer" is a declared link (shared with
            # tests.test_delegations.ServedTests), so this record classifies as "used".
            delegations.record(store.db, cls.run_id, "implement", "team_lead", "developer",
                               "2026-12-17T09:00:00+00:00", "answered")
        finally:
            store.close()
        cls.expected = server.explain_difference("used", "answered", "recorded")

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_map_page_shows_it_in_both_the_2d_and_the_3d_view(self):
        _status, _headers, body = self.running.get(f"/map?run={self.run_id}")
        map2d = re.search(r'<div class="map-2d" id="map-2d">(.*?)</div>', body, re.S).group(1)
        map3d = re.search(r'<div class="map-3d" id="map-3d">(.*?)</div></section>', body, re.S).group(1)
        self.assertIn(self.expected, map2d)
        self.assertIn(self.expected, map3d)

    def test_the_run_s_analysis_section_shows_the_identical_sentence(self):
        _status, _headers, body = self.running.get(f"/runs/{self.run_id}")
        section = re.search(r'<section class="card card-analysis".*?</section>', body, re.S).group(0)
        self.assertIn(self.expected, section)

    def test_no_run_chosen_offers_no_reason_to_disagree_about(self):
        """The declared-only map (no run) carries no reason sentence at all: there is no
        delegation to read one from yet (`R-OG-70.3`: nothing is derived beyond what a chosen
        run's own records carry).
        """

        _status, _headers, body = self.running.get("/map")
        self.assertNotIn(self.expected, body)


if __name__ == "__main__":
    unittest.main()
