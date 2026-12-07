# Consultation record — orchestrator GUI remediation, revisions v2 and v3

| Key | Value |
| --- | --- |
| Step | plan, **second attempt**, read-only. Branch `task/acpgen-v2.3.0`, base `04d0c0921c2478ccafea65604d3039a4075dbe9f`, tree clean. |
| Plan it serves | [`orchestrator-gui-remediation-plan.md`](orchestrator-gui-remediation-plan.md), **revision v2**. This record holds each role's contribution; the plan holds the dispositions, the delta, the increments and the rows. |
| Sessions | **eleven, in four waves**, each a separate generic subagent briefed with its role id, its profile path `/mnt/c/DEV/AcpGenerator/agents/<id>.md` and `AGENTS.md`, instructed to read both before acting and to work read-only. Wave 1 `team_lead`, `analyst`; wave 2 `spec_specialist`, `itso`, `product_designer`; wave 3 `architect`, `developer`, `dba_dwh_specialist`; wave 4 `tester`, `documentalist`, `operator_delegate`. |
| Authority | `spec/acpgen_and_monitor.spec`, `sha256` `c607f6d6…a3d0`, **3498** lines, `PINNED_COMMIT` `5668747`, measured at the base. Re-measured by the primary thread and by four sessions. |
| Method | every wave used the previous wave's findings as its brief; independent sessions ran in parallel within a wave; the primary thread reproduced each blocking claim it relied on and labelled the rest as reported. Probes used temporary roots outside the repository, and `.acp-orchestrator/state.sqlite3` was opened `mode=ro` at most. |
| Source gap | this step made **no external request**. The refusals the security role records belong to earlier dated consultations (`docs/dependency-advisories.md`, the release cut's note §7.5) and are cited, not repeated. |

---

## Wave 1

### `team_lead` — delivery and governance

No nested delegation tool in its runtime (**sixth session**); its assignments were dispatched from the primary thread. Rulings: `Q2`/`Q4` are the `itso`'s own, `Q5` the `product_designer`'s plus a spec text, `Q1` an obligation of the validate step, `Q3` an `architect` option with an operator authorisation only; plan approval and the id mint are **one** numbered `OD`.

| Id | Finding |
| --- | --- |
| `TL10-01` | v1 is a revision with **no delta table**, so a reader of the tip cannot separate what v2 changed from what was reviewed. Requires a cell-by-cell table, an H1 naming the revision, and an approval record. |
| `TL10-02` | No `OD-*` minted and no `operator_delegate` session: `grep -c 'recommandé'` → `6`, `grep -c 'OD-'` → `5` (all pre-existing), `grep -c operator_delegate` → `2`, both inside a quoted string. |
| `TL10-03` | The plan is submitted over the `tester`'s `PLAN-REJECT` (`:335`, `:400`); §6.2's "adopted" is the Lead's reconciliation, not the tester's confirmation. |
| `TL10-04` | The three v8 gate re-issues the parent made a precondition of approval were never paid, and no artefact records them. |
| `TL10-05` | `RV-12`'s check as owned in `R-4`/`R-7` is written and satisfied by the one role it measures (`grep -rn "revision v" tests/*.py` → no match). |
| `TL10-06` | `AC-30`/`AC-33b` are parent-plan rows outside §7.4's declared id spaces. |

**Verdict: REJECT v1 as approvable.** v2 lands if it carries `TL10-01`…`-04`, convenes `operator_delegate`, and leaves the operator exactly one decision bundle.

### `analyst` — functional requirements

Outcome the cycle can deliver: **no new surface**. What a person obtains is the questions block printing and staying readable when the store refuses or is contended, one marker per endorsed row, no superseded question, no erased answer, the accents rendered instead of `?`, and two documents getting their sections back. That is an **inherited** outcome, and v1 never said so.

| Id | Finding |
| --- | --- |
| `AN-R-22` (BLOCKING) | Every increment must state the outcome a person obtains and a preview a person can reproduce. v1's only preview (retry a run and hold the store) had no fixture: `print_questions` is reachable only from `run_steps`, the sole seeding path is a test, and holding the lock needs `BEGIN IMMEDIATE` from a second process. |
| `AN-R-23` (BLOCKING) | The French block's readability must be settled in-plan with a frozen text per branch and a row that measures an accented label; `R-A-24` pins the `?` and no row measured a French fixture. |
| `AN-R-24` (BLOCKING) | The request traceability is stale and the operator's own element — *déclencher un flux sur les .spec ou .md en français et anglais* — is named nowhere (`grep -c déclencher` → `0`), although its substitute ships. |
| `AN-R-25` | Dispositions must name an increment that owns the file (`AN-R-13` → `R-7`, whose paths hold no `spec/` file). |
| `AN-R-26` | The mirror tells a person to run `./host_bridge/agent_clis_setup.sh`; `git ls-files \| grep -c host_bridge` → `0`. |
| `AN-R-27` | `R-8` and `R-9` deliver no user outcome; `R-2` is the first person-visible change and should lead. |

**Verdict: FUNCTIONAL — REJECT for approval**, approvable once the outcome statement, the seeded previews, the current traceability and the frozen fold text are in.

---

## Wave 2

### `spec_specialist` — specification quality, owner of `R-5`

Rulings: **eight ids, not nine** — `R-A-42` duplicates `R-A-20`'s unconditional `SHALL` (`spec:1147`), so `RV-01` is `R-1`'s code defect plus one sentence in `R-A-20`'s `*Check:*`; `R-A-37`/`-38` are not register semantics and move to `## 21`; `R-A-16`…`-19` are **retired, never minted** (v1's "stay unused" mislabels them); parity goes `26 == 26` → `34 == 34`; the mirror cost of the accent branch is **zero bytes either way**.

| Id | Finding |
| --- | --- |
| `SS10-01` (BLOCKING) | **No content-bearing verdict binds at `c607f6d6…`/3498.** The only record with content is Annex A at `2df8299c…`/3304; the four claimed re-issues carry no issuer, stamp or verdict. The plan step must record its own gate verdict at the blob it is approved against. |
| `SS10-02` (BLOCKING) | `F-5`'s fold **must run before the truncation budget**: a fold applied late turns 60 `…` into `180` columns. The frozen text is lawful literally (the authority already carries `393` `§`, `147` `—`, `27` `…`, `63` `→`). |
| `SS10-03` (BLOCKING) | A plan revision that changes a cell an approval carries must name every such change in its own delta table and state the three pin figures of the text it submits; an edit to a pinned cell voids the approval until they are re-recorded. |

**Verdict: specification `REJECT`** — admits the three amendments and `F-5`; withholds the mint until it is a minted `OD` and the three findings are paid.

### `itso` — security

Runtime re-measured: CPython `3.14.7`, SQLite `3.50.4`, OpenSSL `3.5.7`.

| Id | Finding |
| --- | --- |
| `ITSO2-01` (BLOCKING) | The in-range set is asserted, never evidenced: `grep -rn 19445` → `2` hits, both in the plan, for a **9.2 CRITICAL**; the twelve SQLite identifiers have no row; the counts do not reconcile (`12 + 2 + 1 = 15`). |
| `ITSO2-02` (BLOCKING) | **`Q1` is refuted**: a dated KEV consultation exists (`docs/dependency-advisories.md:39`, `catalogVersion 2026.12.04`, `2026-12-05T23:41:37Z`, 1814 entries, thirteen lookups). The residual is coverage and currency — a lookup, not an irreversible operator act. |
| `ITSO2-03` (BLOCKING) | v1's recommended `Q4` option contradicts `agents/itso.md` §3: four SQLite `7.8` HIGH entries have no unreachability exemption, so closing a precondition is a **mitigation**, never one of the three lifts. |
| `ITSO2-04` (BLOCKING) | The eleven texts are named and not printed (`grep -c SHALL` → `0` on the plan), so v2 could not be pinned and the parity claim was unverifiable. |
| `ITSO2-05` (BLOCKING) | The verdict of record names `2df8299c…` (13 occurrences, `c607f6d6…` → `0`) and `R-7`, which rewrites that row, has no `itso` gate. |
| `ITSO2-06` (BLOCKING) | `D-05` picks the `SE-2` reading that avoids firing the trigger; the tree's own precedent uses the content reading. Fail-closed: adopt the content reading and fire it. |
| `ITSO2-07`…`-09` | `R-A-37` has no producer; "`WITHHELD` on that limb alone" is false; and the plan as an artefact is clean — no listener, no route, no token, no secret, and no new at-rest corpus. |

**Verdict: `WITHHELD`** at `c607f6d6…`/3498 — and it states that this verdict **does not gate plan approval**. `R-5` voids every verdict at the old blob; the re-verdict is owed at the new one.

### `product_designer` — design (impact material)

| Id | Finding |
| --- | --- |
| `PD2-01` (BLOCKING) | The recommended accent option was **unpaid**: no increment owned the character rule, and the shipped test **asserted** the substitution (`test_orchestration_questions.py:209` `assertIn("?", block)` on a fixture that types no `?`). |
| `PD2-02` (BLOCKING) | `F-5` frozen with numbers: `_ascii_only('Où est le dossier « décision » ? …')` prints **9** `?` where the fixture types **1**; the frozen table gives **1**, fallback `0`, and runs inside the shaper between clip and truncate. |
| `PD2-03` (BLOCKING) | One pipeline, two layouts: `ask_operator` mentions none of the shapers, so a 300-column accented question prints a `324`-column prompt and a shaped secret prints in the clear. |
| `PD2-04` (BLOCKING) | The conformance guard's row-scoped predicate and its six evasions; **six** `BLOCKED_SUBJECTS` and **ten** verdict cells, not five; page-wide instead of row-scoped the same set reddens 29 legitimate lines. |
| `PD2-05`…`-09` | `R-9` is narrow, not none; `F-1`'s justification was false (both wraps give two lines); the pages have **one** writer; `F-1`/`F-3`'s bytes do not move under the fold; the `422` figure belongs to the request file, not the mirror. |

**Verdict: design — REJECT for approval** (four blocking), approvable once the character rule is owned, `F-5` frozen, the prompt unified and the predicate as worded.

---

## Wave 3

### `architect` — design and interfaces

| Id | Finding |
| --- | --- |
| `ARC10-R-01` (BLOCKING) | Completion has **two** sites (`state.current`, `views.status_lines`) and the poisoned run prints byte-identically to the honest one, so `R-9` is a delivery precondition, never a completion read — the latter would pin a member of `AD-01`'s read set, which `ARC-R-02` refuses. |
| `ARC10-R-02` (BLOCKING) | The declared step set is recorded nowhere (`create()` inserts what it is handed; the list is a module tuple), so the predicate must compare **names**, fail closed for an unmapped kind, and the absent declaration becomes the debt `AD-05`. |
| `ARC10-R-03` (BLOCKING) | `AD-01`/`AD-02` are not reproduced verbatim: three reopen bars are dropped (`grep -c "never by a later plan"` → v8 `1`, v1 `0`) and no row carries the inheritance. |
| `ARC10-R-04` (BLOCKING) | `AD-03` cites a configuration the tree never sets (`grep -rc setconfig orchestration/` → `0`); a planted trigger fired `0 → 2` on the shipped constructor. |
| `ARC10-R-05` (BLOCKING) | `F-1`'s carrier is `R-6`, not `R-1`, and v1's order (`R-5` before `R-6`) made the dependency circular. |
| `ARC10-R-06` (BLOCKING) | The fold's boundary is `orchestration/transcripts.py`, beside `clip`/`truncate`, in one shaper both layouts call; it must not go to `acpgen/presentation.py`, whose `ascii_only` **raises**, and it needs its own increment. |
| `ARC10-R-07`…`-09` | Order and parallel paths; no second route enumeration, renderer or read-contract clause once `-R-03` is paid; the contested crash class keeps its withheld row, with the trigger configuration removed as a mitigation. |

**Verdict: architecture — REJECT for approval**; five blocking interface defects mean v1 was neither buildable nor accurately inheritant as written.

### `developer` — implementation feasibility

Base figures re-measured: guard set `Ran 189 OK`, `test_orchestration_questions Ran 40 OK`, `test_orchestration_no_stdin Ran 3 OK`.

| Id | Finding |
| --- | --- |
| `DEV10-01` (BLOCKING) | `R-1` is not implementable as sequenced without the single renderer `R-2` introduces: `views.questions_text` renders store rows, and the step reports a different shape. |
| `DEV10-02` (BLOCKING) | `R-A-39`'s `BEFORE INSERT` trigger contradicts `AD-03`'s recorded control (`setconfig`/`ENABLE_TRIGGER` → `0` occurrences, `0` triggers in the store). |
| `DEV10-03` (BLOCKING) | The interactive prompt echoes a shaped secret in the clear (`password=hunter2` in the prompt, `5` raw non-ASCII, no marker) and carries it into the next agent prompt. |
| `DEV10-04`…`-10` | No increment owned the fold's documents; `F-5` unfrozen; the changing assertions named by module and line; `AMENDED_BLOCKS` and parity; the preview seed must be **tracked** because `build/` is gitignored and `create vibe`/`create codex` need a backend; `R-1`'s preview is a driver script that waits out the busy timeout; `R-6` must split into `R-6a`/`R-6b`. |

**Verdict: development feasibility — REJECT for the increments as cut**, approvable on the re-cut that starts with `R-2`, merges the renderer, settles `DEV10-02`, freezes `F-5` and splits `R-6`.

### `dba_dwh_specialist` — data and pipeline

| Id | Finding |
| --- | --- |
| `DBA10-01` (BLOCKING) | The migration's presence read is a table-set test, so a store carrying the register **without** the guard never acquires it: measured `0` triggers in, `0` out, on the live store's own population. The read must be per object. |
| `DBA10-02` (BLOCKING) | A lifetime that ends with a row's deletion must state whether the bytes survive it: `secure_delete` is `0`, a cleared grant stays readable, `VACUUM` clears it (`1 → 0`). |
| `DBA10-03` (BLOCKING) | The `token_prefix` bound is not a schema constraint (`PRAGMA table_info(audit)` → bare `TEXT`) and has no producer; the row must say it does not bind. |
| `DBA10-04`…`-08` | The replacement must name both statements in FK order and be planted reversed; the refusal belongs inside `write()`; a guarded upsert cannot redden unless the plant is a raw insert; a pre-landing store needs a verified backup before its first open (`20480 → 90112` bytes, digest changed); pipeline impact **nil**, measured at import, file and schema level. |

**Verdict: data — REJECT**; `D-04`'s trigger mechanism and `D-10`'s fingerprint were unbuildable as written.

---

## Wave 4

### `tester` — verification, re-cut of the row set

| Id | Finding |
| --- | --- |
| `TS11-01` | The reviewed artefact did not exist at the reviewed base (`grep -c 'AC-R17'` → `0`, H1 "revision v1"). |
| `TS11-02` | Five of eleven texts had no row: `R-A-32`, `R-A-34`, `-35`, `-36`, `-37`. |
| `TS11-03` | `AC-R14` is vacuous without a real `task/*` fixture: `current_task_branch` returns `None` on a plain temporary workspace, so all three limbs read `0`. |
| `TS11-04` | `AC-R17` must not count `?`: the fixture types one, so the count measures `6` for `5` characters. |
| `TS11-05` | `AC-R17`'s width limb is **green at base** (`60` against budget `61`), so it is a guard limb, not a staged one. |
| `TS11-06` | `AC-R18` admitted a second masking pipeline; the prompt's text must equal `views`' rendering byte for byte. |
| `TS11-07` | `AC-R16` called itself a record while pinning live figures. |
| `TS11-08` | `AC-R05`'s operand was ambiguous: `5`, `6` and `10` all in play. |
| `TS11-09` | `AC-R19`/`-20` pinned an artefact that does not exist; split by declarant, name the path, give the plant. |
| `TS11-10` | `AC-R24` mixed a staged document limb with a behaviour green at base; name `run_env`. |
| `TS11-11` | `AC-R23`'s `count == 1` passes without the presence read; the discriminating limb is the register-only store. |
| `TS11-12` | `AC-R21` needs an operand (`20` bullets; the element at `:38`) and the absent script is confirmed. |
| `TS11-13` | `AC-R10`'s four carriers span three owners; no task edited the words. |
| `TS11-14` | `RV-08` reproduces at **question-set** level, not at option level. |

**Verdict: `PLAN-REJECT` stands**; the row set is the right shape and clears only on `TS11-01`…`-12`, which §6.1 and §6.3 of the plan pay — and the gate is recorded **open, not passed**, because only the bytes can close it.

### `documentalist` — task notes and documentation

| Id | Finding |
| --- | --- |
| `DOC10-01` | The delta table's seven columns (`#`, cell, place, before → after, class, authority, measured at), the class vocabulary including the silent `criterion` class, and the scope ruling: the plan's own cells only, the note carrying a second table over its own. |
| `DOC10-02` | The note's revision plan section by section, including the live count in its §6 heading that the cycle's two writes falsify by construction, and the seven review items plus the delta. |
| `DOC10-03` | Traceability lives in the plan; the note carries evidence only and cites the plan by revision. |
| `DOC10-04` | `RV-02`'s check: a new module with three fence-aware predicates, three plants, and `2` measured where v1's row claimed `4`; the repair is a **replacement**, never a split. |
| `DOC10-05` | The retention table with column, mask, lifetime and the bytes' fate; `questions.answer` has no producer and a future writer is unmasked by default. |
| `DOC10-06`…`-08` | The release document must append the four pairs and re-anchor the token verbatim; it must not claim a grant or a closed advisory; and both mirrors must move together, with the absent script reworded as a host-side prerequisite. |

**Verdict: reject v1's documentation half**; v2 is approvable only with `DOC10-01`…`-08` carried and their checks run.

### `operator_delegate` — the batch

The five recommended options were adopted, and each carries what it does **not** authorise. `OD-5` approves the plan and its single write, not the landing. `OD-6` moves to CPython `3.14.8` and re-measures, without accepting any risk. `OD-7` adopts the procedure and **reserves the signature**: `agents/itso.md` §3 and §5 place a formal acceptance in the primary thread, and the enumeration must be reconciled into one list first. `OD-8` authorises `R-9` as a short sandboxed increment. `OD-9` authorises a verified backup of the store before the first open, outside the repository and mode-restricted, entered in the `R-A-38` inventory.

Conditions it placed on the plan: `OPD10-01` (the plan pins its own text and approval binds that blob), `OPD10-02` (each clause counted once, no cell citing an id the write neither mints nor amends), `OPD10-03` (a security risk acceptance names the human operator, its enumeration, its blob and its expiry — no delegate answer constitutes one), `-04` (a scope column per `OD`), `-05` (`R-9` lands with a clause or a declared exception).

**What remains for the human operator:** one signature — the time-bound acceptance of `OD-7`, and of any identifier that survives `3.14.8`.

---

## What the console decides

The plan is **not approved** by this record. Approval, and the authorisation the single authority write needs, are the console's (`OD-5`).


---

# Part 2 — the plan-review step: ten re-rules on v2

This part is written by the **plan-review step** (base `7d2f10f`, revision v3 of the plan). It is also the **review-phase instance of the gate record** that `D-18` requires, written **before** the plan is submitted rather than after it is approved (`PR-DOC-04`, `PR-SS-11`, `PR-PD-03`, `PR-TL-10`).

| Key | Value |
| --- | --- |
| Step | plan-review, **third attempt**, read-only. Branch `task/acpgen-v2.3.0`, base `7d2f10f`, tree clean at entry. |
| Sessions | **ten**, in three waves, each a separate generic subagent briefed with its role id, its profile path `/mnt/c/DEV/AcpGenerator/agents/<id>.md` and `AGENTS.md`, told to read both before acting and to work read-only. Wave 1 `team_lead`, `analyst`; wave 2 `spec_specialist`, `product_designer`, `tester`, `documentalist`; wave 3 `architect`, `developer`, `dba_dwh_specialist`, `operator_delegate`. |
| Availability | **No required role unavailable.** The `team_lead` exposed no nested delegation tool; the primary thread dispatched its assignments and the wave, which `AGENTS.md` names as the client-side fallback — a **client routing limit, not an unavailable role**. The `itso` was **reused, not re-consulted** (no new security subject; its `WITHHELD` verdict is not this step's to lift). |
| Method | every wave used the previous wave's findings as its brief; the primary thread reproduced each blocking claim it relied on and marks the rest "reported, not reproduced". Probes used temporary roots outside the repository, the live store was `stat`-ed and never opened, and no external request was made. |
| Checks re-run, not cited | guard set `Ran 189, OK`; full suite `Ran 1566, OK (skipped=11)`; authority `c607f6d6…`/3498, `PINNED_COMMIT` `5668747`; the plan v2 `5aab134a…`/611 and v1 `375b2cad…`/433 both reproduced. |
| Pin figures of revision v3 | `sha256` `e07ea596afc646ce7a0cba079cf847904a92e45e0ff9046a55d7fc5704bd6afa`, **868** lines, measured on the on-disk text of the file this record's commit carries. A text cannot carry its own digest, so it is recorded **here** and named in the commit message, and the `documentalist` re-measures all three at approval (`SS10-03`, `PR-SS-06`). |
| Independence | ten fresh contexts, none sharing one with another or with the eleven earlier sessions; `tester` and `itso` sign the same commit only at integration, and neither has signed one at this phase. |

## The verdicts of record

| Role | Verdict on revision v2 |
| --- | --- |
| `team_lead` | **REJECT** — `PR-TL-01`…`-10` |
| `analyst` | **REJECT** — `PR-AN-01`…`-09` |
| `spec_specialist` | **REJECT** — `PR-SS-01`…`-11` |
| `product_designer` | **REJECT** — `PR-PD-01`…`-09`; **its contribution matches the scope and does not drift into the web surface**, and **no increment draws a no-impact finding** |
| `tester` | **`PLAN-REJECT` — NOT CLEARED** — `PR-TS-01`…`-13` |
| `documentalist` | **REJECT** — `PR-DOC-01`…`-12` |
| `architect` | **REJECT** — `PR-AR-01`…`-13` |
| `developer` | **REJECT as written**, buildable on eight named edits — `PR-DV-01`…`-11` |
| `dba_dwh_specialist` | **REJECT** — `PR-DB-01`…`-09` |
| `operator_delegate` | **REJECT**, and its **v1 batch adoption is withdrawn** — `PR-OD-01`…`-08` |

**What that adds up to, stated plainly:** the cycle's *shape* survived — no session asked for a different scope, a different increment order or a different cycle. Its **arithmetic, its printed texts, its two previews, its gate record and its decision instrument** did not. Each is registered in the plan's §0.5 with its disposition.

## The three findings no role could close

| Finding | Why it is the operator's |
| --- | --- |
| `PR-TL-02`/`PR-OD-01` — approval was cast as `OD-5` | an `OD` answered on a recommended option is auto-resolved by `team_lead` rule 6, so the delegate's "adoption" would have *been* the approval, against `AGENTS.md` "Planning". Withdrawn in v3. |
| `PR-OD-02`/`PR-SS-04`/`PR-AR-04` — `SE-2` is expired and needs a new six-field acceptance | `agents/itso.md` §3/§5 and `SE-2`'s own reopen trigger place the signature in the primary thread. Minted as `OD-10`, signature reserved. |
| `PR-TL-03`/`PR-SS-05`/`PR-TS-08` — `AGENTS.md`'s pin-before-review rule is unmet (`git diff 04d0c09..7d2f10f -- spec/` is empty) | only the operator can authorise a departure from a rule, or reorder the cycle so the rule is kept. Minted as `OD-11`. |

## What this record does not do

It does **not** approve the plan. It does not lift the spec gate's `REJECT`, the design gate's `REJECT`, the `tester`'s `PLAN-REJECT` or the `itso`'s `WITHHELD` — none of them is a delegate's to lift, and the `itso`'s own verdict states it does not gate approval. Approval is the console's act and carries no numbered option (`D-21`).
