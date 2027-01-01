"""A vibe run's delegations are recorded live and read back (`R-OG-64.6`, `R-OG-64.8`, `R-OG-100`), offline.

Vibe reports delegations through ACP `session/update` `tool_call`/`tool_call_update`
notifications of the `task` tool, plus `session/request_permission` for the calls whose
permission was asked. Streams here are synthetic: a stub ACP session speaks the few requests
the console's own client makes, and the transcript fixtures are ACP-shaped jsonl lines. No agent
runs against a model and no prompt, `rawInput` or result text is ever stored (`R-OG-100.4`).
"""

import json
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
from orchestration import __main__ as console  # noqa: E402
from orchestration import delegations, flowmap  # noqa: E402
from orchestration.state import Store  # noqa: E402

ROLES = flowmap.profile_ids(REPO_ROOT)
SECRET = "SECRET-PROMPT-TEXT-DO-NOT-STORE"

#: The `(target, outcome)` sequence the live stub session and the matching transcript must both yield.
EXPECTED_LIVE = [("developer", "answered"), ("tester", "failed"), ("itso", "never answered")]


def acp_tool_call(tool_call_id, raw_input=None, kind="task", status="pending"):
    """One ACP `session/update` `tool_call` notification for the `task` tool."""

    return {"jsonrpc": "2.0", "method": "session/update",
            "params": {"sessionId": "s", "update": {
                "sessionUpdate": "tool_call", "toolCallId": tool_call_id, "kind": kind,
                "status": status, "rawInput": raw_input or {}}}}


def acp_spawn(tool_call_id, name, task="Report as instructed."):
    """The call vibe really sends for a delegation: `agents.spawn`, `think`, a generic agent."""

    message = acp_tool_call(tool_call_id, {"task": task, "agent": "generic"}, kind="think")
    message["params"]["update"].update(
        title=f"Starting {name}",
        _meta={"tool_name": "agents.spawn", "effect_kind": "subagent", "agent": "generic"})
    return message


class VibeSpawnTests(unittest.TestCase):
    def targets(self, *messages):
        seen = []
        tracker = delegations.Tracker(ROLES, lambda *record: seen.append((record[1], record[3])))
        for message in messages:
            tracker.feed(message)
        tracker.finish()
        return seen

    def test_the_spawn_title_names_the_role(self):
        for name, role in (("tester", "tester"), ("review-team-lead", "team_lead"),
                           ("ux_analyst_w1", "ux_analyst"), ("spec-specialist", "spec_specialist")):
            with self.subTest(name=name):
                self.assertEqual(
                    [(role, "answered")],
                    self.targets(acp_spawn("a", name), acp_tool_update("a", "completed")))

    def test_the_task_names_the_role_when_the_title_does_not(self):
        call = acp_spawn("a", "carriers", task="Read agents/itso.md first. " + SECRET)
        self.assertEqual([("itso", "never answered")], self.targets(call))

    def test_an_unnamed_spawn_is_a_helper(self):
        self.assertEqual([("helper", "never answered")], self.targets(acp_spawn("a", "spec_gate")))


def acp_tool_update(tool_call_id, status):
    """One ACP `tool_call_update`: `completed` maps to answered, `failed` to failed."""

    return {"jsonrpc": "2.0", "method": "session/update",
            "params": {"sessionId": "s", "update": {
                "sessionUpdate": "tool_call_update", "toolCallId": tool_call_id, "status": status}}}


def acp_permission_request(tool_call_id, raw_input=None, request_id=90):
    """One ACP `session/request_permission` carrying the call's `toolCallId` (fallback start)."""

    return {"jsonrpc": "2.0", "id": request_id, "method": "session/request_permission",
            "params": {"sessionId": "s", "toolCallId": tool_call_id,
                       "toolCall": {"toolCallId": tool_call_id, "kind": "task",
                                    "rawInput": raw_input or {}},
                       "options": [{"optionId": "allow", "kind": "allow"},
                                   {"optionId": "reject", "kind": "reject"}]}}


def acp_permission_result(request_id=90, outcome="cancelled", option_id=None):
    """The client's answer to a permission request; `cancelled`/a reject option is a refusal."""

    decision = {"outcome": outcome}
    if option_id:
        decision["optionId"] = option_id
    return {"jsonrpc": "2.0", "id": request_id, "result": {"outcome": decision}}


def acp_transcript_lines():
    """ACP-shaped jsonl lines as the transcript writer captured them (`dir` merged in).

    Mixes the three delegations of the live scenario, a refused permission, a non-role agent and
    corrupt lines (`R-OG-100.6`).
    """

    base = {"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": "s"}}

    def wrapped(update, seq, ts):
        record = dict(base)
        record["params"] = {"sessionId": "s", "update": update}
        return {"ts": ts, "seq": seq, "dir": "in", **record}

    return [
        "a torn line the writer could not parse",
        {"ts": "2026-12-01T10:00:00+00:00", "seq": 1, "dir": "in", "payload": "{not json"},
        wrapped({"sessionUpdate": "tool_call", "toolCallId": "tc1", "kind": "task",
                 "status": "pending",
                 "rawInput": {"agent": "developer", "prompt": f"Read agents/developer.md. {SECRET}"}},
                2, "2026-12-01T10:00:01+00:00"),
        wrapped({"sessionUpdate": "tool_call_update", "toolCallId": "tc1", "status": "completed"},
                3, "2026-12-01T10:00:02+00:00"),
        wrapped({"sessionUpdate": "tool_call", "toolCallId": "tc2", "kind": "task",
                 "status": "pending", "rawInput": {"agent": "tester", "prompt": SECRET}},
                4, "2026-12-01T10:00:03+00:00"),
        wrapped({"sessionUpdate": "tool_call_update", "toolCallId": "tc2", "status": "failed"},
                5, "2026-12-01T10:00:04+00:00"),
        wrapped({"sessionUpdate": "tool_call", "toolCallId": "tc3", "kind": "task",
                 "status": "pending", "rawInput": {"agent": "itso"}},
                6, "2026-12-01T10:00:05+00:00"),
        # A call started by its permission request and refused: failed (`R-OG-64.6`).
        {"ts": "2026-12-01T10:00:06+00:00", "seq": 7, "dir": "in", **acp_permission_request(
            "tc4", raw_input={"agent": "architect"})},
        {"ts": "2026-12-01T10:00:07+00:00", "seq": 8, "dir": "out", **acp_permission_result(90)},
        # An agent the console cannot attribute to a role (`R-OG-100.7`).
        wrapped({"sessionUpdate": "tool_call", "toolCallId": "tc5", "kind": "task",
                 "status": "pending", "rawInput": {"agent": "custom-thing"}},
                9, "2026-12-01T10:00:08+00:00"),
        wrapped({"sessionUpdate": "tool_call_update", "toolCallId": "tc5", "status": "completed"},
                10, "2026-12-01T10:00:09+00:00"),
    ]


DELEGATING_VIBE = r"""
import json, sys
def send(o):
    sys.stdout.write(json.dumps(o) + "\n")
    sys.stdout.flush()
def update(u):
    send({"jsonrpc": "2.0", "method": "session/update",
          "params": {"sessionId": "stub-session", "update": u}})
SECRET = "SECRET-PROMPT-TEXT-DO-NOT-STORE"
for line in sys.stdin:
    message = json.loads(line)
    method, ident = message.get("method"), message.get("id")
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": ident,
              "result": {"protocolVersion": 1, "agentCapabilities": {}}})
    elif method in ("session/new", "session/load"):
        send({"jsonrpc": "2.0", "id": ident, "result": {"sessionId": "stub-session"}})
    elif method == "session/prompt":
        update({"sessionUpdate": "tool_call", "toolCallId": "tc1", "kind": "task",
                "status": "pending",
                "rawInput": {"agent": "developer", "prompt": "Read agents/developer.md. " + SECRET}})
        update({"sessionUpdate": "tool_call_update", "toolCallId": "tc1", "status": "completed"})
        update({"sessionUpdate": "tool_call", "toolCallId": "tc2", "kind": "task",
                "status": "pending", "rawInput": {"agent": "tester", "prompt": SECRET}})
        update({"sessionUpdate": "tool_call_update", "toolCallId": "tc2", "status": "failed"})
        update({"sessionUpdate": "tool_call", "toolCallId": "tc3", "kind": "task",
                "status": "pending", "rawInput": {"agent": "itso"}})
        update({"sessionUpdate": "agent_message_chunk",
                "content": {"type": "text",
                            "text": 'done\nOUTCOME: {"ok": true, "summary": "stub passed"}'}})
        send({"jsonrpc": "2.0", "id": ident, "result": {"stopReason": "end_turn"}})
    elif ident is not None:
        send({"jsonrpc": "2.0", "id": ident, "result": {}})
"""


class ReportingKindsTests(unittest.TestCase):
    def test_the_one_declared_set_is_claude_and_vibe(self):
        """R-OG-100.1: `REPORTING_KINDS` is declared once, in `delegations`."""

        self.assertEqual(getattr(delegations, "REPORTING_KINDS", None), ("claude", "vibe"))


class LiveAcpFeedTests(unittest.TestCase):
    """`R-OG-64.6`: the ACP branch of `Tracker.feed`, fed synthetic notifications."""

    def run_tracker(self, messages):
        out = []
        tracker = delegations.Tracker(ROLES, lambda *item: out.append(item))
        for message in messages:
            tracker.feed(message)
        tracker.finish()
        return out

    def test_tool_call_and_update_give_one_record_each_with_the_mapped_outcome(self):
        out = self.run_tracker([
            acp_tool_call("tc1", {"agent": "developer", "prompt": f"agents/developer.md {SECRET}"}),
            acp_tool_update("tc1", "completed"),
            acp_tool_call("tc2", {"agent": "tester"}),
            acp_tool_update("tc2", "failed"),
            acp_tool_call("tc3", {"agent": "itso"}),
        ])
        self.assertEqual([(t, o) for _d, t, _s, o, _st in out], EXPECTED_LIVE)
        self.assertTrue(all(d == "team_lead" for d, _t, _s, _o, _st in out))
        self.assertNotIn(SECRET, json.dumps(out))

    def test_a_refused_permission_maps_the_call_to_failed(self):
        out = self.run_tracker([
            acp_permission_request("tc9", raw_input={"agent": "analyst"}),
            acp_permission_result(90, outcome="cancelled"),
        ])
        self.assertEqual([(t, o) for _d, t, _s, o, _st in out], [("analyst", "failed")])

    def test_a_reject_option_selected_is_a_refusal_too(self):
        out = self.run_tracker([
            acp_permission_request("tc9", raw_input={"agent": "analyst"}),
            acp_permission_result(90, outcome="selected", option_id="reject"),
        ])
        self.assertEqual([(t, o) for _d, t, _s, o, _st in out], [("analyst", "failed")])

    def test_a_permission_request_can_start_a_call_no_tool_call_was_seen_for(self):
        """The fallback start: the request carries the same `toolCallId` (`R-OG-64.6`)."""

        out = self.run_tracker([
            acp_permission_request("tc8", raw_input={"agent": "architect"}),
            acp_tool_update("tc8", "completed"),
        ])
        self.assertEqual([(t, o) for _d, t, _s, o, _st in out], [("architect", "answered")])

    def test_a_tool_that_is_not_the_task_tool_is_not_a_delegation(self):
        out = self.run_tracker([
            acp_tool_call("b1", {"command": "ls"}, kind="bash"),
            acp_tool_update("b1", "completed"),
        ])
        self.assertEqual(out, [])

    def test_a_non_role_agent_is_a_helper_with_no_recorded_type(self):
        """R-OG-100.7: `helper, type not recorded`, never a role delegation."""

        out = self.run_tracker([
            acp_tool_call("h1", {"agent": "custom-thing", "prompt": SECRET}),
            acp_tool_update("h1", "completed"),
        ])
        self.assertEqual(len(out), 1)
        delegator, target, _started, outcome, subagent_type = out[0]
        self.assertEqual((delegator, target, outcome), ("team_lead", "helper", "answered"))
        self.assertIsNone(subagent_type)
        self.assertEqual(delegations._display_target(target, subagent_type),
                         "helper, type not recorded")
        self.assertNotIn(SECRET, json.dumps(out))


class LiveAcpSessionTests(unittest.TestCase):
    def test_the_stub_acp_session_feeds_the_tracker_while_the_step_runs(self):
        """R-OG-64.6's own check: a stub ACP session emitting answered, failed and open calls."""

        import tempfile as _t
        from orchestration.backends import VibeAcp

        out = []
        tracker = delegations.Tracker(ROLES, lambda *item: out.append(item))
        agent = VibeAcp(_t.gettempdir(), command=[sys.executable, "-c", DELEGATING_VIBE])
        agent.on_message = tracker.feed
        with agent:
            session = agent.start_or_resume(None, write=False)
            status, _result = agent.run(session, "go", stopped=lambda: False, record_turn=lambda t: None)
        tracker.finish()
        self.assertEqual(status, "passed")
        self.assertEqual([(t, o) for _d, t, _s, o, _st in out], EXPECTED_LIVE)
        self.assertNotIn(SECRET, json.dumps(out))


class TranscriptBackfillTests(unittest.TestCase):
    """`R-OG-64.8` / `R-OG-100.6`-`R-OG-100.8`: ACP-shaped transcripts read back offline."""

    def read_back(self, lines=None):
        return delegations.from_transcripts(
            "unused", "r1", ROLES,
            read=lambda path: acp_transcript_lines() if lines is None else lines,
            listing=lambda run_id: [("plan", "1.jsonl")])

    def test_the_acp_transcript_yields_the_same_records_as_the_live_path(self):
        rows, found = self.read_back()
        self.assertTrue(found)
        self.assertEqual([(r["target"], r["outcome"]) for r in rows],
                         EXPECTED_LIVE + [("architect", "failed"), ("helper", "answered")])
        self.assertTrue(all(r["source"] == "transcript" for r in rows))
        self.assertTrue(all(r["delegator"] == "team_lead" for r in rows))
        self.assertTrue(all(r["phase"] == "plan" for r in rows))
        self.assertNotIn(SECRET, json.dumps(rows))

    def test_a_non_role_agent_backfills_as_helper_type_not_recorded(self):
        """R-OG-100.7 on the backfill path."""

        rows, _found = self.read_back()
        helpers = [r for r in rows if r["target"] == "helper"]
        self.assertEqual(len(helpers), 1)
        self.assertIsNone(helpers[0]["subagent_type"])
        self.assertEqual(helpers[0]["display"], "helper, type not recorded")

    def test_corrupt_lines_are_skipped_without_aborting_the_backfill(self):
        """R-OG-100.6: the two unparseable lines yield nothing and break nothing."""

        rows, found = self.read_back()
        self.assertTrue(found)
        self.assertEqual(len(rows), 5, "only the five parseable delegations are recovered")

    def test_a_second_read_adds_no_record(self):
        """R-OG-100.8: idempotent, keyed on the ACP `toolCallId`."""

        first, _found = self.read_back()
        second, _found = self.read_back()
        self.assertEqual([(r["target"], r["outcome"]) for r in second],
                         [(r["target"], r["outcome"]) for r in first])
        # A `tool_call` followed by its `tool_call_update` is one record, not two.
        self.assertEqual(sum(1 for r in first if r["target"] == "developer"), 1)

    def test_an_empty_transcript_is_found_with_no_rows(self):
        lines = [{"ts": "2026-12-01T10:00:00+00:00", "seq": 1, "dir": "in",
                  "method": "session/update",
                  "params": {"sessionId": "s", "update": {
                      "sessionUpdate": "agent_message_chunk",
                      "content": {"type": "text", "text": "hi"}}}}]
        rows, found = self.read_back(lines)
        self.assertTrue(found)
        self.assertEqual(rows, [])


class _DelegatingVibe:
    """A vibe backend double that reports one delegation while its turn runs."""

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
            acp_tool_call("tc1", {"agent": "developer"}),
            acp_tool_update("tc1", "completed"),
        ):
            if self.on_message is not None:
                self.on_message(json.loads(json.dumps(record)))
        return "passed", "done"


class VibeWiringTests(unittest.TestCase):
    """R-OG-64.7: the tracker is wired for every kind in `REPORTING_KINDS`, vibe included."""

    def test_a_vibe_task_turn_records_the_delegation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "state"
            store = Store(root)
            try:
                run_id = store.create("vibe", "tasks", [("implement", [])])
                run = store.run(run_id)
                with mock.patch.object(console, "VibeAcp", _DelegatingVibe):
                    console._task_turn(root, run, 1, "vibe", REPO_ROOT, "do", "implement-T1", [])
                found = delegations.rows(store.db, run_id)
            finally:
                store.close()
        self.assertEqual([(r["phase"], r["target"], r["outcome"], r["source"]) for r in found],
                         [("implement", "developer", "answered", "recorded")])


if __name__ == "__main__":
    unittest.main()
