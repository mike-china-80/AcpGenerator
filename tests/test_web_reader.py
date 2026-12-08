"""The read-only opener: nine names, `mode=ro`, and a store a read cannot move.

The instrument is self-measuring: a full crawl is taken over a seeded root, and
the store's bytes, its `.lock` set and its attempt statuses are compared before
and after. The paired control is the **same crawl on a copy** through the
console's own ``recover=True`` default - which creates one lock and finishes the
running attempt - so a snapshot that could not see a write would redden here.
"""

import ast
import hashlib
import io
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import views  # noqa: E402
from orchestration.state import APPLICATION_ID, Store, WorkflowError  # noqa: E402
from orchestration.web import gate, reader  # noqa: E402

WEB_SOURCE = REPO_ROOT / "orchestration" / "web"

#: SQLite's journal header magic: the fixture is an image of the file an
#: unfinished writer leaves behind, not an arbitrary blob (`TS-4-02`).
JOURNAL_MAGIC = b"\xd9\xd5\x05\xf9\x20\xa1\x63\xd7"


def drifted_store(root):
    """A console-stamped store whose `runs` table lacks the columns a read prints.

    The stamp and the console's own column set satisfy the gate (`RG-17` requires
    the six run-identity columns, not the whole schema), so the open succeeds and
    a read follows; ``kind`` is the one column missing, so `views.runs_text` raises
    `IndexError` - the class the command line's old catch tuple did not name, which
    reached `sys.excepthook` and printed a traceback naming local paths (`TS-6-01`).
    The schema cannot be written through `Store`, which is the point of the fixture.
    """

    connection = sqlite3.connect(Path(root) / gate.STATE_FILE_NAME)
    try:
        connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
        connection.execute(
            "CREATE TABLE runs (id TEXT, request TEXT, created TEXT, paused INTEGER,"
            " phase TEXT, phase_source TEXT)"
        )
        connection.execute(
            "INSERT INTO runs (id, request, created, paused, phase, phase_source)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            ("run-1", "a request", "2026-01-01T00:00:00Z", 0, "dev", "request"),
        )
        connection.commit()
    finally:
        connection.close()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def snapshot(root):
    """Bytes, lock set and attempt statuses: the three a write would move."""

    root = Path(root)
    store = reader.ReadOnlyStore(root)
    try:
        statuses = sorted(
            (row["id"], row["status"])
            for row in store._db.execute("SELECT id, status FROM attempts")
        )
        run_count = store._db.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
    finally:
        store.close()
    return {
        "sha256": digest(root / "state.sqlite3"),
        "locks": sorted(path.name for path in root.glob("*.lock")),
        "attempts": statuses,
        "runs": run_count,
    }


def crawl(root):
    """Every read the page makes, in one call, with no write in it."""

    store = reader.ReadOnlyStore(root)
    try:
        run_id = store.list_runs()[0]["id"]
        step = store.steps(run_id)[0]["name"]
        return {
            "runs": views.runs_text(store),
            "status": "\n".join(views.status_lines(store, run_id, recover=False)),
            "history": views.history_text(store, run_id, step),
            "questions": views.questions_text(store, run_id),
            "agents": views.agents_list_text(store.list_agents()),
            "current": store.current(run_id)["name"],
            "attempt": store.attempt(store.current(run_id)["current_attempt"]),
        }
    finally:
        store.close()


class ReadOnlyCrawlTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_ids = seeder.seed(self.root, runs=2, running=True, questions=True)

    def tearDown(self):
        self.directory.cleanup()

    def test_a_full_crawl_moves_no_byte_and_takes_no_lock(self):
        before = snapshot(self.root)
        crawled = crawl(self.root)
        after = snapshot(self.root)
        self.assertTrue(crawled["runs"], "the crawl must read something to be a crawl")
        self.assertEqual(after, before)

    def test_the_paired_control_sees_a_write_on_a_copy(self):
        copy = Path(self.directory.name) / "copy"
        shutil.copytree(self.root, copy)
        before = snapshot(copy)
        store = Store(copy)
        try:
            views.status_lines(store, self.run_ids[0])  # the recover=True default
        finally:
            store.close()
        after = snapshot(copy)
        self.assertNotEqual(after["sha256"], before["sha256"], "recover=True writes the store")
        self.assertEqual(len(after["locks"]), len(before["locks"]) + 1)
        self.assertIn(
            ("uncertain",),
            [(status,) for _, status in after["attempts"]],
            "the running attempt is finished by the recovery the read tier never asks for",
        )

    def test_the_connection_is_read_only_and_patient(self):
        store = reader.ReadOnlyStore(self.root)
        try:
            self.assertEqual(store._db.execute("PRAGMA query_only").fetchone()[0], 1)
            self.assertEqual(store._db.execute("PRAGMA busy_timeout").fetchone()[0],
                             reader.BUSY_TIMEOUT_MS)
            self.assertEqual(store._db.execute("PRAGMA journal_mode").fetchone()[0], "delete")
        finally:
            store.close()

    def test_the_three_writing_names_refuse_instead_of_vanishing(self):
        store = reader.ReadOnlyStore(self.root)
        try:
            for name in reader.WRITE_NAMES:
                with self.subTest(name=name):
                    with self.assertRaises(WorkflowError):
                        if name == "write":
                            getattr(store, name)()
                        else:
                            getattr(store, name)(self.run_ids[0])
        finally:
            store.close()

    def test_the_nine_read_names_are_all_available(self):
        store = reader.ReadOnlyStore(self.root)
        try:
            for name in reader.READ_NAMES:
                with self.subTest(name=name):
                    self.assertTrue(hasattr(store, name))
            self.assertTrue(hasattr(store, "transcript_path"))
        finally:
            store.close()

    def test_the_status_read_passes_recover_false(self):
        seen = {}

        def spy(store, run_id, recover=True):
            seen["recover"] = recover
            return ["line"]

        with mock.patch.object(views, "status_lines", side_effect=spy):
            reader.status_lines(self.root, self.run_ids[0])
        self.assertIs(seen["recover"], False)

    def test_unknown_run_and_unknown_step_refuse(self):
        store = reader.ReadOnlyStore(self.root)
        try:
            with self.assertRaises(WorkflowError):
                store.run("no-such-run")
            with self.assertRaises(WorkflowError):
                store.history(self.run_ids[0], "no-such-step")
        finally:
            store.close()

    def test_a_root_without_a_state_file_and_an_unstamped_file_are_refused(self):
        empty = Path(self.directory.name) / "empty"
        empty.mkdir()
        with self.assertRaises(WorkflowError) as refused:
            reader.ReadOnlyStore(empty)
        self.assertNotIn(str(empty), str(refused.exception))

        other = Path(self.directory.name) / "unstamped"
        other.mkdir()
        import sqlite3

        connection = sqlite3.connect(other / "state.sqlite3")
        connection.execute("CREATE TABLE runs (id TEXT)")
        connection.commit()
        connection.close()
        with self.assertRaises(WorkflowError):
            reader.ReadOnlyStore(other)


class UnclosedWriterTests(unittest.TestCase):
    """`F10`/`F12` at the opener: a hot journal and a held lock are refused."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_ids = seeder.seed(self.root, runs=1, running=False, questions=False)
        self.state_file = self.root / "state.sqlite3"

    def tearDown(self):
        self.directory.cleanup()

    def _hot_journal(self):
        sidecar = self.root / gate.JOURNAL_SIDECAR
        sidecar.write_bytes(JOURNAL_MAGIC + b"\0" * 8712)
        return sidecar

    def test_a_hot_journaled_store_is_refused_before_the_open(self):
        sidecar = self._hot_journal()
        with self.assertRaises(WorkflowError) as refused:
            reader.ReadOnlyStore(self.root)
        self.assertEqual(str(refused.exception), reader.REFUSAL_HOT_JOURNAL)
        self.assertNotIn(str(self.root), str(refused.exception))
        # The control: the same root opens once its sidecar is gone.
        sidecar.unlink()
        store = reader.ReadOnlyStore(self.root)
        try:
            self.assertEqual([row["id"] for row in store.list_runs()], self.run_ids)
        finally:
            store.close()

    def test_a_writer_past_busy_timeout_is_refused_as_locked(self):
        digest = self.state_file.read_bytes()
        writer = sqlite3.connect(self.state_file, timeout=gate.BUSY_TIMEOUT_SECONDS)
        writer.execute("BEGIN EXCLUSIVE")
        try:
            with self.assertRaises(WorkflowError) as refused:
                reader.ReadOnlyStore(self.root)
        finally:
            writer.rollback()
            writer.close()
        self.assertEqual(str(refused.exception), reader.REFUSAL_LOCKED)
        self.assertNotEqual(
            str(refused.exception), reader.REFUSAL_APPLICATION, "locked is not unstamped"
        )
        self.assertNotEqual(str(refused.exception), gate.REFUSAL_UNSTAMPED)
        self.assertNotEqual(str(refused.exception), reader.REFUSAL_UNREADABLE)
        self.assertNotIn(str(self.root), str(refused.exception))
        # Two controls: the released store opens, and the fixture moved no byte.
        store = reader.ReadOnlyStore(self.root)
        try:
            self.assertTrue(store.list_runs())
        finally:
            store.close()
        self.assertEqual(self.state_file.read_bytes(), digest)

    def test_the_cli_refuses_a_hot_journal_with_one_sanitized_line(self):
        self._hot_journal()
        result = subprocess.run(
            [sys.executable, "-B", "-m", "orchestration.web.reader", "--root", str(self.root)],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        lines = [line for line in result.stderr.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertIn("hot journal", lines[0])
        self.assertNotIn(str(self.root), lines[0])
        self.assertNotIn("Traceback", result.stderr)


class ProbeSharingTests(unittest.TestCase):
    """`RG-08`, `RG-09`: the opener applies the write service's own predicate.

    Two limbs, each measured rather than read: a store the write service refuses
    is refused here with this tier's own sentence, and a root whose directory name
    carries a `#` is opened **and** creates no byte, because the URI is built from
    `Path.as_uri` once (`RS-137`, `RS-138`).
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.workspace = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def test_a_stamped_store_with_no_schema_is_refused_with_its_own_sentence(self):
        root = self.workspace / "stamped"
        root.mkdir()
        connection = sqlite3.connect(root / gate.STATE_FILE_NAME)
        try:
            connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
            connection.commit()
        finally:
            connection.close()
        with self.assertRaises(WorkflowError) as refused:
            reader.ReadOnlyStore(root)
        self.assertEqual(str(refused.exception), reader.REFUSAL_SCHEMA)
        self.assertNotIn(str(root), str(refused.exception))

    def test_a_root_whose_directory_name_carries_a_hash_opens_and_creates_no_byte(self):
        root = self.workspace / "wei#rd"
        run_ids = seeder.seed(root, runs=2, running=False, questions=False)
        truncated = self.workspace / "wei"
        store = reader.ReadOnlyStore(root)
        try:
            self.assertEqual(sorted(row["id"] for row in store.list_runs()), sorted(run_ids))
        finally:
            store.close()
        self.assertFalse(truncated.exists(), "the unencoded URI created a byte at the prefix")
        self.assertEqual(sorted(path.name for path in self.workspace.iterdir()), ["wei#rd"])

    def test_a_root_whose_directory_name_carries_a_percent_opens_and_creates_no_byte(self):
        """`RG-22`: `%` is the character the URI hazard is really about, not `#`.

        `Path.as_uri` encodes the `%` of `pct%2froot` as `%25`, so SQLite reads one
        file whose name carries the literal `%2f`; an unencoded URI percent-decodes
        it back to a separator and looks for a subdirectory that does not exist.
        """

        root = self.workspace / "pct%2froot"
        run_ids = seeder.seed(root, runs=2, running=False, questions=False)
        store = reader.ReadOnlyStore(root)
        try:
            self.assertEqual(sorted(row["id"] for row in store.list_runs()), sorted(run_ids))
        finally:
            store.close()
        self.assertEqual(
            sorted(path.name for path in self.workspace.iterdir()),
            ["pct%2froot"],
            "the open created an entry outside the named root",
        )

    def test_a_stale_wal_beside_a_store_is_refused_and_creates_no_byte(self):
        """`RG-16` at the opener: the sidecar limb runs before the `mode=ro` open.

        Measured before this check: the opener's own open met the stale `-wal`,
        SQLite promoted the connection to WAL and wrote a 32 768-byte `-shm`
        beside a store it then refused - a byte on a refusal path (`R-OG-4.7`).
        The sentence names the abandoned write-ahead log, not a hot journal: one
        cause per sidecar (`RG-25`, `R-OG-4.9`).
        """

        root = self.workspace / "stale-wal"
        seeder.seed(root, runs=1, running=False, questions=False)
        sidecar = fixtures.write_stale_wal(root)
        before = fixtures.census(root)
        with self.assertRaises(WorkflowError) as refused:
            reader.ReadOnlyStore(root)
        self.assertEqual(str(refused.exception), reader.REFUSAL_UNFINISHED_WAL)
        self.assertNotIn(str(root), str(refused.exception))
        self.assertEqual(fixtures.census(root), before, "the refusal created a sidecar")
        # The control: the same store opens once the abandoned file is gone.
        sidecar.unlink()
        store = reader.ReadOnlyStore(root)
        try:
            self.assertTrue(store.list_runs())
        finally:
            store.close()

    def test_a_forged_runs_column_set_is_refused_and_moves_no_byte(self):
        """`RG-17` at the opener: a `runs` *name* is not the console's `runs`."""

        root = self.workspace / "forged"
        state_file = fixtures.forge_runs_table(root)
        digest = fixtures.digest(state_file)
        with self.assertRaises(WorkflowError) as refused:
            reader.ReadOnlyStore(root)
        self.assertEqual(str(refused.exception), reader.REFUSAL_SCHEMA)
        self.assertEqual(fixtures.digest(state_file), digest)


class ReaderDifferentialTests(unittest.TestCase):
    """W1a's preview: the reader prints what the console prints, row for row."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_ids = seeder.seed(self.root, runs=3, running=False, questions=False)

    def tearDown(self):
        self.directory.cleanup()

    def test_the_cli_equals_the_second_read_only_handle(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "orchestration.web.reader", "--root", str(self.root)],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        second = reader.ReadOnlyStore(self.root)
        try:
            expected = views.runs_text(second)
        finally:
            second.close()
        self.assertEqual(result.stdout.rstrip("\n"), expected)
        self.assertIn(self.run_ids[-1], result.stdout)

    def test_the_cli_refuses_an_absent_root_with_one_sanitized_line(self):
        absent = Path(self.directory.name) / "absent"
        result = subprocess.run(
            [sys.executable, "-B", "-m", "orchestration.web.reader", "--root", str(absent)],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        lines = [line for line in result.stderr.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertNotIn(str(absent), lines[0])

    def test_a_read_that_fails_prints_one_line_naming_no_path(self):
        """`RS-34`: the CLI's own error line is masked on the page's terms (`RD-33`)."""

        failure = OSError(str(self.root / gate.STATE_FILE_NAME))
        with mock.patch.object(reader, "runs_text", side_effect=failure):
            with redirect_stderr(io.StringIO()) as captured:
                status = reader.main(["--root", str(self.root)])
        self.assertEqual(status, 1)
        lines = [line for line in captured.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertIn("OSError", lines[0])
        self.assertNotIn(str(self.root), lines[0])
        self.assertNotIn("state.sqlite3", lines[0])
        # The control: the unmasked text is what this check refuses.
        with mock.patch.object(reader, "runs_text", side_effect=failure), \
             mock.patch.object(reader, "masked", str):
            with redirect_stderr(io.StringIO()) as demoted:
                reader.main(["--root", str(self.root)])
        self.assertIn("state.sqlite3", demoted.getvalue())

    def test_the_reader_requires_its_root(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "orchestration.web.reader"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--root", result.stderr)


class CliErrorPathTests(unittest.TestCase):
    """`TS-6-01`: the command line's error path is total, on a drifted store.

    The `IndexError` `views.runs_text` raises on a `runs` row without its `kind`
    escaped the enumerated tuple and reached the interpreter's printer: measured
    on this fixture, 25 non-empty stderr lines and a traceback naming the module's
    local path. The narrowed tuple is the control that proves the first item can
    redden.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        drifted_store(self.root)

    def tearDown(self):
        self.directory.cleanup()

    def test_a_class_the_cli_never_met_is_one_error_line(self):
        with redirect_stderr(io.StringIO()) as captured:
            status = reader.main(["--root", str(self.root)])
        self.assertEqual(status, 1)
        text = captured.getvalue()
        lines = [line for line in text.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertIn("IndexError", lines[0])
        self.assertNotIn("Traceback", text)

    def test_the_error_line_names_no_path_when_the_text_carries_one(self):
        """The no-path property, on a plant whose text carries the path.

        The drifted store's own message (`No item with that key`) names no path,
        so an assertion about paths written against it can never fail - the class
        `TS-6-04` was raised against. This plant carries the state file's path and
        the mask demotion is its control.
        """

        failure = IndexError(str(self.root / gate.STATE_FILE_NAME))
        with mock.patch.object(reader, "runs_text", side_effect=failure), \
             redirect_stderr(io.StringIO()) as captured:
            status = reader.main(["--root", str(self.root)])
        self.assertEqual(status, 1)
        text = captured.getvalue()
        lines = [line for line in text.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertIn("IndexError", lines[0])
        self.assertNotIn(str(self.root), text)
        self.assertNotIn("state.sqlite3", text)
        # The control: the raw text puts the path back on the line.
        with mock.patch.object(reader, "runs_text", side_effect=failure), \
             mock.patch.object(reader, "masked", str), \
             redirect_stderr(io.StringIO()) as demoted:
            reader.main(["--root", str(self.root)])
        self.assertIn("state.sqlite3", demoted.getvalue())

    def test_narrowing_the_catch_back_to_a_class_list_reddens_the_check(self):
        """The control: the pre-fix tuple prints no `Error: ` line at all."""

        previous = (WorkflowError, sqlite3.Error, OSError)
        with mock.patch.object(reader, "READ_FAILURES", previous), \
             redirect_stderr(io.StringIO()) as captured:
            with self.assertRaises(IndexError):
                reader.main(["--root", str(self.root)])
        self.assertNotIn("Error: ", captured.getvalue())

    def test_the_cli_process_prints_no_traceback_on_a_drifted_store(self):
        """The reviewer's reproduction, end to end: same store, same command.

        The path limbs are not asserted here: this store's error text carries no
        path, so only the item above can prove that property.
        """

        result = subprocess.run(
            [sys.executable, "-B", "-m", "orchestration.web.reader", "--root", str(self.root)],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, "")
        lines = [line for line in result.stderr.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertIn("IndexError", lines[0])
        self.assertNotIn("Traceback", result.stderr)


class WebTierSourceTests(unittest.TestCase):
    """The tier holds no writable opener and no network client of its own."""

    def test_no_module_under_web_opens_a_writable_store(self):
        scanned = sorted(WEB_SOURCE.glob("*.py"))
        self.assertTrue(scanned, "the scan needs a non-empty path set")
        writable = re.compile(r"(?<!ReadOnly)\bStore\(")
        for path in scanned:
            with self.subTest(path=path.name):
                source = path.read_text(encoding="utf-8")
                self.assertIsNone(writable.search(source), "a writable opener is imported here")
                self.assertNotIn("worker_lock", source)
                for node in ast.walk(ast.parse(source)):
                    if isinstance(node, ast.ImportFrom):
                        names = {alias.name for alias in node.names}
                        self.assertNotIn("Store", names, node.module)
                    elif isinstance(node, ast.Import):
                        names = {alias.name for alias in node.names}
                        self.assertNotIn("orchestration.state", names)

    def test_only_the_server_imports_the_network_stack(self):
        import support.staticscan as staticscan

        with_network = {
            path.name
            for path in WEB_SOURCE.glob("*.py")
            if staticscan.absolute_modules(path) & {"socket", "http", "socketserver", "ssl", "urllib"}
        }
        self.assertEqual(with_network, {"server.py"})


if __name__ == "__main__":
    unittest.main()
