# Proposed plan — the pass-5 closure row and the DEV-environment rule (revision v15)

| Key | Value |
| --- | --- |
| Revision | **v15.** The plan-review return, prepared read-only. It supersedes v14 (this file), whose substance it keeps where measurement confirms it and corrects everywhere the review refuted it; every correction is traced in §0. It leaves [revision v12](acpgen-v2.3.0-closure-plan.md) untouched |
| Base | **`5857b3a`** (`git rev-parse HEAD`, `git status --porcelain` → 0 lines), branch `task/acpgen-v2.3.0`. v14 was prepared at `6585a3c`, this base's parent. Every value below names the commit it was measured at, and no numeral is typed against a head a later commit moves |
| Authority blob | on disk and at `5857b3a`: `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines. Pinned at `tests/test_spec_blob_pin.py:82-84`: `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237** at `PINNED_COMMIT` `5ce5d71`. `spec/monitoring.spec`: `8140ed22…` / **127**, unmoved |
| Scope | Close the pass-5 blocking set (three code defects `C-1`…`C-3`, the record defects `R-1`…`R-9`), repair the two security findings the review left standing (`BLK-RAW-UNMASKED` at the surfaces it names, and the checkpoint gap), and land the operator's DEV-environment rule so that it is executable, recordable, severity-scoped and consistent with `agents/itso.md` §3 and §5 |
| Blocking on the operator | **two inputs and three authorizations** (§8), never a choice between two unendorsed options: the `SE-2` re-issuance content, and whether the `L4` advisory consultation runs with reachable sources |
| Mode | read-only. The only files this step writes are this plan, its contributions record and one `CHANGELOG.md` bullet under `[Unreleased]` / `

---

## 0. Revision history

**v15 (this document)** — the plan-review return, re-measured at `5857b3a` after ten read-only consultations. In order:

1. **The suite chain is repaired** (`TS-01`, `DV-06`, `D-71`). v14 declared `L0` green and `L1` red on the same pin; both cannot hold. The measured chain is **base red → `L0` green → `L1` green → `L2` red → `L3` green**, because only a `spec/` write moves the blob.
2. **The acceptance table is rebuilt** (`TS-03`, `D-72`): every row names the commit at which its expected value is measured, carries its command **with its file operand**, and states its planted control. Rows that mixed a base value with a post-landing value are split.
3. **`C-3` joins the code landing** (`DV-05`, `D-80`): `views.py` seeds its tail offset from `backing_file(...).stat().st_size` at `:228` **after** reading the window at `:217`, so a record appended in between prints exactly zero times; and `read_transcript_from` re-resolves `backing_file()` inside the callee, so the loop cannot hold the identity of the file its offset came from.
4. **The `L1` edit is completed** (`DV-01`…`DV-04`): the import block gains `render_text_lines`; the mask-before-clip leak is a **class** of 1–7 characters, not "five"; `--raw`'s byte-identity promise is narrowed to records and stated for a stored non-JSON line; the mixed-blob invariant is stated and planted.
5. **`SE-2`'s expired state is written where `R-A-14` says** (`AN-11`, `IS-01`, `AN-05`, `D-73`): the row's **disposition cell** in all three carriers, its six fields byte-identical, and `R-A-14`'s own `*Check:*` made to branch on the state instead of predicating equality on "while the row reads live". The architect's `AR-13` (leave §11.2 byte-identical) is recorded as the dissent, and rule 4 — the specification is the truth — resolves it.
6. **The re-issuance gets a landing** (`AN-12`, `AR-12`, `TL-05`, `D-74`): `L7`, conditional on the operator's act, folded into `L2` if the act precedes it, otherwise preceding `L5` with its own re-pin and verdict at the new blob.
7. **Each landing states a user outcome, a preview artifact and test steps** (`AN-09`, `D-75`): v14 stated only operator acts, which `AGENTS.md` "Planning" does not accept as an increment.
8. **Finding ids are namespaced per seat and every finding carries a keyword and a check** (`TL-07`, `D-76`): five seats had reused `AN-nn`; twelve cited ids existed in no record; three of sixty-one rows carried an executable check.
9. **`R-8` keeps its dated measurement and names the later write** (`DC-01`, `D-65`): `git diff --name-only 5ce5d71..a0a9c41 -- spec/` is still **empty** — what `1aaa4e2` refuted is the inference drawn from it. The plan now cites both `releases:371` and `releases:394`.
10. **`R-3` is enumerated site by site** (`DC-02`, `D-65`): the module declares **nine** `DECLARED_HEADINGS` rows; `spec-blob-pin.md:141` and `:492` are false, `:497`'s ordinal is false, and `acpgen-v2.3.0.md:655` types a grep result inside a dated record, which a **new row** corrects rather than an edit.
11. **`R-9` is added** (`DC-05`, `D-65`): the same `SE-1` quote is reported as **506** characters at `review:1553` and **491** at `closure:696`; the blockquote measures **492** in `docs/releases/v2.3.0.md` (7 lines, `> ` stripped).
12. **`R-2`'s expectation is scoped to its own file** (`DC-03`): `git grep -c 'open until' -- docs` is 8 lines, so "→ 0" would strip dated citations; the check is `grep -c 'open until' docs/tasks/acpgen-v2.3.0-closure.md` → 0.
13. **`R-6`'s range end is a commit, not `HEAD`** (`TS-04`, `DC-04`): `git rev-list --count 3fcf7ef..5857b3a` → **23** (v14 typed 22, measured at `6585a3c`); the promise becomes two sorted lists and `comm -3` printing nothing, measured at `L6`.
14. **`AC-17`'s counts are corrected** (`IS-03`, `SS-03`, `TL-09`, `D-59`): the clause names **five** exclusions and **five** consignable classes, sourced to `agents/itso.md` §3 and §5, and a medium finding with demonstrated non-exploitability is **resolved, not consigned**.
15. **The demo's parity claim is repaired at its source** (`PD-07`, `D-77`): `docs/design/demo/demo.py:466-480` sets `pane = transcripts.render(RECORDS)` — a duplicate of `transcript` — and asserts `transcript == follow == journal == pane`; the comparison becomes per surface against its own declared source, and `expected/13` is regenerated.
16. **`R-A-02`'s sentence is scoped, not only its check** (`PD-05`, `D-64`): the pane does not render a stored non-JSON line while the debt is open, so no sentence and no artifact may claim `RAW` parity across it.
17. **The register's pin control is an unnumbered-heading assertion, not a tenth numbered locator** (`SS-05`, `DA-05`, `D-58`): `DECLARED_HEADINGS` stays nine, `spec-blob-pin.md`'s numerals stay true, and the heading is asserted by its own constant.
18. **`§6` carries every text it cites** (`PD-02`, `SS-01`): v14 promised four blocks and reproduced three, while `§3.3` cited a `§6.4` that did not exist. §6 now has `6.1`–`6.5`.
19. **The `spec_specialist`'s plan consultation is obtained** (`TL-01`, `D-79`): v14 treated its gate refusal as the consultation; the refusal is a verdict on the spec text, not a review of the plan, and it is a refusal.

- **v14** — the nine-seat return at `6585a3c`. Superseded on the suite chain, on the acceptance table, on `SE-2`'s landing, on the record defects' wording and on the role register.
- **v13** — the seven-follow-up return at `9cbd867`, with `A1` parking an uncommitted authority write. Superseded on the base.
- **v12** ([closure plan](acpgen-v2.3.0-closure-plan.md)) — the run-entry-phase landing. Kept unedited as the record.
- **v11 and earlier** — superseded; their line numbers and hashes are not citable.

---

## 1. Baseline, measured at `5857b3a`

### 1.1 The tree, and the three blobs it has carried

| Measurement | Command | Value |
| --- | --- | --- |
| Head | `git rev-parse HEAD` | `5857b3a` (parent `6585a3c`) |
| Worktree | `git status --porcelain` | 0 lines |
| Authority, on disk | `sha256sum spec/acpgen_and_monitor.spec`; `wc -l` | `5364a72a…` / **3251** |
| Authority, pinned | `tests/test_spec_blob_pin.py:82-84` | `ef668c20…` / **3237** at `PINNED_COMMIT` `5ce5d71` |
| Component spec | `sha256sum spec/monitoring.spec`; `wc -l` | `8140ed22…` / 127 |
| Full suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests`, `FAILED (failures=1, skipped=11)`, exit 1, 55.057 s |
| The one failure | the same run | `test_spec_blob_pin.AuthorityBlobPinTests.test_the_authority_blob_is_the_pinned_blob`: `'5364a72a…' != 'ef668c20…'` |
| Commits in the record's range | `git rev-list --count 3fcf7ef..5857b3a` | **23** (v14 typed 22, measured at `6585a3c`) |

Three blobs, and the middle one is the hole this plan repairs:

| Blob | Lines | Where | State |
| --- | --- | --- | --- |
| `ef668c20…` | 3237 | `5ce5d71` — the blob the ITSO verdict was granted at (`6639bbf`, recorded at `4196d37`) | **void for every later blob**: no earlier verdict carries over (`AGENTS.md`, standing blob-pin rule) |
| `5364a72a…` | 3251 | `1aaa4e2` — the operator's `Environment` row and DEV clause, 14 insertions, one path; unchanged at `5857b3a` | **never gated, never pinned**, and it moved the blob with no re-pin record and no `CHANGELOG` entry |
| the `L2` blob | measured | the pass's own write | the one a verdict must be issued at, in `L4` |

**The tree is red before this plan runs, and the red is attributable.** The pin is red at `5857b3a` for exactly one cause: the constants name `5ce5d71`'s blob and the tree carries `1aaa4e2`'s.

### 1.2 The code and record defects the pass closes

| Id | Class | Measured evidence |
| --- | --- | --- |
| `C-1` | code, blocking | `orchestration/views.py:249` calls `render(...)`; the import list at `:16-20` carries `render_stream` and not `render`; the first appended line of `transcript --follow` raises `NameError: name 'render' is not defined`, which `__main__.py` does not catch, so the operator sees a traceback and exit 1. No test reaches the delta: both follow helpers (`test_orchestration_transcripts.py:698-707`, `test_orchestration_redaction.py:207-210`) raise `KeyboardInterrupt` on the **first** poll tick |
| `C-2` | code, blocking | `views.follow_transcript`'s truncation branch re-seeds `offset` from `backing_file(check_transcript_path(path)).stat().st_size` (`views.py:241`), which for a rotated attempt is the `.gz` **compressed** length; the next poll starts from an offset that means nothing in the live file, and a record appended to it is dropped silently. `read_transcript_from` re-resolves `backing_file()` inside the callee (`transcripts.py:626`), so the loop cannot hold the identity of the file its offset came from (`DA-02`, `DV-05`) |
| `C-3` | code, blocking | the same loop reads the window at `views.py:217` and seeds the offset at `:228`, so a record appended **between** those two moments is printed zero times, redacted and rendered exactly never (`DV-05`) |
| `BLK-RAW-UNMASKED` | security, Medium, blocking | `transcripts.raw_line()` is `f"RAW {clip(text) or MISSING}"` (`transcripts.py:1017`); a stored non-JSON line prints verbatim on pretty mode, `--follow`, the MCP tool and `transcript --raw`, while `redact_text` of the same string returns the masked form. Not consignable (`agents/itso.md` §3) |
| `R-1`…`R-9` | record, blocking | the review's pass-5 set (`R-1`…`R-7`) plus the release-document currency defects (`R-8`) and the quote-length disagreement (`R-9`) |

`C-1` is **not** a disclosure: `read_lines_from` re-serialises each parsed record through `json.dumps(redact(json.loads(line)))` (`transcripts.py:613`) and `_render_record` redacts again (`transcripts.py:991`), so the delta never carried an un-masked record. Its remedy is right for the two reasons the review missed — a dead code path, and a `RAW` parity gap — and `L5` records the refutation rather than inheriting the premise (`IS-07`).

### 1.3 What the DEV clause breaks as it sits

| # | Defect | Measurement |
| --- | --- | --- |
| 1 | its own check cannot pass | `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` → **2**, not the declared 1 (the title and the check both carry the literal) |
| 2 | the named carrier cannot hold a row | Part A §13 is keyed by `v1.x` under `R-A-05` (`grep -c '^| v1\.'` → 11, and the truthup case pins the ordered identifier list); Part B §16 has no status column (`S1-21`); and "§13" is part-relative, so in Part B it names *Connections and secrets* |
| 3 | it breaks the file's normative budget | `grep -c '^\*\*R-A-'` → 14, `grep -o 'SHALL'` → 14, `grep -c '^\*Check:\*'` → **15** (`tests/test_spec_truthup.py` counts `*Check:*` against `R-A-` items, so the 15th marker reddens a case the operator's revision did not run) |
| 4 | it classifies findings by **date**, not severity | *"every ITSO recommendation raised after the implement pass"* would consign a Medium finding, which `agents/itso.md` §3 forbids |
| 5 | it has no disposition, no reopen condition and no bound | a consignment that never closes is indistinguishable from a dropped finding (`agents/team_lead.md` rules 7(b)/8) |
| 6 | it landed as a revision with no `S1` item | `R-A-10` requires exactly one; `grep -cE '^[0-9]+\. \*\*S1-'` → 23 |

### 1.4 The count ledger, per module, measured at `5857b3a`

| Module | Cases | State |
| --- | --- | --- |
| `test_orchestration_transcripts` | 57 | OK |
| `test_orchestration_redaction` | 44 | OK |
| `test_spec_truthup` | 43 | **OK — with the operator's defective clause in the file**: the front matter is in no counted block |
| `test_spec_blob_pin` | 26 | **FAILED (failures=1)** |
| `test_design_checklist` | 31 | OK |
| `test_release_docs` | 19 | OK |
| discovery | **1419** | `FAILED (failures=1, skipped=11)` |

Per-landing deltas are **measured at the landing and never typed ahead** (`D-69`); the table above is the base, not a prediction.

### 1.5 What this plan does not claim

No Part A §12 test count, pass rate or "all green" (`R-A-08`, `NT-PARTA-SUITE`); no POSIX at-rest permission result (`os.umask(0o022)` → `0o0` on this host); no Tk rendering, no MCP stdio session, no real ACP backend, no Oracle, ODT, browser or WCAG evidence. Every record this pass writes carries the sentence: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real Tk rendering, a real ACP backend process and Oracle/ODT/browser execution are not verified on this host, and nothing below asserts them."*

---

## 2. Scope

**In scope**, and nothing else:

1. `L0` — the re-pin to `1aaa4e2`'s blob, with its record and the gate verdict re-issued at it.
2. `L1` — `C-1`, `C-2`, `C-3`, `BLK-RAW-UNMASKED` and their tests, in `orchestration/transcripts.py`, `orchestration/views.py` and two test modules.
3. `L2` — the one unconditional `spec/` write: the corrected DEV clause, the register carrier, the widened `R-A-10` sentence, the mask norms, `S1-24`, the `SE-2` disposition and the `R-A-14` check branch, and the `Status` row's namespace sentence; plus the truthup cases and planted controls that make each change falsifiable.
4. `L3` — the second re-pin, with `FRONT_MATTER_FIELDS`, the unnumbered register-heading assertion and the note's after-measurement.
5. `L4` — the spec-gate verdict and the ITSO verdict re-issued **at the post-`L3` blob**.
6. `L5` — the record corrections `R-1`…`R-9`, the per-landing tables, the advisories, the review note's banner mark, and the pass's own task note.
7. `L6` — the design record, the demo's per-surface comparison, the release document sections, the `CHANGELOG` entries and the numeral-control cases.
8. `L7` — **conditional** on the operator's `SE-2` re-issuance: the new six fields, its own re-pin and a verdict at the new blob.

**Out of scope, and named so a reviewer can hold the line:**

- **Any `spec/` write beyond `L2`'s one commit and the conditional `L7`.** A third write is a third blob, a third re-pin and a third verdict.
- **Any repair inside `### 11.2 Run entry phase`** other than `D-73`'s two lines (the `SE-2` disposition cell and the `R-A-14` check branch). Repairing `§11.6 #4` there would end `SE-1`/`SE-2` as tidiness.
- **The six non-blocking findings of review §11.6.** None blocks, and repairing `#4` is prohibited.
- **Part B, `acpgen/`, `achat/`, the state store, the migration contract and the `DB-nn` debts.** No landing names one of those paths; `AC-27` proves the negative.
- **The GUI's `RAW` parity** (`D-64`): a named debt with an owner, a reopen condition and a bound, not this row.
- **Any merge, push, version branch or tag.** That is `AGENTS.md`'s integration procedure and the operator's authorization.
- **A 15th requirement id, a 15th uppercase keyword, a 15th check marker, a new `v1.x` row, a component bump or a `Version` bump.** Each is a red.

---

## 3. Task order and ownership

Order, each arrow a hard gate: `L0` → `L1` → `L2` → `L3` → `L4` → `L5` → `L6`, with `L7` folded into `L2` or inserted **before `L5`** if the operator's act lands after `L2`.

**The sequencing rule, stated once (it replaces v14's mis-quotation of the procedure).** No commit that writes under `spec/` may be created while no verdict exists at the blob the previous write produced. A re-pin commit and a verdict commit **may** both intervene between a write and the next write; neither writes under `spec/`; the re-pin's `PINNED_COMMIT` names the commit that **carries** the write, never its own; and delivery `HEAD`'s blob equals the verdict's blob. `L0`-first is justified by attributability, not by that sentence: a pin red for an unattributable cause grades nothing.

**Authorship and committer.** One role **authors** each file across the pass; one **committer** commits each landing. A landing may carry several files with different authors only when no file has two authors; the landing's acceptance has one owner. A file edited at two landings (`tests/test_spec_blob_pin.py`, the consignment note) has one author at each, which is not two authors of one landing.

| Landing | Owner | Files (author) | Depends on | Review gate |
| --- | --- | --- | --- | --- |
| `L0` | `developer` | `tests/test_spec_blob_pin.py` (developer); `docs/tasks/acpgen-v2.3.0-dev-consignment.md` §1-§2, new (documentalist) | — | `tester`; the gate verdict text supplied by `spec_specialist` |
| `L1` | `developer` | `orchestration/transcripts.py`, `orchestration/views.py`, `tests/test_orchestration_transcripts.py`, `tests/test_orchestration_redaction.py` (all developer) | `L0` | `tester` + `itso` (the mask is a security control) |
| `L2` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py` (both spec_specialist) | `L1` | spec gate re-run; `architect` for the carrier; `itso` for the severity scope and the `SE-2` state |
| `L3` | `developer` | `tests/test_spec_blob_pin.py` (developer); the note's §2 after-measurement (documentalist) | `L2` | `tester` |
| `L4` | `itso` | `docs/tasks/acpgen-v2.3.0-itso-verdict.md`, new (itso); `docs/tasks/spec-blob-pin.md` §5 gate node (spec_specialist) | `L3` | `team_lead`; the §1 six-source consultation quoted |
| `L5` | `documentalist` | `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `docs/dependency-advisories.md`, `docs/tasks/spec-blob-pin.md`, `docs/tasks/acpgen-v2.3.0-review.md` (banner mark only), the note's §3-§11 (all documentalist) | `L4` | `team_lead` + `spec_specialist` (citation sweep by heading) |
| `L6` | `product_designer` (design) / `documentalist` (release) | `docs/design/as-built/transcript-renderer.md`, `docs/design/demo/demo.py`, `docs/design/demo/expected/13`, `tests/test_design_checklist.py` (product_designer); `docs/releases/v2.3.0.md`, `CHANGELOG.md`, `tests/test_release_docs.py` (documentalist) | `L5` | `tester`; `team_lead` approval |
| `L7` (conditional) | `spec_specialist` | `spec/acpgen_and_monitor.spec` (spec_specialist), `tests/test_spec_blob_pin.py` (developer), `docs/releases/v2.3.0.md` + `docs/tasks/acpgen-v2.3.0-closure.md` (documentalist) | the operator's act; folded into `L2` or inserted before `L5` | spec gate + `itso` verdict at the new blob |
| after `L6` | the review step | `docs/tasks/acpgen-v2.3.0-review.md` (`## 12`) | `L6` | the `tester` and `itso` sessions that write it; **not a landing of this plan** |

### 3.1 `L0` — the re-pin that restores attributability

- **Contents.** `PINNED_COMMIT` = `1aaa4e2`, `AUTHORITY_SHA256` = `5364a72a…`, `AUTHORITY_LINE_COUNT` = **3251**, `MONITORING_*` unchanged. The note's §1-§2: the base, the three-blob table, the re-pin record with the words **never gated** against `5364a72a`, and the gate verdict **quoted**, which is a refusal (`IS-01`, `TL-04`).
- **Outcome.** A reader who runs the suite sees one failure with one cause, or none. **Preview.** The commit plus the note §1-§2. **Test steps.** `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin`, then the full discovery run. **Expected.** `Ran 26 … OK`, then `OK (skipped=11)`, exit 0.
- **No `D-50` here.** The front-matter block rides `L3`, so `L2`'s declared red stays one failure with one cause.
- **Acceptance.** `AC-03`, `AC-04`. A refused gate at `5364a72a` is a successful `L0`: the invariant being restored is *a verdict exists at the pinned blob*, not *the verdict is favourable*.

### 3.2 `L1` — the three code defects and the mask

- **`C-1`'s shape, ruled by measurement.** `views.py:231` becomes `read_transcript_from(path, offset, keep_raw=True)`; `:241-249` (the `new_records` loop and the call at `:249`) is deleted and replaced by `lines = render_text_lines(text, width=width)`, and **the import block at `:16-20` gains `render_text_lines`** while keeping `render_stream`. `render` is then referenced nowhere in `views.py`. "Import `render` and keep the loop" is refused: `read_lines_from` **drops** a non-JSON line before `render` could see it, and `render` takes records, so that option would re-introduce a second renderer in the delta — the one thing `R-A-02` forbids.
- **`C-2`/`C-3`'s shape.** `read_transcript_from` returns the backing path it resolved alongside the text; the loop holds that path and its `(st_dev, st_ino)`, seeds the offset from **that** resolution (not from a second `stat()`), and treats a changed identity or a backing file smaller than the offset as truncation, re-reading the window through `read_transcript_details` and re-seeding from the same file. An offset measured on a `.gz` archive is never applied to the live JSONL.
- **The mask, one edit site.** `transcripts.raw_line()` → `f"RAW {clip(redact_text(text)) or MISSING}"`. Pretty mode, the `--follow` window, the `--follow` delta, the MCP tool and the external renderers inherit it from that one expression. `views.transcript_text(raw=True)` masks its non-JSON branch **unlabelled** (`redact_text(entry["raw"])`), because `--raw` is the stored text and a `RAW ` prefix would give one surface two contracts. Masking precedes `clip()`: clip-then-mask was measured to print a prefix of a provider key, and the window is a **class** of 1–7 characters (`sk-`, `ghp_`, `github_pat_` at pads 180-199), not "five".
- **`keep_raw` returns the line masked.** `read_lines_from(path, offset, *, keep_raw=False)`: a non-JSON line yields nothing when off (today's behaviour) and the line through `redact_text()` when on; `new_offset`, the torn-line rule and `truncated` are unchanged. **The mixed-blob invariant is stated in the docstring and planted**: the mask substitutes `***REDACTED***`, a bare word, so a masked non-JSON line cannot become JSON; a test plants a replacement that would break that and asserts the line is still labelled `RAW`.
- **Docstrings that must change** (a docstring that promises what the code does not do is how this defect survived four reviews): `raw_line`, `read_lines_from`, `read_transcript_from`, `render_text_lines`, `views.follow_transcript`, `views.transcript_text` (delete *"stays verbatim"* **and** narrow *"byte-identical to the stored text"* to records), `views.py`'s module docstring at `:8-11` (it claims four surfaces print the same bytes), the `transcripts` module docstring (*one* redaction gate covering records and stored lines), and the comment in `views._redacted` that passes a raw entry through unchanged.
- **Tests.** `FollowDeltaTest` in `test_orchestration_transcripts.py` (57 → 60): the first appended record renders the same line the window shows; a stored non-JSON line appended after the window renders `RAW not json at all`; a planted control with `redact_text` patched to identity reddens both. `test_orchestration_redaction.py` (44 → 46): the delta masks every closed key name; the `RAW` line is masked on the four surfaces that carry it and **the pane carries none** (`D-64`). A third class carries `C-2`/`C-3`: a rotation mid-follow renders the window and then the next live record **exactly once** (red today); a record appended between the window read and the offset seed renders exactly once; N appends across a rotation yield N rendered records. The harness appends on tick 1 and stops on tick 2, because `follow_transcript` sleeps before it reads.
- **Outcome.** `transcript --follow` streams a readable line per appended record instead of dying on the first one, and a secret is masked on every surface that prints a transcript line. **Preview.** `L1`'s commit; reproduce with a seeded transcript in a scratch workspace. **Test steps.** the two modules, then the full suite. **Expected.** both modules `OK` with the counts recorded at the commit, the full suite `OK (skipped=11)` (the pin is green after `L0`), and the red proof recorded from a scratch copy of `1aaa4e2`.
- **Acceptance.** `AC-05`…`AC-10`.

### 3.3 `L2` — the one `spec/` write

- **Contents, in document order.** (i) The corrected DEV clause replacing the operator's eleven-line block, keeping both of its substantive sentences (§6.1). (ii) The register section inserted after the `S1` record's closing `---`, before `## Part C` (§6.2). (iii) `R-A-10`'s single widened sentence, its members list and its check (§6.3). (iv) `R-A-01`(d), `R-A-02`'s sentence and check, `R-A-03`'s surface sentence (§6.4). (v) `R-A-05`'s discriminator against a fixed row and the `Status` row's namespace sentence (§6.3). (vi) `S1-24` (§6.3). (vii) `SE-2`'s disposition cell and `R-A-14`'s check branch (§6.5). (viii) The truthup cases and planted controls of `AC-11`…`AC-16`.
- **The `Status` row is corrected because the write makes it false**: it says *"this row names both namespaces"* while the file is about to carry three (`v1.x`, `S1-nn`, `DEV-nn`).
- **Outcome.** The DEV rule becomes a requirement a verifier can execute, and the file returns to one requirement per check marker. **Preview.** `L2`'s commit; the greps below are the preview. **Test steps.** `test_spec_truthup`, then the full suite. **Expected.** `test_spec_truthup` green **and** five planted controls red; the full suite reports exactly one failure, the pin.
- **Acceptance.** `AC-11`…`AC-17`. One `spec/` path in the commit; `grep -c '^\*\*R-A-'` → 14; the truthup `KEYWORD_RE` count → 14 (not `grep -o 'SHALL'`, which cannot see `MUST`/`SHOULD`/`MAY`); `grep -c '^\*Check:\*'` → 14; `grep -c '^| v1\.'` → 11; `grep -c '^\*\*DEV environment'` → 1; the DEV literal → 1; `grep -c '^## '` → 45; `delivery.spec_release('.')` → `v2.3.0`.

### 3.4 `L3` — the second re-pin, with the front-matter gate

- **Contents.** `PINNED_COMMIT` = the `L2` commit (never its own), `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` **together**, from the file; `FRONT_MATTER_FIELDS` declaring the `Environment` cell (`DEV`), the column-0 clause lead-ins by `Counter` equality, and per clause one required body phrase **that the withdrawn wording lacks** (a phrase the defective text already carries is refused as self-cancelling); `DECLARED_UNNUMBERED` declaring the register's heading by its own constant, so `DECLARED_HEADINGS` stays nine (the register has no section number, and `test_every_locator_resolves_by_section_number_and_prefix` would red two cases); the note's after-measurement.
- **Why a separate declaration.** `DECLARED_HEADINGS` keys on a section number and a title prefix; the front matter carries no heading at all, so the sha256 was the only control that noticed `1aaa4e2`. `Version` and `Date` are **not** declared: they churn and the sha256 covers them.
- **Outcome.** A later write cannot move the front matter, add or remove a clause, or delete the register, without a red case naming it. **Test steps.** `test_spec_blob_pin`, then the full suite. **Expected.** `Ran 27 … OK`; a planted `PROD` reddens the front-matter case; a `Version` bump reddens **only** the sha256; a planted deletion of the register heading reddens `DECLARED_UNNUMBERED`; the full suite `OK (skipped=11)`.
- **Acceptance.** `AC-18`, `AC-19`.

### 3.5 `L4` — the verdicts at the new blob

- **Contents.** The spec gate re-run at the `L2` blob and the `L3` commit; the ITSO verdict re-issued **at that blob and that commit**, naming all six sources of `agents/itso.md` §1 — NVD/CVE, GitHub Security Advisories, OSV, the CISA KEV catalogue, vendor advisories and EPSS — with URLs and UTC stamps, plus the §2 audit of the direct and transitive closure (`ruamel.yaml`, `pytest`, `requirements.lock`) with declared-versus-resolved drift. An unreachable source makes the verdict **`BLOCKED`**. `SE-1` is re-affirmed unchanged; `SE-2` reads expired in the authority and its re-issue is the operator's act (§8).
- **A `BLOCKED` verdict has a disposition** (`D-73`): it halts the pass at `L4`, is recorded in the note with the unreached source named, and no document presents the release as security-reviewed. It is not a withdrawal "with a note" and it is not consignable.
- **Outcome.** One record says which blob, which commit, which sources and which verdict. **Test steps.** `git grep -n 'GRANTED' -- docs/tasks docs/releases | grep -v WITHHELD`.
- **Acceptance.** `AC-22`.

### 3.6 `L5` — the record corrections

- **Contents.** `R-1` as a three-class sweep (live currency claim / dated record / standing disclaimer) with one template per class and an anchor on every surviving sentence; `R-2` narrowed to `closure:832` with `:959-962` left byte-unchanged and the reason stated; `R-3` rewritten site by site (`spec-blob-pin:141`, `:479-480`, `:492`, `:497-498`, and `acpgen-v2.3.0.md:655` corrected by a **new dated row**, never an edit of the old one); `R-4` two sentences; `R-5` the Mermaid node; `R-6` the graded rows plus the declared non-graded rows plus a `comm -3` command measured at `L6`; `R-7` the current figure with its commit; `R-8` the three release-document sentences — the review row to revision 3, both `:371` and `:394`, and the `5ce5d71..a0a9c41` measurement kept verbatim with `1aaa4e2` named as the later write; `R-9` one measured quote length; the review note's `§11.5` `C-1` paragraph banner-marked `SUPERSEDED at <commit> (blob <sha>/<lines>)`; the `RC-1`/`ID-1` rename at five sites; `DOC-2`'s corrections and keeps; `DOC-3` both forms; the pass's task note §3-§11 with its decision register and its consigned/bypassed register.
- **Outcome.** No live sentence in `docs/` states a fact the tree refutes, and every surviving "owed" line names a commit or a blob. **Test steps.** `AC-23`/`AC-24`, then the full suite.
- **Acceptance.** No `tests/`, `spec/`, `orchestration/`, `acpgen/` path in the commit; the suite count unmoved; `grep -c 'open until' docs/tasks/acpgen-v2.3.0-closure.md` → 0; the `comm` command prints nothing.

### 3.7 `L6` — the design record, the demo, the release document, the changelog

- **Contents.** The as-built `--follow` row names the entry point the shipped code calls (`render_text_lines` through the keep-raw reader), the `RAW` row carries the masked form and states that the pane does not render it while `D-64` is open, and a `test_design_checklist` case asserts both; `docs/design/demo/demo.py` compares **each surface against its own declared source** (the transcript against `transcripts.render`, `--follow` against `views.follow_transcript` over a window plus one appended record, the journal against `external.render_external_text`, and the pane against `monitor._tail_reset`'s render path or omitted from the equality), and `expected/13` is regenerated; `expected/00`-`11`, `15`, `16` stay byte-identical so no Part B golden moves under a claim that Part B was untouched; the release document gains five sentences in **existing** sections (§3.2 the operator-visible change, §5 the red/green pair, §6 the `SE-2` state and the register pointer with its empty state, §7 three limits, §9 two *not claimed*), never a `### 8.1` and never a copy of a register row; `CHANGELOG.md` gains one bullet appended to the **first** `### Fixed` (`:269`), `### Security` (`:402`) and `### Changed` (`:119`) of `[Unreleased]` — named by line at the base, because the file carries **17** `###` headings under five category names and "the five category headings" is not implementable — plus one dated line for `1aaa4e2`; `tests/test_release_docs.py` gains the four numeral cases, which redden on a scratch copy of `5857b3a` and green after the landing.
- **Outcome.** The demo's parity claim is true, and no document presents the pane as rendering a line it drops. **Preview.** `L6`'s commit and the demo's own printed summary. **Test steps.** `python docs/design/demo/demo.py`, then `test_design_checklist` and `test_release_docs`. **Expected.** demo exit 0, "four renderer surfaces" replaced by per-surface verdicts; `test_design_checklist` 32; `test_release_docs` green at its recorded count.
- **Acceptance.** `AC-25`, `AC-26`, `AC-31`.

### 3.8 `L7` — the `SE-2` re-issuance (conditional)

- **Gate.** Only if the operator re-issues `SE-2`. If the act precedes `L2`, its six fields are folded into `L2`'s single write (one blob, one re-pin, one verdict). If it arrives later, `L7` precedes `L5`, because it voids `L4`'s verdict.
- **Contents.** The new six fields in the authority, the release document and the closure note; `tests/test_spec_blob_pin.py` re-pinned to the `L7` blob; a verdict at the new blob.
- **Decline branch.** `SE-2` reads `EXPIRED — re-decision required` in all three carriers, no document presents it as live, and no `L7` is cut.
- **Outcome.** The accepted risk is either live on new terms or visibly expired. **Acceptance.** `AC-21`.

---

## 4. Acceptance checks

Every row names **the commit at which its expected value is measured**. `R` = what must redden. `base` = `5857b3a`; `L0`…`L7` = that landing's commit. A command without a file operand, or a value with no commit, is a defect in this table rather than a permission.

| Id | Check | Command | Expected (commit) | R |
| --- | --- | --- | --- | --- |
| `AC-01` | base reproduced | `git rev-parse HEAD`; `git status --porcelain`; `sha256sum spec/acpgen_and_monitor.spec` | `5857b3a`; 0 lines; `5364a72a…` (base) | a dirty tree or a moved blob at the start of any landing |
| `AC-02` | the base red is the pin | full suite | `Ran 1419 tests`, `FAILED (failures=1, skipped=11)`, id `…AuthorityBlobPinTests…` (base) | a second failing id |
| `AC-03` | `L0` re-pins and the pin turns green | `-m unittest test_spec_blob_pin`; `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| sha256sum`; full suite | `Ran 26 … OK`; `5364a72a…`; `OK (skipped=11)` (L0) | a constant naming a commit whose blob differs; a pin failure after `L0` |
| `AC-04` | the gate verdict exists at the blob | the note's §2 | refusal quoted, naming `5364a72a`/3251 and the three defects, with the words **never gated** (L0) | a verdict naming `ef668c20`, `9cbd867` or `6524cbf` |
| `AC-05` | `C-1` red before, green after | the delta case at a scratch copy of `1aaa4e2`, then at `L1` | `NameError: name 'render' is not defined`; then `OK` (1aaa4e2, L1) | a case that was never red; a `Traceback` at `L1` |
| `AC-06` | the delta renders one line per record | `-m unittest test_orchestration_transcripts.FollowDeltaTest` | `Ran 3 … OK`, the literal `14:10:43 <- session/update  AGENT …` (L1) | zero lines, or a line the window does not show |
| `AC-07` | `RAW` on the delta | the same class | `RAW not json at all`, one line (L1) | zero lines, or the line absent |
| `AC-08` | the mask precedes the clip | the same class at pads 180-199, three schemes | no `(sk-\|ghp_\|github_pat_)[A-Za-z0-9_-]{1,7}`; `***REDACTED***` above `MAX_TEXT` (L1) | any leaked character class |
| `AC-09` | four surfaces, secret absent, pane carries none | `-m unittest test_orchestration_redaction` | secret absent on pretty, `--follow`, MCP text and `--raw`; an explicit pane assertion (L1) | the secret on any surface; a five-surface parity claim |
| `AC-10` | the `C-2`/`C-3` checkpoint | the checkpoint cases | rotation → window again, then the next live record exactly once; append-between-window-and-seed exactly once; N ⇒ N (L1) | a silently dropped record; an offset seeded from a `.gz` size |
| `AC-11` | the spec budget | `grep -c '^\*\*R-A-' spec/acpgen_and_monitor.spec`; the truthup `KEYWORD_RE` count; `grep -c '^\*Check:\*' spec/acpgen_and_monitor.spec`; `grep -c '^| v1\.' spec/acpgen_and_monitor.spec` | `14`; `14`; `14`; `11` (L2) | any other value |
| `AC-12` | the register's shape | `grep -c '^## Post-implementation recommendation register (DEV consignment)$' spec/acpgen_and_monitor.spec`; the header row; `grep -c '^| DEV-' spec/acpgen_and_monitor.spec` | one heading; the nine declared cells; `0` (L2) | a data row at this landing; a six- or seven-cell header |
| `AC-13` | the write touches one path | `git diff --name-only <L2>^..<L2> -- spec/` | one path (L2) | a second `spec/` path |
| `AC-14` | `§11.2` is touched twice and only there | `git diff <L2>^..<L2> -- spec/acpgen_and_monitor.spec \| grep -cE '^[+-][^+-]'` restricted to `### 11.2`; `grep -c 'Residual scope\|Reopen trigger\|Expiry (UTC)'` on the same diff | `2`, both carrying `EXPIRED — re-decision required` or `while the row reads live`; `0` (L2) | a rewritten six-field row; a third `§11.2` line |
| `AC-15` | every change of the write is falsifiable | five planted controls on copies: `\| v1.18 \|`; a 16th `*Check:*`; `DEV-04` after `DEV-05`; an emptied `Owner`; the withdrawn `non-blocking by definition` restored | each reddens its named case (L2) | a change no case can see; a control the module cannot redden on |
| `AC-16` | the DEV clause and its counts | `grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec`; the literal; `grep -c '^## ' spec/acpgen_and_monitor.spec` | `1`; `1`; `45` (L2) | the literal counted twice (the defect this repairs) |
| `AC-17` | the severity scope | the clause text against `agents/itso.md` §3 and §5 | five consignable classes (informational, observation, warning, alert, low-with-plan) and five exclusions; the medium-with-proof sentence present; no `non-blocking by definition` (L2) | a Medium consignable without proof; a count that disagrees with the clause |
| `AC-18` | the re-pin at `L3` | `-m unittest test_spec_blob_pin`; `sha256sum`/`wc -l` | `Ran 27 … OK`; the constants equal the file (L3) | a sha moved without the line count |
| `AC-19` | the pin's new gates can redden | planted `PROD`; planted `Version` bump; planted register-heading deletion; the withdrawn phrase restored | front matter red; sha256 only; `DECLARED_UNNUMBERED` red; the phrase case red (L3) | a gate that cannot redden, or one that churns per release |
| `AC-20` | `SE-1`/`SE-2` field-wise equal | the three carriers' six-field rows; `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` | equal; `v2.3.0` (L6) | a carrier that diverges; a third carrier copy of a register row |
| `AC-21` | the `SE-2` state | `grep -c 'EXPIRED — re-decision required' spec/acpgen_and_monitor.spec`; the disposition cells of the three carriers; the `L7` branch | `2` (rule + state) in the authority, the same state in the three carriers at `L6`; or the re-issued fields at `L7` (L2, L6) | a six-field row rewritten; an acceptance presented as live after the event fired |
| `AC-22` | the verdicts | `git grep -n 'GRANTED' -- docs/tasks docs/releases \| grep -v WITHHELD \| wc -l`; the records' fields | `2`, one per blob and commit; blob + commit + interpreter + platform + umask + six sources; `BLOCKED` when a source was unreachable (L4) | a verdict naming a superseded blob; `GRANTED` with an unreached source |
| `AC-23` | the record sweep | `git grep -nE '\bowed\b' -- docs/tasks/acpgen-v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md docs/dependency-advisories.md`; `grep -c 'open until' docs/tasks/acpgen-v2.3.0-closure.md` | every hit dated, with a commit or a blob; `0` (L5) | a live present-tense "owed" |
| `AC-24` | no commit is ungraded | `comm -3 <(git rev-list 3fcf7ef..<L6>) <(graded SHAs, sorted)`; `git rev-list --count 3fcf7ef..<L6>` | no output; the count equals the rows (L6) | an ungraded commit; a row whose paths do not match `git show --name-only`; any numeral typed against `HEAD` |
| `AC-25` | the numerals | `-m unittest test_release_docs` | green after `L6`, red on a scratch copy of `5857b3a` (L6) | a bare count in a Mermaid node, a heading or a sentence without a commit |
| `AC-26` | the release document | the four `R-8`/`R-9` sites | revision 3; `:371` and `:394` scoped; the `a0a9c41` measurement kept with `1aaa4e2` named; one quote length (L5, L6) | a "revision 2"; "No red test remains" unscoped |
| `AC-27` | no collateral path | `git diff --name-only <base>..<L6>` ∩ `orchestration/(state\|control\|sandbox\|mcp\|external)\.py`, `acpgen/`, `achat/`, `tests/test_(orchestration_state\|orchestration_phase_migration\|acpgen_)` | empty (L6) | any hit |
| `AC-28` | every landing's file list is its diff | `git diff --name-only <landing>^..<landing>` per landing | equals the file list of §3 (each landing) | an undeclared path |
| `AC-29` | each landing's suite value is its own | full suite at each landing | base `FAILED (1)`; `L0`/`L1` `OK`; `L2` `FAILED (1, the pin)`; `L3`…`L6` `OK` (each landing, recorded) | a landing whose declared state another landing's contradicts |
| `AC-30` | every contribution is pinned | `grep -cE '^\| .*(TL\|AN\|TS\|IS\|PD\|AR\|DV\|DA\|DC\|SS)-[0-9]{2} '` on the contributions record; the ids cited by §5 and §7 | every cited id exists exactly once; every row carries a keyword and a check (this step) | a cited id that exists nowhere; a row with no check |
| `AC-31` | each demo surface is compared to its own source | `python docs/design/demo/demo.py`; `diff docs/design/demo/expected/<n>` for every `n` | exit 0; diff ⊆ {`13`} (L6) — `12` and `14` are byte-identical to each other today and may move only if `render` changes, which `L1` does not touch; no pane golden is added | a four-way equality claim; a duplicate surface; a fifth golden |
| `AC-32` | a documentation landing moves no count | `git show --name-only <L5>`; the suite before and after | no `tests/`, `spec/`, `orchestration/`, `acpgen/` path; the same `Ran N` (L5) | a count that moves on a docs-only commit |

Checks that cannot run on this host and are therefore **stated, not claimed**: POSIX `0700`/`0600` (`AC-33`, WSL-only), Tk rendering and the pane's appearance (`AC-34`, no display), a real ACP backend, Oracle/ODT/browser (`BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER` stand).

---

## 5. Decisions

Numbering continues from `D-54`. Each is `auto` under rule 6 with its determining authority cited, except the operator inputs and authorizations of §8.

| # | Decision | Basis |
| --- | --- | --- |
| **D-55** | **The base is `5857b3a`; `A1` is withdrawn.** The write replaces a **committed** paragraph; nothing is parked. The pass records three blobs and labels the middle one *never gated* | measured (`git rev-parse HEAD`; `git status --porcelain` → 0); `DC-01`, `AR-01`, `DV-02` |
| **D-56** | **`L0` (re-pin only) lands first**, then `L1`, then `L2`+`L3`+`L4` | attributability (`TL-04`); the sequencing rule of §3; `AR-11` |
| **D-57** | **The carrier is one unnumbered level-2 section with a nine-cell header row** (`ID / Part / Recommendation (as raised) / Owner / Acceptance check / Raised at / Reopen condition / Bound (UTC) / Disposition`), `Disposition` last so exactly one cell is ever edited | `AR-02`; `IS-03`; `AN-03`; `SS-02` |
| **D-58** | **One namespace per meaning**: register rows `DEV-nn` (both parts, part in the `Part` cell), designer artifacts `DES-01`…`DES-03`, finding ids `TL/AN/TS/IS/PD/AR/DV/DA/DC/SS-nn` per seat, and no landing identifier inside the authority | `AR-03`, `TL-07`; measured `grep -rn 'DEV-[AB]-'` → 0 |
| **D-59** | **The clause is narrowed by severity, keeping the operator's two sentences**, sourced to `agents/itso.md` §3 and §5; its standalone `*Check:*` is deleted and folded into `R-A-10`, restoring 14/14/14 | `IS-03`, `SS-03`, `TL-09`; `D-48`, `D-54` |
| **D-60** | **The register is append-only and no write is opened for a row alone.** The verdict fixes the row's text outside `spec/`; the next write any other reason requires transcribes it verbatim; the verdict at the resulting blob endorses or refuses the transcription and never re-words it; a correction is a new row | `AR-05`, `AR-15`: otherwise every consignment voids its own verdict |
| **D-61** | **`SE-1` is carried unchanged; the write records its own consequence** | `R-A-14` earlier event (b); `IS-05`, `AR-06` |
| **D-62** | **The mask is one edit site, before `clip()`**; `keep_raw` returns the line **masked**; `transcript --raw` prints masked and **unlabelled**; two gates stay; the leak is a 1–7 character class | `DV-01`…`DV-04`, `IS-04`; measured leak at pads 180-199 |
| **D-63** | **`C-2` and `C-3` are repaired in `L1`**, not recorded: the loop is already being rewritten, and a rotation or a seed race silently drops a record | `DA-02`, `DA-04`, `DV-05`; rule 2 (a restartability gap is not shipped open) |
| **D-64** | **The GUI pane's `RAW` parity is a named debt, and no sentence claims it**: `R-A-02`'s **sentence** is scoped to the four surfaces that carry the line, both GUI paths drop a stored non-JSON line, and the pane's fix is the next change to `monitor._tail_reset` | `AR-N1`, `PD-05`; rules 1 and 3 held together by scoping the claim |
| **D-65** | **`R-1`…`R-9` as restated in §3.6**: `R-2` narrowed, `R-3` enumerated site by site, `R-8` keeps its dated measurement, `R-9` added | `DC-01`…`DC-05`, `DC-09` |
| **D-66** | **`R-6` becomes graded rows plus declared non-graded rows plus a `comm -3` command measured at `L6`** | `DC-09`, `TS-04`: 23 commits at `5857b3a`, and the count moves with the plan's own commits |
| **D-67** | **One author per file, one committer per landing**; the pass gains `docs/tasks/acpgen-v2.3.0-dev-consignment.md` and the review append is not a landing | `DC-10` |
| **D-68** | **The release document carries a pointer, not a copy**: §6 names the authority's heading, its empty state and its disposition rule, and no register row appears in it | `DC-11`; `AC-20` |
| **D-69** | **Three legal forms for a test count** and four cases that redden on a bare one; no numeral is typed against a head | `D-53`, `DC-13`, `R-A-08`, `AR-08` |
| **D-70** | **`Q1` and `Q2` are `auto`**: `Q1` = fix `BLK-RAW-UNMASKED` in `L1` (`auto (recommended, itso)`); `Q2` = `9cbd867` stays where it is, is graded, and is never rewritten (`auto` — `AGENTS.md` "Git hygiene") | `IS-04`, `AR-06`; `AGENTS.md` branch rules |
| **D-71** | **The suite chain is base red → `L0` green → `L1` green → `L2` red → `L3` green**; a landing declares the state its own write produces | `TS-01`, `DV-06`: only a `spec/` write moves the blob |
| **D-72** | **Every acceptance row names its commit, carries its operand and states its planted control** | `TS-03`, `SS-01`, `SS-06` |
| **D-73** | **`SE-2`'s expired state lands in the row's disposition cell in all three carriers**, its six fields byte-identical, and `R-A-14`'s check branches on the state; a `BLOCKED` verdict halts the pass at `L4` | `AN-11`, `IS-01`, `AN-05`, `TL-06`; rule 4 (the specification is the truth) + rule 2; **`AR-13` dissent recorded**: the architect reads §11.2 as byte-frozen, and rule 4 resolves it |
| **D-74** | **`L7` is the re-issuance landing**, folded into `L2` or inserted before `L5`, with its own re-pin and verdict | `AN-12`, `AR-12`, `TL-05`, `IS-02` |
| **D-75** | **Every landing states a user outcome, a preview artifact, test steps and an expected result** | `AN-09`; `AGENTS.md` "Planning" |
| **D-76** | **Finding ids are namespaced per seat and every finding carries a keyword and one executable check**; the contributions record is rewritten in that shape | `TL-07`, `TS-03`: three of sixty-one rows had a check, five seats shared `AN-nn`, twelve cited ids existed nowhere |
| **D-77** | **The demo compares each surface to its own declared source**, and `expected/13` is regenerated from `views.follow_transcript`; `12` and `14` are byte-identical today and no pane golden is added | `PD-07`, `DA-01`: measured `diff expected/12 expected/13` → empty, `diff expected/12 expected/14` → empty |
| **D-78** | **The at-rest residue of `BLK-RAW-UNMASKED` is a reservation in rule 8's carrier** — the closure note's per-landing `Reservation` cell — with owner `developer`, a reopen condition and a bound before the DEV release is cut | `DA-03`, `DA-06`, `TL-08`; `agents/team_lead.md` rule 8 |
| **D-79** | **The `spec_specialist`'s plan consultation is its own contribution**, obtained at this review; its gate refusal is a verdict on the spec text and is recorded as such, not as a plan approval | `TL-01`, `SS-01`…`SS-09` |
| **D-80** | **`C-3` (the seed race) joins `L1`** beside `C-2` | `DV-05`, `DA-04`; one loop, one rewrite |

---

## 6. The texts this pass writes

The full wording of every quoted sentence is in the contributions record, [`acpgen-v2.3.0-dev-contributions.md`](acpgen-v2.3.0-dev-contributions.md), by seat and finding id. The five blocks a reviewer must read here are these.

### 6.1 The corrected DEV clause (replaces `1aaa4e2`'s block)

```text
**DEV environment — recommendations after implementation.** While the
`Environment` row above reads `DEV`, a recommendation the ITSO raises after the
implement pass is consigned for the next release and does not block the delivery
of the DEV release: it is recorded here with its wording, its owner and its
acceptance check, as one row of the `Post-implementation recommendation register`
section, in that row's `Part` cell, and in no increment row of the part it
concerns (Part A §13, Part B §16). The rule carves nothing out of the ITSO
zero-tolerance decision rules (`agents/itso.md` §3): a finding that is blocking
under those rules when the DEV verdict is issued still blocks the delivery, and
only a finding the ITSO records as an informational finding, an observation, a
warning or an alert (§5), or as low severity with an evidence-backed remediation
plan (§3), is consigned forward to the next release. A critical finding, a high
finding, a medium finding whose non-exploitability the ITSO has not demonstrated
with evidence, a CISA KEV entry and a finding whose severity the ITSO has not
recorded are never consigned, and each of them still blocks; a medium finding
whose non-exploitability the ITSO has demonstrated is resolved, not consigned.
```

Kept verbatim from the operator's text: the title, *"recorded here with its wording, its owner and its acceptance check"*, *"for the next release"*, *"The rule carves nothing out of the ITSO zero-tolerance decision rules (`agents/itso.md` §3)"*, and *"a finding that is blocking under those rules when the DEV verdict is issued still blocks the delivery"*. Changed: the carrier noun and its part qualification, the discriminator (severity, not date), the sourcing of the two grade lists, and the deletion of the `*Check:*` line whose own literal made it return 2. Withdrawn explicitly in `S1-24`: *"in the increment register of the part it concerns"*, because no increment row can hold a recommendation, and *"non-blocking by definition"*, because the grade set is `agents/itso.md`'s and not a definition. The block carries **no** uppercase RFC 2119 keyword and **no** `*Check:*`, so the file's 14/14 counts hold.

### 6.2 The register section

```text
## Post-implementation recommendation register (DEV consignment)

The one carrier for a recommendation consigned under the DEV clause of the
header table. Both parts share the section, and the `Part` column tells them
apart. A row's identifier is `DEV-nn`, one series for the whole file and never
reused, so no row collides with an increment identifier of §13 or of §16, with a
requirement id or with an `S1` item. The `Part` cell names the part whose text
the recommendation would amend. A row quotes the recommendation in the ITSO's own
words at the commit the row names, and is edited only in its disposition cell; a
correction is a new row that the older row's disposition names. The verdict fixes
that text outside this file; the next write any other reason requires transcribes
it verbatim, and the verdict at the resulting blob endorses the transcription or
refuses it - it never re-words it. No write is opened for a row alone. The
`Disposition` cell names the reopen condition while the row is open; once fixed
it names the requirement id, `S1` item or increment row that fixed it, because a
fixed item is never left reading as a live consignment. A row is disposed of
before the release that follows this DEV release is cut, and a row still open at
that cut is a blocking finding rather than a consigned recommendation. While
nothing is consigned the table carries its header row and no data row. This
section carries no requirement id and no acceptance check of its own: `R-A-10`
carries the obligation and its check.

| ID | Part | Recommendation (as raised) | Owner | Acceptance check | Raised at | Reopen condition | Bound (UTC) | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

Three constraints, each checked by `AC-11`/`AC-12`: no uppercase keyword (the file's keyword count stays 14, and `test_no_uppercase_keyword_lives_outside_a_requirement_item` compares keywords to `R-A-` items), no `*Check:*` substring, and no title starting with a declared pin prefix, so the **nine** numbered locators stay nine — the heading is asserted by its own `DECLARED_UNNUMBERED` constant at `L3`.

### 6.3 `R-A-10`'s one widened sentence, its members, and `S1-24`

`R-A-10` keeps **one** keyworded sentence carrying both regimes (a second `SHALL` would make the file's keyword count 15 and redden the parity case):

```text
**R-A-10 (the record's own rule).** Every edit that produces a revision of this
file, and every recommendation consigned under the DEV clause of the header
table, SHALL appear as exactly one record: an `S1` item naming the change and the
decision that authorized it, or a `DEV-nn` row of the `Post-implementation
recommendation register` section naming the recommendation's wording, its owner,
its acceptance check, its raised-at verdict, its reopen condition and its bound,
and edited only in its disposition cell.
```

Its members list gains the consignment record obligation, the append-only rule and the disposition rule; its check gains the marker range `1..24`, the anchored DEV clause count, the register's header row and `grep -c '^| DEV-' spec/acpgen_and_monitor.spec` → 0 at this landing.

`S1-24` records the write: the `Environment` row the corrected clause reads, the register as the one carrier, the mask norms of §16.8 and `R-A-03`, `R-A-02`'s scoped sentence, the `Status` row's three namespaces, the two withdrawn phrases, `SE-2`'s expired state at this blob, no new requirement id and no component bump.

### 6.4 The three mask norms

- **`R-A-01`(d)**: the `RAW` payload is the stored line **masked by the same filter, before the width fit** and never after it.
- **`R-A-02`'s sentence**: the first window and the delta after it render alike, through one renderer, on the pretty path, `--follow`, the MCP tool and `--raw`; the GUI live tail renders the same lines **except** a stored non-JSON line, which it drops while the named debt is open — so no sentence and no artifact may claim `RAW` parity across the pane.
- **`R-A-03`'s surface sentence**: the named surfaces are the pretty path, `--follow`, the MCP tool and `transcript --raw`; a stored non-JSON line is **one string value**, so the shape set is its gate, and the masked form is `***REDACTED***` in place of the matched secret, before clipping.

### 6.5 The `§11.2` minimal edit (`SE-2`'s state)

Two lines and no more, in `S1-24`'s landing:

1. `SE-2`'s **disposition** reads `EXPIRED — re-decision required` in the authority, and `L5`/`L6` write the same state into the release document and the closure note. Its six field rows stay **byte-identical** (`AC-14`: `grep -c 'Residual scope\|Reopen trigger\|Expiry (UTC)'` on the diff → 0).
2. `R-A-14`'s `*Check:*` branches on the row's state instead of predicating field-wise equality on *"while the row reads live"*: the sets and the six fields are equal in both states, and the state token is the one the earlier expiry event produces.

The architect's `AR-13` (leave `§11.2` byte-identical and record the state in the `L4` verdict only) is recorded as the dissent: rule 4 makes the specification the truth, `R-A-14` says the row **reads** `EXPIRED`, and a row that reads live after its earlier event fired is the presentation `agents/itso.md` §3 forbids.

---

## 7. Role register

Ten seats, each run read-only at this tree, each given its role id, the worktree, the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` first. **No role was unavailable.** One seat is a **no-impact** record with stated conditions, and it re-confirmed that verdict at `5857b3a`. Every other seat carries an adopted finding. Rule lines are collected in [`acpgen-v2.3.0-dev-contributions.md`](acpgen-v2.3.0-dev-contributions.md), namespaced per seat.

| Role | Verdict | What it settled in v15 | Disposition |
| --- | --- | --- | --- |
| `team_lead` | approve-with-changes | The `spec_specialist` plan consultation was missing and may not be replaced by its gate refusal; the ITSO's `WITHHELD` may not be recorded as approval; `A3`/`A5` are `auto`, so only two inputs and three authorizations reach the operator; `SE-2`'s re-issuance has no landing; `BLOCKED` has no disposition and `L4` named four of six sources; ids are reused and 58 rows carry no check; every residue needs rule 8's carrier | `D-57`, `D-58`, `D-70`, `D-73`…`D-79`, §8 |
| `analyst` | approve-with-changes, and the requirements gap it found is blocking | `D-61`/`AC-21` cannot both hold: `R-A-14` requires the row to **read** `EXPIRED`, so AN-10 is narrowed to forbid repair, not the state; the re-issuance act had no landing; each of seven landings needs an outcome | `D-73`…`D-75`, §2 |
| `tester` | reject as written, on text only | Three mutually exclusive suite states; the case ledger does not close; the acceptance table has no commit column and several rows have no operand; the commit count drifts with the plan's own commits; `AC-05`/`AC-25` need a named mechanism for their red run | `D-71`, `D-72`, `D-69`, `AC-05`…`AC-10` |
| `itso` | approve-with-changes, verdict **`WITHHELD`** at the new blob | The `C-1` disclosure premise is refuted (two gates); `BLK-RAW-UNMASKED` is Medium, blocking and not consignable, and its remedy leaves the stored file alone; the clause mis-stated §3 and its counts; `SE-2`'s carriers disagree at one blob; `AN-07` had no owning landing; `L4` must name six sources and a `BLOCKED` disposition | `D-62`, `D-73`, `D-78`, `AC-17`, `AC-21`, `AC-22` |
| `product_designer` | approve-with-changes; **impact present, no no-impact finding** | The `--follow` delta is a user-visible failure and needs a norm, not only a check; `§6.4` did not exist while `§3.3` cited it; ASCII-only was stated nowhere; the 80-column budget was unstated for the delta; `R-A-02`'s **sentence** claims the pane renders what it drops; the demo's pane is a duplicate of the transcript; design artifacts certify a parity the tree lacks | `D-64`, `D-77`, `L6`, `AC-31` |
| `architect` | approve-with-changes, sequencing rejected as written | The procedure's sentence is mis-quoted and must be restated as §3's rule; the re-issuance needs `L7`; the register's pin control must be an unnumbered assertion, not a tenth numbered locator; `D-60` and §6.2's sentence were incompatible; `§11.2` byte-frozen (`AR-13`, dissent recorded) | `D-56`, `D-58`, `D-60`, `D-74`, `D-73` (dissent) |
| `developer` | approve-with-changes, `L1` incomplete as written | The import block must gain `render_text_lines`; the leak is a 1–7 character class; `--raw`'s byte-identity promise must be narrowed to records; the mixed-blob invariant must be stated and planted; `C-2` cannot hold an identity the reader does not return, and `C-3` is a second drop; the case ledger does not close | `D-62`, `D-63`, `D-80`, §3.2 |
| `dba_dwh_specialist` | approve-with-changes, **no impact in its dimension** with two conditions | No `state.py`, `acpgen/`, migration fixture or Part B byte is touched (`AC-27`); the one golden surface reached is the demo tree, and only `expected/13` may move (`12`, `14`, `15`, `16`, `00`-`11` unaffected, measured); `C-2`'s cross-type offset and `C-3`'s seed race are closed by `D-63`; the at-rest residue becomes a reservation in the closure note's `Reservation` cell | `D-63`, `D-77`, `D-78`, `AC-10`, `AC-27`, `L6` |
| `documentalist` | approve-with-changes | `R-8` keeps its dated measurement and names `1aaa4e2`; `R-3` is site by site and `acpgen-v2.3.0.md:655` is a new dated row; `R-2`'s expectation must be scoped to its own file; `R-6`'s range end is a commit; `R-9`; `DOC-2`/`DOC-3` targets do not exist as written; the `CHANGELOG` has 17 `###` headings under five names | `D-65`…`D-69`, `L5`, `L6` |
| `spec_specialist` | **not approved** as the spec-write author | The write's texts were incomplete (`§6.4`–`§6.6` absent); the consignment obligation has no keyworded bearer unless `R-A-10`'s one `SHALL` is widened; the clause misquotes its authority and its part-relative section; the heading count and the locator set must be chosen, not both; `AC-11`'s keyword probe is blind; `AC-15`'s controls are unfalsifiable without a document-wide marker case; truthup must change at `:482`, `:484` and `AMENDED_BLOCKS` | `D-59`, `D-58`, `§6`, `AC-11`…`AC-19` |

**Required-role gaps: none**, now that `spec_specialist` has a plan consultation of its own. Every role the request names delivered a contribution, and every contribution carries at least one adopted finding.

---

## 8. What the operator decides or authorizes

**Two inputs** the plan cannot supply, and it types no guess for either:

1. **`SE-2`'s re-issuance — content.** `R-A-14`'s reopen trigger says a re-issued `SE-2` needs a new operator decision, and `agents/itso.md` §5 requires the primary thread's explicit, documented, time-bound approval. The six fields are the operator's; the ceiling may not be lengthened (`2027-03-06T00:00:00Z`). Declining determines the alternative by rule: all three carriers read `EXPIRED — re-decision required`, no document presents `SE-2` as live, and no `L7` is cut.
2. **The `L4` advisory consultation — reachability.** The verdict must name all six sources of `agents/itso.md` §1 with UTC stamps. If the landing session has no reachable network, the verdict is **`BLOCKED`** and the pass halts at `L4`; that is a delivery outcome, not a formality.

**Three authorizations**, each with its cost stated:

- **A2 — replace `1aaa4e2`'s committed clause with §6.1**: keeps both of its substantive sentences, and changes the carrier, the discriminator, the sourcing and the check.
- **A4 — accept that `1aaa4e2` landed ungated and unpinned**, and that `L0` restores the invariant rather than removing the text; the commit is **graded as `O1`**, never rewritten (a published commit on a shared branch is not force-pushed). A security exception, so it needs a recorded owner, a bound and an expiry.
- **A6 — authorize the conditional `L7`** as a second `spec/` write with its own re-pin and verdict, should the re-issuance arrive after `L2`.

**Not authorized by this plan:** the merge into the default branch, the `v2.3.0` branch or tag, any `spec/` write beyond `L2` and `L7`, any second component or `Version` bump, any fix outside `L0`…`L7`, and any claim that a `BLK-*`, `NT-*` or `DB-*` code is closed.

`A3` (the front-matter pin) and `A5` (the GUI pane's debt) are **not** operator questions: both are `auto` under rules 1 and 6, recorded as `D-50` and `D-64`.

---

## 9. Gaps, debts and what the record must keep apart

| Item | State after this pass |
| --- | --- |
| `BLK-RAW-UNMASKED` | closed **at the four surfaces it names**, **open at rest**: no `.jsonl` and no `.gz` is rewritten, the only at-rest control is `0600`, unmeasurable on this host, and the residue is a reservation in rule 8's carrier (`D-78`) |
| `BLK-PIN-PREAMBLE` | closed by `FRONT_MATTER_FIELDS` at heading granularity plus `DECLARED_UNNUMBERED`; the sha256 remains the control of record |
| the GUI `RAW` parity | open, named debt (`D-64`), owner `developer`, reopen: the next change to `monitor._tail_reset` |
| `C-2`/`C-3` | closed by `D-63`; the archive-versus-live offset hazard and the seed race are stated where the code was |
| `SE-2` | `EXPIRED — re-decision required` in the three carriers at `L6`; re-issued at `L7` or visibly expired |
| `SE-1` | carried unchanged, three carriers field-wise equal |
| the ITSO verdict | `ef668c20`/3237 is **void** for every later blob; the shipped verdict is `L4`'s, and `BLOCKED` halts |
| `DB-02`, `DB-08`, `DB-12`, `DB-13`, `DB-15`, `DB-16`, `DB-18` | untouched; a governance write closes no data debt |
| `NT-PARTA-SUITE`, `NT-PARTA-PRESENT`, `NT-PARTA-GUARD`, `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-POSIX-FIXTURE`, `BLK-TTY-INTERACTIVE` | open, unchanged, and named in the record so no landing implies otherwise |
| the foreign landings (`9cbd867`, `a29e591`, `6585a3c`, `514a9a1`, `918f1cb`, `81b1381`) and this step's (`5857b3a`) | another task's or this step's; graded with their kind, never rewritten, never claimed |

---

## Appendix A — the operator's clause, verbatim from `1aaa4e2`

Quoted so `L2`'s diff can be read against the text it replaces. It is a quotation, not a parked copy: the text is committed, and `L2` replaces it in place.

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

Measured as it stands at `5857b3a`: the check returns **2**; the carrier it names holds no such row in either part; the file's check-marker count is **15** against 14 requirements; the pin is red; and no `S1` item records the revision.
