# Design intent, committed before the surfaces (T10a)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T10a` (plan section 3), acceptance check section 4.12,
condition `C13`, decision **OQ-2 = A** (the design deliverables are in scope as
scoped). Blocked item carried: **`BLK-WEB-RENDER`** (plan section 6).

The artifacts are [docs/design/](../design/README.md). At landing no surface
shipped: `T10a` committed the intent, `T10b` records the as-built state in its
own `as-built/` pages and its own `review.md`, and neither rewrites the other.
Every surface has shipped since, so the intent pages were corrected in place
(commit `a1ac68c`) rather than rewritten: this note keeps what the pages said at
landing and adds what the code does now.

The as-built record is [docs/design/as-built/](../design/as-built/index.md),
committed with the demo and the hands-on review in `T10b` (`64effed`). The
released result is [docs/releases/v2.3.0.md](../releases/v2.3.0.md), with the
aggregate task note [docs/tasks/acpgen-v2.3.0.md](acpgen-v2.3.0.md), written by
`T9` (`8a4158c`).

Host for every measurement below: win64, CPython 3.14.7 (MSC v.1944 64-bit,
Windows-11-10.0.26300-SP0), default umask. Commands that run Python were run
from `tests/` as `../.venv/Scripts/python.exe`, or from the repository root as
`.venv/Scripts/python.exe`; the note says which.

## 1. What was produced

| File | Lines | What it is |
| --- | --- | --- |
| `docs/design/README.md` | 101 | the index, the conventions the checks rely on, the pin, and what is not claimed |
| `docs/design/select-prompt.md` | 116 | intent page for surface (a), the `select` prompt |
| `docs/design/generate-summary.md` | 95 | intent page for surface (b), the `generate` summary |
| `docs/design/generate-refusals.md` | 87 | intent page for surface (c), the two `generate` refusals |
| `docs/design/gui-root.md` | 105 | intent page for surface (d), the GUI `/` page |
| `docs/design/gui-about.md` | 101 | intent page for surface (e), the GUI `/about` page |
| `docs/design/component-inventory.md` | 81 | sixteen components, seven states per row, none empty |
| `docs/design/interaction-guidelines.md` | 166 | keyboard map, error-message tone guide, animation timings |
| `docs/design/wcag-2-2-aa-checklist.md` | 140 | one row per WCAG 2.2 A/AA criterion, one evidence class per row |
| `tests/test_design_checklist.py` | 710 | the machine checks, each with a planted-violation control |

Line counts at landing (`3d9d16f`), measured with `wc -l` on the nine pages and
the module, from the repository root. No other file was created or modified by
this task. The pages grew when they were corrected (`a1ac68c`); their current
counts are not restated here, because this table is the record of what `T10a`
committed.

## 2. The five surfaces, and what each page may quote

Exactly five `surface:` markers exist under `docs/design/`, one per page:

| Surface | Marker | Derived from (authority heading) | At landing (`3d9d16f`) | State now (measured) |
| --- | --- | --- | --- | --- |
| the `select` prompt | `select-prompt` | `## 7. Table selection (select)` | no - `select --interactive` refused | ships: `T6` (`6f8a69c`); the key map, the three status words, the header literal and both empty sentences are frozen by Part B section 7 `R-A-11` (`2805180`) |
| the `generate` summary | `generate-summary` | `## 11. Generated deliverables (generate)` | in part - `ddl`/`load`/`odt` printed it, the `all` closure was `T7`'s | ships for all four targets: `T4`+`T7` (`30482db`); one `generate --target all` writes `out/ddl`, `out/load`, `out/odt` and `manifest.json` |
| the two `generate` refusals | `generate-refusals` | `## 5. CLI commands` | the precondition copy only; the `DB-20`/`DB-23` copy was `T4`/`T7`'s | ships: `T4`+`T7` (`30482db`) - `SATELLITE_NO_ATTRIBUTE` and `PIT_MULTI_ACTIVE`, the identical line from `generate` and from `validate` (measured M12, M13) |
| the GUI `/` page | `gui-root` | `### 20.2 Loopback GUI control set (V7-V15)` | no - `Error: gui is not implemented in this build` | ships: `T5` (`8f7dca8`); the command prints its two startup lines and refuses a bad port (measured M9, M11) |
| the GUI `/about` page | `gui-about` | `### 20.1 Version authority (V1-V6)` | no - the same command refused | ships: `T5` (`8f7dca8`); the identity block of V12 is served (asserted in-process by `tests/test_acpgen_gui.py`), and the version literal it shows is `2.3.0` (measured M8, M10) |

The three guide pages derive from `### 5.2 CLI presentation contract (v2.3 —
normative)` (components), `### 5.1 Global options (v2.3 — normative)` (keys and
tone) and `### 20.3 What stays unproven` (evidence classes).

Quoting rule applied at landing, without exception: a string was quoted only if
the code or `docs/monitoring.md` already emitted it. The prompt's labels, its
selection marker characters, its empty sentences and every one of its keys were
therefore recorded as placeholders, because Part B section 7 was their norm home
and `T1b-1a` had not written it. `T1b-1a` (`2805180`) then froze the seven keys,
the header literal, the three status words and the two empty sentences, and the
correction pass replaced the placeholders with what the block and `T6` fix. The
one design proposal the norm refused is recorded on the page itself: a leading
marker column cannot exist under a header literal that starts at the first
column, so the selection is stated in words.

## 3. The derivative rule, and how the locator resolves

Each artifact carries exactly one line `Derived from: <heading>`. The locator is
the authority heading written with its `#` marks and with its **inline backticks
dropped**, so that `## 7. Table selection (`select`)` can be cited on one
markdown line without nesting code spans. Resolution is by heading equality
after whitespace normalisation, and it must find **exactly one** heading: an
unknown heading resolves to zero and a duplicated one to two, and both redden.

Eight locators, eight pages; the index carries none and states no design claim,
so it is excluded by name rather than by pattern, and the exclusion is asserted
(`test_the_index_carries_no_locator_and_no_marker`).

## 4. Evidence classes, and the six blocked subjects

The checklist uses three tokens and no others: `measured`, `proxy`,
`blocked (<CODE>)`. The page states, in its own opening, that these are evidence
classes and not a conformance score, and that **WCAG 2.2 AA is not claimed**.

Six subjects are pinned to `blocked (BLK-WEB-RENDER)` and to nothing else:
contrast (`1.4.3`), non-text contrast (`1.4.11`), 200 percent text (`1.4.4`),
320 px reflow (`1.4.10`), screen-reader traversal (`4.1.2`), and browser-side
(DNS) rebinding, which is not a WCAG criterion and carries its own row labelled
`n/a`. Four further rows are blocked for the same reason and are named as such:
text spacing (`1.4.12`), focus visible (`2.4.7`), focus not obscured (`2.4.11`)
and target size (`2.5.8`).

Thirty-nine rows carry `proxy`, ten carry `blocked (BLK-WEB-RENDER)` and seven
carry `measured` (the six mandated subjects, the four further rendered
properties, and the seven commands of section 5). Every `measured` row names a
measurement id, and each id is declared with its exact command and its observed
result in the page's own table.

## 5. Checks, and what they returned

All commands were run at `fed055d`, from `tests/` unless stated otherwise.

| Command | Result |
| --- | --- |
| `../.venv/Scripts/python.exe -m unittest test_design_checklist` | `Ran 25 tests`, `OK (skipped=1)`, exit 0 |
| `../.venv/Scripts/python.exe -m unittest test_design_checklist -v` | the 25 ids, with the skip reason naming `T1b-1a` |
| `grep -rn '^surface:' docs/design/` (repo root) | five lines, five names |
| `grep -rn '^Derived from:' docs/design/` (repo root) | eight lines, one per artifact |
| `grep -rlP '\x1b' acpgen/presentation.py acpgen/selection.py acpgen/generate.py docs/monitoring.md` (repo root) | no file matched, exit 1 |
| `git rev-parse HEAD` (repo root) | `fed055de9c54f71323bc06e507c3fd132418f32d` |
| `sha256sum spec/acpgen_and_monitor.spec` (repo root) | `247734afdf30bbf4bb1b39f750d8febf0e3e7bb134da65528c8e08a3e38cebe3` |
| `wc -l spec/acpgen_and_monitor.spec` (repo root) | 2675 |

The criterion-row count is measured on the checklist itself, from the
repository root (the pattern carries a pipe, so it is fenced here rather than
written inside a table cell):

```text
$ grep -c '^| [0-9]' docs/design/wcag-2-2-aa-checklist.md
55
```

The ten measurements the checklist cited at landing, each run and recorded with
its observed result, are: the ESC scan (M1), `--help` at 70 columns and zero
non-ASCII lines (M2), the non-TTY refusal of `select --interactive` (M3), the
missing-model refusal of `generate` with no `out/` created (M4), the argparse
pair for a bad `--target` (M5), a rendered table row at 53 columns (M6), the
non-ASCII refusal (M7), the version literal `2.3.0` (M8), the `gui` refusal (M9)
and `acpgen --version` (M10). The checklist declares thirteen ids now: M9 was
re-measured and M11 to M13 were added by the correction pass, because the GUI
and the two shipped refusals replaced what M9 used to record.

Every control reddens when planted: a sixth `surface:` marker, a marker on a new
page, a second `Derived from:` line, an unknown locator, a duplicated authority
heading, a blank state cell, an undeclared component, a refusal removed from the
tone guide, a second verdict token, a conformance word beside a blocked token, a
blocked subject downgraded to `proxy`, and a `measured` row stripped of its
measurement id. Each control works on a temporary copy; the repository tree is
never modified.

## 6. What was handed over, and where it landed

**The key map.** At landing, the equality between the shortcut map and the key
set of Part B section 7 was written behind a skip whose reason named `T1b-1a`:

```text
test_the_shortcut_map_equals_the_key_set_of_part_b_section_7
  ... skipped 'the key map of Part B section 7 is written by T1b-1a, ...'
```

`T1b-1a` (`2805180`) wrote that section and retired the skip in the same commit,
so the equality between the map in
[docs/design/interaction-guidelines.md](../design/interaction-guidelines.md)
section 1 and the seven keys of `## 7. Table selection (select)` is now
evaluated in both directions, with a planted eighth key that must redden. The map
records the four console bindings that existed at landing (`-h`/`--help`,
`--version`, `--verbose`/`--no-verbose`, the interrupt that exits 130) and the
seven frozen prompt keys.

**A finding that was fixed in `T1b-1a`.** The authority wrote the second status
word as `already modeled` (one word, one `l`) while the code emits
`already-modelled` (`acpgen/selection.py`, `STATUS_MODELLED`). One spelling was
required by the task description of "the measured status-word set and its one
spelling", and the fix belonged to `T1b-1a`, not to this task; it landed there.
Measured now:
`grep -c "already modeled" spec/acpgen_and_monitor.spec` → `0` (exit 1).

## 7. Known limits

- **Alignment is not machine-checkable.** The ASCII sketches fix bands, order
  and widths, and a machine can check the marker set, the locator, the verdict
  tokens and the widths quoted from the code. It cannot check whether a sketch
  looks balanced. The evidence for that is `T10b`'s hands-on record at 80, 120
  and 200 columns, taken by running the surfaces.
- **Hover and active are recorded as not applicable on plain ASCII.** The
  console has no pointer, so those two states cannot exist for a console
  component; the inventory says so in words instead of leaving the cell empty.
  Where a state does exist but belongs to the browser (a link's hover, focus and
  active rendering) the cell says `browser-rendered, unobservable in-process`
  rather than claiming it or declaring it absent.
- **`BLK-WEB-RENDER` stays blocked.** Contrast, non-text contrast, 200 percent
  text, 320 px reflow, screen-reader traversal and browser-side rebinding have
  no evidence and no claim. The checklist's opening says the page is not a
  conformance score, and no conformance word appears on a line carrying a
  blocked token.
- **Two `Error: ` templates are unreachable from any CLI invocation.** `--kind`
  and `--target` are parser-restricted, so `SELECTION_KIND_INVALID` and
  `GENERATE_TARGET`'s unknown-value form are raised in-process only; the CLI
  emits the `usage:` pair and exits 2 (measured M5). Both are still quoted in
  the tone guide, because an in-process caller can raise them. A third entry
  stood here at landing, `SELECTION_INTERACTIVE_UNAVAILABLE`, reachable only
  with a terminal; `T6` removed that refusal when it implemented the prompt, and
  the correction pass removed its row from the guide.
- **The loopback pages emit no `Error: ` string at all**: section 20.2 V13
  returns a generic body naming the status code. At landing the command that
  serves them printed `Error: gui is not implemented in this build`, from the CLI
  dispatch; that line disappeared when `T5` landed (`8f7dca8`). The command now
  prints two startup lines and one refusal of its own for a bad port (measured
  M9 and M11), and both are quoted on
  [docs/design/gui-root.md](../design/gui-root.md).
- **The locators are coupled to heading text.** If a later task renames one of
  the eight headings, the corresponding page's `Derived from:` line is one edit
  and the check reddens until it is made. That is the designed behaviour
  (headings, never line numbers), and it is why the pin is written once in the
  index rather than repeated on every page.
- **The demo and the hands-on review were `T10b`'s.** At landing no demo was
  committed and `docs/design/demo/` did not exist. Both have since landed in
  `64effed`: the scripted demo with its `expected/` output, the as-built pages
  and the review record. This note does not restate them; the review is
  [docs/design/review.md](../design/review.md).

## 8. Working-tree note at landing

The run recorded in section 5 was taken with two uncommitted modifications in
the tree that this task did not make: `spec/acpgen_and_monitor.spec` and
`spec/monitoring.spec` carry the parallel `T1b-1` write (2812 lines and sha256
`ced560f7…` on disk, against 2675 lines and `247734af…` at `fed055d`). The
measurements above name the committed blob; the eight locators were re-resolved
against the working file as well and still resolve to exactly one heading each,
and the clause text quoted on the pages (the constructor line of V12, section
20.3's blocked-subject sentence, section 7's block) is unchanged in that write.

That window closed. The pin of these pages moved to `7176ab29…` / 2907 lines at
`0794e92`, because `T1b-1a` wrote Part B section 7; the reviewed-blob pin landed
afterwards in `T11` (`313f19a`). At `8a4158c` the authority is `39d7620b…` /
3074 lines, measured with `git show 8a4158c:spec/acpgen_and_monitor.spec`
piped through `sha256sum` and `wc -l`. No `Derived from:` locator needed a line
number through any of those writes.
