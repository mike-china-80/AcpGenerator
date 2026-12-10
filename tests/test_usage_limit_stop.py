import unittest

from orchestration.delivery import usage_limit_message


class UsageLimitMessageTest(unittest.TestCase):
    def test_detects_the_five_hour_limit_line(self):
        result = "plan failed: You've hit your 5-hour limit · resets 5:40pm (Europe/Brussels)"
        self.assertEqual(
            usage_limit_message(result),
            "You've hit your 5-hour limit · resets 5:40pm (Europe/Brussels)",
        )

    def test_ignores_ordinary_results(self):
        self.assertIsNone(usage_limit_message("Plan ready"))
        self.assertIsNone(usage_limit_message(None))


class RecordPlanTest(unittest.TestCase):
    def test_a_usage_limit_notice_never_overwrites_the_plan(self):
        import tempfile
        from pathlib import Path
        from orchestration import delivery

        run = {"id": "r1", "phase": "dev", "request": "req"}
        with tempfile.TemporaryDirectory() as tmp:
            first = delivery.record_plan(tmp, run, "plan", "ok", "Real plan\nOUTCOME: {}", log=lambda *_: None)
            self.assertIsNotNone(first)
            self.assertIsNone(delivery.record_plan(
                tmp, run, "plan-review", "failed",
                "You've hit your 5-hour limit \u00b7 resets 5:40pm", log=lambda *_: None))
            self.assertIn("Real plan", (Path(tmp) / first).read_text(encoding="utf-8"))


class PlanCostRulesTest(unittest.TestCase):
    """The prompts of the read-only steps carry the cost rules."""

    def prompt(self, step_name, agent, phase="dev", plan_passed=False):
        from pathlib import Path
        import tempfile
        from orchestration import backends
        from orchestration.state import Store

        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / ".acp-orchestrator")
            try:
                steps = [(n, []) for n in ("plan", "plan-review", "implement", "review", "validate")]
                run_id = store.create("vibe", "a request", steps, phase=phase)
                if plan_passed:
                    _step, attempt = store.claim(run_id)
                    store.finish(run_id, attempt, "passed", "plan fine")
                    store.retry(run_id, "plan", False)
                step = next(r for r in store.steps(run_id) if r["name"] == step_name)
                return backends.step_prompt(store, store.run(run_id), step, agent=agent), run_id
            finally:
                store.close()

    def test_review_reads_the_recorded_plan_and_names_no_missing_tool_for_other_agents(self):
        text, run_id = self.prompt("plan-review", "claude")
        self.assertIn(f"docs/plans/run-{run_id}-plan.md", text)
        self.assertIn("ExitPlanMode", text)
        self.assertIn("model haiku", text)
        other, _ = self.prompt("plan-review", "vibe")
        self.assertNotIn("ExitPlanMode", other)
        self.assertIn("model glm-4.6-flash", other)
        self.assertNotIn("haiku", other)
        codex, _ = self.prompt("plan-review", "codex")
        self.assertNotIn("exploration subagents with model", codex)

    def test_a_dev_plan_consults_only_the_roles_it_touches(self):
        text, _ = self.prompt("plan", "claude")
        self.assertIn("only the roles the request touches", text)

    def test_an_accepted_plan_is_updated_not_redone(self):
        redo, _ = self.prompt("plan", "claude", plan_passed=True)
        self.assertIn("already accepted", redo)
        first, _ = self.prompt("plan", "claude")
        self.assertNotIn("already accepted", first)


if __name__ == "__main__":
    unittest.main()
