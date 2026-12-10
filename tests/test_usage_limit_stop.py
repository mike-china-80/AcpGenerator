import unittest

from orchestration.__main__ import usage_limit_message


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


if __name__ == "__main__":
    unittest.main()
