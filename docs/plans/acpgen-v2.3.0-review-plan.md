# Proposed plan — the pass-5 closure row and the DEV-environment rule (revision v16)

| Key | Value |
| --- | --- |
| Revision | **v16.** The plan-review return, prepared read-only. It supersedes v15 (this file) on the base, on the `SE-2` carrier, on the mask's shape boundary, on the `L1` resolution seam, on the case ledger, on the acceptance table and on the operator set; every correction is traced in §0, and each surviving v15 clause is named where it stands. Revision v12 ([closure plan](acpgen-v2.3.0-closure-plan.md)) stays unedited as the record |
| Base | **`78edab3`** (`git rev-parse HEAD`, `git status --porcelain` → 0 lines), branch `task/acpgen-v2.3.0`. v15's base was `5857b3a` (`78edab3` is a docs-only commit on top of it). Every value below names the commit it was measured at, and no numeral is typed against a head a later commit moves |
| Authority blob | on disk and at `78edab3`: `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines. Pinned at `tests/test_spec_blob_pin.py:82-84`: `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237** at `PINNED_COMMIT` `5ce5d71`. `spec/monitoring.spec`: `8140ed22…` / **127**, unmoved |
| Scope | Close the pass-5 blocking set (the code defects `C-1`…`C-3`, the mask defects `BLK-RAW-UNMASKED`, `IS-10` and the external `--raw` branch, the build-requirement floor `IS-09`, the record defects `R-1`…`R-9`), and land the operator's DEV-environment rule so that it is executable, recordable, severity-scoped and consistent with `agents/itso.md` §3 and §5 |
| Operator set | one approval (this plan) plus **two acceptances that are the operator's by rule** (§8): the at-rest residue's time-bound risk acceptance, and `SE-2`'s re-issuance as a precondition of the DEV release cut. No other operator act survives; `A2`, `A4` and `A6` are `auto` or withdrawn (§5, `D-86`…`D-88`) |
| Mode | read-only. The only files this step writes are this plan, its contributions record and one `CHANGELOG.md` bullet under `[Unreleased]` / `### Added` |

---

## 0. Revision history

**v16 (this document)** — the second review return, re-measured at `78edab3` after ten read-only consultations (waves of four and six, §7). In order:

1. **The base moved and every typed numeral with it** (`TL-13`, `TS-07`, `DC2-04`, `DV-17`). `git rev-list --count 3fcf7ef..HEAD` → **25**; `CHANGELOG.md`'s first `### Added`/`### Changed`/`### Fixed`/`### Security` are `:9`/`:130`/`:288`/`:421` at `78edab3` against `:9`/`:119`/`:269`/`:402` at `5857b3a`. A `CHANGELOG` anchor is now given by heading text plus the line measured at the base, never by a bare line (`D-90`).
2. **`SE-2`'s state had no carrier, and v15's carrier would have stayed red for four landings** (`AN-16`, `TS-12`, `SS-17`, `AR-17`, `DV-14`, `DA-11`). The six field rows carry no `Disposition` row in any of the three carriers, `tests/test_release_docs.py:90-101` compares them field-wise, and a seventh row is invisible to `field_table` (`:70-78`). The state is now **one keyword-free prose line below `SE-2`'s table**, identical in the authority (`L2`) and in the two documents that carry it (`L5`, `L6`), with a case in each of the two modules that own it (`D-82`).
3. **The stated fix for shape 8 over-masks the repository's own prose** (`DV-11`). Dropping `_PREFIXED`'s leading `\b` masks eleven ordinary tokens on this tree (`sk-accepted`, `sk-branches-and-releases`, …) and turns `the risk-accepted row` into `the ri***REDACTED*** row`. The adopted shape drops the anchor **and** requires the body to carry an upper-case letter or a digit, and it is a `spec/` change (shape 8's line), so it rides `L2` and not only `L1` (`D-83`).
4. **The mask-then-clip order falsifies the authority's own `RAW` label row** (`DV-12`). `spec:531` reads `RAW <clipped text>` and `tests/test_spec_truthup.py:342-345` asserts that literal, so `L2` amends the row and its case in the same commit (`D-83`).
5. **Two more surfaces print a stored line in the clear, and one of them bypasses every renderer** (`IS-15`, `DV-10`, `PD-13`). `external.py:255` inherits the `raw_line` fix; `external.py:298` returns `record["raw"]` for `transcript --raw --external` and inherits nothing. The surface list is now stated once, as seven names, in `R-A-03`'s sentence, and `R-A-02` cites it (`D-84`).
6. **`L1`'s reader change would break the GUI tail in a file no landing may edit** (`DA-09`, `DV-09`). A 4-tuple from `read_transcript_from` raises `too many values to unpack` at `monitor.py:454` and reddens three existing cases. `L1` therefore keeps the arity and adds `transcripts.resolve_backing(path)`, which `views.follow_transcript` holds across the window read and the offset seed (`D-85`).
7. **The `C-2` remedy re-created `C-2`** (`DA-10`, `DV-09`): rotation truncates in place, so the inode never changes and only the size test fires, while `read_transcript_details` falls back to the newest `.gz` — a compressed-byte offset. The window and the seed are now read from the live path alone, by `lstat`, and the identity test is a second guard behind the size test (`D-85`).
8. **The build requirement admits four advisories and sits in no lock** (`IS-09`, `AR-19`, `DA-13`, `DV-13`): `L1b` raises `setuptools`'s floor, updates the one case that asserts the literal, declares the hash state it can and cannot reach offline, and amends the note that records the opposite decision (`D-89`).
9. **A second plan writes the same eleven lines** (`TL-14`, `AR-16`, `DC2-05`, `SS-21`). `docs/plans/achat-web-cli-plan.md:161` replaces `spec/acpgen_and_monitor.spec:10-20` — the clause this plan corrects — and plans a numbered consignment carrier, a 15/15/15 budget and the same `test_spec_truthup.py` range. §3.0 rules the order (this plan first), lists the second writer's re-derivation obligations, and states the collapse if the order loses (`D-81`).
10. **The two vacuous checks, three false mechanisms and the case ledger are replaced** (`TS-10`…`TS-20`, `TL-15`, `DV-15`, `DV-16`, `DA-08`, `DA-12`): `AC-27` is a `grep -E` over `git diff --name-only`; `AC-30` matches backticked ids; `AC-22` probes a file that does not exist at `L3`; `AC-31` is a name-only diff over `docs/design/demo/expected/`; the leak window is per scheme; every red proof names the module transplanted and the tail observed.
11. **Every landing now carries the five markers** (`AN-18`): Outcome, Preview, Test steps, Expected, Limits — with `L1`'s preview a `build/previews/l1/` transcript and its command, not prose.
12. **The record texts are corrected at their measured sites** (`DC2-01`…`DC2-09`, `R-1`…`R-9`): the release document's `:13` verdict sentence, `spec-blob-pin.md:87`'s heading count, the `SE-1` quote's one measured length, the third blob no document names, and the `AC-nn` qualification the authority's own `*Check:*` lines need (`D-91`, `D-92`).
13. **`spec_specialist` returns a verdict in the required vocabulary** (`TL-16`): v15's "not approved as the spec-write author" was outside the five tokens; the role-assignment objection is a finding (`SS-10`…`SS-23`), and the verdict is `approve-with-changes`.
14. **The operator set is cut to two acceptances** (`TL-10`…`TL-12`): `A2` is `auto (recommended, spec_specialist)`, `A4` is `auto` (the standing blob-pin rule plus `AGENTS.md` "Git hygiene"), `A6` is withdrawn for having no object at approval, the `L4` reachability question is replaced by a measured matrix (`TL-11`), and the at-rest residue becomes `A7` — the operator's time-bound risk acceptance, which no reservation can substitute (`IS-11`, `TL-19`, `D-78`).

- **v15** — the plan-review return at `5857b3a`. Superseded on the base, the `SE-2` carrier, the mask shape, the `L1` seam, the ledger, the acceptance table and the operator set; its decision substance stands where v16 does not touch it.
- **v14** — the nine-seat return at `6585a3c`. Superseded on the suite chain, the acceptance table, the `SE-2` landing and the role register.
- **v13** — the seven-follow-up return at `9cbd867`, with `A1` parking an uncommitted authority write. Superseded on the base.
- **v12** ([closure plan](acpgen-v2.3.0-closure-plan.md)) — the run-entry-phase landing. Kept unedited as the record.
- **v11 and earlier** — superseded; their line numbers and hashes are not citable.

---

## 1. Baseline, measured at `78edab3`

### 1.1 The tree, and the three blobs it has carried

| Measurement | Command | Value |
| --- | --- | --- |
| Head | `git rev-parse HEAD` | `78edab3` (parent `ffcda51`) |
| Worktree | `git status --porcelain` | 0 lines |
| Authority, on disk | `sha256sum spec/acpgen_and_monitor.spec`; `wc -l spec/acpgen_and_monitor.spec` | `5364a72a…` / **3251** |
| Authority, pinned | `tests/test_spec_blob_pin.py:82-84` | `ef668c20…` / **3237** at `PINNED_COMMIT` `5ce5d71` |
| Component spec | `sha256sum spec/monitoring.spec`; `wc -l spec/monitoring.spec` | `8140ed22…` / 127 |
| Full suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests`, `FAILED (failures=1, skipped=11)`, exit 1 |
| The one failure | the same run | `test_spec_blob_pin.AuthorityBlobPinTests.test_the_authority_blob_is_the_pinned_blob`: `'5364a72a…' != 'ef668c20…'` |
| Commits in the record's range | `git rev-list --count 3fcf7ef..78edab3` | **25** |
| What `78edab3` wrote | `git diff --name-only 5857b3a..78edab3` | `CHANGELOG.md`, `docs/plans/achat-web-cli-plan.md`, `docs/plans/achat-web-cli-contributions.md`, and this plan with its record |

Three blobs, and the middle one is the hole this plan repairs:

| Blob | Lines | Where | State |
| --- | --- | --- | --- |
| `ef668c20…` | 3237 | `5ce5d71` — the blob the ITSO verdict was granted at (`6639bbf`, recorded at `4196d37`) | **void for every later blob**: no earlier verdict carries over (`AGENTS.md`, standing blob-pin rule) |
| `5364a72a…` | 3251 | `1aaa4e2` — the operator's `Environment` row and DEV clause, 14 insertions, one path | **never gated, never pinned, named in no document**: `git grep -c '5364a72a' -- docs ':!docs/plans'` → 0 |
| the `L2` blob | measured at `L2` | this pass's own write | the one the verdict must be issued at, in `L4` |

The tree is red before this plan runs, and the red is attributable: the constants name `5ce5d71`'s blob and the tree carries `1aaa4e2`'s.

### 1.2 The code and record defects the pass closes

| Id | Class | Measured evidence at `78edab3` |
| --- | --- | --- |
| `C-1` | code, blocking | `views.py:249` calls `render(new_records, width=width)`; the import block at `:17-20` carries `render_stream` and not `render` or `render_text_lines`. Driven with one append on the first poll tick, `follow_transcript` prints the window and raises `NameError: name 'render' is not defined` out of `:249`; `__main__.py` does not catch it. `transcripts.render_text_lines` (`:1061`) has **zero callers**, so the fix is also a dead-code removal |
| `C-2` | code, blocking | the truncation branch re-seeds from `backing_file(check_transcript_path(path)).stat().st_size` (`views.py:238`), which for a rotated attempt is the `.gz` **compressed** length. Measured: an empty live file with a 212-byte `1.jsonl.gz` seeds 212 against a live file of 1098 bytes, and the record appended between them is never printed |
| `C-3` | code, blocking | the loop reads the window at `views.py:217` and seeds the offset at `:228`, so a record appended **between** them prints zero times, with no exception and no truncation |
| `BLK-RAW-UNMASKED` | security, Medium, blocking | `transcripts.raw_line()` is `f"RAW {clip(text) or MISSING}"` (`transcripts.py:1017`); a stored non-JSON line prints verbatim on pretty mode, `--follow`, the MCP tool, the GUI delta and `transcript --raw`, while `redact_text` of the same string returns the masked form. It violates `R-A-03` **already in force** (`spec:1562-1567`), so the fix restores conformance and legislates nothing (`IS-19`) |
| `IS-10` | security, blocking | shape 8 is anchored at `transcripts.py:252` with `\b`, so a provider key glued to a word character is never masked: `redact_text('padsk-' + 'A'*20)` is unchanged while `'ask-sk-…'` is masked. Only `size < offset` fires on rotation, so the glue leak is position-independent |
| `DV-10` | security, blocking | `external.py:298` returns `record["raw"]` verbatim for `transcript --raw --external`: a seventh surface the `raw_line` fix does not reach, because the journal is not written by `TranscriptWriter` and `--raw` bypasses every renderer |
| `IS-09` | security, blocking | `pyproject.toml:2` is `requires = ["setuptools>=68"]`; that range admits CVE-2024-6345 (NVD 8.8, fixed 70.0.0), CVE-2025-47273 (fixed 78.1.1), CVE-2026-59890 (fixed 83.0.0) and `GHSA-xmj3-9gf7-h52w` (fixed 84.1.0). `grep -n setuptools requirements.lock requirements-db.lock` → no hit, and `tests/test_acpgen_packaging.py:212` asserts the literal |
| `R-1`…`R-9` | record, blocking | the review's pass-5 set plus the release-document currencies (`R-8`) and the quote-length disagreement (`R-9`: `506` at `review:1553`, `491` at `closure:698`, measured **492** by strip-`> `-and-join) |
| `DC2-01`…`DC2-09` | record, blocking | no document names the blob the tree carries (0 hits for `5364a72a` in `docs/`); `spec-blob-pin.md:87` says "Eight headings" where nine are declared; the release document's `:13` claims a granted verdict "at the blob this version ships"; `AC-nn` is minted three times with three meanings |

`C-1` is **not** a disclosure: `read_lines_from` re-serialises each parsed record through `redact(json.loads(line))` (`transcripts.py:613`) and `_render_record` redacts again (`:991`), so the delta never carried an un-masked record. Its remedy is right for the two reasons the review missed — a dead code path, and a `RAW` parity gap.

### 1.3 What the DEV clause breaks as it sits

| # | Defect | Measurement |
| --- | --- | --- |
| 1 | its own check cannot pass | `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` → **2** (`:10` title, `:20` the check line), not the declared 1 |
| 2 | the named carrier cannot hold a row | Part A §13 is keyed by `v1.x` under `R-A-05` (`grep -c '^| v1\.'` → 11, and the truthup case pins the ordered list); Part B §16 has no status column (`S1-21`); and "§13" is part-relative, so in Part B it names *Connections and secrets* |
| 3 | it breaks the file's normative budget | `grep -c '^\*\*R-A-'` → 14, `KEYWORD_RE` hits → 14, `grep -c '^\*Check:\*'` → **15** |
| 4 | it classifies findings by **date**, not severity | *"every ITSO recommendation raised after the implement pass"* would consign a Medium finding, which `agents/itso.md` §3 forbids |
| 5 | it has no disposition, no reopen condition and no bound | a consignment that never closes is indistinguishable from a dropped finding (`agents/team_lead.md` rules 7(b)/8) |
| 6 | it landed as a revision with no `S1` item | `R-A-10` requires exactly one; `grep -cE '^[0-9]+\. \*\*S1-'` → **23** |
| 7 | it omits the three requirements a consignment must carry | `agents/itso.md` §5 requires supporting evidence, impact analysis and recommended actions; the clause names none, and the first register design had no cell for them |
| 8 | it is silent on what happens when the `Environment` row leaves `DEV` | the authorising condition disappears and the rows become unaccepted findings with nothing saying so (`IS-14`) |

### 1.4 The count ledger, per module, measured at `78edab3`

| Module | Cases | State |
| --- | --- | --- |
| `test_orchestration_transcripts` | 57 | OK |
| `test_orchestration_redaction` | 44 | OK |
| `test_orchestration_monitor_follow` | 8 | OK |
| `test_spec_truthup` | 43 | **OK — with the operator's defective clause in the file**: the front matter is in no counted block |
| `test_spec_blob_pin` | 26 | **FAILED (failures=1)** |
| `test_release_docs` | 19 | OK |
| `test_design_checklist` | 31 | OK |
| `test_design_asbuilt` | 23 | OK |
| discovery | **1419** | `FAILED (failures=1, skipped=11)` |

Per-landing deltas are **measured at the landing and never typed ahead** (`D-69`); the table above is the base, not a prediction. Each landing states its module's count as base plus the case ids it adds (`DV-15`).

### 1.5 The cross-plan collision

`docs/plans/achat-web-cli-plan.md`, committed at `78edab3`, plans a write to the same file: its hunk A replaces `spec/acpgen_and_monitor.spec:10-20` — exactly the DEV clause this plan corrects — and it plans a 15th requirement `R-A-15`, a numbered `### 11.3 Consigned recommendations (DEV — R-A-15)` carrier, a 15/15/15 budget and a `tests/test_spec_truthup.py:464` change from `range(1, 15)` to `range(1, 16)`. Its carrier also says a row "is edited only in its disposition cell" while its field list has no `Disposition` row — the defect `AN-16` found here. Three files are claimed by both: the authority, `tests/test_spec_truthup.py`, and the first `### Changed` block of `CHANGELOG.md`. §3.0 rules the order and states what the second writer owes.

### 1.6 What this plan does not claim

No Part A §12 test count, pass rate or "all green" (`R-A-08`, `NT-PARTA-SUITE`); no POSIX at-rest permission result (`os.umask(0o022)` → `0o0` on this host); no Tk rendering, no MCP stdio session, no real ACP backend, no Oracle, ODT or browser evidence; and no advisory verdict — the `L4` consultation is issued at `L4` and is `BLOCKED` while any of the six sources is unreachable (`IS-08`). Every record this pass writes carries the sentence: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real Tk rendering, a real ACP backend process and Oracle/ODT/browser execution are not verified on this host, and nothing below asserts them."*

---

## 2. Scope

The request is the whole of `spec/acpgen_and_monitor.spec` (3251 lines, `5364a72a…`), delivered as a DEV release. **This plan narrows it to the pass-5 closure row and the DEV-environment rule, and it declines the rest of the request explicitly**, so a reviewer can hold the line:

**In scope, and nothing else:**

1. `L0` — the re-pin to `1aaa4e2`'s blob, with its record and the gate verdict re-issued at it.
2. `L1` — `C-1`, `C-2`, `C-3`, `BLK-RAW-UNMASKED`, `IS-10`'s detector and `DV-10`'s external `--raw` branch, in `orchestration/transcripts.py`, `orchestration/views.py`, `orchestration/external.py` and two test modules.
3. `L1b` — the build-requirement floor (`IS-09`) in `pyproject.toml`, its one asserting case, a declared hash carrier and the note that records the opposite decision.
4. `L2` — the one unconditional `spec/` write: the corrected DEV clause, the register carrier, the widened `R-A-10` sentence, the mask norms (`R-A-01`(d), `R-A-02`, `R-A-03`, shape 8), the `§11.2` prose item (`SE-2`'s state and the security clause set), `S1-24` with the retroactive `S1-25`, and the truthup cases that make each change falsifiable.
5. `L3` — the second re-pin, with the front-matter gate, `DECLARED_UNNUMBERED` and the note's after-measurement.
6. `L4` — the spec-gate verdict and the ITSO verdict re-issued **at the post-`L3` blob**, with the six-source matrix and the at-rest residue's §3 disposition.
7. `L5` — the record corrections `R-1`…`R-9` and `DC2-01`…`DC2-09`, the per-landing tables, the advisories, the review note's banner mark, and the pass's own task note.
8. `L6` — the design record, the demo's per-surface comparison, the release document sections, the `CHANGELOG` entries and the numeral-control cases.
9. `L7` — **conditional** on the operator's `SE-2` re-issuance: the new six fields, its own re-pin and a verdict at the new blob.

**Out of scope, and named so a reviewer can hold the line:**

- **Part A §12's test suite** (`NT-PARTA-SUITE`, `NT-PARTA-PRESENT`, `NT-PARTA-GUARD`): the case list is normative for a future suite and evidence for nothing today. Every suite figure this pass records counts the `tests/` tree and **never** a Part A §12 count (`R-A-08`).
- **Part A §16.6's L5 rows, §16.11's sorting and backend scope, and Part B**: no landing names one of those paths, and `AC-27` proves the negative over the pass's own range.
- **Part A §20 (the loopback GUI) and Part C**: untouched.
- **Any `spec/` write beyond `L2`'s one commit and the conditional `L7`.** A third write is a third blob, a third re-pin and a third verdict.
- **Any repair inside `### 11.2 Run entry phase`** other than the one prose item and `R-A-14`'s check branch; the six `SE-2` field rows and the six `SE-1` field rows stay byte-identical.
- **The six non-blocking findings of review §11.6**, and the data debts `DB-02`…`DB-18` (a governance write closes no data debt; `DB-04` has no carrier but `SE-2` residual (8), and §9 says so).
- **The GUI's `RAW` parity** (`D-64`): a named debt with an owner, five reopen seams and a bound, not this row.
- **Any merge, push, version branch or tag.** That is `AGENTS.md`'s integration procedure and the operator's authorization.
- **A 15th requirement id, a 15th uppercase keyword, a 15th check marker, a new `v1.x` row, a component bump or a `Version` bump** — unless the `achat` plan lands first, in which case §3.0's collapse applies and the counts are re-derived, never re-typed.

---

## 3. Task order and ownership

Order, each arrow a hard gate: `L0` → `L1` → `L1b` → `L2` → `L3` → `L4` → `L5` → `L6`, with `L7` folded into `L2` or inserted **before `L5`** if the operator's act lands after `L2`.

### 3.0 Serialization, authorship and the second writer

**The sequencing rule, stated once.** No commit that writes under `spec/` may be created while no verdict exists at the blob the previous write produced. A re-pin commit and a verdict commit **may** both intervene between a write and the next write; neither writes under `spec/`; the re-pin's `PINNED_COMMIT` names the commit that **carries** the write, never its own; and delivery `HEAD`'s blob equals the verdict's blob.

**Cross-plan order (architect ruling, rule 1).** This plan's `L2` lands **before** `docs/plans/achat-web-cli-plan.md`'s `I0b`. The second writer then owes, from its own blob: the requirement/keyword/`*Check:*` counts, the requirement-id range, the `S1` marker range **plus one item** for its own revision (`R-A-10` as widened), the pin module's case count and `PINNED_COMMIT`, the `## ` heading count, a CHANGELOG anchor by heading, and a re-issued ITSO verdict at the new blob. Its write must not delete the DEV clause, must not open a second consignment carrier (its rows enter the landed section), and must not re-use a `DEV-nn` id.

**If the order loses** — `achat` lands `I0b` first — v16 **adopts** that carrier instead of creating the unnumbered section: `R-A-15` stays as the item, the rows enter `### 11.3`, its seven-field table gains the `Disposition` cell its own prose already assumes, `DECLARED_UNNUMBERED` is **not** introduced (a constant with no entry has nothing for a plant to redden), the locator joins `DECLARED_HEADINGS` as a tenth row, and `AC-11`'s counts become 15/15/15 measured at `L2`. That collapse is stated once here and is not a decision left open.

**Authorship and committer.** One role **authors** each file across the pass; one **committer** commits each landing. A landing may carry several files with different authors only when no file has two authors; the landing's acceptance has one owner.

| Landing | Owner | Files (author) | Depends on | Review gate |
| --- | --- | --- | --- | --- |
| `L0` | `developer` | `tests/test_spec_blob_pin.py` (developer); `docs/tasks/acpgen-v2.3.0-dev-consignment.md` §1-§2, new (documentalist) | — | `tester`; the gate verdict text supplied by `spec_specialist` |
| `L1` | `developer` | `orchestration/transcripts.py`, `orchestration/views.py`, `orchestration/external.py`, `tests/test_orchestration_transcripts.py`, `tests/test_orchestration_redaction.py` (all developer) | `L0` | `tester` + `itso` (the mask is a security control) |
| `L1b` | `developer` | `pyproject.toml`, a new hash-pinned build lock, `tests/test_acpgen_packaging.py`, `docs/dependency-advisories.md`, `docs/tasks/dependency-lock.md`, `docs/tasks/achat-monitoring.md` (all developer) | `L1` | `itso` (supply chain) + `tester` |
| `L2` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py` (both spec_specialist) | `L1b` | spec gate re-run; `architect` for the carrier; `itso` for the severity scope, the `SE-2` state and shape 8 |
| `L3` | `developer` | `tests/test_spec_blob_pin.py` (developer); the note's §2 after-measurement (documentalist) | `L2` | `tester` |
| `L4` | `itso` | `docs/tasks/acpgen-v2.3.0-itso-verdict.md`, new (itso); `docs/tasks/spec-blob-pin.md` §5 gate node (spec_specialist) | `L3` | `team_lead`; the six-source matrix quoted |
| `L5` | `documentalist` | `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `docs/dependency-advisories.md`, `docs/tasks/spec-blob-pin.md`, `docs/tasks/acpgen-v2.3.0-review.md` (banner mark only), the note's §3-§11 (all documentalist) | `L4` | `team_lead` + `spec_specialist` (citation sweep by heading) |
| `L6` | `product_designer` (design) / `documentalist` (release) | `docs/design/as-built/transcript-renderer.md`, `docs/design/demo/demo.py`, `docs/design/demo/expected/12-render-transcript.txt`, `docs/design/demo/expected/13-render-follow.txt`, `tests/test_design_checklist.py` (product_designer); `docs/releases/v2.3.0.md`, `CHANGELOG.md`, `tests/test_release_docs.py`, `tests/test_design_asbuilt.py` (documentalist) | `L5` | `tester` + **`itso`** (it writes the release document's security sentences) |
| `L7` (conditional) | `spec_specialist` | `spec/acpgen_and_monitor.spec` (spec_specialist), `tests/test_spec_blob_pin.py` (developer), `docs/releases/v2.3.0.md` + `docs/tasks/acpgen-v2.3.0-closure.md` (documentalist) | the operator's act; folded into `L2` or inserted before `L5` | spec gate + `itso` verdict at the new blob |
| after `L6` | the review step | `docs/tasks/acpgen-v2.3.0-review.md` (`## 12`) | `L6` | the `tester` and `itso` sessions that write it; **not a landing of this plan** |

### 3.1 `L0` — the re-pin that restores attributability

- **Contents.** `PINNED_COMMIT` = `1aaa4e2`, `AUTHORITY_SHA256` = `5364a72a…`, `AUTHORITY_LINE_COUNT` = **3251**, `MONITORING_*` unchanged. The note's §1-§2: the base, the three-blob table, the re-pin record with the words **never gated** against `5364a72a`, and the gate verdict **quoted**, which is a refusal.
- **Outcome.** One result: a reader who runs the suite sees `OK (skipped=11)`.
- **Preview.** The commit, plus the note's §1-§2 read in the branch.
- **Test steps.** `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin -t .`, then the full discovery line of §1.1.
- **Expected.** `Ran 26 … OK`; then `OK (skipped=11)`, exit 0 (measured at `L0`).
- **Limits.** It demonstrates that a verdict exists at the pinned blob, not that the verdict is favourable; and it proves nothing about `L1`'s code.
- **Acceptance.** `AC-03`, `AC-04`.

### 3.2 `L1` — the three code defects and the mask

- **`C-1`'s shape, confirmed by execution.** `views.py:19` gains `render_text_lines` in the import list; `:241-249` (the `new_records` loop and the call at `:249`) is deleted and replaced, under the `if text:` at `:240`, by `lines = render_text_lines(text, width=width)`. `json` stays imported (`:171` uses it). "Import `render` and keep the loop" is refused: `read_lines_from` **drops** a non-JSON line before `render` could see it, and `render` takes records, so that option re-introduces a second renderer in the delta — the one thing `R-A-02` forbids.
- **`C-2`/`C-3`'s shape.** A new `transcripts.resolve_backing(path)` (`check_transcript_path` + `backing_file`) is called **once** at the reset and **once** at the seed; the loop holds that path and its `(st_dev, st_ino)`, seeds the offset from **that** file's `lstat()`, and treats a backing file smaller than the offset as truncation, re-reading the window through `read_transcript_details` **of the live path**. A `.gz` is never the source of a window or of an offset; the identity test is a second guard behind the size test and is stated as inert on in-place rotation (`DA-10`). The return arity of `read_transcript_from` and `read_lines_from` is **unchanged**, so `monitor.py:454` keeps unpacking three values and `orchestration/monitor.py` is in no landing.
- **The mask, three edit sites.** (a) `transcripts.raw_line()` → `f"RAW {clip(redact_text(text)) or MISSING}"`; pretty mode, the `--follow` window and delta, the MCP tool, the GUI delta and `external.py:255` inherit it from that one expression. (b) `external.py:298`'s `--raw --external` branch masks the stored line before printing it. (c) `views.transcript_text(raw=True)` masks its non-JSON branch **unlabelled**, and prints **one** `Warning: <n> stored line(s) are not JSON; each printed masked.` line on stderr (plain ASCII, ≤ 80 columns at a four-digit count), leaving stdout's contract unchanged.
- **Shape 8's boundary.** `_PREFIXED` drops its leading `\b` **and** requires the key body to carry an upper-case letter or a digit, measured as the only candidate that masks `padXsk-ABCDEFGHIJKLMNOP` while leaving this tree's eleven prose compounds (`sk-accepted`, `sk-branches-and-releases`, `sk-completion`, `sk-before-clip`, `sk-worktree`, …) readable. The shape's wording is amended in `L2`, because `redact_text`'s contract is normative text.
- **`keep_raw` returns the line masked.** `read_lines_from(path, offset, *, keep_raw=False)`: a non-JSON line yields nothing when off and the line through `redact_text()` when on; `new_offset`, the torn-line rule and `truncated` are unchanged. The mixed-blob invariant is stated in the docstring and planted: the mask substitutes `***REDACTED***`, a bare word, so a masked non-JSON line cannot become JSON.
- **Docstrings that must change** (a docstring that promises what the code does not do is how this defect survived four reviews): `raw_line`, `read_lines_from`, `read_transcript_from`, `render_text_lines`, `views.follow_transcript`, `views.transcript_text`, `views._redacted`'s "raw entry unchanged" comment, `views.py`'s module docstring, the `transcripts` module docstring, and `external.py`'s `--raw` note.
- **Outcome.** `transcript --follow` streams a readable line per appended record instead of dying on the first one, a rotation mid-follow loses no record, and a secret is masked on every surface that prints a transcript line.
- **Preview.** `build/previews/l1/` — a seeded scratch workspace: `.acp-orchestrator/transcripts/demo/step-1/1.jsonl` holding two JSON records and one stored non-JSON line carrying a closed key name, plus `1.jsonl.gz`, and the captured stdout/stderr of the three commands below.
- **Test steps.** `python -m orchestration transcript demo step-1`; `… --raw`; `… --follow` with one append on the first tick; then `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_orchestration_transcripts test_orchestration_redaction -t .`.
- **Expected.** the transcripts module `Ran 64 … OK` and the redaction module `Ran 48 … OK` (base plus the case ids of `DV-15`, measured at `L1`); the `--raw` run prints three masked lines on stdout and exactly one `Warning: ` line on stderr; the tree's own prose is unchanged by the detector.
- **Limits.** No POSIX permission result, no Tk pane, no real backend; `D-64`'s pane reset seam still drops a stored non-JSON line, so no artifact may claim `RAW` parity across the pane.
- **Acceptance.** `AC-05`…`AC-10`.

### 3.3 `L1b` — the build-requirement floor

- **Contents.** `pyproject.toml:2` → `requires = ["setuptools>=84.1.0"]`, the highest fixed version of the four advisories; `tests/test_acpgen_packaging.py:212` becomes a **predicate** that parses `[build-system].requires` and compares the floor with `packaging.version.Version` against the floor the new build lock pins, instead of asserting the literal; a new `requirements-build.lock` carrying the wheel's `--hash=sha256:` when it can be produced, or — on this host, which has no network and no compliant wheel — the exact `pip download --only-binary=:all:` command and the recorded pending state; `docs/dependency-advisories.md` gains the four advisory rows and the closure the hash covers; `docs/tasks/dependency-lock.md` and `docs/tasks/achat-monitoring.md:321-324` are amended, because the latter records the opposite decision.
- **Outcome.** The declared build dependency no longer admits a High advisory, and the case that grades it grades the floor rather than a literal.
- **Preview.** The commit; `grep -n setuptools pyproject.toml requirements-build.lock`.
- **Test steps.** `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_acpgen_packaging -t .`; a planted `>=68` on a copy.
- **Expected.** `OK` at the recorded count; the planted floor reddens the predicate case; `requirements.lock` and `requirements-db.lock` byte-unchanged (a runtime-closure re-resolution is a separate landing).
- **Limits.** Build isolation ignores a runtime constraint file, so the hash binds only under the documented build command while the floor binds always; the hash is *declared*, not produced, on this host.
- **Acceptance.** `AC-33`.

### 3.4 `L2` — the one `spec/` write

- **Contents, in document order.** (i) The corrected DEV clause replacing the operator's eleven-line block, keeping its four substantive phrases (§6.1). (ii) The register section inserted after the `S1` record's closing `---`, before `## Part C`, with its legend line and its nine-cell header (§6.2). (iii) `R-A-10`'s one widened sentence, its members list and its check (§6.3). (iv) `S1-24` and the retroactive `S1-25` (§6.3). (v) `R-A-01`(d)'s `RAW` label row (mask then clip) and `test_spec_truthup.py:342-345`'s literal with it. (vi) `R-A-02`'s sentence, citing one closed surface list; `R-A-03`'s sentence, carrying the seven names. (vii) Shape 8's wording, with the body condition `L1` implements. (viii) The `§11.2` prose item: `SE-2`'s state line, the security clause set's closed definition, and `R-A-14`'s check branching on the state (§6.5). (ix) One Glossary row for *security clause set* (§6.6). (x) The narrowed `--raw` sentence at `spec:460` and the counted `Warning: ` sentence beside state 3, so two stderr notices can coexist. (xi) The `Status` row's three-namespace sentence. (xii) The truthup cases and planted controls of `AC-11`…`AC-19`.
- **The `Status` row is corrected because the write makes it false**: it says "this row names both namespaces" while the file carries three (`v1.x`, `S1-nn`, `DEV-nn`).
- **Outcome.** The DEV rule becomes a requirement a verifier can execute, the mask's order and shape become normative where the code implements them, and the file returns to one check marker per requirement.
- **Preview.** The commit; the greps of `AC-11` are the preview.
- **Test steps.** `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_truthup test_orchestration_phase_migration -t .`, then the full discovery line.
- **Expected.** `test_spec_truthup` `Ran 44 … OK` (base plus the three cases of `SS-20`) and `test_orchestration_phase_migration` 19 `OK`; five planted controls each red; the full suite reports exactly one failure, the pin.
- **Limits.** Nothing here demonstrates a shipped release; the write is a text change whose evidence is greps and planted controls.
- **Acceptance.** `AC-11`…`AC-17`.

### 3.5 `L3` — the second re-pin, with the front-matter gate

- **Contents.** `PINNED_COMMIT` = the `L2` commit (never its own), `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` **together**, from the file; `FRONT_MATTER_FIELDS` declaring the `Environment` cell (`DEV`), the column-0 clause lead-ins by `Counter` equality, and per clause one required body phrase **that the withdrawn wording lacks**; `DECLARED_UNNUMBERED` declaring the register heading by its own constant, with a case asserting the line occurs once, yields a `None` number, and is claimed by no declared prefix — so `DECLARED_HEADINGS` stays **nine**; the note's after-measurement.
- **Why a separate declaration.** `DECLARED_HEADINGS` keys on a section number and a title prefix; the front matter carries no heading at all, so the sha256 was the only control that noticed `1aaa4e2`, and the register heading carries no number.
- **Outcome.** A later write cannot move the front matter, add or remove a clause, delete the register, or renumber it, without a red case naming it.
- **Preview.** The commit.
- **Test steps.** `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin -t .`, then the full discovery line.
- **Expected.** `Ran 29 … OK` (base 26 plus the front-matter gate, the unnumbered gate and their case), measured at `L3`.
- **Limits.** The sha256 remains the control of record; the front-matter gate sees declared fields only.
- **Acceptance.** `AC-18`, `AC-19`.

### 3.6 `L4` — the verdicts at the new blob

- **Contents.** The spec gate re-run at the `L2` blob and the `L3` commit; the ITSO verdict re-issued **at that blob and that commit**, with one row per source of `agents/itso.md` §1 — NVD/CVE, GitHub Security Advisories, OSV, the CISA KEV catalogue, vendor advisories and EPSS — each carrying its URL or feed, its UTC stamp and its access **route**; the §2 audit of the direct and transitive closure with declared-versus-resolved drift; the at-rest residue's disposition (resolved, mitigated with evidence, or risk-accepted under `A7`); and the number of recommendations consigned under the DEV clause, a zero stated rather than implied.
- **The reachability matrix is measured, not asked.** NVD, GHSA, OSV, EPSS, Oracle and MSRC are reachable from this session; the CISA KEV page and JSON feed refuse automated access and the PSF security page is unreachable, so the token is **`BLOCKED`** while those rows read `UNREACHABLE`, never `WITHHELD` or `GRANTED`. A substitute feed may be named and does not clear the gap.
- **A `BLOCKED` verdict has a disposition**: it halts the pass at `L4`, is recorded with the unreached source named, and no document presents the release as security-reviewed.
- **Outcome.** One record says which blob, which commit, which sources, which route and which verdict.
- **Preview.** The verdict file at its commit.
- **Test steps.** `git grep -n 'GRANTED' -- docs/tasks docs/releases | grep -v WITHHELD`; `test -f docs/tasks/acpgen-v2.3.0-itso-verdict.md`.
- **Expected.** the file exists with six source rows at `L4` and does not exist at `L3`; every `GRANTED` line names a blob and a commit.
- **Limits.** No KEV page, no PSF page on this host, so the token is expected to be `BLOCKED` from `L4` until a session reaches both; that is a delivery outcome, not a formality.
- **Acceptance.** `AC-22`.

### 3.7 `L5` — the record corrections

- **Contents.** `R-1` as a three-class sweep (live currency claim / dated record / standing disclaimer) with one template per class and an anchor on every surviving sentence; `R-2` narrowed to `closure:832` with `:959-962` byte-unchanged; `R-3` rewritten site by site (`spec-blob-pin.md:87`, `:141`, `:479-480`, `:492`, `:497-498`, `:516`, and `acpgen-v2.3.0.md:655` corrected by a **new dated row**); `R-4`; `R-5`'s Mermaid node; `R-6`'s graded rows plus declared non-graded rows plus a `comm -3` command measured at `L6`; `R-7`; `R-8`'s sites including the release document's `:13`; `R-9`'s one measured length with its counting rule; `DC2-01`'s third blob in every document that names a verdict; the review note's `§11.5` paragraph banner-marked `SUPERSEDED at <commit> (blob <sha>/<lines>)`; the `RC-1`/`ID-1` rename at five sites; and the pass's task note §3-§11 with its decision register and its consigned/bypassed register.
- **Outcome.** No live sentence in `docs/` states a fact the tree refutes, and every surviving "owed" line names a commit or a blob.
- **Preview.** The commit.
- **Test steps.** `AC-23`, `AC-24`, then the full discovery line.
- **Expected.** no `tests/`, `spec/`, `orchestration/`, `acpgen/` path in the commit; the same `Ran N` as `L4`.
- **Limits.** It moves documentation only; no behaviour changes and none is claimed.
- **Acceptance.** `AC-23`, `AC-24`, `AC-26`, `AC-30`, `AC-32`.

### 3.8 `L6` — the design record, the demo, the release document, the changelog

- **Contents.** The as-built `--follow` row names the entry point the shipped code calls (`render_text_lines` through the keep-raw reader), the `RAW` row carries `RAW ***REDACTED***` in the mask-then-clip order, and the pane row states the reset seam drops a stored non-JSON line while the delta seam renders it masked; the demo compares **each surface against its own declared source** (`views.transcript_text` for the transcript, `views.follow_transcript` for `--follow` over a window plus one appended record, `external.render_external_text` for the journal, and the pane omitted or compared to `monitor._tail_reset`'s render path), prints one verdict line per captured surface naming the surface, its entry point and its verdict, and regenerates `expected/12-render-transcript.txt` and `expected/13-render-follow.txt` while `expected/14` stays byte-identical; the release document gains its sentences in **existing** sections and its `:13` verdict sentence becomes past-tense with the shipped blob named; `CHANGELOG.md` gains one bullet under the first `### Fixed`, `### Security` and `### Changed` of `[Unreleased]`, each anchor re-measured **at `L5`'s commit** and given by heading text; `tests/test_release_docs.py` gains its numeral cases and the `SE-2` state case; `tests/test_design_asbuilt.py` and `tests/test_design_checklist.py` are run and, where the page changed, updated.
- **Outcome.** The demo's parity claim is true, and no document presents a surface as rendering a line it drops.
- **Preview.** The commit and the demo's own per-surface verdict lines.
- **Test steps.** `python docs/design/demo/demo.py`; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_release_docs test_design_asbuilt test_design_checklist -t .`.
- **Expected.** demo exit 0 with one verdict line per captured surface; `test_design_checklist` `Ran 32 … OK`; `test_release_docs` `Ran 24 … OK`; `test_design_asbuilt` `OK` at its recorded count.
- **Limits.** No browser, no Tk, no display; the goldens are byte comparisons of synthetic fixtures only.
- **Acceptance.** `AC-25`, `AC-26`, `AC-31`.

### 3.9 `L7` — the `SE-2` re-issuance (conditional)

- **Gate.** Only if the operator re-issues `SE-2`. If the act precedes `L2`, its six fields are folded into `L2`'s single write (one blob, one re-pin, one verdict). If it arrives later, `L7` precedes `L5`, because it voids `L4`'s verdict; no `L7` may follow `L6` — a later re-issuance is a new pass with its own blob, re-pin and verdict.
- **Contents.** The new six fields in the authority, the release document and the closure note; the state line removed from all three; `tests/test_spec_blob_pin.py` re-pinned to the `L7` blob; a verdict at the new blob. The `Expiry (UTC)` cell must be not later than `2027-03-06T00:00:00Z` and later than its own issue date, and a case asserts both comparisons.
- **Decline branch.** `SE-2` reads `EXPIRED — re-decision required` in all three carriers, no document presents it as live, the `L4` verdict is `BLOCKED`, the DEV release is **not** cut, and no `L7` is opened.
- **Outcome.** The accepted risk is either live on new terms or visibly expired with the release held.
- **Preview.** `L7`'s commit, or the three carriers reading the state.
- **Test steps.** `AC-20`, `AC-21`.
- **Expected.** field-wise equality across the three carriers in both states.
- **Limits.** It cannot be demonstrated without the operator's act.
- **Acceptance.** `AC-20`, `AC-21`.

---

## 4. Acceptance checks

**Every `AC-nn` in this table means *this plan's* `AC-nn`.** The authority mints its own (`spec:1004`, `:1031`, `:1034`, `:1068`, `:1072`), the closure note defines `AC-1`…`AC-34` (`docs/tasks/acpgen-v2.3.0-closure.md` §10.4), and the `achat` plan mints 32 more; a citation outside its defining document carries the document token (`D-92`), and the rewritten `R-A-14` check says `closure note AC-27`.

Every row names **the commit at which its expected value is measured**. `R` = what must redden. `base` = `78edab3`; `L0`…`L7` = that landing's commit. A command without a file operand, or a value with no commit, is a defect in this table rather than a permission.

| Id | Check | Command | Expected (commit) | R |
| --- | --- | --- | --- | --- |
| `AC-01` | base reproduced | `git rev-parse HEAD`; `git status --porcelain`; `sha256sum spec/acpgen_and_monitor.spec`; `wc -l spec/acpgen_and_monitor.spec` | `78edab3`; 0 lines; `5364a72a…`; `3251` (base) | a dirty tree or a moved blob at the start of any landing |
| `AC-02` | the base red is the pin | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests`, `FAILED (failures=1, skipped=11)`, id `…AuthorityBlobPinTests…` (base) | a second failing id |
| `AC-03` | `L0` re-pins and the pin turns green | `-m unittest test_spec_blob_pin -t .`; `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| sha256sum`; the full discovery line | `Ran 26 … OK`; `5364a72a…`; `OK (skipped=11)` (L0) | a constant naming a commit whose blob differs; a pin failure after `L0` |
| `AC-04` | the gate verdict exists at the blob | the note's §2 | refusal quoted, naming `5364a72a…`/3251 and the three defects, with the words **never gated** (L0) | a verdict naming `ef668c20`, `9cbd867` or `6524cbf` |
| `AC-05` | `C-1`/`C-3` red before, green after | transplant **only** `tests/test_orchestration_transcripts.py` and `tests/test_orchestration_redaction.py` from `L1` onto a scratch export of `78edab3` (module old, `tests/support/` old) | `NameError: name 'render' is not defined` out of `views.py:249` instead of `KeyboardInterrupt`, and the "appended between read and seed" case absent (78edab3-code); `Ran 64 … OK` at `L1` | a case that was never red; a typed tail with no run |
| `AC-06` | the delta renders one line per record | `-m unittest test_orchestration_transcripts.FollowDeltaTest -t .` | `OK`, the literal `14:10:43 <- session/update  AGENT …` (L1) | zero lines, or a line the window does not show |
| `AC-07` | `RAW` on the delta, masked | the same class | `RAW ***REDACTED***…`, one line (L1) | an un-masked prefix, or a label-only line |
| `AC-08` | the mask precedes the clip, and shape 8 has no word-boundary requirement | the same class, pads `180`-`199` per scheme, and one word-character pad (`xsk-…`, `xghp_…`, `xgithub_pat_…`) | no `(sk-\|ghp_\|github_pat_)[A-Za-z0-9_-]{1,7}` survives; `redact_text('padXsk-ABCDEFGHIJKLMNOP')` is masked and `redact_text('the risk-accepted row')` is not (L1) | any leaked character class; a fixed pattern that mints prose tokens |
| `AC-09` | every surface masks, and the pane's two seams are stated apart | `-m unittest test_orchestration_redaction -t .` | the secret absent on the pretty path, `--follow`, the MCP text, `--raw`, `--raw --external` and the pane's delta; the pane's reset seam carries none (L1) | the secret on any surface; a parity claim across the pane |
| `AC-10` | the `C-2`/`C-3` checkpoint | the checkpoint cases | rotation → window again, then the next live record exactly once, the re-seed equal to the live file's `lstat().st_size` and never the archive's; append-between-window-and-seed exactly once; N ⇒ N (L1) | a silently dropped record; an offset seeded from a `.gz` size |
| `AC-11` | the spec budget | `grep -c '^\*\*R-A-' spec/acpgen_and_monitor.spec`; the `KEYWORD_RE` count from `tests/test_spec_truthup.py`; `grep -c '^\*Check:\*' spec/acpgen_and_monitor.spec`; `grep -c '^| v1\.' spec/acpgen_and_monitor.spec`; `grep -cE '^[0-9]+\. \*\*S1-' spec/acpgen_and_monitor.spec`; `grep -c '^## ' spec/acpgen_and_monitor.spec` | `14`; `14`; `14`; `11`; `25`; `45` (L2) | any other value |
| `AC-12` | the register's shape | `grep -c '^## Post-implementation recommendation register (DEV consignment)$' spec/acpgen_and_monitor.spec`; the header row compared byte-for-byte with §6.2; `grep -c '^| DEV-' spec/acpgen_and_monitor.spec` | one heading; the nine declared cells; `0` (L2) | a data row at this landing; a six- or seven-cell header |
| `AC-13` | the write touches one path | `git diff --name-only <L2>^..<L2> -- spec/` | one path (L2) | a second `spec/` path |
| `AC-14` | `§11.2` is touched once and only there | `git diff <L2>^..<L2> -- spec/acpgen_and_monitor.spec \| sed -n '/### 11.2 Run entry phase/,/^### /p' \| grep -cE '^[+-][^+-]'`; `grep -c '^| Reopen trigger |' spec/acpgen_and_monitor.spec`; `grep -c 'EXPIRED — re-decision required' spec/acpgen_and_monitor.spec` | the diff's added-line count **measured at `L2`** (the state line plus the check branch); `2`; `2` (L2) | a rewritten six-field row; a third `§11.2` edit; a state cell edited in place |
| `AC-15` | every change of the write is falsifiable | six planted controls on copies: `\| v1.18 \|` in §13; a 16th `*Check:*` in the register; `DEV-04` before `DEV-05`; an emptied `Owner`; the withdrawn phrase `non-blocking by definition` restored; the state line renamed to `live` | each reddens its named case (L2) | a change no case can see |
| `AC-16` | the DEV clause and its counts | `grep -c '^## Post-implementation' spec/acpgen_and_monitor.spec`; `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec`; `grep -c 'non-blocking by definition' spec/acpgen_and_monitor.spec`; `grep -c '^## ' spec/acpgen_and_monitor.spec` | `1`; `1`; `0`; `45` (L2) | the literal counted twice (the defect this repairs) |
| `AC-17` | the severity scope is a case, not a sentence | a `test_spec_truthup` case over the clause text; `grep -n 'agents/itso.md' spec/acpgen_and_monitor.spec \| head` | five consignable classes (informational, observation, warning, alert, low-with-plan) and five exclusions; the medium-with-proof sentence; the escalation sentence; `revert to blocking` present; `agents/itso.md` §3 **and** §5 cited; a planted deletion of `medium` reddens the case (L2) | a Medium consignable without proof; a count that disagrees with the clause |
| `AC-18` | the re-pin at `L3` | `-m unittest test_spec_blob_pin -t .`; `sha256sum`/`wc -l` | `Ran 29 … OK`; the constants equal the file (L3) | a sha moved without the line count |
| `AC-19` | the pin's new gates can redden | planted `PROD` in the `Environment` row; a planted `Version` bump; a planted register-heading deletion; a planted `## 21.` prefix on the register heading; the withdrawn phrase restored | front matter red; sha256 only; `DECLARED_UNNUMBERED` red; `DECLARED_UNNUMBERED` red; the phrase case red (L3) | a gate that cannot redden, or one that churns per release |
| `AC-20` | `SE-1`/`SE-2` field-wise equal | `-m unittest test_release_docs -t .`; `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` | the risk-carrier cases green in both states; the same one state line per carrier; `v2.3.0` (L6) | a carrier that diverges; a seventh field row |
| `AC-21` | the `SE-2` state | `grep -c 'EXPIRED — re-decision required' spec/acpgen_and_monitor.spec`; one grep per carrier at `L6`; the `L7` branch | `2` in the authority (rule + state) at `L2`; one state line in the release document and the closure note at `L6`; or the re-issued fields at `L7` (L2, L6) | a six-field row rewritten; an acceptance presented as live after the event fired |
| `AC-22` | the verdicts | `test -f docs/tasks/acpgen-v2.3.0-itso-verdict.md`; `grep -c '^| ' docs/tasks/acpgen-v2.3.0-itso-verdict.md`; `git grep -n 'GRANTED' -- docs/tasks docs/releases \| grep -v WITHHELD \| wc -l` | absent at `L3`; six source rows at `L4`; every `GRANTED` line naming a blob and a commit; the token `BLOCKED` while any row reads `UNREACHABLE` (L4) | a verdict naming a superseded blob; `GRANTED` with an unreached source; a check the base already satisfies |
| `AC-23` | the record sweep | `git grep -nE '\bowed\b' -- docs/tasks/acpgen-v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md docs/dependency-advisories.md`; `grep -c 'open until' docs/tasks/acpgen-v2.3.0-closure.md`; `git grep -n '5364a72a' -- docs ':!docs/plans'` | every hit dated, with a commit or a blob; `0`; at least 3 lines, each with `/3251` and `1aaa4e2` (L5) | a live present-tense "owed" |
| `AC-24` | no commit is ungraded | `comm -3 <(git rev-list 3fcf7ef..<L6>) <(git show <L6>:docs/tasks/acpgen-v2.3.0-closure.md \| grep -oE '\b[0-9a-f]{7}\b' \| sort -u)`; `git rev-list --count 3fcf7ef..<L6>` | no output; the count equals the graded rows (L6) | an ungraded commit; a row whose paths do not match `git show --name-only`; any numeral typed against `HEAD` |
| `AC-25` | the numerals | `-m unittest test_release_docs -t .`; the four `R-8`/`R-9` sites | `Ran 24 … OK` after `L6`, red on a transplant of the `L6` module onto `L5` (L6) | a bare count in a Mermaid node, a heading or a sentence without a commit |
| `AC-26` | the release document | the sites of §3.7: `:6`, `:12`, `:13`, `:54`, `:371`, `:394`, `:420`, `:499`, `:563`, `:677-678`, `:817-819` | revision 3; `:371`/`:394` scoped to `a0a9c41`; `:13` past-tense with the shipped blob named; `5364a72a`/3251 named as never gated; one quote length with its counting rule (L5, L6) | a "revision 2"; "No red test remains" unscoped; six surfaces claimed for four |
| `AC-27` | no collateral path | `git diff --name-only <base>..<L6> \| grep -cE '^(orchestration/(state\|control\|sandbox\|mcp)\.py\|acpgen/\|achat/\|tests/test_(orchestration_state\|orchestration_phase_migration\|acpgen_))'` (`external.py` is **in** `L1`, so it is excluded from the pattern and named in `L1`'s file list) | `0` (L6); the two carrying commits of the graded range, `dd6ee4f` and `4cef299`, named in the `L5` row | a pathspec that is not an ERE; a hit that is not named |
| `AC-28` | every landing's file list is its diff | `git diff --name-only <landing>^..<landing>` per landing | equals §3's list (each landing) | an undeclared path |
| `AC-29` | each landing's suite value is its own | the full discovery line at each landing | base `FAILED (1)`; `L0`/`L1`/`L1b` `OK`; `L2` `FAILED (1, the pin)`; `L3`…`L6` `OK` (each landing, recorded) | a landing whose declared state another landing's contradicts |
| `AC-30` | every contribution is pinned | `grep -cE '^\| `[A-Z]{2}-[A-Z0-9]+` ' docs/plans/acpgen-v2.3.0-dev-contributions.md`; the ids cited by §5 and §7 | at least 90 rows (`191` measured at this record, `94` at v15's); every cited id exists exactly once **and names the finding the decision restates**; every row carries a keyword and a check (this step) | a cited id that exists nowhere; an id that exists and names another finding |
| `AC-31` | each demo surface is compared to its own source | `python docs/design/demo/demo.py`; `git diff --name-only <L6>^..<L6> -- docs/design/demo/expected/`; `-m unittest test_design_asbuilt -t .` | exit 0 with one verdict line per captured surface; the name-only diff ⊆ {`12-render-transcript.txt`, `13-render-follow.txt`}; 17 files; `OK` (L6) | a four-way equality claim; a duplicate surface; a new golden; `expected/14` moving |
| `AC-32` | a documentation landing moves no count | `git show --name-only <L5>`; the suite before and after | no `tests/`, `spec/`, `orchestration/`, `acpgen/` path; the same `Ran N` (L5) | a count that moves on a docs-only commit |
| `AC-33` | the build floor | `grep -n 'setuptools' pyproject.toml requirements-build.lock`; `-m unittest test_acpgen_packaging -t .`; a planted `>=68` | the floor at least 84.1.0 and the pinned hash line, or the recorded pending state; `OK` at the landing; the plant reddens the predicate case; `requirements.lock` byte-unchanged (L1b) | a literal assertion left in place; an over-claiming hash |
| `AC-34` | what cannot be run here is named, not claimed | the record's closing sentence | POSIX `0700`/`0600`, Tk rendering and the pane's masked `RAW` content, a real ACP backend, MCP stdio and Oracle/ODT/browser execution are listed as stated-and-not-claimed (each record) | a claim dressed as a measurement |

---

## 5. Decisions

Numbering continues from `D-54`. Each is `auto` under rule 6 with its determining authority cited, except the two acceptances of §8.

| # | Decision | Basis |
| --- | --- | --- |
| **D-55** | **The base is `78edab3`; nothing is parked.** The pass records three blobs and labels the middle one *never gated* | measured (`git rev-parse HEAD`; `git status --porcelain` → 0); `DC-01`, `AR-01`, `DV-02` |
| **D-56** | **`L0` (re-pin only) lands first**, then `L1`, `L1b`, `L2`+`L3`+`L4` | attributability; the sequencing rule of §3.0; `AR-11`, `AR-19` |
| **D-57** | **The carrier is one unnumbered level-2 section with a nine-cell header row** (`ID / Part / Recommendation (as raised) / Owner / Acceptance check / Raised at / Reopen condition / Bound (UTC) / Disposition`), `Disposition` last so exactly one cell is ever edited, plus one legend line naming the four required parts and the closed disposition set | `AR-02`, `IS-03`, `AN-03`, `SS-02`, `DC-09`, `SS-12`, `DC2-09` |
| **D-58** | **One namespace per meaning**: register rows `DEV-nn` (both parts, part in the `Part` cell), designer artifacts `DES-01`…`DES-03`, finding ids `TL`/`AN`/`TS`/`IS`/`PD`/`AR`/`DV`/`DA`/`DC`/`SS`-nn per seat, acceptance ids qualified by document, and no landing identifier inside the authority | `AR-03`, `TL-07`, `AN-22`, `DC2-07`; `AC-30` |
| **D-59** | **The clause is narrowed by severity, keeping the operator's four phrases**, sourced to `agents/itso.md` §3 and §5; its standalone `*Check:*` is deleted and its obligation folded into `R-A-10`'s member list, restoring 14/14/14 | `IS-03`, `SS-03`, `SS-10`, `SS-11`, `TL-09` |
| **D-60** | **The register is append-only and no write is opened for a row alone.** The verdict fixes the row's text outside `spec/`; the next write any other reason requires transcribes it verbatim; the verdict at the resulting blob endorses or refuses the transcription and never re-words it; a correction is a new row | `AR-05`, `AR-15` |
| **D-61** | **`SE-1` is carried unchanged and narrowed to event (a)** — its cell's colon reads "the first landing whose authority `Version` row is not `v2.3.0`" — and `S1-24` records that reading | `R-A-14`; `AN-17`, `IS-05`, `AR-06` |
| **D-62** | **The mask is one edit site, and it precedes `clip()`**; `keep_raw` returns the line **masked**; `transcript --raw` prints masked, unlabelled, with one counted `Warning: ` line on stderr; the leak is measured per scheme at pads 180-199 | `DV-01`…`DV-04`, `IS-04`, `IS-16`, `PD-14`, `DV-08`; `AC-08` |
| **D-63** | **`C-2` and `C-3` are repaired in `L1`**, not recorded, and the repair seeds from the **live** path only | `DA-02`, `DA-04`, `DV-05`, `DA-10`, `DV-09`; rule 2 |
| **D-64** | **The pane's `RAW` behaviour is stated per seam and claimed nowhere else**: the reset seam drops a stored non-JSON line, the delta seam renders it masked, and the debt's reopen condition names `read_lines_from`, `read_transcript_from`, `read_transcript_details`, `monitor._tail_reset` and `monitor._tail_append` | `AR-N1`, `PD-05`, `PD-12`, `PD-17`, `IS-18`; rules 1 and 3 held together by scoping the claim |
| **D-65** | **`R-1`…`R-9` as restated in §3.7**, with the `DC-` citations corrected to the findings they restate (`DC-01`…`DC-05`, `DC-09`, `DC-12`) | `DC-01`…`DC-05`, `DC-09`, `TL-15` |
| **D-66** | **`R-6` becomes graded rows plus declared non-graded rows plus a `comm -3` command measured at `L6`** | `DC-09`, `TS-04`, `TS-09`: 25 commits at `78edab3`, and the count moves with the plan's own commits |
| **D-67** | **One author per file, one committer per landing**; the pass gains `docs/tasks/acpgen-v2.3.0-dev-consignment.md` and the review append is not a landing | `DC-10`, `DC-12` |
| **D-68** | **The release document carries a pointer, not a copy**: §6 names the authority's heading, its empty state and its disposition rule, and no register row appears in it | `DC-11`; `AC-20` |
| **D-69** | **Three legal forms for a test count**, no numeral typed against a head, and every landing's count stated as base plus the case ids it adds | `D-53`, `DC-13`, `R-A-08`, `AR-08`, `TS-13`, `DV-15` |
| **D-70** | **`Q1` and `Q2` are `auto`**: `Q1` = fix `BLK-RAW-UNMASKED` in `L1` (`auto (recommended, itso)`); `Q2` = `9cbd867` stays where it is, is graded, and is never rewritten (`auto` — `AGENTS.md` "Git hygiene") | `IS-04`, `AR-06` |
| **D-71** | **The suite chain is base red → `L0` green → `L1` green → `L1b` green → `L2` red → `L3`…`L6` green**; a landing declares the state its own write produces | `TS-01`, `DV-06`, `TS-12` |
| **D-72** | **Every acceptance row names its commit, carries its operand and states its planted control**; a command that yields its expected value on the base is replaced | `TS-03`, `SS-01`, `SS-06`, `TS-10`, `TS-11` |
| **D-73** | **`SE-2`'s expired state lands as a prose item, not a field**, and `R-A-14`'s check branches on the state; a `BLOCKED` verdict halts the pass at `L4` | `AN-11`, `IS-01`, `AN-05`, `TL-06`, `SS-17`, `AR-17`, `DV-14`; **`AR-13` dissent recorded**: the architect reads §11.2 as byte-frozen; rule 4 resolves it, and the dissent is narrowed to the field rows |
| **D-74** | **`L7` is the re-issuance landing**, folded into `L2` or inserted before `L5`, with its own re-pin and verdict, and no `L7` after `L6` | `AN-12`, `AR-12`, `TL-05`, `IS-02`, `IS-13` |
| **D-75** | **Every landing states a user outcome, a preview artifact, test steps, an expected value and a limits sentence** | `AN-09`, `AN-18`; `AGENTS.md` "Planning" |
| **D-76** | **Finding ids are namespaced per seat and every finding carries a keyword and one executable check**; the contributions record is rewritten in that shape | `TL-07`, `TS-03`, `TL-15` |
| **D-77** | **The demo compares each surface to its own declared source**, and `expected/12` and `expected/13` are regenerated from `views.transcript_text` and `views.follow_transcript`; `expected/14` stays byte-identical and no pane golden is added | `PD-07`, `DA-01`, `PD-09`, `PD-10`, `DA-12` |
| **D-78** | **The at-rest residue is `A7`, the operator's formal, time-bound risk acceptance** — six named parts, carried in the closure note's `Reservation` cell, the pass's note, the `L4` verdict and one release-document sentence; it is **not** a `DEV-nn` row and **not** an `auto` decision | `DA-03`, `DA-06`, `TL-08`, `TL-19`, `IS-11`, `DA-14`; `agents/itso.md` §5 |
| **D-79** | **The `spec_specialist`'s plan consultation is its own contribution and its verdict one of the five tokens**; a role-assignment objection is a finding, not a verdict | `TL-01`, `TL-16`, `SS-01`…`SS-23` |
| **D-80** | **`C-3` (the seed race) joins `L1`** beside `C-2` | `DV-05`, `DA-04`; one loop, one rewrite |
| **D-81** | **This plan's `spec/` write lands before the `achat` plan's `I0b`**, the second writer re-derives every numeral from its own blob and opens no second carrier, and the collapse if the order loses is stated in §3.0 | `TL-14`, `AR-16`, `DC2-05`, `SS-21`; rule 1 |
| **D-82** | **`SE-2`'s state is one prose item** below its six-field table, in the authority at `L2` and in the two documents that carry it at `L5`/`L6`; the six field rows stay byte-identical; the field-set case keeps `RISK_FIELDS` at six | `AN-16`, `TS-12`, `SS-17`, `AR-17`, `DV-14`, `DA-11` |
| **D-83** | **Shape 8 drops its word-boundary anchor and requires an upper-case letter or a digit in the body**, and the `RAW` label row and its truthup literal move to mask-then-clip in the same write | `IS-10`, `DV-11`, `DV-12`, `PD-18` |
| **D-84** | **The surface list is stated once, as seven names, in `R-A-03`**, and `R-A-02` cites it: pretty, `--follow` window and delta, the MCP tool, `transcript --raw`, `transcript --raw --external`, and the GUI delta; the GUI reset seam renders no stored non-JSON line | `IS-15`, `DV-10`, `PD-13`, `SS-16` |
| **D-85** | **`L1` keeps `read_transcript_from`'s arity and adds `transcripts.resolve_backing`**; the window and the seed come from the live path's `lstat`; the identity test is a second guard behind the size test | `DA-09`, `DA-10`, `DV-09` |
| **D-86** | **`A2` is `auto (recommended, spec_specialist)`**: the alternative it offers is red by active rules — its own check returns 2, it breaks the marker count, it consigns a Medium finding, and it carries no `S1` item | `TL-12`, §1.3; rules 1, 4 |
| **D-87** | **`A4` is `auto`**: `1aaa4e2` is graded `O1`, never rewritten — the standing blob-pin rule plus `AGENTS.md` "Git hygiene" | `TL-12` |
| **D-88** | **`A6` is `auto (withdrawn, no object at approval)`**: it authorised a write whose trigger does not exist yet; a later re-issuance is a material plan revision | `TL-12`, `AR-12` |
| **D-89** | **`L1b` raises the build floor, converts the literal assertion into a predicate, names the hash carrier and its coverage, and amends the note that recorded the opposite decision**; a runtime-closure re-resolution is a separate landing | `IS-09`, `AR-19`, `DA-13`, `DV-13` |
| **D-90** | **A `CHANGELOG` anchor is heading text plus the line measured at the landing's base**, never a bare line, and two writers never prepend at one anchor | `TL-13`, `TS-08`, `DC2-04`, `DC2-05`, `AR-21` |
| **D-91** | **Every document that names a verdict names the blob, the commit and whether the tree still carries it**; a verdict whose blob the tree has left is past-tense | `DC2-01`, `DC2-02`, `R-8`, `AN-21` |
| **D-92** | **An acceptance id is read with its defining document**; the rewritten `R-A-14` check says `closure note AC-27` and reuses no number | `AN-22`, `DC2-07`, `DA-15` |
| **D-93** | **The `L4` reachability matrix is measured, and a substitute feed does not clear a gap**; the token is `BLOCKED` while any row reads `UNREACHABLE` | `TL-11`, `IS-08`, `TL-06` |
| **D-94** | **`L6` is gated by the `tester` and the `itso` on one commit** | `TL-17` |
| **D-95** | **`S1-24` and the retroactive `S1-25` land together**, with `R-A-10`'s range text and `test_spec_truthup.py:482`/`:484` moving to `1..25`/`S1-26` | `AN-15`, `SS-19` |
| **D-96** | **The three missing controls exist before the write they grade**: the DEV literal counted once, the register heading pinned by `DECLARED_UNNUMBERED`, and the document-wide marker-versus-item parity, with the register added to `AMENDED_BLOCKS` at declared `0` | `TS-19`, `SS-20`, `AR-20` |

---

## 6. The texts this pass writes

The full wording of every quoted sentence is in the contributions record, [`acpgen-v2.3.0-dev-contributions.md`](acpgen-v2.3.0-dev-contributions.md), by seat and finding id. The six blocks a reviewer must read here are these.

### 6.1 The corrected DEV clause (replaces `1aaa4e2`'s block)

```text
**DEV environment — recommendations after implementation.** While the
`Environment` row above reads `DEV`, a recommendation the ITSO raises after the
implement pass is consigned for the next release and does not block the delivery
of the DEV release: it is recorded here with its wording, its owner, its
acceptance check, its supporting evidence, its impact analysis, its recommended
action and its bound, as one row of the `Post-implementation recommendation
register` section, in that row's `Part` cell. The rule carves nothing out of the
ITSO zero-tolerance decision rules (`agents/itso.md` §3): a finding that is
blocking under those rules when the DEV verdict is issued still blocks the
delivery. A finding the ITSO records as non-blocking under §5 is documented and
tracked rather than unresolved in §3's sense, and this row is the time bound §5
requires of a security exception. Only a finding the ITSO records as an
informational finding, an observation, a warning or an alert (§5), or as low
severity with an evidence-backed remediation plan (§3), is consigned forward to
the next release. A critical finding, a high finding, a medium finding whose
non-exploitability the ITSO has not demonstrated with evidence, a CISA KEV entry
and a finding whose severity the ITSO has not recorded are never consigned, and
each of them still blocks; a medium finding whose non-exploitability the ITSO has
demonstrated is resolved, not consigned; and a critical finding and a CISA KEV
entry are escalated as §5 requires. A recommendation consigned while this row
reads `DEV` reverts to blocking when it no longer reads `DEV`, unless it has been
disposed of.
```

Kept verbatim from the operator's text: the title, *"recorded here with its wording, its owner and its acceptance check"*, *"for the next release"*, *"The rule carves nothing out of the ITSO zero-tolerance decision rules (`agents/itso.md` §3)"*, and *"a finding that is blocking under those rules when the DEV verdict is issued still blocks the delivery"*. Changed: the carrier noun and its part qualification, the discriminator (severity, not date), the sourcing of the two grade lists, the deletion of the `*Check:*` line whose own literal made it return 2, and the four additions §1.3 rows 7-8 name. Withdrawn explicitly in `S1-24`: *"in the increment register of the part it concerns"* and *"non-blocking by definition"*. The block carries **no** uppercase RFC 2119 keyword and **no** `*Check:*`, so the file's 14/14 counts hold; its obligation is borne by `R-A-10`'s member list (§6.3), and `SS-10`'s narrowing sentence is the second paragraph's clause on §3's unresolved-finding rule.

### 6.2 The register section

```text
## Post-implementation recommendation register (DEV consignment)

The one carrier for a recommendation consigned under the DEV clause of the header
table. Both parts share the section, and the `Part` column tells them apart; it
sits at the end of Part B's span, beside the `S1` record, and is scoped to the
whole file. A row's identifier is `DEV-nn`, one series for the whole file and
never reused. The cell values a reader acts on are `ID`, `Part`, `Owner`,
`Reopen condition`, `Bound (UTC)` and `Disposition`; the `Recommendation (as
raised)` cell quotes the ITSO's wording and nothing else, followed by the three
labelled clauses `Evidence:`, `Impact:` and `Action:` on one physical line.
`Disposition` carries exactly one of `open`, `fixed <id>` and `risk-accepted
<SE-id>`; the second names the requirement id, `S1` item or increment row that
fixed it, and a fixed item is never left reading as a live consignment. A row is
a single physical line of exactly nine cells and carries no unescaped `|`. A row
is disposed of before the release that follows this DEV release is cut, and a row
still open at that cut is a blocking finding rather than a consigned
recommendation. While nothing is consigned the table carries its header row and
no data row. This section carries no requirement id and no acceptance check of its
own: `R-A-10` carries the obligation and its check.

| ID | Part | Recommendation (as raised) | Owner | Acceptance check | Raised at | Reopen condition | Bound (UTC) | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

Three constraints: no uppercase keyword (the file's keyword count stays 14), no `*Check:*` substring, and no title starting with a declared pin prefix, so the **nine** numbered locators stay nine — the heading is asserted by its own `DECLARED_UNNUMBERED` constant at `L3`.

### 6.3 `R-A-10`'s one widened sentence, its members, and the two `S1` items

`R-A-10` keeps **one** keyworded sentence carrying both regimes:

```text
**R-A-10 (the record's own rule).** Every edit that produces a revision of this
file, and every recommendation consigned under the DEV clause of the header
table, SHALL appear as exactly one record: an `S1` item naming the change and the
decision that authorized it, or a `DEV-nn` row of the `Post-implementation
recommendation register` section naming the recommendation's wording, its owner,
its acceptance check, its evidence, its impact, its action, its raised-at verdict,
its reopen condition and its bound.
```

Its members list gains, as separate members: the consignment record obligation and the clause it bears; the append-only rule of §6.2; the disposition rule and its closed set; and the rule that a row is edited only in its disposition cell. Its check gains the marker range `1..25`, the anchored DEV clause count, the register's header row and `grep -c '^| DEV-' spec/acpgen_and_monitor.spec` → 0 at this landing.

`S1-24` records this write: the `Environment` row the corrected clause reads; the register as the one carrier; the mask norms of §16.8 and `R-A-03`; shape 8's body condition; `R-A-02`'s scoped sentence; the `Status` row's three namespaces; the two withdrawn phrases; `SE-2`'s state at this blob with the event that fired it; the security clause set's definition; `SE-1`'s reading of its own earlier event; and no new requirement id and no component bump.

`S1-25` is the **retroactive** item for `1aaa4e2`: the `Environment` row and the eleven-line clause that commit wrote, fourteen insertions, one path, `5364a72a…`/3251, never gated and never pinned, dated by the commit it records and never by its own landing, with the operator's instruction as its authorising decision.

### 6.4 The mask norms and the `--raw` notice

- **`R-A-01`(d)**: the `RAW` payload is the stored line **masked by the same filter, before the width fit** and never after it; the label table's row reads `RAW <masked, clipped text>`.
- **`R-A-02`'s sentence**: the first window and the delta after it render alike, through one renderer, on every surface of `R-A-03`'s list; the GUI live tail renders the same lines on its delta seam and renders no stored non-JSON line on its reset seam, so no sentence and no artifact claims `RAW` parity across the pane.
- **`R-A-03`'s sentence**: the closed list is the pretty path, the `--follow` window and delta, the MCP `orchestration_transcript` tool, `transcript --raw`, `transcript --raw --external` and the GUI delta; every one masks the same forms and no one un-masks; a stored non-JSON line is one string value, so the shape set is its gate, and the masked form is `***REDACTED***` in place of the matched secret, before clipping.
- **Shape 8**: a prefixed provider key is masked wherever it occurs, without a preceding word-boundary requirement; the detector requires the body after the prefix to carry an upper-case letter or a digit, and that condition is stated here because the code applies it.
- **The `--raw` notice**: `transcript --raw` prints exactly one `Warning: <n> stored line(s) are not JSON; each printed masked.` line on stderr, plain ASCII, at most 80 display columns at a four-digit count, and adds no label and no other byte to stdout.

### 6.5 The `§11.2` prose item

One keyword-free item, placed after `SE-2`'s six-field table and before the `**SE-1`, six fields.**` anchor, and `R-A-14`'s `*Check:*` replaced by a branch on the state:

```text
`SE-2` reads `EXPIRED — re-decision required` at this blob: its earlier event (b)
fired at this write. Its six field rows are unchanged, here and in the two
documents that carry them. The security clause set is the set of clauses opened by
the headings `tests/test_spec_blob_pin.py` declares in `DECLARED_HEADINGS`,
together with the fields of this file's header table; a write that adds, removes,
rewords or moves one of them touches this set, and event (b) is read as a write
that changes a heading line or the bytes of a clause one of those headings opens.
`SE-1`'s earlier event is event (a) only.
```

The six `SE-2` field rows — which carry `DB-04`, `DB-07`, `DB-08`, `DB-13` and `DB-18` — stay **byte-identical**, and no seventh row is added, so `tests/test_release_docs.py`'s `RISK_FIELDS` contract and the three carriers' field-wise equality are untouched. The architect's `AR-13` (leave `§11.2` byte-identical and record the state in the `L4` verdict only) is recorded as the dissent, narrowed to the field rows: rule 4 makes the specification the truth, `R-A-14` says the row **reads** `EXPIRED`, and a row that reads live after its earlier event fired is the presentation `agents/itso.md` §3 forbids.

### 6.6 The budget map

Where each addition rides, so that 14 requirements, 14 keywords and 14 check markers hold:

| Addition | Rides inside | Why the counts hold |
| --- | --- | --- |
| the DEV clause's four extra clauses (`IS-14`) | the keyword-free front-matter block, `spec:10-20` | no keyword, no marker; the obligation is borne by `R-A-10`'s one `SHALL` |
| the security clause set (`IS-17`) | the `§11.2` prose item of §6.5 | no keyword, no marker, no requirement id |
| the fifth-to-seventh surfaces (`IS-15`, `DV-10`) | `R-A-03`'s existing sentence | the same `SHALL`; the `16.8` block stays 2/2/2 |
| `S1-24` and `S1-25` | the `S1` numbered list | items carry no keyword and no marker |
| the register section | one unnumbered `##` heading | no keyword, no marker, no id; `grep -c '^## '` moves to 45 |
| shape 8's body condition (`IS-10`) | `R-A-03`'s shape list | a restatement inside the existing `SHALL` |
| the Glossary row | `## 3. Glossary` | a table row, keyword-free |
| `SE-2`'s state (`D-82`) | the `§11.2` prose item | no keyword, no marker; the six fields untouched |

---

## 7. Role register

Ten seats, each run read-only at this tree, each given its role id, the worktree, the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` first. **No role was unavailable**, and every seat delivered a contribution. Rule lines are collected in [`acpgen-v2.3.0-dev-contributions.md`](acpgen-v2.3.0-dev-contributions.md), namespaced per seat.

| Role | Verdict | What it settled in v16 | Disposition |
| --- | --- | --- | --- |
| `team_lead` | approve-with-changes | `SE-2`'s re-issuance is not a plan blocker but is a release precondition; the `L4` reachability is a measured fact, not a question; `A2`/`A4`/`A6` are `auto` or withdrawn; the base move adds no landing but adds the cross-plan collision; `AC-30` cannot fire; `L6` needs an ITSO gate; the at-rest residue is not a reservation | `D-81`, `D-86`…`D-88`, `D-93`, `D-94`, §8 |
| `analyst` | approve-with-changes, one blocking requirements gap | `R-A-10` obliges one item per revision, so `1aaa4e2` needs a retroactive item; `SE-2`'s carrier cannot be a cell; `SE-1`'s earlier event needs its reading recorded; four landings carry no preview; §2 never states the request it narrows or the spec bodies it declines | `D-82`, `D-91`, `D-95`, §2, §3 |
| `tester` | reject as written, on text only | The declared suite chain was false (`L2` reddens more than the pin, and `L3`/`L4` stay red); two checks were vacuous; two red proofs had no mechanism; the leak window was mistyped; `AC-22` was already green; the case ledger did not close | `D-71`, `D-72`, `AC-05`…`AC-10`, `AC-22`, `AC-25`, `AC-31`, `DV-15`, `DV-16` |
| `itso` | **`blocked`** at the reviewed blob | Two of six sources unreachable, so the token is `BLOCKED`, not `WITHHELD`; `setuptools>=68` admits four advisories and is pinned nowhere; shape 8's anchor leaves a glued key unmasked; the at-rest residue needs a formal time-bound acceptance, not a reservation; `SE-2`'s expiry forbids a `GRANTED` verdict; §6.1 still understated four duties; `external.py:298` is a seventh surface | `D-83`, `D-84`, `D-89`, `D-93`, `D-73`, §6.1, §6.4 |
| `product_designer` | approve-with-changes; **impact present** | The demo's four-way equality is a tautology and `expected/12` moves with `13`; the pane's `RAW` behaviour is asymmetric per seam; the surface list is short by three; `--raw`'s notice is right on stderr but unbudgeted; a nine-cell row is readable only as one physical line | `D-64`, `D-77`, `D-84`, `D-90`, `AC-09`, `AC-31`, §6.2 |
| `architect` | approve-with-changes, sequencing ruled | Both plans write the same eleven lines; `SE-2`'s carrier must be prose; the security clause set needs one closed definition; `L1b` needs its own landing and must not touch the runtime lock; `DECLARED_UNNUMBERED` is the only control that sees the register heading; `IS-10` folds into `L1` under one gate | `D-81`, `D-82`, `D-83`, `D-85`, `D-89`, `D-96` |
| `developer` | approve-with-changes, `L1` incomplete as written | `C-1` confirmed with the exact edit and a measured tail; the 4-tuple would break `monitor.py:454`; the stated shape fix over-masks eleven prose tokens; the `RAW` label row and its case must move with the mask; `external.py:298`; the `IS-09` hash is not producible offline; the ledger and the hybrid-tree recipes | `D-83`, `D-85`, `D-89`, §3.2, `DV-15`, `DV-16` |
| `dba_dwh_specialist` | approve-with-changes, **no impact in its dimension** with conditions | `AC-27`'s negative is false over the graded range and its pathspec is not an ERE; the identity guard is inert on in-place rotation and the window re-read re-creates `C-2`; the six `SE-2` cells are the only carrier of `DB-04`; `test_design_asbuilt.py` is the goldens' real guard; the second golden `L6` must move; the reservation must name archives | `D-85`, `D-89`, `D-82`, `D-77`, `AC-27`, `AC-31` |
| `documentalist` | approve-with-changes | No document names the blob the tree carries; `R-1`'s template would install a new false claim; `spec-blob-pin.md:87` is missing from `R-3`; the `CHANGELOG` anchors moved and a line anchor is not implementable; the `achat` task claims the same headings and its own value is already stale; the `SE-2` cell cannot hold the state; `AC-nn` is minted three times; the pass has no task note; the register's nine cells have no home for evidence, impact and action | `D-90`, `D-91`, `D-92`, §3.7, §6.2 |
| `spec_specialist` | approve-with-changes | The clause's carve-out sentence is false against the profile it cites; `IS-14` has no stated bearer; the disposition vocabulary contradicted itself; the section's placement and its two obligations in one sentence; the surface list has two owners; §6.5 named a carrier that does not exist; the budget had no map; `S1-24`/`S1-25` were undesigned and five numerals move; the three missing cases had no home; the cross-plan conditional was unstated; the revision row did not match its commit | `D-59`, `D-73`, `D-84`, `D-95`, `D-96`, §6.1…§6.6 |

**Required-role gaps: none.** Every role the request names delivered a contribution, `spec_specialist` included, and every contribution carries at least one adopted finding.

---

## 8. What the operator decides or authorizes

**Two acceptances**, each the operator's by an active rule, and neither of which a rule, a reservation or a recommendation can substitute:

1. **The at-rest residue of `BLK-RAW-UNMASKED` — a formal, time-bound risk acceptance (`A7`).** After `L1` no surface prints a stored non-JSON line in the clear, but the bytes on disk are not rewritten and their only control is `0600`, unmeasured on this host. `agents/itso.md` §5 admits exactly three paths — resolved, mitigated with evidence, or **formally risk-accepted through the primary thread, explicitly, documented and time-bound** — and a rule-8 reservation is none of them. The acceptance must carry six parts: `Owner: developer`; `Bound (UTC): the earlier of the DEV release cut and 2027-03-06T00:00:00Z`; the reopen condition naming `read_lines_from`, `read_transcript_from`, `read_transcript_details`, `TranscriptWriter`, `rotate_transcripts` and `monitor._tail_reset`; `Control: POSIX 0600, unmeasured on this host`; `Visibility: restated in every later ITSO verdict`; and `Authorisation:` the operator's own approval, quoted in the release document §7. Rewriting a stored file is refused by the data dimension: a transcript is the only immutable record of what a session emitted, and an archive cannot date itself.
2. **`SE-2`'s re-issuance — a precondition of the DEV release cut.** `L2` fires the row's earlier event (b), so from that blob the authority reads `EXPIRED — re-decision required`, the `L4` verdict cannot be `GRANTED`, and the release is not cut while the declared `dev` default is unaccepted. Re-issuing supplies the six fields (the ceiling may not be lengthened past `2027-03-06T00:00:00Z`); declining is lawful and leaves `L7` uncut, the three carriers reading the state and the release held.

**Auto, and recorded as such:** `A2` = replace `1aaa4e2`'s clause (`auto (recommended, spec_specialist)` — the alternative is red by four rules, `D-86`); `A4` = `1aaa4e2` is graded `O1` and never rewritten (`auto`, `D-87`); `A6` = withdrawn for having no object at approval (`D-88`); the `L4` reachability question is replaced by a measured matrix (`D-93`); the landing order against the `achat` plan is an architect ruling (`D-81`).

**Not authorized by this plan:** the merge into the default branch, the `v2.3.0` branch or tag, any `spec/` write beyond `L2` and `L7`, any second component or `Version` bump, the `achat` plan's write, any fix outside `L0`…`L7`, and any claim that a `BLK-*`, `NT-*` or `DB-*` code is closed.

---

## 9. Gaps, debts and what the record must keep apart

| Item | State after this pass |
| --- | --- |
| `BLK-RAW-UNMASKED` | closed **at the seven surfaces `R-A-03` names**, **open at rest**: no `.jsonl` and no `.gz` is rewritten, the only at-rest control is `0600`, unmeasurable on this host, and the residue is `A7`'s time-bound acceptance |
| `IS-10` | closed by `D-83`, in `L1`'s code and `L2`'s shape text together |
| `DV-10` | closed by the `external.py:298` branch and by `R-A-03`'s list |
| `IS-09` | closed by `L1b`, with the hash either declared or its pending state and command recorded |
| `BLK-PIN-PREAMBLE` | closed by `FRONT_MATTER_FIELDS` at heading granularity plus `DECLARED_UNNUMBERED`; the sha256 remains the control of record |
| the GUI `RAW` parity | open, named debt (`D-64`), owner `developer`, five reopen seams, bound at the DEV release cut |
| `C-2`/`C-3` | closed by `D-85`; the archive-versus-live hazard and the seed race are stated where the code was |
| `SE-2` | `EXPIRED — re-decision required` in the three carriers, the release held; re-issued at `L7` or visibly expired |
| `SE-1` | carried unchanged, narrowed to event (a), three carriers field-wise equal |
| the ITSO verdict | `ef668c20`/3237 is **void** for every later blob; the shipped verdict is `L4`'s, and `BLOCKED` halts |
| `DB-02`, `DB-03`, `DB-04`, `DB-08`, `DB-10`, `DB-12`, `DB-13`, `DB-15`, `DB-16`, `DB-18` | untouched; `DB-04` has no carrier but `SE-2` residual (8), and a governance write closes no data debt |
| `NT-PARTA-SUITE`, `NT-PARTA-PRESENT`, `NT-PARTA-GUARD`, `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-POSIX-FIXTURE`, `BLK-TTY-INTERACTIVE` | open, unchanged, and named in the record so no landing implies otherwise |
| the foreign landings (`9cbd867`, `a29e591`, `6585a3c`, `514a9a1`, `918f1cb`, `81b1381`, `dd6ee4f`, `4cef299`) and this step's (`5857b3a`, `ffcda51`, `78edab3`) | another task's or this step's; graded with their kind, never rewritten, never claimed |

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

Measured as it stands at `78edab3`: the check returns **2**; the carrier it names holds no such row in either part; the file's check-marker count is **15** against 14 requirements; the pin is red; and no `S1` item records the revision.
