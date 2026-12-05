# As built - the `select` prompt

as-built: select-prompt

**As built at `0794e92`.** `acpgen select --interactive` is the console mode of
Part B section 7 and it runs: four keystrokes, four frames, one summary line, and
`tables[].selected` written by `Enter` alone. The intent page is
`../select-prompt.md` (`T10a`); this page states what shipped, quotes the
capture of `docs/design/demo/expected/01-select-prompt.txt`, and records where
the shipped frame differs from the intent sketch.

Derived from: ## 7. Table selection (select)

## 1. What the operator runs

| Item | As built | Source |
| --- | --- | --- |
| command | `acpgen select --interactive`; `--file PATH` pre-selects and the console adjusts; `--kind {view,table,all}` narrows | `acpgen/cli.py`, the `select` subparser |
| keys | exactly seven: `text`, `Backspace`, `Up`, `Down`, `Tab`, `Enter`, `Esc`; a sequence the map does not name does nothing | `acpgen/presentation.py`, `PROMPT_KEYS` and `KEY_SEQUENCES` |
| columns | `name`, `columns`, `rows`, `status` at the declared widths 26 / 7 / 8 / 17 | `acpgen/selection.py`, `HEADERS` and `WIDTHS` |
| status words | `new`, `already-modelled`, `changed`, and no fourth word | `acpgen/selection.py`, `STATUS_*` |
| unknown row count | `-` | `acpgen/presentation.py`, `NULL` |
| empty snapshot | `No object to select.`, no prompt opened, zero bytes read | `acpgen/selection.py`, `EMPTY_LISTING` |
| empty filter | `No object matches this pattern.`, the table replaced, never a zero-row table | `acpgen/selection.py`, `EMPTY_FILTER` |
| cancel | `Esc`, or the end of the key stream, writes nothing and prints `No selection written.` | `acpgen/selection.py`, `run_select` |
| last line | one summary line, always last | `acpgen/selection.py`, `run_select` |

## 2. The first frame, captured

One frame is the pattern line, the counter, the four columns, the selection band
and the key footer, appended and never repainted in place, because an in-place
redraw needs the ESC byte that section 5.2 item 5 forbids.

```text
pattern:
3 of 3 rows match; row 1 is PRODUCT.

name                        columns  rows      status
PRODUCT                     5        -         new
CUSTOMER_V                  7        1200      changed
ORDER_LINE_V                8        48321     already-modelled

selected (2): CUSTOMER_V, ORDER_LINE_V
keys: text narrows, Backspace deletes, Up and Down move
Tab selects or deselects the row under the cursor
Enter writes acp_model.yaml, Esc cancels.
```

The three status words and the `-` of an object whose statistics are stale
appear in one frame on purpose: the demo's listing model is built so that one
object is `new`, one is `changed` because its satellite names a column the
snapshot no longer holds, and one is `already-modelled`.

## 3. The empty filter, captured

```text
pattern: ZZ
0 of 3 rows match.

No object matches this pattern.
```

The five band lines after it keep the selection in words and repeat the key
footer, so the operator never loses the way out. The frame repeats once per
keystroke: two characters produce two empty-filter frames for one run.

## 4. The refusal, captured

Without a terminal the command prints one line and reads nothing:

```text
Error: this command needs a terminal; run it without --interactive
```

Exit code `1`. The same run inside a terminal handle, with the same command
line, opens the prompt, so the refusal is the terminal check of section 5.2
item 16 and not a missing feature.

## 5. What `Enter` wrote, captured

```text
tables[].selected: CUSTOMER_V = false
tables[].selected: ORDER_LINE_V = true
tables[].selected: PRODUCT = true
tables[] entries: 3
```

The first `Tab` selected the row under the cursor (`PRODUCT`), the second
deselected `CUSTOMER_V`, and `Enter` wrote the answer. `Esc`, and a key stream
that ends without `Enter`, leave the file untouched - the demo's second run
cancels and prints `No selection written.` with the summary line still last.

## 6. The intent page after the `a1ac68c` correction

`../select-prompt.md` was corrected at `a1ac68c` and now opens
"Design intent, shipped in `T6` (`6f8a69c`)". The three differences this record
first listed are closed, and each is stated the same way on both pages:

| The first sketch said | The intent page says now | What this record captures |
| --- | --- | --- |
| a leading `selection-marker` cell per row, its two characters "to be frozen by `T1b-1a`" | no marker column, and a correction paragraph that names the two reasons `R-A-11` dropped it - the header row is a literal that starts at the first column, and section 5.2 item 14 forbids a meaning carried by a glyph alone - so the selection is stated in words | the frame of §2, whose band reads `selected (2): CUSTOMER_V, ORDER_LINE_V` and whose rows start at column 1 under that header |
| a `not-implemented refusal` row quoting `Error: the interactive selector is not implemented in this build` | gone: `grep -c "not implemented"` on that page returns `0`, and no module of `acpgen/` emits the line | the one refusal of §4, the terminal check of section 5.2 item 16 |
| "filtering", "no row matches" and "cancelled" recorded as not shipped | every row of its states table says the state ships: five of the nine read that `T6` shipped them, two carry the empty sentence they print, one is the measured non-TTY refusal and one is the key outside the closed map | the frames of §2 and §3, and the persisted selection of §5 |

Both pages take the same norm home: Part B section 7, whose `R-A-11` block was
frozen at `2805180` - the landing that wrote the key map, the status words, the
header row and the two empty sentences before the prompt existed - and which the
code of `6f8a69c` conforms to. `../review.md` `FR-1` and `FR-2` record the two
findings, each closed by `a1ac68c`; nothing on this subject remains open here.

No key, label or empty sentence of this surface is invented on this page: every
one of them is either a literal of `R-A-11` or a string the demo re-derived from
the code.

## 7. What is a check and what is a judgement

- Checked by machine: the demo's recursive diff (the captured bytes against
  `expected/`), the marker set, the single `Derived from:` locator, the
  byte-identity of every fence line with a declared source, and the key set
  equality of `../interaction-guidelines.md` with `R-A-11`.
- A review judgement, not an assertion: whether the four bands read well, whether
  a frame per keystroke is the right weight (see `../review.md` finding `FR-7`),
  and the wording of the footer.
- Blocked, and not claimed here: a driven real terminal. `BLK-TTY-INTERACTIVE`
  and `NT-TTY-SELECT` stand. The prompt was replayed through the handle-level
  `isatty` seam and a typing stdin, which proves the code path and never the
  terminal discipline.
