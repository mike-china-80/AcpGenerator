# Proposed plan — the pass-5 closure row and the DEV-environment rule (revision v13)

| Key | Value |
| --- | --- |
| Revision | **v13.** Prepared in the plan-review step, read-only. It supersedes the draft presented for this step and leaves [revision v12](acpgen-v2.3.0-closure-plan.md) untouched: v12 is the record of the run-entry-phase landing, this file is the plan for the row that closes it |
| Base | `9cbd867` (branch `task/acpgen-v2.3.0`). The branch moved **during** this step: `a257188` was head when the step opened and `9cbd867` — another task's plan commit, `docs/plans/achat-web-cli-plan.md` — is head now. Every claim below names its commit for that reason |
| Authority blob | on disk `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines; at `a257188` and at `9cbd867` `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237** |
| Scope | Close the blocking set of the pass-5 review (one code defect `C-1`, seven record defects `R-1`…`R-7`) and land the operator's DEV-environment rule so that it is executable, recordable and consistent with `agents/itso.md` §3 |
| Blocking on the operator | two decisions (§7): the scope of the RAW-mask repair, and where the other task's plan commit belongs |
| Mode | read-only review. The one file this step writes is the plan below. No `spec/`, `orchestration/`, `acpgen/`, `tests/` or `docs/` byte was written |

---

## 0. Revision history

| Revision | Date | Change |
| --- | --- | --- |
| v13 | 2026-12-06 | First plan of the pass-5 closure row. Reconciles seven follow-up consultations in two waves — the wave-1 four and the wave-2 three are recorded in §6 — with the `analyst` and `dba_dwh_specialist` contributions carried over from the step's earlier waves, and reverses three claims of the draft it replaced |

---

## 1. Baseline, measured here

| Measurement | Command | Value |
| --- | --- | --- |
| Head | `git rev-parse HEAD` | `9cbd867` (`a257188` is its parent) |
| Worktree | `git status --porcelain` | one line: ` M spec/acpgen_and_monitor.spec` |
| Full suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests … FAILED (failures=1, skipped=11)`, 57.972 s |
| The one failure | the same run | `test_spec_blob_pin.AuthorityBlobPinTests`: `'5364a72a…' != 'ef668c20…'` — the uncommitted authority write, and nothing else |
| The two modules the fix touches | `-m unittest test_orchestration_transcripts test_orchestration_redaction` | `Ran 101 tests … OK` |
| Pin module alone | `-m unittest test_spec_blob_pin` | `Ran 26 … failures=1` |
| `C-1` reproduced | in-process `views.follow_transcript` over a seeded transcript, one record appended in the `sleep` hook | header and first window printed, then `NameError: name 'render' is not defined` |
| The delta masks, and drops | `transcripts.read_transcript_from(path, 0)` on a file holding one JSON line and one non-JSON line | returns the JSON line with `***REDACTED***` applied; the non-JSON line is **absent** |
| The RAW payload does not mask | `transcripts.render_stream(entries, None, 80)` on the same file | `RAW password: hunter2 do-not-ship not json at all`; `transcripts.redact_text` of the same string returns `password: ***REDACTED*** …` |
| The operator's own check | `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` | **2**, not the declared 1 |
| Budget, on disk | `grep -c '^\*\*R-A-'`, keyword count, `grep -c '^\*Check:\*'`, `grep -c '^| v1\.'`, S1 markers | `14` / `14` / **`15`** / `11` / `23` — the operator's clause adds a 15th check marker and no requirement |

**The tree is red before this plan runs, and its redness is attributable.** `R-6` and the record corrections cannot start from a green baseline; only the re-pin can green it.

---

## 2. What the draft claimed, and what the tree says

The draft plan for this step carried six material findings, one open ratification and one recorded no-impact finding. Measurement takes them one at a time below and adds two items the draft did not have: six are confirmed, one is superseded inside the authority that raised it, one is corrected, and two are new.

| # | Draft claim | Measured | Verdict |
| --- | --- | --- | --- |
| 1 | `C-1` is a live code defect | reproduced, `NameError` on the first appended line | **confirmed** |
| 2 | `C-1` is a crash, not a leak, and the review's "un-masked disclosure" premise is wrong | `read_lines_from` re-redacts structurally at read time, so the delta never carried an un-masked record | **confirmed**, and the review's premise is refuted while its remedy stays right for another reason (item 3) |
| 3 | RAW parity needs an opt-in reader change | the delta drops non-JSON lines; pretty mode prints `RAW …` for the same line | **confirmed** |
| 4 | The DEV clause cannot pass its own check | the check returns 2 | **confirmed**, and it is worse than the draft said: the clause also adds a 15th `*Check:*` marker against 14 requirements, breaking the ratio v12's `D-38` pinned |
| 5 | The clause names a carrier that cannot hold rows | Part A §13 is keyed by `v1.x` under `R-A-05` (`grep -c '^| v1\.'` → 11); Part B §16 has no status column at all | **confirmed** |
| 6 | The security verdict is void for any new blob | standing rule of `AGENTS.md`; and the pin test is red at this tree already | **confirmed** |
| 7 | `adding R-A-15 reopens D-38 (14/14/14); architect recommends reopening, tester/D-38 prefer a member clause` | the architect's own later ruling is the member clause (§4 `D-46`) | **superseded**: no id is added, `D-38` stands, and the disagreement is closed inside the architect's own authority |
| 8 | `product_designer`: "no design impact beyond a restoration" | the as-built renderer page names `--follow`'s entry point as `render_stream`, asserts the redaction invariant "across reset and delta", and the demo builds its `--follow` capture from the first window | **corrected**: impact is **present**, required design change **none**, and three artifact rows are in scope |
| 9 | — | new: a stored non-JSON line renders **verbatim** on pretty mode, the MCP tool and (once reachable) `--follow`, and `transcript --raw` prints it verbatim too | **new blocking security finding**, `BLK-RAW-UNMASKED` |
| 10 | — | new: the branch moved under the step (`9cbd867`, another task's plan commit) | **new boundary note**, §7 `Q2` |

---

## 3. The landing set

Six landings, ordered so that no landing lands on a red tree it did not create. `L2` and `L3` are **one review unit**: `L2` is red on the pin test by construction, exactly as `5ce5d71` was red and `ae47dbb` re-pinned it green.

### L1 — `C-1`, the RAW mask, and their tests
- **Owner** `developer`. **Files** `orchestration/transcripts.py`, `orchestration/views.py`, `tests/test_orchestration_transcripts.py`, `tests/test_orchestration_redaction.py`. No other file, and no `spec/` byte.
- **Precondition** the authority file sits at its pinned blob, so the tree is green: the operator's uncommitted text is parked outside the worktree for `L2` (§7, authorization A1).
- **Shape, ruled by measurement** (developer, §6): the mask goes in `transcripts.raw_line()`, the file's only RAW constructor, so pretty mode, `--follow`, the MCP tool and the GUI tail inherit it in one edit and **mask before `clip()`**, never after. `views.follow_transcript` replaces its `json.loads`/`render` loop with `read_transcript_from(..., keep_raw=True)` + `render_text_lines`, which deletes `C-1` rather than importing the missing name. `read_lines_from` gains the keyword-only `keep_raw=False`; `monitor._refresh_tail` keeps the default; `external.py` needs no edit. `views.transcript_text(raw=True)` gains the same mask for a non-JSON line.
- **Acceptance** `-m unittest test_orchestration_transcripts test_orchestration_redaction` green, and the full suite `Ran 1419 + N`, `failures=0`, where `N` is exactly the cases added (expected 5: first appended record rendered, RAW line on the delta, planted secret masked, a planted control that reddens with the gate disabled, and the `--raw` surface). **Red:** any failure; `N` differing from the cases added; a `Traceback` reaching stdout or stderr.
- **Why first** it touches no spec byte, so the pin stays red for exactly one cause and one landing.

### L2 — the one spec write
- **Owner** `spec_specialist`, with `developer` editing the two test constants in the same commit. **Files** `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py`.
- **Contents**: (i) the corrected DEV clause of §5.1, replacing the operator's text word for word where it is sound and dropping its `*Check:*` line; (ii) the new level-2 section `## Post-implementation recommendation register (DEV consignment)` of §5.2, placed after the `S1` record and before `## Part C — Programme monitoring`; (iii) `R-A-10` member (g) carrying the register obligation, its predicate folded into `R-A-10`'s existing `*Check:*` so the file keeps **14 requirement ids, 14 keywords and 14 check markers**; (iv) `R-A-03`'s surface enumeration extended to `transcript --raw`; (v) `S1-24` recording the landing under `R-A-10`; (vi) the two test numerals that move: the `S1` marker range `1..24` and the register-row case.
- **Acceptance** one `spec/` path changed in the commit; `grep -c '^\*\*R-A-'` → 14; keyword count → 14; `grep -c '^\*Check:\*'` → 14; `grep -c '^| v1\.'` → 11; the operator's em-dash literal counted with its anchored form → 1; `-m unittest test_spec_truthup` green. **Declared red:** the full suite reports exactly one failure, `test_spec_blob_pin.AuthorityBlobPinTests`. **Red:** any other failing module, or zero failures — the latter would mean the write never reached the blob the constants name.
- **Re-pin record** per `AGENTS.md`: `git rev-parse HEAD`, the sha256 and the line count of the authority before the write and after it, and whether the blob differs — recorded in the task note at this commit.

### L3 — the re-pin
- **Owner** `developer`. **Files** `tests/test_spec_blob_pin.py`.
- **Contents** the four constants (`PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, and `MONITORING_*` unchanged), plus the repair of `BLK-PIN-PREAMBLE` (`D-50`). The heading-locator mechanism cannot express this block: `DECLARED_HEADINGS` matches `###`/`##` headings by section number and title prefix, and the front matter carries **no heading at all**, which is the precise reason the gate was blind and the sha256 was the only control that fired. The repair is therefore a *separate* declaration — `FRONT_MATTER_FIELDS`, asserting the `Environment` cell's value and the set of clause titles the front matter carries — with its own case, so a clause added, removed or weakened reddens the gate at heading granularity while a change of the `Version` cell does not churn a constant that would then have to move at every release.
- **Acceptance** `-m unittest test_spec_blob_pin` → `Ran 27 … OK` (one case added); the constants equal `sha256sum` / `wc -l` of the file; the full suite green; and a planted change reddens both the new front-matter case and the sha256 pin. **Red:** a locator or declaration that cannot redden, or a constant that does not equal the file.

### L4 — the verdicts at the new blob
- **Owner** `itso`, with the spec-gate verdict recorded by `spec_specialist`. **Files** `docs/tasks/spec-blob-pin.md`, `docs/tasks/acpgen-v2.3.0.md`.
- **Contents** the spec gate re-run at the new blob, and the ITSO verdict re-issued **at the new blob and at the `L3` commit** — the grant at `ef668c20` / 3237 is void for it and nothing carries over. The §1 vulnerability consultation must be performed or the verdict must state that OSV, GHSA and the KEV feed were unreachable from the session.
- **Acceptance** each record names the new blob, the `L3` commit, the interpreter, the platform and the umask; a verdict naming `ef668c20` / 3237 or another commit is **red**.

### L5 — the record corrections
- **Owner** `documentalist`. **Files** `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `docs/tasks/spec-blob-pin.md`, `docs/dependency-advisories.md`, `docs/releases/v2.3.0.md`.
- **Contents** `R-1`…`R-7` as the sentences of §5.5, `DOC-1` (the `C-1` id collision at `:1252`/`:1344`), `DOC-2` (the debt citation measured to `DB-08` for the forgeability clause and `DB-18` for `tokens.used`, never `DB-10`), `DOC-3` (the `AC-12` obligation counts restated as measured at a named commit), and the four missing rows of the closure note's per-landing table. Every corrected sentence names the verdict `L4` issued, not the one at `ef668c20`.
- **Acceptance** no `spec/`, `tests/` or `orchestration/` path in the commit; `-m unittest test_release_docs test_spec_truthup test_spec_blob_pin` green; the suite count unmoved. **Red:** any of those three path roots, or a moved count.

### L6 — the design record, the release document and the changelog
- **Owner** `product_designer` for the artifact rows, `documentalist` for the prose. **Files** `docs/design/as-built/transcript-renderer.md`, `docs/design/demo/demo.py` and its `expected/13`, `tests/test_design_checklist.py`, `docs/releases/v2.3.0.md`, `CHANGELOG.md`, and the `## 12. Review step 6` append to `docs/tasks/acpgen-v2.3.0-review.md`.
- **Contents** the as-built `--follow` row names the entry point the shipped code now calls, the `RAW` row carries the masked form, and a `test_design_checklist` case asserts both (`DEV-A-03`, red today because green-and-blind); the demo's `--follow` proxy states what it captures; the release document gains `### 8.1 The DEV consignment register`; the CHANGELOG gains `### Fixed` (`C-1` and the RAW mask) and `### Changed` (the consignment clause), each citing the authority.
- **Acceptance** `-m unittest test_design_checklist test_release_docs` green; the demo prints its four-surface line with a stated capture; the CHANGELOG carries both categories. **Red:** a planted sixth marker, a moved section count, or a design artifact left claiming the delta is `render_stream`.

---

## 4. Decisions

Numbering continues from v12's `D-45`.

| # | Decision | Basis |
| --- | --- | --- |
| **D-46** | **No 15th requirement id.** The consignment obligation rides `R-A-10` as **member (g)**, with no keyword of its own and its predicate folded into `R-A-10`'s one `*Check:*`, so the file keeps 14 ids / 14 keywords / 14 check markers. `D-38`'s budget stands; a `R-A-15` is refused | `architect` ruling (rule 1); `spec_specialist` and `tester` had argued the same; `D-38`'s original rationale was the migration contract on `R-A-13`, a different concern, so nothing endorsed is overturned |
| **D-47** | **The carrier is one new level-2 section for both parts**, `## Post-implementation recommendation register (DEV consignment)`, between the `S1` record and `## Part C`, columns `ID / Part / Wording / Owner / Acceptance check / Disposition`, ids `DEV-A-nn` and `DEV-B-nn`. It occupies no increment row, so `R-A-05` and its `grep -c '^| v1\.'` → 11 stay green | `architect` ruling; `spec_specialist`'s "no usable carrier" finding; the operator's "the register of the part it concerns" survives as the `Part` column |
| **D-48** | **The clause's scope is the ITSO's closed set**: informational, observation, warning, or low severity with an evidence-backed remediation plan. Critical, high, medium (absent proven non-exploitability), a KEV entry and a finding of unrecorded severity are never consigned and still block | `itso` ruling (rule 2). The clause as written classified findings by *when* they were raised rather than by severity, which would have created the "approved with open findings" state `agents/itso.md` §3 forbids |
| **D-49** | **The RAW payload is masked at every surface, including `transcript --raw`'s non-JSON line**, before `clip()`, never after | `itso` `BLK-RAW-UNMASKED` (rule 2) + `developer` measurement + `product_designer` `DEV-A-02` |
| **D-50** | **The front matter becomes a pinned block of its own** — `FRONT_MATTER_FIELDS` asserting the `Environment` cell's value and the clause titles, with one case — because the heading-locator mechanism cannot express a block that carries no heading, which is why the pin was blind to it and the sha256 was the only control that fired | `itso` `BLK-PIN-PREAMBLE` (rule 2); the mechanism's own structure in `tests/test_spec_blob_pin.py` |
| **D-51** | **The reader seam is `keep_raw`, keyword-only, default `False`**: one helper, not a second one, because a second helper would duplicate the offset, torn-line and rotation logic | `architect` ruling; `developer` confirms the call sites and that the GUI keeps today's behaviour |
| **D-52** | **`L2` and `L3` are one review unit**, and `L2`'s declared red is exactly one failure with one cause. The precedent is `5ce5d71` red → `ae47dbb` green | `tester`; the repo's own history |
| **D-53** | **No numeral is typed against `HEAD`.** `N` is measured at the landing; the expected delta is 5 at `L1`, 1 at `L2`, 1 at `L6` | `tester`'s counting rule and `R-A-08` |
| **D-54** | **The operator's DEV clause is corrected in its mechanics, not its intent**: the check becomes anchored, the carrier becomes the consignment register, the severity scope becomes explicit, and its standalone `*Check:*` line is folded into `R-A-10` so the marker ratio is restored | `spec_specialist` + `architect` + `itso`; the operator's own two sentences ("recorded here with its wording, its owner and its acceptance check", "carves nothing out of §3") are both kept |

---

## 5. The texts this landing writes

### 5.1 The corrected DEV clause (replaces the operator's, §7 authorization A2)

```text
**DEV environment — recommendations after implementation.** While the
`Environment` row above reads `DEV`, a recommendation the ITSO raises after the
implement pass - an informational, observation or warning finding, or one it
grades low severity with an evidence-backed remediation plan - is consigned to
the next release and does not block the delivery of the DEV release: it is
recorded, with its wording, its owner and its acceptance check, as one row of
the consigned-recommendations register of the part it concerns, and in no
increment row. The rule carves nothing out of the ITSO zero-tolerance decision
rules (`agents/itso.md` §3): a finding that is blocking under those rules when
the DEV verdict is issued still blocks the delivery, and so does any finding
§3 rates above low severity and any finding whose severity the ITSO has not
recorded. `R-A-10` member (g) carries the obligation and its check.
```

Four things it changes and why: the literal is no longer counted twice (its standalone `*Check:*` line is gone, folded into `R-A-10`); the carrier can hold rows; the severity scope is the ITSO's closed set; and it adds no RFC 2119 keyword, so the file's keyword count stays 14. An anchored form of the old check still works if an operator wants one: `grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec` → 1.

### 5.2 The new section

```text
## Post-implementation recommendation register (DEV consignment)

The single carrier for a recommendation consigned under the DEV clause of the
header table. Both parts share the section and are told apart by the `Part`
column; the identifiers are `DEV-A-nn` and `DEV-B-nn`, so no row collides with
an increment identifier (`R-A-05`) or with an `S1` item. A row is written when
the consigning verdict is recorded, quotes the recommendation as the ITSO wrote
it, and is edited only to add its disposition. While nothing is consigned the
table carries its header row and no data row.

| ID | Part | Wording | Owner | Acceptance check | Disposition |
| --- | --- | --- | --- | --- | --- |
```

### 5.3 `R-A-10` member (g)

Appended to `R-A-10`'s paragraph, with no second keyword: *"**Member (g).** A recommendation consigned under the DEV clause below the `Environment` row is recorded as exactly one row of the consigned-recommendations register of the part it concerns, naming its wording, its owner and its acceptance check, and it occupies no increment row."* — and the existing `*Check:*` sentence gains the matching predicate and the marker range `1..24`.

### 5.4 `S1-24` (drafted for the write)

> **S1-24 - the DEV consignment clause, its register, and the RAW mask's norm.** (1) The header table gains the `Environment` row and the corrected DEV clause above, resting on the operator's request and narrowed to the ITSO's closed set by `D-48`. (2) A new level-2 section, `Post-implementation recommendation register (DEV consignment)`, becomes the one carrier (`D-47`), and `R-A-10` member (g) carries its obligation. (3) `R-A-03`'s surface enumeration gains `transcript --raw`, so the mask of a stored non-JSON line is stated where the invariant is stated, not in a second place. (4) No requirement id is added and no component version moves: the write is governance, it changes no console string, pane, command or `v1.x` behaviour, and the register is a record. **Answers:** none - the operator's request fixes the rule and the wave-1 rulings fix its mechanics. **Expiry:** none; the clause is re-read, not re-quoted, when the ITSO's severity vocabulary moves.

---

## 6. Role register — each contribution, and what it settled

Nine role consultations belong to this step: the **seven follow-ups below**, run read-only at this tree in two waves, and the `analyst` and `dba_dwh_specialist` contributions of the step's earlier waves, reused because no question raised here falls in their dimension. The seven are recorded as they delivered.

| Role | Contribution | Disposition |
| --- | --- | --- |
| `spec_specialist` (wave 1) | Gate verdict **not approved** on the clause as it sits; the check returns 2; the carrier cannot hold rows; a revision with no `S1` item breaches `R-A-10` | Adopted as `D-54`, `D-47`, and the `S1-24` draft. Its preferred parent (`R-A-05` member `13.7`) yields to the architect's `R-A-10` member (g) under rule 1, and it costs nothing: neither shape adds an id |
| `architect` (wave 1) | Carrier = one level-2 section for both parts; **no** 15th id, the obligation rides `R-A-10` member (g) with no keyword; reader seam = keyword-only `keep_raw` on the existing helper | Adopted whole (`D-46`, `D-47`, `D-51`). This closes the draft's open ratification: the `R-A-15` proposal is withdrawn and `D-38` stands |
| `itso` (wave 1) | The clause creates the state §3 forbids; "recommendation" is defined nowhere in `agents/`; the grant at `ef668c20` is void; **`BLK-RAW-UNMASKED`** — `raw_line()` prints a non-JSON payload verbatim; **`BLK-PIN-PREAMBLE`** — the heading gate is blind to the front matter | Adopted as `D-48`, `D-49`, `D-50` and `L4`. Its advisory sources were unreachable from its session; `L4` records that limit rather than papering over it |
| `tester` (wave 1) | The delta tests and their harness; the counting rule; landings 2+3 as one review unit; `TAR-1`…`TAR-6` acceptance rows with red conditions; the finding that the operator's clause adds a 15th check marker | Adopted; its rows are `L1`…`L6`'s acceptance column. Its `1423` is not carried: `D-53` forbids predicting a total |
| `developer` (wave 2) | The edit set: mask in `raw_line()` (one constructor, four surfaces), mask before `clip()`, `keep_raw` + `render_text_lines` in `follow_transcript`, one line in `transcript_text(raw=True)`; measured that `_render_record` already redacts the JSON branch; named the four existing RAW pins | Adopted as `L1`'s shape. It also found the `--raw` surface, which neither the review nor the draft had |
| `documentalist` (wave 2) | The exact `R-1`…`R-7` sentences, the four missing per-landing rows, `DOC-1`/`DOC-2`/`DOC-3`, the release-document section, and the test constraints that could redden | Adopted as `L5` and `L6`. Its `DOC-2` **corrects the review's own citation**: the forgeability clause belongs to `DB-08`, not `DB-18`, and `DB-10` was never the debt |
| `product_designer` (wave 2) | **Impact present, required design change none**; the as-built page names the wrong `--follow` entry point and asserts the redaction invariant the RAW payload breaks; `DEV-A-01`…`DEV-A-03`; the operator-visible before/after | Adopted (`D-49`, `L6`). It explicitly declines the draft's "no design impact" record, and the reason is measurable |
| `analyst` | Delivered in the step's earlier waves: scope and acceptance framing for the closure row | Reused; no gap in this step's questions fell in its dimension |
| `dba_dwh_specialist` | Delivered in the step's earlier waves: the landing touches no SQL, no golden and no data model | Reused; no follow-up. It is a no-impact finding, and it is recorded as one rather than as an absence |
| `team_lead` | This plan: reconciliation, the two refused claims, the two operator decisions | Author of §4 and §7 |

**No role was unavailable.** No required-role gap remains.

---

## 7. What the operator decides or authorizes

**Two decisions are genuinely open; no active rule resolves either** (rule 6 was applied to the rest).

- **Q1 — the RAW mask's scope.** `BLK-RAW-UNMASKED` is a **pre-existing** defect: it is not part of the pass-5 row, and the request that opened this step did not contain it. Rule 2 forbids shipping it open, and rule 7(a) allows only three dispositions — resolve, mitigate with evidence, or formally risk-accept through this thread. The repair is small (one constructor plus one call site, both inside `L1`), so the recommendation is to fix it there; the alternative is a time-bound acceptance recorded against `SE-2`'s form, which by definition does not remove the disclosure.
- **Q2 — the branch boundary.** The branch moved under this step: `9cbd867` adds `docs/plans/achat-web-cli-plan.md`, another task's plan, to `task/acpgen-v2.3.0`. It touches no `spec/` byte and no file of this row, so the plan is unaffected — but it makes the closure note's per-landing table ambiguous for the next reviewer, and it is not this task's landing to grade.

**Three authorizations the plan needs, none of which is a decision between valid options:**

- **A1** park the operator's uncommitted authority text outside the worktree for the duration of `L1`, so `L1` lands on a green tree, and re-apply it — corrected — in `L2`. Its verbatim text is preserved in appendix A.
- **A2** replace the operator's clause with the corrected text of §5.1, which keeps both of its sentences and changes only the check, the carrier and the severity scope.
- **A3** pin the authority's front matter as its own asserted block (`D-50`), which extends what a later write must re-review: a change to the `Environment` cell, to the consignment clause or to the clause set around them stops being invisible to the gate.

**Not authorized by this plan:** the merge into the default branch, the `v2.3.0` branch or tag, any `spec/` write beyond `L2`'s single commit, any second component bump, any fix outside `L1`…`L6`, and any claim that a `BLK-*` or `NT-*` code is closed.

### 5.5 The record corrections, sentence by sentence

**Sequencing rule, and it changes every sentence below.** `L5` runs *after* `L4`, so a corrected sentence names the **new** verdict, its new blob and its `L3` commit; the grant at `ef668c20` / 3237, issued at `6639bbf` and recorded at `4196d37`, is kept as the **dated record** it is and is never rewritten to read live. The drafts below quote the present state only to identify the sentence being replaced.

| Item | Sentence to replace | Replacement |
| --- | --- | --- |
| `R-1` | `docs/tasks/acpgen-v2.3.0.md:86-88`, `:656`, `:679`, `:708`, `:832-834` — five present-tense statements that no security approval exists | each names the granted verdict at the new blob and the `L3` commit, and says that no approval exists *at any earlier blob*; the `:1356` claim that section 8.9 removed the framing sentences is made true |
| `R-2` | `docs/tasks/acpgen-v2.3.0-closure.md:832` (`open until C5`) and `:960` (`closes none of B-3, C9, C12, IT-10 or IT-11`) | `:832` reads **closed by `C5`**, naming the verdict, its blob and its commit; `:960` reads that it closes those five, with the section reference |
| `R-3` | `docs/tasks/spec-blob-pin.md:480-484` (the "eight heading rows" lag), `:488`, `:489`, `:516` (three "owed" sentences) | the lag sentence is **dropped** (the sweep it points at has run); the three sentences name the granted verdict, its blob and its commit |
| `R-4` | `docs/dependency-advisories.md:90-91` and `:283-284` (a superseded blob named in the present tense) | both name the granted verdict at the new blob, dated |
| `R-5` | `docs/releases/v2.3.0.md:418` — Mermaid node B says `1400 tests` for the branch head | `1419` with its commit, `11` declared skips, `0` failures on win64 |
| `R-6` | `docs/tasks/acpgen-v2.3.0-closure.md` section 2 grades 10 landings and no row names `6639bbf`, `4196d37`, `a0a9c41`, `28b956b` | four rows in the table's existing column shape: `C4 follow-up / 6639bbf`, `C5 / 4196d37`, `C5a / a0a9c41`, `C6 / 28b956b`, each with kind, paths and the reservation column |
| `R-7` | `docs/tasks/acpgen-v2.3.0.md:420-437` and `:837` present `Ran 1400 tests` as "the tree's current figure" | `1419` with its commit as the current figure, `1400 at 17f18a4` kept as the dated figure it is |
| `DOC-1` | `docs/tasks/acpgen-v2.3.0.md:1252`, `:1344` reuse `C-1` for a documentation condition | renamed `DOC-1`, so one identifier names one defect |
| `DOC-2` | `docs/releases/v2.3.0.md:303`, `:781`; `docs/tasks/acpgen-v2.3.0.md:944`; `CHANGELOG.md:382` | the forgeability clause cites **`DB-08`** and `tokens.used` cites **`DB-18`**, never `DB-10` — measured against the plan's own debt rows, which is why the pass-5 record's `DB-18` reading was wrong |
| `DOC-3` | `docs/tasks/acpgen-v2.3.0-closure.md:680` — `AC-12` pins `N-5` 5, `N-6` 3, `N-11` 1, `IT-3` 3, `R-A-14` 6, `SE-2` 12, `SE-1` 9 | restated **as measured** at a named commit (measured here: 6, 4, 2, 5, 7, 15, 14), because a pinned count that no longer reproduces is a claim the tree refutes |

---

## Appendix A — the operator's clause, verbatim as it sits in the worktree

Preserved so that A1 is reversible and so that `L2`'s diff can be read against the text it replaces.

```text
| Environment   | DEV                                                |

**DEV environment — recommendations after implementation.** While the
`Environment` row above reads `DEV`, every ITSO recommendation raised after
the implement pass is consigned in this spec for the next release — recorded
here with its wording, its owner and its acceptance check, in the increment
register of the part it concerns — and does not block the delivery of the DEV
release. The rule carves nothing out of the ITSO zero-tolerance decision rules
(`agents/itso.md` §3): a finding that is blocking under those rules when the
DEV verdict is issued still blocks the delivery; only post-implementation
recommendations, non-blocking by definition, are consigned forward to the next
release.
*Check:* `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` → 1.
```

Measured as it stands: the check returns 2; the carrier it names holds no such row in either part; the file's check-marker count is 15 against 14 requirements; and the pin test is red.
