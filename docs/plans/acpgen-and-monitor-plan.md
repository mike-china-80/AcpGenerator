# Proposed plan — `spec/acpgen_and_monitor.spec` (Parts A, B, C)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v5 — plan-review return, awaiting the operator's approval and two authorisations (§5.2).** It records the operator's three answers as closed decisions, a re-measured baseline, the disposition of three commits that landed during earlier reviews, the eleven spec-gate conditions, and the tasks that carry them. Nothing here is authorised or started. Revision v5 supersedes v4 (`08802a9`); the changes are listed in §0. |
| Request | `spec/acpgen_and_monitor.spec` (the spec is the request and defines its scope), confirmed as the release authority by OD-1 B. **Baseline pinned to commit `37e826e`**: 2667 lines, sha256 `c688a1b4…`. Every citation below is to that blob. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, reviewed at HEAD `37e826e` **= `origin/task/acpgen-v2.3.0`** with a clean tree. This revision is committed on top of that baseline and touches this file only; read the baseline as `37e826e`, never as "HEAD". The branch **moved three times inside this review** (§1.3), so no verdict is claimed against the worktree. |
| Prepared by | Primary thread, dispatching the Project Lead's assignments. Nested delegation is unavailable in this client, so every consultation ran from the primary thread as a generic child given its role ID, worktree and exact `agents/<id>.md` path, instructed to read `AGENTS.md` and that profile first, read-only. |
| Consultations | **Two waves in this phase, eight roles, all read-only.** Wave 1: `team_lead`, `spec_specialist`, `architect`, `product_designer`. Wave 2, focused by wave 1: `itso`, `tester`, `documentalist`, `analyst`. `dba_dwh_specialist` and `developer` are **reused from the `plan` phase** (§8). No role was unavailable. |
| Gate | `spec_specialist` re-ran the gate on the blob above: **FAIL, conditions C1–C11** (§4.3). All eleven are carried as work. The gate **pass** is an implement-boundary condition, not an approval precondition. |
| Competing request | `docs/plans/acpgen2-plan.md` stays withdrawn by notice (OD-15); it is not deleted. |
| Predecessor | v4 (`08802a9`) recorded six answers and left Q1–Q3 open. v3 (`97924a0`), v2 (`9fb37dd`) and v1 are superseded; **do not cite their line numbers or hashes.** |

## 0. Revision history

- **v5 (this document)** — the plan-review return after the operator's three answers. Changes: baseline re-measured at commit `37e826e` and every figure re-pinned; the three commits that landed during the review (`a116679`, `61a24be`, `37e826e`) **absorbed as baseline with retroactive reviews**, not reverted (§1.3); **T0 struck down to bookkeeping** because its quarantine and index-preservation premises no longer have an object; Q1 = A priced and landed as an imperative pointer plus a full English translation of `spec/monitoring.spec`; the identifier collision resolved (renderer `v1.12` → `v1.15`, extraction `v1.16`) and the component numeral **re-derived to `1.15.0`, replacing the `1.12.0` of Q3's premise** (§5.1); `T1b-3` created for the agreement test; `OD-17` resolved against a static allowlist on ITSO precedence; the eleven gate conditions enumerated with a source each; four acceptance checks that could not fail replaced; the design register corrected in both directions and completed; the dead figures 925, 955 and 956 retired for good.
- **v4** (`08802a9`) — six answers folded, Q1–Q3 left open, written against a dirty worktree at `97924a0`. Superseded.
- **v3** (`97924a0`), **v2** (`9fb37dd`), **v1** (uncommitted) — superseded, not citable.
- **Findings superseded, recorded not dropped:** `DB-17` and `DB-21` are `T4`'s regenerator and SQL-shape scanner; `DB-20`/`DB-23` keep their substance and gain rule sentences in `T1b-2`; v4's §1.5 defect rates are **claimed, not reproducible**, and are replaced by measured code properties (§1.5).

## 1. Baseline, measured at `37e826e`

### 1.1 The suite

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
→ Ran 963 tests in 36.7 s — OK (skipped=12), exit 0
```

Measured by the `tester` three times at `37e826e`, with `git status --porcelain` identical before and after each run; independently reproduced in this phase at `a116679` (963 / 36.3 s / OK, exit 0). Interpreter `.venv` CPython 3.14.7 (win64).

**Three of v4's four counts are dead and must never be cited again:**

| Figure | State | Why |
| --- | --- | --- |
| **963** | live, **point measurement only** | valid at `37e826e`; never a forward figure — `T1b-3` adds a module |
| **925** | **dead** | described a checkout excluding two *untracked* modules; both are tracked since `a116679` |
| **955** | **dead** | described `T0` quarantining the 8-test module; that scope is struck (§3) |
| **956** | **never a count** | it is `a116679`'s insertion total (`git show --stat a116679` → 956 insertions, 28 deletions) |

The 12 skips, composition measured: **6** POSIX-pty (`test_achat_confirm` ×5, `test_achat_token_surface` ×1), **5** POSIX-permission (`test_achat_state` ×4, `test_achat_exitcodes` ×1), **1** static scan (`test_static_scans.GuiDenylistTests.test_gui_module_denylist`, skipping because `acpgen/gui.py` is absent). `tests/test_acpgen_packaging.py:380-397` **passes today** and starts skipping once L7 lands, so `T5` must make it skip-free rather than trade a behaviour's only test for a skip.

### 1.2 What is already implemented

| Part | State | Evidence |
| --- | --- | --- |
| A (control plane) | 15 modules, component `1.11.0`; L1–L5 and v1.6–v1.11 shipped; the v1.12 renderer and v1.13 GUI-follow amendments **landed as code at `a116679`**; the §16.12 About entry exists | `python -m orchestration --version` → `1.11.0`; `orchestration/monitoring_gui.py:18-47` |
| B (generator) | **23 modules** today (`24` once `gui.py` lands), component `2.3.0`; L1–L6 shipped; `gui` declared and refusing | `acpgen --version` → `2.3.0`; `acpgen/gui.py` absent |
| C (achat monitoring) | 11 verbs, 10 `achat/monitoring/` modules, 12 `test_achat_*` modules; **under Q1 = A its normative home becomes `spec/monitoring.spec`** | `achat/cli.py:26-37`; `git ls-files achat/monitoring/` → 10 |

Two documentation pages advertise `acpgen gui` (`docs/README.md:15`, `docs/monitoring.md:99`) and `README.md:98-100` advertises `select --interactive`; both commands refuse.

### 1.3 Three commits landed during the reviews — and they are absorbed, not reverted

| Commit | What it did | Authorised by | Disposition |
| --- | --- | --- | --- |
| `69902f5` | restored `spec/acpgen.spec` to the 2489-line merged content; preserved the 292-line `acpgen2 v1.0.0` blob at `32a998d:spec/acpgen.spec` | OD-5 answer | **Done.** The index now holds 2489 lines; nothing is staged |
| `a116679` | **published** the parked renderer work (`transcripts.py` +138, `external.py`, `monitor.py`, `monitoring_gui.py`, two now-tracked test modules of 30 and 8 tests, two `docs/tasks/` notes) **and amended the release authority by 75 lines** (v1.12 renderer, v1.13 GUI follow, §13 rows, Part A Status row) | **nothing** — it contradicts plan v4 §10, which excluded that work | **Absorbed as baseline** with retroactive `tester` + `itso` review against that exact SHA (`T0` records it, §4.1) |
| `61a24be`, `37e826e` | amended `agents/team_lead.md` rule 6 (OD auto-resolution) and added a 19-line **v1.14 governance amendment** to the authority | a rule change, then spec text citing it | **Absorbed**; `37e826e`'s 19 lines are repaired as gate condition **C10** |

The Lead's reasoning, applied rather than assumed: the branch is **published** (`git rev-parse HEAD origin/task/acpgen-v2.3.0` → both `37e826e`), `AGENTS.md` bars force-pushing a shared branch, and a revert would delete 94 lines of normative text that Q1, Q3, OD-8 and OD-16 now rely on — while `team_lead.md` precedence rule 4 and `agents/spec_specialist.md` §1.11 both bar the silent deletion a revert implies. The residual defect is **authorisation, not content**, so the remedy is a review. **This absorption is the first of the two acts §5.2 asks the operator to confirm.**

Consequence for every check below: **no acceptance check reads `.acp-orchestrator/`**, none pins a worktree hash, and every spec quotation is `git show <sha>:spec/…`. The authority grew 2587 → 2648 → 2667 lines during the three reviews; that is why §1.1's count is a point measurement and why `T1a` re-pins the blob before its first commit.

### 1.4 Identifiers in play

| Id | Subject | State after this plan |
| --- | --- | --- |
| release `v2.3.0` | first `Version` row, line 5 | unchanged; the only row `SPEC_VERSION_RE` may match |
| Part A component `1.11.0` | row 58 (declaration), 63, 864, 1467, 2382, 2409, 2411, 2493 | **8 literals**, moved in one commit to `1.15.0` by `T1b-2` |
| Part B component `2.3.0` | row 1637 | unchanged, and must keep differing from the Part A cell |
| `v1.10` | backend stderr (1404) | §13 row missing → `T1b-1` |
| `v1.11` | Runs/Threads reorder + vibe-only backend (1420, 1441) | §13 row missing → `T1b-1` |
| **`v1.12`** | **two claimants**: §16.12 version embedding (1464) **and** the renderer (60, 157, 399, 938, 1226, 1227, 1249) | §16.12 **keeps** `v1.12`; the renderer becomes **`v1.15`** (`T1b-1`) |
| `v1.13` | GUI follow (60, 165, 939, 1341, 1396) | stands |
| `v1.14` | governance: OD pre-check and auto-resolution (173) | stands; repaired by C10 |
| **`v1.15`** | the renderer block, after reassignment | free until `T1b-1` |
| **`v1.16`** | the Part C extraction, recorded as `S1-20` | free; **no §13 row** (structural, not a capability) |

The reassignment is a *repair of a duplicate identifier*, so it needs no operator decision; it needs a record, which `T1b-1` writes in the header trail and at §16.12. **Blast radius, measured:** `git grep -c 'v1\.12'` → **43 occurrences in 12 files**, of which 8 are in the authority and 10 are code docstrings in `orchestration/` (`external.py:235`; `monitor.py:373,388`; `transcripts.py:321,336,380,399,417,456,467`) owned by `T2`; 4 in `tests/test_orchestration_transcripts.py`; the remainder is frozen history.

### 1.5 What the committed renderer actually does — measured, not claimed

v4's rates (1 699 empty `AGENT` bodies, 4 131 degraded `TOOL` lines, 20.9 % over 80 columns, one 1 420-column stderr line) came from `.acp-orchestrator/`, are **not reproducible**, and two of them are refuted by the code now at HEAD. They are replaced by code properties, measured at `37e826e`:

| Design condition | State | Evidence |
| --- | --- | --- |
| one readable labelled line per record | **partly** | `render()` emits one element per record (`transcripts.py:416-452`) but label-only lines survive: `'14:10:43 <- item/completed  AGENT '` |
| no empty `AGENT`/`THOUGHT` body | **partly** | `_chunk_text` (`:320-333`) reads `text`, a `content` dict, or a list of such — the capture defect is fixed; but `_render_item` still reads only `item.get("text")` (`:310`), so `item/completed` with the ACP content shape renders empty, as does a non-text content part |
| `TOOL` carries status, kind and title | **partly** | status falls back to the update top level (`:342`); **kind and title do not** (`:356-358`) → `TOOL [completed] id=c1` for a payload carrying top-level `title`/`kind`/`status` |
| stderr through the same clip | **unmet** | `:424-428` appends `record.get('payload','')` raw; a 600-character payload renders a 618-column line |
| control bytes stripped | **unmet** | no filter anywhere; `render()` returns `'AGENT a\x1b[31mRED\x07b'`. The project's own `achat/presentation.py:43-55` already solves this |
| one record, one physical line | **unmet** | one stderr record containing `\n` renders **2** physical lines; `clip()` collapses whitespace for every other field (`:292-295`), `monitoring_gui.format_tail_line:286-299` does not |
| 80-column soft budget | **unmet** | no `fit()` and no width parameter in `orchestration/`; `MAX_TEXT = 200` (`:22`); measured `USAGE` line 108 columns, `PERMISSION` line 131 |
| four transcript states distinguishable | **partly (1 of 4)** | absent → `WorkflowError("No transcript at {path}.")` (`:145`, and it prints a local path); present-but-empty → `views.py:95-96` claims absence; present-but-unparseable → silently skipped (`:160-161`), no warning; non-JSON → bare clipped text, no `RAW` label (`:459-462`) |
| no secret on any surface | **unmet** | `views.transcript_text` (`:90-94`, the CLI pretty path **and** the MCP tool via `mcp.py:238`) and `monitor._tail_reset` (`monitor.py:436-439`) render records unredacted; only the delta paths redact. Free-text detector: `redact_text('Authorization: Bearer abc')` unchanged, `x-api-key: abc` → `'x-api-key*** abc'`, `client_secret=abc` unchanged; key set is **8** names against Part C's **19**, and `redact()` never applies the pattern pass to a string value |
| zero tests on any of it | **measured** | `grep -ci redact` on the three orchestration test modules → 0/0/0; no secret fixture; the one ANSI assertion (`tests/test_orchestration_transcripts.py:230-237`) uses `"x" * 500`, which contains no control byte, so it passes vacuously |

**The `T2` premise is therefore "make the format table true and testable", not "implement from scratch".** Three of the nine conditions are partly real; six are not.

### 1.6 Claims refuted in this phase

- **"The parked work is untracked and unpublished."** Falsified by `git ls-files` and `git rev-parse HEAD origin/task/acpgen-v2.3.0` (§1.3).
- **"The 292-line blob is on no ref and is the only copy at risk."** It is the committed tree entry at `32a998d` (292 lines, sha256 `789baa78…`), an ancestor of HEAD and published. OD-5's preserve-then-restore has **no object**. The recovery claim for `spec/acpgen.spec` still holds: 2489 lines, blob `0a51818c…`, identical at `97924a0`, `a116679` and `HEAD`.
- **"`tests/test_orchestration_delivery.py:361-366` stays green unedited."** `:26` sets `SPEC_PATH = spec/acpgen.spec` and `:368` reads it, so Q2 = A raises `FileNotFoundError`. Only the pattern assertion at `:361-365` is edit-free.
- **"The merged spec contains zero '80 column' sentences."** Three exist, all in Part B (1825, 2064, 2531-2532). The narrow true claim stands: **Part A has no width rule**. `grep -c '```mermaid'` → **0**, so there is no diagram to preserve.
- **"Three loaders." / "44 changelog lines must be repointed." / "every relative link resolves."** The citation population is wider than three; the 44 `CHANGELOG.md` occurrences are history and are frozen (`CHANGELOG.md` has exactly one `## ` heading, `[Unreleased]`); the record set carries **one dead relative link** — `spec:959` → `../tests/test_orchestration.py`, which does not exist.
- **"§12's `tests/` sentence."** `git ls-files tests | wc -l` → **100** tracked files; the sentence "no `tests/` tree is tracked … none has ever been committed" is false.
- **"The spec gate passed."** It ran and returned FAIL, twice. It has never passed.

## 2. Scope

**In scope** — each item is an unmet normative requirement of the request or a defect measured above:

1. **Hygiene and governance record** — `AGENTS.md` role row and Part C owner, withdrawal notice for the competing plan, the three-commit disposition record (`T0`).
2. **One authority** — repoint the readers, amend the frozen-seam clause, retire `spec/acpgen.spec`, enable the authority-uniqueness control (`T1a`, two commits).
3. **Spec truth-up before the code** — the label set, the identifier reassignment, requirement IDs in the amended blocks, the Part C extraction with its translation, the citation sweep, the `v1.14` repair (`T1b-1`).
4. **Renderer conformance** — capture-shape reader completion, one redaction invariant, control-byte strip, stderr clip, one physical line per record, width fit with the preserved-token floor, one renderer for four surfaces (`T2`), with its evidence layer (`T3`).
5. **Free-text redaction detector** — closed key set and closed shape set written in the authority, wired and tested (`T2b`).
6. **Sandbox env** — default-deny allowlist handed to the single spawn seam, display variables granted per run (`T2c`).
7. **Part B L7 — `acpgen gui` and `/about`** (`T5`).
8. **Confirmed generator defects** `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23`, one golden regeneration (`T4`).
9. **`DB-16`** — the hub/link uniqueness ruling, its enforcement, the §15.6 contradiction (`T8`).
10. **`select --interactive`** (`T6`), **`--target all` closure** (`T7`).
11. **Spec truth-up after the code** — the code-dependent sentences, the width norm, the component value and the coupling rule (`T1b-2`), and the agreement test (`T1b-3`).
12. **Documentation, changelog, release note** — including in-place correction of the two published notes (`T9`).

**Three scope additions, authorised by rule, not by preference — approval of this plan authorises them:**

| Addition | Rule that forces it | Cost |
| --- | --- | --- |
| **Full English translation of `spec/monitoring.spec`** (71 lines) alongside its §0 rewrite | `AGENTS.md` Language: "All generated content must be in **English**: specs (`./spec/`)", no exception clause; `agents/itso.md` §5 admits no **undated** divergence; `agents/spec_specialist.md` §1.7/§1.12 | ~69 body lines + header + changelog, in `T1b-1`, reviewed clause by clause against the French original with the four security clauses shown preserved |
| **Per-run grant of `DISPLAY`/`WAYLAND_DISPLAY`/`XAUTHORITY`** instead of a static allowlist entry | `team_lead.md` precedence rule 2: an ITSO position is never overridden; the ITSO measured that a static entry hands every sandboxed agent synthetic input, clipboard and screen capture on the operator's X server | one flag on `sandbox run`, one test, and a §19 amendment in `T1b-2` |
| **C5's 80-column norm for Part A** | OD-16 A, an operator answer | one Part A norm clause plus a preserved-token floor; the request does not source it and the plan says so |

**Out of scope, as decisions rather than omissions:** the `acpgen2` direction (OD-15); building the Part A §12 suite (OD-14: recorded, not built); rebuilding Part C (it is delivered; only its normative home moves); implementing the parked `v1.13` amendment (it landed at `a116679` and is absorbed); deleting or rewriting any published commit; a document-wide RFC 2119 retrofit (C3 is amendment-scoped, §4.3); `spec/achat-web-cli.spec`'s French text (a second pre-existing breach of the English rule, recorded and not fixed here); closing `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-NLS-HASH`, which reopen only with operator-executed evidence.

## 3. Task order and ownership

One writer **per token class and per file at a time**; where two tasks touch one file they are sequenced and the plan says so. `CHANGELOG.md`, `README.md`, `docs/monitoring.md`, `docs/orchestration.md`, `docs/team-workflow.md` are written once, in `T9`; `docs/README.md` is written by `T1a` (it gains the authority section and the correction-notice convention) and read by everyone else.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **T0** | Bookkeeping and governance record: add the `spec_specialist` row and the Part C owner line to `AGENTS.md`; mark `docs/plans/acpgen2-plan.md` withdrawn; record the disposition of `a116679`, `61a24be`, `37e826e` and the preserved 292-line blob; record the two retro reviews as supplied evidence. **No quarantine, no `git restore --staged`, no file moves** | `documentalist` | `AGENTS.md`; `docs/plans/acpgen2-plan.md` (notice only); `docs/tasks/plan-hygiene.md`; `docs/tasks/absorbed-commit-a116679.md` (owner `tester`) | OD-10, OD-15, O-1 | `team_lead`, `itso` |
| **T1a** | Authority switch, **two commits on one branch, one unpushed window**: commit 1 repoints `delivery.spec_release` to the authority through one named constant, amends Part B §20.1 V4 and Part A §11.1, repoints the path constants in the three test modules and the two operator messages, adds the authority section and the correction-notice convention to `docs/README.md`, seeds `tests/test_spec_authority.py`; commit 2 retires `spec/acpgen.spec` and enables the uniqueness assertion | `documentalist` | `orchestration/delivery.py`, `orchestration/__main__.py`; `spec/acpgen_and_monitor.spec` front matter and V4/§11.1; retirement of `spec/acpgen.spec`; `docs/README.md`; `tests/test_acpgen_packaging.py` (path constant and message only), `tests/test_orchestration_delivery.py` (path constant only), `tests/test_spec_authority.py` (new); docstrings of `acpgen/{deploy,discovery,errors,manifest,model,odtgen,odt_api,presentation,rules,snapshot}.py` and `orchestration/agents.py`; `docs/tasks/spec-authority.md` | `T0`; OD-1 B, Q2 | `spec_specialist`, `architect`, `tester` |
| **T1b-1** | Spec truth-up, content and identifier assignment: close the label set and reconcile the stderr shape (C1); reassign the renderer to `v1.15`, add the `S1-20` extraction record, add §13 rows for `v1.10`, `v1.11`, `v1.14`, `v1.15` keyed by subject (C2); give the amended blocks requirement IDs, one RFC 2119 keyword and one acceptance check, with the document-wide absence recorded out of scope (C3); replace Part C with an imperative English pointer and rewrite `spec/monitoring.spec`'s §0 in the translated file (C6); sweep the eight self-citations and retire the dead `spec:959` link (C7); write the redaction invariant and the closed key and shape sets as norm text (C4, normative half); repair `v1.14` (C10) | `documentalist` under `spec_specialist` text | `spec/acpgen_and_monitor.spec` (all content, and the `v1.1x` tokens); `spec/monitoring.spec` (translation, header, §0, changelog); `tests/test_spec_truthup.py` (new); `docs/tasks/spec-truthup-labels.md` | `T1a` commit 1; Q1 | `spec_specialist`, `team_lead`, `product_designer` |
| **T2** | Renderer conformance to the closed format: re-measure the defect list at its base commit, then complete the reader (top-level `title`/`kind`, non-text content parts), one redaction invariant across reset and delta, control-byte strip using `achat/presentation.py`'s precedent, stderr clip, one physical line per record, width fit with the preserved-token floor, one renderer for four surfaces (`format_tail_line` deleted), and the `v1.15` docstring re-citation. **Freezes its format table in its own note** | `developer` | `orchestration/transcripts.py`, `external.py`, `monitor.py`, `monitoring_gui.py`, `views.py`; `docs/tasks/transcript-renderer.md` | `T1a`, `T1b-1`, OD-3, OD-8 | `itso`, `product_designer`, `tester` (a session other than `T3`'s author) |
| **T2b** | Free-text detector: closed key set (⊇ the 19 names, plus `x-api-key`), pattern pass on every string leaf, header shapes, flag shape preserved, no false-negative regressions, differential test against `achat/monitoring/redact.py` | `developer` | `orchestration/transcripts.py` (detector functions only, after `T2`); `tests/test_orchestration_redaction.py` (new); `docs/tasks/transcript-reader-redaction.md` | `T2`, OD-8, C4's closed key and shape sets from `T1b-1` | `itso`, `tester`, `product_designer` |
| **T2c** | Sandbox env: default-deny allowlist handed to the single spawn seam, a per-run grant for the three display variables, the non-local-display refusal applied to the child, and a test proving a sentinel variable is absent without the grant and present with it | `developer` | `orchestration/sandbox.py`, `acp.py`, `backends.py`, `__main__.py` (the new flag, after `T1a`); `tests/test_orchestration_sandbox.py` (new); `docs/tasks/sandbox-env.md` | `T1a`, `T1b-2`'s §19 text, OD-17 | `itso`, `tester`, `product_designer` |
| **T3** | Renderer evidence: stored-not-captured fixture builder, reset/delta sentinel, planted violations, control bytes, four-producer equality, the skip-count composition, the corrected control-byte fixture, and the module docstring's stale `v1.12` | `tester` | `tests/support/` (builder), `tests/test_orchestration_transcripts.py`; `docs/tasks/transcript-evidence.md` | `T2` | `team_lead`, `itso`, and a **second `tester` session** (§4.9) |
| **T4** | Generator defects `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23` — sole golden writer, all five manifests, one regeneration, the fixture-header citations, and the new refusal copy | `developer` | `acpgen/sqlgen.py`, `acpgen/validate.py`, `tests/fixtures/golden/**`, the six `tests/fixtures/**/acp_model.yaml` header lines, `tests/test_acpgen_sql_validity.py` (new), `docs/tasks/sql-golden-defects.md` | OD-12 | `dba_dwh_specialist`, `tester`, `product_designer` |
| **T5** | L7 — `acpgen gui`, `/about`, and the skip-free replacement of the unlanded-handler test | `developer` | `acpgen/gui.py` (new), `tests/test_acpgen_gui.py` (new), `tests/test_static_scans.py`, `tests/test_acpgen_packaging.py` (the unlanded-handler test only, after `T1a`); `docs/tasks/L7.md` | `T1a`, OD-11 | `tester`, `itso`, `product_designer` |
| **T6** | `select --interactive` | `developer` | `acpgen/selection.py` (and its `spec/acpgen.spec` docstring line), `tests/test_acpgen_selection.py`; `docs/tasks/select-interactive.md` | `T1a` | `analyst`, `product_designer`, `tester` |
| **T7** | `--target all` closure | `developer` | `acpgen/generate.py` (and its docstring line) and the modules named in §4.10; `docs/tasks/generate-target-all.md` | `T4` | `analyst`, `product_designer`, `tester` |
| **T8** | `DB-16` ruling, enforcement and §15.6 contradiction record | `dba_dwh_specialist` (`architect` reviews) | `docs/tasks/hub-key-uniqueness.md`, `tests/test_acpgen_hub_uniqueness.py` (new) | `T4`, OD-6 | `architect`, `team_lead` |
| **T1b-2** | Code-dependent spec text and the component value: the redaction invariant stated where the renderer's reviewers read it (C4), the Part A console width rule with its three-step clip order (C5), the §19 per-run display grant, the `DB-20`/`DB-23` rule sentences, the false `tests/` sentence, the §12 unmet list, the §13 key→subject statuses, **the coupling rule and the `1.11.0` → `1.15.0` bump in one commit**, V5's disambiguating sentence (C11) | `documentalist` under `spec_specialist` text | `spec/acpgen_and_monitor.spec` §5.2 stderr shape, §9.7, §10.3, §12, §13, §15.6, §16.8, §16.9.4, §16.12, §19, §20.1 and the Part A header table; `orchestration/__init__.py:3`; `docs/tasks/spec-truthup-format.md` | `T1b-1`, `T2`, `T2b`, `T2c`, `T3`, `T8`, Q3 | `spec_specialist`, `product_designer`, `team_lead` |
| **T1b-3** | The agreement test: the Part A component cell, `orchestration/__init__.py:3` and §16.12's embedded literal agree; three planted violations; a self-scan forbidding the test's own literals | `tester` | `tests/test_orchestration_component_version.py` (new); `docs/tasks/component-version-agreement.md` | `T1b-2` | `spec_specialist`, `team_lead` |
| **T9** | Docs, changelog, release note, and the in-place correction of the two published notes (`23`→`30` tests, `948`/`956` retired, the redaction claim made true, re-cite `v1.15`), plus `docs/monitoring.md:27`'s `1.11.0` literal | `documentalist` | `docs/monitoring.md`, `docs/orchestration.md`, `docs/team-workflow.md`, `README.md`, `CHANGELOG.md`, `docs/tasks/transcript-human-readable.md`, `docs/tasks/agent-selection-drives-transcript.md`, `docs/tasks/acpgen-v2.3.0.md`, `docs/releases/v2.3.0.md` | `T1a`–`T1b-3` | `team_lead`, `product_designer`, `itso` |

**Waves:** **`T0` → `T1a` (2 commits) ∥ `T4` → `T1b-1` ∥ `T5` ∥ `T6` ∥ `T7` ∥ `T8` → `T2` → `T3` ∥ `T2b` ∥ `T2c` → `T1b-2` → `T1b-3` → `T9`.** `T2`/`T3` are one gate (§4.9). **Sequential (never simultaneous) ownership:** `tests/test_acpgen_packaging.py` — `T1a` → `T5`; `orchestration/transcripts.py` — `T2` → `T2b`; `orchestration/__main__.py` — `T1a` → `T2c`; the authority — `T1a` → `T1b-1` → `T1b-2`.

**Design impact register — corrected in both directions and completed.** `spec/monitoring.spec`'s §0 grants the Product Designer and the Architect priority over its own text; v5 records each verdict explicitly so the register can be checked.

| Task | Design impact | Deciding consequence |
| --- | --- | --- |
| `T0` | **no** | bookkeeping and a governance record only; the quarantine that would have removed shipped v1.13 behaviour is struck |
| `T1a` | **yes** | operator-facing messages name the spec path; `docs/README.md` gains human-facing authority and tombstone text |
| `T1b-1` | **yes** | it rewrites the precedence clause that governs design conflicts; `product_designer` is a reviewer |
| `T1b-2` | **yes** | the width rule, the four state sentences and the version shown by the About entry |
| `T2` | **yes** | the terminal experience itself |
| `T2b` | **yes (narrow)** | what a user sees masked, and the placeholder token must be one on all four surfaces: `***REDACTED***`, not `***` |
| `T2c` | **yes (availability)** | decides whether a sandboxed GUI client can render at all |
| `T3` | **no** | test-only artefacts; it is the designer's evidence dependency, not a surface |
| `T4` | **yes (narrow)** | `DB-20`/`DB-23` add refusal copy on `validate` and `generate` |
| `T5`, `T6`, `T7`, `T9` | **yes** | a new loopback GUI and its pages; an interactive prompt; the `generate` summary and `out/` tree; every page advertising a refusing command |
| `T8` | **no** | rule text, golden DDL and a note; no terminal copy, no interaction |
| `T1b-3` | **no** | a test only |

## 4. Acceptance checks

Each row is a runnable preview under `build/previews/<task>/` (git-ignored) against a **fixed commit**. No check reads `.acp-orchestrator/`; every fixture is synthetic; a spec citation is a heading plus a quoted sentence, never a line number. **A check that cannot fail is not a check**, and four of v4's could not (§4.11).

### 4.1 T0 — bookkeeping

`git cat-file -e 32a998d:spec/acpgen.spec` succeeds, that blob is **292 lines** with sha256 `789baa78…`, and `git show :spec/acpgen.spec` equals `HEAD:spec/acpgen.spec` (nothing staged) — this replaces v4's "292 before the preservation", which can never pass again. `grep -c 'spec_specialist' AGENTS.md` → one table row; the Part C ownership line names `developer` as accountable owner and `itso` as redaction reviewer. `docs/plans/acpgen2-plan.md` carries a withdrawal notice naming this plan. `docs/tasks/absorbed-commit-a116679.md` names the three SHAs with their file lists and records the two reviews as supplied, each pinned to `a116679`; it contains no test count that is not measured at that SHA. The writers are recorded as a **note, not a check** (a process fact is not reproducible).

### 4.2 T1a — authority switch and retirement

`grep -rl '^| *Version' spec/` → **exactly one path**, and it is the file `delivery.spec_release` resolves; with the authority renamed in a temp copy, `spec_release()` returns `None`; a planted-violation meta test copies `spec/` into a temp tree, adds a second `Version` row, and turns red. `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` → `v2.3.0` **and the resolved path is asserted too** (the value alone passes today from the stale twin). `git ls-files spec/` → three paths; `test -e spec/acpgen.spec` → exit 1. `orchestration/delivery.py`'s diff is confined to the `spec_release` docstring, its path operand and one new module constant; `SPEC_VERSION_RE` is byte-identical. **`tests/test_orchestration_delivery.py` cannot stay unedited**: `git diff --numstat <base> <tip> -- tests/test_orchestration_delivery.py` → exactly **1 insertion, 1 deletion** (the path constant at `:26`), and its assertion block is byte-identical at both ends. `tests/test_acpgen_packaging.py` keeps the `__version__` assertion reading file text, not `spec_release` (its AST scan at `:220-244` fails otherwise); its component-row cardinality assertion still sees exactly **2** rows. Suite green at the re-measured total, with the skip composition stated. Both commits land **unpushed in one window**: `delivery.py`'s literal path means commit 2 alone would make `spec_release()` return `None`.

### 4.3 The eleven gate conditions

| Condition | Source | Lands in | Check |
| --- | --- | --- | --- |
| **C1** one closed label set, one shape per label; `TOOL <name>` superseded; the malformed `[ERROR \|WARN ]` token reconciled with §16.10; absent fields print `-`; missing timestamp prints `--:--:--`; the `RAW` label defined and implementable | request (§5.2, §16.8, §16.10) | `T1b-1` | set equality by heading; zero `TOOL <name>`; one supersession sentence; the stderr shape uses Part B §5.2 item 4's fixed-width precedent (`ERROR`/`WARN `/`INFO `), replacing the bracketed token |
| **C2** one identifier per normative block: renderer `v1.12` → `v1.15`, `S1-20` extraction record, §13 rows for `v1.10`, `v1.11`, `v1.14`, `v1.15` **keyed by subject**, Status row naming both namespaces | defect, measured (1464 vs 157/399/938/1226/1227/1249) | `T1b-1` | per-block uniqueness, not per-section; row `v1.15` quotes the renderer block and row `v1.12` quotes §16.12; the row-key set equals the delivered-id set; the old→new record in the trail |
| **C3** requirement IDs, one RFC 2119 keyword and one acceptance criterion **inside the amended blocks**, and the document-wide absence recorded **out of scope** | `agents/spec_specialist.md` §1.2/§1.4/§1.5 | `T1b-1` | zero uppercase `MUST/SHALL` anywhere today, so the condition is amendment-scoped by decision; each amended block carries an ID, a keyword and a check; one out-of-scope sentence names the retrofit |
| **C4** "Redaction is unchanged" made true, or the code fixed | request §16.5/§16.8, refuted by measurement | `T1b-1` (the invariant and the closed key/shape sets) + `T2` (code) + `T1b-2` (the measured sentence) | the sentence, `views.transcript_text:90-94` **and** `monitor.py:436-439` agree; the planted-violation meta test reddens; the invariant is stated in the authority, not only in a task note |
| **C5** Part A console width rule | **operator addition** (OD-16 A), not request-sourced | `T1b-2` | one clause citing Part B §5.2 item 8; a **soft budget**: 80 columns for `transcript`, `--follow` and MCP, the GUI pane keeps `wrap="word"`; a preserved token alone over 80 is emitted whole on one line; three-step clip order |
| **C6** Part C's disposition, its §0 inversion, and its normative home | AGENTS.md Language + Q1 | `T1b-1` | the pointer is imperative and forbidden the words "removed", "legacy", "superseded", "informational"; `S1-20` records id, answers, commit, blob identity and the byte-identity evidence; `spec/monitoring.spec` is English with a header using **`Component version`**, never `Version`; its §0 says a proposal **SHALL NOT** override and amends through the approval gate; `spec:1553` repointed |
| **C7** the eight self-citations, the self-link and the dead link | request §15, Q2 | `T1b-1` | scan asserts **set membership**: which of the 8 occurrences change (6 to the survivor, 2 inside the rename record) and that `spec:959`'s `../tests/test_orchestration.py` link is gone; no count target |
| **C8** version self-declaration: §13 rows, the Status row, the false "no `tests/` tree is tracked" sentence (`100` tracked files), the §12 unmet list, Part B References | request §12/§13 | `T1b-1` (rows, sentence) + `T1b-2` (statuses) | §13 rows exist for the delivered ids; the §12 sentence matches `git ls-files tests`; the Mermaid diagram is **dropped** — no request sentence sources it |
| **C9** the verdict re-issued against the frozen blob that is approved | `agents/team_lead.md:21` | process | the re-run's verdict, files and hashes are stored per phase before the implement boundary; no renderer conformance is claimed before it |
| **C10** the `v1.14` governance amendment: requirement ID, RFC 2119 keyword, acceptance check, Status-row mention, and the statement that it is a governance amendment with no component capability | measured: `37e826e` added 19 normative lines with none of these | `T1b-1` | the block carries an ID, a keyword and a check; the Status row names `v1.14`; §13 either carries a governance row or the S1 record says why not |
| **C11** the component-version coupling rule written once, V5 given its disambiguating sentence, and the agreement requirement made normative | Q3 + the measured absence of any derivation | `T1b-2` | the rule sentence says the component is the **highest delivered capability amendment id** (id-ordered, not delivery-ordered; governance `v1.14` and structural `v1.16` excluded); V5 keeps "no test equates the component to the **release**" and adds "a test does assert it equals the Part A cell and §16.12"; `T1b-3` asserts it |

**Gate boundary, stated so it cannot drift:** compliance for the plan-review phase is *running* the gate and recording its verdict against a **commit plus sha256**; a FAIL whose conditions are carried as work does not invalidate the phase. The gate's **pass** is a condition of the implement boundary; `T1b-1`, `T1b-2` and `T1b-3` acceptance each require the conditions they own to be closed.

### 4.4 T1b-1 — content and identifiers

`spec/monitoring.spec` re-verified: 71 lines before, and after the translation the twelve `achat` verbs, the two-phase token rules, the `0600` sentence, the exit codes and the §7 refusal are each present verbatim in meaning, with the four security clauses shown clause by clause; the header uses `Component version` so `SPEC_VERSION_RE` still matches one row in `spec/`. In the authority: `grep -c 'Règle de priorité'` → 0; the pointer is imperative and contains none of the four forbidden words; `S1-20` exists with its five elements; `v1.12` occurs **once**, at §16.12, and the renderer's seven other occurrences say `v1.15`; §13 rows are keyed by subject; the amended blocks carry IDs, keywords and checks. The single-writer blast radius is declared: the **10 code docstrings** in `orchestration/` that cite `v1.12` are `T2`'s, and `T1b-1` must not touch them.

### 4.5 T1b-2 — code-dependent text and the component value

`grep -c '1\.11\.0'` on the authority → **0** live declarations and `grep -c '1\.15\.0'` → 8, with the S1-02 record superseding the old cell rather than being rewritten; `orchestration.__version__ == "1.15.0"`; `python -m orchestration --version` → `1.15.0`; `docs/monitoring.md:27`'s `(currently 1.11.0)` moves in `T9`, not here. The Part B cell still reads `2.3.0` **and differs** from the Part A cell. The coupling rule is one sentence; V5 carries its disambiguating sentence; the §12 unmet list distinguishes delivered from still-unmet. The width clause and the four state sentences are quoted from `T2`'s frozen table, not restated. `grep -c 'spec_release' docs/tasks/spec-truthup-format.md` → 0 (the note must not propose a comparison V5 forbids).

### 4.6 T1b-3 — the agreement test

`tests/test_orchestration_component_version.py` compares three derived strings: the Part A cell's first token (the `Component version` row that annotates `(Part A`, so the cardinality of 2 stays asserted), §16.12's literal located **by heading**, and `orchestration/__init__.py:3` via `ast.parse`. It never calls `delivery.spec_release`, never imports `RELEASE_TOKEN` (`tests/test_suite_size.py` forbids cross-test imports), and contains **no** `\d+\.\d+\.\d+` literal — a self-scan asserts that, because a hardcoded value would be green at the parent and green at the bump, i.e. a false green. It is written as `disagreements(spec_text, module_text) -> list[str]` with three planted-violation meta tests over `tempfile` copies: cell bumped alone, module left alone, §16.12 left alone. Expected state: green at `T1b-2`'s parent and at the bump commit, red under each mutation.

### 4.7 T2 / T2b / T2c — renderer, detector, sandbox

**`T2`:** fixtures are synthetic and built by `T3`'s stored-not-captured builder. `AGENT`/`THOUGHT` bodies come from `text` **or** the ACP `content` shape on **both** the `session/update` and `item/completed` paths, and a non-text content part renders a stated placeholder rather than an empty label. `TOOL [<status>] <kind|-> <title|->` reads the payload's **top-level** and nested fields; every absent field prints `-`; a missing timestamp prints `--:--:--`; no line is label-only, blank or trailing-spaced. **One record is one physical line** — `\n`, `\r`, `\t` collapsed and `chr(27)`/`chr(7)` stripped, asserted on a fixture that **contains** those bytes, with a planted-violation meta test. The stderr payload passes through the same clip. **One redaction invariant:** reset and delta share one code path and no surface prints a line whose fields `redact()` would change. Width is a `fit(line, width)` step with a canonical default of no width, `80` for `transcript`/`--follow`/MCP and the pane's column width for the GUI; clip order (1) whole-token elision of a trailing option-name list right to left, replaced by `+N more`, (2) ASCII `...` on trailing free text only, (3) whole-line emission when a preserved token alone exceeds 80; **never clipped**: timestamp, direction, method, `[<status>]`, kind, title, `id=`, `optionId`, `USAGE` field names, label words, header, empty-state sentences. Four states distinguishable: absent (stderr, exit 1), present-and-empty (exit 0), present-but-unparseable (exit 0 plus a stderr warning), non-JSON (explicit `RAW` label); none prints a filesystem path. `views.transcript_text`, `transcripts.render`, `render_text_line`, `views.follow_transcript`, `external.render_external_text` and the tail queue are byte-identical for one record set at equal width; `format_tail_line` is deleted; `external.render_external`'s fifth shape is either routed through the renderer or named in the note as an accepted residue; `--raw` stays byte-identical to the stored redacted JSONL. The format table is frozen in `docs/tasks/transcript-renderer.md` and signed by `product_designer` and `tester`. **Known limit:** Tk rendering, contrast, screen-reader traversal and browser-side rebinding stay `BLK-WEB-RENDER`.

**`T2b`:** each of the following has a planted fixture and a red-before-green control — the closed key set is a **superset** of the 19 names and every name is redacted at capture **and** at read time on all four surfaces; `redact()` applies the pattern pass to every string leaf so `client_secret=…` is masked; `Authorization: Bearer <jwt>` and `Proxy-Authorization: Digest …` are masked to end of line; the flag shape is preserved (`--password <value>` masked — the `achat` regression is not imported); `x-api-key: <value>` masks the value and not the separator; one "prose stays intact" negative per detector; a differential test imports both detectors and asserts the orchestration set is a superset on a shared corpus, with the two admissible residues named in the norm and carrying `BLK-` codes, never an undated note.

**`T2c`:** `sandbox run` spawns the fake ACP server with a sentinel variable set in the parent; the fixture records the child's environment; the sentinel is **absent**, `PATH` present, and the three display variables absent unless the per-run grant is given — and then present. The spec-compliant path is the amended §19 paragraph from `T1b-2`; `env_keys` is not accepted as evidence (it reports the list, it does not hand it to the spawn). A non-local `DISPLAY` is refused in both paths, matching §16.5's existing refusal.

### 4.8 T3 — renderer evidence

A `tests/support/` builder writes fixtures **stored, not captured**, and its docstring says why. The sentinel lives in a rendered field of an unknown-kind payload, never on a top-level envelope key; one assertion per path × mode over the tail queue, the CLI and the MCP text; a planted-violation meta test proves the suite reddens when the reset path stops redacting; a meta test shows the old flat-`text` fixture rendering an empty `AGENT`; the control-byte fixture **contains** ESC and BEL and asserts no remnant `[31m`; one equality test covers the four producers at equal width; the skip count is stated with its composition. `T3` touches no file owned by another task, and it asserts the count rather than editing `tests/test_acpgen_packaging.py`, which `T5` owns.

### 4.9 The T2/T3 gate is one SHA and two independent reviews

`T2` and `T3` merge into **one** synchronized commit after fetching and merging the default branch. `T3`'s evidence is executed **twice**: at `T2`'s parent (five assertions measured red today — control bytes, `TOOL` kind/title, `USAGE` field parsing, stderr clip, reset redaction) and at the synchronized SHA (green). The `tester` authors `T3`, so the evidence is **reviewed by a second `tester` session** with the `itso`, or the `tester` records a recusal and the `itso` owns the evidence review — `AGENTS.md` allows the same role in a separate session, not the authoring session. A later commit voids both approvals.

### 4.10 T4 / T5 / T6 / T7 / T8

**`T4`:** no `.` followed by `(`, no `[`/`]` and no bare `None|True|False` in any generated `.sql`, asserted by a **token-shape** scanner; hub and link `first_seen` group by the hash key alone with the business key projected through `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)` and both failure branches stated; `DB-19`'s `ROW_NUMBER`/`LAG` chain with `MSAT_ORDER_PRODUCT_LINE.sql` byte-identical afterwards; `DB-20`/`DB-23` refused with a coded error naming the object from the model path, so `validate` and `generate` fail identically **and the refusal text is reviewed by the product designer**; all five `manifest.json` files regenerated once by a regenerator with `--plan`/`--write` and a round-trip test; acceptance is a recompute-on-disk check over all entries.

**`T5`:** `acpgen gui --port 8734` with four `curl` probes and the two startup lines in `build/previews/l7/`; V7 literal `127.0.0.1`; `--port` out of range → `UsageError`, exit 2, one `Error: ` line; `allow_reuse_address = False`; gate order **Host → method → token → path**; `GET|HEAD /` and `/about` → 200 with the five V11 headers and no `Server`/`X-Powered-By`; other paths 404; other methods 405 with `Allow: GET, HEAD`; `/about` carries name, imported `__version__` and the constructor line from one declared source; **V12's ten properties verbatim** plus the in-process accessibility assertions; `shutdown()` leaves `fileno() == -1`, no live thread, a refused connect; `acpgen/gui.py` the single socket-importing module, importing no heavy Part B module; no `webbrowser.open`; `acpgen/cli.py` needs no edit; the unlanded-handler assertion made skip-free through a synthetic command whose handler module does not exist.

**`T6`:** on a TTY a prompt stating its own keys, the four columns `name`, `columns`, `rows`, `status` with the three status words, multi-select persisted to `tables[].selected`, resumable through `answers=`. Without a TTY: one `Error: ` line naming cause and remedy, exit 1, **zero bytes read**. Empty match prints `No object matches <pattern>. Type to change the filter, or q to quit.` and exits 0. No new CLI option. `NT-TTY-SELECT` is never claimed.

**`T7`:** one `generate` produces `out/ddl`, `out/load` **and** `out/odt`; `manifest.json` names the three phases; the summary count equals `len(tree)`, asserted not pinned; `deploy --dry-run` reports `N > 0` ODT steps while an explicit `--target ddl` tree keeps `No ODT artifact to deploy.`; the 16 `--target all` call sites in 8 modules are reviewed and the five named in v4 §4.10 are rewritten, not renumbered.

**`T8`:** `docs/tasks/hub-key-uniqueness.md` records decision, measured premise, golden consequences and reopen condition, citing `ddl/10_hubs.sql:16` and `load/HUB_CUSTOMER.sql:38-41`; the test asserts the golden DDL key list, the HK-only guard, the §10.3 rule located by heading, and the note's four fields; the note never asserts an enforced uniqueness the code lacks, and records the contradiction with §15.6 that `T1b-2` amends.

### 4.11 The four checks that could not fail, and their replacements

| v4 check | Why it could not fail | Replacement |
| --- | --- | --- |
| §4.1 "292 before the preservation, 2489 after" | the index already holds 2489 and the 292-line blob is committed | `git cat-file -e 32a998d:spec/acpgen.spec`, blob sha256 and line count, and "nothing staged" |
| §4.2 "`test_orchestration_delivery.py:361-366` stays green unedited" | `:26` points at the retired file, so it raises rather than fails | diff arithmetic on that one file: 1 insertion, 1 deletion, assertion block byte-identical |
| §4.2 `grep -rl '^| *Version' spec/` | a legitimate `Component version`-style header in `spec/monitoring.spec` would redden a correct act | per-file match count, the match must sit in the resolved authority, and non-authority headers use a label the pattern cannot match |
| §4.4 control-byte assertion | the fixture is `"x" * 500` — no control byte to strip | a fixture carrying ESC and BEL, `assertNotIn` on both, no `[31m` remnant, plus a planted-violation meta test |

## 5. Decisions

### 5.1 Closed

Precedence applied: architect → ITSO → product designer → most recent spec; data rules are the `dba_dwh_specialist`'s with the architect.

| Id | Decision | Consequences applied in this revision |
| --- | --- | --- |
| **Q1 = A** (operator) | Part C leaves the authority; `spec/monitoring.spec` is its normative home; its section 0 inversion is rewritten there | `T1b-1` writes an imperative English pointer (four bullets, four forbidden words), the `S1-20` record (id `v1.16`, answers, commit, blob identity, byte-identity evidence), repoints `spec:1553`, and translates the file to English with a header, a changelog and a rewritten section 0. The removal is **lossless**: the removed body is byte-identical to `spec/monitoring.spec` (69 lines, sha256 `7cd2307b…`). The pointer must not restate precedence; precedence is stated once, in the file that owns it. |
| **Q2 = A** (operator) | `spec/acpgen.spec` is deleted in `T1a` commit 2 | Two commits, one unpushed window, commit 1 first — `delivery.spec_release` reads the literal path, so retiring the file first returns `None`. **Three** path constants change, not two (`tests/test_orchestration_delivery.py:26` was missed by v4). Recovery is pinned to a **blob** (`0a51818c…`, 2489 lines) as well as to `97924a0`. Tombstone in `docs/README.md`, `CHANGELOG.md` and the task note. |
| **Q3 = A** (operator) | The component bump happens at the release boundary in `T1b-2`, conditional on `T3` green and the seven ITSO conditions closed, with the missing agreement test added | Timing and conditionality stand. **The numeral `1.12.0` of the question's premise does not**: section 16.12 owns `v1.12` and section 12 declares section 16.12's obligations **unmet**, so `1.12.0` would claim an undelivered increment; the renderer is `v1.15` and `v1.13` also shipped. The component moves to **`1.15.0`** under the coupling rule `T1b-2` writes (highest delivered **capability** id, id-ordered), and the agreement test is `T1b-3`, not a `T1b-2` sub-item. Recorded as a derivation the answer presupposed, not as an amendment of it — the operator approves the derived numeral by approving this revision. |
| **OD-15** | `spec/acpgen_and_monitor.spec` is the request; withdraw `docs/plans/acpgen2-plan.md` | Withdrawal by notice; `T0` carries it |
| **OD-1** | **B** — repoint the readers, amend the frozen-seam clause | `T1a` re-scoped; the clause freezes the **mechanism** (pattern, first match wins, `None` on a missing file, refusal when no row matches) while the path becomes one named constant; `SPEC_VERSION_RE` unchanged |
| **OD-5** | preserve then `git restore --staged` | **Already executed** by `69902f5`; the preserve has a real object (`32a998d`), the withdraw needs none. `T0` records it |
| **OD-8** | all seven ITSO conditions, no exception | The seven are enumerated as `IT-1`…`IT-7` in `T9`'s closure table — one readable line, one redaction invariant, control bytes, stderr clip, one physical line, width fit, free-text detector. **No dated risk entry anywhere**: each accepted item becomes a closure row with owner, evidence and **reopen trigger** |
| **OD-16** | **A** — 80 columns for `transcript`/`--follow`/MCP, the GUI pane wraps | `T1b-2` writes it as new Part A norm text citing Part B section 5.2 item 8; soft budget, preserved-token floor, three-step clip order |
| **OD-10** | register `spec_specialist`; name a Part C owner | `T0` adds the row and the ownership line |
| **OD-17** | **per-run grant**, not a static allowlist entry | Resolved against `team_lead`'s "keep static now" recommendation by precedence rule 2 (an ITSO position is never overridden). `T2c` implements default-deny plus the grant; `T1b-2` amends section 19; `__main__.py`'s flag is sequenced after `T1a` |
| **OD-9 residual** | dependency triage | Rule-determined by `agents/itso.md` section 1 (an unconsulted source is not a clean source). The consultation (OSV/NVD/GHSA/KEV with source, feed and timestamp) plus a hash-pinned complete lock is **carried work**, authorised by this approval, executed before the implement boundary; no dated entry is created meanwhile. `requirements.lock` currently pins the project 31 commits behind and carries no `oracledb` |
| **OD-11** | L7's control set V7–V15 as a set | Determined by section 20.2; folded into approval, not asked |
| **OD-14** | record the Part A section 12 suite, do not build it | Determined by the spec's own `NT-PARTA-SUITE` clause; `T1b-2` corrects the false `tests/` sentence (`100` tracked files) |

**Rulings taken in this phase (recorded, not asked):**

- **The three commits are absorbed, not reverted** (section 1.3), with retroactive `tester` and `itso` reviews pinned to `a116679`; the retro verdict reads "absorbed as baseline, **not as conformance**".
- **`T0`'s quarantine and index scope are struck.** Nothing is parked, staged or untracked; a quarantine would delete tracked files and 38 tests for no gain.
- **`DB-3`, `DB-19`, `DB-16`, `--target all`, `DB-20`/`DB-23` are defects and rules, not choices**; "ratify the collapse" is refused rather than offered.
- **C3 is amendment-scoped.** A document-wide RFC 2119 retrofit is priced (2667 lines, 117 headings, 282 bullets, 146 table rows, no test that can prove completeness) and recorded out of scope; the operator approves the scoped repair by approving this revision.
- **C8's Mermaid diagram is dropped.** No sentence of the request sources it; a documentation nicety that fails traceability is not a gate condition.
- **The ownership model is by token class**: `T1a` owns the front matter (no `v1.1x` token, no component literal); `T1b-1` owns content and the identifier **assignment**; `T1b-2` owns the code-dependent text and the component **value**; `T1b-3` owns the test. Three tasks write one file in sequence, never concurrently.
- **The citation sweep stays split by population**: 5 seam sites and 12 unowned docstrings to `T1a`; 10 code docstrings citing `v1.12` to `T2`; 19 live doc lines and `docs/monitoring.md:27` to `T9`; 8 self-citations to `T1b-1`; 6 fixture headers to `T4`; the 44 `CHANGELOG.md` occurrences to nobody.
- **The 44 historical changelog citation lines are frozen**, enforced as set membership (they must be byte-identical), not as "zero occurrences"; new citations are permitted only in the `[Unreleased]` entries `T9` writes.
- **The two published notes are corrected in place**, not bannered and not parked: their `23`-test, `948`-test, `956`-test and "redaction at read time" claims are replaced with measured values, and neither may be cited as v2.3.0 evidence for anything not re-measured at a pinned SHA.
- **No role owns nothing**: the four files v4 left unowned (`docs/team-workflow.md`, `conn.yaml.example`, the 13 `acpgen/*.py` docstrings, the `acpgen2` note) now have owners.

### 5.2 Open — the two acts the operator must take

Neither is a design choice; both are authorisations this plan cannot grant itself.

| # | Act | Why it cannot be assumed | Recommendation |
| --- | --- | --- | --- |
| **O-1** | **Ratify the absorbed commits** — `a116679` (published implementation plus a 75-line amendment of the release authority), `61a24be` (a rule change) and `37e826e` (a 19-line normative amendment) — with the two retroactive reviews and the disposition record. | They were produced by processes the console started, are **published** on `task/acpgen-v2.3.0`, and were authorised by no approved plan; plan v4 section 10 excluded that work explicitly. Absorbing them is a governance act on the operator's own branch. | **Ratify.** The alternative is a new revert commit deleting 94 lines of normative text that Q1, Q3, OD-8 and OD-16 now rely on and re-parking 480 lines of code and tests, against `AGENTS.md`'s "never silently delete" rules and its force-push bar. |
| **O-2** | **Decide the live spec writers.** Two commits landed on this branch during this review, one of them normative spec text; `agents/team_lead.md:21` makes a phase that started before a spec change invalid until the gate re-runs. | Only the operator can stop a process the console started, and the plan cannot promise a stable blob while a writer edits the authority. | **Freeze `spec/` for the `T1a`/`T1b-1` window** (or accept that each write re-pins the blob and re-runs the gate, which is already `C9`). |

## 6. Blocked items and what is not claimed

| Code | Item | Proposed |
| --- | --- | --- |
| `BLK-ORACLE-05` | DDL on an empty schema | owner becomes the **operator** in an approved schema; the `dba_dwh_specialist` reviews attached evidence |
| `BLK-ORACLE-06` | Initial load and micro-batch | as above; depends on `BLK-ODT-07` once `DB-1` is fixed |
| `BLK-ODT-07` | Real ODT object creation | keep; no real `deploy` before `DB-1` is fixed |
| `BLK-WEB-RENDER` | Rendering, contrast, zoom, 200 % text, 320 px reflow, screen-reader traversal, browser-side rebinding | keep, owner `product_designer`, reopen condition only, **no date**; the structural proxies are asserted in-process instead |
| `BLK-TTY-INTERACTIVE` | `select --interactive` on a real terminal | `T6` closes the code path; the pty proof stays `NT-TTY-SELECT` |
| `BLK-NLS-HASH` | hash-key stability under a non-default NLS | re-register in Part A section 15 alongside the other blocks |
| `NT-PARTA-SUITE`, `NT-PARTA-PRESENT`, `NT-PARTA-GUARD` | the Part A suite, its presence and guard claims | recorded, not built (OD-14); the last two gain owners and reopen conditions in `T9`, having had none |

`T9`'s `## Blocked items` table carries **all ten** codes; `## Condition closure` carries **18 rows** — C1–C11 and IT-1…IT-7 — each with source, requirement, owner task, evidence (artifact, command, pinned SHA) and `closed`/`open`, and no dates.

**Never claimed** in this plan or any note it produces: that the SQL goldens prove sections 15.6/15.7; that generated link SQL executes today; that hub business keys are unique today; that a PIT may be modelled over any multi-active satellite; that Part A section 12 or 16.12 is satisfied; that the renderer is human-readable, redacted or approved — it is measurably not (section 1.5); that `a116679` closes any ITSO condition; that the spec gate passed; that any test count other than a measured one exists — not 925, not 955, not 956; that `.acp-orchestrator/`-derived figures are reproducible; that the worktree is reproducible while a writer is live; that `requirements.lock` is complete or its pins clean; that the S1 block is authorised — it cites an unapproved plan revision and the refused option.

## 7. How the Project Lead reconciled the consultations

- **Authority (OD-1 B, Q2 A):** the real cost is one code seam, **three** path constants, two operator messages, 17 docstrings and a doc sweep — not the "44 changelog lines" v3 priced. The twins have diverged to 169 insertions / 10 deletions, unidirectionally; deletion remains the only option that makes "one authority" true by construction.
- **Part C (Q1 A):** lossless, measured byte-identical, so the pointer is a delegation and not a loss. The language question was **not** a free choice: `AGENTS.md` has no exception clause and the ITSO admits no undated divergence, so promotion to normative status entails translation — the cost is recorded as a scope item rather than hidden.
- **Ordering:** `T1a` first and in two commits so the branch is never half-switched; `T1b-1` before `T2` so the code is written against a closed format rather than against prose; `T1b-2` after `T2`/`T2b`/`T2c`/`T3`/`T8` so no unmeasured sentence and no unruled data rule reaches the authority; `T1b-3` after the value exists.
- **Spec gate:** the FAIL is accepted in full. Two conditions closed in principle (the capture-shape reader and the `TOOL` label exist), four worsened by the absorbed commits (C2, C4, C8, and the new C10/C11). The phase is compliant because the gate **ran**; its **pass** is an implement-boundary condition.
- **Security:** the ITSO withheld the whole set and refused every dated exception; it also refused parity-with-19-names as a target, because the two detectors have **disjoint holes** — the target is a closed union written in the authority, with two residues carrying `BLK-` codes. Its OD-17 position overrode the Lead's static-allowlist preference by precedence rule 2.
- **Design:** the register was wrong in both directions and is now correct in four (`T0` no, `T4` yes, `T2b` yes, `T2c` yes) and explicit in three more. The 80-column rule is a soft budget with a preserved-token floor, and `T2b`'s placeholder is one token on every surface.
- **Documentation:** ownership moved from sections to token classes, because `v1.12` and `1.11.0` each straddle three writers; history is frozen and enforced by set membership; the release note gains two sections with no precedent, so they are added after the three-heading shape the series uses.
- **Disagreements recorded rather than smoothed:** the architect held that Q3's `1.12.0` is incoherent and the tester that the agreement test cannot be red-before-green in the honest history (both resolved into `1.15.0` and a `disagreements()` design with mutations); the documentalist put the identifier class in `T1b-2` while the analyst put the coupling rule in `T1b-1` (resolved: one landing, `T1b-2`, because the sentence states the value); the team_lead recommended keeping the static allowlist while the ITSO refused it (resolved by precedence rule 2); the tester refuted v4's "44 doc lines", "956 tests" and "955 suite" figures, and measured the renumbering at 43 occurrences in 12 files where the plan had priced 8 in one.
- **Counting discipline:** where two roles measured different populations (169/10 vs 198 diff lines; 8 vs 11 `1.11.0` sites), the plan uses the union rule — **a scan asserts set membership, never a count**.

## 8. Role register

| Role | Contribution | Material findings |
| --- | --- | --- |
| `team_lead` | Governance ruling on the absorbed commits; T0 re-scoped to bookkeeping; identifier and component consequences; the phase-invalidity finding; the separation of rulings from operator acts | `TL-1`…`TL-17` |
| `spec_specialist` | **Gate re-run on the new blob: FAIL, C1–C11.** Identifier inventory and the free-id arithmetic, the stderr shape reconciliation, C3's re-scoping, the Part C landing plan, the `monitoring.spec` standards gap | `SPEC-B1`…`SPEC-B11`, `SPEC-N1`…`SPEC-N6` |
| `architect` | The Q1 seam (frozen-seam clause untouched, first-match untouched), the agreement test's three sources and its traps, the Q2 divergence measurement, the invariant audit of the absorbed commit | `ARCH-1`…`ARCH-11` |
| `itso` | **Withholds the whole set: FAIL.** The retro review of `a116679` (five of seven conditions unmet), the free-text detector's disjoint holes, the imperative-pointer and translation requirements, OD-17 resolved to a per-run grant, dependency approval withheld until its section 1 consultation | `ITSO-1`…`ITSO-10` |
| `tester` | Baseline re-measured 963/12/0 three times and the 925/955/956 retirement; the `T1b-3` design including its mutation set; the four unfailable checks and their replacements; the gate-independence gap | `TESTER-W2-01`…`TESTER-W2-17` |
| `product_designer` | **Register corrected in both directions and completed**; the landed renderer judged against nine conditions; the placeholder token; the precedence clause's defects | `PD-B1`…`PD-B4`, `PD-R1`…`PD-R8` |
| `analyst` | Requirement trace: byte-identity proof, the scope-declaration gap and the four internal inconsistencies, translation and C3 priced and classified, which conditions the request sources, the derived numeral | `AN-W2-1`…`AN-W2-15` |
| `documentalist` | Ownership by token class, the three carriers of the supersession record with draft text, the notes' corrective disposition, the release note's 18 rows and 10 blocked rows, the changelog re-identification | `DOC-B1`…`DOC-B11`, `DOC-N1`…`DOC-N7` |
| `dba_dwh_specialist` | **Reused from the `plan` phase**, not re-consulted: rule-by-rule DV conformance and the `DB-16` ruling stand; no data impact for Parts A and C, Part B's SQL is not loadable today | `DBA-R1`…`DBA-R11` |
| `developer` | **Reused from the `plan` phase**, not re-consulted: file-level fix shapes for the renderer, `gui.py`, the port check and the data defects | `DEV-1`…`DEV-14` |

No role was unavailable. Two roles were reused rather than re-consulted, which the planning rules allow; the subjects they cover did not change under the three answers except where section 1.3 records it.

## 9. Gaps and governance notes

- **The branch is not stable and no verdict is claimed against the worktree.** Three commits landed during the three reviews and the authority grew 2587 → 2648 → 2667. Every check pins a commit; `T1a` re-pins the blob before its first commit; `C9` re-runs the gate on the approved blob.
- **The spec gate has never passed.** It ran twice and returned FAIL twice. Eleven conditions are carried as work; two of them (C10, C11) exist only because of commits that landed after the previous review.
- **The authority authorises itself from an unapproved plan** (the S1 block names "plan revision v3, section 7" and four items cite the refused OD-1 option A), and the absorbed commits added normative text authorised by nothing. `T1b-1` re-authorises every item from this revision's answers and from the recorded commit trail.
- **Unreviewed, published implementation is on the branch.** It is green (963/12/0) and it does not close a single ITSO condition. It stays, and it is reviewed retroactively — `O-1` is the operator's ratification of that.
- **The `spec_specialist` row still does not exist in `AGENTS.md`** although `team_lead.md:21` makes its pass mandatory at every phase boundary; until `T0` writes it, the gate is unenforceable by construction.
- **Two pre-existing rule breaches are recorded and not fixed**: `spec/achat-web-cli.spec` is French, and `requirements.lock` is 31 commits behind with no `oracledb`. Both stay out of scope, named so nobody reads silence as compliance.
- **Nested delegation is unavailable** in this client; the Lead's assignments were dispatched from the primary thread. A client limitation, not a role gap.
- **Hygiene before any commit:** path-scoped commits only; nothing is staged today; `T0` records rather than mutates.
- **Counting discipline:** every number in a task note carries `measured` (command, interpreter, commit, spec blob, `git status --porcelain`) or `claimed by <role>` or `blocked (<code>)`. No `BLK-*`/`NT-*` code is joined with "passed"; skip counts state their composition; a spec citation is a heading plus a quoted sentence.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `T0`, `T1a` (two commits), `T1b-1`, `T2`, `T2b`, `T2c`, `T3`, `T4`, `T5`, `T6`, `T7`, `T8`, `T1b-2`, `T1b-3`, `T9` as scoped above; the three scope additions of section 2 (the English translation of `spec/monitoring.spec`, the per-run display grant with its section 19 amendment, the Part A width norm); the amendment-scoped interpretation of C3 with the document-wide retrofit recorded out of scope; the retroactive reviews of `a116679`; the dependency-advisory consultation of OD-9; the dropped Mermaid condition; read-only review continues; previews are shared as they land.
- **Not authorised:** default-branch integration, the `v2.3.0` branch or tag, any security exception, any spec write outside `T1a`/`T1b-1`/`T1b-2`, the Part A section 12 suite, any work under the `acpgen2` plan, any revert, rebase or force-push of a published commit, any signal to a process the console did not start, and any translation of `spec/achat-web-cli.spec`.
- **Approval is requested on the plan, not on the two acts of section 5.2:** `O-1` and `O-2` are asked separately because they are authorisations over published state and live processes, not design choices.
