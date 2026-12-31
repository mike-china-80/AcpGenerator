"""R-OG-99: an uncertain step may change its agent and model, with acknowledgement.

Red-first (P2-tests), item 5 of run 804a21a90a58. To move run e3e23116f488 from mistral to
sonnet the operator had to mark the whole run failed first, because ``retry --agent --model``
refused an uncertain step. The same audited command and page action accept it when the
operator acknowledges partial effects (``--acknowledge-uncertain``); never automatically.
The state-level cases are in ``test_step_retry.py``; this module covers the command, the
service, the page and the script, with the confirmation the UX contract asks for.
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
from orchestration.web import server

STEPS = [("plan", []), ("implement", []), ("review", [])]
OLD = ("vibe", "mistral-5-0-nano")
NEW = ("claude", "claude-sonnet-5-5")
CONFIRM_TITLE = "This step may have partly run"
CHECKBOX = "I accept partial effects"


class Base(unittest.TestCase):
    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-uncertain-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.workspace = self.directory / "ws"
        self.workspace.mkdir()
        (self.workspace / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
        self.root = self.workspace / ".acp-orchestrator"
        self.store = Store(self.root)
        self.addCleanup(self.store.close)
        self.run_id = self.store.create("vibe", "a request", STEPS, choices={"implement": OLD})
        self.status("plan", "passed")
        self.status("implement", "uncertain")

    def status(self, name, value):
        with self.store.write():
            self.store.db.execute("UPDATE steps SET status = ? WHERE run_id = ? AND name = ?",
                                  (value, self.run_id, name))

    def pair(self, name="implement"):
        row = next(r for r in self.store.steps(self.run_id) if r["name"] == name)
        return row["agent"], row["model"]

    def audit_rows(self):
        return self.store.db.execute("SELECT action, outcome, actor FROM audit").fetchall()


class CommandTests(Base):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        seen = {}

        def step_result(store, workspace, run, step, attempt_id, operator_answers=None):
            attempt = store.attempt(attempt_id)
            seen[step["name"]] = (attempt["agent"], attempt["model"])
            return "passed", "ok", []

        with mock.patch.object(console, "execute_step", step_result), \
                mock.patch.object(console, "default_agent_kind", lambda: "vibe"), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                status = console.main(list(argv), workspace=self.workspace)
            except WorkflowError as exc:
                return 1, f"{out.getvalue()}{exc}", err.getvalue(), seen
            except SystemExit as exc:
                return exc.code, out.getvalue(), err.getvalue(), seen
        return status, out.getvalue(), err.getvalue(), seen

    def retry(self, *extra):
        return self.run_cli("retry", self.run_id, "implement", "--agent", NEW[0], "--model", NEW[1], *extra)

    def test_without_the_flag_it_is_refused_with_the_text_and_nothing_changes(self):
        status, output, _err, seen = self.retry()
        self.assertNotEqual(status, 0)
        self.assertIn("--acknowledge-uncertain", output)
        self.assertIn("partly run", output.lower() + _err.lower())
        self.assertEqual(self.pair(), OLD)
        self.assertEqual(self.audit_rows(), [])
        self.assertEqual(seen, {})

    def test_with_the_flag_the_pair_changes_is_audited_and_the_step_runs_with_it(self):
        status, output, _err, seen = self.retry("--acknowledge-uncertain")
        self.assertEqual(status, 0, output)
        self.assertIn("vibe · mistral-5-0-nano -> claude · claude-sonnet-5-5 (audited)", output)
        self.assertEqual(seen.get("implement"), NEW)
        row = self.audit_rows()[0]
        self.assertEqual((row["action"], row["actor"]), ("control:choose", "cli"))
        self.assertIn("acknowledged partial effects", row["outcome"])

    def test_the_command_prints_the_same_warning_the_page_shows(self):
        _status, output, _err, _seen = self.retry("--acknowledge-uncertain")
        self.assertIn("partly run", output.lower())
        self.assertIn("will not undo", output.lower())

    def test_help_lists_the_flag_on_retry(self):
        status, output, err, _seen = self.run_cli("retry", "--help")
        self.assertEqual(status, 0)
        self.assertIn("--acknowledge-uncertain", output + err)

    def test_a_running_step_is_still_refused_even_with_the_flag(self):
        self.status("implement", "running")
        status, output, _err, _seen = self.retry("--acknowledge-uncertain")
        self.assertNotEqual(status, 0)
        self.assertEqual(self.pair(), OLD)
        self.assertEqual(self.audit_rows(), [])

    def test_an_unknown_agent_is_refused_even_with_the_flag(self):
        status, _output, err, _seen = self.run_cli(
            "retry", self.run_id, "implement", "--agent", "nope", "--acknowledge-uncertain")
        self.assertNotEqual(status, 0)
        self.assertEqual(self.pair(), OLD)
        self.assertEqual(self.audit_rows(), [])


class ServiceTests(Base):
    def control(self, **request):
        return bridge.run_control(self.root, {"run": self.run_id, "verb": "choose", **request})

    def test_without_acknowledgement_the_service_declines_and_says_why(self):
        reply = self.control(step="implement", agent=NEW[0], model=NEW[1])
        self.assertEqual(reply["code"], "declined")
        self.assertIn("acknowledge", reply["reason"])
        self.assertEqual(self.pair(), OLD)
        self.assertEqual(self.audit_rows(), [])

    def test_only_a_literal_true_counts_as_the_acknowledgement(self):
        for value in ("true", 1, "yes", None, [True]):
            with self.subTest(value=value):
                reply = self.control(step="implement", agent=NEW[0], model=NEW[1], acknowledge_uncertain=value)
                self.assertEqual(reply["code"], "declined")
                self.assertEqual(self.pair(), OLD)

    def test_with_acknowledgement_the_pair_changes_audited_as_web(self):
        reply = self.control(step="implement", agent=NEW[0], model=NEW[1], acknowledge_uncertain=True)
        self.assertEqual(reply["code"], "ok", reply)
        self.assertEqual((reply["old"], reply["new"]), (list(OLD), list(NEW)))
        self.assertEqual(self.pair(), NEW)
        row = self.audit_rows()[0]
        self.assertEqual((row["action"], row["actor"]), ("control:choose", "web"))
        self.assertIn("acknowledged partial effects", row["outcome"])

    def test_the_acknowledgement_never_lifts_a_running_step(self):
        self.status("implement", "running")
        reply = self.control(step="implement", agent=NEW[0], model=NEW[1], acknowledge_uncertain=True)
        self.assertEqual(reply["code"], "declined")
        self.assertEqual(self.pair(), OLD)

    def test_an_unknown_model_is_refused_with_the_acknowledgement(self):
        reply = self.control(step="implement", model="bad model;rm", acknowledge_uncertain=True)
        self.assertEqual(reply["code"], "declined")
        self.assertEqual(self.pair(), OLD)


class PageTests(unittest.TestCase):
    STEPS = [{"name": "implement", "status": "uncertain", "agent": "vibe", "model": "mistral-5-0-nano"},
             {"name": "plan", "status": "passed", "agent": "vibe", "model": ""}]

    def html(self):
        return server.render_control_block("r1", self.STEPS, "needs inspection")

    def script(self):
        return (Path(server.__file__).parent / "assets" / "app.js").read_text(encoding="utf-8")

    def test_an_uncertain_step_is_offered_in_the_panel_and_marked(self):
        html = self.html()
        self.assertIn('<option value="implement"', html)
        self.assertIn("uncertain", html)

    def test_the_panel_says_what_the_acknowledgement_means(self):
        self.assertIn("may have partly run", self.html().lower())

    def test_the_dialog_has_the_title_the_checkbox_and_a_disabled_confirm_until_it_is_checked(self):
        script = self.script()
        for part in (CONFIRM_TITLE, CHECKBOX, "Files or commits may already exist and are not undone",
                     "will not undo", "acknowledge_uncertain"):
            self.assertIn(part, script)
        html = self.html()
        self.assertIn('data-accept-partial', html + script, "a required checkbox gates the confirm button")
        self.assertIn("disabled", script[script.index(CHECKBOX) - 600: script.index(CHECKBOX) + 600])

    def test_cancel_has_the_default_focus_in_the_uncertain_dialog(self):
        script = self.script()
        self.assertIn(CHECKBOX, script)
        window = script[script.index(CHECKBOX) - 1500: script.index(CHECKBOX) + 1500]
        self.assertRegex(window, r"confirm-cancel[\s\S]{0,200}focus|focus[\s\S]{0,200}confirm-cancel")

    def test_the_script_posts_the_acknowledgement_only_from_the_checked_box(self):
        script = self.script()
        self.assertRegex(script, r'body\.acknowledge_uncertain\s*=\s*(?:true|[a-zA-Z.]*checked)')

    def test_a_step_that_is_not_uncertain_never_shows_the_warning(self):
        steps = [{"name": "implement", "status": "failed", "agent": "vibe", "model": "m"}]
        html = server.render_control_block("r1", steps, "failed")
        self.assertNotIn("partly run", html.lower())


if __name__ == "__main__":
    unittest.main()
