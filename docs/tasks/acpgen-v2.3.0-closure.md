# AcpGenerator v2.3.0 closure note (C3) - the run entry phase, v1.17

| Key | Value |
| --- | --- |
| Task | `C3` of [the closure plan](../plans/acpgen-v2.3.0-closure-plan.md) revision v12, section 3; the documentation closure of the v1.17 run-entry-phase landing |
| Owner | `documentalist`; reviewers `team_lead`, `itso`, `product_designer`, `analyst` |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan) |
| Scope | Documentation, plus one test module. No file under `spec/`, `orchestration/`, `acpgen/` or `agents/` is edited by this task. The one `tests/` path it adds is `tests/test_release_docs.py`, whose subject is the documentation this note and the release document carry (`AC-27`'s carrier agreement): the plan assigned it to `C2b`, and it lands here because the text it asserts lands here - an ordering change, not a scope change, recorded in section 2 and section 10.1 |
| Measurement frame | win64 CPython **3.14.7** (`MSC v.1944 64-bit`, `Windows-11-10.0.26300-SP0`), sqlite **3.50.4**, repository `.venv`; every figure below is quoted with its command and the commit it was measured at, and today's commit is `17f18a4` (`git rev-parse HEAD`), tree clean (`git status --porcelain` -> 0 lines) at the moment of measurement |
| Authority pin | `sha256` `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, **3237** lines, at commit `5ce5d719807aa8fb9cb6a2a145de10dd456c1135` (section 9) |
| Request | the release authority [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec); plan sections 2, 3, 4 and 5 |

Every numeral in this note names the **model** that produced it - host,
interpreter and commit - or is labelled *manual* with its reviewer. A derivation
is a measurement at a stated commit: re-run its command at the head you are
reading. No figure here is typed from memory, and no total is typed against
`HEAD` (`AC-7`): a self-referential count is emitted as `N at <rev>`, and this
note's own commit cannot state itself.

This note closes the **documentation** half of the v1.17 landing. It records what
an operator can now see, what the authority declares, what the code does with it,
what the design review measured, and what remains owed. It is the carrier
`R-A-14` names for the act-level reservation precondition (section 2, fifth
column), and the carrier `R-A-13` member `13.3` names for the repair path of a
half-migrated database (section 4.4).

## 1. The operator-visible outcome

An operator can now see, on the two surfaces the console already had, **why** a
run may bypass a non-critical issue. `orchestration list` prints one row per run
with a `phase <value>` field, and line 1 of `orchestration status` prints the
same value **plus** its provenance when the provenance is not a choice:

```text
$ python -m orchestration list
5f3a1c9b02de  codex  2026-12-07T09:14:02+00:00  phase dev
8b7d2e40c115  codex  2026-12-07T09:14:02+00:00  phase prod
$ python -m orchestration status 5f3a1c9b02de
5f3a1c9b02de  codex  awaiting approval  phase dev (default)
```

Four things changed for a person, and nothing else:

1. **The run entry carries a phase, and the phase is fixed.** `dev` records that
   the Project Lead may bypass a non-critical issue to prove the concept under
   rule 8 of [agents/team_lead.md](../../agents/team_lead.md); `prod` records that
   no bypass is taken. The phase gates no step: a `dev` run and a `prod` run
   execute the same steps in the same order.
2. **The provenance is recorded, not inferred.** `runs.phase_source` holds
   `explicit`, `default` or `unrecorded`, is written at creation and never
   rewritten, and is derived from the act rather than from a comparison of
   values (`R-A-13`).
3. **A bypass is no longer silent.** The default is declared rather than
   hidden, and `orchestration status` marks a run that holds its phase without a
   choice: `phase dev (default)` for a run created with no operand,
   `phase dev (unrecorded)` for a row that predates the column.
4. **A sandbox run can no longer pick a phase behind the operator's back.** The
   phase is bound into the one-time token at issue time, and a mismatch is refused
   with one line and spends the token (section 5).

The known limits are stated where an operator reads them: the domain is not
enforced at rest (`DB-08`), a stored `explicit` proves no act, the bound phase
lives in a column named for a step (`DB-13`), and one token buys one phase choice
(`DB-18`). Section 11 is the register with owners and reopen triggers.

Two counts frame the pass, and neither is typed: `git rev-list --count
e26062a..17f18a4` -> `46` at `17f18a4` (`git` only, host-independent), and the
seven landings of this pass are `git log --oneline 3fcf7ef..17f18a4` -> `7`. The
suite figure is a `tests/`-tree count and is **never** a Part A section 12 count
(`R-A-08`):

```text
$ cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
Ran 1400 tests in 57.878s

OK (skipped=11)
```

Model of that figure: win64 CPython 3.14.7, sqlite 3.50.4, repository `.venv`, at
`17f18a4`, 2026-12-07 UTC, exit 0, clean tree. The eleven skips are the same
declared set as before the landing (section 10.2), and no total is predicted for
a later landing.

## 2. The task set and the per-landing record, with the reservation column

The plan's eight in-scope documentation and code items of section 2 map to the
seven commits below; `C2e` produces evidence and no commit. Each row carries its
**kind**, the exact paths it carries (`git show --name-only <commit>`), and a
fifth column - the **reservation** - which is the only carrier the act-level
precondition of `R-A-14` has: no machine-readable reservation exists in
`v2.3.0` (`D-10`), and `SE-2` authorises no bypass act. A bypass of a
non-critical issue requires a recorded reservation (owner and reopen condition);
**none of these landings took one**, so no row owes a reservation, and each row
says so rather than leaving the column empty. A row entered after `L7` belongs to another plan's landing; its fourth cell names that plan, and the reservation rule is the same for every row.

| Landing | Commit | Kind | What it carries (paths) | Reservation |
| --- | --- | --- | --- | --- |
| `C1b` | `6aa8b8c` | governance | `agents/product_designer.md` alone: principle 9 covers every screen size, and section 5's review evidence is recorded at every supported width (`D-34`) | no bypass taken; rule 8's reservation obligation was not triggered |
| `C1` | `dd6ee4f` | code + test | `acpgen/gui.py`, `orchestration/monitoring_gui.py`, `tests/test_orchestration_monitoring_gui.py` (new), `tests/test_orchestration_redaction.py`, `tests/test_orchestration_sandbox.py` | no bypass taken; not triggered |
| `C2a` | `5ce5d71` | specification + test + docs | `spec/acpgen_and_monitor.spec` (the one write of this plan), `orchestration/__init__.py`, `tests/test_spec_truthup.py`, `docs/tasks/spec-blob-pin.md` (movement row) | no bypass taken; not triggered |
| `C2d` | `5abb1a1` | record | `docs/tasks/spec-blob-pin.md` (the rule-11 gate verdict at the new blob) | no bypass taken; not triggered |
| `C2c` | `ae47dbb` | test | `tests/test_spec_blob_pin.py` (the re-pin: `PINNED_COMMIT`, both digests, the ninth locator) | no bypass taken; not triggered |
| `C2b` | `4cef299` | code + test + changelog | `orchestration/state.py`, `orchestration/__main__.py`, `orchestration/views.py`, `orchestration/sandbox.py`, `orchestration/mcp.py`, `tests/test_orchestration_phase.py` (new), `tests/test_orchestration_phase_migration.py` (new), `tests/test_orchestration_sandbox.py`, `CHANGELOG.md` (two lines) | no bypass taken; not triggered |
| `C2e` | none (evidence) | evidence | the designer's landing review, pasted in section 6; drivers and raw JSON under `build/previews/C2e/` (git-ignored scratch) | no bypass taken; not triggered |
| `C7` | `17f18a4` | governance | `agents/team_lead.md` alone: rule 8 gains the reservation precondition and `SE-2`'s limits, its "default `dev`" clause stands as written (`D-31`) | no bypass taken; not triggered |
| `C4` | `7b2a59c` | record | this note's sections 10.4 and 10.5, `docs/tasks/spec-blob-pin.md` (the movement row's before/after cells), `docs/tasks/transcript-reader-redaction.md` (the dated record), and the three record defects the verification found - evidence only, no module and no rendered string | no bypass taken; not triggered |
| `C3` | `9fdc424` | docs + one test | the ten paths of the plan's `C3` row (this note, the aggregate note, the blob-pin sweep, the hygiene row, the redaction banner, the release document, two reference pages, the index, the changelog) **plus** `tests/test_release_docs.py` (new), whose carrier-agreement assertions can only be written once the documents exist; the plan named it under `C2b` and it travels here by ordering, not by scope | no bypass taken; not triggered |
| `L4` | `2698d68` | record | the v2.3.0 release cut's second verdict and its carriers: `docs/tasks/acpgen-v2.3.0-release-cut.md` (new), this note's sibling `docs/tasks/acpgen-v2.3.0.md` section 8 (the supersession block), and the release document's `Security status` and `Authority` rows, moved together | no bypass taken; `SE-2` authorises no bypass act and this landing took none |
| `L5` | this landing | record + one test | the record corrections and the design discharge of the v2.3.0 release cut: `docs/design/as-built/transcript-renderer.md` (one amendment row), `docs/design/review.md` (`FR-17`, `FR-18` and the tally), `docs/tasks/transcript-renderer.md` (the design verdict discharged), `docs/README.md` (the withdrawn component's index row gone), `AGENTS.md` (the profile count), this note and the release document (the `DB-16` rows), the cut note's section 7.4, and one case in `tests/test_release_docs.py` | **no rule-8 reservation taken**, and no reservation stands in for the acceptance below: the row that carries it is the at-rest residue acceptance, appended after this table (`D-13`, condition `C-5`) |
| `L7` | this landing (the plan's `L7` is the conditional `SE-2` re-issuance increment, met at `a0354c3` by the `achat` web-purchase `I0b` landing - the increment, never the acceptance: `SE-2` reads `EXPIRED - re-decision required` and no landing settles it) | record + mirrors | the verdict re-issued at the blob this version ships - `docs/tasks/acpgen-v2.3.0-release-cut.md` sections 7.5 and 7.6 with the consultation table, the findings `F1`-`F9` and the conditions `C-1`-`C-8`; `docs/releases/v2.3.0.md` (`Security status`, `Authority pin` and `Advisory consultation` cells, the two section 6 paragraphs); the four human-readable mirrors repaired from `262da8a` (`spec/acpgen_and_monitor.md`, `spec/acpgen_and_monitor.fr.md`, `spec/monitoring.md`, `spec/monitoring.fr.md`); this row and one `CHANGELOG.md` bullet per category. What the plan's `L7` conditions on: the increment it prices is met, the acceptance it rides on is not, and the signature is `OD-18`'s, which travels as `SEC-A-01` | no bypass taken; `SE-2` authorises no bypass act and this landing took none |
| the orchestrator GUI re-entry landing (`I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7`) | this landing — the commit that carries the five documents and the one test case, recorded by the primary thread | docs + one test | the `I1b` row of `docs/plans/orchestrator-gui-reentry-plan.md` revision v8: `CHANGELOG.md`, `docs/README.md`, `docs/tasks/orchestrator-gui.md` (new), this note's section 2, `tests/test_release_docs.py` (one case) | **the `OD-4` reservation, not an acceptance**: owner `dba_dwh_specialist` (relocation, migration, reconciliation) and `itso` (write path, access control), carried by increment `I9`; its reopen condition is a host fact — a second local account reaching the tree, a `--network host` container, a proposed listener, or a mode a `stat` proves; its hard gate: no listener opens before `I9` lands with a verified migration and its own ITSO review |

**The at-rest residue of `BLK-RAW-UNMASKED`, accepted at six fields (`L5`, `D-13`, the ITSO's condition `C-5`).**
The `L5` row above carries no reservation inside that column, because `D-13` forbids a reservation standing in for the formal
acceptance `C-5` requires; the acceptance is the row itself, and it reads:

| Field | Content |
| --- | --- |
| Subject | The at-rest residue of `BLK-RAW-UNMASKED`: a transcript written before the `L1` mask landing (`9b8166e`) still carries its secret in the stored line |
| Residual scope | (1) every transcript file written before `9b8166e` and not rotated since; (2) the writer's shared shape set, so a stored line captured after `L1` is masked at capture and one captured before it is not; (3) no scrub: this acceptance rewrites no file, rotates nothing and deletes nothing |
| Owner | `itso` |
| Expiry (UTC) | `2027-03-06T00:00:00Z` - the same one ceiling this release delegated to `SE-2` and `SE-1` when this row was written. A concurrent landing re-issued that ceiling in the three `SE-2` carriers in the same working tree, so this row is read at whichever ceiling the authority's `SE-2` cell carries at the delivery commit, and the earlier of the two expiries governs |
| Expiry, earlier event | The first landing whose authority `Version` row is not `v2.3.0`, whether it comes before or after that ceiling |
| Reopen trigger | Any at-rest scrub, any new transcript reader, or any landing that changes the writer's shape set |

It takes no `SE-` identifier: the authority's accepted risks stay `SE-1` and `SE-2`, and this note's own identifier set is
asserted equal to the other two carriers' (`tests/test_release_docs.py`). The live half of `BLK-RAW-UNMASKED` stays closed by
`L1`'s measurement; this row accepts the residue and closes nothing else.

**Three landings are graded as one, as `AC-8` requires.** `C2a`, `C2d` and `C2c`
are one specification landing split across three commits by a forced constraint:
a commit cannot state its own SHA, so the pin constants cannot live in `C2a`, and
the pin module is **expected red between `C2a` and `C2c`** (plan section 3). One
blob, one gate verdict, three commits.

**The pass is eight commits at `9fdc424`, seven of which the plan enumerated,
plus this note's own record commit.** `git log --oneline 3fcf7ef..9fdc424` ->
`8`: the seven of the plan's table plus `C3`'s commit, which the row above
records; `git log --oneline 3fcf7ef..7b2a59c` -> `9`, the ninth being the `C4`
row below. Later landings add their own rows and their own commits, so the count
is only ever emitted at a named revision.

**The earlier landings are not in this table on purpose.** Every commit before
`6aa8b8c` is either a plan-task landing owned by a section 3 row of the v7 plan
`docs/plans/acpgen-and-monitor-plan.md` (classified in
[acpgen-v2.3.0.md](acpgen-v2.3.0.md) section 2) or a plan-review revision. What
this table adds is the pass that **no plan row of v7 owned**: the commits of the
closure pass, graded by kind, with the reservation named. Measured at
`9fdc424`: `git log --oneline 3fcf7ef..9fdc424` -> `8`, of which `C2e` is
evidence and carries no commit, so the table's seven plan rows plus `C3` are the
eight.

**The two governance landings travel alone, and that is asserted.** `git show
--name-only 6aa8b8c` and `git show --name-only 17f18a4` each print exactly one
path, both under `agents/`, and neither commit carries a file under
`orchestration/`, `acpgen/` or `spec/` (`AC-32`). Section 13 lists them with
their decision ids.

## 3. The `v1.17` declaration

The authority moved once in this plan, in `C2a`, and the gate verdict was issued
at the **new blob** in `C2d` before the next landing. The declaration is Part A
`### 11.2 Run entry phase (v1.17 - normative)` - the authority's heading carries an
em dash where this note writes an ASCII hyphen, so cite it by its `### 11.2` prefix
(`grep -c '^### 11.2' spec/acpgen_and_monitor.spec` -> `1`) - and it carries three
requirements with numbered members, because a plan is not a norm:

| Id | Subject | Members |
| --- | --- | --- |
| `R-A-12` | the phase is rendered, never echoed | `11.2.1` the token `  phase <value>`; `11.2.2` the provenance marker on `status` line 1 only; `11.2.3` `views.phase_label()` is the only mapper; `11.2.4` no GUI column, no MCP field, no `show` line |
| `R-A-13` | provenance from the act, and the migration contract | `13.1` one `PRAGMA` snapshot inside the `BEGIN IMMEDIATE`; `13.2` later opens execute no `ALTER`; `13.3` a half-migrated file is refused and the repair path is recorded here; `13.4` every migration fixture carries a row; `13.5` a column-order difference is asserted; `13.6` the legacy literal is `unrecorded` |
| `R-A-14` | two accepted risks, with their bound | `SE-2` and `SE-1` with six fields each, and the act-level reservation precondition neither satisfies (section 12) |

**The substrate, re-derived here rather than quoted** (`AC-10`; host
win64 CPython 3.14.7, `grep` over the worktree at `17f18a4`):

| Measurement | Command | Result |
| --- | --- | --- |
| register rows | `grep -c '^\| v1\.' spec/acpgen_and_monitor.spec` | **11** (ten before the write) |
| the absent row | `grep -c '^\| v1\.16' spec/acpgen_and_monitor.spec` | **0** - `v1.16` is a structural extraction and has no row |
| requirement ids | `grep -cE '^\*\*R-A-[0-9][0-9] \(' spec/acpgen_and_monitor.spec` | **14** (eleven before) |
| `*Check:*` markers | `grep -o '\*Check:\*' spec/acpgen_and_monitor.spec \| wc -l` | **14** |
| RFC-2119 keywords | `grep -oE 'MUST NOT\|SHALL NOT\|SHOULD NOT\|MUST\|SHALL\|SHOULD\|MAY' spec/acpgen_and_monitor.spec \| wc -l` | **14** - one keyword per requirement, because `tests/test_spec_truthup.py` equates the three counts |
| `1.15.0` occurrences | `grep -n '1\.15\.0' spec/acpgen_and_monitor.spec` | **2 lines** (`:3171` the withdrawal clause, `:3195` the `S1-22` dated record) - ten before the write |
| the reader claim | `grep -c 'reader in orchestration/views.py' spec/acpgen_and_monitor.spec` | **1** |

**The section 13 register row, quoted by its status text.** The `v1.17` row's third cell reads
exactly:

> normative (declared default dev; bounded by SE-2; reader in orchestration/views.py)

It names a **reader**, never a landing id (`D-17`), so the register stays true
after this pass. `R-A-05`'s count sentence moved from ten to eleven in the same
write, and `S1-23` records the amendment, the withdrawn component value and the
answers behind it (`1.15.0` -> `1.17.0`, derived under the coupling rule).

**Three declarations moved together, and a test keeps them equal:** the Part A
`Component version` cell (`spec/acpgen_and_monitor.spec:58`, `1.17.0 (Part A;
independent)`), `orchestration/__init__.py` (`__version__ = "1.17.0"`, measured:
`python -m orchestration --version` -> `python.exe -m orchestration 1.17.0`), and
the `### 16.12` embedded literal (`:2879-2880`). The Part B cell stays `2.3.0`,
and the release version stays `v2.3.0`:

```text
$ .venv/Scripts/python.exe -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"
v2.3.0
```

## 4. The reader, the provenance column, the render grammar and the strings table

### 4.1 The reader

`orchestration/views.py` is the only reader and `phase_label()` the only mapper
(`11.2.3`). `runs_text()` appends the token to **every** row; `status_lines()`
appends it to **line 1** with the marker where the source allows it. Nothing else
reads the column for display: `monitor.py` carries the value into the GUI
snapshot and the pane prints `views.status_lines` text verbatim, so the GUI
**inherits** the renderer and `monitoring_gui.py` gains no column
(`columns=("id","kind","created","paused")` at `:167`, `"phase"` absent from the
module).

### 4.2 The provenance column

`runs.phase_source`: `TEXT NOT NULL DEFAULT 'unrecorded'`, closed set
`explicit` / `default` / `unrecorded`, one **self-referential** CHECK built from
`PHASE_SOURCES`, written at creation only, never rewritten by `start RUN_ID`,
never inferred from a comparison. Measured at `17f18a4` on synthetic fixtures:

```text
Store.create(kind, request, steps)            -> ('dev', 'default')
Store.create(..., phase='dev')                -> ('dev', 'explicit')
Store.create(..., phase='prod')               -> ('prod', 'explicit')
a row that predates the column                -> 'unrecorded'
```

### 4.3 The render grammar, and the strings table

The token is `"  phase " + value` - two spaces, lowercase word, one space - and
the marker is `" (" + source + ")"` appended on `status` line 1 only, only when
the stored value is in the set **and** the source is `default` or `unrecorded`.
A stored value outside the set renders `unknown`; an **absent (empty)** value
renders `-`. "Absent (empty)" is the accurate phrase, not "NULL": the column is
`NOT NULL`, so an empty string is the only reachable absent value, and the
renderer's `NULL` branch is defensive (section 6, observation 3).

| State | `list` token | `status` line 1 token | runs row | status line 1 | Marker |
| --- | --- | --- | --- | --- | --- |
| explicit `dev` | `phase dev` | `phase dev` | 57 | 49 | no |
| explicit `prod` | `phase prod` | `phase prod` | 58 | 50 | no |
| declared default | `phase dev` | `phase dev (default)` | 57 | 59 | `status` only |
| legacy | `phase dev` | `phase dev (unrecorded)` | 57 | 62 | `status` only |
| out-of-set | `phase unknown` | `phase unknown` | 61 | 53 | suppressed |
| absent (empty) | `phase -` | `phase -` | 55 | 47 | suppressed |

Widths are the C2e measurement on the declared fixture (section 6): `run_id` 12
hex, `kind="codex"`, `created` the 25-character stamp, state word
`awaiting approval`. Formula: runs row `41 + len(kind) + len(token)`, status line
1 `21 + len(state) + len(token)`. The widest **phase-bearing** line is **62**
columns, 18 of headroom at 80; a *non-phase* step line can exceed it (112 columns
with a 20-character turn id in the same store), which is why the bound is stated
as phase-bearing.

**The price is stated rather than hidden (`D-32`):** a `list` row cannot separate
a choice from the default. An operator who needs the provenance runs one
`status`, and the two special tokens are glossed in the `list`/`status` help:
`A run whose value is absent prints 'phase -'; a value outside dev and prod
prints 'phase unknown'.`

### 4.4 The migration contract, and the repair path `13.3` requires

One `PRAGMA table_info(runs)` snapshot read **inside** a `BEGIN IMMEDIATE`
entered only when a column is missing; `phase` then `phase_source` added; a later
open executes no `ALTER` and takes no write lock. A file carrying
`phase_source` without `phase` is refused by **one** line naming the database and
the missing column, with the connection closed outside any transaction context
and no traceback. Measured at `17f18a4` (win64 CPython 3.14.7, sqlite 3.50.4) on
a synthetic store whose `phase` column was dropped directly:

```text
refusal, 180 columns, no traceback:
<tmp>/state.sqlite3 carries phase_source without phase: the runs table is a half-migration. Restore the file from a backup, or re-create it.
```

**Repair path, measured the same way:** connect with `sqlite3`, run
`ALTER TABLE runs DROP COLUMN phase_source` (sqlite 3.50.4 supports `DROP
COLUMN`), close, and reopen: both columns are re-added by the presence-inferred
migration and the row reads `('dev', 'unrecorded')`. The refusal's own sentence
offers the other two paths - restore the file from a backup, or re-create it. The
operator-facing statement of this is
[monitoring.md](../monitoring.md#the-run-entry-phase-v117).

## 5. The five creation paths, the one issuance path and the five refusals

**Five paths create a run and record its provenance; one path binds an act and
creates nothing** (`D-9`, `D-30`). Measured at `17f18a4`:

| # | Path | Flag | Resolution | Provenance |
| --- | --- | --- | --- | --- |
| 1 | `__main__.py`, `create vibe REQUEST` | `--phase {dev,prod}` | `None` -> `DEFAULT_PHASE` | `default` / `explicit` |
| 2 | `__main__.py`, `create codex REQUEST` | `--phase` | same | same |
| 3 | `__main__.py`, `create acp MANIFEST` | `--phase` | same | same |
| 4 | `__main__.py`, `start RUN_ID` | `--phase` | same, and **refused** on any run that exists | unchanged by the call |
| 5 | `sandbox.py`, `sandbox run NAME REQUEST` | `--phase` | forwarded as `phase=None` | same |
| 6 | `mcp.py`, `orchestration_sandbox_run` | required `phase`, `"enum": list(PHASES)` | must equal the token's | same |
| 7 | `__main__.py`, `issue-token --sandbox NAME sandbox_run` | `--phase`, **required** for `sandbox_run` and **forbidden** otherwise | stored in `tokens.step` | **binds the act; records no provenance** |

Rows 1-6 create a run (row 6 through the same `create()` call as row 5, so `Q2`
adds no fifth call site); row 7 creates nothing. `state.py`'s `phase` default is
`None` and there is **no** `resolve_phase()`: a second domain literal has nowhere
to live, because both DDL texts, the metavar (derived: `{dev,prod}`) and the five
refusals read `PHASES`.

**The five refusals, each measured on its real channel at `17f18a4`** (win64
CPython 3.14.7, in a scratch workspace holding only `AGENTS.md`):

| # | Seam | Literal | Width | Exit / channel |
| --- | --- | --- | --- | --- |
| 1 | pre-Store, before any store is opened | `Error: --phase must be dev or prod.` | 35 | exit **2**, one line; a 200-byte operand renders the same 35 columns |
| 2 | pre-Store, triggered by flag **presence** | `Error: --phase is set when the run is created; create a new run to change it.` | 77 | exit **1**, one line; an explicit `--phase dev` refuses identically |
| 3 | `consume_sandbox_token`, raised **after** the transaction commits | `Error: --phase does not match the token issued for this sandbox run.` | 68 | `isError: true` over MCP; no CLI exit code exists because no CLI path consumes a sandbox token (`D-46`) |
| 4 | pre-Store, both directions | `Error: --phase is required for sandbox_run and forbidden otherwise.` | 67 | exit **2**, one line |
| 5 | `Store.create` | `Error: phase must be dev or prod.` | 33 (26 at the seam) | one line, no traceback; `grep -rn 'Unknown phase' orchestration/` -> **0** |

My measurement of rows 1, 2, 4 and 5, called in-process with `main(argv,
workspace=...)` so the workspace is a temporary directory and no repository
artifact is touched (`build/`-free, `git status --porcelain` unchanged):

```text
R1     exit=2 lines=1 35  Error: --phase must be dev or prod.
R1-200 exit=2 lines=1 35  Error: --phase must be dev or prod.
R2     exit=1 lines=1 77  Error: --phase is set when the run is created; create a new run to change it.
R2-dev exit=1 lines=1 77  Error: --phase is set when the run is created; create a new run to change it.
R4a    exit=2 lines=1 67  Error: --phase is required for sandbox_run and forbidden otherwise.
R4b    exit=2 lines=1 67  Error: --phase is required for sandbox_run and forbidden otherwise.
store created: False
```

Row 3 and row 5, on the store seam directly: `issue_sandbox_token("s",
"sandbox_run", phase="prod")` then `consume_sandbox_token(token, "sandbox_run",
"s", phase="dev")` raises the 68-column line **and leaves `used = 1`** - the
refusal is the confirmation and the spend is its price (`D-36`). A token that is
invalid, expired, already used or of the wrong action is refused with `used`
unchanged. `Store.create(phase="staging")` raises `phase must be dev or prod.`
(26 columns; 33 as the surfaced `Error: ` line) for `staging` **and** for a
200-byte operand, so no operand is ever echoed.

**What the refusal costs, said once:** an MCP host that names a phase the operator
did not bind gets one `Error: ` line, no run, and a spent token, and a caller that
omits the required `phase` is refused rather than silently defaulted (`D-30`).
The help constant discloses the spend, and the mistyped-operand cost - a re-issue
- is in the same sentence.

## 6. Design review evidence (C2e, `AC-31`)

The evidence below is `product_designer`'s landing review, produced read-only at
`17f18a4` and **pasted verbatim**; its file:line offsets are the landing's, and
where the plan quotes `__main__.py:515`/`:173` or `mcp.py:227`/`:229`/`:159`
those were the `5bee32a` baseline and no longer point at these lines. Its drivers
and raw JSON live in the git-ignored `build/previews/C2e/` scratch directory: the
pasted block is the durable record, and re-running the drivers is the way to
re-derive it. Its verdict is **Approved**, with `F1` and `F3` carried as named
follow-ups rather than blockers. The block's own labels `DB-19`/`DB-20` are
recorded in section 11 as **`DB-21`** and **`DB-22`**: those two identifiers
already name Part B generator repairs fixed earlier in this release, and one
identifier names one subject. The block stays verbatim; this sentence is the
mapping.

### Design review evidence (C2e, AC-31)

**Measurement frame.** Host: win64, CPython 3.14.7 (`.venv/Scripts/python.exe`), worktree `/mnt/c/DEV/AcpGenerator` = `C:\DEV\AcpGenerator`, branch `task/acpgen-v2.3.0`, `git rev-parse HEAD` = `17f18a4` (C2b landing `4cef299`), tree clean (`git status --porcelain` = 0 lines). `prog` string for every CLI call: `C:\DEV\AcpGenerator\.venv\Scripts\python.exe -m orchestration`. `COLUMNS` is injected into the **child** environment by a Python driver (`subprocess.run(env=...)`), never through the shell: on this host `COLUMNS=... python.exe` via bash does not reach the interpreter. Drivers, raw JSON and the fixture store: `build/previews/C2e/{c2e_matrix,c2e_help,c2e_refusals}.py`, `{matrix,help,refusals}.json`, `ws/` (gitignored scratch).

**Fixture (section 5.4 declared):** `kind=codex`, `created` = 25-char second-precision ISO stamp, state word `awaiting approval` (the approval step is the first non-passed step, status `pending`). Three states come from real `Store.create` calls (`phase=None` -> `('dev','default')`, `phase='dev'` -> `('dev','explicit')`, `phase='prod'` -> `('prod','explicit')`); legacy, out-of-set and absent are direct `UPDATE runs SET phase, phase_source`. Tokens below omit the two leading spaces of the grammar (`"  phase ..."`).

#### (a) Surface x state, token and line width

Offsets measured at `17f18a4`; the offsets the plan's AC-31 quotes for `__main__.py` and `mcp.py` are the `5bee32a` baseline and no longer point at these lines.

| Surface (call site today -> render origin) | explicit dev | explicit prod | declared default | legacy (unrecorded) | out-of-set | absent `''` |
| --- | --- | --- | --- | --- | --- | --- |
| S1 CLI `list`, row (`__main__.py:580` -> `views.py:76`) | `phase dev` 57 | `phase prod` 58 | `phase dev` 57 | `phase dev` 57 | `phase unknown` 61 | `phase -` 55 |
| S2 CLI `status`, line 1 (`__main__.py:219` -> `views.py:104`) | `phase dev` 49 | `phase prod` 50 | `phase dev (default)` 59 | `phase dev (unrecorded)` 62 | `phase unknown` 53 | `phase -` 47 |
| S3 MCP `orchestration_list_runs` (`mcp.py:238`) | 57 | 58 | 57 | 57 | 61 | 55 |
| S4 MCP `orchestration_status` (`mcp.py:240`) | 49 | 50 | 59 | 62 | 53 | 47 |
| S5 MCP mutating response, **line 2** (`mcp.py:168`, summary on line 1) | 49 | 50 | 59 | 62 | 53 | 47 |
| S6 GUI status pane, line 1 (`monitor.py:335` -> `monitoring_gui.py:172`, set at `:442`) | 49 | 50 | 59 | 62 | 53 | 47 |

- Every width equals the plan's "States and widths" row exactly (runs 57/58/57/57/61/55; status 49/50/59/62/53/47). Formula confirmed: runs row `41 + len(kind) + len(token)`, status line 1 `21 + len(state) + len(token)`.
- Cross-surface identity held in all six states: the two runs surfaces agree with each other and the four status surfaces are byte-identical; the GUI pane equalled `"\n".join(views.status_lines(store, run_id, recover=False))` in all six states, obtained through `MonitorModel(..., scan=lambda: [], autostart=False)` + `refresh_once()`, Tk never started.
- Marker: printed on the status surfaces (S2, S4, S5, S6) line 1 only, and only for `default`/`unrecorded`; bare value on S1/S3; suppressed for out-of-set and absent. No stored value is ever echoed (`staging` renders `unknown`, `''` renders `-`, 200-byte values never reach a line).
- S5 was driven with `orchestration_resume` over a real stdio MCP session (a `stop` token would rewrite the state word to `stopped`, changing the cell rather than the token).
- **Phase-bearing bound confirmed: 62 columns max** (legacy, status line 1), 18 columns of headroom at 80. A *non-phase* step line on the same store reached 112 columns with a 20-char turn id, so "phase-bearing" is the correct qualifier.
- GUI: no column added. `monitoring_gui.py:167` runs tree `columns=("id", "kind", "created", "paused")`, `AGENT_COLUMNS` unchanged, `"phase"` appears nowhere in `monitoring_gui.py`; the pane at `:172` is `tk.Text(..., height=8, wrap="word", state="disabled")` and `set_text` inserts `snap["status"]` verbatim.

#### (b) The six phase-bearing `--help` pages

`prog` = `...\.venv\Scripts\python.exe -m orchestration`, cwd = repo root, `COLUMNS` injected into the child env at 40 / 80 / 120 / 200; host win64 CPython 3.14.7, commit `17f18a4`.

| Page | COLUMNS measured | Widest line | Lines | Byte-identical (page sha256) | `--phase` continuation indent |
| --- | --- | --- | --- | --- | --- |
| `create vibe --help` | 40, 80, 120, 200 | 80 | 14 | yes (`b36acaee...`) | 22 |
| `create codex --help` | 40, 80, 120, 200 | 80 | 15 | yes (`0fa2993f...`) | 22 |
| `create acp --help` | 40, 80, 120, 200 | 80 | 14 | yes (`904f7504...`) | 22 |
| `start --help` | 40, 80, 120, 200 | 80 | 27 | yes (`d459ae61...`) | 24 |
| `sandbox run --help` | 40, 80, 120, 200 | 80 | 22 | yes (`eb348497...`) | 22 |
| `issue-token --help` | 40, 80, 120, 200 | 80 | 27 | yes (`921c7c8c...`) | 24 |

- One identical rendered `--phase` help text across all six pages (1 distinct text, 343 normalised chars) matching `PHASE_HELP` up to one hyphen break; metavar `{dev,prod}` derived, default named `dev (default)`, `Refused on an existing run.` present in all six.
- `list --help` and `status --help` each carry the `-`/`unknown` gloss, no `--phase`, widest 74, identical at 40 and 200.
- The five refusal strings, measured on their real channel: R1 35 columns, exit 2, no echo (a 200-byte operand renders the same 35-column line); R2 77 columns, exit 1, no store created, identical for an explicit `--phase dev`; R3 68 columns, `isError: true`, token `used` 0 -> 1, no run created; R4 67 columns, exit 2 in both directions; R5 26 columns at the `Store.create` seam (33 as the surfaced `Error: ` line), non-echoing for `staging` and for a 200-byte operand. The plan's figures 35/77/68/67/33 reproduce.

#### (c) Observations (not asserted)

1. GUI wrap: the pane is `wrap="word"` in a resizable window; a 62-column logical line may wrap at any width and its trailing token can land on a continuation line with no leading indent. Tk was not rendered, so no pixel or column alignment is asserted.
2. Proportional font: the pane sets no `font`, so it inherits the Tk default (proportional). The `  {step:<20}` column grammar and the token's two-space indent therefore do not align visually; the token stays unambiguous only because it is the last field.
3. `phase -` (absent) is reachable only as an empty string: `UPDATE runs SET phase = NULL` raises `IntegrityError: NOT NULL constraint failed: runs.phase`. The renderer's NULL branch is defensive.
4. The status pane shows a phase; the Runs list does not. An operator reading `list` sees `phase dev` with no provenance and needs one `status` to learn `(default)` vs `(explicit)`.
5. Rows are not globally column-aligned: the token starts at `41 + len(kind)`, so mixed kinds shift the phase word between rows.
6. `list` on an empty store prints one blank line (stdout `'\n'`, exit 0) - no empty-state guidance. Pre-existing, not introduced by this landing.

#### (d) Findings

- **F1 - low/medium, functional (developer + tester).** Refusal 2's trigger consults the filesystem: `__main__.py` reads `... and not Path(args.run).is_file()`. In a scratch workspace with `AGENTS.md` only, `start abcd1234efgh --phase prod` gives the refusal (exit 1, 77 columns); after creating a *file* named `abcd1234efgh` in the same root, the same command skips the refusal and the phase applies to the run it creates. The behaviour is the pre-existing path-or-run-id overloading of `start`, it is not a silent write of a wrong phase, and it is named as debt `DB-19` rather than fixed here.
- **F2 - info, evidence accuracy.** The plan's AC-31 offsets and its help-width numerals are the `5bee32a` baseline; the landing's figures are the ones in this block. The note and the release document must carry the post-landing ones.
- **F3 - low, consistency (design, non-blocking).** The status pane at `monitoring_gui.py:172` is the only text pane without `font="TkFixedFont"` (`:114`, `:127`, `:205` all set it). Named as debt `DB-20`, not fixed here.
- **F4 - info.** `phase -` is only reachable as `''`; the documentation says "absent (empty)", not "NULL".
- **F5 - info.** Superseded help numerals: no placed line exceeds 80 on any of the six pages; the pre-landing 136-198 figures must not be restated as current.
- **F6 - info, cosmetic.** `break_on_hyphens` splits `non-critical` at its hyphen on the three `create` pages; the six rendered helps remain one identical text and no page exceeds 80 columns.

#### (e) Verdict

**Approved.** All six AC-31 surfaces render the six states with the exact tokens and widths of the plan's strings table, the phase-bearing bound is 62 columns, the six help pages are byte-identical at 40/80/120/200 with no line above 80, the GUI gained no column and its pane carries the same logical text; F1 and F3 are named follow-ups, not blockers of this design gate.

No repository file was created or modified: all writing is confined to `build/previews/C2e/` (gitignored scratch); `git status --porcelain` returned 0 lines.

**The two follow-ups the review names, registered as debts** (not blockers, not
fixed here; the full rows are section 11):

| Debt | Subject | Owner | Reopen trigger |
| --- | --- | --- | --- |
| `DB-21` | a `start` argument that is a file named like a run id is read as a spec file, so `--phase` applies to the run that call creates - the pre-existing path-or-run-id overloading of `start` (the designer's `F1`, labelled `DB-19` in the block above) | `developer` | a `start` form disambiguates the two |
| `DB-22` | the GUI status pane is the only text pane without `font="TkFixedFont"` (the designer's `F3`, labelled `DB-20` in the block above) | `product_designer` | the next GUI change |

**One identifier caution, and the renumber it forced.** `DB-19` and `DB-20`
already name two **Part B generator** defects fixed at `30482db` and listed in
[the release document](../releases/v2.3.0.md) section 2 and in
[docs/design/generate-refusals.md](../design/generate-refusals.md), so the two
follow-ups of this section take the free identifiers `DB-21` and `DB-22`
(`grep -rlo 'DB-2[12]' --include=*.md --include=*.spec --include=*.py .` -> no
match outside `docs/plans/`). One identifier names one subject: the Part B
repairs keep `DB-19`/`DB-20`, which they held first. The renumber was performed by
the Project Lead before `C6`, in this note and in the release document; the
evidence block above keeps the designer's original labels, and this section is
their mapping.

## 7. `N-5` - the flag-spelling scope, registered

`N-5` asked for the scope of the closed key set to be stated rather than
discovered later. `R-A-03` closes nine **key names** and sanctions only the
`--`/`-` flag form, so a spelling outside that set stays readable. That is the
closed set's own boundary, **registered and never widened** (`D-1`): no code
change, no `spec/` write, no `BLK-` code.

| Field | Content |
| --- | --- |
| Scope: | argv masking is positional and positional **on the sanctioned form**: a list element that is nothing but a closed key name in `--`/`-` flag form masks its immediate successor. The spellings `--pwd`, `-P` and `/password` are outside the closed set and stay readable by design - measured `["deploy", "--pwd", "hunter2"]`, `["deploy", "-P", "hunter2"]` and `["deploy", "/password", "hunter2"]`, all three keeping the value. |
| Expiry (UTC): | `2027-03-06T00:00:00Z` - the one ceiling delegated for the accepted risks of this release (approved at plan revision v12, not re-derived here); the registration also ends at the first landing whose authority `Version` row is not `v2.3.0`. |
| Reopen trigger: | any widening of the closed key set or of the sanctioned flag form (a `spec/` write touching `R-A-03`), or an operator request to mask a spelling outside the nine names and the two forms. |

The same three fields appear in [acpgen-v2.3.0.md](acpgen-v2.3.0.md) section 5
and, as a row, in [the release document](../releases/v2.3.0.md) section 3.2 and
section 6 (`AC-5`). Neither release paragraph claims a residue, because `N-5` is
a scope statement and not a residue.

## 8. The `N-6` consequence

`N-6` asked for the consequence of the new column to be stated rather than left
to a reader's inference. It is one sentence, inserted in **both**
[docs/monitoring.md](../monitoring.md) and
[acpgen-v2.3.0.md](acpgen-v2.3.0.md), and it is the sentence a reader needs
before quoting either column as evidence:

> A stored `explicit` proves no act and `tokens.used = 1` cannot prove what ran: a direct `UPDATE` can forge the provenance, and a token spent by a refused phase mismatch is indistinguishable from one consumed by a successful call, so neither column may be cited as evidence of an operator's choice or of an action's execution.

The measured basis: `UPDATE runs SET phase_source = 'explicit'` is accepted on any
row, and a mismatch leaves `used = 1` (section 5). `git grep -c 'prove what ran'
-- docs/monitoring.md docs/tasks/acpgen-v2.3.0.md` -> `2` after this pass, and
each is a new insertion rather than a statement carried from the dated review
record (`AC-6`).

## 9. The blob pin before and after

The authority moved **once** in this plan, in `C2a`, and no `spec/` byte has been
written since (`git diff --name-only 5ce5d71..17f18a4 -- spec/` -> no path). The
before/after record `AGENTS.md` and `AC-20` require, measured from
`/mnt/c/DEV/AcpGenerator` (`git` plumbing, host-independent):

| Field | Before (`C1`) | After (`C2a`) |
| --- | --- | --- |
| `git rev-parse HEAD` | `dd6ee4f` | `5ce5d719807aa8fb9cb6a2a145de10dd456c1135` |
| `sha256sum` over `git show <rev>:spec/acpgen_and_monitor.spec` | `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5` | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` |
| `wc -l` over the same text | `3079` | `3237` |
| `spec/monitoring.spec` | `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, 127 lines | unchanged, 127 lines |
| differs from the previous pin | - | **yes**: `git diff --stat f15564a..HEAD -- spec/` -> `1 file changed, 181 insertions(+), 23 deletions(-)` |
| pinned commit after the re-pin | `d876aec` (previous landing) | `5ce5d71` (`tests/test_spec_blob_pin.py:82`, set by `C2c`) |
| declared headings | 8 locators | **9** (`grep -c '^    (DOCUMENT_' tests/test_spec_blob_pin.py`) - `### 11.2` appended |

The written text and the committed text agree: `git show
5ce5d71:spec/acpgen_and_monitor.spec | sha256sum` -> `ef668c20...`, and
`git show HEAD:spec/acpgen_and_monitor.spec | sha256sum` -> `ef668c20...` at
`17f18a4`. The gate verdict was issued **at the new blob** (`C2d`, recorded in
[spec-blob-pin.md](spec-blob-pin.md)), and the re-pin landed before the code that
reads the norm (`D-18`).

**The sweep, `AC-15`.** `git grep -o '8fc1bd41' -- '*.md' ':!docs/plans/*'` ->
**45** hits in 8 files, and `git grep -o '3079'` -> **23** in 6 files, at
`5bee32a` before this pass. Each surviving hit in a file this pass owns is one
of: a **pair row** (`from -> to`), a **command-anchored** claim (`cmd -> N` at
`<rev>`), or a **dated record** that is never rewritten - the aggregate note's
sections 4.4, 4.5 and 4.7 record what was measured at `135cc4b`, `406c238` and
`d876aec`, and they keep those values with their commits. The residue of a
whole-file count is therefore **manual review**, reviewer named: the sweeps in
this pass were read by the `documentalist` (this task) and are due for the
`team_lead`'s read at `C4`.

## 10. Verification evidence and the numeral ledger

### 10.1 The acceptance run

```text
$ cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
...
Ran 1419 tests in 56.647s

OK (skipped=11)
```

Model: win64 CPython 3.14.7 (`MSC v.1944 64-bit`,
`Windows-11-10.0.26300-SP0`), sqlite 3.50.4, repository `.venv`, at `9fdc424`,
2026-12-07 UTC, exit **0**, tree clean. The duration is quoted because it was
measured in this run and is machine-dependent; it is part of no claim. An
intermediate run at `17f18a4` - before this note and its test module existed -
printed `Ran 1400 tests ... OK (skipped=11)`; the difference is the one module
`C3` adds.

**This is a `tests/`-tree count and never a Part A section 12 count** (`R-A-08`,
`D-22`). `NT-PARTA-SUITE` is open: the Part A suite does not exist, and a green
`tests/` tree says nothing about Part A's case list. The figure is also **win64
only** - and no sentence in this repository may say "suite green" without "win64
only" in the same sentence.

**Why it is green now, and what that does not mean.** The predecessor's figure was
`Ran 1337 tests ... FAILED (failures=1, skipped=11)` at `406c238`, one failure:
`test_acpgen_gui.PageStructureTests.test_the_constructor_line_is_byte_identical_to_the_authority`,
reddened by an external literal change with no `spec/` write. `C1` landed the
composition so that the two surfaces agree with the authority again. The delta is
`1419 - 1337 = 82` tests at `9fdc424`. The four modules this pass adds carry
**76** of that delta, measured with `loadTestsFromName` over each and `walk`ed to
the cases: `tests/test_orchestration_monitoring_gui.py` **6**,
`tests/test_orchestration_phase.py` **32**,
`tests/test_orchestration_phase_migration.py` **19** and
`tests/test_release_docs.py` **19** (`6 + 32 + 19 + 19 = 76`). The residual **6**
lands in the modules the landings extended, and it is **not** attributed
per module here: a static `def test_` count over those files does not reproduce
the loader total (the loaders count differently), so a per-module figure would be
a guess wearing a command's clothes. The total and the four new modules' counts
are measurements; the residual is stated as a residual. No total is predicted for
the next landing. A green tree is not a security verdict, not a
conformance result and not a Part A result.

### 10.2 The eleven skips, by id

Measured with the `-v` run at `17f18a4` (the `skipped '<reason>'` lines) and set
equal to the plan's enumeration. The set is unchanged by this landing.

| Declared reason | Ids |
| --- | --- |
| the pty harness needs a POSIX pseudo-terminal | `test_achat_confirm.ConfirmationOnATerminalTests.test_a_negative_or_empty_answer_cancels_identically_for_every_verb`, `...test_yes_applies_a_retry_and_audits_the_ordinal_it_created`, `...test_yes_applies_the_stop_after_the_scope_was_echoed`, `test_achat_confirm.InteractiveGateTests.test_a_terminal_on_stdout_only_is_not_enough`, `...test_rotation_refuses_confirm_on_a_terminal_too`, `test_achat_token_surface.TokenChannelTests.test_stop_with_a_valid_token_on_a_terminal_never_prompts` |
| a Windows interpreter cannot deny read access to a `0000` file | `test_achat_exitcodes.UnreadableStoreTests.test_a_mode_zero_database_is_one_error_line` |
| a Windows interpreter carries no POSIX owner-only mode | `test_achat_state.PermissionTests.test_a_root_that_cannot_be_probed_is_unmeasured`, `...test_a_transcript_that_grants_group_access_is_degraded`, `...test_an_absent_root_is_unmeasured`, `...test_an_owner_only_root_is_enforced` |

The last four are the skipped half of `IT-3`'s at-rest permission control, which
is why no non-skipped test asserts `PERMISSIONS_ENFORCED` on this host (section
11). The set-equality assertion reads **load-time markers only**: a `skipTest()`
inside a test body would move the run's `skipped=` numeral without reddening the
set, so this table - not the module's constant - is the evidence for this run's
eleven.

### 10.3 The numeral ledger

Every figure this note states, with the command that produced it, at `17f18a4`
except where the cell names another revision. `COLUMNS`, where it matters, is
injected into the **child** environment by a Python driver; on this host
`COLUMNS=... python.exe` through the shell does not reach the interpreter.

| Section | Figure | Command | Value |
| --- | --- | --- | --- |
| header, 1 | landings on the branch | `git rev-list --count e26062a..17f18a4` | **46** |
| 2 | landings of this pass | `git log --oneline 3fcf7ef..17f18a4 \| wc -l` | **7** |
| 2 | paths per governance commit | `git show --name-only --format='' 6aa8b8c \| sed '/^$/d' \| wc -l` | **1** (and **1** for `17f18a4`) |
| 3 | register rows / requirement ids / markers / keywords | the four `grep` rows of section 3 | **11 / 14 / 14 / 14** |
| 3 | `1.15.0` occurrences | `grep -n '1\.15\.0' spec/acpgen_and_monitor.spec \| wc -l` | **2** |
| 3, 9 | spec diff since the base | `git diff --stat f15564a..HEAD -- spec/` | **1 file, +181 / -23** |
| 4.3, 6 | runs / status widths, six states | section 6's matrix, driver `build/previews/C2e/c2e_matrix.py` | runs **57/58/57/57/61/55**, status **49/50/59/62/53/47** |
| 4.3 | the widest phase-bearing line | same matrix, `max(len(line))` over the phase-bearing lines | **62** |
| 4.4 | half-migration refusal width | `main`-level probe on a store whose `phase` column was dropped | **180** columns, no traceback |
| 5 | the five refusals | section 5's in-process probe and `len()` on each constant | **35 / 77 / 68 / 67 / 33** (26 at the seam) |
| 5 | `used` after a mismatch | `SELECT used FROM tokens WHERE step='prod'` after the refused call | **1** |
| 6(b) | the six help pages | driver `build/previews/C2e/c2e_help.py`, `COLUMNS` 40/80/120/200, prog `python.exe -m orchestration` | widest **80** on all six, page sha256 identical across the four widths |
| 10.1 | the suite | the acceptance command above, at `9fdc424` | **Ran 1419 tests, OK (skipped=11)**, exit 0, 56.647 s (an intermediate run at `17f18a4`, before section 10's module existed, printed `Ran 1400`, 57.878 s) |
| 10.2 | the skips | the `-v` run's `skipped '<reason>'` lines | **11** |
| 9 | blob digests and line counts | `sha256sum` / `wc -l` over `git show <rev>:spec/...` | `8fc1bd41...`/3079 -> `ef668c20...`/3237; `8140ed22...`/127 unchanged |
| 9 | locators | `grep -c '^    (DOCUMENT_' tests/test_spec_blob_pin.py` | **9** |
| 9 | the sweep | `git grep -o '8fc1bd41'` / `git grep -o '3079'` at `5bee32a` | **45** in 8 files / **23** in 6 files |

**Superseded numerals, and why they must not be restated as current.** The plan's
`AC-30` baseline - `create codex --help` **136**, `start --help` **196**,
`sandbox run --help` **198** at `COLUMNS=200`, `issue-token --help` **121**/`127`
- were the `5bee32a` pre-`C2b` measurements, taken before the parser pinned its
formatter. They are **no longer current**: every one of the six phase-bearing
pages is now widest **80** at 40, 80, 120 and 200 columns and byte-identical
across them (section 6(b)). A reader who needs the pre-landing figures reads them
as the baseline of that column, never as a measurement of this tree.

**The one numeral this note cannot state is its own commit.** A commit cannot
carry its own SHA, so this file is read at `git log --oneline -1` and every other
figure above is anchored to `17f18a4`.

### 10.4 Independent verification at the landing (C4)

Written by the `tester`, independently, at the landing commit. Frame: worktree
`/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `git rev-parse HEAD` ->
`9fdc4249b15377f2de170fdf5f54a8a74ef5fcc1` (C3), `git status --porcelain` -> **0
lines** before and after this verification, win64 CPython **3.14.7** (`MSC v.1944
64-bit`, `Windows-11-10.0.26300-SP0`), sqlite **3.50.4**, repository `.venv`.
Every value below is measured at `9fdc424` unless its cell names another commit;
`COLUMNS` is injected into the child environment by a Python driver, never
through the shell. No file was modified except this section.

**The acceptance run, re-measured at the landing:**

```text
$ cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
Ran 1419 tests in 56.647s

OK (skipped=11)
```

exit **0**, wall clock 56.9 s, same interpreter and host as above. **This is a
`tests/`-tree count and never a Part A section 12 count** (`R-A-08`, `D-22`):
`NT-PARTA-SUITE` is open and no family of figures here says anything about a
Part A case list.

**The eleven skips, by id, from a loader walk** (`testsRun` 1419,
`len(skipped)` 11, so the count and the set are the run's own):

```text
test_achat_confirm.ConfirmationOnATerminalTests.test_a_negative_or_empty_answer_cancels_identically_for_every_verb
test_achat_confirm.ConfirmationOnATerminalTests.test_yes_applies_a_retry_and_audits_the_ordinal_it_created
test_achat_confirm.ConfirmationOnATerminalTests.test_yes_applies_the_stop_after_the_scope_was_echoed
test_achat_confirm.InteractiveGateTests.test_a_terminal_on_stdout_only_is_not_enough
test_achat_confirm.InteractiveGateTests.test_rotation_refuses_confirm_on_a_terminal_too
test_achat_token_surface.TokenChannelTests.test_stop_with_a_valid_token_on_a_terminal_never_prompts
test_achat_exitcodes.UnreadableStoreTests.test_a_mode_zero_database_is_one_error_line
test_achat_state.PermissionTests.test_a_root_that_cannot_be_probed_is_unmeasured
test_achat_state.PermissionTests.test_a_transcript_that_grants_group_access_is_degraded
test_achat_state.PermissionTests.test_an_absent_root_is_unmeasured
test_achat_state.PermissionTests.test_an_owner_only_root_is_enforced
```

The set equals the plan's enumeration: 5 x `test_achat_confirm` (3
`ConfirmationOnATerminalTests` + 2 `InteractiveGateTests`), 1 x
`test_achat_token_surface.TokenChannelTests`, 4 x `test_achat_state.PermissionTests`,
1 x `test_achat_exitcodes.UnreadableStoreTests`; set 5/1/4/1, total 11.

**The landing count differs from section 10.1's figure, and the difference is
measured, not estimated.** `loadTestsFromName` walked over every module at
`9fdc424` counts `test_release_docs` **19**; `1419 - 19 = 1400`, which is section
10.1's figure at `17f18a4`. `git show --name-only 9fdc424` carries
`tests/test_release_docs.py`, `git log --diff-filter=A -- tests/test_release_docs.py`
-> `9fdc424` only. So section 10.1's numeral is a **pre-C3** count (true at its
stated commit) and its delta decomposition (`63 = 6 + 32 + 19 + 6`) omits those
19 tests; the delta measured at HEAD from `1337` is **82**. This is finding 1
below, not a code behaviour.

**Per-check record (`AC-1` to `AC-34`, plus `AC-16b`).** "Green" means the check's
own stated value reproduced and its red condition did not occur.

| Id | Command (abbreviated) | Measured value at `9fdc424` | Verdict |
| --- | --- | --- | --- |
| `AC-1` | block-scoped extraction of the two `Constructor: ...` spans in `spec/acpgen_and_monitor.spec` vs `acpgen.gui.CONSTRUCTOR_LINE` and `monitoring_gui.about_text` | exactly 1 span per block, both `Constructor: FPS Mobility and Transports - DBBI`; `CONSTRUCTOR_LINE == "Constructor: " + CONSTRUCTOR`; `about_text("1.17.0").splitlines()[-1]` equal | green |
| `AC-2` | the same test modules with `monitoring_gui.CONSTRUCTOR` mutated to `MC config` in memory, then restored | unmutated `run=11 failures=0`; mutant `run=11 failures=2` (`test_about_text_ends_on_the_composed_line`, `test_the_two_surfaces_compose_the_line_the_same_way`) | green |
| `AC-3` | the acceptance command above, clean tree, plus the loader walk | `Ran 1419 tests`, `OK (skipped=11)`, exit 0, 56.647 s; testsRun 1419; skip set = the eleven ids | green |
| `AC-4` | `git diff --name-only f15564a..9fdc424 -- spec/`; `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`; `git show 5ce5d71:...` vs `git show 9fdc424:...` | exactly `spec/acpgen_and_monitor.spec`; `5ce5d719807a...`, `ef668c20...`, `3237`; both texts `ef668c20...` / 3237 | green |
| `AC-5` | release anchors `One scope of the closed set` (`:175`) and `form, so a flag spelling outside it` (`:531`); the `Scope:` / `Expiry (UTC):` / `Reopen trigger:` rows in both carriers | no `residue` in either anchored paragraph; three fields at `docs/releases/v2.3.0.md:184-186` and `docs/tasks/acpgen-v2.3.0.md:935-937`, naming `--pwd`, `-P`, `/password` | green |
| `AC-6` | `git grep -c 'prove what ran' 9fdc424 -- docs/monitoring.md docs/tasks/acpgen-v2.3.0.md`; `git diff e26062a..9fdc424` added lines | 1 and 1 (total 2); both are `+` insertions, not carried text | green |
| `AC-7` | `git grep -o 'count e26062a\.\.HEAD' 9fdc424 -- '*.md' ':!docs/plans/*' ':!docs/tasks/acpgen-v2.3.0-review.md'`; `git rev-list --count e26062a..9fdc424` | 0 typed totals; count **47** (46 at `17f18a4`, +1 for C3) | green |
| `AC-8` | `git diff --name-only e26062a..9fdc424` (178 paths) vs the path tokens of the v7 plan, the closure plan and the closure note | 178/178 paths are owned by a plan row or named in a document, **but** C3's row names ten doc paths and not `tests/test_release_docs.py`, which `9fdc424` carries | **red** (finding 1) |
| `AC-9` | the `IT-3` row, `docs/tasks/acpgen-v2.3.0.md:1061`, against the legend at `:1038` | one row, one state token `re-accepted for v2.3.0`, trigger `the first POSIX run at default umask`; neither legend word used as the state | green |
| `AC-10` | the seven spec greps and the three declarations | 11 register rows / 0 `v1.16` / 14 ids / 14 keywords / 14 markers / 2 `1.15.0` lines (`:3171`, `:3195`) / 1 reader claim; `spec:58`, `spec:63`, `spec:2879` and `orchestration/__init__.py:3` all `1.17.0`; `python -m orchestration --version` -> `python.exe -m orchestration 1.17.0` | green |
| `AC-11` | five populations (A fresh, B legacy, C `phase`-only, D pre-v1.6, E second open) with a `sqlite3.connect` spy installed after each fixture, `>=1` row each | ALTERs `[]`, `["phase","phase_source"]`, `["phase_source"]`, `["phase","phase_source"]`, `[]` plus **no** `BEGIN IMMEDIATE` for A and E; D's full trace `["request_hash","phase","phase_source"]`; `("TEXT",1,"'dev'")` and `("TEXT",1,"'unrecorded'")` in all five; order A differs from B and D, C equals B; duplicate `ADD COLUMN` inside one `BEGIN IMMEDIATE` leaves PRAGMA and `sqlite_master.sql` byte-equal; `Store.create` `phase` default `None`; `paused=1` accepted, `phase_source='bogus'` raises `IntegrityError`, `phase='staging'` accepted | green |
| `AC-12` | `grep -n '^## ' docs/tasks/acpgen-v2.3.0-closure.md`; `grep -c '<token>'` per token, counted in **lines** over this note including this row | thirteen sections 1-13 present; the token counts are those of the text this landing carries - `62481f3` plus act A's §12.3 block - and they move when the block moves: `N-5` 6, `N-6` 4, `N-11` 2, `IT-3` 5, `R-A-14` 7, `SE-2` 22, `SE-1` 16 (at `62481f3` alone the last two read 18 and 14; every count is a mention of the token, not a claim, and this row contributes one mention of each) | green |
| `AC-13` | `git grep -n 'GRANTED' 9fdc424 -- docs/tasks docs/releases` (excluding `WITHHELD`); `git diff --name-only ae47dbb..9fdc424 -- spec/` | **0** `GRANTED` rows; 0 `spec/` paths after `C2c` | **expected not yet** - `C5` owes the verdict; not a defect of this landing |
| `AC-14` | `views.runs_text` and `views.status_lines` on the declared fixture (six states, `kind=codex`, 25-char stamp, `awaiting approval`) | every row carries the token last; widths runs **57/58/57/57/61/55**, status **49/50/59/62/53/47**; widest phase-bearing line **62**; `monitoring_gui.AGENT_COLUMNS` unchanged and `phase` appears nowhere in the module | green |
| `AC-15` | `git grep -o '8fc1bd41' 9fdc424 -- '*.md' ':!docs/plans/*'`; `git grep -o '3079'`; manual classification of every hit | `8fc1bd41` **55** in 9 files, `3079` **30** in 7 files; all are pair rows, command-anchored claims or dated records **except** one present-tense residue (finding 2) | **red** (finding 2) |
| `AC-16` | `grep -rn 'default="dev"' orchestration/*.py`; `inspect.signature(Store.create)`; one no-flag run per creation path | 0 argparse defaults; `phase` default `None`; `create codex`, `create vibe`, `create acp` and `start <spec-file>` each record `('dev','default')` | green |
| `AC-16b` | `sandbox.sandbox_run(..., phase=None)` and `phase='prod'` with a matching token, backend seam patched, sandboxes row pre-inserted; the same through `mcp._call_tool`; `phase='staging'` at both | `('dev','default')`, `('prod','explicit')`, MCP `('dev','explicit')`; `staging` refused with `phase must be dev or prod.` | green |
| `AC-17` | `create codex req --phase staging` and a 200-byte operand; `start abcd1234efgh --phase prod` and `--phase dev` in a workspace holding only `AGENTS.md`; both `issue-token` directions; `Store.create(phase='staging')` | 35 columns, exit **2**, one line, no echo, no store; 77 columns, exit **1**, one line, no store, identical for an explicit `dev`; 67 columns, exit **2**, both directions; 26 columns at the seam, no traceback, no echo; `grep -rn 'Unknown phase' orchestration/` -> 0 | green |
| `AC-18` | walk of all 33 parsers; distinct `--phase` help texts; `list`/`status` gloss | 6 `--phase` actions, **1** distinct help text equal to `PHASE_HELP`, naming `dev`, `prod`, `dev (default)`, `Refused on an existing run.`; 2 parsers carry the `-`/`unknown` gloss; metavar `{dev,prod}` derived | green |
| `AC-19` | `grep -cE '^[0-9]+\. \*\*S1-[0-9][0-9]' spec/...`; `python -m unittest test_spec_truthup` | 23 item markers `S1-01`..`S1-23`; the assertion exists (`:480-487`) and replants a gap and a duplicate; module `Ran 43 tests ... OK` | green |
| `AC-20` | `docs/tasks/spec-blob-pin.md:344-352` movement row; `grep -c '^    (DOCUMENT_' tests/test_spec_blob_pin.py` | before: `3fcf7ef`, `8fc1bd41...`/3079, `8140ed22...`/127, differs **no**; after: `ef668c20...`/3237, monitoring unchanged, differs **yes**; 9 locators. Two defects: no `git rev-parse HEAD` in the after cell, and the before HEAD is stale (finding 3) | **red** (finding 3) |
| `AC-21` | `grep -c 'DEFAULT_PHASE = "dev"'`; `PHASES =`; `def resolve_phase`; metavar; `state.DEFAULT_PHASE = "prod"` patched | the first numeral measures **0** (the approved shape is `DEFAULT_PHASE = PHASES[0]`), so the check's own stated `1` cannot reproduce; `PHASES =` 1, no resolver, metavar derived, no typed `{dev,prod}`, patched `dflt_value` -> `'prod'` on a fresh **and** a legacy-B store | **red by check definition** (finding 4); substance green |
| `AC-22` | `create()` provenance read-back; legacy row | `('dev','default')`, `('dev','explicit')`, `('prod','explicit')`; a legacy row reads `('dev','unrecorded')`; `staging` refused | green |
| `AC-23` | the six states on the declared fixture; 200-byte and newline-bearing values | marker `(<source>)` on `status` line 1 only, never on `runs_text`; `unknown` and `-` as stated; a 200-byte value renders `phase unknown` with no echo; a newline-bearing value changes no line and no line count | green |
| `AC-24` | `sqlite_master.sql` of a fresh and a migrated store vs `CHECK (phase_source IN ({phase_source_check()}))`; `phase_source='bogus'`; `phase='staging'` | clause byte-equal in both DDL texts; `bogus` raises `IntegrityError: CHECK constraint failed`; the DDL default satisfies the CHECK on a table holding one legacy row; `staging` accepted at rest | green |
| `AC-25` | a `phase_source`-without-`phase` file opened through `Store` and through `main(['list'])` | `WorkflowError`, one sentence naming the `.sqlite3` path and `phase`, not `database is locked`, not `ProgrammingError`, no traceback; PRAGMA and `sqlite_master.sql` byte-equal after the refusal; a fresh `BEGIN IMMEDIATE` 0.03 ms later; CLI exit **1**, one `Error: ` line; the repair path is stated in section 4.4 | green |
| `AC-26` | `issue-token` both directions; `consume_sandbox_token` match, mismatch, reused, expired, wrong action; MCP mismatch; `_validate_arguments`; the schema | `sandbox_run` without `--phase` refused, `sandbox_stop` with it refused; mismatch -> `--phase does not match the token issued for this sandbox run.` with `used` **1** and 0 runs created; reused/expired/wrong-action refused with `used` unchanged (0); undeclared argument refused; `phase` required with `enum: ['dev','prod']` derived; no typed list in `mcp.py` | green |
| `AC-27` | table-scoped extraction of `SE-2`'s six fields in the authority, the release document and this note; `SE-` id sets; the `SE-1` quote | the six field names present and field-wise **equal** (normalised) in all three; id sets `{SE-1, SE-2}` equal; `2027-03-06T00:00:00Z` byte-identical in all three; `Residual scope (8 items)` in all three; `ACCEPTED risk SE-1.` quoted verbatim (491 chars) in the release document **plus** a separately labelled row; `delivery.spec_release('.')` -> `v2.3.0` | green |
| `AC-28` | `git grep -nE 'currently .{0,2}1\.15\.0\|pin did not move\|re-pins nothing\|dev. by default' 9fdc424 -- CHANGELOG.md docs/monitoring.md docs/tasks/acpgen-v2.3.0.md docs/releases/v2.3.0.md` | 4 hits, in 3 files: `CHANGELOG.md:136` (a superseded-in-part correction), `acpgen-v2.3.0.md:10`, `:677` and `:828` (a corrected pair and two dated records at `406c238`); `docs/monitoring.md` and the release document 0 | green |
| `AC-29` | `git diff --name-only f15564a..9fdc424 -- 'docs/**' ':!docs/plans/*' CHANGELOG.md`; the governance subset; `git diff --numstat`; CRLF counts of both blobs | 10 paths, all inside the plan's ten `C3` paths; governance subset `{agents/product_designer.md, agents/team_lead.md}` separate; largest rewrite 299/81 in a 1000-line document, no whole-file rewrite; 0 CRLF in every base and head blob | green |
| `AC-30` | recursive walk of `_SubParsersAction.choices`; six `--help` pages at `COLUMNS` 40/80/120/200, prog `python.exe -m orchestration` | 33 parsers, **0** unpinned; `grep -c formatter_class orchestration/__main__.py` -> 1; every one of the six pages widest **80** at 40/80/120/200 with **1** page sha256; no line above 80 at 80; `list`/`status` widest 74. The plan's 136 (`create codex`), 196 (`start`), 198 (`sandbox run`) at 200 and 121/127 (`issue-token`) are the **pre-landing baseline** of `5bee32a` and are not current; the post-landing value is 80 on all six | green |
| `AC-31` | the pasted `C2e` block, rows S1-S6 and the help matrix; S1/S2 widths re-measured independently on the declared fixture; S3/S4 delegation read in `mcp._call_tool` | rows S1-S6 and the six-page matrix present with command, prog, `COLUMNS`, host and commit; my independent S1/S2 widths equal the block exactly; S5 (mutating response line 2) and S6 (GUI pane) were not re-driven here, Tk never started, which the block declares as observation | **partial** - S5/S6 unverified by execution |
| `AC-32` | `git show --name-only --format='' 6aa8b8c` and `17f18a4`; `git grep -c 'all screen sizes'`; `git grep -c 'reservation'`; `grep -c 'D-34'` | 1 path each, both under `agents/`, neither commit carrying a file under `orchestration/`, `acpgen/` or `spec/`; `all screen sizes` -> 1; `reservation` -> 2; `D-34` -> 7 | green |
| `AC-33` | `AGENT_COLUMNS`; the runs tree `columns=`; `backends.ACP_COMMANDS`; `delivery.spec_release('.')`; `grep -rn 'PRAGMA user_version' orchestration/`; the two-`ALTER` rollback | `('id','tag','kind','pid','source','last_seen','running','command')`; `("id","kind","created","paused")`; seven verbs, `gui` absent; `v2.3.0`; 0 hits; the rollback leaves PRAGMA and `sqlite_master.sql` byte-equal | green |
| `AC-34` | `grep -c '^\| \*\*AC-' docs/plans/acpgen-v2.3.0-closure-plan.md`; ledger rows in plan section 4.1; `git grep -o 'count e26062a\.\.HEAD'` | 35 rows (`AC-1`..`AC-34` plus `AC-16b`); 19 ledger rows; 0 typed totals. Three plan numerals do not reproduce or are labelled baseline (`AC-21`'s literal, `AC-30`'s and `AC-17`'s baseline cells), which is a check-text defect, not a landing defect | **partial** |

**Result: 28 of the 35 rows are green; 3 are red (`AC-8`, `AC-15`, `AC-20`); 1
is red on its own wording (`AC-21`); 1 is expected not yet (`AC-13`, `C5`); 2
are partial (`AC-31`, `AC-34`).**

**The red and unverifiable items, with their cause.**

1. **`AC-8` and section 2's record (blocking).** `9fdc424` carries an eleventh
   path, `tests/test_release_docs.py`, 19 tests measured; the plan owns it in the
   **`C2b`** row, and section 2's `C3` row names only the ten documentation paths,
   so the landing that carries it does not record it. The header's `Scope` row
   ("no file under `spec/`, `orchestration/`, `acpgen/`, `tests/` or `agents/` is
   edited by this task") is false for its own commit. Consequence measured above:
   section 10.1's `1400` is a `17f18a4` figure and is 19 short at the landing
   (1419), and its delta decomposition omits the 19. Cause: a test module landed
   with the documentation commit.

2. **`AC-15` (blocking, record).** `docs/tasks/transcript-reader-redaction.md:206`
   still reads, in the present tense, "The authority blob is `8fc1bd41...`, 3079
   lines" at a commit whose authority is `ef668c20...` / 3237. The file's
   correction notice is a blockquote at its head (`:3-11`), which corrects the
   pointer by name, and `C3`'s owned set allowed a **banner-only** correction
   there, so the body sentence was not rewritten. Cause: one corrected surface at
   the top of a file whose body still states the old value in the present tense.

3. **`AC-20` (blocking, record).** The movement row's "after the write" cell
   carries `sha256` and `wc -l` but no `git rev-parse HEAD`, and its "before" cell
   names `3fcf7ef` while section 9 names `dd6ee4f`, which is `C2a`'s parent
   (`git rev-parse 5ce5d71^` -> `dd6ee4f`). The blob itself is not in doubt
   (`git show 3fcf7ef:spec/...` and `git show dd6ee4f:spec/...` are both
   `8fc1bd41...` / 3079, and `git diff --name-only 3fcf7ef..dd6ee4f -- spec/` is
   empty), so only the HEAD numeral is stale. Cause: the pre-write measurement
   predates `C1b` and `C1`.

4. **`AC-21` as worded (plan defect, not landing defect).** Its first numeral,
   `grep -c 'DEFAULT_PHASE = "dev"'` -> `1`, measures `0`, because the approved
   shape is `DEFAULT_PHASE = PHASES[0]` (plan section 3.2 and `AC-21`'s own
   "derived" clause). Every substantive clause of the row is green. The check
   text needs the derived form; the code needs nothing.

5. **`AC-13` (expected not yet at the time of writing).** No verdict row existed
   at the landing; `C5` owed the ITSO verdict at `ef668c20` / 3237, and no
   `spec/` write followed `C2c`. Reported as owed, not as a defect. This item
   deliberately does not spell the grant token, so the sweep `AC-13` runs
   returns exactly one row at the commit that carries the verdict: the verdict
   itself (`C-1` of the ITSO record, closed here).

6. **`AC-31` and `AC-34` (declared limits).** `S5` (a mutating MCP response's
   second line) and `S6` (the GUI status pane) were read and their renderer
   re-measured, but not re-driven here; Tk was never started and the note's own
   block labels those cells observations. `AC-34`'s self-referential count cannot
   be verified from outside the plan, and three plan numerals are stale as above.

**Regression probes the plan did not name, all clean.** A scratch workspace
holding only `AGENTS.md`: `create codex` -> exit 0, `list` -> `0bbd6c4cfad4
codex 2026-12-06T10:33:44+00:00  phase dev`, `status` -> line 1 `... pending
phase dev (default)`, `issue-token --sandbox s1 sandbox_run --phase dev` and
`issue-token <run> resume` -> exit 0 with a 43-character token each, `--help` ->
exit 0, `--version` -> `python.exe -m orchestration 1.17.0`, an unknown verb ->
exit 2 from argparse, and `list` without `AGENTS.md` -> exit 1 with one `Error: `
line. A legacy database (neither column, one row) opened through the CLI: `list`
-> exit 0 and `... phase dev`, `status` -> `... phase dev (unrecorded)`, a second
open -> exit 0 and the PRAGMA carries `phase ("TEXT",1,"'dev'")` and
`phase_source ("TEXT",1,"'unrecorded'")`. MCP over stdio: `tools/list` -> 14
tools, `orchestration_sandbox_run` requiring `name`, `request`, `phase` with
`enum: ["dev","prod"]`, `orchestration_list_runs` on an empty store -> empty text
with `isError: false`, and a bogus token -> `isError: true` with
`Error: Invalid, expired, used, or mismatched token.` Nothing in these probes
contradicts the note; the two counts and the `Scope` row of finding 1 are the
note's own, and they do.

**Conclusion of this verification.** Every behavioural check of the landing is
green: the declaration budget (11/0/14/14/14/2 and three `1.17.0` declarations),
the migration contract on five populations, the render grammar and its 62-column
phase-bearing bound, the five refusals on their real channels, the token-bound
operand with the spend, the pinned help formatter over six pages, the frozen
surfaces and the two governance landings. The three red rows and the one red
wording are **record and check-text defects**, correctable in documentation
without a code change, and they must be corrected before `C6` finalises the
release document; `AC-13` stays owed to `C5`.

### 10.5 Two check literals the landing corrects, and why

Two rows of the plan's check table cannot execute as written. Both are corrected
here by measurement, and neither correction relaxes a property.

- **`AC-21`'s first clause** reads `grep -c 'DEFAULT_PHASE = "dev"'
  orchestration/state.py` -> 1. The approved code shape is the *derived* one the
  plan's own section 3.2 mandates - `DEFAULT_PHASE = PHASES[0]` - so that literal
  can never be 1: the grep returns **0** at `9fdc424`, by design, not by defect.
  The substantive clauses are green and asserted by
  `tests/test_orchestration_phase.py::PhaseDomainTests`: one `PHASES = (`, no
  `resolve_phase`, a metavar derived from the tuple, and patching
  `state.DEFAULT_PHASE = "prod"` moving `dflt_value` to `'prod'` on a fresh **and**
  a legacy store. The check is executed against the derived form; the typed
  literal is withdrawn.
- **`AC-30`'s numerals** (136, 196 and 198 at `COLUMNS=200`, and 121/127 for
  `issue-token`) and **`AC-31`'s** file:line offsets are the `5bee32a` baseline.
  At `9fdc424` all six phase-bearing pages are widest **80** at `COLUMNS` 40, 80,
  120 and 200 and byte-identical across them, and the surfaces sit at the offsets
  section 6 records. A baseline cannot be re-measured after the change that moved
  it; it stays labelled baseline and is never restated as current.

## 11. Condition closure, including the `S1` decision-token obligation

**The row count is a derivation, never a typed total.** The condition set is
enumerated in [acpgen-v2.3.0.md](acpgen-v2.3.0.md) section 6 (`C1`-`C13`,
`IT-1`-`IT-11`), and this section records only what this pass changes: what is
closed, what is registered, and what an `open` row now means.

### 11.1 Closed or re-accepted by this pass

| Row | Was | Now | Evidence |
| --- | --- | --- | --- |
| `IT-3` | the at-rest permission control, two subjects: `PERMISSIONS_ENFORCED` and the mode-`0000` read refusal have no non-skipped assertion on the acceptance host | **re-accepted for `v2.3.0`** - one state token (`D-2`), trigger named: the first POSIX run at default umask asserting `PERMISSIONS_ENFORCED`. The re-acceptance records a state and authorises nothing beyond `v2.3.0` | the five skipped ids of section 10.2; the re-acceptance is an acceptance, not an approval |
| `DB-02` | the migration's check-then-act | **closed**: the snapshot is read inside the one `BEGIN IMMEDIATE` (`13.1`) | section 4.4 |
| `DB-05` | `phase` was write-only | **closed**: the renderer reads it on two surfaces and the provenance on one | section 4.1 |
| `DB-07` | a migrated row was indistinguishable from a choice | **closed for new rows** by `phase_source`; legacy rows read `unrecorded` | section 4.2 |
| `DB-12` | the two `ALTER`s were not crash-atomic against a kill | **closed** by the one transaction | plan section 6, `dba` measurement |
| `N-5`, `N-6`, `N-7`, `N-11` | open | **registered and written**: sections 2, 7 and 8; `N-7`'s typed totals are replaced by `git rev-list --count e26062a..<rev>` at a named rev, in this note and in the aggregate note and release document (`AC-7`) | this note |
| `N-8`, `N-10` | open | **refuted, not fixed** (`D-3`): the previous pin `8fc1bd41...` / 3079 was verified **equal** at `f15564a`, `579dff4`, `9f42713` and `5bee32a` (`git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum` at all four, one digest), and `git diff --name-only 9f42713..5bee32a -- spec/` -> empty, so nothing was drifting while the claim was made | the four-revision equality measurement |

### 11.2 Registered unmet, with an owner

| Obligation | State | Owner | Reopen trigger |
| --- | --- | --- | --- |
| the `S1` "each item names a decision token" obligation of `R-A-10` | **registered unmet, not asserted**: the assertion covers item **markers** (`S1-01`...`S1-23`, each once, strictly increasing), which is what the spec's own `*Check:*` claims after the reword; 20 of 22 items named no decision token before the write and the amendment does not retrofit them | `spec_specialist` | the `S1` retrofit being scheduled |
| the act-level reservation precondition of `R-A-14` | **normative and unenforced**: no machine-readable reservation exists in `v2.3.0` (`D-10`); its carrier is this note's per-landing table (section 2) plus the run's request text | `team_lead` (rule 8) | a reservation mechanism landing |
| `B-3`, and with it `C9`, `C12`/`IT-10`, `IT-11` | **superseded**: the verdict at `ef668c20...` / 3237 was issued at `6639bbf` and is void; the live record is `WITHHELD` at `2df8299c...` / 3304, reviewed at `5956875` (`docs/tasks/acpgen-v2.3.0-release-cut.md` section 7.5), so `ef668c20...` / 3237 is history and the obligation is carried there | `itso` | the re-issued verdict's own conditions |

### 11.3 Named debts this pass introduces or keeps visible

| Code | Subject | Owner | Reopen trigger |
| --- | --- | --- | --- |
| `DB-08` | the domain is unenforced at rest: `UPDATE runs SET phase='staging'` is accepted and a newline-bearing value is stored | `developer` | the `DB-04` schema-versioning landing |
| `DB-10` | `phase_source` reads `unrecorded` for every pre-landing row, so a run that did record a choice is not recoverable | `developer` | the provenance of a historical run being cited as evidence |
| `DB-13` | the bound phase lives in `tokens.step`, a column named for a step | `developer` | any other use of `tokens.step` for a sandbox action |
| `DB-14` | `phase_source`'s CHECK constrains new writes only; rows that gained the literal at `ALTER` time were validated against the column default | `developer` | a backfill that writes a value outside the set |
| `DB-18` | `tokens.used = 1` means consumed by a matching call **or** spent by a refused mismatch; no column separates them | `developer` | a `tokens.refusal` column, or any audit reading `used` as "the action ran" |
| `DB-21` | `start`'s path-or-run-id overloading: an argument that is a file named like a run id is read as a spec file, so `--phase` applies to the run that call creates (the designer's `F1`, labelled `DB-19` in the pasted block) | `developer` | a `start` form disambiguates the two |
| `DB-22` | the GUI status pane is the only text pane without `font="TkFixedFont"`, so its columns do not align visually (the designer's `F3`, labelled `DB-20` in the pasted block) | `product_designer` | the next GUI change |
| `DB-04` | migrations are presence-inferred; no `PRAGMA user_version` | `architect` | the schema-versioning landing; no fifth column on `runs` is authorised in this landing |
| `DB-16` | the generated hub and link DDL enforces the **pair** key, not hash-key identity: one row per hash key is a loader invariant, held by the `first_seen` grouping and the hash-key-only anti-join, and the authority records it as such since `T1b-2` ([hub-key-uniqueness.md](hub-key-uniqueness.md) §3) | `dba_dwh_specialist` | any landing that changes the generated hub or link DDL, or any loader change that stops holding hash-key uniqueness by the `first_seen` grouping and the hash-key-only anti-join |

Neither `DB-21` nor `DB-22` blocks this landing: `DB-21` is a pre-existing
overloading of `start` that cannot silently write a phase the operator did not
choose, and `DB-22` is a font inconsistency on a pane whose token stays
unambiguous because it is the last field. Both are new identifiers: the
Part B generator repairs keep `DB-19`/`DB-20`, which they held first.

### 11.4 What an `open` row means here

An `open` row is a state with an exit: each names what would close it. No row
joins a blocked code with a pass, and no `closed` row is an approval. `C9`,
`C12`, `IT-10` and `IT-11` stay open for one reason each and none of them is
documentation's to close.

## 12. The accepted risks `SE-1` and `SE-2`

Both are stated by `R-A-14` and carried by this note and by
[the release document](../releases/v2.3.0.md) with the **same six fields**; the
identifier sets are equal (`{SE-1, SE-2}`) across the authority, the release
document and this note (`AC-27`). One ceiling was delegated for the accepted risks
of this release, and it is not re-derived.

### 12.1 `SE-2`, six fields

| Field | Content |
| --- | --- |
| Subject | The declared default of `runs.phase`, `dev`, as shipped in `orchestration/state.py` and declared normatively here, for `v2.3.0` only, at a landing where `DB-04`'s presence-inference trigger fires for the third time; it authorises no bypass act and waives no finding. |
| Residual scope (8 items) | (1) every run created without an operand is bypass-enabled; (2) pre-landing rows carry `dev` with `unrecorded` provenance; (3) rule 8's reservation record has no machine-readable mechanism; (4) the domain is unenforced at rest (`DB-08`); (5) a stored `explicit` proves no act - a direct `UPDATE` can forge it; (6) the bound phase lives in `tokens.step`, a column named for a step (`DB-13`); (7) a sandbox token stays live from issue to presentation for its `ttl` (300 s default), so one token buys one phase choice, and a token spent by a refused mismatch is indistinguishable from one consumed by a successful call (`DB-18`); (8) every open of a `v2.3.0` database is a presence-inferred migration (`DB-04`). |
| Owner | accountable `itso` (currency, and re-review at every commit); authorising operator, quoted verbatim in the release document; mechanism debts `developer` (`DB-04`, `DB-07`, `DB-08`, `DB-13`, `DB-18`). |
| Expiry (UTC) | `2027-02-06T00:00:00Z` - re-issued at the landing that writes this cell, and strictly earlier than the one ceiling this release delegates to its accepted risks, which `SE-1` keeps, so the re-issue adds a bound instead of inheriting one. The landing that writes this cell is consumed by it: its own write does not fire the earlier event below. |
| Expiry, earlier event | The acceptance also ends at the first of: (a) the first landing whose authority `Version` row is not `v2.3.0` (executable: `orchestration.delivery.spec_release()`); (b) the first write under the authority **file** `spec/acpgen_and_monitor.spec` after the landing that writes this cell, touching `R-A-12`, `R-A-13` or `R-A-14`, or that file's security clause set - the landing that carries this re-issue is consumed and does not count; (c) the first bypass taken with no recorded reservation. |
| Reopen trigger | The `DB-04` schema-versioning landing; a forged `phase` or `phase_source`; either expiry above; a re-issued `SE-2` requiring a new operator decision. An acceptance not re-reviewed at the boundary reads `EXPIRED — re-decision required`. |

The item count is **8** in all three carriers, and the ceiling is byte-identical.

### 12.2 `SE-1`, carried for the first time

`SE-1` is owed by the authority itself ("`SE-1` is carried verbatim in the release
document and is never silently re-scoped") and no earlier document carried it, so
this is compliance rather than new scope (`D-37`). It has **two** residuals and
**two** accountable roles, and it is carried as an **unmodified quote** followed
by a **separately labelled registration row** - because a verbatim quote with six
fields inside it would no longer be verbatim.

**The quote, verbatim** (Part B section 14.1, located by its wording in the
shipped blob; `git show 5ce5d71:spec/acpgen_and_monitor.spec | sed -n
'2723,2729p'`):

> **Accepted risk SE-1.** With `--verbose`, the operator's terminal may show the
> DSN, the user name and the raw driver message. This is accepted: it is an
> explicit operator action on an interactive console, the four bounds remove the
> password value, every environment-variable value and every credential-bearing
> DSN, and the alternative - opaque driver errors - makes a failed connection
> impossible to support. `SE-1` is carried verbatim in the release document and is
> never silently re-scoped.

**The registration row, separately labelled:**

| Field | Content |
| --- | --- |
| Subject | Two residuals of this release: the `--verbose` diagnostic disclosure of §14.1, and the loopback front-end's disclosure residual that Part B §20.3 attaches to this risk. |
| Residual scope (2 items) | (1) with `--verbose`, the operator's terminal can show the dsn, the user name and the raw driver message; (2) any local process can read the application name, version and constructor line from the default port, which the token, the `Host` allowlist and the method restriction reduce but do not remove. |
| Owner | accountable roles `itso` (security clauses) and `product_designer` (rendering residuals), with the operator as authoriser. |
| Expiry (UTC) | `2027-03-06T00:00:00Z` - one ceiling was delegated for the accepted risks of this release; the authority itself records `SE-1` without a bound. |
| Expiry, earlier event | The same earlier event as `SE-2`: the first landing whose authority `Version` row is not `v2.3.0`. |
| Reopen trigger | Any rendering or disclosure change on the loopback surface, `BLK-WEB-RENDER` closing, or a new diagnostic value printed outside the four bounds of §14.1. |

**A live row is never converted to a dated record to avoid a decision.** A row past
its expiry or its earlier event is edited in place to the token
`EXPIRED - re-decision required` (the authority writes it with an em dash); this
note and the release document carry the same two rows with the
same fields, and `AC-27` keeps them equal while
`delivery.spec_release('.')` still reads `v2.3.0`.

### 12.3 The gate record of the remediation plan's act A

Act A's instance of the gate record `D-18` declares
([the remediation plan](../plans/orchestrator-gui-remediation-plan.md) §3.18,
`R-5`). It is read on committed objects, it names the blob it certifies, and it
lies outside every commit it certifies, because a commit cannot carry its own
digest. The three verdicts are the three gate sessions' own, taken at
`fd7cd8ad…` / 3728, the blob of act A's second correction write. The withdrawal
write below is a third correction write and produced a fourth blob,
`58cd2caf…` / 3733, at which no verdict has been taken: the three verdicts stand
as their sessions stated them, at the blob each names, and no verdict taken at an
earlier blob - none of those three - carries over to `58cd2caf…` / 3733. Nothing
here lifts one.

**A reader must not take the three verdicts as artefacts.** None of them has a
carrier of its own: measured, the `SG-*` and `DG-*` identifiers occur in one file
only, this record, and the `SEC-A-*` ones in three - this record, `CHANGELOG.md`
and [the implementation review](../plans/orchestrator-gui-remediation-act-a-review.md)
- so no document under `docs/` is a gate session's own record. What reproduces is
each verdict's measurable support: the id walk and the `S1` walk, the per-block
counts, the parity `34 == 34`, the six-field equality and the widths
`59` / `1` / `38`. The verdicts stay as the sessions stated them, and none of
them is called green here.

**`D-18` names §12.2 for this instance; the record lands in §12.3, and this is
the ground.** The plan's §3.18 puts the act-A record in this note's §12.2, and
that path was already occupied at `5b4e5b0` by §12.2's "`SE-1`, carried for the
first time". The record lands in §12.3 for that reason, the deviation is stated
here rather than left silent, and act B's re-base of `D-18` owns the path.

| Field | Value |
| --- | --- |
| The authority blob | `spec/acpgen_and_monitor.spec`, `sha256` `58cd2caf42d2d87e8cf5cdf1e477c30d2520194d3f840498418d37cd13a469aa`, **3733** lines at `18774c64271e442f51a8fd56ebaa30a86284accd` - `git show 18774c6:spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`, plus the same two readings on the tree this record lands in. It differs from the previous pin, `fd7cd8adf8aadf45579e551abbdddc608b91fd77b66220b1b51d0b7cb548d8f3` / **3728** at `b7f19d8`, and that previous blob is the one the three verdicts below certify |
| Commit `A1`, the text | `4465c30b6e2c99e278828ccb3118503a6981eccf` - twelve texts, the new `## 21. Security review record and the release gate (normative)`, the `SE-2` re-issue as `A1` proposed it and `B1` later withdrew, the two `spec/orchestrator_gui*` mirrors and `CHANGELOG.md`; first blob `facba013…` / 3704, refused |
| Commit `A2`, its pin | `da711c31984b68b7a747ac437fb44d686057a6dc` - `tests/test_spec_blob_pin.py` alone |
| Commit `A3`, first correction write | `97a0653c0a406d4f7cbc4dd637978faac1ed17e2` - two operands no document carried (`R-A-34`'s consultation set, `R-A-36`'s in-range list) and four clause defects; second blob `17287ba7…` / 3715, still refused |
| Commit `A4`, its pin | `7422517d6cbe804fa8fc23e4dc845c2d544a9694` - `tests/test_spec_blob_pin.py` alone |
| Commit `A5`, second correction write | `b7f19d8cf7398c391f98456940956f7c87d25a94` - the in-range operand made fail-closed, the plan-row citations qualified, four mints given their bearers; third blob `fd7cd8ad…` / 3728, admitted, and the blob the three verdicts below certify |
| Commit `A6`, its pin | `62481f36760178f9757d53e4e540afb0b6e1662d` - `tests/test_spec_blob_pin.py` alone |
| Commit `B1`, the withdrawal write | `18774c64271e442f51a8fd56ebaa30a86284accd` - `spec/acpgen_and_monitor.spec` alone (`git show --name-status --format='' 18774c6` reads one path, one `M`): the `SE-2` `Expiry (UTC)` cell returns to `2027-02-06T00:00:00Z`, the paragraph under the record states the withdrawal and corrects the firing write to `24ccdaf`, and the `S1-27` item records what the landing did instead of claiming a re-issue it withdrew. Fourth blob `58cd2caf…` / 3733, stamped `2026-12-07T18:53:41+01:00` (`git log -1 --format=%cI 18774c6`) |
| Commit `B2`, its pin | the follow-up commit that carries the re-pin of `tests/test_spec_blob_pin.py` to `B1`'s blob, the two carrier cells (§12.1 below and [the release document](../releases/v2.3.0.md) §6.1), this record and `CHANGELOG.md`. It carries no authority byte, so the blob it pins stays `58cd2caf…` / 3733, and its own stamp is read back with `git log -1 --format=%cI`, because a text cannot name its own landing's instant |
| Issuer role and UTC instant | `documentalist` for the block's form and its transcription, which is the declarant `D-18` names for both, issuing on 2026-12-07 after `A6`'s own stamp and before the stamp of the commit that carries this section - the carrying commit's stamp is read back with `git log -1 --format=%cI`, because a text cannot name its own landing's instant |
| Spec gate verdict | **`ADMIT`** at `fd7cd8ad…` / 3728, by the `spec_specialist`: `SG-A1` and `SG-A2` closed, `SG-B1` and `SG-B2` closed, the id walk, the `S1` walk, the per-block counts and the `DECLARED_HEADINGS` equality unmoved, 34 items and 34 keywords. Two reservations travel with the admission and withhold nothing: `SG-A3` (material, open in part - the sixteen spans tabled below) and `SG-C1`/`SG-C2` (advisory) |
| ITSO verdict | **`WITHHELD`** at `fd7cd8ad…` / 3728, by the `itso`: redaction of every added line is clean, `SEC-A-03`, `SEC-A-04` and `SEC-A-09` are closed, and the verdict is withheld because the mandatory consultation set is incomplete for this blob - the digest is named by no consultation record, and the CISA KEV and PSF sources are still refused. It states that its verdict does not gate the approval of a plan and gates every landing of this blob |
| Design gate verdict | **`ADMIT` the text, `WITHHOLD` the behaviour** at `fd7cd8ad…` / 3728, by the `product_designer`: `F-1` is exactly the shipped sentence at widths `59` and `38` (`59 + 1 + 38 = 98`), and `DG-01`, `DG-02`, `DG-03` and `DG-07` are closed. No byte a person sees is approved until `C5`, `C6` and `C8` print and carry it |
| `SE-2`'s `Expiry (UTC)`, and the withdrawal | `2027-02-06T00:00:00Z` - the one field `A1` had moved *keeps* the instant a recorded decision set: `a0354c3`, the `achat` web-purchase `I0b` landing, wrote it (`2026-12-07T00:20:07+01:00`). `B1` returns the cell to its state at `5b4e5b0` byte-identically - `git show 5b4e5b0:spec/acpgen_and_monitor.spec \| sed -n 1082p` and the same reading at `HEAD` compare equal - and the other five fields are untouched, because the only line of the six-field block that the diff between `b7f19d8` and `18774c6` touches is this one. The three carriers `AC-27` compares move in one landing and read the same instant field for field: the authority, §12.1 above and [the release document](../releases/v2.3.0.md) §6.1. The re-issue the plan owes as `OD-18` is **withdrawn, not made** - the paragraph under the record says so in the authority's own words and so does §12.1 - and `SE-2` still reads `EXPIRED - re-decision required`, with its earlier event (b) firing at `24ccdaf`, the first authority write after `a0354c3` and the one that widens the security clause set by landing `### 11.5` and its seven clauses |
| The operator's act the re-issue rested on | **Asked, unanswered, and the re-issue is withdrawn.** The operator was asked - at `2027-02-20T00:00:00Z`, the instant `A1` had written - to sign the re-issue, to name another instant inside `(A2, 2027-03-06)`, to defer it, or to withdraw the section and the re-issue, and gave no answer; the course therefore fell to this step. Approving act A is not the `OD-18` decision: the plan's §3.1.1 and its §9 `OD-18` row reserve the re-issue to the operator, print no instant of their own, list among the acts approving act A does **not** authorise that the re-issue be made without a new decision of the operator's and that a delegate sign it, and state that a delegate signs no formal acceptance. The fail-closed course was taken: the re-issue is withdrawn, the instant a recorded decision set is restored, and `SEC-A-01` closes **on the withdrawal, not on a signature and not by a delegate**. `AC-R34`'s five limbs, restated with what is measurable now: (1) the ordering bound holds and is measurable - `A2`'s stamp `2026-12-07T17:50:21+01:00` is earlier than `2027-02-06T00:00:00Z`, and that instant is strictly earlier than `SE-1`'s `2027-03-06T00:00:00Z` - so the limb is green, on the instant in force rather than on a new one; (2) the signatory cell is **moot**, because no re-issue is claimed and no signatory is owed one, and this record does **not** call the limb green: a re-issue made later would owe the operator's signature exactly as this one did; (3) "the re-issue is the next security-set write after its issuing landing" is measured and **red** - four authority writes landed between `a0354c3` (`00:20:07+01:00`) and the withdrawal write: `24ccdaf` (`12:56:37+01:00`, which lands `### 11.5` and seven security clauses with it), `af15a06` (`13:03:12+01:00`), `7240750` (`13:23:00+01:00`) and `5668747` (`13:43:16+01:00`), with two act-A writes after them (`97a0653`, `b7f19d8`); (4) the other five fields are byte-identical across the three carriers, measurable and measured field by field - what `tests/test_release_docs.py` compares, and the guard set reads `OK` - so the limb is green; (5) no artefact describes `SE-2` as live or as discharged - green on this record's own cells and on nothing else. `AC-R34` stays red on limb 3, and none of the other four limbs turns it green |
| The `C10` instance, act B's record | **Owed and not written.** `D-18` puts it in [`docs/tasks/orchestrator-gui.md`](orchestrator-gui.md) under a `Gate record` section, appended at `C10` with the ten increments' verdicts, because a verdict on an increment cannot precede its bytes. Measured at `62481f3`: `grep -c 'Gate record' docs/tasks/orchestrator-gui.md` reads `0` |

**Journal of the two commits of the withdrawal write.** `B1`,
`18774c64271e442f51a8fd56ebaa30a86284accd`, carries the text and nothing else -
one path, `spec/acpgen_and_monitor.spec`, three changes and no fourth - and takes
the authority from `fd7cd8ad…` / 3728 to
**`58cd2caf42d2d87e8cf5cdf1e477c30d2520194d3f840498418d37cd13a469aa` / 3733**,
stamped `2026-12-07T18:53:41+01:00` (`git log -1 --format=%cI 18774c6`). **The
pin is red at `B1` by design**, for the reason this record already states: a
commit cannot carry its own digest, so `tests/test_spec_blob_pin.py` still names
`b7f19d8`'s blob until `B2` writes the re-pin. `B2` is the follow-up commit that
carries that re-pin, the two carrier cells (this note's §12.1 below and
[the release document](../releases/v2.3.0.md) §6.1), this note, the release
document and `CHANGELOG.md`; it carries no authority byte, so **both commits pin
one blob, `58cd2caf…` / 3733**, and `B2`'s own stamp is read back with
`git log -1 --format=%cI` rather than written here. **No verdict taken at an
earlier blob carries over to this one:** the three verdicts tabled above were
taken at `fd7cd8ad…` / 3728 - the `WITHHELD` ITSO verdict among them - and the
spec gate, the design gate and the ITSO re-review are owed at `58cd2caf…` / 3733
before any landing of it.

**The readings this write leaves behind**, each named with its probe so that no
figure is pinned without one, all taken in this worktree on CPython **3.14.7**,
win64, `Windows-11-10.0.26300-SP0`, from `tests/` with
`../.venv/Scripts/python.exe -B`: the guard set (`test_spec_blob_pin`
`test_static_scans` `test_design_checklist` `test_design_asbuilt`
`test_release_docs` `test_spec_truthup`) reads `Ran 189 tests`, `OK`, and per
module `28 / 12 / 46 / 28 / 21 / 54`; the full suite reads `Ran 1566 tests`,
`OK (skipped=11)`; `cd tests && ../.venv/Scripts/python.exe -B -m unittest
test_release_docs test_spec_truthup` reads `Ran 75 tests`, `OK`, which is the
carrier equality `AC-27` holds; `spec/achat-web.spec`'s `IS-SEC-10` pair reads
`grep -c 'consumed and does not count' spec/acpgen_and_monitor.spec` → `1` and
`grep -c 'write under the authority' …` → `1`, and its `IS-SEC-11` pair reads
`grep -c '2027-02-06T00:00:00Z' spec/acpgen_and_monitor.spec` → `1` and
`grep -c '2027-03-06T00:00:00Z' …` → `1` (the first read `0` between `4465c30`
and `B1`); and the item/keyword parity reads **34** requirement items and **34**
uppercase keywords over the whole authority.

**Measured evidence the block rested on when the act-A documentation correction
was written**, kept as that correction stated it. Both figures are read on the
tree that correction was written in, HEAD `01ff0fb` plus that documentation diff,
with CPython **3.14.7**, win64, `Windows-11-10.0.26300-SP0`, in the repository
worktree (`.venv/Scripts/python.exe -B`): the guard set reads `Ran 189 tests`,
`OK`, and the full suite reads `Ran 1566 tests`, `OK (skipped=11)`. The second
reading is the review's own, at `f8572b6`, the same two figures under the same
environment. Two `AC-R09` plants reproduce the pins' redness rather than their
greenness (the review's `tester` session, in a throwaway clone): plant a, one
pin constant reverted, reads `FAILED (failures=2)` on
`test_the_authority_blob_is_the_pinned_blob` and
`test_the_pinned_commit_carries_the_pinned_authority_blob`; plant b, one
indicative verb in `R-A-35` promoted to `SHALL`, reads `FAILED (failures=2)`,
`35 != 34` and `## 21 … has 6 keywords for 5`. The two git-dependent tests
cannot run in a clone, so a clone understates the suite by two, and base and
landing are identical under the same environment, which is the delta `AC-R16`
asks for.

**The census of the twelve texts, and how each span landed** (`SG-A3`; `F1` of
the act-A review). The plan's §3.2.1 prints twelve texts - the eight mints
`R-A-34`…`R-A-41` and the four amendments `R-A-20`, `R-A-24`, `R-A-27`,
`R-A-32`. They were read against the authority blob `fd7cd8ad…` / 3728 as a
word-level diff (`difflib.SequenceMatcher` over whitespace-normalised text with
`*` and backticks stripped), and that diff returns **22 opcodes over the eight
mints alone** - `R-A-34` 8, `-35` 1, `-36` 4, `-37` 1, `-38` 4, `-39` 1, `-40`
2, `-41` 1 - beside the amendments' own. **The sixteen spans tabled below are
the table's sixteen rows, not the diff's opcodes**: each row groups the opcodes
of one subject, seven rows on the mint side and nine on the amendment side. At
fragment granularity - a printed fragment that occurs byte-for-byte in the
authority after whitespace normalisation - **three of the sixteen land
verbatim**: `R-A-20`'s body sentence, `R-A-24`'s replacement 2 (which carries
one appended sentence the plan does not print) and `R-A-24`'s seven fold-table
rows. The other thirteen are reproduced with a change, and none of them is
called verbatim anywhere in this record. The earlier version of this paragraph
read "the plan's §3.2.1 prints nine operable spans; five are transcribed
verbatim or with a stated ground, and these four": a count of a set it did not
enumerate, false as written and corrected here on measurement (`F1` of the
act-A review). The plan is not edited here: its change control is act B's, and
`AC-R19` owns it there.

| Span | What the authority reads, measured against the plan's printed text |
| --- | --- |
| All eight mints, the `*Check:*` tail | One trailing clause per check, naming the plan's own acceptance row: `R-A-34` cites `AC-R27`; `R-A-35` and `R-A-36` cite `AC-R29`; `R-A-37` cites `AC-R28` and `AC-R24`; `R-A-38` cites `AC-R24` and `AC-R13`; `R-A-39` cites `AC-R08`; `R-A-40` cites `AC-R06`; `R-A-41` cites `AC-R07`. **Eight occurrences of one mechanical span, in two grammatical forms**: six read "carries this check" (`R-A-34`, `-35`, `-36`, `-39`, `-40`, `-41`) and two read "carry this check" and name two rows each (`R-A-37`, `R-A-38`). It is the only divergence in `R-A-35`, `R-A-37`, `R-A-39` and `R-A-41`. The plan prints none of the eight, and no limb, operand or exit code moves |
| `R-A-34`, the closed set's operand | **Substantive.** The plan points at `docs/dependency-advisories.md` §1 and prints no enumeration; the authority enumerates the set by name through `agents/itso.md` §1 - NVD/CVE, the GitHub Advisory Database, OSV, CISA KEV, vendor advisories and EPSS - "enumerated per source" in `docs/dependency-advisories.md` §0, and reads `table` where the plan reads `section`. Measured beyond the tail: one replacement carrying the enumeration, one insertion (`per source`), one replacement of `§1` by `§0`, one of `section` by `table`, and the 2 dashes counted in the typography row. Ground, `A3`'s and this measurement's: §1 enumerates one source and §0 carries the six-source table, so the plan's pointer named a section that holds no closed set |
| `R-A-34`, the in-range table | **Substantive, and printed nowhere in the plan.** The clause gains "The same record carries the in-range table `R-A-36` reads: one row per identifier, giving the identifier, the component, the pinned version the tree installs and the severity, and a landing that writes a security record writes that table with it." It gives `R-A-36`'s operand the carrier that clause had none of |
| `R-A-36`, the in-range definition | **Substantive, and the operand moved.** The plan prints "An **in-range** component - one listed in `docs/dependency-advisories.md` §2 -"; the authority deletes that parenthetical and inserts "An **in-range** component is one the security record of the landing's blob names, in the in-range table the consultation record above orders, as present in the tree at a pinned version; an absent or unreadable table puts every identifier the review enumerates in range, so a missing table blocks a landing and never unblocks one." Ground: `docs/dependency-advisories.md` §2 is OSV, no in-range table exists, and `grep -c 'in-range' docs/dependency-advisories.md` reads `0` |
| `R-A-36`, the plant limb and the conjunction | **Substantive.** The check gains "a plant that deletes the in-range table leaves the set unabridged rather than empty", which the plan prints nowhere: the absent-table default fails closed and the plant measures it. The same check also drops the coordinating "and" before its own pre-existing plant - the plan's "... and a plant that removes one disposition reddens the row" reads "... a plant that removes one disposition reddens the row" - and that deletion is the one span no other row of this table carries. No limb, operand or exit code moves in it |
| `R-A-38`, the backup's operand | **Substantive, and the operand moved.** "a verified backup **this document** orders" became "a verified backup **an operator decision** orders". Landed at `97a0653` (`2026-12-07T17:56:30+01:00`), the single commit `git log -S"an operator decision orders" -- spec/acpgen_and_monitor.spec` returns, whose message names two dangling operands and four clause defects without naming this one. **Ground, recorded here for the first time:** the whole-store copy is ordered by `OD-9`, an operator decision - the plan's own §3.17.1 prints it as "the whole-store copy `OD-9` orders" - and the plan orders no backup itself, so `this document` named no order in the clause it was printed into |
| The typography of the dashes, `R-A-34`, `R-A-38`, `R-A-40`, `R-A-20`, `R-A-27` | The plan's em dashes are printed as hyphens: measured 9 - `R-A-34` 2, `R-A-38` 2, `R-A-40` 1, and 4 more inside the two amendments, which count those 4 again in their own rows below (`R-A-20`'s check 2, `R-A-27`'s body 2), so the 9 is a total over both sides of the table and no hyphen is counted once only. `R-A-36` carries **none**: its pair went with the parenthetical the `R-A-36` row above records as deleted. Two further hyphens in `R-A-34` sit inside inserted text and substitute nothing. `R-A-24`'s fold table keeps its row for the two dash characters, because that row is the character the table maps. No word, limb or operand moves |
| `R-A-20`'s `*Check:*` | The body sentence the plan prints lands verbatim. The refused-write limb is fused into the pre-existing check rather than printed as a second sentence, because the clause keeps exactly one `*Check:*` (`W-1`), and three measured changes go with the fusion: "and the same suite drives the printed-decisions path with" in place of the limb's leading "and", the dashes as hyphens, "which prints" for "prints". The sentence, the plant and the exit code `1` are unmoved |
| `R-A-24`, replacement 1 | Landed with one measured addition: the plan prints "any character the fold does not map"; the authority prints "any character above code point 126 that the fold does not map". The qualifier narrows the `?` default to code points above 126, which is the bound the authority's added lead sentence states |
| `R-A-24`, replacement 2 | **Verbatim, with one appended sentence.** Present byte-for-byte after whitespace normalisation, and followed by a sentence the plan prints nowhere: "the two lines recovered from this clause by joining its own line break with one space, because a transcription that reads that break as a newline is a defect." |
| `R-A-24`, addition 3 | Landed with two measured changes: the ledger opens "An ordinal", and a trailing limb the plan does not print is appended after the plan's last word - "and a label that opens with the marker's text, with or without its leading space, is stripped of that text as well, so an endorsed question's row carries one occurrence of the marker and an unendorsed one carries none." |
| `R-A-24`, addition 4, the fold table | The seven rows land verbatim as printed, under a lead sentence the plan prints nowhere: "The fold is enumerated, it maps only code points above 126, and it may lengthen a value". The table's last row reads "any character above 126 not in the table" as `?` in both texts |
| `R-A-24`'s `*Check:*` limb | Landed with the plan's semicolons printed as commas and its parenthetical replaced: "their widths sum with the separator to the sentence's length" became "measure `59` and `38` columns, so that `59 + 1 + 38` equals the sentence's own `98` and a re-split at any other word boundary reddens". No limb is added or removed |
| `R-A-27`'s body | "the partial-register refusal **above**", not "below": the refusal it names precedes the sentence where the insertion landed, so the plan's word pointed the wrong way. Its 2 em dashes are among the 9 the typography row counts |
| `R-A-27`'s `*Check:*` | The plan prints semicolons in its insertion ("… unchanged; a partial register still refuses …") and "none names"; the authority prints commas ("… unchanged, and a partial register still refuses …"), fuses the insertion into the pre-existing comma-separated check, and reads "none of them names", the comma after "open" dropped. There are no colons on either side. **This is not a neutral typographic change**: dropping that comma leaves the authority's sentence ungrammatical - "… recording every statement of one open none of them names a stored object's body …" - which is a defect of the clause, owed a repair by the `spec_specialist`, with no limb added or removed |
| `R-A-32`'s `*Check:*` | The plan's "over the `## 20` window" became "over this section's own window - from its heading to the next level-2 heading -", and "the window it reads is stated" became "the window it reads is stated here rather than implied". The vocabulary is named without writing the literal the section is asserted to lack, which is what `AC-R26` measures |

**What the act-A documentation correction closed, and what it did not.** It
closed four findings of
[the act-A review](../plans/orchestrator-gui-remediation-act-a-review.md) and
nothing else, each at a named line: `F1` of that review, the span census, at
`:1045` and in the table below it; `F4` of that review, the `R-A-27` `*Check:*`
cell, at `:1083`; `F5` of that review, the `L7` cell of this note, at `:110`;
and `F6` of that review, the three gate verdicts' missing carrier, at `:956`. It
closed no security finding: `SEC-A-01` and `SEC-A-07` stood, `SEC-A-18` and
`SEC-A-19` were recorded and unpaid, `F3`, `F7`, `SEC-A-20`, `SEC-A-21`,
`SEC-A-22` and `SEC-A-23` of that review were carried open below, and `AC-R34`'s
second and third limbs stayed red. The four findings that paragraph left
standing are the four the withdrawal write settles next.

**What the withdrawal write closes, and what it does not.** It closes four
findings of that review, and no fifth. `SEC-A-01`, its one blocking finding,
closes on the withdrawal rather than on a signature: the operator was asked and
gave no answer, no artefact ever carried an operator statement naming a new
instant, and a delegate signs no formal acceptance, so the fail-closed course was
taken - the re-issue is withdrawn and the instant a recorded decision set stands.
`SEC-A-07` closes with it, measured: `spec/achat-web.spec`'s `IS-SEC-11` check
requires one `2027-02-06T00:00:00Z` and one `2027-03-06T00:00:00Z` in the
authority, both greps read `1` again (the first read `0` from `4465c30` to
`B1`), and **no byte under `spec/achat-web.spec` was written** -
`git diff --name-status b7f19d8 18774c6` names one path, the authority, so that
file stays outside act A's path set. `SEC-A-18` closes as corrected on both
carriers: the authority's paragraph and `CHANGELOG.md`'s `Security` bullet name
`24ccdaf` as the first authority write after `a0354c3` and the one that widens
the security clause set by landing `### 11.5` and its seven clauses, and the
conclusion (expired) is unmoved. `SEC-A-19` closes for the self-contradiction
only: §6.1's `SE-2` cell again carries the instant the shipped blob `2df8299c…` /
3304 carries, so the release document no longer contradicts itself; the separate
`C9` re-pin of the thirteen cells that still name a stale shipped blob was
**not** done and stays open with the `documentalist`.

**What this write does not close, exhaustively.** Act B is held, not approved:
`D-22` requires act B to be sought on a revision re-based over the blob act A
pins, and that re-base is the operator's authorisation, not this write's. `F3`
stays open (`DECLARED_HEADINGS` is one-directional, and `### 11.5` is declared by
no locator); `F7` stays open (the plan's own H1 still reads revision v3);
`SEC-A-20`, `SEC-A-21`, `SEC-A-22` and `SEC-A-23` stay open; `RV4-AR-12`,
`RV4-AR-13` and `RV4-AR-14` stay open; `RV4-TS-05` and `RV4-PD-06` stay open (the
"reading" labels and `R-10`'s four literals); `RV4-ITSO-13` stays open, because
no external consultation was made this session and the ITSO verdict therefore
stays `WITHHELD`; and `PR-OD-06`, the `OD` follow-up report the `team_lead` owes,
stays owed. **No gate is green** after this write: the spec gate, the design gate
and the ITSO re-review are owed at `58cd2caf…` / 3733, each re-issued at that
blob, and nothing may be called delivered before each names it.

**Open findings, each with the role that closes it.** Most of them are handed to
act B, and none of them was act A's to close - except the four the withdrawal
write advances: `SEC-A-01`, `SEC-A-07`, `SEC-A-18` and `SEC-A-19` carry their
closing event in their own row below. The rest are recorded, not paid; no row is
deleted, and no row is called green that the measurements do not support.

| Finding | What it decides | Owner |
| --- | --- | --- |
| `SEC-A-01` | **BLOCKING, and the only blocking finding of the act-A review - closed by the withdrawal, not by a signature.** The `SE-2` re-issue rested on an operator decision no artefact recorded: the plan reserves the signature to the operator and prints no expiry of its own, no artefact quotes the operator beside the re-issued `Expiry (UTC)`, and `SE-2` therefore reads `EXPIRED - re-decision required`. The operator was asked to sign it, to name another instant inside `(A2, 2027-03-06)`, to defer it, or to withdraw the section and the re-issue, and gave no answer; the re-issue is withdrawn at `B1` and the cell keeps `2027-02-06T00:00:00Z`. The finding closes on that act, and on nothing else. No delegate lifted it, and no delegate may | closed at `B1` (`18774c6`). Re-opening stays the operator's own act (`OD-18`); `itso` records the quotation beside whatever instant a signature names; `spec_specialist` folds it into the carriers the signature names |
| `F3`, `F7`, `SEC-A-20`, `SEC-A-21`, `SEC-A-22`, `SEC-A-23` (all of the act-A review) | `F3`: `DECLARED_HEADINGS` is one-directional, and `### 11.5` (10 ids, three new security obligations) is declared by no locator. `F7`: the plan's own H1 still reads revision v3, so `AC-R19` is unsatisfied in the plan. `SEC-A-20`: `R-A-32`'s amended check lost its reddening plant and infers its operand from prose. `SEC-A-21`: §21 and `R-A-36` exempt the blob that writes them from binding its own landing. `SEC-A-22`: the audit-prefix bound has no producer, and the row it bounds outlives the run. `SEC-A-23`: the at-rest census covers only corpora a landing adds, and its carrier sits outside every pin | `tester` and `spec_specialist` at act B's re-base, `itso` writing and `spec_specialist` folding `SEC-A-20`..`SEC-A-23`, and `documentalist` for the plan's H1 |
| `SEC-A-05` | `R-A-36` carries no CISA KEV limb, so a KEV-listed Medium can be lifted on demonstrated non-exploitability where `agents/itso.md` §3 makes a KEV entry blocking whatever its CVSS | `itso` writes the limb, `spec_specialist` folds it, **the operator approves the write** |
| `SEC-A-15` | The fail-closed fallback reads "every identifier the review enumerates", so a review that enumerates nothing leaves the set empty | `itso` and `spec_specialist`, in the same write as `SEC-A-05` |
| `SEC-A-06`, `SEC-A-13`, `SEC-A-16`, `SEC-A-17` | The consultation record, the marker limb and the in-range table have no executable bearer yet, and one check reads two artefacts | `tester` at `C7`/`C8` |
| `SEC-A-07` | `spec/achat-web.spec`'s `IS-SEC-11` check requires `grep -c '2027-02-06T00:00:00Z'` in the authority, which read `0` after `A1` and stayed `0` through the re-issue: a pinned component spec carried a check the re-issue falsified. **Closed by this write, with the measured greps:** the check's pair reads `1` and `1` again (`2027-02-06T00:00:00Z`, `2027-03-06T00:00:00Z`), and no byte under `spec/achat-web.spec` was written - the write restores the requirement rather than editing the check, so a component spec under another owner's pin is left untouched | closed at `B1` (`18774c6`); `itso` verifies it in the verdict it re-issues at `58cd2caf…` / 3733 |
| `SEC-A-08`, `F-DOC-04`, `F-DOC-05`, `F-DOC-07` | The release document still names `2df8299c…` / 3304 as the blob it ships, and still says the accepted risks "remain unchanged in scope" | `documentalist` at `R-7` (`C9`) |
| `SEC-A-10`, `SEC-A-12` | No currency bound on a cited consultation, and the expiry window has no executing assertion. `SEC-A-11` is the `itso`'s identifier for the `L7` cell of this note reading the acceptance as discharged: it is the same defect `F5` of the act-A review names, this correction closes it at `:110`, and the identifier stays in this row so the register does not count one defect twice | `itso`, `tester` |
| `DG-04`, `DG-05` | Four carriers still state the one-line pair and the `?` policy, and the design guard cannot see them | `documentalist` at `C6`, `product_designer` at `C8` |
| `DG-06` | The interactive prompt has no pinned form: today it prints non-ASCII in the clear, 223 columns, no marker, and `R-A-24` binds the `questions` verb only. **This blocks the `C2` design gate** | `developer` at `C1`/`C2`, `product_designer` gates |
| `SG-A3`, `SG-A4`, `SG-A6`, `SG-C1`, `SG-C2`, `DG-08`, `DG-09`, `DG-10`, `DG-11` | The plan's printed spans, its typography, its two false promises of movement, the dropped cross-carrier reconciliation, the terminology debt, and two design advisories | the plan's re-base at act B's revision, `documentalist` and `spec_specialist` |
| An invented `PINNED_COMMIT` value | A digest no commit answers makes the module **skip** its two cross-commit assertions instead of reddening them; the constant was corrected against `git rev-parse` before `A4` and again before `A6` | `tester` at act B |
| `F-DOC-06`, `F-DOC-09`, `F-DOC-10` | The three live counts of `D-20`/`AC-R33` are still uncorrected (`docs/tasks/orchestrator-gui.md:185` `on four writes`, `:297` `The four operator decisions`, `docs/README.md:20` `two authority writes`) and act A's write is recorded in that note nowhere; the `CHANGELOG.md` Security bullet's `af15a06` and the release document's `Security status` row, which read as if `2027-02-06T00:00:00Z` were a ceiling, are settled by `B1` - the bullet names `24ccdaf`, and the release document states the withdrawal and why the cell is again the shipped one. **The row stays open on the three live counts and on the absent act-A record**, measured at this tree: `docs/tasks/orchestrator-gui.md` still reads `on four writes` at `:185` and `The four operator decisions` at `:297`, `docs/README.md:20` still reads `two authority writes`, that note names act A's write nowhere, and `grep -c 'Gate record' docs/tasks/orchestrator-gui.md` reads `0` - which is also the `C10` instance the row above records as owed | `documentalist` at `R-7` (`C9`); `itso` for the token row |
| `F-DOC-03` | Act A landed **six** commits where plan §4 prices **two**, and `D-18` still reads "with `A2`"; `git diff --name-only 4465c30~1..62481f3` names eight paths and none under `orchestration/`, `acpgen/` or `tests/test_orchestration_*`, so `D-22`'s check holds over the real range while the plan's commit census does not | `team_lead` and `spec_specialist`, at act B's re-base |
| `SEC-A-18` | The authority's `SE-2` cell and `CHANGELOG.md`'s `Security` bullet named `af15a06` and `R-A-12`..`R-A-14` as the firing event; measured, `24ccdaf` (`2026-12-07T12:56:37+01:00`) precedes `af15a06` (`13:03:12+01:00`) and is the first authority write after `a0354c3` that adds security clauses - it lands `### 11.5` and seven of them - while neither write edits `R-A-12`, `R-A-13` or `R-A-14` (`af15a06` only cites the three in a parenthetical). The conclusion (expired) survives; the stated fact did not. **Corrected on both carriers in this withdrawal write**: the authority's paragraph at `B1` names `24ccdaf` directly, and the `CHANGELOG.md` bullet in `B2` carries a superseding sentence appended beside the bullet it corrects rather than a rewrite of it. | corrected by `B1` (`18774c6`) in the authority and in `CHANGELOG.md`; `itso` verifies both carriers in the verdict it re-issues at `58cd2caf…` / 3733 |
| `SEC-A-19` | Act A made `docs/releases/v2.3.0.md` contradict itself: §6.1's `SE-2` cell (`:626`) carried the re-issued `Expiry (UTC)`, an instant the authority carried from `4465c30` (`facba013…` / 3704, and still at `97a0653` `17287ba7…` / 3715 and `b7f19d8` `fd7cd8ad…` / 3728), while **thirteen lines** still name `2df8299c…` / 3304 at `a0354c3` as the shipped blob: `:6`, `:13`, `:54`, `:378`, `:381`, `:420`, `:448`, `:467`, `:470`, `:482`, `:486`, `:749`, `:843` - the last two read at the tree this record lands in, where the withdrawal narrative the release document now carries moved them from `:704` and `:798`. The blob the release document names carries no such instant, and before the write those cells agreed. **Closed for the self-contradiction at `B1`**: the withdrawn re-issue puts §6.1's cell back on the instant the shipped blob carries, so the document no longer contradicts itself. The re-pin splits, and stays open: eight cells can carry the new pin at `R-7`/`C9` (`:6`, `:54`, `:373`, `:378`, `:420`, `:448`, `:467`, `:482`), and five cannot until the `itso` re-issues its verdict at the current blob (`:13`, `:470`, `:486`, `:749`, `:843`), with `:381` keeping the old blob because no consultation record names the new one. **That re-issued verdict is the precondition, this write invents none, and the thirteen cells were not re-pinned here** | `documentalist` at `R-7` (`C9`) for the eight cells, still owed; the `itso`'s re-issued verdict at `58cd2caf…` / 3733 first, for the five |
| `F1` (act-A review) | The divergent-span census of §12.3 was false as written - "the plan's §3.2.1 prints nine operable spans; five are transcribed verbatim or with a stated ground, and these four" - and the act-A documentation correction replaced it with the measured one: twelve texts, sixteen tabled spans, three of them verbatim at fragment granularity. The remaining obligation is the plan's own, at act B's revision: §3.2.1's transcription rule `W-2` says each mint "lands verbatim", which the measurement contradicts for thirteen of the sixteen spans, and `AC-R32` still prices the twelve texts without a census | this correction, `spec_specialist`; the plan's re-base at act B, `team_lead` |

`F-DOC-08` is discharged: `SE-1` keeps §12.2, so
`docs/tasks/achat-web-cli-i0b.md:321`'s reproduction and its `n == a` limb both
still hold.

**What this record does not claim.** It does not claim a green gate: the spec
gate admits a text and lifts nothing the `itso` withheld, the design gate admits
a form and withholds every byte a person sees, and the security verdict is
`WITHHELD`, so no landing of this blob may occur until the consultation set is
completed or the operator accepts the gap in writing - and all three verdicts
were taken at `fd7cd8ad…` / 3728, so none of them carries over to
`58cd2caf…` / 3733, where each of the three is owed afresh. It does not claim the
in-range table exists - it does not, and `R-A-36` was corrected precisely so that
its absence blocks a landing instead of unblocking one. It does not claim act B,
whose ten increments are unapproved. And it does not claim that `SE-2` is
*accepted*: the re-issue is withdrawn, the record stands on the instant a
recorded decision set at `a0354c3`, and it reads `EXPIRED - re-decision
required`; re-opening it is the operator's own act, and a delegate signs no
formal acceptance.

## 13. The decision register and the governance landings

**Twelve decisions shape this pass, and each is recorded with its source rather
than its preference.** The full register is the plan's section 5; this table is
the subset that a reader of this note needs, with the artefact each one controls.

| Id | Decision | Carried by |
| --- | --- | --- |
| `D-1` | `N-5` is registered, never widened | section 7; release section 3.2 |
| `D-2` | `IT-3` takes one value, `re-accepted for v2.3.0`, trigger named | section 11.1 |
| `D-3` | `N-8`/`N-10` are refuted and recorded, not fixed | section 11.1 |
| `D-9` | the phase renders in `views.runs_text` and `status` line 1 only; no GUI column, no MCP field, no `show` line | section 4.1 |
| `D-10` | the machine-readable reservation is out of this landing; the precondition stays normative and the gap is registered | sections 2, 11.2 |
| `D-16` | the renderer maps the stored value and never echoes it, on every surface | section 4.3 |
| `D-17` | the `v1.17` row's status text names a reader, never a landing id | section 3 |
| `D-25` | `Q1`: the shipped `dev` default is declared as-is, with the provenance column and one time-bound acceptance | sections 3, 12.1 |
| `D-26` | `Q2`: the operand exists and the phase is bound into the one-time token | section 5 |
| `D-30` | the token binds the phase in `tokens.step`; the MCP `phase` is required and must equal it | section 5 |
| `D-32` | the provenance marker prints on `status` line 1 only, and the price is stated | section 4.3 |
| `D-35` | `OD-SE2` resolved: the ceiling is `2027-03-06T00:00:00Z`, approved at plan revision v12 and not re-derived | section 12 |
| `D-36` | a phase mismatch spends the token, raised after the commit | section 5 |
| `D-37` | `SE-1` is carried as a verbatim quote plus a registration row | section 12.2 |
| `D-39` | the bypass precondition's carrier is section 2's fifth column plus the run's request text; "and is covered by `SE-2`" is deleted everywhere | section 2 |
| `D-40` | `C2e` performs the design review as executable evidence between `C2b` and `C3` | section 6 |
| `D-45` | no line-ending conversion in any edited file | this pass: the two CRLF files keep CRLF, the LF files keep LF |

**The governance landings, with their decisions and their checks** (`AC-32`):

| Landing | Commit | Path | Decision | Check |
| --- | --- | --- | --- | --- |
| `C1b` | `6aa8b8c` | `agents/product_designer.md` | `D-34`: the operator's governance authorisation; principle 9 and section 5's review evidence | `git show --name-only --format='' 6aa8b8c \| sed '/^$/d' \| wc -l` -> `1`; `grep -c 'all screen sizes' agents/product_designer.md` -> `1` |
| `C7` | `17f18a4` | `agents/team_lead.md` | `D-31`: rule 8's reservation sentence gains the precondition and `SE-2`'s limits; its "default `dev`" clause stands as written | the same command -> `1`; `grep -c 'reservation' agents/team_lead.md` -> `2` |

Neither commit carries a file under `orchestration/`, `acpgen/` or `spec/`, which
is what keeps a governance act out of a code landing. `C7`'s reservation sentence
is also the reason `SE-2` can authorise no bypass act: the rule now states that a
bypass is not taken without a recorded reservation, and the accepted risk is not
one.

**What this pass does not decide.** It renumbers no identifier, opens no decision,
and closes none of `B-3`, `C9`, `C12`, `IT-10` or `IT-11`. The identifier caution
of section 6 and the `DB-19`/`DB-20` numbering are the two items this pass records
for the Project Lead to settle before `C6`.
