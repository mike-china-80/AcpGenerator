"""The watch loop, the ``--last`` bound of ``transcript``, and one-frame ages.

The rules this module proves, with the row of section 6.2 each one names:

- ``R15``: ``monitor.watch`` renders exactly once per sleep, in that order, with
  both the clock and the sleeper injected, so the loop needs neither
  ``time.sleep`` nor ``time.monotonic``. The static half of the row is asserted
  too: no module under ``achat/`` calls those two attributes.
- ``R29``: ``transcript RUN ETAPE --last 3`` of a ten-record transcript prints
  exactly the three newest records, and ``--last 0`` is a usage error with exit
  code ``2`` on stdout-stays-empty terms.
- ``R49``: a run whose first step started 900 s ago and whose second started
  600 s ago renders one ``uncertain`` block and one ``running`` block **in the
  same frame**, decided by the age of ``started`` alone, and the read of a
  seeded store completes well inside five seconds.

Every root is a fresh temporary directory and the CLI is driven in-process with
``ACHAT_STATE_DIR`` set on ``os.environ`` of the test process, so the same
assertions run on the Windows virtual environment and on ``python3.11``.
"""

import contextlib
from datetime import datetime, timezone
import io
import logging
import os
from pathlib import Path
import shutil
import time
import unittest

import support.seed as seed
import support.staticscan as staticscan

from achat import LOGGER_NAME, cli
from achat.monitoring import monitor, record, state, views

REPO_ROOT = Path(__file__).resolve().parent.parent
ACHAT_ROOT = REPO_ROOT / "achat"
TIME_ATTRIBUTES = ("time.sleep", "time.monotonic")
RECORD_COUNT = 10
SLOW_READ_SECONDS = 5.0


def temporary_root(test_case):
    """An isolated state root under the system temporary directory."""

    root = seed.new_root()
    test_case.addCleanup(remove_tree, root)
    return root


def remove_tree(path):
    """Remove a temporary root, restoring owner modes so the tree is deletable."""

    for entry in [Path(path)] + sorted(Path(path).rglob("*")):
        try:
            entry.chmod(0o700)
        except OSError:
            pass
    shutil.rmtree(path, ignore_errors=True)


def run_cli(argv, root):
    """Run the product CLI in-process against ``root``; return (code, out, err)."""

    saved = os.environ.get(state.STATE_DIR_VARIABLE)
    out, err = io.StringIO(), io.StringIO()
    try:
        os.environ[state.STATE_DIR_VARIABLE] = str(root)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv))
    finally:
        if saved is None:
            os.environ.pop(state.STATE_DIR_VARIABLE, None)
        else:
            os.environ[state.STATE_DIR_VARIABLE] = saved
        logging.getLogger(LOGGER_NAME).handlers.clear()
    return code, out.getvalue(), err.getvalue()


def without_permission_warnings(text):
    """The stderr lines that are not the permission verdict of a degraded root.

    ``DEGRADED`` is the verdict by definition on ``win32`` and on the delivered
    mount, so a row that counts ``WARNING:`` lines names its reason token here
    instead of requiring a silent console.
    """

    return [line for line in text.splitlines() if not line.startswith("WARNING: permissions")]


class RecordingHarness:
    """Injected clock, sleeper and frame recorder for :func:`monitor.watch`."""

    def __init__(self, stamps):
        self.stamps = list(stamps)
        self.events = []

    def clock(self):
        moment = self.stamps.pop(0)
        self.events.append(("clock", moment))
        return moment

    def render(self, moment):
        self.events.append(("render", moment))
        return "frame at %s" % moment

    def sleeper(self, interval):
        self.events.append(("sleep", interval))


class WatchLoopTests(unittest.TestCase):
    def test_one_render_per_sleep_with_injected_clock_and_sleeper(self):
        harness = RecordingHarness([10.0, 20.0, 30.0])
        sink = io.StringIO()

        rendered = monitor.watch(
            harness.render,
            sleeper=harness.sleeper,
            clock=harness.clock,
            frames=3,
            out=sink,
        )

        self.assertEqual(rendered, 3)
        self.assertEqual(
            [name for name, _ in harness.events],
            ["clock", "render", "sleep", "clock", "render", "sleep", "clock", "render"],
            "the loop renders once per sleep, in order, and never sleeps after the last frame",
        )
        self.assertEqual(
            [value for name, value in harness.events if name == "sleep"],
            [monitor.DEFAULT_INTERVAL, monitor.DEFAULT_INTERVAL],
            "the injected sleeper receives the interval, and the real one is never called",
        )
        self.assertEqual(
            [value for name, value in harness.events if name == "render"],
            [10.0, 20.0, 30.0],
            "each frame receives the injected clock reading",
        )
        self.assertEqual(
            sink.getvalue().splitlines(),
            ["frame at 10.0", "frame at 20.0", "frame at 30.0"],
            "one printed frame per render",
        )

    def test_the_interval_is_what_the_sleeper_receives(self):
        harness = RecordingHarness([1.0, 2.0])

        monitor.watch(
            harness.render,
            sleeper=harness.sleeper,
            clock=harness.clock,
            interval=0.25,
            frames=2,
            out=io.StringIO(),
        )

        self.assertEqual([value for name, value in harness.events if name == "sleep"], [0.25])

    def test_no_module_under_achat_calls_time_directly(self):
        scanned = []
        for path in staticscan.python_files(ACHAT_ROOT):
            text = path.read_text(encoding="utf-8")
            for attribute in TIME_ATTRIBUTES:
                if attribute in text:
                    scanned.append((staticscan.repo_path(path, REPO_ROOT), attribute))

        self.assertEqual(scanned, [], "the polling loop takes its clock and sleeper as arguments")


class TranscriptTailTests(unittest.TestCase):
    def seeded_transcript(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        records = [{"dir": "out", "text": "record %d" % index} for index in range(RECORD_COUNT)]
        seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok", transcript=records)
        return root, run_id

    def test_last_three_of_ten_records(self):
        root, run_id = self.seeded_transcript()

        code, out, err = run_cli(["transcript", run_id, "Fetch"], root=root)
        records = out.splitlines()[1:]

        self.assertEqual(code, 0)
        self.assertEqual(without_permission_warnings(err), [])
        self.assertEqual(len(records), RECORD_COUNT, "the fixture really holds ten records")
        self.assertEqual(records[-1], "out  record 9")

        tail_code, tail_out, tail_err = run_cli(
            ["transcript", run_id, "Fetch", "--last", "3"], root=root
        )
        tail = tail_out.splitlines()

        self.assertEqual(tail_code, 0)
        self.assertEqual(without_permission_warnings(tail_err), [])
        self.assertEqual(tail[0], out.splitlines()[0], "the header is not a record")
        self.assertEqual(len(tail), 4, "exactly three records plus the header")
        self.assertEqual(tail[1:], ["out  record 7", "out  record 8", "out  record 9"])

    def test_last_zero_is_a_usage_error(self):
        root, run_id = self.seeded_transcript()

        code, out, err = run_cli(["transcript", run_id, "Fetch", "--last", "0"], root=root)

        reported = without_permission_warnings(err)

        self.assertEqual(code, 2)
        self.assertEqual(out, "", "a usage error prints no timeline")
        self.assertEqual(len(reported), 1)
        self.assertTrue(reported[0].startswith("ERROR: "))
        self.assertIn("--last", reported[0])

    def test_a_negative_last_is_a_usage_error(self):
        root, run_id = self.seeded_transcript()

        code, out, _ = run_cli(["transcript", run_id, "Fetch", "--last", "-2"], root=root)

        self.assertEqual((code, out), (2, ""))


class SameFrameAgeTests(unittest.TestCase):
    def seeded_root(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="running", started=seed.iso(900))
        seed.seed_attempt(root, run_id, "Parse", status="running", started=seed.iso(600))
        return root, run_id

    def test_uncertain_and_running_share_one_frame(self):
        root, run_id = self.seeded_root()
        moment = datetime.now(timezone.utc)

        started = time.perf_counter()
        with record.store_factory(root, read_only=True) as store:
            rendered = views.status(
                run_id, store, moment, permissions=state.measure_permissions(root)
            )
        elapsed = time.perf_counter() - started

        blocks = [line for line in rendered.lines if line.startswith("  ")]
        self.assertEqual(len(blocks), len(seed.DEFAULT_STEPS))
        self.assertIn("  Fetch  uncertain  attempt 1  ", blocks[0])
        self.assertIn("(no outcome after 900 s)", blocks[0])
        self.assertIn("  Parse  running  attempt 1  ", blocks[1])
        self.assertNotIn("uncertain", blocks[1])
        self.assertIn("  Checkout  pending  attempt -  not started", blocks[2])
        self.assertEqual(len(rendered.warnings), 1, "exactly one ambiguity warning per frame")
        self.assertIn("attempt 1 of Fetch", rendered.warnings[0])
        self.assertEqual(len(rendered.nexts), 1)
        self.assertLess(elapsed, SLOW_READ_SECONDS, "the read of a seeded store is not slow")

    def test_the_same_two_ages_render_through_the_cli(self):
        root, run_id = self.seeded_root()

        started = time.perf_counter()
        code, out, err = run_cli(["status", run_id], root=root)
        elapsed = time.perf_counter() - started

        self.assertEqual(code, 0)
        self.assertIn("  Fetch  uncertain  attempt 1  ", out)
        self.assertIn("  Parse  running  attempt 1  ", out)
        ambiguity = [
            line
            for line in err.splitlines()
            if line.startswith("WARNING: attempt 1 of Fetch")
        ]
        self.assertEqual(len(ambiguity), 1, "one ambiguity warning, counted by its reason token")
        self.assertLess(elapsed, SLOW_READ_SECONDS, "a seeded status read completes quickly")


if __name__ == "__main__":
    unittest.main()
