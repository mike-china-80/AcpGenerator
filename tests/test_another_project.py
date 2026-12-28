"""R-OG-88: the console works on another git project, proved on synthetic repositories.

Every check uses a throwaway repository with a local bare repository as its origin and synthetic
files only. The agent is a stub ACP server (`tests/support/stub_acp_agent.py`) reached through a
`vibe-acp` shim on PATH, so the console's real client, step loop, branch, worktree and delivery all
run; only the model is replaced. The shim is a POSIX script: the end-to-end class is skipped on
Windows with that reason, and the path, refusal and label checks run on both hosts.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))

from orchestration import __main__ as console  # noqa: E402
from orchestration import bridge, projects  # noqa: E402
from orchestration.state import Store, WorkflowError  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

POSIX = os.name != "nt"
GIT = shutil.which("git") or "git"
PRIVATE = ("AGENTS.md", "CLAUDE.md", "agents/", ".claude/", ".acp-orchestrator/", "orchestration/")


def git(repo, *args, check=True):
    done = subprocess.run([GIT, "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    if check and done.returncode:
        raise AssertionError(f"git {' '.join(args)}: {done.stderr}")
    return done.stdout.strip()


def make_project(root, name, branch="main", agents=False):
    bare, project = Path(root) / f"{name}-origin.git", Path(root) / name
    subprocess.run([GIT, "init", "-q", "--bare", "-b", branch, str(bare)], check=True)
    subprocess.run([GIT, "clone", "-q", str(bare), str(project)], check=True, capture_output=True)
    for key, value in (("user.name", "Synthetic"), ("user.email", "s@example.invalid"),
                       ("commit.gpgsign", "false"), ("tag.gpgsign", "false")):
        git(project, "config", key, value)
    git(project, "checkout", "-q", "-B", branch)
    (project / "README.md").write_text("# synthetic\n", encoding="utf-8")
    (project / "VERSION").write_text("v0.1.0\n", encoding="utf-8")
    (project / ".gitignore").write_text(".acp-orchestrator/\n", encoding="utf-8")
    if agents:
        (project / "AGENTS.md").write_text("# project agents\n", encoding="utf-8")
    git(project, "add", ".")
    git(project, "commit", "-q", "-m", "initial")
    git(project, "push", "-q", "-u", "origin", branch)
    return project, bare


def make_console(root):
    workspace = Path(root) / "console"
    workspace.mkdir()
    shutil.copy(REPO / "AGENTS.md", workspace / "AGENTS.md")
    shutil.copytree(REPO / "agents", workspace / "agents")
    (workspace / "spec").mkdir()
    (workspace / "spec" / "request.md").write_text("Add a greeting file.\n", encoding="utf-8")
    subprocess.run([GIT, "init", "-q", "-b", "main", str(workspace)], check=True)
    for key, value in (("user.name", "Synthetic"), ("user.email", "s@example.invalid"),
                       ("commit.gpgsign", "false")):
        git(workspace, "config", key, value)
    (workspace / ".gitignore").write_text(".acp-orchestrator/\n", encoding="utf-8")
    git(workspace, "add", ".")
    git(workspace, "commit", "-q", "-m", "console")
    return workspace


def install_shim(root):
    """A ``vibe-acp`` on PATH that runs the stub ACP server; returns ``(bin dir, prompts dir)``."""

    bin_dir, prompts = Path(root) / "bin", Path(root) / "prompts"
    bin_dir.mkdir()
    shim = bin_dir / "vibe-acp"
    shim.write_text(
        f'#!/bin/sh\nSTUB_ACP_PROMPTS="{prompts}" exec "{sys.executable}" '
        f'"{REPO / "tests" / "support" / "stub_acp_agent.py"}" "$@"\n', encoding="utf-8")
    shim.chmod(0o755)
    return bin_dir, prompts


class Env:
    """One scratch console plus the environment its children run under."""

    def __init__(self, case):
        self.root = Path(tempfile.mkdtemp(prefix="another-project-"))
        case.addCleanup(shutil.rmtree, self.root, True)
        self.console = make_console(self.root)
        self.environ = dict(os.environ, PYTHONPATH=str(REPO))
        self.prompts = self.root / "prompts"
        if POSIX:
            bin_dir, self.prompts = install_shim(self.root)
            self.environ["PATH"] = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"

    def cli(self, *argv, timeout=300):
        done = subprocess.run([sys.executable, "-m", "orchestration", *argv], cwd=str(self.console),
                              env=self.environ, capture_output=True, text=True, encoding="utf-8",
                              timeout=timeout)
        return done.returncode, done.stdout, done.stderr

    def store(self):
        return Store(self.console / ".acp-orchestrator")

    def wait_completed(self, run_id, seconds=240):
        end = time.time() + seconds
        while time.time() < end:
            store = self.store()
            try:
                run = store.run(run_id)
                if all(step["status"] == "passed" for step in store.steps(run_id)):
                    return True
            finally:
                store.close()
            time.sleep(1)
        return False


@unittest.skipUnless(POSIX, "not run: the POSIX shell that runs the `vibe-acp` shim is not on the path of a Windows host")
class EndToEndTests(unittest.TestCase):
    """Lines 1, 2, 3, 4 and 7 of the request, from the command line, and the web launch."""

    @classmethod
    def setUpClass(cls):
        cls.case = unittest.TestCase()
        cls.env = Env(cls.case)
        cls.project, cls.bare = make_project(cls.env.root, "projA")
        cls.console_head = git(cls.env.console, "rev-parse", "HEAD")
        cls.console_branches = git(cls.env.console, "branch", "--list")
        assert cls.env.cli("projects", "add", str(cls.project))[0] == 0
        code, out, err = cls.env.cli("create", "vibe", "--project", str(cls.project), "--agent", "vibe",
                                     "Add a greeting file")
        assert code == 0, err
        cls.run_id = out.strip().splitlines()[-1]
        cls.code, cls.out, cls.err = cls.env.cli("start", cls.run_id)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.env.root, ignore_errors=True)

    def test_the_run_goes_through_every_step_and_delivers(self):
        self.assertEqual(self.code, 0, self.err)
        for step in ("plan", "plan-review", "approval", "implement", "review", "validate"):
            self.assertRegex(self.out, rf"{step}: (passed|auto-approved)", step)
        self.assertIn("delivered to main", self.out)

    def test_the_merge_is_a_no_ff_merge_on_the_default_branch_and_reaches_the_bare_origin(self):
        parents = git(self.project, "rev-list", "--parents", "-n", "1", "main").split()
        self.assertEqual(len(parents), 3, "a merge commit has two parents")
        self.assertEqual(git(self.project, "rev-parse", "main"), git(self.bare, "rev-parse", "main"))
        self.assertIn("greeting.txt", git(self.project, "ls-tree", "-r", "--name-only", "main"))

    def test_the_task_branch_is_in_the_target_and_never_in_the_console(self):
        self.assertIn("task/add-a-greeting-file", git(self.project, "branch", "--list"))
        self.assertEqual(git(self.env.console, "branch", "--list"), self.console_branches)
        self.assertEqual(git(self.env.console, "rev-parse", "HEAD"), self.console_head)
        self.assertEqual(git(self.env.console, "status", "--porcelain"), "")

    def test_state_stays_in_the_console_and_nothing_private_reaches_the_target_history(self):
        names = git(self.project, "log", "--all", "--name-only", "--pretty=format:").splitlines()
        for name in filter(None, names):
            self.assertFalse(name.startswith(PRIVATE), name)
        self.assertTrue((self.env.console / ".acp-orchestrator" / "state.sqlite3").is_file())
        self.assertFalse((self.project / ".acp-orchestrator").exists())
        self.assertEqual(git(self.project, "status", "--porcelain"), "")
        self.assertFalse((self.env.console / "docs").exists(), "no plan or note in the console's checkout")

    def test_the_plan_is_in_the_project_docs_as_the_spec_says(self):
        plan = f"docs/plans/run-{self.run_id}-plan.md"
        self.assertIn(plan, git(self.project, "ls-tree", "-r", "--name-only", "main").splitlines())

    def test_a_project_without_agents_md_still_gets_the_consoles_role_profiles(self):
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertFalse((self.project / "agents").exists())
        prompt = (self.env.prompts / "plan.txt").read_text(encoding="utf-8")
        self.assertIn("target project projA", prompt)
        self.assertIn(f"AGENTS.md: {self.env.console / 'AGENTS.md'} (console)", prompt)
        for role in ("analyst", "tester", "developer", "itso"):
            self.assertIn(f"agents/{role}.md: {self.env.console / 'agents' / (role + '.md')} (console)", prompt)

    def test_the_release_branch_and_tag_are_made_in_the_project_from_its_version_file(self):
        self.assertIn("v0.1.0", git(self.project, "branch", "--list"))
        self.assertEqual(git(self.project, "tag", "--list"), "v0.1.0")

    def test_the_run_list_and_the_pages_name_the_project(self):
        status = self.env.cli("list")[1]
        self.assertIn(self.run_id, status)
        store = self.env.store()
        try:
            facts = views_json.run_facts(store, store.run(self.run_id))
            self.assertEqual(facts["project"], "projA")
            row = server.run_row(facts)
            self.assertRegex(row, r'data-field="project">projA<')
            from orchestration.web.reader import ReadOnlyStore
        finally:
            store.close()
        reader = ReadOnlyStore(self.env.console / ".acp-orchestrator")
        try:
            page = server.render_run_page(reader, self.run_id, "127.0.0.1:1", "OK",
                                          workspace=self.env.console, root=self.env.console / ".acp-orchestrator")
        finally:
            reader.close()
        self.assertRegex(page, r'Project <span data-field="project">projA</span>')

    def test_a_console_run_is_labelled_as_the_consoles_own_checkout(self):
        self.assertEqual(projects.label(None), "the console's own checkout")

    def test_the_web_launch_runs_the_same_flow_on_a_second_project_at_the_same_time(self):
        env = Env(self)
        first, first_bare = make_project(env.root, "projB")
        second, second_bare = make_project(env.root, "projC", branch="master")
        for path in (first, second):
            self.assertEqual(env.cli("projects", "add", str(path))[0], 0)
        root = env.console / ".acp-orchestrator"
        os.environ["PYTHONPATH"] = str(REPO)
        runs = []
        old_path = os.environ["PATH"]
        os.environ["PATH"] = env.environ["PATH"]
        try:
            for path in (first, second):
                reply = bridge.launch(root, {"spec": "spec/request.md", "project": str(path), "phase": "dev",
                                             "agent": "vibe", "confirm": True}, env.console)
                self.assertEqual(reply["code"], "ok", reply)
                runs.append(reply["run"])
            self.assertEqual(len(set(runs)), 2)
            for run_id in runs:
                self.assertTrue(env.wait_completed(run_id), f"run {run_id} did not complete")
        finally:
            os.environ["PATH"] = old_path
        deadline = time.time() + 60
        while time.time() < deadline and not (
                git(first, "rev-parse", "main") == git(first_bare, "rev-parse", "main") and
                git(second, "rev-parse", "master") == git(second_bare, "rev-parse", "master") and
                len(git(first, "rev-list", "--parents", "-n", "1", "main").split()) == 3 and
                len(git(second, "rev-list", "--parents", "-n", "1", "master").split()) == 3):
            time.sleep(1)
        # Each project merged on ITS default branch (`main` and `master`) and pushed to its own origin.
        for project, bare, branch in ((first, first_bare, "main"), (second, second_bare, "master")):
            self.assertEqual(len(git(project, "rev-list", "--parents", "-n", "1", branch).split()), 3, branch)
            self.assertEqual(git(project, "rev-parse", branch), git(bare, "rev-parse", branch))
            self.assertIn("greeting.txt", git(project, "ls-tree", "-r", "--name-only", branch))
        self.assertEqual(git(env.console, "branch", "--list"), "* main")
        store = env.store()
        try:
            labels = sorted(views_json.run_facts(store, store.run(run_id))["project"] for run_id in runs)
        finally:
            store.close()
        self.assertEqual(labels, ["projB", "projC"])


@unittest.skipUnless(POSIX, "not run: the POSIX shell that runs the `vibe-acp` shim is not on the path of a Windows host")
class RefusalTests(unittest.TestCase):
    """Line 5: a refusal is one clear line and changes nothing."""

    def setUp(self):
        self.env = Env(self)
        self.project, self.bare = make_project(self.env.root, "refuse")
        self.env.cli("projects", "add", str(self.project))

    def snapshot(self):
        store = self.env.store()
        try:
            runs = len(store.list_runs())
        finally:
            store.close()
        return (git(self.project, "branch", "--list"), git(self.project, "rev-parse", "HEAD"),
                git(self.project, "status", "--porcelain"), runs,
                (self.env.console / ".acp-orchestrator" / "projects.json").read_text(encoding="utf-8"))

    def refused(self, *argv):
        before = self.snapshot()
        code, out, err = self.env.cli("create", "vibe", *argv, "A request")
        self.assertNotEqual(code, 0, out)
        text = (err + out).strip()
        self.assertEqual(self.snapshot(), before, "a refusal changes nothing")
        return text

    def test_a_dirty_tree_is_refused(self):
        (self.project / "stray.txt").write_text("x", encoding="utf-8")
        self.assertIn("not clean", self.refused("--project", str(self.project)))

    def test_a_missing_origin_is_refused(self):
        git(self.project, "remote", "remove", "origin")
        self.assertIn("no origin", self.refused("--project", str(self.project)))

    def test_a_detached_head_is_refused(self):
        git(self.project, "checkout", "-q", "--detach")
        self.assertIn("detached HEAD", self.refused("--project", str(self.project)))

    def test_a_project_outside_the_allow_list_is_refused(self):
        other, _bare = make_project(self.env.root, "unlisted")
        self.assertIn("not on the allow-list", self.refused("--project", str(other)))

    def test_a_path_with_dotdot_and_a_url_are_refused(self):
        self.assertIn("..", self.refused("--project", str(self.project) + "/../x"))
        self.assertIn("not a URL", self.refused("--project", "https://example.invalid/r.git"))

    def test_the_web_launch_refuses_the_same_way_and_spawns_nothing(self):
        git(self.project, "checkout", "-q", "--detach")
        spawned = []
        reply = bridge.launch(self.env.console / ".acp-orchestrator",
                              {"spec": "spec/request.md", "project": str(self.project), "phase": "dev", "confirm": True},
                              self.env.console, spawn=lambda *a, **k: spawned.append(a))
        self.assertEqual(reply["code"], "bad_request")
        self.assertIn("detached HEAD", reply["reason"])
        self.assertEqual(spawned, [])

    def test_the_web_launch_hands_the_project_to_the_child(self):
        seen = []

        class Child:
            stdout = None

        def spawn(argv, **kwargs):
            seen.append(argv)
            import io
            child = Child()
            child.stdout = io.BytesIO(b"abc123def456\n")
            return child

        reply = bridge.launch(self.env.console / ".acp-orchestrator",
                              {"spec": "spec/request.md", "project": str(self.project), "phase": "dev", "confirm": True},
                              self.env.console, spawn=spawn)
        self.assertEqual(reply["code"], "ok", reply)
        self.assertIn("--project", seen[0])
        self.assertEqual(seen[0][seen[0].index("--project") + 1], str(self.project))


class DefaultBranchAndPathTests(unittest.TestCase):
    def test_master_and_main_are_both_resolved_from_the_projects_own_origin(self):
        from orchestration import delivery

        env = Env(self)
        for branch in ("main", "master"):
            project, _bare = make_project(env.root, f"p-{branch}", branch=branch)
            resolved = delivery.resolve_integration_branch(project)
            self.assertEqual(resolved[0] if isinstance(resolved, tuple) else resolved, branch)

    @unittest.skipUnless(POSIX and Path("/mnt/c").is_dir(), "not run: /mnt/c is not on the path of this host (a WSL path needs WSL)")
    def test_a_wsl_path_under_mnt_c_is_accepted(self):
        base = Path("/mnt/c") / f"acp-wsl-path-{os.getpid()}"
        base.mkdir()
        self.addCleanup(shutil.rmtree, base, True)
        env = Env(self)
        project, _bare = make_project(base, "wsl")
        self.assertTrue(str(project).startswith("/mnt/c/"))
        self.assertEqual(env.cli("projects", "add", str(project))[0], 0)
        self.assertEqual(projects.resolve(env.console, str(project)), project)

    @unittest.skipUnless(os.name == "nt", "not run: a Windows drive path (C:\\...) is not on the path of a non-Windows host")
    def test_a_windows_drive_path_is_accepted(self):
        env = Env(self)
        project, _bare = make_project(env.root, "win")
        self.assertRegex(str(project), r"^[A-Za-z]:\\")
        self.assertEqual(env.cli("projects", "add", str(project))[0], 0)
        self.assertEqual(Path(projects.resolve(env.console, str(project))), project)

    def test_a_url_is_refused_and_the_two_path_forms_are_never_translated(self):
        # A documented limit: the console never translates `C:\x` to `/mnt/c/x` or back.
        with self.assertRaises(WorkflowError):
            projects.preview("https://example.invalid/repository.git")
        if os.name != "nt":
            self.assertNotEqual(str(projects._normal("C:\\x")), "/mnt/c/x")


class UsingAnotherProjectDocTests(unittest.TestCase):
    def test_every_topic_has_a_heading(self):
        text = (REPO / "docs" / "using-another-project.md").read_text(encoding="utf-8")
        for heading in ("Add a project", "What the console creates", "What it never touches", "Launch",
                        "Deliver", "Clean up", "Known limits"):
            self.assertRegex(text, rf"(?m)^#{{1,3}} .*{heading}", heading)


if __name__ == "__main__":
    unittest.main()
