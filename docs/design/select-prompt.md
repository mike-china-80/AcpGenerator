# Design intent - the `select` prompt

surface: select-prompt

**Design intent - surface not shipped.** The interactive selector of Part B
section 7 does not exist in this build: `select --interactive` is refused before
a byte is read (measurement M3, the non-TTY refusal that the CLI can reach
today). This page fixes the *structure* of the prompt so that `T1b-1a` can write
its norm text and `T6` can implement it. It invents no key binding, no label and
no empty sentence: every quoted string is one the code emits today, and every
unquoted element is a placeholder.

Derived from: ## 7. Table selection (select)

## 1. What exists today, quoted

These strings are in the tree at `fed055d`. They are quoted, not designed.

| Element | String or value as it is emitted | Source |
| --- | --- | --- |
| column names | `name`, `columns`, `rows`, `status` | `acpgen/selection.py`, `HEADERS` |
| column widths | 26, 7, 8, 17 | `acpgen/selection.py`, `WIDTHS` |
| status words | `new`, `already-modelled`, `changed` | `acpgen/selection.py`, `STATUS_NEW` / `STATUS_MODELLED` / `STATUS_CHANGED` |
| unknown row count | `-` | `acpgen/presentation.py`, `NULL` |
| empty listing | `No object to select.` | `acpgen/selection.py`, `EMPTY_LISTING` |
| last line | `{n} object listed, {m} selected, {k} new, {j} changed.` | `acpgen/selection.py`, `run_select` |
| non-TTY refusal | `Error: this command needs a terminal; run it without --interactive` | `acpgen/presentation.py`, `require_tty` (measured M3) |
| not-implemented refusal | `Error: the interactive selector is not implemented in this build` | `acpgen/selection.py`, `run_select` |
| options of the surface | `--file PATH`, `--interactive`, `--kind {view,table,all}` | the parser of `select` (`acpgen/cli.py`); the `select` row of `docs/monitoring.md` names `--file` and `--interactive` |

The four declared widths plus the three two-space separators make the widest
possible row 64 display columns (26 + 2 + 7 + 2 + 8 + 2 + 17), inside the
80-column budget of section 5.2 item 8. A rendered row is narrower because
trailing spaces are removed: M6 measured 53 columns for one synthetic row.

## 2. Structure of the prompt (design intent)

The prompt is the console mode of section 7: a filterable multi-select list over
the same four columns as the shipped listing, plus a selection marker and a
key-hint footer. Reading order top to bottom: the typed pattern, the counter,
the table, the footer.

```text
<the pattern the operator types>
<counter: how many rows match, of how many are listed>

name                        columns  rows      status
-------------------------------------------------------------
<mark> CUSTOMER_V           12       -         new
<mark> ORDER_HEADER_V       18       1204      already-modelled
<mark> ...
-------------------------------------------------------------
<footer: the keys T1b-1a freezes>
```

The two object names and their counts in that sketch are synthetic. The column
names, the widths, the `-` placeholder and the three status words are the
code's, as quoted in section 1.

Anatomy, in the order the operator meets it:

| Band | Content | Status |
| --- | --- | --- |
| 1 | the pattern line: one editable line, matched against the object names | label wording not frozen |
| 2 | the counter: `<matching> of <listed>`, recomputed on every keystroke | wording not frozen |
| 3 | the header row: the four strings of section 1, unchanged | quoted today |
| 4 | the rows: marker column, then `name` / `columns` / `rows` / `status` | widths quoted today; the marker is intent |
| 5 | the footer: the key hints | keys and wording frozen by `T1b-1a` |

The marker is sketched as a bracketed cell because the operator needs to tell a
selected row from an unselected one at a glance. The characters of the two
marker states are **not** decided here: `T1b-1a` freezes them with the rest of
section 7, and `T6` implements that text. This page claims no binding.

## 3. States of the surface

| State | Intent | What exists today |
| --- | --- | --- |
| default, no pattern | every object of the `--kind` filter, in snapshot order | the listing renders `new` / `already-modelled` / `changed` per row |
| filtering | the list narrows as characters arrive; no spinner, no partial table | not shipped |
| no row matches | one explicit sentence, never a bare header and never a zero-row table (section 5.2 item 12) | the sentence is not frozen; `No object to select.` is the shipped listing's empty state, not the prompt's |
| selection applied | `tables[].selected` written once, through `acpgen.yaml_io`, comments and key order preserved | file mode does exactly this |
| cancelled | nothing written; `acp_model.yaml` byte-identical to its state before the prompt | not shipped |
| non-TTY start | one `Error: ` line on stderr, exit 1, zero bytes read from stdin (section 5.2 item 16) | measured M3 and M9 |
| snapshot missing or ambiguous | one `Error: ` line naming the missing file or the count of snapshots | shipped; quoted in the tone guide |

## 4. Width behaviour

- 80 columns: the widest row is 64 columns (section 1), so nothing wraps and no
  horizontal overflow is possible.
- 120 and 200 columns: the table keeps its four declared widths and does not
  grow; the counter and the footer stay left-aligned on their own lines.
- A value longer than its column is truncated with `...` by
  `presentation.truncate`, inside the declared width, so the column grid never
  shifts.

## 5. Keyboard

The prompt is keyboard-only by construction: there is no pointer on a console.
The keys are **not** designed here - Part B section 7 is their norm home and
`T1b-1a` freezes them before `T6` implements them. The map in
`interaction-guidelines.md` therefore records the bindings that exist today and
marks the prompt's as pending, and the equality check between that map and
section 7 is skipped until `T1b-1a` lands.

## 6. Fail-able check and honest limits

- Checked by machine: the `surface:` marker set, the single `Derived from:`
  locator, and the verbatim `Error: ` strings in the tone guide.
- Not checked by machine: alignment of the sketch, the balance of the five
  bands, and the choice of the marker characters. The evidence for those is
  `T10b`'s hands-on record at 80, 120 and 200 columns, taken by running the
  prompt, not by reading this page.
- Blocked: contrast, non-text contrast, 200 percent text and 320 px reflow of
  anything rendered in a browser stay `blocked (BLK-WEB-RENDER)`. They do not
  touch this console surface and are recorded in the checklist for completeness.
