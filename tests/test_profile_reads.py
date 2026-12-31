"""`R-OG-24.4`: a read-only step may read the console's role profiles, and nothing else."""

import unittest
from pathlib import Path

from orchestration.backends import profile_read_option

CONSOLE = Path(__file__).resolve().parents[1]
OPTIONS = [{"optionId": "allow_once", "kind": "allow_once"}, {"optionId": "reject_once", "kind": "reject_once"}]


def request(path, kind="read"):
    return {"toolCall": {"kind": kind, "locations": [{"path": str(path)}], "rawInput": {"filePath": str(path)}},
            "options": OPTIONS}


class ProfileReadTests(unittest.TestCase):
    def test_the_console_profiles_are_readable(self):
        for path in (CONSOLE / "AGENTS.md", CONSOLE / "agents" / "tester.md"):
            self.assertEqual(profile_read_option(request(path)), "allow_once")

    def test_everything_else_is_refused(self):
        refused = (
            request(CONSOLE / "README.md"),
            request(CONSOLE / "agents" / ".." / "CLAUDE.md"),
            request(CONSOLE / "agents" / "tester.md", kind="execute"),
            request(CONSOLE / "agents" / "tester.md", kind="edit"),
            request("agents/tester.md"),
            {"toolCall": {"kind": "read"}, "options": OPTIONS},
        )
        for params in refused:
            self.assertIsNone(profile_read_option(params))
