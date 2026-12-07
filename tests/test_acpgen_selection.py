"""``select``: file mode, kind filter, statuses, the console prompt, refusal.

Section 7 and section 5.2, offline: a ``selection.yaml`` drives
``tables[].selected`` in ``acp_model.yaml`` while comments and ordering survive,
``--kind`` narrows the listing, the status words are exactly ``new``,
``already-modelled`` and ``changed``, an unknown row count prints ``-``, the empty
listing prints its sentence, and exactly one summary line comes last. Every
console block below is pinned byte for byte.

The console prompt of section 7, ``R-A-11``, is asserted **in-process**, never on
a real terminal: the seam is a handle-level ``isatty`` on the stdin sentinel of
these tests plus the injected ``answers`` key stream, the shape
``tests/test_acpgen_suggest.py`` uses for its menu. With a terminal the prompt
states its own seven keys, prints the four columns under the header row of
``R-A-11`` as that literal, keeps every line inside 80 display columns, persists
a multi-select into ``tables[].selected`` and resumes from the previous answer;
without one it prints a single ``Error: `` line, exits 1 and reads **zero**
bytes. ``BLK-TTY-INTERACTIVE`` / ``NT-TTY-SELECT`` record the proof that is still
missing: a driven real terminal.
"""

import argparse
import contextlib
import io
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

from acpgen import (  # noqa: E402
    cli,
    errors,
    log,
    presentation,
    selection,
    snapshot,
    yaml_io,
)

METADATA_FIXTURES = TESTS_DIR / "fixtures" / "metadata"
MODEL_FIXTURES = TESTS_DIR / "fixtures" / "models"
GOLDEN = METADATA_FIXTURES / "CDC_VIEW.json"
MODEL_FIXTURE = MODEL_FIXTURES / "acp_model.yaml"
AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"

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

# The console prompt of section 7: one frame is the pattern line, the counter,
# the four declared columns, the selection band and the key footer. A frame is
# redrawn by appending, never repainted in place, because section 5.2 item 5
# forbids the escape byte that a repaint would cost.
TABLE_NEW_ROWS = (
    "PRODUCT                     6        -         new\n"
    "CUSTOMER_V                  8        1200      new\n"
    "ORDER_LINE_V                9        48321     new\n"
)
PROMPT_FOOTER = (
    "keys: text narrows, Backspace deletes, Up and Down move\n"
    "Tab selects or deselects the row under the cursor\n"
    "Enter writes acp_model.yaml, Esc cancels.\n"
)
PROMPT_EMPTY_BAND = "selected (0): none\n"
PROMPT_FIRST_FRAME = (
    "pattern:\n"
    + "3 of 3 rows match; row 1 is PRODUCT.\n"
    + "\n"
    + HEADER
    + TABLE_NEW_ROWS
    + "\n"
    + PROMPT_EMPTY_BAND
    + PROMPT_FOOTER
)
PINNED_PROMPT_ENTER = (
    PROMPT_FIRST_FRAME + "3 object listed, 0 selected, 3 new, 0 changed.\n"
)

# Part B section 7 as the key-set test reads it: the heading that opens the
# block, the header of its key table, and the backticked key tokens.
SECTION_7_HEADING = "## 7. Table selection"
KEY_MAP_HEADER = ("key", "effect in the prompt")
KEY_TOKEN_RE = re.compile(r"`([^`]+)`")


def _select(file=None, kind="all", interactive=False):
    return argparse.Namespace(
        command="select", file=file, interactive=interactive, kind=kind, verbose=False
    )


def _authority_text():
    """Return the release authority as text."""

    return AUTHORITY.read_text(encoding="utf-8")


def _split_row(line):
    """Return the cells of one markdown table row."""

    text = line.strip().strip("|")
    return [cell.strip() for cell in text.split("|")]


def _section(text, startswith):
    """Return the section opened by the heading that starts with ``startswith``."""

    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.startswith(startswith):
            start = index
            break
    if start is None:
        raise AssertionError(f"no heading starts with {startswith!r}")
    level = len(lines[start]) - len(lines[start].lstrip("#"))
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if not lines[index].startswith("#"):
            continue
        if len(lines[index]) - len(lines[index].lstrip("#")) <= level:
            end = index
            break
    return "\n".join(lines[start:end])


def _table_rows(text, header):
    """Return the body rows of the first table of ``text`` whose header matches."""

    lines = text.splitlines()
    wanted = [cell.lower() for cell in header]
    for index, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        if [cell.lower() for cell in _split_row(line)] != wanted:
            continue
        body = []
        for follow in lines[index + 1:]:
            if not follow.strip().startswith("|"):
                break
            cells = _split_row(follow)
            if cells and set("".join(cells)) <= set("-: "):
                continue
            body.append(cells)
        return body
    return []


def key_map_keys(text):
    """Return the key set the ``R-A-11`` map of Part B section 7 freezes."""

    rows = _table_rows(_section(text, SECTION_7_HEADING), KEY_MAP_HEADER)
    if not rows:
        raise AssertionError("the key map of section 7 must be found")
    keys = set()
    for row in rows:
        keys.update(KEY_TOKEN_RE.findall(row[0]))
    return keys


# One byte sequence per frozen key, as a terminal delivers it. ``text`` is any
# printable character, so its sequence is the character itself; the two arrows
# are the only sequences longer than one byte.
_SEQUENCE_OF = {
    presentation.KEY_TEXT: "O",
    presentation.KEY_BACKSPACE: "\x7f",
    presentation.KEY_UP: "\x1b[A",
    presentation.KEY_DOWN: "\x1b[B",
    presentation.KEY_TAB: "\t",
    presentation.KEY_ENTER: "\r",
    presentation.KEY_ESC: "\x1b",
}


def listing_rows(frame):
    """Return the body rows of the block that follows the pinned header row."""

    lines = frame.splitlines()
    body = []
    for index, line in enumerate(lines):
        if line != HEADER.rstrip():
            continue
        for follow in lines[index + 1:]:
            if not follow.strip():
                break
            body.append(follow)
        break
    return body


def status_words_of(frame):
    """Return the ``status`` cell of every row of one frame's listing block."""

    offset = sum(selection.WIDTHS[:3]) + 2 * 3
    return [row[offset:].strip() for row in listing_rows(frame)]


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


class _TypingStdin(io.StringIO):
    """A stdin that is a terminal and answers with the given keystrokes."""

    def __init__(self, keystrokes, tty=True):
        super().__init__(keystrokes)
        self._tty = tty
        self.reads = 0

    def isatty(self):
        return self._tty

    def read(self, *args, **kwargs):
        self.reads += 1
        return super().read(*args, **kwargs)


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

    def run_select(self, args, answers=None, stdin=None):
        """Run ``run_select`` with the given key stream and stdin handle.

        ``answers`` and ``stdin`` are the two seams of the console prompt: the
        injected key stream and the handle whose ``isatty`` the TTY gate reads.
        """

        sentinel = stdin if stdin is not None else _SentinelStdin(tty=answers is not None)
        original = sys.stdin
        sys.stdin = sentinel
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = selection.run_select(
                    args,
                    workspace_root=self.root,
                    log_path=self.root / "acpgen.log",
                    answers=answers,
                )
        finally:
            sys.stdin = original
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
    """The console prompt of section 7, driven in-process (plan task ``T6``)."""

    def setUp(self):
        super().setUp()
        self.sentinel = _SentinelStdin(tty=True)

    def drive(self, answers, file=None, kind="all"):
        """Run ``select --interactive`` with ``answers`` as its key stream."""

        code, out = self.run_select(
            _select(file, kind=kind, interactive=True),
            answers=iter(answers),
            stdin=self.sentinel,
        )
        return code, out

    def mutated_model(self):
        """Write a model whose third status word is reachable: ``changed``."""

        text = MODEL_FIXTURE.read_text(encoding="utf-8")
        self.write("acp_model.yaml", text.replace("BIRTH_DATE", "BIRTH_PLACE"))
        return self.root / "acp_model.yaml"

    def assert_within_budget(self, out):
        """Every console line of one run fits the 80 display columns of item 8."""

        self.assertEqual(presentation.MAX_LINE, 80)
        for line in out.splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), 80)
                self.assertTrue(line.isascii())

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
        self.assertIn("terminal", err)
        self.assertIn("run it without --interactive", err)
        self.assertEqual(sentinel.reads, 0)
        self.assertFalse((self.root / "acp_model.yaml").exists())

    def test_the_refusal_is_the_coded_tty_error_of_item_16(self):
        with self.assertRaises(errors.InteractiveError) as raised:
            selection.run_select(
                _select(None, interactive=True),
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        self.assertEqual(raised.exception.code, "INTERACTIVE_TTY_REQUIRED")
        self.assertEqual(raised.exception.exit_code, 1)

    def test_a_terminal_run_prints_the_pinned_frame(self):
        code, out = self.drive(["\r"])
        self.assertEqual(code, 0)
        self.assertEqual(out, PINNED_PROMPT_ENTER)
        self.assertEqual(self.sentinel.reads, 0)
        self.assert_within_budget(out)

    def test_the_terminal_handle_supplies_the_keys_when_no_answers_are_injected(self):
        handle = _TypingStdin("\x1b[B\t\r")
        code, out = self.run_select(_select(None, interactive=True), stdin=handle)
        self.assertEqual(code, 0)
        self.assertEqual(handle.reads, 5)
        self.assertIn("selected (1): CUSTOMER_V", out)
        self.assertEqual(
            [entry["name"] for entry in self.model_document()["tables"]],
            ["CUSTOMER_V"],
        )
        self.assert_within_budget(out)

    def test_the_prompt_states_its_own_keys(self):
        _, out = self.drive(["\r"])
        for key in presentation.PROMPT_KEYS:
            with self.subTest(key=key):
                self.assertIn(key, out)
        self.assertEqual(out.count(selection.EMPTY_LISTING), 0)

    def test_the_four_columns_and_the_three_status_words_are_printed(self):
        self.mutated_model()
        code, out = self.drive(["\x1b"])
        self.assertEqual(code, 0)
        frame = out.split("No selection written.")[0]
        self.assertEqual(
            listing_rows(frame),
            [
                "PRODUCT                     6        -         new",
                "CUSTOMER_V                  8        1200      changed",
                "ORDER_LINE_V                9        48321     already-modelled",
            ],
        )
        self.assertEqual(
            status_words_of(frame), ["new", "changed", "already-modelled"]
        )
        self.assertEqual(
            {
                selection.STATUS_NEW,
                selection.STATUS_MODELLED,
                selection.STATUS_CHANGED,
            },
            {"new", "already-modelled", "changed"},
        )
        self.assert_within_budget(out)

    def test_multi_select_persists_into_tables_selected(self):
        code, out = self.drive(["\t", "\x1b[B", "\x1b[B", "\t", "\r"])
        self.assertEqual(code, 0)
        self.assertIn("selected (2): PRODUCT, ORDER_LINE_V", out)
        document = self.model_document()
        self.assertEqual(
            [entry["name"] for entry in document["tables"]],
            ["PRODUCT", "ORDER_LINE_V"],
        )
        self.assertEqual(
            [entry["selected"] for entry in document["tables"]], [True, True]
        )
        self.assertEqual(
            [entry["origin"] for entry in document["tables"]],
            ["suggested", "suggested"],
        )

    def test_a_second_tab_deselects_the_row_under_the_cursor(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        code, out = self.drive(["\x1b[B", "\t", "\r"])
        self.assertEqual(code, 0)
        self.assertIn("selected (1): ORDER_LINE_V", out)
        document = self.model_document()
        self.assertEqual(
            [entry["name"] for entry in document["tables"]],
            ["ORDER_LINE_V", "CUSTOMER_V"],
        )
        self.assertEqual(
            [entry["selected"] for entry in document["tables"]], [True, False]
        )

    def test_the_prompt_is_resumable_through_answers(self):
        code, first = self.drive(["\t", "\r"])
        self.assertEqual(code, 0)
        self.assertEqual(
            [entry["name"] for entry in self.model_document()["tables"]], ["PRODUCT"]
        )
        self.sentinel = _SentinelStdin(tty=True)
        code, second = self.drive(["\x1b[B", "\t", "\r"])
        self.assertEqual(code, 0)
        self.assertIn("selected (1): PRODUCT", second)
        self.assertIn("selected (2): PRODUCT, CUSTOMER_V", second)
        self.assertEqual(
            [entry["name"] for entry in self.model_document()["tables"]],
            ["PRODUCT", "CUSTOMER_V"],
        )
        self.assertEqual(
            [entry["selected"] for entry in self.model_document()["tables"]],
            [True, True],
        )
        self.assertEqual(first.count("selected (0): none"), 1)

    def test_the_selection_band_counts_only_the_listed_rows(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        code, out = self.drive(["\x1b"], kind="view")
        self.assertEqual(code, 0)
        self.assertEqual(
            listing_rows(out),
            [
                "CUSTOMER_V                  8        1200      already-modelled",
                "ORDER_LINE_V                9        48321     already-modelled",
            ],
        )
        self.assertIn("selected (2): CUSTOMER_V, ORDER_LINE_V", out)
        self.assertNotIn("PRODUCT", out)

    def test_the_file_pre_selects_and_the_console_adjusts(self):
        self.write("selection.yaml", CUSTOMER_ONLY)
        code, out = self.drive(["\t", "\r"], file="selection.yaml")
        self.assertEqual(code, 0)
        self.assertIn("selected (1): CUSTOMER_V", out)
        self.assertIn("selected (2): PRODUCT, CUSTOMER_V", out)
        document = self.model_document()
        self.assertEqual(
            [entry["name"] for entry in document["tables"]],
            ["PRODUCT", "CUSTOMER_V"],
        )
        self.assertEqual(
            [entry["selected"] for entry in document["tables"]], [True, True]
        )

    def test_esc_writes_nothing_not_even_the_file_pre_selection(self):
        self.write("selection.yaml", CUSTOMER_ONLY)
        code, out = self.drive(["\t", "\x1b"], file="selection.yaml")
        self.assertEqual(code, 0)
        self.assertIn(selection.NOT_WRITTEN, out)
        self.assertFalse((self.root / "acp_model.yaml").exists())
        self.assertEqual(
            out.rstrip().splitlines()[-1],
            "3 object listed, 0 selected, 3 new, 0 changed.",
        )

    def test_a_model_on_disk_is_byte_identical_after_esc(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        before = (self.root / "acp_model.yaml").read_bytes()
        code, out = self.drive(["\t", "\t", "\x1b"])
        self.assertEqual(code, 0)
        self.assertIn(selection.NOT_WRITTEN, out)
        self.assertEqual((self.root / "acp_model.yaml").read_bytes(), before)

    def test_the_end_of_the_key_stream_cancels_like_esc(self):
        code, out = self.drive([])
        self.assertEqual(code, 0)
        self.assertIn(selection.NOT_WRITTEN, out)
        self.assertFalse((self.root / "acp_model.yaml").exists())

    def test_an_empty_filter_prints_its_own_sentence_not_a_zero_row_table(self):
        code, out = self.drive(["Z", "Z", "\x1b"])
        self.assertEqual(code, 0)
        self.assertEqual(out.count(selection.EMPTY_FILTER), 2)
        self.assertEqual(out.count(HEADER), 1)
        self.assertEqual(out.count(selection.EMPTY_LISTING), 0)
        self.assertIn("0 of 3 rows match.", out)
        self.assert_within_budget(out)

    def test_an_empty_snapshot_prints_the_listing_sentence_before_the_prompt(self):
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
        code, out = self.drive([], kind="table")
        self.assertEqual(code, 0)
        self.assertEqual(out, PINNED_EMPTY)
        self.assertEqual(self.sentinel.reads, 0)
        self.assertFalse((self.root / "acp_model.yaml").exists())

    def test_the_two_empty_sentences_are_distinct(self):
        self.assertNotEqual(selection.EMPTY_LISTING, selection.EMPTY_FILTER)
        self.assertEqual(selection.EMPTY_LISTING, "No object to select.")
        self.assertEqual(selection.EMPTY_FILTER, "No object matches this pattern.")

    def test_an_unnamed_key_does_nothing_because_the_map_is_closed(self):
        code, out = self.drive(["F1", "\x00", "\x1b"])
        self.assertEqual(code, 0)
        self.assertEqual(out.count("pattern:"), 3)
        self.assertEqual(out.count(selection.NOT_WRITTEN), 1)
        self.assertFalse((self.root / "acp_model.yaml").exists())

    def test_no_escape_byte_reaches_stdout(self):
        code, out = self.drive(["O", "\x1b[B", "\t", "\r"])
        self.assertEqual(code, 0)
        self.assertNotIn("\x1b", out)
        self.assertNotIn("\x1b", PINNED_PROMPT_ENTER)

    def test_a_long_object_name_is_truncated_inside_its_column(self):
        name = "AN_OBJECT_NAME_LONGER_THAN_THE_DECLARED_WIDTH_V"
        found = snapshot.Snapshot(
            schema="CDC_VIEW",
            objects=(
                snapshot.SnapshotObject(
                    name=name,
                    kind=snapshot.OBJECT_VIEW,
                    columns=(snapshot.Column(name="A", data_type="NUMBER"),),
                    row_count=7,
                ),
            ),
        )
        (self.root / "metadata" / "CDC_VIEW.json").write_bytes(found.to_json_bytes())
        code, out = self.drive(["\r"])
        self.assertEqual(code, 0)
        self.assert_within_budget(out)
        row = listing_rows(out)[0]
        self.assertEqual(row, "AN_OBJECT_NAME_LONGER_T...  1        7         new")
        self.assertLessEqual(len(row), sum(selection.WIDTHS) + 2 * 3)

    def test_every_frozen_key_changes_the_prompt_as_the_map_documents(self):
        keys = {
            presentation.KEY_TEXT: ["O", "\x1b"],
            presentation.KEY_BACKSPACE: ["O", "\x7f", "\x1b"],
            presentation.KEY_UP: ["\x1b[B", "\x1b[A", "\x1b"],
            presentation.KEY_DOWN: ["\x1b[B", "\x1b"],
            presentation.KEY_TAB: ["\x1b[B", "\t", "\x1b"],
            presentation.KEY_ENTER: ["\t", "\r"],
            presentation.KEY_ESC: ["\t", "\x1b"],
        }
        effects = {
            presentation.KEY_TEXT: lambda out: "pattern: O\n" in out,
            presentation.KEY_BACKSPACE: lambda out: (
                "pattern: O\n" in out and out.count("pattern:\n") == 2
            ),
            presentation.KEY_UP: lambda out: (
                "row 2 is CUSTOMER_V." in out
                and "row 1 is PRODUCT." in out.split("row 2 is CUSTOMER_V.")[1]
            ),
            presentation.KEY_DOWN: lambda out: "row 2 is CUSTOMER_V." in out,
            presentation.KEY_TAB: lambda out: "selected (1): CUSTOMER_V" in out,
            presentation.KEY_ENTER: lambda out: (
                "3 object listed, 1 selected" in out
                and (self.root / "acp_model.yaml").exists()
            ),
            presentation.KEY_ESC: lambda out: selection.NOT_WRITTEN in out,
        }
        self.assertEqual(set(keys), set(presentation.PROMPT_KEYS))
        self.assertEqual(set(effects), set(presentation.PROMPT_KEYS))
        for key in presentation.PROMPT_KEYS:
            with self.subTest(key=key):
                (self.root / "acp_model.yaml").unlink(missing_ok=True)
                self.sentinel = _SentinelStdin(tty=True)
                code, out = self.drive(keys[key])
                self.assertEqual(code, 0)
                self.assertTrue(effects[key](out), f"{key} did not act as documented")
                self.assertEqual(
                    (self.root / "acp_model.yaml").exists(),
                    key == presentation.KEY_ENTER,
                    "only Enter writes acp_model.yaml",
                )


class KeyMapTests(SelectionTestCase):
    """``R-A-11``: the prompt accepts exactly the seven keys of section 7."""

    def test_the_prompt_key_set_equals_part_b_section_7(self):
        keys = key_map_keys(_authority_text())
        self.assertEqual(len(keys), 7, f"section 7 freezes seven keys, not {keys}")
        self.assertEqual(set(presentation.PROMPT_KEYS), keys)
        self.assertEqual(len(presentation.PROMPT_KEYS), 7)

    def test_a_planted_eighth_key_in_section_7_reddens(self):
        text = _authority_text()
        planted = text.replace(
            "| `Esc` | returns without writing `acp_model.yaml` |",
            "| `Esc` | returns without writing `acp_model.yaml` |\n"
            "| `F1` | prints the key hints again |",
            1,
        )
        self.assertNotEqual(planted, text, "the planting must change the text")
        self.assertEqual(key_map_keys(planted) - set(presentation.PROMPT_KEYS), {"F1"})
        self.assertNotEqual(set(presentation.PROMPT_KEYS), key_map_keys(planted))

    def test_a_code_key_section_7_omits_reddens(self):
        keys = key_map_keys(_authority_text())
        self.assertEqual((set(presentation.PROMPT_KEYS) | {"F1"}) - keys, {"F1"})
        self.assertNotEqual(set(presentation.PROMPT_KEYS) | {"F1"}, keys)

    def test_a_documented_key_the_code_rejects_reddens(self):
        keys = key_map_keys(_authority_text())
        self.assertEqual(
            keys - (set(presentation.PROMPT_KEYS) - {presentation.KEY_TAB}), {"Tab"}
        )
        self.assertNotEqual(set(presentation.PROMPT_KEYS) - {presentation.KEY_TAB}, keys)

    def test_every_frozen_key_has_exactly_one_byte_sequence(self):
        self.assertEqual(set(_SEQUENCE_OF), set(presentation.PROMPT_KEYS))
        for key, sequence in _SEQUENCE_OF.items():
            with self.subTest(key=key):
                self.assertEqual(presentation.key_named(key), key)
                self.assertEqual(presentation.key_named(sequence), key)
        self.assertEqual(presentation.key_of("\r\n"), None)
        self.assertEqual(presentation.key_of("\x01"), None)
        self.assertEqual(presentation.key_of("F1"), None)

    def test_the_reader_decodes_a_terminal_keystroke_stream(self):
        handle = io.StringIO("\x1b[B\t\x7f\r")
        self.assertEqual(
            [presentation.read_key(handle) for _ in range(4)],
            [
                presentation.KEY_DOWN,
                presentation.KEY_TAB,
                presentation.KEY_BACKSPACE,
                presentation.KEY_ENTER,
            ],
        )
        self.assertEqual(presentation.read_key(handle), "")

    def test_a_lone_escape_introducer_is_esc_and_consumes_no_keystroke(self):
        self.assertEqual(
            presentation.read_key(io.StringIO("\x1b")), presentation.KEY_ESC
        )
        handle = io.StringIO("\x1bq")
        self.assertIsNone(presentation.read_key(handle))
        self.assertEqual(presentation.read_key(handle), "")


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
