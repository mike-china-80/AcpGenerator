"""Agent selection drives the run and transcript selection (Part A v1.13).

``MonitorModel._follow_selected_agent`` (spec Part A v1.13 amendment, §16.9.1 /
§16.9.4): selecting a `console-run` agent row in the GUI agent list also
selects its linked run in the Runs tab and drives the Transcript tab selectors
(mode "run", run, step of the linked attempt, attempt id), so the transcript
pane and the live tail (§16.8) follow the selected process. External or
unmanaged rows change nothing; with ``force=False`` an already-following
selection is left alone, so a manual step choice within the same attempt is
not overridden — the follow re-applies only when the linked attempt advances.

Everything is in-memory with a stub store: no sqlite, no ACP server, no
network, no credential.
"""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import monitor  # noqa: E402


class _StubStore:
    def __init__(self, attempts=None, steps=None):
        self._attempts = attempts or {}
        self._steps = steps or {}

    def attempt(self, attempt_id):
        return self._attempts.get(attempt_id)

    def steps(self, run_id):
        return self._steps.get(run_id, [])

    def close(self):
        pass


def _agent_row(**kwargs):
    row = {"id": "a1", "managed": 1, "source": "console-run",
           "run_id": "r1", "attempt_id": 7, "pid": 4242, "running": 1}
    row.update(kwargs)
    return row


class FollowSelectedAgentTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="follow-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))
        self.model = monitor.MonitorModel(Path(self.tmp), autostart=False)
        self.addCleanup(self.model.stop)
        self.store = _StubStore(
            attempts={7: {"id": 7, "run_id": "r1", "step": "plan", "status": "running"},
                      9: {"id": 9, "run_id": "r1", "step": "review", "status": "running"}},
            steps={"r1": [{"name": "plan", "current_attempt": 7},
                          {"name": "review", "current_attempt": None}]},
        )
        self.model._store = self.store  # _get_store() returns the stub

    def _select(self, row):
        self.model._snapshot["agents"] = [row]
        self.model.select_agent(row["id"])
        return self.model.snapshot()

    def test_console_run_agent_drives_run_and_transcript(self):
        snap = self._select(_agent_row())
        self.assertEqual(snap["selected_agent"], "a1")
        self.assertEqual(snap["selected_run"], "r1")
        self.assertEqual(
            snap["transcript_request"],
            {"mode": "run", "run": "r1", "step": "plan", "attempt": 7},
        )

    def test_external_agent_changes_nothing(self):
        snap = self._select(_agent_row(managed=0, source="process-scan", run_id=None, attempt_id=None))
        self.assertEqual(snap["selected_agent"], "a1")
        self.assertIsNone(snap["selected_run"])
        self.assertIsNone(snap["transcript_request"])

    def test_unknown_agent_changes_nothing(self):
        self.model._snapshot["agents"] = [_agent_row()]
        self.model.select_agent("nope")
        snap = self.model.snapshot()
        self.assertIsNone(snap["selected_run"])
        self.assertIsNone(snap["transcript_request"])

    def test_follow_uses_attempt_step_not_user_step(self):
        # attempt 7 is on step "plan" even if the user had picked another step
        snap = self._select(_agent_row(attempt_id=7))
        self.assertEqual(snap["transcript_request"]["step"], "plan")

    def test_no_force_keeps_manual_step_within_same_attempt(self):
        self._select(_agent_row())
        with self.model._lock:
            self.model._snapshot["transcript_request"] = {
                "mode": "run", "run": "r1", "step": "review", "attempt": 7}
        rows = [ _agent_row() ]
        self.model._follow_selected_agent(self.store, rows, "a1", force=False)
        with self.model._lock:
            self.assertEqual(self.model._snapshot["transcript_request"]["step"], "review")

    def test_follow_reapplies_when_attempt_advances(self):
        self._select(_agent_row())
        rows = [_agent_row(attempt_id=9)]
        self.model._follow_selected_agent(self.store, rows, "a1", force=False)
        with self.model._lock:
            request = self.model._snapshot["transcript_request"]
            self.assertEqual(request, {"mode": "run", "run": "r1", "step": "review", "attempt": 9})
            self.assertEqual(self.model._snapshot["selected_run"], "r1")

    def test_missing_attempt_falls_back_to_current_step(self):
        snap = self._select(_agent_row(attempt_id=None))
        self.assertEqual(snap["selected_run"], "r1")
        self.assertEqual(
            snap["transcript_request"],
            {"mode": "run", "run": "r1", "step": "plan", "attempt": None},
        )

    def test_row_without_run_changes_nothing(self):
        snap = self._select(_agent_row(run_id=None, attempt_id=None))
        self.assertIsNone(snap["selected_run"])
        self.assertIsNone(snap["transcript_request"])


if __name__ == "__main__":
    unittest.main()
