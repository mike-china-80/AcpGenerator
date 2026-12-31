"""`R-OG-96.4`: Vibe is read with the credential the operator's own `vibe` uses."""

import json
import unittest
from pathlib import Path

from orchestration import bridge
from orchestration.web import views_json

FIXTURES = Path(__file__).parent / "fixtures" / "vibe"


def answer(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class VibeAccountTests(unittest.TestCase):
    def test_the_app_server_is_told_the_cli_entrypoint(self):
        self.assertEqual(bridge.VIBE_RPC_CLIENT["entrypoint"], "cli")
        self.assertNotIn("entrypoint", bridge.RPC_CLIENT)

    def test_a_signed_in_plan_reads_its_figure(self):
        parsed = bridge.parse_vibe(answer("account_read_3_2_10.json"))
        self.assertEqual(parsed["windows"][0]["percent"], 5)
        self.assertEqual((parsed["plan"], parsed["payg"]), ("Pro", "off"))

    def test_an_api_plan_reports_no_usage(self):
        parsed = bridge.parse_vibe(answer("account_read_3_2_10_api.json"))
        self.assertEqual(parsed["reason"], bridge.VIBE_API_PLAN_REASON)
        self.assertEqual(views_json.closed_reason(parsed["reason"], "mistral"), parsed["reason"])
