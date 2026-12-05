"""Multi-active satellites (task L4): rule record, DDL, load SQL, set change.

What this module proves, and what it does not:

- the committed ``tests/fixtures/models/acp_model.yaml`` - which holds
  ``MSAT_ORDER_PRODUCT_LINE``, ``ESAT_ORDER_PRODUCT`` and ``RTS_CUSTOMER`` -
  **generates** after task L4 instead of refusing with ``GENERATE_RULE_MISSING``;
- ``LOAD_RULES`` keeps exactly the three L3 records, in order, with the seven
  frozen fields, and the three L4 records live in ``SATELLITE_LOAD_RULES`` with
  the same seven fields, so the rule *shape* is unchanged;
- the whole generated tree matches the goldens under
  ``tests/fixtures/golden/satellites/`` byte for byte;
- the multi-active table is keyed on ``(HK, LOAD_DTS, sub-sequence)``, carries
  ``HASHDIFF`` and its attributes, and its ghost row carries one zero of each
  sub-sequence column's family;
- the load inserts the whole set of a hash key when the set of
  ``(sub-sequence, HASHDIFF)`` pairs changed - an added, a changed and a removed
  line each count - and inserts nothing when it did not;
- a re-run of an unchanged batch inserts nothing.

**Blocked, not proven here:** ``BLK-ORACLE-06`` - the set-change statement
executed on a real batch. The decision table below is a mirror of the
predicate the golden SQL carries, not a database run; the goldens are the
accepted offline substitute of section 15.7.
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

MSAT = "MSAT_ORDER_PRODUCT_LINE"
ESAT = "ESAT_ORDER_PRODUCT"
RTS = "RTS_CUSTOMER"
SAT = "SAT_CUSTOMER_CDC"
LINK_HK = "HK_ORDER_PRODUCT"

DDL_CONTROL = "ddl/00_control.sql"
DDL_HUBS = "ddl/10_hubs.sql"
DDL_LINKS = "ddl/20_links.sql"
DDL_SATELLITES = "ddl/30_satellites.sql"
# Task L6 supersedes this tree: the committed model declares one PIT, so the
# DDL and the load of the Business Vault are part of the accepted output.
DDL_BV = "ddl/40_pit_bridge.sql"
PIT_LOAD = "load/PIT_CUSTOMER.sql"
MSAT_LOAD = f"load/{MSAT}.sql"
MANIFEST = "manifest.json"

GOLDEN_FILES = (
    DDL_CONTROL,
    DDL_HUBS,
    DDL_LINKS,
    DDL_SATELLITES,
    DDL_BV,
    "load/ESAT_ORDER_PRODUCT.sql",
    "load/HUB_CUSTOMER.sql",
    "load/LNK_ORDER_PRODUCT.sql",
    MSAT_LOAD,
    PIT_LOAD,
    "load/RTS_CUSTOMER.sql",
    "load/SAT_CUSTOMER_CDC.sql",
    "load/run_batch.sql",
    MANIFEST,
)

# T7 re-pin: the default target is ``all`` and ``all`` is the three phases of
# section 11, so one run of this model now writes the ODT artifacts of every
# object as well. The golden directory still keeps the SQL slice; the ODT slice
# has its own goldens under ``fixtures/golden/odt/``.
ODT_FILES = (
    "odt/dataflows/ESAT_ORDER_PRODUCT.py",
    "odt/dataflows/HUB_CUSTOMER.py",
    "odt/dataflows/LNK_ORDER_PRODUCT.py",
    "odt/dataflows/MSAT_ORDER_PRODUCT_LINE.py",
    "odt/dataflows/PIT_CUSTOMER.py",
    "odt/dataflows/RTS_CUSTOMER.py",
    "odt/dataflows/SAT_CUSTOMER_CDC.py",
    "odt/deploy.py",
    "odt/entities.py",
    "odt/workflow.py",
)
TREE_FILES = tuple(sorted(GOLDEN_FILES + ODT_FILES))

DELETE_VALUE = "'D'"


def set_of(rows):
    """The set of ``(sub-sequence, hashdiff)`` pairs of one hash key.

    A row whose operation is a delete value is not part of the set: the
    generated ``state`` CTE filters those rows out before it ranks them.
    """

    return {
        (row["line_no"], row["hashdiff"])
        for row in rows
        if row["operation"] not in ("D",)
    }


def inserts_the_set(batch_rows, stored_rows):
    """Mirror of the ``set_changed`` predicate of the generated statement.

    The statement inserts the whole set of a hash key when the set at the batch
    timestamp differs, in either direction, from the set stored at the key's
    latest ``LOAD_DTS``; an empty set inserts no row.
    """

    state = set_of(batch_rows)
    if not state:
        return False
    return state != set_of(stored_rows)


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
        """The lines of one artifact that are not comments."""

        return [
            line
            for line in self.text(relative).splitlines()
            if not line.startswith("--")
        ]


class RuleShapeTests(unittest.TestCase):
    """The L4 records append to the rule vocabulary; they do not reshape it."""

    def test_load_rules_keeps_the_three_l3_records_in_their_order(self):
        self.assertEqual(tuple(rules.LOAD_RULES), rules.KIND_ORDER)
        self.assertEqual(
            rules.KIND_ORDER, (rules.KIND_HUB, rules.KIND_LINK, rules.KIND_SATELLITE)
        )

    def test_the_seven_frozen_fields_are_unchanged(self):
        self.assertEqual(rules.RULE_FIELDS, tuple(rules.LoadRule.__dataclass_fields__))
        self.assertEqual(len(rules.RULE_FIELDS), 7)

    def test_the_three_new_records_carry_the_three_new_patterns(self):
        self.assertEqual(
            tuple(rules.SATELLITE_LOAD_RULES),
            (
                model.SATELLITE_STANDARD,
                model.SATELLITE_MULTI_ACTIVE,
                model.SATELLITE_EFFECTIVITY,
                model.SATELLITE_RECORD_TRACKING,
            ),
        )

    def test_a_l4_record_has_the_same_seven_fields_and_no_other(self):
        rule = rules.SATELLITE_LOAD_RULES[model.SATELLITE_MULTI_ACTIVE]
        self.assertIsInstance(rule, rules.LoadRule)
        self.assertEqual(
            tuple(rule.__dataclass_fields__), rules.RULE_FIELDS
        )
        for name in rules.RULE_FIELDS:
            with self.subTest(field=name):
                value = getattr(rule, name)
                self.assertTrue(value is not None)
                if isinstance(value, tuple):
                    self.assertTrue(value)
                elif isinstance(value, str):
                    self.assertTrue(value.strip())
                self.assertIs(rule.overlap, True)
                self.assertEqual(rule.strategy, rules.STRATEGY_INSERT_MISSING)

    def test_the_standard_satellite_still_uses_the_l3_record(self):
        self.assertIs(
            rules.SATELLITE_LOAD_RULES[model.SATELLITE_STANDARD],
            rules.LOAD_RULES[rules.KIND_SATELLITE],
        )

    def test_the_template_vocabulary_is_the_one_the_frozen_records_carry(self):
        self.assertEqual(
            rules.LOAD_RULES[rules.KIND_HUB].sql_template, rules.SQL_TEMPLATE_HUB
        )
        self.assertEqual(
            rules.LOAD_RULES[rules.KIND_LINK].sql_template, rules.SQL_TEMPLATE_LINK
        )
        self.assertEqual(
            rules.LOAD_RULES[rules.KIND_SATELLITE].sql_template,
            rules.SQL_TEMPLATE_SATELLITE,
        )
        self.assertEqual(
            sorted(rule.sql_template for rule in rules.SATELLITE_LOAD_RULES.values()),
            sorted(
                [
                    rules.SQL_TEMPLATE_SATELLITE,
                    rules.SQL_TEMPLATE_MULTI_ACTIVE,
                    rules.SQL_TEMPLATE_EFFECTIVITY,
                    rules.SQL_TEMPLATE_RECORD_TRACKING,
                ]
            ),
        )

    def test_the_multi_active_rule_is_keyed_on_the_subsequence(self):
        rule = rules.SATELLITE_LOAD_RULES[model.SATELLITE_MULTI_ACTIVE]
        self.assertEqual(rule.key_columns, ("hash_key", "load_dts", "subsequence"))
        self.assertEqual(rule.compare, rules.COMPARE_HASHDIFF_SET)
        self.assertEqual(rule.sql_template, rules.SQL_TEMPLATE_MULTI_ACTIVE)

    def test_a_multi_active_satellite_is_one_object_kind(self):
        for satellite_type in rules.SATELLITE_LOAD_RULES:
            with self.subTest(satellite_type=satellite_type):
                self.assertEqual(
                    rules.kind_of_satellite(satellite_type), rules.KIND_SATELLITE
                )
                self.assertIs(
                    rules.rule_for_satellite(satellite_type),
                    rules.SATELLITE_LOAD_RULES[satellite_type],
                )

    def test_an_unknown_satellite_type_is_still_refused(self):
        with self.assertRaises(errors.GenerationError) as raised:
            rules.rule_for_satellite("bitemporal")
        self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")
        with self.assertRaises(errors.GenerationError) as raised:
            rules.kind_of_satellite("bitemporal")
        self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")


class GenerateCommittedModelTests(SatelliteTestCase):
    """The committed model of section 9.3 generates after task L4."""

    def test_the_committed_model_holds_the_three_l4_satellites(self):
        text = FIXTURE_MODEL.read_text(encoding="utf-8")
        for name in (MSAT, ESAT, RTS):
            with self.subTest(name=name):
                self.assertIn(f"name: {name}", text)

    def test_the_committed_model_generates_instead_of_refusing(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        self.assertIn("for 1 hub, 1 link, 4 satellites.", out)
        self.assertNotIn("GENERATE_RULE_MISSING", out)
        self.assertEqual(sorted(self.tree()), sorted(TREE_FILES))

    def test_the_command_line_generates_the_three_patterns(self):
        code, out, err = self.run_cli(["generate", "--target", "all"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        for name in ("SAT_CUSTOMER_CDC", MSAT, ESAT, RTS):
            with self.subTest(name=name):
                self.assertIn(name, out)
        self.assertIn("4 satellites", out.splitlines()[-1])

    def test_every_satellite_reaches_the_shared_satellite_artifact(self):
        self.run_generate()
        manifest = json.loads(self.text(MANIFEST))
        satellites = [entry for entry in manifest["objects"] if entry["kind"] == "satellite"]
        # T7 re-pin: one run writes three phases, so every satellite reaches the
        # DDL group file, its own load file and its own data flow.
        self.assertEqual(
            [entry["name"] for entry in satellites],
            [SAT, MSAT, ESAT, RTS, SAT, MSAT, ESAT, RTS, SAT, MSAT, ESAT, RTS],
        )
        self.assertEqual(
            [entry["phase"] for entry in satellites],
            ["ddl"] * 4 + ["load"] * 4 + ["odt"] * 4,
        )
        self.assertEqual(
            {entry["artifact"] for entry in satellites if entry["phase"] == "ddl"},
            {DDL_SATELLITES},
        )
        self.assertEqual(
            {
                entry["artifact"]
                for entry in satellites
                if entry["phase"] == "load"
            },
            {
                f"load/{SAT}.sql",
                MSAT_LOAD,
                f"load/{ESAT}.sql",
                f"load/{RTS}.sql",
            },
        )
        self.assertEqual(
            {entry["artifact"] for entry in satellites if entry["phase"] == "odt"},
            {
                f"odt/dataflows/{SAT}.py",
                f"odt/dataflows/{MSAT}.py",
                f"odt/dataflows/{ESAT}.py",
                f"odt/dataflows/{RTS}.py",
            },
        )


class GoldenTreeTests(SatelliteTestCase):
    """The accepted output of the three L4 patterns, byte for byte."""

    def test_the_generated_tree_equals_the_golden_tree(self):
        self.run_generate()
        produced = self.tree()
        self.assertEqual(sorted(produced), sorted(TREE_FILES))
        for relative in GOLDEN_FILES:
            with self.subTest(relative=relative):
                expected = (GOLDEN / relative).read_bytes()
                self.assertEqual(produced[relative], expected)

    def test_the_golden_model_is_the_committed_fixture_model(self):
        self.assertEqual(
            (GOLDEN / "acp_model.yaml").read_bytes(),
            FIXTURE_MODEL.read_bytes(),
        )

    def test_two_runs_are_byte_identical(self):
        self.run_generate(out="first")
        self.run_generate(out="second")
        self.assertEqual(self.tree("first"), self.tree("second"))


class MultiActiveDdlTests(SatelliteTestCase):
    """The section 10.2 columns and the section 10.5 key of the pattern."""

    def setUp(self):
        super().setUp()
        self.run_generate(target="ddl")
        self.ddl = self.text(DDL_SATELLITES)

    def test_the_table_declares_the_documented_columns_in_order(self):
        block = self.ddl.split(f"CREATE TABLE RDV.{MSAT} (")[1].split(");")[0]
        declared = [
            line.strip().rstrip(",").split(" ")[0]
            for line in block.split("  CONSTRAINT")[0].splitlines()
            if line.strip()
        ]
        self.assertEqual(
            declared,
            [
                LINK_HK,
                "LOAD_DTS",
                "LINE_NO",
                "HASHDIFF",
                "QUANTITY",
                "UNIT_PRICE",
                "RECORD_SOURCE",
            ],
        )

    def test_the_subsequence_column_keeps_its_snapshot_type(self):
        self.assertIn("  LINE_NO NUMBER(4),", self.ddl)

    def test_the_primary_key_holds_the_subsequence(self):
        self.assertIn(
            "  CONSTRAINT PK_MSAT_ORDER_PRODUCT_LINE PRIMARY KEY (", self.ddl
        )
        self.assertIn("    HK_ORDER_PRODUCT, LOAD_DTS, LINE_NO)", self.ddl)

    def test_the_technical_columns_are_not_null(self):
        for line in (
            f"  {LINK_HK} RAW(32) NOT NULL,",
            "  LOAD_DTS TIMESTAMP(6) NOT NULL,",
            "  HASHDIFF RAW(32) NOT NULL,",
            "  RECORD_SOURCE VARCHAR2(100) NOT NULL,",
        ):
            with self.subTest(line=line):
                self.assertIn(line, self.ddl)

    def test_the_ghost_row_carries_one_zero_of_the_subsequence_family(self):
        ghost = self.ddl.split(f"INSERT INTO RDV.{MSAT} (")[1]
        self.assertIn("  0 AS LINE_NO,", ghost)
        self.assertIn("'GHOST' AS RECORD_SOURCE", ghost)
        self.assertIn("NULL AS QUANTITY,", ghost)
        self.assertIn("NULL AS UNIT_PRICE,", ghost)

    def test_the_ghost_row_carries_the_zero_hash_and_the_ghost_timestamp(self):
        ghost = self.ddl.split(f"INSERT INTO RDV.{MSAT} (")[1].split(";")[0]
        self.assertEqual(ghost.count("HEXTORAW(RPAD('00', 64, '00')) AS"), 2)
        self.assertIn("TIMESTAMP '1900-01-01 00:00:00' AS LOAD_DTS,", ghost)

    def test_the_ghost_zero_follows_the_column_family(self):
        self.assertEqual(rules.ghost_value("NUMBER(4)"), "0")
        self.assertEqual(rules.ghost_value("VARCHAR2(12)"), "'0'")
        self.assertEqual(rules.ghost_value("TIMESTAMP(6)"), rules.GHOST_LOAD_DTS)

    def test_a_multi_active_satellite_without_a_subsequence_is_refused(self):
        text = self.model_text().replace("        subsequence: [LINE_NO]\n", "")
        self.write_model_text(text)
        code, _, err = self.run_cli(["generate", "--target", "ddl", "--out", "bad"])
        self.assertEqual(code, 1)
        self.assertIn("sub-sequence", err)
        self.assertEqual(self.tree("bad"), {})


class MultiActiveLoadTests(SatelliteTestCase):
    """The set-change statement of section 10.3."""

    def setUp(self):
        super().setUp()
        self.run_generate(target="load")
        self.sql = self.text(MSAT_LOAD)
        self.lines = self.statements(MSAT_LOAD)

    def test_both_statements_are_present(self):
        self.assertIn(
            "-- statement 1 of 2: initial load, the whole view, history included.",
            self.sql,
        )
        self.assertIn(
            "-- statement 2 of 2: micro-batch delta, watermark minus the overlap.",
            self.sql,
        )
        self.assertEqual(
            [line for line in self.lines if line.startswith("INSERT INTO")].__len__(),
            2,
        )

    def test_the_set_timestamp_is_the_maximum_change_timestamp_of_the_key(self):
        self.assertEqual(self.lines.count("    MAX(b.CDC_TS) AS LOAD_DTS"), 2)
        self.assertEqual(
            self.lines.count(f"  GROUP BY b.{LINK_HK}"), 2
        )

    def test_the_state_read_covers_the_touched_keys_at_the_pinned_scn(self):
        self.assertEqual(
            self.lines.count(f"    WHERE t.{LINK_HK} = v.{LINK_HK})"), 2
        )
        self.assertEqual(self.lines.count("    WHERE c.CDC_SCN <= :batch_scn"), 2)

    def test_a_delete_row_is_not_part_of_the_current_set(self):
        self.assertEqual(
            self.lines.count(f"      AND c.CDC_OP NOT IN ({DELETE_VALUE})"), 2
        )

    def test_the_set_change_is_a_symmetric_difference(self):
        self.assertEqual(self.lines.count("set_changed AS ("), 2)
        self.assertEqual(self.lines.count("  UNION"), 2)
        self.assertEqual(
            self.lines.count(f"  WHERE k.{LINK_HK} IS NULL"), 2
        )
        self.assertEqual(
            self.lines.count(f"  WHERE v.{LINK_HK} IS NULL"), 2
        )

    def test_a_member_of_the_set_is_the_subsequence_and_the_hashdiff(self):
        self.assertEqual(
            self.lines.count(f"    AND k.LINE_NO = v.LINE_NO"), 2
        )
        self.assertEqual(
            self.lines.count("    AND k.HASHDIFF = v.HASHDIFF"), 2
        )

    def test_the_insert_is_guarded_on_the_whole_primary_key(self):
        self.assertIn(f"  WHERE d.{LINK_HK} = v.{LINK_HK}", self.lines)
        self.assertIn("    AND d.LOAD_DTS = t.LOAD_DTS", self.lines)
        self.assertIn("    AND d.LINE_NO = v.LINE_NO", self.lines)

    def test_the_insert_never_updates_or_deletes(self):
        for line in self.lines:
            with self.subTest(line=line):
                upper = line.upper()
                self.assertNotIn("MERGE", upper)
                self.assertNotIn("SYSDATE", upper)
                self.assertNotIn("SYSTIMESTAMP", upper)
                self.assertNotIn("UPDATE ", upper)
                self.assertNotIn("DELETE ", upper)

    def test_the_prologue_states_the_set_semantics(self):
        self.assertIn("multi-active satellite", self.sql)
        self.assertIn(
            "-- only when that set differs from the set already stored for the key.",
            self.sql,
        )


class SetChangeTests(unittest.TestCase):
    """The decision table of an added, a changed and a removed line.

    This mirrors the predicate the golden SQL carries - one set per hash key,
    compared in both directions - so the rule is pinned as a behaviour and not
    only as text. Executing the statement itself needs a database
    (``BLK-ORACLE-06``).
    """

    STORED = [
        {"line_no": 1, "hashdiff": "A", "operation": "I"},
        {"line_no": 2, "hashdiff": "B", "operation": "I"},
    ]

    def test_a_new_key_inserts_its_whole_set(self):
        batch = [
            {"line_no": 1, "hashdiff": "A", "operation": "I"},
            {"line_no": 2, "hashdiff": "B", "operation": "I"},
        ]
        self.assertTrue(inserts_the_set(batch, []))

    def test_an_unchanged_set_inserts_nothing(self):
        self.assertFalse(inserts_the_set(list(self.STORED), self.STORED))

    def test_a_changed_line_value_inserts_the_whole_set(self):
        batch = [
            {"line_no": 1, "hashdiff": "A", "operation": "U"},
            {"line_no": 2, "hashdiff": "Z", "operation": "U"},
        ]
        self.assertTrue(inserts_the_set(batch, self.STORED))

    def test_an_added_line_inserts_the_whole_set(self):
        batch = list(self.STORED) + [
            {"line_no": 3, "hashdiff": "C", "operation": "I"}
        ]
        self.assertTrue(inserts_the_set(batch, self.STORED))

    def test_a_removed_line_inserts_the_whole_set(self):
        batch = [self.STORED[0], dict(self.STORED[1], operation="D")]
        self.assertTrue(inserts_the_set(batch, self.STORED))

    def test_a_re_run_of_an_unchanged_batch_inserts_nothing(self):
        batch = [
            {"line_no": 1, "hashdiff": "A", "operation": "U"},
            {"line_no": 2, "hashdiff": "Z", "operation": "U"},
        ]
        self.assertTrue(inserts_the_set(batch, self.STORED))
        stored_after_load = list(batch)
        self.assertFalse(inserts_the_set(list(batch), stored_after_load))

    def test_a_set_that_becomes_empty_inserts_no_row(self):
        batch = [
            {"line_no": 1, "hashdiff": "A", "operation": "D"},
            {"line_no": 2, "hashdiff": "B", "operation": "D"},
        ]
        self.assertFalse(inserts_the_set(batch, self.STORED))


class PresentationTests(SatelliteTestCase):
    """The presentation and credential contract of the new artifacts."""

    def setUp(self):
        super().setUp()
        self.run_generate()

    def test_no_line_of_a_new_artifact_is_wider_than_eighty_columns(self):
        for relative in (DDL_SATELLITES, MSAT_LOAD):
            for line in self.text(relative).splitlines():
                with self.subTest(relative=relative, line=line):
                    self.assertLessEqual(len(line), 80)

    def test_every_new_artifact_is_plain_ascii(self):
        for relative in (DDL_SATELLITES, MSAT_LOAD):
            for character in self.text(relative):
                with self.subTest(relative=relative, character=character):
                    self.assertTrue(0x20 <= ord(character) <= 0x7E or character == "\n")

    def test_the_load_file_binds_every_value(self):
        body = "\n".join(self.statements(MSAT_LOAD))
        for name in (":batch_scn", ":watermark_ts", ":watermark_scn",
                     ":overlap_seconds", ":record_source"):
            with self.subTest(name=name):
                self.assertIn(name, body)

    def test_no_credential_key_reaches_the_output_tree(self):
        (self.root / "conn.yaml").write_text(
            "source:\n  dsn: synthetic\n  user: SYNTHETIC\n"
            "  password_env: ACPGEN_PASSWORD_SENTINEL\n",
            encoding="utf-8",
        )
        self.run_generate(out="again")
        for relative, data in self.tree("again").items():
            text = data.decode("ascii")
            for needle in ("password", "PASSWORD", "passwd", "secret", "token"):
                with self.subTest(relative=relative, needle=needle):
                    self.assertNotIn(needle, text)

    def test_the_summary_line_counts_the_four_satellites(self):
        _, out = self.run_generate(out="third")
        # T7 re-pin: the count is the number of files the tree holds, asserted
        # against the tree rather than pinned as a numeral.
        self.assertEqual(
            out.splitlines()[-1],
            f"Generated {len(self.tree('third'))} files in third"
            " for 1 hub, 1 link, 4 satellites.",
        )


if __name__ == "__main__":
    unittest.main()
