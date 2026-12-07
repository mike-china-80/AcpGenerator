"""Layer boundaries inside ``achat``: one writer, one CLI, no cross-package import.

The decidable statements this module proves:

- ``achat/__init__.py`` holds one version literal and two constants, and imports
  nothing, so importing the package can never pull a driver or a UI in;
- exactly one module opens a read-write connection (``monitoring/record.py``)
  and exactly two may know ``sqlite3`` at all (``record`` and ``state``);
- the CLI surface is the eleven subcommands that carry the twelve verbs, and
  ``cli.COMMANDS`` matches the parser exactly;
- ``tkinter`` is never imported at module level, and only the GUI module names
  it at all.
"""

import ast
from pathlib import Path
import unittest

import support.staticscan as staticscan

from achat import cli

REPO_ROOT = Path(__file__).resolve().parent.parent
ACHAT_ROOT = REPO_ROOT / "achat"
SQLITE3_MODULES = {"monitoring/record.py", "monitoring/state.py"}
TKINTER_MODULES = {"monitoring/gui.py"}
EXPECTED_VERBS = (
    "issue-token",
    "mcp",
    "monitor",
    "resume",
    "retry",
    "rotate-transcripts",
    "runs",
    "show",
    "status",
    "stop",
    "transcript",
)


def python_files():
    return staticscan.python_files(ACHAT_ROOT)


def relative(path):
    return staticscan.repo_path(path, REPO_ROOT)


def inner(path):
    return relative(path)[len("achat/") :]


class PackageImportTests(unittest.TestCase):
    def test_init_module_declares_literals_and_imports_nothing(self):
        tree = staticscan.parse(ACHAT_ROOT / "__init__.py")
        self.assertFalse(
            [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))],
            "achat/__init__.py must import nothing",
        )
        assigned = {
            node.targets[0].id
            for node in tree.body
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
        }
        self.assertEqual(assigned, {"__version__", "LOGGER_NAME"})


class WriterBoundaryTests(unittest.TestCase):
    def test_only_record_and_state_know_sqlite3(self):
        found = staticscan.modules_importing(ACHAT_ROOT, ("sqlite3",))
        self.assertEqual(set(found), SQLITE3_MODULES)

    def test_only_record_opens_a_store(self):
        for path in python_files():
            name = inner(path)
            if name in ("cli.py", "monitoring/record.py", "monitoring/mcp.py", "monitoring/gui.py"):
                continue
            with self.subTest(path=name):
                self.assertNotIn("store_factory", _names(path), "only the writer factory opens a store")

    def test_only_record_recovers(self):
        found = staticscan.modules_calling(ACHAT_ROOT, ("recover_hot_journal",))
        self.assertEqual(set(found), {"monitoring/record.py"})


class SurfaceTests(unittest.TestCase):
    def test_commands_are_the_eleven_subcommands(self):
        self.assertEqual(tuple(sorted(cli.COMMANDS)), EXPECTED_VERBS)
        self.assertEqual(tuple(sorted(cli.VERBS)), EXPECTED_VERBS)

    def test_the_parser_exposes_exactly_those_subcommands(self):
        parser = cli.parser()
        choices = set()
        for action in parser._actions:
            if hasattr(action, "choices") and action.choices:
                choices |= set(action.choices) - {"-h", "--help"}
        self.assertEqual(choices, set(EXPECTED_VERBS))

    def test_tkinter_is_named_only_by_the_gui_module(self):
        found = staticscan.modules_importing(ACHAT_ROOT, ("tkinter",))
        self.assertEqual(set(found), TKINTER_MODULES)

    def test_no_module_imports_tkinter_at_module_level(self):
        for path in python_files():
            tree = staticscan.parse(path)
            top_level = [
                node
                for node in tree.body
                if isinstance(node, (ast.Import, ast.ImportFrom))
            ]
            for node in top_level:
                names = [alias.name for alias in getattr(node, "names", [])]
                module = getattr(node, "module", "") or ""
                with self.subTest(path=inner(path)):
                    self.assertNotIn("tkinter", " ".join(names + [module]))


def _names(path):
    found = set()
    for node in ast.walk(staticscan.parse(path)):
        if isinstance(node, ast.Name):
            found.add(node.id)
        elif isinstance(node, ast.Attribute):
            found.add(node.attr)
    return found


if __name__ == "__main__":
    unittest.main()
