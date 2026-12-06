# Proposed plan — `v2.3.0` closure pass (revision v8)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v8 — awaiting the operator's approval and one scope answer.** The pass it describes does not implement the release; it closes the third review's blocking set and the findings the review left open, then hands the branch to a granted security verdict. **Nothing here is authorised or started.** |
| Request | `spec/acpgen_and_monitor.spec`, release `v2.3.0` (the spec is the request and defines its scope). Baseline pin: **`authority@8fc1bd41` = 3079 lines**, `sha256` `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, **unchanged** at `d876aec`, `135cc4b`, `406c238` and HEAD, and `git status --porcelain -- spec/` is empty. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `git rev-parse --short HEAD` → **`064e2bb`**. `git status --porcelain` → exactly **five** modified paths (§1.3); no staged path; `spec/` clean. |
| Predecessor | **v7** (`docs/plans/acpgen-and-monitor-plan.md`) remains the record of the **landed** pass: every task row `T0`…`T11` is on the branch. It is **not** superseded as history — only its "next step" is, and this plan replaces that. `docs/plans/acpgen2-plan.md` stays withdrawn by notice. |
| Prepared by | Primary thread, dispatching one read-only generic child per role, each given its role id, the worktree, the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` first. Fan-out one level deep. **Two waves:** wave 1 `analyst`, `architect`, `itso`, `tester`; wave 2, focused by wave 1, `developer`, `documentalist`, `dba_dwh_specialist`, `product_designer`. **No role was unavailable.** |
| Gate | `spec_specialist` is **not re-consulted this attempt**: no write under `spec/` has occurred since the gate last ran at `authority@8fc1bd41`, so the recorded verdict stands at that blob. If the operator answers the scope question with the *declare* option (§5.2), the spec moves and the gate **must** be re-run at the new blob before the next landing. |
| One open decision | **§5.2 `PH-1`** — a delivered console capability the authority never declares. Two admissible dispositions, priced in §5.2; the choice is the operator's. No other decision is open. |
| Counting rule | Every numeral carries its command, host and commit, or is marked *claimed by <role>*. A derived total is never typed against `HEAD` (§4 `AC-7`). |

## 0. Revision history

- **v8 (this document)** — the plan for the **closure pass**. It exists because the third review pass returned `NOT ACCEPTED` (`docs/tasks/acpgen-v2.3.0-review.md` §9) with three blocking findings and eleven non-blocking ones, and because two facts measured after it are not in any record yet: the **committed tree is red** (§1.1) and a **delivered console capability has no authority text, no test and no note row** (§1.4). Eight seats returned; four of them raised findings that changed this plan's shape (`AN-1`/`PH-1`, `IT-3`'s missing owner, `N-5`'s unmet terms, the unasserted second About surface).
- **v7** (`docs/plans/acpgen-and-monitor-plan.md`) — the landed pass, retained unedited as the record. Its task rows, acceptance checks and role register remain citable for what they authorised. Its open decisions are all closed.
- **v6 and earlier** — superseded; their line numbers and hashes are not citable.

## 1. Baseline, measured at `064e2bb`

### 1.1 The committed tree is red; the working tree is green

| Run | Source | Result | Status |
| --- | --- | --- | --- |
| **acceptance (working tree)** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | **Ran 1342 tests, OK (skipped=11)**, exit 0 | the baseline **only with the five uncommitted files present** |
| **committed tree** | the same command in a throwaway clone of `064e2bb` | **Ran 1337, failures=1, skipped=15** | **red**, on one test |
| host (both) | win64 CPython **3.14.7**, MSC v.1944 64-bit, `Windows-11-10.0.26300-SP0` | — | no other host is claimed |

**The single red is a real defect, not a flaky test:** `tests/test_acpgen_gui.py::PageStructureTests::test_the_constructor_line_is_byte_identical_to_the_authority` compares `acpgen.gui.CONSTRUCTOR_LINE` against the authority, and the committed literal is `Constructor: MC config` while `spec/acpgen_and_monitor.spec` fixes `Constructor: FPS Mobility and Transports - DBBI` at **two** headings (`grep -c 'Constructor: FPS'` → 2). `orchestration/monitoring_gui.py:18` carries the same stale literal and is asserted by **no** test (`grep -rl monitoring_gui tests/*.py` → 0).

**The five uncommitted files are the fix, not cosmetics.** They add exactly five tests and repair that one red: `acpgen/gui.py` and `orchestration/monitoring_gui.py` (the literal, request-sourced by Part A §16.12 and Part B §20.2 V12), `tests/test_orchestration_redaction.py` (review row `N-4`: a mutant copy of production with the `redact_argv` call removed, so the gate reddens on a production regression rather than on a test-local copy), `tests/test_orchestration_sandbox.py` (review row `N-9`: the two `resolve_contained` refusals and the escaping-row call site), and `agents/product_designer.md` (a governance text edit, §5.1 `D-6`).

**Skip composition, by id** (11 on the working tree): 6 × "the pty harness needs a POSIX pseudo-terminal" (`tests/test_achat_confirm.py` ×5, `tests/test_achat_token_surface.py` ×1) and 5 × the POSIX owner-only-mode family (`tests/test_achat_state.py::PermissionTests` ×4, `tests/test_achat_exitcodes.py::UnreadableStoreTests` ×1).

**A clone is not an equivalent measurement** and this plan does not use one for evidence: the clone run above also degrades four checks to skips (both blob-pin `git show` reads, the §12 numeral check, the state-database ignore check), which is why `skipped=` moves from 11 to 15. Evidence for `B-3` comes from the worktree with `git status --porcelain -- spec/` empty.

### 1.2 What the review left open

| Row | State at `064e2bb` | Evidence |
| --- | --- | --- |
| `B-1` advisory record | **closed** at `dea977e` | `docs/dependency-advisories.md` carries NVD/CVE and EPSS rows with feed and UTC stamp, a `CVE-2018-20225` row stating its disputed status, its `--extra-index-url` precondition and the hash-gate mitigation, and the vendor gap as a gap; `grep -c 'extra-index-url'` lands only in the record, and no lock carries one |
| `B-2` redaction residues | **closed by code, not by acceptance** | the premise in the review's own remedy list ("operator writes one sentence per residue") is superseded: both residues are closed in `orchestration/transcripts.py` and verified by the `itso` on the module's entry points; the note and the release document say so |
| `B-3` granted verdict | **open** | `grep -rn 'GRANTED' docs/` → 0 non-withheld hits |
| `C9`, `C12`/`IT-10`, `IT-11` | **open** with `B-3` | note `## Condition closure` rows |
| `IT-3` | **open and owned by no row** | note states it open in one place and re-accepted in another (§1.5) |
| `N-1`, `N-2`, `N-3`, `N-4`, `N-9` | **closed** | `docs/tasks/spec-blob-pin.md` now reads eight headings and nine keys; the redaction test docstring reads nine; `orchestration/views.py`'s `--raw` branch re-redacts; `N-4` and `N-9` land in the five uncommitted files |
| `N-5`, `N-6`, `N-7`, `N-11` | **open** | §4 `AC-5`…`AC-9` |
| `N-8`, `N-10` | **refuted, not fixed** | blob `8fc1bd41…` / 3079 verified at `d876aec`, `135cc4b`, `406c238` and `064e2bb`, so both pin statements are true and `PINNED_COMMIT` is truthful |

### 1.3 The five uncommitted files, classified

| File | What it changes | Source |
| --- | --- | --- |
| `acpgen/gui.py:55` | `CONSTRUCTOR_LINE` → the FPS line | **request** (Part B §20.2 V12, byte-identical) |
| `orchestration/monitoring_gui.py:18` | `CONSTRUCTOR` → the FPS line | **request** (Part A §16.12) |
| `tests/test_orchestration_redaction.py` | mutant-copy control | **review** `N-4` |
| `tests/test_orchestration_sandbox.py` | containment refusals | **review** `N-9` |
| `agents/product_designer.md` | principle 9: every screen size, reviews at several sizes | **operator-authorised governance**, no plan row |

None of the five is scope creep; three are requirements work, one is a review row, one is a record.

### 1.4 `PH-1` — a delivered capability the authority never declares

| Measurement | Result |
| --- | --- |
| `git show --stat 290df3d` | `orchestration/state.py`, `orchestration/__main__.py`, `agents/team_lead.md`, `CHANGELOG.md:122` |
| code | `runs` gains `phase TEXT NOT NULL DEFAULT 'dev'`; an idempotent `ALTER TABLE runs ADD COLUMN phase`; `create(…, phase="dev")` with a `WorkflowError` on an unknown value; `--phase {dev,prod}` on `create` **and** `start` |
| `grep -c -- '--phase' spec/acpgen_and_monitor.spec` | **0** — the spec declares no run phase |
| `grep -rc -- '--phase' tests/` | **0** — no test names it |
| `grep -c '^| v1\.' spec/acpgen_and_monitor.spec` | **10** — no §13 row names it |
| `orchestration.__version__` | `1.15.0`, unmoved |
| readers of the column | **none**: `views.runs_text` prints id, kind, created; no snapshot field, no GUI column |
| `agents/team_lead.md` rule 8 | depends on the field ("the run entry's phase is `dev`") and therefore authorises a bypass that no code consults |

It breaches `R-A-05` (every delivered capability has exactly one §13 row), the Part A coupling rule (the component version *is* the highest delivered capability amendment id) and the `T1b-3` agreement test's reach — that test agrees because all three declarations still say `1.15.0`, so it cannot see an undeclared capability. `R-A-06` cannot host it: that item's own check excludes "no console string, pane, widget, **command** or `v1.x` behaviour". **A reservation is not admissible** — `R-A-05` has no waiver clause, and `agents/itso.md` §3 lets the operator risk-accept findings, never norm text.

### 1.5 Condition state

19 of the review's 24 condition rows are closed with evidence (`C1`–`C8`, `C10`, `C11`, `C13`, `IT-1`, `IT-2`, `IT-4`…`IT-9`). Open: **`C9`, `C12`/`IT-10`, `IT-11`** (all four by `B-3`) and **`IT-3`**, which `B-3` does not address: the note states it open where the condition table lists it and states the same subject re-accepted for `v2.3.0` under `BLK-POSIX-FIXTURE`, so the record carries one thing twice, once open and once accepted.

## 2. Scope

**In scope** — each item is an open review row, a measured defect, or the work `B-3` needs:

1. **Land the residue** (§1.3) as one commit, with the two assertions the design and verification seats require: the constructor line asserted **by heading equality** on **both** surfaces, and a test that reaches `monitoring_gui.about_text` (§4 `AC-1`, `AC-2`).
2. **Resolve `PH-1`** — the operator's answer (§5.2), then exactly one of the two priced dispositions.
3. **`N-5`** — register the flag-spelling scope in the **release document** with scope, expiry and reopen trigger, and keep the note's scope sentence; **no code change, no spec write** (§5.1 `D-1`).
4. **`N-6`** — the consequence sentence: the positional rule is wider than the norm's exemplars, so a transcript no longer proves what ran.
5. **`N-7`** — replace the typed self-referential total with a parent-derived command form, in both documents.
6. **`N-8`/`N-10`** — record the refutation with the four-revision equality measurement.
7. **`N-11`** — a per-commit record table for every landing that no plan row owns, graded by kind, with the operator's authorisation sought at approval (§5.1 `D-6`).
8. **`IT-3`** — one value: re-accepted for `v2.3.0` with `D-5`'s trigger, naming **two subjects** (the `achat` at-rest permission verdict and the console registry's at-rest effect, which is asserted on no host because the `st_mode` check sits inside `if os.name == "posix"`).
9. **Database reservations** — the four migration debts named, not fixed (§6).
10. **Documentation, then verification, then the verdict** — a new closure note, in-place corrections, a re-measured suite, and a **granted** `itso` verdict at the shipped blob.

**Out of scope, as decisions rather than omissions:**

- **Any write under `spec/` unless `PH-1` is answered *declare*.** A spec write moves the blob and voids the very verdict `B-3` waits for; the pass is priced to need none (§4 `AC-4`).
- **`N-5`'s widening** (adding `pwd`/`P` to the closed set): it edits `R-A-03`, its cardinality words, the truth-up extraction, the blob-pin decoy set and the blob, and it widens the fail-closed false positives `N-6` names — for a minor residue (§5.1 `D-1`).
- **Fixing the migration's check-then-act** (`DB-02`): named as debt with a reopen trigger; the mitigation is one writer at a time.
- **A POSIX run**, the `acpgen2` direction, the Part A §12 suite, `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, and any revert, rebase or force-push of a published commit.
- **Any Part B data-vault artifact**: the diff touches no golden, no DDL, no load SQL, no DV rule; `DB-16` stays open and named.

## 3. Task order and ownership

One writer per file. `CHANGELOG.md`, `docs/releases/v2.3.0.md` and `docs/monitoring.md` are written **once**, in `C3`, after `C2` is decided.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **C1** | Land the residue and close the two assertion gaps: the five §1.3 files, plus the constructor assertion rewritten to compare the line **located under each heading** (`§16.12`, `§20.2 V12`) with `==` against **both** module literals and against each other, plus a new `tests/test_orchestration_monitoring_gui.py` that exercises `about_text()` without Tk | `developer` | `acpgen/gui.py`, `orchestration/monitoring_gui.py`, `tests/test_acpgen_gui.py`, `tests/test_orchestration_monitoring_gui.py` (new), `tests/test_orchestration_redaction.py`, `tests/test_orchestration_sandbox.py`, `agents/product_designer.md` | — | `product_designer`, `tester`, `itso` |
| **C2** | `PH-1`, **one disposition only**: **(A)** declare — `v1.17`, Part A component `1.17.0`, the declarations moved in one commit, the §13 row, `R-A-05`'s count sentence, a normative block for the field and its refusal, the `S1` record, the help-text unification, a read path, and the migration tests; **(B)** withhold — revert the `state.py` and `__main__.py` hunks of `290df3d`, revert `CHANGELOG.md:122`, reword rule 8 off the field, and add the orphan-column drill | `developer` under `architect` | **(A)** the authority's Part A blocks, `orchestration/__init__.py`, `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_state.py`, `tests/test_orchestration_component_version.py`, `tests/test_spec_truthup.py`, `tests/test_spec_blob_pin.py`; **(B)** `orchestration/state.py`, `orchestration/__main__.py`, `agents/team_lead.md` (rule 8 only), `CHANGELOG.md` (one line), `tests/test_orchestration_state.py` | the operator's answer | `architect`, `itso`, `dba_dwh_specialist`, `tester` |
| **C3** | Documentation closure: the new `docs/tasks/acpgen-v2.3.0-closure.md` (ten sections, §4 `AC-12`), and the in-place corrections — `N-5` release row, `N-6` sentence on the reader's page and in the release, `N-7`'s wording form, `N-8`/`N-10` refutation, `N-11` record table and authorisation sentence, `IT-3` to one value, the landing-kind derivation, the release document's clone figure replaced by the worktree figure | `documentalist` | `docs/tasks/acpgen-v2.3.0-closure.md` (new), `docs/tasks/acpgen-v2.3.0.md`, `docs/releases/v2.3.0.md`, `docs/monitoring.md`, `CHANGELOG.md` | `C1`, `C2` | `team_lead`, `itso`, `product_designer`, `analyst` |
| **C4** | Verification at the landing: the suite re-measured on the acceptance host with a clean tree, the skip set asserted by id, every §4 check executed, and the evidence written with command, host, commit and blob | `tester` | evidence only; it may change no rendered string and no module under `acpgen/` or `orchestration/` | `C1`–`C3` | `team_lead` |
| **C5** | **`B-3`: the granted verdict** — `itso` re-reads the security clause set at the shipped blob and issues `GRANTED` with blob, line count, interpreter, platform and umask, or withholds it with named conditions | `itso` | the verdict record inside `docs/tasks/acpgen-v2.3.0.md` (its condition rows only) | `C4` | `team_lead` |
| **C6** | Release-document finalisation: the verdict recorded, the known-limitations list closed against §6, and the release note's own counts re-derived at its parent | `documentalist` | `docs/releases/v2.3.0.md` | `C5` | `team_lead`, `itso` |

**Waves:** `(C1 ∥ the operator's `PH-1` answer)` → `C2` → `C3` → `C4` → `C5` → `C6`. `C1` may start before the answer because it touches no file `C2` touches; `C3` may not, because the changelog and the note both have to grade `290df3d`.

**Sequential ownership:** `orchestration/state.py`, `orchestration/__main__.py` — `C2` only; `tests/test_orchestration_state.py` — `C2` only; `orchestration/views.py` — `C2` only, and only under (A); `agents/team_lead.md` — `C2` only, and only under (B); `CHANGELOG.md` — `C2` (one line) then `C3`; `docs/tasks/acpgen-v2.3.0.md` — `C3` then `C5` (its condition rows); `docs/releases/v2.3.0.md` — `C3` then `C6`; **`spec/` — nobody, unless `PH-1` = (A), and then `C2` alone, with the gate re-run at the new blob.**

## 4. Acceptance checks

Every check states its command and what makes it **red**. "Today" is `064e2bb` with the five files present.

| Id | Check | Red when | Today |
| --- | --- | --- | --- |
| **AC-1** | Extract the `Constructor:` line under `§16.12` and under `§20.2 V12` from the authority; require `==` against `acpgen.gui.CONSTRUCTOR_LINE`, `orchestration.monitoring_gui.CONSTRUCTOR`, and each other | any inequality, or a heading carrying no such line | **red on `monitoring_gui` and on the `==` form** (the current test is `assertIn` over the whole 3079 lines) |
| **AC-2** | Mutate `monitoring_gui.CONSTRUCTOR` to the old literal in a temp copy; a test must fail | the suite stays green | **red** (`grep -rl monitoring_gui tests/*.py` → 0) |
| **AC-3** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` on the acceptance host with `git status --porcelain` empty; the skip set equals the 11 declared ids | any failure, a dirty tree, or a skip set that differs | green **only** with the five files uncommitted; green **at the landing** once `C1` commits them |
| **AC-4** | `git diff --name-only <base>..HEAD -- spec/ \| wc -l` → 0 **and** `sha256sum`/`wc -l` equal the pin | any `spec/` path, or a blob that moved without a re-issued verdict naming it | **green** (0 paths, `8fc1bd41…`/3079) |
| **AC-5** | `N-5`: the release document's row carries `Scope:`, `Expiry:` and `Reopen trigger:` naming `--pwd`, `-P`, `/password`; the "not a residue … carries no code" sentence is gone | any token missing, or the loose sentence present | **red** (scope only; `grep -c 'not a residue'` → 1) |
| **AC-6** | `N-6`: the consequence sentence present in the note **and** on the reader's page | `grep -rn 'prove what ran' docs/` finds only the review record | **red** |
| **AC-7** | `N-7`: `grep -rn 'count e26062a\.\.HEAD' docs/` → 0; every count names its commit and reproduces | a total typed against `HEAD`, or a stated count ≠ `git rev-list --count e26062a..<sha>` | **red** (four self-referential hits; `…HEAD` → 34, both documents state 30) |
| **AC-8** | `N-11`: every path in `git diff --name-only e26062a..HEAD` is either a v7 §3 owned file or a `C3` record row, and every commit there appears in the note's table | an unnamed path or an ungraded commit | **red** (five `agents/` landings and `290df3d`'s two code paths) |
| **AC-9** | `IT-3`: exactly one state token in its row, and no bare `open` | two values, or `open` with no owned closing run | **red** (open in one place, re-accepted in another) |
| **AC-10** | `PH-1` closed by construction: either the authority declares the field **and** its §13 row exists **and** the three literals moved with it, or `grep -rn -- '--phase\|runs\.phase' orchestration/ agents/ CHANGELOG.md` → 0 | code keeps the field while the text does not declare it, or (A) lands without the register, the component and the agreement test moving together | **red** today (code yes, text no) |
| **AC-11** | Database, per disposition. **(B)** a store seeded with the pre-`290df3d` schema opens, inserts and reads a run with the orphan `phase` column inert; **(A)** a pre-column database migrates, a second open does not re-`ALTER`, a legacy row reads `'dev'`, `NULL` is refused, and the **column-name set** of a fresh and a migrated database is equal (never the order) | a raise, a `NULL` accepted, a schema fork, or a re-run | **red** (no test names the migration) |
| **AC-12** | `docs/tasks/acpgen-v2.3.0-closure.md` carries its ten declared sections, and `N-5`, `N-6`, `N-11`, `IT-3` each appear at least once | a missing section or row | **red** (the file does not exist) |
| **AC-13** | `B-3`: a `GRANTED` verdict naming the shipped blob, its line count, interpreter, platform and umask, with no `spec/` write after it | no `GRANTED` row, a blob that is not the shipped one, or a later `spec/` write | **red** (`grep -rn GRANTED docs/` → 0) |

## 5. Decisions

### 5.1 Auto-resolved under rule 6, with the rule cited

| Id | Decision | Determining rule |
| --- | --- | --- |
| **D-1** | `N-5` is **registered, never widened**: a release-document row with scope, expiry `v2.3.0` and a reopen trigger | `architect` ruling under the standing blob-pin rule and the write budget: a widening edits the closed set, its cardinality, the extraction, the decoy set and the blob, and re-voids `B-3` for a minor residue |
| **D-2** | `IT-3` takes **one** value: re-accepted for `v2.3.0` on `D-5`'s trigger, naming two subjects | most recent statement wins (rule 4): the record already re-accepts this subject; leaving both statements live is the defect |
| **D-3** | `N-8`/`N-10` are **refuted and recorded**, not fixed | measurement: the blob pin holds at four revisions |
| **D-4** | The constructor line is asserted **by heading equality on both surfaces** | `product_designer` blocking finding (rule 3); a whole-document substring cannot fail per heading |
| **D-5** | The migration debts `DB-02`…`DB-05` are **named, not fixed** in this pass | `dba_dwh_specialist` ruling: the fix is a schema-versioning project, not a closure item; the mitigation is one writer at a time |
| **D-6** | The governance landings are **record rows**, and their authorisation is the operator's approval of this plan | `architect` AN-6: only the operator can authorise an unowned landing; the approval step is that act |
| **D-7** | The Part A component stays **`1.15.0`** unless `PH-1` = (A), in which case it becomes **`1.17.0`** with the three declarations moved in one commit | the coupling rule; `v1.16` is spent on the Part C extraction |
| **D-8** | Evidence for `B-3` comes from the **worktree only**, never a clone | `tester` measurement: a clone degrades four checks to skips |

### 5.2 The one open decision — `PH-1`, and it is the operator's

No active rule prefers either disposition: the field is a **scope addition the request never contains**, and neither the architect nor the ITSO endorsed one option. Rule 6 therefore does not resolve it.

**Question.** The branch ships a run phase field — `--phase {dev,prod}` on `create` and `start`, a `runs.phase` column with an idempotent migration, and a Project Lead rule (rule 8) built on it — that the release authority does not declare. Do you want it **declared** or **withheld**?

| | **(A) Declare** | **(B) Withhold** |
| --- | --- | --- |
| Text | identifier `v1.17`; Part A component → `1.17.0`; a §13 row; `R-A-05`'s "ten rows" sentence → eleven; a normative block (the option, the column, the refusal, and where the phase is *visible*); an `S1` record; the `Status` row | none: `agents/team_lead.md` rule 8 reworded off the field |
| Code | the field gains a **reader** (today nothing reads it), one help sentence shared by both parsers (they differ today), and the phase rendered in `status`/`list` | revert the `state.py` and `__main__.py` hunks of `290df3d` and the `CHANGELOG.md:122` line |
| Tests | migration ×4 (`AC-11`), the refusal, the read path, and the three-literal agreement | the orphan-column drill |
| Blob | **moves**: new sha and line count, the pin test re-pinned, the gate re-run at the new blob, and the `itso` verdict then issued at the **new** blob | **unchanged**: `8fc1bd41…` / 3079; `B-3` target unchanged |
| Cost | ~10 authority edit sites, two code literals, 4–5 tests, a re-pin, a mandatory `spec_specialist` pass, and a re-issued verdict — for a capability the request never asked for | five hunks plus two text edits; an orphan column remains on any database already migrated, and the note must say so |
| Honest downside | a late component bump inside a release that is otherwise finished | the branch's own decision rule loses the mechanism it names |

**This plan needs no `spec/` write under (B)**, which is why the pass is priced that way; under (A) every check above that names the blob moves with it.

## 6. Blocked items, named debts, and what is not claimed

| Code | Item | Disposition here |
| --- | --- | --- |
| `B-3` | granted verdict | **open** until `C5`; a review act, not an implement act |
| `IT-3` | the at-rest permission control, two subjects | re-accepted for `v2.3.0` with `D-5`'s trigger (`D-2`) |
| `BLK-POSIX-FIXTURE` | the fixture's missing `chmod 0600` and the `achat` permission verdict | unchanged; not fixed here |
| `DB-02` | the migration's check-then-act sits outside a transaction, so two concurrent `Store()` opens can double-`ALTER` | **named debt**, mitigation: one writer at a time; reopen on the first concurrent-open use case |
| `DB-03` | a fresh and a migrated database hold different column **order** | inert while every `runs` insert names its columns and no positional access exists; asserted as a **name set** |
| `DB-04` | migrations are presence-inferred; no `PRAGMA user_version` | **named debt**: a column ahead of the code is undetectable |
| `DB-05` | `phase` is write-only, so an operator cannot tell a `prod` run from a `dev` one and a legacy default from a choice | **named debt** under (B); **in scope** under (A) |
| `DB-06` | the console registry's at-rest effect is asserted on no host (the `st_mode` check is POSIX-only) | second subject of `IT-3` |
| `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, `NT-PARTA-SUITE`/`-PRESENT`/`-GUARD`, `BLK-TTY-INTERACTIVE`/`NT-TTY-SELECT` | unchanged | untouched by this pass |

**Never claimed** in this plan or any note it produces: that the suite is green at `HEAD` (it is green only with five uncommitted files); that `N-5` is fixed or closed; that the phase field is authorised, delivered or consulted; that the migration is safe under concurrent opens; that the revert is schema-neutral; that the constructor line is covered for `monitoring_gui`; that any count is true without its command and commit; that `B-3` is satisfied; that a reservation satisfies `R-A-05`; that Part B is improved by being untouched; that WCAG conformance is demonstrated by a checklist; that a clone's figures are evidence.

## 7. How the Project Lead reconciled the consultations

- **The plan's shape came from a finding none of the records carried.** Four seats independently measured `290df3d` as production code rather than a governance landing (`AN-1`/`PH-1`), and the `architect` priced two admissible dispositions while refusing to prefer either. The pass therefore cannot be written as a documentation sweep: it carries one operator decision, and the cheaper disposition is the one that needs no `spec/` write — which is also the only one that leaves `B-3`'s target intact.
- **A premise in my own brief was wrong, and the ITSO corrected it.** I wrote that the two redaction residues closed "by a time-bound acceptance"; they closed **by code**, verified on the module's entry points. The note and the release document already say so, and this plan says so.
- **`B-3` turned out not to be the whole open set.** The `analyst` found `IT-3` open in one place and re-accepted in another, owned by no row; `D-2` gives it one value.
- **The design seat turned two "minor" rows into blocking ones.** `N-5` blocks without a release-document row, and the second About surface is asserted by nothing — both are now `C1`'s and `C3`'s work, not prose.
- **The database seat had impact for the first time in this release.** Adding a column to the console's own state database is a schema change, and it produced four debts (`DB-02`…`DB-05`) and a second subject for `IT-3`, rather than a no-impact record.
- **Disagreement recorded, not smoothed:** the `developer` recommends (B) and the `architect` declines to endorse either; the `documentalist` withholds documentation approval until the disposition is decided, because `CHANGELOG.md:122` already publishes the capability. Both are honoured: the plan carries the decision rather than the recommendation, and `C3` is sequenced after `C2`.
- **No seat was unavailable**; no finding was waived.

## 8. Role register

| Role | Contribution this phase | Material findings |
| --- | --- | --- |
| `analyst` | Requirements coverage re-derived: **19 of 24** condition rows closed, five open, and `B-3` covers only four of them. Classified the five uncommitted files. | `IT-3` open and unowned; the committed tree red; the monitoring About literal untested; nothing in the five files is scope creep |
| `architect` | The write budget (**`spec/` gets zero bytes** unless `PH-1` = A); `N-5` takes the registered row rather than the widening; two admissible dispositions for `PH-1` and nothing else; the operator owns the choice | `PH-1` breaches `R-A-05`, the coupling rule and `T1b-3`'s reach; `R-A-06` cannot host it; a reservation is inadmissible |
| `itso` | **Verdict stays withheld**; stated the conditions for a grant. Corrected the premise of the brief: `B-2` closed by code, not by acceptance. Disposed `CVE-2018-20225` as *mitigated, precondition absent*, not closed. | `290df3d` is production code landed unowned, untested and undocumented (blocking); `N-5` blocks until the **release document** carries the terms; `N-6`'s consequence is unstated; a verdict binds to a blob, not to a tree |
| `tester` | Re-measured both trees (1342 / OK / skipped=11 in the worktree; 1337 / 1 failure / skipped=15 in a clone); gave the eleven skip ids; refused clone evidence; refuted `N-8`/`N-10` | The committed tree is **red**; only one of the two About surfaces is asserted; the existing assertion cannot fail per heading; five tests arrive only with the uncommitted files |
| `developer` | Priced both dispositions; named the exact hunks of (B) and the declaration set of (A); the seven-file landing; the constructor fix is a **regression**, not a new claim | The phase field is write-only; (B) leaves an orphan column and must also revert the changelog line; (A) is under-priced as "three literals" (ten `1.15.0` sites, one of which is a historical quotation that must not move) |
| `documentalist` | The documentation half: a new ten-section closure note and in-place corrections to three published files, one writer per file; **approval withheld until the disposition is decided** | `CHANGELOG.md:122` already publishes the undeclared capability; `IT-3` carries two values; the `record` kind under-derives its own kind; the exact `N-7` wording form, which types no total of its own |
| `dba_dwh_specialist` | **Impact measured, not declared**: the column, the migration, the readers. Four debts named with reopen triggers. Part B ruled out clause by clause. | `DB-02` check-then-act outside a transaction; `DB-03` column-order fork; `DB-04` presence-inferred migration; `DB-05` write-only field; `DB-06` the registry's at-rest effect unasserted on win64 |
| `product_designer` | **Design impact is present in both dispositions**, recorded as present rather than "internal only"; the byte-identity requirement restated as heading equality on both surfaces, plus cause/effect/loss/action for the two disclosures | The shipped literal is wrong on two rendered surfaces; the byte-identity test passes on a whole-document substring; the second surface has no test; under (A) the `--phase` help text differs between `create` and `start` and the phase renders nowhere |

**One role's seat is a no-impact record with its reason:** none — all eight had impact this phase. `spec_specialist` was not consulted because no write under `spec/` occurred (§Gate); under `PH-1` = (A) that changes and the gate must re-run at the new blob.

## 9. Gaps and governance notes

- **The branch is red as committed.** Until `C1` lands, "suite green" is true only of a working tree carrying five uncommitted files; any statement about `064e2bb` alone must say so.
- **One capability is in flight without authority.** A reservation is not available under `R-A-05`, so the branch cannot simply ship it and note it; the answer is the operator's and this plan asks for it exactly once.
- **The two governance landings outside plan ownership** (`agents/` text and the undeclared code) are recorded per commit, and their authorisation is the approval of this plan. The plan does not retro-assign ownership on its own authority.
- **Counting discipline:** every numeral carries its command, host and commit; a total is derived at a named commit, never typed against `HEAD`; no `BLK-*`/`NT-*` code is joined with "passed".
- **Hygiene before every commit:** path-scoped commits only, `git status --porcelain` read before and after, nothing staged.
- **The blob is the unit of truth:** `8fc1bd41…` / 3079 today; under (A) it moves and every check that names it moves with it.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `C1`, `C2` in the disposition the operator selects, `C3`, `C4`, `C5`, `C6` as scoped above; the registration of `N-5` rather than its widening; `IT-3`'s single value; the refutation of `N-8`/`N-10`; the four migration debts as named debt; the per-commit record of the governance landings, which the approval itself authorises; read-only review continuing; previews shared as they land.
- **Not authorised:** default-branch integration, the `v2.3.0` branch or tag, any security exception, **any write under `spec/` unless `PH-1` = (A)**, `N-5`'s widening, any fix for the POSIX fixture or the `achat` permission verdict, the Part A §12 suite, the `acpgen2` direction, any revert or force-push of a published commit, any Part B artifact change, and any claim that a blocked item is satisfied.
- **Approval binds to a blob, and to one disposition.** If the spec moves, every check naming it is re-derived before `C3`; if `PH-1` is answered differently from the plan's pricing, `C2` is re-scoped and re-reviewed before it runs.
