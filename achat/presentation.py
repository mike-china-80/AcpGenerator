"""Terminal presentation: the TTY gate, the 80-column wrapper, the render filter.

``require_tty`` is the shape of ``acpgen/presentation.py``'s function of the
same name, duplicated rather than imported because ``achat`` imports nothing
from ``acpgen``. Its contract is the one that matters here: the gate raises
before the caller constructs a ``Store`` and before anything is read from
stdin, so a non-interactive invocation is refused with exit code 2 and no side
effect (``R30b``, ``R44``).
"""

import sys
import textwrap

from . import errors

TTY_REQUIRED = "--confirm needs an interactive terminal"
COLUMNS = 80
HANGING_INDENT = "  "


def require_tty(interactive, stream=None):
    """Refuse an interactive command without a terminal, before reading stdin."""

    if not interactive:
        return
    handle = sys.stdin if stream is None else stream
    isatty = getattr(handle, "isatty", None)
    if isatty is None or not isatty():
        raise errors.InteractiveError(TTY_REQUIRED)


def wrap(text, columns=COLUMNS, indent=HANGING_INDENT):
    """Wrap one text block to ``columns`` with a hanging indent; never clips."""

    lines = []
    for paragraph in str(text).splitlines() or [""]:
        wrapped = textwrap.wrap(paragraph, width=max(columns - len(indent), 8))
        for index, line in enumerate(wrapped or [""]):
            lines.append((indent if index == 0 else indent) + line)
    return lines


def printable(text):
    """Replace each run of non-printable characters with exactly one ``?``."""

    rendered = []
    inside_run = False
    for char in str(text):
        if char.isprintable():
            rendered.append(char)
            inside_run = False
        elif not inside_run:
            rendered.append("?")
            inside_run = True
    return "".join(rendered)


def clock(when):
    """``HH:MM:SS`` of an ISO-8601 UTC timestamp, or ``None`` when unparseable."""

    text = str(when or "")
    if len(text) < 19 or text[10] != "T":
        return None
    stamp = text[11:19]
    if not all(part.isdigit() for part in stamp.split(":")):
        return None
    return stamp
