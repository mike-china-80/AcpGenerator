"""Thin tkinter view over MonitorModel (spec section 16).

Layering rule (static test): this module imports only tkinter/ttk/font and
.monitor — never state/acp/agents/control/transcripts. All untrusted content
(transcripts, scanned argv) is inserted into widgets as data only; no Tcl
eval/subst/call with script strings, no images. No sockets, no signals.

Since v1.15 the live tail shows the rendered lines the model produces
(`R-A-02`, Part A section 16.8), fitted to the pane's column width; the pane
owns no display shape of its own.
"""

from .monitor import MonitorModel, WorkflowError


AGENT_COLUMNS = ("id", "tag", "kind", "pid", "source", "last_seen", "running", "command")

CONSTRUCTOR = "FPS Mobility and Transports - DBBI"

# §16.8 (v1.15): the floor of the pane's column count, so a narrow window still
# renders a readable line instead of clipping the preserved head away.
PANE_MIN_COLUMNS = 20


def about_text(version: str) -> str:
    """Pure About text: application, embedded version, constructor (spec §16.12)."""
    return (
        "orchestration agent-monitoring\n"
        f"Version {version}\n"
        f"Constructor: {CONSTRUCTOR}"
    )


def run(workspace, interval=2.0) -> int:
    try:
        import tkinter as tk
        from tkinter import font as tkfont
        from tkinter import messagebox, ttk
    except ImportError as exc:
        raise WorkflowError(f"tkinter is not available in this Python build: {exc}")

    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise WorkflowError(f"No display available for the GUI: {exc}")
    root.title(f"AcpGenerator — orchestration monitor — {workspace}")
    root.minsize(1024, 640)

    from . import __version__

    menubar = tk.Menu(root)
    help_menu = tk.Menu(menubar, tearoff=0)
    help_menu.add_command(
        label="About",
        command=lambda: messagebox.showinfo("About", about_text(__version__), parent=root),
    )
    menubar.add_cascade(label="Help", menu=help_menu)
    root.config(menu=menubar)
    model = MonitorModel(workspace, interval=interval)

    paned = ttk.PanedWindow(root, orient="horizontal")
    paned.pack(fill="both", expand=True)

    # Left pane: vertical split — agent list (top) + live tail (bottom) — plus
    # the interrupt action strip at the very bottom (spec §16.2/§16.8).
    left = ttk.Frame(paned)
    left_paned = ttk.PanedWindow(left, orient="vertical")
    left_paned.pack(side="top", fill="both", expand=True)
    tree_frame = ttk.Frame(left_paned)
    tree = ttk.Treeview(tree_frame, columns=AGENT_COLUMNS, show="headings")

    def make_sorter(target, numeric_columns=()):
        # §16.2 (v1.8) / §16.11 (v1.11): every column heading sorts the pane; a
        # second click on the same heading toggles the direction. Numeric
        # columns sort numerically, others lexicographically case-insensitive.
        # Display-only reorder (tree.move); never writes to the store.
        state = {"column": None, "reverse": False}

        def sort_by(column):
            reverse = state["column"] == column and not state["reverse"]
            state["column"] = column
            state["reverse"] = reverse

            def sort_key(iid):
                value = target.set(iid, column)
                if column in numeric_columns:
                    try:
                        return (0, int(value), "")
                    except ValueError:
                        return (1, 0, value)
                return (0, 0, value.lower())

            children = sorted(target.get_children(""), key=sort_key, reverse=reverse)
            for index, iid in enumerate(children):
                target.move(iid, "", index)

        return sort_by

    sort_by = make_sorter(tree, numeric_columns=("pid",))

    for column, width in (("id", 110), ("tag", 80), ("kind", 130), ("pid", 60),
                          ("source", 110), ("last_seen", 150), ("running", 100), ("command", 320)):
        tree.heading(column, text=column, command=lambda c=column: sort_by(c))
        tree.column(column, width=width, stretch=column == "command")
    scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    left_paned.add(tree_frame, weight=3)
    # §16.9.1: agent detail area (below the list, above the live tail).
    detail_frame = ttk.Frame(left_paned)
    detail_header = ttk.Label(detail_frame, text="Agent detail — No agent selected.")
    detail_header.pack(side="top", fill="x")
    detail = tk.Text(detail_frame, height=8, wrap="word", state="disabled", font="TkFixedFont")
    detail_scroll = ttk.Scrollbar(detail_frame, orient="vertical", command=detail.yview)
    detail.configure(yscrollcommand=detail_scroll.set)
    detail.pack(side="left", fill="both", expand=True)
    detail_scroll.pack(side="right", fill="y")
    left_paned.add(detail_frame, weight=1)
    tail_frame = ttk.Frame(left_paned)
    tail_header = ttk.Label(tail_frame, text="Live tail — No transcript selected.")
    tail_header.pack(side="top", fill="x")
    tail_indicator = ttk.Label(tail_frame, text="following")
    tail_indicator.pack(side="top", fill="x")
    # §16.8 (v1.9): never overflow horizontally — wrap="word", vertical scrollbar
    # only, no horizontal scroll hook of any kind.
    tail = tk.Text(tail_frame, wrap="word", state="disabled", font="TkFixedFont")
    tail_scroll = ttk.Scrollbar(tail_frame, orient="vertical", command=tail.yview)
    tail.configure(yscrollcommand=tail_scroll.set)
    tail.pack(side="left", fill="both", expand=True)
    tail_scroll.pack(side="right", fill="y")
    left_paned.add(tail_frame, weight=2)
    actions = ttk.Frame(left)
    actions.pack(side="bottom", fill="x")
    interrupt_button = ttk.Button(actions, text="Interrupt (stop current turn)", state="disabled",
                                  command=lambda: on_interrupt())
    interrupt_button.pack(side="left", fill="x", expand=True)
    # §16.9.3 (v1.8): kill is an explicit on-demand action on any registered row.
    kill_button = ttk.Button(actions, text="Kill agent", state="disabled",
                             command=lambda: on_kill())
    kill_button.pack(side="left", fill="x", expand=True)
    # §16.9.3: prune is an explicit on-demand action, never called by the poll.
    prune_button = ttk.Button(actions, text="Prune registry", command=lambda: model.request_prune())
    prune_button.pack(side="left", fill="x", expand=True)
    paned.add(left, weight=1)

    # Right pane: Threads / Runs / Transcript tabs.
    notebook = ttk.Notebook(paned)
    threads_tab = ttk.Frame(notebook)
    runs_tab = ttk.Frame(notebook)
    transcript_tab = ttk.Frame(notebook)
    notebook.add(threads_tab, text="Threads")
    notebook.add(runs_tab, text="Runs")
    notebook.add(transcript_tab, text="Transcript")
    paned.add(notebook, weight=3)

    refresh_threads = ttk.Button(threads_tab, text="Refresh threads", command=model.request_discover)
    refresh_threads.pack(side="top", fill="x")
    threads_updated = ttk.Label(threads_tab, text="last discovered: never")
    threads_updated.pack(side="top", fill="x")
    threads_tree = ttk.Treeview(threads_tab, columns=("name", "ok", "threads", "error"), show="headings")
    sort_threads = make_sorter(threads_tree, numeric_columns=("threads",))
    for column in ("name", "ok", "threads", "error"):
        threads_tree.heading(column, text=column, command=lambda c=column: sort_threads(c))
    threads_tree.pack(side="top", fill="both", expand=True)

    runs_tree = ttk.Treeview(runs_tab, columns=("id", "kind", "created", "paused"), show="headings")
    sort_runs = make_sorter(runs_tree)
    for column in ("id", "kind", "created", "paused"):
        runs_tree.heading(column, text=column, command=lambda c=column: sort_runs(c))
    runs_tree.pack(side="top", fill="x")
    status_text = tk.Text(runs_tab, height=8, wrap="word", state="disabled")
    status_text.pack(side="top", fill="both", expand=True)

    selectors = ttk.Frame(transcript_tab)
    selectors.pack(side="top", fill="x")
    mode_var = tk.StringVar(value="run")
    run_var = tk.StringVar()
    step_var = tk.StringVar()
    attempt_var = tk.StringVar()
    source_var = tk.StringVar(value="vibe")
    thread_var = tk.StringVar()
    ttk.Label(selectors, text="mode").grid(row=0, column=0)
    mode_box = ttk.Combobox(selectors, textvariable=mode_var, values=["run", "external"], state="readonly")
    mode_box.grid(row=0, column=1)
    ttk.Label(selectors, text="run").grid(row=0, column=2)
    run_box = ttk.Combobox(selectors, textvariable=run_var, state="readonly")
    run_box.grid(row=0, column=3)
    ttk.Label(selectors, text="step").grid(row=0, column=4)
    step_box = ttk.Combobox(selectors, textvariable=step_var, state="readonly")
    step_box.grid(row=0, column=5)
    ttk.Label(selectors, text="attempt").grid(row=0, column=6)
    attempt_box = ttk.Combobox(selectors, textvariable=attempt_var, state="readonly")
    attempt_box.grid(row=0, column=7)
    ttk.Label(selectors, text="source").grid(row=1, column=0)
    source_box = ttk.Combobox(selectors, textvariable=source_var, values=["vibe"], state="readonly")
    source_box.grid(row=1, column=1)
    ttk.Label(selectors, text="thread").grid(row=1, column=2)
    thread_box = ttk.Combobox(selectors, textvariable=thread_var, state="readonly")
    thread_box.grid(row=1, column=3)
    # §16.9.2 (v1.9): the Transcript pretty pane never overflows horizontally and
    # auto-scrolls with new entries (same following semantics as the live tail).
    transcript_indicator = ttk.Label(transcript_tab, text="following")
    transcript_indicator.pack(side="top", fill="x")
    transcript_text = tk.Text(transcript_tab, wrap="word", state="disabled", font="TkFixedFont")
    transcript_scroll = ttk.Scrollbar(transcript_tab, orient="vertical", command=transcript_text.yview)
    transcript_text.configure(yscrollcommand=transcript_scroll.set)
    transcript_text.pack(side="left", fill="both", expand=True)
    transcript_scroll.pack(side="right", fill="y")

    # Status bar.
    status_var = tk.StringVar(value="Loading…")
    error_var = tk.StringVar(value="")
    prune_var = tk.StringVar(value="")
    detail_state = {"agent": ()}
    ttk.Label(root, textvariable=status_var).pack(side="bottom", fill="x")
    ttk.Label(root, textvariable=prune_var).pack(side="bottom", fill="x")
    ttk.Label(root, textvariable=error_var).pack(side="bottom", fill="x")

    def push_transcript_request():
        if mode_var.get() == "run":
            if run_var.get() and step_var.get():
                attempt = int(attempt_var.get()) if attempt_var.get().isdigit() else None
                model.set_transcript({"mode": "run", "run": run_var.get(), "step": step_var.get(), "attempt": attempt})
        else:
            model.set_transcript({"mode": "external", "source": source_var.get(), "thread": thread_var.get() or None})

    for widget in (mode_box, run_box, step_box, attempt_box, source_box, thread_box):
        widget.bind("<<ComboboxSelected>>", lambda _e: push_transcript_request())

    def on_interrupt():
        selection = tree.selection()
        if not selection:
            return
        row = next((a for a in model.snapshot()["agents"] if a["id"] == selection[0]), None)
        if row is None or not row.get("interruptible"):
            return
        answer = messagebox.askyesno(
            "Interrupt managed agent",
            f"Send ACP turn/interrupt to managed agent {row['id'][:12]} ({row.get('kind')}, "
            f"pid {row.get('pid')})? This interrupts the agent's current turn and cannot be "
            "undone from this window.",
            default="no", icon="warning",
        )
        if answer:
            model.request_interrupt(row["id"])

    def on_kill():
        selection = tree.selection()
        if not selection:
            return
        row = next((a for a in model.snapshot()["agents"] if a["id"] == selection[0]), None)
        if row is None or row.get("pid") is None or not row.get("running"):
            return
        answer = messagebox.askyesno(
            "Kill agent process",
            f"Terminate the process tree of agent {row['id'][:12]} ({row.get('kind')}, "
            f"pid {row.get('pid')})? This kills the process and cannot be undone.",
            default="no", icon="warning",
        )
        if answer:
            model.request_kill(row["id"])

    def update_tree(target, rows, key):
        existing = set(target.get_children())
        seen = set()
        for row in rows:
            item = str(row.get(key, ""))
            seen.add(item)
            values = tuple(str(row.get(column, "")) for column in target["columns"])
            if item in existing:
                target.item(item, values=values)
            else:
                target.insert("", "end", iid=item, values=values)
        for item in existing - seen:
            target.delete(item)

    def set_text(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text or "")
        widget.configure(state="disabled")

    tail_state = {"gen": 0, "key": None, "elided": 0, "following": True}
    # §16.8 (v1.15): the panes fit rendered lines to the live tail's column
    # count. TkFixedFont is monospace, so one glyph measure is one column; a
    # new width re-reads the tail at that width in the model.
    tail_font = tkfont.Font(root=root, font="TkFixedFont")
    pane_state = {"columns": None}

    def sync_pane_width():
        pixels = tail.winfo_width()
        if pixels <= 1:  # not mapped yet
            return
        columns = max(PANE_MIN_COLUMNS, pixels // max(1, tail_font.measure("0")))
        if columns != pane_state["columns"]:
            pane_state["columns"] = columns
            model.set_tail_width(columns)

    def tail_mutate(fn):
        # Tk ignores insert/delete on a disabled Text: toggle around each mutation.
        tail.configure(state="normal")
        try:
            fn()
        finally:
            tail.configure(state="disabled")

    def format_tail_key(key):
        if key is None:
            return "No transcript selected."
        if key[0] == "run":
            return f"{key[1]}/{key[2]}/attempt {key[3]}"
        return f"external {key[1]}/{key[2]}"

    def apply_tail_messages(snap):
        status = snap.get("tail_status")
        if status is None:
            if tail_state["key"] is not None:
                tail_state.update(gen=0, key=None, elided=0)
                tail_mutate(lambda: tail.delete("1.0", "end"))
                tail_header.configure(text="Live tail — No transcript selected.")
            return
        tail_header.configure(text="Live tail — " + format_tail_key(status["key"]))
        # Sample following BEFORE this tick's inserts (yview()[1] == 1.0 = at end).
        following = tail.yview()[1] == 1.0
        if following != tail_state["following"]:
            tail_state["following"] = following
            model.set_tail_following(following)
            tail_indicator.configure(
                text="following" if following else "paused — scrolled up (scroll to bottom to resume)"
            )
        for msg in model.tail_messages():
            if msg["kind"] == "reset":
                tail_state.update(gen=msg["gen"], key=msg["key"], elided=0)
                lines = msg["lines"]
                tail_mutate(lambda: (tail.delete("1.0", "end"),
                                     [tail.insert("end", line + "\n") for line in lines]))
                tail.yview_moveto(1.0)
            elif msg["gen"] == tail_state["gen"] and msg["key"] == tail_state["key"]:
                if msg["kind"] == "append":
                    lines = msg["lines"]
                    tail_mutate(lambda: [tail.insert("end", line + "\n") for line in lines])
                    if tail_state["following"]:
                        tail.yview_moveto(1.0)
                elif msg["kind"] == "elide":
                    drop = msg["elided_n"] - tail_state["elided"]
                    tail_state["elided"] = msg["elided_n"]
                    marker = f"... {msg['elided_n']} earlier lines elided ...\n"

                    def do_elide(drop=drop, marker=marker):
                        first = "2.0" if tail.get("1.0", "2.0").startswith("...") else "1.0"
                        tail.delete(first, f"{first}+{drop}l")
                        if tail.get("1.0", "2.0").startswith("..."):
                            tail.delete("1.0", "2.0")
                        tail.insert("1.0", marker)

                    tail_mutate(do_elide)
                    if tail_state["following"]:
                        tail.yview_moveto(1.0)
        if snap.get("tail_error"):
            tail_indicator.configure(text=f"following  Error: {snap['tail_error']}")

    def tick():
        snap = model.snapshot()
        agents_rows = [
            {
                "id": row["id"], "tag": "managed" if row.get("managed") else "external",
                "kind": row.get("kind"), "pid": row.get("pid"), "source": row.get("source"),
                "last_seen": row.get("last_seen"), "running": "running" if row.get("running") else "not running",
                "command": (row.get("command") or "")[:60],
            }
            for row in snap["agents"]
        ]
        update_tree(tree, agents_rows, "id")
        selected = set(tree.selection())
        if selected != set(detail_state["agent"] or ()):
            detail_state["agent"] = tuple(selected)
            model.select_agent(next(iter(selected)) if len(selected) == 1 else None)
        if snap.get("agent_detail") is not None:
            detail_header.configure(
                text="Agent detail — " + (detail_state["agent"][0] if detail_state["agent"] else "—")
            )
            set_text(detail, snap["agent_detail"])
        prune = snap.get("prune") or {}
        prune_button.configure(state="disabled" if prune.get("pending") else "normal")
        if prune.get("ok") is not None and prune.get("message"):
            prune_var.set(prune["message"])
        interrupt = snap.get("interrupt") or {}
        interruptible = any(
            row["id"] in selected and row.get("interruptible") for row in snap["agents"]
        )
        interrupt_button.configure(state="normal" if interruptible and not interrupt.get("pending") else "disabled")
        kill = snap.get("kill") or {}
        killable = any(
            row["id"] in selected and row.get("pid") is not None and row.get("running")
            for row in snap["agents"]
        )
        kill_button.configure(state="normal" if killable and not kill.get("pending") else "disabled")
        if snap.get("threads") is not None:
            server_rows = [
                {"name": s.get("name"), "ok": "ok" if s.get("ok") else "no",
                 "threads": len(s.get("threads") or []), "error": s.get("error") or ""}
                for s in snap["threads"].get("servers", [])
            ]
            update_tree(threads_tree, server_rows, "name")
            threads_updated.configure(text=f"last discovered: {snap.get('threads_updated_at') or 'never'}")
        elif snap.get("threads") is None and not snap.get("errors"):
            threads_tree.delete(*threads_tree.get_children())
        run_rows = [
            {"id": r["id"], "kind": r["kind"], "created": r["created"], "paused": r["paused"]}
            for r in snap["runs"]
        ]
        update_tree(runs_tree, run_rows, "id")
        run_box.configure(values=[r["id"] for r in snap["runs"]])
        step_box.configure(values=snap.get("steps") or [])
        attempt_box.configure(values=[str(a) for a in snap.get("attempts") or []])
        thread_box.configure(values=snap.get("sessions") or [])
        # v1.13: the selected console-run agent drives the Runs tab selection
        # and the Transcript selectors — echo the model state into the widgets
        # (user edits are pushed to the model first, so this echo is a no-op
        # for them and only materializes the agent-driven follow).
        selected_run = snap.get("selected_run")
        if selected_run and runs_tree.selection() != (selected_run,):
            runs_tree.selection_set(selected_run)
        request = snap.get("transcript_request") or {}
        if request.get("mode") == "run":
            want = ("run", request.get("run") or "", request.get("step") or "",
                    str(request["attempt"]) if request.get("attempt") is not None else "")
            if (mode_var.get(), run_var.get(), step_var.get(), attempt_var.get()) != want:
                mode_var.set(want[0])
                run_var.set(want[1])
                step_var.set(want[2])
                attempt_var.set(want[3])
        elif request.get("mode") == "external":
            if mode_var.get() != "external":
                mode_var.set("external")
            if source_var.get() != request.get("source", "vibe"):
                source_var.set(request.get("source", "vibe"))
            if thread_var.get() != (request.get("thread") or ""):
                thread_var.set(request.get("thread") or "")
        if snap.get("status"):
            set_text(status_text, snap["status"])
        if snap.get("transcript"):
            # §16.9.2 (v1.9): sample following BEFORE this tick's rewrite
            # (yview()[1] == 1.0 = at the bottom), then auto-scroll only while
            # following; otherwise show the paused indicator.
            transcript_following = transcript_text.yview()[1] == 1.0
            transcript_indicator.configure(
                text="following" if transcript_following
                else "paused — scrolled up (scroll to bottom to resume)"
            )
            set_text(transcript_text, snap["transcript"])
            if transcript_following:
                transcript_text.yview_moveto(1.0)
        apply_tail_messages(snap)
        sync_pane_width()
        managed = sum(1 for row in snap["agents"] if row.get("managed"))
        status_var.set(
            f"{workspace}  last refresh {snap.get('updated_at') or '—'}  "
            f"detected {len(snap['agents'])}, managed {managed}"
            + ("  refreshing…" if snap.get("refresh_in_progress") else "")
        )
        error_var.set("  ".join(f"Error: {e}" for e in snap.get("errors") or []))
        root.after(max(200, int(interval * 1000)), tick)

    def on_runs_select(_event):
        selection = runs_tree.selection()
        if selection:
            model.select_run(selection[0])

    runs_tree.bind("<<TreeviewSelect>>", on_runs_select)
    root.bind("<F5>", lambda _e: model.refresh_async())
    root.bind("<Control-i>", lambda _e: on_interrupt())
    root.bind("<Control-k>", lambda _e: on_kill())

    def on_close():
        model.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.after(200, tick)
    try:
        root.mainloop()
    finally:
        model.stop()
    return 0
