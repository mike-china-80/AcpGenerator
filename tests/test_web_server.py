"""The loopback page: its route table, its five headers, its one CSP literal.

The server is started in-process on port 0, so the tests use one loopback socket
and no external address. Every "absent" or "refused" assertion is paired with a
positive control on the same socket: the page that must render is fetched, the
`Allow` that must be exact is read, and the header set is compared with the five
names and values **written out here from `R-A-50`/`R-A-51`**, never read from
`server.HEADERS` - a check that took its expectation from the module's own
constant would stay green while the module dropped a header (`TS-4-01`).
"""

import html
import http.client
import io
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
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
from orchestration.web import gate, reader, server  # noqa: E402

#: `R-A-50`'s literal, as the authority prints it, and `R-A-51`'s four
#: companions with their values: the whole set, in the test's own words.
CONSOLE_HEADERS = (
    (
        "Content-Security-Policy",
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
        "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    ),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("Cache-Control", "no-store"),
    ("X-Frame-Options", "DENY"),
)

#: Every other name a response may carry: framing, type and the one `Allow` a
#: `405` needs. Anything else is the "sixth header" `R-A-51` forbids.
PERMITTED_OTHER_HEADERS = ("Content-Type", "Content-Length", "Date", "Allow")
FORBIDDEN_HEADER_NAMES = (
    "Server",
    "X-Powered-By",
    "Set-Cookie",
    "Strict-Transport-Security",
    "Link",
)


def header_problems(received):
    """Why ``received`` is not `R-A-51`'s exact set; empty when it is the set."""

    problems = []
    for name, value in CONSOLE_HEADERS:
        if received.get(name) != value:
            problems.append(f"{name} is {received.get(name)!r}")
    permitted = {name for name, _ in CONSOLE_HEADERS} | set(PERMITTED_OTHER_HEADERS)
    beyond = sorted(set(received) - permitted)
    if beyond:
        problems.append(f"headers beyond the five: {beyond}")
    return problems


def store_without_a_step_table(root):
    """A console store whose `steps` table is gone: the open succeeds, the read raises.

    `R-OG-4.7`'s opener and the write service share one precondition (`RG-08`),
    and its schema limb requires one table - `runs` - so a **stamped file with no
    schema at all** is now refused at the open instead of raising inside the
    handler (`AbsentStateTests.test_a_stamped_store_with_no_schema_is_refused`).
    This fixture keeps the `ISO-4-02` path reachable: the probe passes and the
    first read of `steps` raises `sqlite3.OperationalError` inside the handler.
    """

    seeder.seed(root, runs=1, running=False, questions=False)
    connection = sqlite3.connect(Path(root) / gate.STATE_FILE_NAME)
    try:
        connection.execute("DROP TABLE steps")
        connection.commit()
    finally:
        connection.close()


def drifted_schema_store(root):
    """A console-stamped store whose `runs` table lost a column the page prints.

    The drift is made on a real seeded store, by dropping `kind` - a statement
    SQLite 3.35 and later accept. Every read before the page's own row access
    succeeds, and ``run["kind"]`` then raises `IndexError`, which is the class the
    read tier's original enumerated catch list did not name (`TS-5-01`).
    """

    seeder.seed(root, runs=1, running=False, questions=False)
    connection = sqlite3.connect(Path(root) / gate.STATE_FILE_NAME)
    try:
        connection.execute("ALTER TABLE runs DROP COLUMN kind")
        connection.commit()
    finally:
        connection.close()


#: What the page prints, one hostile value per field and a quote in two of them:
#: a field is a limb, so dropping `_escape` from one of them reddens this file
#: (`TS-6-03`), and `html.escape`'s `quote=True` argument has a subject
#: (`ISO-5-01`).
HOSTILE_ID = "<script>alert(1)</script>"
HOSTILE_KIND = "<img src=x onerror=alert(1)>"
HOSTILE_CREATED = "2026-01-01\" onmouseover='x'"
HOSTILE_PHASE = "<b>dev</b>"
HOSTILE_AUTHORITY = "127.0.0.1:1\" onload=\"x"
HOSTILE_VERDICT = "<script>alert(2)</script>"
PRINTED_STORE_FIELDS = (HOSTILE_ID, HOSTILE_KIND, HOSTILE_CREATED)


def seeded_with_hostile_values(root):
    """A console store whose printed fields each carry markup and two quotes."""

    seeder.seed(root, runs=1, running=False, questions=False)
    connection = sqlite3.connect(Path(root) / gate.STATE_FILE_NAME)
    try:
        connection.execute(
            "UPDATE runs SET id = ?, kind = ?, created = ?, phase = ?",
            (HOSTILE_ID, HOSTILE_KIND, HOSTILE_CREATED, HOSTILE_PHASE),
        )
        connection.commit()
    finally:
        connection.close()


class RunningServer:
    """One seeded root, one loopback server on a free port, one thread.

    The root outlives this object (`RG-46`) and lives in this process's own tree
    (`RG-51`, `RG-55`): it used to be a :class:`tempfile.TemporaryDirectory`
    deleted in ``close()``, and a class whose own ``setUpClass`` built a root then
    measured a store open refusing inside it at `7671b43`. It is seeded again if
    it disappears anyway, and swept when the interpreter exits - not here.
    """

    def __init__(self, runs=2, build=None):
        self.root = fixtures.new_root() / "state"
        self._seed = (runs, build)
        self._plant()
        self.server = server.build_server(self.root, 0, allow_degraded=True)
        self.port = self.server.server_address[1]
        self.authority = self.server.authority
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def _plant(self):
        """Write the seed this object re-writes if its root disappears (`RG-51`)."""

        runs, build = self._seed
        if build is None:
            self.run_ids = seeder.seed(self.root, runs=runs, running=False, questions=False)
        else:
            self.root.mkdir(parents=True, exist_ok=True)
            build(self.root)
            self.run_ids = []
        fixtures.restore_when_absent(self.root, self._plant)

    def close(self):
        """Stop the server; the root stays where it was seeded (`RG-46`)."""

        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=10)

    def request(self, method, path, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request(method, path, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read().decode("utf-8")
        finally:
            connection.close()

    def raw(self, payload):
        """Send bytes as they are, so an absent Host or a huge header is expressible."""

        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as connection:
            connection.sendall(payload)
            chunks = []
            while True:
                chunk = connection.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
        return b"".join(chunks).decode("latin-1")


class FixtureStoreOpenTests(unittest.TestCase):
    """`RG-41`, `RS-200`: the harness's own store open is retried, and it says why.

    Two of six full-discover runs at `35567bb`, read in two independent sessions,
    answered `FAILED (errors=1, skipped=11)` at a mutating-route item whose first
    act is a snapshot of the seeded root, and the traceback ended at the fixture:
    `sqlite3.OperationalError: unable to open database file`, while the module on
    its own was green 53/53. The fixture opened once, with no retry and no
    diagnostic, so the mechanism stayed unnamed for four rounds and the green under
    plan §10.1 became a claim a second session could not reproduce.
    """

    def test_a_transient_refusal_is_retried_and_the_store_still_opens(self):
        """Two refusals then the real open: the fixture absorbs the transient."""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seeder.seed(root, runs=1, running=False, questions=False)
            refused = sqlite3.OperationalError("unable to open database file")
            original = sqlite3.connect
            attempts = []

            def flaky(*args, **kwargs):
                attempts.append(args)
                if len(attempts) < fixtures.CONNECT_ATTEMPTS:
                    raise refused
                return original(*args, **kwargs)

            with mock.patch.object(fixtures.sqlite3, "connect", flaky):
                connection = fixtures.connect(root)
            try:
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM runs").fetchone()[0], 1
                )
            finally:
                connection.close()
            self.assertEqual(len(attempts), 3, attempts)
            self.assertEqual(
                len(attempts), fixtures.CONNECT_ATTEMPTS,
                "the constant the failure sentence prints (`RG-49`)",
            )
            self.assertEqual(fixtures.snapshot(root)["runs"], 1,
                             "the snapshot reads the retried store")

    def test_the_last_failure_names_the_path_the_interpreter_and_the_existence(self):
        """A retry that succeeds leaves nothing behind: the last failure must explain.

        The same class `RD-152` fixed by failing on the last error, so a real
        breakage still reddens: this item refuses all three attempts and reads the
        sentence a session would have to work from.
        """

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state_file = root / fixtures.STATE_FILE
            refused = sqlite3.OperationalError("unable to open database file")
            calls = []

            def always_refused(*args, **kwargs):
                calls.append(args)
                raise refused

            with mock.patch.object(fixtures.sqlite3, "connect", always_refused), \
                 mock.patch.object(fixtures.time, "sleep"):
                with self.assertRaises(sqlite3.OperationalError) as caught:
                    fixtures.connect(root)
        sentence = str(caught.exception)
        self.assertEqual(len(calls), 3, sentence)
        self.assertEqual(
            len(calls), fixtures.CONNECT_ATTEMPTS,
            "the constant the failure sentence prints (`RG-49`)",
        )
        self.assertIn(str(state_file), sentence)
        self.assertIn(f"os.name={os.name}", sentence)
        self.assertIn("file_exists=False", sentence)
        self.assertIn("directory_exists=True", sentence)
        self.assertIn("unable to open database file", sentence)

    def test_the_window_is_wider_than_the_condition_it_absorbs(self):
        """`RG-46`: three attempts 0.05 s apart was a 0.10 s window, and the
        tenth review measured the store refusal outliving it at `7671b43`.

        Measured from the shipped loop rather than read off the constant: the
        pauses the loop actually takes are recorded and must span the literal
        floor `RG-54` pinned. Comparing against `sum(CONNECT_PAUSES)` would move
        with the constant and stay green on a 90 % cut, which is the vacuity
        `RG-49` removed from the two items beside this one.
        """

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seeder.seed(root, runs=1, running=False, questions=False)
            refused = sqlite3.OperationalError("unable to open database file")
            pauses = []

            def always_refused(*args, **kwargs):
                raise refused

            with mock.patch.object(fixtures.sqlite3, "connect", always_refused), \
                 mock.patch.object(fixtures.time, "sleep", pauses.append):
                with self.assertRaises(sqlite3.OperationalError):
                    fixtures.connect(root)
        self.assertEqual(len(pauses), 2, pauses)
        self.assertGreaterEqual(sum(pauses), 1.0,
                                f"the window the retry spans: {pauses}")

    def test_the_diagnostic_names_why_the_stat_refused(self):
        """`RG-46`, `RS-209`: two `False` facts cannot tell absent from unstatable.

        `Path.is_file()`/`is_dir()` swallow `OSError`, so the live occurrence in
        the tenth review read `file_exists=False directory_exists=False` whether
        the root had been removed, could not be read, or could not be stat-ed.
        Each subject now carries its own `os.stat` outcome.
        """

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "gone"
            refused = sqlite3.OperationalError("unable to open database file")

            def always_refused(*args, **kwargs):
                raise refused

            with mock.patch.object(fixtures.sqlite3, "connect", always_refused), \
                 mock.patch.object(fixtures.time, "sleep"):
                with self.assertRaises(sqlite3.OperationalError) as caught:
                    fixtures.connect(root)
        sentence = str(caught.exception)
        self.assertIn("file_exists=False", sentence)
        self.assertIn("directory_exists=False", sentence)
        self.assertIn("file_stat=unstatable:FileNotFoundError", sentence)
        self.assertIn("directory_stat=unstatable:FileNotFoundError", sentence)
        with tempfile.TemporaryDirectory() as directory:
            present = fixtures.store_diagnostics(Path(directory) / "absent")
        self.assertIn("directory_stat=directory", present)
        self.assertNotIn("directory_stat=unstatable:", present)

    def test_the_root_outlives_the_fixture_that_served_it(self):
        """`RG-46`: the root is no longer a `TemporaryDirectory` a tearDown deletes.

        The tenth review measured a store open refusing inside a class whose own
        `setUpClass` had built the root, and the only code that can delete a live
        root is the fixture's own cleanup. It is gone: the root is left where the
        seeder wrote it, as a real writer leaves its root.
        """

        running = RunningServer(runs=1)
        store = Path(running.root) / fixtures.STATE_FILE
        running.close()
        self.assertTrue(store.is_file(), store)
        self.assertEqual(fixtures.snapshot(running.root)["runs"], 1)

    def test_the_fixture_root_is_created_where_the_process_owns_it(self):
        """`RG-51`: the roots left the directory an OS reaper owns.

        Three sessions watched whole ``console-fixture-*`` populations fall to
        zero in the system temporary directory while roots created and watched by
        hand survived, so the fixture root is now created inside this process's
        own ``build/`` tree - untracked, and swept by this process alone.
        """

        root = fixtures.new_root()
        self.assertTrue(root.is_dir(), root)
        self.assertEqual(Path(root).parent, fixtures.process_tree())
        self.assertIn(fixtures.FIXTURE_TREE, Path(root).parents)
        system_temp = Path(tempfile.gettempdir()).resolve()
        self.assertNotIn(system_temp, [path.resolve() for path in Path(root).parents])
        self.assertEqual(fixtures.process_tree(), fixtures.process_tree(),
                         "one tree per process, not one per call")

    def test_the_sweep_removes_the_roots_it_was_given_and_no_neighbour(self):
        """`RG-55`: the retention rule deletes unambiguously, and nothing else.

        A tree of this item's own is swept whole; a root of another tree, which a
        live fixture may still be reading, is untouched.
        """

        tree = Path(tempfile.mkdtemp(prefix="swept-tree-"))
        neighbour_tree = Path(tempfile.mkdtemp(prefix="kept-tree-"))
        try:
            made = [fixtures.new_root(tree=tree) for _ in range(2)]
            kept = fixtures.new_root(tree=neighbour_tree)
            fixtures.sweep_tree(tree)
            self.assertFalse(tree.exists(), tree)
            self.assertTrue(all(not path.exists() for path in made), made)
            self.assertTrue(kept.is_dir(),
                            "a sweep of another tree leaves this one alone")
        finally:
            fixtures.sweep_tree(tree)
            fixtures.sweep_tree(neighbour_tree)

    def test_the_process_tree_is_swept_when_the_interpreter_exits(self):
        """`RG-55`, `RG-58`: the rule is measured at exit, with a store still open.

        In-process sweeping cannot be measured without deleting the roots of the
        fixtures around it, so the item reads the rule where it fires: a child
        interpreter creates a root, **opens its store and leaves the handle open**,
        and the tree is gone when it exits. That is the shape the twelfth review
        measured - `rmtree` refuses a database file a live connection still holds,
        and `ignore_errors=True` hid the refusal - so the item can redden on the
        failure it is now the control for; a child that only created a bare root
        could not (`RS-221`).
        """

        script = (
            "import sys\n"
            f"sys.path[:0] = [{str(REPO_ROOT)!r}, {str(TESTS_DIR)!r}]\n"
            "import support.seed_orchestration as seeder\n"
            "import support.web_fixtures as fixtures\n"
            "root = fixtures.new_root() / 'state'\n"
            "seeder.seed(root, runs=1, running=False, questions=False)\n"
            "handle = fixtures.connect(root)\n"
            "print(root)\n"
            "print(fixtures.process_tree())\n"
            "print(handle.execute('SELECT COUNT(*) FROM runs').fetchone()[0])\n"
        )
        completed = subprocess.run(
            [sys.executable, "-B", "-c", script], cwd=str(TESTS_DIR),
            capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        root, tree, runs = completed.stdout.split()
        self.assertEqual(runs, "1", "the child left a live store behind it")
        self.assertTrue(root.startswith(tree), completed.stdout)
        self.assertFalse(Path(tree).exists(), f"the tree the child created: {tree}")

    def test_a_tree_a_live_handle_holds_is_counted_and_not_swallowed(self):
        """`RG-58`: `ignore_errors=True` made one refusal a silent no-op.

        Two of seven full discovers ended with 7 MB and 10 MB of fixture residue
        while every carrier read "0 entries / 0 bytes". A store connection this
        item still holds makes `rmtree` refuse the database file, and the sweep must
        say so - record the tree with its entries and bytes and answer `False` -
        instead of reporting a removal that did not happen. Closing the handle the
        fixture tracks is what makes the second sweep remove it.
        """

        tree = Path(tempfile.mkdtemp(prefix="held-tree-"))
        root = tree / "state"
        seeder.seed(root, runs=1, running=False, questions=False)
        handle = fixtures.connect(root)
        try:
            # The refusal is planted: Windows refuses to unlink a held database, a
            # POSIX host unlinks it, and the sweep's answer must not depend on which.
            with mock.patch("shutil.rmtree"):
                self.assertFalse(fixtures.sweep_tree(tree), "a held store is not removed")
            self.assertTrue(tree.exists(), tree)
            survivors = [
                entry for entry in fixtures.SWEEP_SURVIVORS if entry[0] == tree
            ]
            self.assertEqual(len(survivors), 1, fixtures.SWEEP_SURVIVORS)
            _tree, entries, size = survivors[0]
            self.assertGreater(entries, 0, "the survivor is counted, not assumed")
            self.assertGreater(size, 0, "the survivor's bytes are counted")
        finally:
            fixtures.STORE_HANDLES.remove(handle)
            handle.close()
            fixtures.SWEEP_SURVIVORS[:] = [
                entry for entry in fixtures.SWEEP_SURVIVORS if entry[0] != tree
            ]
        self.assertTrue(fixtures.sweep_tree(tree), "after the handle is closed")
        self.assertFalse(tree.exists(), tree)

    def test_the_survivor_line_names_a_tree_without_its_absolute_path(self):
        """`RG-64`: the residue line printed the whole path, account name included.

        The controls this module keeps for the sweep use trees in the system
        temporary directory, so printing the tree verbatim put the local account
        name on the channel an unattended run reads - `RS-206`'s class - and the
        plan's own red-first practice invites pasting that line into a carrier. A
        tree inside `FIXTURE_TREE` is named relative to it; any other tree is named
        by its own directory name. The two counts are untouched.
        """

        inside = fixtures.FIXTURE_TREE / "4242-survivor"
        outside = Path(tempfile.gettempdir()) / "held-tree-4242"
        planted = [(inside, 1, 1), (outside, 2, 3)]
        fixtures.SWEEP_SURVIVORS.extend(planted)
        captured = io.StringIO()
        try:
            with redirect_stderr(captured):
                fixtures._report_survivors()
        finally:
            fixtures.SWEEP_SURVIVORS[:] = [
                entry for entry in fixtures.SWEEP_SURVIVORS if entry not in planted
            ]
        printed = captured.getvalue()
        self.assertIn("4242-survivor (1 entries, 1 bytes)", printed)
        self.assertIn("held-tree-4242 (2 entries, 3 bytes)", printed)
        self.assertNotIn(str(fixtures.FIXTURE_TREE), printed,
                         "a tree the fixture owns is named relative to it")
        self.assertNotIn(str(Path(tempfile.gettempdir())), printed,
                         "a tree outside it is named by its own name")
        self.assertNotRegex(printed, r"[A-Za-z]:[\\/]",
                            "the line carries no absolute path at all")

    def test_a_refused_restore_still_names_the_store_and_its_facts(self):
        """`RG-59`: a restorer that raises must not replace the named refusal.

        Measured at the twelfth review with `CONNECT_ATTEMPTS = 1`: a restorer
        raising `PermissionError` handed the caller `PermissionError: [Errno 13]
        restore refused`, and the sentence carried no `file_stat=`, no
        `directory_stat=` and no attempts count - the diagnostics `RG-46` added and
        `RS-209` was discharged on, unreachable on the path the restore limb
        introduced. The restore is now the attempt's own failure, so it is retried
        and the last one is raised with those facts.
        """

        root = fixtures.new_root() / "state"

        def refuse():
            raise PermissionError(13, "restore refused")

        fixtures.restore_when_absent(root, refuse)
        try:
            with mock.patch.object(fixtures, "CONNECT_ATTEMPTS", 2), \
                 mock.patch.object(fixtures.time, "sleep"):
                with self.assertRaises(PermissionError) as caught:
                    fixtures.connect(root)
        finally:
            fixtures.RESTORERS.pop(Path(root), None)
        sentence = str(caught.exception)
        self.assertIn("restore refused", sentence)
        self.assertIn("file_stat=", sentence)
        self.assertIn("directory_stat=", sentence)
        self.assertIn("2 attempts on the fixture's store", sentence)

    def test_an_absent_root_is_seeded_again_before_the_next_attempt(self):
        """`RG-51`(b): a retry cannot outlast a deletion, so the root comes back.

        The eleventh review's three reds all carried
        `directory_stat=unstatable:FileNotFoundError`: the window was never the
        mechanism. The store of a root whose directory is gone is now written
        again before the next attempt - and only then, so an unconditional
        re-seed cannot sit under a byte-identity comparison.
        """

        root = fixtures.new_root() / "state"
        seeder.seed(root, runs=1, running=False, questions=False)
        restored = []

        def restore():
            restored.append(root)
            seeder.seed(root, runs=1, running=False, questions=False)

        fixtures.restore_when_absent(root, restore)
        shutil.rmtree(root.parent)
        self.assertFalse(root.exists(), "the plant removed the whole root")
        connection = fixtures.connect(root)
        try:
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM runs").fetchone()[0], 1
            )
        finally:
            connection.close()
        self.assertEqual(len(restored), 1, restored)
        self.assertEqual(fixtures.snapshot(root)["runs"], 1)

    def test_a_present_root_is_never_seeded_again(self):
        """The control for the limb above: a root that is still there is left alone."""

        root = fixtures.new_root() / "state"
        seeder.seed(root, runs=1, running=False, questions=False)
        restored = []
        fixtures.restore_when_absent(root, lambda: restored.append(True))
        connection = fixtures.connect(root)
        connection.close()
        self.assertEqual(restored, [], "a present root is not re-seeded")


class PageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.running = RunningServer(runs=3)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_page_lists_the_runs_with_their_phase(self):
        status, headers, body = self.running.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        for run_id in self.running.run_ids:
            self.assertIn(run_id, body)
        self.assertIn("dev", body)
        # `RD-90`: the copy says what is read and where the three writes go. The
        # sentence it replaces ("read-only in this build") is false once the
        # mutating routes land, and a false sentence inside the served markup is
        # exactly what the refusal scan refuses.
        self.assertIn("go through the host-side write service", body)
        self.assertNotIn("read-only in this build", body)

    def test_the_container_is_named_once_and_no_external_url_is_served(self):
        _, _, body = self.running.request("GET", "/")
        self.assertEqual(body.lower().count("not in this build"), 1, "one refusal row")
        self.assertIn("RS-01", body)
        self.assertNotIn("://", body)

    def test_the_page_carries_the_in_process_accessibility_set(self):
        """`R-OG-4.5`: the structure a keyboard and a screen reader need, in bytes.

        The no-script limb is the **guard move** of `RD-86`: the page now carries
        one same-origin `app.js` under the pinned CSP, and no inline script and no
        inline style. A page that lost the external reference, gained a second
        one, or inlined a handler reddens here.
        """

        _, _, body = self.running.request("GET", "/")
        self.assertIn('<html lang="en">', body)
        self.assertIn("<h1>", body)
        self.assertIn('scope="col"', body)
        self.assertIn("<th", body)
        self.assertNotIn("<script>", body, "no inline script")
        self.assertNotIn("style=", body, "no inline style")
        self.assertEqual(body.count("<script "), 1, "one script element")
        self.assertIn('<script src="/app.js" defer></script>', body)
        self.assertNotIn("onclick", body)
        self.assertNotIn('type="password"', body)

    def test_the_five_headers_are_exactly_the_spec_set_on_200_403_404_405(self):
        """`R-A-51`: the five names, their values, and no sixth header.

        Four statuses, one of them a real `405` - a `POST` carrying this page's
        own `Origin`, so the refusal comes from the route table and not from the
        `Origin` gate - and a fifth leg for the absent-`Origin` `403` of
        `R-OG-4.10`.
        """

        cases = (
            ("GET", "/", {}, 200),
            ("GET", "/", {"Host": "elsewhere.test"}, 403),
            ("POST", "/", {}, 403),
            ("GET", "/no-such-page", {}, 404),
            ("POST", "/", {"Origin": f"http://{self.running.authority}"}, 405),
        )
        for method, path, headers, expected in cases:
            with self.subTest(status=expected, method=method, path=path):
                status, received, body = self.running.request(method, path, headers)
                self.assertEqual(status, expected)
                self.assertEqual(header_problems(received), [])
                self.assertNotEqual(body, "", "a refusal still answers a body")

    def test_a_planted_dropped_name_and_a_planted_sixth_header_both_redden(self):
        """The control on the set comparison: it must be able to fail."""

        _, clean, _ = self.running.request("GET", "/")
        self.assertEqual(header_problems(clean), [], "the control must read green first")

        dropped = tuple(pair for pair in server.HEADERS if pair[0] != "X-Frame-Options")
        with mock.patch.object(server, "HEADERS", dropped):
            _, planted, _ = self.running.request("GET", "/")
        self.assertIsNone(planted.get("X-Frame-Options"))
        self.assertTrue(header_problems(planted), "a dropped name must redden the set")

        widened = server.HEADERS + (("Access-Control-Allow-Origin", "*"),)
        with mock.patch.object(server, "HEADERS", widened):
            _, planted, _ = self.running.request("GET", "/")
        self.assertEqual(planted.get("Access-Control-Allow-Origin"), "*")
        self.assertTrue(header_problems(planted), "a sixth header must redden the set")

    def test_no_response_carries_a_server_banner(self):
        """`R-A-51`: no `Server` banner, no `X-Powered-By`, on any answer."""

        cases = (
            ("GET", "/", {}),
            ("GET", "/", {"Host": "elsewhere.test"}),
            ("GET", "/no-such-page", {}),
            ("POST", "/", {"Origin": f"http://{self.running.authority}"}),
        )
        for method, path, headers in cases:
            with self.subTest(method=method, path=path, headers=headers):
                _, received, _ = self.running.request(method, path, headers)
                for forbidden in FORBIDDEN_HEADER_NAMES:
                    self.assertNotIn(forbidden, received)
        # The control: the raw status line and header block carry no banner either,
        # so the assertion above is not reading a header the client dropped.
        raw = self.running.raw(b"GET / HTTP/1.1\r\nHost: " + self.running.authority.encode() + b"\r\n\r\n")
        self.assertIn(" 200 ", raw.splitlines()[0])
        self.assertNotIn("Server:", raw)
        self.assertNotIn("orchestrator-web", raw)

    def test_the_csp_literal_is_the_spec_value_and_admits_the_page_assets(self):
        literal = server.CSP_LITERAL
        # Byte-equal to `R-A-50` as this test writes it out; the control is
        # `acpgen gui`'s literal, which would pass a weaker check and leave the
        # page unrenderable.
        self.assertEqual(literal, CONSOLE_HEADERS[0][1])
        self.assertNotEqual(literal, "default-src 'none'")
        for limb in ("script-src 'self'", "style-src 'self'", "img-src 'self'", "connect-src 'self'"):
            self.assertIn(limb, literal)
        for refused in ("*", "unsafe-inline", "unsafe-eval", "data:", "nonce-"):
            self.assertNotIn(refused, literal)

    def test_the_stylesheet_is_served_from_the_same_origin(self):
        status, headers, body = self.running.request("GET", "/app.css")
        self.assertEqual(status, 200)
        self.assertIn("text/css", headers["Content-Type"])
        self.assertIn("--ink", body)

    def test_a_foreign_host_is_refused_before_routing(self):
        status, _, body = self.running.request("GET", "/", {"Host": "elsewhere.test"})
        self.assertEqual(status, 403)
        self.assertEqual(body, server.BODY_FORBIDDEN)

    def test_an_absent_host_is_refused(self):
        raw = self.running.raw(b"GET / HTTP/1.1\r\n\r\n")
        self.assertIn(" 403 ", raw.splitlines()[0])
        self.assertIn("Content-Security-Policy", raw)

    def test_a_foreign_origin_is_refused_and_the_page_origin_is_not(self):
        status, _, _ = self.running.request("GET", "/", {"Origin": "http://elsewhere.test"})
        self.assertEqual(status, 403)
        # Positive control: the same request carrying this page's own origin.
        status, _, _ = self.running.request(
            "GET", "/", {"Origin": f"http://{self.running.authority}"}
        )
        self.assertEqual(status, 200)

    def test_post_is_405_with_the_rows_own_allow(self):
        status, headers, body = self.running.request(
            "POST", "/", {"Origin": f"http://{self.running.authority}"}
        )
        self.assertEqual(status, 405)
        self.assertEqual(headers["Allow"], "HEAD, GET")
        self.assertEqual(body, server.BODY_METHOD)

    def test_an_unknown_path_is_404(self):
        status, _, body = self.running.request("GET", "/no-such-page")
        self.assertEqual(status, 404)
        self.assertEqual(body, server.BODY_NOT_FOUND)

    def test_the_header_cap_refuses_an_oversized_request(self):
        oversized = b"X-Pad: " + b"a" * 9000 + b"\r\n"
        raw = self.running.raw(b"GET / HTTP/1.1\r\nHost: " + self.running.authority.encode() + b"\r\n" + oversized + b"\r\n")
        self.assertIn(" 431 ", raw.splitlines()[0])

    def test_serving_the_page_moves_no_byte(self):
        before = reader.status_lines(self.running.root, self.running.run_ids[0])
        digest_before = (self.running.root / "state.sqlite3").read_bytes()
        self.running.request("GET", "/")
        self.assertEqual((self.running.root / "state.sqlite3").read_bytes(), digest_before)
        self.assertEqual(
            reader.status_lines(self.running.root, self.running.run_ids[0]), before
        )


class UnreadableStoreTests(unittest.TestCase):
    """`ISO-4-02`: a read that raises after a good connect answers `503`."""

    def test_a_read_that_fails_answers_503_with_one_masked_line(self):
        running = RunningServer(build=store_without_a_step_table)
        try:
            with redirect_stderr(io.StringIO()) as captured:
                status, received, body = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 503)
        self.assertEqual(body, server.BODY_UNAVAILABLE)
        self.assertEqual(header_problems(received), [])
        lines = [line for line in captured.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("warning "), lines[0])
        # This store's own text is `no such table: steps` and names no path, so the
        # no-path property is asserted where the plant carries one
        # (`test_the_masked_line_names_no_path_when_the_error_text_carries_one`);
        # what this item proves is the sentence itself - a class name and nothing
        # from the exception's text - and the traceback's absence.
        self.assertEqual(
            lines[0], "warning the console state could not be read (OperationalError)"
        )
        self.assertNotIn("Traceback", captured.getvalue())

    def test_the_same_store_serves_normally_once_it_has_a_schema(self):
        """The control: the `503` above is the schema, not the harness."""

        def seeded(root):
            seeder.seed(root, runs=1, running=False, questions=False)

        running = RunningServer(build=seeded)
        try:
            status, received, body = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 200)
        self.assertEqual(header_problems(received), [])
        self.assertIn("go through the host-side write service", body)


class TotalErrorPathTests(unittest.TestCase):
    """`TS-5-01`: a failed read answers a status line and one masked line, always.

    Three limbs, one per way the defect showed: a real class the module had never
    enumerated (`IndexError` on a drifted schema), the catch narrowed back to the
    pre-fix class list - the control that proves the first check can redden - and
    a failure raised outside `_dispatch`, which the library's own printer would
    have written as a traceback naming local paths.
    """

    def test_a_drifted_schema_answers_503_with_one_masked_line(self):
        running = RunningServer(build=drifted_schema_store)
        try:
            with redirect_stderr(io.StringIO()) as captured:
                status, received, body = running.request("GET", "/")
            self.assertEqual(status, 503)
            self.assertEqual(body, server.BODY_UNAVAILABLE)
            self.assertEqual(header_problems(received), [])
            text = captured.getvalue()
            lines = [line for line in text.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertTrue(lines[0].startswith("warning "), lines[0])
            self.assertIn("IndexError", lines[0])
            self.assertNotIn("Traceback", text)

            # The same class, its text carrying the state file's path. This
            # store's own message (`No item with that key`) names no path, so the
            # no-path limbs below need a plant that does - otherwise a demoted
            # mask leaves them green (`TS-6-04`).
            failure = IndexError(str(running.root / gate.STATE_FILE_NAME))
            with mock.patch.object(server, "render_page", side_effect=failure), \
                 redirect_stderr(io.StringIO()) as pathed:
                status, received, body = running.request("GET", "/")
            self.assertEqual(status, 503)
            self.assertEqual(body, server.BODY_UNAVAILABLE)
            self.assertEqual(header_problems(received), [])
            path_text = pathed.getvalue()
            path_lines = [line for line in path_text.splitlines() if line.strip()]
            self.assertEqual(len(path_lines), 1, path_lines)
            self.assertTrue(path_lines[0].startswith("warning "), path_lines[0])
            self.assertIn("IndexError", path_lines[0])
            self.assertNotIn(str(running.root), path_text)
            self.assertNotIn("state.sqlite3", path_text)
            self.assertNotIn("Traceback", path_text)
            # The control: the raw text puts the path back on the line.
            with mock.patch.object(server, "render_page", side_effect=failure), \
                 mock.patch.object(server, "masked", str), \
                 redirect_stderr(io.StringIO()) as demoted:
                status, _, _ = running.request("GET", "/")
            self.assertEqual(status, 503)
            self.assertIn("state.sqlite3", demoted.getvalue())
        finally:
            running.close()

    def test_narrowing_the_catch_back_to_a_class_list_reddens_the_check(self):
        """The control: the pre-fix class list answers no status line at all."""

        running = RunningServer(build=drifted_schema_store)
        try:
            with mock.patch.object(server, "READ_FAILURES", (sqlite3.Error,)), \
                 redirect_stderr(io.StringIO()) as captured:
                with self.assertRaises(http.client.RemoteDisconnected):
                    running.request("GET", "/")
            text = captured.getvalue()
            lines = [line for line in text.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertIn("IndexError", lines[0])
            self.assertNotIn("Traceback", text, "the printer override still masks the backstop")
        finally:
            running.close()

    def test_the_masked_line_names_no_path_when_the_error_text_carries_one(self):
        """`TS-5-02`: the fixture's own text carries the root, so the check can fail."""

        running = RunningServer(runs=1)
        try:
            failure = sqlite3.OperationalError(str(running.root / gate.STATE_FILE_NAME))
            with mock.patch.object(server, "render_page", side_effect=failure):
                with redirect_stderr(io.StringIO()) as captured:
                    status, received, body = running.request("GET", "/")
            self.assertEqual(status, 503)
            self.assertEqual(body, server.BODY_UNAVAILABLE)
            self.assertEqual(header_problems(received), [])
            text = captured.getvalue()
            lines = [line for line in text.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertTrue(lines[0].startswith("warning "), lines[0])
            self.assertNotIn(str(running.root), text)
            self.assertNotIn("state.sqlite3", text)
            self.assertNotIn("Traceback", text)
            # The control: demoting the masking to the raw text puts the path back,
            # which is what this check refuses.
            with mock.patch.object(server, "masked", str), \
                 mock.patch.object(server, "render_page", side_effect=failure):
                with redirect_stderr(io.StringIO()) as demoted:
                    status, _, _ = running.request("GET", "/")
            self.assertEqual(status, 503)
            self.assertIn("state.sqlite3", demoted.getvalue())
        finally:
            running.close()

    def test_a_failure_outside_the_dispatch_prints_one_line_and_no_traceback(self):
        """`RD-33`: the library's printer is replaced, not only the catch tuple.

        The plant's text carries the state file's path, so the no-path assertion
        is a property this item can prove (`TS-6-04`): with `masked` demoted the
        path reaches the line and the control below reddens.
        """

        running = RunningServer(runs=1)
        try:
            failure = RuntimeError(str(running.root / gate.STATE_FILE_NAME))
            with mock.patch.object(
                server.ConsoleHandler, "_dispatch", side_effect=failure
            ), redirect_stderr(io.StringIO()) as captured:
                with self.assertRaises(http.client.RemoteDisconnected):
                    running.request("GET", "/")
            text = captured.getvalue()
            lines = [line for line in text.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertTrue(lines[0].startswith("warning "), lines[0])
            self.assertIn("RuntimeError", lines[0])
            self.assertNotIn("Traceback", text)
            self.assertNotIn(str(running.root), text)
            self.assertNotIn("state.sqlite3", text)
            # The control: the raw text puts the path back on the line.
            with mock.patch.object(server.ConsoleHandler, "_dispatch", side_effect=failure), \
                 mock.patch.object(server, "masked", str), \
                 redirect_stderr(io.StringIO()) as demoted:
                with self.assertRaises(http.client.RemoteDisconnected):
                    running.request("GET", "/")
            self.assertIn("state.sqlite3", demoted.getvalue())
        finally:
            running.close()


class EscapingTests(unittest.TestCase):
    """`R-OG-4.6`: every value the page prints is escaped - field by field, quotes too.

    A hostile value reaches the page through the read-only opener, so the escaping
    is the page's only defence behind the CSP. Each printed field is its own limb,
    so dropping `_escape` from one of them reddens this file instead of passing on
    a sibling's escaping (`TS-6-03`), and the two quote characters are asserted in
    their escaped form because `html.escape`'s default would leave them raw
    (`ISO-5-01`). The controls demote the escaper in both ways those defects take.
    """

    def test_every_printed_store_field_is_escaped(self):
        running = RunningServer(build=seeded_with_hostile_values)
        try:
            status, received, body = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 200)
        self.assertEqual(header_problems(received), [])
        for value in PRINTED_STORE_FIELDS:
            with self.subTest(field=value):
                self.assertIn(html.escape(value), body)
                self.assertNotIn(value, body, "the raw value reached the page")
        self.assertNotIn("<script>", body, "a printed value rendered as an inline script")
        self.assertEqual(body.count("<script"), 1, "one script element, and no second one")
        self.assertNotIn("<img", body)
        # The quote limb: this row prints both characters, so `quote=True` is
        # observable and `quote=False` is not.
        self.assertIn("&quot;", body)
        self.assertIn("&#x27;", body)
        # The phase is not escaped into safety, it is whitelisted: a forged value
        # renders the fixed label and never its own text, escaped or not.
        self.assertIn(views.PHASE_UNKNOWN, body)
        self.assertNotIn(HOSTILE_PHASE, body)
        self.assertNotIn(html.escape(HOSTILE_PHASE), body)

    def test_the_identity_escaper_returns_every_printed_field_raw(self):
        """The control for the limb above: one field per assertion, all demoted."""

        running = RunningServer(build=seeded_with_hostile_values)
        try:
            with mock.patch.object(
                server, "_escape", lambda value: "" if value is None else str(value)
            ):
                status, _, planted = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 200)
        for value in PRINTED_STORE_FIELDS:
            with self.subTest(field=value):
                self.assertIn(value, planted)

    def test_the_quote_free_escaper_leaves_the_quotes_raw(self):
        """`ISO-5-01`'s control: `quote=False` puts the quote and apostrophe back."""

        running = RunningServer(build=seeded_with_hostile_values)
        try:
            with mock.patch.object(
                server,
                "_escape",
                lambda value: html.escape("" if value is None else str(value), quote=False),
            ):
                status, _, planted = running.request("GET", "/")
        finally:
            running.close()
        self.assertEqual(status, 200)
        self.assertIn(HOSTILE_CREATED, planted, "the raw quote and apostrophe came back")
        self.assertNotIn("&quot;", planted)
        self.assertNotIn("&#x27;", planted)

    def test_the_authority_and_the_verdict_are_escaped_too(self):
        """`TS-6-03`: the two values the page prints from the server, not the store."""

        running = RunningServer(runs=1)
        try:
            store = reader.ReadOnlyStore(running.root)
            try:
                body = server.render_page(store, HOSTILE_AUTHORITY, HOSTILE_VERDICT)
                with mock.patch.object(
                    server, "_escape", lambda value: "" if value is None else str(value)
                ):
                    planted = server.render_page(store, HOSTILE_AUTHORITY, HOSTILE_VERDICT)
            finally:
                store.close()
        finally:
            running.close()
        for value in (HOSTILE_AUTHORITY, HOSTILE_VERDICT):
            with self.subTest(value=value):
                self.assertIn(html.escape(value), body)
                self.assertNotIn(value, body, "the raw value reached the page")
                self.assertIn(value, planted)


class StartupTests(unittest.TestCase):
    """Refusals happen before a socket exists; the positive control binds one."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1)

    def tearDown(self):
        self.directory.cleanup()

    def _args(self):
        return mock.Mock(root=self.root, port=0)

    def test_help_exits_zero(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "orchestration", "web", "--help"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--port", result.stdout)

    def test_the_web_action_returns_before_any_store_and_needs_no_agents_md(self):
        """The page reads the console state, never the repository guard or a Store."""

        with tempfile.TemporaryDirectory() as cwd:
            absent = Path(cwd) / "absent"
            environment = dict(os.environ, PYTHONPATH=str(REPO_ROOT))
            result = subprocess.run(
                [sys.executable, "-B", "-m", "orchestration", "web",
                 "--root", str(absent), "--port", "0"],
                cwd=cwd, capture_output=True, text=True, timeout=120, env=environment,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("UNMEASURED", result.stderr)
            self.assertNotIn("AGENTS.md", result.stderr)
            self.assertEqual(
                [path.name for path in Path(cwd).iterdir()],
                [],
                "a refused start created nothing beside the root it was given",
            )

    def test_a_non_loopback_bind_exits_one_without_a_socket(self):
        def forbidden(*args, **kwargs):
            raise AssertionError("a socket was constructed for a refused bind")

        with mock.patch.dict("os.environ", {gate.BIND_ENV: "0.0.0.0"}, clear=False), \
             mock.patch.object(server, "ConsoleServer", side_effect=forbidden):
            with redirect_stderr(io.StringIO()) as captured:
                status = server.main(self._args(), self.root.parent)
        self.assertEqual(status, 1)
        lines = [line for line in captured.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertNotIn("0.0.0.0", lines[0])

    def test_the_loopback_bind_reaches_the_serve_step(self):
        sentinel = mock.Mock(verdict=gate.DEGRADED, authority=f"127.0.0.1:1")
        with mock.patch.object(server, "build_server", return_value=sentinel) as built, \
             mock.patch.object(server, "serve", return_value=0) as served:
            with redirect_stdout(io.StringIO()):
                status = server.main(self._args(), self.root.parent)
        self.assertEqual(status, 0)
        self.assertTrue(built.called)
        self.assertTrue(served.called)

    def test_the_bind_plants_intercept_the_class_that_opens_the_socket(self):
        """`TS-6-06`: the two refusal plants above patch `ConsoleServer`.

        A plant that names a class the module no longer instantiates intercepts
        nothing and stays green - the defect class `RD-37` was written to avoid.
        On a store the gate admits, this patch is reached exactly once, and the
        module constructs no second server class for a plant to name instead.
        """

        with mock.patch.dict("os.environ", {gate.DEGRADED_ENV: "1"}, clear=False), \
             mock.patch.object(server, "ConsoleServer", autospec=True) as planted, \
             mock.patch.object(server, "serve", return_value=0), \
             redirect_stdout(io.StringIO()):
            planted.return_value.server_address = (gate.HOST_ADDRESS, 1)
            status = server.main(self._args(), self.root.parent)
        self.assertEqual(status, 0)
        planted.assert_called_once()

        source = (REPO_ROOT / "orchestration" / "web" / "server.py").read_text(encoding="utf-8")
        self.assertEqual(source.count("class ConsoleServer(HTTPServer)"), 1)
        self.assertNotIn("HTTPServer((", source, "the module binds no other server class")
        self.assertEqual(source.count("ConsoleServer(("), 1, "one bind, through ConsoleServer")

        # The static limb, for the two plants above: retargeting them to the
        # library's own alias is exactly the mutation this file must not survive.
        # The patterns are regular expressions, so this item's own text matches
        # neither of them, and either quoting style is seen.
        module_source = Path(__file__).read_text(encoding="utf-8")
        stale = re.compile(r"""patch\.object\(\s*server\s*,\s*['"]HTTPServer['"]""")
        planted_name = re.compile(r"""patch\.object\(\s*server\s*,\s*['"]ConsoleServer['"]""")
        self.assertIsNone(stale.search(module_source), "a plant names the library's alias")
        self.assertIsNotNone(planted_name.search(module_source))

    def test_a_degraded_store_without_the_opt_in_is_refused_before_the_bind(self):
        def forbidden(*args, **kwargs):
            raise AssertionError("a socket was constructed for a refused store")

        with mock.patch.dict("os.environ", {}, clear=True), \
             mock.patch.object(server, "ConsoleServer", side_effect=forbidden), \
             mock.patch.object(server, "serve", side_effect=forbidden):
            with redirect_stderr(io.StringIO()) as captured:
                status = server.main(self._args(), self.root.parent)
        self.assertEqual(status, 1)
        self.assertIn(gate.DEGRADED_ENV, captured.getvalue())

    def test_an_absent_store_is_refused_before_the_bind(self):
        args = mock.Mock(root=Path(self.directory.name) / "absent", port=0)
        with mock.patch.dict("os.environ", {gate.DEGRADED_ENV: "1"}, clear=False), \
             mock.patch.object(server, "serve", side_effect=AssertionError("no serve")):
            with redirect_stderr(io.StringIO()) as captured:
                status = server.main(args, self.root.parent)
        self.assertEqual(status, 1)
        self.assertTrue(captured.getvalue().strip().startswith("Error: "))

    def test_the_two_banner_lines_name_the_bound_port(self):
        running = RunningServer(runs=1)
        try:
            server_verdict = running.server.verdict
            self.assertEqual(server_verdict, gate.DEGRADED)
            banner = server.BANNER_SECOND.format(authority=running.authority)
            self.assertIn(str(running.port), banner)
            self.assertTrue(server.BANNER_FIRST.isascii())
        finally:
            running.close()


if __name__ == "__main__":
    unittest.main()
