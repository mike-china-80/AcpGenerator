# Proposed plan — `v2.3.0` closure pass (revision v10)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v10 — awaiting the operator's approval. Two questions are open** (§5.3 `Q1`, §5.5 `Q2`); v9's single question is answered (`PH-1` = **(A) declare**) and is not re-posed. **Nothing here is authorised or started.** |
| Request | `spec/acpgen_and_monitor.spec`, release `v2.3.0` (the spec is the request and defines its scope). Baseline pin: **`authority@8fc1bd41` = 3079 lines**, `sha256` `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, measured at `f15564a` and again at `579dff4`; `git diff --name-only f15564a..579dff4 -- spec/` → empty. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `git rev-parse --short HEAD` → **`579dff4`** (v9's own commit; `f15564a` is its parent). `git status --porcelain` → exactly **five** modified paths (§1.3); nothing staged. |
| Predecessor | **v9** (this file, previous revision). v10 keeps v9's disposition, scope, task set and check ids, and corrects **eleven** of its statements and **nine** of its acceptance checks (§0). Every v9 row survives with its numerals re-measured at `579dff4`. |
| Prepared by | Primary thread, dispatching one read-only generic child per role, each given its role id, the worktree, the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` first. This revision is the **plan-review** pass: v9's recorded ten-seat input is reused, and targeted follow-up ran in **two waves** — wave 1 `team_lead`, `spec_specialist`, `tester`, `itso`; wave 2, focused by wave 1, `product_designer`, `dba_dwh_specialist`, `developer`, `documentalist`. **Ten seats consulted over the attempt; none unavailable; none a no-impact record.** |
| Gate | `spec_specialist` is consulted and its arithmetic is re-derived here. The write is `C2a`; the verdict is issued **at the new blob**, and the ITSO verdict is re-issued there (`C5`). The two rule-11 gate nodes now have their own rows (`C2d`, `C5a`), because §8 promised them and v9's wave table carried none (§0 item 9). |
| Decisions | **`PH-1` = (A) recorded, not re-posed.** Two new decisions need the operator: `Q1` (the default's mechanism, §5.3) and `Q2` (the sandbox/MCP phase operand, §5.5). Both arise from measurement this pass, not from a preference. |
| Counting rule | Every numeral carries its command, host and commit, or is marked *claimed by <role>*. A derived total is never typed against `HEAD`; a self-referential count is emitted only as `N at <rev>`. §4 `AC-7`, `AC-15`. |

## 0. Revision history

- **v10 (this document)** — the plan-review pass. v9's disposition, scope and task set stand; what changes is what the review measured. Eleven corrections:
  1. **`AC-1` was unsatisfiable** and said so to nobody: `acpgen/gui.py:55` holds the labelled line (`"Constructor: FPS Mobility and Transports - DBBI"`), `orchestration/monitoring_gui.py:18` holds the bare name and composes the label at `:30`. Equality is now asserted against the **composed** `about_text` line, the labelled literal, and a block-scoped extraction with a match count of one (`D-14`).
  2. **The migration would have relabelled history.** v9 said the `ALTER TABLE` default becomes the restrictive value; measured, `ADD COLUMN … DEFAULT 'prod'` **backfills every existing row**, so every run created before the landing would render as bypass-free. The `ALTER` literal now stays `'dev'` — the value those runs actually had — the `CREATE` default and the code default carry the norm, and the fork is a named debt (`DB-09`, §5.3, `D-24`).
  3. **A fifth permissive default was invisible to the check that forbids it**: `state.py:124` `def create(self, kind, request, steps, phase="dev")`. `AC-16`'s grep counts four sites and cannot see it; `C2b` keeps arity and keyword names but the default becomes `None` (§3, `D-15`).
  4. **A sixth creation path exists**: `orchestration_sandbox_run` (`mcp.py:61` → `:219-221` → `sandbox.py:213`), with no `--phase` and no operand. It is either given one or takes the restrictive value; `Q2` asks which (§5.5).
  5. **The reader can be fed a value it never expected.** `phase` is already in the GUI snapshot (`monitor.py:329` over `state.py:148` `SELECT * FROM runs`) — v9's §1.4 said "no snapshot field" — and a stored value outside `{dev, prod}` is accepted at rest, so the renderer must map it through the closed set and never echo it: a value carrying a newline forges a run line in CLI and MCP output (`D-16`).
  6. **Nine checks were not executable as worded** (`AC-1`, `AC-4`, `AC-5`, `AC-6`, `AC-7`, `AC-10`, `AC-11`, `AC-13`, `AC-15`, `AC-17`, `AC-18`): each now carries the command that was actually run, and the three that were green by construction or unfalsifiable are reworded to a positive control (`AC-11`).
  7. **Three numerals were self-referential**: the blob sweep is **31 hits / 7 files at `579dff4`** (29 at `f15564a`), the landing count is **36** (35 at `f15564a`), and `1.15.0` has **two** survivors (`S1-22`'s dated record and the new withdrawal clause), not one. This is the defect `N-7` names, reproduced inside the plan that names it (§1.1, `AC-15`).
  8. **`R-A-10`'s `*Check:*` sentence asserts something no module does**: `spec:2869` claims `tests/test_spec_truthup.py` requires `S1-01`…`S1-22` "strictly increasing"; `grep -rn 'strictly increasing' tests/*.py` → 0. `C2a` would have renumbered the sentence and left it false at the very blob the gate blesses, so the assertion now lands in the same write (§3, `AC-19`, `D-17`).
  9. **The wave table carried no gate node** although §8 claimed two. `C2d` and `C5a` are now rows, and `C2c` lands **before** `C2b` so the pin test is not red across a code landing (`D-18`).
  10. **Three governance landings, not two**: `agents/product_designer.md` (in `C1`, already modified), the undeclared code (recorded), and `agents/team_lead.md:63`'s "default `dev`" sentence, which now has its own row (`C7`) and its own approval sentence (§9).
  11. **The designer's contribution was under-stated in scope and over-stated in delivery**: six render paths and two About surfaces change bytes with no GUI or MCP edit, and v9 carried none of the three strings the seat requires. The three strings are now pinned verbatim (§5.4, `D-16`, `D-19`, `D-20`).
- **v9** — the plan for the closure pass with `PH-1` = (A). Retained as history for its measurements, its five self-corrections and its priced alternative.
- **v8** — the plan as `PH-1` asked the question. Retained for its two priced dispositions.
- **v7** (`docs/plans/acpgen-and-monitor-plan.md`) — the landed pass, retained unedited as the record.
- **v6 and earlier** — superseded; their line numbers and hashes are not citable.

## 1. Baseline, measured at `579dff4`

### 1.1 The tree

| Run | Source | Result |
| --- | --- | --- |
| acceptance (working tree, 2026-12-06, primary thread twice) | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | **Ran 1342 tests, OK (skipped=11)**, 58.1 s and 61.1 s on two runs, exit 0, win64 CPython 3.14.7 / sqlite 3.50.4 |
| committed tree `f15564a` | same command with the five §1.3 files reverted | **red on one test** (`tests/test_acpgen_gui.py::PageStructureTests::test_the_constructor_line_is_byte_identical_to_the_authority`), as v8 recorded at `064e2bb` |
| **off the acceptance host** (`/home/mike/venvs/AcpGenrator/bin/python3`, Linux) | same command | `Ran 510 tests … FAILED (failures=7, errors=45)`, `ModuleNotFoundError: No module named 'achat'` collection shims — **an interpreter/OS mismatch, never a verdict** (`D-22`) |

The five uncommitted files are the fix (`C1`), not cosmetics: they repair that one red and add five tests. "Suite green" is true of the **working tree only** until `C1` lands, and no statement in this plan or any note it produces may say otherwise.

**Skip composition, by id** (11, from `unittest.TestLoader().discover(...)` with `verbosity=0`): 6 × PTY (`test_achat_confirm` ×5, `test_achat_token_surface` ×1) and 5 × WIN32 (`test_achat_state.PermissionTests` ×4, `test_achat_exitcodes.UnreadableStoreTests` ×1); the decorator count matches `grep -rn 'skipIf(PTY_SKIP' tests/ | wc -l` → 6 and `grep -rn 'skipIf(WIN32' tests/ | wc -l` → 5. `-v` cannot produce the ids (one skip is reported under its docstring), so the loader snippet is the command: it is written out in §4 `AC-3`.

**A clone is not an equivalent measurement** and is not used for evidence: a clone degrades four checks to skips (both blob-pin `git show` reads, the §12 numeral check, the state-database ignore check), moving `skipped=` from 11 to 15 (`tester`, v8; `D-8`). The measurement is also **host-bound** — `D-8` reads "worktree **and acceptance host**" after this pass.

### 1.2 What the review left open

| Row | State at `579dff4` | Evidence |
| --- | --- | --- |
| `B-1` advisory record | **closed** at `dea977e` | `docs/dependency-advisories.md` carries NVD/CVE and EPSS rows with feed and UTC stamp; no lock carries `--extra-index-url` |
| `B-2` redaction residues | **closed by code, not by acceptance** | both residues closed in `orchestration/transcripts.py`, verified by `itso` on the module's entry points |
| `B-3` granted verdict | **open**, blocked behind `C5` | `git grep -n 'GRANTED' 579dff4 -- docs/tasks docs/releases \| grep -v WITHHELD` → 0 |
| `C9`, `C12`/`IT-10`, `IT-11` | **open** with `B-3` | note `## Condition closure` rows |
| `IT-3` | **open**, one state token, trigger named | `docs/tasks/acpgen-v2.3.0.md:944` reads `**open** — closes with the first POSIX run asserting PERMISSIONS_ENFORCED`; v9's "owned by no row" is **withdrawn** — the row names its trigger |
| `N-1`…`N-4`, `N-9` | **closed** | `N-4` and `N-9` land in the five uncommitted files |
| `N-5`, `N-6`, `N-7`, `N-11` | **open** | §4 `AC-5`…`AC-9` |
| `N-8`, `N-10` | **refuted, not fixed** | blob `8fc1bd41…` / 3079 verified at four revisions, so both pin statements are true |

### 1.3 The five uncommitted files, classified

| File | What it changes | Source |
| --- | --- | --- |
| `acpgen/gui.py:55` | `CONSTRUCTOR_LINE` → the FPS line (labelled) | **request** (Part B §20.2 V12, byte-identical) |
| `orchestration/monitoring_gui.py:18` | `CONSTRUCTOR` → the FPS line (bare; `about_text` composes the label at `:30`) | **request** (Part A §16.12) |
| `tests/test_orchestration_redaction.py` | mutant-copy control | **review** `N-4` |
| `tests/test_orchestration_sandbox.py` | containment refusals | **review** `N-9` |
| `agents/product_designer.md` | principle 9: every screen size | **operator-authorised governance** |

### 1.4 `PH-1` — answered, and what the field is today

**The operator answered (A) declare**, in these words: *"new identifier `v1.17`, Part A component `1.17.0`, section 13 row, a normative block, a reader plus help-text unification, migration tests; the spec blob moves, so the spec gate re-runs and the ITSO verdict is re-issued at the new blob."* Recorded `auto (operator, PH-1 = A)`; not re-posed.

Measured state of the capability the declaration must describe:

| Measurement | Result |
| --- | --- |
| `grep -c -- '--phase' spec/acpgen_and_monitor.spec` | **0** — the authority declares no run phase |
| `grep -rc -- '--phase' tests/` | **0** — no test names the flag |
| `--phase` argparse actions | **4** — three `create` kinds (`__main__.py:38-41`) and `start` (`:72`) |
| `grep -rn '\.create(' orchestration/*.py` | **5** call sites: `__main__.py:477,501,503` (all pass `phase=`), `sandbox.py:213` (passes none), `mcp.py:219-221` via `orchestration_sandbox_run` (passes none) |
| permissive defaults | **5**: `__main__.py:40`, `__main__.py:72`, `state.py:64`, `state.py:113`, and **`state.py:124`** `phase="dev"` — which `AC-16`'s grep pattern cannot see |
| readers of the column | **the renderers only**: `views.runs_text` and `views.status_lines` print no phase today; the value already reaches the GUI **snapshot** through `monitor.py:329` over `state.py:148` (`SELECT * FROM runs`) — v9's "no snapshot field" is withdrawn (`D-16`) |
| `agents/team_lead.md` rule 8 | depends on the field, promises a reservation record, and states "default `dev`" (`:63`); `grep -rn 'reservation' orchestration/*.py` → 0 |

It breaches `R-A-05`, the Part A coupling rule and the `T1b-3` agreement test's reach. **A reservation is not admissible** — `R-A-05` has no waiver clause. Hence (A).

### 1.5 The declaration's own budget, measured (both sides of the write)

| Measurement | Command | At `579dff4` | After the declaration |
| --- | --- | --- | --- |
| register rows | `grep -c '^| v1\.' spec/…` | **10** | **11** — one `v1.17` row; `v1.16` **must stay absent** from §13 (`grep -c '^| v1\.16'` → 0) |
| requirement ids | `grep -cE '^\*\*R-A-[0-9][0-9] \(' spec/…` | **11** | **13** (`R-A-12`, `R-A-13`) |
| RFC-2119 keywords | `grep -oE 'MUST NOT\|SHALL NOT\|SHOULD NOT\|MUST\|SHALL\|SHOULD\|MAY' spec/… \| wc -l` | **11** | **13** |
| check markers | `grep -o '\*Check:\*' spec/… \| wc -l` (**occurrences**, not lines) | **11** | **13** |
| `1.15.0` occurrences | `grep -n '1\.15\.0' spec/…` | **10** lines: 58, 63, 69, 988, 1683, 2746, 2779, 2786, 2883, 3033 | **2** — the new withdrawal clause and `S1-22`'s dated record at `:3033`, which `R-A-10` protects and no landing rewrites (`D-21`) |
| blob-sweep hits | `git grep -o '3079' 579dff4 -- '*.md' \| wc -l` | **31** in **7** files; **23 in 6** excluding `docs/plans/`; **29** at `f15564a` | live claims re-derived at the landing commit, dated records untouched (§4 `AC-15`) |
| `S1` range | `grep -oE 'S1-[0-9][0-9]' spec/… \| sort -u` | `S1-01`…`S1-22`, asserted by **no module** (`grep -rn 'strictly increasing' tests/*.py` → 0) | `S1-01`…`S1-23`, **asserted** (`C2a`, `AC-19`) |

**Migration facts**, replayed read-only on win64 CPython 3.14.7 / sqlite 3.50.4, on `:memory:` and temp files:

| Probe | Fresh (A) | Legacy, column absent (B) | Legacy, column present (C) |
| --- | --- | --- | --- |
| column order | `id, kind, request, created, paused, phase, request_hash` | `… paused, request_hash, phase` | unchanged by the landing |
| `phase` attributes | `TEXT`, `notnull=1`, default `'dev'` | same after `ADD COLUMN` | `TEXT`, `notnull=1`, `'dev'` — **untouched, no `ALTER COLUMN` in sqlite** |
| second open, traced | zero `ALTER TABLE runs` statements | zero | zero |
| legacy row after migration | — | reads the `ADD COLUMN` default (**backfilled**) | keeps its stored value |
| phase `'staging'` written directly | **accepted at rest** — no `CHECK` anywhere | accepted | accepted |
| `Store.create(phase='staging')` | `WorkflowError: Unknown phase 'staging' (expected 'dev' or 'prod').` | — | — |

**The backfill is the load-bearing fact this revision adds.** `git tag --list | wc -l` → 0 and `git log -S"phase TEXT NOT NULL DEFAULT 'dev'"` → `290df3d` only, so no release ever shipped the column; the affected population is "builds from `290df3d`", not "a release" (`dba`). v9 recorded the migrated row as `'dev'` and then moved the `ALTER` default to the restrictive value — which would have relabelled every one of those rows as a choice nobody made. §5.3 states the corrected mechanism.

### 1.6 Condition state

19 of the review's 24 condition rows are closed with evidence. Open: **`C9`, `C12`/`IT-10`, `IT-11`** (all four by `B-3`) and **`IT-3`**, which carries one state token and names its own closing run (`D-2`).

## 2. Scope

**In scope** — each item is the operator's answer, an open review row, a measured defect, the work `B-3` needs, or a correction this review measured:

1. **Land the residue** (§1.3) as one commit — `C1` — with the assertions the design and verification seats require: the constructor line asserted **by heading equality on both surfaces against the composed line**, and a test that reaches `monitoring_gui.about_text` (§4 `AC-1`, `AC-2`).
2. **Declare the run-entry phase** — `C2a`: `R-A-12` and `R-A-13` at Part A `§11.2`, the register row, the two count sentences, the derivation note, the `Status` row, `S1-23`, the three declarations moved together, the withdrawal of `1.15.0`, and the `S1` range assertion `R-A-10`'s check already claims.
3. **Read the field** — `C2b`: one resolver, one help constant, one renderer mapping, one refusal, the five creation sites, and the migration and behaviour tests.
4. **Re-pin** — `C2c`: `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, the ninth locator, measured at `C2a`'s commit.
5. **The two rule-11 gate nodes** — `C2d`, `C5a`: one row each, owner `spec_specialist`, because a gate a plan promises and a wave table omits is a gate that does not run.
6. **`N-5`** — register the flag-spelling scope in the **release document** with scope, expiry and reopen trigger; no code change and no widening (`D-1`).
7. **`N-6`** — the consequence sentence: the positional rule is wider than the norm's exemplars.
8. **`N-7`** — replace the typed self-referential total with a parent-derived command form, in both documents.
9. **`N-8`/`N-10`** — record the refutation with the four-revision equality measurement.
10. **`N-11`** — a per-commit record table for every landing no plan row owns, graded by kind, with the operator's authorisation sought at approval (`D-6`).
11. **`IT-3`** — one value: re-accepted for `v2.3.0` with the trigger its own row names (`D-2`).
12. **The Project Lead's profile** — `C7`: `agents/team_lead.md` rule 8's "default `dev`" sentence, and the reservation sentence, corrected in the same window as the norm (`D-23`).
13. **Documentation, then verification, then the verdict** — a new closure note, in-place corrections, a re-measured suite, and a **granted** `itso` verdict at the shipped blob, whose §1 consultation is re-affirmed at that commit (`C5`).

**Out of scope, as decisions rather than omissions:**

- **Any `spec/` write outside `C2a`'s enumerated set** (§3). One landing, one blob, one gate verdict.
- **A phase column in the GUI Runs tab** — §16.11 pins that column set. The GUI **status pane** however changes by inheritance through `views.status_lines` (`monitor.py:335` → `monitoring_gui.py:442`); v9's "no GUI change" is corrected rather than kept (`D-9`).
- **A reservation table, verb or MCP tool beyond the operand of `Q2`** — `R-A-13` states the floor and the fail-closed precondition; the machine-readable reservation is registered as an unmet obligation with an owner and a reopen trigger (`D-10`).
- **A `CHECK` constraint on `runs.phase`** — and the ground is corrected: `ALTER TABLE … ADD CONSTRAINT` is refused by sqlite, but `ADD COLUMN … CHECK` **is accepted** and would enforce on populations A and B while population C keeps its old literal — a 2-of-3 fork that widens the very divergence `DB-09` names; a rebuild collides with `steps.run_id` and `run_env.run_id` (`D-11`, `DB-08`).
- **`N-5`'s widening, the POSIX fixture, the `achat` permission verdict, the Part A §12 suite, the `acpgen2` direction, `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, and any revert, rebase or force-push of a published commit.**
- **Any Part B data-vault artifact**: the diff touches no golden, no DDL, no load SQL and no DV rule; Part B moves only where it quotes the Part A component cell (§20.1 V2/V5/V6).

## 3. Task order and ownership

One writer per file per commit. `CHANGELOG.md` is written **twice** — one line in `C2b`, the narrative in `C3` — and `docs/releases/v2.3.0.md` **not before `C5`**'s verdict.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **C1** | Land the residue and close the two assertion gaps: the five §1.3 files; a new `tests/test_orchestration_monitoring_gui.py` carrying the **four** constructor assertions of `D-14` and the Tk-free `about_text` check; `tests/test_acpgen_gui.py` keeps only its own `count("Constructor:") == 1` guard | `developer` | `acpgen/gui.py`, `orchestration/monitoring_gui.py`, `tests/test_acpgen_gui.py`, `tests/test_orchestration_monitoring_gui.py` (new), `tests/test_orchestration_redaction.py`, `tests/test_orchestration_sandbox.py`, `agents/product_designer.md` | — | `product_designer`, `tester`, `itso` |
| **C2a** | **The spec write, and only that writer.** `R-A-12` + `R-A-13` at `### 11.2 Run entry phase (v1.17 — normative)`; the §13 `v1.17` row **with its status text stated verbatim in this row** (`D-17`); `R-A-05` ten→eleven; `R-A-10` `S1-22`→`S1-23`; the derivation note (`S1-21`→`S1-20`, value `1.17.0`); the Part A `Component version` cell and its note; `§12`/`§16.12` restatements that leave the commit-pinned `101` numeral alone; Part B §20.1 V2/V5/V6; the `Status` row **preserving the literals `v1.14` and `v1.15`**; `S1-23`; the withdrawal of `1.15.0`; the nine-site rewrite ledger of §1.5; `tests/test_spec_truthup.py` (`range(1,14)`, the register list `+ v1.17`, `AMENDED_BLOCKS += ("### 11.2 …", 2)`, the new `S1`-range assertion); `orchestration/__init__.py` `__version__ = "1.17.0"`; and its own before/after pin row in `docs/tasks/spec-blob-pin.md` | **`spec_specialist`** alone for `spec/` and `tests/test_spec_truthup.py`; `developer` for `__init__.py` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_truthup.py`, `orchestration/__init__.py`, `docs/tasks/spec-blob-pin.md` (one movement row) | `C1` | `architect`, `itso`, `tester`, `dba_dwh_specialist` |
| **C2d** | **The rule-11 gate at the new blob**: record `git rev-parse HEAD`, `sha256sum` and `wc -l` over `git show <rev>:spec/acpgen_and_monitor.spec` **and** `…:spec/monitoring.spec`, "differs: **yes**", and the verdict (complete, unambiguous, consistent, `v1.16` absent from §13, the count sentences agreeing with their own `grep`, the derivation `1.15.0` → `1.17.0`) | `spec_specialist` | the verdict record in the run state and `docs/tasks/spec-blob-pin.md` | `C2a` | `team_lead`, `itso` |
| **C2c** | The re-pin: `PINNED_COMMIT` naming `C2a`'s commit, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, and the **ninth** locator of `DECLARED_HEADINGS` for `§11.2`, appended (index 9 — an insertion in Part-A order would move locator 4 and falsify three dated rows) | `developer` | `tests/test_spec_blob_pin.py` | `C2a`, `C2d` | `tester`, `itso` |
| **C2b** | The reader, the help and the refusal, per §3.1 and the pinned strings of §5.4: `PHASES`/`DEFAULT_PHASE`/`resolve_phase()`/`phase_label()` in `state.py`; `create()` **arity and keyword names unchanged, its default `None`**; `--phase` with **no argparse default** on the four actions; `PHASE_HELP` as one constant; the refusal at `__main__.py:467` (after the `AGENTS.md` guard at `:433`, before `Store` at `:468`); `sandbox.py:213` and the `orchestration_sandbox_run` path per `Q2`; `views.runs_text` and `views.status_lines` line 1 rendering the mapped token; the five migration assertions, the refusal, the no-artifact check and the reader checks in a **new** `tests/test_orchestration_phase.py` | `developer` | `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `orchestration/sandbox.py`, `orchestration/mcp.py` (only if `Q2` = operand), `tests/test_orchestration_phase.py` (new), `CHANGELOG.md` (one line) | `C2a`, `C2c` | `architect`, `itso`, `dba_dwh_specialist`, `tester`, `product_designer` |
| **C3** | Documentation closure: the new `docs/tasks/acpgen-v2.3.0-closure.md` (the ten sections listed in `AC-12`), and the in-place corrections — `N-5` release row, `N-6` sentence in the note **and on `docs/monitoring.md`**, `N-7`'s parent-derived form, `N-8`/`N-10` refutation, `N-11` record table and its authorisation sentence, `IT-3` to one value, `AC-4`/`AC-13` re-priced, `docs/releases/v2.3.0.md`'s "re-pins nothing", the ordinal claims already wrong (§8 `AC-15`), `docs/monitoring.md`'s `list`/`create`/`status`/`start` rows, a **new** bullet in `docs/orchestration.md`, `CHANGELOG.md:122`'s "`dev` by default", the `CHANGELOG.md` narrative, and a **banner-only** correction notice in `docs/tasks/transcript-reader-redaction.md` | `documentalist` | `docs/tasks/acpgen-v2.3.0-closure.md` (new), `docs/tasks/acpgen-v2.3.0.md`, `docs/tasks/spec-blob-pin.md`, `docs/tasks/transcript-reader-redaction.md` (banner only), `docs/releases/v2.3.0.md`, `docs/monitoring.md`, `docs/orchestration.md`, `CHANGELOG.md` | `C1`, `C2a`, `C2b`, `C2c` | `team_lead`, `itso`, `product_designer`, `analyst` |
| **C4** | Verification at the landing: the suite re-measured on the acceptance host with a clean tree, the skip set asserted by id, every §4 check executed, and the evidence written with command, host, commit and blob | `tester` | evidence only; it may change no rendered string and no module under `acpgen/` or `orchestration/` | `C1`–`C3` | `team_lead` |
| **C5** | **`B-3`: the granted verdict at the new blob** — `itso` re-reads the security clause set **and** re-affirms the §1 consultation at that commit (the pinned closure of `requirements.lock`, `requirements-db.lock`, the feeds with URLs and UTC stamps, `CVE-2018-20225` restated as non-exploitable or time-bound-accepted), then issues `GRANTED` with blob, line count, HEAD, interpreter, platform and umask, or withholds it with named conditions | `itso` | the verdict record inside `docs/tasks/acpgen-v2.3.0.md` (its condition rows only) | `C4`, and **no `spec/` write after it** | `team_lead` |
| **C5a** | The rule-11 gate node after the pin movement: confirm the shipped blob is the pinned blob and no `spec/` write followed `C2a` | `spec_specialist` | the verdict record | `C2d`, `C2c` | `team_lead`, `itso` |
| **C6** | Release-document finalisation: the verdict recorded, the known-limitations list closed against §6, the note's counts re-derived at its parent | `documentalist` | `docs/releases/v2.3.0.md` | `C5`, `C5a` | `team_lead`, `itso` |
| **C7** | The Project Lead's profile: rule 8's "default `dev`" sentence corrected to the declared default, and its reservation sentence amended to state that the record is not machine-readable and that a bypass must not be taken without one (`D-23`) | `team_lead` | `agents/team_lead.md` | `C2a` | `itso`, `spec_specialist` |

**Waves:** `C1` ∥ `C2a` → `C2d` → `C2c` → `C2b` → (`C3`, `C7` as soon as `C2b` lands) → `C4` → `C5` ∥ `C5a` → `C6`. `C1` and `C2a` are disjoint in files and may overlap; `C2b` must not start before `C2a` lands, because the code reads the new norm; **`C2c` lands before `C2b`**, because the pin test is red from `C2a` until `C2c` and a red pin across a code landing makes `C2b`'s `AC-3` unmeasurable (`D-18`). `C2b` and `C2c` may be **built** in parallel — disjoint files, no shared constant.

**The three commits are forced, not stylistic.** A commit cannot state its own SHA (`S1-20`'s wording), so the pin constants cannot live in `C2a`; and the pin module is **expected red between `C2a` and `C2c`** — that window is declared here so no reviewer reads it as a defect.

**Sequential ownership:** `spec/` and `tests/test_spec_truthup.py` — `C2a` only, `spec_specialist` only; `orchestration/state.py`, `__main__.py`, `views.py`, `sandbox.py` — `C2b` only; `orchestration/mcp.py` — `C2b` only, and only under `Q2` = operand; `tests/test_spec_blob_pin.py` — `C2c` only; `tests/test_orchestration_component_version.py` — **nobody** (`D-12`); `agents/team_lead.md` — `C7` only; `agents/product_designer.md` — `C1` only; `CHANGELOG.md` — `C2b` (one line) then `C3`; `docs/tasks/spec-blob-pin.md` — `C2a` (movement row), `C2d` (verdict), `C3` (sweep).

### 3.1 The five creation sites, before and after (`C2b`)

| # | Creation path | Flag today | Value today | Value after | Asserted by |
| --- | --- | --- | --- | --- | --- |
| 1 | `__main__.py:477` — `start <spec-file>` | `--phase`, `default="dev"` | `dev` | resolver (`prod` if absent) | `AC-16` (parser default `None` + no-flag run) |
| 2 | `__main__.py:501` — `create vibe\|codex` | `--phase`, `default="dev"` | `dev` | resolver | `AC-16` |
| 3 | `__main__.py:503` — `create acp` | `--phase`, `default="dev"` | `dev` | resolver | `AC-16` |
| 4 | `sandbox.py:213` — `sandbox run` | **none** (`sb_run` has no `--phase`, `__main__.py:139-146`) | `dev` by `create()`'s default | resolver, or an operand per `Q2` | `AC-16`, `AC-16b` |
| 5 | `mcp.py:219-221` — `orchestration_sandbox_run` | **none** | `dev` by `create()`'s default | resolver, or an operand per `Q2` | `AC-16b` |

`state.py:124`'s `phase="dev"` is the fifth default and the mechanism behind sites 4 and 5: it becomes `None`, and `resolve_phase(None)` returns `DEFAULT_PHASE`.

## 4. Acceptance checks

Every check states its command and what makes it **red**. "Today" is `579dff4` with the five §1.3 files present, unless the cell names another commit.

| Id | Check | Red when | Today |
| --- | --- | --- | --- |
| **AC-1** | Extract the backticked `Constructor: …` span **block-scoped** under `§16.12` and under `§20.2 V12` (`re.search(r"`(Constructor: [^`]+)`", body)` → exactly **1** match per block), then require `extracted_16.12 == extracted_20.2 == acpgen.gui.CONSTRUCTOR_LINE == "Constructor: " + orchestration.monitoring_gui.CONSTRUCTOR` and `monitoring_gui.about_text(v).splitlines()[-1] == acpgen.gui.CONSTRUCTOR_LINE` | any inequality, a second or absent match per block, or `about_text`'s last line differing | **red** on the composed line (committed literals: `"Constructor: MC config"` / `"MC config"`); `==` against `CONSTRUCTOR` alone is unsatisfiable by construction and is not asserted |
| **AC-2** | Mutate `monitoring_gui.CONSTRUCTOR` to the old literal in a temp copy (`copytree` + synthetic package `__path__`, the pattern of `tests/test_orchestration_redaction.py:912-980`); a test must fail | the suite stays green | **red** (`grep -rl monitoring_gui tests/*.py` → 0) |
| **AC-3** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` on the acceptance host, plus the loader snippet printing `testsRun`, `len(skipped)` and each `case.id()`; the skip set equals the 11 declared ids | any failure, a different skip set, or an off-host run presented as evidence | **green in the working tree** (1342 / 11 / 58.1 s and 61.1 s); **red at `f15564a`** |
| **AC-4** | `git diff --name-only f15564a..<landing> -- spec/` equals exactly `{spec/acpgen_and_monitor.spec}`, and `C2c`'s constants name `C2a`'s commit and its blob | zero paths, a second `spec/` path, or constants naming another commit | **red** — with base `e26062a` the command returns **3** paths today (`spec/acpgen.spec` included), so the base is `f15564a` |
| **AC-5** | `N-5`: `git grep -c 'residue' <rev> -- docs/releases/v2.3.0.md` → 0 in the two scope paragraphs, with the flag-spelling row carrying `Scope:`, `Expiry:` and `Reopen trigger:` naming `--pwd`, `-P`, `/password` | any token missing, or a residue sentence left in either paragraph | **red** (`:173` and `:409` each carry one instance; a single-pattern check cannot see both) |
| **AC-6** | `N-6`: `git grep -n 'prove what ran' <rev> -- docs/monitoring.md docs/tasks/acpgen-v2.3.0.md` → 2, the consequence sentence a **new** insertion in each | the sentence absent from either file, or present only in the dated review record | **red** (0 in both named files; the two existing hits are the plan and `docs/tasks/acpgen-v2.3.0-review.md:1197`, which is not edited) |
| **AC-7** | `N-7`: `git grep -o 'count e26062a\.\.HEAD' <rev> -- '*.md' ':!docs/plans/*' ':!docs/tasks/acpgen-v2.3.0-review.md' \| wc -l` → 0, and every surviving count emitted as `git rev-list --count e26062a..<rev>` at a named rev | a total typed against `HEAD`, or a stated count ≠ that command at its rev | **red** — **8** hits in 3 files (5 in the unowned review record), and the count is **36** at `579dff4` (35 at `f15564a`) |
| **AC-8** | `N-11`: every path in `git diff --name-only e26062a..<rev>` (172 at `579dff4`) is either a v7 §3 owned file or a row of the closure note's per-commit table, graded by kind, with `C2a`/`C2b`/`C2c` graded as one landing | an unnamed path or an ungraded commit | **red** (the table does not exist) |
| **AC-9** | `IT-3`: the row at `docs/tasks/acpgen-v2.3.0.md:944` carries exactly one state token, `re-accepted for v2.3.0`, names its trigger, and does not collide with the legend word at `:920` | two values, a bare `open`, or no trigger | **red** (the row still reads `**open**`) |
| **AC-10** | `PH-1` closed by construction: `grep -c '^| v1\.' spec/…` → 11 **and** `grep -c '^| v1\.16' spec/…` → 0 **and** `grep -n '1\.15\.0' spec/…` → **2 lines only** (the withdrawal clause and `S1-22`'s dated record) **and** the Part A cell, the §16.12 literal and `orchestration/__init__.py` all read `1.17.0` | a missing register row, a `v1.16` row, a third `1.15.0` line, or three declarations that disagree | **red** (10 rows, 10 `1.15.0` lines, all three at `1.15.0`) |
| **AC-11** | The migration contract, five assertions on the three populations of §1.5: (a) `set_trace_callback` installed **before** `Store()` records the `ALTER TABLE runs ADD COLUMN <name>` **sequence** per path — `[]` for A and C, `["phase"]` for B, `[]` on any second open; (b) the name-keyed `PRAGMA table_info(runs)` map is equal for A and B except `phase.dflt_value` (`'prod'` in A, `'dev'` in B — asserted on purpose), and C keeps `'dev'`; (c) a legacy row in B reads the `ADD COLUMN` literal and `views.status_lines` line 1 renders it, parametrised on the literal; (d) the forced interleaving surfaces as one `Error: …` line and exit 1, leaving exactly one `phase` in `PRAGMA table_info` and in `sqlite_master.sql` and every row equal to the literal; (e) `inspect.signature(Store.create).parameters["phase"].default is None` | a swallowed error, an order-sensitive comparison, a `NULL` insert test standing in for (b), a schema fork, a traceback, or a re-`ALTER` on a second open | **red** (no test names the migration; `grep -c phase tests/test_orchestration_state.py` → 0) |
| **AC-12** | `docs/tasks/acpgen-v2.3.0-closure.md` carries its **ten** declared sections — 1 operator-visible outcome; 2 task set and per-landing record (`N-11`); 3 the `v1.17` declaration; 4 the reader, the help and the refusal; 5 `N-5` registration; 6 `N-6` consequence; 7 the blob pin before/after; 8 verification evidence; 9 condition closure (`IT-3`, `C9`, `C12`/`IT-10`, `IT-11`, `B-3`); 10 what the note does not claim — and `N-5`, `N-6`, `N-11`, `IT-3` each appear at least once | a missing section or row | **red** (the file does not exist) |
| **AC-13** | `B-3`: `git grep -n 'GRANTED' <rev> -- docs/tasks docs/releases \| grep -v WITHHELD` → exactly **1** row, naming the shipped blob, its line count, HEAD, interpreter, platform and umask, plus the §1 consultation re-affirmed at that commit (six feeds, URLs, UTC stamps, `CVE-2018-20225` restated), with no `spec/` write after `C2c` | no `GRANTED` row, a blob that is not the shipped one, a missing consultation row, or a later `spec/` write | **red** (0 rows; `grep -rn 'GRANTED' docs/` counts 3 plan-internal mentions, so the plan directory is excluded) |
| **AC-14** | `R-A-12` rendered: **every row** of `views.runs_text` and **line 1** of `views.status_lines` carry the token `  phase <value>` as the last field, `value` ∈ {`dev`, `prod`}; expected lines `a1b2c3d4e5f6  codex  2026-12-06T12:34:56+00:00  phase prod` (58 columns) and `a1b2c3d4e5f6  codex  awaiting approval  phase prod` (50 columns); a stored value outside the set renders `  phase unknown`, a NULL/empty one `  phase -`; CLI and MCP output byte-identical; the GUI status pane carries the same line through `views.status_lines`; `monitoring_gui.py` gains no **column** | a bare value, a glyph, a colour, an echoed out-of-set value, a value word that changes anything but itself, an 81-column line, or a Runs-tab column | **red** (no reader exists; `grep -c phase orchestration/views.py` → 0) |
| **AC-15** | The blob sweep: `git grep -c '8fc1bd41\|3079' <rev> -- '*.md' ':!docs/plans/*'` — every hit is a pair row (`from → to`), a command-anchored claim (`cmd → N` at `<rev>`), or a register row in the closure note quoting rev and command; no present-tense claim that the pin is unchanged without naming its commit; a dated record is never rewritten | an undated live claim carrying the stale pair, a rewritten dated record, or a total emitted without its rev | **red** — `3079` → **23 in 6** files and `8fc1bd41` → **45 in 8** (plans excluded; 31/7 and 45/8 including them). Classification **10 live / 13 dated**; the ordinal sentences are already wrong (§8) |
| **AC-16** | `R-A-13` floor: `grep -rn 'default="dev"\|DEFAULT .dev.' orchestration/*.py` → 0 **and** `inspect.signature(Store.create).parameters["phase"].default is None`; one no-flag run per entry point of §3.1 rows 1–3 reads the restrictive phase (`create codex` measured reachable; `create vibe` and `start <spec-file>` need the `agent_server_command` stub of `tests/test_orchestration_sandbox.py:367`); `phase='prod'` does not change `run_steps` or `consume_token` outcomes | one permissive default, the signature default still `dev`, one entry point yielding a bypass-enabled run, or a phase that gates a step | **red** (5 permissive defaults; 4 visible to the grep, `state.py:124` invisible) |
| **AC-16b** | `R-A-13` floor on sites 4 and 5 of §3.1: `sandbox run` with no flag and `orchestration_sandbox_run` without an operand both create a `prod` run; when `Q2` = operand, each refuses an out-of-set value with one `Error: ` line | either site creating a `dev` run silently, or an out-of-set value accepted | **red** (both sites inherit `create()`'s `dev` default) |
| **AC-17** | Refusals: `main(['start', <existing RUN_ID>, '--phase', 'prod'])` in a temp workspace **carrying `AGENTS.md`** raises `SystemExit` with code **1** and exactly **one** `Error: ` line (`Error: --phase is set when the run is created; create a new run to change it.`, 77 columns), the run row is unchanged and `not (tmp/'.acp-orchestrator').exists()`; `Store.create(phase='staging')` refuses; a direct `'staging'` write is **not** claimed to be refused (`DB-08`) | acceptance, a created artifact, a traceback, two stderr channels for one refusal, or a claim of at-rest enforcement | **red** (the flag is silently ignored; `args.phase` is read only under `Path(args.run).is_file()`) |
| **AC-18** | Help unification: one module constant `PHASE_HELP` is the `.help` of **all four** `--phase` actions (asserted by identity over a parsed-subparser walk), the rendered paragraph's **normalised words** are equal at terminal widths 80 and 200, the paragraph names `dev`, `prod`, `Default: prod` and the `RUN_ID` restriction, and no rendered help line exceeds 80 columns at width 80; the refusal sentence of `AC-17` is a separate `Error: ` line | two help texts, an undisclosed default, the restriction unstated, or an 81-column help line | **red** (two different strings at `__main__.py:40` and `:72`; `grep -n formatter_class orchestration/*.py` → 0) |
| **AC-19** | The `S1` range assertion `R-A-10`'s `*Check:*` claims: the module reads the items `S1-01`…`S1-23`, requires each to be present exactly once and the sequence to be strictly increasing, and each to name a decision token; a planted gap or duplicate reddens it | the section is read without the assertion, or a planted gap stays green | **red** (`grep -rn 'strictly increasing' tests/*.py` → 0 while `spec:2869` asserts it) |
| **AC-20** | The re-pin record: the movement row carries, before **and** after, `git rev-parse HEAD`, `sha256sum` and `wc -l` over `git show <rev>:spec/acpgen_and_monitor.spec` **and** over `git show <rev>:spec/monitoring.spec` (`8140ed22…`, 127 at `579dff4`), plus "differs: yes/no" and the new locator's index | a missing field, one blob only, or a verdict recorded against a different blob | **red** (the note has no such row for this landing) |

**Check budget, not a wish list.** `AC-10`, `AC-14`…`AC-19` are the (A)-specific checks; `AC-16b`, `AC-20` are this review's; `AC-1`…`AC-9`, `AC-12`, `AC-13` and `AC-11`'s rewording are v8's and v9's, carried with the corrections §0 lists. Every check names a command that was run at `579dff4`.

## 5. Decisions

### 5.1 Recorded from the operator, not re-posed

| Id | Decision | Source |
| --- | --- | --- |
| **D-7** | `PH-1` = **(A) declare**: `v1.17`, Part A component `1.17.0`, §13 row, a normative block, a reader plus help unification, migration tests, the blob moves, the gate re-runs, the verdict is re-issued at the new blob | `auto (operator, PH-1 = A)` — the operator's answer to v8 §5.2 |

### 5.2 Auto-resolved under rule 6, with the rule cited

| Id | Decision | Determining rule |
| --- | --- | --- |
| **D-1** | `N-5` is **registered, never widened** | `architect` ruling under the blob-pin rule and the write budget |
| **D-2** | `IT-3` takes **one** value: re-accepted for `v2.3.0`, trigger named as the row already states (`docs/tasks/acpgen-v2.3.0.md:944`) | most recent statement wins (rule 4) — **reclassified** from "auto-resolved" to a state-token record; a risk acceptance is not posed as an OD, and this one already went to the primary thread at `v2.3.0`'s review |
| **D-3** | `N-8`/`N-10` are **refuted and recorded**, not fixed | measurement: the blob pin holds at four revisions |
| **D-4** | The constructor line is asserted **by heading equality on both surfaces, against the composed line** | `product_designer` blocking finding (rule 3) |
| **D-5** | The migration debts are **named, not fixed** in this pass | `dba_dwh_specialist` ruling |
| **D-6** | The governance landings are **record rows**; their authorisation is the approval of this plan | `architect` AN-6 |
| **D-8** | Evidence for `B-3` comes from the **worktree on the acceptance host only**, never a clone and never another interpreter | `tester` measurement (510 tests, 52 collection failures off-host) |
| **D-9** | The phase renders in `views.runs_text` (every row) and `views.status_lines` (line 1) **only**; no GUI **column**, no MCP field, no `show` — while the GUI **status pane** changes by inheritance and is named, not denied | `analyst` + `architect` + `product_designer`: §16.11 pins the Runs-tab column set; `monitor.py:335` → `monitoring_gui.py:442` inherits `views.status_lines` |
| **D-10** | The machine-readable reservation is **out of this landing**: `R-A-13` states the floor **and** the fail-closed precondition (a bypass MUST NOT be taken unless the reservation is recorded), and the missing mechanism is registered with an owner | `developer` DE-6, `spec_specialist` SP-10, `itso` F6: a promise whose mechanism does not exist must not be declared, and a bypass without a record must be refused rather than permitted silently |
| **D-11** | No `CHECK` constraint is added to `runs.phase`; the domain is enforced at the boundary **and** in the renderer, and §11.2 says so | `dba_dwh_specialist`, corrected: `ADD COLUMN … CHECK` is *accepted* and would enforce on 2 of 3 populations; `ADD CONSTRAINT` is refused; a rebuild collides with two foreign keys. The rejection is a **chosen cost**, not an impossibility |
| **D-12** | `tests/test_orchestration_component_version.py` is **not edited** by the bump | `team_lead` TL-3: numeral-free by construction (`grep -nE '[0-9]+\.[0-9]+\.[0-9]+'` → 0), and it must redden on a planted numeral |
| **D-13** | The block's home is `### 11.2` under Part A §11, and `AMENDED_BLOCKS` gains **one** entry while `("## 13. Increments", 1)` **stays 1** | `architect` AR-1 + `spec_specialist` SP-7: a new Part A §20 collides with the bare §20 citations; inside §13 the cardinality would have to become 2 |
| **D-14** | `AC-1` asserts the **composed** About line, the labelled literal, and a block-scoped extraction with a match count of one; it never asserts `CONSTRUCTOR == CONSTRUCTOR_LINE` | `product_designer`, `tester`, `developer`, `team_lead` — four seats, one measurement: the prefix lives in `about_text` |
| **D-15** | `create()` keeps arity and keyword names; `phase`'s default becomes `None`, and `resolve_phase()` supplies `DEFAULT_PHASE`; `AC-16` adds the signature assertion so the fifth default is red-able | `itso` F2 + `developer` F3: `default=None` cannot reach storage, and the grep cannot see a Python kwarg default |
| **D-16** | The renderer maps the stored value through `PHASES` and renders `phase unknown` / `phase -`; it **never echoes** an out-of-set value. The three strings are the designer's, pinned verbatim in §5.4 | `product_designer` + `dba_dwh_specialist` + `itso`: a stored newline forges a run line in CLI and MCP output, and `DB-08` guarantees such a value can exist |
| **D-17** | The `v1.17` register row's status text is stated in `C2a`'s row; `R-A-10`'s `*Check:*` gains the assertion it claims (`AC-19`); `1.15.0`'s survivors are **two** by design | `spec_specialist` F1/F2/F4 + `team_lead` F2: a row whose status cannot be true at its own blob would make the derivation rule false, and a `*Check:*` that no module runs is a false claim in the authority |
| **D-18** | `C2c` lands **before** `C2b`; `C2d` and `C5a` are rows | `developer` F11 + `team_lead` F8: the pin is red from `C2a` until `C2c`, so a code landing in that window cannot be measured; and a gate node with no row does not run |
| **D-19** | `AC-18` asserts one constant by identity plus normalised-word equality, and pins the formatter, instead of a byte-identical help page | `product_designer` + `developer` + `tester` — the indent differs (20 vs 22) because `--acknowledge-uncertain` exists only on `start` |
| **D-20** | `AC-17` is **exit 1, one `Error: ` line**, emitted between `__main__.py:433` and `:468`; it is not an argparse misuse | `tester` F5 + `product_designer` F3 + `team_lead`: the workspace guard precedes the `Store`, so exit 2 in an empty workspace is unreachable, and one refusal gets one channel |
| **D-21** | The `1.15.0` ledger: nine sites rewritten; `spec:3033` (`S1-22`'s dated record) and the new withdrawal clause survive | `spec_specialist` F4 + `team_lead` F2 + `AGENTS.md` ("superseded content is documented, never silently deleted") |
| **D-22** | The suite's numerals are host-bound: evidence is the worktree **on the acceptance host** (win64 CPython 3.14.7) and nowhere else | `tester`, `itso` F10: a Linux run reports 510 tests and 52 collection failures |
| **D-23** | `agents/team_lead.md` is corrected in `C7` by the `team_lead`, in the same window as `C2a`: rule 8's default sentence and its reservation sentence | `itso` F6(a) + `team_lead` F3: the profile executes the rule, the spec states the norm, and neither edits the other |
| **D-24** | The `ALTER` literal stays `'dev'`; the `CREATE` default and the code default carry the norm; the fork is `DB-09` | `dba_dwh_specialist` F1/F3 + `developer` F4 + `product_designer` F7: a backfill that relabels history as "no bypass" is a false record |

### 5.3 `Q1` — the default's mechanism, and why the operator must settle it

Three seats agree on the **direction**: the restrictive value is the default, because a default that enables a bypass is a state change nobody confirmed (`itso` blocking, `developer`, `product_designer`; also `AGENTS.md` §10 item 2). One seat pinned the contrary — `architect` pinned *"default `dev`"*, which is what ships (`state.py:64,113,124`, `__main__.py:40,72`).

**The collision is between rule 1 and rule 2, and v9 recorded it as an auto-resolution. It is not one.** Rule 1 makes an architect recommendation final *"unless the primary thread explicitly overrides"* — the override is the primary thread's act, not a lead-recorded `auto`. Rule 2 forbids letting anything pass on security and forbids posing an OD whose recommended option violates an active rule. Two readings are defensible, and the plan must not pick one silently:

- **(i) rule 2 governs** — the restrictive value is the norm, the architect's pin is read as a *fact about the shipped code* rather than a recommendation about the norm, and the override is recorded as the operator's.
- **(ii) rule 1 governs** — the shipped `dev` is declared as-is, and two consequences follow: `PD-3`'s `(default)` provenance marker requires the provenance column, and the bypass path needs a time-bound ITSO risk acceptance in the primary thread.

**Mechanism, corrected by measurement (new in v10, and what `Q1` also confirms).** v9 said "the fresh `CREATE TABLE` default and the `ALTER TABLE` default become the restrictive value". The second half is wrong and would have rewritten history:

1. a **fresh** database (population A) takes `CREATE TABLE … DEFAULT 'prod'`;
2. a legacy database **without** the column (population B) takes the `ADD COLUMN` default, which **backfills every existing row** — so this literal stays `'dev'`, the value those runs actually carried (`git tag --list` → 0, so no release shipped the column);
3. a legacy database that **carries** the column (population C) is untouched — sqlite has no `ALTER COLUMN`, so its default stays `'dev'` permanently (`DB-09`);
4. the **behaviour** default is code, not DDL: `state.py:124`'s `phase="dev"` becomes `None`, `resolve_phase(None)` returns `DEFAULT_PHASE = "prod"`, and `__main__.py:40`/`:72` lose their argparse defaults.

**What the resolution changes, exactly:** sites 1–3 of §3.1 read the resolver; sites 4–5 read it or take `Q2`'s operand; `PHASE_HELP` states the default; `DEFAULT_PHASE` is the one literal the resolver, the renderer and the tests share. No `spec/` sentence claims the default of an existing database, and no legacy row's rendered phase is presented as a choice (`AC-6`'s sentence carries that disclosure to `docs/monitoring.md`).

**Priced alternative, if the operator intends the shipped `dev` default to be declared as-is:** `R-A-13` states `dev`, the five permissive sites stay, `PD-3`'s marker requires the provenance column, and the bypass path requires a time-bound ITSO risk acceptance. This plan does not choose it.

### 5.4 The strings the design seat pins (adopted under rule 3)

| Surface | String / rule |
| --- | --- |
| Token | `"  phase " + value` — two spaces, lowercase word, single space, value — **appended as the last field** of every `views.runs_text` row and of `views.status_lines` line 1; values `dev` / `prod`; `  phase unknown` for a non-empty value outside the set; `  phase -` for NULL or empty (Part B §5.2 item 13) |
| Widths | `a1b2c3d4e5f6  codex  2026-12-06T12:34:56+00:00  phase prod` = 58 columns; `a1b2c3d4e5f6  codex  awaiting approval  phase prod` = 50 columns; the token leaves 22 columns of headroom under the 80-column rule |
| Help | one constant `PHASE_HELP`: `Run phase recorded at creation and fixed afterwards: prod (default) requests no bypass; dev lets the team_lead bypass non-critical issues (agents/team_lead.md rule 8). Applies to create, and to start only when start creates a run.` — 5 rendered lines on both parsers at width 80, longest 79 columns |
| Refusal | `Error: --phase is set when the run is created; create a new run to change it.` — one line, 77 columns, exit 1, emitted between the workspace guard and the `Store` |
| Asymmetry, stated on purpose | `phase` is the only labelled field on a line whose other fields are unlabelled; Part B §5.2 item 14 requires the word, so the label stays and no later change may "align" the line by labelling the others |

The designer's closing pass is a read-only render over the six paths and both About surfaces with phase in {`dev`, `prod`, `staging`, a 200-byte value, NULL}, recorded as ASCII wireframes in the closure note (§4 of `AC-12`), with the 80-column evidence and the GUI reflow observation.

### 5.5 `Q2` — the sandbox and MCP operand

Sites 4 and 5 of §3.1 create runs with no way to ask for a phase: `sandbox run` (`sandbox.py:190`, `__main__.py:139-146`) takes only `name`, `request`, `--display`; `orchestration_sandbox_run` (`mcp.py:61`) has no operand. Two seats prescribe incompatible remedies and both are satisfiable:

- `itso` F4: hard-coding a bypass-enabled phase in an entry point the operator cannot set to `prod` contradicts `R-A-13`'s floor — so `sandbox run` needs `--phase`, or must take the restrictive value.
- `developer` F1: §5.3's "`sandbox.py` passes `phase="dev"` explicitly" cannot coexist with `AC-16`'s floor — the clause must go.

**The choice adds surface the request does not contain**, which is why it is the operator's:

- **(a) operand** — `sandbox run [--phase {dev,prod}]` and a `phase` property on `orchestration_sandbox_run`, both without a default; a sandbox bypass stays a choice, the floor holds, and two documented surfaces appear (`--help` row, MCP tool signature, `docs/monitoring.md`).
- **(b) no operand** — both sites take `DEFAULT_PHASE` (the restrictive value); no new surface, and no way to run a bypassing sandbox from either entry point.

The plan is written for **(a)** with the conditional marked; under **(b)**, `AC-16b`'s second clause and `C2b`'s `orchestration/mcp.py` ownership drop out.

### 5.6 The gate, and what the verdict must carry

Procedure, owned by `spec_specialist`:

1. **Before the write:** record `git rev-parse HEAD`, and `sha256sum` / `wc -l` over `git show <rev>:spec/acpgen_and_monitor.spec` **and** `…:spec/monitoring.spec` → today `579dff4`, `8fc1bd41…` / 3079 and `8140ed22…` / 127, and "differs from the previous pin (`8fc1bd41…` at `d876aec`): **no**".
2. **The write (`C2a`):** the enumerated set of §3 only, with the nine-site ledger of §1.5 and the register row's status text.
3. **After the write:** the same six values measured on the written text, plus "differs: **yes**", and the verdict — complete, unambiguous, consistent, `v1.16` still absent from §13, the two count sentences agreeing with their own `grep`, the `S1` range asserted, and the derivation `1.15.0` → `1.17.0` under the coupling rule.
4. **The verdict is issued at the new blob** (`C2d`), recorded in the task note and in the run state; every citation in flight is re-anchored by heading, not by line.
5. **`C5` re-issues the ITSO verdict at the same blob** — because a verdict cites a blob, independently of whether the write touches the security clause set.

## 6. Blocked items, named debts, and what is not claimed

Every row now carries an **owner** and a **reopen trigger**, as rule 7(b) requires.

| Code | Item | Disposition here | Owner | Reopen trigger |
| --- | --- | --- | --- | --- |
| `B-3` | granted verdict | **open** until `C5`; a review act, not an implement act | `itso` | `C5`'s record |
| `IT-3` | the at-rest permission control, two subjects | re-accepted for `v2.3.0` (`D-2`) | `itso` | the first POSIX run asserting `PERMISSIONS_ENFORCED` |
| `BLK-POSIX-FIXTURE` | the fixture's missing `chmod 0600` and the `achat` permission verdict | unchanged; not fixed here | `tester` (+`itso`) | a POSIX host running the suite |
| `DB-02` | the migration's check-then-act sits outside a transaction; a forced interleaving raises `duplicate column name: phase`, surfaced as one `Error: ` / exit 1 | **named debt**; cost measured as one failed invocation, not an integrity event | `developer` | any authorised second `Store` on one directory (console + MCP) |
| `DB-03` | a fresh and a migrated database hold different column **order** | inert while every `runs` insert names its columns (`state.py:131`) | `developer` | an `INSERT INTO runs` that omits a column, or a `SELECT *` consumer outside `views.py` |
| `DB-04` | migrations are presence-inferred; no `PRAGMA user_version` | **named debt**: a column ahead of the code is undetectable | `architect` | a third column added to `runs` (already fired by `DB-09`) |
| `DB-05` | `phase` is write-only | **half-closed** by `C2b`'s reader; the provenance half does not land | `developer` | the provenance decision |
| `DB-06` | the console registry's at-rest effect is asserted on no host | second subject of `IT-3` | `itso` | `IT-3`'s closure |
| `DB-07` | a run migrated **before** this landing reads the backfill literal, indistinguishable from a choice | **named debt**; the note and `docs/monitoring.md` state it in one sentence (`AC-6`) | `developer` | the provenance column, or the first operator asking why a run reads a value nobody chose |
| `DB-08` | the domain is unenforced at rest: a direct `UPDATE` flips the value, `'staging'` is accepted, and a value carrying a newline forges a rendered row unless the renderer maps it | **named debt**; `R-A-12` claims boundary enforcement plus renderer mapping, never at-rest enforcement | `developer` | the schema-versioning landing (`DB-04`) |
| `DB-09` | **new**: a database that already carries `runs.phase` keeps `DEFAULT 'dev'` forever — sqlite has no `ALTER COLUMN`, and `ADD COLUMN … CHECK` would enforce on 2 of 3 populations | **named debt**, disclosed; no sentence claims the default of an existing database | `developer` | the schema-versioning landing (`DB-04`), where `DEFAULT` and `CHECK` can be rebuilt together |
| `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `DB-16`, `NT-PARTA-SUITE`/`-PRESENT`/`-GUARD`, `BLK-TTY-INTERACTIVE`/`NT-TTY-SELECT` | unchanged | untouched by this pass | as their rows state | unchanged |

**Never claimed** in this plan or any note it produces: that the suite is green at `HEAD`; that a suite figure measured off the acceptance host is evidence; that `N-5` is fixed or closed; that the phase **gates** anything (it is recorded and rendered, nothing more); that the phase is enforced at rest; that the declared default is the default of **every existing database** (`DB-09`); that a backfilled value records a choice (`DB-07`); that the renderer *validates* the stored value (it maps it and refuses to echo it — a display guarantee, not a constraint); that a bypass leaves a machine-readable record; that the constructor line is covered for `monitoring_gui` before `C1`; that any count is true without its command and commit; that `B-3` is satisfied before `C5`; that Part B is improved by being untouched; that WCAG conformance is demonstrated by a checklist; that a clone's or another interpreter's figures are evidence.

## 7. How the Project Lead reconciled the consultations

**Reused, not re-run.** v9's ten-seat input stands and this pass re-read it rather than re-asking it. The review then ran eight seats in two waves; every seat returned findings, and four returned **blocking** ones.

- **Three seats found the same unsatisfiable check independently** (`team_lead`, `tester`, `developer`): `AC-1` required `CONSTRUCTOR == CONSTRUCTOR_LINE`, which the composition at `monitoring_gui.py:30` makes permanently false, and "fixing" it in code would print `Constructor: Constructor: …`. `D-14` replaces it with the composed-line assertion plus a block-scoped extraction. That a check could be written, approved and still be unfalsifiable is the finding that matters more than the check.
- **The migration mechanism was wrong in the direction that rewrites history.** `dba_dwh_specialist` measured the `ADD COLUMN` backfill on three populations, `itso` measured that population C is immutable, `developer` measured that the DDL default is unreachable from code while `state.py:124` is, and `product_designer` had already required that a backfilled value never render as a choice. `D-24` and `DB-09` follow: the `ALTER` literal stays `'dev'`, the norm moves to the `CREATE` default and the resolver, and the fork is disclosed. This is the one place where v9 would have produced a **false record** rather than a missing feature.
- **One genuine conflict remains, and it is the operator's.** `architect` pinned `dev`; `itso` pinned the restrictive value as blocking; `developer` and `product_designer` endorse it from opposite ends. Rule 1 and rule 2 collide, rule 1 carries the phrase "unless the primary thread explicitly overrides", and v9 filed the outcome as an auto-resolution. It is re-posed as `Q1` (§5.3) with both readings and the mechanism priced.
- **A second operator decision appeared that v9 did not have.** Sites 4 and 5 of §3.1 have no operand, and the two seats that own the question prescribe incompatible remedies that are both satisfiable. `Q2` (§5.5) asks; the plan is written for the operand with the conditional marked.
- **A rule the review enforces on the plan caught the plan.** `N-7` forbids a total typed against `HEAD`; v9's own cells carried three (`29 hits`, `35 commits`, `1.15.0 → 1`). The corrected forms are commit-anchored and emitted as `N at <rev>` (`AC-7`, `AC-15`), and the sweep key was widened because `grep '3079'` misses 45 `8fc1bd41` claims in 8 files.
- **`tester` returned `reject`, and the plan is corrected rather than the verdict argued.** Nine checks were not executable as worded, plus three that were green by construction (`AC-11`(a), `AC-11`(d), one clause of `AC-16`). Each now carries the command that was run and, where the old wording passed by construction, a positive control.
- **A `*Check:*` that nothing runs was about to be renumbered.** `spec:2869` asserts the module requires `S1-01`…`S1-22` "strictly increasing"; no such assertion exists. `C2a` now adds it (`AC-19`) instead of propagating the claim.
- **`documentalist` refused to publish ahead of the decision** (v8 finding, standing): `CHANGELOG.md:122` already publishes "`dev` by default", and `docs/releases/v2.3.0.md:284` claims the pin did not move. Both are in `C3`'s owned set, with `docs/tasks/transcript-reader-redaction.md` added as a banner-only correction and the ordinal claims already wrong (`:281`, `:284`, `:359`) corrected rather than carried.
- **A tool limit was reported, not hidden.** `developer` priced the code without executing it; the primary thread ran the suite twice and reports both timings. `tester` created and removed one gitignored temp file under `build/`; `git status --porcelain` before and after is the same five paths. No claim here rests on an unexecuted run, and the off-host failure is recorded as a host mismatch, not a defect.
- **No seat was unavailable**, and no finding was waived. All ten seats had impact; none is a no-impact record, and the `product_designer` seat is the one whose recorded contribution this review corrected in both directions (§8).

## 8. Role register

| Role | Contribution this phase | Material findings |
| --- | --- | --- |
| `team_lead` | Assignment matrix; the wave table with the gate nodes now materialised as `C2d`/`C5a`; the before/after pin block; the rule-6 pre-check and the approval boundary | `AC-1` unsatisfiable; `agents/team_lead.md` has no owning row; rule 1 vs rule 2 must be recorded as the primary thread's override, not an `auto`; the `ALTER` backfill relabels history; a fifth permissive default (`state.py:124`); §6 debts carry no owner; `AC-7`'s total is 36 |
| `analyst` | Requirement trace for the declared field; the surface set; coverage of the five `C1` files and the open rows after the decision | The "legacy default vs choice" outcome is unreachable by a read path; rule 8 has no orchestrator-visible effect; `sandbox.py` silently takes the default; `show` and the Runs-tab column must stay out |
| `architect` | The block's home (`§11.2`) with its rejected alternatives; the 15-site single-commit set; the reader shape; the pin ordering; the declared red window | `--phase` is silently ignored on `start RUN_ID`; the derivation note mis-cites `S1-21`; §16.11 pins the Runs-tab columns; `request_hash` is the undeclared precedent **and is now named** (`DB-03`'s trigger) |
| `spec_specialist` | The gate procedure and the verdict's content; the write set; the two-requirement split; the conflict order applied; the ten-site `1.15.0` ledger | The budget is exactly full (11/11/11) and the markers are counted by **occurrence**, not line; `TS-1` had no owner while `R-A-10` cited it; the register row's status text must be stated or the derivation rule becomes false; `1.15.0` has **two** survivors; the `Status` row must preserve `v1.14`/`v1.15`; the three `v1.12` carriers are frozen |
| `dba_dwh_specialist` | The measured migration contract on **three** populations, replayed read-only | `ADD COLUMN … DEFAULT` backfills, so moving the `ALTER` literal rewrites history (`D-24`, `DB-09`); the DDL default is unreachable from code while `state.py:124` is; a stored value carrying a newline forges a rendered row; `AC-11`(a)/(d) were vacuous and (e) has no seam — a three-path trace table with positive controls replaces them |
| `itso` | The re-pin row and what the write voids; the bypass floor **and its fail-closed precondition**; who may set the phase and what may change it | The fifth permissive default; `phase` already reaches the GUI snapshot; the reservation rule 8 promises has no mechanism, so a bypass without a record must be refused; `sandbox run` has no operand; the §1 dependency consultation must be re-affirmed **at the reviewed commit**, with `CVE-2018-20225` restated |
| `developer` | The code half, re-priced at **45 added / ~57 touched lines across four production files**, one commit; the five-site creation table; the refusal seam; the sequencing | `sandbox.py` and `mcp.py:219-221` are unphased creation sites; §5.3's `"dev"` clause contradicts `AC-16`; `create()`'s signature keeps arity but its default must become `None`; `AC-18`'s byte-identity is impossible; `C2c` must land before `C2b` |
| `tester` | The check list with red conditions, now with the command that was run; the migration assertions; the skip set **by id** with its loader snippet; the ordering the pin forces | Nine `AC` rows were not executable as worded; three passed by construction; `AC-4`'s base returns 3 `spec/` paths; `AC-7`'s `→ 0` is unreachable without a pathspec; the suite is host-bound; 11 skip ids enumerated |
| `documentalist` | The per-file documentation set (six edited, one new), the reader page `docs/monitoring.md`, the blob-sweep emission rule, the ten sections of the closure note, the six-row pin block | The owned set omits two live pin claims (`docs/tasks/transcript-reader-redaction.md:10,:205`) and the `agents/team_lead.md:63` sentence; `docs/orchestration.md` has **no** phase row to correct; the "eighth heading" ordinal is already wrong in five places; `AC-12`'s ten sections were undefined |
| `product_designer` | **Design impact present, and larger than v9 recorded**: six render paths (CLI `list`, CLI `status`/`--watch`, MCP `list_runs`, MCP `status`, MCP mutating summary, GUI status pane) plus two About surfaces change bytes with **no** GUI or MCP code edit; three strings pinned (§5.4); the closing read-only render pass | v9's "no snapshot field" is false (`monitor.py:329`); `AC-14` pinned no position and no out-of-set rendering, so a 200-byte value would break its own 80-column clause; `AC-18` byte-identity impossible; the refusal needs one channel and one sentence; a backfilled value rendered as a choice is a false claim, not a debt alone |

## 9. Gaps and governance notes

- **The branch is red as committed.** Until `C1` lands, "suite green" is true only of a working tree carrying five uncommitted files; any statement about `f15564a` alone must say so.
- **The write budget is one landing.** `spec/` moves once, in `C2a`, inside the enumerated set; a second write voids `C5` and re-runs the gate.
- **Three governance landings are outside plan ownership**: `agents/product_designer.md` (`C1`, already modified), the undeclared code (recorded per commit), and `agents/team_lead.md` (`C7`). The last is a change to the profile that **executes** rule 6 and rule 8 — authorised by the approval of this plan and by nothing else, and never folded into a code commit.
- **Counting discipline:** every numeral carries its command, host and commit; a total is derived at a named commit, never typed against `HEAD`; a self-referential count is emitted as `N at <rev>`; no `BLK-*`/`NT-*` code is joined with "passed".
- **Hygiene before every commit:** path-scoped commits only, `git status --porcelain` read before and after, nothing staged.
- **The blob is the unit of truth:** `8fc1bd41…` / 3079 today; after `C2a` it is whatever that commit carries, and every check that names it moves with it.
- **Two decisions are open** (`Q1`, `Q2`). Neither blocks the read-only work already recorded, and neither may be inferred from this plan's recommendation.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `C1`; `C2a` (the one `spec/` write, inside the enumerated set), `C2d`, `C2c`, `C2b`; `C3`, `C4`, `C5`, `C5a`, `C6`; `C7` (the profile correction); the restrictive default **and its mechanism** (§5.3), with `Q1`'s reading recorded as the operator's; `Q2`'s answer, with its operand or its absence; the registration of `N-5` rather than its widening; `IT-3`'s single value; the refutation of `N-8`/`N-10`; the debts `DB-02`…`DB-09` with their owners and triggers; the per-commit record of the governance landings; the nine `AC` rewordings of §4 and the new checks `AC-16b`, `AC-19`, `AC-20`; read-only review continuing; previews shared as they land.
- **Not authorised:** default-branch integration; the `v2.3.0` branch or tag; any security exception; any `spec/` write outside the enumerated set; a second component bump; a GUI column or MCP field for the phase (beyond `Q2`'s operand); a reservation table; a `CHECK` constraint; the edit of the component-agreement test; `N-5`'s widening; any fix for the POSIX fixture or the `achat` permission verdict; the Part A §12 suite; the `acpgen2` direction; any revert or force-push of a published commit; any Part B artifact change; any claim that a blocked item is satisfied.
- **Approval binds to a blob and to one disposition.** (A) is the disposition; `Q1` and `Q2` are its two open operands. If the operator overturns §5.3's direction, `C2a`'s block and `C2b`'s resolver are re-scoped and re-reviewed before they run, and the priced alternative in §5.3 is what the revised plan must carry.
