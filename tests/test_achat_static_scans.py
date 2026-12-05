"""The ``achat`` AST scans: set equality, never a text grep (G7, G33, G52).

Four families, each an equality against the empty set:

- no network import and no process-signalling import anywhere under ``achat``;
- no third-party import at all, because the package ships with the standard
  library only;
- no reader module - ``views``, ``monitor``, ``mcp``, ``gui`` - imports
  ``sqlite3``, calls ``recover``, takes the run lock, opens ``mode=rw`` or names
  a write statement, which is the shape ``status_lines(recover=True)`` had in the
  precedent and the defect this task copies proof against;
- and the meta-test fixtures, so a docstring that merely *mentions* ``socket``
  or ``os.kill`` never produces a finding.
"""

import ast
from pathlib import Path
import tempfile
import unittest

import support.staticscan as staticscan

REPO_ROOT = Path(__file__).resolve().parent.parent
ACHAT_ROOT = REPO_ROOT / "achat"

NETWORK_MODULES = ("socket", "socketserver", "http", "ssl", "urllib", "webbrowser")
PROCESS_MODULES = ("signal", "subprocess")
PROCESS_CALLS = ("os.kill", "os.system", "os.popen")
READER_MODULES = (
    "achat/monitoring/views.py",
    "achat/monitoring/monitor.py",
    "achat/monitoring/mcp.py",
    "achat/monitoring/gui.py",
)
READER_BANNED_CALLS = ("recover", "recover_hot_journal", "try_run_lock", "commit", "executescript")
READER_BANNED_NAMES = ("recover", "recover_hot_journal", "mode=rw", "rwc")
WRITE_STATEMENTS = ("insert ", "update ", "delete from", "create table", "drop table", "alter table")


def _files():
    return staticscan.python_files(ACHAT_ROOT)


def _relative(path):
    return staticscan.repo_path(path, REPO_ROOT)


def _reader_paths():
    return [REPO_ROOT / relative for relative in READER_MODULES if (REPO_ROOT / relative).exists()]


def _docstrings(tree):
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            text = ast.get_docstring(node, clean=False)
            if text:
                found.add(text)
    return found


def _string_constants(path):
    """Every string literal of a module except its docstrings."""

    tree = staticscan.parse(path)
    docstrings = _docstrings(tree)
    return {
        node.value.lower()
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value not in docstrings
    }


def _names(tree):
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            found.add(node.id)
        elif isinstance(node, ast.Attribute):
            found.add(node.attr)
    return found


class NetworkAndProcessTests(unittest.TestCase):
    def test_achat_imports_no_network_module(self):
        found = staticscan.modules_importing(ACHAT_ROOT, NETWORK_MODULES)
        self.assertEqual(set(found), set())

    def test_achat_imports_no_process_signalling_module(self):
        found = staticscan.modules_importing(ACHAT_ROOT, PROCESS_MODULES)
        self.assertEqual(set(found), set())
        for name in PROCESS_CALLS:
            with self.subTest(call=name):
                self.assertEqual(
                    set(staticscan.modules_calling(ACHAT_ROOT, (name,))),
                    set(),
                )

    def test_docstring_mentions_are_not_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            docstring_module, real_module = staticscan.fixture_modules(directory)
            self.assertEqual(
                staticscan.absolute_modules(docstring_module) & set(NETWORK_MODULES + PROCESS_MODULES),
                set(),
            )
            self.assertTrue(
                staticscan.absolute_modules(real_module) & set(NETWORK_MODULES + PROCESS_MODULES)
            )


class ThirdPartyTests(unittest.TestCase):
    def test_achat_imports_the_standard_library_only(self):
        for path in _files():
            with self.subTest(path=_relative(path)):
                self.assertEqual(
                    staticscan.third_party_modules(path),
                    set(),
                    "achat must not depend on a third-party package",
                )

    def test_achat_imports_neither_acpgen_nor_another_achat_package_by_name(self):
        for path in _files():
            with self.subTest(path=_relative(path)):
                self.assertNotIn("acpgen", staticscan.absolute_modules(path))

    def test_docstring_mentions_are_not_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            docstring_module, real_module = staticscan.fixture_modules(directory)
            self.assertEqual(staticscan.third_party_modules(docstring_module), set())
            self.assertIn("ruamel", staticscan.third_party_modules(real_module))


class ReaderBoundaryTests(unittest.TestCase):
    def test_reader_modules_exist_and_are_scanned(self):
        self.assertTrue(_reader_paths(), "the reader modules must be present to be scanned")

    def test_no_reader_module_imports_sqlite3(self):
        for path in _reader_paths():
            with self.subTest(path=_relative(path)):
                self.assertNotIn("sqlite3", staticscan.absolute_modules(path))

    def test_no_reader_module_calls_recovery_lock_or_a_write(self):
        for path in _reader_paths():
            tree = staticscan.parse(path)
            with self.subTest(path=_relative(path)):
                for name in READER_BANNED_CALLS:
                    self.assertEqual(
                        staticscan.calls(path, name),
                        [],
                        f"{_relative(path)} must not call {name}",
                    )
                self.assertFalse(
                    {name for name in _names(tree) if name in ("recover", "recover_hot_journal")},
                    "a reader never recovers the store",
                )

    def test_no_reader_module_names_a_write_statement(self):
        for path in _reader_paths():
            with self.subTest(path=_relative(path)):
                constants = _string_constants(path)
                for statement in WRITE_STATEMENTS:
                    offenders = {text for text in constants if statement in text}
                    self.assertEqual(offenders, set(), f"{_relative(path)} names {statement.strip()}")
                for banned in READER_BANNED_NAMES:
                    self.assertNotIn(banned, constants)

    def test_redaction_literal_lives_in_one_module(self):
        offenders = set()
        for path in _files():
            if _relative(path) == "achat/monitoring/redact.py":
                continue
            if "***redacted***" in _string_constants(path):
                offenders.add(_relative(path))
        self.assertEqual(offenders, set(), "REDACTED exists nowhere but redact.py")

    def test_only_one_module_imports_argparse(self):
        found = staticscan.modules_importing(ACHAT_ROOT, ("argparse",))
        self.assertEqual(set(found), {"cli.py"})


if __name__ == "__main__":
    unittest.main()
