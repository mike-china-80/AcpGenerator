"""`R-OG-81.2`: a hyphenated word is not an increment identifier."""

import unittest

from orchestration import parallel

BLOCK = """```acp-tasks
[{"id": "P1-a", "depends_on": [], "files": ["a.py"]}]
```
"""


class IncrementHeadingTests(unittest.TestCase):
    def test_a_hyphenated_heading_is_not_an_increment(self):
        plan = "### Required-role gaps for review\n\n### P1-a\n\n" + BLOCK
        self.assertEqual(parallel.plan_increments(plan), ["P1-a"])
        self.assertEqual(parallel.validate_plan_coverage(plan, parallel.parse_tasks(plan)), [])

    def test_an_undeclared_numbered_increment_is_still_refused(self):
        plan = "### P1-a\n\n### P2-b\n\n" + BLOCK
        errors = parallel.validate_plan_coverage(plan, parallel.parse_tasks(plan))
        self.assertIn("P2-b", errors[0])
