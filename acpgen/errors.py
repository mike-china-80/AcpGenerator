"""Coded error classes for acpgen (spec/acpgen.spec Part B sections 5, 5.2).

Every failure the application reports itself carries three things: a stable
machine-readable code matching ``[A-Z][A-Z0-9_]{2,}``, one short human message
that is safe to print (no secret, no value of an environment variable), and the
process exit code of the contract: ``1`` reported failure, ``2`` command-line
misuse, ``130`` interrupted.

``argparse`` keeps ownership of its own misuse path (exit 2 plus the verbatim
``usage:``/``acpgen: error:`` pair). ``UsageError`` covers only the usage
problems argparse cannot see.

The presentation exception ``PresentationError`` belongs to this family as well,
so a contract violation raised by ``acpgen.presentation`` travels the same
reporting path as every other coded error.
"""

import re

CODE_RE = re.compile(r"^[A-Z][A-Z0-9_]{2,}$")

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130

INTERRUPTED_CODE = "INTERRUPTED"


class AcpgenError(Exception):
    """Base class: one code, one message, one exit code."""

    exit_code = EXIT_FAILURE

    def __init__(self, code, message, exit_code=None):
        text = str(code)
        if not CODE_RE.match(text):
            raise ValueError(f"invalid error code: {text!r}")
        self.code = text
        self.message = str(message)
        if exit_code is not None:
            self.exit_code = int(exit_code)
        super().__init__(self.message)

    def __str__(self):
        return self.message


class UsageError(AcpgenError):
    """A usage problem argparse does not own (exit 2)."""

    exit_code = EXIT_USAGE


class WorkspaceError(AcpgenError):
    """A path outside the workspace, or a refused workspace path."""

    exit_code = EXIT_FAILURE


class ConfigError(AcpgenError):
    """A malformed ``conn.yaml`` or configuration value."""

    exit_code = EXIT_FAILURE


class ModelError(AcpgenError):
    """A malformed or inconsistent ``acp_model.yaml``."""

    exit_code = EXIT_FAILURE


class CredentialError(AcpgenError):
    """A missing or empty ``password_env`` variable; never a value."""

    exit_code = EXIT_FAILURE


class GenerationError(AcpgenError):
    """A refused or failed artifact generation."""

    exit_code = EXIT_FAILURE


class DeployError(AcpgenError):
    """A refused or failed deployment step."""

    exit_code = EXIT_FAILURE


class InteractiveError(AcpgenError):
    """An interactive command without a terminal."""

    exit_code = EXIT_FAILURE


class PresentationError(AcpgenError):
    """A violation of the presentation contract (width, ASCII, markers)."""

    exit_code = EXIT_FAILURE


class Interrupted(AcpgenError):
    """A coded interruption (exit 130)."""

    exit_code = EXIT_INTERRUPTED

    def __init__(self, code=INTERRUPTED_CODE, message="Interrupted."):
        super().__init__(code, message)


def interrupt(message="Interrupted."):
    """Return the coded interrupt error for exit code 130."""

    return Interrupted(INTERRUPTED_CODE, message)
