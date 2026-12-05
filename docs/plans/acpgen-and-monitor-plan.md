# Proposed plan — `spec/acpgen_and_monitor.spec` (Parts A, B, C)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v4 — plan-review return, awaiting the operator's approval and answers to §5.2.** It records the answers already given to six open decisions, the rulings they force, and three decisions that are still the operator's. Nothing here is authorised or started. Revision v4 supersedes v3 (commit `97924a0`); the changes are listed in §0. |
| Request | `spec/acpgen_and_monitor.spec` (the spec is the request and defines its scope), confirmed as the release authority by the operator's OD-1 B answer. Worktree content **2648 lines, sha256 `426bd2cf…`** at the close of this review; `HEAD` carries 2587 lines, sha256 `5533e4d6…`. The file moved twice during the review (§1.4), so this figure is a timestamp, not a baseline. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `HEAD` `97924a0`, dirty, shared with two live orchestration processes and **one live writer that changed two tracked files during the review** (§1.4). |
| Prepared by | Primary thread, dispatching the Project Lead's assignments. Nested delegation is unavailable in this client, so every consultation ran from the primary thread as a generic child given its role ID, worktree, branch and exact `agents/<id>.md` path, instructed to read `AGENTS.md` and that profile first. |
| Consultations | **Three waves in this phase, eight roles consulted, all read-only:** wave 1 `team_lead`, `architect`, `spec_specialist` in parallel; wave 2 `itso`, `tester`, `product_designer` in parallel, focused by wave 1; wave 3 `team_lead` (reconciliation), `documentalist`, `analyst` in parallel, focused by waves 1–2. `dba_dwh_specialist` and `developer` are **reused from the `plan` phase**, not re-derived. **No role was unavailable; the `product_designer` is the only role whose recorded impact set was wrong, and it is corrected in §3/§8.** |
| Required-role gap | **Closed.** `agents/team_lead.md:21` requires a `spec_specialist` pass at every boundary where `spec/` changed, and `spec/` changed. The gate ran in this phase: verdict **FAIL with conditions C1–C9** (§4.3, §8), all carried as work by `T1b-1`/`T1b-2`. Its absence from the `AGENTS.md` role table is a separate process gap, answered by OD-10 and carried by `T0`. |
| Competing request | `docs/plans/acpgen2-plan.md` is withdrawn by the operator's OD-15 answer. It stays in the tree as history with a supersession notice (`T0`); it is not deleted. |

## 0. Revision history

- **v4 (this document)** — plan-review return under the six operator answers. Replaces v3's baseline with one measured in this phase; re-scopes `T1a` from "move the content" (option A, which the operator refused) to "repoint the three readers and amend the frozen-seam clause" (option B); deletes v3's "0 code lines, 0 test edits" and "the seam is frozen, no change" claims, both of which option B falsifies; splits `T1b` into `T1b-1` and `T1b-2`; adds `T2b` (free-text redaction detector) and `T2c` (sandbox env allowlist), both unowned in v3; moves the retirement of `spec/acpgen.spec` into `T1a`; applies the ITSO's no-dated-risk rule everywhere; corrects the product designer's impact set in both directions; records the spec gate verdict as FAIL with nine conditions rather than six; and converts every spec citation from a line number to a heading plus quoted sentence.
- **v3** (`97924a0`) — review return with six open decisions, written for OD-1 **A**. Its line citations had already drifted by the time it was committed (§1.6). Kept as history; do not cite its numbers.
- **v2** (`9fb37dd`) — first reconciliation after five consultations. Superseded.
- **v1** (uncommitted) — measured against a 2617-line spec that is in no ref. Superseded, not citable.
- **Superseded finding ids, recorded not dropped:** `DB-17` (golden regeneration procedure) is `T4`'s regenerator with its `--plan`/`--write` split; `DB-21` (no SQL-shape scanner) is `T4`'s `tests/test_acpgen_sql_validity.py`. `DB-20` (attribute-less standard satellite) and `DB-23` (PIT over a multi-active satellite) keep their substance and gain the normative sentences they lack (§4.7).

## 1. Baseline, measured in this phase

### 1.1 The suite

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
→ Ran 963 tests in 36.2 s — OK (skipped=12), exit 0
```

Measured by the `tester` at `97924a0` and corroborated statically by the `team_lead` (963 methods = 925 tracked + 30 + 8; 11 skip decorators plus one in-body `skipTest` at `tests/test_static_scans.py:157`). Interpreter `.venv` CPython 3.14.7 (win64); the WSL interpreter has no `ruamel.yaml`, no `tkinter`, no `pytest`, and cannot run the suite.

**Three counts exist, and each is only valid with its context:** **925** (clean checkout of any commit excluding both untracked modules), **955** (this worktree after `T0` quarantines the 8-test module), **963** (this worktree today). v3's "956 tests / 100.520 s" is not a count of anything that exists and must not be cited.

The 12 skips: **6** POSIX-pty (`test_achat_confirm` ×5, `test_achat_token_surface` ×1), **5** POSIX-permission probes (`test_achat_state` ×4, `test_achat_exitcodes` ×1), **1** static scan (`test_static_scans.GuiDenylistTests.test_gui_module_denylist`, which skips because `acpgen/gui.py` is absent). `tests/test_acpgen_packaging.py:380-397` **passes today** and starts skipping once L7 lands, so `T5` must make it skip-free rather than trade a behaviour's only test for a skip.

### 1.2 What is already implemented

| Part | State | Evidence |
| --- | --- | --- |
| A (control plane) | 15 modules, component `1.11.0`; L1–L5 and v1.6–v1.11 shipped; the About entry of Part A §16.12 exists | `python -m orchestration --version` → `python.exe -m orchestration 1.11.0` |
| B (generator) | **23 modules** today (`24` once `gui.py` lands), component `2.3.0`; L1–L6 shipped; `gui` declared and refusing | `acpgen --version` → `acpgen 2.3.0`; `acpgen gui --port 8734` → `Error: gui is not implemented in this build`, exit 1 |
| C (achat monitoring) | 11 verbs, 10 `achat/monitoring/` modules, 12 `test_achat_*` modules; **no role owns it** | `achat/cli.py:26-37` |

Two documentation pages advertise `acpgen gui` (`docs/README.md:15`, `docs/monitoring.md:99`) and `README.md:98-100` advertises `select --interactive`; both commands refuse.

### 1.3 Two authority files, one index blob

| File | Lines | sha256 | State |
| --- | --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | 2648 | `426bd2cf…` | worktree, unstaged, `+68/−7` against its tracked base; **the authority under OD-1 B** |
| `spec/acpgen_and_monitor.spec` @ `97924a0` | 2587 | `5533e4d6…` | tracked base |
| `spec/acpgen.spec` | 2489 | `328bd134…` | worktree **equals `HEAD`**; a live second `\| Version \| v2.3.0 \|` row |
| `spec/acpgen.spec` in the index | 292 | `789baa78…` | staging-only "acpgen2 `v1.0.0`" text, **reachable from every ref zero times** |

The two tracked files are **near-identical twins**: `diff` of `HEAD:spec/acpgen.spec` against `HEAD:spec/acpgen_and_monitor.spec` is 106 changed lines (the v1.10 amendment block, the normative `ENV_ALLOWLIST` paragraph, and a French Part C). The `## v2.3.0 amendments (S1)` block, 19 items, is **byte-identical in both** (an 85-line compare). So today the tree carries **two live release-version declarations plus a third in the index** — precisely the duplicate-identifier defect a spec may not contain, which is why `T1a` must remove the second declaration rather than leave it.

The S1 block also **authorises itself from an unapproved plan**: its preamble names "plan revision v3, section 7", and four items cite "(OD-1 a)" — the option the operator refused. That is a governance defect, recorded in §9 and corrected by `T1b-1`.

### 1.4 The tree moved during this review

| Object | First read | Close of review | Consequence |
| --- | --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | 2625 lines (v3's figure) → 2642 | **2648, `426bd2cf…`, mtime 17:27:35** | no check may pin a line number or a worktree hash |
| `orchestration/transcripts.py` | `+97` against `HEAD` | **`+138`, mtime 17:27:27** | an unapproved implementer is still extending the parked renderer work |
| `CHANGELOG.md` | `+21` | `+25` | the same writer added its changelog entries |

No consulted role reported a write; all were instructed read-only and the `team_lead` reconciliations assert "no file was modified". The writes are attributed to a live writer inside the console's own process tree (`vibe-background`, pid 1379033, under the ACP child of console pid 1177594), not to a consultation. **Two consequences bind every check below:** no acceptance check may read `.acp-orchestrator/` (a moving source), and no verdict may be claimed against a worktree hash — a check pins a **commit**, and reads the spec through `git show <sha>:spec/…`.

### 1.5 Renderer defects

These come from `.acp-orchestrator/transcripts/`, which is being written while it is read. They are true of one instant, **not reproducible**, and no acceptance check in §4 uses them; every fixture is synthetic. They are recorded because they establish the order of magnitude.

| Defect | Measurement |
| --- | --- |
| `AGENT` / `THOUGHT` bodies empty | 1,699 / 1,699 and 23,126 / 23,126 rendered lines; the capture writes `content.text`, the reader took `update["text"]` |
| `TOOL` degraded | 4,131 / 4,131 lines render `TOOL [in_progress]`; `title`/`kind`/`status` sit at the payload top level |
| stderr unbounded | the longest rendered line is 1,420 columns from a `dir == "stderr"` record; the stderr branch is the only one that skips `clip()` (`orchestration/transcripts.py:387`) |
| width | 20.9 % of 43,977 rendered lines exceed 80 columns; every `USAGE` and `PERMISSION` line does |
| line forging | an stderr payload containing `\n` or `\r` renders as several physical lines, indistinguishable from real records |
| read-path redaction | `orchestration/monitor.py:436-439` re-redacts the `--raw` lines but passes `render(recent)` unredacted records to `_tail_reset`; `read_lines_from` re-redacts (`transcripts.py:218`), `read_transcript` does not (`:142-162`). Exposure is the GUI reset frame only |
| control bytes | `chr(27)`/`chr(7)` reach the terminal, and the existing test's fixture cannot contain them |
| free-text detector | `redact()` masks 8 key names, `redact_text()` only a dash-prefixed `--flag value`; `Authorization: Bearer …`, `client_secret`, `private_key` survive; **no test calls either function** |

### 1.6 Claims refuted in this phase

- **"The merged spec contains zero '80 column' sentences."** Three exist — Part B §5.2 item 8, the §9.7 block and S1-10 (`spec:1806`, `:2045`, `:2513` at `426bd2cf`). The narrower true claim, and the one this plan uses: **Part A has no width rule**, so OD-16 A extends an existing norm rather than inventing one, and `T1b-2` must cite Part B §5.2 item 8 as its precedent.
- **"Three loaders."** True for the code and its two test constants; the citation population is far wider (§4.4).
- **"44 changelog lines must be repointed."** They are history and are **not** rewritten (§5.1, `DOC-C1`).
- **"Every repository-relative link resolves."** Unachievable under "history is not rewritten": 16 relative links in the record set point at the file `T1a` retires (`D-B4`). The criterion is replaced.
- **"§1.4's citations"** of v3 were 6 to 23 lines low in different regions before v3 was even committed. No single offset repairs them, which is why v4 cites headings and quoted sentences.

## 2. Scope

**In scope** — each item is an unimplemented normative requirement of the request or a defect measured above:

1. **Hygiene** — preserve then withdraw the index blob, quarantine the parked `v1.13` work at hunk level, record the writers, withdraw the competing plan by notice, register `spec_specialist` and name Part C's owner (`T0`).
2. **One authority** — repoint the three readers, amend the frozen-seam clause, retire `spec/acpgen.spec`, add the authority-uniqueness control (`T1a`).
3. **Spec truth-up** — the gate's nine conditions, split into two landings (`T1b-1`, `T1b-2`).
4. **Part A renderer completion** — capture-shape reader, one redaction invariant, control-byte strip, stderr clip, one physical line per record, console width fit with the preserved-token floor, one renderer for CLI, `--follow`, MCP and the GUI tail (`T2`), plus its evidence layer (`T3`).
5. **Free-text redaction detector** — ITSO condition 7, unowned in v3 (`T2b`).
6. **Sandbox env allowlist** — normative in the authority under OD-1 B, wired nowhere and tested nowhere (`T2c`).
7. **Part B L7 — `acpgen gui` and `/about`** (Part B §15 item 9, §20.2 V7–V15): one new module and one new test module (`T5`).
8. **Confirmed generator defects** — `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23`, one golden regeneration (`T4`).
9. **`DB-16`** — the hub/link uniqueness ruling, its enforcement and the §15.6 sentence it contradicts (`T8`, amended by `T1b-2`).
10. **§15.2 residue — `select --interactive`** (`T6`).
11. **`--target all` closure** (`T7`).
12. **Documentation, changelog, release note** (`T9`).

**Out of scope, as decisions rather than omissions:** the `acpgen2` direction (withdrawn by OD-15); building the Part A §12 suite (OD-14, recorded not built); rebuilding Part C; implementing the parked `v1.13` amendment (OD-4); closing `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-NLS-HASH` — no agent may connect to Oracle or ODT, so each reopens only with operator-executed evidence.

## 3. Task order and ownership

One writer per file; where two tasks touch one file they are sequenced and the plan says so. `CHANGELOG.md`, `README.md`, `docs/monitoring.md`, `docs/orchestration.md` and `docs/team-workflow.md` are written once, in `T9`.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **T0** | Hygiene: hunk-level triage of the six modified files; preserve the index blob then `git restore --staged`; quarantine the parked `v1.13` hunks with their two notes and 8-test module; mark `docs/plans/acpgen2-plan.md` withdrawn; add the `spec_specialist` row and the Part C owner to `AGENTS.md`; record the writers | git steps: primary thread; quarantine: `developer`; record: `documentalist` | index of `spec/acpgen.spec`; `orchestration/monitor.py` + `monitoring_gui.py` (quarantine only); the two parked notes and `tests/test_orchestration_monitor_follow.py` (move to `build/parked/v1.13/`); `docs/plans/acpgen2-plan.md` (notice only); `AGENTS.md`; `docs/tasks/plan-hygiene.md` | OD-4, OD-5, OD-15 | `team_lead`, `itso` |
| **T1a** | Authority switch, **two commits on one branch**: commit 1 repoints `delivery.spec_release` to `spec/acpgen_and_monitor.spec` through one named constant, amends Part B §20.1 V4 and Part A §11.1, repoints the two test constants and the two operator messages, sweeps the docstrings of the modules no other task owns, adds the authority section to `docs/README.md`, and seeds `tests/test_spec_authority.py`; commit 2 retires `spec/acpgen.spec` and enables the uniqueness assertion | `documentalist` | `orchestration/delivery.py`, `orchestration/__main__.py`; `spec/acpgen_and_monitor.spec` (front matter, V4, §11.1); retirement of `spec/acpgen.spec`; `docs/README.md` §Specification authority; `tests/test_acpgen_packaging.py` (path constant and its message only), `tests/test_orchestration_delivery.py` (path constant only), `tests/test_spec_authority.py` (new); docstrings of `acpgen/{deploy,discovery,errors,manifest,model,odtgen,odt_api,presentation,rules,snapshot}.py` and `orchestration/agents.py`; `docs/tasks/spec-authority.md` | `T0`; **OD-1 B**, Q2, Q3 | `spec_specialist`, `architect`, `tester` |
| **T1b-1** | Spec corrections independent of the renderer format: closed label set with explicit supersession, renderer renumbered, Part C disposition, S1 re-authorisation from this approved revision, the eight self-citations, the `v1.13` deferral, §13 rows are `T1b-2`'s | `documentalist` under `spec_specialist` text | `spec/acpgen_and_monitor.spec` §5.2 label set, header changelog, S1 block, self-citations, Part C; `spec/monitoring.spec` (authority header + §0 rewrite, if Q1 = A); `tests/test_spec_truthup.py` (new); `docs/tasks/spec-truthup-labels.md` | `T1a` commit 1; Q1 | `spec_specialist`, `team_lead` |
| **T2** | Renderer rework: capture-shape reader, one redaction invariant, control-byte strip, stderr clip, one physical line per record, console width fit with the preserved-token floor, one renderer for four surfaces; **freezes its format table in its own note** | `developer` | `orchestration/transcripts.py`, `external.py`, `monitor.py`, `monitoring_gui.py`, `views.py`; `docs/tasks/transcript-renderer.md` | `T1a`, `T1b-1`, OD-3, OD-8 | `itso`, `product_designer`, `tester` |
| **T2b** | Free-text redaction detector: key-name set, flag shape, header shape; one test per detector; parity or recorded divergence with Part C's 19-name detector | `developer` | `orchestration/transcripts.py` (detectors only, after `T2`); `tests/test_orchestration_redaction.py` (new); `docs/tasks/transcript-reader-redaction.md` | `T2`, OD-8 | `itso`, `tester` |
| **T2c** | Sandbox env allowlist: hand `minimal_env()` to the single spawn seam, prove a credential variable is absent in the child, keep the three display variables | `developer` | `orchestration/sandbox.py`, `acp.py`, `backends.py`; `tests/test_orchestration_sandbox.py` (new); `docs/tasks/sandbox-env.md` | `T1a` (normative basis), OD-8 | `itso`, `tester` |
| **T3** | Renderer evidence: stored-not-captured fixture builder, reset/delta sentinel, planted violations, control bytes, four-producer equality, skip-count composition | `tester` | `tests/support/` (builder), `tests/test_orchestration_transcripts.py` (the existing untracked draft, 30 tests, is `T3`'s own starting point); `docs/tasks/transcript-evidence.md` | `T2` | `team_lead`, `itso` |
| **T4** | Generator defects `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23` — sole golden writer, all five manifests, one regeneration, the fixture-header citations | `developer` | `acpgen/sqlgen.py`, `acpgen/validate.py`, `tests/fixtures/golden/**` (SQL and all 5 `manifest.json`), the six `tests/fixtures/**/acp_model.yaml` header lines, `tests/test_acpgen_sql_validity.py` (new), `docs/tasks/sql-golden-defects.md` | OD-12 | `dba_dwh_specialist`, `tester` |
| **T5** | L7 — `acpgen gui`, `/about`, and the skip-free replacement of the unlanded-handler test | `developer` | `acpgen/gui.py` (new), `tests/test_acpgen_gui.py` (new), `tests/test_static_scans.py`, `tests/test_acpgen_packaging.py` (the unlanded-handler test only, after `T1a`); `docs/tasks/L7.md` | `T1a`, OD-11 | `tester`, `itso`, `product_designer` |
| **T6** | `select --interactive` | `developer` | `acpgen/selection.py`, `tests/test_acpgen_selection.py`; `docs/tasks/select-interactive.md` | `T1a` | `analyst`, `product_designer`, `tester` |
| **T7** | `--target all` closure | `developer` | `acpgen/generate.py` and the modules named in §4.9; `docs/tasks/generate-target-all.md` | `T4` | `analyst`, `product_designer`, `tester` |
| **T8** | `DB-16` ruling, enforcement and §15.6 contradiction record | `dba_dwh_specialist` (`architect` reviews) | `docs/tasks/hub-key-uniqueness.md`, `tests/test_acpgen_hub_uniqueness.py` (new) | `T4`, OD-6 | `architect`, `team_lead` |
| **T1b-2** | The renderer-format conditions, transcribed **verbatim from `T2`'s frozen format table**: one line shape per label, field paths, `-` for absent, timestamp prefix, reconciled stderr shape, the Part A console width rule as the analogue of Part B §5.2 item 8, §13 rows for v1.10–v1.14, the false "Redaction is unchanged" sentence, the §15.6 hub-uniqueness sentence, ID'd sentences for `DB-20`/`DB-23`, the corrected Part A §12 sentence, and the component-version bump if Q3 = A | `documentalist` under `spec_specialist` text | `spec/acpgen_and_monitor.spec` §5.2, §9.7, §10.3, §12, §13, §15.6, §16.8, §16.9.4, §16.12, §20.1; `docs/tasks/spec-truthup-format.md` | `T2`, `T3`, `T8`; Q3 | `spec_specialist`, `product_designer`, `team_lead` |
| **T9** | Docs, changelog, release note | `documentalist` | `docs/monitoring.md`, `docs/orchestration.md`, `docs/team-workflow.md`, `README.md`, `CHANGELOG.md`, `docs/tasks/acpgen-v2.3.0.md`, `docs/releases/v2.3.0.md` | `T1a`–`T1b-2` | `team_lead`, `product_designer` |

**Waves:** **`T0` → `T1a` ∥ `T4` → `T1b-1` ∥ `T2c` ∥ `T5` ∥ `T6` (and `T7`, `T8` at capacity, since `T4` has landed) → `T2` → `T3` ∥ `T2b` → `T1b-2` → `T9`.** `T1a`'s two commits are one task so the branch is never half-switched. Sequential (never simultaneous) ownership: `tests/test_acpgen_packaging.py` — `T1a` then `T5`; `orchestration/transcripts.py` — `T1a` (docstring) → `T2` → `T2b`; the authority file — `T1a` → `T1b-1` → `T1b-2`. `T2`/`T3` are one gate.

**Design impact (corrected this phase, both directions):** **yes** on `T1a`, `T1b-1`, `T1b-2`, `T2`, `T5`, `T6`, `T7`, `T9`; **no impact** on `T0`, `T3`, `T4`, `T8`. v3 recorded yes on `T4` (withdrawn: generated SQL is a data artefact) and no surface for `T7` (refuted: `T7` changes the `generate` summary and the `out/` tree, i.e. terminal copy and the zero-state wording). The parked `v1.13` work is design-impact **deferred**, not zero-impact.

## 4. Acceptance checks

Each row is a runnable preview under `build/previews/<task>/` (git-ignored) against a **fixed commit**. No check reads `.acp-orchestrator/`; every fixture is synthetic; a spec citation is a heading plus a quoted sentence, never a line number.

### 4.1 T0 — hygiene

`git show :spec/acpgen.spec | wc -l` → **292** before the preservation and **2489** after it, with `git diff --cached --name-only` empty, `git status --porcelain` showing `spec/acpgen.spec` no longer `MM`, and the preserved copy named in the note with its sha256 (`789baa78…`) and path. The six modified files are triaged **hunk by hunk** into: the two amendments (`T2`/`T1b-1`), the parked `v1.13` stream, and `docs/monitoring.md`'s single doc catch-up for behaviour already committed (`T9`, not parked). The parked material is enumerated file by file and moved under `build/parked/v1.13/`, so `ls tests/test_orchestration_monitor_follow.py` fails and the suite drops 963 → **955**. `docs/plans/acpgen2-plan.md` carries a withdrawal notice naming this plan; `AGENTS.md` has exactly one `spec_specialist` row and one Part C ownership line; both writers' pids, commands, cwds and start times are recorded, and the note states that a signal is the operator's gesture only, after a fresh live scan.

### 4.2 T1a — authority switch and retirement

`grep -rl '^| *Version' spec/` → **exactly one path**, and it is the file `delivery.spec_release` resolves; a planted-violation meta test copies `spec/` into a temp tree, adds a second `Version` row, and turns red; with the authority renamed in a temp copy, `spec_release()` returns `None`. `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` → `v2.3.0` **and the assertion also pins the resolved path** — the value alone passes today from the stale twin (`AN3-1`). `git ls-files spec/` → `achat-web-cli.spec`, `acpgen_and_monitor.spec`, `monitoring.spec`; `test -e spec/acpgen.spec` → exit 1. `orchestration/delivery.py`'s diff is confined to the `spec_release` docstring, its path operand and one new module constant; `SPEC_VERSION_RE` is byte-identical and `tests/test_orchestration_delivery.py:361-366` stays green **unedited**. The Part B §20.1 V4 and Part A §11.1 amendments land in commit 1, with or before the path change, so the tree never performs an edit its own spec forbids. `tests/test_acpgen_packaging.py` keeps the `__version__` assertion reading the file text, not `spec_release` (its AST scan at `:220-244` fails otherwise). `docs/README.md` carries exactly one `## Specification authority` section naming the survivor, the retirement and the tombstone sentence for the 44 historical changelog lines. Suite green at **955**.

### 4.3 T1b-1 / T1b-2 — spec truth-up (gate conditions C1–C9)

| Condition | Lands in | Check |
| --- | --- | --- |
| **C1** one closed label set, one shape per label, explicit supersession of `TOOL <name>`; the malformed `[ERROR \|WARN ]` token reconciled with Part A §16.10 | `T1b-1` labels, `T1b-2` stderr shape | `tests/test_spec_truthup.py` locates the set by heading and asserts set equality, zero `TOOL <name>` occurrences and one supersession sentence |
| **C2** renderer and §16.12 no longer share `v1.12`; the reassignment is recorded in the header changelog, at §16.12 and in the §13 row | `T1b-1` | one identifier per normative block; the changelog names the old and new ids |
| **C3** requirement IDs, RFC 2119 keywords and acceptance criteria for the v1.10/v1.12/v1.13 amendments | `T1b-1` (IDs), `T1b-2` (checks) | every requirement in the three blocks matches the ID pattern and carries a keyword and a check |
| **C4** "Redaction is unchanged" made true, or the code fixed | `T1b-2` (sentence), `T2` (code) | the sentence and `monitor.py`'s reset path agree; the planted-violation meta test reddens |
| **C5** Part A console width rule | `T1b-2` | one clause, citing Part B §5.2 item 8 as its precedent, stating a **soft budget**: 80 columns for `transcript`, `--follow` and the MCP tool; the GUI pane keeps `wrap="word"`; a preserved token alone over 80 is emitted **whole on one physical line** |
| **C6** Part C language and its §0 inversion | `T1b-1` | per Q1; the authority's front matter names Part C's normative home; §0 records specialist proposals as decisions amending the spec through the approval gate, never as overrides |
| **C7** the eight self-citations | `T1b-1` | `grep -c 'spec/acpgen\.spec'` on the authority → **1**, and that one occurrence is inside the rename record; the `[spec/acpgen.spec](acpgen.spec)` self-link resolves |
| **C8** version bump, top changelog, §13 rows for v1.10/v1.11, the false "no `tests/` tree is tracked" sentence (true count: 98 tracked files, one tracked Part A test module), Part B References, one diagram | `T1b-2` | §13 has rows v1.10–v1.14; the §12 sentence matches `git ls-files tests/`; one fenced Mermaid diagram exists |
| **C9** the verdict is re-issued against the frozen blob that is finally approved | `T1b-2` | the gate re-run's verdict, files and hashes are stored per phase before the implement boundary (`agents/team_lead.md:21`) |

**Gate boundary, stated so it cannot drift:** compliance for the plan-review phase is *running* the gate and recording its verdict; a FAIL whose conditions are carried as work does not invalidate the phase. The gate's **pass** is a condition of the **implement** boundary and of `T1b-1`/`T1b-2` acceptance; no task may claim renderer conformance before the re-run is green.

### 4.4 T2 — renderer rework

| Field | Value |
| --- | --- |
| User outcome | An operator reading `transcript` pretty mode, `--follow`, the MCP transcript tool or the GUI live tail sees one readable labeled line per event, with no secret, no terminal escape and no forged record in it. |
| Acceptance | Fixtures are synthetic, built by `T3`'s stored-not-captured builder. `AGENT`/`THOUGHT` bodies come from `content.text` and are non-empty for every captured chunk; `TOOL [<status>] <kind\|-> <title\|->` reads the payload's top-level fields and appends `-- <first content text>` where the update shape provides it; every absent field prints `-`, a missing timestamp prints `--:--:--`, and no line is label-only, blank or trailing-spaced. **One record is one physical line** — `\n`, `\r`, `\t` collapsed, `chr(27)`/`chr(7)` stripped, asserted with a fixture that contains the bytes. The stderr payload passes through the same clip as every other field. **One redaction invariant:** reset and delta share one code path, and no surface prints a line whose fields `redact()` would change. Width is a `fit(line, width)` step with a **canonical default of no width**, `80` for `transcript`/`--follow`/MCP, and the pane's column width for the GUI; the clip order is (1) whole-token elision of a trailing option-name list, right to left, replaced by `+N more`, (2) ASCII `...` on trailing free text only, (3) whole-line emission when a preserved token alone exceeds 80; **never clipped:** timestamp, direction, method, `[<status>]`, kind, title, `id=`, `optionId`, `USAGE` field names, label words, header, empty-state sentences. Four states are distinguished with one sentence each: absent (stderr, exit 1), present-and-empty (exit 0), present-but-unparseable (exit 0 plus a stderr warning), and a non-JSON line renders under an explicit `RAW` label. `views.transcript_text`, `transcripts.render`, `render_text_line`, `views.follow_transcript`, `external.render_external_text` and the tail queue are byte-identical for one record set at equal width; `format_tail_line` is deleted; `--raw` stays byte-identical to the stored redacted JSONL. The format table is **frozen in `docs/tasks/transcript-renderer.md`** and signed by `product_designer` and `tester`. |
| Known limit | Tk rendering, contrast, screen-reader traversal and browser-side rebinding stay `BLK-WEB-RENDER`. |

### 4.5 T2b — free-text detector

A synthetic record whose free text carries a secret with no secret-named key and no `--flag` shape is masked on all four surfaces; the 8-name key set and the flag pattern are each pinned by a test; a header-shaped `Authorization: Bearer …` is masked or explicitly refused; a planted-violation meta test reddens when the detector is removed; parity with Part C's 19-name detector is either asserted or recorded as a documented divergence. No dated risk row is created anywhere.

### 4.6 T2c — sandbox env allowlist

`sandbox run` spawns the fake ACP server with a sentinel variable set in the parent; the fixture records the child's environment, and the test asserts the sentinel is **absent**, `PATH` present, and `DISPLAY`/`WAYLAND_DISPLAY`/`XAUTHORITY` present (spec-compliant, no spec amendment). The test is red before the wiring. The existing `env_keys` return value is **not** accepted as evidence: it reports the list, it does not hand it to the spawn. No task edits `spec:1530-1536`; a per-run opt-in for the display variables would, so it is returned as a decision (§5.2, OD-17).

### 4.7 T3 — renderer evidence

A `tests/support/` builder writes fixtures **stored, not captured**, and its docstring says why. The sentinel lives in a rendered field of an unknown-kind payload, never on a top-level envelope key; one assertion per path × mode over the tail queue, the CLI and the MCP text; a planted-violation meta test proves the suite goes red when the reset path stops redacting; a meta test shows the old flat-`text` fixture rendering an empty `AGENT`; the control-byte test uses a fixture containing ESC and BEL; one equality test covers the four producers at equal width; the skip count is stated with its composition, and `T3` **asserts** the count rather than editing `tests/test_acpgen_packaging.py`, which `T5` owns. `T3` touches no file owned by another task.

### 4.8 T4 — generator defects

`DB-1`: no `.` followed by `(`, no `[`/`]` and no bare `None|True|False` in any generated `.sql`, asserted by a **token-shape** scanner (column arity passes today, 5 vs 5); the 12 repr sites per link load file are the count the scanner must find. `DB-3`: hub and link `first_seen` group by the hash key alone, with the business key projected through `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)`; the arbitration text states both failure branches. `DB-19`: a `ROW_NUMBER` partition of `(HK, LOAD_DTS)` with a `LAG` chain in `(CDC_TS, CDC_SCN)` order, and `MSAT_ORDER_PRODUCT_LINE.sql` asserted byte-identical afterwards. `DB-20`/`DB-23`: attribute-less standard satellite and PIT over a multi-active satellite are refused with a coded error naming the object, from the model/generate path, so `validate` and `generate` fail identically; the normative sentence each lacks is `T1b-2`'s. All five `manifest.json` files are regenerated once by a regenerator with a `--plan`/`--write` split and a round-trip test; acceptance is a recompute-on-disk check over all 58 entries plus the assertions named here and in §4.10.

### 4.9 T5 — `acpgen gui`

Preview: `acpgen gui --port 8734`, four `curl` probes and the two startup lines recorded in `build/previews/l7/`. Acceptance: V7 literal `127.0.0.1`; `--port` out of range → `UsageError`, exit 2, one `Error: ` line; `allow_reuse_address = False`; gate order **Host → method → token → path**, one `Host` header, target port compared to the bound port, absolute-URI targets refused; missing or foreign `Host`/token → 403 with V13's generic body; `GET|HEAD /` and `/about` → 200 with the five V11 headers and no `Server`/`X-Powered-By`; other paths → 404; other methods → 405 with `Allow: GET, HEAD`; `/about` carries the name, the imported `__version__` and the constructor line byte-identically from one declared source; **V12's ten properties asserted verbatim** (`lang="en"`, one `<h1>`, non-empty `<title>` equal to it, one `<main>`, one `<nav aria-label="Main">`, no skipped heading level, no `<script>`, no form, no image, no external URL, no token in any header) plus the in-process accessibility assertions (no `style`, no colour class, no `tabindex`/`autofocus`/`<form>`/`<script>`, no fixed-size element, document order `nav → h1 → main`); `shutdown()` leaves `fileno() == -1`, no live thread and a refused connect; `acpgen/gui.py` is the single socket-importing module and imports no heavy Part B module; the two startup lines state their content, order and width; no `webbrowser.open`; in-process tests use a thread with readiness polling, explicit timeouts and a `serve(port=0)` seam; `acpgen/cli.py`'s parser needs **no** edit; `tests/test_acpgen_packaging.py`'s unlanded-handler assertion is made skip-free through a synthetic command whose handler module does not exist.

### 4.10 T6 / T7 / T8

**`T6`:** on a TTY, a prompt stating its own keys (`type to filter, space to toggle, enter to accept, q to quit`), the four columns `name`, `columns`, `rows`, `status` with the three status words spelled out, multi-select persisted to `tables[].selected`, resumable through the existing `answers=` seam. Without a TTY: one `Error: ` line naming cause and remedy, exit 1, **zero bytes read**. An empty match prints `No object matches <pattern>. Type to change the filter, or q to quit.` and exits 0. No new CLI option. `NT-TTY-SELECT` is never claimed as passing.

**`T7`:** one `generate` produces `out/ddl`, `out/load` **and** `out/odt`; `manifest.json` names the three phases; the summary count equals `len(tree)`, asserted not pinned; `deploy --dry-run` after a plain `generate` reports `N > 0` ODT steps **while** an explicit `--target ddl` tree keeps `No ODT artifact to deploy.` unchanged; the 16 `--target all` call sites in 8 modules are reviewed, and these five are rewritten rather than renumbered: `tests/test_acpgen_generate_ddl.py` (`:777-790`, `:970-978`), `tests/test_acpgen_generate_load.py` (`:517-521`), `tests/test_acpgen_odt.py` (`:315`, `:588`), `tests/test_acpgen_deploy_dryrun.py` (`:309`, `:398-409`), `tests/test_acpgen_pit_bridge.py` (`:174`, tail assertions `:177-190`).

**`T8`:** `docs/tasks/hub-key-uniqueness.md` records decision, measured premise, golden consequences and reopen condition, citing `ddl/10_hubs.sql:16` and `load/HUB_CUSTOMER.sql:38-41`; `tests/test_acpgen_hub_uniqueness.py` asserts the golden DDL's key list, the HK-only guard in the loader, the §10.3 hub rule located by heading, and the note's four fields; the note never asserts an enforced uniqueness the code lacks, and it records the contradiction with §15.6's `(HK, LOAD_DTS)` uniqueness proof clause that `T1b-2` must amend.

### 4.11 T9 — documentation and release note

The Part A §12 sentence replaced by the measured truth (`git ls-files tests/` → 98 files; exactly one tracked Part A test module; `NT-PARTA-SUITE` kept); §13 rows for v1.10–v1.14; every page mentioning `acpgen gui` or `select --interactive` either says "not implemented in this build" or matches shipped behaviour; the live citation population of `spec/acpgen.spec` is zero and the historical one is enumerated by file; `docs/releases/v2.3.0.md` follows the v2.2.1 *shape* (prose under `## Known limitations`), not v3's `BLK-*` list, which v2.2.1 does not contain and ITSO forbids: **`## Condition closure`** carries one row per ITSO condition (seven) plus the two previously unowned controls, each with owner, evidence, status and reopen condition, and **`## Blocked items`** is the only place a `BLK-`/`NT-` token may appear, with no dates. Every numeral carries its command, interpreter, commit and date. Every link on a live page resolves; the record set's 16 dead links are pinned and covered by the tombstone (`D-B4`).

## 5. Decisions

### 5.1 Closed — the operator's answers and the rulings they force

Precedence applied: architect → ITSO → product designer → most recent spec; data rules are the `dba_dwh_specialist`'s with the architect.

| Id | Answer | Consequences applied in this revision |
| --- | --- | --- |
| **OD-15** | `spec/acpgen_and_monitor.spec` is the request; withdraw `docs/plans/acpgen2-plan.md` | Withdrawal by **notice**, not deletion (the `team_lead` rule: superseded content is documented, never silently deleted). Its baseline is doubly false anyway: it cites `spec/bad__acpgen.spec`, which does not exist, and a `monitoring.spec` hash that does not match. `T0` carries it. |
| **OD-1** | **B** — repoint the three readers and amend the frozen-seam clause | `T1a` re-scoped: one authority-path constant in `orchestration/delivery.py:61` (+ `:56` docstring), `tests/test_acpgen_packaging.py:33,74`, `tests/test_orchestration_delivery.py:26`, `orchestration/__main__.py:144,428`, Part B §20.1 V4 and Part A §11.1. **v3's "0 code lines, 0 test edits" and its §10 refusal to touch `delivery.py` are struck.** The clause is amended to freeze the **mechanism** (pattern, first match wins, `None` on a missing file, refusal when no row matches) while making the path one named constant; `SPEC_VERSION_RE` does not change. |
| **OD-5** | Preserve, then `git restore --staged` | Measured ordering: the worktree copy equals `HEAD`, so the withdrawal is lossless and the **index blob is the only copy at risk** (`789baa78…`, 292 lines, on no ref). Preserve first, assert the worktree returns to `328bd134…`, then restore. `T0`. |
| **OD-8** | All seven ITSO conditions, no exception | The seven are the six renderer items plus the **free-text detector gap**, which v3 left unowned: `T2b`. **No dated risk entry is permissible anywhere** — not in Part A §15, not as a `BLK-`/`NT-` code, not in the release note; each accepted item becomes a closure row with owner, evidence and reopen trigger. `OD-9`'s "dated risk" branch, `OD-8`'s two offered exceptions and §6's "one dated evidence row per surface" are all struck. |
| **OD-16** | **A** — 80 columns for `transcript`/`--follow`/MCP; the GUI pane keeps wrapping | `T1b-2` writes it as **new Part A norm text**, and as the analogue of Part B §5.2 item 8 (three such statements already exist, all Part B — v3's "zero" claim is corrected in §1.6). The product designer's ruling shapes it: a **soft budget** with a preserved-token floor, a three-step clip order, and whole-line emission when one preserved token exceeds 80. |
| **OD-10** | Register `spec_specialist`; name a Part C owner | `T0` adds the `spec_specialist` row to the `AGENTS.md` table and a Part C ownership line naming **`developer`** as accountable owner with **`itso`** as the required redaction reviewer; the plan's §9 "no role owns Part C" is struck. |

**Rulings taken by the Project Lead in this phase (recorded, not asked):**

- **`DB-3`/`DB-19` are defects, not choices**: the request already mandates the chained behaviour and its tie-break; "ratify latest-per-batch" is refused because it would delete a normative sentence to match a bug.
- **`DB-16` is a rule plus DDL enforcement, not a note**, and it contradicts §15.6's uniqueness proof clause — so `T8` cannot be done without `T1b-2` amending that sentence (`AN3-6`). Either keep `PRIMARY KEY (HK, LOAD_DTS)` and add `UNIQUE (HK)`, or make the PK `(HK)`; the generated comment claiming the PK prevents duplicates is removed either way.
- **`--target all` folds `odt` in**: a defect against Part B §11, not a preference.
- **`DB-2`/`DB-4` are re-registered by rule text**: attribute-less satellite → `DB-20`; PIT over a multi-active satellite → `DB-23`; each gains the ID'd sentence it lacks (`AN3-7`).
- **The renderer is reworked, not reverted**: OD-8 forecloses reverting, which was the only consistent alternative.
- **The renderer takes the next free identifier and §16.12 keeps `v1.12`**, applied as a *duplicate identifier* fix with the reassignment recorded.
- **`spec/acpgen.spec` retires in `T1a` commit 2, not in `T1b-1`** (the `team_lead`'s amendment to its own wave-1 ruling): the retirement is a reader-seam act, and leaving a complete second authority in the tree for the whole execution window is the exact failure the task exists to end.
- **The 44 `CHANGELOG.md` citation lines are not rewritten**; they are history under Keep a Changelog, and the repo has exactly one `## ` heading (`[Unreleased]`). One new forward entry is added by `T9`, one tombstone sentence by `T1a`, and `T9`'s "every link resolves" criterion is replaced accordingly.
- **`T2` freezes its format table in its own note and `T1b-2` transcribes it**, rather than moving waves: `T2` would otherwise implement five unruled format requirements that the authority later transcribes (`AN3-8`).
- **The citation sweep is split by population, not given to one task** (`TEAM-R25`): 5 seam sites and 12 unowned docstrings to `T1a`; 6 docstrings in owned modules to their owners; 19 live doc lines to `T9`; 8 self-citations to `T1b-1`; 6 fixture headers to `T4`; 182–186 historical lines to nobody.
- **`docs/team-workflow.md`, `conn.yaml.example` and the 13 `acpgen/*.py` docstrings enter the owned-file lists** (`D-B3`); under "one writer per file" they had no owner at all.
- **Four task notes that v3 does not name are created** (`T1a`, `T1b-1`, `T1b-2`, `T3`), and the two untracked notes are **superseded** (`transcript-human-readable.md`) and **parked** (`agent-selection-drives-transcript.md`), neither published (`D-B6`).

### 5.2 Open — what the operator must decide

| # | Decision | Options and measured cost | Recommendation |
| --- | --- | --- | --- |
| **Q1** (OD-13 residual) | **What happens to Part C, now that it is inside the release authority?** OD-13's "exclude Part C from the move" has no object under OD-1 B: Part C is not being carried anywhere, so keeping it, removing it or translating it is a new decision about a delivered programme's normative text. | **A** — remove Part C from the authority and name `spec/monitoring.spec` as its normative home (a live 71-line French twin already holds the same text); the authority keeps a short English pointer; §0 is rewritten there so specialist proposals amend the spec through the approval gate instead of overriding it. Cost: one pointer section, one banner, one §0 rewrite. **B** — translate Part C into English in place: ~74 new English lines in an English-only authority, §0 rewritten in translation (a faithful translation keeps the inversion). **C** — keep it French with a dated per-file language exception: **refused by ITSO** (no dated exceptions) and contrary to `AGENTS.md`'s English rule. | **A** (ITSO, `team_lead`, and `spec_specialist` C6 all prefer it; `product_designer` records no design surface in either direction). |
| **Q2** (disposal) | **How does `spec/acpgen.spec` retire?** Both files carry a live `| Version | v2.3.0 |` row today, and the index holds a third (`v1.0.0`). Its 2489 lines are fully recoverable at `97924a0`. | **A** — delete it in `T1a` commit 2 (the architect's ruling; the `team_lead` concurs): the only option that makes "one authority" true by construction and keeps the uniqueness test honest. **B** — a headerless supersession stub: satisfies the uniqueness scan, keeps the familiar path, and preserves the "never silently deleted" convention — but it satisfies no reader and invites a second declaration back. | **A**, with the deletion named in the task note and the tombstone sentence in `docs/README.md` and `CHANGELOG.md`. Deletion of a tracked file needs the operator's authorisation, which is why it is asked. |
| **Q3** (OD-2 residual) | **When does the Part A component version move from `1.11.0` to `1.12.0`?** Eight literals in the authority, `orchestration/__init__.py:3`, and the About entry move together; **no test compares the component cell to `__version__`**, so a partial bump is currently undetectable. | **A** — at the release boundary, in `T1b-2`, conditional on `T3` green and the seven conditions closed, and adding the missing agreement test. **B** — now, in `T1a`, asserting a delivered increment that does not exist yet. | **A.** Bumping at approval would claim a capability before `T2`/`T3` exist. |

**Recorded, not blocking, and carried as recommendations:** **OD-4** — the stray worker (pid 667235, ~4 h) and the live writer that changed two tracked files during this review; ending either is an operator gesture only, after a fresh live scan, and the plan assumes both keep running. **OD-9 residual** — the dependency dimension: 6 of 9 packages were cleared from a network-capable session; what remains is an OSV/NVD/KEV consultation for Pygments and pip plus a hash-pinned complete lock; approval of this plan authorises that consultation, and no dated risk entry is created in the meantime. **OD-11** — approve the L7 control set V7–V15 as a set (v3 showed `cli.py` needs no edit, so L7 is one new module plus one new test module plus a skip-free replacement). **OD-14** — record the Part A §12 suite, do not build it, and correct the sentence that claims `tests/` is untracked. **OD-17 (new)** — whether `DISPLAY`/`WAYLAND_DISPLAY`/`XAUTHORITY` should become a per-run opt-in instead of static allowlist entries; `T2c` wires the declared list and does not pre-empt this, because the opt-in would amend the authority (`spec:1530-1536`).

## 6. Blocked items and what is not claimed

| Code | Item | Proposed |
| --- | --- | --- |
| `BLK-ORACLE-05` | DDL on an empty schema | owner becomes the **operator** in an approved schema; the `dba_dwh_specialist` reviews attached evidence |
| `BLK-ORACLE-06` | Initial load and micro-batch | as above; depends on `BLK-ODT-07` once `DB-1` is fixed |
| `BLK-ODT-07` | Real ODT object creation | keep; no real `deploy` before `DB-1` is fixed |
| `BLK-WEB-RENDER` | Rendering, contrast, zoom, 200 % text, 320 px reflow, screen-reader traversal, browser-side rebinding | keep, owner `product_designer`, reopen condition only — **no date**; the structural proxies in §4.9 are asserted in-process instead of deferred |
| `BLK-TTY-INTERACTIVE` | `select --interactive` on a real terminal | `T6` closes the code path; the pty proof stays `NT-TTY-SELECT` |
| `BLK-NLS-HASH` | hash-key stability under a non-default NLS | re-register in Part A §15 alongside the other blocks |
| `NT-PARTA-SUITE` | Part A §12 suite | recorded, not built (OD-14); the blanket sentence corrected in `T1b-2` |

**Never claimed** in this plan or any note it produces: that the SQL goldens prove §15.6/§15.7; that generated link SQL executes today; that hub business keys are unique today; that a PIT may be modelled over any multi-active satellite; that Part A §12, §16.6 or §16.11 are satisfied; that the renderer is human-readable or approved; that redaction is unchanged today; that the parked follow work is authorised or reviewed; **that the spec gate passed — it did not, and its nine conditions are `T1b-1`/`T1b-2`**; that any test count other than a measured one exists — not 925 as a worktree count, not 956 at all; that `.acp-orchestrator/`-derived figures in §1.5 are reproducible; that the worktree is reproducible while a writer is live; that the S1 block is authorised — it cites an unapproved plan revision.

## 7. How the Project Lead reconciled the consultations

- **Authority (`OD-1`):** option B adopted. Its real cost is one code seam, two test constants, two operator messages, 17 docstrings and a doc sweep — not the "44 changelog lines" v3 priced, and not the "0 code lines" it claimed for A.
- **Ordering:** `T1a` moves ahead of every spec rewrite, split into two commits so the branch is never half-switched; `T1b` splits around the format, with `T1b-1` landing before `T2` so the authority is self-consistent while it is the authority, and `T1b-2` after `T2`/`T3`/`T8` so no unapproved format or unruled data rule reaches it.
- **Spec gate:** the `spec_specialist` verdict (FAIL, C1–C9) is accepted in full and mapped to `T1b-1`/`T1b-2`. The phase is compliant because the gate **ran**; the gate's **pass** is an implement-boundary condition, not an approval precondition — otherwise approval would wait on the work it authorises.
- **Data rulings:** `DB-16`, `DB-19`, `DB-3` and `--target all` are ruled, not asked; the "ratify the collapse" option is refused rather than offered. The analyst's two additions (`DB-16` contradicts §15.6; `DB-20`/`DB-23` have no rule text) are folded into `T1b-2` rather than reopening the data owner's rulings.
- **Security:** the ITSO withholds the whole set and refuses every dated exception; three controls it names had **no owner** in v3 — the free-text detector (`T2b`), the sandbox allowlist (`T2c`) and the `AGENTS.md` role row (`T0`).
- **Design:** the recorded impact set was wrong in both directions and is corrected (`T4` withdrawn, `T7` promoted, `T1` split). The 80-column rule is a soft budget with a preserved-token floor and a three-step clip order, not a hard cap.
- **Documentation:** history is frozen and live text is swept in full; the sweep is split by population; `docs/team-workflow.md`, `conn.yaml.example` and the `acpgen/` docstrings enter the owned-file lists; the release note's `BLK-` list is replaced by closure rows.
- **Disagreements recorded rather than smoothed:** the architect ruled `spec/acpgen.spec` must be **deleted** and put the frozen-seam amendment in the same commit as the path change; ITSO refuses every dated risk entry and would remove Part C outright; the analyst holds that removing Part C is a **new** decision and that `T1a`'s spec_release check **passes today** and cannot discriminate; the documentalist holds that no single "docs sweep" task is admissible under one writer per file; the `team_lead` overruled its own earlier placement of the retirement; the tester refuted the architect's "24 doc lines" (measured 209 hits / 135 excluding `CHANGELOG.md` and `docs/plans/`), and the analyst and documentalist then measured 249/66 files and 247 respectively on slightly different file sets — **the plan uses the union rule: a scan asserts set membership, never a count.**
- **One correction to a v3 premise repeated by both the plan and OD-16:** Part B already carries three 80-column statements. Part A has none, which is the narrower and true claim the plan now uses.

## 8. Role register

| Role | Contribution | Material findings |
| --- | --- | --- |
| `team_lead` | Governance review, then reconciliation: re-scoped `T1a`, split `T1b`, moved the retirement, ruled the CHANGELOG and the citation partition, corrected its own wave-1 placement, set the measurement discipline (no line numbers, no worktree hashes) | `TEAM-R1`…`TEAM-R31` |
| `spec_specialist` | **Gate run in this phase (the required-role gap). Verdict FAIL with conditions C1–C9**, each mapped to a task | `SPEC-R1`…`SPEC-R14` |
| `architect` | Option B's true seam (one constant, two test constants, two messages), the mechanism-not-location freeze, the authority-uniqueness test and its traps, the ruling that `spec/acpgen.spec` must be deleted | `ARCH-R1`…`ARCH-R14` |
| `itso` | **Withholds the whole set:** the six renderer conditions **plus the free-text detector**, which had no owner; three controls with no owner; no dated risk entry anywhere; the precise reset-frame exposure; Part C's §0 inversion | `ITSO-R1`…`ITSO-R11` |
| `tester` | Re-measured baseline 963/955/925 with skip composition; the complete authority-reader surface; the replacement test's five weak points; the missing `T1a`/`T1b-1`/`T1b-2` check blocks; refuted the "24 doc lines" and "956 tests" figures | `TESTER-R1`…`TESTER-R6` |
| `product_designer` | **Corrected impact set in both directions**; the 80-column soft budget with a preserved-token floor and the three-step clip order; four transcript states; three blocking conditions | `PD-R1`…`PD-R5`, `PD-B1`…`PD-B3` |
| `analyst` | Requirement trace for the ten scope items; the three requirements v3 misses (allowlist, detector, Part C); `T1a`'s check cannot discriminate; `T2` freezes its own format; nothing leaves scope; ten blocking findings | `AN3-1`…`AN3-10` |
| `documentalist` | Citation populations and ownership; history-frozen rule and the single tombstone; the release-note closure-row shape; the note set for all fourteen tasks; both untracked notes superseded or parked | `DOC-A1`…`DOC-A3`, `DOC-C1`, `DOC-R3`, `DOC-N1`, `D-B1`…`D-B7` |
| `dba_dwh_specialist` | **Reused from the `plan` phase**, not re-consulted: rule-by-rule DV conformance and the `DB-16` ruling stand, and its "no data impact for Parts A/C, Part B's SQL is not loadable today" is unchanged | `DBA-R1`…`DBA-R11` |
| `developer` | **Reused from the `plan` phase**, not re-consulted: file-level fix shapes for the renderer, `gui.py`, the port check and the data defects | `DEV-1`…`DEV-14` |

No role was unavailable. Two roles were reused rather than re-consulted, which the planning rules allow; neither of their subjects changed under the six answers. The `dba_dwh_specialist` still declares no data impact for Parts A and C while failing the data gate on Part B: both statements are recorded, not merged.

## 9. Gaps and governance notes

- **The tree is not stable and no verdict is claimed against it.** The authority file grew 2625 → 2642 → 2648 during this review and `orchestration/transcripts.py` grew from `+97` to `+138`, from a live writer inside the console's process tree. Every check pins a **commit**; `T1a` re-measures and pins the blob before its first commit.
- **The spec gate did not pass.** It ran and returned FAIL with nine conditions, carried as `T1b-1`/`T1b-2`; the re-run's verdict, files and hashes are stored per phase before the implement boundary.
- **The authority authorises itself from an unapproved plan.** The S1 block names "plan revision v3, section 7" as its authority and four items cite "(OD-1 a)", the refused option; `T1b-1` re-authorises every item from this revision's answers, and §7 of v3 — a reconciliation narrative, not a decision register — stops being citable.
- **The `spec_specialist` row does not exist in the `AGENTS.md` table** although `team_lead.md:21` makes its pass mandatory for every phase; until `T0` writes it the gate is unenforceable by construction.
- **No role owned Part C**, and three security controls had no owner either; all four now do.
- **Nested delegation is unavailable** in this client; the Lead's assignments were dispatched from the primary thread. A client limitation, not a role gap.
- **Hygiene before any commit:** preserve-then-withdraw the index blob, quarantine the parked work at hunk level, and use path-scoped commits — an unscoped `git commit` publishes the index blob and the unreviewed implementation.
- **Counting discipline:** every number in a task note carries `measured` (command, interpreter, date, commit, spec blob, `git status --porcelain`) or `claimed by <role>` or `blocked (<code>)`. No `BLK-*`/`NT-*` code is ever joined with "passed"; skip counts state their composition; a spec citation is a heading plus a quoted sentence.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `T0`, `T1a` (two commits), `T1b-1`, `T2`, `T2b`, `T2c`, `T3`, `T4`, `T5`, `T6`, `T7`, `T8`, `T1b-2`, `T9` as scoped above, with the decisions as answered; read-only review continues; previews are shared as they land; the dependency-advisory consultation of OD-9 is authorised and no dated risk entry is created.
- **Not authorised:** default-branch integration, the `v2.3.0` branch or tag, any security exception (OD-8 grants none), any spec write outside `T1a`/`T1b-1`/`T1b-2`, the Part A §12 suite, implementing the parked `v1.13` amendment, any work under the `acpgen2` plan, and any signal to a process the console did not start.
- **Approval is requested on the plan, not on its open decisions:** Q1, Q2 and Q3 change what is written, so they are asked before the affected work starts.
