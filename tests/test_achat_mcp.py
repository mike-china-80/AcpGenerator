"""The MCP server over stdio: four read tools, gated mutations, the frame cap.

Headless by construction: every test drives ``mcp.serve`` or
``mcp.handle_request`` with :class:`io.StringIO` streams, so no subprocess, no
socket and no terminal is involved. The rules proven here are the plan's R19,
R20 and R27.

- The handshake answers protocol version ``2025-06-18`` with the ``tools``
  capability, ``notifications/initialized`` answers nothing, and ``tools/list``
  publishes seven tools whose ``token`` property is *optional* - that is what
  makes an ungated mutation a refusal instead of a ``-32602`` schema failure.
- A read tool round trip honours the reader boundary: a read-only store, no
  recovery, and the ``Permissions: <verdict>`` line in the ``status`` payload.
- A tokenless ``stop`` returns ``isError: true`` carrying the CLI's refusal
  sentence and never constructs a store, so the run is left untouched; a valid
  token applies the mutation and the token is consumed.
- The protocol codes are bounded: ``-32602`` for an unknown tool, non-object
  arguments or an enum violation; ``-32601`` for an unknown method; ``-32700``
  for a parse error and for an oversize frame; ``-32603`` with one fixed text
  that never interpolates the exception. No reply ever carries an exception
  class name or a local path.
- An oversize frame is refused once and the next frame is still answered, so
  the process stays alive.

Every state root is a fresh temporary directory seeded through
``tests/support/seed.py``, which drives the product writer: nothing is written
into the repository tree and no test depends on ``/tmp`` being the root.
"""

import io
import json
import shutil
import unittest
from unittest import mock

import support.seed as seed
from achat import errors
from achat.monitoring import mcp, record, state, tokens, views

NO_TOKEN_REASON = "no valid, unused, unexpired operator token"
BANNED_IN_REPLY = (
    "Traceback",
    "Exception",
    "Error:",
    "sqlite3",
    "state.sqlite3",
    ".sqlite3",
    "/tmp/",
)


def request(identifier, method, params=None):
    """One JSON-RPC request message."""

    message = {"jsonrpc": "2.0", "id": identifier, "method": method}
    if params is not None:
        message["params"] = params
    return message


def notification(method):
    """One JSON-RPC notification: no id, so no reply is allowed."""

    return {"jsonrpc": "2.0", "method": method}


def call(identifier, name, arguments):
    """One ``tools/call`` message."""

    return request(identifier, "tools/call", {"name": name, "arguments": arguments})


def tool_text(reply):
    """The text of a single-content tool result."""

    return reply["result"]["content"][0]["text"]


def strings(value):
    """Every string inside a reply, so a leak scan can look at all of them."""

    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [found for item in value.values() for found in strings(item)]
    if isinstance(value, list):
        return [found for item in value for found in strings(item)]
    return []


class SeededCase(unittest.TestCase):
    """One fresh, seeded state root per test, removed afterwards."""

    def setUp(self):
        self.root = seed.new_root()
        self.addCleanup(shutil.rmtree, str(self.root), True)
        self.run_id = seed.seed_run(self.root)

    def serve(self, text):
        """Drive the stdio loop over one script and return its decoded replies."""

        out = io.StringIO()
        code = mcp.serve(self.root, stdin=io.StringIO(text), stdout=out)
        return code, [json.loads(line) for line in out.getvalue().splitlines()]

    def script(self, *messages):
        """Serialize messages as newline-delimited frames."""

        return "".join(json.dumps(message) + "\n" for message in messages)

    def issue(self, action, step=None):
        """A real single-use token for this run, issued through the product writer."""

        with record.store_factory(self.root) as store:
            return tokens.issue(store, self.run_id, action, step=step)

    def stored_run(self):
        with record.store_factory(self.root, read_only=True) as store:
            return store.run(self.run_id)


class HandshakeTests(SeededCase):
    """``initialize``, the notification, ``ping`` and the published tool list."""

    def test_initialize_answers_the_protocol_version_and_the_tools_capability(self):
        reply = mcp.handle_request(request(1, "initialize", {}), self.root)
        self.assertEqual(reply["jsonrpc"], "2.0")
        self.assertEqual(reply["id"], 1)
        result = reply["result"]
        self.assertEqual(result["protocolVersion"], "2025-06-18")
        self.assertEqual(result["serverInfo"]["name"], "achat")
        self.assertIn("tools", result["capabilities"])

    def test_initialized_notification_is_never_answered(self):
        self.assertIsNone(mcp.handle_request(notification("notifications/initialized"), self.root))

    def test_ping_answers_an_empty_result(self):
        reply = mcp.handle_request(request(2, "ping"), self.root)
        self.assertEqual(reply["result"], {})

    def test_tools_list_publishes_the_seven_tools(self):
        reply = mcp.handle_request(request(3, "tools/list"), self.root)
        tools = reply["result"]["tools"]
        names = [tool["name"] for tool in tools]
        self.assertEqual(
            set(names),
            {"runs_list", "status", "show", "transcript", "stop", "resume", "retry"},
        )
        self.assertEqual(len(names), len(set(names)))
        for tool in tools:
            with self.subTest(tool=tool["name"]):
                self.assertTrue(tool["description"].strip())
                schema = tool["inputSchema"]
                self.assertEqual(schema["type"], "object")
                self.assertIn("properties", schema)
                for name in schema["required"]:
                    self.assertIn(name, schema["properties"])

    def test_every_tool_but_runs_list_requires_a_run(self):
        tools = {
            tool["name"]: tool["inputSchema"]
            for tool in mcp.handle_request(request(4, "tools/list"), self.root)["result"]["tools"]
        }
        self.assertEqual(tools["runs_list"]["required"], [])
        for name in ("status", "show", "transcript", "stop", "resume", "retry"):
            with self.subTest(tool=name):
                self.assertIn("run", tools[name]["required"])

    def test_step_is_required_where_it_applies_and_never_elsewhere(self):
        tools = {
            tool["name"]: tool["inputSchema"]
            for tool in mcp.handle_request(request(5, "tools/list"), self.root)["result"]["tools"]
        }
        for name in ("show", "retry"):
            with self.subTest(tool=name):
                self.assertIn("step", tools[name]["required"])
        self.assertIn("step", tools["transcript"]["properties"])
        self.assertNotIn("step", tools["transcript"]["required"])
        for name in ("stop", "resume"):
            with self.subTest(tool=name):
                self.assertNotIn("step", tools[name]["properties"])

    def test_the_token_property_is_optional_on_every_mutating_tool(self):
        tools = {
            tool["name"]: tool["inputSchema"]
            for tool in mcp.handle_request(request(6, "tools/list"), self.root)["result"]["tools"]
        }
        for name in ("stop", "resume", "retry"):
            with self.subTest(tool=name):
                self.assertIn("token", tools[name]["properties"])
                self.assertNotIn("token", tools[name]["required"])

    def test_the_read_tools_declare_the_optional_selection_properties(self):
        tools = {
            tool["name"]: tool["inputSchema"]
            for tool in mcp.handle_request(request(7, "tools/list"), self.root)["result"]["tools"]
        }
        self.assertIn("ordinal", tools["show"]["properties"])
        for name in ("ordinal", "raw", "last"):
            with self.subTest(property=name):
                self.assertIn(name, tools["transcript"]["properties"])

    def test_a_message_without_an_id_is_not_answered(self):
        self.assertIsNone(mcp.handle_request(notification("ping"), self.root))


class ReadToolTests(SeededCase):
    """The four read tools, inside the reader boundary and never recovering."""

    def test_runs_list_round_trip(self):
        reply = mcp.handle_request(call(1, "runs_list", {}), self.root)
        self.assertFalse(reply["result"]["isError"])
        text = tool_text(reply)
        self.assertIn(self.run_id, text)
        self.assertIn("buy a kettle", text)

    def test_show_round_trip(self):
        seed.seed_attempt(self.root, self.run_id, "Fetch", status="passed", result="kettle ordered")
        reply = mcp.handle_request(call(1, "show", {"run": self.run_id, "step": "Fetch"}), self.root)
        self.assertFalse(reply["result"]["isError"])
        text = tool_text(reply)
        self.assertIn("Attempt 1", text)
        self.assertIn("kettle ordered", text)

    def test_transcript_round_trip_is_redacted_at_read(self):
        seed.seed_attempt(
            self.root,
            self.run_id,
            "Fetch",
            status="passed",
            transcript=[{"dir": "out", "text": "hello operator"}],
        )
        reply = mcp.handle_request(
            call(1, "transcript", {"run": self.run_id, "step": "Fetch"}), self.root
        )
        self.assertFalse(reply["result"]["isError"])
        text = tool_text(reply)
        self.assertIn("attempt 1", text)
        self.assertIn("hello operator", text)

    def test_transcript_without_a_step_still_answers(self):
        reply = mcp.handle_request(call(1, "transcript", {"run": self.run_id}), self.root)
        self.assertFalse(reply["result"]["isError"])
        self.assertEqual(tool_text(reply), views.NO_TRANSCRIPTS)

    def test_status_carries_the_permission_verdict(self):
        seed.seed_attempt(self.root, self.run_id, "Fetch", status="passed")
        reply = mcp.handle_request(call(1, "status", {"run": self.run_id}), self.root)
        self.assertFalse(reply["result"]["isError"])
        text = tool_text(reply)
        self.assertIn("Permissions: ", text)
        self.assertIn(state.measure_permissions(self.root), text)

    def test_reads_open_the_store_read_only_and_never_recover(self):
        opened = []
        real = record.store_factory

        def spy(path, **options):
            opened.append(options)
            return real(path, **options)

        with mock.patch.object(record, "store_factory", spy):
            reply = mcp.handle_request(call(1, "status", {"run": self.run_id}), self.root)
        self.assertFalse(reply["result"]["isError"])
        self.assertEqual(len(opened), 1)
        self.assertIs(opened[0]["read_only"], True)
        self.assertIs(opened[0]["allow_recovery"], False)

    def test_runs_list_on_an_absent_root_reports_no_runs_and_creates_nothing(self):
        absent = self.root / "absent"
        reply = mcp.handle_request(call(1, "runs_list", {}), absent)
        self.assertFalse(reply["result"]["isError"])
        self.assertEqual(tool_text(reply), views.NO_RUNS)
        self.assertFalse(absent.exists())

    def test_an_unknown_run_is_a_tool_error(self):
        reply = mcp.handle_request(call(1, "status", {"run": "000000000000"}), self.root)
        self.assertTrue(reply["result"]["isError"])
        self.assertIn("unknown run", tool_text(reply))


class MutationGateTests(SeededCase):
    """A mutation needs a valid token; a refusal happens before any store exists."""

    def test_a_tokenless_stop_is_a_tool_error_with_the_cli_refusal_sentence(self):
        reply = mcp.handle_request(call(1, "stop", {"run": self.run_id}), self.root)
        self.assertNotIn("error", reply)
        self.assertTrue(reply["result"]["isError"])
        text = tool_text(reply)
        self.assertEqual(text.splitlines()[0], errors.refusal("stop").message)
        self.assertEqual(text.splitlines()[0], f"stop not applied: {NO_TOKEN_REASON}.")
        self.assertTrue(text.splitlines()[1].startswith("Next: "))
        self.assertNotIn(self.run_id, text.splitlines()[0])

    def test_a_tokenless_stop_leaves_the_run_untouched(self):
        mcp.handle_request(call(1, "stop", {"run": self.run_id}), self.root)
        self.assertEqual(int(self.stored_run()["stopped"]), 0)
        with record.store_factory(self.root, read_only=True) as store:
            self.assertEqual(store.tokens(self.run_id), [])

    def test_a_tokenless_retry_names_its_step_in_the_refusal(self):
        reply = mcp.handle_request(
            call(1, "retry", {"run": self.run_id, "step": "Fetch"}), self.root
        )
        self.assertTrue(reply["result"]["isError"])
        text = tool_text(reply)
        self.assertEqual(text.splitlines()[0], errors.refusal("retry").message)
        self.assertIn("retry", text.splitlines()[1])
        self.assertIn("Fetch", text.splitlines()[1])

    def test_a_refusal_never_constructs_a_store(self):
        opened = []

        def spy(path, **options):
            opened.append(options)
            raise AssertionError("a refusal must not open the store")

        with mock.patch.object(record, "store_factory", spy):
            reply = mcp.handle_request(call(1, "stop", {"run": self.run_id}), self.root)
        self.assertEqual(opened, [])
        self.assertTrue(reply["result"]["isError"])
        self.assertEqual(tool_text(reply).splitlines()[0], errors.refusal("stop").message)

    def test_a_valid_token_stop_applies_the_mutation(self):
        token = self.issue("stop")
        reply = mcp.handle_request(call(1, "stop", {"run": self.run_id, "token": token}), self.root)
        self.assertFalse(reply["result"]["isError"], tool_text(reply))
        self.assertIn("Stop requested.", tool_text(reply))
        self.assertEqual(int(self.stored_run()["stopped"]), 1)
        with record.store_factory(self.root, read_only=True) as store:
            self.assertEqual(int(store.tokens(self.run_id)[0]["used"]), 1)

    def test_a_valid_token_retry_applies_the_mutation(self):
        token = self.issue("retry", step="Parse")
        reply = mcp.handle_request(
            call(1, "retry", {"run": self.run_id, "step": "Parse", "token": token}), self.root
        )
        self.assertFalse(reply["result"]["isError"], tool_text(reply))
        self.assertIn("Retry scheduled.", tool_text(reply))
        with record.store_factory(self.root, read_only=True) as store:
            self.assertEqual(store.attempt_count(self.run_id, "Parse"), 1)

    def test_a_valid_token_resume_applies_the_mutation(self):
        with record.store_factory(self.root) as store:
            store.request_stop(self.run_id)
        token = self.issue("resume")
        reply = mcp.handle_request(
            call(1, "resume", {"run": self.run_id, "token": token}), self.root
        )
        self.assertFalse(reply["result"]["isError"], tool_text(reply))
        self.assertIn("Resume requested.", tool_text(reply))
        self.assertEqual(int(self.stored_run()["stopped"]), 0)

    def test_a_reused_token_is_refused_with_the_same_sentence(self):
        token = self.issue("stop")
        first = mcp.handle_request(call(1, "stop", {"run": self.run_id, "token": token}), self.root)
        second = mcp.handle_request(call(2, "stop", {"run": self.run_id, "token": token}), self.root)
        self.assertFalse(first["result"]["isError"], tool_text(first))
        self.assertTrue(second["result"]["isError"])
        self.assertEqual(tool_text(second).splitlines()[0], errors.refusal("stop").message)

    def test_an_unknown_token_is_refused_with_the_same_sentence(self):
        reply = mcp.handle_request(
            call(1, "stop", {"run": self.run_id, "token": "not-a-token"}), self.root
        )
        self.assertTrue(reply["result"]["isError"])
        self.assertEqual(tool_text(reply).splitlines()[0], errors.refusal("stop").message)

    def test_a_mutation_over_an_absent_root_does_not_create_it(self):
        absent = self.root / "absent"
        reply = mcp.handle_request(
            call(1, "stop", {"run": self.run_id, "token": "not-a-token"}), absent
        )
        self.assertTrue(reply["result"]["isError"])
        self.assertIn("no run state to control", tool_text(reply))
        self.assertFalse(absent.exists())


class ProtocolErrorTests(SeededCase):
    """The bounded code set, the frame cap and the no-leak rule."""

    def test_unknown_tool_is_invalid_params(self):
        reply = mcp.handle_request(call(1, "stop_everything", {"run": self.run_id}), self.root)
        self.assertNotIn("result", reply)
        self.assertEqual(reply["error"]["code"], mcp.RPC_INVALID_PARAMS)
        self.assertEqual(reply["error"]["message"], mcp.UNKNOWN_TOOL_MESSAGE)

    def test_non_object_arguments_are_invalid_params(self):
        reply = mcp.handle_request(
            request(1, "tools/call", {"name": "status", "arguments": ["run"]}), self.root
        )
        self.assertEqual(reply["error"]["code"], mcp.RPC_INVALID_PARAMS)
        self.assertEqual(reply["error"]["message"], mcp.NON_OBJECT_ARGUMENTS_MESSAGE)

    def test_an_enum_violation_is_invalid_params(self):
        schema = {
            "type": "object",
            "properties": {
                "run": {"type": "string"},
                "mode": {"type": "string", "enum": ["read"]},
            },
            "required": ["run"],
        }
        problems = mcp.argument_problems(schema, {"run": "000000000000", "mode": "write"})
        self.assertEqual([code for code, _ in problems], [mcp.RPC_INVALID_PARAMS])

    def test_a_missing_required_argument_is_a_tool_error(self):
        schema = {
            "type": "object",
            "properties": {"run": {"type": "string"}},
            "required": ["run"],
        }
        self.assertEqual([code for code, _ in mcp.argument_problems(schema, {})], [None])
        reply = mcp.handle_request(call(1, "status", {}), self.root)
        self.assertNotIn("error", reply)
        self.assertTrue(reply["result"]["isError"])
        self.assertIn("the run argument is required.", tool_text(reply))

    def test_an_unknown_property_is_ignored(self):
        reply = mcp.handle_request(
            call(1, "runs_list", {"unexpected": "value"}), self.root
        )
        self.assertFalse(reply["result"]["isError"])

    def test_unknown_method_is_method_not_found(self):
        reply = mcp.handle_request(request(1, "tools/teleport"), self.root)
        self.assertEqual(reply["error"]["code"], mcp.RPC_METHOD_NOT_FOUND)
        self.assertEqual(reply["error"]["message"], mcp.UNKNOWN_METHOD_MESSAGE)

    def test_a_non_object_message_is_an_invalid_request(self):
        reply = mcp.handle_request(["tools/list"], self.root)
        self.assertEqual(reply["error"]["code"], mcp.RPC_INVALID_REQUEST)

    def test_a_parse_error_is_reported_once_and_the_loop_continues(self):
        code, replies = self.serve("{not json\n" + self.script(request(9, "ping")))
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(len(replies), 2)
        self.assertEqual(replies[0]["error"]["code"], mcp.RPC_PARSE_ERROR)
        self.assertIsNone(replies[0]["id"])
        self.assertEqual(replies[1]["result"], {})

    def test_an_oversize_frame_is_refused_once_and_the_loop_stays_alive(self):
        padding = "x" * (mcp.MCP_MAX_FRAME_BYTES + 16)
        huge = json.dumps(request(5, "ping", {"pad": padding}))
        self.assertGreater(len(huge), mcp.MCP_MAX_FRAME_BYTES)
        code, replies = self.serve(huge + "\n" + self.script(call(6, "runs_list", {})))
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(len(replies), 2)
        self.assertEqual(replies[0]["error"]["code"], mcp.RPC_PARSE_ERROR)
        self.assertIn(str(mcp.MCP_MAX_FRAME_BYTES), replies[0]["error"]["message"])
        self.assertFalse(replies[1]["result"]["isError"])
        self.assertIn(self.run_id, tool_text(replies[1]))

    def test_a_frame_of_exactly_the_cap_is_accepted(self):
        message = request(1, "ping", {"pad": ""})
        room = mcp.MCP_MAX_FRAME_BYTES - len(json.dumps(message))
        self.assertGreater(room, 0)
        message["params"]["pad"] = "x" * room
        frame = json.dumps(message)
        self.assertEqual(len(frame), mcp.MCP_MAX_FRAME_BYTES)
        code, replies = self.serve(frame + "\n")
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(replies, [{"jsonrpc": "2.0", "id": 1, "result": {}}])

    def test_an_unexpected_failure_is_a_fixed_internal_error(self):
        def explode(path, **options):
            raise RuntimeError(f"cannot read {self.root} with sqlite3")

        with self.assertLogs("achat", level="ERROR"):
            with mock.patch.object(record, "store_factory", explode):
                reply = mcp.handle_request(call(1, "runs_list", {}), self.root)
        self.assertEqual(reply["error"]["code"], mcp.RPC_INTERNAL_ERROR)
        self.assertEqual(reply["error"]["message"], mcp.INTERNAL_ERROR_MESSAGE)
        rendered = json.dumps(reply)
        self.assertNotIn("RuntimeError", rendered)
        self.assertNotIn(str(self.root), rendered)

    def test_no_reply_carries_an_exception_class_name_or_a_local_path(self):
        seed.seed_attempt(self.root, self.run_id, "Fetch", status="passed", result="kettle ordered")
        script = self.script(
            request(1, "initialize"),
            notification("notifications/initialized"),
            request(2, "tools/list"),
            request(3, "tools/teleport"),
            request(4, "tools/call"),
            call(5, "runs_list", {}),
            call(6, "status", {"run": self.run_id}),
            call(7, "show", {"run": self.run_id, "step": "Fetch"}),
            call(8, "transcript", {"run": self.run_id, "step": "Fetch"}),
            call(9, "stop", {"run": self.run_id}),
            call(10, "retry", {"run": self.run_id, "step": "Fetch"}),
            call(11, "status", {"run": "000000000000"}),
        )
        code, replies = self.serve(script + "{broken\n")
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(len(replies), 12, "one reply per request, none per notification")
        banned = BANNED_IN_REPLY + (str(self.root), self.root.as_posix())
        offenders = [
            text for reply in replies for text in strings(reply)
            if any(pattern in text for pattern in banned)
        ]
        self.assertEqual(offenders, [])
        self.assertEqual(len([reply for reply in replies if "error" in reply]), 3)


if __name__ == "__main__":
    unittest.main()
