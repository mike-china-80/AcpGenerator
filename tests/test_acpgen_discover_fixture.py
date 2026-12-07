"""Offline discovery (task B-L1a): fixture path, amendments, containment.

Section 15 criterion 1, offline: ``discover`` on the committed
``tests/fixtures/metadata/raw_dict.json`` writes a snapshot byte-identical to the
committed ``CDC_VIEW.json``, and re-running it is byte-identical again. The two
v2.3 amendments of section 6.1 (configured table outside the visible lineage, and
a key that matches no object) are driven through an in-memory source, and the
``--conn`` containment refusals are proven with a probe whose every method raises
on access.

Live acquisition is not implemented in this build (task B-L1b) and
``BLK-15.1-live`` records it; what is proven here is that the module imports
without ``oracledb`` and that the live path fails with one coded line.
"""

import argparse
import contextlib
import io
import logging
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import cli, discovery, errors, log, snapshot  # noqa: E402

METADATA_FIXTURES = TESTS_DIR / "fixtures" / "metadata"
RAW_DICT = METADATA_FIXTURES / "raw_dict.json"
GOLDEN = METADATA_FIXTURES / "CDC_VIEW.json"
SCHEMA = "CDC_VIEW"
DEAD_CODES = ("DISCOVERY_DRIVER_MISSING", "DISCOVERY_LIVE_UNAVAILABLE")


def _args(conn="conn.yaml", schema=SCHEMA, profile=False, verbose=False):
    return argparse.Namespace(
        command="discover", conn=conn, schema=schema, profile=profile, verbose=verbose
    )


def _column(name, data_type="VARCHAR2(10)", position=1):
    return snapshot.Column(
        name=name, data_type=data_type, nullable=False, position=position
    )


class DictSource:
    """An in-memory source: the whole protocol, no file and no socket."""

    def __init__(
        self,
        objects,
        columns=None,
        constraints=None,
        indexes=None,
        lineage=None,
        counts=None,
        configured=None,
    ):
        self._objects = objects
        self._columns = columns or {}
        self._constraints = constraints or {}
        self._indexes = indexes or {}
        self._lineage = lineage or {}
        self._counts = counts or {}
        self._configured = configured or {}

    def identity(self):
        return "dict"

    def objects(self):
        return [dict(row) for row in self._objects]

    def columns(self, object_name):
        return list(self._columns.get(object_name, []))

    def constraints(self, object_name):
        return list(self._constraints.get(object_name, []))

    def unique_indexes(self, object_name):
        return list(self._indexes.get(object_name, []))

    def lineage(self, object_name):
        return {"base_tables": list(self._lineage.get(object_name, []))}

    def row_counts(self):
        return dict(self._counts)

    def active_tables(self):
        return dict(self._configured)


class ProbeSource:
    """A source that raises on every access, so an opened file is observable."""

    def __init__(self):
        self.touched = False

    def _refuse(self, *args, **kwargs):
        self.touched = True
        raise AssertionError("the source must not be consulted")

    identity = _refuse
    objects = _refuse
    columns = _refuse
    constraints = _refuse
    unique_indexes = _refuse
    lineage = _refuse
    row_counts = _refuse
    active_tables = _refuse


class DiscoveryTestCase(unittest.TestCase):
    """A temporary workspace, and a logger reset so no handle outlives the test."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def run_fixture(self, workspace=None, **kwargs):
        base = self.root if workspace is None else workspace
        return discovery.run_discover(
            _args(**kwargs),
            source=discovery.FixtureSource(RAW_DICT),
            workspace_root=base,
            log_path=base / "acpgen.log",
        )


class FixturePathTests(DiscoveryTestCase):
    def test_the_fixture_snapshot_is_byte_identical_to_the_golden(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.run_fixture(), 0)
        written = self.root / "metadata" / f"{SCHEMA}.json"
        self.assertTrue(written.is_file())
        self.assertEqual(written.read_bytes(), GOLDEN.read_bytes())

    def test_rerunning_discovery_is_byte_identical(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.run_fixture()
            first = (self.root / "metadata" / f"{SCHEMA}.json").read_bytes()
            self.run_fixture()
            second = (self.root / "metadata" / f"{SCHEMA}.json").read_bytes()
        self.assertEqual(first, second)
        self.assertEqual(second, GOLDEN.read_bytes())

    def test_discovery_writes_one_snapshot_file_and_the_log(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.run_fixture()
        names = sorted(path.name for path in self.root.iterdir())
        self.assertEqual(names, ["acpgen.log", "metadata"])
        self.assertEqual(
            [path.name for path in (self.root / "metadata").iterdir()],
            [f"{SCHEMA}.json"],
        )

    def test_the_summary_is_the_single_last_line(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.run_fixture()
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(
            lines[-1],
            "schema CDC_VIEW: 2 view, 1 table, 23 columns -> metadata/CDC_VIEW.json",
        )
        self.assertLessEqual(len(lines[-1]), 80)
        for character in out.getvalue():
            self.assertFalse(ord(character) == 0x1B or ord(character) > 0x7E)

    def test_the_table_object_uses_its_native_constraints(self):
        found = discovery.discover_snapshot(
            discovery.FixtureSource(RAW_DICT), SCHEMA
        )
        product = found.find("PRODUCT")
        self.assertEqual(product.kind, snapshot.OBJECT_TABLE)
        self.assertEqual(
            [(item.name, item.columns) for item in product.constraints],
            [("PK_PRODUCT", ("PRODUCT_CODE",))],
        )
        self.assertEqual(product.lineage.resolution, snapshot.RESOLUTION_TABLE)

    def test_only_the_active_table_constraints_are_transposed(self):
        found = discovery.discover_snapshot(discovery.FixtureSource(RAW_DICT), SCHEMA)
        customer = found.find("CUSTOMER_V")
        names = [item.name for item in customer.constraints]
        self.assertIn("PK_CUSTOMER", names)
        self.assertNotIn("PK_CUSTOMER_HIST", names)
        self.assertEqual(customer.lineage.active_table, "CUSTOMER")

    def test_a_non_unique_index_is_not_a_unique_index(self):
        found = discovery.discover_snapshot(discovery.FixtureSource(RAW_DICT), SCHEMA)
        order_line = found.find("ORDER_LINE_V")
        self.assertEqual(
            [item.name for item in order_line.unique_indexes], ["UX_ORDER_LINE"]
        )

    def test_profile_is_accepted_and_changes_nothing(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.run_fixture(profile=True)
        profiled = (self.root / "metadata" / f"{SCHEMA}.json").read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            self.run_fixture(profile=False)
        plain = (self.root / "metadata" / f"{SCHEMA}.json").read_bytes()
        self.assertEqual(profiled, plain)
        self.assertEqual(plain, GOLDEN.read_bytes())

    def test_verbose_reports_the_source_identity_and_nothing_else(self):
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            with contextlib.redirect_stderr(err):
                self.run_fixture(verbose=True)
        self.assertIn("DEBUG discover source: fixture raw_dict.json", err.getvalue())
        self.assertNotIn("oracle", err.getvalue().lower())
        self.assertNotIn(str(self.root), err.getvalue())


class AmendmentTests(unittest.TestCase):
    """Section 6.1: configured key outside the lineage, and an unavailable key."""

    def _source(self, configured, lineage=("CUSTOMER", "CUSTOMER_HIST")):
        return DictSource(
            objects=[{"name": "CUSTOMER_V", "kind": "VIEW", "comment": None}],
            columns={
                "CUSTOMER_V": [_column("CUSTOMER_NO"), _column("EMAIL", "VARCHAR2(120)", 2)],
                "CUSTOMER": [_column("CUSTOMER_NO"), _column("EMAIL", "VARCHAR2(120)", 2)],
                "CUSTOMER_ACTIVE": [
                    _column("CUSTOMER_NO"),
                    _column("EMAIL", "VARCHAR2(120)", 2),
                ],
            },
            constraints={
                "CUSTOMER": [
                    snapshot.Constraint(name="PK_CUSTOMER", kind="PK", columns=("CUSTOMER_NO",))
                ],
                "CUSTOMER_ACTIVE": [
                    snapshot.Constraint(
                        name="PK_CUSTOMER_ACTIVE", kind="PK", columns=("CUSTOMER_NO",)
                    )
                ],
            },
            lineage={"CUSTOMER_V": list(lineage)},
            counts={"CUSTOMER_V": 5},
            configured=configured,
        )

    def test_a_configured_active_table_inside_the_lineage_wins(self):
        found = discovery.discover_snapshot(
            self._source({"CUSTOMER_V": "CUSTOMER"}), SCHEMA
        )
        lineage = found.find("CUSTOMER_V").lineage
        self.assertEqual(lineage.active_table, "CUSTOMER")
        self.assertEqual(lineage.resolution, snapshot.RESOLUTION_CONFIGURED)

    def test_a_configured_active_table_outside_the_lineage_warns_and_is_used(self):
        source = self._source({"CUSTOMER_V": "CUSTOMER_ACTIVE"})
        with self.assertLogs("acpgen", level="WARNING") as captured:
            found = discovery.discover_snapshot(
                source, SCHEMA, logger=logging.getLogger("acpgen")
            )
        self.assertEqual(len(captured.records), 1)
        self.assertIn("outside the visible lineage", captured.output[0])
        self.assertIn("CUSTOMER_ACTIVE", captured.output[0])
        lineage = found.find("CUSTOMER_V").lineage
        self.assertEqual(lineage.active_table, "CUSTOMER_ACTIVE")
        self.assertEqual(lineage.resolution, snapshot.RESOLUTION_CONFIGURED)
        self.assertEqual(
            [item.name for item in found.find("CUSTOMER_V").constraints],
            ["PK_CUSTOMER_ACTIVE"],
        )

    def test_a_key_matching_no_object_names_the_key_and_fails(self):
        source = self._source({"XREF_V": "CUSTOMER"})
        with self.assertRaises(errors.AcpgenError) as raised:
            discovery.discover_snapshot(source, SCHEMA)
        error = raised.exception
        self.assertEqual(error.code, "DISCOVERY_ACTIVE_TABLE_UNAVAILABLE")
        self.assertIn("XREF_V", str(error))
        self.assertIn(SCHEMA, str(error))
        self.assertEqual(error.exit_code, 1)

    def test_an_ambiguous_lineage_transposes_nothing(self):
        source = self._source(None, lineage=("CUSTOMER", "CUSTOMER_ACTIVE"))
        found = discovery.discover_snapshot(source, SCHEMA)
        lineage = found.find("CUSTOMER_V").lineage
        self.assertIsNone(lineage.active_table)
        self.assertEqual(lineage.resolution, snapshot.RESOLUTION_UNRESOLVED)
        self.assertEqual(found.find("CUSTOMER_V").constraints, ())

    def test_a_type_mismatch_stops_the_transposition(self):
        source = DictSource(
            objects=[{"name": "CUSTOMER_V", "kind": "VIEW", "comment": None}],
            columns={"CUSTOMER_V": [_column("CUSTOMER_NO", "VARCHAR2(12)")],
                     "CUSTOMER": [_column("CUSTOMER_NO", "VARCHAR2(10)")]},
            constraints={
                "CUSTOMER": [
                    snapshot.Constraint(name="PK_CUSTOMER", kind="PK", columns=("CUSTOMER_NO",))
                ]
            },
            lineage={"CUSTOMER_V": ["CUSTOMER"]},
        )
        found = discovery.discover_snapshot(source, SCHEMA)
        self.assertEqual(found.find("CUSTOMER_V").constraints, ())


class ContainmentTests(DiscoveryTestCase):
    """``--conn`` outside the workspace is refused before the file is opened."""

    BAD_PATHS = (
        "/etc/conn.yaml",
        "C:/secrets/conn.yaml",
        "C:secrets.yaml",
        "\\\\server\\share\\conn.yaml",
        "//server/share/conn.yaml",
        "../conn.yaml",
        "metadata/../../conn.yaml",
        "",
    )

    def test_every_escaping_conn_path_is_refused_without_touching_the_source(self):
        for bad in self.BAD_PATHS:
            with self.subTest(conn=bad):
                source = ProbeSource()
                with self.assertRaises(errors.WorkspaceError) as raised:
                    discovery.run_discover(
                        _args(conn=bad),
                        source=source,
                        workspace_root=self.root,
                        log_path=self.root / "acpgen.log",
                    )
                self.assertTrue(raised.exception.code.startswith("WORKSPACE_"))
                self.assertEqual(raised.exception.exit_code, 1)
                self.assertFalse(source.touched, "the source was consulted")
                self.assertFalse((self.root / "metadata").exists())

    def test_a_contained_conn_path_reaches_the_source(self):
        source = ProbeSource()
        with self.assertRaises(AssertionError):
            discovery.run_discover(
                _args(conn="conn.yaml"),
                source=source,
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        self.assertTrue(source.touched)


class LivePathTests(DiscoveryTestCase):
    """The database path is task B-L1b; here it fails with one coded line."""

    def test_a_missing_conn_yaml_reports_the_expected_sentence(self):
        with self.assertRaises(errors.AcpgenError) as raised:
            discovery.run_discover(
                _args(),
                source=None,
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        error = raised.exception
        self.assertEqual(error.code, "DISCOVERY_CONN_MISSING")
        self.assertEqual(str(error), "conn.yaml is missing.")
        self.assertFalse((self.root / "metadata").exists())

    def test_the_cli_prints_one_error_line_for_a_missing_conn_yaml(self):
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["discover", "--conn", "conn.yaml", "--schema", SCHEMA])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue(), "Error: conn.yaml is missing.\n")
        self.assertFalse((self.root / "metadata").exists())

    def test_the_live_path_fails_with_one_coded_line(self):
        (self.root / "conn.yaml").write_text(
            "source:\n"
            '  dsn: "127.0.0.1:1521/FREEPDB1"\n'
            "  user: CDC_READER\n"
            "  password_env: ACPGEN_SOURCE_PASSWORD\n",
            encoding="utf-8",
        )
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["discover", "--conn", "conn.yaml", "--schema", SCHEMA])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        lines = err.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("Error: "))
        self.assertNotIn("Traceback", err.getvalue())
        self.assertFalse((self.root / "metadata").exists())

    def test_the_live_source_is_coded_and_never_raises_a_driver_traceback(self):
        source = discovery.LiveSource()
        with self.assertRaises(errors.AcpgenError) as raised:
            source.objects()
        self.assertIn(raised.exception.code, DEAD_CODES)
        self.assertEqual(raised.exception.exit_code, 1)

    def test_the_module_imports_without_the_db_extra(self):
        script = (
            "import sys, acpgen.discovery;"
            "print('oracledb' in sys.modules)"
        )
        result = subprocess.run(
            [sys.executable, "-B", "-c", script],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "False")


if __name__ == "__main__":
    unittest.main()
