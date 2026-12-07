"""``generate --target ddl`` (task L3): the DDL of section 10, offline.

What this module proves, and what it does not:

- the four DDL files of section 11 are produced byte-for-byte as the committed
  goldens under ``tests/fixtures/golden/`` describe them, for a hub/satellite
  slice **and** for a link slice;
- ``LOAD_RULES`` has one record per object kind with the seven frozen fields;
- every table is keyed on ``(HK, LOAD_DTS)``, carries ``LOAD_DTS`` and
  ``RECORD_SOURCE``, and carries one ghost row (zero hash key, ``LOAD_DTS``
  1900-01-01);
- the hash type follows the model's algorithm: ``RAW(32)``, ``RAW(20)``,
  ``RAW(16)``;
- the tree is deterministic, complete, hashed and free of any credential, and a
  refusal leaves no partial tree;
- identifiers that do not match the allowlist, a satellite kind this increment
  does not implement, a missing snapshot and an unknown column all refuse with
  exit 1 and no published file.

**Blocked, not proven here** (the goldens are the accepted offline substitute,
never a claim that the DDL ran): ``BLK-ORACLE-05`` - section 15.6, the DDL
executed on an empty schema - and ``BLK-NLS-HASH`` - hash stability under a real
NLS session.
"""

import argparse
import contextlib
import hashlib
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

from acpgen import cli, errors, generate, log, manifest, model, rules  # noqa: E402
from acpgen import presentation, snapshot, sqlgen, workspace  # noqa: E402

GOLDEN = TESTS_DIR / "fixtures" / "golden"
METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"
SLICE_MODEL = GOLDEN / "acp_model.yaml"
LINK_MODEL = GOLDEN / "link" / "acp_model.yaml"

CONTROL = "ddl/00_control.sql"
HUBS = "ddl/10_hubs.sql"
LINKS = "ddl/20_links.sql"
SATELLITES = "ddl/30_satellites.sql"
SLICE_DDL = (CONTROL, HUBS, SATELLITES)
LINK_DDL = (CONTROL, LINKS, SATELLITES)
SLICE_FILES = SLICE_DDL + ("manifest.json",)
LINK_FILES = LINK_DDL + ("manifest.json",)

HEADER_BANNER = "-- " + manifest.HEADER
HEADER_LABEL = "-- " + manifest.MODEL_LABEL
BYTES_32 = "RAW(32)"
BYTES_20 = "RAW(20)"
BYTES_16 = "RAW(16)"

HOSTILE = (
    "X; DROP TABLE",
    'A"B',
    "A--B",
    "{{7*7}}",
    "A\nB",
    "HUB_" + "A" * 125,
)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


class GenerateTestCase(unittest.TestCase):
    """A temporary workspace with the committed snapshot and one slice model."""

    model_fixture = SLICE_MODEL

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(METADATA, self.root / "metadata" / "CDC_VIEW.json")
        if self.model_fixture is not None:
            shutil.copyfile(self.model_fixture, self.root / "acp_model.yaml")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def args(self, **kwargs):
        values = dict(command="generate", target="ddl", out="out", verbose=False)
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

    def staging_leftovers(self):
        return [
            path.name
            for path in sorted(self.root.iterdir())
            if path.is_dir() and path.name.startswith(".")
        ]


class LoadRulesTests(unittest.TestCase):
    """The LOAD_RULES record shape is frozen at this task."""

    def test_the_record_fields_are_frozen(self):
        self.assertEqual(rules.RULE_FIELDS, tuple(rules.LoadRule.__dataclass_fields__))

    def test_one_record_per_object_kind_in_a_fixed_order(self):
        self.assertEqual(tuple(rules.LOAD_RULES), rules.KIND_ORDER)
        self.assertEqual(
            rules.KIND_ORDER, (rules.KIND_HUB, rules.KIND_LINK, rules.KIND_SATELLITE)
        )

    def test_every_record_carries_a_value_for_every_field(self):
        for kind, rule in rules.LOAD_RULES.items():
            with self.subTest(kind=kind):
                self.assertIsInstance(rule, rules.LoadRule)
                for name in rules.RULE_FIELDS:
                    value = getattr(rule, name)
                    self.assertTrue(value is not None, name)
                    if isinstance(value, tuple):
                        self.assertTrue(value, name)
                    elif isinstance(value, str):
                        self.assertTrue(value.strip(), name)
                self.assertIs(rule.overlap, True)
                self.assertEqual(rule.strategy, rules.STRATEGY_INSERT_MISSING)

    def test_every_kind_is_keyed_on_the_hash_key_and_load_dts(self):
        for kind, rule in rules.LOAD_RULES.items():
            with self.subTest(kind=kind):
                self.assertEqual(rule.key_columns, ("hash_key", "load_dts"))

    def test_a_standard_satellite_maps_to_the_satellite_rule(self):
        self.assertEqual(
            rules.kind_of_satellite(model.SATELLITE_STANDARD), rules.KIND_SATELLITE
        )
        rule = rules.rule_for_satellite(model.SATELLITE_STANDARD)
        self.assertEqual(rule.compare, rules.COMPARE_HASHDIFF)

    def test_every_declared_satellite_type_has_a_rule_of_its_own(self):
        """L4 supersedes the pre-L4 refusal: each type resolves to its own rule.

        A declared type of section 10.2 reaches one object kind and one SQL
        template of the shared rule table, so none of them can borrow another
        pattern's rules.
        """

        for satellite_type, template in (
            (model.SATELLITE_STANDARD, rules.SQL_TEMPLATE_SATELLITE),
            (model.SATELLITE_MULTI_ACTIVE, rules.SQL_TEMPLATE_MULTI_ACTIVE),
            (model.SATELLITE_EFFECTIVITY, rules.SQL_TEMPLATE_EFFECTIVITY),
            (model.SATELLITE_RECORD_TRACKING, rules.SQL_TEMPLATE_RECORD_TRACKING),
        ):
            with self.subTest(satellite_type=satellite_type):
                self.assertEqual(
                    rules.kind_of_satellite(satellite_type), rules.KIND_SATELLITE
                )
                self.assertIs(
                    rules.rule_for_satellite(satellite_type),
                    rules.SATELLITE_LOAD_RULES[satellite_type],
                )
                self.assertEqual(
                    rules.rule_for_satellite(satellite_type).sql_template, template
                )

    def test_a_satellite_type_without_a_rule_still_refuses(self):
        for satellite_type in ("bitemporal", ""):
            with self.subTest(satellite_type=satellite_type):
                with self.assertRaises(errors.GenerationError) as raised:
                    rules.kind_of_satellite(satellite_type)
                self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")
                with self.assertRaises(errors.GenerationError) as raised:
                    rules.rule_for_satellite(satellite_type)
                self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")

    def test_the_subsequence_hook_is_pinned_for_l4(self):
        self.assertTrue(rules.KIND_ORDER)
        for kind, rule in rules.LOAD_RULES.items():
            with self.subTest(kind=kind):
                self.assertNotIn("subsequence", rule.key_columns)

    def test_a_rule_keyed_on_a_subsequence_appends_its_columns(self):
        rule = rules.LoadRule(
            strategy=rules.STRATEGY_INSERT_MISSING,
            key_columns=("hash_key", "load_dts", "subsequence"),
            compare=rules.COMPARE_HASHDIFF,
            ordering=(rules.ORDER_CHANGE_TS, rules.ORDER_SCN),
            overlap=True,
            sql_template="satellite_insert_missing",
            odt_template="odt/dataflows/satellite.py",
        )
        self.assertEqual(
            sqlgen._key_columns(rule, "HK_ORDER_LINE", ("LINE_NO",)),
            ["HK_ORDER_LINE", "LOAD_DTS", "LINE_NO"],
        )
        with self.assertRaises(errors.GenerationError) as raised:
            sqlgen._key_columns(rule, "HK_ORDER_LINE")
        self.assertEqual(raised.exception.code, "GENERATE_SUBSEQUENCE_MISSING")

    def test_a_key_column_token_without_a_rule_refuses(self):
        rule = rules.LoadRule(
            strategy=rules.STRATEGY_INSERT_MISSING,
            key_columns=("nonsense",),
            compare=rules.COMPARE_HASH_KEY,
            ordering=(),
            overlap=False,
            sql_template="x",
            odt_template="y",
        )
        with self.assertRaises(errors.GenerationError) as raised:
            sqlgen._key_columns(rule, "HK_X")
        self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")

    def test_the_hash_widths_are_the_three_of_section_10_1(self):
        self.assertEqual(
            {name: rules.hash_bytes(name) for name in rules.HASH_ALGORITHM_ORDER},
            {"MD5": 16, "SHA1": 20, "SHA256": 32},
        )


class DdlGoldenTests(GenerateTestCase):
    """The DDL of the one-table slice, byte-for-byte against the goldens."""

    def test_the_ddl_files_are_the_goldens(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        for relative in SLICE_DDL:
            with self.subTest(relative=relative):
                expected = (GOLDEN / relative).read_text(encoding="ascii")
                self.assertEqual(self.text(relative), expected)

    def test_the_file_set_is_exactly_the_ddl_and_the_manifest(self):
        self.run_generate()
        self.assertEqual(sorted(self.tree()), sorted(SLICE_FILES))

    def test_every_artifact_is_non_empty(self):
        self.run_generate()
        for relative, data in self.tree().items():
            with self.subTest(relative=relative):
                self.assertTrue(data, "an artifact must not be empty")

    def test_the_control_table_is_in_the_first_file(self):
        self.run_generate()
        text = self.text("ddl/00_control.sql")
        self.assertIn("CREATE TABLE RDV.RDV_LOAD_CONTROL (", text)
        for column in (
            "OBJECT_NAME",
            "LOAD_PHASE",
            "BATCH_NO",
            "LAST_CDC_TS",
            "LAST_CDC_SCN",
            "OVERLAP_SECONDS",
            "BATCH_SCN",
            "STATUS",
            "STARTED_DTS",
            "ENDED_DTS",
            "ROW_COUNT",
        ):
            with self.subTest(column=column):
                self.assertIn(column, text)

    def test_every_table_is_keyed_on_hash_key_and_load_dts(self):
        self.run_generate()
        hub = self.text("ddl/10_hubs.sql")
        satellite = self.text("ddl/30_satellites.sql")
        self.assertIn(
            "CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)", hub
        )
        self.assertIn(
            "CONSTRAINT PK_SAT_CUSTOMER_CDC PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)",
            satellite,
        )

    def test_the_hub_carries_the_technical_columns_of_section_10_2(self):
        self.run_generate()
        text = self.text("ddl/10_hubs.sql")
        for column in (
            "  HK_CUSTOMER RAW(32) NOT NULL,",
            "  CUSTOMER_NO VARCHAR2(10),",
            "  LOAD_DTS TIMESTAMP(6) NOT NULL,",
            "  RECORD_SOURCE VARCHAR2(100) NOT NULL,",
        ):
            with self.subTest(column=column):
                self.assertIn(column, text)

    def test_the_satellite_carries_hk_load_dts_hashdiff_attributes_source(self):
        self.run_generate()
        text = self.text("ddl/30_satellites.sql")
        order = [
            "  HK_CUSTOMER RAW(32) NOT NULL,",
            "  LOAD_DTS TIMESTAMP(6) NOT NULL,",
            "  HASHDIFF RAW(32) NOT NULL,",
            "  FIRST_NAME VARCHAR2(60),",
            "  LAST_NAME VARCHAR2(60),",
            "  BIRTH_DATE DATE,",
            "  EMAIL VARCHAR2(120),",
            "  RECORD_SOURCE VARCHAR2(100) NOT NULL,",
        ]
        positions = [text.index(line) for line in order]
        self.assertEqual(positions, sorted(positions))

    def test_one_ghost_row_per_table_with_a_zero_key_and_1900(self):
        self.run_generate()
        for relative, name in (
            ("ddl/10_hubs.sql", "HUB_CUSTOMER"),
            ("ddl/30_satellites.sql", "SAT_CUSTOMER_CDC"),
        ):
            with self.subTest(name=name):
                text = self.text(relative)
                self.assertIn(f"INSERT INTO RDV.{name} (", text)
                self.assertIn("HEXTORAW(RPAD('00', 64, '00'))", text)
                self.assertIn("TIMESTAMP '1900-01-01 00:00:00' AS LOAD_DTS", text)
                self.assertIn("'GHOST' AS RECORD_SOURCE", text)
                self.assertEqual(text.count(f"INSERT INTO RDV.{name} ("), 1)

    def test_an_empty_group_writes_no_file(self):
        self.run_generate()
        self.assertNotIn(LINKS, self.tree())
        self.assertFalse((self.root / "out" / "ddl" / "20_links.sql").exists())

    def test_no_ddl_statement_contains_merge_sysdate_or_systimestamp(self):
        self.run_generate()
        for relative in SLICE_DDL:
            for line in self.text(relative).splitlines():
                if line.startswith("--"):
                    continue
                with self.subTest(relative=relative, line=line[:40]):
                    for word in ("MERGE", "SYSDATE", "SYSTIMESTAMP"):
                        self.assertNotIn(word, line.upper())

    def test_no_ddl_line_is_wider_than_eighty_columns_or_non_ascii(self):
        self.run_generate()
        for relative in SLICE_DDL:
            for line in self.text(relative).splitlines():
                with self.subTest(relative=relative, line=line[:40]):
                    self.assertLessEqual(len(line), presentation.MAX_LINE)
                    self.assertEqual(line, line.encode("ascii", "ignore").decode())

    def test_a_golden_line_is_never_wider_than_eighty_columns(self):
        for path in sorted((GOLDEN / "ddl").glob("*.sql")):
            for line in path.read_text(encoding="ascii").splitlines():
                with self.subTest(path=path.name, line=line[:40]):
                    self.assertLessEqual(len(line), presentation.MAX_LINE)


class LinkGoldenTests(GenerateTestCase):
    """The link slice: 20_links.sql and a satellite on a link."""

    model_fixture = LINK_MODEL

    def test_the_link_files_are_the_goldens(self):
        code, _ = self.run_generate()
        self.assertEqual(code, 0)
        for relative in LINK_DDL:
            with self.subTest(relative=relative):
                expected = (GOLDEN / "link" / relative).read_text(encoding="ascii")
                self.assertEqual(self.text(relative), expected)

    def test_a_link_carries_the_hash_key_of_every_participating_hub(self):
        self.run_generate()
        text = self.text("ddl/20_links.sql")
        for column in (
            "  HK_ORDER_PRODUCT RAW(32) NOT NULL,",
            "  HK_ORDER RAW(32) NOT NULL,",
            "  HK_PRODUCT RAW(32) NOT NULL,",
            "  LOAD_DTS TIMESTAMP(6) NOT NULL,",
            "  RECORD_SOURCE VARCHAR2(100) NOT NULL,",
        ):
            with self.subTest(column=column):
                self.assertIn(column, text)
        self.assertIn(
            "CONSTRAINT PK_LNK_ORDER_PRODUCT PRIMARY KEY"
            " (HK_ORDER_PRODUCT, LOAD_DTS)",
            text,
        )

    def test_a_satellite_on_a_link_keys_on_the_link_hash_key(self):
        self.run_generate()
        text = self.text("ddl/30_satellites.sql")
        self.assertIn("  HK_ORDER_PRODUCT RAW(32) NOT NULL,", text)
        self.assertIn(
            "CONSTRAINT PK_SAT_ORDER_PRODUCT_LINE PRIMARY KEY"
            " (HK_ORDER_PRODUCT, LOAD_DTS)",
            text,
        )

    def test_an_empty_group_writes_no_file(self):
        self.run_generate()
        self.assertNotIn(HUBS, self.tree())


class AlgorithmTests(GenerateTestCase):
    """The hash column width follows the model's algorithm (section 10.1)."""

    def _with_algorithm(self, algorithm):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        changed = text.replace("hash_algorithm: SHA256", f"hash_algorithm: {algorithm}")
        self.assertIn(f"hash_algorithm: {algorithm}", changed)
        self.write("acp_model.yaml", changed)

    def test_sha256_gives_raw_of_thirty_two(self):
        self.run_generate()
        self.assertIn(BYTES_32, self.text("ddl/10_hubs.sql"))
        self.assertIn("HEXTORAW(RPAD('00', 64, '00'))", self.text("ddl/10_hubs.sql"))

    def test_sha1_gives_raw_of_twenty(self):
        self._with_algorithm("SHA1")
        self.run_generate()
        self.assertIn(BYTES_20, self.text("ddl/10_hubs.sql"))
        self.assertIn(BYTES_20, self.text("ddl/30_satellites.sql"))
        self.assertIn("HEXTORAW(RPAD('00', 40, '00'))", self.text("ddl/10_hubs.sql"))

    def test_md5_gives_raw_of_sixteen(self):
        self._with_algorithm("MD5")
        self.run_generate()
        self.assertIn(BYTES_16, self.text("ddl/10_hubs.sql"))
        self.assertIn("HEXTORAW(RPAD('00', 32, '00'))", self.text("ddl/10_hubs.sql"))

    def test_an_unknown_algorithm_refuses_and_publishes_nothing(self):
        self._with_algorithm("SHA512")
        code, out, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertIn("unknown hash algorithm", err)
        self.assertEqual(self.tree(), {})


class HeaderAndManifestTests(GenerateTestCase):
    """The header line of section 11 and the manifest of sections 11-13."""

    def test_every_artifact_starts_with_the_banner_and_the_model_hash(self):
        self.run_generate()
        digest = _sha((self.root / "acp_model.yaml").read_bytes())
        for relative in SLICE_DDL:
            lines = self.text(relative).splitlines()
            with self.subTest(relative=relative):
                self.assertEqual(lines[0], HEADER_BANNER)
                self.assertEqual(lines[1], HEADER_LABEL)
                self.assertEqual(lines[2], "-- " + digest)

    def test_the_header_carries_no_timestamp(self):
        self.run_generate()
        header = self.text("ddl/10_hubs.sql").splitlines()[:3]
        for line in header:
            with self.subTest(line=line):
                self.assertNotRegex(line, r"\d{2}:\d{2}")
                self.assertNotRegex(line, r"20\d\d-\d\d-\d\d")

    def test_the_manifest_names_exactly_the_tree_minus_itself(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        named = {item["artifact"] for item in document["objects"]}
        self.assertEqual(named | {"manifest.json"}, set(self.tree()))
        self.assertNotIn("manifest.json", named)

    def test_the_manifest_shape_is_the_declared_one(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        self.assertEqual(
            list(document), ["acpgen_version", "model_sha256", "header", "objects"]
        )
        self.assertEqual(document["header"], manifest.HEADER)
        for entry in document["objects"]:
            with self.subTest(entry=entry):
                self.assertEqual(list(entry), list(manifest.ENTRY_KEYS))
                self.assertIn(entry["kind"], manifest.MANIFEST_KINDS)
                self.assertIn(entry["phase"], rules.PHASES)
                self.assertIsInstance(entry["order"], int)

    def test_model_sha256_is_the_hash_of_the_model_bytes(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        self.assertEqual(
            document["model_sha256"], _sha((self.root / "acp_model.yaml").read_bytes())
        )

    def test_every_artifact_sha256_is_the_hash_of_the_file_on_disk(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        for entry in document["objects"]:
            with self.subTest(artifact=entry["artifact"]):
                data = (self.root / "out" / entry["artifact"]).read_bytes()
                self.assertEqual(entry["sha256"], _sha(data))

    def test_the_manifest_carries_the_application_version(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        self.assertEqual(document["acpgen_version"], __import__("acpgen").__version__)

    def test_orders_are_unique_and_in_deployment_order(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        orders = [entry["order"] for entry in document["objects"]]
        self.assertEqual(orders, list(range(len(orders))))
        kinds = [entry["kind"] for entry in document["objects"]]
        self.assertEqual(kinds, ["control", "hub", "satellite"])


class DeterminismTests(GenerateTestCase):
    """Two runs are byte-identical; a mutated model differs."""

    def test_two_runs_into_separate_roots_are_byte_identical(self):
        first_code, first_out = self.run_generate(out="run1")
        second_code, second_out = self.run_generate(out="run2")
        self.assertEqual((first_code, second_code), (0, 0))
        self.assertEqual(
            first_out.replace("run1", "out"), second_out.replace("run2", "out")
        )
        self.assertEqual(self.tree("run1"), self.tree("run2"))

    def test_the_manifest_file_set_equals_the_tree_of_a_second_run(self):
        self.run_generate(out="run1")
        self.run_generate(out="run2")
        document = json.loads(
            (self.root / "run2" / "manifest.json").read_text(encoding="ascii")
        )
        named = {item["artifact"] for item in document["objects"]} | {
            "manifest.json"
        }
        self.assertEqual(named, set(self.tree("run2")))

    def test_a_mutated_model_changes_at_least_one_file(self):
        self.run_generate(out="run1")
        before = self.tree("run1")
        path = self.root / "acp_model.yaml"
        path.write_text(
            path.read_text(encoding="utf-8") + "\n# a hand edit\n", encoding="utf-8"
        )
        self.run_generate(out="run2")
        after = self.tree("run2")
        self.assertEqual(sorted(before), sorted(after))
        changed = [name for name in before if before[name] != after[name]]
        self.assertTrue(changed, "a mutated model must change at least one artifact")
        self.assertIn("ddl/10_hubs.sql", changed)

    def test_a_second_run_over_an_existing_tree_is_identical(self):
        self.run_generate()
        before = self.tree()
        self.run_generate()
        self.assertEqual(before, self.tree())

    def test_a_stale_artifact_of_a_generated_phase_is_pruned(self):
        self.run_generate(target="all")
        self.write("out/load/OLD_OBJECT.sql", "-- stale\n")
        self.run_generate(target="all")
        self.assertNotIn("load/OLD_OBJECT.sql", self.tree())

    def test_a_file_outside_the_generated_phases_is_never_touched(self):
        self.run_generate()
        path = self.root / "out" / "notes.txt"
        path.write_bytes(b"keep me\n")
        self.run_generate()
        self.assertIn("notes.txt", self.tree())
        self.assertEqual(path.read_bytes(), b"keep me\n")


class AtomicRefusalTests(GenerateTestCase):
    """A refusal or an exception mid-run leaves no partial tree."""

    def test_a_write_error_leaves_no_tree_and_no_staging_directory(self):
        real = generate.write_artifact
        calls = {"count": 0}

        def flaky(path, data):
            calls["count"] += 1
            if calls["count"] == 3:
                raise OSError("the disk is full")
            return real(path, data)

        with mock.patch.object(generate, "write_artifact", side_effect=flaky):
            with self.assertRaises(OSError):
                self.run_generate()
        self.assertEqual(self.tree(), {})
        self.assertEqual(self.staging_leftovers(), [])

    def test_a_write_error_leaves_the_previous_tree_untouched(self):
        self.run_generate()
        before = self.tree()
        with mock.patch.object(
            generate, "write_artifact", side_effect=OSError("the disk is full")
        ):
            with self.assertRaises(OSError):
                self.run_generate()
        self.assertEqual(before, self.tree())
        self.assertEqual(self.staging_leftovers(), [])

    def test_an_interrupt_is_one_hundred_and_thirty_and_publishes_nothing(self):
        with mock.patch.object(
            generate, "write_artifact", side_effect=KeyboardInterrupt
        ):
            code, out, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, errors.EXIT_INTERRUPTED)
        self.assertEqual(out, "")
        self.assertEqual(err, "")
        self.assertEqual(self.tree(), {})
        self.assertEqual(self.staging_leftovers(), [])

    def test_a_refused_identifier_leaves_no_tree_at_all(self):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        self.write("acp_model.yaml", text.replace("name: HUB_CUSTOMER", "name: A--B"))
        code, out, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertEqual(self.tree(), {})


class IdentifierTests(GenerateTestCase):
    """One allowlist pattern: six hostile names, six coded refusals."""

    def _with_satellite_name(self, value):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("name: SAT_CUSTOMER_CDC", f"name: {value}"),
        )

    def test_each_hostile_identifier_is_refused_and_writes_nothing(self):
        quoted = {"A\nB": '"A\\nB"'}
        for name in HOSTILE:
            with self.subTest(name=name[:12]):
                if (self.root / "out").exists():
                    shutil.rmtree(self.root / "out")
                self._with_satellite_name(quoted.get(name, name))
                code, out, err = self.run_cli(["generate", "--target", "all"])
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("Error: "), err)
                self.assertEqual(self.tree(), {})

    def test_the_identifier_refusal_names_the_offending_name(self):
        self._with_satellite_name('A"B')
        code, _, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertEqual(
            err,
            "Error: the satellite name is not an allowlisted Oracle identifier:"
            ' A"B\n',
        )

    def test_a_name_too_long_to_fit_eighty_columns_is_refused(self):
        long_name = "HUB_" + "A" * 123
        self.assertEqual(len(long_name), 127)
        self._with_satellite_name(long_name)
        code, _, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertIn("exceeds 80 columns", err)
        self.assertEqual(self.tree(), {})

    def test_the_allowlist_pattern_accepts_a_normal_oracle_name(self):
        for name in ("HUB_CUSTOMER", "SAT_A_1", "X" + "A" * 127):
            with self.subTest(name=name[:12]):
                self.assertEqual(rules.reject(name), name)

    def test_the_allowlist_pattern_refuses_six_shapes(self):
        for name in HOSTILE:
            with self.subTest(name=name[:12]):
                with self.assertRaises(errors.GenerationError) as raised:
                    rules.reject(name)
                self.assertEqual(raised.exception.code, "GENERATE_IDENTIFIER")

    def test_a_hostile_delimiter_is_refused(self):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace('bk_delimiter: "||"', 'bk_delimiter: "a\\nb"'),
        )
        code, _, err = self.run_cli(["generate", "--target", "all"])
        self.assertEqual(code, 1)
        self.assertIn("cannot enter generated SQL", err)
        self.assertEqual(self.tree(), {})

    def test_a_hostile_column_type_in_the_snapshot_is_refused(self):
        document = json.loads(METADATA.read_text(encoding="utf-8"))
        for item in document["objects"]:
            for column in item["columns"]:
                if column["name"] == "CUSTOMER_NO":
                    column["data_type"] = "VARCHAR2(10); DROP TABLE X"
        self.write("metadata/CDC_VIEW.json", json.dumps(document))
        code, _, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertIn("unusable data type", err)
        self.assertEqual(self.tree(), {})


class RefusalTests(GenerateTestCase):
    """Coded refusals of section 5 and the increment's own scope."""

    def test_the_odt_target_generates_the_odt_phase(self):
        """L5 supersedes the pre-L5 refusal this placeholder encoded.

        L3's own note declares the refusal temporary ("``--target odt`` refuses
        one line until task L5"), so the replacement is strictly stronger: exit
        0, an empty stderr, the exact ODT tree of section 11 and a manifest that
        records it, instead of one error line and no file. Authorized deviation
        D-2 of `docs/tasks/L5.md`.
        """

        code, out, err = self.run_cli(["generate", "--target", "odt"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertNotIn("GENERATE_TARGET_UNBUILT", out)
        self.assertTrue(
            out.endswith("for 1 hub, 0 links, 1 satellite.\n"), out
        )
        self.assertEqual(
            sorted(self.tree()),
            sorted(
                [
                    "manifest.json",
                    "odt/dataflows/HUB_CUSTOMER.py",
                    "odt/dataflows/SAT_CUSTOMER_CDC.py",
                    "odt/deploy.py",
                    "odt/entities.py",
                    "odt/workflow.py",
                ]
            ),
        )

    def test_the_all_target_generates_the_three_phases_of_this_build(self):
        code, out, _ = self.run_cli(["generate", "--target", "all"])
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith("for 1 hub, 0 links, 1 satellite.\n"))
        # T7 re-pin: the default target writes out/ddl, out/load and out/odt,
        # and the summary count is the number of files the tree holds.
        self.assertEqual(
            sorted(self.tree()),
            sorted(
                SLICE_FILES
                + (
                    "load/HUB_CUSTOMER.sql",
                    "load/SAT_CUSTOMER_CDC.sql",
                    "load/run_batch.sql",
                    "odt/dataflows/HUB_CUSTOMER.py",
                    "odt/dataflows/SAT_CUSTOMER_CDC.py",
                    "odt/deploy.py",
                    "odt/entities.py",
                    "odt/workflow.py",
                )
            ),
        )
        self.assertIn(
            f"Generated {len(self.tree())} files in out", out.splitlines()[-1]
        )

    def test_a_missing_model_is_one_error_line(self):
        (self.root / "acp_model.yaml").unlink()
        code, out, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err, "Error: acp_model.yaml is missing.\n")

    def test_a_missing_snapshot_is_one_error_line(self):
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        code, _, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertIn("metadata/CDC_VIEW.json is missing", err)

    def test_an_unknown_column_refuses(self):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("business_key: [CUSTOMER_NO]", "business_key: [CUSTOMER_ID]"),
        )
        code, _, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 1)
        self.assertIn("CUSTOMER_V.CUSTOMER_ID is not a column", err)

    def test_a_multi_active_satellite_of_l4_generates_its_table(self):
        """L4 supersedes the pre-L4 refusal: the pattern generates its table.

        ``EMAIL`` is the sub-sequence of the slice's satellite and
        ``FIRST_NAME`` its attribute, so the key and the columns are the
        multi-active ones of section 10.2. The "nothing is published on a
        refusal" half of the old assertion stays covered by
        ``test_a_column_the_snapshot_does_not_hold_refuses`` and
        ``test_the_out_argument_is_contained_in_the_workspace``.
        """

        text = SLICE_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("type: standard", "type: multi_active").replace(
                "columns: [FIRST_NAME, LAST_NAME, BIRTH_DATE, EMAIL]",
                "subsequence: [EMAIL]\n        columns: [FIRST_NAME]",
            ),
        )
        code, _, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        self.assertNotIn("GENERATE_RULE_MISSING", err)
        self.assertEqual(sorted(self.tree()), sorted(SLICE_DDL + ("manifest.json",)))
        ddl = self.text(SATELLITES)
        self.assertIn(
            "  CONSTRAINT PK_SAT_CUSTOMER_CDC PRIMARY KEY "
            "(HK_CUSTOMER, LOAD_DTS, EMAIL)",
            ddl,
        )
        self.assertIn("  EMAIL VARCHAR2(120),", ddl)
        self.assertIn("  HASHDIFF RAW(32) NOT NULL,", ddl)
        self.assertIn("  FIRST_NAME VARCHAR2(60),", ddl)
        self.assertIn("'0' AS EMAIL,", ddl)

    def test_the_out_argument_is_contained_in_the_workspace(self):
        for value in ("../escape", "/absolute", "C:relative", "\\\\server\\share"):
            with self.subTest(value=value):
                code, out, err = self.run_cli(
                    ["generate", "--target", "ddl", "--out", value]
                )
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("Error: "))

    def test_misuse_stays_argparse(self):
        code, out, err = self.run_cli(["generate", "--target", "bogus"])
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        self.assertIn("usage: acpgen generate", err)
        self.assertIn("acpgen generate: error:", err)


class PresentationTests(GenerateTestCase):
    """Section 5.2 for this command's console output."""

    def test_the_summary_is_the_only_last_line(self):
        code, out = self.run_generate()
        lines = out.splitlines()
        self.assertEqual(code, 0)
        self.assertEqual(
            lines[-1], "Generated 4 files in out for 1 hub, 0 links, 1 satellite."
        )
        self.assertEqual(len([line for line in lines if line.startswith("Generated")]), 1)

    def test_no_line_is_wider_than_eighty_columns_or_non_ascii(self):
        _, out = self.run_generate()
        for line in out.splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), presentation.MAX_LINE)
                self.assertEqual(line, line.encode("ascii", "ignore").decode())
                self.assertNotIn("\x1b", line)

    def test_the_table_names_every_artifact_and_the_manifest(self):
        _, out = self.run_generate()
        for relative in SLICE_DDL:
            with self.subTest(relative=relative):
                self.assertIn(relative, out)
        self.assertIn("manifest.json", out)

    def test_the_output_is_identical_when_the_environment_changes(self):
        _, first = self.run_generate()
        for environ in ({"TERM": "dumb"}, {"NO_COLOR": "1"}, {"COLUMNS": "40"}):
            with self.subTest(environ=environ):
                os.chdir(self.root)
                out = io.StringIO()
                err = io.StringIO()
                try:
                    with mock.patch.dict(os.environ, environ, clear=False):
                        with contextlib.redirect_stdout(out):
                            with contextlib.redirect_stderr(err):
                                cli.main(["generate", "--target", "ddl"])
                finally:
                    log.reset()
                self.assertEqual(out.getvalue(), first)

    def test_two_runs_print_the_same_output(self):
        _, first = self.run_generate()
        _, second = self.run_generate()
        self.assertEqual(first, second)


class CredentialTests(GenerateTestCase):
    """No credential key or value reaches out/, the log, stdout or the manifest."""

    def test_a_conn_file_in_the_workspace_never_reaches_the_tree(self):
        marker = "s3cr3t-sentinel-value"
        self.write(
            "conn.yaml",
            "source:\n"
            "  dsn: host:1521/service\n"
            "  user: ACPGEN_READ\n"
            "  password_env: ACPGEN_SRC_PWD\n"
            f"  password: {marker}\n",
        )
        with mock.patch.dict(os.environ, {"ACPGEN_SRC_PWD": marker}, clear=False):
            code, out, err = self.run_cli(["generate", "--target", "all"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        log_text = (self.root / "acpgen.log").read_text(encoding="utf-8")
        for relative, data in self.tree().items():
            text = data.decode("ascii").lower()
            with self.subTest(relative=relative):
                for key in ("dsn", "password", "password_env", "acpgen_read"):
                    self.assertNotIn(key, text)
        for blob in (out, err, log_text):
            with self.subTest(stream=blob[:20]):
                self.assertNotIn(marker, blob)
                self.assertNotIn("ACPGEN_SRC_PWD", blob)
                self.assertNotIn("host:1521/service", blob)
                self.assertNotIn("ACPGEN_READ", blob)

    def test_the_manifest_holds_names_paths_orders_and_hashes_only(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        allowed = set(manifest.HEADER_KEYS) | set(manifest.ENTRY_KEYS)
        self.assertEqual(set(document), set(manifest.HEADER_KEYS))
        for entry in document["objects"]:
            with self.subTest(entry=entry["artifact"]):
                self.assertEqual(set(entry), set(manifest.ENTRY_KEYS))
                self.assertLessEqual(set(entry), allowed)


class ModuleApiTests(GenerateTestCase):
    """The small pure helpers this increment adds."""

    def test_hk_column_strips_the_kind_prefix(self):
        conventions = model.Conventions()
        self.assertEqual(sqlgen.hk_column("HUB_CUSTOMER", conventions), "HK_CUSTOMER")
        self.assertEqual(
            sqlgen.hk_column("LNK_ORDER_PRODUCT", conventions), "HK_ORDER_PRODUCT"
        )
        self.assertEqual(sqlgen.hk_column("SOMETHING", conventions), "HK_SOMETHING")

    def test_phases_of_a_target(self):
        self.assertEqual(
            generate.phases_of("ddl"), (rules.PHASE_DDL,)
        )
        self.assertEqual(
            generate.phases_of("load"), (rules.PHASE_LOAD,)
        )
        self.assertEqual(
            generate.phases_of("odt"), (generate.odtgen.PHASE_ODT,)
        )
        # T7 re-pin: ``all`` is the three phases of section 11.
        self.assertEqual(
            generate.phases_of("all"),
            (rules.PHASE_DDL, rules.PHASE_LOAD, generate.odtgen.PHASE_ODT),
        )

    def test_the_workspace_helper_accepts_a_workspace_instance(self):
        base = workspace.Workspace(self.root)
        self.assertIs(generate._workspace(base), base)

    def test_the_rules_comment_text_keeps_one_printable_line(self):
        self.assertEqual(rules.comment_text("a\nb\tc"), "a?b?c")
        self.assertEqual(len(rules.comment_text("x" * 200, 20)), 20)

    def test_the_snapshot_reader_rejects_another_schema(self):
        document = json.loads(METADATA.read_text(encoding="utf-8"))
        document["schema"] = "OTHER_SCHEMA"
        self.write("metadata/OTHER.json", json.dumps(document))
        (self.root / "metadata" / "CDC_VIEW.json").write_text(
            json.dumps(document), encoding="utf-8"
        )
        current = model.load_model(self.root / "acp_model.yaml")
        base = workspace.Workspace(self.root)
        with self.assertRaises(errors.GenerationError) as raised:
            generate._snapshot(base, current)
        self.assertEqual(raised.exception.code, "GENERATE_SNAPSHOT_SCHEMA")

    def test_a_snapshot_object_without_a_column_is_a_coded_refusal(self):
        found = snapshot.Snapshot.load(METADATA)
        with self.assertRaises(errors.GenerationError) as raised:
            sqlgen.column_type(found, "CUSTOMER_V", "NOPE")
        self.assertEqual(raised.exception.code, "GENERATE_COLUMN_MISSING")


if __name__ == "__main__":
    unittest.main()
