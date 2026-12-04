"""The frozen command-line parser of acpgen (spec Part B sections 5, 5.1).

This module owns argument parsing and nothing else, and the parser it builds is
frozen: later tasks add handler modules, never options. Every one of the eight
commands of the spec is registered here from one ``COMMANDS`` table, and
dispatch is lazy, so importing ``acpgen.cli`` never imports a handler module and
every command stays available before its handler lands.

A command whose handler module or ``run_<cmd>`` attribute is missing prints one
stderr line ``Error: <cmd> is not implemented in this build`` and returns 1.

Exit codes (section 5): 0 success, 1 reported failure, 2 misuse, 130
interrupted. ``argparse`` keeps ownership of its own misuse path, including the
verbatim ``usage:``/``acpgen: error:`` pair.
"""

import argparse
import importlib
import sys
from typing import Callable, NamedTuple

from . import __version__
from . import errors, presentation

PROG = "acpgen"
HELP_WIDTH = 80
VERBOSE_DEFAULT = False
UNIMPLEMENTED = "{command} is not implemented in this build"

GLOBAL_VERBOSE = "verbose_global"
COMMAND_VERBOSE = "verbose_command"


class _HelpFormatter(argparse.RawDescriptionHelpFormatter):
    """Help formatter whose width is pinned, so COLUMNS cannot change the page."""

    def __init__(self, prog, indent_increment=2, max_help_position=24, width=None, **kwargs):
        kwargs.pop("columns", None)
        super().__init__(
            prog,
            indent_increment=indent_increment,
            max_help_position=max_help_position,
            width=HELP_WIDTH,
        )


class Command(NamedTuple):
    """One command: its help text, its handler location and its default function."""

    help: str
    module: str
    attribute: str
    default: Callable[[argparse.Namespace], int]


def _unimplemented(args):
    """The default function of every command: report it and return 1."""

    presentation.error(UNIMPLEMENTED.format(command=args.command))
    return errors.EXIT_FAILURE


COMMANDS = {
    "discover": Command(
        "read source metadata into metadata/<schema>.json",
        "acpgen.discovery",
        "run_discover",
        _unimplemented,
    ),
    "select": Command(
        "choose the tables of the model",
        "acpgen.selection",
        "run_select",
        _unimplemented,
    ),
    "suggest": Command(
        "propose Data Vault objects and validate them",
        "acpgen.suggest",
        "run_suggest",
        _unimplemented,
    ),
    "validate": Command(
        "check acp_model.yaml for inconsistency",
        "acpgen.validate",
        "run_validate",
        _unimplemented,
    ),
    "generate": Command(
        "write the generated artifacts",
        "acpgen.generate",
        "run_generate",
        _unimplemented,
    ),
    "diff": Command(
        "report the drift between metadata and model",
        "acpgen.diff",
        "run_diff",
        _unimplemented,
    ),
    "deploy": Command(
        "run the ODT scripts, or print the plan",
        "acpgen.deploy",
        "run_deploy",
        _unimplemented,
    ),
    "gui": Command(
        "serve the loopback web front-end",
        "acpgen.gui",
        "run_gui",
        _unimplemented,
    ),
}


def _add_verbosity(parser, dest):
    """Add the ``--verbose``/``--no-verbose`` pair under a private destination.

    The top-level parser and every subparser carry the same pair under different
    destinations, so ``acpgen --verbose discover`` and
    ``acpgen discover --verbose`` both work and the per-command flag wins.
    """

    parser.add_argument(
        "--verbose",
        dest=dest,
        action="store_true",
        default=None,
        help="keep DEBUG diagnostics on the console",
    )
    parser.add_argument(
        "--no-verbose",
        dest=dest,
        action="store_false",
        default=None,
        help="keep the console quiet (default)",
    )


def _add_options(parser, name):
    """Declare the complete, frozen option set of one command."""

    if name == "discover":
        parser.add_argument(
            "--conn",
            metavar="PATH",
            required=True,
            help="workspace-relative path to conn.yaml",
        )
        parser.add_argument(
            "--schema",
            metavar="NAME",
            required=True,
            help="source schema to snapshot",
        )
        parser.add_argument(
            "--profile",
            action="store_true",
            help="profile row counts before reading",
        )
    elif name == "select":
        parser.add_argument("--file", metavar="PATH", help="selection file to apply")
        parser.add_argument(
            "--interactive",
            action="store_true",
            help="choose tables on the terminal",
        )
        parser.add_argument(
            "--kind",
            choices=("view", "table", "all"),
            default="all",
            help="object kind to list",
        )
    elif name == "suggest":
        parser.add_argument(
            "--interactive",
            action="store_true",
            help="review proposals on the terminal",
        )
        parser.add_argument(
            "--table",
            metavar="NAME",
            action="append",
            help="table to propose (repeatable)",
        )
    elif name == "validate":
        pass
    elif name == "generate":
        parser.add_argument(
            "--target",
            choices=("ddl", "load", "odt", "all"),
            default="all",
            help="artifacts to generate",
        )
        parser.add_argument(
            "--out",
            metavar="PATH",
            default="out",
            help="workspace-relative output directory",
        )
    elif name == "diff":
        pass
    elif name == "deploy":
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="print the ordered plan, run nothing",
        )
    elif name == "gui":
        parser.add_argument(
            "--port",
            metavar="INT",
            type=int,
            default=8734,
            help="loopback port on 127.0.0.1",
        )
    else:
        raise AssertionError(f"unknown command: {name}")


def build_parser():
    """Build the frozen parser. ``formatter_class`` is passed to every parser."""

    parser = argparse.ArgumentParser(
        prog=PROG,
        description="CDC_view to Raw Data Vault mapping generator.",
        formatter_class=_HelpFormatter,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"{PROG} {__version__}",
        help="print the version and exit",
    )
    _add_verbosity(parser, GLOBAL_VERBOSE)
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND", title="commands")
    for name, command in COMMANDS.items():
        subparser = subparsers.add_parser(
            name,
            help=command.help,
            description=command.help,
            formatter_class=_HelpFormatter,
        )
        _add_verbosity(subparser, COMMAND_VERBOSE)
        _add_options(subparser, name)
    return parser


def resolve_verbose(args):
    """Resolve the per-command flag over the global one; default is quiet.

    The resolved value is what ``acpgen.log.get_logger`` will receive once the
    first handler lands (task B-L1b). The CLI itself opens no log file.
    """

    command_value = getattr(args, COMMAND_VERBOSE, None)
    global_value = getattr(args, GLOBAL_VERBOSE, None)
    value = command_value if command_value is not None else global_value
    args.verbose = VERBOSE_DEFAULT if value is None else bool(value)
    return args.verbose


def _load_handler(spec):
    """Import the handler module lazily; return None when the module has not landed."""

    try:
        return importlib.import_module(spec.module)
    except ModuleNotFoundError as exc:
        missing = getattr(exc, "name", None) or ""
        if missing and (
            missing == spec.module
            or spec.module.startswith(missing + ".")
            or missing.startswith(spec.module + ".")
        ):
            return None
        raise


def dispatch(args):
    """Call ``run_<cmd>(args)`` from the handler module, or the default function."""

    spec = COMMANDS[args.command]
    module = _load_handler(spec)
    if module is None:
        return spec.default(args)
    handler = getattr(module, spec.attribute, None)
    if handler is None or not callable(handler):
        return spec.default(args)
    return int(handler(args))


def _exit_code(code):
    if code is None:
        return errors.EXIT_OK
    if isinstance(code, int):
        return code
    return errors.EXIT_FAILURE


def main(argv=None):
    """Run one command and return its exit code; never call ``sys.exit`` here."""

    tokens = list(sys.argv[1:]) if argv is None else list(argv)
    parser = build_parser()
    try:
        args = parser.parse_args(tokens)
    except SystemExit as exc:
        return _exit_code(exc.code)
    if getattr(args, "command", None) is None:
        # Bare invocation is misuse: the help goes to stderr and nothing to stdout.
        parser.print_help(sys.stderr)
        return errors.EXIT_USAGE
    resolve_verbose(args)
    try:
        return int(dispatch(args))
    except errors.AcpgenError as exc:
        presentation.error(exc.message)
        return exc.exit_code
    except KeyboardInterrupt:
        return errors.EXIT_INTERRUPTED
    except ModuleNotFoundError as exc:
        missing = getattr(exc, "name", None) or "an unknown module"
        presentation.error(f"{args.command} needs a module that is not installed: {missing}")
        return errors.EXIT_FAILURE
    except OSError as exc:
        presentation.error(str(exc) or exc.__class__.__name__)
        return errors.EXIT_FAILURE
