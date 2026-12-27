"""The run page lists the declared tasks, read-only (`R-OG-23.7`), offline on a real store.

The page is rendered from a read-only handle on a store that a real ``Store`` wrote.
A message that carries markup is escaped, a run without declared tasks shows no
section, and the worktree is shown relative to the console store. The serial versus
parallel explanation of `R-OG-81.4` is tested for each of its four kinds.
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import state  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import reader, server  # noqa: E402


class RunPageTasksTests(unittest.TestCase):
    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-run-page-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.store_directory = self.directory / ".acp-orchestrator"
        self.writer = Store(self.store_directory)
        self.addCleanup(self.writer.close)
        self.run_id = self.writer.create(
            "vibe", "release v2.7.0", [("implement", [])],
            run_id=state.mint_run_id(), max_parallel=4,
        )

    def page(self, run_id, workspace=None):
        handle = reader.ReadOnlyStore(self.store_directory)
        self.addCleanup(handle.close)
        payload = server.run_payload(handle, run_id, workspace=workspace)
        return server.tasks_block(handle.run(run_id), payload["tasks"],
                                  payload.get("tasks_explanation"))

    def write_plan(self, run_id, tasks):
        """Write a plan file with an acp-tasks block into a scratch workspace."""
        workspace = self.directory / "workspace"
        plans = workspace / "docs" / "plans"
        plans.mkdir(parents=True, exist_ok=True)
        block = "```acp-tasks\n" + json.dumps(tasks) + "\n```\n"
        (plans / f"run-{run_id}-plan.md").write_text(
            f"# Plan of run {run_id}\n\n{block}", encoding="utf-8")
        return workspace

    def test_the_page_lists_each_task_with_its_state_agent_and_the_limit(self):
        self.writer.task_put(self.run_id, "I1", status="merged", agent="vibe",
                             worktree="projects/abc/worktrees/run/I1")
        self.writer.task_put(self.run_id, "I2", status="failed", agent="vibe",
                             message="the task changed AGENTS.md")
        self.writer.task_put(self.run_id, "I3", status="blocked", agent="vibe")
        html = self.page(self.run_id)
        self.assertIn("<h2>Tasks</h2>", html)
        self.assertIn('>4</span> developers at once.', html)
        for task, status in (("I1", "merged"), ("I2", "failed"), ("I3", "blocked")):
            with self.subTest(task=task):
                self.assertIn(f'data-field="task">{task}</td>', html)
                self.assertIn(f'data-field="status">{status}</td>', html)
        self.assertIn("the task changed AGENTS.md", html)
        self.assertNotIn("<button", html, "the list is read-only, with no inert control")

    def test_a_message_that_carries_markup_is_escaped(self):
        self.writer.task_put(self.run_id, "I1", status="failed", agent="vibe",
                             message="<script>alert(1)</script>")
        html = self.page(self.run_id)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_a_run_without_declared_tasks_shows_no_section(self):
        self.assertEqual(self.page(self.run_id), "<div data-tasks></div>")

    def test_the_default_limit_is_twenty_when_the_run_names_none(self):
        other = self.writer.create(
            "vibe", "second", [("implement", [])], run_id=state.mint_run_id(),
        )
        self.writer.task_put(other, "T1", status="queued", agent="vibe")
        self.assertIn('>20</span> developers at once.', self.page(other))

    # -- R-OG-81.4: the four serial/parallel explanation kinds --------------------

    def test_explanation_no_tasks_declared(self):
        """No plan file and no acp-tasks block: 'serial: the plan declares no tasks'."""
        self.writer.task_put(self.run_id, "T1", status="queued", agent="vibe")
        workspace = self.directory / "workspace"
        (workspace / "docs" / "plans").mkdir(parents=True, exist_ok=True)
        # No plan file at all.
        handle = reader.ReadOnlyStore(self.store_directory)
        self.addCleanup(handle.close)
        explanation = server.explain_tasks_serial_parallel(
            workspace, handle.run(self.run_id), self.run_id)
        self.assertEqual(explanation, "serial: the plan declares no tasks")

    def test_explanation_parallel_tasks(self):
        """Disjoint files, limit > 1: 'N tasks, at most M at once'."""
        self.writer.task_put(self.run_id, "T1", status="queued", agent="vibe")
        self.writer.task_put(self.run_id, "T2", status="queued", agent="vibe")
        workspace = self.write_plan(self.run_id, [
            {"id": "T1", "depends_on": [], "files": ["a/one.py"]},
            {"id": "T2", "depends_on": [], "files": ["b/two.py"]},
        ])
        handle = reader.ReadOnlyStore(self.store_directory)
        self.addCleanup(handle.close)
        explanation = server.explain_tasks_serial_parallel(
            workspace, handle.run(self.run_id), self.run_id)
        self.assertEqual(explanation, "2 tasks, at most 4 at once")

    def test_explanation_shared_file_forces_serial(self):
        """Two tasks owning one file: 'serial: tasks T1 and T2 both own <file>'."""
        self.writer.task_put(self.run_id, "T1", status="queued", agent="vibe")
        self.writer.task_put(self.run_id, "T2", status="queued", agent="vibe")
        workspace = self.write_plan(self.run_id, [
            {"id": "T1", "depends_on": [], "files": ["shared.py"]},
            {"id": "T2", "depends_on": [], "files": ["shared.py"]},
        ])
        handle = reader.ReadOnlyStore(self.store_directory)
        self.addCleanup(handle.close)
        explanation = server.explain_tasks_serial_parallel(
            workspace, handle.run(self.run_id), self.run_id)
        self.assertEqual(explanation, "serial: tasks T1 and T2 both own shared.py")

    def test_explanation_limit_one_is_serial(self):
        """Limit of 1: 'serial: N tasks, at most 1 at once'."""
        other = self.writer.create(
            "vibe", "serial run", [("implement", [])],
            run_id=state.mint_run_id(), max_parallel=1,
        )
        self.writer.task_put(other, "T1", status="queued", agent="vibe")
        self.writer.task_put(other, "T2", status="queued", agent="vibe")
        workspace = self.write_plan(other, [
            {"id": "T1", "depends_on": [], "files": ["a/one.py"]},
            {"id": "T2", "depends_on": [], "files": ["b/two.py"]},
        ])
        handle = reader.ReadOnlyStore(self.store_directory)
        self.addCleanup(handle.close)
        explanation = server.explain_tasks_serial_parallel(
            workspace, handle.run(other), other)
        self.assertEqual(explanation, "serial: 2 tasks, at most 1 at once")

    def test_explanation_appears_in_the_served_block(self):
        """The explanation string is rendered in the tasks block HTML."""
        self.writer.task_put(self.run_id, "T1", status="queued", agent="vibe")
        self.writer.task_put(self.run_id, "T2", status="queued", agent="vibe")
        workspace = self.write_plan(self.run_id, [
            {"id": "T1", "depends_on": [], "files": ["a/one.py"]},
            {"id": "T2", "depends_on": [], "files": ["b/two.py"]},
        ])
        html = self.page(self.run_id, workspace=workspace)
        self.assertIn('data-field="tasks-explanation"', html)
        self.assertIn("2 tasks, at most 4 at once", html)

    def test_explanation_appears_in_the_json_payload(self):
        """The poll reads the explanation from the same payload (`R-OG-41.2`)."""
        self.writer.task_put(self.run_id, "T1", status="queued", agent="vibe")
        workspace = self.write_plan(self.run_id, [
            {"id": "T1", "depends_on": [], "files": ["a/one.py"]},
        ])
        handle = reader.ReadOnlyStore(self.store_directory)
        self.addCleanup(handle.close)
        payload = server.run_payload(handle, self.run_id, workspace=workspace)
        self.assertEqual(payload["tasks_explanation"], "1 tasks, at most 4 at once")


class ServedExplanationTests(unittest.TestCase):
    """R-OG-41.2 / R-OG-81.4: the page and the poll serve the same explanation.

    Regression test: the poll route recomputed the string from the state
    directory instead of the console's checkout, so auto-refresh patched
    `serial: the plan declares no tasks` over the string the page had served.
    """

    def test_the_page_and_the_poll_serve_the_same_explanation(self):
        directory = Path(tempfile.mkdtemp(prefix="acp-served-explanation-"))
        self.addCleanup(shutil.rmtree, directory, True)

        def build(root):
            store = Store(root)
            try:
                run_id = store.create("vibe", "served case", [("implement", [])],
                                      run_id=state.mint_run_id(), max_parallel=4)
                store.task_put(run_id, "T1", status="queued", agent="vibe")
                store.task_put(run_id, "T2", status="queued", agent="vibe")
                return [run_id]
            finally:
                store.close()

        running = fixtures.RunningServer(build=build)
        self.addCleanup(running.close)
        run_id = running.run_ids[0]
        plans = directory / "workspace" / "docs" / "plans"
        plans.mkdir(parents=True)
        block = "```acp-tasks\n" + json.dumps([
            {"id": "T1", "depends_on": [], "files": ["a/one.py"]},
            {"id": "T2", "depends_on": [], "files": ["b/two.py"]},
        ]) + "\n```\n"
        (plans / f"run-{run_id}-plan.md").write_text(f"# Plan\n\n{block}", encoding="utf-8")
        # The console's checkout is the tree both routes read the plan from (`R-A-54`).
        running.server.workspace = directory / "workspace"
        _status, _headers, page = running.get(f"/runs/{run_id}")
        _status, payload = running.json(f"/api/runs/{run_id}")
        self.assertIn("2 tasks, at most 4 at once", page)
        self.assertEqual(payload["tasks_explanation"], "2 tasks, at most 4 at once")


if __name__ == "__main__":
    unittest.main()
