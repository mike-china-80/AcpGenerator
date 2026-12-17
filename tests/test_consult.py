"""Offline coverage of the consultation (`R-OG-59.1` to `R-OG-59.4`).

A stub agent and a stub renderer stand in for the model and the browser: nothing here reaches
a model, a network or an account. What the stub received is compared with what was listed.
"""

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration import bridge, consult
from orchestration.state import Store, WorkflowError

AUTHORITY = "127.0.0.1:50999"
ANSWER = "Here is what I found:\n1. The footer hides the version.\n2. The sort is silent.\n3. Rename the tab."


class StubAgent:
    """Records what it receives; answers with three findings, optionally asking for a command."""

    received = []

    def __init__(self, asks_command=False, answer=ANSWER):
        self.client = None
        self.asks_command = asks_command
        self.answer = answer
        self.last_message = ""
        self.model_served = "stub-served"

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def start_or_resume(self, _session, write=False):
        self.write = write
        return "s"

    def run(self, _session, text, stopped=None, record_turn=None):
        StubAgent.received.append({"blocks": list(self.prompt_blocks), "text": text,
                                   "write": self.write})
        self.last_message = self.answer
        return "passed", "ok"


def stub_renderer(_authority, path, width=1024):
    return b"\x89PNG stub " + path.encode("ascii")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "store"
        self.root.mkdir()
        self.workspace = Path(self.tmp.name) / "repo"
        (self.workspace / "spec").mkdir(parents=True)
        (self.workspace / "spec" / "a.md").write_text("# Spec A\nbody\n", encoding="utf-8")
        StubAgent.received = []
        self.request = {"agent": "agy", "model": "", "question": "What is unclear?",
                        "pages": ["Launch"], "files": ["spec/a.md"]}

    def store(self):
        return Store(self.root)

    def send(self, request=None, **extra):
        request = dict(request or self.request, **extra)
        listed = consult.plan(self.workspace, request)
        store = self.store()
        try:
            return consult.create(store.db, self.workspace, dict(request, digest=listed["digest"]))
        finally:
            store.close()

    def run_one(self, consult_id, **kwargs):
        store = self.store()
        try:
            return consult.execute(store.db, self.workspace, consult_id, AUTHORITY,
                                   make_agent=lambda *a, **k: StubAgent(**kwargs),
                                   renderer=stub_renderer)
        finally:
            store.close()


class PlanTests(Base):
    def test_the_plan_sends_and_writes_nothing(self):
        """R-OG-59.1: listing is free of effect."""

        before = sorted(p.name for p in self.root.rglob("*"))
        listed = consult.plan(self.workspace, self.request)
        self.assertEqual([i["name"] for i in listed["items"]], ["Launch", "spec/a.md"])
        self.assertIn("leaves this machine", listed["summary"])
        self.assertEqual(StubAgent.received, [])
        self.assertEqual(sorted(p.name for p in self.root.rglob("*")), before)

    def test_a_digest_that_is_not_the_listed_one_is_refused(self):
        store = self.store()
        try:
            with self.assertRaises(WorkflowError):
                consult.create(store.db, self.workspace, dict(self.request, digest="0" * 64))
            self.assertEqual(consult.list_consultations(store.db), [])
        finally:
            store.close()

    def test_a_changed_question_changes_the_digest(self):
        one = consult.plan(self.workspace, self.request)["digest"]
        two = consult.plan(self.workspace, dict(self.request, question="Another?"))["digest"]
        self.assertNotEqual(one, two)

    def test_a_page_image_needs_an_agent_that_takes_images(self):
        with self.assertRaises(WorkflowError):
            consult.plan(self.workspace, dict(self.request, agent="vibe"))

    def test_a_path_outside_the_checkout_or_secret_like_is_refused(self):
        for name in ("../outside.md", "/etc/passwd", ".env"):
            with self.assertRaises(WorkflowError):
                consult.plan(self.workspace, dict(self.request, files=[name], pages=[]))


class RunTests(Base):
    def test_what_the_stub_received_is_what_was_listed(self):
        """R-OG-59.1: the list read back from the prompt equals the confirmed list."""

        listed = consult.plan(self.workspace, self.request)
        consult_id = self.send()
        self.assertEqual(self.run_one(consult_id), "answered")
        got = StubAgent.received[0]
        captions = [b["text"] for b in got["blocks"] if b["type"] == "text"]
        self.assertEqual(captions, ["Page: Launch (/launch)"])
        self.assertEqual(sum(b["type"] == "image" for b in got["blocks"]), 1)
        self.assertIn("File: spec/a.md", got["text"])
        self.assertIn("Question: What is unclear?", got["text"])
        self.assertEqual(len(listed["items"]), 2)
        self.assertFalse(got["write"], "a consultation is read-only")

    def test_the_answer_and_its_three_findings_are_stored(self):
        consult_id = self.send()
        self.run_one(consult_id)
        store = self.store()
        try:
            found = consult.get(store.db, consult_id)
        finally:
            store.close()
        self.assertEqual(found["status"], "answered")
        self.assertEqual(found["served_model"], "stub-served")
        self.assertEqual([f["text"] for f in found["findings"]],
                         ["The footer hides the version.", "The sort is silent.", "Rename the tab."])

    def test_a_command_request_is_refused_and_recorded_and_the_consultation_ends(self):
        """R-OG-59.2: no command runs unless the operator allowed it; the consultation still ends."""

        log = []
        agent = StubAgent()
        agent.client = mock.Mock()
        handler = consult.permission_handler(agent, False, log)
        handler({"id": 7, "method": "session/request_permission", "params": {
            "toolCall": {"title": "run", "rawInput": {"command": "rm -rf build"}},
            "options": [{"optionId": "yes", "kind": "allow_once"},
                        {"optionId": "no", "kind": "reject_once"}]}})
        sent = agent.client.transport.send.call_args[0][0]
        self.assertEqual(sent["result"]["outcome"]["optionId"], "no")
        self.assertEqual(log, [{"command": "run rm -rf build", "allowed": False}])
        consult_id = self.send()
        self.assertEqual(self.run_one(consult_id), "answered")

    def test_a_failure_is_stored_and_the_consultation_ends(self):
        consult_id = self.send()
        store = self.store()
        try:
            def boom(*_a, **_k):
                raise WorkflowError("agy usage_limit: out of allowance")
            self.assertEqual(consult.execute(store.db, self.workspace, consult_id, AUTHORITY,
                                             make_agent=boom, renderer=stub_renderer), "failed")
            found = consult.get(store.db, consult_id)
        finally:
            store.close()
        self.assertEqual(found["status"], "failed")
        self.assertIn("usage_limit", found["error"])

    def test_a_secret_in_the_answer_is_masked(self):
        consult_id = self.send()
        self.run_one(consult_id, answer="1. key sk-ant-api03-" + "A" * 40 + " leaked")
        store = self.store()
        try:
            found = consult.get(store.db, consult_id)
        finally:
            store.close()
        self.assertNotIn("A" * 20, found["answer"])


class FindingTests(Base):
    def test_two_kept_findings_of_three_reach_the_launched_specification_with_their_sources(self):
        """R-OG-59.3 and R-OG-59.4."""

        consult_id = self.send()
        self.run_one(consult_id)
        store = self.store()
        try:
            consult.set_finding(store.db, consult_id, 1, state="kept")
            consult.set_finding(store.db, consult_id, 2, state="dropped")
            consult.set_finding(store.db, consult_id, 3, state="kept", text="Rename the Launch tab.")
            pending = consult.pending_findings(store.db)
        finally:
            store.close()
        self.assertEqual([p["ref"] for p in pending],
                         [consult.finding_ref(consult_id, 1), consult.finding_ref(consult_id, 3)])
        text = bridge.bugfix_text("stamp", [], pending)
        self.assertEqual(text.count("## Finding"), 2)
        self.assertIn("Rename the Launch tab.", text)
        self.assertNotIn("The sort is silent.", text)
        self.assertEqual(text.count("- Source: consultation " + consult_id), 2)

    def test_a_launched_finding_is_not_listed_again(self):
        consult_id = self.send()
        self.run_one(consult_id)
        store = self.store()
        try:
            consult.set_finding(store.db, consult_id, 1, state="kept")
            refs = [p["ref"] for p in consult.pending_findings(store.db)]
        finally:
            store.close()
        bridge.bugfix_record(self.root, "run-x", refs)
        store = self.store()
        try:
            self.assertEqual(consult.pending_findings(store.db), [])
        finally:
            store.close()

    def test_an_older_store_without_the_tables_opens_and_lists_nothing(self):
        import sqlite3
        db = sqlite3.connect(":memory:")
        db.row_factory = sqlite3.Row
        self.assertEqual(consult.list_consultations(db), [])
        self.assertEqual(consult.pending_findings(db), [])
        self.assertIsNone(consult.get(db, "x"))
        consult.ensure_schema(db)
        consult.ensure_schema(db)
        self.assertEqual(consult.list_consultations(db), [])
        db.close()


class BridgeTests(Base):
    def test_plan_needs_no_confirmation_and_send_does(self):
        listed = bridge.consult_action(self.root, dict(self.request, verb="plan"), self.workspace)
        self.assertEqual(listed["code"], bridge.OK)
        spawned = []
        refused = bridge.consult_action(
            self.root, dict(self.request, verb="send", digest="bad", authority=AUTHORITY),
            self.workspace, spawn=lambda *a, **k: spawned.append(a))
        self.assertEqual(refused["code"], bridge.BAD_REQUEST)
        self.assertEqual(spawned, [], "a refused send starts no child")

    def test_a_send_with_the_listed_digest_starts_one_child_that_carries_no_prompt(self):
        listed = bridge.consult_action(self.root, dict(self.request, verb="plan"), self.workspace)
        spawned = []

        class Child:
            def wait(self):
                return 0

        def spawn(command, **kwargs):
            spawned.append(command)
            return Child()

        sent = bridge.consult_action(
            self.root, dict(self.request, verb="send", digest=listed["plan"]["digest"],
                            authority=AUTHORITY), self.workspace, spawn=spawn)
        self.assertEqual(sent["code"], bridge.OK)
        self.assertEqual(len(spawned), 1)
        self.assertIn("consult-run", spawned[0])
        self.assertNotIn("What is unclear?", " ".join(spawned[0]))

    def test_an_authority_that_is_not_a_loopback_address_is_refused(self):
        listed = bridge.consult_action(self.root, dict(self.request, verb="plan"), self.workspace)
        refused = bridge.consult_action(
            self.root, dict(self.request, verb="send", digest=listed["plan"]["digest"],
                            authority="example.com:80"), self.workspace, spawn=lambda *a, **k: None)
        self.assertEqual(refused["code"], bridge.BAD_REQUEST)


class PlantTests(Base):
    def test_a_send_without_any_digest_is_refused(self):
        """The refusal is what keeps the confirmed list and the sent list the same."""

        store = self.store()
        try:
            with self.assertRaises(WorkflowError):
                consult.create(store.db, self.workspace, dict(self.request, digest=None))
        finally:
            store.close()


class ServedPageTests(unittest.TestCase):
    """The two pages and the questions list, served from a seeded console."""

    @classmethod
    def setUpClass(cls):
        from support import web_fixtures
        cls.fixtures = web_fixtures
        cls.running = web_fixtures.RunningServer(runs=1, running=True, questions=True)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_form_lists_before_it_sends_and_send_starts_hidden(self):
        _status, _headers, body = self.running.get("/consult")
        self.assertIn('id="consult-plan"', body)
        self.assertRegex(body, r'id="consult-send"[^>]*hidden')
        self.assertIn("Nothing is sent until you have read", body)
        # `R-OG-58.6`: the header's nav stays `Map`-only; Consult's `aria-current="page"`
        # (`R-OG-72.2`) is legitimate in the footer, never in the header.
        header = re.search(r"<header class=\"topbar\">.*?</header>", body, re.S).group(0)
        self.assertNotIn("Consult", header, "no navigation link in the header (R-OG-58.6)")

    def test_the_agent_picker_is_wired_into_the_shared_catalogue_handler(self):
        """`R-OG-67.2`/`R-OG-72.1`: Consult's picker goes through the same

        `select[data-catalogue]` change handler as Launch's pickers, so choosing an
        agent reloads its catalogue and fills its model field with its provider's
        default the same way on all three surfaces.
        """

        _status, _headers, body = self.running.get("/consult")
        self.assertIn('<select id="consult-agent" data-catalogue="consult">', body)
        self.assertIn('data-catalogue-model="consult"', body)
        self.assertIn('list="models-consult"', body)
        self.assertIn('<datalist id="models-consult">', body)

    def test_the_answer_is_shown_as_text_and_never_as_markup(self):
        store = Store(self.running.root)
        try:
            with store.db:
                store.db.execute("BEGIN IMMEDIATE")
                store.db.execute("UPDATE consultations SET answer = ? WHERE id = ?",
                                 ("<script>alert(1)</script> [x](javascript:alert(1))",
                                  self.fixtures.CONSULTATION_ID))
        finally:
            store.close()
        _status, _headers, body = self.running.get("/consult/" + self.fixtures.CONSULTATION_ID)
        self.assertNotIn("<script>alert", body)
        self.assertIn("&lt;script&gt;alert(1)", body)

    def test_an_unknown_consultation_is_not_found(self):
        status, _headers, _body = self.running.get("/consult/nothing")
        self.assertEqual(status, 404)

    def test_the_launch_page_links_to_the_consultation(self):
        _status, _headers, body = self.running.get("/launch")
        self.assertIn('id="consult-link" href="/consult"', body)

    def test_a_kept_finding_is_listed_with_its_source_on_the_questions_page(self):
        store = Store(self.running.root)
        try:
            consult.set_finding(store.db, self.fixtures.CONSULTATION_ID, 1, state="kept")
        finally:
            store.close()
        _status, _headers, body = self.running.get("/questions")
        self.assertIn(f'data-pending-ref="consult:{self.fixtures.CONSULTATION_ID}/1"', body)
        self.assertIn("consultation " + self.fixtures.CONSULTATION_ID, body)


if __name__ == "__main__":
    unittest.main()
