"""Permission verdicts, the console line format, and where the log lands.

The rules this module proves, with the row of section 6.2 each one names:

- ``R5``: a fresh root requests ``0600`` on ``state.sqlite3``, ``achat.log``, the
  live transcripts, the rotated archives and the run lock, and ``0700`` on every
  directory, on a filesystem that carries POSIX modes. On ``win32`` or on a
  filesystem that cannot carry them the same fixture must instead read
  ``DEGRADED``: the row degrades, it never skips, and it never claims ``0600``
  for the delivered mount.
- ``R6``/``R36``: a ``DEGRADED`` root emits exactly one ``WARNING: permissions``
  line and exits ``0``, and ``ACHAT_REQUIRE_0600=1`` turns the same invocation
  into one ``ERROR:`` line and exit ``1``. A root that states world access is
  the shape the delivered ``/mnt/c`` mount reports, so ``R36`` asserts the
  **absence** of POSIX-mode confidentiality there, never its presence.
- ``R41``: an unmeasurable root prints ``Permissions: UNMEASURED`` with one
  ``WARNING:`` and exits ``0``; the fatal flag promotes ``DEGRADED`` only.
- ``R40``: the declared console format carries the colon, so a provoked line
  starts with ``WARNING: `` and a refusal with ``ERROR: ``.
- ``R46``: ``achat.log`` lives in the state root, records ``DEBUG`` with
  ``--verbose`` and ``INFO`` without it, the console shows ``WARNING`` and above
  unless ``--verbose`` is given, and no log file appears in the working
  directory. This module owns the logging rows because it already runs the CLI
  in-process and captures both streams.
- ``R33``: a failed transcript capture logs exactly one ``transcript capture``
  warning and never raises, so the run continues.

The CLI is driven in-process with ``ACHAT_STATE_DIR`` set on ``os.environ`` of
the test process, which is what makes both interpreters run the same assertions
without the ``WSLENV`` forwarding a subprocess would need.
"""

import contextlib
import io
import logging
import os
from pathlib import Path
import shutil
import stat as stat_module
import tempfile
import unittest

import support.seed as seed

from achat import LOGGER_NAME, cli
from achat.monitoring import record, state, transcripts, views


def temporary_root(test_case):
    """An isolated state root under the system temporary directory."""

    root = seed.new_root()
    test_case.addCleanup(remove_tree, root)
    return root


def temporary_directory(test_case, prefix="achat-work-"):
    """An isolated working directory, removed after the test."""

    directory = Path(tempfile.mkdtemp(prefix=prefix))
    test_case.addCleanup(remove_tree, directory)
    return directory


def remove_tree(path):
    """Remove a temporary tree, restoring owner modes so it is deletable."""

    for entry in [Path(path)] + sorted(Path(path).rglob("*")):
        try:
            entry.chmod(0o700)
        except OSError:
            pass
    shutil.rmtree(path, ignore_errors=True)


def mode_of(path):
    """The permission bits ``stat`` states for one path."""

    return stat_module.S_IMODE(Path(path).stat().st_mode)


def posix_modes_available():
    """True when this filesystem states back the ``0600`` it is asked for.

    The probe answers the question the plan's ``R5`` and ``R36`` rows turn on:
    the ``/mnt/c`` 9p mount and ``win32`` cannot carry a POSIX mode, so the mode
    assertions are replaced there by the ``DEGRADED`` verdict they would produce.
    """

    directory = Path(tempfile.mkdtemp(prefix="achat-mode-probe-"))
    try:
        probe = directory / "probe"
        probe.write_bytes(b"")
        try:
            probe.chmod(0o600)
        except OSError:
            return False
        return mode_of(probe) == 0o600
    finally:
        shutil.rmtree(directory, ignore_errors=True)


def run_cli(argv, root=None, require_0600=None):
    """Run the product CLI in-process; return (code, stdout, stderr)."""

    managed = (state.STATE_DIR_VARIABLE, state.REQUIRE_0600_VARIABLE)
    saved = {name: os.environ.get(name) for name in managed}
    out, err = io.StringIO(), io.StringIO()
    try:
        if root is not None:
            os.environ[state.STATE_DIR_VARIABLE] = str(root)
        else:
            os.environ.pop(state.STATE_DIR_VARIABLE, None)
        if require_0600 is None:
            os.environ.pop(state.REQUIRE_0600_VARIABLE, None)
        else:
            os.environ[state.REQUIRE_0600_VARIABLE] = require_0600
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv))
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
        logging.getLogger(LOGGER_NAME).handlers.clear()
    return code, out.getvalue(), err.getvalue()


def lines_starting(text, prefix):
    """The lines of ``text`` that start with ``prefix``, in order."""

    return [line for line in text.splitlines() if line.startswith(prefix)]


def seeded_root(test_case, world_readable=False):
    """A root with a live transcript, a rotated archive and one passed attempt."""

    root = temporary_root(test_case)
    run_id = seed.seed_run(root)
    _, ordinal = seed.seed_attempt(
        root, run_id, "Fetch", status="passed", result="ok", transcript=[{"text": "hello"}]
    )
    _, other_ordinal = seed.seed_attempt(root, run_id, "Parse", status="passed", result="ok")
    oversized = transcripts.transcript_path(root, run_id, "Parse", other_ordinal, create=True)
    oversized.write_bytes(b"x" * 500)
    with record.store_factory(root, read_only=True) as store:
        protected = views.protected_attempts(store)
    transcripts.rotate(root, protected=protected, max_bytes=100)
    if world_readable:
        root.chmod(0o777)
    return root, run_id


class RequestedModesTests(unittest.TestCase):
    def test_a_fresh_root_requests_owner_only_modes(self):
        root, run_id = seeded_root(self)
        posix = posix_modes_available()

        code, out, err = run_cli(["--verbose", "runs", "list"], root=root)

        self.assertEqual(code, 0)
        warnings = lines_starting(err, "WARNING: ")
        if posix:
            self.assertEqual(
                warnings, [], "a private root on a POSIX filesystem warns about nothing"
            )
        else:
            self.assertEqual(len(warnings), 1, "a root that cannot carry modes warns exactly once")
            self.assertTrue(warnings[0].startswith("WARNING: permissions"))

        with seed.hold_lock(root, run_id) as acquired:
            self.assertTrue(acquired)
            entries = [
                (entry, entry.relative_to(root).as_posix())
                for entry in sorted(root.rglob("*"))
            ]
            lock_mode = mode_of(state.lock_path(root, run_id))

        modes = {relative: mode_of(entry) for entry, relative in entries}
        self.assertIn("state.sqlite3", modes)
        self.assertIn("achat.log", modes)
        if not posix:
            self.assertEqual(
                state.measure_permissions(root),
                state.PERMISSIONS_DEGRADED,
                "a filesystem without POSIX modes reads DEGRADED, never ENFORCED and never 0600",
            )
            return
        for entry, relative in entries:
            with self.subTest(path=relative):
                self.assertEqual(mode_of(entry), 0o700 if entry.is_dir() else 0o600)
        self.assertEqual(lock_mode, 0o600)
        self.assertTrue(
            any(relative.endswith(".jsonl") for relative in modes), "a live transcript is present"
        )
        self.assertTrue(
            any(relative.endswith(".gz") for relative in modes), "an archive is present"
        )
        self.assertEqual(state.measure_permissions(root), state.PERMISSIONS_ENFORCED)


class DegradedVerdictTests(unittest.TestCase):
    def test_a_world_readable_root_warns_once_and_exits_zero(self):
        root, run_id = seeded_root(self, world_readable=True)

        code, out, err = run_cli(["status", run_id], root=root)

        self.assertEqual(code, 0)
        self.assertEqual(state.measure_permissions(root), state.PERMISSIONS_DEGRADED)
        warnings = lines_starting(err, "WARNING: ")
        self.assertEqual(len(warnings), 1, "exactly one warning line per invocation")
        self.assertTrue(warnings[0].startswith("WARNING: permissions"))
        self.assertIn("Permissions: DEGRADED", out)
        self.assertEqual(lines_starting(err, "ERROR: "), [])

    def test_require_0600_promotes_degraded_to_an_error(self):
        root, run_id = seeded_root(self, world_readable=True)

        code, out, err = run_cli(["status", run_id], root=root, require_0600="1")

        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("WARNING: permissions"), "the reason stays visible")
        self.assertEqual(len(lines_starting(err, "ERROR: ")), 1)
        self.assertNotIn(str(root), err, "a failure line never names a local path")
        for line in out.splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), 80)

    def test_require_0600_accepts_only_one(self):
        root, _ = seeded_root(self)
        for value in ("0", "yes", "true", ""):
            with self.subTest(value=value):
                code, out, err = run_cli(["runs", "list"], root=root, require_0600=value)
                self.assertEqual(code, 2, "any other value is misuse, so a typo cannot silence it")
                self.assertEqual(out, "")
                self.assertEqual(len(lines_starting(err, "ERROR: ")), 1)


class UnmeasuredVerdictTests(unittest.TestCase):
    def test_an_unmeasurable_root_degrades_and_exits_zero(self):
        root, run_id = seeded_root(self)
        if not posix_modes_available():
            self.assertEqual(
                state.measure_permissions(root),
                state.PERMISSIONS_DEGRADED,
                "win32 states DEGRADED by definition, so no root is ever UNMEASURED there",
            )
            return
        root.chmod(0o500)
        try:
            verdict = state.measure_permissions(root)
            code, out, err = run_cli(["status", run_id], root=root)
        finally:
            root.chmod(0o700)

        self.assertEqual(verdict, state.PERMISSIONS_UNMEASURED)
        self.assertEqual(code, 0, "a read verb never fails because it could not measure")
        self.assertIn("Permissions: UNMEASURED", out)
        self.assertIn("Fetch  passed  attempt 1", out, "the run is still reported")
        self.assertEqual(len(lines_starting(err, "WARNING: permissions")), 1)
        self.assertEqual(lines_starting(err, "ERROR: "), [])

    def test_the_fatal_flag_promotes_degraded_only(self):
        root, run_id = seeded_root(self)
        if not posix_modes_available():
            self.assertEqual(
                state.measure_permissions(root),
                state.PERMISSIONS_DEGRADED,
                "without POSIX modes every root is DEGRADED, which the flag does promote",
            )
            code, _, _ = run_cli(["status", run_id], root=root, require_0600="1")
            self.assertEqual(code, 1)
            return
        root.chmod(0o500)
        try:
            code, out, err = run_cli(["status", run_id], root=root, require_0600="1")
        finally:
            root.chmod(0o700)

        self.assertEqual(code, 0)
        self.assertIn("Permissions: UNMEASURED", out)
        self.assertEqual(lines_starting(err, "ERROR: "), [])

    def test_an_absent_root_reports_nothing_and_no_verdict(self):
        parent = temporary_directory(self)
        absent = parent / "absent"

        code, out, err = run_cli(["runs", "list"], root=absent)

        self.assertEqual(code, 0)
        self.assertEqual(out, "No runs.\n")
        self.assertNotIn("Permissions:", out)
        self.assertFalse(absent.exists(), "a read verb never creates the state root")


class ConsoleFormatTests(unittest.TestCase):
    def test_the_declared_format_carries_the_colon(self):
        self.assertEqual(cli.CONSOLE_FORMAT, "%(levelname)s: %(message)s")
        self.assertEqual(cli.FILE_FORMAT, "%(asctime)s %(levelname)s %(name)s %(message)s")

    def test_warning_and_error_lines_carry_the_colon(self):
        """``R40``: one invocation provokes the permission warning and the refusal.

        The mutating verbs measure the root before the token preflight, which is
        ``stat`` only and therefore still precedes every ``Store``, so a
        ``DEGRADED`` root plus a tokenless ``stop`` produce both lines at once.
        """

        root, run_id = seeded_root(self, world_readable=True)

        refusal_code, refusal_out, refusal_err = run_cli(["stop", run_id], root=root)

        self.assertEqual(refusal_code, 1)
        self.assertEqual(refusal_out, "")
        self.assertTrue(refusal_err.startswith("WARNING: permissions"))
        self.assertEqual(len(lines_starting(refusal_err, "WARNING: permissions")), 1)
        self.assertEqual(len(lines_starting(refusal_err, "ERROR: ")), 1)
        self.assertNotIn("\t", refusal_err)


class LogRoutingTests(unittest.TestCase):
    def test_verbose_writes_debug_and_the_quiet_run_writes_info(self):
        root, _ = seeded_root(self)

        verbose_code, _, verbose_err = run_cli(["--verbose", "runs", "list"], root=root)
        self.assertTrue(state.log_path(root).is_file(), "the log lives in the state root")
        first = state.log_path(root).read_text(encoding="utf-8")
        quiet_code, _, quiet_err = run_cli(["runs", "list"], root=root)
        second = state.log_path(root).read_text(encoding="utf-8")

        self.assertEqual((verbose_code, quiet_code), (0, 0))
        self.assertTrue(
            any(" DEBUG " in line and "verb=runs" in line for line in first.splitlines()),
            "the log records DEBUG when --verbose is given",
        )
        added = second[len(first) :].splitlines()
        self.assertTrue(any(" INFO " in line for line in added), "a quiet run still logs at INFO")
        self.assertTrue(
            lines_starting(verbose_err, "DEBUG: "),
            "--verbose lifts the console to DEBUG, which is what makes it assertable",
        )
        for line in verbose_err.splitlines():
            with self.subTest(line=line):
                self.assertTrue(line.startswith(("DEBUG: ", "INFO: ", "WARNING: ")))
        for line in quiet_err.splitlines():
            with self.subTest(line=line):
                self.assertTrue(
                    line.startswith("WARNING: "),
                    "the console shows WARNING and above unless --verbose",
                )

    def test_no_log_file_appears_in_the_working_directory(self):
        work = temporary_directory(self)
        previous = os.getcwd()
        try:
            os.chdir(work)
            code, out, err = run_cli(["runs", "list"])
            entries = sorted(entry.name for entry in work.iterdir())
        finally:
            os.chdir(previous)

        self.assertEqual(code, 0)
        self.assertEqual(out, "No runs.\n")
        self.assertEqual(entries, [], "no achat.log and no state root in the working directory")
        self.assertFalse((work / "achat.log").exists())
        self.assertFalse((work / state.STATE_DIR_NAME).exists())
        self.assertEqual(lines_starting(err, "ERROR: "), [])


class CaptureFailureTests(unittest.TestCase):
    def test_a_failed_capture_logs_one_warning_and_never_raises(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        path = transcripts.transcript_path(root, run_id, "Fetch", ordinal, create=True)
        # A directory where the live file belongs is the one obstruction that
        # fails for both interpreters; chmod 0500 is a no-op on the delivered
        # mount and would make the row vacuous there.
        path.mkdir()

        with self.assertLogs(LOGGER_NAME, level="WARNING") as captured:
            self.assertFalse(transcripts.capture(root, run_id, "Fetch", ordinal, {"text": "x"}))

        self.assertEqual(len(captured.records), 1, "capture is best effort and logs once")
        self.assertIn("transcript capture", captured.records[0].getMessage())
        self.assertEqual(captured.records[0].levelname, "WARNING")


if __name__ == "__main__":
    unittest.main()
