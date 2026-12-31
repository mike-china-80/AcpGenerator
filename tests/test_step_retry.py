"""R-OG-91: change the agent and model of a step that has not run, audited.

Red on v2.9.7: ``retry`` had no ``--agent``/``--model`` and the control verb
``choose`` did not exist, so the pair could only change by editing the store.
"""

import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from orchestration import __main__ as console
from orchestration import bridge
from orchestration.state import Store, WorkflowError

STEPS = [("plan", []), ("implement", []), ("review", [])]


class Base(unittest.TestCase):
    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-choose-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.workspace = self.directory / "ws"
        self.workspace.mkdir()
        (self.workspace / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
        self.root = self.workspace / ".acp-orchestrator"
        self.store = Store(self.root)
        self.addCleanup(self.store.close)
        self.run_id = self.store.create(
            "vibe", "a request", STEPS, choices={"implement": ("vibe", "mistral-5-0-nano")})

    def status(self, name, value):
        with self.store.write():
            self.store.db.execute("UPDATE steps SET status = ? WHERE run_id = ? AND name = ?",
                                  (value, self.run_id, name))

    def pair(self, name):
        row = next(r for r in self.store.steps(self.run_id) if r["name"] == name)
        return row["agent"], row["model"]

    def audit_rows(self):
        return self.store.db.execute("SELECT action, outcome, actor, run_id FROM audit").fetchall()


class StoreTests(Base):
    def test_the_seed_pair_is_the_unusable_one(self):
        self.assertEqual(self.pair("implement"), ("vibe", "mistral-5-0-nano"))

    def test_failed_and_pending_steps_change_and_are_audited_with_both_pairs(self):
        for state in ("failed", "pending"):
            self.status("implement", state)
            before = self.pair("implement")
            old, new = self.store.set_step_choice(self.run_id, "implement", "claude", "claude-sonnet-5-5")
            self.assertEqual(old, before)
            self.assertEqual(new, ("claude", "claude-sonnet-5-5"))
            self.assertEqual(self.pair("implement"), new)
            self.store.set_step_choice(self.run_id, "implement", old[0], old[1])
        rows = self.audit_rows()
        self.assertEqual(len(rows), 4)
        first = rows[0]
        self.assertEqual(first["action"], "control:choose")
        self.assertIn("implement vibe/mistral-5-0-nano -> claude/claude-sonnet-5-5", first["outcome"])

    def test_a_running_or_passed_step_is_refused_and_nothing_changes(self):
        for state in ("running", "passed"):
            self.status("implement", state)
            with self.assertRaises(WorkflowError) as caught:
                self.store.set_step_choice(self.run_id, "implement", "claude", "x")
            self.assertIn("implement", str(caught.exception))
            self.assertEqual(self.pair("implement"), ("vibe", "mistral-5-0-nano"), state)
        self.assertEqual(self.audit_rows(), [])

    def test_an_uncertain_step_is_refused_without_the_acknowledgement_and_nothing_changes(self):
        """R-OG-99 inverts the v2.9.7 refusal: only the acknowledgement lifts it."""

        self.status("implement", "uncertain")
        with self.assertRaises(WorkflowError) as caught:
            self.store.set_step_choice(self.run_id, "implement", "claude", "x")
        self.assertIn("--acknowledge-uncertain", str(caught.exception))
        self.assertEqual(self.pair("implement"), ("vibe", "mistral-5-0-nano"))
        self.assertEqual(self.audit_rows(), [])

    def test_an_uncertain_step_changes_with_the_acknowledgement_and_the_audit_records_it(self):
        self.status("implement", "uncertain")
        old, new = self.store.set_step_choice(
            self.run_id, "implement", "claude", "claude-sonnet-5-5", acknowledge_uncertain=True)
        self.assertEqual((old, new), (("vibe", "mistral-5-0-nano"), ("claude", "claude-sonnet-5-5")))
        self.assertEqual(self.pair("implement"), new)
        outcome = self.audit_rows()[0]["outcome"]
        self.assertIn("implement vibe/mistral-5-0-nano -> claude/claude-sonnet-5-5", outcome)
        self.assertIn("acknowledged partial effects", outcome)

    def test_the_acknowledgement_does_not_lift_the_other_refusals(self):
        for state in ("running", "passed"):
            self.status("implement", state)
            with self.assertRaises(WorkflowError, msg=state):
                self.store.set_step_choice(self.run_id, "implement", "claude", "x", acknowledge_uncertain=True)
        self.status("implement", "uncertain")
        with self.assertRaises(WorkflowError):
            self.store.set_step_choice(self.run_id, "implement", "nope", "x", acknowledge_uncertain=True)
        with self.assertRaises(WorkflowError):
            self.store.set_step_choice(self.run_id, "implement", None, "bad model;rm", acknowledge_uncertain=True)
        self.assertEqual(self.audit_rows(), [])

    def test_a_live_attempt_blocks_the_change_even_if_the_step_reads_failed(self):
        self.status("implement", "failed")
        with self.store.write():
            self.store.db.execute(
                "INSERT INTO attempts (run_id, step, status, started) VALUES (?, 'implement', 'running', 'now')",
                (self.run_id,))
        with self.assertRaises(WorkflowError) as caught:
            self.store.set_step_choice(self.run_id, "implement", "claude", "x")
        self.assertIn("running", str(caught.exception))

    def test_bad_inputs_are_refused(self):
        self.status("implement", "failed")
        for args in (("implement", "nope", None), ("implement", None, "bad model;rm"), ("implement", None, None),
                     ("approval", "claude", "x"), ("ghost", "claude", "x")):
            with self.assertRaises(WorkflowError, msg=args):
                self.store.set_step_choice(self.run_id, *args)
        self.assertEqual(self.pair("implement"), ("vibe", "mistral-5-0-nano"))
        self.assertEqual(self.audit_rows(), [])


class ServiceTests(Base):
    def control(self, **request):
        return bridge.run_control(self.root, {"run": self.run_id, "verb": "choose", **request})

    def test_the_page_action_changes_the_pair_and_audits_it_as_web(self):
        self.status("implement", "failed")
        reply = self.control(step="implement", agent="claude", model="claude-sonnet-5-5")
        self.assertEqual(reply["code"], "ok", reply)
        self.assertEqual(reply["old"], ["vibe", "mistral-5-0-nano"])
        self.assertEqual(self.pair("implement"), ("claude", "claude-sonnet-5-5"))
        row = self.audit_rows()[0]
        self.assertEqual((row["action"], row["actor"]), ("control:choose", "web"))

    def test_a_running_step_is_declined_with_a_reason_and_nothing_changes(self):
        self.status("implement", "running")
        reply = self.control(step="implement", agent="claude", model="x")
        self.assertEqual(reply["code"], "declined")
        self.assertIn("running", reply["reason"])
        self.assertEqual(self.pair("implement"), ("vibe", "mistral-5-0-nano"))
        self.assertEqual(self.audit_rows(), [])

    def test_the_service_needs_a_step_and_a_value(self):
        self.assertEqual(self.control(agent="claude")["code"], "bad_request")
        self.assertEqual(self.control(step="implement")["code"], "bad_request")


class CommandTests(Base):
    def run_cli(self, *argv):
        out = io.StringIO()
        seen = {}

        def step_result(store, workspace, run, step, attempt_id, operator_answers=None):
            attempt = store.attempt(attempt_id)
            seen[step["name"]] = (attempt["agent"], attempt["model"])
            return "passed", "ok", []

        with mock.patch.object(console, "execute_step", step_result), \
                mock.patch.object(console, "default_agent_kind", lambda: "vibe"), \
                contextlib.redirect_stdout(out):
            try:
                status = console.main(list(argv), workspace=self.workspace)
            except WorkflowError as exc:  # main prints these, tests read them
                return 1, str(exc), seen
        return status, out.getvalue(), seen

    def test_retry_with_agent_and_model_audits_and_runs_the_step_with_the_new_pair(self):
        self.status("plan", "passed")
        self.status("implement", "failed")
        status, output, seen = self.run_cli(
            "retry", self.run_id, "implement", "--agent", "claude", "--model", "claude-sonnet-5-5",
            )
        self.assertIn("vibe · mistral-5-0-nano -> claude · claude-sonnet-5-5 (audited)", output)
        self.assertEqual(seen.get("implement"), ("claude", "claude-sonnet-5-5"), output)
        rows = self.audit_rows()
        self.assertEqual((rows[0]["action"], rows[0]["actor"]), ("control:choose", "cli"))
        self.assertIn("vibe/mistral-5-0-nano -> claude/claude-sonnet-5-5", rows[0]["outcome"])

    def test_retry_of_a_running_step_is_refused_and_changes_nothing(self):
        self.status("implement", "running")
        status, output, _seen = self.run_cli(
            "retry", self.run_id, "implement", "--agent", "claude", "--model", "x")
        self.assertNotEqual(status, 0)
        self.assertEqual(self.pair("implement"), ("vibe", "mistral-5-0-nano"))
        self.assertEqual(self.audit_rows(), [])


class PageTests(unittest.TestCase):
    def test_the_run_page_offers_the_panel_and_the_script_names_the_pair(self):
        from orchestration.web import server

        html = server.render_control_block(
            "r1", [{"name": "implement", "status": "failed", "agent": "vibe", "model": "mistral-5-0-nano"},
                   {"name": "plan", "status": "passed", "agent": "vibe", "model": ""},
                   {"name": "review", "status": "running", "agent": "vibe", "model": ""}], "failed")
        self.assertIn('data-action="choose"', html)
        self.assertIn('<option value="implement"', html)
        self.assertIn("vibe · mistral-5-0-nano", html)
        self.assertNotIn('<option value="plan"', html)
        self.assertNotIn('<option value="review"', html)
        script = (Path(server.__file__).parent / "assets" / "app.js").read_text(encoding="utf-8")
        self.assertIn('pending.verb === "choose"', script)
        self.assertIn("The change is audited.", script)
        empty = server.render_control_block("r1", [{"name": "plan", "status": "passed"}], "completed")
        self.assertNotIn("choice-panel", empty)


if __name__ == "__main__":
    unittest.main()
