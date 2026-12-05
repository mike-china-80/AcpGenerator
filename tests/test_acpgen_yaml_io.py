"""``acpgen.yaml_io``: ruamel round-trip, one boundary, caps (task B-L1a).

The committed ``tests/fixtures/models/acp_model.yaml`` is the reference document:
it carries comments, flow-style mappings, quoted scalars and a non-alphabetical
table order, and a load/dump cycle must reproduce it byte for byte. The guard
tests cover the duplicate-key refusal and the size and depth caps, and an AST scan
proves that ``yaml_io`` is the only module of the package that imports ``ruamel``
(plan section 4).
"""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.staticscan as staticscan  # noqa: E402

from acpgen import errors, model, yaml_io  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "models"
MODEL_FIXTURE = FIXTURES / "acp_model.yaml"
ACP_ROOT = REPO_ROOT / "acpgen"


class RoundTripTests(unittest.TestCase):
    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)

    def tearDown(self):
        self._directory.cleanup()

    def test_the_fixture_document_round_trips_byte_for_byte(self):
        self.assertEqual(yaml_io.to_bytes(yaml_io.load(MODEL_FIXTURE)), MODEL_FIXTURE.read_bytes())

    def test_dump_preserves_comments_and_order_on_disk(self):
        target = self.root / "acp_model.yaml"
        yaml_io.dump(yaml_io.load(MODEL_FIXTURE), target)
        written = target.read_bytes()
        self.assertEqual(written, MODEL_FIXTURE.read_bytes())
        text = written.decode("utf-8")
        self.assertIn("# The order-line view comes first on purpose", text)
        self.assertEqual(text.index("ORDER_LINE_V"), text.index("ORDER_LINE_V"))
        self.assertLess(text.index("- name: ORDER_LINE_V"), text.index("- name: CUSTOMER_V"))

    def test_editing_one_value_keeps_every_comment(self):
        document = yaml_io.load(MODEL_FIXTURE)
        document["tables"][0]["selected"] = False
        written = yaml_io.to_bytes(document).decode("utf-8")
        self.assertEqual(written.count("#"), MODEL_FIXTURE.read_text(encoding="utf-8").count("#"))
        self.assertIn("selected: false", written)
        self.assertIn("# Standard satellite: insert-only, no physical END_DTS.", written)

    def test_to_bytes_is_deterministic(self):
        first = yaml_io.to_bytes(yaml_io.load(MODEL_FIXTURE))
        second = yaml_io.to_bytes(yaml_io.load(MODEL_FIXTURE))
        self.assertEqual(first, second)

    def test_dump_is_atomic_and_leaves_no_temporary_file(self):
        target = self.root / "model.yaml"
        yaml_io.dump({"version": 1}, target)
        yaml_io.dump({"version": 2}, target)
        self.assertEqual([path.name for path in self.root.iterdir()], ["model.yaml"])


class GuardTests(unittest.TestCase):
    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)

    def tearDown(self):
        self._directory.cleanup()

    def _write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def _code(self, path):
        with self.assertRaises(errors.AcpgenError) as raised:
            yaml_io.load(path)
        self.assertEqual(raised.exception.exit_code, 1)
        return raised.exception.code

    def test_duplicate_key_is_refused(self):
        path = self._write("dup.yaml", "version: 1\nversion: 2\n")
        self.assertEqual(self._code(path), "YAML_DUPLICATE_KEY")

    def test_size_cap_is_refused_before_parsing(self):
        padding = "# padding\n" * (yaml_io.MAX_BYTES // 9)
        path = self._write("large.yaml", "version: 1\n" + padding)
        self.assertGreater(path.stat().st_size, yaml_io.MAX_BYTES)
        self.assertEqual(self._code(path), "YAML_TOO_LARGE")

    def test_depth_cap_is_refused(self):
        depth = yaml_io.MAX_DEPTH + 5
        lines = ["  " * level + f"level{level}:" for level in range(depth)]
        lines.append("  " * depth + "leaf: 1")
        path = self._write("deep.yaml", "\n".join(lines) + "\n")
        self.assertTrue(path.stat().st_size <= yaml_io.MAX_BYTES)
        self.assertEqual(self._code(path), "YAML_TOO_DEEP")

    def test_parse_error_is_reported_as_one_line(self):
        path = self._write("broken.yaml", "version: [1\n")
        self.assertEqual(self._code(path), "YAML_PARSE_ERROR")

    def test_empty_document_is_refused(self):
        path = self._write("empty.yaml", "\n")
        self.assertEqual(self._code(path), "YAML_EMPTY")

    def test_a_sequence_document_is_refused(self):
        path = self._write("list.yaml", "- one\n- two\n")
        self.assertEqual(self._code(path), "YAML_NOT_A_MAPPING")

    def test_missing_file_is_refused(self):
        self.assertEqual(self._code(self.root / "absent.yaml"), "YAML_UNREADABLE")


class BoundaryTests(unittest.TestCase):
    def test_only_yaml_io_imports_ruamel(self):
        found = staticscan.modules_importing(ACP_ROOT, ("ruamel",))
        self.assertEqual(found, {"yaml_io.py"})

    def test_the_caps_are_documented_constants(self):
        self.assertEqual(yaml_io.MAX_BYTES, 1024 * 1024)
        self.assertEqual(yaml_io.MAX_DEPTH, 32)

class ModelRoundTripTests(unittest.TestCase):
    """``acpgen.model`` reads and writes this document; structure is checked here."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self.model = model.load_model(MODEL_FIXTURE)

    def tearDown(self):
        self._directory.cleanup()

    def test_the_fixture_loads_with_the_section_8_structure(self):
        self.assertEqual(self.model.version, model.MODEL_VERSION)
        self.assertEqual(self.model.source.schema, "CDC_VIEW")
        self.assertEqual(self.model.target.rdv_schema, "RDV")
        self.assertEqual(self.model.table_names(), ["ORDER_LINE_V", "CUSTOMER_V"])
        self.assertEqual(
            [satellite.type for satellite in self.model.get_table("ORDER_LINE_V").satellites],
            [model.SATELLITE_MULTI_ACTIVE, model.SATELLITE_EFFECTIVITY],
        )
        self.assertEqual(self.model.pits[0].snapshot, "daily")
        self.assertEqual(self.model.bridges, [])

    def test_save_then_load_returns_the_same_model(self):
        target = self.root / "acp_model.yaml"
        model.save_model(self.model, target)
        again = model.load_model(target)
        self.assertEqual(again.to_mapping(), self.model.to_mapping())

    def test_model_bytes_and_sha256_are_deterministic(self):
        first = model.model_bytes(self.model)
        self.assertEqual(first, model.model_bytes(self.model))
        self.assertEqual(model.model_sha256(self.model), model.model_sha256(self.model))
        self.assertEqual(len(model.model_sha256(self.model)), 64)
        self.assertTrue(first.endswith(b"\n"))

    def test_get_table_refuses_an_unknown_name(self):
        with self.assertRaises(errors.AcpgenError) as raised:
            model.get_table(self.model, "ABSENT_V")
        self.assertEqual(raised.exception.code, "MODEL_TABLE_MISSING")

    def _code(self, mapping):
        with self.assertRaises(errors.AcpgenError) as raised:
            model.Model.from_mapping(mapping)
        self.assertEqual(raised.exception.exit_code, 1)
        return raised.exception.code

    def test_unknown_satellite_type_is_refused(self):
        mapping = self.model.to_mapping()
        mapping["tables"][0]["satellites"][0]["type"] = "bitemporal"
        self.assertEqual(self._code(mapping), "MODEL_SATELLITE_TYPE")

    def test_satellite_parent_naming_no_hub_or_link_is_refused(self):
        mapping = self.model.to_mapping()
        mapping["tables"][1]["satellites"][0]["parent"] = "HUB_ABSENT"
        self.assertEqual(self._code(mapping), "MODEL_SATELLITE_PARENT")

    def test_satellite_without_a_parent_is_refused(self):
        mapping = self.model.to_mapping()
        del mapping["tables"][1]["satellites"][0]["parent"]
        self.assertEqual(self._code(mapping), "MODEL_SATELLITE_PARENT")

    def test_duplicate_table_name_is_refused(self):
        mapping = self.model.to_mapping()
        mapping["tables"].append(dict(mapping["tables"][1]))
        self.assertEqual(self._code(mapping), "MODEL_DUPLICATE_TABLE")

    def test_duplicate_satellite_name_is_refused(self):
        mapping = self.model.to_mapping()
        mapping["tables"][1]["satellites"].append(dict(mapping["tables"][1]["satellites"][0]))
        self.assertEqual(self._code(mapping), "MODEL_DUPLICATE_OBJECT")

    def test_unknown_origin_is_refused(self):
        mapping = self.model.to_mapping()
        mapping["tables"][0]["origin"] = "imported"
        self.assertEqual(self._code(mapping), "MODEL_ORIGIN")

    def test_unknown_version_is_refused(self):
        mapping = self.model.to_mapping()
        mapping["version"] = 2
        self.assertEqual(self._code(mapping), "MODEL_VERSION_UNKNOWN")

    def test_a_sparse_document_still_loads_on_defaults(self):
        sparse = model.Model.from_mapping({"version": 1})
        self.assertEqual(sparse.source.schema, "")
        self.assertEqual(sparse.conventions.hash_algorithm, "SHA256")
        self.assertEqual(sparse.conventions.prefixes["hub"], "HUB_")
        self.assertEqual(sparse.cdc.change_ts_column, "CDC_TS")
        self.assertEqual(sparse.tables, [])
        self.assertEqual(sparse.pits, [])
        self.assertEqual(sparse.bridges, [])


if __name__ == "__main__":
    unittest.main()
