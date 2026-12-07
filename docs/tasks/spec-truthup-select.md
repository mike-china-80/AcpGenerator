# Spec truth-up — Part B §7's select text, before the code (T1b-1a)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T1b-1a` (plan §3, acceptance checks in §4.5, conditions `C2`
and `C3` in §4.3, identifier record `S1-21` in §1.4). Authority after this task:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec).

**Role note.** This note is written by the `documentalist` under the norm text of
`agents/spec_specialist.md`, applied by the same session: no separate
`spec_specialist` session exists for `T1b-1a`, so the rules of that profile
(requirement IDs, one RFC 2119 keyword, one testable check per amended block, one
live statement per rule, scope and consistency) were applied here directly. The
consequence is stated in §10: **this landing issues no gate verdict**.

**Hosts.** Python and `pytest` rows: win64 CPython 3.14.7
(`../.venv/Scripts/python.exe`, MSC v.1944 64-bit), run from
`/mnt/c/DEV/AcpGenerator/tests`. `git`, `sha256sum`, `wc -l` and `grep` rows:
WSL2 on the same worktree, `git` 2.53.0. A numeral below carries the command that
produced it; nothing is typed from memory.

## 1. The blob pin, before and after this write

| Point | `git rev-parse HEAD` | Authority lines | Authority sha256 |
| --- | --- | --- | --- |
| before this write (working tree clean for my files) | `b2bfd7f` | 2812 | `f129d102669fa5c1108d04a4931afb86a40b81d67d99d149f972773b55f1fd3d` |
| after this write (Lead's commit pending) | `b2bfd7f` (unchanged; no commit run) | 2907 | `7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94` |

Commands: `git rev-parse HEAD`; `sha256sum spec/acpgen_and_monitor.spec`;
`wc -l spec/acpgen_and_monitor.spec`; `git diff --numstat spec/` →
`99 4 spec/acpgen_and_monitor.spec`. The **before** sha256 is the release
authority's pinned blob (`f129d102`, 2812 lines), so the pin I started from is the
one the plan's §4.0 rule names. The blob moved by this write, therefore every
spec-quoting check and the gate verdict are valid only at the new pin and are
re-issued by the Lead before the next landing (`T6`).

Other files I changed carry their own sha256, measured with `sha256sum`:
`ec2864ce11e8cc76799f5e8500522819a63dc66e589df2cc9041b5351b9229b6`
`docs/design/interaction-guidelines.md`,
`b5923c1134d5af4971affbdebe9ad9f33d5618108f498a1736571dd346531892`
`tests/test_design_checklist.py`.

The authority's diff is **five** hunks and no sixth:
`@@ -1796` (Part B `Status` row), `@@ -2052` and `@@ -2063` (Part B §7, two
hunks because the `selection.yaml` example sits between them),
`@@ -2412` (Part B §15 item 2) and `@@ -2775` (the `S1` record).
`git diff -U0 -- spec/acpgen_and_monitor.spec | grep -c '^@@'` → 5, and **no hunk
touches `## 13. Increments`**, which is what `C2` requires of this landing.

## 2. The measured sources

### 2.1 The three status constants

Command, from `/mnt/c/DEV/AcpGenerator/tests`:

```text
../.venv/Scripts/python.exe -c "from acpgen import selection; print(selection.STATUS_NEW, selection.STATUS_MODELLED, selection.STATUS_CHANGED)"
```

Result: `new already-modelled changed` — `acpgen/selection.py:45-47`, the same
values `status_of()` returns (`STATUS_CHANGED if missing else STATUS_MODELLED`,
`acpgen/selection.py:210`). The authority said `already modeled`; the code says
`already-modelled`. The code is the measured source, so the norm now spells the
word with its hyphen and its doubled `l`.

### 2.2 The header tuple, and the header row as a literal

Command:

```text
../.venv/Scripts/python.exe -c "from acpgen import selection, presentation; print(selection.HEADERS, selection.WIDTHS); print(repr(presentation.table(selection.HEADERS, [], widths=selection.WIDTHS)[0]))"
```

Result: `('name', 'columns', 'rows', 'status')`, `(26, 7, 8, 17)`, and the
rendered header row

```text
name                        columns  rows      status
```

53 display columns, which is under the 80-column budget of §5.2 item 8 and is
byte-identical to the `HEADER` literal `tests/test_acpgen_selection.py` pins
(`pinned == header + "\n"` → `True`). §7 now carries that line inside a ```` ```text ````
block, and `§5.2 item 8` carries the width rule.

### 2.3 The snapshot-empty sentence

`acpgen/selection.py:55` — `EMPTY_LISTING = "No object to select."`; emitted by
`run_select` when `not rows` (`acpgen/selection.py:319-320`), then followed by the
summary line. Quoted from the file, not from a run, because the sentence is a
module constant and the run adds the summary line after it.

### 2.4 The existing non-TTY behaviour

Two lines today, and they are different refusals at different layers:

```text
../.venv/Scripts/python.exe -m pytest test_acpgen_selection.py -q
```

Result: `24 passed, 3 subtests passed` in 0.19 s, which includes
`test_without_a_terminal_one_error_line_and_zero_bytes_read`
(`Error: this command needs a terminal; run it without --interactive`,
exit 1, sentinel `reads == 0`) and
`test_the_interactive_menu_is_not_implemented_yet`
(`Error: the interactive selector is not implemented in this build`, exit 1,
`reads == 0`). The first is `presentation.require_tty`, which §5.2 item 16 governs;
the second is the placeholder `T6` removes. §7 therefore cross-references the
refusal and does **not** freeze the second line, which is not a norm: it is the
not-implemented state.

## 3. What §7 now states

One requirement item, `R-A-11`, one uppercase RFC 2119 keyword, one `*Check:*`.
Inside the block, in this order:

1. the two modes and the persisted key (`tables[].selected`), unchanged in meaning
   from the earlier text, with the `selection.yaml` example kept verbatim;
2. `R-A-11`, which binds the four literals below;
3. **the key map**, seven keys in six gestures:

| Key | Effect in the prompt |
| --- | --- |
| `text` | one printable character appends to the pattern line, which narrows the listing |
| `Backspace` | deletes the last character of the pattern line |
| `Up` | moves the row cursor one row up, without changing the selection |
| `Down` | moves the row cursor one row down, without changing the selection |
| `Tab` | selects, or deselects, the row under the cursor |
| `Enter` | writes `tables[].selected` and returns |
| `Esc` | returns without writing `acp_model.yaml` |

4. **the header row as a literal**, over the declared widths `26`, `7`, `8`, `17`;
5. **the status vocabulary** with the single spelling and the meaning of each
   word, transcribed from the constants of §2.1;
6. **two empty sentences** (§5 below);
7. **three cross-references** (§6 below).

Why these keys and not others: the prompt filters as characters arrive
(`docs/design/select-prompt.md` §2, band 1), so printable characters cannot also
toggle; selection therefore moves to `Tab`, and the remaining bindings are the
non-printable ones a console already delivers. `Ctrl+C` is deliberately **not** a
prompt binding — it is the interrupt of §5.2 item 15, and a prompt that claimed it
would state a second rule for one gesture. The map is closed: no alias, no second
binding family, so `T6` has nothing to invent and the design page has nothing to
guess.

## 4. The status words, measured as a set

Command, from `/mnt/c/DEV/AcpGenerator/tests`:

```text
../.venv/Scripts/python.exe -c "import re,pathlib,sys; sys.path.insert(0,'..'); from acpgen import selection; t=pathlib.Path('../spec/acpgen_and_monitor.spec').read_text(encoding='utf-8'); b=t[t.index('## 7. Table selection'):t.index('## 8. Configuration file')]; code={selection.STATUS_NEW,selection.STATUS_MODELLED,selection.STATUS_CHANGED}; spec=set(re.findall(r'`(new|already-modelled|changed|stale)`',b)); print(sorted(code), sorted(spec), spec==code)"
```

Result: `['already-modelled', 'changed', 'new'] ['already-modelled', 'changed', 'new'] True`.
With one planted extra word (`and \`stale\``) the same comparison returns
`['already-modelled', 'changed', 'new', 'stale']` and `False`. So the check is a
set equality with a control that reddens, not a substring count.

The wrong spelling is gone from the whole file:
`grep -c 'already modeled' spec/acpgen_and_monitor.spec` → `0`. §7 also does not
quote the old spelling as a withdrawn token, because `grep -c` would then be 1 and
the check would fail on its own evocation: the paragraph says "the hyphen and the
doubled `l` belong to the middle word" instead.

## 5. Two empty sentences, and why not one

| State | Sentence | Owner of the emission |
| --- | --- | --- |
| the snapshot lists nothing for the `--kind` filter | `No object to select.` | emitted today, `acpgen/selection.py` `EMPTY_LISTING` |
| a pattern matches no row of a non-empty listing | `No object matches this pattern.` | `T6` must add it; absent from `acpgen/selection.py` today (`grep -c 'No object matches this pattern.' acpgen/selection.py` → `0`) |

One sentence for both states is excluded in the norm text, with the reason: it
would silently regress the live one — a reader could not tell an empty schema from
an over-narrow filter, and the second state is the one the operator can act on by
deleting a character. `T6`'s acceptance in plan §4.5 asserts **both**, so a future
edit that collapses them reddens.

## 6. Cross-references, never restatements

| Rule | Where it is stated once | What §7 says |
| --- | --- | --- |
| a start without a terminal is refused | Part B §5.2 item 16 | it "is §5.2 item 16 … this block adds no second statement of it and no second shape for it" |
| an empty result prints an explicit sentence | Part B §5.2 item 12 | the two sentences of §5 are "the prompt's own instances of that rule" |
| no line exceeds 80 display columns | Part B §5.2 item 8 | the widths plus separators put the widest row at 64 display columns |

The `S1` preamble forbids two live statements of one rule, so none of the three is
re-worded in §7. The 64-column figure is derived, not asserted: 26 + 2 + 7 + 2 +
8 + 2 + 17.

## 7. Section 15 item 2, the Status row and `S1-21`

**§15 item 2** (`select` works with console only, file only, and combined) now
carries the `S1-14` shape beside `BLK-TTY-INTERACTIVE`:

- proof status: **Partial**, because file mode and the combined path are proven
  offline and the prompt's own text is now norm text, while its code path and the
  human-driven session are not;
- owner: `product_designer` — the role the recorded blocked register gives
  `BLK-TTY-INTERACTIVE` (`docs/plans/acpgen-rebuild-plan.md` §9 row);
- offline substitute accepted today: the file-mode, `--kind` and refusal blocks of
  `tests/test_acpgen_selection.py` (§2.4), plus what `T6` adds;
- reopen condition: one recorded human-driven session on a real terminal at 80,
  120 and 200 columns (`NT-TTY-SELECT`), on a host where `BLK-POSIX-FIXTURE` is
  closed — the trigger code that blocked item shares (plan §6).

**The Part B `Status` row** gains one clause naming `S1-21` and `R-A-11`, the four
things frozen, and the reason there is no version token. It names no new
capability: §16's increments and §13's register are untouched.

**`S1-21`** is item 21 of the `S1` record, after `S1-20` and before the "two
consequences" paragraph. It records: the landing and its four frozen literals; the
two empty sentences and why they are distinct; the three cross-references; the
`§15` item 2 annotation; **the answers it rests on**, which are **none** — no open
decision is reopened, and the item cites the architect's ruling (plan revision v7
§3 and §4.5) and the designer's inventory-before-the-prompt order (`T10a` at
`3d9d16f`); **what the landing freezes** — §7 is the norm, `T6` conforms, and the
design artifacts of `T10a`/`T10b` cite §7 by heading; and **no expiry**, because
the strings are measured against the code and the measurement is repeated, not
superseded, when `T6` implements the prompt.

`S1-21` carries no uppercase RFC 2119 keyword and no `*Check:*` marker on purpose:
the `S1` block declares exactly one requirement (`R-A-10`), and one keyword and one
check per amended block is `C3`'s parity rule, so an extra pair there would redden
the parity test. Global counts, measured:

```text
../.venv/Scripts/python.exe -c "import re,pathlib; t=pathlib.Path('../spec/acpgen_and_monitor.spec').read_text(encoding='utf-8'); print(len(re.findall(r'MUST NOT|SHALL NOT|SHOULD NOT|MUST|SHALL|SHOULD|MAY\b',t)), len(re.findall(r'^\*\*(R-A-\d\d) \(',t,re.M)))"
```

→ `11 11` (ten keywords and ten items before this landing, eleven and eleven
after). The eleven ids are `R-A-01` … `R-A-11`.

## 8. The checks, run

| Check | Command or measurement | Result |
| --- | --- | --- |
| the wrong spelling is gone | `grep -c 'already modeled' spec/acpgen_and_monitor.spec` | `0` |
| the status set equals the code's three constants | §4 above | `True`, and `False` with the planted extra word |
| the header row is a literal | §2.2 above | `'name                        columns  rows      status'`, 53 columns, equal to the `HEADER` pinned in `tests/test_acpgen_selection.py` |
| two distinct empty sentences | §5 above | snapshot-empty present, filter-empty present, distinct, filter-empty absent from the code |
| the block carries IDs, a keyword and a check | §3 above | `['R-A-11']`, `['SHALL']`, 1 `*Check:*` |
| no version token in the block | same measurement over the §7 slice | `[]` |
| §13 gained no row | `git diff -U0 -- spec/acpgen_and_monitor.spec \| grep '^@@'` | 5 hunks, none in `## 13` |
| `test_design_checklist.py` green, no skip | `../.venv/Scripts/python.exe -m pytest test_design_checklist.py -q` | `29 passed, 204 subtests passed`, and `grep -c skipTest tests/test_design_checklist.py` → `0` |
| `test_acpgen_selection.py` untouched and green | `../.venv/Scripts/python.exe -m pytest test_acpgen_selection.py -q` | `24 passed, 3 subtests passed` |
| `test_spec_truthup.py` | `../.venv/Scripts/python.exe -m pytest test_spec_truthup.py -q` | **`1 failed, 41 passed`** — see §9, blocking |

## 9. The key-map handover, and the one blocking handover

**The key map is now a real set equality.** `KeyMapEqualityTests` no longer
skips: it compares the keys §7 freezes with the keys the shortcut map binds on the
`select` prompt, in both directions, and it has three controls — an eighth key
planted in the authority, a key dropped from the guide, and a renamed §7 heading
that must raise rather than pass over nothing. The skip reason constant and the
`skipTest` call are removed from `tests/test_design_checklist.py`; the module
docstring states the handover and `grep -c skipTest` → `0`.

**What I had to change in `docs/design/interaction-guidelines.md`**, and nothing
else on that page:

1. the opening paragraph's "their keys are not written here" → the prompt's keys
   are quoted from the authority's §7, the two pages' bindings stay browser-side;
2. the six `select` prompt rows: the Key cell became the frozen literals
   (`text`, `Backspace` / `Up` / `Down` / `Tab` / `Enter` / `Esc`) and the Status
   cell became "frozen: section 7 `R-A-11`; `T6` implements it" instead of
   "pending `T1b-1a`". The Effect cells are unchanged: they already described the
   gestures, and the equality forces the key, not the wording;
3. the lead-in sentence "or is pending `T1b-1a`" → "or is frozen in the
   authority's section 7 and not yet implemented (`T6`)";
4. the first two reading rules, which asserted that the keys are not decided and
   that the equality cannot be evaluated yet;
5. the third reading rule's WCAG sentence, which claimed no binding is a single
   printable character: it now says the prompt's first row is text entry into a
   focused field and names the five remaining bindings, so the claim stays true;
6. §5's "Skipped, deliberately" bullet, now part of the "Checked by machine"
   bullet, and the "Not claimed" bullet, which no longer says the keys are
   undecided.

**Blocking, and outside my ownership.** `tests/test_spec_truthup.py` belongs to
`T1b-1`, and one of its tests pins the requirement IDs to exactly ten:

```text
test_the_requirement_ids_are_the_ten_this_landing_writes
  self.assertEqual(ids, [f"R-A-{number:02d}" for number in range(1, 11)])
```

`C3` requires §7's block to carry an ID, one keyword and one check, and the
document-wide parity test requires one keyword per item, so the landing adds
`R-A-11` and there is no way to be green without this module growing with it. The
minimal companion edit is **two lines** — `range(1, 11)` → `range(1, 12)`, and one
added tuple in `AMENDED_BLOCKS`:

```python
    ("## 7. Table selection (`select`)", 1),
    ("## v2.3.0 amendments (S1)", 1),
```

Proof that this is sufficient and that it also exercises §7 under `C3`: I ran the
module with exactly those two replacements applied in memory (no file written, no
git command) and all `42` tests passed, `0` failures, `0` skipped. Adding §7 to
`AMENDED_BLOCKS` is what makes the parity test check §7's one ID, one keyword and
one check — without it, `C3` for §7 would be asserted by nothing.

**Second handover, not blocking but real.** `docs/design/select-prompt.md` (a
`T10a` page I did not edit) still speaks of `T1b-1a` in the future tense and says
the prompt's empty sentence "is not frozen". After this landing those sentences are
false: §7 freezes the key map, and the filter-empty sentence. The page's own
`surface:` and `Derived from:` checks are unaffected (`test_design_checklist.py`
green), but the prose should be corrected by the page's owner (`T10b`'s as-built
record is the natural home, or a small `T10a`-owner touch-up). I did not touch it,
because the equality forced nothing there.

## 10. Honest limits

- **The real-terminal proof stays `BLK-TTY-INTERACTIVE` / `NT-TTY-SELECT`.** §15
  item 2 is annotated **Partial**, not proven: nothing in this landing runs the
  prompt, because the prompt does not exist. The evidence for the keys, the
  header row, the status words and the two empty sentences is normative text plus
  the measurements of §2, and the code-side proof is `T6`'s.
- **No gate verdict.** This session is the `documentalist` applying
  `spec_specialist` norm text, not a registered `spec_specialist` session, so the
  gate is **not** passed here. The blob moved (`f129d102` → `7176ab29`), so the
  Lead re-runs the gate and re-issues the verdict at the new pin before `T6`.
- **The ITSO verdict** on the security clause set is not re-issued by this note
  either. The write adds no security clause — §15 item 2 is an acceptance
  annotation naming `BLK-TTY-INTERACTIVE`, and §7 states no secret, no permission
  and no network rule — but the standing rule binds approval to a blob, and the
  blob moved.
- **What I did not run:** the full suite, and every module except
  `test_design_checklist.py`, `test_spec_truthup.py` and
  `test_acpgen_selection.py`. Other writers are live in this worktree
  (`orchestration/*.py`, `tests/test_acpgen_packaging.py`,
  `tests/test_static_scans.py` are modified and not mine), so a suite-wide verdict
  would not be mine to give.
- **The key map is a design choice.** `Up` / `Down` / `Tab` / `Enter` / `Esc` come
  from the design intent of `docs/design/select-prompt.md` (one focus loop, no
  nested mode, no pointer); a later reviewer may prefer different bindings. What
  the norm fixes is that the set is closed and that the code and the guide agree
  with it — not that no other set was thinkable.

## 11. What the Lead must know before committing

1. `tests/test_spec_truthup.py` must gain the two-line companion edit of §9 (or
   authorise me to make it): without it, `test_the_requirement_ids_are_the_ten_this_landing_writes`
   reddens and `C3` for §7 is unasserted.
2. This landing moves the authority's blob and its line count
   (`f129d102`/2812 → `7176ab29`/2907): re-pin, re-run the gate, re-issue the
   verdict before `T6`.
3. `docs/design/interaction-guidelines.md` is a `T10a` file and I changed six
   listed things in it (§9). The `T10a`/`T10b` owner should see that diff.
4. `docs/design/select-prompt.md` needs the follow-up of §9; leaving it is a false
   future tense, not a broken check.
5. `acpgen/selection.py:1` still cites the retired `spec/acpgen.spec` in its
   docstring. It is not my file and I did not edit it; it is `T6`'s, and the
   citation sweep of `T1b-1` covered the authority, not the code.
