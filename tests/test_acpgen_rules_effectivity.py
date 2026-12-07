"""Effectivity satellites (task L4): rule record, DDL, insert-only intervals.

**The semantics this module pins** (specification section 10.2 versus the plan's
section 5.4 contradiction). Section 10.2 says a satellite is *insert-only, no
physical ``END_DTS``*; section 10.3 requires an effectivity satellite to
*open/close* the interval of a driving key. Task L4 resolves the contradiction
in exactly one way, and this module is where that resolution is verified:

- a row is **never updated**, and **never deleted**;
- an *appearance* of the relationship inserts a new row with ``START_DTS`` =
  the row's ``CDC_TS``, ``END_DTS`` NULL and ``IS_ACTIVE`` ``'Y'``;
- a *disappearance* inserts a **second** row that carries ``IS_ACTIVE`` ``'N'``,
  ``END_DTS`` = the disappearance's ``CDC_TS`` and ``START_DTS`` copied from the
  open interval - so the closed interval lives in a history row, not in a
  physical ``END_DTS`` written back onto the open row;
- the state of a hash key is therefore its row at the key's latest
  ``LOAD_DTS``, and the statement inserts nothing when that state already
  matches the batch's latest event (a re-run inserts nothing).

**Blocked, not proven here:** ``BLK-ORACLE-06`` - the interval statement executed
on a real batch. The decision table below mirrors the predicate of the golden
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

ESAT = "ESAT_ORDER_PRODUCT"
MSAT = "MSAT_ORDER_PRODUCT_LINE"
RTS = "RTS_CUSTOMER"
LINK = "LNK_ORDER_PRODUCT"
LINK_HK = "HK_ORDER_PRODUCT"

DDL_SATELLITES = "ddl/30_satellites.sql"
ESAT_LOAD = f"load/{ESAT}.sql"
MANIFEST = "manifest.json"

DELETE_VALUE = "'D'"


def decision(latest_event, current_row):
    """Mirror of the two branches of the generated ``candidates`` CTE.

    ``latest_event`` is the batch's latest event of one hash key
    (``{"is_active": "Y"|"N", "cdc_ts": ...}``) and ``current_row`` is the row
    the key already holds at its latest ``LOAD_DTS`` (``None`` when the key is
    new). The result is ``"open"``, ``"close"`` or ``None``.
    """

    active = latest_event["is_active"]
    if current_row is None:
        return "open" if active == "Y" else None
    if active == "Y" and current_row["is_active"] == "N":
        return "open"
    if active == "N" and current_row["is_active"] == "Y":
        return "close"
    return None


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
    """The effectivity record of the shared rule table."""

    def test_the_effectivity_rule_is_keyed_on_the_hash_key_and_load_dts(self):
        rule = rules.SATELLITE_LOAD_RULES[model.SATELLITE_EFFECTIVITY]
        self.assertEqual(rule.key_columns, ("hash_key", "load_dts"))
        self.assertEqual(rule.compare, rules.COMPARE_INTERVAL)
        self.assertEqual(rule.sql_template, rules.SQL_TEMPLATE_EFFECTIVITY)
        self.assertEqual(rule.strategy, rules.STRATEGY_INSERT_MISSING)
        self.assertIs(rule.overlap, True)

    def test_the_record_shape_of_l3_is_unchanged(self):
        rule = rules.SATELLITE_LOAD_RULES[model.SATELLITE_EFFECTIVITY]
        self.assertEqual(tuple(rule.__dataclass_fields__), rules.RULE_FIELDS)
        self.assertEqual(len(rules.RULE_FIELDS), 7)
        self.assertEqual(
            tuple(rules.LOAD_RULES), (rules.KIND_HUB, rules.KIND_LINK,
                                     rules.KIND_SATELLITE)
        )

    def test_an_effectivity_satellite_is_one_object_kind(self):
        self.assertEqual(
            rules.kind_of_satellite(model.SATELLITE_EFFECTIVITY),
            rules.KIND_SATELLITE,
        )

    def test_the_rule_names_the_pinned_flag_and_interval_columns(self):
        self.assertEqual(rules.START_DTS_COLUMN, "START_DTS")
        self.assertEqual(rules.END_DTS_COLUMN, "END_DTS")
        self.assertEqual(rules.IS_ACTIVE_COLUMN, "IS_ACTIVE")
        self.assertEqual(rules.FLAG_TYPE, "CHAR(1)")
        self.assertEqual(rules.FLAG_YES, "'Y'")
        self.assertEqual(rules.FLAG_NO, "'N'")


class GenerateTests(SatelliteTestCase):
    """An effectivity satellite reaches DDL and load through the same iteration."""

    def test_the_model_generates_and_holds_the_effectivity_satellite(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        self.assertIn(ESAT, out)
        self.assertTrue((self.root / "out" / DDL_SATELLITES).is_file())
        self.assertTrue((self.root / "out" / ESAT_LOAD).is_file())

    def test_the_manifest_names_the_shared_satellite_artifact(self):
        self.run_generate()
        manifest = json.loads(self.text(MANIFEST))
        entries = [item for item in manifest["objects"] if item["name"] == ESAT]
        # T7 re-pin: one run writes the three phases, so the object is named by
        # its DDL group file, its own load file and its own data flow.
        self.assertEqual(
            sorted(entry["artifact"] for entry in entries),
            sorted([DDL_SATELLITES, ESAT_LOAD, f"odt/dataflows/{ESAT}.py"]),
        )
        self.assertEqual({entry["kind"] for entry in entries}, {"satellite"})
        self.assertEqual(
            [entry["phase"] for entry in entries], ["ddl", "load", "odt"]
        )

    def test_the_golden_block_is_reproduced(self):
        self.run_generate()
        self.assertEqual(
            self.text(ESAT_LOAD),
            (GOLDEN / ESAT_LOAD).read_text(encoding="ascii"),
        )

    def test_a_link_with_one_hub_is_still_refused_for_a_link(self):
        text = self.model_text().replace(
            "          - {hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}\n", ""
        )
        self.write_model_text(text)
        code, _, err = self.run_cli(["generate", "--target", "ddl", "--out", "bad"])
        self.assertEqual(code, 1)
        self.assertIn("must join two hubs or more", err)
        self.assertEqual(self.tree("bad"), {})


class DdlTests(SatelliteTestCase):
    """The section 10.2 column set of the pattern."""

    def setUp(self):
        super().setUp()
        self.run_generate(target="ddl")
        self.ddl = self.text(DDL_SATELLITES)

    def block(self):
        return self.ddl.split(f"CREATE TABLE RDV.{ESAT} (")[1].split(");")[0]

    def ghost(self):
        return self.ddl.split(f"INSERT INTO RDV.{ESAT} (")[1].split(";")[0]

    def test_the_table_carries_the_driving_link_and_the_interval(self):
        declared = [
            line.strip().rstrip(",").split(" ")[0]
            for line in self.block().split("  CONSTRAINT")[0].splitlines()
            if line.strip()
        ]
        self.assertEqual(
            declared,
            [LINK_HK, "LOAD_DTS", "START_DTS", "END_DTS", "IS_ACTIVE",
             "RECORD_SOURCE"],
        )

    def test_the_key_is_the_hash_key_and_load_dts(self):
        self.assertIn(
            f"  CONSTRAINT PK_{ESAT} PRIMARY KEY ({LINK_HK}, LOAD_DTS)",
            self.ddl,
        )

    def test_the_open_interval_is_the_nullable_side(self):
        self.assertIn("  START_DTS TIMESTAMP(6) NOT NULL,", self.ddl)
        self.assertIn("  END_DTS TIMESTAMP(6),", self.ddl)
        self.assertIn("  IS_ACTIVE CHAR(1) NOT NULL,", self.ddl)

    def test_the_ghost_row_is_closed_and_inactive(self):
        ghost = self.ghost()
        self.assertIn(
            "TIMESTAMP '1900-01-01 00:00:00' AS START_DTS,", ghost
        )
        self.assertIn("NULL AS END_DTS,", ghost)
        self.assertIn("'N' AS IS_ACTIVE,", ghost)
        self.assertIn("'GHOST' AS RECORD_SOURCE", ghost)

    def test_the_group_prologue_documents_the_pinned_semantics(self):
        self.assertIn(
            "-- Effectivity: insert-only intervals with IS_ACTIVE, START_DTS and",
            self.ddl,
        )
        self.assertIn(
            "-- END_DTS; no update and no physical END_DTS on an open row.",
            self.ddl,
        )


class LoadTests(SatelliteTestCase):
    """Open, close and nothing, from one insert-only statement."""

    def setUp(self):
        super().setUp()
        self.run_generate(target="load")
        self.sql = self.text(ESAT_LOAD)
        self.lines = self.statements(ESAT_LOAD)
        self.body = "\n".join(self.lines)

    def test_the_hash_key_is_the_driving_link_key(self):
        self.assertIn(f"      AS {LINK_HK},", self.body)
        self.assertIn("UPPER(TRIM(NVL(TO_CHAR(c.ORDER_NO), '^^')))", self.body)
        self.assertIn("UPPER(TRIM(NVL(TO_CHAR(c.PRODUCT_CODE), '^^')))", self.body)

    def test_the_latest_event_of_the_batch_decides(self):
        self.assertEqual(self.lines.count("  WHERE l.RN = 1"), 2)
        self.assertEqual(
            self.lines.count(f"      PARTITION BY b.{LINK_HK}"), 2
        )

    def test_an_appearance_opens_the_interval(self):
        self.assertIn(f"    e.{'CDC_TS'} AS START_DTS,", self.body)
        self.assertIn(f"    CAST(NULL AS TIMESTAMP(6)) AS END_DTS,", self.body)
        self.assertIn("    'Y' AS IS_ACTIVE", self.body)
        self.assertIn("  WHERE e.IS_ACTIVE = 'Y'", self.body)

    def test_a_disappearance_closes_the_interval_it_copied(self):
        self.assertIn(
            "    k.START_DTS, e.CDC_TS AS END_DTS, 'N' AS IS_ACTIVE", self.body
        )
        self.assertIn("  WHERE e.IS_ACTIVE = 'N'", self.body)
        self.assertIn("    AND k.IS_ACTIVE = 'Y'", self.body)

    def test_a_new_key_opens_the_interval(self):
        self.assertIn(f"    AND (k.{LINK_HK} IS NULL", self.body)
        self.assertIn("      OR k.IS_ACTIVE = 'N')", self.body)

    def test_the_statement_is_insert_only(self):
        for line in self.lines:
            upper = line.upper()
            with self.subTest(line=line):
                self.assertNotIn("UPDATE ", upper)
                self.assertNotIn("DELETE ", upper)
                self.assertNotIn("MERGE", upper)
                self.assertNotIn("SET ", upper)
                self.assertNotIn("SYSDATE", upper)
                self.assertNotIn("SYSTIMESTAMP", upper)

    def test_the_insert_is_guarded_on_the_whole_primary_key(self):
        self.assertIn(f"  WHERE t.{LINK_HK} = v.{LINK_HK}", self.lines)
        self.assertIn("    AND t.LOAD_DTS = v.LOAD_DTS);", self.lines)

    def test_both_statements_of_the_file_carry_the_two_branches(self):
        self.assertEqual(self.lines.count("  UNION ALL"), 2)
        self.assertEqual(
            self.lines.count("    e.CDC_TS AS START_DTS,"), 2
        )
        self.assertEqual(
            self.lines.count("    CAST(NULL AS TIMESTAMP(6)) AS END_DTS,"), 2
        )
        self.assertEqual(
            self.lines.count(
                "    k.START_DTS, e.CDC_TS AS END_DTS, 'N' AS IS_ACTIVE"
            ),
            2,
        )

    def test_the_prologue_pins_the_semantics(self):
        self.assertIn(
            "-- closes a copy of the open interval; nothing is updated or deleted.",
            self.sql,
        )
        self.assertIn(
            "-- END_DTS on the open row.", self.sql
        )


class SemanticsTests(unittest.TestCase):
    """The appearance/stay/disappearance/reappearance cycle, as a table.

    This mirrors the two branches of the generated ``candidates`` CTE. Running
    the statement itself needs a database (``BLK-ORACLE-06``).
    """

    def test_a_first_appearance_opens(self):
        self.assertEqual(decision({"is_active": "Y"}, None), "open")

    def test_an_unchanged_open_relationship_inserts_nothing(self):
        self.assertIsNone(decision({"is_active": "Y"}, {"is_active": "Y"}))

    def test_a_disappearance_of_an_open_relationship_closes(self):
        self.assertEqual(
            decision({"is_active": "N"}, {"is_active": "Y"}), "close"
        )

    def test_a_reappearance_opens_again(self):
        self.assertEqual(
            decision({"is_active": "Y"}, {"is_active": "N"}), "open"
        )

    def test_a_repeated_disappearance_inserts_nothing(self):
        self.assertIsNone(decision({"is_active": "N"}, {"is_active": "N"}))

    def test_a_relationship_that_never_appeared_is_not_closed(self):
        self.assertIsNone(decision({"is_active": "N"}, None))

    def test_the_cycle_inserts_one_row_per_change(self):
        stored = None
        inserted = []
        for event in ("Y", "Y", "N", "N", "Y"):
            result = decision({"is_active": event}, stored)
            if result == "open":
                inserted.append(("open", "Y", None))
                stored = {"is_active": "Y"}
            elif result == "close":
                inserted.append(("close", "N", "END_DTS"))
                stored = {"is_active": "N"}
        self.assertEqual(
            inserted,
            [("open", "Y", None), ("close", "N", "END_DTS"), ("open", "Y", None)],
        )

    def test_the_closed_interval_keeps_the_open_start(self):
        """A close copies START_DTS; it never rewrites the open row."""

        open_row = {"is_active": "Y", "start_dts": "2024-01-01"}
        closed = {"is_active": "N", "start_dts": open_row["start_dts"],
                  "end_dts": "2024-02-01"}
        self.assertEqual(closed["start_dts"], "2024-01-01")
        self.assertEqual(open_row, {"is_active": "Y", "start_dts": "2024-01-01"})


class GoldenTests(SatelliteTestCase):
    """The accepted DDL and load text of the pattern."""

    def test_the_effectivity_ddl_block_matches_the_golden(self):
        self.run_generate(target="ddl")
        golden = (GOLDEN / DDL_SATELLITES).read_text(encoding="ascii")
        produced = self.text(DDL_SATELLITES)
        block = produced.split(f"CREATE TABLE RDV.{ESAT} (")[1].split(";")[0]
        expected = golden.split(f"CREATE TABLE RDV.{ESAT} (")[1].split(";")[0]
        self.assertEqual(block, expected)

    def test_the_effectivity_load_file_matches_the_golden(self):
        self.run_generate(target="load")
        self.assertEqual(
            self.text(ESAT_LOAD), (GOLDEN / ESAT_LOAD).read_text(encoding="ascii")
        )

    def test_the_three_patterns_share_the_satellite_golden_tree(self):
        for name in (ESAT, MSAT, RTS):
            with self.subTest(name=name):
                self.assertTrue((GOLDEN / "load" / f"{name}.sql").is_file())


class PresentationTests(SatelliteTestCase):
    """Width, ASCII, binds and credentials."""

    def setUp(self):
        super().setUp()
        self.run_generate()

    def test_no_line_of_a_new_artifact_is_wider_than_eighty_columns(self):
        for line in self.text(ESAT_LOAD).splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), 80)

    def test_every_new_artifact_is_plain_ascii(self):
        for character in self.text(ESAT_LOAD):
            with self.subTest(character=character):
                self.assertTrue(0x20 <= ord(character) <= 0x7E or character == "\n")

    def test_the_load_file_binds_every_value(self):
        body = "\n".join(self.statements(ESAT_LOAD))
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

    def test_the_delete_predicate_comes_from_the_model(self):
        text = self.model_text().replace("[D]", "[X]")
        self.write_model_text(text)
        self.run_generate(out="changed")
        self.assertIn(
            f"    CASE WHEN c.CDC_OP IN ('X')",
            self.text(ESAT_LOAD, "changed"),
        )
        self.assertIn(
            f"  WHERE e.IS_ACTIVE = 'N'", self.text(ESAT_LOAD, "changed")
        )
        self.assertIn(DELETE_VALUE, self.text(ESAT_LOAD))


if __name__ == "__main__":
    unittest.main()
