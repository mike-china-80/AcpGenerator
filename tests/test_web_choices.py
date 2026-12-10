"""The run page says who produced each attempt (`R-OG-20.3`, `I4b`).

Three subjects, each fail-able:

* **a stored pair is rendered**, on the run page's step row and on the step's
  transcript page - the two places the clause names;
* **an absent pair says `not recorded`** and never blanks the page, so a root
  written before the columns existed still renders (`I4b`'s claim);
* **the phrase is one function** (`views_json.choice_text`), so the two pages
  cannot drift into two spellings of the same answer.
"""

import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
from orchestration import state  # noqa: E402
from orchestration.web import gate, views_json  # noqa: E402
from orchestration.web import server as web_server  # noqa: E402


class ChoiceTextTests(unittest.TestCase):
    """One phrase for one pair, and one for its absence."""

    def test_both_parts_are_named(self):
        self.assertEqual(
            views_json.choice_text("vibe", "large-model"),
            "agent vibe, model large-model",
        )

    def test_one_part_is_named_alone(self):
        self.assertEqual(views_json.choice_text(None, "fast"), "model fast")
        self.assertEqual(views_json.choice_text("codex", None), "agent codex")

    def test_an_absent_pair_is_not_recorded(self):
        self.assertEqual(views_json.choice_text(None, None), views_json.NOT_RECORDED)
        self.assertEqual(views_json.NOT_RECORDED, "not recorded")


class RunPageChoiceTests(unittest.TestCase):
    """`R-OG-20.3`: the page shows which agent and model produced each attempt."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"

    def server(self):
        environment = mock.patch.dict(
            "os.environ", {gate.DEGRADED_ENV: "1"}, clear=False
        )
        environment.start()
        self.addCleanup(environment.stop)
        built = web_server.build_server(self.root, 0, allow_degraded=True,
                                        start_service=False)
        thread = threading.Thread(target=built.serve_forever, daemon=True)
        thread.start()

        def stop():
            built.shutdown()
            built.server_close()
            thread.join(10)

        self.addCleanup(stop)
        return built

    def fetched(self, built, path):
        from urllib.request import urlopen

        with urlopen(f"http://{built.authority}{path}", timeout=30) as response:
            return response.status, response.read().decode("utf-8")

    def test_the_step_row_carries_the_stored_pair(self):
        store = state.Store(self.root)
        try:
            run_id = store.create(
                "vibe", "a request", [("plan", [])],
                choices={"plan": ("vibe", "large-model")},
            )
        finally:
            store.close()
        built = self.server()
        status, body = self.fetched(built, f"/runs/{run_id}")
        self.assertEqual(status, 200)
        self.assertIn("agent vibe, model large-model", body)
        self.assertIn(f'data-choice-for="{run_id}/plan"', body)

    def test_the_transcript_page_names_the_attempts_pair(self):
        store = state.Store(self.root)
        try:
            run_id = store.create(
                "vibe", "a request", [("plan", [])],
                choices={"plan": ("codex", "fast-model")},
            )
            store.claim(run_id)
        finally:
            store.close()
        built = self.server()
        status, body = self.fetched(built, f"/runs/{run_id}/steps/plan")
        self.assertEqual(status, 200)
        self.assertIn("Produced by: agent codex, model fast-model", body)

    def test_a_root_without_the_pair_says_not_recorded_and_still_answers_200(self):
        seeder.seed(self.root, runs=1, running=False, questions=False)
        store = state.Store(self.root)
        try:
            # The state a v2.4.0 attempt carries: the columns exist and hold NULL.
            run_id = store.list_runs()[0]["id"]
            for step in store.steps(run_id):
                self.assertIsNone(step["agent"])
        finally:
            store.close()
        built = self.server()
        status, body = self.fetched(built, f"/runs/{run_id}")
        self.assertEqual(status, 200)
        self.assertIn(views_json.NOT_RECORDED, body)

    def test_the_api_carries_the_pair_and_its_phrase(self):
        store = state.Store(self.root)
        try:
            run_id = store.create(
                "vibe", "a request", [("plan", [])],
                choices={"plan": ("vibe", "large-model")},
            )
        finally:
            store.close()
        built = self.server()
        _status, body = self.fetched(built, f"/api/runs/{run_id}")
        self.assertIn('"agent": "vibe"', body)
        self.assertIn('"model": "large-model"', body)
        self.assertIn("agent vibe, model large-model", body)


    def test_the_approval_step_names_no_agent_instead_of_not_recorded(self):
        self.assertEqual(views_json.NO_AGENT, "decision, no agent")
        self.assertNotEqual(views_json.NO_AGENT, views_json.NOT_RECORDED)


if __name__ == "__main__":
    unittest.main()
