"""The store gate: presence before verdict, three verdicts, fail closed (`R-OG-4.9`).

Every assertion here is paired with the control that would make it redden. The
``ENFORCED`` branch is proved on a **planted** mode, because this mount reports
``0777`` and ``0666`` and ignores ``chmod``: an honest test on this host can only
reach ``DEGRADED``, so the restrictive branch is read through the ``mode_of``
seam (`D-43`, `RS-02`), and, for `R-OG-8.3`, through a planted
``os.stat_result`` at the ``os.stat`` seam below it.
"""

import os
import sqlite3
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration.state import APPLICATION_ID, WorkflowError  # noqa: E402
from orchestration.web import gate, reader  # noqa: E402

#: The two fixtures `RG-16` and `RG-17` share with the other two tiers' items.
write_stale_wal = fixtures.write_stale_wal
census = fixtures.census

#: SQLite's own journal header magic, so the hot-journal fixture is an image of
#: the file a writer leaves behind and not an arbitrary blob.
JOURNAL_MAGIC = b"\xd9\xd5\x05\xf9\x20\xa1\x63\xd7"


def write_hot_journal(root):
    """Lay a journal sidecar beside the state file, as an unfinished writer does."""

    sidecar = Path(root) / gate.JOURNAL_SIDECAR
    sidecar.write_bytes(JOURNAL_MAGIC + b"\0" * 8712)
    return sidecar


def plant_stat_modes(modes):
    """Patch ``os.stat`` so the named paths report the given permission bits.

    The plant is a real :class:`os.stat_result` - the file's own type, inode,
    sizes and times, with the permission bits replaced - so `gate.measure` reads
    it through the same ``stat.S_IMODE(os.stat(...).st_mode)`` it applies to the
    mount. It sits one level below the ``mode_of`` seam, which is what `R-OG-8.3`
    asks for. The returned list is appended to for every planted path, so a test
    can prove the plant was read instead of the mount's own mode.
    """

    real_stat = os.stat
    sampled = []

    def planted(path, *args, **kwargs):
        result = real_stat(path, *args, **kwargs)
        target = Path(path)
        if target not in modes:
            return result
        sampled.append(target)
        return os.stat_result(
            (
                stat.S_IFMT(result.st_mode) | modes[target],
                result.st_ino,
                result.st_dev,
                result.st_nlink,
                result.st_uid,
                result.st_gid,
                result.st_size,
                result.st_atime,
                result.st_mtime,
                result.st_ctime,
            )
        )

    return mock.patch.object(gate.os, "stat", new=planted), sampled


class GateVerdictTests(unittest.TestCase):
    """F1: a seeded root on this mount is DEGRADED, and the facts are measured."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1)

    def tearDown(self):
        self.directory.cleanup()

    def test_a_seeded_root_measures_degraded_with_its_own_modes(self):
        measured = gate.measure(self.root)
        self.assertEqual(measured.verdict, gate.DEGRADED)
        self.assertEqual(measured.facts["directory_mode"], gate.mode_of(self.root))
        self.assertEqual(measured.facts["file_mode"], gate.mode_of(self.root / "state.sqlite3"))

    def test_a_restrictive_mode_is_the_enforced_branch(self):
        with mock.patch.object(
            gate, "mode_of", side_effect=lambda path: 0o700 if path == self.root else 0o600
        ):
            measured = gate.measure(self.root)
        self.assertEqual(measured.verdict, gate.ENFORCED)
        # The control: the same store without the plant is DEGRADED, so the
        # assertion above is reading the planted mode and not the mount.
        self.assertEqual(gate.measure(self.root).verdict, gate.DEGRADED)

    def test_a_planted_stat_result_widens_the_refusal_and_narrows_to_enforced(self):
        """`R-OG-8.3`: the verdict is drawn from the ``os.stat`` the gate calls.

        The item above moves ``gate.mode_of``; this one moves ``os.stat`` itself,
        below that seam, and hands back a real :class:`os.stat_result`. The
        widened plant - one group bit over this mount's own owner bits - measures
        ``DEGRADED`` and makes the refusal limb redden, and the narrow plant
        beside it stays ``ENFORCED`` and admitted, so neither half is reading the
        mount's ``0777``/``0666``.
        """

        state_file = self.root / gate.STATE_FILE_NAME
        owner_only = gate.GROUP_AND_OTHER_BITS
        widened = {
            self.root: (gate.mode_of(self.root) & ~owner_only) | 0o040,
            state_file: (gate.mode_of(state_file) & ~owner_only) | 0o040,
        }

        patcher, sampled = plant_stat_modes(widened)
        with patcher:
            measured = gate.measure(self.root)
        self.assertEqual(
            set(sampled),
            {self.root, state_file},
            "the gate must read the planted stat results, or this item proves nothing",
        )
        self.assertEqual(
            (measured.facts["directory_mode"], measured.facts["file_mode"]),
            (widened[self.root], widened[state_file]),
            "the measured facts are the planted modes, not the mount's",
        )
        self.assertEqual(measured.verdict, gate.DEGRADED)
        with self.assertRaises(gate.GateError) as refused:
            gate.admit(measured, allow_degraded=False)
        self.assertIn(gate.DEGRADED_ENV, str(refused.exception))
        self.assertTrue(gate.admit(measured, allow_degraded=True))

        narrow = {
            self.root: widened[self.root] & ~owner_only,
            state_file: widened[state_file] & ~owner_only,
        }
        patcher, sampled = plant_stat_modes(narrow)
        with patcher:
            measured = gate.measure(self.root)
        self.assertEqual(set(sampled), {self.root, state_file})
        self.assertEqual(
            (measured.facts["directory_mode"], measured.facts["file_mode"]),
            (narrow[self.root], narrow[state_file]),
            "the narrow plant is the mode the gate measured",
        )
        self.assertEqual(measured.verdict, gate.ENFORCED)
        self.assertTrue(gate.admit(measured, allow_degraded=False))

        # The honest read of the mount, once the plant is gone, is unchanged.
        self.assertEqual(gate.measure(self.root).verdict, gate.DEGRADED)

    def test_an_absent_root_is_unmeasured_and_never_admitted(self):
        absent = Path(self.directory.name) / "never-created"
        measured = gate.measure(absent)
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        with self.assertRaises(gate.GateError):
            gate.admit(measured, allow_degraded=True)
        self.assertNotIn(str(absent), measured.reason)

    def test_an_absent_state_file_is_unmeasured(self):
        (self.root / "state.sqlite3").unlink()
        measured = gate.measure(self.root)
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        with self.assertRaises(gate.GateError):
            gate.admit(measured, allow_degraded=True)

    def test_the_application_id_is_read_through_one_encoded_uri(self):
        """`RG-09`, `RS-138`: `read_only_uri` is the tree's one `file:` constructor.

        With the unencoded form SQLite read a `#` in the root's path as a fragment
        start, `?mode=ro` moved into the fragment, the open defaulted to
        read-write-create, and this module created a zero-byte file at the
        truncated prefix.
        """

        root = Path(self.directory.name) / "wei#rd"
        root.mkdir()
        state_file = root / "state.sqlite3"
        seeded = Path(self.directory.name) / "seeded"
        seeder.seed(seeded, runs=1, running=False, questions=False)
        state_file.write_bytes((seeded / "state.sqlite3").read_bytes())
        self.assertNotIn("#", gate.read_only_uri(state_file))
        self.assertEqual(gate.application_id_of(state_file), APPLICATION_ID)
        self.assertFalse((Path(self.directory.name) / "wei").exists())
        self.assertEqual(gate.measure(root).verdict, gate.DEGRADED)

    def test_an_unstamped_file_is_unmeasured_and_a_stamped_one_is_not(self):
        unstamped = Path(self.directory.name) / "other" / "state.sqlite3"
        unstamped.parent.mkdir()
        connection = sqlite3.connect(unstamped)
        connection.execute("CREATE TABLE runs (id TEXT)")
        connection.commit()
        connection.close()
        measured = gate.measure(unstamped.parent)
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        self.assertEqual(gate.application_id_of(unstamped), 0)

        # Positive control: the seeded store carries the console's application id,
        # so the same measurement returns it rather than a zero.
        self.assertEqual(gate.application_id_of(self.root / "state.sqlite3"), APPLICATION_ID)


class GateAdmissionTests(unittest.TestCase):
    """F2/F5: the opt-in admits exactly DEGRADED, and exactly the literal 1."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1)
        self.degraded = gate.measure(self.root)

    def tearDown(self):
        self.directory.cleanup()

    def test_degraded_is_refused_without_the_opt_in_and_admitted_with_it(self):
        with self.assertRaises(gate.GateError) as refused:
            gate.admit(self.degraded, allow_degraded=False)
        self.assertNotIn(str(self.root), str(refused.exception))
        self.assertIn(gate.DEGRADED_ENV, str(refused.exception))
        self.assertTrue(gate.admit(self.degraded, allow_degraded=True))

    def test_enforced_needs_no_opt_in(self):
        enforced = gate.Gate(self.root, gate.ENFORCED, facts={})
        self.assertTrue(gate.admit(enforced, allow_degraded=False))

    def test_the_flag_admits_only_the_literal_one(self):
        self.assertTrue(gate.allow_degraded({gate.DEGRADED_ENV: "1"}))
        self.assertFalse(gate.allow_degraded({}))
        for value in ("0", "true", "yes", "", " 1", "1 ", "2"):
            with self.subTest(value=value):
                with self.assertRaises(gate.GateError):
                    gate.allow_degraded({gate.DEGRADED_ENV: value})

    def test_the_verbose_flag_admits_only_the_literal_one(self):
        self.assertTrue(gate.verbose({gate.VERBOSE_ENV: "1"}))
        self.assertFalse(gate.verbose({}))
        with self.assertRaises(gate.GateError):
            gate.verbose({gate.VERBOSE_ENV: "on"})

    def test_a_refusal_is_one_fixed_sentence_with_no_value_in_it(self):
        for value in ("0.0.0.0", "::", "example.test", "10.0.0.1"):
            with self.subTest(value=value):
                with self.assertRaises(gate.GateError) as refused:
                    gate.bind_address({gate.BIND_ENV: value})
                self.assertNotIn(value, str(refused.exception))


class UnclosedWriterTests(unittest.TestCase):
    """`F10`/`F12`: a hot journal and a held lock each fail closed, and say so.

    Both fixtures are paired with the control that makes them readable: the same
    store without the sidecar, and the same store once the writer released it,
    measures `DEGRADED` again - so neither assertion is reading the mount.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1)
        self.state_file = self.root / "state.sqlite3"

    def tearDown(self):
        self.directory.cleanup()

    def test_a_hot_journal_is_unmeasured_with_its_own_reason(self):
        sidecar = write_hot_journal(self.root)
        measured = gate.measure(self.root)
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        self.assertEqual(measured.reason, gate.REFUSAL_HOT_JOURNAL)
        self.assertNotEqual(measured.reason, gate.REFUSAL_UNSTAMPED, "a refusal names its own cause")
        self.assertNotIn(str(self.root), measured.reason)
        with self.assertRaises(gate.GateError) as refused:
            gate.admit(measured, allow_degraded=True)
        self.assertIn("hot journal", str(refused.exception))

        # The control: the same store without the sidecar is DEGRADED and admitted.
        sidecar.unlink()
        self.assertEqual(gate.measure(self.root).verdict, gate.DEGRADED)

    def test_an_empty_sidecar_is_not_a_hot_journal(self):
        """A zero-byte sidecar is a clean writer's leftover, and is not refused."""

        (self.root / gate.JOURNAL_SIDECAR).write_bytes(b"")
        self.assertEqual(gate.measure(self.root).verdict, gate.DEGRADED)
        write_hot_journal(self.root)
        self.assertEqual(gate.measure(self.root).verdict, gate.UNMEASURED)

    def test_a_writer_past_busy_timeout_is_unmeasured_and_named_locked(self):
        digest = self.state_file.read_bytes()
        writer = sqlite3.connect(self.state_file, timeout=gate.BUSY_TIMEOUT_SECONDS)
        writer.execute("BEGIN EXCLUSIVE")
        try:
            measured = gate.measure(self.root)
        finally:
            writer.rollback()
            writer.close()
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        self.assertEqual(measured.reason, gate.REFUSAL_LOCKED)
        self.assertNotEqual(measured.reason, gate.REFUSAL_UNSTAMPED, "locked is not unstamped")
        self.assertNotEqual(measured.reason, gate.REFUSAL_ABSENT)
        self.assertNotIn(str(self.root), measured.reason)
        with self.assertRaises(gate.GateError) as refused:
            gate.admit(measured, allow_degraded=True)
        self.assertIn("held by a writer", str(refused.exception))

        # Two controls: the released store measures again, and the fixture moved
        # no byte of it.
        self.assertEqual(gate.measure(self.root).verdict, gate.DEGRADED)
        self.assertEqual(self.state_file.read_bytes(), digest)


class SidecarRefusalTests(unittest.TestCase):
    """`RG-16`: a stale `-wal` or `-shm` is refused **before** any open, and creates nothing.

    Measured before this check: a 256-byte `-wal` beside a `delete`-mode store
    passed the header limb (the header still reads `1`/`1`), the `mode=ro` open
    promoted the connection to WAL because of the leftover file, and SQLite wrote
    a 32 768-byte `-shm` - on the gate, in the opener, in the write service and in
    the confirmed dry run. The census is the **whole root**, so a created sidecar
    is exactly what reddens it; the shipped item it replaces unlinked the sidecar
    first and could not see the byte.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)

    def tearDown(self):
        self.directory.cleanup()

    def test_a_stale_wal_is_refused_by_the_gate_and_creates_no_byte(self):
        sidecar = write_stale_wal(self.root)
        before = census(self.root)
        self.assertEqual(gate.probe_refusal(self.root), gate.PROBE_UNFINISHED_WAL)
        self.assertEqual(census(self.root), before, "the probe created a sidecar")
        measured = gate.measure(self.root)
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        self.assertEqual(measured.reason, gate.REFUSAL_UNFINISHED_WAL)
        self.assertNotIn(str(self.root), measured.reason)
        self.assertEqual(census(self.root), before, "the gate created a sidecar")

        # The control: the same store is served once the abandoned file is gone.
        sidecar.unlink()
        self.assertIsNone(gate.probe_refusal(self.root))
        self.assertEqual(gate.measure(self.root).verdict, gate.DEGRADED)

    def test_a_non_empty_shm_alone_names_the_wal_index_and_not_the_journal(self):
        """`RG-25`: three sidecars, three causes, and the wal-index is derived state.

        Measured before this check: a healthy `delete`-mode store carrying nothing
        but a 32 768-byte `-shm` answered `hot-journal` - a transaction the file
        cannot hold, since a wal-index carries no frame - and the same root was
        served before the sidecar limb widened. The refusal stands while `RD-147`'s
        limb does (`RS-171`); what is asserted here is the *cause* and that the
        three names do not collapse into one reason, which is `R-OG-4.9`'s wording.
        """

        sidecar = Path(self.root) / gate.SHM_SIDECAR
        sidecar.write_bytes(b"\0" * 32768)
        store_before = self.root.joinpath(gate.STATE_FILE_NAME).read_bytes()
        before = census(self.root)
        self.assertEqual(gate.probe_refusal(self.root), gate.PROBE_STALE_WAL_INDEX)
        self.assertNotEqual(gate.probe_refusal(self.root), gate.PROBE_HOT_JOURNAL)
        measured = gate.measure(self.root)
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        self.assertEqual(measured.reason, gate.REFUSAL_STALE_WAL_INDEX)
        self.assertNotIn("journal", measured.reason.lower())
        self.assertIn("wal-index", measured.reason)
        self.assertEqual(census(self.root), before)
        self.assertEqual(self.root.joinpath(gate.STATE_FILE_NAME).read_bytes(), store_before)
        sidecar.unlink()
        self.assertIsNone(gate.probe_refusal(self.root))

    def test_the_collapsed_cause_is_what_reddens_the_wal_index_item(self):
        """The plant for `RG-25`: the pre-fix tuple named all three a hot journal.

        Without it the item above would only be reading a constant. Patched back to
        the three-to-one collapse, the very argument that is refused above is
        reported as an unfinished transaction again.
        """

        sidecar = Path(self.root) / gate.SHM_SIDECAR
        sidecar.write_bytes(b"\0" * 32768)
        collapsed = (
            (gate.JOURNAL_SIDECAR, gate.PROBE_HOT_JOURNAL),
            (gate.WAL_SIDECAR, gate.PROBE_HOT_JOURNAL),
            (gate.SHM_SIDECAR, gate.PROBE_HOT_JOURNAL),
        )
        with mock.patch.object(gate, "SIDECAR_CAUSES", collapsed):
            self.assertEqual(gate.probe_refusal(self.root), gate.PROBE_HOT_JOURNAL)
            self.assertNotEqual(gate.probe_refusal(self.root), gate.PROBE_STALE_WAL_INDEX)

    def test_a_zero_length_wal_is_not_an_unfinished_writer(self):
        """The limb is *non-empty*, so a clean writer's empty leftover is tolerated."""

        empty = Path(self.root) / gate.WAL_SIDECAR
        empty.write_bytes(b"")
        self.assertIsNone(gate.probe_refusal(self.root))
        self.assertEqual(gate.measure(self.root).verdict, gate.DEGRADED)
        write_stale_wal(self.root)
        self.assertEqual(gate.probe_refusal(self.root), gate.PROBE_UNFINISHED_WAL)


class SchemaForgeryTests(unittest.TestCase):
    """`RG-17`: a table *name* is not the console's `runs`, and a forgery gains no byte.

    Measured before this check: `PRAGMA application_id=<console id>; CREATE TABLE
    runs (tag TEXT)` satisfied both tiers, `gate.measure` answered `DEGRADED`, and
    the confirmed dry run grew the file 8 192 -> 86 016 bytes and 1 -> 10 tables.
    The limb is now the console's own `runs` column set, so the forgery answers
    `no-schema`; the paired control below proves the limb is a **column set** and
    not the whole schema, which is what keeps the drifted-store plant (`TS-5-01`)
    reachable.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "forged"
        self.root.mkdir()
        self.state_file = self.root / gate.STATE_FILE_NAME
        connection = sqlite3.connect(self.state_file)
        try:
            connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
            connection.execute("CREATE TABLE runs (tag TEXT)")
            connection.commit()
        finally:
            connection.close()

    def tearDown(self):
        self.directory.cleanup()

    def tables(self):
        connection = sqlite3.connect(gate.read_only_uri(self.state_file), uri=True)
        try:
            return sorted(
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            )
        finally:
            connection.close()

    def test_a_forged_runs_column_set_is_refused_and_moves_no_byte(self):
        digest = self.state_file.read_bytes()
        before = census(self.root)
        self.assertEqual(gate.probe_refusal(self.root), gate.PROBE_NO_SCHEMA)
        self.assertEqual((self.state_file.read_bytes(), census(self.root)), (digest, before))
        measured = gate.measure(self.root)
        self.assertEqual(measured.verdict, gate.UNMEASURED)
        self.assertEqual(measured.reason, gate.REFUSAL_NOT_A_STORE)
        self.assertEqual(self.tables(), ["runs"], "a refusal path wrote a schema")
        self.assertEqual(self.state_file.read_bytes(), digest)

    def test_a_drifted_runs_table_still_passes_the_limb(self):
        """The control: `kind` may be missing, so the read path still has its plant."""

        table = Path(self.directory.name) / "drifted"
        seeder.seed(table, runs=1, running=False, questions=False)
        connection = sqlite3.connect(table / gate.STATE_FILE_NAME)
        try:
            connection.execute("ALTER TABLE runs DROP COLUMN kind")
            connection.commit()
        finally:
            connection.close()
        self.assertIsNone(gate.probe_refusal(table), "a drifted store is not a forgery")
        self.assertEqual(gate.measure(table).verdict, gate.DEGRADED)

    def test_a_forged_file_is_refused_by_every_tier(self):
        digest = self.state_file.read_bytes()
        with self.assertRaises(WorkflowError):
            reader.ReadOnlyStore(self.root)
        self.assertEqual(self.state_file.read_bytes(), digest)


class PercentPathTests(unittest.TestCase):
    """`RG-22`: a `%` in the root's own path is percent-*encoded*, not decoded.

    The URI hazard the one constructor closes is percent-decoding, and only `#`
    carried items until now. `Path.as_uri` encodes the `%` of `pct%2froot` as
    `%25`, so SQLite reads one file whose name carries the literal `%2f` instead
    of a path that walks into a subdirectory.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.directory.cleanup()

    def test_a_percent_bearing_root_is_read_and_creates_no_byte(self):
        root = Path(self.directory.name) / "pct%2froot"
        root.mkdir()
        seeded = Path(self.directory.name) / "seeded"
        seeder.seed(seeded, runs=1, running=False, questions=False)
        state_file = root / gate.STATE_FILE_NAME
        state_file.write_bytes((seeded / gate.STATE_FILE_NAME).read_bytes())
        before = sorted(path.name for path in Path(self.directory.name).iterdir())
        uri = gate.read_only_uri(state_file)
        self.assertIn("%252f", uri, uri)
        self.assertEqual(gate.application_id_of(state_file), APPLICATION_ID)
        self.assertEqual(gate.measure(root).verdict, gate.DEGRADED)
        self.assertEqual(
            sorted(path.name for path in Path(self.directory.name).iterdir()),
            before,
            "the open created an entry outside the named root",
        )


class BindAddressTests(unittest.TestCase):
    """F7: the address is a module literal; the variable can only take it away."""

    def test_unset_and_loopback_keep_the_literal(self):
        self.assertEqual(gate.bind_address({}), gate.HOST_ADDRESS)
        self.assertEqual(gate.bind_address({gate.BIND_ENV: "127.0.0.1"}), "127.0.0.1")

    def test_any_other_value_is_refused_before_any_bind(self):
        for value in ("0.0.0.0", "localhost", "127.0.0.1:8080", " 127.0.0.1"):
            with self.subTest(value=value):
                with self.assertRaises(gate.GateError):
                    gate.bind_address({gate.BIND_ENV: value})

    def test_a_gate_error_is_a_workflow_error(self):
        self.assertTrue(issubclass(gate.GateError, WorkflowError))


if __name__ == "__main__":
    unittest.main()
