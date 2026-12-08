"""The phase migration on five populations, and the surfaces the landing froze.

Part A section 11.2 members `13.1`-`13.6` are the contract this module measures
(`AC-11`), with the half-migration refusal of member `13.3` (`AC-25`) and the
invariants the landing must not move (`AC-33`).

The five populations are the ones the plan measured, and **every fixture carries
at least one row**: with zero rows both the missing-default refusal and the
`ALTER`-time CHECK evaluation are invisible, which is the trap `DB-14` names.

The trace is taken with sqlite's own `set_trace_callback`, installed by a spy on
`orchestration.state.sqlite3.connect` **after** the legacy fixture is built, so
the fixture's own DDL is not mistaken for the migration.
"""

import contextlib
import io
import shutil
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import orchestration.__main__ as main_module  # noqa: E402
from orchestration import backends, delivery, monitoring_gui, state, views  # noqa: E402
from orchestration.state import (  # noqa: E402
    DEFAULT_PHASE, DEFAULT_PHASE_SOURCE, PHASE_SOURCES, Store, WorkflowError,
)

COLUMN = "ALTER TABLE runs ADD COLUMN"
PHASE_COLUMNS = ("phase", "phase_source")


def make_workspace():
    root = Path(tempfile.mkdtemp(prefix="phase-migration-"))
    (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    return root


def legacy_table(directory, columns, row=True):
    """Build a legacy `runs` table with the named extra columns present."""

    directory.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(directory / "state.sqlite3")
    extra = "".join(f", {column}" for column in columns)
    db.executescript(
        "CREATE TABLE runs (id TEXT PRIMARY KEY, kind TEXT NOT NULL,"
        " request TEXT NOT NULL, created TEXT NOT NULL,"
        f" paused INTEGER NOT NULL DEFAULT 0{extra});"
    )
    if row:
        values = {"phase": "'dev'", "request_hash": "'0' * 16"}
        columns_all = ["id", "kind", "request", "created", *columns]
        literals = ["'aaaaaaaaaaaa'", "'codex'", "'r'", "'2026-01-01T00:00:00+00:00'"]
        literals += [values.get(column, "NULL") for column in columns]
        db.executescript(
            f"INSERT INTO runs ({', '.join(columns_all)}) VALUES ({', '.join(literals)});"
        )
    db.commit()
    db.close()


class Trace:
    """A recorded SQL trace, with the views the checks need."""

    def __init__(self):
        self.statements = []

    def __call__(self, statement):
        self.statements.append(statement)

    def alters(self, names=PHASE_COLUMNS):
        found = []
        for statement in self.statements:
            if not statement.startswith(COLUMN):
                continue
            name = statement[len(COLUMN):].strip().split()[0]
            if name in names:
                found.append(name)
        return found

    def full_alters(self):
        return self.alters(("request_hash", *PHASE_COLUMNS))

    def took_write_lock(self):
        return any(statement.startswith("BEGIN IMMEDIATE") for statement in self.statements)


def open_store(directory):
    """Open a Store with a trace installed on its connection, and its trace."""

    trace = Trace()
    real_connect = sqlite3.connect

    def traced(*args, **kwargs):
        connection = real_connect(*args, **kwargs)
        connection.set_trace_callback(trace)
        return connection

    import unittest.mock as mock
    with mock.patch("orchestration.state.sqlite3.connect", traced):
        store = Store(directory)
    return store, trace


def pragma(store):
    return {row[1]: tuple(row)[2:5] for row in store.db.execute("PRAGMA table_info(runs)")}


def schema_sql(store, table="runs"):
    return store.db.execute(
        "SELECT sql FROM sqlite_master WHERE name = ?", (table,)
    ).fetchone()[0]


class MigrationPopulationTests(unittest.TestCase):
    """`AC-11` on the five populations, each fixture carrying at least one row."""

    def setUp(self):
        self.root = make_workspace()
        self.addCleanup(shutil.rmtree, self.root, True)

    def _population(self, name, columns):
        directory = self.root / name
        if name != "A":
            legacy_table(directory, columns)
        store, trace = open_store(directory)
        self.addCleanup(store.close)
        return store, trace

    def test_a_fresh_store_adds_no_phase_column(self):
        store, trace = self._population("A", ())
        self.assertEqual(trace.alters(), [])
        self.assertEqual(trace.full_alters(), ["request_hash"])
        # No ALTER is pending, so no write lock is taken at all.
        self.assertFalse(trace.took_write_lock(), trace.statements)

    def test_b_legacy_adds_both_columns_in_order(self):
        store, trace = self._population("B", ("request_hash",))
        self.assertEqual(trace.alters(), ["phase", "phase_source"])
        self.assertIn(COLUMN + " phase TEXT NOT NULL DEFAULT 'dev'", trace.statements)

    def test_c_phase_only_adds_the_provenance_column(self):
        store, trace = self._population("C", ("request_hash", "phase"))
        self.assertEqual(trace.alters(), ["phase_source"])
        run = store.run("aaaaaaaaaaaa")
        self.assertEqual((run["phase"], run["phase_source"]), ("dev", "unrecorded"))

    def test_d_pre_v16_adds_request_hash_then_both_phase_columns(self):
        store, trace = self._population("D", ())
        self.assertEqual(trace.full_alters(), ["request_hash", "phase", "phase_source"])

    def test_e_the_second_open_takes_no_alter_and_no_write_lock(self):
        directory = self.root / "E"
        first, _ = open_store(directory)
        first.close()
        second, trace = open_store(directory)
        self.addCleanup(second.close)
        self.assertEqual(trace.alters(), [])
        self.assertEqual(trace.full_alters(), [])
        self.assertFalse(trace.took_write_lock(), trace.statements)

    def test_the_pragma_mapping_is_identical_and_the_order_is_not(self):
        a, _ = self._population("A", ())
        b, _ = self._population("B", ("request_hash",))
        for store in (a, b):
            rows = pragma(store)
            self.assertEqual(rows["phase"], ("TEXT", 1, f"'{DEFAULT_PHASE}'"))
            self.assertEqual(rows["phase_source"], ("TEXT", 1, f"'{DEFAULT_PHASE_SOURCE}'"))
        self.assertNotEqual(list(pragma(a)), list(pragma(b)), "DB-03 stays visible")
        self.assertEqual(list(pragma(a))[:6], ["id", "kind", "request", "created", "paused", "phase"])
        self.assertEqual(list(pragma(b))[:6],
                         ["id", "kind", "request", "created", "paused", "request_hash"])

    def test_the_legacy_row_renders_the_unrecorded_marker(self):
        store, _ = self._population("B", ("request_hash",))
        # The declared fixture's state word: the approval step is current, so the
        # line carries `awaiting approval` (17), the longest of the five states.
        store.db.execute(
            "INSERT INTO steps (run_id, name, ordinal, args, status, current_attempt)"
            " VALUES ('aaaaaaaaaaaa', 'approval', 0, '[]', 'pending', NULL)"
        )
        store.db.commit()
        line = views.status_lines(store, "aaaaaaaaaaaa", recover=False)[0]
        self.assertTrue(line.endswith("  phase dev (unrecorded)"), line)
        self.assertEqual(len(line), 62, "the widest phase-bearing line")

    def test_the_signature_default_is_none(self):
        import inspect

        self.assertIsNone(inspect.signature(Store.create).parameters["phase"].default)

    def test_the_legacy_row_accepts_pause_and_refuses_a_bogus_source(self):
        store, _ = self._population("B", ("request_hash",))
        store.db.execute("UPDATE runs SET paused = 1 WHERE id = 'aaaaaaaaaaaa'")
        store.db.commit()
        with self.assertRaises(sqlite3.IntegrityError):
            store.db.execute("UPDATE runs SET phase_source = 'bogus' WHERE id = 'aaaaaaaaaaaa'")
        store.db.rollback()
        store.db.execute("UPDATE runs SET phase = 'staging' WHERE id = 'aaaaaaaaaaaa'")
        store.db.commit()
        self.assertEqual(store.run("aaaaaaaaaaaa")["phase"], "staging",
                         "the domain is unenforced at rest (DB-08)")

    def test_a_duplicate_alter_inside_one_transaction_rolls_back(self):
        # The mechanism `_migrate_phase` relies on, on a scratch table: a raise
        # inside the transaction un-does the ALTER that preceded it, which is why
        # the refusal is raised outside the transaction instead.
        store, _ = self._population("A", ())
        store.db.execute("CREATE TABLE scratch (id INTEGER)")
        store.db.commit()
        before = schema_sql(store, table="scratch")
        store.db.execute("BEGIN IMMEDIATE")
        store.db.execute("ALTER TABLE scratch ADD COLUMN phase TEXT")
        with self.assertRaises(sqlite3.OperationalError):
            store.db.execute("ALTER TABLE scratch ADD COLUMN phase TEXT")
        store.db.execute("ROLLBACK")
        self.assertEqual([row[1] for row in store.db.execute("PRAGMA table_info(scratch)")],
                         ["id"], "the first ALTER rolled back")
        self.assertEqual(schema_sql(store, table="scratch"), before)


class HalfMigrationTests(unittest.TestCase):
    """`AC-25`: the refusal is a refusal, not a lock error or a traceback."""

    def setUp(self):
        self.root = make_workspace()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.directory = self.root / ".acp-orchestrator"
        legacy_table(self.directory, ("request_hash", "phase_source"))

    def test_the_cli_prints_one_line_and_exits_one(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main_module.main(["list"], workspace=self.root)
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        lines = err.getvalue().splitlines()
        self.assertEqual(len(lines), 1, err.getvalue())
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertIn("state.sqlite3", lines[0])
        self.assertIn("phase", lines[0])
        self.assertIn("half-migration", lines[0])
        self.assertNotIn("database is locked", lines[0])
        self.assertNotIn("ProgrammingError", lines[0])
        self.assertNotIn("Traceback", lines[0])

    def test_the_file_is_untouched_and_no_lock_leaks(self):
        db = sqlite3.connect(self.directory / "state.sqlite3")
        before = db.execute("SELECT sql FROM sqlite_master WHERE name='runs'").fetchone()[0]
        before_columns = [row[1] for row in db.execute("PRAGMA table_info(runs)")]
        db.close()
        with self.assertRaises(WorkflowError):
            Store(self.directory)
        db = sqlite3.connect(self.directory / "state.sqlite3")
        after = db.execute("SELECT sql FROM sqlite_master WHERE name='runs'").fetchone()[0]
        after_columns = [row[1] for row in db.execute("PRAGMA table_info(runs)")]
        self.assertEqual(after_columns, before_columns, "no guess, no second ALTER")
        self.assertEqual(after, before)
        # The connection was closed before the raise and outside its transaction,
        # so a fresh write lock is available immediately.
        started = time.monotonic()
        db.execute("BEGIN IMMEDIATE")
        db.execute("ROLLBACK")
        self.assertLess(time.monotonic() - started, 0.1, "the refusal leaked a lock")
        db.close()

    def test_the_refusal_names_the_repair_path(self):
        with self.assertRaises(WorkflowError) as caught:
            Store(self.directory)
        message = str(caught.exception)
        self.assertIn("Restore the file from a backup, or re-create it.", message)


class FrozenSurfaceTests(unittest.TestCase):
    """`AC-33`: the invariants this landing must leave exactly where they were."""

    def test_the_agent_columns_are_unchanged(self):
        self.assertEqual(
            monitoring_gui.AGENT_COLUMNS,
            ("id", "tag", "kind", "pid", "source", "last_seen", "running", "command"),
        )

    def test_the_runs_tab_gains_no_phase_column(self):
        source = (REPO_ROOT / "orchestration" / "monitoring_gui.py").read_text(encoding="utf-8")
        self.assertIn('columns=("id", "kind", "created", "paused")', source)
        self.assertNotIn('"phase"', source)

    def test_the_console_step_set_still_excludes_gui(self):
        self.assertEqual(
            backends.ACP_COMMANDS,
            {"discover", "select", "suggest", "validate", "generate", "diff", "deploy"},
        )
        self.assertNotIn("gui", backends.ACP_COMMANDS)

    def test_the_release_authority_still_reads_v230(self):
        self.assertEqual(delivery.spec_release(str(REPO_ROOT)), "v2.3.2")

    def test_no_schema_version_pragma_is_used(self):
        for path in (REPO_ROOT / "orchestration").glob("*.py"):
            self.assertNotIn("PRAGMA user_version", path.read_text(encoding="utf-8"), path.name)

    def test_the_identity_stamp_is_one_presence_read_and_one_write(self):
        """§11.5 `R-A-26`: one `application_id` write, one presence read, no version.

        The invariant above still forbids every `PRAGMA user_version` write **and
        read** in this package; this case narrows the identity pragma instead of
        leaving it unmentioned, so a second stamp - or a stamp that replaced the
        presence read with a blind write - reddens here rather than in a reader.
        """

        source = (REPO_ROOT / "orchestration" / "state.py").read_text(encoding="utf-8")
        writes = [line for line in source.splitlines() if "PRAGMA application_id =" in line]
        reads = [line for line in source.splitlines() if "PRAGMA application_id\")" in line]
        self.assertEqual(len(writes), 1, f"one application_id write: {writes}")
        self.assertIn(f"APPLICATION_ID = 0x{state.APPLICATION_ID:X}", source,
                      "the stamp names the module constant")
        self.assertEqual(len(reads), 1, f"one presence read: {reads}")
        self.assertNotEqual(state.APPLICATION_ID, 0x41434854,
                            "the stamp must be distinct from `achat`'s identity")
        for path in (REPO_ROOT / "orchestration").glob("*.py"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("PRAGMA user_version", text, path.name)

    def test_the_check_list_is_derived_from_the_tuple(self):
        store = Store(Path(tempfile.mkdtemp(prefix="phase-check-")))
        self.addCleanup(store.close)
        self.addCleanup(shutil.rmtree, store.directory.parent, True)
        sql = schema_sql(store)
        expected = ", ".join(repr(value) for value in PHASE_SOURCES)
        self.assertIn(f"CHECK (phase_source IN ({expected}))", sql)
        self.assertNotIn("CHECK (phase IN", sql)


if __name__ == "__main__":
    unittest.main()
