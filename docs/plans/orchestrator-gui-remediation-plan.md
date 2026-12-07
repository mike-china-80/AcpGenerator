# Proposed plan — orchestrator GUI remediation (revision v2, plan step)

| Key | Value |
| --- | --- |
| Revision | **v2 — supersedes v1** (`sha256` `375b2cad88bafed6c3c7a721077e65a573802e6b095f8a577aa7cf023b94ba48`, **433** lines, commit `04d0c09`), which stays unedited in the git history. The delta, cell by cell, is §0.1; nothing else in v1 is withdrawn silently. |
| Status | **Proposed plan, prepared read-only by the plan step, second attempt. It is not approved and it authorises no work.** It plans the remediation cycle that follows the implementation review's `REJECT`. What v1 left to the operator as five inline questions is now **five numbered decisions `OD-5`…`OD-9`**, answered in batch by the `operator_delegate` on the recommended option (§9), with **one signature the delegate cannot give** — the time-bound risk acceptance of `OD-7`. What remains for the console is **approval of this plan and of its single authority write** (`OD-5`), which is a **material revision of the approved scope** (§3.1). |
| Parent plan | [`orchestrator-gui-reentry-plan.md`](orchestrator-gui-reentry-plan.md) revision **v8**, approved; its eight staged increments `I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7` implemented at `e3a06b0..edbadbd`. This document inherits v8's dispositions (§2.2 deferred, §2.3 refused, §2.5 French-only) **as written** and restates none of them. |
| Reviewed artefact | [`orchestrator-gui-reentry-implementation-review.md`](orchestrator-gui-reentry-implementation-review.md) — verdict `REJECT`: blocking `RV-01`, `RV-02`, `RV-03`; material `RV-04`…`RV-14`; advisory `RV-15`…`RV-21`. |
| Request | The operator request *"Orchestrator GUI — miroir lisible par un humain (français)"*, i.e. [`spec/orchestrator_gui.fr.md`](../../spec/orchestrator_gui.fr.md), whose **20** bullets are traced element by element in §2.5. Its header says the component spec was withdrawn at `bf2a923` and that `spec/acpgen_and_monitor.spec` governs; its last line says the `spec/monitoring.spec` GUI is not built. No element of the request is reopened here. |
| Base | `04d0c0921c2478ccafea65604d3039a4075dbe9f`, branch `task/acpgen-v2.3.0`, tree clean. Tree figures carry the commit; live-state figures carry an instant and no row pins one (§1.1). v1 measured at `d1c4879`; every figure below was re-measured at this base. |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `c607f6d626e31751b60258b11e8afd70fab909a69da2b7fd12f29e9b8ec4a3d0`, **3498** lines, `PINNED_COMMIT` `5668747`; blob and pin agree. **No content-bearing verdict binds at this blob** (§8.4, `SS10-01`); the record in force names `2df8299c…`/3304, four writes stale. |
| Consultations | **Eleven sessions in four waves**, every role `AGENTS.md` names. Wave 1 `team_lead` + `analyst`; wave 2 `spec_specialist`, `itso`, `product_designer`; wave 3 `architect`, `developer`, `dba_dwh_specialist`; wave 4 `tester`, `documentalist`, `operator_delegate`. Each read `AGENTS.md` and its own `agents/<id>.md` before acting, read-only. **No required role unavailable.** The `team_lead` reports **no nested delegation tool, sixth session running**; its assignments were dispatched from the primary thread (§7.2). Contributions: [`orchestrator-gui-remediation-contributions.md`](orchestrator-gui-remediation-contributions.md). |
| Decisions | `OD-5` propose-and-approve the plan with its single authority write · `OD-6` CPython `3.14.8` · `OD-7` SQLite disposition, **signature reserved to the operator** · `OD-8` authorise the delivery precondition `R-9` · `OD-9` verified backup of the live store before the first open (§9). |
| Approval | **Owed, and it binds one text.** Approval binds the plan at the commit the console records; the three pin figures (`git rev-parse`, `sha256sum`, `wc -l` of the submitted plan) are recorded by the `documentalist` at approval in the task note, **because a text cannot carry its own hash**. An edit to a cell an approval carries voids it until all three are re-recorded (`SS10-03`, `OPD10-01`). |
| Review mode | read-only. This step wrote nothing under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`. Written: **this plan, its contributions record, and one `CHANGELOG.md` bullet.** |
| Language | Committed content is English (`AGENTS.md`, "Language"); §9's decisions are French, because the request is. |
| ID spaces | Five, each citation naming its document inline (§7.4): the review's `RV-*`; the parent's `TL8-*`…`ARC-R-*`; v1's `TL9-*`, `AN-R-01`…`-21`, `PD-R-*`, `SS9-*`, `ITSO-R-*`, `DEV9-*`, `DBA9-*`, `ARC9-*`, `TS10-*`, `DOC9-*`; **this revision's** `TL10-*`, `AN-R-22`…`-27`, `SS10-*`, `ITSO2-*`, `PD2-*`, `ARC10-*`, `DEV10-*`, `DBA10-*`, `TS11-*`, `DOC10-*`, `OPD10-*`; and this document's `D-01`…`D-19`, `F-1`…`F-5`, `AC-R01`…`AC-R30`. No id is re-minted. |

---

## 0. What revision v2 changes (v1 → v2)

### 0.1 The delta, cell by cell

Classes: `wording` (a statement re-phrased) · `criterion` (an expected value or a check redefined — the silent class) · `scope` (what the cycle may spend) · `figure` (a measured number) · `owner` (who writes) · `heading`. A cell that is not in this table is **unchanged from v1** and v1's text is its record.

| # | Cell | Place | Before → after | Class | Authority | Measured at |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | H1, Status | H1, Status row | "revision v1 … conditional on five operator questions" → "revision v2 … five `OD-*` answered in batch, one signature reserved" | wording | `TL10-01`, `TL10-02` | `04d0c09` |
| 2 | Revision, Approval, Decisions | header | absent → three rows: what v2 supersedes, what approval binds, the five decisions | heading | `SS10-03`, `OPD10-01` | `04d0c09` |
| 3 | `§0` | new | no delta table → this table | heading | `TL10-01`, `DOC10-01` | `04d0c09` |
| 4 | `D-01` | §3.1 | nine ids, two amendments → **eight ids, three amendments**: `R-A-20`'s `*Check:*` gains the refused-write limb and `R-A-42` is never minted | scope | `SS10`, `OPD10-02` | `04d0c09` |
| 5 | `D-03` | §3.3 | `F-1`…`F-4` → `F-1`…`F-5`, the fold table frozen | criterion | `PD2-02`, `SS10-02` | `04d0c09` |
| 6 | `D-04` | §3.4 | the trigger "created by `_migrate_register` with a presence read" → **per-object presence reads**; a register-only store acquires the guard on its next open | criterion | `DBA10-01` | `04d0c09` |
| 7 | `D-05` | §3.5 | the declared-locator reading → **the content reading**, `SE-2` (b) fires, recorded as a risk the operator accepts | criterion | `ITSO2-06` | `04d0c09` |
| 8 | `D-06` | §3.6 | `AD-01`/`AD-02` "verbatim" (three bars dropped) → **in full, with its row**; `AD-03` demoted to a probe result; `AD-05` minted | wording | `ARC10-R-03`, `ARC10-R-04`, `DEV10-02` | `04d0c09` |
| 9 | `D-10` | §3.10 | the fingerprint "keys on objects" with the migration's presence read → **the guarded-register object set**, with the read that must be per object | criterion | `DBA10-01`, `DBA10-06` | `04d0c09` |
| 10 | `D-15`…`D-19` | §3.15–§3.19 | absent → the character rule, `R-9`'s shape, the OD batch and what the delegate may not sign, the gate-record artefact, the traceability and retention homes | scope | `PD2-01`, `ARC10-R-01`, `OPD10-03`, `SS10-01`, `DOC10-03`, `DOC10-05` | `04d0c09` |
| 11 | `R-1` … `R-9` | §4 | eight increments, `R-2` after `R-1` → **eleven units, `R-10` first, `R-2` second, `R-6` split into `R-6a`/`R-6b`, `R-9` in scope** | owner | `DEV10-01`, `DEV10-10`, `ARC10-R-06`, `AN-R-27`, `OD-8` | `04d0c09` |
| 12 | previews | §4 | "smallest runnable preview: `R-1` alone, three minutes, no fixture" → **a tracked seed, two named previews, and which increments are not person-previewable** | criterion | `AN-R-22`, `DEV10-08`, `DEV10-09` | `04d0c09` |
| 13 | `AC-R04` | §6.1 | "a fence-blind scan reads `4`" → **`2`**, one glued line per file, and the three-predicate module | criterion | `DOC10-04` | `04d0c09` |
| 14 | `AC-R05` | §6.1 | "five blocked cells" and a three-word guard → **six `BLOCKED_SUBJECTS`, ten verdict cells measured**, the row-scoped predicate and six evasions | criterion | `PD2-04`, `TS11-08` | `04d0c09` |
| 15 | `AC-R14` | §6.1 | a poisoned run alone → **the control limb first on a real `task/*` fixture**, with `current_task_branch` asserted non-`None` | criterion | `ARC10-R-01`, `TS11-03` | `04d0c09` |
| 16 | `AC-R16` | §6.1 | "record" over three pinned live figures → **guard invariants only, no pinned literal** | criterion | `TS11-07` | `04d0c09` |
| 17 | `AC-R17`…`AC-R30` | §6.1 | absent → fourteen rows: the fold, the prompt pipeline, the delta table, the gate record, traceability, the seeded preview, the migration guard, the retention disclosure, the four clause rows and the id census | scope | `TS11-02`, `TS11-09`, `PD2-02`, `DOC10-01`…`-05` | `04d0c09` |
| 18 | `§6.2` | §6.2 | five reconciliations → **thirteen**: v1's five, the tester's `TS11-01`…`-13`, and the `RV-08` reproduction corrected to question-set level | criterion | `TS11-14` | `04d0c09` |
| 19 | `§7` | §7 | ten sessions → **eleven**, with each verdict as delivered and the two refusals named | figure | this step | `04d0c09` |
| 20 | `§8.5` | §9 | five French questions with no owner → **five `OD-*` with their answers recorded**, the signature the delegate may not give, and the one act left | scope | `OD-5`…`OD-9`, `OPD10-03` | `04d0c09` |
| 21 | `§2.2` | §2.2 | `RV-01` "**C**+**W**" → **C only** (one sentence in `R-A-20`); `ITSO-R-01`'s KEV premise refuted by an existing dated consultation; `AN-R-14`'s disposition `O` → **C** | criterion | `SS10`, `ITSO2-02`, `PD2-01` | `04d0c09` |
| 22 | `§2.5` | §2.5 | absent → the request traceability table, 20 bullets with disposition and evidence | heading | `AN-R-24`, `DOC10-03` | `04d0c09` |
| 23 | `§8.4` | §8.4 | governance prose → **the gate record named by path and declarant**, with its fields | criterion | `SS10-01`, `TS11-09` | `04d0c09` |

**The check this table owes** (`SS10-03`, `DOC10-01`): the set of ids this table names equals the set of cells the diff from `04d0c09` actually changes, `0` unexplained; and the same table shape moves to the task note, over the note's own cells (`DOC10-01`).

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

---

## 1. Measurements this plan rests on

### 1.1 The two conventions, and the figures

- **Tree figures** are reproducible from a git object and carry the commit; **live-state figures** carry a probe and a UTC instant, never a commit, and **no acceptance row may pin one** (v8 `IT-N28`, `TS-R-34`, and `TS11-07` here).

| Measurement | Command | Value |
| --- | --- | --- |
| Base | `git rev-parse HEAD` | `04d0c0921c24…` |
| Plan v1, superseded | `git show 04d0c09:docs/plans/orchestrator-gui-remediation-plan.md \| sha256sum`; `\| wc -l` | `375b2cad…ba48`; `433` |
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
| Request bullets | `grep -c '^- ' spec/orchestrator_gui.fr.md` | `20` (`TS11-12`) |
| Four writes since the verdict in force | `git log --oneline -- spec/acpgen_and_monitor.spec` | `59de1d0e…`/3406, `cd6c25ba…`/3486, `c4755aeb…`/3491, `c607f6d6…`/3498 |

### 1.2 The review's findings, reproduced here rather than taken on report

Unchanged from v1 §1.2: each probe used a temporary root and the live store was never written. Two corrections, both from this revision's sessions, are recorded in §8.2 rather than restated here: the `RV-05` CRLF premise and the `RV-18` reachable breach. A third is new: `RV-08`'s reproduction is at **question-set level**, not at option level (`TS11-14`).

---

## 2. Scope — the remediation cycle

### 2.1 What the cycle is

**One authority write carrying eleven texts, eleven commit units that correct code and documentation, one change-control record, one guard, and one conditional delivery precondition now authorised.** All on `task/acpgen-v2.3.0`, sequenced so each path has one writer at a time. Nothing here lands a surface, opens a listener, adds a route, mints a token, or changes a v8 scope disposition.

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
| `AN-R-16` | the tkinter panes are unreachable by keyboard | **G**: an open finding with an owner; no GUI byte moves (§2.3) |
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
| `AN-R-16` (tkinter keyboard reach) | Out: no GUI byte moves in this cycle; recorded with an owner so it is not rediscovered. |

**§2.4 — the two v8 refusals a remediation increment could drift into**, named with the row that would drift: a **read-contract clause** (v8 §2.3 rows 4 and 14; `ARC-R-02` — its carrier `R-A-22` is still held, so `R-A-41` is refused here, §3.1); and **a second route enumeration or a served renderer** (row 19, `ARC-R-03` — nothing in this cycle restates the eight paths outside `spec/`, `ARC10-R-08`).

### 2.5 The request, element by element

The mirror `spec/orchestrator_gui.fr.md` carries **exactly 20** top-level bullets (`grep -c '^- '`). Dispositions are the tree's, not the mirror's: `spec/acpgen_and_monitor.spec` places "a web interface, and any interface other than the L5 local desktop monitoring GUI" **out of scope**, measured at the authority's out-of-scope block, and `git ls-files | grep -c orchweb` reads `0`. No `R-OG-*` id exists in the authority (`grep -c 'R-OG'` → `0`), so the mirror's citation of `R-OG-4.3` resolves to nothing (`AN-R-13`).

| # | Line | Element | Disposition | Evidence or substitute |
| --- | --- | --- | --- | --- |
| 1 | 17 | the `orchestration` console and its verbs | **Shipped** | `python -m orchestration --help` lists `create … agent-monitoring`; Part A `## 20` |
| 2 | 22 | `start --no-stdin` never reads stdin | **Shipped, with a blocking defect** | `RV-01`; repaired by `R-1` |
| 3 | 29 | `--phase {dev,prod}`, fixed at creation | **Shipped** | `tests/test_orchestration_phase.py`, `…_phase_migration.py` |
| 4 | 38 | trigger a flow on a `.spec`/`.md` **from the GUI**, French or English | **Refused** (no web interface in scope) | Substitute, shipped: `orchestration create` then `start FILE`; the mirror's own header says the component was withdrawn |
| 5 | 42 | `achat runs list`/`status`/`show`/`transcript` | **Shipped** | Part C, `spec/monitoring.spec` |
| 6 | 44 | token-guarded `stop`/`resume`/`retry` | **Shipped** | the same |
| 7 | 47 | `achat rotate-transcripts` | **Shipped** | the same |
| 8 | 49 | `achat monitor`, tkinter, one modal mutant action | **Shipped**, with `AN-R-16` open | `tests/test_achat_gui_headless.py` |
| 9 | 52 | MCP stdio JSON-RPC, read-only tools | **Shipped** | `tests/test_achat_mcp.py` |
| 10 | 55 | "Olloma" Docker traffic inspection | **Refused** — a second control spends the single mutant action | recorded in the note |
| 11 | 61 | run list, one-second refresh, live transcript viewer, redacted | **Deferred** (web page) / **delivered on the console** | `transcripts.redact`; `R-7`'s census |
| 12 | 64 | the pending questions page | **Delivered with blocking defects** on the console, **deferred** as a page | `RV-01`, `RV-07`, `RV-08`, `RV-10`, `RV-11`; repaired by `R-1`, `R-2`, `R-3`, `R-6a` |
| 13 | 68 | browse `agents/*.md` profiles and their dimension | **Deferred** as a page; the console lists them | `orchestration agents`, `agents/*.md` = 11 |
| 14 | 71 | `/api/hub/*` REST hub | **Deferred** (v8 §2.2, the hub answer route) | — |
| 15 | 83 | one card per provider | **Deferred** | — |
| 16 | 88 | two authentication modes, key never in the container | **Deferred**; its rule `R-OG-4.3` does not resolve | `grep -c 'R-OG'` → `0` |
| 17 | 96 | usage tracking and reset windows | **Deferred** | — |
| 18 | 102 | the "Tester" button | **Deferred** | — |
| 19 | 104 | Qwen Code / Kimi Code connection in WSL | **Deferred**; the cited `./host_bridge/agent_clis_setup.sh` **is absent** | `git ls-files \| grep -c host_bridge` → `0`; repaired in both mirrors by `R-5` |
| 20 | 109 | the Ollama card | **Deferred** (no web surface; no local model served by this console) | — |

**What this table says a person gets from the cycle:** no new surface. The cycle restores what the rejected landing broke — the questions block prints and stays readable when the store refuses or is contended, one marker per endorsed row, no superseded question, no erased answer, the accents of the French request rendered instead of `?` — and it gives two shipped documents their sections back. That is an **inherited** outcome, not the request's, and the plan says so rather than letting approval imply a surface (`AN-R-22`, `AN-R-24`).

---

## 3. Decisions

### 3.1 `D-01` — exactly one authority write, carrying eleven texts: eight mints and three amendments

`TL9-R-04` fixes the budget at one; `ITSO-R-02` shows a second costs a second void-and-re-issue for nothing; `SS10-R-10` re-measures the fair-copy set; `SS10` rules that a correction of an unsatisfiable clause needs no operator authorisation while a new id does.

| Id | Kind | Subject | Section | Source |
| --- | --- | --- | --- | --- |
| `R-A-20` (amended) | amendment | its `*Check:*` gains the refused-write limb: the sentence and the block print **whether or not the register write succeeds**, and one `Error:` line is the only output on stderr | `### 11.3` | `RV-01`, `SS10`, `OPD10-02` |
| `R-A-24` (amended) | amendment | the closing pair of §3.3; the ordinal totality rule; marker immunity in the printed form; the fold table `F-5` and its order; `SS9-R-02`'s capture normalisation inside the existing `*Check:*` | `### 11.5` | `RV-04`, `-05`, `-07`, `RV-17`, `RV-18`, `PD-R-53`, `-55`, `-56`, `PD2-02`, `SS10-02`, `ARC9-R-05`, `-06` |
| `R-A-32` (amended) | amendment | `*Check:*` replaced by a token predicate over the prose, the section's own acceptance paragraphs removed | `## 20` | `RV-06`, `SS9-R-03` |
| `R-A-34` | mint | the consultation record, the enumeration duty, the `REFUSED` row, the standing `WITHHELD` default | new Part A `## 21` | `ITSO-R-01`, `SS9-R-06`, `ITSO2-01`, `-02` |
| `R-A-35` | mint | a disclosure names every precondition of its vector, measured | `## 21` | `ITSO-R-02` |
| `R-A-36` | mint | an in-range High or Critical blocks the landing; the three lifts; **closing an exploit precondition is not one of them** | `## 21` | `ITSO-R-03`, `TL9-R-05`, `ITSO2-03` |
| `R-A-37` | mint | `audit.token_prefix` is at most eight hexadecimal characters of `tokens.id`, never the full digest, enforced by the one writer | `## 21` | `RV-13`, `ITSO-R-06`, `DBA9-R-06`, `ITSO2-07`, `DBA10-03` |
| `R-A-38` | mint | a landing names every at-rest corpus it adds, with its mask and its lifetime, and states whether the bytes survive the row's deletion | `## 21` | `RV-14`, `ITSO-R-07`, `DBA10-02` |
| `R-A-39` | mint | a recorded answer is not rewritten by a later recording (**refusal**, raised inside `write()`) | `### 11.5` | `RV-11`, `ITSO-R-11`, `DEV9-R-05`, `DBA10-06` |
| `R-A-40` | mint | the register is replaced as a set for one `(run, attempt)`, options first, in one transaction | `### 11.5` | `RV-08`, `DBA9-R-01`, `DBA10-04` |
| `R-A-41` | mint | the verb prints the attempt the step holds; `retry()` withdraws the superseded open rows | `### 11.5` | `RV-10`, `DBA9-R-02`, `DBA10-07` |

**Allocation.** `R-A-42` is **never minted**: `RV-01`'s subject is already `R-A-20`'s unconditional `SHALL`, and a new id would have duplicated it while leaving `R-A-20`'s `*Check:*` blind to the failure path (`SS10`, `OPD10-02`). Security subjects take `-34`, `-35`, `-36`; register and residency subjects take `-37`…`-41`. `R-A-37`/`-38` land in `## 21`, not `### 11.5`, because an audit-column bound and a retention duty are neither register semantics nor a retitle of a block `AMENDED_BLOCKS` anchors by name (`SS10`). `R-A-16`…`-19` are **retired, never minted** — v1's "stay unused" mislabelled them: they sit below the highest landed id and the id walk is a literal set equality. Held and asserted absent remain `R-A-22`, `-28`, `-29`. Parity moves from `26 == 26` to `34 == 34` (`DEV10-07`).

### 3.2 `D-02` — the eleven texts and what none may become

Each clause carries **exactly one** RFC 2119 keyword, one id, one `*Check:*`, and one carrier inside this cycle's approved set (`SS9-R-04`: the review's §8.3 drafts carried 6/3/3 keywords against a file whose parity is `26 == 26`; pinning them verbatim reddens `test_no_uppercase_keyword_lives_outside_a_requirement_item`). **(v2)** The three `R-A-34`/`-35`/`-36` texts are **printed in this document** (§3.2.1) and pinned by a hash row, because `ITSO2-04` measured that v1 named them and printed none — an id walk pins ids, not text.

**Corrections adopted in the frozen texts:**

- `R-A-34`'s check may not name `docs/releases/v2.3.0.md` nor assert `grep -c WITHHELD ≥ 1`: that freezes a transient state and would redden on a *successful* lift. **(v2)** It keeps a blob-independent **table-shape** check with its plant.
- `R-A-35`'s check may not name an identifier: it states a table shape plus a deletion plant.
- `R-A-36` binds landings **after** the blob that writes it; the shipped `v2.3.0` keeps the disposition its release document records. **(v2)** Its title keeps the **Medium** limb and it says a closed precondition is a mitigation, never a lift (`ITSO2-03`).
- `R-A-39` mandates **refusal only**: the `L-1` advisory's "or leave the row untouched" branch is unreachable once replacement is a set operation.
- `R-A-41` states a read and a withdrawal **in `retry()`'s transaction**; it invents no `audit` producer.

#### 3.2.1 The three `## 21` texts, printed

- **`R-A-34 (the consultation record).`** A security review SHALL record, per source of the mandatory consultation set, the source name, its URL, its UTC stamp and its result, and SHALL record a source that refuses automated access as a refusal rather than as a clean row; where a dated consultation already exists it SHALL cite its catalogue version and stamp instead of repeating the word `REFUSED`. While any source is unconsulted for the reviewed blob, the verdict issued at that blob MUST read `WITHHELD`. Only a written, time-bound acceptance by the operator that names the gap and the blob MAY lift the default, and the gap MUST remain visible in every later review. *Check:* the record carries one row per source with a UTC stamp, a `REFUSED` row wherever a source refused, and one row per identifier of the in-range set; a plant that replaces a dated row with `clean` reddens the test that reads the table.
- **`R-A-35 (a disclosure names each precondition).`** A record that discloses an in-range vulnerability SHALL name the vector's preconditions and SHALL state, per precondition, whether the tree meets it, on measured evidence. A scoping sentence MUST NOT rest on a call-site search alone where the vector's precondition is a file the tree opens, a mode the tree can be read from, or an artefact the tree can be handed. *Check:* each in-range identifier's row carries a precondition table; a plant that deletes one precondition clause reddens it.
- **`R-A-36 (an in-range High or Medium blocks the landing).`** A confirmed vulnerability of High or Critical severity in an in-range component SHALL block the landing that ships it, regardless of measured unreachability. A Medium SHALL block unless non-exploitability is demonstrated with evidence whose precondition the tree fails to meet. Closing an exploit precondition is **not** a lift. The block is lifted only by an upgrade that moves the component out of range, re-measured at the same blob, or by the operator's written, time-bound acceptance naming the identifier, the component, the version and the blob, and it MUST remain visible in every subsequent review. *Check:* the release document's security-status row names each in-range identifier with one of the three dispositions; a plant that removes one disposition reddens the row.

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

The table covers the code points the request actually carries (measured on `spec/orchestrator_gui.fr.md`: `é 114`, `è 15`, `« 13`, `» 13`, `— 12`, `ê 10`, `à 9`, `ô 5`, `… 4`, `ç 2`, `→ 2`, `î 1`). **The fold may lengthen a value**, so folding after truncation is a defect by construction — 60 `…` folded late measures `180` columns (`SS10-02`). The three branches and their cost: **transliteration (adopted)** — the ASCII `*Check:*` holds; **UTF-8** — the same check reads `5`, the column count dies (`awk` counts bytes) and three headings falsify, so the row is *replaced* not amended; **keep `?`** — zero bytes moved and the request's own language stays partly unreadable. The mirrors are out of scope either way: they are French prose by `AGENTS.md` "Language" and no test hashes them.

### 3.4 `D-04` — replacement, refusal, selection; one new writer, and only in `retry()`

- **Replacement** (`R-A-40`): one `write()` transaction deletes the attempt's **options first**, then its questions, then inserts. The order is forced: `question_options` references `questions` with `ON DELETE NO ACTION` and the constructor sets `foreign_keys = ON`, so a plain `DELETE FROM questions` with options present raises `IntegrityError`; under `foreign_keys=OFF` the same delete succeeds and leaves orphan option rows with `foreign_key_check` reporting them (`DBA9-R-01`, `DBA10-04`). **The clause names both statements in order and its row runs under `foreign_keys=ON` and plants the reversed order.**
- **Refusal** (`R-A-39`): a recording that would replace a row whose `state` is not `open` raises one `WorkflowError` **inside `write()`**, before the delete — after the delete no row is left for a conflict test to see, and a bare `db.execute` that raises leaves an open transaction, so the next `write()` dies with *cannot start a transaction within a transaction* (`DEV9-R-04`, `DBA9-R-04`, `DBA10-06`). The invariant of record is a `BEFORE INSERT` trigger created by the migration, **(v2)** with **per-object presence reads**: table, trigger and index are read separately, so a store carrying the register tables **without** the guard acquires it on its next open. Measured: a register-only store today gives `0` triggers in and `0` out (`DBA10-01`).
- **Selection** (`R-A-41`): `retry()` marks the superseded attempts' open rows `withdrawn` in its own transaction; the block reads only the attempt each step currently holds. Selection alone is **not enough** and the plan says so: between `retry()` and the next `claim()` there is no current attempt, and a join-only implementation would print `No open questions` with rows open — the same false negative as `RV-01`.
- **No new writer of `answered`.** `R-A-23` records the answering limb as unenforced; `withdrawn` gets exactly one writer, and the answering route lands its own clause with its own carrier.
- **(v2) `AD-03`'s prompt is withdrawn as a control.** `grep -rc 'setconfig' orchestration/` reads `0`: the tree never disables trigger execution, and a clause that requires a trigger while a decision requires disabling triggers is a contradiction an implementer would resolve against the clause (`DEV10-02`). `ENABLE_TRIGGER = False` becomes `AD-05`, an unlanded proposal with an owner, and no row cites a pragma the constructor does not set (`ARC10-R-04`).

### 3.5 `D-05` — the new clauses land in a new Part A `## 21`, and the `SE-2` reading is stated

`R-A-34`…`-36` cannot land in `## 20`: that section's own preamble says it "restates no behaviour clause", and three behavioural clauses there would falsify it. They land in a new **`## 21`**, **outside** the eight declared security locators, so `test_spec_blob_pin`'s set equality is unmoved (measured delta: missing `[]`, stray `[]`, duplicated `[]`).

**(v2) The content reading is adopted.** Under the declared-locator reading `SE-2`'s earlier event (b) is not fired; under the content reading — the one `docs/releases/v2.3.0.md:13` itself used — `## 21`'s clauses are inside the security clause set and `SE-2` (b) fires (`ITSO2-06`). A reading chosen because it avoids firing a trigger the tree's own precedent fires is the fail-open choice, so the plan takes the fail-closed one: **the write fires `SE-2` (b) and the cycle records it as an operator-accepted event, re-issued at the landing that rewrites `SE-2`.** The ambiguity itself cannot be closed this cycle — a clarifying sentence would have to go into `### 11.2`, a declared heading, and writing it would fire the trigger. Until then no artefact may describe `SE-2` as discharged.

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

Measured by `SS9-R-10` and re-stated at this base: one blob; `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` move (`3498` → the writer's value; a projection exists and **no row may pin it**); `PINNED_COMMIT` moves at `C7`; `MONITORING_*` and `ACHAT_WEB_*` unchanged; **`DECLARED_HEADINGS` unchanged**; `AMENDED_BLOCKS` gains `## 21` and `### 11.5` grows by four; the id walk gains eleven texts (three amendments carried by existing ids, eight new ids); the `S1` walk gains its marker; **parity `26 == 26` → `34 == 34`** (`DEV10-07`). Owed at the new blob before the next landing: a **gate record** naming blob, issuer, stamp and per-increment verdict (§3.18), and an **ITSO re-verdict**, which will read `WITHHELD` again unless `OD-6`/`OD-7` move the components out of range.

### 3.9 `D-09` — what counts as evidence

Inherited from `ARC-R-04` and re-stated because this cycle's rows are mostly counts: **a count over a `grep` whose operand does not exist exits `2` and prints nothing, and is not evidence.** Every count row states its exit status or uses an index form, a `unittest` module that errors, or a set equality against a non-empty set. Four further guards, each measured: a total cannot separate a claim from a disclaimer; a mode read cannot fail on this mount, so no row may assert a mode; a redirected artefact carries CRLF, so no width row may run on a raw capture; **(v2)** a `count("?")` cannot separate a substitution from a literal question mark, so no fold row counts `?` (`TS11-04`).

### 3.10 `D-10` — the schema fingerprint keys on the guarded-register object set

`S1`/`S2` pin the store's shape on the table set, the `runs` columns, the identity pair and `journal_mode`, never `schema_version`. **(v2)** The trigger set, the partial index name **and** the guard's own presence join the fingerprint, and the read that gates the guard's creation is **per object**, because table-set equality is not a fingerprint: a register-only store with no trigger passes both `R-A-26`'s identity check and `R-A-27`'s table-set check today (`DBA10-01`). `ALTER TABLE` cannot add a `CHECK` and a rebuild is unavailable inside `write()`, which is why the invariant is a trigger and not a column constraint.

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

`status` prints `Run completed.` from **two** sites — `state.current` (`state.py:416`) and `views.status_lines` (`views.py:174`) — and a run whose step rows are gone prints byte-identically to an honest six-step run, so "make `current()` refuse" is neither measurable nor permitted: it would pin a member of `AD-01`'s read set, which `ARC-R-02` refuses. **(v2)** `R-9` is one **pure** predicate in `orchestration/state.py` — `completion(run_id) -> complete | incomplete | unrecognised`, one read of `steps`, no write, `current()` untouched — refusing delivery unless the run's step **names** equal its declared set, failing closed for a kind it cannot map (`AD-05`), with one fixed sentence and exit `1`. The plain `orchestration deliver` verb constructs no `Store` and needs no guard: the operator typing it **is** the authorisation. Paths: `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_state.py`; no authority write.

### 3.17 `D-17` — the retention and lifetime table has a home, and it is the plan's

`RV-14` and `ITSO2-09` require an inventory; `DOC10-05` requires it to carry lifetimes and the fate of the bytes; `DBA10-02` requires the survival question to be answered where the row disappears. **(v2)** The table lives in §3.17.1, the note transcribes it with its own measurements, and `R-A-38` makes a landing that adds a corpus name it. Measured: `secure_delete` is `0` on the acceptance host, so a cleared clear-text grant stays readable in the file until a `VACUUM` pass; the census is 25 lock files and 54 transcripts for one run.

#### 3.17.1 The at-rest inventory

| Corpus.column | Mask or clear | Lifetime | Bytes survive the row's deletion |
| --- | --- | --- | --- |
| `questions.text` | masked at write (`redact`) | row until `drop run` | yes, until `VACUUM` |
| `question_options.label` | masked at write | same | yes |
| `questions.answer`, `.answered_by` | clear, **no producer today** | row | yes |
| `runs.request` | **clear** | forever | yes (no deletion path) |
| `steps.args` | **clear** | forever | yes |
| `run_env.value` | **clear**, a display grant by design | claimed run-end; `drop run` deletes the row | **yes**, `secure_delete = 0` |
| `agents.command` | masked (`mask_command`) | registry row | yes |
| `agents.endpoint` | **clear** | registry row | yes |
| `sandboxes.path` | **clear** | until `delete sandbox` | yes |
| `audit`, `audit.token_prefix` | clear; at most 8 hex of `tokens.id` by `R-A-37`, no schema bound today | immortal; outlives `drop run` | yes |
| `tokens.id` | sha256 hex of the bearer token | `used` / expiry / `drop run` | yes |
| transcripts `*.jsonl` | masked at write | no reaper | yes |
| `*.lock` | empty | no reaper | not applicable |

### 3.18 `D-18` — the gate record is one artefact, with a path, a declarant per field and a plant

`SS10-01` measured that **no** content-bearing verdict binds at `c607f6d6…`/3498: the only record with content is Annex A at `2df8299c…`/3304, four writes stale, and the four "re-issues" the note claims carry no issuer, stamp or verdict. **(v2)** The record the cycle owes is **one block in `docs/tasks/orchestrator-gui.md`**, section "Gate record", re-issued at every landing blob: fields **blob sha256 + line count**, **issuer role**, **UTC instant**, **per-increment verdict** (`spec gate`, `ITSO`, `design gate`, `tester`), and **the blob each verdict binds**. Declarants: `spec_specialist` for the spec gate, `itso` for security and redaction, `product_designer` for the design gate, `tester` for verification, `documentalist` for the block's form. A plant that changes one digit of the recorded sha256 reddens `AC-R20`. The v8 gates are recorded **unpaid** as a fact about v8, not corrected in it.

### 3.19 `D-19` — traceability lives in the plan; the note carries evidence

`DOC10-03`: the request-to-scope table (§2.5) lives in the plan, because approval binds the plan and a note cannot record a disposition before the work exists; the note carries request-to-evidence only and cites the plan by revision. Two divergent copies would be v1 §0.3's own defect at document scale. **(v2)** `R-7` carries the note's table and `AC-R21` measures the plan's.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B`; suites run `cd tests && ../.venv/…`; previews under `build/previews/` — a **tracked** seed, because `build/` is gitignored and an artefact there is not evidence (`DEV10-08`); **any store probe uses a Windows-absolute temporary root with `cwd=` set explicitly** — a WSL `mktemp -d` workspace makes the console's relative store path fail (`TS10-R-04`).

| # | Outcome | Owner | Paths | Depends on | Gates |
| --- | --- | --- | --- | --- | --- |
| **`R-10`** | *One shaper, one pipeline* — mask, then fold, then clip, then truncate, in one module both layouts call, so an interactive prompt stops printing a shaped secret in the clear and the block stops printing `?` | `developer` | `orchestration/transcripts.py`, `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_transcripts.py`, `tests/test_orchestration_questions.py` | — | `product_designer`, `tester`, `itso` |
| **`R-2`** | *One marker per endorsed row*, and **one** renderer entry point in `views.py` callable from store rows **and** from a step's reported questions | `developer` | same four (sequenced) | `R-10` | `product_designer`, `tester` |
| **`R-1`** | *The block prints whether or not the store answers* — the sentence, every question, the block, one `Error:` line, exit `1` | `developer` | `__main__.py`, `views.py`, `tests/test_orchestration_no_stdin.py`, `tests/test_orchestration_questions.py` | `R-2` | `tester`, `itso` |
| **`R-3`** | *The register is replaced, not merged; an answer is never erased; the verb reads the live attempt; a register-only store acquires its guard* | `developer` | `orchestration/state.py`, `tests/test_orchestration_questions.py` | `R-1` | `tester`, `itso`, `dba_dwh_specialist` |
| **`R-6a`** | *Two constant closing lines, the ordinal rule, no dead wrapper* — the code half of `F-1`…`F-3` | `developer` | `orchestration/views.py`, `tests/test_orchestration_questions.py` | `R-3` | `product_designer`, `tester` |
| **`R-4`** | *The duplicated heading is replaced and cannot recur*, and the two `docs/` carriers that say "one line" say two | `documentalist` | `docs/monitoring.md`, `docs/orchestration.md`, **`tests/test_docs_headings.py`** (new) | `R-6a` (frozen text) | `tester` |
| **`R-8`** | *The conformance guard cannot be softened* — the row-scoped predicate and six evasions | `product_designer` → `tester` | `tests/test_design_checklist.py` | — (sequenced, one worktree) | `tester` |
| **`R-5`** | *The authority pins the block's form, the fold, the register's semantics, the consultation record and the release gate* — three amendments, eight mints, `C1`/`C2` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, both mirrors | `R-10`, `R-1`, `R-2`, `R-3`, `R-6a`, `R-4` | spec gate **at the new blob**, `itso`, `documentalist`, `product_designer` |
| **`R-6b`** | *The design pages state the two-line pair, the marker rule, the ordinal rule and the fold* | `product_designer` | `docs/design/questions-block.md`, `interaction-guidelines.md`, `component-inventory.md`, `agent-monitoring.md` | `R-5` | `product_designer`, `tester` |
| **`R-7`** | *The record tells the remediation's story, and the plan can no longer be edited under its own feet* | `documentalist` (+ `itso` token, `dba_dwh_specialist` census) | `docs/tasks/orchestrator-gui.md`, `docs/README.md`, `CHANGELOG.md`, `docs/team-workflow.md`, `docs/releases/v2.3.0.md` (facts), `docs/tasks/acpgen-v2.3.0-closure.md` | `R-1`…`R-6b` | `spec_specialist`, `tester`, `itso` |
| **`R-9`** | *A run whose step set is not the set it declares is not delivered* — the delivery precondition of `D-16`, authorised by `OD-8` | `developer` | `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_state.py` | `R-3`, `R-6a`, `OD-8` | `tester`, `itso` |

**Order, as twelve commits on one branch:** `C1` `R-10` · `C2` `R-2` · `C3` `R-1` · `C4` `R-3` · `C5` `R-6a` · `C6` `R-4` · `C7` `R-8` · `C8` `R-5` (`C1`, blob moves, pin red by design) · `C9` `R-5` (`C2`, re-pin) · `C10` `R-6b` · `C11` `R-7` · `C12` `R-9`. **One branch, no sub-branches**: `AGENTS.md` step 3 requires both independent reviews on the **same** synchronized commit, and no two increments need disjoint worktrees once `R-4` and `R-8` are sequenced (`DEV10-10`).

**The inversion, widened.** The **code lands before the clause** for two byte freezes — `F-1`'s pair (`R-6a`) and `F-5`'s fold (`R-10`) — because a clause must not be pinned against text that does not exist (`TL9-R-07`, `B-1`). Every other amendment is pinned first and implemented after. v1 named `R-1` as `F-1`'s carrier and ordered `R-5` before `R-6`; both are corrected (`ARC10-R-05`).

### 4.1 The previews a person can run

`AN-R-22` requires each previewable increment to name the fixture, the command, the expected result and the limit. Two qualify; the rest are verified by test only and the plan says which.

| Preview | Seed | Command | Expected | Known limits |
| --- | --- | --- | --- | --- |
| **`P-1`** after `C2` | `docs/design/demo/questions_fixture.py` (**tracked**; the precedent is `docs/design/demo/demo.py`), seeding a temporary root through `Store.create` + `record_questions` with the French fixture | `python -m orchestration questions RUN_ID` from a Windows-absolute workspace | header `80`, `Q1/1 décision …` with the accents **folded**, one ` 1) … (recommended)` marker, closing pair `(59, 38)`, longest line `≤ 80`, exit `0` | the console needs no agent backend for this verb; a redirected capture is CRLF, so width rows run through `tr -d '\r'` |
| **`P-2`** after `C3` | the same seed plus `docs/design/demo/lock_store.py`, which opens a second connection and holds `BEGIN IMMEDIATE` past `busy_timeout` (`5000` ms, `state.py:153`) | `python docs/design/demo/lock_store.py &` then `python -m orchestration start RUN_ID --no-stdin` | the sentence `The agent needs operator decisions …`, **every** question, the block, **one** `Error:` line on stderr, exit `1`, within ~6 s | the fixture waits out the busy timeout by design; the seed cannot be created through `acpgen create` (`create vibe` needs `vibe-acp` on `PATH`, `create codex` needs `.codex/config.toml`), so it is seeded through `Store.create` |

**Not person-previewable, with the reason:** `R-4` and `R-7` are documents; `R-5` is a clause write whose evidence is the spec gate; `R-8` is a test predicate; `R-6b` renders the bytes `P-1` already shows; `R-9` needs a `task/*` repository, so its evidence is `AC-R14`'s fixture, not a preview (`AN-R-27`).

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
| `T-R4` | `documentalist` | `docs/monitoring.md` **all four edit sets** (heading, the `F-1` carrier at `:103`, `AN-R-13`'s provenance row, `AN-R-26`'s script); `tests/test_release_docs.py` has **no** slot, which is why the heading check is a **new** module | tester |
| `T-R8` | `product_designer` → `tester` | `tests/test_design_checklist.py` **one** slot, **re-declared**, sequenced — **not** the documentalist, and **not** parallel to `T-R4` | tester |
| `T-R5` | `spec_specialist` | `tests/test_spec_truthup.py` and `test_spec_blob_pin.py` are `T-R5`'s alone; **both mirrors** are its paths (no spec gate, no re-pin: the pin hashes `*.spec` only) | spec gate, itso, documentalist, product_designer |
| `T-R6b` | `product_designer` | the four design pages, **one** writer, after `T-R5` | product_designer, tester |
| `T-R7` | `documentalist` | one writer for the note; the release document's **facts** only, its verdict token is the `itso`'s | spec_specialist, tester, itso |
| `T-R9` | `developer` | `state.py`/`__main__.py`/`views.py` slots, last | tester, itso |

**Sequencing rule.** Each path has exactly one writer slot, *exclusive* or *sequenced*; a sequenced slot's later task base must contain the earlier commit (`git merge-base --is-ancestor`). Concurrent writers stay in separate worktrees cut by full SHA; `tester` and `itso` verify the **same** synchronized commit in independent sessions. A task that finds a path it does not own already modified stops and reports. `pyproject.toml` has **no writer** (`ARC-12`). **`OD-9` precedes `C1`**: the live store is copied, verified and recorded before the first increment's first open, because that open rewrites the file.

---

## 6. Acceptance checks

`cwd` is the repository root unless stated; `PY` = `../.venv/Scripts/python.exe -B` under `cd tests`. **staged** = red at the base, green at the landing; **guard** = green at the base and must stay green, so it cannot be staged; **record** = pins no live figure. Each new row states its kind **per limb**, which is the defect `TS11-05`, `-07`, `-09`, `-10` and `-11` found in v2's first cut.

### 6.1 The rows

| # | Requirement | Command | Baseline at `04d0c09` | Expected at the landing | Kind | Plant |
| --- | --- | --- | --- | --- | --- | --- |
| `AC-R01` | `R-A-20` as amended: sentence **and** every question print when the register write fails | `cd tests && PY -m unittest test_orchestration_questions.RegisterFailureTests` (new class) | **red**: `IntegrityError: register refused` escapes with stdout empty; the caught shape prints the sentence then `No open questions for <RUN>.` with the questions lost | exit `1`; stdout carries the sentence, each `Q{j}/{n}` line, one option row per option and the closing pair; stderr exactly one `Error:` line; `grep -c "def .*questions.*(" orchestration/views.py` finds **one** renderer | staged | print from the store again; and delete the `except sqlite3.Error` arm |
| `AC-R02` | a locked store is a one-line refusal, and `R-A-20` is not engaged because no step ran | `cd tests && PY -m unittest test_orchestration_cli_errors` | **green**: `OperationalError` from `store.recover()`, `main()` maps it, exit `1` | unchanged | guard | remove `sqlite3.Error` from the mapper |
| `AC-R03` | `R-A-24`: at most one marker per question, against data | `cd tests && PY -m unittest test_orchestration_questions.MarkerImmunityTests` | **red**: `  1) close (recommended) (recommended)`, `2` occurrences | one occurrence; `F-3`'s removal; width `≤ 80` | staged | a label carrying the literal; and the removal deleted |
| `AC-R04` | `RV-02`: no document carries a run-on heading | `cd tests && PY -m unittest test_docs_headings` (new module) | **red**: `grep -cE '^#{2,3} .*#{2,}' docs/*.md` → `1` in `docs/monitoring.md:89`, `1` in `docs/orchestration.md:167`, `0` elsewhere — **two**, and v1's `4` is corrected | `0` on every tracked `docs/**/*.md` and `README.md`; no heading text twice per file; the questions heading once per repaired file; `CHANGELOG.md` exempt with its reason; the scan is fence-aware | staged | three plants, each red on one predicate only: re-glue, split, delete |
| `AC-R05` | `AC-33b`: a blocked cell cannot be softened | `cd tests && PY -m unittest test_design_checklist` | **red**: operand = `BLOCKED_SUBJECTS`'s **6** keys against **10** verdict cells in `docs/design/wcag-2-2-aa-checklist.md`; evasions admitted: `compliant … satisfies`, `passes`, `compliance … demonstrated`, `satisfied` → `0` failures; `met` and `conforms` → `1` | all six red; the 31 other blocked rows clean; the blocked cells' words unchanged | staged | `met` (control) and `WCAG 2.2 AA compliant and fully satisfies SC 1.4.4` |
| `AC-R06` | `R-A-40`: the register is replaced as a set | `cd tests && PY -m unittest test_orchestration_questions.RegisterReplacementTests` | **red at question-set level**: recording `[a,b,c]` then `[z]` leaves `['z','b','c']`; option rows are replaced (`['z']`), which is why the row targets the question set and v1's "options likewise" is corrected (`TS11-14`) | `['z']`; options likewise; one transaction; `foreign_key_check` empty; the delete order options-then-questions; the row runs under `foreign_keys=ON` | staged | restore the per-ordinal upsert; and plant the reversed order |
| `AC-R07` | `R-A-41`: a superseded attempt does not print | same module, `AttemptScopedRegisterTests` | **red**: open attempts `[1,2]`; the block prints `Q1/2 old` and `Q2/2 new`; no shipped writer of `answered`/`withdrawn` | one attempt; superseded rows `withdrawn` in `retry()`'s transaction; the retry window prints the empty state, never a stale question | staged | delete the withdrawal statement |
| `AC-R08` | `R-A-39`: a recorded answer is not erased | same module, `RecordedAnswerTests` | **red**: `('answered','yes','operator')` → `('open',None,None)`; `foreign_key_check` empty | one sentence, no partial change, the row intact, `INSERT OR REPLACE` gone from the recorder, the refusal raised inside `write()` | staged | **a raw guarded `INSERT`**, and the code fix kept with the trigger dropped — a guarded upsert cannot redden (`DBA10-07`) |
| `AC-R09` | the write is paid once, and its cost is as recorded | the pin pair before and after each commit; `test_spec_blob_pin` at `C8` and `C9`; `test_spec_truthup`; the id and `S1` walks | `c607f6d6…`/3498 at `5668747`; guard set `Ran 189`; parity `26 == 26` | two pairs; red at `C8` by design, `OK` at `C9`; `DECLARED_HEADINGS` unmoved; `AMENDED_BLOCKS` gains `## 21`; `### 11.5` `7` → `11`; parity `34 == 34` | staged | revert one constant in the pin |
| `AC-R10` | `F-1`: the block's last two lines are the pinned pair | `grep -n 'QUESTIONS_CLOSING' orchestration/views.py`; the block tail; `cd tests && PY -m unittest test_orchestration_questions.ClosingLineTests` | **red against `F-1`**: shipped wrap `(79, 18)`; sentence `98`; header `80` | the pair read **from the constants** (`59`/`38`, `sum + 1 == 98`); clause, `docs/monitoring.md:103`, `docs/orchestration.md:181` and the two design pages agree byte for byte, each by its own task | staged | change one constant's width |
| `AC-R11` | `F-2`: no line above 80 for any stored ordinal, and `_wrap` gone | `cd tests && PY -m unittest test_orchestration_questions.OrdinalTotalityTests`; `grep -rc '_wrap' orchestration/` | **red for a TEXT ordinal**: a 200-character value prints a `221`-column line; **green for every `INTEGER`** (largest budget `43`); `_wrap` present at `views.py:114` | `-` outside `1..999`; no line above 80; `_wrap` absent | staged | a TEXT-ordinal fixture through a store write |
| `AC-R12` | `RV-17`/`RV-18`'s arithmetic is a guard, not a staged row | `cd tests && PY -m unittest test_orchestration_questions.OrdinalBudgetTests` | **green**: budgets `74/73/72/71` for `99/999/1000/12345`; the 64-bit ceiling gives `43` ≥ the 17-column mask floor | the same assertion over `1..999` | guard | none is possible — that is the finding |
| `AC-R13` | the record is complete and the cells are change-controlled | `git diff 04d0c09..HEAD -- docs/plans/ \| grep -cE '^\+\| AC-'`; §0.1's row set; `grep -c '^## ' docs/tasks/orchestrator-gui.md`; the retention table | **red**: v1 changed `5` cells with `0` table rows; the note has `10` sections; the inventory has no lifetime column | `0` unexplained cell changes; every change named; §0.1's id set equals the diff's; one row per corpus of §3.17.1 with its lifetime and its bytes-survive cell | staged | edit one cell with no delta row; delete one retention row |
| `AC-R14` | `ARC9-R-10` and `D-16`: a run whose step set is not the declared set is not delivered | `cd tests && PY -m unittest test_orchestration_state` on a fixture that is a real `task/*` repository with `deliver` patched | **red**: **control limb first** — six `passed` rows give `deliver` count `1` and `current_task_branch` non-`None`; the poisoned run prints `Run completed.`, exit `0`, count `1`; a renamed six-row run also gives `current() → None` | control `1`; poisoned `0` with one `Error:` line and exit `1`; renamed `0`; an unmapped kind `0` | staged | remove the `completion()` call; and the deletion itself is the fixture. The control limb is asserted first, because `current_task_branch` returns `None` on a plain temporary workspace and the row would otherwise pass vacuously (`TS11-03`) |
| `AC-R15` | no console verb is documented read-only | `grep -n 'read-only' docs/monitoring.md docs/orchestration.md docs/design/agent-monitoring.md README.md`; `cd tests && PY -m unittest test_release_docs` | **red**: claims at `docs/monitoring.md:130`/`:133`/`:183`, `docs/orchestration.md:311`/`:417`, `README.md:242`, `docs/design/agent-monitoring.md:65`; the verb migrates a pre-landing store | each claim qualified by its **subject** (the pattern at `docs/monitoring.md:122`); `AD-04` transcribed; the migration asserted **positively** | staged | plant a "read-only"; and a row asserting no digest movement |
| `AC-R16` | the counts are a shape, not constants | the full suite; the guard set; per module | `Ran 1566`, `OK (skipped=11)`; guard `Ran 189`, `OK`, `28/12/46/28/21/54` | the landing's own `(N, S, {module: count})` satisfies: guard total equals its per-module sum, every delta is attributable to a module a row names, `N` never falls, `S` never rises without a named skip | record — **no pinned literal**, which is what `TS11-07` found in v1 | — |
| `AC-R17` | `F-5`: the fold renders the request's accents, ahead of the budget | `cd tests && PY -m unittest test_orchestration_questions.AccentFoldTests`; the artefact rows | **red**: `_fit("Où est le dossier ? décision — «ok»", 60)` → `'O? est le dossier ? d?cision ? ?ok?'`; `count("?")` = **6** for **5** non-ASCII characters, because the fixture carries a literal `?`; the 60-`…` label measures `60` columns against budget `61` | count of `ord(c) > 126` is `0` on the mapped fixtures and `1` for one unmappable character; longest line `≤ 80` on the 60-`…` label; the fold ahead of `truncate` | **staged** for the mapping (red today, `?` printed); **guard** for the width limb (already green — a fold applied late measures `180`) | restore `?`; and move the fold after `truncate()` |
| `AC-R18` | the prompt and the block are one pipeline, two layouts | `cd tests && PY -m unittest test_orchestration_questions.PromptTests` (patches `input`) | **red**: `ask_operator` echoes the seed **twice**, carries `4` non-ASCII characters and **no** marker; it is outside every shaper | the prompt's rendered text **equals** `views`' rendering of the same record byte for byte; the seed absent; `0` non-ASCII; the marker on the endorsed option; longest line `≤ 80` | staged | a local re-implementation of the masking in `__main__.py` (`TS11-06`) |
| `AC-R19` | the plan carries its own delta, its revision and its pin instructions | `head -1 docs/plans/orchestrator-gui-remediation-plan.md`; `grep -c '^| [0-9]* |' …`; the id-set equality of §6.3 | **red**: v1's `head -1` reads "revision v1" and it has **no** delta table (`grep -c delta` → 2, both unrelated) | H1 reads "revision v2"; the delta table's id set equals the diff's changed-cell id set, `0` unexplained; the Approval row states what approval binds and that a text cannot carry its own hash | staged | add a cell with no delta row; re-read `head -1` |
| `AC-R20` | `D-18`: the cycle's verdicts are recorded at the blob they bind | `grep -n 'Gate record' docs/tasks/orchestrator-gui.md`; the block's five fields; `cd tests && PY -m unittest test_release_docs` | **red**: no such block exists; the only content-bearing record is the note's Annex A at `2df8299c…`/3304, four writes stale; the four claimed re-issues carry no issuer or stamp | one block, one path, re-issued at `c607f6d6…`/3498 and at every later landing blob, with blob, issuer, UTC stamp, per-increment verdict and the blob each verdict binds | staged | change one digit of the recorded sha256; delete one verdict |
| `AC-R21` | `AN-R-24`: the request is traced, and the operator's own element is named | `grep -c '^- ' spec/orchestrator_gui.fr.md`; §2.5's rows; `grep -n 'déclencher' spec/orchestrator_gui.fr.md docs/plans/orchestrator-gui-remediation-plan.md` | **red**: `20` bullets and `0` disposition rows; the element at `:38` is named in no plan; `./host_bridge/agent_clis_setup.sh` cited at `:96`/`:105` and absent (`git ls-files \| grep -c host_bridge` → `0`) | one row per bullet, `20` of `20`, each with a disposition and an evidence pointer; the `:38` element named with its console substitute; the absent script named and repaired in both mirrors | staged | delete one row; delete the `:38` row |
| `AC-R22` | the preview is reproducible by a person | the seed path; `git ls-files docs/design/demo/`; the two commands of §4.1 | **red**: v1's preview names no fixture and cannot be run (`build/` is gitignored; `create vibe`/`create codex` need a backend) | the seed is **tracked** and the two commands reproduce `P-1` and `P-2` as §4.1 states, with the CRLF normalisation named | record — artefacts under `build/previews/` are not evidence | — |
| `AC-R23` | `DBA10-01`: a register-only store acquires its guard | `cd tests && PY -m unittest test_orchestration_questions` with a fixture holding `register_script()` only; `SELECT count(*) FROM sqlite_master WHERE type='trigger'` | **red**: `0` triggers in, **`0` out** — the presence read is a table-set test, so the guard is never created | one `Store()` open → `1` trigger, `foreign_key_check` empty, `R-A-26`'s identity unchanged | staged | the **register-only fixture** is the discriminating limb; `count == 1` alone passes without the read (`TS11-11`); plant the removal of the per-object read |
| `AC-R24` | `R-A-38`: the inventory names each corpus, its mask, its lifetime and the fate of its bytes | §3.17.1's table; `grep -c 'run_env' docs/tasks/orchestrator-gui.md`; the sentinel probe | **red for the document limb**: no lifetime column, `questions.answer` unmentioned, `run_env` unmentioned; **green for the behaviour limb**: `secure_delete` `0`, a sentinel survives the grant's deletion (`1`) and `VACUUM` clears it (`0`) | one row per corpus, `run_env.value` named, the surviving bytes on a lifetime's end disclosed with the `VACUUM` pass named, `questions.answer` marked "no producer"; `audit.token_prefix` marked "does not bind until a producer exists" | **staged** for the document limb, **guard** for the behaviour limb | delete one row; delete the `VACUUM` sentence |
| `AC-R25` | `R-A-20`'s amendment is measured, not just written | `grep -n 'R-A-20' spec/acpgen_and_monitor.spec`; `cd tests && PY -m unittest test_orchestration_no_stdin test_orchestration_questions.RegisterFailureTests` | **red**: the clause's `*Check:*` names only `--no-stdin`, and no test of the nine classes covers the refused-write path | the `*Check:*` states both limbs; the two suites assert them; the clause keeps one `SHALL` and one keyword | staged | delete the failure limb from the `*Check:*` |
| `AC-R26` | `R-A-32`'s `*Check:*` is a token predicate over the prose, not a scene | `grep -c conformance` / `grep -c conforms` on the Part A `## 20` window; `cd tests && PY -m unittest test_spec_truthup` | **red**: `conformance` `2`, `conforms` `0`, so v1's needle made the limb vacuous | the predicate names the tokens it forbids and the window it reads; `0` claim-bearing occurrences; the section's own acceptance paragraphs removed | staged | restore the word the clause forbids |
| `AC-R27` | `R-A-34` records a consultation, and the inheritance carries its bars | the record's shape; `grep -c 'never by a later plan' docs/plans/orchestrator-gui-remediation-plan.md docs/plans/orchestrator-gui-reentry-plan.md` | **red**: v1 carries `0` of the three bars (v8 carries `1`); no table with one row per source exists for the interpreter and SQLite identifiers | one row per source with URL, UTC stamp and result; the dated KEV row cited with `catalogVersion 2026.12.04`; the three bars present; one row asserting the inheritance and its reopen condition | staged | replace the dated KEV row with `clean`; delete one bar |
| `AC-R28` | `R-A-37`: the audit prefix is bounded by the one writer | `grep -rn 'INSERT INTO audit' orchestration/*.py`; `PRAGMA table_info(audit)` | **no producer** (`0`), the column is bare `TEXT`, `token_prefix` is `8` hex when written by hand and `64` hex survives | the clause states the bound, forbids the full digest, and states it does not bind until a producer exists; the writer that arrives enforces it | record today; **staged** at the first producer | write a `64`-character prefix through a test writer; the row reddens on the bound |
| `AC-R29` | `R-A-35`/`-36`: a disclosure names its preconditions, and an in-range High blocks | the release document's security-status row; the precondition table; `grep -c 'disclosed' docs/releases/v2.3.0.md` | **red**: the row names `2df8299c…`/3304; `CVE-2026-119371`'s scoping rests on a call-site search alone while the vector's second precondition is met by the `777` store | one disposition per in-range identifier (`out of range`, `time-bound acceptance`, `mitigation only`), no bare `disclosed`; each precondition with its measurement; the Medium limb stated | staged | delete one disposition; delete one precondition clause |
| `AC-R30` | the census: every text of the write carries its row, and every row its plant | the §6.3 map; `grep -oE 'AC-R[0-9]+' docs/plans/orchestrator-gui-remediation-plan.md \| sort -u` against §3.1's ids | **red** as v1 stood: five of eleven texts carried no row and `AC-R14`, `AC-R16`, `AC-R23`, `AC-R24` carried a limb that could not fail | each of the eleven texts carries at least one row with a command, a baseline and a plant; the delta table's id set equals the rows the landing changes; no row pins a live figure | staged | delete one row; make one plant vacuous |

**Withheld:** `ARC9-R-08`'s row (§8.3); `RV-18`'s plant is withdrawn as vacuous (`TS10-R-11`). No withheld row stands in for an obligation a staged increment lands.

### 6.2 The thirteen reconciliations applied to the specialists' sets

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
12. **The eleven texts printed and hash-pinned** (`ITSO2-04`) — adopted: §3.2.1 prints the three `## 21` clauses and `AC-R30` counts the rows.
13. **The gate record named by path and declarant** (`SS10-01`, `TS11-09`) — adopted: `D-18`, `AC-R20`.

### 6.3 The census: eleven texts, their rows, and the id-set equality

| Text | Kind | Rows |
| --- | --- | --- |
| `R-A-20` (amended) | amendment | `AC-R01`, `AC-R25` |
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

**The mechanical check** (`AC-R30`): every id in §3.1 appears in this table and carries at least one row above; every row in §6.1 carries a command, a baseline and a plant or the word "record"; and the id set of §0.1 equals the set of `AC-R` ids the diff from `04d0c09` actually touches. A landing that changes an acceptance cell without a delta row reddens it, and so does a delta row for a cell that did not move.

---

## 7. Role contributions — what each gave, and where it stands

### 7.1 The eleven sessions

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

### 7.2 Availability and independence

No required role unavailable. One **process** gap: the `team_lead`'s runtime exposes no delegation tool, so the four waves were dispatched from the primary thread — sixth session — and its briefs are reproduced in this table rather than referenced. One **source** gap carried from earlier records: the CISA KEV feed and the PSF `www` pages refused automated access in the consultations of `2026-12-05`/`-07` (`docs/dependency-advisories.md`, the release cut's note §7.5); **this step made no external request** and claims no consultation of its own. Independence: eleven separate sessions, each briefed with role id, profile path, `AGENTS.md` and the base commit, none sharing a context with another; `tester` and `itso` sign the same commit only at integration, and at this phase neither signed one.

### 7.3 Per-increment design impact

| Increment | Impact | Reason |
| --- | --- | --- |
| `R-10` | **material** | Changes printed bytes twice over: accents fold instead of `?`, and the interactive prompt becomes masked and width-bounded, which is a new promise in `interaction-guidelines.md`'s verbatim table |
| `R-2` | **material** | Changes printed bytes on the row a person reads, including the prompt, which shows no marker today |
| `R-1` | **narrow** | Happy-path bytes unchanged; the failure path prints an `Error:` line where the block used to be |
| `R-3` | **narrow** | The form is untouched; *which* questions print changes, and the counter `n` must equal the printed count |
| `R-6a` | **material** | `F-1`, `F-2` and the deletion of `_wrap` change the block's bytes |
| `R-4` | none | No `surface:` marker, no design artefact; the two `docs/` carriers it edits are drift the design role names but does not own |
| `R-8` | **narrow** | No operator-facing bytes; it is the evidence vocabulary of an artefact the design role owns |
| `R-5` | **material** | Pins the block's presentation, so its gate compares bytes to a wording that must exist first — hence §3.3 and the inversion |
| `R-6b` | **material** | The four pages state the pair, the marker rule, the ordinal rule and the fold |
| `R-7` | narrow | One disclosure row, one design sentence, one gate record |
| `R-9` | narrow | A refusal sentence on `run_steps`, where `AC-R14` records today's `Run completed.` — the `error-line` component, not "none" (`PD2-05`) |

Count: **5 material, 5 narrow, 1 none.**

### 7.4 The five ID spaces

Each finding id belongs to exactly one document and every citation names its document inline. v1's ids (`TL9-*`, `AN-R-01`…`-21`, `PD-R-*`, `SS9-*`, `ITSO-R-*`, `DEV9-*`, `DBA9-*`, `ARC9-*`, `TS10-*`, `DOC9-*`) are cited as the record of an earlier step and are not re-minted; this revision's are `TL10-*`, `AN-R-22`…`-27`, `SS10-*`, `ITSO2-*`, `PD2-*`, `ARC10-*`, `DEV10-*`, `DBA10-*`, `TS11-*`, `DOC10-*`, `OPD10-*`; this document's decisions are `D-01`…`D-19`, its frozen texts `F-1`…`F-5`, its rows `AC-R01`…`AC-R30`. `AC-30`/`AC-33b`, when cited, name their parent document (`TL10-06`).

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

Plan step, **second attempt** — **eleven independent consultations in four waves** · no required role unavailable · nested delegation unavailable to the `team_lead` (sixth session), recorded, its assignments dispatched from the primary thread · no external request made by this step, and the source refusals of earlier records are cited, not repeated · **spec gate**: `REJECT` at this phase — the plan admits the three amendments and `F-5`, and withholds the mint until `OD-5` authorises it and the record exists; no verdict binds at `c607f6d6…`/3498 (`SS10-01`), and the plan records that rather than assuming a grant · **ITSO**: `WITHHELD` at `c607f6d6…`/3498, which **does not gate approval** (`D-13`); `R-5` voids it and the re-verdict is owed at the new blob · **design gate**: `REJECT for approval` with four blocking findings, all paid in §3.3/§3.15/§4 · **tester**: **`PLAN-REJECT` stands** on `TS11-01`…`-12`; §6.1 pays each and §6.3 makes the census mechanical, so the gate is **open, not passed** — the `tester` must re-rule on the bytes, not on this table · **operator_delegate**: the five recommended options adopted, one signature reserved (`OD-7`) · the gate record of `D-18` is the artefact every later phase is measured against · **implementation authorisation is not granted by this document; the console owns approval.** Files written by this step: this plan, its contributions record, and one `CHANGELOG.md` bullet.

---

## 9. Les décisions opérateur — cinq `OD-*`, une signature réservée

Ce que v1 posait comme cinq questions dans le corps du plan devient cinq décisions numérotées, chacune avec sa portée. L'`operator_delegate` a adopté l'option recommandée des cinq ; **une seule ne lui appartient pas** : l'acceptation de risque de l'`OD-7` doit être signée par l'opérateur humain (`agents/itso.md` §3 et §5, `OPD10-03`). Aucune question déjà tranchée n'est reposée : `OD-1`, `OD-3` et `OD-4` restent où vous les avez laissées, et les reports `I2b`, `I4`, `I5`, `I8` et la route de réponse du hub ne sont pas rouverts.

| Id | Décision | Option retenue | Autorise | N'autorise pas |
| --- | --- | --- | --- | --- |
| `OD-5` | approuver ce plan **et** son écriture d'autorité unique — huit identifiants créés (`R-A-34`…`R-A-41`), trois clauses amendées (`R-A-20`, `R-A-24`, `R-A-32`) | **1 (recommandée)** : approuver les deux comme un seul acte | le contenu gelé de §3.2.1 et de §3.3, et une écriture `R-5` | ni le landing, ni l'intégration, ni un second blob, ni la levée du `WITHHELD` |
| `OD-6` | CPython `3.14.7` porte `CVE-2026-19445` (9.2 CRITIQUE) et `CVE-2026-19553` (7.6), corrigées en `3.14.8` | **1 (recommandée)** : passer l'environnement à `3.14.8`, re-mesurer la suite, le jeu de garde (`189`) et `sqlite3.sqlite_version`, réémettre le verdict au nouveau blob | le changement d'interpréteur et ces re-mesures, consignées comme figures d'état vivant | aucune acceptation de risque ; si `3.14.8` rougit un test, l'incrément s'arrête et le plan revient |
| `OD-7` | SQLite `3.50.4` porte douze avis en portée, dont quatre `7.8` HIGH ; le correctif commun est `3.54.0`, et la version embarquée par CPython `3.14.8` n'est pas mesurable ici | **1 (recommandée)** : mesurer après `OD-6` ; si la version reste en portée, un instrument d'acceptation borné nommant chaque identifiant et le blob, `I9` en mitigation seulement | la mesure et la rédaction de l'instrument | **la signature** : elle est la vôtre, pas celle du délégué ; et l'énumération doit être réconciliée en une seule liste avant signature |
| `OD-8` | l'achèvement d'une run est déduit de l'absence de lignes, donc tout écrivain du magasin atteint `deliver()`, qui fusionne et pousse avec les identifiants de la console | **1 (recommandée)** : autoriser `R-9`, une précondition de livraison comparant l'ensemble des noms d'étapes à l'ensemble déclaré, en échec fermé | un incrément court, sandboxé, avec sa ligne d'acceptation et ses deux gates | la correction complète (l'achèvement comme fait enregistré, `I9`), et qu'on cite `R-9` comme une lecture d'achèvement |
| `OD-9` | le magasin est accessible en écriture à tout compte local, et une première ouverture le réécrit (mesuré `20480` → `90112` octets, empreinte changée) | **1 (recommandée)** : une copie de sauvegarde vérifiée **avant** la première ouverture du premier incrément, chemin, taille et empreinte consignés dans la note | la copie et sa vérification | que la copie dorme à côté du magasin : répertoire et fichier sont `777` ; l'emplacement doit être hors dépôt et de mode restreint, et la copie entre au recensement de `R-A-38` |

**Ce qui reste à l'opérateur humain, et rien d'autre :** signer l'instrument borné de `OD-7` (et de tout identifiant qui survivrait à `3.14.8`), et approuver ce plan dans la console. Les cinq options recommandées sont adoptées ; le cycle ne lande rien tant que `OD-6`/`OD-7` n'ont pas déplacé les composants hors de portée ou produit cette signature, et `R-9` ne s'exécute pas si `OD-8` est refusé.
