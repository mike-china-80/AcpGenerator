"""Persistent workflow state and coordination between console processes."""

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import threading
from uuid import uuid4



class WorkflowError(Exception):
    """A workflow operation could not be completed."""


# v1.7 (§9.4 gate for the mutating MCP sandbox tools, §19).
SANDBOX_TOKEN_ACTIONS = ("sandbox_create", "sandbox_run", "sandbox_stop", "sandbox_remove")

# v1.17 (§11.2): the run entry phase, declared once. Every other phase string
# derives from these tuples - both DDL texts interpolate the defaults, the
# argparse metavar is built from PHASES, and the refusals read the same domain,
# so a second literal has nowhere to live. `PHASE_SOURCES` is the closed set of
# provenance values written at creation: an operand makes a run `explicit`, its
# absence makes it `default`, and a row that predates the column reads
# `unrecorded` (the column's own default) rather than being guessed.
PHASES = ("dev", "prod")
DEFAULT_PHASE = PHASES[0]
PHASE_SOURCES = ("explicit", "default", "unrecorded")
DEFAULT_PHASE_SOURCE = PHASE_SOURCES[2]

# v2.3.0 (§11.5, `R-A-27`): the questions register - what a blocked run is
# asked, its numbered options and the endorsement - and the audit row that
# outlives it. The three names are declared once, here, so the table set a fresh
# store carries is asserted equal to this declaration instead of being counted
# from `sqlite_master` by hand; the register's DDL is a statement list, never one
# script-mode call, because that call commits the enclosing `BEGIN` silently
# (`R-A-27`).
REGISTER_TABLES = ("questions", "question_options", "audit")

# v2.5.0 (`R-OG-16.4`, `RD-275`): who runs an attempt, and when it last said so.
# The owner names the operating system family that claimed the attempt, because
# the two families do not see each other's `worker_lock` handles: a console on
# Windows beside WSL must not declare the other system's live worker dead. The
# format is `<os-family>/<host>/<pid>/<start-tick>`, and the three parts after
# the family are what a heartbeat compares - never a pid alone, which is reused.
OWNER_SEPARATOR = "/"
HEARTBEAT_SECONDS = 60
#: The audit action that marks answers as launched in a bug-fix run (`R-OG-56.3`); its
#: `question_ref` names the answers as ``run/attempt/ordinal``, comma-separated.
BUGFIX_ACTION = "launch-bugfix"
#: The longest answer text, in UTF-8 bytes.
ANSWER_TEXT_LIMIT = 4000


def launched_answer_refs(db):
    """The answers a `launch-bugfix` audit row names, read from any connection."""

    launched = set()
    for row in db.execute(
        "SELECT question_ref FROM audit WHERE action = ? AND outcome = 'ok'", (BUGFIX_ACTION,)
    ).fetchall():
        launched.update(part for part in str(row["question_ref"] or "").split(",") if part)
    return launched


def pending_answer_rows(db):
    """Answered questions no audit row has launched, with their choice label, oldest first."""

    launched = launched_answer_refs(db)
    pending = []
    for row in db.execute(
        "SELECT * FROM questions WHERE state = 'answered' ORDER BY answered_at, run_id,"
        " attempt_id, ordinal"
    ).fetchall():
        ref = answer_ref(row["run_id"], row["attempt_id"], row["ordinal"])
        if ref in launched:
            continue
        try:
            given = json.loads(row["answer"] or "{}")
        except ValueError:
            given = {}
        if not isinstance(given, dict):
            given = {}
        options = db.execute(
            "SELECT option_ordinal, label FROM question_options WHERE run_id = ? AND"
            " attempt_id = ? AND ordinal = ? ORDER BY option_ordinal",
            (row["run_id"], row["attempt_id"], row["ordinal"])).fetchall()
        choice = given.get("choice")
        label = next((o["label"] for o in options if o["option_ordinal"] == choice), None)
        pending.append({
            "ref": ref, "run_id": row["run_id"], "attempt_id": row["attempt_id"],
            "ordinal": row["ordinal"], "question": row["text"], "choice": choice,
            "choice_label": label, "text": given.get("text", ""),
            "answered_at": row["answered_at"], "answered_by": row["answered_by"],
        })
    return pending


def answer_ref(run_id, attempt_id, ordinal):
    """The one name of an answer in the audit trail and on the page."""

    return f"{run_id}/{attempt_id}/{ordinal}"
HEARTBEAT_GRACE_SECONDS = 180
#: How long a heartbeat's stop waits for its thread to leave the loop.
HEARTBEAT_STOP_SECONDS = 5.0
#: The tick this process started at: one per process, so two attempts of one
#: process share it and a restarted process never reuses an old one.
PROCESS_START_TICK = str(int(__import__("time").time()))
OWNER_COLUMNS = ("owner", "heartbeat")

# v2.5.0 (`R-OG-20.2`, `R-OG-20.3`, `R-A-60`): the agent and the model a step runs
# with, chosen once and kept. The pair lives on `steps` because a choice is made
# for a step, and is **snapshotted** onto `attempts` when the attempt is created,
# because the page has to say who produced each attempt after the step's own row
# may already have been retried with another pair.
CHOICE_COLUMNS = ("agent", "model")
#: The run kinds that name an agent (`R-OG-40.1`); the same closed set as `backends.AGENT_KINDS`.
RUN_AGENT_KINDS = ("vibe", "codex", "claude", "agy", "ollama")

# v2.6.1 (`R-OG-32.2`): the interface an attempt was driven through and the model the
# agent reported it served - two nullable columns on `attempts`, written once by
# `record_interface` and read as `not recorded` when absent.
INTERFACE_COLUMNS = ("interface", "model_resolved")
#: What an interface or a served model may look like: a short printable phrase, no
#: `@` (nothing account-shaped is ever stored) and no control character.
INTERFACE_VALUE = __import__("re").compile(r"^[A-Za-z0-9][A-Za-z0-9 ._:/+()\-\[\]]{0,119}$")

#: What a stored choice may look like: one literal an argv can carry, and nothing
#: else (`R-A-60`). `R-OG-20.3` hands the value to a command, so a value carrying a
#: shell metacharacter, a space, a leading dash or a `..` is refused **before** a
#: spawn rather than quoted hopefully at it.
CHOICE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$")
CHOICE_MAX_LENGTH = 128
CHOICE_REFUSAL = (
    "A step's agent and model must each be one literal name - a letter or digit "
    "first, then letters, digits, dot, dash, underscore, slash, colon, at sign or "
    "plus - and must not carry '..'."
)

# v2.6.0 (`R-OG-20.7`, `R-OG-20.6`): one agent and model per **role** of `agents/`,
# stored on the run and conveyed to every step that consults that role. The column
# is one nullable JSON object, so a run that names no role stores NULL rather than
# an empty object - "no role choice" and "a role choice that is empty" are answers
# the page renders differently.
ROLE_CHOICE_COLUMN = "role_choices"
# v2.9.0 (`R-OG-50.4`): when a run waiting on a usage limit resumes (ISO 8601, UTC).
RESUME_AT_COLUMN = "resume_at"
#: `R-OG-50.3`: how long a console waits for a usage limit to reset, and the slice between beats.
MAX_LIMIT_WAIT_SECONDS = 24 * 60 * 60
LIMIT_WAIT_SLICE_SECONDS = 60
ROLE_CHOICE_REFUSAL = (
    "A role choice names one role of agents/ and its agent and model, as "
    "ROLE:AGENT:MODEL; the role must be a profile this worktree carries."
)
#: `R-OG-20.7`'s third limb: a client that can run a delegated role on a **model
#: other than its session's** receives that role's pair; one that cannot has the
#: role's controls disabled with the reason and its command-line choice refused in
#: one `Error: ` line, never ignored. The capability is the one this tree can
#: measure - a client whose own command line selects a model
#: (`backends.MODEL_ARGUMENT`) - and one row asserts the two sets are equal in both
#: directions, so a client added to one table cannot be missing from the other
#: (`F15`).
ROLE_PAIR_CAPABLE = ("vibe", "codex", "claude", "agy")
ROLE_PAIR_REFUSAL = (
    "The {kind} client cannot run a role on a model other than its session's, so "
    "this role's agent and model cannot be chosen for it."
)


def refuse_local_role_pairs(kind, choices, role_pairs):
    """`R-OG-73.4`: a run with a step on the local model takes no per-role pair."""

    agents = [agent for agent, _model in (choices or {}).values()]
    if role_pairs and "ollama" in (kind, *agents):
        raise WorkflowError("An ollama run takes no per-role model.")


def role_pair_refusal(kind):
    """One sentence when ``kind`` cannot receive a role's pair, else ``""``."""

    if not kind or kind in ROLE_PAIR_CAPABLE:
        return ""
    return ROLE_PAIR_REFUSAL.format(kind=kind)

#: `R-OG-21.1`: one branch carries one run. The index is created with the table on
#: a fresh store and by `_migrate_branch` on an existing one, so the uniqueness is
#: the store's own and not a caller's convention.
BRANCH_INDEX_DDL = (
    "CREATE UNIQUE INDEX IF NOT EXISTS runs_branch ON runs (branch, COALESCE(checkout, ''))"
    " WHERE branch IS NOT NULL"
)

# v2.3.0 (§11.5, `R-A-26`): the writer's identity, and nothing else. The value is
# `ACOR` in ASCII - a stamp a read-only reader can verify without being able to
# write it.
APPLICATION_ID = 0x41434F52

# v2.6.0 (`R-OG-21.1`, `R-OG-21.3`): the branch a request began on. Three columns
# are **one group** - the name, how it was named and the checkout it was created
# in - because a store carrying the name without its provenance cannot answer why
# the page shows it, and a store carrying neither is what every earlier release
# wrote. `BRANCH_SOURCES` is the closed set `branch_source` accepts, declared once
# here and imported by the console.
BRANCH_COLUMNS = ("branch", "branch_source", "checkout")
BRANCH_SOURCES = ("explicit", "derived", "suffixed")
BRANCH_REFUSAL = (
    "A run's branch is a task branch name of at most 200 characters, with no "
    "space, no '..', no leading dash and no trailing slash or '.lock'."
)
BRANCH_SOURCE_REFUSAL = (
    "A run's branch source is one of explicit, derived or suffixed."
)
#: A run id this store mints: twelve hexadecimal characters, so the value can be
#: the file name of a transcript directory (`SAFE_COMPONENT`'s shape, narrower).
RUN_ID_PATTERN = re.compile(r"^[0-9a-f]{12}$")
RUN_ID_REFUSAL = "A run id is twelve hexadecimal characters."
# The eight tables the base schema owns (`tasks` since v2.7.0), plus the register's three.
STORE_TABLES = frozenset(
    {"runs", "steps", "attempts", "agents", "tokens", "sandboxes", "run_env", "tasks"}
) | frozenset(REGISTER_TABLES)

REGISTER_DDL = (
    # One question per (run, attempt, ordinal): the ordinal is the question's
    # place in the block a person reads, so it is part of the key and never a
    # display detail. `state` is the lifecycle, and an answered row keeps the
    # masked answer beside the actor the console recorded.
    "CREATE TABLE IF NOT EXISTS questions ("
    " run_id TEXT NOT NULL REFERENCES runs(id),"
    " attempt_id INTEGER NOT NULL,"
    " ordinal INTEGER NOT NULL,"
    " text TEXT NOT NULL,"
    " state TEXT NOT NULL DEFAULT 'open'"
    " CHECK (state IN ('open', 'answered', 'withdrawn')),"
    " created TEXT NOT NULL,"
    " answered_at TEXT,"
    " answered_by TEXT,"
    " answer TEXT,"
    " PRIMARY KEY (run_id, attempt_id, ordinal)"
    ")",
    # The option rows: `label` is masked at write, and `recommended` is the only
    # carrier of the endorsement - never a colour, a weight or a glyph.
    "CREATE TABLE IF NOT EXISTS question_options ("
    " run_id TEXT NOT NULL,"
    " attempt_id INTEGER NOT NULL,"
    " ordinal INTEGER NOT NULL,"
    " option_ordinal INTEGER NOT NULL,"
    " label TEXT NOT NULL,"
    " recommended INTEGER NOT NULL DEFAULT 0 CHECK (recommended IN (0, 1)),"
    " PRIMARY KEY (run_id, attempt_id, ordinal, option_ordinal),"
    " FOREIGN KEY (run_id, attempt_id, ordinal)"
    " REFERENCES questions(run_id, attempt_id, ordinal)"
    ")",
    # At most one endorsed option per question, held by the store rather than by
    # a convention: a second marker cannot be written.
    "CREATE UNIQUE INDEX IF NOT EXISTS question_options_recommended"
    " ON question_options (run_id, attempt_id, ordinal) WHERE recommended = 1",
    # The audit row: no foreign key, so it outlives the run it records
    # (`R-A-21`); `token_prefix` carries at most the eight hex characters the
    # clause allows, never a token.
    "CREATE TABLE IF NOT EXISTS audit ("
    " id INTEGER PRIMARY KEY,"
    " recorded TEXT NOT NULL,"
    " action TEXT NOT NULL,"
    " run_id TEXT,"
    " question_ref TEXT,"
    " actor TEXT,"
    " token_prefix TEXT,"
    " outcome TEXT NOT NULL"
    ")",
)


def register_script():
    """The register's DDL as one script fragment, from the one declaration.

    A store created by this revision receives the three tables inside the base
    schema script it already ran, so opening a fresh store still takes no write
    lock; a store created before the revision receives them through
    `_migrate_register`, statement by statement.
    """
    return ";\n".join(REGISTER_DDL) + ";"


def phase_source_check():
    """The CHECK list of `runs.phase_source`, built from `PHASE_SOURCES`."""
    return ", ".join(repr(value) for value in PHASE_SOURCES)


def branch_source_check():
    """The CHECK list of `runs.branch_source`, built from `BRANCH_SOURCES` (`R-OG-21.1`)."""
    return ", ".join(repr(value) for value in BRANCH_SOURCES)


def mint_run_id():
    """A fresh run id, minted **before** the run's branch is created (`R-OG-21.1`).

    The id is the branch's suffix when a name is already taken, so it has to exist
    before the branch does - and :meth:`Store.create` takes it back, which is how
    a branch and its run carry the same identifier without a second write.
    """
    return uuid4().hex[:12]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def os_family():
    """The operating system family an attempt's owner names (`RD-275`)."""

    return "nt" if os.name == "nt" else "posix"


def owner_token():
    """`<os-family>/<host>/<pid>/<start-tick>`: this process's own owner string.

    The host name comes from :mod:`platform`, never from :mod:`socket`:
    `R-A-48` confines the network family to three modules and `tests/
    test_static_scans.py` compares that set by equality, so a fourth import of
    `socket` in this module would widen a closed set for a hostname.
    """

    from platform import node

    host = node() or "localhost"
    return OWNER_SEPARATOR.join((os_family(), host, str(os.getpid()), PROCESS_START_TICK))


def owner_family(owner):
    """The family an owner string names, or ``None`` for an owner-less row."""

    if not owner:
        return None
    return str(owner).split(OWNER_SEPARATOR, 1)[0]


def heartbeat_is_fresh(stamp, grace=HEARTBEAT_GRACE_SECONDS, reference=None):
    """``True`` while ``stamp`` is within ``grace`` seconds of the reference time.

    An absent or unparsable stamp is **not** fresh: a row that never beat is a row
    a reader must be free to clear. ``reference`` is injectable so a test never
    waits on the clock.
    """

    if not stamp:
        return False
    try:
        moment = datetime.fromisoformat(str(stamp))
    except ValueError:
        return False
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    now_moment = reference or datetime.now(timezone.utc)
    return (now_moment - moment) <= timedelta(seconds=grace)


def token_prefix(token):
    """The eight hex characters of a token's digest an audit row may carry.

    Never the token, and never a prefix of it: `R-A-21` allows eight characters of
    the digest and nothing else, so the row cannot be replayed even by a reader
    who knows which token it recorded.
    """

    return hashlib.sha256(str(token).encode("utf-8")).hexdigest()[:8]


def validate_choice(value):
    """``value`` when it is one literal a command may carry, else the refusal.

    `R-A-60` puts the pair on a command line, so the value is checked before it is
    stored and long before it is spawned: a shell metacharacter, a space, a leading
    dash, a `..` or a control character is refused here rather than quoted
    hopefully later. The sentence is fixed and echo-free (`R-OG-8.4`), so a
    refusal never reflects a value into a log.
    """

    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise WorkflowError(CHOICE_REFUSAL)
    if (
        len(value) > CHOICE_MAX_LENGTH
        or CHOICE_PATTERN.match(value) is None
        or ".." in value
    ):
        raise WorkflowError(CHOICE_REFUSAL)
    return value


def resolve_choices(choices, steps):
    """``{step: (agent, model)}`` from a per-step map, with everything validated.

    Two forms are accepted because two callers need them: a mapping of step name to
    ``(agent, model)``, and the "apply to all" default of `R-OG-20.2` - one pair
    given for every step the run carries, which is what the console's command line
    offers. A step that names no pair keeps ``(None, None)``, which the page renders
    as `not recorded` rather than as a guess.
    """

    resolved = {name: (None, None) for name in steps}
    if not choices:
        return resolved
    if not isinstance(choices, dict):
        raise WorkflowError(CHOICE_REFUSAL)
    for name, pair in choices.items():
        if name not in resolved:
            raise WorkflowError(CHOICE_REFUSAL)
        if isinstance(pair, str):
            pair = (pair, None)
        if isinstance(pair, dict):
            # The launch form's own JSON shape: `{"agent": ..., "model": ...}`.
            pair = (pair.get("agent"), pair.get("model"))
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise WorkflowError(CHOICE_REFUSAL)
        resolved[name] = (validate_choice(pair[0]), validate_choice(pair[1]))
    return resolved


def resolve_role_choices(role_choices, roles):
    """``{role: (agent, model)}`` from a per-role map, everything validated.

    `R-OG-20.6`/`R-OG-20.7`: any role of `agents/` may be given its own agent and
    model. The role name is checked against the profiles this worktree carries
    - an unknown one is refused before a run exists rather than stored and
    ignored - and the pair is validated like a step's, because the same literal
    reaches an argv. Nothing is required: an empty map resolves to an empty map
    and the run stores NULL.
    """

    resolved = {}
    if not role_choices:
        return resolved
    if not isinstance(role_choices, dict):
        raise WorkflowError(ROLE_CHOICE_REFUSAL)
    known = set(roles)
    for role, pair in role_choices.items():
        if role not in known:
            raise WorkflowError(ROLE_CHOICE_REFUSAL)
        if isinstance(pair, str):
            pair = (pair, None)
        if isinstance(pair, dict):
            pair = (pair.get("agent"), pair.get("model"))
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise WorkflowError(ROLE_CHOICE_REFUSAL)
        agent, model = validate_choice(pair[0]), validate_choice(pair[1])
        if not agent and not model:
            continue
        # `R-OG-20.7`: a client that cannot run a role on another model is refused
        # here - before a run exists, and in the same sentence the form renders -
        # rather than stored and ignored.
        refusal = role_pair_refusal(agent)
        if refusal:
            raise WorkflowError(refusal)
        resolved[role] = (agent, model)
    return resolved


def _validated_run_id(run_id):
    """A run id: the caller's when it is well formed, a fresh one otherwise.

    `R-OG-21.1` mints the id before the branch, so the caller owns it; it is
    validated here because the same value becomes a directory name under
    `transcripts/`. `None` mints a fresh one, which is what a run created without a
    branch does.
    """

    if run_id is None:
        return uuid4().hex[:12]
    if not isinstance(run_id, str) or not RUN_ID_PATTERN.match(run_id):
        raise WorkflowError(RUN_ID_REFUSAL)
    return run_id


def _validated_branch(branch, branch_source):
    """`(branch, branch_source)`, or `(None, None)` when the run records no branch.

    `R-OG-21.1` records the branch a request began on and how it was named. Both
    halves are validated before the row is written, so a forged name cannot reach
    a `git` child through the store, and the pair is all-or-nothing: a name
    without its provenance is not a record this store can keep.
    """

    if not branch:
        return None, None
    text = str(branch)
    if (len(text) > 200 or ".." in text or text.startswith("-")
            or text.endswith("/") or text.endswith(".lock")
            or any(character.isspace() for character in text)):
        raise WorkflowError(BRANCH_REFUSAL)
    if branch_source not in BRANCH_SOURCES:
        raise WorkflowError(BRANCH_SOURCE_REFUSAL)
    return text, branch_source


def roles_of(workspace):
    """The role ids a worktree carries: one per `agents/*.md` profile (`R-OG-20.6`).

    Derived from the files, never from a list typed in code, so a profile added to
    `agents/` becomes a role the console accepts and a profile removed stops being
    one.
    """

    directory = Path(workspace) / "agents"
    if not directory.is_dir():
        return ()
    return tuple(sorted(path.stem for path in directory.glob("*.md")))


@contextmanager
def worker_lock(path):
    """Keep a run's worker exclusive until the process releases its handle."""
    with path.open("a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise WorkflowError("This run already has an active worker.") from exc
        yield


#: The two refusals of `R-OG-79.3`, and the file whose lock says an update is running.
REFUSAL_UPDATE_ACTIVE = "An update is refused while a run, a consultation or another update is active."
REFUSAL_LAUNCH_DURING_UPDATE = "Launch is refused while a client update is running."
CLIENT_UPDATE_LOCK = "client-update.lock"
#: A consultation stored but not yet locked by its child counts as active this long.
CONSULTATION_START_SECONDS = 60


def lock_is_held(path):
    """Whether some process holds the lock file at ``path`` (no file, no holder)."""

    if not path.exists():
        return False
    try:
        with worker_lock(path):
            return False
    except (WorkflowError, OSError):
        return True


def reserve_client_update(directory):
    """Take the one client-update reservation of ``directory``.

    Returns a callable that releases it, or ``None`` when another update holds it. The lock
    is the reservation, so a process that dies releases it.
    """

    holder = worker_lock(Path(directory) / CLIENT_UPDATE_LOCK)
    try:
        holder.__enter__()
    except (WorkflowError, OSError):
        return None
    return lambda: holder.__exit__(None, None, None)


def client_update_running(directory):
    """Whether a client update is running on the console state under ``directory``."""

    return lock_is_held(Path(directory) / CLIENT_UPDATE_LOCK)


def refuse_during_client_update(directory):
    """Raise :class:`WorkflowError` while a client update runs (`R-OG-79.3`).

    A worker calls this **after** it has taken its run lock, and the updater reads the run
    locks after it has taken the reservation, so one of the two always sees the other.
    """

    if client_update_running(directory):
        raise WorkflowError(REFUSAL_LAUNCH_DURING_UPDATE)


def work_is_active(directory):
    """Whether a run or a consultation is active on the console under ``directory`` (`R-OG-79.3`).

    A held run or consultation lock, a running attempt whose worker still beats (the other
    operating system's workers hold no lock this one sees), or a consultation just stored
    whose process has not locked it yet.
    """

    if any(lock_is_held(path) for path in Path(directory).glob("*.lock")
           if path.name != CLIENT_UPDATE_LOCK):
        return True
    store = Store(Path(directory))
    try:
        if any(store._worker_is_live(row) for row in
               store.db.execute("SELECT * FROM attempts WHERE status = 'running'")):
            return True
        if not store.db.execute(
                "SELECT 1 FROM sqlite_master WHERE name = 'consultations'").fetchone():
            return False
        return any(heartbeat_is_fresh(row["created"], CONSULTATION_START_SECONDS) for row in
                   store.db.execute("SELECT created FROM consultations"
                                    " WHERE status IN ('queued', 'running')"))
    finally:
        store.close()


class Store:
    def __init__(self, directory: Path):
        self.directory = directory
        directory.mkdir(exist_ok=True)
        try:
            os.chmod(directory, 0o700)  # the registry holds bearer-token hashes (L4d)
        except OSError:
            pass
        self.db = sqlite3.connect(directory / "state.sqlite3")
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA busy_timeout = 5000")
        try:
            os.chmod(directory / "state.sqlite3", 0o600)
        except OSError:
            pass
        # A brand-new file receives the whole schema - the register included - in
        # the one script it already runs, so opening a fresh store still takes no
        # write lock; an existing store gains the register through
        # `_migrate_register`, statement by statement (§11.5 `R-A-27`).
        fresh = "runs" not in self._tables()
        self.db.executescript(f"""
            CREATE TABLE IF NOT EXISTS runs (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, request TEXT NOT NULL,
                created TEXT NOT NULL, paused INTEGER NOT NULL DEFAULT 0,
                phase TEXT NOT NULL DEFAULT '{DEFAULT_PHASE}',
                phase_source TEXT NOT NULL DEFAULT '{DEFAULT_PHASE_SOURCE}'
                    CHECK (phase_source IN ({phase_source_check()})),
                role_choices TEXT CHECK (role_choices IS NULL OR json_valid(role_choices)),
                branch TEXT,
                branch_source TEXT
                    CHECK (branch_source IS NULL OR branch_source IN ({branch_source_check()})),
                checkout TEXT,
                resume_at TEXT
            );
            CREATE TABLE IF NOT EXISTS steps (
                run_id TEXT NOT NULL REFERENCES runs(id), name TEXT NOT NULL,
                ordinal INTEGER NOT NULL, args TEXT NOT NULL, status TEXT NOT NULL,
                current_attempt INTEGER REFERENCES attempts(id),
                agent TEXT, model TEXT,
                PRIMARY KEY (run_id, name)
            );
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY, run_id TEXT NOT NULL, step TEXT NOT NULL,
                status TEXT NOT NULL, started TEXT NOT NULL, finished TEXT,
                thread_id TEXT, turn_id TEXT, result TEXT,
                owner TEXT, heartbeat TEXT, agent TEXT, model TEXT,
                interface TEXT, model_resolved TEXT,
                FOREIGN KEY (run_id, step) REFERENCES steps(run_id, name)
            );
            CREATE TABLE IF NOT EXISTS agents (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, pid INTEGER UNIQUE,
                ppid INTEGER, command TEXT NOT NULL DEFAULT '', workspace TEXT,
                endpoint TEXT, started TEXT, managed INTEGER NOT NULL DEFAULT 0,
                source TEXT NOT NULL, run_id TEXT, attempt_id INTEGER,
                first_seen TEXT NOT NULL, last_seen TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS agents_kind ON agents(kind);
            CREATE TABLE IF NOT EXISTS tokens (
                id TEXT PRIMARY KEY,          -- sha256 hex of the bearer token
                run_id TEXT NOT NULL, action TEXT NOT NULL, step TEXT,
                acknowledged INTEGER NOT NULL DEFAULT 0,
                created TEXT NOT NULL, expires TEXT NOT NULL, used INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS sandboxes (
                name TEXT PRIMARY KEY, path TEXT NOT NULL, base TEXT,
                created TEXT NOT NULL, agent_id TEXT, run_id TEXT
            );
            -- R-OG-23.6: one row per declared implementation task of a run. Created
            -- with IF NOT EXISTS, so an existing store gains it without a migration.
            CREATE TABLE IF NOT EXISTS tasks (
                run_id TEXT NOT NULL REFERENCES runs(id), task TEXT NOT NULL,
                status TEXT NOT NULL, worktree TEXT, branch TEXT, agent TEXT,
                message TEXT, PRIMARY KEY (run_id, task)
            );
            -- OD-17 (spec section 19.1): the run-scoped environment grant. One
            -- row per granted variable, deleted when the run ends, so the grant
            -- cannot outlive the process it was given to.
            CREATE TABLE IF NOT EXISTS run_env (
                run_id TEXT NOT NULL REFERENCES runs(id), name TEXT NOT NULL,
                value TEXT NOT NULL, PRIMARY KEY (run_id, name)
            );
        """ + (register_script() if fresh else "") + (BRANCH_INDEX_DDL if fresh else ""))
        # v1.6 (§18): request identity key for resume-not-duplicate; added
        # idempotently because CREATE TABLE IF NOT EXISTS never alters a table.
        columns = {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}
        if "request_hash" not in columns:
            self.db.execute("ALTER TABLE runs ADD COLUMN request_hash TEXT")
        # v1.17 (§11.2, `R-A-13`): the run phase and its provenance. The write
        # transaction is entered only when an ALTER is pending, so a GUI poll
        # that opens this Store takes no write lock.
        if not {"phase", "phase_source"} <= columns:
            self._migrate_phase()
        # v2.7.0 (`R-OG-23.2`): the number of developers the run works with at once.
        # Added after the phase refusal, so a half-migrated file gets no second ALTER.
        if "max_parallel" not in {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}:
            self.db.execute("ALTER TABLE runs ADD COLUMN max_parallel INTEGER")
        # v2.7.0 (`R-OG-24.2`): the target project of the run, absent for the console's own.
        if "project" not in {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}:
            self.db.execute("ALTER TABLE runs ADD COLUMN project TEXT")
        # v2.9.7 (`R-OG-83.2`): a failed delivery marks the run; the coded reason is
        # stored here and the state word derives `delivery failed` from it.
        if "delivery_error" not in {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}:
            self.db.execute("ALTER TABLE runs ADD COLUMN delivery_error TEXT")
        # v2.3.0 (§11.5, `R-A-27`): the questions register, added statement by
        # statement in one write transaction, and only when it is absent.
        if not set(REGISTER_TABLES) <= self._tables():
            self._migrate_register()
        # v2.5.0 (`R-OG-16.4`, `RD-275`): the owner and the heartbeat, added only
        # when one is absent, so a v2.4.0-shaped store opens without a write.
        attempt_columns = {row[1] for row in self.db.execute("PRAGMA table_info(attempts)")}
        if not set(OWNER_COLUMNS) <= attempt_columns:
            self._migrate_scope()
        # v2.5.0 (`R-OG-20.3`, `I4a`): the agent and the model each step runs with,
        # and the snapshot of the pair each attempt actually ran with. Absent from
        # either table on a v2.4.0-shaped store, so one transaction adds all four.
        step_columns = {row[1] for row in self.db.execute("PRAGMA table_info(steps)")}
        if not set(CHOICE_COLUMNS) <= attempt_columns or not set(CHOICE_COLUMNS) <= step_columns:
            self._migrate_choices()
        # v2.6.0 (`R-OG-20.6`, `R-OG-20.7`): the per-role pair, one nullable JSON
        # object on the run. One column, so "present or absent" is the whole
        # snapshot; additive only, and a store that already carries it takes no
        # write.
        run_columns = {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}
        if ROLE_CHOICE_COLUMN not in run_columns:
            self._migrate_role_choices()
        # v2.6.0 (`R-OG-21.1`, `R-OG-21.3`): the branch the request began on, its
        # provenance and the checkout it was created in - one group, added in one
        # transaction and refused when half-present.
        if not set(BRANCH_COLUMNS) <= run_columns:
            self._migrate_branch()
        # v2.9.0 (`R-OG-50.4`): the time a run waiting on a usage limit resumes.
        if RESUME_AT_COLUMN not in run_columns:
            self._migrate_resume_at()
        # v2.6.1 (`R-OG-32.2`): the interface and the served model of each attempt.
        if not set(INTERFACE_COLUMNS) <= attempt_columns:
            self._migrate_interface()
        # v2.9.3 (`R-OG-59.3`): the consultation tables are created by the first send
        # (`consult.ensure_schema`), never at open, so opening a store takes no write.

    def _migrate_interface(self):
        """Add `attempts.interface` and `attempts.model_resolved` in one transaction.

        Shaped on :meth:`_migrate_choices`: the snapshot is read **inside** the
        transaction, only the absent columns are added, a file carrying one of the
        pair without the other is refused with one sentence and the connection
        closed, and the read tier never calls this. Additive and idempotent.
        """

        self.db.execute("BEGIN IMMEDIATE")
        try:
            present = {row[1] for row in self.db.execute("PRAGMA table_info(attempts)")}
            found = present & set(INTERFACE_COLUMNS)
            if found and found != set(INTERFACE_COLUMNS):
                self.db.execute("ROLLBACK")
                self.db.close()
                raise WorkflowError(
                    "The attempts table carries part of the interface and served model "
                    "columns. Restore the file from a backup, or re-create it."
                )
            for column in INTERFACE_COLUMNS:
                if column not in present:
                    self.db.execute(f"ALTER TABLE attempts ADD COLUMN {column} TEXT")
            self.db.execute("COMMIT")
        except WorkflowError:
            raise
        except Exception:
            self.db.execute("ROLLBACK")
            self.db.close()
            raise

    def _migrate_branch(self):
        """Add the three branch columns to `runs` in one write transaction (`R-OG-21`).

        Shaped on :meth:`_migrate_scope`: the snapshot is read **inside** the
        transaction, only the absent columns are added, a file carrying part of
        the group is refused with one sentence naming no path, and the connection
        is closed on the refusal. An existing run reads no branch, which is the
        honest answer: it was launched before a request began on one. Additive and
        idempotent, so the upgrade of a v2.5.0 store is one `ALTER` batch on first
        open and no write on the next.
        """

        self.db.execute("BEGIN IMMEDIATE")
        try:
            present = {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}
            if present & set(BRANCH_COLUMNS) and not set(BRANCH_COLUMNS) <= present:
                self.db.execute("ROLLBACK")
                self.db.close()
                raise WorkflowError(
                    "The store carries part of the run branch columns; restore it "
                    "from a backup, or re-create it."
                )
            for column in BRANCH_COLUMNS:
                if column not in present:
                    self.db.execute(f"ALTER TABLE runs ADD COLUMN {column} TEXT")
            # `R-OG-88.3`: one branch carries one run **per checkout**, so two projects may each
            # have a `task/<slug>` of the same name; a store that still carries the earlier index
            # (on the branch alone) gets the new one.
            old = self.db.execute(
                "SELECT sql FROM sqlite_master WHERE type = 'index' AND name = 'runs_branch'").fetchone()
            if old is not None and "checkout" not in (old[0] or ""):
                self.db.execute("DROP INDEX runs_branch")
            self.db.execute(BRANCH_INDEX_DDL)
            self.db.execute("COMMIT")
        except WorkflowError:
            raise
        except Exception:
            self.db.execute("ROLLBACK")
            self.db.close()
            raise

    def _migrate_resume_at(self):
        """Add `runs.resume_at` in one write transaction (`R-OG-50.4`).

        Shaped on :meth:`_migrate_role_choices`: additive and idempotent, the
        snapshot read inside the transaction. An existing run reads no resume time.
        """

        self.db.execute("BEGIN IMMEDIATE")
        try:
            columns = {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}
            if RESUME_AT_COLUMN not in columns:
                self.db.execute(f"ALTER TABLE runs ADD COLUMN {RESUME_AT_COLUMN} TEXT")
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            self.db.close()
            raise

    def _migrate_role_choices(self):
        """Add `runs.role_choices` in one write transaction (`R-OG-20.7`).

        Shaped on :meth:`_migrate_choices`: the snapshot is read inside the
        transaction, only the absent column is added, and a file that already
        carries it is left alone, so the upgrade is additive and idempotent. An
        existing run reads no role choice, which is the honest answer: it was
        launched before the console could carry one.
        """

        self.db.execute("BEGIN IMMEDIATE")
        try:
            columns = {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}
            if ROLE_CHOICE_COLUMN not in columns:
                self.db.execute(
                    f"ALTER TABLE runs ADD COLUMN {ROLE_CHOICE_COLUMN} TEXT"
                )
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            self.db.close()
            raise

    def _migrate_scope(self):
        """Add `attempts.owner` and `attempts.heartbeat` in one write transaction.

        Additive and idempotent, shaped on :meth:`_migrate_phase`: the snapshot is
        read **inside** the transaction, only the absent columns are added, a file
        carrying one of the pair without the other is refused with one sentence and
        the connection closed, and the read tier never calls this (it opens the
        store read-only, and a read that migrated would make every served page a
        writer).
        """

        self.db.execute("BEGIN IMMEDIATE")
        try:
            present = {row[1] for row in self.db.execute("PRAGMA table_info(attempts)")}
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        if present & set(OWNER_COLUMNS) and not set(OWNER_COLUMNS) <= present:
            self.db.execute("ROLLBACK")
            path = self.directory / "state.sqlite3"
            self.db.close()
            raise WorkflowError(
                f"{path} carries part of the attempt owner columns. Restore the "
                "file from a backup, or re-create it."
            )
        try:
            for column in OWNER_COLUMNS:
                if column not in present:
                    self.db.execute(f"ALTER TABLE attempts ADD COLUMN {column} TEXT")
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            self.db.close()
            raise

    def _migrate_choices(self):
        """Add the agent and model columns to `steps` and `attempts` (`R-OG-20.3`).

        Shaped on :meth:`_migrate_scope`: one write transaction, the snapshots read
        **inside** it, only the absent columns added, and a file carrying part of
        the four refused with one sentence and the connection closed. A step's pair
        and an attempt's pair are one migration because a store carrying the first
        without the second cannot answer the page's question about a past attempt,
        and the read tier never calls this.

        The refusal names no path: `R-OG-8.4` allows one sanitized sentence, so the
        operator is told which columns are half-present, not where the file is.
        """

        self.db.execute("BEGIN IMMEDIATE")
        try:
            snapshots = {
                table: {row[1] for row in self.db.execute(f"PRAGMA table_info({table})")}
                for table in ("steps", "attempts")
            }
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        for table, present in snapshots.items():
            found = present & set(CHOICE_COLUMNS)
            if found and found != set(CHOICE_COLUMNS):
                self.db.execute("ROLLBACK")
                self.db.close()
                raise WorkflowError(
                    f"The {table} table carries part of the step agent and model "
                    "columns. Restore the file from a backup, or re-create it."
                )
        try:
            for table, present in snapshots.items():
                for column in CHOICE_COLUMNS:
                    if column not in present:
                        self.db.execute(f"ALTER TABLE {table} ADD COLUMN {column} TEXT")
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            self.db.close()
            raise

    def _tables(self):
        """The user tables this file carries, as a set: never a count."""
        return {
            row[0]
            for row in self.db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
                " AND name NOT LIKE 'sqlite_%'"
            )
        }

    def _migrate_register(self):
        """Add the questions register in one write transaction (`R-A-27`).

        Additive only, statement by statement: the script-mode call is never used,
        because it commits the enclosing `BEGIN` silently and would leave a
        register no later open can detect. The snapshot is read inside the
        transaction, and a **partial** register - one or two of the three tables
        present - is refused with one sentence, the connection closed before the
        raise so the refusal surfaces as itself rather than as a transaction
        error.
        """
        self.db.execute("BEGIN IMMEDIATE")
        try:
            present = self._tables()
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        found = present & set(REGISTER_TABLES)
        if found and found != set(REGISTER_TABLES):
            self.db.execute("ROLLBACK")
            path = self.directory / "state.sqlite3"
            self.db.close()
            raise WorkflowError(
                f"{path} carries a partial questions register - {len(found)} of "
                f"{len(REGISTER_TABLES)} tables. Restore the file from a backup, "
                "or re-create it."
            )
        try:
            for statement in REGISTER_DDL:
                self.db.execute(statement)
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            # The store is unusable after a failed `__init__`, so the handle is
            # released here rather than left to the garbage collector: the file
            # must be free to be inspected, restored or deleted.
            self.db.close()
            raise

    def _migrate_phase(self):
        """Add `phase` then `phase_source` in one write transaction (§11.2, `R-A-13`).

        The `PRAGMA` snapshot is read *inside* the transaction (member 13.1), so
        two concurrent opens cannot both act on a stale set. A file carrying
        `phase_source` without `phase` is refused (member 13.3): the connection is
        closed before the raise and outside any transaction context, because a
        raise inside one would surface as a `ProgrammingError` instead of the
        refusal.
        """
        self.db.execute("BEGIN IMMEDIATE")
        try:
            present = {row[1] for row in self.db.execute("PRAGMA table_info(runs)")}
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        if "phase_source" in present and "phase" not in present:
            self.db.execute("ROLLBACK")
            path = self.directory / "state.sqlite3"
            self.db.close()
            raise WorkflowError(
                f"{path} carries phase_source without phase: the runs table is a "
                "half-migration. Restore the file from a backup, or re-create it."
            )
        try:
            if "phase" not in present:
                self.db.execute(
                    f"ALTER TABLE runs ADD COLUMN phase TEXT NOT NULL DEFAULT '{DEFAULT_PHASE}'"
                )
            if "phase_source" not in present:
                self.db.execute(
                    "ALTER TABLE runs ADD COLUMN phase_source TEXT NOT NULL DEFAULT "
                    f"'{DEFAULT_PHASE_SOURCE}' CHECK (phase_source IN ({phase_source_check()}))"
                )
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def close(self):
        self.db.close()

    @contextmanager
    def write(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._stamp_identity()
            yield

    def _stamp_identity(self):
        """Stamp `PRAGMA application_id` once, inside the caller's transaction.

        `R-A-26`: idempotent by a presence read, so a second open moves neither
        the mtime nor the digest of the file, and the stamp is written in the
        same transaction as the change it accompanies - never by a separate
        write that could commit alone.
        """
        if self.db.execute("PRAGMA application_id").fetchone()[0] == 0:
            # A PRAGMA takes no bound parameter; the operand is this module's own
            # integer constant, never a value read from anywhere.
            self.db.execute(f"PRAGMA application_id = {APPLICATION_ID}")

    def create(self, kind, request, steps, phase=None, choices=None,
               role_choices=None, roles=(), run_id=None, branch=None,
               branch_source=None, checkout=None, max_parallel=None, project=None):
        """Create a run, resolving its phase and recording why it holds it.

        `phase=None` means the operator named no phase: the declared default
        applies and `phase_source` records `default`, so no reader has to infer a
        choice from a value comparison (§11.2, `R-A-13`). The refusal is a fixed
        sentence because the old one echoed the value - 58 columns for `staging`
        and 251 for a 200-byte operand.

        ``choices`` is `R-OG-20.2`'s per-step agent and model: a map of step name to
        ``(agent, model)``, validated before any row is written so a refused value
        creates no run. The step `INSERT` names its columns: the statement was
        positional, so a new column silently shifted every later value into it
        (`RD-274`).

        ``run_id`` is minted by the caller when the request's branch is created
        first (`R-OG-21.1`): the id is the branch's suffix when a name is taken, so
        the branch cannot come after the row. It is validated before it becomes a
        file name, and ``branch``/``branch_source``/``checkout`` arrive as the
        record :func:`orchestration.delivery.create_task_branch` returned, in one
        group. A second run recording one branch is refused with one sentence: the
        index holds that, not a convention.
        """

        if phase is None:
            phase, phase_source = DEFAULT_PHASE, "default"
        elif phase in PHASES:
            phase_source = "explicit"
        else:
            raise WorkflowError("phase must be dev or prod.")
        resolved = resolve_choices(choices, [name for name, _args in steps])
        role_pairs = resolve_role_choices(role_choices, roles)
        refuse_local_role_pairs(kind, choices, role_pairs)
        # `R-OG-23.2`: refused before any row is written; recorded with the run.
        # Imported here: the module stays standard-library-only at import time, so a
        # planted copy of it (tests) loads on its own.
        from . import parallel
        try:
            limit = parallel.parse_max_parallel(max_parallel)
        except parallel.PlanError as exc:
            raise WorkflowError(str(exc)) from exc
        run_id = _validated_run_id(run_id)
        branch, branch_source = _validated_branch(branch, branch_source)
        request_hash = hashlib.sha256(f"{kind}\0{request}".encode()).hexdigest()[:16]
        try:
            with self.write():
                self.db.execute(
                    "INSERT INTO runs (id, kind, request, created, request_hash, phase,"
                    " phase_source, role_choices, branch, branch_source, checkout, max_parallel, project)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (run_id, kind, request, now(), request_hash, phase, phase_source,
                     json.dumps({role: list(pair) for role, pair in role_pairs.items()},
                                sort_keys=True) if role_pairs else None,
                     branch, branch_source, checkout if branch else None, limit, project),
                )
                self.db.executemany(
                    "INSERT INTO steps (run_id, name, ordinal, args, status, current_attempt,"
                    " agent, model) VALUES (?, ?, ?, ?, 'pending', NULL, ?, ?)",
                    [(run_id, name, ordinal, json.dumps(args),
                      *resolved.get(name, (None, None)))
                     for ordinal, (name, args) in enumerate(steps)],
                )
        except sqlite3.IntegrityError as exc:
            if "runs.branch" in str(exc) or "index 'runs_branch'" in str(exc):
                raise WorkflowError(
                    "A run already records this branch; one branch carries one run."
                ) from exc
            raise
        return run_id

    def run(self, run_id):
        run = self.db.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        if run is None:
            raise WorkflowError(f"Unknown run {run_id}.")
        return run

    def list_runs(self):
        return self.db.execute("SELECT * FROM runs ORDER BY created, id").fetchall()

    def drop_run(self, run_id):
        """Delete a run and its steps/attempts/tokens. Refuses while an attempt runs."""
        with self.write():
            row = self.db.execute("SELECT id FROM runs WHERE id = ?", (run_id,)).fetchone()
            if row is None:
                raise WorkflowError(f"Unknown run {run_id}.")
            running = self.db.execute(
                "SELECT COUNT(*) FROM attempts WHERE run_id = ? AND status = 'running'", (run_id,)
            ).fetchone()[0]
            if running:
                raise WorkflowError(f"Run {run_id} has a running attempt; stop it before dropping.")
            self.db.execute("UPDATE agents SET run_id = NULL, attempt_id = NULL WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM tokens WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM run_env WHERE run_id = ?", (run_id,))
            # §11.5 `R-A-21`: every table that references `runs(id)` - and every
            # row that names it without a foreign key, `sandboxes.run_id`
            # included - is cleared by an explicit statement inside this
            # transaction, before the referenced row, so the clearing holds
            # whatever `foreign_keys` reads. The options go before the questions
            # they belong to; the audit row is the clause's named exception and
            # outlives the run by design.
            self.db.execute("DELETE FROM question_options WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM questions WHERE run_id = ?", (run_id,))
            # `sandboxes.run_id` carries no foreign key, so the explicit statement
            # above is what keeps no row naming a run that no longer exists.
            self.db.execute("UPDATE sandboxes SET run_id = NULL WHERE run_id = ?", (run_id,))
            # steps.current_attempt REFERENCES attempts(id): break the circular
            # reference before deleting attempts, or the FK check fails.
            self.db.execute("UPDATE steps SET current_attempt = NULL WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM attempts WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM steps WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM runs WHERE id = ?", (run_id,))
        return True

    def task_put(self, run_id, task, **fields):
        """Record one task's state, creating its row on first sight (`R-OG-23.6`)."""

        allowed = {"status", "worktree", "branch", "agent", "message"}
        unknown = set(fields) - allowed
        if unknown:
            raise WorkflowError(f"Unknown task field: {sorted(unknown)[0]}.")
        with self.write():
            self.db.execute(
                "INSERT OR IGNORE INTO tasks (run_id, task, status) VALUES (?, ?, 'queued')",
                (run_id, task),
            )
            for name, value in fields.items():
                self.db.execute(f"UPDATE tasks SET {name} = ? WHERE run_id = ? AND task = ?",
                                (value, run_id, task))

    def tasks(self, run_id):
        """The run's task rows in the order they were first recorded."""

        self.run(run_id)
        return self.db.execute("SELECT * FROM tasks WHERE run_id = ? ORDER BY rowid", (run_id,)).fetchall()

    def steps(self, run_id):
        self.run(run_id)
        return self.db.execute("""
            SELECT s.*, a.thread_id, a.turn_id, a.started, a.finished, a.result
            FROM steps s LEFT JOIN attempts a ON a.id = s.current_attempt
            WHERE s.run_id = ? ORDER BY s.ordinal
        """, (run_id,)).fetchall()

    def current(self, run_id):
        return next((step for step in self.steps(run_id) if step["status"] != "passed"), None)

    def history(self, run_id, name):
        if not any(step["name"] == name for step in self.steps(run_id)):
            raise WorkflowError(f"Unknown step {name}.")
        return self.db.execute(
            "SELECT * FROM attempts WHERE run_id = ? AND step = ? ORDER BY id",
            (run_id, name),
        ).fetchall()

    def find_runs_by_request(self, kind, request):
        """v1.6 §18: runs already recorded locally for this exact request."""
        request_hash = hashlib.sha256(f"{kind}\0{request}".encode()).hexdigest()[:16]
        return [dict(row) for row in self.db.execute(
            "SELECT * FROM runs WHERE kind = ? AND request_hash = ? ORDER BY created",
            (kind, request_hash),
        ).fetchall()]

    def attempt(self, attempt_id):
        row = self.db.execute("SELECT * FROM attempts WHERE id = ?", (attempt_id,)).fetchone()
        return dict(row) if row else None

    def add_sandbox(self, name, path, base):
        with self.write():
            self.db.execute(
                "INSERT INTO sandboxes (name, path, base, created) VALUES (?, ?, ?, ?)",
                (name, str(path), base, now()),
            )

    def get_sandbox(self, name):
        row = self.db.execute("SELECT * FROM sandboxes WHERE name = ?", (name,)).fetchone()
        return dict(row) if row else None

    def list_sandboxes(self):
        return [dict(row) for row in self.db.execute(
            "SELECT * FROM sandboxes ORDER BY created DESC"
        ).fetchall()]

    def set_sandbox_agent(self, name, agent_id, run_id):
        with self.write():
            self.db.execute(
                "UPDATE sandboxes SET agent_id = ?, run_id = ? WHERE name = ?",
                (agent_id, run_id, name),
            )

    def delete_sandbox(self, name):
        with self.write():
            self.db.execute("DELETE FROM sandboxes WHERE name = ?", (name,))

    def sandbox_for_run(self, run_id):
        """The sandbox a run belongs to, or None: the console's own sandbox rows.

        A run started outside `sandbox run` has no row here, which is how the
        start call site tells a sandbox spawn from the console's own.
        """
        row = self.db.execute(
            "SELECT * FROM sandboxes WHERE run_id = ? ORDER BY created DESC LIMIT 1",
            (run_id,),
        ).fetchone()
        return dict(row) if row else None

    def grant_run_env(self, run_id, values):
        """Record the run-scoped environment grant for one run (OD-17).

        The mapping is replaced, not merged, so a re-grant cannot leave an older
        variable behind; an empty mapping clears the grant. This module keeps no
        policy about *which* variables may be granted - the spawn side refuses a
        name outside the display variable set - so the grant and the policy
        cannot drift into two copies of one concept.
        """
        self.run(run_id)  # unknown run -> WorkflowError
        for name, value in values.items():
            if not isinstance(name, str) or not name or not isinstance(value, str):
                raise WorkflowError("A run environment grant takes string names and values.")
        with self.write():
            self.db.execute("DELETE FROM run_env WHERE run_id = ?", (run_id,))
            self.db.executemany(
                "INSERT INTO run_env (run_id, name, value) VALUES (?, ?, ?)",
                [(run_id, name, value) for name, value in sorted(values.items())],
            )

    def run_env(self, run_id):
        """The run-scoped environment grant of one run, as a name -> value dict."""
        return {
            row["name"]: row["value"]
            for row in self.db.execute(
                "SELECT name, value FROM run_env WHERE run_id = ? ORDER BY name", (run_id,)
            ).fetchall()
        }

    def clear_run_env(self, run_id):
        """Delete the run-scoped grant. Returns the number of variables removed."""
        with self.write():
            return self.db.execute("DELETE FROM run_env WHERE run_id = ?", (run_id,)).rowcount

    def record_questions(self, run_id, attempt_id, questions):
        """Persist a step's open questions with their numbered options (§11.5).

        Each question's text and each option's label are masked **at write**
        through the one mask of the tree (`R-A-23`, §16.8 `R-A-03`), so the store
        never holds a shaped secret in the clear and no reader has to remember to
        mask a column. The endorsement is data - the one-based ordinal of the
        endorsed option, or `None` - and the store holds at most one per question
        by its partial unique index, so a second marker cannot be written.
        `R-A-25`'s unmarked state is the case where no ordinal is given.

        The whole write is one transaction: a failure leaves no question row and
        no option row, never a half-question whose options are missing.
        """
        from .transcripts import redact  # lazy: `transcripts` imports this module

        self.run(run_id)  # unknown run -> WorkflowError
        prepared = []
        for ordinal, item in enumerate(questions, 1):
            text = redact(str(item.get("question", "")))
            labels = [redact(str(choice)) for choice in item.get("choices") or ()]
            endorsed = item.get("recommended")
            if endorsed is not None:
                if not labels:
                    raise WorkflowError(
                        "A question with no options cannot carry a recommendation."
                    )
                if not isinstance(endorsed, int) or not 1 <= endorsed <= len(labels):
                    raise WorkflowError(
                        f"The recommended option of question {ordinal} must be one of "
                        f"its {len(labels)} options."
                    )
            prepared.append((ordinal, text, labels, endorsed))
        created = now()
        with self.write():
            for ordinal, text, labels, endorsed in prepared:
                # `R-OG-55.1`: a step run again must not reopen a question the operator
                # answered or that was withdrawn - only an open row is rewritten.
                existing = self.db.execute(
                    "SELECT state FROM questions WHERE run_id = ? AND attempt_id = ? AND ordinal = ?",
                    (run_id, attempt_id, ordinal),
                ).fetchone()
                if existing is not None and existing["state"] != "open":
                    continue
                self.db.execute(
                    "INSERT OR REPLACE INTO questions"
                    " (run_id, attempt_id, ordinal, text, state, created)"
                    " VALUES (?, ?, ?, ?, 'open', ?)",
                    (run_id, attempt_id, ordinal, text, created),
                )
                self.db.execute(
                    "DELETE FROM question_options"
                    " WHERE run_id = ? AND attempt_id = ? AND ordinal = ?",
                    (run_id, attempt_id, ordinal),
                )
                self.db.executemany(
                    "INSERT INTO question_options"
                    " (run_id, attempt_id, ordinal, option_ordinal, label, recommended)"
                    " VALUES (?, ?, ?, ?, ?, ?)",
                    [
                        (run_id, attempt_id, ordinal, index, label,
                         1 if index == endorsed else 0)
                        for index, label in enumerate(labels, 1)
                    ],
                )
        return len(prepared)

    def questions(self, run_id):
        """The run's open questions, each with its options in ordinal order."""
        self.run(run_id)
        rows = self.db.execute(
            "SELECT * FROM questions WHERE run_id = ? AND state = 'open'"
            " ORDER BY attempt_id, ordinal",
            (run_id,),
        ).fetchall()
        questions = []
        for row in rows:
            options = self.db.execute(
                "SELECT option_ordinal, label, recommended FROM question_options"
                " WHERE run_id = ? AND attempt_id = ? AND ordinal = ?"
                " ORDER BY option_ordinal",
                (row["run_id"], row["attempt_id"], row["ordinal"]),
            ).fetchall()
            questions.append({"question": dict(row), "options": [dict(option) for option in options]})
        return questions

    def _question_row(self, run_id, attempt_id, ordinal):
        row = self.db.execute(
            "SELECT * FROM questions WHERE run_id = ? AND attempt_id = ? AND ordinal = ?",
            (run_id, attempt_id, ordinal),
        ).fetchone()
        if row is None:
            raise WorkflowError("Unknown question.")
        return row

    def launched_answers(self):
        """The ``run/attempt/ordinal`` references the `launch-bugfix` audit rows name (`R-OG-56.3`)."""

        return launched_answer_refs(self.db)

    def answer_in_transaction(self, run_id, attempt_id, ordinal, choice, text, actor="operator"):
        """Record or change one answer (`R-OG-56.1`), inside the caller's transaction.

        The answer is a chosen option, a text, or both; the text is masked **at
        write** like every other free text of the store. An answer already
        launched is refused: it is part of a specification and is not changed.
        """

        from .transcripts import redact  # lazy: `transcripts` imports this module

        row = self._question_row(run_id, attempt_id, ordinal)
        ref = answer_ref(run_id, attempt_id, ordinal)
        if row["state"] == "withdrawn":
            raise WorkflowError("This question was withdrawn.")
        if ref in self.launched_answers():
            raise WorkflowError("This answer was already launched.")
        options = self.db.execute(
            "SELECT option_ordinal FROM question_options WHERE run_id = ? AND attempt_id = ?"
            " AND ordinal = ?", (run_id, attempt_id, ordinal)).fetchall()
        if choice is not None and (
                isinstance(choice, bool) or not isinstance(choice, int)
                or choice not in {option["option_ordinal"] for option in options}):
            raise WorkflowError("The choice is not one of the options of this question.")
        if text is not None and not isinstance(text, str):
            raise WorkflowError("The answer text must be text.")
        text = redact((text or "").strip())
        if len(text.encode("utf-8")) > ANSWER_TEXT_LIMIT:
            raise WorkflowError("The answer text is too long.")
        if choice is None and not text:
            raise WorkflowError("Choose an option or write a text.")
        self.db.execute(
            "UPDATE questions SET state = 'answered', answered_at = ?, answered_by = ?, answer = ?"
            " WHERE run_id = ? AND attempt_id = ? AND ordinal = ?",
            (now(), actor, json.dumps({"choice": choice, "text": text}, ensure_ascii=False),
             run_id, attempt_id, ordinal),
        )

    def unanswer_in_transaction(self, run_id, attempt_id, ordinal):
        """Remove an answer that is not launched yet: the question is open again (`R-OG-56.1`)."""

        row = self._question_row(run_id, attempt_id, ordinal)
        if row["state"] != "answered":
            raise WorkflowError("This question has no answer to remove.")
        if answer_ref(run_id, attempt_id, ordinal) in self.launched_answers():
            raise WorkflowError("This answer was already launched.")
        self.db.execute(
            "UPDATE questions SET state = 'open', answered_at = NULL, answered_by = NULL,"
            " answer = NULL WHERE run_id = ? AND attempt_id = ? AND ordinal = ?",
            (run_id, attempt_id, ordinal),
        )

    def pending_answers(self):
        """Answered questions no `launch-bugfix` row names yet, oldest first (`R-OG-56.2`).

        The one reader behind the page and the launch, so the list the operator saw
        is the list the launch takes. The read-only opener reads the same rows through
        :func:`pending_answer_rows`.
        """

        return pending_answer_rows(self.db)

    def pending_findings(self):
        """The kept findings of consultations no launch has taken yet (`R-OG-59.4`)."""

        from . import consult

        return consult.pending_findings(self.db)

    def lock(self, run_id):
        self.run(run_id)
        return worker_lock(self.directory / f"{run_id}.lock")

    def consultation_lock(self, consult_id):
        """The lock a consultation's own process holds while it runs (`R-OG-79.3`)."""

        if not re.fullmatch(r"[0-9a-f]{1,64}", str(consult_id)):
            raise WorkflowError("This is not a consultation id.")
        return worker_lock(self.directory / f"consult-{consult_id}.lock")

    def stop(self, run_id):
        """Pause a run, and close an attempt no worker holds (`R-OG-16.5`).

        One transaction: the pause, then - when the current attempt's worker is
        gone - the attempt and its step are finished as `stopped`, so a stop on a
        workerless run closes it in the same request and `drop` is never blocked by
        a dead worker. The decision is the heartbeat, the same predicate the read
        tier uses (`R-OG-16.4`, `R-OG-16.5`): a beating worker, of this family or
        another, keeps its attempt and observes the pause itself.
        """

        with self.write():
            self.stop_in_transaction(run_id)

    def stop_in_transaction(self, run_id):
        """The pause and the orphan close, for a caller that owns the transaction.

        `R-OG-16.5` asks for the stop and its `audit` row in one transaction, and
        `R-OG-14.1` for the mutation to be atomic with the token it spends, so the
        service calls this inside its own `write()` rather than opening a second.
        """

        self._stop(run_id)
        step = self.current(run_id)
        if step is not None and step["status"] == "running":
            attempt = self.attempt(step["current_attempt"])
            if not self._worker_is_live(attempt):
                self._finish(run_id, step["current_attempt"], "stopped",
                             "Stop requested; no active worker holds the run.")

    def _worker_is_live(self, attempt):
        """``True`` while the attempt's recorded worker is still beating.

        One predicate for both families: an own-family worker and another
        operating system's worker are equally live while their heartbeat is within
        :data:`HEARTBEAT_GRACE_SECONDS`. An owner-less or never-beaten row is not
        live, so a v2.4.0-shaped store still recovers (`R-OG-16.4`).
        """

        if attempt is None:
            return False
        stamp = attempt["heartbeat"] if "heartbeat" in attempt.keys() else None
        return heartbeat_is_fresh(stamp)

    def _stop(self, run_id):
        if self.current(run_id) is None:
            raise WorkflowError("This run has already completed.")
        self.db.execute("UPDATE runs SET paused = 1 WHERE id = ?", (run_id,))

    def fail(self, run_id):
        """Mark a run failed (`R-OG-57`), in one transaction.

        The current step and its attempt close as `failed`, the open questions of
        the run are withdrawn and the usage-wait marker is cleared, so the state
        word reads `failed` and no count keeps the run as waiting or running.
        """

        with self.write():
            self.fail_in_transaction(run_id)

    def fail_in_transaction(self, run_id):
        """The mark of :meth:`fail`, for a caller that owns the transaction.

        A run with a live attempt is refused (`R-OG-57.2`): stop it first. A run
        that is already plainly failed (no wait marker, no open question) is
        refused too, so a second mark writes nothing.
        """

        step = self.current(run_id)
        if step is None:
            raise WorkflowError("This run has already completed.")
        if step["status"] == "running" and self._worker_is_live(self.attempt(step["current_attempt"])):
            raise WorkflowError("This run has a live attempt: stop it first.")
        run = self.run(run_id)
        open_questions = self.db.execute(
            "SELECT COUNT(*) FROM questions WHERE run_id = ? AND state = 'open'", (run_id,)
        ).fetchone()[0]
        waiting = "resume_at" in run.keys() and run["resume_at"]
        if step["status"] == "failed" and not waiting and not open_questions and not run["paused"]:
            raise WorkflowError("This run is already failed.")
        note = "Marked failed by the operator."
        if step["current_attempt"] is not None and step["status"] in ("running", "uncertain", "stopped"):
            self._finish(run_id, step["current_attempt"], "failed", note)
        elif step["status"] != "failed":
            attempt_id = self._new_attempt(step, "failed")
            self.db.execute(
                "UPDATE attempts SET finished = ?, result = ? WHERE id = ?",
                (now(), note, attempt_id),
            )
        self.db.execute("UPDATE runs SET paused = 0 WHERE id = ?", (run_id,))
        if "resume_at" in run.keys():
            self.db.execute("UPDATE runs SET resume_at = NULL WHERE id = ?", (run_id,))
        self.db.execute(
            "UPDATE questions SET state = 'withdrawn' WHERE run_id = ? AND state = 'open'",
            (run_id,),
        )

    def set_waiting(self, run_id, when):
        """Record that the run waits on a usage limit until ``when`` (`R-OG-50.4`)."""

        stamp = when.astimezone(timezone.utc).isoformat(timespec="seconds")
        with self.write():
            self.run(run_id)
            self.db.execute("UPDATE runs SET resume_at = ? WHERE id = ?", (stamp, run_id))

    def clear_waiting(self, run_id):
        with self.write():
            self.db.execute("UPDATE runs SET resume_at = NULL WHERE id = ?", (run_id,))

    def set_delivery_error(self, run_id, message):
        """Record a failed delivery on the run (`R-OG-83.2`); the state word derives
        `delivery failed` from it. ``message`` is a coded, sanitized reason."""

        with self.write():
            self.run(run_id)
            # `R-OG-85.2`: the reason may run over several lines; the last line may carry
            # the waiting commit, which the cut must never drop. A long reason loses whole
            # lines, so a command is never cut in half (`R-OG-98.2`).
            reason, mark, waiting = str(message).rpartition("\nwaiting commit: ")
            if not mark:
                reason, waiting = waiting, ""
            if len(reason) > 500:
                head = reason[:501]
                reason = head.rsplit("\n", 1)[0] if "\n" in head else reason[:500]
            stored = reason + (mark + waiting[:80] if mark else "")
            self.db.execute("UPDATE runs SET delivery_error = ? WHERE id = ?",
                            (stored, run_id))

    def clear_delivery_error(self, run_id):
        """Clear a recorded delivery error after a successful retry (`R-OG-83.4`)."""

        with self.write():
            self.db.execute("UPDATE runs SET delivery_error = NULL WHERE id = ?", (run_id,))

    def run_id_by_branch(self, branch, checkout=None):
        """The id of the run that records this branch, or ``None`` (`R-OG-21.1`).

        The manual `deliver` command uses it to mark and clear the delivery
        error of the run whose task branch this checkout is on. With ``checkout``
        only a run of that checkout (or one that recorded none) answers, so a
        same-named branch of another project is never taken for it (`R-OG-88.3`).
        """

        if checkout is None:
            row = self.db.execute("SELECT id FROM runs WHERE branch = ?", (branch,)).fetchone()
        else:
            row = self.db.execute(
                "SELECT id FROM runs WHERE branch = ? AND (checkout = ? OR checkout IS NULL)",
                (branch, str(checkout))).fetchone()
        return row[0] if row else None

    def resume(self, run_id):
        with self.write():
            self._resume(run_id)

    def _resume(self, run_id):
        current = self.current(run_id)
        if current is None or not self.run(run_id)["paused"]:
            raise WorkflowError("This run is not stopped.")
        if current["status"] in ("failed", "uncertain"):
            raise WorkflowError(f"Use retry for the {current['status']} step {current['name']}.")
        self.db.execute("UPDATE runs SET paused = 0 WHERE id = ?", (run_id,))

    def approve(self, run_id):
        with self.write():
            step = self.current(run_id)
            if step is None or step["name"] != "approval" or step["status"] != "pending":
                raise WorkflowError("A reviewed plan must be awaiting approval.")
            attempt_id = self._new_attempt(step, "passed")
            self.db.execute(
                "UPDATE attempts SET finished = ?, result = ? WHERE id = ?",
                (now(), "The operator approved the reviewed plan.", attempt_id),
            )

    def _new_attempt(self, step, status):
        """One attempt of ``step``, carrying the pair the step was created with.

        The pair is **snapshotted** here (`R-OG-20.3`) rather than joined from
        `steps` when the page is served: a retry creates a new attempt from the
        same step row, so the snapshot is what makes "a retried step keeps its
        model" true even after a later write moved the step's own columns, and an
        attempt that ran before the pair existed answers `not recorded` instead of
        borrowing a choice it never had.
        """

        # `R-OG-40.1`: the agent that ran the attempt is the step's own choice, else
        # the run's agent; a run with no agent kind leaves it for `record_agent`.
        agent = step["agent"] if "agent" in step.keys() else None
        if not agent:
            run = self.db.execute("SELECT kind FROM runs WHERE id = ?", (step["run_id"],)).fetchone()
            agent = run["kind"] if run is not None and run["kind"] in RUN_AGENT_KINDS else None
        attempt_id = self.db.execute(
            "INSERT INTO attempts (run_id, step, status, started, agent, model)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (step["run_id"], step["name"], status, now(),
             agent,
             step["model"] if "model" in step.keys() else None),
        ).lastrowid
        self.db.execute(
            "UPDATE steps SET status = ?, current_attempt = ? WHERE run_id = ? AND name = ?",
            (status, attempt_id, step["run_id"], step["name"]),
        )
        return attempt_id

    def claim(self, run_id):
        with self.write():
            if self.run(run_id)["paused"]:
                return None
            step = self.current(run_id)
            if (
                step is None or step["name"] == "approval"
                or step["status"] not in ("pending", "stopped")
            ):
                return None
            attempt_id = self._new_attempt(step, "running")
            self.db.execute(
                "UPDATE attempts SET owner = ?, heartbeat = ? WHERE id = ?",
                (owner_token(), now(), attempt_id),
            )
            return step, attempt_id

    def heartbeat(self, attempt_id):
        """Record that the attempt's worker is alive (`RD-275`). Nothing else moves."""

        with self.write():
            self.db.execute(
                "UPDATE attempts SET heartbeat = ? WHERE id = ?", (now(), attempt_id)
            )

    def _foreign_and_fresh(self, row):
        """``True`` when another OS family recorded this attempt and is still beating.

        A running attempt whose owner names another family and whose heartbeat is
        within :data:`HEARTBEAT_GRACE_SECONDS` is **not** this reader's to finish
        (`R-OG-16.4`). An owner-less row - every row a v2.4.0 store carries - is
        never protected, so a legacy attempt still recovers.
        """

        if row is None:
            return False
        family = owner_family(row["owner"] if "owner" in row.keys() else None)
        if family is None or family == os_family():
            return False
        stamp = row["heartbeat"] if "heartbeat" in row.keys() else None
        return heartbeat_is_fresh(stamp)

    def record_context(self, attempt_id, thread_id, turn_id=None):
        with self.write():
            self.db.execute(
                "UPDATE attempts SET thread_id = ?, turn_id = ? WHERE id = ?",
                (thread_id, turn_id, attempt_id),
            )

    def record_agent(self, attempt_id, agent):
        """Record the agent that ran an attempt when none was recorded (`R-OG-40.1`)."""

        if not isinstance(agent, str) or not agent:
            return
        with self.write():
            self.db.execute(
                "UPDATE attempts SET agent = ? WHERE id = ? AND (agent IS NULL OR agent = '')",
                (agent, attempt_id),
            )

    def record_interface(self, attempt_id, interface, model_resolved=None):
        """Record how an attempt was driven and which model served it (`R-OG-32.2`).

        Both values are short printable phrases: one that looks like an account
        (carries an ``@``) or anything else outside :data:`INTERFACE_VALUE` is
        refused with one sentence that echoes nothing, so a reply can never put an
        identity into the store.
        """

        for value in (interface, model_resolved):
            if value is not None and not (isinstance(value, str) and INTERFACE_VALUE.match(value)):
                raise WorkflowError("The recorded interface or model is not a plain phrase.")
        with self.write():
            self.db.execute(
                "UPDATE attempts SET interface = ?, model_resolved = ? WHERE id = ?",
                (interface, model_resolved, attempt_id),
            )

    def _finish(self, run_id, attempt_id, status, result):
        self.db.execute(
            "UPDATE attempts SET status = ?, finished = ?, result = ? WHERE id = ?",
            (status, now(), result, attempt_id),
        )
        self.db.execute(
            "UPDATE steps SET status = ? WHERE run_id = ? AND current_attempt = ?",
            (status, run_id, attempt_id),
        )
        if status in ("stopped", "uncertain"):
            self.db.execute("UPDATE runs SET paused = 1 WHERE id = ?", (run_id,))
        if self.current(run_id) is None:
            # The run has ended, so its run-scoped environment grant ends with
            # it: nothing is left for a later attempt or a later worker to read.
            self.db.execute("DELETE FROM run_env WHERE run_id = ?", (run_id,))

    def annotate_result(self, attempt_id, result):
        """Replace a finished attempt's result text, for the identical-failure stop (`R-OG-95.3`)."""

        with self.write():
            self.db.execute("UPDATE attempts SET result = ? WHERE id = ?", (result, attempt_id))

    def finish(self, run_id, attempt_id, status, result):
        with self.write():
            self._finish(run_id, attempt_id, status, result)

    def recover(self, run_id):
        """Call only with the worker lock held. A running record has lost its worker.

        Except when another operating system recorded the attempt and is still
        beating: the two families share no `worker_lock`, so holding this one says
        nothing about the other system's worker (`R-OG-16.4`, `RD-275`).
        """

        with self.write():
            step = self.current(run_id)
            if step is not None and step["status"] == "running":
                attempt = self.attempt(step["current_attempt"])
                if self._foreign_and_fresh(attempt):
                    return
                self._finish(
                    run_id, step["current_attempt"], "uncertain",
                    "The worker exited before recording a final state. Check for partial work.",
                )

    def upsert_agent(self, *, id, kind, pid, ppid, command, workspace=None, endpoint=None,
                     started=None, managed=0, source, run_id=None, attempt_id=None):
        """Upsert an agent row keyed on pid; a console-run row is never downgraded."""
        row = None
        if pid is not None:
            row = self.db.execute("SELECT * FROM agents WHERE pid = ?", (pid,)).fetchone()
        timestamp = now()
        if row is None:
            agent_id = id or uuid4().hex[:12]
            self.db.execute(
                "INSERT INTO agents (id, kind, pid, ppid, command, workspace, endpoint, started,"
                " managed, source, run_id, attempt_id, first_seen, last_seen)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (agent_id, kind, pid, ppid, command, workspace, endpoint, started,
                 managed, source, run_id, attempt_id, timestamp, timestamp),
            )
            return agent_id, True
        self.db.execute(
            "UPDATE agents SET kind = ?, ppid = ?, command = ?, started = ?, last_seen = ?,"
            " managed = MAX(managed, ?), source = ?, run_id = COALESCE(run_id, ?),"
            " attempt_id = COALESCE(attempt_id, ?), endpoint = COALESCE(?, endpoint) WHERE id = ?",
            (kind, ppid, command, started, timestamp, managed,
             source if row["source"] != "console-run" else row["source"],
             run_id, attempt_id, endpoint, row["id"]),
        )
        return row["id"], False

    def get_agent(self, agent_id):
        return self.db.execute("SELECT * FROM agents WHERE id = ?", (agent_id,)).fetchone()

    def list_agents(self):
        return self.db.execute(
            "SELECT * FROM agents ORDER BY managed DESC, last_seen DESC, id"
        ).fetchall()

    def clear_unseen_agents(self, seen_pids):
        """Mark process-scan rows whose pid disappeared as not running. Returns the count."""
        gone = 0
        rows = self.db.execute(
            "SELECT id, pid FROM agents WHERE pid IS NOT NULL AND source != 'console-run'"
        ).fetchall()
        for row in rows:
            if row["pid"] not in seen_pids:
                self.db.execute("UPDATE agents SET pid = NULL WHERE id = ?", (row["id"],))
                gone += 1
        return gone

    def prune_dead_agents(self):
        """Delete registry rows with no live pid. Returns the count."""
        cur = self.db.execute("DELETE FROM agents WHERE pid IS NULL")
        return cur.rowcount

    def register_worker_agent(self, run_id, attempt_id, pid, command, endpoint=None,
                              kind="codex-app-server", workspace=None):
        """command is the masked display argv; endpoint is the exact spawn argv (JSON list)."""
        with self.write():
            # One console-run row per run: reuse it for each new worker process.
            row = self.db.execute(
                "SELECT id FROM agents WHERE source = 'console-run' AND run_id = ?"
                " ORDER BY last_seen DESC LIMIT 1",
                (run_id,),
            ).fetchone()
            if row is not None:
                self.db.execute(
                    "UPDATE agents SET pid = ?, command = ?, attempt_id = ?, last_seen = ?,"
                    " kind = ?, endpoint = COALESCE(?, endpoint),"
                    " workspace = COALESCE(?, workspace) WHERE id = ?",
                    (pid, command, attempt_id, now(), kind, endpoint, workspace, row["id"]),
                )
                return row["id"]
            agent_id, _ = self.upsert_agent(
                id=None, kind=kind, pid=pid, ppid=None, command=command,
                endpoint=endpoint, managed=1, source="console-run", run_id=run_id, attempt_id=attempt_id,
                workspace=workspace,
            )
            return agent_id

    def clear_worker_agent(self, agent_id):
        with self.write():
            self.db.execute("UPDATE agents SET pid = NULL WHERE id = ?", (agent_id,))

    def retry(self, run_id, name, acknowledge_uncertain):
        with self.write():
            self._retry(run_id, name, acknowledge_uncertain)

    def _retry(self, run_id, name, acknowledge_uncertain):
        run = self.run(run_id)
        selected = next((step for step in self.steps(run_id) if step["name"] == name), None)
        if selected is None or name == "approval" or selected["status"] == "pending":
            raise WorkflowError("Choose a step that has already been attempted.")
        current = self.current(run_id)
        if (
            current is not None and current["status"] == "uncertain"
        ) and not acknowledge_uncertain:
            raise WorkflowError(
                "Check for partial effects, then use retry with --acknowledge-uncertain."
            )
        if current is not None and selected["ordinal"] > current["ordinal"]:
            raise WorkflowError("Complete the earlier step before retrying this step.")
        self.db.execute(
            "UPDATE steps SET status = 'pending', current_attempt = NULL "
            "WHERE run_id = ? AND ordinal >= ?",
            (run_id, selected["ordinal"]),
        )
        self.db.execute("UPDATE runs SET paused = 0 WHERE id = ?", (run_id,))

    #: `R-OG-91.2`: the only step statuses whose agent and model may change. A step
    #: that is running, passed or uncertain keeps the pair it ran with.
    CHOICE_CHANGE_STATUSES = ("failed", "pending")
    #: `R-OG-99`: an uncertain step may change too, but only when the operator acknowledges that it
    #: may have partly run (`--acknowledge-uncertain`); never automatically.
    UNCERTAIN_CHOICE_REFUSAL = (
        "The step {name} is uncertain: it may have partly run, and changing its agent and model will not "
        "undo what it already did. Check for partial effects, then repeat the change with "
        "--acknowledge-uncertain (acknowledge_uncertain: true on the page).")
    CHOICE_MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+\-]{0,127}$")

    def set_step_choice_in_transaction(self, run_id, name, agent, model, acknowledge_uncertain=False):
        """Change a step's agent and model **inside the caller's** transaction (`R-OG-91.1`).

        Allowed only for a step that is failed or pending (a stopped run's step is
        one of those) and never while an attempt of it runs (`R-OG-91.2`); every
        refusal is one sentence and changes nothing. ``agent`` or ``model`` may be
        ``None`` to keep the recorded one. Returns ``(old, new)`` as ``(agent, model)``
        pairs. The caller writes the audit row.
        """

        from .backends import AGENT_KINDS  # lazy: backends imports this module's neighbours

        self.run(run_id)
        step = next((row for row in self.steps(run_id) if row["name"] == name), None)
        if step is None or name == "approval":
            raise WorkflowError("Unknown step: this step has no agent and model to change.")
        if agent is None and model is None:
            raise WorkflowError("Give --agent, --model or both.")
        if agent is not None and agent not in AGENT_KINDS:
            raise WorkflowError(f"Unknown agent {agent}; choose one of " + ", ".join(AGENT_KINDS) + ".")
        if model is not None and not self.CHOICE_MODEL_RE.match(model):
            raise WorkflowError("The model name is not valid: letters, digits and . _ : / @ + - only.")
        live = self.db.execute(
            "SELECT 1 FROM attempts WHERE run_id = ? AND step = ? AND status = 'running'",
            (run_id, name)).fetchone()
        if step["status"] == "running" or live is not None:
            raise WorkflowError(f"The step {name} is running; stop the run before changing its agent and model.")
        if step["status"] == "uncertain" and not live:
            if acknowledge_uncertain is not True:
                raise WorkflowError(self.UNCERTAIN_CHOICE_REFUSAL.format(name=name))
        elif step["status"] not in self.CHOICE_CHANGE_STATUSES:
            raise WorkflowError(
                f"The step {name} is {step['status']}; only a failed, stopped or pending step can change "
                "its agent and model.")
        old = (step["agent"], step["model"])
        new = (agent if agent is not None else old[0], model if model is not None else old[1])
        self.db.execute("UPDATE steps SET agent = ?, model = ? WHERE run_id = ? AND name = ?",
                        (new[0], new[1], run_id, name))
        return old, new

    @staticmethod
    def choice_outcome(step, old, new, acknowledged=False):
        """The audit outcome of a change: the step and both pairs, never a secret."""

        def pair(value):
            return f"{value[0] or 'none'}/{value[1] or 'none'}"

        suffix = "; acknowledged partial effects" if acknowledged else ""
        return f"ok: {step} {pair(old)} -> {pair(new)}{suffix}"

    def set_step_choice(self, run_id, name, agent, model, actor="cli", acknowledge_uncertain=False):
        """:meth:`set_step_choice_in_transaction` plus its audit row, as one transaction."""

        with self.write():
            old, new = self.set_step_choice_in_transaction(
                run_id, name, agent, model, acknowledge_uncertain=acknowledge_uncertain)
            step = next(row for row in self.steps(run_id) if row["name"] == name)
            self.audit(action="control:choose",
                       outcome=self.choice_outcome(
                           name, old, new, acknowledged=acknowledge_uncertain is True and step["status"] == "uncertain"),
                       run_id=run_id, actor=actor)
        return old, new

    def running_attempt_ids(self):
        return {row["id"] for row in self.db.execute(
            "SELECT id FROM attempts WHERE status = 'running'"
        ).fetchall()}

    def issue_token(self, run_id, action, step=None, ttl=300, acknowledged=False):
        """Create a one-time action token; stores only its sha256 hash. Returns the raw token."""
        self.run(run_id)  # unknown run -> WorkflowError
        token = secrets.token_urlsafe(32)
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        expires = (datetime.now(timezone.utc) + timedelta(seconds=ttl)).isoformat(timespec="seconds")
        with self.write():
            self.db.execute(
                "INSERT INTO tokens (id, run_id, action, step, acknowledged, created, expires, used)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, 0)",
                (digest, run_id, action, step, 1 if acknowledged else 0, now(), expires),
            )
        return token

    def consume_token(self, token, run_id, action, step=None):
        """Validate and apply a one-time token atomically in one write transaction."""
        with self.write():
            return self.consume_token_in_transaction(token, run_id, action, step=step)

    def consume_token_in_transaction(self, token, run_id, action, step=None):
        """The same validation and spend, **inside the caller's** transaction.

        `R-OG-14.1` needs the mutation, the token spend and the audit row in one
        transaction of the one write service, so the service opens it and calls
        this. :meth:`consume_token` is the two-line wrapper that opens its own, so
        there is one implementation of the discipline and not two.
        """

        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        row = self.db.execute("SELECT * FROM tokens WHERE id = ?", (digest,)).fetchone()
        if (
            row is None or row["used"] or row["expires"] <= now()
            or row["run_id"] != run_id or row["action"] != action or row["step"] != step
        ):
            raise WorkflowError("Invalid, expired, used, or mismatched token.")
        if action == "stop":
            self._stop(run_id)
        elif action == "resume":
            self._resume(run_id)
        elif action == "retry":
            self._retry(run_id, row["step"], bool(row["acknowledged"]))
        elif action == "fail":
            self.fail_in_transaction(run_id)
        elif action in ("answer", "unanswer"):
            pass  # the caller applies the mutation in this transaction, with its operands
        else:
            raise WorkflowError(f"Unknown token action {action!r}.")
        self.db.execute("UPDATE tokens SET used = 1 WHERE id = ?", (digest,))
        return f"{action} applied to run {run_id}."

    def audit(self, *, action, outcome, run_id=None, question_ref=None, actor=None,
              prefix=None):
        """Write one `audit` row **inside the caller's** transaction (`R-OG-14.1`).

        Only the write service calls this, and only inside the transaction that
        carries the mutation and the token spend, so an injected failure leaves
        neither the row nor the mutation nor the spend. `prefix` is
        :func:`token_prefix`'s eight characters and never a token.
        """

        self.db.execute(
            "INSERT INTO audit (recorded, action, run_id, question_ref, actor,"
            " token_prefix, outcome) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (now(), action, run_id, question_ref, actor, prefix, outcome),
        )

    def issue_sandbox_token(self, name, action, ttl=300, *, phase=None):
        """One-time token for a mutating MCP sandbox tool (v1.7, §9.4 gate).

        The tokens.run_id column is NOT NULL, so the sandbox scope is encoded
        as `sandbox:<name>`; only the sha256 hash of the token is stored. Since
        v1.17 a `sandbox_run` token also binds the phase in `tokens.step`, which
        is NULL for every other sandbox action: the operand is required for that
        one action and forbidden for the others (§11.2, `R-A-14`).
        """
        if action not in SANDBOX_TOKEN_ACTIONS:
            raise WorkflowError(f"Unknown sandbox token action {action!r}.")
        if action == "sandbox_run":
            if phase not in PHASES:
                raise WorkflowError("phase must be dev or prod.")
        elif phase is not None:
            raise WorkflowError("--phase is required for sandbox_run and forbidden otherwise.")
        token = secrets.token_urlsafe(32)
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        expires = (datetime.now(timezone.utc) + timedelta(seconds=ttl)).isoformat(timespec="seconds")
        with self.write():
            self.db.execute(
                "INSERT INTO tokens (id, run_id, action, step, acknowledged, created, expires, used)"
                " VALUES (?, ?, ?, ?, 0, ?, ?, 0)",
                (digest, f"sandbox:{name}", action,
                 phase if action == "sandbox_run" else None, now(), expires),
            )
        return token

    def consume_sandbox_token(self, token, action, name, *, phase=None):
        """Validate and mark used a sandbox token atomically in one write transaction.

        The mutating sandbox action itself (git worktree / ACP spawn) cannot run
        inside the sqlite transaction, so the MCP layer consumes the token first
        (single-use, fail-closed) and then applies the action; a reused, expired,
        or mismatched token is refused and changes nothing.

        One refusal is not like the others (§11.2, `R-A-14`; `D-36`): a phase that
        differs from the one the token was issued for **spends** the token. The
        `used = 1` write commits before the refusal is raised - a raise inside the
        transaction would roll the spend back - so the run is not created and the
        same token cannot be retried on the other value. `tokens.used = 1`
        therefore means "consumed by a matching call or spent by a refused phase
        mismatch", and no column separates the two (`DB-18`).
        """
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        mismatch = False
        with self.write():
            row = self.db.execute("SELECT * FROM tokens WHERE id = ?", (digest,)).fetchone()
            if (
                row is None or row["used"] or row["expires"] <= now()
                or row["run_id"] != f"sandbox:{name}" or row["action"] != action
            ):
                raise WorkflowError("Invalid, expired, used, or mismatched token.")
            if action == "sandbox_run" and row["step"] != phase:
                mismatch = True
            self.db.execute("UPDATE tokens SET used = 1 WHERE id = ?", (digest,))
        if mismatch:
            raise WorkflowError("--phase does not match the token issued for this sandbox run.")
        return f"{action} token consumed for sandbox {name}."


class Heartbeat:
    """Record that an attempt's worker is alive, once per :data:`HEARTBEAT_SECONDS`.

    `R-OG-16.4` is a claim a worker keeps, not a stamp it leaves once: the owner
    written at :meth:`Store.claim` says *who* runs the attempt, and this thread is
    what keeps saying so. Without it the stamp stays at the claim time and every
    reader - this family's `recover`, the other family's `stop` - finishes a
    worker that is still running as soon as :data:`HEARTBEAT_GRACE_SECONDS` has
    passed. `RF-4` is that gap: `Store.heartbeat` existed and nothing called it.

    One daemon thread, one :class:`Store` of its own: a SQLite connection is not
    shared between threads, so the beat opens its own and closes it again, writing
    nothing but the stamp. The first beat is written by :meth:`start` rather than
    by the first interval, so a short attempt is stamped at least once.

    A failure to beat is recorded in :attr:`error` and never raised: a beat that
    cannot be written must not fail the step it was watching.
    """

    def __init__(self, directory, attempt_id, interval=HEARTBEAT_SECONDS):
        self.directory = Path(directory)
        self.attempt_id = attempt_id
        self.interval = interval
        self.stopped = threading.Event()
        self.error = None
        self.thread = threading.Thread(
            target=self._beat, name="acpgen-heartbeat", daemon=True
        )

    def start(self):
        self.beat_once()
        self.thread.start()
        return self

    def beat_once(self):
        """Write one stamp, or record why it could not be written."""

        store = Store(self.directory)
        try:
            store.heartbeat(self.attempt_id)
        except (WorkflowError, sqlite3.Error) as exc:
            self.error = str(exc)
        finally:
            store.close()

    def _beat(self):
        while not self.stopped.wait(self.interval):
            self.beat_once()

    def stop(self):
        self.stopped.set()
        if self.thread.is_alive() and self.thread is not threading.current_thread():
            self.thread.join(HEARTBEAT_STOP_SECONDS)

    def __enter__(self):
        return self.start()

    def __exit__(self, *exception):
        self.stop()
        return False
