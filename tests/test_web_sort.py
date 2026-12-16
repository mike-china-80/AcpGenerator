"""Sort the runs by column (`R-OG-65`): the served order, the sort values and the script."""

import glob
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import sqlite3  # noqa: E402

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration import views  # noqa: E402
from orchestration.web import views_json  # noqa: E402

APP_JS = REPO_ROOT / "orchestration" / "web" / "assets" / "app.js"
COLUMNS = ("state", "run", "request", "step", "agent", "blocker", "created", "duration")


def build_ledger(root):
    """Four runs of four states, created one day apart in the order returned."""

    ids = seeder.seed(root, runs=2, running=True, questions=True)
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
    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        for day, run_id in enumerate((ids[0], failed, done, late), 1):
            connection.execute("UPDATE runs SET created = ? WHERE id = ?",
                               (f"2026-01-0{day}T10:00:00+00:00", run_id))
        connection.commit()
    finally:
        connection.close()
    return [ids[0], failed, done, late]


def fact(**over):
    base = {"id": "abc", "request": "r", "step": "plan", "agent": "claude", "blocker": "none",
            "created": "2026-01-01T00:00:00+00:00", "duration": 60, "questions": 0,
            "state": "running"}
    base.update(over)
    return base


class SortKeyTests(unittest.TestCase):
    def test_a_duration_sorts_by_its_seconds_not_its_text(self):
        """R-OG-65.2: `59 min 20 s` sorts before `1 h 5 min`, which the text would reverse."""

        short, long = 59 * 60 + 20, 3600 + 5 * 60
        self.assertEqual(views.duration_words(short), "59 min 20 s")
        self.assertEqual(views.duration_words(long), "1 h 5 min")
        self.assertLess(int(views_json.sort_keys(fact(duration=short))["duration"]),
                        int(views_json.sort_keys(fact(duration=long))["duration"]))
        self.assertGreater("59 min 20 s", "1 h 5 min", "the plant: by text the order is wrong")

    def test_no_value_is_the_empty_string(self):
        keys = views_json.sort_keys(fact(duration=None, blocker="none", step="not recorded",
                                         agent="not recorded"))
        for name in ("duration", "blocker", "step", "agent"):
            self.assertEqual(keys[name], "")

    def test_the_state_is_sorted_by_urgency(self):
        order = ["needs inspection", "failed", "awaiting approval", views.WAITING_STATE,
                 "running", "stop requested", "pending", "stopped", "completed"]
        ranks = [int(views_json.sort_keys(fact(state=state))["state"]) for state in order]
        self.assertEqual(ranks, sorted(ranks))
        self.assertEqual(len(set(ranks)), len(ranks))
        self.assertEqual(views_json.sort_keys(fact(state="running", questions=1))["state"],
                         views_json.sort_keys(fact(state="awaiting approval"))["state"])

    def test_every_column_that_holds_a_value_is_declared(self):
        self.assertEqual(tuple(name for name, _label in views_json.SORT_COLUMNS), COLUMNS)
        self.assertEqual(views_json.DEFAULT_SORT, ("created", "descending"))


class ServedSortTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(build=lambda root: build_ledger(root))
        cls.ids = cls.running.run_ids
        cls.page = cls.running.get("/")[2]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_mixed_state_runs_are_served_newest_created_first(self):
        order = re.findall(r'<tr data-run-row="([0-9a-f]+)"', self.page)
        self.assertEqual(order, list(reversed(self.ids)))

    def test_every_column_header_is_a_button_and_the_sorted_one_says_its_direction(self):
        for name in COLUMNS:
            with self.subTest(column=name):
                self.assertIn(f'id="sort-{name}"', self.page)
        heads = re.findall(r'<th scope="col"[^>]*data-sort-key="(\w+)"([^>]*)>', self.page)
        self.assertEqual([name for name, _rest in heads], list(COLUMNS))
        sorted_heads = [name for name, rest in heads if "aria-sort" in rest]
        self.assertEqual(sorted_heads, ["created"])
        self.assertIn('aria-sort="descending"', self.page)
        self.assertIn("▼", self.page, "a shape as well as a word")

    def test_every_row_carries_the_sort_value_of_each_cell(self):
        rows = re.findall(r"<tr data-run-row.*?</tr>", self.page, re.S)
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertEqual(row.count("data-sort="), len(COLUMNS))

    def test_the_poll_carries_the_same_sort_values_as_the_page(self):
        _status, payload = self.running.json("/api/runs")
        for run in payload["runs"]:
            row = re.search(rf'<tr data-run-row="{run["id"]}".*?</tr>', self.page, re.S).group(0)
            cells = re.findall(r'data-sort="([^"]*)"', row)
            self.assertEqual(cells, [run["sort"][name] for name in COLUMNS])

    def test_a_phone_has_a_sort_picker_with_both_directions_of_every_column(self):
        found = re.search(r'<select id="runs-sort">(.*?)</select>', self.page, re.S).group(1)
        self.assertEqual(len(re.findall("<option", found)), 2 * len(COLUMNS))
        self.assertIn('<label for="runs-sort">', self.page)


HARNESS = r"""
const fs = require('fs');
const source = fs.readFileSync(process.argv[2], 'utf8');
const start = source.indexOf('var runSort = ');
const end = source.indexOf('  ["sort-state"', start);
const rows = JSON.parse(process.argv[3]).map(function (sort, index) {
  const cells = {};
  Object.keys(sort).forEach(function (name) {
    cells[name] = { getAttribute: function () { return sort[name]; } };
  });
  return {
    id: index, cells: cells,
    querySelector: function (selector) {
      if (selector === 'td.id') { return cells.run; }
      const found = /data-field="(\w+)"/.exec(selector);
      return found ? cells[found[1]] : null;
    }
  };
});
const body = {
  querySelectorAll: function () { return rows.slice(); },
  appendChild: function (row) { rows.splice(rows.indexOf(row), 1); rows.push(row); }
};
const document = {
  querySelector: function () { return body; },
  querySelectorAll: function () { return []; },
  getElementById: function () { return null; }
};
eval(source.slice(start, end) + '\nglobalThis.api = { chooseSort, runSort: function () { return runSort; } };');
const out = {};
JSON.parse(process.argv[4]).forEach(function (step) {
  api.chooseSort(step[0], step[1]);
  out[step.join(':')] = rows.map(function (row) { return row.id; });
});
console.log(JSON.stringify(out));
"""


def find_node():
    """node, from the PATH or from an nvm install (the hermetic PATH drops nvm's directory)."""

    found = shutil.which("node")
    if found:
        return found
    installs = sorted(glob.glob("/home/*/.nvm/versions/node/*/bin/node"))
    return installs[-1] if installs else None


@unittest.skipUnless(find_node(), "node is not installed")
class ScriptSortTests(unittest.TestCase):
    def run_script(self, rows, steps):
        with tempfile.TemporaryDirectory() as scratch:
            harness = Path(scratch) / "harness.js"
            harness.write_text(HARNESS, encoding="utf-8")
            done = subprocess.run(
                [find_node(), str(harness), str(APP_JS), json.dumps(rows), json.dumps(steps)],
                capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr[-400:])
        return json.loads(done.stdout)

    def rows(self):
        def row(run, created, duration, step="plan"):
            return {"state": "4", "run": run, "request": run, "step": step, "agent": "claude",
                    "blocker": "", "created": created, "duration": duration}
        return [row("c", "2026-01-03", "3900"), row("b", "2026-01-02", "3560"),
                row("a", "2026-01-01", ""), row("d", "2026-01-00", "600", step="")]

    def test_duration_sorts_by_value_with_no_value_last_in_both_directions(self):
        out = self.run_script(self.rows(), [["duration", "ascending"], ["duration", "descending"]])
        # ids are positions: 0=c(3900) 1=b(3560) 2=a(none) 3=d(600)
        self.assertEqual(out["duration:ascending"], [3, 1, 0, 2])
        self.assertEqual(out["duration:descending"], [0, 1, 3, 2])

    def test_a_text_column_sorts_and_an_empty_value_comes_last(self):
        out = self.run_script(self.rows(), [["step", "ascending"], ["step", "descending"],
                                            ["run", "ascending"]])
        self.assertEqual(out["step:ascending"][-1], 3)
        self.assertEqual(out["step:descending"][-1], 3)
        self.assertEqual(out["run:ascending"], [2, 1, 0, 3])

    def test_a_tie_keeps_the_newest_created_first(self):
        out = self.run_script(self.rows(), [["agent", "ascending"]])
        self.assertEqual(out["agent:ascending"], [0, 1, 2, 3])

    def test_choosing_the_same_column_again_reverses_it(self):
        out = self.run_script(self.rows(), [["created", "ascending"], ["created", "descending"]])
        self.assertEqual(out["created:ascending"], [3, 2, 1, 0])
        self.assertEqual(out["created:descending"], [0, 1, 2, 3])


if __name__ == "__main__":
    unittest.main()
