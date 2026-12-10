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


if __name__ == "__main__":
    unittest.main()
