"""Persistent workflow state and coordination between console processes."""

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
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


def phase_source_check():
    """The CHECK list of `runs.phase_source`, built from `PHASE_SOURCES`."""
    return ", ".join(repr(value) for value in PHASE_SOURCES)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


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
        self.db.executescript(f"""
            CREATE TABLE IF NOT EXISTS runs (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, request TEXT NOT NULL,
                created TEXT NOT NULL, paused INTEGER NOT NULL DEFAULT 0,
                phase TEXT NOT NULL DEFAULT '{DEFAULT_PHASE}',
                phase_source TEXT NOT NULL DEFAULT '{DEFAULT_PHASE_SOURCE}'
                    CHECK (phase_source IN ({phase_source_check()}))
            );
            CREATE TABLE IF NOT EXISTS steps (
                run_id TEXT NOT NULL REFERENCES runs(id), name TEXT NOT NULL,
                ordinal INTEGER NOT NULL, args TEXT NOT NULL, status TEXT NOT NULL,
                current_attempt INTEGER REFERENCES attempts(id),
                PRIMARY KEY (run_id, name)
            );
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY, run_id TEXT NOT NULL, step TEXT NOT NULL,
                status TEXT NOT NULL, started TEXT NOT NULL, finished TEXT,
                thread_id TEXT, turn_id TEXT, result TEXT,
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
            -- OD-17 (spec section 19.1): the run-scoped environment grant. One
            -- row per granted variable, deleted when the run ends, so the grant
            -- cannot outlive the process it was given to.
            CREATE TABLE IF NOT EXISTS run_env (
                run_id TEXT NOT NULL REFERENCES runs(id), name TEXT NOT NULL,
                value TEXT NOT NULL, PRIMARY KEY (run_id, name)
            );
        """)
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
            yield

    def create(self, kind, request, steps, phase=None):
        """Create a run, resolving its phase and recording why it holds it.

        `phase=None` means the operator named no phase: the declared default
        applies and `phase_source` records `default`, so no reader has to infer a
        choice from a value comparison (§11.2, `R-A-13`). The refusal is a fixed
        sentence because the old one echoed the value - 58 columns for `staging`
        and 251 for a 200-byte operand.
        """
        if phase is None:
            phase, phase_source = DEFAULT_PHASE, "default"
        elif phase in PHASES:
            phase_source = "explicit"
        else:
            raise WorkflowError("phase must be dev or prod.")
        run_id = uuid4().hex[:12]
        request_hash = hashlib.sha256(f"{kind}\0{request}".encode()).hexdigest()[:16]
        with self.write():
            self.db.execute(
                "INSERT INTO runs (id, kind, request, created, request_hash, phase, phase_source)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (run_id, kind, request, now(), request_hash, phase, phase_source),
            )
            self.db.executemany(
                "INSERT INTO steps VALUES (?, ?, ?, ?, 'pending', NULL)",
                [(run_id, name, ordinal, json.dumps(args))
                 for ordinal, (name, args) in enumerate(steps)],
            )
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
            # steps.current_attempt REFERENCES attempts(id): break the circular
            # reference before deleting attempts, or the FK check fails.
            self.db.execute("UPDATE steps SET current_attempt = NULL WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM attempts WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM steps WHERE run_id = ?", (run_id,))
            self.db.execute("DELETE FROM runs WHERE id = ?", (run_id,))
        return True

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

    def lock(self, run_id):
        self.run(run_id)
        return worker_lock(self.directory / f"{run_id}.lock")

    def stop(self, run_id):
        with self.write():
            self._stop(run_id)
        # If no worker holds the run, finish the orphaned running attempt now,
        # otherwise `drop` stays blocked forever on a dead worker.
        try:
            with self.lock(run_id):
                with self.write():
                    step = self.current(run_id)
                    if step is not None and step["status"] == "running":
                        self._finish(run_id, step["current_attempt"], "stopped",
                                     "Stop requested; no active worker holds the run.")
        except WorkflowError:
            pass  # an active worker owns the run; it will observe the pause

    def _stop(self, run_id):
        if self.current(run_id) is None:
            raise WorkflowError("This run has already completed.")
        self.db.execute("UPDATE runs SET paused = 1 WHERE id = ?", (run_id,))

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
        attempt_id = self.db.execute(
            "INSERT INTO attempts (run_id, step, status, started) VALUES (?, ?, ?, ?)",
            (step["run_id"], step["name"], status, now()),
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
            return step, self._new_attempt(step, "running")

    def record_context(self, attempt_id, thread_id, turn_id=None):
        with self.write():
            self.db.execute(
                "UPDATE attempts SET thread_id = ?, turn_id = ? WHERE id = ?",
                (thread_id, turn_id, attempt_id),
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

    def finish(self, run_id, attempt_id, status, result):
        with self.write():
            self._finish(run_id, attempt_id, status, result)

    def recover(self, run_id):
        """Call only with the worker lock held. A running record has lost its worker."""
        with self.write():
            step = self.current(run_id)
            if step is not None and step["status"] == "running":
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
        if run["kind"] == "acp" and selected["status"] == "passed":
            raise WorkflowError("A completed ACP step cannot be retried in this run.")
        current = self.current(run_id)
        if (
            (current is not None and current["status"] == "uncertain")
            or (run["kind"] == "acp" and selected["status"] == "failed")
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
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        with self.write():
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
            else:
                raise WorkflowError(f"Unknown token action {action!r}.")
            self.db.execute("UPDATE tokens SET used = 1 WHERE id = ?", (digest,))
            return f"{action} applied to run {run_id}."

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
