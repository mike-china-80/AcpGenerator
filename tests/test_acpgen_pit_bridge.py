"""PIT and Bridge generation into the Business Vault (task L6, Part B 10.2-10.3).

What this module proves, offline:

- `generate --target all` writes `ddl/40_pit_bridge.sql`, one `load/<OBJECT>.sql`
  per PIT or Bridge and the ordered `load/run_batch.sql`, byte-for-byte as the
  committed goldens under `tests/fixtures/golden/bv/` describe them;
- the Business Vault DDL targets `target.bv_schema`, creates the snapshot
  calendar `BV_SNAPSHOT_DATES` and fills it with one bind per date, with no
  clock and no literal date;
- the column set is exactly the one of section 10.2 for a PIT
  (`HK_<hub>, SNAPSHOT_DTS, (HK_<sat>, LOAD_DTS_<sat>)...`) and for a Bridge
  (`SNAPSHOT_DTS`, then the hash key of every hub and link of the chain);
- the objects come after every RDV object - hubs, links, satellites, then PIT
  and Bridge - in the manifest, in the report table and in the ODT workflow;
- one `BV_LOAD_RULES` record per BV kind, with the seven frozen fields of
  `acpgen.rules.LoadRule`, drives the SQL **and** the ODT description;
- two runs are byte-identical, `40_pit_bridge.sql` included, every line is plain
  ASCII and at most 80 columns, no statement is a `MERGE` and none reads
  `SYSDATE` or `SYSTIMESTAMP`, every load value is a bind, and no credential key
  reaches `out/`;
- a model that declares no PIT and no Bridge writes no BV artifact, and every
  inconsistent PIT or Bridge is a coded refusal with no published tree;
- a source view renamed `A"B` in the model and in the snapshot is refused by the
  ODT phase through the PIT path and through the Bridge path, by `--target odt`
  and by `--target all`, with one `Error:` line naming the value and no file
  published, and every module of a valid BV tree still compiles.

**Blocked, never "passed" here:** `BLK-PIT-BRIDGE` - no Business Vault schema is
reachable from this environment, so the calendar, the column set and the
statements are goldens, not an execution.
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

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import cli, errors, generate, log, manifest, model, odtgen  # noqa: E402
from acpgen import presentation, rules, snapshot, sqlgen  # noqa: E402

GOLDEN = TESTS_DIR / "fixtures" / "golden"
BV = GOLDEN / "bv"
BV_MODEL = BV / "acp_model.yaml"
BV_METADATA = BV / "metadata" / "CDC_VIEW.json"
SLICE_MODEL = GOLDEN / "acp_model.yaml"
METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"

DDL_BV = "ddl/40_pit_bridge.sql"
PIT = "PIT_CUSTOMER"
BRIDGE = "BRG_PRODUCT"
PIT_LOAD = f"load/{PIT}.sql"
BRIDGE_LOAD = f"load/{BRIDGE}.sql"
RUN_BATCH = "load/run_batch.sql"
MANIFEST = "manifest.json"
CALENDAR = "BV.BV_SNAPSHOT_DATES"

NEEDLES = ("password", "PASSWORD", "passwd", "secret", "token")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _column_lines(block):
    """Return the CREATE TABLE column lines of one block, key clause excluded."""

    lines = []
    for line in block.splitlines():
        if line.startswith("  CONSTRAINT"):
            break
        if line.startswith("  "):
            lines.append(line)
    return lines


class BvTestCase(unittest.TestCase):
    """A temporary workspace with the committed Business Vault fixtures."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(BV_METADATA, self.root / "metadata" / "CDC_VIEW.json")
        shutil.copyfile(BV_MODEL, self.root / "acp_model.yaml")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def model_text(self):
        return (self.root / "acp_model.yaml").read_text(encoding="utf-8")

    def write_model(self, text):
        (self.root / "acp_model.yaml").write_text(text, encoding="utf-8")

    def args(self, **kwargs):
        values = dict(command="generate", target="all", out="out", verbose=False)
        values.update(kwargs)
        return argparse.Namespace(**values)

    def run_generate(self, out="out", target="all"):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = generate.run_generate(
                self.args(out=out, target=target),
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        return code, stream.getvalue()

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

    def golden(self, relative):
        return (BV / relative).read_text(encoding="ascii")


class TreeTests(BvTestCase):
    """The Business Vault artifacts exist, are named by the manifest and match."""

    def test_the_all_target_writes_the_bv_artifacts(self):
        code, _ = self.run_generate()
        self.assertEqual(code, 0)
        tree = self.tree()
        for relative in (DDL_BV, PIT_LOAD, BRIDGE_LOAD):
            with self.subTest(relative=relative):
                self.assertIn(relative, tree)
                self.assertTrue(tree[relative])

    def test_the_bv_artifacts_are_the_committed_goldens(self):
        self.run_generate()
        for relative in (DDL_BV, PIT_LOAD, BRIDGE_LOAD):
            with self.subTest(relative=relative):
                self.assertEqual(self.text(relative), self.golden(relative))

    def test_the_manifest_names_the_bv_objects_after_every_rdv_object(self):
        self.run_generate()
        document = json.loads(self.text(MANIFEST))
        objects = document["objects"]
        kinds = [entry["kind"] for entry in objects]
        # T7 re-pin: one run writes the three phases, so the last three entries
        # of the whole manifest are the ODT artifacts that are not one RDV
        # object. The order of the two SQL phases is untouched.
        sql = [entry for entry in objects if entry["phase"] != "odt"]
        odt = [entry for entry in objects if entry["phase"] == "odt"]
        self.assertEqual(
            [entry["kind"] for entry in sql][-3:], ["pit", "bridge", "batch"]
        )
        self.assertEqual(odt[0]["kind"], "entities")
        self.assertEqual(
            [entry["kind"] for entry in odt][-2:], ["workflow", "deploy"]
        )
        self.assertEqual(kinds.count(sqlgen.KIND_PIT), 3)
        self.assertEqual(kinds.count(sqlgen.KIND_BRIDGE), 3)
        for phase in (rules.PHASE_DDL, rules.PHASE_LOAD):
            with self.subTest(phase=phase):
                phase_kinds = [
                    entry["kind"]
                    for entry in objects
                    if entry["phase"] == phase
                    and entry["kind"] not in ("control", "batch")
                ]
                self.assertEqual(
                    phase_kinds[-2:], [sqlgen.KIND_PIT, sqlgen.KIND_BRIDGE]
                )

    def test_the_report_table_lists_the_bv_rows_after_the_satellites(self):
        code, out = self.run_generate()
        lines = out.splitlines()
        self.assertEqual(code, 0)
        pit_row = [index for index, line in enumerate(lines) if PIT in line]
        satellite_rows = [
            index for index, line in enumerate(lines)
            if line.startswith("ddl") and "satellites" in line
        ]
        self.assertTrue(pit_row and satellite_rows)
        self.assertGreater(min(pit_row), max(satellite_rows))
        self.assertIn(DDL_BV, out)

    def test_the_summary_line_stays_the_last_one(self):
        _, out = self.run_generate()
        lines = out.splitlines()
        self.assertTrue(lines[-1].startswith("Generated "))
        self.assertEqual(len([line for line in lines if line.startswith("Generated")]), 1)
        self.assertTrue(lines[-1].endswith("for 1 hub, 2 links, 4 satellites."))

    def test_run_batch_lists_the_bv_steps_last(self):
        self.run_generate()
        text = self.text(RUN_BATCH)
        self.assertIn("-- then PIT and Bridge.", text)
        self.assertIn(f"load/{PIT}.sql", text)
        self.assertIn(f"load/{BRIDGE}.sql", text)
        self.assertLess(text.index("load/RTS_CUSTOMER.sql"), text.index(PIT_LOAD))

    def test_a_model_without_pit_or_bridge_writes_no_bv_artifact(self):
        shutil.copyfile(SLICE_MODEL, self.root / "acp_model.yaml")
        shutil.copyfile(METADATA, self.root / "metadata" / "CDC_VIEW.json")
        self.run_generate()
        self.assertNotIn(DDL_BV, self.tree())
        self.assertNotIn("-- then PIT and Bridge.", self.text(RUN_BATCH))


class BusinessVaultDdlTests(BvTestCase):
    """Section 10.2 columns, the BV schema and the snapshot calendar."""

    def setUp(self):
        super().setUp()
        self.run_generate()
        self.ddl = self.text(DDL_BV)

    def test_the_ddl_targets_the_bv_schema_only(self):
        self.assertIn("CREATE TABLE BV.BV_SNAPSHOT_DATES (", self.ddl)
        self.assertIn("CREATE TABLE BV.PIT_CUSTOMER (", self.ddl)
        self.assertIn("CREATE TABLE BV.BRG_PRODUCT (", self.ddl)
        for line in self.ddl.splitlines():
            if line.startswith("CREATE TABLE "):
                with self.subTest(line=line):
                    self.assertTrue(line.startswith("CREATE TABLE BV."), line)

    def test_the_snapshot_calendar_is_the_snapshot_dates_table(self):
        self.assertIn(f"CREATE TABLE {CALENDAR} (", self.ddl)
        self.assertIn("  SNAPSHOT_DTS TIMESTAMP(6) NOT NULL,", self.ddl)
        self.assertIn(
            "  CONSTRAINT PK_BV_SNAPSHOT_DATES PRIMARY KEY (SNAPSHOT_DTS)",
            self.ddl,
        )
        self.assertIn(f"INSERT INTO {CALENDAR} (SNAPSHOT_DTS)", self.ddl)
        self.assertIn("SELECT :snapshot_dts AS SNAPSHOT_DTS", self.ddl)
        self.assertIn(f"  SELECT 1 FROM {CALENDAR} d", self.ddl)

    def test_the_pit_carries_the_columns_of_section_10_2(self):
        block = self.ddl.split("CREATE TABLE BV.PIT_CUSTOMER (")[1].split(";")[0]
        columns = [line.strip().rstrip(",").split(" ")[0] for line in _column_lines(block)]
        self.assertEqual(
            columns,
            [
                "HK_CUSTOMER",
                "SNAPSHOT_DTS",
                "HK_SAT_CUSTOMER_CDC",
                "LOAD_DTS_SAT_CUSTOMER_CDC",
                "HK_RTS_CUSTOMER",
                "LOAD_DTS_RTS_CUSTOMER",
            ],
        )
        self.assertIn(
            "  CONSTRAINT PK_PIT_CUSTOMER PRIMARY KEY (HK_CUSTOMER, SNAPSHOT_DTS)",
            block,
        )

    def test_the_bridge_carries_the_columns_of_section_10_2(self):
        block = self.ddl.split("CREATE TABLE BV.BRG_PRODUCT (")[1].split(";")[0]
        columns = [
            line.strip().rstrip(",").split(" ")[0]
            for line in _column_lines(block)
        ]
        self.assertEqual(
            columns,
            [
                "SNAPSHOT_DTS",
                "HK_PRODUCT",
                "HK_ORDER_LINE",
                "HK_ORDER_PRODUCT",
            ],
        )
        self.assertIn("PRIMARY KEY (", block)
        self.assertIn("HK_ORDER_LINE", block)

    def test_the_pit_has_one_hash_key_and_timestamp_pair_per_satellite(self):
        block = self.ddl.split("CREATE TABLE BV.PIT_CUSTOMER (")[1].split(";")[0]
        self.assertIn("  HK_SAT_CUSTOMER_CDC RAW(32) NOT NULL,", block)
        self.assertIn("  LOAD_DTS_SAT_CUSTOMER_CDC TIMESTAMP(6),", block)
        self.assertIn("  HK_RTS_CUSTOMER RAW(32) NOT NULL,", block)
        self.assertIn("  LOAD_DTS_RTS_CUSTOMER TIMESTAMP(6),", block)

    def test_every_bv_table_carries_the_ghost_row_of_section_10_2(self):
        self.assertEqual(self.ddl.count("INSERT INTO BV.PIT_CUSTOMER ("), 1)
        self.assertEqual(self.ddl.count("INSERT INTO BV.BRG_PRODUCT ("), 1)
        self.assertIn("TIMESTAMP '1900-01-01 00:00:00' AS SNAPSHOT_DTS", self.ddl)


class LoadFileTests(BvTestCase):
    """The load files rebuild a snapshot range, with binds only, no clock."""

    def setUp(self):
        super().setUp()
        self.run_generate()

    def test_the_pit_rebuild_binds_the_snapshot_range(self):
        text = self.text(PIT_LOAD)
        for bind in (":snapshot_from_ts", ":snapshot_to_ts"):
            with self.subTest(bind=bind):
                self.assertIn(bind, text)
        self.assertIn("INSERT INTO BV.PIT_CUSTOMER (", text)
        self.assertIn(f"FROM {CALENDAR} s", text)
        self.assertIn("CROSS JOIN snapshots s", text)
        self.assertIn("WHERE NOT EXISTS (", text)

    def test_the_pit_reads_the_latest_satellite_row_at_the_snapshot(self):
        text = self.text(PIT_LOAD)
        for satellite in ("SAT_CUSTOMER_CDC", "RTS_CUSTOMER"):
            with self.subTest(satellite=satellite):
                self.assertIn(f"FROM RDV.{satellite} h", text)
        self.assertIn("<= g.SNAPSHOT_DTS", text)

    def test_the_bridge_joins_the_consecutive_links_on_their_shared_hub(self):
        text = self.text(BRIDGE_LOAD)
        self.assertIn("INSERT INTO BV.BRG_PRODUCT (", text)
        self.assertIn("FROM RDV.LNK_ORDER_LINE l0", text)
        self.assertIn("JOIN RDV.LNK_ORDER_PRODUCT l1", text)
        self.assertIn("ON l1.HK_PRODUCT = l0.HK_PRODUCT", text)
        self.assertIn("CROSS JOIN snapshots s", text)

    def test_no_statement_is_a_merge_and_none_reads_the_clock(self):
        for relative in (DDL_BV, PIT_LOAD, BRIDGE_LOAD, RUN_BATCH):
            for line in self.text(relative).splitlines():
                if line.startswith("--"):
                    continue
                with self.subTest(relative=relative, line=line[:40]):
                    for word in ("MERGE", "SYSDATE", "SYSTIMESTAMP"):
                        self.assertNotIn(word, line.upper())

    def test_the_only_literal_timestamp_is_the_ghost_value(self):
        for relative in (DDL_BV, PIT_LOAD, BRIDGE_LOAD):
            text = self.text(relative)
            for line in text.splitlines():
                if line.startswith("--") or "TIMESTAMP '1900-01-01" in line:
                    continue
                with self.subTest(relative=relative, line=line[:40]):
                    self.assertNotIn("TIMESTAMP '", line.upper())

    def test_no_value_of_the_model_is_an_inline_literal(self):
        for relative in (PIT_LOAD, BRIDGE_LOAD):
            text = self.text(relative)
            for needle in ("'CUSTOMER'", "'PRODUCT'", "'daily'", "'D'"):
                with self.subTest(relative=relative, needle=needle):
                    self.assertNotIn(needle, text)


class RuleRecordTests(unittest.TestCase):
    """One rule record per BV kind, with the seven frozen fields."""

    def test_the_bv_records_carry_the_frozen_fields(self):
        for kind in sqlgen.BV_KIND_ORDER:
            with self.subTest(kind=kind):
                rule = sqlgen.BV_LOAD_RULES[kind]
                self.assertIsInstance(rule, rules.LoadRule)
                self.assertEqual(
                    tuple(field for field in rules.RULE_FIELDS),
                    (
                        "strategy",
                        "key_columns",
                        "compare",
                        "ordering",
                        "overlap",
                        "sql_template",
                        "odt_template",
                    ),
                )
                self.assertEqual(rule.strategy, rules.STRATEGY_INSERT_MISSING)
                self.assertTrue(rule.sql_template)
                self.assertTrue(rule.odt_template)

    def test_the_rdv_rule_table_is_unchanged(self):
        self.assertEqual(
            tuple(rules.LOAD_RULES), (rules.KIND_HUB, rules.KIND_LINK,
                                      rules.KIND_SATELLITE)
        )
        self.assertEqual(rules.KIND_ORDER, ("hub", "link", "satellite"))

    def test_an_unknown_bv_kind_refuses(self):
        with self.assertRaises(errors.GenerationError) as raised:
            sqlgen.bv_rule("bitemporal")
        self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")

    def test_the_key_columns_expand_the_rule_tokens(self):
        rule = sqlgen.bv_rule(sqlgen.KIND_PIT)
        self.assertEqual(
            sqlgen.bv_key_columns(rule, ("HK_CUSTOMER",)),
            ["HK_CUSTOMER", "SNAPSHOT_DTS"],
        )
        bridge = sqlgen.bv_rule(sqlgen.KIND_BRIDGE)
        self.assertEqual(
            sqlgen.bv_key_columns(bridge, ("HK_PRODUCT", "HK_ORDER_LINE")),
            ["SNAPSHOT_DTS", "HK_PRODUCT", "HK_ORDER_LINE"],
        )

    def test_a_rule_with_an_unknown_token_refuses(self):
        rule = rules.LoadRule(
            strategy=rules.STRATEGY_INSERT_MISSING,
            key_columns=("nonsense",),
            compare=sqlgen.COMPARE_SNAPSHOT,
            ordering=(),
            overlap=False,
            sql_template="x",
            odt_template="y",
        )
        with self.assertRaises(errors.GenerationError) as raised:
            sqlgen.bv_key_columns(rule, ("HK_CUSTOMER",))
        self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")


class DeterminismTests(BvTestCase):
    """Two runs are byte-identical, `40_pit_bridge.sql` included."""

    def test_two_runs_are_byte_identical(self):
        self.run_generate(out="run1")
        self.run_generate(out="run2")
        self.assertEqual(self.tree("run1"), self.tree("run2"))

    def test_the_bv_ddl_hash_is_the_same_across_two_runs(self):
        self.run_generate(out="run1")
        self.run_generate(out="run2")
        first = _sha(self.tree("run1")[DDL_BV])
        second = _sha(self.tree("run2")[DDL_BV])
        self.assertEqual(first, second)
        self.assertEqual(first, _sha(self.golden(DDL_BV).encode("ascii")))

    def test_the_manifest_records_the_hash_on_disk(self):
        self.run_generate()
        document = json.loads(self.text(MANIFEST))
        for entry in document["objects"]:
            if entry["kind"] not in (sqlgen.KIND_PIT, sqlgen.KIND_BRIDGE):
                continue
            with self.subTest(name=entry["name"]):
                data = self.tree()[entry["artifact"]]
                self.assertEqual(entry["sha256"], _sha(data))
                self.assertEqual(list(entry), list(manifest.ENTRY_KEYS))


class PresentationTests(BvTestCase):
    """Plain ASCII, at most 80 columns, and no credential anywhere."""

    def setUp(self):
        super().setUp()
        self.run_generate()
        self.run_generate(out="odt-tree", target="odt")

    def test_every_bv_artifact_is_plain_ascii_and_narrow(self):
        for relative in (DDL_BV, PIT_LOAD, BRIDGE_LOAD):
            for line in self.text(relative).splitlines():
                with self.subTest(relative=relative, line=line[:40]):
                    self.assertLessEqual(len(line), presentation.MAX_LINE)
                    self.assertEqual(line, line.encode("ascii", "ignore").decode())

    def test_the_console_keeps_the_contract(self):
        _, out = self.run_generate(out="again")
        for line in out.splitlines():
            with self.subTest(line=line[:40]):
                self.assertLessEqual(len(line), presentation.MAX_LINE)
                self.assertNotIn("\x1b", line)
                self.assertEqual(line, line.encode("ascii", "ignore").decode())

    def test_no_credential_key_reaches_the_bv_artifacts(self):
        (self.root / "conn.yaml").write_text(
            "source:\n  dsn: synthetic\n  user: SYNTHETIC\n"
            "  password_env: ACPGEN_PASSWORD_SENTINEL\n",
            encoding="utf-8",
        )
        self.run_generate(out="sentinel")
        for relative, data in self.tree("sentinel").items():
            text = data.decode("ascii")
            for needle in NEEDLES:
                with self.subTest(relative=relative, needle=needle):
                    self.assertNotIn(needle, text)


class OdtAlignmentTests(BvTestCase):
    """The same rule record drives the SQL and the ODT description."""

    def setUp(self):
        super().setUp()
        self.run_generate(out="sql")
        self.run_generate(out="odt", target="odt")

    def test_the_workflow_puts_the_bv_steps_after_the_satellites(self):
        text = self.text("odt/workflow.py", "odt")
        self.assertIn('    "pit",\n    "bridge",', text)
        self.assertIn("PENDING_GROUPS = ()", text)
        steps = [
            line.strip().strip('",')
            for line in text.split("STEPS = (")[1].split(")")[0].splitlines()
            if line.strip()
        ]
        self.assertEqual(steps[-2], f"dataflows/{PIT}.py")
        self.assertEqual(steps[-1], f"dataflows/{BRIDGE}.py")

    def test_the_bv_dataflow_mirrors_the_rule_record(self):
        for kind, name in ((sqlgen.KIND_PIT, PIT), (sqlgen.KIND_BRIDGE, BRIDGE)):
            with self.subTest(name=name):
                module = self.loaded(f"odt/dataflows/{name}.py")
                rule = sqlgen.bv_rule(kind)
                self.assertEqual(module.KIND, kind)
                self.assertEqual(module.TEMPLATE, rule.sql_template)
                self.assertEqual(module.STRATEGY, rule.strategy)
                self.assertEqual(module.COMPARE, rule.compare)
                self.assertEqual(module.SQL_FILE, f"load/{name}.sql")
                self.assertEqual(module.TARGET, f"BV.{name}")
                described = module.describe()
                self.assertEqual(list(described["columns"]), list(module.COLUMNS))
                self.assertEqual(
                    set(described),
                    {
                        "kind",
                        "name",
                        "order",
                        "target",
                        "source",
                        "sql_file",
                        "strategy",
                        "compare",
                        "ordering",
                        "overlap",
                        "template",
                        "key_columns",
                        "columns",
                    },
                )

    def test_the_odt_key_columns_are_the_ddl_primary_key(self):
        ddl = self.text(DDL_BV, "sql")
        for name in (PIT, BRIDGE):
            with self.subTest(name=name):
                module = self.loaded(f"odt/dataflows/{name}.py")
                marker = f"CONSTRAINT {rules.CONSTRAINT_PREFIX}{name} PRIMARY KEY ("
                start = ddl.index(marker) + len(marker)
                body = ddl[start : ddl.index(")", start)].replace("\n", " ")
                expected = [part.strip() for part in body.split(",") if part.strip()]
                self.assertEqual(list(module.KEY_COLUMNS), expected)

    def test_the_odt_columns_are_the_ddl_insert_columns(self):
        for name, relative in ((PIT, PIT_LOAD), (BRIDGE, BRIDGE_LOAD)):
            with self.subTest(name=name):
                module = self.loaded(f"odt/dataflows/{name}.py")
                text = self.text(relative, "sql")
                marker = f"INSERT INTO BV.{name} ("
                start = text.index(marker) + len(marker)
                body = text[start : text.index(")", start)].replace("\n", " ")
                expected = [part.strip() for part in body.split(",") if part.strip()]
                self.assertEqual(list(module.COLUMNS), expected)

    def loaded(self, relative):
        """Load one generated module by path and return it."""

        import importlib.util

        path = self.root / "odt" / relative
        spec = importlib.util.spec_from_file_location(f"l6_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module


class OdtSourceViewTests(BvTestCase):
    """The ODT phase refuses a source view name that is not allowlisted (B-1).

    A PIT names the view of its hub and a Bridge the view of its first link, in
    the docstring and in the ``SOURCE`` constant of their module, so the allowlist
    refusal the load SQL applies must cover the Business Vault path too: a view
    renamed ``A"B`` in the model and in the snapshot exits non-zero and publishes
    nothing, and every module of a valid BV tree still compiles.
    """

    quoted = 'A"B'
    message = 'a source view name is not an allowlisted Oracle identifier: A"B'
    hub_view = "CUSTOMER_V"
    link_view = "ORDER_LINE_V"

    def rename(self, view):
        """Rename one source view of the model and of the snapshot."""

        self.write_model(
            self.model_text().replace(f"name: {view}", f"name: {self.quoted}")
        )
        path = self.root / "metadata" / "CDC_VIEW.json"
        document = json.loads(path.read_text(encoding="utf-8"))
        for entry in document["objects"]:
            if entry["name"] == view:
                entry["name"] = self.quoted
        path.write_text(json.dumps(document), encoding="utf-8")

    def refuse(self, view, target):
        """Rename ``view``, run one target and return the single stderr line."""

        self.rename(view)
        code, out, err = self.run_cli(["generate", "--target", target])
        self.assertEqual(code, 1, err)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "), err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(self.tree(), {})
        return err

    def test_the_odt_target_refuses_the_pit_source_view(self):
        err = self.refuse(self.hub_view, "odt")
        self.assertEqual(err.splitlines(), ["Error: " + self.message])

    def test_the_odt_target_refuses_the_bridge_source_view(self):
        err = self.refuse(self.link_view, "odt")
        self.assertEqual(err.splitlines(), ["Error: " + self.message])

    def test_the_all_target_refuses_the_pit_source_view(self):
        err = self.refuse(self.hub_view, "all")
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertIn(self.quoted, err)

    def test_the_all_target_refuses_the_bridge_source_view(self):
        err = self.refuse(self.link_view, "all")
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertIn(self.quoted, err)

    def test_every_module_of_a_valid_bv_tree_compiles(self):
        code, out = self.run_generate(target="odt")
        self.assertEqual(code, 0, out)
        tree = self.tree()
        for relative in (f"odt/dataflows/{PIT}.py", f"odt/dataflows/{BRIDGE}.py"):
            with self.subTest(relative=relative):
                self.assertIn(relative, tree)
                self.assertIn(b"Source view ", tree[relative])
        for relative in sorted(name for name in tree if name.endswith(".py")):
            with self.subTest(relative=relative):
                compile(tree[relative].decode("ascii"), relative, "exec")

    def test_the_pit_module_still_names_its_source_view_as_text(self):
        self.run_generate(target="odt")
        self.assertIn(
            b"Source view CUSTOMER_V.\n", self.tree()[f"odt/dataflows/{PIT}.py"]
        )
        self.assertIn(
            b"Source view ORDER_LINE_V.\n",
            self.tree()[f"odt/dataflows/{BRIDGE}.py"],
        )


class RefusalTests(BvTestCase):
    """An inconsistent PIT or Bridge refuses with a coded error, writing nothing."""

    def refuse(self, text, code):
        self.write_model(text)
        exit_code, out, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(exit_code, 1, err)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "), err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(self.tree(), {})

    def refuse_sqlgen(self, text, code):
        """Run sqlgen directly and return the coded refusal it raised."""

        self.write_model(text)
        current = model.load_model(self.root / "acp_model.yaml")
        found = snapshot.Snapshot.load(self.root / "metadata" / "CDC_VIEW.json")
        with self.assertRaises(errors.GenerationError) as raised:
            sqlgen.build(current, found, [rules.PHASE_DDL])
        self.assertEqual(raised.exception.code, code)
        return raised.exception

    def test_a_pit_that_names_no_hub_refuses(self):
        self.refuse(
            self.model_text().replace("    hub: HUB_CUSTOMER", "    hub: HUB_MISSING"),
            "GENERATE_PIT_HUB",
        )

    def test_a_pit_that_names_no_satellite_of_the_model_refuses(self):
        self.refuse(
            self.model_text().replace(
                "satellites: [SAT_CUSTOMER_CDC, RTS_CUSTOMER]",
                "satellites: [SAT_MISSING, RTS_CUSTOMER]",
            ),
            "GENERATE_PIT_SATELLITE",
        )

    def test_a_pit_that_names_a_satellite_of_another_parent_refuses(self):
        self.refuse(
            self.model_text().replace(
                "satellites: [SAT_CUSTOMER_CDC, RTS_CUSTOMER]",
                "satellites: [SAT_ORDER_LINE, RTS_CUSTOMER]",
            ),
            "GENERATE_PIT_SATELLITE",
        )

    def test_a_bridge_that_names_no_link_refuses(self):
        self.refuse(
            self.model_text().replace(
                "links: [LNK_ORDER_LINE, LNK_ORDER_PRODUCT]",
                "links: [LNK_MISSING, LNK_ORDER_PRODUCT]",
            ),
            "GENERATE_BRIDGE_LINK",
        )

    def test_a_bridge_whose_links_are_not_consecutive_refuses(self):
        text = self.model_text().replace(
            "      - name: LNK_ORDER_PRODUCT\n        hubs:\n"
            "          - {hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}",
            "      - name: LNK_ORDER_PRODUCT\n        hubs:\n"
            "          - {hub: HUB_WAREHOUSE, columns: [PRODUCT_CODE]}",
        )
        self.write_model(text)
        exit_code, _, err = self.run_cli(["generate", "--target", "ddl"])
        self.assertEqual(exit_code, 1, err)
        self.assertEqual(self.tree(), {})
        self.refuse_sqlgen(
            self.model_text().replace(
                "      - name: LNK_ORDER_PRODUCT\n        hubs:\n"
                "          - {hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}",
                "      - name: LNK_ORDER_PRODUCT\n        hubs:\n"
                "          - {hub: HUB_WAREHOUSE, columns: [PRODUCT_CODE]}",
            ),
            "GENERATE_BRIDGE_CHAIN",
        )

    def test_a_bridge_hub_that_no_link_carries_refuses(self):
        self.refuse(
            self.model_text().replace(
                "    hubs: [HUB_PRODUCT]\n    links:",
                "    hubs: [HUB_WAREHOUSE]\n    links:",
            ),
            "GENERATE_BRIDGE_HUB",
        )

    def test_a_missing_bv_schema_refuses(self):
        self.refuse(
            self.model_text().replace("  bv_schema: BV", '  bv_schema: ""'),
            "GENERATE_SCHEMA_MISSING",
        )

    def test_a_non_allowlisted_bv_schema_refuses(self):
        self.refuse(
            self.model_text().replace("  bv_schema: BV", "  bv_schema: BV; DROP"),
            "GENERATE_IDENTIFIER",
        )


if __name__ == "__main__":
    unittest.main()
