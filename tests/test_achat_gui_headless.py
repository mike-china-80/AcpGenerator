"""The GUI view-model proved headlessly: cap, rotation reset, marker, modal.

No display, no Tk, no subprocess: every rule of ``achat.monitoring.gui`` that
the plan makes provable is driven directly, on an isolated temporary state root
seeded through ``tests/support/seed.py``. What is proven here is the plan's
``R21``, ``R22`` and ``R37``, and nothing is claimed about the window itself -
focus order, focus visibility and contrast are **declared blocked**, because
they are properties of the thin Tk view and not of this view-model.

- The transcript tail stops at ``TAIL_CAP = 1000`` lines, keeps the newest ones,
  and shows a short transcript whole.
- A rotation restarts the tail: a published archive, with or without the live
  file being truncated, empties the buffer instead of replaying the archive, and
  the next records the live file takes are the ones the tail shows.
- Text is redacted at read through the product reader, so a hand-written
  unredacted line still renders ``***REDACTED***``, and every run of
  non-printable characters becomes exactly one ``?`` through
  ``achat.presentation.printable``.
- The derived ``uncertain`` state is text: the tail marker and the run row say
  ``uncertain`` only when ``views.is_uncertain`` derives it, and just below the
  threshold the marker is absent and the row says ``running``.
- The header carries ``Permissions: <verdict>`` and the clock, one row per run
  carries its id, kind and state, and the key map is exactly F5 and Ctrl+I.
- The one mutating action asks first: the modal default is No, a No - and a
  window with no confirmation channel at all - returns ``False`` and leaves the
  store byte-for-byte unchanged, while a Yes records the stop request.
- ``main`` answers ``Error: <message>`` on stderr with exit ``1`` when tkinter
  cannot be imported and when the session has no display, which is the
  ``spec:50`` GUI prefix and not the CLI's ``ERROR: ``.
- The module keeps the reader boundary: no ``sqlite3`` and no network import, and
  ``tkinter`` is named inside a function body only, never at module level.

Every state root is a fresh ``tempfile.mkdtemp`` and is removed afterwards, so no
test writes into the repository tree and none depends on ``/tmp`` being the root.
"""

import ast
import contextlib
from datetime import datetime, timezone
import gzip
import hashlib
import io
from pathlib import Path
import shutil
import sys
import types
import unittest
from unittest import mock

import support.seed as seed
import support.staticscan as staticscan
from achat import errors
from achat.monitoring import gui, record, state, transcripts

REPO_ROOT = Path(__file__).resolve().parent.parent
GUI_SOURCE = REPO_ROOT / "achat" / "monitoring" / "gui.py"

MOMENT = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
STAMP = "12:00:00"
REDACTED = "***REDACTED***"
NETWORK_MODULES = {"socket", "socketserver", "http", "ssl", "urllib", "webbrowser"}


def transcript_lines(count):
    """``count`` transcript payloads, each rendered as ``in  line <n>``."""

    return [{"dir": "in", "text": f"line {index}"} for index in range(1, count + 1)]


class GuiTestCase(unittest.TestCase):
    """One isolated state root per test, seeded through the product writer."""

    def setUp(self):
        self.root = seed.new_root("achat-gui-")
        self.addCleanup(shutil.rmtree, str(self.root), True)

    def view_model(self, **options):
        """The view-model bound to this test's root through the product factory."""

        return gui.ViewModel(record.store_factory, root=self.root, **options)

    def digest(self):
        """The sha256 of every file of the state root: the no-durable-change proof."""

        entries = {}
        for path in sorted(self.root.rglob("*")):
            if path.is_file():
                entries[path.relative_to(self.root).as_posix()] = hashlib.sha256(
                    path.read_bytes()
                ).hexdigest()
        return entries


class InterfaceTests(GuiTestCase):
    def test_the_cli_contract_is_present(self):
        for name in ("poll", "header", "runs", "tail", "tail_marker", "interrupt"):
            with self.subTest(name=name):
                self.assertTrue(callable(getattr(gui.ViewModel, name)))
        self.assertTrue(callable(gui.main))
        self.assertEqual(gui.TAIL_CAP, 1000)
        self.assertEqual(gui.ViewModel.MODAL_DEFAULT, "no")


class TailCapTests(GuiTestCase):
    def test_the_tail_keeps_the_newest_thousand_lines_of_a_long_transcript(self):
        run = seed.seed_run(self.root)
        seed.seed_attempt(
            self.root, run, "Fetch", status="passed", transcript=transcript_lines(1500)
        )
        model = self.view_model()
        lines = model.tail(run, "Fetch")
        self.assertEqual(len(lines), gui.TAIL_CAP)
        self.assertEqual(lines[0], "in  line 501")
        self.assertEqual(lines[-1], "in  line 1500")

    def test_a_short_transcript_is_shown_whole_and_is_the_default_step(self):
        run = seed.seed_run(self.root)
        seed.seed_attempt(
            self.root, run, "Parse", status="passed", transcript=transcript_lines(3)
        )
        model = self.view_model()
        self.assertEqual(model.tail(run), ["in  line 1", "in  line 2", "in  line 3"])
        self.assertEqual(model.tail(run), model.tail(run, "Parse"))

    def test_a_run_without_an_attempt_has_an_empty_tail(self):
        run = seed.seed_run(self.root)
        model = self.view_model()
        self.assertEqual(model.tail(run), [])
        self.assertEqual(model.tail_marker(run), "")


class RotationTests(GuiTestCase):
    def test_a_rotation_restarts_the_tail_and_the_next_records_follow(self):
        run = seed.seed_run(self.root)
        _attempt, ordinal = seed.seed_attempt(
            self.root, run, "Fetch", status="passed", transcript=transcript_lines(3)
        )
        events = []
        model = self.view_model(listener=lambda event, payload: events.append((event, payload)))
        self.assertEqual(len(model.tail(run, "Fetch")), 3)
        events.clear()

        report = transcripts.rotate(self.root, max_bytes=0)
        self.assertEqual(len(report["rotated"]), 1)
        model.poll()
        self.assertEqual(model.tail(run, "Fetch"), [])
        resets = [payload["reset"] for event, payload in events if event == "tail"]
        self.assertTrue(resets[-1], "a rotation must restart the buffer")

        events.clear()
        model.poll()
        model.tail(run, "Fetch")
        resets = [payload["reset"] for event, payload in events if event == "tail"]
        self.assertFalse(resets[-1], "an unchanged transcript must not restart")

        transcripts.capture(self.root, run, "Fetch", ordinal, {"dir": "in", "text": "line 4"})
        model.poll()
        self.assertEqual(model.tail(run, "Fetch"), ["in  line 4"])

    def test_a_published_archive_alone_restarts_the_tail(self):
        run = seed.seed_run(self.root)
        _attempt, ordinal = seed.seed_attempt(
            self.root, run, "Fetch", status="passed", transcript=transcript_lines(1)
        )
        events = []
        model = self.view_model(listener=lambda event, payload: events.append((event, payload)))
        self.assertEqual(model.tail(run, "Fetch"), ["in  line 1"])
        events.clear()

        live = transcripts.transcript_path(self.root, run, "Fetch", ordinal)
        archive = live.with_name(live.name + ".1.gz")
        with gzip.open(archive, "wb") as handle:
            handle.write(live.read_bytes())
        model.poll()
        self.assertEqual(model.tail(run, "Fetch"), [], "the archive must not be replayed")
        resets = [payload["reset"] for event, payload in events if event == "tail"]
        self.assertTrue(resets[-1], "an appearing archive must restart the buffer")


    def test_a_shrinking_live_file_restarts_the_tail_without_an_archive(self):
        run = seed.seed_run(self.root)
        _attempt, ordinal = seed.seed_attempt(
            self.root, run, "Fetch", status="passed", transcript=transcript_lines(3)
        )
        events = []
        model = self.view_model(listener=lambda event, payload: events.append((event, payload)))
        self.assertEqual(len(model.tail(run, "Fetch")), 3)
        events.clear()

        live = transcripts.transcript_path(self.root, run, "Fetch", ordinal)
        live.write_text("", encoding="utf-8")
        model.poll()
        self.assertEqual(model.tail(run, "Fetch"), [])
        resets = [payload["reset"] for event, payload in events if event == "tail"]
        self.assertTrue(resets[-1], "a shrinking live file must restart the buffer")

        transcripts.capture(self.root, run, "Fetch", ordinal, {"dir": "in", "text": "line 4"})
        model.poll()
        self.assertEqual(model.tail(run, "Fetch"), ["in  line 4"])


class TextTests(GuiTestCase):
    def test_each_run_of_control_characters_becomes_one_question_mark(self):
        run = seed.seed_run(self.root)
        seed.seed_attempt(
            self.root,
            run,
            "Fetch",
            status="passed",
            transcript=[
                {"dir": "in", "text": "a\u001b\u0007\u0007b"},
                {"dir": "out", "text": "\u001b\u001b end"},
            ],
        )
        model = self.view_model()
        lines = model.tail(run, "Fetch")
        self.assertEqual(lines, ["in  a?b", "out  ? end"])
        for line in lines:
            with self.subTest(line=line):
                self.assertEqual([char for char in line if not char.isprintable()], [])
                self.assertEqual(line.count("?"), 1)

    def test_a_hand_written_line_is_sanitised_at_read(self):
        run = seed.seed_run(self.root)
        _attempt, ordinal = seed.seed_attempt(self.root, run, "Parse", status="passed")
        seed.seed_text(self.root, run, "Parse", ordinal, "signal \u001b\u0007 red")
        model = self.view_model()
        self.assertEqual(model.tail(run, "Parse"), ["-  signal ? red"])

    def test_the_tail_is_redacted_at_read(self):
        run = seed.seed_run(self.root)
        _attempt, ordinal = seed.seed_attempt(self.root, run, "Checkout", status="passed")
        seed.seed_text(
            self.root, run, "Checkout", ordinal, "password=hunter2 Bearer abcdefghijklmn"
        )
        model = self.view_model()
        rendered = "".join(model.tail(run, "Checkout"))
        self.assertIn(REDACTED, rendered)
        self.assertNotIn("hunter2", rendered)
        self.assertNotIn("abcdefghijklmn", rendered)


class UncertainMarkerTests(GuiTestCase):
    def test_the_marker_is_present_when_the_state_is_derived(self):
        run = seed.seed_run(self.root)
        seed.seed_attempt(
            self.root,
            run,
            "Fetch",
            status="running",
            started=seed.iso(901, moment=MOMENT),
            transcript=transcript_lines(1),
        )
        model = self.view_model()
        model.poll(MOMENT)
        self.assertEqual(model.tail_marker(run, "Fetch"), "uncertain")
        self.assertEqual(model.runs()[0].state, "uncertain")
        self.assertEqual(model.tail(run, "Fetch"), ["in  line 1"])

    def test_the_marker_is_absent_just_below_the_threshold(self):
        run = seed.seed_run(self.root)
        seed.seed_attempt(
            self.root,
            run,
            "Fetch",
            status="running",
            started=seed.iso(899, moment=MOMENT),
            transcript=transcript_lines(1),
        )
        model = self.view_model()
        model.poll(MOMENT)
        self.assertEqual(model.tail_marker(run, "Fetch"), "")
        self.assertEqual(model.runs()[0].state, "running")


class FrameTests(GuiTestCase):
    def test_the_header_carries_the_permission_verdict_and_the_clock(self):
        seed.seed_run(self.root, created=seed.iso(60, moment=MOMENT))
        model = self.view_model()
        model.poll(MOMENT)
        header = model.header()
        self.assertIn("Permissions: ", header)
        self.assertRegex(
            header,
            rf"^1 runs  Permissions: (ENFORCED|DEGRADED|UNMEASURED)  updated {STAMP}$",
        )
        self.assertIn(state.measure_permissions(self.root), header)
        self.assertNotIn("updated --", header)

    def test_one_row_per_run_carries_its_id_kind_and_state(self):
        first = seed.seed_run(self.root, kind="purchase", created=seed.iso(60, moment=MOMENT))
        second = seed.seed_run(self.root, kind="refund", created=seed.iso(30, moment=MOMENT))
        model = self.view_model()
        model.poll(MOMENT)
        rows = model.runs()
        self.assertEqual([row.id for row in rows], [first, second])
        self.assertEqual([row.kind for row in rows], ["purchase", "refund"])
        self.assertEqual([row.state for row in rows], ["pending", "pending"])
        self.assertEqual(gui.RunRow._fields, ("id", "kind", "state"))

    def test_a_frame_that_cannot_be_read_keeps_the_previous_rows(self):
        seed.seed_run(self.root, created=seed.iso(60, moment=MOMENT))
        refusing = {"on": False}

        def factory(root, read_only=False, allow_recovery=False):
            if refusing["on"]:
                raise errors.StoreError("the store was left mid-write and has not been recovered")
            return record.store_factory(
                root, read_only=read_only, allow_recovery=allow_recovery
            )

        model = gui.ViewModel(factory, root=self.root)
        self.assertEqual(len(model.runs()), 1)
        refusing["on"] = True
        model.poll()
        self.assertEqual(len(model.runs()), 1, "a skipped frame keeps the last good frame")
        self.assertTrue(model.problem)
        self.assertNotIn(str(self.root), model.problem)


class KeyMapTests(GuiTestCase):
    def test_the_key_map_is_exactly_the_two_keyboard_actions(self):
        self.assertEqual(
            gui.ViewModel.KEY_MAP, {"<F5>": "refresh", "<Control-i>": "interrupt"}
        )

    def test_an_unknown_action_and_a_missing_run_change_nothing(self):
        model = self.view_model()
        self.assertFalse(model.action("kill"))
        self.assertFalse(model.action("interrupt"))
        self.assertTrue(model.action("refresh"))


class ModalTests(GuiTestCase):
    def _live_run(self):
        run = seed.seed_run(self.root, created=seed.iso(60, moment=MOMENT))
        seed.seed_attempt(
            self.root, run, "Fetch", status="running", started=seed.iso(5, moment=MOMENT)
        )
        return run

    def test_the_modal_defaults_to_no_and_a_refusal_changes_nothing(self):
        run = self._live_run()
        asked = []
        events = []

        def confirm(prompt, default):
            asked.append((prompt, default))
            return False

        model = self.view_model(confirm=confirm, listener=lambda event, _p: events.append(event))
        before = self.digest()
        self.assertFalse(model.interrupt(run))
        self.assertEqual(len(asked), 1)
        self.assertEqual(asked[0][1], "no")
        self.assertEqual(asked[0][1], gui.ViewModel.MODAL_DEFAULT)
        self.assertIn(run, asked[0][0])
        self.assertEqual(self.digest(), before)
        self.assertNotIn("interrupt", events)

    def test_without_a_confirmation_channel_the_interrupt_is_refused(self):
        run = self._live_run()
        model = self.view_model()
        before = self.digest()
        self.assertFalse(model.interrupt(run))
        self.assertEqual(self.digest(), before)

    def test_a_confirmed_interrupt_records_the_stop_and_asks_nothing_else(self):
        run = self._live_run()
        asked = []
        events = []

        def confirm(prompt, default):
            asked.append((prompt, default))
            return True

        model = self.view_model(confirm=confirm, listener=lambda event, _p: events.append(event))
        before = self.digest()
        self.assertTrue(model.interrupt(run))
        self.assertEqual(len(asked), 1)
        self.assertEqual(asked[0][1], "no")
        self.assertEqual(model.runs()[0].state, "stopping")
        self.assertNotEqual(self.digest(), before)
        self.assertIn("interrupt", events)


class MainTests(GuiTestCase):
    def test_main_reports_a_missing_tkinter_with_the_gui_prefix(self):
        seed.seed_run(self.root, created=seed.iso(60, moment=MOMENT))
        with mock.patch.dict(sys.modules, {"tkinter": None}):
            with contextlib.redirect_stderr(io.StringIO()) as error:
                code = gui.main(root=self.root, interval=1.0)
        self.assertEqual(code, 1)
        text = error.getvalue()
        self.assertEqual(len(text.splitlines()), 1)
        self.assertTrue(text.startswith("Error: "))
        self.assertNotIn("ERROR: ", text)
        self.assertNotIn(str(self.root), text)

    def test_main_reports_a_session_without_a_display(self):
        fake = types.ModuleType("tkinter")
        fake.messagebox = types.SimpleNamespace(askyesno=lambda *_args, **_options: False)

        class TclError(Exception):
            pass

        fake.TclError = TclError

        def unavailable():
            raise TclError("no display name and no $DISPLAY environment variable")

        fake.Tk = unavailable
        with mock.patch.dict(sys.modules, {"tkinter": fake}):
            with contextlib.redirect_stderr(io.StringIO()) as error:
                code = gui.main(root=self.root, interval=1.0)
        self.assertEqual(code, 1)
        self.assertTrue(error.getvalue().startswith("Error: "))
        self.assertIn("display", error.getvalue())


class ReaderBoundaryTests(GuiTestCase):
    def test_the_module_imports_neither_sqlite3_nor_a_network_module(self):
        found = staticscan.absolute_modules(GUI_SOURCE)
        self.assertEqual(found & ({"sqlite3"} | NETWORK_MODULES), set())
        self.assertIn("tkinter", found, "the GUI must be the module that names tkinter")

    def test_tkinter_is_named_inside_a_function_body_only(self):
        tree = staticscan.parse(GUI_SOURCE)
        top_level = [
            node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))
        ]
        self.assertTrue(top_level, "the module has module-level imports to check")
        for node in top_level:
            names = [alias.name for alias in getattr(node, "names", [])]
            module = getattr(node, "module", "") or ""
            with self.subTest(names=names, module=module):
                self.assertNotIn("tkinter", " ".join(names + [module]))

    def test_the_view_model_names_no_widget_and_no_database_driver(self):
        tree = staticscan.parse(GUI_SOURCE)
        model = next(
            node
            for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "ViewModel"
        )
        named = set()
        for node in ast.walk(model):
            if isinstance(node, ast.Name):
                named.add(node.id)
            elif isinstance(node, ast.Attribute):
                named.add(node.attr)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                named.add(node.value)
        self.assertEqual(named & ({"tkinter", "sqlite3"} | NETWORK_MODULES), set())


if __name__ == "__main__":
    unittest.main()
