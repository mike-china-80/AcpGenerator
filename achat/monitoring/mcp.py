"""The MCP server: JSON-RPC 2.0 over newline-delimited stdio, and nothing else.

Four read tools (``runs_list``, ``status``, ``show``, ``transcript``) and three
mutating ones (``stop``, ``resume``, ``retry``). The invariant is that no
mutation leaves this module without an operator token: ``token`` is an
*optional* schema property on purpose, so an ungated mutation comes back as
``isError: true`` carrying the CLI's refusal sentence rather than as a ``-32602``
schema failure, and :func:`achat.monitoring.tokens.preflight` runs before any
store is constructed. There is no confirmation channel here: the ``D-1``
challenge needs a terminal and a model host is not one.

Reads open ``record.store_factory(root, read_only=True, allow_recovery=False)``,
so the server never recovers a hot journal and never writes. This module imports
no ``sqlite3``, contains no write statement and takes no run lock, which is what
keeps it inside the reader boundary the static scan enforces. ``status`` carries
the ``Permissions: <verdict>`` line of :func:`achat.monitoring.state.measure_permissions`,
decided by ``stat`` alone.

The error codes are bounded: ``-32700`` for a frame that cannot be read or
decoded, including one over the 1 MiB cap; ``-32600`` for a message that is not
a JSON-RPC object; ``-32601`` for an unknown method; ``-32602`` only for an
unknown tool, non-object arguments or a value outside a declared enum; and
``-32603`` with one fixed text that never interpolates an exception. A tool that
fails after validation is a tool result with ``isError: true``, not a protocol
error, so the host shows the failure instead of rejecting the call. A message
without an ``id`` is a notification: it is never answered, and - because every
tool call a host makes carries an ``id`` - it is not executed either.
"""

from datetime import datetime, timezone
import json
import logging
import sys

from .. import LOGGER_NAME, __version__, errors
from . import record, state, tokens, views

MCP_MAX_FRAME_BYTES = 1_048_576
PROTOCOL_VERSION = "2025-06-18"
SERVER_NAME = "achat"

RPC_INVALID_REQUEST = -32600
RPC_METHOD_NOT_FOUND = -32601
RPC_INVALID_PARAMS = -32602
RPC_INTERNAL_ERROR = -32603
RPC_PARSE_ERROR = -32700

PARSE_ERROR_MESSAGE = "the request frame is not valid JSON."
OVERSIZE_MESSAGE = f"the request frame exceeds {MCP_MAX_FRAME_BYTES} bytes and was not read."
INVALID_REQUEST_MESSAGE = "the message is not a JSON-RPC object."
UNKNOWN_METHOD_MESSAGE = "the requested method is not supported."
UNKNOWN_TOOL_MESSAGE = "the requested tool is not supported."
INVALID_PARAMS_MESSAGE = "the tool call must be an object carrying a name."
NON_OBJECT_ARGUMENTS_MESSAGE = "the tool arguments must be an object."
INTERNAL_ERROR_MESSAGE = "the request failed; the log in the state root has the cause."

NO_TOKEN_NEXT = (
    "Next: ask the operator for a single-use token for {scope} "
    "(achat issue-token), then repeat this call with the token argument."
)
MUTATION_MESSAGES = {
    "stop": "Stop requested.",
    "resume": "Resume requested.",
    "retry": "Retry scheduled.",
}

RUN_PROPERTY = {
    "type": "string",
    "description": "The run id, as runs_list prints it.",
}
STEP_PROPERTY = {
    "type": "string",
    "description": "The step name of that run.",
}
ORDINAL_PROPERTY = {
    "type": "integer",
    "minimum": 1,
    "description": "Only this attempt ordinal.",
}
RAW_PROPERTY = {
    "type": "boolean",
    "description": "The stored redacted JSONL, one record per line.",
}
LAST_PROPERTY = {
    "type": "integer",
    "minimum": 1,
    "description": "Only the last N records.",
}
TOKEN_PROPERTY = {
    "type": "string",
    "description": "A single-use token from achat issue-token; MCP never confirms.",
}

logger = logging.getLogger(LOGGER_NAME)


def _object_schema(properties, required=()):
    """One tool's input schema; an undeclared property is ignored, never refused."""

    return {
        "type": "object",
        "properties": properties,
        "required": list(required),
        "additionalProperties": True,
    }


TOOLS = {
    "runs_list": {
        "name": "runs_list",
        "description": "List every run: id, kind, intention and creation time. Read-only.",
        "inputSchema": _object_schema({}),
        "mutating": False,
    },
    "status": {
        "name": "status",
        "description": "One run's state, its steps and the permission verdict. Read-only.",
        "inputSchema": _object_schema({"run": RUN_PROPERTY}, ("run",)),
        "mutating": False,
    },
    "show": {
        "name": "show",
        "description": "Every attempt of one step, with its transcript state and result. Read-only.",
        "inputSchema": _object_schema(
            {"run": RUN_PROPERTY, "step": STEP_PROPERTY, "ordinal": ORDINAL_PROPERTY},
            ("run", "step"),
        ),
        "mutating": False,
    },
    "transcript": {
        "name": "transcript",
        "description": "The captured, redacted timeline of one attempt. Read-only.",
        "inputSchema": _object_schema(
            {
                "run": RUN_PROPERTY,
                "step": STEP_PROPERTY,
                "ordinal": ORDINAL_PROPERTY,
                "raw": RAW_PROPERTY,
                "last": LAST_PROPERTY,
            },
            ("run",),
        ),
        "mutating": False,
    },
    "stop": {
        "name": "stop",
        "description": "Ask a run's worker to stop at its next milestone. Needs a token.",
        "inputSchema": _object_schema({"run": RUN_PROPERTY, "token": TOKEN_PROPERTY}, ("run",)),
        "mutating": True,
    },
    "resume": {
        "name": "resume",
        "description": "Resume a stopped run at its first unfinished step. Needs a token.",
        "inputSchema": _object_schema({"run": RUN_PROPERTY, "token": TOKEN_PROPERTY}, ("run",)),
        "mutating": True,
    },
    "retry": {
        "name": "retry",
        "description": "Retry one step as a new attempt. Needs a token.",
        "inputSchema": _object_schema(
            {"run": RUN_PROPERTY, "step": STEP_PROPERTY, "token": TOKEN_PROPERTY},
            ("run", "step"),
        ),
        "mutating": True,
    },
}


def argument_problems(schema, arguments):
    """The schema violations of one call, each as ``(rpc_code, message)``.

    Only a value outside a declared ``enum`` is an invalid-params failure
    (``-32602``). A missing required argument and a wrong type report ``None``
    instead, because they are tool errors: the host must see them as
    ``isError: true`` rather than as a rejected call, which is also what keeps a
    tokenless mutation a refusal instead of a schema failure.
    """

    problems = []
    for name in schema.get("required", ()):
        if name not in arguments:
            problems.append((None, f"the {name} argument is required."))
    for name, value in arguments.items():
        rule = schema.get("properties", {}).get(name)
        if rule is None:
            continue
        allowed = rule.get("enum")
        if allowed is not None and value not in allowed:
            problems.append(
                (RPC_INVALID_PARAMS, f"the {name} argument must be one of {', '.join(allowed)}.")
            )
        elif not _matches_type(rule.get("type"), value):
            problems.append((None, f"the {name} argument has the wrong type."))
    return problems


def _matches_type(declared, value):
    """True when ``value`` fits the JSON type a schema declares."""

    if declared == "string":
        return isinstance(value, str)
    if declared == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if declared == "boolean":
        return isinstance(value, bool)
    if declared == "object":
        return isinstance(value, dict)
    if declared == "array":
        return isinstance(value, list)
    return True


def _result_response(identifier, result):
    return {"jsonrpc": "2.0", "id": identifier, "result": result}


def _error_response(identifier, code, message):
    return {"jsonrpc": "2.0", "id": identifier, "error": {"code": code, "message": message}}


def _tool_result(text, is_error):
    return {"content": [{"type": "text", "text": text}], "isError": bool(is_error)}


def _tool_error(text):
    return _tool_result(text, True)


def _initialize_result():
    """The handshake: the protocol version, the server identity, the tools capability."""

    return {
        "protocolVersion": PROTOCOL_VERSION,
        "serverInfo": {"name": SERVER_NAME, "version": __version__},
        "capabilities": {"tools": {}},
    }


def _tool_list():
    """The published tool descriptors, in a deterministic order."""

    return [
        {
            "name": tool["name"],
            "description": tool["description"],
            "inputSchema": tool["inputSchema"],
        }
        for tool in TOOLS.values()
    ]


def handle_request(request, root) -> dict | None:
    """One decoded JSON-RPC message in, one reply out, ``None`` for a notification."""

    if not isinstance(request, dict):
        return _error_response(None, RPC_INVALID_REQUEST, INVALID_REQUEST_MESSAGE)
    identifier = request.get("id")
    if "id" not in request:
        return None
    try:
        method = request.get("method")
        if not isinstance(method, str):
            raise errors.McpProtocolError(INVALID_REQUEST_MESSAGE, rpc_code=RPC_INVALID_REQUEST)
        return _dispatch(method, request.get("params"), root, identifier)
    except errors.McpProtocolError as error:
        return _error_response(identifier, error.rpc_code, error.message)
    except Exception:  # noqa: BLE001 - the cause belongs in the log, never in the frame
        logger.exception("the MCP request failed")
        return _error_response(identifier, RPC_INTERNAL_ERROR, INTERNAL_ERROR_MESSAGE)


def _dispatch(method, params, root, identifier):
    """Route one request; ``notifications/initialized`` answers nothing at all."""

    if method == "initialize":
        return _result_response(identifier, _initialize_result())
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return _result_response(identifier, {})
    if method == "tools/list":
        return _result_response(identifier, {"tools": _tool_list()})
    if method == "tools/call":
        return _result_response(identifier, _tools_call(params, root))
    raise errors.McpProtocolError(UNKNOWN_METHOD_MESSAGE, rpc_code=RPC_METHOD_NOT_FOUND)


def _tools_call(params, root):
    """One tool call: unknown tool and non-object arguments are the two ``-32602`` shapes."""

    if not isinstance(params, dict):
        raise errors.McpProtocolError(INVALID_PARAMS_MESSAGE, rpc_code=RPC_INVALID_PARAMS)
    name = params.get("name")
    tool = TOOLS.get(name) if isinstance(name, str) else None
    if tool is None:
        raise errors.McpProtocolError(UNKNOWN_TOOL_MESSAGE, rpc_code=RPC_INVALID_PARAMS)
    arguments = params.get("arguments", {})
    if not isinstance(arguments, dict):
        raise errors.McpProtocolError(NON_OBJECT_ARGUMENTS_MESSAGE, rpc_code=RPC_INVALID_PARAMS)
    problems = argument_problems(tool["inputSchema"], arguments)
    for code, message in problems:
        if code == RPC_INVALID_PARAMS:
            raise errors.McpProtocolError(message, rpc_code=RPC_INVALID_PARAMS)
    if problems:
        return _tool_error("\n".join(message for _, message in problems))
    try:
        return _tool_result(_execute(tool, arguments, root), False)
    except errors.TokenError as error:
        return _tool_error(_refusal_text(tool["name"], arguments, error.message))
    except errors.AchatError as error:
        return _tool_error(error.message)


def _refusal_text(verb, arguments, message):
    """The CLI refusal sentence, then the next step a model host can take."""

    scope = f"{verb} {arguments['run']}"
    if arguments.get("step"):
        scope = f"{scope} {arguments['step']}"
    return "\n".join((message, NO_TOKEN_NEXT.format(scope=scope)))


def _execute(tool, arguments, root):
    """Run one validated tool call, mutating or reading."""

    if tool["mutating"]:
        return _mutate(tool["name"], arguments, root)
    return _read(tool["name"], arguments, root)


def _mutate(name, arguments, root):
    """Preflight the token store-free, then apply the mutation through the writer."""

    run_id = str(arguments["run"])
    step = str(arguments["step"]) if name == "retry" else None
    token = arguments.get("token")
    tokens.preflight(name, run_id, step=step, token=token)
    _require_writable_store(root)
    with record.store_factory(root) as store:
        tokens.require(store, run_id, name, step=step, token=token)
        if name == "stop":
            store.request_stop(run_id)
        elif name == "resume":
            store.resume(run_id)
        else:
            store.retry(run_id, step)
    return MUTATION_MESSAGES[name]


def _require_writable_store(root):
    """Refuse a mutation over an absent or unreadable store instead of creating one."""

    status = state.root_status(root)
    if status in (state.ROOT_MISSING, state.ROOT_NO_DATABASE):
        raise errors.StoreError("there is no run state to control in this project")
    if status == state.ROOT_ZERO_BYTE:
        raise errors.StoreError("the state database is empty and cannot be opened")
    if status == state.ROOT_UNUSABLE:
        raise errors.StoreError("the state directory cannot be read")


def _open_reader(root):
    """A read-only store that never recovers, or ``None`` when there is no store yet."""

    status = state.root_status(root)
    if status in (state.ROOT_MISSING, state.ROOT_NO_DATABASE):
        return None
    if status == state.ROOT_ZERO_BYTE:
        raise errors.StoreError("the state database is empty and cannot be read")
    if status == state.ROOT_UNUSABLE:
        raise errors.StoreError("the state directory cannot be read")
    return record.store_factory(root, read_only=True, allow_recovery=False)


def _read(name, arguments, root):
    """One read tool: the permission verdict on ``status``, no recovery anywhere."""

    if name == "runs_list":
        store = _open_reader(root)
        if store is None:
            return views.NO_RUNS
        with store:
            return "\n".join(views.runs_lines(store))
    run_id = str(arguments["run"])
    moment = datetime.now(timezone.utc)
    store = _open_reader(root)
    if store is None:
        raise errors.StoreError(f"unknown run {run_id}")
    with store:
        if name == "status":
            return _render(
                views.status(
                    run_id,
                    store,
                    moment,
                    permissions=state.measure_permissions(root),
                )
            )
        if name == "show":
            return _render(
                views.show_lines(
                    run_id,
                    str(arguments["step"]),
                    store,
                    root,
                    moment,
                    ordinal=arguments.get("ordinal"),
                )
            )
        return _render(
            views.transcript_lines(
                run_id,
                arguments.get("step"),
                store,
                root,
                ordinal=arguments.get("ordinal"),
                raw=bool(arguments.get("raw")),
                last=arguments.get("last"),
            )
        )


def _render(rendered):
    """The text of one rendered verb; warnings go to the log, never into the frame."""

    for warning in rendered.warnings:
        logger.warning(warning)
    lines = list(rendered.lines) + [f"Next: {text}" for text in rendered.nexts]
    return "\n".join(lines)


def _discard(source):
    """Discard the rest of an over-long line; True when a newline ended it."""

    while True:
        chunk = source.readline(MCP_MAX_FRAME_BYTES + 2)
        if not chunk:
            return False
        if chunk.endswith("\n"):
            return True


def _emit(sink, reply):
    """Write one frame; False when the host closed the pipe."""

    try:
        sink.write(json.dumps(reply) + "\n")
        sink.flush()
    except (BrokenPipeError, OSError, ValueError):
        return False
    return True


def serve(root, stdin=None, stdout=None) -> int:
    """Read frames until end of input; one reply per request, none per notification.

    A frame longer than :data:`MCP_MAX_FRAME_BYTES` is refused with one explicit
    error response and the loop continues, so an oversize line never costs the
    host its session.
    """

    source = sys.stdin if stdin is None else stdin
    sink = sys.stdout if stdout is None else stdout
    while True:
        try:
            raw = source.readline(MCP_MAX_FRAME_BYTES + 2)
        except (OSError, ValueError):
            break
        if not raw:
            break
        if raw.endswith("\n"):
            text = raw[:-1]
            if text.endswith("\r"):
                text = text[:-1]
        elif _discard(source):
            if not _emit(sink, _error_response(None, RPC_PARSE_ERROR, OVERSIZE_MESSAGE)):
                break
            continue
        else:
            text = raw
        if len(text) > MCP_MAX_FRAME_BYTES:
            if not _emit(sink, _error_response(None, RPC_PARSE_ERROR, OVERSIZE_MESSAGE)):
                break
            continue
        if not text.strip():
            continue
        try:
            request = json.loads(text)
        except (ValueError, RecursionError, MemoryError):
            if not _emit(sink, _error_response(None, RPC_PARSE_ERROR, PARSE_ERROR_MESSAGE)):
                break
            continue
        reply = handle_request(request, root)
        if reply is not None and not _emit(sink, reply):
            break
    return errors.EXIT_OK
