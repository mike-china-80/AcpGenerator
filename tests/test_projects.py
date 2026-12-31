"""Target projects (`R-OG-24`): the allow-list, the refusals, the overrides and the store.

Every check runs offline on scratch git repositories with a bare ``origin``. A
refusal is checked by byte: the console's registry and the target's status are
compared before and after, and the target carries no console path.
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
import support.seed_orchestration as seeder
from orchestration import __main__ as cli
from orchestration import bridge, implementation, projects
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
            remote = self.origin
            if name != "target":
                # Its own origin: two repos pushing to one collide unless their commits are
                # byte-identical, which only happens within the same second.
                remote = self.directory / f"{name}.git"
                git(self.directory, "init", "-q", "--bare", str(remote))
            git(path, "remote", "add", "origin", str(remote))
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


class PreviewAndConfirmTests(Fixture):
    """`R-OG-71.1`: the console echoes the resolved path and adds it only on a
    second, explicit confirmation of that echo."""

    def test_preview_echoes_the_resolved_path_and_writes_nothing(self):
        before = self.registry_bytes()
        echoed = projects.preview(str(self.target))
        self.assertEqual(echoed["path"], str(self.target))
        self.assertTrue(echoed["digest"])
        self.assertEqual(self.registry_bytes(), before)
        self.assertFalse(projects.registry_path(self.console).exists())

    def test_add_confirmed_adds_when_the_digest_matches_the_echo(self):
        echoed = projects.preview(str(self.target))
        added = projects.add_confirmed(self.console, str(self.target), echoed["digest"])
        self.assertEqual(added, str(self.target))
        self.assertEqual(projects.load(self.console), [str(self.target)])

    def test_add_confirmed_refuses_a_digest_that_does_not_match(self):
        before = self.registry_bytes()
        with self.assertRaisesRegex(WorkflowError, "changed since it was echoed"):
            projects.add_confirmed(self.console, str(self.target), "not-the-echoed-digest")
        self.assertEqual(self.registry_bytes(), before)

    def test_a_url_is_refused_before_resolution_not_added(self):
        before = self.registry_bytes()
        with self.assertRaisesRegex(WorkflowError, "Only a local path"):
            projects.preview("https://example.invalid/repo.git")
        with self.assertRaisesRegex(WorkflowError, "Only a local path"):
            projects.add(self.console, "https://example.invalid/repo.git")
        self.assertEqual(self.registry_bytes(), before)


class ConcurrentAdditionTests(Fixture):
    """`R-OG-71.2`: two additions submitted for the same moment lose neither."""

    def two_targets(self):
        return self.make_repo("project-a"), self.make_repo("project-b")

    @staticmethod
    def _delayed(original):
        def slow(console_root):
            data = original(console_root)
            time.sleep(0.05)
            return data
        return slow

    @staticmethod
    @contextlib.contextmanager
    def _unlocked(console_root):
        yield

    def run_concurrently(self, a, b):
        t1 = threading.Thread(target=projects.add, args=(self.console, str(a)))
        t2 = threading.Thread(target=projects.add, args=(self.console, str(b)))
        t1.start()
        t2.start()
        t1.join(timeout=5)
        t2.join(timeout=5)

    def test_without_the_lock_a_near_simultaneous_pair_loses_one(self):
        """Red-first plant (`Lesson 6`): removing the lock reproduces the race."""

        a, b = self.two_targets()
        original_load = projects.load
        with mock.patch.object(projects, "load", self._delayed(original_load)), \
             mock.patch.object(projects, "_locked", self._unlocked):
            self.run_concurrently(a, b)
        entries = projects.load(self.console)
        self.assertNotEqual(sorted(entries), sorted([str(a), str(b)]),
                            "removing the lock was expected to lose one addition")

    def test_with_the_lock_both_near_simultaneous_additions_are_kept(self):
        a, b = self.two_targets()
        original_load = projects.load
        with mock.patch.object(projects, "load", self._delayed(original_load)):
            self.run_concurrently(a, b)
        entries = projects.load(self.console)
        self.assertEqual(sorted(entries), sorted([str(a), str(b)]))
        # The register parses as well-formed after both (`R-OG-71.2`).
        json.loads(projects.registry_path(self.console).read_text(encoding="utf-8"))


class ProjectActionTests(Fixture):
    """`R-OG-71.1`/`R-OG-71.2` through the write service, as the Launch page calls it.

    `root` is the state directory, never the console's own workspace
    (`projects.resolve`'s own root) - `bridge.handle`'s `_workspace` derives the
    workspace from it, the same way the existing `--project` launch path does.
    """

    def setUp(self):
        super().setUp()
        self.state = self.console / ".acp-orchestrator"
        seeder.seed(self.state, runs=1, running=False, questions=False)

    def test_preview_is_unconfirmed_and_writes_nothing(self):
        reply = bridge.handle(self.state, {"action": "project", "verb": "preview",
                                           "path": str(self.target)})
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["preview"]["path"], str(self.target))
        self.assertEqual(projects.load(self.console), [])

    def test_add_without_confirm_is_declined(self):
        echoed = bridge.handle(self.state, {"action": "project", "verb": "preview",
                                            "path": str(self.target)})["preview"]
        reply = bridge.handle(self.state, {
            "action": "project", "verb": "add", "path": str(self.target),
            "digest": echoed["digest"],
        })
        self.assertEqual(reply["code"], bridge.DECLINED, reply)
        self.assertEqual(projects.load(self.console), [])

    def test_add_confirmed_adds_the_previewed_path(self):
        echoed = bridge.handle(self.state, {"action": "project", "verb": "preview",
                                            "path": str(self.target)})["preview"]
        reply = bridge.handle(self.state, {
            "action": "project", "verb": "add", "confirm": True, "path": str(self.target),
            "digest": echoed["digest"],
        })
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["project"], str(self.target))
        self.assertEqual(projects.load(self.console), [str(self.target)])

    def test_a_changed_path_refuses_the_stale_digest(self):
        echoed = bridge.handle(self.state, {"action": "project", "verb": "preview",
                                            "path": str(self.target)})["preview"]
        other = self.make_repo("project-other")
        reply = bridge.handle(self.state, {
            "action": "project", "verb": "add", "confirm": True, "path": str(other),
            "digest": echoed["digest"],
        })
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertEqual(projects.load(self.console), [])

    def test_a_scheme_is_refused_before_the_echo(self):
        reply = bridge.handle(self.state, {"action": "project", "verb": "preview",
                                           "path": "https://example.invalid/repo.git"})
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertIn("URL", reply["reason"])
        self.assertEqual(projects.load(self.console), [])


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


class MissingVersionTests(Fixture):
    """`R-OG-24.5`: a missing VERSION file is created and committed before the delivery."""

    def fake_git(self, tags=""):
        calls = []

        def git(_path, *args, **_options):
            calls.append(args)
            return subprocess.CompletedProcess(args, 0, tags, "")

        return git, calls

    def test_the_version_comes_from_request_branch_tags_or_default(self):
        cases = (
            ("release v2.0.0", "task/v1.1.0", "", "v2.0.0"),
            ("add a mode", "task/v1.1.0", "", "v1.1.0"),
            ("add a mode", "task/abc", "v1.9.0\nv1.10.2\nother\n", "v1.10.3"),
            ("add a mode", "task/abc", "", "v0.1.0"),
        )
        for request, branch, tags, expected in cases:
            with self.subTest(expected):
                (self.target / "VERSION").unlink(missing_ok=True)
                git, calls = self.fake_git(tags)
                self.assertEqual(projects.ensure_version(self.target, request, branch, git), expected)
                self.assertEqual(calls[-1][-2:], ("--", "VERSION"))

    def test_an_existing_file_is_never_rewritten(self):
        (self.target / "VERSION").write_text("latest\n", encoding="utf-8")
        git, calls = self.fake_git()
        with self.assertRaisesRegex(WorkflowError, "VERSION"):
            projects.ensure_version(self.target, "release v2.0.0", "task/x", git)
        self.assertEqual(calls, [])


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
