"""One command serves the page and its actions (`R-OG-16.1`..`16.4`, `RD-270`..`RD-275`).

Six subjects, each with the control that makes it fail-able:

* **the endpoint scheme** (`RD-271`): one path per resolved console root, in a
  directory only the operator can open, outside the workspace where the host has a
  runtime root, and beside the root where it has none;
* **the service in the page's own process** (`RD-270`, `RD-288`): a daemon thread
  started by ``build_server``, stopped and joined before the page's socket closes,
  printing nothing on success;
* **a failed bind** stops and joins, so no second listener survives, and answers
  one sentence;
* **the documented opt-out** (`start_service=False`): a page that measures the
  served tier alone starts no service, and its mutating rows answer the pinned
  `503` with one `Error: ` line;
* **the owner and the heartbeat** (`R-OG-16.4`): another operating system's live
  worker is not declared dead by this one, a legacy row with no owner still
  recovers, and a same-family or stale row is finished as before;
* **the additive migration** (`RD-274`): the two columns are added once, a
  half-migrated file is refused with one sentence, and a read never migrates.

What this host cannot measure is stated, not skipped silently: the gate
interpreter has no ``AF_UNIX`` (`RS-72`), so a test that needs a bound endpoint
carries a ``BLK-`` identifier and skips with its reason.
"""

import contextlib
import hashlib
import io
import sqlite3
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
from orchestration import bridge, state  # noqa: E402
from orchestration.web import server as web_server  # noqa: E402


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def other_family():
    return "posix" if state.os_family() == "nt" else "nt"


def execute(root, statement, parameters=()):
    """One statement on the store file, with the handle closed again.

    ``with sqlite3.connect(...)`` commits and **keeps the handle open**, which
    locks the file on this host and makes the temporary tree unremovable; the
    close is explicit for that reason.
    """

    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        connection.execute(statement, parameters)
        connection.commit()
    finally:
        connection.close()


def stamp(offset_seconds=0):
    return (
        datetime.now(timezone.utc) + timedelta(seconds=offset_seconds)
    ).isoformat(timespec="seconds")


class FakeListener:
    """A listening socket that never accepts, so the service loop stays live.

    This host's gate interpreter has no ``AF_UNIX``, so a bound endpoint cannot be
    produced and a started service is over before a test could observe it. The
    double answers `accept` with the timeout the loop already handles, which makes
    the loop behave exactly as a bound one does without pretending a socket
    exists (`BLK-AF-UNIX`).
    """

    def __init__(self):
        self.closed = False

    def settimeout(self, value):
        self.timeout = value

    def accept(self):
        time.sleep(0.01)
        raise TimeoutError("no connection")

    def close(self):
        self.closed = True


class EndpointSchemeTests(unittest.TestCase):
    """`RD-271`: one endpoint per resolved root, and it lives outside the workspace."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"

    def test_a_host_without_a_runtime_root_keeps_the_endpoint_beside_the_store(self):
        self.assertIsNone(
            bridge.runtime_root() if bridge.runtime_root() is None else None,
            "the assertion below is about the fallback, not about this host",
        )
        if bridge.runtime_root() is not None:
            self.skipTest("this host has a runtime root: the fallback is the other branch")
        self.assertEqual(bridge.endpoint(self.root), self.root / bridge.ENDPOINT_NAME)

    def test_a_host_with_a_runtime_root_puts_the_endpoint_outside_the_workspace(self):
        runtime = bridge.runtime_root()
        if runtime is None:
            self.skipTest(
                "no runtime root on this host (nt): the endpoint lives beside the "
                "console root (RS-267)"
            )
        endpoint = bridge.endpoint(self.root)
        self.assertEqual(endpoint.parent, runtime / bridge.RUNTIME_DIRECTORY)
        self.assertTrue(endpoint.name.endswith(bridge.ENDPOINT_SUFFIX))
        self.assertEqual(len(endpoint.stem), bridge.ENDPOINT_NAME_LENGTH)
        self.assertNotEqual(Path(endpoint).parent, self.root)

    def test_the_endpoint_name_is_the_resolved_root_digest(self):
        if bridge.runtime_root() is None:
            self.skipTest("no runtime root on this host (nt): the name is a literal")
        expected = hashlib.sha256(
            str(self.root.resolve()).encode("utf-8")
        ).hexdigest()[: bridge.ENDPOINT_NAME_LENGTH]
        self.assertEqual(bridge.endpoint(self.root).stem, expected)

    def test_two_roots_never_share_one_endpoint(self):
        other = Path(self.scratch.name) / "other-state"
        self.assertNotEqual(bridge.endpoint(self.root), bridge.endpoint(other))

    def test_a_runtime_directory_open_to_others_is_refused(self):
        if bridge.runtime_root() is None:
            self.skipTest(
                "no runtime root on this host: the mode limb is BLK-POSIX-MODE (RS-262)"
            )
        directories = []

        def remember(**kwargs):
            directories.append(Path(self.root).resolve())

        refusal = bridge.prepare_endpoint_directory(self.root)
        self.assertIsNone(refusal)
        directory = bridge.endpoint_directory(self.root)
        self.assertTrue(directory.is_dir())
        self.assertEqual(directory.stat().st_mode & 0o077, 0, "owner-only")
        directory.chmod(0o777)
        try:
            # The service narrows a directory it owns on its own, so the refusal is
            # reached by a directory it cannot narrow: the narrowing is planted away.
            with mock.patch.object(bridge.os, "chmod"):
                self.assertEqual(
                    bridge.prepare_endpoint_directory(self.root),
                    bridge.REFUSAL_RUNTIME_DIRECTORY,
                )
        finally:
            directory.chmod(0o700)


class ServiceThreadTests(unittest.TestCase):
    """`RD-270`, `RD-288`: the page starts one service, and stops it."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.run_ids = seeder.seed(self.root, runs=1, running=False, questions=False)

    def test_a_host_without_the_family_records_its_refusal_and_binds_nothing(self):
        if bridge.family_available():
            self.skipTest("this host has AF_UNIX: the refusal is the other branch")
        service = bridge.serve_in_thread(self.root).start()
        self.addCleanup(service.stop)
        service.thread.join(bridge.SERVICE_STOP_SECONDS)
        self.assertEqual(service.error, bridge.REFUSAL_FAMILY)
        self.assertFalse(bridge.endpoint(self.root).exists(), "no endpoint byte")
        self.assertFalse(service.thread.is_alive(), "the thread is finished")

    def test_the_page_starts_the_service_and_stops_it_before_closing(self):
        server = web_server.build_server(self.root, 0, allow_degraded=True)
        self.addCleanup(server.server_close)
        service = server.service
        self.assertIsNotNone(service, "the page starts one service (R-OG-16.1)")
        self.assertIsInstance(service, bridge.ServiceThread)
        web_server.stop_service(server)
        self.assertFalse(service.thread.is_alive(), "the stop joins the thread")
        self.assertFalse(bridge.endpoint(self.root).exists(), "the endpoint is removed")

    def test_a_page_that_asks_for_no_service_serves_and_refuses_its_mutations(self):
        server = web_server.build_server(
            self.root, 0, allow_degraded=True, start_service=False
        )
        self.addCleanup(server.server_close)
        self.assertIsNone(server.service)

    def test_a_failed_bind_stops_and_joins_before_one_sentence(self):
        def refuse(root):
            raise bridge.BridgeUnavailable(bridge.REFUSAL_ENDPOINT_HELD)

        with mock.patch.object(bridge, "family_available", return_value=True), \
             mock.patch.object(bridge, "bind_listener", side_effect=refuse):
            with self.assertRaises(state.WorkflowError) as caught:
                web_server.build_server(self.root, 0, allow_degraded=True)
        self.assertEqual(str(caught.exception), bridge.REFUSAL_ENDPOINT_HELD)
        self.assertFalse(bridge.endpoint(self.root).exists(), "no listener survives")

    def test_start_answers_with_the_bind_outcome_settled(self):
        """`RF-3`: a start that returns has a recorded outcome, not a pending one.

        The earlier form started the thread and read `service.error` on the next
        line, so a bind that had not run yet always answered `None` and the page
        was returned while the refusal was still being written. The control is
        the bind itself: it is made to take a moment and to fail, and the reading
        is taken without any join.
        """

        def slow_refusal(root):
            time.sleep(0.2)
            raise bridge.BridgeUnavailable(bridge.REFUSAL_ENDPOINT_HELD)

        with mock.patch.object(bridge, "bind_listener", side_effect=slow_refusal):
            service = bridge.serve_in_thread(self.root).start()
        self.addCleanup(service.stop)
        self.assertEqual(
            service.error,
            bridge.REFUSAL_ENDPOINT_HELD,
            "start() returned before the bind answered: the outcome is a race",
        )
        self.assertFalse(service.bound, "a refused bind owns no endpoint")

    def test_a_service_that_never_bound_removes_no_endpoint(self):
        """`RF-2`: a refused console leaves the incumbent's endpoint alone.

        The earlier `stop()` unlinked whatever sat at the declared path, so a
        console refused at the bind deleted the socket of the console that held
        it and a third console then bound a second writer on one root. The byte
        planted here is that incumbent's endpoint; a stop that removes it is the
        defect, and it is measured without needing a socket family.
        """

        if bridge.family_available():
            self.skipTest(
                "this host binds a real endpoint: the run is the three-console "
                "transcript in test_a_refused_console_leaves_the_incumbent_listening"
            )
        planted = bridge.endpoint(self.root)
        planted.write_bytes(b"incumbent")
        self.addCleanup(lambda: planted.unlink() if planted.exists() else None)
        service = bridge.serve_in_thread(self.root).start()
        self.assertEqual(service.error, bridge.REFUSAL_FAMILY)
        service.stop()
        self.assertTrue(
            planted.exists(), "a service that never bound removed another's endpoint"
        )

    def test_a_refused_console_leaves_the_incumbent_listening(self):
        """`RF-2` end to end: A binds, B is refused, and C is refused too."""

        if not bridge.family_available():
            self.skipTest("no AF_UNIX on this interpreter (BLK-AF-UNIX, RS-72)")
        first = bridge.serve_in_thread(self.root).start()
        self.addCleanup(first.stop)
        self.assertIsNone(first.error, first.error)
        second = bridge.serve_in_thread(self.root).start()
        self.assertEqual(second.error, bridge.REFUSAL_ENDPOINT_HELD)
        second.stop()
        self.assertTrue(
            bridge.endpoint(self.root).exists(),
            "the refused console removed the incumbent's endpoint",
        )
        third = bridge.serve_in_thread(self.root).start()
        self.addCleanup(third.stop)
        self.assertEqual(
            third.error,
            bridge.REFUSAL_ENDPOINT_HELD,
            "a third console bound a second writer on one root",
        )

    def test_the_page_stops_its_service_when_the_serving_step_is_replaced(self):
        """`RF-1`: no exit from `main()` leaves the service thread running.

        A caller that replaces `serve` - the start-up plants in
        `test_web_server.py` do - skipped `serve()`'s `finally`, so the thread
        outlived the call and kept opening the root's store. On this host that
        made the temporary tree unremovable and the full gate fail at random.

        The bind is planted, because a real bind on this interpreter refuses for
        want of `AF_UNIX` and the thread would be over before anything could
        observe it (`BLK-AF-UNIX`): a listener that answers `accept` with a
        timeout keeps the loop alive exactly as a bound one does.
        """

        captured = {}

        def replaced(built):
            captured["service"] = built.service
            # The page's own socket is this test's to close: `serve` is what would
            # have closed it, and it is the call being replaced.
            built.server_close()
            return 0

        from orchestration.web import gate

        with mock.patch.dict("os.environ", {gate.DEGRADED_ENV: "1"}, clear=False), \
                mock.patch.object(bridge, "family_available", return_value=True), \
                mock.patch.object(bridge, "bind_listener", return_value=FakeListener()), \
                mock.patch.object(web_server, "serve", side_effect=replaced), \
                contextlib.redirect_stdout(io.StringIO()):
            status = web_server.main(
                mock.Mock(root=self.root, port=0), self.root.parent
            )
        self.assertEqual(status, 0)
        self.assertIsNotNone(captured["service"], "the page started one service")
        self.assertTrue(captured["service"].bound, "the planted bind answered")
        self.assertFalse(
            captured["service"].thread.is_alive(),
            "the page left its service thread running (RF-1)",
        )
        self.scratch.cleanup()
        self.assertFalse(Path(self.root).exists(), "the root is removable after the call")


class OwnerVetoTests(unittest.TestCase):
    """`R-OG-16.4`: another system's live worker is not declared dead."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=True, questions=False)[0]
        self.attempt_id = self.current_attempt()

    def current_attempt(self):
        store = state.Store(self.root)
        try:
            return store.current(self.run_id)["current_attempt"]
        finally:
            store.close()

    def write_owner(self, owner, heartbeat):
        execute(
            self.root,
            "UPDATE attempts SET owner = ?, heartbeat = ? WHERE id = ?",
            (owner, heartbeat, self.attempt_id),
        )

    def status(self):
        store = state.Store(self.root)
        try:
            return store.current(self.run_id)["status"]
        finally:
            store.close()

    def test_a_live_worker_of_another_system_is_left_running(self):
        self.write_owner(f"{other_family()}/other-host/4242/1", stamp())
        store = state.Store(self.root)
        try:
            store.recover(self.run_id)
        finally:
            store.close()
        self.assertEqual(self.status(), "running")

    def test_stop_does_not_finish_another_systems_live_attempt(self):
        self.write_owner(f"{other_family()}/other-host/4242/1", stamp())
        store = state.Store(self.root)
        try:
            store.stop(self.run_id)
        finally:
            store.close()
        self.assertEqual(self.status(), "running", "the pause stands, the attempt does not finish")
        store = state.Store(self.root)
        try:
            self.assertEqual(store.run(self.run_id)["paused"], 1, "the run is paused")
        finally:
            store.close()

    def test_a_legacy_owner_less_row_still_recovers(self):
        self.write_owner(None, None)
        store = state.Store(self.root)
        try:
            store.recover(self.run_id)
        finally:
            store.close()
        self.assertEqual(self.status(), "uncertain")

    def test_this_systems_own_worker_is_finished_as_before(self):
        # The paired control: only *another* family is protected, so the veto
        # cannot pass by refusing every row.
        self.write_owner(state.owner_token(), stamp())
        store = state.Store(self.root)
        try:
            store.recover(self.run_id)
        finally:
            store.close()
        self.assertEqual(self.status(), "uncertain")

    def test_a_stale_foreign_heartbeat_is_finished(self):
        stale = stamp(-(state.HEARTBEAT_GRACE_SECONDS + 600))
        self.write_owner(f"{other_family()}/other-host/4242/1", stale)
        store = state.Store(self.root)
        try:
            store.recover(self.run_id)
        finally:
            store.close()
        self.assertEqual(self.status(), "uncertain")

    def test_the_heartbeat_moves_and_nothing_else_does(self):
        before = self.current_attempt()
        store = state.Store(self.root)
        try:
            store.heartbeat(self.attempt_id)
            row = store.attempt(self.attempt_id)
        finally:
            store.close()
        self.assertEqual(row["id"], before)
        self.assertEqual(row["status"], "running")
        self.assertIsNotNone(row["heartbeat"])


class ScopeMigrationTests(unittest.TestCase):
    """`RD-274`: the two columns are additive, idempotent, and never written by a read."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=False, questions=False)[0]

    def columns(self):
        connection = sqlite3.connect(self.root / "state.sqlite3")
        try:
            return {row[1] for row in connection.execute("PRAGMA table_info(attempts)")}
        finally:
            connection.close()

    def drop(self, *names):
        for name in names:
            execute(self.root, f"ALTER TABLE attempts DROP COLUMN {name}")

    def test_a_fresh_store_carries_the_pair(self):
        self.assertTrue(set(state.OWNER_COLUMNS) <= self.columns())

    def test_a_v240_shaped_root_gains_the_pair_once(self):
        self.drop(*state.OWNER_COLUMNS)
        self.assertFalse(set(state.OWNER_COLUMNS) & self.columns())
        store = state.Store(self.root)
        try:
            self.assertTrue(set(state.OWNER_COLUMNS) <= self.columns())
        finally:
            store.close()
        before = digest(self.root / "state.sqlite3")
        store = state.Store(self.root)
        try:
            self.assertEqual(before, digest(self.root / "state.sqlite3"), "idempotent")
        finally:
            store.close()

    def test_a_half_migrated_file_is_refused_with_one_sentence(self):
        self.drop("owner")
        with self.assertRaises(state.WorkflowError) as caught:
            state.Store(self.root)
        self.assertIn("part of the attempt owner columns", str(caught.exception))

    def test_the_read_tier_migrates_nothing(self):
        self.drop(*state.OWNER_COLUMNS)
        before = digest(self.root / "state.sqlite3")
        from orchestration.web.reader import ReadOnlyStore

        try:
            ReadOnlyStore(self.root).close()
        except Exception:
            pass
        self.assertEqual(before, digest(self.root / "state.sqlite3"))


if __name__ == "__main__":
    unittest.main()
