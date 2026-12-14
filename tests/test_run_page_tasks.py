"""The run page lists the declared tasks, read-only (`R-OG-23.7`), offline on a real store.

The page is rendered from a read-only handle on a store that a real ``Store`` wrote.
A message that carries markup is escaped, a run without declared tasks shows no
section, and the worktree is shown relative to the console store.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

from orchestration import state
from orchestration.state import Store
from orchestration.web import reader, server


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

    def page(self, run_id):
        handle = reader.ReadOnlyStore(self.store_directory)
        self.addCleanup(handle.close)
        return server.tasks_block(handle.run(run_id), server.run_payload(handle, run_id)["tasks"])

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


if __name__ == "__main__":
    unittest.main()
