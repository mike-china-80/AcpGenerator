"""The metadata snapshot of spec Part B sections 6 and 6.1 (task B-L1a).

Determinism (two writes byte-identical), the ordering that is part of the
format, the strict validation codes, and the shipped fixture: a committed
``CDC_VIEW.json`` that ``discover`` must reproduce byte for byte
(section 15.1, offline).
"""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from acpgen import errors, snapshot  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "metadata"
SNAPSHOT_KEYS = ("objects", "schema", "snapshot_version")
OBJECT_KEYS = (
    "columns",
    "comment",
    "constraints",
    "kind",
    "lineage",
    "name",
    "row_count",
    "unique_indexes",
)
COLUMN_KEYS = ("comment", "data_type", "name", "nullable", "position")
CONSTRAINT_KEYS = ("columns", "kind", "name", "ref_columns", "ref_schema", "ref_table")
LINEAGE_KEYS = ("active_table", "base_tables", "resolution")


def _column(name, data_type="VARCHAR2(10)", position=1, nullable=False):
    return snapshot.Column(
        name=name, data_type=data_type, nullable=nullable, position=position
    )


def _object(name, kind=snapshot.OBJECT_VIEW, columns=(), constraints=(), indexes=()):
    return snapshot.SnapshotObject(
        name=name,
        kind=kind,
        comment="synthetic",
        row_count=7,
        columns=tuple(columns),
        constraints=tuple(constraints),
        unique_indexes=tuple(indexes),
        lineage=snapshot.Lineage(
            active_table="BASE",
            base_tables=("BASE",),
            resolution=snapshot.RESOLUTION_LINEAGE,
        ),
    )


def _small_snapshot():
    """A snapshot whose parts are deliberately built out of their sorted order."""

    return snapshot.Snapshot(
        schema="CDC_VIEW",
        objects=(
            _object(
                "Z_VIEW",
                columns=(
                    _column("B_COL", position=2),
                    _column("A_COL", position=1),
                ),
                constraints=(
                    snapshot.Constraint(name="UK_Z", kind="UK", columns=("A_COL",)),
                    snapshot.Constraint(name="PK_Z", kind="PK", columns=("A_COL",)),
                ),
                indexes=(
                    snapshot.UniqueIndex(name="UX_Z_TWO", columns=("A_COL",)),
                    snapshot.UniqueIndex(name="UX_Z_ONE", columns=("A_COL",)),
                ),
            ),
            _object("A_TABLE", kind=snapshot.OBJECT_TABLE, columns=(_column("A_COL"),)),
        ),
    )


class SnapshotFormatTests(unittest.TestCase):
    def test_to_dict_uses_the_section_6_1_key_names(self):
        document = _small_snapshot().to_dict()
        self.assertEqual(tuple(sorted(document)), SNAPSHOT_KEYS)
        self.assertEqual(document["snapshot_version"], snapshot.SNAPSHOT_VERSION)
        self.assertEqual(document["schema"], "CDC_VIEW")
        for item in document["objects"]:
            self.assertEqual(tuple(sorted(item)), OBJECT_KEYS)
            for column in item["columns"]:
                self.assertEqual(tuple(sorted(column)), COLUMN_KEYS)
            for constraint in item["constraints"]:
                self.assertEqual(tuple(sorted(constraint)), CONSTRAINT_KEYS)
            self.assertEqual(tuple(sorted(item["lineage"])), LINEAGE_KEYS)

    def test_objects_are_sorted_by_kind_then_name(self):
        names = [(item.kind, item.name) for item in _small_snapshot().objects]
        self.assertEqual(names, [("TABLE", "A_TABLE"), ("VIEW", "Z_VIEW")])

    def test_columns_by_position_and_constraints_and_indexes_by_name(self):
        found = _small_snapshot().find("Z_VIEW")
        self.assertEqual([column.name for column in found.columns], ["A_COL", "B_COL"])
        self.assertEqual([item.name for item in found.constraints], ["PK_Z", "UK_Z"])
        self.assertEqual(
            [item.name for item in found.unique_indexes], ["UX_Z_ONE", "UX_Z_TWO"]
        )

    def test_to_json_bytes_is_ascii_indented_and_ends_with_one_newline(self):
        first = _small_snapshot().to_json_bytes()
        second = _small_snapshot().to_json_bytes()
        self.assertEqual(first, second)
        first.decode("ascii")
        self.assertTrue(first.endswith(b"\n"))
        self.assertFalse(first.endswith(b"\n\n"))
        self.assertIn(b'\n  "objects": [', first)

    def test_to_dict_and_from_dict_round_trip(self):
        original = _small_snapshot()
        restored = snapshot.Snapshot.from_dict(original.to_dict())
        self.assertEqual(restored.to_dict(), original.to_dict())
        self.assertEqual(restored.to_json_bytes(), original.to_json_bytes())


class SnapshotStorageTests(unittest.TestCase):
    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)

    def tearDown(self):
        self._directory.cleanup()

    def test_two_saves_are_byte_identical(self):
        first = _small_snapshot().save(self.root / "one.json")
        second = _small_snapshot().save(self.root / "two.json")
        self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_save_leaves_no_temporary_file_behind(self):
        target = self.root / "metadata" / "CDC_VIEW.json"
        _small_snapshot().save(target)
        _small_snapshot().save(target)
        self.assertEqual([path.name for path in target.parent.iterdir()], ["CDC_VIEW.json"])

    def test_save_then_load_returns_the_same_snapshot(self):
        target = self.root / "snapshot.json"
        original = _small_snapshot()
        original.save(target)
        restored = snapshot.Snapshot.load(target)
        self.assertEqual(restored.to_dict(), original.to_dict())


class SnapshotValidationTests(unittest.TestCase):
    def _code(self, mapping):
        with self.assertRaises(errors.AcpgenError) as raised:
            snapshot.Snapshot.from_dict(mapping)
        self.assertEqual(raised.exception.exit_code, 1)
        return raised.exception.code

    def _valid(self):
        return _small_snapshot().to_dict()

    def test_unknown_snapshot_version_is_refused(self):
        mapping = self._valid()
        mapping["snapshot_version"] = 99
        self.assertEqual(self._code(mapping), "SNAPSHOT_VERSION_UNKNOWN")

    def test_missing_snapshot_version_is_refused(self):
        mapping = self._valid()
        del mapping["snapshot_version"]
        self.assertEqual(self._code(mapping), "SNAPSHOT_VERSION_UNKNOWN")

    def test_missing_object_name_is_refused(self):
        mapping = self._valid()
        mapping["objects"][0]["name"] = ""
        self.assertEqual(self._code(mapping), "SNAPSHOT_OBJECT_NAME_MISSING")

    def test_duplicate_object_is_refused(self):
        mapping = self._valid()
        mapping["objects"].append(dict(mapping["objects"][0]))
        self.assertEqual(self._code(mapping), "SNAPSHOT_DUPLICATE_OBJECT")

    def test_object_kind_outside_view_and_table_is_refused(self):
        mapping = self._valid()
        mapping["objects"][0]["kind"] = "SYNONYM"
        self.assertEqual(self._code(mapping), "SNAPSHOT_OBJECT_KIND")

    def test_constraint_kind_outside_pk_uk_fk_is_refused(self):
        mapping = self._valid()
        mapping["objects"][1]["constraints"][0]["kind"] = "CHECK"
        self.assertEqual(self._code(mapping), "SNAPSHOT_CONSTRAINT_KIND")

    def test_malformed_document_is_refused(self):
        with self.assertRaises(errors.AcpgenError) as raised:
            snapshot.Snapshot.from_dict([])
        self.assertEqual(raised.exception.code, "SNAPSHOT_MALFORMED")

    def test_unreadable_path_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            with self.assertRaises(errors.AcpgenError) as raised:
                snapshot.Snapshot.load(path)
            self.assertEqual(raised.exception.code, "SNAPSHOT_UNREADABLE")


class ShippedFixtureTests(unittest.TestCase):
    """The committed snapshot is the golden file of section 15 criterion 1."""

    def setUp(self):
        self.path = FIXTURES / "CDC_VIEW.json"
        self.found = snapshot.Snapshot.load(self.path)

    def test_the_fixture_is_canonical_json(self):
        self.assertEqual(self.found.to_json_bytes(), self.path.read_bytes())

    def test_the_fixture_holds_the_three_objects_in_sorted_order(self):
        self.assertEqual(self.found.schema, "CDC_VIEW")
        self.assertEqual(
            [(item.kind, item.name) for item in self.found.objects],
            [("TABLE", "PRODUCT"), ("VIEW", "CUSTOMER_V"), ("VIEW", "ORDER_LINE_V")],
        )

    def test_the_active_table_keeps_its_transposed_primary_key(self):
        customer = self.found.find("CUSTOMER_V")
        self.assertEqual(customer.lineage.active_table, "CUSTOMER")
        self.assertEqual(
            sorted(customer.lineage.base_tables), ["CUSTOMER", "CUSTOMER_HIST"]
        )
        self.assertEqual(customer.lineage.resolution, snapshot.RESOLUTION_LINEAGE)
        kinds = [(item.name, item.kind) for item in customer.constraints]
        self.assertIn(("PK_CUSTOMER", "PK"), kinds)
        self.assertIn(("UK_CUSTOMER_EMAIL", "UK"), kinds)

    def test_the_history_table_constraints_are_not_transposed(self):
        customer = self.found.find("CUSTOMER_V")
        names = [item.name for item in customer.constraints]
        self.assertNotIn("PK_CUSTOMER_HIST", names)

    def test_the_order_line_view_carries_its_foreign_keys_and_unique_index(self):
        order_line = self.found.find("ORDER_LINE_V")
        foreign_keys = {
            item.name: (item.ref_table, item.columns)
            for item in order_line.constraints
            if item.kind == "FK"
        }
        self.assertEqual(
            sorted(foreign_keys),
            ["FK_ORDER_LINE_CUSTOMER", "FK_ORDER_LINE_PRODUCT"],
        )
        self.assertEqual(foreign_keys["FK_ORDER_LINE_CUSTOMER"], ("CUSTOMER", ("CUSTOMER_NO",)))
        self.assertEqual(foreign_keys["FK_ORDER_LINE_PRODUCT"], ("PRODUCT", ("PRODUCT_CODE",)))
        self.assertEqual(
            [(item.name, item.columns) for item in order_line.unique_indexes],
            [("UX_ORDER_LINE", ("ORDER_NO", "LINE_NO"))],
        )

    def test_the_table_object_uses_its_native_constraints(self):
        product = self.found.find("PRODUCT")
        self.assertEqual(product.kind, snapshot.OBJECT_TABLE)
        self.assertEqual(product.lineage.active_table, "PRODUCT")
        self.assertEqual(product.lineage.base_tables, ())
        self.assertEqual(product.lineage.resolution, snapshot.RESOLUTION_TABLE)
        self.assertEqual(
            [(item.name, item.columns) for item in product.constraints],
            [("PK_PRODUCT", ("PRODUCT_CODE",))],
        )

    def test_the_stale_row_count_is_absent_instead_of_invented(self):
        self.assertIsNone(self.found.find("PRODUCT").row_count)
        self.assertEqual(self.found.find("CUSTOMER_V").row_count, 1200)

    def test_the_cdc_technical_columns_are_present_where_useful(self):
        technical = ("CDC_TS", "CDC_OP", "CDC_SCN")
        for name in ("CUSTOMER_V", "ORDER_LINE_V", "PRODUCT"):
            with self.subTest(object=name):
                columns = self.found.find(name).column_names()
                for column in technical:
                    self.assertIn(column, columns)


if __name__ == "__main__":
    unittest.main()
