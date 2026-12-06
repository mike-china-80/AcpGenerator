# Proposed plan — the pass-5 closure row and the DEV-environment rule (revision v14)

| Key | Value |
| --- | --- |
| Revision | **v14.** Prepared in the plan step, read-only. It supersedes v13 (this file) and leaves [revision v12](acpgen-v2.3.0-closure-plan.md) untouched. v13's landing set, its decisions `D-46`…`D-54` and its §5 texts are kept where the tree confirms them and corrected where measurement refutes them; every correction is traced in §0 |
| Base | **`6585a3c`** (`git rev-parse HEAD`), branch `task/acpgen-v2.3.0`. The branch moved **three times during this step** — `a257188` → `9cbd867` (a foreign plan) → `1aaa4e2` (the operator's authority write) → `6585a3c` (the foreign plan's v3, which also writes `CHANGELOG.md`). Every claim below names the commit it was measured at, because the head is not stable within one step |
| Authority blob | on disk and at `6585a3c`: `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines. At `5ce5d71` and therefore in the pin constants: `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237**. `spec/monitoring.spec`: `8140ed22…` / **127**, unmoved |
| Scope | Close the pass-5 blocking set (one code defect `C-1`, seven record defects `R-1`…`R-7`, plus the release-document currency defects `R-8`), repair the two security findings the review left standing (`BLK-RAW-UNMASKED` and the checkpoint gap), and land the operator's DEV-environment rule so that it is executable, recordable and consistent with `agents/itso.md` §3 |
| Blocking on the operator | **one approval act and no open decision** (§8): the re-issued `SE-2` terms. The two questions v13 posed (`Q1`, `Q2`) are `auto` under rule 6 (§5.1) |
| Mode | read-only. The only files this step writes are this plan and its contributions record. No `spec/`, `orchestration/`, `acpgen/`, `tests/` or other `docs/` byte was written |

---

## 0. Revision history

**v14 (this document)** — the nine-seat consultation return, re-measured at `6585a3c`. In order:

1. **`A1` is withdrawn and the base is recomputed** (`DC-1`, `AR-1`, `DV-2`). The operator's text is *committed* at `1aaa4e2`, so nothing can be parked and no landing starts green; `L2` **replaces a committed paragraph**. The pass now records **three** blobs, not two, and the middle one is labelled *never gated* (§1.1, §9).
2. **`L0` is a re-pin-only landing and it goes first** (`AR-5(d)`, §3). `AGENTS.md`'s re-pin procedure forbids the next landing before a verdict exists at the new blob, and a pin that is red for an unattributable cause says nothing about the write it is meant to guard.
3. **The carrier gains three cells and loses a letter** (`AR-2`, `AR-3`, `SS-6`): the register is one unnumbered level-2 section with a **nine**-cell header row, one `DEV-nn` series for both parts, and the part in its own `Part` cell. The designer's artifact rows are renamed `DES-01`…`DES-03` so one token has one meaning.
4. **The DEV clause keeps the operator's two sentences and is narrowed by severity, not by date** (`D-48`, `SS-4`): critical, high, medium without proven non-exploitability, a CISA KEV entry and an unrecorded severity still block. Its standalone `*Check:*` line is deleted and folded into `R-A-10`, restoring the 14/14/14 budget the operator's write broke (`SS-1`, `SS-3`).
5. **The register is append-only and no write is opened for a row alone** (`AR-5`), which is the only way the clause stops being self-cancelling under the standing blob-pin rule.
6. **The write records its own consequence** (`AR-6`): it touches `R-A-01`(d) and `R-A-03`, so `SE-2`'s earlier expiry event (b) fires at the blob it produces. `SE-2` reads `EXPIRED — re-decision required`; `SE-1` is carried unchanged; §11.2 is not edited.
7. **The mask is one edit site, masking before `clip()`, and the reader stays truthful** (`D-49`, `DV-1`): `keep_raw` returns the line **masked**, `transcript --raw` prints it masked and **unlabelled**, and two gates (read-time and render-time) both stay in place. Mask-after-clip was measured to leak a partial provider key (`DV-4`).
8. **A second code defect joins the row**: `views.follow_transcript`'s rotation branch re-seeds its offset from the `.gz` **compressed** size and silently drops a record across a rotation (`DA-2`). It is repaired in `L1`, where the loop is already being rewritten.
9. **`R-2` is narrowed to one site and `R-3` is rewritten, not dropped** (`DC-2`, `DC-3`): `closure:960` is a true, pass-scoped sentence; the pin note still says *eight* locators where the module declares **nine**.
10. **`R-8` is added** (`DC-5`): three sentences of the release document are refuted at the base — the review row says *revision 2*, the shipped-blob measurement names `a0a9c41`, and *"No red test remains on this host"* is false.
11. **`R-6` grows from four rows to thirteen** (`DC-9`): the range `3fcf7ef..HEAD` holds **22** commits and the per-landing table grades **9**, so the promise becomes a `comm` command that must print nothing.
12. **Three files lose their second writer** (`DC-10`): `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/spec-blob-pin.md` and `docs/releases/v2.3.0.md` each get one author per landing; the pass gains a task note of its own and a post-plan review append.
13. **`test_spec_truthup` is green today with the operator's defective clause in the file** (`AR-8`): every change of the write therefore needs a planted control, and "truthup green" alone is no longer an acceptance sentence.
14. **The GUI live tail's `RAW` parity becomes a named debt, not a promise** (`AR-N1`, `DV-4`, `D-64`): both GUI paths drop a stored non-JSON line, and no sentence may claim five-surface parity for `RAW`.
15. **Every numeral carries its commit** (`D-53`, `DC-13`): three legal forms for a test count, four cases that redden on a bare one, and no total typed against a head.

- **v13** — the seven-follow-up return at `9cbd867`, with `A1` parking an uncommitted authority write. Superseded on the base, on the carrier's cells, on the namespaces and on the order.
- **v12** ([closure plan](acpgen-v2.3.0-closure-plan.md)) — the run-entry-phase landing. Kept unedited as the record.
- **v11 and earlier** — superseded; their line numbers and hashes are not citable.

---

## 1. Baseline, measured at `6585a3c`

### 1.1 The tree, and the three blobs it has carried

| Measurement | Command | Value |
| --- | --- | --- |
| Head | `git rev-parse HEAD` | `6585a3c` (`1aaa4e2` is its parent) |
| Worktree | `git status --porcelain` | 0 lines |
| Authority, on disk | `sha256sum` / `wc -l` | `5364a72a…` / **3251** |
| Authority, pinned | `tests/test_spec_blob_pin.py` | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237** at `PINNED_COMMIT` `5ce5d71` |
| Component spec | `sha256sum` / `wc -l` | `8140ed22…` / 127 |
| Full suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests`, `FAILED (failures=1, skipped=11)`, exit 1 |
| The one failure | the same run | `test_spec_blob_pin.AuthorityBlobPinTests.test_the_authority_blob_is_the_pinned_blob`: `'5364a72a…' != 'ef668c20…'` |
| Range the record must grade | `git rev-list --count 3fcf7ef..HEAD` | **22** commits; the per-landing table grades **9**, so **13** are ungraded |

Three blobs, and the middle one is the hole this plan repairs:

| Blob | Lines | Where | State |
| --- | --- | --- | --- |
| `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` | 3237 | `5ce5d71` — the blob the ITSO verdict was granted at (`6639bbf`, recorded at `4196d37`) | **void for every later blob**: no earlier verdict carries over (`AGENTS.md`, standing blob-pin rule) |
| `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` | 3251 | `1aaa4e2` — the operator's `Environment` row and DEV clause, 14 insertions, one path | **never gated, never pinned**, and it moved the blob with no re-pin record and no `CHANGELOG` entry |
| the `L2` blob | measured | the pass's own write | the one a verdict must be issued at, in `L4` |

**The tree is red before this plan runs, and the red is attributable.** No landing may claim `failures=0` before `L3`; `L0` exists to make the red attributable to one cause again.

### 1.2 The code and record defects the pass closes

| Id | Class | Measured evidence |
| --- | --- | --- |
| `C-1` | code, blocking | `orchestration/views.py:249` calls `render(...)`; the import list at `:16-20` carries `render_stream` and not `render`; the first appended line of `transcript --follow` raises `NameError: name 'render' is not defined`, which `__main__.py:679` does not catch, so the operator sees a traceback and exit 1. No test reaches the delta: both follow helpers (`test_orchestration_transcripts.py:698-707`, `test_orchestration_redaction.py:207-210`) raise `KeyboardInterrupt` on the **first** poll tick |
| `C-2` | code, blocking | `views.follow_transcript`'s truncation branch re-seeds `offset` from `backing_file(...).stat().st_size`, which for a rotated attempt is the `.gz` **compressed** length; the next poll returns `('', <gz size>, False)` and a record appended to the live file is dropped silently. `monitor._refresh_tail` already binds `(st_dev, st_ino)`; the CLI path does not (`DA-2`) |
| `BLK-RAW-UNMASKED` | security, Medium, blocking | `transcripts.raw_line()` is `f"RAW {clip(text)}"`; a stored non-JSON line prints verbatim on pretty mode, `--follow`, the MCP tool and `transcript --raw`, while `redact_text` of the same string returns the masked form. Not consignable (`agents/itso.md` §3) |
| `R-1`…`R-7` | record, blocking | the review's pass-5 set, still open at `6585a3c` |
| `R-8` | record, blocking | `docs/releases/v2.3.0.md:12` says the review is at *revision 2*; `:13`/`:461-464` claim `git diff --name-only 5ce5d71..a0a9c41 -- spec/` still covers what ships; `:371` says *"No red test remains on this host"* |

`C-1` is **not** a disclosure: `read_lines_from` re-redacts at read time (`transcripts.py:613`) and `_render_record` redacts again (`:991`), so the delta never carried an un-masked record. Its remedy is right for the two reasons the review missed — a dead code path, and a `RAW` parity gap — and `L5` records the refutation rather than inheriting the premise (`IS-7`).

### 1.3 What the DEV clause breaks as it sits

| # | Defect | Measurement |
| --- | --- | --- |
| 1 | its own check cannot pass | `grep -c 'DEV environment — recommendations after implementation'` → **2**, not the declared 1 (the title and the check both carry the literal) |
| 2 | the named carrier cannot hold a row | Part A §13 is keyed by `v1.x` under `R-A-05` (`grep -c '^| v1\.'` → 11, and the truthup case pins the ordered identifier list); Part B §16 has no status column (`S1-21`) |
| 3 | it breaks the file's normative budget | `grep -c '^\*\*R-A-'` → 14, uppercase keywords → 14, `grep -c '^\*Check:\*'` → **15**: the operator added a 15th marker and a 15th obligation item |
| 4 | it classifies findings by **date**, not severity | *"every ITSO recommendation raised after the implement pass"* would consign a Medium finding, which `agents/itso.md` §3 forbids |
| 5 | it has no disposition, no reopen condition and no bound | a consignment that never closes is indistinguishable from a dropped finding (`agents/team_lead.md` rules 7(b)/8) |
| 6 | it landed as a revision with no `S1` item | `R-A-10` requires exactly one; `grep -cE '^[0-9]+\. \*\*S1-'` → 23 |

### 1.4 The count ledger, per module, measured at `1aaa4e2`

| Module | Cases | State |
| --- | --- | --- |
| `test_orchestration_transcripts` | 57 | OK |
| `test_orchestration_redaction` | 44 | OK |
| `test_spec_truthup` | 43 | **OK — with the operator's defective clause in the file**: the front matter is in no counted block |
| `test_spec_blob_pin` | 26 | **FAILED (failures=1)** |
| `test_design_checklist` | 31 | OK |
| `test_release_docs` | 19 | OK |
| discovery | **1419** | `FAILED (failures=1, skipped=11)` |

Per-landing deltas are **measured at the landing and never typed ahead** (`D-53`, `D-67`); the table above is the base, not a prediction.

### 1.5 What this plan does not claim

No Part A §12 test count, pass rate or "all green" (`R-A-08`, `NT-PARTA-SUITE`); no POSIX at-rest permission result (`os.umask(0o022)` → `0o0` on this host); no Tk rendering, no MCP stdio session, no real ACP backend, no Oracle, ODT, browser or WCAG evidence. Every record this pass writes carries the sentence: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real Tk rendering, a real ACP backend process and Oracle/ODT/browser execution are not verified on this host, and nothing below asserts them."*

---

## 2. Scope

**In scope**, and nothing else:

1. `L0` — the re-pin to `1aaa4e2`'s blob, with its record and the gate verdict re-issued at it.
2. `L1` — `C-1`, `C-2`, `BLK-RAW-UNMASKED` and their tests, in `orchestration/transcripts.py`, `orchestration/views.py` and two test modules.
3. `L2` — the one `spec/` write: the corrected DEV clause, the register carrier, the members that carry its obligations, the mask norms, `S1-24`, `SE-2`'s expiry sentence, and the `Status` row's namespace sentence; plus the truthup cases and planted controls that make each change falsifiable.
4. `L3` — the second re-pin, with `FRONT_MATTER_FIELDS` and the register's heading locator.
5. `L4` — the spec-gate verdict and the ITSO verdict re-issued **at the post-`L3` blob**.
6. `L5` — the record corrections `R-1`…`R-8`, the per-landing tables, the advisories, and the pass's own task note.
7. `L6` — the design record, the release document sections, the `CHANGELOG` entries and the four numeral-control cases.

**Out of scope, and named so a reviewer can hold the line:**

- **Any `spec/` write beyond `L2`'s one commit.** A second write is a second blob, a second re-pin and a second verdict.
- **Any edit inside `### 11.2 Run entry phase`.** `R-A-14`'s expiry event (b) names it; repairing `§11.6 #4` there would end `SE-1`/`SE-2` as tidiness.
- **The six non-blocking findings of review §11.6.** None blocks, and repairing one of them (`#4`) is prohibited.
- **Part B, `acpgen/`, `achat/`, the state store, the migration contract and the `DB-nn` debts.** No landing names one of those paths; `AC-13`/`AC-14` prove the negative.
- **The GUI's `RAW` parity** (`D-64`): a named debt, not this row.
- **Any merge, push, version branch or tag.** That is `AGENTS.md`'s integration procedure and the operator's authorization.
- **A 15th requirement id, a 15th uppercase keyword, a 15th check marker, a new `v1.x` row, a component bump or a `Version` bump.** Each is a red.

---

## 3. Task order and ownership

Order, each arrow a hard gate: `L0` → `L1` → `L2` → `L3` → `L4` → `L5` → `L6`.

**Authorship and committer.** One role **authors** each file across the pass; one **committer** commits each landing. A landing may carry several files with different authors only when no file has two authors; the landing's acceptance has one owner.

| Landing | Owner | Files (author) | Depends on | Review gate |
| --- | --- | --- | --- | --- |
| `L0` | `developer` | `tests/test_spec_blob_pin.py` (developer); `docs/tasks/acpgen-v2.3.0-dev-consignment.md` §1-§2, new (documentalist) | — | `tester`; the gate verdict text supplied by `spec_specialist` |
| `L1` | `developer` | `orchestration/transcripts.py`, `orchestration/views.py`, `tests/test_orchestration_transcripts.py`, `tests/test_orchestration_redaction.py` (all developer) | `L0` | `tester` + `itso` (the mask is a security control) |
| `L2` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py` (both spec_specialist) | `L1` | spec gate re-run; `architect` for the carrier; `itso` for the severity scope |
| `L3` | `developer` | `tests/test_spec_blob_pin.py` (developer); the note's §2 after-measurement (documentalist) | `L2` | `tester` |
| `L4` | `itso` | `docs/tasks/acpgen-v2.3.0-itso-verdict.md`, new (itso); `docs/tasks/spec-blob-pin.md` §5 gate node (spec_specialist) | `L3` | `team_lead`; the §1 vulnerability consultation quoted |
| `L5` | `documentalist` | `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `docs/dependency-advisories.md`, `docs/tasks/spec-blob-pin.md` (`R-3`'s sentences), the note's §3-§11 (all documentalist) | `L4` | `team_lead` + `spec_specialist` (citation sweep by heading) |
| `L6` | `product_designer` (design) / `documentalist` (release) | `docs/design/as-built/transcript-renderer.md`, `docs/design/demo/demo.py`, `docs/design/demo/expected/13`, `tests/test_design_checklist.py` (product_designer); `docs/releases/v2.3.0.md`, `CHANGELOG.md`, `tests/test_release_docs.py` (documentalist) | `L5` | `tester`; `team_lead` approval |
| after `L6` | the review step | `docs/tasks/acpgen-v2.3.0-review.md` (`## 12`) | `L6` | the `tester` and `itso` sessions that write it; **not a landing of this plan** |

### 3.1 `L0` — the re-pin that restores attributability

- **Contents.** `PINNED_COMMIT` = `1aaa4e2` (the commit that carries the blob), `AUTHORITY_SHA256` = `5364a72a…`, `AUTHORITY_LINE_COUNT` = **3251**, `MONITORING_*` unchanged. The note's §1-§2: the base, the three-blob table, the re-pin record with the words **never gated** against `5364a72a`, and the gate verdict **quoted**, which is a refusal (`AN-1`…`AN-3` of `spec_specialist`).
- **No `D-50` here.** The front-matter block rides `L3`, so `L2`'s declared red stays one failure with one cause.
- **Acceptance.** `-m unittest test_spec_blob_pin` → `Ran 26 … OK`; the full suite → `Ran 1419 tests`, `OK (skipped=11)`, exit 0; the three constants equal `sha256sum`/`wc -l` of the file and `git show 1aaa4e2:spec/acpgen_and_monitor.spec` agrees.
- **A refused gate at `5364a72a` is a successful `L0`**: the invariant being restored is *a verdict exists at the pinned blob*, not *the verdict is favourable*.

### 3.2 `L1` — the two code defects and the mask

- **`C-1`'s shape, ruled by measurement.** `views.py:231` becomes `read_transcript_from(path, offset, keep_raw=True)`; `:240-249` (the `new_records` loop and `lines = render(new_records, width=width)`) is deleted and replaced by `lines = render_text_lines(text, width=width)`. `render` is then referenced nowhere in `views.py`. "Import `render` and keep the loop" is refused: `read_lines_from` **drops** a non-JSON line before `render` could see it, and `render` takes records, so option B would re-introduce a second renderer in the delta — the one thing `R-A-02` forbids.
- **`C-2`'s shape.** The loop holds the `(st_dev, st_ino)` identity of the file its offset came from, and treats a changed identity or a backing file smaller than the offset as truncation: it re-reads the window through `read_transcript_details` and re-seeds the offset from **that** file. An offset measured on a `.gz` archive is never applied to the live JSONL, because one is a compressed length and the other an uncompressed position.
- **The mask, one edit site.** `transcripts.raw_line()` → `f"RAW {clip(redact_text(text)) or MISSING}"`. Pretty mode, the `--follow` window, the `--follow` delta, the MCP tool and the external renderers inherit it from that one expression. `views.transcript_text(raw=True)` masks its non-JSON branch **unlabelled** (`redact_text(entry["raw"])`), because `--raw` is the stored text and a `RAW ` prefix would give one surface two contracts. Masking precedes `clip()`: clip-then-mask was measured to print `sk-ABCDE...`, five characters of a provider key, because `_PREFIXED` needs eight characters after `sk-`.
- **`keep_raw` returns the line masked.** `read_lines_from(path, offset, *, keep_raw=False)`: a non-JSON line yields nothing when off (today's behaviour) and the line through `redact_text()` when on; `new_offset`, the torn-line rule and `truncated` are unchanged. The reader's docstring sentence *"Lines are re-redacted at read time"* stays true. `read_transcript_from` forwards the keyword. `monitor` keeps the default; `external.py` needs no edit (it inherits through `raw_line()`); `mcp.py`, `__main__.py` and the quota constants are untouched.
- **Docstrings that must change** (a docstring that promises what the code does not do is how this defect survived four reviews): `raw_line`, `read_lines_from`, `read_transcript_from`, `render_text_lines`, `views.follow_transcript`, `views.transcript_text` (delete *"stays verbatim"*), the `transcripts` module docstring (*one* redaction gate covering records and stored lines), and one comment in `views._redacted`.
- **Tests.** New class `FollowDeltaTest` in `test_orchestration_transcripts.py` (57 → 60): the first appended record renders the same line the window shows; a stored non-JSON line appended after the window renders `RAW not json at all`; a planted control with `redact_text` patched to identity reddens both. In `test_orchestration_redaction.py` (44 → 46): the delta masks every closed key name; the `RAW` line is masked on the four surfaces that carry it, **and the pane carries none** (`D-64`). The harness appends on tick 1 and stops on tick 2, because `follow_transcript` sleeps before it reads. Two cases for `C-2`: a rotation mid-follow renders the window and then the next live record **exactly once** (red today), and N appends across a rotation yield N rendered records.
- **Acceptance.** Both modules green with their new counts; the full suite `FAILED (failures=1, skipped=11)` whose sole failure is the pin — the declared red `L3` discharges; the red proof at `1aaa4e2` recorded with its `NameError` line.

### 3.3 `L2` — the one `spec/` write

- **Contents, in document order.** (i) The corrected DEV clause replacing the operator's eleven-line block, keeping both of its substantive sentences (§6.1). (ii) The register section inserted after the `S1` record's closing `---`, before `## Part C` (§6.2). (iii) `R-A-10`'s members list carrying the consignment record obligation, no second keyword (§6.3). (iv) `R-A-01`(d), `R-A-02`'s check and `R-A-03`'s surface sentence: masking precedes clipping, `--follow` and `transcript --raw` are named, a stored non-JSON line is one string value so the shape set is its gate (§6.4). (v) `R-A-05`'s discriminator against a fixed row and the `Status` row's namespace sentence (§6.6). (vi) `S1-24`, which also records that the write fires `SE-2`'s earlier event (b) (§6.5). (vii) The truthup cases and planted controls of `AC-17`…`AC-20`.
- **The `Status` row is corrected because the write makes it false**: it says *"this row names both namespaces"* while the file is about to carry three (`v1.x`, `S1-nn`, `DEV-nn`).
- **Acceptance.** One `spec/` path in the commit; `grep -c '^\*\*R-A-'` → 14; keywords → 14; `grep -c '^\*Check:\*'` → 14; `grep -c '^| v1\.'` → 11; `grep -c '^\*\*DEV environment'` → 1; the DEV literal → 1; `grep -c '^## '` → 45; `delivery.spec_release('.')` → `v2.3.0`; `test_spec_truthup` green **and** four planted controls red; the full suite reports exactly one failure, the pin.

### 3.4 `L3` — the second re-pin, with the front-matter gate

- **Contents.** `PINNED_COMMIT` = the `L2` commit (never its own — the constant must name a commit that already carries the blob), `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` **together**, from the file; `FRONT_MATTER_FIELDS` declaring the `Environment` cell (`DEV`), the column-0 clause lead-ins by `Counter` equality, and per clause one required body phrase; the register's heading locator appended to `DECLARED_HEADINGS`; the note's after-measurement.
- **Why a separate declaration.** `DECLARED_HEADINGS` keys on a section number and a title prefix; the front matter carries no heading at all, so the sha256 was the only control that noticed `1aaa4e2`. `Version` and `Date` are **not** declared: they churn and the sha256 covers them.
- **Acceptance.** `-m unittest test_spec_blob_pin` → `Ran 27 … OK`; a planted `PROD` reddens the front-matter case; a `Version` bump reddens **only** the sha256; a planted deletion of the register heading reddens the heading set; the full suite → `OK (skipped=11)`, the first green suite of the row.

### 3.5 `L4` — the verdicts at the new blob

- **Contents.** The spec gate re-run at the `L2` blob and the `L3` commit; the ITSO verdict re-issued **at that blob and that commit**, naming NVD, GHSA, OSV and the CISA KEV catalogue with URLs and UTC stamps for the exact reviewed commit, and the closure it consulted (`ruamel.yaml`, `pytest`, `requirements.lock`). An unreachable source makes the verdict **`BLOCKED`**, not "withheld with a note" (`agents/itso.md` §1). `SE-1` is re-affirmed unchanged; `SE-2` reads expired and its re-issue is the operator's act (§8).
- **Acceptance.** Every record names the new blob, the `L3` commit, the interpreter, the platform and the umask; a record naming `ef668c20`/3237 is red; the verdict token is one of `GRANTED`/`WITHHELD`/`BLOCKED`; `git grep -n 'GRANTED' -- docs/tasks docs/releases | grep -v WITHHELD | wc -l` → 2, one per verdict, each with its own blob and commit.

### 3.6 `L5` — the record corrections

- **Contents.** `R-1` as a three-class sweep (live currency claim / dated record / standing disclaimer) with one template per class and an anchor on every surviving sentence; `R-2` narrowed to `closure:832` with `:960` left byte-unchanged and the reason stated; `R-3` rewritten to the **nine** locators (four numerals: `spec-blob-pin:141`, `:492`, `:497-498`, `acpgen-v2.3.0.md:655`); `R-4` two sentences; `R-5` the Mermaid node; `R-6` four rows **plus** the nine declared non-graded rows of `§2.1` plus the `comm` command; `R-7` the current figure with its commit; `R-8` the three release-document sentences; the `RC-1`/`ID-1` rename at five sites; `DOC-2`'s four corrections and five keeps (the `CHANGELOG` site is `:406`, not `:382`); `DOC-3` both forms (pinned at `9fdc424`, measured at the `L5` commit); the pass's task note §3-§11 with its decisions register and its consigned/bypassed register.
- **Acceptance.** No `tests/`, `spec/`, `orchestration/`, `acpgen/` path in the commit; the suite count unmoved; `git grep -c 'open until' -- docs` → 0; the `comm` command prints nothing; every surviving `owed` line carries a commit or a blob.

### 3.7 `L6` — the design record, the release document, the changelog

- **Contents.** The as-built `--follow` row names the entry point the shipped code calls (`render_text_lines` through the keep-raw reader), the `RAW` row carries the masked form, and a `test_design_checklist` case asserts both; the demo's `--follow` capture is produced by `views.follow_transcript` (window plus one appended record), and `expected/00`-`11`, `15`, `16` stay byte-identical so no Part B golden moves under a claim that Part B was untouched; the release document gains five sentences in **existing** sections (§3.2 the operator-visible change, §5 the red/green pair, §6.1 the register **pointer** and its empty state, §7 three limits, §9 two *not claimed*), never a `### 8.1` and never a copy of a register row; `CHANGELOG.md` gains one bullet in each of the existing `### Fixed`, `### Security` and `### Changed` lists plus one dated line for `1aaa4e2`; `tests/test_release_docs.py` gains the four numeral cases, which redden at `6585a3c` and green after the landing.
- **Acceptance.** `test_design_checklist` 32 and `test_release_docs` green with its new count; `docs/design/demo/expected/` diff ⊆ {`12`, `13`, `14`}; the five `[Unreleased]` category headings unchanged in count; the design ids are `DES-01`…`DES-03`; `git grep -c 'DEV-A-' -- docs spec` → 0.

---

## 4. Acceptance checks

Every row is executable on the acceptance host unless marked. `R` = what must redden. `Base` = the commit the value was measured at.

| Id | Check | Command | Expected | R |
| --- | --- | --- | --- | --- |
| `AC-01` | base reproduced | `git rev-parse HEAD`; `git status --porcelain`; `sha256sum spec/acpgen_and_monitor.spec` | `6585a3c`; 0 lines; `5364a72a…` | a dirty tree or a moved blob at the start of any landing |
| `AC-02` | the one red is the pin | full suite | `Ran 1419 tests`, `FAILED (failures=1, skipped=11)`, the id `…AuthorityBlobPinTests…` | a second failing id, or `failures=0` before `L3` |
| `AC-03` | `L0` re-pins | `-m unittest test_spec_blob_pin`; `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| sha256sum` | `Ran 26 … OK`; `5364a72a…` | a constant that names a commit whose blob differs |
| `AC-04` | the gate verdict exists at the blob | the note's §2 | refusal quoted, naming `5364a72a`/3251 and the three defects, and the words **never gated** | a verdict naming `ef668c20`, `9cbd867` or `6524cbf` |
| `AC-05` | `C-1` red before, green after | the two delta cases at `1aaa4e2` in a scratch export, then at `L1` | `ERROR`/`NameError: name 'render' is not defined`, then `OK` | a case that was never red |
| `AC-06` | the delta renders one line per record | `-m unittest test_orchestration_transcripts.FollowDeltaTest` | `Ran 3 … OK`, the literal `14:10:43 <- session/update  AGENT …` present | a `Traceback` on stdout or stderr |
| `AC-07` | `RAW` on the delta | the same class | `RAW not json at all`, one line | zero lines, or the line absent |
| `AC-08` | the planted control | the same class, `redact_text` patched to identity | the case fails | a mask no test can remove |
| `AC-09` | the mask, four surfaces, secret absent | `test_orchestration_redaction` | secret absent on pretty, `--follow`, MCP text and `--raw`; `***REDACTED***` where `MAX_TEXT` allows | the secret on any surface; a marker asserted where clipping legitimately removes it |
| `AC-10` | the pane carries no `RAW` line | the same module | explicit assertion on reset and delta | a claim of five-surface parity |
| `AC-11` | the checkpoint | the two `C-2` cases | rotation → window again, then the next live record exactly once; N ⇒ N | a silently dropped record, or `truncated=False` across a rotation |
| `AC-12` | the spec budget | `grep -c '^\*\*R-A-'`; `grep -o 'SHALL' \| wc -l`; `grep -c '^\*Check:\*'`; `grep -c '^\| v1\.'` | `14`; `14`; `14`; `11` | any other value |
| `AC-13` | the register's shape | `grep -n '^## Post-implementation recommendation register (DEV consignment)$'`; the header row; `grep -c '^\| DEV-'` | one heading; the nine declared cells; `0` | a row at this landing; a six- or seven-cell header |
| `AC-14` | the write touches nothing else | `git diff --name-only <L2>^..<L2> -- spec/`; `git diff <L2>^..<L2> -- spec/ \| grep -c 'Run entry phase'` | one path; `0` | a second `spec/` path; a changed line in §11.2 |
| `AC-15` | every change of the write is falsifiable | four planted controls on copies: `\| v1.18 \|`; a 16th `*Check:*`; `DEV-04` after `DEV-05`; an emptied `Owner` | each reddens its named case | a change no case can see |
| `AC-16` | the DEV clause | `grep -c '^\*\*DEV environment'`; the literal; `grep -c '^## '` | `1`; `1`; `45` | the literal counted twice (the defect this repairs) |
| `AC-17` | the severity scope | the clause text against `agents/itso.md` §3 | all four consignable grades and all four exclusions named; no `non-blocking by definition` | a Medium finding consignable |
| `AC-18` | the re-pin at `L3` | `-m unittest test_spec_blob_pin`; `sha256sum`/`wc -l` | `Ran 27 … OK`; the constants equal the file | a sha moved without the line count |
| `AC-19` | the front-matter gate can redden | planted `PROD`; planted `Version` bump | front-matter case red; sha256 only | a gate that cannot redden, or one that churns per release |
| `AC-20` | `SE-1`/`SE-2` field-wise equal | the three carriers' six-field rows; `delivery.spec_release('.')` | equal; `v2.3.0` | a carrier that diverges; a third carrier copy of a register row |
| `AC-21` | `SE-2`'s expiry recorded | `grep -c 'EXPIRED — re-decision required'`; `git diff 1aaa4e2 -- spec/ \| grep -c 'Residual scope\|Reopen trigger\|Expiry (UTC)'` | the count rises by 1; `0` | a rewritten §11.2 field, or a live `SE-2` after a write that ended it |
| `AC-22` | the verdicts | `git grep -n 'GRANTED' -- docs/tasks docs/releases \| grep -v WITHHELD \| wc -l`; the records' fields | `2`, one per blob and commit; blob + commit + interpreter + platform + umask | a verdict naming a superseded blob; `GRANTED` with a noted unreachable source |
| `AC-23` | the record sweep | `git grep -nE '\bowed\b' -- docs/tasks/… docs/dependency-advisories.md`; `git grep -c 'open until' -- docs` | every hit is a dated record or a disclaimer carrying a commit/blob; `0` | a live present-tense "owed" |
| `AC-24` | no commit is ungraded | the `comm` command; `git rev-list --count 3fcf7ef..HEAD` | no output; the row count equals the printed count | an ungraded commit; a row whose paths do not match `git show --name-only` |
| `AC-25` | the numerals | `test_release_docs`' four new cases | green after `L6`, red at `6585a3c` | a bare count in a Mermaid node, a heading or a sentence without a commit |
| `AC-26` | a documentation landing moves no count | `git show --name-only <L5>`; the suite before and after | no `tests/`, `spec/`, `orchestration/`, `acpgen/` path; the same `Ran N` | a count that moves on a docs-only commit |
| `AC-27` | no collateral path | `git diff --name-only <base>..<L6>` ∩ `orchestration/(state\|control\|sandbox\|mcp\|external)\.py`, `acpgen/`, `achat/`, `tests/test_(orchestration_state\|orchestration_phase_migration\|acpgen_)` | empty | any hit |
| `AC-28` | every landing's file list is its diff | `git diff --name-only <landing>^..<landing>` per landing | equals the file list of §3 | an undeclared path |

Checks that cannot run on this host and are therefore **stated, not claimed**: POSIX `0700`/`0600` (`AC-29`, WSL-only), Tk rendering and the pane's appearance (`AC-30`, no display), a real ACP backend (`AC-31`), Oracle/ODT/browser (`AC-32`, blocked codes stand).

---

## 5. Decisions

Numbering continues from `D-54`. Each is `auto` under rule 6 with its determining authority cited, except the one operator act of §8.

| # | Decision | Basis |
| --- | --- | --- |
| **D-55** | **The base is `6585a3c`; `A1` is withdrawn.** The write replaces a **committed** paragraph; nothing is parked. The pass records three blobs and labels the middle one *never gated* | measured (`git show --stat 1aaa4e2`; `git status --porcelain` → 0); `DC-1`, `AR-1`, `DV-2` |
| **D-56** | **`L0` (re-pin only) lands first**, then `L1`, then `L2`+`L3`. A declared-red `L1` first is refused: the procedure says "before the next landing", and a pin red for an unattributable cause grades nothing | `AGENTS.md` re-pin procedure; `AR-5(d)`; `D-52` |
| **D-57** | **The carrier is one unnumbered level-2 section with a nine-cell header row** (`ID / Part / Recommendation (as raised) / Owner / Acceptance check / Raised at / Reopen condition / Bound (UTC) / Disposition`), `Disposition` last so exactly one cell is ever edited | `AR-2`; `itso` (`reopen condition`, `bound`); `analyst` (`raised at`); `spec_specialist` (placement) |
| **D-58** | **One namespace per meaning**: register rows `DEV-nn` (both parts, part in the `Part` cell), designer artifacts `DES-01`…`DES-03`, and no landing identifier inside the authority | `AR-3`, `SS-6`, `itso NB-1`; measured `grep -rn 'DEV-[AB]-'` → 0 |
| **D-59** | **The clause is narrowed by severity, keeping the operator's two sentences**; its standalone `*Check:*` is deleted and folded into `R-A-10`, restoring 14/14/14 | `D-48`, `D-54`, `SS-4`, `SS-1`, `SS-3` |
| **D-60** | **The register is append-only and no write is opened for a row alone.** A row rides the next write any other reason requires; the verdict endorses the transcription or refuses it and never re-words it | `AR-5`: otherwise every consignment voids its own verdict |
| **D-61** | **The write records its own consequence**: `SE-2` reads `EXPIRED — re-decision required` at the blob it produces; its six fields are not rewritten; `SE-1` is carried unchanged; §11.2 is untouched | `R-A-14` earlier event (b); `IS-5`, `AR-6`, `analyst AN-10` |
| **D-62** | **The mask is one edit site, before `clip()`**; `keep_raw` returns the line **masked**; `transcript --raw` prints masked and **unlabelled**; two gates stay | `D-49`, `DV-1`, `DV-4`; measured leak of `sk-ABCDE...` under clip-first |
| **D-63** | **`C-2` is repaired in `L1`**, not recorded: the loop is already being rewritten and a rotation silently drops a record | `DA-2`; rule 2 (a restartability gap is not shipped open); `AC-11` |
| **D-64** | **The GUI pane's `RAW` parity is a named debt, not this row**: both GUI paths drop a stored non-JSON line, no sentence may claim five-surface parity, and the pane's fix is the next change to `monitor._tail_reset` | `AR-N1`, `DV-4` (architect recommendation, rule 1); no widget change in this pass |
| **D-65** | **`R-2` is narrowed to `closure:832`; `R-3` is rewritten to nine locators; `R-1` is a three-class sweep; `R-8` is added** | `DC-2`, `DC-3`, `DC-4`, `DC-5`: each measured, and each remedy refused if it would falsify a dated record |
| **D-66** | **`R-6` becomes thirteen graded rows plus nine declared non-graded rows plus a `comm` command** | `DC-9`: 22 commits in range, 9 graded today |
| **D-67** | **One author per file, one committer per landing**; the pass gains `docs/tasks/acpgen-v2.3.0-dev-consignment.md` and the review append is not a landing | `DC-10`; `AGENTS.md` "one writer per task note" and "disjoint file ownership" |
| **D-68** | **The release document carries a pointer, not a copy**: §6.1 names the authority's heading, its empty state and its disposition rule, and no register row appears in it | `DC-11`; the carriers must not multiply (`AC-20`) |
| **D-69** | **Three legal forms for a test count** and four cases that redden on a bare one; no numeral is typed against a head | `D-53`, `DC-13`, `R-A-08`, `AR-8` |
| **D-70** | **`Q1` and `Q2` are `auto`**: `Q1` = fix `BLK-RAW-UNMASKED` in `L1` (`auto (recommended, itso)` — a Medium finding blocks under §3, rule 2 forbids overriding it, and the clause itself refuses to consign above low); `Q2` = `9cbd867` stays where it is, is graded in `§2.1` as another task's landing, and is never rewritten (`auto` — `AGENTS.md` branch rules; a published commit on a shared branch is not removed) | `IS-4`, `TL-6.1`, `AR-6`; `AGENTS.md` "Git hygiene" |

---

## 6. The texts this pass writes

The full wording is in the contributions record, [`acpgen-v2.3.0-dev-contributions.md`](acpgen-v2.3.0-dev-contributions.md), by seat and by finding id. The four blocks a reviewer must be able to read here are these.

### 6.1 The corrected DEV clause (replaces `1aaa4e2`'s block, §2 authority)

```text
**DEV environment — recommendations after implementation.** While the
`Environment` row above reads `DEV`, a recommendation the ITSO raises after the
implement pass is consigned for the next release and does not block the delivery
of the DEV release: it is recorded here with its wording, its owner and its
acceptance check, as one row of the
`Post-implementation recommendation register (DEV consignment)` section, in the
register of the part it concerns, and in no increment row of §13. The rule
carves nothing out of the ITSO zero-tolerance decision rules (`agents/itso.md`
§3): a finding that is blocking under those rules when the DEV verdict is issued
still blocks the delivery, and only a finding the ITSO grades informational, an
observation, a warning or an alert, or low severity with an evidence-backed
remediation plan, is consigned forward to the next release - a critical finding,
a high finding, a medium finding, a CISA KEV entry and a finding whose severity
the ITSO has not recorded are never consigned, and each of them still blocks.
```

Kept verbatim from the operator's text: the title, *"recorded here with its wording, its owner and its acceptance check"*, *"for the next release"*, *"The rule carves nothing out of the ITSO zero-tolerance decision rules (`agents/itso.md` §3)"*, and *"a finding that is blocking under those rules when the DEV verdict is issued still blocks the delivery"*. Changed: the carrier noun, the discriminator (severity, not date), and the deletion of the `*Check:*` line whose own literal made it return 2. Withdrawn explicitly in `S1-24`: *"in the increment register of the part it concerns"*, because no increment row can hold a recommendation.

### 6.2 The register section

```text
## Post-implementation recommendation register (DEV consignment)

The one carrier for a recommendation consigned under the DEV clause of the
header table. Both parts share the section, and the `Part` column tells them
apart. A row's identifier is `DEV-nn`, one series for the whole file and never
reused, so no row collides with an increment identifier of §13 (`R-A-05`), with a
requirement id or with an `S1` item. The `Part` cell names the part whose text
the recommendation would amend. A row is written by the landing that records the
consigning verdict, quotes the recommendation in the ITSO's own words at the
commit the row names, and is edited only in its disposition cell; a correction is
a new row that the older row's disposition names. The verdict at the resulting
blob endorses that transcription or refuses it; it never re-words it. No write is
opened for a row alone: a row rides the next write any other reason requires. The
`Disposition` cell names the reopen condition while the row is open; once fixed
it names the requirement id, `S1` item or increment row that fixed it, because a
fixed item is never left reading as a live consignment. A row is disposed of
before the release that follows this DEV release is cut, and a row still open at
that cut is a blocking finding rather than a consigned recommendation. While
nothing is consigned the table carries its header row and no data row. This
section carries no requirement id and no acceptance check of its own:
`R-A-10`'s member (g) carries the obligation and its check.

| ID | Part | Recommendation (as raised) | Owner | Acceptance check | Raised at | Reopen condition | Bound (UTC) | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

Three constraints: no uppercase keyword, no `*Check:*` substring, no title starting with a declared pin prefix (this one starts with none, so the nine-heading set stays nine).

### 6.3 `R-A-10`'s members, and `S1-24`

`R-A-10` gains a members list in the shape `R-A-13` already uses, carrying the consignment record obligation and the append-only rule without a second keyword; its check gains the marker range `1..24`, the anchored DEV clause, and the register's header-row assertion. `S1-24` records the write: the `Environment` row read by the corrected clause, the register as the one carrier, the mask norms in §16.8 and `R-A-03`, the `Status` row's three namespaces, the withdrawn carrier phrase, `SE-2`'s expiry at this blob, no new requirement id and no component bump.

---

## 7. Role register

Nine seats, each run read-only at this tree in two waves, each given its role id, the worktree, the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` first. **No role was unavailable, and none is a no-impact record.** Their rule lines are collected in [`acpgen-v2.3.0-dev-contributions.md`](acpgen-v2.3.0-dev-contributions.md).

| Role | Verdict | What it settled | Disposition |
| --- | --- | --- | --- |
| `team_lead` (wave 1) | approve-with-changes | The DEV clause reclassifies **nothing** in the pass-5 set (`C-1` is a `SHALL` refutation, `R-1`…`R-7` are not ITSO findings); `A1` is void; the ownership overlap; the two posed questions are `auto`; the gating sequence and the nine-task frame this plan's landings follow | Adopted as `D-55`, `D-56`, `D-70`, §3 |
| `analyst` (wave 1) | approve-with-changes | Consignment needs a discriminator against a fixed item and a `Raised at` anchor; the corrected clause keeps the operator's phrase; nothing inside `### 11.2` may be edited; §11.6 repairs are out of scope; the scope/disposition table; six increments with user outcomes | Adopted as `D-57`, `D-61`, §2 |
| `tester` (wave 1) | approve-with-changes | No test reaches the delta (both helpers stop on the first tick) → a red proof at the parent is required; the 15-vs-14 marker parity must become a named case; `L1` cannot claim `failures=0`; the count ledger and the skip composition by id | Adopted as `AC-05`, `AC-15`, `AC-02`, `D-69` |
| `itso` (wave 1) | approve-with-changes | The grant at `ef668c20` is void at `5364a72a`; `BLK-RAW-UNMASKED` is Medium and blocking and is **not** consignable; `SE-2`'s earlier event fired on this write while `SE-1` is carried; register rows need a reopen condition and a bound; an unreachable advisory source is `BLOCKED`, not a noted gap; the `C-1` disclosure premise is refuted | Adopted as `D-57`, `D-61`, `AC-17`, `AC-21`, `AC-22` |
| `product_designer` (wave 1) | approve-with-changes | The `--follow` delta is a user-visible interaction failure (traceback, not one `Error:` line); the design page and the release document certify a parity the tree lacks; three consignable design items (`DES-01`…`DES-03`); no new widgets; the spec corridor | Adopted as `D-58`, `L6`, `AC-27` |
| `architect` (wave 2) | approve-with-changes | `L0` first with the reasons; the nine-cell carrier and its placement; the three namespaces; where each obligation rides without a new keyword; the append-only register that ends the self-cancelling loop; the `Status` row's false claim; `FRONT_MATTER_FIELDS`' anchors and the non-self-referential pin | Adopted whole (`D-56`…`D-60`, `D-70`) |
| `developer` (wave 2) | approve-with-changes | The exact edit (`keep_raw` + `render_text_lines`, `raw_line` as the one mask site, mask before `clip` with the measured leak); the caller table and who needs no edit; the harness that makes the delta reachable; the module counts; the pin's self-reference trap | Adopted as `D-62`, §3.2, §4 |
| `dba_dwh_specialist` (wave 2) | approve-with-changes, **no impact in its dimension** with two conditions | No `state.py`, `acpgen/`, migration-fixture or Part B byte is touched (with the negative controls `AC-27`); the one golden surface reached is the demo tree, bounded to three captures; **`C-2`**: the rotation checkpoint silently drops a record; the mask is a surface control and the stored bytes do not change | Adopted as `D-63`, `AC-11`, `AC-27`, `L6` |
| `documentalist` (wave 2) | approve-with-changes | `R-2` is not a defect; `R-3`'s premise is refuted (nine locators, not eight); `R-1`'s blanket remedy would falsify dated records; `R-8`; thirteen ungraded commits and the `comm` rule; the ownership map and the pass's own note; the release document's placement; the changelog categories | Adopted as `D-65`…`D-68`, `L5`, `L6` |

The `spec_specialist` ran as a tenth seat inside `L2`'s ownership: its gate verdict is **not approved**, and its findings `SS-1`…`SS-7` are the substance of §6 and of `AC-12`…`AC-17`. It is not a consultation on the plan but the author of the write, recorded here because its verdict is the gate the plan must pass.

**Required-role gaps: none.** Every role the request names delivered a contribution, and every contribution carries at least one adopted finding.

---

## 8. What the operator decides or authorizes

**One act, and it is not a choice between valid options:**

- **`SE-2`'s re-issuance.** `R-A-14`'s own reopen trigger says a re-issued `SE-2` requires a new operator decision, and `agents/itso.md` §5 requires the primary thread's explicit, documented, time-bound approval. The content — subject, residual scope, owner, ceiling, earlier events, reopen trigger — is the operator's; the ceiling may not be lengthened (`2027-03-06T00:00:00Z`), and declining it determines the alternative by rule (three carriers read `EXPIRED — re-decision required`, and no document presents `SE-2` as live). `L2` records the expiry and types no guess; `L4` re-affirms `SE-1` unchanged.

**Authorizations the plan needs, each with its cost stated:**

- **A2** — replace `1aaa4e2`'s committed clause with §6.1: keeps both of its substantive sentences, changes the carrier, the discriminator and the check.
- **A3** — pin the authority's front matter as its own asserted block (`D-50`), which extends what a later write must re-review.
- **A4** — accept that `1aaa4e2` landed ungated and unpinned, and that `L0` restores the invariant rather than removing the text; the commit is **graded as `O1`**, not rewritten (a published commit on a shared branch is not force-pushed).
- **A5** — accept `D-64`: the GUI live tail keeps dropping a stored non-JSON line, recorded as a named debt with an owner and a reopen condition.

**Not authorized by this plan:** the merge into the default branch, the `v2.3.0` branch or tag, any `spec/` write beyond `L2`, any second component or `Version` bump, any fix outside `L0`…`L6`, and any claim that a `BLK-*`, `NT-*` or `DB-*` code is closed.

---

## 9. Gaps, debts and what the record must keep apart

| Item | State after this pass |
| --- | --- |
| `BLK-RAW-UNMASKED` | closed **at the four surfaces it names**, **open at rest**: no `.jsonl` and no `.gz` is rewritten, and the only at-rest control is `0600`, unmeasurable on this host |
| `BLK-PIN-PREAMBLE` | closed by `FRONT_MATTER_FIELDS` at heading granularity; the sha256 remains the control of record |
| the GUI `RAW` parity | open, named debt (`D-64`), owner `developer`, reopen: the next change to `monitor._tail_reset` |
| `C-2`'s cross-type offset | closed by `D-63`; the archive-vs-live offset hazard is stated where the code was, so the next reader does not re-find it |
| `SE-2` | `EXPIRED — re-decision required` at the `L2` blob until the operator re-issues it |
| `SE-1` | carried unchanged, three carriers field-wise equal |
| the ITSO verdict | `ef668c20`/3237 is **void** for every later blob; the shipped verdict is `L4`'s |
| `DB-02`, `DB-08`, `DB-12`, `DB-13`, `DB-15`, `DB-16`, `DB-18` | untouched; a governance write closes no data debt |
| `NT-PARTA-SUITE`, `NT-PARTA-PRESENT`, `NT-PARTA-GUARD`, `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-POSIX-FIXTURE`, `BLK-TTY-INTERACTIVE` | open, unchanged, and named in the record so no landing implies otherwise |
| the two foreign landings (`9cbd867`, `a29e591`, `6585a3c`) | another task's; graded in `§2.1` with kind *foreign task's plan*, never rewritten, never claimed |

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

Measured as it stands: the check returns **2**; the carrier it names holds no such row in either part; the file's check-marker count is **15** against 14 requirements; the pin is red; and no `S1` item records the revision.
