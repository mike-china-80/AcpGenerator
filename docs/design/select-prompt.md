# Design intent - the `select` prompt

surface: select-prompt

**Design intent, shipped in `T6` (`6f8a69c`).** The console prompt of Part B
section 7 exists: `select --interactive` draws it on a terminal, and `R-A-11` is
its norm home. This page is the intent record - the bands, their order, and the
vocabulary the implementation was built against. The byte-identical wireframe,
the scripted demo and the hands-on review are `T10b`'s; nothing here is that
record.

Derived from: ## 7. Table selection (select)

## 1. What the norm freezes, and what the code chose

Two different kinds of string, kept apart on purpose. The first table is
normative: `R-A-11` fixes it, and a change here is a specification change. The
second table is copy the norm leaves free: it exists in the code, it is quoted
because the operator reads it, and `T10b` records it byte for byte.

| Frozen by `R-A-11` | Value |
| --- | --- |
| key map | the seven keys `text`, `Backspace`, `Up`, `Down`, `Tab`, `Enter`, `Esc`; the map is closed, a key it does not name does nothing |
| header literal | `name                        columns  rows      status` |
| status words | `new`, `already-modelled`, `changed` - one spelling each, no fourth word |
| empty state, empty snapshot | `No object to select.` |
| empty state, empty filter | `No object matches this pattern.` |
| column widths | 26, 7, 8, 17 with two spaces between the columns, so the widest row is 64 display columns |
| start without a terminal | section 5.2 item 16, cross-referenced and not restated by the block |
| remaining presentation rules | sections 5.2 item 12 and item 8, cross-referenced |

| Emitted by the code, not frozen by the block | String |
| --- | --- |
| pattern line | `pattern: ` then the characters the operator has typed |
| counter | `<m> of <n> rows match; row <i> is <name>.`, or `<m> of <n> rows match.` when nothing matches |
| the live selection | `selected (<k>): ` then the selected names, or the word `none` |
| cancelled | `No selection written.` |
| key hints | `keys: text narrows, Backspace deletes, Up and Down move`, `Tab selects or deselects the row under the cursor`, `Enter writes acp_model.yaml, Esc cancels.` |
| last line, either exit | `{n} object listed, {m} selected, {k} new, {j} changed.` |
| the one refusal | `Error: this command needs a terminal; run it without --interactive` |
| unknown row count | `-` (`presentation.NULL`) |

## 2. Structure of the frame (design intent)

Five bands, appended one after another rather than repainted in place, because
section 5.2 item 5 forbids the escape byte an in-place redraw would need. The
sketch below fixes the band order and shows the frozen strings in place; the
frame as shipped, with sample data, belongs to `T10b`'s as-built page.

```text
pattern: <the characters the operator has typed>
<counter: how many rows match, and the name under the cursor>

name                        columns  rows      status
-------------------------------------------------------------
<name>                      <columns> <rows>   <new | already-modelled | changed>
<name>                      <columns> <rows>   <new | already-modelled | changed>
<when no row matches: No object matches this pattern.>

selected (<k>): <the selected names, or none>
<the three key-hint lines of section 1>
```

| Band | Content | Status |
| --- | --- | --- |
| 1 | the pattern line: the label, then the typed characters | label is code copy; the `text` and `Backspace` keys that drive it are frozen |
| 2 | the counter: how many rows match, and which row the cursor is on | code copy |
| 3 | the header row, then one line per matching row, or the filter-empty sentence | header literal, status words and widths frozen; the sentence frozen |
| 4 | the selection band: the label, the count, then the selected names in words, or `none` | code copy |
| 5 | the key hints: three lines naming the seven keys | keys frozen; the hint wording is code copy |

**A correction to the first version of this page.** It sketched a leading
marker cell, one glyph per row, and called the marker characters "to be frozen
by `T1b-1a`". `R-A-11` removes that column for two reasons, and both are worth
keeping in the design record: the header row is a **literal that starts at the
first column**, so a leading marker cell would leave the header above no column;
and section 5.2 item 14 forbids a meaning carried by a glyph alone. The live
selection is therefore stated **in words** in band 4, where it also survives a
narrow terminal that truncates a glyph column unseen. This is the page's own
lesson: a sketch may propose a widget, but the norm decides whether it may exist.

## 3. States of the surface

| State | Intent | What exists today |
| --- | --- | --- |
| default, no pattern | every object of the `--kind` filter, in snapshot order, with the pre-selection of the file or of the model already marked in band 4 | shipped in `T6` |
| filtering | the listing narrows as characters arrive; no spinner and no partial table | shipped in `T6` |
| no row matches | one explicit sentence, never a bare header and never a zero-row table (section 5.2 item 12) | shipped: `No object matches this pattern.` |
| empty snapshot | the listing has nothing to show at all | shipped: `No object to select.`, and the prompt is not entered |
| selection applied | `tables[].selected` written once, through `acpgen.yaml_io`, comments and key order preserved | shipped in `T6` |
| cancelled | nothing written; `acp_model.yaml` byte-identical to its state before the prompt, and `No selection written.` on stdout | shipped in `T6` |
| non-TTY start | one `Error: ` line on stderr, exit 1, zero bytes read from stdin (section 5.2 item 16) | shipped; measured M3 |
| snapshot missing or ambiguous | one `Error: ` line naming the missing file or the count of snapshots | shipped; quoted in the tone guide |
| a key outside the closed map | nothing happens; the frame is redrawn unchanged | shipped in `T6` |

Every state ends on the one deterministic summary line of section 5.2 item 9,
including the cancelled one: the operator always learns what was listed and
what was selected.

## 4. Width behaviour

- 80 columns: the widest row is 64 columns, as `R-A-11` states, so nothing wraps
  and no horizontal overflow is possible.
- 120 and 200 columns: the table keeps its four declared widths and does not
  grow; bands 1, 2, 4 and 5 stay left-aligned on their own lines.
- A value longer than its column is truncated with `...` by
  `presentation.truncate`, inside the declared width, so the column grid never
  shifts.
- The selection band wraps its names and indents the continuation lines by the
  width of its label, so a long selection stays readable instead of running past
  the budget.

## 5. Keyboard

The prompt is keyboard-only by construction: there is no pointer on a console.
The seven keys are **not** designed on this page - `R-A-11` freezes them, `T6`
implements them, and `interaction-guidelines.md` quotes the map row by row. The
set equality between that map and section 7 is asserted by
`tests/test_design_checklist.py` in both directions, so a key added on one side
and not the other reddens the suite.

One consequence worth stating: no single printable character acts as a command.
`text` is text entry into the pattern line, and the six other keys are named
keys, so WCAG 2.2 criterion 2.1.4 has nothing to constrain here.

## 6. Fail-able check and honest limits

- Checked by machine: the `surface:` marker set, the single `Derived from:`
  locator, the key-set equality with section 7, the verbatim `Error: ` strings
  in the tone guide, and the label this page may not carry now that the surface
  ships.
- Not checked by machine: alignment of the sketch, the balance of the five
  bands, and the readability of a wrapped selection band. The evidence for those
  is `T10b`'s hands-on record at 80, 120 and 200 columns, taken by running the
  prompt, not by reading this page.
- Blocked: contrast, non-text contrast, 200 percent text and 320 px reflow of
  anything rendered in a browser stay `blocked (BLK-WEB-RENDER)`. They do not
  touch this console surface and are recorded in the checklist for completeness.
