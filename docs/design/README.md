# Design deliverables - intent first, and what shipped since

Plan task `T10a`, acceptance check section 4.12, condition `C13`. These
artifacts are **derivative** of the release authority: they state no key
binding, no state string and no acceptance result that the authority does not
state, and each names the single authority heading it derives from.

Every operator-facing page here is an **intent record**; the component
inventory, the interaction guidelines and the AA checklist record the parts of
those surfaces rather than one surface, and `questions-block.md` records one
console block. Four of the six surfaces have shipped since it was written - the
two loopback pages in `T5` (`8f7dca8`), the `select` prompt in `T6` (`6f8a69c`)
and the tkinter monitoring window, which shipped before its record and is
registered here by `T1c` - so those pages say so and point at the as-built
record instead of becoming one. `T10b` owns the as-built
pages, the scripted demo and the hands-on review, in its own `as-built/` pages
and its own `review.md`, and it never rewrites the pages below.

## The six operator-facing surfaces

| # | Surface | Intent page | What the operator does there |
| --- | --- | --- | --- |
| a | the `select` prompt | `select-prompt.md` | narrows and selects the source objects of the model |
| b | the `generate` summary | `generate-summary.md` | reads what was generated, where, and for how many objects |
| c | the two `generate` refusals | `generate-refusals.md` | reads why nothing was written and what to do next |
| d | the GUI `/` page | `gui-root.md` | reaches the loopback front end and the About page |
| e | the GUI `/about` page | `gui-about.md` | reads the application identity and version |
| f | the monitoring GUI | `agent-monitoring.md` | watches the agents, the runs and the live tail of the run in progress |

## Files

| File | Kind | `surface:` marker | State today |
| --- | --- | --- | --- |
| `select-prompt.md` | wireframe / intent page | `select-prompt` | ships: `T6`, `6f8a69c` |
| `generate-summary.md` | wireframe / intent page | `generate-summary` | ships for `ddl`, `load`, `odt`; `--target all` landed in `T4`+`T7`, `30482db` |
| `generate-refusals.md` | wireframe / intent page | `generate-refusals` | ships, same commits |
| `gui-root.md` | wireframe / intent page | `gui-root` | ships: `T5`, `8f7dca8` |
| `gui-about.md` | wireframe / intent page | `gui-about` | ships: `T5`, `8f7dca8` |
| `agent-monitoring.md` | wireframe / intent page | `agent-monitoring` | ships before its record; registered by `T1c` |
| `questions-block.md` | design record of one console block | none | registered by `T3a`: the block of section 11.5 `R-A-24` |
| `component-inventory.md` | component inventory, seven states per row | none | mixed: console components ship, page states stay browser-rendered |
| `interaction-guidelines.md` | keyboard map, error-message tone guide, timings, the questions block's templates, the web console's refresh and focus rules (v2.4.0) and the five sentences of a web action's error tone (v2.5.0) | none | live: the key map is frozen by Part B section 7 |
| `wcag-2-2-aa-checklist.md` | WCAG 2.2 AA checklist, evidence classes | none | evidence classes only; six rows surface-scoped for the web console (v2.4.0) |
| `orchestrator-console.md` | design record of the web console: eight wireframes, two ADRs, the evidence ceiling | none | ships: `W7`, v2.4.0; `/launch` and the theme picker in v2.5.0 |
| `as-built/launch-surface.md` | as-built record of one document and one picker, with no fence and a measurement table | none | ships: `I5` and `I6` in v2.5.0, re-measured with `W5` to `W7` in v2.6.0 |
| `README.md` | this index; states no design claim | none | this file |

## Conventions the checks rely on

- **`surface:` marker.** Exactly six lines of the form `surface: <name>` exist
  under this directory, one per intent page, and the six names are the ones in
  the table above. The marker is **reserved for the six intent pages**: a page
  that records as-built state uses `as-built:` instead, so a seventh surface
  cannot appear by accident. A bare `surface:` inside prose does not count; the
  marker must be alone on its line. `questions-block.md`, which records the
  console's questions block rather than an operator-facing surface, carries no
  marker at all.
- **`Derived from:` line.** Every artifact carries exactly one line
  `Derived from: <heading>`, and `<heading>` is one heading line of
  `spec/acpgen_and_monitor.spec` written with its `#` marks and with its inline
  backticks dropped. Resolution is **exactly one** heading: a locator that
  matches no heading, or two, is a defect. Headings are cited, never line
  numbers, so a spec write re-anchors by heading alone.
- **Evidence classes.** In the checklist, `measured` means a command named in
  that page's measurement table ran on the acceptance host and printed the
  evidence; `proxy` means a structural stand-in exists or is specified and can
  be asserted in-process; `blocked (<CODE>)` means a recorded blocked item
  denies the evidence and no claim is made. These are evidence classes, not a
  conformance score.
- **One label per shipping state.** Every intent page carries the words "design
  intent", so a reader of one page alone cannot mistake it for an as-built
  record. A page whose surface ships must also name the task that landed it, and
  may not carry the label "surface not shipped" - the check pins the four
  shipped pages to `T5`, `T6` and `T1c` and reddens if one of them slips back
  into claiming it is not shipped.

## The checks

`tests/test_design_checklist.py` asserts: exactly six surface markers naming
the six surfaces; one `Derived from:` locator per artifact resolving to exactly
one authority heading; the label rule above, with the four shipped pages pinned
to the task that landed them; the component-name set and the seven non-empty
state cells; every `Error: ` template of the two console surfaces quoted
verbatim in the tone guide; the key set of the keyboard map equal to the seven
keys Part B section 7 freezes; one permitted verdict token per checklist row;
the six blocked subjects pinned to `blocked (BLK-WEB-RENDER)`; no conformance
word on any line that carries a blocked token; and, on `agent-monitoring.md`,
the surface's own verdict table - one token per row, every rendered subject
reading exactly `blocked (BLK-WEB-RENDER)`, and every `measured` row naming a
measurement id that the page declares; the three questions-block components in
the inventory's declared set of forty-two; and, on `questions-block.md`, its
single locator with no `surface:` marker of its own. Each has a
planted-violation control that must redden it.

The key-set equality started life **skipped**, because section 7 did not exist
yet. `T1b-1a` (`2805180`) wrote that section and retired the skip, so the module
now evaluates the equality in both directions and no assertion in it is skipped.

## Pin and host

Measured at `0794e92` (T8) on win64 CPython 3.14.7, WSL2 host, default umask:

```text
$ git rev-parse HEAD
0794e92
$ git show 0794e92:spec/acpgen_and_monitor.spec | sha256sum
7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94  -
$ git show 0794e92:spec/acpgen_and_monitor.spec | wc -l
2907
```

The pin names a **committed blob**, not the working file: a later task may be
writing `spec/` while these pages are read, and the locators of the pages above
were re-resolved against the working text as well (each still resolves to
exactly one heading).

The first pin of these pages was `247734af` / 2675 lines at `fed055d`. It moved
when `T1b-1a` wrote Part B section 7 - the one change that made the key-set
equality reachable. Headings were re-anchored, and no locator here needed a line
number.

The pin is recorded here once, not repeated on every page: a page repeats a
locator, never a line number.

## What is not claimed here

- No page in this directory is a record of what the application serves or prints
  today. Four surfaces ship and the pages say so, but the bytes belong to
  `T10b`'s as-built pages, and the monitoring window's capture belongs to
  `as-built/agent-monitoring.md`.
- WCAG 2.2 AA conformance is not claimed. The six blocked subjects of
  `BLK-WEB-RENDER` stay blocked and are recorded as such.
- Alignment, spacing and the visual balance of the ASCII sketches are not
  machine-checkable. The evidence for them is `T10b`'s hands-on record at 80,
  120 and 200 columns, taken by running the commands, not by reading this
  directory.
- The key bindings of the `select` prompt are **not** decided here. Part B
  section 7 is their norm home: `R-A-11` froze the seven keys at `T1b-1a`
  (`2805180`) and `T6` implements them.

## Visual refresh (v2.8.0)

The brief, the budgets and the record of the refresh: [brief.md](brief.md), [journeys.json](journeys.json) and
[visual-refresh.md](visual-refresh.md) (three rounds, the references each decision follows).
