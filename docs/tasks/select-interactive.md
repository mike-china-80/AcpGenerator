# T6 - the `select` console prompt

| Key | Value |
| --- | --- |
| Task | `T6` of [the plan](../plans/acpgen-and-monitor-plan.md) §3; check list §4.11 |
| Owner | developer; reviewers `tester` (the in-process evidence), `product_designer` (the bands of the prompt) |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan) |
| Status | **Partial by construction** - see §8. The code path closes; the real-terminal proof stays `BLK-TTY-INTERACTIVE` / `NT-TTY-SELECT` |
| Scope | Offline and **in-process**: no database, no credential, no network, no child process, no pseudo-terminal. The prompt is driven through two seams - a handle-level `isatty` and an injected key stream |
| Request | `spec/acpgen_and_monitor.spec` Part B §7 `R-A-11` (the key map, the header literal, the three status words, the two empty sentences), §5.2 items 5, 8, 9, 12, 14 and 16; plan §3 row `T6`, §4.5, §4.11, §4.13 |
| Baseline | `git rev-parse HEAD` = `30482db77ca3015b449998d5a2432a11013f95ed`; authority blob `12cef038e0b419032f2e6d95d43593f5a1750862`, sha256 `7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94`, **2907** lines, unchanged by this task (`git status --short spec/` empty before and after); win64 CPython **3.14.7** (`Windows-11-10.0.26300-SP0`) through the repository `.venv` |

## 1. What closed

`acpgen select --interactive` is now the console mode of Part B §7 instead of a
one-line refusal. The whole console decision lives in two modules: the key and
TTY helper in `acpgen/presentation.py`, the prompt itself in
`acpgen/selection.py`.

- **No new CLI option.** `--interactive` already exists on `select`
  (`acpgen/cli.py`, `--file`/`--interactive`/`--kind`); `acpgen/cli.py` was not
  edited, and the prompt is driven in-process through `answers=`, which is
  decision `PD-1` (`S1-09`: no command accepts scripted input).
- **No new `Error: ` string.** The only refusal of the surface is the existing
  `INTERACTIVE_TTY_REQUIRED` of `presentation.require_tty`, which now governs the
  prompt as §5.2 item 16 governs every interactive command. The retired line
  `the interactive selector is not implemented in this build`
  (`SELECTION_INTERACTIVE_UNAVAILABLE`) is gone from the code.
- **The file mode pre-selects, the console adjusts** (`--file` together with
  `--interactive`): the patterns seed the initial selection and only `Enter`
  writes `acp_model.yaml`; `Esc` leaves the file's pre-selection unwritten too.
  Both modes go through the same write path, `selection._apply`, which touches
  `tables[].selected` only and preserves comments, key order and `origin`.
- **One frame per keystroke**, appended and never repainted in place: an in-place
  redraw needs the ESC byte, which §5.2 item 5 forbids in output. One frame is
  the pattern line, the counter, the four declared columns, the selection band
  and the key footer.
- **Exactly one summary line still ends the command** (§5.2 item 9): the same
  `{n} object listed, {m} selected, {k} new, {j} changed.` line the listing
  prints, computed from what is on disk after `Esc` and from what was written
  after `Enter`.

A driven run, synthetic fixtures, three status words in one frame:

```text
pattern:
3 of 3 rows match; row 1 is PRODUCT.

name                        columns  rows      status
PRODUCT                     6        -         new
CUSTOMER_V                  8        1200      changed
ORDER_LINE_V                9        48321     already-modelled

selected (2): CUSTOMER_V, ORDER_LINE_V
keys: text narrows, Backspace deletes, Up and Down move
Tab selects or deselects the row under the cursor
Enter writes acp_model.yaml, Esc cancels.
```

and the same prompt after two characters that match no row:

```text
pattern: ZZ
0 of 3 rows match.

No object matches this pattern.

selected (1): ORDER_LINE_V
keys: text narrows, Backspace deletes, Up and Down move
Tab selects or deselects the row under the cursor
Enter writes acp_model.yaml, Esc cancels.
No selection written.
3 object listed, 1 selected, 0 new, 2 changed.
```

The header row above is `R-A-11`'s literal, produced by the same
`presentation.table(HEADERS, rows, widths=WIDTHS)` call the listing uses, so the
prompt and the listing cannot drift apart.

## 2. The key map implemented, against §7

`presentation.PROMPT_KEYS` is the one tuple the prompt loop, the footer and the
key-set test read. `presentation.key_of` decodes one byte sequence to a frozen
name, `presentation.key_named` accepts either a name or a sequence, and
`presentation.read_key` reads one keystroke from a handle.

| Key (§7) | Sequence accepted | Effect in this build |
| --- | --- | --- |
| `text` | any printable ASCII character `0x20`-`0x7E` | appends to the pattern line and narrows the listing to the objects whose name carries the pattern (case-insensitive substring, §7) |
| `Backspace` | `0x7F` or `0x08` | deletes the last character of the pattern line |
| `Up` | `ESC [ A` | moves the row cursor one row up, without changing the selection |
| `Down` | `ESC [ B` | moves the row cursor one row down, without changing the selection |
| `Tab` | `0x09` | selects, or deselects, the row under the cursor |
| `Enter` | `CR` or `LF` | writes `tables[].selected` and returns |
| `Esc` | `ESC` | returns without writing `acp_model.yaml` |

**The map is closed.** A sequence it does not name yields `None` and does
nothing; there is no second binding family and no `Ctrl+C` binding (the CLI's
interrupt of §5.2 item 15 still applies). The cursor and the selection are
stated in words - `row 2 of 3: CUSTOMER_V`, `selected (2): ...` - never by a
glyph alone (§5.2 item 14), and the statement sits outside the four-column
table so the header row stays `R-A-11`'s literal.

## 3. The two empty states stay distinct

| State | Sentence | Exit | Reached by |
| --- | --- | --- | --- |
| empty snapshot, or a `--kind` filter that lists nothing | `No object to select.` (`selection.EMPTY_LISTING`, live before this task) | 0 | no prompt is opened, **zero** bytes are read |
| a pattern that matches no row of a non-empty listing | `No object matches this pattern.` (`selection.EMPTY_FILTER`, frozen by `T1b-1a`) | 0 | inside the prompt; it replaces the table, never a bare header and never a zero-row table (§5.2 item 12) |

The operator acts differently on the two, which is why `R-A-11` excludes one
sentence for both; the build asserts both, and the empty-filter frame repeats as
the operator types (one occurrence per frame, one header row in the whole run).

## 4. The width budget

- The declared grid is 26 + 2 + 7 + 2 + 8 + 2 + 17 = **64** display columns
  (`selection.WIDTHS`, §7), inside the 80 of §5.2 item 8.
- Measured widest line of a driven five-key run: **55** columns; widest row:
  **53** (trailing spaces are removed by `presentation.table`):
  `../.venv/Scripts/python.exe build/measure_t6.py` on win64 CPython 3.14.7.
- A value longer than its column is truncated with `...` inside the declared
  width, so the grid never shifts: an object name of 47 characters renders as
  `AN_OBJECT_NAME_LONGER_T...  1        7         new` in a 26-column cell.
- The selection band wraps at the 80-column budget with a hanging indent, and
  the pattern line and the counter are truncated rather than wrapped.

## 5. Evidence

Host for every number below: win64 CPython **3.14.7** through the repository
`.venv`, run from `tests/`, `git rev-parse HEAD` = `30482db`.

| Command | Result |
| --- | --- |
| `../.venv/Scripts/python.exe -m pytest test_acpgen_selection.py -q` | **49 passed, 131 subtests** (24 test methods before this task) |
| `../.venv/Scripts/python.exe -m pytest test_design_checklist.py -q` | **29 passed, 204 subtests** - the key-map equality between §7 and `docs/design/interaction-guidelines.md` stays green, and no design page was edited |
| `../.venv/Scripts/python.exe -m pytest test_design_checklist.py -q -k KeyMapEquality` | 5 passed |
| `../.venv/Scripts/python.exe -m pytest test_acpgen_packaging.py -q` | 39 passed (non-regression of a module this task does not own) |
| `../.venv/Scripts/python.exe build/control_t6.py` | **12/12 planted violations reddened** |
| `echo "" \| ../.venv/Scripts/python.exe -m acpgen select --interactive` (from the repository root) | one line on stderr, `Error: this command needs a terminal; run it without --interactive`, exit **1** - the end-to-end shape of §5.2 item 16 that a caller without a terminal meets today |
| `../.venv/Scripts/python.exe -m acpgen select --help` | the page is unchanged: `--file`, `--interactive`, `--kind` only, so no new option exists |

What the new assertions cover, in the plan's own terms (§4.11):

- **`isatty=True`**: the whole first frame is pinned byte for byte
  (`PINNED_PROMPT_ENTER`); the prompt states its own seven keys; the four
  columns are printed with the three status words (`new`, `changed`,
  `already-modelled` read out of the rendered status column, not out of the
  constants); every line is at most 80 columns and plain ASCII; a multi-select
  persists into `tables[].selected` with `origin: suggested`; a second run
  resumes from the previous answer and shows it pre-selected; the same holds when
  the keys arrive from the stdin handle instead of `answers=`; `Esc` and the end
  of the key stream both cancel without touching a byte of the model.
- **`isatty=False`**: `cli.main(["select", "--interactive"])` prints exactly one
  `Error: ` line naming cause and remedy, exits 1, and the sentinel stdin - whose
  `read` raises - records **zero** reads.
- **Both empty cases** as in §3, plus the sentence pair asserted distinct.
- **The key set**: `set(presentation.PROMPT_KEYS)` equals the seven keys the
  `R-A-11` table of the authority freezes (read from the authority at run time),
  each key is exercised against its documented effect, and the closed map is
  asserted from both sides (an eighth code key, a dropped code key, a planted
  eighth authority key, `F1` and `0x01` rejected).
- **No escape byte** in any output, with the forbidden byte asserted absent from
  the pinned frame as well.

The **planted-violation controls** of `build/control_t6.py` (throwaway, not
committed) monkeypatch one property at a time and require the named test to
redden; each control also asserts the test is green without the plant, so a
vacuous assertion cannot pass the control:

| Planted violation | Test that reddens |
| --- | --- |
| an eighth code key `F1` | `KeyMapTests.test_the_prompt_key_set_equals_part_b_section_7` |
| a code key dropped (`Tab`) | the same test |
| an eighth key the footer does not state | `test_the_prompt_states_its_own_keys` |
| a fourth status word (`archived`) | `test_the_four_columns_and_the_three_status_words_are_printed` |
| one sentence for both empty states | `test_an_empty_filter_prints_its_own_sentence_not_a_zero_row_table` and `test_the_two_empty_sentences_are_distinct` |
| a width budget of 200 columns | `test_a_terminal_run_prints_the_pinned_frame` |
| no truncation inside the declared column | `test_a_long_object_name_is_truncated_inside_its_column` |
| a non-TTY start that reads anyway | `test_without_a_terminal_one_error_line_and_zero_bytes_read` |
| a selection that is never written | `test_multi_select_persists_into_tables_selected` |
| `Esc` that writes `acp_model.yaml` | `test_esc_writes_nothing_not_even_the_file_pre_selection` |
| a prompt that ignores `answers` and reads stdin | `test_the_end_of_the_key_stream_cancels_like_esc` |

Both driver scripts - `build/measure_t6.py` and `build/control_t6.py` - live in
this worktree's gitignored `build/`, which is why the two tables above quote
their output instead of citing a path the branch does not carry.

## 6. What was not touched

- `acpgen/cli.py` - no option was added; `select` keeps `--file`,
  `--interactive`, `--kind`.
- `docs/design/**` - read (`select-prompt.md`, `interaction-guidelines.md`,
  `component-inventory.md`) and never edited; `T10b` owns the as-built record.
- `orchestration/**`, `spec/**`, `tests/fixtures/**` - untouched, so the golden
  and the snapshot fixtures are byte-identical.
- The non-interactive listing: its bytes, its empty sentence and its summary line
  are the ones the suite already pinned.

## 7. Files

| File | Change |
| --- | --- |
| `acpgen/presentation.py` | the key and TTY helper: `KEY_*`, `PROMPT_KEYS`, `KEY_SEQUENCES`, `key_of`, `key_named`, `key_token`, `read_key`; the module docstring now cites the authority and the key map |
| `acpgen/selection.py` | the console prompt: `EMPTY_FILTER`, the band labels, `_visible`, `_band`, `_frame`, `_reader`, `_prompt`; `_matched`/`_apply` share one write path; `run_select(..., answers=None)`; the docstring no longer cites the retired `spec/acpgen.spec` |
| `tests/test_acpgen_selection.py` | 25 new tests: the pinned frame, the key map and its controls, the two empty states, the width budget, persistence, resume, the terminal-handle seam and the refusal |
| `docs/tasks/select-interactive.md` | this note |

## 8. Status is Partial, and why

`BLK-TTY-INTERACTIVE` / `NT-TTY-SELECT` stand unchanged. The in-process proof
above is a proof of the **code path**, never of a driven real terminal, and three
limits are named rather than papered over:

1. **No character-at-a-time terminal mode.** Entering raw mode needs `termios`
   or `msvcrt`, neither of which this build imports; on a real terminal the
   operator's keystrokes therefore arrive line-buffered, and a key sequence is
   only one keystroke once that mode exists. The decoder, the loop and the state
   are exercised; the terminal discipline is not.
2. **`Esc` is one byte of lookahead.** The reader follows an escape introducer
   only while the bytes are a proper prefix of `ESC [ A` or `ESC [ B`, so a lone
   `Esc` is `Esc` and at most one following byte is consumed (`ESC q` is one
   unnamed key, `Alt+q`, and does nothing). A real terminal driven by hand is
   what decides whether that feels right.
3. **Frames accumulate.** Without the ESC byte there is no in-place repaint, so a
   long session scrolls. `T10b`'s hands-on record at 80, 120 and 200 columns is
   the evidence for how that reads; this note does not claim it reads well.

## 9. Findings for the Lead (not fixed here, outside my files)

- **`docs/design/interaction-guidelines.md` §3.3 still quotes
  `SELECTION_INTERACTIVE_UNAVAILABLE`** (`Error: the interactive selector is not
  implemented in this build`) and `select-prompt.md` §1 still lists that line as
  a live refusal. The code no longer emits it. The tone check is inclusion, not
  equality (code ⊆ guide), so both pages stay green while going stale - `T10b`
  or the page owner should drop the row; I did not edit `docs/design/**`.
- **`docs/design/select-prompt.md` §2 and `component-inventory.md` describe a
  leading `selection-marker` cell and a cursor glyph "frozen by `T1b-1a`".**
  `R-A-11` as landed freezes no marker characters, and its header row is a literal
  that starts with `name` at the first column, so a leading marker cell would
  leave the header above no column. I conformed to the landed norm: the selection
  and the cursor are stated in words outside the table (§5.2 item 14). The
  as-built reconciliation belongs to `T10b`.
- **The plan's ownership table (§3, "Sequential ownership") lists
  `orchestration/presentation.py` as `T6`'s**, while the `T6` row and this
  assignment say `acpgen/presentation.py`. The file edited is
  `acpgen/presentation.py`; the plan line is a slip worth correcting.
- **`CHANGELOG.md` has no `[Unreleased]` entry for this task.** `AGENTS.md` asks
  for one per change; every task of this plan since `d522b07` has left the file
  alone, so I followed the branch convention and did not touch it - say if the
  Lead wants it here instead of at release time.

## 10. Rollback

Reverting `acpgen/selection.py` and the key helper of `acpgen/presentation.py`
restores the one-line refusal, and `tests/test_acpgen_selection.py` must be
reverted with them: the interactive tests pin the prompt's frame byte for byte,
so a half reverted tree fails rather than silently listing. No fixture, no golden
and no other command's output depends on this task, so the rollback has no
consequence outside the prompt.
