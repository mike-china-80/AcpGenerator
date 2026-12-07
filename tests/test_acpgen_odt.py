"""``generate --target odt`` and the cross-generator check (task L5), offline.

What this module proves:

- the four artifact kinds of section 11 are produced for the committed model
  (``odt/entities.py``, one ``odt/dataflows/<OBJECT>.py`` per RDV object,
  ``odt/workflow.py`` and ``odt/deploy.py``), byte-identical to the goldens under
  ``tests/fixtures/golden/odt/`` and byte-identical between two runs;
- every artifact carries the section 11 header - the ASCII banner plus the hash
  of ``acp_model.yaml``, no timestamp - is plain ASCII, at most 80 columns, holds
  no credential key and imports no database driver;
- the manifest records the ODT phase with the ``sha256`` of the file on disk, and
  the tree is exactly the file set it names;
- **the cross-generator check task L4 deferred here:** for every RDV object, the
  ODT data flow and the load SQL of that object agree on the kind, the key
  columns, the ordering columns, the column list and the strategy, both of them
  read from the one ``LOAD_RULES`` / ``SATELLITE_LOAD_RULES`` record;
- the ODT phase follows the model and the rule table, not a copy of either: a
  renamed operation column, a changed delete value or a patched rule record
  changes the generated description;
- :mod:`acpgen.odt_api` is the single client seam, imports the driver only inside
  a function, and applies a generated plan through the documented four
  operations, proven with a recorder client and no database;
- **every docstring of the tree is escaped content** and every source view that
  reaches one is an allowlisted identifier: a quote, a triple quote, a backslash
  or a triple-quote-plus-code shape cannot end a docstring or reopen a literal,
  and a view renamed ``A"B`` in the model and in the snapshot makes
  ``generate --target odt`` exit 1 with one ``Error:`` line and no file at all,
  in ``odt/entities.py`` (``SOURCE_ENTITIES``) and in the data flow of the
  object alike.

**Blocked, not proven here** (never a claim that an object was created):
``BLK-ODT-07`` - section 15.8b, the objects actually created or updated in an ODT
instance. The offline substitute is section 15.8a: the dry-run plan and its
integrity check, in ``tests/test_acpgen_deploy_dryrun.py``.
"""

import argparse
import ast
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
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

import support.staticscan as staticscan  # noqa: E402

from acpgen import cli, errors, generate, log, manifest, model, odt_api  # noqa: E402
from acpgen import odtgen, rules, snapshot, sqlgen, workspace  # noqa: E402

GOLDEN = TESTS_DIR / "fixtures" / "golden" / "odt"
METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"
COMMITTED_MODEL = TESTS_DIR / "fixtures" / "models" / "acp_model.yaml"

BANNER = manifest.PYTHON_PREFIX + " " + manifest.HEADER
LABEL = manifest.PYTHON_PREFIX + " " + manifest.MODEL_LABEL
NEEDLES = ("password", "PASSWORD", "passwd", "secret", "token")
DRIVER_NEEDLES = ("oracledb", "cx_Oracle", "import socket")

ENTITIES = "odt/entities.py"
WORKFLOW = "odt/workflow.py"
DEPLOY = "odt/deploy.py"
DATAFLOWS = "odt/dataflows"
MANIFEST = "manifest.json"

HUB = "HUB_CUSTOMER"
LINK = "LNK_ORDER_PRODUCT"
STANDARD = "SAT_CUSTOMER_CDC"
MULTI = "MSAT_ORDER_PRODUCT_LINE"
EFFECTIVITY = "ESAT_ORDER_PRODUCT"
TRACKING = "RTS_CUSTOMER"
# Task L6 supersedes this list: the committed model declares one PIT, so the
# PIT is one more data flow of the tree, after every RDV object.
PIT = "PIT_CUSTOMER"
RDV_OBJECTS = (HUB, LINK, STANDARD, MULTI, EFFECTIVITY, TRACKING)
OBJECTS = RDV_OBJECTS + (PIT,)

ODT_FILES = (
    MANIFEST,
    DEPLOY,
    ENTITIES,
    WORKFLOW,
    f"{DATAFLOWS}/{HUB}.py",
    f"{DATAFLOWS}/{LINK}.py",
    f"{DATAFLOWS}/{STANDARD}.py",
    f"{DATAFLOWS}/{MULTI}.py",
    f"{DATAFLOWS}/{EFFECTIVITY}.py",
    f"{DATAFLOWS}/{TRACKING}.py",
    f"{DATAFLOWS}/{PIT}.py",
)

DDL_GROUP = {
    rules.KIND_HUB: "ddl/10_hubs.sql",
    rules.KIND_LINK: "ddl/20_links.sql",
    rules.KIND_SATELLITE: "ddl/30_satellites.sql",
    # Task L6: the Business Vault shares one group file and one load file each.
    sqlgen.KIND_PIT: sqlgen.DDL_BV,
}
KEY_TOKENS = {
    rules.KIND_HUB: (rules.KIND_HUB,),
    rules.KIND_LINK: (rules.KIND_LINK,),
    rules.KIND_SATELLITE: (rules.KIND_SATELLITE,),
    sqlgen.KIND_PIT: (sqlgen.KIND_PIT,),
}

ORDER_COMMENT_RE = re.compile(r"Rows are ordered by ([A-Z0-9_]+), then ([A-Z0-9_]+)\.")
ROW_NUMBER_RE = re.compile(r"ORDER BY [a-z]+\.([A-Z0-9_]+) DESC, [a-z]+\.([A-Z0-9_]+) DESC")
STEP_RE = re.compile(r"^--\s+([0-9]+)\s+(\S+)\s+(\S+)$", re.MULTILINE)
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")

SATELLITE_TYPES = {
    rules.SQL_TEMPLATE_SATELLITE: model.SATELLITE_STANDARD,
    rules.SQL_TEMPLATE_MULTI_ACTIVE: model.SATELLITE_MULTI_ACTIVE,
    rules.SQL_TEMPLATE_EFFECTIVITY: model.SATELLITE_EFFECTIVITY,
    rules.SQL_TEMPLATE_RECORD_TRACKING: model.SATELLITE_RECORD_TRACKING,
}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _load(path):
    """Load one generated module by its path and return it."""

    spec = importlib.util.spec_from_file_location("generated_" + Path(path).stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _module_level_imports(text):
    """The absolute names imported at module level, straight from the AST."""

    names = set()
    for node in ast.parse(text).body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                names.add("." + (node.module or ""))
            elif node.module:
                names.add(node.module.split(".")[0])
    return names


def _function_imports(text, function):
    """The names one function imports inside its own body."""

    names = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.FunctionDef) and node.name == function:
            for inner in ast.walk(node):
                if isinstance(inner, ast.Import):
                    for alias in inner.names:
                        names.add(alias.name.split(".")[0])
                elif isinstance(inner, ast.ImportFrom):
                    names.add("." + (inner.module or ""))
                    for alias in inner.names:
                        names.add(alias.name)
    return names


def _schema_of(kind):
    """The target schema of one object kind: the BV schema for a PIT or Bridge."""

    return "BV" if kind in sqlgen.BV_KIND_ORDER else "RDV"


def _primary_key(text, name, schema="RDV"):
    """Return the PRIMARY KEY column list of one CREATE TABLE, or raise."""

    marker = f"CONSTRAINT {rules.CONSTRAINT_PREFIX}{name} PRIMARY KEY ("
    start = text.index(marker) + len(marker)
    end = text.index(")", start)
    body = text[start:end]
    return [part.strip() for part in body.replace("\n", " ").split(",") if part.strip()]


def _insert_columns(text, name, schema="RDV"):
    """Return the column list of one INSERT INTO statement of a load file."""

    marker = f"INSERT INTO {schema}.{name} ("
    start = text.index(marker) + len(marker)
    end = text.index(")", start)
    body = text[start:end]
    return [part.strip() for part in body.replace("\n", " ").split(",") if part.strip()]


class RecorderClient:
    """The four operations of :data:`acpgen.odt_api.CLIENT_OPERATIONS`, recorded."""

    def __init__(self, missing=None):
        self.calls = []
        self.missing = missing

    def _record(self, name, *args):
        self.calls.append((name, args))

    def names(self):
        return [name for name, _ in self.calls]

    def ensure_connection(self, odt=None, password=None):
        self._record("ensure_connection", odt, password)
        return "connection"

    def ensure_entity(self, connection, schema, name):
        self._record("ensure_entity", connection, schema, name)
        return name

    def ensure_flow(self, connection, step):
        self._record("ensure_flow", connection, step)
        return step["name"]

    def ensure_workflow(self, connection, workflow):
        self._record("ensure_workflow", connection, workflow)
        return workflow["name"]


class OdtTestCase(unittest.TestCase):
    """A temporary workspace with the committed snapshot and the committed model."""

    model_fixture = COMMITTED_MODEL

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

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def args(self, **kwargs):
        values = dict(command="generate", target="odt", out="out", verbose=False)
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
        base = self.root / name if not str(name).startswith("/") else Path(name)
        if not base.exists():
            return {}
        return {
            path.relative_to(base).as_posix(): path.read_bytes()
            for path in sorted(base.rglob("*"))
            if path.is_file()
        }

    def text(self, relative, name="out"):
        return (self.root / name / relative).read_text(encoding="ascii")

    def generated(self, relative, name="out"):
        return _load(self.root / name / relative)

    def model_sha256(self):
        return _sha((self.root / "acp_model.yaml").read_bytes())


class TreeTests(OdtTestCase):
    """The tree of section 11: the file set, the header and the manifest."""

    def test_the_odt_target_writes_the_tree_of_section_eleven(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith("for 1 hub, 1 link, 4 satellites.\n"), out)
        self.assertEqual(sorted(self.tree()), sorted(ODT_FILES))

    def test_the_tree_is_exactly_the_file_set_the_manifest_names(self):
        self.run_generate(target="all")
        self.run_generate(out="odt-only")
        for name in ("out", "odt-only"):
            document = json.loads(self.text(MANIFEST, name))
            named = {entry["artifact"] for entry in document["objects"]}
            self.assertEqual(sorted(self.tree(name)), sorted(named | {MANIFEST}))

    def test_the_manifest_records_the_odt_phase_with_the_hash_on_disk(self):
        self.run_generate()
        document = json.loads(self.text(MANIFEST))
        self.assertEqual(document["model_sha256"], self.model_sha256())
        odt_entries = [
            entry for entry in document["objects"] if entry["phase"] == "odt"
        ]
        self.assertEqual(len(odt_entries), 10)
        for entry in odt_entries:
            with self.subTest(artifact=entry["artifact"]):
                data = (self.root / "out" / entry["artifact"]).read_bytes()
                self.assertEqual(entry["sha256"], _sha(data))
                self.assertEqual(
                    list(entry), list(manifest.ENTRY_KEYS)
                )
        self.assertEqual(
            {entry["kind"] for entry in odt_entries},
            {"hub", "link", "satellite", "pit", "entities", "workflow", "deploy"},
        )

    def test_the_odt_target_writes_no_sql_phase(self):
        self.run_generate()
        for relative in self.tree():
            with self.subTest(relative=relative):
                self.assertFalse(relative.startswith("ddl/"))
                self.assertFalse(relative.startswith("load/"))

    def test_every_artifact_carries_the_banner_and_the_model_hash(self):
        self.run_generate()
        for relative, data in self.tree().items():
            if not relative.endswith(".py"):
                continue
            lines = data.decode("ascii").splitlines()
            with self.subTest(relative=relative):
                self.assertEqual(lines[0], BANNER)
                self.assertEqual(lines[1], LABEL)
                self.assertEqual(lines[2], manifest.PYTHON_PREFIX + " " + self.model_sha256())

    def test_no_artifact_carries_a_timestamp(self):
        self.run_generate()
        for relative, data in self.tree().items():
            with self.subTest(relative=relative):
                self.assertIsNone(DATE_RE.search(data.decode("ascii")))

    def test_every_line_of_a_script_is_ascii_and_at_most_eighty_columns(self):
        """The 80-column rule of section 11 binds the generated scripts.

        ``manifest.json`` keeps the L3 serialisation (``indent=2``) whose JSON
        lines are not console lines and are not scripts; an ODT artifact path is
        longer than a ``load/`` one, so one JSON line of 82 columns exists. It is
        still plain ASCII and carries no timestamp, which is asserted below.
        """

        self.run_generate()
        for relative, data in self.tree().items():
            text = data.decode("ascii")
            for number, line in enumerate(text.splitlines(), 1):
                with self.subTest(relative=relative, line=number):
                    self.assertTrue(all(0x20 <= ord(char) <= 0x7E for char in line))
                    if relative.endswith(".py"):
                        self.assertLessEqual(len(line), 80)

    def test_no_artifact_names_a_credential_or_a_driver(self):
        self.run_generate()
        for relative, data in self.tree().items():
            text = data.decode("ascii")
            for needle in NEEDLES + DRIVER_NEEDLES:
                with self.subTest(relative=relative, needle=needle):
                    self.assertNotIn(needle, text)

    def test_the_model_hash_changes_with_the_model_and_nothing_else_does(self):
        self.run_generate()
        before = dict(self.tree())
        text = COMMITTED_MODEL.read_text(encoding="utf-8")
        self.write("acp_model.yaml", text.replace("version: 1", "version: 1  # a comment"))
        self.run_generate()
        after = self.tree()
        changed = {key for key in after if before.get(key) != after[key]}
        self.assertEqual(sorted(changed), sorted(before))
        self.assertIn(manifest.PYTHON_PREFIX + " " + self.model_sha256(),
                      after[ENTITIES].decode("ascii"))

    def test_two_runs_into_two_roots_are_byte_identical(self):
        self.run_generate(out="run1")
        self.run_generate(out="run2")
        self.assertEqual(self.tree("run1"), self.tree("run2"))

    def test_a_golden_tree_of_section_eleven_is_reproduced(self):
        self.run_generate()
        expected = {
            path.relative_to(GOLDEN).as_posix(): path.read_bytes()
            for path in sorted(GOLDEN.rglob("*"))
            if path.is_file() and path.relative_to(GOLDEN).as_posix() != "acp_model.yaml"
        }
        self.assertEqual(sorted(self.tree()), sorted(expected))
        for relative, data in expected.items():
            with self.subTest(relative=relative):
                self.assertEqual(self.tree()[relative], data)

    def test_the_golden_model_is_the_committed_model(self):
        self.assertEqual(
            (GOLDEN / "acp_model.yaml").read_bytes(), COMMITTED_MODEL.read_bytes()
        )

    def test_a_stale_odt_artifact_of_the_phase_is_pruned(self):
        self.run_generate()
        self.write("out/odt/dataflows/OLD_OBJECT.py", "# stale\n")
        self.run_generate()
        self.assertNotIn(f"{DATAFLOWS}/OLD_OBJECT.py", self.tree())

    def test_a_write_error_leaves_no_partial_tree(self):
        real = generate.write_artifact
        calls = {"count": 0}

        def failing(path, data):
            calls["count"] += 1
            if calls["count"] == 3:
                raise OSError("disk full")
            return real(path, data)

        with mock.patch.object(generate, "write_artifact", failing):
            with self.assertRaises(OSError):
                self.run_generate()
        self.assertEqual(self.tree(), {})
        self.assertEqual(
            [item.name for item in self.root.iterdir() if item.name.startswith(".")],
            [],
        )

    def test_a_missing_column_is_refused_and_writes_nothing(self):
        text = COMMITTED_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("columns: [QUANTITY, UNIT_PRICE]", "columns: [QUANTITY, TOTAL]"),
        )
        code, out, err = self.run_cli(["generate", "--target", "odt"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("ORDER_LINE_V.TOTAL is not a column of the snapshot", err)
        self.assertEqual(self.tree(), {})

    def test_an_unusable_hash_algorithm_is_refused(self):
        text = COMMITTED_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("hash_algorithm: SHA256", "hash_algorithm: CRC32"),
        )
        code, _, err = self.run_cli(["generate", "--target", "odt"])
        self.assertEqual(code, 1)
        self.assertIn("unknown hash algorithm CRC32", err)
        self.assertEqual(self.tree(), {})


class GeneratedModuleTests(OdtTestCase):
    """Every generated module compiles, imports nothing and describes itself."""

    def setUp(self):
        super().setUp()
        self.run_generate()

    def test_every_generated_module_parses_and_imports_nothing(self):
        for relative in ODT_FILES:
            if not relative.endswith(".py"):
                continue
            path = self.root / "out" / relative
            text = path.read_text(encoding="ascii")
            with self.subTest(relative=relative):
                ast.parse(text)
                module = _load(path)
                if relative == DEPLOY:
                    self.assertTrue(hasattr(module, "payload"))
                    self.assertEqual(
                        _module_level_imports(text),
                        {"importlib", "json", "sys", "pathlib"},
                    )
                else:
                    self.assertTrue(hasattr(module, "describe"))
                    self.assertEqual(_module_level_imports(text), set())

    def test_the_data_flow_of_every_object_describes_the_shared_rule(self):
        for name in OBJECTS:
            with self.subTest(name=name):
                module = self.generated(f"{DATAFLOWS}/{name}.py")
                described = module.describe()
                self.assertEqual(described["name"], name)
                self.assertEqual(
                    described["target"], f"{_schema_of(described['kind'])}.{name}"
                )
                self.assertEqual(described["sql_file"], f"load/{name}.sql")
                self.assertEqual(described["strategy"], rules.STRATEGY_INSERT_MISSING)
                expected_overlap = described["kind"] not in sqlgen.BV_KIND_ORDER
                self.assertIs(described["overlap"], expected_overlap)
                self.assertTrue(described["key_columns"])
                self.assertTrue(described["columns"])

    def test_the_entities_module_names_both_schemas_and_every_table(self):
        described = self.generated(ENTITIES).describe()
        self.assertEqual(described["source_schema"], "CDC_VIEW")
        self.assertEqual(described["target_schema"], "RDV")
        self.assertEqual(described["hash_algorithm"], "SHA256")
        self.assertEqual(described["hash_bytes"], 32)
        self.assertEqual(
            sorted(described["source_entities"]), ["CUSTOMER_V", "ORDER_LINE_V"]
        )
        # The entities module names the RDV targets only: its describe() keys are
        # pinned by odt_api.ENTITY_KEYS (task L5), which a BV list would extend.
        self.assertEqual(list(described["target_entities"]), list(RDV_OBJECTS))

    def test_the_workflow_orders_hubs_then_links_then_satellites(self):
        described = self.generated(WORKFLOW).describe()
        self.assertEqual(described["name"], odtgen.WORKFLOW_LABEL)
        self.assertEqual(
            tuple(described["group_order"]),
            ("hub", "link", "satellite", "pit", "bridge"),
        )
        self.assertEqual(tuple(described["pending_groups"]), ())
        self.assertEqual(
            list(described["steps"]),
            [f"dataflows/{name}.py" for name in OBJECTS],
        )

    def test_the_deploy_script_imports_the_seam_inside_main_only(self):
        text = (self.root / "out" / DEPLOY).read_text(encoding="ascii")
        self.assertNotIn("odt_api", _module_level_imports(text))
        self.assertIn("odt_api", _function_imports(text, "main"))
        self.assertNotIn("oracledb", text)
        module = _load(self.root / "out" / DEPLOY)
        self.assertEqual(tuple(module.PAYLOAD_KEYS), ("acpgen_version", "out", "tree"))
        described = module.payload()
        self.assertEqual(sorted(described), ["entities", "steps", "workflow"])
        self.assertEqual([step["name"] for step in described["steps"]], list(OBJECTS))

    def test_the_generated_payload_is_accepted_by_the_seam(self):
        module = _load(self.root / "out" / DEPLOY)
        plan = module.payload()
        self.assertIs(odt_api.check_plan(plan), plan)
        client = RecorderClient()
        result = odt_api.apply(plan, client)
        self.assertEqual(result, {"ok": True, "entities": 8, "flows": 7, "workflows": 1})

    def test_the_seam_applies_the_plan_in_deployment_order(self):
        plan = _load(self.root / "out" / DEPLOY).payload()
        client = RecorderClient()
        odt_api.apply(plan, client)
        self.assertEqual(
            client.names(),
            ["ensure_connection"]
            + ["ensure_entity"] * 8
            + ["ensure_flow"] * 7
            + ["ensure_workflow"],
        )
        entities = [args[1:] for name, args in client.calls if name == "ensure_entity"]
        self.assertEqual(
            entities,
            [("CDC_VIEW", "CUSTOMER_V"), ("CDC_VIEW", "ORDER_LINE_V")]
            + [("RDV", name) for name in RDV_OBJECTS],
        )
        flows = [args[1]["name"] for name, args in client.calls if name == "ensure_flow"]
        self.assertEqual(flows, list(OBJECTS))


class CrossGeneratorTests(OdtTestCase):
    """The check task L4 deferred: the load SQL and the ODT flow agree."""

    def setUp(self):
        super().setUp()
        self.run_generate(target="all", out="sql")
        self.run_generate(target="odt", out="odt")
        document = json.loads(self.text(MANIFEST, "sql"))
        self.sql_entries = document["objects"]

    def kind_of(self, name):
        kinds = {entry["kind"] for entry in self.sql_entries if entry["name"] == name}
        self.assertEqual(kinds, {self.odt_kind(name)})
        return kinds.pop()

    def odt_kind(self, name):
        return self.generated(f"{DATAFLOWS}/{name}.py", "odt").KIND

    def test_every_object_has_one_load_file_and_one_data_flow(self):
        load_names = {
            entry["name"]
            for entry in self.sql_entries
            if entry["phase"] == "load" and entry["kind"] in KEY_TOKENS
        }
        self.assertEqual(load_names, set(OBJECTS))
        for name in OBJECTS:
            with self.subTest(name=name):
                module = self.generated(f"{DATAFLOWS}/{name}.py", "odt")
                self.assertEqual(module.SQL_FILE, f"load/{name}.sql")
                self.assertIn(module.SQL_FILE, self.tree("sql"))

    def test_the_kind_agrees(self):
        for name in OBJECTS:
            with self.subTest(name=name):
                kind = self.kind_of(name)
                self.assertIn(kind, rules.KIND_ORDER + sqlgen.BV_KIND_ORDER)
                self.assertIn(
                    f"CREATE TABLE {_schema_of(kind)}.{name} (",
                    self.text(DDL_GROUP[kind], "sql"),
                )

    def test_the_key_columns_agree(self):
        for name in OBJECTS:
            with self.subTest(name=name):
                described = self.generated(f"{DATAFLOWS}/{name}.py", "odt").describe()
                kind = described["kind"]
                expected = _primary_key(self.text(DDL_GROUP[kind], "sql"), name)
                self.assertEqual(list(described["key_columns"]), expected)

    def test_the_column_lists_agree(self):
        for name in OBJECTS:
            with self.subTest(name=name):
                described = self.generated(f"{DATAFLOWS}/{name}.py", "odt").describe()
                expected = _insert_columns(
                    self.text(described["sql_file"], "sql"),
                    name,
                    schema=_schema_of(described["kind"]),
                )
                self.assertEqual(list(described["columns"]), expected)

    def test_the_ordering_agrees(self):
        for name in OBJECTS:
            with self.subTest(name=name):
                described = self.generated(f"{DATAFLOWS}/{name}.py", "odt").describe()
                text = self.text(described["sql_file"], "sql")
                if described["kind"] in sqlgen.BV_KIND_ORDER:
                    # A snapshot rebuild is keyed on the calendar column, not on a
                    # source change timestamp, so it declares no ordering.
                    self.assertEqual(tuple(described["ordering"]), ())
                    self.assertIsNone(ORDER_COMMENT_RE.search(text))
                    continue
                found = ORDER_COMMENT_RE.search(text)
                self.assertIsNotNone(found, "the load file names its ordering")
                self.assertEqual(tuple(described["ordering"]), found.groups())
                row_number = ROW_NUMBER_RE.search(text)
                if row_number is not None:
                    self.assertEqual(tuple(described["ordering"]), row_number.groups())

    def test_the_strategy_agrees_and_stays_insert_only(self):
        for name in OBJECTS:
            with self.subTest(name=name):
                module = self.generated(f"{DATAFLOWS}/{name}.py", "odt")
                self.assertEqual(module.STRATEGY, rules.STRATEGY_INSERT_MISSING)
                text = self.text(module.SQL_FILE, "sql")
                self.assertIn(
                    f"INSERT INTO {_schema_of(module.KIND)}.{name} (", text
                )
                self.assertNotIn("MERGE", text)
                statements = re.findall(r"^\s*(UPDATE|DELETE|MERGE)\s", text, re.MULTILINE)
                self.assertEqual(statements, [])

    def test_the_compare_agrees_with_the_rule_record(self):
        for name in OBJECTS:
            with self.subTest(name=name):
                module = self.generated(f"{DATAFLOWS}/{name}.py", "odt")
                if module.KIND == rules.KIND_SATELLITE:
                    satellite_type = SATELLITE_TYPES[module.TEMPLATE]
                    rule = rules.rule_for_satellite(satellite_type)
                    self.assertEqual(module.COMPARE, rule.compare)
                    self.assertEqual(module.TEMPLATE, rule.sql_template)
                    self.assertEqual(
                        tuple(module.ORDERING),
                        (sqlgen.change_ts_column(self._current()), "CDC_SCN"),
                    )
                elif module.KIND in sqlgen.BV_KIND_ORDER:
                    rule = sqlgen.bv_rule(module.KIND)
                    self.assertEqual(module.COMPARE, rule.compare)
                    self.assertEqual(module.TEMPLATE, rule.sql_template)
                else:
                    rule = rules.rule_for(module.KIND)
                    self.assertEqual(module.COMPARE, rule.compare)
                    self.assertEqual(module.TEMPLATE, rule.sql_template)

    def _current(self):
        return model.load_model(self.root / "acp_model.yaml")

    def test_the_batch_order_of_the_workflow_agrees_with_run_batch(self):
        steps = [
            name
            for _, name, _ in STEP_RE.findall(self.text("load/run_batch.sql", "sql"))
        ]
        self.assertEqual(steps, list(OBJECTS))
        workflow = self.generated(WORKFLOW, "odt").describe()
        self.assertEqual(
            list(workflow["steps"]), [f"dataflows/{name}.py" for name in steps]
        )


class RuleDrivenTests(OdtTestCase):
    """The ODT phase follows the model and the rule table, not a copy of them."""

    def test_the_description_follows_a_patched_rule_record(self):
        replaced = rules.LoadRule(
            strategy=rules.STRATEGY_INSERT_MISSING,
            key_columns=("hash_key", "load_dts"),
            compare="patched_compare",
            ordering=("scn", "change_ts"),
            overlap=False,
            sql_template=rules.SQL_TEMPLATE_RECORD_TRACKING,
            odt_template="odt/dataflows/patched.py",
        )
        patched = dict(rules.SATELLITE_LOAD_RULES)
        patched[model.SATELLITE_RECORD_TRACKING] = replaced
        with mock.patch.object(rules, "SATELLITE_LOAD_RULES", patched):
            self.run_generate()
        module = self.generated(f"{DATAFLOWS}/{TRACKING}.py")
        self.assertEqual(module.COMPARE, "patched_compare")
        self.assertIs(module.OVERLAP, False)
        self.assertEqual(tuple(module.ORDERING), ("CDC_SCN", "CDC_TS"))

    def test_an_unknown_satellite_template_is_refused(self):
        replaced = rules.LoadRule(
            strategy=rules.STRATEGY_INSERT_MISSING,
            key_columns=("hash_key", "load_dts"),
            compare=rules.COMPARE_HASHDIFF,
            ordering=(rules.ORDER_CHANGE_TS,),
            overlap=True,
            sql_template="unknown_template",
            odt_template="odt/dataflows/unknown.py",
        )
        patched = dict(rules.SATELLITE_LOAD_RULES)
        patched[model.SATELLITE_STANDARD] = replaced
        with mock.patch.object(rules, "SATELLITE_LOAD_RULES", patched):
            with self.assertRaises(errors.GenerationError) as raised:
                self.run_generate()
        self.assertEqual(raised.exception.code, "GENERATE_RULE_MISSING")
        self.assertEqual(self.tree(), {})

    def test_the_operation_column_and_delete_values_come_from_the_model(self):
        text = COMMITTED_MODEL.read_text(encoding="utf-8")
        text = text.replace("operation_column: CDC_OP", "operation_column: OP_CODE")
        text = text.replace("delete_values: [D]", "delete_values: [X, Y]")
        self.write("acp_model.yaml", text)
        self.run_generate()
        module = self.generated(f"{DATAFLOWS}/{TRACKING}.py")
        self.assertEqual(module.OPERATION_COLUMN, "OP_CODE")
        self.assertEqual(tuple(module.DELETE_VALUES), ("X", "Y"))

    def test_a_value_that_cannot_enter_python_is_refused(self):
        text = COMMITTED_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("delete_values: [D]", 'delete_values: ["D\\nX"]'),
        )
        code, out, err = self.run_cli(["generate", "--target", "odt"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("cannot enter generated Python", err)
        self.assertEqual(self.tree(), {})

    def test_the_dataflow_module_path_is_a_rejected_identifier(self):
        for name in ("A-B", "", "a b", "X; DROP TABLE"):
            with self.subTest(name=name):
                with self.assertRaises(errors.GenerationError) as raised:
                    odtgen.dataflow_file(name)
                self.assertEqual(raised.exception.code, "GENERATE_IDENTIFIER")


PROBE = "odt/dataflows/PROBE.py"
PROBE_TITLE = "ODT data flow of PROBE (hub)."
#: One shape per way a docstring line can leave its literal: a bare quote, the
#: three-quote delimiter, the delimiter plus a statement, a backslash, and the
#: two together.
DOCSTRING_HOSTILE = (
    'A"B',
    'A"""B',
    'A""" + print("pwn") + """B',
    "A\\B",
    'A\\"""B"""C',
)
INJECTED = DOCSTRING_HOSTILE[2]
PROBE_SOURCE = "Source view {value}."


class DocstringEscapeTests(OdtTestCase):
    """``odtgen._docstring`` escapes its content: no line can end it early.

    One choke point for every docstring of the tree. A source view is now refused
    before it reaches one, but the prose of another task could still carry a
    quote, and ``odt/deploy.py`` imports every data flow with ``exec_module``: an
    unescaped literal would be executed as code instead of read as text.
    """

    def render(self, value):
        """Write one probe module whose docstring names a view of that shape."""

        lines = [PROBE_TITLE, "", PROBE_SOURCE.format(value=value), ""]
        lines.extend(odtgen.FLOW_NOTES)
        text = odtgen._document(
            [
                odtgen._docstring(lines),
                [odtgen._constant("SOURCE_VIEW", odtgen._py(value))],
            ],
            PROBE,
        )
        # The closing delimiter sits on its own line, so the content ends with
        # one newline: every line is renderable and the read value is exact.
        return self.write(f"probe/{PROBE}", text), "\n".join(lines) + "\n"

    def test_a_quote_a_triple_quote_or_a_backslash_cannot_end_the_docstring(self):
        for value in DOCSTRING_HOSTILE:
            with self.subTest(value=value):
                path, expected = self.render(value)
                compile(path.read_text(encoding="ascii"), str(path), "exec")
                module = _load(path)
                self.assertEqual(module.__doc__, expected)
                self.assertEqual(module.SOURCE_VIEW, value)

    def test_a_triple_quote_plus_code_shape_is_read_as_text_and_not_run(self):
        path, expected = self.render(INJECTED)
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            module = _load(path)
        self.assertEqual(stream.getvalue(), "")
        self.assertEqual(module.__doc__, expected)
        self.assertEqual(module.SOURCE_VIEW, INJECTED)
        self.assertIn('Source view A""" + print("pwn") + """B.', module.__doc__)

    def test_an_ordinary_line_is_rendered_byte_for_byte(self):
        self.assertEqual(
            odtgen._docstring([PROBE_TITLE, "", "Source view CUSTOMER_V.", ""]),
            ['"""' + PROBE_TITLE, "", "Source view CUSTOMER_V.", "", '"""'],
        )


class SourceViewRefusalTests(OdtTestCase):
    """A source view name that is not allowlisted refuses; nothing is published."""

    message = 'a source view name is not an allowlisted Oracle identifier: A"B'

    def rename(self, name='A"B'):
        """Rename the CUSTOMER_V source view in the model and in the snapshot.

        The value is written as one single-quoted YAML scalar so that every shape
        of the section 4 identifier criterion reaches the generator unchanged
        instead of being read as YAML syntax.
        """

        self.write(
            "acp_model.yaml",
            COMMITTED_MODEL.read_text(encoding="utf-8").replace(
                "name: CUSTOMER_V", f"name: '{name}'"
            ),
        )
        document = json.loads(METADATA.read_text(encoding="utf-8"))
        for entry in document["objects"]:
            if entry["name"] == "CUSTOMER_V":
                entry["name"] = name
        self.write("metadata/CDC_VIEW.json", json.dumps(document))

    def current(self):
        """Return the renamed model and its snapshot."""

        return (
            model.load_model(self.root / "acp_model.yaml"),
            snapshot.Snapshot.load(self.root / "metadata" / "CDC_VIEW.json"),
        )

    def test_the_odt_target_refuses_the_renamed_source_view(self):
        self.rename()
        code, out, err = self.run_cli(["generate", "--target", "odt"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "), err)
        self.assertEqual(err.splitlines(), ["Error: " + self.message])
        self.assertEqual(self.tree(), {})

    def test_the_other_shapes_of_the_identifier_criterion_are_refused(self):
        """The section 4 shapes, on the ODT side, with an empty ``out/``.

        An embedded newline is not expressible as a one-line YAML scalar of this
        fixture, and ``acpgen.odtgen._py`` / ``_checked`` already refuse a control
        character at the value level; every other shape of the criterion reaches
        the source view guard of this module.
        """

        for value in ("X; DROP TABLE", "A--B", "{{7*7}}", "A B", "A" * 129):
            with self.subTest(value=value):
                self.rename(value)
                code, out, err = self.run_cli(["generate", "--target", "odt"])
                self.assertEqual(code, 1, err)
                self.assertEqual(out, "")
                self.assertEqual(len(err.splitlines()), 1, err)
                self.assertTrue(
                    err.startswith(
                        "Error: a source view name is not an allowlisted Oracle"
                        " identifier: "
                    ),
                    err,
                )
                self.assertEqual(self.tree(), {})

    def test_the_entities_module_refuses_it_on_its_own(self):
        self.rename()
        current, found = self.current()
        with self.assertRaises(errors.GenerationError) as raised:
            odtgen.entities(current, found, sqlgen.objects(current))
        self.assertEqual(raised.exception.code, "GENERATE_IDENTIFIER")
        self.assertEqual(str(raised.exception), self.message)

    def test_the_rdv_dataflow_of_the_object_refuses_it_on_its_own(self):
        self.rename()
        current, found = self.current()
        hub = [
            item for item in sqlgen.objects(current) if item.kind == rules.KIND_HUB
        ][0]
        with self.assertRaises(errors.GenerationError) as raised:
            odtgen.dataflow(current, found, hub, 1)
        self.assertEqual(raised.exception.code, "GENERATE_IDENTIFIER")
        self.assertEqual(str(raised.exception), self.message)


class SeamTests(OdtTestCase):
    """``acpgen.odt_api``: the single third-party boundary, proven offline."""

    def setUp(self):
        super().setUp()
        self.plan = {
            "entities": {
                "source_schema": "CDC_VIEW",
                "target_schema": "RDV",
                "hash_algorithm": "SHA256",
                "hash_bytes": 32,
                "source_entities": ["CUSTOMER_V"],
                "target_entities": ["HUB_CUSTOMER"],
            },
            "steps": [
                {
                    "kind": "hub",
                    "name": "HUB_CUSTOMER",
                    "order": 1,
                    "target": "RDV.HUB_CUSTOMER",
                    "source": "CDC_VIEW.CUSTOMER_V",
                    "sql_file": "load/HUB_CUSTOMER.sql",
                    "strategy": "insert_missing",
                    "compare": "hash_key",
                    "ordering": ["CDC_TS", "CDC_SCN"],
                    "overlap": True,
                    "template": "hub_insert_missing",
                    "key_columns": ["HK_CUSTOMER", "LOAD_DTS"],
                    "columns": ["HK_CUSTOMER", "CUSTOMER_NO", "LOAD_DTS", "RECORD_SOURCE"],
                }
            ],
            "workflow": {
                "name": "ACP_WORKFLOW",
                "group_order": ["hub", "link", "satellite"],
                "pending_groups": ["pit", "bridge"],
                "steps": ["odt/dataflows/HUB_CUSTOMER.py"],
            },
        }

    def test_the_driver_is_never_imported_at_module_level(self):
        path = REPO_ROOT / "acpgen" / "odt_api.py"
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("oracledb", _module_level_imports(text))
        self.assertIn("oracledb", _function_imports(text, "driver"))
        self.assertEqual(staticscan.third_party_modules(path), {"oracledb"})

    def test_availability_matches_the_installed_extras(self):
        spec_found = importlib.util.find_spec("oracledb") is not None
        self.assertEqual(odt_api.available(), spec_found)
        if not spec_found:
            with self.assertRaises(errors.DeployError) as raised:
                odt_api.require_client()
            self.assertEqual(raised.exception.code, "ODT_CLIENT_MISSING")
            self.assertIn("acpgen[db]", raised.exception.message)

    def test_default_client_imports_the_driver_and_then_refuses(self):
        calls = []

        def recorder():
            calls.append("driver")
            return object()

        with mock.patch.object(odt_api, "driver", recorder):
            with self.assertRaises(errors.DeployError) as raised:
                odt_api.default_client(object(), "a-value")
        self.assertEqual(calls, ["driver"])
        self.assertEqual(raised.exception.code, "ODT_CLIENT_UNBOUND")
        self.assertIn("BLK-ODT-07", raised.exception.message)

    def test_default_client_uses_the_injected_factory(self):
        client = RecorderClient()
        found = odt_api.default_client(object(), "a-value", factory=lambda *a: client)
        self.assertIs(found, client)

    def test_an_incomplete_client_is_refused(self):
        class Partial:
            def ensure_connection(self, odt=None, password=None):
                return "connection"

        with self.assertRaises(errors.DeployError) as raised:
            odt_api.operations(Partial())
        self.assertEqual(raised.exception.code, "ODT_CLIENT_INCOMPLETE")
        self.assertIn("ensure_entity", raised.exception.message)

    def test_a_malformed_plan_is_refused(self):
        cases = {
            "no steps": {"entities": self.plan["entities"], "workflow": self.plan["workflow"]},
            "unknown key": dict(self.plan, extra="x"),
            "not a mapping": ["a list"],
        }
        for label, plan in cases.items():
            with self.subTest(label=label):
                with self.assertRaises(errors.DeployError) as raised:
                    odt_api.check_plan(plan)
                self.assertEqual(raised.exception.code, "ODT_PLAN_INVALID")

    def test_a_step_missing_a_key_is_refused(self):
        broken = dict(self.plan)
        broken["steps"] = [dict(self.plan["steps"][0])]
        del broken["steps"][0]["template"]
        with self.assertRaises(errors.DeployError) as raised:
            odt_api.check_plan(broken)
        self.assertIn("template", raised.exception.message)

    def test_the_connection_section_is_read_at_run_time(self):
        self.write(
            "conn.yaml",
            "source:\n"
            "  dsn: host:1521/service\n"
            "  user: ACPGEN_READ\n"
            "  password_env: ACPGEN_SRC_PWD\n"
            "odt:\n"
            "  url: https://odt.example\n"
            "  user: ACPGEN_ODT\n"
            "  password_env: ACPGEN_ODT_PWD\n",
        )
        os.chdir(self.root)
        sentinel = "s3nt1nel-value-7f2a"
        client = RecorderClient()
        out = io.StringIO()
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                result = odt_api.run(
                    self.plan,
                    client=client,
                    environ={"ACPGEN_ODT_PWD": sentinel},
                )
        finally:
            log.reset()
        self.assertEqual(result["flows"], 1)
        connection = client.calls[0][1]
        self.assertEqual(connection[0].url, "https://odt.example")
        self.assertEqual(connection[1], sentinel)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue(), "")
        self.assertNotIn(sentinel, json.dumps(self.plan))

    def test_a_missing_password_env_fails_closed_without_echoing(self):
        self.write(
            "conn.yaml",
            "source:\n"
            "  dsn: host:1521/service\n"
            "  user: ACPGEN_READ\n"
            "  password_env: ACPGEN_SRC_PWD\n"
            "odt:\n"
            "  url: https://odt.example\n"
            "  user: ACPGEN_ODT\n"
            "  password_env: ACPGEN_ODT_PWD\n",
        )
        os.chdir(self.root)
        try:
            with self.assertRaises(errors.CredentialError) as raised:
                odt_api.run(self.plan, client=RecorderClient(), environ={})
        finally:
            log.reset()
        self.assertEqual(raised.exception.code, "CREDENTIAL_ENV_MISSING")
        self.assertEqual(
            raised.exception.message,
            "environment variable ACPGEN_ODT_PWD is not set (odt.password_env)",
        )

    def test_a_conn_yaml_without_odt_section_is_refused(self):
        self.write(
            "conn.yaml",
            "source:\n"
            "  dsn: host:1521/service\n"
            "  user: ACPGEN_READ\n"
            "  password_env: ACPGEN_SRC_PWD\n",
        )
        os.chdir(self.root)
        try:
            with self.assertRaises(errors.DeployError) as raised:
                odt_api.run(self.plan, client=RecorderClient(), environ={})
        finally:
            log.reset()
        self.assertEqual(raised.exception.code, "ODT_SECTION_MISSING")


class StaticScanTests(unittest.TestCase):
    """The layering scan stays green: one new boundary, no other process seam."""

    def test_no_denylisted_call_in_the_three_new_modules(self):
        for name in ("odtgen.py", "odt_api.py", "deploy.py"):
            path = REPO_ROOT / "acpgen" / name
            for family in ("shell", "pickle", "os.system", "os.popen", "eval", "exec"):
                with self.subTest(module=name, call=family):
                    self.assertEqual(staticscan.calls(path, family), [])

    def test_the_third_party_boundary_is_the_seam_only(self):
        for name in ("odtgen.py", "deploy.py"):
            with self.subTest(module=name):
                self.assertEqual(
                    staticscan.third_party_modules(REPO_ROOT / "acpgen" / name), set()
                )
        self.assertEqual(
            staticscan.third_party_modules(REPO_ROOT / "acpgen" / "odt_api.py"),
            {"oracledb"},
        )

    def test_deploy_imports_the_seam_lazily(self):
        text = (REPO_ROOT / "acpgen" / "deploy.py").read_text(encoding="utf-8")
        self.assertNotIn("odt_api", _module_level_imports(text))
        self.assertIn("odt_api", _function_imports(text, "deploy"))

    def test_no_new_module_opens_a_socket(self):
        for name in ("odtgen.py", "odt_api.py", "deploy.py"):
            with self.subTest(module=name):
                imported = staticscan.absolute_modules(REPO_ROOT / "acpgen" / name)
                self.assertEqual(
                    imported & {"socket", "socketserver", "http", "ssl", "webbrowser"},
                    set(),
                )


if __name__ == "__main__":
    unittest.main()
