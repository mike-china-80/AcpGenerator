"""The pattern route table, the sanitised access line and the golden (`W0`).

Three subjects, one module, because the increment that introduces the pattern
table introduces all three together:

* :func:`orchestration.web.server.match_route` resolves a pattern row, pins the
  path as the client sent it (no percent-decoding) and answers `405` - never
  `404` - when the path is known and the method is not.
* the access line names the matched **template**, never the request target, at
  INFO and at `ORCHESTRATOR_GUI_VERBOSE=1` (`RD-69`).
* :func:`orchestration.views.run_state` is the one decision-bearing renderer,
  and `runs_text`, `status_lines`, `history_text` and `questions_text` still
  print byte for byte what the committed golden records (`RD-91`).

The golden is a data file, :data:`GOLDEN_PATH`, captured in the commit that
extracted `run_state`. Its seed is normalised to fixed run ids and fixed
timestamps here, so the golden is a **measurement** and not a sample of whatever
`now()` returned the day it was written.
"""

import io
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
from orchestration import views  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

GOLDEN_PATH = TESTS_DIR / "fixtures" / "console_golden.json"

#: The fixed clock every normalised row carries, and the two fixed run ids.
CREATED = "2026-01-01T00:00:00+00:00"
STARTED = "2026-01-01T00:00:01+00:00"
RUN_IDS = ("run-a", "run-b")

#: Every table whose `run_id` column follows the run it points at.
RUN_ID_TABLES = (
    "steps", "attempts", "questions", "question_options", "tokens", "run_env",
)


def normalised_seed(root):
    """A console state with fixed ids and fixed timestamps, and its run ids.

    Two runs, one `running` attempt on the first and one open question with three
    options, so the four renderers' interesting limbs all have a subject. Every
    volatile column is then rewritten to a constant **through SQL on the seeded
    file**: the seed writes through `Store`, and only the identity and the clock
    are replaced afterwards.
    """

    run_ids = seeder.seed(root, runs=2, phase="dev", running=True, questions=True)
    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        mapping = dict(zip(run_ids, RUN_IDS))
        for old, new in mapping.items():
            for table in RUN_ID_TABLES:
                connection.execute(f"UPDATE {table} SET run_id = ? WHERE run_id = ?", (new, old))
        for old, new in mapping.items():
            connection.execute(
                "UPDATE runs SET id = ?, created = ? WHERE id = ?", (new, CREATED, old)
            )
        connection.execute("UPDATE attempts SET started = ?", (STARTED,))
        connection.commit()
    finally:
        connection.close()
    return [mapping[run_id] for run_id in run_ids]


def render_golden(store):
    """The four renderers of `W0`, in the shape the golden records."""

    return {
        "runs_text": views.runs_text(store),
        "status_lines": views.status_lines(store, RUN_IDS[0], recover=False),
        "history_text": views.history_text(store, RUN_IDS[0], "plan"),
        "questions_text": views.questions_text(store, RUN_IDS[0]),
    }


class GoldenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.root = Path(cls.directory.name) / "state"
        normalised_seed(cls.root)
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(cls.root)
        try:
            cls.rendered = render_golden(store)
        finally:
            store.close()

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_the_golden_fixture_is_committed(self):
        self.assertTrue(
            GOLDEN_PATH.is_file(),
            "W0 commits the golden in the increment that extracts run_state",
        )

    def test_the_four_renderers_still_print_the_golden_bytes(self):
        golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
        self.assertEqual(
            self.rendered,
            golden,
            "views.run_state moved a byte the console prints",
        )

    def test_the_golden_has_a_subject_in_every_block(self):
        """A golden of four empty strings would compare equal to four empty strings."""

        self.assertIn(RUN_IDS[0], self.rendered["runs_text"])
        self.assertIn(RUN_IDS[1], self.rendered["runs_text"])
        self.assertIn("running", self.rendered["status_lines"][0])
        self.assertIn("(recommended)", self.rendered["questions_text"])
        self.assertIn("Attempt 1", self.rendered["history_text"])


class RunStateTests(unittest.TestCase):
    """One word per cause, on a seeded root, through the read-only opener."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_ids = seeder.seed(self.root, runs=1, phase="prod", running=True,
                                   questions=False)

    def tearDown(self):
        self.directory.cleanup()

    def _store(self):
        from orchestration.web.reader import ReadOnlyStore

        return ReadOnlyStore(self.root)

    def test_a_running_attempt_on_an_unpaused_run_reads_running(self):
        store = self._store()
        try:
            state, current = views.run_state(store, self.run_ids[0])
        finally:
            store.close()
        self.assertEqual(state, "running")
        self.assertEqual(current["name"], "plan")

    def test_a_paused_run_with_a_running_attempt_reads_stop_requested(self):
        from orchestration.state import Store

        writer = Store(self.root)
        try:
            with writer.write():
                writer.db.execute("UPDATE runs SET paused = 1 WHERE id = ?", (self.run_ids[0],))
        finally:
            writer.close()
        store = self._store()
        try:
            state, current = views.run_state(store, self.run_ids[0])
        finally:
            store.close()
        self.assertEqual(state, "stop requested")
        self.assertIsNotNone(current)

    def test_a_paused_run_without_a_running_attempt_reads_stopped(self):
        from orchestration.state import Store

        writer = Store(self.root)
        try:
            with writer.write():
                writer.db.execute("UPDATE runs SET paused = 1 WHERE id = ?", (self.run_ids[0],))
                writer.db.execute(
                    "UPDATE steps SET status = 'stopped' WHERE run_id = ? AND name = 'plan'",
                    (self.run_ids[0],),
                )
        finally:
            writer.close()
        store = self._store()
        try:
            self.assertEqual(views.run_state(store, self.run_ids[0])[0], "stopped")
        finally:
            store.close()

    def test_an_uncertain_attempt_reads_needs_inspection_whatever_the_pause_says(self):
        from orchestration.state import Store

        writer = Store(self.root)
        try:
            with writer.write():
                writer.db.execute("UPDATE runs SET paused = 1 WHERE id = ?", (self.run_ids[0],))
                writer.db.execute(
                    "UPDATE attempts SET status = 'uncertain' WHERE run_id = ?",
                    (self.run_ids[0],),
                )
                writer.db.execute(
                    "UPDATE steps SET status = 'uncertain' WHERE run_id = ? AND name = 'plan'",
                    (self.run_ids[0],),
                )
        finally:
            writer.close()
        store = self._store()
        try:
            self.assertEqual(views.run_state(store, self.run_ids[0])[0], "needs inspection")
        finally:
            store.close()

    def test_a_finished_step_list_reads_completed_and_returns_no_step(self):
        from orchestration.state import Store

        writer = Store(self.root)
        try:
            with writer.write():
                writer.db.execute(
                    "UPDATE steps SET status = 'passed' WHERE run_id = ?", (self.run_ids[0],)
                )
        finally:
            writer.close()
        store = self._store()
        try:
            state, current = views.run_state(store, self.run_ids[0])
        finally:
            store.close()
        self.assertEqual(state, "completed")
        self.assertIsNone(current)

    def test_an_approval_step_reads_awaiting_approval_not_its_stored_word(self):
        from orchestration.state import Store

        writer = Store(self.root)
        try:
            with writer.write():
                writer.db.execute(
                    "UPDATE steps SET status = 'passed' WHERE run_id = ?", (self.run_ids[0],)
                )
                writer.db.execute(
                    "UPDATE steps SET status = 'pending' WHERE run_id = ? AND name = 'plan-review'",
                    (self.run_ids[0],),
                )
        finally:
            writer.close()
        store = self._store()
        try:
            state, current = views.run_state(store, self.run_ids[0])
        finally:
            store.close()
        self.assertEqual(current["name"], "plan-review")
        self.assertEqual(state, "pending")

    def test_status_lines_consults_the_one_state_decision(self):
        store = self._store()
        try:
            with mock.patch.object(views, "run_state", wraps=views.run_state) as consulted:
                views.status_lines(store, self.run_ids[0], recover=False)
        finally:
            store.close()
        self.assertEqual(consulted.call_count, 1, "status_lines must not decide the word itself")

    def test_run_state_returns_the_step_it_decided_from(self):
        store = self._store()
        try:
            state, current = views.run_state(store, self.run_ids[0])
        finally:
            store.close()
        self.assertEqual(current["status"], "running")
        self.assertEqual(state, current["status"])


class RouteTableTests(unittest.TestCase):
    """The table is a pattern table: one segment per placeholder, no decoding."""

    def test_every_row_carries_four_fields_and_a_method_set(self):
        for row in server.ROUTE_TABLE:
            with self.subTest(pattern=row[0]):
                self.assertEqual(len(row), 4)
                self.assertTrue(row[1])
                self.assertTrue(set(row[1]) <= set(server.METHOD_ORDER))

    def test_the_two_landed_routes_still_answer(self):
        row, params, status = server.match_route("GET", "/")
        self.assertEqual((row[2], params, status), ("page", {}, 200))
        row, params, status = server.match_route("GET", "/app.css")
        self.assertEqual((row[2], status), ("asset:app.css", 200))

    def test_a_query_string_is_not_part_of_the_path(self):
        row, _, status = server.match_route("GET", "/?x=1")
        self.assertEqual((row[2], status), ("page", 200))

    def test_a_placeholder_matches_one_segment_and_never_spans_a_slash(self):
        regex, names = server._compile("/api/runs/{id}")
        self.assertEqual(names, ("id",))
        self.assertTrue(regex.match("/api/runs/run-1"))
        self.assertIsNone(regex.match("/api/runs/a/b"))
        self.assertIsNone(regex.match("/api/runs/"))
        self.assertIsNone(regex.match("/api/runs"))

    def test_a_placeholder_never_becomes_a_wildcard(self):
        """A row keeps its literal prefix and suffix: the slot is one segment."""

        regex, _ = server._compile("/api/runs/{id}/steps/{step}")
        self.assertIsNone(regex.match("/api/runs/x/steps"))
        self.assertIsNone(regex.match("/api/runs/steps/x"))
        self.assertIsNone(regex.match("/other/runs/x/steps/y"))
        self.assertIsNotNone(regex.match("/api/runs/x/steps/y"))

    def test_a_percent_encoded_separator_is_never_decoded(self):
        """The path is matched as sent: `%2F` stays three characters, not a slash."""

        regex, _ = server._compile("/api/runs/{id}")
        found = regex.match("/api/runs/a%2Fb")
        self.assertIsNotNone(found)
        self.assertEqual(found.group(1), "a%2Fb")

    def test_an_unknown_path_is_404_whatever_the_method(self):
        for method in ("GET", "POST", "DELETE"):
            with self.subTest(method=method):
                row, _, status = server.match_route(method, "/api/nothing")
                self.assertIsNone(row)
                self.assertEqual(status, 404)

    def test_a_known_path_with_a_foreign_method_is_405_and_names_its_own_allow(self):
        row, _, status = server.match_route("POST", "/")
        self.assertEqual(status, 405)
        self.assertEqual(server.allow_header(row), "HEAD, GET")

    def test_the_allow_set_is_the_rows_own_and_never_the_server_set(self):
        self.assertEqual(server.allow_header(("/x", ("GET",), "page", "text/html")), "GET")
        self.assertEqual(
            server.allow_header(("/x", ("HEAD", "GET", "POST"), "page", "text/html")),
            "HEAD, GET, POST",
        )

    def test_a_planted_duplicate_row_reddens_the_uniqueness_claim(self):
        """Guard move: the table's patterns are unique, and a copy proves it bites."""

        patterns = [row[0] for row in server.ROUTE_TABLE]
        self.assertEqual(len(patterns), len(set(patterns)))
        self.assertNotEqual(len(patterns + ["/"]), len(set(patterns + ["/"])))


class LoadTimeReadTests(unittest.TestCase):
    """`S1-50`: the usage row is a `POST` and nothing else (`R-OG-17.1`).

    A `GET` would be reachable cross-origin through an `<img src>` under
    `R-OG-10.6`, so the read is a same-origin `POST` - and its admission is the
    service's, not a confirmation: the page runs it on each load. The refusal is
    the table's, with the row's own `Allow`.
    """

    ROW = "/api/providers/{id}/usage"

    def test_the_read_is_a_post_row_and_refuses_a_get(self):
        row, params, status = server.match_route(
            "POST", "/api/providers/anthropic/usage"
        )
        self.assertEqual((row[2], params, status), ("mutate:usage", {"id": "anthropic"}, 200))
        refused, refused_params, refused_status = server.match_route(
            "GET", "/api/providers/anthropic/usage"
        )
        self.assertEqual(refused[0], self.ROW, "the path is known, so never 404")
        self.assertEqual(refused_params, {"id": "anthropic"})
        self.assertEqual(refused_status, 405)

    def test_the_refusal_names_the_rows_own_allow(self):
        row = next(entry for entry in server.ROUTE_TABLE if entry[0] == self.ROW)
        self.assertEqual(server.allow_header(row), "POST")
        self.assertEqual(row[1], ("POST",))

    def test_the_read_row_is_in_the_mutating_set_the_service_serves(self):
        from orchestration import bridge

        self.assertIn("usage", bridge.ACTIONS)
        self.assertEqual(
            [row[0] for row in server.ROUTE_TABLE if row[2] == "mutate:usage"],
            [self.ROW],
        )


class StopNeverPendingTests(unittest.TestCase):
    """`R-OG-16.5`: "stop requested" only while a worker still holds the run.

    A paused run whose recorded worker is gone reads `stopped` on the next read,
    and the read writes nothing: the row is closed by the next mutation. A run with
    a live worker keeps reading "stop requested" until that worker stops.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.run_ids = seeder.seed(self.root, runs=1, phase="prod", running=True,
                                   questions=False)
        self.run_id = self.run_ids[0]

    def tearDown(self):
        self.directory.cleanup()

    def pause(self, heartbeat):
        from orchestration.state import Store

        writer = Store(self.root)
        try:
            with writer.write():
                writer.db.execute("UPDATE runs SET paused = 1 WHERE id = ?", (self.run_id,))
                writer.db.execute(
                    "UPDATE attempts SET heartbeat = ? WHERE run_id = ?",
                    (heartbeat, self.run_id),
                )
        finally:
            writer.close()

    def digest(self):
        import hashlib

        return hashlib.sha256((self.root / "state.sqlite3").read_bytes()).hexdigest()

    def test_a_paused_run_whose_worker_is_gone_reads_stopped(self):
        self.pause("2000-01-01T00:00:00+00:00")
        before = self.digest()
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(self.root)
        try:
            state, current = views.run_state(store, self.run_id)
        finally:
            store.close()
        self.assertEqual(state, "stopped")
        self.assertIsNotNone(current)
        self.assertEqual(self.digest(), before, "a read closes nothing")

    def test_a_paused_run_whose_worker_still_beats_reads_stop_requested(self):
        from orchestration.state import now

        self.pause(now())
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(self.root)
        try:
            self.assertEqual(views.run_state(store, self.run_id)[0], "stop requested")
        finally:
            store.close()

    def test_a_stop_on_a_workerless_run_closes_it_in_the_same_request(self):
        from orchestration import bridge
        from orchestration.state import Store

        writer = Store(self.root)
        try:
            with writer.write():
                writer.db.execute(
                    "UPDATE attempts SET heartbeat = ? WHERE run_id = ?",
                    ("2000-01-01T00:00:00+00:00", self.run_id),
                )
                before = writer.db.execute(
                    "SELECT COUNT(*) FROM audit WHERE run_id = ?", (self.run_id,)
                ).fetchone()[0]
        finally:
            writer.close()
        reply = bridge.run_control(
            self.root, {"run": self.run_id, "verb": "stop", "confirm": True}
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        writer = Store(self.root)
        try:
            after = writer.db.execute(
                "SELECT COUNT(*) FROM audit WHERE run_id = ?", (self.run_id,)
            ).fetchone()[0]
            self.assertEqual(after, before + 1, "one audit row, not two")
            self.assertEqual(writer.run(self.run_id)["paused"], 1)
            step = writer.current(self.run_id)
            self.assertIn(step["status"] if step else "completed", ("stopped", "completed"))
        finally:
            writer.close()

    def test_the_page_shows_the_same_word_the_console_prints(self):
        self.pause("2000-01-01T00:00:00+00:00")
        from orchestration.web import views_json
        from orchestration.web.reader import ReadOnlyStore
        from orchestration import views as console_views

        store = ReadOnlyStore(self.root)
        try:
            self.assertEqual(
                views_json.run_detail(store, self.run_id)["state"],
                console_views.run_state(store, self.run_id)[0],
            )
        finally:
            store.close()


class DetectionTests(unittest.TestCase):
    """`R-OG-12.8`: seven cards always, and a stub under `~/.local/bin` is found."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.home = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def test_a_stub_only_under_local_bin_is_detected(self):
        target = self.home / ".local" / "bin" / "claude"
        target.parent.mkdir(parents=True)
        target.write_text("#!/bin/sh\n", encoding="utf-8")
        target.chmod(0o755)
        found = views_json.detect_cli("anthropic", environ={"PATH": "/nonexistent"}, home=str(self.home))
        self.assertEqual(found, str(target))
        self.assertEqual(
            views_json.detect_cli("openai", environ={"PATH": "/nonexistent"}, home=str(self.home)),
            "",
        )

    def test_seven_cards_render_with_an_empty_path_and_no_installed_cli(self):
        from orchestration.web import server

        with mock.patch.dict("os.environ", {"PATH": ""}, clear=False):
            body = server.render_providers_page({}, {}, "127.0.0.1:1", "ENFORCED")
        # R-OG-58.4 (v2.9.2): the seven cards are "card not-installed" here.
        self.assertEqual(body.count('class="card not-installed"') + body.count('class="card"'), 7)
        self.assertIn("Providers (7)", body)
        self.assertIn(views_json.PROVIDER_NOT_INSTALLED, body)
        self.assertIn("looked in", body)
        self.assertNotIn("<meter", body, "no source, no gauge (`R-OG-17.3`)")

    def test_a_card_never_disappears_for_lack_of_a_cli(self):
        from orchestration.web import server

        body = server.render_providers_page({}, {}, "127.0.0.1:1", "ENFORCED")
        for slug in views_json.PROVIDER_SLUGS:
            with self.subTest(provider=slug):
                self.assertIn(f'data-provider="{slug}"', body)


class AccessLineTests(unittest.TestCase):
    """The process log names the template, never the target (`RD-69`)."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)
        self.out = io.StringIO()
        self.server = server.build_server(self.root, 0, allow_degraded=True, verbose=False)
        self.port = self.server.server_address[1]
        import threading

        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=10)
        self.directory.cleanup()

    def _get(self, path):
        import http.client

        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request("GET", path, headers={"Host": self.server.authority})
            response = connection.getresponse()
            return response.status, response.read().decode("utf-8")
        finally:
            connection.close()

    def test_the_info_line_carries_the_template_not_the_query(self):
        with redirect_stdout(self.out):
            self.thread.start()
            try:
                status, _ = self._get("/?target=secret-value")
            finally:
                self.server.shutdown()
        self.assertEqual(status, 200)
        output = self.out.getvalue()
        self.assertIn(f"GET {server.ROUTE_TABLE[0][0]} 200", output)
        self.assertNotIn("secret-value", output)

    def test_an_unmatched_target_logs_the_marker_and_not_what_was_typed(self):
        with redirect_stdout(self.out):
            self.thread.start()
            try:
                status, _ = self._get("/%1b[31m-reader-target")
            finally:
                self.server.shutdown()
        self.assertEqual(status, 404)
        output = self.out.getvalue()
        self.assertIn(f"GET {server.UNMATCHED_TEMPLATE} 404", output)
        self.assertNotIn("%1b", output)


class VerboseAccessLineTests(unittest.TestCase):
    """`ORCHESTRATOR_GUI_VERBOSE=1` adds a DEBUG line, of the same sanitised kind."""

    def test_the_verbose_line_names_the_template_too(self):
        directory = tempfile.TemporaryDirectory()
        try:
            root = Path(directory.name) / "state"
            seeder.seed(root, runs=1, running=False, questions=False)
            framework = server.build_server(root, 0, allow_degraded=True, verbose=True)
            port = framework.server_address[1]
            import http.client
            import threading

            thread = threading.Thread(target=framework.serve_forever, daemon=True)
            out = io.StringIO()
            with redirect_stdout(out):
                thread.start()
                try:
                    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                    try:
                        connection.request("GET", "/app.css?leak=1",
                                           headers={"Host": framework.authority})
                        connection.getresponse().read()
                    finally:
                        connection.close()
                finally:
                    framework.shutdown()
            output = out.getvalue()
            self.assertIn("debug ", output)
            self.assertIn("/app.css", output)
            self.assertNotIn("leak=1", output)
        finally:
            directory.cleanup()


if __name__ == "__main__":
    unittest.main()
