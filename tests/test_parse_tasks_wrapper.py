"""``parse_tasks`` accepts the {"tasks": [...]} wrapper and says what it expects otherwise.

Seen in run e3e23116f488: two models wrote the block as ``{"tasks": [...]}``, were told
"must be a non-empty JSON list" twenty-four times and never saw the difference.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestration import parallel  # noqa: E402

TASKS = '[{"id": "A", "depends_on": [], "files": ["a.txt"]}, {"id": "B", "depends_on": ["A"], "files": ["b.txt"]}]'


def plan(block):
    return "# Plan\n\n```acp-tasks\n" + block + "\n```\n"


class WrapperTests(unittest.TestCase):
    def test_a_bare_list_and_the_wrapper_give_the_same_tasks(self):
        bare = parallel.parse_tasks(plan(TASKS))
        wrapped = parallel.parse_tasks(plan('{"tasks": ' + TASKS + "}"))
        self.assertEqual([t.id for t in bare], ["A", "B"])
        self.assertEqual(bare, wrapped)

    def test_a_wrapper_with_another_key_is_refused_and_the_message_names_both_shapes(self):
        with self.assertRaises(parallel.PlanError) as caught:
            parallel.parse_tasks(plan('{"tasks": ' + TASKS + ', "note": "x"}'))
        self.assertIn('{"tasks": [', str(caught.exception))
        self.assertIn("bare [", str(caught.exception))

    def test_an_empty_wrapper_and_a_non_list_are_still_refused(self):
        for block in ('{"tasks": []}', '{"tasks": {"id": "A"}}', '"A"'):
            with self.subTest(block=block), self.assertRaises(parallel.PlanError):
                parallel.parse_tasks(plan(block))


if __name__ == "__main__":
    unittest.main()
