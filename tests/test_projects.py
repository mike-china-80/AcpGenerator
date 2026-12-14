"""Target projects (`R-OG-24`): the allow-list, the refusals, the overrides and the store.

Every check runs offline on scratch git repositories with a bare ``origin``. A
refusal is checked by byte: the console's registry and the target's status are
compared before and after, and the target carries no console path.
"""

import io
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration import __main__ as cli
from orchestration import implementation, projects
from orchestration.state import WorkflowError

GIT = shutil.which("git") or "git"


def git(cwd, *args):
    completed = subprocess.run(
        [GIT, *args], cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", timeout=120,
        env=dict(os.environ, GIT_TERMINAL_PROMPT="0"),
    )
    if completed.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {completed.stderr}")
    return completed.stdout


class Fixture(unittest.TestCase):
    """A console with AGENTS.md, a bare origin and a scratch target repository."""

    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-projects-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.console = self.directory / "console"
        self.console.mkdir()
        (self.console / "AGENTS.md").write_text("# console agents\n", encoding="utf-8")
        (self.console / "agents").mkdir()
        (self.console / "agents" / "tester.md").write_text("console tester\n", encoding="utf-8")
        (self.console / "agents" / "developer.md").write_text("console developer\n", encoding="utf-8")
        self.origin = self.directory / "origin.git"
        git(self.directory, "init", "-q", "--bare", str(self.origin))
        self.target = self.make_repo("target", origin=True)

    def make_repo(self, name, origin=True):
        path = self.directory / name
        path.mkdir()
        git(path, "init", "-q", "-b", "main")
        git(path, "config", "user.name", "Scratch")
        git(path, "config", "user.email", "scratch@example.invalid")
        (path / "README.md").write_text("scratch\n", encoding="utf-8")
        git(path, "add", "-A")
        git(path, "commit", "-q", "-m", "base")
        if origin:
            git(path, "remote", "add", "origin", str(self.origin))
            git(path, "push", "-q", "origin", "main")
        return path

    def registry_bytes(self):
        path = projects.registry_path(self.console)
        return path.read_bytes() if path.exists() else None

    def target_status(self, path):
        return git(path, "status", "--porcelain", "--ignored"), git(path, "rev-parse", "HEAD")


class AllowListTests(Fixture):
    def test_a_scratch_repository_is_accepted_and_listed(self):
        added = projects.add(self.console, str(self.target))
        self.assertEqual(added, str(self.target))
        self.assertEqual(projects.load(self.console), [str(self.target)])
        self.assertEqual(projects.resolve(self.console, str(self.target)), self.target)

    def test_a_plain_folder_is_refused_with_one_line_and_no_registry(self):
        plain = self.directory / "plain"
        plain.mkdir()
        before = self.registry_bytes()
        with self.assertRaises(WorkflowError) as raised:
            projects.add(self.console, str(plain))
        self.assertNotIn("\n", str(raised.exception))
        self.assertEqual(self.registry_bytes(), before)
        self.assertFalse(projects.registry_path(self.console).exists())

    def test_a_dirty_repository_is_refused(self):
        (self.target / "README.md").write_text("changed\n", encoding="utf-8")
        with self.assertRaisesRegex(WorkflowError, "not clean"):
            projects.add(self.console, str(self.target))

    def test_a_repository_without_origin_is_refused(self):
        bare = self.make_repo("no-origin", origin=False)
        with self.assertRaisesRegex(WorkflowError, "no origin"):
            projects.add(self.console, str(bare))

    def test_an_unlisted_path_is_refused_by_resolve(self):
        with self.assertRaisesRegex(WorkflowError, "not on the allow-list"):
            projects.resolve(self.console, str(self.target))

    def test_a_path_with_dot_dot_is_refused_before_anything_is_read(self):
        projects.add(self.console, str(self.target))
        with self.assertRaisesRegex(WorkflowError, "may not contain"):
            projects.resolve(self.console, str(self.target) + "/../target")

    def test_a_symbolic_link_leaving_its_location_is_refused(self):
        projects.add(self.console, str(self.target))
        link = self.directory / "link-to-target"
        try:
            os.symlink(self.target, link)
        except OSError as exc:  # Windows without the symlink privilege
            self.skipTest(f"cannot create a symbolic link here: {exc}")
        with self.assertRaisesRegex(WorkflowError, "symbolic link"):
            projects.resolve(self.console, str(link))
        with self.assertRaisesRegex(WorkflowError, "symbolic link"):
            projects.add(self.console, str(link))

    def test_remove_takes_the_path_off_and_leaves_the_project_alone(self):
        projects.add(self.console, str(self.target))
        before = self.target_status(self.target)
        projects.remove(self.console, str(self.target))
        self.assertEqual(projects.load(self.console), [])
        self.assertEqual(self.target_status(self.target), before)


class CommandRefusalTests(Fixture):
    """A refused `--project` creates no store, no run and no byte (`R-OG-24.1`)."""

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = cli.main(argv, workspace=self.console)
        return status, err.getvalue()

    def test_an_unlisted_project_creates_no_store_and_no_branch(self):
        before = self.target_status(self.target)
        with mock.patch.object(cli, "agent_server_command", lambda kind: "/usr/bin/vibe-acp"):
            status, err = self.run_cli(["create", "vibe", "x", "--project", str(self.target)])
        self.assertEqual(status, 1)
        self.assertIn("not on the allow-list", err)
        self.assertFalse((self.console / ".acp-orchestrator").exists())
        self.assertEqual(self.target_status(self.target), before)

    def test_projects_add_and_list_round_trip_through_the_command_line(self):
        status, _err = self.run_cli(["projects", "add", str(self.target)])
        self.assertEqual(status, 0)
        self.assertEqual(projects.load(self.console), [str(self.target)])
        status, _err = self.run_cli(["projects", "remove", str(self.target)])
        self.assertEqual(status, 0)
        self.assertEqual(projects.load(self.console), [])


class ProfileOverrideTests(Fixture):
    def test_with_no_override_every_role_reads_the_console_profile(self):
        profile, source = projects.role_profile(self.console, self.target, "tester")
        self.assertEqual((profile, source), (self.console / "agents" / "tester.md", "console"))

    def test_a_project_profile_replaces_only_its_own_role(self):
        (self.target / "agents").mkdir()
        (self.target / "agents" / "tester.md").write_text("project tester\n", encoding="utf-8")
        tester, tester_source = projects.role_profile(self.console, self.target, "tester")
        developer, developer_source = projects.role_profile(self.console, self.target, "developer")
        self.assertEqual((tester_source, tester.name), ("project", "tester.md"))
        self.assertEqual((developer_source, developer), ("console", self.console / "agents" / "developer.md"))

    def test_the_state_of_a_project_lives_under_the_store_never_in_the_target(self):
        store = self.console / ".acp-orchestrator"
        state = projects.state_directory(store, self.target)
        self.assertTrue(str(state).startswith(str(store)))
        self.assertFalse(str(state).startswith(str(self.target)))


class VersionFileTests(Fixture):
    """`R-OG-24.5`: a target delivers the version its VERSION file names, or stops before a merge."""

    def test_a_vx_y_z_file_names_the_release(self):
        (self.target / "VERSION").write_text("v2.7.0\n", encoding="utf-8")
        self.assertEqual(projects.read_version(self.target), "v2.7.0")

    def test_a_bare_x_y_z_file_is_accepted(self):
        (self.target / "VERSION").write_text("3.1.4", encoding="utf-8")
        self.assertEqual(projects.read_version(self.target), "v3.1.4")

    def test_latest_or_a_missing_file_stops_naming_the_file(self):
        (self.target / "VERSION").write_text("latest\n", encoding="utf-8")
        with self.assertRaisesRegex(WorkflowError, "VERSION"):
            projects.read_version(self.target)
        (self.target / "VERSION").unlink()
        with self.assertRaisesRegex(WorkflowError, "VERSION"):
            projects.read_version(self.target)


class ConsolePathDenialTests(Fixture):
    """`R-OG-24.8`: a merge whose diff names a console path is refused before it runs."""

    def test_a_sub_branch_that_changes_a_console_path_is_refused_before_the_merge(self):
        base = git(self.target, "rev-parse", "--abbrev-ref", "HEAD").strip()
        git(self.target, "checkout", "-q", "-b", "task/run/T1")
        (self.target / "AGENTS.md").write_text("changed by a developer\n", encoding="utf-8")
        (self.target / "agents").mkdir()
        (self.target / "agents" / "x.md").write_text("planted\n", encoding="utf-8")
        git(self.target, "add", "-A")
        git(self.target, "commit", "-q", "-m", "planted")
        git(self.target, "checkout", "-q", base)
        denied = implementation._denied_in_diff(self.target, base, "task/run/T1")
        self.assertEqual(denied, ["AGENTS.md", "agents/x.md"])
        self.assertEqual(git(self.target, "rev-parse", "--abbrev-ref", "HEAD").strip(), base)

    def test_a_console_path_in_the_list_is_matched_by_prefix_only(self):
        self.assertEqual(projects.load(self.console), [])
        from orchestration import parallel
        self.assertEqual(parallel.denied_paths(["docs/tasks/a.md", ".github/workflows/acp.yml"]),
                         [".github/workflows/acp.yml"])


if __name__ == "__main__":
    unittest.main()
