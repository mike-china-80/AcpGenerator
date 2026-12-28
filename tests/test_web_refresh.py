"""What each page refreshes by itself, and that none is left stale (`R-OG-41`).

There is no JS runtime in the suite, so the poll is asserted at three joints:

* the **contract**: every `data-field` the server renders on the run list, the run
  page, the tasks table and the question blocks has a patch in `app.js` and a key in
  the JSON the poll reads, and the reverse (`R-OG-41.2`, `41.4`);
* the **store**: a store changed under a loaded page shows in the next JSON poll and,
  after a reload, in the page, with the same words (`R-OG-41.2`, `41.3`);
* the **plant**: one run-page value left out of the script's refresh reddens the
  contract (`R-OG-41.4`).

The `expected_*` helpers below are the per-field formulas of `app.js` written once
more in Python; a cell the server renders must equal what the script would patch.
"""

import html
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration import views  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"

#: The cells of each refreshed table and the JSON key behind each, written from
#: `R-OG-41.2`'s list (status, attempts, duration, start, agent and model, tasks),
#: not read from the module under test.
#: v2.9.2 (R-OG-54.2) changed this table: a run's row shows its state, request, step, agent,
#: blocker, creation time and duration (written in hours, minutes and seconds, so the key is
#: `duration_text`) and its `Mark failed` action (R-OG-57.1); kind, phase and model left the row.
RUN_ROW_FIELDS = {"state": ("state",), "created": ("created",), "request": ("request",),
                  "kind": ("kind",), "project": ("project",),  # v2.9.8 (R-OG-88.3)
                  "step": ("step",), "agent": ("agent",), "blocker": ("blocker",),
                  "duration": ("duration_text",), "action": ("state",)}
STEP_ROW_FIELDS = {
    "current": ("current",), "status": ("status",),
    "attempts": ("attempt_count", "current_attempt"), "duration": ("duration_text",),
    "started": ("started",), "finished": ("finished",), "choice": ("choice_text",),
}
TASK_ROW_FIELDS = {name: (name,) for name in ("task", "status", "agent", "worktree", "message")}

#: Per script table: its name in `app.js` and the fields it must patch.
SCRIPT_TABLES = {
    "RUN_FIELDS": RUN_ROW_FIELDS, "STEP_FIELDS": STEP_ROW_FIELDS,
    "TASK_FIELDS": TASK_ROW_FIELDS,
}


def script():
    return (ASSETS / "app.js").read_text(encoding="utf-8")


def script_fields(source, table):
    """The field names one patch table of the script declares."""

    start = source.index(f"var {table} = {{")
    end = source.index("\n  };", start)
    return set(re.findall(r"^    (\w+): function", source[start:end], re.M))


def served_fields(body, row_attribute):
    """The `data-field` names inside the rows keyed by ``row_attribute``."""

    names = set()
    for row in re.findall(rf"<tr {row_attribute}=[^>]*>(.*?)</tr>", body, re.S):
        names |= set(re.findall(r'data-field="(\w+)"', row))
    return names


def stale_fields(source, body):
    """What the poll leaves stale: served fields the script does not patch."""

    stale = set()
    for table, row_attribute in (
        ("RUN_FIELDS", "data-run-row"), ("STEP_FIELDS", "data-step-row"),
        ("TASK_FIELDS", "data-task-row"),
    ):
        stale |= {f"{table}.{name}" for name in served_fields(body, row_attribute)
                  if name not in script_fields(source, table)}
    return stale


def cell(body, field, row_key):
    """The text of one served cell, tags removed."""

    row = re.search(rf'<tr data-[a-z]+-row="{re.escape(row_key)}"[^>]*>(.*?)</tr>', body, re.S).group(1)
    inner = re.search(rf'data-field="{field}"[^>]*>(.*?)</(?:td|span)>', row, re.S).group(1)
    return html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()


def expected_step(field, step):
    """What `STEP_FIELDS[field]` of `app.js` writes for one step of the JSON."""

    if field == "current":
        return "(current)" if step["current"] else ""
    if field == "attempts":
        current = step["current_attempt"]
        return f"{step['attempt_count']} ({'-' if current is None else current})"
    if field == "duration":
        return step["duration_text"]  # v2.9.2 (R-OG-54.3): hours, minutes and seconds
    if field in ("started", "finished"):
        return (step[field] or "not recorded").replace("T", " ", 1)
    if field == "choice":
        return step["choice_text"] or "not recorded"
    return str(step[field])


class StoreWriter:
    """A second writer on the served root: the command line of `R-OG-41.2`."""

    def __init__(self, root):
        self.store = Store(root)

    def __enter__(self):
        return self.store

    def __exit__(self, *_exc):
        self.store.close()


def build_one_run(root):
    import support.seed_orchestration as seeder

    return seeder.seed(root, runs=1, running=False, questions=False)


class ContractTests(unittest.TestCase):
    """`R-OG-41.1`, `41.2`: each served value has a patch and a JSON source."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(build=build_one_run)
        cls.run_id = cls.running.run_ids[0]
        with StoreWriter(cls.running.root) as store:
            store.task_put(cls.run_id, "T1", status="running", agent="claude")
        cls.pages = {
            "list": cls.running.get("/")[2],
            "run": cls.running.get(f"/runs/{cls.run_id}")[2],
        }

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_served_field_has_the_contract_name_and_a_patch(self):
        self.assertEqual(served_fields(self.pages["list"], "data-run-row"), set(RUN_ROW_FIELDS))
        self.assertEqual(served_fields(self.pages["run"], "data-step-row"), set(STEP_ROW_FIELDS))
        self.assertEqual(served_fields(self.pages["run"], "data-task-row"), set(TASK_ROW_FIELDS))
        source = script()
        for table, fields in SCRIPT_TABLES.items():
            with self.subTest(table=table):
                self.assertEqual(script_fields(source, table), set(fields))
        self.assertEqual(stale_fields(source, self.pages["list"] + self.pages["run"]), set())

    def test_every_json_key_a_patch_reads_is_in_the_payload(self):
        _status, runs = self.running.json("/api/runs")
        _status, detail = self.running.json(f"/api/runs/{self.run_id}")
        for field, keys in RUN_ROW_FIELDS.items():
            for key in keys:
                self.assertIn(key, runs["runs"][0], f"run list field {field}")
        for field, keys in STEP_ROW_FIELDS.items():
            for key in keys:
                self.assertIn(key, detail["steps"][0], f"step field {field}")
        for field, keys in TASK_ROW_FIELDS.items():
            for key in keys:
                self.assertIn(key, detail["tasks"][0], f"task field {field}")
        for key in ("state", "run", "steps", "tasks", "questions"):
            self.assertIn(key, detail)
        self.assertIn("phase", detail["run"])

    def test_the_run_page_is_rendered_from_the_payload_the_poll_reads(self):
        self.assertEqual(
            server.run_payload.__module__, server.__name__,
            "the page and the poll share one payload builder",
        )
        _status, detail = self.running.json(f"/api/runs/{self.run_id}")
        for step in detail["steps"]:
            for field in STEP_ROW_FIELDS:
                if field in ("started", "finished"):
                    continue
                with self.subTest(step=step["name"], field=field):
                    self.assertEqual(
                        cell(self.pages["run"], field, f"{self.run_id}/{step['name']}"),
                        expected_step(field, step),
                    )

    def test_the_marker_of_the_script_is_the_one_the_server_writes(self):
        """The recommended marker is written by the server only (R-OG-55, R-OG-56).

        v2.9.2 changed this test: it compared the marker the script wrote when it drew a
        question with the server's. The script no longer draws a question - the Questions
        page is served whole and the poll only says it changed - so the script must carry
        no marker at all, and the server's own marker is the one literal.
        """

        self.assertNotIn("RECOMMENDED_MARKER", script())
        self.assertEqual(views.RECOMMENDED_MARKER, " (recommended)")

    def test_the_run_page_keeps_its_phase_and_branch_in_cells_the_poll_patches(self):
        body = self.pages["run"]
        self.assertIn('data-field="phase"', body)
        self.assertIn("data-branch-for=", body)
        source = script()
        self.assertIn("payload.run.phase", source)
        self.assertIn("payload.run.branch", source)

    def test_every_page_the_poll_serves_declares_its_container(self):
        self.assertIn("<tbody data-runs>", self.pages["list"])
        self.assertIn("<tbody data-steps>", self.pages["run"])
        self.assertIn("data-tasks", self.pages["run"])
        # v2.9.2 (R-OG-54.1): the Runs page and the run page list no question; the run page
        # serves the empty, hidden line its count fills, and the Questions page its container.
        self.assertNotIn("data-questions", self.pages["list"].replace("data-questions-line", ""))
        self.assertIn("data-questions-line", self.pages["run"])
        _s, _h, questions = self.running.get("/questions")
        self.assertIn("data-questions", questions)
        self.assertIn("data-open-questions", questions)


class PollBehaviourTests(unittest.TestCase):
    """`R-OG-41.2`: a failed poll keeps the values, and a patch moves nothing else."""

    def test_a_failed_poll_keeps_the_last_values_and_says_so(self):
        source = script()
        self.assertIn('"Last update " + when + ", retrying"', source)
        refresh = source[source.index("function refresh()"):source.index("function start()")]
        self.assertRegex(refresh, r"\.catch\(function \(\) \{\s+retrying\(\);")
        get_json = source[source.index("function getJson("):source.index("var lastGood")]
        self.assertIn("if (!response.ok)", get_json, "an error status is a failed poll")
        retrying = source[source.index("function retrying()"):source.index("function succeeded()")]
        self.assertNotIn("textContent = \"\"", retrying)
        self.assertNotRegex(retrying, r"querySelector", "a failed poll touches no value cell")

    def test_a_patch_writes_text_and_moves_neither_focus_nor_scroll(self):
        source = script()
        region = source[source.index("function element("):source.index("function start()")]
        for forbidden in ("focus(", "scrollTo", "scrollIntoView", "scrollTop", "innerHTML",
                          "location.reload", "location.assign", "replaceChildren"):
            self.assertNotIn(forbidden, region)

    def test_the_run_list_inserts_a_row_for_a_run_id_it_has_not_shown(self):
        source = script()
        self.assertIn("function buildRunRow(", source)
        applied = source[source.index("function applyRuns("):source.index("function applyRun(")]
        self.assertIn("reconcileRows(body, \"data-run-row\"", applied)

    def test_the_questions_page_and_the_main_page_follow_the_register(self):
        source = script()
        self.assertIn('"/api/hub/questions"', source)
        self.assertIn("patchQuestions(", source)
        self.assertIn("patchQuestionCount(", source)
        self.assertIn("patchQuestionsLine(", source, "the run page's line follows the register")


class StoreChangeTests(unittest.TestCase):
    """`R-OG-41.2`, `41.3`: a store changed under a loaded page, then a reload."""

    def setUp(self):
        self.running = fixtures.RunningServer(build=build_one_run)
        self.addCleanup(self.running.close)
        self.run_id = self.running.run_ids[0]

    def test_a_run_created_from_the_command_line_is_in_the_next_poll_and_the_reload(self):
        _s, _h, before = self.running.get("/")
        self.assertEqual(len(re.findall(r"data-run-row=", before)), 1)
        with StoreWriter(self.running.root) as store:
            new = store.create("claude", "from the command line",
                               [(name, []) for name in ("plan", "plan-review")])
        _status, payload = self.running.json("/api/runs")
        self.assertIn(new, [row["id"] for row in payload["runs"]], "first poll")
        _s, _h, after = self.running.get("/")
        self.assertIn(f'data-run-row="{new}"', after, "reload")
        row = next(row for row in payload["runs"] if row["id"] == new)
        for field in RUN_ROW_FIELDS:
            if field == "action":
                wanted = "" if row["state"] in ("completed", "failed") else "Mark failed"
            elif field == "duration":
                wanted = row["duration_text"]
            else:
                wanted = str(row[field])
            self.assertEqual(cell(after, field, new), wanted, field)

    def test_a_step_that_ran_shows_its_status_attempts_duration_and_agent(self):
        with StoreWriter(self.running.root) as store:
            claimed = store.claim(self.run_id)
            _s, _h, running_page = self.running.get(f"/runs/{self.run_id}")
            store.finish(self.run_id, claimed[1], "passed", "done")
        _status, detail = self.running.json(f"/api/runs/{self.run_id}")
        step = next(row for row in detail["steps"] if row["name"] == claimed[0]["name"])
        self.assertEqual(step["status"], "passed")
        self.assertEqual(step["attempt_count"], 1)
        _s, _h, after = self.running.get(f"/runs/{self.run_id}")
        key = f"{self.run_id}/{step['name']}"
        self.assertIn(">running<", re.search(
            rf'data-state-for="{re.escape(key)}"[^>]*>(.*?)</td>', running_page, re.S).group(0))
        for field in ("status", "attempts", "duration", "current", "choice"):
            with self.subTest(field=field):
                self.assertEqual(cell(after, field, key), expected_step(field, step))
        self.assertTrue(step["choice_text"], "the step names its agent and model")

    def test_a_task_declared_after_the_load_arrives_in_the_poll_and_the_reload(self):
        _status, before = self.running.json(f"/api/runs/{self.run_id}")
        self.assertEqual(before["tasks"], [])
        _s, _h, page = self.running.get(f"/runs/{self.run_id}")
        self.assertIn("<div data-tasks></div>", page, "the container waits for a task")
        with StoreWriter(self.running.root) as store:
            store.task_put(self.run_id, "T9", status="running", agent="codex", message="m")
        _status, after = self.running.json(f"/api/runs/{self.run_id}")
        self.assertEqual([t["task"] for t in after["tasks"]], ["T9"])
        _s, _h, page = self.running.get(f"/runs/{self.run_id}")
        for field in TASK_ROW_FIELDS:
            self.assertEqual(cell(page, field, "T9"), after["tasks"][0][field], field)

    def test_a_question_asked_after_the_load_is_in_every_surface_that_lists_it(self):
        with StoreWriter(self.running.root) as store:
            claimed = store.claim(self.run_id)
            store.record_questions(self.run_id, claimed[1], [
                {"question": "Which?", "choices": ["a", "b"], "recommended": 2}])
        _status, hub = self.running.json("/api/hub/questions")
        self.assertEqual(hub["count"], 1)
        _status, detail = self.running.json(f"/api/runs/{self.run_id}")
        self.assertEqual([q["text"] for q in detail["questions"]], ["Which?"])
        # v2.9.2 (R-OG-54.1): only the Questions page lists the question; the Runs page and the
        # run page say how many are open and link to it, and carry no text of the question.
        _s, _h, page = self.running.get("/questions")
        self.assertIn(f'data-question="{self.run_id}/{claimed[1]}/1"', page)
        self.assertEqual(page.count("(recommended)"), 1)
        for path in ("/", f"/runs/{self.run_id}"):
            with self.subTest(path=path):
                _s, _h, body = self.running.get(path)
                self.assertNotIn("Which?", body)
                self.assertNotIn("(recommended)", body)
                self.assertIn(f'/questions#run-{self.run_id}', body)
                self.assertIn("1 open question", body)

    def test_a_reload_never_serves_an_earlier_state(self):
        _s, _h, first = self.running.get(f"/runs/{self.run_id}")
        with StoreWriter(self.running.root) as store:
            claimed = store.claim(self.run_id)
        _s, _h, second = self.running.get(f"/runs/{self.run_id}")
        self.assertNotEqual(first, second)
        key = f"{self.run_id}/{claimed[0]['name']}"
        self.assertEqual(cell(second, "status", key), "running")


class PlantTests(unittest.TestCase):
    """`R-OG-41.4`: one run-page value left out of the refresh reddens the contract."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(build=build_one_run)
        cls.body = cls.running.get(f"/runs/{cls.running.run_ids[0]}")[2]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_each_step_value_dropped_from_the_script_is_found_stale(self):
        source = script()
        self.assertEqual(stale_fields(source, self.body), set())
        for field in STEP_ROW_FIELDS:
            with self.subTest(field=field):
                start = source.index("var STEP_FIELDS = {")
                end = source.index("\n  };", start)
                table = source[start:end]
                planted_table = re.sub(
                    rf"^    {field}: function.*?(?=^    \w+: function|\Z)", "", table,
                    flags=re.S | re.M)
                self.assertNotEqual(planted_table, table)
                planted = source[:start] + planted_table + source[end:]
                self.assertEqual(stale_fields(planted, self.body), {f"STEP_FIELDS.{field}"})

    def test_a_served_value_with_no_patch_reddens_the_same_scan(self):
        planted = self.body.replace('data-field="duration"', 'data-field="elapsed"', 1)
        self.assertNotEqual(planted, self.body)
        self.assertEqual(stale_fields(script(), planted), {"STEP_FIELDS.elapsed"})


if __name__ == "__main__":
    unittest.main()
