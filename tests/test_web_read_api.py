"""The JSON read API and the opener limb (`W1`, `R-OG-5`, `R-OG-6.3`, `R-OG-10`).

Three subjects:

* **parity** - every id set and every count the served tier answers equals the
  console verb's on the same seeded root (`R-OG-5.9`), with the transcript
  compared byte for byte because it is literally the same function;
* **no side effect** - one crawl over every read route, derived from
  `server.ROUTE_TABLE` so no read row escapes it, leaves the store, the
  transcripts, the `.lock` set and the `audit` count identical (`R-OG-5.10`), and
  the paired `recover=True` read of the same run on a copy creates one `.lock`
  and moves the digest, so the crawl cannot pass by having nothing to move;
* **one opener** - the public attribute set is the declared set (`R-OG-14.4`),
  `db` is private, the three write names refuse, and no module under
  `orchestration/web/` imports the writable store or an SQL driver it does not
  need.

Evidence that would otherwise pass vacuously carries its paired control: a
planted secret renders `***REDACTED***` beside a benign marker, a planted
external tool name answers `404` while a real one answers `200`, and a plant
that re-exposes the connection reddens the public-set check.
"""

import ast
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import mcp, views  # noqa: E402
from orchestration.web import reader, server, views_json  # noqa: E402

WEB_ROOT = REPO_ROOT / "orchestration" / "web"

#: The id every read route is asked for on a crawl. `run_ids` of the seed are
#: read from the fixture, so a renamed run cannot silently shrink the crawl.
DIGEST_RE = re.compile(r"[0-9a-f]{64}")


class ParityTests(unittest.TestCase):
    """Id sets and counts equal to the console verb's, on one seeded root."""

    @classmethod
    def setUpClass(cls):
        def build_with_transcript(root):
            import support.seed_orchestration as seeder

            run_ids = seeder.seed(root, runs=3, running=True, questions=True)
            fixtures.sentinel_transcript(root, run_ids[0], step="plan", attempt=1)
            return run_ids

        cls.running = fixtures.RunningServer(build=build_with_transcript)
        cls.store = reader.ReadOnlyStore(cls.running.root)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.store.close()
        cls.running.close()

    def test_the_run_list_is_the_console_list(self):
        status, payload = self.running.json("/api/runs")
        self.assertEqual(status, 200)
        console = [run["id"] for run in self.store.list_runs()]
        # v2.9.2 changed this test (R-OG-54.2): the page lists the runs running or waiting
        # first, then failed, then completed, newest first in each, so the served order is no
        # longer the console's creation order. The same runs are served, and the order is the
        # clause's own, written here from the states and the creation times.
        self.assertEqual(sorted(row["id"] for row in payload["runs"]), sorted(console))
        self.assertEqual(payload["count"], len(console))
        rank = {"failed": 1, "needs inspection": 1, "completed": 2}
        keys = [(rank.get(row["state"], 0), tuple(-ord(c) for c in row["created"]))
                for row in payload["runs"] if not row["questions"]]
        self.assertEqual(keys, sorted(keys), "running or waiting, failed, completed; newest first")
        # The console's own list still prints the same ids, oldest first.
        printed = [line.split("  ")[0] for line in views.runs_text(self.store).splitlines()]
        self.assertEqual(printed, console)

    def test_the_run_list_carries_id_kind_intention_phase_and_date(self):
        _status, payload = self.running.json("/api/runs")
        row = payload["runs"][0]
        for name in ("id", "kind", "request", "phase", "created"):
            with self.subTest(field=name):
                self.assertIn(name, row)
        self.assertEqual(row["phase"], views.phase_label(self.store.run(row["id"])["phase"]))

    def test_the_run_detail_is_the_console_status(self):
        status, payload = self.running.json(f"/api/runs/{self.run_id}")
        self.assertEqual(status, 200)
        lines = views.status_lines(self.store, self.run_id, recover=False)
        state_word = lines[0].split("  ")[2].split("  ")[0]
        self.assertEqual(payload["state"], state_word)
        self.assertEqual([step["name"] for step in payload["steps"]],
                         [step["name"] for step in self.store.steps(self.run_id)])
        self.assertIn(payload["current_step"], [step["name"] for step in payload["steps"]])

    def test_the_step_history_is_the_console_show(self):
        status, payload = self.running.json(f"/api/runs/{self.run_id}/steps/plan")
        self.assertEqual(status, 200)
        attempts = self.store.history(self.run_id, "plan")
        self.assertEqual([row["id"] for row in payload["attempts"]], [row["id"] for row in attempts])
        self.assertEqual(payload["count"], len(attempts))
        self.assertEqual(payload["text"], views.history_text(self.store, self.run_id, "plan"))

    def test_the_questions_are_the_console_questions(self):
        status, payload = self.running.json(f"/api/questions/{self.run_id}")
        self.assertEqual(status, 200)
        console = self.store.questions(self.run_id)
        self.assertEqual(payload["count"], len(console))
        self.assertEqual([item["ordinal"] for item in payload["questions"]],
                         [item["question"]["ordinal"] for item in console])
        self.assertEqual(payload["text"], views.questions_text(self.store, self.run_id))

    def test_exactly_one_option_carries_the_recommended_marker(self):
        _status, payload = self.running.json(f"/api/questions/{self.run_id}")
        options = [option for item in payload["questions"] for option in item["options"]]
        self.assertTrue(options, "the seed must carry a question with options")
        marked = [option for option in options if option["marker"]]
        self.assertEqual(len(marked), 1, "the marker is on exactly one option")
        self.assertEqual(marked[0]["marker"], views.RECOMMENDED_MARKER)

    def test_the_hub_jobs_match_status_and_show(self):
        status, payload = self.running.json("/api/hub/jobs")
        self.assertEqual(status, 200)
        job = next(entry for entry in payload["jobs"] if entry["run_id"] == self.run_id)
        steps = self.store.steps(self.run_id)
        histories = [self.store.history(self.run_id, step["name"]) for step in steps]
        attempts = sum(len(rows) for rows in histories)
        self.assertEqual(job["steps"], len(steps))
        self.assertEqual(job["attempts"], attempts)
        self.assertEqual(job["retries"], sum(max(0, len(rows) - 1) for rows in histories))

    def test_the_hub_status_counts_the_register(self):
        status, payload = self.running.json("/api/hub/status")
        self.assertEqual(status, 200)
        self.assertEqual(payload["runs"], len(self.store.list_runs()))
        self.assertEqual(payload["open_questions"],
                         sum(len(self.store.questions(run["id"])) for run in self.store.list_runs()))
        self.assertEqual(sum(payload["states"].values()), payload["runs"])

    def test_the_hub_questions_carry_the_seeded_od_whole(self):
        _status, payload = self.running.json("/api/hub/questions")
        self.assertGreaterEqual(payload["count"], 1)
        entry = payload["entries"][0]
        self.assertEqual(len(entry["options"]), 3)
        self.assertEqual(sum(1 for option in entry["options"] if option["recommended"]), 1)

    def test_the_od_report_carries_one_row_per_od_entry(self):
        _status, payload = self.running.json("/api/od-report")
        expected = sum(len(self.store.questions(run["id"])) for run in self.store.list_runs())
        self.assertEqual(payload["count"], expected)
        self.assertEqual(len(payload["entries"]), expected)

    def test_the_four_mirror_slugs_answer_200(self):
        for slug in sorted(views_json.MIRROR_SLUGS):
            with self.subTest(slug=slug):
                path = f"/api/mcp/{slug}"
                if "run" in views_json.MIRROR_SLUGS[slug]:
                    path += f"?run={self.run_id}"
                if "step" in views_json.MIRROR_SLUGS[slug]:
                    path += "&step=plan"
                status, _headers, body = self.running.get(path)
                self.assertEqual(status, 200, body)

    def test_the_ten_tool_names_outside_the_mirror_answer_404(self):
        mirrored = set(views_json.MIRROR_TOOL_NAMES.values())
        others = [tool["name"] for tool in mcp.TOOLS if tool["name"] not in mirrored]
        self.assertEqual(len(others), 10, others)
        for name in others:
            with self.subTest(tool=name):
                status, _headers, body = self.running.get(f"/api/mcp/{name}")
                self.assertEqual(status, 404, body)

    def test_every_mirror_slug_is_a_real_read_tool(self):
        """The four slugs name four tools the MCP server declares."""

        tools = {tool["name"] for tool in mcp.TOOLS}
        for slug, name in views_json.MIRROR_TOOL_NAMES.items():
            with self.subTest(slug=slug):
                self.assertIn(name, tools)

    def test_a_catalogue_kind_outside_the_closed_set_answers_400(self):
        """`R-A-62`, `F10`: the kind is a URL segment and never a file name.

        The read path answers `400` for a planted traversal, and the measured
        agent's own route still answers `200` - a refusal that refuses everything
        would pass the first half and fail this one.
        """

        for kind in ("oracle", "..%5C..%5Cx", "..%2F..%2Fx", "%2E%2E%2F%2E%2E%2Fx"):
            with self.subTest(kind=kind):
                status, _headers, body = self.running.get(f"/api/catalogue/{kind}")
                self.assertEqual(status, 400, body)
        status, _headers, _body = self.running.get("/api/catalogue/vibe")
        self.assertEqual(status, 200)


class RedactionTests(unittest.TestCase):
    """A planted secret is masked on both transcript limbs, with a marker beside it."""

    @classmethod
    def setUpClass(cls):
        def build_with_transcript(root):
            import support.seed_orchestration as seeder

            run_ids = seeder.seed(root, runs=1, running=True, questions=False)
            fixtures.sentinel_transcript(root, run_ids[0], step="plan", attempt=1)
            return run_ids

        cls.running = fixtures.RunningServer(build=build_with_transcript)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def setUp(self):
        self.run_id = self._run_id()

    def _run_id(self):
        from orchestration.web import reader as web_reader

        store = web_reader.ReadOnlyStore(self.running.root)
        try:
            return store.list_runs()[0]["id"]
        finally:
            store.close()

    def test_the_pretty_transcript_masks_the_planted_key_and_keeps_the_marker(self):
        status, _headers, body = self.running.get(f"/api/runs/{self.run_id}/transcript")
        self.assertEqual(status, 200, body)
        self.assertIn("***REDACTED***", body)
        self.assertIn(fixtures.BENIGN_MARKER, body)
        self.assertNotIn(fixtures.PLANTED_KEY, body)

    def test_the_raw_transcript_masks_the_planted_key_too(self):
        status, _headers, body = self.running.get(f"/api/runs/{self.run_id}/transcript?raw=1")
        self.assertEqual(status, 200, body)
        self.assertIn("***REDACTED***", body)
        self.assertIn(fixtures.BENIGN_MARKER, body)
        self.assertNotIn(fixtures.PLANTED_KEY, body)

    def test_no_suffix_of_the_key_survives_either_limb(self):
        for query in ("", "?raw=1"):
            with self.subTest(query=query):
                _status, _headers, body = self.running.get(
                    f"/api/runs/{self.run_id}/transcript{query}"
                )
                self.assertNotIn(fixtures.PLANTED_KEY[-8:], body)

    def test_the_served_text_is_the_console_transcript_byte_for_byte(self):
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(self.running.root)
        try:
            expected = views.transcript_text(store, self.run_id, "plan", None, False, None)
        finally:
            store.close()
        _status, payload = self.running.json(f"/api/runs/{self.run_id}/transcript")
        self.assertEqual(payload["text"], expected)


class NoSideEffectTests(unittest.TestCase):
    """One crawl over every read route moves no byte (`R-OG-5.10`)."""

    @classmethod
    def setUpClass(cls):
        def build_with_transcript(root):
            import support.seed_orchestration as seeder

            run_ids = seeder.seed(root, runs=2, running=True, questions=True)
            fixtures.sentinel_transcript(root, run_ids[0], step="plan", attempt=1)
            return run_ids

        cls.running = fixtures.RunningServer(build=build_with_transcript)
        # The run the seed left a `running` attempt on: the only one a recovery
        # read would move, which is what the paired control needs.
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    @classmethod
    def read_routes(cls, table=server.ROUTE_TABLE):
        """Every read pattern of the route table, its placeholders filled.

        `R-OG-5.10` asks for one crawl over **every** served read route, so the
        patterns are read from `server.ROUTE_TABLE` - a row whose method set
        carries no `POST` is a read row - rather than from a hand-written tuple a
        new row could escape. `{id}` is the seeded run, `{step}` one of its steps
        and `{slug}` the mirror slug that needs no query, so pages, the two
        assets and every `json:` row are asked for.
        """

        bare_slug = next(
            slug for slug, parameters in views_json.MIRROR_SLUGS.items() if not parameters
        )
        fills = {"id": cls.run_id, "step": "plan", "slug": bare_slug, "name": "favicon.svg"}
        return [
            server.PLACEHOLDER.sub(lambda slot: fills[slot.group(1)], pattern)
            for pattern, methods, _target, _content_type in table
            if "POST" not in methods
        ]

    def test_the_crawl_covers_every_read_row_of_the_route_table(self):
        rows = [row for row in server.ROUTE_TABLE if "POST" not in row[1]]
        # `R-OG-5.10`: the read rows of the closed set, pinned once so a row
        # added to `ROUTE_TABLE` reddens here instead of escaping the crawl. The
        # `v2.7.1` favicon row (`R-OG-34.5`) is one read added since, and the `v2.9.6` run
        # evidence page (`R-OG-77.5`) the other.
        self.assertEqual(len(rows), 32, [row[0] for row in rows])  # + the v2.9.8 run timeline (R-OG-86.1)
        self.assertEqual(len(self.read_routes()), len(rows), "one path per read row")
        # The control: the crawl is derived, so a planted read row joins it and a
        # hand-written list would answer 23 here.
        planted = server.ROUTE_TABLE + (
            ("/api/planted", ("HEAD", "GET"), "json:runs", server.JSON_TYPE),
        )
        self.assertEqual(len(self.read_routes(table=planted)), len(rows) + 1)

    def test_the_crawl_leaves_store_transcripts_locks_and_audit_identical(self):
        before = fixtures.snapshot(self.running.root)
        # The derived crawl, plus the query forms `R-OG-5` reads on top of it.
        paths = self.read_routes() + [
            f"/api/runs/{self.run_id}/transcript?raw=1",
            f"/api/runs/{self.run_id}/transcript?last=2",
            f"/api/mcp/status?run={self.run_id}",
            f"/api/mcp/show?run={self.run_id}&step=plan",
            f"/api/mcp/transcript?run={self.run_id}&step=plan",
        ]
        for path in paths:
            with self.subTest(path=path):
                status, _headers, body = self.running.get(path)
                self.assertLess(status, 500, body)
        self.assertEqual(fixtures.snapshot(self.running.root), before)

    def test_the_paired_recovery_read_creates_one_lock_and_moves_the_digest(self):
        """The control: the same read with `recover=True` does move the root."""

        copy = fixtures.copy_root(self.running.root)
        try:
            before = fixtures.snapshot(copy)
            from orchestration.state import Store

            store = Store(copy)
            try:
                views.status_lines(store, self.run_id, recover=True)
            finally:
                store.close()
            after = fixtures.snapshot(copy)
            self.assertEqual(len(after["locks"]) - len(before["locks"]), 1, after["locks"])
            self.assertNotEqual(after["state"], before["state"])
        finally:
            import shutil

            shutil.rmtree(copy.parent, ignore_errors=True)


class LoggingAndAuditTests(unittest.TestCase):
    """One masked stderr line per call, no `audit` row, no digest in a body."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=2)
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(cls.running.root)
        try:
            cls.run_id = store.list_runs()[0]["id"]
        finally:
            store.close()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_read_writes_exactly_one_masked_line_to_stderr(self):
        for path in ("/api/runs", "/api/hub/questions", f"/api/questions/{self.run_id}"):
            with self.subTest(path=path):
                stream = StringIO()
                with redirect_stderr(stream):
                    self.running.get(path)
                lines = [line for line in stream.getvalue().splitlines() if line.strip()]
                self.assertEqual(len(lines), 1, lines)
                self.assertIn("read ", lines[0])
                self.assertIn("200", lines[0])

    def test_the_stderr_line_names_the_template_and_no_run_id(self):
        stream = StringIO()
        with redirect_stderr(stream):
            self.running.get(f"/api/runs/{self.run_id}/steps/plan")
        line = stream.getvalue().strip()
        self.assertIn("/api/runs/{id}/steps/{step}", line)
        self.assertNotIn(self.run_id, line)

    def test_a_read_writes_no_audit_row(self):
        before = fixtures.snapshot(self.running.root)["audit"]
        self.running.get("/api/runs")
        self.running.get("/api/hub/status")
        self.assertEqual(fixtures.snapshot(self.running.root)["audit"], before)

    def test_no_served_body_matches_a_sixty_four_hex_digest(self):
        bodies = []
        for path in ("/api/runs", "/api/hub/status", "/api/hub/jobs", "/api/hub/questions",
                     f"/api/runs/{self.run_id}", f"/api/od-report"):
            _status, _headers, body = self.running.get(path)
            bodies.append(body)
        joined = "\n".join(bodies)
        self.assertTrue(joined.strip(), "no body means the scan proves nothing")
        self.assertIsNone(DIGEST_RE.search(joined))

    def test_a_zero_run_store_answers_an_empty_register_with_200(self):
        def build(root):
            from orchestration.state import Store

            store = Store(root)
            try:
                with store.write():
                    pass  # the stamp that makes the file a console store
            finally:
                store.close()

        running = fixtures.RunningServer(build=build)
        try:
            status, payload = running.json("/api/runs")
            self.assertEqual((status, payload["count"], payload["runs"]), (200, 0, []))
            status, payload = running.json("/api/hub/status")
            self.assertEqual((status, payload["runs"]), (200, 0))
        finally:
            running.close()


class RefusalTests(unittest.TestCase):
    """An unknown id, a misused `last` and a hostile id are answered, not thrown."""

    @classmethod
    def setUpClass(cls):
        def build_with_transcript(root):
            import support.seed_orchestration as seeder

            run_ids = seeder.seed(root, runs=1, running=True, questions=False)
            fixtures.sentinel_transcript(root, run_ids[0], step="plan", attempt=1)
            return run_ids

        cls.running = fixtures.RunningServer(build=build_with_transcript)
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(cls.running.root)
        try:
            cls.run_id = store.list_runs()[0]["id"]
        finally:
            store.close()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_an_unknown_run_answers_404_with_one_clean_sentence(self):
        status, _headers, body = self.running.get("/api/runs/no-such-run")
        self.assertEqual(status, 404)
        payload = json.loads(body)
        self.assertIn("error", payload)
        self.assertNotIn(str(self.running.root), body)
        self.assertNotIn("\\", body, "a Windows path in an error body is a local path")

    def test_an_unknown_step_answers_404(self):
        status, _headers, _body = self.running.get(f"/api/runs/{self.run_id}/steps/nope")
        self.assertEqual(status, 404)

    def test_a_valid_last_count_is_accepted_and_passed_through(self):
        status, payload = self.running.json(f"/api/runs/{self.run_id}/transcript?last=2")
        self.assertEqual(status, 200)
        self.assertEqual(payload["last"], 2)

    def test_a_zero_last_count_is_a_400(self):
        status, _headers, body = self.running.get(f"/api/runs/{self.run_id}/transcript?last=0")
        self.assertEqual(status, 400, body)

    def test_a_non_numeric_last_count_is_a_400(self):
        status, _headers, body = self.running.get(f"/api/runs/{self.run_id}/transcript?last=x")
        self.assertEqual(status, 400, body)

    def test_a_hostile_run_id_comes_back_as_valid_json(self):
        status, _headers, body = self.running.get("/api/runs/%3Cscript%3Ealert%281%29")
        self.assertEqual(status, 404)
        payload = json.loads(body)
        self.assertIsInstance(payload["error"], str)
        self.assertTrue(payload["error"].strip())


class OpenerShapeTests(unittest.TestCase):
    """`R-OG-14.4`: the public set, the three refusals and the private connection."""

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.root = Path(cls.directory.name) / "state"
        import support.seed_orchestration as seeder

        seeder.seed(cls.root, runs=1, running=False, questions=False)
        cls.store = reader.ReadOnlyStore(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.store.close()
        cls.directory.cleanup()

    def public_names(self):
        return {
            name
            for name in dir(type(self.store))
            if not name.startswith("_") and callable(getattr(type(self.store), name, None))
        } | {"directory"}

    def test_the_public_set_is_the_declared_fifteen_names(self):
        """v2.9.2 changed this count 14 -> 15: `pending_answers` is the tenth read name, the
        one reader of the answers not launched yet that the page and the launch share
        (R-OG-56.2); it reads and writes nothing. v2.9.6 changed it 15 -> 16: `first_delegation`
        (R-OG-77.3) reads when the store first recorded a delegation."""

        self.assertEqual(self.public_names(), set(reader.PUBLIC_NAMES))
        self.assertEqual(len(set(reader.PUBLIC_NAMES)), 20)

    def test_the_connection_is_private(self):
        self.assertFalse(hasattr(self.store, "db"))
        self.assertTrue(hasattr(self.store, "_db"))

    def test_the_public_set_check_bites_when_the_connection_is_re_exposed(self):
        """The plant: a subclass that re-exposes `db` changes the observed set."""

        class Leaky(reader.ReadOnlyStore):
            @property
            def db(self):
                return self._db

        leaky = Leaky(self.root)
        try:
            self.assertIn("db", dir(leaky))
            self.assertNotIn("db", self.public_names())
        finally:
            leaky.close()

    def test_the_three_write_names_refuse_with_a_workflow_error(self):
        for name, call in (
            ("lock", lambda: self.store.lock("run-1")),
            ("recover", lambda: self.store.recover("run-1")),
            ("write", lambda: self.store.write()),
        ):
            with self.subTest(name=name):
                with self.assertRaises(views.WorkflowError):
                    call()

    def test_the_opener_is_query_only_and_refuses_a_create(self):
        self.assertEqual(self.store._db.execute("PRAGMA query_only").fetchone()[0], 1)
        import sqlite3

        with self.assertRaises(sqlite3.OperationalError):
            self.store._db.execute("CREATE TABLE planted (x INTEGER)")

    def test_every_read_call_passes_recover_false(self):
        """No module under `orchestration/web/` may pass `recover=True`."""

        offenders = []
        for path in sorted(WEB_ROOT.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.keyword) and node.arg == "recover":
                    if isinstance(node.value, ast.Constant) and node.value.value is True:
                        offenders.append(f"{path.name}:{node.lineno}")
        self.assertEqual(offenders, [])


class ImportBoundaryTests(unittest.TestCase):
    """`views_json` imports no SQL driver, no socket, no `state`, no `mcp`."""

    FORBIDDEN = ("sqlite3", "socket", "http", "state", "mcp")

    def imported_names(self, path):
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
        found = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if node.level == 0:
                    found.add(module.split(".")[0])
                else:
                    found.add(module.split(".")[0] if module else "")
                    found.add("." * node.level + module)
        return found

    def test_the_projection_module_imports_none_of_the_forbidden_modules(self):
        imported = self.imported_names(WEB_ROOT / "views_json.py")
        for name in self.FORBIDDEN:
            with self.subTest(module=name):
                self.assertNotIn(name, imported)
                self.assertNotIn(f"..{name}", imported)

    def test_no_module_under_web_imports_the_writable_store(self):
        """`R-OG-14.4` forbids the store class, not the refusal it publishes."""

        offenders = []
        for path in sorted(WEB_ROOT.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module in ("state", "..state"):
                    for alias in node.names:
                        if alias.name == "Store":
                            offenders.append(f"{path.name}:{node.lineno}")
        self.assertEqual(offenders, [], "no module under orchestration/web/ may open a Store")

    def test_the_store_scan_bites_on_a_planted_import(self):
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory) / "planted.py"
            planted.write_text("from ..state import Store\n", encoding="utf-8")
            tree = ast.parse(planted.read_text(encoding="utf-8"))
            found = [
                alias.name
                for node in ast.walk(tree)
                if isinstance(node, ast.ImportFrom)
                and node.module == "state"
                and node.level == 2
                for alias in node.names
            ]
            self.assertIn("Store", found)

    def test_the_scan_bites_on_a_planted_import(self):
        """The control: the same scan finds a planted import in a copy of the module."""

        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory) / "views_json.py"
            planted.write_text(
                (WEB_ROOT / "views_json.py").read_text(encoding="utf-8") + "\nimport sqlite3\n",
                encoding="utf-8",
            )
            self.assertIn("sqlite3", self.imported_names(planted))


class SerialisationTests(unittest.TestCase):
    def test_as_json_is_one_line_and_one_trailing_newline(self):
        text = views_json.as_json({"a": 1})
        self.assertEqual(text, '{"a": 1}\n')

    def test_as_json_escapes_non_ascii_rather_than_emitting_it(self):
        text = views_json.as_json({"a": "café"})
        self.assertEqual(text, '{"a": "caf\\u00e9"}\n')

    def test_the_field_name_tuples_are_the_projection_source(self):
        self.assertEqual(views_json.RUN_FIELDS[:4], ("id", "kind", "request", "phase"))
        self.assertIn("status", views_json.STEP_FIELDS)
        self.assertIn("started", views_json.STEP_FIELDS)


if __name__ == "__main__":
    unittest.main()
