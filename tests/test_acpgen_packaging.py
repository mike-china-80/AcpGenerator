"""Packaging gate: version authority, entry point, console script, presentation.

The console-script and presentation assertions live here because L0 owns exactly
four test modules and the console script is the packaging entry point: the
install, the version literal it derives, the parser it exposes, and the
presentation contract (spec Part B sections 5, 5.1, 5.2) that every command will
use. A later task may split the CLI assertions into ``test_acpgen_cli.py``
without editing this file.

Nothing here asserts that the console version equals the release version
(section 20 V5); the one test that could is a scan for exactly that coupling.
"""

import ast
import argparse
import contextlib
import importlib
import importlib.metadata
import importlib.util
import io
import os
import re
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import support.collection as collection
import support.staticscan as staticscan

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"
INIT_PATH = REPO_ROOT / "acpgen" / "__init__.py"
PYPROJECT_PATH = REPO_ROOT / "pyproject.toml"
LOCK_PATH = REPO_ROOT / "requirements.lock"

VERSION_ROW_RE = re.compile(r"^\|\s*Version\s*\|\s*v(\d+\.\d+\.\d+)\s*\|", re.IGNORECASE)
COMPONENT_ROW_RE = re.compile(r"^\|\s*Component version\s*\|", re.IGNORECASE)
USAGE_PAIR_RE = re.compile(r"^acpgen( [a-z]+)?: error: ")
RELEASE_TOKEN = "v2.3.0"
MAX_LINE = 80
PYTEST_ARGS = ["-q"]

COMMANDS = ("discover", "select", "suggest", "validate", "generate", "diff", "deploy", "gui")
#: One synthetic command whose handler module does not exist, so the unlanded
#: path of ``cli.dispatch`` is asserted on **every** run: once ``acpgen/gui.py``
#: landed (task T5) no real command was left to exercise it, and a test that
#: skips when every handler has landed proves nothing.
SYNTHETIC_COMMAND = "synthetic"
SYNTHETIC_MODULE = "acpgen.handler_module_that_does_not_exist"
SYNTHETIC_ARGV = argparse.Namespace(command=SYNTHETIC_COMMAND, port=None)


def _repo_on_path():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))


def _spec_text():
    return SPEC_PATH.read_text(encoding="utf-8")


def _first_version_row(text):
    """Return ``(line index, version token)`` of the first ``Version`` row."""

    for index, line in enumerate(text.splitlines()):
        match = VERSION_ROW_RE.match(line)
        if match:
            return index, match.group(1)
    raise AssertionError("spec/acpgen_and_monitor.spec has no Version row")


REQUIREMENT_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==(\S+)")

#: The build floor, as a parsed version tuple: the highest fixed version the
#: advisory record names (``GHSA-xmj3-9gf7-h52w``), which is also above every
#: other fixed version that record carries. A literal in ``pyproject.toml`` and
#: this tuple are one fact written twice, which is why the gate parses the string
#: instead of comparing it.
SETUPTOOLS_FLOOR = (84, 1, 0)

#: The advisory set the floor clears, as ``(identifier, first fixed version)``.
#: Recorded by identifier only: closing one of them needs a source this offline
#: gate cannot reach, and nothing here claims a closure.
SETUPTOOLS_ADVISORIES = (
    ("CVE-2024-6345", (70, 0, 0)),
    ("CVE-2025-47273", (78, 1, 1)),
    ("CVE-2026-59890", (83, 0, 0)),
    ("GHSA-xmj3-9gf7-h52w", (84, 1, 0)),
)

#: One build requirement: ``setuptools`` and a ``>=`` floor. Full-matched, so a
#: range, a pin or a second requirement is visible as what it is instead of
#: reading as a floor.
BUILD_FLOOR_RE = re.compile(r"setuptools>=(\d+)(?:\.(\d+))?(?:\.(\d+))?")


def parsed_build_floor(requires):
    """The ``setuptools`` floor of one build ``requires`` list, as a version tuple.

    ``requires`` is the list ``pyproject.toml`` declares: exactly one entry, full-
    matched by :data:`BUILD_FLOOR_RE`. An omitted version component reads as
    zero, so ``setuptools>=84.1`` and ``setuptools>=84.1.0`` are one floor. A list
    that carries no such entry, a second requirement, or a floor this parser
    cannot read raises ``AssertionError``: a gate that cannot parse the fact it
    asserts would pass by not reading it.
    """

    if not isinstance(requires, (list, tuple)) or len(requires) != 1:
        raise AssertionError(f"the build system must declare one requirement: {requires!r}")
    match = BUILD_FLOOR_RE.fullmatch(str(requires[0]))
    if match is None:
        raise AssertionError(f"not a `setuptools>=<floor>` requirement: {requires[0]!r}")
    return tuple(int(part or 0) for part in match.groups())


def hash_pinned_requirements(text):
    """``(name, version, hashes)`` per entry of a pip requirements file.

    A line ending with ``\\`` continues, so a requirement and its ``--hash=``
    options are one entry; comment and blank lines are not entries. A line that
    is not a ``name==version`` requirement yields ``(None, None, hashes)``, which
    is what makes an editable or otherwise unfrozen line visible to the test.
    """

    joined, buffer = [], ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        continued = line.endswith("\\")
        buffer += (line[:-1] if continued else line).strip() + " "
        if not continued:
            joined.append(buffer.strip())
            buffer = ""
    if buffer.strip():
        joined.append(buffer.strip())
    entries = []
    for entry in joined:
        match = REQUIREMENT_RE.match(entry)
        hashes = tuple(re.findall(r"--hash=sha256:([0-9a-f]{64})", entry))
        if match:
            entries.append((match.group(1), match.group(2), hashes))
        else:
            entries.append((None, None, hashes))
    return entries


def _run_main(argv):
    """Call ``acpgen.cli.main`` in process and capture both streams."""

    _repo_on_path()
    from acpgen import cli

    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


def _run_module(*args, env_extra=None):
    """Run ``python -B -m acpgen`` in a subprocess from the repository root."""

    environment = os.environ.copy()
    environment.update(env_extra or {})
    return subprocess.run(
        [sys.executable, "-B", "-m", "acpgen", *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        env=environment,
    )


def _help_pages():
    """Every help page: the top level plus one page per command."""

    pages = {}
    code, out, err = _run_main(["-h"])
    if code != 0:
        raise AssertionError(f"acpgen -h exited {code}: {err}")
    pages["top"] = out
    for name in COMMANDS:
        code, out, err = _run_main([name, "-h"])
        if code != 0:
            raise AssertionError(f"acpgen {name} -h exited {code}: {err}")
        pages[name] = out
    return pages


class VersionAuthorityTests(unittest.TestCase):
    def test_module_version_matches_the_first_spec_version_row(self):
        _repo_on_path()
        import acpgen

        _, token = _first_version_row(_spec_text())
        self.assertEqual(acpgen.__version__, token)

    def test_exactly_one_row_matches_spec_version_re(self):
        _repo_on_path()
        from orchestration import delivery

        text = _spec_text()
        matches = list(delivery.SPEC_VERSION_RE.finditer(text))
        self.assertEqual(len(matches), 1, "exactly one row may match SPEC_VERSION_RE")
        first_index, _ = _first_version_row(text)
        lines = text.splitlines()
        matched_line = text[: matches[0].start()].count("\n")
        self.assertEqual(matched_line, first_index)

    def test_component_version_rows_are_not_release_rows(self):
        _repo_on_path()
        from orchestration import delivery

        rows = [line for line in _spec_text().splitlines() if COMPONENT_ROW_RE.match(line)]
        self.assertEqual(len(rows), 2, "Part A and Part B both declare a component version")
        for row in rows:
            self.assertIsNone(delivery.SPEC_VERSION_RE.match(row))

    def test_spec_release_is_the_release_token(self):
        _repo_on_path()
        from orchestration import delivery

        self.assertEqual(delivery.spec_release(str(REPO_ROOT)), RELEASE_TOKEN)


class PackagingTests(unittest.TestCase):
    def test_init_module_holds_one_literal_and_no_import(self):
        tree = staticscan.parse(INIT_PATH)
        self.assertEqual(len(tree.body), 1, "acpgen/__init__.py declares one statement")
        self.assertFalse(
            [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))],
            "acpgen/__init__.py must import nothing",
        )
        statement = tree.body[0]
        self.assertIsInstance(statement, ast.Assign)
        self.assertEqual(statement.targets[0].id, "__version__")

    def test_entry_point_is_the_cli_main(self):
        with PYPROJECT_PATH.open("rb") as handle:
            project = tomllib.load(handle)
        self.assertEqual(project["project"]["scripts"]["acpgen"], "acpgen.cli:main")
        self.assertEqual(project["project"]["dynamic"], ["version"])
        self.assertEqual(
            project["tool"]["setuptools"]["dynamic"]["version"],
            {"attr": "acpgen.__version__"},
        )
        self.assertEqual(project["build-system"]["build-backend"], "setuptools.build_meta")
        self.assertGreaterEqual(parsed_build_floor(project["build-system"]["requires"]),
                                SETUPTOOLS_FLOOR)

    def test_the_build_floor_is_parsed_not_typed(self):
        # The floor is one fact in two places: the requirement string and
        # `SETUPTOOLS_FLOOR`. Parsing the string means the two cannot drift
        # silently - a literal rewording that lowers the floor reddens here.
        with PYPROJECT_PATH.open("rb") as handle:
            requires = tomllib.load(handle)["build-system"]["requires"]
        self.assertEqual(len(requires), 1, "one build requirement, so one floor to parse")
        self.assertEqual(len(parsed_build_floor(requires)), 3)
        self.assertGreaterEqual(parsed_build_floor(requires), SETUPTOOLS_FLOOR)
        self.assertTrue(requires[0].startswith("setuptools>="),
                        "the build requirement names a floor, not a pin or a range")
        # Planted controls: the same gate must reject a floor below the constant
        # and a requirement it cannot parse, so the assertion above is a reading
        # and not a spelling.
        for planted in (["setuptools>=70.0.0"], ["setuptools>=84.0.9"], ["setuptools>=84.1.0,<85"],
                        ["setuptools==84.1.0"], ["setuptools>=84.1.0", "wheel"]):
            with self.subTest(planted=planted):
                with self.assertRaises(AssertionError):
                    self.assertGreaterEqual(parsed_build_floor(planted), SETUPTOOLS_FLOOR)
        # An omitted component reads as zero, so both spellings parse alike.
        self.assertEqual(parsed_build_floor(["setuptools>=84.1"]), SETUPTOOLS_FLOOR)
        self.assertEqual(parsed_build_floor(["setuptools>=84.1.0"]), SETUPTOOLS_FLOOR)

    def test_the_build_floor_clears_every_named_advisory(self):
        # The four advisories of the record, each with the version that fixes it:
        # an advisory fixed in `fixed` is cleared by every version at or above it,
        # so the floor clears all four. No closure is claimed - naming an advisory
        # is not re-reaching its source - and the hash state of a build dependency
        # is not verifiable offline, which the task note states.
        self.assertEqual(len(SETUPTOOLS_ADVISORIES), 4)
        self.assertEqual(SETUPTOOLS_FLOOR, max(fixed for _, fixed in SETUPTOOLS_ADVISORIES))
        with PYPROJECT_PATH.open("rb") as handle:
            requires = tomllib.load(handle)["build-system"]["requires"]
        for advisory, fixed in SETUPTOOLS_ADVISORIES:
            with self.subTest(advisory=advisory):
                self.assertGreaterEqual(SETUPTOOLS_FLOOR, fixed,
                                        f"{advisory} is fixed in {fixed} and the floor admits it")
                self.assertGreaterEqual(parsed_build_floor(requires), fixed)
        # Strictly above the three the record fixes below the highest, so the
        # floor is driven by the newest advisory rather than by one of the other
        # three; the fourth's own fix is the floor itself, which is what "highest
        # fixed version the record names" means.
        for advisory, fixed in SETUPTOOLS_ADVISORIES:
            if advisory == "GHSA-xmj3-9gf7-h52w":
                continue
            with self.subTest(strictly_above=advisory):
                self.assertGreater(SETUPTOOLS_FLOOR, fixed)

    def test_dependency_set_is_the_reduced_one(self):
        with PYPROJECT_PATH.open("rb") as handle:
            project = tomllib.load(handle)
        self.assertEqual(project["project"]["dependencies"], ["ruamel.yaml>=0.18,<0.20"])
        extras = project["project"]["optional-dependencies"]
        self.assertEqual(sorted(extras), ["db", "test"])
        text = PYPROJECT_PATH.read_text(encoding="utf-8").lower()
        for removed in ("typer", "inquirerpy", "prompt-toolkit", "questionary", "pydantic", "jinja2"):
            self.assertNotIn(removed, text)

    def test_requirements_lock_is_frozen_and_hash_pinned(self):
        self.assertTrue(LOCK_PATH.is_file(), "requirements.lock must exist at L0")
        text = LOCK_PATH.read_text(encoding="utf-8")
        entries = hash_pinned_requirements(text)
        self.assertTrue(entries, "requirements.lock must not be empty")
        for name, version, hashes in entries:
            with self.subTest(requirement=name):
                self.assertIsNotNone(name, f"not a frozen requirement line in: {text!r}")
                self.assertTrue(version, "a pinned requirement carries an exact version")
                self.assertTrue(hashes, "every distribution must carry a --hash=sha256: pin")
                for digest in hashes:
                    self.assertRegex(digest, r"^[0-9a-f]{64}$")
        names = {name for name, _, _ in entries}
        self.assertIn("ruamel.yaml", names, "the required dependency must be frozen")
        # An editable checkout cannot be hash-pinned, so the lock must not carry one:
        # `pip install --require-hashes` refuses it, and the enforcement is the point.
        offenders = [line.strip() for line in text.splitlines()
                     if line.strip().startswith(("-e ", "--editable", "git+", "-r "))]
        self.assertEqual(offenders, [], "an editable or VCS requirement belongs outside the lock")

    def test_the_hash_pin_reading_reddens_on_an_unpinned_entry(self):
        # Planted violation: drop the hash continuation of the first requirement,
        # so that distribution is pinned but not hash-pinned. The reading must show
        # it unsupported, which is what makes the assertions above the pins'
        # property rather than the parser's silence.
        lines = LOCK_PATH.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            if line.strip() and not line.strip().startswith("#") and line.rstrip().endswith("\\"):
                lines[index] = line.rstrip()[:-1].rstrip()
                removed = lines.pop(index + 1)
                self.assertIn("--hash=sha256:", removed, "the planting must remove a pin")
                break
        else:  # pragma: no cover - the lock always carries a continuation line
            self.fail("requirements.lock carries no continuation line to plant against")
        without_a_pin = hash_pinned_requirements("\n".join(lines))
        self.assertIn((), [hashes for _name, _version, hashes in without_a_pin],
                      "one distribution must lose its pin")
        real = hash_pinned_requirements(LOCK_PATH.read_text(encoding="utf-8"))
        self.assertNotIn((), [hashes for _name, _version, hashes in real],
                         "and the real lock must keep every pin")

    def test_distribution_version_matches_the_module(self):
        _repo_on_path()
        import acpgen

        try:
            installed = importlib.metadata.version("acpgen")
        except importlib.metadata.PackageNotFoundError:
            self.skipTest(
                "acpgen is not installed in this interpreter; install it with "
                "pip install -e '.[test]'"
            )
        self.assertEqual(installed, acpgen.__version__)

    def test_no_test_asserts_the_console_version_against_the_release(self):
        offenders = []
        for path in collection.expected_module_paths():
            for node in ast.walk(staticscan.parse(path)):
                if isinstance(node, ast.Compare):
                    operands = [node.left, *node.comparators]
                elif isinstance(node, ast.Call):
                    operands = list(node.args)
                else:
                    continue
                release = [item for item in operands if _mentions(node=item, name="spec_release")]
                version = [item for item in operands if _mentions(node=item, name="__version__")]
                if release and version:
                    offenders.append(f"{path.name}:{node.lineno}")
        self.assertEqual(
            offenders,
            [],
            "no test may compare spec_release() with __version__ (spec section 20 V5)",
        )


def _mentions(node, name):
    """True when an expression refers to ``name`` (a call name or an attribute)."""

    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            function = child.func
            if getattr(function, "attr", None) == name or getattr(function, "id", None) == name:
                return True
        if isinstance(child, ast.Attribute) and child.attr == name:
            return True
    return False


class ConsoleScriptTests(unittest.TestCase):
    def test_console_version_prints_the_module_version(self):
        _repo_on_path()
        import acpgen

        code, out, err = _run_main(["--version"])
        self.assertEqual(code, 0)
        self.assertEqual(out, f"acpgen {acpgen.__version__}\n")
        self.assertEqual(err, "")

    def test_module_entry_point_prints_the_same_line(self):
        result = _run_module("--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"acpgen {_module_version()}\n")

    def test_version_is_idempotent(self):
        first = _run_module("--version")
        second = _run_module("--version")
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.returncode, second.returncode)

    def test_help_works_with_both_flags_everywhere(self):
        for flag in ("-h", "--help"):
            code, out, err = _run_main([flag])
            with self.subTest(flag=flag, command="top"):
                self.assertEqual(code, 0)
                self.assertIn("usage: acpgen", out)
            for name in COMMANDS:
                with self.subTest(flag=flag, command=name):
                    code, out, err = _run_main([name, flag])
                    self.assertEqual(code, 0, err)
                    self.assertIn(f"usage: acpgen {name}", out)

    def test_help_is_byte_identical_at_any_columns(self):
        baseline = _run_module("-h")
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        for columns in ("40", "80", "200"):
            with self.subTest(columns=columns):
                result = _run_module("-h", env_extra={"COLUMNS": columns})
                self.assertEqual(result.stdout, baseline.stdout)
        for name in COMMANDS:
            command_baseline = _run_module(name, "-h")
            for columns in ("40", "200"):
                with self.subTest(columns=columns, command=name):
                    result = _run_module(name, "-h", env_extra={"COLUMNS": columns})
                    self.assertEqual(result.stdout, command_baseline.stdout)

    def test_no_help_line_exceeds_eighty_columns(self):
        for name, page in _help_pages().items():
            for line in page.splitlines():
                with self.subTest(page=name, line=line):
                    self.assertLessEqual(len(line), MAX_LINE)
                    self.assertNotIn(chr(0x1B), line)

    def test_bare_invocation_is_misuse(self):
        code, out, err = _run_main([])
        self.assertEqual(code, 2)
        self.assertEqual(out, "", "a bare invocation writes nothing to stdout")
        self.assertIn("usage: acpgen", err)
        self.assertIn("commands:", err)

    def test_undeclared_command_is_argparse_misuse(self):
        code, out, err = _run_main(["bogus"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        lines = err.splitlines()
        self.assertTrue(lines[0].startswith("usage: acpgen"), err)
        self.assertTrue(
            any(USAGE_PAIR_RE.match(line) for line in lines),
            "the argparse pair is kept verbatim",
        )

    def test_missing_option_is_argparse_misuse(self):
        code, out, err = _run_main(["discover", "--schema", "CDC_VIEW"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertTrue(any(USAGE_PAIR_RE.match(line) for line in err.splitlines()))

    def test_every_command_is_registered_from_one_table(self):
        _repo_on_path()
        from acpgen import cli

        self.assertEqual(tuple(cli.COMMANDS), COMMANDS)
        for name, command in cli.COMMANDS.items():
            with self.subTest(command=name):
                self.assertEqual(command.module, f"acpgen.{_module_of(name)}")
                self.assertEqual(command.attribute, f"run_{name}")
                self.assertTrue(callable(command.default))

    def test_option_sets_are_frozen(self):
        _repo_on_path()
        from acpgen import cli

        parser = cli.build_parser()
        expected = {
            "discover": {"-h", "--help", "--verbose", "--no-verbose", "--conn", "--schema", "--profile"},
            "select": {"-h", "--help", "--verbose", "--no-verbose", "--file", "--interactive", "--kind"},
            "suggest": {"-h", "--help", "--verbose", "--no-verbose", "--interactive", "--table"},
            "validate": {"-h", "--help", "--verbose", "--no-verbose"},
            "generate": {"-h", "--help", "--verbose", "--no-verbose", "--target", "--out"},
            "diff": {"-h", "--help", "--verbose", "--no-verbose"},
            "deploy": {"-h", "--help", "--verbose", "--no-verbose", "--dry-run"},
            "gui": {"-h", "--help", "--verbose", "--no-verbose", "--port"},
        }
        self.assertEqual(set(expected), set(COMMANDS))
        subparsers = _subparsers(parser)
        self.assertEqual(set(subparsers), set(expected))
        for name, subparser in subparsers.items():
            with self.subTest(command=name):
                options = {
                    option
                    for action in subparser._actions
                    for option in action.option_strings
                }
                self.assertEqual(options, expected[name])

    def test_the_help_formatter_is_passed_to_every_parser(self):
        _repo_on_path()
        from acpgen import cli

        parser = cli.build_parser()
        self.assertIs(parser.formatter_class, cli._HelpFormatter)
        for name, subparser in _subparsers(parser).items():
            with self.subTest(command=name):
                self.assertIs(subparser.formatter_class, cli._HelpFormatter)

    def test_unlanded_handler_reports_one_line_and_exits_one(self):
        _repo_on_path()
        from acpgen import cli

        self.assertNotIn(
            SYNTHETIC_COMMAND, cli.COMMANDS, "the synthetic command stays unregistered"
        )
        self.assertIsNone(
            importlib.util.find_spec(SYNTHETIC_MODULE),
            "the synthetic handler module must not exist",
        )
        spec = cli.Command(
            "a command whose handler module does not exist",
            SYNTHETIC_MODULE,
            "run_synthetic",
            cli._unimplemented,
        )
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(cli.COMMANDS, {SYNTHETIC_COMMAND: spec}):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.dispatch(SYNTHETIC_ARGV)
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "", "the report goes to stderr only")
        self.assertEqual(
            err.getvalue(),
            f"Error: {SYNTHETIC_COMMAND} is not implemented in this build\n",
        )

    def test_cli_import_is_lazy(self):
        script = (
            "import sys, acpgen.cli;"
            "print(','.join(sorted(n for n in sys.modules if n.startswith('acpgen'))))"
        )
        result = subprocess.run(
            [sys.executable, "-B", "-c", script],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "acpgen,acpgen.cli,acpgen.errors,acpgen.presentation")

    def test_verbose_is_accepted_both_sides_and_the_command_flag_wins(self):
        _repo_on_path()
        from acpgen import cli

        parser = cli.build_parser()
        cases = (
            (("validate",), False),
            (("--verbose", "validate"), True),
            (("validate", "--verbose"), True),
            (("validate", "--no-verbose"), False),
            (("--verbose", "validate", "--no-verbose"), False),
            (("--no-verbose", "validate", "--verbose"), True),
            (("--no-verbose", "select"), False),
            (("select", "--kind", "table", "--verbose"), True),
        )
        for argv, expected in cases:
            with self.subTest(argv=argv):
                args = parser.parse_args(list(argv))
                self.assertEqual(cli.resolve_verbose(args), expected)

    def test_argparse_owns_the_usage_pair(self):
        _repo_on_path()
        from acpgen import cli, errors

        self.assertEqual(errors.EXIT_USAGE, 2)
        code, out, err = _run_main(["generate", "--target", "bogus"])
        self.assertEqual(code, 2)
        self.assertTrue(err.splitlines()[0].startswith("usage: acpgen generate"))
        self.assertTrue(any(USAGE_PAIR_RE.match(line) for line in err.splitlines()))
        self.assertFalse(hasattr(cli, "usage_text"))


def _module_of(name):
    """The handler module of one command (the frozen module boundaries)."""

    return {"discover": "discovery", "select": "selection"}.get(name, name)


def _subparsers(parser):
    """The ``name -> subparser`` mapping of the frozen parser."""

    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return dict(action.choices)
    raise AssertionError("the parser declares no subcommand")


def _module_version():
    _repo_on_path()
    import acpgen

    return acpgen.__version__


class PresentationTests(unittest.TestCase):
    def setUp(self):
        _repo_on_path()
        from acpgen import presentation

        self.presentation = presentation

    def test_emit_writes_one_line_to_stdout(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.presentation.emit("hello")
        self.assertEqual(out.getvalue(), "hello\n")

    def test_error_prefix_is_written_once(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.presentation.error("conn.yaml is missing.")
            self.presentation.error("Error: already prefixed.")
        self.assertEqual(
            err.getvalue(),
            "Error: conn.yaml is missing.\nError: already prefixed.\n",
        )

    def test_error_line_is_truncated_to_eighty_columns(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.presentation.error("x" * 500)
        line = err.getvalue().splitlines()[0]
        self.assertLessEqual(len(line), MAX_LINE)
        self.assertTrue(line.startswith("Error: "))
        self.assertTrue(line.endswith("..."))

    def test_ascii_only_refuses_escape_and_non_ascii(self):
        self.assertEqual(self.presentation.ascii_only("plain"), "plain")
        for text in ("escape" + chr(0x1B) + "[31m", "caf\u00e9", "arrow \u2192"):
            with self.subTest(text=text):
                with self.assertRaises(Exception) as raised:
                    self.presentation.ascii_only(text)
                self.assertEqual(raised.exception.code, "PRESENTATION_NON_ASCII")

    def test_truncate_uses_three_ascii_dots(self):
        self.assertEqual(self.presentation.truncate("abc", 10), "abc")
        self.assertEqual(self.presentation.truncate("abcdefgh", 5), "ab...")
        self.assertEqual(len(self.presentation.truncate("x" * 200, 10)), 10)

    def test_assert_line_refuses_a_long_or_wrapped_line(self):
        self.assertEqual(self.presentation.assert_line("ok"), "ok")
        for line in ("x" * 81, "a\nb"):
            with self.subTest(line=line[:10]):
                with self.assertRaises(Exception):
                    self.presentation.assert_line(line)

    def test_table_rows_are_fixed_width_without_trailing_spaces(self):
        rows = self.presentation.table(
            ["NAME", "KIND", "NOTE"],
            [["HUB_CUSTOMER", "hub", "-"], ["SAT_A", "satellite", "hash"]],
        )
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertEqual(row, row.rstrip())
            self.assertLessEqual(len(row), MAX_LINE)
        self.assertTrue(rows[0].startswith("NAME"))
        self.assertIn(self.presentation.NULL, rows[1])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            written = self.presentation.render_table(["A"], [["b"]])
        self.assertEqual(out.getvalue(), "\n".join(written) + "\n")

    def test_finding_rows_share_one_token_column(self):
        error_row = self.presentation.finding_row("ERROR", "MODEL_BK_MISMATCH", "hub BK differs")
        warn_row = self.presentation.finding_row("WARN", "MODEL_ORPHAN", "no parent object")
        self.assertEqual(error_row.index("MODEL_"), warn_row.index("MODEL_"))
        self.assertTrue(error_row.startswith("ERROR "))
        self.assertTrue(warn_row.startswith("WARN "))
        self.assertEqual(self.presentation.ERROR_TOKEN, "ERROR")
        self.assertEqual(self.presentation.WARN_TOKEN, "WARN")
        with self.assertRaises(Exception):
            self.presentation.finding_row("INFO", "MODEL_X", "not a token")
        with self.assertRaises(Exception):
            self.presentation.finding_row("WARN", "lower", "not a code")

    def test_summary_is_the_single_last_line(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.presentation.emit("row one")
            self.presentation.emit_summary("3 objects, 0 finding.")
        lines = out.getvalue().splitlines()
        self.assertEqual(lines[-1], "3 objects, 0 finding.")
        self.assertEqual(len(lines), 2)
        with self.assertRaises(Exception):
            self.presentation.summary("")

    def test_score_prints_two_decimals_and_points_of(self):
        self.assertEqual(self.presentation.score(0.92, 1.35), "0.92 points of 1.35")
        self.assertEqual(self.presentation.score(1, 2), "1.00 points of 2.00")
        self.assertEqual(self.presentation.band(0.70), "high")
        self.assertEqual(self.presentation.band(0.699), "medium")
        self.assertEqual(self.presentation.band(0.40), "medium")
        self.assertEqual(self.presentation.band(0.399), "low")

    def test_drift_keeps_the_field_order_and_the_markers(self):
        line = self.presentation.drift("+", "model.hubs[0]", "business_keys", "added")
        self.assertEqual(line, "+ model.hubs[0] business_keys added")
        self.presentation.drift("-", "obj", "field", "removed")
        self.presentation.drift("~", "obj", "field", "changed")
        with self.assertRaises(Exception) as raised:
            self.presentation.drift("!", "obj", "field", "reason")
        self.assertEqual(raised.exception.code, "PRESENTATION_DRIFT_MARKER")

    def test_require_tty_refuses_without_a_terminal_and_reads_nothing(self):
        class NoRead(io.StringIO):
            def isatty(self):
                return False

            def read(self, *args):
                raise AssertionError("stdin must not be read")

            def readline(self, *args):
                raise AssertionError("stdin must not be read")

        stream = NoRead()
        self.assertIsNone(self.presentation.require_tty(False, stream=stream))
        with self.assertRaises(Exception) as raised:
            self.presentation.require_tty(True, stream=stream)
        error = raised.exception
        self.assertEqual(error.exit_code, 1)
        self.assertEqual(error.code, "INTERACTIVE_TTY_REQUIRED")
        self.assertLessEqual(len("Error: " + error.message), MAX_LINE)

    def test_constants_match_the_contract(self):
        self.assertEqual(self.presentation.NULL, "-")
        self.assertEqual(self.presentation.MAX_LINE, 80)


if __name__ == "__main__":
    unittest.main()
