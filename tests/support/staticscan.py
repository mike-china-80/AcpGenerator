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
READ_MODES = ("r", "rb", "rt")
WRITE_METHODS = ("write_text", "write_bytes", "touch", "mkdir", "unlink", "rmdir")
FILE_WRITE_CALLS = (
    "os.replace",
    "os.rename",
    "os.remove",
    "os.unlink",
    "os.makedirs",
    "shutil.copy",
    "shutil.copyfile",
    "shutil.move",
)
DYNAMIC_CALLS = ("eval", "exec", "__import__", "compile")
DYNAMIC_ACCESSORS = ("getattr", "setattr")
RECOVERY_KEYWORD = "allow_recovery"
WRITE_OPEN_FLAGS = ("O_WRONLY", "O_RDWR", "O_CREAT", "O_APPEND", "O_TRUNC")
ALL_CLAUSES = (
    "recover",
    "run-lock",
    "mode=rw",
    "connection-write",
    "file-write",
    "dynamic-access",
)

READER_VIOLATION_FIXTURES = {
    "recover": '''def planted(store):
    """Planted: a reader that recovers the store."""

    return store.recover()
''',
    "recover-keyword": '''def planted(factory, root):
    """Planted: a reader that asks the factory to recover a hot journal."""

    return factory(root, read_only=True, allow_recovery=True)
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
    "file-write": '''def planted(path):
    """Planted: a reader that writes a file."""

    return open(path, "w")
''',
    "dynamic-access": '''def planted(store):
    """Planted: a reader that reaches a method name by construction."""

    return getattr(store, "recov" + "er")()
''',
    "aliased-import": '''from ..record import try_run_lock as lock


def planted(root, run_id):
    """Planted: a reader that imports the lock under another name."""

    return lock(root, run_id)
''',
    "constant-getattr": '''def planted(store):
    """Planted: a reader that names the recovery by a constant string."""

    return getattr(store, "recover")()
''',
    "split-literal": '''def planted(path):
    """Planted: a reader that builds the read-write URI from pieces."""

    return str(path) + "?mode=" + "rw"
''',
    "os-open-write": '''import os


def planted(path):
    """Planted: a reader that opens a file with a write flag."""

    return os.open(path, os.O_RDWR)
''',
}

READER_FIXTURE_CLAUSES = {
    "recover": frozenset({"recover"}),
    "recover-keyword": frozenset({"recover"}),
    "run-lock": frozenset({"run-lock"}),
    "mode=rw": frozenset({"mode=rw"}),
    "connection-write": frozenset({"connection-write"}),
    "file-write": frozenset({"file-write"}),
    "dynamic-access": frozenset({"dynamic-access"}),
    "aliased-import": frozenset({"run-lock"}),
    "constant-getattr": frozenset({"recover"}),
    "os-open-write": frozenset({"file-write"}),
    "split-literal": frozenset({"mode=rw"}),
}

READER_DOCSTRING_FIXTURE = '''"""Fixture: a reader that only *mentions* the boundary clauses.

store.recover() and recover_hot_journal(store), record.try_run_lock(root, run_id)
and fcntl.flock(handle, fcntl.LOCK_EX), sqlite3.connect("file:state.sqlite3?mode=rw"),
connection.isolation_level = None, open(path, "w") and
getattr(store, "recov" + "er")() all appear in this docstring and nowhere else,
so a scan that finds anything here is a text grep in disguise.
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


def _dotted_call_name(function):
    """``os.replace`` for an attribute call on a plain module name, else ``None``."""

    if isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name):
        return function.value.id + "." + function.attr
    return None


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


def _is_truthy_literal(node):
    if isinstance(node, ast.Constant):
        return bool(node.value)
    return False


def _clause_of_name(name):
    """The clause a bare name denotes, or ``None`` when it denotes nothing banned."""

    lowered = str(name).lower()
    if name in RECOVERY_NAMES:
        return "recover"
    if name in LOCK_NAMES or name in LOCK_MODULES:
        return "run-lock"
    if name in WRITE_METHODS or name in CONNECTION_ATTRIBUTES:
        return "file-write" if name in WRITE_METHODS else "connection-write"
    for fragment in READ_WRITE_FRAGMENTS:
        if fragment in lowered:
            return "mode=rw"
    return None


def _mode_is_read(function):
    """True when an ``open`` call cannot write: no mode, or a read-only mode."""

    for keyword in function.keywords:
        if keyword.arg == "mode":
            return isinstance(keyword.value, ast.Constant) and keyword.value.value in READ_MODES
    if len(function.args) > 1:
        mode = function.args[1]
        return isinstance(mode, ast.Constant) and mode.value in READ_MODES
    return True


def reader_boundary_findings(path):
    """The reader-boundary clauses of ``G52`` and its review follow-up, from the AST.

    A reader module must not recover the store - neither by calling a recovery
    function nor by asking the factory for ``allow_recovery=True`` - take the run
    lock, open the database read-write, assign to a connection attribute, write a
    file, or reach a method name by construction (``getattr(store, "recov"+"er")``
    is the same defect with the name spelled indirectly). Each clause is an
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
                elif name in WRITE_METHODS:
                    record(node.lineno, "file-write")
                elif name in DYNAMIC_CALLS:
                    record(node.lineno, "dynamic-access")
                elif name == "open" and not _mode_is_read(node):
                    record(node.lineno, "file-write")
                elif name in DYNAMIC_ACCESSORS and not (
                    len(node.args) > 1
                    and isinstance(node.args[1], ast.Constant)
                    and isinstance(node.args[1].value, str)
                ):
                    record(node.lineno, "dynamic-access")
                elif name in DYNAMIC_ACCESSORS and len(node.args) > 1:
                    named = _clause_of_name(node.args[1].value)
                    if named is not None:
                        record(node.lineno, named)
            if _dotted_call_name(node.func) in FILE_WRITE_CALLS:
                record(node.lineno, "file-write")
            if _dotted_call_name(node.func) == "os.open" and any(
                isinstance(argument, ast.Attribute) and argument.attr in WRITE_OPEN_FLAGS
                for argument in node.args
            ):
                record(node.lineno, "file-write")
            for keyword in node.keywords:
                if keyword.arg == RECOVERY_KEYWORD and _is_truthy_literal(keyword.value):
                    record(node.lineno, "recover")
        if isinstance(node, ast.Attribute) and node.attr in RECOVERY_NAMES:
            record(node.lineno, "recover")
        for module in _import_roots(node):
            if module in RECOVERY_NAMES:
                record(node.lineno, "recover")
            elif module in LOCK_MODULES:
                record(node.lineno, "run-lock")
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                named = _clause_of_name(alias.name)
                if named is not None:
                    record(node.lineno, named)
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node.value not in docstrings:
                lowered = node.value.lower()
                for fragment in READ_WRITE_FRAGMENTS:
                    if fragment in lowered:
                        record(node.lineno, "mode=rw")
        if isinstance(node, ast.BinOp):
            parts = [
                (child.lineno, child.col_offset, child.value)
                for child in ast.walk(node)
                if isinstance(child, ast.Constant)
                and isinstance(child.value, str)
                and child.value not in docstrings
            ]
            if len(parts) > 1:
                joined = "".join(text for _line, _column, text in sorted(parts)).lower()
                for fragment in READ_WRITE_FRAGMENTS:
                    if fragment in joined:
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


class ImportClosure(NamedTuple):
    """The import closure of a root set: its dotted names and the files they name."""

    modules: frozenset
    paths: tuple


def import_triples(path):
    """The ``(level, module, name)`` triples imported by ``path``, untruncated.

    ``import achat.monitoring.record`` yields ``(0, "achat.monitoring.record",
    None)``, ``from achat.monitoring.record import Store`` yields ``(0,
    "achat.monitoring.record", "Store")`` and ``from .fetch import page`` yields
    ``(1, "fetch", "page")``. Keeping the dotted name whole is the point:
    :func:`imported_modules` truncates ``achat.monitoring.record`` to ``achat``,
    so an import-set equality written through it is silently wrong on correct
    code. This reader is additive and the three older helpers stay unchanged,
    because ten test modules read them as their oracle.
    """

    triples = set()
    for node in ast.walk(parse(path)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                triples.add((0, alias.name, None))
        elif isinstance(node, ast.ImportFrom):
            level = node.level or 0
            for alias in node.names:
                triples.add((level, node.module, alias.name))
    return triples


def _under(dotted, prefix):
    """True when ``dotted`` is ``prefix`` or one of its submodules."""

    return bool(dotted) and (dotted == prefix or dotted.startswith(prefix + "."))


def _module_file(root, dotted):
    """The file a dotted module name denotes under ``root``'s parent, or ``None``."""

    base = Path(root).parent.joinpath(*dotted.split("."))
    for candidate in (base.with_suffix(".py"), base / "__init__.py"):
        if candidate.is_file():
            return candidate
    return None


def _package_of(dotted, path):
    """The package a module belongs to: itself for an ``__init__``, else its parent."""

    if Path(path).name == "__init__.py":
        return dotted
    return dotted.rsplit(".", 1)[0] if "." in dotted else ""


def _candidate_names(level, module, name, package, prefix):
    """The dotted names one import triple can denote, everything outside dropped."""

    if level:
        anchor = package
        for _ in range(level - 1):
            anchor = anchor.rsplit(".", 1)[0] if "." in anchor else ""
        base = anchor if not module else (anchor + "." + module if anchor else module)
    else:
        base = module or ""
    candidates = [base] if base else []
    if name and base:
        candidates.append(base + "." + name)
    return [candidate for candidate in candidates if _under(candidate, prefix)]


def closure(root, roots):
    """The import closure of ``roots`` inside the package rooted at ``root``.

    One resolver, so that two assertions needing a closure cannot derive it twice
    and neither re-implements name-to-path resolution. ``roots`` are dotted module
    names of the package (``"achat_web"``, ``"achat_web.cli"``); every name is
    resolved to a file under ``root``'s parent, its triples are read with
    :func:`import_triples`, and only names under that package are followed - so a
    standard-library or foreign import terminates the walk instead of pulling in
    a tree the caller never asked for.
    """

    base = Path(root)
    prefix = base.name
    pending = list(roots)
    seen = set()
    paths = set()
    while pending:
        dotted = pending.pop()
        if dotted in seen:
            continue
        path = _module_file(base, dotted)
        if path is None:
            continue
        seen.add(dotted)
        paths.add(path)
        package = _package_of(dotted, path)
        for level, module, name in import_triples(path):
            for candidate in _candidate_names(level, module, name, package, prefix):
                if candidate not in seen:
                    pending.append(candidate)
    return ImportClosure(frozenset(seen), tuple(sorted(paths)))
