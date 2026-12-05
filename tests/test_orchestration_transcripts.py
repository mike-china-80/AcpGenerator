"""Human-readable transcript rendering (spec Part A v1.12 amendment).

``orchestration/transcripts.py::render`` renders stored JSON-RPC records as a
plain-ASCII timeline. Since v1.12 the previously opaque records are labeled
one-liners: ``session/update`` payloads (tool calls, tool-call updates,
agent thoughts, agent messages, usage), ``session/request_permission`` and
its ``outcome.optionId`` result, and §16.10 backend stderr records. The same
renderer drives the CLI pretty mode, ``transcript --follow``, the MCP
``orchestration_transcript`` tool and the GUI live tail (``render_text_line``
/ ``render_text_lines`` / ``external.render_external_text`` for raw deltas).

Everything here is pure in-memory: no ACP server, no network, no credential.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import external, monitor, transcripts  # noqa: E402


def _rec(**kwargs):
    base = {"ts": "2026-12-05T14:10:43.718246+00:00", "seq": 1, "dir": "in"}
    base.update(kwargs)
    return base


def _update(session_update, **fields):
    update = {"sessionUpdate": session_update}
    update.update(fields)
    return _rec(seq=2, method="session/update", params={"sessionId": "s", "update": update})


class RenderSessionUpdateTest(unittest.TestCase):
    def test_tool_call(self):
        record = _update(
            "tool_call",
            toolCallId="call-1",
            toolCall={"title": "Starting team_lead", "kind": "execute", "status": "in_progress"},
        )
        self.assertEqual(
            transcripts.render([record]),
            ["14:10:43 <- session/update  TOOL [in_progress] execute Starting team_lead"],
        )

    def test_tool_call_update_with_content(self):
        record = _update(
            "tool_call_update",
            toolCallId="call-1",
            content=[{"type": "text", "text": "first output line\nsecond line"}],
        )
        self.assertEqual(
            transcripts.render([record]),
            ["14:10:43 <- session/update  TOOL [] -- first output line second line"],
        )

    def test_tool_call_update_status_on_content_tool_call(self):
        record = _update(
            "tool_call_update",
            toolCallId="call-1",
            content=[{"type": "toolCall", "toolCall": {"title": "Run tests", "status": "completed"}}],
        )
        line = transcripts.render([record])[0]
        self.assertIn("TOOL [completed] Run tests", line)

    def test_agent_thought_and_message_chunks(self):
        thought = _update("agent_thought_chunk", text="let me think")
        message = _update("agent_message_chunk", text="hello operator")
        self.assertEqual(transcripts.render([thought])[0].split("  ")[1], "THOUGHT let me think")
        self.assertEqual(transcripts.render([message])[0].split("  ")[1], "AGENT hello operator")

    def test_usage_update(self):
        record = _update(
            "usage_update",
            used=55245,
            size=400000,
            _meta={"promptTokens": 529440, "completionTokens": 9549,
                   "cachedTokens": 478080, "totalTokens": 538989},
        )
        self.assertEqual(
            transcripts.render([record])[0].split("  ")[1],
            "USAGE used=55245/400000 prompt=529440 completion=9549 cached=478080 total=538989",
        )

    def test_unknown_update_falls_back_to_clipped_json(self):
        record = _update("some_future_update", foo="bar")
        line = transcripts.render([record])[0]
        self.assertTrue(line.startswith("14:10:43 <- session/update  UPDATE some_future_update "))
        self.assertIn("foo", line)

    def test_outbound_update_uses_right_arrow(self):
        record = _rec(seq=3, dir="out", id=9, method="session/update",
                      params={"update": {"sessionUpdate": "usage_update", "used": 1, "size": 2}})
        self.assertTrue(transcripts.render([record])[0].startswith("14:10:43 -> session/update"))

    def test_thought_chunk_with_content_dict(self):
        record = _update("agent_thought_chunk", content={"type": "text", "text": "thinking hard"})
        self.assertEqual(transcripts.render([record])[0].split("  ")[1], "THOUGHT thinking hard")

    def test_message_chunk_with_content_list(self):
        record = _update("agent_message_chunk", content=[{"type": "text", "text": "hi there"}])
        self.assertEqual(transcripts.render([record])[0].split("  ")[1], "AGENT hi there")

    def test_bare_tool_call_update_falls_back_to_tool_call_id(self):
        record = _update("tool_call_update", toolCallId="call-9", status="completed")
        self.assertEqual(
            transcripts.render([record])[0].split("  ")[1],
            "TOOL [completed] id=call-9",
        )

    def test_tool_call_update_keeps_id_only_when_no_title_and_no_text(self):
        with_text = _update("tool_call_update", toolCallId="call-1",
                            content=[{"type": "text", "text": "out"}])
        self.assertEqual(
            transcripts.render([with_text])[0].split("  ")[1],
            "TOOL [] -- out",
        )


class RenderPermissionTest(unittest.TestCase):
    def test_request_permission_lists_options(self):
        record = _rec(
            seq=5, id=14, method="session/request_permission",
            params={
                "sessionId": "s",
                "toolCall": {"toolCallId": "t1", "title": "dynamic sensitive-file read (bash)"},
                "options": [
                    {"optionId": "allow_once", "name": "Allow once"},
                    {"optionId": "allow_always", "name": "Allow always"},
                    {"optionId": "reject_once", "name": "Deny"},
                ],
            },
        )
        self.assertEqual(
            transcripts.render([record])[0],
            "14:10:43 <- session/request_permission  PERMISSION id=14 "
            "dynamic sensitive-file read (bash) options: Allow once, Allow always, Deny",
        )

    def test_permission_title_falls_back_to_kind(self):
        record = _rec(seq=5, id=114, method="session/request_permission",
                      params={"sessionId": "s",
                              "toolCall": {"toolCallId": "t1", "kind": "execute"},
                              "options": [{"optionId": "allow_once", "name": "Allow once"},
                                          {"optionId": "reject_once", "name": "Deny"}]})
        self.assertEqual(
            transcripts.render([record])[0],
            "14:10:43 <- session/request_permission  PERMISSION id=114 execute options: Allow once, Deny",
        )

    def test_permission_title_falls_back_to_location_path(self):
        record = _rec(seq=5, id=117, method="session/request_permission",
                      params={"sessionId": "s",
                              "toolCall": {"toolCallId": "t2",
                                           "locations": [{"path": "/mnt/c/DEV/AcpGenerator"}]},
                              "options": [{"optionId": "reject_once", "name": "Deny"}]})
        self.assertIn("PERMISSION id=117 /mnt/c/DEV/AcpGenerator options: Deny",
                      transcripts.render([record])[0])

    def test_permission_title_falls_back_to_tool_call_id(self):
        record = _rec(seq=5, id=118, method="session/request_permission",
                      params={"sessionId": "s", "toolCall": {"toolCallId": "t3"},
                              "options": [{"optionId": "reject_once", "name": "Deny"}]})
        self.assertIn("PERMISSION id=118 id=t3 options: Deny", transcripts.render([record])[0])

    def test_result_with_outcome_appends_option_id(self):
        record = _rec(seq=6, dir="out", id=14,
                      result={"outcome": {"outcome": "selected", "optionId": "allow_once"}})
        self.assertEqual(
            transcripts.render([record])[0],
            "14:10:43 -> result id=14  allow_once",
        )

    def test_plain_result_unchanged(self):
        record = _rec(seq=7, dir="in", id=3, result={"ok": True})
        self.assertEqual(transcripts.render([record])[0], "14:10:43 <- result id=3")


class RenderRegressionTest(unittest.TestCase):
    """Pre-v1.12 line shapes stay byte-identical."""

    def test_method_and_item_completed(self):
        request = _rec(seq=1, dir="out", id=1, method="turn/start", params={"prompt": "hi"})
        completed = _rec(seq=2, method="item/completed",
                         params={"item": {"type": "agentMessage", "text": "done"}})
        error_item = _rec(seq=3, method="item/completed",
                          params={"item": {"type": "error", "message": "boom"}})
        status_item = _rec(seq=4, method="item/completed",
                           params={"item": {"type": "agentMessage",
                                            "text": json.dumps({"ok": True, "summary": "all good"})}})
        lines = transcripts.render([request, completed, error_item, status_item])
        self.assertEqual(lines[0], "14:10:43 -> turn/start")
        self.assertEqual(lines[1], "14:10:43 <- item/completed  AGENT done")
        self.assertEqual(lines[2], "14:10:43 <- item/completed  ERROR boom")
        self.assertEqual(lines[3], "14:10:43 <- item/completed  STATUS ok=true  all good")

    def test_error_response(self):
        record = _rec(seq=8, dir="in", id=2, error={"code": -32601, "message": "nope"})
        self.assertEqual(
            transcripts.render([record])[0],
            "14:10:43 <- error id=2 " + transcripts.clip(json.dumps(record["error"])),
        )

    def test_stderr_record(self):
        record = _rec(seq=9, dir="stderr", level="error", payload="backend exploded")
        warn = _rec(seq=10, dir="stderr", level="warn", payload="deprecated setting")
        info = _rec(seq=11, dir="stderr", level="info", payload="ready")
        lines = transcripts.render([record, warn, info])
        self.assertEqual(lines, [
            "14:10:43 <- ERROR backend exploded",
            "14:10:43 <- WARN deprecated setting",
            "14:10:43 <- ready",
        ])

    def test_last_window(self):
        records = [_rec(seq=i, method="m") for i in range(5)]
        self.assertEqual(len(transcripts.render(records, last=2)), 2)


class RenderHygieneTest(unittest.TestCase):
    def test_output_has_no_ansi_and_is_clipped(self):
        long_text = "x" * 500
        record = _update("agent_message_chunk", text=long_text)
        line = transcripts.render([record])[0]
        self.assertNotIn("\x1b", line)  # no ANSI escapes (CLI contract)
        self.assertIn("...", line)  # ASCII ellipsis from clip()
        prefix = "14:10:43 <- session/update  AGENT "
        self.assertTrue(line.startswith(prefix))
        self.assertEqual(len(line), len(prefix) + transcripts.MAX_TEXT)

    def test_render_text_line_passes_non_json_through(self):
        self.assertEqual(transcripts.render_text_line("not json at all"), "not json at all")
        self.assertEqual(transcripts.render_text_line("123"), "123")

    def test_render_text_line_renders_envelope(self):
        raw = json.dumps(_update("agent_message_chunk", text="hi"))
        self.assertEqual(
            transcripts.render_text_line(raw),
            "14:10:43 <- session/update  AGENT hi",
        )

    def test_render_text_lines_window_and_blanks(self):
        blob = "\n".join([
            json.dumps(_update("agent_message_chunk", text="one")),
            "",
            "garbage line",
            json.dumps(_update("agent_message_chunk", text="two")),
        ])
        lines = transcripts.render_text_lines(blob)
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[1], "garbage line")
        self.assertEqual(transcripts.render_text_lines(blob, last=1), [lines[-1]])


class RenderExternalTextTest(unittest.TestCase):
    def test_vibe_journal_line_uses_external_renderer(self):
        raw = json.dumps({"sequence": 42, "type": "user_message", "payload": {"text": "hi"}})
        lines = external.render_external_text("vibe", raw + "\n")
        self.assertEqual(len(lines), 1)
        self.assertIn("USER_MESSAGE", lines[0])

    def test_console_envelope_line_uses_transcripts_renderer(self):
        raw = json.dumps(_update("usage_update", used=1, size=2))
        lines = external.render_external_text("vibe", raw + "\n")
        self.assertIn("USAGE used=1/2", lines[0])

    def test_codex_rollout_line(self):
        raw = json.dumps({"timestamp": "2026-12-05T14:10:43.000Z", "type": "response_item",
                          "payload": {"kind": "message"}})
        lines = external.render_external_text("codex", raw)
        self.assertIn("RESPONSE_ITEM", lines[0])


class _StubStore:
    """Minimal stand-in for Store: _refresh_tail only needs directory + steps."""

    def __init__(self, directory):
        self.directory = Path(directory)

    def steps(self, run_id):
        return [{"name": "plan", "current_attempt": 1}]


class MonitorTailHumanReadableTest(unittest.TestCase):
    """The GUI live tail receives rendered lines, not raw JSON (v1.12)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tail-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))
        self.model = monitor.MonitorModel(Path(self.tmp), autostart=False)
        self.addCleanup(self.model.stop)
        self.path = transcripts.transcript_path(self.model.workspace, "r1", "plan", 1)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        records = [
            _update("usage_update", used=55245, size=400000),
            _rec(seq=3, dir="stderr", level="warn", payload="deprecated config"),
        ]
        self.path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")

    def _drain(self):
        messages = []
        while True:
            try:
                messages.append(self.model._tail_out.get_nowait())
            except Exception:
                return messages

    def test_reset_sends_rendered_lines(self):
        self.model._refresh_tail(_StubStore(self.tmp), {"mode": "run", "run": "r1", "step": "plan"}, [])
        messages = self._drain()
        self.assertEqual([m["kind"] for m in messages], ["reset"])
        lines = messages[0]["lines"]
        self.assertTrue(any("USAGE used=55245/400000" in line for line in lines))
        self.assertTrue(any(line == "14:10:43 <- WARN deprecated config" for line in lines))
        self.assertFalse(any(line.lstrip().startswith("{") for line in lines))
        # stderr diagnostics are still extracted from the raw lines
        self.assertEqual(self.model._diagnostics[-1]["message"], "deprecated config")

    def test_append_sends_rendered_delta(self):
        request = {"mode": "run", "run": "r1", "step": "plan"}
        self.model._refresh_tail(_StubStore(self.tmp), request, [])
        self._drain()
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(_update("agent_message_chunk", text="streamed hello")) + "\n")
        self.model._refresh_tail(_StubStore(self.tmp), request, [])
        messages = [m for m in self._drain() if m["kind"] == "append"]
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["lines"], ["14:10:43 <- session/update  AGENT streamed hello"])


if __name__ == "__main__":
    unittest.main()
