"""`R-OG-98.1`: the run's decisions file never blocks the delivery."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from orchestration import delivery

RUN = {"id": "0123456789ab"}
NAME = "docs/tasks/run-0123456789ab-decisions.md"


class DecisionsCommitTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                              capture_output=True, text=True).stdout

    def test_only_the_decisions_file_is_committed(self):
        with tempfile.TemporaryDirectory() as directory:
            self.repo = Path(directory)
            self.git("init", "-q", "-b", "task/x")
            self.git("config", "user.name", "t")
            self.git("config", "user.email", "t@invalid")
            (self.repo / "docs" / "tasks").mkdir(parents=True)
            (self.repo / NAME).write_text("one\n", encoding="utf-8")
            self.git("add", "-A")
            self.git("commit", "-q", "-m", "start")
            (self.repo / NAME).write_text("one\ntwo\n", encoding="utf-8")
            (self.repo / "other.txt").write_text("left\n", encoding="utf-8")
            delivery.record_decisions(self.repo, RUN, log=lambda _text: None)
            self.assertEqual(self.git("status", "--porcelain").split(), ["??", "other.txt"])
            self.assertEqual(self.git("show", "--name-only", "--format=", "HEAD").split(), [NAME])
