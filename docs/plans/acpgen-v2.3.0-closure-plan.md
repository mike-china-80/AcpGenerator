# Proposed plan — `v2.3.0` closure pass (revision v11)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v11 — awaiting the operator's approval.** v10's two questions are **answered and executed** (§5.1 `D-25`, `D-26`). **One decision remains open**: the time bound of the accepted risk `SE-2` (§5.6, `OD-SE2`), which only the operator can authorise. **Nothing here is authorised or started.** |
| Request | `spec/acpgen_and_monitor.spec`, release `v2.3.0` (the spec is the request and defines its scope). Baseline pin: **`authority@8fc1bd41` = 3079 lines**, `sha256` `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, measured at `f15564a`, at `579dff4` and again at `9f42713`; `git diff --name-only f15564a..9f42713 -- spec/` → empty. Component `spec/monitoring.spec` is `8140ed22…` / 127 lines at `9f42713`. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `git rev-parse --short HEAD` → **`9f42713`** (v10's own commit; `579dff4` is its parent). `git status --porcelain` → exactly **five** modified paths (§1.3); nothing staged. |
| Predecessor | **v10** (this file, previous revision). v11 keeps v10's task frame and check ids and executes the operator's two answers: it withdraws the restrictive-default direction, adds a **stored provenance column** and a **time-bound accepted risk**, adds the **token-bound** operand of `Q2`, and corrects **thirteen** statements and **nine** acceptance checks v10 got wrong under the new answers (§0). |
| Prepared by | Primary thread, dispatching **one read-only generic child per role**, each given its role id, the worktree, the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` first. v9's and v10's recorded ten-seat input is **reused**, not re-run; this pass is the **plan-review** wave set: wave 1 `team_lead`, `spec_specialist`, `itso`, `dba_dwh_specialist`, `architect`; wave 2, focused by wave 1, `developer`, `tester`, `product_designer`, `analyst`, `documentalist`. **Ten seats consulted; none unavailable; none a no-impact record** (§8). |
| Gate | `spec_specialist` is consulted and its arithmetic is re-derived here (§1.5). The write is `C2a`; the verdict is issued **at the new blob** (`C2d`), and the ITSO verdict is re-issued there (`C5`), now also carrying `SE-2`. |
| Decisions | **`PH-1` = (A)** recorded in v9; **`Q1` = rule 1 governs** → the shipped `dev` default is declared as-is, with a provenance column and a time-bound ITSO risk acceptance (`D-25`); **`Q2` = operand** → `--phase` on `sandbox run` and a `phase` property on `orchestration_sandbox_run`, with the phase **bound into the one-time token** (`D-26`). **Open: `OD-SE2`**, the acceptance's time bound. |
| Counting rule | Every numeral carries its command, host and commit, or is marked *claimed by <role>*. A derived total is never typed against `HEAD`; a self-referential count is emitted only as `N at <rev>`. §4 `AC-7`, `AC-15`. |

## 0. Revision history

- **v11 (this document)** — the plan-review pass under the operator's two answers. Thirteen corrections:
  1. **The restrictive default is withdrawn.** v10 §5.3's (i) is no longer a live reading: `dev` is declared as-is (`D-25`), and the five permissive literals **collapse to one**: `DEFAULT_PHASE = "dev"` in `state.py`, with the four argparse defaults removed so the bypass **act** is observable (`AC-21`, `AC-22`).
  2. **Provenance is stored and act-derived**, never value-derived: `runs.phase_source`, closed set `explicit` / `default` / `unrecorded`, written at creation only (`R-A-13`, `AC-22`). A value compared against the default would label every explicit `--phase dev` — every chosen bypass — as defaulted (`itso` PV-1).
  3. **The legacy literal is `unrecorded`**, not `default` and not `unknown`: population C has existed since `290df3d` and its rows *did* record choices, and `unknown` is the renderer's fallback word for an out-of-set value, which a stored literal must not collide with (`AC-23`).
  4. **`DB-09` is withdrawn, not carried.** With both DDL defaults `'dev'`, populations A, B and C agree; v10's `AC-11`(b) asserted a fork that measurement refutes (`PRAGMA table_info` differing keys: `{}`, `dba`).
  5. **`D-11`'s CHECK ground is corrected and a CHECK returns** — self-referential on `phase_source` only. A CHECK that *references* `phase` is refused at `ALTER` time when any row violates it, which would make `Store.__init__` fatal at open (`dba` B2).
  6. **The two migration `ALTER`s run in one `BEGIN IMMEDIATE`**, and a half-migrated file refuses rather than guessing (`AC-25`).
  7. **`Q2` is built as the token-bound operand.** `sandbox run --phase` and the MCP `phase` property exist, and the phase is bound at issue time: `issue-token --sandbox NAME sandbox_run --phase` is a **sixth** `--phase` carrier, stored in `tokens.step`, compared at consume time, and the tool's `phase` is **required** and must match (`AC-26`). v10 priced the operand without the token and was not buildable as written (`architect` AR-4, `itso` OP-3, `developer` DE-6/DE-7).
  8. **`PHASE_HELP` is one constant over six actions with a pinned formatter.** `grep -n formatter_class orchestration/*.py` → 0 today, so `create codex --help` is **198 columns at `COLUMNS=200`**; Part B §5.2 item 7 is red before the phase lands (`AC-30`, `designer` F3).
  9. **`--phase` loses `choices` and its default.** argparse echoes the offending value — measured **91 columns** for `--phase staging` and **284** for a 200-byte value — and Part B §5.2 item 3 forbids rewriting its pair, so the closed-set refusal is the application's, one mapped line, exit 2 (`AC-17`).
  10. **The provenance marker is pinned on `status` line 1 only**; `list` prints the value alone. The designer's ruling is that the marker earns its ink where the operator reads one run, not on the majority list population; the both-surfaces variant (70 columns) is priced and not chosen (§5.4).
  11. **Three requirement ids, and the budget is 14/14/14.** `R-A-12` (field + render), `R-A-13` (declared default + provenance + six carriers), `R-A-14` (the accepted risk). Register rows 10 → 11 (one `v1.17` row; `v1.16` stays absent). `tests/test_spec_truthup.py:456` reads `range(1, 12)` today → `range(1, 15)`; `AMENDED_BLOCKS` has **9** entries (`:81-92`) and gains one with count **3**. v10 wrote `range(1,14)` and "2" and was wrong on both.
  12. **`tests/test_orchestration_sandbox.py` passes from `C1` to `C2b`** after `C1` lands: `C1` owns it today (containment refusals) and its `_token()` / `fake_run` (`:690-703`) redden the moment the operand lands (`developer` DE-8).
  13. **The `PD-3` citation is withdrawn.** No `PD-3` exists in this plan's decision namespace (`grep -rn 'PD-3' docs/plans/acpgen-v2.3.0-closure-plan.md` → 1, the citation itself); the only `PD-3` in the repository is `docs/plans/acpgen-rebuild-plan.md:204`, a test harness in another plan. The provenance column rests on the operator's answer and on `R-A-13`, not on a precedent that does not exist (`itso` B5).
- **v10** — the plan-review pass that re-measured v9, corrected eleven of its statements and nine of its checks, and posed `Q1`/`Q2`. Retained as history.
- **v9** — the plan with `PH-1` = (A); retained for its measurements and its priced alternative.
- **v8** — the plan as `PH-1` asked the question; its two priced dispositions are retained.
- **v7** (`docs/plans/acpgen-and-monitor-plan.md`) — the landed pass, retained unedited as the record.
- **v6 and earlier** — superseded; their line numbers and hashes are not citable.

## 1. Baseline, measured at `9f42713`

### 1.1 The tree

| Run | Source | Result |
| --- | --- | --- |
| acceptance (working tree, 2026-12-06, primary thread) | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | **Ran 1342 tests, OK (skipped=11)**, 49.9 s, exit 0, win64 CPython 3.14.7 / sqlite 3.50.4 |
| committed tree `f15564a` | same command with the five §1.3 files reverted | **red on one test** (`tests/test_acpgen_gui.py::PageStructureTests::test_the_constructor_line_is_byte_identical_to_the_authority`) |
| **off the acceptance host** (`/home/mike/venvs/AcpGenrator/bin/python3`, Linux) | same command | `Ran 510 tests … FAILED (failures=7, errors=45)`, `ModuleNotFoundError: No module named 'achat'` collection shims — **an interpreter/OS mismatch, never a verdict** (`D-22`) |

The five uncommitted files are the fix (`C1`), not cosmetics: they repair that one red and add five tests. "Suite green" is true of the **working tree only** until `C1` lands, and no statement in this plan or any note it produces may say otherwise.

**Skip composition, by id** (11, from `unittest.TestLoader().discover(...)`): 6 × PTY (`test_achat_confirm` ×5, `test_achat_token_surface` ×1) and 5 × WIN32 (`test_achat_state.PermissionTests` ×4, `test_achat_exitcodes.UnreadableStoreTests` ×1). The decorator count matches `grep -rn 'skipIf(PTY_SKIP' tests/ | wc -l` → 6 and `grep -rn 'skipIf(WIN32' tests/ | wc -l` → 5. v11 **adds** tests, so no total may be predicted; `AC-3` requires the landing's own `Ran N` and the same 11 ids.

### 1.2 What the review left open

| Row | State at `9f42713` | Evidence |
| --- | --- | --- |
| `B-1` advisory record | **closed** at `dea977e` | `docs/dependency-advisories.md` carries NVD/CVE and EPSS rows with feed and UTC stamp |
| `B-2` redaction residues | **closed by code, not by acceptance** | both residues closed in `orchestration/transcripts.py` |
| `B-3` granted verdict | **open**, blocked behind `C5` | `git grep -n 'GRANTED' 9f42713 -- docs/tasks docs/releases \| grep -v WITHHELD` → 0 |
| `C9`, `C12`/`IT-10`, `IT-11` | **open** with `B-3` | note `## Condition closure` rows |
| `IT-3` | **open**, one state token, trigger named | `docs/tasks/acpgen-v2.3.0.md:944` |
| `N-1`…`N-4`, `N-9` | **closed** | `N-4` and `N-9` land in the five uncommitted files |
| `N-5`, `N-6`, `N-7`, `N-11` | **open** | `AC-5`…`AC-8` |
| `N-8`, `N-10` | **refuted, not fixed** | blob `8fc1bd41…` / 3079 verified at four revisions |

### 1.3 The five uncommitted files, classified

| File | What it changes | Source |
| --- | --- | --- |
| `acpgen/gui.py:55` | `CONSTRUCTOR_LINE` → the FPS line (labelled) | **request** (Part B §20.2 V12, byte-identical) |
| `orchestration/monitoring_gui.py:18` | `CONSTRUCTOR` → the FPS line (bare; `about_text` composes the label at `:30`) | **request** (Part A §16.12) |
| `tests/test_orchestration_redaction.py` | mutant-copy control | **review** `N-4` |
| `tests/test_orchestration_sandbox.py` | containment refusals | **review** `N-9` |
| `agents/product_designer.md` | principle 9: every screen size | **operator-authorised governance** |

### 1.4 `PH-1`, `Q1` and `Q2` — answered

**`PH-1` = (A) declare**, answered in v9 and not re-posed: new identifier `v1.17`, Part A component `1.17.0`, a §13 row, a normative block, a reader, migration tests, and the blob moves so the gate re-runs.

**`Q1` — the operator's words:** *"Rule 1 governs: declare the shipped 'dev' default as-is, add the provenance column and a time-bound ITSO risk acceptance"*. Recorded `auto (operator, Q1)`; §5.3 states the mechanism.

**`Q2` — the operator's words:** *"Add the operand (--phase on sandbox run, phase property on the MCP tool), so a sandbox bypass stays an explicit choice"*. Recorded `auto (operator, Q2)`; §5.5 states the mechanism, including the token binding the architect requires.

Measured state of the capability the declaration describes:

| Measurement | Result at `9f42713` |
| --- | --- |
| `grep -c -- '--phase' spec/acpgen_and_monitor.spec` | **0** — the authority declares no run phase |
| `grep -rc -- '--phase' tests/` | **0** — no test names the flag |
| `--phase` argparse actions | **4** — three `create` kinds (`__main__.py:38-41`) and `start` (`:72`); `Q2` adds `sandbox run` and `issue-token` |
| `grep -rn '\.create(' orchestration/*.py` | **5** call sites: `__main__.py:477,501,503` (all pass `phase=`), `sandbox.py:213` (passes none), `mcp.py:219-221` (passes none) |
| permissive literals | **5**: `__main__.py:40`, `__main__.py:72`, `state.py:64`, `state.py:113`, `state.py:124` |
| `grep -rn 'default="dev"' orchestration/*.py` | **2** (`__main__.py:40`, `:72`) |
| readers of the column | **none**: `views.runs_text` (`views.py:45-48`) and `views.status_lines` (`:74`) print no phase; the value reaches the GUI **snapshot** through `monitor.py:329` over `state.py:148` |
| `grep -rn 'reservation' orchestration/*.py` | **0** — rule 8's reservation record has no mechanism |

It breaches `R-A-05`, the Part A coupling rule and the `T1b-3` agreement test's reach. A reservation is not admissible — `R-A-05` has no waiver clause. Hence (A), and now `Q1`'s declared default carried by `SE-2`.

### 1.5 The declaration's own budget, measured (both sides of the write)

| Measurement | Command | At `9f42713` | After `C2a` |
| --- | --- | --- | --- |
| register rows | `grep -c '^| v1\.' spec/…` | **10** | **11** — one `v1.17` row; `v1.16` **must stay absent** (`grep -c '^| v1\.16'` → 0) |
| requirement ids | `grep -cE '^\*\*R-A-[0-9][0-9] \(' spec/…` | **11** | **14** (`R-A-12`, `R-A-13`, `R-A-14`) |
| RFC-2119 keywords | `grep -oE 'MUST NOT\|SHALL NOT\|SHOULD NOT\|MUST\|SHALL\|SHOULD\|MAY' spec/… \| wc -l` | **11** | **14** — exactly one keyword per requirement, because `tests/test_spec_truthup.py` equates them (§1.7) |
| check markers | `grep -o '\*Check:\*' spec/… \| wc -l` (**occurrences**) | **11** | **14** |
| `1.15.0` occurrences | `grep -n '1\.15\.0' spec/…` | **10** lines: 58, 63, 69, 988, 1683, 2746, 2779, 2786, 2883, 3033 | **2** — the new withdrawal clause and `S1-22`'s dated record at `:3033`, which `R-A-10` protects (`D-21`) |
| blob-sweep hits | `git grep -o '3079' 9f42713 -- '*.md' \| wc -l` | **23** in **6** files excluding `docs/plans/` (**31 in 7** including them) | live claims re-derived at the landing commit; dated records untouched (`AC-15`) |
| `S1` range | `grep -oE 'S1-[0-9][0-9]' spec/… \| sort -u` | `S1-01`…`S1-22`, asserted by **no module** (`grep -rn 'strictly increasing' tests/*.py` → 0) | `S1-01`…`S1-23`, **asserted** (`AC-19`) |

**Migration facts**, replayed read-only on win64 CPython 3.14.7 / sqlite 3.50.4, now over **four** populations:

| Probe | Fresh (A) | Legacy, neither column (B) | Legacy, `phase` only (C) | After this landing |
| --- | --- | --- | --- | --- |
| column order | `… paused, phase, phase_source, request_hash` | `… paused, request_hash, phase, phase_source` | `… paused, request_hash, phase`, `phase_source` appended | unchanged by a second open |
| `phase` | `TEXT`, `notnull=1`, `'dev'` | same after `ADD COLUMN` | `'dev'`, untouched | `'dev'` everywhere |
| `phase_source` | `TEXT`, `notnull=1`, `'unrecorded'`, CHECK | same after `ADD COLUMN` | `'unrecorded'` after `ADD COLUMN` | same |
| second open, traced | zero `ALTER TABLE runs` | zero | zero | zero |
| legacy row reads | — | `('dev','unrecorded')` | keeps `phase`, reads `'unrecorded'` | — |
| `phase_source='bogus'` written directly | **refused by the CHECK** | refused | refused | — |
| `phase='staging'` written directly | **accepted at rest** — no CHECK on `phase` | accepted | accepted | unchanged (`DB-08`) |
| `ADD COLUMN … CHECK` (self-referential) | **accepted**, enforced on every later write in all populations | — | — | — |
| `ADD COLUMN … CHECK (phase IN …)` | **refused at `ALTER` time** when a row violates it — fatal at open | — | — | the reason the CHECK is self-referential |

**The measurement that changes the design decision:** `CREATE TABLE … DEFAULT 'dev'` and `ADD COLUMN … DEFAULT 'dev'` produce identical `PRAGMA table_info` mappings apart from column order, so "a fresh and a legacy database disagree on the default" is **false** — `DB-09`'s fork is withdrawn, not re-priced (`dba`).

### 1.6 Condition state

19 of the review's 24 condition rows are closed with evidence. Open: **`C9`, `C12`/`IT-10`, `IT-11`** (all four by `B-3`) and **`IT-3`**, which carries one state token and names its own closing run (`D-2`).

### 1.7 What the declaration test can and cannot assert

`tests/test_spec_truthup.py` keeps this write honest and constrains it three ways: `requirement_ids` (`:207-224`) requires, per amended block, `keywords == checks == declared`, so **each new requirement carries exactly one uppercase keyword and one `*Check:*`**; `:456` asserts the document's ids equal `range(1, 12)` today, so the write moves it to `range(1, 15)`; and `:458` equates the doc-wide keyword count with the item count, so an `SE-2` paragraph may carry **no** uppercase keyword (the shape `SE-1` already has at `spec:2590-2596`).

## 2. Scope

**In scope** — each item is the operator's answer, an open review row, a measured defect, the work `B-3` needs, or a correction this review measured:

1. **Land the residue** (§1.3) as one commit — `C1` — with the constructor line asserted **by heading equality on both surfaces against the composed line** (`AC-1`, `AC-2`).
2. **Write the declaration** — `C2a`: `R-A-12`, `R-A-13` and `R-A-14` at Part A `### 11.2 Run entry phase (v1.17 — normative)`; the §13 row; the count sentences; the derivation note; the `Status` row; `S1-23`; the withdrawal of `1.15.0`; the `S1`-range assertion `R-A-10`'s check already claims; the three declarations moved together.
3. **Read the field** — `C2b`: one literal, one provenance column, one renderer map, three refusals, six carriers, the migration, and the tests.
4. **Re-pin** — `C2c`: `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, the ninth locator, measured at `C2a`'s commit.
5. **The two rule-11 gate nodes** — `C2d`, `C5a`.
6. **`N-5`** — register the flag-spelling scope in the **release document** with scope, expiry and reopen trigger; no code change and no widening (`D-1`).
7. **`N-6`** — the consequence sentence: the positional rule is wider than the norm's exemplars.
8. **`N-7`** — replace the typed self-referential total with a parent-derived command form, in both documents.
9. **`N-8`/`N-10`** — record the refutation with the four-revision equality measurement.
10. **`N-11`** — a per-commit record table for every landing no plan row owns, graded by kind, with the operator's authorisation sought at approval (`D-6`).
11. **`IT-3`** — one value: re-accepted for `v2.3.0` (`D-2`).
12. **The Project Lead's profile** — `C7`: rule 8's **reservation** sentence gains the accepted risk and the act-level precondition; its "default `dev`" clause needs no correction, because it is now the declared norm (`D-31`).
13. **The accepted risk `SE-2`** — `R-A-14` states it; the release document and the closure note carry it verbatim with **one** expiry, owner and reopen trigger, kept equal by `AC-27`.
14. **Documentation, then verification, then the verdict** — a new closure note, in-place corrections, a re-measured suite, and a **granted** `itso` verdict at the shipped blob, whose §1 consultation is re-affirmed at that commit (`C5`).

**Out of scope, as decisions rather than omissions:**

- **Any `spec/` write outside `C2a`'s enumerated set** (§3). One landing, one blob, one gate verdict.
- **A phase column in the GUI Runs tab** — §16.11 pins `id, kind, created, paused` (`spec:1660`, `monitoring_gui.py:167`). The GUI **status pane** changes by inheritance through `views.status_lines` (`monitor.py:335` → `monitoring_gui.py:172`).
- **A reservation table, verb or MCP tool beyond `Q2`'s operand** — `R-A-13`/`R-A-14` state the precondition and the acceptance; the machine-readable reservation is registered as an unmet obligation with an owner and a reopen trigger (`D-10`).
- **A `CHECK` on `runs.phase`** — a self-referential CHECK is added on `phase_source` only; `phase` stays boundary-enforced and renderer-mapped, and `DB-08` stays open (`D-11`, corrected).
- **A `tokens.phase` column** — the bound phase uses `tokens.step`, which is `NULL` for every sandbox token today; the column is priced and deferred (`DB-13`).
- **`N-5`'s widening, the POSIX fixture, the `achat` permission verdict, the Part A §12 suite, the `acpgen2` direction, `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, and any revert, rebase or force-push of a published commit.**
- **Any Part B data-vault artifact**: the diff touches no golden, no DDL, no load SQL and no DV rule; Part B moves only where it quotes the Part A component cell (§20.1 V2/V5/V6).

## 3. Task order and ownership

One writer per file per commit. `CHANGELOG.md` is written **twice** — one line in `C2b`, the narrative in `C3` — and `docs/releases/v2.3.0.md` **not before `C5`**'s verdict. `tests/test_orchestration_sandbox.py` is **sequential**: `C1` first, `C2b` after (`D-28`).

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **C1** | Land the residue and close the two assertion gaps: the five §1.3 files; a new `tests/test_orchestration_monitoring_gui.py` carrying the **four** constructor assertions of `D-14` and the Tk-free `about_text` check | `developer` | `acpgen/gui.py`, `orchestration/monitoring_gui.py`, `tests/test_acpgen_gui.py`, `tests/test_orchestration_monitoring_gui.py` (new), `tests/test_orchestration_redaction.py`, `tests/test_orchestration_sandbox.py`, `agents/product_designer.md` | — | `product_designer`, `tester`, `itso` |
| **C2a** | **The spec write, and only that writer.** `R-A-12` + `R-A-13` + `R-A-14` and the `SE-2` paragraph at `### 11.2 …`; the §13 `v1.17` row whose status text reads `normative (declared default dev; bounded by SE-2; reader lands in C2b)`; `R-A-05` ten→eleven; `R-A-10` `S1-22`→`S1-23`; the derivation note (`S1-21`→`S1-20`, value `1.17.0`); the Part A `Component version` cell and its note; §12/§16.12 restatements that leave the commit-pinned `101` numeral alone; Part B §20.1 V2/V5/V6; the `Status` row **preserving the literals `v1.14` and `v1.15`**; `S1-23`; the withdrawal of `1.15.0`; `tests/test_spec_truthup.py` (`range(1, 15)`, the test's name, `AMENDED_BLOCKS += ("### 11.2 Run entry phase (v1.17 — normative)", 3)`, the new `S1`-range assertion); `orchestration/__init__.py` `__version__ = "1.17.0"`; and its own before/after pin row in `docs/tasks/spec-blob-pin.md` | **`spec_specialist`** alone for `spec/` and `tests/test_spec_truthup.py`; `developer` for `__init__.py` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py`, `orchestration/__init__.py`, `docs/tasks/spec-blob-pin.md` (one movement row) | `C1` | `architect`, `itso`, `tester`, `dba_dwh_specialist` |
| **C2d** | **The rule-11 gate at the new blob**: record `git rev-parse HEAD`, `sha256sum` and `wc -l` over `git show <rev>:spec/acpgen_and_monitor.spec` **and** `…:spec/monitoring.spec`, "differs: **yes**", and the verdict (complete, unambiguous, consistent, `v1.16` absent from §13, the count sentences agreeing with their own `grep`, the derivation `1.15.0` → `1.17.0`, `SE-2` present with its five fields) | `spec_specialist` | the verdict record in the run state and `docs/tasks/spec-blob-pin.md` | `C2a` | `team_lead`, `itso` |
| **C2c** | The re-pin: `PINNED_COMMIT` naming `C2a`'s commit, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, and the **ninth** locator of `DECLARED_HEADINGS` (8 today) for `§11.2`, appended at index 8 — an insertion in Part-A order would move locator 4 and falsify three dated rows | `developer` | `tests/test_spec_blob_pin.py` | `C2a`, `C2d` | `tester`, `itso` |
| **C2b** | The literal, the provenance column, the renderer, the help and the three refusals, per §3.2 and the strings of §5.4; the six carriers; the token-bound phase; the migration; `tests/test_orchestration_phase.py` (new) and the sandbox test's operand update | `developer` | `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `orchestration/sandbox.py`, `orchestration/mcp.py`, `tests/test_orchestration_phase.py` (new), `tests/test_orchestration_sandbox.py`, `CHANGELOG.md` (one line) | `C1`, `C2a`, `C2c` | `architect`, `itso`, `dba_dwh_specialist`, `tester`, `product_designer` |
| **C3** | Documentation closure: the new `docs/tasks/acpgen-v2.3.0-closure.md` (the **eleven** sections of `AC-12`) and the in-place corrections of `AC-29` — `N-5` release row, `N-6` sentence in the note **and on `docs/monitoring.md`**, `N-7`'s parent-derived form, `N-8`/`N-10` refutation, `N-11` record table and its authorisation sentence, `IT-3` to one value, the `SE-2` row, `AC-4`/`AC-13` re-priced, the ordinal claims already wrong (§8 `AC-15`), `docs/monitoring.md`'s command rows, `docs/orchestration.md`'s **new** phase section, `CHANGELOG.md:122`'s rewritten entry, and a **banner-only** correction notice in `docs/tasks/transcript-reader-redaction.md` | `documentalist` | `docs/tasks/acpgen-v2.3.0-closure.md` (new), `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/spec-blob-pin.md`, `docs/tasks/transcript-reader-redaction.md` (banner only), `docs/releases/v2.3.0.md`, `docs/monitoring.md`, `docs/orchestration.md`, `docs/README.md`, `CHANGELOG.md` | `C1`, `C2a`, `C2b`, `C2c` | `team_lead`, `itso`, `product_designer`, `analyst` |
| **C4** | Verification at the landing: the suite re-measured on the acceptance host with a clean tree, the skip set asserted by id, every §4 check executed, and the evidence written with command, host, commit and blob | `tester` | evidence only; it may change no rendered string and no module under `acpgen/` or `orchestration/` | `C1`–`C3` | `team_lead` |
| **C5** | **`B-3`: the granted verdict at the new blob** — `itso` re-reads the security clause set **and** re-affirms the §1 consultation at that commit, cites `SE-2` with its bound, then issues `GRANTED` with blob, line count, HEAD, interpreter, platform and umask, or withholds it with named conditions | `itso` | the verdict record inside `docs/tasks/acpgen-v2.3.0.md` (its condition rows only) | `C4`, and **no `spec/` write after it** | `team_lead` |
| **C5a** | The rule-11 gate node after the pin movement: confirm the shipped blob is the pinned blob and no `spec/` write followed `C2a` | `spec_specialist` | the verdict record | `C2d`, `C2c` | `team_lead`, `itso` |
| **C6** | Release-document finalisation: the verdict recorded, `SE-2` carried verbatim, the known-limitations list closed against §6, the note's counts re-derived at its parent | `documentalist` | `docs/releases/v2.3.0.md` | `C5`, `C5a` | `team_lead`, `itso` |
| **C7** | The Project Lead's profile: rule 8's **reservation** sentence amended — no machine-readable reservation exists in `v2.3.0`, so a bypass must not be taken without a recorded reservation and is covered by `SE-2`; the "default `dev`" clause stands as written because it is now the declared norm | `team_lead` | `agents/team_lead.md` | `C2a` | `itso`, `spec_specialist` |

**Waves:** `C1` ∥ `C2a` → `C2d` → `C2c` → `C2b` → (`C3`, `C7` as soon as `C2b` lands) → `C4` → `C5` ∥ `C5a` → `C6`. `C1` and `C2a` are disjoint in files and may overlap; `C2b` must not start before `C2a` lands, because the code reads the new norm; **`C2c` lands before `C2b`**, because the pin test is red from `C2a` until `C2c` and a red pin across a code landing makes `C2b`'s `AC-3` unmeasurable (`D-18`). `C2b` and `C2c` may be **built** in parallel — disjoint files, no shared constant.

**The three commits are forced, not stylistic.** A commit cannot state its own SHA (`S1-20`'s wording), so the pin constants cannot live in `C2a`; and the pin module is **expected red between `C2a` and `C2c`** — that window is declared here so no reviewer reads it as a defect.

**Sequential ownership:** `spec/` and `tests/test_spec_truthup.py` — `C2a` only, `spec_specialist` only; `orchestration/state.py`, `__main__.py`, `views.py`, `sandbox.py`, `mcp.py` — `C2b` only; `tests/test_orchestration_sandbox.py` — `C1` then `C2b`, never concurrently; `tests/test_spec_blob_pin.py` — `C2c` only; `tests/test_orchestration_component_version.py` — **nobody** (`D-12`); `agents/team_lead.md` — `C7` only; `agents/product_designer.md` — `C1` only; `CHANGELOG.md` — `C2b` (one line) then `C3`; `docs/tasks/spec-blob-pin.md` — `C2a` (movement row), `C2d` (verdict), `C3` (sweep).

### 3.1 The six creation sites, before and after (`C2b`)

| # | Creation path | Flag today | Value today | After | Provenance | Asserted by |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `__main__.py:477` — `start <spec-file>` | `--phase`, `default="dev"` | `dev` | `phase=None` → `DEFAULT_PHASE` | `default` / `explicit` | `AC-21`, `AC-22` |
| 2 | `__main__.py:501` — `create vibe\|codex` | `--phase`, `default="dev"` | `dev` | same | same | `AC-21`, `AC-22` |
| 3 | `__main__.py:503` — `create acp` | `--phase`, `default="dev"` | `dev` | same | same | `AC-21`, `AC-22` |
| 4 | `sandbox.py:213` — `sandbox run` | **none** (`sb_run`, `__main__.py:139-146`) | `dev` by `create()`'s default | new `--phase`, forwarded as `phase=None` | same | `AC-22`, `AC-26` |
| 5 | `mcp.py:219-221` — `orchestration_sandbox_run` | **none** | `dev` by the same default | new **required** `phase`, enum, must equal the token's | same | `AC-26` |
| 6 | `__main__.py:119-128` — `issue-token --sandbox NAME <op>` | **none** | — | new `--phase`, **required** for `sandbox_run`, forbidden otherwise, stored in `tokens.step` | binds the act | `AC-26` |

`state.py:124`'s `phase="dev"` is the fifth literal and the mechanism behind sites 1, 4 and 5: it becomes `None`, and `create()` resolves it to `DEFAULT_PHASE` while recording `phase_source = 'default'`.

### 3.2 The code shape (`C2b`), and the lines it touches

`state.py` keeps **one** literal per closed set — `DEFAULT_PHASE = "dev"`, `PHASES = ("dev", "prod")`, `PHASE_SOURCES = ("explicit", "default", "unrecorded")` — and **no** `resolve_phase()` function: a resolver would be a third copy of the domain beside the DDL literals and `create()`'s validation, and it computes nothing `create()` does not (`architect` AR-1). `create(self, kind, request, steps, phase=None)` derives `(value, source) = (DEFAULT_PHASE, "default") if phase is None else (phase, "explicit")`, validates membership with the existing `WorkflowError` (`:126`), and the INSERT (`:131`) names `phase_source`. `phase_label(value)` in `state.py` maps a stored value to `dev` / `prod` / `unknown` / `-`, so no surface echoes a stored value.

The migration (`:106-113`) opens **one** `BEGIN IMMEDIATE`, adds `phase` then `phase_source` with the `unrecorded` literal and the self-referential CHECK, and afterwards refuses a half-migrated file (closing the connection first, so Windows temp cleanup works).

The renderer appends the token to every `views.runs_text` row and to line 1 of `views.status_lines`; the marker is added on `status` line 1 only (§5.4). `__main__.py` loses the four argparse `choices`/`default` pairs, gains `sandbox run --phase` and `issue-token --phase`, one `PHASE_HELP` constant and a pinned `_HelpFormatter` mirroring `acpgen/cli.py:26,33-44`. `sandbox_run(..., phase=None)` forwards. `mcp.py` declares `phase` with `"enum": ["dev", "prod"]` in `required` (the validator at `:131` already enforces both), refuses an argument the sandbox mutating schema does not declare, and refuses a phase that differs from the token's.

Estimated change: **≈ +62 / −19 lines across five production files** (`state` 23/4, `__main__` 21/7, `views` 9/3, `sandbox` 3/2, `mcp` 6/3), plus ≈300 lines of new tests. The estimate is the developer's and is labelled as an estimate; v10's "45/57 across four" is stale.

## 4. Acceptance checks

Every check states its command and what makes it **red**. "Today" is `9f42713` with the five §1.3 files present, unless the cell names another commit.

| Id | Check | Red when | Today |
| --- | --- | --- | --- |
| **AC-1** | Extract the backticked `Constructor: …` span **block-scoped** under `§16.12` and under `§20.2 V12` (exactly **1** backticked match per block), then require `extracted_16.12 == extracted_20.2 == acpgen.gui.CONSTRUCTOR_LINE == "Constructor: " + orchestration.monitoring_gui.CONSTRUCTOR` and `monitoring_gui.about_text(v).splitlines()[-1] == acpgen.gui.CONSTRUCTOR_LINE` | any inequality, a second or absent match per block, or `about_text`'s last line differing | **red** on the composed line (committed literals `"Constructor: MC config"` / `"MC config"`) |
| **AC-2** | Mutate `monitoring_gui.CONSTRUCTOR` to the old literal in a temp copy (`copytree` + synthetic package `__path__`, the pattern of `tests/test_orchestration_redaction.py:912-980`); a test must fail | the suite stays green | **red** (`grep -rl monitoring_gui tests/*.py` → 0) |
| **AC-3** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` on the acceptance host **with a clean tree**, plus the loader snippet printing `testsRun`, `len(skipped)` and each `case.id()`; the skip set equals the 11 declared ids; no total is predicted for the landing | any failure, a dirty tree, a different skip set, or an off-host run presented as evidence | **green in the working tree** (1342 / 11 / 49.9 s); **red at `f15564a`** |
| **AC-4** | `git diff --name-only f15564a..<landing> -- spec/` equals exactly `{spec/acpgen_and_monitor.spec}`, and `C2c`'s constants name `C2a`'s commit and its blob | zero paths, a second `spec/` path, or constants naming another commit | **red** — with base `e26062a` the command returns **3** paths, so the base is `f15564a` |
| **AC-5** | `N-5`: `git grep -c 'residue' <rev> -- docs/releases/v2.3.0.md` → 0 in the two scope paragraphs, with the flag-spelling row carrying `Scope:`, `Expiry:` and `Reopen trigger:` naming `--pwd`, `-P`, `/password` | any token missing, or a residue sentence left in either paragraph | **red** (`:173` and `:409` each carry one) |
| **AC-6** | `N-6`: `git grep -n 'prove what ran' <rev> -- docs/monitoring.md docs/tasks/acpgen-v2.3.0.md` → 2, the consequence sentence a **new** insertion in each | absent from either file, or only in the dated review record | **red** (0 in both named files) |
| **AC-7** | `N-7`: `git grep -o 'count e26062a\.\.HEAD' <rev> -- '*.md' ':!docs/plans/*' ':!docs/tasks/acpgen-v2.3.0-review.md' \| wc -l` → 0, and every surviving count emitted as `git rev-list --count e26062a..<rev>` at a named rev | a total typed against `HEAD`, or a stated count ≠ that command at its rev | **red** — **8** hits in 3 files, and the count is **36** at `579dff4` |
| **AC-8** | `N-11`: every path in `git diff --name-only e26062a..<rev>` (172 at `579dff4`) is either a v7 §3 owned file or a row of the closure note's per-commit table, graded by kind, with `C2a`/`C2b`/`C2c` graded as one landing | an unnamed path or an ungraded commit | **red** (the table does not exist) |
| **AC-9** | `IT-3`: the row at `docs/tasks/acpgen-v2.3.0.md:944` carries exactly one state token, `re-accepted for v2.3.0`, names its trigger, and does not collide with the legend word at `:920` | two values, a bare `open`, or no trigger | **red** (the row still reads `**open**`) |
| **AC-10** | `PH-1` closed by construction: `grep -c '^| v1\.' spec/…` → 11 **and** `grep -c '^| v1\.16' spec/…` → 0 **and** `grep -cE '^\*\*R-A-[0-9][0-9] \('` → 14 **and** keywords → 14 **and** `*Check:*` occurrences → 14 **and** `grep -n '1\.15\.0' spec/…` → **2 lines only** **and** the Part A cell, the §16.12 literal and `orchestration/__init__.py` all read `1.17.0` | a missing register row, a `v1.16` row, a third `1.15.0` line, a count that disagrees with its own `grep`, or three declarations that disagree | **red** (10 / 0 / 11 / 11 / 11 / 10 lines, all three at `1.15.0`) |
| **AC-11** | The migration contract on the **four** populations of §1.5: (a) `set_trace_callback` installed **before** `Store()` records the `ALTER TABLE runs ADD COLUMN` **sequence** per path — `[]` for A, `["phase","phase_source"]` for B, `["phase_source"]` for C, `[]` on any second open; (b) the name-keyed `PRAGMA table_info(runs)` map is equal for A and B **including** `dflt_value` (`'dev'` / `'unrecorded'`) and differs only in column **order**; (c) a legacy row reads `phase_source='unrecorded'` and `views.status_lines` line 1 renders it; (d) a forced interleaving surfaces as one `Error: ` line and exit 1, leaving exactly one `phase` and one `phase_source` in `PRAGMA table_info` and in `sqlite_master.sql`; (e) `inspect.signature(Store.create).parameters["phase"].default is None` | a swallowed error, an order-sensitive comparison, a `NULL` insert standing in for (b), a schema fork, a traceback, a re-`ALTER` on a second open, or a `dflt_value` asymmetry asserted "on purpose" | **red** (no test names the migration; `grep -c phase tests/test_orchestration_state.py` → 0) |
| **AC-12** | `docs/tasks/acpgen-v2.3.0-closure.md` carries its **eleven** declared sections — 1 operator-visible outcome; 2 task set and per-landing record (`N-11`); 3 the `v1.17` declaration; 4 the reader, the provenance column and the render grammar; 5 the six carriers and the three refusals; 6 `N-5` registration; 7 `N-6` consequence; 8 the blob pin before/after; 9 verification evidence; 10 condition closure (`IT-3`, `C9`, `C12`/`IT-10`, `IT-11`, `B-3`); 11 the `SE-2` acceptance row — and `N-5`, `N-6`, `N-11`, `IT-3`, `R-A-14`/`SE-2` each appear at least once | a missing section or row | **red** (the file does not exist) |
| **AC-13** | `B-3`: `git grep -n 'GRANTED' <rev> -- docs/tasks docs/releases \| grep -v WITHHELD` → exactly **1** row, naming the shipped blob, its line count, HEAD, interpreter, platform and umask, the §1 consultation re-affirmed at that commit, and `SE-2` with its bound, with no `spec/` write after `C2c` | no `GRANTED` row, a blob that is not the shipped one, a missing consultation or `SE-2` row, or a later `spec/` write | **red** (0 rows) |
| **AC-14** | `R-A-12` rendered: **every row** of `views.runs_text` and **line 1** of `views.status_lines` carry the token of §5.4 as the last field; the five states render exactly as that table states, at the widths it states; CLI and MCP output byte-identical; the GUI status pane carries the same line through `views.status_lines`; `monitoring_gui.py` gains no **column** | a bare value, a markup token, an echoed out-of-set value, a marker on `list`, an 81-column line, or a Runs-tab column | **red** (no reader exists; `grep -c phase orchestration/views.py` → 0) |
| **AC-15** | The blob sweep: `git grep -c '8fc1bd41\|3079' <rev> -- '*.md' ':!docs/plans/*'` — every hit is a pair row (`from → to`), a command-anchored claim (`cmd → N` at `<rev>`), or a register row in the closure note quoting rev and command; no present-tense claim that the pin is unchanged without naming its commit; a dated record is never rewritten | an undated live claim carrying the stale pair, a rewritten dated record, or a total emitted without its rev | **red** — `3079` → **23 in 6** files and `8fc1bd41` → **45 in 8** (plans excluded); the live/dated split is re-derived after `C3`, never carried |
| **AC-16** | Reworded for the declared default: `grep -rn 'default="dev"' orchestration/*.py` → **0** (no argparse default survives), `inspect.signature(Store.create).parameters["phase"].default is None`, and one no-flag run per entry point of §3.1 rows 1–3 records `('dev','default')` | a surviving argparse default, a script default, or a no-flag run recording `explicit` | **red** (2 argparse defaults, 5 literals) |
| **AC-16b** | Reworded and unconditional: `sandbox run` with no flag and `orchestration_sandbox_run` with the token's phase both record `('dev','default')`; `--phase prod` and `phase:"prod"` with a matching token record `('prod','explicit')`; an out-of-set value at either site is refused with one `Error: ` line | either site recording a value the operator did not choose, or an out-of-set value accepted | **red** (both sites inherit `create()`'s literal) |
| **AC-17** | Refusals, one channel each: `--phase staging` → **one** line `Error: --phase must be dev or prod.` (35 columns), exit **2**, no value echoed; `main(['start', <existing RUN_ID>, '--phase', 'prod'])` in a temp workspace **carrying `AGENTS.md`** → exit **1** and one line `Error: --phase is set when the run is created; create a new run to change it.` (77 columns), triggered by flag **presence** so an explicit `dev` refuses too; the run row unchanged and `not (tmp/'.acp-orchestrator').exists()`; `issue-token --phase` outside `sandbox_run` → one line, exit 2; `Store.create(phase='staging')` refuses; a direct `'staging'` write on `phase` is **not** claimed to be refused (`DB-08`) | an echoed value, the argparse pair, two stderr channels for one refusal, a created artifact, a traceback, or a claim of at-rest enforcement on `phase` | **red** (the flag is silently ignored; `args.phase` is read only under `Path(args.run).is_file()`; `--phase staging` prints 56- and 91-column lines today) |
| **AC-18** | Help unification: the single `PHASE_HELP` constant carries the §5.4 literal, names `dev`, `prod`, `Default: dev` and the `RUN_ID` restriction, and glosses `phase -` and `phase unknown` (Part B §5.2 item 13) | a second help text, an undisclosed default, the restriction unstated, or the `-`/`unknown` columns unglossed | **red** (two different strings at `__main__.py:40` and `:72`) |
| **AC-19** | The `S1` range assertion `R-A-10`'s `*Check:*` claims: the module reads `S1-01`…`S1-23`, requires each present exactly once, the sequence strictly increasing, and each naming a decision token; a planted gap or duplicate reddens it | the section is read without the assertion, or a planted gap stays green | **red** (`grep -rn 'strictly increasing' tests/*.py` → 0 while `spec:2869` asserts it) |
| **AC-20** | The re-pin record: the movement row carries, before **and** after, `git rev-parse HEAD`, `sha256sum` and `wc -l` over `git show <rev>:spec/acpgen_and_monitor.spec` **and** over `git show <rev>:spec/monitoring.spec`, plus "differs: yes/no" and the new locator's index | a missing field, one blob only, or a verdict recorded against a different blob | **red** (the note has no such row for this landing) |
| **AC-21** | One literal, six carriers: `grep -c 'DEFAULT_PHASE = "dev"' orchestration/state.py` → 1, `grep -rn 'def resolve_phase' orchestration/` → 0, and the six carriers of §3.1 resolve to it — the `CREATE` text (`state.py:64`), the `ALTER` text (`:113`), `create()`'s resolution (`:124`) and the three parser sites; both DDL texts contain `DEFAULT '<DEFAULT_PHASE>'` | a sixth literal, a resolver function, or a DDL literal that disagrees with `DEFAULT_PHASE` | **red** (5 scattered literals, no `DEFAULT_PHASE`) |
| **AC-22** | Provenance from the **act**: `create('codex', …)` → `('dev','default')`; `create('codex', …, phase='dev')` → `('dev','explicit')`; `create('codex', …, phase='prod')` → `('prod','explicit')`; a legacy row → `'unrecorded'`; the read-back pair never derives `explicit` from a value comparison | a defaulted run labelled `explicit`, an explicitly chosen run labelled `default`, or a legacy row labelled either | **red** (no provenance column exists) |
| **AC-23** | The render grammar of §5.4: the five states render their exact token on the surfaces it names, at the stated widths; the marker `(<source>)` appears on `status` line 1 only and never on `runs_text`; `phase unknown` for an out-of-set value and `phase -` for NULL/empty, with the stored value **never echoed** (a newline-bearing or 200-byte value changes no line count) | a marker on `list`, a second marker spelling, an echoed value, a forged second line, or a width above the table | **red** (no reader exists) |
| **AC-24** | The self-referential CHECK: `INSERT … phase_source='bogus'` raises, surfaced as one `Error: ` line; the DDL default satisfies its own CHECK on a table with ≥1 legacy row; `phase='staging'` is still **accepted** at rest, and the check does not claim otherwise | a CHECK that references `phase`, a `Store.__init__` that raises at open on a compliant file, or a claim of at-rest enforcement on `phase` | **red** (no CHECK anywhere) |
| **AC-25** | The half-migrated file: `phase_source` present without `phase` → one `Error: ` line, exit 1, `PRAGMA table_info(runs)` unchanged, connection closed before the raise | a guess, a second `ALTER`, a traceback, or a locked temp file on Windows | **red** (no such rule) |
| **AC-26** | The token-bound operand: `issue-token --sandbox NAME sandbox_run` without `--phase` → one `Error: ` line, exit 2; with `--phase prod`, an `orchestration_sandbox_run` call carrying `phase:"prod"` succeeds and one carrying `phase:"dev"` is refused with `Error: --phase does not match the token issued for this sandbox run.` (68 columns) and **changes nothing**; a refused mismatch does **not** burn the token (`used = 0`); an argument the schema does not declare is refused, not ignored; `grep -c '"enum": \["dev", "prod"\]' orchestration/mcp.py` → 1 | a token that does not bind the phase, a consumed token after a refusal, an ignored undeclared argument, or an enum accepted outside `{dev, prod}` | **red** (no token phase; `tokens.step` is `NULL` for every sandbox token; `_validate_arguments` ignores undeclared keys) |
| **AC-27** | `SE-2` agreement: `grep -c 'SE-2'` ≥ 1 in `spec/acpgen_and_monitor.spec`, `docs/releases/v2.3.0.md` and `docs/tasks/acpgen-v2.3.0-closure.md`; the five fields (subject, residual scope, owner, `Expiry (UTC):`, re-open trigger) are field-wise equal across the three; `R-A-14`'s `*Check:*` extracts the paragraph and requires the same date token as the release row | a missing field, a divergent field, a missing expiry, or an acceptance recorded **without** its operator-authorised bound | **red twice over** — `SE-1`'s own promise already fails (`grep -c 'SE-1' docs/releases/v2.3.0.md` → 0) |
| **AC-28** | The live-claim sweep: `git grep -n 'dev. by default\|currently 1\.15\.0\|re-pins nothing\|did not move' <rev> -- '*.md' ':!docs/plans/*'` returns only corrected lines, banner-marked lines or dated records — with no live sentence asserting the old component version or that the pin did not move | a live stale claim, or a dated record rewritten | **red** — `CHANGELOG.md:122`, `docs/monitoring.md:27`, and `docs/tasks/acpgen-v2.3.0.md:604,741,742` |
| **AC-29** | The C3 owned set: `git diff --name-only <base>..<rev> -- '*.md'` ⊆ the nine paths of §3 `C3`, and each named anchor changed; the "re-pins nothing" clause names `docs/tasks/acpgen-v2.3.0.md`, not the release document | an unnamed documentation path, or a clause naming the wrong file | **red** (the clause is misattributed today) |
| **AC-30** | Help pages are width-stable: one pinned formatter is passed to **every** `add_parser` (`grep -c 'formatter_class' orchestration/__main__.py` ≥ the parser count), and `--help` for `create vibe\|codex\|acp`, `start`, `sandbox run` and `issue-token` is **byte-identical** at `COLUMNS=40`, `80` and `200`; no rendered help line exceeds 80 columns at width 80 | one unpinned parser, a width-dependent page, or an 81-column line | **red** (`grep -n formatter_class orchestration/*.py` → 0; `create codex --help` is 198 columns at `COLUMNS=200`; `issue-token`'s usage line is 96 columns) |

**Check budget, not a wish list.** `AC-10`, `AC-14`…`AC-19` are the (A)-specific checks; `AC-16b`, `AC-20` are v10's; `AC-21`…`AC-30` are this review's; `AC-1`…`AC-9`, `AC-12`, `AC-13` are v8's and v9's, carried with the corrections §0 lists. Every check names a command that was run at `9f42713`.

## 5. Decisions

### 5.1 Recorded from the operator, not re-posed

| Id | Decision | Source |
| --- | --- | --- |
| **D-7** | `PH-1` = **(A) declare**: `v1.17`, Part A component `1.17.0`, §13 row, normative block, reader plus help unification, migration tests; the blob moves, the gate re-runs, the verdict is re-issued | `auto (operator, PH-1 = A)` |
| **D-25** | **`Q1` = rule 1 governs**: the shipped `dev` default is declared as-is, the provenance column is added, and the bypass is covered by one time-bound ITSO risk acceptance. The restrictive-default direction is **withdrawn**, not deferred | `auto (operator, Q1)` — quoted verbatim in §1.4 |
| **D-26** | **`Q2` = operand**: `--phase` on `sandbox run`, a `phase` property on `orchestration_sandbox_run`, and the phase **bound into the one-time token** at issue time | `auto (operator, Q2)` + `architect` AR-4 + `itso` OP-3 |

### 5.2 Auto-resolved under rule 6, with the rule cited

| Id | Decision | Determining rule |
| --- | --- | --- |
| **D-1** | `N-5` is **registered, never widened** | `architect` ruling under the blob-pin rule and the write budget |
| **D-2** | `IT-3` takes **one** value: re-accepted for `v2.3.0`, trigger named as the row already states | most recent statement wins (rule 4) |
| **D-3** | `N-8`/`N-10` are **refuted and recorded**, not fixed | measurement: the pin holds at four revisions |
| **D-4** | The constructor line is asserted **by heading equality on both surfaces, against the composed line** | `product_designer` blocking finding (rule 3) |
| **D-5** | The migration debts are **named, not fixed** in this pass | `dba_dwh_specialist` ruling |
| **D-6** | The governance landings are **record rows**; their authorisation is the approval of this plan | `architect` AN-6 |
| **D-8** | Evidence for `B-3` comes from the **worktree on the acceptance host only**, never a clone and never another interpreter | `tester` measurement |
| **D-9** | The phase renders in `views.runs_text` (every row) and `views.status_lines` (line 1) **only**; no GUI **column**, no MCP field, no `show` — while the GUI **status pane** changes by inheritance and is named, not denied | `analyst` + `architect` + `product_designer`: §16.11 pins the Runs-tab column set |
| **D-10** | The machine-readable reservation is **out of this landing**: the norm states the fail-closed precondition and the missing mechanism is registered with an owner | `developer` DE-6, `spec_specialist` SP-10, `itso` F6 |
| **D-11** | **Corrected**: one **self-referential** CHECK is added on `phase_source`; `phase` gains none, because a CHECK that references it is refused at `ALTER` time and would make `Store.__init__` fatal at open | `dba_dwh_specialist`, re-measured |
| **D-12** | `tests/test_orchestration_component_version.py` is **not edited** by the bump | `team_lead` TL-3: numeral-free by construction, and it must redden on a planted numeral |
| **D-13** | The block's home is `### 11.2` under Part A §11, and `AMENDED_BLOCKS` gains **one** entry with count **3** while `("## 13. Increments", 1)` **stays 1** | `architect` AR-1 + `spec_specialist` SP-7 |
| **D-14** | `AC-1` asserts the **composed** About line, the labelled literal, and a block-scoped extraction with a match count of one; it never asserts `CONSTRUCTOR == CONSTRUCTOR_LINE` | `product_designer`, `tester`, `developer`, `team_lead` |
| **D-15** | **Rewritten**: `create()`'s `phase` default is `None` — not `DEFAULT_PHASE` — because the provenance must be derivable from the act; there is **no** `resolve_phase()` function, so one literal still carries the domain | `itso` PV-1 (blocking) reconciled with `architect` AR-1: the architect's objection was to a resolver function and a third copy of the domain, and neither is added |
| **D-16** | The renderer maps the stored value through the closed set and **never echoes** it; `unknown` for an out-of-set value, `-` for NULL/empty | `product_designer` + `dba_dwh_specialist` + `itso`: a stored newline forges a run line |
| **D-17** | The `v1.17` register row's status text is stated in `C2a`'s row; `R-A-10`'s `*Check:*` gains the assertion it claims (`AC-19`); `1.15.0`'s survivors are **two** by design | `spec_specialist` F1/F2/F4 + `team_lead` F2 |
| **D-18** | `C2c` lands **before** `C2b`; `C2d` and `C5a` are rows | `developer` F11 + `team_lead` F8 |
| **D-19** | `AC-30` asserts one constant plus a **pinned formatter** and byte-identity at 40/80/200, instead of the impossible byte-identity v10 assumed; the continuation indent differs between `create`/`sandbox run` (24) and `start`/`issue-token` (26) | `product_designer` + `developer` + `tester`, re-measured |
| **D-20** | The `start RUN_ID --phase` refusal is **exit 1, one `Error: ` line**, emitted between `__main__.py:433` and `:468`, triggered by flag **presence**; the closed-set refusal is **exit 2**, also one line | `tester` F5 + `product_designer` F3 + `team_lead`, refined in v11 |
| **D-21** | The `1.15.0` ledger: nine sites rewritten; `spec:3033` (`S1-22`'s dated record) and the new withdrawal clause survive | `spec_specialist` F4 + `team_lead` F2 |
| **D-22** | The suite's numerals are host-bound: evidence is the worktree **on the acceptance host** (win64 CPython 3.14.7) and nowhere else | `tester`, `itso` F10 |
| **D-23** | `agents/team_lead.md` is corrected in `C7` by the `team_lead`, in the same window as `C2a` | `itso` F6(a) + `team_lead` F3 |
| **D-24** | **Reduced to its surviving half**: the `ALTER` literal stays `'dev'` because `'dev'` **is** the norm; the "fork" half is withdrawn with `DB-09` | `dba_dwh_specialist` F1/F3, re-measured |
| **D-27** | The legacy provenance literal is **`unrecorded`**, in both the `CREATE` and the `ALTER` text, and acts as the column's DDL default | `itso` B4(c) + `dba` B1 + `product_designer` PV-2: `default` would be false for the population that did choose, and `unknown` is the render fallback |
| **D-28** | `tests/test_orchestration_sandbox.py` is owned by `C1` **then** `C2b`, never concurrently | `developer` DE-8 (blocking) |
| **D-29** | `PHASE_HELP` is the help of **six** actions (three `create` kinds, `start`, `sandbox run`, `issue-token`), and every parser receives one pinned formatter | `product_designer` F1/F3 + `tester` B4 + `documentalist` B-1 |
| **D-30** | The token binds the phase in `tokens.step` (`NULL` for every sandbox token today), and the MCP `phase` is **required** and must equal it; a caller that omits `phase` is refused rather than silently defaulted | `architect` AR-4 + `itso` OP-3 + `developer` DE-6/DE-7; the `tokens.phase` column is priced and deferred (`DB-13`) |
| **D-31** | `C7`'s "default `dev`" half is a **no-op** and is dropped; its reservation half stands and gains `SE-2` and the act-level precondition | `team_lead` F3 + `itso` F6(a) + the measurement that `agents/team_lead.md:63` already reads "default `dev`" |
| **D-32** | The provenance marker prints on **`status` line 1 only**; `runs_text` prints the value alone. The both-surfaces variant (70 columns, still compliant) is named and not chosen | `product_designer` PD-1 (rule 3) against `analyst` B1: the marker is an audit affordance for one run, not for a list of runs, and one command separates them |
| **D-33** | The `--phase` flag loses argparse `choices` **and** its default: `choices` makes argparse echo the offending value (91 and 284 columns measured) and Part B §5.2 item 3 forbids rewriting its pair; the default makes the act invisible | `product_designer` PD-3 + `analyst` B3 + `developer` DE-1 |

### 5.3 The declared default, and what `Q1` changes

`Q1` settles the direction on rule 1: the shipped `dev` default is **declared**, and the ITSO's blocking finding is **not withdrawn** — it is carried by one accepted risk with a bound (`R-A-14`, `SE-2`). The mechanism, corrected by measurement, is:

1. **One literal.** `DEFAULT_PHASE = "dev"` in `state.py`; the `CREATE TABLE` text (`:64`) and the `ALTER TABLE` text (`:113`) keep `'dev'` and are asserted equal to the literal (`AC-21`). The four argparse defaults are removed (`D-33`), so "who chose the bypass" is observable at the boundary.
2. **One stored provenance.** `runs.phase_source`, closed set `explicit` / `default` / `unrecorded`, `NOT NULL`, DDL default `'unrecorded'`, self-referential CHECK, written at creation only, never rewritten by `start RUN_ID`, never inferred from the value (`AC-22`, `AC-24`).
3. **One migration.** `phase` then `phase_source` inside one `BEGIN IMMEDIATE`; a half-migrated file refuses (`AC-25`); a second open executes zero `ALTER`s.
4. **One render.** `phase_label()` maps the stored value and the renderer never echoes it; the provenance marker appears on `status` line 1 only (`D-32`).
5. **A bypass is never silent.** `R-A-13` states the act-level precondition — a bypass MUST NOT be taken unless a reservation (owner + reopen condition) is recorded in the run state — and `R-A-14` states that `SE-2` does not satisfy that obligation. No code path enforces it, and the plan says so rather than claiming a control it does not have (`itso` B2).

**What the resolution does not do:** it does not move a database's default (none moves — all three populations agree), it does not enforce the domain at rest (`DB-08`), and it does not create a machine-readable reservation (`D-10`).

### 5.4 The strings the design seat pins (adopted under rule 3)

| Surface | Rule / literal |
| --- | --- |
| Token | `"  phase " + value`, then `" (" + source + ")"` when `source ∈ {default, unrecorded}` and `value` is in-set — two spaces, lowercase word, single space. Last field of every `views.runs_text` row and of `views.status_lines` line 1. Values `dev` / `prod`; `unknown` for any other non-empty stored value; `-` for NULL or empty. **The marker is suppressed whenever the value is not in-set.** |
| States and widths | explicit → `  phase prod` (runs row **58**) / `  phase dev` (**57**), status line 1 **50** / **49**; declared default → status line 1 `  phase dev (default)` (**59**) while `runs_text` prints `  phase dev` (**57**); legacy → `  phase dev (unrecorded)`, status line 1 **62**; out-of-set → `  phase unknown` (**61** runs, **53** status); NULL/empty → `  phase -` (**55** runs, **47** status). Widest line **62** — 18 columns of headroom under the 80-column rule. |
| Help | one constant, six actions: `Phase recorded on the run entry and fixed afterwards: dev (default) records that the team_lead may bypass non-critical issues (agents/team_lead.md rule 8); prod records that no bypass is taken. The phase gates no step. Refused on an existing run.` — rendered 74–80 columns at width 80 across the six pages, with the pinned formatter (`AC-30`). |
| Refusal 1 | `Error: --phase must be dev or prod.` — 35 columns, exit **2**, from the pre-`Store` seam, never echoing the value. |
| Refusal 2 | `Error: --phase is set when the run is created; create a new run to change it.` — 77 columns, exit **1**, triggered by flag presence. |
| Refusal 3 | `Error: --phase does not match the token issued for this sandbox run.` — 68 columns; `isError: true` over MCP, exit **1** on the CLI; the token is **not** consumed. |
| Help glosses | `list`/`status` help gains one sentence naming the two special tokens: `phase -` for an absent value and `phase unknown` for a value outside the set (Part B §5.2 item 13, restated in words because inside Part A a bare "§5.2" is the transcript explorer). |

The designer's closing pass is a read-only render over the six render paths and both About surfaces with the five states above, recorded as ASCII wireframes in the closure note (§4 of `AC-12`), with the 80-column evidence, the `COLUMNS=40/80/200` help pages and the GUI reflow observation. The GUI **status pane** is a `tk.Text` at `monitoring_gui.py:172` **without** a fixed font; the reviewer records whether the appended token still aligns there, and a font change is a separate decision, not a silent edit.

### 5.5 The operand, and the token that binds it

`Q2` adds the surface; the architect's ruling keeps it honest. Sites 4–6 of §3.1:

- `sandbox run NAME "REQUEST" [--phase {dev,prod}] [--display]` — the parser gains the flag with **no** default (it is resolved to `DEFAULT_PHASE` inside `create()`, and flagged `default` in `phase_source`), and `sandbox_run(..., phase=None)` forwards it.
- `orchestration_sandbox_run` gains a **required** `phase` property with `"enum": ["dev", "prod"]`; `_validate_arguments` (`mcp.py:116-132`) already enforces `required` and `enum`, and the tool refuses an argument its schema does not declare (today an undeclared key is silently ignored).
- `issue-token --sandbox NAME sandbox_run --phase {dev,prod}` is **required** for that operation and **forbidden** for the other three sandbox operations; the value is stored in `tokens.step` (`NULL` for every sandbox token today), and `consume_sandbox_token(..., phase=None)` compares it **after** the generic validity check and raises before marking the token used, so a refused mismatch burns nothing (`AC-26`).

**The refusal is the confirmation.** An MCP host that names a phase the operator did not bind gets one `Error: ` line and no run: the phase stays the operator's separate gesture, exactly as §9.4 requires for every mutating tool. A caller that omits `phase` is refused too (`-32602`), because adopting the token's phase on omission would need a second slot to record `default` and would re-open the silent bypass.

### 5.6 `SE-2` — the accepted risk, and the one open bound

`R-A-14` carries it; the release document and the closure note quote it verbatim; `AC-27` keeps the three equal. Its five fields, as the ITSO seat wrote them:

| Field | Content |
| --- | --- |
| Subject | The declared default of `runs.phase`, `dev`, as shipped at `state.py:64,113,124` and now declared normatively, **for `v2.3.0` only**; it authorises no bypass act and waives no finding. |
| Residual scope | (1) every run created without an operand is bypass-enabled; (2) pre-landing rows carry `dev` with `unrecorded` provenance; (3) rule 8's reservation record has no machine-readable mechanism; (4) the domain is unenforced at rest (`DB-08`); (5) a stored `explicit` proves no act — a direct `UPDATE` can forge it. |
| Owner | accountable `itso` (currency and re-review at every commit); authorising operator, quoted verbatim; mechanism debts `developer` (`DB-04`, `DB-07`, `DB-08`, `DB-13`). |
| Time bound | **`OD-SE2` — the operator's, not the plan's.** `agents/itso.md` makes a bound mandatory and the ITSO's to require; the precedent that the operator's answer moves only the time bound is already recorded at `docs/tasks/acpgen-v2.3.0.md:865`. The plan types no date. |
| Reopen trigger | The `DB-04` schema-versioning landing; any forged `phase` or `phase_source`; any `spec/` write touching `R-A-12`/`R-A-13`/`R-A-14`; expiry; the first bypass taken with no recorded reservation. |

**`OD-SE2` is the only open decision.** Three admissible bounds, none determined by an active rule: version-bound (`IT-3`'s precedent — it expires with the next release boundary and is re-reviewed at every commit meanwhile), a fixed calendar date, or a duration measured from the landing. Until it is answered, `C2a` cannot be written, because `R-A-14` requires an `Expiry (UTC):` field and `AC-27` requires it to equal the release row.

### 5.7 The gate, and what the verdict must carry

Procedure, owned by `spec_specialist`:

1. **Before the write:** record `git rev-parse HEAD`, and `sha256sum` / `wc -l` over `git show <rev>:spec/acpgen_and_monitor.spec` **and** `…:spec/monitoring.spec` → today `9f42713`, `8fc1bd41…` / 3079 and `8140ed22…` / 127, and "differs from the previous pin: **no**".
2. **The write (`C2a`):** the enumerated set of §3 only, with the nine-site ledger of §1.5, the register row's status text and the `SE-2` paragraph.
3. **After the write:** the same six values measured on the written text, plus "differs: **yes**", and the verdict — complete, unambiguous, consistent, `v1.16` still absent from §13, the count sentences agreeing with their own `grep`, the `S1` range asserted, the derivation `1.15.0` → `1.17.0`, and `SE-2` present with its five fields.
4. **The verdict is issued at the new blob** (`C2d`), recorded in the task note and in the run state; every citation in flight is re-anchored by heading, not by line.
5. **`C5` re-issues the ITSO verdict at the same blob**, and cites `SE-2` with its bound.

## 6. Blocked items, named debts, and what is not claimed

Every row carries an **owner** and a **reopen trigger**, as rule 7(b) requires.

| Code | Item | Disposition here | Owner | Reopen trigger |
| --- | --- | --- | --- | --- |
| `B-3` | granted verdict | **open** until `C5` | `itso` | `C5`'s record |
| `IT-3` | the at-rest permission control, two subjects | re-accepted for `v2.3.0` (`D-2`) | `itso` | the first POSIX run asserting `PERMISSIONS_ENFORCED` |
| `BLK-POSIX-FIXTURE` | the fixture's missing `chmod 0600` and the `achat` permission verdict | unchanged; not fixed here | `tester` (+`itso`) | a POSIX host running the suite |
| `DB-02` | the migration's check-then-act; a forced interleaving raises `duplicate column name` | **named debt**; one failed invocation, not an integrity event; v11 puts both `ALTER`s in one transaction | `developer` | any authorised second `Store` on one directory |
| `DB-03` | a fresh and a migrated database hold different column **order** | inert while every `runs` insert names its columns (`state.py:131`) | `developer` | an `INSERT INTO runs` that omits a column, or a `SELECT *` consumer outside `views.py` |
| `DB-04` | migrations are presence-inferred; no `PRAGMA user_version` | **named debt**; **its trigger fires here** (a third column on `runs`), and v11 adds the two-column refusal so the guess is bounded | `architect` | the schema-versioning landing |
| `DB-05` | `phase` is write-only | **closed** by `C2b`: the renderer reads it on two surfaces and the provenance on one | `developer` | a surface printing the value where the marker is required |
| `DB-06` | the console registry's at-rest effect is asserted on no host | second subject of `IT-3` | `itso` | `IT-3`'s closure |
| `DB-07` | a migrated row is indistinguishable from a choice | **closed for new rows** by `phase_source`; legacy rows read `unrecorded`, which is honest rather than a relabel | `developer` | the provenance column being dropped or renamed |
| `DB-08` | the domain is unenforced at rest: a direct `UPDATE` flips `phase`, `'staging'` is accepted, and a value carrying a newline forges a row unless the renderer maps it | **named debt**; `R-A-12` claims boundary enforcement plus renderer mapping, never at-rest enforcement; `phase_source` is exactly as forgeable | `developer` | the schema-versioning landing (`DB-04`) |
| `DB-09` | ~~a database that already carries `runs.phase` keeps `DEFAULT 'dev'` forever~~ | **withdrawn**: measurement shows A, B and C agree on the literal, so no divergence exists to disclose | — | — |
| `DB-10` | `phase_source`'s legacy literal is `unrecorded` for every pre-landing row, so a run that did record a choice is not recoverable | **named debt**, disclosed in the note and `docs/monitoring.md` (`AC-6`, `AC-28`) | `developer` | the provenance of a historical run being cited as evidence |
| `DB-11` | provenance is written at creation only; `start RUN_ID` cannot correct it | by design: a choice cannot be retro-fitted, and rewriting it would manufacture a record | `developer` | a verb that re-declares a run's phase |
| `DB-12` | the two `ALTER`s are not crash-atomic against a kill between the sqlite commit and the next open | mitigated by the one-transaction block and the half-migration refusal; not fixed | `dba_dwh_specialist` | a reported half-migrated file in the field |
| `DB-13` | the bound phase lives in `tokens.step`, a column named for a step | **named debt**; it avoids a third migration, and `step` is `NULL` for every sandbox token today | `developer` | any other use of `tokens.step` for a sandbox action |
| `DB-14` | `phase_source`'s CHECK constrains new writes only; population A and B rows gained the literal before the CHECK could apply to them | inert, because the literal satisfies the CHECK | `developer` | a backfill that writes a value outside the set |
| `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, `NT-PARTA-SUITE`/`-PRESENT`/`-GUARD`, `BLK-TTY-INTERACTIVE`/`NT-TTY-SELECT` | unchanged | untouched by this pass | as their rows state | unchanged |

**Never claimed** in this plan or any note it produces: that the suite is green at `HEAD`; that a suite figure measured off the acceptance host is evidence; that `N-5` is fixed or closed; that the phase **gates** anything (it is recorded and rendered, nothing more); that the phase is enforced at rest; that a stored `explicit` proves an operator act; that a bypass leaves a machine-readable record; that `SE-2` cures rule 8's reservation obligation; that the constructor line is covered for `monitoring_gui` before `C1`; that any count is true without its command and commit; that `B-3` is satisfied before `C5`; that Part B is improved by being untouched; that WCAG conformance is demonstrated by a checklist; that a clone's or another interpreter's figures are evidence.

## 7. How the Project Lead reconciled the consultations

**Reused, then focused.** v9's and v10's recorded ten-seat input was re-read, not re-asked; two waves then ran **ten** seats on what the operator's answers changed. Every seat returned findings; **five rejected v10 as written** (`architect`, `team_lead`, `spec_specialist`, `tester`, `dba_dwh_specialist`) and five approved with changes. Six conflicts needed a ruling:

- **Rule 1 against rule 2 on the default.** `architect` pinned `dev`; `itso` pinned the restrictive value as blocking. The operator's answer settles the direction on rule 1 and, in the same sentence, funds the compensating control. Neither rule is bent: the ITSO finding is **carried, not waived**, as `SE-2` with a bound the operator still sets (`D-25`, §5.6). Recording it as an `auto` with no bound would have been the waiver rule 7(a) forbids.
- **A stored column against a stated table.** `spec_specialist` read "provenance" as a table of the five carriers in §11.2 and warned that a column re-opens `D-11`/`AC-11`. The operator's words are a **column**, so the column is built and the table is written beside it: the carriers stay normative (they are what `AC-21` measures) and the column is what `AC-22` measures. The two are not alternatives.
- **Three ids against two.** `architect` wanted no third requirement id; `itso` made `R-A-14` blocking; `spec_specialist` proved the module requires one keyword and one check per id, so an id is the only way an acceptance can be asserted at all. Resolved without overruling anyone: provenance rides inside `R-A-13` (the architect's point, AR-7), and the **acceptance** takes `R-A-14` (the ITSO's point), moving the budget to 14/14/14.
- **Where the marker prints.** `analyst` required the provenance distinguishable on five surfaces; `product_designer` ruled it earns its ink on `status` line 1 only. Rule 3 gives the designer the call, the audit trail survives where a run is read, and the price — a `list` row cannot tell a choice from the default — is stated rather than hidden (`D-32`).
- **What the operand must not become.** `Q2` as worded would let an MCP host choose the phase; `architect` AR-4, `itso` OP-3, `developer` DE-6/DE-7 and `documentalist` B-1 independently found that the one-time token has no phase slot. v11 therefore binds the phase at issue time and needs a **sixth** carrier — a fact v10's five-carrier arithmetic could not express (`D-30`).
- **A check that measured nothing.** `tester`, `dba_dwh_specialist` and `developer` each measured that v10's `AC-11`(b) asserted a `dflt_value` asymmetry that does not exist, and `dba` and `itso` measured that `AC-16`'s grep forbids the literals the operator requires. Both are rewritten rather than carried green (`AC-11`, `AC-16`).
- **A citation that named nothing.** `itso` and `team_lead` found `PD-3` resolving to another plan's test harness. The citation is withdrawn and the column rests on the operator's answer (§0 item 13).
- **A hand-off, not a race.** `developer` found that `C2b` cannot honour the operand without editing a file `C1` owns. v11 makes the ownership sequential rather than concurrent (`D-28`) — cheaper than re-numbering the task set for one file.
- **No seat was unavailable**, no finding was waived, and all ten seats had impact. The `product_designer` seat is the one whose v10 contribution was **not faithful** (three of six claims held), which is recorded in §8 rather than smoothed over.

## 8. Role register

| Role | Contribution this phase | Verdict | Material findings |
| --- | --- | --- | --- |
| `team_lead` | The assignment matrix with `C2d`/`C5a` materialised; the before/after pin block; the rule-6 pre-check; the approval boundary; the governance landings | reject v10 | The restrictive-default direction was withdrawn but v10 left three trailing claims; the ITSO finding must be a formal time-bound acceptance, not a withdrawal; the bound's **form** is rule-determined and its **date** is not; the operand default is ambiguous and the "as-is" answer forces `dev`; `C7`'s default clause is a no-op while its reservation clause becomes the only control |
| `analyst` | The requirement trace; the increment set with a runnable `C1` preview; the surface list; the provenance-observability requirement | approve-with-changes | `grep -rni provenance spec/` → **0**, so the column is a scope addition relative to the authority and must be stated as the completion of the declared field; if the argparse defaults stay, **every** run records `explicit`, which is a false record; `AC-16`'s red condition now describes the declared default; no surface distinguishes `explicit` from `default` |
| `architect` | The block's home (`§11.2`), the one-literal shape with no resolver, the two-column migration rule, the token-bound operand, what stays frozen | reject v10 | Eight normative statements and five checks were written for the overturned disposition; without a token-bound phase the MCP operand hands the bypass to the host; `§16.11`'s Runs-tab set and `ACP_COMMANDS` are untouched; the DDL literals must be asserted against the single literal |
| `spec_specialist` | The gate procedure; the three requirement sentences with one keyword and one check each; the budget re-derived; the `SE-2` shape copied from `SE-1`; the ledger | reject v10 | The module equates keywords, checks and declared ids per block, so an acceptance **needs** an id; the budget is 14/14/14, not 13/13/13; `range(1, 12)` and `AMENDED_BLOCKS`'s 9 entries were both mis-stated; the `v1.17` status text must not say "implemented"; a `(default)` marker is unimplementable without a stored column |
| `dba_dwh_specialist` | The four-population migration contract, replayed read-only, with traced statements | reject v10 | `CREATE … DEFAULT 'dev'` and `ADD COLUMN … DEFAULT 'dev'` are identical apart from column order, so `DB-09`'s fork is refuted; a self-referential CHECK on the new column is accepted and enforced, while a CHECK referencing `phase` is refused at `ALTER` time and fatal at open; the two `ALTER`s belong in one `BEGIN IMMEDIATE`; `NOT NULL` **with** a default is mandatory for a v10 binary's INSERT; the legacy literal must not be `unknown` |
| `itso` | The acceptance's five fields and their wording; the act-level precondition relocated and named as uncured; the new attack surface; the re-pin obligation | approve-with-changes | A bound-less acceptance is inadmissible and the bound is the operator's; the acceptance does **not** discharge the fail-closed rule and no code path can refuse, so the precondition stays normative; provenance must derive from the act, never from a value comparison; legacy rows must read a third literal, because population C did record choices; an undeclared MCP argument is silently dropped today; `PD-3` resolves to nothing |
| `developer` | The code half re-priced (≈ +62/−19 over five production files, ≈300 test lines); the six carriers; the token slot; the sequencing; the file hand-off | approve-with-changes | `C2b` cannot honour the ruling without a `C1`-owned test file, so ownership is sequential; `tokens.step` is the only free slot and its reuse needs a debt row; a caller that omits `phase` must be refused; `issue_sandbox_token`'s `ttl` position means `phase` must be keyword-only in practice; `views.py` is CRLF and must stay so |
| `tester` | The check table rebuilt as executable rows with red conditions; the suite-evidence rule; the not-verifiable list | reject v10 | Nine of v10's rows cannot execute as worded and three passed by construction; `AC-16`'s grep is unsatisfiable; `AC-11`(b) asserts a fork that measurement refutes; the token has no phase operand and `tokens` has no phase column, so v10's five-carrier arithmetic is wrong; `SE-2` is unverifiable while `SE-1`'s own promise already fails (`grep -c 'SE-1' docs/releases/v2.3.0.md` → 0); no total may be predicted for the landing |
| `documentalist` | The C3 owned set, corrected and enlarged to nine files with anchors; the `SE-2` home and its liveness presentation; the `CHANGELOG` replacement text | approve-with-changes | The "re-pins nothing" correction was attributed to the wrong file; the "ten sections" must become eleven; `docs/monitoring.md` and `docs/tasks/spec-blob-pin.md` carry live claims the set omitted; `CHANGELOG.md:122` is incomplete and its reservation clause is false; a dated record must not be mistakable for a live claim |
| `product_designer` | **Design impact present, larger than v10 recorded, and now pinned**: the five-state render grammar with widths, the six-action help constant, the three refusals, the marker's placement, the review matrix | approve-with-changes | v10's three "pinned strings" were one wrong string and two unwidthed fragments, and its recorded contribution was faithful in only three of six claims; `--phase staging` prints 91 columns and a 200-byte value 284, both echoing the value; the help text is width-dependent without a pinned formatter (198 columns at `COLUMNS=200`); the continuation indent is 24/26, not 20/22; the GUI status pane carries the token in a proportional font and the Runs tab must stay column-frozen |

## 9. Gaps and governance notes

- **The branch is red as committed.** Until `C1` lands, "suite green" is true only of a working tree carrying five uncommitted files; any statement about `f15564a` alone must say so.
- **The write budget is one landing.** `spec/` moves once, in `C2a`, inside the enumerated set; a second write voids `C5` and re-runs the gate.
- **Three governance landings are outside plan ownership**: `agents/product_designer.md` (`C1`, already modified), the undeclared code (recorded per commit), and `agents/team_lead.md` (`C7`). The last is authorised by the approval of this plan and by nothing else, and is never folded into a code commit.
- **`SE-2` is a live claim with a date.** A row past its expiry is edited in place to `EXPIRED — re-decision required`; a dated record is never rewritten to look live, and a live row is never converted to a dated record to avoid a decision.
- **Counting discipline:** every numeral carries its command, host and commit; a total is derived at a named commit, never typed against `HEAD`; a self-referential count is emitted as `N at <rev>`; no `BLK-*`/`NT-*` code is joined with "passed".
- **Hygiene before every commit:** path-scoped commits only, `git status --porcelain` read before and after, nothing staged.
- **The blob is the unit of truth:** `8fc1bd41…` / 3079 today; after `C2a` it is whatever that commit carries, and every check that names it moves with it.
- **One decision is open** (`OD-SE2`). It blocks `C2a`, because `R-A-14` cannot be written without its bound, and it may not be inferred from this plan's recommendation.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `C1`; `C2a` (the one `spec/` write, inside the enumerated set), `C2d`, `C2c`, `C2b`; `C3`, `C4`, `C5`, `C5a`, `C6`; `C7` (the profile correction); the **declared `dev` default** with its one literal, its stored provenance column and its six carriers; the accepted risk `SE-2` with the bound the operator sets; `Q2`'s operand, token-bound; the registration of `N-5` rather than its widening; `IT-3`'s single value; the refutation of `N-8`/`N-10`; the debts `DB-02`…`DB-14` with their owners and triggers; the per-commit record of the governance landings; the checks of §4 and the rewordings §0 lists; read-only review continuing; previews shared as they land.
- **Not authorised:** default-branch integration; the `v2.3.0` branch or tag; any security exception **beyond** `SE-2`; any `spec/` write outside the enumerated set; a second component bump; a GUI column or an MCP field beyond `Q2`'s operand; a `tokens.phase` column or a reservation table; a CHECK on `runs.phase`; the edit of the component-agreement test; `N-5`'s widening; any fix for the POSIX fixture or the `achat` permission verdict; the Part A §12 suite; the `acpgen2` direction; any revert or force-push of a published commit; any Part B artifact change; any claim that a blocked item is satisfied.
- **Approval binds to a blob and to one disposition.** `dev` declared, `SE-2` bounded, `Q2` token-bound. If the operator overturns any of the three, `C2a`'s block and `C2b`'s code are re-scoped and re-reviewed before they run.
