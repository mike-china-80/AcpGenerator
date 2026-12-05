"""Coded errors and the exit codes of spec:40, extended by ``U-5``.

``0`` is success with durable effects, ``1`` is a failure rendered as
``ERROR: <message>`` on stderr, ``2`` is misuse (a usage line, no side effect)
and ``130`` is an interrupted watch.

Every message here is written to be printable as-is: no local path, no
credential, no token echo. Anything unexpected becomes a generic message and
the cause goes to the log, which is the only sink allowed to hold details.
"""

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130

NO_TOKEN_REASON = "no valid, unused, unexpired operator token"
NO_CONFIRM_REASON = "no confirmation was given"


class AchatError(Exception):
    """A failure the CLI renders as one ``ERROR: `` line and an exit code."""

    default_code = "ACHAT_ERROR"
    exit_code = EXIT_FAILURE

    def __init__(self, message, code=None):
        super().__init__(str(message))
        self.message = str(message)
        self.code = code or self.default_code


class UsageError(AchatError):
    """Misuse: stdout stays empty, the usage line prints, the exit code is 2."""

    default_code = "ACHAT_USAGE"
    exit_code = EXIT_USAGE


class InteractiveError(UsageError):
    """An interactive channel was requested without a terminal."""

    default_code = "ACHAT_TTY_REQUIRED"


class PathError(AchatError):
    """An unsafe path component was refused before any file was touched."""

    default_code = "ACHAT_UNSAFE_PATH"


class StoreError(AchatError):
    """The store is missing, foreign, corrupt or refusing a read."""

    default_code = "ACHAT_STORE"


class TokenError(AchatError):
    """A mutating verb was refused for want of a valid two-phase token."""

    default_code = "ACHAT_TOKEN_REQUIRED"


class McpProtocolError(AchatError):
    """A JSON-RPC error carrying its own protocol code."""

    default_code = "ACHAT_MCP"
    rpc_code = -32603

    def __init__(self, message, code=None, rpc_code=None):
        super().__init__(message, code)
        if rpc_code is not None:
            self.rpc_code = rpc_code


def failure_line(error):
    """The one rendered failure line of spec:40."""

    return f"ERROR: {error.message}"


def refusal(verb, reason=NO_TOKEN_REASON):
    """The byte-identical refusal every ungated mutation returns."""

    return TokenError(f"{verb} not applied: {reason}.")


def cancellation(verb):
    """The ``D-1`` cancellation, byte-identical across the three verbs."""

    return AchatError(f"{verb} not applied: {NO_CONFIRM_REASON}.")
