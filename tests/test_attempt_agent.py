"""Every attempt records and shows its agent (`R-OG-40.1`, `R-OG-40.2`).

The check is :func:`unshown_steps`: the attempted steps of a run whose served
text names no agent. The plant removes the run's agent from the attempt and the
same check must redden, so the check cannot pass vacuously.
"""

import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import state  # noqa: E402
from orchestration.web import views_json  # noqa: E402


def unshown_steps(store, run_id):
    """Attempted steps with no agent recorded on the attempt or none shown (empty when the rule holds)."""

    detail = views_json.run_detail(store, run_id)
    return [
        step["name"] for step in detail["steps"]
        if step["current_attempt"] and step["name"] != "approval"
        and (not step["choice_text"].startswith("agent ")
             or not store.attempt(step["current_attempt"])["agent"])
    ]


class AttemptAgentTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="attempt-agent-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.store = state.Store(self.root)
        self.addCleanup(self.store.close)

    def run_with_two_attempts(self):
        run_id = self.store.create("vibe", "stub request", [("plan", []), ("implement", []), ("validate", [])])
        first = self.store.claim(run_id)
        attempt = self.store.current(run_id)["current_attempt"]
        self.store.finish(run_id, attempt, "passed", "done")
        self.store.claim(run_id)  # the second step is running
        return run_id

    def test_stub_run_without_agent_or_model_shows_its_agent(self):
        run_id = self.run_with_two_attempts()
        detail = views_json.run_detail(self.store, run_id)
        shown = {s["name"]: (s["status"], s["choice_text"]) for s in detail["steps"] if s["current_attempt"]}
        self.assertEqual(shown["plan"], ("passed", "agent vibe, model not reported"))
        self.assertEqual(shown["implement"], ("running", "agent vibe, model not reported"))
        self.assertEqual(unshown_steps(self.store, run_id), [])
        self.assertEqual(self.store.attempt(self.store.current(run_id)["current_attempt"])["agent"], "vibe")

    def test_served_model_and_chosen_model(self):
        run_id = self.run_with_two_attempts()
        attempt = self.store.current(run_id)["current_attempt"]
        self.store.record_interface(attempt, "acp adapter", "served-1")
        texts = {s["name"]: s["choice_text"] for s in views_json.run_detail(self.store, run_id)["steps"]}
        self.assertEqual(texts["implement"], "agent vibe, model served-1")
        with self.store.write():
            self.store.db.execute("UPDATE attempts SET model = 'chosen-1' WHERE id = ?", (attempt,))
        texts = {s["name"]: s["choice_text"] for s in views_json.run_detail(self.store, run_id)["steps"]}
        self.assertEqual(texts["implement"], "agent vibe, model chosen-1")

    def test_step_choice_wins_over_run_agent(self):
        run_id = self.store.create("vibe", "r", [("plan", [])], choices={"plan": ("codex", None)})
        self.store.claim(run_id)
        text = views_json.run_detail(self.store, run_id)["steps"][0]["choice_text"]
        self.assertTrue(text.startswith("agent codex"))

    def test_old_attempt_with_no_agent_stays_not_recorded(self):
        run_id = self.store.create("other", "r", [("plan", [])])
        self.store.claim(run_id)
        self.assertEqual(views_json.run_detail(self.store, run_id)["steps"][0]["choice_text"],
                         views_json.NOT_RECORDED)

    def test_record_agent_fills_only_an_empty_agent(self):
        run_id = self.store.create("other", "r", [("plan", [])])
        self.store.claim(run_id)
        attempt = self.store.current(run_id)["current_attempt"]
        self.store.record_agent(attempt, "claude")
        self.store.record_agent(attempt, "codex")
        self.assertEqual(self.store.attempt(attempt)["agent"], "claude")

    def test_plant_dropping_the_run_agent_reddens_the_check(self):
        """R-OG-40.2: the same check fails when the attempt loses the run's agent."""

        real = state.Store._new_attempt

        def without_agent(store, step, status):
            attempt_id = real(store, step, status)
            store.db.execute("UPDATE attempts SET agent = NULL WHERE id = ?", (attempt_id,))
            return attempt_id

        with mock.patch.object(state.Store, "_new_attempt", without_agent), \
                mock.patch.object(state.Store, "record_agent", lambda *a, **k: None):
            run_id = self.store.create("vibe", "r", [("plan", []), ("implement", [])])
            self.store.claim(run_id)
            self.assertNotEqual(unshown_steps(self.store, run_id), [])
