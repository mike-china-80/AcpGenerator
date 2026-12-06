# Plan-step contributions — the DEV-environment rule and the pass-5 closure row

The nine read-only consultations of the plan step for
[plan revision v14](acpgen-v2.3.0-review-plan.md), collected as the rule lines the
specification pass and the task notes must pin. Each seat ran in its own session
at `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, was given its role id,
the worktree and its exact `agents/<id>.md` path, and was told to read
`AGENTS.md` first and to write nothing. Wave 1: `team_lead`, `analyst`, `tester`,
`itso`, `product_designer`. Wave 2, focused by wave 1: `architect`, `developer`,
`dba_dwh_specialist`, `documentalist`.

Base of measurement: `1aaa4e2` for the wave-1 seats and `6585a3c` for wave 2,
because the branch moved twice during the step. Authority `5364a72a…` / 3251
lines throughout. Every finding id below is the seat's own, quoted with the
sentence it refutes and the check that must redden.

---

## 1. `team_lead` — approve-with-changes

| Id | Finding | Rule line |
| --- | --- | --- |
| `AN-1` | The DEV clause refutes its own acceptance check (`grep -c` → 2). | A consigned recommendation SHALL be recorded as exactly one row of the post-implementation register of the part it concerns, naming its wording, its owner and its acceptance check, and SHALL occupy no increment row. Check: `grep -c '^\*\*DEV environment'` → 1; `grep -c '^\*Check:\*'` → 14; `grep -c '^\| v1\.'` → 11. |
| `AN-2` | The clause names a carrier that can hold no row. | The register SHALL exist as exactly one unnumbered level-2 section with a declared header row and `DEV-nn` identifiers. Check: one heading; the header row; zero data rows. |
| `AN-3` | As written the clause creates the state `agents/itso.md` §3 forbids. | The ITSO may consign only an informational, observation or warning finding, or low severity with an evidence-backed plan; critical, high, medium without proven non-exploitability, a KEV entry and an unrecorded severity still block. |
| `AN-4` | The write landed with no re-pin record and no verdict at the new blob. | A landing that writes under `spec/` SHALL carry that write's re-pin record in the same landing, and the next landing SHALL NOT begin before the verdict is re-issued at the new blob. `L1` declares exactly one inherited failure and does not edit the constants to remove it. |
| `AN-5` | `1aaa4e2` falsified two review sentences no owner holds. | A review record SHALL state the blob at which its "no spec write" and "no fresh verdict" sentences hold; a sentence whose premise the tree no longer satisfies is banner-marked `SUPERSEDED at <commit> (blob <sha>/<lines>)`. |
| `AN-6` | The front matter sits outside every gate control. | The pin SHALL assert the front matter as a declared block carrying the `Environment` cell and the clause titles, so a clause added, removed or weakened reddens at block granularity while a `Version` change does not. |

Also: the pass-5 set is **not** reclassified by the DEV rule (`C-1` is a `SHALL`
refutation; `R-1`…`R-7` are not ITSO findings); file ownership is not disjoint in
v13; the two decisions v13 poses are `auto` under rule 6; no claim of a Part A
test count, a POSIX permission result, or a green suite on a red pin.

## 2. `analyst` — approve-with-changes

| Id | Finding | Rule line |
| --- | --- | --- |
| `AN-1` | The delta path must render and mask like the first window (§5.2 `--follow`, `R-A-01`, `R-A-02`). | `follow_transcript` SHALL render each record appended after the window through the same renderer at the same width, mask it before rendering, and print a non-JSON line as one masked `RAW` line. Check: a case that appends after the window and compares against `transcripts.render([record], 80)[0]`. |
| `AN-2` | The `RAW` payload is unmasked on every surface (`R-A-03`). | The `RAW` payload SHALL pass the same mask as every other field, before the width fit and never after, on pretty, `--follow`, MCP, the pane and `transcript --raw`. |
| `AN-3` | Consignment has no discriminator against a fixed item. | The row SHALL name the raiser's wording and finding id verbatim, one owner from the ten role ids, one executable check, the part, and the verdict that raised it with its blob and commit; `Disposition` is drawn from `consigned` / `resolved <commit>` / `risk-accepted <SE-id>`. Consigned ≠ fixed by four machine-checkable discriminators (namespace, carrier, disposition, never cited in a delivery claim). |
| `AN-4` | Consignment must be severity-scoped. | No `BLK-` finding enters the register; the four consignable grades and the four exclusions are named. |
| `AN-5` | The clause must be locatable and weight-neutral. | The clause is located by one anchored line and introduces no requirement item, check marker or keyword. |
| `AN-6` | The pin must move with the blob, and the front matter must be pinned. | See `team_lead AN-6`; plus the pin note carries one movement row per `spec/` write. |
| `AN-7` | The verdict binds to the final blob; register rows are written before it. | After the ITSO verdict at a blob, no `spec/` byte SHALL be written before delivery; a recommendation the ITSO issues non-blocking MUST be a register row before that verdict is signed. |
| `AN-8` | Every live record sentence about the verdict must be true. | A sentence reporting the security verdict SHALL name the verdict, its blob, its commit and its date; a numeral SHALL name its commit. |
| `AN-9` | The per-landing record must cover every landing. | Every commit between the last graded base and the record's commit SHALL appear with its kind, paths and reservation, or be a declared exception with its reason. |
| `AN-10` | Nothing inside `### 11.2 Run entry phase` may be edited, and no §11.6 finding may be repaired. | The one write SHALL NOT modify that block or repair a non-blocking finding no rule requires — repairing §11.6 #4 would end `SE-1`/`SE-2`. |

Open questions it posed (`OD-A` the RAW-mask scope, `OD-B` the foreign commits)
are recorded in the plan as `auto` under `D-70`, with the analyst's dissent noted.

## 3. `tester` — approve-with-changes

| Id | Finding | Rule line |
| --- | --- | --- |
| `AN-1` | The delta is executable only by a test that does not exist, and it is broken. | `R-A-03`'s check SHALL name the delta class, whose cases assert: the first appended record renders byte-identically to `render([record], 80)[0]`; a planted secret prints masked and its plaintext appears on neither stdout nor stderr; with the mask disabled the same case fails; a stored non-JSON line prints as one masked `RAW` line and is not dropped. Primary case name: `test_regression_an_1_the_first_appended_record_renders_and_masks`. |
| `AN-2` | The gate that certifies `--follow` cannot see the delta. | The `--follow` delta SHALL be driven by at least one case per rendering module; the four-surface harness SHALL append a record inside its `sleep` hook before terminating. |
| `AN-3` | Two acceptance criteria have no control that can redden (15 markers vs 14). | The write SHALL add the document-wide marker/requirement parity case and its planted control, and `FRONT_MATTER_FIELDS` with its own planted-change control. |
| `AN-4` | The ledger's baseline and two typed numerals are stale. | `L1`'s acceptance SHALL read the declared inherited red, and no document SHALL type a test numeral not measured at that landing's commit. |

Also: the count ledger per landing; collection parity; the eleven skip ids by
name; the independent acceptance protocol (one SHA, two sessions, one written row
per criterion); and the sentence every record must carry about what this host
cannot verify.

## 4. `itso` — approve-with-changes, verdict `WITHHELD` at the new blob

| Id | Finding | Rule line |
| --- | --- | --- |
| `AN-1` | The void trigger is misstated; the grant at `ef668c20` is void at `5364a72a`. | A verdict recorded in this repository SHALL name the blob it reviews; it carries no weight for any later blob, and the front matter is part of the security clause set whose movement voids it (`R-A-10` member (h)). |
| `AN-2` | `L1` cannot land on a green tree and `A1` has nothing to park. | The re-pin is `L0`; the verdict is issued at the commit that carries `L1`+`L2`+`L3`. |
| `AN-3` | The corrected clause omits reopen condition, per-review visibility and the bound. | Every register row also names a **reopen condition** and a **bound**; a row not re-read at its bound reads `EXPIRED — re-decision required`. |
| `AN-4` | `BLK-RAW-UNMASKED` is mis-posed as an operator choice. | A stored non-JSON line is masked by the same filter before it is labelled `RAW` and before `clip()`, on every surface including `--raw`; no new keyword and no new marker in §16.8. |
| `AN-5` | `SE-2`'s acceptance ends at this write. | A re-issued acceptance SHALL carry the same six fields and a new blob; a carrier presenting an acceptance whose earlier event fired without its re-issued fields reads `EXPIRED — re-decision required`. |
| `AN-6` | `L4`'s consultation clause contradicts `agents/itso.md` §1. | An unreachable source yields **`BLOCKED`**, not a noted gap. |
| `AN-7` | The review's `C-1` "un-masked disclosure" sentence must be superseded. | The paragraph is banner-marked superseded with the two gates named (read-time `redact()`, `_render_record`) and the real defects stated. |

Consignment classification it supplied (§11.6 items 1-6 plus two of its own):
`CONS-01` (`SE-1`'s expiry cell wording), `CONS-02` (a suite figure names host,
platform and commit), `CONS-03` (a snapshot row's `endpoint` omission is unasserted),
`CONS-04` (an at-rest claim is measured on the host it is claimed for). Items 3 and
5 are out of scope; items 1 and 2 are record corrections. `BLK-RAW-UNMASKED`,
`BLK-PIN-PREAMBLE`, `C-1` and the `R-n` set are never consignable.

## 5. `product_designer` — approve-with-changes

| Id | Finding | Rule line |
| --- | --- | --- |
| `AN-1` | The live tail stops streaming; the failure surfaces as a traceback. | `R-A-02`'s sentence SHALL say "the first window and the delta after it alike". |
| `AN-2` | The delta drops a non-JSON line instead of labelling it `RAW`. | `R-A-01` SHALL say the delta renders an appended line it cannot parse as `RAW`, in file order, and drops no line. |
| `AN-3` | The design page and the release document certify a parity the tree lacks. | The `--follow` surface SHALL be certified on its delta path, not on the window-only renderer. |

Consignable presentation recommendations: `DES-01` (the demo's `--follow`
capture is produced by `views.follow_transcript`), `DES-02` (a Part A terminal
surface named in a design page carries a `surface:` marker or states it is an
associated record), `DES-03` (the pane's `wrap="word"` / one vertical scrollbar /
no `xscrollcommand` norm is asserted by a named test). Impact present; required
design change none; no new widgets; nothing may be claimed about accessibility,
contrast, zoom or assistive technology.

## 6. `architect` — approve-with-changes

| Id | Finding | Rule line |
| --- | --- | --- |
| `AR-1` | The plan's baseline and `A1` have no object in the tree. | The base is recomputed at the real commit; `A1` is replaced by "the write replaces a committed paragraph", and the pass records three blobs with the middle one labelled *never gated*. |
| `AR-2` | The carrier cannot hold what three seats require, and its id duplicates its own part. | One unnumbered level-2 section between the `S1` record and `## Part C`, with the nine-cell header row of `D-57`, `Disposition` last. |
| `AR-3` | Three identifier collisions. | `DEV-nn` for register rows; `DES-01`…`DES-03` for the designer artifacts; no landing identifier inside the authority. |
| `AR-4` | The write would leave the authority's letter contradicting the code. | `R-A-01`(d) states masking precedes clipping; `R-A-03` names `--follow` and `--raw` and states that a non-JSON line is one string value, so the shape set is its gate; `R-A-02`'s check gains the delta case; §16.8's prose states one timeline per file. |
| `AR-5` | The DEV rule is self-cancelling under the blob-pin rule. | The register is append-only: a row rides the next write any other reason requires; the verdict endorses the transcription or refuses it and never re-words it; a correction is a new row. |
| `AR-6` | The write fires `SE-2`'s expiry and the plan records it nowhere. | `S1-24` carries the expiry sentence; the six fields are not rewritten; `SE-1` is carried unchanged. |
| `AR-7` | Part A's `Status` row will claim "both namespaces" while the file carries three. | The row SHALL name each identifier namespace it carries, and the case is renamed and gains `DEV-nn`. |
| `AR-8` | "`test_spec_truthup` green" is not an acceptance criterion, because it is green now. | Each of the write's changes needs a planted control that reddens, on a copy of the text. |

Its landing order (`L0` first) and its residual risk — the severity scope is
carried by `agents/itso.md` §3 rather than by a fifteenth requirement id — are
adopted and named in the plan.

## 7. `developer` — approve-with-changes

| Id | Finding | Rule line |
| --- | --- | --- |
| `DV-1` | `keep_raw` is named but not specified, and the reader's redaction promise breaks for it. | `read_lines_from(path, offset, *, keep_raw=False)` returns nothing for a non-JSON line when off, and the line through `redact_text()` when on; offsets, torn lines and `truncated` unchanged; the docstring's "re-redacted at read time" stays true. |
| `DV-2` | `L1`'s `failures=0` is unreachable and `A1` has nothing to park. | The declared red is one failure, the pin, discharged at `L3`. |
| `DV-3` | The front-matter gate's anchors and the pinned commit are under-specified. | `PINNED_COMMIT` names the commit that **carries** the write, never the re-pin commit; the sha and the line count move together; the block is the text before the first heading, located with `HEADING_RE` only; the declaration asserts the `Environment` cell, the column-0 clause lead-ins by `Counter`, and one required body phrase per clause. |

Also: the exact edit (`:231`, `:240-249`), the caller table with its eleven
seams and which of them need no edit, the mask's one edit site and the measured
reason for mask-before-clip, the seven docstrings, the five test cases with
module and class names, the harness that appends on tick 1 and stops on tick 2,
the module counts, and its left-open item (the GUI pane's `RAW` parity) which
`D-64` resolves as a named debt.

## 8. `dba_dwh_specialist` — approve-with-changes, no impact in its dimension

| Id | Finding | Rule line |
| --- | --- | --- |
| `DA-1` | v13's no-impact row is no longer true, and `L6` reaches the demo tree that holds the Part B goldens. | The demo's tree is re-derived for the renderer surfaces only: `expected/00`-`11`, `15`, `16` stay byte-identical, so no Part B golden moves under a claim that Part B was untouched. |
| `DA-2` | `L1` rewrites the one loop that carries a size-only checkpoint. | The delta checkpoint SHALL be bound to the file it indexes: the `(st_dev, st_ino)` identity is held and a change of identity or a backing file smaller than the offset is treated as truncation, re-reading the window and re-seeding from that same file; a `.gz` size is never used as an uncompressed offset. |
| `DA-3` | The mask is a surface control; the stored transcript is unchanged. | `L1` rewrites no `.jsonl` and no `.gz`; recovery is impossible through any tool this project owns; no backfill is authorised; `BLK-RAW-UNMASKED` is closed at the surfaces it names and open at rest. |
| `DA-4` | The mask's acceptance predicate must be secret-absence, not marker-presence. | The mask test asserts the secret's absence at every length; where the payload exceeds `MAX_TEXT` the marker may be clipped away and no test asserts it there. |
| `DA-5` | The new carrier needs a locator, or it repeats `BLK-PIN-PREAMBLE`. | `L3` adds the register's heading locator in the commit that re-pins. |
| `DA-7` | `DB-` means three different things in this repository. | `DOC-2`'s correction names the register it corrects; a new gap id for the checkpoint uses a distinct prefix. |

Its negative controls (`AC-27` here): no `state.py`, `control.py`, `sandbox.py`,
`mcp.py`, `external.py`, `acpgen/`, migration fixture or Part B byte in the pass,
and the §11.2 guard in `tests/test_spec_truthup.py` frozen while `L2` edits its
file.

## 9. `documentalist` — approve-with-changes

| Id | Finding | Rule line |
| --- | --- | --- |
| `DC-1` | The plan's base and `A1` are refuted by the tree. | The base is re-measured at the real commit; the re-pin record covers **three** blobs and labels the middle one *never gated*. |
| `DC-2` | `R-2`'s second half would introduce a false claim (`closure:960` is true and pass-scoped). | `R-2` is narrowed to `closure:832`; `:960` is left byte-unchanged and the reason is stated. |
| `DC-3` | `R-3`'s premise is refuted: the note says eight locators, the module declares nine. | The paragraph is rewritten, not dropped, and the four numerals are restated as the nine declared locators (seven security clauses plus `### 11.2`, plus one in `spec/monitoring.spec`). |
| `DC-4` | `R-1`'s blanket remedy would falsify dated records; nine live "owed" sites are unaddressed. | Three classes — live currency claim, dated record, standing disclaimer — with one template each, and every surviving sentence carrying a commit or a blob. |
| `DC-5` | The release document is refuted at the base and no `R-` item names it. | `R-8`: the review row names the latest pass; the shipped-blob measurement is dated to `a0a9c41` and its current result stated; "No red test remains" is scoped. |
| `DC-6` | The `DOC-1` rename re-creates the class it removes. | The condition is `RC-1` and the finding is `ID-1`, at all five sites. |
| `DC-7` | `DOC-2`'s "never `DB-10`" would strip five legitimate citations. | Four corrections (`releases:303`, `:781`, `tasks:944`, `CHANGELOG.md:406`) and five keeps, each cited by heading then by line at a named commit. |
| `DC-8` | `DOC-3`'s restatement makes the check unfalsifiable. | Both forms: pinned at `9fdc424`, measured at the landing commit, with the delta named. |
| `DC-9` | Thirteen commits are ungraded, not four, and the promise is not a control. | `R-6` becomes four rows plus nine declared non-graded rows plus a `comm` command that must print nothing. |
| `DC-10` | Three files carry two writers, and `L2` contradicts its own acceptance. | The file-to-writer map of `D-67`; `L2` names no pin constant; the record-shape cases move to a landing that is a test landing anyway. |
| `DC-11` | The register's release-document content is in the wrong section and duplicates a carrier. | §6.1 holds the pointer, the empty state and the disposition rule; no `### 8.1`; no register row in any document. |
| `DC-12` | The `CHANGELOG` entries are mis-categorised and one is missing. | Three bullets appended to the existing `### Fixed`, `### Security` and `### Changed` lists, plus one dated line for `1aaa4e2`; no duplicate heading. |
| `DC-13` | The numeral rule is unguarded. | Three legal forms for a test count; four cases that redden on a bare one. |
| `DC-14` | The pass has no task note and the re-pin record has no named carrier. | `docs/tasks/acpgen-v2.3.0-dev-consignment.md`, sole author `documentalist`, with its eleven sections and its nine `auto` decision rows. |

Its left-open item — the fate of the operator's commit `1aaa4e2` (grade it, or
reword it on the task branch) — is resolved as `A4` in the plan: graded as `O1`
and not rewritten, because the branch is shared and published.

---

## 10. What every seat agreed on

1. The pass-5 blocking set is not reclassified by the DEV clause, and `C-1` is
   not consignable.
2. The carrier must be a new section, the obligation must ride an existing
   requirement item, and the file must come back to 14 ids / 14 keywords /
   14 check markers.
3. The verdict at `ef668c20`/3237 is void for every later blob, and the shipped
   verdict is the one issued at the post-re-pin blob.
4. `SE-2`'s earlier event fires on this write; `SE-1` is carried unchanged; §11.2
   is not edited.
5. `BLK-RAW-UNMASKED` is fixed, not consigned, and the mask precedes the clip.
6. The tree is red at the base, `A1` is void, and only a re-pin can make the red
   attributable again.
7. No test count, no "all green", and no POSIX, Tk, MCP, Oracle, ODT, browser or
   WCAG claim may be made on this host.
