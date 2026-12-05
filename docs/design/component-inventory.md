# Component inventory - the reusable components of the five surfaces

**Design intent - none of these components ships as a page or a prompt yet.**
Nine of the sixteen are console components that exist in the code today
(`acpgen/presentation.py`, `acpgen/selection.py`, `acpgen/generate.py`); seven
belong to the `select` prompt (`T6`) or to the loopback pages (`T5`) and are
recorded as intent. `T10b` records what ships.

Derived from: ### 5.2 CLI presentation contract (v2.3 — normative)

## 1. How to read the state columns

Every row carries all seven states: **default, hover, focus, active, disabled,
error, loading**. No cell is blank.

Three values are honest non-findings and are written out, never left empty:

- `not applicable (plain ASCII, no pointer)` - the console has no pointer, so
  hover and active cannot exist. This is the truth for every console component,
  and it is recorded as a finding rather than as an omission.
- `not applicable (<reason>)` - the component genuinely has no such state, and
  the reason says why.
- `browser-rendered, unobservable in-process` - the state exists but belongs to
  the browser, not to the document we serve. It is not a claim that the state is
  missing, and it is not an as-built record.

The rule behind the split: a console component can be described completely,
because the bytes we write are the bytes on screen. A page cannot: hover, focus
and active come from the browser, and this inventory refuses to describe them as
if we owned them. Contrast and focus-ring visibility of those states are
`blocked (BLK-WEB-RENDER)` in the checklist.

## 2. The sixteen components

| Component | Shipped | Default | Hover | Focus | Active | Disabled | Error | Loading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| table | yes | header row then one line per record, columns left-aligned, two spaces between, trailing spaces removed (`presentation.table`) | not applicable (plain ASCII, no pointer) | not applicable (a console table is not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a table is never dimmed; an empty listing prints the empty-state sentence instead) | a row with a different cell count raises `PRESENTATION_TABLE_SHAPE` instead of printing | not applicable (the tree of lines is built in full, then emitted once by `render_table`) |
| header-row | yes | one line naming the columns: `name`, `columns`, `rows`, `status` for selection, `PHASE`, `ARTIFACT`, `OBJECT` for generation | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a header is never dimmed) | not applicable (a bad header is a code defect, caught by `ascii_only` and `assert_line`) | not applicable (no progressive header) |
| row | yes | four cells at the declared widths 26 / 7 / 8 / 17, or three at 5 / 30 / 30 | not applicable (plain ASCII, no pointer) | not applicable today; the prompt row gains a cursor state, frozen by `T1b-1a` | not applicable today; the prompt row gains a selected state, frozen by `T1b-1a` | not applicable (a row is never dimmed) | a cell wider than its column is truncated with `...`; a non-ASCII cell raises `PRESENTATION_NON_ASCII` | not applicable (rows are emitted together with their table) |
| cell-null | yes | `-` for an unknown value (`presentation.NULL`), the one placeholder of section 5.2 item 13 | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a NULL is data, not a missing state) | not applicable (a NULL is not a failure) | not applicable (a NULL is known before the table is emitted) |
| status-word | yes | one of `new`, `already-modelled`, `changed` (`selection.STATUS_*`), the only three words of the status column | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a status is never dimmed) | not applicable (the set is three constants; a fourth word is a code defect) | not applicable (the status is computed before the table is emitted) |
| summary-line | yes | one line, always last: `{n} object listed, {m} selected, {k} new, {j} changed.` or `Generated {files} in {out} for {hubs}, {links}, {satellites}.` | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a command with no work still prints one summary line) | an empty summary raises `PRESENTATION_EMPTY_SUMMARY` instead of printing a blank last line | not applicable (the summary line is the end state, not a progress state) |
| empty-state | yes | `No object to select.` (`selection.EMPTY_LISTING`), printed instead of a zero-row table, per section 5.2 item 12 | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (an empty result is not a disabled result) | not applicable (an empty result is data, not a failure) | not applicable (the sentence is the end state of an empty result) |
| error-line | yes | one `Error: ` line on stderr and exit 1 (`presentation.error`), with no doubled prefix | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (an error line is never suppressed by a state) | the component cannot fail: a control byte or a non-ASCII character becomes `?` and the line is clipped to 74 columns, never raised | not applicable (a refusal is the end state of the command) |
| finding-row | yes | `ERROR <CODE>  <message>` with the token in a five-column field, section 5.2 item 4; `generate` prints none | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a finding is never dimmed) | an unknown token or a malformed code raises `PRESENTATION_FINDING_TOKEN`, `PRESENTATION_FINDING_CODE` or `PRESENTATION_FINDING_MESSAGE` | not applicable (findings are emitted with the report) |
| filter-field | no (`T6`) | one editable line above the table; the pattern search of section 7 narrows the listing as characters arrive | not applicable (a terminal has no pointer hover) | the pattern line owns the focus while the prompt is open | not applicable (there is no press state on a console input) | not applicable (the pattern line is the only input of the prompt) | not applicable (any pattern is accepted; an empty pattern widens the listing) | not applicable (the listing narrows without a progress state) |
| selection-marker | no (`T6`) | one leading cell per row, telling a selected row from an unselected one; the characters of the two states are frozen by `T1b-1a` | not applicable (plain ASCII, no pointer) | the marker of the row under the cursor is the cursor state, frozen by `T1b-1a` | not applicable (plain ASCII, no pointer) | not applicable (a marker is never dimmed; a row outside the current filter is not listed) | not applicable (a marker carries no error state) | not applicable (the marker is redrawn with its row) |
| key-hint | no (`T6`) | one footer line naming the keys of the prompt; wording and keys are frozen by `T1b-1a` | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (the footer is always shown) | not applicable (the footer carries no error state) | not applicable (the footer is static while the prompt is open) |
| page-title | no (`T5`) | one `<h1>` with a `<title>` carrying the same text, section 20.2 V12 | browser-rendered, unobservable in-process (a heading has no hover state) | not applicable (a heading is not focusable) | not applicable (a heading has no press state) | not applicable (a heading is never disabled) | not applicable (the page either serves or V13 returns the generic body) | not applicable (the document is served complete; no script fills it in) |
| nav-link | no (`T5`) | one link inside `<nav aria-label="Main">`; its label is written by `T5` | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process (ring visibility is `blocked (BLK-WEB-RENDER)`) | browser-rendered, unobservable in-process | not applicable (the single link is never disabled) | not applicable (an unknown path returns 404 and a wrong method 405, per V10) | not applicable (no navigation happens in the document) |
| about-entry | no (`T5`) | one identity block: application name, `__version__` and the constructor line, section 20.2 V12 | browser-rendered, unobservable in-process (plain text has no hover state) | not applicable (plain text is not focusable) | not applicable (plain text has no press state) | not applicable (the block is always shown) | not applicable (the block carries no error state; a refusal returns the generic body) | not applicable (the values are read before the page is served) |
| refusal-body | no (`T5`) | a short generic body naming the status code and nothing else, section 20.2 V13 | browser-rendered, unobservable in-process (one short paragraph) | not applicable (there is nothing to focus) | not applicable (there is no action) | not applicable (a refusal is never disabled) | this component is the error state of both pages: 403, 404 or 405 and nothing else | not applicable (the body is the whole response) |

## 3. Deliberate omissions

The role profile names components that these five surfaces do not have, and
listing them would invent interface: a button, a dialog, a modal confirmation, a
toast, a command palette, a tab strip, a table sort control, a drag handle and a
tooltip. None of the five surfaces carries one:

- section 20.2 V10 serves two read-only routes and refuses every other method,
  so there is no form target and no action to confirm;
- section 20.2 V12 forbids a script, a form and an image, so there is no
  component that could react, pop up or animate;
- the console surfaces have no pointer, so no hover, press, drag or tooltip
  state can exist.

`T5` and `T6` may add a component only by adding it to this table with all seven
states, and `T10b` records the as-built states in its own pages.

## 4. Fail-able check and honest limits

- Checked by machine: the component names of this table equal the declared set
  of sixteen, and none of the seven state cells is empty. Deleting a component,
  adding one, or blanking a state cell reddens
  `tests/test_design_checklist.py`.
- Not checked by machine: whether `not applicable` is the right verdict for a
  given state. That is a design judgement, reviewed by the `analyst` and the
  `team_lead`.
- Not claimed: that any state here is observable today. Nine components are
  console components with quoted behaviour; seven are intent.
