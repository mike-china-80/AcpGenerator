"""Live discovery (task B-L1b): the query set behind an injected fake driver.

Everything here is offline. A fake ``oracledb`` module is installed in
``sys.modules`` for the duration of one run and removed afterwards; it answers
the data-dictionary queries of ``spec/acpgen.spec`` Part B section 6 from canned
rows and records every statement it receives. Nothing opens a socket, no
credential exists, and no Oracle client is involved.

What is proven, and what is not:

- the snapshot a live read produces equals a reviewed expected structure, and two
  runs of the same rows are byte-identical;
- the query set touches exactly the ten ``ALL_*`` dictionary views of section 6,
  every statement comes from the module's pinned ``QUERY_SET``, and no statement
  carries a DDL/DML keyword (read-only on the source);
- the two section 6.1 amendments: a configured ``active_tables`` entry outside
  the visible lineage logs a WARNING and is used as-is, and a key matching no
  object fails naming the key;
- the driver is optional: without the ``db`` extra the command exits 1 with the
  coded "install acpgen[db]" line, never a traceback and never an ImportError
  text;
- secrets fail closed and stay quiet: a missing or empty ``password_env`` exits 1
  without prompting and without echoing a value, a DSN carrying embedded
  credentials is refused before any connection attempt, and a per-run
  ``secrets.token_hex(16)`` sentinel reaches no sink while the four VERBOSE-DIAG
  values do reach the ``--verbose`` console stream only;
- ``acpgen.log`` stays INFO only at ``--verbose``, and the ``conn.yaml`` mode
  guard is exercised through ``acpgen.config.file_mode_ok`` with injected
  ``st_mode`` values.

The real query path cannot run here: ``oracledb`` is not installed and no
Oracle environment is reachable. ``BLK-15.1-live`` records that, and no assertion
in this module claims a real schema was read.
"""

import argparse
import contextlib
import io
import json
import os
import re
import secrets
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import cli, config, discovery, errors, log, selection, snapshot  # noqa: E402

SCHEMA = "CDC_VIEW"
DSN = "db.example.test:1521/CDB1"
USER = "CDC_READER"
PASSWORD_ENV = "ACPGEN_L1B_PWD"
WRITE_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|TRUNCATE)\b", re.IGNORECASE
)
DICTIONARY_VIEW_RE = re.compile(r"\bALL_[A-Z_]+\b")
SUMMARY = "schema CDC_VIEW: 2 view, 2 table, 20 columns -> metadata/CDC_VIEW.json"
SNAPSHOT_RELATIVE = f"metadata/{SCHEMA}.json"

OBJECT_NAMES = ("OBJECT_NAME", "OBJECT_KIND", "COMMENTS")
COUNT_NAMES = ("TABLE_NAME", "NUM_ROWS")
COLUMN_NAMES = (
    "COLUMN_NAME",
    "DATA_TYPE",
    "DATA_LENGTH",
    "CHAR_LENGTH",
    "CHAR_USED",
    "DATA_PRECISION",
    "DATA_SCALE",
    "NULLABLE",
    "COLUMN_ID",
    "COMMENTS",
)
CONSTRAINT_NAMES = (
    "CONSTRAINT_NAME",
    "CONSTRAINT_TYPE",
    "COLUMN_NAME",
    "R_OWNER",
    "R_TABLE_NAME",
    "R_COLUMN_NAME",
)
INDEX_NAMES = ("INDEX_NAME", "UNIQUENESS", "COLUMN_NAME", "COLUMN_POSITION")
DEPENDENCY_NAMES = ("REFERENCED_OWNER", "REFERENCED_NAME", "REFERENCED_TYPE")


def column_row(
    name,
    data_type,
    position,
    nullable="N",
    comment=None,
    length=None,
    char_length=None,
    char_used=None,
    precision=None,
    scale=None,
):
    """One ``ALL_TAB_COLUMNS`` row, in the order the query returns it."""

    return (
        name,
        data_type,
        length,
        char_length,
        char_used,
        precision,
        scale,
        nullable,
        position,
        comment,
    )


def varchar(name, position, length, nullable="N", comment=None, char_length=None):
    """A ``VARCHAR2`` row: ``char_length`` set means a CHAR-semantics column."""

    return column_row(
        name,
        "VARCHAR2",
        position,
        nullable=nullable,
        comment=comment,
        length=length,
        char_length=char_length,
        char_used="C" if char_length is not None else "B",
    )


def number(name, position, precision, nullable="Y", scale=0):
    return column_row(
        name, "NUMBER", position, nullable=nullable, precision=precision, scale=scale
    )


def timestamp(name, position, nullable="N", comment=None):
    return column_row(
        name, "TIMESTAMP(6)", position, nullable=nullable, comment=comment, scale=6
    )


def char(name, position, nullable="N", comment=None):
    return column_row(
        name, "CHAR", position, nullable=nullable, comment=comment, length=1
    )


CDC_COMMENT = "Change timestamp set by CDC."
OPERATION_COMMENT = "Change operation (I, U or D)."

DEFAULT_DATA = {
    "objects": [
        ("PRODUCT", "TABLE", "Product reference table."),
        ("CUSTOMER_V", "VIEW", "Active customer records."),
        ("ORDER_LINE_V", "VIEW", "Order lines with their product reference."),
        ("CATEGORY", "TABLE", None),
    ],
    "row_counts": [("CATEGORY", 42), ("PRODUCT", None)],
    "columns": {
        "PRODUCT": [
            varchar("PRODUCT_CODE", 1, 20, comment="Business identifier of the product."),
            varchar("PRODUCT_NAME", 2, 80, nullable="Y"),
            timestamp("CDC_TS", 3, comment=CDC_COMMENT),
            char("CDC_OP", 4, comment=OPERATION_COMMENT),
            number("CDC_SCN", 5, 19),
        ],
        "CATEGORY": [
            varchar("CATEGORY_CODE", 1, 8),
            varchar("CATEGORY_NAME", 2, 40, nullable="Y"),
        ],
        "CUSTOMER": [
            varchar(
                "CUSTOMER_NO", 1, 10, comment="Business identifier of the customer."
            ),
            varchar("EMAIL", 2, 480, nullable="Y", char_length=120),
            timestamp("CDC_TS", 3, comment=CDC_COMMENT),
            char("CDC_OP", 4, comment=OPERATION_COMMENT),
            number("CDC_SCN", 5, 19),
        ],
        "CUSTOMER_ACTIVE": [
            varchar("CUSTOMER_NO", 1, 10),
            varchar("EMAIL", 2, 480, nullable="Y", char_length=120),
        ],
        "CUSTOMER_V": [
            varchar(
                "CUSTOMER_NO", 1, 10, comment="Business identifier of the customer."
            ),
            varchar("EMAIL", 2, 480, nullable="Y", char_length=120),
            timestamp("CDC_TS", 3, comment=CDC_COMMENT),
            char("CDC_OP", 4, comment=OPERATION_COMMENT),
            number("CDC_SCN", 5, 19),
        ],
        "ORDER_LINE": [
            varchar("ORDER_NO", 1, 12),
            number("LINE_NO", 2, 4, nullable="N"),
            varchar("CUSTOMER_NO", 3, 10),
            varchar("PRODUCT_CODE", 4, 20),
            number("QUANTITY", 5, 9, scale=2),
            timestamp("CDC_TS", 6),
            char("CDC_OP", 7),
            number("CDC_SCN", 8, 19),
        ],
        "ORDER_LINE_V": [
            varchar("ORDER_NO", 1, 12),
            number("LINE_NO", 2, 4, nullable="N"),
            varchar("CUSTOMER_NO", 3, 10),
            varchar("PRODUCT_CODE", 4, 20),
            number("QUANTITY", 5, 9, scale=2),
            timestamp("CDC_TS", 6, comment=CDC_COMMENT),
            char("CDC_OP", 7, comment=OPERATION_COMMENT),
            number("CDC_SCN", 8, 19),
        ],
    },
    "constraints": {
        "PRODUCT": [("PK_PRODUCT", "P", "PRODUCT_CODE", None, None, None)],
        "CATEGORY": [("PK_CATEGORY", "P", "CATEGORY_CODE", None, None, None)],
        "CUSTOMER": [
            ("PK_CUSTOMER", "P", "CUSTOMER_NO", None, None, None),
            ("UK_CUSTOMER_EMAIL", "U", "EMAIL", None, None, None),
        ],
        "CUSTOMER_ACTIVE": [
            ("PK_CUSTOMER_ACTIVE", "P", "CUSTOMER_NO", None, None, None)
        ],
        "ORDER_LINE": [
            (
                "FK_ORDER_LINE_CUSTOMER",
                "R",
                "CUSTOMER_NO",
                "CDC_VIEW",
                "CUSTOMER",
                "CUSTOMER_NO",
            ),
            (
                "FK_ORDER_LINE_PRODUCT",
                "R",
                "PRODUCT_CODE",
                "CDC_VIEW",
                "PRODUCT",
                "PRODUCT_CODE",
            ),
        ],
    },
    "indexes": {
        "CUSTOMER": [("UK_CUSTOMER_EMAIL", "UNIQUE", "EMAIL", 1)],
        "ORDER_LINE": [
            ("UX_ORDER_LINE", "UNIQUE", "ORDER_NO", 1),
            ("UX_ORDER_LINE", "UNIQUE", "LINE_NO", 2),
            ("IX_ORDER_LINE_PRODUCT", "NONUNIQUE", "PRODUCT_CODE", 1),
        ],
    },
    "dependencies": {
        "CUSTOMER_V": [
            ("CDC_VIEW", "CUSTOMER", "TABLE"),
            ("CDC_VIEW", "CUSTOMER_HIST", "TABLE"),
        ],
        "ORDER_LINE_V": [("CDC_VIEW", "MID_V", "VIEW")],
        "MID_V": [
            ("CDC_VIEW", "ORDER_LINE", "TABLE"),
            ("CDC_VIEW", "ORDER_LINE_V", "VIEW"),
        ],
    },
}


def data_with(**overrides):
    """Return a copy of :data:`DEFAULT_DATA` with whole families replaced."""

    data = dict(DEFAULT_DATA)
    data.update(overrides)
    return data


class FakeOracleError(Exception):
    """The fake driver's error class, shaped like ``oracledb.Error``."""


class FakeCursor:
    """A cursor that answers from the canned rows and records the statement."""

    def __init__(self, harness):
        self._harness = harness
        self.description = None
        self._rows = []
        self.closed = False

    def execute(self, statement, parameters=None):
        text = str(statement)
        self._harness.statements.append((text, dict(parameters or {})))
        names, rows = self._harness.answer(text, dict(parameters or {}))
        self.description = [
            (name, None, None, None, None, None, None) for name in names
        ]
        self._rows = [tuple(row) for row in rows]

    def fetchall(self):
        return list(self._rows)

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, harness):
        self._harness = harness
        self.cursor_opened = 0

    def cursor(self):
        self.cursor_opened += 1
        return FakeCursor(self._harness)

    def close(self):
        self._harness.connection_closes += 1


class FakeOracle:
    """A fake ``oracledb`` module, its connection, and what it was asked.

    ``answers`` are dispatched on a marker inside the statement plus the ``name``
    bind, so one fake serves the per-object queries of the whole snapshot.
    """

    def __init__(self, data=None, connect_error=None, fail_on=None):
        self.data = dict(DEFAULT_DATA if data is None else data)
        self.connects = []
        self.statements = []
        self.connection_closes = 0
        self.connect_error = connect_error
        self.fail_on = fail_on
        self.query_error = "ORA-00942: table or view does not exist"
        self.module = self._build_module()

    def _build_module(self):
        module = types.ModuleType("oracledb")
        module.Error = FakeOracleError
        module.connect = self.connect
        return module

    def connect(self, user=None, password=None, dsn=None):
        self.connects.append({"user": user, "password": password, "dsn": dsn})
        if self.connect_error is not None:
            raise self.connect_error
        return FakeConnection(self)

    def answer(self, statement, parameters):
        if self.fail_on is not None and self.fail_on in statement:
            raise FakeOracleError(self.query_error)
        name = parameters.get("name")
        if "ALL_DEPENDENCIES" in statement:
            return DEPENDENCY_NAMES, self.data["dependencies"].get(name, [])
        if "ALL_IND_COLUMNS" in statement:
            return INDEX_NAMES, self.data["indexes"].get(name, [])
        if "ALL_TAB_COLUMNS" in statement:
            return COLUMN_NAMES, self.data["columns"].get(name, [])
        if "ALL_CONS_COLUMNS" in statement:
            return CONSTRAINT_NAMES, self.data["constraints"].get(name, [])
        if "NUM_ROWS" in statement:
            return COUNT_NAMES, self.data["row_counts"]
        if "ALL_VIEWS" in statement:
            return OBJECT_NAMES, self.data["objects"]
        raise AssertionError(f"unexpected statement: {statement}")


class BlockedStdin:
    """A stdin that fails the test if anything reads it."""

    def __init__(self):
        self.reads = 0

    def isatty(self):
        return False

    def _refuse(self, *args, **kwargs):
        self.reads += 1
        raise AssertionError("the command must not read stdin")

    read = _refuse
    readline = _refuse
    readlines = _refuse


@contextlib.contextmanager
def installed(module):
    """Install ``module`` as ``oracledb`` for one block, then restore."""

    had = "oracledb" in sys.modules
    saved = sys.modules.get("oracledb")
    sys.modules["oracledb"] = module
    try:
        yield module
    finally:
        if had:
            sys.modules["oracledb"] = saved
        else:
            sys.modules.pop("oracledb", None)


@contextlib.contextmanager
def blocked_driver():
    """Make ``import oracledb`` fail, as on an install without the ``db`` extra."""

    had = "oracledb" in sys.modules
    saved = sys.modules.get("oracledb")
    sys.modules.pop("oracledb", None)
    sys.modules["oracledb"] = None
    try:
        yield
    finally:
        sys.modules.pop("oracledb", None)
        if had:
            sys.modules["oracledb"] = saved


def _snapshot_column(name, data_type, position, nullable, comment=None):
    return {
        "name": name,
        "data_type": data_type,
        "nullable": nullable,
        "position": position,
        "comment": comment,
    }


def _snapshot_constraint(name, kind, columns, ref_schema=None, ref_table=None,
                         ref_columns=()):
    return {
        "name": name,
        "kind": kind,
        "columns": list(columns),
        "ref_schema": ref_schema,
        "ref_table": ref_table,
        "ref_columns": list(ref_columns),
    }


def _snapshot_index(name, columns):
    return {"name": name, "columns": list(columns)}


def _lineage(active_table, base_tables, resolution):
    return {
        "active_table": active_table,
        "base_tables": list(base_tables),
        "resolution": resolution,
    }


EXPECTED = {
    "snapshot_version": 1,
    "schema": SCHEMA,
    "objects": [
        {
            "name": "CATEGORY",
            "kind": "TABLE",
            "comment": None,
            "row_count": 42,
            "columns": [
                _snapshot_column("CATEGORY_CODE", "VARCHAR2(8)", 1, False),
                _snapshot_column("CATEGORY_NAME", "VARCHAR2(40)", 2, True),
            ],
            "constraints": [
                _snapshot_constraint("PK_CATEGORY", "PK", ("CATEGORY_CODE",))
            ],
            "unique_indexes": [],
            "lineage": _lineage("CATEGORY", (), "table"),
        },
        {
            "name": "PRODUCT",
            "kind": "TABLE",
            "comment": "Product reference table.",
            "row_count": None,
            "columns": [
                _snapshot_column(
                    "PRODUCT_CODE",
                    "VARCHAR2(20)",
                    1,
                    False,
                    "Business identifier of the product.",
                ),
                _snapshot_column("PRODUCT_NAME", "VARCHAR2(80)", 2, True),
                _snapshot_column("CDC_TS", "TIMESTAMP(6)", 3, False, CDC_COMMENT),
                _snapshot_column("CDC_OP", "CHAR(1)", 4, False, OPERATION_COMMENT),
                _snapshot_column("CDC_SCN", "NUMBER(19)", 5, True),
            ],
            "constraints": [
                _snapshot_constraint("PK_PRODUCT", "PK", ("PRODUCT_CODE",))
            ],
            "unique_indexes": [],
            "lineage": _lineage("PRODUCT", (), "table"),
        },
        {
            "name": "CUSTOMER_V",
            "kind": "VIEW",
            "comment": "Active customer records.",
            "row_count": None,
            "columns": [
                _snapshot_column(
                    "CUSTOMER_NO",
                    "VARCHAR2(10)",
                    1,
                    False,
                    "Business identifier of the customer.",
                ),
                _snapshot_column("EMAIL", "VARCHAR2(120)", 2, True),
                _snapshot_column("CDC_TS", "TIMESTAMP(6)", 3, False, CDC_COMMENT),
                _snapshot_column("CDC_OP", "CHAR(1)", 4, False, OPERATION_COMMENT),
                _snapshot_column("CDC_SCN", "NUMBER(19)", 5, True),
            ],
            "constraints": [
                _snapshot_constraint("PK_CUSTOMER", "PK", ("CUSTOMER_NO",)),
                _snapshot_constraint("UK_CUSTOMER_EMAIL", "UK", ("EMAIL",)),
            ],
            "unique_indexes": [_snapshot_index("UK_CUSTOMER_EMAIL", ("EMAIL",))],
            "lineage": _lineage("CUSTOMER", ("CUSTOMER", "CUSTOMER_HIST"), "configured"),
        },
        {
            "name": "ORDER_LINE_V",
            "kind": "VIEW",
            "comment": "Order lines with their product reference.",
            "row_count": None,
            "columns": [
                _snapshot_column("ORDER_NO", "VARCHAR2(12)", 1, False),
                _snapshot_column("LINE_NO", "NUMBER(4)", 2, False),
                _snapshot_column("CUSTOMER_NO", "VARCHAR2(10)", 3, False),
                _snapshot_column("PRODUCT_CODE", "VARCHAR2(20)", 4, False),
                _snapshot_column("QUANTITY", "NUMBER(9,2)", 5, True),
                _snapshot_column("CDC_TS", "TIMESTAMP(6)", 6, False, CDC_COMMENT),
                _snapshot_column("CDC_OP", "CHAR(1)", 7, False, OPERATION_COMMENT),
                _snapshot_column("CDC_SCN", "NUMBER(19)", 8, True),
            ],
            "constraints": [
                _snapshot_constraint(
                    "FK_ORDER_LINE_CUSTOMER",
                    "FK",
                    ("CUSTOMER_NO",),
                    "CDC_VIEW",
                    "CUSTOMER",
                    ("CUSTOMER_NO",),
                ),
                _snapshot_constraint(
                    "FK_ORDER_LINE_PRODUCT",
                    "FK",
                    ("PRODUCT_CODE",),
                    "CDC_VIEW",
                    "PRODUCT",
                    ("PRODUCT_CODE",),
                ),
            ],
            "unique_indexes": [
                _snapshot_index("UX_ORDER_LINE", ("ORDER_NO", "LINE_NO"))
            ],
            "lineage": _lineage("ORDER_LINE", ("ORDER_LINE",), "lineage"),
        },
    ],
}


def select_args():
    """The frozen ``select`` namespace, so a live snapshot is read offline."""

    return argparse.Namespace(
        command="select", file=None, interactive=False, kind="all", verbose=False
    )


class LiveTestCase(unittest.TestCase):
    """A workspace, a per-run password sentinel, and the real CLI entry point."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        os.chdir(self.root)
        self.sentinel = secrets.token_hex(16)
        self._environment = mock.patch.dict(
            os.environ, {PASSWORD_ENV: self.sentinel}, clear=False
        )
        self._environment.start()

    def tearDown(self):
        self._environment.stop()
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def write_conn(self, dsn=DSN, user=USER, password_env=PASSWORD_ENV, active=None):
        lines = [
            "source:",
            f"  dsn: {dsn}",
            f"  user: {user}",
            f"  password_env: {password_env}",
        ]
        if active:
            lines.append("  active_tables:")
            for key in sorted(active):
                lines.append(f"    {key}: {active[key]}")
        path = self.root / "conn.yaml"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def discover(self, oracle, extra=(), conn="conn.yaml"):
        """Run ``acpgen discover`` through the CLI against the fake driver."""

        argv = ["discover", "--conn", conn, "--schema", SCHEMA, *list(extra)]
        log.reset()
        out, err = io.StringIO(), io.StringIO()
        with installed(oracle.module):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(argv)
        return code, out.getvalue(), err.getvalue()

    def snapshot_bytes(self):
        return (self.root / SNAPSHOT_RELATIVE).read_bytes()

    def snapshot_document(self):
        return json.loads(self.snapshot_bytes().decode("utf-8"))

    def log_text(self):
        path = self.root / "acpgen.log"
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    def sinks(self, out, err):
        """Every sink of one run: the streams, ``acpgen.log``, ``metadata/``, ``out/``.

        ``conn.yaml`` is deliberately excluded: it holds the DSN and the variable
        name by design, and section 14.1 bounds what a *command* may print or
        write, not what the operator wrote in the input file.
        """

        texts = {"stdout": out, "stderr": err, "acpgen.log": self.log_text()}
        for directory in ("metadata", "out"):
            base = self.root / directory
            if not base.is_dir():
                continue
            for path in sorted(base.rglob("*")):
                if path.is_file():
                    key = f"{directory}/{path.relative_to(base).as_posix()}"
                    texts[key] = path.read_text(encoding="utf-8", errors="replace")
        return texts


class QuerySetTests(LiveTestCase):
    """Section 6: the snapshot, the ten dictionary views, read-only statements."""

    def test_the_snapshot_matches_the_reviewed_structure(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, out, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        self.assertEqual(out, SUMMARY + "\n")
        self.assertEqual(self.snapshot_document(), EXPECTED)
        found = snapshot.Snapshot.load(self.root / SNAPSHOT_RELATIVE)
        self.assertEqual(
            [item.name for item in found.objects],
            ["CATEGORY", "PRODUCT", "CUSTOMER_V", "ORDER_LINE_V"],
        )
        self.assertNotIn("oracledb", sys.modules, "the fake driver was not removed")

    def test_two_runs_of_the_same_rows_are_byte_identical(self):
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        first_code, _, first_err = self.discover(FakeOracle())
        self.assertEqual(first_code, 0, first_err)
        first = self.snapshot_bytes()
        second_code, _, second_err = self.discover(FakeOracle())
        self.assertEqual(second_code, 0, second_err)
        self.assertEqual(first, self.snapshot_bytes())
        self.assertEqual(json.loads(first.decode("utf-8")), EXPECTED)

    def test_the_connection_is_opened_once_with_the_resolved_password(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, _, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(oracle.connects), 1)
        self.assertEqual(oracle.connects[0]["user"], USER)
        self.assertEqual(oracle.connects[0]["dsn"], DSN)
        self.assertEqual(oracle.connects[0]["password"], self.sentinel)
        self.assertEqual(oracle.connection_closes, 1)

    def test_every_dictionary_view_of_the_query_set_is_touched(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, _, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        statements = [statement for statement, _ in oracle.statements]
        self.assertTrue(statements)
        touched = set()
        for statement in statements:
            touched |= set(DICTIONARY_VIEW_RE.findall(statement))
        self.assertEqual(touched, set(discovery.DICTIONARY_VIEWS))
        declared = set()
        for _, sql in discovery.QUERY_SET:
            declared |= set(DICTIONARY_VIEW_RE.findall(sql))
        self.assertEqual(declared, set(discovery.DICTIONARY_VIEWS))
        self.assertLessEqual(
            set(statements),
            {sql for _, sql in discovery.QUERY_SET},
            "a statement outside the pinned query set reached the driver",
        )

    def test_no_statement_carries_a_ddl_or_dml_keyword(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, _, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        for statement, _ in oracle.statements:
            self.assertIsNone(WRITE_KEYWORDS.search(statement), statement)
        for _, sql in discovery.QUERY_SET:
            self.assertIsNone(WRITE_KEYWORDS.search(sql), sql)

    def test_no_statement_carries_the_password_or_an_unexpected_bind(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, _, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        for statement, parameters in oracle.statements:
            self.assertEqual(set(parameters) - {"owner", "name"}, set())
            self.assertNotIn(self.sentinel, statement)
            self.assertNotIn(self.sentinel, json.dumps(parameters))
            self.assertEqual(parameters.get("owner"), SCHEMA)

    def test_a_missing_statistic_is_a_null_row_count_and_prints_as_dash(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, _, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        found = snapshot.Snapshot.load(self.root / SNAPSHOT_RELATIVE)
        self.assertIsNone(found.find("PRODUCT").row_count)
        self.assertEqual(found.find("CATEGORY").row_count, 42)
        self.assertIsNone(found.find("CUSTOMER_V").row_count)
        out = io.StringIO()
        log.reset()
        with contextlib.redirect_stdout(out):
            listed = selection.run_select(
                select_args(),
                workspace_root=self.root,
                log_path=self.root / "select.log",
            )
        self.assertEqual(listed, 0)
        rows = {
            line.split()[0]: line.split()[1:]
            for line in out.getvalue().splitlines()
            if line.split() and not line.startswith("name")
        }
        self.assertEqual(rows["PRODUCT"], ["5", "-", "new"])
        self.assertEqual(rows["CATEGORY"], ["2", "42", "new"])


class ActiveTableTests(LiveTestCase):
    """Section 6.1, the two v2.3 amendments."""

    def test_a_configured_active_table_outside_the_lineage_warns_and_is_used(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CUSTOMER_ACTIVE"})
        code, out, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        self.assertIn("outside the visible lineage", err)
        self.assertIn("CUSTOMER_ACTIVE", err)
        document = self.snapshot_document()
        customer = [item for item in document["objects"] if item["name"] == "CUSTOMER_V"]
        self.assertEqual(len(customer), 1)
        self.assertEqual(customer[0]["lineage"]["active_table"], "CUSTOMER_ACTIVE")
        self.assertEqual(customer[0]["lineage"]["resolution"], "configured")
        self.assertEqual(customer[0]["lineage"]["base_tables"],
                         ["CUSTOMER", "CUSTOMER_HIST"])
        self.assertEqual(
            [item["name"] for item in customer[0]["constraints"]],
            ["PK_CUSTOMER_ACTIVE"],
        )
        file_text = self.log_text()
        self.assertIn("WARNING", file_text)
        self.assertIn("outside the visible lineage", file_text)
        self.assertNotIn("DEBUG", file_text)

    def test_a_configured_key_matching_no_object_fails_naming_the_key(self):
        oracle = FakeOracle()
        self.write_conn(active={"XREF_V": "CUSTOMER"})
        code, out, err = self.discover(oracle)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err,
            "Error: active_tables key XREF_V is unavailable in schema CDC_VIEW\n",
        )
        self.assertFalse((self.root / "metadata").exists())

    def test_verbose_lists_the_visible_views_when_a_key_is_missing(self):
        oracle = FakeOracle()
        self.write_conn(active={"XREF_V": "CUSTOMER"})
        code, out, err = self.discover(oracle, ["--verbose"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("DEBUG discover visible view: CUSTOMER_V", err)
        self.assertIn("DEBUG discover visible view: ORDER_LINE_V", err)
        self.assertIn("unavailable in schema", err)


class DriverTests(LiveTestCase):
    """The ``db`` extra is optional and its absence is one coded line."""

    def test_a_missing_driver_exits_one_with_the_db_extra_message(self):
        self.write_conn()
        oracle = FakeOracle()
        log.reset()
        out, err = io.StringIO(), io.StringIO()
        with blocked_driver():
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(
                    ["discover", "--conn", "conn.yaml", "--schema", SCHEMA]
                )
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        lines = err.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("Error: "))
        self.assertIn("acpgen[db]", lines[0])
        self.assertNotIn("Traceback", err.getvalue())
        self.assertNotIn("ImportError", err.getvalue())
        self.assertFalse((self.root / "metadata").exists())
        self.assertEqual(oracle.connects, [])

    def test_the_driver_error_is_coded_and_never_an_import_error_text(self):
        with blocked_driver():
            with self.assertRaises(errors.AcpgenError) as raised:
                discovery.driver()
        error = raised.exception
        self.assertIn(
            error.code,
            (discovery.DRIVER_MISSING_CODE, discovery.DRIVER_BROKEN_CODE),
        )
        self.assertIn("acpgen[db]", str(error))
        self.assertEqual(error.exit_code, 1)

    def test_importing_the_module_still_pulls_no_driver(self):
        self.assertNotIn("oracledb", sys.modules)
        source = discovery.OracleSource()
        with blocked_driver():
            with self.assertRaises(errors.AcpgenError) as raised:
                source.objects()
        self.assertIn(
            raised.exception.code,
            (discovery.DRIVER_MISSING_CODE, discovery.DRIVER_BROKEN_CODE),
        )


class CredentialTests(LiveTestCase):
    """Section 13 and 14.1 bound 3: fail closed, never echo, refuse before connecting."""

    def test_a_missing_password_env_exits_one_without_prompting(self):
        self.write_conn(password_env="ACPGEN_L1B_GONE")
        oracle = FakeOracle()
        probe = BlockedStdin()
        with mock.patch("builtins.input", side_effect=AssertionError("no prompt")):
            with mock.patch.object(sys, "stdin", probe):
                code, out, err = self.discover(oracle)
        self.assertEqual(probe.reads, 0, "the command read stdin")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertIn("ACPGEN_L1B_GONE", err)
        self.assertIn("is not set", err)
        self.assertEqual(oracle.connects, [])
        self.assertFalse((self.root / "metadata").exists())
        for name, text in self.sinks(out, err).items():
            self.assertNotIn(self.sentinel, text, f"the password reached {name}")

    def test_an_empty_password_env_fails_closed(self):
        self.write_conn(password_env="ACPGEN_L1B_EMPTY")
        with mock.patch.dict(os.environ, {"ACPGEN_L1B_EMPTY": ""}, clear=False):
            oracle = FakeOracle()
            code, out, err = self.discover(oracle)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertIn("ACPGEN_L1B_EMPTY", err)
        self.assertIn("is empty", err)
        self.assertEqual(oracle.connects, [])

    def test_every_credential_carrying_dsn_is_refused_before_connecting(self):
        shapes = (
            ("scott/tiger@db.example.test:1521/CDB1", "tiger"),
            ("scott/tiger@db.example.test:1521:CDB1", "tiger"),
            ("db.example.test:1521/CDB1?PASSWORD=letmein", "letmein"),
            ("db.example.test:1521/CDB1?PWD=letmein", "letmein"),
            ("(DESCRIPTION=(ADDRESS=(HOST=h))(PASSWORD=s3cret))", "s3cret"),
        )
        for dsn, secret in shapes:
            with self.subTest(dsn=dsn):
                oracle = FakeOracle()
                self.write_conn(dsn=dsn)
                code, out, err = self.discover(oracle)
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("Error: "))
                self.assertIn("source.dsn", err)
                self.assertNotIn(secret, err)
                self.assertNotIn(dsn, err)
                self.assertEqual(oracle.connects, [], "a connection was attempted")
                self.assertFalse((self.root / "metadata").exists())


class VerboseDiagnosticTests(LiveTestCase):
    """VERBOSE-DIAG (sections 5.1, 14.1) and the accepted risk SE-1."""

    def test_the_verbose_stream_names_the_connection_but_never_the_password(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, out, err = self.discover(oracle, ["--verbose"])
        self.assertEqual(code, 0, err)
        self.assertIn(f"DEBUG discover connection dsn: {DSN}", err)
        self.assertIn(f"DEBUG discover connection user: {USER}", err)
        self.assertIn(f"DEBUG discover connection password_env: {PASSWORD_ENV}", err)
        self.assertIn("DEBUG discover active_tables keys: CUSTOMER_V", err)
        self.assertIn("DEBUG discover schema object: CUSTOMER_V (VIEW)", err)
        self.assertIn("DEBUG discover schema object: PRODUCT (TABLE)", err)
        for name, text in self.sinks(out, err).items():
            self.assertNotIn(self.sentinel, text, f"the password reached {name}")
        file_text = self.log_text()
        for needle in (DSN, USER, PASSWORD_ENV, "discover connection dsn"):
            self.assertNotIn(needle, file_text)
        self.assertNotIn("DEBUG", file_text)

    def test_default_verbosity_prints_none_of_the_diagnostics(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, out, err = self.discover(oracle)
        self.assertEqual(code, 0, err)
        self.assertEqual(out, SUMMARY + "\n")
        for needle in (DSN, USER, PASSWORD_ENV, self.sentinel):
            for name, text in self.sinks(out, err).items():
                self.assertNotIn(needle, text, f"{needle} reached {name}")

    def test_a_query_failure_shows_the_raw_driver_text_only_at_verbose(self):
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        quiet = FakeOracle(fail_on="ALL_TAB_COLUMNS")
        code, out, err = self.discover(quiet)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err, "Error: the source query failed (ORA-00942)\n")
        self.assertNotIn("table or view does not exist", err)
        self.assertFalse((self.root / "metadata").exists())
        loud = FakeOracle(fail_on="ALL_TAB_COLUMNS")
        code, out, err = self.discover(loud, ["--verbose"])
        self.assertEqual(code, 1)
        self.assertIn(
            "DEBUG discover oracledb error: ORA-00942: table or view does not exist",
            err,
        )
        self.assertIn("Error: the source query failed (ORA-00942)", err)
        self.assertNotIn("Traceback", err)
        for name, text in self.sinks(out, err).items():
            self.assertNotIn(self.sentinel, text, f"the password reached {name}")
        self.assertNotIn("oracledb error", self.log_text())

    def test_a_driver_message_carrying_the_password_is_redacted(self):
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        oracle = FakeOracle(
            connect_error=FakeOracleError(
                f"ORA-01017: invalid credential seen as {self.sentinel}"
            )
        )
        code, out, err = self.discover(oracle, ["--verbose"])
        self.assertEqual(code, 1)
        self.assertIn("Error: the connection to the source failed (ORA-01017)", err)
        self.assertIn(log.REDACTED, err)
        for name, text in self.sinks(out, err).items():
            self.assertNotIn(self.sentinel, text, f"the password reached {name}")

    def test_the_log_file_is_info_only_at_verbose(self):
        oracle = FakeOracle()
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        code, _, err = self.discover(oracle, ["--verbose"])
        self.assertEqual(code, 0, err)
        for line in self.log_text().splitlines():
            self.assertNotIn(" DEBUG ", line)


class FileModeTests(LiveTestCase):
    """The ``conn.yaml`` mode guard, and ``BLK-POSIX-MODE-01/02``."""

    def test_the_verdict_enum_is_complete_and_needs_no_posix_host(self):
        self.assertEqual(
            {item.name for item in config.FileMode},
            {"OK", "REFUSED_WORLD_READABLE", "UNSUPPORTED_PLATFORM"},
        )
        self.assertEqual(
            config.file_mode_ok("conn.yaml", st_mode=0o600, platform="posix"),
            config.FileMode.OK,
        )
        self.assertEqual(
            config.file_mode_ok("conn.yaml", st_mode=0o400, platform="posix"),
            config.FileMode.OK,
        )
        self.assertEqual(
            config.file_mode_ok("conn.yaml", st_mode=0o640, platform="posix"),
            config.FileMode.REFUSED_WORLD_READABLE,
        )
        self.assertEqual(
            config.file_mode_ok("conn.yaml", st_mode=0o604, platform="posix"),
            config.FileMode.REFUSED_WORLD_READABLE,
        )
        self.assertEqual(
            config.file_mode_ok("conn.yaml", st_mode=0o600, platform="nt"),
            config.FileMode.UNSUPPORTED_PLATFORM,
        )

    def test_a_world_readable_conn_yaml_is_refused_before_connecting(self):
        self.write_conn()
        oracle = FakeOracle()
        with mock.patch.object(
            config,
            "file_mode_ok",
            return_value=config.FileMode.REFUSED_WORLD_READABLE,
        ):
            code, out, err = self.discover(oracle)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertIn("0600", err)
        self.assertEqual(oracle.connects, [], "a connection was attempted")
        self.assertFalse((self.root / "metadata").exists())

    def test_an_unsupported_platform_continues_after_the_note(self):
        self.write_conn(active={"CUSTOMER_V": "CDC_VIEW.CUSTOMER"})
        oracle = FakeOracle()
        with mock.patch.object(
            config,
            "file_mode_ok",
            return_value=config.FileMode.UNSUPPORTED_PLATFORM,
        ):
            code, _, err = self.discover(oracle, ["--verbose"])
        self.assertEqual(code, 0, err)
        self.assertIn(
            "DEBUG credentials file mode is not checked on this platform", err
        )


class WorkspaceOrderTests(LiveTestCase):
    """Containment is decided before the credentials file is opened."""

    def test_containment_runs_before_the_credentials_file_is_read(self):
        self.write_conn()
        oracle = FakeOracle()
        probe = mock.Mock(side_effect=AssertionError("the file was opened"))
        with mock.patch.object(discovery.yaml_io, "load", probe):
            code, out, err = self.discover(oracle, conn="../conn.yaml")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertIn("workspace", err)
        self.assertNotIn("Traceback", err)
        self.assertFalse(probe.called, "the escaping path was read")
        self.assertEqual(oracle.connects, [])

    def test_a_contained_path_reaches_the_reader(self):
        self.write_conn()
        oracle = FakeOracle()
        probe = mock.Mock(side_effect=AssertionError("the file was opened"))
        with mock.patch.object(discovery.yaml_io, "load", probe):
            with self.assertRaises(AssertionError):
                self.discover(oracle)
        self.assertTrue(probe.called)


class InjectedFactoryTests(LiveTestCase):
    """The source takes its connection from an injectable factory."""

    def test_an_injected_factory_supplies_the_connection(self):
        oracle = FakeOracle()
        settings = config.ConnConfig.from_mapping(
            {
                "source": {
                    "dsn": DSN,
                    "user": USER,
                    "password_env": PASSWORD_ENV,
                }
            }
        )
        calls = []

        def factory(user=None, password=None, dsn=None):
            calls.append({"user": user, "password": password, "dsn": dsn})
            return oracle.connect(user=user, password=password, dsn=dsn)

        source = discovery.OracleSource(
            settings=settings, schema=SCHEMA, password=self.sentinel, factory=factory
        )
        with installed(oracle.module):
            found = discovery.discover_snapshot(source, SCHEMA)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["password"], self.sentinel)
        self.assertEqual(
            [item.name for item in found.objects],
            ["CATEGORY", "PRODUCT", "CUSTOMER_V", "ORDER_LINE_V"],
        )
        self.assertEqual(found.find("CUSTOMER_V").lineage.resolution, "lineage")
        self.assertEqual(len(oracle.connects), 1)
        source.close()
        source.close()
        self.assertEqual(oracle.connection_closes, 1)

    def test_a_bare_source_reports_the_missing_configuration(self):
        oracle = FakeOracle()
        with installed(oracle.module):
            source = discovery.OracleSource(schema=SCHEMA)
            with self.assertRaises(errors.AcpgenError) as raised:
                source.objects()
        self.assertEqual(raised.exception.code, discovery.UNCONFIGURED_CODE)
        self.assertEqual(oracle.connects, [])


class DisplayTypeTests(unittest.TestCase):
    """The type string of the snapshot, built from ``ALL_TAB_COLUMNS``."""

    def test_the_display_type_of_each_family(self):
        rows = (
            ({"DATA_TYPE": "VARCHAR2", "DATA_LENGTH": 10}, "VARCHAR2(10)"),
            (
                {"DATA_TYPE": "VARCHAR2", "DATA_LENGTH": 480, "CHAR_LENGTH": 120,
                 "CHAR_USED": "C"},
                "VARCHAR2(120)",
            ),
            ({"DATA_TYPE": "CHAR", "DATA_LENGTH": 1}, "CHAR(1)"),
            (
                {"DATA_TYPE": "NUMBER", "DATA_PRECISION": 19, "DATA_SCALE": 0},
                "NUMBER(19)",
            ),
            (
                {"DATA_TYPE": "NUMBER", "DATA_PRECISION": 9, "DATA_SCALE": 2},
                "NUMBER(9,2)",
            ),
            ({"DATA_TYPE": "NUMBER"}, "NUMBER"),
            ({"DATA_TYPE": "DATE"}, "DATE"),
            ({"DATA_TYPE": "TIMESTAMP(6)", "DATA_SCALE": 6}, "TIMESTAMP(6)"),
        )
        for row, expected in rows:
            with self.subTest(row=row):
                self.assertEqual(discovery.display_type(row), expected)


if __name__ == "__main__":
    unittest.main()
