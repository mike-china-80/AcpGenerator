"""Delivery ships the local task branch, never a stale ``origin`` copy of it.

The defect this pins: a run committed on its task branch without pushing,
``deliver`` merged the older ``origin/<branch>``, reported success and tagged a
release that did not carry the work. Real ``git`` in a temporary directory: a
bare ``origin`` on the local disk, no network and no credential.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

from orchestration import delivery

TASK = "task/stale"


class StaleRemoteBranchTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="deliver-stale-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.origin = self.root / "origin.git"
        self.work = self.root / "work"
        delivery.default_git(self.root, "init", "--bare", "-b", "trunk", str(self.origin))
        delivery.default_git(self.root, "clone", str(self.origin), str(self.work))
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid"),
                           ("commit.gpgsign", "false"), ("tag.gpgsign", "false")):
            self.git("config", key, value)
        self.git("checkout", "-b", "trunk")
        self.commit("base")
        self.git("push", "origin", "trunk")
        self.git("checkout", "-b", TASK)
        self.commit("pushed")
        self.git("push", "origin", TASK)
        self.commit("never-pushed")

    def git(self, *args):
        return delivery.default_git(self.work, *args).stdout.strip()

    def commit(self, name):
        (self.work / name).write_text(name, encoding="utf-8")
        self.git("add", name)
        self.git("commit", "-m", name)

    def deliver(self):
        return delivery.deliver(self.work, branch="trunk", release="v9.9.9", log=lambda _: None)

    def test_the_unpushed_commit_is_delivered_published_and_released(self):
        tip = self.git("rev-parse", TASK)
        merged = self.deliver()
        for ref in ("trunk", TASK, "refs/tags/v9.9.9"):
            with self.subTest(ref=ref):
                delivery.default_git(self.origin, "merge-base", "--is-ancestor", tip, ref)
        self.assertEqual(self.git("rev-parse", "v9.9.9^{commit}"), merged)

    def test_a_diverged_remote_branch_stops_before_anything_is_published(self):
        other = self.root / "other"
        delivery.default_git(self.root, "clone", "-b", TASK, str(self.origin), str(other))
        delivery.default_git(other, "-c", "user.name=Other", "-c", "user.email=o@example.invalid",
                             "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "theirs")
        delivery.default_git(other, "push", "origin", TASK)
        before = delivery.default_git(self.origin, "rev-parse", "trunk").stdout
        with self.assertRaises(delivery.DeliveryError):
            self.deliver()
        self.assertEqual(delivery.default_git(self.origin, "rev-parse", "trunk").stdout, before)
        self.assertEqual(self.git("tag", "--list"), "")


if __name__ == "__main__":
    unittest.main()
