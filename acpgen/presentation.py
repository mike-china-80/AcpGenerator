"""The CLI presentation contract of spec/acpgen.spec Part B section 5.2.

One module owns every console decision, so no other module re-invents one:

- stream split: results on stdout, ``Error: `` messages on stderr (item 1, 2);
- one declared exception, the verbatim ``argparse`` pair, owned by ``cli``;
- a fixed ``ERROR``/``WARN`` token column for findings (item 4);
- plain ASCII, ``...`` truncation, no ESC byte (item 5);
- no line longer than 80 display columns (item 8; ASCII makes
  ``len(line)`` the display width);
- one deterministic summary line (item 9), ``points of`` scores and the
  ``high``/``medium``/``low`` band word (item 10), the ``+``/``-``/``~`` drift
  field order (item 11), ``-`` for NULL (item 13) and the non-TTY refusal
  (item 16).

Rendering helpers raise :class:`acpgen.errors.PresentationError` instead of
silently emitting output that breaks the contract.
"""

import re
import sys

from . import errors

NULL = "-"
ERROR_TOKEN = "ERROR"
WARN_TOKEN = "WARN"
MAX_LINE = 80

ERROR_PREFIX = "Error: "
TOKEN_WIDTH = 5
CODE_RE = re.compile(r"^[A-Z][A-Z0-9_]{2,}$")
DRIFT_MARKERS = ("+", "-", "~")
BAND_HIGH = 0.70
BAND_MEDIUM = 0.40
ELLIPSIS = "..."


def _presentation_error(code, message):
    return errors.PresentationError(code, message)


def ascii_only(text):
    """Return ``text`` unchanged, or raise if it carries ESC or a non-ASCII char."""

    value = str(text)
    for character in value:
        code = ord(character)
        if code == 0x1B or code > 0x7E:
            raise _presentation_error(
                "PRESENTATION_NON_ASCII",
                "console text must be plain ASCII with no escape character",
            )
    return value


def truncate(text, width):
    """Truncate to ``width`` columns, ending with three ASCII dots."""

    value = str(text)
    limit = int(width)
    if limit < len(ELLIPSIS):
        raise _presentation_error(
            "PRESENTATION_WIDTH", "truncation width must be at least three"
        )
    if len(value) <= limit:
        return value
    return value[: limit - len(ELLIPSIS)] + ELLIPSIS


def assert_line(line):
    """Return ``line`` if it is one plain-ASCII line of at most ``MAX_LINE`` columns."""

    value = ascii_only(line)
    if "\n" in value or "\r" in value:
        raise _presentation_error(
            "PRESENTATION_MULTILINE", "a console line must not contain a line break"
        )
    if len(value) > MAX_LINE:
        raise _presentation_error(
            "PRESENTATION_LINE_TOO_LONG",
            f"a console line must not exceed {MAX_LINE} columns",
        )
    return value


def emit(line=""):
    """Write one validated line to stdout and flush it."""

    text = "" if line is None else assert_line(line)
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def emit_lines(lines):
    """Emit ``lines`` in order and return them."""

    written = [assert_line(line) for line in lines]
    for line in written:
        sys.stdout.write(line + "\n")
    sys.stdout.flush()
    return written


def sanitize(message):
    """Make an arbitrary message printable: single line, ASCII, at most 80 columns.

    Used by :func:`error`, which must never raise while reporting a failure.
    Non-ASCII bytes and ESC become ``?``; whitespace runs collapse to one space.
    """

    text = " ".join(str(message).split())
    cleaned = "".join(
        character if 0x20 <= ord(character) <= 0x7E else "?" for character in text
    )
    return truncate(cleaned, MAX_LINE - len(ERROR_PREFIX))


def error(message):
    """Write one ``Error: <message>`` line to stderr; never double the prefix."""

    text = str(message)
    while text.startswith(ERROR_PREFIX):
        text = text[len(ERROR_PREFIX):]
    line = ERROR_PREFIX + sanitize(text)
    sys.stderr.write(line + "\n")
    sys.stderr.flush()
    return line


def table(headers, rows, widths=None):
    """Return fixed-width ASCII rows: the header, then one line per record.

    Columns are left-aligned and separated by two spaces; trailing spaces are
    removed. ``widths`` overrides the computed column widths.
    """

    head = [ascii_only(cell) for cell in headers]
    body = [[ascii_only(cell) for cell in row] for row in rows]
    for row in body:
        if len(row) != len(head):
            raise _presentation_error(
                "PRESENTATION_TABLE_SHAPE",
                "every table row must have the same number of cells as the header",
            )
    if widths is None:
        computed = [len(cell) for cell in head]
        for row in body:
            computed = [max(width, len(cell)) for width, cell in zip(computed, row)]
    else:
        computed = [int(width) for width in widths]
        if len(computed) != len(head):
            raise _presentation_error(
                "PRESENTATION_TABLE_SHAPE",
                "one width is required per column",
            )
    lines = []
    for row in [head, *body]:
        cells = []
        for index, cell in enumerate(row):
            column = computed[index]
            if len(cell) > column:
                cell = truncate(cell, column)
            cells.append(cell.ljust(column))
        lines.append(assert_line("  ".join(cells).rstrip()))
    return lines


def render_table(headers, rows, widths=None):
    """Emit :func:`table` and return the written lines."""

    return emit_lines(table(headers, rows, widths))


def finding_row(token, code, message):
    """Return ``ERROR <CODE>  <message>`` with the token in its fixed column."""

    value = str(token)
    if value not in (ERROR_TOKEN, WARN_TOKEN):
        raise _presentation_error(
            "PRESENTATION_FINDING_TOKEN", f"unknown finding token: {value}"
        )
    finding_code = str(code)
    if not CODE_RE.match(finding_code):
        raise _presentation_error(
            "PRESENTATION_FINDING_CODE", f"invalid finding code: {finding_code}"
        )
    text = str(message)
    if not text or "\n" in text or "\r" in text:
        raise _presentation_error(
            "PRESENTATION_FINDING_MESSAGE", "a finding needs one single-line message"
        )
    return assert_line(f"{value:<{TOKEN_WIDTH}} {finding_code}  {text}")


def summary(text):
    """Return the single deterministic last line of a command's output."""

    line = assert_line(str(text))
    if not line:
        raise _presentation_error(
            "PRESENTATION_EMPTY_SUMMARY", "the summary line must not be empty"
        )
    return line


def emit_summary(text):
    """Emit :func:`summary` as the last line and return it."""

    line = summary(text)
    emit(line)
    return line


def score(value, maximum):
    """Return ``<value> points of <maximum>`` with two decimals on both."""

    maximum_value = float(maximum)
    if maximum_value <= 0:
        raise _presentation_error(
            "PRESENTATION_SCORE_MAXIMUM", "the score maximum must be positive"
        )
    return f"{float(value):.2f} points of {maximum_value:.2f}"


def band(fraction):
    """Return ``high`` (>= 0.70), ``medium`` (>= 0.40) or ``low``."""

    value = float(fraction)
    if value >= BAND_HIGH:
        return "high"
    if value >= BAND_MEDIUM:
        return "medium"
    return "low"


def drift(marker, obj, field, reason):
    """Return one drift line: marker, object, field, reason, in that order."""

    value = str(marker)
    if value not in DRIFT_MARKERS:
        raise _presentation_error(
            "PRESENTATION_DRIFT_MARKER", f"unknown drift marker: {value}"
        )
    parts = [str(obj), str(field), str(reason)]
    if not all(parts):
        raise _presentation_error(
            "PRESENTATION_DRIFT_PART",
            "a drift line needs an object, a field and a reason",
        )
    return assert_line(f"{value} {parts[0]} {parts[1]} {parts[2]}")


def require_tty(interactive, stream=None):
    """Refuse an interactive command without a terminal, before reading stdin."""

    if not interactive:
        return
    handle = sys.stdin if stream is None else stream
    isatty = getattr(handle, "isatty", None)
    if isatty is None or not isatty():
        raise errors.InteractiveError(
            "INTERACTIVE_TTY_REQUIRED",
            "this command needs a terminal; run it without --interactive",
        )
