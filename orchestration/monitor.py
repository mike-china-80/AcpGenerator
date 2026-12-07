"""Headless monitoring model for the L5 GUI (spec section 16).

MonitorModel owns the only Store, created and used on its single worker
thread (sqlite connections are not cross-thread shareable by default); the
Tk thread only reads snapshot(). All failures surface as snapshot fields,
never as exceptions raised into the UI loop. This module never imports
signal, never calls os.kill, and opens no socket (static tests).
"""

import copy
import json
import queue
import threading
from pathlib import Path

from . import agents, control, views
from .external import READERS, render_external, render_external_text
from .state import Store, WorkflowError, now  # WorkflowError re-exported for gui.py
from .transcripts import (
    TRANSCRIPT_WIDTH, backing_file, check_transcript_path, read_transcript, read_transcript_from,
    redact, redact_text, render, render_text_line, transcript_path,
)

DIAGNOSTICS_CAP = 50

TRANSCRIPT_CAP = 20_000
TAIL_INITIAL_LINES = 200
TAIL_MAX_LINES = 1000


def tail_append(line_count, new_lines, cap=TAIL_MAX_LINES):
    """Pure cap/elision accounting (spec §16.8): returns (lines_to_keep, dropped)."""
    total = line_count + len(new_lines)
    if total <= cap:
        return list(new_lines), 0
    drop = total - cap
    return list(new_lines[drop:]), drop


def _cap(text: str) -> str:
    if len(text) > TRANSCRIPT_CAP:
        return text[:TRANSCRIPT_CAP] + "\n... truncated ..."
    return text


class MonitorModel:
    """Polls the control plane on one worker thread and publishes snapshots."""

    def __init__(self, workspace, scan=None, interval=2.0, autostart=True):
        self.workspace = Path(workspace)
        self.interval = interval
        self._scan = scan  # injectable for tests; None -> live iter_processes
        self._lock = threading.Lock()
        self._snapshot = {
            "agents": [],
            "runs": [],
            "steps": [],
            "attempts": [],
            "status": None,
            "threads": None,
            "threads_updated_at": None,
            "transcript": None,
            "sessions": [],
            "errors": [],
            "updated_at": None,
            "refresh_in_progress": False,
            "interrupt": None,
            "kill": None,
            "selected_run": None,
            "transcript_request": None,
            "tail_status": None,
            "tail_error": None,
            "diagnostics": [],  # §16.10 (v1.10): classified backend stderr, newest last
            "prune": None,
            "selected_agent": None,
            "agent_detail": None,
        }
        self._tasks: queue.Queue = queue.Queue()
        self._tail_out: queue.Queue = queue.Queue()  # model -> Tk tail messages
        self._tail = {"key": None, "offset": 0, "line_count": 0, "elided": 0,
                      "gen": 0, "ino": None, "following": True}
        self._tail_width = TRANSCRIPT_WIDTH
        self._diagnostics = []
        self._stop = threading.Event()
        self._store = None
        self._worker = None
        if autostart:
            self._worker = threading.Thread(target=self._work, name="monitor-worker", daemon=True)
            self._worker.start()

    @staticmethod
    def _stderr_entries(lines):
        # §16.10: tail lines that are stderr records become snapshot diagnostics.
        entries = []
        for line in lines:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict) and record.get("dir") == "stderr":
                entries.append({
                    "ts": str(record.get("ts", ""))[11:19],
                    "level": record.get("level", "info"),
                    "message": redact_text(str(record.get("payload", ""))),
                })
        return entries

    # -- store lifecycle: worker thread only --

    def _get_store(self):
        if self._store is None:
            self._store = Store(self.workspace / ".acp-orchestrator")
        return self._store

    def _work(self):
        try:
            while not self._stop.is_set():
                try:
                    task = self._tasks.get(timeout=self.interval)
                except queue.Empty:
                    task = ("refresh",)
                while task is not None:
                    if task[0] == "stop":
                        return
                    self._handle(task)
                    try:
                        task = self._tasks.get_nowait()
                    except queue.Empty:
                        task = None
                if not self._stop.is_set():
                    self.refresh_once()
        finally:
            if self._store is not None:
                self._store.close()
                self._store = None

    def _handle(self, task):
        kind = task[0]
        if kind == "interrupt":
            agent_id = task[1]
            try:
                message = control.interrupt(self._get_store(), agent_id, scan=self._scan)
                result = {"agent_id": agent_id, "ok": True, "pending": False, "message": message}
            except Exception as exc:  # every refusal class becomes a snapshot field
                result = {"agent_id": agent_id, "ok": False, "pending": False, "message": f"Interrupt refused: {exc}"}
            with self._lock:
                self._snapshot["interrupt"] = result
        elif kind == "kill":
            # §6.6/§16.9.3 (v1.8): explicit on-demand kill of a registered
            # agent process tree; pid-reuse guard inside control.kill.
            agent_id = task[1]
            try:
                message = control.kill(self._get_store(), agent_id, scan=self._scan)
                result = {"agent_id": agent_id, "ok": True, "pending": False, "message": message}
            except Exception as exc:
                result = {"agent_id": agent_id, "ok": False, "pending": False, "message": f"Kill refused: {exc}"}
            with self._lock:
                self._snapshot["kill"] = result
        elif kind == "discover":
            try:
                report = agents.discover_agents(self._get_store(), scan=self._scan)
                with self._lock:
                    self._snapshot["threads"] = report
                    self._snapshot["threads_updated_at"] = now()
            except Exception as exc:
                with self._lock:
                    self._snapshot["errors"].append(f"discover: {exc}")
        elif kind == "prune":
            # §16.9.3: explicit on-demand prune, exactly once per request; the
            # poll never calls it.
            try:
                report = agents.prune_agents(self._get_store(), scan=self._scan)
                result = {"ok": True, "message": f"gone {report['gone']}, pruned {report['pruned']}"
                          + (f", sandboxes pruned {report['sandboxes_pruned']}"
                             if report.get("sandboxes_pruned") else "")}
            except Exception as exc:
                result = {"ok": False, "message": f"Prune refused: {exc}"}
            with self._lock:
                self._snapshot["prune"] = result
        elif kind == "select_agent":
            agent_id = task[1]
            with self._lock:
                self._snapshot["selected_agent"] = agent_id
                rows = list(self._snapshot.get("agents") or [])
            # v1.13: a selected console-run agent also drives the Runs tab and
            # the Transcript selectors (and through them the live tail).
            try:
                self._follow_selected_agent(self._get_store(), rows, agent_id, force=True)
            except Exception:
                pass  # follow is best-effort; selection itself never fails
        elif kind == "select_run":
            with self._lock:
                self._snapshot["selected_run"] = task[1]
        elif kind == "transcript":
            with self._lock:
                self._snapshot["transcript_request"] = task[1]
        elif kind == "tail_following":
            self._tail["following"] = bool(task[1])
            with self._lock:
                status = self._snapshot.get("tail_status")
                if status is not None:
                    status["following"] = bool(task[1])
        elif kind == "tail_width":
            columns = task[1]
            if columns != self._tail_width:
                self._tail_width = columns
                # Lines are fitted at render time, so a new pane width re-reads
                # the tail: the next refresh is a full reset at that width.
                self._tail["key"] = None

    # -- public API (thread-safe; callable from the Tk thread) --

    def snapshot(self):
        """Deep-copied, JSON-serializable, never raises."""
        with self._lock:
            return copy.deepcopy(self._snapshot)

    def _submit(self, task):
        # With a worker, tasks are queued; without one (tests), run inline.
        if self._worker is None:
            if task[0] == "refresh":
                self.refresh_once()
            elif task[0] != "stop":
                self._handle(task)
        else:
            self._tasks.put(task)

    def refresh_async(self):
        self._submit(("refresh",))

    def request_interrupt(self, agent_id):
        with self._lock:
            self._snapshot["interrupt"] = {
                "agent_id": agent_id, "ok": None, "pending": True, "message": "Interrupt requested.",
            }
        self._submit(("interrupt", agent_id))

    def request_kill(self, agent_id):
        with self._lock:
            self._snapshot["kill"] = {
                "agent_id": agent_id, "ok": None, "pending": True, "message": "Kill requested.",
            }
        self._submit(("kill", agent_id))

    def request_discover(self):
        self._submit(("discover",))

    def request_prune(self):
        with self._lock:
            self._snapshot["prune"] = {"ok": None, "pending": True,
                                       "message": "Prune requested."}
        self._submit(("prune",))

    def select_agent(self, agent_id):
        self._submit(("select_agent", agent_id))

    def select_run(self, run_id):
        self._submit(("select_run", run_id))

    def set_transcript(self, request):
        self._submit(("transcript", request))

    def set_tail_following(self, following):
        self._submit(("tail_following", bool(following)))

    def set_tail_width(self, columns):
        """Set the pane's column width: the live tail and the pane text fit to it.

        None means no width; the GUI passes the column count of the selected
        pane (Part A §16.8), the CLI and the MCP tool pass `TRANSCRIPT_WIDTH`.
        """
        self._submit(("tail_width", columns))

    def tail_messages(self):
        """Drain the model->Tk tail queue (Tk thread only)."""
        messages = []
        while True:
            try:
                messages.append(self._tail_out.get_nowait())
            except queue.Empty:
                return messages

    def stop(self):
        self._stop.set()
        if self._worker is not None:
            self._tasks.put(("stop",))
            self._worker.join(timeout=10)  # the worker closes the Store in its finally
        elif self._store is not None:
            self._store.close()
            self._store = None

    # -- one poll cycle; runs on the worker thread (or the test thread) --

    def refresh_once(self):
        with self._lock:
            self._snapshot["refresh_in_progress"] = True
            request = dict(self._snapshot["transcript_request"] or {})
            selected = self._snapshot["selected_run"]
        errors = []
        try:
            store = self._get_store()
        except Exception as exc:  # Store construction failure: error field + retry next cycle
            store = None
            errors.append(f"state: {exc}")
        if store is not None:
            try:
                rows = agents.list_agents(store, scan=self._scan)
                with self._lock:
                    self._snapshot["agents"] = [self._public_row(row) for row in rows]
                    selected_agent = self._snapshot["selected_agent"]
                if selected_agent is not None:
                    try:
                        detail = self._agent_detail(store, rows, selected_agent)
                        with self._lock:
                            self._snapshot["agent_detail"] = detail
                    except Exception as exc:
                        errors.append(f"agent_detail: {exc}")
                    # v1.13: re-follow when the linked attempt advanced (new
                    # step); never overrides a manual transcript choice made
                    # within the same attempt.
                    try:
                        self._follow_selected_agent(store, rows, selected_agent)
                    except Exception as exc:
                        errors.append(f"agent_follow: {exc}")
            except Exception as exc:
                errors.append(f"agents: {exc}")
            try:
                with self._lock:
                    self._snapshot["runs"] = [dict(row) for row in store.list_runs()]
            except Exception as exc:
                errors.append(f"runs: {exc}")
            if selected is not None:
                try:
                    with self._lock:
                        self._snapshot["status"] = "\n".join(views.status_lines(store, selected, recover=False))
                        self._snapshot["steps"] = [step["name"] for step in store.steps(selected)]
                except Exception as exc:
                    errors.append(f"status: {exc}")
                    with self._lock:
                        self._snapshot["steps"] = []
                step = request.get("step")
                if request.get("mode") == "run" and selected and step:
                    try:
                        with self._lock:
                            self._snapshot["attempts"] = [row["id"] for row in store.history(selected, step)]
                    except Exception as exc:
                        errors.append(f"attempts: {exc}")
            if request:
                try:
                    if request.get("mode") == "run":
                        text = views.transcript_text(
                            store, request["run"], request["step"], request.get("attempt"), False,
                            None, width=self._tail_width,
                        )
                    else:
                        source = request.get("source", "vibe")
                        thread = request.get("thread")
                        text = views.external_text(source, thread, False, None)
                        try:
                            sessions = READERS[source].list(agents.default_home())
                            with self._lock:
                                self._snapshot["sessions"] = [str(s.get("id")) for s in sessions]
                        except Exception:
                            pass
                    with self._lock:
                        self._snapshot["transcript"] = _cap(text)
                except Exception as exc:
                    with self._lock:
                        self._snapshot["transcript"] = f"Error: {exc}"
            self._refresh_tail(store, request, errors)
        else:
            with self._lock:
                self._snapshot["tail_status"] = None
                self._snapshot["tail_error"] = None
        with self._lock:
            self._snapshot["errors"] = errors
            self._snapshot["updated_at"] = now()
            self._snapshot["refresh_in_progress"] = False

    # -- live tail (spec §16.8); worker thread only --

    def _tail_status(self):
        return {
            "key": self._tail["key"], "offset": self._tail["offset"],
            "line_count": self._tail["line_count"], "following": self._tail["following"],
            "error": self._snapshot.get("tail_error"),
        }

    def _tail_reset(self, key, records, offset, stat, raw_lines=None, external_source=None):
        # R-A-02/R-A-03: the reset load and the delta share one renderer and one
        # redaction gate - every record is redacted before it is rendered, so no
        # line reaches the pane that redaction would change.
        if external_source:
            lines = render_external(external_source, records, self._tail_width)
        else:
            lines = render([redact(record) for record in records], width=self._tail_width)
        self._tail.update(key=key, gen=self._tail["gen"] + 1, elided=0,
                          line_count=len(lines), offset=offset,
                          ino=(stat.st_dev, stat.st_ino) if stat is not None else None)
        shown = [line[:TRANSCRIPT_CAP] for line in lines]
        self._tail_out.put({"gen": self._tail["gen"], "key": key, "kind": "reset",
                            "lines": shown})
        self._diagnostics = self._stderr_entries(raw_lines if raw_lines is not None else shown)[-DIAGNOSTICS_CAP:]
        with self._lock:
            self._snapshot["tail_error"] = None
            self._snapshot["tail_status"] = self._tail_status()
            self._snapshot["diagnostics"] = list(self._diagnostics)

    def _tail_append(self, key, text, new_offset, stat, external_source=None):
        # v1.15: the pane receives rendered lines; the raw JSONL delta is kept
        # only for stderr diagnostics (§16.10).
        self._tail["key"] = key
        self._tail["offset"] = new_offset
        if stat is not None:
            self._tail["ino"] = (stat.st_dev, stat.st_ino)
        raw_lines = [line for line in text.splitlines() if line.strip()]
        if external_source:
            new_lines = render_external_text(external_source, text, width=self._tail_width)
        else:
            new_lines = [render_text_line(line, self._tail_width) for line in raw_lines]
        new_lines = [line[:TRANSCRIPT_CAP] for line in new_lines]
        kept, dropped = tail_append(self._tail["line_count"], new_lines)
        if dropped:
            self._tail["elided"] += dropped
            self._tail_out.put({"gen": self._tail["gen"], "key": key, "kind": "elide",
                                "elided_n": self._tail["elided"]})
        if kept:
            self._tail_out.put({"gen": self._tail["gen"], "key": key, "kind": "append", "lines": kept})
        self._tail["line_count"] += len(kept)
        entries = self._stderr_entries(raw_lines[dropped:] if dropped else raw_lines)
        if entries:
            self._diagnostics = (self._diagnostics + entries)[-DIAGNOSTICS_CAP:]
        with self._lock:
            self._snapshot["tail_error"] = None
            self._snapshot["tail_status"] = self._tail_status()
            self._snapshot["diagnostics"] = list(self._diagnostics)

    def _refresh_tail(self, store, request, errors):
        """Live-tail update for the current transcript selection (worker thread)."""
        try:
            if request.get("mode") == "run":
                run_id, step = request["run"], request["step"]
                attempt = request.get("attempt")
                if attempt is None:
                    current = next((s for s in store.steps(run_id) if s["name"] == step), None)
                    attempt = current["current_attempt"] if current else None
                if attempt is None:
                    raise WorkflowError(f"Step {step} has no attempt yet, so no transcript.")
                path = transcript_path(store.directory, run_id, step, attempt)
                key = ("run", run_id, step, int(attempt))
                stat = backing_file(check_transcript_path(path)).stat()
                identity = (stat.st_dev, stat.st_ino)
                if self._tail["key"] == key and self._tail["ino"] == identity and stat.st_size >= self._tail["offset"]:
                    text, new_offset, truncated = read_transcript_from(path, self._tail["offset"])
                else:
                    text, new_offset, truncated = "", 0, True
                if truncated:
                    records = read_transcript(path)
                    recent = records[-TAIL_INITIAL_LINES:]
                    raw = [json.dumps(redact(record)) for record in recent]
                    self._tail_reset(key, recent, stat.st_size, stat, raw_lines=raw)
                else:
                    self._tail_append(key, text, new_offset, stat)
            else:
                source = request.get("source", "vibe")
                thread = request.get("thread")
                if not thread:
                    with self._lock:
                        self._snapshot["tail_status"] = None
                        self._snapshot["tail_error"] = None
                        self._snapshot["diagnostics"] = []
                    self._diagnostics = []
                    return
                home = agents.default_home()
                key = ("external", source, thread)
                if self._tail["key"] == key:
                    text, new_offset, truncated = READERS[source]["read_from"](home, thread, self._tail["offset"])
                else:
                    text, new_offset, truncated = "", 0, True
                if truncated:
                    records = READERS[source]["read"](home, thread)
                    recent = records[-TAIL_INITIAL_LINES:]
                    raw = [record["raw"] for record in recent]
                    self._tail_reset(key, recent, READERS[source]["size"](home, thread), None,
                                     raw_lines=raw, external_source=source)
                else:
                    self._tail_append(key, text, new_offset, None, external_source=source)
        except Exception as exc:
            # Tail error contract: tail_error + one errors entry; offset and
            # queued content are left unchanged, the next tick retries.
            with self._lock:
                self._snapshot["tail_error"] = str(exc)
                self._snapshot["tail_status"] = self._tail_status()
            errors.append(f"tail: {exc}")

    def _follow_selected_agent(self, store, rows, agent_id, force=False):
        """v1.13: selecting a console-run agent selects its run in the Runs tab
        and drives the Transcript tab selectors — mode "run", run, the step of
        the linked attempt, and the attempt id — so the transcript pane and the
        live tail (§16.8) follow the selected process. External/unmanaged rows
        change nothing. With force=False an already-following selection is left
        alone (a manual step change within the same attempt is kept).
        """
        row = next((r for r in rows if r.get("id") == agent_id), None)
        if row is None or not row.get("managed") or row.get("source") != "console-run":
            return
        run_id = row.get("run_id")
        if not run_id:
            return
        attempt_id = row.get("attempt_id")
        current_attempt = int(attempt_id) if attempt_id is not None else None
        with self._lock:
            current = dict(self._snapshot.get("transcript_request") or {})
        if not force and current.get("run") == run_id and current.get("attempt") == current_attempt:
            return
        step = None
        if attempt_id is not None:
            try:
                attempt = store.attempt(attempt_id)
                step = attempt.get("step") if attempt else None
            except Exception:
                step = None
        if step is None:
            try:
                steps = store.steps(run_id)
                step = next((s["name"] for s in steps if s.get("current_attempt")), None)
                if step is None and steps:
                    step = steps[0]["name"]
            except Exception:
                step = None
        with self._lock:
            self._snapshot["selected_run"] = run_id
            if step:
                self._snapshot["transcript_request"] = {
                    "mode": "run", "run": run_id, "step": step, "attempt": current_attempt,
                }

    def _agent_detail(self, store, rows, agent_id):
        """§16.9.1 agent detail: selected process, parent chain, subtree.

        Computed from the same pure in-memory live scan as the list — zero
        registry writes. Runs on the worker thread.
        """
        row = next((r for r in rows if r["id"] == agent_id), None)
        processes = agents.scan_procs(self._scan)
        lines = []
        if row is None:
            return "Agent not in the latest scan (gone)."
        lines.append(
            f"agent {row['id']}  kind {row.get('kind')}  pid {row.get('pid')}  "
            f"ppid {row.get('ppid')}  started {row.get('started') or '—'}"
        )
        lines.append(f"command {row.get('command') or ''}")
        if row.get("workspace"):
            lines.append(f"workspace {row['workspace']}")
        if not row.get("running"):
            lines.append("gone (not in the latest process scan)")
        chain = agents.parent_chain_lines(processes, row.get("pid"))
        lines.append("Parent chain:" if chain else "No parent chain.")
        lines.extend(chain)
        subtree = agents.subtree_lines(processes, row.get("pid"))
        lines.append("Subtree:" if subtree else "No child processes.")
        lines.extend(subtree)
        if row.get("managed") and row.get("source") == "console-run" and row.get("run_id"):
            lines.append(f"run {row['run_id']}  attempt {row.get('attempt_id')}")
            attempt = store.attempt(row["attempt_id"]) if row.get("attempt_id") else None
            if attempt and attempt.get("status") in ("running", "claimed"):
                lines.append(f"thread_id {attempt.get('thread_id') or '—'}  "
                             f"turn_id {attempt.get('turn_id') or '—'}")
        return "\n".join(lines)

    @staticmethod
    def _public_row(row):
        # Snapshot allowlist (spec 16.2): never expose the spawn argv (endpoint)
        # or anything from the tokens table; masked command only.
        public = {key: value for key, value in dict(row).items() if key != "endpoint"}
        public["interruptible"] = bool(
            row.get("managed") and row.get("source") == "console-run" and row.get("running")
        )
        return public
