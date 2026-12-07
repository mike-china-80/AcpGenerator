"""The ``achat-web`` command line: one intention, and the exit table it emits.

``I2a`` lands the entry point and the exit surface. The option surface of request
section 6 and the offline dry-run skeleton land at ``I2b``; until then a real
invocation names the increment instead of pretending to search, so no user
outcome is claimed before the first runnable slice.

The exit table is the parser's epilog and comes from one literal
(``errors.CLOSED_EXITS``): ``0`` success, ``1`` failure, ``2`` misuse, ``3`` a
declined or refused gate, ``130`` interrupted.
"""

import argparse
import sys

from achat import errors as base_errors

from . import errors

#: An honest refusal, not a stub result: nothing is searched and no offer is
#: invented while the pipeline is unwired.
PIPELINE_NOT_WIRED = (
    "the purchase pipeline is not wired in this increment; "
    "run with --help for the exit table"
)


def build_parser():
    """The argument parser: the program name, the intention and the exit table."""

    cli = argparse.ArgumentParser(
        prog="achat-web",
        description=(
            "Search the recorded sources from an intention in natural language, "
            "compare the offers and recommend one, then stop at the payment gate."
        ),
        epilog="\n".join(errors.exit_table_lines()),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    cli.add_argument(
        "intention",
        nargs="?",
        help="The purchase intention, in natural language.",
    )
    return cli


def run(argv=None):
    """Parse one command line and report the unwired pipeline."""

    arguments = build_parser().parse_args(sys.argv[1:] if argv is None else list(argv))
    if not arguments.intention:
        raise base_errors.UsageError("no purchase intention was given")
    print(f"ERROR: {PIPELINE_NOT_WIRED}", file=sys.stderr)
    return base_errors.EXIT_FAILURE


def main(argv=None):
    """The console-script entry point: never a traceback, never a local path."""

    try:
        return run(argv)
    except KeyboardInterrupt:
        return base_errors.EXIT_INTERRUPTED
    except BrokenPipeError:
        return base_errors.EXIT_OK
    except base_errors.AchatError as error:
        print(base_errors.failure_line(error), file=sys.stderr)
        return error.exit_code
    except Exception as error:  # noqa: BLE001 - the cause never reaches stderr
        print(
            "ERROR: the command failed "
            f"({type(error).__name__}); no local path is printed.",
            file=sys.stderr,
        )
        return base_errors.EXIT_FAILURE
