"""``select`` (task B-L1a): file mode, kind filter, statuses, refusal.

Section 7 and section 5.2, offline: a ``selection.yaml`` drives
``tables[].selected`` in ``acp_model.yaml`` while comments and ordering survive,
``--kind`` narrows the listing, the status words are exactly ``new``,
``already-modelled`` and ``changed``, an unknown row count prints ``-``, the empty
listing prints its sentence, and exactly one summary line comes last. Every
console block below is pinned byte for byte.

``--interactive`` without a terminal prints one ``Error: `` line, exits 1 and
reads zero bytes: the sentinel stdin of these tests raises if it is touched
(``BLK-TTY-INTERACTIVE`` records the human-driven gap).
"""

import argparse
import contextlib
import io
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

from acpgen import cli, errors, log, selection, snapshot, yaml_io  # noqa: E402

METADATA_FIXTURES = TESTS_DIR / "fixtures" / "metadata"
MODEL_FIXTURES = TESTS_DIR / "fixtures" / "models"
GOLDEN = METADATA_FIXTURES / "CDC_VIEW.json"
MODEL_FIXTURE = MODEL_FIXTURES / "acp_model.yaml"

HEADER = "name                        columns  rows      status\n"
PINNED_FILE_RUN = (
    HEADER
    + "PRODUCT                     6        -         new\n"
    + "CUSTOMER_V                  8        1200      new\n"
    + "ORDER_LINE_V                9        48321     new\n"
    + "3 object listed, 2 selected, 3 new, 0 changed.\n"
)
PINNED_KIND_TABLE = (
    HEADER
    + "PRODUCT                     6        -         new\n"
    + "1 object listed, 0 selected, 1 new, 0 changed.\n"
)
PINNED_KIND_VIEW = (
    HEADER
    + "CUSTOMER_V                  8        1200      new\n"
    + "ORDER_LINE_V                9        48321     new\n"
    + "2 object listed, 0 selected, 2 new, 0 changed.\n"
)
PINNED_EMPTY = "No object to select.\n0 object listed, 0 selected, 0 new, 0 changed.\n"
PINNED_MODELLED = (
    HEADER
    + "PRODUCT                     6        -         new\n"
    + "CUSTOMER_V                  8        1200      already-modelled\n"
    + "ORDER_LINE_V                9        48321     already-modelled\n"
    + "3 object listed, 1 selected, 1 new, 0 changed.\n"
)
PINNED_CHANGED = (
    HEADER
    + "PRODUCT                     6        -         new\n"
    + "CUSTOMER_V                  8        1200      changed\n"
    + "ORDER_LINE_V                9        48321     already-modelled\n"
    + "3 object listed, 1 selected, 1 new, 1 changed.\n"
)

ALL_V = 'include:\n  - CUSTOMER_V\n  - "ORDER_*"\nexclude:\n  - "*_HIST"\n'
CUSTOMER_ONLY = "include:\n  - CUSTOMER_V\nexclude: []\n"


def _select(file=None, kind="all", interactive=False):
    return argparse.Namespace(
        command="select", file=file, interactive=interactive, kind=kind, verbose=False
    )


class _SentinelStdin(io.StringIO):
    """A stdin that counts reads and raises if a command touches it."""

    def __init__(self, tty):
        super().__init__("SHOULD NOT BE READ")
        self._tty = tty
        self.reads = 0

    def isatty(self):
        return self._tty

    def read(self, *args, **kwargs):
        self.reads += 1
        raise AssertionError("stdin must not be read")

    def readline(self, *args, **kwargs):
        self.reads += 1
        raise AssertionError("stdin must not be read")


class SelectionTestCase(unittest.TestCase):
    """A temporary workspace holding the committed snapshot, and a clean logger."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(GOLDEN, self.root / "metadata" / "CDC_VIEW.json")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_select(self, args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = selection.run_select(
                args, workspace_root=self.root, log_path=self.root / "acpgen.log"
            )
        return code, out.getvalue()

    def run_cli(self, argv):
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(argv)
        return code, out.getvalue(), err.getvalue()

    def model_document(self):
        return yaml_io.load(self.root / "acp_model.yaml")


class FileSelectionTests(SelectionTestCase):
    def test_the_file_run_prints_the_pinned_block(self):
        self.write("selection.yaml", ALL_V)
        code, out = self.run_select(_select("selection.yaml"))
        self.assertEqual(code, 0)
        self.assertEqual(out, PINNED_FILE_RUN)

    def test_the_file_run_persists_tables_in_snapshot_order(self):
        self.write("selection.yaml", ALL_V)
        self.run_select(_select("selection.yaml"))
        document = self.model_document()
        self.assertEqual(document["source"]["schema"], "CDC_VIEW")
        self.assertEqual(
            [entry["name"] for entry in document["tables"]],
            ["CUSTOMER_V", "ORDER_LINE_V"],
        )
        self.assertEqual(
            [entry["selected"] for entry in document["tables"]], [True, True]
        )
        self.assertEqual(
            [entry["origin"] for entry in document["tables"]], ["suggested", "suggested"]
        )

    def test_a_second_run_updates_selected_without_reordering(self):
        self.write("selection.yaml", ALL_V)
        self.run_select(_select("selection.yaml"))
        self.write("selection.yaml", CUSTOMER_ONLY)
        _, out = self.run_select(_select("selection.yaml"))
        self.assertEqual(out, PINNED_MODELLED)
        document = self.model_document()
        self.assertEqual(
            [entry["name"] for entry in document["tables"]],
            ["CUSTOMER_V", "ORDER_LINE_V"],
        )
        self.assertEqual(
            [entry["selected"] for entry in document["tables"]], [True, False]
        )

    def test_exclude_wins_over_include(self):
        self.write("selection.yaml", 'include:\n  - "*_V"\nexclude:\n  - CUSTOMER_V\n')
        _, out = self.run_select(_select("selection.yaml"))
        self.assertIn("3 object listed, 1 selected, 3 new, 0 changed.", out)
        document = self.model_document()
        self.assertEqual([entry["name"] for entry in document["tables"]], ["ORDER_LINE_V"])

    def test_an_unknown_row_count_prints_a_dash(self):
        self.write("selection.yaml", ALL_V)
        _, out = self.run_select(_select("selection.yaml"))
        product = [line for line in out.splitlines() if line.startswith("PRODUCT")]
        self.assertEqual(product, ["PRODUCT                     6        -         new"])

    def test_a_report_only_run_writes_no_model(self):
        self.run_select(_select(None, kind="all"))
        self.assertFalse((self.root / "acp_model.yaml").exists())


class KindFilterTests(SelectionTestCase):
    def test_kind_table_lists_tables_only(self):
        _, out = self.run_select(_select(None, kind="table"))
        self.assertEqual(out, PINNED_KIND_TABLE)

    def test_kind_view_lists_views_only(self):
        _, out = self.run_select(_select(None, kind="view"))
        self.assertEqual(out, PINNED_KIND_VIEW)

    def test_an_empty_listing_prints_the_sentence(self):
        found = snapshot.Snapshot(
            schema="OTHER",
            objects=(
                snapshot.SnapshotObject(
                    name="ONLY_V",
                    kind=snapshot.OBJECT_VIEW,
                    columns=(snapshot.Column(name="A", data_type="NUMBER"),),
                ),
            ),
        )
        (self.root / "metadata" / "OTHER.json").write_bytes(found.to_json_bytes())
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        code, out = self.run_select(_select(None, kind="table"))
        self.assertEqual(code, 0)
        self.assertEqual(out, PINNED_EMPTY)


class StatusTests(SelectionTestCase):
    def test_a_modelled_object_is_already_modelled(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        self.write("selection.yaml", CUSTOMER_ONLY)
        _, out = self.run_select(_select("selection.yaml"))
        self.assertEqual(out, PINNED_MODELLED)

    def test_a_referenced_column_missing_from_the_snapshot_is_changed(self):
        text = MODEL_FIXTURE.read_text(encoding="utf-8")
        self.write("acp_model.yaml", text.replace("BIRTH_DATE", "BIRTH_PLACE"))
        self.write("selection.yaml", CUSTOMER_ONLY)
        _, out = self.run_select(_select("selection.yaml"))
        self.assertEqual(out, PINNED_CHANGED)

    def test_an_object_without_a_model_entry_is_new(self):
        found = snapshot.Snapshot.load(self.root / "metadata" / "CDC_VIEW.json")
        entry = {"name": "CUSTOMER_V", "selected": True, "hubs": [], "links": [], "satellites": []}
        for item in found.objects:
            expected = selection.STATUS_NEW if item.name != "CUSTOMER_V" else selection.STATUS_MODELLED
            with self.subTest(object=item.name):
                self.assertEqual(
                    selection.status_of(entry if item.name == "CUSTOMER_V" else None, item),
                    expected,
                )


class PreservationTests(SelectionTestCase):
    def test_comments_and_order_survive_a_selection_write(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        self.write("selection.yaml", CUSTOMER_ONLY)
        self.run_select(_select("selection.yaml"))
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.assertIn("# The order-line view comes first on purpose", text)
        self.assertIn("# Standard satellite: insert-only, no physical END_DTS.", text)
        self.assertIn("# acp_model.yaml - synthetic example model", text)
        self.assertLess(
            text.index("- name: ORDER_LINE_V"), text.index("- name: CUSTOMER_V")
        )
        document = self.model_document()
        self.assertEqual(
            [entry["name"] for entry in document["tables"]],
            ["ORDER_LINE_V", "CUSTOMER_V"],
        )
        self.assertEqual(
            [entry["selected"] for entry in document["tables"]], [False, True]
        )
        self.assertEqual(
            [entry["origin"] for entry in document["tables"]], ["user", "user"]
        )

    def test_a_satellite_comment_between_entries_keeps_its_place(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        self.write("selection.yaml", CUSTOMER_ONLY)
        self.run_select(_select("selection.yaml"))
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.assertLess(text.index("- name: SAT_CUSTOMER_CDC"), text.index("- name: RTS_CUSTOMER"))
        self.assertIn("type: multi_active", text)
        self.assertIn("subsequence: [LINE_NO]", text)


class InteractiveTests(SelectionTestCase):
    def test_without_a_terminal_one_error_line_and_zero_bytes_read(self):
        sentinel = _SentinelStdin(tty=False)
        original = sys.stdin
        sys.stdin = sentinel
        try:
            code, out, err = self.run_cli(["select", "--interactive"])
        finally:
            sys.stdin = original
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err,
            "Error: this command needs a terminal; run it without --interactive\n",
        )
        self.assertEqual(sentinel.reads, 0)
        self.assertFalse((self.root / "acp_model.yaml").exists())

    def test_the_interactive_menu_is_not_implemented_yet(self):
        sentinel = _SentinelStdin(tty=True)
        original = sys.stdin
        sys.stdin = sentinel
        try:
            code, out, err = self.run_cli(["select", "--interactive"])
        finally:
            sys.stdin = original
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err,
            "Error: the interactive selector is not implemented in this build\n",
        )
        self.assertEqual(sentinel.reads, 0)

    def test_the_refusal_code_is_coded(self):
        with self.assertRaises(errors.InteractiveError) as raised:
            selection.run_select(
                _select(None, interactive=True),
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        self.assertEqual(raised.exception.exit_code, 1)
        self.assertIn(raised.exception.code, ("INTERACTIVE_TTY_REQUIRED", "SELECTION_INTERACTIVE_UNAVAILABLE"))


class GuardTests(SelectionTestCase):
    def _code(self, args):
        with self.assertRaises(errors.AcpgenError) as raised:
            self.run_select(args)
        return raised.exception

    def test_a_missing_selection_file_is_reported_by_the_cli(self):
        code, out, err = self.run_cli(["select", "--file", "selection.yaml"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err, "Error: selection.yaml is missing.\n")

    def test_an_unknown_selection_key_is_refused(self):
        self.write("selection.yaml", "include:\n  - CUSTOMER_V\nonly_new: true\n")
        error = self._code(_select("selection.yaml"))
        self.assertEqual(error.code, "SELECTION_UNKNOWN_KEY")

    def test_a_pattern_that_is_not_a_list_is_refused(self):
        self.write("selection.yaml", "include: CUSTOMER_V\n")
        error = self._code(_select("selection.yaml"))
        self.assertEqual(error.code, "SELECTION_PATTERN_INVALID")

    def test_a_missing_snapshot_is_refused(self):
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        error = self._code(_select(None))
        self.assertEqual(error.code, "SELECTION_SNAPSHOT_MISSING")
        self.assertIn("acpgen discover", str(error))

    def test_two_snapshots_without_a_named_schema_are_ambiguous(self):
        found = snapshot.Snapshot(
            schema="OTHER",
            objects=(
                snapshot.SnapshotObject(
                    name="ONLY_V",
                    kind=snapshot.OBJECT_VIEW,
                    columns=(snapshot.Column(name="A", data_type="NUMBER"),),
                ),
            ),
        )
        (self.root / "metadata" / "OTHER.json").write_bytes(found.to_json_bytes())
        error = self._code(_select(None))
        self.assertEqual(error.code, "SELECTION_SNAPSHOT_AMBIGUOUS")

    def test_the_model_schema_names_the_snapshot(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        error = self._code(_select(None))
        self.assertEqual(error.code, "SELECTION_SNAPSHOT_MISSING")
        self.assertIn("metadata/CDC_VIEW.json", str(error))

    def test_a_selection_file_outside_the_workspace_is_refused_before_opening(self):
        error = self._code(_select("../selection.yaml"))
        self.assertTrue(error.code.startswith("WORKSPACE_"))
        self.assertEqual(error.exit_code, 1)


if __name__ == "__main__":
    unittest.main()
