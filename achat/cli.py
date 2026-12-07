"""The ``achat`` command line: eleven subcommands carrying the twelve verbs.

``runs list`` and ``status --watch`` are the two verbs that share a subcommand.
Nothing else exists here: no purge, no reporting, no ``--confirm`` on rotation
(``U-4``), and no verb that reaches the network.

Exit codes follow ``spec:40`` and ``U-5``: ``0`` success, ``1`` with one
``ERROR: `` line on stderr, ``2`` misuse with a usage line, ``130`` an
interrupted watch. A failure line never carries a local path or a credential;
the log in the state root is where a cause is allowed to appear.
"""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import logging
import os
import sys
import traceback

from . import LOGGER_NAME, __version__, errors
from .monitoring import monitor, record, redact, state, tokens, transcripts, views

CONSOLE_FORMAT = "%(levelname)s: %(message)s"
FILE_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
VERBS = (
    "runs",
    "status",
    "show",
    "transcript",
    "stop",
    "resume",
    "retry",
    "rotate-transcripts",
    "issue-token",
    "monitor",
    "mcp",
)

logger = logging.getLogger(LOGGER_NAME)


class StateFileHandler(logging.Handler):
    """Append records to ``achat.log`` in the state root, never creating the root.

    A read verb must not materialize ``.achat-cli/`` (``R1``), so the handler
    drops a record when the directory is absent and opens the file ``0600``
    under the process umask otherwise.
    """

    def __init__(self, root, level):
        super().__init__(level)
        self.path = state.log_path(root)
        self.setFormatter(logging.Formatter(FILE_FORMAT))

    def emit(self, record):
        if not self.path.parent.is_dir():
            return
        try:
            message = self.format(record) + "\n"
            previous = os.umask(0o077)
            try:
                handle = os.open(self.path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
            finally:
                os.umask(previous)
            try:
                os.write(handle, message.encode("utf-8", "replace"))
            finally:
                os.close(handle)
        except OSError:
            pass


def setup_logging(verbose=False, root=None):
    """One formatter pair, two handlers, and the redaction filter on both."""

    logger.handlers.clear()
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    console = logging.StreamHandler(sys.stderr)
    console.setLevel(logging.DEBUG if verbose else logging.WARNING)
    console.setFormatter(logging.Formatter(CONSOLE_FORMAT))
    console.addFilter(redact.RedactionFilter())
    logger.addHandler(console)
    log_file = StateFileHandler(
        state.state_root() if root is None else root,
        logging.DEBUG if verbose else logging.INFO,
    )
    log_file.addFilter(redact.RedactionFilter())
    logger.addHandler(log_file)


def parser():
    """The argument parser: eleven subcommands and no hidden surface."""

    cli = argparse.ArgumentParser(
        prog="achat",
        description="Monitor and control achat runs (read-only by default).",
        epilog=(
            "Twelve verbs: runs list, status RUN_ID [--watch], show RUN_ID ETAPE, "
            "transcript RUN_ID [ETAPE], stop, resume, retry, rotate-transcripts, "
            "issue-token, monitor, mcp. Mutations need a token, or --confirm on a "
            "terminal."
        ),
    )
    cli.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    cli.add_argument("--verbose", action="store_true", help="Log DEBUG to the log and the console.")
    commands = cli.add_subparsers(dest="command", required=True)

    runs = commands.add_parser("runs", help="List, or inspect, the runs.")
    runs.add_argument("action", choices=("list",), help="list: every run id, kind, intention and date.")

    status = commands.add_parser("status", help="One-shot run status, or a live watch.")
    status.add_argument("run")
    status.add_argument("--watch", action="store_true", help="Refresh once per second until Ctrl+C.")

    show = commands.add_parser("show", help="Attempt history and result of one step.")
    show.add_argument("run")
    show.add_argument("step")
    show.add_argument("--ordinal", type=int, help="Only this attempt ordinal.")

    transcript = commands.add_parser("transcript", help="The captured timeline of one attempt.")
    transcript.add_argument("run")
    transcript.add_argument("step", nargs="?")
    transcript.add_argument("--raw", action="store_true", help="Print the stored redacted JSONL.")
    transcript.add_argument("--last", type=int, help="Only the last N records.")
    transcript.add_argument("--ordinal", type=int, help="Only this attempt ordinal.")

    for name, help_text in (
        ("stop", "Ask the worker to stop at its next milestone."),
        ("resume", "Resume a stopped run at its first unfinished step."),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("run")
        _mutation_flags(command)

    retry = commands.add_parser("retry", help="Retry one step as a new attempt.")
    retry.add_argument("run")
    retry.add_argument("step")
    _mutation_flags(retry)

    rotate = commands.add_parser("rotate-transcripts", help="Gzip oversized transcripts.")
    rotate.add_argument("--max-bytes", type=int, help="Threshold in bytes (default 10485760).")
    rotate.add_argument("--dry-run", action="store_true", help="Report without writing.")
    rotate.add_argument("--token", help="The two-phase token this invocation needs.")
    rotate.add_argument("--confirm", action="store_true", help="Refused for this verb (U-4).")

    issue = commands.add_parser("issue-token", help="Issue a single-use control token.")
    issue.add_argument("run")
    issue.add_argument("action", choices=tokens.ACTIONS + (tokens.ROTATION_ACTION,))
    issue.add_argument("--etape", help="The step this token is scoped to (retry only).")
    issue.add_argument("--ttl", default=tokens.DEFAULT_TTL_SECONDS, help="Seconds of validity.")

    monitoring = commands.add_parser("monitor", help="Local read-only monitoring window.")
    monitoring.add_argument("--interval", default=monitor.DEFAULT_INTERVAL, help="Seconds between polls.")

    commands.add_parser("mcp", help="MCP server over stdio: four read tools, gated mutations.")
    return cli


def _mutation_flags(command):
    command.add_argument("--token", help="A single-use token from issue-token.")
    command.add_argument(
        "--confirm", action="store_true", help="Ask on this terminal instead of using a token."
    )


def _require_0600_policy():
    """``ACHAT_REQUIRE_0600`` accepts only ``1``; any other value is misuse."""

    if state.REQUIRE_0600_VARIABLE not in os.environ:
        return
    if os.environ[state.REQUIRE_0600_VARIABLE] != "1":
        raise errors.UsageError(f"{state.REQUIRE_0600_VARIABLE} accepts only the value 1")


def _permissions(root):
    """The permission verdict, with its one warning and the fatal promotion."""

    verdict = state.measure_permissions(root)
    if verdict == state.PERMISSIONS_DEGRADED:
        logger.warning(
            "permissions: the state root does not enforce owner-only access on this filesystem"
        )
        if os.environ.get(state.REQUIRE_0600_VARIABLE) == "1":
            raise errors.StoreError(
                "the state root does not enforce owner-only access and "
                f"{state.REQUIRE_0600_VARIABLE} forbids continuing"
            )
    elif verdict == state.PERMISSIONS_UNMEASURED:
        logger.warning("permissions: the state root modes could not be measured")
    return verdict


def _open_reader(root):
    """A read-only store, or ``None`` when there is no store yet."""

    status = state.root_status(root)
    if status in (state.ROOT_MISSING, state.ROOT_NO_DATABASE):
        return None
    if status == state.ROOT_ZERO_BYTE:
        raise errors.StoreError("the state database is empty and cannot be read")
    if status == state.ROOT_UNUSABLE:
        raise errors.StoreError("the state directory cannot be read")
    return record.store_factory(root, read_only=True, allow_recovery=True)


def _open_writer(root):
    """The read-write store, refused rather than created when there is none."""

    status = state.root_status(root)
    if status in (state.ROOT_MISSING, state.ROOT_NO_DATABASE):
        raise errors.StoreError("there is no run state to control in this project")
    if status == state.ROOT_ZERO_BYTE:
        raise errors.StoreError("the state database is empty and cannot be opened")
    if status == state.ROOT_UNUSABLE:
        raise errors.StoreError("the state directory cannot be read")
    return record.store_factory(root)


def emit(rendered):
    """Print the lines, log the warnings, print the next steps."""

    for line in rendered.lines:
        print(line)
    for warning in rendered.warnings:
        logger.warning(warning)
    for text in rendered.nexts:
        print(f"Next: {text}")


def command_runs(args, root):
    _require_0600_policy()
    _permissions(root)
    store = _open_reader(root)
    if store is None:
        print(views.NO_RUNS)
        return errors.EXIT_OK
    with store:
        print("\n".join(views.runs_lines(store)))
    return errors.EXIT_OK


def command_status(args, root):
    _require_0600_policy()
    verdict = _permissions(root)
    store = _open_reader(root)
    if store is None:
        raise errors.StoreError(f"unknown run {args.run}")
    with store:
        if args.watch:
            def render(_moment):
                frame = views.watch_frame(
                    args.run, store, datetime.now(timezone.utc), permissions=verdict
                )
                return "\n".join(frame.lines)

            try:
                monitor.watch(render)
            except KeyboardInterrupt:
                return errors.EXIT_INTERRUPTED
            return errors.EXIT_OK
        emit(views.status(args.run, store, datetime.now(timezone.utc), permissions=verdict))
    return errors.EXIT_OK


def command_show(args, root):
    _require_0600_policy()
    _permissions(root)
    store = _open_reader(root)
    if store is None:
        raise errors.StoreError(f"unknown run {args.run}")
    with store:
        emit(
            views.show_lines(
                args.run, args.step, store, root, datetime.now(timezone.utc), ordinal=args.ordinal
            )
        )
    return errors.EXIT_OK


def command_transcript(args, root):
    _require_0600_policy()
    _permissions(root)
    store = _open_reader(root)
    if store is None:
        print(f"No transcripts for run {args.run}.")
        return errors.EXIT_OK
    with store:
        emit(
            views.transcript_lines(
                args.run,
                args.step,
                store,
                root,
                ordinal=args.ordinal,
                raw=args.raw,
                last=args.last,
            )
        )
    return errors.EXIT_OK


def _mutate(args, root, action, apply, confirmation):
    """Gate one mutation: preflight, then challenge or token, then the effect."""

    step = getattr(args, "step", None)
    _require_0600_policy()
    _permissions(root)
    channel = tokens.preflight(
        action, args.run, step=step, token=args.token, confirm=args.confirm
    )
    store = _open_writer(root)
    with store:
        if channel == tokens.CONFIRM_CHANNEL:
            if not tokens.challenge(action, args.run, step):
                raise errors.cancellation(action)
        else:
            tokens.require(store, args.run, action, step=step, token=args.token)
        apply(store)
        if channel == tokens.CONFIRM_CHANNEL:
            tokens.audit(action, args.run, step, tokens.ordinal_of(store, args.run, step))
    print(confirmation)
    return errors.EXIT_OK


def command_stop(args, root):
    return _mutate(args, root, "stop", lambda store: store.request_stop(args.run), "Stop requested.")


def command_resume(args, root):
    return _mutate(args, root, "resume", lambda store: store.resume(args.run), "Resume requested.")


def command_retry(args, root):
    return _mutate(
        args, root, "retry", lambda store: store.retry(args.run, args.step), "Retry scheduled."
    )


def command_issue_token(args, root):
    ttl = tokens.validate_ttl(args.ttl)
    tokens.validate_scope(args.action, args.etape)
    store = _open_writer(root)
    with store:
        token = tokens.issue(store, args.run, args.action, step=args.etape, ttl=ttl)
    print(f"Token: {token}")
    print(tokens.scope_line(args.action, args.run, args.etape))
    print(f"Expires: in {ttl}s")
    next_parts = [args.action, args.run]
    if args.etape:
        next_parts.append(args.etape)
    print(f"Next: {' '.join(next_parts)} --token {token}")
    return errors.EXIT_OK


def command_rotate(args, root):
    max_bytes = transcripts.DEFAULT_MAX_BYTES if args.max_bytes is None else args.max_bytes
    if max_bytes <= 0:
        raise errors.UsageError("--max-bytes must be a positive integer")
    if args.confirm:
        tokens.preflight(tokens.ROTATION_ACTION, confirm=True)  # U-4: rc 2, nothing rotated
    if not args.dry_run:
        tokens.preflight(tokens.ROTATION_ACTION, token=args.token)
        store = _open_writer(root)
        with store:
            tokens.require_rotation(store, args.token)
    store = _open_reader(root)
    if store is None:
        print("Nothing to rotate.")
        return errors.EXIT_OK
    with store:
        protected = views.protected_attempts(store)
        run_ids = [run["id"] for run in store.runs()]
    with ExitStack() as stack:
        locked = {
            run_id
            for run_id in run_ids
            if not stack.enter_context(
                record.try_run_lock(root, run_id, create=not args.dry_run)
            )
        }
        report = transcripts.rotate(
            root, protected=protected, locked_runs=locked, max_bytes=max_bytes, dry_run=args.dry_run
        )
    for line in transcripts.report_lines(report):
        print(line)
    return errors.EXIT_OK


def command_monitor(args, root):
    interval = monitor.validate_interval(args.interval)
    _require_0600_policy()
    from .monitoring import gui

    return gui.main(root=root, interval=interval)


def command_mcp(_args, root):
    from .monitoring import mcp

    return mcp.serve(root)


COMMANDS = {
    "runs": command_runs,
    "status": command_status,
    "show": command_show,
    "transcript": command_transcript,
    "stop": command_stop,
    "resume": command_resume,
    "retry": command_retry,
    "rotate-transcripts": command_rotate,
    "issue-token": command_issue_token,
    "monitor": command_monitor,
    "mcp": command_mcp,
}


def run(argv=None):
    """Parse, dispatch and return the exit code."""

    args = parser().parse_args(argv)
    root = state.state_root()
    setup_logging(verbose=args.verbose, root=root)
    logger.debug("verb=%s command=%s", args.command, getattr(args, "action", "-"))
    code = COMMANDS[args.command](args, root)
    logger.info("verb=%s rc=%s", args.command, code)
    return code


def _log_traceback():
    """Write the traceback to the log file only: stderr never carries one."""

    for handler in logger.handlers:
        if isinstance(handler, StateFileHandler) and handler.path.parent.is_dir():
            try:
                with handler.path.open("a", encoding="utf-8", newline="\n") as handle:
                    handle.write(traceback.format_exc())
            except OSError:
                pass


def main(argv=None):
    """The console-script entry point: never a traceback, never a local path."""

    try:
        return run(argv)
    except KeyboardInterrupt:
        return errors.EXIT_INTERRUPTED
    except errors.AchatError as error:
        print(errors.failure_line(error), file=sys.stderr)
        return error.exit_code
    except BrokenPipeError:
        return errors.EXIT_OK
    except Exception as error:  # noqa: BLE001 - the cause belongs in the log, not on stderr
        _log_traceback()
        print(
            "ERROR: the command failed "
            f"({type(error).__name__}); the log in the state root has the cause.",
            file=sys.stderr,
        )
        return errors.EXIT_FAILURE
