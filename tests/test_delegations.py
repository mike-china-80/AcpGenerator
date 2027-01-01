"""Who really delegated to whom in a run (`R-OG-64.1` to `R-OG-64.4`), offline.

Streams here are synthetic Claude stream-json records; no agent runs and no model is reached.
"""

import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: E402,F401
from support import web_fixtures as fixtures  # noqa: E402
from orchestration import delegations, flowmap  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server  # noqa: E402

ROLES = flowmap.profile_ids(REPO_ROOT)
SECRET = "SECRET-PROMPT-TEXT-DO-NOT-STORE"


def call(ident, prompt, name="Agent", parent=None, description="work"):
    record = {"type": "assistant", "message": {"content": [{
        "type": "tool_use", "id": ident, "name": name,
        "input": {"description": description, "prompt": prompt, "subagent_type": "general-purpose"}}]}}
    if parent:
        record["parent_tool_use_id"] = parent
    return record


def result(ident, error=False, text="done"):
    return {"type": "user", "message": {"content": [{
        "type": "tool_result", "tool_use_id": ident, "is_error": error, "content": text}]}}


def stream():
    """Two delegations (one answered, one failed) and a third that never answers."""

    return [
        call("t1", f"Read agents/developer.md first. {SECRET}"),
        result("t1", text=f"report {SECRET}"),
        call("t2", "Read agents/tester.md.", name="Task"),
        result("t2", error=True),
        call("t3", "no role named here at all"),
    ]


class TrackerTests(unittest.TestCase):
    def run_tracker(self, messages):
        out = []
        tracker = delegations.Tracker(ROLES, lambda *item: out.append(item))
        for message in messages:
            tracker.feed(message)
        tracker.finish()
        return out

    def test_a_record_whose_message_is_plain_text_is_ignored(self):
        """A `system` record can carry `message` as a string: the step must not crash."""

        out = []
        tracker = delegations.Tracker(ROLES, lambda *item: out.append(item))
        tracker.feed({"type": "system", "message": "Retrying after an error"})
        tracker.feed({"type": "user", "message": "plain text"})
        tracker.finish()
        self.assertEqual(out, [])

    def test_a_stub_stream_of_delegations_gives_one_record_each_and_none_of_their_text(self):
        """R-OG-64.1, R-OG-82.1: a role attribution and a helper with its type."""

        out = self.run_tracker(stream())
        self.assertEqual([(d, t, o) for d, t, _s, o, _st in out],
                         [("team_lead", "developer", "answered"), ("team_lead", "tester", "failed"),
                          ("team_lead", "helper", "never answered")])
        # The third call names no role and carries subagent_type "general-purpose".
        self.assertEqual(out[2][4], "general-purpose")
        self.assertNotIn(SECRET, json.dumps(out))

    def test_a_subagent_delegation_is_attributed_to_the_role_its_parent_went_to(self):
        out = self.run_tracker([call("p", "agents/architect.md"),
                                call("c", "agents/itso.md", parent="p"),
                                result("c"), result("p")])
        self.assertEqual({(d, t) for d, t, _s, _o, _st in out},
                         {("team_lead", "architect"), ("architect", "itso")})

    def test_other_tools_are_not_delegations(self):
        out = self.run_tracker([call("x", "agents/tester.md", name="Bash"), result("x")])
        self.assertEqual(out, [])

    def test_the_role_is_found_from_the_description_when_the_prompt_names_none(self):
        self.assertEqual(delegations.identify({"description": "tester review"}, ROLES), ("tester", None))
        self.assertEqual(delegations.identify({"subagent_type": "itso"}, ROLES), ("itso", None))
        # No role named: a helper, with the subagent type kept (`R-OG-82.1`).
        self.assertEqual(delegations.identify({"prompt": "agents/nobody.md"}, ROLES), ("helper", None))
        self.assertEqual(delegations.identify("not a dict", ROLES), ("helper", None))
        # A generic subagent type that is not a role is kept as the helper's type.
        self.assertEqual(
            delegations.identify({"subagent_type": "general-purpose", "prompt": "explore"}, ROLES),
            ("helper", "general-purpose"))
        # Role attribution wins over the subagent type (`R-OG-82.3`).
        self.assertEqual(
            delegations.identify({"subagent_type": "general-purpose", "prompt": "agents/tester.md"}, ROLES),
            ("tester", None))

    def test_three_subagent_types_are_labelled_as_helpers(self):
        """R-OG-82.1: general-purpose, Explore and claude each read `helper (<type>)`."""

        for subagent_type in ("general-purpose", "Explore", "claude"):
            with self.subTest(subagent_type=subagent_type):
                target, st = delegations.identify(
                    {"subagent_type": subagent_type, "prompt": "do something"}, ROLES)
                self.assertEqual(target, "helper")
                self.assertEqual(st, subagent_type)
                self.assertEqual(
                    delegations._display_target(target, st), f"helper ({subagent_type})")

    def test_an_old_record_reads_helper_type_not_recorded(self):
        """R-OG-82.2: a legacy `unidentified` record and a helper with no type."""

        self.assertEqual(
            delegations._display_target("unidentified", None), "helper, type not recorded")
        self.assertEqual(
            delegations._display_target("helper", None), "helper, type not recorded")

    def test_a_helper_with_no_type_in_the_stream_reads_type_not_recorded(self):
        """R-OG-82.2: a tool call with no subagent_type and no role reads the legacy label."""

        out = []
        tracker = delegations.Tracker(ROLES, lambda *item: out.append(item))
        tracker.feed({"type": "assistant", "message": {"content": [{
            "type": "tool_use", "id": "h1", "name": "Agent",
            "input": {"prompt": "explore the codebase"}}]}})
        tracker.feed({"type": "user", "message": {"content": [{
            "type": "tool_result", "tool_use_id": "h1"}]}})
        tracker.finish()
        self.assertEqual(len(out), 1)
        delegator, target, _started, outcome, subagent_type = out[0]
        self.assertEqual(target, "helper")
        self.assertIsNone(subagent_type)
        self.assertEqual(
            delegations._display_target(target, subagent_type), "helper, type not recorded")

    def test_an_out_of_bounds_subagent_type_is_not_kept(self):
        """R-3: the recorded type is bounded - no prompt text, markup or path reaches it."""

        self.assertEqual(
            delegations.identify({"subagent_type": "general-purpose<br>", "prompt": "x"}, ROLES),
            ("helper", None))
        self.assertEqual(
            delegations.identify({"subagent_type": "A" * 65, "prompt": "x"}, ROLES),
            ("helper", None))
        self.assertEqual(
            delegations.identify({"subagent_type": " C:\\temp ", "prompt": "x"}, ROLES),
            ("helper", None))
        # A well-formed type survives, whitespace around it ignored.
        self.assertEqual(
            delegations.identify({"subagent_type": " Explore ", "prompt": "x"}, ROLES),
            ("helper", "Explore"))


class TranscriptTests(unittest.TestCase):
    """D-6 / R-OG-82.2: a run read back from its transcripts reads `helper, type not recorded`."""

    def test_a_transcript_helper_reads_type_not_recorded_and_roles_survive(self):
        records = [
            dict(call("t1", "Read agents/tester.md."), dir="in", ts="2026-12-01T10:00:00+00:00"),
            dict(result("t1"), dir="in", ts="2026-12-01T10:01:00+00:00"),
            # The old tool call carried a subagent_type; D-6 says it is not recorded.
            dict(call("t2", "no role named here at all"), dir="in", ts="2026-12-01T10:02:00+00:00"),
            dict(result("t2"), dir="in", ts="2026-12-01T10:03:00+00:00"),
        ]
        rows, found = delegations.from_transcripts(
            "unused", "r1", ROLES,
            read=lambda path: records,
            listing=lambda run_id: [("plan", "1.jsonl")])
        self.assertTrue(found)
        self.assertEqual([row["target"] for row in rows], ["tester", "helper"])
        self.assertEqual([row["display"] for row in rows],
                         ["tester", "helper, type not recorded"])
        self.assertEqual([row["subagent_type"] for row in rows], [None, None])
        self.assertTrue(all(row["source"] == "transcript" for row in rows))

    def test_a_record_write_keeps_no_out_of_bounds_type(self):
        directory = Path(tempfile.mkdtemp())
        store = Store(directory)
        try:
            delegations.record(store.db, "r1", "plan", "team_lead", "helper", "t", "answered",
                               subagent_type="general-purpose<script>")
            rows = delegations.rows(store.db, "r1")
            self.assertIsNone(rows[0]["subagent_type"])
            self.assertEqual(rows[0]["display"], "helper, type not recorded")
        finally:
            store.close()


DELEGATING_PROGRAM = r"""
import json, sys
sys.stdin.read()
def emit(o):
    print(json.dumps(o), flush=True)
emit({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "a", "name": "Agent",
      "input": {"prompt": "Read agents/tester.md", "description": "x"}}]}})
emit({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "a", "content": "ok"}]}})
emit({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "b", "name": "Agent",
      "input": {"prompt": "Read agents/itso.md", "description": "y"}}]}})
text = 'done\nOUTCOME: {"ok": true, "summary": "stub passed"}'
emit({"type": "result", "subtype": "success", "is_error": False, "result": text})
"""


class BackendHookTests(unittest.TestCase):
    def test_the_claude_stream_feeds_the_tracker_while_the_step_runs(self):
        """R-OG-64.1: two delegations in the agent's stream give two records, the second never answered."""

        import tempfile as _t
        from orchestration.backends import Claude

        out = []
        tracker = delegations.Tracker(ROLES, lambda *item: out.append(item))
        agent = Claude(_t.gettempdir(), command=[sys.executable, "-c", DELEGATING_PROGRAM])
        agent.on_message = tracker.feed
        with agent:
            session = agent.start_or_resume(None, write=False)
            status, _result = agent.run(session, "go", stopped=lambda: False, record_turn=lambda t: None)
        tracker.finish()
        self.assertEqual(status, "passed")
        self.assertEqual([(t, o) for _d, t, _s, o, _st in out],
                         [("tester", "answered"), ("itso", "never answered")])


class StoreTests(unittest.TestCase):
    def test_records_hold_no_text_and_an_older_store_opens(self):
        directory = Path(tempfile.mkdtemp())
        store = Store(directory)
        try:
            self.assertEqual(delegations.rows(store.db, "r1"), [], "an older store has no table")
            tracker = delegations.step_tracker(store.db, "r1", "plan-review", ROLES)
            for message in stream():
                tracker.feed(message)
            tracker.finish()
            rows = delegations.rows(store.db, "r1")
            self.assertEqual(len(rows), 3)
            columns = [c[1] for c in store.db.execute("PRAGMA table_info(delegations)")]
            self.assertEqual(columns, ["id", "run_id", "phase", "delegator", "target", "started",
                                       "outcome", "source", "subagent_type", "ended"])
            self.assertNotIn(SECRET, json.dumps(rows))
            # The third record is a helper with its subagent type kept (`R-OG-82.1`).
            self.assertEqual(rows[2]["target"], "helper")
            self.assertEqual(rows[2]["subagent_type"], "general-purpose")
            self.assertEqual(rows[2]["display"], "helper (general-purpose)")
            # A role attribution has no subagent type and displays as the role.
            self.assertEqual(rows[0]["target"], "developer")
            self.assertIsNone(rows[0]["subagent_type"])
            self.assertEqual(rows[0]["display"], "developer")
            with self.assertRaises(Exception):
                delegations.record(store.db, "r1", "plan", "team_lead", "tester", "t", "silent")
        finally:
            store.close()

    def test_a_write_that_fails_never_fails_the_step(self):
        class Broken:
            def execute(self, *a, **k):
                raise sqlite3.OperationalError("locked")

            def __enter__(self):
                raise sqlite3.OperationalError("locked")

            def __exit__(self, *a):
                return False

        tracker = delegations.step_tracker(Broken(), "r1", "plan", ROLES)
        tracker.feed(call("t", "agents/tester.md"))
        tracker.finish()  # no exception

    def test_an_older_store_gains_the_subagent_type_column(self):
        """R-OG-82.1: the additive migration; an old row reads `helper, type not recorded`."""

        directory = Path(tempfile.mkdtemp())
        db = sqlite3.connect(directory / "old.sqlite3")
        try:
            # A store from before this release: the table without subagent_type.
            db.execute(
                "CREATE TABLE delegations ("
                " id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL, phase TEXT NOT NULL,"
                " delegator TEXT NOT NULL, target TEXT NOT NULL, started TEXT NOT NULL,"
                " outcome TEXT NOT NULL CHECK (outcome IN ('answered', 'failed', 'never answered')),"
                " source TEXT NOT NULL DEFAULT 'recorded' CHECK (source IN ('recorded', 'transcript')))")
            db.execute(
                "INSERT INTO delegations (run_id, phase, delegator, target, started, outcome, source)"
                " VALUES ('r1', 'plan', 'team_lead', 'unidentified', 't', 'answered', 'recorded')")
            db.commit()
            # A read on the old store works without the column and derives the label.
            rows = delegations.rows(db, "r1")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["display"], "helper, type not recorded")
            self.assertNotIn("subagent_type", rows[0])
            # The first write migrates additively (`ensure_schema` -> ALTER TABLE).
            delegations.record(db, "r1", "plan", "team_lead", "helper", "t2", "answered",
                               subagent_type="Explore")
            columns = [c[1] for c in db.execute("PRAGMA table_info(delegations)")]
            self.assertIn("subagent_type", columns)
            # After the migration both the old row and the new one read correctly.
            rows = delegations.rows(db, "r1")
            self.assertEqual(rows[0]["display"], "helper, type not recorded")
            self.assertEqual(rows[1]["display"], "helper (Explore)")
        finally:
            db.close()


class OverlayTests(unittest.TestCase):
    def setUp(self):
        self.flow = flowmap.load(REPO_ROOT)

    def test_one_link_of_each_kind_shows_the_three(self):
        """R-OG-64.2: declared and used, declared and not used, used and not declared."""

        records = [
            {"phase": "implement", "delegator": "team_lead", "target": "developer"},   # declared, used
            {"phase": "validate", "delegator": "developer", "target": "itso"},         # not declared
        ]
        shown, classes, counts, _reasons = server.overlay_flow(self.flow, records)
        used = [n for n, c in classes.items() if c == "used"]
        undeclared = [n for n, c in classes.items() if c == "undeclared"]
        unused = [n for n, c in classes.items() if c == "unused"]
        self.assertEqual(len(used), 1)
        self.assertEqual(len(undeclared), 1)
        self.assertEqual(len(unused), len(self.flow["rows"]) - 1)
        svg = server.map_svg(shown, None, classes)
        self.assertIn('class="ring"', svg)
        self.assertIn('class="box"', svg)
        import re
        self.assertEqual(len(re.findall(r'<g class="link [^"]* unused"', svg)), len(unused))
        listing = server.map_list(shown, classes, server.OVERLAY_WORDS)
        for word in (server.OVERLAY_WORDS[name] for name in ("used", "unused", "undeclared")):
            self.assertIn(word, listing)

    def test_a_plant_that_draws_a_link_no_record_and_no_declaration_holds_reddens(self):
        """R-OG-64.4: every drawn link is declared or recorded."""

        records = [{"phase": "implement", "delegator": "team_lead", "target": "developer"}]
        shown, classes, _counts, _reasons = server.overlay_flow(self.flow, records)
        declared = {(r["phase"], r["from"], r["to"]) for r in self.flow["rows"]}
        recorded = {(r["phase"], r["delegator"], r["target"]) for r in records}
        self.assertEqual(self.drawn_without_basis(shown, classes, declared, recorded), [])
        planted = dict(shown, rows=shown["rows"] + [
            {"n": len(shown["rows"]) + 1, "phase": "plan", "from": "tester", "to": "itso",
             "kind": "assigns", "source": "planted"}])
        planted_classes = dict(classes)
        planted_classes[len(shown["rows"]) + 1] = "used"
        self.assertNotEqual(
            self.drawn_without_basis(planted, planted_classes, declared, recorded), [],
            "a link that is neither declared nor recorded is caught")

    @staticmethod
    def drawn_without_basis(flow, classes, declared, recorded):
        bad = []
        for row in flow["rows"]:
            key = (row["phase"], row["from"], row["to"])
            klass = classes.get(row["n"])
            if klass in ("used", "undeclared") and key not in recorded:
                bad.append(key)
            if klass in ("used", "unused") and key not in declared:
                bad.append(key)
        return bad


class ServedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=4, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]
        cls.other = cls.running.run_ids[1]
        cls.recorded = cls.running.run_ids[2]
        cls.codex = cls.running.run_ids[3]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_with_no_run_the_map_says_it_is_the_declared_flow(self):
        _s, _h, body = self.running.get("/map")
        self.assertIn("this map is the declared flow and nothing more", body)
        self.assertNotIn("ring", body.replace("string", ""))

    def test_the_three_cases_show_three_different_sentences(self):
        """R-OG-64.3: recorded/transcript, reported none, and nothing left to read."""

        sentences = {}
        # (a) nothing recorded, no transcript for this run.
        _s, _h, body = self.running.get(f"/map?run={self.run_id}")
        sentences["none"] = self.sentence(body)
        # (b) the transcript exists and holds no delegation.
        for step in ("plan",):
            path = self.running.root / "transcripts" / self.run_id / step
            path.mkdir(parents=True, exist_ok=True)
            (path / "1.jsonl").write_text(json.dumps(
                {"dir": "in", "type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}}) + "\n",
                encoding="utf-8")
        _s, _h, body = self.running.get(f"/map?run={self.run_id}")
        sentences["empty"] = self.sentence(body)
        # (c) a transcript holding delegations, read back and marked as such.
        path = self.running.root / "transcripts" / self.other / "plan-review"
        path.mkdir(parents=True, exist_ok=True)
        lines = [dict(r, dir="in", ts="2026-12-01T10:00:00+00:00") for r in stream()[:2]]
        (path / "1.jsonl").write_text("\n".join(json.dumps(r) for r in lines) + "\n", encoding="utf-8")
        _s, _h, body = self.running.get(f"/map?run={self.other}")
        sentences["transcript"] = self.sentence(body)
        self.assertEqual(len(set(sentences.values())), 3, sentences)
        self.assertIn("Read from the transcript", sentences["transcript"])
        # v2.9.12 (R-OG-100): a reporting kind never gets case 5 - it gets the none-reported sentence.
        self.assertIn("reported no delegation", sentences["empty"], "the seeded runs are vibe runs")
        self.assertNotIn("does not report delegations", sentences["empty"])
        self.assertIn("cannot say who was consulted", sentences["none"])
        self.assertIn('data-source="transcript"', body)
        self.assertIn("declared and used", body)

    def test_a_codex_run_with_an_empty_transcript_keeps_the_no_report_kind_sentence(self):
        """R-OG-77.2 case 5 / R-OG-100.1: only a kind outside `REPORTING_KINDS` gets it."""

        path = self.running.root / "transcripts" / self.codex / "plan"
        path.mkdir(parents=True, exist_ok=True)
        (path / "1.jsonl").write_text(json.dumps(
            {"dir": "in", "type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}}) + "\n",
            encoding="utf-8")
        _s, _h, body = self.running.get(f"/map?run={self.codex}")
        sentence = self.sentence(body)
        self.assertIn("does not report delegations", sentence)
        self.assertIn("codex", sentence)
        self.assertNotIn("reported no delegation", sentence)
        self.assertIn('data-source="transcript"', body)

    def test_a_recorded_run_shows_the_records_and_the_outcomes(self):
        store = Store(self.running.root)
        try:
            delegations.record(store.db, self.recorded, "implement", "team_lead", "developer",
                               "2026-12-16T10:00:00+00:00", "answered")
            delegations.record(store.db, self.recorded, "implement", "team_lead", "wizard",
                               "2026-12-16T10:01:00+00:00", "never answered")
        finally:
            store.close()
        _s, _h, body = self.running.get(f"/map?run={self.recorded}")
        self.assertIn("Recorded while this run ran: 2 delegations.", body)
        self.assertIn("1 answered, 1 never answered", body)
        self.assertIn("declared and used", body)
        self.assertIn("used, not declared", body)

    @staticmethod
    def sentence(body):
        import re
        return re.search(r'<p id="run-sentence"[^>]*>(.*?)</p>', body, re.S).group(1)


if __name__ == "__main__":
    unittest.main()
