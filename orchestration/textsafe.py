"""The text boundary of the console: printable UTF-8 only (`R-OG-30`, `S1-58`).

Every text the console prints or serves is UTF-8 (`R-OG-30.1`), and no output folds
text to ASCII (`R-OG-30.2`): accents, ligatures, non-Latin scripts and emoji print as
they are. What may not reach a terminal or a page as itself is a character that
moves the cursor, hides text or reorders it (`R-OG-30.3`): the C0 and C1 controls,
the format characters (category `Cf`, which holds every bidirectional override and
isolate and the zero-width joiner), and the line and paragraph separators. Each of
those prints as a visible `?`. A line feed and a tab are kept, and so is a
no-break space (`Zs`), which French typography needs.

Widths are measured per code point (`R-OG-30.4`): a combining mark occupies no
column of its own, so `e` followed by U+0301 measures one column, like `é`.
"""

import sys
import unicodedata

#: What a printable-only boundary shows for a character it refuses to print as itself.
REPLACEMENT = "?"

#: The two characters a boundary keeps although they are not printable.
LINE_BREAKS = frozenset("\n\t")


def printable(text) -> str:
    """``text`` with every non-printable character shown as ``?`` (`R-OG-30.3`).

    Printable characters, including every accent and every script, are returned
    unchanged; a line feed and a tab are kept; a no-break space is kept.
    """

    out = []
    for character in str(text):
        if character in LINE_BREAKS or character.isprintable():
            out.append(character)
        elif unicodedata.category(character) == "Zs":
            out.append(character)
        else:
            out.append(REPLACEMENT)
    return "".join(out)


def display_columns(text) -> int:
    """The width of ``text`` in columns: one per code point, a combining mark none (`R-OG-30.4`)."""

    return sum(0 if unicodedata.combining(character) else 1 for character in str(text))


def use_utf8_streams(streams=None) -> None:
    """Declare UTF-8 on the standard streams, whatever the host locale says (`R-OG-30.1`).

    A stream without ``reconfigure`` (a test's ``StringIO``, a redirected object) is
    left as it is. An unencodable character reaches the stream as ``?``, never as
    an exception that stops the console.
    """

    for stream in streams if streams is not None else (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            continue
