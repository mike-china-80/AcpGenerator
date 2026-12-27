"""Parallel implementation in a scratch repository, with stub agents (`R-OG-23`), offline.

A scratch git repository carries a task branch; the store is a temporary one; the
developer and the Project Lead are stub turns that edit files. What is asserted:

* three independent tasks start together and merge with ``--no-ff``, one merge
  commit each, and each task's worktree and sub-branch are gone once merged;
* two tasks that edit the same line conflict, the Project Lead stub resolves it, the
  resolution is committed and recorded in the run's decisions file;
* a failed task blocks only its dependent, and the step reads failed naming all;
* a developer that changes ``AGENTS.md`` fails its task naming the path, and the
  task branch carries no such change (`R-OG-24.8`);
* a resume runs only the tasks not merged.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration import __main__ as console  # noqa: E402
from orchestration import parallel, state  # noqa: E402
from orchestration.state import Store  # noqa: E402

GIT = shutil.which("git")


def git(cwd, *args):
    completed = subprocess.run(
        [GIT, *args], cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", timeout=120,
        env=dict(os.environ, GIT_TERMINAL_PROMPT="0"),
    )
    if completed.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {completed.stderr}")
    return completed.stdout


def plan_with(tasks):
    import json
    return "# Plan\n\n```acp-tasks\n" + json.dumps(tasks) + "\n```\n"


class Scratch:
    """A scratch repository on task/v2.7.0 with a temporary store and a stub agent."""

    def __init__(self, testcase, tasks):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-impl-"))
        testcase.addCleanup(shutil.rmtree, self.directory, True)
        self.workspace = self.directory / "repo"
        self.workspace.mkdir()
        git(self.workspace, "init", "-q", "-b", "task/v2.7.0")
        git(self.workspace, "config", "user.name", "Scratch")
        git(self.workspace, "config", "user.email", "scratch@example.invalid")
        (self.workspace / ".gitignore").write_text(".acp-orchestrator/\n", encoding="utf-8")
        (self.workspace / "shared.txt").write_text("base\n", encoding="utf-8")
        (self.workspace / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
        git(self.workspace, "add", "-A")
        git(self.workspace, "commit", "-q", "-m", "base")
        self.store = Store(self.directory / "store")
        self.run_id = self.store.create(
            "vibe", "release v2.7.0", [("implement", [])],
            branch="task/v2.7.0", branch_source="explicit", checkout=str(self.workspace),
            run_id=state.mint_run_id(), max_parallel=None,
        )
        plan = self.workspace / "docs" / "plans"
        plan.mkdir(parents=True)
        (plan / f"run-{self.run_id}-plan.md").write_text(plan_with(tasks), encoding="utf-8")
        git(self.workspace, "add", "-A")
        git(self.workspace, "commit", "-q", "-m", "plan")
        self.run = self.store.run(self.run_id)


class StubBackends:
    """Stand-ins for the agent classes: they edit what the behaviour map says."""

    def __init__(self, behaviour, barrier=None):
        self.behaviour = behaviour
        self.barrier = barrier
        self.calls = []
        self.lock = threading.Lock()

    def factory(self):
        stubs = self

        class Stub:
            def __init__(self, workspace, **_arguments):
                self.workspace = Path(workspace)

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def start_or_resume(self, previous, write=True):
                return "session"

            def run(self, session_id, prompt, stopped, record_turn):
                with stubs.lock:
                    stubs.calls.append((self.workspace.name, prompt[:40]))
                if stubs.barrier is not None and "Implement task" in prompt:
                    stubs.barrier.wait(timeout=10)
                return stubs.behaviour(self.workspace, prompt)

        return Stub


def developer_behaviour(task_writes, failures=()):
    """A behaviour: a task writes its files; ``failures`` names tasks whose check fails."""

    def behaviour(workspace, prompt):
        task = prompt.split("Implement task ", 1)[1].split(" ", 1)[0]
        if task in failures:
            return "failed", f"{task}: the check failed"
        for relative, text in task_writes.get(task, {}).items():
            target = workspace / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        return "passed", f"{task} done"

    return behaviour


def project_lead_resolves(workspace, prompt):
    """The stub Project Lead: keep both lines, stage, and report the decision."""

    (workspace / "shared.txt").write_text("a and b\n", encoding="utf-8")
    git(workspace, "add", "shared.txt")
    return "passed", "kept both changes in shared.txt"


class ImplementationRepoTests(unittest.TestCase):
    def run_tasks(self, scratch, stubs, conflict=None, limit=4):
        tasks = parallel.parse_tasks(scratch.workspace.joinpath(
            "docs", "plans", f"run-{scratch.run_id}-plan.md").read_text(encoding="utf-8"))
        original = console._task_turn

        def fake_turn(store, run, attempt_id, kind, path, prompt, label, reasons):
            if Path(path) == scratch.workspace:
                # The Project Lead's turn, in the task branch checkout.
                if conflict is None:
                    return False, "no conflict was expected"
                status, text = conflict(path, prompt)
                return status == "passed", text
            stub_class = stubs.factory()
            with stub_class(path) as agent:
                session = agent.start_or_resume(None, write=True)
                status, result = agent.run(session, prompt, lambda: False, lambda turn: None)
            return status == "passed", result

        console._task_turn = fake_turn
        self.addCleanup(setattr, console, "_task_turn", original)
        return console.run_declared_tasks(
            scratch.store, scratch.workspace, scratch.store.run(scratch.run_id),
            1, "vibe", tasks,
        )

    def test_three_independent_tasks_start_together_and_merge_with_no_ff(self):
        tasks = [
            {"id": "A", "files": ["a.txt"]},
            {"id": "B", "files": ["b.txt"]},
            {"id": "C", "files": ["c.txt"]},
        ]
        scratch = Scratch(self, tasks)
        barrier = threading.Barrier(3, timeout=10)
        stubs = StubBackends(developer_behaviour({
            "A": {"a.txt": "a\n"}, "B": {"b.txt": "b\n"}, "C": {"c.txt": "c\n"},
        }), barrier=barrier)
        status, result, _ = self.run_tasks(scratch, stubs)
        self.assertEqual(status, "passed", result)
        merges = git(scratch.workspace, "log", "--merges", "--format=%s").splitlines()
        self.assertEqual(len([line for line in merges if f"task/{scratch.run_id}/" in line]), 3)
        for name in ("a.txt", "b.txt", "c.txt"):
            self.assertTrue((scratch.workspace / name).is_file())
        self.assertEqual(
            sorted(row["status"] for row in scratch.store.tasks(scratch.run_id)), ["merged"] * 3)
        worktrees = git(scratch.workspace, "worktree", "list")
        self.assertNotIn(".acp-orchestrator/worktrees", worktrees, "merged worktrees are gone")

    def test_a_conflict_goes_to_the_project_lead_and_is_recorded(self):
        tasks = [
            {"id": "A", "files": ["a.txt"]},
            {"id": "B", "files": ["b.txt"]},
        ]
        scratch = Scratch(self, tasks)
        stubs = StubBackends(developer_behaviour({
            "A": {"shared.txt": "from a\n"}, "B": {"shared.txt": "from b\n"},
        }), barrier=threading.Barrier(2))  # both branch before either merges, else no conflict
        status, result, _ = self.run_tasks(scratch, stubs, conflict=lambda p, q: project_lead_resolves(p, q))
        self.assertEqual(status, "passed", result)
        self.assertEqual((scratch.workspace / "shared.txt").read_text(encoding="utf-8"), "a and b\n")
        decisions = scratch.workspace / "docs" / "tasks" / f"run-{scratch.run_id}-decisions.md"
        recorded = decisions.read_text(encoding="utf-8")
        # Whichever task merged second is the one that conflicted (completion order).
        self.assertRegex(recorded, r"Merge conflict resolved, task [AB]\.")
        self.assertIn("shared.txt", recorded)

    def test_a_refused_resolution_leaves_no_conflict_marker_in_the_task_branch(self):
        tasks = [{"id": "A", "files": ["a.txt"]}, {"id": "B", "files": ["b.txt"]}]
        scratch = Scratch(self, tasks)
        stubs = StubBackends(developer_behaviour({
            "A": {"shared.txt": "from a\n"}, "B": {"shared.txt": "from b\n"},
        }), barrier=threading.Barrier(2))  # both branch before either merges, else no conflict
        status, result, _ = self.run_tasks(
            scratch, stubs, conflict=lambda p, q: ("failed", "I cannot decide"))
        self.assertEqual(status, "failed")
        # Which task conflicts depends on completion order; the other one merged.
        self.assertRegex(result, r"failed: [AB] \(")
        shared = (scratch.workspace / "shared.txt").read_text(encoding="utf-8")
        self.assertNotIn("<<<<<<<", shared)
        self.assertEqual(git(scratch.workspace, "status", "--porcelain").strip(), "")

    def test_a_failed_task_blocks_only_its_dependents_and_the_step_names_them(self):
        tasks = [
            {"id": "Ok", "files": ["ok.txt"]},
            {"id": "Bad", "files": ["bad.txt"]},
            {"id": "Child", "depends_on": ["Bad"], "files": ["child.txt"]},
            {"id": "Other", "files": ["other.txt"]},
        ]
        scratch = Scratch(self, tasks)
        stubs = StubBackends(developer_behaviour({
            "Ok": {"ok.txt": "ok\n"}, "Other": {"other.txt": "other\n"},
        }, failures=("Bad",)))
        status, result, _ = self.run_tasks(scratch, stubs)
        self.assertEqual(status, "failed")
        for name in ("Bad", "Child"):
            self.assertIn(name, result)
        rows = {row["task"]: row["status"] for row in scratch.store.tasks(scratch.run_id)}
        self.assertEqual(rows, {"Ok": "merged", "Bad": "failed", "Child": "blocked", "Other": "merged"})

    def test_a_developer_that_changes_agents_md_fails_its_task_naming_the_path(self):
        tasks = [{"id": "Rogue", "files": ["rogue.txt"]}]
        scratch = Scratch(self, tasks)
        stubs = StubBackends(developer_behaviour({"Rogue": {"AGENTS.md": "# changed\n"}}))
        status, result, _ = self.run_tasks(scratch, stubs)
        self.assertEqual(status, "failed")
        self.assertIn("AGENTS.md", result)
        self.assertEqual((scratch.workspace / "AGENTS.md").read_text(encoding="utf-8"), "# agents\n")

    def test_a_resume_runs_only_the_tasks_not_merged(self):
        tasks = [{"id": "A", "files": ["a.txt"]}, {"id": "B", "files": ["b.txt"]}]
        scratch = Scratch(self, tasks)
        scratch.store.task_put(scratch.run_id, "A", status="merged")
        stubs = StubBackends(developer_behaviour({"B": {"b.txt": "b\n"}}))
        status, result, _ = self.run_tasks(scratch, stubs)
        self.assertEqual(status, "passed", result)
        self.assertEqual([call for call in stubs.calls if "Implement task A" in call[1]], [])
        self.assertEqual(len(stubs.calls), 1)

    def test_a_run_without_a_task_branch_starts_no_task(self):
        scratch = Scratch(self, [{"id": "A", "files": ["a.txt"]}])
        run = dict(scratch.store.run(scratch.run_id))
        run["branch"] = None
        status, result = console_implementation_refusal(scratch, run)
        self.assertEqual(status, "failed")
        self.assertIn("no task was started", result)


def console_implementation_refusal(scratch, run):
    from orchestration import implementation

    return implementation.run_implementation(
        scratch.store, scratch.workspace, run,
        parallel.parse_tasks(plan_with([{"id": "A", "files": ["a.txt"]}])), 2,
        lambda *args: (True, ""), lambda *args: (True, ""), log=lambda text: None,
    )


if __name__ == "__main__":
    unittest.main()
