"""``generate --target load`` (task L3): the load SQL of section 10, offline.

What this module proves, and what it does not:

- one load file per object plus ``run_batch.sql``, byte-for-byte as the goldens
  under ``tests/fixtures/golden/`` describe them, for a hub/satellite slice and
  for a link slice;
- INSERT-missing only: ``WHERE NOT EXISTS`` against the target, no ``MERGE``
  anywhere;
- statement 1 is the initial load and statement 2 the micro-batch delta, whose
  window is the ``(CDC_TS, CDC_SCN)`` watermark widened by the overlap;
- ``LOAD_DTS`` is the row's ``CDC_TS`` and no statement reads the clock;
- the hash key and ``HASHDIFF`` use the normalization of section 10.1, with the
  pinned NLS masks of a date or number column;
- every load value is a bind variable, and the record source appears only in a
  comment;
- ``run_batch.sql`` carries the control statements of section 10.4 in the
  execution order hubs, then links, then satellites.

**Blocked, not proven here** (the goldens are the accepted offline substitute,
never a claim that the load ran): ``BLK-ORACLE-06`` - section 15.7, the initial
load then micro-batch on a test data set - and ``BLK-NLS-HASH`` - hash stability
under a real NLS session.
"""

import argparse
import contextlib
import hashlib
import io
import json
import os
import re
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

from acpgen import errors, generate, log, manifest, model, presentation  # noqa: E402
from acpgen import rules, sqlgen  # noqa: E402

GOLDEN = TESTS_DIR / "fixtures" / "golden"
METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"
SLICE_MODEL = GOLDEN / "acp_model.yaml"
LINK_MODEL = GOLDEN / "link" / "acp_model.yaml"

SLICE_LOAD = ("load/HUB_CUSTOMER.sql", "load/SAT_CUSTOMER_CDC.sql", "load/run_batch.sql")
LINK_LOAD = (
    "load/LNK_ORDER_PRODUCT.sql",
    "load/SAT_ORDER_PRODUCT_LINE.sql",
    "load/run_batch.sql",
)
BATCH = "load/run_batch.sql"

MIXED_MODEL = """version: 1
source:
  schema: CDC_VIEW
  record_source_pattern: "CDC_VIEW.{table}"
target:
  rdv_schema: RDV
tables:
  # The order-line view comes first on purpose: the run order is the rule's,
  # not the document's.
  - name: ORDER_LINE_V
    selected: true
    origin: user
    hubs: []
    links:
      - name: LNK_ORDER_PRODUCT
        hubs:
          - {hub: HUB_ORDER, columns: [ORDER_NO]}
          - {hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}
    satellites:
      - name: SAT_ORDER_LINE
        parent: LNK_ORDER_PRODUCT
        type: standard
        columns: [QUANTITY]

  - name: CUSTOMER_V
    selected: true
    origin: user
    hubs:
      - name: HUB_CUSTOMER
        business_key: [CUSTOMER_NO]
    links: []
    satellites:
      - name: SAT_CUSTOMER_CDC
        parent: HUB_CUSTOMER
        type: standard
        columns: [FIRST_NAME]

pits: []
bridges: []
"""


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def find_literals(line):
    """Return the SQL string literals of one line, unescaped."""

    return [
        match.replace("''", "'")
        for match in re.findall(r"'((?:[^']|'')*)'", line)
    ]


class LoadTestCase(unittest.TestCase):
    """A temporary workspace with the committed snapshot and one slice model."""

    model_fixture = SLICE_MODEL

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(METADATA, self.root / "metadata" / "CDC_VIEW.json")
        shutil.copyfile(self.model_fixture, self.root / "acp_model.yaml")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def args(self, **kwargs):
        values = dict(command="generate", target="load", out="out", verbose=False)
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
                code = __import__("acpgen.cli", fromlist=["main"]).main(argv)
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
        """Return the statement lines of one artifact, comments removed."""

        return [
            line
            for line in self.text(relative).splitlines()
            if line and not line.startswith("--")
        ]

    def comments(self, relative):
        return [
            line
            for line in self.text(relative).splitlines()
            if line.startswith("--")
        ]


class LoadGoldenTests(LoadTestCase):
    """The load files of the one-table slice, byte-for-byte against the goldens."""

    def test_the_load_files_are_the_goldens(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        for relative in SLICE_LOAD:
            with self.subTest(relative=relative):
                expected = (GOLDEN / relative).read_text(encoding="ascii")
                self.assertEqual(self.text(relative), expected)

    def test_the_file_set_is_the_load_files_and_the_manifest(self):
        self.run_generate()
        self.assertEqual(sorted(self.tree()), sorted(SLICE_LOAD + ("manifest.json",)))

    def test_every_load_file_is_non_empty(self):
        self.run_generate()
        for relative, data in self.tree().items():
            with self.subTest(relative=relative):
                self.assertTrue(data)

    def test_the_link_slice_is_the_link_goldens(self):
        shutil.copyfile(LINK_MODEL, self.root / "acp_model.yaml")
        code, _ = self.run_generate()
        self.assertEqual(code, 0)
        for relative in LINK_LOAD:
            with self.subTest(relative=relative):
                expected = (GOLDEN / "link" / relative).read_text(encoding="ascii")
                self.assertEqual(self.text(relative), expected)

    def test_no_load_line_is_wider_than_eighty_columns_or_non_ascii(self):
        self.run_generate()
        for relative in SLICE_LOAD:
            for line in self.text(relative).splitlines():
                with self.subTest(relative=relative, line=line[:40]):
                    self.assertLessEqual(len(line), presentation.MAX_LINE)
                    self.assertEqual(line, line.encode("ascii", "ignore").decode())

    def test_a_golden_line_is_never_wider_than_eighty_columns(self):
        for path in sorted((GOLDEN / "load").glob("*.sql")):
            for line in path.read_text(encoding="ascii").splitlines():
                with self.subTest(path=path.name, line=line[:40]):
                    self.assertLessEqual(len(line), presentation.MAX_LINE)


class InsertMissingTests(LoadTestCase):
    """Section 10.3: insert missing rows, never a MERGE."""

    def test_no_load_statement_contains_merge(self):
        self.run_generate()
        for relative in SLICE_LOAD:
            for line in self.statements(relative):
                with self.subTest(relative=relative, line=line[:40]):
                    self.assertNotIn("MERGE", line.upper())

    def test_every_object_file_inserts_the_missing_hash_keys(self):
        self.run_generate()
        hub = self.text("load/HUB_CUSTOMER.sql")
        self.assertEqual(hub.count("INSERT INTO RDV.HUB_CUSTOMER ("), 2)
        self.assertEqual(hub.count("WHERE NOT EXISTS ("), 2)

    def test_a_hub_keeps_one_row_per_hash_key_of_the_batch(self):
        self.run_generate()
        text = self.text("load/HUB_CUSTOMER.sql")
        # DB-3 re-pin: the key is grouped by the hash key alone and the business
        # key comes from the first appearance through KEEP (DENSE_RANK FIRST),
        # so a second business-key spelling of one hash key cannot add a row.
        self.assertIn("GROUP BY s.HK_CUSTOMER", text)
        self.assertNotIn("GROUP BY s.HK_CUSTOMER, s.CUSTOMER_NO", text)
        self.assertIn(
            "MIN(s.CUSTOMER_NO) KEEP (DENSE_RANK FIRST ORDER BY s.LOAD_DTS,\n"
            "      s.CDC_SCN) AS CUSTOMER_NO",
            text,
        )
        self.assertIn("MIN(s.LOAD_DTS) AS LOAD_DTS", text)
        self.assertIn("WHERE t.HK_CUSTOMER = f.HK_CUSTOMER", text)
        # Both failure branches of a second grouping column are stated.
        self.assertIn("ORA-00001", text)
        self.assertIn("accepts a duplicate\n-- hash key when they differ", text)

    def test_a_link_projects_the_hub_keys_of_the_first_appearance(self):
        shutil.copyfile(LINK_MODEL, self.root / "acp_model.yaml")
        code, _ = self.run_generate()
        self.assertEqual(code, 0)
        text = self.text("load/LNK_ORDER_PRODUCT.sql")
        # DB-1 and DB-3 together: no tuple repr of the link's owner list, and
        # one GROUP BY column, so the statement is parseable and single-valued.
        self.assertNotIn("s.(", text)
        self.assertNotIn("[", text)
        self.assertIn("GROUP BY s.HK_ORDER_PRODUCT", text)
        for name in ("HK_ORDER", "HK_PRODUCT"):
            with self.subTest(name=name):
                self.assertIn(
                    f"MIN(s.{name}) KEEP (DENSE_RANK FIRST ORDER BY"
                    " s.LOAD_DTS,",
                    text,
                )

    def test_a_satellite_compares_the_hashdiff_with_the_latest_known_value(self):
        self.run_generate()
        text = self.text("load/SAT_CUSTOMER_CDC.sql")
        self.assertIn("LEFT JOIN known k", text)
        self.assertIn("AND (k.HK_CUSTOMER IS NULL", text)
        self.assertIn("OR k.HASHDIFF <> l.HASHDIFF", text)

    def test_a_satellite_keeps_every_changed_version_of_the_batch(self):
        self.run_generate()
        text = self.text("load/SAT_CUSTOMER_CDC.sql")
        # DB-19 re-pin: one representative per (hash key, LOAD_DTS) - not one
        # row per hash key - and a LAG chain in (CDC_TS, CDC_SCN) order, so two
        # updates of one key inside one batch keep both versions.
        self.assertIn("ROW_NUMBER() OVER (", text)
        self.assertIn("PARTITION BY s.HK_CUSTOMER, s.LOAD_DTS", text)
        self.assertIn("ORDER BY s.CDC_TS, s.CDC_SCN) AS RN", text)
        self.assertIn("WHERE v.RN = 1", text)
        self.assertIn("LAG(v.HASHDIFF) OVER (", text)
        self.assertIn("PARTITION BY v.HK_CUSTOMER", text)
        self.assertIn("ORDER BY v.LOAD_DTS, v.CDC_SCN)", text)
        self.assertIn(") AS PREV_HASHDIFF", text)
        self.assertIn("OR (l.PREV_HASHDIFF IS NOT NULL", text)
        self.assertIn("AND l.PREV_HASHDIFF <> l.HASHDIFF);", text)

    def test_the_known_hashdiff_is_the_latest_stored_row(self):
        self.run_generate()
        text = self.text("load/SAT_CUSTOMER_CDC.sql")
        self.assertIn("SELECT u.HK_CUSTOMER, MAX(u.LOAD_DTS) AS LOAD_DTS", text)
        self.assertIn("AND m.LOAD_DTS = k.LOAD_DTS", text)


class WindowTests(LoadTestCase):
    """Section 10.4: initial load, then the (CDC_TS, CDC_SCN) delta."""

    def test_each_object_file_carries_the_initial_load_first(self):
        self.run_generate()
        for relative in ("load/HUB_CUSTOMER.sql", "load/SAT_CUSTOMER_CDC.sql"):
            text = self.text(relative)
            with self.subTest(relative=relative):
                first = text.index("-- statement 1 of 2")
                second = text.index("-- statement 2 of 2")
                self.assertLess(first, second)
                self.assertIn("initial load", text[first:second])

    def test_the_initial_load_reads_the_whole_view_under_the_pinned_scn(self):
        self.run_generate()
        text = self.text("load/HUB_CUSTOMER.sql")
        initial = text[: text.index("-- statement 2 of 2")]
        statements = [
            line
            for line in initial.splitlines()
            if line and not line.startswith("--")
        ]
        self.assertIn("  WHERE c.CDC_SCN <= :batch_scn", statements)
        for line in statements:
            with self.subTest(line=line[:40]):
                self.assertNotIn(":watermark_ts", line)

    def test_the_delta_applies_the_watermark_with_the_overlap_and_the_scn(self):
        self.run_generate()
        text = self.text("load/HUB_CUSTOMER.sql")
        delta = text[text.index("-- statement 2 of 2"):]
        self.assertIn("AND (c.CDC_TS >= :watermark_ts", delta)
        self.assertIn("      - NUMTODSINTERVAL(:overlap_seconds, 'SECOND')", delta)
        self.assertIn("      OR c.CDC_SCN > :watermark_scn)", delta)

    def test_the_overlap_default_is_the_rule_table_one(self):
        self.run_generate()
        self.assertIn(
            f"--   :overlap_seconds NUMBER(10), {rules.OVERLAP_SECONDS} by default;",
            self.text("load/HUB_CUSTOMER.sql"),
        )

    def test_load_dts_is_the_change_timestamp_and_no_statement_reads_the_clock(self):
        self.run_generate()
        for relative in SLICE_LOAD:
            for line in self.statements(relative):
                with self.subTest(relative=relative, line=line[:40]):
                    for word in ("SYSDATE", "SYSTIMESTAMP", "CURRENT_TIMESTAMP"):
                        self.assertNotIn(word, line.upper())
        self.assertIn("c.CDC_TS AS LOAD_DTS", self.text("load/HUB_CUSTOMER.sql"))


class HashExpressionTests(LoadTestCase):
    """Section 10.1: the normalization, the delimiter and the NLS masks."""

    def test_the_business_key_is_normalized_column_by_column(self):
        self.run_generate()
        text = self.text("load/HUB_CUSTOMER.sql")
        self.assertIn("UPPER(TRIM(NVL(TO_CHAR(c.CUSTOMER_NO), '^^'))), 'SHA256')", text)

    def test_the_hashdiff_joins_every_attribute_with_the_delimiter(self):
        self.run_generate()
        text = self.text("load/SAT_CUSTOMER_CDC.sql")
        self.assertIn("'||'", text)
        self.assertEqual(text.count("UPPER(TRIM(NVL(TO_CHAR("), 10)

    def test_a_date_column_carries_a_pinned_mask_and_language(self):
        self.run_generate()
        text = self.text("load/SAT_CUSTOMER_CDC.sql")
        self.assertIn("'YYYY-MM-DD HH24:MI:SS',", text)
        self.assertIn("'NLS_DATE_LANGUAGE=ENGLISH'), '^^'))) || '||'", text)

    def test_a_number_column_carries_a_pinned_mask_and_numeric_characters(self):
        shutil.copyfile(LINK_MODEL, self.root / "acp_model.yaml")
        self.run_generate()
        text = self.text("load/SAT_ORDER_PRODUCT_LINE.sql")
        self.assertIn(f"'{rules.NUMBER_MASK}',", text)
        self.assertIn("'NLS_NUMERIC_CHARACTERS=''.,'''), '^^'))) || '||'", text)

    def test_the_cdc_columns_stay_out_of_the_hashdiff(self):
        self.run_generate()
        text = self.text("load/SAT_CUSTOMER_CDC.sql")
        start = text.index("AS HASHDIFF")
        block = text[max(0, start - 700):start]
        self.assertNotIn("c.CDC_TS", block)
        self.assertNotIn("c.CDC_OP", block)
        self.assertNotIn("c.CDC_SCN", block)

    def test_the_link_hash_key_is_the_concatenation_of_the_hub_keys(self):
        shutil.copyfile(LINK_MODEL, self.root / "acp_model.yaml")
        self.run_generate()
        text = self.text("load/LNK_ORDER_PRODUCT.sql")
        self.assertIn("UPPER(TRIM(NVL(TO_CHAR(c.ORDER_NO), '^^'))) || '||'", text)
        self.assertIn(
            "|| UPPER(TRIM(NVL(TO_CHAR(c.PRODUCT_CODE), '^^'))), 'SHA256')", text
        )
        self.assertIn("AS HK_ORDER_PRODUCT", text)
        self.assertIn("AS HK_ORDER", text)
        self.assertIn("AS HK_PRODUCT", text)

    def test_a_md5_model_hashes_with_md5(self):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        (self.root / "acp_model.yaml").write_text(
            text.replace("hash_algorithm: SHA256", "hash_algorithm: MD5"),
            encoding="utf-8",
        )
        self.run_generate()
        self.assertIn("'MD5')", self.text("load/HUB_CUSTOMER.sql"))


class BindTests(LoadTestCase):
    """Every load value is a bind variable; the record source stays a comment."""

    def test_the_record_source_is_a_bind_and_its_value_only_a_comment(self):
        self.run_generate()
        text = self.text("load/HUB_CUSTOMER.sql")
        self.assertIn(":record_source", text)
        self.assertNotIn("'CDC_VIEW.CUSTOMER_V'", text)
        self.assertIn("--   :record_source VARCHAR2(100), bound to CDC_VIEW.CUSTOMER_V.",
                      text)
        for line in self.statements("load/HUB_CUSTOMER.sql"):
            with self.subTest(line=line[:40]):
                self.assertNotIn(":record_source  ", line)
                self.assertNotIn("bound to", line)

    def test_the_batch_parameters_are_binds(self):
        self.run_generate()
        text = self.text("load/HUB_CUSTOMER.sql")
        for bind in (
            ":batch_scn",
            ":watermark_ts",
            ":watermark_scn",
            ":overlap_seconds",
            ":record_source",
        ):
            with self.subTest(bind=bind):
                self.assertIn(bind, text)

    def test_the_only_string_literals_are_the_conventions_and_the_masks(self):
        self.run_generate()
        allowed = {
            "^^",
            "||",
            "SHA256",
            "YYYY-MM-DD HH24:MI:SS",
            "NLS_DATE_LANGUAGE=ENGLISH",
            "SECOND",
        }
        for relative in ("load/HUB_CUSTOMER.sql", "load/SAT_CUSTOMER_CDC.sql"):
            found = set()
            for line in self.statements(relative):
                found.update(find_literals(line))
            with self.subTest(relative=relative):
                self.assertLessEqual(found, allowed)
                self.assertIn("^^", found)
                self.assertNotIn("CDC_VIEW.CUSTOMER_V", found)

    def test_a_delimiter_of_the_model_reaches_the_statement(self):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        (self.root / "acp_model.yaml").write_text(
            text.replace('bk_delimiter: "||"', 'bk_delimiter: "~"'), encoding="utf-8"
        )
        self.run_generate()
        satellite = self.text("load/SAT_CUSTOMER_CDC.sql")
        self.assertIn("'~'", satellite)
        self.assertNotIn("'||'", satellite)


class BatchFileTests(LoadTestCase):
    """``run_batch.sql``: the ordered control statements of section 10.4."""

    def test_the_batch_pins_one_read_scn(self):
        self.run_generate()
        text = self.text(BATCH)
        self.assertIn("SELECT DBMS_FLASHBACK.GET_SYSTEM_CHANGE_NUMBER AS BATCH_SCN", text)
        self.assertIn("FROM dual;", text)

    def test_the_batch_reads_the_watermark_of_every_object(self):
        self.run_generate()
        text = self.text(BATCH)
        self.assertIn("SELECT", text)
        self.assertIn("c.OBJECT_NAME, c.LOAD_PHASE, c.LAST_CDC_TS, c.LAST_CDC_SCN,", text)
        self.assertIn("ORDER BY c.OBJECT_NAME, c.LOAD_PHASE;", text)

    def test_the_batch_opens_the_control_row_and_locks_it_without_waiting(self):
        self.run_generate()
        text = self.text(BATCH)
        self.assertIn("INSERT INTO RDV.RDV_LOAD_CONTROL (", text)
        self.assertIn("WHERE NOT EXISTS (", text)
        self.assertIn("FOR UPDATE NOWAIT;", text)

    def test_the_batch_commits_the_watermark_and_offers_the_operator_override(self):
        self.run_generate()
        text = self.text(BATCH)
        self.assertIn("SET LAST_CDC_TS = :last_cdc_ts,", text)
        self.assertIn("  LAST_CDC_SCN = :last_cdc_scn,", text)
        self.assertIn("  STATUS = :status_done,", text)
        self.assertIn("-- operator override: clear a stale RUNNING batch by hand", text)
        self.assertIn("WHERE STATUS = :status_running", text)

    def test_the_run_order_is_hubs_then_links_then_satellites(self):
        (self.root / "acp_model.yaml").write_text(MIXED_MODEL, encoding="utf-8")
        self.run_generate()
        text = self.text(BATCH)
        order = text[text.index("-- step 4:"):text.index("-- step 5:")]
        names = [
            line.split()[2]
            for line in order.splitlines()
            if line.startswith("--   ") and line.split()[1].isdigit()
        ]
        self.assertEqual(
            names,
            ["HUB_CUSTOMER", "LNK_ORDER_PRODUCT", "SAT_CUSTOMER_CDC",
             "SAT_ORDER_LINE"],
        )

    def test_the_batch_file_is_plain_ascii_and_ends_with_one_newline(self):
        self.run_generate()
        data = (self.root / "out" / BATCH).read_bytes()
        self.assertEqual(data, data.decode("ascii").encode("ascii"))
        self.assertTrue(data.endswith(b"\n"))
        self.assertFalse(data.endswith(b"\n\n"))


class LoadScopeTests(LoadTestCase):
    """The target switch and the refusals that belong to the load phase."""

    def test_the_load_target_writes_no_ddl_file(self):
        self.run_generate()
        self.assertFalse(any(name.startswith("ddl/") for name in self.tree()))

    def test_the_ddl_target_writes_no_load_file(self):
        self.run_generate(target="ddl")
        self.assertFalse(any(name.startswith("load/") for name in self.tree()))

    def test_the_all_target_writes_both_phases(self):
        self.run_generate(target="all")
        names = set(self.tree())
        self.assertIn("ddl/00_control.sql", names)
        self.assertIn(BATCH, names)

    def test_an_effectivity_satellite_of_l4_generates_its_load_file(self):
        """L4 supersedes the pre-L4 refusal: the pattern generates its load file.

        The slice's satellite becomes an effectivity satellite that declares no
        attribute, so its file carries the open branch and the close branch of
        section 10.3 and no data-modifying statement of its own. The "nothing is
        published on a refusal" half of the old assertion stays covered by
        ``test_a_column_the_snapshot_does_not_hold_refuses``.
        """

        text = SLICE_MODEL.read_text(encoding="utf-8")
        (self.root / "acp_model.yaml").write_text(
            text.replace("type: standard", "type: effectivity").replace(
                "columns: [FIRST_NAME, LAST_NAME, BIRTH_DATE, EMAIL]",
                "columns: []",
            ),
            encoding="utf-8",
        )
        code, out, err = self.run_cli(["generate", "--target", "load"])
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        self.assertNotIn("GENERATE_RULE_MISSING", err)
        self.assertEqual(sorted(self.tree()), sorted(SLICE_LOAD + ("manifest.json",)))
        self.assertIn("load/SAT_CUSTOMER_CDC.sql", self.tree())
        self.assertIn("load/SAT_CUSTOMER_CDC.sql", out)
        sql = self.text("load/SAT_CUSTOMER_CDC.sql")
        self.assertIn("    e.CDC_TS AS START_DTS,", sql)
        self.assertIn("    CAST(NULL AS TIMESTAMP(6)) AS END_DTS,", sql)
        self.assertIn("  WHERE e.IS_ACTIVE = 'Y'", sql)
        self.assertIn("  WHERE e.IS_ACTIVE = 'N'", sql)
        self.assertIn(
            "    k.START_DTS, e.CDC_TS AS END_DTS, 'N' AS IS_ACTIVE", sql
        )
        for line in self.statements("load/SAT_CUSTOMER_CDC.sql"):
            with self.subTest(line=line):
                upper = line.upper()
                self.assertNotIn("UPDATE ", upper)
                self.assertNotIn("DELETE ", upper)
                self.assertNotIn("MERGE", upper)

    def test_a_column_the_snapshot_does_not_hold_refuses(self):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        (self.root / "acp_model.yaml").write_text(
            text.replace(
                "columns: [FIRST_NAME, LAST_NAME, BIRTH_DATE, EMAIL]",
                "columns: [FIRST_NAME, LAST_NAME, BIRTH_DATE, MISSING_COLUMN]",
            ),
            encoding="utf-8",
        )
        code, _, err = self.run_cli(["generate", "--target", "load"])
        self.assertEqual(code, 1)
        self.assertIn("CUSTOMER_V.MISSING_COLUMN is not a column", err)
        self.assertEqual(self.tree(), {})


class LoadManifestTests(LoadTestCase):
    """The manifest of a load-only tree still hashes every artifact."""

    def test_every_load_artifact_is_hashed_in_the_manifest(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        entries = {entry["artifact"]: entry for entry in document["objects"]}
        self.assertEqual(set(entries), set(SLICE_LOAD))
        for relative, entry in entries.items():
            with self.subTest(relative=relative):
                self.assertEqual(entry["phase"], rules.PHASE_LOAD)
                self.assertEqual(
                    entry["sha256"], _sha((self.root / "out" / relative).read_bytes())
                )

    def test_the_batch_entry_is_last_and_named_run_batch(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        last = document["objects"][-1]
        self.assertEqual((last["kind"], last["name"]), ("batch", "RUN_BATCH"))
        self.assertEqual(last["artifact"], BATCH)

    def test_the_load_entries_follow_the_execution_order(self):
        self.run_generate()
        document = json.loads(self.text("manifest.json"))
        kinds = [entry["kind"] for entry in document["objects"]]
        self.assertEqual(kinds, ["hub", "satellite", "batch"])

    def test_two_load_runs_are_byte_identical(self):
        self.run_generate(out="run1")
        self.run_generate(out="run2")
        self.assertEqual(self.tree("run1"), self.tree("run2"))

    def test_the_header_of_a_load_file_carries_the_model_hash(self):
        self.run_generate()
        digest = _sha((self.root / "acp_model.yaml").read_bytes())
        lines = self.text("load/HUB_CUSTOMER.sql").splitlines()
        self.assertEqual(lines[0], "-- " + manifest.HEADER)
        self.assertEqual(lines[2], "-- " + digest)


class LoadSummaryTests(LoadTestCase):
    """Section 5.2 for the load phase."""

    def test_the_summary_counts_the_objects_of_the_model(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines()[-1],
            "Generated 4 files in out for 1 hub, 0 links, 1 satellite.",
        )

    def test_the_link_slice_summarises_one_link(self):
        shutil.copyfile(LINK_MODEL, self.root / "acp_model.yaml")
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines()[-1],
            "Generated 4 files in out for 0 hubs, 1 link, 1 satellite.",
        )

    def test_the_table_lists_the_three_load_files(self):
        _, out = self.run_generate()
        for relative in SLICE_LOAD:
            with self.subTest(relative=relative):
                self.assertIn(relative, out)

    def test_no_console_line_is_wider_than_eighty_columns(self):
        _, out = self.run_generate()
        for line in out.splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), presentation.MAX_LINE)


class RuleUseTests(LoadTestCase):
    """The load SQL is driven by LOAD_RULES, not by a second copy of the rules."""

    def test_every_rule_names_a_sql_template_and_an_odt_template(self):
        for kind, rule in rules.LOAD_RULES.items():
            with self.subTest(kind=kind):
                self.assertTrue(rule.sql_template.endswith("_insert_missing"))
                self.assertTrue(rule.odt_template.startswith("odt/dataflows/"))

    def test_a_kind_without_a_rule_is_refused_by_sqlgen(self):
        """The intent survives L4: a type with no rule is refused, and a declared
        one is classified instead of borrowing another pattern's rules.

        ``record_tracking`` is a declared type of section 10.2 since task L4, so
        the satellite this method seeds reaches ``sqlgen`` through the same
        iteration as a standard one; the refusal half moves to a type that has no
        rule at all.
        """

        for unknown in ("bitemporal", ""):
            with self.subTest(unknown=unknown):
                with self.assertRaises(errors.GenerationError) as raised:
                    rules.rule_for(unknown)
                self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")
                with self.assertRaises(errors.GenerationError) as raised:
                    rules.rule_for_satellite(unknown)
                self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")
        current = model.Model.from_mapping(
            {
                "version": 1,
                "source": {"schema": "CDC_VIEW"},
                "tables": [
                    {
                        "name": "CUSTOMER_V",
                        "selected": True,
                        "hubs": [{"name": "HUB_CUSTOMER",
                                  "business_key": ["CUSTOMER_NO"]}],
                        "satellites": [
                            {
                                "name": "RTS_CUSTOMER",
                                "parent": "HUB_CUSTOMER",
                                "type": "record_tracking",
                            }
                        ],
                    }
                ],
            }
        )
        found = sqlgen.objects(current)
        self.assertEqual(
            [item.name for item in found], ["HUB_CUSTOMER", "RTS_CUSTOMER"]
        )
        self.assertEqual(
            [item.kind for item in found],
            [rules.KIND_HUB, rules.KIND_SATELLITE],
        )

    def test_an_unselected_table_is_not_generated(self):
        text = SLICE_MODEL.read_text(encoding="utf-8")
        (self.root / "acp_model.yaml").write_text(
            text.replace("selected: true", "selected: false"), encoding="utf-8"
        )
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        self.assertEqual(
            sorted(self.tree()), sorted((BATCH, "manifest.json"))
        )
        self.assertTrue(out.endswith("for 0 hubs, 0 links, 0 satellites.\n"))


if __name__ == "__main__":
    unittest.main()
