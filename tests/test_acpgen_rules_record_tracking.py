"""Record-tracking satellites (task L4): the delete and reappearance cycle.

What this module proves, and what it does not:

- ``IS_DELETED`` is ``'Y'`` when the model's ``cdc.operation_column`` holds one
  of the model's ``cdc.delete_values`` and ``'N'`` otherwise - **both** the
  column name and the values come from the model, so nothing is hard-coded in
  the generator: renaming the operation column or changing the delete value
  changes the generated SQL and leaves the old name absent;
- the reappearance of a key after a delete inserts a second row with ``'N'``, so
  the delete history is readable without an update;
- a re-run of an unchanged batch inserts nothing, and the physical guard is the
  object's whole primary key ``(HK, LOAD_DTS)``;
- the table is ``HK, LOAD_DTS, IS_DELETED, RECORD_SOURCE`` with that key, and its
  ghost row carries ``'N'``;
- the artifact obeys the width, ASCII, bind-only and credential rules.

**Blocked, not proven here:** ``BLK-ORACLE-06`` - the statement executed on a
real CDC batch. The decision table below mirrors the predicate of the golden
SQL; the goldens are the accepted offline substitute of section 15.7.
"""

import argparse
import contextlib
import io
import json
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

from acpgen import cli, errors, generate, log, model, rules, sqlgen  # noqa: E402

GOLDEN = TESTS_DIR / "fixtures" / "golden" / "satellites"
FIXTURE_MODEL = TESTS_DIR / "fixtures" / "models" / "acp_model.yaml"
METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"

RTS = "RTS_CUSTOMER"
ESAT = "ESAT_ORDER_PRODUCT"
MSAT = "MSAT_ORDER_PRODUCT_LINE"
PARENT_HK = "HK_CUSTOMER"

DDL_SATELLITES = "ddl/30_satellites.sql"
RTS_LOAD = f"load/{RTS}.sql"
MANIFEST = "manifest.json"


def flag_of(operation, delete_values=("D",)):
    """Mirror of the generated ``CASE`` expression of one operation."""

    return "Y" if operation in tuple(delete_values) else "N"


def inserts_flag(flag, current_flag):
    """Mirror of the ``WHERE`` predicate of the generated statement."""

    return current_flag is None or current_flag != flag


class SatelliteTestCase(unittest.TestCase):
    """A temporary workspace with the committed snapshot and model."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(METADATA, self.root / "metadata" / "CDC_VIEW.json")
        shutil.copyfile(FIXTURE_MODEL, self.root / "acp_model.yaml")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def write_model_text(self, text):
        (self.root / "acp_model.yaml").write_text(text, encoding="utf-8")

    def model_text(self):
        return (self.root / "acp_model.yaml").read_text(encoding="utf-8")

    def args(self, **kwargs):
        values = dict(command="generate", target="all", out="out", verbose=False)
        values.update(kwargs)
        return argparse.Namespace(**values)

    def run_generate(self, **kwargs):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = generate.run_generate(
                self.args(**kwargs),
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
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

    def tree(self, name="out"):
        base = self.root / name
        if not base.exists():
            return {}
        return {
            path.relative_to(base).as_posix(): path.read_bytes()
            for path in sorted(base.rglob("*"))
            if path.is_file()
        }

    def text(self, relative, name="out"):
        return (self.root / name / relative).read_text(encoding="ascii")

    def statements(self, relative):
        return [
            line
            for line in self.text(relative).splitlines()
            if not line.startswith("--")
        ]


class RuleShapeTests(unittest.TestCase):
    """The record-tracking record of the shared rule table."""

    def test_the_rule_compares_the_operation(self):
        rule = rules.SATELLITE_LOAD_RULES[model.SATELLITE_RECORD_TRACKING]
        self.assertEqual(rule.compare, rules.COMPARE_OPERATION)
        self.assertEqual(rule.key_columns, ("hash_key", "load_dts"))
        self.assertEqual(rule.sql_template, rules.SQL_TEMPLATE_RECORD_TRACKING)
        self.assertEqual(rule.strategy, rules.STRATEGY_INSERT_MISSING)

    def test_the_record_shape_of_l3_is_unchanged(self):
        rule = rules.SATELLITE_LOAD_RULES[model.SATELLITE_RECORD_TRACKING]
        self.assertEqual(tuple(rule.__dataclass_fields__), rules.RULE_FIELDS)
        self.assertEqual(len(rules.RULE_FIELDS), 7)
        self.assertEqual(
            tuple(rules.LOAD_RULES),
            (rules.KIND_HUB, rules.KIND_LINK, rules.KIND_SATELLITE),
        )

    def test_a_record_tracking_satellite_needs_no_attribute_column(self):
        current = model.Model.from_mapping(
            {
                "version": 1,
                "source": {"schema": "CDC_VIEW"},
                "tables": [
                    {
                        "name": "CUSTOMER_V",
                        "selected": True,
                        "hubs": [
                            {"name": "HUB_CUSTOMER",
                             "business_key": ["CUSTOMER_NO"]}
                        ],
                        "satellites": [
                            {"name": RTS, "parent": "HUB_CUSTOMER",
                             "type": model.SATELLITE_RECORD_TRACKING}
                        ],
                    }
                ],
            }
        )
        found = [item.name for item in sqlgen.objects(current)]
        self.assertEqual(found, ["HUB_CUSTOMER", RTS])


class GenerateTests(SatelliteTestCase):
    """The pattern reaches DDL and load through the shared satellite iteration."""

    def test_the_model_generates_and_holds_the_record_tracking_satellite(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        self.assertIn(RTS, out)
        self.assertTrue((self.root / "out" / RTS_LOAD).is_file())

    def test_the_manifest_names_the_shared_satellite_artifact(self):
        self.run_generate()
        manifest = json.loads(self.text(MANIFEST))
        entries = [item for item in manifest["objects"] if item["name"] == RTS]
        # T7 re-pin: one run writes the three phases, so the object is named by
        # its DDL group file, its own load file and its own data flow.
        self.assertEqual(
            sorted(entry["artifact"] for entry in entries),
            sorted([DDL_SATELLITES, RTS_LOAD, f"odt/dataflows/{RTS}.py"]),
        )
        self.assertEqual({entry["kind"] for entry in entries}, {"satellite"})
        self.assertEqual(
            [entry["phase"] for entry in entries], ["ddl", "load", "odt"]
        )

    def test_the_golden_file_is_reproduced(self):
        self.run_generate()
        self.assertEqual(
            self.text(RTS_LOAD), (GOLDEN / RTS_LOAD).read_text(encoding="ascii")
        )


class DdlTests(SatelliteTestCase):
    """The section 10.2 column set of the pattern."""

    def setUp(self):
        super().setUp()
        self.run_generate(target="ddl")
        self.ddl = self.text(DDL_SATELLITES)

    def test_the_table_carries_the_parent_key_and_the_flag(self):
        block = self.ddl.split(f"CREATE TABLE RDV.{RTS} (")[1].split(");")[0]
        declared = [
            line.strip().rstrip(",").split(" ")[0]
            for line in block.split("  CONSTRAINT")[0].splitlines()
            if line.strip()
        ]
        self.assertEqual(
            declared, [PARENT_HK, "LOAD_DTS", "IS_DELETED", "RECORD_SOURCE"]
        )

    def test_the_key_is_the_hash_key_and_load_dts(self):
        self.assertIn(
            f"  CONSTRAINT PK_{RTS} PRIMARY KEY ({PARENT_HK}, LOAD_DTS)", self.ddl
        )

    def test_the_flag_is_a_one_character_not_null_column(self):
        self.assertIn("  IS_DELETED CHAR(1) NOT NULL,", self.ddl)

    def test_the_ghost_row_is_not_deleted(self):
        ghost = self.ddl.split(f"INSERT INTO RDV.{RTS} (")[1].split(";")[0]
        self.assertIn("'N' AS IS_DELETED,", ghost)
        self.assertIn("'GHOST' AS RECORD_SOURCE", ghost)
        self.assertIn("TIMESTAMP '1900-01-01 00:00:00' AS LOAD_DTS,", ghost)


class LoadTests(SatelliteTestCase):
    """The flag is the operation, and the operation comes from the model."""

    def setUp(self):
        super().setUp()
        self.run_generate(target="load")
        self.sql = self.text(RTS_LOAD)
        self.lines = self.statements(RTS_LOAD)
        self.body = "\n".join(self.lines)

    def test_the_flag_is_read_from_the_model_operation_column(self):
        self.assertIn("    CASE WHEN c.CDC_OP IN ('D')", self.body)
        self.assertIn("      THEN 'Y' ELSE 'N' END", self.body)
        self.assertIn("      AS IS_DELETED", self.body)

    def test_the_operation_column_is_not_hard_coded(self):
        text = self.model_text().replace(
            "operation_column: CDC_OP       # I / U / D",
            "operation_column: OP_CODE",
        )
        self.write_model_text(text)
        self.run_generate(target="load", out="renamed")
        renamed = self.text(RTS_LOAD, "renamed")
        self.assertIn("    CASE WHEN c.OP_CODE IN ('D')", renamed)
        self.assertNotIn("CDC_OP", renamed)

    def test_the_delete_values_come_from_the_model(self):
        text = self.model_text().replace("delete_values: [D]", "delete_values: [X]")
        self.write_model_text(text)
        self.run_generate(target="load", out="renamed")
        self.assertIn(
            "    CASE WHEN c.CDC_OP IN ('X')",
            self.text(RTS_LOAD, "renamed"),
        )

    def test_the_latest_event_of_the_batch_decides(self):
        self.assertEqual(self.lines.count("  WHERE l.RN = 1"), 2)
        self.assertEqual(self.lines.count(f"      PARTITION BY b.{PARENT_HK}"), 2)

    def test_the_flag_is_compared_with_the_latest_stored_state(self):
        self.assertIn("  OR k.IS_DELETED <> e.IS_DELETED)", self.lines)
        self.assertIn(f"  k.{PARENT_HK} IS NULL", self.lines)

    def test_the_insert_is_guarded_on_the_whole_primary_key(self):
        self.assertIn(f"    WHERE t.{PARENT_HK} = e.{PARENT_HK}", self.lines)
        self.assertIn("      AND t.LOAD_DTS = e.CDC_TS);", self.lines)

    def test_the_statement_never_updates_or_deletes(self):
        for line in self.lines:
            upper = line.upper()
            with self.subTest(line=line):
                self.assertNotIn("UPDATE ", upper)
                self.assertNotIn("DELETE ", upper)
                self.assertNotIn("MERGE", upper)
                self.assertNotIn("SYSDATE", upper)
                self.assertNotIn("SYSTIMESTAMP", upper)

    def test_the_prologue_states_the_delete_contract(self):
        self.assertIn("record-tracking satellite", self.sql)
        self.assertIn(
            "-- One row per hash key and change: IS_DELETED is Y on a CDC delete and",
            self.sql,
        )


class DeleteCycleTests(unittest.TestCase):
    """Insert, delete, reappearance and a re-run, as a table.

    This mirrors the ``CASE`` and the ``WHERE`` of the generated statement.
    Running it needs a database (``BLK-ORACLE-06``).
    """

    def test_an_insert_records_n(self):
        self.assertEqual(flag_of("I"), "N")

    def test_a_cdc_delete_records_y(self):
        self.assertEqual(flag_of("D"), "Y")

    def test_an_update_keeps_n(self):
        self.assertEqual(flag_of("U"), "N")

    def test_the_delete_value_is_the_model_value(self):
        self.assertEqual(flag_of("D", ("X",)), "N")
        self.assertEqual(flag_of("X", ("X",)), "Y")

    def test_the_first_row_of_a_key_is_always_inserted(self):
        self.assertTrue(inserts_flag("N", None))

    def test_a_repeated_state_inserts_nothing(self):
        self.assertFalse(inserts_flag("N", "N"))
        self.assertFalse(inserts_flag("Y", "Y"))

    def test_a_change_of_state_inserts(self):
        self.assertTrue(inserts_flag("Y", "N"))
        self.assertTrue(inserts_flag("N", "Y"))

    def test_the_delete_and_reappearance_cycle(self):
        stored = None
        rows = []
        for operation in ("I", "I", "D", "D", "I"):
            flag = flag_of(operation)
            if inserts_flag(flag, stored):
                rows.append(flag)
                stored = flag
        self.assertEqual(rows, ["N", "Y", "N"])

    def test_a_re_run_of_an_unchanged_batch_inserts_nothing(self):
        stored = "Y"
        for operation in ("D", "D"):
            with self.subTest(operation=operation):
                self.assertFalse(inserts_flag(flag_of(operation), stored))


class PresentationTests(SatelliteTestCase):
    """Width, ASCII, binds and credentials."""

    def setUp(self):
        super().setUp()
        self.run_generate()

    def test_no_line_of_a_new_artifact_is_wider_than_eighty_columns(self):
        for line in self.text(RTS_LOAD).splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), 80)

    def test_every_new_artifact_is_plain_ascii(self):
        for character in self.text(RTS_LOAD):
            with self.subTest(character=character):
                self.assertTrue(0x20 <= ord(character) <= 0x7E or character == "\n")

    def test_the_load_file_binds_every_value(self):
        body = "\n".join(self.statements(RTS_LOAD))
        for name in (":batch_scn", ":watermark_ts", ":watermark_scn",
                     ":overlap_seconds", ":record_source"):
            with self.subTest(name=name):
                self.assertIn(name, body)

    def test_no_credential_key_reaches_the_output_tree(self):
        for relative, data in self.tree().items():
            text = data.decode("ascii")
            for needle in ("password", "PASSWORD", "passwd", "secret", "token"):
                with self.subTest(relative=relative, needle=needle):
                    self.assertNotIn(needle, text)

    def test_the_three_patterns_are_generated_together(self):
        names = set(self.tree())
        for name in (RTS_LOAD, f"load/{MSAT}.sql", f"load/{ESAT}.sql"):
            with self.subTest(name=name):
                self.assertIn(name, names)


if __name__ == "__main__":
    unittest.main()
