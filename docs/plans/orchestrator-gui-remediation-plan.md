# Proposed plan — orchestrator GUI remediation (revision v3, plan-review step)

| Key | Value |
| --- | --- |
| Revision | **v3 — supersedes v2**, which supersedes v1. v2: `sha256` `5aab134a26c1da51e1a7ec69c3432a9c7efa31378b319fef5211e8c6d5fee032`, **611** lines, commit `7d2f10f`; v1: `sha256` `375b2cad88bafed6c3c7a721077e65a573802e6b095f8a577aa7cf023b94ba48`, **433** lines, commit `04d0c09`. Both stay unedited in the git history. The delta is §0.1, **generated from the cell diff and not written by hand**; every finding the review step's ten re-rules raised is registered in §0.5 with its disposition. This revision's own three pin figures are printed at the end of §0.1, because a text cannot carry its own digest (`PR-SS-06`, `PR-TL-01`). |
| Status | **Proposed plan, prepared read-only by the plan-review step, third attempt. It is not approved and it authorises no work.** Ten independent re-rules of v2 (§7.5) returned `REJECT`, each on measured grounds; v3 answers the mechanical ones and records the rest in §0.5 rather than arguing them. Three consequences the console must see: **`OD-5` is withdrawn** — an `OD` may not carry plan approval (`PR-OD-01`, `PR-TL-02`, `AGENTS.md` "Planning") — so approval is the console's act and nothing else; **`SE-2` is not live** and its re-issue is a signature the delegate cannot give (`OD-10`, `PR-OD-02`); and **`AGENTS.md`'s pin-before-review rule is unmet at this commit** (`git diff 04d0c09..7d2f10f -- spec/` is empty), which is the one decision that changes the shape of the cycle (`OD-11`). |
| Parent plan | [`orchestrator-gui-reentry-plan.md`](orchestrator-gui-reentry-plan.md) revision **v8**, approved; its eight staged increments `I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7` implemented at `e3a06b0..edbadbd`. This document inherits v8's dispositions (§2.2 deferred, §2.3 refused, §2.5 French-only) **as written** and restates none of them. |
| Reviewed artefact | [`orchestrator-gui-reentry-implementation-review.md`](orchestrator-gui-reentry-implementation-review.md) — verdict `REJECT`: blocking `RV-01`, `RV-02`, `RV-03`; material `RV-04`…`RV-14`; advisory `RV-15`…`RV-21`. |
| Request | The operator request *"Orchestrator GUI — miroir lisible par un humain (français)"*, i.e. [`spec/orchestrator_gui.fr.md`](../../spec/orchestrator_gui.fr.md), whose **20** bullets are traced element by element in §2.5. Its header says the component spec was withdrawn at `bf2a923` and that `spec/acpgen_and_monitor.spec` governs; its last line says the `spec/monitoring.spec` GUI is not built. No element of the request is reopened here. |
| Base | v3 is written from `7d2f10f875e6d7cc79817c4d2676706c6999e886`, branch `task/acpgen-v2.3.0`, tree clean. Tree figures carry the commit; live-state figures carry an instant and no row pins one (§1.1). The cycle's before-values are measured at `04d0c0921c2478ccafea65604d3039a4075dbe9f` (v1) and its after-values at `7d2f10f` (v2 tip); **no cell says "measured at `04d0c09`" for a value that exists only at `7d2f10f`** (`PR-DOC-02`, `PR-TL-08`). |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `c607f6d626e31751b60258b11e8afd70fab909a69da2b7fd12f29e9b8ec4a3d0`, **3498** lines, `PINNED_COMMIT` `5668747`; blob and pin agree. **No content-bearing verdict binds at this blob** (§8.4, `SS10-01`); the record in force names `2df8299c…`/3304, four writes stale. |
| Consultations | **Twenty-one sessions in six waves**, every role `AGENTS.md` names: v1's eleven (wave 1 `team_lead` + `analyst`; wave 2 `spec_specialist`, `itso`, `product_designer`; wave 3 `architect`, `developer`, `dba_dwh_specialist`; wave 4 `tester`, `documentalist`, `operator_delegate`) and **ten re-rules at the plan-review step** (§7.5: wave 1 `team_lead`, `analyst`; wave 2 `spec_specialist`, `product_designer`, `tester`, `documentalist`; wave 3 `architect`, `developer`, `dba_dwh_specialist`, `operator_delegate`). Wave 1 `team_lead` + `analyst`; wave 2 `spec_specialist`, `itso`, `product_designer`; wave 3 `architect`, `developer`, `dba_dwh_specialist`; wave 4 `tester`, `documentalist`, `operator_delegate`. Each read `AGENTS.md` and its own `agents/<id>.md` before acting, read-only. **No required role unavailable, and no increment drew a no-impact finding** (§7.2, §7.3). The `team_lead` exposes no nested delegation tool; the primary thread dispatched the re-rules itself, which `AGENTS.md` names as the client-side fallback — a **client routing limit, not an unavailable role** (§7.2). The `itso` was **reused, not re-consulted**: no new security subject enters the text and its `WITHHELD` verdict is not one this step may lift (§7.2). Contributions: [`orchestrator-gui-remediation-contributions.md`](orchestrator-gui-remediation-contributions.md). |
| Decisions | **Plan approval is not an `OD`; `OD-5` is withdrawn** (`PR-OD-01`). Operator decisions: `OD-6` CPython `3.14.8` · `OD-7` the SQLite risk instrument, **signature reserved** · `OD-8` authorise `R-9`, **premise corrected** (it refuses an absent, truncated or renamed step set, never a fabricated one) · `OD-9` the store backup, **mode limb corrected** (no restrictive mode is reachable on this mount) · `OD-10` **re-issue `SE-2`** at the new blob, **signature reserved** · `OD-11` **the ordering**: write the authority before this plan is approved, or record the departure (§9). |
| Approval | **Owed, it binds one text, and the console gives it — no delegate may.** Approval binds the plan blob named in §0.1's closing block (`git rev-parse`, `sha256sum`, `wc -l`), printed by the submitting step and re-measured at approval by the `documentalist`. An edit to a cell an approval carries voids it until all three are re-recorded (`SS10-03`, `OPD10-01`). |
| Review mode | read-only. The step wrote nothing under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`; the guard set and the full suite were **re-run, not re-written**. Written: **this plan, its contributions record — which is also the review-phase gate record of `D-18` — and one `CHANGELOG.md` bullet.** |
| Language | Committed content is English (`AGENTS.md`, "Language"); §9's decisions are French, because the request is. |
| ID spaces | Five, each citation naming its document inline (§7.4): the review's `RV-*`; the parent's `TL8-*`…`ARC-R-*`; v1's `TL9-*`, `AN-R-01`…`-21`, `PD-R-*`, `SS9-*`, `ITSO-R-*`, `DEV9-*`, `DBA9-*`, `ARC9-*`, `TS10-*`, `DOC9-*`; **this revision's** `TL10-*`, `AN-R-22`…`-27`, `SS10-*`, `ITSO2-*`, `PD2-*`, `ARC10-*`, `DEV10-*`, `DBA10-*`, `TS11-*`, `DOC10-*`, `OPD10-*`; and this document's `D-01`…`D-19`, `F-1`…`F-5`, `AC-R01`…`AC-R30`. and **this revision's review step**, whose findings cite their document inline as `PR-TL-*`, `PR-AN-*`, `PR-SS-*`, `PR-PD-*`, `PR-TS-*`, `PR-DOC-*`, `PR-AR-*`, `PR-DV-*`, `PR-DB-*`, `PR-OD-*`. No id is re-minted. |

---

## 0. What revision v3 changes (v2 → v3)

### 0.1 The delta, cell by cell — v2 → v3

Generated from the cell diff of `git show 7d2f10f:docs/plans/orchestrator-gui-remediation-plan.md` against this file: rows split cell by cell (escaped pipes preserved), keyed on the first cell with numbered rows keyed by their section too, header and separator rows skipped, CRLF normalised. Each changed row names **the column that moved and the characters that moved in it** — a truncated row hides exactly what a reviewer needs. **Not written by hand**: v2 asserted its table complete while naming four of the fourteen changed acceptance rows, and three sessions measuring the same diff produced three different totals, which is what made the assertion worthless (`PR-TL-01`, `PR-DOC-01`, `PR-TS-01`).

| # | Cell | What changed | Class |
| --- | --- | --- | --- |
| 1 | `AC-R02` | col 3: …unittest test_orchestration_cli_errors` → …unittest test_orchestration_phase_migration test_orchest… | criterion |
| 2 | `AC-R04` | col 4: …`docs/orchestration.md:167`, `0` elsewhere — **two**, a… → …`docs/orchestration.md:167` — **two**; over the recursi… | criterion |
| 3 | `AC-R05` | col 2: `AC-33b`: a blocked cell cannot be softened → `AC-33b` (parent plan): a blocked cell cannot be softene… | criterion |
| 4 | `AC-R08` | col 5: one sentence, no partial change, the row intact, `INSERT… → **one `WorkflowError`** with the fixed sentence — never… | criterion |
| 5 | `AC-R09` | col 4: …`Ran 189`; parity `26 == 26` → …`Ran 189`; parity `26 == 26`; `DECLARED_HEADINGS` **8** | criterion |
| 6 | `AC-R18` | col 5: the prompt's rendered text **equals** `views`' rendering… → **(1)** one renderer per unit — `views.question_line(...… | criterion |
| 7 | `AC-R21` | col 3: …or_gui.fr.md`; §2.5's rows; `grep -n 'déclencher' spec/o… → …or_gui.fr.md`; §2.5's rows; the `:38` row's evidence cel… | criterion |
| 8 | `AC-R22` | col 3: the seed path; `git ls-files docs/design/demo/`; the two… → `git ls-files docs/design/demo/`; the one command of §4.… | criterion |
| 9 | `AC-R23` | col 2: `DBA10-01`: a register-only store acquires its guard → `DBA10-01`, `R-A-27`: a register-only store acquires its… | criterion |
| 10 | `AC-R24` | col 3: §3.17.1's table; `grep -c 'run_env' docs/tasks/orchestra… → §3.17.1's table; `grep -c 'attempts.result' docs/tasks/o… | criterion |
| 11 | `AC-R26` | col 5: the predicate names the tokens it forbids and the window… → the predicate names the forbidden vocabulary **without w… | criterion |
| 12 | `AC-R30` | row gains/loses a cell (7 → 8) | criterion |
| 13 | `AN-R-16` | col 3: …n open finding with an owner; no GUI byte moves (§2.3) → …n open finding with an owner, the `product_designer`, an… | owner |
| 14 | `AN-R-16` (tkinter keyboard reach)` | col 2: …ycle; recorded with an owner so it is not rediscovered. → …ycle; recorded with an owner, the `product_designer`, an… | owner |
| 15 | `Approval` | col 2: **Owed, and it binds one text.** Approval binds the plan… → **Owed, it binds one text, and the console gives it — no… | figure |
| 16 | `Base` | col 2: `04d0c0921c2478ccafea65604d3039a4075dbe9f`, branch `task… → v3 is written from `7d2f10f875e6d7cc79817c4d2676706c6999… | wording |
| 17 | `Consultations` | col 2: **Eleven sessions in four waves**, every role `AGENTS.md… → **Twenty-one sessions in six waves**, every role `AGENTS… | owner |
| 18 | `Decisions` | col 2: `OD-5` propose-and-approve the plan with its single auth… → **Plan approval is not an `OD`; `OD-5` is withdrawn** (`… | wording |
| 19 | `ID spaces` | col 2: …`…`F-5`, `AC-R01`…`AC-R30`. No id is re-minted. → …`…`F-5`, `AC-R01`…`AC-R30`. and **this revision's review… | wording |
| 20 | `P-2`** after `C3` | col 2: the same seed plus `docs/design/demo/lock_store.py`, whi… → `docs/design/demo/refused_register.py` (tracked, owned b… | figure |
| 21 | `R-1` | col 2: …one `Error:` line, exit `1` → …one `Error:` line, exit `1`; and the **refusal fixture*… | figure |
| 22 | `R-10` | col 2: …hen truncate, in one module both layouts call, so an int… → …hen truncate, in one module **both layouts and the agent… | wording |
| 23 | `R-2` | col 2: …e marker per endorsed row*, and **one** renderer entry p… → …e marker per endorsed row*, **one** renderer callable fr… | wording |
| 24 | `R-4` | col 2: …replaced and cannot recur*, and the two `docs/` carriers… → …replaced and cannot recur*, **the three** `docs/` carrie… | wording |
| 25 | `R-5` | col 2: …ld, the register's semantics, the consultation record an… → …ld, the register's semantics and its migration, the cons… | owner |
| 26 | `R-8` | col 2: …d predicate and six evasions → …d predicate and six evasions — **and the plan-change-con… | wording |
| 27 | `R-A-20` (amended)` | col 4: `### 11.3` → **`### 11.5`** — it sits at line `1147`, inside the sect… | figure |
| 28 | `R-A-34` | col 4: new Part A `## 21` → new Part A **`## 21. Security review record and the rele… | scope |
| 29 | `Review mode` | col 2: read-only. This step wrote nothing under `spec/`, `orche… → read-only. The step wrote nothing under `spec/`, `orches… | owner |
| 30 | `Revision` | col 2: **v2 — supersedes v1** (`sha256` `375b2cad88bafed6c3c7a7… → **v3 — supersedes v2**, which supersedes v1. v2: `sha256… | figure |
| 31 | `Status` | col 2: …epared read-only by the plan step, second attempt. It is… → …epared read-only by the plan-review step, third attempt.… | owner |
| 32 | `T-R4` | col 3: `docs/monitoring.md` **all four edit sets** (heading, th… → `docs/monitoring.md` **all five edit sets** (heading, th… | scope |
| 33 | `T-R5` | col 3: …pin.py` are `T-R5`'s alone; **both mirrors** are its pat… → …pin.py` are `T-R5`'s alone; the two mirror paths are nam… | scope |
| 34 | `T-R8` | col 3: …d **not** parallel to `T-R4` → …d **not** parallel to `T-R4`; plus the new `tests/test_p… | scope |
| 35 | `T-R9` | col 3: …_.py`/`views.py` slots, last → …_.py`/`views.py` slots, last; `completion(run_id, declar… | scope |
| 36 | `agents.command` | col 3: registry row → **until `prune_agents` or `drop run`** (`prune_dead_agen… | wording |
| 37 | `questions.answer`, `.answered_by` | col 2: clear, **no producer today** → clear, **no producer today**; a future writer is unmaske… | wording |
| 38 | `runs.request` | col 3: forever → **row until `drop run`** (`drop_run` deletes steps then… | wording |
| 39 | `steps.args` | col 3: forever → **row until `drop run`** | wording |
| 40 | `tokens.id` | col 3: `used` / expiry / `drop run` → **until `drop run` only** — `used` and `expires` are fla… | figure |
| 41 | `13` | col 4: **Deferred** as a page; the console lists them → **Deferred** as a page, with **no console substitute**;… | wording |
| 42 | `15` | col 4: **Deferred** → **Deferred** (no served surface) | wording |
| 43 | `16` | col 4: **Deferred**; its rule `R-OG-4.3` does not resolve → **Refused** — v8 §2.3 row 2 refuses API-key entry, repla… | owner |
| 44 | `17` | col 4: **Deferred** → **Deferred** (no served surface, and no provider quota i… | wording |
| 45 | `18` | col 4: **Deferred** → **Deferred** (no served surface) | wording |
| 46 | `20` | col 4: **Deferred** (no web surface; no local model served by t… → **Refused** — v8 §2.3 row 5 refuses Ollama controls, whi… | wording |
| 47 | `4` | col 4: **Refused** (no web interface in scope) → **Refused** (v8 §2.3 row 9: no route reaching a command) | wording |

**Added cells (116), grouped.** A row that did not exist has no before-value, so every key is named here grouped rather than one per line.

| Section | Cells | Count |
| --- | --- | --- |
| 0.5.1 The twelve traps v3 removes | `1`, `10`, `11`, `12`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9` | 12 |
| 7.5 The ten re-rules on v2 — the verdicts th | `1`, `10`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9` | 10 |
| named rows | `### 11.5`'s requirement ids`, `AC-R20a`, `AC-R20b`, `AC-R31`, `AC-R32`, `AC-R33`, `Approval phase`, `D1`, `ITSO`, `Keyword parity today`, `OD-10** *(ce plan)`, `OD-11** *(ce plan)`, `OD-6** *(plan v8)`, `OD-7** *(plan v8)`, `OD-8** *(plan v8)`, `OD-9** *(plan v8)`, `P-1`** after `C1`, `PR-AN-01`, `PR-AN-02`, `PR-AN-03`, `PR-DV-07`, `PR-DB-09`, `PR-AN-04`, `PR-DV-07`, `PR-AN-05`, `PR-AN-06`, `PR-AN-07`, `PR-PD-08`, `PR-SS-09`, `PR-AN-09`, `PR-AR-01`, `PR-AR-02`, `PR-DV-08`, `PR-AR-03`, `PR-AR-05`, `PR-AR-06`, `PR-AR-08`, `PR-AR-11`, `PR-AR-12`, `PR-DB-01`, `PR-DB-02`, `PR-DB-03`, `PR-DB-04`, `PR-DB-06`, `PR-DB-07`, `PR-DB-08`, `PR-DOC-03`, `PR-DOC-05`, `PR-DB-05`, `PR-DOC-06`, `PR-DOC-08`, `PR-DV-04`, `PR-DV-05`, `PR-DV-06`, `PR-DV-11`, `PR-OD-03`, `PR-OD-04`, `PR-OD-05`, `PR-OD-06`, `PR-OD-07`, `PR-PD-01`, `PR-PD-02`, `PR-DV-09`, `PR-PD-04`, `PR-PD-06`, `PR-TS-09`, `PR-PD-07`, `PR-DV-10`, `PR-SS-01`, `PR-DV-01`, `PR-TS-03`, `PR-SS-02`, `PR-DV-02`, `PR-TS-02`, `PR-AR-09`, `PR-SS-03`, `PR-SS-06`, `PR-SS-08`, `PR-TS-04`, `PR-SS-10`, `PR-TL-01`, `PR-DOC-01`, `PR-PD-05`, `PR-TS-01`, `PR-OD` (delta)`, `PR-TL-02`, `PR-OD-01`, `PR-TS-08`, `PR-TL-03`, `PR-SS-05`, `PR-TS-08`, `PR-TL-04`, `PR-TS-08`, `PR-TL-05`, `PR-DOC-09`, `PR-TS-12`, `PR-SS-07`, `PR-TL-06`, `PR-OD-02`, `PR-SS-04`, `PR-AR-04`, `PR-DOC-11`, `PR-TL-07`, `PR-SS-05`, `PR-TS-08`, `PR-TL-08`, `PR-DOC-02`, `PR-TS-10`, `PR-AN-08`, `PR-DOC-10`, `PR-TL-09`, `PR-OD-08`, `PR-TS-08`, `PR-TL-10`, `PR-DOC-04`, `PR-PD-03`, `PR-SS-11`, `PR-TS-09`, `PR-TS-05`, `PR-DV` (operand)`, `PR-TS-06`, `PR-TS-07`, `PR-AR-07`, `PR-TS-11`, `PR-TS-13`, `Plan v2, superseded`, `R-9`'s limit — a **fabricated** step set`, `R-A-27` (amended)`, `Review phase`, `SE-2`'s state`, `The `tokens` reaper, `VACUUM`, and `attempts.result`'s masking at write`, `The glue, recursively, including this plan`, `The missing operand`, `agents.workspace`, `.source`, `architecture / data / development`, `attempts.result`, `attempts.thread_id`, `.turn_id`, `design gate`, `documentation`, `runs.request_hash`, `sandboxes.base`, `.agent_id`, and the worktree files themselves`, `spec gate`, `transcripts `*.jsonl.N.gz` (rotation archives)` | 94 |

**Removed cells (7).**

| Section | Cells | Count |
| --- | --- | --- |
| named rows | `AC-R20`, `OD-5`, `OD-6`, `OD-7`, `OD-8`, `OD-9`, `P-1`** after `C2` | 7 |

**Census.** 47 cells changed in place, one row each above with the column that moved and the characters that moved in it; 116 added; 7 removed. Rows are keyed on their first cell (numbered rows also on their section), header and separator rows skipped, and **§0.1 is excluded from its own census on both sides** — the one exclusion, declared.

**What the additions are:** the new §0.5 register, §7.5's ten re-rules, §9's decision table, the two-instance gate record and four new acceptance rows. That is this step's output; the substance is §0.5.

**The three pin figures, and why only two are here.** A file cannot carry its own digest. The **commit** and the **line count** are stated; the **sha256** is recorded in this revision's commit message and in the contributions record, re-measured by the `documentalist` at approval — which is what `SS10-03` and `PR-SS-06` require, and what v2 promised to a later note without naming a section.

### 0.2 The four process defects that made v1 unapprovable

| Defect | What v1 did | What v2 does |
| --- | --- | --- |
| A revision with no delta | H1 read "revision v1" and no table said what had moved since the text the operator was shown; the operator's approval would have bound an unidentified text (`TL10-01`, `OPD10-01`) | §0.1, the Revision row, the Approval row and `AC-R19` |
| Decisions with no owner | five questions in §8.5, each with a recommendation, no `OD-*` minted, no delegate convened, so the run could only fail and wait (`TL10-02`) | `OD-5`…`OD-9` minted, answered in batch, recorded in §9, and `OD-7`'s signature explicitly reserved (`OPD10-03`) |
| A plan submitted over a refusal | the tester's `PLAN-REJECT` stood on the row set and the plan's §6.2 called the reconciliation "adopted"; the re-cut was never ruled (`TL10-03`) | wave 4 asked the `tester` to rule on the re-cut; it ruled `PLAN-REJECT` **stands** on `TS11-01`…`-12`, which §6.1 now pays; §6.3 makes the payment mechanical |
| Gates unpaid | v8 required three gate re-issues before approval; none was paid and no artefact records one (`TL10-04`, `SS10-01`) | §8.4 names one artefact with one path and its declarants, and `AC-R20` measures it |

### 0.3 Why this is still a new document and not a revision v9 of the parent

Unchanged from v1 §0.1, and restated because it is the reason this file exists: editing the approved plan in place is the defect being remediated (`RV-12`), and the remediation is a material revision of scope. The approved text stays as approved; the remediation is a new document beside it — `orchestrator-gui-plan.md` → `orchestrator-gui-reentry-plan.md` → this, now at its second revision.

### 0.4 Inherited, reopened, not re-posed

| Category | Disposition |
| --- | --- |
| v8 §2.2's five deferrals (`I2b`, `I4`, `I5`, `I8`, the hub answer route) | **Inherited as written**; no increment here touches them. |
| v8 §2.3's nineteen refusals | **Inherited**; §2.4 names the two a remediation increment could drift into. |
| v8 §2.5's four French-only rows | **Inherited**; two were open and v1 repaired them (`AN-R-13`), and this revision adds `AN-R-26` (the absent script) to the same set. |
| `AD-01`, `AD-02` | **Inherited in full**, with the reopen bars v1 dropped (`ARC10-R-03`). |
| `OD-1`, `OD-3`, `OD-4` | **Not re-posed**; §9 says so element by element. |
| v1's diagnosis and its §6.1 rows | **Kept**; four rows re-cut (`AC-R04`, `-05`, `-14`, `-16`), fourteen added (`AC-R17`…`-30`), the increments and the previews restated, each change in §0.1. |

### 0.5 What the review step found — twelve traps, and the register

Ten sessions re-ruled on v2 in three waves and **all ten returned `REJECT`** (§7.5). Twelve of their findings are traps that would have survived into the pinned authority, into the operator's decision list, or into a landing that looked green. Each is fixed in v3; the full register, including the findings left open with an owner, is §0.5.2.

#### 0.5.1 The twelve traps v3 removes

| # | Trap in v2 | What v2 says | What is true | Fixed where |
| --- | --- | --- | --- | --- |
| 1 | The three `## 21` texts cannot be pinned | §3.2: "each clause carries **exactly one** RFC 2119 keyword" | §3.2.1's printed texts carry **12** keywords for 3 items (`6/3/3`); the write reads **38 keywords / 34 items** and reddens `test_no_uppercase_keyword_lives_outside_a_requirement_item` | §3.2.1 rewritten one keyword each; rule `W-1` stated |
| 2 | The block arithmetic is wrong twice | §3.1 puts `R-A-20` in `### 11.3`; §3.8 says `### 11.5` "grows by four"; `AC-R09` says `7 → 11` | `R-A-20` is at authority line **1147**, **inside `### 11.5`** (`1138–1236`, 7 ids); three mints land there, so `### 11.5` goes **7 → 10**; the new `## 21` carries **5** | §3.1, §3.8, `AC-R09` |
| 3 | The `## 21` title is never printed | §3.5 claims the heading sits outside the eight security locators, "measured delta `[]`" | the claim is conditional on a title v2 never prints: `## 21. Guardrails …` and `## 21. Run entry phase …` each mint a **stray** locator | §3.1 and §3.5 print the title and the forbidden prefixes |
| 4 | The security-set contradiction | §3.5 adopts the **content** reading (the new section is inside the security set) while §3.8 and `AC-R09` pin "`DECLARED_HEADINGS` unmoved" | both cannot hold: if the section is inside the set, its locator joins `DECLARED_HEADINGS` (**8 → 9**) in the same blob | §3.5, §3.8, `AC-R09` |
| 5 | `SE-2` described as live when it has expired | §3.5: "the cycle records it as an **operator-accepted event**" | `SE-2` is a six-field record with a UTC expiry and an earlier event; by v2's own reading that event fired at the first write under the file after it was issued (`24ccdaf`), so the acceptance reads `EXPIRED — re-decision required`, and nothing in `tests/` measures its state | §3.5; `OD-10` in §9 |
| 6 | Plan approval cast as a delegate-answered `OD` | `OD-5`'s option 1 is "**recommandée**" and the delegate adopted it | `agents/team_lead.md` rule 6 auto-resolves an endorsed recommended option, so **no human would approve anything**, against `AGENTS.md` "Planning"; and the delegate's own profile limits it to the *endorsed* recommendation, which named no endorser | `OD-5` withdrawn; §7.5, §9 |
| 7 | The register's mechanism is pinned in no clause | §3.4 states the per-object presence read; `D-01` amends `R-A-20`, `-24`, `-32` only | `R-A-27` is the creation clause and v2 leaves it untouched, so `AC-R23` measures behaviour **no requirement states**; worse, the naive reading of "per object" makes a register-only store **unopenable** | `R-A-27` becomes the **fourth amendment**; the partial-register refusal stays a **tables-only** predicate (§3.4) |
| 8 | The erasure guard covers only `INSERT` | §3.4: a `BEFORE INSERT` trigger is "the invariant of record" | `R-A-40` replaces by **deleting**; a `BEFORE DELETE` guard breaks `drop run` (`IntegrityError`, run left behind). The trigger is a **backstop**; the contract is one `WorkflowError` raised before any delete | §3.4, `R-A-39` |
| 9 | `AC-R02`'s operand does not exist | `AC-R02` cites `tests/test_orchestration_cli_errors` as a **green** guard | the module is absent and no test asserts a locked-store refusal; a missing operand is what `D-09` forbids | `AC-R02` |
| 10 | `AC-R04` reddened by the plan itself | `AC-R04` expects `0` on "every tracked `docs/**/*.md`" | non-recursively **two**; recursively **three** — the third is **this plan's own heading at line 278**, quoting a section number in inline code, outside any fence | §3.5's heading reworded; `AC-R04`'s predicate made code-span-aware with a stated universe |
| 11 | Neither preview runnable as printed | §4.1: `python -m orchestration questions RUN_ID` "from a Windows-absolute workspace" | `main()` pins `workspace = Path.cwd()`, refuses unless `<cwd>/AGENTS.md` is a file, and opens `<cwd>/.acp-orchestrator`: the seeded root **refuses**, the repository root opens the **live store** that `OD-9` exists to protect. `P-2` is impossible twice over: a held lock kills the console at the open, and `start` needs an agent backend absent on this host | §4.1 rebuilt around one tracked fixture; `AC-R22` staged |
| 12 | The delta table's own check is false | §0.1's check: "the id set of this table equals the set of cells the diff actually changes, `0` unexplained" | measured: 14–15 of the 16 pre-existing `AC-R` rows changed and **four** were named; three sessions produced **three different totals**, which is itself the finding | §0.1 generated; `AC-R31` gives the census a bearer |

#### 0.5.2 The register — every finding, its disposition, its owner

`fixed` = the cell is changed in v3; `open` = recorded, with the role that must close it and the cell it changes. No finding is dropped, and none is called paid that is not.

| Finding | What it decides | Disposition |
| --- | --- | --- |
| `PR-TL-01`, `PR-DOC-01`, `PR-PD-05`, `PR-TS-01`, `PR-OD` (delta) | the delta table names 4 of 14–15 changed acceptance rows | **fixed** — §0.1 generated over the real diff; `AC-R31` makes it mechanical |
| `PR-TL-02`, `PR-OD-01`, `PR-TS-08` | approval cast as an `OD`, self-resolving | **fixed** — `OD-5` withdrawn; §9 recut; `D-21` stated |
| `PR-TL-03`, `PR-SS-05`, `PR-TS-08` | the fold is deferred past submission | **operator's** — `OD-11`, with both lawful orderings costed |
| `PR-TL-04`, `PR-TS-08` | approval sought over a live `PLAN-REJECT` | **open** — the tester re-ruled and the refusal **stands**; §8.4 records it as open, not passed |
| `PR-TL-05`, `PR-DOC-09`, `PR-TS-12`, `PR-SS-07` | four bare foreign-id citations; two mis-citations | **fixed** — the four citations name their document; `SS10-R-10` and the `SS10-02` attribution corrected |
| `PR-TL-06`, `PR-OD-02`, `PR-SS-04`, `PR-AR-04`, `PR-DOC-11` | the sixth operator act (`SE-2`) is unnamed and already expired | **fixed in shape, operator's in substance** — §3.5 rewritten, `OD-10` minted, signature reserved |
| `PR-TL-07`, `PR-SS-05`, `PR-TS-08` | the inversion is understated | **fixed** — §4 states five clause-bearing code increments land before the write |
| `PR-TL-08`, `PR-DOC-02`, `PR-TS-10`, `PR-AN-08`, `PR-DOC-10` | stale base, "measured at 04d0c09" ×23, eleven vs twelve units | **fixed** — Base row, the two-instant rule in §0.1, §2.1 |
| `PR-TL-09`, `PR-OD-08`, `PR-TS-08` | no delivery path at all | **fixed** — §5's delivery paragraph: fetch, merge, `--no-ff`, push, verify, version branch |
| `PR-TL-10`, `PR-DOC-04`, `PR-PD-03`, `PR-SS-11`, `PR-TS-09` | the gate record exists only as a promise | **fixed** — `D-18` now has **two instances**; the review-phase one **is the contributions record** written at this step |
| `PR-AN-01` | the promised outcome is inexact in three ways | **fixed** — §2.5's closing paragraph rewritten, and §9 carries the French "no web surface" sentence |
| `PR-AN-02`, `PR-AN-03`, `PR-DV-07`, `PR-DB-09` | neither preview runs; no task owns the seed | **fixed** — §4.1 rebuilt: one tracked fixture, one command, the `AGENTS.md` sentinel stated, the repository root forbidden; `AC-R22` staged |
| `PR-AN-04`, `PR-DV-07` | `P-2` is unbuildable | **fixed** — `P-2` withdrawn as a person preview and replaced by the `RAISE(ABORT)` fixture that reproduces `AC-R01`'s baseline |
| `PR-AN-05` | `AC-R21`'s operand is self-referential | **fixed** — the plan is out of the operand; an index form over §2.5's own row |
| `PR-AN-06` | the `:38` substitute overstates its evidence | **fixed** — the backend precondition named |
| `PR-AN-07`, `PR-PD-08`, `PR-SS-09` | three censuses of the request's non-ASCII characters | **fixed** — `202` characters, **14** distinct code points, `â` and `ù` added |
| `PR-AN-09` | `P-1`'s expected pair is `C5`'s outcome | **fixed** — the pair arrives at `C5`; `P-1` expects the shipped `(79, 18)` |
| `PR-PD-01` | `R-4`'s "none" impact is false; three increments carry no design gate | **fixed** — §7.3 recut on one predicate; `R-4` is **narrow** with a design gate; `docs/monitoring.md:114` added to its scope |
| `PR-PD-02`, `PR-DV-09` | `AC-R18`'s "byte for byte" asks the prompt to contradict itself | **fixed** — five limbs, including the negative one (the prompt carries no closing pair) |
| `PR-PD-04` | three request elements mishandled | **fixed** — row 16 is a **refusal** (v8 §2.3 row 2), rows 15/17/18/20 get reasons and substitutes, row 13's substitute corrected and its edit half refused |
| `PR-PD-06`, `PR-TS-09` | `AC-R05`'s "31 other blocked rows" measures nothing | **fixed** — measured operands: 6 subjects, 10 blocked cells, 4 non-subject cells, 3 disclaimer lines |
| `PR-PD-07`, `PR-DV-10` | four non-ASCII console literals, two of them unpinned | **fixed** — `R-10` owes the four literals and one ASCII/width assertion |
| `PR-DOC-03` | the note has no revision plan and pins a live count | **fixed** — `D-20` |
| `PR-DOC-05`, `PR-DB-05` | the at-rest inventory is wrong in four rows and misses six corpora | **fixed** — §3.17.1 recut; `attempts.result` added, unmasked |
| `PR-DOC-06` | `AC-R04`'s universe and third predicate | **fixed** — code-span-aware, universe named, contributions records exempt |
| `PR-DOC-08` | "both mirrors" names nothing | **fixed** — the two paths named |
| `PR-SS-01`, `PR-DV-01`, `PR-TS-03` | the printed texts break the parity test | **fixed** — rewritten, `W-1` stated, `AC-R30` gains the limb |
| `PR-SS-02`, `PR-DV-02`, `PR-TS-02`, `PR-AR-09` | block arithmetic and `R-A-20`'s Section cell | **fixed** — `### 11.5` `7 → 10`, `## 21` `5`, `AC-R09` recut |
| `PR-SS-03` | the `## 21` title is never printed | **fixed** — printed with its forbidden prefixes |
| `PR-SS-06` | the plan will not state its own pin figures | **fixed** — §0.1's closing block |
| `PR-SS-08`, `PR-TS-04` | "pinned by a hash row" with no hash row | **restr** — the claim is struck: the eight other texts are printed and hashed at `C1`, before code, and `ITSO2-04` is recorded **partially paid** |
| `PR-SS-10` | `AC-R17`'s "1 unmappable character" limb cannot fail | **fixed** — the fallback reads `?` and the count stays `0` |
| `PR-TS-05`, `PR-DV` (operand) | `AC-R02`'s module is absent | **fixed** — operand replaced with two existing suites plus a new locked-store case |
| `PR-TS-06` | `AC-R04` reddened by this plan's own heading | **fixed** — heading reworded; predicate code-span-aware |
| `PR-TS-07`, `PR-AR-07` | `R-3` mints the first stored object while the crash row is withheld | **fixed in part, open in part** — `AC-R23` gains the `set_trace_callback` limb; §8.3 records that `R-3` enlarges the class's reachability and the poison payload runs against a post-`R-3` store as note evidence |
| `PR-TS-11` | `AC-R26` collides with a shipped assertion | **fixed** — the forbidden token is named without its literal |
| `PR-TS-13` | seven rows have no bearer | **fixed** — `AC-R31` is the bearer for the plan-change control; the rest are labelled **reading** |
| `PR-AR-01` | `D-16`'s site count is wrong | **fixed** — one print site, three determinations, the achat reader named |
| `PR-AR-02`, `PR-DV-08` | `AD-05` minted twice for two subjects | **fixed** — `AD-05` keeps one subject; the withdrawn pragma becomes `AD-06` |
| `PR-AR-03` | §2.4 says `R-A-41` is refused while §3.1 mints it | **fixed** — §2.4 names `R-A-22` and no id §3.1 mints |
| `PR-AR-05` | `R-9` cites no norm | **fixed** — §11.1 named; `R-9` repairs an implementation, it does not amend |
| `PR-AR-06` | set equality admits a fabricated step set | **fixed** — the predicate compares the ordered `(ordinal, name)` sequence, and the limit is stated in `R-9`, `OD-8` and §8.1 |
| `PR-AR-08` | the renderer's signature keeps a `Store` | **fixed** — plain rows and a run id; asserted by signature, not by `grep` |
| `PR-AR-11`, `PR-AR-12` | the `AD-01` quote drops a clause; `AC-R14`'s limb | **fixed** — the fourth clause quoted; the `deliver` count is the discriminating figure |
| `PR-DV-04` | the shaped secret reaches the agent prompt | **fixed** — `orchestration/backends.py` joins `R-10` |
| `PR-DV-05` | `completion()` cannot import `AGENT_STEPS` without a cycle | **fixed** — `completion(run_id, declared)`; `__main__.py` supplies the tuple |
| `PR-DV-06` | `AC-R08`'s plant premise is false | **fixed** — the plant is restated: the trigger **does** refuse a guarded upsert, so the code-side refusal is observable with the trigger dropped |
| `PR-DV-11` | four buildability traps inside paid items | **fixed** — the fold maps only code points above 126; the `:209` red is owned by `R-10`; the seam is asserted by identity; `R-6b`'s closed slot is sequenced after `T-R8` |
| `PR-DB-01` | `AC-R23`'s fixture is self-referential | **fixed** — a pre-guard population with a non-vacuity floor |
| `PR-DB-02`, `PR-DB-03` | the per-object read is unbuildable as worded and unpinned | **fixed** — `R-A-27` amended; object set vs tables-only refusal separated |
| `PR-DB-04` | `R-A-39`'s predicate and the trigger's scope | **fixed** — whole-key read before any delete, trigger as backstop |
| `PR-DB-06` | `OD-9` names an unsatisfiable mode and the wrong moment | **fixed in text, operator's in substance** — digest plus `quick_check`, destination choice, the first open of **any** verb |
| `PR-DB-07` | the fingerprint lands nowhere this cycle | **fixed** — demoted to a note; its enforceable half folded into `R-A-27` |
| `PR-DB-08` | `R-A-37` needs its enforcement named | **fixed** — the guard named, the linkability rationale stated |
| `PR-OD-03` | `OD-7`'s instrument has no fields and no expiry | **fixed in text, signature reserved** — seven fields in §9 |
| `PR-OD-04` | no `OD` names its endorser | **fixed** — every row names it or is posed unmarked |
| `PR-OD-05` | `OD-5`/`OD-9` authorise a different set than the plan executes | **fixed** — the scope columns name the tracked seed, the test module and the preview workspace |
| `PR-OD-06` | the mandated `OD` follow-up report is missing | **open** — owed by the `team_lead` at the cycle's end, and `AC-R33` measures it |
| `PR-OD-07` | `OD` ids collide across documents | **fixed** — every `OD` row names its owning plan |

---

## 1. Measurements this plan rests on

### 1.1 The two conventions, and the figures

- **Tree figures** are reproducible from a git object and carry the commit; **live-state figures** carry a probe and a UTC instant, never a commit, and **no acceptance row may pin one** (v8 `IT-N28`, `TS-R-34`, and `TS11-07` here).

| Measurement | Command | Value |
| --- | --- | --- |
| Base | `git rev-parse HEAD` | `04d0c0921c24…` |
| Plan v1, superseded | `git show 04d0c09:docs/plans/orchestrator-gui-remediation-plan.md \| sha256sum`; `\| wc -l` | `375b2cad…ba48`; `433` |
| Plan v2, superseded | `git show 7d2f10f:docs/plans/orchestrator-gui-remediation-plan.md \| sha256sum`; `\| wc -l` | `5aab134a…2032`; `611` |
| Authority blob, count | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | `c607f6d6…a3d0`; `3498` |
| Pin agrees | `grep PINNED_COMMIT tests/test_spec_blob_pin.py` | `5668747` |
| Guard set | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 189`, `OK`; re-run by the primary thread at `04d0c09` and independently by the `developer` and the `tester` |
| Guard set, per module | same, per module | `28/12/46/28/21/54` (v1's figure, reproduced) |
| Questions suite | `… -m unittest test_orchestration_questions` | `Ran 40`, `OK` (the `developer`) |
| Withdrawn path absent | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec` | `0` |
| Store mode | `stat -c '%a' .acp-orchestrator/state.sqlite3` | `777` (the `operator_delegate`, this step) |
| Runtime | `python -c "import sys,sqlite3"` | CPython `3.14.7`, SQLite `3.50.4`, OpenSSL `3.5.7` (the `itso`) |
| The nine-in-one check | `grep -c 'R-A-3[4-9]\|R-A-4[0-9]' spec/acpgen_and_monitor.spec` | `0` — every id this write mints is free |
| The glue, re-measured | `grep -cE '^#{2,3} .*#{2,}' docs/*.md` | `1` in `docs/monitoring.md`, `1` in `docs/orchestration.md`, `0` elsewhere — **two**, not the `4` v1's `AC-R04` claimed (`DOC10-04`) |
| The glue, recursively, including this plan | `grep -cE '^#{2,3} .*#{2,}' docs/plans/orchestrator-gui-remediation-plan.md` | `1` — **this plan's own heading**, quoting a section number in inline code; the reason `AC-R04`'s predicate is code-span-aware (`PR-TS-06`, `PR-DV-03`) |
| Keyword parity today | `KEYWORD_RE` over the authority, against `REQUIREMENT_RE` | `26 == 26`; the three texts v2 printed carry `12` for `3` items, so the write would read `38 / 34` (`PR-SS-01`) |
| `### 11.5`'s requirement ids | `grep -nE '^#{2,3} |^\\*\\*R-A-[0-9]{2} \\(` over lines 1100–1240 | the section spans `1138–1236` and carries **7** ids (`R-A-20,-21,-23,-24,-25,-26,-27`); `R-A-20` sits at `1147`, **inside it** (`PR-TS-02`) |
| The missing operand | `ls tests/ \| grep -c test_orchestration_cli_errors` | `0` — the module `AC-R02` cites does not exist (`PR-TS-05`) |
| Request bullets | `grep -c '^- ' spec/orchestrator_gui.fr.md` | `20` (`TS11-12`) |
| Four writes since the verdict in force | `git log --oneline -- spec/acpgen_and_monitor.spec` | `59de1d0e…`/3406, `cd6c25ba…`/3486, `c4755aeb…`/3491, `c607f6d6…`/3498 |

### 1.2 The review's findings, reproduced here rather than taken on report

Unchanged from v1 §1.2: each probe used a temporary root and the live store was never written. Two corrections, both from this revision's sessions, are recorded in §8.2 rather than restated here: the `RV-05` CRLF premise and the `RV-18` reachable breach. A third is new: `RV-08`'s reproduction is at **question-set level**, not at option level (`TS11-14`).

---

## 2. Scope — the remediation cycle

### 2.1 What the cycle is

**One authority write carrying twelve texts, eleven increments delivered as twelve commits that correct code and documentation, one change-control record, one guard, and one conditional delivery precondition now authorised.** (`R-5` occupies two commits, `C8` the text and `C9` the re-pin, so the units are eleven and the commits twelve — `PR-TS-10`.) All on `task/acpgen-v2.3.0`, sequenced so each path has one writer at a time. Nothing here lands a surface, opens a listener, adds a route, mints a token, or changes a v8 scope disposition.

### 2.2 Dispositions, finding by finding

`C` corrected by an increment here · `W` carried by the authority write · `O` the operator's · `G` guard only · `X` refused, with the rule. Rows whose disposition moved in v2 are marked **(v2)**.

| Finding | What it is | Disposition |
| --- | --- | --- |
| `RV-01` | the block is lost when the register write fails | **(v2) C only**: one sentence added to `R-A-20`'s `*Check:*` plus `R-1`'s code; `R-A-42` is never minted (`SS10`, `OPD10-02`) |
| `RV-02` | two run-on headings | **C**, and the review's direction corrected: **remove** the glued prefix, do not split (`DOC9-R-01`, re-measured `2` files) |
| `RV-03` | the security gate is `WITHHELD` | **O**, reframed: **fifteen** identifiers in scope, and **(v2)** the KEV limb is a coverage-and-currency lookup, not an operator act (`ITSO2-02`) ⇒ §9 `OD-6`, `OD-7` |
| `RV-04` | the clause forces 98 columns into a one-line class | **W**, pair frozen in §3.3 |
| `RV-05` | the artefact method cannot pass here | **C** (row method) + **W** (one sentence in `R-A-24`'s own `*Check:*`). Premise refuted: the CRLF is win32 newline translation (`TL9-R-06`, `TS10-R-05`) |
| `RV-06` | `R-A-32`'s check is self-referential | **W** (`SS9-R-03`), and `AC-30`'s limb **re-cut** to the two assertions that already ship (`TS10-R-20`) |
| `RV-07` | two markers on one row | **C**+**W**: print-side immunity (`DEV9-R-03`), `R-A-24`'s limb |
| `RV-08` / `RV-10` / `RV-11` | register merges instead of replacing; a superseded attempt prints; a re-record erases an answer | **C**+**W**: `R-A-40`, `R-A-41`, `R-A-39`; **(v2)** `RV-08` reproduces at **question-set** level, not option level (`TS11-14`) |
| `RV-09` | the conformance guard is three words | **C**: the row-scoped predicate and six evasions (`PD2-04`), `AC-R05` |
| `RV-12` | five plan cells edited after approval | **C**, its own increment (`DOC9-R-03`), and **(v2)** its check passes to the `tester` while the table stays the `documentalist`'s (`TL10-05`) |
| `RV-13` / `RV-14` | `audit.token_prefix` unbounded; the at-rest inventory incomplete | **C**+**W**: `R-A-37`, `R-A-38`, and **(v2)** the inventory carries **lifetimes** and whether the bytes survive the row (`DBA10-02`, `DOC10-05`) |
| `RV-15`…`RV-21` | advisory | **C** in the note's revision; `RV-17` closes by deleting `_wrap` (`ARC9-R-07`) |
| `AN-R-12`, `-13` | refusals stated inconsistently; two §2.5 rows open | **C** in `R-7`'s doc set |
| `AN-R-14` | the block prints `?` for French accents | **(v2) C**: the fold table `F-5` and its row `AC-R17`; it is no longer an operator question (`PD2-01`, `SS10-02`) |
| `AN-R-16` | the tkinter panes are unreachable by keyboard | **G**: an open finding with an owner, the `product_designer`, and a reopen condition — a cycle that touches the tkinter pane set (`PR-PD-04`); no GUI byte moves (§2.3) |
| `AN-R-26` | the mirrors cite `./host_bridge/agent_clis_setup.sh`, absent from the tree | **(v2) C**: reworded as a host-side prerequisite in both mirrors, owned by `R-5` (`DOC10-08`) |
| `PD-R-53`, `-55`, `-56`, `PD2-01`…`-04` | the closing pair, marker immunity, the ordinal rule, the character rule, the prompt pipeline, the widened guard | **W**+**C**: §3.3, `R-10`, `R-2`, `R-6a`, `R-6b`, `R-8` |
| `PD-R-54`, `TL9-R-01`, `TL10-04`, `SS10-01` | gates required and never paid, and no blob-bound record | **(v2) C**: one artefact, one path, four declarants (§8.4), `AC-R20` |
| `PD-R-57`, `TS10-R-14` | the guard admits four of six evasions | **C**, row `AC-R05` |
| `PD-R-58`, `-59` | unshaped secrets in a question; a marker-only row | `-58` **C** (a disclosure row); `-59` **G** with an owner |
| `SS9-R-01`…`-05`, `-09`, `-11`, `SS10-*` | the write's clause set, placement, `SE-2` reading, the plan's own change control | **W**: §3.1–§3.5, §3.18 |
| `SS9-R-06` | four gate re-issues are **unrecorded**, not three | **C** (§8.4) + **W**: `R-A-34` makes a record the condition of a verdict |
| `SS9-R-12`…`-15`, `DOC9-R-10`, `DOC9-R-11` | stale anchors, a missing changelog entry, a stale release document, an index contradicting its page | **C**, `R-7` |
| `ITSO-R-01`…`-14`, `ITSO2-01`…`-09` | fifteen identifiers, the in-range census that does not reconcile, the DoS, the store as enabling precondition, the stale release blob, three of thirteen distributions evidenced | **O**: `OD-6`, `OD-7`; **C**: the census table, `R-A-34`'s record, the release document's four pairs; **W**: `R-A-34`…`-36` |
| `DEV9-R-01`…`-10`, `DEV10-01`…`-10` | the fix's shape, the single renderer, the shared pipeline, the trigger conflict, the fixtures, the commit boundaries | **C**+**W**: §3.3–§3.7, §4, §5 |
| `DBA9-R-01`…`-12`, `DBA10-01`…`-08` | options-before-questions forced by `NO ACTION`; the per-object presence read; the erased-answer plant; the fingerprint; the backup | **C**+**W**: §3.4, §3.10, §3.17, `R-3` |
| `ARC9-R-01`…`-12`, `ARC10-R-01`…`-09` | the verb may never be documented read-only; the inherited records; completion inferred from absence; the fold's module boundary | **C**+`O` (`OD-8`): §3.6, §3.16, `R-9`, `R-10` |
| `ARC9-R-08` | a poisoned store kills the console | **contested** ⇒ §8.3; no increment claims to contain the class |
| `ARC9-R-09` | the stamp is not a recognition; three of ten names guarded | **G**, repair named and sequenced behind `I9` |
| `ARC9-R-11` | one-writer slots consumed | **C**: §5's re-declaration, plus the stated spec-first inversion |
| `TS10-R-01`…`-20`, `TS11-01`…`-14` | re-cut rows, refused rows, deterministic substitutes, the fourteen new rows' shape | **C**: §6.1 adopts the set; §6.2 names the thirteen reconciliations |
| `TL10-01`…`-06`, `OPD10-01`…`-05`, `DOC10-01`…`-08` | the plan's own change control, the OD batch, the note, the mirrors, the release document | **C**: §0.1, §3.18, §7, §9 |

### 2.3 What no increment closes, and the one plausible-but-refused drift

| Gap | Why it stays open |
| --- | --- |
| The `777` store, the inert `chmod`, the at-rest residue | `I9`'s scope, `OD-4`'s reservation. Under `ITSO-R-03` a store only the operator's account can write removes the enabling precondition of twelve identifiers, so `I9` is a security control, not housekeeping. `OD-9` adds a verified backup of the live store **before** the first increment's first open, because that open rewrites the file (`DBA10-08`). |
| Fifteen in-range advisories, one Critical | `OD-6`, `OD-7`; no role can lift them and nothing here claims to. |
| KEV, GitHub advisories, PSF `www` | **Partly refuted this revision**: a dated KEV consultation exists (`docs/dependency-advisories.md:39`, `catalogVersion 2026.12.04`, `2026-12-05T23:41:37Z`), so the gap is **coverage and currency** — the interpreter and SQLite identifiers were never looked up — not a refused source (`ITSO2-02`). Under `R-A-34` the verdict stays `WITHHELD` until that lookup is recorded or an acceptance names the gap. |
| `SE-2`'s two readings | §3.5, **(v2)**: the content reading is adopted and `SE-2` (b) fires; the clarification is owed at the landing that re-issues `SE-2`. |
| `ARC9-R-08`'s class | §8.3: two independent sessions disagree on payload and mitigation; neither is discarded. |
| `AN-R-16` (tkinter keyboard reach) | Out: no GUI byte moves in this cycle; recorded with an owner, the `product_designer`, and a reopen condition, so it is not rediscovered (`PR-PD-04`). |
| `R-9`'s limit — a **fabricated** step set | Out of `R-9`'s reach and named in its own text: it refuses an absent, truncated or renamed set, never one a writer re-creates `passed`. That writer needs write access to a `777` store, so it is `I9`'s (`PR-AR-06`). |
| `SE-2`'s state | `EXPIRED — re-decision required` under the content reading v2 adopts (§3.5); the re-issue is `OD-10`, not an increment. |
| The `tokens` reaper, `VACUUM`, and `attempts.result`'s masking at write | Three retention decisions nobody has put to the operator: a used or expired token row is retained until `drop run`; `VACUUM` is the only act that clears the residue and irreversibly moves the digest; `attempts.result` is written unmasked and re-masked only on read (`PR-DB-05`). Recorded in §3.17.1 and owed as decisions, not assumed by an increment. |

**§2.4 — the two v8 refusals a remediation increment could drift into**, named with the row that would drift: a **read-contract clause** (v8 §2.3 rows 4 and 14; `ARC-R-02` — the read contract's carrier `R-A-22` is still held and is asserted absent, which is why **no id minted here is a read-contract clause**, `PR-AR-03`); and **a second route enumeration or a served renderer** (row 19, `ARC-R-03` — nothing in this cycle restates the eight paths outside `spec/`, `ARC10-R-08`; §2.5's single `/api/hub/*` string is a **citation of the request's element**, not a second enumeration).

### 2.5 The request, element by element

The mirror `spec/orchestrator_gui.fr.md` carries **exactly 20** top-level bullets (`grep -c '^- '`). Dispositions are the tree's, not the mirror's: `spec/acpgen_and_monitor.spec` places "a web interface, and any interface other than the L5 local desktop monitoring GUI" **out of scope**, measured at the authority's out-of-scope block, and `git ls-files | grep -c orchweb` reads `0`. No `R-OG-*` id exists in the authority (`grep -c 'R-OG'` → `0`), so the mirror's citation of `R-OG-4.3` resolves to nothing (`AN-R-13`).

| # | Line | Element | Disposition | Evidence or substitute |
| --- | --- | --- | --- | --- |
| 1 | 17 | the `orchestration` console and its verbs | **Shipped** | `python -m orchestration --help` lists `create … agent-monitoring`; Part A `## 20` |
| 2 | 22 | `start --no-stdin` never reads stdin | **Shipped, with a blocking defect** | `RV-01`; repaired by `R-1` |
| 3 | 29 | `--phase {dev,prod}`, fixed at creation | **Shipped** | `tests/test_orchestration_phase.py`, `…_phase_migration.py` |
| 4 | 38 | trigger a flow on a `.spec`/`.md` **from the GUI**, French or English | **Refused** (v8 §2.3 row 9: no route reaching a command) | Substitute, shipped: `orchestration create` then `start FILE`, **which needs an agent backend on `PATH`** — absent under this repository's documented interpreter on this host (`PR-AN-06`); the mirror's own header says the component was withdrawn |
| 5 | 42 | `achat runs list`/`status`/`show`/`transcript` | **Shipped** | Part C, `spec/monitoring.spec` |
| 6 | 44 | token-guarded `stop`/`resume`/`retry` | **Shipped** | the same |
| 7 | 47 | `achat rotate-transcripts` | **Shipped** | the same |
| 8 | 49 | `achat monitor`, tkinter, one modal mutant action | **Shipped**, with `AN-R-16` open | `tests/test_achat_gui_headless.py` |
| 9 | 52 | MCP stdio JSON-RPC, read-only tools | **Shipped** | `tests/test_achat_mcp.py` |
| 10 | 55 | "Olloma" Docker traffic inspection | **Refused** — a second control spends the single mutant action | recorded in the note |
| 11 | 61 | run list, one-second refresh, live transcript viewer, redacted | **Deferred** (web page) / **delivered on the console** | `transcripts.redact`; `R-7`'s census |
| 12 | 64 | the pending questions page | **Delivered with blocking defects** on the console, **deferred** as a page | `RV-01`, `RV-07`, `RV-08`, `RV-10`, `RV-11`; repaired by `R-1`, `R-2`, `R-3`, `R-6a` |
| 13 | 68 | browse `agents/*.md` profiles and their dimension | **Deferred** as a page, with **no console substitute**; the editing half is **Refused** (v8 §2.3 row 3) | `orchestration agents` lists registered agents merged with a live scan and reads no `agents/*.md`; the substitutable record is [`docs/team-workflow.md`](../team-workflow.md) and the eleven profiles themselves (`PR-PD-04`) |
| 14 | 71 | `/api/hub/*` REST hub | **Deferred** (v8 §2.2, the hub answer route) | — |
| 15 | 83 | one card per provider | **Deferred** (no served surface) | Substitute, per provider: its own CLI in a terminal (`v8 §2.4`) |
| 16 | 88 | two authentication modes, key never in the container | **Refused** — v8 §2.3 row 2 refuses API-key entry, replacement and removal on a page, owner `itso`, reopening on **nothing** (`PR-PD-04`: v2 softened a refusal into a deferral was wrong) | the key stay is a CLI-side property; the rule the mirror cites, `R-OG-4.3`, resolves to nothing (`grep -c 'R-OG'` in the authority → `0`) |
| 17 | 96 | usage tracking and reset windows | **Deferred** (no served surface, and no provider quota is read into this console) | Substitute: the provider's own usage page, outside this tree |
| 18 | 102 | the "Tester" button | **Deferred** (no served surface) | Substitute: the CLI's own model listing, or `orchestration agents` for what the console can see |
| 19 | 104 | Qwen Code / Kimi Code connection in WSL | **Deferred**; the cited `./host_bridge/agent_clis_setup.sh` **is absent** | `git ls-files \| grep -c host_bridge` → `0`; repaired in both mirrors by `R-5` |
| 20 | 109 | the Ollama card | **Refused** — v8 §2.3 row 5 refuses Ollama controls, which spend the single state-changing action | no substitute: this console serves no local model, and `ollama/ollama:0.40.21` is not pulled or run by anything in the tree |

**What this table says a person gets from the cycle** (`PR-AN-01`: five verified outcomes, one preventive, one new promise): no new surface. (1) The questions block prints **when the register write is refused** — the rejected landing prints nothing on stdout in that case. (2) One marker per endorsed row, against data. (3) No superseded attempt's question prints. (4) The accents of the request's own language render as letters instead of `?`. (5) Two shipped documents get their sections back. The **preventive** half is that a recorded answer is no longer erased: no writer of `answered` exists in this tree, so nobody can watch the repair, only the guard. The **new promise** is `R-10`'s: today the interactive prompt prints a masked value in the clear, unmasked, unbounded and unmarked, and after this cycle it does not. What the cycle does **not** buy is any part of the web interface the request describes — the authority places it out of scope, and §9 says so in French in the sentence the operator reads (`AN-R-22`, `AN-R-24`).

---

## 3. Decisions

### 3.1 `D-01` — exactly one authority write, carrying twelve texts: eight mints and four amendments

`TL9-R-04` fixes the budget at one; `ITSO-R-02` shows a second costs a second void-and-re-issue for nothing; `SS9-R-10` re-measures the fair-copy set (`PR-SS-07`: v2 cited a non-existent `SS10-R-10`); `SS10` rules that a correction of an unsatisfiable clause needs no operator authorisation while a new id does. **The fourth amendment is `R-A-27`** (`PR-DB-03`): the register's creation clause is where the per-object presence read must be stated, and v2 stated it in prose the authority never carries.

| Id | Kind | Subject | Section | Source |
| --- | --- | --- | --- | --- |
| `R-A-20` (amended) | amendment | its `*Check:*` gains the refused-write limb: the sentence and the block print **whether or not the register write succeeds**, and one `Error:` line is the only output on stderr | **`### 11.5`** — it sits at line `1147`, inside the section that spans `1138–1236` (`PR-TS-02`) | `RV-01`, `SS10`, `OPD10-02` |
| `R-A-24` (amended) | amendment | the closing pair of §3.3; the ordinal totality rule; marker immunity in the printed form; the fold table `F-5` and its order; `SS9-R-02`'s capture normalisation inside the existing `*Check:*` | `### 11.5` | `RV-04`, `-05`, `-07`, `RV-17`, `RV-18`, `PD-R-53`, `-55`, `-56`, `PD2-02`, `SS10-02`, `ARC9-R-05`, `-06` |
| `R-A-32` (amended) | amendment | `*Check:*` replaced by a token predicate over the prose, the section's own acceptance paragraphs removed | `## 20` | `RV-06`, `SS9-R-03` |
| `R-A-27` (amended) | amendment | the migration reads its presence **per object** (the three register tables, the endorsement index, every guard object) inside its `BEGIN IMMEDIATE`, while the *partial-register refusal* counts **tables only**, so a store carrying the tables and lacking the guard is migrated and never refused | `### 11.5` | `DBA10-01`, `PR-DB-02`, `PR-DB-03` |
| `R-A-34` | mint | the consultation record, the enumeration duty, the `REFUSED` row, the standing `WITHHELD` default | new Part A **`## 21. Security review record and the release gate (normative)`** | `ITSO-R-01`, `SS9-R-06`, `ITSO2-01`, `-02` |
| `R-A-35` | mint | a disclosure names every precondition of its vector, measured | `## 21` | `ITSO-R-02` |
| `R-A-36` | mint | an in-range High or Critical blocks the landing; the three lifts; **closing an exploit precondition is not one of them** | `## 21` | `ITSO-R-03`, `TL9-R-05`, `ITSO2-03` |
| `R-A-37` | mint | `audit.token_prefix` is at most eight hexadecimal characters of `tokens.id`, never the full digest, enforced by the one writer | `## 21` | `RV-13`, `ITSO-R-06`, `DBA9-R-06`, `ITSO2-07`, `DBA10-03` |
| `R-A-38` | mint | a landing names every at-rest corpus it adds, with its mask and its lifetime, and states whether the bytes survive the row's deletion | `## 21` | `RV-14`, `ITSO-R-07`, `DBA10-02` |
| `R-A-39` | mint | a recorded answer is not rewritten by a later recording (**refusal**, raised inside `write()`) | `### 11.5` | `RV-11`, `ITSO-R-11`, `DEV9-R-05`, `DBA10-06` |
| `R-A-40` | mint | the register is replaced as a set for one `(run, attempt)`, options first, in one transaction | `### 11.5` | `RV-08`, `DBA9-R-01`, `DBA10-04` |
| `R-A-41` | mint | the verb prints the attempt the step holds; `retry()` withdraws the superseded open rows | `### 11.5` | `RV-10`, `DBA9-R-02`, `DBA10-07` |

**Allocation.** `R-A-42` is **never minted**: `RV-01`'s subject is already `R-A-20`'s unconditional `SHALL`, and a new id would have duplicated it while leaving `R-A-20`'s `*Check:*` blind to the failure path (`SS10`, `OPD10-02`). Security subjects take `-34`, `-35`, `-36`; register and residency subjects take `-37`…`-41`. `R-A-37`/`-38` land in `## 21`, not `### 11.5`, because an audit-column bound and a retention duty are neither register semantics nor a retitle of a block `AMENDED_BLOCKS` anchors by name (`SS10`). `R-A-16`…`-19` are **retired, never minted** — v1's "stay unused" mislabelled them: they sit below the highest landed id and the id walk is a literal set equality. Held and asserted absent remain `R-A-22`, `-28`, `-29`. Parity moves from `26 == 26` to `34 == 34` (`DEV10-07`) — **only once the three printed texts carry one keyword each** (§3.2.1).

**The counts this write moves, measured** (`PR-SS-02`, `PR-TS-02`, `PR-AR-09`): `### 11.5` carries **7** ids today and gains **three** (`R-A-39`, `-40`, `-41`) → **10**; the new `## 21` carries **five** (`R-A-34`…`-38`); `### 11.3` gains none. `AMENDED_BLOCKS` therefore gains `("## 21. Security review record and the release gate (normative)", 5)` and its `### 11.5` entry reads **10**, not `11`. An id walk that reads `34 == 34` with `### 11.5` at `11` is arithmetically impossible, which is why v2 could not have been green at `C9`.

### 3.2 `D-02` — the twelve texts and what none may become

**`W-1` — the rule the two parity predicates actually enforce, which v2 cited and then broke.** Every requirement item this write lands or amends SHALL carry **exactly one** `KEYWORD_RE` token (`MUST NOT|SHALL NOT|SHOULD NOT|MUST|SHALL|SHOULD|MAY`) and exactly one `*Check:*`; an amendment adds no keyword to its block, and a text that needs a second obligation **MUST** state it as an indicative sentence inside the same item. *Check:* `test_no_uppercase_keyword_lives_outside_a_requirement_item` and `test_one_keyword_and_one_check_per_requirement` are green at `C9`, over the whole file (`34 == 34`) **and** per block; a plant that promotes one indicative `is`/`reads`/`rests` to `SHALL` in any of the twelve texts reddens both.

**Why the rule is stated before the texts.** `SS9-R-04` measured 6/3/3 keywords in the review's drafts; v2 reprinted the same three texts **unaltered** and claimed parity (§3.2.1). `PR-SS-01`, `PR-DV-01` and `PR-TS-03` each reproduced it: the write read **38 keywords against 34 items**, so `AC-R09`'s "`OK` at `C9`" was unreachable. The three texts below carry **one keyword each**.

**What is printed here, and what is not** (`PR-TS-04`, `PR-SS-08`). v2 claimed its texts were "printed and pinned by a hash row" and had neither: eight of the twelve were named only. v3 restrikes the claim — the three `## 21` texts are printed in §3.2.1 with the corrected modality; the other **nine** (three amendments and six mints) are printed and hash-pinned by the `spec_specialist` in the **same commit as the write** (`C1`), before any code lands (`PR-SS-05`'s ordering), and `ITSO2-04` is recorded as **paid there, not at this submission**.

**Corrections adopted in the frozen texts:**

- `R-A-34`'s check may not name `docs/releases/v2.3.0.md` nor assert `grep -c WITHHELD ≥ 1`: that freezes a transient state and would redden on a *successful* lift. **(v2)** It keeps a blob-independent **table-shape** check with its plant.
- `R-A-35`'s check may not name an identifier: it states a table shape plus a deletion plant.
- `R-A-36` binds landings **after** the blob that writes it; the shipped `v2.3.0` keeps the disposition its release document records. **(v2)** Its title keeps the **Medium** limb and it says a closed precondition is a mitigation, never a lift (`ITSO2-03`).
- `R-A-39` mandates **refusal only**: the `L-1` advisory's "or leave the row untouched" branch is unreachable once replacement is a set operation.
- `R-A-41` states a read and a withdrawal **in `retry()`'s transaction**; it invents no `audit` producer.

#### 3.2.1 The three new-section texts, printed

- **`R-A-34 (the consultation record and the refusal default).`** A security review SHALL record, per source of the mandatory consultation set, the source name, its URL, its UTC stamp and its result; a source that refuses automated access is recorded as a refusal and never as a clean row; and a dated consultation that already exists is cited by its catalogue version and its stamp rather than repeated as the word `REFUSED`. While any source of the set is unconsulted for the reviewed blob, the verdict issued at that blob reads `WITHHELD`, and no task note, plan, changelog entry or release document describes the consultation as clean or a security identifier as closed. The default is lifted by one act and no other: a written, time-bound acceptance by the operator that names the gap and the blob. The gap remains visible in every later review, and the acceptance is quoted with its expiry wherever the verdict is read. *Check:* the record carries one row per source with its URL and a UTC stamp, a `REFUSED` row wherever a source refused, and one row per identifier of the in-range set; the verdict recorded at a blob whose set is incomplete reads `WITHHELD`; a plant that replaces a dated row with `clean` reddens the test that reads the table.
- **`R-A-35 (a disclosure names each precondition of the vector).`** A record that discloses an in-range vulnerability SHALL name the vector's preconditions and state, per precondition, whether the tree meets it, on measured evidence; a scoping sentence rests on no call-site search alone where the vector's precondition is a file the tree opens, a mode the tree can be read from, or an artefact the tree can be handed. *Check:* each in-range identifier's row carries a precondition table with one measurement per precondition, and a plant that deletes one precondition clause reddens it.
- **`R-A-36 (an in-range High or Medium blocks the landing).`** A confirmed vulnerability of High or Critical severity in an in-range component SHALL block the landing that ships it, regardless of measured unreachability, and a confirmed Medium blocks on the same terms unless non-exploitability is demonstrated with evidence whose precondition the tree fails to meet. Closing an exploit precondition is a mitigation and never one of the lifts. Three acts lift the block and no fourth: an upgrade that moves the component out of range, re-measured at the same blob; the Medium's demonstrated non-exploitability; and the operator's written, time-bound acceptance naming the identifier, the component, the version and the blob. A lift remains visible in every subsequent review, with its act and its expiry. *Check:* the release document's security-status row names each in-range identifier with one of the three dispositions and no bare `disclosed`, and a plant that removes one disposition reddens the row.

### 3.3 `D-03` — the frozen texts

**`F-1` — the closing pair** (`PD-R-53`, `ARC9-R-05`). The sentence keeps its bytes; the *line* count does **not** change — measured, `_wrap(QUESTIONS_CLOSING, 80)` gives `(79, 18)` and the frozen pair `(59, 38)`, both two lines (`PD2-06`); what changes is the split. Both lines at column 0, because the block has exactly two left margins — prose at 0, options at 2 — and a two-space continuation would read as an option row with its ordinal missing.

```
Answer through the operator_delegate in the primary thread;
nothing is answered from this command.
```

Widths `59` and `38`; `59 + 1 + 38 = 98`, so the sentence is exactly recoverable. **The carriers that say "one line" move to "two"** in the same cycle and are owned by `R-4` (`docs/monitoring.md:103`, `docs/orchestration.md:181`) and by `R-6b` (`docs/design/questions-block.md:44`, `docs/design/interaction-guidelines.md:191`), which removes the three-owner gap v1 left (`TS11-13`). **This pair is a criterion the design gate issues before the clause is pinned**; the gate attaches to these bytes.

**`F-2` — the ordinal totality rule** (`PD-R-56`, `ARC9-R-06`). The block prints `-` in place of an ordinal that is not an integer in `1..999`, and never echoes a stored ordinal it did not validate. The justification is **totality, not width**: no `INTEGER` can breach 80 (largest budget `43` at the 64-bit ceiling), while a **TEXT** value — reachable through a `777` store — measures a `221`-column line today.

**`F-3` — marker immunity** (`PD-R-55`, `DEV9-R-03`). The literal ` (recommended)` is removed from a label **at print**, after masking and before the budget, and **every** occurrence removed rather than the label truncated. The store keeps what the producer said; a store-side refusal is neither required nor sufficient, because `R-A-25`'s unmarked fixture must end at `0` occurrences on a row already written. Measured: endorsed `2`→`1`; unmarked `1`→`0`.

**`F-4` — the capture normalisation inside `R-A-24`'s `*Check:*`** (`SS9-R-02`). The check measures the block's own bytes; a capture is normalised with `tr -d '\r'` before measurement, **and** the block the verb returns must carry no carriage return of its own. Measured: raw `1`/`10`, normalised `0`/`0`.

**`F-5` — the character fold** (`PD2-02`, `SS10-02`, `AN-R-23`). One enumerated table renders every non-ASCII character to printable ASCII, and it runs **before** the budget is measured: mask, then fold, then clip, then truncate. Measured today, the shipped `_ascii_only` runs **after** truncation (`orchestration/views.py:111`), so a cut can land before the fold.

| From | To |
| --- | --- |
| `é è ê à â ç ô î û ù ë ï ü` | `e e e a a c o i u u e i u` |
| `« »` | `"` |
| `— –` | `-` |
| `…` | `...` |
| `→` | `->` |
| `§` | `Sec.` |
| any character not in the table | `?` |

The table covers every code point the request actually carries: `spec/orchestrator_gui.fr.md` holds **202** non-ASCII characters in **14** distinct code points — `é 114`, `è 15`, `« 13`, `» 13`, `— 12`, `ê 10`, `à 9`, `ô 5`, `… 4`, `ç 2`, `→ 2`, `î 1`, `â 1`, `ù 1` (`PR-AN-07`, `PR-PD-08`, `PR-SS-09`: v2's list summed to `200` and omitted two characters, and §8.2 said "19 distinct" where the count is `14`). **The fold maps only code points above 126**: ASCII, control bytes included, is left to `clip` and `truncate`, because a fallback that mapped every non-printable would turn a newline into `?` and break the shipped adversarial assertions (`PR-DV-11`). **The fold may lengthen a value**, so folding after truncation is a defect by construction — 60 `…` folded late measures `180` columns (`SS10-02`). The three branches and their cost: **transliteration (adopted)** — the ASCII `*Check:*` holds; **UTF-8** — the same check reads `5`, the column count dies (`awk` counts bytes) and three headings falsify, so the row is *replaced* not amended; **keep `?`** — zero bytes moved and the request's own language stays partly unreadable. The mirrors are out of scope either way: they are French prose by `AGENTS.md` "Language" and no test hashes them.

### 3.4 `D-04` — replacement, refusal, selection; one new writer, and only in `retry()`

- **Replacement** (`R-A-40`): one `write()` transaction deletes the attempt's **options first**, then its questions, then inserts. The order is forced: `question_options` references `questions` with `ON DELETE NO ACTION` and the constructor sets `foreign_keys = ON`, so a plain `DELETE FROM questions` with options present raises `IntegrityError`; under `foreign_keys=OFF` the same delete succeeds and leaves orphan option rows with `foreign_key_check` reporting them (`DBA9-R-01`, `DBA10-04`). **The clause names both statements in order and its row runs under `foreign_keys=ON` and plants the reversed order.**
- **Refusal** (`R-A-39`): a recording that would replace a row whose `state` is not `open` raises one `WorkflowError` **inside `write()`**, before the delete — after the delete no row is left for a conflict test to see, and a bare `db.execute` that raises leaves an open transaction, so the next `write()` dies with *cannot start a transaction within a transaction* (`DEV9-R-04`, `DBA9-R-04`, `DBA10-06`). The invariant of record is a `BEFORE INSERT` trigger created by the migration, **(v2)** with **per-object presence reads**: table, trigger and index are read separately, so a store carrying the register tables **without** the guard acquires it on its next open. Measured: a register-only store today gives `0` triggers in and `0` out (`DBA10-01`).
- **Selection** (`R-A-41`): `retry()` marks the superseded attempts' open rows `withdrawn` in its own transaction; the block reads only the attempt each step currently holds. Selection alone is **not enough** and the plan says so: between `retry()` and the next `claim()` there is no current attempt, and a join-only implementation would print `No open questions` with rows open — the same false negative as `RV-01`.
- **No new writer of `answered`.** `R-A-23` records the answering limb as unenforced; `withdrawn` gets exactly one writer, and the answering route lands its own clause with its own carrier.
- **(v2) `AD-03`'s prompt is withdrawn as a control.** `grep -rc 'setconfig' orchestration/` reads `0`: the tree never disables trigger execution, and a clause that requires a trigger while a decision requires disabling triggers is a contradiction an implementer would resolve against the clause (`DEV10-02`). `ENABLE_TRIGGER = False` becomes `AD-05`, an unlanded proposal with an owner, and no row cites a pragma the constructor does not set (`ARC10-R-04`).

### 3.5 `D-05` — the new clauses land in a new Part A section, and the `SE-2` reading is stated

`R-A-34`…`-36` cannot land in `## 20`: that section's own preamble says it "restates no behaviour clause", and three behavioural clauses there would falsify it. They land in a new Part A section whose title is **`## 21. Security review record and the release gate (normative)`**, inserted **immediately before** `## Part B` (authority line `2253`), not appended at end of file (`PR-AR-13`).

**The title is printed because the immunity claim is conditional on it** (`PR-SS-03`). Measured against `heading_set_delta`: this title yields `([], [], [])`; `## 21. Guardrails …` and `## 21. Run entry phase …` each mint a **stray** locator against the eight authority prefixes. The title therefore **MUST NOT** begin with any of `Two-phase MCP confirm`, `Guardrails`, `Live tail of the selected transcript`, `Dev sandboxes over ACP`, `Run entry phase`, `Connections and secrets`.

**The content reading is adopted, and the two claims it forces are now consistent** (`PR-AR-04`). Under the declared-locator reading `SE-2`'s earlier event (b) is not fired; under the content reading — the one `docs/releases/v2.3.0.md:13` itself used — the new section's clauses are inside the security clause set and `SE-2` (b) fires (`ITSO2-06`). v2 claimed the content reading **and** "`DECLARED_HEADINGS` unmoved", which cannot both hold. v3 pays it the other way: the write **adds the new section's locator to `DECLARED_HEADINGS` (8 → 9)** in the same blob as the heading, so the set equality is unmoved because both sides move together; `D-08` and `AC-R09` are corrected to say so.

**The clarifying sentence lands in the same blob.** v2 deferred a sentence into `### 11.2` because "writing it would fire the trigger" — an argument that defeats itself once the write fires the trigger anyway. Since the trigger fires either way, the sentence is written with the write: it is **declarative**, carries no RFC 2119 keyword and no id, so parity is unmoved and `### 11.2`'s declared count of `3` does not change.

**`SE-2` is not live, and the plan does not say it is.** `SE-2` is a six-field record (`spec:1061–1098`) with a UTC expiry and an earlier event; by the content reading, that event (b) fired at the first write under the file after `SE-2` was issued (`24ccdaf`), so the acceptance reads `EXPIRED — re-decision required` (`spec:1084`). What this cycle owes is therefore **a re-issue with six fields and a new expiry, signed by the operator and by nobody else** — `OD-10` in §9 (`PR-OD-02`, `PR-SS-04`, `PR-AR-04`). Its carriers are the authority, `docs/releases/v2.3.0.md` and `docs/tasks/acpgen-v2.3.0-closure.md`, whose six fields `AC-27` already compares field-wise, so a re-issue moves all three in one landing. No artefact may describe `SE-2` as discharged, and none may describe it as live.

### 3.6 `D-06` — `AD-01`/`AD-02` inherited in full, `AD-03` demoted, `AD-05` minted

**(v2)** Verbatim, with **all three** reopen bars — v1's blockquote dropped them and `OD-8` is precisely an operator decision that does not name the records (`ARC10-R-03`):

> `AD-01` and `AD-02` are inherited **as written** by this revision: it lands no served surface, so neither the reader's surface ruling nor the eight-path route set is reopened, amended or restated here, and each may be reopened only by a recorded ruling of the `architect` that names the served renderer dereferencing a withheld name — **never by a later plan's silence, never by an operator decision that does not name it, never by the absence of its mint**.

A row carries the inheritance and its reopen condition (`AC-R27`'s neighbouring census, §6.3).

- **`AD-03` — demoted to a probe result.** *The store's schema is not trusted* stays a recorded observation: the file is writable by any local account, the one constructor is the only place that can say so, and the measured facts are `foreign_key_check` empty and trigger execution **enabled** (`setconfig` never called: `grep -rc` → `0`). It is **not** a control: the crash class of §8.3 is not contained by it, `TRUSTED_SCHEMA` and `DEFENSIVE` are not substitutes, and no row cites it.
- **`AD-04` — unchanged.** *One connection constructor owns the migration; a verb's read-only character is a property of the open, never of the verb; the architecture's only read-only open is the deferred reader's, and it does not exist.*
- **`AD-05` (minted)** — *the run's declared step set is not recorded.* `create()` inserts only the rows it is handed and the step list is a module tuple, so no per-run declaration exists to compare against; payback is `I9`, and until then `R-9` fails closed for a kind it cannot map (`ARC10-R-02`).

**The addendum** (`ARC9-R-04`): a later reader implements the six read members and hands the renderers **plain rows and a path it derived itself**; it does not hand `orchestration/views.py` a `Store`, because that module dereferences `store.directory`, `store.lock` and `store.recover`, all three withheld by `AD-01`.

### 3.7 `D-07` — `I9` is a security control; no disposition of `OD-4` changes

The `itso` measured `777`/`777` and an inert `chmod`; the `dba_dwh_specialist` measured that no mode gate can pass on this mount and that the root is carried by **five** constructor sites plus a sixth path-carrier that constructs no store (`agents.py:317`, `acp-servers.json`). Under `ITSO-R-03` a store only the operator's account can write removes the enabling precondition of twelve identifiers. `OD-4` stays a **reservation**, its acceptance is the operator's, and the hard gate stands: **no listener before `I9` lands**. `I9`'s check is a reconciliation in a temporary root — integrity pragmas, object census, transcript and lock reconciliation, and an access attempt from a principal other than the owner — because a `stat` proves nothing here.

### 3.8 `D-08` — the cost of the write, and what it owes

Measured by `SS9-R-10` and re-stated at this base: one blob; `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` move (`3498` → the writer's value; a projection exists and **no row may pin it**); `PINNED_COMMIT` moves at **`C9`**, the re-pin commit — not `C7`, which is `R-8` (`PR-TS-10`); `MONITORING_*` and `ACHAT_WEB_*` unchanged; **`DECLARED_HEADINGS` gains the new section's locator (`8 → 9`)** with its heading in the same blob (`PR-AR-04`); `AMENDED_BLOCKS` gains `("## 21. Security review record and the release gate (normative)", 5)` and its `### 11.5` entry reads **10** (`7 + 3`, never `11`); the id walk gains **twelve** texts (four amendments carried by existing ids, eight new ids); the `S1` walk gains its marker; **parity `26 == 26` → `34 == 34`, conditional on `W-1`** (`DEV10-07`, `PR-SS-01`). Owed at the new blob before the next landing: a **gate record** naming blob, issuer, stamp and per-increment verdict (§3.18), and an **ITSO re-verdict**, which will read `WITHHELD` again unless `OD-6`/`OD-7` move the components out of range.

### 3.9 `D-09` — what counts as evidence

Inherited from `ARC-R-04` and re-stated because this cycle's rows are mostly counts: **a count over a `grep` whose operand does not exist exits `2` and prints nothing, and is not evidence.** Every count row states its exit status or uses an index form, a `unittest` module that errors, or a set equality against a non-empty set. Four further guards, each measured: a total cannot separate a claim from a disclaimer; a mode read cannot fail on this mount, so no row may assert a mode; a redirected artefact carries CRLF, so no width row may run on a raw capture; **(v2)** a `count("?")` cannot separate a substitution from a literal question mark, so no fold row counts `?` (`TS11-04`).

### 3.10 `D-10` — the schema fingerprint keys on the guarded-register object set

`S1`/`S2` pin the store's shape on the table set, the `runs` columns, the identity pair and `journal_mode`, never `schema_version`. The read that gates the guard's creation is **per object**, because table-set equality is not a fingerprint: a register-only store with no trigger passes both `R-A-26`'s identity check and `R-A-27`'s table-set check today (`DBA10-01`). `ALTER TABLE` cannot add a `CHECK` and a rebuild is unavailable inside `write()`, which is why the invariant is a trigger and not a column constraint.

**The fingerprint half is demoted, not landed** (`PR-DB-07`): `R-A-22`, the read contract that would carry a fingerprint, is still **held**, so no clause binds one and no code carries one (`grep fingerprint tests/` → `0`). v2 wrote "the trigger set and the partial index name join the fingerprint" as though a landing owed it; nothing does. Its only enforceable half — the per-object presence read — is folded into **`R-A-27`'s `*Check:*`**, which is the clause that actually governs the migration (`PR-DB-03`).

### 3.11 `D-11` — the change-control rule lands in `docs/team-workflow.md`, not the authority

Unchanged from v1. The rule is operational; the authority is a product specification. `AGENTS.md` already carries the norm — what is missing is the operational definition of a cell change and its record, with a mechanical check: the id set of `git diff <approved-base>..<tip> -- <plan>` filtered to acceptance rows equals the id set of the tip's change table, and the plan's H1 names that revision. **(v2)** The check has an owner other than the role it measures: the `tester` runs it, the `documentalist` owns the table (`TL10-05`, `DOC10-01`). At v1 it was red — five ids changed, zero table rows; at v2 the same diff over this file is the row set of §0.1.

### 3.12 `D-12` — the rulings this cycle must not silently reverse

`ARC9-R-12`'s table is adopted whole: `ARC-R-01` (`AD-01`'s lifetime), `ARC-R-02` (the read contract may not be pinned whole), `ARC-R-03` (one route enumeration, never outside `spec/`), `ARC-R-04` (the absent-subject rule), `ARC-R-05` (deferred terms stay withheld), `ARC-R-06` (`R-A-26` is identity only), `ARC-R-07` (`SE-1` stays dormant), `ARC-R-08` (the `ImportFrom` erratum). Plus three by rule: a clause lands only with a carrier inside its landing's approved set; **no read path writes an audit row**; **(v2)** an increment that writes a security-status token is gated by the role that owns the token (`ITSO2-05`).

### 3.13 `D-13` — `RV-03` gates the landing, not the plan's approval

`ITSO-R-01` raises the in-range set to fifteen, one 9.2 Critical. Integration needs both independent approvals on the same commit, and `WITHHELD` is not one. **(v2)** The `itso` stated the boundary itself: its verdict "does not gate plan approval" (`ITSO2`), and the citations settle it — `AGENTS.md` "Task branches", step 3. The corrections proceed **on the branch**; the landing waits for `OD-6`/`OD-7`. `RV-03` blocks no increment, is cancelled by none, and is recorded as a risk acceptance nowhere.

### 3.14 `D-14` — the two findings this step raises that the review does not

- **`ARC9-R-10` → `OD-8`, and its shape is `D-16`.** `current()` returns `None` when no step row is left, so deleting a run's `attempts` and `steps` turns a pending run into `completed`, and `run_steps` then reaches `deliver()` — a merge and a push with the console's credentials. Measured by the `architect` and by the `tester` with `deliver` patched (call count `1`, nothing executed). Outside the review's scope and the request's.
- **`ARC9-R-02`, corrected in scope.** Four shipped documents claim no-writes behaviour the one constructor cannot honour (`docs/monitoring.md:130`, `:133`, `:183`, `docs/orchestration.md:311`, `:417`, `README.md:242`, `docs/design/agent-monitoring.md:65`). One sentence each, by each page's owner, in `R-7`; the correct pattern already exists — `docs/monitoring.md:122` qualifies the **subject**, never the verb.

### 3.15 `D-15` — the character rule is a correction, and it has an owner and a landing

The block prints `?` for every accented character of the request's own language. `AN-R-14` was dispositioned `O` by v1 and the recommended option therefore amended nothing: no increment owned the character rule, `D-01`'s `R-A-24` row named four subjects and none was the character rule, and the shipped test **asserted** the substitution (`tests/test_orchestration_questions.py:209` `assertIn("?", block)` on a fixture that types no `?`). **(v2)** The rule is the correction `F-5` (§3.3), `R-A-24`'s amendment carries it, `R-10` lands the fold, `R-6a` lands the pair and the ordinal rule beside it, and `AC-R17` measures it. The decision is the `product_designer`'s and the `spec_specialist`'s, not the operator's: it re-renders a value the clause already requires to be plain ASCII.

### 3.16 `D-16` — `R-9` is a delivery precondition, never a completion read

**The site count v2 printed is wrong, and the correction is the finding** (`PR-AR-01`). `Run completed.` has **one print site**, `orchestration/__main__.py:474` — the only occurrence in the tree. Completion is **determined** in three places: `state.current()` (`state.py:417`, prints nothing), `views.status_lines` (`views.py:174`, composes `completed` and never the sentence), and `achat/monitoring/views.py:77` (`statuses and all(…)`), which is **already fail-closed**: an empty run reads `pending` there. That third determination is the shape `R-9` copies, and it is a different consumer that v2 never mentioned.

A run whose step rows are gone prints byte-identically to an honest six-step run, so "make `current()` refuse" is neither measurable nor permitted: it would pin a member of `AD-01`'s read set (`ARC-R-01`, not `ARC-R-02` — the carrier rule is the wrong premise, and a later plan could argue its way back in with it). `R-9` is therefore one **pure** predicate in `orchestration/state.py` — `completion(run_id, declared) -> complete | incomplete | unrecognised`, one read of `steps`, no write, `current()` untouched, **`declared` passed in** by `__main__.py` because `AGENT_STEPS` lives in `orchestration/backends.py` and importing it from `state.py` closes an import cycle (`PR-DV-05`).

**What it compares, and the limit** (`PR-AR-06`). It compares the **ordered `(ordinal, name)` sequence** and its length, never a set: six rows with the right names and permuted ordinals pass a set equality. It refuses an **absent, truncated or renamed** step set and **does not** refuse a fabricated one — a writer who deletes the six rows and re-inserts them `passed` delivers, and that writer is `I9`'s. `R-9` states that limit, `OD-8`'s premise states it, and §8.1 records it.

**It is a repair, not an amendment** (`PR-AR-05`): authority `### 11.1` is normative — a run that completes on a `task/*` branch auto-delivers — and `R-9` implements the word *completes*. `completion()` is not a member of `AD-01`'s read set (it is neither served nor inherited), so no reader inherits an obligation to implement it. The plain `orchestration deliver` verb constructs no `Store` and needs no guard: the operator typing it **is** the authorisation. Paths: `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_state.py`; no authority write, and the exception `OPD10-05` demanded is declared: **`R-9` lands with no pinned clause because it implements `### 11.1`, which already binds.**

### 3.17 `D-17` — the retention and lifetime table has a home, and it is the plan's

`RV-14` and `ITSO2-09` require an inventory; `DOC10-05` requires it to carry lifetimes and the fate of the bytes; `DBA10-02` requires the survival question to be answered where the row disappears. **(v2)** The table lives in §3.17.1, the note transcribes it with its own measurements, and `R-A-38` makes a landing that adds a corpus name it. Measured: `secure_delete` is `0` on the acceptance host, so a cleared clear-text grant stays readable in the file until a `VACUUM` pass; the live store holds **25** lock files and **55** transcript files store-wide, the largest single run holding **8** (`PR-DOC-05`: v2's "54 for one run" was both the wrong count and the wrong scope, which is precisely the live figure `D-09` forbids pinning).

#### 3.17.1 The at-rest inventory — corrected (`PR-DOC-05`, `PR-DB-05`)

Four of v2's rows were false and six corpora were missing. The row that changes a decision is `attempts.result`: an **unmasked free-text corpus at rest in a `777` file**, re-masked only when it is read.

| Corpus.column | Mask or clear | Lifetime | Bytes survive the row's deletion |
| --- | --- | --- | --- |
| `questions.text` | masked at write (`redact`) | row until `drop run` | yes, until `VACUUM` |
| `question_options.label` | masked at write | same | yes |
| `questions.answer`, `.answered_by` | clear, **no producer today**; a future writer is unmasked by default | row | yes |
| `attempts.result` | **clear and unmasked at rest** — re-masked only at read (`redact` is called in `record_questions`, never in `_finish`) | row until `drop run` | yes |
| `attempts.thread_id`, `.turn_id` | clear | row until `drop run` | yes |
| `runs.request_hash` | sha256 hex | row until `drop run` | yes |
| `agents.workspace`, `.source` | clear | registry row until `prune_agents` | yes |
| `sandboxes.base`, `.agent_id`, and the worktree files themselves | clear | until `delete sandbox` | yes |
| transcripts `*.jsonl.N.gz` (rotation archives) | masked before compression | **no reaper** | yes |
| `runs.request` | **clear** | **row until `drop run`** (`drop_run` deletes steps then the run) | yes, until `VACUUM` |
| `steps.args` | **clear** | **row until `drop run`** | yes, until `VACUUM` |
| `run_env.value` | **clear**, a display grant by design | claimed run-end; `drop run` deletes the row | **yes**, `secure_delete = 0` |
| `agents.command` | masked (`mask_command`) | **until `prune_agents` or `drop run`** (`prune_dead_agents` deletes `pid IS NULL` rows) | yes |
| `agents.endpoint` | **clear** | registry row | yes |
| `sandboxes.path` | **clear** | until `delete sandbox` | yes |
| `audit`, `audit.token_prefix` | clear; at most 8 hex of `tokens.id` by `R-A-37`, no schema bound today | immortal; outlives `drop run` | yes |
| `tokens.id` | sha256 hex of the bearer token | **until `drop run` only** — `used` and `expires` are flags, and no statement deletes a used or expired row | yes |
| transcripts `*.jsonl` | masked at write | no reaper | yes |
| `*.lock` | empty | no reaper | not applicable |

### 3.18 `D-18` — the gate record is one artefact, with a path, a declarant per field and a plant

`SS10-01` measured that **no** content-bearing verdict binds at `c607f6d6…`/3498: the only record with content is Annex A at `2df8299c…`/3304, four writes stale, and the four "re-issues" the note claims carry no issuer, stamp or verdict.

**The correction: the record has two instances, and v2 had none** (`PR-DOC-04`, `PR-PD-03`, `PR-SS-11`, `PR-TS-09`, `PR-TL-10`).

| Instance | Where | When | What it carries |
| --- | --- | --- | --- |
| **Review phase** | the contributions record of the step that submits a plan — **this file's companion, written at this step** | **before** the plan is submitted | one row per session: role, verdict, the blob it binds; plus the gate verdicts of record |
| **Approval phase** | `docs/tasks/orchestrator-gui.md`, section "Gate record" | as **`C0`**, the first commit after approval — never inside the approval commit, which cannot carry its own digest | blob sha256 + line count, commit, issuer role, UTC instant, per-gate verdict (`spec gate`, `ITSO`, `design gate`, `tester`), and the increments each verdict admits or withholds |

Declarants: `spec_specialist` for the spec gate, `itso` for security and redaction, `product_designer` for the design gate, `tester` for verification, `documentalist` for the block's form and for the review-phase instance's transcription into the note at `R-7`. A plant that changes one digit of a recorded sha256 reddens `AC-R20a`; deleting one verdict reddens `AC-R20b`.

**Annex A is superseded, and `D-18` says so** rather than leaving two content-bearing records in one file. The v8 gates are recorded **unpaid** as a fact about v8, not corrected in it. A record that exists only as a task for a later increment **MUST NOT** be treated as paid — which is why the review-phase instance is written now and not at `C11`.

### 3.19 `D-19` — traceability lives in the plan; the note carries evidence

`DOC10-03`: the request-to-scope table (§2.5) lives in the plan, because approval binds the plan and a note cannot record a disposition before the work exists; the note carries **request-to-evidence only** and cites the plan **by revision**, never a copy of its dispositions (`PR-DOC-03`: v2's "`R-7` carries the note's table" contradicted the sentence it sat in). Two divergent copies would be v1 §0.3's own defect at document scale. `AC-R21` measures the plan's table; the note's rows are `R-7`'s and are measured by `AC-R21`'s second limb.

### 3.20 `D-20` — the task note has a revision plan, and it pins no live figure

`PR-DOC-03`: `docs/tasks/orchestrator-gui.md` is where `D-18` puts the approval-phase record, yet nothing plans its revision. Its §6 heading is a literal live count — `## 6. The re-pin record, four lines per spec/ write, on four writes` — which this cycle's write (`C1`) and re-pin (`C9`) falsify by construction. **The note's §6 heading SHALL carry no literal count**; the count appears in prose with its UTC instant, and the note gains one section per increment of this cycle, one registration row per operator decision (question, answer, determining rule, clauses modified), and the request-to-evidence table of `D-19`. `AC-R21`'s second limb and `AC-R33` measure it.

### 3.21 `D-21` — approval is the console's act, and an `OD` may not carry it

`PR-OD-01`, `PR-TL-02`: v2 minted `OD-5` as "approve this plan and its single write", option 1 marked *recommended*, and the `operator_delegate` adopted it. Two grounds make that void, either sufficient. **Reservation:** `AGENTS.md` "Planning" requires the user's explicit approval of the reviewed plan before implementation, and `agents/team_lead.md` returns the plan to the primary thread for it. **Auto-resolution:** `agents/team_lead.md` rule 6 resolves an endorsed recommended option without prompting the operator, so an `OD` posed that way removes the very act it describes.

**The rule.** An operator decision **MUST NOT** be posed for the approval of a plan, of a task note, or of any text the console is asked to approve; approval is obtained through `AGENTS.md` "Planning" and carries no numbered option. Each `OD` row **SHALL** name the endorsing role of `agents/operator_delegate.md` rule 2 or be posed **unmarked**, and **SHALL** name the document that owns its id. *Check:* no `OD` row's option reads `recommended` without an endorser named beside it; a plant that strips one endorser reddens the row.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B`; suites run `cd tests && ../.venv/…`; previews under `build/previews/` — a **tracked** seed, because `build/` is gitignored and an artefact there is not evidence (`DEV10-08`); **any store probe uses a Windows-absolute temporary root with `cwd=` set explicitly** — a WSL `mktemp -d` workspace makes the console's relative store path fail (`TS10-R-04`).

| # | Outcome | Owner | Paths | Depends on | Gates |
| --- | --- | --- | --- | --- | --- |
| **`R-10`** | *One shaper, one pipeline* — mask, then fold, then clip, then truncate, in one module **both layouts and the agent prompt** call, so an interactive prompt stops printing a shaped secret in the clear, the block stops printing `?`, and the four non-ASCII console literals are replaced | `developer` | `orchestration/transcripts.py`, `orchestration/__main__.py`, `orchestration/views.py`, **`orchestration/backends.py`** (`PR-DV-04`: `step_prompt` interpolates the question and answer raw), `tests/test_orchestration_transcripts.py`, `tests/test_orchestration_questions.py`, `tests/test_static_scans.py` | — | `product_designer`, `tester`, `itso` |
| **`R-2`** | *One marker per endorsed row*, **one** renderer callable from store rows **and** from a step's reported questions — taking **plain rows and a run id, never a `Store`** (`PR-AR-08`: `AD-01` withholds `store.lock`, `store.recover`, `store.directory`, so a renderer holding a `Store` cannot be served) — and the **tracked preview seed** | `developer` | same four (sequenced) + **`docs/design/demo/questions_fixture.py`** (`PR-AN-03`, `PR-DV-07`) | `R-10` | `product_designer`, `tester` |
| **`R-1`** | *The block prints whether or not the store answers* — the sentence, every question, the block, one `Error:` line, exit `1`; and the **refusal fixture** that reproduces the baseline with a `BEFORE INSERT … RAISE(ABORT)` trigger | `developer` | `__main__.py`, `views.py`, `tests/test_orchestration_no_stdin.py`, `tests/test_orchestration_questions.py`, **`docs/design/demo/refused_register.py`** (`PR-AN-04`) | `R-2` | `tester`, `itso` |
| **`R-3`** | *The register is replaced, not merged; an answer is never erased; the verb reads the live attempt; a register-only store acquires its guard* | `developer` | `orchestration/state.py`, `tests/test_orchestration_questions.py` | `R-1` | `tester`, `itso`, `dba_dwh_specialist` |
| **`R-6a`** | *Two constant closing lines, the ordinal rule, no dead wrapper* — the code half of `F-1`…`F-3` | `developer` | `orchestration/views.py`, `tests/test_orchestration_questions.py` | `R-3` | `product_designer`, `tester` |
| **`R-8`** | *The conformance guard cannot be softened* — the row-scoped predicate and six evasions — **and the plan-change-control bearer** (`PR-TS-13`) | `product_designer` → `tester` | `tests/test_design_checklist.py`, **`tests/test_plan_change_control.py`** (new) | — (sequenced, one worktree) | `tester` |
| **`R-4`** | *The duplicated heading is replaced and cannot recur*, **the three** `docs/` carriers of the block's form move, and the accent policy at `docs/monitoring.md:114` is corrected | `documentalist` | `docs/monitoring.md` (heading, `:103`, **`:114`**), `docs/orchestration.md`, **`tests/test_docs_headings.py`** (new) | `R-6a` (frozen text) | **`product_designer`** (`PR-PD-01`: it rewrites the form's own carrier, so "no impact" was false), `tester` |
| **`R-5`** | *The authority pins the block's form, the fold, the register's semantics and its migration, the consultation record and the release gate* — **four amendments, eight mints**, `C1`/`C2`, and it prints and hash-pins the **nine** texts §3.2 does not print | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/orchestrator_gui.md`, **`spec/orchestrator_gui.fr.md`** (`PR-DOC-08`: both mirrors named), `docs/releases/v2.3.0.md` §6.1 and `docs/tasks/acpgen-v2.3.0-closure.md` §12.1 **only if the `SE-2` re-issue lands here** | `R-10`, `R-1`, `R-2`, `R-3`, `R-6a`, `R-4` | spec gate **at the new blob**, `itso`, `documentalist`, `product_designer` |
| **`R-6b`** | *The design pages state the two-line pair, the marker rule, the ordinal rule and the fold* | `product_designer` | `docs/design/questions-block.md`, `interaction-guidelines.md`, `component-inventory.md`, `agent-monitoring.md` | `R-5` | `product_designer`, `tester` |
| **`R-7`** | *The record tells the remediation's story, and the plan can no longer be edited under its own feet* | `documentalist` (+ `itso` token, `dba_dwh_specialist` census) | `docs/tasks/orchestrator-gui.md`, `docs/README.md`, `CHANGELOG.md`, `docs/team-workflow.md`, `docs/releases/v2.3.0.md` (facts), `docs/tasks/acpgen-v2.3.0-closure.md` | `R-1`…`R-6b` | `spec_specialist`, `tester`, `itso` |
| **`R-9`** | *A run whose step set is not the set it declares is not delivered* — the delivery precondition of `D-16`, authorised by `OD-8` | `developer` | `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_state.py` | `R-3`, `R-6a`, `OD-8` | `tester`, `itso` |

**The synchronized commit.** `tester` and `itso` must sign the **same** commit, and the tree is red by design at `C8` (`C1` text, blob moved, pin stale) and green again at `C9`. The candidate set for integration review is therefore **`C9`…`C12`**, and `C12` is the one named here: a mid-cycle commit reviewed by neither role cannot be the synchronized one (`PR-DV` §5).

**Delivery, which v2 never states** (`PR-TL-09`, `PR-OD-08`): fetch the latest `origin/<default>` and merge it into `task/acpgen-v2.3.0` **before** integration review; both independent approvals on the synchronized commit; then the default branch is updated and merged **`--no-ff`** and pushed by the console's own procedure, which owns the merge, the push and the release branch. This plan authorises **none** of those acts, and the version branch `vX.Y.Z` and its tag are a separate authorisation.

**Order, as twelve commits on one branch:** `C1` `R-10` · `C2` `R-2` · `C3` `R-1` · `C4` `R-3` · `C5` `R-6a` · `C6` `R-4` · `C7` `R-8` · `C8` `R-5` (`C1`, blob moves, pin red by design) · `C9` `R-5` (`C2`, re-pin) · `C10` `R-6b` · `C11` `R-7` · `C12` `R-9`. **One branch, no sub-branches**: `AGENTS.md` step 3 requires both independent reviews on the **same** synchronized commit, and no two increments need disjoint worktrees once `R-4` and `R-8` are sequenced (`DEV10-10`).

**The inversion, stated at its real size** (`PR-TL-07`, `PR-SS-05`, `PR-TS-08`). v2 said the code lands before the clause for **two** byte freezes and "every other amendment is pinned first". The order contradicts it: **five** clause-bearing code increments land before `C8` writes any of them — `R-10` (`R-A-24`'s fold limb), `R-2` (its marker limb), `R-1` (`R-A-20`'s refusal limb), `R-3` (`R-A-39`/`-40`/`-41`) and `R-6a` (`F-1`, `F-2`) — and the write lands at `C8`. v3 states that in full rather than claiming two.

This is the departure `OD-11` asks the console to decide. `AGENTS.md` "Planning" requires each blocking finding's normative rule to be folded into the governing spec **before** the reviewed plan is submitted; `git diff 04d0c09..7d2f10f -- spec/` is empty, so at this commit the rule is unmet. Option 1 of `OD-11` is the lawful order: authorise the write as its own act, land `C1`/`C2` with the twelve texts printed and the gate verdicts recorded at the new blob, then revise this plan over that blob and approve it. Option 2 approves v3 as it stands and records the departure, its reason, its owner and its expiry.

### 4.1 The previews a person can run

`AN-R-22` requires each previewable increment to name the fixture, the command, the expected result and the limit. Two qualify; the rest are verified by test only and the plan says which.

| Preview | Seed | Command | Expected | Known limits |
| --- | --- | --- | --- | --- |
| **`P-1`** after `C1` | `docs/design/demo/questions_fixture.py` (**tracked**, owned by `R-2`; the precedent is `docs/design/demo/demo.py`). It makes a temporary root **outside the repository**, writes the one-line `AGENTS.md` sentinel `main()` requires, calls `Store.create` + `record_questions` with the French fixture, then prints the commands to run | `.venv/Scripts/python.exe docs/design/demo/questions_fixture.py` from the repository root; it prints the two commands for the seeded root — `cwd` there, `PYTHONPATH` at the repository | `questions RUN_ID` exits `0`; header `80`; `Q1/1` with the accents **folded** (`O?` before `C1` becomes `Ou` after it); one ` 1) … (recommended)` marker; longest line `≤ 80`; the closing pair is **`(79, 18)`** until `C5` and `(59, 38)` after it (`PR-AN-09`) | the console needs no agent backend for this verb. **The worked example must not be typed from the repository root**: `main()` then opens the **live** store, which is the file `OD-9` exists to protect (`PR-AN-02`, `PR-OD-05`). Across a Win32 mount the interpreter may still need its own `PYTHONPATH` to import the package, because a script path does not add the repository to `sys.path` (`PR-DB-09`) |
| **`P-2`** after `C3` | `docs/design/demo/refused_register.py` (tracked, owned by `R-1`): a store created normally, then a `BEFORE INSERT ON questions … RAISE(ABORT,'register refused')` trigger planted on it | the same one-command form as `P-1`, then `questions RUN_ID` from the seeded root | the sentence `The agent needs operator decisions …`, **every** question, the block, one `Error:` line on stderr, exit `1` | **v2's contention preview is withdrawn** (`PR-AN-04`, `PR-DV-07`): a held `BEGIN IMMEDIATE` kills the console at the store open — stdout empty, `Error: database is locked` — so no sentence can print, and that path is `AC-R02`'s, not `R-A-20`'s. `start` cannot be the vehicle either: it needs an agent backend absent on this host. The refused-write trigger reproduces `AC-R01`'s baseline exactly |

**Not person-previewable, with the reason** (`AN-R-27`, `PR-AN-03`): `R-4` and `R-7` are documents; `R-5` is a clause write whose evidence is the spec gate; `R-8` is a test predicate; `R-6b` renders the bytes `P-1` already shows; `R-9` needs a `task/*` repository, so its evidence is `AC-R14`'s fixture. The two seeds are therefore the **only** person-facing artefacts the cycle creates, and both are named in an increment's path list so that `AC-R22` can be a **staged** row over `git ls-files` rather than a record row that measures nothing.

---

## 5. Task order, ownership, gates

Paths per task are the ones in §4; the table records the **re-declared slots** and the gates, which is what the parent plan's §5 cannot supply because its slots are spent.

| Task | Owner | Slot status | Gates |
| --- | --- | --- | --- |
| `T-R10` | `developer` | `transcripts.py` **re-declared**, one writer for `R-10` alone; `views.py`/`__main__.py` **re-declared**, one writer across `R-10`, `R-2`, `R-1`, `R-6a`, `R-9`, sequenced, never parallel | product_designer, tester, itso |
| `T-R2` | `developer` | same slots, sequenced | product_designer, tester |
| `T-R1` | `developer` | same slots, sequenced | tester, itso |
| `T-R3` | `developer` | `state.py` **re-declared**, one writer across `R-3` and `R-9`, sequenced | tester, itso, dba |
| `T-R6a` | `developer` | `views.py` slot, sequenced | product_designer, tester |
| `T-R4` | `documentalist` | `docs/monitoring.md` **all five edit sets** (heading, the `F-1` carrier at `:103`, **the accent policy at `:114`**, `AN-R-13`'s provenance row, `AN-R-26`'s script) and `docs/orchestration.md`; `tests/test_release_docs.py` has **no** slot, which is why the heading check is a **new** module | **product_designer**, tester |
| `T-R8` | `product_designer` → `tester` | `tests/test_design_checklist.py` **one** slot, **re-declared**, sequenced — **not** the documentalist, and **not** parallel to `T-R4`; plus the new `tests/test_plan_change_control.py`, which gives §0.1 and §6.3 a bearer (`PR-TS-13`) | tester |
| `T-R5` | `spec_specialist` | `tests/test_spec_truthup.py` and `test_spec_blob_pin.py` are `T-R5`'s alone; the two mirror paths are named — **`spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`** — and the pin hashes `*.spec` only, so they carry no re-pin (`PR-DOC-08`); `docs/releases/v2.3.0.md` §6.1 and `docs/tasks/acpgen-v2.3.0-closure.md` §12.1 join **only** if `OD-10` lands the `SE-2` re-issue here | spec gate, itso, documentalist, product_designer |
| `T-R6b` | `product_designer` | the four design pages, **one** writer, after `T-R5` | product_designer, tester |
| `T-R7` | `documentalist` | one writer for the note; the release document's **facts** only, its verdict token is the `itso`'s | spec_specialist, tester, itso |
| `T-R9` | `developer` | `state.py`/`__main__.py`/`views.py` slots, last; `completion(run_id, declared)` takes the declared names as a parameter, because `AGENT_STEPS` lives in `backends.py` and importing it from `state.py` closes a cycle (`PR-DV-05`) | tester, itso |

**Sequencing rule.** Each path has exactly one writer slot, *exclusive* or *sequenced*; a sequenced slot's later task base must contain the earlier commit (`git merge-base --is-ancestor`). Concurrent writers stay in separate worktrees cut by full SHA; `tester` and `itso` verify the **same** synchronized commit in independent sessions. A task that finds a path it does not own already modified stops and reports. `pyproject.toml` has **no writer** (`ARC-12`). **`OD-9` precedes `C1`, and its moment is "the first open of any verb, previews included"** (`PR-DB-06`): `main()` constructs `Store(workspace / ".acp-orchestrator")` **before** the verb dispatch, so `questions` is as write-capable as `create`. The copy precedes that open, and it is verified by **digest plus a read-only `quick_check`**, never by a size comparison — a measured first open moved the digest and left the byte size unchanged.

---

## 6. Acceptance checks

`cwd` is the repository root unless stated; `PY` = `../.venv/Scripts/python.exe -B` under `cd tests`. **staged** = red at the base, green at the landing; **guard** = green at the base and must stay green, so it cannot be staged; **reading** = a check no test executes, run by a person on a committed diff. **No row is called a record while pinning a live figure** — `PR-TS-07` found seven rows that were executed by nobody, and v3 labels them **reading** rather than pretending a bearer exists (`PR-TS-13`). Every row states its kind **per limb**.

### 6.1 The rows

| # | Requirement | Command | Baseline at `04d0c09` | Expected at the landing | Kind | Plant |
| --- | --- | --- | --- | --- | --- | --- |
| `AC-R01` | `R-A-20` as amended: sentence **and** every question print when the register write fails | `cd tests && PY -m unittest test_orchestration_questions.RegisterFailureTests` (new class) | **red**: `IntegrityError: register refused` escapes with stdout empty; the caught shape prints the sentence then `No open questions for <RUN>.` with the questions lost | exit `1`; stdout carries the sentence, each `Q{j}/{n}` line, one option row per option and the closing pair; stderr exactly one `Error:` line; `grep -c "def .*questions.*(" orchestration/views.py` finds **one** renderer | staged | print from the store again; and delete the `except sqlite3.Error` arm |
| `AC-R02` | a locked store is a one-line refusal, and `R-A-20` is not engaged because no step ran | `cd tests && PY -m unittest test_orchestration_phase_migration test_orchestration_questions` | **green**: the half-migration suite asserts one `Error:` line and exit `1`; the **locked-store case is new** in `test_orchestration_questions` — v2 cited `tests/test_orchestration_cli_errors`, a module that does not exist, which is the operand defect `D-09` forbids (`PR-TS-05`) | unchanged, plus the new locked-store case passing | guard | remove `sqlite3.Error` from the mapper |
| `AC-R03` | `R-A-24`: at most one marker per question, against data | `cd tests && PY -m unittest test_orchestration_questions.MarkerImmunityTests` | **red**: `  1) close (recommended) (recommended)`, `2` occurrences | one occurrence; `F-3`'s removal; width `≤ 80` | staged | a label carrying the literal; and the removal deleted |
| `AC-R04` | `RV-02`: no document carries a run-on heading | `cd tests && PY -m unittest test_docs_headings` (new module) | **red**: `grep -cE '^#{2,3} .*#{2,}' docs/*.md` → `1` in `docs/monitoring.md:89`, `1` in `docs/orchestration.md:167` — **two**; over the recursive universe it reads **three**, the third being this plan's own former heading, reworded in v3 (`PR-TS-06`) | `0` over `git ls-files 'docs/**/*.md' README.md`, with the predicate **code-span aware** (a heading token inside inline code is not a heading) and fence-aware; `CHANGELOG.md` and the two contributions records exempt with their reason; the questions heading once per repaired file | staged | three plants, each red on one predicate only: re-glue, split, delete |
| `AC-R05` | `AC-33b` (parent plan): a blocked cell cannot be softened | `cd tests && PY -m unittest test_design_checklist` | **red**: operand = `BLOCKED_SUBJECTS`'s **6** keys against **10** `blocked (BLK-WEB-RENDER)` verdict cells in `docs/design/wcag-2-2-aa-checklist.md`; evasions admitted: `compliant … satisfies`, `passes`, `compliance … demonstrated`, `satisfied` → `0` failures; `met` and `conforms` → `1` | all six red; the page's **10** blocked cells and the **27** blocked rows across the design pages stay clean; the **3** legitimate `conformance` disclaimer lines do not redden — v2's "31 other blocked rows" measured nothing (`PR-PD-06`, `PR-TS-09`) | staged | `met` (control) and `WCAG 2.2 AA compliant and fully satisfies SC 1.4.4` |
| `AC-R06` | `R-A-40`: the register is replaced as a set | `cd tests && PY -m unittest test_orchestration_questions.RegisterReplacementTests` | **red at question-set level**: recording `[a,b,c]` then `[z]` leaves `['z','b','c']`; option rows are replaced (`['z']`), which is why the row targets the question set and v1's "options likewise" is corrected (`TS11-14`) | `['z']`; options likewise; one transaction; `foreign_key_check` empty; the delete order options-then-questions; the row runs under `foreign_keys=ON` | staged | restore the per-ordinal upsert; and plant the reversed order |
| `AC-R07` | `R-A-41`: a superseded attempt does not print | same module, `AttemptScopedRegisterTests` | **red**: open attempts `[1,2]`; the block prints `Q1/2 old` and `Q2/2 new`; no shipped writer of `answered`/`withdrawn` | one attempt; superseded rows `withdrawn` in `retry()`'s transaction; the retry window prints the empty state, never a stale question | staged | delete the withdrawal statement |
| `AC-R08` | `R-A-39`: a recorded answer is not erased | same module, `RecordedAnswerTests` | **red**: `('answered','yes','operator')` → `('open',None,None)`; `foreign_key_check` empty | **one `WorkflowError`** with the fixed sentence — never a `sqlite3.IntegrityError` surfacing to the operator — raised before any delete, the row and its options intact, `INSERT OR REPLACE` gone from the recorder; the trigger is the store-side **backstop** | staged | **a raw guarded `INSERT`**, and the code fix kept with the trigger dropped. Measured correction to `DBA10-07`: a guarded upsert **can** redden — the trigger refuses `INSERT OR REPLACE` — so the code-side refusal is observable only with the trigger dropped (`PR-DV-06`) |
| `AC-R09` | the write is paid once, and its cost is as recorded | the pin pair before and after each commit; `test_spec_blob_pin` at `C8` and `C9`; `test_spec_truthup`; the id and `S1` walks | `c607f6d6…`/3498 at `5668747`; guard set `Ran 189`; parity `26 == 26`; `DECLARED_HEADINGS` **8** | two pairs; red at `C8` by design, `OK` at `C9`; **`DECLARED_HEADINGS` 8 → 9** with the heading in the same blob; `AMENDED_BLOCKS` gains `("## 21 …", 5)` and `### 11.5` reads **10** (never `11`); parity **`34 == 34`**, keywords per block exact, conditional on `W-1` | staged | revert one constant in the pin; and promote one indicative verb to `SHALL` in any of the twelve texts |
| `AC-R10` | `F-1`: the block's last two lines are the pinned pair | `grep -n 'QUESTIONS_CLOSING' orchestration/views.py`; the block tail; `cd tests && PY -m unittest test_orchestration_questions.ClosingLineTests` | **red against `F-1`**: shipped wrap `(79, 18)`; sentence `98`; header `80` | the pair read **from the constants** (`59`/`38`, `sum + 1 == 98`); clause, `docs/monitoring.md:103`, `docs/orchestration.md:181` and the two design pages agree byte for byte, each by its own task | staged | change one constant's width |
| `AC-R11` | `F-2`: no line above 80 for any stored ordinal, and `_wrap` gone | `cd tests && PY -m unittest test_orchestration_questions.OrdinalTotalityTests`; `grep -rc '_wrap' orchestration/` | **red for a TEXT ordinal**: a 200-character value prints a `221`-column line; **green for every `INTEGER`** (largest budget `43`); `_wrap` present at `views.py:114` | `-` outside `1..999`; no line above 80; `_wrap` absent | staged | a TEXT-ordinal fixture through a store write |
| `AC-R12` | `RV-17`/`RV-18`'s arithmetic is a guard, not a staged row | `cd tests && PY -m unittest test_orchestration_questions.OrdinalBudgetTests` | **green**: budgets `74/73/72/71` for `99/999/1000/12345`; the 64-bit ceiling gives `43` ≥ the 17-column mask floor | the same assertion over `1..999` | guard | none is possible — that is the finding |
| `AC-R13` | the record is complete and the cells are change-controlled | `git diff 04d0c09..HEAD -- docs/plans/ \| grep -cE '^\+\| AC-'`; §0.1's row set; `grep -c '^## ' docs/tasks/orchestrator-gui.md`; the retention table | **red**: v1 changed `5` cells with `0` table rows; the note has `10` sections; the inventory has no lifetime column | `0` unexplained cell changes; every change named; §0.1's id set equals the diff's; one row per corpus of §3.17.1 with its lifetime and its bytes-survive cell | staged | edit one cell with no delta row; delete one retention row |
| `AC-R14` | `ARC9-R-10` and `D-16`: a run whose step set is not the declared set is not delivered | `cd tests && PY -m unittest test_orchestration_state` on a fixture that is a real `task/*` repository with `deliver` patched | **red**: **control limb first** — six `passed` rows give `deliver` count `1` and `current_task_branch` non-`None`; the poisoned run prints `Run completed.`, exit `0`, count `1`; a renamed six-row run also gives `current() → None` | control `1`; poisoned `0` with one `Error:` line and exit `1`; renamed `0`; an unmapped kind `0` | staged | remove the `completion()` call; and the deletion itself is the fixture. The control limb is asserted first, because `current_task_branch` returns `None` on a plain temporary workspace and the row would otherwise pass vacuously (`TS11-03`) |
| `AC-R15` | no console verb is documented read-only | `grep -n 'read-only' docs/monitoring.md docs/orchestration.md docs/design/agent-monitoring.md README.md`; `cd tests && PY -m unittest test_release_docs` | **red**: claims at `docs/monitoring.md:130`/`:133`/`:183`, `docs/orchestration.md:311`/`:417`, `README.md:242`, `docs/design/agent-monitoring.md:65`; the verb migrates a pre-landing store | each claim qualified by its **subject** (the pattern at `docs/monitoring.md:122`); `AD-04` transcribed; the migration asserted **positively** | staged | plant a "read-only"; and a row asserting no digest movement |
| `AC-R16` | the counts are a shape, not constants | the full suite; the guard set; per module | `Ran 1566`, `OK (skipped=11)`; guard `Ran 189`, `OK`, `28/12/46/28/21/54` | the landing's own `(N, S, {module: count})` satisfies: guard total equals its per-module sum, every delta is attributable to a module a row names, `N` never falls, `S` never rises without a named skip | record — **no pinned literal**, which is what `TS11-07` found in v1 | — |
| `AC-R17` | `F-5`: the fold renders the request's accents, ahead of the budget | `cd tests && PY -m unittest test_orchestration_questions.AccentFoldTests`; the artefact rows | **red**: `_fit("Où est le dossier ? décision — «ok»", 60)` → `'O? est le dossier ? d?cision ? ?ok?'`; `count("?")` = **6** for **5** non-ASCII characters, because the fixture carries a literal `?`; the 60-`…` label measures `60` columns against budget `61` | count of `ord(c) > 126` is `0` on the mapped fixtures and `1` for one unmappable character; longest line `≤ 80` on the 60-`…` label; the fold ahead of `truncate` | **staged** for the mapping (red today, `?` printed); **guard** for the width limb (already green — a fold applied late measures `180`) | restore `?`; and move the fold after `truncate()` |
| `AC-R18` | the prompt and the block are one pipeline, two layouts | `cd tests && PY -m unittest test_orchestration_questions.PromptTests` (patches `input`) | **red**: `ask_operator` echoes the seed **twice**, carries `4` non-ASCII characters and **no** marker; it is outside every shaper | **(1)** one renderer per unit — `views.question_line(...)` and `views.option_row(...)` — which `questions_text` and `ask_operator` both call; **(2)** the prompt's lines for one record equal the block's lines for the same record, mask, fold, clip, width and marker included; **(3)** `0` characters `ord(c) > 126`, every line `≤ 80`, the endorsed row marked exactly once; **(4)** **negative limb**: the prompt carries neither the header nor either line of `F-1`'s pair — v2's "byte for byte" would have made the prompt print "nothing is answered from this command" immediately before answering from it (`PR-PD-02`, `PR-DV-09`) | staged | a local re-implementation of the masking in `__main__.py` (`TS11-06`) |
| `AC-R19` | the plan carries its own delta, its revision and its pin instructions | `head -1 docs/plans/orchestrator-gui-remediation-plan.md`; `grep -c '^| [0-9]* |' …`; the id-set equality of §6.3 | **red**: v1's `head -1` reads "revision v1" and it has **no** delta table (`grep -c delta` → 2, both unrelated) | H1 reads "revision v2"; the delta table's id set equals the diff's changed-cell id set, `0` unexplained; the Approval row states what approval binds and that a text cannot carry its own hash | staged | add a cell with no delta row; re-read `head -1` |
| `AC-R20a` | `D-18`, review-phase instance: the sessions' verdicts are recorded before submission | `grep -n 'review-phase' docs/plans/orchestrator-gui-remediation-contributions.md`; the verdict rows | **red at v2**: no review-phase record existed; the only content-bearing record was Annex A at `2df8299c…`/3304, four writes stale | one row per session with role, verdict and the blob it binds, written **before** the plan is submitted — this file's companion carries it | staged | delete one verdict row |
| `AC-R20b` | `D-18`, approval-phase instance: the cycle's verdicts are recorded at the blob they bind | `grep -n 'Gate record' docs/tasks/orchestrator-gui.md`; the block's six fields | **red**: no such block; `grep -c 'Gate record'` → `0` | one block, one path, committed as **`C0`** — the first commit after approval, naming the approval commit by full sha — re-issued at the new blob with blob, commit, issuer, UTC stamp, per-gate verdict and what each admits or withholds | staged | change one digit of the recorded sha256; delete one verdict |
| `AC-R21` | `AN-R-24`: the request is traced, and the operator's own element is named | `grep -c '^- ' spec/orchestrator_gui.fr.md`; §2.5's rows; the `:38` row's evidence cell; `grep -c host_bridge spec/orchestrator_gui.md spec/orchestrator_gui.fr.md` | **red**: `20` bullets and `0` disposition rows; the element at `:38` is named in no plan; the script is cited at `fr:105` and `en:96` and absent (`0 0`) | one row per bullet, `20` of `20`, each with a disposition and an evidence pointer; the `:38` element named with its backend precondition; the absent script named in **both** mirror paths, by path. The operand **excludes this plan**, which v2's did not — its own row was a hit (`PR-AN-05`) | staged | delete one row; delete the `:38` row |
| `AC-R22` | the preview is reproducible by a person | `git ls-files docs/design/demo/`; the one command of §4.1; the seeded root's `AGENTS.md` sentinel | **red**: neither seed exists, and no increment's path list named one; v2's `P-1` cannot run (`PR-AN-02`) | both seeds **tracked** and **staged** on `git ls-files docs/design/demo/questions_fixture.py` → `1` and `…/refused_register.py` → `1`; the printed commands reproduce `P-1` and `P-2` from the seeded root, never from the repository root, with the CRLF normalisation named | **staged**, not a record (`PR-AN-03`: v2's record kind measured nothing) | delete one path from an increment and redden the row |
| `AC-R23` | `DBA10-01`, `R-A-27`: a register-only store acquires its guard | `cd tests && PY -m unittest test_orchestration_questions` with the **pre-guard population** fixture; `SELECT count(*) FROM sqlite_master WHERE type='trigger'` | **red**: `0` triggers in, **`0` out** — the presence read is a table-set test, so the guard is never created; measured on the live store's own population (10 tables, the partial index, **0** triggers) | **non-vacuity floor asserted first** (`0` before the reopen), then exactly one trigger after one `Store()` open, then a third open still `1` and no error, `foreign_key_check` empty, `PRAGMA application_id` unchanged; **and the presence read decides existence from `sqlite_master` alone** — with `set_trace_callback` recording every statement of one open, none names a stored object's body | staged | the **pre-guard fixture** is the discriminating limb (`register_script()` is self-referential: it gains the trigger the moment the fix lands, `PR-DB-01`); plant the removal of the per-object read |
| `AC-R24` | `R-A-38`: the inventory names each corpus, its mask, its lifetime and the fate of its bytes | §3.17.1's table; `grep -c 'attempts.result' docs/tasks/orchestrator-gui.md`; the sentinel probe | **red for the document limb**: four false rows and six missing corpora, `attempts.result` — an **unmasked** free text — absent; **green for the behaviour limb**: `secure_delete` `0`, a sentinel survives the grant's deletion (`1`) and `VACUUM` clears it (`0`) | one row per corpus including `attempts.result`, `runs.request` and `steps.args` ending at `drop run`, `tokens.id` deleted only by `drop run`, the rotation archives named, `run_env.value` disclosed with the `VACUUM` pass, `questions.answer` marked "no producer" | **staged** for the document limb, **guard** for the behaviour limb | delete one row; delete the `VACUUM` sentence |
| `AC-R25` | `R-A-20`'s amendment is measured, not just written | `grep -n 'R-A-20' spec/acpgen_and_monitor.spec`; `cd tests && PY -m unittest test_orchestration_no_stdin test_orchestration_questions.RegisterFailureTests` | **red**: the clause's `*Check:*` names only `--no-stdin`, and no test of the nine classes covers the refused-write path | the `*Check:*` states both limbs; the two suites assert them; the clause keeps one `SHALL` and one keyword | staged | delete the failure limb from the `*Check:*` |
| `AC-R26` | `R-A-32`'s `*Check:*` is a token predicate over the prose, not a scene | `grep -c conformance` / `grep -c conforms` on the Part A `## 20` window; `cd tests && PY -m unittest test_spec_truthup` | **red**: `conformance` `2`, `conforms` `0`, so v1's needle made the limb vacuous | the predicate names the forbidden vocabulary **without writing the literal** `conforms` in the block, because `test_the_part_a_twenty_section_state_no_unmeasured_claim` asserts its absence there; the window it reads is stated; `0` claim-bearing occurrences; the section's own acceptance paragraphs removed | staged | restore the word the clause forbids |
| `AC-R27` | `R-A-34` records a consultation, and the inheritance carries its bars | the record's shape; `grep -c 'never by a later plan' docs/plans/orchestrator-gui-remediation-plan.md docs/plans/orchestrator-gui-reentry-plan.md` | **red**: v1 carries `0` of the three bars (v8 carries `1`); no table with one row per source exists for the interpreter and SQLite identifiers | one row per source with URL, UTC stamp and result; the dated KEV row cited with `catalogVersion 2026.12.04`; the three bars present; one row asserting the inheritance and its reopen condition | staged | replace the dated KEV row with `clean`; delete one bar |
| `AC-R28` | `R-A-37`: the audit prefix is bounded by the one writer | `grep -rn 'INSERT INTO audit' orchestration/*.py`; `PRAGMA table_info(audit)` | **no producer** (`0`), the column is bare `TEXT`, `token_prefix` is `8` hex when written by hand and `64` hex survives | the clause states the bound, forbids the full digest, and states it does not bind until a producer exists; the writer that arrives enforces it | record today; **staged** at the first producer | write a `64`-character prefix through a test writer; the row reddens on the bound |
| `AC-R29` | `R-A-35`/`-36`: a disclosure names its preconditions, and an in-range High blocks | the release document's security-status row; the precondition table; `grep -c 'disclosed' docs/releases/v2.3.0.md` | **red**: the row names `2df8299c…`/3304; `CVE-2026-119371`'s scoping rests on a call-site search alone while the vector's second precondition is met by the `777` store | one disposition per in-range identifier (`out of range`, `time-bound acceptance`, `mitigation only`), no bare `disclosed`; each precondition with its measurement; the Medium limb stated | staged | delete one disposition; delete one precondition clause |
| `AC-R30` | the census: every text of the write carries its row, and every row its plant | the §6.3 map; `grep -oE 'AC-R[0-9]+' … | sort -u`, expanded for the abbreviated `` `R-A-35`/`-36` `` form; `KEYWORD_RE` over the new section | **red** as v2 stood: five of twelve texts carried no row, `AC-R14`, `AC-R16`, `AC-R23`, `AC-R24` carried a limb that could not fail, and the abbreviation hid `-36` from a `grep` census | each of the twelve texts carries at least one row with a command, a baseline and a plant; every row's kind is stated **per limb**; the new section carries **exactly 5 keywords for 5 items**; no row pins a live figure, and the seven rows no test can execute are labelled **reading** | staged | delete one row; make one plant vacuous; promote one indicative verb |
| `AC-R31` | the plan's change control has a bearer | `cd tests && PY -m unittest test_plan_change_control` (new module) | **red**: no test reads the plan; `grep -rln 'orchestrator-gui-remediation-plan' tests/` → `0` | the module parses §0.1 and §6.1 and asserts the id-set equality over a committed diff, `0` unexplained, and that H1 names the revision | staged | edit one acceptance cell with no delta row |
| `AC-R32` | the nine texts §3.2 does not print are printed and hash-pinned before code lands | `grep -n 'R-A-2[0479]' …` and the hash rows in the `C1` commit; `git show C1:docs/plans/…` | **red**: eight of twelve were named only (`ITSO2-04` partially paid) | at `C1`, the nine texts appear with one keyword each and a hash row per text, before any code commit | staged | delete one hash row; change one text byte under its hash |
| `AC-R33` | `D-20`, `PR-OD-06`: the note's revision plan and the operator-decision follow-up report exist | `grep -n 'on four writes' docs/tasks/orchestrator-gui.md`; the register rows | **red**: the note's §6 heading pins the live count `four writes`, falsified by this cycle's own write; no decision register row exists; no follow-up report exists | the heading carries no literal count; one register row per decision (question, answer, determining rule, clauses modified) marked "determine before next run"; the report handed to the `spec_specialist` | staged | restore the literal count; delete one register row |

**Withheld:** `ARC9-R-08`'s row (§8.3); `RV-18`'s plant is withdrawn as vacuous (`TS10-R-11`). No withheld row stands in for an obligation a staged increment lands — and **`R-3` enlarges that class's reachability** rather than shrinking it (`PR-AR-07`), because it mints the tree's first stored object and the console compiles it on every questions write. The interrogation of the poison payload against a **post-`R-3`** store is therefore note evidence the cycle owes, not an `AC` row it holds.

### 6.2 The nineteen reconciliations applied to the specialists' sets

1. **`RV-01` split in two** (`TS10-R-01`) — adopted: `AC-R01` staged, `AC-R02` a guard.
2. **`RV-18`'s plant refused** (`TS10-R-11`) — adopted: `AC-R12` is a guard; the reachable breach is the **TEXT** ordinal, staged by `AC-R11`.
3. **`AC-30`'s `clarification loop → 0` limb refused as vacuous** (`TS10-R-20`) — adopted: the row cites the two assertions that already ship.
4. **The `(59, 38)` pair refused until stated** — adopted by stating it: `F-1` is frozen in §3.3, gated by `product_designer` before `R-5` writes it, and `AC-R10` reads the constants.
5. **`ARC9-R-08`'s crash row refused** — **not resolved here** (§8.3): the row is withheld and the control is assigned to `I9`.
6. **The plan must carry its own delta** (`TL10-01`, `TS11-01`, `DOC10-01`) — adopted: §0.1, `AC-R19`, and §6.3's id-set equality. This is v2's own payment of the finding, not a promise.
7. **The five questions become five `OD-*` with answers** (`TL10-02`, `OPD10-03`) — adopted: §9, with the one signature the delegate may not give.
8. **The tester's `PLAN-REJECT` is not cleared by the plan's own sentence** (`TL10-03`) — adopted: the `tester` ruled the re-cut in wave 4 and its verdict stands in §7.1; §6.3 makes the payment mechanical, and §8.4 records it as an open gate rather than a passed one.
9. **Sixteen fixes and fourteen additions** (`TS11-02`, `-03`, `-04`, `-05`, `-06`, `-07`, `-08`, `-09`, `-10`, `-11`, `-12`) — adopted into the rows they name, each with the limb that can fail.
10. **`AC-R10`'s three-owner gap** (`TS11-13`) — adopted: the four carriers are assigned, `docs/` to `T-R4`, the pages to `T-R6b`.
11. **`RV-08`'s reproduction** (`TS11-14`) — adopted: the row targets the question set; the option rows are replaced and the plan says so.
12. **The texts printed and hash-pinned** (`ITSO2-04`) — v2 printed three of eleven and claimed all were pinned; **restruck in v3**: §3.2.1 prints the three new-section clauses in corrected modality, `AC-R32` requires the other nine printed and hashed at `C1`, and `ITSO2-04` is recorded as paid **there**, not at submission (`PR-TS-04`, `PR-SS-08`).
13. **The gate record named by path and declarant** (`SS10-01`, `TS11-09`) — adopted at v2: `D-18`; **recut at v3 into two instances** (`AC-R20a`, `AC-R20b`), because a record that lands at `C11` cannot certify an approval it follows.
14. **The delta table is generated, not asserted** (`PR-TL-01`, `PR-DOC-01`, `PR-PD-05`, `PR-TS-01`) — adopted: §0.1 comes from the cell diff, `AC-R31` gives it a bearer, and the three divergent censuses are recorded as the finding they are.
15. **Approval is not an `OD`** (`PR-OD-01`, `PR-TL-02`, `PR-TS-08`) — adopted: `OD-5` withdrawn, `D-21` stated, §9 recut.
16. **The parity texts carry one keyword each** (`PR-SS-01`, `PR-DV-01`, `PR-TS-03`) — adopted: §3.2.1 rewritten, rule `W-1` stated, `AC-R09` made conditional on it.
17. **The block arithmetic is `7 → 10` and `## 21` carries `5`** (`PR-SS-02`, `PR-TS-02`, `PR-AR-09`, `PR-DV-02`) — adopted in §3.1, §3.8 and `AC-R09`.
18. **The register's mechanism gets a clause** (`PR-DB-03`) — adopted: `R-A-27` is the fourth amendment, so `AC-R23` measures a requirement instead of a behaviour nothing states.
19. **Neither preview ran, and no task owned the seed** (`PR-AN-02`, `PR-AN-03`, `PR-AN-04`, `PR-DV-07`, `PR-DB-09`) — adopted: §4.1 rebuilt around two tracked fixtures with owners, `P-2` withdrawn as a contention preview, `AC-R22` staged.

### 6.3 The census: twelve texts, their rows, and the id-set equality

| Text | Kind | Rows |
| --- | --- | --- |
| `R-A-20` (amended) | amendment | `AC-R01`, `AC-R25` |
| `R-A-27` (amended) | amendment | `AC-R23` |
| `R-A-24` (amended) | amendment | `AC-R03`, `AC-R10`, `AC-R11`, `AC-R17` |
| `R-A-32` (amended) | amendment | `AC-R26` |
| `R-A-34` | mint | `AC-R27`, `AC-R20` |
| `R-A-35` | mint | `AC-R29` |
| `R-A-36` | mint | `AC-R29`, `AC-R09` |
| `R-A-37` | mint | `AC-R28`, `AC-R24` |
| `R-A-38` | mint | `AC-R24`, `AC-R13` |
| `R-A-39` | mint | `AC-R08` |
| `R-A-40` | mint | `AC-R06` |
| `R-A-41` | mint | `AC-R07` |

**The mechanical check** (`AC-R30`, and `AC-R31` for the half that can be executed): every id in §3.1 appears in this table and carries at least one row above; every row in §6.1 carries a command, a baseline and a plant, or is labelled **reading**; and the id set of §0.1 equals the set of `AC-R` ids the diff actually touches. The second half is no longer a promise: `tests/test_plan_change_control.py` parses §0.1 and §6.1 and asserts the equality over a committed diff, because "a plan must carry its own delta" measured by the role that writes the plan is `TL10-05`'s defect at document scale. A landing that changes an acceptance cell without a delta row reddens it, and so does a delta row for a cell that did not move.

---

## 7. Role contributions — what each gave, and where it stands

### 7.1 The eleven sessions that produced v1

These verdicts are the **record of v1**. v2 was written to answer them and **no session had reviewed v2** when it was submitted; the ten re-rules that did are §7.5, and they are the verdicts the gate record of `D-18` carries.

| Role | Contribution | Verdict |
| --- | --- | --- |
| `team_lead` | `TL10-01`…`-06` and four rulings: a revision with no delta cannot be approved; five decisions with no `OD-*` and no delegate; the plan was submitted over the `tester`'s refusal; three v8 gates unpaid; `RV-12`'s check has no owner but the writer it measures; `AC-30`/`AC-33b` sit outside the declared id spaces. Rulings: `Q2`/`Q4` are the `itso`'s, `Q5` the `product_designer`'s plus a spec text, `Q1` an obligation of the validate step, `Q3` an `architect` option with an operator authorisation only | Delivered. **No nested delegation (sixth session)**; its assignments were dispatched from the primary thread. **REJECT v1 as approvable**; §0.1, §9 and §6.3 are its conditions |
| `analyst` | `AN-R-22`…`-27`: per-increment person outcome with a reproducible preview; the accent question settled in-plan; the request traceability current and the operator's own element named; dispositions must name the increment that owns the file; the mirrors cite an absent script; `R-8`/`R-9` deliver no user outcome | Delivered. **FUNCTIONAL: REJECT for approval**; §2.5, §4.1 and §3.15 are the payment |
| `spec_specialist` | `SS10-01`…`-03` and the rulings: **eight** ids not nine, because `R-A-42` duplicates `R-A-20`; `R-A-37`/`-38` move to `## 21`; `F-5` printed with its order and its check; the delta and approval cells' shape; **no verdict binds at `c607f6d6…`/3498**, so the plan must record its own | Delivered. **Specification: `REJECT`** — admits the three amendments and `F-5`; withholds the mint until it is a minted `OD` and `SS10-01`…`-03` are paid. §3.1, §3.2.1, §3.18 and §9 pay them |
| `itso` | `ITSO2-01`…`-09`: the in-range census does not reconcile and is asserted, never evidenced; **the KEV consultation already exists** with `catalogVersion 2026.12.04`, so `Q1` is coverage and currency, not an operator act; a High has no unreachability exemption, so closing a precondition is not a lift; the clause texts were never printed; the release token names a blob four writes stale and `R-7` has no `itso` gate; the `SE-2` reading avoided the trigger; no increment opens a listener, route or secret | Delivered. **`WITHHELD`** at `c607f6d6…`/3498, and it states that its verdict **does not gate plan approval**. `R-5` voids every verdict at the old blob; the re-verdict is owed at the new blob |
| `product_designer` | `PD2-01`…`-09`: the recommended accent option was unpaid and no increment owned the character rule; `F-5` frozen with numbers (9 `?` for a fixture typing 1); one pipeline, two layouts; the row-scoped conformance predicate and six evasions; six blocked cells not five; both `F-1` forms wrap to two lines; design pages have one writer | Delivered. Impact **material**. **Design: `REJECT for approval`**; §3.3, §3.15, `R-10`, `R-6a`, `R-6b`, `AC-R05`, `AC-R17`, `AC-R18` pay it |
| `architect` | `ARC10-R-01`…`-09`: completion has two sites and the poisoned run is byte-identical to the honest one, so `R-9` must be a delivery precondition; the declared set is recorded nowhere, so `AD-05` is minted and the predicate fails closed; `AD-01`'s inheritance dropped three bars and carried no row; `AD-03` cites a pragma the tree never sets; `F-1`'s carrier is `R-6`, not `R-1`; the fold's boundary is `transcripts.py` and needs its own increment; order and parallel paths | Delivered. **Architecture: `REJECT for approval`**; §3.6, §3.16, `R-10`, `R-9`, `AC-R14` pay it |
| `developer` | `DEV10-01`…`-10`: `R-1` needs the single renderer `R-2` introduces; `R-A-39`'s trigger contradicts `AD-03`; the interactive prompt echoes a shaped secret; no increment owned the fold's documents; `F-5` unfrozen; the changing assertions named by module and line; `AMENDED_BLOCKS` and parity; the preview seed must be tracked; `R-1`'s preview is a driver; `R-6` needs splitting | Delivered. **Development feasibility: `REJECT` as cut, approve on a re-cut** — `R-2` first, the shared renderer, `DEV10-02` settled, `F-5` with numbers, `R-6` split. All five are in §4 |
| `dba_dwh_specialist` | `DBA10-01`…`-08`: the migration's presence read is a table-set test, so a register-only store **never** acquires its guard; a lifetime must say whether the bytes survive the row; the prefix bound has no schema constraint and no producer; the replacement names both statements in FK order; the refusal belongs inside `write()`; a guarded upsert cannot redden; a pre-landing store needs a verified backup; pipeline impact nil, measured at import, file and schema level | Delivered. **Data: `REJECT`** — `DBA10-01`…`-03` blocking; `D-04`'s and `D-10`'s mechanisms were unbuildable as v1 wrote them. §3.4, §3.10, §3.17, `R-3`, `AC-R23` pay it |
| `tester` | `TS11-01`…`-14`: the reviewed artefact did not exist at the reviewed base; five of eleven texts had no row; `AC-R14` is vacuous without a real `task/*` fixture; a `count("?")` cannot carry the fold row; the width limb is green at base; `AC-R18` admits a second masking pipeline; `AC-R16` pins live figures; `AC-R05`'s operand is ambiguous; `AC-R19`/`-20` pin an artefact that does not exist; `AC-R24` mixes a staged limb with a green one; `AC-R23`'s `count == 1` passes without the read; `AC-R21` needs an operand; `AC-R10`'s carriers span three owners; `RV-08`'s reproduction is at question-set level | Delivered. **`PLAN-REJECT` stands** on `TS11-01`…`-12`; §6.1 pays each, §6.3 makes the census mechanical, and **§8.4 records the verdict as an open gate, not a passed one** |
| `documentalist` | `DOC10-01`…`-08`: the delta table's seven columns and its scope ruling; the note's revision plan, including the live count in its §6 heading; traceability lives in the plan and evidence in the note; the heading module's three predicates and three plants (`2` today, not `4`); the retention table with lifetimes and the bytes' fate; `questions.answer` has no producer; the release document must append four pairs and re-anchor the token verbatim; both mirrors must move together and the absent script is a host-side prerequisite | Delivered. **Reject v1's documentation half**; §0.1, §2.5, §3.17, §3.18, `R-4`, `R-5`, `R-7` pay it |
| `operator_delegate` | adopted the five recommended options (`OD-5`…`OD-9`) and recorded, per decision, what it authorises and what it does not; `OPD10-01`…`-05`: the plan must pin its own text, must not cite an id the write neither mints nor amends, must name the acceptor of a security risk as the human operator, must carry the scope column per `OD`, and must say whether `R-9` lands with a clause | Delivered. **One signature reserved**: the time-bound acceptance of `OD-7` is the operator's, not the delegate's. `OPD10-01`…`-03` are paid by §0.1, §3.1 and §9; `-04`/`-05` by §9's scope column and by §9's note on `R-9` |

### 7.2 Availability, independence, and the one role reused

**No required role unavailable, at either attempt.** The `team_lead`'s runtime exposes no delegation tool, so the waves were dispatched from the primary thread; `AGENTS.md` names that as the client-side fallback ("If the client limits delegation to the primary thread, that thread dispatches the Project Lead's assignments"), and the `team_lead` ruled at this step that it is a **client routing limit, not an unavailable role** — the role was available and delivered. Counting the session number as a plan defect is dropped for that reason.

**The `itso` was reused, not re-consulted, and the plan says so rather than implying a fresh review.** Its `WITHHELD` verdict at `c607f6d6…`/3498 stands and its findings are dispositioned (`OD-6`, `OD-7`, `R-A-34`…`-38`). Two conditions make that lawful rather than convenient: v3 adds **no new security subject** to the text — the `## 21` clauses keep their subjects and change only their modality — and the verdict is one this step **may not lift**; a re-verdict is owed at the new blob after `R-5`, and it will read `WITHHELD` again unless `OD-6`/`OD-7` move the components out of range. If `OD-10` changes the `SE-2` disposition, that re-verdict precedes the landing.

One **source** gap carried from earlier records: the CISA KEV feed and the PSF `www` pages refused automated access in the consultations of `2026-12-05`/`-07` (`docs/dependency-advisories.md`, the release cut's note §7.5). **Neither attempt made an external request**, and neither claims a consultation of its own.

**Independence.** Twenty-one separate sessions, each briefed with its role id, its profile path, `AGENTS.md` and the base commit, none sharing a context with another; the primary thread reproduced every blocking claim it relied on itself and labelled the rest as reported. `tester` and `itso` sign the same commit only at integration, and at this phase neither has signed one.

### 7.3 Per-increment design impact — one predicate, and no increment is impact-free

v2 classified by feel: `R-4` was "none" while it rewrites the very sentences that state the block's form, and the five rows it called material were exactly the five that carried a `product_designer` gate. The predicate v3 uses, one sentence: **material** = changes a printed byte a person sees on the happy path, or the gated text of the form; **narrow** = changes bytes only on a failure path, or the record that governs the form; **none** = changes no byte the design dimension gates.

| Increment | Impact | Reason | Design gate |
| --- | --- | --- | --- |
| `R-10` | **material** | Changes printed bytes twice: accents fold instead of `?`, and the interactive prompt gains mask, width and marker | `product_designer` |
| `R-2` | **material** | Changes printed bytes on the row a person reads, including the prompt, which shows no marker today | `product_designer` |
| `R-1` | **narrow** | Happy-path bytes unchanged; the failure path prints the sentence, every question and an `Error:` line where nothing printed before | **`product_designer`** (added: it prints) |
| `R-3` | **narrow** | The form is untouched; *which* questions print changes, and the counter `n` must equal the printed count | **`product_designer`** (added) |
| `R-6a` | **material** | `F-1`, `F-2` and the deletion of `_wrap` change the block's bytes | `product_designer` |
| `R-4` | **narrow** | **Not "none"**: it rewrites the three sentences that state the block's form, one of them (`docs/monitoring.md:114`) the accent policy the fold reverses | **`product_designer`** (added) |
| `R-8` | **narrow** | No operator-facing bytes; it is the evidence vocabulary of an artefact the design role owns | `tester` verifies, `product_designer` owns the artefact |
| `R-5` | **material** | Pins the block's presentation, so its gate compares bytes to a wording that must exist first — hence §3.3 and the inversion | `product_designer` |
| `R-6b` | **material** | The four pages state the pair, the marker rule, the ordinal rule and the fold | `product_designer` |
| `R-7` | **narrow** | One disclosure row, one design sentence, one gate record | `tester`, `itso` |
| `R-9` | **narrow** | A refusal sentence on `run_steps`, where `AC-R14` records today's `Run completed.` — the `error-line` component, not "none" (`PD2-05`) | **`product_designer`** (added) |

Count: **5 material, 6 narrow, 0 none.** A no-impact finding would be wrong for every one of the eleven (`PR-PD-01`). Nothing measured v2's classification, which is why it drifted; `AC-R31` does not measure it either, and v3 says so rather than adding a row that would only re-assert the table.

### 7.4 The six ID spaces

Each finding id belongs to exactly one document and every citation names its document inline. v1's ids (`TL9-*`, `AN-R-01`…`-21`, `PD-R-*`, `SS9-*`, `ITSO-R-*`, `DEV9-*`, `DBA9-*`, `ARC9-*`, `TS10-*`, `DOC9-*`) are cited as the record of an earlier step and are not re-minted; this revision's are `TL10-*`, `AN-R-22`…`-27`, `SS10-*`, `ITSO2-*`, `PD2-*`, `ARC10-*`, `DEV10-*`, `DBA10-*`, `TS11-*`, `DOC10-*`, `OPD10-*`; this document's decisions are `D-01`…`D-19`, its frozen texts `F-1`…`F-5`, its rows `AC-R01`…`AC-R30`. `AC-30`/`AC-33b`, when cited, name their parent document — v2 promised this and cited all three bare at lines 127, 440 and 473, plus a fourth at 511 (`PR-TL-05`, `PR-DOC-09`, `PR-TS-12`); v3 names them. The **sixth** space is the review step's: `PR-TL-*`, `PR-AN-*`, `PR-SS-*`, `PR-PD-*`, `PR-TS-*`, `PR-DOC-*`, `PR-AR-*`, `PR-DV-*`, `PR-DB-*`, `PR-OD-*`. **`OD` ids are document-scoped too**: `OD-10`…`OD-14` are already borne by other plans, so every `OD` row in §9 names the document that owns its id (`PR-OD-07`).

### 7.5 The ten re-rules on v2 — the verdicts the gate record carries

Three waves, ten sessions, one question each: *did v2 pay the findings you recorded, and is it approvable now?* **All ten returned `REJECT`.** Each verdict is the session's own, on bytes it re-measured; the primary thread reproduced the blocking ones independently and marks the rest as reported.

| # | Role | Verdict on v2 | Its blocking findings at this step | Disposition in v3 |
| --- | --- | --- | --- | --- |
| 1 | `team_lead` | **REJECT** | `PR-TL-01` the delta table's own check is false (14–15 of 16 changed rows, 4 named); `-02` approval cast as a self-resolving `OD`; `-03` the fold deferred past submission; `-04` approval over a live `PLAN-REJECT`; `-05` bare foreign ids; `-06` a sixth operator act unnamed; advisory `-07`…`-10` | all but `-04` fixed; `-04` recorded open (§8.4) |
| 2 | `analyst` | **REJECT** | `PR-AN-01` the promised outcome is inexact in three directions; `-02`/`-04` neither preview is runnable (`main()` needs `<cwd>/AGENTS.md`, and the contention preview cannot print); `-03` no increment owns the seed; `-05`…`-09` a self-referential operand, an overstated substitute, three censuses, the C5 pair | fixed in §2.5, §4.1, `AC-R21`, `AC-R22` |
| 3 | `spec_specialist` | **REJECT** | `PR-SS-01` the printed texts carry 12 keywords for 3 items; `-02` `R-A-20` is in `### 11.5`, so `### 11.5` goes `7 → 10`; `-03` the `## 21` title is never printed and two possible titles mint a stray locator; `-04` `SE-2` has expired and has no `OD`; `-05` the fold deferred; `-06` the plan will not state its own pin figures; `-08`/`-10` a hash row that does not exist, a limb that cannot fail | fixed in §3.1, §3.2, §3.2.1, §3.5, §0.1's closing block |
| 4 | `product_designer` | **REJECT**, and **its contribution matches the scope** | **Scope check (the question this step must answer):** the whole of `PD2-01`…`-09` concerns bytes the console prints and the design record that governs them; nothing in it lands a route, a renderer, a listener or a served surface, and v2 §2.4 names the only plausible drift. **No drift.** Blocking: `PR-PD-01` `R-4`'s "none" is false and three increments carry no design gate; `-02` `AC-R18`'s "byte for byte" is self-contradictory; `-03` the gate record has no artefact at approval and no plan-step field; `-04` three request elements mishandled (a v8 **refusal** softened into a deferral, four empty evidence cells, a substitute that is not a profile browser); `-05` the delta in its dimension | fixed in §7.3, `AC-R18`, `D-18`, §2.5, §0.1; **no-impact finding: none**, and v3 states that for all eleven increments |
| 5 | `tester` | **`PLAN-REJECT` — not cleared** | `PR-TS-01` the delta; `-02` the block arithmetic; `-03` the keyword parity; `-05` **`AC-R02` cites a module that does not exist**; `-06` `AC-R04` reddened by this plan's own heading; `-07` `R-3` mints the tree's first stored object while the crash row is withheld; `-08` the inversion understated; `-13` seven rows have no bearer | fixed except `-07`, which is recorded with the payload interrogation as note evidence |
| 6 | `documentalist` | **REJECT** | `PR-DOC-01` the census; `-02` 23 cells say "measured at `04d0c09`" for values that exist only at `7d2f10f`; `-03` the note has no revision plan and its §6 heading pins a live count; `-04` the gate record needs two instances; `-05` four false rows and six missing corpora; `-06` `AC-R04`'s universe; `-08` "both mirrors" names nothing | fixed in §0.1, §3.17.1, `D-18`, `D-20`, `AC-R04`, §5 |
| 7 | `architect` | **REJECT** | `PR-AR-01` `D-16`'s site count (one print site, **three** determinations, one already fail-closed); `-02` `AD-05` minted twice for two subjects; `-03` §2.4 calls `R-A-41` refused while §3.1 mints it; `-04` the content reading and "`DECLARED_HEADINGS` unmoved" cannot both hold; `-05` `R-9` cites no norm; `-06` set equality admits a fabricated step set; `-07` `R-3` enlarges the withheld class | fixed in §2.4, §3.5, §3.6, §3.16, `AD-06`, `AC-R23`; `-07` recorded |
| 8 | `developer` | **REJECT as written**, buildable on its eight edits | `PR-DV-01`/`-02` the parity and the arithmetic; `-03` `AC-R04`; `-04` the shaped secret reaches the agent prompt and `backends.py` is owned by nobody; `-05` `completion()` cannot import `AGENT_STEPS`; `-06` `AC-R08`'s plant premise is false; `-07` neither preview runs and the seed has no owner; `-08` `AD-05` minted twice; `-09` `AC-R18`; advisory `-10`/`-11` | all eight applied: §3.2.1, `AC-R09`, §3.1, `AC-R04`, §4 `R-10`, §3.16/`R-9`, `AC-R08`, §4.1 |
| 9 | `dba_dwh_specialist` | **REJECT** | `PR-DB-01` `AC-R23`'s fixture is self-referential; `-02` the naive per-object read makes **every** register-only store unopenable; `-03` the mechanism is pinned in no clause; `-04` `R-A-39`'s guard covers `INSERT` only; `-05` the inventory's four false rows and six corpora; `-06` `OD-9`'s mode limb is unsatisfiable here and its moment is wrong | fixed in §3.1 (`R-A-27`), §3.4, `AC-R23`, §3.17.1, §5, §9 |
| 10 | `operator_delegate` | **REJECT**, and **its v1 batch adoption is withdrawn** | `PR-OD-01` an `OD` may not carry approval, so `OD-5` is void; `-02` `SE-2` is the operator's alone and forces a second signature; `-03` `OD-7`'s instrument has no fields and no expiry; `-04` no `OD` named an endorser, so the delegate's adoption was unsupported; `-05` `OD-5`/`OD-9` authorise a different set than the plan executes; `-06` the follow-up report is missing | `OD-5` withdrawn, `OD-10`/`OD-11` minted, `_03`/`-05` fixed in §9, `-06` owed by the `team_lead` at the cycle's end |

**What the ten verdicts decide, read together.** The plan's *shape* survived: no session asked for a different cycle, a different scope, or a different increment order. What did not survive is the plan's **arithmetic, its printed texts, its two previews, its gate record and its decision instrument** — six surfaces, all mechanical, all now changed. That distinction is what `OD-11` turns on: a reviewer can approve a corrected shape, and only the operator can authorise the rule departure.

---

## 8. Gaps, contested findings, governance

### 8.1 Gaps no increment closes

The `777` store, the inert `chmod` and the at-rest residue (`I9`; `OD-4`'s reservation; `OD-9`'s backup) · fifteen in-range advisories, one 9.2 Critical (`OD-6`, `OD-7`) · KEV coverage and currency for the interpreter and SQLite identifiers (`OD-6`'s re-measurement; `R-A-34`'s record) · the PSF `www` pages (refused; mitigated by the archive, not closed) · real assistive-technology traversal (`blocked (BLK-WEB-RENDER)`) · the `answered` limb of `R-A-23` (unenforced; `R-A-39` names the erasure, the answering route lands its own clause) · `SE-2`'s two readings (§3.5 fires it and owes the clarification) · `AN-R-16`'s tkinter keyboard reach (out; owner recorded) · `AD-05`'s absent per-run declaration (minted; payback `I9`).

### 8.2 Corrections this plan applies — including to the review and to itself

| Claim | Correction |
| --- | --- |
| `RV-01`'s reproduction ("the contention a concurrent `orchestration start` produces") | On a **locked** store no step ran, so no questions were lost; the defect shape is the refused register write (`TS10-R-01`) |
| `RV-02`'s direction ("split the line into the two headings it names") | The real headings survive at `:120`/`:193`; splitting would mint a second heading and an empty duplicate section — remove the glued prefix (`DOC9-R-01`) |
| `RV-05` ("unachievable as written") | The clause is satisfiable; the **plan row's** capture method is the defect (`TL9-R-06`, `TS10-R-05`) |
| `RV-18` ("an ordinal injected into `question_options` would exceed the budget") | No `INTEGER` reaches the floor (`43` > `17`); the reachable breach is a **TEXT** value (`ARC9-R-06`) |
| `RV-09`'s owner cell (`tester`/`product_designer`) | One slot: `product_designer` writes, `tester` verifies (`TL9-R-08`) |
| `RV-13`'s severity | LOW as a finding with its clause; the material half is the directory mode (`ITSO-R-13`) |
| `RV-14` ("`run_env` stores granted values in clear" as a data-protection defect) | An **expected display grant** with a designed lifetime; what was missing is the retention row, the survival disclosure and the table's refusal to constrain a name |
| **v1's `Q1`** ("the CISA KEV catalogue refuses automated access; the last consultation gap") | **Refuted as framed**: a dated KEV consultation exists (`catalogVersion 2026.12.04`, `2026-12-05T23:41:37Z`); what is missing is coverage of the interpreter and SQLite identifiers, which is a lookup, not an operator act (`ITSO2-02`) |
| **v1's `Q5`** ("422 caractères accentués" in the mirror) | The figure belongs to `spec/orchestrator_gui.fr.md`, the request: **202** non-ASCII, 19 distinct code points; the four `.fr.md` mirrors carry 365/567 depending on the count's universe, and no test hashes them (`PD2-09`, `SS10`) |
| **v1's `Q5`, Part B reference** ("`### 5.2` item 8") | Item **5** (`SS10-02`) |
| **v1's `R-A-42`** | Never minted: it duplicates `R-A-20`'s unconditional `SHALL` and leaves `R-A-20`'s `*Check:*` blind to the failure path (`SS10`, `OPD10-02`) |
| **v1's `AC-R04`** ("a fence-blind scan reads `4`") | Reads **`2`** — one glued line per file (`DOC10-04`) |
| **v1's `AC-R05`** ("five blocked cells") | **Six** `BLOCKED_SUBJECTS`, **ten** verdict cells measured (`PD2-04`, `TS11-08`) |
| **v1's `D-04`** ("a `BEFORE INSERT` trigger created by `_migrate_register` with a presence read") | The presence read is a table-set test, so a register-only store never acquires the guard; the read must be per object (`DBA10-01`) |
| **v1's `D-06`** ("`AD-03`'s measured control is trigger execution off") | The tree never calls `setconfig`; a clause requiring a trigger and a decision disabling triggers cannot both hold (`ARC10-R-04`, `DEV10-02`) |
| **v1's `F-1`** ("the line count changes") | Both wraps give two lines; only the split changes (`PD2-06`) |
| **v1's `RV-08` reproduction** ("options likewise") | The question rows survive by ordinal; the option rows are replaced (`TS11-14`) |
| **v1's §7.3 count** ("4 material, 3 narrow, 1 none over eight increments") | Nine rows were counted then and eleven units exist now; §7.3's count is its own (`PD2-05`) |
| This plan's own §2.5 | It is a **disposition** table, not a delivery claim: 8 bullets shipped, 9 deferred as a page, 1 refused twice, 1 shipped-with-blocking-defect, and the operator's own trigger element refused with its substitute named |

### 8.3 The one finding this cycle leaves contested

**`ARC9-R-08` — a poisoned store can end the console process; two sessions disagree on the mitigation.**

| Session | Payload | Locus | Mitigation claimed |
| --- | --- | --- | --- |
| `architect` | a `questions` trigger whose body is a flat CTE chain, crash above **6218** items | the `record_questions` insert | `SQLITE_DBCONFIG_ENABLE_TRIGGER = False`: crash gone, FK intact — **withdrawn in v2** as a control (`DEV10-02`): it would disable the trigger `R-A-39` requires |
| `tester` | a view of **10000** nested FROM subqueries, crash between **8000 and 10000**; five other families at 3000/7000 exit `0` | **prepare** of the poisoned object; `Store.__init__` survives | **not** prevented: `setconfig(1003, False)` leaves it at `253` both ways |
| `developer` | four candidate bodies at depth 8000 | — | not reproduced |

What the plan does, and no more: the **class** is real (both sessions measured a `0xC00000FD` exit); no row claims a control and no increment claims to contain it; the only mitigation v1 had is withdrawn because it contradicts a clause this cycle pins; and **the row is withheld** until one canonical payload exists, the row asserts a `subprocess` `returncode` **above** a floor it re-measures, and its subject is stated as *a stored object cannot kill the console* (`TS10-R-03`). The control belongs to `I9`'s cycle, because the enabling precondition is write access to a `777` store, and an account with that access can delete the file instead.

### 8.4 Governance status of this phase

Plan-review step, **third attempt**. Twenty-one sessions in six waves · **no required role unavailable** · nested delegation unavailable to the `team_lead` — a client routing limit, its assignments dispatched from the primary thread · **no external request made**, and the source refusals of earlier records cited, not repeated · **no file under `spec/` has changed since `04d0c09`**, which is the one governance gap this step cannot close (§3.4, `OD-11`).

| Gate | Verdict at this commit | What it binds | What closes it |
| --- | --- | --- | --- |
| **spec gate** | **`REJECT`** | the twelve texts — eight mints and four amendments — with no verdict binding at `c607f6d6…`/3498 | `R-5`'s `C1`/`C2` and a verdict re-issued at the new blob |
| **ITSO** | **`WITHHELD`** at `c607f6d6…`/3498 | fifteen in-range identifiers, one `9.2` Critical | `OD-6`/`OD-7`, then a re-verdict at the new blob; **the verdict itself states it does not gate plan approval** (`D-13`) |
| **design gate** | **`REJECT for approval`** | the fold, the prompt pipeline, the conformance vocabulary, the form's carriers | the five `PR-PD` findings v3 pays, re-ruled by the `product_designer` |
| **tester** | **`PLAN-REJECT` — NOT CLEARED** | `TS11-01`…`-12`, re-ruled at this step as `PR-TS-01`…`-08` | the bytes at the synchronized commit; v3 pays eight of them in text and one is recorded open |
| **documentation** | **`REJECT`** | the delta table, the note's revision plan, the gate record's instances, the inventory | `PR-DOC` findings v3 pays, re-ruled by the `documentalist` |
| **architecture / data / development** | **`REJECT`**, buildable on the named edits | site counts, `AD-05`'s double subject, the register's clause, the erasure predicate, the previews | the corrections v3 applies, re-ruled at the next revision |
| **operator_delegate** | the v1 batch adoption **withdrawn**; no `OD` answered at this step | `OD-5` void, `OD-7`'s instrument, `OD-10`'s signature | §9, and the operator's own acts |

**Three things this table is telling the console, and v3 does not soften any of them.** First, **approval would be granted over three standing refusals** — the spec gate, the design gate and the tester's `PLAN-REJECT`. That is lawful only as the console's own recorded decision with those verdicts in front of it, which is why they are printed here rather than absorbed into prose. Second, **`AGENTS.md`'s pin-before-review rule is unmet**: v2 and v3 both submit while `git diff 04d0c09..HEAD -- spec/` is empty, so the twelve texts are decided on paper and pinned by nothing. Third, **the safest available route is the one that changes the order, not the plan** — `OD-11` option 1.

**Implementation authorisation is not granted by this document.** Files written by this step: this plan, its contributions record, and one `CHANGELOG.md` bullet. Nothing under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml` was written; the guard set and the full suite were re-run (`Ran 189, OK` and `Ran 1566, OK (skipped=11)`).

## 9. Les décisions opérateur — l'approbation n'est pas une décision numérotée, et cinq choix restent les vôtres

Ce que v2 posait comme cinq décisions numérotées se scinde en deux choses distinctes, et c'est la correction la plus importante de cette révision.

**L'approbation de ce plan n'est pas une décision `OD`.** v2 la posait comme `OD-5`, option 1 « recommandée », et l'`operator_delegate` l'a adoptée — ce qui, par la règle 6 de `agents/team_lead.md`, la résolvait sans vous. `AGENTS.md` (« Planning ») réserve l'approbation du plan examiné à l'utilisateur : **`OD-5` est retiré**, l'approbation est l'acte de la console et de personne d'autre (`D-21`, `PR-OD-01`).

**Deux signatures seulement vous appartiennent, et aucune ne peut être donnée par un délégué** : l'instrument de risque de l'`OD-7` et la réédition de `SE-2` (`OD-10`). Un délégué ne signe ni l'un ni l'autre : `agents/itso.md` §3 et §5 placent l'acceptation formelle dans le thread primaire, et `spec` §1084 exige une nouvelle décision de vous pour rouvrir `SE-2`.

**Aucune question déjà tranchée n'est reposée.** `OD-1`, `OD-3` et `OD-4` restent où vous les avez laissées ; les reports `I2b`, `I4`, `I5`, `I8` et la route de réponse du hub ne sont pas rouverts. Chaque ligne nomme le document qui possède son identifiant, parce que `OD-10`…`OD-14` sont déjà portés par d'autres plans (`PR-OD-07`).

**Ce que cette approbation n'achète pas, en une phrase :** ce cycle ne lande aucune interface web et ne crée aucune surface ; le texte de la requête décrit un composant retiré à `bf2a923`, et l'autorité place cette interface hors périmètre (§2.1, §2.5).

| Id | Décision | Options | Autorise | N'autorise pas |
| --- | --- | --- | --- | --- |
| **D1** | **Approbation de ce plan** — révision v3, au blob nommé dans le bloc de clôture de §0.1 (`git rev-parse`, `sha256sum`, `wc -l`), re-mesuré à l'approbation par le `documentalist`. **Acte de la console, jamais un `OD`.** | (1) approuver ; (2) refuser ; (3) approuver sous conditions énumérées | l'affectation des onze incréments et, si `OD-11` option 1 est retenue, l'écriture d'autorité qui les précède | ni le landing, ni l'intégration, ni un `push`, ni une branche de version, ni la levée du `WITHHELD`, ni aucune surface web. **Aucun délégué ne peut la donner.** |
| **OD-6** *(plan v8)* | CPython `3.14.7` porte `CVE-2026-19445` (`9.2` CRITIQUE) et `CVE-2026-19553` (`7.6`), corrigées en `3.14.8` | **1 (recommandée, `itso`)** : passer à `3.14.8`, re-mesurer la suite, le jeu de garde (`189`), `sqlite3.sqlite_version`, et réémettre le verdict au nouveau blob | le changement d'interpréteur et ces re-mesures, consignées comme figures d'état vivant | aucune acceptation de risque ; si `3.14.8` rougit un test, l'incrément s'arrête |
| **OD-7** *(plan v8)* | SQLite `3.50.4` porte douze avis en portée, dont quatre `7.8` HIGH ; le correctif commun est `3.54.0` | **1 (recommandée, `itso`)** : mesurer après `OD-6`, puis **instrument borné** — accepteur nommé (vous), énumération réconciliée en **une** liste, identifiant, composant, version, **blob** (sha256 + lignes + commit), **expiration UTC + événement antérieur**, périmètre résiduel, porteur `itso`, citation verbatim dans le document de version | la mesure et la rédaction de l'instrument | **la signature** : elle est la vôtre. Sans elle, `R-A-36` bloque le landing. Une mitigation n'est jamais une levée. |
| **OD-8** *(plan v8)* | L'achèvement d'une run est déduit de l'absence de lignes, donc un écrivain du magasin atteint `deliver()`, qui fusionne et pousse avec les identifiants de la console. **Prémisse corrigée** : `R-9` refuse un ensemble **absent, tronqué ou renommé**, jamais un ensemble **fabriqué** (`PR-AR-06`) | **1 (recommandée, `architect`)** : autoriser `R-9`, précondition de livraison comparant la séquence ordonnée `(ordinal, nom)` à l'ensemble déclaré, en échec fermé | un incrément court, sandboxé, avec sa ligne d'acceptation et ses deux gates ; `R-9` **implémente** §11.1 et n'amende rien | la correction complète (l'achèvement comme fait enregistré, `I9`) ; l'ensemble fabriqué reste `I9` |
| **OD-9** *(plan v8)* | Le magasin est accessible en écriture à tout compte local ; **toute** première ouverture, prévisualisations comprises, le réécrit | **1 (recommandée, `dba_dwh_specialist`)** : copie **avant** la première ouverture de n'importe quel verbe, vérifiée par **empreinte + `quick_check` en lecture seule** (jamais par la taille — une ouverture mesurée a changé l'empreinte sans changer la taille), destination choisie hors du partage, durée de vie et suppression consignées, la copie entre au recensement de `R-A-38` | la copie, sa vérification et sa consignation | une copie « de mode restreint » : mesuré `chmod 700` → `777` sur ce montage ; et l'ouverture du magasin vivant pour une prévisualisation (`PR-DB-06`) |
| **OD-10** *(ce plan)* | `SE-2`, sous la lecture de contenu que ce plan retient, est **expirée** : son événement antérieur s'est produit à la première écriture sous le fichier après son émission (`24ccdaf`). L'écriture `R-5` la laisse expirée | (1) **réémettre `SE-2`** avec ses **six champs** et une nouvelle expiration, **dans la même écriture** — qui passe alors de trois à quatre amendements ; (2) réémettre au landing suivant, en acceptant qu'aucun artefact ne la présente comme vivante ; (3) refuser la nouvelle section sous cette forme | la réédition, ses six champs, sa nouvelle expiration, sa citation verbatim dans les **trois** porteurs que `AC-27` compare | que la réédition se fasse **sans une nouvelle décision de vous** (`spec` : « reopen trigger ») ; qu'un délégué la signe ; qu'on décrive `SE-2` comme déchargée |
| **OD-11** *(ce plan)* | **L'ordre** : `AGENTS.md` (« Planning ») exige que la règle normative de chaque constat bloquant soit repliée dans la spec **avant** la soumission du plan examiné. `git diff 04d0c09..7d2f10f -- spec/` est **vide** ; la règle n'est donc pas satisfaite à ce commit | (1) **recommandée** : autoriser l'écriture comme **acte distinct**, laisser `R-5` écrire et re-épingler (`C1`/`C2`) avec les douze textes imprimés et hashés, enregistrer les verdicts au nouveau blob, **puis** réviser ce plan sur ce blob et l'approuver ; (2) approuver v3 tel quel et **enregistrer la dérogation** — règle, motif, porteur, échéance, visible dans chaque revue ; (3) ne pas soumettre | (1) l'ordre conforme ; (2) un écart assumé, que **seul vous** pouvez autoriser | (1) n'autorise aucun landing ; (2) n'autorise pas la dérogation tacite, ni un identifiant non décidé ailleurs, ni qu'on décrive les constats comme épinglés |

**Ce qui reste à l'opérateur humain, et rien d'autre :** approuver ce plan dans la console, répondre à l'`OD-11`, signer l'instrument de l'`OD-7` et la réédition de `SE-2` (`OD-10`). Les gates de rôle — spec (`REJECT`), ITSO (`WITHHELD`, qui ne bloque pas l'approbation), design (`REJECT`), `tester` (`PLAN-REJECT`) — ne se tranchent pas ici : chacune appartient à son porteur et se referme sur des octets, pas sur un tableau (§8.4).

**L'`OD` de suivi est dû, et il manquait.** Chaque décision répondue produit une ligne de registre — question, réponse, règle déterminante, clauses modifiées — marquée « à déterminer avant la prochaine exécution », remise au `spec_specialist` en fin de cycle : c'est `PR-OD-06`, et `AC-R33` le mesure.
