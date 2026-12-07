# Design intent - the agent-monitoring surface

surface: agent-monitoring

**Design intent, shipped in `T1c`.** `python -m orchestration agent-monitoring`
opens a local desktop window over the control plane, `orchestration/monitor.py`
holds the model and `orchestration/monitoring_gui.py` is a thin tkinter view over
it. Part A section 16 is the norm home of every rule quoted below. The surface
itself shipped before this record: `T1c` registers it here, for the reason
`agents/product_designer.md` section 4 gives - a shipped surface owes the
design artefacts, not merely a registry line. No new code is written for this
increment and none is claimed. The as-built capture is
[`as-built/agent-monitoring.md`](as-built/agent-monitoring.md).

Derived from: ## 16. Monitoring GUI (L5 — implemented)

## 1. What the surface is

```text
$ python -m orchestration agent-monitoring [--interval SECONDS]
```

A local desktop monitoring GUI over the control plane. Section 16 states the
three facts this page starts from: the stack is **tkinter only** (Python
standard library, so the section 2 stdlib-only constraint is unchanged), the UI
text is English with text-only labels and no emoji, and a build without tkinter
gets a graceful `Error: …` fallback. Section 16.1 states the split: the model
takes the **workspace path** - never a shared `Store` - and creates its single
`Store` **on its one serial worker thread**, so no connection ever crosses
threads; the view imports only `tkinter`/`ttk` and `monitor`, never `state`,
`acp`, `agents`, `control` or `transcripts`.

## 2. The rules that bind the surface, quoted

| Rule | What it fixes | Anchor |
| --- | --- | --- |
| one model, one thread | all `Store`, `agents.*` and `control.*` calls happen on the single serial worker thread, through one task queue; a poll tick is **skipped while a previous tick is still running**, and the worker wraps each snapshot section in `except Exception` so the thread and the UI never die | section 16.1 |
| one snapshot read | `snapshot()` is the only snapshot read API: callable from the Tk thread, **never raises**, returns a deep-copied JSON-serializable dict, and keeps the last good snapshot plus `error`/`updated_at` on a refresh failure | section 16.1 |
| dispatch and failure | the `gui` subparser takes optional `--interval SECONDS` (positive number, else argparse exit 2), the module is imported lazily inside the branch, `ImportError` and `TclError` become `Error: …` on stderr with exit 1 and no traceback, a clean close returns 0 and `KeyboardInterrupt` returns 130 | section 16.1 |
| window and panes | window title `AcpGenerator — orchestration monitor — {workspace}`; minimum size 1024×640; one horizontal `PanedWindow`, left = agent list **plus the live-tail pane**, right = detail tabs, bottom = status bar; the left pane is itself a vertical `PanedWindow`, and the Interrupt button sits in an action strip at the bottom of the left frame, outside the vertical `PanedWindow` | section 16.2 |
| the agent list | a `Treeview` with columns `id` (12 chars), `tag` (managed or external), `kind`, `pid`, `source`, `last_seen`, `running` (running or not running) and `command` (truncated with ellipsis, the full masked command in the status bar on selection); rows come from `agents.list_agents(store, scan)` with **zero registry writes**, the poll never calls `detect_agents` or `heartbeat_managed`, and each row carries `interruptible = managed = 1 and source = 'console-run' and running = 1` | section 16.2 |
| the detail tabs | a `Notebook` with tabs **Threads / Runs / Transcript**, in that order; every pane renders through the shared `views.py` renderers so the CLI, MCP and GUI show identical text; transcript-sized panes apply the section 7 cap of 20 000 chars with the ASCII `... truncated ...` marker | section 16.2 |
| poll cadence | `after(interval_ms)` (default 2 000, `--interval` override) covers only pure reads - agents, runs and the selected run's status through the **pure-read** status path, and the transcript pane; the Tk event loop is never blocked on ACP or sqlite calls, and Treeview items are updated **in place keyed by agent id**, preserving selection, focus and scroll position | section 16.2 |
| what the GUI does not offer | run-level `stop`/`resume`/`retry` are **not** offered in the GUI; they are presented as unavailable with a pointer to the CLI and the MCP token path | section 16.2 |
| snapshot allowlist | snapshots exclude `agents.endpoint` and never read the `tokens` table; only the masked `command` is shown | section 16.2 |
| one mutating action | the Interrupt button is enabled only when the selected row has `interruptible = 1`, the disabled state carries a text explanation, `Ctrl+I` triggers it when enabled, and the button is disabled while an interrupt is in flight; the model calls `control.interrupt` regardless of button state, because the button is UX only | section 16.3 |
| the confirmation | a modal `messagebox.askyesno(..., default="no")` parented to the main window, title "Interrupt managed agent", buttons "Interrupt" / "Cancel", naming the agent id (12 chars), the kind, the pid, the linked run id and turn id plus the consequence; **no shortcut or auto path interrupts without this dialog** | section 16.3 |
| results are text-only | success gives the status bar plus an info dialog "Interrupt sent to {id12}."; a refusal gives an error dialog "Interrupt refused: {error}" and `snapshot()["interrupt"]` | section 16.3 |
| the designer gate | every change to this GUI - layout, widgets, actions, sorting, dialogs - is reviewed by the `product_designer` role before integration, in both dimensions: functionality and aesthetics; a GUI change without a designer review is not approvable | section 16.4 |
| never colour alone | the `managed`/`external` tag and the `running`/`not running` text are always present, and any colour is reinforcement only; the palette is the platform-default ttk theme with no hardcoded widget backgrounds | section 16.4 |
| full keyboard operability | the tab order is agent list → live tail → detail tabs → action buttons → status bar, the read-only `Text` panes are focusable and keyboard-scrollable, the arrow keys move the agent selection, `Enter` on a selected agent focuses its detail, `F5` is a manual refresh, `Ctrl+I` is Interrupt when enabled, `Esc` closes dialogs, the focus ring is visible everywhere, there is no keyboard trap, and a modal dialog returns focus to the invoking control | section 16.4 |
| the recorded limitation | screen-reader (NVDA/VoiceOver) support is **explicitly out of scope** for L5, because tkinter support is uneven, and is recorded as a known limitation | section 16.4 |
| fonts | fonts in pt, never px; the base font is the system default with nothing below 9 pt; the transcript pane uses `TkFixedFont` of at least 9 pt so the ASCII timeline aligns; `tk scaling` stays at the system value | section 16.4 |
| widgets | ttk only - `PanedWindow`, `Treeview`, `Notebook`, `Frame`, `Label`, `Button`, `Combobox`, `Scrollbar` - no Canvas custom drawing, no images or PIL, no icon fonts, text-only labels, English; the sole exception is a read-only `tk.Text` for the text panes | section 16.4 |
| key states | the first snapshot pending shows "Scanning…" / "Loading…"; each pane has an empty state reusing the CLI wording; errors render prefixed `Error:` in the status-bar error area and the relevant tab, and are never raised into the Tk loop | section 16.4 |
| the live tail | the left pane's bottom sash is the live tail of the transcript selected in the Transcript tab, the GUI equivalent of `tail -f`; `TAIL_INITIAL_LINES = 200` and `TAIL_MAX_LINES = 1000` are module-level constants, not CLI flags | section 16.8 |
| one renderer, one masking invariant | `R-A-02`: the live tail renders tailed lines through the same shared renderer as the CLI pretty mode, one label per record from the closed set of section 5.2 `R-A-01`; `R-A-03`: redaction is one invariant across the reset path, the delta path, the CLI pretty path, the MCP tool and this pane, with the masked form `key: ***REDACTED***` | section 16.8 |
| the tail widget | a read-only `tk.Text` with a vertical `Scrollbar` only, `wrap="word"`, no `xscrollcommand` and no horizontal scrollbar, headed by a `Label` naming the selected run, step and attempt or the source and thread, plus a text indicator `following` or `paused — scrolled up (scroll to bottom to resume)` | section 16.8 |
| the tail's errors | a read failure is caught by its own `try/except`, sets the single `tail_error` snapshot field plus one `errors` entry, leaves the offset and the existing content untouched, queues nothing and retries on the next tick | section 16.8 |
| selecting an agent | selection drives an agent detail area: the process itself, its parent chain up to the first ancestor outside the agent signatures, and its subtree as an indented ASCII tree with masked commands; empty states are `No child processes.` and `No parent chain.`, and a process that disappears between scan and render is shown as `gone` | section 16.9.1 |
| kill and prune are explicit | `Kill agent` acts on any registered row with a live pid behind a modal `askyesno(..., default="no")` titled "Kill agent process"; `Prune registry` runs the section 6.5 prune once per click and reports `gone N, pruned M`; nothing state-changing happens implicitly on a poll tick | section 16.9.3 |
| simplicity | one selection drives all panes, the action strip holds only Interrupt, Kill and Prune, and no widget outside the section 16.4 allowlist is added | section 16.9.4 |
| backend stderr | a backend's stderr is captured whenever the console or the GUI spawns or talks to it, never inherited silently and never lost; each captured line is classified `error`, `warn` or `info`, and for the GUI the diagnostics reach the snapshot's `errors` area | section 16.10 |
| the diagnostics format | backend diagnostics render in the live-tail pane with the newest at the bottom, each line `HH:MM:SS <- <classified message>`, with the same cap, the same ASCII `... truncated ...` marker and the same redaction at read time | section 16.10 |
| sorting on every pane | every column heading of the agent list, of the Runs tab (`id`, `kind`, `created`, `paused`) and of the Threads tab (`name`, `ok`, `threads`, `error`) is clickable and sorts the displayed rows - first click ascending, a second click on the same heading toggling to descending, numeric columns numerically and the others lexicographically case-insensitive; the sort is display-only and never writes | sections 16.2 and 16.11 |
| backend scope | this program never runs Codex or codex-acp: every Codex reference is read as **Vibe / vibe-acp**, and no codex or codex-acp string remains in user-facing GUI text or in the configured-server fixtures | section 16.11 |

Two boundaries are worth stating, because they are the authority's and not this
page's invention: the GUI never offers a run-level action (section 16.2), and
screen-reader support is a recorded limitation rather than a target
(section 16.4).

## 3. The shape of the window

The sketch below carries the panes and the order of section 16.2 and the action
strip of sections 16.3, 16.9.3 and 16.9.4. It names no string of its own: where
a caption is needed it uses the name the authority gives it.

```text
AcpGenerator — orchestration monitor — {workspace}          minimum 1024x640
+-----------------------------------------------------------+------------------+
| left pane: vertical PanedWindow                           | right pane:      |
|   top: agent list (Treeview)                              |   Notebook       |
|     id | tag | kind | pid | source | last_seen | running  |   Threads        |
|     | command (truncated with ellipsis)                   |   Runs           |
|   middle: agent detail (read-only tk.Text, section 16.9.1)|   Transcript     |
|   bottom: live tail of the selected transcript (16.8)     |                  |
|     headed by a Label naming the selection                |                  |
|     plus the following / paused indicator                 |                  |
|   action strip (outside the vertical PanedWindow):        |                  |
|     Interrupt | Kill | Prune                              |                  |
+-----------------------------------------------------------+------------------+
| status bar: last refresh, refreshed count, error area, prune report         |
+----------------------------------------------------------------------------+
```

## 4. Measurements this page declares

All commands were run on the acceptance host - win64 CPython 3.14.7 under WSL2 -
from a **temporary working directory** holding one empty `AGENTS.md`, so the
workspace guard of section 16.1 is satisfied and the store root is the temporary
directory, never the live one. `python` below is
`.venv/Scripts/python.exe`, and the probe scripts are P1 and P2 of section 4.1.

| Id | Command | Observed |
| --- | --- | --- |
| M14 | probe P1: an in-process build of `monitoring_gui.run()` with `Tk.mainloop` replaced by a no-op | `exit 0`; title `AcpGenerator — orchestration monitor — {workspace}`; `minsize (1024, 640)`; 10 widget classes, `Menu`, `TButton`, `TCombobox`, `TFrame`, `TLabel`, `TNotebook`, `TPanedwindow`, `TScrollbar`, `Text`, `Treeview`; the tabs `Threads`, `Runs`, `Transcript` in that order; 21 distinct `text` values, six of which are the generated variable names of the six selector comboboxes; 4 vertical `Scrollbar`s; 0 `Text` widgets carrying an `xscrollcommand`; `wrap="word"` on every `Text`; 4 `TButton`s, of which Interrupt and Kill are created `state="disabled"` and Prune and Refresh threads `state="normal"`; 4 `Text` widgets, every one of them `state="disabled"` |
| M15 | `python -m orchestration agent-monitoring --interval 0` in the same synthetic workspace | the `usage:` pair and `orchestration: error: --interval must be a positive number of seconds.` on stderr, exit `2`; the captured stderr holds 0 bytes outside `[ -~]` |
| M16 | `grep -n -e '^import' -e '^from' orchestration/monitoring_gui.py` | exactly one line, `13:from .monitor import MonitorModel, WorkflowError`: the only module-level import is the model, and `tkinter`, `ttk` and `font` are imported lazily inside `run()` so a build without tkinter reaches the `Error: …` fallback of section 16.1 |
| M17 | probe P2: the same build, then `root.update()` and a `tk_focusNext` walk from the root | 4 focus stops, `Treeview → TButton → TNotebook → TButton`, then the walk returns to the first; the read-only `Text` panes are not stops |

### 4.1 The two probes, verbatim

P1 walks the built window and prints its structure; P2 walks the focus chain.
Both patch `Tk.mainloop` to a no-op so the window is built and captured in
process, and both destroy the root instead of entering the event loop. Neither
probe writes to the store: the model is created by the shipped `run()` and
stopped by it.

```text
$ T=$(mktemp -d); touch "$T/AGENTS.md"; cd "$T"; python -B - "$T" <<'PY'
import sys, tkinter
sys.path.insert(0, "<repository root>")
from orchestration import monitoring_gui as gui

seen = []
Real = tkinter.Tk
class Recording(Real):
    def __init__(self, *a, **k):
        Real.__init__(self, *a, **k)
        seen.append(self)
tkinter.Tk = Recording
Real.mainloop = lambda self, *a, **k: None
print("exit", gui.run(sys.argv[1], interval=2.0))
root = seen[0]
print("title", root.title())
print("minsize", root.minsize())
def walk(w):
    for child in w.winfo_children():
        yield child
        yield from walk(child)
widgets = list(walk(root))
print("classes", sorted({w.winfo_class() for w in widgets}))
print("tabs", [nb.tab(t, "text") for nb in widgets
               if nb.winfo_class() == "TNotebook" for t in nb.tabs()])
def label_of(w):
    try:
        return str(w.cget("text"))
    except Exception:
        return ""
print("labels", len({label_of(w) for w in widgets if label_of(w)}))
print("scrollbars", sum(1 for w in widgets if w.winfo_class() == "TScrollbar"))
print("xscroll", sum(1 for w in widgets if w.winfo_class() == "Text"
                     and str(w.cget("xscrollcommand"))))
print("wrap", sorted({str(w.cget("wrap")) for w in widgets
                      if w.winfo_class() == "Text"}))
root.destroy()
PY
```

For P2 the same build is followed by `root.update()`, then:

```text
first = root.tk.call("tk_focusNext", root)
chain, current = [], first
while True:
    chain.append(root.tk.call("winfo", "class", current))
    current = root.tk.call("tk_focusNext", current)
    if str(current) == str(first) or len(chain) > 100:
        break
```

## 5. This page's own scenario-to-verdict table

`docs/design/wcag-2-2-aa-checklist.md` carries the six blocked subjects of
`BLK-WEB-RENDER` for the console and the two loopback pages, and its section 4
says the monitoring window is not covered there. Its header has no surface
column and its blocked subjects are criterion-keyed globally, so this page
carries its own table: one verdict token per row, from the same three evidence
classes, and a `measured` row cites an id declared in section 4.

| Subject | What is rendered | Verdict | Evidence |
| --- | --- | --- | --- |
| window and pane structure | the title, the minimum size, the panes, the tabs and the action strip as built | measured | M14 prints the title, `minsize (1024, 640)`, 10 widget classes, the tabs `Threads`, `Runs`, `Transcript` in that order, and 4 vertical scrollbars |
| the label set of the panes | the `text` of every label, button and tab the build creates | measured | M14 counts 21 distinct `text` values, six of them the generated variable names of the selector comboboxes and 15 of them real labels; the labels this page quotes at all are the authority's, and it quotes no string the authority does not state |
| the console output of the command | the `usage:` pair and the `--interval` refusal it prints | measured | M15: exit 2, the refusal sentence, and no byte outside `[ -~]` in the captured stderr |
| the module layering | the import lines of the view module | measured | M16: one module-level line, `from .monitor import MonitorModel, WorkflowError`, with `tkinter`, `ttk` and `font` imported lazily inside `run()` |
| no horizontal overflow, as structure | `wrap`, the scrollbars and the absence of an `xscrollcommand` | measured | M14: `wrap="word"` on every `Text`, 4 vertical scrollbars, and 0 `Text` widgets carrying an `xscrollcommand` |
| keyboard reachability in a headless capture | the focus stops the built window offers | proxy | M17 walks 4 stops and cycles; section 16.4 states a tab order and names the read-only `Text` panes as focusable, and the capture does not reproduce that, so this row claims nothing and the difference is a finding of section 7 |
| the interrupt gate | the enabled and disabled states of the Interrupt button | proxy | section 16.3 fixes the gate on `interruptible = 1` and the text of the disabled explanation; a headless capture cannot select a registry row, so the gate is quoted, not driven |
| the interrupt confirmation | the modal dialog, its title, its buttons and its default answer | proxy | section 16.3 fixes `askyesno(..., default="no")` and the text the dialog carries; a modal cannot be answered in a capture |
| contrast (1.4.3) | the contrast of every label and pane surface | blocked (BLK-WEB-RENDER) | rendered pixels; no in-process assertion stands in for them |
| non-text contrast (1.4.11) | pane boundaries, scrollbars and button edges | blocked (BLK-WEB-RENDER) | the boundaries are painted by the platform theme |
| 200 percent text (1.4.4) | the window at a doubled text size | blocked (BLK-WEB-RENDER) | a font-scaled render needs a mapped window and a measurement cycle |
| focus visibility (2.4.7) | the focus ring on the widgets that take focus | blocked (BLK-WEB-RENDER) | the ring is painted by the theme |
| screen-reader traversal (4.1.2) | the name, role and value an assistive technology announces | blocked (BLK-WEB-RENDER) | section 16.4 records screen-reader support as an explicit known limitation |
| target size (2.5.8) | the size of the three action buttons and of the scrollbars | blocked (BLK-WEB-RENDER) | a rendered size, not a declared one |
| hover and press rendering | the state rendering of the action buttons and of the tree headings | blocked (BLK-WEB-RENDER) | the ttk states are painted by the theme |
| the live tail's painted lines | the tail's rendered lines at the window's width | blocked (BLK-WEB-RENDER) | section 16.8 fixes the structure - one renderer `R-A-02`, one masking invariant `R-A-03`, `wrap="word"` - and the painted result is not observable in process |

## 6. Widening, narrowing and the minimum size

Section 16.4 keeps the fonts in pt and the base font at the system default, so
the window follows the platform's own scaling instead of a pixel layout, and
section 16.8 gives the tail `wrap="word"` with a vertical scrollbar only, so a
long line wraps instead of pushing the pane sideways. That is the structural
intent, and M14 measures the structural half of it. What the window looks like at
200 percent text, or with a longer label than the platform font draws, is a
rendered subject and stays `blocked (BLK-WEB-RENDER)`.

## 7. Fail-able check and honest limits

- Checked by machine today: the `surface:` marker set of this page, its single
  `Derived from:` locator resolving to exactly one authority heading, the
  `T1c` pin and the "design intent" label, the evidence-class table of
  section 5 - one permitted verdict token per row, every rendered subject
  reading exactly `blocked (BLK-WEB-RENDER)`, and every `measured` row naming an
  id that section 4 declares - and the rule that no conformance word sits on any
  line carrying a blocked token. Each of those has a planted-violation control
  that must redden it.
- Measured in process, not on screen: M14 to M17. They are captures of the
  shipped `run()` in this build, and they say what the code creates, not what a
  compositor paints.
- **A finding this page records and does not repair.** M17 walks four focus
  stops and returns to the first, and none of the read-only `Text` panes is
  among them, while section 16.4 states that the read-only `Text` panes are
  focusable and keyboard-scrollable. A keyboard user therefore cannot reach the
  agent detail, the live tail or the transcript with the keyboard in this build.
  The row stays `proxy`, no code is written for this increment, and the finding
  is handed to the next run's hands-on review - the capture is the evidence and
  this page states no repair.
- **Not measurable in this environment, and not claimed:** a build without
  tkinter and a window without a display. Section 16.1 fixes both refusals
  (`Error: …` on stderr, exit 1, no traceback); the acceptance host has a display
  and a working tkinter 9.0, so neither refusal was reproduced, and this page
  does not quote either sentence as observed.
- Not claimed: WCAG 2.2 AA conformance for this surface. Eight of the sixteen rows
  of section 5 are rendered subjects, denied by `BLK-WEB-RENDER`; what is
  measured is structure, the label set, the command's console output and the
  module layering.
- Not claimed: that the sketch of section 3 is byte-identical to the built
  window. The sketch is intent; the capture is
  [`as-built/agent-monitoring.md`](as-built/agent-monitoring.md).
