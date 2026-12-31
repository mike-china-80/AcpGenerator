"""The host-side write service: the only writable opener of the console state.

One process, one endpoint, one JSON line each way (`R-OG-14.1`). Nothing under
:mod:`orchestration.web` opens the store for writing: the served tier asks this
service, and this module is the only place a mutation is applied, a service token
is minted and spent, and an `audit` row is written.

**The endpoint.** :data:`ENDPOINT_NAME` is one module literal under the console
state root, created owner-only. A refused request creates no endpoint byte, and
no second path constructor exists.

**The transport seam** (`RD-66`, `RS-72`). ``AF_UNIX`` is absent on this host, so
the protocol is separated from the socket that carries it:
:func:`serve_connected` takes an **already connected** socket - a
``socket.socketpair()`` end in the tests, an accepted connection in production -
and :func:`connect` raises :class:`BridgeUnavailable` when the family is absent or
the endpoint is not there. One two-branch landmark check exercises the round trip
where the family exists and the named refusal where it does not; neither branch
is a skip.

**The three mutations.** Run control (`R-OG-14.3`), transcript rotation
(`R-OG-14.2`) and flow launch (`R-OG-11.3`). Each opens one :class:`Store` inside a
``try``/``finally``, each takes the run's own lock where it has a run, and no code
path here sends a signal, calls ``os.kill`` or spawns anything but the documented
launch argv.

**No console state, no service** (`RS-127`, `RG-01`, `RG-08`). :func:`state_refusal`
is :func:`orchestration.web.gate.probe_refusal` - the reader's own predicate, one
function shared by the two tiers: a root whose ``state.sqlite3`` is absent, is a
symlink or a directory, is not a SQLite database, carries a journal mode other
than ``delete``, carries a non-empty `-journal`, `-wal` or `-shm` sidecar, carries
an ``application_id`` that is not the console's, or carries no console schema
answers :data:`NO_STATE` and **creates nothing**, so a mistyped ``--root`` is
refused instead of initialised and a dry run cannot bring a store into existence -
a zero-byte file, a stamped-but-empty one and a one-statement `runs (tag TEXT)`
forgery included. The probe opens the file ``mode=ro``, so the check itself writes
nothing - and the sidecar limb runs before that open, because meeting a stale
`-wal` is what makes SQLite write a wal-index (`RG-16`). The gate applies the same
predicate before it measures the mode (`RG-20`); this is the third tier applying
the same rule rather than being the one that writes.

**The token.** :func:`run_control` mints the single-use token through the store,
holds it in this process and spends it inside the same transaction as the
mutation and the audit row. It is never returned, logged or rendered - a response
carries the code and, on success, the verb. ``retry`` acts only with
``acknowledge_uncertain: true``; any other value is ``declined`` with the token
unspent (`RD-72`). The guarantee a crash can break is stated honestly as **at most
once applied** (`RS-95`).

Rotation and launch carry **no token**: the token table is run-scoped
(``tokens.run_id`` is ``NOT NULL`` and :meth:`orchestration.state.Store.issue_token`
resolves the run), while a rotation spans every run and a launch creates the run
it would name, and :meth:`orchestration.state.Store.consume_token_in_transaction`
dispatches to the three run-control verbs only. `RD-118` records that reading of
`RD-67` - the token discipline is implemented where it is truthful and the
recurrence guarantee of the two un-tokened actions is stated instead of implied.

**One entry point** (`RD-83`): ``python -m orchestration.bridge serve [--root
PATH]``. There is no ``web --service`` dispatch and no ``--check`` flag.
"""

import hashlib
import http.client
import json
import os
import re
import secrets
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import ExitStack
from pathlib import Path
from typing import NamedTuple

from . import parallel, projects, textsafe
from .acp import client_environment
from .control import run_bounded, updater_environment
from .backends import (
    CATALOGUE_KINDS,
    CATALOGUE_VERSION,
    LAUNCH_STEPS,
    catalogue_models,
    catalogue_path,
    read_catalogue,
    OllamaAcp,
    agent_server_command,
    parse_outcome,
)
from .state import (
    REFUSAL_LAUNCH_DURING_UPDATE,
    REFUSAL_UPDATE_ACTIVE,
    client_update_running,
    reserve_client_update,
    work_is_active,
    CHOICE_PATTERN, Store, WorkflowError, refuse_local_role_pairs, resolve_choices,
    resolve_role_choices, roles_of,
    token_prefix, validate_choice,
)
from .web import gate, reader, views_json

#: The one endpoint literal for a host with no runtime directory (`RD-271`).
ENDPOINT_NAME = "service.sock"

#: The runtime directory the POSIX endpoint lives in (`R-OG-16.2`, `RD-271`): one
#: directory under the operator's own runtime root, keyed by the resolved console
#: root, owner-only, and outside the workspace so a workspace on a mount that
#: refuses `AF_UNIX` still binds. `nt` has no runtime root, so the endpoint keeps
#: :data:`ENDPOINT_NAME` under the console root and `RS-267` records the fallback.
RUNTIME_DIRECTORY = "acpgen-orchestrator"
ENDPOINT_SUFFIX = ".sock"
RUNTIME_DIRECTORY_MODE = 0o700
ENDPOINT_MODE = 0o600
ENDPOINT_NAME_LENGTH = 16
#: How long a stop waits for the service thread to leave its accept loop.
SERVICE_STOP_SECONDS = 5.0
#: How long a start waits for the bind outcome before it answers anyway. The bind
#: itself is local and bounded, so this is a backstop rather than a race window.
SERVICE_START_SECONDS = 5.0
#: How often the accept loop looks at its stop event.
ACCEPT_TIMEOUT_SECONDS = 0.5
#: The longest a liveness probe waits for a connection to answer.
PROBE_TIMEOUT_SECONDS = 0.25

#: The console store file: its absence, or a file this service cannot read as a
#: console store, is what `state_refusal` answers (`RS-127`).
STATE_FILE_NAME = "state.sqlite3"

#: Every action the served tier may ask for (`R-OG-10.6`, amended by `S1-45`):
#: the three run-control families of v2.4.0, then the usage probe, the provider
#: card's own action and the local model's action (`R-OG-17`, `12.6`, `13.3`).
ACTIONS = ("control", "rotate", "launch", "usage", "provider", "model", "catalogue", "consult",
           "project", "alerts")

#: The verbs run control admits (`R-OG-14.3`, and `fail` of `R-OG-57`).
CONTROL_VERBS = ("stop", "resume", "retry", "fail", "answer", "unanswer", "choose")
#: The verbs that name one question of the run instead of a step (`R-OG-56.1`).
ANSWER_VERBS = ("answer", "unanswer")

#: The protocol codes, one vocabulary for both sides.
OK = "ok"
DECLINED = "declined"
NO_STATE = "no_state"
BUSY = "busy"
RUNNING_ATTEMPTS = "running_attempts"
UNKNOWN_RUN = "unknown_run"
UNKNOWN_STEP = "unknown_step"
BAD_REQUEST = "bad_request"
BAD_PHASE = "bad_phase"
PATH_OUTSIDE_SPEC = "path_outside_spec"
TOO_LARGE = "too_large"
INTERNAL = "internal"
NO_VALUE = "no_value"

CODES = (
    OK, DECLINED, NO_STATE, BUSY, RUNNING_ATTEMPTS, UNKNOWN_RUN, UNKNOWN_STEP,
    BAD_REQUEST, BAD_PHASE, PATH_OUTSIDE_SPEC, TOO_LARGE, INTERNAL, NO_VALUE,
)

#: One request line, one reply line, both bounded.
MAX_REQUEST_BYTES = 512 * 1024

#: A wedged peer must not hold a served thread forever: both ends carry a
#: timeout, and the resulting `socket.timeout` is an `OSError`, so the caller
#: turns it into the one unavailability and the served tier answers `503`
#: (`R-OG-8.6`, `RD-68`).
SOCKET_TIMEOUT_SECONDS = 10.0

#: How long Ollama may take to finish each model action. Loading a large model
#: takes minutes and a download hours, so these actions run off the request.
MODEL_TIMEOUT_SECONDS = {"measure": 1800.0, "download": 21600.0, "uninstall": 120.0}
_MEASUREMENTS_LOCK = threading.Lock()

REFUSAL_FAMILY = (
    "The host-side write service is unavailable: this host has no AF_UNIX. "
    "Start the console from WSL, where it does."
)
REFUSAL_ABSENT = "The host-side write service is unavailable: no endpoint at the declared path."
REFUSAL_UNREACHABLE = "The host-side write service is unavailable: the endpoint refused the connection."
REFUSAL_TOO_LARGE = "The request line is too long for the service."
REFUSAL_NO_STATE = "The root carries no console state: state.sqlite3 is absent."
REFUSAL_NOT_A_STORE = "The root carries no console state: state.sqlite3 cannot be read as a console store."
REFUSAL_HOT_JOURNAL = "The root carries no console state: state.sqlite3 carries a hot journal."
REFUSAL_UNFINISHED_WAL = "The root carries no console state: state.sqlite3 carries an abandoned write-ahead log."
REFUSAL_STALE_WAL_INDEX = "The root carries no console state: state.sqlite3 carries a residual wal-index."
REFUSAL_SPEC_ROOT = "The flow launch target is outside the spec directory."
REFUSAL_RUNTIME_DIRECTORY = "The console's runtime directory is open to other users."
REFUSAL_ENDPOINT_HELD = "The host-side write service already holds its endpoint."
REFUSAL_PEER = "The request came from another user."
REFUSAL_NOT_A_SPEC = "The flow launch target is not a .spec or .md file under spec/."
#: `R-OG-21.1`: the Branch field's operand, refused before it reaches an argv.
REFUSAL_BRANCH = (
    "A branch name is a letter or a digit first, then letters, digits, dot, dash, "
    "underscore, plus or slash, with no space, no '..' and no leading dash."
)
#: The prefix every console refusal carries, so a launched console's refusal is
#: recognisable as one (`R-OG-21.2`).
ERROR_PREFIX = "Error: "
REFUSAL_EGRESS = "That address is not on this machine's loopback interface."
#: `R-OG-89.1` as amended by v2.9.9: reachable only when the CLI, the app server, the disk and
#: the interface all gave nothing. It no longer blames the CLI, because a client whose CLI
#: carries `/usage` (Vibe) does report one through it (R-OG-52.3).
REFUSAL_NO_READING = "No source gave a usage value for this provider."
REFUSAL_NO_PROVIDER_CLI = "The provider's CLI could not be run on this machine."
REFUSAL_NO_OLLAMA = "The local model interface did not answer on loopback."

#: The causes this tier names its own sentence for (`RG-28`, the cause-naming
#: amendment owed to the next `spec/` write): the predicate returns the sidecar it
#: met, so the gate, the opener and the write service tell the operator the same
#: file, in the same words. Every other refusal limb answers
#: :data:`REFUSAL_NOT_A_STORE`, because a shape refusal has nothing more to say
#: than that the file is not a store.
REFUSAL_CAUSES = {
    gate.PROBE_HOT_JOURNAL: REFUSAL_HOT_JOURNAL,
    gate.PROBE_UNFINISHED_WAL: REFUSAL_UNFINISHED_WAL,
    gate.PROBE_STALE_WAL_INDEX: REFUSAL_STALE_WAL_INDEX,
}

#: The minimal environment a launched child receives (`R-OG-11.3`): no key, no
#: token, no console variable, and nothing this process did not name.
LAUNCH_ENV_KEYS = ("PATH", "SYSTEMROOT", "PYTHONPATH", "HOME", "LANG")

#: The seven provider cards of `R-OG-12.1`, in the page's own order. One literal
#: here and one independent literal in the suite (`RD-279`), so a card added to
#: one of them reddens the comparison.
PROVIDERS = ("anthropic", "google", "openai", "mistral", "openrouter", "qwen", "kimi")

#: The app server Vibe reports its allowance through (`R-OG-52.3`), measured on 3.2.2;
#: since v2.9.9 it is the in-source fallback of the `/usage` CLI probe
#: (:data:`PROVIDER_CLI_PROBES`).
VIBE_APP_SERVER = "vibe-app-server"

#: The status command of each provider's own CLI (`R-OG-17.1`): the argv that
#: reports the limits without an interactive terminal. The **executable** of every
#: row comes from `views_json.PROVIDER_EXECUTABLES`, the one literal detection, the
#: probe and "Test" share, so a renamed client cannot be searched under one name and
#: spawned under another (`F18`). Whether a row is **run** is :data:`PROVIDER_PARSERS`'s
#: decision, taken from what each installed CLI was measured to do (`R-OG-39.4`,
#: `R-OG-52`): `agy -p "/usage"` prints the windows with no model call; `codex` has no
#: `usage` subcommand (it reads the word as a prompt), so its row names the app server
#: it answers its limits through, spoken to over JSON-RPC. Vibe carries `/usage`, but
#: measured on 3.2.9 the command is interactive-only: without a terminal it answers
#: "Interactive mode needs a terminal" and prints no usage, and `vibe -p "/usage"` is
#: never used because the word would be read as a prompt and spend a model call, so
#: :data:`PROVIDER_CLI_PROBES` probes the `/usage` word with no stdin and
#: :func:`cli_reading` falls back to the app server inside the CLI source
#: (v2.9.9, `R-OG-52.3`).
PROVIDER_STATUS_COMMANDS = {
    "anthropic": (views_json.PROVIDER_EXECUTABLES["anthropic"], "-p", "/usage"),
    "google": (views_json.PROVIDER_EXECUTABLES["google"], "-p", "/usage"),
    "openai": (views_json.PROVIDER_EXECUTABLES["openai"], "app-server"),
    "mistral": (VIBE_APP_SERVER, ),
    "openrouter": (views_json.PROVIDER_EXECUTABLES["openrouter"], "usage"),
    "qwen": (views_json.PROVIDER_EXECUTABLES["qwen"], "usage"),
    "kimi": (views_json.PROVIDER_EXECUTABLES["kimi"], "usage"),
}

#: The CLI probe of the forms whose status row names an app server instead (`R-OG-52.3`,
#: v2.9.9): the argv run with no stdin **before** the app server is asked, so a CLI that
#: prints its usage non-interactively is read from the CLI first. Only Vibe has one: the
#: measured 3.2.9 form of `vibe /usage` without a terminal prints no usage, so the probe
#: yields nothing here and the app server remains the source that answers; the `-p`
#: form is never probed because the word would be read as a prompt and spend a model
#: call (`tests/fixtures/usage/vibe_usage_cli.txt` holds the measured bytes).
PROVIDER_CLI_PROBES = {
    "mistral": (views_json.PROVIDER_EXECUTABLES["mistral"], "/usage"),
}

#: The data each CLI keeps on this machine (source 2), relative to the operator's
#: home directory, and the keys it reports per window.
PROVIDER_DATA_FILES = {
    "anthropic": ".claude/usage.json",
    "google": ".antigravity/usage.json",
    "openai": ".codex/usage.json",
    "mistral": ".vibe/usage.json",
    "openrouter": ".local/share/opencode/usage.json",
    "qwen": ".qwen/usage.json",
    "kimi": ".kimi/usage.json",
}

#: The catalogue "Test" reads for each provider (`R-OG-78.1`): the agent kind of its client.
PROVIDER_CATALOGUE_KINDS = {
    **{provider: kind for kind, provider in views_json.AGENT_PROVIDER.items()},
    "openrouter": "opencode", "qwen": "qwen", "kimi": "kimi",
}
#: What a failed listing is named by; a file reader names its own file (`R-OG-78.4`).
LISTING_SOURCE_NAMES = {"claude": "claude model listing", "agy": "agy acp", "opencode": "opencode models"}
#: The providers whose client no agent of this console drives, and what their card says.
NO_AGENT_PROVIDERS = ("openrouter", "qwen", "kimi")
REFUSAL_NOT_INSTALLED = "Not installed."
REFUSAL_NO_MODEL_SOURCE = "no agent; no verified model source; nothing stored"

#: One default model per provider (`R-OG-67.1`), declared once and never duplicated per page.
#: Keyed by the same seven names as :data:`PROVIDERS`. A name here is a default, not a claim
#: that this host can reach it: `available_models` still answers `None` until a catalogue is
#: measured, and the operator may revise any of these seven literals without a code change
#: elsewhere, since every reader goes through this one table.
PROVIDER_DEFAULT_MODEL = {
    "anthropic": "claude-sonnet-5-5",
    "google": "gemini-3-pro",
    "openai": "gpt-5.1-codex",
    "mistral": "mistral-large-latest",
    "openrouter": "openrouter/auto",
    "qwen": "qwen3-coder-plus",
    "kimi": "kimi-k2-0905",
}


def provider_default_model(provider):
    """The one default model of ``provider``, or ``None`` for a provider this table does not name."""

    return PROVIDER_DEFAULT_MODEL.get(provider)


#: The four usage windows of `R-OG-12.4`, in the order a card renders them.
USAGE_WINDOWS = ("session", "weekly_all", "seven_day", "monthly")

#: Where a reading answered from (`R-OG-17.1`): the CLI's status command first,
#: its on-disk data next, the documented interface last, and `NO_SOURCE` when
#: none of them gave a value (`R-OG-17.3`).
SOURCE_CLI = "cli status"
SOURCE_DISK = "cli data on this machine"
SOURCE_INTERFACE = "documented interface"
NO_SOURCE = "no source gave a value"

#: The operator's two provider choices under the console root, owner-only and
#: console-owned (`R-OG-22.1`): the provider this console uses, and the
#: authentication mode of each card. They are written here and never into a
#: provider CLI's own configuration file, so choosing a provider changes no
#: program outside this console. The sidecar layout lives in
#: `views_json`, which reads it; this module writes it.
PROVIDER_CHOICE_VERBS = ("use", "mode")
#: The two authentication modes of `R-OG-12.2`, in the card's own order.
PROVIDER_MODES = views_json.AUTH_MODES
#: The providers whose CLI takes no API key (`R-OG-12.2`): a mode choice that
#: asks for one is refused with its reason rather than stored and ignored.
SUBSCRIPTION_ONLY = views_json.SUBSCRIPTION_ONLY
REFUSAL_SUBSCRIPTION_ONLY = "The Codex CLI is subscription only: it takes no API key."
REFUSAL_NO_MODE = "Unknown authentication mode."

#: One reading under the console root, owner-only, written atomically (`RD-273`).
USAGE_DIRECTORY = "usage"
USAGE_DIRECTORY_MODE = 0o700
USAGE_MODE = 0o600
READING_VERSION = 2

#: The two forms a page load may run (`S1-50`, `R-OG-17.1`): the CLI's status
#: command and the data it keeps on this machine. The third form - the provider's
#: documented interface, which spends the operator's credential - stays behind one
#: confirmed click, and this tuple is the whole of what a load reaches.
AUTO_SOURCES = (SOURCE_CLI, SOURCE_DISK)

#: The most frequent automatic read of one provider (`S1-50`). A second load
#: inside this window renders the stored reading and its time instead of spawning
#: again, so a page refreshed ten times runs one child. A confirmed click is not
#: throttled: the operator asked for that read.
USAGE_INTERVAL_SECONDS = 30.0

#: The stamp a read leaves whether it found a value or not (`S1-50`): the throttle
#: has to hold for a failing CLI too, or every load of a page whose provider is
#: uninstalled would spawn seven children.
USAGE_STAMP_VERSION = 1

#: One agent's measured model catalogue, read back from the layout
#: :mod:`orchestration.backends` states once (`R-OG-20.5`, `S1-53`): this module is
#: the only writer, and the console is a reader.
#: A catalogue comes from the agent's listing command, or from the file the agent keeps its
#: models in (:data:`AGENT_MODEL_FILES`), whose path is then the source. `NO_CATALOGUE` means
#: none answered, and the field then offers that agent's default and its reason.
CATALOGUE_SOURCE_LISTING = "listing command"
NO_CATALOGUE = "no catalogue read"
REFUSAL_NO_CATALOGUE = "This agent's model catalogue could not be read on this machine."
#: A catalogue kind outside the closed set, in one sentence that echoes no operand
#: (`F10`, `A-4`): the read tier answers the same text.
REFUSAL_UNKNOWN_AGENT = "Unknown agent."
#: The one listing command this build has verified (`S1-53`, `RS-391`). The other
#: agents take no `models` subcommand on this host, so spawning one would be a
#: child that answers an error - the catalogue says so instead.
AGENT_MODEL_COMMANDS = {
    "opencode": ("opencode", "models"),
}
#: A listing child is bounded like a status command: one constant argv, no stdin,
#: the minimal environment, and a wait that ends it.
CATALOGUE_TIMEOUT_SECONDS = 10.0
#: The one fixed file each of these agents keeps its models in (`R-OG-78.1`, `R-OG-78.2`):
#: no other file is opened, none of them is a credential file, and no command is started.
AGENT_MODEL_FILES = {
    "vibe": (".vibe", "model_catalog_cache.json"),
    "codex": (".codex", "models_cache.json"),
    "qwen": (".qwen", "settings.json"),
    "kimi": (".kimi", "config.json"),
}
#: The largest model file a reader takes; the codex cache is under 200 KiB.
MODEL_FILE_LIMIT = 2 * 1024 * 1024

#: A status command is bounded: a CLI that never answers is killed and the card
#: says so (`R-OG-17.3`), never a probe that holds the service.
STATUS_TIMEOUT_SECONDS = 10.0

#: The wording a provider's CLI prints for its usage report (`R-OG-36.1`, measured
#: on Claude Code 2.1.341): one window per line, `<label>: <N>% used`, a separator
#: (`·` or `;`) and `resets <date and time> (<zone name>)`, with any further segments
#: between the percentage and the reset (`R-OG-39.5`: `25% used · 32m of 5h · resets
#: Dec 14, 1am (Europe/Brussels)`). The label is the CLI's own and may be any
#: `Current ...` line; a reset carries no year and no offset.
STATUS_WINDOW = re.compile(
    r"^(?P<label>[^:%]+?)\s*:\s*(?P<percent>\d{1,3})\s*%\s+used"
    r"(?:\s*[\u00b7;](?!\s*resets\b)[^\u00b7;]*)*"
    r"(?:\s*[\u00b7;]\s*resets\s+(?P<reset>.+?))?\s*$"
)
STATUS_EXHAUSTED = re.compile(
    r"^(?P<label>[^:%]+?)\s*:\s*exhausted"
    r"(?:\s*[\u00b7;]\s*refused\s+(?P<refused>.+?))?\s*$"
)
#: A reset as the CLI writes it: `Dec 10, 6:20am (Europe/Brussels)`, `Dec 14, 2am
#: (Europe/Brussels)`. The year is not written, so :func:`resolve_reset` supplies it.
STATUS_RESET = re.compile(
    r"^(?P<month>[A-Za-z]{3,9})\s+(?P<day>\d{1,2})"
    r"(?:,?\s*(?P<hour>\d{1,2})(?::(?P<minute>\d{2}))?\s*(?P<meridiem>[AaPp][Mm]))?"
    r"\s*(?:\((?P<zone>[^()]+)\))?\s*$"
)
STATUS_VERSION = re.compile(r"\b(\d+(?:\.\d+)+)\b")
MONTHS = {
    name: number for number, name in enumerate(
        ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"),
        start=1,
    )
}
#: Lines a report may carry beyond its windows (`R-OG-36.3`): every one is shown as text,
#: and a report longer than this is cut with a line that says how many were left out.
STATUS_NOTICE_LINES = 50
STATUS_NOTICE_CHARS = 300

#: The estimate of `R-OG-12.5`, in one place: tokens used in the current window,
#: the estimate drawn from exhausted windows, and the runs behind it.
ESTIMATE_FIELDS = ("tokens_used", "estimate", "runs")

#: The local model's declared interface (`R-OG-13.2`): loopback only, because
#: Ollama has no authentication, and one port, never a caller's.
OLLAMA_HOST = "127.0.0.1"
OLLAMA_PORT = 11434
OLLAMA_MODEL_VERBS = ("measure", "download", "uninstall")
OLLAMA_MEASUREMENTS = "ollama"
#: The time the second probe of "Measure" gives one real turn (`R-OG-75.2`).
PROBE_TURN_SECONDS = 600.0
PROBE_FILE = "notes.txt"

#: What a probe that may leave the machine is allowed to reach (`R-A-59`, `RS-259`).
LOOPBACK_NAMES = ("127.0.0.1", "localhost", "::1")

#: The largest typed request the launch window sends (`R-OG-31.1`), in UTF-8 bytes.
TYPED_REQUEST_LIMIT = 65536

#: The launch argv, written once (`R-OG-11.3`).
LAUNCH_MODULE = "orchestration"
LAUNCH_NO_DELIVER = "--no-deliver"
SPEC_DIRECTORY = "spec"
SPEC_SUFFIXES = (".spec", ".md")

DEFAULT_MAX_BYTES = 10_485_760
ARCHIVE_SUFFIX = ".gz"
MAX_ARCHIVE_ATTEMPTS = 1000


class BridgeUnavailable(Exception):
    """The service cannot be reached: absent family, absent endpoint or refusal."""


def runtime_root():
    """The operator's runtime root on this host, or ``None`` (`R-OG-16.2`).

    No environment name is read: `R-OG-9.1` closes that set at three, so the root
    is the standard `/run/user/<uid>` when it exists and ``None`` otherwise. A
    ``None`` root is what puts the endpoint beside the console root instead.
    """

    if os.name == "nt" or not hasattr(os, "getuid"):
        return None
    candidate = Path("/run/user") / str(os.getuid())
    return candidate if candidate.is_dir() else None


def endpoint(root):
    """The declared endpoint path for one console state root (`RD-271`).

    One root, one endpoint: the name is the first sixteen hex characters of the
    resolved root's digest, so two checkouts never share a socket, and the
    directory is the operator's own runtime directory rather than the workspace.
    """

    root = Path(root)
    runtime = runtime_root()
    if runtime is None:
        return root / ENDPOINT_NAME
    resolved = str(root.resolve())
    digest = hashlib.sha256(resolved.encode("utf-8")).hexdigest()[:ENDPOINT_NAME_LENGTH]
    return runtime / RUNTIME_DIRECTORY / f"{digest}{ENDPOINT_SUFFIX}"


def endpoint_directory(root):
    """The directory the endpoint lives in."""

    return endpoint(root).parent


def prepare_endpoint_directory(root):
    """Create the runtime directory owner-only, or answer its refusal.

    ``None`` means the directory is usable. On a host with no runtime root the
    endpoint sits beside the console root, whose mode the store already keeps, so
    this answers ``None`` and measures nothing it cannot see (`RS-262`).
    """

    if runtime_root() is None:
        return None
    directory = endpoint_directory(root)
    try:
        directory.mkdir(mode=RUNTIME_DIRECTORY_MODE, parents=True, exist_ok=True)
        os.chmod(directory, RUNTIME_DIRECTORY_MODE)
        mode = stat.S_IMODE(directory.stat().st_mode)
    except OSError:
        return REFUSAL_UNREACHABLE
    if mode & 0o077:
        return REFUSAL_RUNTIME_DIRECTORY
    return None


def endpoint_is_live(path):
    """``True`` when a service answers at ``path`` (`RD-271`: liveness by connect)."""

    path = Path(path)
    if not path.exists():
        return False
    probe = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        probe.settimeout(PROBE_TIMEOUT_SECONDS)
        probe.connect(str(path))
        return True
    except OSError:
        return False
    finally:
        probe.close()


def peer_refusal(connected):
    """The refusal for a connection from another user, or ``None``.

    ``SO_PEERCRED`` is Linux's own answer and ``getpeereid`` the BSD one; a host
    that exposes neither - `nt`, and every ``socket.socketpair()`` - answers
    ``None`` and the row records the skip with its named reason (`RS-267`). A
    skipped comparison is never claimed as an enforced one.
    """

    uid = None
    try:
        if hasattr(socket, "SO_PEERCRED") and hasattr(socket, "SOL_SOCKET"):
            raw = connected.getsockopt(
                socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")
            )
            uid = struct.unpack("3i", raw)[1]
        elif hasattr(connected, "getpeereid"):
            _pid, uid = connected.getpeereid()
    except (AttributeError, OSError):
        return None
    if uid is None or not hasattr(os, "getuid"):
        return None
    return None if uid == os.getuid() else REFUSAL_PEER


def family_available():
    """``True`` when this interpreter carries ``AF_UNIX`` (measured, not assumed)."""

    return hasattr(socket, "AF_UNIX")


def state_refusal(root):
    """The refusal sentence for a root this service may not write, or ``None``.

    :func:`orchestration.web.gate.probe_refusal` is the whole check (`RG-08`,
    `RS-137`), so the write service and the read tier apply **one** predicate to
    one root: ``state.sqlite3`` absent, a symlink, a directory or a file that is
    not a database, a non-empty `-journal`, `-wal` or `-shm` sidecar, a
    ``journal_mode`` other than ``delete``, an ``application_id`` that is not the
    console's, and a file whose ``runs`` table does not carry the console's own
    columns. The last three are the ones that mattered: the stamp alone accepted a
    schema-less file, `Store.__init__` then wrote ten tables into it on a **dry
    run**, the table name alone accepted a one-statement forgery of it (`RG-17`),
    and a stale `-wal` made the probe's own `mode=ro` open write a 32 768-byte
    `-shm` (`RG-16`).

    Asking `Store` would answer "does this root carry state?" by making it
    (`RS-127`), so the probe opens the file ``mode=ro`` and reads three PRAGMAs,
    one `sqlite_master` row and one `PRAGMA table_info`: the check itself writes
    nothing, and no sentence carries a path (`R-OG-8.4`).

    A sidecar names itself (`RG-28`): the predicate returns the cause it met and
    :data:`REFUSAL_CAUSES` maps the three of them, so this tier says the same
    file the gate and the opener say instead of collapsing them into one
    sentence.
    """

    try:
        reason = gate.probe_refusal(root)
    except gate.StateLocked:
        # A writer holds the store: refused fail-closed rather than waited on
        # (`RS-135`), which is the same answer the read tier gives.
        return REFUSAL_NOT_A_STORE
    if reason is None:
        return None
    if reason == gate.PROBE_ABSENT:
        return REFUSAL_NO_STATE
    return REFUSAL_CAUSES.get(reason, REFUSAL_NOT_A_STORE)


def connect(root):
    """A connected client socket, or :class:`BridgeUnavailable` (`RD-66`)."""

    if not family_available():
        raise BridgeUnavailable(REFUSAL_FAMILY)
    path = endpoint(root)
    if not path.exists():
        raise BridgeUnavailable(REFUSAL_ABSENT)
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        client.settimeout(SOCKET_TIMEOUT_SECONDS)
        client.connect(str(path))
    except OSError as exc:
        client.close()
        raise BridgeUnavailable(REFUSAL_UNREACHABLE) from exc
    return client


def round_trip(connected, request):
    """One request line out, one reply line back, over an already connected socket."""

    payload = (json.dumps(request, ensure_ascii=True) + "\n").encode("utf-8")
    if len(payload) > MAX_REQUEST_BYTES:
        return {"code": TOO_LARGE, "reason": REFUSAL_TOO_LARGE}
    connected.sendall(payload)
    line = b""
    while not line.endswith(b"\n"):
        chunk = connected.recv(4096)
        if not chunk:
            break
        line += chunk
        if len(line) > MAX_REQUEST_BYTES:
            break
    try:
        reply = json.loads(line.decode("utf-8") or "{}")
    except ValueError:
        return {"code": INTERNAL, "reason": "The service answered no protocol line."}
    return reply if isinstance(reply, dict) else {"code": INTERNAL}


def serve_connected(connected, root, workspace=None, spawn=None):
    """Serve one connected socket until the peer closes it (`R-OG-14.1`).

    The reading loop is bounded by :data:`MAX_REQUEST_BYTES` and by one line per
    exchange, and every failure is answered with a code: a service that raised
    into the socket would leave the caller without a status, which is the one
    thing `R-OG-8.4` refuses.
    """

    workspace = _workspace(workspace, root)
    try:
        connected.settimeout(SOCKET_TIMEOUT_SECONDS)
    except (AttributeError, OSError):
        pass
    buffer = b""
    while True:
        try:
            chunk = connected.recv(4096)
        except OSError:
            return
        if not chunk:
            return
        buffer += chunk
        if len(buffer) > MAX_REQUEST_BYTES:
            _reply(connected, {"code": TOO_LARGE, "reason": REFUSAL_TOO_LARGE})
            buffer = b""
            continue
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            request = _parse(line)
            _reply(connected, handle(root, request, workspace=workspace, spawn=spawn))


def _parse(line):
    try:
        request = json.loads(line.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return {}
    return request if isinstance(request, dict) else {}


def _reply(connected, response):
    try:
        connected.sendall((json.dumps(response, ensure_ascii=True) + "\n").encode("utf-8"))
    except OSError:
        return


def _workspace(workspace, root):
    """The workspace a launch runs in: the one given, or the root's parent."""

    return Path(workspace) if workspace is not None else Path(root).parent


def handle(root, request, workspace=None, spawn=None, now=None, interface=None,
           resolve=None):
    """One request, one response: the protocol's whole dispatch, socket-free.

    Every mutating action needs an explicit `confirm: true` (`R-OG-8.1`) - except
    the usage read of `S1-50`, which the Providers page runs on each load with no
    click: that row is admitted unconfirmed, refused on `GET` by the route table,
    and bounded to the two sources that spend nothing. A root with no console
    store is refused before anything is opened or spawned, so this tier never
    creates the state it was asked to change (`RS-127`). The service token is this
    module's own custody and never crosses the protocol, so the token limb is
    proved against the store's API (`RS-98`).
    """

    try:
        action = request.get("action")
        if action not in ACTIONS:
            return {"code": BAD_REQUEST, "reason": "Unknown action."}
        # The usage read and the listing of a consultation spend nothing and send nothing, so
        # they run without a click (`S1-50`, `R-OG-59.1`).
        unconfirmed = (
            action == "usage"
            or (action == "consult" and request.get("verb") == "plan")
            # `R-OG-71.1`: the echo itself spends and writes nothing.
            or (action == "project" and request.get("verb") == "preview")
        )
        if not unconfirmed and request.get("confirm") is not True:
            return {"code": DECLINED, "reason": "This action needs an explicit confirmation."}
        refusal = state_refusal(root)
        if refusal is not None:
            return {"code": NO_STATE, "reason": refusal}
        if action == "control":
            return run_control(root, request)
        if action == "rotate":
            return rotate(root, request)
        if action == "usage":
            return probe_usage(root, request, spawn=spawn, now=now, interface=interface,
                               resolve=resolve)
        if action == "provider":
            return provider_action(root, request, spawn=spawn, resolve=resolve)
        if action == "model":
            return start_model_action(root, request)
        if action == "catalogue":
            return catalogue_action(root, request, spawn=spawn, resolve=resolve)
        if action == "consult":
            return consult_action(root, request, _workspace(workspace, root), spawn=spawn)
        if action == "project":
            return project_action(_workspace(workspace, root), request)
        if action == "alerts":
            return alerts_action(root, request)
        return launch(root, request, _workspace(workspace, root), spawn=spawn)
    except Exception:  # noqa: BLE001 - a service never answers with a traceback
        return {"code": INTERNAL, "reason": "The service could not answer this request."}


def run_control(root, request):
    """One run-control verb, applied once, behind a token the service holds.

    The order is the clause's: the run's lock, one `Store`, the token minted, then
    **one** transaction carrying the mutation, the spend and the audit row. A
    failure inside it rolls all three back, so the audit row cannot survive a
    mutation that did not happen (`R-OG-14.1`, `RS-95`).
    """

    run_id = request.get("run")
    verb = request.get("verb")
    if not isinstance(run_id, str) or not run_id:
        return {"code": BAD_REQUEST, "reason": "A run id is required."}
    if verb not in CONTROL_VERBS:
        return {"code": BAD_REQUEST, "reason": "Unknown run-control verb."}
    step = request.get("step")
    question = None
    if verb in ANSWER_VERBS:
        attempt, ordinal = request.get("attempt"), request.get("ordinal")
        if any(isinstance(item, bool) or not isinstance(item, int) for item in (attempt, ordinal)):
            return {"code": BAD_REQUEST, "reason": "An answer names a question by its attempt and ordinal."}
        question = (attempt, ordinal)
        step = f"{attempt}/{ordinal}"
    if verb == "choose":
        # `R-OG-91.1`: change a step's agent and model; no token, one transaction, one audit row.
        agent, model = request.get("agent"), request.get("model")
        if not isinstance(step, str) or not step or not (isinstance(agent, str) or isinstance(model, str)):
            return {"code": BAD_REQUEST, "reason": "choose needs a step and an agent or a model."}
        store = Store(Path(root))
        try:
            try:
                store.run(run_id)
            except WorkflowError:
                return {"code": UNKNOWN_RUN, "reason": "Unknown run."}
            if isinstance(model, str) and model:
                # `R-OG-99.1`: an unknown model is refused before anything changes.
                chosen = next((row for row in store.steps(run_id) if row["name"] == step), None)
                refusal = ""
                if chosen is not None and chosen["status"] in ("failed", "pending", "uncertain"):
                    kind = agent or chosen["agent"] or store.run(run_id)["kind"]
                    refusal = catalogue_refusal(Path(root), {step: (kind, model)})
                if refusal:
                    return {"code": DECLINED, "reason": refusal}
            try:
                with store.lock(run_id):
                    old, new = store.set_step_choice(
                        run_id, step, agent or None, model or None, actor="web",
                        acknowledge_uncertain=request.get("acknowledge_uncertain") is True)
            except WorkflowError as exc:
                return {"code": DECLINED, "reason": str(exc)}
            return {"code": OK, "action": verb, "run": run_id, "step": step,
                    "old": list(old), "new": list(new)}
        finally:
            store.close()
    if verb == "retry":
        if not isinstance(step, str) or not step:
            return {"code": BAD_REQUEST, "reason": "retry needs a step."}
        if request.get("acknowledge_uncertain") is not True:
            return {
                "code": DECLINED,
                "reason": "retry needs acknowledge_uncertain: true.",
            }
    store = Store(Path(root))
    try:
        try:
            store.run(run_id)
        except WorkflowError:
            return {"code": UNKNOWN_RUN, "reason": "Unknown run."}
        try:
            with store.lock(run_id):
                token_step = step if verb == "retry" or question else None
                token = store.issue_token(
                    run_id, verb, step=token_step,
                    acknowledged=bool(request.get("acknowledge_uncertain")),
                )
                with store.write():
                    store.consume_token_in_transaction(token, run_id, verb, step=token_step)
                    if verb == "answer":
                        store.answer_in_transaction(
                            run_id, question[0], question[1], request.get("choice"),
                            request.get("text"))
                    elif verb == "unanswer":
                        store.unanswer_in_transaction(run_id, question[0], question[1])
                    # `R-OG-16.5`: the stop itself is this transaction, so the pause,
                    # the orphan close and the one `audit` row land together or not
                    # at all. A run whose worker is gone reads `stopped` at once.
                    if verb == "stop":
                        store.stop_in_transaction(run_id)
                    store.audit(
                        action=f"control:{verb}",
                        outcome=OK,
                        run_id=run_id,
                        actor="web",
                        prefix=token_prefix(token),
                    )
        except WorkflowError as exc:
            return {"code": _control_code(verb, exc), "reason": str(exc)}
        return {"code": OK, "action": verb, "run": run_id}
    finally:
        store.close()


def _control_code(verb, error):
    text = str(error).lower()
    if "active worker" in text or "live attempt" in text:
        return BUSY
    if "unknown run" in text:
        return UNKNOWN_RUN
    if verb in ANSWER_VERBS and "unknown question" in text:
        return UNKNOWN_STEP
    if verb == "retry" and ("step" in text or "attempt" in text):
        return UNKNOWN_STEP
    return DECLINED


def rotate(root, request):
    """Rotate the oversized transcripts of every run (`R-OG-14.2`).

    The runs are enumerated **first**, then their locks are taken in ascending id
    order with skip-if-held, so a held lock is never confused with an unknown run
    (`RD-71`, `DBA-OG-03`). The dry run takes no lock and writes no byte
    (`RD-95`), a running attempt answers `409`-in-protocol `running_attempts`, and
    an archive is created `O_EXCL` so a second rotation raises rather than
    overwrites (`DBA-OG-12`).

    **The dry run is the default** (`R-OG-14.2`): a request that carries no
    ``dry_run`` moves no byte, so a caller that forgot the field cannot truncate a
    transcript. ``dry_run`` admits the two booleans only; any other value is
    ``bad_request`` rather than a truthiness guess.
    """

    try:
        max_bytes = int(request.get("max_bytes", DEFAULT_MAX_BYTES))
    except (TypeError, ValueError):
        return {"code": BAD_REQUEST, "reason": "max_bytes must be an integer."}
    if max_bytes < 0:
        return {"code": BAD_REQUEST, "reason": "max_bytes must not be negative."}
    dry_run = request.get("dry_run", True)
    if not isinstance(dry_run, bool):
        return {"code": BAD_REQUEST, "reason": "dry_run must be true or false."}
    store = Store(Path(root))
    try:
        if store.running_attempt_ids():
            return {"code": RUNNING_ATTEMPTS, "reason": "A step attempt is still running."}
        run_ids = sorted(run["id"] for run in store.list_runs())
        report = {"rotated": [], "kept": [], "skipped": [], "dry_run": dry_run}
        with ExitStack() as stack:
            for run_id in run_ids:
                if not dry_run:
                    try:
                        stack.enter_context(store.lock(run_id))
                    except WorkflowError:
                        report["skipped"].append(run_id)
                        continue
                _rotate_run(store.directory / "transcripts" / run_id, max_bytes,
                            dry_run, report)
        return {"code": OK, **report}
    finally:
        store.close()


def _rotate_run(directory, max_bytes, dry_run, report):
    """Rotate the oversized files of one run; no lock is taken here.

    A transcript lives one step directory deeper than the run's own
    (`transcripts/<run>/<step>/<attempt>.jsonl`), so the walk is recursive. The
    containment check is on every resolved path, and a symlink is skipped rather
    than followed: the read tier answers `404` for one and this tier refuses to
    write through one.
    """

    directory = Path(directory)
    if not directory.is_dir():
        return report
    root = directory.resolve()
    for path in sorted(directory.rglob("*.jsonl")):
        # A symlink is refused **before** it is resolved: `resolve()` would follow
        # it and the check would then be looking at the target, never at the link.
        if path.is_symlink():
            report["skipped"].append(path.name)
            continue
        resolved = path.resolve()
        if root not in resolved.parents or not resolved.is_file():
            report["skipped"].append(path.name)
            continue
        if resolved.stat().st_size <= max_bytes:
            report["kept"].append(path.name)
            continue
        report["rotated"].append(path.name)
        if dry_run:
            continue
        archive = _exclusive_archive(resolved)
        _gzip_into(resolved, archive)
        resolved.write_text("", encoding="utf-8")
    return report


def _exclusive_archive(source):
    """A fresh `O_EXCL` archive path beside ``source``; never an existing name."""

    for index in range(MAX_ARCHIVE_ATTEMPTS):
        candidate = source.with_name(f"{source.name}.{index}{ARCHIVE_SUFFIX}")
        try:
            handle = os.open(candidate, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            continue
        except OSError:
            raise WorkflowError("The transcript archive could not be created.")
        # The file now exists and is reserved: nothing else can take this name.
        os.close(handle)
        return candidate
    raise WorkflowError("No archive name is free beside this transcript.")


def _gzip_into(source, archive):
    """Gzip ``source`` into the already-reserved ``archive``, then truncate it."""

    import gzip
    import shutil

    with source.open("rb") as reader, archive.open("wb") as raw:
        with gzip.GzipFile(filename=archive.name, mode="wb", fileobj=raw, mtime=0) as writer:
            shutil.copyfileobj(reader, writer)
        raw.flush()
        os.fsync(raw.fileno())


#: One refresh of one agent's catalogue at a time in this process (`R-OG-80.5`).
_REFRESH_LOCKS = {kind: threading.Lock() for kind in CATALOGUE_KINDS}


def judge_model(root, kind, model):
    """``(refusal, warning)`` for one model on one agent (`R-OG-80.1` to `80.3`), both ``""`` if known.

    The one judgement of Launch, `create`, a step's start and Consult. A model outside the stored
    catalogue and the provider's default is judged again after one refresh, from listing sources
    only. Still absent after a successful refresh, it is refused; when the refresh is impossible
    nothing is established, so it is not refused and the warning says why.
    """

    if not model or kind not in CATALOGUE_KINDS or model in views_json.model_choices(root, kind):
        return "", ""
    with _REFRESH_LOCKS[kind]:
        payload = agent_catalogue(root, kind, refresh=True)
    if model in views_json.model_choices(root, kind):
        return "", ""
    listed = f"source {payload['source']}, read {payload['read_at'] or 'never'}"
    if payload["reason"]:
        return "", (f"Warning: the catalogue of {kind} ({listed}) does not list {model} and could "
                    f"not be refreshed: {payload['reason'].rstrip('.')}. The step starts.")
    return f"The model {model} is not in the {kind} catalogue ({listed}).", ""


def run_model_refusal(root, kind, model):
    """``""``, or why ``model`` of agent ``kind`` may not run a step (`R-OG-75.4`).

    Only a local model judged `Discussions only` is barred. With no model named the local
    agent takes the first installed one (`R-OG-73.2`), so that one is judged.
    """

    if kind != "ollama":
        return ""
    if not model:
        rows = (ollama_probe() or {}).get("models") or []
        if not rows:
            return ""  # the step itself says that Ollama did not answer
        model = rows[0]["name"]
    if views_json.local_verdicts(root, [model])[model] != views_json.VERDICT_DISCUSSION:
        return ""
    return (f"The model {model} is judged {views_json.VERDICT_DISCUSSION} and cannot be "
            "selected for a run.")


def catalogue_refusal(root, choices, role_choices=None):
    """The first model refused for the agent it is paired with, or ``""`` (`R-OG-67.3`, `R-OG-80`).

    A pair that names no model chooses nothing. A pair that names a model and no
    agent names no catalogue to check it against, so nothing is refused here - the
    step's start covers that case.
    """

    pairs = list((choices or {}).values()) + list((role_choices or {}).values())
    for agent, model in pairs:
        if agent:
            refusal = judge_model(root, agent, model)[0] or run_model_refusal(root, agent, model)
            if refusal:
                return refusal
    return ""


def launch(root, request, workspace, spawn=None):
    """Create one run from a file under `spec/` (`R-OG-11`).

    The path is resolved and contained **before** any spawn, the phase must be one
    of the two the console records, and the child's argv, `cwd`, `stdin` and
    environment are the clause's own. The request returns after the first stdout
    line - the run id - and a thread drains the rest to EOF, so the caller never
    waits on the child (`R-OG-11.3`).
    """

    if client_update_running(root):
        return {"code": DECLINED, "reason": REFUSAL_LAUNCH_DURING_UPDATE}
    phase = request.get("phase", "dev")
    if phase not in ("dev", "prod"):
        return {"code": BAD_PHASE, "reason": "phase must be dev or prod."}
    bugfix = None
    if request.get("bugfix") is True:
        # `R-OG-56.3`: the pending answers become the typed request of one new run.
        prepared = bugfix_prepare(root, request, workspace)
        if "code" in prepared:
            return prepared
        request, bugfix = prepared["request"], prepared
    try:
        # `R-OG-20.2`/`R-OG-20.3`: the five pickers' choices are validated here,
        # before a spawn, by the same predicate the store applies to a stored pair
        # (`R-A-60`). A refused literal creates no child and no run.
        choices = resolve_choices(request.get("choices"), LAUNCH_STEPS)
        # `R-OG-20.6`/`R-OG-20.7`: the same for a role's pair, validated against the
        # profiles this workspace carries - an unknown role is refused here rather
        # than stored and ignored.
        role_choices = resolve_role_choices(request.get("roles"), roles_of(workspace))
        refuse_local_role_pairs(None, choices, role_choices)
    except WorkflowError as exc:
        return {"code": BAD_REQUEST, "reason": str(exc)}
    # `R-OG-20.5`: the field accepts no value outside the agent's measured
    # catalogue, and a datalist is not a constraint - the posted pair is refused by
    # name here, before any child, with the `runs` count untouched (`F1`).
    refusal = catalogue_refusal(root, choices, role_choices)
    if refusal:
        return {"code": BAD_REQUEST, "reason": refusal}
    # `R-OG-31.1`: a typed request is written to the console's store, never to a
    # project, and launched as its own run; an empty one falls back to the spec file.
    typed = request.get("request")
    if typed not in (None, ""):
        if not isinstance(typed, str) or len(typed.encode("utf-8")) > TYPED_REQUEST_LIMIT:
            return {"code": BAD_REQUEST, "reason": "The typed request must be text of at most 64 KiB."}
        if typed.strip():
            directory = Path(workspace) / ".acp-orchestrator" / "requests"
            directory.mkdir(parents=True, exist_ok=True)
            typed_path = directory / f"{os.urandom(8).hex()}.md"
            typed_path.write_text(typed, encoding="utf-8")
            outcome = typed_path
        else:
            outcome = _contained_spec(workspace, request.get("spec"))
    else:
        outcome = _contained_spec(workspace, request.get("spec"))
    if isinstance(outcome, dict):
        return outcome
    spawn = subprocess.Popen if spawn is None else spawn
    # `R-OG-29`: "Deliver at the end" is checked by default; only an unchecked box
    # drops nothing and adds `--no-deliver`. Every gate of the command line still applies.
    deliver = request.get("deliver", True)
    if not isinstance(deliver, bool):
        return {"code": BAD_REQUEST, "reason": "deliver must be true or false."}
    # `R-OG-24.1`: the target is a listed project, checked before any child runs.
    project = request.get("project")
    if project not in (None, ""):
        if not isinstance(project, str):
            return {"code": BAD_REQUEST, "reason": "The project must be a listed path."}
        try:
            projects.resolve(workspace, project)
        except WorkflowError as exc:
            return {"code": BAD_REQUEST, "reason": str(exc)}
    # `R-OG-23.2`: the number of developers, refused before a child runs.
    max_parallel = request.get("max_parallel")
    if max_parallel not in (None, ""):
        try:
            max_parallel = str(parallel.parse_max_parallel(str(max_parallel)))
        except parallel.PlanError as exc:
            return {"code": BAD_REQUEST, "reason": str(exc)}
    argv = [sys.executable, "-m", LAUNCH_MODULE, "start", str(outcome), "--phase", phase]
    if bugfix:
        argv.extend(["--commit-spec", bugfix["path"]])
    if not deliver:
        argv.append(LAUNCH_NO_DELIVER)
    if project not in (None, ""):
        argv.extend(["--project", project])
    if max_parallel not in (None, ""):
        argv.extend(["--max-parallel", max_parallel])
    # `R-OG-21.1`: the window's Branch field takes the same path as `--branch`, and
    # the name is refused by the console before any child runs, so the field cannot
    # smuggle an operand into an argv. One operand, one refusal, one sentence.
    branch = request.get("branch")
    if branch not in (None, ""):
        if not isinstance(branch, str) or len(branch) > 200 or any(
                character.isspace() for character in branch) or ".." in branch:
            return {"code": BAD_REQUEST, "reason": REFUSAL_BRANCH}
        argv.extend(["--branch", branch])
    for step, (agent, model) in choices.items():
        if agent or model:
            argv.extend(["--choice", f"{step}:{agent or ''}:{model or ''}"])
    # `R-OG-20.6`/`R-OG-20.7`: a role's pair reaches the run as the command line's own option.
    for role, (agent, model) in role_choices.items():
        argv.extend(["--role", f"{role}:{agent or ''}:{model or ''}"])
    environment = _environment()
    try:
        child = spawn(
            argv,
            cwd=str(workspace),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=environment,
        )
    except OSError:
        return {"code": INTERNAL, "reason": "The flow could not be launched."}
    run_id = _first_line(child)
    threading.Thread(target=_drain, args=(child,), daemon=True).start()
    # `R-OG-21.2`: the window shows the refusal. The console's refusal is the one
    # `Error: ` line it prints before a run exists, so it is reported as the launch's
    # reason instead of being read as a run id.
    if run_id.startswith(ERROR_PREFIX):
        if bugfix:
            # A refused bug-fix launch leaves nothing behind, and its answers stay pending.
            Path(outcome).unlink(missing_ok=True)
        return {"code": BAD_REQUEST, "reason": run_id}
    if not run_id:
        return {"code": INTERNAL, "reason": "The launched console printed no run id."}
    if bugfix:
        bugfix_record(root, run_id, bugfix["refs"])
    return {"code": OK, "run": run_id, "phase": phase}


PROJECT_VERBS = ("preview", "add")


def project_action(workspace, request):
    """The two verbs of adding a target project from the Launch page (`R-OG-71.1`).

    ``preview`` resolves and echoes a path, writing nothing. ``add`` adds it only
    when the digest of the echo the operator confirmed is the digest of the path
    as it stands, serialised against a concurrent addition (`R-OG-71.2`). The
    allow-list is kept at the console's own workspace, the same root
    :func:`projects.resolve` already reads it from for a launch's own
    ``--project`` (this function's `root` would be its nested state directory).
    """

    from . import projects

    verb = request.get("verb")
    if verb not in PROJECT_VERBS:
        return {"code": BAD_REQUEST, "reason": "Unknown project verb."}
    try:
        if verb == "preview":
            return {"code": OK, "preview": projects.preview(request.get("path"))}
        text = projects.add_confirmed(workspace, request.get("path"), request.get("digest"))
        return {"code": OK, "project": text}
    except WorkflowError as exc:
        return {"code": BAD_REQUEST, "reason": str(exc)}


CONSULT_VERBS = ("plan", "send", "finding")


def consult_action(root, request, workspace, spawn=None):
    """The three verbs of a consultation (`R-OG-59`): list what would leave, send, keep a finding.

    ``plan`` sends nothing and writes nothing. ``send`` creates the consultation only when the
    digest of the list the operator confirmed is the digest of the list as it stands, then runs
    it in a child that outlives the request, so the caller never waits on a model.
    ``finding`` keeps, drops or edits one finding. Every refusal is one fixed sentence.
    """

    from . import consult

    verb = request.get("verb")
    if verb not in CONSULT_VERBS:
        return {"code": BAD_REQUEST, "reason": "Unknown consultation verb."}
    try:
        if verb == "plan":
            listed = consult.plan(workspace, request, root=root)
            return {"code": OK, "plan": {k: listed[k] for k in
                                         ("agent", "model", "provider", "items", "digest", "summary")}}
        if verb == "send":
            if client_update_running(root):
                return {"code": DECLINED, "reason": REFUSAL_LAUNCH_DURING_UPDATE}
            authority = request.get("authority")
            if not isinstance(authority, str) or not consult.AUTHORITY_PATTERN.match(authority):
                return {"code": BAD_REQUEST, "reason": consult.REFUSAL_AUTHORITY}
            store = Store(Path(root))
            try:
                consult_id = consult.create(store.db, workspace, request, root=root)
            finally:
                store.close()
            spawn = subprocess.Popen if spawn is None else spawn
            try:
                child = spawn(
                    [sys.executable, "-m", LAUNCH_MODULE, "consult-run", consult_id,
                     "--authority", authority],
                    cwd=str(workspace), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, env=_environment())
            except OSError:
                return {"code": INTERNAL, "reason": "The consultation could not be started."}
            threading.Thread(target=_drain, args=(child,), daemon=True).start()
            return {"code": OK, "consultation": consult_id}
        store = Store(Path(root))
        try:
            consult.set_finding(store.db, request.get("consultation"), request.get("ordinal"),
                                state=request.get("state"), text=request.get("text"))
        finally:
            store.close()
        return {"code": OK}
    except WorkflowError as exc:
        return {"code": BAD_REQUEST, "reason": str(exc)}


#: `R-OG-56.3`: the bug-fix specification is a fixed template; only the recorded answers
#: fill it, and the text is a file, never part of a command line.
BUGFIX_INTRO = (
    "This request holds the answers the operator gave to open questions of earlier runs. "
    "Fix what each answer asks for, and change nothing else."
)
REFUSAL_NO_ANSWER = "No answer is pending, so there is nothing to launch."
REFUSAL_ANSWERS_CHANGED = "The pending answers changed since the page was loaded; reload the page."
REFUSAL_NO_IDENTITY = "Git has no identity to commit with; set user.name and user.email."


def bugfix_text(stamp, pending, findings=()):
    """The bug-fix specification: one section per pending answer, in the order shown, then one
    per kept finding of a consultation, each with its source (`R-OG-59.4`)."""

    lines = [f"# Bug-fix request {stamp}", "", BUGFIX_INTRO, ""]
    for number, item in enumerate(pending, 1):
        choice = (f"{item['choice']}. {views_json.mask(item['choice_label'] or '')}"
                  if item["choice"] is not None else "none")
        lines += [
            f"## Answer {number}", "",
            f"- Run: {item['run_id']}",
            f"- Question: Q{item['ordinal']} {views_json.question_text(item['question'])}",
            f"- Choice: {choice}",
            f"- Text: {item['text'] or 'none'}", "",
        ]
    for number, item in enumerate(findings, 1):
        lines += [
            f"## Finding {number}", "",
            f"- Source: {item['source']}",
            f"- Finding: {views_json.mask(item['text'])}", "",
        ]
    return "\n".join(lines)


def bugfix_prepare(root, request, workspace):
    """The checks and the text of a bug-fix launch, before any child or file exists.

    A refusal returns a coded reply and writes nothing: the answers stay pending.
    """

    from . import delivery  # lazy: `delivery` is a heavy import

    reading = reader.ReadOnlyStore(Path(root))
    try:
        pending = reading.pending_answers()
        findings = reading.pending_findings()
    finally:
        reading.close()
    if not pending and not findings:
        return {"code": BAD_REQUEST, "reason": REFUSAL_NO_ANSWER}
    refs = request.get("refs")
    listed = [i["ref"] for i in pending] + [i["ref"] for i in findings]
    if refs is not None and (not isinstance(refs, list) or sorted(map(str, refs)) != sorted(listed)):
        return {"code": BAD_REQUEST, "reason": REFUSAL_ANSWERS_CHANGED}
    if delivery.is_git_repository(workspace):
        git = delivery.default_git
        try:
            if git(workspace, "status", "--porcelain").stdout.strip():
                return {"code": BAD_REQUEST, "reason": delivery.REFUSAL_UNCOMMITTED}
            if git(workspace, "var", "GIT_COMMITTER_IDENT", check=False).returncode != 0:
                return {"code": BAD_REQUEST, "reason": REFUSAL_NO_IDENTITY}
        except delivery.DeliveryError as exc:
            return {"code": BAD_REQUEST, "reason": ERROR_PREFIX + str(exc)}
    stamp = time.strftime("%Y-%m-%d", time.gmtime()) + "-" + os.urandom(4).hex()
    branch = request.get("branch")
    return {
        "request": dict(request, request=bugfix_text(stamp, pending, findings), spec=None,
                        branch=branch if branch not in (None, "") else f"task/bugfix-{stamp}"),
        "path": f"spec/bugfix/{stamp}.md",
        "refs": listed,
    }


def bugfix_record(root, run_id, refs):
    """Name the launched answers in one `launch-bugfix` audit row, so they are not launched again."""

    from .state import BUGFIX_ACTION

    store = Store(Path(root))
    try:
        with store.write():
            store.audit(action=BUGFIX_ACTION, outcome=OK, run_id=run_id,
                        question_ref=",".join(refs), actor="web")
    finally:
        store.close()


def _contained_spec(workspace, value):
    """The resolved path inside `<workspace>/spec`, or a refusal code."""

    if not isinstance(value, str) or not value.strip():
        return {"code": BAD_REQUEST, "reason": "A spec file is required."}
    spec_root = (Path(workspace) / SPEC_DIRECTORY).resolve()
    candidate = Path(value)
    if not candidate.is_absolute():
        candidate = Path(workspace) / candidate
    try:
        resolved = candidate.resolve()
    except OSError:
        return {"code": PATH_OUTSIDE_SPEC, "reason": REFUSAL_SPEC_ROOT}
    if resolved != spec_root and spec_root not in resolved.parents:
        return {"code": PATH_OUTSIDE_SPEC, "reason": REFUSAL_SPEC_ROOT}
    if resolved.suffix not in SPEC_SUFFIXES or not resolved.is_file():
        return {"code": PATH_OUTSIDE_SPEC, "reason": REFUSAL_NOT_A_SPEC}
    return resolved


def _first_line(child):
    """The first stdout line of the child, or ``""`` when it printed none."""

    stream = getattr(child, "stdout", None)
    if stream is None:
        return ""
    try:
        line = stream.readline()
    except (OSError, ValueError):
        return ""
    if isinstance(line, bytes):
        line = line.decode("utf-8", "replace")
    return str(line).strip().splitlines()[0] if str(line).strip() else ""


def _drain(child):
    """Read the child's remaining output to EOF so it never blocks on a full pipe."""

    stream = getattr(child, "stdout", None)
    if stream is None:
        return
    try:
        while stream.readline():
            continue
    except (OSError, ValueError):
        return


def _utc_now():
    """The reading's own timestamp, in the one form a card renders (`R-OG-12.4`)."""

    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _environment():
    """The minimal environment a probe or a launch receives (`R-OG-11.3`, `L13`)."""

    return {name: os.environ[name] for name in LAUNCH_ENV_KEYS if name in os.environ}


def resolve_reset(text, now=None):
    """The UTC instant of one CLI reset text, or ``""`` when it cannot be placed (`R-OG-36.1`).

    The reset carries no year, so the year is the current UTC year, rolled forward
    one year when that instant is at or before ``now`` (the December-to-January
    wraparound). The text is placed by its named zone through :mod:`zoneinfo`; a
    text with no zone, a zone the platform does not carry, or an impossible date is
    not placed, and the caller shows the CLI's words as they were written.
    """

    import datetime
    import zoneinfo

    match = STATUS_RESET.match(str(text or "").strip())
    if match is None or not match.group("zone"):
        return ""
    month = MONTHS.get(match.group("month")[:3].lower())
    if month is None:
        return ""
    try:
        zone = zoneinfo.ZoneInfo(match.group("zone").strip())
    except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
        return ""
    hour, minute = 0, 0
    if match.group("hour") is not None:
        hour = int(match.group("hour")) % 12
        hour += 12 if match.group("meridiem").lower() == "pm" else 0
        minute = int(match.group("minute") or 0)
        if hour > 23 or minute > 59:
            return ""
    clock = (
        datetime.datetime.now(datetime.timezone.utc) if now is None
        else now.astimezone(datetime.timezone.utc)
    )
    year = clock.year
    for _attempt in range(2):
        try:
            local = datetime.datetime(
                year, month, int(match.group("day")), hour, minute, tzinfo=zone
            )
        except ValueError:
            return ""
        instant = local.astimezone(datetime.timezone.utc)
        if instant > clock:
            return instant.strftime("%Y-%m-%dT%H:%M:%SZ")
        year += 1
    return ""


def parse_status(text, now=None):
    """What a usage report states: its windows, and its other lines as notices (`R-OG-36`).

    Every window line becomes a window with its label as the CLI states it, its
    percentage and its reset, placed by :func:`resolve_reset` when it can be. A
    percentage over 100 is kept, not dropped: the page shows its sentence and draws
    no gauge (`R-OG-36.2`). Every other non-blank line - the warning about the end of
    the sign-in, a note that figures are approximate - is a notice and is never
    dropped (`R-OG-36.3`); a report longer than :data:`STATUS_NOTICE_LINES` ends with
    a notice that counts the lines left out.
    """

    windows, notices, left_out = [], [], 0
    for raw in str(text).splitlines():
        line = raw.strip()
        if not line:
            continue
        match = STATUS_WINDOW.match(line)
        if match:
            reset = (match.group("reset") or "").strip()
            windows.append({
                "name": match.group("label").strip(),
                "percent": int(match.group("percent")),
                "reset": reset,
                "reset_at": resolve_reset(reset, now) if reset else "",
                "exhausted": False,
                "refused": "",
            })
            continue
        match = STATUS_EXHAUSTED.match(line)
        if match:
            refused = (match.group("refused") or "").strip()
            windows.append({
                "name": match.group("label").strip(),
                "percent": None,
                "reset": "",
                "reset_at": "",
                "exhausted": True,
                "refused": refused,
            })
            continue
        if len(notices) < STATUS_NOTICE_LINES:
            notices.append(line[:STATUS_NOTICE_CHARS])
        else:
            left_out += 1
    if left_out:
        notices.append(f"{left_out} more line(s) of the report not shown.")
    return {"windows": windows, "notices": notices}


#: How each provider's usage report is read (`R-OG-39.4`), one row per card, by the
#: form the installed CLI was measured to answer. ``status`` is a text report read by
#: :func:`parse_status`; ``none`` is a CLI measured to carry no usage command that calls
#: no model, so its status command is never run and the card keeps `R-OG-36.5` (its
#: reason, no bar, no number); ``unverified`` is a CLI that is not installed here, whose
#: command is still tried, with the same parser, on a host that carries it. ``vibe_cli``
#: (v2.9.9, `R-OG-52.3`) runs the :data:`PROVIDER_CLI_PROBES` argv with no stdin, parses
#: the report with :func:`parse_vibe_usage`, and falls back to the app server's
#: ``account/read`` inside the CLI source when the probe printed no window. The measured
#: forms are recorded in `docs/tasks/v2.8.0-determinism.md`.
PROVIDER_PARSERS = {
    "anthropic": "status",
    "google": "agy",
    "openai": "codex",
    "mistral": "vibe_cli",
    "openrouter": "unverified",
    "qwen": "unverified",
    "kimi": "unverified",
}
#: The forms whose status command is never spawned.
UNREADABLE_FORM = "none"

#: `R-OG-52`: the forms measured on 2026-12-14 (`docs/tasks/v2.9.1.md`). ``agy`` is a
#: tab-separated report, ``codex`` and ``vibe`` a JSON-RPC exchange with the provider's
#: own app server. None of the three calls a model or spends allowance.
AGY_LINE = re.compile(
    r"^(?P<group>[^\t]+)\t(?P<label>[^\t]+)\t(?P<remaining>\d{1,3})\s*%"
    r"(?:\t(?P<reset>\S+))?\s*$"
)
RPC_CLIENT = {"name": "acpgen-usage", "version": "0"}
#: `R-OG-96.4`: what Vibe's app server is told. It chooses the credential by the client's entrypoint:
#: unnamed, it read an API key while the operator's own `vibe` used the signed-in plan.
VIBE_RPC_CLIENT = {**RPC_CLIENT, "entrypoint": "cli"}
#: The bound of one app-server exchange, the whole of it (spawn to answer).
RPC_TIMEOUT_SECONDS = 15.0


def _iso_from_epoch(value):
    """A UTC ``YYYY-MM-DDTHH:MM:SSZ`` from epoch seconds, or ``""``."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ""
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(value))
    except (OverflowError, OSError, ValueError):
        return ""


def parse_agy(text):
    """`R-OG-52.1`: each ``<group>\t<label>\t<N>%\t<reset>`` line is a window, ``100 - N`` used.

    Any other non-blank line is a notice, as in :func:`parse_status`.
    """

    windows, notices = [], []
    for raw in str(text).splitlines():
        line = raw.strip()
        if not line:
            continue
        match = AGY_LINE.match(raw.strip("\r\n"))
        if match is None:
            if len(notices) < STATUS_NOTICE_LINES:
                notices.append(line[:STATUS_NOTICE_CHARS])
            continue
        remaining = int(match.group("remaining"))
        label = re.sub(r"\s+Remaining$", "", match.group("label").strip())
        windows.append({
            "name": f"{match.group('group').strip()} {label}"[:80],
            "percent": 100 - remaining,
            "reset": "",
            "reset_at": (match.group("reset") or "").strip(),
            "exhausted": False,
            "refused": "",
        })
    return {"windows": windows, "notices": notices}


def duration_label(minutes):
    """A window's name from its length in minutes (`R-OG-52.2`): ``Monthly``, ``5-hour``..."""

    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or minutes <= 0:
        return "Limit"
    minutes = int(minutes)
    if 28 * 1440 <= minutes <= 31 * 1440:
        return "Monthly"
    if minutes == 7 * 1440:
        return "Weekly"
    if minutes == 1440:
        return "Daily"
    if minutes % 1440 == 0:
        return f"{minutes // 1440}-day"
    if minutes % 60 == 0:
        return f"{minutes // 60}-hour"
    return f"{minutes}-minute"


def parse_codex(reply):
    """The windows of one ``account/rateLimits/read`` answer, one per limit given."""

    result = reply.get("result") if isinstance(reply, dict) else None
    if not isinstance(result, dict):
        return {"windows": [], "notices": [], "reason": "Codex's app server answered something unreadable."}
    limits = result.get("rateLimitsByLimitId")
    if not isinstance(limits, dict) or not limits:
        single = result.get("rateLimits")
        limits = {"codex": single} if isinstance(single, dict) else {}
    windows = []
    for limit_id, limit in limits.items():
        if not isinstance(limit, dict):
            continue
        extra = limit.get("limitName")
        prefix = f"{extra} " if isinstance(extra, str) and extra.strip() else (
            "" if limit_id == "codex" else f"{limit_id} "
        )
        for key in ("primary", "secondary"):
            entry = limit.get(key)
            if not isinstance(entry, dict):
                continue
            used = entry.get("usedPercent")
            if isinstance(used, bool) or not isinstance(used, (int, float)):
                continue
            windows.append({
                "name": f"{prefix}{duration_label(entry.get('windowDurationMins'))}"[:80],
                "percent": int(round(used)),
                "reset": "",
                "reset_at": _iso_from_epoch(entry.get("resetsAt")),
                "exhausted": False,
                "refused": "",
            })
    if not windows:
        return {"windows": [], "notices": [], "reason": "Codex's app server reported no rate limit."}
    return {"windows": windows, "notices": []}


#: `R-OG-96.4`: an API plan has no allowance, so it is not a source that could not be read.
VIBE_API_PLAN_REASON = "this client reports no usage: Vibe answered with an API key, which is billed per use."


def parse_vibe(reply):
    """The monthly allowance of one ``account/read`` answer (`R-OG-52.3`)."""

    result = reply.get("result") if isinstance(reply, dict) else None
    account = result.get("account") if isinstance(result, dict) else None
    account = account if isinstance(account, dict) else {}
    budget = account.get("budget")
    plan = account.get("plan") if isinstance(account.get("plan"), dict) else {}
    title = plan.get("title") or plan.get("name")
    payg = budget.get("paygEnabled") if isinstance(budget, dict) else None
    # `R-OG-78.6`: the plan and pay-as-you-go state, when the server reports them. No
    # identity field of the account is read.
    stated = {
        "plan": title[:80] if isinstance(title, str) else "",
        "payg": ("on" if payg else "off") if isinstance(payg, bool) else "",
    }
    if not isinstance(budget, dict):
        if plan.get("kind") == "api":
            return {"windows": [], "notices": [], **stated, "reason": VIBE_API_PLAN_REASON}
        return {"windows": [], "notices": ["This Vibe plan reports no usage allowance."], **stated}
    used = budget.get("usagePercentage")
    if isinstance(used, bool) or not isinstance(used, (int, float)):
        return {"windows": [], "notices": [], **stated,
                "reason": "Vibe's app server reported a budget with no usage percentage."}
    reset = budget.get("resetAt")
    return {"windows": [{
        "name": "Monthly allowance",
        "percent": int(round(used)),
        "reset": "",
        "reset_at": reset if isinstance(reset, str) else "",
        "exhausted": False,
        "refused": "",
    }], "notices": [], **stated}


#: One line of the Vibe CLI's `/usage` report carrying a percentage (`R-OG-52.3`, v2.9.9):
#: a label, `<N>%` and the word `used` or `remaining`, with an optional ISO reset. Measured on
#: 3.2.9 the non-interactive form prints no such line (the command needs a terminal), so this
#: recognizes the line a host whose CLI prints it would carry; anything else is a notice.
VIBE_CLI_USAGE_LINE = re.compile(
    r"^(?P<label>[^\t:]{3,60}?)\s*:?\s*(?P<pct>\d{1,3})\s*%\s*(?P<kind>used|remaining)"
    r"(?:\s*.*?\b(?P<reset>\d{4}-\d{2}-\d{2}T[0-9:]+Z))?\s*$",
    re.IGNORECASE,
)


def parse_vibe_usage(text):
    """The windows of one `vibe /usage` text report (`R-OG-52.3`, v2.9.9).

    Each line carrying `<N>% used` (or `remaining`, read as ``100 - N``) becomes one window;
    every other non-blank line is a notice, as in :func:`parse_status`. The measured 3.2.9
    non-interactive form prints no window line, so this returns no windows and
    :func:`cli_reading` falls back to the app server.
    """

    windows, notices = [], []
    for raw in str(text).splitlines():
        line = raw.strip()
        if not line:
            continue
        match = VIBE_CLI_USAGE_LINE.match(line)
        if match is None:
            if len(notices) < STATUS_NOTICE_LINES:
                notices.append(line[:STATUS_NOTICE_CHARS])
            continue
        percent = int(match.group("pct"))
        if match.group("kind").lower() == "remaining":
            percent = 100 - percent
        windows.append({
            "name": match.group("label").strip()[:80] or "Allowance",
            "percent": percent,
            "reset": "",
            "reset_at": (match.group("reset") or "").strip(),
            "exhausted": False,
            "refused": "",
        })
    return {"windows": windows, "notices": notices}


class _RpcChild:
    """One bounded JSON-RPC conversation with a provider's app server over stdio.

    The child gets the minimal environment, no stderr and one deadline for the whole
    exchange; :meth:`close` always kills it. A reader thread feeds a queue so a child
    that never answers cannot hold the service (`R-OG-17.3`).
    """

    def __init__(self, argv, spawn, timeout):
        import queue

        self.deadline = time.monotonic() + timeout
        self.lines = queue.Queue()
        self.child = None
        self.next_id = 0
        #: `R-OG-89.1`: why the last call answered nothing - the server's own error
        #: (its code and message), or ``None`` for a timeout or a closed pipe - so a
        #: reading that comes back empty can say why instead of saying nothing.
        self.last_error = None
        spawn = subprocess.Popen if spawn is None else spawn
        try:
            self.child = spawn(
                list(argv), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, env=client_environment(_environment()),
            )
        except OSError:
            self.child = None
            return
        threading.Thread(target=self._read, daemon=True).start()

    @property
    def alive(self):
        return self.child is not None

    def _read(self):
        stream = getattr(self.child, "stdout", None)
        try:
            while stream is not None:
                line = stream.readline()
                if not line:
                    break
                if isinstance(line, bytes):
                    line = line.decode("utf-8", "replace")
                self.lines.put(line)
        except (OSError, ValueError):
            pass
        self.lines.put(None)

    def _write(self, message):
        data = json.dumps(message) + "\n"
        stream = self.child.stdin
        try:
            try:
                stream.write(data)
            except TypeError:
                stream.write(data.encode("utf-8"))
            stream.flush()
        except (OSError, ValueError):
            return False
        return True

    def notify(self, method, params=None):
        message = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        return self.alive and self._write(message)

    def call(self, method, params=None):
        """The answer to one request, or ``None`` on a timeout, a closed pipe or an error."""

        import queue

        if not self.alive:
            return None
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": self.next_id, "method": method}
        if params is not None:
            message["params"] = params
        if not self._write(message):
            return None
        while True:
            remaining = self.deadline - time.monotonic()
            if remaining <= 0:
                return None
            try:
                line = self.lines.get(timeout=remaining)
            except queue.Empty:
                return None
            if line is None:
                return None
            try:
                reply = json.loads(line)
            except ValueError:
                continue
            if isinstance(reply, dict) and reply.get("id") == self.next_id:
                if "error" in reply:
                    error = reply.get("error")
                    self.last_error = error if isinstance(error, dict) else {"message": str(error)}
                    return None
                return reply

    def close(self):
        child, self.child = self.child, None
        if child is None:
            return
        for name in ("stdin", "stdout"):
            try:
                getattr(child, name).close()
            except (AttributeError, OSError, ValueError):
                pass
        try:
            child.kill()
            child.wait(timeout=2)
        except (AttributeError, OSError, subprocess.SubprocessError):
            pass


def _rpc_reading(slug, spawn=None, timeout=RPC_TIMEOUT_SECONDS, resolve=None):
    """`R-OG-52.2`, `R-OG-52.3`: the windows an app server answers, no model call, no prompt.

    Codex: ``initialize`` then ``account/rateLimits/read``. Vibe: ``initialize``, an
    **ephemeral** ``session/start`` (the server asks for one; it is never persisted and
    runs no turn) with an explicit working folder so no scratch folder is made, then
    ``account/read``. The executable is resolved like every provider child (`R-A-62`).
    """

    command = PROVIDER_STATUS_COMMANDS[slug]
    executable = (resolve or spawnable_executable)(command[0])
    name = views_json.AGENT_NAME.get(slug, slug)
    if not executable:
        return {"windows": [], "notices": [], "reason": f"{command[0]} is not installed on this machine."}
    child = _RpcChild([executable] + list(command[1:]), spawn, timeout)

    def refused(step):
        """The reason one app-server call gave no answer: its own error, or silence."""

        error = child.last_error
        if error:
            code = error.get("code")
            message = str(error.get("message") or "")
            say = f"{name}'s app server refused the usage read at {step}"
            say += f" ({code})" if code else ""
            return {"windows": [], "notices": [],
                    "reason": (say + (": " + message if message else "") + ".")[:300]}
        return {"windows": [], "notices": [],
                "reason": f"{name}'s app server gave no answer to {step} in time."}

    try:
        if not child.alive:
            return {"windows": [], "notices": [],
                    "reason": f"{command[0]} could not be started on this machine."}
        client = VIBE_RPC_CLIENT if slug == "mistral" else RPC_CLIENT
        if child.call("initialize", {"clientInfo": client}) is None:
            return refused("initialize")
        child.notify("initialized", {})
        if slug == "openai":
            reply = child.call("account/rateLimits/read")
            return parse_codex(reply) if reply is not None else refused("account/rateLimits/read")
        started = child.call("session/start", {
            "kind": "ephemeral", "agentConfig": {"cwd": tempfile.gettempdir()},
        })
        try:
            session = started["result"]["state"]["session"]["id"]
        except (KeyError, TypeError):
            return refused("session/start")
        reply = child.call("account/read", {"sessionId": session})
        return parse_vibe(reply) if reply is not None else refused("account/read")
    finally:
        child.close()


def parse_version(text):
    """The first version number a `--version` answer states, or ``""`` (`R-OG-36.4`)."""

    for line in str(text or "").splitlines():
        match = STATUS_VERSION.search(line)
        if match:
            return match.group(1)[:32]
    return ""


def _windows_from_disk(payload):
    """The windows an on-disk data file states, in :data:`USAGE_WINDOWS` order.

    A percentage outside ``0..100`` is kept as the file wrote it, so the page can
    show the sentence without a gauge (`R-OG-36.2`).
    """

    windows = []
    if not isinstance(payload, dict):
        return windows
    for name in USAGE_WINDOWS:
        value = payload.get(name)
        if isinstance(value, dict):
            percent = value.get("percent")
            reset = value.get("reset") or ""
            refused = value.get("refused") or ""
        elif isinstance(value, int) and not isinstance(value, bool):
            percent, reset, refused = value, "", ""
        else:
            continue
        if percent is None and not refused:
            continue
        if percent is not None and (
            isinstance(percent, bool) or not isinstance(percent, int)
        ):
            continue
        windows.append({
            "name": name,
            "percent": percent,
            "reset": str(reset),
            "reset_at": "",
            "exhausted": percent is None,
            "refused": str(refused),
        })
    return windows


def disk_reading(slug, home=None):
    """Source 2: the data the provider's CLI keeps on this machine (`R-OG-17.1`).

    The path is one table (:data:`PROVIDER_DATA_FILES`) under the operator's home
    directory, read as JSON; an absent or unparsable file states no window. The
    home directory is the ``HOME`` :data:`LAUNCH_ENV_KEYS` already admits, so the
    closed set of environment names stays closed (`R-OG-9.1`).
    """

    if home is None:
        home = os.environ.get("HOME")
    if not home:
        return []
    path = Path(home) / PROVIDER_DATA_FILES[slug]
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return _windows_from_disk(payload)


def loopback_refusal(host):
    """The refusal sentence for an egress target, or ``None`` (`R-A-59`, `RS-259`)."""

    return None if host in LOOPBACK_NAMES else REFUSAL_EGRESS


#: The bounded wait of the Ollama card's own probe (`R-OG-35.1`), per request.
OLLAMA_PROBE_TIMEOUT_SECONDS = 2.0
#: The least gap between two probes of one endpoint (the reload throttle of
#: `probe_usage`, applied to the card): a load inside it answers from memory.
OLLAMA_PROBE_INTERVAL_SECONDS = 1.0
_PROBE_MEMORY = {}


def _size_text(value):
    """A model's size in bytes as the gigabytes the card shows, or ``None``."""

    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        return None
    return f"{value / 1_000_000_000:.1f} GB"


def _probe_models(reply):
    """The ``(name, size, quantization)`` rows of one ``/api/tags`` reply, as Ollama wrote them."""

    rows = []
    entries = reply.get("models") if isinstance(reply, dict) else None
    for entry in entries if isinstance(entries, list) else []:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str):
            continue
        details = entry.get("details") if isinstance(entry.get("details"), dict) else {}
        quantization = details.get("quantization_level")
        rows.append({
            "name": entry["name"],
            "size": _size_text(entry.get("size")),
            "quantization": quantization if isinstance(quantization, str) else None,
        })
        if "vision" in (entry.get("capabilities") or []):
            rows[-1]["vision"] = True
    return rows[:200]


def ollama_context(model, host=OLLAMA_HOST, port=OLLAMA_PORT):
    """The context length Ollama really serves ``model`` with, or ``None``.

    Only the loaded model says it, so it is loaded first (an empty generate), then read.
    """

    if loopback_json(port, "/api/generate", host=host, method="POST",
                     payload={"model": model, "stream": False},
                     timeout=MODEL_TIMEOUT_SECONDS["measure"]) is None:
        return None
    loaded = loopback_json(port, "/api/ps", host=host)
    for row in (loaded or {}).get("models") or []:
        if row.get("name") == model and isinstance(row.get("context_length"), int):
            return row["context_length"]
    return None


def ollama_probe(host=OLLAMA_HOST, port=OLLAMA_PORT, timeout=None, now=None, interval=None):
    """What the Ollama on loopback reports, or ``None`` when it does not answer (`R-OG-35.1`).

    Two bounded requests on loopback, `/api/version` and `/api/tags`, and no other
    address: the host is this module's constant, never a request's. An answer
    without a version string is no answer. A probe inside ``interval`` seconds of
    the last one for the same endpoint answers from memory, so a burst of loads
    does not become a burst of connections. The result is
    ``{"version": str, "models": [{"name", "size", "quantization"}]}``.
    """

    if loopback_refusal(host) is not None:
        return None
    wait = OLLAMA_PROBE_TIMEOUT_SECONDS if timeout is None else timeout
    gap = OLLAMA_PROBE_INTERVAL_SECONDS if interval is None else interval
    key = (host, port)
    clock = time.monotonic() if now is None else float(now)
    remembered = _PROBE_MEMORY.get(key)
    # An entry stamped later than this clock is not fresh: a caller's ``now`` may run behind.
    if remembered is not None and 0 <= clock - remembered[0] < gap:
        return remembered[1]
    version = loopback_json(port, "/api/version", host=host, timeout=wait)
    result = None
    if isinstance(version, dict) and isinstance(version.get("version"), str):
        tags = loopback_json(port, "/api/tags", host=host, timeout=wait)
        running = loopback_json(port, "/api/ps", host=host, timeout=wait)
        loaded = [
            {"name": row["name"], "context_length": row["context_length"]}
            for row in (running or {}).get("models") or []
            if isinstance(row, dict) and isinstance(row.get("name"), str)
            and isinstance(row.get("context_length"), int)] if isinstance(running, dict) else []
        result = {"version": version["version"][:64], "models": _probe_models(tags), "loaded": loaded}
    _PROBE_MEMORY[key] = (clock, result)
    return result


def loopback_json(port, path, host=OLLAMA_HOST, method="GET", payload=None,
                  timeout=SOCKET_TIMEOUT_SECONDS):
    """One loopback request, answered as parsed JSON, or ``None``.

    No proxy variable is consulted (`http.client` reads none), no redirect is
    followed (the status is compared, never chased), no TLS context is built, so
    no ``CERT_NONE`` exists to weaken, and the host comes from this module rather
    than from a request (`R-A-59`).
    """

    if loopback_refusal(host) is not None:
        return None
    body = None if payload is None else json.dumps(payload, ensure_ascii=True)
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    connection = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        if response.status != 200:
            return None
        raw = response.read(1_048_576)
    except (OSError, http.client.HTTPException):
        return None
    finally:
        connection.close()
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None


def interface_reading(slug, port, path="/usage", host=OLLAMA_HOST,
                      timeout=STATUS_TIMEOUT_SECONDS):
    """Source 3: the provider's documented interface, on loopback only (`RS-259`).

    Nothing reaches a non-loopback address: :func:`loopback_json` refuses it, and
    the reading states no window rather than pretending the source was tried.
    """

    payload = loopback_json(port, path, host=host, timeout=timeout)
    return _windows_from_disk(payload)


def _cli_child(slug, arguments, spawn=None, timeout=STATUS_TIMEOUT_SECONDS, resolve=None):
    """The text one bounded child of the provider's CLI prints, or ``None`` (`R-OG-17.3`).

    The child receives the minimal environment, no stdin and a bounded wait: a CLI
    that never answers is killed and the answer is ``None``, so a probe never holds
    the service. `R-A-62`/`F16`: the command is resolved to an absolute executable
    before the spawn, and an unresolvable command spawns nothing.
    """

    resolver = resolve or spawnable_executable
    executable = resolver(views_json.PROVIDER_EXECUTABLES[slug])
    if not executable:
        return None
    spawn = subprocess.Popen if spawn is None else spawn
    try:
        child = spawn(
            [executable] + list(arguments),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=client_environment(_environment()),
        )
    except OSError:
        return None
    try:
        output, _error = child.communicate(timeout=timeout)
    except (subprocess.TimeoutExpired, OSError):
        try:
            child.kill()
            child.communicate(timeout=timeout)
        except (OSError, subprocess.SubprocessError):
            pass
        return None
    if isinstance(output, bytes):
        output = output.decode("utf-8", "replace")
    return output or ""


def cli_reading(slug, spawn=None, timeout=STATUS_TIMEOUT_SECONDS, resolve=None, now=None):
    """Source 1: what the provider's own CLI reports, its windows and notices (`R-OG-17.1`).

    The status command is the one in :data:`PROVIDER_STATUS_COMMANDS`, read by the
    parser of :data:`PROVIDER_PARSERS`; a provider with no parser spawns nothing. A child
    that never answers, or a command that is not on this machine, states nothing. The
    ``vibe_cli`` form first probes :data:`PROVIDER_CLI_PROBES` with no stdin and falls
    back to the app server inside this source (`R-OG-52.3`, v2.9.9).
    """

    form = PROVIDER_PARSERS[slug]
    if form == UNREADABLE_FORM:
        return {"windows": [], "notices": []}
    if form == "vibe_cli":
        # `R-OG-52.3` (v2.9.9): the CLI's `/usage` is probed first, with no stdin, and the
        # app server's `account/read` answers inside this same source when the probe
        # printed no window, so the CLI stays first in the source order.
        probe = PROVIDER_CLI_PROBES.get(slug)
        output = None if probe is None else _cli_child(
            slug, probe[1:], spawn=spawn, timeout=timeout, resolve=resolve,
        )
        parsed = parse_vibe_usage(output or "")
        if parsed["windows"]:
            return parsed
        rpc = _rpc_reading(slug, spawn=spawn, resolve=resolve)
        if rpc["windows"]:
            return rpc
        merged = {"windows": [], "notices": rpc["notices"] or parsed["notices"]}
        for key in ("reason", "plan", "payg"):
            if rpc.get(key):
                merged[key] = rpc[key]
        return merged
    if form in ("codex", "vibe"):
        return _rpc_reading(slug, spawn=spawn, resolve=resolve)
    output = _cli_child(
        slug, PROVIDER_STATUS_COMMANDS[slug][1:], spawn=spawn, timeout=timeout,
        resolve=resolve,
    )
    if output is None:
        return {"windows": [], "notices": []}
    if form == "agy":
        return parse_agy(output)
    return parse_status(output, now=now)


def cli_version(slug, spawn=None, timeout=STATUS_TIMEOUT_SECONDS, resolve=None):
    """The version the provider's CLI reports with `--version`, or ``""`` (`R-OG-36.4`).

    The same bounded child as the status (`_cli_child`): a silent CLI states no
    version, and the card says `not reported`.
    """

    output = _cli_child(slug, ("--version",), spawn=spawn, timeout=timeout, resolve=resolve)
    return parse_version(output) if output else ""


def usage_reading(slug, spawn=None, home=None, interface=None,
                  timeout=STATUS_TIMEOUT_SECONDS, resolve=None, clock=None):
    """One reading for one provider, sources in the clause's own order (`R-OG-17.1`).

    The status command first, the data the CLI keeps here next, the documented
    interface last - and the interface is only reached when a caller names one on
    loopback, which the service never does (`RS-259`). A reading names the source
    that answered and the time it was read; with no value it names
    :data:`NO_SOURCE` and states why, so the card can say so and draw no gauge
    (`R-OG-17.3`).
    """

    import datetime

    when = None if clock is None else datetime.datetime.fromtimestamp(
        float(clock), datetime.timezone.utc
    )
    status = cli_reading(slug, spawn=spawn, timeout=timeout, resolve=resolve, now=when)
    version = cli_version(slug, spawn=spawn, timeout=timeout, resolve=resolve)
    account = {key: status.get(key, "") for key in ("plan", "payg")}
    sources = (
        (SOURCE_CLI, status["windows"]),
        (SOURCE_DISK, disk_reading(slug, home=home)),
        (
            SOURCE_INTERFACE,
            [] if interface is None else interface_reading(
                slug, interface[1], host=interface[0], timeout=timeout
            ),
        ),
    )
    for source, windows in sources:
        if windows:
            return {
                "version": READING_VERSION,
                "provider": slug,
                "source": source,
                "read_at": _utc_now(),
                "windows": windows,
                "notices": status["notices"] if source == SOURCE_CLI else [],
                "cli_version": version,
                "reason": "",
                **account,
            }
    return {
        "version": READING_VERSION,
        "provider": slug,
        "source": NO_SOURCE,
        "read_at": _utc_now(),
        "windows": [],
        "notices": status["notices"],
        "cli_version": version,
        # `R-OG-89.1`: the client's own reason when it gave one, never an empty usage.
        "reason": status.get("reason") or REFUSAL_NO_READING,
        **account,
    }


def reading_path(root, slug):
    """Where one provider's reading lives (`RD-273`)."""

    return Path(root) / USAGE_DIRECTORY / f"{slug}.json"


def write_json_owner_only(path, payload):
    """Write one JSON file atomically, owner-only (`RD-273`, `R-OG-12.3`)."""

    path = Path(path)
    path.parent.mkdir(mode=USAGE_DIRECTORY_MODE, parents=True, exist_ok=True)
    try:
        os.chmod(path.parent, USAGE_DIRECTORY_MODE)
    except OSError:
        pass
    temp = path.with_name(path.name + ".tmp")
    data = json.dumps(payload, ensure_ascii=True, sort_keys=True).encode("utf-8")
    handle = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, USAGE_MODE)
    try:
        os.write(handle, data)
        os.fsync(handle)
    finally:
        os.close(handle)
    os.replace(temp, path)
    try:
        os.chmod(path, USAGE_MODE)
    except OSError:
        pass
    return path


def stamp_path(root, slug):
    """Where one provider's last read is stamped (`S1-50`)."""

    return Path(root) / USAGE_DIRECTORY / f"{slug}.read.json"


def _stamp(root, slug, clock):
    """Record that one provider was read at ``clock``, and nothing else."""

    write_json_owner_only(
        stamp_path(root, slug),
        {"version": USAGE_STAMP_VERSION, "read_epoch": clock},
    )


def _last_read(root, slug):
    """The epoch of the last read of one provider, or ``None`` when never read.

    Absent, unparsable and other-version stamps are all "never read": a stamp
    this build did not write throttles nothing, so the read happens.
    """

    try:
        payload = json.loads(stamp_path(root, slug).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or payload.get("version") != USAGE_STAMP_VERSION:
        return None
    value = payload.get("read_epoch")
    return value if isinstance(value, (int, float)) else None


def probe_usage(root, request, spawn=None, home=None, interface=None,
                timeout=STATUS_TIMEOUT_SECONDS, now=None, resolve=None):
    """`usage`: read one provider's usage and persist it (`R-OG-17.1`, `S1-50`).

    Two admissions, one route. A **page load** reaches this without a
    confirmation and without a token: it may run the CLI status command and the
    data the CLI keeps here, once per provider per :data:`USAGE_INTERVAL_SECONDS`,
    and it never reaches the credentialed interface. A **confirmed click** runs
    the read the operator asked for, throttle or no throttle, and may name the
    interface. A read with no value is answered and its reading is **not**
    persisted - the card says the reason, and a sidecar that stated nothing would
    be a byte a later reader could mistake for a measurement - but its stamp is,
    so a failing CLI is not spawned on every load.
    """

    slug = request.get("provider")
    if slug not in PROVIDERS:
        return {"code": BAD_REQUEST, "reason": "Unknown provider."}
    confirmed = request.get("confirm") is True
    clock = time.time() if now is None else float(now)
    if not confirmed:
        last = _last_read(root, slug)
        # A load never starts a client that is being replaced (`R-OG-79`).
        if client_update_running(root) or (
                last is not None and clock - last < USAGE_INTERVAL_SECONDS):
            reading = _reading_payload(root, slug)
            if reading is not None:
                return {
                    "code": OK,
                    "provider": slug,
                    "reading": reading,
                    "spawned": False,
                }
            return {
                "code": NO_VALUE,
                "provider": slug,
                "reading": None,
                "spawned": False,
                "reason": REFUSAL_NO_READING,
            }
        interface = None
    reading = usage_reading(
        slug, spawn=spawn, home=home, interface=interface, timeout=timeout,
        resolve=resolve, clock=clock,
    )
    _stamp(root, slug, clock)
    # A reading is kept when it states anything: a window, a notice of the report or
    # the CLI's version. A reading with none of the three is not kept (`R-OG-17.3`).
    if reading["windows"] or reading["notices"] or reading["cli_version"]:
        write_json_owner_only(reading_path(root, slug), reading)
    if reading["windows"]:
        return {"code": OK, "provider": slug, "reading": reading, "spawned": True}
    return {
        "code": NO_VALUE,
        "provider": slug,
        "reading": reading,
        "spawned": True,
        "reason": reading["reason"],
    }


def _reading_payload(root, slug):
    """One stored reading of this build, or ``None`` (`RD-273`)."""

    try:
        payload = json.loads(reading_path(root, slug).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or payload.get("version") != READING_VERSION:
        return None
    return payload if isinstance(payload.get("windows"), list) else None


#: The four events the Alerts card switches (`R-OG-93.1`, v2.9.9): a run waits for an
#: answer, a step failed, a run completed, a run needs inspection.
ALERT_EVENTS = ("question", "step_failed", "run_completed", "needs_inspection")
#: The two channels each event switches: a screen banner or a sound cue (`R-OG-93`).
ALERT_CHANNELS = ("screen", "sound")
#: The one sidecar the alert preferences live in, under the console root (`R-OG-93.2`).
ALERTS_FILE_NAME = "alerts.json"
ALERTS_VERSION = 1


def alerts_path(root):
    """Where the alert preferences live (`R-OG-93.2`)."""

    return Path(root) / ALERTS_FILE_NAME


def default_alerts():
    """Every event on for both channels when no sidecar was written yet (`R-OG-93.1`)."""

    return {
        "version": ALERTS_VERSION,
        "events": {event: {"screen": True, "sound": True} for event in ALERT_EVENTS},
    }


def read_alerts(root):
    """The stored alert preferences, or the defaults; never a crash on a torn file."""

    try:
        payload = json.loads(alerts_path(root).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default_alerts()
    if not isinstance(payload, dict) or payload.get("version") != ALERTS_VERSION:
        return default_alerts()
    events = payload.get("events")
    if not isinstance(events, dict):
        return default_alerts()
    prefs = default_alerts()
    for event in ALERT_EVENTS:
        entry = events.get(event)
        if not isinstance(entry, dict):
            continue
        for channel in ALERT_CHANNELS:
            if isinstance(entry.get(channel), bool):
                prefs["events"][event][channel] = entry[channel]
    return prefs


def alerts_action(root, request):
    """One alert toggle, persisted to the owner-only sidecar (`R-OG-93.2`, v2.9.9).

    The served tier asks with ``event``, ``channel`` and ``on``; anything outside the
    closed sets is a bad request and changes nothing. The sidecar is the whole of the
    preference state, written atomically owner-only, and read back read-only by the
    pages.
    """

    event = request.get("event")
    channel = request.get("channel")
    on = request.get("on")
    if event not in ALERT_EVENTS or channel not in ALERT_CHANNELS or not isinstance(on, bool):
        return {"code": BAD_REQUEST, "reason": "Unknown alert preference."}
    prefs = read_alerts(root)
    prefs["events"][event][channel] = on
    write_json_owner_only(alerts_path(root), prefs)
    return {"code": OK, "action": "alerts", "event": event, "channel": channel,
            "on": on, "prefs": prefs}


class ModelFile(NamedTuple):
    """One agent's model file read: its names, or ``failure`` naming the file and the reason."""

    models: list
    recommended: list
    source: str
    failure: str


def read_model_file(kind, home=None):
    """The models named by ``kind``'s own file (`R-OG-78.1` to `R-OG-78.3`), read, never executed.

    Only names of the syntax an operator may type are kept (`R-OG-67.5`), each once. The source
    carries the date the client stored its list, when the file says one. No other field of the
    file is returned, so no identity or account value leaves this function.
    """

    relative = AGENT_MODEL_FILES[kind]
    label = "~/" + "/".join(relative)

    def failed(reason):
        return ModelFile([], [], label, f"{label} {reason}.")

    path = (Path(home) if home else Path.home()).joinpath(*relative)
    try:
        if not stat.S_ISREG(os.stat(path).st_mode):
            return failed("is not a file")
        with path.open("rb") as handle:
            data = handle.read(MODEL_FILE_LIMIT + 1)
    except FileNotFoundError:
        return failed("was not found")
    except OSError:
        return failed("could not be read")
    if len(data) > MODEL_FILE_LIMIT:
        return failed("is too large and was not read")
    try:
        payload = json.loads(data.decode("utf-8"))
        names, recommended, dated = _MODEL_FILE_READERS.get(kind, _named_models)(payload)
    except (ValueError, TypeError, KeyError, AttributeError, OSError, OverflowError,
            RecursionError):
        return failed("is not a readable model list")
    names = list(dict.fromkeys(name for name in names if _model_name(name)))
    if not names:
        return failed("names no model")
    source = f"{label} (dated {dated})" if dated else label
    return ModelFile(names, [name for name in names if name in recommended], source, "")


def _model_name(value):
    try:
        return isinstance(value, str) and validate_choice(value) is not None
    except WorkflowError:
        return False


def _vibe_models(payload):
    """The newest entry of vibe's cache, by id: the aliases are never offered (`R-OG-78.3`)."""

    entry = max(
        (item for item in payload.values() if isinstance(item, dict)),
        key=lambda item: item.get("stored_at_timestamp") or 0,
    )
    models = [model for model in entry["payload"]["models"] if isinstance(model, dict)]
    recommended = [model.get("id") for model in models if model.get("recommended") is True]
    stamp = entry.get("stored_at_timestamp")
    dated = (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(stamp))
             if isinstance(stamp, (int, float)) else "")
    return [model.get("id") for model in models], recommended, dated


def _codex_models(payload):
    models = [model.get("slug") for model in payload["models"]
              if isinstance(model, dict) and model.get("visibility") == "list"]
    fetched = payload.get("fetched_at")
    matched = isinstance(fetched, str) and re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", fetched)
    return models, [], matched.group(0) + "Z" if matched else ""


def _named_models(payload):
    """The entries of every ``models`` list of a settings file (qwen, kimi)."""

    found = []

    def walk(node):
        if isinstance(node, dict):
            models = node.get("models")
            if isinstance(models, list):
                for entry in models:
                    found.append(entry.get("id") if isinstance(entry, dict) else entry)
            node = list(node.values())
        if isinstance(node, list):
            for value in node:
                walk(value)

    walk(payload)
    return found, [], ""


_MODEL_FILE_READERS = {"vibe": _vibe_models, "codex": _codex_models}


#: `R-A-62`: the listing child is resolved to an absolute executable before it is
#: spawned. A bare name is whatever `PATH` happens to say when the service runs,
#: and the service is not the operator's interactive shell.
REFUSAL_NO_EXECUTABLE = (
    "The agent's listing command is not an absolute executable on this machine."
)
#: A child that failed says so, and its output is never read as a catalogue.
REFUSAL_LISTING_FAILED = (
    "The agent's listing command exited with status {status}; its output is not a "
    "catalogue, so the last reading stands."
)
#: `F14`: the readings of one listing attempt, so a read that failed is never
#: mistaken for "this agent has no listing command" - the confusion that let a
#: failed read overwrite a measured catalogue. `F23`: a child that **never
#: answered** and an answer naming **no model** are two of them, because one
#: sentence for both told the operator the agent had answered when it had not.
LISTING_NO_COMMAND = "no listing command"
LISTING_UNRESOLVED = "no executable"
LISTING_FAILED = "read failed"
LISTING_TIMEOUT = "never answered"
LISTING_EMPTY = "answered no model"
LISTING_STATUS = "exited with a status"
LISTING_ANSWERED = "answered"
#: `R-A-62`: a read that answered no list names why, in the last catalog's own
#: `reason`, and the measurement it did not replace keeps its reading time.
REFUSAL_LISTING_UNRESOLVED = (
    "The agent's listing command is not a spawnable executable on this machine, so "
    "no catalogue was read and the last reading stands."
)
REFUSAL_LISTING_NOT_STARTED = (
    "The agent's listing command could not be started on this machine, so no "
    "catalogue was written and the last reading stands."
)
REFUSAL_LISTING_TIMEOUT = (
    "The agent's listing command did not answer within the clause's timeout, so no "
    "catalogue was written and the last reading stands."
)
REFUSAL_LISTING_EMPTY = (
    "The agent's listing command answered no model, so no catalogue was written and "
    "the last reading stands."
)


def executable_path(name, environ=None, home=None):
    """The absolute path of ``name`` in the service's own search path, or ``""``.

    `R-A-62`: `PATH` of this process **and** the user's standard install
    directories, because the service never sees a shell profile's additions. One
    `stat` per candidate: nothing is executed and nothing leaves the machine.
    """

    text = "" if name is None else str(name)
    if not text or os.sep in text or (os.altsep and os.altsep in text):
        return ""
    environ = os.environ if environ is None else environ
    base = Path(home) if home else Path.home()
    # A-1 (`RS-446`): a relative `PATH` entry would resolve against the service's
    # own working directory, which is the operator's checkout, so only absolute
    # entries are searched.
    directories = [
        entry for entry in environ.get("PATH", "").split(os.pathsep)
        if entry and os.path.isabs(entry)
    ]
    directories += [str(base / ".local" / "bin"), "/usr/local/bin", "/opt/homebrew/bin"]
    suffixes = ("", ".exe") if os.name == "nt" else ("",)
    for directory in directories:
        for suffix in suffixes:
            candidate = Path(directory) / f"{text}{suffix}"
            try:
                if candidate.is_file():
                    return str(candidate)
            except OSError:
                continue
    return ""


def _spawnable(path):
    """Whether ``path`` is a regular file no group or other user may write.

    The permission limb is POSIX's: `nt` reports one mode for every file whatever
    its ACL says, so there it would refuse every executable and prove nothing
    (`BLK-POSIX-MODE`, `RS-400`).
    """

    try:
        info = os.stat(path)
    except OSError:
        return False
    if not stat.S_ISREG(info.st_mode):
        return False
    if os.name == "nt":
        return True
    return not info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)


def spawnable_executable(name, environ=None, home=None):
    """The absolute executable of ``name`` on this machine, or ``""`` (`R-A-62`).

    The one resolver every child of this tier goes through: the listing child
    (`R-A-62`), the usage probe (`R-OG-17.1`) and a provider's "Test"
    (`R-OG-12.6`). A bare name is whatever `PATH` says *when the service runs*, and
    the service is not the operator's shell: a `claude` sitting in the working
    directory - the operator's checkout - would be executed on every `/providers`
    load (`F16`). So the name is resolved to an absolute regular file no group or
    other user may write, and an unresolvable name is refused before any child.
    """

    path = executable_path(name, environ=environ, home=home)
    return path if path and _spawnable(path) else ""


def listing_reading(kind, spawn=None, timeout=CATALOGUE_TIMEOUT_SECONDS, resolve=None,
                    environ=None, home=None):
    """``(models, exit_status, outcome)`` of one agent's listing command (`R-A-62`).

    Only a kind in :data:`AGENT_MODEL_COMMANDS` is spawned: the others take no such
    subcommand on this host, so running one would be a child that answers an error
    (`S1-53`). ``models`` is ``None`` unless a child answered with a list, and
    ``exit_status`` is that child's own status - ``None`` when no child ran.

    The **outcome** is what tells the three readings apart, because "no listing
    command" and "a read that failed" both answer no list and only one of them may
    replace a measurement (`F14`): :data:`LISTING_NO_COMMAND` when the kind has no
    command at all, :data:`LISTING_UNRESOLVED` when its executable is not on this
    machine, :data:`LISTING_FAILED` when the child could not be started,
    :data:`LISTING_TIMEOUT` when it never answered, :data:`LISTING_EMPTY` when it
    answered nothing this build may read, :data:`LISTING_STATUS` when it exited
    non-zero, and :data:`LISTING_ANSWERED` when it printed a report.

    `F23`: the two readings of a list-less child - one that never answered and one
    that answered with no model - are distinct here and carry distinct sentences
    below, because a timeout is not an answer.
    """

    if kind == "claude":
        return _claude_listing_reading(
            spawn=spawn, timeout=timeout, resolve=resolve, environ=environ, home=home,
        )
    if kind == "ollama":
        # The installed models, as Ollama on loopback lists them.
        probe = ollama_probe(interval=0)
        if probe is None:
            return None, None, LISTING_FAILED
        names = [row["name"] for row in probe["models"]]
        return (names, 0, LISTING_ANSWERED) if names else (None, None, LISTING_EMPTY)
    if kind == "agy":
        return _agy_listing_reading(
            spawn=spawn, timeout=timeout, resolve=resolve, environ=environ, home=home,
        )
    argv = AGENT_MODEL_COMMANDS.get(kind)
    if argv is None:
        return None, None, LISTING_NO_COMMAND
    resolver = resolve or (lambda name: executable_path(name, environ=environ, home=home))
    executable = resolver(argv[0])
    if not executable:
        return None, None, LISTING_UNRESOLVED
    if not _spawnable(executable):
        return None, None, LISTING_UNRESOLVED
    spawn = subprocess.Popen if spawn is None else spawn
    try:
        child = spawn(
            [executable] + list(argv[1:]),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=client_environment(_environment()),
        )
    except OSError:
        return None, None, LISTING_FAILED
    try:
        output, _error = child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            child.kill()
            child.communicate(timeout=timeout)
        except (OSError, subprocess.SubprocessError):
            pass
        return None, None, LISTING_TIMEOUT
    except OSError:
        return None, None, LISTING_FAILED
    status = getattr(child, "returncode", None)
    if isinstance(output, bytes):
        output = output.decode("utf-8", "replace")
    if status is not None and status != 0:
        return None, status, LISTING_STATUS
    models = [line.strip() for line in (output or "").splitlines() if line.strip()]
    if not models:
        return None, status, LISTING_EMPTY
    return models, status, LISTING_ANSWERED


#: The one control line the Claude Code CLI answers its catalogue to (`R-OG-32.3`):
#: no stdin-free listing exists on the installed version, so this child gets exactly
#: this line and then EOF - the one written line `R-A-62` allows (`S1-57`).
CLAUDE_CATALOGUE_REQUEST = (
    b'{"type":"control_request","request_id":"r1","request":{"subtype":"initialize"}}\n'
)
CLAUDE_CATALOGUE_ARGV = (
    "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
)


def _claude_models_of(output):
    """The model names of one control reply, projected by allowlist, or ``[]``.

    Only ``response.response.models[].value`` is read: the reply also carries the
    account, the organisation and the commands, and none of that is kept.
    """

    for line in (output or "").splitlines():
        try:
            message = json.loads(line)
        except ValueError:
            continue
        if not isinstance(message, dict) or message.get("type") != "control_response":
            continue
        outer = message.get("response")
        inner = outer.get("response") if isinstance(outer, dict) else None
        listed = inner.get("models") if isinstance(inner, dict) else None
        if not isinstance(listed, list):
            return []
        names = []
        for entry in listed:
            value = entry.get("value") if isinstance(entry, dict) else None
            if isinstance(value, str) and value.strip() and value not in names:
                names.append(value.strip())
        return names
    return []


#: `R-OG-61.2`: the models of `agy` are the ones its own session lists. The child gets the two
#: requests of the handshake and then EOF - `initialize`, `session/new` - and never a prompt.
def _agy_models_of(result):
    """The model ids of the `session/new` result, projected by allowlist, or ``[]``.

    Only ``models.availableModels[].modelId`` is read: the result also carries the account
    tier and the session id, and none of that is kept.
    """

    listed = (result.get("models") or {}).get("availableModels") if isinstance(result, dict) else None
    if not isinstance(listed, list):
        return []
    names = []
    for entry in listed:
        value = entry.get("modelId") if isinstance(entry, dict) else None
        if isinstance(value, str) and value.strip() and value not in names:
            names.append(value.strip())
    return names


def _agy_listing_reading(spawn=None, timeout=CATALOGUE_TIMEOUT_SECONDS, resolve=None,
                         environ=None, home=None, command=None):
    """``(models, exit_status, outcome)`` of the `agy` catalogue (`R-OG-61.2`).

    The handshake of `agy acp` and nothing more: `initialize`, then, once it has answered,
    `session/new`. A prompt is never sent. The two are sequential because the server answers
    `session/new` with `Authentication required` when it arrives before `initialize` is done.
    ``command`` is the test seam for a stub server.
    """

    from .acp import AcpClient, AcpTransport

    if command is None:
        resolver = resolve or (lambda name: executable_path(name, environ=environ, home=home))
        executable = resolver("agy")
        if not executable or not _spawnable(executable):
            return None, None, LISTING_UNRESOLVED
        command = [executable, "acp"]
    scratch = tempfile.gettempdir()
    try:
        with AcpTransport(scratch, command, server_name="agy acp", env=_environment()) as transport:
            client = AcpClient(transport)
            client.request("initialize", {
                "protocolVersion": 1,
                "clientInfo": {"name": "acp_orchestrator", "version": "1.0.0"},
            }, timeout=timeout)
            result = client.request("session/new", {"cwd": scratch, "mcpServers": []}, timeout=timeout)
    except OSError:
        return None, None, LISTING_FAILED
    except WorkflowError as exc:
        return None, None, LISTING_TIMEOUT if str(exc).startswith("Timed out") else LISTING_FAILED
    models = _agy_models_of(result)
    if not models:
        return None, None, LISTING_EMPTY
    return models, 0, LISTING_ANSWERED


def _claude_listing_reading(spawn=None, timeout=CATALOGUE_TIMEOUT_SECONDS, resolve=None,
                            environ=None, home=None):
    """``(models, exit_status, outcome)`` of the Claude Code catalogue (`R-OG-32.3`)."""

    resolver = resolve or (lambda name: executable_path(name, environ=environ, home=home))
    executable = resolver("claude")
    if not executable or not _spawnable(executable):
        return None, None, LISTING_UNRESOLVED
    spawn = subprocess.Popen if spawn is None else spawn
    try:
        child = spawn(
            [executable, *CLAUDE_CATALOGUE_ARGV],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=client_environment(_environment()),
        )
    except OSError:
        return None, None, LISTING_FAILED
    try:
        output, _error = child.communicate(input=CLAUDE_CATALOGUE_REQUEST, timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            child.kill()
            child.communicate(timeout=timeout)
        except (OSError, subprocess.SubprocessError):
            pass
        return None, None, LISTING_TIMEOUT
    except OSError:
        return None, None, LISTING_FAILED
    status = getattr(child, "returncode", None)
    if isinstance(output, bytes):
        output = output.decode("utf-8", "replace")
    if status is not None and status != 0:
        return None, status, LISTING_STATUS
    models = _claude_models_of(output)
    if not models:
        return None, status, LISTING_EMPTY
    return models, status, LISTING_ANSWERED


def listing_models(kind, spawn=None, timeout=CATALOGUE_TIMEOUT_SECONDS, resolve=None):
    """The models one agent's listing command reports, or ``None`` (`S1-53`)."""

    models, _status, _outcome = listing_reading(
        kind, spawn=spawn, timeout=timeout, resolve=resolve
    )
    return models


def agent_catalogue(root, kind, refresh=False, spawn=None, home=None, now=None,
                    resolve=None):
    """One agent's catalogue: measured by the service, never by a render.

    A load reads the stored catalogue and, absent one, measures it. A kind of
    :data:`AGENT_MODEL_FILES` is read from its file, with no child and no egress;
    the others run their listing command, and a kind with neither states the reason.

    `R-A-62`: the child's exit status is recorded beside the reading time, and a
    child that failed writes no model list - the previous catalogue stands and the
    reason names the status, so a probe that errored cannot erase a measurement.

    `F14`: "a read that failed writes no partial catalogue" holds for the **whole**
    class, so the outcome of the attempt decides, not the mere absence of a list. A
    non-zero status, a child that never answered, an unresolvable executable, an
    unreadable file and an answer with no model in it all keep the stored measurement
    (with its reading time) and record why.
    """

    previous = read_catalogue(root, kind)
    if not refresh and previous is not None:
        return previous
    status, recommended = None, []
    if kind in AGENT_MODEL_FILES:
        reading = read_model_file(kind, home=home)
        if reading.failure:
            return _kept_catalogue(root, kind, previous, status, reading.failure)
        models, recommended, source = reading.models, reading.recommended, reading.source
    else:
        models, status, outcome = listing_reading(kind, spawn=spawn, resolve=resolve)
        if outcome != LISTING_ANSWERED:
            # `F23`: one sentence per outcome. Only an answer naming no model says the
            # agent answered nothing; a child that never answered says that instead.
            reason = {
                LISTING_STATUS: REFUSAL_LISTING_FAILED.format(status=status),
                LISTING_UNRESOLVED: REFUSAL_LISTING_UNRESOLVED,
                LISTING_FAILED: REFUSAL_LISTING_NOT_STARTED,
                LISTING_TIMEOUT: REFUSAL_LISTING_TIMEOUT,
                LISTING_EMPTY: REFUSAL_LISTING_EMPTY,
                LISTING_NO_COMMAND: REFUSAL_NO_CATALOGUE,
            }[outcome]
            return _kept_catalogue(root, kind, previous, status, reason)
        source = CATALOGUE_SOURCE_LISTING
        # `R-OG-67.5`: a catalogue read can never introduce a name a hand-typed choice
        # could not.
        models = [model for model in models if CHOICE_PATTERN.match(str(model))]
        if not models:
            return _kept_catalogue(root, kind, previous, status, REFUSAL_LISTING_EMPTY)
    payload = {
        "version": CATALOGUE_VERSION,
        "kind": kind,
        "read_at": _utc_now() if now is None else str(now),
        "source": source,
        "models": models,
        "recommended": recommended,
        "exit_status": status,
        "reason": "",
    }
    write_json_owner_only(catalogue_path(root, kind), payload)
    return payload


def _kept_catalogue(root, kind, previous, status, reason):
    """The catalogue a failed read leaves behind, with the reason it names.

    A measured catalogue is **returned unchanged but for the reason and the exit
    status**: its models stay, its reading time stays, and no byte is written, so a
    failed read cannot move a figure a card renders (`F14`). With nothing stored,
    the answer is this build's own empty shape - never a written sidecar - so the
    next load measures again instead of reading a failure as a measurement.
    """

    if previous is not None:
        return dict(previous, exit_status=status, reason=reason)
    return {
        "version": CATALOGUE_VERSION,
        "kind": kind,
        "read_at": "",
        "source": NO_CATALOGUE,
        "models": [],
        "exit_status": status,
        "reason": reason,
    }


def catalogue_action(root, request, spawn=None, resolve=None):
    """`catalogue`: measure one agent's models (`R-OG-20.5`'s Refresh).

    A read of the agent's own catalogue, and the one place that may run its
    listing command. It writes the catalogue sidecar and nothing else: no run, no
    audit row, no provider file. `R-A-62`: the kind is checked against the closed
    set of agents this console drives, so a path segment cannot become a file name
    outside `<root>/catalogue/`.
    """

    kind = request.get("kind")
    if not isinstance(kind, str) or kind not in CATALOGUE_KINDS:
        return {"code": BAD_REQUEST, "reason": REFUSAL_UNKNOWN_AGENT}
    with _REFRESH_LOCKS[kind]:
        payload = agent_catalogue(root, kind, refresh=True, spawn=spawn, resolve=resolve)
    return {"code": OK, "kind": kind, "catalogue": payload}


def choice_path(root, slug):
    """One provider card's mode sidecar (`R-OG-22.1`, `views_json`'s layout)."""

    return views_json.choice_path(root, slug)


def selection_path(root):
    """The console's selected provider (`R-OG-22.1`, `views_json`'s layout)."""

    return views_json.selection_path(root)


def _audit_choice(root, action, outcome=None):
    """One `audit` row for one operator choice or action, in its own transaction."""

    store = Store(Path(root))
    try:
        with store.write():
            store.audit(action=action, outcome=outcome or OK, actor="web")
    finally:
        store.close()


def provider_choice(root, request):
    """`use` and `mode`: the two card choices of `R-OG-22.1`, stored here only.

    The selection and a card's authentication mode change nothing outside this
    console: they are console-owned sidecars under the state root, written
    owner-only (`R-OG-12.3`), each with exactly one `audit` row. A mode a card
    cannot have - an API key for a subscription-only CLI - is refused with its
    sentence instead of stored and ignored (`R-OG-12.2`).
    """

    slug = request.get("provider")
    if slug not in PROVIDERS:
        return {"code": BAD_REQUEST, "reason": "Unknown provider."}
    verb = request.get("verb")
    if verb == "use":
        write_json_owner_only(selection_path(root), {
            "version": views_json.PROVIDER_CHOICE_VERSION,
            "provider": slug,
            "selected_at": _utc_now(),
        })
        _audit_choice(root, "provider:use")
        return {"code": OK, "provider": slug, "selected": slug}
    mode = request.get("mode")
    if mode not in PROVIDER_MODES:
        return {"code": BAD_REQUEST, "reason": REFUSAL_NO_MODE}
    if mode == "api_key" and slug in SUBSCRIPTION_ONLY:
        return {"code": DECLINED, "reason": REFUSAL_SUBSCRIPTION_ONLY}
    write_json_owner_only(choice_path(root, slug), {
        "version": views_json.PROVIDER_CHOICE_VERSION,
        "provider": slug,
        "mode": mode,
        "set_at": _utc_now(),
    })
    _audit_choice(root, "provider:mode")
    return {"code": OK, "provider": slug, "mode": mode}


def provider_action(root, request, spawn=None, resolve=None, home=None):
    """"Test": the models the provider's client names, read and stored (`R-OG-12.6`, `R-OG-78`).

    A CLI that cannot be run answers :data:`NO_VALUE` with one sentence; the card
    renders its state and one sanitized `Error: ` line rather than a count it did
    not measure. `R-A-62`/`F16`: the command is resolved to an absolute executable
    first, so "cannot be run" covers "the name is not on this machine" as well as
    "the child refused", and no bare name reaches a spawn.
    """

    slug = request.get("provider")
    if slug not in PROVIDERS:
        return {"code": BAD_REQUEST, "reason": "Unknown provider."}
    verb = request.get("verb")
    if verb in PROVIDER_CHOICE_VERBS:
        return provider_choice(root, request)
    if verb not in ("test", "update"):
        return {"code": BAD_REQUEST, "reason": "Unknown provider action."}
    resolver = resolve or spawnable_executable
    if not resolver(views_json.PROVIDER_EXECUTABLES[slug]):
        missing = REFUSAL_NOT_INSTALLED if slug in ("qwen", "kimi") else REFUSAL_NO_PROVIDER_CLI
        return {"code": NO_VALUE, "reason": missing}
    if verb == "update":
        return start_client_update(root, slug, resolve=resolve, home=home)
    reply = test_models(root, slug, spawn=spawn, resolve=resolve, home=home)
    # `R-OG-96.3`: a test reads the usage again too, with its own age.
    probe_usage(root, {"provider": slug, "confirm": True}, spawn=spawn, home=home, resolve=resolve)
    return reply


#: `R-OG-79.1`: each client's own update command, by provider. The executable is resolved on
#: this machine and nothing comes from a request. opencode, qwen and kimi have none: no
#: update command of theirs is verified.
CLIENT_UPDATE_ARGUMENTS = {"anthropic": ("update",), "google": ("update",), "openai": ("update",)}
#: `vibe update` prompts and has no yes flag; accepting it runs this `uv` command.
VIBE_UPDATE_ARGUMENTS = ("tool", "upgrade", "mistral-vibe")
#: Where `uv tool install` puts vibe on a POSIX host, under the home directory.
VIBE_TOOL_DIRECTORY = (".local", "share", "uv", "tools", "mistral-vibe")
NOTE_VIBE_BY_HAND = "To update this client, run `vibe update` in a terminal."
NOTE_NO_UPDATE = "This client has no update command."
UPDATE_TIMEOUT_SECONDS = 600
UPDATE_MESSAGE_LIMIT = 200
UPDATE_DIRECTORY = "update"
UPDATE_THREAD_NAME = "client-update"
RESULT_UPDATE_TIMEOUT = "The update did not finish within 600 seconds and may be incomplete."
_TERMINAL_CODES = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
#: ``user:password@`` in a URL, or before a host named with no scheme. What follows ``@`` is kept
#: only when it reads as a package version (one to three numbers). A password may hold an ``@``.
_URL_CREDENTIALS = re.compile(
    r"(?<=://)[^/\s]+@"
    r"|[^\s/@:'\"=]+:[^\s/]+@(?!v?\d+(?:\.\d+){0,2}(?!\.?[\w-]|:\d))(?=[\w\[])")


class ClientUpdate(NamedTuple):
    """What "Update and test" would run for one provider: nothing when ``argv`` is empty."""

    client: str
    path: str
    argv: tuple
    note: str


def client_update(slug, resolve=None, home=None):
    """The update one provider's card offers (`R-OG-79.1`); nothing is started.

    ``path`` is ``""`` when the client is not on this machine.
    """

    resolver = resolve or spawnable_executable
    client = views_json.PROVIDER_EXECUTABLES[slug]
    path = resolver(client)
    if not path:
        return ClientUpdate(client, "", (), "")
    if slug == "mistral":
        uv = resolver("uv")
        tool = Path(home or Path.home()).joinpath(*VIBE_TOOL_DIRECTORY)
        if os.name != "nt" and uv and tool.resolve() in Path(path).resolve().parents:
            return ClientUpdate(client, path, (uv, *VIBE_UPDATE_ARGUMENTS), "")
        return ClientUpdate(client, path, (), NOTE_VIBE_BY_HAND)
    arguments = CLIENT_UPDATE_ARGUMENTS.get(slug)
    if arguments:
        return ClientUpdate(client, path, (path, *arguments), "")
    return ClientUpdate(client, path, (), NOTE_NO_UPDATE)


def update_path(root, slug):
    """Where the last update of one provider's client is recorded."""

    return Path(root) / UPDATE_DIRECTORY / f"{slug}.json"


def read_update(root, slug):
    """The record ``{"state", "result", "at"}`` of one client's last update, or ``None``."""

    try:
        payload = json.loads(update_path(root, slug).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or payload.get("state") not in ("running", "done"):
        return None
    return payload


def _write_update(root, slug, state, result):
    write_json_owner_only(update_path(root, slug),
                          {"state": state, "result": result, "at": _utc_now()})


def close_interrupted_updates(root):
    """An update left ``running`` by a service that stopped did not finish."""

    if client_update_running(root):
        return
    for slug in PROVIDERS:
        record = read_update(root, slug)
        if record and record["state"] == "running":
            _write_update(root, slug, "done",
                          "Update failed: The console stopped before the update ended.")


def update_message(output):
    """One masked, bounded line of the client's output (`R-OG-79.7`), or ``""``."""

    lines = [line.strip() for line in _TERMINAL_CODES.sub("", output).splitlines()]
    last = next((line for line in reversed(lines) if line), "")
    masked = _URL_CREDENTIALS.sub("***@", views_json.mask(last))
    return textsafe.printable(masked)[:UPDATE_MESSAGE_LIMIT]


def update_result(status, output, before, after):
    """The sentence an update ends with (`R-OG-79.5`, `79.7`)."""

    if status is None:
        return RESULT_UPDATE_TIMEOUT
    if status != 0:
        return f"Update failed: {update_message(output) or f'the client exited with status {status}.'}"
    if before and not after:
        return "Update failed: the version could not be read after the update."
    if after != before:
        return f"Updated: {before or 'not reported'} to {after}."
    return f"Nothing to update: {after or 'not reported'}."


def start_client_update(root, slug, resolve=None, home=None, timeout=UPDATE_TIMEOUT_SECONDS):
    """Reserve the console for one update and run it on its own thread (`R-OG-79.3`, `79.4`).

    Answers at once. The reservation and the check for active work are one step: the update
    lock is taken first and the run and consultation locks are read under it. The thread then
    reads the models and the usage again, writes one audit row and releases the reservation.
    """

    update = client_update(slug, resolve=resolve, home=home)
    if not update.argv:
        return {"code": DECLINED, "reason": update.note or REFUSAL_NO_PROVIDER_CLI}
    release = reserve_client_update(root)
    if release is None:
        return {"code": DECLINED, "reason": REFUSAL_UPDATE_ACTIVE}
    started = False
    try:
        if work_is_active(root):
            return {"code": DECLINED, "reason": REFUSAL_UPDATE_ACTIVE}
        _write_update(root, slug, "running", f"Updating with `{' '.join(update.argv)}`.")
        threading.Thread(target=_update_client, name=UPDATE_THREAD_NAME, daemon=True,
                         args=(root, slug, update, release, resolve, home, timeout)).start()
        started = True
    finally:
        if not started:
            release()
    return {"code": OK, "provider": slug}


def _update_client(root, slug, update, release, resolve, home, timeout):
    result, outcome = "Update failed: the console could not finish the action.", INTERNAL
    try:
        directory = str(home or Path.home())
        before = cli_version(slug, resolve=resolve)
        try:
            status, output = run_bounded(
                update.argv, env=updater_environment(home=directory), cwd=directory,
                timeout=timeout)
        except OSError:
            result = "Update failed: the updater could not be started."
        else:
            after = cli_version(slug, resolve=resolve) if status == 0 else before
            result = update_result(status, output, before, after)
            outcome = OK if status == 0 else NO_VALUE
        # `R-OG-79.7`: the models and the usage are read again, with the new version.
        test_models(root, slug, resolve=resolve, home=home)
        probe_usage(root, {"provider": slug, "confirm": True}, home=home, resolve=resolve)
    finally:
        try:
            _write_update(root, slug, "done", result)
            _audit_choice(root, "provider:update", outcome)
        finally:
            release()


def test_models(root, slug, spawn=None, resolve=None, home=None):
    """Read one provider's models and store them as its agent's catalogue (`R-OG-78.1`, `78.4`).

    A failed read is not a success: it names the source and the reason, and answers the
    list that stays stored, with its date.
    """

    kind = PROVIDER_CATALOGUE_KINDS[slug]
    with _REFRESH_LOCKS[kind]:
        payload = agent_catalogue(root, kind, refresh=True, spawn=spawn, resolve=resolve,
                                  home=home)
    reply = {
        "provider": slug,
        "models": [views_json.mask(str(model)) for model in payload["models"]],
        "recommended": [views_json.mask(str(model)) for model in payload.get("recommended") or []],
        "source": views_json.mask(str(payload["source"])),
        "read_at": views_json.mask(str(payload["read_at"])),
    }
    reason = payload["reason"]
    if not reason:
        return {"code": OK, "count": len(payload["models"]), **reply}
    if slug in ("qwen", "kimi") and not payload["models"]:
        reason = REFUSAL_NO_MODEL_SOURCE
    elif kind in LISTING_SOURCE_NAMES:
        reason = f"{LISTING_SOURCE_NAMES[kind]}: {reason}"
    return {"code": NO_VALUE, "reason": views_json.mask(reason), **reply}


def measurements_path(root):
    """Where the local model's measured state lives (`RD-273`'s reading sidecar)."""

    return Path(root) / OLLAMA_MEASUREMENTS / "models.json"


def read_measurements(root):
    """The measured models under ``root``, or ``{}`` when none was measured."""

    try:
        payload = json.loads(measurements_path(root).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    models = payload.get("models") if isinstance(payload, dict) else None
    return models if isinstance(models, dict) else {}


def _ollama_call(port, path, host, method, payload, timeout):
    """One model request: ``(answer, "")``, or ``(None, reason)``.

    A success with an empty body, which is how Ollama answers a delete, is ``{}``.
    """

    # Reaching Ollama is quick or not at all; only its work may take long.
    connection = http.client.HTTPConnection(
        host, port, timeout=min(timeout, SOCKET_TIMEOUT_SECONDS))
    try:
        try:
            connection.connect()
        except OSError:
            return None, REFUSAL_NO_OLLAMA
        connection.sock.settimeout(timeout)
        connection.request(
            method, path, body=json.dumps(payload, ensure_ascii=True),
            headers={"Accept": "application/json", "Content-Type": "application/json"},
        )
        response = connection.getresponse()
        status = response.status
        raw = response.read(1_048_576)
    except socket.timeout:
        return None, f"Ollama did not finish within {timeout / 60:.0f} minutes."
    except (OSError, http.client.HTTPException):
        return None, REFUSAL_NO_OLLAMA
    finally:
        connection.close()
    try:
        answer = json.loads(raw.decode("utf-8")) if raw.strip() else {}
    except (UnicodeDecodeError, ValueError):
        answer = None
    error = answer.get("error") if isinstance(answer, dict) else None
    if status != 200 or error:
        return None, f"Ollama refused the action: {str(error or status)[:300]}"
    if not isinstance(answer, dict):
        return None, REFUSAL_NO_OLLAMA
    return answer, ""


def _record_model(root, name, changes):
    """Merge ``changes`` into one model's record and return the record."""

    with _MEASUREMENTS_LOCK:
        models = read_measurements(root)
        models[name] = dict(models.get(name, {})) | changes
        write_json_owner_only(measurements_path(root), {"models": models})
        return models[name]


def start_model_action(root, request, endpoint=None):
    """Start a model action on its own thread and answer at once.

    The record reads ``running`` until :func:`model_action` ends, then carries its
    result or the reason it failed. A model already busy starts nothing more.
    """

    name, verb = request.get("model"), request.get("verb")
    if not isinstance(name, str) or not name.strip() or verb not in OLLAMA_MODEL_VERBS:
        return model_action(root, request, endpoint=endpoint)
    current = read_measurements(root).get(name, {})
    if current.get("activity") == "running":
        return {"code": OK, "model": name, "verb": verb, "record": current}
    record = _record_model(root, name, {"activity": "running", "action": verb, "error": ""})

    def work():
        try:
            reply = model_action(root, request, endpoint=endpoint)
            reason = "" if reply["code"] == OK else reply["reason"]
        except Exception:  # noqa: BLE001 - a record must never stay "running"
            reason = "The console could not finish the action."
        _record_model(root, name, {"activity": "failed" if reason else "", "error": reason})

    threading.Thread(target=work, name="model-action", daemon=True).start()
    return {"code": OK, "model": name, "verb": verb, "record": record}


def close_interrupted_model_actions(root):
    """An action left ``running`` by a service that stopped did not finish."""

    for name, record in read_measurements(root).items():
        if isinstance(record, dict) and record.get("activity") == "running":
            _record_model(root, name, {
                "activity": "failed", "error": "The console stopped before the action ended.",
            })


class _ProbeAcp(OllamaAcp):
    """The `ollama` agent of the second probe: read-only, every permission refused."""

    def _answer_server_request(self, message):
        if message.get("method") != "session/request_permission":
            super()._answer_server_request(message)
            return
        options = (message.get("params") or {}).get("options") or []
        refused = next((option.get("optionId") for option in options
                        if str(option.get("kind", "")).startswith("reject")), None)
        outcome = ({"outcome": "cancelled"} if refused is None
                   else {"outcome": "selected", "optionId": refused})
        self.client.transport.send({"id": message["id"], "result": {"outcome": outcome}})


def structured_outcome_probe(model, endpoint, command=None, time_limit=PROBE_TURN_SECONDS):
    """Whether ``model`` ends one real turn with a usable outcome (`R-OG-75.2`).

    The `ollama` agent reads a seeded file in a scratch folder. ``True`` needs a tool call
    followed by a final message that :func:`backends.parse_outcome` accepts with the file's
    token. ``False`` is every other result once the prompt is sent, the time limit included.
    ``None`` means the probe could not run: no client, or no session.
    """

    command = command or agent_server_command("ollama")
    if command is None:
        return None
    token = secrets.token_hex(4)
    prompted = []
    with tempfile.TemporaryDirectory(prefix="acpgen-measure-", ignore_cleanup_errors=True) as scratch:
        workspace = Path(scratch) / "work"
        workspace.mkdir()
        (workspace / PROBE_FILE).write_text(token + "\n", encoding="utf-8")
        prompt = (f"Read the file {PROBE_FILE} in the current folder with your file tool. It holds "
                  "one word. Then end your answer with exactly this line, with <token> replaced "
                  'by that word: OUTCOME: {"ok": true, "summary": "<token>"}')
        try:
            with _ProbeAcp(workspace, command=command, model=model, endpoint=endpoint,
                           home=Path(scratch) / "vibe", idle_limit=time_limit + 60) as agent:
                session = agent.start_or_resume(None, write=False)
                deadline = time.monotonic() + time_limit
                agent.run(session, prompt, stopped=lambda: time.monotonic() >= deadline,
                          record_turn=prompted.append)
                if time.monotonic() >= deadline:
                    return False
                outcome = parse_outcome(agent.message_after_tool)
        except (WorkflowError, OSError, KeyError, ValueError):
            return False if prompted else None
    return bool(outcome and outcome["ok"] and token in outcome["summary"])


def model_action(root, request, endpoint=None, timeout=None):
    """Measure, download or uninstall one local model (`R-OG-13.3`, `R-OG-13.4`).

    The three verbs are the clause's own, each acts once, and each needs the
    confirmation the protocol already requires. Measure sends one tool-carrying
    chat request to the loopback interface; a model that makes a native tool call
    then runs one real turn (:func:`structured_outcome_probe`), and the record
    keeps both results (`R-OG-75`). Download's progress limb is deferred (`RS-266`) and
    the measurement says so rather than inventing a percentage.
    """

    name = request.get("model")
    verb = request.get("verb")
    if not isinstance(name, str) or not name.strip():
        return {"code": BAD_REQUEST, "reason": "A model name is required."}
    if verb not in OLLAMA_MODEL_VERBS:
        return {"code": BAD_REQUEST, "reason": "Unknown model action."}
    host, port = OLLAMA_HOST, OLLAMA_PORT
    if endpoint is not None:
        host, port = endpoint
    if loopback_refusal(host) is not None:
        return {"code": BAD_REQUEST, "reason": REFUSAL_EGRESS}
    if timeout is None:
        timeout = MODEL_TIMEOUT_SECONDS[verb]
    if verb == "measure":
        answer, reason = _ollama_call(port, "/api/chat", host, "POST", {
            "model": name,
            "stream": False,
            "messages": [{"role": "user", "content": "list the time"}],
            "tools": [{
                "type": "function",
                "function": {
                    "name": "clock",
                    "description": "the current time",
                    "parameters": {"type": "object", "properties": {}},
                },
            }],
        }, timeout)
        if answer is None:
            return {"code": NO_VALUE, "reason": reason}
        native = bool((answer.get("message") or {}).get("tool_calls"))
        record = {
            "native_tools": native,
            "structured_outcome": (structured_outcome_probe(name, (host, port))
                                   if native else False),
            "state": "present",
            "progress": "",
        }
        record["verdict"] = views_json.model_verdict(record)
    elif verb == "download":
        answer, reason = _ollama_call(
            port, "/api/pull", host, "POST", {"model": name, "stream": False}, timeout)
        if answer is None:
            return {"code": NO_VALUE, "reason": reason}
        record = {"state": "downloaded", "progress": "unmeasured"}
    else:
        answer, reason = _ollama_call(
            port, "/api/delete", host, "DELETE", {"model": name}, timeout)
        if answer is None:
            return {"code": NO_VALUE, "reason": reason}
        record = {"state": "uninstalled"}
    return {
        "code": OK,
        "model": name,
        "verb": verb,
        "record": _record_model(root, name, record),
    }


def bind_listener(root):
    """Bind the declared endpoint and return the listening socket (`RD-271`).

    The order is the one the refusals need: the state precondition first, so a
    mistyped ``--root`` creates nothing (`RS-127`), the family next, the runtime
    directory third, and the endpoint last. An **existing** endpoint is probed
    with a connection rather than trusted from ``exists()``: a live one is the
    named refusal, a stale one is unlinked and replaced (`RS-270`).
    """

    root = Path(root)
    refusal = state_refusal(root)
    if refusal is not None:
        raise BridgeUnavailable(refusal)
    if not family_available():
        raise BridgeUnavailable(REFUSAL_FAMILY)
    refusal = prepare_endpoint_directory(root)
    if refusal is not None:
        raise BridgeUnavailable(refusal)
    path = endpoint(root)
    if path.exists():
        if endpoint_is_live(path):
            raise BridgeUnavailable(REFUSAL_ENDPOINT_HELD)
        try:
            path.unlink()
        except OSError:
            raise BridgeUnavailable(REFUSAL_UNREACHABLE)
    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        listener.bind(str(path))
        try:
            os.chmod(path, ENDPOINT_MODE)
        except OSError:
            pass
        listener.listen(8)
    except OSError:
        listener.close()
        raise BridgeUnavailable(REFUSAL_UNREACHABLE)
    return listener


def serve(root, workspace=None):
    """Bind the declared endpoint and serve it until interrupted (`R-OG-14.1`)."""

    try:
        listener = bind_listener(root)
    except BridgeUnavailable as exc:
        print(f"Error: {exc}", file=sys.stderr, flush=True)
        return 1
    print("the host-side write service listens on its endpoint", flush=True)
    path = endpoint(root)
    try:
        while True:
            connected, _address = listener.accept()
            with connected:
                if peer_refusal(connected) is not None:
                    continue
                serve_connected(connected, root, workspace=workspace)
    except KeyboardInterrupt:
        pass
    finally:
        listener.close()
        try:
            path.unlink()
        except OSError:
            pass
    return 0


class ServiceThread:
    """The write service, as one daemon thread of the page's own process (`RD-270`).

    ``R-OG-16.1`` wants one command, so the page starts the service itself. The
    thread prints nothing on success (`RD-288`): the page's two banner lines stay
    the only output. A failed bind records :attr:`error` and leaves no listener, so
    the caller can stop, join and answer one ``Error: `` line instead of serving a
    page whose actions cannot act.

    **The bind outcome is settled before :meth:`start` returns** (`RF-3`). The
    thread sets :attr:`ready` as its last act of binding, so a caller that reads
    :attr:`error` reads a fact instead of a race: the earlier form started the
    thread and tested the attribute on the next line, which a bind that had not
    run yet always answered ``None`` to.

    **Only the thread that bound the endpoint removes it** (`RF-2`). A console
    refused at the bind holds no listener and leaves :attr:`bound` ``False``, so
    :meth:`stop` touches no byte - the incumbent's endpoint survives a rival's
    refusal, which is what keeps one root at one writer.
    """

    def __init__(self, root, workspace=None):
        self.root = Path(root)
        self.workspace = workspace
        self.stopped = threading.Event()
        self.ready = threading.Event()
        self.listener = None
        self.bound = False
        self.error = None
        self.thread = threading.Thread(
            target=self._serve, name="acpgen-write-service", daemon=True
        )

    def start(self):
        """Start the thread and wait until the bind outcome is known (`RF-3`)."""

        self.thread.start()
        self.ready.wait(SERVICE_START_SECONDS)
        return self

    def _serve(self):
        try:
            self.listener = bind_listener(self.root)
            self.bound = True
        except BridgeUnavailable as exc:
            self.error = str(exc)
        except OSError:  # a listener that failed after the family answered
            self.error = REFUSAL_UNREACHABLE
        finally:
            self.ready.set()
        if not self.bound:
            self.stopped.set()
            return
        try:
            close_interrupted_model_actions(self.root)
            close_interrupted_updates(self.root)
            while not self.stopped.is_set():
                try:
                    self.listener.settimeout(ACCEPT_TIMEOUT_SECONDS)
                    connected, _address = self.listener.accept()
                except socket.timeout:
                    continue
                except OSError:
                    break
                with connected:
                    if peer_refusal(connected) is not None:
                        continue
                    serve_connected(connected, self.root, workspace=self.workspace)
        finally:
            try:
                self.listener.close()
            except OSError:
                pass
            self.listener = None

    def stop(self):
        """Stop the loop, join it, and remove the endpoint **this thread** bound.

        A service that never bound owns no endpoint byte (`RF-2`): the earlier
        form unlinked whatever sat at the declared path, so a console refused at
        the bind deleted the incumbent's socket and a third console then bound a
        second writer on one root. The unlink is now gated on :attr:`bound`, and
        the whole method is safe to call twice.
        """

        self.stopped.set()
        listener = self.listener
        if listener is not None:
            try:
                listener.close()
            except OSError:
                pass
        if self.thread.is_alive() and self.thread is not threading.current_thread():
            self.thread.join(SERVICE_STOP_SECONDS)
        if not self.bound:
            return
        try:
            endpoint(self.root).unlink()
        except OSError:
            pass


def serve_in_thread(root, workspace=None):
    """``(thread, stop)`` for the page's own service (`RD-288`).

    The returned object is started by the caller, so a caller that does not want a
    service in this process - a test that measures the served tier alone - never
    starts one.
    """

    return ServiceThread(root, workspace=workspace)


def main(argv=None):
    """`python -m orchestration.bridge serve [--root PATH]` (`RD-83`)."""

    import argparse

    parser = argparse.ArgumentParser(
        prog="python -m orchestration.bridge",
        description="The host-side write service of the orchestrator console.",
    )
    parser.add_argument("command", choices=("serve",), help="The one command.")
    parser.add_argument("--root", type=Path, default=None,
                        help="Console state root carrying state.sqlite3.")
    args = parser.parse_args(argv)
    textsafe.use_utf8_streams()  # `R-OG-44.1`: the host locale never picks the encoding.
    root = args.root if args.root is not None else Path.cwd() / ".acp-orchestrator"
    return serve(root)


if __name__ == "__main__":
    sys.exit(main())
