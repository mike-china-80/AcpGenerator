# Plan-step contributions — the DEV-environment rule and the pass-5 closure row

The read-only consultations behind [plan revision v15](acpgen-v2.3.0-review-plan.md), collected as the rule lines the specification pass and the task notes must pin. Each seat ran in its own session at `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, was given its role id, the worktree and its exact `agents/<id>.md` path, and was told to read `AGENTS.md` first and to write nothing.

Base of measurement: `1aaa4e2` for the plan step's wave-1 seats, `6585a3c` for its wave 2, and **`5857b3a`** for every seat of the plan-review step. Authority `5364a72a…` / 3251 lines throughout; pinned `ef668c20…` / 3237 at `5ce5d71`.

**Identifier namespace (rewritten at this step).** Five seats had reused `AN-nn`, and twelve ids cited by the plan existed in no record. Every finding id is now namespaced by seat — `TL`, `AN`, `TS`, `IS`, `PD`, `AR`, `DV`, `DA`, `DC`, `SS` — numbered within its own seat, and the `Old` column maps the identifier the earlier record used. Every row carries an RFC 2119 keyword and one executable check, which is what `AC-30` asserts.

---

## 1. `team_lead` — approve-with-changes

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `TL-01` | `AN-1`…`AN-6` (claim) | The plan had no `spec_specialist` **plan** consultation, and a gate refusal on the spec text cannot stand in for one | The Project Lead **SHALL** hold a plan consultation from each of the eight roles `AGENTS.md` "Planning" names before returning a plan | `grep -c '^## [0-9]*\. `agents/…'` on this record → 10 seat sections, `spec_specialist` among them |
| `TL-02` | — | The plan recorded the ITSO's verdict as approve-with-changes while its contribution is `WITHHELD` at the new blob | A `WITHHELD` or `BLOCKED` ITSO verdict **MUST NOT** be recorded as an approval, and **SHALL** block delivery until re-issued | plan §7 ITSO row carries the token `WITHHELD`; `grep -c 'WITHHELD'` on the plan → ≥ 1 |
| `TL-03` | — | The header declared one operator act while §8 listed five; `A3` and `A5` are decided by rules 1 and 6 | An operator act **SHALL** be classified once, as `auto (rule n)` or as an explicit, documented, time-bound acceptance | §8 bullet count = the header's declared count; `A3`/`A5` appear only as `D-50`/`D-64` |
| `TL-04` | `AN-4` | The procedure's "before the next landing" was quoted to justify `L0`-first and contradicted by `L3` | No commit that writes under `spec/` **SHALL** be created while no verdict exists at the blob the previous write produced; a re-pin and a verdict commit **MAY** intervene and neither writes under `spec/` | `git diff --name-only <write>..<verdict> -- spec/` → 0 and `git rev-list --count <write>..<verdict>` ≥ 2 |
| `TL-05` | `AN-4` (second half) | The operator's only act had no landing: §2 forbade a second `spec/` write and `AC-21` forbade rewriting the six fields | The re-issuance **MUST** be a landing with an owner, a dependency on the operator's approval and a decline branch | the `L7` row of the plan's §3 carries owner, dependency and `AC-21` |
| `TL-06` | `AN-7` | `BLOCKED` had no disposition, and `L4` named four of `agents/itso.md` §1's six sources | A verdict whose source is unreachable **SHALL** be `BLOCKED`, halt the pass, name the source and leave no document claiming a security review | `L4`'s record names six sources with UTC stamps; the token is one of `GRANTED`/`WITHHELD`/`BLOCKED` |
| `TL-07` | `TL-G6` | Ids were reused across five seats, twelve cited ids existed nowhere, and three of sixty-one rows carried a check | Every finding **SHALL** carry a seat-unique id, an RFC 2119 keyword and one executable check | `AC-30` → every cited id exists once; no row without a keyword or a check |
| `TL-08` | — | Two blocking residues (`BLK-RAW-UNMASKED` at rest, the GUI pane) had no carrier in rule 8's declared form | A bypass or a residue **MUST** carry an owner, a reopen condition and a bound in the closure note's per-landing table | the closure note's `Reservation` cell for `L1` and `L6` is non-empty |
| `TL-09` | `AN-3` | `AC-17` graded "four consignable grades and four exclusions" where the clause names five of each | The severity scope **SHALL** restate `agents/itso.md` §3's grades and §5's four non-blocking classes, and **MUST NOT** consign a finding the profile blocks | §6.1's two lists diffed against §3/§5 → no addition; `AC-17` counts 5 and 5 |

## 2. `analyst` — approve-with-changes

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `AN-01` | `AN-1` | The DEV clause refutes its own acceptance check (`grep -c` → 2) | A consigned recommendation **SHALL** be recorded as exactly one row of the register, naming its wording, its owner and its acceptance check, and **MUST NOT** occupy an increment row | `grep -c '^\*\*DEV environment' spec/…` → 1; `grep -c '^## '` → 45 at `L2` |
| `AN-02` | `AN-2` | The clause named a carrier that can hold no row (Part A §13 is `v1.x`-keyed; Part B §16 has no status column) | The register **SHALL** exist as exactly one unnumbered level-2 section with a declared header row and `DEV-nn` identifiers | one heading; the nine-cell header; `grep -c '^| DEV-'` → 0 at `L2` |
| `AN-03` | `AN-3` | Consignment had no discriminator against a fixed item and no `Raised at` anchor | A row **SHALL** quote the raiser's wording and finding id, name one owner from the ten role ids, one executable check, the part, and the verdict that raised it with its blob and commit; `Disposition` **SHALL** be drawn from `consigned` / `resolved <commit>` / `risk-accepted <SE-id>` | the register's header row and one planted row: a row missing `Raised at` reddens |
| `AN-04` | `AN-5` | The clause must be locatable and weight-neutral | The clause **SHALL** be located by one anchored line and **MUST NOT** introduce a requirement item, a check marker or a keyword | `grep -c '^\*\*R-A-'` → 14; `KEYWORD_RE` count → 14; `grep -c '^\*Check:\*'` → 14 |
| `AN-05` | `AN-7` | The verdict binds the final blob, but rows are written before it | After the verdict at a blob, no `spec/` byte **SHALL** be written before delivery, and a recommendation the ITSO issues non-blocking **MUST** be a register row before that verdict is signed | `git log <verdict>..<L6> -- spec/` → empty |
| `AN-06` | `AN-8` | Live record sentences about the verdict were unanchored | A sentence reporting a verdict **SHALL** name the verdict, its blob, its commit and its date, and a numeral **SHALL** name its commit | every `owed`/`GRANTED` sentence matches `(blob <sha>/<lines>)` and a commit |
| `AN-07` | `AN-9` | The per-landing record covered nine of twenty-three commits | Every commit between the last graded base and the record's commit **SHALL** appear with its kind, paths and reservation, or be a declared exception with its reason | `comm -3` of the two sorted lists prints nothing at `L6` |
| `AN-08` | `AN-10` | The blanket ban on editing §11.2 forbade the state token `R-A-14` requires | The ban **SHALL** forbid repair of §11.2 while permitting exactly one edit: the `SE-2` state token in the three carriers, with the six field rows byte-identical | `git diff <L2>^..<L2> -- spec/` inside §11.2 → 2 lines; `grep -c 'Residual scope\|Reopen trigger\|Expiry (UTC)'` → 0 |
| `AN-09` | — | Seven landings, each with owner, dependency and acceptance, but no landing stated a user outcome | Every in-scope landing **SHALL** name its user-visible outcome, its preview artifact, its test steps and its expected result | plan §3 → 8 `**Outcome.**` markers, none empty |
| `AN-10` | — | `D-61` and `AC-21` cannot both hold: the token occurs once per carrier inside the *Reopen trigger* row, so "count rises by 1" needs an edit `AC-14` forbade | The `SE-2` row **SHALL** read `EXPIRED — re-decision required` once its earlier event fired, and `R-A-14`'s check **SHALL** branch on the state | authority token count 2 (rule + state); the three carriers agree at `L6` |
| `AN-11` | — | The operator's act is unexecutable without a second `spec/` write, which §2 forbade | The plan **MUST** carry the re-issuance as a landing with an owner, a dependency and a decline branch | the `L7` row exists and `AC-21` covers both branches |
| `AN-12` | — | §8 stated only operator acts; the scope table and the seven landings were attributed to this seat but are the plan's | The plan **SHALL** state the user outcome of each landing and **MUST NOT** attribute its own structure to a seat | §7's analyst row cites only `AN-nn` findings, no scope table |

## 3. `tester` — reject as written, on text only

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `TS-01` | `AN-4` | Three suite states exclude each other: `L0` `OK`, `L1` `FAILED (failures=1, the pin)`, `L3` "first green"; measured, `L0` re-pins to the on-disk blob and edits no test, so `L1` inherits a green pin | Each landing **SHALL** declare exactly one suite expectation, and a landing that writes no `spec/` byte after a passing re-pin **MUST NOT** declare a pin failure | full suite at each landing equals that landing's recorded state (`AC-29`) |
| `TS-02` | — | The case ledger does not close: 57 → 60 and 44 → 46 consume the three delta cases, leaving the two checkpoint cases uncounted | The sum of new case ids per class **SHALL** equal the module's measured delta | `-m unittest <Class>` at `L1` → the class's recorded `Ran N` |
| `TS-03` | `AN-3` | The acceptance table declared a `Base` column it did not have, mixed base with post-landing values (`14/14/15/11` vs `14/14/14/11`; `44` vs `45`), and several rows had no file operand | Every acceptance row **SHALL** name the commit at which its value is measured and carry a command with its operand | `AC-11`, `AC-16`, `AC-21`: each expected value carries `(L2)` or `(base)` |
| `TS-04` | `AN-4` | The plan typed 22 commits where `3fcf7ef..5857b3a` is 23, and its own commits move the count | A commit count **MUST** be measured at a named commit and expressed as set equality, never typed against `HEAD` | `comm -3` prints nothing at `L6`; `git rev-list --count 3fcf7ef..<L6>` equals the rows |
| `TS-05` | — | `AC-05` and `AC-25` are not executable as written: the red cases are authored in the fixing landing | A red-then-green claim **SHALL** name its mechanism (a scratch export of a named revision) and record the failing tail | `AC-05` records the `NameError` tail from a scratch copy of `1aaa4e2` |
| `TS-06` | `AN-1`/`AN-2` | No test reaches the `--follow` delta: both helpers raise `KeyboardInterrupt` on the first `sleep` | The delta **SHALL** be driven by at least one case per rendering module, appending inside the harness's `sleep` hook | `FollowDeltaTest` → `Ran 3`; a delta path reached on tick 1 |

## 4. `itso` — approve-with-changes, verdict `WITHHELD` at the new blob

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `IS-01` | `AN-1` | The void trigger is misstated: the grant at `ef668c20` is void at `5364a72a`, and the front matter is part of the clause set | A verdict **SHALL** name the blob it reviews and **MUST NOT** carry weight for a later blob; the front matter is part of the security clause set | the verdict names blob + commit; `FRONT_MATTER_FIELDS` reddens on a moved clause |
| `IS-02` | `AN-2` | `L1` cannot land on a green tree, and the verdict is issued after the write and its re-pin | The re-pin **SHALL** be the first landing after the write, and the verdict **SHALL** be issued at the commit carrying write + re-pin | `git rev-list --count <write>..<verdict>` ≥ 2, `git diff <write>..<verdict> -- spec/` → 0 |
| `IS-03` | `AN-3` | Every register row needs a reopen condition and a bound, not only a disposition | A row **SHALL** name a reopen condition and a bound, and a row not re-read at its bound **SHALL** read `EXPIRED — re-decision required` | the register's header carries both cells; a planted row without a bound reddens |
| `IS-04` | `AN-4` | `BLK-RAW-UNMASKED` is Medium, blocking and not consignable; the mask must precede the label and the clip on every surface, `--raw` included | A stored non-JSON line **SHALL** be masked by the same filter before it is labelled `RAW` and before `clip()` | `AC-08`: no `(sk-\|ghp_\|github_pat_)[A-Za-z0-9_-]{1,7}` at pads 180-199; `AC-09` on four surfaces |
| `IS-05` | `AN-5` | `SE-2`'s acceptance ends at this write, and its carriers must agree at one blob | A re-issued acceptance **SHALL** carry the same six fields and a new blob; a carrier presenting an acceptance whose earlier event fired **SHALL** read `EXPIRED — re-decision required` | `AC-20` and `AC-21` at `L6` and at `L7` |
| `IS-06` | `AN-6` | An unreachable advisory source yields `BLOCKED`, not a noted gap | A verdict with an unreachable source **SHALL** be `BLOCKED` and **MUST NOT** be recorded as withheld with a note | `AC-22`: the token set and the six sources with stamps |
| `IS-07` | `AN-7` | The review's `C-1` "un-masked disclosure" sentence is refuted by two gates and must be superseded, not inherited | A refuted sentence **SHALL** be banner-marked `SUPERSEDED at <commit> (blob <sha>/<lines>)` by a named landing | the paragraph carries the banner; `L5`'s file list names the review note |

## 5. `product_designer` — approve-with-changes, impact present

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `PD-01` | `AN-1` | The `--follow` delta is a user-visible failure and needs a norm, not only a check: the traceback reaches the terminal | A delta failure **SHALL** print one `Error: ` line on stderr and exit 1, and **MUST NOT** print a traceback; every delta line **SHALL** render through one renderer at the declared width | `AC-05`, `AC-06`: `Error: ` present, `Traceback` absent, one line per record |
| `PD-02` | `AN-1` (second half) | The plan promised four text blocks and reproduced three; `§3.3` cited a `§6.4` that did not exist | Every text the plan adds **SHALL** be quoted in the plan itself, by block | `grep -cE '^### 6\.[1-5] '` on the plan → 5 |
| `PD-03` | — | ASCII-only is stated nowhere, though the new `--raw` branch can print a stored line | Every masked surface **SHALL** emit plain ASCII with no ESC byte | a case asserting `text.isascii()` on the four captures |
| `PD-04` | — | The 80-column soft budget is unstated for the delta | Each delta line **SHALL** equal `fit(line, 80)` except a line carrying a preserved token | per-line `fit` equality case; no line over 80 without a preserved token |
| `PD-05` | `AN-2` | `R-A-02`'s **sentence** claims the pane renders what both GUI paths drop; the check was scoped and the sentence was not | `R-A-02` **SHALL** name the four surfaces that carry the line and **MUST NOT** present the pane as rendering it while the debt is open | `AC-09`'s pane assertion; no `RAW`-parity sentence in any artifact |
| `PD-06` | `AN-3` | The design page and the release document certify a parity the tree lacks (`releases:80`, `:377`; `design/review.md:26`, `:49`) | No artifact **SHALL** certify a parity the tree lacks; a parity sentence **SHALL** name its surfaces and be dated | `L5`/`L6` sweep: zero live parity sentences outside dated records |
| `PD-07` | `AN-3` (demo) | `demo.py` sets `pane = transcripts.render(RECORDS)` — a duplicate of `transcript` — and asserts `transcript == follow == journal == pane` | Each surface **SHALL** be compared to its own declared source, never to another surface's capture or to itself | `AC-31`: demo exit 0; `grep -c 'pane = transcripts.render(RECORDS'` → 0 |
| `PD-08` | — | `test_design_checklist` asserts a `Derived from:` locator only; no case asserts an entry point or a parity sentence | The design checklist **SHALL** assert each surface's declared entry point | `test_design_checklist` → 32 at `L6`; a planted entry point reddens |

## 6. `architect` — approve-with-changes, sequencing rejected as written

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `AR-01` | `AR-1` | The plan's base and `A1` have no object in the tree | The base **SHALL** be re-measured at the real commit, `A1` **SHALL** be withdrawn, and the pass **SHALL** record three blobs with the middle one labelled *never gated* | plan §1.1's three-blob table names `ef668c20`, `5364a72a` and the `L2` blob |
| `AR-02` | `AR-2` | The carrier cannot hold what three seats require, and its id duplicates its own part | The carrier **SHALL** be one unnumbered level-2 section, placed between the `S1` record and `## Part C`, with the nine declared cells and `Disposition` last | `AC-12`; the register's header row is byte-identical to §6.2's |
| `AR-03` | `AR-3` | Three identifier collisions: register rows, designer artifacts and landing ids | One namespace per meaning: `DEV-nn` rows, `DES-nn` artifacts, seat-prefixed finding ids, and **no** landing id inside the authority | `grep -rn 'DEV-[AB]-'` → 0; `grep -c '^| v1\.'` → 11 |
| `AR-04` | `AR-4` | The write would leave the authority's letter contradicting the code | `R-A-01`(d) **SHALL** state that masking precedes clipping, and `R-A-03` **SHALL** name `--follow` and `--raw` and state that a stored non-JSON line is one string value | `AC-08`, `AC-09`; the three norm sentences of §6.4 |
| `AR-05` | `AR-5` | The DEV rule is self-cancelling under the blob-pin rule: a row-only write voids the verdict that records it | The register **SHALL** be append-only: a row rides the next write any other reason requires, and a correction **SHALL** be a new row | §6.2's text; `AC-12` (no data row at `L2`) |
| `AR-06` | `AR-6` | The write fires `SE-2`'s expiry and the plan recorded it nowhere | `S1-24` **SHALL** carry the expiry sentence, **MUST NOT** rewrite the six fields, and **MUST** carry `SE-1` unchanged | `AC-14`, `AC-21` |
| `AR-07` | `AR-7` | The `Status` row claims "both namespaces" while the file carries three | The row **SHALL** name each identifier namespace the file carries, and the case **SHALL** be renamed to include `DEV-nn` | the row names `v1.x`, `S1-nn`, `DEV-nn`; a planted fourth namespace reddens |
| `AR-08` | `AR-8` | "`test_spec_truthup` green" is not an acceptance criterion, because it is green now | Each change of the write **SHALL** carry a planted control that reddens on a copy of the text | `AC-15`'s five controls, each red on its named case |
| `AR-09` | — | The front-matter block must assert the `Environment` cell and the clause lead-ins, and `Version`/`Date` must not be declared | `FRONT_MATTER_FIELDS` **SHALL** declare the `Environment` cell and the column-0 clause lead-ins by `Counter` equality, and **MUST NOT** declare `Version` or `Date` | a planted `PROD` reddens; a planted `Version` bump reddens only the sha256 |
| `AR-10` | `AR-12` (renumbered) | The register has no section number, so a tenth numbered locator would red two pin cases | The register heading **SHALL** be asserted by its own unnumbered constant, leaving `DECLARED_HEADINGS` at nine | `grep -c '^    (DOCUMENT_'` → 9; a planted heading deletion reddens `DECLARED_UNNUMBERED` |
| `AR-11` | — | The procedure's sentence is mis-quoted by the plan and self-refuting as used | The sequencing rule of plan §3 **SHALL** be the plan's own statement, and `L0`-first **SHALL** be justified by attributability rather than by that sentence | plan §3 carries the rule; `AC-03` measures the green pin |
| `AR-12` | `AR-12` | The `SE-2` re-issuance needs a landing of its own once the act arrives after `L2` | `L7` **SHALL** carry its own re-pin and verdict at the new blob, or be folded into `L2` if the act precedes it | `AC-21`; the `L7` row of plan §3 |
| `AR-13` | — | Dissent: `§11.2` should stay byte-identical and the state should be recorded in the `L4` verdict only | Recorded as the dissent, resolved by rule 4: the specification is the truth, so the row **SHALL** read the state `R-A-14` names | `AC-14` measures two lines; plan §6.5 records the dissent |
| `AR-14` | — | A front-matter phrase the defective text already carries makes the gate green on the defect | The required body phrase **SHALL** be one the withdrawn wording lacks, and the plant **SHALL** be the withdrawn phrase | the withdrawn `non-blocking by definition` reddens the front-matter case |
| `AR-15` | — | `D-60` and §6.2's "written by the landing that records the verdict" reopen the loop `AR-05` closes | The verdict **SHALL** fix the row's text outside `spec/`, the next other-reason write **SHALL** transcribe it verbatim, and the verdict at that blob **SHALL** endorse or refuse it | §6.2's text carries the three sentences in that order |
| `AR-N1` | `AR-N1` | The GUI pane drops a stored non-JSON line on both paths; no sentence may claim five-surface parity | A parity claim **SHALL** name its surfaces, and the pane's residue **SHALL** be a named debt with an owner and a reopen condition | plan §9's debt row; `AC-09`'s pane assertion |

## 7. `developer` — approve-with-changes, `L1` incomplete as written

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `DV-01` | `DV-1` | The `L1` edit names `render_text_lines` in the body and never adds it to the import block, so the repair would not compile | The `L1` diff **SHALL** declare every name its repaired body uses in `views.py`'s import block | `git diff <L1>^..<L1> -- orchestration/views.py` shows `render_text_lines` in the import block; the module imports |
| `DV-02` | `DV-2` | The clip-then-mask leak is a 1–7 character class at pads 180-199, not "five characters" | The mask **SHALL** precede `clip()` on every `RAW` path | `AC-08`: no prefix-plus-1-to-7-characters at pads 180-199 |
| `DV-03` | `DV-3` | `--raw`'s byte-identity promise is falsified for a stored non-JSON line, and the existing identity case cannot see it | The promise **SHALL** be narrowed to records and stated for a stored non-JSON line, with a two-line artifact asserting both halves | a two-line artifact: the record half byte-identical, the non-JSON half masked |
| `DV-04` | `DV-4` | The mixed delta blob rests on an unstated invariant: a masked non-JSON line must not become JSON | The reader **SHALL** state the invariant in its docstring and **SHOULD NOT** re-derive a line's kind from masked text | a planted mask replacement that would break it still renders `RAW` |
| `DV-05` | `DV-5` | `read_transcript_from` re-resolves `backing_file()` inside the callee, so the loop cannot hold the identity its offset came from; and the seed at `:228` follows the window read at `:217` | The reader **SHALL** return the backing path, and the loop **SHALL** hold `(st_dev, st_ino)` and seed the offset from the resolution that produced the window | `FollowIdentityTest`: rotation mid-follow and append-between-window-and-seed each render once |
| `DV-06` | `DV-6` | The case ledger does not close and `L1`'s acceptance contradicts `L0`'s green pin | Each landing's count **SHALL** be the sum of its named cases at its commit, and its suite state **SHALL** be the state its own write produces | `AC-29`; the module's `Ran N` equals its recorded value |
| `DV-07` | — | The caller seams: which seam needs an edit and which must not be touched | `monitor.py` **SHALL** keep the default, `external.py`/`mcp.py`/`__main__.py` **MUST NOT** be edited, and `views.transcript_text`'s raw branch **SHALL** mask its non-JSON branch unlabelled | `AC-27`'s collateral list is empty; `AC-09`'s `--raw` half |

## 8. `dba_dwh_specialist` — approve-with-changes, no impact in its dimension

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `DA-01` | `DA-1` | The demo's fourth term is a literal duplicate of the first (`pane = transcripts.render(RECORDS)`), and `12`/`13`/`14` are byte-identical today, so the comparison has no discriminating power | Each surface **SHALL** be compared to its own declared entry point, and only `expected/13` **MAY** move | `git grep -c 'pane = transcripts.render(RECORDS'` → 0; `AC-31`'s diff ⊆ {`13`} |
| `DA-02` | `DA-2` | `L1` rewrites the one loop that carries a size-only checkpoint, and a `.gz` size can become an uncompressed offset | The delta checkpoint **SHALL** be bound to the file it indexes, and a `.gz` size **MUST NOT** be used as an uncompressed offset | `AC-10`: rotation renders the next live record exactly once |
| `DA-03` | `DA-3` | The mask is a surface control; the stored transcript is unchanged and no backfill is authorised | `L1` **MUST NOT** rewrite a `.jsonl` or a `.gz`, and **SHALL** close the finding only at the surfaces it names | `git diff <L1>^..<L1> -- orchestration/transcripts.py` touches no reader that writes; `AC-09` |
| `DA-04` | `DA-4` | The seed race: the window at `:217` and the offset at `:228` are two moments, and `transcripts.py:627` re-resolves the file | The loop **SHALL** hold `(st_dev, st_ino)` across the poll and **SHALL** seed from the resolution that produced the window | a record appended between the two moments renders exactly once |
| `DA-05` | `DA-5` | The new carrier needs a locator, or it repeats `BLK-PIN-PREAMBLE` | The register heading **SHALL** be asserted at `L3` by an unnumbered locator constant | `AC-19`'s planted deletion reddens |
| `DA-06` | — | The at-rest residue needs a reservation in rule 8's declared carrier | A reservation **MUST** carry an owner, a reopen condition and a bound in the closure note's per-landing `Reservation` cell | the `L1` and `L6` cells are non-empty |
| `DA-07` | `DA-7` | `DB-` means three different things in this repository | A correction **SHALL** name the register it corrects, and a new gap id **SHALL** use a distinct prefix | plan §5's `DC-06` row names its register; no new `DB-nn` is minted |

## 9. `documentalist` — approve-with-changes

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `DC-01` | `DC-1` | The base and `A1` are refuted by the tree | The base **SHALL** be re-measured and the re-pin record **SHALL** cover three blobs, the middle one labelled *never gated* | plan §1.1; `AC-01` |
| `DC-02` | `DC-3` | `R-3`'s premise is refuted: the module declares nine locators, and the sites disagree with it for different reasons | The paragraph **SHALL** be rewritten site by site and **MUST NOT** be dropped | `grep -c '^    (DOCUMENT_'` → 9; each of the four sites graded in plan §3.6 |
| `DC-03` | `DC-2` | `R-2`'s second half would introduce a false claim (`closure:959-962` is true and pass-scoped) | `R-2` **SHALL** be narrowed to `closure:832`, and the pass-scoped sentence **SHALL** stay byte-unchanged | `grep -c 'open until' docs/tasks/acpgen-v2.3.0-closure.md` → 0; `:959-962` unchanged in the diff |
| `DC-04` | `DC-4` | `R-1`'s blanket remedy would falsify dated records | The sweep **SHALL** use three classes — live currency claim, dated record, standing disclaimer — with one template each | every surviving `owed` line carries a commit or a blob (`AC-23`) |
| `DC-05` | `DC-5` | The release document is refuted at the base and no `R-` item named it; the same quote is reported at two lengths | `R-8` **SHALL** scope the three sentences and **SHALL** keep the `a0a9c41` measurement verbatim; `R-9` **SHALL** state one measured quote length | `AC-26`; the blockquote measures 492 characters |
| `DC-06` | `DC-7` | `DOC-2`'s "never `DB-10`" would strip legitimate citations, and its `CHANGELOG` site is wrong | Each correction **SHALL** be identified by file, line and commit, and the count **SHALL** equal the measured site set | the corrected site set equals the `grep -rn 'DB-10'` set at its commit |
| `DC-07` | `DC-8` | `DOC-3`'s restatement would make the check unfalsifiable | The row **SHALL** carry both forms: pinned at `9fdc424`, measured at the landing commit | the row names both commits and the delta |
| `DC-08` | `DC-9` | Thirteen commits are ungraded at `6585a3c` (fourteen at `5857b3a`), and the promise is not a control | The record **SHALL** grade every commit in the range or declare it, and the check **SHALL** be `comm -3` printing nothing | `AC-24` at `L6` |
| `DC-09` | `DC-10` | Three files carried two writers, and `L2` contradicted its own acceptance | One author per file, one committer per landing, and a file edited at two landings **SHALL** name its author at each | plan §3's file list; `AC-28` |
| `DC-10` | `DC-11` | The register's release-document content was in the wrong section and duplicated a carrier | The release document **SHALL** carry a pointer, its empty state and its disposition rule, and **MUST NOT** carry a register row | `AC-20`; no `| DEV-` row outside the authority |
| `DC-11` | `DC-12` | The `CHANGELOG` entries are mis-categorised and one is missing; the file has 17 `###` headings under five names | Each entry **SHALL** name the heading it appends to by line at the base, and the heading count **SHALL** stay 17 | the three bullets land in `:269`, `:402`, `:119`; `grep -c '^### ' CHANGELOG.md` → 17 |
| `DC-12` | `DC-14` | The pass has no task note and the re-pin record has no named carrier | The pass **SHALL** carry `docs/tasks/acpgen-v2.3.0-dev-consignment.md`, sole author `documentalist`, with its decision and reservation registers | the file exists at `L0` and is extended at `L3` and `L5` |
| `DC-13` | `DC-13` | The numeral rule is unguarded | A test count **SHALL** take one of three legal forms and **MUST NOT** appear bare | `AC-25`'s four cases red on a scratch copy of `5857b3a` |

## 10. `spec_specialist` — not approved as the spec-write author

| Id | Old | Finding | Rule line | Check |
| --- | --- | --- | --- | --- |
| `SS-01` | `SS-A1` | `§6.4`–`§6.6` were cited and absent, so the write's mask norms, `S1-24` and the `Status`/`R-A-05` discriminator had no text | Every text the write adds **SHALL** be quoted in the plan, by block | `grep -cE '^### 6\.[1-5] '` on the plan → 5 |
| `SS-02` | `SS-A2` | The consignment obligation has no keyworded bearer unless `R-A-10`'s one `SHALL` is widened | The obligation **SHALL** ride `R-A-10`'s existing sentence, naming the `DEV-nn` row, with **no** second keyword | `KEYWORD_RE` count → 14; `R-A-10`'s sentence contains `DEV-nn` |
| `SS-03` | `SS-A3` | The clause misquotes its authority: it excludes "a medium finding" flat, and the four non-blocking classes come from §5, not §3 | The carve-out **SHALL** restate §3's grade set and §5's four classes verbatim | §6.1's lists diffed against `agents/itso.md` §3/§5 → no addition |
| `SS-04` | `SS-A4` | The clause is part-relative and self-contradictory: "§13" names *Connections and secrets* in Part B, and "the register of the part" contradicts one shared section | The clause **SHALL** qualify its section by part and **SHALL** name one carrier by its `Part` cell | `grep -c 'in the increment register of the part it concerns' spec/…` → 0 after `L2` |
| `SS-05` | `SS-A5` | The heading count and the locator set cannot move both ways: `44 → 45` level-2 headings, but a tenth numbered locator reddens two pin cases | The write **SHALL** choose: one unnumbered section, asserted by its own constant, with `DECLARED_HEADINGS` at nine | `grep -c '^## ' spec/…` → 45; `grep -c '^    (DOCUMENT_'` → 9 |
| `SS-06` | `SS-A6` | `grep -o 'SHALL'` cannot see `MUST`/`SHOULD`/`MAY` | The keyword probe **SHALL** be the module's `KEYWORD_RE` | `AC-11`'s second value measured by `KEYWORD_RE` → 14 |
| `SS-07` | `SS-A7` | `AC-15`'s controls 2-4 are unfalsifiable: the marker counter counts only per amended block, so a planted 16th `*Check:*` in the register leaves the module green | Each change **SHALL** redden a named case, and the write **SHALL** add the document-wide marker-versus-item case | a planted 16th marker reddens the new case |
| `SS-08` | `SS-A8` | `test_spec_truthup` must change beyond the S1 range: `:482`'s expected range, `:484`'s plant (which now duplicates `S1-24`) and `AMENDED_BLOCKS` | The truthup cases **SHALL** be updated in the same landing as the write, with `S1-24` in the range and the register in the amended-block set | `-m unittest test_spec_truthup` → `OK` at `L2` with the range at `1..24` |
| `SS-09` | `SS-A9` | The `Status` row's "made false" claim was overstated: it is true at `L2` with zero data rows | The correction **SHALL** cite the sentence it falsifies | the row's rewritten sentence names the three namespaces |

---

## 11. What every seat agreed on

1. The pass-5 blocking set is not reclassified by the DEV clause, and `C-1` is not consignable.
2. The carrier must be a new section, the obligation must ride an existing requirement item's one keyword, and the file must come back to 14 ids / 14 keywords / 14 check markers.
3. The verdict at `ef668c20`/3237 is void for every later blob; the shipped verdict is the one issued at the post-re-pin blob.
4. `SE-2`'s earlier event fires on this write; its state belongs in the row; `SE-1` is carried unchanged; `§11.2` is otherwise untouched.
5. `BLK-RAW-UNMASKED` is fixed, not consigned, and the mask precedes the clip on every surface.
6. The tree is red at the base, `A1` is void, and only a re-pin makes the red attributable again — and after that re-pin the pin is **green** until the spec write, which is why `L1` cannot declare a pin failure.
7. No test count, no "all green", and no POSIX, Tk, MCP, Oracle, ODT, browser or WCAG claim may be made on this host.

## 12. What no seat could measure

NVD/GHSA/OSV/KEV/EPSS/vendor consultation (no network in the consulting sessions); POSIX `0700`/`0600` on the acceptance host (umask reads `0o0`); Tk rendering and the live pane; a real ACP backend or MCP stdio session; Oracle, ODT and browser behaviour; and every post-landing acceptance value, the `L2`/`L3`/`L7` artifacts and the new test counts, because none of them exists yet. The measured values in this record are the ones the plan's §1 states, each at the commit named beside it.
