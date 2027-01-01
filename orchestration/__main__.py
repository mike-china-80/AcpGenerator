"""Local console for the Codex and ACP workflows."""

import argparse
import contextlib
import datetime
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from time import sleep

from . import __version__
from . import agents as agents_module
from . import control
from .control import INTERRUPT, MODEL_REFUSED, OPERATOR_INTERRUPT, OPERATOR_STOP, TerminalStatus
from . import delivery as delivery_module
from . import delegations as delegations_module
from . import flowmap as flowmap_module
from . import sandbox as sandbox_module
from . import implementation
from . import parallel
from . import projects
from . import textsafe
from . import views
from .backends import (
    AGENT_KINDS, AGENT_STEPS, AgyAcp, Claude, Codex, OllamaAcp, VibeAcp,
    agent_server_command,
    default_agent_kind, parse_outcome, step_prompt,
)

#: The kind a registered worker agent carries, by backend (`agents.SIGNATURES`).
WORKER_KINDS = {"vibe": "vibe-acp", "codex": "codex-app-server", "claude": "claude", "agy": "agy-acp",
                "ollama": "vibe-acp"}

from . import backends as backends_module
from .mcp import serve
from . import state
from .state import PHASES, Heartbeat, Store, WorkflowError, resolve_role_choices, roles_of
from . import transcripts
from .transcripts import TranscriptWriter, transcript_path

# Fix loop: in --max-retries mode, when one of these steps fails, the console
# re-queues its fixer step instead of retrying the check on the same result,
# so the agent corrects the work and the check runs again (review -> implement
# -> review -> ...). The retry budget still bounds the whole loop.
FIX_LOOP_TARGET = {"review": "implement"}

# §11.7: the first line of a `validate` result that leaves increments undelivered.
REMAINING_PREFIX = "Increments still to deliver: "


def retry_fix_target(name, result):
    """The step that fixes a failed ``name``, or ``None`` to run ``name`` itself again.

    A turn that ended with no structured result judged nothing, so there is nothing for the
    fixer to correct: the same step runs again.
    """
    if (result or "").strip().endswith("did not return a structured result."):
        return None
    return FIX_LOOP_TARGET.get(name)


def remaining_increments(result):
    """The increments a stored `validate` result still owes, or an empty list."""
    first = (result or "").partition("\n")[0]
    if not first.startswith(REMAINING_PREFIX):
        return []
    try:
        names = json.loads(first[len(REMAINING_PREFIX):])
    except ValueError:
        return []
    return names if isinstance(names, list) else []


def with_remaining(status, result, message):
    """Keep a `validate` attempt open while its OUTCOME lists undelivered increments."""
    names = (parse_outcome(message) or {}).get("remaining")
    if status not in ("passed", "failed") or not isinstance(names, list):
        return status, result
    names = [name.strip() for name in names if isinstance(name, str) and name.strip()]
    if not names:
        return status, result
    return "failed", f"{REMAINING_PREFIX}{json.dumps(names)}\n{result}"

# v1.17 (§11.2): the run entry phase. One domain (state.PHASES), one derived
# metavar, one help constant for the six actions that carry the flag, and five
# refusals - each a fixed literal, because a refusal that echoed the value would
# write an arbitrary operand into the operator's terminal.
PHASE_METAVAR = "{" + ",".join(PHASES) + "}"
PHASE_HELP = (
    "Phase recorded on the run entry and fixed afterwards: dev (default) records "
    "that the team_lead may bypass non-critical issues (agents/team_lead.md rule "
    "8); prod records that no bypass is taken. The phase gates no step. Refused "
    "on an existing run. A sandbox token is spent by the attempt that presents "
    "it, including one whose phase is refused."
)
PHASE_GLOSS = (
    "A run whose value is absent prints 'phase -'; a value outside dev and prod "
    "prints 'phase unknown'."
)
PHASE_REFUSAL = "Error: --phase must be dev or prod."
PHASE_FIXED_REFUSAL = "Error: --phase is set when the run is created; create a new run to change it."
PHASE_OPERAND_REFUSAL = "Error: --phase is required for sandbox_run and forbidden otherwise."


class _PinnedFormatter(argparse.HelpFormatter):
    """Render every help page at 80 columns, whatever COLUMNS says (§11.2).

    A page that followed the terminal width could not be byte-identical at 40,
    80 and 200 columns, and a line above 80 would break §5.2 item 8.
    """

    def __init__(self, prog, indent_increment=2, max_help_position=24, width=None):
        super().__init__(prog, indent_increment, max_help_position, width=80)


class _PinnedParser(argparse.ArgumentParser):
    """A parser whose formatter is pinned once, for itself and its subparsers.

    `add_subparsers` derives the subparser class from the parent, so this one
    seam covers every page and the module names the formatter once (`AC-30`).
    """

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("formatter_class", _PinnedFormatter)
        super().__init__(*args, **kwargs)


def parser():
    cli = _PinnedParser(description=__doc__)
    cli.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = cli.add_subparsers(dest="action", required=True)
    consult_run = commands.add_parser(
        "consult-run", help="Run one confirmed consultation to its end (started by the console).")
    consult_run.add_argument("consultation")
    consult_run.add_argument("--authority", required=True, metavar="HOST:PORT",
                             help="The loopback address of the console whose pages are shown.")
    create = commands.add_parser("create", help="Create a run without executing it.")
    kinds = create.add_subparsers(dest="kind", required=True)
    kinds.add_parser("vibe", help="Create a run driven by vibe-acp (default agent backend).").add_argument("request")
    kinds.add_parser("codex").add_argument("request")
    kinds.add_parser(
        "claude", help="Create a run driven by the Claude Code CLI (headless stream-json).",
    ).add_argument("request")
    kinds.add_parser(
        "agy", help="Create a run driven by Antigravity over ACP (`agy acp`).",
    ).add_argument("request")
    kinds.add_parser(
        "ollama", help="Create a run driven by a local Ollama model, through vibe-acp.",
    ).add_argument("request")
    for kind_parser in kinds.choices.values():
        # `R-OG-24.1`: another git repository as the target; the console keeps its state.
        kind_parser.add_argument("--project", default=None, metavar="PATH",
                                 help="Target project: a listed git repository (see the projects command).")
    for kind_parser in kinds.choices.values():
        kind_parser.add_argument("--max-parallel", default=None, metavar="N",
                                 help="Developers working at once on the declared tasks (default 20).")
    for kind_parser in kinds.choices.values():
        kind_parser.add_argument(
            "--phase", metavar=PHASE_METAVAR, default=None, help=PHASE_HELP,
        )
        # `R-OG-20.2`/`R-OG-20.3`: the same choice the page offers, from the
        # command line, stored with the run and used by every attempt of the step.
        kind_parser.add_argument(
            "--agent", default=None, metavar="NAME",
            help="Agent for every step (" + ", ".join(AGENT_KINDS) + ").",
        )
        kind_parser.add_argument(
            "--model", default=None, metavar="NAME",
            help="Model for every step, and the default of --choice.",
        )
        kind_parser.add_argument(
            "--choice", action="append", default=[], metavar="STEP:AGENT:MODEL",
            help="One step's own agent and model; repeatable. Empty parts keep the "
                 "--agent/--model value.",
        )
        # `R-OG-20.6`/`R-OG-20.7`: any role of `agents/` may carry its own pair.
        kind_parser.add_argument(
            "--role", action="append", default=[], metavar="ROLE:AGENT:MODEL",
            help="One role's own agent and model; repeatable. The role must be a "
                 "profile in agents/.",
        )
        # `R-OG-21.1`: the name the request's task branch takes, replacing the one
        # derived from the request. Same operand the window's Branch field sends.
        kind_parser.add_argument(
            "--branch", default=None, metavar="NAME",
            help="Name of the task branch this request begins on; the console "
                 "derives one from the request when it is absent.",
        )
    commands.add_parser("list", help="List existing runs.", description=PHASE_GLOSS)
    drop = commands.add_parser("drop", help="Delete a run with its steps, attempts and tokens.")
    drop.add_argument("run")
    drop.add_argument("--transcripts", action="store_true",
                      help="Also delete the run's captured transcripts directory.")

    for name, help_text in (
        ("start", "Run pending steps up to the next stop, failure, or approval."),
        ("status", "Show the state of each step."),
        ("stop", "Request a stop for the run."),
        ("fail", "Mark the run failed (a run with a live attempt is refused: stop it first)."),
        ("resume", "Continue a stopped run."),
        ("retry", "Start a new attempt for the named step only."),
        ("show", "Show the result and attempt history for a step."),
        ("approve", "Approve the current reviewed Codex plan."),
    ):
        command = commands.add_parser(name, help=help_text,
                                      description=PHASE_GLOSS if name == "status" else None)
        command.add_argument("run")
        if name == "start":
            # `R-OG-20.3`: the launch path starts a run from a spec file, and the
            # same choice the `create` form takes has to reach it (`I5`).
            command.add_argument("--agent", default=None, metavar="NAME",
                                 help="Agent for every step the run creates.")
            command.add_argument("--model", default=None, metavar="NAME",
                                 help="Model for every step, and the --choice default.")
            command.add_argument("--choice", action="append", default=[],
                                 metavar="STEP:AGENT:MODEL",
                                 help="One step's own agent and model; repeatable.")
            command.add_argument("--role", action="append", default=[],
                                 metavar="ROLE:AGENT:MODEL",
                                 help="One role's own agent and model; repeatable.")
            command.add_argument("--branch", default=None, metavar="NAME",
                                 help="Name of the task branch the request begins on.")
            command.add_argument("--max-parallel", default=None, metavar="N",
                                 help="Developers working at once on the declared tasks (default 20; "
                                      "1 runs them one at a time).")
            command.add_argument("--commit-spec", default=None, metavar="PATH",
                                 help="Commit the spec file's text at PATH (spec/bugfix/<date>-<id>.md) "
                                      "on the new task branch before the first step (R-OG-56.3).")
        if name in ("retry", "show"):
            command.add_argument("step")
        if name == "retry":
            command.add_argument(
                "--acknowledge-uncertain", action="store_true",
                help="Confirm that any partial effects have been checked before retrying.",
            )
            command.add_argument(
                "--agent", default=None, metavar="AGENT",
                help="Run the step with this agent from now on (R-OG-91); a failed, stopped or "
                     "pending step only, never one that is running; audited.")
            command.add_argument(
                "--model", default=None, metavar="MODEL",
                help="Run the step with this model from now on (R-OG-91); see --agent.")
        if name == "status":
            command.add_argument("--watch", action="store_true")
        if name in ("start", "resume", "retry"):
            command.add_argument(
                "--max-limit-wait", type=int, default=state.MAX_LIMIT_WAIT_SECONDS,
                metavar="SECONDS",
                help="Wait for a usage limit to reset, up to SECONDS (default 86400), then run "
                     "the step again by itself without spending a retry; a reset further away "
                     "stops the run, and 0 never waits.",
            )
        if name == "start":
            command.add_argument(
                "--phase", metavar=PHASE_METAVAR, default=None, help=PHASE_HELP,
            )
            command.add_argument(
                "--project", default=None, metavar="PATH",
                help="Target project: a listed git repository (see the projects command).",
            )
            command.add_argument(
                "--max-retries", type=int, default=50, metavar="N",
                help="Auto-retry a failed step up to N times (default 50); each previous "
                     "failure is fed back to the agent in the next attempt. Also "
                     "auto-approves a passed plan-review and continues into implement.",
            )
            command.add_argument(
                "--acknowledge-uncertain", action="store_true",
                help="Let the --max-retries loop also retry an uncertain step "
                     "(partial effects assumed checked).",
            )
            command.add_argument(
                "--no-deliver", action="store_true",
                help="Do not auto-deliver (merge to master + push + release) when the run completes.",
            )
            command.add_argument(
                "--stdin", action="store_true",
                help="Prompt on a terminal for operator decisions. Without it the console "
                     "never reads stdin: decisions are printed and the run exits 1.",
            )
    transcript = commands.add_parser(
        "transcript",
        help="Show the captured ACP transcript of a step attempt, or an external agent transcript.",
    )
    transcript.add_argument("run", nargs="?", help="Run id (run mode; omit with --external).")
    transcript.add_argument("step", nargs="?", help="Step name (run mode; omit with --external).")
    transcript.add_argument("--attempt", type=int, default=None, help="Run mode: select an attempt id.")
    transcript.add_argument("--raw", action="store_true", help="Print the stored JSONL lines.")
    transcript.add_argument("--last", type=int, default=None, help="Limit pretty output to the last N records.")
    transcript.add_argument("--follow", action="store_true",
                            help="Run mode: tail -f equivalent — print the tail, then stream new lines (v1.6).")
    transcript.add_argument("--external", choices=("codex", "vibe"), default=None,
                            help="External mode: read an agent transcript the console does not drive.")
    transcript.add_argument("--thread", default=None, help="External mode: session/thread id; omit to list sessions.")
    usage = commands.add_parser(
        "usage", help="Show the usage of every agent and provider, from the one function the web page uses "
                      "(R-OG-96): a value or a one-sentence reason, never an empty line.")
    usage.add_argument("--refresh", action="store_true",
                       help="Read every provider's client first (the operator's own request) and store the reading.")
    usage.add_argument("--json", action="store_true", help="Print the lines as JSON.")
    agents = commands.add_parser("agents", help="Detect, discover, list, and control local agents.")
    agents_sub = agents.add_subparsers(dest="agents_action", required=True)
    detect = agents_sub.add_parser("detect", help="Scan processes and refresh the registry.")
    detect.add_argument("--json", action="store_true", help="Print the detection report as JSON.")
    agents_sub.add_parser("list", help="List registered agents merged with a live scan (no writes).")
    discover = agents_sub.add_parser("discover", help="Query configured ACP servers (thread/list, read-only).")
    discover.add_argument("--json", action="store_true", help="Print the discovery report as JSON.")
    discover.add_argument("--command", action="append", default=[], metavar="NAME=ARGV",
                          help="Add an ACP server to query (repeatable).")
    interrupt = agents_sub.add_parser("interrupt", help="Send ACP turn/interrupt to a managed agent only.")
    interrupt.add_argument("agent", help="Agent id from the registry.")
    kill = agents_sub.add_parser("kill", help="Terminate a registered agent process tree (managed or external).")
    kill.add_argument("agent", help="Agent id from the registry.")
    prune = agents_sub.add_parser("prune", help="Delete registry rows for agents no longer running.")
    prune.add_argument("--json", action="store_true", help="Print the prune report as JSON.")
    test_cmd = commands.add_parser(
        "test", help="Run the test suite, sharded over --jobs N worker processes (`R-OG-26.2`).")
    test_cmd.add_argument("--jobs", default=None, metavar="N",
                          help="Worker processes (default: the CPUs, at most 8; 1 is the serial run).")
    project_cmd = commands.add_parser(
        "projects", help="The allow-list of target projects: add, list, remove (`R-OG-24.3`).")
    project_sub = project_cmd.add_subparsers(dest="projects_action", required=True)
    project_sub.add_parser("add", help="Add a git repository to the allow-list (checked first).").add_argument("path")
    project_sub.add_parser("list", help="List the allowed projects.")
    project_sub.add_parser("remove", help="Take a path off the allow-list; the project is not touched.").add_argument("path")
    issue = commands.add_parser("issue-token", help="Issue a one-time token for an MCP control action (phase 1 of 2).")
    issue.add_argument("run", nargs="?", help="Run id (run actions), or omit with --sandbox NAME (v1.7 sandbox actions).")
    issue.add_argument("operation", metavar="OPERATION",
                       choices=("stop", "resume", "retry",
                                "sandbox_create", "sandbox_run", "sandbox_stop", "sandbox_remove"),
                       help="One of stop, resume, retry, sandbox_create, sandbox_run, "
                            "sandbox_stop, sandbox_remove.")
    issue.add_argument("--sandbox", default=None, metavar="NAME",
                       help="Issue the token for a v1.7 sandbox action on sandbox NAME instead of a run.")
    issue.add_argument("--step", default=None, help="Step name (required for retry, forbidden otherwise).")
    issue.add_argument("--ttl", type=int, default=300, help="Token lifetime in seconds (default 300).")
    issue.add_argument("--phase", metavar=PHASE_METAVAR, default=None, help=PHASE_HELP)
    issue.add_argument("--acknowledge-uncertain", action="store_true",
                       help="Retry only: confirm partial effects were checked.")
    questions = commands.add_parser(
        "questions",
        help="Print a run's open operator questions, in the block of §11.5 (`R-A-24`).",
    )
    questions.add_argument("run")
    rotate = commands.add_parser("rotate-transcripts", help="Gzip oversized transcripts (0600) and truncate them.")
    rotate.add_argument("--max-bytes", type=int, default=10_485_760)
    rotate.add_argument("--dry-run", action="store_true", help="List would-rotate files without writing.")
    sandbox = commands.add_parser("sandbox", help="Dev sandboxes over ACP (v1.7): create/list/run/stop/remove.")
    sandbox_sub = sandbox.add_subparsers(dest="sandbox_action", required=True)
    sb_create = sandbox_sub.add_parser("create", help="Create a git worktree sandbox under build/worktrees/.")
    sb_create.add_argument("name")
    sb_create.add_argument("--base", default=None, help="Git ref to check out (default: current HEAD).")
    sb_list = sandbox_sub.add_parser("list", help="List sandboxes with their managed agent and run (read-only).")
    sb_list.add_argument("--json", action="store_true")
    sb_run = sandbox_sub.add_parser("run", help="Spawn the ACP agent in the sandbox and start a run.")
    sb_run.add_argument("name")
    sb_run.add_argument("request")
    sb_run.add_argument("--phase", metavar=PHASE_METAVAR, default=None, help=PHASE_HELP)
    sb_run.add_argument("--display", action="store_true",
                        help="Grant this one run the console's display variables "
                             "(DISPLAY, WAYLAND_DISPLAY, XAUTHORITY) so a forwarded GUI "
                             "under ssh -X/-Y or WSLg can render. The grant dies with the "
                             "run; without it the child gets the static allowlist only.")
    sb_stop = sandbox_sub.add_parser("stop", help="Interrupt the sandbox's managed agent (§9.3).")
    sb_stop.add_argument("name")
    sb_remove = sandbox_sub.add_parser("remove", help="Remove the sandbox worktree (destructive; containment re-checked).")
    sb_remove.add_argument("name")
    sb_remove.add_argument("--force", action="store_true",
                           help="Skip the worktree-dirty check only; never the running-turn check.")
    deliver_cmd = commands.add_parser(
        "deliver",
        help="Merge the current task branch into master (--no-ff), push, verify, "
             "and optionally cut a vX.Y.Z release branch + tag.",
    )
    deliver_cmd.add_argument("--release", action="store_true",
                             help="Also create the release branch and annotated tag at the published "
                                  "commit; the version is the first row of the version table of "
                                  "spec/orchestrator_gui.md (delivery.spec_release), never passed as an argument.")
    deliver_cmd.add_argument("--no-push", action="store_true", help="Merge locally only; do not push.")
    commands.add_parser("mcp", help="Run the stdio MCP server (read-only tools; mutating tools need a token).")
    web_cmd = commands.add_parser(
        "web",
        help="Serve the console page on loopback, read-only (component v2.1, section 14).",
        description="Serve one read-only page over the console state on 127.0.0.1 only. "
                    "The page is read-only in this build: the host-side write service is a "
                    "later increment.",
    )
    web_cmd.add_argument(
        "--root", type=Path, default=None,
        help="Console state root carrying state.sqlite3 (default: ./.acp-orchestrator).")
    web_cmd.add_argument(
        "--port", type=int, default=0,
        help="Loopback port to bind; 0 (default) binds a free port and prints it.")
    gui_cmd = commands.add_parser("agent-monitoring", help="Open the local desktop agent-monitoring GUI (tkinter, stdlib only).")
    gui_cmd.add_argument("--interval", type=float, default=2.0,
                         help="Poll interval in seconds for the read-only panes (default 2).")
    return cli


def show_status(store, run_id, watch):
    previous = None
    while True:
        lines = views.status_lines(store, run_id)
        if lines != previous:
            print("\n".join(lines), flush=True)
            previous = lines
        if not watch:
            return
        sleep(1)


def show_history(store, run_id, step):
    print(views.history_text(store, run_id, step))


# §11.8: in dev, how many times `review` or `validate` may send the work back.
DEV_MAX_RETURNS = 2


def dev_acceptance(store, run, name, status, result):
    """Accept a repeatedly refused check in dev, keeping its findings (§11.8)."""
    if (
        run["phase"] != "dev" or name not in ("review", "validate")
        or status != "failed" or remaining_increments(result)
    ):
        return status, result
    returns = 0
    for attempt in reversed(store.history(run["id"], name)):
        if attempt["status"] in ("running", "stopped", "uncertain"):
            continue
        if attempt["status"] != "failed" or remaining_increments(attempt["result"]):
            break
        returns += 1
    if returns < DEV_MAX_RETURNS:
        return status, result
    return "passed", f"Accepted in dev with reservations after {returns} returns:\n{result}"


def run_role_choices(args, workspace):
    """`R-OG-20.7`: one agent and model per role, from ``--role ROLE:AGENT:MODEL``.

    The role must be a profile this worktree carries, so the set is the file set of
    `agents/*.md` and never a list typed here. An unknown role is refused before a
    run exists, which is the "never ignore it" limb of the clause: a choice the
    console cannot use is an error, not a line it silently drops.
    """

    entries = getattr(args, "role", None) or []
    if not entries:
        return {}, roles_of(workspace)
    roles = roles_of(workspace)
    chosen = {}
    for entry in entries:
        parts = str(entry).split(":", 2)
        if len(parts) != 3:
            raise WorkflowError("--role wants ROLE:AGENT:MODEL.")
        role, agent, model = parts
        chosen[role] = (agent or None, model or None)
    # Resolving here refuses an unknown role before any row is written.

    resolve_role_choices(chosen, roles)
    return chosen, roles


def run_choices(args, steps):
    """`R-OG-20.2`: one agent and model for every step, with per-step overrides.

    ``--agent``/``--model`` are the "apply to all" default the clause asks for, and
    ``--choice STEP:AGENT:MODEL`` overrides one step. An empty part keeps the
    default, so `--model fast --choice implement::slow` is a legal expression of
    "fast everywhere, slow to implement". An unknown step name is refused here,
    before a run exists, rather than stored and ignored.
    """

    names = list(steps)
    agent = getattr(args, "agent", None)
    model = getattr(args, "model", None)
    choices = {name: (agent, model) for name in names} if (agent or model) else {}
    for entry in getattr(args, "choice", None) or []:
        parts = str(entry).split(":", 2)
        if len(parts) != 3:
            raise WorkflowError("--choice wants STEP:AGENT:MODEL.")
        step, step_agent, step_model = parts
        if step not in names:
            raise WorkflowError("--choice names a step this run does not carry.")
        choices[step] = (step_agent or agent, step_model or model)
    return choices


def _refuse_unknown_models(root, default_agent, choices, role_choices):
    """`R-OG-80.1`: `create` judges every chosen model before a run or a branch exists."""

    state.refuse_local_role_pairs(default_agent, choices, role_choices)
    from .bridge import catalogue_refusal  # lazy: the service module is a heavy import

    steps = {step: (agent or default_agent, model) for step, (agent, model) in choices.items()}
    # With no choice at all the run's own agent still runs a model (`R-OG-75.4`).
    refusal = catalogue_refusal(root, steps or {"": (default_agent, None)}, role_choices)
    if refusal:
        raise WorkflowError(refusal)


def _chosen(row, column):
    """One stored choice from a row that may predate the column (`R-OG-20.3`)."""

    if row is None or column not in row.keys():
        return None
    value = row[column]
    return value or None


def _record_interface(store, attempt_id, agent):
    """Record the interface this attempt was driven through (`R-OG-32.2`).

    Best effort by design: a backend that names no interface (a test double) records
    nothing, and a refused value never fails the step it describes.
    """

    interface = getattr(agent, "interface", None)
    if not isinstance(interface, str) or not interface:
        return
    served = getattr(agent, "model_served", None)
    try:
        store.record_interface(attempt_id, interface, served if isinstance(served, str) else None)
    except WorkflowError:
        try:
            store.record_interface(attempt_id, interface, None)
        except WorkflowError:
            pass


def declared_tasks(workspace, run):
    """The run's declared implementation tasks, or ``[]`` when its plan declares none (`R-OG-23.1`).

    A malformed or cyclic declaration raises :class:`parallel.PlanError`, which the
    step reports as failed, naming the task.
    """

    path = Path(workspace) / "docs" / "plans" / f"run-{run['id']}-plan.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    return parallel.parse_tasks(text)


def plan_coverage_errors(workspace, run):
    """The `R-OG-81.2` errors of the run's recorded plan, or ``[]`` when it passes.

    The plan file is the one ``record_plan`` wrote for the step. A block
    :func:`parallel.parse_tasks` refuses keeps its refusal, reported as one
    ``Error:`` line.
    """

    path = Path(workspace) / "docs" / "plans" / f"run-{run['id']}-plan.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    try:
        tasks = parallel.parse_tasks(text)
    except parallel.PlanError as exc:
        return [f"Error: {exc}"]
    return parallel.validate_plan_coverage(text, tasks)


def _stop_requested(directory, run_id):
    """Whether this process was interrupted or the run stopped; safe from a worker thread."""

    if INTERRUPT.requested:
        return True
    with contextlib.closing(sqlite3.connect(directory / "state.sqlite3", timeout=5)) as db:
        row = db.execute("SELECT paused FROM runs WHERE id = ?", (run_id,)).fetchone()
    return bool(row and row[0])


def _task_turn(directory, run, attempt_id, kind, path, prompt, label, reasons, model=None):
    """One agent turn in ``path``; returns ``(ok, text)``. A developer and the Project Lead both use it.

    A turn the agent client interrupted, and a refused model, are added to
    ``reasons``: they end the whole step without a retry (`R-OG-74.3`).
    """

    backend = {"vibe": VibeAcp, "codex": Codex, "claude": Claude, "agy": AgyAcp, "ollama": OllamaAcp}[kind]
    transcript = None
    try:
        transcript = TranscriptWriter(transcript_path(directory, run["id"], label, attempt_id))
    except WorkflowError:
        transcript = None
    arguments = {"transcript": transcript, "env": None}
    if kind == "claude":
        arguments["write"] = True
    if model:
        arguments["model"] = model
    database = tracker = None
    try:
        with backend(path, **arguments) as agent:
            if kind in delegations_module.REPORTING_KINDS:
                # `R-OG-64.7` / `R-OG-77.3`: a declared task's delegations are recorded like a
                # step's, for every kind in the one declared set. This runs in a worker thread,
                # so it takes its own connection.
                database = sqlite3.connect(directory / "state.sqlite3", timeout=5)
                tracker = delegations_module.step_tracker(
                    database, run["id"], "implement", flowmap_module.profile_ids(path))
                agent.on_message = tracker.feed
            session_id = agent.start_or_resume(None, write=True)
            try:
                status, result = agent.run(
                    session_id, prompt, stopped=lambda: _stop_requested(directory, run["id"]),
                    record_turn=lambda turn_id: None,
                )
            finally:
                if tracker is not None:
                    tracker.finish()
                    database.close()
    except backends_module.ModelRefused:
        reasons.append(MODEL_REFUSED)
        raise
    if status == "stopped":
        reasons.append(OPERATOR_STOP)
    return status == "passed", result


def run_declared_tasks(store, workspace, run, attempt_id, kind, tasks, model=None):
    """The implement step of a plan that declares tasks: parallel, merged, recorded (`R-OG-23`)."""

    limit = parallel.parse_max_parallel(run["max_parallel"] if "max_parallel" in run.keys() else None)
    if kind == "ollama":
        limit = 1  # one local model serves one developer at a time
    print(f"implement: {len(tasks)} declared tasks, at most {limit} at once", flush=True)
    directory, reasons = store.directory, []
    chosen = {"model": model} if model else {}

    def turn(path, task, prompt):
        return _task_turn(directory, run, attempt_id, kind, path, prompt, f"implement-{task.id}",
                          reasons, **chosen)

    def conflict_turn(prompt):
        return _task_turn(directory, run, attempt_id, kind, Path(workspace), prompt,
                          "implement-merge", reasons, **chosen)

    status, result = implementation.run_implementation(
        store, workspace, run, tasks, limit, turn, conflict_turn,
        log=lambda text: print(f"implement: {text}", flush=True), agent_kind=kind,
    )
    if status == "passed":
        # `R-OG-26.3`: one full-suite gate after the last merge; the per-task checks never replace it.
        status, result = implementation.full_suite_gate(
            store, workspace, run, limit, log=lambda text: print(f"implement: {text}", flush=True),
        )
    if status != "passed" and reasons:
        status = TerminalStatus(status, reasons[0])
    return status, result, []


def execute_step(store, workspace, run, step, attempt_id, operator_answers=None):
    """Run one step attempt; returns (status, result, questions) where questions
    are the operator decisions the agent asked for in its OUTCOME (if any)."""
    run_id = run["id"]
    attempt = store.attempt(attempt_id)
    started = False
    try:
        transcript = None
        try:
            transcript = TranscriptWriter(
                transcript_path(store.directory, run_id, step["name"], attempt_id)
            )
        except WorkflowError:
            pass  # Unsafe step name: skip capture rather than fail the turn.
        # `R-OG-20.3`: the pair the step was created with, taken from the attempt's
        # own snapshot, so a retried step runs what the operator chose for it.
        agent_choice = _chosen(attempt, "agent")
        model_choice = _chosen(attempt, "model")
        run_kind = run["kind"]
        if agent_choice:
            if agent_choice not in AGENT_KINDS:
                return "failed", (
                    f"The step's agent {agent_choice} is not available on this "
                    "machine. No other agent was used."
                ), []
            kind = agent_choice
        elif run_kind in AGENT_KINDS:
            kind = run_kind  # the run's kind selects the backend explicitly
        else:
            kind = default_agent_kind()
        if kind is None:
            return "failed", "No ACP agent server on PATH (vibe-acp or codex app-server).", []
        store.record_agent(attempt_id, kind)  # `R-OG-40.1`: the agent that runs it
        if kind in ("claude", "agy", "ollama") and agent_server_command(kind) is None:
            # `R-OG-32.1`: no silent fallback to another agent.
            return "failed", (
                f"The step's agent {kind} is not installed on this machine. "
                "No other agent was used."
            ), []
        if kind == "ollama":
            from .bridge import run_model_refusal  # lazy: the service module is a heavy import

            refusal = run_model_refusal(store.directory, kind, model_choice)
            if refusal:
                return TerminalStatus("failed", MODEL_REFUSED), refusal, []
        if model_choice:
            # `R-OG-20.4`: a model this agent cannot be told to use, or one a fresh catalogue
            # does not list, fails the step by name, with no other model in its place. It is
            # judged before a declared task starts (`R-OG-80.1`).
            _argv, refusal = backends_module.select_model(kind, model_choice)
            warning = ""
            if refusal is None:
                from .bridge import judge_model  # lazy: the service module is a heavy import

                refusal, warning = judge_model(store.directory, kind, model_choice)
            if refusal:
                return TerminalStatus("failed", MODEL_REFUSED), refusal, []
            if warning:
                print(warning, flush=True)
        if step["name"] == "implement":
            # `R-OG-23.1`: a plan that declares tasks runs them in parallel (one developer
            # per task, its own worktree); a plan that declares none runs as before.
            tasks = declared_tasks(workspace, run)
            if tasks:
                return run_declared_tasks(store, workspace, run, attempt_id, kind, tasks,
                                          model=model_choice)
        prompt = step_prompt(store, run, step, operator_answers, agent=kind)
        # Looked up at call time, by name, so a test double bound to one name is honoured.
        backend = {"vibe": VibeAcp, "codex": Codex, "claude": Claude, "agy": AgyAcp, "ollama": OllamaAcp}[kind]
        # OD-17 (spec section 19.1): a sandbox run's child works in the sandbox
        # worktree and gets the default-deny allowlist plus this run's display
        # grant, handed here and then to Popen's cwd and env; any other run keeps
        # the console's workspace and inherits the console's environment.
        child_env = None
        child_workspace = workspace
        sandbox_row = store.sandbox_for_run(run_id)
        if sandbox_row is not None:
            child_env = sandbox_module.spawn_env(store.run_env(run_id))
            child_workspace = sandbox_module.resolve_contained(workspace, sandbox_row["path"])
        # The model is passed only when the step has one: a backend that carries no
        # model operand is the shape every existing call site and test double has,
        # and an absent choice must not change the call it makes (`R-OG-20.3`).
        backend_arguments = {"transcript": transcript, "env": child_env}
        if model_choice:
            backend_arguments["model"] = model_choice
        if kind == "claude":
            # The headless CLI takes its permission mode on the command line, so the
            # write access of the step is known before the child starts.
            backend_arguments["write"] = step["name"] == "implement"
        with backend(child_workspace, **backend_arguments) as agent:
            worker_agent = store.register_worker_agent(
                run_id, attempt_id, getattr(agent.process, "pid", None),
                agents_module.mask_command(" ".join(agent.command)),
                endpoint=json.dumps(agent.command),
                kind=WORKER_KINDS[kind],
            )
            tracker = None
            if kind in delegations_module.REPORTING_KINDS:
                # `R-OG-64.1` / `R-OG-64.7`: each delegation the agent reports is recorded as it
                # ends, for every kind in the one declared set.
                tracker = delegations_module.step_tracker(
                    store.db, run_id, step["name"], flowmap_module.profile_ids(workspace))
                agent.on_message = tracker.feed
            try:
                previous_session = step["thread_id"] if step["status"] == "stopped" else None
                session_id = agent.start_or_resume(previous_session, write=step["name"] == "implement")
                if store.run(run_id)["paused"]:
                    if previous_session:
                        store.record_context(attempt_id, previous_session)
                    return "stopped", "Stop requested before the agent turn started.", []
                store.record_context(attempt_id, session_id)
                _record_interface(store, attempt_id, agent)
                started = True
                status, result = agent.run(
                    session_id, prompt, stopped=lambda: store.run(run_id)["paused"],
                    record_turn=lambda turn_id: store.record_context(attempt_id, session_id, turn_id),
                )
                recorded = None
                if step["name"] in ("plan", "plan-review") and status != "stopped":
                    recorded = delivery_module.record_plan(
                        child_workspace, run, step["name"], status,
                        getattr(agent, "last_message", ""),
                    )
                if step["name"] == "plan-review" and recorded is not None:
                    # `R-OG-81.2`: the recorded plan is validated; a plan with several
                    # increments that declares neither an acp-tasks block nor the shared
                    # serial file fails the step with one Error: line per problem.
                    errors = plan_coverage_errors(child_workspace, run)
                    if errors:
                        status = "failed"
                        result = "\n".join(errors + ([result] if result else []))
                if step["name"] != "implement" and status != "stopped":
                    outcome = parse_outcome(getattr(agent, "last_message", ""))
                    delivery_module.record_consultations(
                        child_workspace, run, step["name"], (outcome or {}).get("consulted"))
                if step["name"] == "validate":
                    status, result = with_remaining(
                        status, result, getattr(agent, "last_message", ""))
                # Only a verdict the agent actually gave can be accepted.
                if parse_outcome(getattr(agent, "last_message", "")) is not None:
                    refused = status == "failed"
                    status, result = dev_acceptance(store, run, step["name"], status, result)
                    if refused and status == "passed":
                        delivery_module.record_reservation(
                            child_workspace, run, step["name"], result)
                if step["name"] in delivery_module.REPORT_STEPS:
                    # `R-OG-98`: a read-only step cannot commit its report; the console does,
                    # on the final verdict, so a `dev` acceptance is covered too.
                    delivery_module.record_report(child_workspace, run, step["name"], status)
                return status, result, getattr(agent, "last_questions", [])
            finally:
                if tracker is not None:
                    tracker.finish()
                _record_interface(store, attempt_id, agent)  # now with the served model
                store.clear_worker_agent(worker_agent)
    except backends_module.ModelRefused as exc:
        return TerminalStatus("failed", MODEL_REFUSED), str(exc), []
    except (WorkflowError, OSError, KeyError, ValueError) as exc:
        return ("uncertain" if started else "failed"), str(exc), []
    except KeyboardInterrupt:
        return TerminalStatus("uncertain", OPERATOR_INTERRUPT), interrupted_result(step["name"]), []


def interrupted_result(step):
    """What an interrupted attempt records and the run page shows (`R-OG-74.5`)."""

    return (f"Interrupted by the operator at step {step}; not retried. "
            "Check for partial work before retrying.")


def ask_operator(questions):
    """Prompt the operator for each open question; returns [(question, answer), ...].

    answer is None when the operator skipped the question (Enter). Choices are
    selected by number; free text otherwise. The prompt echoes the question's own
    text, so it goes through `write_block` for the same reason the block does: a
    French question keeps its accents on a console whose stdout is `cp1252`.
    """
    answers = []
    for index, question in enumerate(questions, 1):
        INTERRUPT.check()
        text = question["question"]
        choices = question["choices"]
        write_block(f"\nOperator decision {index}/{len(questions)}: {text}")
        if choices:
            for choice_index, choice in enumerate(choices, 1):
                write_block(f"  {choice_index}) {choice}")
            while True:
                raw = input(f"Choose 1-{len(choices)} (Enter to skip): ").strip()
                if not raw:
                    answers.append((text, None))
                    break
                if raw.isdigit() and 1 <= int(raw) <= len(choices):
                    answers.append((text, choices[int(raw) - 1]))
                    break
                print(f"Invalid choice: {raw!r}", flush=True)
        else:
            answer = input("Answer (Enter to skip): ").strip()
            answers.append((text, answer or None))
    return answers


def write_block(text, stream=None):
    """Write one console block as UTF-8, whatever the console's locale is.

    `R-A-24` as amended by `S1-54` binds the questions block to printable UTF-8,
    and a Windows console whose stdout carries `cp1252` raises
    `UnicodeEncodeError` on the first accented character. One helper, two
    branches: a stream with a `buffer` gets the encoded bytes after its own text
    is flushed, and a stream without one - `io.StringIO` under a test's
    `redirect_stdout`, or a caller that supplied its own writer - gets the
    decoded text, so the block prints the same characters on both. The stream is
    resolved at call time, never at import, so a redirect is honoured.
    """
    target = stream if stream is not None else sys.stdout
    data = text + "\n"
    buffer = getattr(target, "buffer", None)
    if buffer is None:
        target.write(data)
        target.flush()
        return
    target.flush()
    buffer.write(data.encode("utf-8"))
    buffer.flush()


def print_questions(store, run_id, attempt_id, questions):
    """Persist a step's open questions, then print the block of §11.5.

    The write comes first, so the case that prints them is the case that records
    them: a run that blocks leaves a register a later `questions RUN_ID` reads,
    and `R-A-20`'s printed sentence stays the one a person sees. `R-A-24`'s form
    is `views.questions_text`, so the console and the verb print the same bytes,
    and both go through `write_block` so a French question keeps its accents.
    """
    try:
        store.record_questions(run_id, attempt_id, questions)
    except (WorkflowError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
    print("The agent needs operator decisions (rerun start with --stdin to answer):", flush=True)
    write_block(views.questions_text(store, run_id))


def another_run_in_progress(store, run_id=None, checkout=None):
    """Whether a run other than `run_id` holds this checkout (`R-OG-21.2`).

    One sentence per refusal needs one predicate: a run is in progress when one of
    its attempts is `running`. The run about to be created has no row yet, so it
    cannot count itself. `R-OG-88.3`: a run holds the checkout it was created on, so a
    run on one project never blocks a run on another; ``checkout`` names the checkout
    the new run begins on, and a run that recorded none is the console's own.
    """

    for run in store.list_runs():
        if run["id"] == run_id:
            continue
        if checkout is not None:
            held = run["checkout"] if "checkout" in run.keys() else None
            if held and os.path.normcase(os.path.abspath(str(held))) != os.path.normcase(
                    os.path.abspath(str(checkout))):
                continue
            if not held and ("project" in run.keys() and run["project"]):
                continue
        current = store.current(run["id"])
        if current is not None and current["status"] == "running":
            return True
    return False


def begin_task_branch(store, workspace, request, name=None, run_id=None):
    """Create the request's own `task/<id>` before its first step (`R-OG-21.1`).

    Returns the record to store with the run, or ``None`` when the checkout is not
    a git repository: a workspace with no repository has no branch to create, and
    every fixture workspace is in that state (`RD-491`). A repository is asked for
    the branch, and the three refusals of `R-OG-21.2` reach the operator as one
    `Error: ` line before any run row exists.
    """

    if not delivery_module.is_git_repository(workspace):
        return None
    return delivery_module.create_task_branch(
        workspace, request, run_id=run_id, name=name,
        running_fn=lambda: another_run_in_progress(store, run_id, workspace),
    )


#: `R-OG-56.3`: the one place a bug-fix specification is committed, by date and id.
BUGFIX_SPEC_PATH = re.compile(r"spec/bugfix/\d{4}-\d{2}-\d{2}-[0-9a-f]{8}\.md")


def commit_spec(where, relative, text, run_id):
    """Write ``text`` at ``relative`` and commit it on the checkout's new task branch.

    Only the bug-fix path is admitted, so the option can write nothing else, and the
    commit lands on the branch the run has just created, never on the default branch.
    """

    if not BUGFIX_SPEC_PATH.fullmatch(relative or ""):
        raise WorkflowError("--commit-spec takes a spec/bugfix/<date>-<id>.md path.")
    target = Path(where) / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    delivery_module.default_git(where, "add", "--", relative)
    delivery_module.default_git(
        where, "commit", "-m", f"spec(bugfix): the answers of the operator, run {run_id}", "--", relative)


def wait_out_usage_limit(store, run_id, step, result, args, clock=None, sleeper=None,
                         log=None):
    """`R-OG-50.1` to `R-OG-50.4`: wait for a usage limit to reset, then retry the step.

    Returns ``"resumed"`` when the wait ended and the step was made ready again (no
    ``--max-retries`` is spent), ``"stopped"`` when a stop request ended the wait, and
    ``"refused"`` when the run must stop as `R-OG-37.1` says: no readable reset time,
    a reset beyond the bound, or ``--max-limit-wait 0``. ``clock`` and ``sleeper`` are
    the seams a test replaces; the beat is a line printed every slice of at most
    :data:`delivery.LIMIT_WAIT_SLICE_SECONDS`.
    """

    clock = clock or (lambda: datetime.datetime.now(datetime.timezone.utc))
    sleeper = sleeper or sleep
    log = log or (lambda line: print(line, flush=True))
    message = delivery_module.usage_limit_message(result)
    reset, note = delivery_module.usage_limit_reset(result, clock())
    bound = getattr(args, "max_limit_wait", state.MAX_LIMIT_WAIT_SECONDS)
    if note:
        log(f"{step['name']}: {note}")
    if reset is None:
        log(f"{step['name']}: usage limit reached ({message}); no time of reset could be "
            "read, stopping without a retry. Resume the run after the reset.")
        return "refused"
    stamp = reset.isoformat(timespec="seconds")
    wait = (reset - clock()).total_seconds()
    if bound <= 0 or wait > bound:
        log(f"{step['name']}: usage limit reached ({message}); the reset at {stamp} is "
            f"{'beyond' if bound > 0 else 'not waited for with'} --max-limit-wait {bound}, "
            "stopping without a retry. Resume the run after the reset.")
        return "refused"
    log(f"{step['name']}: usage limit reached ({message}); waiting until {stamp} "
        "and resuming by itself (no retry is spent).")
    store.set_waiting(run_id, reset)
    try:
        while True:
            INTERRUPT.check()
            row = store.run(run_id)
            if row["paused"]:
                log(f"{step['name']}: stop requested while waiting; the step is not run again.")
                return "stopped"
            if not row["resume_at"]:
                log(f"{step['name']}: the run was marked failed while waiting; the step is not run again.")
                return "stopped"
            left = (reset - clock()).total_seconds()
            if left <= 0:
                break
            sleeper(min(left, state.LIMIT_WAIT_SLICE_SECONDS))
            left = (reset - clock()).total_seconds()
            if left > 0:
                log(f"{step['name']}: waiting for the usage limit to reset at {stamp} "
                    f"({int(left)} s left)")
    finally:
        store.clear_waiting(run_id)
    if store.run(run_id)["paused"]:
        log(f"{step['name']}: stop requested while waiting; the step is not run again.")
        return "stopped"
    log(f"{step['name']}: the usage limit has reset; running the step again.")
    store.retry(run_id, step["name"], True)
    return "resumed"


def continuation(store, run_id):
    """The line that says how to go on after an interrupt outside an attempt (`R-OG-74.2`)."""

    current = store.current(run_id)
    if current is not None and current["status"] in ("failed", "uncertain"):
        flag = " --acknowledge-uncertain" if current["status"] == "uncertain" else ""
        return (f"Interrupted at step {current['name']}. To continue: python -m orchestration "
                f"retry {run_id} {current['name']}{flag}")
    step = current["name"] if current is not None else "delivery"
    return f"Interrupted before step {step}. To continue: python -m orchestration start {run_id}"


def record_attempt(store, run_id, step, attempt_id, status, result):
    """Finish an attempt so that a signal cannot cut the record; return what was recorded.

    The latch decides: a step that did not pass in an interrupted process was
    interrupted, whatever its child reported first (`R-OG-74.1`).
    """

    with INTERRUPT.shielded():
        if status in ("failed", "uncertain") and (INTERRUPT.requested or INTERRUPT.settle()):
            status = TerminalStatus("uncertain", OPERATOR_INTERRUPT)
            result = interrupted_result(step)
        elif (status in ("failed", "uncertain") and not remaining_increments(result)
              and store.run(run_id)["paused"]):
            # A stop asked on the web page (`R-OG-74.3`).
            status = TerminalStatus(status, getattr(status, "reason", OPERATOR_STOP))
        store.finish(run_id, attempt_id, status, result)
    return status, result


IDENTICAL_FAILURE_LIMIT = 3
_VOLATILE_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?"
    r"|[A-Za-z]:\\[^\s\"']+|(?<![\w.])(?:/[^\s/\"']+){2,}"
)


def normalized_failure(result):
    """A failure text with paths and timestamps removed, to tell one refusal from another (`R-OG-95.3`).

    A refusal the console itself wrote (the leading ``Error:`` lines of `plan_coverage_errors`)
    is compared on those lines alone: the model's prose under them is reworded at every attempt
    and is not part of the verdict.
    """

    lines = (result or "").splitlines()
    refusal = []
    for line in lines:
        if not line.startswith("Error:"):
            break
        refusal.append(line)
    return " ".join(_VOLATILE_RE.sub("", "\n".join(refusal or lines)).split())


def run_steps(store, workspace, args):
    """Drive the run's steps under the interrupt latch; exit 130 on an interrupt."""

    run_id = args.run
    with INTERRUPT.listening(run_id):
        try:
            code = _drive_steps(store, workspace, args)
            INTERRUPT.check()
            return code
        except KeyboardInterrupt:
            with INTERRUPT.shielded():
                _record_interrupt(store, run_id)
            return 130


def _record_interrupt(store, run_id):
    """Record the attempt the interrupt left open, and say how to continue."""

    INTERRUPT.attempting(None, None)
    current = store.current(run_id)
    if current is not None and current["status"] == "running":
        attempt = store.attempt(current["current_attempt"])
        # Another process's beating worker keeps its attempt (`R-OG-16.4`).
        if attempt["owner"] != state.owner_token():
            return
        store.finish(run_id, attempt["id"], "uncertain", interrupted_result(current["name"]))
        current = store.current(run_id)
    if current is not None and current["status"] == "uncertain":
        history = store.history(run_id, current["name"])
        if history and history[-1]["result"] == interrupted_result(current["name"]):
            print(interrupted_line(run_id, current["name"], history[-1]["id"]), flush=True)
            return
    print(continuation(store, run_id), flush=True)


def interrupted_line(run_id, step, attempt_id):
    return (f"{step}: interrupted by the operator (attempt {attempt_id}). Not retried. Check for "
            "partial work, then run: python -m orchestration retry "
            f"{run_id} {step} --acknowledge-uncertain")


def _drive_steps(store, workspace, args):
    run_id = args.run
    recorded = store.run(run_id)
    recorded_project = recorded["project"] if "project" in recorded.keys() else None
    if recorded_project:
        # `R-OG-24.2`: the recorded path is the workspace; a path that is no longer a
        # git repository is refused, naming it.
        workspace = projects.still_a_repository(recorded_project)
    with store.lock(run_id):
        state.refuse_during_client_update(store.directory)
        store.recover(run_id)
        # `R-OG-21.3`: a resume continues the run's own work, which is the tree of
        # the branch it began on; a checkout on another branch is refused before the
        # first claim, naming both.
        if args.action in ("resume", "retry"):
            try:
                delivery_module.check_run_branch(workspace, store.run(run_id))
            except delivery_module.DeliveryError as exc:
                raise WorkflowError(str(exc)) from exc
        if args.action == "resume":
            store.resume(run_id)
        elif args.action == "retry":
            if getattr(args, "agent", None) or getattr(args, "model", None):
                # `R-OG-91.1`: the change and its audit row land first, and a refusal
                # leaves the step and the run exactly as they were.
                acknowledged = bool(getattr(args, "acknowledge_uncertain", False))
                chosen = next((row for row in store.steps(run_id) if row["name"] == args.step), None)
                if chosen is not None and chosen["status"] == "uncertain" and not acknowledged:
                    # `R-OG-99`: said on stdout, with the flag that lets it through; nothing changes.
                    print(Store.UNCERTAIN_CHOICE_REFUSAL.format(name=args.step), flush=True)
                    return 1
                if args.model and chosen is not None and chosen["status"] in ("failed", "pending", "uncertain"):
                    # `R-OG-99.1`: an unknown model is refused before anything changes.
                    from .bridge import catalogue_refusal  # lazy: heavy import

                    kind = args.agent or chosen["agent"] or store.run(run_id)["kind"]
                    refusal = catalogue_refusal(store.directory, {args.step: (kind, args.model)})
                    if refusal:
                        raise WorkflowError(refusal)
                old, new = store.set_step_choice(
                    run_id, args.step, args.agent, args.model, actor="cli",
                    acknowledge_uncertain=acknowledged)
                if acknowledged and next(
                        (row["status"] for row in store.steps(run_id) if row["name"] == args.step), "") == "uncertain":
                    print(f"step {args.step}: this step may have partly run; the change will not undo "
                          "what it already did (partial effects acknowledged).", flush=True)
                print(f"step {args.step}: {old[0] or 'none'} · {old[1] or 'none'} -> "
                      f"{new[0] or 'none'} · {new[1] or 'none'} (audited).", flush=True)
                current_step = next(
                    (row for row in store.steps(run_id) if row["name"] == args.step), None)
                if current_step is not None and current_step["status"] == "pending":
                    # A pending step needs no retry, only a run that is not stopped.
                    if store.run(run_id)["paused"]:
                        store.resume(run_id)
                else:
                    store.retry(run_id, args.step, args.acknowledge_uncertain)
            else:
                store.retry(run_id, args.step, args.acknowledge_uncertain)
        elif getattr(args, "max_retries", 0):
            current = store.current(run_id)
            if current is not None and current["status"] in ("failed", "uncertain"):
                store.retry(run_id, current["name"], getattr(args, "acknowledge_uncertain", False))
        elif store.run(run_id)["paused"]:
            raise WorkflowError("This run is stopped. Inspect its status, then use resume or retry.")

        run = store.run(run_id)
        # §11.7: a run interrupted between two increments goes on with `implement`.
        current = store.current(run_id)
        if (
            args.action != "retry" and not run["paused"]
            and current is not None and current["name"] == "validate"
            and current["status"] == "failed" and remaining_increments(current["result"])
        ):
            store.retry(run_id, "implement", False)
        max_retries = max(0, getattr(args, "max_retries", 0) or 0)
        # R-A-20: the console never waits on stdin unless asked to. Open operator
        # decisions are printed and the run exits 1; only --stdin, on a
        # terminal, prompts.
        prompting = getattr(args, "stdin", False) and sys.stdin.isatty()
        retries_used = 0
        # Counted per step (`R-OG-95.3`): a fix loop passes `implement` between two identical
        # `review` refusals, and that success says nothing about `review`.
        failures = {}
        operator_answers = None
        escalated_for = None  # step name that already got its operator escalation
        while True:
            while True:
                INTERRUPT.check()
                claimed = store.claim(run_id)
                if not claimed:
                    break
                step, attempt_id = claimed
                INTERRUPT.attempting(step["name"], attempt_id)
                if step["name"] != escalated_for:
                    escalated_for = None
                print(f"{step['name']}: running (attempt {attempt_id})", flush=True)
                # `R-OG-16.4`: the claim's owner stamp is a statement this process
                # keeps making while the step runs (`RF-4`). The beat stops - and is
                # joined - before the step is finished, so a finished attempt never
                # outlives its own beat.
                with Heartbeat(store.directory, attempt_id):
                    status, result, questions = execute_step(
                        store, workspace, run, step, attempt_id, operator_answers
                    )
                operator_answers = None
                status, result = record_attempt(
                    store, run_id, step["name"], attempt_id, status, result)
                INTERRUPT.attempting(None, None)
                reason = getattr(status, "reason", None)
                if reason == OPERATOR_INTERRUPT:
                    print(interrupted_line(run_id, step["name"], attempt_id), flush=True)
                    return 130
                print(f"{step['name']}: {status}. {result}", flush=True)
                INTERRUPT.check()
                if reason:
                    print(f"{step['name']}: {reason}; not retried.", flush=True)
                    return 0 if status == "stopped" else 1
                left = remaining_increments(result) if step["name"] == "validate" else []
                if left:
                    # §11.7: go on with the next increment. A cycle that shortens
                    # the list costs no retry; one that does not costs one.
                    if store.run(run_id)["paused"]:
                        print("Run stopped at a step boundary.")
                        return 0
                    earlier = [
                        len(names) for attempt in store.history(run_id, "validate")[:-1]
                        if (names := remaining_increments(attempt["result"]))
                    ]
                    if earlier and len(left) >= min(earlier):
                        if retries_used >= max_retries:
                            print(f"validate: no increment gained, {len(left)} left; stopping.")
                            return 1
                        retries_used += 1
                    store.retry(run_id, "implement", True)
                    print(
                        f"validate: {len(left)} increment(s) left ({', '.join(left)}); "
                        "continuing with implement",
                        flush=True,
                    )
                    continue
                if status == "failed" and delivery_module.usage_limit_message(result):
                    # `R-OG-50`: a usage limit is not a defect of the step and spends no
                    # retry. With a readable reset inside the bound the console waits and
                    # runs the step again; otherwise it stops and names the time.
                    outcome = wait_out_usage_limit(
                        store, run_id, step, result, args,
                        clock=getattr(args, "limit_clock", None),
                        sleeper=getattr(args, "limit_sleeper", None),
                    )
                    if outcome == "resumed":
                        continue
                    return 0 if outcome == "stopped" else 1
                if status in ("failed", "uncertain"):
                    if status == "uncertain" and not getattr(args, "acknowledge_uncertain", False):
                        return 1
                    # `R-OG-95.3` (L3): the same failure three times in a row is not retried again.
                    text = normalized_failure(result)
                    last_text, identical = failures.get(step["name"], (None, 0))
                    identical = identical + 1 if text == last_text else 1
                    failures[step["name"]] = (text, identical)
                    if identical >= IDENTICAL_FAILURE_LIMIT:
                        stopped = f"stopped after {IDENTICAL_FAILURE_LIMIT} identical failures: {result}"
                        store.annotate_result(attempt_id, stopped)
                        print(f"{step['name']}: {stopped}", flush=True)
                        return 1
                    if questions and not prompting:
                        print_questions(store, run_id, attempt_id, questions)
                        # In dev nothing blocks: the step runs again and decides.
                        if run["phase"] != "dev":
                            return 1
                    if retries_used < max_retries:
                        retries_used += 1
                        if questions:
                            operator_answers = (
                                ask_operator(questions) if prompting
                                else [(q["question"], None) for q in questions]
                            )
                        fix_target = retry_fix_target(step["name"], result)
                        store.retry(run_id, fix_target or step["name"], True)
                        if fix_target:
                            print(
                                f"{step['name']}: auto-retry {retries_used}/{max_retries} "
                                f"via {fix_target} (fix loop: the failure is fed back to "
                                f"{fix_target}, then {step['name']} runs again)",
                                flush=True,
                            )
                        else:
                            print(
                                f"{step['name']}: auto-retry {retries_used}/{max_retries} "
                                "(the previous failure is fed back to the agent)",
                                flush=True,
                            )
                        continue
                    # Retries exhausted: the problem is not solvable by retry
                    # alone — escalate once to the operator for guidance, then
                    # run one final operator-guided attempt before giving up.
                    if max_retries > 0 and escalated_for is None and prompting:
                        escalated_for = step["name"]
                        if not questions:
                            questions = [{
                                "question": (
                                    f"{step['name']} still fails after {retries_used} auto-retry(ies) "
                                    "and cannot self-correct. Guidance for one final attempt "
                                    "(Enter on every question = abort the run)?"
                                ),
                                "choices": [],
                            }]
                        try:
                            operator_answers = ask_operator(questions)
                        except (EOFError, OSError):
                            operator_answers = [(q["question"], None) for q in questions]
                        if all(answer is None for _, answer in operator_answers):
                            print(f"{step['name']}: no operator guidance — stopping.", flush=True)
                            return 1
                        store.retry(run_id, step["name"], True)
                        print(
                            f"{step['name']}: final operator-guided attempt "
                            "(failure + your answers are fed back)",
                            flush=True,
                        )
                        continue
                    if questions and prompting:
                        print_questions(store, run_id, attempt_id, questions)
                    return 1
                if status not in ("failed", "uncertain"):
                    failures.pop(step["name"], None)
                if status == "stopped" or args.action == "retry":
                    return 0

            # Auto-chaining: in --max-retries mode a passed plan-review is
            # approved automatically and the run continues into implement.
            current = store.current(run_id)
            plan_review = next(
                (s for s in store.steps(run_id) if s["name"] == "plan-review"), None
            )
            if (
                max_retries > 0
                and current is not None
                and current["name"] == "approval"
                and current["status"] == "pending"
                and plan_review is not None
                and plan_review["status"] == "passed"
            ):
                store.approve(run_id)
                print(
                    f"approval: auto-approved (plan-review passed, --max-retries {max_retries}); "
                    "continuing to implement",
                    flush=True,
                )
                continue
            break

        current = store.current(run_id)
        if current is None:
            print("Run completed.")
            if not getattr(args, "no_deliver", False):
                if delivery_module.current_task_branch(workspace):
                    try:
                        if recorded_project:
                            release = projects.ensure_version(
                                workspace, run["request"],
                                delivery_module.current_task_branch(workspace),
                                delivery_module.default_git)
                        else:
                            delivery_module.check_authority_mirror(workspace)
                            release = (delivery_module.detect_release(run["request"])
                                       or delivery_module.spec_release(workspace))
                        delivery_module.record_decisions(workspace, run)
                        delivery_module.deliver(workspace, release=release)
                        # `R-OG-83.4`: a successful retry clears a recorded error.
                        store.clear_delivery_error(run_id)
                    except (delivery_module.DeliveryError, WorkflowError) as exc:
                        # `R-OG-83.2`: a failed delivery marks the run, not "completed".
                        # D-12: the stored and printed reason is coded and sanitized.
                        reason = delivery_module.sanitize_reason(str(exc), limit=8000)
                        waiting = delivery_module.default_git(
                            workspace, "rev-parse", "HEAD", check=False).stdout.strip()
                        store.set_delivery_error(
                            run_id, f"{reason}\n{views.WAITING_COMMIT_MARK}{waiting}")
                        print(f"delivery: {reason}", flush=True)
                        print("delivery failed: the run is marked 'completed, delivery failed'.", flush=True)
                        # `deliver --release` reads the console's own spec: another project retries by `start`.
                        retry = f"start {run_id}" if recorded_project else "deliver --release"
                        print(f"delivery: retry with: python -m orchestration {retry}", flush=True)
                        print(f"delivery: waiting commit: {waiting}", flush=True)
                        return 1
        elif current["status"] in ("failed", "uncertain"):
            raise WorkflowError(f"Step {current['name']} is {current['status']}. Inspect it before using retry.")
        elif store.run(run_id)["paused"]:
            print("Run stopped at a step boundary.")
        elif current["name"] == "approval":
            print(f"Review the plan with show {run_id} plan-review, then use approve {run_id}.")
        return 0


def _delivery_run(workspace):
    """``(store, run_id)`` of the run on this checkout's task branch, else ``(None, None)``.

    The manual `deliver` command marks and clears that run's delivery error
    (`R-OG-83.2`, R-a). A workspace with no console state, no task branch, or no
    run recorded for the branch has no run to mark; the delivery itself still
    runs and its result is printed either way. The caller closes the store.
    """

    state_dir = Path(workspace) / ".acp-orchestrator"
    branch = delivery_module.current_task_branch(workspace)
    if not branch or not state_dir.is_dir():
        return None, None
    store = Store(state_dir)
    try:
        return store, store.run_id_by_branch(branch, checkout=workspace)
    except Exception:
        store.close()
        return None, None


USAGE_CLIENTS = ("claude", "codex", "agy", "vibe", "ollama", "openrouter", "qwen", "kimi")


def usage_command(args, workspace):
    """`usage`: one line per client from `views_json.usage_state`, the function every page calls (`R-OG-96.1`)."""

    from . import bridge
    from .web import views_json

    root = Path(workspace) / ".acp-orchestrator"
    if args.refresh:
        for slug in bridge.PROVIDERS:
            bridge.probe_usage(root, {"provider": slug, "confirm": True})
    readings = views_json.usage_readings(root)
    snapshot = views_json.host_snapshot(root)
    card = views_json.ollama(snapshot, views_json.measurements(root), bridge.ollama_probe())
    rows = [views_json.usage_state(name, readings, ollama=card,
                                   installed=views_json.client_installed(name, snapshot))
            for name in USAGE_CLIENTS]
    if args.json:
        print(json.dumps([{"name": row["name"], "kind": row["kind"], "text": row["text"],
                           "age": row["age"], "stale": row["stale"]} for row in rows]))
    else:
        for row in rows:
            print(f"{row['name']:<11} {row['text']}")
    return 0


def main(argv=None, workspace=None):
    # UTF-8 at the standard streams, whatever the host locale says (`R-OG-30.1`).
    textsafe.use_utf8_streams()
    cli = parser()
    args = cli.parse_args(argv)
    workspace = Path.cwd() if workspace is None else workspace
    try:
        # `web` returns before any `Store(` exists and before the repository guard:
        # the page and its reader need the console state, not `AGENTS.md`, and the
        # only writable opener is the host-side service (`R-OG-4.7`, D-12).
        if args.action == "web":
            if args.port < 0 or args.port > 65535:
                cli.error("--port must be between 0 and 65535.")
            from .web import server as web_server_module
            return web_server_module.main(args, workspace)
        if args.action == "usage":
            return usage_command(args, workspace)
        if not (workspace / "AGENTS.md").is_file():
            raise WorkflowError("Run the orchestrator from the AcpGenerator repository root.")
        # v1.17 (§11.2): the phase refusals land before a Store is opened, so a
        # refused operand creates no .acp-orchestrator/ directory. Each prints one
        # line and returns - never `cli.error`, which would print the usage block
        # and break the one-line rule of §5.2 item 2. They come before the
        # backend-availability guards, so a mistyped value is reported as itself
        # rather than as a missing executable.
        if getattr(args, "phase", None) is not None and args.phase not in PHASES:
            print(PHASE_REFUSAL, file=sys.stderr)
            return 2
        if args.action == "start" and args.phase is not None and not Path(args.run).is_file():
            # Triggered by flag presence, so an explicit `dev` refuses too, and it
            # never consults the run: a typo cannot depend on a lookup succeeding.
            print(PHASE_FIXED_REFUSAL, file=sys.stderr)
            return 1
        if args.action == "issue-token":
            bound = args.operation == "sandbox_run"
            if bound != (args.phase is not None):
                print(PHASE_OPERAND_REFUSAL, file=sys.stderr)
                return 2
        if args.action == "create" and args.kind == "codex" and not (workspace / ".codex/config.toml").is_file():
            raise WorkflowError("Codex runs require .codex/config.toml at the repository root.")
        if args.action == "create" and args.kind == "vibe" and agent_server_command("vibe") is None:
            raise WorkflowError("vibe runs require the vibe-acp executable on PATH.")
        if args.action == "create" and args.kind == "claude" and agent_server_command("claude") is None:
            raise WorkflowError("claude runs require the Claude Code CLI (claude) to be installed.")
        if args.action == "create" and args.kind == "agy" and agent_server_command("agy") is None:
            raise WorkflowError("agy runs require the agy executable (Antigravity) to be installed.")
        if args.action == "create" and args.kind == "ollama" and agent_server_command("ollama") is None:
            raise WorkflowError("ollama runs require the vibe-acp executable on PATH.")
        if args.action == "transcript":
            if args.external is not None:
                if args.run is not None or args.step is not None or args.attempt is not None:
                    cli.error("transcript --external cannot be combined with RUN_ID, STEP or --attempt.")
            elif args.run is None or args.step is None:
                cli.error("transcript requires RUN_ID STEP, or --external {codex,vibe} [--thread ID].")
            if args.external is None and args.thread is not None:
                cli.error("--thread requires --external.")
            if args.follow and args.raw:
                cli.error("--follow cannot be combined with --raw.")
            if args.follow and args.external is not None:
                cli.error("--follow requires RUN_ID STEP (run mode).")
        if args.action == "deliver":
            if args.release:
                try:
                    # The mirror is checked before any merge (`R-OG-25.1`).
                    delivery_module.check_authority_mirror(workspace)
                except delivery_module.DeliveryError as exc:
                    print(f"delivery: {exc}", flush=True)
                    return 1
            release = delivery_module.spec_release(workspace) if args.release else None
            if args.release and not release:
                print("delivery: no vX.Y.Z first row in the version table of the release authority; skipping release", flush=True)
            # The manual retry marks and clears the run on this checkout's task
            # branch, like the automatic delivery does (`R-OG-83.2`, R-a).
            store, run_id = _delivery_run(workspace)
            try:
                try:
                    delivery_module.deliver(workspace, release=release, push=not args.no_push)
                except delivery_module.DeliveryError as exc:
                    reason = delivery_module.sanitize_reason(str(exc), limit=8000)
                    waiting = delivery_module.default_git(
                        workspace, "rev-parse", "HEAD", check=False).stdout.strip()
                    if run_id is not None:
                        store.set_delivery_error(
                            run_id, f"{reason}\n{views.WAITING_COMMIT_MARK}{waiting}")
                    print(f"delivery: {reason}", flush=True)
                    print("delivery failed: the run is marked 'completed, delivery failed'.", flush=True)
                    print("delivery: retry with: python -m orchestration deliver --release", flush=True)
                    print(f"delivery: waiting commit: {waiting}", flush=True)
                    return 1
                if run_id is not None:
                    # R-a: a successful manual retry clears the recorded error.
                    store.clear_delivery_error(run_id)
                return 0
            finally:
                if store is not None:
                    store.close()
        if args.action == "mcp":
            return serve(workspace, sys.stdin, sys.stdout)
        if args.action == "consult-run":
            # `R-OG-59.1`: the child of a confirmed consultation; it only reads what was listed.
            from . import consult

            store = Store(workspace / ".acp-orchestrator")
            try:
                with store.consultation_lock(args.consultation):
                    print(consult.execute(store.db, workspace, args.consultation, args.authority))
            finally:
                store.close()
            return 0
        if args.action == "agent-monitoring":
            if args.interval <= 0:
                cli.error("--interval must be a positive number of seconds.")
            try:
                import importlib
                gui_module = importlib.import_module(".monitoring_gui", package=__package__)  # lazy import
            except ImportError as exc:
                raise WorkflowError(f"tkinter is not available in this Python build: {exc}")
            return gui_module.run(workspace, interval=args.interval)
        if args.action in ("start", "create"):
            # `R-OG-23.2`: refused before a store, a branch or a run exists.
            try:
                parallel.parse_max_parallel(getattr(args, "max_parallel", None))
            except parallel.PlanError as exc:
                raise WorkflowError(str(exc)) from exc
        if args.action == "test":
            from . import testrun
            jobs = testrun.parse_jobs(args.jobs) if args.jobs is not None else testrun.default_jobs()
            status, _merged = testrun.run(jobs)
            return status
        if args.action == "projects":
            # The allow-list is the console's own; no store is opened for it.
            if args.projects_action == "add":
                print(f"Added {projects.add(workspace, args.path)} to the allow-list.")
            elif args.projects_action == "remove":
                print(f"Removed {projects.remove(workspace, args.path)} from the allow-list.")
            else:
                listed = projects.load(workspace)
                print("\n".join(listed) if listed else "No projects on the allow-list.")
            return 0
        # `R-OG-24.1`: a refused --project creates no store, no run and no branch.
        target = None
        if getattr(args, "project", None) and (
                args.action == "create" or (args.action == "start" and Path(args.run).is_file())):
            target = projects.resolve(workspace, args.project)
        if args.action in ("start", "create", "resume", "retry"):
            # `R-OG-79.3`: refused before a store, a branch or a run exists.
            state.refuse_during_client_update(workspace / ".acp-orchestrator")
        store = Store(workspace / ".acp-orchestrator")
        try:
            choices = run_choices(args, [name for name in AGENT_STEPS])
            role_choices, roles = run_role_choices(args, workspace)
            if args.action == "start" and Path(args.run).is_file():
                # start <spec-file>: create a vibe run from the file content, then start it
                if agent_server_command("vibe") is None:
                    raise WorkflowError("vibe runs require the vibe-acp executable on PATH.")
                request = Path(args.run).read_text(encoding="utf-8")
                if not request.strip():
                    raise WorkflowError(f"Empty spec file: {args.run}")
                _refuse_unknown_models(store.directory, "vibe", choices, role_choices)
                # `R-OG-21.1`: the branch exists before the first step, and its id
                # is minted first so a taken name can be suffixed with it.
                run_id = state.mint_run_id()
                where = target or workspace
                branch = begin_task_branch(
                    store, where, request,
                    name=getattr(args, "branch", None), run_id=run_id,
                )
                args.run = store.create(
                    "vibe", request, [(name, []) for name in AGENT_STEPS],
                    phase=args.phase, choices=choices,
                    role_choices=role_choices, roles=roles, run_id=run_id,
                    branch=branch["branch"] if branch else None,
                    branch_source=branch["branch_source"] if branch else None,
                    checkout=str(where) if branch else None,
                    max_parallel=getattr(args, "max_parallel", None),
                    project=str(target) if target is not None else None,
                )
                if branch and getattr(args, "commit_spec", None):
                    commit_spec(where, args.commit_spec, request, args.run)
                print(args.run)
            if args.action == "create":
                if args.kind in AGENT_KINDS:
                    if not args.request.strip():
                        raise WorkflowError(f"Provide the {args.kind} task request.")
                    # §18 resume-not-duplicate: a request that already has a local
                    # run reports it and prints the resume command; `create` never
                    # asks, resuming is the separate `start RUN_ID` gesture.
                    existing = store.find_runs_by_request(args.kind, args.request)
                    if existing:
                        ids = ", ".join(row["id"] for row in existing)
                        print(f"Existing run(s) for this request: {ids}")
                        print(f"To resume instead: python -m orchestration start {existing[0]['id']}")
                        print("Starting a fresh run.")
                    _refuse_unknown_models(store.directory, args.kind, choices, role_choices)
                    new_id = state.mint_run_id()
                    where = target or workspace
                    branch = begin_task_branch(
                        store, where, args.request,
                        name=getattr(args, "branch", None), run_id=new_id,
                    )
                    run_id = store.create(
                        args.kind, args.request, [(name, []) for name in AGENT_STEPS],
                        phase=args.phase, choices=choices,
                        role_choices=role_choices, roles=roles, run_id=new_id,
                        branch=branch["branch"] if branch else None,
                        branch_source=branch["branch_source"] if branch else None,
                        checkout=str(where) if branch else None,
                        max_parallel=getattr(args, "max_parallel", None),
                        project=str(target) if target is not None else None,
                    )
                print(run_id)
            elif args.action == "drop":
                store.drop_run(args.run)
                if args.transcripts:
                    import shutil as _shutil
                    from .transcripts import SAFE_COMPONENT
                    if not SAFE_COMPONENT.match(args.run):
                        raise WorkflowError(f"Unsafe run id for a transcript path: {args.run!r}.")
                    _shutil.rmtree(store.directory / "transcripts" / args.run, ignore_errors=True)
                print(f"Dropped run {args.run}.")
            elif args.action == "list":
                print(views.runs_text(store))
            elif args.action == "status":
                show_status(store, args.run, args.watch)
            elif args.action == "show":
                show_history(store, args.run, args.step)
            elif args.action == "questions":
                write_block(views.questions_text(store, args.run))
            elif args.action == "transcript":
                if args.external is not None:
                    print(views.external_text(args.external, args.thread, args.raw, args.last,
                                              width=transcripts.TRANSCRIPT_WIDTH))
                elif args.follow:
                    views.follow_transcript(store, args.run, args.step, args.attempt, args.last,
                                            width=transcripts.TRANSCRIPT_WIDTH)
                else:
                    print(views.transcript_text(store, args.run, args.step, args.attempt, args.raw,
                                                args.last, width=transcripts.TRANSCRIPT_WIDTH))
            elif args.action == "agents":
                if args.agents_action == "detect":
                    report = agents_module.detect_agents(store)
                    print(json.dumps(report) if args.json else views.detect_text(report))
                elif args.agents_action == "list":
                    print(views.agents_list_text(agents_module.list_agents(store)))
                elif args.agents_action == "discover":
                    report = agents_module.discover_agents(store, extra_commands=args.command)
                    print(json.dumps(report) if args.json else views.discover_text(report))
                elif args.agents_action == "prune":
                    report = agents_module.prune_agents(store)
                    print(json.dumps(report) if args.json else views.prune_text(report))
                elif args.agents_action == "interrupt":
                    print(control.interrupt(store, args.agent))
                else:
                    print(control.kill(store, args.agent))
            elif args.action == "sandbox":
                if args.sandbox_action == "create":
                    row = sandbox_module.sandbox_create(store, workspace, args.name, base=args.base)
                    print(f"Created sandbox {row['name']} at {row['path']} (base {row['base']}).")
                elif args.sandbox_action == "list":
                    if args.json:
                        print(json.dumps(sandbox_module.sandbox_list(store), default=str))
                    else:
                        print(sandbox_module.sandbox_text(store))
                elif args.sandbox_action == "run":
                    result = sandbox_module.sandbox_run(
                        store, workspace, args.name, args.request,
                        display=args.display, phase=args.phase)
                    granted = ", ".join(result["granted"]) or "none"
                    print(f"Sandbox {args.name}: run {result['run_id']}  agent {result['agent_id']}"
                          f"  display grant {granted}")
                elif args.sandbox_action == "stop":
                    print(sandbox_module.sandbox_stop(store, workspace, args.name))
                elif args.sandbox_action == "remove":
                    result = sandbox_module.sandbox_remove(store, workspace, args.name, force=args.force)
                    print(f"Removed sandbox {result['removed']} ({result['path']}).")
            elif args.action == "issue-token":
                sandbox_op = args.operation.startswith("sandbox_")
                if args.sandbox and args.run:
                    cli.error("issue-token takes either RUN_ID or --sandbox NAME, not both.")
                if args.sandbox and not sandbox_op:
                    cli.error(f"issue-token --sandbox requires a sandbox_* operation, not {args.operation}.")
                if not args.sandbox and sandbox_op:
                    cli.error(f"issue-token {args.operation} requires --sandbox NAME.")
                if not args.sandbox and not args.run:
                    cli.error("issue-token requires RUN_ID or --sandbox NAME.")
                if args.sandbox and (args.step or args.acknowledge_uncertain):
                    cli.error("issue-token --sandbox forbids --step and --acknowledge-uncertain.")
                if args.operation == "retry" and not args.step:
                    cli.error("issue-token retry requires --step.")
                if args.operation in ("stop", "resume") and args.step:
                    cli.error(f"issue-token {args.operation} forbids --step.")
                if args.ttl < 1:
                    cli.error("--ttl must be a positive number of seconds.")
                if args.sandbox:
                    print(store.issue_sandbox_token(
                        args.sandbox, args.operation, args.ttl, phase=args.phase))
                else:
                    print(store.issue_token(
                        args.run, args.operation, args.step, args.ttl, args.acknowledge_uncertain
                    ))
            elif args.action == "rotate-transcripts":
                if args.max_bytes < 1:
                    cli.error("--max-bytes must be a positive integer.")
                report = transcripts.rotate_transcripts(
                    store.directory, store.running_attempt_ids(), args.max_bytes, args.dry_run
                )
                print(views.rotate_text(report))
            elif args.action == "stop":
                store.stop(args.run)
                print("Stop requested.")
            elif args.action == "fail":
                with store.lock(args.run):
                    store.fail(args.run)
                print(f"Run {args.run} marked failed. Use retry to start it again.")
            elif args.action == "approve":
                with store.lock(args.run):
                    store.approve(args.run)
                print("Reviewed plan approved. Use start to continue.")
            else:
                return run_steps(store, workspace, args)
        finally:
            store.close()
    except (WorkflowError, OSError, sqlite3.Error, ValueError, delivery_module.DeliveryError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    exit_code = main()
    if INTERRUPT.forced:
        # A forced exit must not wait for the worker threads of a parallel step.
        sys.stdout.flush()
        os._exit(exit_code)
    sys.exit(exit_code)
