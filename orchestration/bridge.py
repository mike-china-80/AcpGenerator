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
import json
import os
import socket
import stat
import struct
import subprocess
import sys
import threading
from contextlib import ExitStack
from pathlib import Path

from .state import Store, WorkflowError, token_prefix
from .web import gate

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
#: How often the accept loop looks at its stop event.
ACCEPT_TIMEOUT_SECONDS = 0.5
#: The longest a liveness probe waits for a connection to answer.
PROBE_TIMEOUT_SECONDS = 0.25

#: The console store file: its absence, or a file this service cannot read as a
#: console store, is what `state_refusal` answers (`RS-127`).
STATE_FILE_NAME = "state.sqlite3"

#: The three actions the served tier may ask for (`R-OG-10.6`).
ACTIONS = ("control", "rotate", "launch")

#: The three verbs run control admits (`R-OG-14.3`).
CONTROL_VERBS = ("stop", "resume", "retry")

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

CODES = (
    OK, DECLINED, NO_STATE, BUSY, RUNNING_ATTEMPTS, UNKNOWN_RUN, UNKNOWN_STEP,
    BAD_REQUEST, BAD_PHASE, PATH_OUTSIDE_SPEC, TOO_LARGE, INTERNAL,
)

#: One request line, one reply line, both bounded.
MAX_REQUEST_BYTES = 8192

#: A wedged peer must not hold a served thread forever: both ends carry a
#: timeout, and the resulting `socket.timeout` is an `OSError`, so the caller
#: turns it into the one unavailability and the served tier answers `503`
#: (`R-OG-8.6`, `RD-68`).
SOCKET_TIMEOUT_SECONDS = 10.0

REFUSAL_FAMILY = "The host-side write service is unavailable: this host has no AF_UNIX."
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


def handle(root, request, workspace=None, spawn=None):
    """One request, one response: the protocol's whole dispatch, socket-free.

    Every mutating action needs an explicit `confirm: true` (`R-OG-8.1`): a
    confirmation alone never acts and an action never runs unconfirmed. A root
    with no console store is refused before anything is opened or spawned, so
    this tier never creates the state it was asked to change (`RS-127`). The
    service token is this module's own custody and never crosses the protocol, so
    the token limb is proved against the store's API (`RS-98`).
    """

    try:
        action = request.get("action")
        if action not in ACTIONS:
            return {"code": BAD_REQUEST, "reason": "Unknown action."}
        if request.get("confirm") is not True:
            return {"code": DECLINED, "reason": "This action needs an explicit confirmation."}
        refusal = state_refusal(root)
        if refusal is not None:
            return {"code": NO_STATE, "reason": refusal}
        if action == "control":
            return run_control(root, request)
        if action == "rotate":
            return rotate(root, request)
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
                token = store.issue_token(
                    run_id, verb, step=step if verb == "retry" else None,
                    acknowledged=bool(request.get("acknowledge_uncertain")),
                )
                with store.write():
                    store.consume_token_in_transaction(
                        token, run_id, verb, step=step if verb == "retry" else None
                    )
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
    if "active worker" in text:
        return BUSY
    if "unknown run" in text:
        return UNKNOWN_RUN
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


def launch(root, request, workspace, spawn=None):
    """Create one run from a file under `spec/` (`R-OG-11`).

    The path is resolved and contained **before** any spawn, the phase must be one
    of the two the console records, and the child's argv, `cwd`, `stdin` and
    environment are the clause's own. The request returns after the first stdout
    line - the run id - and a thread drains the rest to EOF, so the caller never
    waits on the child (`R-OG-11.3`).
    """

    phase = request.get("phase", "dev")
    if phase not in ("dev", "prod"):
        return {"code": BAD_PHASE, "reason": "phase must be dev or prod."}
    outcome = _contained_spec(workspace, request.get("spec"))
    if isinstance(outcome, dict):
        return outcome
    spawn = subprocess.Popen if spawn is None else spawn
    argv = [
        sys.executable, "-m", LAUNCH_MODULE, "start", str(outcome),
        "--phase", phase, LAUNCH_NO_DELIVER,
    ]
    environment = {
        name: os.environ[name] for name in LAUNCH_ENV_KEYS if name in os.environ
    }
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
    if not run_id:
        return {"code": INTERNAL, "reason": "The launched console printed no run id."}
    return {"code": OK, "run": run_id, "phase": phase}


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
    """

    def __init__(self, root, workspace=None):
        self.root = Path(root)
        self.workspace = workspace
        self.stopped = threading.Event()
        self.listener = None
        self.error = None
        self.thread = threading.Thread(
            target=self._serve, name="acpgen-write-service", daemon=True
        )

    def start(self):
        self.thread.start()
        return self

    def _serve(self):
        try:
            self.listener = bind_listener(self.root)
        except BridgeUnavailable as exc:
            self.error = str(exc)
            self.stopped.set()
            return
        try:
            self.listener.settimeout(ACCEPT_TIMEOUT_SECONDS)
            while not self.stopped.is_set():
                try:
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
        """Stop the loop, join it, and leave no endpoint byte behind (`RD-288`)."""

        self.stopped.set()
        listener = self.listener
        if listener is not None:
            try:
                listener.close()
            except OSError:
                pass
        if self.thread.is_alive():
            self.thread.join(SERVICE_STOP_SECONDS)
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
    root = args.root if args.root is not None else Path.cwd() / ".acp-orchestrator"
    return serve(root)


if __name__ == "__main__":
    sys.exit(main())
