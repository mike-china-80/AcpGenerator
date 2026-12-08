# WCAG 2.2 AA checklist - evidence classes, not a conformance score

**These are evidence classes, not a conformance score, and WCAG 2.2 AA is not
claimed.** Every row carries exactly one verdict token from three:
`measured`, `proxy` or `blocked (<CODE>)`. The three mean different things and
they are not interchangeable:

| Token | What it means | What it does not mean |
| --- | --- | --- |
| `measured` | a command named in section 2 ran on the acceptance host and printed the evidence the row cites | not that the whole criterion is certified for every future build |
| `proxy` | a structural stand-in exists, or is specified in the authority and will be asserted in-process | not that the perceptible experience was observed |
| `blocked (BLK-WEB-RENDER)` | a recorded blocked item denies the evidence, and no claim is made | not that the criterion was skipped by choice |

The six blocked subjects of `BLK-WEB-RENDER` are pinned to that exact token and
to nothing else: **contrast, non-text contrast, 200 percent text, 320 px reflow,
screen-reader traversal and browser-side rebinding**. Four further rows are
blocked for the same reason (`1.4.12` text spacing, `2.4.7` focus visible,
`2.4.11` focus obscured, `2.5.8` target size): each is a rendered property of a
browser. No conformance word appears on any line that carries a blocked token;
`tests/test_design_checklist.py` asserts that, and reddens if one appears.

Derived from: ### 20.3 What stays unproven

## 1. Scope of the rows

- One row per success criterion of WCAG 2.2 at level A or AA: 55 rows, counted
  by `grep -c '^| [0-9]' docs/design/wcag-2-2-aa-checklist.md` on the file this
  page commits.
- Level AAA criteria are out of scope, so they have no row: the five surfaces
  are a plain-ASCII console and two server-rendered pages, and a AAA target is
  not claimed anywhere.
- `4.1.1 Parsing` has no row because WCAG 2.2 removed it; its absence is
  deliberate, not an omission.
- One further row, labelled `n/a` in the script column, carries the sixth
  blocked subject: browser-side (DNS) rebinding is not a WCAG criterion, it is a
  security property that the authority records as unprovable in-process
  (section 20.3), and leaving it out would drop a declared blocked subject from
  the only artifact that is allowed to record it.
- A row spans both channels when a criterion applies to both. Where the two
  channels differ in strength, the row takes the weaker class, never the
  stronger one.

## 2. Measurements this page cites

All commands run on the acceptance baseline - win64 CPython 3.14.7, WSL2 host,
default umask. `python` below is `../.venv/Scripts/python.exe` run from `tests/`,
or `.venv/Scripts/python.exe` run from the repository root. M1 to M8 and M10 were
first measured at `fed055d` and re-confirmed unchanged on the tree at `0794e92`;
M9 changed when the loopback GUI landed in `T5`, and M11 to M13 were added by the
same pass. Every row states the value its command prints, never a value carried
over from an earlier build.

| Id | Command | Observed |
| --- | --- | --- |
| M1 | `grep -rlP '\x1b' acpgen/presentation.py acpgen/selection.py acpgen/generate.py docs/monitoring.md` | no file matches, exit 1; the only mention of the byte under `acpgen/` is the guard at `presentation.py:49` (`if code == 0x1B or code > 0x7E:`) |
| M2 | `python -m acpgen --help` | exit 0; longest line 70 display columns; zero non-ASCII lines |
| M3 | `python -m acpgen select --interactive` with stdin redirected from `/dev/null` | stderr `Error: this command needs a terminal; run it without --interactive`, exit 1 |
| M4 | `python -m acpgen generate --target all` in an empty temporary directory | stderr `Error: acp_model.yaml is missing.`, exit 1, no `out/` created; the only file written is `acpgen.log` |
| M5 | `python -m acpgen generate --target bogus` in the same directory | the `usage:` pair of section 5.2 item 3 on stderr, exit 2 |
| M6 | `python -c "from acpgen import presentation; print(max(len(l) for l in presentation.table(('name','columns','rows','status'), [('CUSTOMER_V','12','-','new')], widths=(26,7,8,17))))"` | 53 columns for that synthetic row; the widest possible row is 26 + 2 + 7 + 2 + 8 + 2 + 17 = 64 |
| M7 | `python -c "from acpgen import presentation; presentation.ascii_only('caf\u00e9')"` | raises `PresentationError` with code `PRESENTATION_NON_ASCII` |
| M8 | `python -c "import acpgen; print(acpgen.__version__)"` | `2.3.0` |
| M9 | `python -m acpgen gui --port 8791` in an empty temporary directory, stopped after three seconds by `timeout` | stdout `Serving http://127.0.0.1:8791/?token=<32 hex characters>` then `Stop it with the interrupt key (Ctrl+C) in this terminal.`; stderr empty; no `acpgen.log` written; the wrapper returned 124 and the command was still serving, so its own exit code was not observed |
| M10 | `python -m acpgen --version` | `acpgen 2.3.0`, exit 0 |
| M11 | `python -m acpgen gui --port 70000` in the same directory | stderr `Error: --port must be between 1 and 65535; got 70000`, exit 2, no socket created |
| M12 | `python -m acpgen generate --target all`, then `python -m acpgen validate`, on a model whose standard satellite declares `columns: []` | both print `Error: acp_model.yaml: satellite SAT_CUSTOMER_CDC has no attribute column` and exit 1; no `out/`; only `acpgen.log` is written |
| M13 | the same two commands on a model whose satellite is `multi_active` and whose PIT lists it | both print `Error: acp_model.yaml: multi-active SAT_CUSTOMER_CDC in pit PIT_CUSTOMER` and exit 1; no `out/` |

## 3. The checklist

| SC | Criterion | Level | Verdict | Evidence |
| --- | --- | --- | --- | --- |
| 1.1.1 | Non-text Content | A | measured | No non-text content can be drawn: a non-ASCII character is refused rather than printed (M7), and section 20.2 V12 forbids an image on either page. |
| 1.2.1 | Audio-only and Video-only (Prerecorded) | A | proxy | Not applicable: no media on any of the five surfaces, and nothing in the three console modules reads or writes one. |
| 1.2.2 | Captions (Prerecorded) | A | proxy | Not applicable: no video surface. |
| 1.2.3 | Audio Description or Media Alternative (Prerecorded) | A | proxy | Not applicable: no video surface. |
| 1.2.4 | Captions (Live) | AA | proxy | Not applicable: no live media. |
| 1.2.5 | Audio Description (Prerecorded) | AA | proxy | Not applicable: no video surface. |
| 1.3.1 | Info and Relationships | A | proxy | Console: one header row over fixed-width columns. Pages: V12 fixes one `h1`, one `main`, one `nav` with a label and no skipped heading level; asserted in-process since `T5`. |
| 1.3.2 | Meaningful Sequence | A | proxy | One deterministic line order on the console, with the summary line last (section 5.2 item 9); one column of text on the pages. |
| 1.3.3 | Sensory Characteristics | A | proxy | Copy names the file, the value or the command, never a position, a shape or a colour (tone rules T1 to T8 of the guidelines). |
| 1.3.4 | Orientation | AA | proxy | No orientation lock on any surface. `acpgen gui`'s pages carry no stylesheet (V11 forbids an external source); the orchestrator console serves one same-origin `app.css` on this origin and declares no orientation media query (surface-scoped, `RD-86`). |
| 1.3.5 | Identify Input Purpose | AA | proxy | Not applicable: no input field. V10 serves two read-only routes and V12 forbids a form. |
| 1.4.1 | Use of Color | A | measured | No colour at all: the escape-byte scan finds no file carrying one (M1), and section 5.2 item 14 forbids meaning by colour, glyph or position alone. |
| 1.4.2 | Audio Control | A | proxy | Not applicable: no audio. |
| 1.4.3 | Contrast (Minimum) | AA | blocked (BLK-WEB-RENDER) | Rendered contrast cannot be observed in-process; the owner and the reopen condition are the authority's (section 20.3). |
| 1.4.4 | Resize Text | AA | blocked (BLK-WEB-RENDER) | 200 percent text is a browser behaviour; no in-process assertion stands in for it. |
| 1.4.5 | Images of Text | AA | measured | No image anywhere: V12 forbids one, and non-ASCII text is refused rather than drawn (M7, M1). |
| 1.4.10 | Reflow | AA | blocked (BLK-WEB-RENDER) | 320 px reflow needs a viewport and a rendering engine. |
| 1.4.11 | Non-text Contrast | AA | blocked (BLK-WEB-RENDER) | Component boundaries and focus indicators are painted by the browser. |
| 1.4.12 | Text Spacing | AA | blocked (BLK-WEB-RENDER) | A user stylesheet cannot be applied or observed outside a browser. |
| 1.4.13 | Content on Hover or Focus | AA | proxy | `acpgen gui`'s pages: not applicable, no hover-triggered and no focus-triggered content (V12 forbids a script). The orchestrator console adds no hover- or focus-triggered overlay: its one script writes text into two existing nodes and opens no popover, so nothing needs dismissing (surface-scoped, `RD-86`). |
| 2.1.1 | Keyboard | A | measured | Every console surface is argument-driven and needs no pointer: the help page exits 0 and is complete without an input device (M2). The pages offer one link and no action (V10, V14). |
| 2.1.2 | No Keyboard Trap | A | proxy | No dialog, no mode, no focusable container: cancel leaves the prompt from any position, and each page holds one link. |
| 2.1.4 | Character Key Shortcuts | A | proxy | No frozen binding is a single printable shortcut: `text` is text entry into the pattern line and the other six keys are named keys. The closed seven-key set is asserted in-process since `T6`, and its equality with the guidelines since `T1b-1a`. |
| 2.2.1 | Timing Adjustable | A | proxy | No time limit on any surface; a command prints its summary when the work ends. |
| 2.2.2 | Pause, Stop, Hide | A | proxy | `acpgen gui`'s pages and the console carry no moving or auto-updating content. The orchestrator console adds **one** auto-updating region - a one-second poll - and one `Auto-refresh` toggle that stops it; the toggle is off-switchable and stops the interval, and a `prefers-reduced-motion` block zeroes every declared transition (surface-scoped, `RD-86`, `RD-88`). |
| 2.3.1 | Three Flashes or Below Threshold | A | measured | Nothing can flash: the escape-byte scan finds no file carrying a colour or animation sequence (M1), and `acpgen gui`'s pages carry no script (V12). The orchestrator console's one script declares no animation and no transition, and the stylesheet's only motion block zeroes both (surface-scoped, `RD-86`). |
| 2.4.1 | Bypass Blocks | A | proxy | The navigation band precedes the main region, so the first focusable element is the way to the other page (V12). |
| 2.4.2 | Page Titled | A | proxy | V12 requires one non-empty `title` equal to the single `h1`; asserted in-process since `T5`. |
| 2.4.3 | Focus Order | A | proxy | `acpgen gui`'s pages: at most one link per page, in document order (V12). The orchestrator console declares no positive `tabindex`, so its focus order is the markup's own: the skip link, the navigation, the toggle, then the page's controls (surface-scoped, `RD-86`). |
| 2.4.4 | Link Purpose (In Context) | A | proxy | The one link names its target page in its own text; the label ships with `T5` and its bytes belong to `T10b`'s record. |
| 2.4.5 | Multiple Ways | AA | proxy | Not applicable: two pages, each reachable from the other and by direct address (V10). |
| 2.4.6 | Headings and Labels | AA | proxy | One `h1` per page equal to the title, no skipped level (V12); the console has one header row per table. |
| 2.4.7 | Focus Visible | AA | blocked (BLK-WEB-RENDER) | The focus ring is painted by the browser. |
| 2.4.11 | Focus Not Obscured (Minimum) | AA | blocked (BLK-WEB-RENDER) | Whether the focused element is covered is a rendered property. |
| 2.5.1 | Pointer Gestures | A | proxy | Not applicable: no gesture and no multipoint input. |
| 2.5.2 | Pointer Cancellation | A | proxy | Not applicable: no click action anywhere (V10, V12). |
| 2.5.3 | Label in Name | A | proxy | The one link's accessible name is its visible text; `T5` asserts the pair in-process. |
| 2.5.4 | Motion Actuation | A | proxy | Not applicable: no device motion. |
| 2.5.7 | Dragging Movements | AA | proxy | Not applicable: nothing is draggable, and V10 serves no route that would change state. |
| 2.5.8 | Target Size (Minimum) | AA | blocked (BLK-WEB-RENDER) | The size of the single link is a rendered property. |
| 3.1.1 | Language of Page | A | proxy | V12 requires `lang` on each document; the console carries no language property. |
| 3.1.2 | Language of Parts | AA | proxy | Not applicable: one language throughout, English. |
| 3.2.1 | On Focus | A | proxy | No focus-triggered change on any surface. The orchestrator console's confirmation moves focus **on purpose** and only when the operator opens or closes it: the dialog opens on `Cancel` and closing it returns focus to the button that opened it, and focus alone never submits anything (surface-scoped, `RD-86`). |
| 3.2.2 | On Input | A | proxy | No form field; a command acts when it is invoked, not while a field is edited. |
| 3.2.3 | Consistent Navigation | AA | proxy | The same navigation band, in the same place, on both pages. |
| 3.2.4 | Consistent Identification | AA | proxy | The same components appear on both pages, with the same words. |
| 3.2.6 | Consistent Help | A | proxy | Not applicable: no help mechanism inside the pages; help is `--help`, one page per command (section 5.1). |
| 3.3.1 | Error Identification | A | measured | Each refusal is one `Error: ` line naming the cause in words (M3 for the terminal refusal, M4 for the missing model); no code is printed without a sentence. |
| 3.3.2 | Labels or Instructions | A | proxy | Every option carries help text on its help page (section 5.1, M2); the prompt's labels ship with `T6`, and its key hints name every frozen key. |
| 3.3.3 | Error Suggestion | AA | measured | The refusal names the recovery in the same line: `run it without --interactive` (M3) and `run acpgen discover first` (M4). |
| 3.3.4 | Error Prevention (Legal, Financial, Data) | AA | proxy | `generate` builds the whole tree in memory, stages it beside `out/` and publishes in one step, so a refusal leaves the previous tree exactly as it was; no page carries a destructive action (V14). |
| 3.3.7 | Redundant Entry | A | proxy | Not applicable: no multi-step form and no field asked twice. |
| 3.3.8 | Accessible Authentication (Minimum) | AA | proxy | Not applicable: no authentication on the five surfaces; the loopback token guards a request, is printed on the console and is never rendered (V9). |
| 4.1.2 | Name, Role, Value | A | blocked (BLK-WEB-RENDER) | Screen-reader traversal is the blocked subject: the role and the name a reader announces come from the browser's accessible tree, which no in-process assertion can inspect. |
| 4.1.3 | Status Messages | AA | proxy | Console: the summary is a plain line of text, read in its place in the output. `acpgen gui`'s pages: no dynamic content, because V12 forbids a script, so no live region is needed and none may be introduced. The orchestrator console declares **one** `aria-live="polite"` region, empty in the served markup and written only when a state changes - never on the one-second tick - with the "updated" timestamp outside it (surface-scoped, `RD-86`, `RD-88`). |
| n/a | Browser-side (DNS) rebinding resistance | not a criterion of WCAG 2.2 | blocked (BLK-WEB-RENDER) | The authority records it as unprovable in-process (section 20.3); the server-side `Host` allowlist of V8 is asserted in-process, a browser's own name resolution is not. |

## 4. What this page is not

- It is not a conformance statement. It records, criterion by criterion, which
  evidence class exists today and which subject a blocked item denies.
- It is not an as-built record: the `select` prompt ships since `T6` and the two
  loopback pages since `T5`, and the byte-level record of what they render is
  `T10b`'s. This page records evidence classes, which say what can be observed,
  not what was shipped or how it looks.
- It does not cover level AAA, and it does not cover the local desktop
  monitoring window of Part A section 16, which has its own clauses and its own
  known limitation for screen readers.

## 5. Fail-able check

`tests/test_design_checklist.py` asserts, and reddens on a planted violation of,
each of: exactly one verdict token per row; the six blocked subjects pinned to
`blocked (BLK-WEB-RENDER)`; no conformance word on a line carrying a blocked
token; and every `measured` row naming a measurement id that section 2 declares.
