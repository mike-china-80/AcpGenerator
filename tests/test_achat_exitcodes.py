"""The ``achat`` exit codes and visible strings, through ``cli.main`` in process.

Proved without a subprocess, with stdout and stderr redirected:

- ``0`` with exactly ``No runs.`` on an absent root and on an existing empty
  store, and never ``No runs.`` for a zero-byte or unreadable state database,
  which is one ``ERROR: `` line with ``1`` (R1, R2);
- misuse is ``2`` with the usage stanza on stderr and nothing on stdout, for an
  unknown verb and for a missing argument (R14);
- an unknown run is ``1`` with exactly one ``ERROR: `` line, and no failure line
  ever carries a local path (R14, ``spec:40``);
- ``runs list`` prints id, kind, intention and creation time per run and honours
  a redacted intention (R28);
- an unset ``ACHAT_STATE_DIR`` roots the state in ``./.achat-cli`` below the
  working directory and never inside the repository (R39);
- ``ACHAT_REQUIRE_0600`` accepts only ``1``, so any other value is misuse (U-2);
- the four exit codes exist, an interrupted watch is ``130``, and a
  ``KeyboardInterrupt`` anywhere in a verb also returns ``130`` (``U-5``).

``main`` is called in process, so only ``argparse``'s own ``SystemExit`` leaves
it, and that code is the process exit code the console script returns. Every
root is a temporary directory, cwd is restored after each row, and the three
documented variables are unset unless the row sets them.
"""

import contextlib
import io
import logging
import os
from pathlib import Path
import unittest
from unittest import mock

from achat import LOGGER_NAME, cli, errors
from achat.monitoring import monitor, record, state

import support.seed as seed

WIN32 = os.name == "nt"
REPO_ROOT = Path(__file__).resolve().parent.parent
VARIABLES = (
    state.STATE_DIR_VARIABLE,
    state.REQUIRE_0600_VARIABLE,
    state.NO_RECOVER_VARIABLE,
)
NO_RUNS_LINE = "No runs.\n"


@contextlib.contextmanager
def environment(**configured):
    """The three documented variables: unset unless this row sets them."""

    with mock.patch.dict(os.environ, {}, clear=False):
        for name in VARIABLES:
            os.environ.pop(name, None)
        os.environ.update({name: str(value) for name, value in configured.items()})
        yield


@contextlib.contextmanager
def working_directory(path):
    """Run inside ``path`` and restore the previous directory afterwards."""

    previous = Path.cwd()
    os.chdir(str(path))
    try:
        yield
    finally:
        os.chdir(str(previous))


def invoke(argv):
    """Run one verb in process: ``(exit code, stdout, stderr)``."""

    out, error = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(error):
        try:
            code = cli.main(argv)
        except SystemExit as signal:
            code = signal.code
    return code, out.getvalue(), error.getvalue()


def failure_lines(text):
    """The lines of a stream that carry the one failure prefix of ``spec:40``."""

    return [line for line in text.splitlines() if line.startswith("ERROR: ")]


def tearDownModule():
    """Drop the handlers of the last invocation, so no closed stream outlives it."""

    for handler in logging.getLogger(LOGGER_NAME).handlers:
        handler.close()
    logging.getLogger(LOGGER_NAME).handlers.clear()


class NoRunsTests(unittest.TestCase):
    """R1: an absent root and an empty store both answer ``No runs.``"""

    def test_an_absent_root_prints_no_runs_and_creates_nothing(self):
        root = seed.new_root() / "absent"
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out, NO_RUNS_LINE)
        self.assertEqual(failure_lines(error), [])
        self.assertFalse(root.exists(), "a read verb never materializes the state root")

    def test_a_state_directory_without_a_database_prints_no_runs(self):
        root = seed.new_root()
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, _error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out, NO_RUNS_LINE)

    def test_an_existing_empty_store_prints_no_runs(self):
        root = seed.new_root()
        with record.store_factory(root):
            pass
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, _error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out, NO_RUNS_LINE)


class UnreadableStoreTests(unittest.TestCase):
    """R2: a corrupt or unreadable database is an error, never ``No runs.``"""

    def test_a_zero_byte_database_is_one_error_line(self):
        root = seed.new_root()
        state.database_path(root).write_bytes(b"")
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertNotIn("No runs.", out)
        self.assertEqual(len(failure_lines(error)), 1)

    @unittest.skipIf(WIN32, "a Windows interpreter cannot deny read access to a 0000 file")
    def test_a_mode_zero_database_is_one_error_line(self):
        root = seed.new_root()
        seed.seed_run(root)
        database = state.database_path(root)
        database.chmod(0o000)
        self.addCleanup(database.chmod, 0o600)
        if os.access(database, os.R_OK):
            self.skipTest("this interpreter cannot deny read access to the state database")
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertNotIn("No runs.", out)
        self.assertEqual(len(failure_lines(error)), 1)


class MisuseTests(unittest.TestCase):
    """R14: misuse is exit 2 with the usage stanza and no side effect."""

    def test_an_unknown_verb_is_misuse(self):
        root = seed.new_root() / "absent"
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, error = invoke(["bogus"])
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        lines = error.splitlines()
        self.assertGreaterEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("usage: achat"))
        self.assertEqual(len([line for line in lines if "error: " in line]), 1)
        self.assertFalse(root.exists(), "misuse touches no state root")

    def test_a_missing_argument_is_misuse_with_a_two_line_usage(self):
        root = seed.new_root() / "absent"
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, error = invoke(["show"])
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        lines = error.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("usage: achat show"))
        self.assertIn("error: ", lines[1])
        self.assertFalse(root.exists())


class FailureTests(unittest.TestCase):
    """R14: one ``ERROR: `` line on exit 1, and never a local path in it."""

    def test_an_unknown_run_is_one_error_line(self):
        root = seed.new_root()
        seed.seed_run(root)
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, error = invoke(["status", "NOPE"])
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        lines = failure_lines(error)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("ERROR: "))
        self.assertIn("NOPE", lines[0])

    def test_no_failure_line_carries_a_local_path(self):
        empty_root = seed.new_root() / "absent"
        corrupt_root = seed.new_root()
        state.database_path(corrupt_root).write_bytes(b"")
        seeded = seed.new_root()
        seed.seed_run(seeded)
        cases = (
            (empty_root, ["status", "NOPE"]),
            (corrupt_root, ["runs", "list"]),
            (corrupt_root, ["status", "NOPE"]),
            (seeded, ["show", "NOPE", "Fetch"]),
        )
        for root, argv in cases:
            with self.subTest(argv=argv):
                with environment(**{state.STATE_DIR_VARIABLE: root}):
                    _code, out, error = invoke(argv)
                self.assertTrue(failure_lines(error))
                for text in (out, error):
                    self.assertNotIn(str(root), text)
                    self.assertNotIn(root.name, text)
                    self.assertNotIn(str(root).replace("\\", "/"), text)


class RunsListTests(unittest.TestCase):
    """R28: four fields per run, the intention included and redacted."""

    def setUp(self):
        self.root = seed.new_root()
        self.first = seed.seed_run(
            self.root,
            kind="purchase",
            intention="buy a kettle",
            created="2026-03-01T10:00:00+00:00",
        )
        self.second = seed.seed_run(
            self.root,
            kind="delivery",
            intention="deliver a teapot",
            created="2026-03-02T10:00:00+00:00",
        )

    def test_the_four_fields_are_the_run_row_in_order(self):
        with environment(**{state.STATE_DIR_VARIABLE: self.root}):
            code, out, _error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_OK)
        with record.store_factory(self.root, read_only=True) as reader:
            expected = [
                f"{row['id']}  {row['kind']}  {row['intention']}  {row['created']}"
                for row in reader.runs()
            ]
        self.assertEqual(out.splitlines(), expected)
        self.assertEqual(len(expected), 2)
        for line in out.splitlines():
            self.assertEqual(len(line.split("  ")), 4)
        self.assertIn("buy a kettle", out)
        self.assertIn("deliver a teapot", out)

    def test_a_redacted_intention_is_what_is_printed(self):
        root = seed.new_root()
        seed.seed_run(root, intention="buy a kettle with password=hunter2")
        with environment(**{state.STATE_DIR_VARIABLE: root}):
            code, out, _error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_OK)
        self.assertNotIn("hunter2", out)
        self.assertIn("***REDACTED***", out)


class DefaultRootTests(unittest.TestCase):
    """R39: an unset variable roots the state below the working directory."""

    def test_an_unset_variable_uses_the_dot_directory_of_the_working_directory(self):
        work = seed.new_root()
        before = sorted(entry.name for entry in REPO_ROOT.iterdir())
        with working_directory(work), environment():
            code, out, _error = invoke(["runs", "list"])
            self.assertEqual(code, errors.EXIT_OK)
            self.assertEqual(out, NO_RUNS_LINE)
            root = state.state_root()
            self.assertEqual(root.resolve(), (work / state.STATE_DIR_NAME).resolve())
            self.assertNotEqual(root.resolve().parent, REPO_ROOT.resolve())
            self.assertFalse((work / state.STATE_DIR_NAME).exists())
            self.assertFalse((work / "achat-cli").exists(), "the bare name is never the default")
            run_id = seed.seed_run(root)
            code, out, _error = invoke(["runs", "list"])
        after = sorted(entry.name for entry in REPO_ROOT.iterdir())
        self.assertEqual(code, errors.EXIT_OK)
        self.assertIn(run_id, out)
        self.assertTrue(state.database_path(work / state.STATE_DIR_NAME).is_file())
        self.assertEqual(after, before, "nothing appeared inside the repository")


class PolicyTests(unittest.TestCase):
    """U-2: ``ACHAT_REQUIRE_0600`` accepts the literal ``1`` and nothing else."""

    def test_any_other_value_is_misuse(self):
        for value in ("0", "yes", "true", "", " 1"):
            with self.subTest(value=value):
                root = seed.new_root() / "absent"
                with environment(
                    **{state.STATE_DIR_VARIABLE: root, state.REQUIRE_0600_VARIABLE: value}
                ):
                    code, out, error = invoke(["runs", "list"])
                self.assertEqual(code, errors.EXIT_USAGE)
                self.assertEqual(out, "")
                self.assertEqual(len(failure_lines(error)), 1)
                self.assertFalse(root.exists(), "the policy is checked before any store is opened")


class ExitCodeTests(unittest.TestCase):
    """U-5: the four codes, and an interrupted watch is 130."""

    def test_the_exit_codes_are_the_ruled_values(self):
        self.assertEqual(errors.EXIT_OK, 0)
        self.assertEqual(errors.EXIT_FAILURE, 1)
        self.assertEqual(errors.EXIT_USAGE, 2)
        self.assertEqual(errors.EXIT_INTERRUPTED, 130)

    def test_an_interrupted_watch_returns_130(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        frames = []

        def interrupt(render, **_kwargs):
            frames.append(render(None))
            raise KeyboardInterrupt

        with environment(**{state.STATE_DIR_VARIABLE: root}):
            with mock.patch.object(monitor, "watch", interrupt):
                code, _out, error = invoke(["status", run_id, "--watch"])
        self.assertEqual(code, errors.EXIT_INTERRUPTED)
        self.assertEqual(failure_lines(error), [])
        self.assertEqual(len(frames), 1, "the loop renders once before the interrupt")
        self.assertIn(run_id, frames[0])
        self.assertIn("Ctrl+C to exit", frames[0])
        self.assertIn("Permissions: ", frames[0])

    def test_a_keyboard_interrupt_anywhere_returns_130(self):
        def interrupt(*_args, **_kwargs):
            raise KeyboardInterrupt

        with environment(**{state.STATE_DIR_VARIABLE: seed.new_root() / "absent"}):
            with mock.patch.dict(cli.COMMANDS, {"runs": interrupt}):
                code, out, error = invoke(["runs", "list"])
        self.assertEqual(code, errors.EXIT_INTERRUPTED)
        self.assertEqual(out, "")
        self.assertEqual(failure_lines(error), [])


if __name__ == "__main__":
    unittest.main()
