"""The exit surface of the purchase component: one declaration, four borrowed.

Rule ``AR-22`` and ``DV-30``: exit ``3`` has exactly one declaration site,
``EXIT_DECLINED``, and both gates translate into it. The four base codes stay
declared by ``achat.errors`` and are imported here, never re-declared, so the
monitoring CLI keeps its single exit vocabulary and a second declaration cannot
appear by accident.

The closed set of the exit table is stated once. A code outside ``CLOSED_EXITS``
is not a defect of the purchase component: it is a code the component promised
not to produce.
"""

from achat import errors as base_errors

#: A gate was declined or refused for want of a terminal. Never ``2``: a gate
#: refusal is not a usage error (``AR-23``).
EXIT_DECLINED = 3

#: The closed exit table, in ascending order, as the parser emits it.
CLOSED_EXITS = (
    base_errors.EXIT_OK,
    base_errors.EXIT_FAILURE,
    base_errors.EXIT_USAGE,
    EXIT_DECLINED,
    base_errors.EXIT_INTERRUPTED,
)

CLOSED_EXIT_MEANINGS = {
    base_errors.EXIT_OK: "success",
    base_errors.EXIT_FAILURE: "failure, one `ERROR:` line on stderr",
    base_errors.EXIT_USAGE: "misuse, one usage line or one `ERROR:` line and no effect",
    EXIT_DECLINED: "a gate was declined or refused; the report is kept",
    base_errors.EXIT_INTERRUPTED: "the run was interrupted",
}


def exit_table_lines():
    """The exit table, one line per code, for the parser's epilog."""

    return ["exit codes:"] + [
        f"  {code:<3} {CLOSED_EXIT_MEANINGS[code]}" for code in CLOSED_EXITS
    ]
