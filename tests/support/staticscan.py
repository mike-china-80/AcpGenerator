"""AST-based static scans, plus the fixtures their meta-tests need.

Every helper reads a source file with :mod:`ast`; no helper greps text, so a
module docstring that merely *mentions* ``signal``, ``socket``, ``ruamel`` or
``shell=True`` never produces a finding. The meta-test fixtures exist to prove
exactly that: ``docstring_only.py`` mentions everything and must yield zero
findings, ``real_import.py`` imports and calls for real and must yield at least
one.

Standard library only: this module is imported by tests and must not depend on a
third-party package.
"""

import ast
import sys
from pathlib import Path
from typing import NamedTuple

RELATIVE_PREFIX = "."
EXTRA_STDLIB = frozenset({"fcntl", "msvcrt", "termios", "pwd", "grp", "posix", "nt"})

DOCSTRING_FIXTURE = '''"""Fixture: a module that only *mentions* dangerous names.

signal, socketserver, http.server, ssl, urllib.request, webbrowser, socket,
ruamel.yaml, oracledb, pickle, and the text shell=True, os.system, os.popen,
eval( and exec( all appear in this docstring and nowhere else.
"""

MENTIONED = "signal socket ruamel.yaml oracledb pickle shell=True os.kill"
'''

REAL_IMPORT_FIXTURE = '''"""Fixture: a module that imports and calls for real."""

import os
import pickle
import signal
import socket
import subprocess

from ruamel.yaml import YAML


def kill(pid):
    os.kill(pid, signal.SIGTERM)


def spawn(command):
    os.system(command)
    os.popen(command)
    subprocess.run(command, shell=True)
    return eval("1"), exec("pass")


def dump(value):
    return pickle.dumps(value), socket.gethostname(), YAML
'''


class Finding(NamedTuple):
    """One scan hit: a repo-relative path, a line number and a description."""

    path: str
    line: int
    description: str

    def __str__(self):
        return f"{self.path}:{self.line}: {self.description}"


def parse(path):
    """Parse one source file into an AST (the only way any helper reads a file)."""

    return ast.parse(Path(path).read_text(encoding="utf-8"), filename=str(path))


def python_files(root):
    """Every ``*.py`` file under ``root``, sorted for determinism."""

    return sorted(path for path in Path(root).rglob("*.py") if path.is_file())


def repo_path(path, root):
    """Return ``path`` relative to ``root`` with forward slashes."""

    return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()


def imported_modules(path):
    """Top-level names imported by ``Import``/``ImportFrom`` nodes.

    A relative import keeps a leading dot: ``from . import x`` yields ``"."`` and
    ``from .yaml_io import x`` yields ``".yaml_io"``, so a caller can tell the
    package's own modules from third-party ones.
    """

    names = set()
    for node in ast.walk(parse(path)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                names.add(RELATIVE_PREFIX + (node.module or ""))
            elif node.module:
                names.add(node.module.split(".")[0])
    return names


def absolute_modules(path):
    """The non-relative top-level names imported by ``path``."""

    return {name for name in imported_modules(path) if not name.startswith(RELATIVE_PREFIX)}


def third_party_modules(path, stdlib=None):
    """The imported top-level names that are neither stdlib nor relative."""

    known = set(sys.stdlib_module_names) | EXTRA_STDLIB if stdlib is None else set(stdlib)
    return {name for name in absolute_modules(path) if name not in known}


def is_stdlib(name, stdlib=None):
    """True when ``name`` is a standard-library module (platform-guarded included)."""

    known = set(sys.stdlib_module_names) | EXTRA_STDLIB if stdlib is None else set(stdlib)
    return name in known


def from_imports(tree):
    """The ``(module, name)`` pairs bound by ``from module import name``."""

    pairs = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for alias in node.names:
                pairs.add((node.module, alias.name))
    return pairs


def _matches_call(function, target, pairs):
    """True when a call target denotes the dotted ``target`` name."""

    if len(target) == 1:
        return (isinstance(function, ast.Name) and function.id == target[0]) or (
            isinstance(function, ast.Attribute)
            and function.attr == target[0]
            and isinstance(function.value, ast.Name)
            and function.value.id == "builtins"
        )
    if len(target) == 2:
        if (
            isinstance(function, ast.Attribute)
            and function.attr == target[1]
            and isinstance(function.value, ast.Name)
            and function.value.id == target[0]
        ):
            return True
        return isinstance(function, ast.Name) and function.id == target[1] and (
            (target[0], target[1]) in pairs
        )
    return False


def _shell_true_calls(tree):
    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for keyword in node.keywords:
                value = keyword.value
                if (
                    keyword.arg == "shell"
                    and isinstance(value, ast.Constant)
                    and value.value is True
                ):
                    findings.append((node.lineno, "shell=True"))
    return findings


def _pickle_references(tree):
    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] == "pickle":
                    findings.append((node.lineno, "import pickle"))
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] == "pickle" and not node.level:
                findings.append((node.lineno, "from pickle import"))
        elif (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "pickle"
        ):
            findings.append((node.lineno, "pickle attribute"))
    return findings


CALL_FAMILIES = ("shell", "pickle", "os.kill", "os.system", "os.popen", "eval", "exec")


def calls(path, name):
    """Return the findings for one call family in ``path``.

    ``name`` is one of ``shell`` (a ``shell=True`` keyword), ``pickle`` (an
    import or attribute reference), ``os.kill``, ``os.system``, ``os.popen``,
    ``eval`` or ``exec``.
    """

    tree = parse(path)
    label = str(name)
    rel = str(path)
    if label == "shell":
        hits = _shell_true_calls(tree)
    elif label == "pickle":
        hits = _pickle_references(tree)
    else:
        target = label.split(".")
        pairs = from_imports(tree)
        hits = [
            (node.lineno, f"call {label}")
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and _matches_call(node.func, target, pairs)
        ]
    return [Finding(rel, line, description) for line, description in sorted(hits)]


def calls_os_kill(path):
    """Return the ``os.kill`` call sites in ``path``."""

    return calls(path, "os.kill")


def modules_importing(root, names):
    """Return the set of repo-relative paths importing any of ``names``."""

    wanted = set(names)
    found = set()
    for path in python_files(root):
        if absolute_modules(path) & wanted:
            found.add(repo_path(path, root))
    return found


def modules_calling(root, names):
    """Return the set of repo-relative paths making any of the ``names`` calls."""

    found = set()
    for path in python_files(root):
        if any(calls(path, name) for name in names):
            found.add(repo_path(path, root))
    return found


def modules_importing_or_calling(root, imported=(), called=()):
    """Return the union of :func:`modules_importing` and :func:`modules_calling`."""

    return modules_importing(root, imported) | modules_calling(root, called)


def module_references(root, names):
    """Return repo-relative paths whose import graph mentions any of ``names``."""

    wanted = set(names)
    found = set()
    for path in python_files(root):
        names_here = imported_modules(path)
        if any(
            name in wanted or (name.startswith(RELATIVE_PREFIX) and name[1:] in wanted)
            for name in names_here
        ):
            found.add(repo_path(path, root))
    return found


class BoundaryFinding(NamedTuple):
    """One reader-boundary hit: a repo-relative path, a line and the clause."""

    path: str
    line: int
    clause: str

    def __str__(self):
        return f"{self.path}:{self.line}: {self.clause}"


RECOVERY_NAMES = ("recover", "recover_hot_journal")
LOCK_NAMES = ("try_run_lock", "flock", "lockf", "locking")
LOCK_MODULES = ("fcntl", "msvcrt")
READ_WRITE_FRAGMENTS = ("mode=rw", "rwc")
CONNECTION_ROOT_NAMES = ("db", "conn", "connection")
CONNECTION_ATTRIBUTES = (
    "isolation_level",
    "row_factory",
    "text_factory",
    "in_transaction",
    "autocommit",
    "execute",
    "executemany",
    "executescript",
    "commit",
    "rollback",
    "cursor",
)

READER_VIOLATION_FIXTURES = {
    "recover": '''def planted(store):
    """Planted: a reader that recovers the store."""

    return store.recover()
''',
    "run-lock": '''from . import record


def planted(root, run_id):
    """Planted: a reader that takes the run lock."""

    return record.try_run_lock(root, run_id)
''',
    "mode=rw": '''def planted(path):
    """Planted: a reader that opens the database read-write."""

    return str(path) + "?mode=rw"
''',
    "connection-write": '''def planted(connection):
    """Planted: a reader that assigns to a connection attribute."""

    connection.isolation_level = None
''',
}

READER_DOCSTRING_FIXTURE = '''"""Fixture: a reader that only *mentions* the four boundary clauses.

store.recover() and recover_hot_journal(store), record.try_run_lock(root, run_id)
and fcntl.flock(handle, fcntl.LOCK_EX), sqlite3.connect("file:state.sqlite3?mode=rw")
and connection.isolation_level = None all appear in this docstring and nowhere
else, so a scan that finds anything here is a text grep in disguise.
"""
'''


def _docstring_values(tree):
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            text = ast.get_docstring(node, clean=False)
            if text:
                found.add(text)
    return found


def _call_names(function):
    if isinstance(function, ast.Name):
        return [function.id]
    if isinstance(function, ast.Attribute):
        return [function.attr]
    return []


def _assigned_attributes(node):
    if isinstance(node, ast.Assign):
        targets = node.targets
    else:
        targets = [node.target]
    return [target for target in targets if isinstance(target, ast.Attribute)]


def _attribute_root(attribute):
    value = attribute.value
    while isinstance(value, ast.Attribute):
        value = value.value
    return value.id if isinstance(value, ast.Name) else ""


def _import_roots(node):
    if isinstance(node, ast.Import):
        return [alias.name.split(".")[0] for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.module and not node.level:
        return [node.module.split(".")[0]]
    return []


def reader_boundary_findings(path):
    """The four reader-boundary clauses of ``G52``, decided from the AST.

    A reader module must not recover the store, take the run lock, open the
    database read-write or assign to a connection attribute. Each clause is an
    equality against the empty set over the syntax tree, never a grep: a
    docstring that merely names one of them yields no finding
    (:data:`READER_DOCSTRING_FIXTURE`), and each planted violation yields one
    (:data:`READER_VIOLATION_FIXTURES`).
    """

    tree = parse(path)
    docstrings = _docstring_values(tree)
    found = {}

    def record(line, clause):
        found.setdefault((line, clause), clause)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for name in _call_names(node.func):
                if name in RECOVERY_NAMES:
                    record(node.lineno, "recover")
                elif name in LOCK_NAMES:
                    record(node.lineno, "run-lock")
        if isinstance(node, ast.Attribute) and node.attr in RECOVERY_NAMES:
            record(node.lineno, "recover")
        for module in _import_roots(node):
            if module in RECOVERY_NAMES:
                record(node.lineno, "recover")
            elif module in LOCK_MODULES:
                record(node.lineno, "run-lock")
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node.value not in docstrings:
                lowered = node.value.lower()
                for fragment in READ_WRITE_FRAGMENTS:
                    if fragment in lowered:
                        record(node.lineno, "mode=rw")
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            for attribute in _assigned_attributes(node):
                if (
                    attribute.attr in CONNECTION_ATTRIBUTES
                    or _attribute_root(attribute) in CONNECTION_ROOT_NAMES
                ):
                    record(node.lineno, "connection-write")

    return [
        BoundaryFinding(str(path), line, clause)
        for (line, clause) in sorted(found)
    ]


def fixture_modules(directory):
    """Write the two meta-test fixtures into ``directory`` and return their paths.

    ``docstring_only.py`` mentions every scanned name in a docstring and must
    yield zero findings; ``real_import.py`` imports and calls for real and must
    yield at least one.
    """

    base = Path(directory)
    base.mkdir(parents=True, exist_ok=True)
    docstring_module = base / "docstring_only.py"
    real_module = base / "real_import.py"
    docstring_module.write_text(DOCSTRING_FIXTURE, encoding="utf-8")
    real_module.write_text(REAL_IMPORT_FIXTURE, encoding="utf-8")
    return docstring_module, real_module
