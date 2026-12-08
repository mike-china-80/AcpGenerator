# Proposed plan — `spec/acpgen_and_monitor.spec` (Parts A, B, C)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v7 — plan-review return, awaiting the operator's approval.** Every earlier question is answered, including the last two: **OQ-1 = A** and **OQ-2 = A** (§5.1). **No operator decision remains open**; §5.2 lists what is carried rather than decided. Nothing here is authorised or started. Revision v7 supersedes v6 (`0bbe670`); the changes are listed in §0. |
| Request | `spec/acpgen_and_monitor.spec` (the spec is the request and defines its scope), confirmed as the release authority by OD-1 B. **Baseline pin: `authority@c688a1b4` = 2667 lines = `37e826e:spec/acpgen_and_monitor.spec`**, re-measured at `0bbe670` this phase and unchanged. Under O-2 this pin is a measurement, not a freeze (§4.0). |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`. `git rev-parse HEAD` → **`0bbe670` (v6, the parent of this revision)**, `origin/task/acpgen-v2.3.0` → **`37e826e`**. Every code measurement below is valid at both, because `git diff --name-only 37e826e 0bbe670` is this file alone. |
| Prepared by | Primary thread, dispatching each consultation as one read-only generic child per role, given its role ID, worktree and exact `agents/<id>.md` path, instructed to read `AGENTS.md` and that profile first. **Nested delegation exists in this client and this repository tells the Lead to use it** (`docs/team-workflow.md`, "Spawn a child agent … This is how the Project Lead delegates in this repository"), but a generic child cannot delegate further in this configuration, so every assignment was dispatched from the primary thread — fan-out one level deep, as `AGENTS.md` permits. v6's claim that the client lacks delegation was false and is corrected. |
| Consultations | **Wave 1:** `team_lead`, `spec_specialist`, `product_designer`, `tester`. **Wave 2, focused by wave 1:** `developer`, `documentalist`, `analyst`, `itso`, plus one late structural seat, `architect`, on the two questions wave 2 raised. **Targeted second turn:** `spec_specialist`, for the exact lists (occurrence set, security headings, anchors). **Reused with a stated reason:** `dba_dwh_specialist` — no data or SQL statement changes under either answer (§8). **No role was unavailable.** |
| Gate | `spec_specialist` re-ran the gate on `authority@c688a1b4` this phase: **FAIL, conditions C1–C13** (§4.3). Eleven are the v5 set, unchanged because the blob is unchanged; **C12** is the reviewed-blob pin the ITSO required under O-2; **C13** is new, forced by OQ-2 = A. The gate **pass** is an implement-boundary condition, not an approval precondition. |
| Gate owner | `spec_specialist` is **not registered** in this repository: `grep -c spec_specialist AGENTS.md docs/team-workflow.md` → **0** and **0**, across **four** sites — `AGENTS.md`'s role table and its seven-role planning list, `docs/team-workflow.md`'s canonical-model name list and its role-gatekeeping table — while `agents/team_lead.md` makes a `spec_specialist` pass mandatory at every phase boundary. The verdicts below are therefore issued by an **unregistered role**; `T0` registers it at all four sites and **must land before `T1a`'s first commit**, and does not retroactively authorise any verdict. |
| Competing request | `docs/plans/acpgen2-plan.md` stays withdrawn by notice (OD-15); it is not deleted. |
| Predecessor | v6 (`0bbe670`) recorded OQ-1 and OQ-2 as the only open decisions and left them open. v5 (`7813105`), v4 (`08802a9`), v3 (`97924a0`), v2 (`9fb37dd`) and v1 are superseded; **do not cite their line numbers or hashes.** |

## 0. Revision history

- **v7 (this document)** — the plan-review return after **OQ-1 = A** and **OQ-2
  = A**. Both are closed in §5.1 and §5.2 no longer carries an open decision.
  **the ITSO's numerals are replaced by an enumerated set** (`IT-1`…`IT-11`, no
  typed total) because "seven", "nine" and "21 rows" disagreed inside one table
  (§6); **`T10` is split** into `T10a` (design intent, committed, before the
  surfaces) and `T10b` (as-built record, demo and hands-on review, after them)
  and gains the acceptance section it never had (§4.12); **Part B §7's select
  text becomes its own landing, `T1b-1a`**, because v6 gave `T6` a dependency on
  a task that never depended on `T6` and would have had the norm record keys the
  code invented (§3, §4.5); **C13** is added for the derivative rule, the
  key-set equality and the blocked-subject rule on the AA checklist (§4.3);
  `T2c`'s design seat is **restored** — it now adds an operator-facing refusal
  line — and the refusal is defined (`:N` is local, loopback TCP is a forwarded
  display that needs the grant, never echo the value, delete the grant with the
  run); `T5`'s `--help` assertions become a dispatch assertion because both hold
  today; the headless-Tk measurement turns the GUI pane check from a declared
  gap into a required in-process assertion; §4.0 gains host scope, §4.2's "the
  platform OQ-1 selects" becomes a named command, word and code; the skip
  composition is **measured by test id** and the fixed `36.7 s` figure is
  dropped; the `v1.12` occurrence set is corrected to 8 lines pre-write and 2
  post-write; `C1`, `C6`, `C9` and `C12` are made fail-able; **registration is
  four sites, not two**, and the bullet that would have carried the new row
  cites a test file that does not exist (`docs/team-workflow.md`,
  `tests/test_orchestration.py` — 0 tracked matches); `T2c` gains
  `tests/test_orchestration_state.py`, which the module it edits has never had;
  the worktree row is re-pinned and the nested-delegation claim corrected. **The
  spec gate stays FAIL at the same blob; the ITSO withholds the security set
  again; nothing is authorised.**
- **v6** (`0bbe670`) — the plan-review return after O-1/O-2; blob-bound approval, the re-pin rule, C12, headings instead of line numbers. Two decisions left open. Superseded.
- **v5** (`7813105`), **v4** (`08802a9`), **v3** (`97924a0`), **v2** (`9fb37dd`), **v1** — superseded, not citable.
- **Findings superseded, recorded not dropped:** v4's §1.5 defect rates came from `.acp-orchestrator/`, are not reproducible, and are replaced by measured code properties (§1.5). `DB-17` and `DB-21` are `T4`'s regenerator and SQL-shape scanner; `DB-20`/`DB-23` gain rule sentences. v6's "seven of seven not met", "21 rows" and "the platform OQ-1 selects" are struck as unsourced numerals and a deferred check (§1.6, §6).

## 1. Baseline, measured at `authority@c688a1b4`

### 1.1 The suite — one acceptance baseline, one cross-check, two different defects

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
→ Ran 963 tests in 35.3 s — OK (skipped=12), exit 0        [win64, CPython 3.14.7]
```

Re-measured twice this phase — by the `tester` (34.8 s and 39.8 s) and independently by the primary thread (35.3 s) — with `git status --porcelain` empty before and after every run. **The count is the figure; the elapsed time is not an acceptance figure** (host- and load-dependent), so no check in this plan pins seconds.

| Run | Platform | Result | Status |
| --- | --- | --- | --- |
| **acceptance baseline** | win64 CPython 3.14.7 (`.venv`, MSC v.1944 64-bit, Windows-11-10.0.26300) | **963 tests, OK (skipped=12)** | **OQ-1 = A: this is the baseline every check uses** |
| cross-check | POSIX CPython 3.14.4, `git archive a116679` export, `umask 077` | 963 tests, OK (skipped=4) | recorded, never an acceptance result |
| cross-check | the same, default umask | 963 tests, **32 failures, 1 error** | `BLK-POSIX-FIXTURE` (§4.14) |

The composition is **commit-scoped**: `T5` removes the static-scan skip and
`T11` adds a module. The POSIX figure "4 skips, of which 3 are `git archive`
export artefacts" remains **claimed**: the POSIX interpreter has no `yaml`, so
it cannot re-run that suite.

**The POSIX failures are one fixture defect, not thirty.** `tests/test_acpgen_discovery_live.py` writes `conn.yaml` with `write_text` and never `chmod 0600`; `acpgen/config.py:258 file_mode_ok` refuses it on POSIX. **Correction to v6 and to the operator's question: `file_mode_ok` is defined in `acpgen/config.py:258`, not in `discovery.py`** (which consumes the verdict, and `deploy.py` consumes it a second time).

**What that defect does *not* mean — the correction that matters.**
`config.file_mode_ok` takes `platform` as a parameter, and
`tests/test_acpgen_discovery_live.py::FileModeTests` asserts `0o600`/`0o400` →
`OK`, `0o640`/`0o604` → `REFUSED_WORLD_READABLE` and `nt` →
`UNSUPPORTED_PLATFORM` **unskipped, on win64**. The source-view guard is
therefore covered on the acceptance baseline; only the end-to-end refusal
against a real POSIX filesystem is not. That residual risk is registered with
the fixture defect in `BLK-POSIX-FIXTURE` (§4.14) so the same code cannot stand
in for two different controls.

**Never citable again:** **925** (a checkout excluding two then-untracked modules), **955** (`T0`'s struck quarantine), **956** (`a116679`'s insertion total), **36.7 s** (one run, presented as a property). 963 is a point measurement at one blob on one interpreter; `T11` adds a module, so the total rises.

### 1.2 What is already implemented

| Part | State | Evidence |
| --- | --- | --- |
| A (control plane) | 15 modules, component `1.11.0`; L1–L5 and v1.6–v1.11 shipped; the v1.12 renderer and v1.13 GUI-follow amendments **landed as code at `a116679`**; the §16.12 About entry exists | `python -m orchestration --version` → `1.11.0`; `orchestration/monitoring_gui.py` |
| B (generator) | **23 modules** today (`24` once `gui.py` lands), component `2.3.0`; L1–L6 shipped; `gui` declared, dispatched to `_unimplemented` | `acpgen --version` → `2.3.0`; `acpgen/cli.py` declares `gui` with its `--port` option |

`acpgen --help` already lists `gui`, and `acpgen gui --help` already exits 0
with `--port` — measured this phase, which is why `T5` cannot treat those two
assertions as red-first (§4.11).

### 1.3 The three absorbed commits — ratified by the operator, with an evidence inventory

| Commit | What it did | Disposition after O-1 = ratify |
| --- | --- | --- |
| `69902f5` | restored `spec/acpgen.spec` to the 2489-line merged content, preserving the 292-line `acpgen2 v1.0.0` blob at `32a998d:spec/acpgen.spec` | **Done**, authorised by the OD-5 answer; `T0` records it |
| `a116679` | **published** the renderer work (`transcripts.py` +138, `external.py`, `monitor.py`, `monitoring_gui.py`, two test modules of 30 and 8 tests, two `docs/tasks/` notes) **and amended the authority by 75 lines** (v1.12 renderer, v1.13 GUI follow, §13 rows, Part A Status row) | **Ratified as baseline**, with two reviews pinned to that exact SHA |
| `61a24be`, `37e826e` | amended `agents/team_lead.md` by two lines (OD auto-resolution) and added a 19-line **v1.14 governance amendment** to the authority | **Ratified as baseline**; the 19 lines are repaired as C10 |

**What the ratification rests on — split by commit, because the three are not equally covered.**

| Evidence | State | Where |
| --- | --- | --- |
| `tester` re-measure at `a116679` (963 tests, OK, tree identical before/after) | **exists**, win64; the POSIX cross-check with its two caveats also exists (§1.1) | this plan, §1.1 |
| `itso` assessment of `a116679` | **exists as a read-only assessment recorded in this plan's §8**, and **does not exist as a repository artifact** | §8 |
| Written disposition record `docs/tasks/absorbed-commit-a116679.md` | **does not exist yet**; `T0` writes it, owner `tester`, reviewer `itso`, pinned to `a116679` | `T0`, §4.1 |
| `61a24be`, `37e826e` reviews | **none**; their compensating control is `C10` in `T1b-1` | §4.3 |

The verdict those records must carry verbatim is **"authorised as present, not as conformance"**. The ratification is **not a security exception**: OD-8 stands, the ITSO's rule-2 precedence is not overridden, the security verdict stays **FAIL**, and the unmet conditions travel into the enumerated `IT-` closure rows. The Lead's reasoning, applied rather than assumed: the branch is published, `AGENTS.md` bars force-pushing it, a revert would delete 94 lines of normative text that Q1, Q3, OD-8 and OD-16 rely on, and both `team_lead.md` and `agents/spec_specialist.md` bar the silent deletion a revert implies. The residual defect was **authorisation, not content**; the operator has supplied the authorisation.

**Consequence for every check below:** no acceptance check reads `.acp-orchestrator/`, none pins a worktree hash, and every spec quotation is a **heading plus a quoted sentence**, reduced to `authority@c688a1b4`.

### 1.4 Identifiers in play — anchored by heading, never by line

| Id | Subject | State after this plan | Anchor in `authority@c688a1b4` |
| --- | --- | --- | --- |
| release `v2.3.0` | the only row `SPEC_VERSION_RE` may match | unchanged | front-matter row `Version` |
| Part A component `1.11.0` | **8 literals** (measured: 8 lines) | moved in one commit to `1.15.0` by `T1b-2` | Part A block row `Component version` (`1.11.0 (Part A; independent)`); the Part A version-history note; §12's `--version` sentence; §16.12 `Embedded version`; three §20.1 rows; the `S1-02` record |
| Part B component `2.3.0` | one literal | unchanged, and must keep differing from the Part A cell | Part B block row `Component version` |
| `v1.10` | backend stderr (also in the Part A header trail) | §13 row missing → `T1b-1` | §16.10 heading `(v1.10 — normative)` |
| `v1.11` | Runs/Threads reorder + vibe-only backend (**two** sites) | §13 row missing → `T1b-1` | §16.11 heading; Part A version-history note |
| **`v1.12`** | **two claimants**: §16.12's version embedding **and** the renderer | §16.12 **keeps** `v1.12`; the renderer becomes **`v1.15`** (`T1b-1`) | §16.12 heading vs the Part A amendment trail and §5.2's `v1.12 (next version)` bullet |
| `v1.13` | GUI follow | stands | Part A amendment trail; §16.9 sub-headings |
| `v1.14` | governance: OD pre-check and auto-resolution | stands; repaired by C10 | Part A amendment trail |
| **`v1.15`** | the renderer block, after reassignment | free until `T1b-1` (measured: 0 occurrences) | — |
| **`v1.16`** | the Part C extraction, recorded as `S1-20` | free; **no §13 row** (structural, not a capability) | — |
| **`S1-21`** | **new**: the Part B §7 select-text amendment | written by `T1b-1a`; **requirement IDs only, no version token and no §13 row**, because Part B's increments have no status column and a Part B version token would breach §20 V1/V6 | the `S1` record block and the Part B Status row |
| `already-modelled` | the status vocabulary | `T1b-1a` transcribes the measured set, correcting §7's `already modeled` | `acpgen/selection.py` (`STATUS_NEW`, `STATUS_MODELLED`, `STATUS_CHANGED`) |

The `v1.12` reassignment repairs a duplicate identifier, so it needs no operator decision; it needs a record, which `T1b-1` writes in the header trail and at §16.12. **Blast radius, measured:** `grep -c 'v1\.12'` at `37e826e` → **8 occurrences on 8 lines** in the authority, 10 code docstrings in `orchestration/` (`external.py` 1, `monitor.py` 2, `transcripts.py` 7), 4 in `tests/test_orchestration_transcripts.py`, 1 in `spec/acpgen.spec`; the remainder is frozen history.

### 1.5 What the committed renderer actually does — measured, not claimed

v4's rates are not reproducible and two are refuted by the code at HEAD. They are replaced by code properties, re-measured at `authority@c688a1b4` by the `developer` and the `tester`:

| Design condition | State | Evidence |
| --- | --- | --- |
| one readable labelled line per record | **partly** | `render()` emits one element per record, but label-only lines survive: `14:10:43 <- item/completed  AGENT ` with an empty body |
| no empty `AGENT`/`THOUGHT` body | **partly** | `_chunk_text` reads `text`, a `content` dict, or a list of such, and **is called only from the update path**; `_render_item` still reads `item.get("text")` only |
| `TOOL` carries status, kind and title | **partly** | status falls back to the update top level; **kind and title do not** → `TOOL [completed] id=c1`; the item path still emits the **superseded** `TOOL <name> <args>` shape |
| stderr through the same clip | **unmet** | `render()` appends `record.get('payload','')` raw; a 600-character payload renders a 618-column line |
| one record, one physical line | **unmet** | a stderr record containing `\n` renders **2** lines; `clip()` collapses whitespace for every other field, `monitoring_gui.format_tail_line` does not |
| 80-column soft budget | **unmet** | no `fit()` and no width parameter anywhere in `orchestration/`; `MAX_TEXT = 200`; measured `USAGE` line 108 columns, `PERMISSION` line 131 |
| four transcript states distinguishable | **partly (1 of 4)** | absent → `WorkflowError("No transcript at {path}.")`, and it prints a local path; present-but-empty → `views` claims absence; present-but-unparseable → silently skipped, no warning; non-JSON → bare clipped text, no `RAW` label |
| no secret on any surface | **unmet** | `views.transcript_text` (the CLI pretty path **and** the MCP tool) and `monitor._tail_reset` render records unredacted; only the delta path redacts. Key set is **8** names, never passed through the pattern stage on a string value |
| zero tests on any of it | **measured** | `grep -ci redact` on the three orchestration test modules → 0/0/0; no secret fixture; the one ANSI assertion uses `"x" * 500`, which contains no control byte |

**Four conditions are partly real and five are not.** The `T2` premise is therefore "make the format table true and testable", not "implement from scratch" — a five-function refactor.

### 1.6 Claims refuted in this phase

- **"`file_mode_ok` lives in `acpgen/discovery.py`."** It is `acpgen/config.py:258`, called from `discovery.py` and from `deploy.py`.
- **"The POSIX defect strips the file-mode guard of coverage."** Refuted: the
  guard takes `platform` as a parameter and both branches are asserted unskipped
  on win64.
- **"The ITSO raised seven conditions" / "seven of seven not met" / "21 rows".** Three numerals disagreed inside one table; the set is enumerated as `IT-1`…`IT-11` in `T0`'s note and every total is a derivation, never a typed numeral.
- **"`T6` can proceed on `T1b-2`'s §7 text."** `T1b-2` never depended on `T6`, and `T6` was scheduled in the first wave — a dependency cycle in prose. §7 gets its own landing, `T1b-1a`, before `T6`.
- **"`T10`'s design obligation is discharged by reviewer seats."** With OQ-2 = A the obligation is a task with a committed artifact, and `docs/design/` does not exist.
- **"`build/previews/design/` can hold the demo."** `/build/` is git-ignored (`.gitignore`), so a preview there is unauditable; the demo and its expected output are committed under `docs/design/`.
- **"Nested delegation is unavailable in this client."** False: this client spawns children and `docs/team-workflow.md` instructs the Lead to do exactly that. A generic child cannot delegate further, which is why the fan-out is one level deep from the primary thread.
- **"The `v1.12` occurrence set is §16.12 plus the trail plus seven renderer sites."** Measured: 8 occurrences on 8 lines before the write (including the Status row), **3** after it — the rename record in the Part A trail, §13's row for the token, and §16.12's heading (`V-6`: the plan said 2; measured at the v2.3.0 implement pass, `grep -c 'v1\.12' spec/acpgen_and_monitor.spec` → 3).
- **"`already modeled` vs `already-modelled` is a free choice."** The code closes the set; §7 records the measured words.
- **"`tkinter` is absent from the acceptance environment."** Measured: Tk 9.0 constructs headless with `wrap="word"` and `xview() == (0.0, 1.0)`, so the pane check is required in-process.

### 1.7 What the two answers changed, stated once

| Answer | What it settles | What it does not settle |
| --- | --- | --- |
| **OQ-2 = A** | That the design deliverables are in scope, owned by `T10a`/`T10b`, reviewed by `analyst` and `team_lead`, with committed artifacts | It does not make a design artifact normative, does not license a WCAG claim that `BLK-WEB-RENDER` denies, and does not let the checklist replace an assertion (§4.3 C13, §4.12) |

## 2. Scope

**In scope** — each item is an unmet normative requirement of the request, a defect measured above, or work the operator has authorised:

1. **Hygiene and governance record** — the `spec_specialist` row at **all four registration sites**, the Part C owner, the standing blob-pin rule, the withdrawal notice, the absorbed-commit record (`T0`).
2. **One authority** — repoint the readers, amend the frozen-seam clause, retire `spec/acpgen.spec`, enable the authority-uniqueness control (`T1a`, two commits).
3. **Spec truth-up before the code** — the label set, the identifier reassignment, requirement IDs in the amended blocks, the Part C extraction with its English translation, the citation sweep, the `v1.14` repair (`T1b-1`), and **Part B §7's select text as its own landing before the code that implements it** (`T1b-1a`).
4. **Renderer conformance** — capture-shape reader completion on both paths, one redaction invariant, control-byte strip, stderr clip, one physical line per record, width fit with the preserved-token floor, one renderer for four surfaces (`T2`), with its evidence layer (`T3`).
5. **Free-text redaction detector** — a closed key set and a closed shape set written in the authority, derived from one source and wired (`T2b`).
6. **Sandbox env** — default-deny allowlist handed to the spawn, a run-scoped grant for the display variables, and a defined refusal for the display itself (`T2c`).
7. **Part B L7 — `acpgen gui` and `/about`** (`T5`).
8. **Confirmed generator defects** `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23`, one golden regeneration, and the `--target all` closure that shares it (`T4`+`T7`, one commit).
9. **`DB-16`** — the hub/link uniqueness ruling, its enforcement, the §15.6 contradiction (`T8`).
10. **`select --interactive`** (`T6`).
11. **Spec truth-up after the code** — code-dependent sentences, the width norm, the component value and the coupling rule (`T1b-2`), the agreement test (`T1b-3`), the **reviewed-blob pin** (`T11`).
12. **Documentation, changelog, release note**, including in-place correction of the two published notes (`T9`).
13. **Design deliverables** for the operator-facing surfaces (`T10a`, `T10b`) — **in scope by OQ-2 = A**.

**Four scope additions, and the authority each rests on — approval authorises them:**

| Addition | What forces it | Cost |
| --- | --- | --- |
| **Run-scoped grant of the three display variables** instead of a static allowlist entry | `team_lead.md` precedence rule 2: an ITSO position is never overridden; the ITSO measured that a static entry hands every sandboxed agent synthetic input, clipboard and screen capture | one persisted grant, one flag, one refusal line, and a §19 amendment landing **with** `T2c` |
| **C5's 80-column norm for Part A** | OD-16 A, an operator answer | one Part A norm clause plus a preserved-token floor; the request does not source it and the plan says so |
| **`T10a`/`T10b` design deliverables** | **OQ-2 = A — an operator authorisation, not a rule that forces scope.** `agents/product_designer.md` labels its deliverables "mandatory **when assigned**", so it binds their content and review, never their inclusion | committed `docs/design/` pages, a checklist with evidence classes, a demo and a hands-on record, for five surfaces |

**Out of scope, as decisions rather than omissions:** the `acpgen2` direction
(OD-15); building the Part A §12 suite (OD-14); rebuilding Part C (it is
delivered; only its normative home moves); implementing the parked `v1.13`
amendment (it landed at `a116679` and is ratified as baseline); deleting or
rewriting any published commit; a document-wide RFC 2119 retrofit (C3 is
amendment-scoped);

## 3. Task order and ownership

One writer **per token class and per file at a time**; where two tasks touch one
file or one class they are sequenced and the plan says so.
`docs/team-workflow.md` is written by `T0` (the two registration sites only) and
then by `T9`; `docs/README.md` is written by `T1a` and read by everyone else.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **T0** | Bookkeeping and governance record: `spec_specialist` registered at **four** sites — `AGENTS.md` role table **and** its seven-role planning list, `docs/team-workflow.md` canonical-model name list **and** role-gatekeeping table — replacing the bullet that cites a test file which does not exist; the Part C owner line; the standing rule that a write touching the security clause set voids the ITSO verdict until re-review at the new blob; the withdrawal notice; the absorbed-commit record; the **enumerated** `IT-1`…`IT-11` set. **No quarantine, no `git restore --staged`, no file moves** | `documentalist` | `AGENTS.md`; `docs/team-workflow.md` (the canonical-model name list and the role-gatekeeping row only); `docs/plans/acpgen2-plan.md` (notice only); `docs/tasks/plan-hygiene.md`; `docs/tasks/absorbed-commit-a116679.md` (owner `tester`, reviewer `itso`) | OD-10, OD-15, O-1 | `team_lead`, `itso`, `spec_specialist` |
| **T1a** | Authority switch, **two commits on one branch, one unpushed window**: commit 1 repoints `delivery.spec_release` to the authority through one named constant, amends Part B §20.1 V4 and Part A §11.1, repoints the path constants in the three test modules and the two operator messages, adds the authority section and the correction-notice convention to `docs/README.md`, seeds `tests/test_spec_authority.py`; commit 2 retires `spec/acpgen.spec` and enables the uniqueness assertion | `documentalist` | `orchestration/delivery.py`, `orchestration/__main__.py` (path constant only); the authority's front matter and §11.1/§20.1; retirement of `spec/acpgen.spec`; `docs/README.md`; `tests/test_acpgen_packaging.py` (path constant and message only), `tests/test_orchestration_delivery.py` (path constant only), `tests/test_spec_authority.py` (new); `docs/tasks/spec-authority.md` | `T0`; OD-1 B, Q2 | `spec_specialist`, `architect`, `tester`, `product_designer` |
| **T10a** | **Design intent, committed before the surfaces**: `docs/design/` pages for the five operator-facing surfaces — the `select` prompt, the `generate` summary, the two `generate` refusals, `/` and `/about` — each labelled **design intent, surface not yet shipped**; the component inventory with its seven states; interaction guidelines with the keyboard shortcut map and the **error-message tone guide**; the WCAG 2.2 AA checklist where every row carries an evidence class (§4.12). Quoting no string that does not yet exist | `product_designer` | `docs/design/*.md` (new) | `T1a` | `analyst`, `team_lead` |
| **T1b-1a** | **Part B §7 select text as its own landing, before the code it constrains**: the key map, the measured status-word set and its one spelling, the header literals, the two distinct empty sentences, the non-TTY refusal **cross-referenced** to §5.2 rather than restated, the §15 item 2 acceptance annotation with its owner and reopen condition, `S1-21` and the Part B Status-row clause. Requirement IDs only — **no version token, no §13 row** | `documentalist` under `spec_specialist` text and `T10a`'s intent | the authority's Part B `## 7. Table selection` block, its §15 item 2 and Status row, the `S1` record; `docs/tasks/spec-truthup-select.md` | `T1b-1`, `T10a` | `spec_specialist`, `product_designer`, `analyst`, `architect` |
| **T2** | Renderer conformance: reader completed on **both** paths, one redaction invariant across reset and delta, control-byte strip and whitespace collapse **inside `clip()`**, stderr clip, one physical line per record, width fit with the preserved-token floor, one renderer for four surfaces (`format_tail_line` deleted), the width plumbed to the CLI **and** the MCP tool, the `v1.15` docstring re-citation. **Freezes its format table in its own note** | `developer` | `orchestration/transcripts.py`, `external.py`, `monitor.py`, `monitoring_gui.py`, `views.py`, `mcp.py`, `__main__.py` (width plumbing, after `T1a`); `docs/tasks/transcript-renderer.md` | `T1a`, `T1b-1`, OD-3, OD-8 | `itso`, `product_designer`, `tester` (a session other than `T3`'s author) |
| **T2c** | Sandbox env: default-deny allowlist handed to the spawn, a **run-scoped** grant for the display variables that is deleted when the run ends, the **defined** display refusal (`:N` local; loopback TCP is a forwarded display requiring the grant; non-loopback refused; the value never echoed), `XAUTHORITY` grantable only with an explicit display grant, the §19 amendment in the same commit, and a set-equality test | `developer` | `orchestration/sandbox.py`, `acp.py`, `backends.py`, `state.py`, `__main__.py` (the flag, after `T2`), `mcp.py` (its second `sandbox_run` caller); the authority's §19; `tests/test_orchestration_sandbox.py` (new), `tests/test_orchestration_state.py` (new — the module it edits has none); `docs/tasks/sandbox-env.md` | `T1a`, `T2`, OD-17 | `itso`, `tester`, `product_designer` |
| **T3** | Renderer evidence: stored-not-captured fixture builder, reset/delta sentinel, planted violations, control bytes, six-producer equality, the skip set asserted against a declared constant, the corrected control-byte fixture, and the module docstring's stale `v1.12` | `tester` | `tests/support/` (builder), `tests/test_orchestration_transcripts.py`; `docs/tasks/transcript-evidence.md` | `T2` | `team_lead`, `itso`, and a **second `tester` session** (§4.10) |
| **T5** | L7 — `acpgen gui`, `/about`, the dispatch assertion that makes the `--help` checks non-vacuous, the skip-free replacement of the unlanded-handler test, and the stale `task G1` label in `tests/test_static_scans.py` | `developer` | `acpgen/gui.py` (new), `tests/test_acpgen_gui.py` (new), `tests/test_static_scans.py`, `tests/test_acpgen_packaging.py` (the unlanded-handler test only, after `T1a`); `docs/tasks/L7.md` | `T1a`, OD-11 | `tester`, `itso`, `product_designer` |
| **T6** | `select --interactive`, including the key-input helper it needs | `developer` | `acpgen/selection.py`, `acpgen/presentation.py` (key and TTY helper), `tests/test_acpgen_selection.py`; `docs/tasks/select-interactive.md` | `T1a`, **`T1b-1a`** | `analyst`, `product_designer`, `tester` |
| **T8** | `DB-16` ruling, enforcement and the §15.6 contradiction record | `dba_dwh_specialist` (`architect` reviews) | `docs/tasks/hub-key-uniqueness.md`, `tests/test_acpgen_hub_uniqueness.py` (new) | `T4`+`T7`, OD-6 | `architect`, `team_lead` |
| **T4**+**T7** | **One synchronized commit, `T4` the sole golden writer.** `T4`: `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23`, the fixture-header citations, the new refusal copy rendered through the existing `presentation` tokens (**no edit to `presentation.py`, which is `T6`'s**), and `acpgen/sqlgen.py`'s docstring citing the retired spec. `T7`: `--target all` closure, its summary and `out/` tree, and the seven committed L3/L4 assertions that pin them — re-pinned here, after `T7`'s code change and before the single regeneration | `developer` | `acpgen/sqlgen.py`, `validate.py`, `generate.py`, the call sites `T7` enumerates, `tests/fixtures/golden/**`, the six `tests/fixtures/**/acp_model.yaml` header lines, the seven L3/L4 assertion sites, `tests/test_acpgen_sql_validity.py` (new); `docs/tasks/sql-golden-defects.md`, `docs/tasks/generate-target-all.md` | OD-12; `T1a` | `dba_dwh_specialist`, `tester`, `product_designer` |
| **T10b** | **As-built record, demo and hands-on review**: wireframes of the shipped output in their **own** pages (never rewriting `T10a`'s), the committed demo with its expected output, and the review record with commands, viewport widths and one disposition per friction point | `product_designer` | `docs/design/as-built/*.md` (new), `docs/design/demo/` (new), `docs/design/review.md` (new) | `T2`, `T5`, `T6`, `T4`+`T7`, `T10a` | `analyst`, `team_lead`, `tester` |
| **T1b-2** | Code-dependent spec text and the component value: the redaction invariant where the renderer's reviewers read it (C4), Part A's console width rule with its three-step clip order (C5), §5.2's four state sentences, the `DB-20`/`DB-23` rule sentences, the false `tests/` sentence, the §12 unmet list, the §13 key→subject statuses, **the coupling rule and the `1.11.0` → `1.15.0` bump in one commit**, V5's disambiguating sentence (C11). **It may not write §7's strings** — those are `T1b-1a`'s; it cites them by heading | `documentalist` under `spec_specialist` text | the authority's §5.2, §9.7, §10.3, §12, §13, §15.6, §16.8, §16.9.4, §16.12, §20.1 and the Part A header table; `orchestration/__init__.py`; `docs/tasks/spec-truthup-format.md` | `T1b-1`, `T1b-1a`, `T2`, `T2b`, `T2c`, `T3`, `T4`+`T7`, `T8`, `T10b`, Q3 | `spec_specialist`, `product_designer`, `team_lead` |
| **T1b-3** | The agreement test: the Part A component cell, `orchestration/__init__.py` and §16.12's embedded literal agree; **four** planted violations; a self-scan forbidding the test's own literals | `tester` | `tests/test_orchestration_component_version.py` (new); `docs/tasks/component-version-agreement.md` | `T1b-2` | `spec_specialist`, `team_lead` |
| **T11** | **Reviewed-blob pin (C12)**: the authority's sha256 and line count as a declared constant, the **enumerated** security clause headings asserted present, the re-pin procedure documented, and the key-set agreement test reading the closed key set out of the authority | `tester` | `tests/test_spec_blob_pin.py` (new); `docs/tasks/spec-blob-pin.md` | `T1b-1`, `T1b-2` | `itso`, `spec_specialist` |

**Waves:** **`T0` → `T1a` (2 commits) → `T10a` → `T1b-1` → `T1b-1a` → (`T2` ∥ `T5` ∥ `T6` ∥ `T4`+`T7`) → (`T2b` ∥ `T3` ∥ `T8` ∥ `T10b`) → `T2c` → `T1b-2` → `T1b-3` → `T11` → `T9`.** `T2`/`T3` are one gate (§4.10); `T4`/`T7` are one commit; `T2c` owns the §19 text it changes; `T1b-1a` precedes `T6` so the prompt cannot invent the keys the norm records.

**Sequential (never simultaneous) ownership:** `AGENTS.md` — `T0`; `docs/team-workflow.md` — `T0` → `T9`; `tests/test_acpgen_packaging.py` — `T1a` → `T5`; `orchestration/transcripts.py` — `T2` → `T2b`; `orchestration/__main__.py` — `T1a` → `T2` → `T2c`; `orchestration/mcp.py` — `T2` → `T2c`; `orchestration/presentation.py` — `T6` only; **the authority — `T1a` → `T1b-1` → `T1b-1a` → `T2c` (§19) → `T1b-2`**; `docs/design/*.md` — `T10a` → (`T10b` writes its own `as-built/` pages and `review.md`, never `T10a`'s files).

**Design impact register — re-derived for v7, in both directions.**

| Task | Design impact | Deciding consequence |
| --- | --- | --- |
| `T0` | **no** | bookkeeping, a governance record and rule sentences; no console string, widget or page |
| `T1a` | **yes** | operator-facing messages name the spec path; `docs/README.md` gains human-facing authority and tombstone text |
| `T1b-1` | **yes** | its design weight is the closed label set and the translation (the nine §1.5 conditions have no other norm home) |
| `T1b-1a` | **yes, and it is the norm home** | the prompt's key map, status words, header row and two empty sentences become normative before the code exists |
| `T1b-2` | **yes** | the width rule, the four §5.2 state sentences, and the version the About entry shows |
| `T2` | **yes** | the terminal experience itself |
| `T2b` | **yes (narrow)** | what a user sees masked, and the masked form `key: ***REDACTED***`; `***` stays the form for stored `command` values |
| `T2c` | **yes (narrow) — corrected from v6's "no surface"** | it now emits one operator-facing refusal line beside the display grant; copy written by the `developer`, reviewed by `product_designer`, shape taken from §5.2 item 16 |
| `T3` | **no** | test-only artefacts; it may not change a rendered string — the format table is `T2`'s |
| `T4`+`T7` | **yes (narrow)** | two refusal messages and the `generate` summary |
| `T5`, `T6` | **yes** | a new loopback GUI and its pages; a new interactive prompt with its own state |
| `T1b-3`, `T11` | **no surface** | tests only; `T1b-3` guards a *displayed* value, which `/about`'s check asserts independently |
| `T8` | **no** | rule text, golden DDL and a note |
| `T10a`, `T10b` | **yes, and they produce the deliverable** | wireframes, key map, component inventory, tone guide, AA checklist, demo and hands-on record |
| `T9` | **yes** | every page advertising a refusing command |

## 4. Acceptance checks

Each row is a runnable preview under `build/previews/<task>/` (git-ignored) against a **pinned blob**, except the design demo, which is **committed** under `docs/design/demo/` because `/build/` is ignored. No check reads `.acp-orchestrator/`; every fixture is synthetic; a spec citation is `authority@<sha256-12>` plus a **heading and a quoted sentence**, never a line number. **A check that cannot fail is not a check** (§4.13).

### 4.0 Baseline currency, the re-pin rule, and host scope

The unit of truth is the **spec blob**: sha256 plus line count, with the commit as its locator. Today `authority@c688a1b4` = 2667 lines = `37e826e:spec/acpgen_and_monitor.spec`, re-measured identical at `0bbe670`.

1. **Before every landing that touches `spec/`** — each `T1a` commit, `T1b-1`, **`T1b-1a`**, `T2c`'s §19, `T1b-2`, `T11`'s re-pin, and the `T2`/`T3` synchronized commit — the writer records `git rev-parse HEAD`, the blob's sha256 and line count, and whether it differs from the previous pin.
2. **A spec-quoting check and a gate verdict are valid only for the blob they name.** If the blob moved, the check is re-run and the verdict re-issued (C9) before the task's result is recorded; an approval taken on the old blob is void for the new one.
3. **Code-only checks** (`T2`, `T2b`, `T4`+`T7`, `T5`, `T6`, `T8`) keep their result across a spec write, but their citations are re-anchored by heading, never by line, **and their result is valid only on the acceptance host** — win64 CPython 3.14.7, default umask (OQ-1 = A).
4. **At the implement boundary the operator re-checks the pin**; on a mismatch the plan is re-based and the gate re-run before `T1a` starts. The boundary record carries the blob sha256, line count, `git rev-parse HEAD`, **interpreter version, platform and umask**.
5. This is O-2 recorded: the spec writers keep running and `spec/` is **not** frozen. `team_lead.md` rule 11 makes a phase that began before a spec change invalid until the gate passes; O-2 replaces the **phase re-run** with a per-write re-pin plus a gate re-run before the next landing. That is an **operator relaxation** of rule 11, recorded as such — not a reinterpretation — with the residual risk that a write lands inside `T1a`'s two-commit window.

### 4.1 T0 — bookkeeping, and the enumerated condition set

`git cat-file -e 32a998d:spec/acpgen.spec` succeeds, that blob is **292 lines** with sha256 `789baa78…`, and `git show :spec/acpgen.spec` equals `HEAD:spec/acpgen.spec`. **Registration is asserted at four sites:** `grep -c 'spec_specialist' AGENTS.md` → **2** (one table row, one prose name in the planning list) and `grep -c 'spec_specialist' docs/team-workflow.md` → **2** (one canonical-model name, one role-gatekeeping row); the bullet those rows replace no longer cites `tests/test_orchestration.py`, which does not exist (`git ls-files tests | grep -c 'test_orchestration.py$'` → 0). The Part C ownership line names `developer` as accountable owner and `itso` as redaction reviewer. A standing rule sentence records that a write touching the security clause set voids the ITSO verdict until re-review at the new blob. `docs/plans/acpgen2-plan.md` carries a withdrawal notice naming this plan.

**The ITSO condition set is enumerated, never counted:** `IT-1`…`IT-11`, one row each, with source finding, subject, owner task, evidence and reopen trigger; every later total is a derivation of that list (§6's row count included). The absorbed-commit note `docs/tasks/absorbed-commit-a116679.md` carries, **per commit**: SHA, dates, `git show --stat`, per-file `--numstat`, the spec blob's sha256 and line count before and after (`a116679` → 2648 lines; `37e826e` → 2667, `c688a1b4…`), and that later commits touch no code (`git diff --name-only a116679 37e826e` → `CHANGELOG.md`, `agents/team_lead.md`, the authority; `a116679..0bbe670` adds only this plan). For the suite it carries the exact command, interpreter **version and platform**, the umask caveat of §1.1, the count, **the 12 skip ids with their four reason strings**, and which skips are environment artefacts. For the reviews it carries reviewer role, session, files read, and a verdict **per normative sentence** of the 75 added lines, with the ITSO's planted-violation results; it names what was **not** verified (rendered Tk, real TTY, Oracle-backed paths) and quotes "authorised as present, not as conformance". The live writers are recorded as a note, not a check.

### 4.2 T1a — authority switch and retirement

`grep -rl '^| *Version' spec/` → **exactly one match, in the file `delivery.spec_release` resolves**; a `Component version` header in another spec does not match the pattern. With the authority renamed in a temp copy, `spec_release()` returns `None`; a planted-violation meta test copies `spec/` into a temp tree, adds a second `Version` row, and turns red. `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` → `v2.3.0` **and the resolved path is asserted too**. `git ls-files spec/` → three paths; `test -e spec/acpgen.spec` → exit 1. `orchestration/delivery.py`'s diff is confined to the `spec_release` docstring, its path operand and one new module constant; `SPEC_VERSION_RE` is byte-identical. `tests/test_orchestration_delivery.py` changes by **exactly 1 insertion, 1 deletion** (the path constant), assertion block byte-identical. `tests/test_acpgen_packaging.py` keeps the `__version__` assertion reading file text, and its component-row cardinality assertion still sees exactly **2** rows. **Suite green on the acceptance baseline:** `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` → `Ran 963 tests`, `OK (skipped=12)`, exit 0, `git status --porcelain` empty; the skip set equals the declared 12 ids; **no claim is made for any other host** (§4.14). Both commits land **unpushed in one window**: `delivery.py`'s literal path means commit 2 alone would return `None`.

### 4.3 The thirteen gate conditions

| Condition | Source | Lands in | Check |
| --- | --- | --- | --- |
| **C1** one closed label set, one shape per label; `TOOL <name>` superseded on **both** render paths; the malformed `[ERROR \|WARN ]` token reconciled with §16.10; absent fields print `-`; missing timestamp prints `--:--:--`; the `RAW` label defined and implementable | request §5.2/§16.8/§16.10 | `T1b-1` | set equality by heading; **`TOOL <` occurs exactly once in the authority, inside the supersession sentence, which SHALL quote the superseded token**, and the §5.2 label enumeration lists the replacement label instead of `TOOL <name>`; `_render_item` on a fixture carrying the old shape emits no `TOOL <name>` line; two meta tests — deleting the supersession sentence reddens the first check, restoring the old `_render_item` branch reddens the second |
| **C2** one identifier per normative block: renderer `v1.12` → `v1.15`, `S1-20`, **`S1-21`** for §7, §13 rows for `v1.10`, `v1.11`, `v1.14`, `v1.15` **keyed by subject**, the Status row naming both namespaces | measured duplicate | `T1b-1`, `T1b-1a` | per-block uniqueness, not per-section; the `v1.15` row quotes the renderer block and the `v1.12` row quotes §16.12; row-key set equals delivered-id set; the `v1.12` check is an **occurrence set** (§4.4); **§7's block carries requirement IDs only — no version token and no §13 row**, because Part B's increments have no status column and a Part B token would breach §20 V1/V6 |
| **C3** requirement IDs, one RFC 2119 keyword and one acceptance criterion **inside the amended blocks**, with the document-wide absence recorded **out of scope** | `agents/spec_specialist.md` §1.2/§1.4/§1.5 | `T1b-1`, `T1b-1a` | zero uppercase `MUST/SHALL` today, so the condition is amendment-scoped by decision; each amended block — including §7's — carries an ID, a keyword and a check; one out-of-scope sentence names the retrofit |
| **C4** "Redaction is unchanged" made true, or the code fixed | request §16.5/§16.8, refuted by measurement | `T1b-1` (invariant, closed key and shape sets) + `T2`/`T2b` (code) + `T1b-2` (measured sentence) | the sentence, `views.transcript_text` **and** `monitor._tail_reset` agree; the masked form `key: ***REDACTED***` is norm text; the key set is derived once and `T11` asserts the authority still lists it |
| **C5** Part A console width rule | **operator addition** (OD-16 A), not request-sourced | `T1b-2` | one clause citing Part B §5.2 item 8; a **soft budget** — 80 for `transcript`, `--follow` and MCP, the GUI pane keeps `wrap="word"`; a preserved token alone over 80 is emitted whole on one line; three-step clip order; a line over 80 exists **only** when it carries a declared preserved token |
| **C7** the self-citations, the self-link and the dead link | request §15, Q2, `S1-19` | `T1b-1` | an exact **occurrence set**: which of the 8 lines change (7, not 6), which one is the rename record (`S1-19`'s own line), that the false `[spec/acpgen.spec](acpgen.spec) — this file` self-identification is gone, and that the `../tests/test_orchestration.py` link is retired |
| **C8** version self-declaration: §13 rows, the Status row, the false "no `tests/` tree is tracked" sentence (100 tracked files), the §12 unmet list, Part B References | request §12/§13 | `T1b-1` (rows, sentence) + `T1b-2` (statuses) | §13 rows exist for the delivered ids; the §12 sentence matches `git ls-files tests`; the Mermaid diagram is **dropped** — no request sentence sources it, and `grep -c 'mermaid'` → 0 |
| **C9** the verdict re-issued against the frozen blob that is approved | `agents/team_lead.md` §11 | process | the stored record per phase is **verdict + blob sha256 + line count + interpreter version + platform + umask**, because on a win64-only baseline a verdict without its host is not reproducible (§4.0.4); no renderer conformance is claimed before it |
| **C10** the `v1.14` governance amendment: requirement ID, RFC 2119 keyword, acceptance check, Status-row mention, and the statement that it is a governance amendment with no component capability | `37e826e` added 19 normative lines with none of these | `T1b-1` | the block carries an ID, a keyword and a check; the Status row names `v1.14`; §13 either carries a governance row or the S1 record says why not; the ITSO's FAIL record is quoted verbatim in `T0`'s note |
| **C11** the component-version coupling rule written once, V5 given its disambiguating sentence, the agreement requirement made normative | Q3 + the measured absence of any derivation | `T1b-2` | the rule says the component is the **highest delivered capability amendment id** (id-ordered, not delivery-ordered; governance `v1.14` and structural `v1.16`/`S1-21` excluded); V5 keeps "no test equates the component to the **release**" and adds "a test does assert it equals the Part A cell and §16.12"; `T1b-3` asserts it |
| **C13** *(new under OQ-2 = A)* the design artifacts are **derivative**, never a second source; their key set equals the norm's; no checklist row claims a subject a blocked item denies | `agents/product_designer.md` §4 and its approval condition; `agents/spec_specialist.md` §1.11 (one live text); the ITSO's blocked-subject rule | `T10a`, `T10b`, asserted by `tests/test_design_checklist.py` | **norm text:** artifacts under `docs/design/` SHALL be derivative of the authority and SHALL NOT state a key binding, state string or acceptance result the authority does not state, and each SHALL name the single authority heading it derives from. **Checks:** the key map's key set equals the set extracted from `## 7. Table selection`; every artifact carries one `Derived from:` locator resolving to exactly one heading; every checklist row carries **exactly one** verdict token from {`measured`, `proxy`, `blocked(<code>)`}; the rows for contrast, non-text contrast, 200 % text, 320 px reflow, screen-reader traversal and browser-side rebinding may be **only** `blocked (BLK-WEB-RENDER)`, and `met`/`pass`/`conforms` is forbidden beside any `blocked` token — a planted row carrying both must redden the test |

**Gate boundary, stated so it cannot drift:** compliance for the plan-review phase is *running* the gate and recording its verdict against a **blob plus sha256 plus host**; a FAIL whose conditions are carried as work does not invalidate the phase. The gate's **pass** is a condition of the implement boundary, and `T1b-1`, `T1b-1a`, `T1b-2`, `T1b-3`, `T10a`/`T10b` and `T11` each require the conditions they own to be closed. Under O-2 the verdict is re-issued at each new pin. The `spec_specialist` that issues it is **unregistered** until `T0` lands, so no verdict in this plan is attributed to a registered gatekeeper.

### 4.4 T1b-1 — content and identifiers

In the authority: zero `Règle de priorité`; the pointer is imperative and
contains none of the four forbidden words; `S1-20` exists with its five
elements; **`v1.12` is an occurrence set, measured: 8 occurrences on 8 lines
before this landing — the Status row, the Part A amendment trail, §5.2's
explorer bullet, §13's row, three sites under §16.8, and the §16.12 heading —
and exactly 3 after it: §16.12 keeps `v1.12`, the trail carries the single
legitimate rename record that quotes both tokens, and §13's row for the token
stays.** §13 rows are keyed by subject; the amended blocks carry IDs, keywords
and checks. The single-writer blast radius is declared: the **10 code
docstrings** in `orchestration/` that cite `v1.12` are `T2`'s, and `T1b-1` must
not touch them.

### 4.5 T1b-1a — Part B §7's select text

Measured sources, quoted in the note: `acpgen/selection.py`'s three status constants (`new`, `already-modelled`, `changed`) and its header tuple (`name`, `columns`, `rows`, `status`); `No object to select.` for the snapshot-empty case. **Checks:** `grep -c 'already modeled'` in the authority → **0** and the status set equals the code's, asserted as a set with a planted extra word; the header row is quoted as a literal, not as prose; **two distinct empty sentences** are declared — the snapshot-empty one already emitted, and the filter-empty sentence `T6` must add — because a single sentence would silently regress a live one; the non-TTY, empty-listing and width sentences are **cross-referenced to §5.2 items 16, 12 and 8** and never restated, since the `S1` preamble forbids two live statements of one rule; §15 item 2 (`select` works with console only, file only, and combined) is cited as the acceptance criterion with an owner and reopen condition in the `S1-14` shape, alongside `BLK-TTY-INTERACTIVE`; `S1-21` records the landing, the Part B Status row gains its clause, and the note states that §7 is the norm, `T6` conforms, and `T10a`/`T10b` cite §7 by heading. The landing records its §4.0 re-pin before and after.

### 4.6 T1b-2 — code-dependent text and the component value

Each of the eight `1.11.0` occurrences (measured: 8 lines) has a declared
disposition: the Part A cell and the version-history note move to `1.15.0`;
§12's `--version` sentence and §16.12's embedded literal move; the three §20.1
rows move; **the `S1-02` record keeps its historical quote** and gains a
supersession sentence, so the check is an occurrence **set** with one declared
historical carrier, not `grep -c '1\.11\.0'` → 0. `orchestration.__version__ ==
"1.15.0"`; `python -m orchestration --version` → `1.15.0`; The Part B cell still
reads `2.3.0` **and differs** from the Part A cell. The coupling rule is one
sentence; V5 carries its disambiguating sentence; the §12 unmet list
distinguishes delivered from still-unmet. The width clause and the four state
sentences are quoted from `T2`'s frozen table. `grep -c 'spec_release'
docs/tasks/spec-truthup-format.md` → 0. **§7's strings are not this task's**:
the note cites them by heading and its diff touches no line of that block.

### 4.7 T1b-3 — the agreement test

`tests/test_orchestration_component_version.py` compares three derived strings: the Part A cell's first token (the row annotating `(Part A`, so the cardinality of 2 stays asserted), §16.12's literal located **by heading**, and `orchestration/__init__.py` via `ast.parse`. It never calls `delivery.spec_release`, never imports `RELEASE_TOKEN`, and contains **no** `\d+\.\d+\.\d+` literal — a self-scan asserts that, **with a positive control**: a temp copy carrying a planted `1.15.0`, and one carrying it as a split string, must both redden the scan. It is written as `disagreements(spec_text, module_text) -> list[str]` with **four** planted-violation meta tests over `tempfile` copies: cell bumped alone, module left alone, §16.12 left alone, and a **duplicated heading or `Component version` row** that must redden on locator cardinality rather than pass on a first match.

### 4.8 T2 / T2b / T2c — renderer, detector, sandbox

**`T2`:** fixtures are synthetic, built by `T3`'s stored-not-captured builder. `AGENT`/`THOUGHT` bodies come from `text` **or** the ACP `content` shape on **both** the `session/update` and `item/completed` paths, and a non-text content part renders a stated placeholder rather than an empty label. `TOOL [<status>] <kind|-> <title|->` reads the payload's **top-level** and nested fields; every absent field prints `-`; a missing timestamp prints `--:--:--`; no line is label-only, blank or trailing-spaced. **One record is one physical line** — `\n`, `\r`, `\t` collapsed and `chr(27)`/`chr(7)` stripped inside `clip()`, asserted on a fixture that **contains** those bytes, with a planted-violation meta test. The stderr payload passes through the same clip. **One redaction invariant:** reset and delta share one code path — `monitor._tail_reset` renders `redact(record)` for every element, and `views.transcript_text` redacts what it reads — and no surface prints a line whose fields `redact()` would change. Width is a `fit(line, width)` step with a canonical default of no width, `80` for `transcript`/`--follow`/MCP and the pane's column width for the GUI, plumbed through `__main__.py` and `mcp.py`; **never clipped**: timestamp, direction, method, `[<status>]`, kind, title, `id=`, `optionId`, `USAGE` field names, label words, header, empty-state sentences; and a line over 80 exists **only** when it carries one of those tokens. Four states distinguishable: absent (stderr, exit 1), present-and-empty (exit 0 with the empty-state sentence), present-but-unparseable (exit 0 plus a stderr warning), non-JSON (explicit `RAW` label); none prints a filesystem path. Six producers are byte-identical for one record set at equal width — `views.transcript_text`, `transcripts.render`, `render_text_line`, `views.follow_transcript`, `external.render_external_text` and the tail queue; `format_tail_line` is deleted; `external.render_external`'s fifth shape is either routed through the renderer or named in the note as an accepted residue; `--raw` stays byte-identical to the stored redacted JSONL. **GUI:** the 300-character unbreakable token, `wrap == "word"`, no horizontal scrollbar and `xview() == (0.0, 1.0)` are **required in-process** — Tk 9.0 constructs headless in the acceptance environment, so v6's "declared a gap where `tkinter` is absent" is struck; only contrast, zoom, screen-reader traversal and browser-side rebinding stay in `BLK-WEB-RENDER`. The format table is frozen in `docs/tasks/transcript-renderer.md` and signed by `product_designer` and `tester`.

**`T2b`:** the closed key set is **read from the authority**, not hardcoded, and
each of the following has a planted fixture with a red-before-green control:
every name in that set is masked at capture **and** at read time on all four
surfaces; `redact()` applies the pattern stage to every string leaf, so
`client_secret=…`, `client_secret: …`, `my_client_secret=…` and `set-cookie: …`
are masked; the alternation is built from the same closed set, longest-first,
allowing `[_-]?` and a word-character prefix; `Authorization: Bearer <jwt>` and
`Proxy-Authorization: Digest …` are masked to end of line; a **bare scheme** is
masked; `x-api-key:` masks the value **and keeps the separator**; the flag shape
is preserved (`--password <value>` masked); **Masked form:** in transcripts
`key: ***REDACTED***`; the literal is asserted at the **entry points**, not by
importing the constant from the module under test; stored `command` values keep
the argv form `***`; a temp copy that sets the placeholder to `***` and drops
the separator must redden both assertions.

**`T2c`:** the allowlist is handed to the spawn, not merely reported — `env_keys` is not evidence. The grant is **run-scoped**: it travels through `state.py` to the `start` call site, is deleted when the run ends, and `mcp.py`'s second `sandbox_run` caller is covered; `tests/test_orchestration_state.py` is created because the module it edits has no test module and its `0700`/`0600` protection is unasserted. The check is **set equality**: `child.keys() == ENV_ALLOWLIST ∪ granted`, both granted and ungranted, with `PATH` present and a sentinel variable absent without a grant and present with it. **The display refusal is defined, not asserted by adjective:** a `:N` unix socket is local; `localhost:N`, `127.0.0.1:N` and `[::1]:N` are **forwarded displays that require the grant** — the authority requires `ssh -X`/`-Y` to work, so refusing loopback TCP would breach the norm it cites; any other host is refused; `XAUTHORITY` is grantable only together with an explicit display grant; no display and no grant is default-deny with no fallback; **the refusal never echoes the value**, because a `DISPLAY` can carry a host name, and it takes the §5.2 item 16 shape (one `Error: ` line naming cause and remedy, exit 1). The §19 amendment lands in the same commit: the three display variables are struck from the static allowlist sentence and the run-scoped grant is written there, with its own test sentence; `WAYLAND_DISPLAY` without `XDG_RUNTIME_DIR` is recorded as a named residue.

### 4.9 T3 — renderer evidence

A `tests/support/` builder writes fixtures **stored, not captured**, and its docstring says why. The sentinel lives in a rendered field of an unknown-kind payload, never on a top-level envelope key; one assertion per path × mode over the tail queue, the CLI and the MCP text; a planted-violation meta test proves the suite reddens when the reset path stops redacting; a meta test shows the old flat-`text` fixture rendering an empty `AGENT`; the control-byte fixture **contains** ESC and BEL and asserts no remnant `[31m`; one equality test covers the six producers at equal width; **the skip set is asserted by set equality against a declared 12-id constant, with a control that un-skips one test and must redden** — "the skip count is stated" is struck as prose. `T3` asserts the count rather than editing `tests/test_acpgen_packaging.py`, which `T5` owns, and it **changes no rendered string** — the format table is `T2`'s.

### 4.10 The T2/T3 gate is one blob and two independent reviews

`T2` and `T3` merge into **one** synchronized commit after fetching and merging the default branch. `T3`'s evidence is executed **twice**: at `T2`'s parent (five assertions measured red today — control bytes, `TOOL` kind/title, `USAGE` field parsing, stderr clip, reset redaction) and at the synchronized SHA (green). The `tester` authors `T3`, so the evidence is **reviewed by a second `tester` session** with the `itso`. A later commit — **or a later spec write that changes what the evidence cites** — voids both approvals.

### 4.11 T4/T7, T5, T6, T8

**`T4`+`T7`:** no `.` followed by `(`, no `[`/`]` and no bare `None|True|False` in any generated `.sql`, asserted by a **token-shape** scanner; hub and link `first_seen` group by the hash key alone with the business key projected through `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)` and both failure branches stated; `DB-19`'s `ROW_NUMBER`/`LAG` chain with `MSAT_ORDER_PRODUCT_LINE.sql` byte-identical afterwards; `DB-20`/`DB-23` refused with a coded error naming the object from the model path, so `validate` and `generate` fail identically and the refusal text is reviewed by the product designer; one `generate` produces `out/ddl`, `out/load` **and** `out/odt`; `manifest.json` names the three phases; the summary count equals `len(tree)`, asserted not pinned; `deploy --dry-run` reports `N > 0` ODT steps while an explicit `--target ddl` tree keeps `No ODT artifact to deploy.`; the seven committed L3/L4 assertions are re-pinned in this commit; `acpgen/sqlgen.py`'s docstring no longer cites the retired spec; all five `manifest.json` files are regenerated **once**, by a regenerator with `--plan`/`--write` and a round-trip test, and acceptance is a recompute-on-disk check over every entry. Both refusal strings render through `presentation`'s existing tokens; **`presentation.py` is not edited by this task.**

**`T5`:** `acpgen gui --port 8734` with four `curl` probes and the two startup lines in `build/previews/l7/`; V7 literal `127.0.0.1`; `--port` out of range → `UsageError`, exit 2, one `Error: ` line; `allow_reuse_address = False`; gate order **Host → method → token → path**; `GET|HEAD /` and `/about` → 200 with the five V11 headers and no `Server`/`X-Powered-By`; other paths 404; other methods 405 with `Allow: GET, HEAD`; **status is asserted 200 before any body assertion**; `/about` carries name, imported `__version__` and the constructor line from one declared source; **each page's `nav` carries exactly one link to `/about`, respectively one link back** — with two controls (link deleted → 0, link duplicated → 2) that must redden; **V12's ten properties verbatim** plus the in-process accessibility assertions; the reflow proxy is fail-able — neither page carries an inline `style` or a fixed `width`, **and** a temp copy carrying `style="width:960px"` must redden, **and** neither page carries colour-bearing markup, so contrast is a tested UA default rather than an untested claim; `shutdown()` leaves `fileno() == -1`, no live thread, a refused connect; `acpgen/gui.py` the single socket-importing module, importing no heavy Part B module; no `webbrowser.open`; `acpgen/cli.py` needs no edit; the unlanded-handler assertion made skip-free through a synthetic command whose handler module does not exist; the stale `task G1` label corrected. **The `--help` checks are non-regression, not red-first** — both hold today (`acpgen --help` lists `gui`; `acpgen gui --help` exits 0 naming `--port`) — so they are paired with a **dispatch assertion**: the `gui` command resolves to a real handler and no longer to `_unimplemented`, which is the state that reddens today.

**`T6`:** asserted **in-process**, not on a real terminal — the seam is a handle-level `isatty`, so the fixture reuses the existing counting-stdin pattern, run twice: with `isatty=True` the prompt states its own keys, prints the four columns with the three status words, every line ≤ 80 columns, multi-select persisted to `tables[].selected`, resumable through `answers=`; with `isatty=False`, one `Error: ` line naming cause and remedy, exit 1, **zero bytes read**. Empty match prints **the filter-empty sentence `T1b-1a` froze** and exits 0 — distinct from the snapshot-empty `No object to select.` the code already emits, so the test asserts both. No new CLI option. **Status is Partial** by construction: the code path closes, the real-terminal proof stays `NT-TTY-SELECT` / `BLK-TTY-INTERACTIVE`, and the note says so. A key-set test compares the prompt's accepted keys against the key map in §7 and reddens on a documented key the code rejects or a code key §7 omits, with a planted-key control.

**`T8`:** `docs/tasks/hub-key-uniqueness.md` records decision, measured premise, golden consequences and reopen condition, citing the golden DDL and load files by heading; the test asserts the golden DDL key list, the HK-only guard, the §10.3 rule located by heading, and the note's four fields; the note never asserts an enforced uniqueness the code lacks, and records the contradiction with §15.6 that `T1b-2` amends.

### 4.12 T10a / T10b — the design deliverables, each with a check

`T10a` lands before the surfaces can show anything and `T10b` after them; both commit under `docs/design/`, and `build/previews/design/` holds only throwaway render output, cited by re-run command, never by path.

| Deliverable | Check that can fail | Honest limit |
| --- | --- | --- |
| **Wireframes** for the five operator-facing surfaces (the `select` prompt, the `generate` summary, the two `generate` refusals, `/` and `/about`) | `docs/design/*.md` carries exactly **five** `surface:` markers, one per named surface; every non-blank line inside `T10b`'s as-built fences is byte-identical to the frozen string in the four task notes; a fourth or sixth surface, or one byte of drift, reddens | alignment and box-drawing are not machine-checkable; the honest evidence is the hands-on record at 80, 120 and 200 columns |
| **Component inventory** — every reusable component with its states | the component-name set equals a declared set and all seven states (default, hover, focus, active, disabled, error, loading) are present and non-empty per row; an empty state cell reddens | hover/active are **not applicable** to plain ASCII and must be recorded as such, not left blank |
| **Interaction guidelines** — keyboard shortcut map, error-message tone guide | shortcut-map keys ⊆ the key set `T1b-1a` froze and `T6` implements; every `Error: ` string these surfaces emit is quoted verbatim in the tone guide; animation timings are recorded as not applicable with an ESC grep as their evidence; a documented key the code rejects, or an emitted refusal missing from the guide, reddens | tone quality is a review judgement, bounded by the verbatim-string check |
| **WCAG 2.2 AA checklist** — one row per criterion, with pass/fail per item | every row carries exactly one verdict token {`measured`, `proxy`, `blocked(<code>)`}; `met`/`pass`/`conforms` beside a `blocked` token reddens; the six blocked subjects must read `blocked (BLK-WEB-RENDER)`; the heading says these are evidence classes, not a conformance score | WCAG 2.2 AA is **not claimed**; contrast, 200 % text, 320 px reflow, screen-reader traversal and browser-side rebinding stay blocked |
| **Scripted demo**, synthetic input only | committed at `docs/design/demo/`; it runs on the acceptance baseline, exits 0, and a recursive diff against `docs/design/demo/expected` is empty; drift reddens; it may not touch `conn.yaml`, a database or a live session | reproducibility is the demo's own re-run, not a captured live session |
| **Hands-on review record** (`T10b`) | `docs/design/review.md` records commit, spec blob, commands, observed output, viewport widths 80/120/200 and one disposition per friction point; field presence is asserted | the substantive judgement is the reviewer's own executed run — the author's declaration is not evidence |

`tests/test_design_checklist.py`, owned by `T10a`/`T10b`, carries the verdict-token, blocked-subject, key-set, `Derived from:` and five-surface assertions with one planted violation each.

### 4.13 The checks that could not fail

| Former check | Why it could not fail | Replacement |
| --- | --- | --- |
| "292 before the preservation, 2489 after" | the index already holds 2489 and the 292-line blob is committed | `git cat-file -e 32a998d:spec/acpgen.spec`, blob sha256 and line count, "nothing staged" |
| "`test_orchestration_delivery.py` stays green unedited" | its path constant pointed at the retired file, so it raises rather than fails | diff arithmetic on that file: 1 insertion, 1 deletion, assertion block byte-identical |
| `grep -rl` on the front-matter `Version` row across `spec/` | a legitimate `Component version` header would redden a correct act | per-file match count, the match must sit in the resolved authority, non-authority headers use a label the pattern cannot match |
| control-byte assertion on `"x" * 500` | the fixture contains no control byte | a fixture carrying ESC and BEL, `assertNotIn` on both, no `[31m` remnant, plus a meta test |
| "the note contains no test count that is not measured at that SHA" | not mechanically checkable | the note carries command, interpreter, platform, commit and tree state per figure (§4.1) |
| "`v1.12` occurs once" | a faithful rename record must contain the old token | the measured occurrence set, 8 before and 3 after (§4.4) |
| "`/about` is reachable" via V12's nav check | an empty `nav` element satisfies it | exactly-one-link counts with 0 and 2 controls (§4.11) |
| "the GUI pane wraps" | an absence assertion passes on an empty pane | 300-character token mounted, `wrap`, no x-scrollbar, `xview()` (§4.8) |
| "`acpgen gui --help` exits 0" | it already does, so it cannot redden | a dispatch assertion that the handler is no longer `_unimplemented` (§4.11) |
| "the skip count is stated with its composition" | prose, satisfied by any sentence | set equality against a declared 12-id constant with an un-skip control (§4.9) |
| "Suite green at the total measured for the platform OQ-1 selects" | it deferred an acceptance check to a question v7 closes | the named command, `Ran 963 tests`, `OK (skipped=12)`, exit 0, empty tree, on win64 CPython 3.14.7 (§4.2) |
| any checklist row reading `pass` beside a blocked subject | a document can say anything | one verdict token per row, the six blocked subjects pinned to `blocked (BLK-WEB-RENDER)`, planted-violation control (§4.3 C13) |

### 4.14 BLK-POSIX-FIXTURE — the accepted risk and its control

**The defect.** `tests/test_acpgen_discovery_live.py` writes `conn.yaml` with `write_text` and never `chmod 0600`; `acpgen/config.py:258 file_mode_ok` therefore returns `REFUSED_WORLD_READABLE` on a POSIX host with a permissive umask, which produces **32 failures and 1 error** there. The same commit is green on win64, where the verdict is `UNSUPPORTED_PLATFORM`.

**The two subjects the code now carries, kept distinct.** (1) *The fixture*: a
test defect, fixed in one line, **not authorised here** (OQ-1 = A).
`acpgen/config.py`'s POSIX branch is covered by injection and is **not** the
gap. The existing `BLK-POSIX-MODE-01/02` codes — already declared in
`acpgen/config.py`, `deploy.py` and `log.py`, with "the suite runs on a POSIX
host" as their reopen trigger — are cross-referenced rather than duplicated.

**The ITSO's wording, recorded verbatim in `T0`'s note:** "Accepted residual risk, time-bound to v2.3.0's implement boundary; `BLK-POSIX-FIXTURE` is a control, not a waiver: it changes no code, widens no claim, and no check may say 'suite green' without 'win64 only' in the same sentence." **Reopen trigger:** the first POSIX run at default umask, at a pinned commit, showing 0 failures and 0 errors **and** asserting `PERMISSIONS_ENFORCED`; the acceptance expires at the implement boundary and an expired-unreopened acceptance blocks the `v2.3.0` release. **Owner** of any fix when reopened: `developer`, evidence taken by a second `tester` session, reviewed by `itso`. **No POSIX run is required at the implement boundary** under OQ-1 = A, and the plan says so where a reader would otherwise assume it.

## 5. Decisions

### 5.1 Closed

Precedence applied: architect → ITSO → product designer → most recent spec; data rules are the `dba_dwh_specialist`'s with the architect.

| Id | Decision | Consequences applied in this revision |
| --- | --- | --- |
| **OQ-1 = A** (operator, this phase) | **win64 CPython 3.14.7 is the acceptance baseline**; the POSIX run is a cross-check; the failures become `BLK-POSIX-FIXTURE` with a reopen trigger; **no code change** in this plan | §1.1 rewritten around one baseline; §4.0.3–4 gain host scope and the host triple in the boundary record; §4.2, §4.9 and §4.14 name the command; the skip set is measured by id; the fixed elapsed-time figure is dropped; the accepted-risk wording, expiry and cross-reference to `BLK-POSIX-MODE-01/02` are recorded; no check may say "suite green" without "win64 only" |
| **OQ-2 = A** (operator, this phase) | **`T10` is in scope as scoped**: `docs/design/`, the key map, the AA checklist, a scripted demo, reviewed by `analyst` and `team_lead` | `T10` becomes `T10a` (intent, before) and `T10b` (as-built, demo, hands-on, after); §4.12 gives all six deliverables a check that can fail; **C13** makes the artifacts derivative; the key map and state strings stay in the authority (`T1b-1a`), with the designer as its reviewer; the demo is committed because `/build/` is ignored |
| **O-1 = RATIFY** (operator) | The three commits that landed during earlier reviews are absorbed as baseline, with retroactive `tester` and ITSO reviews pinned to `a116679`; no revert | §1.3's evidence inventory; verdict "authorised as present, not as conformance"; **not a security exception**, OD-8 stands, the security verdict stays FAIL |
| **O-2 = LEAVE RUNNING** (operator) | The spec writers keep running; each spec write re-pins the blob and re-runs the gate before the next landing; the `spec/` freeze is declined | §4.0's re-pin rule, now covering `T1b-1a`; every citation re-anchored by heading; approval binds to a blob; C12's pin; rule 11's phase-invalidity replaced by an operator-recorded relaxation |
| **Q2 = A** (operator) | `spec/acpgen.spec` is deleted in `T1a` commit 2 | Two commits, one unpushed window, commit 1 first. **Three** path constants change, not two. Recovery pinned to a **blob** (`0a51818c…`, 2489 lines) and to `97924a0`. Tombstone in `docs/README.md`, `CHANGELOG.md` and the task note |
| **Q3 = A** (operator) | The component bump happens at the release boundary in `T1b-2`, conditional on `T3` green and the ITSO conditions closed, with the missing agreement test added | Timing and conditionality stand; the numeral `1.12.0` of the premise does not. The component moves to **`1.15.0`** under the coupling rule, and the agreement test is `T1b-3` |
| **OD-15** | The spec is the request; withdraw `docs/plans/acpgen2-plan.md` | Withdrawal by notice; `T0` carries it |
| **OD-1** | **B** — repoint the readers, amend the frozen-seam clause | `T1a`: the clause freezes the **mechanism** while the path becomes one named constant; `SPEC_VERSION_RE` unchanged |
| **OD-5** | preserve then `git restore --staged` | Already executed by `69902f5`; the preserve has a real object (`32a998d`). `T0` records it |
| **OD-8** | all ITSO conditions, no exception | The set is **enumerated** `IT-1`…`IT-11` in `T0`'s note, each with owner, evidence and **reopen trigger**; no dated risk entry beyond `BLK-POSIX-FIXTURE`'s expiry; the closing note states that no condition is accepted or dropped |
| **OD-16** | **A** — 80 columns for `transcript`/`--follow`/MCP, the GUI pane wraps | `T1b-2` writes it as Part A norm text citing Part B §5.2 item 8; soft budget, preserved-token floor, three-step clip order |
| **OD-10** | register `spec_specialist`; name a Part C owner | `T0` adds the row, the ownership line and the blob-pin rule — **at four sites** |
| **OD-17** | **run-scoped grant**, not a static allowlist entry | Resolved against the Lead's "keep static now" recommendation by precedence rule 2. `T2c` implements default-deny, a run-scoped grant, the defined display refusal, and carries the §19 text |
| **OD-11** | L7's control set V7–V15 as a set | Determined by the spec's own §20.2 |
| **OD-14** | record the §12 suite, do not build it | Determined by `NT-PARTA-SUITE`; `T1b-2` corrects the false `tests/` sentence |

**Rulings taken in this phase (recorded, not asked):**

- **Part B §7's select text is its own landing, `T1b-1a`, before `T1b-2` and before `T6`** — because v6 gave `T6` a dependency on a task that never depended on `T6`, and because a norm that records keys after the code invented them is the code-first inversion this plan rejects elsewhere. The block carries requirement IDs only: no version token, no §13 row, one `S1-21` record.
- **The designer authors intent, the authority states the norm, `T10b` records what shipped.** The designer's precedence is honoured on content and review; the spec stays the single source of truth.
- **`T2c`'s designer seat is restored** — the v6 removal was the register's remaining error once `T2c` gained an operator-facing refusal line.
- **The design demo is committed** under `docs/design/demo/`; `build/previews/design/` is throwaway output only.
- **The ITSO's numerals are replaced by an enumerated set**; no total is typed anywhere, and every count is a derivation.
- **The `file_mode_ok` attribution and the "coverage gap" reading are corrected**; the at-rest permission control is the residual, recorded with the fixture defect as two subjects of one control.
- **`T4`/`T7` do not edit `presentation.py`** — the copy renders through existing tokens, so the single-writer chain holds.
- **`T5`'s two `--help` assertions are non-regression**, paired with a dispatch assertion that reddens today.
- **The headless-Tk measurement strengthens `T2`**: the pane assertion is required in-process, not declared a gap.
- **`mcp.py`, `state.py`, `presentation.py`, `sqlgen.py`'s docstring and `tests/test_orchestration_state.py` gain owners**; nothing is left to no task.
- **The ownership model is by token class, now five classes**: `T1a` front matter; `T1b-1` content and identifier **assignment**; `T1b-1a` §7's strings and words; `T2c` §19; `T1b-2` code-dependent text and the component **value**; `T1b-3`/`T11` the tests; `T9` the prose surfaces.
- **The citation sweep stays split by population**: 5 seam sites and 12 unowned docstrings to `T1a`; 10 code docstrings citing `v1.12` to `T2`; 19 live doc lines to `T9`; 8 self-citations to `T1b-1`; 6 fixture headers and `sqlgen.py`'s docstring to `T4`; the 44 `CHANGELOG.md` occurrences to nobody — frozen history, enforced as set membership.
- **The two published notes are corrected in place**, not bannered and not parked.

### 5.2 Carried, not decided — no operator decision is open

| # | Carried item | Why it is not a decision now | Where it lands |
| --- | --- | --- | --- |
| **CAR-1** | The ITSO's **time-bound accepted risk** on the at-rest permission control | The operator answered the platform question (OQ-1 = A); the ITSO's acceptance is recorded in its own words with an expiry, so approval carries it rather than re-deciding it | §4.14, `T0`'s note, `T9`'s Known limitations |
| **CAR-2** | The **OD-9 dependency-advisory consultation** (OSV/NVD/GHSA/KEV, with source, feed and timestamp) and a hash-pinned complete lock | Rule-determined by `agents/itso.md` §1 and carried work executed before the implement boundary; the search-only pass so far does not satisfy it | §10's authorised list; `requirements.lock` is 31 commits behind with no `oracledb` |
| **CAR-3** | The **spec gate's pass** | The gate has run four times and returned FAIL four times; a pass is an implement-boundary condition whose conditions are all carried as tasks | §4.3, §9 |

## 6. Blocked items and what is not claimed

| Code | Item | Proposed |
| --- | --- | --- |
| `BLK-ORACLE-05` | DDL on an empty schema | owner becomes the **operator** in an approved schema; the `dba_dwh_specialist` reviews attached evidence |
| `BLK-ORACLE-06` | Initial load and micro-batch | as above; depends on `BLK-ODT-07` once `DB-1` is fixed |
| `BLK-ODT-07` | Real ODT object creation | keep; no real `deploy` before `DB-1` is fixed |
| `BLK-WEB-RENDER` | Rendering, contrast, zoom, 200 % text, 320 px reflow, screen-reader traversal, browser-side rebinding | keep, owner `product_designer`, reopen condition only, **no date**; structural proxies are asserted in-process; **no design artifact may mark these met** (C13) |
| `BLK-TTY-INTERACTIVE`, `NT-TTY-SELECT` | `select --interactive` on a real terminal | `T6` closes the code path; the pty proof stays blocked; shares `BLK-POSIX-FIXTURE`'s reopen trigger |
| `BLK-NLS-HASH` | hash-key stability under a non-default NLS | re-register in Part A §15 |
| `NT-PARTA-SUITE`, `NT-PARTA-PRESENT`, `NT-PARTA-GUARD` | the Part A suite, its presence and guard claims | recorded, not built (OD-14); the last two gain owners and reopen conditions in `T9` |

`T9`'s `## Blocked items` table carries every code above. `## Condition closure` carries **one row per enumerated condition** — `C1`…`C13` and `IT-1`…`IT-11` — each with source, requirement, owner task, evidence (artifact, command, pinned blob) and `closed`/`open`, and no dates; **the row count is asserted against the two lists, never typed.**

**Never claimed** in this plan or any note it produces: that the SQL goldens prove §15.6/§15.7; that generated link SQL executes today; that hub business keys are unique today; that a PIT may be modelled over any multi-active satellite; that Part A §12 or §16.12 is satisfied; that the renderer is human-readable, redacted or approved — it is measurably not (§1.5); that `a116679` closes any ITSO condition — it closes none; that the spec gate passed — it has never passed; **that the ITSO has approved the plan's security record — it has withheld approval in every review to date, including this one**; that WCAG 2.2 AA conformance is demonstrated by a checklist (C13); that the win64 baseline says anything about POSIX-only behaviour; that any test count other than a measured one exists — not 925, not 955, not 956; that `.acp-orchestrator/`-derived figures are reproducible; that the worktree is reproducible while a writer is live; that `requirements.lock` is complete or its pins clean; that the S1 block is authorised — it cites an unapproved plan revision and the refused option.

## 7. How the Project Lead reconciled the consultations

- **OQ-1 = A:** the baseline becomes one named command on one host, and — the correction that mattered most — **the POSIX fixture defect is not a security coverage gap**. The `tester` and the `spec_specialist` had carried v6's reading; the `developer` and the `itso` refuted it with `acpgen/config.py:258` and the injected-platform assertions. By precedence rule 2 the ITSO's reading stands, so the blocked item names two subjects, the fixture defect and the at-rest permission verdict, with the ITSO's acceptance, expiry and trigger.
- **OQ-2 = A:** the designer's obligation became a task with committed artifacts. Three seats shaped it: the `analyst` classified it as an **operator authorisation, not a rule-forced addition**, since `product_designer.md` binds deliverables only "when assigned"; the `documentalist` split committed pages from throwaway previews; the `tester` and the `itso` supplied the checks and the blocked-subject rule. The `architect` confirmed the precedence chain and required the artifacts to be derivative, which became C13.
- **The ordering conflict was resolved by a new landing, not a sentence.** Wave 1 showed `T6` depending on `T1b-2` while the wave line ran `T6` first; the `documentalist` and the `developer` proposed `T1b-1a`, the `architect` ruled it needs IDs but no version token, and the designer's "inventory before the prompt" was honoured by having `T10a` author the intent that `T1b-1a` turns into norm text.
- **Disagreements recorded rather than smoothed:** the `tester` and the `developer` differed on whether the win64 baseline loses coverage (resolved against the tester by measurement: the guard is injected, the permission verdict is not); the `analyst` opposed splitting `T10` while the `product_designer` and the `developer` required it (resolved by splitting the artifact, not the surface: `T10a` states intent, `T10b` records what shipped); the `team_lead` read the re-pin as rule-determined while the `spec_specialist` read it as a deviation from rule 11 (resolved: the discipline is rule-determined, the relaxation is operator-sourced and recorded as such); the `team_lead` recommended a static allowlist while the ITSO refused it (rule 2).
- **Security:** the ITSO withheld the set again, and made three contributions v6 lacked — the `file_mode_ok` correction, the defined display refusal with the `ssh -X` conflict resolved, and the checklist rule that no row may claim what a blocked item denies. The plan contains no sentence asserting its approval, and the run's security verdict remains FAIL.
- **Design:** the register was corrected in both directions again — the `T2c` seat restored, the `T10` cell made firm — five checks were made fail-able, and the AA checklist stopped being a document nobody tests.
- **Implementation:** three tasks were infeasible or circular as v6 wrote them (`T2`'s width, `T2c`'s phantom spawn seam, `T7`'s golden collision); this phase added a fourth (`T6`'s dependency cycle) and a fifth (`T5`'s vacuous `--help` assertions), and each is closed by an ownership or ordering change rather than a promise.
- **Verification:** the baseline was re-measured on the acceptance host, the skip composition was listed by id, and four prose checks were replaced by set equality or a named command.
- **Governance:** registration is four sites, one of which carries a dead citation to a test file that does not exist; `T0` must land it before `T1a`, or every verdict in this plan stays unenforceable by construction.

## 8. Role register

Each row records what the seat contributed **in this phase**, or why it had none. Prior-phase finding ranges are not cited as if they were repository artifacts — they exist only in the run's transcript, which is why the substance is restated here in one clause each.

| Role | Contribution this phase | Material findings |
| --- | --- | --- |
| `team_lead` | Approvability verdict under both answers; the residue per answer; the approval conditions; the ownership ruling on §7 (`T1b-2` is the single source, `T10` cites it); the registration gap as **four** sites and its consequence for the implement boundary; the nested-delegation correction; the stale worktree row | **No new operator question is required.** Conditions: the skip composition must be measured (done), four statements that deferred to the open questions must be rewritten (done), `T10` needs a check (done, §4.12), and the register's ID ranges resolve nowhere (fixed here) |
| `spec_specialist` | Gate re-run at the blob: **FAIL, C1–C12 unchanged, C13 added**; the measured `v1.12` and `1.11.0` occurrence sets; the C1 scope fix, the C6 anchor, the C12 heading list; the numeral finding; registration confirmed absent at every site | **FAIL re-issued.** Two turns this phase; the second supplied the exact lists v7 applies. Its own verdict is issued by a role the repository does not register |
| `product_designer` | The register audited in both directions (the `T2c` miss, the three stale conditionings); the missing interaction guidelines; the paper-only checks (contrast, focus, the reflow proxy's absence assertion); the `--help` gap; the AA checklist rule; the single-source ruling on §7 | Approves with conditions; requires `T10a` before the surfaces and `T10b` after them, and refuses to let reviewer seats discharge a deliverable |
| `tester` | Baseline re-measured (963 / OK / skipped=12, 34.8 s and 39.8 s); the skip composition by id; the four prose checks replaced by set equality; `BLK-POSIX-FIXTURE` defined; the headless-Tk measurement; the committed-demo requirement | Confirms the baseline; rejects "the skip count is stated" and "the platform OQ-1 selects" as checks; no POSIX re-run available (no `yaml` in that interpreter), so the POSIX figures stay labelled claimed |
| `developer` | Feasibility of the `T10` split; the five infeasible or circular dependencies; `state.py`'s missing test module; `presentation.py` ownership; the `--help` assertions that already hold; the refusal copy owner; the `file_mode_ok` call sites | `T1b-1a` before `T6`, no `presentation.py` edit in `T4`, `T5`'s dispatch assertion, and a `state.py` test module — all adopted |
| `documentalist` | Ownership by token class, extended by one class; the four registration sites and the dead citation; the committed/preview split with named files; the release-note and changelog dispositions; the §7 landing's file list | `T1b-1a` adopted; `BLK-POSIX-FIXTURE` gets **no changelog entry** (nothing changed) and lives in Known limitations; the `Removed` entry for the retired spec is written at `T9` |
| `analyst` | Scope classification (operator authorisation, not rule-forced); the six acceptance rows for `T10`; the `DES-1`/`DES-2` constraints; the requirement trace under both answers | Confirms `T10`'s content is rule-bound and its **scope** is not; no request-sourced requirement closes under either answer |
| `itso` | **Withholds the security set: FAIL.** The numeral contradiction; the `file_mode_ok` coverage correction; the unasserted at-rest permission control; the `BLK-POSIX-MODE-01/02` duplication; the display-refusal definition and the `ssh -X` conflict; the checklist blocked-subject rule; the synthetic-data sentence for design artifacts | **Reject, fail-closed.** Accepts the win64 risk only in its own words, time-bound, with an expiry; OD-9 still outstanding. No sentence in this plan claims its approval |
| `architect` | The structural ruling on `T1b-1a` (IDs, no version token, one `S1` record, §15 item 2's acceptance annotation); commit-pinned byte identity as the right form, and its expiry; that a commit pin must never govern version or seam assertions | Approves with conditions, all applied: §4.0's landing list, the single-writer chain, the two-live-statements prohibition in §7, the locator-cardinality anchor |
| `dba_dwh_specialist` | **Reused, no impact from either answer** — the two decisions are a verification-platform question and a design-scope question; no data model, SQL shape, golden or DV rule changes. Its earlier rule-by-rule DV conformance, the `DB-16` ruling and "Part B's SQL is not loadable today" stand unamended | none new; `T8` and `T4`+`T7` keep their earlier conditions |

**No role was unavailable.** Nine seats returned this phase (`spec_specialist` twice, `architect` late); one was reused with a stated no-impact reason. Four verdicts are adverse and recorded as such: the `spec_specialist`'s gate FAIL, the `itso`'s withheld set, and the `developer`'s and `analyst`'s conditions — all of which this revision either fixed or priced.

## 9. Gaps and governance notes

- **The branch is not stable and no verdict is claimed against the worktree.** Under O-2 the authority can move at any time; the plan's unit is the blob, four §4.0 rules apply at every landing, and C12's test reddens the moment the reviewed text changes.
- **The spec gate has never passed.** It ran four times and returned FAIL four times. Thirteen conditions are carried as work; C12 exists because of O-2, C13 because of OQ-2 = A.
- **The authority authorises itself from an unapproved plan** (the S1 block names "plan revision v3, section 7", and four items cite the refused OD-1 option A). `T1b-1` re-authorises every item from this revision's answers.
- **Reviewed-but-not-approved implementation is on the branch.** It is green on win64, it closes no ITSO condition, and `T0` writes the record that says so.
- **`spec_specialist` is registered nowhere in this repository** while `team_lead.md` makes its pass mandatory at every phase boundary; `T0` fixes all four sites **before `T1a`**, and until then the gate is unenforceable by construction and every verdict here is issued by an unregistered role.
- **The register's own ID ranges are not repository artifacts.** Prior-phase findings live in the run's transcript only; this revision restates their substance instead of citing ranges, and future phases should do the same.
- **`BLK-POSIX-FIXTURE` is an accepted risk with an expiry**, not a waiver: it names the fixture defect and the unasserted at-rest permission control separately, and an expired-unreopened acceptance blocks the release.
- **Hygiene before any commit:** path-scoped commits only; nothing is staged; `T0` records rather than mutates.
- **Counting discipline:** every number in a task note carries `measured` (command, interpreter, platform, commit, spec blob, `git status --porcelain`) or `claimed by <role>` or `blocked (<code>)`. No `BLK-*`/`NT-*` code is joined with "passed", no checklist row joins `blocked` with `met`, and a spec citation is a heading plus a quoted sentence.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `T0`, `T1a` (two commits), `T10a`, `T1b-1`, `T1b-1a`, `T2`, `T2b`, `T2c`, `T3`, `T4`+`T7` (one commit), `T5`, `T6`, `T8`, `T10b`, `T1b-2`, `T1b-3`, `T11`, `T9`, as scoped above; the four scope additions of §2; the amendment-scoped interpretation of C3 with the document-wide retrofit recorded out of scope; the ratification of the three absorbed commits as presence; the dependency-advisory consultation of OD-9; the dropped Mermaid condition; the recorded acceptance of `BLK-POSIX-FIXTURE` on the ITSO's terms; read-only review continues; previews are shared as they land.
- **Approval binds to a blob, not a commit.** If `sha256(spec/acpgen_and_monitor.spec)` differs from `c688a1b4…` when the implement boundary is reached, the gate is re-run and this approval is re-based before `T1a` starts (§4.0.4).
