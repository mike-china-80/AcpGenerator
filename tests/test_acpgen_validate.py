"""``validate`` (task L2): the four defect classes of section 15.5, offline.

Each finding carries a stable code and the section 5.2 fixed-width ``ERROR``
token in a fixed column, findings are sorted so two runs are byte-identical, and
exactly one summary line comes last. A clean model prints one explicit sentence
and exits 0; findings exit 1; misuse stays ``argparse``'s.

The four seeded defects of the preview are in :data:`SEEDED` below: an
inconsistent business key across the sources of one hub, a column the snapshot
does not hold, a name declared for two object kinds, and a PIT naming an
undeclared hub. Nothing here opens a database: the source is the committed
synthetic snapshot, and the snapshot-less path is a test of its own.
"""

import argparse
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import cli, errors, log, validate  # noqa: E402

METADATA_FIXTURES = TESTS_DIR / "fixtures" / "metadata"
MODEL_FIXTURES = TESTS_DIR / "fixtures" / "models"
GOLDEN = METADATA_FIXTURES / "CDC_VIEW.json"
MODEL_FIXTURE = MODEL_FIXTURES / "acp_model.yaml"

CLEAN_SENTENCE = "acp_model.yaml is consistent: 2 tables, 1 hub, 4 satellites, 1 pit.\n"

SEEDED = """version: 1
source:
  schema: CDC_VIEW
target:
  rdv_schema: RDV
tables:
  - name: CUSTOMER_V
    selected: true
    origin: user
    hubs:
      - name: HUB_CUSTOMER
        business_key: [CUSTOMER_NO]
    links: []
    satellites:
      # A column the snapshot does not hold:
      - name: SAT_CUSTOMER_CDC
        parent: HUB_CUSTOMER
        type: standard
        columns: [FIRST_NAME, BIRTH_PLACE]

  - name: ORDER_LINE_V
    selected: true
    origin: user
    hubs:
      # The same hub, a different business key:
      - name: HUB_CUSTOMER
        business_key: [ORDER_NO]
      # A hub whose name is the name of a satellite:
      - name: SAT_CUSTOMER_CDC
        business_key: [ORDER_NO]
    links:
      - name: LNK_ORDER_LINE
        hubs:
          - {hub: HUB_ORDER, columns: [ORDER_NO]}
    satellites:
      - name: MSAT_ORDER_LINE
        parent: LNK_ORDER_LINE
        type: multi_active
        subsequence: [LINE_NO]
        columns: [QUANTITY]

pits:
  # A PIT over a hub the model does not declare:
  - name: PIT_CUSTOMER
    hub: HUB_MISSING
    satellites: [SAT_CUSTOMER_CDC]
    snapshot: daily
bridges: []
"""

SEEDED_FINDINGS = (
    "ERROR BK_INCONSISTENT  ORDER_LINE_V/HUB_CUSTOMER: ORDER_NO vs CUSTOMER_NO\n"
    "ERROR COLUMN_UNKNOWN  CUSTOMER_V.BIRTH_PLACE is not a column of the snapshot\n"
    "ERROR OBJECT_DUPLICATE  SAT_CUSTOMER_CDC is declared as hub and satellite\n"
    "ERROR PARENT_UNKNOWN  PIT_CUSTOMER names missing hub HUB_MISSING\n"
)

SEEDED_RUN = SEEDED_FINDINGS + "4 findings in 2 tables.\n"

NO_SNAPSHOT_RUN = (
    "No metadata snapshot; column types are not checked.\n"
    "acp_model.yaml is consistent: 2 tables, 1 hub, 4 satellites, 1 pit.\n"
)

TYPE_MODEL = """version: 1
source:
  schema: CDC_VIEW
tables:
  - name: A_V
    selected: true
    origin: user
    hubs:
      - name: HUB_X
        business_key: [X_NO]
    links: []
    satellites: []
  - name: B_V
    selected: true
    origin: user
    hubs:
      - name: HUB_X
        business_key: [X_NO]
    links: []
    satellites: []
"""


def _args(**kwargs):
    values = dict(command="validate", verbose=False)
    values.update(kwargs)
    return argparse.Namespace(**values)


class ValidateTestCase(unittest.TestCase):
    """A temporary workspace with the committed snapshot, and a clean logger."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(GOLDEN, self.root / "metadata" / "CDC_VIEW.json")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_validate(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = validate.run_validate(
                _args(), workspace_root=self.root, log_path=self.root / "acpgen.log"
            )
        return code, out.getvalue()

    def run_cli(self, argv):
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(argv)
        finally:
            log.reset()
        return code, out.getvalue(), err.getvalue()


class CleanModelTests(ValidateTestCase):
    def test_the_committed_model_is_consistent(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        code, out = self.run_validate()
        self.assertEqual(code, 0)
        self.assertEqual(out, CLEAN_SENTENCE)

    def test_the_clean_run_prints_exactly_one_line(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        _, out = self.run_validate()
        self.assertEqual(len(out.splitlines()), 1)
        self.assertTrue(out.startswith("acp_model.yaml is consistent: "))

    def test_a_model_without_a_snapshot_still_reports_the_other_checks(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        code, out = self.run_validate()
        self.assertEqual(code, 0)
        self.assertEqual(out, NO_SNAPSHOT_RUN)

    def test_validate_writes_nothing(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        before = (self.root / "acp_model.yaml").read_bytes()
        self.run_validate()
        self.assertEqual(before, (self.root / "acp_model.yaml").read_bytes())
        self.assertEqual(sorted(path.name for path in self.root.iterdir()),
                         ["acp_model.yaml", "acpgen.log", "metadata"])


class SeededDefectTests(ValidateTestCase):
    def setUp(self):
        super().setUp()
        self.write("acp_model.yaml", SEEDED)

    def test_four_defects_give_four_coded_findings_and_exit_one(self):
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertEqual(out, SEEDED_RUN)

    def test_each_finding_is_one_line_with_the_code_in_its_column(self):
        _, out = self.run_validate()
        findings = out.splitlines()[:-1]
        self.assertEqual(len(findings), 4)
        self.assertEqual(
            [line[6:].split("  ")[0] for line in findings],
            ["BK_INCONSISTENT", "COLUMN_UNKNOWN", "OBJECT_DUPLICATE", "PARENT_UNKNOWN"],
        )
        for line in findings:
            with self.subTest(line=line):
                self.assertEqual(line[:5], "ERROR")
                self.assertEqual(line[5], " ")
                self.assertLessEqual(len(line), validate.presentation.MAX_LINE)

    def test_every_finding_code_is_stable_and_machine_readable(self):
        _, out = self.run_validate()
        for line in out.splitlines()[:-1]:
            with self.subTest(line=line):
                code = line[6:].split("  ")[0]
                self.assertTrue(validate.presentation.CODE_RE.match(code))

    def test_the_summary_is_the_only_last_line(self):
        _, out = self.run_validate()
        lines = out.splitlines()
        self.assertEqual(lines[-1], "4 findings in 2 tables.")
        self.assertEqual([line for line in lines if line.endswith("tables.")], [lines[-1]])

    def test_two_runs_are_byte_identical(self):
        _, first = self.run_validate()
        _, second = self.run_validate()
        self.assertEqual(first, second)

    def test_the_cli_reports_the_same_findings_and_exit_code(self):
        code, out, err = self.run_cli(["validate"])
        self.assertEqual(code, 1)
        self.assertEqual(out, SEEDED_RUN)
        self.assertEqual(err, "")

    def test_a_missing_model_is_one_error_line(self):
        (self.root / "acp_model.yaml").unlink()
        code, out, err = self.run_cli(["validate"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err, "Error: acp_model.yaml is missing.\n")

    def test_no_line_is_longer_than_eighty_columns_or_non_ascii(self):
        _, out = self.run_validate()
        for line in out.splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), 80)
                self.assertEqual(line, line.encode("ascii", "ignore").decode("ascii"))


class BusinessKeyTests(ValidateTestCase):
    def test_a_business_key_column_of_another_type_is_inconsistent(self):
        self.write("acp_model.yaml", TYPE_MODEL)
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        (self.root / "metadata" / "CDC_VIEW.json").write_text(
            '{"snapshot_version": 1, "schema": "CDC_VIEW", "objects": [\n'
            ' {"name": "A_V", "kind": "VIEW", "columns": [\n'
            '  {"name": "X_NO", "data_type": "VARCHAR2(10)", "nullable": false,'
            ' "position": 1}], "constraints": [], "unique_indexes": [],\n'
            '  "lineage": {"active_table": "A_V", "base_tables": [],'
            ' "resolution": "table"}},\n'
            ' {"name": "B_V", "kind": "VIEW", "columns": [\n'
            '  {"name": "X_NO", "data_type": "VARCHAR2(12)", "nullable": false,'
            ' "position": 1}], "constraints": [], "unique_indexes": [],\n'
            '  "lineage": {"active_table": "B_V", "base_tables": [],'
            ' "resolution": "table"}}]}\n',
            encoding="utf-8",
        )
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertEqual(
            out,
            "ERROR BK_INCONSISTENT  B_V/HUB_X.X_NO: VARCHAR2(12) vs VARCHAR2(10)\n"
            "1 finding in 2 tables.\n",
        )

    def test_the_same_hub_fed_by_two_sources_is_not_a_finding(self):
        self.write("acp_model.yaml", TYPE_MODEL)
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        code, out = self.run_validate()
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            "No metadata snapshot; column types are not checked.\n"
            "acp_model.yaml is consistent: 2 tables, 2 hubs, 0 satellites, 0 pits.\n",
        )


class ParentTests(ValidateTestCase):
    def test_a_pit_over_an_undeclared_satellite_is_a_finding(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml", text.replace("satellites: [SAT_CUSTOMER_CDC]", "satellites: [SAT_MISSING]")
        )
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertEqual(
            out,
            "ERROR PARENT_UNKNOWN  PIT_CUSTOMER names missing satellite"
            " SAT_MISSING\n1 finding in 2 tables.\n",
        )

    def test_a_satellite_parent_the_loader_refuses_is_not_a_finding(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace(
                "      - name: SAT_CUSTOMER_CDC\n        parent: HUB_CUSTOMER",
                "      - name: SAT_CUSTOMER_CDC\n        parent: LNK_ORDER_PRODUCT",
            ),
        )
        code, out, err = self.run_cli(["validate"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Error: satellite SAT_CUSTOMER_CDC names no hub or link", err)


class DuplicateTests(ValidateTestCase):
    def test_a_hub_named_like_a_satellite_is_a_finding(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace(
                "    hubs: []\n    links:\n      - name: LNK_ORDER_PRODUCT",
                "    hubs:\n      - name: SAT_CUSTOMER_CDC\n        business_key: [ORDER_NO]\n"
                "    links:\n      - name: LNK_ORDER_PRODUCT",
            ),
        )
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertEqual(
            out,
            "ERROR OBJECT_DUPLICATE  SAT_CUSTOMER_CDC is declared as hub and"
            " satellite\n1 finding in 2 tables.\n",
        )


class ColumnTests(ValidateTestCase):
    def test_an_unknown_link_column_is_a_finding(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("{hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}",
                         "{hub: HUB_PRODUCT, columns: [PRODUCT_ID]}"),
        )
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertEqual(
            out,
            "ERROR COLUMN_UNKNOWN  ORDER_LINE_V.PRODUCT_ID is not a column of"
            " the snapshot\n1 finding in 2 tables.\n",
        )


class StructuralTests(ValidateTestCase):
    def test_a_model_the_loader_refuses_is_one_error_line_not_a_finding(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("        type: multi_active\n        subsequence: [LINE_NO]",
                         "        type: unknown_kind\n        subsequence: [LINE_NO]"),
        )
        code, out, err = self.run_cli(["validate"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertIn("unknown type", err)
        self.assertNotIn("ERROR", err)

    def test_misuse_stays_argparse(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        code, out, err = self.run_cli(["validate", "--nope"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("usage: acpgen", err)
        self.assertIn("acpgen: error:", err)

    def test_the_refusal_of_a_missing_model_is_coded(self):
        with self.assertRaises(errors.ModelError) as raised:
            validate.run_validate(
                _args(), workspace_root=self.root, log_path=self.root / "acpgen.log"
            )
        self.assertEqual(raised.exception.code, "VALIDATE_MODEL_MISSING")
        self.assertEqual(raised.exception.exit_code, 1)


if __name__ == "__main__":
    unittest.main()
