"""Why a step or a link was left out (`R-OG-77`), offline.

One seeded run per case; each sentence is read back from the three surfaces - the run analysis,
the 2D map with its list, and the 3D view - so they cannot differ (`R-OG-77.1`).
"""

import json
import os
import re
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

import support  # noqa: E402,F401
from support import web_fixtures as fixtures  # noqa: E402
from orchestration import __main__ as console  # noqa: E402
from orchestration import delegations  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

STEPS = ("plan", "plan-review", "approval", "implement", "review", "validate")
OLD = "2026-01-05T09:00:00+00:00"
FIRST_RECORD = "2026-06-01T09:00:00+00:00"
NEW = "2026-12-20T09:00:00+00:00"
HOSTILE = ('| dba_dwh_specialist | No impact: <script>alert("x")</script> '
           '[go](javascript:alert(1)) |')


def seed_run(store, kind="claude", phase="prod", passed=(), failed=(), started=NEW,
             project=None, agent=None):
    """A run whose ``passed`` and ``failed`` steps each hold one attempt; the rest none."""

    run_id = store.create(kind, f"omission case {kind} {len(store.list_runs())}",
                          [(name, []) for name in STEPS], phase=phase)
    with store.db:
        for name, status in [(n, "passed") for n in passed] + [(n, "failed") for n in failed]:
            cursor = store.db.execute(
                "INSERT INTO attempts (run_id, step, status, started, finished, agent)"
                " VALUES (?, ?, ?, ?, ?, ?)", (run_id, name, status, started, started, agent or kind))
            store.db.execute(
                "UPDATE steps SET status = ?, current_attempt = ? WHERE run_id = ? AND name = ?",
                (status, cursor.lastrowid, run_id, name))
        if "plan-review" in passed:  # the operator approved: that step has no attempt
            store.db.execute(
                "UPDATE steps SET status = 'passed' WHERE run_id = ? AND name = 'approval'", (run_id,))
        if "implement" in passed:
            store.db.execute(
                "UPDATE steps SET status = 'passed' WHERE run_id = ? AND name = 'approval'", (run_id,))
        if project is not None:
            store.db.execute("UPDATE runs SET project = ? WHERE id = ?", (str(project), run_id))
    return run_id


def link(phase, source, target, kind="assigns"):
    """The row number of one declared link."""

    return next(r["n"] for r in server.FLOW["flow"]["rows"]
                if (r["phase"], r["from"], r["to"], r["kind"]) == (phase, source, target, kind))


class Cases(unittest.TestCase):
    """One run per case on one served store."""

    @classmethod
    def setUpClass(cls):
        server.load_flow(REPO_ROOT)
        cls.directory = tempfile.TemporaryDirectory()
        cls.project = Path(cls.directory.name).resolve() / "project"
        (cls.project / "docs" / "tasks").mkdir(parents=True)
        (cls.project / "docs" / "plans").mkdir()
        cls.running = fixtures.RunningServer(runs=1, running=False, questions=False)
        cls.runs = {}
        store = Store(cls.running.root)
        try:
            cls.runs["never"] = seed_run(store, passed=("plan",), failed=("plan-review",))
            cls.runs["delegation"] = seed_run(store, passed=("plan", "plan-review", "implement"))
            for target, outcome in (("developer", "failed"), ("documentalist", "never answered")):
                delegations.record(store.db, cls.runs["delegation"], "implement", "team_lead",
                                   target, FIRST_RECORD, outcome)
            cls.runs["impact"] = seed_run(
                store, phase="dev", passed=("plan", "plan-review"), project=cls.project)
            cls.runs["gone"] = seed_run(
                store, phase="dev", passed=("plan", "plan-review"),
                project=cls.project / "nowhere")
            cls.runs["predates"] = seed_run(store, passed=("plan", "implement"), started=OLD)
            cls.runs["silent"] = seed_run(store, kind="codex", passed=("plan", "implement"))
            cls.runs["passed"] = seed_run(store, passed=("plan", "implement"))
            cls.runs["nothing"] = seed_run(store, passed=("plan",), failed=("plan-review",),
                                           started=NEW)
            # A run whose only delegation is a generic helper (`R-OG-82.4`).
            cls.runs["helper"] = seed_run(store, passed=("plan", "implement"))
            delegations.record(store.db, cls.runs["helper"], "implement", "team_lead", "helper",
                               FIRST_RECORD, "answered", subagent_type="general-purpose")
            # A vibe run that reports nothing: never case 5 (`R-OG-77.2`, amended v2.9.12).
            cls.runs["vibe-silent"] = seed_run(store, kind="vibe", passed=("plan", "implement"))
            # A vibe run whose failed delegation is recovered from its ACP transcript (`R-OG-64.8`).
            cls.runs["vibe-transcript"] = seed_run(store, kind="vibe", passed=("plan", "implement"))
        finally:
            store.close()
        cls.write_acp_transcript(cls.runs["vibe-transcript"])
        cls.decisions = cls.project / "docs" / "tasks" / f"run-{cls.runs['impact']}-decisions.md"
        cls.decisions.write_text(
            "# Decisions\n"
            "- developer_x: no impact, another role\n"
            "- dba_dwh_specialist is consulted later\n"
            f"{HOSTILE}\n", encoding="utf-8")
        (cls.project / "docs" / "plans" / f"run-{cls.runs['impact']}-plan.md").write_text(
            "| operator_delegate | No impact: no decision block |\n", encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.running.close()
        cls.directory.cleanup()

    @classmethod
    def write_acp_transcript(cls, run_id):
        """One failed `task` delegation (implement, team_lead to developer), ACP-shaped."""

        def line(update, seq):
            return {"ts": f"2026-12-20T09:30:0{seq}+00:00", "seq": seq, "dir": "in",
                    "jsonrpc": "2.0", "method": "session/update",
                    "params": {"sessionId": "s", "update": update}}

        lines = [
            line({"sessionUpdate": "tool_call", "toolCallId": "tc1", "kind": "task",
                  "status": "pending", "rawInput": {"agent": "developer"}}, 1),
            line({"sessionUpdate": "tool_call_update", "toolCallId": "tc1", "status": "failed"}, 2),
        ]
        path = cls.running.root / "transcripts" / run_id / "implement"
        path.mkdir(parents=True, exist_ok=True)
        (path / "1.jsonl").write_text("\n".join(json.dumps(l) for l in lines) + "\n", encoding="utf-8")

    def page(self, path):
        status, _headers, body = self.running.get(path)
        self.assertEqual(status, 200, body[:300])
        return body

    def surfaces(self, case, number, expected):
        """``expected`` is the sentence on the run page, the 2D map, its list and the 3D view."""

        run_id = self.runs[case]
        escaped = server._escape(expected)
        run_page = self.page(f"/runs/{run_id}")
        section = run_page.split("<h3>Omitted links and steps</h3>", 1)[1]
        self.assertIn(f'data-field="omission-why">{escaped}</td>', section)
        body = self.page(f"/map?run={run_id}")
        flat = body.split('id="map-2d">', 1)[1].split('id="map-3d">', 1)[0]
        solid = body.split('id="map-3d">', 1)[1].split('id="flow-list"', 1)[0]
        listing = body.split('id="flow-list"', 1)[1]
        for surface, pattern in ((flat, rf'<g class="link [^>]*data-link="{number}".*?</desc>'),
                                 (solid, rf'<g class="link3 [^>]*data-link="{number}".*?</desc>'),
                                 (listing, rf'<tr [^>]*data-link="{number}".*?</tr>')):
            self.assertIn(escaped, re.search(pattern, surface, re.S).group(0))
        return run_page

    def test_never_reached_names_where_the_run_is(self):
        expected = "The step implement was never reached: the run failed at plan-review."
        body = self.surfaces("never", link("implement", "team_lead", "developer"), expected)
        self.assertIn('<td data-label="Item">step implement</td>', body)
        self.assertIn(f'href="/runs/{self.runs["never"]}/steps/plan-review?attempt=', body)

    def test_a_failed_and_an_unanswered_delegation_are_named(self):
        self.surfaces("delegation", link("implement", "team_lead", "developer"),
                      "The delegation to developer was made but failed (failed).")
        body = self.surfaces("delegation", link("implement", "team_lead", "documentalist"),
                             "The delegation to documentalist was made but never answered.")
        self.assertIn("declared and used (failed)", self.page(f"/map?run={self.runs['delegation']}"))
        self.assertIn("Attempt ", body)

    def test_dev_quotes_the_recorded_line_verbatim_and_inert(self):
        number = link("plan-review", "team_lead", "dba_dwh_specialist", "consults")
        expected = f'Phase dev: dba_dwh_specialist was not consulted: "{HOSTILE}".'
        body = self.surfaces("impact", number, expected)
        self.assertNotIn("<script>alert", body)
        self.assertIn(f'href="/runs/{self.runs["impact"]}/evidence/decisions#L4"', body)
        evidence = self.page(f"/runs/{self.runs['impact']}/evidence/decisions")
        self.assertIn('<li id="L4">', evidence)
        self.assertNotIn("<script>alert", evidence)
        self.assertNotIn('href="javascript:', evidence)
        self.assertIn('<li id="L1">', self.page(f"/runs/{self.runs['impact']}/evidence/plan"))

    def test_a_longer_role_id_is_not_quoted_and_the_plan_file_is_read(self):
        body = self.page(f"/runs/{self.runs['impact']}")
        self.assertNotIn("developer was not consulted", body)
        self.assertIn("operator_delegate", body)

    def test_a_lost_plan_file_reads_evidence_no_longer_present_with_no_link(self):
        run_id = self.runs["gone"]
        body = self.page(f"/runs/{run_id}")
        path = f"docs/plans/run-{run_id}-plan.md"
        self.assertIn(f'<td data-label="Evidence">{path}: evidence no longer present</td>', body)
        self.assertIn("evidence no longer present",
                      self.page(f"/runs/{run_id}/evidence/plan"))

    def test_an_attempt_older_than_the_record_has_nothing_recorded(self):
        self.surfaces("predates", link("implement", "team_lead", "developer"),
                      "Nothing was recorded for this attempt.")

    def test_an_agent_that_reports_nothing_is_named(self):
        self.surfaces("silent", link("implement", "team_lead", "developer"),
                      "The agent codex does not report delegations.")

    def test_a_vibe_run_that_reports_nothing_is_never_told_it_does_not_report(self):
        """R-OG-77.2 case 5 amended in v2.9.12: case 5 applies only outside `REPORTING_KINDS`;
        a vibe run with no recovered record gets the none-reported reading, never case 5."""

        body = self.surfaces("vibe-silent", link("implement", "team_lead", "developer"),
                             "The step implement passed with no delegation reported.")
        self.assertNotIn("does not report delegations", body)

    def test_a_vibe_run_reads_a_failed_delegation_back_from_its_acp_transcript(self):
        """R-OG-64.8: the transcript-sourced failed delegation drives case 2 on every surface."""

        self.surfaces("vibe-transcript", link("implement", "team_lead", "developer"),
                      "The delegation to developer was made but failed (failed).")

    def test_a_passed_step_with_no_delegation_and_a_newer_run_is_not_predating(self):
        body = self.surfaces("passed", link("implement", "team_lead", "developer"),
                             "The step implement passed with no delegation reported.")
        self.assertNotIn("Nothing was recorded", body)
        self.assertIn("0 delegations reported in this step, none to developer", body)

    def test_a_helper_only_run_still_yields_the_omission_sentence(self):
        """R-OG-82.4: a helper never counts as a role delegation for R-OG-77 - a run
        whose only delegation is a helper reads on every surface as one with none
        reported, and the helper never becomes a map role row."""

        run_id = self.runs["helper"]
        run_page = self.surfaces("helper", link("implement", "team_lead", "developer"),
                                 "The step implement passed with no delegation reported.")
        # The helper is listed in the analysis table with its label...
        self.assertIn("helper (general-purpose)", run_page)
        # ...but never as a role row of the map or its list.
        map_page = self.page(f"/map?run={run_id}")
        listing = map_page.split('id="flow-list"', 1)[1]
        self.assertNotIn('data-to="helper"', listing)
        self.assertNotIn('data-from="helper"', listing)

    def test_nothing_to_read_says_exactly_that(self):
        self.surfaces("nothing", link("plan-review", "team_lead", "analyst", "consults"),
                      server.NO_RECORDED_REASON)

    def test_a_phase_that_is_not_a_step_says_so(self):
        self.surfaces(
            "passed", link("framing", "team_lead", "spec_specialist", "consults"),
            "The phase framing is not a console step: the console records no delegation for it.")

    def test_only_the_two_files_of_the_run_are_served(self):
        run_id = self.runs["impact"]
        for path in (f"/runs/{run_id}/evidence/..", f"/runs/{run_id}/evidence/secrets",
                     f"/runs/{run_id}/evidence/%2e%2e%2fplan", "/runs/../evidence/plan",
                     "/runs/unknown/evidence/plan", f"/runs/{run_id}/evidence/plan/x"):
            with self.subTest(path=path):
                self.assertEqual(self.running.get(path)[0], 404)
        self.assertEqual(views_json.evidence_lines(self.project, "../x", "plan")[0], "refused")
        self.assertEqual(views_json.evidence_lines(self.project, run_id, "../plan")[0], "refused")

    def test_a_symbolic_link_is_refused(self):
        secret = Path(self.directory.name) / "secret.txt"
        secret.write_text("developer no impact TOPSECRET\n", encoding="utf-8")
        project = Path(self.directory.name).resolve() / "linked"
        (project / "docs" / "tasks").mkdir(parents=True)
        try:
            os.symlink(secret, project / "docs" / "tasks" / "run-abc-decisions.md")
        except (OSError, NotImplementedError):
            self.skipTest("this host does not let the account create a symbolic link")
        self.assertEqual(views_json.evidence_lines(project, "abc", "decisions"),
                         ("refused", [], False))

    def test_an_attempt_is_asked_for_by_number(self):
        run_id = self.runs["passed"]
        store = Store(self.running.root)
        try:
            attempt = store.history(run_id, "implement")[0]["id"]
            other = store.history(run_id, "plan")[0]["id"]
        finally:
            store.close()
        body = self.page(f"/runs/{run_id}/steps/implement?attempt={attempt}")
        self.assertIn(f", attempt {attempt}</h2>", body)
        for asked in (str(other), "999999", "x", "-1", "9" * 30):
            with self.subTest(attempt=asked):
                self.assertEqual(
                    self.running.get(f"/runs/{run_id}/steps/implement?attempt={asked}")[0], 404)

    def test_nothing_left_out_says_so(self):
        self.assertIn("Nothing was left out.", server.omissions_table({"links": {}, "steps": []}))


class _DelegatingClaude:
    """A backend that reports one delegation while its turn runs."""

    on_message = None

    def __init__(self, path, **arguments):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def start_or_resume(self, thread, write):
        return "session"

    def run(self, session, prompt, stopped, record_turn):
        for record in (
            {"type": "assistant", "message": {"content": [{
                "type": "tool_use", "id": "a", "name": "Task",
                "input": {"subagent_type": "developer"}}]}},
            {"type": "user", "message": {"content": [{
                "type": "tool_result", "tool_use_id": "a"}]}},
        ):
            self.on_message(json.loads(json.dumps(record)))
        return "passed", "done"


class DeclaredTaskTests(unittest.TestCase):
    """R-OG-77.3: a declared task records its delegations like a step."""

    def test_a_task_turn_records_the_delegation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "state"
            store = Store(root)
            try:
                run_id = store.create("claude", "tasks", [("implement", [])])
                run = store.run(run_id)
                with mock.patch.object(console, "Claude", _DelegatingClaude):
                    console._task_turn(root, run, 1, "claude", REPO_ROOT, "do", "implement-T1", [])
                found = delegations.rows(store.db, run_id)
            finally:
                store.close()
        self.assertEqual([(r["phase"], r["target"], r["outcome"]) for r in found],
                         [("implement", "developer", "answered")])


if __name__ == "__main__":
    unittest.main()
