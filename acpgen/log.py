"""``acpgen.log`` and the redaction rules of spec Part B sections 14 and 14.1.

Three rules, in code:

- the file sink is **INFO only**: a DEBUG record is filtered before it can reach
  ``acpgen.log``, so the ``VERBOSE-DIAG`` values of section 14.1 (dsn, user,
  ``password_env`` name, raw driver text) can never be written to disk;
- the file is created ``0o600`` where the platform supports it (the process
  umask may narrow it, never widen it) - ``BLK-POSIX-MODE-01/02``;
- the console sink is ``DEBUG`` only with ``--verbose``.

Redaction is value-based: :func:`register_secret` adds a value and
:func:`register_password_env` adds a variable **name** whose current value is
redacted at every record. Both the console and the file handler carry the
filter, and :func:`redact` applies the same rule to any other sink.

This module depends on the standard library only.
"""

import logging
import os
import sys
from pathlib import Path

LOGGER_NAME = "acpgen"
LOG_FILE = "acpgen.log"
REDACTED = "***REDACTED***"

FILE_LEVEL = logging.INFO
CONSOLE_VERBOSE_LEVEL = logging.DEBUG
CONSOLE_QUIET_LEVEL = logging.WARNING
FILE_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
CONSOLE_FORMAT = "%(levelname)s %(message)s"

_secrets = set()
_password_env_names = set()
_state = {"path": None, "console": None, "file": None}


def register_secret(value):
    """Register a concrete value (for example a per-run sentinel) for redaction."""

    if value:
        _secrets.add(str(value))


def register_password_env(name):
    """Register a ``password_env`` variable name; its value is read at filter time."""

    if name:
        _password_env_names.add(str(name))


def registered_secrets(environ=None):
    """Return the values currently subject to redaction (never printed)."""

    source = os.environ if environ is None else environ
    values = {value for value in _secrets if value}
    for name in _password_env_names:
        value = source.get(name)
        if value:
            values.add(str(value))
    return values


def redact(text, environ=None):
    """Return ``text`` with every registered value replaced by ``***REDACTED***``."""

    value = str(text)
    for secret in sorted(registered_secrets(environ), key=len, reverse=True):
        value = value.replace(secret, REDACTED)
    return value


class RedactionFilter(logging.Filter):
    """Replace registered values in every record that reaches a sink."""

    def filter(self, record):
        record.msg = redact(record.getMessage())
        record.args = ()
        if record.exc_text:
            record.exc_text = redact(record.exc_text)
        return True


def _null_handler():
    return logging.NullHandler()


class _OwnedStreamHandler(logging.StreamHandler):
    """A stream handler that also closes the stream it opened."""

    def close(self):
        stream, self.stream = self.stream, None
        try:
            super().close()
        finally:
            if stream is not None:
                try:
                    stream.close()
                except (OSError, ValueError):
                    pass


def _file_handler(path):
    """Open ``path`` with mode ``0o600`` and return an INFO-only handler."""

    target = Path(path)
    try:
        descriptor = os.open(str(target), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        stream = os.fdopen(descriptor, "a", encoding="utf-8", newline="\n")
    except OSError:
        # Logging must never break a command: fall back to a sink that discards.
        handler = _null_handler()
        handler.setLevel(FILE_LEVEL)
        return handler
    handler = _OwnedStreamHandler(stream)
    handler.setLevel(FILE_LEVEL)
    handler.setFormatter(logging.Formatter(FILE_FORMAT))
    handler.addFilter(RedactionFilter())
    return handler


def _console_handler():
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(CONSOLE_FORMAT))
    handler.addFilter(RedactionFilter())
    return handler


def get_logger(verbose, path=None):
    """Return the ``acpgen`` logger wired to the file sink and the console sink.

    ``verbose`` raises the console level to DEBUG; the file stays INFO only.
    ``path`` defaults to ``./acpgen.log`` and exists so tests stay isolated.
    """

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    target = Path(LOG_FILE) if path is None else Path(path)
    if _state["path"] != target or _state["console"] is None:
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()
        file_handler = _file_handler(target)
        console = _console_handler()
        logger.addHandler(file_handler)
        logger.addHandler(console)
        _state["path"] = target
        _state["file"] = file_handler
        _state["console"] = console
    _state["console"].setLevel(
        CONSOLE_VERBOSE_LEVEL if verbose else CONSOLE_QUIET_LEVEL
    )
    return logger


def reset():
    """Detach and close every handler; used by tests to stay isolated."""

    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    _state["path"] = None
    _state["console"] = None
    _state["file"] = None
