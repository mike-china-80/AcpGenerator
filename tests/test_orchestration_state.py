"""``orchestration/state.py``: at-rest protection and the run-scoped env grant.

The module had no test module of its own until this task, so two of its
properties are asserted here for the first time:

* **the at-rest request** (ITSO OBS-1's siblings): the store asks for `0700` on
  its directory and `0600` on `state.sqlite3`, because the registry holds
  bearer-token hashes. The request is asserted everywhere; the resulting POSIX
  mode only where a POSIX mode exists, since on Windows the NTFS ACL is the real
  control and POSIX bits are meaningless (spec §19.2, ITSO OBS-3). The check
  observes the two `0o700`/`0o600` constants through a recording `os.chmod`, and
  a **planted violation** - a temporary copy of the module with both constants
  widened - proves the predicate tracks the source rather than passing by
  construction;
* **the run-scoped environment grant** of `OD-17` (spec §19.1): recorded against
  a run, readable per run, replaced rather than merged, and **deleted when the
  run ends** - on the last finished step and on a dropped run - so no grant
  outlives the process it was handed to.

`state.py` holds no policy about *which* variables a grant carries: the spawn
side refuses a name outside the display set (`sandbox.spawn_env`), so the
policy lives in one place. The tests below assert that split, not a copy of it.
"""

import contextlib
import importlib.util
import io
import os
import shutil
import stat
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

from orchestration import __main__ as console  # noqa: E402
from orchestration import delivery, state, views  # noqa: E402
from orchestration.state import Store, WorkflowError  # noqa: E402

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402

STATE_PATH = REPO_ROOT / "orchestration" / "state.py"
STEPS = (("plan", []), ("implement", []))
GRANT = {"DISPLAY": ":0", "XAUTHORITY": "/home/operator/.Xauthority"}


def _planted_state_module(source_rewrites):
    """Import a temporary copy of ``state.py`` with ``source_rewrites`` applied.

    The copy is imported by path, so the planted module is a separate object and
    the real module keeps its own constants. ``state.py`` imports the standard
    library only, which is what makes the copy importable on its own.
    """
    text = STATE_PATH.read_text(encoding="utf-8")
    for old, new in source_rewrites:
        if old not in text:
            raise AssertionError(f"the planted rewrite {old!r} no longer matches state.py")
        text = text.replace(old, new)
    directory = Path(tempfile.mkdtemp(prefix="planted-state-"))
    path = directory / "planted_state.py"
    path.write_text(text, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("planted_state", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AtRestProtectionTests(unittest.TestCase):
    """`0700` on the directory, `0600` on the database: requested and observed."""

    def _record_chmod(self, module, directory):
        """Create a store with ``module`` while recording every ``os.chmod`` call."""
        recorded = []
        original = os.chmod

        def recording(path, mode):
            recorded.append((Path(path).name, mode))
            return original(path, mode)

        os.chmod = recording
        try:
            store = module.Store(directory)
        finally:
            os.chmod = original
        self.addCleanup(store.close)
        return recorded

    def test_the_store_requests_0700_and_0600(self):
        directory = Path(tempfile.mkdtemp(prefix="state-modes-"))
        self.addCleanup(shutil.rmtree, directory, True)
        recorded = self._record_chmod(state, directory)
        self.assertEqual(
            recorded,
            [(directory.name, 0o700), ("state.sqlite3", 0o600)],
            "the store must ask for 0700 on its directory and 0600 on the database",
        )
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(os.stat(directory).st_mode), 0o700)
            self.assertEqual(
                stat.S_IMODE(os.stat(directory / "state.sqlite3").st_mode), 0o600
            )

    def test_the_predicate_notices_a_widened_mode(self):
        """Planted violation: widen both constants and the same predicate reddens."""
        planted = _planted_state_module((("0o700", "0o777"), ("0o600", "0o666")))
        directory = Path(tempfile.mkdtemp(prefix="planted-modes-"))
        self.addCleanup(shutil.rmtree, directory, True)
        recorded = self._record_chmod(planted, directory)
        self.assertEqual(
            recorded,
            [(directory.name, 0o777), ("state.sqlite3", 0o666)],
            "the planted copy must be observed as widened, or the check cannot fail",
        )
        self.assertNotEqual(recorded, [(directory.name, 0o700), ("state.sqlite3", 0o600)])

    def test_a_refused_chmod_is_tolerated(self):
        """The documented swallow: a platform that refuses chmod must not fail the store."""
        directory = Path(tempfile.mkdtemp(prefix="state-nochmod-"))
        self.addCleanup(shutil.rmtree, directory, True)
        original = os.chmod

        def refusing(path, mode):
            raise OSError("not supported here")

        os.chmod = refusing
        try:
            store = Store(directory)
        finally:
            os.chmod = original
        self.addCleanup(store.close)
        self.assertTrue((directory / "state.sqlite3").is_file())


class RunEnvGrantTests(unittest.TestCase):
    """The run-scoped grant of `OD-17`: recorded, replaced, and deleted with the run."""

    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="state-grant-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.store = Store(self.directory)
        self.addCleanup(self.store.close)
        self.run_id = self.store.create("codex", "a request", STEPS)

    def test_a_grant_round_trips(self):
        self.store.grant_run_env(self.run_id, GRANT)
        self.assertEqual(self.store.run_env(self.run_id), GRANT)

    def test_a_run_without_a_grant_reads_empty(self):
        self.assertEqual(self.store.run_env(self.run_id), {})

    def test_a_regrant_replaces_rather_than_merges(self):
        self.store.grant_run_env(self.run_id, GRANT)
        self.store.grant_run_env(self.run_id, {"DISPLAY": ":1"})
        self.assertEqual(self.store.run_env(self.run_id), {"DISPLAY": ":1"})
        self.store.grant_run_env(self.run_id, {})
        self.assertEqual(self.store.run_env(self.run_id), {})

    def test_a_grant_is_scoped_to_its_run(self):
        other = self.store.create("codex", "another request", STEPS)
        self.store.grant_run_env(self.run_id, GRANT)
        self.assertEqual(self.store.run_env(other), {})

    def test_an_unknown_run_is_refused(self):
        with self.assertRaises(WorkflowError):
            self.store.grant_run_env("no-such-run", GRANT)
        self.assertEqual(self.store.run_env("no-such-run"), {})

    def test_a_non_string_grant_is_refused_and_changes_nothing(self):
        for values in ({"DISPLAY": 0}, {1: ":0"}, {"": ":0"}):
            with self.subTest(values=values):
                with self.assertRaises(WorkflowError):
                    self.store.grant_run_env(self.run_id, values)
                self.assertEqual(self.store.run_env(self.run_id), {})

    def test_the_grant_survives_a_step_boundary(self):
        self.store.grant_run_env(self.run_id, GRANT)
        step, attempt_id = self.store.claim(self.run_id)
        self.store.finish(self.run_id, attempt_id, "passed", "done")
        self.assertIsNotNone(step)
        self.assertEqual(self.store.run_env(self.run_id), GRANT, "a later step still needs it")

    def test_the_grant_is_deleted_when_the_run_ends(self):
        self.store.grant_run_env(self.run_id, GRANT)
        for _ in STEPS:
            _step, attempt_id = self.store.claim(self.run_id)
            self.store.finish(self.run_id, attempt_id, "passed", "done")
        self.assertIsNone(self.store.current(self.run_id), "the run must have ended")
        self.assertEqual(self.store.run_env(self.run_id), {})

    def test_a_stopped_step_keeps_the_grant(self):
        """A stopped run is resumable, so its grant is not the run's end."""
        self.store.grant_run_env(self.run_id, GRANT)
        _step, attempt_id = self.store.claim(self.run_id)
        self.store.finish(self.run_id, attempt_id, "stopped", "Stop requested.")
        self.assertTrue(self.store.run(self.run_id)["paused"])
        self.assertEqual(self.store.run_env(self.run_id), GRANT)

    def test_a_dropped_run_takes_its_grant_with_it(self):
        self.store.grant_run_env(self.run_id, GRANT)
        self.store.drop_run(self.run_id)
        self.assertEqual(self.store.run_env(self.run_id), {})
        with self.assertRaises(WorkflowError):
            self.store.run(self.run_id)

    def test_clear_reports_what_it_removed(self):
        self.store.grant_run_env(self.run_id, GRANT)
        self.assertEqual(self.store.clear_run_env(self.run_id), len(GRANT))
        self.assertEqual(self.store.clear_run_env(self.run_id), 0)

    def test_no_variable_policy_lives_in_the_state_module(self):
        """The grant is a store, not a policy: any string pair is accepted."""
        self.store.grant_run_env(self.run_id, {"ANY_NAME": "any value"})
        self.assertEqual(self.store.run_env(self.run_id), {"ANY_NAME": "any value"})


class SandboxForRunTests(unittest.TestCase):
    """The start call site's question: is this run a sandbox run, and which one?"""

    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="state-sandbox-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.store = Store(self.directory)
        self.addCleanup(self.store.close)

    def test_a_sandbox_row_is_found_by_run_id(self):
        run_id = self.store.create("codex", "a request", STEPS)
        self.store.add_sandbox("sb", self.directory / "build" / "worktrees" / "sb", "HEAD")
        self.assertIsNone(self.store.sandbox_for_run(run_id))
        self.store.set_sandbox_agent("sb", None, run_id)
        row = self.store.sandbox_for_run(run_id)
        self.assertIsNotNone(row)
        self.assertEqual(row["name"], "sb")

    def test_a_run_with_no_sandbox_row_answers_none(self):
        run_id = self.store.create("codex", "a request", STEPS)
        self.assertIsNone(self.store.sandbox_for_run(run_id))


class DeliveryErrorTests(unittest.TestCase):
    """R-OG-83.2, R-OG-83.3: a failed delivery marks the run `delivery failed`."""

    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-delivery-state-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.store = Store(self.directory / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def _pass_all_steps(self, run_id):
        """Mark every step of the run passed, so the run would read `completed`."""

        with self.store.write():
            self.store.db.execute(
                "UPDATE steps SET status = 'passed' WHERE run_id = ?", (run_id,))

    def test_the_column_is_additive_and_absent_by_default(self):
        run_id = self.store.create("vibe", "a request", [("implement", [])])
        run = self.store.run(run_id)
        self.assertIn("delivery_error", run.keys())
        self.assertIsNone(run["delivery_error"])

    def test_a_completed_run_with_a_delivery_error_reads_delivery_failed(self):
        from orchestration import views

        run_id = self.store.create("vibe", "a request", [("implement", [])])
        self._pass_all_steps(run_id)
        self.assertEqual(views.run_state(self.store, run_id)[0], "completed")
        self.store.set_delivery_error(run_id, "E-DELIVERY-GIT-COMMAND: push refused")
        state, _current = views.run_state(self.store, run_id)
        self.assertEqual(state, "completed, delivery failed")

    def test_a_successful_retry_clears_the_error(self):
        from orchestration import views

        run_id = self.store.create("vibe", "a request", [("implement", [])])
        self._pass_all_steps(run_id)
        self.store.set_delivery_error(run_id, "push refused")
        self.assertEqual(views.run_state(self.store, run_id)[0], "completed, delivery failed")
        self.store.clear_delivery_error(run_id)
        self.assertEqual(views.run_state(self.store, run_id)[0], "completed")

    def test_the_error_is_sanitized_to_500_characters(self):
        run_id = self.store.create("vibe", "a request", [("implement", [])])
        self.store.set_delivery_error(run_id, "x" * 1000)
        run = self.store.run(run_id)
        self.assertEqual(len(run["delivery_error"]), 500)

    def test_the_run_is_found_by_its_branch(self):
        run_id = self.store.create("vibe", "a request", [("implement", [])],
                                   branch="task/x", branch_source="derived",
                                   checkout="/tmp/checkout")
        self.assertEqual(self.store.run_id_by_branch("task/x"), run_id)
        self.assertIsNone(self.store.run_id_by_branch("task/other"))
        self.assertIsNone(self.store.run_id_by_branch(None))


class ManualDeliverTests(unittest.TestCase):
    """R-a / R-OG-83.2/83.4: the manual `deliver` retry marks the run on this
    checkout's task branch when it fails, and clears the recorded error when
    it succeeds - the automatic delivery path does the same."""

    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-manual-deliver-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.workspace = self.directory / "ws"
        self.workspace.mkdir()
        (self.workspace / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)
        self.run_id = self.store.create(
            "vibe", "a request", [("implement", [])],
            branch="task/x", branch_source="derived", checkout=str(self.workspace))
        with self.store.write():
            self.store.db.execute(
                "UPDATE steps SET status = 'passed' WHERE run_id = ?", (self.run_id,))

    def _cli(self, deliver_effect):
        """Run `python -m orchestration deliver` against the seeded workspace."""

        class _Git:
            stdout = "abc123def456\n"

        out = io.StringIO()
        with mock.patch.object(delivery, "current_task_branch", lambda ws: "task/x"), \
                mock.patch.object(delivery, "deliver", side_effect=deliver_effect), \
                mock.patch.object(delivery, "default_git", lambda *a, **k: _Git()), \
                contextlib.redirect_stdout(out):
            status = console.main(["deliver"], workspace=self.workspace)
        return status, out.getvalue()

    def test_a_failed_manual_delivery_marks_the_run_and_prints_the_retry(self):
        status, output = self._cli(
            delivery.DeliveryError("git push failed: see 'https://github.com' at C:\\x\\y"))
        self.assertEqual(status, 1)
        self.assertIn("delivery failed", output)
        self.assertIn("python -m orchestration deliver --release", output)
        self.assertIn("waiting commit: abc123def456", output)
        # D-12: the stored reason is sanitized, not the child's raw words.
        reason = self.store.run(self.run_id)["delivery_error"]
        self.assertIsNotNone(reason)
        self.assertNotIn("github.com", reason)
        self.assertNotIn("C:\\x", reason)
        self.assertEqual(views.run_state(self.store, self.run_id)[0], "completed, delivery failed")

    def test_a_successful_manual_retry_clears_the_recorded_error(self):
        self.store.set_delivery_error(self.run_id, "E-DELIVERY-GIT-COMMAND: push refused")
        self.assertEqual(views.run_state(self.store, self.run_id)[0], "completed, delivery failed")
        status, _output = self._cli("delivered-sha")
        self.assertEqual(status, 0)
        self.assertIsNone(self.store.run(self.run_id)["delivery_error"])
        self.assertEqual(views.run_state(self.store, self.run_id)[0], "completed")

    def test_a_workspace_with_no_run_still_delivers_and_prints(self):
        other = self.directory / "bare"
        other.mkdir()
        (other / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
        out = io.StringIO()
        with mock.patch.object(delivery, "current_task_branch", lambda ws: None), \
                mock.patch.object(delivery, "deliver", return_value="sha"), \
                contextlib.redirect_stdout(out):
            status = console.main(["deliver"], workspace=other)
        self.assertEqual(status, 0)


class DeliveryFailedServedTests(unittest.TestCase):
    """R-OG-83.3: a seeded `delivery failed` run renders in the run list and on
    its own page - the served surfaces, not only the state word."""

    @classmethod
    def setUpClass(cls):
        def build(root):
            ids = seeder.seed(root, runs=1, running=False, questions=False)
            store = Store(root)
            try:
                with store.write():
                    store.db.execute("UPDATE steps SET status = 'passed' WHERE run_id = ?",
                                     (ids[0],))
                store.set_delivery_error(
                    ids[0], "E-DELIVERY-GIT-COMMAND: push refused\nwaiting commit: 0123abc")
            finally:
                store.close()
            return ids

        cls.running = fixtures.RunningServer(build=build)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_run_list_shows_delivery_failed(self):
        import re
        _status, _headers, body = self.running.get("/")
        row = re.search(rf'<tr data-run-row="{self.run_id}">.*?</tr>', body, re.S).group(0)
        self.assertIn('data-status="completed, delivery failed"', row)
        self.assertIn("delivery failed", row)
        self.assertIn("python -m orchestration deliver --release", row)
        # R-OG-85.2: the masked message and the waiting commit are in the row too.
        self.assertIn("push refused", row)
        self.assertIn("Waiting commit: 0123abc", row)

    def test_the_run_page_shows_delivery_failed(self):
        _status, _headers, body = self.running.get(f"/runs/{self.run_id}")
        self.assertIn('data-status="completed, delivery failed"', body)
        self.assertIn("completed, delivery failed", body)
        self.assertIn("push refused", body)
        self.assertIn("0123abc", body)
        self.assertIn("python -m orchestration deliver --release", body)
        self.assertNotIn('data-status="completed"', body)

    def test_the_run_list_never_reads_plain_completed_for_it(self):
        import re
        _status, _headers, body = self.running.get("/")
        row = re.search(rf'<tr data-run-row="{self.run_id}">.*?</tr>', body, re.S).group(0)
        self.assertNotIn('data-status="completed"', row)


if __name__ == "__main__":
    unittest.main()
