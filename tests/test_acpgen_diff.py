"""`acpgen diff`: the drift report of Part B sections 5, 5.2 and 8 (task L6).

What this module proves, offline:

- a clean workspace prints exactly ``No drift.`` and exits 0;
- a drifted one prints the **full** report first and exits 1, and that report is
  byte-for-byte the committed golden of one model and one snapshot carrying a
  ``+``, a ``-`` and two ``~`` findings;
- every report line carries its marker in a fixed column, the object, the field
  and a reason phrase in the pinned order ``marker, object, field, reason``
  (section 5.2 item 11), is plain ASCII, and is at most 80 columns wide;
- misuse stays argparse (exit 2, the verbatim ``usage:``/``acpgen: error:``
  pair, nothing on stdout), a missing input refuses with one ``Error:`` line and
  exit 1, and a snapshot of another schema refuses as well;
- the command writes nothing at all - not ``out/``, not ``acpgen.log`` - and no
  credential of a ``conn.yaml`` beside it reaches the report;
- two runs print the same bytes and the environment changes nothing.

**The console seam.** `orchestration/backends.py` (`run_acp`) maps exit 1 to the
step status ``failed`` and prints ``acpgen exited with code 1. Check for partial
effects.`` A drift run is a healthy tree reporting drift (plan decision OD-13 a):
this command has no write path, so that status is never a partial effect.
"""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import cli, diff, errors, log, model, presentation, snapshot  # noqa: E402
from orchestration import backends  # noqa: E402

BV = TESTS_DIR / "fixtures" / "golden" / "bv"
BV_MODEL = BV / "acp_model.yaml"
BV_METADATA = BV / "metadata" / "CDC_VIEW.json"
DRIFT = BV / "drift"
DRIFT_MODEL = DRIFT / "acp_model.yaml"
DRIFT_METADATA = DRIFT / "metadata" / "CDC_VIEW.json"
DRIFT_GOLDEN = BV / "drift.txt"

CLEAN = "No drift."
SUMMARY = "Drift: 4."
SENTINEL = "s3nt1nel-l6-value"


class DiffTestCase(unittest.TestCase):
    """A temporary workspace with one model and one metadata snapshot."""

    model_fixture = BV_MODEL
    metadata_fixture = BV_METADATA

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(
            self.metadata_fixture, self.root / "metadata" / "CDC_VIEW.json"
        )
        shutil.copyfile(self.model_fixture, self.root / "acp_model.yaml")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def run_cli(self, argv, environ=None):
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                if environ is None:
                    code = cli.main(argv)
                else:
                    with mock.patch.dict(os.environ, environ, clear=False):
                        code = cli.main(argv)
        finally:
            log.reset()
        return code, out.getvalue(), err.getvalue()

    def dry_diff(self):
        return self.run_cli(["diff"])

    def files(self):
        """Every file of the workspace with its bytes, for a side-effect check."""

        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }

    def snapshot_document(self):
        return json.loads((self.root / "metadata" / "CDC_VIEW.json").read_text("ascii"))

    def write_snapshot(self, document):
        (self.root / "metadata" / "CDC_VIEW.json").write_text(
            json.dumps(document, indent=2, ensure_ascii=True) + "\n", encoding="ascii"
        )

    def write_model(self, text):
        (self.root / "acp_model.yaml").write_text(text, encoding="utf-8")

    def model_text(self):
        return (self.root / "acp_model.yaml").read_text(encoding="utf-8")


class CleanTests(DiffTestCase):
    """A clean tree prints exactly one line and exits 0."""

    def test_a_clean_tree_prints_only_the_empty_state(self):
        code, out, err = self.dry_diff()
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out, CLEAN + "\n")
        self.assertEqual(err, "")

    def test_the_committed_model_has_no_drift_against_its_snapshot(self):
        current = model.load_model(BV_MODEL)
        found = snapshot.Snapshot.load(BV_METADATA)
        self.assertEqual(diff.drift(current, found), ())

    def test_a_snapshot_object_the_model_never_names_is_not_drift(self):
        document = self.snapshot_document()
        extra = dict(document["objects"][0])
        extra["name"] = "ARCHIVE_V"
        document["objects"].append(extra)
        self.write_snapshot(document)
        code, out, _ = self.dry_diff()
        self.assertEqual(code, 0)
        self.assertEqual(out, CLEAN + "\n")

    def test_an_unselected_table_is_not_compared(self):
        self.write_model(
            self.model_text().replace(
                "  - name: ORDER_LINE_V\n    selected: true",
                "  - name: ORDER_LINE_V\n    selected: false",
            )
        )
        document = self.snapshot_document()
        for item in document["objects"]:
            if item["name"] == "ORDER_LINE_V":
                for column in item["columns"]:
                    if column["name"] == "QUANTITY":
                        column["data_type"] = "INTERVAL DAY(2) TO SECOND(6)"
        self.write_snapshot(document)
        code, out, _ = self.dry_diff()
        self.assertEqual(code, 0, out)
        self.assertEqual(out, CLEAN + "\n")


class DriftTests(DiffTestCase):
    """A drifted tree prints the full report, matches the golden, then exits 1."""

    model_fixture = DRIFT_MODEL
    metadata_fixture = DRIFT_METADATA

    def test_the_report_is_the_committed_golden(self):
        code, out, err = self.dry_diff()
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(err, "")
        self.assertEqual(out, DRIFT_GOLDEN.read_text(encoding="ascii"))

    def test_the_report_holds_a_plus_a_minus_and_two_tildes(self):
        _, out, _ = self.dry_diff()
        lines = out.splitlines()
        findings = lines[:-1]
        markers = [line[0] for line in findings]
        self.assertIn(diff.MARKER_ADDED, markers)
        self.assertIn(diff.MARKER_REMOVED, markers)
        self.assertIn(diff.MARKER_CHANGED, markers)
        self.assertEqual(len(findings), 4)
        self.assertEqual(lines[-1], SUMMARY)

    def test_every_line_carries_its_reason_phrase_in_the_pinned_field_order(self):
        findings = diff.drift(
            model.load_model(DRIFT_MODEL),
            snapshot.Snapshot.load(DRIFT_METADATA),
        )
        reasons = {
            diff.REASON_COLUMN_UNMODELLED,
            diff.REASON_COLUMN_MISSING,
            diff.REASON_KEY_NULLABLE,
            diff.REASON_TYPE_REFUSED,
        }
        self.assertEqual({finding.reason for finding in findings}, reasons)
        for finding, text in zip(findings, diff.report_lines(findings)):
            with self.subTest(object=finding.object):
                self.assertEqual(text[0], finding.marker)
                self.assertEqual(text[2:2 + diff.OBJECT_WIDTH].rstrip(), finding.object)
                start = 2 + diff.OBJECT_WIDTH + 1
                self.assertEqual(
                    text[start:start + diff.FIELD_WIDTH].rstrip(), finding.field
                )
                reason_start = start + diff.FIELD_WIDTH + 1
                self.assertEqual(text[reason_start:], finding.reason)
                self.assertLessEqual(len(text), presentation.MAX_LINE)
                self.assertEqual(text, text.encode("ascii", "ignore").decode())

    def test_every_report_line_carries_a_reason_phrase(self):
        _, out, _ = self.dry_diff()
        for line in out.splitlines()[:-1]:
            with self.subTest(line=line[:40]):
                start = 2 + diff.OBJECT_WIDTH + 1 + diff.FIELD_WIDTH + 1
                self.assertTrue(line[start:].strip(), "a finding needs a reason")
                self.assertNotIn("...", line[start:])

    def test_the_report_is_sorted_and_the_summary_is_last(self):
        _, out, _ = self.dry_diff()
        lines = out.splitlines()
        objects = [line[2:2 + diff.OBJECT_WIDTH].strip() for line in lines[:-1]]
        self.assertEqual(objects, sorted(objects))
        self.assertEqual(lines[-1], SUMMARY)
        self.assertEqual(out.count(SUMMARY), 1)

    def test_the_full_report_is_on_stdout_before_the_exit_status(self):
        code, out, _ = self.dry_diff()
        self.assertEqual(code, 1)
        self.assertEqual(len(out.splitlines()), 5)
        self.assertTrue(out.endswith(SUMMARY + "\n"))

    def test_the_report_names_no_credential_of_a_conn_yaml_beside_it(self):
        (self.root / "conn.yaml").write_text(
            "source:\n  dsn: synthetic\n  user: SYNTHETIC\n"
            "  password_env: ACPGEN_PASSWORD_SENTINEL\n"
            f"  password: {SENTINEL}\n",
            encoding="utf-8",
        )
        _, out, err = self.dry_diff()
        for text in (out, err):
            self.assertNotIn(SENTINEL, text)
            self.assertNotIn("password", text)


class SideEffectTests(DiffTestCase):
    """`diff` reads the workspace and writes nothing, not even a log."""

    def test_the_workspace_is_unchanged(self):
        before = self.files()
        self.dry_diff()
        self.assertEqual(self.files(), before)
        self.assertFalse((self.root / "acpgen.log").exists())

    def test_two_runs_print_the_same_bytes(self):
        _, first, _ = self.dry_diff()
        _, second, _ = self.dry_diff()
        self.assertEqual(first, second)

    def test_the_environment_and_the_width_change_nothing(self):
        _, reference, _ = self.dry_diff()
        for changes in (
            {"TERM": "dumb"},
            {"NO_COLOR": "1"},
            {"COLUMNS": "40"},
            {"COLUMNS": "200"},
        ):
            with self.subTest(environ=changes):
                with mock.patch.dict(os.environ, changes, clear=False):
                    _, out, _ = self.run_cli(["diff"])
                self.assertEqual(out, reference)

    def test_no_line_is_wider_than_eighty_columns_or_non_ascii(self):
        _, out, _ = self.run_cli(["diff"])
        for line in out.splitlines():
            with self.subTest(line=line[:20]):
                self.assertLessEqual(len(line), presentation.MAX_LINE)
                self.assertNotIn("\x1b", line)
                self.assertEqual(line, line.encode("ascii", "ignore").decode())


class MisuseTests(DiffTestCase):
    """`diff` takes no option: anything it is given is argparse misuse."""

    def test_an_unknown_option_is_argparse_misuse(self):
        code, out, err = self.run_cli(["diff", "--anything"])
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        # `diff` registers no option of its own, so argparse rejects the token
        # at the top level and prints its own verbatim pair (section 5.2 item 3).
        self.assertTrue(err.startswith("usage: acpgen "), err)
        self.assertIn("acpgen: error: unrecognized arguments: --anything", err)

    def test_a_positional_argument_is_argparse_misuse(self):
        code, out, err = self.run_cli(["diff", "extra"])
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        self.assertIn("unrecognized arguments: extra", err)

    def test_the_parser_declares_no_option_for_diff(self):
        parser = cli.build_parser()
        for action in parser._subparsers._group_actions:
            choices = getattr(action, "choices", {})
            if "diff" not in choices:
                continue
            subparser = choices["diff"]
            flags = [
                option
                for item in subparser._actions
                for option in item.option_strings
                if option not in ("-h", "--help", "--verbose", "--no-verbose")
            ]
            self.assertEqual(flags, [])


class RefusalTests(DiffTestCase):
    """A missing or mismatched input refuses with one `Error:` line and exit 1."""

    def test_a_missing_model_refuses(self):
        (self.root / "acp_model.yaml").unlink()
        code, out, err = self.run_cli(["diff"])
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertEqual(
            err, "Error: acp_model.yaml is missing; run acpgen select first\n"
        )

    def test_a_missing_snapshot_refuses(self):
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        code, out, err = self.run_cli(["diff"])
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertEqual(
            err,
            "Error: metadata/CDC_VIEW.json is missing; run acpgen discover first\n",
        )

    def test_a_snapshot_of_another_schema_refuses(self):
        document = self.snapshot_document()
        document["schema"] = "OTHER_VIEW"
        self.write_snapshot(document)
        code, out, err = self.run_cli(["diff"])
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertIn("holds schema OTHER_VIEW", err)

    def test_a_malformed_model_refuses(self):
        self.write_model("version: 1\ntables: not a list\n")
        code, out, err = self.run_cli(["diff"])
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "), err)


class SeamTests(unittest.TestCase):
    """The frozen console seam records a drift run as `failed`, never as effects.

    The child is never spawned: ``subprocess.run`` is replaced, so this proves
    the recorded line without running anything (plan decision OD-13 a).
    """

    SEAM_LINE = "acpgen exited with code 1. Check for partial effects."

    def test_a_drift_exit_records_the_seam_line_verbatim(self):
        recorded = []

        class Result:
            returncode = 1

        def fake_run(argv, **kwargs):
            recorded.append((argv, kwargs))
            return Result()

        with mock.patch.object(backends.subprocess, "run", fake_run):
            status, message = backends.run_acp(
                Path.cwd(), ["diff"], executable="acpgen"
            )
        self.assertEqual(status, "failed")
        self.assertEqual(message, self.SEAM_LINE)
        self.assertEqual(recorded[0][0], ["acpgen", "diff"])

    def test_the_seam_line_is_the_one_the_module_builds(self):
        source = (
            REPO_ROOT / "orchestration" / "backends.py"
        ).read_text(encoding="utf-8")
        self.assertIn(
            'f"acpgen exited with code {result.returncode}. Check for partial'
            ' effects."',
            source,
        )


class ExitCodeTests(DiffTestCase):
    """`0` clean, `1` drift, `2` misuse - the contract of section 5."""

    def test_the_three_statuses_are_the_contract(self):
        code, _, _ = self.run_cli(["diff"])
        self.assertEqual(code, 0)
        code, _, _ = self.run_cli(["diff", "--bogus"])
        self.assertEqual(code, 2)
        self.assertEqual(errors.EXIT_OK, 0)
        self.assertEqual(errors.EXIT_FAILURE, 1)
        self.assertEqual(errors.EXIT_USAGE, 2)

    def test_a_keyboard_interrupt_is_the_interrupted_status(self):
        with mock.patch.object(diff, "_snapshot", side_effect=KeyboardInterrupt):
            code, _, _ = self.run_cli(["diff"])
        self.assertEqual(code, errors.EXIT_INTERRUPTED)


if __name__ == "__main__":
    unittest.main()
