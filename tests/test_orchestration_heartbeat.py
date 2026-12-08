"""The heartbeat a running attempt keeps (`R-OG-16.4`, `RD-275`, `RF-4`).

The owner stamp written at `Store.claim` says who runs an attempt; it does not say
the worker is still there. `Store.heartbeat` existed and **nothing called it**
(`RF-4`), so after `HEARTBEAT_GRACE_SECONDS` a reader finished a worker that was
still running - the outcome the clause forbids.

Three subjects, each fail-able:

* **the beat exists and repeats**: :class:`orchestration.state.Heartbeat` writes
  one stamp at `start` and one per interval after it, so the count reddens when
  the loop is removed;
* **the beat is a real write**: the stamp on the row moves without any other
  column moving;
* **the production caller**: `orchestration.__main__.run_steps` carries the beat
  around the step it executes, which is the one place a worker runs an attempt.
  The control drives `run_steps` with a step that takes a moment and asserts the
  store stamped the attempt while it ran; deleting the `with Heartbeat(...)`
  block reddens it.

The reproduction that closed `RF-4` was a scan for a production caller; the same
scan is kept here so the gap cannot come back unnoticed.
"""

import ast
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import orchestration.__main__ as main_module  # noqa: E402
from orchestration import state  # noqa: E402

#: The interval the controls beat at. Short enough to observe twice inside one
#: test, long enough that the loop is a loop.
TEST_INTERVAL = 0.02


class HeartbeatTests(unittest.TestCase):
    """`RD-275`: a running attempt keeps saying it is running."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=True, questions=False)[0]
        self.store = state.Store(self.root)
        self.addCleanup(self.store.close)
        self.attempt_id = self.store.current(self.run_id)["current_attempt"]

    def test_the_beat_repeats_until_it_is_stopped(self):
        with mock.patch.object(state.Store, "heartbeat", autospec=True) as beat:
            heartbeat = state.Heartbeat(
                self.root, self.attempt_id, interval=TEST_INTERVAL
            ).start()
            try:
                time.sleep(6 * TEST_INTERVAL)
            finally:
                heartbeat.stop()
        self.assertGreaterEqual(
            beat.call_count,
            2,
            "the beat wrote fewer stamps than the interval it was given",
        )
        self.assertFalse(heartbeat.thread.is_alive(), "the stop joins the thread")

    def test_one_beat_moves_the_stamp_and_nothing_else(self):
        before = dict(self.store.attempt(self.attempt_id))
        heartbeat = state.Heartbeat(self.root, self.attempt_id, interval=3600).start()
        try:
            after = dict(self.store.attempt(self.attempt_id))
        finally:
            heartbeat.stop()
        self.assertIsNone(heartbeat.error)
        self.assertEqual(after["status"], before["status"])
        self.assertEqual(after["finished"], before["finished"])
        self.assertEqual(after["owner"], before["owner"], "the owner does not move")
        self.assertIsNotNone(after["heartbeat"], "the stamp is written")

    def test_a_database_that_refuses_the_stamp_is_recorded_not_raised(self):
        heartbeat = state.Heartbeat(self.root, self.attempt_id, interval=3600)
        with mock.patch.object(
            state.Store, "heartbeat", side_effect=state.WorkflowError("refused")
        ):
            heartbeat.beat_once()
        self.assertEqual(heartbeat.error, "refused", "the failure is recorded")

    def test_the_worker_carries_the_beat_around_the_step_it_runs(self):
        """The production caller (`RF-4`): `run_steps` beats while a step runs."""

        run_id = self.store.create("vibe", "a request", [("plan", [])])
        args = types.SimpleNamespace(
            run=run_id, action="start", max_retries=0,
            acknowledge_uncertain=False, no_deliver=True, stdin=False,
        )
        seen = {}
        real_heartbeat = state.Heartbeat

        def fast(directory, attempt_id, interval=None):
            seen["attempt_id"] = attempt_id
            return real_heartbeat(
                directory, attempt_id,
                interval=TEST_INTERVAL if interval is None else interval,
            )

        def slow_step(store, workspace, run, step, attempt_id, operator_answers=None):
            time.sleep(4 * TEST_INTERVAL)
            seen["beats"] = beat.call_count
            return "passed", "the step ran", None

        with mock.patch.object(main_module, "Heartbeat", side_effect=fast), \
                mock.patch.object(state.Store, "heartbeat", autospec=True) as beat, \
                mock.patch.object(main_module, "execute_step", slow_step), \
                mock.patch.object(main_module, "print_questions", lambda *a, **k: None):
            main_module.run_steps(self.store, self.root, args)

        self.assertIsNotNone(seen.get("attempt_id"), "no beat was started for the step")
        self.assertGreaterEqual(
            seen.get("beats") or 0,
            2,
            "the step ran without the store stamping the attempt it was running",
        )

    def test_the_tree_carries_a_production_caller(self):
        """`RF-4`'s reproduction, kept as a check: the caller is in the tree."""

        callers = set()
        for path in sorted((REPO_ROOT / "orchestration").rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name == "heartbeat":
                    continue
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "heartbeat"
                ):
                    callers.add(path.name)
                if isinstance(node, ast.Name) and node.id == "Heartbeat":
                    callers.add(path.name)
        self.assertIn("__main__.py", callers, "no production caller beats the attempt")
        self.assertIn("state.py", callers, "the beat's own write left the store")


if __name__ == "__main__":
    unittest.main()
