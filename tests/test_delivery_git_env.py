"""R-OG-85.1: the Windows delivery git child's environment, and a real push.

Red on the v2.9.7 ``git_environment`` (which never passed ``USERPROFILE``,
``TEMP`` or ``TMP``): the first class fails on the missing keys; the real-git
class fails only on a Windows host with Git Credential Manager and the network
on, where the v2.9.7 child printed ``system-commandline-sentinel-files``.
"""

import os
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from orchestration import delivery

SENTINEL = "system-commandline-sentinel-files"
PLANTED = {
    "PATH": "C:\\Tools",
    "USERPROFILE": "C:\\Users\\synthetic",
    "TEMP": "C:\\Users\\synthetic\\Temp",
    "TMP": "C:\\Users\\synthetic\\Temp",
    "LOCALAPPDATA": "C:\\Users\\synthetic\\Local",
    "APPDATA": "C:\\Users\\synthetic\\Roaming",
    "ProgramData": "C:\\ProgramData",
    "GITHUB_TOKEN": "ghp-planted-secret",
    "GIT_ASKPASS": "planted-askpass",
}


class WindowsChildEnvironmentTests(unittest.TestCase):
    def windows(self, source):
        with mock.patch.object(os, "name", "nt"):
            return delivery.git_environment(source)

    def test_the_windows_child_gets_profile_and_temporary_folders_only(self):
        environment = self.windows(PLANTED)
        self.assertEqual(delivery.GIT_WINDOWS_ENV_KEYS, ("USERPROFILE", "TEMP", "TMP"))
        for name in delivery.GIT_WINDOWS_ENV_KEYS:
            self.assertEqual(environment[name], PLANTED[name], name)
        for name in ("LOCALAPPDATA", "APPDATA", "ProgramData", "GITHUB_TOKEN", "GIT_ASKPASS"):
            self.assertNotIn(name, environment)
        allowed = set(delivery.LAUNCH_ENV_KEYS) | set(delivery.GIT_WINDOWS_ENV_KEYS) | {"GIT_TERMINAL_PROMPT", "HOME"}
        self.assertLessEqual(set(environment), allowed)
        self.assertEqual(environment["GIT_TERMINAL_PROMPT"], "0")
        for value in environment.values():
            self.assertNotIn("planted", value)

    def test_unset_windows_variables_are_not_invented(self):
        environment = self.windows({"PATH": "C:\\Tools"})
        for name in delivery.GIT_WINDOWS_ENV_KEYS:
            self.assertNotIn(name, environment)

    def test_a_posix_child_never_receives_the_windows_variables(self):
        with mock.patch.object(os, "name", "posix"):
            environment = delivery.git_environment(PLANTED)
        for name in delivery.GIT_WINDOWS_ENV_KEYS:
            self.assertNotIn(name, environment)

    def test_the_bridge_allowlist_stays_closed(self):
        from orchestration import bridge

        self.assertEqual(bridge.LAUNCH_ENV_KEYS, ("PATH", "SYSTEMROOT", "PYTHONPATH", "HOME", "LANG"))


class RealGitTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="git-env-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.origin = self.root / "origin.git"
        self.work = self.root / "work"
        delivery.default_git(self.root, "init", "--bare", "-b", "main", str(self.origin))
        delivery.default_git(self.root, "clone", str(self.origin), str(self.work))
        for key, value in (("user.name", "Test"), ("user.email", "t@example.invalid"),
                           ("commit.gpgsign", "false")):
            delivery.default_git(self.work, "config", key, value)
        (self.work / "a.txt").write_text("a", encoding="utf-8")
        delivery.default_git(self.work, "add", "a.txt")
        delivery.default_git(self.work, "checkout", "-b", "main")
        delivery.default_git(self.work, "commit", "-m", "a")

    def test_a_real_dry_run_push_to_a_local_bare_repository_succeeds_without_the_sentinel(self):
        # Runs the child exactly as delivery does: git_environment(), no shell.
        result = delivery.default_git(self.work, "push", "--dry-run", "origin", "main", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)

    def test_a_real_ls_remote_of_origin_never_prints_the_sentinel(self):
        try:
            socket.create_connection(("github.com", 443), timeout=3).close()
        except OSError:
            self.skipTest("network is off: the real `git ls-remote` of github.com was not run")
        git = shutil.which("git")
        top = Path(__file__).resolve().parents[1]
        url = subprocess.run([git, "-C", str(top), "remote", "get-url", "origin"], capture_output=True,
                             text=True).stdout.strip()
        if not url.startswith("https://"):
            self.skipTest("origin of this checkout is not an https remote: not run")
        result = subprocess.run([git, "-C", str(top), "ls-remote", "origin", "HEAD"], capture_output=True,
                                text=True, env=delivery.git_environment(), stdin=subprocess.DEVNULL,
                                timeout=60)
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)
        # The measured defect was a *push* (credential helper): a dry run reaches the
        # remote's authentication and writes nothing.
        result = subprocess.run([git, "-C", str(top), "push", "--dry-run", "origin", "HEAD"],
                                capture_output=True, text=True, env=delivery.git_environment(),
                                stdin=subprocess.DEVNULL, timeout=60)
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
