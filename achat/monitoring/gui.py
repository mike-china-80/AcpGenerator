"""The local monitoring window: a tkinter-free view-model and a thin Tk view.

Every rule the window shows lives in :class:`ViewModel`, which touches no widget,
so the tail cap, the rotation reset, the redaction at read, the derived
``uncertain`` marker, the key map and the modal default are provable without a
display (``R37``, ``G42``). ``tkinter`` is named by :func:`main` only, and only
inside a function body: the 3.11 interpreter has no tkinter, so a module-level
import would make the verb unimportable instead of a clean ``Error: `` line with
exit ``1`` (``R21``, ``spec:50``). Focus order, focus visibility and contrast are
properties of the widgets and stay **declared blocked**, never passed.

The window reads. Every poll opens one fresh ``mode=ro`` store through the
factory, reads every run and closes it again, so a slow frame can neither starve
the writer's commit nor clear a hot journal: ``allow_recovery`` is ``False``
here, unlike the CLI's read verbs. The single mutating action is the stop
request of ``spec:6``, and it is reachable only behind the modal whose default
answer is No. The window issues and consumes no token: it is never the
confirmation channel of the token gate and it never confirms one.

State is carried by text, never by colour alone: a row spells ``running``,
``uncertain`` or ``failed``, and the transcript prints ``uncertain`` as a text
marker, so a monochrome or inverted screen loses nothing.
"""

from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import NamedTuple

from .. import errors
from ..presentation import clock, printable
from . import record, state, transcripts, views

TITLE = "achat monitor"
ERROR_PREFIX = "Error: "
TAIL_CAP = 1000
UNCERTAIN = "uncertain"
UNKNOWN_CLOCK = "--:--:--"
INTERRUPTIBLE_STATES = ("running", "uncertain")
ACTION_REFRESH = "refresh"
ACTION_INTERRUPT = "interrupt"
EVENT_POLL = "poll"
EVENT_REFRESH = "refresh"
EVENT_INTERRUPT = "interrupt"
EVENT_TAIL = "tail"
HEADER = "{runs} runs  Permissions: {verdict}  updated {stamp}"
INTERRUPT_PROMPT = (
    "Stop run {run} ({kind}, {state})? The worker stops at its next milestone "
    "and this cannot be undone from this window."
)
TK_UNAVAILABLE = "the monitoring window needs tkinter, which this Python does not provide."
DISPLAY_UNAVAILABLE = "the monitoring window needs a display, which this session does not provide."


class RunRow(NamedTuple):
    """One row of the run list: the identity, the kind and the derived state."""

    id: str
    kind: str
    state: str


class ViewModel:
    """The window's rules, with no widget in sight: every frame is re-read.

    ``factory`` is ``record.store_factory`` or its equal: ``factory(root,
    read_only=True, allow_recovery=False)`` yields a reader and ``factory(root)``
    yields the writer the one mutating action needs. ``confirm(prompt, default)``
    is the modal seam: it returns the operator's answer, and ``None`` means there
    is no confirmation channel at all, so every interrupt is refused - which is
    the headless default and the reason nothing mutates without the modal.
    ``listener(event, payload)`` is the redraw seam; it hears ``poll``,
    ``refresh``, ``interrupt`` and ``tail``.
    """

    KEY_MAP = {"<F5>": ACTION_REFRESH, "<Control-i>": ACTION_INTERRUPT}
    MODAL_DEFAULT = "no"

    def __init__(self, factory, root=None, interval=1.0, listener=None, confirm=None):
        """Bind one factory and one state root, then read the first frame at once."""

        self._factory = factory
        self._root = state.state_root() if root is None else Path(root)
        self.interval = float(interval)
        self._listener = listener
        self._confirm = confirm
        self._moment = datetime.now(timezone.utc)
        self._permissions = state.PERMISSIONS_UNMEASURED
        self._snapshot = []
        self._buffers = {}
        self.problem = ""
        self.poll(self._moment)

    def poll(self, moment=None):
        """Re-read every run through one read-only store; a refused frame is skipped.

        ``problem`` carries the refusal of the frame that could not be read and
        the previous rows stay, so a poll never turns a transient writer into a
        window that stops answering (the rule of :mod:`achat.monitoring.monitor`).
        """

        self._moment = datetime.now(timezone.utc) if moment is None else moment
        try:
            self._permissions = state.measure_permissions(self._root)
        except OSError:
            self._permissions = state.PERMISSIONS_UNMEASURED
        snapshot = []
        try:
            with self._factory(self._root, read_only=True, allow_recovery=False) as store:
                for run in store.runs():
                    snapshot.append(self._frame(store, run))
        except (errors.AchatError, OSError) as error:
            self.problem = _message(error)
            self._emit(EVENT_POLL, self._summary())
            return
        self._snapshot = snapshot
        self.problem = ""
        self._emit(EVENT_POLL, self._summary())

    def header(self):
        """``<runs> runs  Permissions: <verdict>  updated <HH:MM:SS>``."""

        return HEADER.format(
            runs=len(self._snapshot), verdict=self._permissions, stamp=self._stamp()
        )

    def runs(self):
        """One row per run: its id, its kind and the state the frame derives."""

        return [RunRow(run["id"], run["kind"], run["state"]) for run in self._snapshot]

    def tail(self, run_id, step=None):
        """The live tail of one transcript, capped at :data:`TAIL_CAP` lines.

        ``step=None`` selects the newest step that has an attempt, else the first
        step, exactly as ``transcript`` does. The lines come from the product
        reader, so they are redacted at read and printable, and a rotation
        restarts the buffer at the live file instead of replaying an archive.
        """

        selected = self._selection(run_id, step)
        if selected is None:
            return []
        return list(self._lines(run_id, selected[0], selected[1]))

    def tail_marker(self, run_id, step=None):
        """``uncertain`` when ``views.is_uncertain`` derives it, else the empty text."""

        selected = self._selection(run_id, step)
        if selected is None:
            return ""
        _step, _ordinal, status, started = selected
        if str(status) == "running" and views.is_uncertain(started, self._moment):
            return UNCERTAIN
        return ""

    def interrupt(self, run_id):
        """The one mutating action: ask first, then record a stop request.

        Without an answer - no seam, a No, a run that is not live any more or a
        store that refuses the write - the method returns ``False`` and changes
        nothing at all.
        """

        run = self._find(run_id)
        if run is None or run["state"] not in INTERRUPTIBLE_STATES:
            return False
        prompt = INTERRUPT_PROMPT.format(run=run["id"], kind=run["kind"], state=run["state"])
        if not self._confirmed(prompt):
            return False
        if state.root_status(self._root) != state.ROOT_OK:
            self.problem = "the run state cannot be read any more"
            return False
        try:
            with self._factory(self._root) as store:
                store.request_stop(run["id"])
        except (errors.AchatError, OSError) as error:
            self.problem = _message(error)
            return False
        self.problem = ""
        self.poll()
        self._emit(EVENT_INTERRUPT, {"run": run["id"], "applied": True})
        return True

    def refresh(self, moment=None):
        """``<F5>``: re-read every run now and say so to the listener."""

        self.poll(moment)
        self._emit(EVENT_REFRESH, self._summary())
        return self.runs()

    def action(self, name, run_id=None):
        """Dispatch one key-map action name; an unknown name changes nothing."""

        if name == ACTION_REFRESH:
            self.refresh()
            return True
        if name == ACTION_INTERRUPT and run_id is not None:
            return self.interrupt(run_id)
        return False

    def _frame(self, store, run):
        """The per-run snapshot of one poll: what a frame needs and nothing more."""

        rows = views.latest_rows(store.status_rows(run["id"]))
        attempts = {}
        for row in rows:
            attempts[str(row["step"])] = {
                "ordinal": None if row["ordinal"] is None else int(row["ordinal"]),
                "status": None if row["ordinal"] is None else str(row["attempt_status"]),
                "started": None if row["ordinal"] is None else row["started"],
            }
        derived = views.run_state(rows, run["stopped"])
        if derived == "running" and any(
            attempt["status"] == "running"
            and views.is_uncertain(attempt["started"], self._moment)
            for attempt in attempts.values()
        ):
            derived = UNCERTAIN
        return {
            "id": printable(run["id"]),
            "kind": printable(run["kind"]),
            "state": derived,
            "steps": tuple(str(row["name"]) for row in store.steps(run["id"])),
            "attempts": attempts,
        }

    def _find(self, run_id):
        wanted = printable(run_id)
        return next((run for run in self._snapshot if run["id"] == wanted), None)

    def _attempt(self, run, step):
        attempt = run["attempts"].get(str(step))
        if attempt is None or attempt["ordinal"] is None:
            return None
        return attempt

    def _selection(self, run_id, step=None):
        """The ``(step, ordinal, status, started)`` the tail shows, or ``None``."""

        run = self._find(run_id)
        if run is None or not run["steps"]:
            return None
        if step is None:
            step = next(
                (name for name in reversed(run["steps"]) if self._attempt(run, name) is not None),
                run["steps"][0],
            )
        attempt = self._attempt(run, step)
        if attempt is None:
            return None
        return step, attempt["ordinal"], attempt["status"], attempt["started"]

    def _lines(self, run_id, step, ordinal):
        """Read one transcript's tail, restarting it when the file was rotated.

        A rotation publishes an archive and then truncates the live file, so the
        buffer restarts when the archive set changes or when the live file
        shrinks; the restart point is the end of the archive, which leaves the
        tail showing the records the live file has taken since. The reader
        redacts and the renderer filters, and this boundary filters again so that
        no control character ever reaches a widget (``spec:24``, ``R22``).
        """

        key = (str(run_id), str(step), int(ordinal))
        try:
            path = transcripts.transcript_path(self._root, run_id, step, ordinal)
            archives = tuple(entry.name for entry in transcripts.archives(path))
            size = path.stat().st_size if path.is_file() else 0
            records = transcripts.read_transcript(path)
        except (errors.AchatError, OSError):
            self._buffers.pop(key, None)
            return []
        previous = self._buffers.get(key)
        base = 0 if previous is None else previous["base"]
        reset = previous is None
        if previous is not None and (
            archives != previous["archives"]
            or size < previous["size"]
            or len(records) < previous["total"]
        ):
            base = len(records)
            reset = True
        if previous is not None and not reset and len(records) == previous["total"]:
            lines = previous["lines"]
        else:
            lines = [printable(text) for text in transcripts.render(records[base:][-TAIL_CAP:])]
            lines = lines[-TAIL_CAP:]
        self._buffers[key] = {
            "archives": archives,
            "size": size,
            "base": base,
            "total": len(records),
            "lines": lines,
        }
        self._emit(
            EVENT_TAIL,
            {
                "run": str(run_id),
                "step": str(step),
                "ordinal": int(ordinal),
                "lines": len(lines),
                "reset": reset,
            },
        )
        return lines

    def _confirmed(self, prompt):
        if self._confirm is None:
            return False
        return bool(self._confirm(prompt, self.MODAL_DEFAULT))

    def _stamp(self):
        return clock(state.now(self._moment)) or UNKNOWN_CLOCK

    def _summary(self):
        return {
            "runs": len(self._snapshot),
            "permissions": self._permissions,
            "updated": self._stamp(),
            "problem": self.problem,
        }

    def _emit(self, event, payload):
        if self._listener is None:
            return
        self._listener(event, dict(payload))


def _message(error):
    """The printable text of a refusal, never a path and never a credential."""

    return printable(getattr(error, "message", str(error)))


def _unavailable(message):
    """``Error: <message>`` on stderr and exit ``1``: the ``spec:50`` GUI prefix."""

    print(f"{ERROR_PREFIX}{message}", file=sys.stderr)
    return 1


def main(root=None, interval=1.0):
    """Open the read-only window and poll at ``interval`` until it closes.

    tkinter is imported here and nowhere at module level, so an interpreter
    without it, or a session without a display, answers ``Error: <message>`` on
    stderr with exit ``1`` instead of a traceback (``R21``).
    """

    try:
        import tkinter
        from tkinter import messagebox
    except ImportError:
        return _unavailable(TK_UNAVAILABLE)
    model = ViewModel(
        record.store_factory,
        root=root,
        interval=interval,
        confirm=lambda prompt, default: messagebox.askyesno(
            TITLE, prompt, default=default, icon="warning"
        ),
    )
    try:
        window = tkinter.Tk()
    except tkinter.TclError:
        return _unavailable(DISPLAY_UNAVAILABLE)
    try:
        _TkView(window, model, tkinter).run()
    finally:
        window.destroy()
    return 0


class _TkView:
    """The thin view: widgets, bindings and the after loop, and no rules."""

    def __init__(self, window, model, tkinter):
        from tkinter import ttk

        self.window = window
        self.model = model
        window.title(TITLE)
        self.header = tkinter.Label(window, text="", anchor="w")
        self.header.pack(fill="x")
        self.status = tkinter.Label(window, text="", anchor="w")
        self.status.pack(fill="x")
        self.marker = tkinter.Label(window, text="", anchor="w")
        self.marker.pack(fill="x")
        self.runs = ttk.Treeview(
            window, columns=("id", "kind", "state"), show="headings", selectmode="browse"
        )
        for column, width in (("id", 200), ("kind", 140), ("state", 140)):
            self.runs.heading(column, text=column)
            self.runs.column(column, width=width, anchor="w")
        self.runs.pack(fill="both", expand=True)
        self.transcript = tkinter.Text(window, wrap="none", height=18, state="disabled")
        self.transcript.pack(fill="both", expand=True)
        for sequence, action in sorted(model.KEY_MAP.items()):
            window.bind(sequence, lambda _event, action=action: self.act(action))
        window.protocol("WM_DELETE_WINDOW", self.close)
        self.closed = False

    def selected(self):
        """The run the keyboard actions aim at, or ``None``."""

        selection = self.runs.selection()
        return selection[0] if selection else None

    def act(self, action):
        """One key-map action aimed at the selected run, then a redraw."""

        self.model.action(action, self.selected())
        self.draw()

    def draw(self):
        """Copy the view-model's frame into the widgets; text carries the state."""

        self.header.configure(text=self.model.header())
        rows = self.model.runs()
        seen = set()
        for row in rows:
            seen.add(row.id)
            values = (row.id, row.kind, row.state)
            if self.runs.exists(row.id):
                self.runs.item(row.id, values=values)
            else:
                self.runs.insert("", "end", iid=row.id, values=values)
        for item in set(self.runs.get_children()) - seen:
            self.runs.delete(item)
        problem = "" if not self.model.problem else ERROR_PREFIX + self.model.problem
        self.status.configure(text=problem)
        run = self.selected() or (rows[0].id if rows else None)
        self.marker.configure(text="" if run is None else self.model.tail_marker(run))
        lines = [] if run is None else self.model.tail(run)
        self.transcript.configure(state="normal")
        self.transcript.delete("1.0", "end")
        self.transcript.insert("end", "\n".join(lines))
        self.transcript.configure(state="disabled")

    def tick(self):
        """One read-only frame, then the next one after the interval."""

        if self.closed:
            return
        self.model.poll()
        self.draw()
        self.window.after(max(200, int(self.model.interval * 1000)), self.tick)

    def close(self):
        self.closed = True
        self.window.destroy()

    def run(self):
        """Draw one frame, start the loop and return when the window closes."""

        self.draw()
        self.window.after(max(200, int(self.model.interval * 1000)), self.tick)
        self.window.mainloop()
