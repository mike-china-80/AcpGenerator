"""Release v2.9.2: sections 54 to 57 of `spec/orchestrator_gui.md` (`R-OG-58.5`).

Every row runs on a fixture root of its own and never reads or writes the operator's
console store. A row that proves a fix names its plant in the docstring: the change that
makes it fail, which `docs/tasks/v2.9.2.md` records with the red result.
"""

import io
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import __main__ as cli  # noqa: E402
from orchestration import bridge, state, views  # noqa: E402
from orchestration.state import Store, WorkflowError  # noqa: E402
from orchestration.web import reader, views_json  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"
QUESTION = "Which store does the page serve?"
SECRET = "sk-orchestrator-planted-key-0123456789"


def stale_heartbeat(root, run_id):
    """Make the run's current attempt look abandoned: its worker no longer beats."""

    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        connection.execute(
            "UPDATE attempts SET heartbeat = '2000-01-01T00:00:00+00:00' WHERE run_id = ?", (run_id,))
        connection.commit()
    finally:
        connection.close()


def dump(root, tables=("runs", "steps", "attempts", "questions", "audit")):
    """Every row of the tables a mutation may touch, for a byte-level 'nothing moved'.

    The `tokens` table is left out: the write service mints its token before the
    transaction, as for every other verb, and a refused one leaves that row unspent.
    """

    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        return {
            table: connection.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
            for table in tables
        }
    finally:
        connection.close()


def build_ledger(root):
    """Four runs: one running with a question, one failed, one completed, one waiting at approval."""

    ids = seeder.seed(root, runs=2, running=True, questions=True)  # oldest first, by contract
    store = Store(root)
    try:
        failed = ids[1]
        claimed = store.claim(failed)
        store.finish(failed, claimed[1], "failed", "boom")
        done = store.create("claude", "a finished request", [("plan", [])])
        claimed = store.claim(done)
        store.finish(done, claimed[1], "passed", "ok")
        late = store.create("claude", "a late request", [("approval", [])])
    finally:
        store.close()
    # Creation times one day apart, so "newest first" is decided by time and not by an id tie.
    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        for day, run_id in enumerate((ids[0], failed, done, late), 1):
            connection.execute("UPDATE runs SET created = ? WHERE id = ?",
                               (f"2026-01-0{day}T10:00:00+00:00", run_id))
        connection.commit()
    finally:
        connection.close()
    return [ids[0], failed, done, late]


class DurationTests(unittest.TestCase):
    """`R-OG-54.3`: durations are hours, minutes and seconds, never a bare number."""

    def test_the_words(self):
        for seconds, words in ((16959, "4 h 42 min"), (3600, "1 h 0 min"), (200, "3 min 20 s"),
                               (59, "59 s"), (0, "0 s"), (None, "not finished")):
            with self.subTest(seconds=seconds):
                self.assertEqual(views.duration_words(seconds), words)

    def test_the_page_never_writes_a_bare_number_of_seconds(self):
        from orchestration.web import server

        self.assertEqual(server.duration_text(16959), "4 h 42 min")
        self.assertEqual(server.duration_figure(16959), "4 h 42 min")
        self.assertNotRegex(server.duration_text(16959), r"^\d+ s$")


class RunsPageTests(unittest.TestCase):
    """`R-OG-54`: runs first, no question, the order of the clause, a filter per figure."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(build=lambda root: build_ledger(root))
        cls.ids = cls.running.run_ids
        cls.page = cls.running.get("/")[2]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_no_question_text_on_the_runs_page_or_a_run_page(self):
        """Plant: put `questions_block` back on the page and this row fails."""

        for path in ("/", f"/runs/{self.ids[0]}"):
            with self.subTest(path=path):
                body = self.running.get(path)[2]
                self.assertNotIn(QUESTION, body)
                self.assertNotIn("The working directory", body)
                self.assertNotIn("(recommended)", body)
                self.assertIn(f'href="/questions#run-{self.ids[0]}"', body)
                self.assertIn("1 open question", body)
                self.assertNotIn("Waiting for you", body)

    def test_the_runs_are_served_in_the_order_of_the_clause(self):
        """R-OG-65.1 (v2.9.3, amending R-OG-54.2): newest created first, whatever the state.

        v2.9.3 changed this test: it pinned running or waiting first, then failed, then
        completed. The ledger's four creation dates run one day apart in the order of `ids`,
        so the served order is the reverse of it, with the four states mixed.
        """

        order = re.findall(r'<tr data-run-row="([0-9a-f]+)"', self.page)
        self.assertEqual(sorted(order), sorted(self.ids))
        self.assertEqual(order, list(reversed(self.ids)))
        _status, payload = self.running.json("/api/runs")
        self.assertEqual([row["id"] for row in payload["runs"]], order, "page and poll agree")
        self.assertIn('aria-sort="descending"', self.page)

    def test_each_row_carries_its_values(self):
        _status, payload = self.running.json("/api/runs")
        by_id = {row["id"]: row for row in payload["runs"]}
        failed = by_id[self.ids[1]]
        self.assertEqual(failed["state"], "failed")
        self.assertEqual(failed["blocker"], "step plan failed")
        self.assertEqual(failed["step"], "plan")
        self.assertEqual(by_id[self.ids[0]]["blocker"], "1 open question")
        self.assertEqual(by_id[self.ids[2]]["blocker"], "none")
        self.assertEqual(by_id[self.ids[3]]["blocker"], "awaits your approval")
        for run_id in self.ids:
            self.assertIn(f'data-state-for="{run_id}"', self.page)

    def test_the_page_is_titled_runs_and_each_figure_filters(self):
        self.assertIn("<title>Runs</title>", self.page)
        self.assertIn("<h1>Runs</h1>", self.page)
        for key in ("active", "completed", "failed", "waiting"):
            self.assertIn(f'id="filter-{key}"', self.page)
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        for key in ("active", "completed", "failed", "waiting"):
            self.assertIn(f'"filter-{key}"', script)
        self.assertIn('failed: ["failed", "needs inspection", "completed, delivery failed"]', script)

    def test_the_waiting_figure_and_the_row_flag_agree(self):
        _status, payload = self.running.json("/api/runs")
        flagged = {row["id"] for row in payload["runs"] if row["waiting"]}
        marked = set(re.findall(r'<tr data-run-row="([0-9a-f]+)" data-waiting', self.page))
        self.assertEqual(flagged, marked)
        self.assertEqual(len(flagged), payload["overview"]["waiting"])

    def test_the_average_duration_is_written_in_words(self):
        _status, payload = self.running.json("/api/runs")
        self.assertRegex(payload["overview"]["average_text"], r"^(\d+ h \d+ min|\d+ min \d+ s|\d+ s)$")


class QuestionsPageTests(unittest.TestCase):
    """`R-OG-55`: open questions only, grouped by run, each numbered once."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.ids = seeder.seed(self.root, runs=1, running=True, questions=False)
        self.store = Store(self.root)
        self.addCleanup(self.store.close)
        self.attempt = self.store.current(self.ids[0])["current_attempt"]
        self.store.record_questions(self.ids[0], self.attempt, [
            {"question": "Q1 Is the plan right?", "choices": ["yes", "no"], "recommended": 1},
            {"question": "Q2: Which agent?", "choices": ["claude", "codex"]},
            {"question": "Plain text?", "choices": ["a"]},
        ])

    def answer(self, ordinal, **fields):
        return bridge.handle(self.root, {
            "action": "control", "confirm": True, "run": self.ids[0], "verb": "answer",
            "attempt": self.attempt, "ordinal": ordinal, **fields,
        })

    def test_a_number_the_text_carries_is_written_once(self):
        """Plant: return the masked text unstripped and `Q1 Q1` is served."""

        from orchestration.web import server

        store = reader.ReadOnlyStore(self.root)
        self.addCleanup(store.close)  # Windows: an open database blocks the removal
        page = server.render_questions_page(store, "x", "OK")
        self.assertIn("<h4>Q1 Is the plan right?</h4>", page)
        self.assertIn("<h4>Q2 Which agent?</h4>", page)
        self.assertIn("<h4>Q3 Plain text?</h4>", page)
        self.assertIsNone(re.search(r"Q(\d+) Q\1", page))
        self.assertEqual(page.count(f'id="run-{self.ids[0]}"'), 1, "grouped under its run")

    def test_an_answer_removes_the_question_and_lowers_the_count_by_one(self):
        before = views_json.od_report(self.store)["count"]
        self.assertEqual(self.answer(1, choice=1)["code"], bridge.OK)
        report = views_json.od_report(self.store)
        self.assertEqual(report["count"], before - 1)
        self.assertEqual([e["ordinal"] for e in report["entries"]], [2, 3])
        row = self.store.db.execute(
            "SELECT state, answered_by FROM questions WHERE ordinal = 1").fetchone()
        self.assertEqual((row["state"], row["answered_by"]), ("answered", "operator"))

    def test_a_step_run_again_does_not_reopen_an_answered_question(self):
        """The DBA check of the plan: `INSERT OR REPLACE` must not resurrect a row.

        Plant: drop the `existing["state"] != "open"` guard of `Store.record_questions`.
        """

        self.assertEqual(self.answer(1, choice=2, text="because")["code"], bridge.OK)
        self.store.record_questions(self.ids[0], self.attempt, [
            {"question": "Q1 Is the plan right?", "choices": ["yes", "no"]},
            {"question": "Q2: Which agent?", "choices": ["claude", "codex"]},
            {"question": "Plain text?", "choices": ["a"]},
        ])
        row = self.store.db.execute("SELECT state, answer FROM questions WHERE ordinal = 1").fetchone()
        self.assertEqual(row["state"], "answered")
        self.assertIn("because", row["answer"])
        self.assertEqual(len(self.store.questions(self.ids[0])), 2)


class FailTests(unittest.TestCase):
    """`R-OG-57`: mark a run failed from the store, the write service and the command line."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.workspace = Path(self.scratch.name)
        self.root = self.workspace / ".acp-orchestrator"
        self.ids = seeder.seed(self.root, runs=1, running=True, questions=True)
        self.run_id = self.ids[0]
        (self.workspace / "AGENTS.md").write_text("fixture\n", encoding="utf-8")

    def store(self):
        store = Store(self.root)
        self.addCleanup(store.close)
        return store

    def test_a_live_attempt_is_refused_and_nothing_moves(self):
        """Plant: remove the live-attempt guard of `fail_in_transaction`."""

        before = dump(self.root)
        reply = bridge.handle(self.root, {
            "action": "control", "confirm": True, "run": self.run_id, "verb": "fail"})
        self.assertEqual(reply["code"], bridge.BUSY, reply)
        self.assertIn("stop it first", reply["reason"])
        self.assertEqual(dump(self.root), before, "a refusal writes no row")

    def test_the_mark_reads_failed_withdraws_the_questions_and_leaves_retry(self):
        stale_heartbeat(self.root, self.run_id)
        store = self.store()
        self.assertEqual(len(store.questions(self.run_id)), 1)
        reply = bridge.handle(self.root, {
            "action": "control", "confirm": True, "run": self.run_id, "verb": "fail"})
        self.assertEqual(reply["code"], bridge.OK, reply)
        word, current = views.run_state(store, self.run_id)
        self.assertEqual((word, current["status"]), ("failed", "failed"))
        self.assertEqual(store.questions(self.run_id), [], "withdrawn")
        facts = views_json.run_facts(store, store.run(self.run_id))
        overview = views_json.runs_overview([facts])
        self.assertEqual((overview["waiting"], overview["failed"], overview["active"]), (0, 1, 0))
        audit = store.db.execute("SELECT action, outcome FROM audit").fetchall()
        self.assertEqual([tuple(row) for row in audit], [("control:fail", "ok")])
        store.retry(self.run_id, "plan", False)
        self.assertEqual(views.run_state(store, self.run_id)[0], "pending")

    def test_a_second_mark_writes_nothing(self):
        stale_heartbeat(self.root, self.run_id)
        store = self.store()
        store.fail(self.run_id)
        before = dump(self.root)
        with self.assertRaises(WorkflowError) as caught:
            store.fail(self.run_id)
        self.assertIn("already failed", str(caught.exception))
        self.assertEqual(dump(self.root), before)

    def test_a_run_waiting_for_a_usage_limit_reads_failed_after_the_mark(self):
        """Plant: leave `resume_at` set and the word stays `waiting for usage limit`."""

        import datetime

        store = self.store()
        stale_heartbeat(self.root, self.run_id)
        claimed = store.current(self.run_id)
        store.finish(self.run_id, claimed["current_attempt"], "failed", "usage limit")
        store.set_waiting(self.run_id, datetime.datetime.now(datetime.timezone.utc)
                          + datetime.timedelta(hours=1))
        self.assertEqual(views.run_state(store, self.run_id)[0], views.WAITING_STATE)
        store.fail(self.run_id)
        self.assertEqual(views.run_state(store, self.run_id)[0], "failed")

    def test_a_run_awaiting_approval_reads_failed_not_awaiting_approval(self):
        store = self.store()
        late = store.create("claude", "late", [("approval", [])])
        self.assertEqual(views.run_state(store, late)[0], "awaiting approval")
        store.fail(late)
        self.assertEqual(views.run_state(store, late)[0], "failed")

    def test_the_command_line_marks_a_run_failed(self):
        stale_heartbeat(self.root, self.run_id)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = cli.main(["fail", self.run_id], workspace=self.workspace)
        self.assertEqual(status, 0, err.getvalue())
        self.assertIn(f"Run {self.run_id} marked failed", out.getvalue())
        self.assertEqual(views.run_state(self.store(), self.run_id)[0], "failed")

    def test_the_command_line_refuses_an_unknown_run_with_one_sentence(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = cli.main(["fail", "nope"], workspace=self.workspace)
        self.assertEqual(status, 1)
        self.assertTrue(err.getvalue().startswith("Error: "))
        self.assertNotIn("Traceback", err.getvalue())
        self.assertNotIn(str(self.workspace), err.getvalue())

    def test_the_run_page_and_the_runs_page_carry_the_button_with_a_confirmation(self):
        from orchestration.web import server

        store = reader.ReadOnlyStore(self.root)
        self.addCleanup(store.close)
        for body in (server.render_page(store, "x", "OK"),
                     server.render_run_page(store, self.run_id, "x", "OK")):
            self.assertEqual(body.count('data-action="fail"'), 1)
            self.assertIn('id="confirm"', body, "the confirmation dialog travels with the button")
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertIn('"Confirm marking run " + pending.run + " as failed?', script)


class AnswerTests(unittest.TestCase):
    """`R-OG-56.1`, `R-OG-56.2`: answer from the page; the answers wait, no file is written."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.workspace = Path(self.scratch.name)
        self.root = self.workspace / ".acp-orchestrator"
        self.ids = seeder.seed(self.root, runs=1, running=True, questions=False)
        self.run_id = self.ids[0]
        self.store = Store(self.root)
        self.addCleanup(self.store.close)
        self.attempt = self.store.current(self.run_id)["current_attempt"]
        self.store.record_questions(self.run_id, self.attempt, [
            {"question": "First?", "choices": ["yes", "no"], "recommended": 1},
            {"question": "Second?", "choices": ["red", "blue"]},
            {"question": "Third?", "choices": []},
        ])

    def verb(self, verb, ordinal, **fields):
        return bridge.handle(self.root, {
            "action": "control", "confirm": True, "run": self.run_id, "verb": verb,
            "attempt": self.attempt, "ordinal": ordinal, **fields})

    def files(self):
        return sorted(str(path.relative_to(self.workspace)) for path in self.workspace.rglob("*")
                      if ".acp-orchestrator" not in path.parts)

    def test_two_of_three_answered_leave_one_open_and_two_pending_and_no_file(self):
        before = self.files()
        self.assertEqual(self.verb("answer", 1, choice=2)["code"], bridge.OK)
        self.assertEqual(self.verb("answer", 2, text="blue, please")["code"], bridge.OK)
        self.assertEqual(len(self.store.questions(self.run_id)), 1)
        pending = self.store.pending_answers()
        self.assertEqual([(p["ordinal"], p["choice"], p["text"]) for p in pending],
                         [(1, 2, ""), (2, None, "blue, please")])
        self.assertEqual(pending[0]["choice_label"], "no")
        self.assertEqual(self.files(), before, "answering writes no file in the checkout")

    def test_the_read_only_reader_and_the_writer_list_the_same_pending_answers(self):
        """The page (read-only opener) and the launch (writer) share one reader function.

        This row guards the wiring, not the filter: a second implementation in either
        opener would be the divergence of `R-OG-12.8`'s class.
        """

        self.verb("answer", 1, choice=1)
        reading = reader.ReadOnlyStore(self.root)
        self.addCleanup(reading.close)
        self.assertEqual(reading.pending_answers(), self.store.pending_answers())

    def test_an_answer_is_masked_at_write_and_escaped_on_the_page(self):
        from orchestration.web import server

        text = f"<script>alert(1)</script> café {SECRET}"
        self.assertEqual(self.verb("answer", 1, text=text)["code"], bridge.OK)
        stored = self.store.db.execute("SELECT answer FROM questions WHERE ordinal = 1").fetchone()[0]
        self.assertNotIn(SECRET, stored)
        self.assertIn("café", stored.encode("utf-8").decode("utf-8"))
        reading = reader.ReadOnlyStore(self.root)
        self.addCleanup(reading.close)
        page = server.render_questions_page(reading, "x", "OK")
        self.assertNotIn("<script>alert", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertIn("café", page)
        self.assertNotIn(SECRET, page)

    def test_an_answer_can_be_removed_and_the_question_is_open_again(self):
        self.verb("answer", 1, choice=1)
        self.assertEqual(self.verb("unanswer", 1)["code"], bridge.OK)
        self.assertEqual(len(self.store.questions(self.run_id)), 3)
        self.assertEqual(self.store.pending_answers(), [])
        again = self.verb("unanswer", 1)
        self.assertEqual(again["code"], bridge.DECLINED, "nothing left to remove")

    def test_a_refusal_names_a_sentence_and_changes_nothing(self):
        before = dump(self.root)
        for fields, sentence in (
            ({"choice": 9}, "not one of the options"),
            ({"text": "  "}, "Choose an option or write a text."),
            ({"choice": True}, "not one of the options"),
        ):
            with self.subTest(fields=fields):
                reply = self.verb("answer", 1, **fields)
                self.assertEqual(reply["code"], bridge.DECLINED, reply)
                self.assertIn(sentence, reply["reason"])
        self.assertEqual(self.verb("answer", 42, choice=1)["code"], bridge.UNKNOWN_STEP)
        self.assertEqual(dump(self.root), before, "no question or audit row moved")

    def test_the_write_service_needs_its_confirmation(self):
        reply = bridge.handle(self.root, {
            "action": "control", "run": self.run_id, "verb": "answer", "attempt": self.attempt,
            "ordinal": 1, "choice": 1})
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertEqual(self.store.pending_answers(), [])


class BugfixLaunchTests(unittest.TestCase):
    """`R-OG-56.3`: one button, one run, the pending answers and nothing else."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.workspace = Path(self.scratch.name)
        self.root = self.workspace / ".acp-orchestrator"
        ids = seeder.seed(self.root, runs=1, running=True, questions=False)
        self.run_id = ids[0]
        self.store = Store(self.root)
        self.addCleanup(self.store.close)
        attempt = self.store.current(self.run_id)["current_attempt"]
        self.store.record_questions(self.run_id, attempt, [
            {"question": "Q1 Which colour?", "choices": ["red", "blue"]},
            {"question": "Which size?", "choices": ["s", "l"]},
            {"question": "Left open?", "choices": ["x"]},
        ])
        for ordinal, fields in ((1, {"choice": 2}), (2, {"text": "large, with a note"})):
            bridge.handle(self.root, {
                "action": "control", "confirm": True, "run": self.run_id, "verb": "answer",
                "attempt": attempt, "ordinal": ordinal, **fields})
        self.calls = []

    def spawn(self, reply=b"new-run-id\n"):
        calls = self.calls

        class Child:
            def __init__(self):
                self.stdout = io.BytesIO(reply)

        def fake(argv, **kwargs):
            calls.append((argv, kwargs))
            return Child()

        return fake

    def launch(self, reply=b"new-run-id\n", **extra):
        return bridge.handle(self.root, {"action": "launch", "confirm": True, "bugfix": True, **extra},
                             workspace=self.workspace, spawn=self.spawn(reply))

    def test_one_activation_makes_one_run_holding_exactly_the_pending_answers(self):
        refs = [item["ref"] for item in self.store.pending_answers()]
        reply = self.launch(refs=refs)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["run"], "new-run-id")
        argv, kwargs = self.calls[0]
        self.assertEqual(argv[3], "start")
        path = Path(argv[4])
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count("## Answer "), 2)
        self.assertIn("- Question: Q1 Which colour?", text)
        self.assertIn("- Choice: 2. blue", text)
        self.assertIn("- Text: large, with a note", text)
        self.assertNotIn("Left open?", text)
        self.assertEqual(text.count("Q1 Q1"), 0)
        match = re.fullmatch(r"spec/bugfix/\d{4}-\d{2}-\d{2}-[0-9a-f]{8}\.md",
                             argv[argv.index("--commit-spec") + 1])
        self.assertIsNotNone(match)
        self.assertEqual(argv[argv.index("--branch") + 1],
                         "task/bugfix-" + argv[argv.index("--commit-spec") + 1][12:-3])
        self.assertEqual(kwargs["cwd"], str(self.workspace))

    def test_an_answer_launched_once_is_not_launched_again(self):
        """Plant: skip `bugfix_record` and the second launch holds the answers again."""

        self.assertEqual(self.launch()["code"], bridge.OK)
        self.assertEqual(self.store.pending_answers(), [])
        again = self.launch()
        self.assertEqual(again["code"], bridge.BAD_REQUEST)
        self.assertEqual(again["reason"], bridge.REFUSAL_NO_ANSWER)
        self.assertEqual(len(self.calls), 1, "the second activation spawned nothing")
        audit = self.store.db.execute("SELECT action, run_id FROM audit WHERE action = ?",
                                      (state.BUGFIX_ACTION,)).fetchall()
        self.assertEqual([tuple(row) for row in audit], [(state.BUGFIX_ACTION, "new-run-id")])
        launched = self.store.launched_answers()
        self.assertEqual(len(launched), 2)

    def test_a_launched_answer_cannot_be_changed(self):
        self.launch()
        attempt = self.store.current(self.run_id)["current_attempt"]
        reply = bridge.handle(self.root, {
            "action": "control", "confirm": True, "run": self.run_id, "verb": "answer",
            "attempt": attempt, "ordinal": 1, "choice": 1})
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertIn("already launched", reply["reason"])

    def test_a_refused_launch_keeps_the_answers_pending_and_leaves_no_file(self):
        before = dump(self.root)
        requests = self.workspace / ".acp-orchestrator" / "requests"
        reply = self.launch(reply=b"Error: Uncommitted changes in the working tree; commit them.\n")
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertTrue(reply["reason"].startswith("Error: Uncommitted"))
        self.assertEqual(len(self.store.pending_answers()), 2)
        self.assertEqual(dump(self.root), before)
        self.assertEqual(list(requests.glob("*")) if requests.exists() else [], [],
                         "the typed specification of a refused launch is removed")

    def test_the_answers_changed_since_the_page_was_loaded_refuse_the_launch(self):
        reply = self.launch(refs=["nope/1/1"])
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], bridge.REFUSAL_ANSWERS_CHANGED)
        self.assertEqual(self.calls, [])

    def test_no_pending_answer_is_a_refusal_not_a_launch(self):
        self.store.db.execute("UPDATE questions SET state = 'open', answer = NULL")
        self.store.db.commit()
        reply = self.launch()
        self.assertEqual(reply["reason"], bridge.REFUSAL_NO_ANSWER)
        self.assertEqual(self.calls, [])

    def test_the_launch_needs_its_confirmation(self):
        reply = bridge.handle(self.root, {"action": "launch", "bugfix": True},
                              workspace=self.workspace, spawn=self.spawn())
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertEqual(self.calls, [])


class CommitSpecTests(unittest.TestCase):
    """`R-OG-56.3`: the specification is committed on the new task branch, never elsewhere."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.repo = Path(self.scratch.name)
        for argv in (("init", "-q", "-b", "main"), ("config", "user.email", "t@example.invalid"),
                     ("config", "user.name", "Test")):
            subprocess.run(["git", "-C", str(self.repo), *argv], check=True, capture_output=True)
        (self.repo / "README.md").write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "."], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-qm", "base"], check=True,
                       capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "switch", "-qc", "task/bugfix-x"], check=True,
                       capture_output=True)

    def git(self, *argv):
        return subprocess.run(["git", "-C", str(self.repo), *argv], check=True, capture_output=True,
                              text=True, encoding="utf-8").stdout

    def test_the_file_is_committed_on_the_task_branch_and_the_tree_is_clean(self):
        relative = "spec/bugfix/2026-12-14-0123abcd.md"
        cli.commit_spec(self.repo, relative, "# text café\n", "run1")
        self.assertEqual(self.git("branch", "--show-current").strip(), "task/bugfix-x")
        self.assertEqual(self.git("show", "--stat", "--format=%s", "HEAD").splitlines()[0],
                         "spec(bugfix): the answers of the operator, run run1")
        self.assertIn(relative, self.git("show", "--name-only", "--format=", "HEAD"))
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("rev-parse", "main"), self.git("rev-parse", "HEAD~1"),
                         "the default branch did not move")
        self.assertEqual((self.repo / relative).read_bytes(), "# text café\n".encode("utf-8"))

    def test_only_a_bugfix_path_is_admitted(self):
        for relative in ("spec/orchestrator_gui.md", "spec/bugfix/../x.md", "../x.md",
                         "spec/bugfix/2026-12-14-0123abcd.txt", ""):
            with self.subTest(path=relative):
                with self.assertRaises(WorkflowError):
                    cli.commit_spec(self.repo, relative, "x", "run1")
        self.assertEqual(self.git("status", "--porcelain"), "")


class UsageAndProvidersTests(unittest.TestCase):
    """`R-OG-58.2`, `58.3`, `58.4`, `58.1`, `58.5`: levels, cards, header, offline."""

    ROOT = Path(__file__).resolve().parent.parent
    CSS = (ROOT / "orchestration" / "web" / "assets" / "app.css").read_text(encoding="utf-8")
    JS = (ROOT / "orchestration" / "web" / "assets" / "app.js").read_text(encoding="utf-8")

    def window(self, name, percent):
        return {"name": name, "percent": percent, "reset": "", "reset_at": "",
                "exhausted": False, "refused": "", "in_range": True}

    def test_levels_and_words_by_threshold(self):
        cases = ((0, ("ok", "")), (79, ("ok", "")), (80, ("high", "high usage")),
                 (94, ("high", "high usage")), (95, ("critical", "almost exhausted")),
                 (99, ("critical", "almost exhausted")), (100, ("critical", "exhausted")))
        for percent, expected in cases:
            with self.subTest(percent=percent):
                self.assertEqual(views_json.usage_level(percent), expected)

    def test_the_line_carries_its_level_and_word_and_the_script_mirrors_them(self):
        from orchestration.web import server
        for percent, level, word in ((50, "ok", ""), (80, "high", "high usage"),
                                     (97, "critical", "almost exhausted"),
                                     (100, "critical", "exhausted")):
            with self.subTest(percent=percent):
                line = server.usage_window_line(self.window("Week", percent))
                self.assertIn(f'data-level="{level}"', line)
                if word:
                    self.assertIn(f'<strong class="usage-level">{word}</strong>', line)
                else:
                    self.assertNotIn("usage-level", line)
        # The poll script draws the same thresholds and words.
        # v2.9.10 (R-OG-96.1): the script no longer words a usage; it draws the level and the word
        # the server's one function sent with each window.
        for fragment in ('win.level', 'win.word', 'win.text'):
            self.assertIn(fragment, self.JS)

    def test_the_levels_have_their_own_colours(self):
        self.assertRegex(self.CSS, r'\.usage-level[^{]*\{[^}]*var\(--(warn|err)\)')
        self.assertIn('meter[data-level="critical"]', self.CSS)
        self.assertIn('meter[data-level="high"]', self.CSS)

    def test_a_not_installed_card_has_no_control_and_one_card_is_in_use(self):
        from unittest import mock
        from orchestration.web import server
        installed = {"anthropic", "openai"}
        def fake(slug, environ=None, home=None):
            return f"/usr/bin/{slug}" if slug in installed else ""
        with mock.patch.object(views_json, "detect_cli", fake):
            body = server.render_providers_page({}, {}, "127.0.0.1:1", "OK",
                                                service=(server.SERVICE_AVAILABLE, ""))
        cards = re.findall(r'<article class="card not-installed".*?</article>', body, re.S)
        self.assertEqual(len(cards), 5)
        for card in cards:
            self.assertNotIn("<button", card)
            self.assertNotIn("<select", card)
            self.assertNotIn("<input", card)
            self.assertIn("To install it:", card)
        self.assertLessEqual(body.count("data-in-use"), 1)

    def test_the_header_is_one_row_from_1024_and_compact_at_320(self):
        self.assertIn("@media (min-width: 64rem)", self.CSS)
        self.assertRegex(self.CSS, r"@media \(min-width: 64rem\) \{\s*\.topbar \{[^}]*flex-wrap: nowrap")
        self.assertIn("@media (max-width: 40rem)", self.CSS)


class CarrierTests(unittest.TestCase):
    def test_the_command_line_lists_fail_and_the_service_names_its_verbs(self):
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit):
            cli.main(["--help"])
        self.assertIn("fail", out.getvalue())
        self.assertEqual(bridge.CONTROL_VERBS,
                         ("stop", "resume", "retry", "fail", "answer", "unanswer", "choose"))
        self.assertEqual(bridge.ACTIONS,
                         ("control", "rotate", "launch", "usage", "provider", "model", "catalogue",
                          "consult", "project", "alerts"),
                         "the answers and the launch use the existing actions and routes; "
                         "v2.9.9 adds the Alerts-card toggle (R-OG-93.2)")


if __name__ == "__main__":
    unittest.main()
