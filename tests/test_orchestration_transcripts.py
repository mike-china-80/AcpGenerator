"""The renderer evidence: one format table, six producers, one redaction gate.

``orchestration/transcripts.py`` owns the one text renderer of every transcript
surface - Part A section 5.2 ``R-A-01`` (closed label set, one shape per label)
and ``R-A-03`` (one redaction invariant), section 16.8 ``R-A-02`` (one renderer),
identifier ``v1.15``. The line shapes asserted here are the **frozen format
table** of ``docs/tasks/transcript-renderer.md`` section 4, not a second
statement of them: where a shape and this module disagree, the table wins and
this module is wrong.

The fixtures come from ``support.renderer_fixtures`` and are **stored**, never
captured; that module says why. Three sets exist for properties a captured
transcript could not support: a sentinel secret sitting in a stored file, a
control-byte set that carries ESC and BEL, and the old flat-``text`` record the
withdrawn body reader rendered as an empty ``AGENT``.

Every asserted property carries a planted-violation control in the same class,
because a check that cannot fail is not a check: the sentinel controls redden
when a redaction gate is removed, the control-byte control reddens on the
withdrawn ``clip()``, the reader control reddens on the withdrawn body reader,
the skip-set control reddens when one test is un-skipped, and the sentinel
placement control reddens when the secret moves to a top-level envelope key.

Everything here is pure in-memory plus temporary directories: no ACP server, no
network, no database, no credential.
"""

import ast
import contextlib
import io
import json
import sys
import unittest
import unittest.mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.renderer_fixtures as fixtures  # noqa: E402
from orchestration import external, mcp, monitor, transcripts, views  # noqa: E402
from orchestration.state import Store  # noqa: E402

SENTINEL = fixtures.SENTINEL
ANSI_REMNANT = fixtures.ANSI_REMNANT
WIDTH = transcripts.TRANSCRIPT_WIDTH


def _rec(**kwargs):
    base = {"ts": fixtures.STAMP, "seq": 1, "dir": "in"}
    base.update(kwargs)
    return base


def _update(session_update, **fields):
    update = {"sessionUpdate": session_update}
    update.update(fields)
    return _rec(seq=2, method="session/update", params={"sessionId": "s", "update": update})


def _identity(value):
    """The planted violation of a redaction gate: return the value unchanged."""
    return value


def _carries_control_byte(text):
    """True when `text` carries a byte that breaks the one-physical-line rule."""
    return any(ord(char) < 32 or ord(char) == 127 for char in text)


def _sits_in_a_rendered_field(paths):
    """True when every sentinel path is below `params`, i.e. in a rendered field."""
    return bool(paths) and all(len(path) >= 4 and path[1] == "params" for path in paths)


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
        # Frozen table, `TOOL` row + `R-A-01` (b): status, kind and title each
        # print `-` when absent, and the title falls back to `id=<toolCallId>`
        # before `-`. The withdrawn shape printed `TOOL []` with no kind and no
        # title at all.
        record = _update(
            "tool_call_update",
            toolCallId="call-1",
            content=[{"type": "text", "text": "first output line\nsecond line"}],
        )
        self.assertEqual(
            transcripts.render([record]),
            ["14:10:43 <- session/update  TOOL [-] - id=call-1 -- first output line second line"],
        )

    def test_tool_call_update_status_on_content_tool_call(self):
        # Frozen table, `TOOL` row: the kind prints `-` for a record that carries
        # none, so the assertion is the whole line rather than a substring of it.
        record = _update(
            "tool_call_update",
            toolCallId="call-1",
            content=[{"type": "toolCall", "toolCall": {"title": "Run tests", "status": "completed"}}],
        )
        self.assertEqual(
            transcripts.render([record]),
            ["14:10:43 <- session/update  TOOL [completed] - Run tests"],
        )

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

    def test_usage_update_prints_missing_for_every_absent_counter(self):
        # `R-A-01` (b) / frozen table `USAGE` row: an absent counter prints `-`,
        # never `?` and never the word "None". Planted-violation control for the
        # rewrite of `test_usage_update`: the withdrawn renderer printed `?`.
        record = _update("usage_update", used=55245, size=400000)
        self.assertEqual(
            transcripts.render([record])[0].split("  ")[1],
            "USAGE used=55245/400000 prompt=- completion=- cached=- total=-",
        )
        self.assertNotIn("?", transcripts.render([record])[0])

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
        # `R-A-01` (b): the kind prints `-` between the status and the title.
        record = _update("tool_call_update", toolCallId="call-9", status="completed")
        self.assertEqual(
            transcripts.render([record])[0].split("  ")[1],
            "TOOL [completed] - id=call-9",
        )

    def test_tool_call_update_keeps_id_only_when_no_title_and_no_text(self):
        # Three absent fields in one line: status `-`, kind `-`, title falling
        # back to `id=`. The withdrawn shape printed `TOOL [] -- out`.
        with_text = _update("tool_call_update", toolCallId="call-1",
                            content=[{"type": "text", "text": "out"}])
        self.assertEqual(
            transcripts.render([with_text])[0].split("  ")[1],
            "TOOL [-] - id=call-1 -- out",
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
    """Pre-``v1.15`` line shapes stay byte-identical where the table freezes them."""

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
        # This fixture has no control byte in it, so it pins only the length cap
        # and the ASCII ellipsis. The one-physical-line property is asserted in
        # `ControlByteTest`, on a fixture that *contains* ESC and BEL.
        long_text = "x" * 500
        record = _update("agent_message_chunk", text=long_text)
        line = transcripts.render([record])[0]
        self.assertNotIn("\x1b", line)  # no ANSI escapes (CLI contract)
        self.assertIn("...", line)  # ASCII ellipsis from clip()
        prefix = "14:10:43 <- session/update  AGENT "
        self.assertTrue(line.startswith(prefix))
        self.assertEqual(len(line), len(prefix) + transcripts.MAX_TEXT)

    def test_render_text_line_labels_a_non_json_line_raw(self):
        # Frozen table, `RAW` row: `RAW <clipped text>`, and a bare JSON scalar is
        # an `UPDATE` with no kind (`R-A-01` (d)). The withdrawn renderer passed
        # both through unlabelled.
        self.assertEqual(transcripts.render_text_line("not json at all"), "RAW not json at all")
        self.assertEqual(transcripts.render_text_line("123"), "UPDATE - 123")

    def test_raw_never_prints_a_label_only_line(self):
        self.assertEqual(transcripts.raw_line(""), "RAW -")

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
        self.assertEqual(lines[1], "RAW garbage line")
        self.assertEqual(transcripts.render_text_lines(blob, last=1), [lines[-1]])


class RenderExternalTextTest(unittest.TestCase):
    def test_vibe_journal_line_uses_external_renderer(self):
        # Frozen table section 7: a journal record of the journal's own kind takes
        # the shared `UPDATE` shape at the journal's stamp, never an upper-cased
        # second label family (`R-A-01` (a)).
        raw = json.dumps({"sequence": 42, "type": "user_message", "payload": {"text": "hi"}})
        lines = external.render_external_text("vibe", raw + "\n")
        self.assertEqual(lines, ['42 <- UPDATE user_message {"text": "hi"}'])

    def test_console_envelope_line_uses_transcripts_renderer(self):
        raw = json.dumps(_update("usage_update", used=1, size=2))
        lines = external.render_external_text("vibe", raw + "\n")
        self.assertIn("USAGE used=1/2", lines[0])

    def test_codex_rollout_line(self):
        raw = json.dumps({"timestamp": "2026-12-05T14:10:43.000Z", "type": "response_item",
                          "payload": {"kind": "message"}})
        lines = external.render_external_text("codex", raw)
        self.assertEqual(lines, ['14:10:43 <- UPDATE response_item {"kind": "message"}'])


class _SeededCase(unittest.TestCase):
    """A real run, step and attempt on disk, with one stored transcript in it."""

    entries = None
    extra_lines = ()

    def setUp(self):
        self.fixture = fixtures.seeded_run(fixtures.scratch_directory(self), self.entries,
                                           self.extra_lines)
        self.model = monitor.MonitorModel(self.fixture["directory"], autostart=False)
        self.addCleanup(self.model.stop)

    def store(self):
        store = Store(self.fixture["directory"])
        self.addCleanup(store.close)
        return store

    def request(self):
        return {"mode": "run", "run": self.fixture["run"], "step": self.fixture["step"],
                "attempt": self.fixture["attempt"]}

    def drain(self):
        messages = []
        while True:
            try:
                messages.append(self.model._tail_out.get_nowait())
            except Exception:
                return messages

    def reset_lines(self):
        """Run one refresh on a fresh tail and return the reset message's lines."""
        self.model._refresh_tail(self.store(), self.request(), [])
        resets = [message for message in self.drain() if message["kind"] == "reset"]
        self.assertEqual(len(resets), 1, "a fresh tail must open with exactly one reset")
        return resets[0]["lines"]


class MonitorTailHumanReadableTest(_SeededCase):
    """The GUI live tail receives rendered lines, not raw JSON (`R-A-02`)."""

    entries = [fixtures.session_update("usage_update", seq=1, used=55245, size=400000),
               fixtures.stderr_record("warn", "unrecognized configuration setting", seq=2)]

    def test_reset_sends_rendered_lines(self):
        lines = self.reset_lines()
        self.assertEqual(lines, [
            "14:10:43 <- session/update  USAGE used=55245/400000 prompt=- completion=- cached=- total=-",
            "14:10:43 <- WARN unrecognized configuration setting",
        ])
        self.assertFalse(any(line.lstrip().startswith("{") for line in lines))
        # stderr diagnostics are still extracted from the raw lines
        self.assertEqual(self.model._diagnostics[-1]["message"],
                         "unrecognized configuration setting")

    def test_append_sends_rendered_delta(self):
        self.assertEqual(len(self.reset_lines()), 2)
        with self.fixture["path"].open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(fixtures.session_update(
                "agent_message_chunk", seq=3, text="streamed hello")) + "\n")
        self.model._refresh_tail(self.store(), self.request(), [])
        messages = [message for message in self.drain() if message["kind"] == "append"]
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["lines"],
                         ["14:10:43 <- session/update  AGENT streamed hello"])


class StoredFixtureTest(unittest.TestCase):
    """The fixture is stored data: auditable, reproducible, and never captured."""

    def test_the_stored_set_round_trips_through_json(self):
        # A stored fixture is text a reviewer can read. If a record could not be
        # written and read back unchanged, the fixture would be a capture.
        for line, entry in zip(fixtures.stored_lines(), fixtures.records()):
            self.assertEqual(json.loads(line), entry)

    def test_every_label_of_the_closed_set_is_covered(self):
        lines = transcripts.render(fixtures.records())
        lines.append(transcripts.render_text_line(fixtures.raw_lines()[0]))
        for label in transcripts.LABELS:
            with self.subTest(label=label):
                self.assertTrue(any(label in line.split() for line in lines),
                                f"the stored set renders no {label} line")
        self.assertEqual(set(transcripts.LABELS),
                         {"PROMPT", "AGENT", "THOUGHT", "TOOL", "PERMISSION", "USAGE",
                          "STATUS", "UPDATE", "ERROR", "WARN", "RAW"})

    def test_the_builder_never_captures(self):
        # "Stored, not captured" is a property of the builder's source: a capture
        # call would make the fixture a transcript of one run.
        self.assertEqual(_capture_calls((TESTS_DIR / "support" / "renderer_fixtures.py")
                                        .read_text(encoding="utf-8")), [])
        # Planted violation: the same scan must find a capture call.
        self.assertEqual(_capture_calls("def f(writer):\n    writer.capture('in', 'x')\n"),
                         ["capture"])


def _capture_calls(source):
    """Every `capture`/`capture_stderr` attribute or name in one source text."""
    names = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Attribute) and node.attr in ("capture", "capture_stderr"):
            names.append(node.attr)
        elif isinstance(node, ast.Name) and node.id in ("capture", "capture_stderr"):
            names.append(node.id)
    return names


class SentinelTest(_SeededCase):
    """One reset/delta sentinel, one assertion per path (`R-A-03`)."""

    entries = fixtures.sentinel_records()

    def assert_masked(self, lines):
        self.assertTrue(lines, "the path produced no line, so it cannot be redacting")
        joined = "\n".join(lines)
        self.assertNotIn(SENTINEL, joined, "the renderer printed the stored secret")
        self.assertIn('"api_key": "***REDACTED***"', joined)

    def test_the_tail_reset_path_redacts(self):
        self.assert_masked(self.reset_lines())

    def test_the_tail_delta_path_redacts(self):
        self.reset_lines()
        with self.fixture["path"].open("a", encoding="utf-8") as handle:
            handle.write(fixtures.jsonl(fixtures.sentinel_records()))
        self.model._refresh_tail(self.store(), self.request(), [])
        appended = [message for message in self.drain() if message["kind"] == "append"]
        self.assertEqual(len(appended), 1)
        self.assert_masked(appended[0]["lines"])

    def test_the_cli_path_redacts(self):
        text = views.transcript_text(self.store(), self.fixture["run"], self.fixture["step"],
                                     None, False, None, width=WIDTH)
        self.assert_masked(text.splitlines()[1:])

    def test_the_mcp_text_redacts(self):
        result = mcp._call_tool(str(self.fixture["root"]), "orchestration_transcript",
                                {"run": self.fixture["run"], "step": self.fixture["step"]})
        self.assertFalse(result["isError"])
        self.assert_masked(result["content"][0]["text"].splitlines()[1:])

    def test_the_sentinel_sits_in_a_rendered_field_not_an_envelope_key(self):
        paths = fixtures.sentinel_paths(fixtures.sentinel_records())
        self.assertEqual(len(paths), 1, "the fixture must carry the sentinel exactly once")
        # (record index, "params", "update", "api_key"): below `params`, i.e. in
        # a rendered field of the payload, never on a top-level envelope key.
        self.assertTrue(_sits_in_a_rendered_field(paths))
        self.assertEqual(paths[0][1], "params")
        self.assertEqual(paths[0][-1], "api_key")
        # The record's own keys are the envelope keys; the secret is not one.
        self.assertLessEqual(set(fixtures.sentinel_records()[0]), fixtures.ENVELOPE_KEYS)
        # Planted-violation control: the same predicate rejects a sentinel on a
        # top-level envelope key and one that sits directly under `params`.
        top_level = [_rec(seq=1, method="session/update", api_key=SENTINEL)]
        under_params = [_rec(seq=1, method="session/update", params={"api_key": SENTINEL})]
        for planted in (top_level, under_params):
            with self.subTest(planted=planted):
                self.assertFalse(_sits_in_a_rendered_field(fixtures.sentinel_paths(planted)))


class RedactionPlantedViolationTest(_SeededCase):
    """Meta tests: a redaction gate that stops redacting must redden the property.

    `redact()` recurses through its own module global, so patching
    `transcripts.redact` disables the renderer's gate *and* the recursion of any
    copy still reachable elsewhere. The instruments below are therefore chosen
    per call site: patch the gate that is *not* under test and spy on the one
    that is, and the isolation stays honest. The `monitor`/`views` bindings are
    separate names, so patching one leaves the other working.
    """

    entries = fixtures.sentinel_records()

    def test_the_reset_path_calls_the_gate_on_the_unredacted_record(self):
        # The reset path redacts before rendering (plan section 4.8): the gate
        # sees the record `read_transcript` returned, secret included, and the
        # line it produces is masked.
        calls = []
        original = monitor.redact

        def spy(value):
            calls.append(value)
            return original(value)

        with unittest.mock.patch.object(monitor, "redact", spy):
            lines = self.reset_lines()
        # Two calls in the measured code: one for the stderr diagnostics
        # snapshot (`_refresh_tail`) and one for the lines `_tail_reset`
        # renders. Both see the record `read_transcript` returned, so both are
        # gates and neither is decorative.
        self.assertTrue(calls, "the reset path must redact before it renders")
        for call in calls:
            self.assertIn(SENTINEL, json.dumps(call),
                          "the gate did not see the stored secret, so it masks nothing")
        self.assertNotIn(SENTINEL, "\n".join(lines))

    def test_the_renderer_gate_alone_masks_the_reset_lines(self):
        # Reset path's own gate off, renderer's gate intact: still masked, so
        # neither gate is the only one holding the invariant.
        with unittest.mock.patch.object(monitor, "redact", _identity):
            lines = self.reset_lines()
        self.assertTrue(lines)
        self.assertNotIn(SENTINEL, "\n".join(lines))
        self.assertIn('"api_key": "***REDACTED***"', "\n".join(lines))

    def test_the_reset_property_reddens_when_both_gates_stop_redacting(self):
        with unittest.mock.patch.object(monitor, "redact", _identity), \
                unittest.mock.patch.object(transcripts, "redact", _identity):
            lines = self.reset_lines()
        self.assertEqual(len(lines), 1)
        self.assertIn(SENTINEL, lines[0],
                      "the sentinel property did not redden, so it cannot fail")

    def test_the_delta_property_reddens_without_the_gate(self):
        self.reset_lines()
        with self.fixture["path"].open("a", encoding="utf-8") as handle:
            handle.write(fixtures.jsonl(fixtures.sentinel_records()))
        with unittest.mock.patch.object(transcripts, "redact", _identity):
            self.model._refresh_tail(self.store(), self.request(), [])
            appended = [message for message in self.drain() if message["kind"] == "append"]
        self.assertEqual(len(appended), 1)
        self.assertIn(SENTINEL, appended[0]["lines"][0])

    def test_the_views_gate_is_called_and_the_renderer_gate_alone_still_masks(self):
        # `views.transcript_text` redacts what it reads (`R-A-03`); with its own
        # call disabled the renderer's gate still masks, so the assertion below
        # is not carried by one call site only.
        calls = []
        original = views.redact

        def spy(value):
            calls.append(value)
            return original(value)

        with unittest.mock.patch.object(views, "redact", spy):
            masked = views.transcript_text(self.store(), self.fixture["run"],
                                           self.fixture["step"], None, False, None, width=WIDTH)
        self.assertEqual(len(calls), 1)
        self.assertIn(SENTINEL, json.dumps(calls[0]))
        self.assertNotIn(SENTINEL, masked)
        with unittest.mock.patch.object(views, "redact", _identity):
            still_masked = views.transcript_text(self.store(), self.fixture["run"],
                                                 self.fixture["step"], None, False, None,
                                                 width=WIDTH)
        self.assertNotIn(SENTINEL, still_masked)

    def test_the_cli_and_mcp_text_redden_when_both_gates_stop(self):
        with unittest.mock.patch.object(views, "redact", _identity), \
                unittest.mock.patch.object(transcripts, "redact", _identity):
            leaked = views.transcript_text(self.store(), self.fixture["run"],
                                           self.fixture["step"], None, False, None, width=WIDTH)
            result = mcp._call_tool(str(self.fixture["root"]), "orchestration_transcript",
                                    {"run": self.fixture["run"], "step": self.fixture["step"]})
        self.assertIn(SENTINEL, leaked)
        self.assertIn(SENTINEL, result["content"][0]["text"])

    def test_every_surface_masks_once_the_gates_are_restored(self):
        # The patches above are scoped; the next call must be masked again, so no
        # test can pass by leaving a gate disabled.
        lines = self.reset_lines()
        self.assertIn('"api_key": "***REDACTED***"', "\n".join(lines))
        self.assertNotIn(SENTINEL, "\n".join(lines))


class ControlByteTest(unittest.TestCase):
    """One record is one physical line: no ESC, no BEL, no ANSI remnant."""

    def test_the_fixture_contains_the_bytes_it_asserts_about(self):
        stored = "".join(json.dumps(entry) for entry in fixtures.control_byte_records())
        stored += fixtures.control_byte_raw_line()
        self.assertIn(fixtures.ESC, stored)
        self.assertIn(fixtures.BEL, stored)
        self.assertIn(ANSI_REMNANT, stored)

    def test_no_rendered_line_carries_a_control_byte(self):
        records = fixtures.control_byte_records()
        lines = transcripts.render(records, width=WIDTH) + transcripts.render(records)
        lines += transcripts.render_text_lines(
            "".join(json.dumps(entry) + "\n" for entry in records)
            + fixtures.control_byte_raw_line() + "\n", width=WIDTH)
        self.assertEqual(len(lines), len(records) * 2 + len(records) + 1)
        for line in lines:
            with self.subTest(line=line):
                self.assertNotIn(fixtures.ESC, line)
                self.assertNotIn(fixtures.BEL, line)
                self.assertNotIn(ANSI_REMNANT, line)
                self.assertFalse(_carries_control_byte(line))
                self.assertFalse(line.endswith(" "))
                self.assertTrue(line)

    def test_the_escape_is_removed_whole_and_the_text_survives(self):
        line = transcripts.render([fixtures.control_byte_records()[0]])[0]
        self.assertEqual(line, "14:10:43 <- session/update  AGENT "
                               "colour red bell tab here cr here nl here")

    def test_the_withdrawn_clip_reddens_on_the_same_fixture(self):
        # The planted violation of the one-physical-line property: the withdrawn
        # `clip()` (`" ".join(text.split())`) collapses whitespace only, so the
        # escape sequence, the BEL and the `[31m` remnant all survive it.
        payload = fixtures.control_byte_records()[0]["params"]["update"]["text"]
        withdrawn = " ".join(str(payload).split())
        self.assertIn(ANSI_REMNANT, withdrawn)
        self.assertIn(fixtures.ESC, withdrawn)
        self.assertIn(fixtures.BEL, withdrawn)
        self.assertTrue(_carries_control_byte(withdrawn))
        # The current renderer, on the same bytes, carries none of them.
        current = transcripts.clip(payload)
        self.assertNotIn(ANSI_REMNANT, current)
        self.assertFalse(_carries_control_byte(current))


class ReaderCompletionTest(unittest.TestCase):
    """The body reader reads `text` or the ACP `content` shape (`R-A-01`)."""

    def test_the_content_only_item_renders_its_body(self):
        record = fixtures.item_completed(fixtures.flat_text_item())
        self.assertEqual(
            transcripts.render([record]),
            ["14:10:43 <- item/completed  AGENT the body the flat reader never saw"],
        )

    def test_the_old_flat_text_fixture_renders_an_empty_agent_for_the_withdrawn_reader(self):
        # Planted violation: the withdrawn reader read `item["text"]` and nothing
        # else (`_render_item` at `b2bfd7f`), so the same stored record produced a
        # label with no body. Pinning both sides is what makes the reader
        # completion a check rather than a claim.
        item = fixtures.flat_text_item()
        withdrawn = f"AGENT {transcripts.clip(item.get('text', ''))}"
        self.assertEqual(withdrawn, "AGENT ")
        self.assertTrue(withdrawn.endswith(" "), "the withdrawn line was trailing-spaced")
        self.assertNotIn("body", withdrawn)
        current = transcripts.render([fixtures.item_completed(item)])[0]
        self.assertIn("AGENT the body the flat reader never saw", current)
        self.assertFalse(current.endswith(" "))


class SixProducerEqualityTest(_SeededCase):
    """`R-A-02`: six producers, one record set, one width, byte-identical lines.

    The set is the stored fixture of `support.renderer_fixtures`: 17 records, one
    per row of the frozen table, with the two `USAGE` forms and both stderr
    forms included.
    """

    entries = fixtures.records()

    def _follow_first_window(self, store):
        """The first window `transcript --follow` prints, before it starts polling."""
        buffer = io.StringIO()

        def stop(_seconds):
            raise KeyboardInterrupt

        with contextlib.redirect_stdout(buffer):
            with self.assertRaises(KeyboardInterrupt):
                views.follow_transcript(store, self.fixture["run"], self.fixture["step"],
                                        None, len(fixtures.records()), width=WIDTH,
                                        poll=0.01, sleep=stop)
        return buffer.getvalue().splitlines()[1:]

    def test_six_producers_agree_on_one_stored_set_at_equal_width(self):
        store = self.store()
        records = fixtures.records()
        stored = fixtures.stored_lines(records)
        produced = {
            "views.transcript_text": views.transcript_text(
                store, self.fixture["run"], self.fixture["step"], None, False, None,
                width=WIDTH).splitlines()[1:],
            "transcripts.render": transcripts.render(records, width=WIDTH),
            "transcripts.render_text_line": [transcripts.render_text_line(line, WIDTH)
                                             for line in stored],
            "views.follow_transcript": self._follow_first_window(store),
            "external.render_external_text": external.render_external_text(
                "vibe", fixtures.jsonl(records), width=WIDTH),
            "the tail queue": self.reset_lines(),
        }
        # A shared-wrong renderer cannot pass: the expected line of one record is
        # asserted literally here, and every shape is asserted in the classes
        # above. An empty producer cannot pass either: the expected count is the
        # record count.
        expected = transcripts.render(records, width=WIDTH)
        self.assertEqual(len(expected), len(records))
        self.assertIn("14:10:43 <- session/update  TOOL [in_progress] execute "
                      "Starting team_lead -- first output line", expected)
        for name, lines in produced.items():
            with self.subTest(producer=name):
                self.assertEqual(len(lines), len(records))
                self.assertEqual(lines, expected)


SKIPPED_TESTS = frozenset({
    ("test_achat_confirm.ConfirmationOnATerminalTests."
     "test_a_negative_or_empty_answer_cancels_identically_for_every_verb",
     "the pty harness needs a POSIX pseudo-terminal"),
    ("test_achat_confirm.ConfirmationOnATerminalTests."
     "test_yes_applies_a_retry_and_audits_the_ordinal_it_created",
     "the pty harness needs a POSIX pseudo-terminal"),
    ("test_achat_confirm.ConfirmationOnATerminalTests."
     "test_yes_applies_the_stop_after_the_scope_was_echoed",
     "the pty harness needs a POSIX pseudo-terminal"),
    ("test_achat_confirm.InteractiveGateTests.test_a_terminal_on_stdout_only_is_not_enough",
     "the pty harness needs a POSIX pseudo-terminal"),
    ("test_achat_confirm.InteractiveGateTests.test_rotation_refuses_confirm_on_a_terminal_too",
     "the pty harness needs a POSIX pseudo-terminal"),
    ("test_achat_exitcodes.UnreadableStoreTests.test_a_mode_zero_database_is_one_error_line",
     "a Windows interpreter cannot deny read access to a 0000 file"),
    ("test_achat_state.PermissionTests.test_a_root_that_cannot_be_probed_is_unmeasured",
     "a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition"),
    ("test_achat_state.PermissionTests.test_a_transcript_that_grants_group_access_is_degraded",
     "a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition"),
    ("test_achat_state.PermissionTests.test_an_absent_root_is_unmeasured",
     "a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition"),
    ("test_achat_state.PermissionTests.test_an_owner_only_root_is_enforced",
     "a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition"),
    ("test_achat_token_surface.TokenChannelTests."
     "test_stop_with_a_valid_token_on_a_terminal_never_prompts",
     "the pty harness needs a POSIX pseudo-terminal"),
})

DECLARED_SKIP_COUNT = 11

SKIPPED_TESTS_REASON = dict(SKIPPED_TESTS)

MEASURE_COMMAND = ('cd tests && ../.venv/Scripts/python.exe -B -m unittest discover '
                   '-s . -p "test_*.py" -t . -v 2>&1')


def _iter_cases(suite):
    """Every `TestCase` in a suite, in load order."""
    for entry in suite:
        if isinstance(entry, unittest.TestSuite):
            yield from _iter_cases(entry)
        else:
            yield entry


def _skip_reason(case):
    """The reason unittest would skip `case` at load time, or None.

    `unittest.skip*` marks the class or the test function, and the class marker
    wins in `TestCase.run`; this mirrors that order. A `self.skipTest()` call
    inside a test body is only observable by running the test, which is why the
    measured set is cross-checked against the discovery run's `skipped=` count
    in `docs/tasks/transcript-evidence.md`.
    """
    marker = getattr(type(case), "__unittest_skip__", False)
    if marker:
        return getattr(type(case), "__unittest_skip_why__", "")
    function = vars(type(case)).get(case._testMethodName)
    if getattr(function, "__unittest_skip__", False):
        return getattr(function, "__unittest_skip_why__", "")
    return None


def _measured_skips(cases):
    """The measured skip set: `(test id, reason)` for every skipped case."""
    return frozenset((case.id(), _skip_reason(case)) for case in cases
                     if _skip_reason(case) is not None)


class SkipSetTest(unittest.TestCase):
    """The skip set is asserted by set equality, not stated in prose.

    Measured on win64 CPython 3.14.7 with
    `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p
    "test_*.py" -t . -v 2>&1` (grep the `skipped` lines): **11** skipped tests,
    eleven distinct ids and three distinct reasons. The discovery run reports
    `skipped=11` in its summary line as well, which cross-checks the load-time
    measurement below. The declared constant is a pin, not a quotation: the task
    that adds or removes a skip re-measures it, and until then this test reddens.
    """

    def test_the_declared_set_is_the_measured_set(self):
        measured = _measured_skips(_iter_cases(
            unittest.TestLoader().discover(str(TESTS_DIR), pattern="test_*.py",
                                           top_level_dir=str(TESTS_DIR))))
        self.assertEqual(sorted(measured), sorted(SKIPPED_TESTS),
                         f"the skip set changed; re-measure with: {MEASURE_COMMAND}")

    def test_the_declared_count_is_the_declared_set(self):
        self.assertEqual(len(SKIPPED_TESTS), DECLARED_SKIP_COUNT)
        self.assertEqual(len({test_id for test_id, _ in SKIPPED_TESTS}),
                         DECLARED_SKIP_COUNT)
        self.assertEqual(len({reason for _, reason in SKIPPED_TESTS}), 3)

    def test_un_skipping_one_test_reddens_the_set_equality(self):
        # The control the plan requires: un-mark one really-skipped test and the
        # same gate must redden. Nothing is edited on disk - the marker is
        # patched for the duration of this test and restored on exit - and the
        # test body is never run, so no terminal is needed.
        cases = list(_iter_cases(unittest.TestLoader().discover(
            str(TESTS_DIR), pattern="test_*.py", top_level_dir=str(TESTS_DIR))))
        skipped = [case for case in cases if _skip_reason(case) is not None]
        self.assertEqual(len(skipped), DECLARED_SKIP_COUNT)
        target = skipped[0]
        function = vars(type(target))[target._testMethodName]
        with unittest.mock.patch.object(function, "__unittest_skip__", False):
            self.assertIsNone(_skip_reason(target))
            perturbed = _measured_skips(cases)
        self.assertEqual(perturbed, SKIPPED_TESTS - {(target.id(), SKIPPED_TESTS_REASON[target.id()])})
        self.assertNotEqual(perturbed, SKIPPED_TESTS)
        self.assertEqual(_skip_reason(target),
                         SKIPPED_TESTS_REASON[target.id()],
                         "the marker must come back when the patch exits")


class MaskTokenCutTest(unittest.TestCase):
    """The masked form is one token: nothing prints it in the clear or in halves.

    Four defects measured at the base, one per surface: `raw_line` clipped a
    stored line without masking it, shape 8's left `\\b` anchor kept a key that
    follows a word character in the clear, `clip()` cut the masked form at 197
    columns, and `fit()` cut it as well - so the one text every surface prints
    could read `***REDACT...` or `***REDACTED**`. The two `--raw` arms of `views`
    and `external` printed a stored line with neither gate. Each test below
    measures one of those, and each one reddens if the rule it asserts is
    withdrawn (`R-A-03`, plan section 7).
    """

    def test_raw_line_masks_its_payload(self):
        line = transcripts.raw_line("x " + fixtures.MASK_TOKEN)
        self.assertNotIn("sk-", line, "the RAW shape printed the key in the clear")
        self.assertEqual(line, "RAW x " + transcripts.REDACTED)
        # Same payload through the funnel every surface reaches (`render_stream`,
        # `render_text_line`, `external.render_external`, the monitoring tail): a
        # stored line that is not JSON is where the leak was widest.
        self.assertNotIn("sk-", transcripts.render_text_line("x " + fixtures.MASK_TOKEN))
        self.assertNotIn("sk-", transcripts.render_stream([{"raw": "x " + fixtures.MASK_TOKEN}])[0])

    def test_shape_eight_masks_without_a_left_delimiter(self):
        # Shape 8 with a left `\b` anchor kept this value in the clear while the
        # same key after a space was masked, which is the shape of a rule that
        # masks less than the norm requires.
        self.assertEqual(transcripts.redact_text("pad" + fixtures.MASK_TOKEN),
                         "pad" + transcripts.REDACTED)

    def test_the_prose_side_effect_of_shape_eight_is_fail_closed(self):
        # Without the left anchor the rule also masks a prose word that carries a
        # provider prefix. That is fail-closed - masking more, never less - and it
        # is pinned here rather than left implicit. Measured on the plan's own
        # word: the leftmost match starts at the `sk-` inside `task`, so the
        # masked form keeps only `ta`; the plan's illustrative
        # `task-sk***REDACTED***` names no `sk-` position that word carries
        # (`task-sketchbook` is `task` + `sketchbook`).
        self.assertEqual(transcripts.redact_text("task-sketchbook"), "ta" + transcripts.REDACTED)
        # Still a shape, not a catch-all: a bare prefix in prose stays readable.
        self.assertEqual(transcripts.redact_text("keeps the sk- prefix in prose"),
                         "keeps the sk- prefix in prose")

    def test_clip_never_splits_the_mask_token_and_the_cap_stays_exact(self):
        clipped = transcripts.clip(transcripts.redact_text("x" * 187 + " " + fixtures.MASK_TOKEN))
        self.assertEqual(clipped, "x" * 183 + "..." + transcripts.REDACTED)
        self.assertEqual(len(clipped), transcripts.MAX_TEXT)
        # The cap is exact with and without a masked value, and a value that fits
        # is returned whole rather than shortened.
        self.assertEqual(len(transcripts.clip("x" * 500)), transcripts.MAX_TEXT)
        self.assertEqual(transcripts.clip(transcripts.REDACTED), transcripts.REDACTED)

    def test_fit_never_splits_the_mask_token_at_eighty_columns(self):
        line = transcripts.fit("14:10:43 <- RAW " + "z" * 48 + transcripts.REDACTED + " tail",
                               transcripts.TRANSCRIPT_WIDTH)
        self.assertIn(transcripts.REDACTED, line, "fit cut the masked value in half")
        self.assertNotIn(transcripts.REDACTED[:11] + "...", line)
        self.assertEqual(len(line), transcripts.TRANSCRIPT_WIDTH)

    def test_fit_never_splits_the_mask_token_at_one_hundred_and_twenty(self):
        # No declared preserved token, so the head alone fills the budget and the
        # line is returned whole: the masked value survives because nothing is
        # cut, and a `fit` that cut at the width regardless would redden here.
        line = "x" * 120 + " " + transcripts.REDACTED
        self.assertEqual(transcripts.fit(line, 120), line)
        # The measured control: a line that *does* carry a clippable detail, at the
        # same width, takes the straddling path - the token prints whole after the
        # ellipsis instead of being cut at column 120.
        detail = transcripts.fit("14:10:43 <- RAW " + "z" * 99 + transcripts.REDACTED + " tail",
                                 120)
        self.assertIn(transcripts.REDACTED, detail, "fit cut the masked value in half")
        self.assertEqual(len(detail), 120)

    def test_each_raw_surface_masks_its_stored_line(self):
        # One stored file, two `--raw` surfaces, one planted key. `views` prints
        # the stored line of the unparsable entry as it stands, and `external`
        # prints the stored line of the record its reader built; the external
        # read stage's own gate is disabled, so what these two assertions measure
        # is the gate each surface applies itself.
        record_line, unparsable_line = fixtures.mask_token_lines()
        fixture = fixtures.seeded_run(fixtures.scratch_directory(self), None,
                                      (record_line, unparsable_line))
        store = Store(fixture["directory"])
        self.addCleanup(store.close)
        home = fixtures.scratch_directory(self)
        journal = home / ".vibe" / "logs" / "session" / "unified" / "mask-token-session" / "journal"
        journal.mkdir(parents=True)
        (journal / "0001.jsonl").write_text(record_line + "\n", encoding="utf-8")
        surfaces = {
            "views --raw": views.transcript_text(store, fixture["run"], fixture["step"],
                                                 None, True, None),
        }
        with unittest.mock.patch.object(external, "redact", _identity):
            surfaces["external --raw"] = external.external_text(
                "vibe", "mask-token-session", True, None, home=home)
        for name, text in surfaces.items():
            with self.subTest(surface=name):
                self.assertNotIn("sk-", text, f"{name} printed the stored key in the clear")
                self.assertIn(transcripts.REDACTED, text, f"{name} printed nothing masked")


if __name__ == "__main__":
    unittest.main()
