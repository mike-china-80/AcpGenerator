"""The state root: its schema, identity gate, ranking, paths and reader boundary.

Proved directly against the modules and without a subprocess:

- the ``attempts`` table is exactly the ruled column set and types and carries no
  stored ordinal, and it owns the ``attempts_step`` index (plan section 5);
- the identity is ``application_id = 0x41434854`` with ``user_version = 1``, and a
  foreign, versionless or WAL-converted database is refused rather than migrated;
- the per-step ordinal is the ``ROW_NUMBER`` rank over the surviving attempts, the
  writer hands that same rank back so the transcript stem names the row, and a
  middle delete is refused by the schema's ``attempts_append_only`` trigger so no
  rank, and no stem, can ever be re-attributed (R26);
- step names that differ only by case are refused at ``create()`` with a coded
  error (R25), and every unsafe path component is refused before a file exists
  (R13);
- a reader reads every verb, refuses its own write, and leaves the pinned set -
  the state database, the journal, the transcripts tree - byte-identical with an
  unchanged entry set and unchanged directory mtimes (R4);
- the status query plans as one covering-index search with no temporary B-tree
  (G38);
- :func:`measure_permissions` returns the three ruled verdicts by ``stat`` alone
  (R5), :func:`is_uncertain` answers at 899, 900 and 901 seconds (R43), and a state
  root whose name contains ``#`` is still read (R3).

Every state root is a temporary directory and nothing is written into the
repository. The permission verdict is ``DEGRADED`` by definition on ``win32``
(plan section 5), so the ``ENFORCED`` and ``UNMEASURED`` rows are skipped there
rather than asserted. Raw SQL appears only to inspect the schema, to write the
identity pragmas, to attempt the middle delete of R26 and to prove the reader's
``query_only``; every fixture is seeded through the product writer.
"""

from contextlib import closing
from datetime import datetime, timedelta, timezone
import hashlib
import inspect
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest

from achat import errors
from achat.monitoring import record, state, transcripts, views

import support.seed as seed

WIN32 = os.name == "nt"
REPO_ROOT = Path(__file__).resolve().parent.parent
JOURNAL_NAME = state.DB_NAME + "-journal"

RULED_ATTEMPT_COLUMNS = (
    ("id", "INTEGER", 0, 1),
    ("run_id", "TEXT", 1, 0),
    ("step", "TEXT", 1, 0),
    ("status", "TEXT", 1, 0),
    ("started", "TEXT", 1, 0),
    ("finished", "TEXT", 0, 0),
    ("thread_id", "TEXT", 0, 0),
    ("turn_id", "TEXT", 0, 0),
    ("result", "TEXT", 0, 0),
)

UNSAFE_COMPONENTS = ("..", ".", "", " ", "CON", "con", "a.", "a" * 65, "../etc", "a b")
SAFE_COMPONENTS = ("Fetch", "a" * 64, "run-1.2", "A_b-c")

POSIX_ONLY = (
    "a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition"
)


def connect(root):
    """A read-write connection for schema, identity and the R26 delete only."""

    return sqlite3.connect(str(state.database_path(root)))


def ranks(root, run_id, step):
    """The ``(attempt id, rank)`` pairs the reader reports for one step."""

    with record.store_factory(root, read_only=True) as reader:
        return [(int(row["id"]), int(row["ordinal"])) for row in reader.attempts(run_id, step)]


def triggers(root):
    """The trigger names of the state database, read through a raw connection."""

    with closing(connect(root)) as connection:
        return [
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'trigger' ORDER BY name"
            )
        ]


def pinned(root):
    """The ``(entries, digests, directory mtimes)`` of a state root (R4)."""

    entries = set()
    digests = {}
    mtimes = {}
    for path in sorted(Path(root).rglob("*")):
        relative = path.relative_to(root).as_posix()
        entries.add(relative)
        if path.is_dir():
            mtimes[relative] = path.stat().st_mtime_ns
        elif path.is_file():
            digests[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return entries, digests, mtimes


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.root = seed.new_root()
        self.run_id = seed.seed_run(self.root)
        seed.seed_attempt(self.root, self.run_id, "Fetch", status="passed", result="done")

    def test_the_attempts_table_is_exactly_the_ruled_column_set(self):
        with closing(connect(self.root)) as connection:
            columns = tuple(
                (row[1], row[2], row[3], row[5])
                for row in connection.execute("PRAGMA table_info(attempts)")
            )
        self.assertEqual(columns, RULED_ATTEMPT_COLUMNS)

    def test_the_attempts_table_carries_no_stored_ordinal(self):
        with closing(connect(self.root)) as connection:
            names = [row[1] for row in connection.execute("PRAGMA table_info(attempts)")]
        self.assertNotIn("ordinal", names, "the ordinal is derived by ROW_NUMBER, never stored")
        self.assertEqual(names.count("id"), 1)

    def test_the_step_index_is_a_plain_index_on_run_step_and_id(self):
        with closing(connect(self.root)) as connection:
            indexes = {
                row[1]: row
                for row in connection.execute("PRAGMA index_list(attempts)")
            }
            self.assertIn("attempts_step", indexes)
            self.assertEqual(int(indexes["attempts_step"][2]), 0, "the index is not unique")
            columns = [row[2] for row in connection.execute("PRAGMA index_info(attempts_step)")]
        self.assertEqual(columns, ["run_id", "step", "id"])


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.root = seed.new_root()
        self.run_id = seed.seed_run(self.root)

    def test_the_writer_stamps_the_ruled_identity(self):
        with closing(connect(self.root)) as connection:
            application_id = connection.execute("PRAGMA application_id").fetchone()[0]
            user_version = connection.execute("PRAGMA user_version").fetchone()[0]
            journal_mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
        self.assertEqual(state.APPLICATION_ID, 0x41434854)
        self.assertEqual(application_id, 0x41434854)
        self.assertEqual(user_version, 1)
        self.assertEqual(str(journal_mode).lower(), "delete")

    def test_a_foreign_application_id_is_refused_and_not_migrated(self):
        with closing(connect(self.root)) as connection:
            connection.execute("PRAGMA application_id = 7")
            connection.commit()
        with self.assertRaises(errors.StoreError):
            record.store_factory(self.root, read_only=True)
        with self.assertRaises(errors.StoreError):
            record.store_factory(self.root)
        with closing(connect(self.root)) as connection:
            self.assertEqual(connection.execute("PRAGMA application_id").fetchone()[0], 7)

    def test_another_user_version_is_refused_and_not_migrated(self):
        with closing(connect(self.root)) as connection:
            connection.execute("PRAGMA user_version = 2")
            connection.commit()
        with self.assertRaises(errors.StoreError):
            record.store_factory(self.root, read_only=True)
        with closing(connect(self.root)) as connection:
            self.assertEqual(connection.execute("PRAGMA user_version").fetchone()[0], 2)

    def test_a_wal_converted_database_is_refused(self):
        with closing(connect(self.root)) as connection:
            self.assertEqual(connection.execute("PRAGMA journal_mode = WAL").fetchone()[0], "wal")
        with self.assertRaises(errors.StoreError):
            record.store_factory(self.root, read_only=True)
        with closing(connect(self.root)) as connection:
            self.assertEqual(
                connection.execute("PRAGMA journal_mode").fetchone()[0].lower(),
                "wal",
                "a refusing reader never converts the file back",
            )

    def test_a_database_without_identity_is_refused(self):
        root = seed.new_root()
        with closing(sqlite3.connect(str(state.database_path(root)))) as connection:
            connection.execute("CREATE TABLE foreign_table (value TEXT)")
            connection.commit()
        with self.assertRaises(errors.StoreError):
            record.store_factory(root, read_only=True)


class RankingTests(unittest.TestCase):
    """R26: the ordinal is the rank of the surviving rows, and no slot is freed."""

    def setUp(self):
        self.root = seed.new_root()
        self.run_id = seed.seed_run(self.root)
        self.attempts = [
            seed.seed_attempt(self.root, self.run_id, "Fetch", status="passed", result=text)[0]
            for text in ("first", "second", "third")
        ]
        transcripts.capture(self.root, self.run_id, "Fetch", 1, {"text": "first"})
        transcripts.capture(self.root, self.run_id, "Fetch", 2, {"text": "second"})
        transcripts.capture(self.root, self.run_id, "Fetch", 3, {"text": "third"})

    def test_the_reader_ranks_the_attempts_in_id_order(self):
        self.assertEqual(ranks(self.root, self.run_id, "Fetch"), [(1, 1), (2, 2), (3, 3)])

    def test_a_middle_attempt_cannot_be_deleted_from_the_schema(self):
        """R26: the rank that names a transcript is stable, so attempts are append-only."""

        middle = self.attempts[1]
        with closing(connect(self.root)) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("DELETE FROM attempts WHERE id = ?", (middle,))
        self.assertEqual(
            ranks(self.root, self.run_id, "Fetch"),
            [(1, 1), (2, 2), (3, 3)],
            "a refused delete leaves every rank, and so every transcript stem, in place",
        )
        self.assertTrue(
            transcripts.transcript_path(self.root, self.run_id, "Fetch", 3).exists(),
            "the third attempt keeps the file named after its own rank",
        )

    def test_a_retry_after_a_refused_delete_takes_a_fresh_stem(self):
        survivor = transcripts.transcript_path(self.root, self.run_id, "Fetch", 3)
        before = survivor.read_bytes()
        with closing(connect(self.root)) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("DELETE FROM attempts WHERE id = ?", (self.attempts[1],))
        with record.store_factory(self.root) as store:
            _attempt_id, ordinal = store.start_attempt(self.run_id, "Fetch")
        self.assertEqual(ordinal, 4, "the new attempt never re-uses a surviving rank")
        transcripts.capture(self.root, self.run_id, "Fetch", ordinal, {"text": "fourth"})
        self.assertEqual(survivor.read_bytes(), before, "the survivor keeps its own file")
        self.assertNotEqual(
            transcripts.transcript_path(self.root, self.run_id, "Fetch", ordinal),
            survivor,
            "a later attempt never appends to a re-attributed stem",
        )

    def test_the_writer_restores_the_trigger_on_a_store_written_before_it(self):
        """A store created by an earlier build carries the table but not the trigger."""

        with closing(connect(self.root)) as connection:
            connection.execute("DROP TRIGGER attempts_append_only")
            connection.commit()
        with record.store_factory(self.root, read_only=True, allow_recovery=True):
            pass
        self.assertEqual(triggers(self.root), [], "a reader never creates the object")
        with record.store_factory(self.root):
            pass
        self.assertEqual(triggers(self.root), [state.APPEND_ONLY_TRIGGER])
        with closing(connect(self.root)) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("DELETE FROM attempts WHERE id = ?", (self.attempts[1],))
        self.assertEqual(
            ranks(self.root, self.run_id, "Fetch"), [(1, 1), (2, 2), (3, 3)]
        )

    def test_the_writer_refuses_an_occupied_stem_it_did_not_create(self):
        """A store perturbed by a tool that drops the trigger is still contained."""

        with closing(connect(self.root)) as connection:
            connection.execute("DROP TRIGGER attempts_append_only")
            connection.execute(
                "DELETE FROM attempts WHERE id = (SELECT MIN(id) FROM attempts)"
            )
            connection.commit()
        orphan = transcripts.transcript_path(self.root, self.run_id, "Fetch", 2)
        before = orphan.read_bytes()
        with record.store_factory(self.root) as store:
            with self.assertRaises(errors.StoreError):
                store.start_attempt(self.run_id, "Fetch")
            rows = store.db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
        self.assertEqual(rows, 2, "the refused insert wrote no row")
        self.assertEqual(orphan.read_bytes(), before, "the orphan is never appended to")

    def test_the_writer_hands_back_the_rank_that_names_the_transcript(self):
        with record.store_factory(self.root) as store:
            attempt_id, ordinal = store.start_attempt(self.run_id, "Fetch")
        reported = dict(ranks(self.root, self.run_id, "Fetch"))[attempt_id]
        self.assertEqual(
            ordinal,
            reported,
            "the ordinal the writer returns must be the rank the reader reports",
        )

    def test_a_capture_targets_the_newest_rank_and_never_appends_to_an_earlier_file(self):
        first = transcripts.transcript_path(self.root, self.run_id, "Fetch", 1)
        before = first.read_bytes()
        with record.store_factory(self.root) as store:
            _attempt_id, ordinal = store.start_attempt(self.run_id, "Fetch")
        transcripts.capture(self.root, self.run_id, "Fetch", ordinal, {"text": "fourth"})
        self.assertEqual(first.read_bytes(), before, "attempt 1 keeps its own transcript")
        written = transcripts.transcript_path(self.root, self.run_id, "Fetch", ordinal)
        self.assertTrue(written.is_file())
        self.assertNotEqual(written, first, "a later attempt never appends to an earlier stem")


class AppendOnlyInstallationTests(unittest.TestCase):
    """The creation path installs the trigger, not the next open (review finding D1).

    The row must create the store and use it in one writer session: seeding first
    and reopening afterwards proves nothing, because the reopen path re-asserts
    the object on a store that never had it.
    """

    def test_a_store_created_now_carries_the_trigger_in_the_same_process(self):
        root = seed.new_root()
        with record.store_factory(root) as store:  # the first open is the creation
            with closing(connect(root)) as other:
                self.assertEqual(
                    [
                        row[0]
                        for row in other.execute(
                            "SELECT name FROM sqlite_master WHERE type = 'trigger'"
                        )
                    ],
                    [state.APPEND_ONLY_TRIGGER],
                    "creation installs the trigger, and not only the next writer open",
                )
            run_id = store.create_run("purchase", "buy a kettle", ["Fetch"])
            store.start_attempt(run_id, "Fetch")
            with self.assertRaises(sqlite3.IntegrityError):
                store.db.execute("DELETE FROM attempts")
            self.assertEqual(
                store.db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0], 1
            )


class PathSafetyTests(unittest.TestCase):
    """R13: an unsafe component is refused before anything is created."""

    def setUp(self):
        self.root = seed.new_root()
        self.run_id = seed.seed_run(self.root)

    def test_every_unsafe_component_is_refused_with_a_coded_error(self):
        for value in UNSAFE_COMPONENTS:
            with self.subTest(component=value):
                with self.assertRaises(errors.AchatError) as caught:
                    state.validate_component(value, "step name")
                self.assertIsInstance(caught.exception, errors.PathError)
                self.assertEqual(caught.exception.code, errors.PathError.default_code)
                self.assertEqual(caught.exception.exit_code, errors.EXIT_FAILURE)
                self.assertTrue(caught.exception.code, "a refusal is never an uncoded exception")

    def test_a_safe_component_is_accepted_unchanged(self):
        for value in SAFE_COMPONENTS:
            with self.subTest(component=value):
                self.assertEqual(state.validate_component(value, "step name"), value)

    def test_a_refused_component_creates_no_file(self):
        empty = seed.new_root()
        for value in UNSAFE_COMPONENTS:
            with self.subTest(component=value):
                with self.assertRaises(errors.AchatError):
                    transcripts.transcript_path(empty, value, "Fetch", 1, create=True)
                with self.assertRaises(errors.AchatError):
                    transcripts.transcript_path(empty, self.run_id, value, 1, create=True)
                with self.assertRaises(errors.AchatError):
                    transcripts.transcript_path(empty, self.run_id, "Fetch", value, create=True)
        self.assertEqual(sorted(path.name for path in empty.iterdir()), [])

    def test_create_refuses_an_unsafe_step_name_before_it_inserts_a_run(self):
        root = seed.new_root()
        with record.store_factory(root) as store:
            with self.assertRaises(errors.AchatError):
                store.create_run("purchase", "buy a kettle", ["Fetch", ".."])
            remaining = store.db.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
        self.assertEqual(remaining, 0, "a refused create leaves no half-written run")

    def test_create_refuses_step_names_that_differ_only_by_case(self):
        root = seed.new_root()
        with record.store_factory(root) as store:
            with self.assertRaises(errors.AchatError) as caught:
                store.create_run("purchase", "buy a kettle", ["Fetch", "fetch"])
            self.assertIsInstance(caught.exception, errors.AchatError)
            self.assertTrue(caught.exception.code)
            self.assertEqual(caught.exception.exit_code, errors.EXIT_FAILURE)
            remaining = store.db.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
        self.assertEqual(remaining, 0)


class ReaderBoundaryTests(unittest.TestCase):
    """R4: a reader reads and never writes."""

    def setUp(self):
        self.root = seed.new_root()
        self.run_id = seed.seed_run(self.root, steps=("Fetch", "Parse"))
        seed.seed_attempt(
            self.root,
            self.run_id,
            "Fetch",
            status="passed",
            result="one kettle",
            transcript=[{"dir": "out", "text": "captured"}],
        )
        seed.seed_attempt(self.root, self.run_id, "Fetch", status="running")
        with record.store_factory(self.root) as store:
            store.start_attempt(self.run_id, "Parse")
            store.issue_token("digest", self.run_id, "stop")

    def test_a_reader_answers_every_read_verb(self):
        with record.store_factory(self.root, read_only=True) as reader:
            self.assertEqual([row["id"] for row in reader.runs()], [self.run_id])
            self.assertEqual(reader.run(self.run_id)["kind"], "purchase")
            self.assertEqual([row["name"] for row in reader.steps(self.run_id)], ["Fetch", "Parse"])
            rows = reader.status_rows(self.run_id)
            self.assertEqual([row["step"] for row in rows], ["Fetch", "Parse"])
            self.assertEqual(int(rows[0]["ordinal"]), 2)
            self.assertEqual(reader.attempt_count(self.run_id, "Fetch"), 2)
            self.assertEqual(
                [int(row["ordinal"]) for row in reader.attempts(self.run_id, "Fetch")],
                [1, 2],
            )
            self.assertEqual([row["action"] for row in reader.tokens(self.run_id)], ["stop"])

    def test_a_reader_refuses_its_own_write(self):
        with record.store_factory(self.root, read_only=True) as reader:
            self.assertEqual(reader.db.execute("PRAGMA query_only").fetchone()[0], 1)
            with self.assertRaises(sqlite3.OperationalError):
                reader.db.execute(
                    "INSERT INTO runs (id, kind, intention, created) VALUES ('x', 'k', 'i', 'c')"
                )
        with record.store_factory(self.root, read_only=True) as reader:
            self.assertEqual(len(reader.runs()), 1)

    def test_reading_leaves_the_pinned_set_identical(self):
        before = pinned(self.root)
        self.assertIn(state.DB_NAME, before[0])
        self.assertNotIn(JOURNAL_NAME, before[0])
        self.assertTrue(
            [entry for entry in before[0] if entry.startswith(state.TRANSCRIPTS_NAME + "/")],
            "the pinned set must contain the transcripts tree",
        )
        with record.store_factory(self.root, read_only=True) as reader:
            reader.runs()
            reader.run(self.run_id)
            reader.steps(self.run_id)
            reader.status_rows(self.run_id)
            reader.attempts(self.run_id, "Fetch")
            reader.attempt_count(self.run_id, "Fetch")
            reader.tokens(self.run_id)
        after = pinned(self.root)
        self.assertEqual(after[0], before[0], "the entry set is unchanged")
        self.assertEqual(after[1], before[1], "every pinned file is byte-identical")
        self.assertEqual(after[2], before[2], "no pinned directory was touched")
        self.assertNotIn(JOURNAL_NAME, after[0])


class StatusPlanTests(unittest.TestCase):
    """G38: one covering-index search, never a scan plus a temporary B-tree."""

    def test_the_status_query_uses_the_covering_attempts_step_index(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="passed")
        seed.seed_attempt(root, run_id, "Fetch", status="running")
        placeholders = state.STATUS_QUERY.count("?")
        with closing(connect(root)) as connection:
            plan = [
                row[-1]
                for row in connection.execute(
                    "EXPLAIN QUERY PLAN " + state.STATUS_QUERY, (run_id,) * placeholders
                )
            ]
        text = " | ".join(plan)
        self.assertIn("COVERING INDEX attempts_step", text)
        self.assertNotIn("TEMP B-TREE", text)
        self.assertNotIn("SCAN attempts", text)


class PermissionTests(unittest.TestCase):
    """R5: three verdicts, decided by ``stat`` alone."""

    def test_the_verdicts_are_the_three_ruled_words(self):
        self.assertEqual(state.PERMISSIONS_ENFORCED, "ENFORCED")
        self.assertEqual(state.PERMISSIONS_DEGRADED, "DEGRADED")
        self.assertEqual(state.PERMISSIONS_UNMEASURED, "UNMEASURED")

    @unittest.skipIf(WIN32, POSIX_ONLY)
    def test_an_owner_only_root_is_enforced(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="passed", transcript=[{"text": "one"}])
        self.assertEqual(state.measure_permissions(root), state.PERMISSIONS_ENFORCED)

    def test_a_root_that_grants_group_or_other_access_is_degraded(self):
        root = seed.new_root()
        seed.seed_run(root)
        root.chmod(0o755)
        self.addCleanup(root.chmod, 0o700)
        self.assertEqual(state.measure_permissions(root), state.PERMISSIONS_DEGRADED)

    @unittest.skipIf(WIN32, POSIX_ONLY)
    def test_a_transcript_that_grants_group_access_is_degraded(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        path = seed.seed_text(root, run_id, "Fetch", 1, "one line")
        path.chmod(0o644)
        self.assertEqual(state.measure_permissions(root), state.PERMISSIONS_DEGRADED)

    @unittest.skipIf(WIN32, POSIX_ONLY)
    def test_an_absent_root_is_unmeasured(self):
        root = seed.new_root() / "absent"
        self.assertEqual(state.measure_permissions(root), state.PERMISSIONS_UNMEASURED)

    @unittest.skipIf(WIN32, POSIX_ONLY)
    def test_a_root_that_cannot_be_probed_is_unmeasured(self):
        root = seed.new_root()
        seed.seed_run(root)
        directory = seed.new_root() / "not-a-directory"
        directory.write_text("", encoding="utf-8")
        self.assertEqual(state.measure_permissions(directory), state.PERMISSIONS_UNMEASURED)
        root.chmod(0o500)
        self.addCleanup(root.chmod, 0o700)
        self.assertEqual(state.measure_permissions(root), state.PERMISSIONS_UNMEASURED)


class UncertainTests(unittest.TestCase):
    """R43: the seam answers at 899, 900 and 901 seconds, with ``now`` passed in."""

    MOMENT = datetime(2026, 3, 1, 12, 0, 0, tzinfo=timezone.utc)

    def started(self, seconds):
        return (self.MOMENT - timedelta(seconds=seconds)).isoformat(timespec="seconds")

    def test_the_threshold_is_the_named_constant_at_900_seconds(self):
        self.assertEqual(state.UNCERTAIN_AFTER_SECONDS, 900)
        default = inspect.signature(views.is_uncertain).parameters["threshold"].default
        self.assertEqual(default, state.UNCERTAIN_AFTER_SECONDS)

    def test_the_threshold_is_reached_at_exactly_900_seconds(self):
        self.assertFalse(views.is_uncertain(self.started(899), self.MOMENT))
        self.assertTrue(views.is_uncertain(self.started(900), self.MOMENT))
        self.assertTrue(views.is_uncertain(self.started(901), self.MOMENT))

    def test_a_missing_unparseable_or_future_start_is_never_uncertain(self):
        for value in (None, "", "not-a-date", "None", "2026-13-45T99:99:99+00:00"):
            with self.subTest(started=value):
                self.assertFalse(views.is_uncertain(value, self.MOMENT))
        future = (self.MOMENT + timedelta(hours=1)).isoformat(timespec="seconds")
        self.assertFalse(views.is_uncertain(future, self.MOMENT))

    def test_a_naive_start_is_read_as_utc(self):
        naive = (self.MOMENT - timedelta(seconds=900)).replace(tzinfo=None).isoformat(
            timespec="seconds"
        )
        self.assertTrue(views.is_uncertain(naive, self.MOMENT))


class UriPathTests(unittest.TestCase):
    """R3: a state root whose name contains ``#`` is still read."""

    def test_uri_path_escapes_the_directory_metacharacters(self):
        uri = state.uri_path(Path("/tmp/a#b/state.sqlite3"))
        self.assertTrue(uri.startswith("file:"))
        self.assertNotIn("#", uri)
        self.assertNotIn("?", uri)
        self.assertIn("%23", uri)
        self.assertEqual(state.uri_path(Path("/tmp/x?y/z%w")).count("%3f"), 1)
        self.assertEqual(state.uri_path(Path("/tmp/x?y/z%w")).count("%25"), 1)

    def test_a_state_root_containing_a_hash_is_read_correctly(self):
        root = Path(tempfile.mkdtemp(prefix="achat-hash-")) / "a#b"
        root.mkdir()
        root.chmod(0o700)
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="passed", result="one kettle")
        with record.store_factory(root, read_only=True) as reader:
            self.assertEqual([row["id"] for row in reader.runs()], [run_id])
            self.assertEqual(reader.run(run_id)["intention"], "buy a kettle")
            self.assertEqual(reader.attempt_count(run_id, "Fetch"), 1)
            self.assertEqual(int(reader.status_rows(run_id)[0]["ordinal"]), 1)


class IgnoreTests(unittest.TestCase):
    """R47: the state root is ignored by name, never by a file inside it."""

    def test_the_ignore_rule_names_the_state_root(self):
        lines = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        patterns = [line.strip() for line in lines if line.strip() == state.STATE_DIR_NAME + "/"]
        self.assertEqual(patterns, [".achat-cli/"])
        self.assertEqual(state.STATE_DIR_NAME, ".achat-cli")

    def test_git_ignores_the_state_database(self):
        target = f"{state.STATE_DIR_NAME}/{state.DB_NAME}"
        try:
            completed = subprocess.run(
                ["git", "check-ignore", "-v", target],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                timeout=60,
            )
        except (OSError, subprocess.SubprocessError):
            self.skipTest("git is not reachable from this interpreter")
        if completed.returncode == 128:
            self.skipTest("the tree is not a git checkout")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        source, _line, pattern = completed.stdout.split("\t")[0].split(":", 2)
        self.assertEqual(source, ".gitignore")
        self.assertEqual(pattern, state.STATE_DIR_NAME + "/")


if __name__ == "__main__":
    unittest.main()
