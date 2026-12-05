"""Two-phase control tokens and the ``D-1`` TTY challenge.

Off a TTY - and for every MCP mutation - a single-use token is mandatory:
``issue-token`` prints one, only its sha256 is stored, and phase two accepts it
only when it is valid, unused, unexpired and in scope. On a TTY, ``--confirm``
opens the ``D-1`` challenge instead: the scope is echoed, the answer must be the
literal ``YES``, and anything else cancels with the standard refusal.

:func:`preflight` is store-free and runs **before** ``store_factory``, so a
refusal never creates a state root and never reads stdin before the TTY gate
(``G57``, ``R30b``, ``R44``).
"""

import hashlib
import logging
import secrets
import sys

from .. import LOGGER_NAME, errors
from ..presentation import require_tty
from . import state

ACTIONS = ("stop", "resume", "retry")
ROTATION_ACTION = "rotate-transcripts"
STEPPED_ACTIONS = ("retry",)
STEPLESS_ACTIONS = ("stop", "resume")
DEFAULT_TTL_SECONDS = 300
CONFIRM_ANSWER = "YES"
CONFIRM_CHANNEL = "confirm"
TOKEN_CHANNEL = "token"

logger = logging.getLogger(LOGGER_NAME)


def digest(value):
    """The stored form of a token: its sha256, never the value itself."""

    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()


def issue(store, run_id, action, step=None, ttl=DEFAULT_TTL_SECONDS):
    """Create a single-use token for one verb and one scope.

    The value must be usable exactly as ``issue-token`` prints it, and argparse
    reads a leading dash as an option, so a token starting with ``-`` is rejected
    and regenerated rather than handed to the operator.
    """

    validate_scope(action, step)
    token = _usable_token()
    store.issue_token(digest(token), run_id, action, step=step, ttl=ttl)
    return token


def _usable_token(attempts=16):
    """A value ``--token <value>`` can carry: no leading dash, bounded retries."""

    token = secrets.token_urlsafe(32)
    for _attempt in range(attempts):
        if not token.startswith("-"):
            return token
        token = secrets.token_urlsafe(32)
    return token.lstrip("-") or secrets.token_urlsafe(32)


def validate_scope(action, step):
    """``--etape`` is mandatory for ``retry`` and meaningless for stop/resume."""

    if action in STEPPED_ACTIONS and not step:
        raise errors.UsageError(f"{action} needs --etape")
    if action in STEPLESS_ACTIONS and step:
        raise errors.UsageError(f"--etape is meaningless for {action}")
    if action not in ACTIONS + (ROTATION_ACTION,):
        raise errors.UsageError("unknown control action")


def validate_ttl(ttl):
    """``--ttl`` must be a positive integer, so a typo is a usage error."""

    try:
        value = int(ttl)
    except (TypeError, ValueError):
        raise errors.UsageError("--ttl must be a positive integer") from None
    if value <= 0:
        raise errors.UsageError("--ttl must be a positive integer")
    return value


def scope_line(action, run_id, step=None):
    parts = [str(action), str(run_id)]
    if step:
        parts.append(str(step))
    return "Scope: " + " ".join(parts)


def preflight(action, run_id=None, step=None, token=None, confirm=False, tty=None):
    """Decide the channel, refusing misuse before any store is constructed."""

    if token and confirm:
        raise errors.UsageError("--token and --confirm cannot be combined")
    if action == ROTATION_ACTION:
        if confirm:
            raise errors.UsageError(
                "rotate-transcripts refuses --confirm: rotation destroys the audit trail"
            )
        if token is None:
            raise errors.refusal(action)
        return TOKEN_CHANNEL
    validate_scope(action, step)
    if confirm:
        require_tty(True, stream=tty)
        return CONFIRM_CHANNEL
    if token is None:
        raise errors.refusal(action)
    return TOKEN_CHANNEL


def require(store, run_id, action, step=None, token=None):
    """Apply a token: valid, unused, unexpired and in scope, or refuse."""

    if token is None:
        raise errors.refusal(action)
    store.consume_token(digest(token), run_id, action, step=step)


def challenge(action, run_id, step=None, stream=None, out=None):
    """Echo the scope, then read the confirmation; only ``YES`` authorises."""

    source = sys.stdin if stream is None else stream
    sink = sys.stdout if out is None else out
    print(scope_line(action, run_id, step), file=sink)
    sink.flush()
    answer = source.readline()
    if not isinstance(answer, str):
        return False
    return answer.strip("\r\n") == CONFIRM_ANSWER


def audit(action, run_id, step=None, ordinal=None):
    """The one audit line every applied ``--confirm`` writes."""

    logger.warning(
        "confirm %s %s %s %s",
        action,
        run_id,
        "-" if step is None else step,
        "-" if ordinal is None else ordinal,
    )


def ordinal_of(store, run_id, step):
    """The latest ordinal of a step, for the audit line only."""

    if step is None:
        return None
    return store.latest_ordinal(run_id, step)


def require_rotation(store, token=None):
    """Apply the rotation token: not run-scoped, but still single-use and fresh."""

    if token is None:
        raise errors.refusal(ROTATION_ACTION)
    store.consume_rotation_token(digest(token))
