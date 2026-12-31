"""The host-side write service (`W5`, `R-OG-14.1`, `R-OG-14.2`, `R-OG-14.3`, `R-OG-11`).

Six subjects, each with its paired control:

* **one Store, one lock** per mutation, released in `finally`, and a mutation that
  fails leaves no audit row, no change and no spend while its paired success
  leaves all three (`R-OG-14.1`);
* the **token** discipline, proved against the store's own API: issued, held,
  spent once, and refused when expired or reused (`R-OG-14.3`, `RS-98`);
* the **transport seam** (`RD-66`): a round trip at `socket.socketpair()` and the
  named refusal when the family is absent, with no endpoint byte created and the
  store digest unchanged on both branches (`RS-72`), and a wedged peer on either
  side ending in the one unavailability rather than a hang (`RD-68`);
* **rotation** (`R-OG-14.2`): the dry run is the default and moves nothing, the
  clause's own query shape reaches it (`R-OG-5.7`), a running attempt answers
  `running_attempts`, a second rotation creates a distinct archive, a symlink is
  skipped, runs are enumerated first and a held lock is skipped rather than
  mistaken for an unknown run (`RD-71`, `RD-95`, `DBA-OG-03`, `DBA-OG-12`);
* **launch** (`R-OG-11.3`, `R-OG-11.4`): the recorded argv, `cwd`, `DEVNULL`, the
  minimal environment and the first-line run id against a stub interpreter, and a
  path outside `spec/` creating no run;
* the **one entry point** (`RD-83`): `python -m orchestration.bridge serve` is the
  only documented invocation, and on a host without `AF_UNIX` it exits `1` with
  one `Error: ` line and creates nothing.
"""

import http.client
import io
import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.contracts as contracts  # noqa: E402
import support.renderer_fixtures as renderer_fixtures  # noqa: E402
import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import bridge, state, transcripts  # noqa: E402
from orchestration.web import gate  # noqa: E402


def audit_count(root):
    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        return connection.execute("SELECT COUNT(*) FROM audit").fetchone()[0]
    finally:
        connection.close()


def token_rows(root):
    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        return connection.execute("SELECT id, used FROM tokens ORDER BY id").fetchall()
    finally:
        connection.close()


def run_row(root, run_id):
    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
    finally:
        connection.close()


class OneStoreOneLockTests(unittest.TestCase):
    """`R-OG-14.1`: one `Store` open, one `worker_lock(run_id)`, released in `finally`."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=True, questions=False)[0]

    def tearDown(self):
        self.directory.cleanup()

    def test_a_control_request_opens_one_store_and_one_run_lock(self):
        opens, locks = [], []
        original_init = state.Store.__init__
        original_lock = state.Store.lock

        def counting_init(store_self, directory):
            opens.append(Path(directory))
            return original_init(store_self, directory)

        def counting_lock(store_self, run_id):
            locks.append(run_id)
            return original_lock(store_self, run_id)

        with mock.patch.object(state.Store, "__init__", counting_init), \
             mock.patch.object(state.Store, "lock", counting_lock):
            reply = bridge.handle(
                self.root,
                {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
            )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(len(opens), 1, opens)
        self.assertEqual(locks, [self.run_id])

    def test_the_lock_is_released_after_the_mutation(self):
        bridge.handle(
            self.root,
            {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
        )
        store = state.Store(self.root)
        try:
            with store.lock(self.run_id):
                pass  # the same run can be locked again: the service released it
        finally:
            store.close()

    def test_a_success_leaves_the_mutation_the_audit_row_and_the_spend(self):
        before = audit_count(self.root)
        reply = bridge.handle(
            self.root,
            {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(audit_count(self.root), before + 1)
        self.assertEqual(run_row(self.root, self.run_id)["paused"], 1)
        rows = token_rows(self.root)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1], 1, "the one token was spent")

    def test_an_injected_failure_leaves_none_of_the_three(self):
        """`RS-95`: the failure is injected at the audit row, the last of the three.

        Planting it in the audit write is what proves the whole transaction: the
        spend has already been consumed when the row fails, so a surviving spend
        would be visible here (`R-OG-14.1`).
        """

        before_audit = audit_count(self.root)
        with mock.patch.object(
            state.Store, "audit",
            side_effect=state.WorkflowError("injected"),
        ):
            reply = bridge.handle(
                self.root,
                {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
            )
        self.assertEqual(reply["code"], bridge.DECLINED, reply)
        self.assertEqual(audit_count(self.root), before_audit, "no audit row")
        self.assertEqual(run_row(self.root, self.run_id)["paused"], 0, "no mutation")
        self.assertEqual([used for _digest, used in token_rows(self.root)], [0],
                         "no spend survives the rollback")

    def test_the_refused_request_then_acts_when_it_succeeds(self):
        """`RS-95`: the spend rolls back with the mutation, so the repeat applies."""

        with mock.patch.object(
            state.Store, "consume_token_in_transaction",
            side_effect=state.WorkflowError("injected"),
        ):
            bridge.handle(
                self.root,
                {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
            )
        reply = bridge.handle(
            self.root,
            {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
        )
        self.assertEqual(reply["code"], bridge.OK)
        self.assertEqual(run_row(self.root, self.run_id)["paused"], 1)

    def test_a_held_lock_answers_busy_and_moves_nothing(self):
        store = state.Store(self.root)
        try:
            with store.lock(self.run_id):
                reply = bridge.handle(
                    self.root,
                    {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
                )
        finally:
            store.close()
        self.assertEqual(reply["code"], bridge.BUSY, reply)
        self.assertEqual(run_row(self.root, self.run_id)["paused"], 0)


class ConfirmationTests(unittest.TestCase):
    """`R-OG-8.1`: an action never runs unconfirmed, and the token is refused."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=True, questions=False)[0]

    def tearDown(self):
        self.directory.cleanup()

    def test_each_action_is_declined_without_a_confirmation(self):
        for request in (
            {"action": "control", "verb": "stop", "run": self.run_id},
            {"action": "rotate", "max_bytes": 1, "dry_run": True},
            {"action": "launch", "spec": "spec/orchestrator_gui.md", "phase": "dev"},
        ):
            with self.subTest(action=request["action"]):
                reply = bridge.handle(self.root, request, workspace=REPO_ROOT)
                self.assertEqual(reply["code"], bridge.DECLINED, reply)

    def test_an_unknown_action_is_a_bad_request(self):
        reply = bridge.handle(self.root, {"action": "delete", "confirm": True})
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)

    def test_an_unknown_run_is_named(self):
        reply = bridge.handle(
            self.root,
            {"action": "control", "verb": "stop", "run": "no-such-run", "confirm": True},
        )
        self.assertEqual(reply["code"], bridge.UNKNOWN_RUN)

    def test_retry_needs_the_explicit_acknowledgement(self):
        for value in (None, False, "true", 1):
            request = {"action": "control", "verb": "retry", "run": self.run_id,
                       "step": "plan", "confirm": True}
            if value is not None:
                request["acknowledge_uncertain"] = value
            with self.subTest(value=value):
                reply = bridge.handle(self.root, request)
                self.assertEqual(reply["code"], bridge.DECLINED, reply)
        self.assertEqual(token_rows(self.root), [], "a declined retry spends nothing")

    def test_a_token_is_spent_once_and_refused_the_second_time(self):
        store = state.Store(self.root)
        try:
            token = store.issue_token(self.run_id, "stop")
            store.consume_token(token, self.run_id, "stop")
            with self.assertRaises(state.WorkflowError):
                store.consume_token(token, self.run_id, "stop")
        finally:
            store.close()

    def test_an_expired_token_is_refused(self):
        store = state.Store(self.root)
        try:
            token = store.issue_token(self.run_id, "resume", ttl=-1)
            with self.assertRaises(state.WorkflowError):
                store.consume_token(token, self.run_id, "resume")
        finally:
            store.close()

    def test_a_withheld_token_is_refused(self):
        store = state.Store(self.root)
        try:
            with self.assertRaises(state.WorkflowError):
                store.consume_token("not-a-token", self.run_id, "stop")
        finally:
            store.close()

    def test_the_token_prefix_is_eight_hex_characters_and_not_the_token(self):
        store = state.Store(self.root)
        try:
            token = store.issue_token(self.run_id, "stop")
        finally:
            store.close()
        prefix = state.token_prefix(token)
        self.assertEqual(len(prefix), 8)
        self.assertNotIn(token, prefix)
        self.assertNotIn(prefix, token)


class TransportSeamTests(unittest.TestCase):
    """`RD-66`, `RS-72`: the round trip and the named refusal, neither a skip."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=True, questions=False)[0]

    def tearDown(self):
        self.directory.cleanup()

    def test_one_round_trip_at_a_socketpair(self):
        server_end, client_end = socket.socketpair()
        with server_end, client_end:
            thread = __import__("threading").Thread(
                target=bridge.serve_connected, args=(server_end, self.root), daemon=True
            )
            thread.start()
            reply = bridge.round_trip(
                client_end,
                {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
            )
            client_end.close()
            thread.join(timeout=10)
        self.assertEqual(reply["code"], bridge.OK, reply)

    def test_the_same_round_trip_refuses_an_unconfirmed_request(self):
        server_end, client_end = socket.socketpair()
        with server_end, client_end:
            thread = __import__("threading").Thread(
                target=bridge.serve_connected, args=(server_end, self.root), daemon=True
            )
            thread.start()
            reply = bridge.round_trip(
                client_end, {"action": "control", "verb": "stop", "run": self.run_id}
            )
            client_end.close()
            thread.join(timeout=10)
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertEqual(run_row(self.root, self.run_id)["paused"], 0)

    def test_a_silent_service_becomes_the_one_unavailability(self):
        """`RD-68`: a peer that connects and never answers is a `503`, not a hang.

        `AF_UNIX` is absent on this host, so the endpoint is planted: the pair
        stands in for the served socket and the service simply never answers.
        """

        from orchestration.web import client

        served, caller = socket.socketpair()
        with served, caller:
            caller.settimeout(0.05)
            with mock.patch.object(client, "connect", lambda root: caller):
                with self.assertRaises(client.ClientUnavailable):
                    client.request(self.root, {"action": "read"})
            self.assertEqual(caller.fileno(), -1, "the caller closed the socket it opened")

    def test_a_silent_client_does_not_wedge_the_service_thread(self):
        """`R-OG-8.6`: the reading loop ends on its own timeout and raises nothing."""

        server_end, client_end = socket.socketpair()
        with server_end, client_end:
            with mock.patch.object(bridge, "SOCKET_TIMEOUT_SECONDS", 0.05):
                self.assertIsNone(bridge.serve_connected(server_end, self.root))
            self.assertEqual(run_row(self.root, self.run_id)["paused"], 0)

    def test_the_reply_is_one_json_line(self):
        self.assertIn("\n", json.dumps({"code": bridge.OK}) + "\n")
        server_end, client_end = socket.socketpair()
        with server_end, client_end:
            bridge._reply(server_end, {"code": bridge.OK})
            body = client_end.recv(4096).decode("utf-8")
        self.assertEqual(body, json.dumps({"code": bridge.OK}) + "\n")

    def test_connect_raises_the_named_refusal_when_the_family_is_absent(self):
        digest = fixtures.snapshot(self.root)["state"]
        with mock.patch.object(bridge, "family_available", return_value=False):
            with self.assertRaises(bridge.BridgeUnavailable) as caught:
                bridge.connect(self.root)
        self.assertEqual(str(caught.exception), bridge.REFUSAL_FAMILY)
        self.assertFalse(bridge.endpoint(self.root).exists(), "no endpoint byte")
        self.assertEqual(fixtures.snapshot(self.root)["state"], digest)

    def test_connect_raises_the_named_refusal_when_the_endpoint_is_absent(self):
        digest = fixtures.snapshot(self.root)["state"]
        with mock.patch.object(bridge, "family_available", return_value=True):
            with self.assertRaises(bridge.BridgeUnavailable) as caught:
                bridge.connect(self.root)
        self.assertEqual(str(caught.exception), bridge.REFUSAL_ABSENT)
        self.assertFalse(bridge.endpoint(self.root).exists())
        self.assertEqual(fixtures.snapshot(self.root)["state"], digest)

    def test_both_branches_are_exercised_on_this_host(self):
        """The landmark: one branch runs, the other is planted - never a skip."""

        if bridge.family_available():
            # Beside the store the name is the literal; under a runtime root it is the
            # root's digest with the suffix (`RD-271`).
            name = bridge.endpoint(self.root).name
            expected = (
                bridge.ENDPOINT_NAME if bridge.runtime_root() is None
                else bridge.ENDPOINT_SUFFIX
            )
            self.assertTrue(name.endswith(expected), name)
        else:
            with self.assertRaises(bridge.BridgeUnavailable):
                bridge.connect(self.root)

    def test_the_entry_point_refuses_cleanly_without_the_family(self):
        stream = io.StringIO()
        with mock.patch.object(bridge, "family_available", return_value=False), \
             redirect_stderr(stream):
            status = bridge.main(["serve", "--root", str(self.root)])
        self.assertEqual(status, 1)
        lines = [line for line in stream.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertFalse(bridge.endpoint(self.root).exists())

    def test_the_entry_point_takes_one_command_and_no_other_flag(self):
        with mock.patch.object(bridge, "family_available", return_value=False), \
             redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                bridge.main(["--check", "--root", str(self.root)])


class AbsentStateTests(unittest.TestCase):
    """`RS-127`, `RG-01`: a root with no console store is refused, and nothing is made.

    `Store.__init__` creates the directory, `state.sqlite3` and the schema, so a
    service that opened one to answer would initialise the state it was asked to
    change - on a **dry run** and on a mistyped `--root` alike. Every other tier
    refuses an absent file (the gate measures `UNMEASURED` and exits `1`, the
    reader refuses before it connects); this class is where the write service is
    held to the same rule, with the paired seeded root answering the same call.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.workspace = Path(self.directory.name)
        self.absent = self.workspace / "absent"          # does not exist at all
        self.empty = self.workspace / "empty"            # exists, carries no store
        self.empty.mkdir()
        self.seeded = self.workspace / "seeded"
        self.run_id = seeder.seed(self.seeded, runs=1, running=False, questions=False)[0]
        self.transcript = renderer_fixtures.write_transcript(
            self.seeded, self.run_id, "plan", 1, entries=renderer_fixtures.records()
        )

    def tearDown(self):
        self.directory.cleanup()

    def rotate(self, root):
        return bridge.handle(
            root, {"action": "rotate", "max_bytes": 1, "dry_run": True, "confirm": True}
        )

    def control(self, root):
        return bridge.handle(
            root,
            {"action": "control", "verb": "stop", "run": self.run_id, "confirm": True},
        )

    def test_a_dry_run_against_a_root_with_no_store_creates_nothing(self):
        for root in (self.absent, self.empty):
            with self.subTest(root=root.name):
                reply = self.rotate(root)
                self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertFalse(self.absent.exists(), "the directory is not created either")
        self.assertEqual(list(self.empty.iterdir()), [])

    def test_a_refused_control_against_a_root_with_no_store_creates_nothing(self):
        for root in (self.absent, self.empty):
            with self.subTest(root=root.name):
                reply = bridge.handle(
                    root,
                    {"action": "control", "verb": "stop", "run": "no-such-run",
                     "confirm": True},
                )
                self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertFalse(self.absent.exists())
        self.assertEqual(sorted(path.name for path in self.empty.iterdir()), [])

    def test_the_paired_seeded_root_answers_the_same_dry_run(self):
        """The control: the same call on a root that carries a store is served."""

        before = fixtures.snapshot(self.seeded)
        reply = self.rotate(self.seeded)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertTrue(reply["dry_run"])
        self.assertIn(self.transcript.name, reply["rotated"], "the oversized transcript is the target")
        self.assertEqual(fixtures.snapshot(self.seeded), before)

    def test_the_refusal_carries_no_path_and_no_byte_of_the_root(self):
        """`R-OG-8.4`: one sentence, no local path, no echo of the root."""

        for root in (self.absent, self.empty):
            reply = self.rotate(root)
            self.assertNotIn(str(root), reply["reason"])
            self.assertNotIn(str(self.workspace), json.dumps(reply))
        self.assertEqual(set(self.rotate(self.empty)), {"code", "reason"})

    def test_a_zero_byte_store_is_refused_and_not_initialised(self):
        """The hole a file test leaves: `is_file()` accepted it, `Store` filled it.

        Measured before this check existed: the dry run answered `ok` and the file
        grew from 0 bytes to a whole schema. The precondition now reads the
        console's own `application_id`, and the file is left exactly as it was.
        """

        empty_store = self.empty / bridge.STATE_FILE_NAME
        empty_store.write_bytes(b"")
        reply = self.rotate(self.empty)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NOT_A_STORE)
        self.assertEqual(empty_store.read_bytes(), b"", "the store was written by a dry run")
        self.assertEqual(sorted(path.name for path in self.empty.iterdir()),
                         [bridge.STATE_FILE_NAME])

    def test_a_root_whose_state_file_is_not_a_database_is_refused(self):
        junk_store = self.empty / bridge.STATE_FILE_NAME
        junk_store.write_bytes(b"not a database at all")
        before = junk_store.read_bytes()
        reply = self.control(self.empty)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(junk_store.read_bytes(), before)

    def test_a_state_file_that_is_a_directory_is_refused(self):
        (self.empty / bridge.STATE_FILE_NAME).mkdir()
        reply = self.rotate(self.empty)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(sorted(path.name for path in self.empty.iterdir()),
                         [bridge.STATE_FILE_NAME])

    def test_a_symlinked_state_file_is_refused(self):
        """A link would carry the write outside the root, so it is refused outright.

        The rotation walk already refuses a symlinked transcript; this is the same
        rule one level up. Where the host makes no symlink the branch is planted,
        as the rotation and launch checks plant theirs - never skipped.
        """

        target = self.seeded / bridge.STATE_FILE_NAME
        link = self.empty / bridge.STATE_FILE_NAME
        try:
            link.symlink_to(target)
        except (OSError, NotImplementedError):
            link.write_bytes(target.read_bytes())
            real_is_symlink = Path.is_symlink
            with mock.patch.object(
                Path, "is_symlink",
                lambda candidate: (
                    True if candidate.name == bridge.STATE_FILE_NAME
                    else real_is_symlink(candidate)
                ),
            ):
                reply = self.rotate(self.empty)
        else:
            reply = self.rotate(self.empty)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NOT_A_STORE)

    def test_a_stamped_store_with_no_schema_is_refused_and_not_initialised(self):
        """`RG-08`, `RS-137`: a stamp is not a console store, and the dry run writes nothing.

        Measured before this check: an `application_id`-stamped file with no
        tables was accepted, the dry run answered `ok`, and the file grew from
        8 192 bytes to 94 208 with ten tables in it. The schema limb is the one
        neither tier had.
        """

        stamped = self.empty / bridge.STATE_FILE_NAME
        connection = sqlite3.connect(stamped)
        try:
            connection.execute(f"PRAGMA application_id = {state.APPLICATION_ID}")
            connection.commit()
        finally:
            connection.close()
        before = stamped.read_bytes()
        reply = self.rotate(self.empty)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NOT_A_STORE)
        self.assertEqual(stamped.read_bytes(), before, "the dry run wrote a schema into a stamped file")
        self.assertEqual(sorted(path.name for path in self.empty.iterdir()),
                         [bridge.STATE_FILE_NAME])
        # The removal control (`RG-19`): the same call is served once the root
        # carries a console store, so the refusal above is the schema and not
        # the harness.
        stamped.write_bytes((self.seeded / bridge.STATE_FILE_NAME).read_bytes())
        self.assertIsNone(bridge.state_refusal(self.empty))
        self.assertEqual(self.rotate(self.empty)["code"], bridge.OK)

    def test_a_wal_store_is_refused_and_no_sidecar_is_created(self):
        """`RG-08`: the reader refuses a journal mode other than `delete`; so does this tier."""

        root = self.workspace / "wal"
        seeder.seed(root, runs=1, running=False, questions=False)
        state_file = root / bridge.STATE_FILE_NAME
        connection = sqlite3.connect(state_file)
        try:
            self.assertEqual(connection.execute("PRAGMA journal_mode = wal").fetchone()[0], "wal")
        finally:
            connection.close()
        # The switch itself may leave the two WAL sidecars behind; the item is
        # about what the *probe* creates, and opening a WAL store would create
        # them, so the limb is read from the header before any open.
        for name in (f"{bridge.STATE_FILE_NAME}-wal", f"{bridge.STATE_FILE_NAME}-shm"):
            (root / name).unlink(missing_ok=True)
        before = (sorted(path.name for path in root.iterdir()), state_file.read_bytes())
        reply = self.rotate(root)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NOT_A_STORE)
        self.assertEqual((sorted(path.name for path in root.iterdir()), state_file.read_bytes()),
                         before, "a refusal path created a sidecar or moved a byte")
        # The removal control (`RG-19`): the same call is served once the store is
        # back in the one journal mode the read tier serves.
        connection = sqlite3.connect(state_file)
        try:
            connection.execute("PRAGMA journal_mode = delete")
            connection.commit()
        finally:
            connection.close()
        for name in (f"{bridge.STATE_FILE_NAME}-wal", f"{bridge.STATE_FILE_NAME}-shm"):
            (root / name).unlink(missing_ok=True)
        self.assertIsNone(bridge.state_refusal(root))
        self.assertEqual(self.rotate(root)["code"], bridge.OK)

    def test_a_stale_wal_beside_a_store_is_refused_and_creates_no_byte(self):
        """`RG-16` at the write service: the sidecar limb runs before any open.

        Measured before this check: `state_refusal` refused the root **and** its
        own probe wrote a 32 768-byte `-shm` on the way - the byte the round's
        carriers said no refusal path creates. The census is the whole root, so a
        created sidecar is what reddens it, and the shipped item it replaces
        unlinked the sidecar before the call and could not see it.
        """

        sidecar = fixtures.write_stale_wal(self.seeded)
        before = fixtures.census(self.seeded)
        self.assertEqual(bridge.state_refusal(self.seeded), bridge.REFUSAL_UNFINISHED_WAL)
        self.assertEqual(fixtures.census(self.seeded), before, "the predicate created a sidecar")
        reply = self.rotate(self.seeded)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(fixtures.census(self.seeded), before, "the dry run created a sidecar")
        # The control: the same store is served once the abandoned file is gone.
        sidecar.unlink()
        self.assertIsNone(bridge.state_refusal(self.seeded))
        self.assertEqual(self.rotate(self.seeded)["code"], bridge.OK)

    def test_a_forged_runs_column_set_is_refused_and_the_dry_run_writes_nothing(self):
        """`RG-17`: a `runs` table *name* is not a console store.

        Measured before this check: `PRAGMA application_id=<console id>; CREATE
        TABLE runs (tag TEXT)` passed both tiers and the confirmed dry run grew the
        file 8 192 -> 86 016 bytes with ten tables. The limb is now the console's
        own `runs` columns, so the forgery answers `no_state` and its digest, its
        table census and the root's own census are unchanged.
        """

        forged = self.workspace / "forged"
        state_file = fixtures.forge_runs_table(forged)
        digest = fixtures.digest(state_file)
        before = fixtures.census(forged)
        self.assertEqual(bridge.state_refusal(forged), bridge.REFUSAL_NOT_A_STORE)
        reply = self.rotate(forged)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NOT_A_STORE)
        self.assertEqual(fixtures.digest(state_file), digest, "the dry run wrote into the forgery")
        self.assertEqual(fixtures.census(forged), before)
        connection = sqlite3.connect(state_file)
        try:
            tables = sorted(
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            )
        finally:
            connection.close()
        self.assertEqual(tables, [gate.CONSOLE_TABLE], "a refusal path wrote a schema")

    def test_a_hot_journal_root_is_refused_and_the_sidecar_is_kept(self):
        """`RS-137`: the limb the write service was missing, measured on the safe path.

        The seeded store beside a 512-byte journal sidecar is refused by the
        reader with `REFUSAL_HOT_JOURNAL`; before this check the write service
        answered `ok` to a dry run on the same root. The sentence is the
        journal's own (`RG-28`), not the collapsed "not a console store".
        """

        sidecar = self.seeded / f"{bridge.STATE_FILE_NAME}-journal"
        sidecar.write_bytes(b"\0" * 512)
        state_file = self.seeded / bridge.STATE_FILE_NAME
        before = (state_file.read_bytes(), sidecar.read_bytes())
        reply = self.rotate(self.seeded)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_HOT_JOURNAL)
        self.assertEqual((state_file.read_bytes(), sidecar.read_bytes()), before)
        # The control: the same store is served once its sidecar is gone.
        sidecar.unlink()
        self.assertIsNone(bridge.state_refusal(self.seeded))

    def test_a_foreign_application_id_is_refused(self):
        root = self.workspace / "foreign"
        seeder.seed(root, runs=1, running=False, questions=False)
        state_file = root / bridge.STATE_FILE_NAME
        connection = sqlite3.connect(state_file)
        try:
            connection.execute("PRAGMA application_id = 7")
            connection.commit()
        finally:
            connection.close()
        before = state_file.read_bytes()
        reply = self.rotate(root)
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NOT_A_STORE)
        self.assertEqual(state_file.read_bytes(), before)
        # The removal control (`RG-19`): the console's own stamp serves the root.
        connection = sqlite3.connect(state_file)
        try:
            connection.execute(f"PRAGMA application_id = {state.APPLICATION_ID}")
            connection.commit()
        finally:
            connection.close()
        self.assertIsNone(bridge.state_refusal(root))
        self.assertEqual(self.rotate(root)["code"], bridge.OK)

    def test_a_store_a_writer_holds_is_refused_and_the_writer_commits(self):
        """`RS-135`, `DBA-OG-02`: refused fail-closed, and the paired write still lands."""

        state_file = self.seeded / bridge.STATE_FILE_NAME
        writer = sqlite3.connect(state_file, timeout=gate.BUSY_TIMEOUT_SECONDS)
        writer.execute("BEGIN EXCLUSIVE")
        try:
            reply = self.rotate(self.seeded)
        finally:
            writer.rollback()
            writer.close()
        self.assertEqual(reply["code"], bridge.NO_STATE, reply)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NOT_A_STORE)
        # Two controls: the released store passes the predicate, and the dry run is
        # answered - a refusal that outlived the writer would fail here.
        self.assertIsNone(bridge.state_refusal(self.seeded))
        self.assertEqual(self.rotate(self.seeded)["code"], bridge.OK)

    def test_a_root_whose_path_carries_a_hash_is_served_without_a_stray_byte(self):
        """`RG-09`, `RS-138`: the `file:` URI is percent-encoded, so `#` is not a fragment.

        Measured before this check: SQLite read the unencoded URI's `#` as a
        fragment start, `?mode=ro` moved into the fragment, the open defaulted to
        read-write-create, and a valid store under `…/wei#rd/` was refused **and**
        answered with a zero-byte `…/wei` at the truncated prefix.
        """

        root = self.workspace / "wei#rd"
        seeder.seed(root, runs=1, running=False, questions=False)
        truncated = self.workspace / "wei"
        self.assertIsNone(bridge.state_refusal(root), "the valid store is read, not refused")
        reply = self.rotate(root)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertFalse(truncated.exists(), "a refusal path created a byte at the truncated prefix")
        self.assertEqual(sorted(path.name for path in self.workspace.iterdir()),
                         ["empty", "seeded", "wei#rd"])

    def test_a_root_whose_path_carries_a_percent_is_served_without_a_stray_byte(self):
        """`RG-22`: `%` is the character the URI hazard is really about.

        `Path.as_uri` encodes the `%` of `pct%2froot` as `%25`, so SQLite reads the
        one file whose name carries the literal `%2f`; an unencoded URI
        percent-decodes it into a separator and looks for a subdirectory.
        """

        root = self.workspace / "pct%2froot"
        seeder.seed(root, runs=1, running=False, questions=False)
        before = sorted(path.name for path in self.workspace.iterdir())
        self.assertIsNone(bridge.state_refusal(root), "the valid store is read, not refused")
        reply = self.rotate(root)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(sorted(path.name for path in self.workspace.iterdir()), before,
                         "the open created an entry outside the named root")

    def test_the_predicate_answers_both_kinds_of_root(self):
        """The predicate the two call sites share: no sentence for a store, one otherwise."""

        self.assertIsNone(bridge.state_refusal(self.seeded))
        self.assertEqual(bridge.state_refusal(self.empty), bridge.REFUSAL_NO_STATE)
        self.assertEqual(bridge.state_refusal(self.absent), bridge.REFUSAL_NO_STATE)

    def test_the_entry_point_refuses_a_root_with_no_store_and_creates_no_endpoint(self):
        stream = io.StringIO()
        with redirect_stderr(stream):
            status = bridge.main(["serve", "--root", str(self.empty)])
        self.assertEqual(status, 1)
        lines = [line for line in stream.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertNotIn(str(self.empty), lines[0])
        self.assertEqual(list(self.empty.iterdir()), [], "no endpoint byte")


class RotatedTranscriptReadTests(unittest.TestCase):
    """`R-OG-14.2`: "a rotated transcript SHALL still read" (`RG-05`, `RS-130`).

    Rotation truncates the live JSONL and keeps the text in an `O_EXCL` archive
    beside it, so the only thing that makes the clause true is the read path's
    fallback - `transcripts.read_transcript` walking `<name>.N.gz` - and nothing
    asserted it. This item reads the same file before and after a live rotation,
    through the function the console itself uses, and compares the records.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=False, questions=False)[0]
        self.path = renderer_fixtures.write_transcript(
            self.root, self.run_id, "plan", 1, entries=renderer_fixtures.records()
        )

    def tearDown(self):
        self.directory.cleanup()

    def read(self):
        return transcripts.read_transcript(self.path)

    def test_the_records_survive_a_live_rotation(self):
        before = self.read()
        reply = bridge.handle(
            self.root, {"action": "rotate", "max_bytes": 1, "dry_run": False, "confirm": True}
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "", "the live file is empty")
        self.assertEqual(len(list(self.path.parent.glob("*.gz"))), 1, "one archive beside it")
        after = self.read()
        self.assertEqual(len(after), len(before), "a rotated transcript still reads")
        self.assertEqual([record["seq"] for record in after],
                         [record["seq"] for record in before])
        self.assertTrue(transcripts.read_transcript_details(self.path)["present"])

    def test_the_dry_run_leaves_the_read_identical_too(self):
        """The control: the dry run moves nothing, so the read has nothing to fall back to."""

        before = self.read()
        bridge.handle(
            self.root, {"action": "rotate", "max_bytes": 1, "dry_run": True, "confirm": True}
        )
        self.assertEqual(list(self.path.parent.glob("*.gz")), [])
        self.assertEqual([record["seq"] for record in self.read()],
                         [record["seq"] for record in before])


class RotationTests(unittest.TestCase):
    """`R-OG-14.2`: the dry run moves nothing, and no archive is overwritten."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_id = seeder.seed(self.root, runs=2, running=False, questions=False)[0]
        self.path = renderer_fixtures.write_transcript(
            self.root, self.run_id, "plan", 1, entries=renderer_fixtures.records()
        )

    def tearDown(self):
        self.directory.cleanup()

    def test_the_dry_run_leaves_every_transcript_byte_identical_and_takes_no_lock(self):
        before = fixtures.snapshot(self.root)
        reply = bridge.handle(
            self.root, {"action": "rotate", "max_bytes": 1, "dry_run": True, "confirm": True}
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertTrue(reply["rotated"])
        after = fixtures.snapshot(self.root)
        self.assertEqual(after["transcripts"], before["transcripts"])
        self.assertEqual(after["locks"], before["locks"], "the dry run takes no lock")
        self.assertEqual(after["state"], before["state"])

    def test_a_live_rotation_gzips_the_oversized_file_and_empties_it(self):
        reply = bridge.handle(
            self.root, {"action": "rotate", "max_bytes": 1, "dry_run": False, "confirm": True}
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        archives = list(self.path.parent.glob("*.gz"))
        self.assertEqual(len(archives), 1, archives)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "")

    def test_the_dry_run_is_the_default_when_the_field_is_absent(self):
        """`R-OG-14.2`: "the dry run SHALL be the default and SHALL move no byte"."""

        before = fixtures.snapshot(self.root)
        reply = bridge.handle(
            self.root, {"action": "rotate", "max_bytes": 1, "confirm": True}
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertIs(reply["dry_run"], True, "the answer reports the default it applied")
        self.assertTrue(reply["rotated"], "the oversized transcript is named")
        self.assertEqual(fixtures.snapshot(self.root), before, "a call that omits dry_run moved a byte")
        self.assertEqual(list(self.path.parent.glob("*.gz")), [], "the default wrote no archive")

    def test_a_dry_run_value_that_is_not_a_boolean_is_a_bad_request(self):
        """A truthiness guess would make `dry_run: 0` a live rotation."""

        before = fixtures.snapshot(self.root)
        for value in (1, 0, "yes", "0", None):
            with self.subTest(value=value):
                reply = bridge.handle(
                    self.root,
                    {"action": "rotate", "max_bytes": 1, "dry_run": value, "confirm": True},
                )
                self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertEqual(fixtures.snapshot(self.root), before)

    def test_a_second_rotation_creates_a_distinct_archive(self):
        bridge.handle(
            self.root, {"action": "rotate", "max_bytes": 1, "dry_run": False, "confirm": True}
        )
        renderer_fixtures.write_transcript(
            self.root, self.run_id, "plan", 1, entries=renderer_fixtures.records()
        )
        bridge.handle(
            self.root, {"action": "rotate", "max_bytes": 1, "dry_run": False, "confirm": True}
        )
        archives = sorted(path.name for path in self.path.parent.glob("*.gz"))
        self.assertEqual(len(archives), 2, archives)
        self.assertNotEqual(archives[0], archives[1])

    def test_no_archive_name_is_ever_reused(self):
        first = self.path.with_name(f"{self.path.name}.0.gz")
        first.write_bytes(b"")
        second = bridge._exclusive_archive(self.path)
        self.assertNotEqual(second, first)
        self.assertTrue(second.exists())

    def test_an_exhausted_name_space_raises_rather_than_overwriting(self):
        self.path.with_name(f"{self.path.name}.0.gz").write_bytes(b"")
        with mock.patch.object(bridge, "MAX_ARCHIVE_ATTEMPTS", 1):
            with self.assertRaises(state.WorkflowError):
                bridge._exclusive_archive(self.path)

    def test_a_running_attempt_answers_running_attempts_and_rotates_nothing(self):
        running_root = Path(self.directory.name) / "running"
        run_id = seeder.seed(running_root, runs=1, running=True, questions=False)[0]
        path = renderer_fixtures.write_transcript(
            running_root, run_id, "plan", 1, entries=renderer_fixtures.records()
        )
        before = fixtures.snapshot(running_root)
        reply = bridge.handle(
            running_root, {"action": "rotate", "max_bytes": 1, "confirm": True}
        )
        self.assertEqual(reply["code"], bridge.RUNNING_ATTEMPTS, reply)
        self.assertEqual(fixtures.snapshot(running_root), before)
        self.assertEqual(list(path.parent.glob("*.gz")), [])

    def test_the_runs_are_enumerated_first_and_a_held_lock_is_skipped(self):
        reader = state.Store(self.root)
        try:
            run_ids = sorted(run["id"] for run in reader.list_runs())
        finally:
            reader.close()
        store = state.Store(self.root)
        try:
            with store.lock(run_ids[0]):
                reply = bridge.handle(
                    self.root,
                    {"action": "rotate", "max_bytes": 1, "dry_run": False, "confirm": True},
                )
        finally:
            store.close()
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertIn(run_ids[0], reply["skipped"])
        self.assertNotIn(run_ids[1], reply["skipped"])

    def test_a_symlinked_transcript_is_skipped(self):
        target = Path(self.directory.name) / "outside.jsonl"
        target.write_text("x" * 64, encoding="utf-8")
        link = self.path.parent / "linked.jsonl"
        try:
            link.symlink_to(target)
        except (OSError, NotImplementedError):
            # This host cannot create a symlink, so the branch is planted rather
            # than skipped: Windows-like hosts take the same code path.
            link.write_text("x" * 64, encoding="utf-8")
            real_is_symlink = Path.is_symlink
            with mock.patch.object(
                Path, "is_symlink",
                lambda candidate: (
                    True if candidate.name == "linked.jsonl" else real_is_symlink(candidate)
                ),
            ):
                reply = bridge.handle(
                    self.root,
                    {"action": "rotate", "max_bytes": 1, "dry_run": True, "confirm": True},
                )
        else:
            reply = bridge.handle(
                self.root, {"action": "rotate", "max_bytes": 1, "dry_run": True, "confirm": True}
            )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertIn("linked.jsonl", reply["skipped"])
        self.assertEqual(target.read_text(encoding="utf-8"), "x" * 64, "the target is untouched")

    def test_the_route_table_carries_no_delete_or_prune_row(self):
        from orchestration.web import server

        for row in server.ROUTE_TABLE:
            with self.subTest(pattern=row[0]):
                self.assertNotIn("delete", row[0])
                self.assertNotIn("prune", row[0])


class RotationRequestShapeTests(unittest.TestCase):
    """`R-OG-5.7`: `POST /api/transcripts/rotate?max_bytes=&dry_run=`.

    The clause names its two parameters in the query string. The served tier reads
    the query first and the JSON body second, so the clause's own shape and the
    page's own shape reach the service as one request - and a call that names
    neither leaves the service's default in force, the dry run (`R-OG-14.2`).
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=False, questions=False)[0]
        self.path = renderer_fixtures.write_transcript(
            self.root, self.run_id, "plan", 1, entries=renderer_fixtures.records()
        )

    def tearDown(self):
        self.directory.cleanup()

    def test_the_query_carries_the_two_declared_parameters(self):
        from orchestration.web import server

        self.assertEqual(
            server.rotation_request({"confirm": True}, {"max_bytes": "1", "dry_run": "1"}),
            {"max_bytes": "1", "dry_run": True},
        )
        self.assertEqual(
            server.rotation_request({"confirm": True}, {"max_bytes": "1", "dry_run": "0"}),
            {"max_bytes": "1", "dry_run": False},
        )
        self.assertEqual(
            server.rotation_request({"confirm": True}, {"max_bytes": "1", "dry_run": "false"}),
            {"max_bytes": "1", "dry_run": False},
        )

    def test_the_body_stays_admitted_and_the_query_wins(self):
        from orchestration.web import server

        self.assertEqual(
            server.rotation_request({"max_bytes": 2, "dry_run": False, "confirm": True}, {}),
            {"max_bytes": 2, "dry_run": False},
        )
        self.assertEqual(
            server.rotation_request({"dry_run": False}, {"dry_run": "1"})["dry_run"], True
        )
        self.assertEqual(server.rotation_request({"confirm": True}, {}), {})

    def test_an_unreadable_literal_reaches_the_service_and_is_refused(self):
        from orchestration.web import server

        request = server.rotation_request({"confirm": True}, {"dry_run": "yes"})
        self.assertEqual(request, {"dry_run": "yes"}, "no truthiness guess in the served tier")
        reply = bridge.handle(self.root, {"action": "rotate", "confirm": True, **request})
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)

    def test_the_clause_shape_renders_the_dry_run_and_moves_no_byte(self):
        from orchestration.web import server

        before = fixtures.snapshot(self.root)
        request = server.rotation_request(
            {"confirm": True}, {"max_bytes": "1", "dry_run": "1"}
        )
        reply = bridge.handle(self.root, {"action": "rotate", "confirm": True, **request})
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertIs(reply["dry_run"], True)
        self.assertTrue(reply["rotated"])
        self.assertEqual(fixtures.snapshot(self.root), before)

    def test_a_bare_clause_call_is_the_dry_run(self):
        """The `W6` preview: `POST /api/transcripts/rotate?max_bytes=1&dry_run=1`."""

        from orchestration.web import server

        before = fixtures.snapshot(self.root)
        reply = bridge.handle(
            self.root, {"action": "rotate", "confirm": True,
                        **server.rotation_request({"confirm": True}, {"max_bytes": "1"})}
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertIs(reply["dry_run"], True, "a query that names only max_bytes still dry-runs")
        self.assertEqual(fixtures.snapshot(self.root), before)


class LaunchTests(unittest.TestCase):
    """`R-OG-11.3`, `R-OG-11.4`: the recorded argv, and a path outside `spec/`."""

    class Stub:
        def __init__(self, first_line=b"run-from-stub\n"):
            self.argv = None
            self.kwargs = None
            self.stdout = io.BytesIO(first_line + b"second line\n")
            self.returncode = 0

        def __call__(self, argv, **kwargs):
            self.argv = argv
            self.kwargs = kwargs
            return self

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.workspace = Path(self.directory.name)
        self.root = self.workspace / ".acp-orchestrator"
        seeder.seed(self.root, runs=1, running=False, questions=False)
        (self.workspace / "spec").mkdir()
        (self.workspace / "spec" / "flow.md").write_text("# flow\n", encoding="utf-8")

    def tearDown(self):
        self.directory.cleanup()

    def request(self, spec="spec/flow.md", phase="dev"):
        return {"action": "launch", "spec": spec, "phase": phase, "confirm": True}

    def test_an_unchecked_deliver_box_adds_no_deliver_and_a_checked_one_does_not(self):
        """`R-OG-29`: the flag is the only difference, and the spawn is the same otherwise."""

        for deliver, flagged in ((False, True), (True, False)):
            with self.subTest(deliver=deliver):
                stub = self.Stub()
                request = dict(self.request(), deliver=deliver)
                reply = bridge.handle(self.root, request, workspace=self.workspace, spawn=stub)
                self.assertEqual(reply["code"], bridge.OK, reply)
                self.assertEqual("--no-deliver" in stub.argv, flagged)

    def test_a_project_off_the_allow_list_is_refused_before_any_spawn(self):
        """`R-OG-24.3`: an unlisted project is refused by name; no child, no run."""

        stub = self.Stub()
        request = dict(self.request(), project=str(self.workspace))
        reply = bridge.handle(self.root, request, workspace=self.workspace, spawn=stub)
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertIn("not on the allow-list", reply["reason"])
        self.assertIsNone(stub.argv, "a refused launch spawns nothing")

    def test_a_developer_count_outside_the_range_is_refused_before_any_spawn(self):
        """`R-OG-23.2`: 0, -3 and text are refused; 1 is accepted and passed on."""

        for value in ("0", "-3", "abc"):
            with self.subTest(value=value):
                stub = self.Stub()
                reply = bridge.handle(self.root, dict(self.request(), max_parallel=value),
                                      workspace=self.workspace, spawn=stub)
                self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
                self.assertIsNone(stub.argv)
        stub = self.Stub()
        reply = bridge.handle(self.root, dict(self.request(), max_parallel="1"),
                              workspace=self.workspace, spawn=stub)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(stub.argv[-2:], ["--max-parallel", "1"])

    def test_a_typed_request_is_launched_from_the_console_store_and_not_a_project(self):
        """`R-OG-31.1`: the typed request is written under the console's store and launched."""

        stub = self.Stub()
        reply = bridge.handle(self.root, dict(self.request(), request="Build the thing."),
                              workspace=self.workspace, spawn=stub)
        self.assertEqual(reply["code"], bridge.OK, reply)
        written = Path(stub.argv[4])
        self.assertTrue(str(written).startswith(str(self.workspace / ".acp-orchestrator" / "requests")))
        self.assertEqual(written.read_text(encoding="utf-8"), "Build the thing.")

    def test_the_recorded_argv_cwd_stdin_and_environment(self):
        stub = self.Stub()
        reply = bridge.handle(self.root, self.request(), workspace=self.workspace, spawn=stub)
        self.assertEqual(reply["code"], bridge.OK, reply)
        # `R-OG-29`: "Deliver at the end" is checked by default, so no `--no-deliver`.
        self.assertEqual(
            stub.argv,
            [sys.executable, "-m", "orchestration", "start",
             str((self.workspace / "spec" / "flow.md").resolve()), "--phase", "dev"],
        )
        self.assertEqual(stub.kwargs["cwd"], str(self.workspace))
        self.assertEqual(stub.kwargs["stdin"], subprocess.DEVNULL)
        # `RD-295`, `VF-1`: set **equality**, never a subset. A subset accepts
        # both directions of drift - a name `_environment()` stops copying and
        # a name it starts adding - and the expected set is the contract's own
        # literal (`RD-279`), compared first with the module's tuple (`L13`).
        self.assertEqual(set(bridge.LAUNCH_ENV_KEYS), set(contracts.LAUNCH_ENV_KEYS))
        self.assertEqual(
            set(stub.kwargs["env"]), set(contracts.LAUNCH_ENV_KEYS) & set(os.environ)
        )

    def test_the_run_id_is_the_first_stdout_line(self):
        reply = bridge.handle(self.root, self.request(), workspace=self.workspace, spawn=self.Stub())
        self.assertEqual(reply["run"], "run-from-stub")

    def test_the_prod_phase_is_recorded_as_given(self):
        stub = self.Stub()
        bridge.handle(self.root, self.request(phase="prod"), workspace=self.workspace, spawn=stub)
        self.assertIn("prod", stub.argv)
        self.assertIn("--phase", stub.argv)

    def test_no_secret_reaches_the_child_environment(self):
        os.environ["PLANTED_CONSOLE_SECRET"] = fixtures.PLANTED_KEY
        try:
            stub = self.Stub()
            bridge.handle(self.root, self.request(), workspace=self.workspace, spawn=stub)
        finally:
            del os.environ["PLANTED_CONSOLE_SECRET"]
        self.assertNotIn("PLANTED_CONSOLE_SECRET", stub.kwargs["env"])
        self.assertNotIn(fixtures.PLANTED_KEY, json.dumps(stub.kwargs["env"]))

    def test_a_path_outside_spec_creates_no_run(self):
        outside = self.workspace / "outside.md"
        outside.write_text("# x\n", encoding="utf-8")
        stub = self.Stub()
        for spec in ("spec/../outside.md", str(outside), "spec/absent.md"):
            with self.subTest(spec=spec):
                reply = bridge.handle(
                    self.root, self.request(spec=spec), workspace=self.workspace, spawn=stub
                )
                self.assertEqual(reply["code"], bridge.PATH_OUTSIDE_SPEC, reply)
        self.assertIsNone(stub.argv, "nothing was spawned")
        self.assertEqual(fixtures.snapshot(self.root)["runs"], 1)

    def test_a_symlink_resolving_outside_spec_creates_no_run(self):
        """`R-OG-11.4`: the containment check reads the **resolved** path.

        The same plant the rotation check uses: a real symlink where the host can
        make one, and the resolved path planted where it cannot, so the branch is
        measured on both kinds of host rather than skipped on one.
        """

        outside = self.workspace / "outside.md"
        outside.write_text("# x\n", encoding="utf-8")
        link = self.workspace / "spec" / "linked.md"
        stub = self.Stub()
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            link.write_text("# x\n", encoding="utf-8")
            real_resolve = Path.resolve
            with mock.patch.object(
                Path,
                "resolve",
                lambda candidate, *args, **kwargs: (
                    outside.resolve()
                    if candidate.name == "linked.md"
                    else real_resolve(candidate, *args, **kwargs)
                ),
            ):
                reply = bridge.handle(
                    self.root, self.request(spec="spec/linked.md"),
                    workspace=self.workspace, spawn=stub,
                )
        else:
            reply = bridge.handle(
                self.root, self.request(spec="spec/linked.md"),
                workspace=self.workspace, spawn=stub,
            )
        self.assertEqual(reply["code"], bridge.PATH_OUTSIDE_SPEC, reply)
        self.assertIsNone(stub.argv, "nothing was spawned")
        self.assertEqual(fixtures.snapshot(self.root)["runs"], 1)

    def test_a_suffix_outside_the_declared_set_is_refused(self):
        (self.workspace / "spec" / "flow.txt").write_text("# x\n", encoding="utf-8")
        reply = bridge.handle(
            self.root, self.request(spec="spec/flow.txt"), workspace=self.workspace,
            spawn=self.Stub(),
        )
        self.assertEqual(reply["code"], bridge.PATH_OUTSIDE_SPEC)

    def test_a_bad_phase_is_refused_before_any_containment_check(self):
        stub = self.Stub()
        reply = bridge.handle(
            self.root, self.request(phase="staging"), workspace=self.workspace, spawn=stub
        )
        self.assertEqual(reply["code"], bridge.BAD_PHASE)
        self.assertIsNone(stub.argv)

    def test_a_declined_confirmation_records_no_spawn(self):
        stub = self.Stub()
        request = self.request()
        request.pop("confirm")
        reply = bridge.handle(self.root, request, workspace=self.workspace, spawn=stub)
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertIsNone(stub.argv)


class EntryPointTests(unittest.TestCase):
    """`RD-83`: one documented invocation, and it is the only one."""

    def test_the_module_documents_one_command(self):
        self.assertEqual(
            bridge.ACTIONS,
            ("control", "rotate", "launch", "usage", "provider", "model", "catalogue", "consult",
             "project", "alerts"),
        )
        with mock.patch.object(bridge, "family_available", return_value=False), \
             redirect_stderr(io.StringIO()):
            self.assertEqual(bridge.main(["serve"]), 1)

    def test_the_module_dispatch_is_the_second_main_block_of_the_package(self):
        source = (REPO_ROOT / "orchestration" / "bridge.py").read_text(encoding="utf-8")
        self.assertIn('if __name__ == "__main__":', source)
        self.assertIn("sys.exit(main())", source)

    def test_no_web_service_dispatch_exists(self):
        source = (REPO_ROOT / "orchestration" / "__main__.py").read_text(encoding="utf-8")
        self.assertNotIn("--service", source)
        self.assertNotIn("bridge_module", source)

    def test_the_service_creates_no_endpoint_when_the_family_is_absent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "state"
            seeder.seed(root, runs=1, running=False, questions=False)
            with mock.patch.object(bridge, "family_available", return_value=False), \
                 redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
                status = bridge.serve(root)
            self.assertEqual(status, 1)
            self.assertFalse(bridge.endpoint(root).exists())


if __name__ == "__main__":
    unittest.main()
