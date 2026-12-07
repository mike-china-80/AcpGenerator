# Proposed plan — the v2.3.0 release cut: one authority write, one mask fix, one verdict (revision v2)

| Key | Value |
| --- | --- |
| Revision | **v2.** Reviewed read-only in two waves by ten seats at `54903a7` and rewritten against their findings (§8, §13). Revision v1 was written at `d0341de` and is superseded, never deleted. It does not rewrite [`acpgen-v2.3.0-review-plan.md`](acpgen-v2.3.0-review-plan.md) (revision v16) or [`achat-web-cli-plan.md`](achat-web-cli-plan.md) (revision v6); it orders what they leave open and rules which of their claims survives (§1.4) |
| Base | measured at **`54903a7`** (`git rev-parse HEAD` → `54903a710b3b3f314600c1859a66e193c6f5debe`), branch `task/acpgen-v2.3.0`, `git status --porcelain` → **0 lines at `54903a7`**. Re-measured at every landing and never inherited (`D-27`): the head moved three times during this review (`0c0a2ad`, `4184bd2`, `54903a7`) and the dirty set changed three times (§1.2) |
| Authority blob | on disk and at `1aaa4e2`: sha256 `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539`, **3251** lines. Component spec `spec/monitoring.spec`: `8140ed22…`, **127** lines. Pin literals in `tests/test_spec_blob_pin.py:81-85` already name that pair (`cfc596d`) |
| Request | the release authority itself, [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec), Version `v2.3.0`, Environment **DEV**, Parts A/B/C |
| Scope | Cut a defensible DEV release of `v2.3.0`: pin the mask norm the code breaks, close the four mask leaks and the build-range advisory, repair the defective requirement carrier, re-pin, re-issue the two verdicts at the new blob, withdraw the component spec that cannot govern, and correct the records that assert a blob nobody ships. No new capability, no `Version` bump, no component bump |
| Operator set | one approval (this plan). **No decision is left open**: the five questions of the previous attempt were answered in one delegated batch (§9), and every other candidate is `auto` with its rule named (§5) |
| Mode | read-only for the review step. The files revision v2 writes are this plan, its contributions record and one `CHANGELOG.md` bullet under `[Unreleased]` / `### Added` |

Every numeral below names the command that produced it and the commit it was measured at. A value with no commit is a defect in this plan, not a permission. Where a count moves during the pass, the landing row states the value it *must* produce and the grep that reddens when it does not.

---

## 0. What this revision is, and what it does not reopen

This is the plan for the **release cut**: the step that takes the tree as it stands and makes `v2.3.0` shippable under its own specification. Revision v2 keeps v1's shape — eight landings, one `spec/` write, one mask fix, one pair of verdicts — and changes what the review proved wrong.

What the review changed, in one paragraph. The write had nowhere to live: `R-A-15` was to replace a front-matter clause that carries **no heading**, and the gate resolves a block only by a heading line, so the write could not be seen (`ARCH-01`, `SP-RC-01`, `TL-02`). Its `*Check:*` budget was arithmetically wrong: deleting one check and adding one leaves **15**, not 16 (`TL-03`, `SP-RC-02`, `DV-10`, `T2-06`). Its §12 numeral item repaired a defect that does not exist, because both numerals in the authority are true at the commits they name (`ARCH-03`, `SP-RC-05`, `T2-05`). The mask fix reached `clip()` but not `fit()`, and both split the mask token (`PD-D1`, `DV-09`, `ARCH-06`, `ITSO-04`). Two `--raw` surfaces print a stored line with neither clip nor redaction and had no check (`DV-12`). `AC-08`, `AC-13`, `AC-15` and `AC-22` could not redden, or reddened falsely (`T2-01`…`T2-05`). The plan reused `DB-02`, a code the release document already records as **closed** (`DBA-D-02`), and `DB-16` still has no carrier (`DBA-D-04`). The design gate was declared and never discharged: `docs/tasks/transcript-renderer.md:22` still reads `product_designer **pending**` (`PD-D2`). And the achat plan claims the same `R-A-15` id and the same `### 11.3` heading for its own register (`ARCH-08`).

It does **not** reopen: the `v1.17` phase landings, the delivery seam, the Part B increments (L1-L7), the `achat` component work, or the decision to ship with blocks open — that decision is the authority's own design (§10, `D-05`).

---

## 1. Baseline, measured at `54903a7`

### 1.1 The tree

| Fact | Command | Value |
| --- | --- | --- |
| HEAD | `git rev-parse HEAD` | `54903a710b3b3f314600c1859a66e193c6f5debe` |
| Tree | `git status --porcelain \| wc -l` | `0` |
| Suite | `.venv/Scripts/python.exe -B -m unittest discover -s tests` | `Ran 1419 tests`, `OK (skipped=11)` |
| Pin module | `… -m unittest tests.test_spec_blob_pin` | `Ran 26 tests`, `OK` |
| Truthup module | `… -m unittest tests.test_spec_truthup` | `Ran 43 tests`, `OK` |
| Packaging module | `… -m unittest tests.test_acpgen_packaging` | `Ran 40 tests`, `OK` |
| Transcript module | `… -m unittest tests.test_orchestration_transcripts` | `Ran 57 tests`, `OK` |
| Release-docs module | `… -m unittest tests.test_release_docs` | `Ran 19 tests`, `OK` |
| Design modules | `… -m unittest tests.test_design_asbuilt tests.test_design_checklist` | `Ran 54 tests`, `OK` |
| Design demo | `.venv/Scripts/python.exe -B docs/design/demo/demo.py` | `17 files`, `diff … empty`, exit 0 |
| Authority | `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| sha256sum` | `5364a72a…`, 3251 lines |
| Tracked test paths | `git ls-tree -r --name-only HEAD -- tests \| wc -l` | `118` |
| Role profiles | `ls agents/*.md \| wc -l` | `11` |
| Orchestration modules | `git ls-files orchestration \| grep -c '\.py$'` | `15` |

Statement of what this tree carries, as the authority's `R-A-08` requires it: **the `tests/` tree is tracked and 118 paths deep at `54903a7`**; the authority's own §12 sentence cites `101 at fed055d` and `112 at 64effed`, and both are **correct at the commits they name** (`R3`). No Part A §12 case list is implemented (`NT-PARTA-SUITE`), no Part A test count is claimed here, and no `BLK-*` or `NT-*` code is counted as coverage.

### 1.2 The base moved, three times

Another run owns this worktree's `docs/plans/` and `CHANGELOG.md`. During the plan step and this review, three commits landed above `d0341de`, and the dirty set never held still:

| Commit | What it landed | Consequence for this plan |
| --- | --- | --- |
| `cfc596d` | `tests/test_spec_blob_pin.py` re-pinned to `1aaa4e2` / `5364a72a…` / `3251` | the pin is green at a clean tree; `V0` records it and re-runs it |
| `dff359e` | `AGENTS.md`, `agents/team_lead.md`, `agents/spec_specialist.md`, `docs/team-workflow.md`, `docs/README.md`, `agents/operator_delegate.md` | the OD channel this plan uses exists; the profile count is **11**, which `AGENTS.md`'s end-of-run paragraph still calls "ten" (`D-16`) |
| `d0341de` | `spec/orchestrator_gui.spec` v1.2, its `CHANGELOG.md` bullet and its `docs/README.md` row | a second component spec sat in `spec/` and is **non-governing**; `D-12` now withdraws it (§9, `Q1`/`Q4`) |
| `0c0a2ad` | plan revision v1, its contributions record, one `CHANGELOG.md` bullet | the record this revision supersedes |
| `4184bd2` | `achat` plan revision v6 (+15 `CHANGELOG.md` lines) | its register claims the same `R-A-15` and `### 11.3` (`ARCH-08`) |
| `54903a7` | `docs/plans/orchestrator-gui-plan.md` and its contributions record | a third plan competes for the same `spec/` and the same `CHANGELOG` anchors |

Observed dirty sets during the review, in order: two modified `achat-web-cli-*.md`; then those two plus `CHANGELOG.md`; then two untracked `orchestrator-gui-*.md`; then empty at `54903a7`. This is why `D-14` is a **precondition** and not a preference, and why every landing row carries the five markers with its own measured suite value (`AC-22`).

### 1.3 What is red, void or unowned today

1. **The DEV clause.** The 14 lines added at `1aaa4e2` carry no requirement id, no RFC 2119 keyword, and sit outside every item the gate walks: `tests/test_spec_truthup.py`'s `requirement_ids()` returns **10** blocks at the base, and the clause is in none of them (`TS-02`, `SP-03`). It has **no heading** — it sits between the header table and `## Quickstart` — so `_section()` cannot reach it at all (`ARCH-01`). Its own `*Check:*` self-quotes: the pattern it prints occurs **2** times in the file and the line claims **1** (`AN-02`). It added a revision with no `S1` item: markers are still `S1-01`…`S1-23` (`SP-02`).
2. **The ITSO verdict.** It binds `ef668c20…`/3237 at `6639bbf`. The authority ships at `5364a72a…`/3251. `docs/releases/v2.3.0.md:13` still says the later commits "did not move it" — measured: `git diff --name-only 5ce5d71..1aaa4e2 -- spec/` → `spec/acpgen_and_monitor.spec`; the range the sentence actually quotes, `5ce5d71..a0a9c41`, is empty (`IT-01`, `AN-05`, `DC-03`, `DOC-05`, `T2-04`). The same row asserts the verdict **granted** at a blob that is not the shipped one (`ITSO-08`, `T2-03`).
3. **Four mask surfaces, and two truncators.** Measured in the repository venv at the base:
   - `transcripts.raw_line('x sk-' + 'A'*20)` → `RAW x sk-AAAA…`, key in clear (`IT-03`, `DV-01`, `PD-01`, `TS-05`);
   - `redact_text('padsk-' + 'A'*20)` unchanged, while `redact_text('ask sk-…')` masks: shape 8's left `\b` anchor (`IT-04`, `DV-02`);
   - `views.py:172` prints `entry["raw"]` verbatim, and `external.py:297-298` returns the stored record unchanged on `--raw`; neither surface has a check (`DV-12`);
   - `clip(redact_text('x'*187 + ' sk-' + 'B'*40))` ends `***REDACT...` — 200 characters, the mask token cut (`ARCH-06`, `DV-09`, `ITSO-04`, `PD-D1`); `fit('14:10:43 <- RAW ' + 'z'*48 + '***REDACTED***' + ' tail', 80)` prints `…***REDACTED**...`, so the split lives in **both** truncators (`PD-D1`).
4. **One live build-range advisory set.** `pyproject.toml:2` is `requires = ["setuptools>=68"]`, admitting four advisories with a fix version — CVE-2024-6345 (8.8 High, fixed 70.0.0), CVE-2025-47273 (78.1.1), CVE-2026-59890 (83.0.0) and `GHSA-xmj3-9gf7-h52w` (84.1.0) — in neither lock, asserted literally by `tests/test_acpgen_packaging.py:212` (`IT-05`, `DV-07`, `TS-03`). The repository venv carries **84.2.1**.
5. **Six unowned record defects.** `DB-16` has **no** carrier in `docs/releases/v2.3.0.md` or `docs/tasks/acpgen-v2.3.0-closure.md` (`0`/`0`, `DB-04`, `DC-04`, `DBA-D-04`); the release document never cites the shipped pair (`grep -c '5364a72a'` → `0`, `DC-03`); the design as-built row `:59` asserts a redaction invariant the code breaks (`PD-04`, `DOC-09`); `docs/README.md:13` describes the component as a "local GUI" while its file is v1.2 of a container-served web UI (`DC-07`, `PD-08`, `DOC-08`); `CHANGELOG.md`'s earlier bullet repeats that description (`DC-06`); and the plan reused `DB-02`, a code `docs/releases/v2.3.0.md:678` records as **closed** (`DBA-D-02`).
6. **A design gate that is declared and never discharged.** `docs/tasks/transcript-renderer.md:22` reads `product_designer **pending**`, and `:303` repeats it; a cut that changes rendered terminal bytes cannot land with that verdict formally open (`PD-D2`).
7. **A spec file that cannot govern.** `spec/orchestrator_gui.spec` v1.2 contradicts Part A §2 ("A web interface, and any interface other than the L5 local desktop monitoring GUI … no sockets, no network listener"), Part B §20.2 `V7` (literal bind), `V9` (token never in a body) and `V10` (only `GET /`, `GET /about`), and its `R-OG-4.3` read-only state mount contradicts the presence-inference migration of `orchestration/state.py` (`AR-06`, `DB-02`→`DB-24`, `IT-06`, `PD-06`, `SP-05`).

### 1.4 The collision, ruled

Three plans are on disk and none is approved, so none is truth.

- **This cut's single write lands first** and owns the text of `R-A-15` and of the `### 11.3` register (`AR-02`, rule 1, `D-01`).
- **The `achat` plan's authority hunk is withdrawn**: it contributes no text and no second carrier. Because its revision v6 (`4184bd2`) claims the same `R-A-15` id and the same `### 11.3` heading, and announces a `### 11.4`, it must **renumber from `R-A-16`** and re-derive `^### 11.` from **3** when it resumes (`ARCH-08`, `D-19`, §6.2).
- **The review plan v16** contributes the scope it declares and its `D-` rulings where this plan cites them; its authority text is superseded by the same ruling.
- **The orchestrator-gui plan (`54903a7`)** is a fourth claimant of `spec/` and `CHANGELOG.md`; `D-12`'s withdrawal removes the component spec it plans against, so that plan must re-derive before it runs. This cut schedules none of its work.

`SP-04` makes the single carrier checkable in one direction only: this plan names the requirement's **id** and never reproduces its wording, so the authority stays the only carrier of the text.

### 1.5 What this plan does not claim

No Part A §12 test count, pass rate or "all green" (`R-A-08`, `NT-PARTA-SUITE`); no POSIX permission result (`0600`, umask) on this host; no Tk rendering, MCP stdio session, real ACP backend, Oracle, ODT, container or browser evidence; no coverage or mutation figure (`coverage` and `mutmut` are absent from `.venv`, `TS-07`); no advisory closure — the ITSO's six consultation sources were not re-reached this pass (`D-18`), so no closure may rest on network evidence.

Every record written by this cut carries the sentence: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real Tk rendering, a real ACP backend process and Oracle/ODT/browser execution are not verified on this host, and nothing below asserts them."*

---

## 2. Scope

### In scope

- **The single `spec/` write** (`L2`, §6.1): the mask norm pinned beside `R-A-03`, one keyed requirement `R-A-15` plus its `### 11.3` register, the missing `S1-24` item, the two declared range moves, and the `SE-2` re-issuance the write itself triggers.
- **The mask** on every surface that can print a stored line, in the order *mask, then clip*, with the mask token never split: `transcripts.raw_line`, `clip()`, `fit()`, `views`' stored-line path, `external`'s `--raw` branch, and the tail paths that inherit them (`L1`).
- **The build-requirement floor** as a parsed predicate and the one case that asserts it (`L1b`).
- **The re-pin** and the two verdicts re-issued at the new blob (`L3`, `L4`).
- **The withdrawal of `spec/orchestrator_gui.spec`** from `spec/`, with its text and its reason recorded (§9, `Q1`/`Q4`; `IT-R-06`).
- **Corrections of fact** in `docs/releases/v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `docs/README.md`, `docs/design/as-built/transcript-renderer.md`, `CHANGELOG.md`, the design review sheet (`docs/design/review.md`), plus the cut's own task note and the OD follow-up report (`L5`, `L6`).
- **The end-of-run authority documentation** `AGENTS.md` requires, folded into the single write or explicitly deferred with its reason (`DC-08`) — including the profile count, now **eleven**.

### Declined, with the reason

| Declined | Reason |
| --- | --- |
| Any new capability, any `Version` bump | the release version is `v2.3.0`; this is a cut, not a minor |
| Any Part A component bump (`orchestration/__init__.py` stays `1.17.0`) | the write is governance, no component capability — the `v1.14` precedent (`SP`-§4) |
| Any `v1.x` increment row (§13 of the authority) | `R-A-05` keys that register by capability; `R-A-15` carries none (`D-20`, `SP-RC-08`) |
| The §12 numeral restatement, `D-17` and `AC-13` | withdrawn: `101` at `fed055d` and `112` at `64effed` are both true, so no defect exists (`R3`) |
| The `achat` plan's authority hunk, its `I0b`, its counts, its `R-A-15`/`### 11.3` claim | withdrawn by §1.4; that plan renumbers and re-derives after this write |
| Part B (`acpgen`) code, load patterns, watermarks, generated artefacts, `out/` | no landing of this cut reads `acpgen/` or `out/`; the authority's own proof statuses stay Blocked (`DB-07`, §10) |
| `BLK-ORACLE-05`, `BLK-ORACLE-06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-TTY-INTERACTIVE`, `NT-PARTA-SUITE`, `NT-TTY-SELECT` | each keeps its owner and reopen condition; none is closed, mitigated or re-scoped here |
| Folding `spec/orchestrator_gui.spec` into this release | a capability change and a Part A §2 amendment; refused by `D-12`/`D-20` |
| Publishing `v2.3.0`, pushing, merging | the console owns integration; this plan authorises local commits only (§11) |
| Editing `orchestration/state.py` or its migration | frozen by `DBA` §4 and `DBA-R-10`: no landing of this cut changes a store, a DDL or a transaction boundary |

---

## 3. Task order and ownership

One writer per file, one committer per landing, no landing reopens a file another landing owns in the same commit. The implementation runs in its own worktree — `git worktree add build/wt/v2.3.0-cut -b task/acpgen-v2.3.0-cut` — because three live runs share this tree and the blob identity cannot tolerate a concurrently dirtied measurement (`D-14`, `TL-01`, `ARCH-07`, `DV-13`, `DOC-01`, `DBA-D-08`).

| # | Landing | Owner | Paths it writes | Depends on | Gate it must pass |
| --- | --- | --- | --- | --- | --- |
| `V0` | Verify and record the six commits of §1.2; re-measure the base | `tester` | the cut note's §9/§10 only | — | `AC-01`, `AC-02`, `AC-03` green; nothing re-scheduled |
| `L1` | The mask: `raw_line` masks before it clips; shape 8 loses its left anchor; `clip()` and `fit()` never split the token; `views` and `external`'s `--raw` branch mask their stored line | `developer` | `orchestration/transcripts.py`, `orchestration/views.py`, `orchestration/external.py`, `tests/test_orchestration_transcripts.py`, `tests/support/renderer_fixtures.py` | `V0` | `AC-04`…`AC-08`; one reviewed SHA for `tester` and `itso` |
| `L1b` | The build floor: `pyproject.toml` and its one asserting case move together, the assertion becomes a parsed floor | `developer` | `pyproject.toml`, `tests/test_acpgen_packaging.py` | `V0` | `AC-09`; `test_acpgen_packaging` green |
| `L2` | The single `spec/` write (§6.1): the pinned mask norm, `R-A-15` + `### 11.3`, `S1-24`, two range moves, the `SE-2` re-issuance, its three carriers, and the spec test companions | `spec_specialist` (only `spec/` and `tests/test_spec_truthup.py` writer) | `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py`, `docs/releases/v2.3.0.md` (the two `SE-` cells), `docs/tasks/acpgen-v2.3.0-closure.md` (its `SE-` cells) | `L1`, `L1b` | `AC-10`…`AC-15`; declared **red in `test_spec_blob_pin` only**, one failure, named (`AC-23`) |
| `L3` | The re-pin naming `L2`: `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, previous-pin comment; pushed together with `L2` | `developer` | `tests/test_spec_blob_pin.py` | `L2` | `AC-16`; full suite green |
| `L4` | The two verdicts re-issued at the new blob: specification gate and ITSO, and the release document's security row flipped from *withheld* to the verdict that names the blob | `spec_specialist` + `itso` | `docs/tasks/acpgen-v2.3.0-release-cut.md` §11, `docs/releases/v2.3.0.md` (security row), `docs/tasks/acpgen-v2.3.0-closure.md` | `L3` | `AC-17`; a verdict naming the blob and the SHA |
| `L5` | Record corrections and the design discharge: task note, release document, closure note table, `DB-16` and `DB-24` carriers, as-built row, `docs/README.md`, the design review sheet | `documentalist` + **`product_designer` review** | `docs/releases/v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `docs/tasks/acpgen-v2.3.0.md`, `docs/design/as-built/transcript-renderer.md`, `docs/design/review.md`, `docs/tasks/transcript-renderer.md`, `docs/README.md` | `L2`, `L3`, `L4` | `AC-18`…`AC-22`; additive only |
| `L6` | Release documentation, the `CHANGELOG.md` bullet and the withdrawal record; the OD follow-up report | `documentalist` + `product_designer` review | `CHANGELOG.md`, `docs/plans/acpgen-v2.3.0-release-cut-plan.md` (OD report), the cut note | `L5` | `AC-24`…`AC-27`; the OD report carries every row |

Order is not free: `L1`/`L1b` precede any `spec/` write because they touch no specification, no store and no DDL (`DBA-R-10`); `L2` and `L3` **cannot** be one commit, because `PINNED_COMMIT` must name a commit that already carries the blob and a commit cannot name itself (`DV-04`, `ARCH-05`); `L4` cannot precede `L3`, because a verdict names the blob it reviewed; `L5` cannot precede `L2`, because the records quote the new pin. The `SE-2` re-issuance is folded into `L2` rather than kept as a conditional `L7` (`D-11`, `§9`): re-issuing it in a second write would re-arm the very earlier event it repairs, and issuing it in the same landing consumes that landing by construction.

Each landing carries the five markers `AGENTS.md` and the review plan require: **outcome, preview, test steps, expected, limits** (`AN`-§4, `D-03`).

---

## 4. Acceptance checks

Every row is runnable from the repository root with `.venv/Scripts/python.exe -B`. `base` = `54903a7`. `R` = what must redden. A row whose expected value equals the defect state, or whose red comes from a sentence that is true, is excluded and replaced (`TS-04`, `T2-01`…`T2-05`).

| id | Subject | Command | Expected at base | Planted control |
| --- | --- | --- | --- | --- |
| `AC-01` | the six commits are recorded, not scheduled, and the base is measured | `git log --oneline -1`; `git status --porcelain \| wc -l` | `54903a7`; `0` | a landing row quoting a HEAD or a tree state it did not measure |
| `AC-02` | base suite | `… -m unittest discover -s tests` | `Ran 1419`, `OK (skipped=11)` | a red module nobody named |
| `AC-03` | the pin is green and names the shipped blob | `… -m unittest tests.test_spec_blob_pin`; `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| sha256sum` | `Ran 26`, `OK`; `5364a72a…` | a pin naming a blob the commit does not carry |
| `AC-04` | the `RAW` shape masks its payload | `… -c "from orchestration import transcripts as t; assert 'sk-' not in t.raw_line('x sk-'+'A'*20)"` | fails today (key in clear) | any surface restored to plain `clip()` |
| `AC-05` | shape 8 masks without a left delimiter | `… -c "from orchestration import transcripts as t; assert t.redact_text('padsk-'+'A'*20)=='pad***REDACTED***'"` | fails today | reinstating `\b` |
| `AC-06` | `clip()` never splits the mask token and the cap stays exact | `… -c "from orchestration import transcripts as t; s=t.clip(t.redact_text('x'*187+' sk-'+'B'*40)); assert len(s)==200 and s.endswith('***REDACTED***')"` | fails today (`***REDACT...`) | restoring `collapsed[:197] + ELLIPSIS` |
| `AC-07` | `fit()` never splits the mask token, at 80 and 120 | `… -c "from orchestration import transcripts as t; assert '***REDACTED***' in t.fit('14:10:43 <- RAW '+'z'*48+t.REDACTED+' tail',80); assert '***REDACTED***' in t.fit('x'*120+' '+t.REDACTED,120)"` | fails today (`…***REDACTED**...`) | fitting after the token is placed |
| `AC-08` | the two `--raw` surfaces mask their stored line | `… -m unittest tests.test_orchestration_transcripts.MaskTokenCutTest` | class absent, errors today | a surface left as `record["raw"]` |
| `AC-09` | the build floor is parsed, not typed | `… -c "import re,tomllib;r=tomllib.load(open('pyproject.toml','rb'))['build-system']['requires'][0];m=re.fullmatch(r'setuptools>=(\d+)(?:\.(\d+)(?:\.(\d+))?)?',r);assert tuple(int(g or 0) for g in m.groups())>=(84,1,0)"`; `grep -c 'setuptools>=68' pyproject.toml tests/test_acpgen_packaging.py` | fails today (`(68,0,0)`); `1`, `1` | a floor left as a literal; a floor below 84.1.0 |
| `AC-10` | the requirement budget of the write | `grep -c '^\*\*R-A-'`; `grep -c '^\*Check:\*'`; `grep -cE '^[0-9]+\. \*\*S1-'`; `grep -c '^## '`; `grep -c '^### 11\.'`; `grep -c '^\| v1\.'` on the authority | `14`, `15`, `23`, `44`, `2`, `11` | a keyword outside an item; a check that counts its own pattern; `*Check:*` 16 |
| `AC-11` | the clause is inside the gate, and `R-A-06` is the only exception | `… -c "import sys;sys.path[:0]=['tests','.'];import test_spec_truthup as m;t=m._text(m.AUTHORITY);s={i for e in m.requirement_ids(t) for i in e[1]};a=set(m.REQUIREMENT_RE.findall(t));print(len(a), sorted(a-s))"` | `14 ['R-A-06']` | `R-A-15` placed above the `### 11.3` heading → `['R-A-06','R-A-15']` |
| `AC-12` | the register exists where the plan says | `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec \| grep -c '^\| Acceptance check \|'`; `grep -c '^### 11\.' …` | `0`; `2` | a six-field header without `Acceptance check`; a register before §11.2's closing prose |
| `AC-13` | the write is legal against the closed heading set | `… -m unittest tests.test_spec_blob_pin.SecurityHeadingSetTests`; `grep -n '^### 11\.3 ' …` | `OK`; the title begins `Post-implementation` | a title beginning one of the nine declared security prefixes |
| `AC-14` | the write touches no frozen clause | `git diff -U0 1aaa4e2 L2 -- spec/acpgen_and_monitor.spec \| grep -cE '^[-+][^-+].*(R-A-1[23]\|\*\*`SE-1`)'`; `… \| grep -c '^-#'` | after `L2`: `0`; `0` | a rewritten `R-A-12`, `R-A-13` or `SE-1` cell; a deleted heading |
| `AC-15` | `SE-2` is re-issued at the same ceiling, identically in three carriers | `grep -c '2027-03-06T00:00:00Z' spec/acpgen_and_monitor.spec docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md`; `… -m unittest tests.test_release_docs` | `2`, `5`, `5`; `Ran 19`, `OK` | a second ceiling; a carrier left behind; an `EXPIRED` token |
| `AC-16` | the re-pin names a commit that carries the blob | `git show $(grep -oP 'PINNED_COMMIT = "\K[0-9a-f]+' tests/test_spec_blob_pin.py):spec/acpgen_and_monitor.spec \| sha256sum` | equals `AUTHORITY_SHA256` after `L3`; self-naming at `L2` | a re-pin inside the write's own commit |
| `AC-17` | a verdict exists at the shipped blob and the record stops claiming a granted one | `grep -c '5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539' docs/tasks/acpgen-v2.3.0-release-cut.md docs/tasks/acpgen-v2.3.0.md`; `grep -c 'The security verdict is granted, at the blob this version ships' docs/releases/v2.3.0.md` | `0`, `0`; `1` | a verdict sentence with no blob; the granted sentence left in place |
| `AC-18` | the release document states the pair and the void verdict | `grep -c '5364a72a' docs/releases/v2.3.0.md`; `grep -c 'did not move it' …`; `grep -c '^## ' …` | `0`; `1`; `10` | a rewritten `Version` row; a changed `SE-1`/`SE-2` cell; a new `## ` section |
| `AC-19` | `DB-16` has its two carriers, and `DB-24` its own | `grep -c 'DB-16' docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md`; `grep -c 'DB-24' docs/tasks/acpgen-v2.3.0-release-cut.md docs/plans/acpgen-v2.3.0-release-cut-plan.md` | `0`, `0`; `0`, `1` | a row without owner or reopen condition; `DB-02` reused for the mount finding |
| `AC-20` | the closure note keeps its shape | `grep -c '^## [0-9]' docs/tasks/acpgen-v2.3.0-closure.md` | `13`; the cut's rows are **appended** to §2's per-landing table | a new `## 14.` |
| `AC-21` | the as-built row names the surface that was broken, without adding a fence | `grep -c 'raw_line' docs/design/as-built/transcript-renderer.md`; `.venv/Scripts/python.exe -B docs/design/demo/demo.py`; `… -m unittest tests.test_design_asbuilt tests.test_design_checklist` | `0`; `17 files`, `diff … empty`; `Ran 54`, `OK` | a replaced row instead of an added amendment; a fenced masked line |
| `AC-22` | the design gate is discharged | `grep -c 'product_designer \*\*pending\*\*' docs/tasks/transcript-renderer.md`; `grep -c 'ASB-ACCEPT-RENDERER-MASK-' docs/design/review.md` | `1`; `0` | a disposition code outside `DISPOSITION_CODE_RE`; a status cell edited by the wrong owner |
| `AC-23` | suite chain, per landing, with the red declared exactly | the discovery line at each landing, and `… -m unittest tests.test_spec_blob_pin 2>&1 \| grep -c '^FAIL:'` | `V0` `1419 OK (skipped=11)`; `L1` `1426`; `L1b` `1428`; `L2` `1430` with `1` failure named `test_the_authority_blob_is_the_pinned_blob`; `L3` `1430 OK`; `L4` `1430`; `L5` `1431`; `L6` `1431` | a landing declaring a state another landing contradicts; `2 failures` |
| `AC-24` | the foreign spec is cited only as withdrawn | `grep -n 'orchestrator_gui.spec' docs/plans/acpgen-v2.3.0-release-cut-plan.md docs/releases/v2.3.0.md docs/README.md`; `ls spec/orchestrator_gui.spec` | every hit carries `withdrawn`; the file is absent after `L6` | a citation that reads as in force; a `../spec/orchestrator_gui.spec` link |
| `AC-25` | one `spec/` write | `git log --format=%h -- spec/ 54903a7..<L6>` | one SHA | a second writer touching `spec/` |
| `AC-26` | the mask changes no stored byte | `git diff --stat 54903a7 L1 -- orchestration/transcripts.py`; `grep -c 'redact_text' orchestration/transcripts.py` | the writer path is unchanged; retention preserved (`DBA-D-07`) | a masking edit inside the writer |
| `AC-27` | the profiles and the changelog shape | `ls agents/*.md \| wc -l`; `grep -c 'operator_delegate' spec/acpgen_and_monitor.spec`; `grep -c '^### Added' CHANGELOG.md` | `11`; `0`; `1` | an eleventh profile left undocumented; a second `### Added` |

Any extra failing test id voids a landing's declared state. A landing may be declared red only by naming the module, the test id and the count (`TS`-§4, `ARCH-05`, `T2-02`, `DV-11`).

---

## 5. Decisions

Rule 6 was applied before this revision was written: every row is either a settled ruling with its source, or `auto` with the rule that determines it. No row is left to the operator.

| id | Decision | Determined by |
| --- | --- | --- |
| `D-01` | The cut's single `spec/` write lands **before** the `achat` plan's authority hunk, and that hunk is withdrawn | `AR-02`, rule 1 — `auto` |
| `D-02` | The register is a numbered `### 11.3` inserted after §11.2's closing prose and before `## 12. Tests`, and the `R-A-15` item lives **inside that heading** — never in the heading-less front matter | `AR-04`, `ARCH-01`, `SP-RC-01`, `TL-02`, rule 1 |
| `D-03` | The register carries six fields — Subject, Owner, Acceptance check, Expiry (UTC), Reopen trigger, Evidence — a set distinct from `RISK_FIELDS` | `AR-03`, `ARCH-02` |
| `D-04` | The write leaves `R-A-12` and `R-A-13` byte-identical and touches `R-A-14` **only** through the one scoping sentence of the `SE-2` re-issuance; the six `SE-1` rows stay byte-identical; no declared security heading's title moves | `SP-06`, `DBA-03`, `IT-02`, `ARCH-01`, `AC-14` |
| `D-05` | The cut ships with the block codes open, each recorded with owner and reopen condition | the authority's own proof-status design; a block code is never read as a pass — `auto` |
| `D-06` | **Withdrawn.** `L1` is not code-only: the mask norm is pinned beside `R-A-03`, because the two truncators and the two `--raw` surfaces are not covered by the item as written | `ITSO-02`, `IT-R-03a`, `DV-12`, rule 2 |
| `D-07` | Masking precedes `clip()` and `fit()`, and **neither truncator splits the token**: a straddling token prints whole after the ellipsis with its own 14 characters taken back from the head, keeping `len(clip(x)) == MAX_TEXT` exact | `PD-02`, `ARCH-06`, `DV-09`, `PD-D1` |
| `D-08` | `L2` and `L3` are two commits, pushed together, `L2` declared red in `test_spec_blob_pin` only, one failure named | `DV-04`, `ARCH-05`, `T2-02`, `DV-11` |
| `D-09` | `L1b` converts the literal assertion into a parsed floor against one constant `SETUPTOOLS_FLOOR = (84, 1, 0)`, and declares the hash state it cannot reach offline | `IT-05`, `TS-03`, `DV-07`, `DV-14`, `T2-01` |
| `D-10` | Record corrections are **additive**; no row is replaced where a test asserts the existing count | `DC-02`, `PD-09`, `PD-D4`, `AC-20`, `AC-21` |
| `D-11` | **Revised.** `SE-2` is re-issued at the blob the write creates, at the same ceiling `2027-03-06T00:00:00Z`, in the same single write, which the re-issued cell names as consumed; the three carriers are restated in the same commit. It is **not** recorded `EXPIRED` | `§9` `Q2` (delegate, `itso`), `ITSO-03`, `TL-04`, `IT-R-07`, `AC-15` |
| `D-12` | **Revised.** `spec/orchestrator_gui.spec` is **withdrawn from `spec/`**, its text and reason recorded, not merely frozen | `§9` `Q1`/`Q4` (delegate, `itso`), `IT-R-06`, `ITSO-06`, `AR-06`, `SP-05` |
| `D-13` | **Revised.** The at-rest residue of `BLK-RAW-UNMASKED` is a formal, time-bound risk acceptance with six fields, owner `itso`, expiry and reopen condition, recorded in the cut note and the closure note's per-landing table; no rule-8 reservation stands in for it | `§9` `Q3` (delegate, `itso`), `IT-03`, `DBA-D-07`, `ITSO-10` |
| `D-14` | The cut runs in its own worktree. Precondition, not preference: three commits landed during this review and the dirty set changed three times | `DV-08`, `TL-01`, `ARCH-07`, `DOC-01`, `DBA-D-08` |
| `D-15` | The task note id is `docs/tasks/acpgen-v2.3.0-release-cut.md`, one writer, the **seven** sections of `DOC-03` in order | `DC-01`, `DOC-03` |
| `D-16` | `AGENTS.md`'s end-of-run paragraph must say **eleven** profiles, not ten, and name `operator_delegate` | `DC-08`, measured: `ls agents/*.md \| wc -l` → `11` |
| `D-17` | **Withdrawn.** The §12 numeral is not restated: both numerals are true at their commits, and the sentence joins the write's must-not-change list | `ARCH-03`, `SP-RC-05`, `T2-05`, `R3` |
| `D-18` | No advisory closure rests on this pass: the six ITSO sources were not re-reached; the record states the four advisories by identifier | `ITSO` §5, `IT-05`, `ITSO-07` |
| `D-19` | The `achat` plan re-derives its counts **and renumbers from `R-A-16`**, re-deriving `^### 11.` from 3 | `ARCH-08`, `D-01` — `auto` |
| `D-20` | A `v1.x` increment row is **not** added: the write is governance, no component capability | `R-A-05`, `SP-RC-08` |
| `D-21` | Each revision records, per cited finding id, whether it was adopted, withdrawn or rejected, with the ruling that settled it (§13) | `DOC-11`, rule 5 |
| `D-22` | The mount finding is carried as `DB-24`; `DB-02` is never reused, because the release document records it as closed | `DBA-D-02`, `DBA-R-11` |
| `D-23` | Operator decisions are dispatched in one batch to `operator_delegate`, whose answers are carried by the OD follow-up report marked *determine before next run* | `§9` `Q5`, `TL-05`, `AGENTS.md`, `agents/team_lead.md` |
| `D-24` | A landing that edits a design-owner document names `product_designer` in its gate column, and the renderer's pending design verdict is discharged in `L5` | `PD-D2`, `PD-D3`, `TL-07`, `R-PD-7`, `R-PD-8` |
| `D-25` | The cut's `CHANGELOG.md` bullet is inserted at a text anchor inside its own bullet, never by ordinal, line or heading count, and adds no heading | `DOC-02`, `DC-06` |
| `D-26` | Every surface printing a stored line passes it through `redact_text`, and each surface carries its own asserted case | `DV-12`, `IT-R-03` |
| `D-27` | Every measurement row names the commit it was taken at and is re-measured at the review head; no row is inherited from an earlier revision or a concurrent run | `TL-01`, `SP-RC-04`, `DOC-01`, `ARCH-07` |

---

## 6. The texts this cut writes

### 6.1 The one `spec/` write (`L2`)

The write does five things, in this order, and nothing else.

1. **The front matter keeps its clause, re-pointed.** The `DEV environment — recommendations after implementation` paragraph stays (the `Environment | DEV` row stays, and so does the sentence carving nothing out of `agents/itso.md` §3), its inline `*Check:*` line is **deleted**, and its trailing phrase `in the increment register of the part it concerns` is replaced by a pointer to `### 11.3` — the phrase contradicts `R-A-05`, which keys §13 by capability (`ARCH-10`).
2. **The mask norm is pinned beside `R-A-03`** as a new member clause of that item, written **without an uppercase RFC 2119 keyword** so the keyword/item parity test stays green: the masked form prints whole; `clip()` and `fit()` never split it and the 200-character cap stays exact; every surface that prints a stored line, the `--raw` paths of `views` and `external` included, passes it through `redact_text` first. No new item, no new id, no heading move (`D-06`, `ARCH-02`).
3. **`R-A-15` and its register** at `### 11.3 Post-implementation recommendation register (normative)`, inserted after §11.2's closing prose and before `## 12. Tests`: heading, then the item with one `SHALL` and one column-0 `*Check:*`, then a blank line, then the six-field table. The title begins with none of the nine declared security prefixes (`ARCH-01`, `D-02`, `D-03`).
4. **`S1-24`** records the revision, and the two declared ranges move: `tests/test_spec_truthup.py:464` `range(1, 15)` → `(1, 16)`, `:482` `range(1, 24)` → `(1, 25)`, with `R-A-10`'s check sentence moved from `S1-01` to `S1-23` and to `1..24` (`SP-RC-03`). `S1-24` and every register row carry **no** uppercase keyword and no `*Check:*`.
5. **The `SE-2` re-issuance** (`D-11`): the ceiling `2027-03-06T00:00:00Z` is unchanged, and the cell gains one sentence naming this landing consumed, so the re-issue is not born expired (`IT-R-07`, `ITSO-03`, `TL-04`). The release document's and the closure note's `SE-2` tables are restated cell-identically in the same commit; `SE-1`'s six rows stay byte-identical.

**Must not change:** the `Environment | DEV` row; the sentence carving nothing out of `agents/itso.md` §3; "still blocks the delivery"; "consigned forward to the next release"; `R-A-12`, `R-A-13`; `SE-1`'s six rows; the nine declared security headings and their titles; `## Part` (3); the `v1.x` increment rows (11); the §12 sentence and its two commit-anchored numerals (`D-17`).

**Budget the write must produce** (measured at base in parentheses): requirement items **15** (14), keywords **15** (14), `*Check:*` lines **15** (15 — one deleted, one added), `S1` markers **24** (23), `^| v1.` rows **11** (11), `^## ` headings **44** (44), `^### 11.` headings **3** (2), `requirement_ids()` blocks **11** (10), and the only unblocked item **`R-A-06`** (one of two today).

### 6.2 What a second writer owes, when the `achat` plan resumes

A re-derivation of its counts from the landed text; its id range starting at **`R-A-16`**; its `^### 11.` count from 3 and its `### 11.4` claim re-derived; its `S1` range plus one; its pin literals; its heading count; its `CHANGELOG` anchor by heading text; and a fresh ITSO verdict. It may not delete the DEV clause: the clause is the envelope `SE-2`'s Subject and reopen trigger rest on (`AR-05`).

---

## 7. The mask and the build floor (`L1`, `L1b`)

- **`transcripts.raw_line`** masks before it clips: `RAW {clip(redact_text(text)) or MISSING}` (`orchestration/transcripts.py:1024`). Because it is the single funnel, the fix reaches `render_stream`, `render_text_line`, `external.render_external` and the monitoring tail's reset/append at once (`DV-01`).
- **The two truncators never split the token** (`D-07`). One helper before `:687` — a `REDACTED` matcher and a `_mask_safe_ends(text, cut)` that walks the cut back by the token's own length while an occurrence straddles it and returns `(head, ELLIPSIS + REDACTED)` — is called by `clip()` (`:701`, cut = `MAX_TEXT - len(ELLIPSIS)`) and by `fit()` (`:749`, cut = `width - len(ELLIPSIS)`). Measured shape: `clip(redact_text('x'*187 + ' sk-' + 'B'*40))` is `'x'*183 + '...' + '***REDACTED***'`, **200** characters; `len(clip('x'*500)) == 200`; `clip(REDACTED) == REDACTED`; `fit('RAW ' + REDACTED, 80)` unchanged at 18; `tests/test_orchestration_transcripts.py:299` (`len(line) == len(prefix) + MAX_TEXT`) stays green (`ARCH-06`, `DV-09`, `PD-D1`).
- **Shape 8** loses its left `\b` from `_PREFIXED` (`:252`) and keeps its eight-character quantifier (`DV-02`). The measured side effect — a prose word ending in a provider prefix (`task-sketchbook`) becomes `task-sk***REDACTED***` — is fail-closed, matches the module's stated doctrine, and **must be pinned by a case** rather than left implicit.
- **The two `--raw` surfaces** mask their stored line: `views.py:172` (`else entry["raw"]`) and `external.py:298` (`record["raw"]`) pass through `redact_text`, and each carries its own asserted case in a new class `MaskTokenCutTest` (`DV-12`, `D-26`).
- **The new cases live in a new fixture function** `mask_token_lines()` in `tests/support/renderer_fixtures.py`, beside `sentinel_records()`; the shared `records()` fixture is not edited, so the six-producer equality test keeps measuring what it measured (`DV-03`, `DV-15`).
- **Build floor**: `pyproject.toml:2` and `tests/test_acpgen_packaging.py:212` move together to a parsed floor against one constant, `SETUPTOOLS_FLOOR = (84, 1, 0)` — the highest fixed version the advisory record names (`GHSA-xmj3-9gf7-h52w`), above CVE-2024-6345 (70.0.0), CVE-2025-47273 (78.1.1) and CVE-2026-59890 (83.0.0). The venv already carries 84.2.1 and the build requirement is metadata only, so no reinstall is forced; an offline editable reinstall survives only as `pip install -e . --no-build-isolation --no-index --no-deps`. Neither lock carries setuptools and that state is declared (`DV-14`, `T2-01`, `ITSO-07`).
- **Preview**: `build/previews/L1/probe_mask.py` (git-ignored), run with `.venv/Scripts/python.exe -B`, printing five lines that all end `***REDACTED***` or keep the token whole, and exiting 0. The auditable artefact stays the test, not the preview (`DV`-§4).

---

## 8. Role register

Ten seats reviewed revision v1 read-only, in two waves: wave 1 the Project Lead's frame plus `analyst`, `architect`, `spec_specialist`, `dba_dwh_specialist` and `itso`; wave 2 `developer`, `tester`, `documentalist` and `product_designer`, focused by wave 1. Nested delegation was not exercised: the primary thread dispatched each assignment, and every seat returned. No seat was unavailable. The `operator_delegate` answered the batched operator decisions in a separate dispatch (§9).

| Seat | Verdict | Contribution, and its disposition |
| --- | --- | --- |
| `team_lead` | approve-with-changes | `TL-01` stale base, `TL-02` the block has no heading, `TL-03` the check budget is 15 not 16, `TL-04` the `SE-2` question is a trap, `TL-05` the OD channel was bypassed, `TL-06` the wave arithmetic is wrong, `TL-07` the design gate sits on the wrong landing, `TL-08` the frozen-clause claim must be measured, `TL-09` no new `SE-` token. Adopted: all nine — `D-02`, `D-11`, `D-14`, `D-23`, `D-24`, `D-27`, `AC-10`, `AC-14` |
| `analyst` | reused, no follow-up | the plan-step findings `AN-01`…`AN-06` stand; `AN-04`'s first clause survives in `AC-17` (the verdict is void because the blob moved), and its second clause is settled by `D-11` rather than by a precondition |
| `architect` | approve-with-changes | `ARCH-01` the host heading and its exact structure (measured 11 blocks, 44 `## `, 3 `### 11.`, 15 = 15), `ARCH-02` no keyword in the register or `S1-24`, `ARCH-03` the §12 numeral is not a defect, `ARCH-04` `R-A-06` is the one unblocked item and it needs an asserting case, `ARCH-05` one failure not two, `ARCH-06` the exact 200-character shape, `ARCH-07` base and `CHANGELOG.md` co-ownership, `ARCH-08` the id/heading collision, `ARCH-10` the register phrase. Adopted: `D-02`, `D-03`, `D-07`, `D-08`, `D-17`, `D-19`, `AC-11`, `AC-13` |
| `spec_specialist` | approve-with-changes | `SP-RC-01` the anchor needs a heading, `SP-RC-02` `*Check:*` is 15, `SP-RC-03` the exact `S1-24` and range edits, `SP-RC-04` the base row, `SP-RC-05` the numeral is anchored and true, `SP-RC-06` the heading level and the safe `### 11.3`, `SP-RC-07` the test edits ride the write's commit, `SP-RC-08` no `v1.x` row. Adopted: §6.1, `AC-10`, `AC-12`, `AC-25` |
| `dba_dwh_specialist` | approve-with-changes, data dimension **no impact** | `DBA-D-01` no landing touches a store, a DDL or a transaction boundary, measured — and every landing must name the paths it writes; `DBA-D-02` `DB-02` is a **closed** code, the mount finding becomes `DB-24`; `DBA-D-03` withdrawal does not close it; `DBA-D-04` the two `DB-16` rows, placed; `DBA-D-05` the `SE-2` six-row digest `31bb3aa8…46a6`; `DBA-D-07` masking is presentation-only and changes no stored byte. Adopted: `D-22`, `AC-14`, `AC-15`, `AC-19`, `AC-26` |
| `itso` | **reject** | `ITSO-01` the clause is outside the nine headings, `ITSO-02` a write that pins a security rule fires the earlier event, `ITSO-03` `EXPIRED` is unlawful, `ITSO-04` a split mask token is not the closed form, `ITSO-05` the consignment must key on `agents/itso.md` §3, `ITSO-06` a socket-opening spec cannot stay published, `ITSO-07` four advisories not three, `ITSO-08` the record asserts a granted verdict, `ITSO-09` the base and `CHANGELOG.md`, `ITSO-10` `D-13` and the residue question disagree. Adopted: `L1`, `L1b`, `L2`, `L4`, `D-06`, `D-11`, `D-12`, `D-13`, `D-18`, `AC-15`, `AC-17`; the reject is **not overridden and not waived** — it is the reason `L4` exists and why no delivery claim is made before it |
| `developer` | approve-with-changes | `DV-09` the line-level `_mask_safe_ends` edit in both truncators, measured with the suite green, `DV-10` the budget, `DV-11` one failure named, `DV-12` the two `--raw` surfaces have no check, `DV-13` the base row, `DV-14` the parsed floor and the offline reinstall path, `DV-15` the fixture and class placement, `DV-16` no code change outside `spec/` and `tests/`, `DV-17` the test edits must ride the write. Adopted: §7, `D-07`, `D-09`, `D-26`, `AC-04`…`AC-09` |
| `tester` | **not accepted as written** | `T2-01` `AC-08` is satisfied by the defect, `T2-02` `AC-22`'s count, `T2-03` `AC-15` cannot redden, `T2-04` `AC-15` pins a falsified sentence, `T2-05` `AC-13`/`D-17` withdrawn, `T2-06` 15/15/15, `T2-07` the four owed rows, `T2-08` the suite chain must be measured. Adopted: §4 in full, `AC-23` |
| `documentalist` | **revision v1 fails the documentation gate** | `DOC-01` base row and `AC-01`, `DOC-02` the `CHANGELOG` anchor and no new heading, `DOC-03` the seven-section note and the OD report's four columns, `DOC-04` the Authority row, `DOC-05` the vacuous range, `DOC-06` the Security row, `DOC-07` `DB-16`, `DOC-08` `docs/README.md`, `DOC-09` the as-built row without a fence, `DOC-10` append-only, `DOC-11` the revision record, `DOC-12` `AC-06` is vacuous. Adopted: `L5`, `L6`, `D-10`, `D-15`, `D-21`, `D-25`, `AC-18`…`AC-22` |
| `product_designer` | reject as written, repairable in v2 | `PD-D1` `fit()` also splits the token, `PD-D2` the design verdict is still pending in `docs/tasks/transcript-renderer.md`, `PD-D3` `L5`'s gate, `PD-D4` five additive-discipline traps including the fence rule, `PD-D5` the rendered bytes of a masked line do change and truncating a mask is a defect in its own right, `PD-D6` the withdrawal needs a record line, `PD-D7` `PD-05` still holds. Adopted: `D-07`, `D-24`, `AC-07`, `AC-21`, `AC-22` |

**Design impact: present, and now discharged rather than declared.** The seat was required, not waived: the cut changes rendered transcript bytes on four surfaces, it corrects an as-built design row, it discharges a pending design verdict, and the tree carries a user-facing component spec whose UX claims cannot be tested in process — which `D-12` withdraws. Its no-impact ruling on the `select` prompt (`PD-05`) is recorded because it is a ruling, not a silence: `R-A-15`'s block sits in §11, `## 7. Table selection` is untouched, and `tests/test_design_checklist.py` keeps reading that heading.

**What may and may not change byte-wise (`PD-D5`, `PD-03`).** Unchanged: the eleven labels of `R-A-01`, the 80-column budget, `-`, `--:--:--`, the `->`/`<-` direction markers, the four transcript-state sentences, and the masked form itself. Changed: only the bytes of a value that is a secret today — a masked value prints `***REDACTED***` whole instead of a truncated prefix.

---

## 9. OD follow-up report — determine before next run

The three operator decisions of revision v1 were batched to `operator_delegate` in one dispatch, together with two authorisation questions the review raised. All five carried an endorsed recommended option, so none went back to the operator (`agents/operator_delegate.md` rule 3). Answers are in French in the run record; the rows below are the follow-up report `agents/team_lead.md` requires.

| id | Question | Answer given | Determining rule or role | Clauses it modifies |
| --- | --- | --- | --- | --- |
| `Q1` (`OD-RC-1`) | disposition of `spec/orchestrator_gui.spec` | **withdraw it from `spec/`** until its own normative gate | `itso`, `IT-R-06`, rule 2; Part A §2 | `D-12`, `L6`, `AC-24`, `docs/README.md`, `CHANGELOG` `### Removed` |
| `Q2` (`OD-RC-2`) | the `SE-2` state before the cut | **re-issue at the same ceiling** `2027-03-06T00:00:00Z`, at the new blob, before the landing that records a granted verdict | `itso` + `D-04`, `IT-R-07`, `ITSO-03` | `D-11`, `L2`, `AC-15`, the three `SE-2` carriers |
| `Q3` (`OD-RC-3`) | the at-rest residue of `BLK-RAW-UNMASKED` | **formal, time-bound risk acceptance**, six fields, owner `itso` | `itso`, rule 2; rule 8's only written carrier | `D-13`, `L5`, the closure note's per-landing table |
| `Q4` | authorise the removal of the committed `spec/orchestrator_gui.spec` | **yes**, recorded as withdrawn with its reason and a re-proposal path | `itso`, `IT-R-06`, Part A §2, the blob-pin procedure | `L6`, `AC-24` |
| `Q5` | authorise one-batch delegation of the next cycle's ODs | **yes**; only questions without a recommended option reach the operator | `AGENTS.md`, `agents/team_lead.md` OD §1 | `D-23` |

The remaining item is not a decision but a gesture the console owns: the commit/push choice at the end of the step (`AGENTS.md`, "Commit and push").

**Required-role gaps: none.** All ten review seats delivered, the delegate answered all five questions, and the design dimension is present and discharged by `L5`. Two role findings remain open **by design**, not by omission: the ITSO's reject stands until `L4` re-issues the verdict at the shipped blob, and the tester's acceptance set is only as good as the landings that measure it.

---

## 10. Risks, debts and reservations

| id | Risk or debt | Disposition |
| --- | --- | --- |
| `RK-01` | The base moves under the cut: three runs share this worktree and landed three commits during this review | `D-14` worktree isolation; `D-27` re-measurement; `AC-01` and `AC-23` re-measure at the landing |
| `RK-02` | One `spec/` write now carries four purposes (the clause pointer, the mask norm, `R-A-15` + register + `S1-24`, the `SE-2` re-issuance); a defect costs the whole cut | §6.1 states the exact content, the must-not-change list and nine counts; `AC-10`…`AC-15` redden per purpose |
| `RK-03` | `DB-16`, `DB-04`, `DB-08`, `DB-13`, `DB-18`, `DB-24` stay open | registered with owner and reopen condition at `L5`; `AC-19` measures the `DB-16` carriers and `DB-24`'s row; none is paid here |
| `RK-04` | `BLK-RAW-UNMASKED`'s at-rest half | `D-13`; no rule-8 reservation may stand in for it |
| `RK-05` | The advisory record is stale: no source was re-reached this pass | `D-18`; no closure claim; the record names the four advisories |
| `RK-06` | A patch release cannot contain a component bump, and this cut makes none | `D-20`, `AC-10`'s `^\| v1\.` row count |
| `RK-07` | Two other plans claim this cut's id, heading and `CHANGELOG` anchors | `D-19`, `D-25`, §6.2: they renumber and re-anchor; this write lands first |
| `RK-08` | The `SE-2` re-issuance adds one scoping sentence to a cell `tests/test_release_docs.py` compares field-wise | `D-11`, `AC-15`: the three carriers are restated in the same commit and the ceiling does not move |

---

## 11. What approval authorises, and what it does not

**Authorised by this plan's approval:** `V0`, `L1`, `L1b`, `L2`, `L3`, `L4`, `L5`, `L6` as local commits on the task branch, each with the five markers of §3; the withdrawal of `spec/orchestrator_gui.spec` from `spec/` (`Q4`); and the at-rest risk acceptance of `D-13`, recorded not executed.

**Not authorised:** any push or merge (the console owns integration); the creation or publication of a `v2.3.0` branch or tag; any `spec/` write beyond the single one of §6.1; any rotation, deletion or scrub of on-disk transcripts (`D-13` records an acceptance, it destroys nothing); and any claim that a blocked code is closed.

**Held back deliberately:** the ITSO's reject is not waived. `L4` exists so that the verdict is re-issued against the blob that ships; if it is not, nothing in this cut may be called delivered.

---

## 12. Next steps, in order

1. The operator approves or rejects this revision.
2. On approval: `V0` (record the six commits of §1.2, re-measure the base), then `L1` and `L1b` in the isolated worktree.
3. `L2` — the single `spec/` write and its test companions — declared red in `test_spec_blob_pin` only, one failure named; `L3` closes it with the re-pin, pushed together.
4. `L4` — the specification gate and the ITSO verdict at the new blob; nothing is called delivered before both name it.
5. `L5` and `L6` — the corrections of fact, the design discharge, the cut's task note, the withdrawal record, the OD follow-up report, the changelog.
6. The tester's and ITSO's independent approval of one synchronized SHA, then the console's integration.

---

## 13. Revision record, v1 → v2

One row per finding id revision v1's record cites - **69** ids, measured: `AN` 1-6, `AR` 1-7, `SP` 1-8, `DB` 1-7, `IT` 1-8, `DV` 1-8, `TS` 1-7, `DC` 1-8, `PD` 1-10 (the `DB-16` token the record also uses is a debt code, not a finding id). `adopted` = the change is in this revision; `withdrawn` = v1's position is abandoned and the row says why; `reused` = the finding stands unchanged in this revision. `DOC-11`'s own check estimated 72; the measured count is 69, and the estimate is corrected here rather than padded.

| id | v1 | v2 |
| --- | --- | --- |
| `AN-01` | adopted | `reused`: base re-measured at `54903a7` (`D-27`) |
| `AN-02` | adopted | `reused`: the self-quoting check is replaced (§6.1.1) |
| `AN-03` | adopted | `reused`: the mask findings ride the single write (`D-06`) |
| `AN-04` | reconciled | `adopted` in `AC-17` (verdict void) and `D-11` (re-issue in `L2`) |
| `AN-05` | adopted | `reused`: `AC-18`, `DOC-05` |
| `AN-06` | adopted | `reused`: `D-05`, §1.5 |
| `AR-01` | adopted | `reused`: §1.2 records six commits |
| `AR-02` | adopted | `reused`: `D-01`; extended by `ARCH-08` (`D-19`) |
| `AR-03` | adopted | `reused`: `D-03` |
| `AR-04` | adopted | `withdrawn` as insufficient on its own: the locator is necessary and was not sufficient (`ARCH-01`, `D-02`) |
| `AR-05` | adopted | `reused`: the clause is re-pointed, §6.1.1 |
| `AR-06` | adopted | `reused`: `D-12` now withdraws the file |
| `AR-07` | advisory | `adopted`: `AC-17`, `DOC-06` |
| `SP-01` | adopted | `reused`, one numeral corrected: `*Check:*` 15 (`D-27`, `SP-RC-02`) |
| `SP-02` | adopted | `reused`: `S1-24` and both ranges (§6.1.4) |
| `SP-03` | adopted | `adopted` with its consequence: the block needs a heading (`D-02`, `ARCH-04`) |
| `SP-04` | adopted | `reused`: single carrier, §1.4 |
| `SP-05` | adopted | `reused`: `D-12` |
| `SP-06` | advisory | `reused`: `D-04`, narrowed by `D-11` |
| `SP-07` | advisory | `reused`: `D-27` |
| `SP-08` | advisory | `adopted`: the phrase is dropped (§6.1.1) |
| `DB-01` | adopted | `reused`: §1.2 |
| `DB-02` | blocking | `withdrawn` as a code: reused from a closed finding; the mount finding is `DB-24` (`D-22`) |
| `DB-03` | adopted | `reused`: `AC-15`, `D-04` |
| `DB-04` | adopted | `reused`: `AC-19` |
| `DB-05` | advisory | `reused`: `RK-03` |
| `DB-06` | advisory | `reused`: `RK-03` |
| `DB-07` | advisory | `reused`: §2 "Declined" |
| `IT-01` | blocking | `reused`: `L4`, `AC-17` |
| `IT-02` | blocking | `adopted`: `D-06` withdraws v1's code-only position |
| `IT-03` | blocking | `reused`: `L1`, `D-13`, `AC-04`, `AC-08` |
| `IT-04` | blocking | `reused`: `AC-05` |
| `IT-05` | blocking | `reused`: `AC-09`, `D-18`; four advisories, not three |
| `IT-06` | blocking | `reused`: `D-12` withdraws the file |
| `IT-07` | advisory | `reused`: `L4` |
| `IT-08` | advisory | `adopted`: `AC-17`, `AC-18` |
| `DV-01` | adopted | `reused`: §7 |
| `DV-02` | adopted | `reused`: shape 8, pinned by a case |
| `DV-03` | adopted | `reused`: `DV-15` fixture placement |
| `DV-04` | adopted | `reused`: `D-08` |
| `DV-05` | adopted | `reused`: `AC-13` |
| `DV-06` | adopted | `reused`, corrected: 15/15/15/24 (`AC-10`) |
| `DV-07` | advisory | `reused`: `D-09`, `DV-14` |
| `DV-08` | advisory | `reused` and promoted: `D-14` is a precondition |
| `TS-01` | adopted | `reused`: `D-27` |
| `TS-02` | adopted | `reused`: `D-02`, `AC-11` |
| `TS-03` | adopted | `reused`: `AC-09` |
| `TS-04` | adopted | `reused` and extended: five rows replaced, not four (`T2-01`…`T2-05`) |
| `TS-05` | advisory | `reused`: `AC-04`…`AC-08` |
| `TS-06` | advisory | `reused`: `DOC-05` |
| `TS-07` | advisory | `reused`: §1.5 |
| `DC-01` | adopted | `reused`, narrowed to seven sections (`D-15`) |
| `DC-02` | adopted | `reused`: `AC-20` |
| `DC-03` | adopted | `reused`: `AC-17`, `AC-18` |
| `DC-04` | adopted | `reused`: `AC-19` |
| `DC-05` | adopted | `reused`: `AC-13` |
| `DC-06` | adopted | `reused` and extended: the withdrawal bullet, `D-25` |
| `DC-07` | advisory | `reused`: `AC-24`, `DOC-08` |
| `DC-08` | adopted | `reused`: `D-16`, `AC-27` |
| `PD-01` | adopted | `reused`: §7 |
| `PD-02` | adopted | `reused` and extended to `fit()` (`D-07`, `PD-D1`) |
| `PD-03` | advisory | `reused`: the byte-identity list is stated in §8 |
| `PD-04` | adopted | `reused`, with the fence rule added (`DOC-09`, `PD-D4`) |
| `PD-05` | no impact | `reused`: `R-A-15` sits in §11, `## 7` untouched |
| `PD-06` | adopted | `reused`: `D-12` |
| `PD-07` | adopted | `reused`: `D-12` |
| `PD-08` | advisory | `reused`: `AC-24` |
| `PD-09` | adopted | `reused` and extended to five trap classes (`PD-D4`, `D-10`) |
| `PD-10` | advisory | `reused`: `AC-21` |
