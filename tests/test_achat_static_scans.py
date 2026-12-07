"""The ``achat`` AST scans: set equality, never a text grep (G7, G33, G52).

Four families, each an equality against the empty set:

- no network import and no process-signalling import anywhere under ``achat``;
- no third-party import at all, because the package ships with the standard
  library only;
- no reader module - ``views``, ``monitor``, ``mcp``, ``gui`` - imports
  ``sqlite3``, names a write statement or a read-write open, and no reader
  violates one of the four boundary clauses: it never recovers the store, takes
  the run lock, opens ``mode=rw``, or assigns to a connection attribute. That is
  the shape ``status_lines(recover=True)`` had in the precedent and the defect
  this task copies proof against;
- and the meta-test fixtures, so a docstring that merely *mentions* ``socket``
  or ``os.kill`` never produces a finding, and a planted violation of each
  boundary clause always does.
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
NON_READER_MODULES = (
    "achat/monitoring/__init__.py",
    "achat/monitoring/record.py",
    "achat/monitoring/redact.py",
    "achat/monitoring/state.py",
    "achat/monitoring/tokens.py",
    "achat/monitoring/transcripts.py",
)
WRITE_STATEMENTS = ("insert ", "update ", "delete from", "create table", "drop table", "alter table")
WRITE_NAMES = ("mode=rw", "mode=rwc", "rwc")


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

    def test_no_reader_module_violates_a_boundary_clause(self):
        for path in _reader_paths():
            with self.subTest(path=_relative(path)):
                self.assertEqual(
                    staticscan.reader_boundary_findings(path),
                    [],
                    "a reader never recovers, locks, opens read-write or writes",
                )

    def test_the_scan_detects_each_planted_violation(self):
        """A planted violation per clause: a scan that cannot fail proves nothing (G52)."""

        with tempfile.TemporaryDirectory() as directory:
            for name, source in staticscan.READER_VIOLATION_FIXTURES.items():
                path = Path(directory) / f"{name.replace('=', '_')}.py"
                path.write_text(source, encoding="utf-8")
                with self.subTest(fixture=name):
                    found = {finding.clause for finding in staticscan.reader_boundary_findings(path)}
                    self.assertEqual(
                        found,
                        set(staticscan.READER_FIXTURE_CLAUSES[name]),
                        "each clause must be decidable alone",
                    )

    def test_every_monitoring_module_is_a_scanned_reader_or_a_named_non_reader(self):
        """A fifth reader module must fail this row rather than escape the scan."""

        present = {
            _relative(path) for path in staticscan.python_files(REPO_ROOT / "achat" / "monitoring")
        }
        self.assertEqual(present, set(READER_MODULES) | set(NON_READER_MODULES))

    def test_a_docstring_mention_is_not_a_reader_finding(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "docstring_only.py"
            path.write_text(staticscan.READER_DOCSTRING_FIXTURE, encoding="utf-8")
            self.assertEqual(staticscan.reader_boundary_findings(path), [])

    def test_no_reader_module_names_a_write_statement(self):
        for path in _reader_paths():
            with self.subTest(path=_relative(path)):
                constants = _string_constants(path)
                for statement in WRITE_STATEMENTS:
                    offenders = {text for text in constants if statement in text}
                    self.assertEqual(offenders, set(), f"{_relative(path)} names {statement.strip()}")
                for banned in WRITE_NAMES:
                    offenders = {text for text in constants if banned in text}
                    self.assertEqual(offenders, set(), f"{_relative(path)} names {banned}")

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
