# As built - the agent-monitoring surface

as-built: agent-monitoring

**As-built record, not design intent.** This page records what the shipped
`python -m orchestration agent-monitoring` creates and prints, captured in
process in this build. The intent page is [`../agent-monitoring.md`](../agent-monitoring.md)
(`T1c`); the four measurements below are declared there, in its section 4, and
are cited here by id rather than restated as a second table. No new code is
written for this increment, and no line of this page claims one: the surface
shipped before the page and the page catches up with it.

Derived from: ## 16. Monitoring GUI (L5 — implemented)

## 1. What the operator runs

| Item | As built | Source |
| --- | --- | --- |
| command | `python -m orchestration agent-monitoring [--interval SECONDS]` | section 16 |
| the model | `orchestration/monitor.py` holds `MonitorModel`, which takes the workspace path and creates its single `Store` on its one serial worker thread | section 16.1 |
| the view | `orchestration/monitoring_gui.py`, a thin tkinter view whose only module-level import is the model | section 16.1, M16 |
| the display | a mapped Tk window: the title, the minimum size and the panes of section 16.2 | section 16.2, M14 |
| what it writes | no registry row and no run row: every poll is a pure read, and the three actions are explicit gestures | sections 16.2, 16.3 and 16.9.3 |

The capture is in process, on the acceptance host - win64 CPython 3.14.7 under
WSL2, tkinter 9.0 - from a temporary working directory holding one empty
`AGENTS.md`, so the workspace guard is satisfied and the store root is that
temporary directory. Nothing here was captured from a screenshot, a compositor
or an assistive technology.

## 2. The structure the build creates

| Subject | As built | Verdict |
| --- | --- | --- |
| the window | title `AcpGenerator — orchestration monitor — {workspace}`, `minsize (1024, 640)` | measured, M14 |
| the widget classes | 10: `Menu`, `TButton`, `TCombobox`, `TFrame`, `TLabel`, `TNotebook`, `TPanedwindow`, `TScrollbar`, `Text`, `Treeview` | measured, M14 |
| the detail tabs | `Threads`, `Runs`, `Transcript`, in that order | measured, M14 |
| the label set | 21 distinct `text` values, six of them the generated variable names of the selector comboboxes and 15 of them real labels | measured, M14 |
| the text panes | four read-only `Text` widgets, each `state="disabled"` with `wrap="word"`, a vertical scrollbar and no `xscrollcommand` | measured, M14 |
| the console refusal | `orchestration: error: --interval must be a positive number of seconds.` with the `usage:` pair, exit 2, no byte outside printable ASCII | measured, M15 |
| the module layering | one module-level import, `from .monitor import MonitorModel, WorkflowError` | measured, M16 |
| the focus stops | 4 stops, `Treeview → TButton → TNotebook → TButton`, then back to the first | proxy, M17 |

The last row is a proxy and not a finding this page repairs: the stops the walk
returns do not reproduce the tab order section 16.4 states, the read-only `Text`
panes are not among them, and the intent page records the difference as a
finding for the next run's hands-on review.

## 3. The panes, as built

What the capture shows, mapped onto the rules the intent page quotes:

- the left frame holds the agent list at the top of a vertical `PanedWindow`, the
  agent detail area below it, the live tail below that, and the action strip
  outside the vertical `PanedWindow` at the bottom of the left frame
  (section 16.2, section 16.9.1, section 16.8);
- the right frame holds one `Notebook` whose three tabs are `Threads`, `Runs` and
  `Transcript`, in that order, with the `Transcript` tab carrying the six selector
  comboboxes and the pretty pane (section 16.2, section 16.8);
- the action strip carries three buttons and nothing else: Interrupt, Kill and
  Prune, the first two starting disabled (sections 16.3 and 16.9.3,
  section 16.9.4);
- the status bar carries three label lines - the refresh line, the prune report
  and the error area - and the error area is prefixed `Error:` per entry
  (section 16.4);
- every `Text` widget is created with `state="disabled"` and `wrap="word"`, and
  none of the four carries an `xscrollcommand`, which is the structure
  section 16.8 fixes for the tail (M14);
- four `ttk` buttons exist, and the capture reads their created states: Interrupt
  and Kill start `disabled`, and Prune registry and Refresh threads start
  `normal` (M14).

## 4. The single mutating action, as built

Section 16.3 fixes one action and its confirmation; this page records that the
build creates the button and the dialog, and claims nothing it could not drive:

| Item | As built | Verdict |
| --- | --- | --- |
| the button | created disabled, with the text explanation of section 16.3 available for the disabled state | proxy |
| the gate | the enabled state follows `interruptible = 1` on the selected row | proxy |
| the dialog | a modal `askyesno` with `default="no"`, titled "Interrupt managed agent" | proxy |
| the outcome | the status bar plus an info dialog on success, an error dialog naming the refusal otherwise | proxy |
| the modal's rendered form | the size, the placement and the painted state of the dialog | blocked (BLK-WEB-RENDER) |

None of the four `proxy` rows was answered: a capture cannot select a registry
row and cannot answer a modal, and this page does not pretend otherwise.

## 5. Rendered and traversal subjects

These are the subjects the capture cannot reach. Each is pinned to the registered
code, and no replacement code is invented here:

| Subject | Why the capture cannot reach it | Verdict |
| --- | --- | --- |
| contrast (1.4.3) | rendered pixels | blocked (BLK-WEB-RENDER) |
| non-text contrast (1.4.11) | pane boundaries and edges are painted by the theme | blocked (BLK-WEB-RENDER) |
| 200 percent text (1.4.4) | a font-scaled render needs a mapped window and a measurement cycle | blocked (BLK-WEB-RENDER) |
| focus visibility (2.4.7) | the ring is painted by the theme | blocked (BLK-WEB-RENDER) |
| screen-reader traversal (4.1.2) | section 16.4 records it as an explicit known limitation | blocked (BLK-WEB-RENDER) |
| target size (2.5.8) | a rendered size rather than a declared one | blocked (BLK-WEB-RENDER) |
| hover and press rendering | the ttk states are painted by the theme | blocked (BLK-WEB-RENDER) |
| the live tail's painted lines | section 16.8 fixes the structure; the painted result is not observable in process | blocked (BLK-WEB-RENDER) |

## 6. What is a check and what is a judgement

- Checked by machine: the `as-built:` marker set of this page and the absence of
  a `surface:` marker under `docs/design/as-built/`; the single
  `Derived from:` locator resolving to exactly one authority heading; the
  evidence classes of sections 2, 4 and 5 - one token per row, the rendered
  subjects reading exactly `blocked (BLK-WEB-RENDER)`, and no conformance word on
  a line that carries a blocked token.
- A capture, not a visual review: M14 to M17 in section 4 of the intent page. A
  design review of how the window looks is owed by the next hands-on review, and
  section 16.4 requires that review before any later change to this GUI is
  integrated.
- A finding, stated once and not repaired: the focus walk of M17 does not reach
  the read-only `Text` panes although section 16.4 states they are focusable and
  keyboard-scrollable.
- Not claimed: that the window renders, or that an assistive technology
  announces, any of it. No new code is written for this increment and no
  behaviour changed with this record.
