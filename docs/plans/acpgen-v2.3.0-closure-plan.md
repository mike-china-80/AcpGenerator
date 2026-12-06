# Proposed plan — `v2.3.0` closure pass (revision v9)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v9 — awaiting the operator's approval.** The one decision v8 carried is **answered**: `PH-1` = **(A) declare**, and the residual the answer did not settle (the field's default value) is auto-resolved under rule 6 and priced in §5.3 for review. **Nothing here is authorised or started.** |
| Request | `spec/acpgen_and_monitor.spec`, release `v2.3.0` (the spec is the request and defines its scope). Baseline pin: **`authority@8fc1bd41` = 3079 lines**, `sha256` `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, measured at `f15564a`, and `git status --porcelain -- spec/` is empty. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `git rev-parse --short HEAD` → **`f15564a`**. `git status --porcelain` → exactly **five** modified paths (§1.3); nothing staged. |
| Predecessor | **v8** (this file, previous revision). v9 replaces exactly two of its statements — §5.2's open question and the `C2` row — and corrects five measured errors it carried (§0). Every other v8 row is carried forward with its numerals re-measured at `f15564a`. |
| Prepared by | Primary thread, dispatching one read-only generic child per role, each given its role id, the worktree, the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` first. Fan-out one level deep, **two waves**: wave 1 `team_lead` (assignment matrix), `analyst`, `architect`, `itso`, `tester`; wave 2, focused by wave 1, `spec_specialist`, `developer`, `dba_dwh_specialist`, `documentalist`, `product_designer`. **Ten seats consulted; none unavailable; none a no-impact record.** |
| Gate | `spec_specialist` **is consulted this attempt**, because the pass now writes under `spec/`. v8's "not re-consulted" record is void. The write is `C2a`; the verdict is issued **at the new blob** and the ITSO verdict is re-issued there (`C5`). |
| Decisions | **No open operator decision.** `PH-1` is answered; §5.3 records the one auto-resolution and its priced alternative so the operator can overturn it at approval if it is not what was intended. |
| Counting rule | Every numeral carries its command, host and commit, or is marked *claimed by <role>*. A derived total is never typed against `HEAD` (§4 `AC-7`). |

## 0. Revision history

- **v9 (this document)** — the plan for the **closure pass with `PH-1` = (A)**. It exists because the operator answered v8's one question with *declare it*, because five seats then measured that the declaration as v8 priced it cannot be written as worded, and because five statements in v8 turned out to be wrong. What changed:
  1. `PH-1` is answered; **§5.2 is no longer a question**, and `C2` splits into `C2a` (the spec write, `spec_specialist` alone), `C2b` (code and tests, `developer`) and `C2c` (the pin constants, `developer`), because a commit cannot state its own SHA.
  2. The declaration is **two requirements, not one** (`R-A-12` the field, `R-A-13` the bypass floor) — the file-wide keyword/check/id budget is exact today (§1.5), so a single block carrying two `SHALL`s would redden the parity test.
  3. The **default becomes the restrictive value** (`prod`), not `dev`. `itso` pinned it as blocking, `developer` and `product_designer` endorse it independently, and `architect`'s contrary pin declares the *shipped* behaviour rather than a norm (§5.3, §7).
  4. The **reader surface is pinned and bounded**: `views.runs_text` and `views.status_lines` line 1, by column name, and nothing else — no GUI Runs-tab column (§16.11 pins that set), no MCP change (both inherit through `views`), no `show`.
  5. **Five v8 statements are corrected**: `S1-21` → `S1-20` for the `v1.16` extraction (`spec:67`); `S1-02`'s immovable quotation is `1.11.0`, not `1.15.0` (`spec:2883` is a forward statement that goes stale); `tests/test_orchestration_component_version.py` **must not be edited** (it is numeral-free by design, `TL-3`); `AC-4`'s "zero `spec/` paths" is falsified by (A); and `AMENDED_BLOCKS`'s `("## 13. Increments", 1)` **stays 1** — the tester's 1→2 and the spec_specialist's "stays one" conflict, resolved by placing the block at `§11.2` (§7).
- **v8** — the plan for the closure pass as `PH-1` asked it; retained as history for its measurements, its open review rows and its two priced dispositions.
- **v7** (`docs/plans/acpgen-and-monitor-plan.md`) — the landed pass, retained unedited as the record. Its task rows, acceptance checks and role register remain citable for what they authorised.
- **v6 and earlier** — superseded; their line numbers and hashes are not citable.

## 1. Baseline, measured at `f15564a`

### 1.1 The tree

| Run | Source | Result |
| --- | --- | --- |
| acceptance (working tree, 2026-12-06) | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | **Ran 1342 tests, OK (skipped=11)**, 62.142 s, exit 0, measured on win64 CPython 3.14.7 / sqlite 3.50.4 |
| committed tree `f15564a` | same command with the five §1.3 files reverted | **red on one test** (`tests/test_acpgen_gui.py::PageStructureTests::test_the_constructor_line_is_byte_identical_to_the_authority`), as v8 recorded at `064e2bb` |

The five uncommitted files are the fix (`C1`), not cosmetics: they repair that one red and add five tests. "Suite green" is therefore true of the **working tree only** until `C1` lands, and no statement in this plan or any note it produces may say otherwise.

**Skip composition, by id** (11): 6 × "the pty harness needs a POSIX pseudo-terminal" (`grep -rn 'skipIf(PTY_SKIP' tests/ | wc -l` → 6) and 5 × the POSIX owner-only-mode family (`grep -rn 'skipIf(WIN32' tests/ | wc -l` → 5).

**A clone is not an equivalent measurement** and is not used for evidence: a clone degrades four checks to skips (both blob-pin `git show` reads, the §12 numeral check, the state-database ignore check), moving `skipped=` from 11 to 15 (`tester`, v8; `D-8`).

### 1.2 What the review left open

| Row | State at `f15564a` | Evidence |
| --- | --- | --- |
| `B-1` advisory record | **closed** at `dea977e` | `docs/dependency-advisories.md` carries NVD/CVE and EPSS rows with feed and UTC stamp; no lock carries `--extra-index-url` |
| `B-2` redaction residues | **closed by code, not by acceptance** | both residues closed in `orchestration/transcripts.py`, verified by `itso` on the module's entry points |
| `B-3` granted verdict | **open**, and now blocked behind `C2c` | `grep -rn 'GRANTED' docs/` → 0 non-withheld hits |
| `C9`, `C12`/`IT-10`, `IT-11` | **open** with `B-3` | note `## Condition closure` rows |
| `IT-3` | **open and owned by no row** | note states it open in one place and re-accepted in another |
| `N-1`…`N-4`, `N-9` | **closed** | `N-4` and `N-9` land in the five uncommitted files |
| `N-5`, `N-6`, `N-7`, `N-11` | **open** | §4 `AC-5`…`AC-9` |
| `N-8`, `N-10` | **refuted, not fixed** | blob `8fc1bd41…` / 3079 verified at four revisions, so both pin statements are true |

### 1.3 The five uncommitted files, classified

| File | What it changes | Source |
| --- | --- | --- |
| `acpgen/gui.py:55` | `CONSTRUCTOR_LINE` → the FPS line | **request** (Part B §20.2 V12, byte-identical) |
| `orchestration/monitoring_gui.py:18` | `CONSTRUCTOR` → the FPS line | **request** (Part A §16.12) |
| `tests/test_orchestration_redaction.py` | mutant-copy control | **review** `N-4` |
| `tests/test_orchestration_sandbox.py` | containment refusals | **review** `N-9` |
| `agents/product_designer.md` | principle 9: every screen size | **operator-authorised governance** |

### 1.4 `PH-1` — answered, and what the field is today

**The operator answered (A) declare**, in these words: *"new identifier `v1.17`, Part A component `1.17.0`, section 13 row, a normative block, a reader plus help-text unification, migration tests; the spec blob moves, so the spec gate re-runs and the ITSO verdict is re-issued at the new blob."* The decision is recorded `auto (operator, PH-1 = A)` and is not re-posed.

Measured state of the capability the declaration must describe:

| Measurement | Result |
| --- | --- |
| `grep -c -- '--phase' spec/acpgen_and_monitor.spec` | **0** — the authority declares no run phase |
| `grep -rc -- '--phase' tests/` | **0** — no test names the flag |
| `grep -rn '\.create(' orchestration/*.py` | **4** call sites: `__main__.py:477,501,503` (all pass `phase=`), `sandbox.py:213` (passes none) |
| `grep -rn 'default="dev"\|DEFAULT .dev.' orchestration/*.py` | **4** permissive defaults: two argparse (`__main__.py:40,72`), two DDL (`state.py:64,113`) |
| readers of the column | **none**: `views.runs_text` prints id, kind, created; no snapshot field, no GUI column, no MCP field |
| `agents/team_lead.md` rule 8 | depends on the field and promises a reservation record (`grep -rn 'reservation' orchestration/*.py` → 0) |

It breaches `R-A-05`, the Part A coupling rule and the `T1b-3` agreement test's reach. **A reservation is not admissible** — `R-A-05` has no waiver clause. Hence (A).

### 1.5 The declaration's own budget, measured (both sides of the write)

| Measurement (at `f15564a`) | Today | After the declaration |
| --- | --- | --- |
| `grep -c '^| v1\.' spec/acpgen_and_monitor.spec` | **10** | **11** — one `v1.17` row; `v1.16` **must stay absent** from §13 |
| `grep -cE '^\*\*R-A-[0-9][0-9] \(' spec/…` | **11** | **13** (`R-A-12`, `R-A-13`) |
| `grep -oE 'MUST NOT\|SHALL NOT\|SHOULD NOT\|MUST\|SHALL\|SHOULD\|MAY' … \| wc -l` | **11** | **13** |
| `grep -c '\*Check:\*' spec/…` | **11** | **13** |
| `grep -o '1\.15\.0' spec/… \| wc -l` | **10** | **1** — the withdrawal clause only (`SP-4`) |
| `grep -rn '3079' --include=*.md . \| wc -l` | **29** across **7** files | live claims re-derived, dated records untouched (§4 `AC-15`) |
| `grep -c 'S1-01' … \| grep 'S1-22'` range | `S1-01`…`S1-22`, asserted by **no module** | `S1-01`…`S1-23`, asserted (`TS-1`) |

Migration facts, measured by a read-only replay of `state.py`'s own DDL path on win64 CPython 3.14.7 / sqlite 3.50.4:

| Probe | Result |
| --- | --- |
| fresh column order | `id, kind, request, created, paused, phase, request_hash` |
| migrated column order | `id, kind, request, created, paused, request_hash, phase` |
| `phase` attribute, both paths | `TEXT`, `notnull=1`, default `'dev'` — **name-keyed attributes equal** |
| second open, traced | **zero** `ALTER TABLE runs` statements |
| `sqlite_master.runs` sql, fresh vs migrated | **not equal** (order) |
| legacy row after migration | `'dev'` |
| `NULL` phase | refused (`IntegrityError`) on both paths |
| phase `'staging'` written directly | **accepted at rest** — no `CHECK` exists anywhere |
| `Store.create(phase='staging')` | `WorkflowError: Unknown phase 'staging' (expected 'dev' or 'prod').` |

### 1.6 Condition state

19 of the review's 24 condition rows are closed with evidence. Open: **`C9`, `C12`/`IT-10`, `IT-11`** (all four by `B-3`) and **`IT-3`**, which `B-3` does not address and `D-2` gives one value.

## 2. Scope

**In scope** — each item is the operator's answer, an open review row, a measured defect, or the work `B-3` needs:

1. **Land the residue** (§1.3) as one commit — `C1` — with the two assertions the design and verification seats require: the constructor line asserted **by heading equality** on **both** surfaces, and a test that reaches `monitoring_gui.about_text` (§4 `AC-1`, `AC-2`).
2. **Declare the run-entry phase** — `C2a`: `R-A-12` and `R-A-13` at Part A `§11.2`, the register row, the two count sentences, the derivation note, the `Status` row, `S1-23`, the three declarations moved together, and the withdrawal of `1.15.0`.
3. **Read the field** — `C2b`: one resolver, one help constant, one refusal, two renderers, the migration and behaviour tests.
4. **Re-pin** — `C2c`: `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT` measured at `C2a`'s commit.
5. **`N-5`** — register the flag-spelling scope in the **release document** with scope, expiry and reopen trigger; no code change and no widening (`D-1`).
6. **`N-6`** — the consequence sentence: the positional rule is wider than the norm's exemplars.
7. **`N-7`** — replace the typed self-referential total with a parent-derived command form, in both documents.
8. **`N-8`/`N-10`** — record the refutation with the four-revision equality measurement.
9. **`N-11`** — a per-commit record table for every landing no plan row owns, graded by kind, with the operator's authorisation sought at approval (`D-6`).
10. **`IT-3`** — one value: re-accepted for `v2.3.0` with `D-5`'s trigger, naming **two subjects**.
11. **Documentation, then verification, then the verdict** — a new closure note, in-place corrections, a re-measured suite, and a **granted** `itso` verdict at the shipped blob.

**Out of scope, as decisions rather than omissions:**

- **Any `spec/` write outside `C2a`'s enumerated set** (§3). One landing, one blob, one gate verdict.
- **A phase column in the GUI Runs tab** — §16.11 pins that column set, and `monitor.py:329` already carries the value to the status pane (`D-9`).
- **A reservation table, verb or MCP tool** — `R-A-13` states the floor and the bypass record stays governance; the machine-readable reservation is registered as an unmet obligation with an owner and a reopen trigger (`D-10`).
- **A `CHECK` constraint on `runs.phase`** — `ALTER TABLE … ADD CONSTRAINT` is a syntax error in sqlite, a `CHECK` in the fresh `CREATE` only would fork *behaviour*, and a rebuild collides with two foreign keys (`D-11`).
- **`N-5`'s widening, the POSIX fixture, the `achat` permission verdict, the Part A §12 suite, the `acpgen2` direction, `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, and any revert, rebase or force-push of a published commit.**
- **Any Part B data-vault artifact**: the diff touches no golden, no DDL, no load SQL and no DV rule; Part B moves only where it quotes the Part A component cell (§20.1 V2/V5/V6).

## 3. Task order and ownership

One writer per file per commit. `CHANGELOG.md` is written **twice** — one line in `C2b`, the narrative in `C3` — and `docs/releases/v2.3.0.md` **not before `C5`**'s verdict.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **C1** | Land the residue and close the two assertion gaps: the five §1.3 files; the constructor assertion rewritten to compare the line **located under each heading** (`§16.12`, `§20.2 V12`) with `==` against **both** module literals and each other; a new `tests/test_orchestration_monitoring_gui.py` exercising `about_text()` without Tk | `developer` | `acpgen/gui.py`, `orchestration/monitoring_gui.py`, `tests/test_acpgen_gui.py`, `tests/test_orchestration_monitoring_gui.py` (new), `tests/test_orchestration_redaction.py`, `tests/test_orchestration_sandbox.py`, `agents/product_designer.md` | — | `product_designer`, `tester`, `itso` |
| **C2a** | **The spec write, and only that writer.** `R-A-12` + `R-A-13` at `### 11.2 Run entry phase (v1.17 — normative)`; the §13 `v1.17` row; `R-A-05` ten→eleven; `R-A-10` `S1-22`→`S1-23`; the derivation note (`S1-21`→`S1-20`, value `1.17.0`); the Part A `Component version` cell and its note; `§12`/`§16.12` restatements; Part B §20.1 V2/V5/V6; the `Status` row; `S1-23`; the withdrawal of `1.15.0`; `tests/test_spec_truthup.py` (`range(1,14)`, the register list `+ v1.17`, `AMENDED_BLOCKS += ("### 11.2 …", 2)`); `orchestration/__init__.py` `__version__ = "1.17.0"` | **`spec_specialist`** alone for `spec/`; `developer` for `__init__.py` and the test | `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py`, `orchestration/__init__.py` | `C1` | `architect`, `itso`, `tester`, `dba_dwh_specialist` |
| **C2b** | The reader and the help: `PHASES`/`DEFAULT_PHASE`/`resolve_phase()` in `state.py` with `create()`'s signature unchanged; `--phase` with **no argparse default** on `create`'s three kind parsers and on `start`; the refusal of `start RUN_ID --phase X` **before the `Store` is constructed**; `sandbox.py:213` passing `phase=` explicitly; `views.runs_text` and `views.status_lines` line 1 rendering the labelled token; the five migration assertions, the refusal, the no-artifact check and the reader checks in a **new** `tests/test_orchestration_phase.py`; the `CHANGELOG.md` line | `developer` | `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `orchestration/sandbox.py`, `tests/test_orchestration_phase.py` (new), `CHANGELOG.md` (one line) | `C2a` | `architect`, `dba_dwh_specialist`, `tester`, `product_designer` |
| **C2c** | The re-pin: `PINNED_COMMIT` naming `C2a`'s commit, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, and the ninth locator of `DECLARED_HEADINGS` for `§11.2` | `developer` | `tests/test_spec_blob_pin.py` | `C2a` | `tester`, `itso` |
| **C3** | Documentation closure: the new `docs/tasks/acpgen-v2.3.0-closure.md` (ten sections, §4 `AC-12`), and the in-place corrections — `N-5` release row, `N-6` sentence in the note **and on `docs/monitoring.md`** (the page that documents `list`/`status`), `N-7`'s parent-derived form, `N-8`/`N-10` refutation, `N-11` record table and its authorisation sentence, `IT-3` to one value, `AC-4`/`AC-13` re-priced, `docs/releases/v2.3.0.md`'s "re-pins nothing" replaced, `docs/monitoring.md`'s `list`/`status`/`start` rows, `docs/orchestration.md`'s phase row, `CHANGELOG.md`'s narrative | `documentalist` | `docs/tasks/acpgen-v2.3.0-closure.md` (new), `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/spec-blob-pin.md` (a **new** movement row), `docs/releases/v2.3.0.md`, `docs/monitoring.md`, `docs/orchestration.md`, `CHANGELOG.md` | `C1`, `C2a`, `C2b`, `C2c` | `team_lead`, `itso`, `product_designer`, `analyst` |
| **C4** | Verification at the landing: the suite re-measured on the acceptance host with a clean tree, the skip set asserted by id, every §4 check executed, and the evidence written with command, host, commit and blob | `tester` | evidence only; it may change no rendered string and no module under `acpgen/` or `orchestration/` | `C1`–`C3` | `team_lead` |
| **C5** | **`B-3`: the granted verdict at the new blob** — `itso` re-reads the security clause set and issues `GRANTED` with blob, line count, HEAD, interpreter, platform and umask, or withholds it with named conditions | `itso` | the verdict record inside `docs/tasks/acpgen-v2.3.0.md` (its condition rows only) | `C4`, and **no `spec/` write after it** | `team_lead` |
| **C6** | Release-document finalisation: the verdict recorded, the known-limitations list closed against §6, the note's counts re-derived at its parent | `documentalist` | `docs/releases/v2.3.0.md` | `C5` | `team_lead`, `itso` |

**Waves:** `C1` ∥ (`C2a` may start only after approval) → `C2b` → `C2c` → `C3` → `C4` → `C5` → `C6`. `C1` and `C2a` are disjoint in files and may overlap; `C2b` must not start before `C2a` lands, because the code reads the new norm; `C3` must not start before `C2c`, because the note grades the blob.

**The three commits are forced, not stylistic.** A commit cannot state its own SHA (`S1-20`'s wording), so the pin constants cannot live in `C2a`; and the pin module is **expected red between `C2a` and `C2c`** — that window is declared here so no reviewer reads it as a defect.

**Sequential ownership:** `spec/` — `C2a` only, `spec_specialist` only; `orchestration/state.py`, `__main__.py`, `views.py`, `sandbox.py` — `C2b` only; `tests/test_spec_truthup.py` — `C2a` only; `tests/test_spec_blob_pin.py` — `C2c` only; `tests/test_orchestration_component_version.py` — **nobody** (`TL-3`); `CHANGELOG.md` — `C2b` (one line) then `C3`; `docs/tasks/spec-blob-pin.md` — `C3` only.

## 4. Acceptance checks

Every check states its command and what makes it **red**. "Today" is `f15564a` with the five §1.3 files present.

| Id | Check | Red when | Today |
| --- | --- | --- | --- |
| **AC-1** | Extract the `Constructor:` line under `§16.12` and under `§20.2 V12`; require `==` against `acpgen.gui.CONSTRUCTOR_LINE`, `orchestration.monitoring_gui.CONSTRUCTOR`, and each other | any inequality, or a heading carrying no such line | **red on `monitoring_gui` and on the `==` form** (the current test is `assertIn` over 3079 lines) |
| **AC-2** | Mutate `monitoring_gui.CONSTRUCTOR` to the old literal in a temp copy; a test must fail | the suite stays green | **red** (`grep -rl monitoring_gui tests/*.py` → 0) |
| **AC-3** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` on the acceptance host with `git status --porcelain` empty; the skip set equals the 11 declared ids | any failure, a dirty tree, or a different skip set | green **only** with the five files uncommitted; green **at the landing** once `C1`–`C2c` land |
| **AC-4** | **(re-priced under (A))** the `spec/` path set of `git diff --name-only <base>..HEAD -- spec/` equals exactly `{spec/acpgen_and_monitor.spec}`, and the pin constants of `C2c` name `C2a`'s commit and its blob | zero paths, a second `spec/` path, or constants naming any other commit | **red** (today: 0 paths, `8fc1bd41…`/3079) |
| **AC-5** | `N-5`: the release document's row carries `Scope:`, `Expiry:` and `Reopen trigger:` naming `--pwd`, `-P`, `/password`; the "not a residue … carries no code" sentence is gone | any token missing, or the loose sentence present | **red** (`grep -c 'not a residue'` → 1) |
| **AC-6** | `N-6`: the consequence sentence present in the note **and** on `docs/monitoring.md` | `grep -rn 'prove what ran' docs/` finds only the review record | **red** |
| **AC-7** | `N-7`: `grep -rn 'count e26062a\.\.HEAD' docs/` → 0; every count names its commit and reproduces | a total typed against `HEAD`, or a stated count ≠ `git rev-list --count e26062a..<sha>` | **red** (`…HEAD` → 35; both documents state 30) |
| **AC-8** | `N-11`: every path in `git diff --name-only e26062a..HEAD` is either a v7 §3 owned file or a `C3` record row, and every commit there appears in the note's table, `C2a`/`C2b`/`C2c` graded as one landing | an unnamed path or an ungraded commit | **red** |
| **AC-9** | `IT-3`: exactly one state token in its row, and no bare `open` | two values, or `open` with no owned closing run | **red** |
| **AC-10** | `PH-1` closed by construction: `grep -c '^| v1\.' spec/…` → 11 **and** `grep -c '^| v1\.16' spec/…` → 0 **and** `grep -n '1\.15\.0' spec/…` → 1 line **and** the Part A cell, the §16.12 literal and `orchestration/__init__.py` all read `1.17.0` | a missing register row, a `v1.16` row, a second live `1.15.0`, or three declarations that disagree | **red** (10 rows, 10 `1.15.0`, all three at `1.15.0`) |
| **AC-11** | The migration contract, five assertions: (a) `set_trace_callback` records zero `ALTER TABLE runs` on a second open; (b) the name-keyed `PRAGMA table_info` attribute map is equal on the fresh and the migrated path, with the order difference asserted **on purpose**; (c) `NULL` is refused on both paths; (d) a legacy row reads the resolver's value and renders it through `views.status_lines`; (e) the forced-interleaving double-`ALTER` fails as one `Error: …` / exit 1 with schema and rows intact | a swallowed error, an order-sensitive comparison, a `NULL` accepted, a schema fork, or a traceback | **red** (no test names the migration) |
| **AC-12** | `docs/tasks/acpgen-v2.3.0-closure.md` carries its ten declared sections, and `N-5`, `N-6`, `N-11`, `IT-3` each appear at least once | a missing section or row | **red** (the file does not exist) |
| **AC-13** | `B-3`: a `GRANTED` verdict naming **the shipped** blob, its line count, HEAD, interpreter, platform and umask, with **no `spec/` write after `C2c`** | no `GRANTED` row, a blob that is not the shipped one, or a later `spec/` write | **red** (`grep -rn GRANTED docs/` → 0) |
| **AC-14** | `R-A-12` rendered: `list` and `status` line 1 carry the labelled token `phase <dev\|prod>` in the pinned position, byte-identical to the same tools' MCP output, ASCII, ≤ 80 columns on line 1; `orchestration_show` carries no phase; `monitoring_gui.py` gains no column | a bare value, a glyph, a colour, a token that differs between `dev` and `prod` by anything but the value word, a second surface, or an 81-column line 1 | **red** (no reader exists) |
| **AC-15** | The blob sweep: every `3079` hit in `--include=*.md` is either re-derived at the landing commit or date-stamped with the commit it was measured at; no document asserts the pin is unchanged without naming a commit | a live present-tense claim carrying the stale pair, or a dated record rewritten | **29 hits / 7 files**, 4 of them live |
| **AC-16** | `R-A-13` floor: `grep -rn 'default="dev"\|DEFAULT .dev.' orchestration/*.py` → 0; one no-flag run per entry point (`create vibe`, `create codex`, `create acp`, `start <spec-file>`, `sandbox run`) reads the restrictive phase; `phase='prod'` does not change `run_steps` or `consume_token` outcomes | one permissive default, one entry point that yields a bypass-enabled run, or a phase that gates a step | **red** (4 permissive defaults) |
| **AC-17** | Refusals: `start <existing RUN_ID> --phase X` → exit 2, both argparse stderr lines, run row unchanged, **no `.acp-orchestrator/` created** in an empty workspace; `Store.create(phase='staging')` refuses; a direct `'staging'` write is **not** claimed to be refused (§6 `DB-08`) | acceptance, a created artifact, a traceback, or a claim of at-rest enforcement | **red** (the flag is silently ignored) |
| **AC-18** | Help unification: the `--phase` help paragraph is byte-identical between `create vibe --help` and `start --help`, names the values, the default and the `RUN_ID` restriction; the refusal sentence is a separate `Error: ` message | two help texts, an undisclosed default, or the restriction unstated | **red** (two different strings today) |

**Check budget, not a wish list.** `AC-10`, `AC-14`…`AC-18` are the (A)-specific checks; `AC-1`…`AC-9` and `AC-12`/`AC-13` are v8's, carried with the corrections §0 lists; `AC-11`, `AC-15` are the two seats' measured rewordings.

## 5. Decisions

### 5.1 Recorded from the operator, not re-posed

| Id | Decision | Source |
| --- | --- | --- |
| **D-7** | `PH-1` = **(A) declare**: `v1.17`, Part A component `1.17.0`, §13 row, a normative block, a reader plus help unification, migration tests, the blob moves, the gate re-runs, the verdict is re-issued at the new blob | `auto (operator, PH-1 = A)` — the operator's answer to v8 §5.2 |

### 5.2 Auto-resolved under rule 6, with the rule cited

| Id | Decision | Determining rule |
| --- | --- | --- |
| **D-1** | `N-5` is **registered, never widened** | `architect` ruling under the blob-pin rule and the write budget |
| **D-2** | `IT-3` takes **one** value: re-accepted for `v2.3.0` on `D-5`'s trigger, naming two subjects | most recent statement wins (rule 4) |
| **D-3** | `N-8`/`N-10` are **refuted and recorded**, not fixed | measurement: the blob pin holds at four revisions |
| **D-4** | The constructor line is asserted **by heading equality on both surfaces** | `product_designer` blocking finding (rule 3) |
| **D-5** | The migration debts are **named, not fixed** in this pass | `dba_dwh_specialist` ruling |
| **D-6** | The governance landings are **record rows**; their authorisation is the approval of this plan | `architect` AN-6 |
| **D-8** | Evidence for `B-3` comes from the **worktree only**, never a clone | `tester` measurement |
| **D-9** | The phase renders in `views.runs_text` and `views.status_lines` **only**; no GUI column, no MCP change, no `show` | `analyst` + `architect`: §16.11 pins the Runs-tab column set, and both other surfaces inherit `views` |
| **D-10** | The machine-readable reservation is **out of this landing**: `R-A-13` states the floor and names the reservation as governance, registered as an unmet obligation | `developer` DE-6 + `spec_specialist` SP-10: a promise whose mechanism does not exist must not be declared |
| **D-11** | No `CHECK` constraint is added to `runs.phase`; the domain is enforced at the boundary and §11.2 says so | `dba_dwh_specialist` DBA-5: a fresh-only `CHECK` forks behaviour, and a rebuild collides with two foreign keys |
| **D-12** | `tests/test_orchestration_component_version.py` is **not edited** by the bump | `team_lead` TL-3: the test is numeral-free by construction and must redden on a planted numeral |
| **D-13** | The block's home is `### 11.2` under Part A §11, and `AMENDED_BLOCKS` gains **one** entry while `("## 13. Increments", 1)` **stays 1** | `architect` AR-1 + `spec_specialist` SP-7: a new Part A §20 collides with the bare §20 citations, and putting the block inside §13 would force the cardinality to 2 and a 14th keyword |

### 5.3 The one auto-resolution that needs review — the default value

`architect` pinned the declaration at *"default `dev`"*, which is what ships (`state.py:64,113`, `__main__.py:40,72`). `itso` pinned the contrary as blocking: *"the phase SHALL default to the value that authorises no bypass, and an absent or unset phase MUST NOT be read as `dev`"* — because every permissive default is a state change nobody confirmed, and `sandbox.py:213` passes no phase at all. `developer` recommends the no-bypass value, and `product_designer` independently requires it (with `dev` as the default, no token can separate *"asked for bypass"* from *"said nothing"*).

**Resolved: the restrictive default wins**, recorded `auto (recommended, itso + developer + product_designer)`, with `architect`'s dissent kept in §7 rather than smoothed. The reasons are three, and none is a preference:

1. An active rule decides it — `agents/team_lead.md` rule 2 and rule 9 ("speed never overrides security") plus §10 item 2's explicit-confirmation requirement: a default that enables a bypass is a state change nobody confirmed.
2. Three seats endorse the same option and one seat asserts a fact about the shipped code, not a norm. `architect`'s pin describes today; it does not argue that today is right.
3. The alternative needs a provenance column to be honest (`product_designer` PD-3), which is a second schema change inside a closure pass.

**What the resolution changes, exactly:** the fresh `CREATE TABLE` default and the `ALTER TABLE` default become the restrictive value, the two argparse defaults disappear (the resolver supplies the value), `sandbox.py` passes `phase="dev"` **explicitly** so that a sandbox run's bypass is a choice instead of a silence, and `agents/team_lead.md` rule 8's sentence "default `dev`" is corrected by the `team_lead` in the same task — the spec does not edit a role profile, and the profile does not overrule the spec.

**Priced alternative, if the operator intended the shipped `dev` default to be declared as-is:** `R-A-13` is reworded to state `dev` as the default and the four permissive sites stay; then `PD-3`'s "`(default)`" marker requires the provenance column, or the false claim that a backfilled value records a choice stands in the record. This plan does not choose that, and approval of this plan adopts the restrictive default.

### 5.4 The gate, and what the verdict must carry

Procedure, owned by `spec_specialist`:

1. **Before the write:** record `git rev-parse HEAD`, and `sha256sum` / `wc -l` over `git show <rev>:spec/acpgen_and_monitor.spec` → today `f15564a`, `8fc1bd41…`, 3079, and "blob differs from the previous pin: **no**".
2. **The write (`C2a`):** the enumerated set of §3 only.
3. **After the write:** the same three values measured on the written text, plus "differs: **yes**", and the verdict — complete, unambiguous, consistent, `v1.16` still absent from §13, the two count sentences agreeing with their own `grep`, and the derivation `1.15.0` → `1.17.0` under the coupling rule.
4. **The verdict is issued at the new blob**, recorded in the task note and in the run state; every citation in flight is re-anchored by heading, not by line.
5. **`C5` re-issues the ITSO verdict at the same blob** — because a verdict cites a blob, independently of whether the write touches the security clause set (`AN-7` corrects v8's over-statement of that ground).

## 6. Blocked items, named debts, and what is not claimed

| Code | Item | Disposition here |
| --- | --- | --- |
| `B-3` | granted verdict | **open** until `C5`; a review act, not an implement act |
| `IT-3` | the at-rest permission control, two subjects | re-accepted for `v2.3.0` with `D-5`'s trigger (`D-2`) |
| `BLK-POSIX-FIXTURE` | the fixture's missing `chmod 0600` and the `achat` permission verdict | unchanged; not fixed here |
| `DB-02` | the migration's check-then-act sits outside a transaction; a forced interleaving raises `duplicate column name: phase`, surfaced as one `Error: ` / exit 1 | **named debt**, mitigation: one writer at a time; cost measured as one failed invocation, not an integrity event |
| `DB-03` | a fresh and a migrated database hold different column **order** | inert while every `runs` insert names its columns; asserted as a **name set**, with the order difference asserted on purpose |
| `DB-04` | migrations are presence-inferred; no `PRAGMA user_version` | **named debt**: a column ahead of the code is undetectable |
| `DB-05` | `phase` is write-only | **half-closed** by `C2b`'s reader; the visibility half lands, the provenance half does not |
| `DB-06` | the console registry's at-rest effect is asserted on no host | second subject of `IT-3` |
| `DB-07` | a run migrated **before** this landing reads the old backfill value, indistinguishable from a choice | **named debt**, reopen trigger: the provenance column, or a first operator report; the note states it in one sentence |
| `DB-08` | the domain is unenforced at rest: a direct `UPDATE` flips the value, and `'staging'` is accepted by sqlite | **named debt**, reopen trigger: the schema-versioning landing (`DB-04`); `R-A-12` claims boundary enforcement only |
| `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, `NT-PARTA-SUITE`/`-PRESENT`/`-GUARD`, `BLK-TTY-INTERACTIVE`/`NT-TTY-SELECT` | unchanged | untouched by this pass |

**Never claimed** in this plan or any note it produces: that the suite is green at `HEAD` (it is green only with five uncommitted files); that `N-5` is fixed or closed; that the phase **gates** anything (it is recorded and rendered, nothing more); that the phase is enforced at rest; that a bypass leaves a machine-readable record; that a backfilled value records a choice; that the constructor line is covered for `monitoring_gui` before `C1`; that any count is true without its command and commit; that `B-3` is satisfied before `C5`; that Part B is improved by being untouched; that WCAG conformance is demonstrated by a checklist; that a clone's figures are evidence.

## 7. How the Project Lead reconciled the consultations

- **The operator's answer settled the disposition and opened nothing new, but four seats then found the priced increment insufficient.** `itso`, `developer`, `product_designer` and `spec_specialist` each measured that *declaring* the field as v8 priced it would declare a review-relaxation the text cannot police, a default that authorises bypass, a reader that does not exist and an identifier budget that is exactly full. The plan therefore prices **two requirements and three commits**, not one block and one commit.
- **One genuine conflict, decided rather than smoothed.** `architect` pinned `default dev`; `itso` pinned the restrictive default as blocking; `developer` and `product_designer` endorsed the restrictive value from opposite ends (implementability, honesty of the rendering). §5.3 decides it with the rule cited and keeps `architect`'s dissent visible. The `architect`'s placement, identifier and commit-ordering rulings are adopted unchanged.
- **A tester and a spec_specialist disagreed about one numeral, and the spec_specialist won on evidence.** `tester` would raise `AMENDED_BLOCKS`'s `("## 13. Increments", 1)` to 2; `spec_specialist` showed that placing the block at `§11.2` keeps §13 at one requirement and adds a new entry instead, avoiding a 14th keyword. `D-13`.
- **v8 was wrong in five places, and this revision says so instead of quietly fixing them** (§0 item 5): the `S1-21`/`S1-20` citation, the identity of the immovable `1.15.0` quotation, the agreement test's editability, `AC-4`'s zero-path green, and the register cardinality.
- **A premise in the brief was inverted, and two seats caught it independently** (`architect` AR-3, `tester` TE-8): `S1-02`'s immovable quotation is `1.11.0`; `spec:2883`'s `1.15.0` is a forward statement that goes stale and must be re-pointed to `S1-23`.
- **The documentation seat refused to publish ahead of the decision.** `documentalist` withholds approval until the default is recorded and `C2c` lands, because `CHANGELOG.md:122` already publishes the capability and `docs/releases/v2.3.0.md:284` claims the pin did not move. `C3` is sequenced after `C2c` for that reason.
- **A tool limit was reported, not hidden.** `developer` could not execute the suite (interpreter calls denied in its session) and said so rather than claiming green; the primary thread re-measured it (§1.1). No claim in this plan rests on an unexecuted run.
- **No seat was unavailable**, and no finding was waived. One role's seat is *not* a no-impact record: all ten had impact, and `spec_specialist`'s v8 non-consultation is void.

## 8. Role register

| Role | Contribution this phase | Material findings |
| --- | --- | --- |
| `team_lead` | Assignment matrix for the replan; the wave table with two rule-11 gate insertions; the before/after pin block; the rule-6 pre-check and approval boundary | The spec writer must be the `spec_specialist` (v8 gave `spec/` to the `developer`); the agreement test must stay byte-identical; the `1.15.0` ledger has **two** historical hits, not one; `R-A-10`'s range check is asserted by nothing; `AC-4` is red by construction under (A) |
| `analyst` | Requirement trace for the declared field; the surface set; coverage of the five C1 files and the open rows after the decision | The "legacy default vs choice" outcome is unreachable by a read path; rule 8 has no orchestrator-visible effect; `sandbox.py` silently takes the default; `show` and the Runs-tab column must stay out |
| `architect` | The block's home (`§11.2`) with its rejected alternatives; the 15-site single-commit set; the reader shape; the shared help constant; the pin ordering; the declared red window | `--phase` is silently ignored on `start RUN_ID`; the derivation note mis-cites `S1-21`; §16.11 pins the Runs-tab columns; `request_hash` is the undeclared precedent for the next column |
| `spec_specialist` | The gate procedure and the verdict's content; the write set; the two-requirement split; the conflict order applied | The keyword/check/id budget is exactly full (11/11/11), so one block carrying two `SHALL`s reddens the parity; one quotation of `1.15.0` survives; the new heading must not begin with a declared prefix; §13 stays one requirement |
| `dba_dwh_specialist` | The measured migration contract, replayed read-only: order fork only, no attribute divergence, zero re-`ALTER`, `NULL` refused, junk accepted at rest | `AC-11`'s second-open assertion passes by construction; the backfill value asserts a choice nobody made (`DB-07`); a `CHECK` cannot be added without forking behaviour (`DB-08`); `DB-02` costs one invocation, not integrity |
| `itso` | The re-pin row and what the write voids; the bypass floor; who may set the phase and what may change it | Every default is the permissive value; the bound lives only in a role profile; the reservation rule 8 promises has no mechanism; `start --phase` is ignored; the new clause must join the pin's locator set |
| `developer` | The code half, priced at ~45 production lines across four files; the resolver design that keeps `create()`'s signature stable; the refusal placement; the commit order | `sandbox.py` is a missing edit site; `default=None` cannot reach storage; the refusal must precede `Store` or it creates state; the phase tests must not land in a C1-owned file; a reservation needs ~120 lines it will not get |
| `tester` | The check list with red conditions; the migration assertions; the skip set by id; the commit ordering the pin forces | The `S1` range check has no runner; the block cannot land without reddening the truth-up module; the blob sweep is 29 hits in 7 files; `AC-11`'s "no re-ALTER" is not red-able as worded |
| `documentalist` | The per-file documentation table (created vs edited), the reader page `docs/monitoring.md`, the blob-sweep rule, the N-11 grading of the new landing | A doc set that names a file which does not exist; `AC-4`/`AC-13` voided and unre-priced; "the closure pass re-pins nothing" is now false; the landing total is 35, not the 30 both documents state |
| `product_designer` | **Design impact present**: the rendered token's exact form and position, the disclosure sentence in cause/effect/loss/action form, the refusal message, the evidence set at several widths | A bare fourth value is unidentifiable; a consequence phrase in bytes that reach MCP clients is a claim, not help; a backfilled default rendered as a choice is a false claim; `start RUN_ID --phase` is accepted and dropped; the default decides whether the reader can be honest |

## 9. Gaps and governance notes

- **The branch is red as committed.** Until `C1` lands, "suite green" is true only of a working tree carrying five uncommitted files; any statement about `f15564a` alone must say so.
- **The write budget is one landing.** `spec/` moves once, in `C2a`, inside the enumerated set; a second write voids `C5` and re-runs the gate.
- **Two governance landings are outside plan ownership** (`agents/` text and the undeclared code): recorded per commit, authorised by the approval of this plan. Rule 8's "default `dev`" sentence is corrected in the same task by the `team_lead`, and this plan is where that is authorised.
- **Counting discipline:** every numeral carries its command, host and commit; a total is derived at a named commit, never typed against `HEAD`; no `BLK-*`/`NT-*` code is joined with "passed".
- **Hygiene before every commit:** path-scoped commits only, `git status --porcelain` read before and after, nothing staged.
- **The blob is the unit of truth:** `8fc1bd41…` / 3079 today; after `C2a` it is whatever that commit carries, and every check that names it moves with it.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `C1`; `C2a` (the one `spec/` write, inside the enumerated set), `C2b`, `C2c`; `C3`, `C4`, `C5`, `C6`; the restrictive default of §5.3 with rule 8's sentence corrected by the `team_lead`; the registration of `N-5` rather than its widening; `IT-3`'s single value; the refutation of `N-8`/`N-10`; the debts `DB-02`…`DB-08` as named debt; the per-commit record of the governance landings; read-only review continuing; previews shared as they land.
- **Not authorised:** default-branch integration; the `v2.3.0` branch or tag; any security exception; any `spec/` write outside the enumerated set; a second component bump; a GUI column or MCP field for the phase; a reservation table; a `CHECK` constraint; the edit of the component-agreement test; `N-5`'s widening; any fix for the POSIX fixture or the `achat` permission verdict; the Part A §12 suite; the `acpgen2` direction; any revert or force-push of a published commit; any Part B artifact change; any claim that a blocked item is satisfied.
- **Approval binds to a blob and to one disposition.** (A) is the disposition; if the operator overturns §5.3's default, `C2a`'s block and `C2b`'s resolver are re-scoped and re-reviewed before they run, and the priced alternative in §5.3 is what the revised plan must carry.
