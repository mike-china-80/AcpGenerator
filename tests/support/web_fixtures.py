"""The served tier's fixtures: one loopback server, one seed, one plant (`W1`).

Every web test module needs the same three things - a seeded console state, an
in-process loopback server on a free port, and a way to say what a byte-level
"nothing moved" assertion looks at. Writing them once here is what makes the
crawl, the differential and the byte-identity checks comparable across modules:
two fixtures that differ would make two modules's evidence incomparable.

Nothing here opens the live ``.acp-orchestrator/``: every root is a temporary
directory, and the seed is written through :class:`orchestration.state.Store`
by :mod:`support.seed_orchestration`.

The transcript builder is **reused**, never re-grown (`DBA-OG-10`):
:func:`support.renderer_fixtures.write_transcript` writes the stored JSONL, so a
served transcript is the same shape the renderer's own tests use.
"""

import atexit
import gc
import hashlib
import http.client
import http.server
import json
import os
import socket
import sqlite3
import tempfile
import threading
import time
from pathlib import Path

import support.renderer_fixtures as renderer_fixtures
import support.seed_orchestration as seeder
from orchestration.web import server as web_server

STATE_FILE = "state.sqlite3"

#: A planted provider key: `sk-` plus a long body, in the shape the redactor
#: recognises. It is written in the clear into a transcript, so a surface that
#: prints the stored line unmasked is caught by the same assertion that catches a
#: body carrying it.
PLANTED_KEY = "sk-orchestrator-planted-key-0123456789"

#: A benign marker printed beside the planted key, so an empty body cannot make
#: the "the secret is absent" half pass vacuously (`R-OG-5.4`).
BENIGN_MARKER = "console-benign-marker"

#: The nine provider key names `R-OG-8.7` scans a tracked path for.
KEY_NAMES = (
    "ANTHROPIC_API_KEY",
    "GOOGLE_API_KEY",
    "OPENAI_API_KEY",
    "MISTRAL_API_KEY",
    "OPENROUTER_API_KEY",
    "QWEN_API_KEY",
    "MOONSHOT_API_KEY",
    "GEMINI_API_KEY",
    "CODEX_API_KEY",
)


#: Where the served tier's fixture roots live: one tree this process owns
#: (`RG-51`, `RG-55`). The system temporary directory is **not** that tree - three
#: sessions watched whole ``console-fixture-*`` populations vanish from it (38 → 0,
#: the temporary-root population 60 → 0) while roots created and watched by hand
#: survived (3 of 3, 9 of 9 over 100 s) - so the fixtures stopped leaving their
#: roots in the directory an OS reaper owns. ``build/`` is untracked and is where
#: `AGENTS.md` already keeps every local artefact.
FIXTURE_TREE = Path(__file__).resolve().parents[2] / "build" / "tmp" / "console-fixtures"

#: The trees this process created and will sweep at interpreter exit (`RG-55`).
#: One entry per process: :func:`process_tree` appends it once and registers the
#: sweep, so the retention rule is "the process removes what the process made".
PROCESS_ROOTS = []

#: How a root is put back when its directory is gone (`RG-51`(b)). Registered by
#: the fixture that knows the seed it wrote, never guessed from the path.
RESTORERS = {}

#: How many times the sweep retries one tree before it names what stayed
#: (`RG-58`). ``shutil.rmtree`` cannot remove a database file a live ``sqlite3``
#: connection still holds, and ``ignore_errors=True`` turned that refusal into a
#: silent no-op on the **whole** tree, so one attempt was not a removal but a
#: hope.
SWEEP_ATTEMPTS = 3

#: How long the sweep waits before each retry, in seconds (`RG-58`).
SWEEP_PAUSES = (0.05, 0.2)

#: The trees the sweep could not remove, as ``(tree, entries, bytes)`` (`RG-58`).
#: A residue is counted here and printed at exit; it is never swallowed.
SWEEP_SURVIVORS = []

#: The store connections opened through :func:`connect` and not yet closed
#: (`RG-58`). :func:`sweep_process_roots` closes what is left before it asks the
#: file system to remove a tree an open handle still holds.
STORE_HANDLES = []


def process_tree():
    """The one directory this process seeds its fixture roots under.

    Named after the pid, so two sessions discover at once without either one's
    sweep being able to reach the other's roots (`RG-51`, `RG-55`).
    """

    if not PROCESS_ROOTS:
        FIXTURE_TREE.mkdir(parents=True, exist_ok=True)
        base = Path(tempfile.mkdtemp(prefix=f"{os.getpid()}-", dir=FIXTURE_TREE))
        PROCESS_ROOTS.append(base)
        atexit.register(sweep_process_roots)
    return PROCESS_ROOTS[0]


def new_root(prefix="console-fixture-", tree=None):
    """A fresh directory inside ``tree`` - this process's tree by default.

    ``tree`` exists for an item that measures the sweep on a tree of its own, so
    the measurement cannot disturb a root a neighbouring fixture still reads.
    """

    base = process_tree() if tree is None else Path(tree)
    base.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=base))


def _measure(tree):
    """``(entries, bytes)`` under ``tree``, counted once when it stayed (`RG-58`)."""

    entries = 0
    size = 0
    for path in Path(tree).rglob("*"):
        entries += 1
        try:
            size += path.stat().st_size
        except OSError:
            # A file another handle still holds is counted, not measured: the
            # count is the survivor's own witness (`RG-58`).
            pass
    return entries, size


def sweep_tree(tree):
    """Remove one tree and everything under it; missing is success.

    `RG-58`: on this platform a database file still held by a live ``sqlite3``
    connection cannot be unlinked, and ``ignore_errors=True`` made that refusal a
    silent no-op on the whole tree - two of seven full discovers ended with 7 MB
    and 10 MB of fixture residue while every carrier claimed none. The sweep now
    **retries** and records what it could not remove in :data:`SWEEP_SURVIVORS`
    with its entry and byte count, so a residue is named instead of swallowed. A
    tree that is gone on the first attempt costs one ``rmtree`` call and no wait.
    """

    import shutil

    tree = Path(tree)
    for attempt in range(1, SWEEP_ATTEMPTS + 1):
        shutil.rmtree(tree, ignore_errors=True)
        if not tree.exists():
            return True
        gc.collect()
        if attempt < SWEEP_ATTEMPTS:
            time.sleep(SWEEP_PAUSES[attempt - 1])
    SWEEP_SURVIVORS.append((tree, *_measure(tree)))
    return False


def _is_open(connection):
    """Whether a tracked store handle is still usable (`RG-58`)."""

    try:
        connection.cursor()
    except sqlite3.Error:
        return False
    return True


def _close_store_handles():
    """Close the store handles the fixtures left open, so the sweep can remove.

    `RG-58`: the residue was a handle, not a race. Closing what this module
    opened is the one act that makes the exit sweep's removal possible; the
    handles a caller has already closed are only dropped.
    """

    while STORE_HANDLES:
        connection = STORE_HANDLES.pop()
        try:
            connection.close()
        except sqlite3.Error:
            pass


def sweep_process_roots():
    """Remove the roots this process created, and nothing beside them (`RG-55`).

    Scoped to the ``pid``-named trees in :data:`PROCESS_ROOTS`: a concurrent
    session's tree is not in the list and cannot be deleted by this process.
    The handles this process left open are closed first, and every tree the
    sweep could not remove is printed with its size before the interpreter exits
    (`RG-58`).
    """

    _close_store_handles()
    while PROCESS_ROOTS:
        sweep_tree(PROCESS_ROOTS.pop())
    RESTORERS.clear()
    _report_survivors()


def _survivor_label(tree):
    """How a survivor is named: relative inside :data:`FIXTURE_TREE`, else its name.

    `RG-64`: the line printed the tree verbatim, so a control that keeps its tree
    in the system temporary directory put the local account name on the channel an
    unattended run reads (`RS-206`). A tree this module owns is named relative to
    the tree that owns it; any other tree is named by its own directory name, which
    is what a reader needs to recognise it.
    """

    tree = Path(tree)
    try:
        return str(tree.relative_to(FIXTURE_TREE))
    except ValueError:
        return tree.name


def _report_survivors():
    """One line per tree the sweep could not remove: a residue is not silent.

    `RG-58`: the carriers may not say "0 bytes" over a tree the sweep left, so the
    sweep says what stayed on the channel an unattended run already reads.
    """

    import sys

    for tree, entries, size in SWEEP_SURVIVORS:
        print(
            f"web_fixtures: the sweep could not remove {_survivor_label(tree)} "
            f"({entries} entries, {size} bytes)",
            file=sys.stderr,
        )


def restore_when_absent(root, restore):
    """Teach :func:`connect` how to put ``root`` back when its directory is gone.

    `RG-51`(b): a retry cannot outlast a deletion, so the fixture that knows the
    seed it wrote hands the re-creation over here. The limb fires **only** when
    the root directory does not exist, which is why it cannot collide with a
    byte-identity comparison: there is no earlier state left to compare (`RD-202`
    rejected an unconditional re-seed on exactly that ground).
    """

    RESTORERS[Path(root)] = restore


def _restored(root):
    """``True`` when the root was absent and its restorer put it back.

    `RG-59`: the restorer is a caller's code and can refuse - a raising one, or a
    dangling junction where the root belongs, used to escape :func:`connect` as an
    unnamed exception and take `file_stat=`, `directory_stat=` and the attempts
    sentence with it. Nothing is caught here: the failure is the attempt's own
    failure, so :func:`connect` re-raises it with those facts.
    """

    root = Path(root)
    restore = RESTORERS.get(root)
    if restore is None or _exists(root):
        return False
    root.parent.mkdir(parents=True, exist_ok=True)
    restore()
    return True


def read_run_ids(root):
    """The ids a built root holds, oldest first, read through the read tier.

    ``build`` writes a store this module did not seed, so its run ids are read
    back with the read-only opener rather than assumed: a fixture that guessed
    would attach its assertions to whatever row happened to be first.
    """

    from orchestration.web import reader

    try:
        store = reader.ReadOnlyStore(root)
    except Exception:
        return []
    try:
        return [run["id"] for run in store.list_runs()]
    except Exception:
        # A built root without a schema is a fixture for the failure path, and it
        # has no run ids to read - not a reason to fail its construction.
        return []
    finally:
        store.close()


def ollama_stub_answers(cells=None, version="0.40.21"):
    """What a stub Ollama answers on `/api/version` and `/api/tags` (`R-OG-35.1`).

    ``cells`` are ``(name, size, quantization)`` rows, the size written as the
    card shows it (``"4.7 GB"``) and sent as the bytes Ollama reports.
    """

    import support.contracts as contracts

    rows = contracts.OLLAMA_MODEL_CELLS if cells is None else cells
    models = []
    for name, size, quantization in rows:
        gigabytes = float(size.split()[0])
        models.append({
            "name": name,
            "model": name,
            "size": int(round(gigabytes * 1_000_000_000)),
            "details": {"quantization_level": quantization},
        })
    return {"/api/version": {"version": version}, "/api/tags": {"models": models}}


def contract_probe(cells=None, version="0.40.21"):
    """The probe a card reads from the contract's models, in `bridge.ollama_probe`'s shape."""

    answers = ollama_stub_answers(cells, version)
    return {
        "version": version,
        "models": [
            {
                "name": model["name"],
                "size": f"{model['size'] / 1_000_000_000:.1f} GB",
                "quantization": model["details"]["quantization_level"],
            }
            for model in answers["/api/tags"]["models"]
        ],
    }


CONSULTATION_ID = "c0ffee000001"


def seed_consultation(root):
    """One answered consultation with two findings, so the consultation page has a body (`R-OG-59`)."""

    from orchestration import consult
    from orchestration.state import Store

    store = Store(Path(root))
    try:
        consult.ensure_schema(store.db)
        with store.db:
            store.db.execute("BEGIN IMMEDIATE")
            store.db.execute(
                "INSERT INTO consultations (id, created, agent, model, question, shown, status,"
                " answer, served_model, permissions) VALUES (?, ?, 'agy', '', 'What is unclear?',"
                " '[]', 'answered', '1. One point.\n2. Another point.', 'stub', '[]')",
                (CONSULTATION_ID, "2026-12-16T10:00:00Z"))
            for ordinal, text in ((1, "One point."), (2, "Another point.")):
                store.db.execute(
                    "INSERT INTO consult_findings (consult_id, ordinal, text) VALUES (?, ?, ?)",
                    (CONSULTATION_ID, ordinal, text))
    finally:
        store.close()


class RunningServer:
    """One seeded root, one loopback server on a free port, one thread.

    ``build`` replaces the seed entirely, for the modules that need a store the
    seeder cannot write (a drifted schema, a hostile id, a zero-run register).

    ``questions`` implies ``running``: the register keys a question on the
    attempt it was asked in, and a run with no attempt has none.

    The root outlives the object (`RG-46`, `RS-210`) and lives in this process's
    own tree (`RG-51`, `RG-55`). It used to be a
    :class:`tempfile.TemporaryDirectory` deleted in ``close()``/``tearDownClass``,
    and the tenth review measured a store open refusing inside a class whose own
    ``setUpClass`` had built that root - so the fixture no longer deletes a root
    a later item may still read. The eleventh review measured the opposite
    failure: the system temporary directory's population of them falling to zero
    under sessions that never deleted anything, so the roots moved to a
    ``build/`` tree named after the pid and are swept when the interpreter exits
    (:func:`sweep_process_roots`). A root that disappears anyway is seeded again
    before the next attempt (:func:`restore_when_absent`).
    """

    def __init__(self, runs=2, build=None, running=True, questions=True,
                 seed_request="seed the console state", verbose=False, ollama=None):
        # ``ollama`` is a :class:`LoopbackOllama` (closed with this server), a
        # ``(host, port)`` pair, or ``None`` for a port nothing listens on.
        self._stub = ollama if isinstance(ollama, LoopbackOllama) else None
        if self._stub is not None:
            ollama = ("127.0.0.1", self._stub.port)
        self.root = new_root() / "state"
        self._seed = (runs, build, running, questions, seed_request)
        self._plant()
        # No write service: a host with `AF_UNIX` would start a live one under its own
        # runtime directory, and the three mutating rows would answer `200` there and
        # `503` on Windows. The fixture states the absent-service posture, so the
        # same answers come on every host (`R-OG-45.4`).
        self.server = web_server.build_server(
            self.root, 0, allow_degraded=True, verbose=verbose, start_service=False
        )
        # The Ollama card probes this endpoint on each load (`R-OG-35.1`). A suite
        # run is offline and never reads the host's own Ollama: the default is a
        # port nothing listens on, and a test names its stub when it wants one.
        self.server.ollama_endpoint = ollama or ("127.0.0.1", closed_loopback_port())
        self.port = self.server.server_address[1]
        self.authority = self.server.authority
        self.origin = f"http://{self.authority}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def _plant(self):
        """Write the seed this object re-writes if its root disappears (`RG-51`)."""

        runs, build, running, questions, seed_request = self._seed
        if build is None:
            self.run_ids = seeder.seed(
                self.root, runs=runs, running=running, questions=questions,
                request=seed_request,
            )
            seed_consultation(self.root)
        else:
            self.root.mkdir(parents=True, exist_ok=True)
            self.run_ids = build(self.root) or read_run_ids(self.root)
        restore_when_absent(self.root, self._plant)

    # -- requests ---------------------------------------------------------

    def headers(self, extra=None):
        values = {"Host": self.authority}
        values.update(extra or {})
        return values

    def request(self, method, path, headers=None, body=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request(method, path, body=body, headers=self.headers(headers))
            response = connection.getresponse()
            return (
                response.status,
                dict(response.getheaders()),
                # The favicon files are binary: their status is what a crawl checks.
                response.read().decode("utf-8", errors="replace"),
            )
        finally:
            connection.close()

    def get(self, path, headers=None):
        return self.request("GET", path, headers=headers)

    def json(self, path):
        """``(status, payload)`` for one GET, with the body decoded as JSON."""

        import json

        status, _headers, body = self.get(path)
        return status, json.loads(body)

    def raw(self, payload):
        """Send bytes as they are, so an absent `Host` or a huge header is expressible.

        An oversized request line makes the tier answer and close while bytes are
        still in flight, and Windows reports the trailing reset as an abort on the
        next `recv`. What arrived before it is the answer; a reset before any byte
        leaves the caller with an empty string, which reddens its status assertion.
        """

        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as connection:
            try:
                connection.sendall(payload)
            except (ConnectionResetError, ConnectionAbortedError):
                pass
            chunks = []
            while True:
                try:
                    chunk = connection.recv(65536)
                except (ConnectionResetError, ConnectionAbortedError):
                    break
                if not chunk:
                    break
                chunks.append(chunk)
        return b"".join(chunks).decode("latin-1")

    def close(self):
        """Stop the server; the root stays where it was seeded (`RG-46`)."""

        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=10)
        if self._stub is not None:
            self._stub.close()


def closed_loopback_port():
    """A loopback port nothing listens on: bound once, read, and released."""

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def write_transcript(root, run_id, step, attempt, entries=None, extra_lines=()):
    """One attempt's stored JSONL, through the renderer's own builder."""

    return renderer_fixtures.write_transcript(
        root, run_id, step, attempt, entries=entries, extra_lines=extra_lines
    )


def sentinel_transcript(root, run_id, step="plan", attempt=1):
    """A transcript carrying the planted key **and** the benign marker.

    The key sits inside a rendered `UPDATE` field, which is a field the renderer
    prints: a fixture whose secret no surface could print would make the
    redaction assertion green for the wrong reason. The marker is a separate
    `RAW` line rather than a field of that record, because an `UPDATE` detail is
    fitted to 80 columns and a marker at the right of the payload would be cut -
    an assertion that cannot fail is not evidence (`R-OG-5.4`).
    """

    entries = [
        renderer_fixtures.record(
            seq=1,
            method="session/update",
            params={
                "sessionId": "fixture-session",
                "update": {
                    "api_key": PLANTED_KEY,
                    "sessionUpdate": "futureKind",
                    "note": "rendered field",
                },
            },
        )
    ]
    return write_transcript(
        root, run_id, step, attempt, entries=entries, extra_lines=(BENIGN_MARKER,)
    )


#: How many times a fixture retries a store open before it gives up (`RG-41`).
#: The shape `RD-152` uses for the same class: three attempts, and the attempt
#: that failed is forgotten rather than counted.
CONNECT_ATTEMPTS = 3

#: How long the fixture waits before each retry, in seconds (`RG-46`). The earlier
#: shape waited a flat 0.05 s, so the whole window was 0.10 s - and the tenth
#: review measured the condition outliving it. The pauses grow, so the third
#: attempt lands 1.05 s after the first refusal instead of 0.10 s.
CONNECT_PAUSES = (0.05, 1.0)


def _stat_sentence(label, path):
    """``label=<kind>``, or the platform's own reason when the stat refused.

    `RS-209`: `Path.is_file()`/`is_dir()` swallow `OSError`, so the live
    occurrence read `file_exists=False directory_exists=False` and "removed",
    "unreadable" and "unstatable" were indistinguishable (`RG-46`).
    """

    try:
        stat = os.stat(path)
    except OSError as refused:
        reason = f"{type(refused).__name__}:{refused.errno}"
        winerror = getattr(refused, "winerror", None)
        if winerror is not None and winerror != refused.errno:
            reason = f"{reason}:{winerror}"
        return f"{label}=unstatable:{reason}"
    return (
        f"{label}="
        f"{'directory' if (stat.st_mode & 0o170000) == 0o040000 else 'file'}"
    )


def store_diagnostics(state_file, error=None):
    """What the next round needs when the retry does not absorb the failure.

    `RG-41` measured the red twice at two sessions and never named the mechanism,
    because the raised sentence was the library's own seven words. A retry alone
    would hide the next occurrence the same way this one was hidden, so the last
    failure carries the path, whether the file and its directory exist **at that
    instant**, the interpreter, and whatever error attributes the platform set.

    `RG-46`: "exist" was the wrong question to ask with `Path.is_file()`/
    `is_dir()`, which report `False` for *any* `OSError`. Each subject now carries
    the `os.stat` outcome beside it, so an occurrence says whether the store was
    removed, unreadable, or unstatable (`RS-209`).
    """

    state_file = Path(state_file)
    attributes = [
        f"{name}={getattr(error, name)}"
        for name in ("errno", "winerror", "sqlite_errorname")
        if getattr(error, name, None) is not None
    ]
    detail = (
        f"path={state_file} file_exists={_exists(state_file)} "
        f"directory_exists={_exists(state_file.parent)} os.name={os.name} "
        f"{_stat_sentence('file_stat', state_file)} "
        f"{_stat_sentence('directory_stat', state_file.parent)}"
    )
    return f"[{detail}{' ' + ' '.join(attributes) if attributes else ''}]"


def _exists(path):
    """Whether ``os.stat`` accepts ``path`` - the answer `Path.exists()` hides."""

    try:
        os.stat(path)
    except OSError:
        return False
    return True


def connect(root):
    """A short-lived connection to a seeded store, for a fixture that needs SQL.

    Retried, because the open refused twice under load at `35567bb` while the same
    module was green on its own (`RG-41`, `RS-200`): a fixture that fails on a
    transient turns the gate's green identity into a claim no second session can
    reproduce. The last failure is re-raised with :func:`store_diagnostics`
    attached, so an occurrence the retry does not absorb is diagnosable from the
    failure line alone.

    The window spans `CONNECT_PAUSES`, 1.05 s rather than 0.10 s, because at
    `7671b43` the condition outlived three attempts 0.05 s apart (`RG-46`). A
    window is a bound and not a cure: `RG-51` measured the fourth round's reds
    with the seeded root **absent**, so each attempt first asks whether the root
    is still there and, when a restorer is registered, seeds it again
    (:func:`restore_when_absent`).
    """

    state_file = Path(root) / STATE_FILE
    last = None
    for attempt in range(1, CONNECT_ATTEMPTS + 1):
        try:
            _restored(root)
            return _open_store(state_file)
        except (sqlite3.Error, OSError) as error:
            # `RG-59`: a restorer that refuses is the attempt's own failure, so it
            # is retried like the open and re-raised with the same facts instead of
            # escaping as an unnamed exception.
            last = error
            if attempt < CONNECT_ATTEMPTS:
                time.sleep(CONNECT_PAUSES[attempt - 1])
    raise type(last)(
        f"{last}; {CONNECT_ATTEMPTS} attempts on the fixture's store over "
        f"{sum(CONNECT_PAUSES):.2f} s "
        f"{store_diagnostics(state_file, last)}"
    ) from last


def _open_store(state_file):
    """One tracked store connection, so the exit sweep can close it (`RG-58`)."""

    connection = sqlite3.connect(state_file)
    STORE_HANDLES.append(connection)
    if len(STORE_HANDLES) > 256:
        STORE_HANDLES[:] = [held for held in STORE_HANDLES if _is_open(held)]
    return connection


def copy_root(root, prefix="console-copy-"):
    """A second root in this process's tree holding a copy of ``root``."""

    import shutil

    destination = new_root(prefix=prefix) / "state"
    shutil.copytree(Path(root), destination)
    return destination


def digest(path):
    """The sha256 of one file, read in binary."""

    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def census(root):
    """``(name, size)`` for every entry of one root, sorted: the whole-root census.

    A refusal path may not create a byte (`R-OG-4.7`), and the bytes worth counting
    are the ones beside the store as well as the store itself: `RG-16`'s defect was
    a 32 768-byte `-shm` written next to an untouched state file.
    """

    return sorted((path.name, path.stat().st_size) for path in Path(root).iterdir())


def write_stale_wal(root, size=256):
    """Lay a stale WAL frame beside the state file, as an abandoned writer leaves.

    The first two bytes are the WAL format's own magic, so the fixture is an image
    of what a killed WAL writer leaves and not an arbitrary blob. What makes it
    dangerous is its **size**: SQLite meets a non-empty `-wal` by writing the
    wal-index beside it, whatever journal mode the store itself records (`RG-16`).
    """

    sidecar = Path(root) / f"{STATE_FILE}-wal"
    sidecar.write_bytes(b"\x01\x01" + b"\0" * (size - 2))
    return sidecar


def forge_runs_table(root, column="tag TEXT"):
    """A one-statement forgery of a console store: the stamp and a `runs` *name*.

    `RG-17`'s adversary. It satisfies `application_id` and a table called `runs`,
    which is what the schema limb asked before the limb became the console's own
    column set; the confirmed dry run used to write the other nine tables into it.
    """

    import sqlite3

    from orchestration.state import APPLICATION_ID

    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    state_file = root / STATE_FILE
    connection = sqlite3.connect(state_file)
    try:
        connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
        connection.execute(f"CREATE TABLE runs ({column})")
        connection.commit()
    finally:
        connection.close()
    return state_file


def snapshot(root):
    """What a read must not move: the store, every transcript, the locks, the audit.

    Four measurements, because each one catches a different write: the store
    digest catches any SQL, the transcript set catches a capture, the lock set
    catches a recovery, and the audit count catches a mutation logged as a read.
    """

    root = Path(root)
    transcripts = {}
    directory = root / "transcripts"
    stored = sorted(directory.rglob("*")) if directory.is_dir() else []
    for path in stored:
        if path.is_file():
            transcripts[path.relative_to(root).as_posix()] = digest(path)
    locks = sorted(path.name for path in root.glob("*.lock"))
    connection = connect(root)
    try:
        audit = connection.execute("SELECT COUNT(*) FROM audit").fetchone()[0]
        runs = connection.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
    finally:
        connection.close()
    return {
        "state": digest(root / STATE_FILE),
        "transcripts": transcripts,
        "locks": locks,
        "audit": audit,
        "runs": runs,
    }


#: A seeded machine state for the provider and Ollama cards (`RD-73`). No probe
#: leaves the machine: the page reads this file, and `usage` carries a figure no
#: served body may show (`R-OG-12.5`).
HOST_USAGE_FIGURE = "42% consumed, resets 2026-02-01"
HOST_TOKENS_FIGURE = "1234567"

HOST_PROVIDERS = {
    "anthropic": {"version": "2.4.1", "connected": True, "auth": "api_key",
                  "key_present": True},
    # Installed but not signed in: the one card that reads "Ready for agents" whatever the
    # host's PATH holds, because the snapshot states the fact instead of the detection.
    "google": {"version": "", "connected": False, "auth": "api_key", "key_present": False,
               "installed": True},
    "openai": {"version": "0.51.0", "connected": True, "auth": "subscription"},
    "mistral": {"version": "3.1.0", "connected": True, "auth": "api_key",
                "key_present": True},
    "openrouter": {"version": "", "connected": False, "auth": "api_key",
                   "key_present": False},
    "qwen": {"version": "", "connected": False, "auth": "api_key", "key_present": False},
    "kimi": {"version": "", "connected": False, "auth": "api_key", "key_present": False},
}

HOST_OLLAMA = {
    "enabled": True,
    "version": "0.40.21",
    "gpu": "NVIDIA RTX 4090",
    "usage": HOST_USAGE_FIGURE,
    "tokens_used": HOST_TOKENS_FIGURE,
    "models": [
        {"name": "llama3:8b-instruct", "size": "4.7 GB", "quantization": "Q4_K_M",
         "native_tools": True},
        {"name": "mistral:7b-text", "size": "4.1 GB", "quantization": "Q4_0",
         "native_tools": False},
    ],
}


def host_state(providers=None, ollama=None):
    """The seeded machine state, with the parts a test wants to vary replaced."""

    return {
        "providers": dict(HOST_PROVIDERS if providers is None else providers),
        "ollama": dict(HOST_OLLAMA if ollama is None else ollama),
        "usage": HOST_USAGE_FIGURE,
    }


def write_host_state(root, providers=None, ollama=None):
    """Write the seeded machine state beside the console state (`RD-73`)."""

    import json

    payload = host_state(providers=providers, ollama=ollama)
    path = Path(root) / "host_state.json"
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def key_states():
    """The three seeded key states the mask must be identical across (`12.3`)."""

    def with_keys(present, version):
        providers = dict(HOST_PROVIDERS)
        providers["anthropic"] = {"version": version, "connected": present,
                                  "auth": "api_key", "key_present": present}
        return providers

    return (with_keys(False, ""), with_keys(True, "2.4.1"), with_keys(True, "2.4.2"))


def hostile_run(root):
    """Rewrite the first run's printable fields to markup with quotes in them."""

    connection = connect(root)
    try:
        connection.execute(
            "UPDATE runs SET id = ?, kind = ?, request = ?",
            ("<script>alert(1)</script>", "<img src=x onerror=alert(1)>", "quote \" and ' here"),
        )
        connection.commit()
    finally:
        connection.close()


class LoopbackOllama:
    """A stub of the local model's interface, on a free loopback port."""

    def __init__(self, answers=None, status=200):
        self.answers = answers or {}
        self.status = status
        self.requests = []
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802 - the library's own name
                outer._record_and_answer(self, "GET")

            def do_POST(self):  # noqa: N802
                outer._record_and_answer(self, "POST")

            def do_DELETE(self):  # noqa: N802
                outer._record_and_answer(self, "DELETE")

            def log_message(self, fmt, *args):
                return

        self.httpd = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        """Stop the stub's thread and release its port."""

        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=10)

    def _record_and_answer(self, handler, method):
        length = int(handler.headers.get("Content-Length") or 0)
        body = handler.rfile.read(length) if length else b""
        self.requests.append((method, handler.path, body))
        if self.status != 200:
            handler.send_response(self.status)
            handler.send_header("Location", "http://example.com/")
            handler.send_header("Content-Length", "0")
            handler.end_headers()
            return
        answer = self.answers.get(handler.path, {})
        payload = json.dumps(answer).encode("utf-8")
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(payload)))
        handler.end_headers()
        handler.wfile.write(payload)

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)
