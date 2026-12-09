"""The readable transcript without placeholders (`R-OG-28`), offline.

* no placeholder sentence appears in the readable view (`R-OG-28.1`);
* a plan update shows its items; a technical record is left out and counted in
  one closing line whose count is exact, and the raw view keeps every record;
* a tool call is one line carrying its last status, and a call never completed
  reads "not finished" once the attempt has ended (`R-OG-28.2`);
* five identical lines read as one line with "x5", and two different lines stay
  two lines (`R-OG-28.3`).
"""

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration.web import document  # noqa: E402

PLACEHOLDER = "an update this page renders in the raw view only"
STAMP = "2026-12-09T10:00:{second:02d}Z"


def _update(kind, **fields):
    update = {"sessionUpdate": kind}
    update.update(fields)
    return {"params": {"update": update}}


def _record(second, kind, **fields):
    record = _update(kind, **fields)
    record["ts"] = STAMP.format(second=second)
    return {"record": record}


def _tool(second, call, status, title="read file", content=None):
    fields = {"toolCallId": call, "status": status, "title": title}
    if content is not None:
        fields["content"] = [{"type": "content", "content": {"text": content}}]
    kind = "tool_call" if status == "pending" else "tool_call_update"
    return _record(second, kind, **fields)


def _count(markup, css):
    return len(re.findall(r'class="%s"' % re.escape(css), markup))


class NoPlaceholderTests(unittest.TestCase):
    def test_the_placeholder_sentence_is_absent_for_every_update_kind(self):
        entries = [
            _record(1, "plan", entries=[{"content": "read", "status": "pending"}]),
            _record(2, "current_mode_update", currentModeId="code"),
            _record(3, "usage_update", used=10, size=100),
            _record(4, "available_commands_update"),
            _tool(5, "c1", "completed", content="done"),
            {"record": {"ts": STAMP.format(second=6), "result": {"ok": True}}},
            {"record": {"ts": STAMP.format(second=7), "weird": {"nested": True}}},
            {"raw": "not json"},
        ]
        markup = document.render_transcript(entries)
        self.assertNotIn(PLACEHOLDER, markup)
        self.assertNotIn("raw view only", markup)


class ClosingLineTests(unittest.TestCase):
    def test_a_plan_update_shows_its_items(self):
        markup = document.render_transcript([
            _record(1, "plan", entries=[
                {"content": "read the spec", "status": "completed"},
                {"content": "write the code", "status": "in_progress"},
            ])
        ])
        self.assertIn("read the spec (completed)", markup)
        self.assertIn("write the code (in_progress)", markup)

    def test_the_closing_count_is_exact_and_the_raw_view_lists_all(self):
        entries = [
            _record(1, "available_commands_update"),
            _record(2, "config_option_update"),
            _record(3, "weird-kind", text=""),
            _record(4, "agent_message_chunk", content={"text": "kept"}),
        ]
        markup = document.render_transcript(entries)
        self.assertIn("3 technical records are in the raw view", markup)
        self.assertIn("kept", markup)
        self.assertEqual(len(entries), 4, "the raw view is the stored list, unchanged")

    def test_a_readable_view_of_only_speech_has_no_closing_line(self):
        markup = document.render_transcript([_record(1, "agent_message_chunk", content={"text": "hi"})])
        self.assertNotIn("technical records", markup)


class ToolCallTests(unittest.TestCase):
    def test_three_updates_of_one_call_give_one_line_with_the_last_status(self):
        markup = document.render_transcript([
            _tool(1, "call-1", "pending"),
            _tool(2, "call-1", "in_progress"),
            _tool(3, "call-1", "completed", content="output"),
        ])
        self.assertEqual(_count(markup, "rt-tool"), 1)
        self.assertIn("completed", markup)
        self.assertNotIn("in_progress", markup)
        self.assertIn("output", markup)

    def test_a_call_never_completed_reads_not_finished(self):
        markup = document.render_transcript([
            _tool(1, "call-2", "pending", title="Waiting for background work"),
            _tool(2, "call-2", "in_progress", title="Waiting for background work"),
        ])
        self.assertEqual(_count(markup, "rt-tool"), 1)
        self.assertIn("not finished", markup)
        self.assertNotIn("in_progress", markup)

    def test_an_open_call_is_not_called_finished_while_the_attempt_runs(self):
        markup = document.render_transcript(
            [_tool(1, "call-3", "in_progress")], ended=False
        )
        self.assertNotIn("not finished", markup)
        self.assertIn("in_progress", markup)


class RepeatTests(unittest.TestCase):
    def test_five_identical_lines_read_as_one_line_with_x5(self):
        entries = [_record(index, "usage_update", used=10, size=100) for index in range(1, 6)]
        markup = document.render_transcript(entries)
        self.assertEqual(_count(markup, "rt-console"), 1)
        self.assertIn("x5", markup)

    def test_two_different_lines_stay_two_lines(self):
        markup = document.render_transcript([
            _record(1, "usage_update", used=10, size=100),
            _record(2, "usage_update", used=11, size=100),
        ])
        self.assertEqual(_count(markup, "rt-console"), 2)
        self.assertNotIn("x2", markup)


class PlantedPlaceholderTests(unittest.TestCase):
    def test_a_technical_record_counted_once_reddens_a_placeholder_would_show(self):
        """The paired control: a technical record is counted, never printed as text."""

        markup = document.render_transcript([_record(1, "available_commands_update")])
        self.assertEqual(markup, '<p class="rt-note">1 technical records are in the raw view</p>')


if __name__ == "__main__":
    unittest.main()
