# AcpGenerator v2.3.0 release cut — the one `spec/` write, the mask fix and the verdict at the shipped blob

| Key | Value |
| --- | --- |
| Task | `L4`, and the record half of `L5`, of [the plan](../plans/acpgen-v2.3.0-release-cut-plan.md) revision v2, sections 3, 4 (`AC-15`…`AC-23`) and 10; the plan orders eight landings `V0`, `L1`, `L1b`, `L2`, `L3`, `L4`, `L5`, `L6` |
| Owner | `documentalist`, one writer for this note. The verdict in section 7 is the `itso`'s text, transcribed from the review that issued it; no fact, stamp, identifier, condition or owner in it is restated, softened or dropped |
| Branch | `task/acpgen-v2.3.0`, base `922451b`, head at this landing `4c5eaf9` (`git rev-parse --short HEAD`); the note spans three landings of one cut (`L4` `2698d68`, `L5` `4c5eaf9`, `L6` this landing). No branch named `task/acpgen-v2.3.0-cut` exists and no worktree `build/wt/v2.3.0-cut` was created — section 1.3 records that deviation and its reason |
| Scope | Documentation only. Three files: this note (new), [the aggregate note](acpgen-v2.3.0.md) section 8, and [the release document](../releases/v2.3.0.md) — two table rows moved together, one falsified clause deleted, and one additive supersession note at the head of its section 6 (section 1.3(c)). No file under `spec/`, `orchestration/`, `acpgen/`, `tests/` or `docs/design/` is edited; `pyproject.toml`, `CHANGELOG.md`, `AGENTS.md`, `agents/` and the closure note belong to other landings or to other runs. **The retry that carries sections 7.5 and 7.6 widens the scope to the ten paths those sections list**, and it moves no `.spec` byte |
| Measurement frame | win64 CPython **3.14.7** (`MSC v.1944 64 bit`, `Windows-11-10.0.26300-SP0`), sqlite **3.50.4**, repository `.venv`, `git`, `sha256sum`, `wc -l`, `grep` and `sed` on the same worktree. Every figure below is quoted with the command that produced it and the commit it was measured at |
| Authority pin | `sha256` `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, **3304** lines, introduced by `a0354c3e7b2042efe30a789ce2f35d8c405ae6fa` and re-pinned at `e72aa40` (the constants `PINNED_COMMIT` = `a0354c3…`, `AUTHORITY_SHA256` = `2df8299c…` and `AUTHORITY_LINE_COUNT` = `3304` of `tests/test_spec_blob_pin.py`; `Ran 26 tests`, `OK` at the review commit `5956875`, and **28** at `175c75b` once `b82def9` pinned the third document). **The pairs, so no reader has to infer them:** before it `ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00` / **3298** lines at `7ff8e79` — the cut's own `spec/` write, **void** (section 7) — before that `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines at `1aaa4e2`, and before that `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237** lines at `6639bbf`, the blob whose verdict is **void** (section 7) |
| Component pin | `spec/monitoring.spec` `sha256` `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, **127** lines, unchanged by the cut |
| Request | the release authority [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec), `Version` `v2.3.0`, `Environment` **DEV**; the plan's sections 3, 4 and 10 |
| Records | [the release document](../releases/v2.3.0.md), [the closure note](acpgen-v2.3.0-closure.md) and [the aggregate note](acpgen-v2.3.0.md), with the plan [acpgen-v2.3.0-release-cut-plan.md](../plans/acpgen-v2.3.0-release-cut-plan.md) above them |

Every numeral in this note names the **model** that produced it — the host, the
interpreter and the commit — or it is labelled with the landing that measured it.
A derivation is a measurement at a stated commit: re-run its command at the head
you are reading. No figure here is typed from memory, and no total is stated
against `HEAD` when the landing that carries it cannot state itself (`D-27`).

## 1. Task and scope

### 1.1 What this landing is

The cut made the tree shippable as `v2.3.0` under its own authority: one `spec/`
write that pins the mask norm the code satisfies, a mask fix on every surface
that prints a stored line, a build-requirement floor as a parsed predicate, the
re-pin, and the two verdicts re-issued at the blob that ships. **`L4` delivered the second verdict and the records that carry it, `L5`
delivered the design discharge and the debt carriers, and `L6` — this landing —
closes the records**: the `itso`
re-read the clause set at `ce646b64` / 3298 and returned **GRANTED WITH
CONDITIONS** with five blocking conditions `C-2`…`C-6` (section 7), and this note
plus two rows of the release document and one supersession block in the aggregate
note say so in the carriers a reader opens.

**What `L4` wrote, and nothing else** — the later landings' paths are in
section 2.7, section 2.8 and section 2.9:

| Path | Change | Gate |
| --- | --- | --- |
| `docs/tasks/acpgen-v2.3.0-release-cut.md` | **created** — this note, seven sections, one writer | `AC-17` (the shipped blob is named here), `AC-19` (`DB-24`) |
| `docs/tasks/acpgen-v2.3.0.md` | **one insertion** under the heading `## 8.` and above the existing framing paragraph: the supersession block that marks that section void. Nothing is deleted, so the record of what was decided at `ef668c20` stays legible | `AC-17` |
| `docs/releases/v2.3.0.md` | **two rows moved together and one clause deleted**: the `Security status` row becomes the verdict at the shipped blob, the `Authority` row names `ce646b64` / 3298 at `7ff8e79` and the two pairs it supersedes, and the falsified "did not move it" clause does not survive anywhere. **Plus one additive note** at the head of its section 6, marking the verdict recorded there void — section 1.3(c). Its ten `## ` headings stay ten, its `SE-1`/`SE-2` tables are untouched, and no other row moves | `AC-17`, `AC-18` |

### 1.2 What it does not write

`spec/` was closed by `L2` and is not reopened — a second `spec/` write would void
the verdict this landing records. `orchestration/`, `acpgen/`, `tests/` and
`pyproject.toml` are `L1`'s, `L1b`'s and `L3`'s. `CHANGELOG.md`, the withdrawal
record of `spec/orchestrator_gui.spec`, `docs/README.md`, `docs/design/` and the
closure note's per-landing table are `L5`/`L6` (section 2.7, section 2.8). And
`AGENTS.md`, `agents/*.md` and the untracked `spec/*.md` / `spec/*.fr.md` mirrors
belong to other runs: this landing reads them and stages none of them.

### 1.3 Two deviations from the plan, recorded

**(a) The cut ran in the shared worktree, so `D-14`'s isolation was not
obtained.** The plan requires the implementation in its own worktree —
`git worktree add build/wt/v2.3.0-cut -b task/acpgen-v2.3.0-cut` — and calls that
a **precondition, not a preference** (`D-14`, `DV-08`, `TL-01`, `ARCH-07`,
`DOC-01`, `DBA-D-08`), because three live runs share this tree. The cut ran
instead in `/mnt/c/DEV/AcpGenerator` on `task/acpgen-v2.3.0`, because the
orchestration console owns that branch and directed the commits there; creating a
second branch for the same landing would have split the branch record the console
integrates. **Consequence, stated as a consequence:** the worktree was not
private. Two other runs landed commits here during the cut — `565182d` and
`c3723b3` (the `achat` plan review and its revision v7), `4ff87ce` (the `achat-web`
`I0a` intake artefact) and `b2168dd` (`AGENTS.md`, `agents/spec_specialist.md`,
`CHANGELOG.md` and the six `spec/*.md` / `spec/*.fr.md` mirrors) — so the dirty
set and the head both moved under the measurement. Every figure was therefore
**re-taken at its own landing and never inherited** (`D-27`), and the blob
identity was measured on committed text (`git show <rev>:spec/acpgen_and_monitor.spec`)
rather than on the working tree, because a blob verdict binds a blob and a commit
and never a worktree state. The pin was verified again at this landing and still
reads `ce646b64` / 3298 (`git show HEAD:spec/acpgen_and_monitor.spec | sha256sum`).

**(b) The shape-8 prose example does not print the form the plan predicted.** The
plan predicted the masked form `task-sk***REDACTED***` for the prose word
`task-sketchbook` (`§7`, `D-07`). Measured: `redact_text('task-sketchbook')` →
`'ta***REDACTED***'`. The reason is mechanical and worth stating, because the
difference is not a defect: the only `sk-` that word carries sits inside `task-`
(index 2), not after it, and shape 8's eight-character quantifier then consumes
`etchbook`, so the masked form keeps `ta`. The rule was implemented exactly as
specified — the left `\b` anchor removed, the eight-character quantifier kept —
and **the measured value is what the test pins**
(`tests/test_orchestration_transcripts.py:896`,
`self.assertEqual(transcripts.redact_text("task-sketchbook"), "ta" + transcripts.REDACTED)`),
with the plan's illustrative string named in the comment above it as the form the
word does not produce. The side effect stays fail-closed (masking more, never
less) and is the finding `F5` section 7 records.

**(c) One additive note beyond the three edits the assignment names, and why.**
The release document's section 6 still opens with "The security verdict is
**granted**" and rests it on a measurement that reads "no `spec/` write followed
the declaration and the blob the verdict read is the blob the tree carries" — the
same falsified claim as the deleted clause, in a paragraph `C-3`'s reopen
condition covers verbatim: *any record asserting a granted verdict at
`ef668c20`/3237*. Correcting the two header rows and leaving that paragraph
unqualified would have produced a document whose first table says the verdict is
void and whose section 6 says it is granted, which my own gate treats as a
blocking finding ("conflicting, ambiguous, or inaccurate information"). The
smallest repair is additive and keeps the history: a supersession note at the
head of section 6 that names the shipped blob, the superseded pin, and the tense
in which the paragraphs below are to be read. **Nothing in that section is
deleted, no `## ` heading is added or removed (ten before, ten after), and no
`SE-` cell is touched.** The plan's own `AC-18` bar expects the shipped pin to be
named at least three times in that document; with the two rows plus this note it
is named three times (`grep -n '5364a72a'` → lines 6, 13 and 465), which is the
measurement and not an intention.

## 2. What changed, landing by landing

`git log --oneline 922451b..HEAD` names the landings below; the four commits
between them that the cut did not write are named in section 1.3(a).

| Landing | Commit | What it landed | Suite at that landing |
| --- | --- | --- | --- |
| `V0` | *(none — measured at `922451b`)* | the base: tree clean, the pin green at `1aaa4e2` / `5364a72a` / 3251, the six commits of the plan's section 1.2 recorded, nothing re-scheduled | `Ran 1419`, `OK (skipped=11)` |
| `L1` | `9b8166e` | the mask: `raw_line` masks before it clips, shape 8 loses its left anchor, `clip()` and `fit()` never split the token, `views`' and `external`'s `--raw` arms mask their stored line | `1426` |
| `L1b` | `1649698` | the build floor: `pyproject.toml` at `setuptools>=84.1.0`, asserted as a **parsed** predicate against one constant | `1428` |
| `L2` | `7ff8e79` | the single `spec/` write: the mask norm beside `R-A-03`, `### 11.3` with `R-A-15` and its six-field register, `S1-24`, two declared range moves, `SE-2` re-issued — with the two `SE-` cells of the release document and of the closure note restated in the same commit | `1430`, **exactly one failure**, `test_the_authority_blob_is_the_pinned_blob` |
| `L3` | `e24f168` | the re-pin naming `L2`: `PINNED_COMMIT` = `7ff8e79…`, `AUTHORITY_SHA256` = `ce646b64…`, `AUTHORITY_LINE_COUNT` = `3298`, previous-pin comment | `1430`, `OK (skipped=11)` |
| `L4` | `2698d68` | the ITSO verdict at the shipped blob, and its record carriers: this note, the aggregate note's section 8 block, and the release document's two rows | `1430`, `OK (skipped=11)` |
| `L5` | `4c5eaf9` | the corrections of fact and the design discharge, measured in section 2.7: the as-built amendment row, `FR-17`/`FR-18` and the tally, the discharged design verdict, `docs/README.md`'s withdrawn row, `AGENTS.md`'s profile count, `DB-16` in both carriers, and the six-field at-rest acceptance in this note and in the closure note | `1431`, `OK (skipped=11)` in the main worktree; `Ran 1431`, `OK (skipped=15)` in a clean detached worktree at `4c5eaf9`, the four extra skips being the git-history cases a linked worktree cannot run |
| `L6` | **this landing** | the release documentation: the `CHANGELOG.md` bullet (the console's step of this landing, not this writer's), the withdrawal record (section 2.9), the OD follow-up report (section 5.2), the twenty-seven-row acceptance table (section 4.6) and this note's final revision | `1431` |

### 2.1 `V0` — the base, measured and not scheduled

**Outcome.** The base was recorded, not re-planned: `Ran 1419 tests`, `OK
(skipped=11)` at `922451b`, tree clean. **Preview.** none, and none is owed: `V0`
is a measurement row. **Test steps.** `./.venv/Scripts/python.exe -B -m unittest
discover -s tests`. **Expected.** `Ran 1419`, `OK (skipped=11)`. **Limits.** the
figure is a `tests/`-tree count and not a Part A section 12 count (`R-A-08`,
`NT-PARTA-SUITE` stays open).

### 2.2 `L1` — the masked form is one token

**Outcome.** Four leaks and two truncators closed on four surfaces: `raw_line`
masks before it clips (`transcripts.py`), `_PREFIXED` loses its left `\b`,
`clip()` and `fit()` take the token's own fourteen characters back from the head
instead of splitting it, and the `--raw` arms of `views.py` and `external.py` pass
their stored line through `redact_text`. Five files, `+201/-15`; seven new cases
in the class `MaskTokenCutTest`; the new fixture `mask_token_lines()` sits beside
`sentinel_records()` and the shared `records()` fixture was not edited, so
`SixProducerEqualityTest` keeps measuring what it measured. **Preview.** none
survived as a standalone artefact, and none is needed: the plan itself says the
auditable artefact is the test, not the preview. The commands below are the
preview. **Test steps.** `./.venv/Scripts/python.exe -B -m unittest
tests.test_orchestration_transcripts`. **Expected.** `Ran 64`, `OK` (from 57 at
the base). **Limits.** the mask is presentation-only and changes no stored byte
(`AC-26`, `DBA-D-07`); the at-rest residue of `BLK-RAW-UNMASKED` is untouched and
is condition `C-5`.

### 2.3 `L1b` — the build floor is parsed, not typed

**Outcome.** `pyproject.toml` moves to `requires = ["setuptools>=84.1.0"]`, at or
above the highest fixed version the advisory record names
(`GHSA-xmj3-9gf7-h52w`, `84.1.0`), and the one asserting case parses the floor
against `SETUPTOOLS_FLOOR = (84, 1, 0)` instead of comparing a literal. Two
files, `+92/-2`. **Preview.** the assertion itself. **Test steps.**
`cd tests && ../.venv/Scripts/python.exe -B -m unittest test_acpgen_packaging`.
**Expected.** `Ran 42`, `OK` (from 40 at the base). **Limits.** neither lock
carries setuptools and that state is declared (`DV-14`); the venv already holds
`84.2.1` and the requirement is metadata only, so no reinstall is forced and no
advisory is called closed.

### 2.4 `L2` — the single `spec/` write

**Outcome.** One write, four things: the mask norm pinned as a member clause of
`R-A-03` (the masked form prints whole; `clip()` and `fit()` never split it; the
200-character cap stays exact; every surface that prints a stored line passes it
through `redact_text` first, the `--raw` paths included); `### 11.3
Post-implementation recommendation register (normative)` carrying `R-A-15` and its
six-field table; `S1-24` with the two declared range moves; and `SE-2` re-issued
at the same ceiling `2027-03-06T00:00:00Z` with the sentence that names this
landing as the event its own write consumes, so the re-issue is not born expired.
`spec/acpgen_and_monitor.spec` accounts for 61 of that commit's `+142/-11`; the
two `SE-` cells of the release document and of the closure note restated
cell-identically in the same commit; `tests/test_spec_truthup.py` carries the rest. Budget produced, measured in section 4:
items 15, checks 15, `S1` markers 24, `## ` 44, `### 11.` 3, increment rows 11.
**Preview.** the declared red state, and it is declared in advance rather than
discovered: `test_spec_blob_pin` is red until `L3`. **Test steps.** the discovery
line. **Expected.** `Ran 1430` with **exactly one** failure,
`test_the_authority_blob_is_the_pinned_blob`, i.e. `FAILED (failures=1,
skipped=11)`. **Limits.** `L2` and `L3` cannot be one commit, because a commit
cannot name itself (`DV-04`, `ARCH-05`); the frozen clauses `R-A-12`, `R-A-13`
and `SE-1` are untouched, measured 0/0 on both sweeps.

### 2.5 `L3` — the re-pin

**Outcome.** `tests/test_spec_blob_pin.py` names `7ff8e79` /
`ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00` / `3298`, and
its comment carries the previous pin and the reason for the move. One file,
`+11/-8`. **Preview.** the module. **Test steps.**
`./.venv/Scripts/python.exe -B -m unittest tests.test_spec_blob_pin`.
**Expected.** `Ran 26`, `OK`. **Limits.** the re-pin names a commit that already
carries the blob, never its own commit.

### 2.6 `L4` — the verdict, and its record carriers

**Outcome.** The `itso` re-read the nine declared security clauses at
`ce646b64` / 3298 and issued **GRANTED WITH CONDITIONS**, discharging the reject
it had issued against plan revision v1 at seven of its ten findings and carrying
the other three as conditions `C-2`, `C-3`, `C-5`; `C-1` (the re-pin) closed
during the review at `e24f168`; `C-4` and `C-6` are new — a time-bound evidence
acceptance owned by `itso`, and a tracked `pip` advisory with no fix version. The verdict's own text is section 7. The carriers are this note's
section 7, the aggregate note's section 8 supersession block, and the release
document's `Security status` and `Authority` rows — the last two required to move
**together** by `C-3`, because correcting one leaves the table asserting two
blobs in adjacent rows. **Preview.** the greps of section 3.4, which redden on the
record that landing replaced. **Test steps.** `./.venv/Scripts/python.exe -B -m
unittest tests.test_release_docs` and the four `grep -c` rows of section 4.
**Expected.** `Ran 19`, `OK`; `5364a72a` at least 3 times in the release
document, `did not move it` 0 times, `## ` still 10. **Limits.** a verdict binds a
blob: a later write under `spec/` voids it, and it approves no capability, no
Part B increment and no block code (section 6).

### 2.7 `L5` — the corrections of fact and the design discharge

**Landed at `4c5eaf9`, measured.** What it wrote, file by file: one amendment row
in `docs/design/as-built/transcript-renderer.md` §3 (the row *after* the
invariant it qualifies — no row replaced, no fence, still one `Derived from:`
line); `FR-17` and `FR-18` in `docs/design/review.md` with their codes
`ASB-ACCEPT-RENDERER-MASK-01` and `ASB-DEFER-MASK-CAP-18`, and a tally that now
reads "Eighteen friction points" with three accepted and seven deferred;
`docs/tasks/transcript-renderer.md`'s status row and closing paragraph, the
designer **approved** and `tester`/`itso` still pending, plus the section 11
`--raw` comment; the deleted `docs/README.md` row for the withdrawn component;
`AGENTS.md`'s profile count; the `DB-16` row in the release document and in the
closure note's §11.3; the six-field at-rest acceptance in this note (§7.4) and in
the closure note's per-landing table; and one case in
`tests/test_release_docs.py`.

Measured after that landing, and the reason each figure is quoted rather than
described: `grep -c 'DB-16' docs/releases/v2.3.0.md
docs/tasks/acpgen-v2.3.0-closure.md` → `1`, `2` (one register row per carrier,
each with owner `dba_dwh_specialist` and a reopen condition, plus the landing row
that names what it carried); `grep -c 'raw_line'
docs/design/as-built/transcript-renderer.md` → `1`; `grep -c
'ASB-ACCEPT-RENDERER-MASK-01' docs/design/review.md` → `1` and `grep -c
'ASB-DEFER-MASK-CAP-18'` → `1`; the backticked pending form in
`docs/tasks/transcript-renderer.md` → `0` where the base read `1`; `grep -c
'orchestrator_gui.spec' docs/README.md` → `0`; `grep -c 'eleven' AGENTS.md` → `1`
and `grep -c 'operator_delegate' AGENTS.md` → `4`; `Ran 54`, `OK` on the two
design modules; `Ran 20`, `OK` on `tests.test_release_docs`; `Ran 1431`,
`OK (skipped=11)` on the discovery line.

Two things `L5` recorded honestly rather than smoothing over, both still true.
The plan's `AC-22` pattern `'product_designer \*\*pending\*\*'` measures `0` at the
base **as well**, because that cell writes the id in backticks; the pattern that
reddens on the defect is the backticked one, `1` before and `0` after. And the
plan's `AC-09` invocation `-m unittest tests.test_acpgen_packaging` cannot import
the sibling `support` package from the repository root at the base either, so the
build floor is measured by `discover -s tests -p test_acpgen_packaging.py` →
`Ran 42`, `OK`. Both are rows of section 4.6.

### 2.8 `L6` — the release documentation (this landing)

**This is the landing.** `L6` closes the cut's records: this note's final
revision (the landing table above, the twenty-seven-row acceptance table of
section 4.6, the OD follow-up report of section 5.2 and the withdrawal record of
section 2.9), and the `CHANGELOG.md` bullet inserted at a text anchor inside its
own bullet and adding no heading (`D-25`) — that bullet is the console's step of
this landing, not this writer's, and this note does not stage it. Its gate is
`AC-24`…`AC-27`, measured in section 4.6.

Measured at `4c5eaf9` and restated here because a reader will look for them:
`grep -c '^## ' docs/tasks/acpgen-v2.3.0-release-cut.md` → `7`, the note's own
seven sections in the order `D-15` fixes; `grep -c 'DB-24'` → `2` in this note
(`AC-19`'s half); `Ran 1431`, `OK (skipped=15)` in a clean detached worktree at
`4c5eaf9`. One obligation of this landing belongs to the console rather than to this note:
the physical removal of `spec/orchestrator_gui.spec` from `spec/` (§2.9). At the moment this
revision was written that removal had happened in the working tree and was
**staged** — `git status --porcelain -- spec/` → `D  spec/orchestrator_gui.spec`
— and the commit that carries it is the console's step, not this writer's.

### 2.9 The withdrawal of the foreign component spec (this landing, `C-2`, `Q1`/`Q4`)

`spec/orchestrator_gui.spec` **was withdrawn from `spec/` at this landing.** Three
of its clauses could not stand beside the authority: as written, component v1.2
required a **container-served web surface and a network listener**, which Part A
section 2 forbids; it required a **literal loopback bind and a token in a body**,
against Part B section 20.2 `V7`, `V9` and `V10`; and its **read-only state mount**
(`R-OG-4.3`) contradicted the presence-inference migration of
`orchestration/state.py`. A text that contradicts the authority on three counts is
not a component specification, and keeping it in `spec/` would have left the
directory asserting two incompatible control planes.

It is therefore **not in force**. Nothing in this build is specified by it, and
**no surface it described exists in this build**: the console serves its own
loopback pages under Part A §20 and the tail of a run is the renderer of §16.8,
not the container-served web UI that spec sketched. It re-enters only through
**its own normative gate**, as a **Part A section 2 amendment**, reviewed by the
`spec_specialist` and re-issued at the blob that amendment creates — the same
procedure any component text owes the authority.

**One residual this cut does not discharge, and must not be read as
discharging.** The withdrawn text's derived mirrors — `spec/orchestrator_gui.md`
and `spec/orchestrator_gui.fr.md` — are **tracked files of the concurrent
orchestrator-gui run**, they describe the surface as existing, and they were
**not withdrawn by this cut**. Owner: that run. Reopen condition: its own
withdrawal, or its approval through the gate above. Until one of the two happens
the repository carries a withdrawn specification's prose in two mirror files, and
this note says so rather than counting the withdrawal as complete.

**Measured at the moment this paragraph was written, because a ruling and a
working tree are two different facts.** `ls spec/orchestrator_gui.spec` →
`No such file or directory`: the file is gone from the tree, and
`git status --porcelain -- spec/` → `D  spec/orchestrator_gui.spec`, its deletion
**staged** and uncommitted, the commit being the console's step of this landing
rather than a write of this note's writer. `grep -c 'orchestrator_gui.spec'
docs/README.md` → `0` after `L5` deleted the index row, and `grep -c
'orchestrator_gui.spec' docs/releases/v2.3.0.md` → `1`, a condition to withdraw the
file rather than a citation of it as in force.

## 3. How to try it

Every command runs from the repository root with `.venv/Scripts/python.exe -B`.
The figures printed after each one are the values measured at this landing, not
targets.

### 3.1 The mask, in five lines

```text
./.venv/Scripts/python.exe -B -c "from orchestration import transcripts as t; print(t.raw_line('x sk-'+'A'*20))"
  -> RAW x ***REDACTED***

./.venv/Scripts/python.exe -B -c "from orchestration import transcripts as t; print(t.redact_text('padsk-'+'A'*20))"
  -> pad***REDACTED***

./.venv/Scripts/python.exe -B -c "from orchestration import transcripts as t; s=t.clip(t.redact_text('x'*187+' sk-'+'B'*40)); print(len(s), s[-16:])"
  -> 200 ***REDACTED***

./.venv/Scripts/python.exe -B -c "from orchestration import transcripts as t; a=t.fit('14:10:43 <- RAW '+'z'*48+t.REDACTED+' tail', 80); print(len(a), a[-16:])"
  -> 80 ***REDACTED***

./.venv/Scripts/python.exe -B -c "from orchestration import transcripts as t; print(t.redact_text('task-sketchbook'))"
  -> ta***REDACTED***
```

The last line is deviation (b) of section 1.3: fail-closed, pinned by a case, and
not the string the plan illustrated.

### 3.2 The pin names the blob that ships

```text
git show $(grep -oP 'PINNED_COMMIT = "\K[0-9a-f]+' tests/test_spec_blob_pin.py):spec/acpgen_and_monitor.spec | sha256sum
  -> ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00  -
```

### 3.3 The suite, and the modules this cut moved

```text
./.venv/Scripts/python.exe -B -m unittest discover -s tests          -> Ran 1430 tests, OK (skipped=11)
./.venv/Scripts/python.exe -B -m unittest tests.test_spec_blob_pin   -> Ran 26 tests, OK
./.venv/Scripts/python.exe -B -m unittest tests.test_release_docs    -> Ran 19 tests, OK
./.venv/Scripts/python.exe -B -m unittest tests.test_spec_truthup    -> Ran 45 tests, OK
./.venv/Scripts/python.exe -B -m unittest tests.test_orchestration_transcripts -> Ran 64 tests, OK
cd tests && ../.venv/Scripts/python.exe -B -m unittest test_acpgen_packaging  -> Ran 42 tests, OK
./.venv/Scripts/python.exe -B -m unittest tests.test_design_asbuilt tests.test_design_checklist -> Ran 54 tests, OK
```

`test_acpgen_packaging` is run from `tests/` because it imports the sibling
package `support`; run from the root as `tests.test_acpgen_packaging` it fails to
import, which is a path artefact of the invocation and not a red test. The
discovery line is the authority for every count above: the per-module rows exist
to name a module, never to replace the suite.

### 3.4 The records agree with the blob

```text
grep -c 'The security verdict is granted, at the blob this version ships' docs/releases/v2.3.0.md   -> 0
grep -c '5364a72a' docs/releases/v2.3.0.md                                                          -> 3
grep -c 'did not move it' docs/releases/v2.3.0.md                                                   -> 0
grep -c '^## ' docs/releases/v2.3.0.md                                                             -> 10
grep -c '5364a72a' docs/tasks/acpgen-v2.3.0-release-cut.md docs/tasks/acpgen-v2.3.0.md             -> at least 1 in each
grep -c 'ce646b64' docs/tasks/acpgen-v2.3.0-release-cut.md docs/tasks/acpgen-v2.3.0.md             -> at least 1 in each
grep -c '^## [0-9]' docs/tasks/acpgen-v2.3.0-closure.md                                             -> 13
```

## 4. Verification evidence

Measured at this landing; a row that names a commit was measured on that
commit's text (`git show <rev>:<path>`) rather than on the working tree, which a
concurrent run is writing (section 6). The `R` column is what reddens when the
row stops being true.

### 4.1 The suite chain, landing by landing

| Landing | Commit | Discovery line | `R` |
| --- | --- | --- | --- |
| base | `922451b` | `Ran 1419`, `OK (skipped=11)` | any red module nobody named |
| `L1` | `9b8166e` | `Ran 1426` | a surface restored to plain `clip()` |
| `L1b` | `1649698` | `Ran 1428` | a floor left as a literal, or below `84.1.0` |
| `L2` | `7ff8e79` | `Ran 1430`, `FAILED (failures=1, skipped=11)`, the one failure named `test_the_authority_blob_is_the_pinned_blob` | a second failure, or a declared red that another landing contradicts |
| `L3` | `e24f168` | `Ran 1430`, `OK (skipped=11)` | a re-pin inside the write's own commit |
| `L4` | `b2168dd` (the `L4` landing) | `Ran 1430`, `OK (skipped=11)` — measured twice, `Ran 1430 tests in 58.087s` before the records were written and `Ran 1430 tests in 59.171s` after their last edit; the duration is machine-dependent and part of no claim | a documentation edit that reddens a test |

Tests per module, `L1`/`L1b`/`L2` against the base and this landing's re-run:
`test_orchestration_transcripts` **57 → 64**; `test_acpgen_packaging` **40 → 42**;
`test_spec_truthup` **43 → 45**; `test_spec_blob_pin` **26 OK**;
`test_release_docs` **19 OK**; `test_design_asbuilt` + `test_design_checklist`
**54 OK**.

### 4.2 The mask and the floor — the measured probes

| id | Command | Measured value | `R` |
| --- | --- | --- | --- |
| `AC-04` | `transcripts.raw_line('x sk-' + 'A'*20)` | `RAW x ***REDACTED***`; `'sk-' not in` it | any surface restored to plain `clip()` |
| `AC-05` | `transcripts.redact_text('padsk-' + 'A'*20)` | `'pad***REDACTED***'` | reinstating the left `\b` |
| `AC-06` | `clip(redact_text('x'*187 + ' sk-' + 'B'*40))` | `len` **200**, ends `***REDACTED***`; `len(clip('x'*500))` **200**; `clip(REDACTED)` unchanged | restoring `collapsed[:197] + ELLIPSIS` |
| `AC-07` | `fit('14:10:43 <- RAW ' + 'z'*48 + REDACTED + ' tail', 80)` | `len` **80**, token whole; the 120-column probe on a line with **no** clippable detail returns it unchanged (**135** columns, pre-existing `fit` semantics, not a width regression), and the same width on a line that does carry a clippable detail returns exactly **120** with the token whole | fitting after the token is placed |
| `AC-08` | `-m unittest tests.test_orchestration_transcripts.MaskTokenCutTest` | 7 cases, `OK`; `views`' and `external`'s `--raw` arms each assert their own stored line | a surface left as `record["raw"]` |
| `AC-09` | `tomllib` parse of `build-system.requires[0]` against `SETUPTOOLS_FLOOR`; `grep -c 'setuptools>=68'` | floor string `setuptools>=84.1.0`, `SETUPTOOLS_FLOOR = (84, 1, 0)` at `tests/test_acpgen_packaging.py:82`, assertion at `:264`; `grep -c` → `0`, `0` | a floor left as a literal, or below `84.1.0` |
| `AC-26` | `git diff --stat 922451b 9b8166e -- orchestration/transcripts.py` | `1 file changed, 59 insertions(+), 9 deletions(-)`, and **no** changed line names the writer or the store (`grep -ci` over the diff for `def _write`/`def append`/`storage` → **0**): the writer path is unchanged, retention preserved (`DBA-D-07`), the mask presentation-only | a masking edit inside the writer |

### 4.3 The one `spec/` write — the budget it produced

Measured on the shipped text (`spec/acpgen_and_monitor.spec`, `ce646b64` / 3298):

| `AC` | Command | Value at the base → shipped |
| --- | --- | --- |
| `AC-10` | `grep -c '^\*\*R-A-'` | `14` → **15** |
| `AC-10` | `grep -c '^\*Check:\*'` | `15` → **15** (one deleted, one added) |
| `AC-10` | `grep -cE '^[0-9]+\. \*\*S1-'` | `23` → **24** |
| `AC-10` | `grep -c '^## '` | `44` → **44** |
| `AC-10` | `grep -c '^### 11\.'` | `2` → **3** |
| `AC-10` | `grep -c '^\| v1\.'` | `11` → **11** (no component increment, `D-20`) |
| `AC-11` | `test_spec_truthup.requirement_ids` against `REQUIREMENT_RE` | `14 ['R-A-06']` → **`15 ['R-A-06']`** — every item inside the gate, one unblocked item |
| `AC-12` | `sed -n '/^### 11\.3 /,/^## 12\./p' … \| grep -c '^\| Acceptance check \|'` and `'^\| Field \| Content \|'` | **1**, **1** |
| `AC-13` | `test_spec_blob_pin.SecurityHeadingSetTests`; `grep -n '^### 11\.3 '` | `OK`; `1103:### 11.3 Post-implementation recommendation register (normative)` — the title begins none of the nine declared prefixes |
| `AC-14` | `git diff -U0 1aaa4e2 7ff8e79 -- spec/acpgen_and_monitor.spec \| grep -cE '^[-+][^-+].*(R-A-1[23]\|\*\*`SE-1`)'`; `… \| grep -c '^-#'` | **0**, **0** — no frozen clause touched, no heading deleted |
| `AC-15` | `grep -c '2027-03-06T00:00:00Z' spec/acpgen_and_monitor.spec docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md` | **2**, **5**, **5** — one ceiling, three carriers, no `EXPIRED` token; `test_release_docs` `Ran 19`, `OK` |
| `AC-16` | `git show 7ff8e79:spec/acpgen_and_monitor.spec \| sha256sum` | `ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00`, equal to `AUTHORITY_SHA256`, and the same digest at `HEAD` |
| `AC-25` | `git log --format=%h 922451b..HEAD -- spec/acpgen_and_monitor.spec` | one commit, `7ff8e79` |

### 4.4 The record gates of this landing

| id | Command | Measured value |
| --- | --- | --- |
| `AC-17` | `grep -c 'The security verdict is granted, at the blob this version ships' docs/releases/v2.3.0.md` | **0** — the sentence does not survive |
| `AC-17` | `grep -c '5364a72a' docs/tasks/acpgen-v2.3.0-release-cut.md docs/tasks/acpgen-v2.3.0.md` | **at least 1 in each** — the gate is the inequality the plan states, not a count. The aggregate note names that pin once, in its supersession block (measured `1`, stable); this note restates it at every landing it describes, so its own count rises with every revision of the note and is not a figure a reader should quote |
| `AC-17` | `grep -c 'ce646b64' docs/tasks/acpgen-v2.3.0-release-cut.md docs/tasks/acpgen-v2.3.0.md` | **at least 1 in each**, for the same reason: the shipped blob is named wherever a landing or a verdict is recorded, and every one of those names is a hit |
| `AC-18` | `grep -c '5364a72a' docs/releases/v2.3.0.md` | **3** — the `SECURITY STATUS` row, the `Authority` row, and the section 6 supersession note |
| `AC-18` | `grep -c 'did not move it' docs/releases/v2.3.0.md` | **0** — the falsified clause does not survive anywhere |
| `AC-18` | `grep -c '^## ' docs/releases/v2.3.0.md` | **10** — no new section |
| `AC-18` | `./.venv/Scripts/python.exe -B -m unittest tests.test_release_docs` | `Ran 19 tests`, `OK` — `SE-1` and `SE-2` still field-wise equal in three carriers |
| `AC-20` | `grep -c '^## [0-9]' docs/tasks/acpgen-v2.3.0-closure.md` | **13** — untouched by this landing, which is `L5`'s file |

### 4.5 What the `L4` landing did not make green, and what the later ones did

`AC-19` (`DB-16` carriers `0`, `0`), `AC-21` (the as-built row) and `AC-22` (the
design discharge: `` `product_designer` **pending** `` is still at
`docs/tasks/transcript-renderer.md:22`, and the plan's grep pattern for it
returns `0` because it omits the backticks around the id) belong to `L5`;
`AC-24` (`spec/orchestrator_gui.spec` withdrawn) belongs to `L6`. Their measured
state at this landing is in section 2.7, section 2.8 and section 6, with the
condition that owns it. A landing that reported them green here would be
reporting another landing's work.

**Amendment (`L5`, the landing that followed).** Those three are measured now,
and the figures are the ones this note would have had to invent to call them
green: `grep -c 'DB-16' docs/releases/v2.3.0.md
docs/tasks/acpgen-v2.3.0-closure.md` → `1`, `2` (one register row per carrier,
each with owner `dba_dwh_specialist` and a reopen condition, plus the landing
row that names what it carried); `grep -c 'raw_line'
docs/design/as-built/transcript-renderer.md` → `1`, the amendment row that names
the surface that was broken; `grep -c 'ASB-ACCEPT-RENDERER-MASK-01'
docs/design/review.md` → `1` and `grep -c 'ASB-DEFER-MASK-CAP-18'` → `1`, the two
dispositions the designer added (`FR-17`, `FR-18`); and the count of the
pending design verdict in `docs/tasks/transcript-renderer.md` → `0`, the verdict
discharged. `AC-24` stays `L6`'s.

### 4.6 The plan's twenty-seven acceptance checks, each measured

The plan's section 4 fixes twenty-seven rows; this table carries all of them, in
the plan's order, with the value this landing measured and, where that value
differs from the plan's expected value, both numerals and the reason. A row
that says *matches* was measured and agrees with the plan. Where the working
tree is not the cut's — the concurrent write of section 6 — the row says which
of the two states it names.

| id | What it measures | Measured value, with its command | Against the plan's expected value |
| --- | --- | --- | --- |
| `AC-01` | the six commits are recorded, not scheduled, and the base is measured | `git log --oneline -1` → `4c5eaf9 docs(design): discharge the designer verdict, carry DB-16 and the at-rest acceptance`; `git status --porcelain \| wc -l` → `13` at the moment of writing, twelve of them a concurrent run's (`CHANGELOG.md`, `docs/releases/v2.3.0.md`, the closure note, `orchestration/__main__.py`, `tests/test_spec_truthup.py`, the authority and three mirror files under `spec/`, the staged deletion `D  spec/orchestrator_gui.spec`, and two untracked files) and one this note's own uncommitted revision; the tree was clean at `4c5eaf9` when that commit was made | the plan expected `54903a7` and `0`. Both differ, and neither difference is a defect: `V0` re-measured the base at `922451b` (`D-27`), and a concurrent run is dirty in paths this cut does not own |
| `AC-02` | the base suite | `./.venv/Scripts/python.exe -B -m unittest discover -s tests` → `Ran 1419`, `OK (skipped=11)` at `922451b` | matches |
| `AC-03` | the pin is green and names the shipped blob | `git show $(grep -oP 'PINNED_COMMIT = "\K[0-9a-f]+' tests/test_spec_blob_pin.py):spec/acpgen_and_monitor.spec \| sha256sum` → `ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00`, **3298** lines; `-m unittest tests.test_spec_blob_pin` → `Ran 26`, `OK` at `4c5eaf9`. **In the working tree of this landing the blob case is red** — `58672e3e…` / 3304 on disk against the pinned pair — for the foreign write section 6 records, not for anything this cut wrote | the plan expected `5364a72a…` and `Ran 26`, `OK`. The blob is `ce646b64…` because `L2` moved it, which is the cut's own purpose; the red is the concurrent write's |
| `AC-04` | the `RAW` shape masks its payload | `transcripts.raw_line('x sk-' + 'A'*20)` → `RAW x ***REDACTED***`; at the base the same call printed `RAW x sk-AAAA…` | fails at the base and passes now, as the row intends |
| `AC-05` | shape 8 masks without a left delimiter | `transcripts.redact_text('padsk-' + 'A'*20)` → `pad***REDACTED***`; at the base the value was returned unchanged while `ask sk-…` masked | matches |
| `AC-06` | `clip()` never splits the mask token, and the cap stays exact | `len(clip(redact_text('x'*187 + ' sk-' + 'B'*40)))` → `200`, ending `***REDACTED***`; `len(clip('x'*500))` → `200`; `clip(REDACTED)` unchanged; the base printed `***REDACT...` | matches |
| `AC-07` | `fit()` never splits the mask token, at 80 and 120 | `fit('14:10:43 <- RAW ' + 'z'*48 + REDACTED + ' tail', 80)` → `80` columns ending `***REDACTED***`; the base printed `…***REDACTED**...`. A line carrying a clippable detail at 120 fits to exactly `120` with the token whole (`Ran 7`, `OK` in `MaskTokenCutTest`) | the token half matches. The plan's second probe, on a line with **no** clippable detail, returns **135** columns rather than 120: `fit` returns such a line whole, which is pre-existing `fit` semantics, is pinned by the case, and is not a width regression — stated in section 4.2 too |
| `AC-08` | the two `--raw` surfaces mask their stored line | `-m unittest tests.test_orchestration_transcripts.MaskTokenCutTest` → `Ran 7 tests`, `OK`; the class is absent at the base, where the command errors | matches |
| `AC-09` | the build floor is parsed, not typed | `setuptools>=84.1.0` in `pyproject.toml`, asserted against `SETUPTOOLS_FLOOR = (84, 1, 0)`; **invocation (a)**: `discover -s tests -p test_acpgen_packaging.py` → `Ran 42`, `OK`; the plan's literal `-m unittest tests.test_acpgen_packaging` → `Ran 1 test`, `FAILED (errors=1)`, `ModuleNotFoundError: No module named 'support'`; `grep -c 'setuptools>=68' pyproject.toml tests/test_acpgen_packaging.py` → `0`, `0` | **differs (a)**: the plan's invocation cannot import the sibling `support` package from the repository root — at the base as well — so the parsed floor is measured by the discovery idiom. Both invocations are quoted rather than the working one alone |
| `AC-10` | the requirement budget the write produced | on `git show 4c5eaf9:spec/acpgen_and_monitor.spec`: `^\*\*R-A-` **15**, `^\*Check:\*` **15**, `^[0-9]+\. \*\*S1-` **24**, `^## ` **44**, `^### 11\.` **3**, `^\| v1\.` **11**; at the base `14`, `15`, `23`, `44`, `2`, `11` | matches the plan's budget in all six numerals |
| `AC-11` | the clause is inside the gate, and `R-A-06` is the only exception | `requirement_ids()` over the committed text against `REQUIREMENT_RE` → `15 ['R-A-06']`; at the base `14 ['R-A-06']` | matches |
| `AC-12` | the register exists where the plan says | `sed -n '/^### 11\.3 /,/^## 12\./p' … \| grep -c '^\| Acceptance check \|'` → `1`, and the same for `'^\| Field \| Content \|'` → `1`; `grep -c '^### 11\.'` → `3` (base `2`) | matches |
| `AC-13` | the write is legal against the closed heading set | `-m unittest tests.test_spec_blob_pin.SecurityHeadingSetTests` → `OK`; `grep -n '^### 11\.3 '` → `1103:### 11.3 Post-implementation recommendation register (normative)`, a title beginning none of the nine declared prefixes | matches |
| `AC-14` | the write touches no frozen clause | `git diff -U0 1aaa4e2 7ff8e79 -- spec/acpgen_and_monitor.spec \| grep -cE '^[-+][^-+].*(R-A-1[23]\|\*\*`SE-1`)'` → `0`; `… \| grep -c '^-#'` → `0` | matches |
| `AC-15` | `SE-2` is re-issued at the same ceiling, identically in three carriers | `grep -c '2027-03-06T00:00:00Z' spec/acpgen_and_monitor.spec docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md` → `2`, `5`, `6` at `4c5eaf9` (base `2`, `5`, `5`); `-m unittest tests.test_release_docs` → `Ran 20`, `OK`, the three `SE-2` field tables still field-wise equal and `SE-1` byte-identical | **differs**: the closure note carries one occurrence more than the base, because `L5`'s six-field at-rest acceptance states the same ceiling in that note. The property the row asserts is one ceiling and three equal carriers, not a token count, and both numerals are stated |
| `AC-16` | the re-pin names a commit that carries the blob | `git show 7ff8e79:spec/acpgen_and_monitor.spec \| sha256sum` → `ce646b64…`, equal to `AUTHORITY_SHA256` in `tests/test_spec_blob_pin.py` | matches |
| `AC-17` | a verdict exists at the shipped blob, and the record stops claiming a granted one | `grep -c 'The security verdict is granted, at the blob this version ships' docs/releases/v2.3.0.md` → `0`; `grep -c '5364a72a'` → at least `1` in this note and in the aggregate note; `grep -c 'ce646b64'` → at least `1` in each | matches; the count in this note rises with every revision of the note, so the gate is the inequality the plan states |
| `AC-18` | the release document states the pair and the void verdict | `grep -c '5364a72a' docs/releases/v2.3.0.md` → `3`; `grep -c 'did not move it'` → `0`; `grep -c '^## '` → `10` | matches |
| `AC-19` | `DB-16` has its two carriers, and `DB-24` its own | `grep -c 'DB-16' docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md` → `1`, `2`; `grep -c 'DB-24'` → `2` in this note and `7` in the plan; `DebtCarrierTests` asserts the owner and the reopen condition of each carrier and reddens when either row is removed (measured, section 4.5) | the plan's `0`, `0` and `0`, `1` are base-state numerals. The property it states is at least one carrier per document, each with an owner and a reopen condition, and that is now a case rather than a hope |
| `AC-20` | the closure note keeps its shape | `grep -c '^## [0-9]' docs/tasks/acpgen-v2.3.0-closure.md` → `13`; the cut's two landing rows and its `DB-16` row are appended to §2's table and to §11.3, and no `## 14.` exists | matches |
| `AC-21` | the as-built row names the surface that was broken, without adding a fence | `grep -c 'raw_line' docs/design/as-built/transcript-renderer.md` → `1` (base `0`); `./.venv/Scripts/python.exe -B docs/design/demo/demo.py` → `captured 17 files`, `diff against docs/design/demo/expected: empty`, exit `0`; `tests.test_design_asbuilt tests.test_design_checklist` → `Ran 54`, `OK` | matches |
| `AC-22` | the design gate is discharged | the backticked pending form in `docs/tasks/transcript-renderer.md` → `0` (base `1`); `grep -c 'ASB-ACCEPT-RENDERER-MASK-01' docs/design/review.md` → `1`; `grep -c 'ASB-DEFER-MASK-CAP-18'` → `1` | **differs (b)**: the plan's literal pattern `'product_designer \*\*pending\*\*'` measures `0` **at the base too**, because that cell writes the id in backticks. The pattern that reddens on the defect is the backticked one, `1` before and `0` after |
| `AC-23` | the suite chain, per landing, with the red declared exactly | base `922451b` `Ran 1419`, `OK (skipped=11)`; `L1` `1426`; `L1b` `1428`; `L2` `1430` with **exactly one** failure, `test_the_authority_blob_is_the_pinned_blob`; `L3` `1430`, `OK (skipped=11)`; `L4` `1430`; `L5` `1431`; `L6` `1431`. At `4c5eaf9` in a clean detached worktree: `Ran 1431 tests`, `OK (skipped=15)`, the four extra skips being the git-history cases a linked worktree cannot run (`test_the_pinned_commit_carries_the_pinned_authority_blob`, `…_component_blob`, `test_the_section_12_numeral_matches_the_tracked_tree`, `test_git_ignores_the_state_database`); the two pin cases run in the main worktree (`Ran 2 tests`, `OK`) | matches on every landing. The skip arithmetic differs between the two worktrees and both forms are stated, because a single figure would be a figure taken in one of them |
| `AC-24` | the foreign spec is cited only as withdrawn | `grep -c 'orchestrator_gui.spec'` → `9` in the plan, `1` in the release document (a condition to withdraw it, not a citation as in force), `0` in `docs/README.md`; `ls spec/orchestrator_gui.spec` → `No such file or directory`, and `git status --porcelain -- spec/` → `D  spec/orchestrator_gui.spec`, the deletion staged and uncommitted; the two derived mirrors `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md` are still tracked (section 2.9, residual) | **met on the record and on the tree**: the record half is section 2.9 and the file is gone from `spec/`; what remains outside this note is the commit. The release document's single hit is a withdrawal condition and not a citation, and that document is not this writer's path in this landing |
| `AC-25` | one `spec/` write | `git log --format=%h 922451b..4c5eaf9 -- spec/acpgen_and_monitor.spec` → `7ff8e79`, one commit; `… -- spec/` → `b2168dd 7ff8e79` | **differs (c)**: the authority has exactly one write, while `b2168dd` — a concurrent run's commit — added the translated mirrors under `spec/`, and a second concurrent write is in flight and uncommitted (section 6). The claim is one authority write, not one commit touching the directory |
| `AC-26` | the mask changes no stored byte | `git diff --stat 922451b 9b8166e -- orchestration/transcripts.py` → `1 file changed, 59 insertions(+), 9 deletions(-)`, and no changed line names the writer or the store (`grep -ci` over the diff → `0`) | matches: the row asserts the property, and the numeral is the diff's, not the plan's |
| `AC-27` | the profiles and the changelog shape | `ls agents/*.md \| wc -l` → `11`; `grep -c 'operator_delegate' spec/acpgen_and_monitor.spec` → `0` at the base and `0` at `4c5eaf9`; `grep -c '^### Added' CHANGELOG.md` → `5` at the base and `5` at `4c5eaf9` | the first two match. The third **differs**: the plan expected `1`, while the file has carried five `### Added` groups since the base and this cut adds none — the count is unchanged, which is what the row's intent requires, and the plan's numeral was not derived from the whole file |

## 5. Decisions and reservations

### 5.1 The plan's decisions, as they bear on this cut

Every row is a ruling with its source, not a preference; the ids are the plan's
and the text is condensed, never changed in substance.

| id | Decision | Effect at this landing |
| --- | --- | --- |
| `D-01` | the cut's single `spec/` write lands **before** the `achat` plan's authority hunk, and that hunk is withdrawn | held: `7ff8e79` is the one `spec/` write of the cut (`AC-25`) |
| `D-02` | the register is a numbered `### 11.3` before `## 12. Tests`, and `R-A-15` lives **inside** that heading | held and measured (`AC-11`, `AC-12`, `AC-13`) |
| `D-03` | the register carries six fields, a set distinct from `RISK_FIELDS` | held: Subject, Owner, Acceptance check, Expiry (UTC), Reopen trigger, Evidence |
| `D-04` | `R-A-12`, `R-A-13` and the six `SE-1` rows stay byte-identical; `R-A-14` moves only through the one `SE-2` scoping sentence | held (`AC-14` → `0`, `0`) |
| `D-05` | the cut ships with the block codes open, each with owner and reopen condition; a block code is never read as a pass | held (section 6) |
| `D-06` | `L1` is not code-only: the mask norm is pinned beside `R-A-03`, the two truncators and the two `--raw` surfaces included | held (`L1`, `L2`) |
| `D-07` | masking precedes `clip()` and `fit()`, and neither truncator splits the token, keeping `len(clip(x)) == MAX_TEXT` exact | held and measured (`AC-06`, `AC-07`) |
| `D-08` | `L2` and `L3` are two commits, pushed together, `L2` declared red in `test_spec_blob_pin` only, one failure named | held: the chain of section 4.1 |
| `D-09` | `L1b` converts the literal assertion into a parsed floor against `SETUPTOOLS_FLOOR = (84, 1, 0)` | held (`AC-09`) |
| `D-10` | record corrections are **additive**; no row a test counts is replaced | held by construction here: the release document gains text and loses one falsified clause, and no `SE-` cell moved |
| `D-11` | `SE-2` is re-issued at the blob the write creates, at the same ceiling, in the same write, which the cell names as consumed; **not** recorded `EXPIRED` | held (`AC-15` → one ceiling in three carriers) |
| `D-12` | `spec/orchestrator_gui.spec` is **withdrawn from `spec/`**, its text and reason recorded | **recorded at `L6`** (section 2.9, `Q1`/`Q4`): the ruling and its reason are written; the file's physical removal is the console's step of the same landing (`C-2`) |
| `D-13` | the at-rest residue of `BLK-RAW-UNMASKED` is a formal, time-bound risk acceptance with six fields, owner `itso`; no rule-8 reservation stands in for it | **delivered at `L5`**: the six-field acceptance is this note's section 7.4 and the closure note's per-landing table — owner `itso`, the ceiling, an earlier end and a reopen trigger — and `C-5` closed on that record |
| `D-14` | the cut runs in its own worktree; a precondition, not a preference | **not obtained** — section 1.3(a) records the deviation and its consequence |
| `D-15` | the task note is `docs/tasks/acpgen-v2.3.0-release-cut.md`, one writer, the **seven** sections in order | held: this file, `documentalist`, seven `## ` sections |
| `D-16` | `AGENTS.md`'s end-of-run paragraph must say **eleven** profiles, not ten, and name `operator_delegate` | **closed by `L5`**, its owner's path and not this note's: `AGENTS.md:123` now reads "the eleven `agents/` role profiles with their descriptions (`operator_delegate` among them)" — `grep -c 'eleven'` → `1`, `grep -c 'operator_delegate'` → `4`, against `ls agents/*.md \| wc -l` → `11` |
| `D-17` | withdrawn: the §12 numeral is not restated, both numerals are true at their commits | held: `L2` did not touch that sentence |
| `D-18` | no advisory closure rests on this pass; the record names the four advisories by identifier | held in the verdict (section 7) |
| `D-19` | the `achat` plan re-derives its counts and renumbers from `R-A-16`, `^### 11.` from 3 | **open by design**, that plan's obligation; nothing here schedules it |
| `D-20` | no `v1.x` increment row is added | held (`AC-10` → `11`) |
| `D-21` | each revision records, per cited finding, whether it was adopted, withdrawn or rejected | held by the plan's section 13; this note cites the ids it rests on |
| `D-22` | the mount finding is `DB-24`; `DB-02` is never reused | held here: this note would carry `DB-24` and never `DB-02` |
| `D-23` | operator decisions are dispatched in one batch to `operator_delegate`, carried by the OD follow-up report | held — section 5.2 |
| `D-24` | a landing editing a design-owner document names `product_designer` in its gate column | held: `L5` discharged it — the designer **approved at `2698d68`**, code `ASB-ACCEPT-RENDERER-MASK-01` — and `L6` edits no design document |
| `D-25` | the `CHANGELOG.md` bullet is inserted at a text anchor inside its own bullet, never by ordinal or heading count, and adds no heading | `L6`'s; this landing adds no `CHANGELOG` line |
| `D-26` | every surface printing a stored line passes it through `redact_text`, and each carries its own asserted case | held (`AC-08`) |
| `D-27` | every measurement row names the commit it was taken at and is re-measured at the review head | held everywhere in this note; it is the reason section 1.3(a) is survivable at all |

### 5.2 The OD follow-up report

The three operator decisions and the two authorisation questions of the cut were
answered in one delegated batch, and the report that carries them is
[the plan](../plans/acpgen-v2.3.0-release-cut-plan.md) section 9, *OD follow-up
report — determine before next run*. Its five rows, with the answer each received
and the rule or role that settled it:

| id | Question | Answer given | Determining rule or role | Clauses it modifies |
| --- | --- | --- | --- | --- |
| `Q1` (`OD-RC-1`) | disposition of the foreign component spec | **withdraw it from `spec/`** until its own normative gate | `itso`, `IT-R-06`, rule 2; Part A section 2 | `D-12`, `L6`, `AC-24`, the deleted `docs/README.md` row, the changelog's `### Removed` |
| `Q2` (`OD-RC-2`) | the `SE-2` state before the cut | **re-issue at the same ceiling** `2027-03-06T00:00:00Z`, at the new blob, before the landing that records a granted verdict | `itso` + `D-04`, `IT-R-07`, `ITSO-03` | `D-11`, `L2`, `AC-15`, the three `SE-2` carriers |
| `Q3` (`OD-RC-3`) | the at-rest residue of `BLK-RAW-UNMASKED` | **formal, time-bound risk acceptance**, six fields, owner `itso` | `itso`, rule 2; rule 8's only written carrier | `D-13`, `L5`, this note's section 7.4, the closure note's per-landing table |
| `Q4` | authorise the removal of the committed foreign spec | **yes**, recorded as withdrawn with its reason and a re-proposal path | `itso`, `IT-R-06`, Part A section 2, the blob-pin procedure | `L6`, `AC-24`, section 2.9 |
| `Q5` | authorise one-batch delegation of the next cycle's decisions | **yes**; only questions without a recommended option reach the operator | `AGENTS.md`, `agents/team_lead.md` OD §1 | `D-23` |

Every answer carried an endorsed recommended option, so none went back to the
operator, and no required role was unavailable: ten review seats delivered and the
delegate answered all five questions. Their landing effect, measured: `Q2` is
**delivered** at `L2` (section 4.3); `Q3` is **delivered** by `L5` (section 7.4);
`Q1` and `Q4` are **ruled and recorded** at this landing (section 2.9), the file
already gone from `spec/` with its deletion staged, and the **commit** the one step
of the ruling the console still owes;
`Q5` is a standing channel decision that needs no landing of its own.

**The remaining item is not a decision but a gesture the console owns:** the
commit/push choice at the end of the step (`AGENTS.md`, "Commit and push"). No row
of this report waits on the operator.

### 5.3 The rule-8 reservation, and why `SE-2` is not one

The cut uses **no rule-8 bypass**. Rule 8 (`agents/team_lead.md`) lets a
development phase bypass a finding and ship it carrying a reservation; this cut
instead does one of three things with every finding it met: it closes the finding
at the landing that answers it (`ITSO-01`…`ITSO-05`, `ITSO-07`, `ITSO-09` are
closed on measurement at `ce646b64`), it carries it as a **blocking condition**
with an owner and a reopen condition (`C-2`…`C-6`, section 7), or it records it as
a **named debt** (`F1`…`F6`, section 7) with an owner and a reopen trigger. A
reservation row standing in place of one of those is exactly what `D-13` forbids,
and the reason is not stylistic: a reservation is a promise about a future review,
while a condition and a six-field acceptance each name the instant at which the
thing stops being accepted.

**`SE-2` is an accepted risk of the authority, not a reservation of this cut.** It
is carried at six fields in the authority's section 11.2 and, cell-identically, in
[the release document](../releases/v2.3.0.md) section 6.1 and in
[the closure note](acpgen-v2.3.0-closure.md) section 12.1 — `tests/test_release_docs.py`
compares the three cell by cell, and it is green (`Ran 19`, `OK`). Its ceiling is
one instant, `2027-03-06T00:00:00Z`; its residual scope is 8 items; and the `L2`
write that fired its own earlier event consumed it in the same landing, which is
why the re-issued cell is not born expired (`D-11`, `Q2`). `SE-1` is untouched: 2
residual items, the same ceiling, byte-identical, including the
self-contradicting `Expiry (UTC)` sentence recorded as `F2`. **The register this
cut adds cannot block a delivery** (`R-A-15`), and the two blocking instruments it
does not replace are the conditions of section 7 and the zero-tolerance decision
rules of `agents/itso.md` §3.

## 6. Known limitations and what is not verified

**The sentence the plan requires every record of this cut to carry**, verbatim:

> Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty
> confirmation, real Tk rendering, a real ACP backend process and Oracle/ODT/browser
> execution are not verified on this host, and nothing below asserts them.

- **The authority blob is not this cut's any more, and that is a live limit of the
  record.** While this revision was written, another run held an uncommitted write
  to `spec/acpgen_and_monitor.spec` that was **still moving**: measured
  `2df8299c6e7de436aaf2…` / **3304** lines at the moment of writing, `58672e3e…` /
  3304 a few minutes earlier — same line count, different digest — with a
  `### 11.4` heading added and `SE-2`'s ceiling re-dated to
  `2027-02-06T00:00:00Z`, which the release document and the closure note now
  each carry once. **The pin and the verdict must be
  re-derived at whatever blob the branch finally carries.** This cut's pin
  (`ce646b64…` / 3298 at `7ff8e79`), its verdict
  (`GRANTED WITH CONDITIONS`, section 7) and its single-write claim (`AC-25`) are
  true **at `4c5eaf9`** and are **not** asserted beyond it; in that working tree
  `test_the_authority_blob_is_the_pinned_blob` is red for exactly that reason, and
  not for anything this cut wrote.
- **No Part A section 12 result.** `NT-PARTA-SUITE` stays open. The 1430 figure is
  a `tests/`-tree count (`R-A-08`), not a Part A case list, and no `BLK-*` or
  `NT-*` code is counted as coverage.
- **No coverage and no mutation figure.** `coverage` and `mutmut` are absent from
  `.venv` (`TS-07`), so neither is claimed, here or in the verdict.
- **The dependency consultation is not clean and is not called clean.** The CISA
  KEV **catalog** and the PSF advisory page were **not re-reached** this pass
  (`C-4`); per-CVE KEV status came from NVD's syndicated field, which is a second
  channel and cannot surface an entry whose CVE was not queried. No advisory is
  closed on unreachable evidence; the four are named by identifier with the fixed
  versions measured that day (`D-18`).
- **The at-rest residue of `BLK-RAW-UNMASKED` is accepted, not fixed**, and the
  formal six-field acceptance `D-13` requires is carried by `L5` at section 7.4
  and in the closure note's per-landing table: owner `itso`, the ceiling
  `2027-03-06T00:00:00Z`, and an earlier end at the first landing whose authority
  `Version` row is not `v2.3.0`. It is an acceptance with a date on it, not a
  reservation: `D-13` allows no rule-8 row to stand in for it (`C-5`).
- **Six conditions were raised; three are closed and three block delivery.**
  `C-1` (the re-pin) closed during the review at `e24f168`; `C-3` (the release
  document's `SECURITY STATUS` and `Authority` rows) is **closed by the `L4`
  landing**, on the commands of section 3.4; `C-5` (the at-rest acceptance) is
  **closed by `L5`'s record** at section 7.4. The three that remain **open and
  blocking for delivery** are `C-2` (a `spec/` file that opens a listener surface
  is still tracked), `C-4` (the KEV/PSF consultation gap) and `C-6`
  (`CVE-2018-20225` on `pip`, tracked in every review, no fix version).
  Section 7.3 carries all six with their owners.
- **Six findings are recorded and none is blocking**: `F1` (`pip`), `F2` (`SE-1`'s
  self-contradicting `Expiry` cell, correctable only by a `spec/` write, which
  would void the verdict), `F3` (`monitor._public_row`'s allowlist asserted by no
  test), `F4` (the bare `GRANTED` token now occurs in more tracked rows than
  `AC-13` expected — a count to re-derive, never a security property), `F5` (the
  shape-8 anchor removal also widens **at-rest** masking: `redact_text('task-sketchbook')`
  → `ta***REDACTED***`, and a line written after `L1` stores that — fail-closed,
  and the spec says so) and `F6` (`_stderr_line` clips without masking and relies
  on its single caller's `redact()`, proven safe through both public renderers
  today).
- **`F4`'s count is this landing's to re-derive and it is carried, not carried
  over**: the verdict flags it, `L5`/`L6` re-derive `AC-13`'s expectation. No row
  of this note restates a stale count as a pass.
- **`L5` and `L6` are open, and named**: the closure note's per-landing table with
  the `DB-16`/`C-5` rows, the as-built row, `docs/README.md`, the design review
  sheet, the design discharge, the `CHANGELOG` bullet and the withdrawal record
  (section 2.7, section 2.8). Until they land, `AC-19`, `AC-21`, `AC-22` and
  `AC-24` are red or absent, and this note says so rather than reporting them.
- **`D-16` is closed by `L5` and was not this note's**: `AGENTS.md:123` now reads
  "the eleven `agents/` role profiles with their descriptions (`operator_delegate`
  among them)" — `grep -c 'eleven' AGENTS.md` → `1`, `grep -c 'operator_delegate'
  AGENTS.md` → `4`, and `ls agents/*.md | wc -l` → `11`. It was recorded here when
  it was open, and it is stated closed here rather than silently dropped.
- **The release document's history is history.** Its section 6 still records the
  verdict issued at `ef668c20` / 3237, and this landing adds the lead-in that
  marks that verdict **void** without deleting the record of what was decided
  then. The two superseded pins stay named; the shipped pair is `ce646b64` / 3298
  at `7ff8e79`.

### 6.1 The second authority write, reconciled — the state at the delivery head

**What happened, by commit.** This cut wrote the authority once, at `7ff8e79`
(`L2`), producing the blob `ce646b64…` / 3298 lines, and its verdict was issued
there (`L4`, `2698d68`). A concurrent approved run — the `achat` web-purchase
`I0b` landing — then wrote the same file at `a0354c3` (`C1`): `### 11.4`, the
promotion of this cut's register rather than a second one, and the `SE-2`
re-issuance to `2027-02-06T00:00:00Z`; its `C2` re-pin at `e72aa40` moved the
three constants to `a0354c3` / `2df8299c…` / **3304**. Two later landings touched
`spec/` without moving the authority blob: `bf2a923` (`L6`, the withdrawal of
`spec/orchestrator_gui.spec`) and `fec84a2` (the bilingual mirrors of that
withdrawn component). The branch therefore carries **two** `spec/` writes, not
the one `AC-25` counts for this cut.

**The judgment, and the rules it rests on.** The question went to the operator at
the previous attempt and came back delegated — *no answer given, use your
judgment*. The judgment taken, with its reasons:

1. **No revert and no third write.** `AC-25`'s claim is scoped to this cut and
   holds: `git log --format=%h 54903a7..7ff8e79 -- spec/` is one commit,
   `7ff8e79`. Rewriting the authority to remove `### 11.4` would itself be a
   `spec/` write, would fire `SE-2`'s earlier event a third time and would delete
   a register another plan's approval created; nothing in this cut's record
   depends on that heading.
2. **The later landing reconciled its own collision and kept this cut's work.**
   `a0354c3` promotes `R-A-15` and `### 11.3` instead of duplicating them, adds
   `### 11.4` beside them, and restates the three `SE-2` carriers cell-identically
   at one ceiling, which `tests/test_release_docs.py` still measures field-wise.
   The obligation it acquires is recorded in its own note,
   [achat-web-cli-i0b.md](achat-web-cli-i0b.md) sections 5 to 7.
3. **The one thing this cut still owed was a fact, and it is corrected.**
   [the release document](../releases/v2.3.0.md) asserted a granted verdict "at
   the blob this version ships" while the shipped blob carried none: the
   `Authority` row now names `2df8299c…` / **3304** at `a0354c3`, the
   `Security status` row states that no verdict is in force at that blob and that
   the re-issue is owed to `itso`, and section 6's lead-in says the same. That is
   `C-3`'s residue and `DOC-06`'s subject, closed at the delivery head instead of
   left as a stale claim. No `SE-` cell, no condition and no finding is touched.

**What is owed, and to whom.** The `itso` verdict at the shipped blob
`2df8299c…` / 3304 — owner `itso`, reopen condition *the re-issued verdict, or
the next write under `spec/`* — and nothing else. The specification gate at that
blob is measured mechanically here and is green: `tests/test_spec_truthup.py` and
`tests/test_spec_blob_pin.py` pass at the delivery head against the committed
blob. This cut claims no security verdict, no closed advisory and no clean
dependency consultation for the text the tree now carries, and section 7's
verdict stays what it says it is: a verdict on `ce646b64`, void at this blob.

**The delivery-head measurement.** Re-taken at the head below and never inherited
from section 4.6, whose rows are landing-scoped by construction.

| Item | Value at the delivery head | Command |
| --- | --- | --- |
| head, dirty set | `fec84a2` at the moment of writing; the tree also carries another run's uncommitted work, in paths this cut does not own (`orchestration/__main__.py`, four `spec/*.md` mirrors, `tests/test_orchestration_no_stdin.py`), which this landing neither stages nor edits | `git log --oneline -1`; `git status --porcelain` |
| the suite | `Ran 1440 tests`, `OK (skipped=11)` | `./.venv/Scripts/python.exe -B -m unittest discover -s tests` |
| the pin | `a0354c3` carries `2df8299c…` / **3304**, equal to `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT`; `tests.test_spec_blob_pin` green | `git show a0354c3:spec/acpgen_and_monitor.spec \| sha256sum`, and `… \| wc -l` |
| the write budget, at `7ff8e79` | `R-A-` **15**, `*Check:*` **15**, `S1` **24**, `## ` **44**, `### 11.` **3**, `\| v1.` **11** | the section 4.6 commands over `git show 7ff8e79:spec/acpgen_and_monitor.spec` |
| `### 11.` headings at the head | **4**, not 3: `### 11.4` is the later landing's, and this cut adds none | `grep -c '^### 11\.' spec/acpgen_and_monitor.spec` |
| the `SE-` ceilings | `SE-2` `2027-02-06T00:00:00Z`, re-issued at `a0354c3`; `SE-1` `2027-03-06T00:00:00Z`; one ceiling per carrier, field-wise equal in three | `grep -n '2027-0' spec/acpgen_and_monitor.spec`; `tests.test_release_docs` |
| the withdrawal | `spec/orchestrator_gui.spec` absent from the worktree and from `a0354c3`'s tree; its two `.md` mirrors stay tracked, as section 2.9 records | `ls spec/orchestrator_gui.spec`; `git ls-files 'spec/orchestrator_gui.*'` |
| profiles and changelog | `agents/*.md` **11**; `^### Added` **5**, unchanged by this pass, which adds one `### Changed` bullet | `ls agents/*.md \| wc -l`; `grep -c '^### Added' CHANGELOG.md` |

**The sentence section 6 requires every record of this cut to carry applies to
this subsection too:** measured on win64 CPython 3.14.7 only; POSIX owner-only
permissions, POSIX pty confirmation, real Tk rendering, a real ACP backend
process and Oracle/ODT/browser execution are not verified on this host, and
nothing above asserts them.

## 7. The security verdict at the shipped blob (L4)

Transcribed from the review that issued it, at the blob and the commit named
below. Nothing in it is restated, softened or dropped.

> Written by the `itso` at the landing commit, read-only. It binds one blob and
> one commit, because `AGENTS.md` ("Specification custodianship and the blob
> pin") makes a specification verdict a verdict on a **blob**: a later write
> under `spec/` voids it, and no earlier verdict carries over.
>
> **Verdict: GRANTED WITH CONDITIONS.** Authority blob sha256
> `ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00`, **3298
> lines**, introduced by `7ff8e799a248667bd0e67948b0a3c57bd7647c7b` — the single
> `spec/` write of this cut; `HEAD` at issue
> `e24f168f2db3edb8325fc754e9fbe3ec62022d63`, which carries the same blob and
> re-pins it. Component spec `spec/monitoring.spec` did not move:
> `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, 127 lines.
> The verdict this one supersedes bound `ef668c20…` / 3237 at `6639bbf` and is
> **void**; the pin it supersedes is
> `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251**
> lines at `1aaa4e2`.
>
> Measured on win64 CPython 3.14.7 (`MSC v.1944 64 bit`), platform
> `Windows-11-10.0.26300-SP0`, `os.name` `nt`, sqlite 3.50.4, umask `0o0`
> (`0022` in the POSIX shell), between `2026-12-06T22:22:28Z` and `22:31Z`.
> POSIX owner-only permissions, POSIX pty confirmation, real Tk rendering, a
> real ACP backend process, Oracle, ODT, a browser and any advisory closure that
> needs network are **not verified on this host**, and nothing below asserts
> them.
>
> **The `agents/itso.md` §1 consultation was performed at this commit**,
> `22:24:45Z`–`22:27:38Z`, with a UTC stamp and one control per source: NVD/CVE
> (controls `CVE-2022-22965` → `cisaExploitAdd` `2022-04-04` and
> `CVE-2021-44228` → `2021-12-10`, against five scoped CVEs carrying none);
> GitHub Security Advisories via `github.com/advisories/GHSA-xmj3-9gf7-h52w`
> (`Low`, patched `84.1.0`, affected `38.2.2`–`84.1.0`), its API endpoint having
> been refused at `22:24:51Z`; OSV, four ids answering four distinct records;
> EPSS, `CVE-2024-6345` `0.019780` against the `CVE-2021-44228` control
> `0.999990`, feed date `2026-12-06`; the vendor channels Oracle, PyCA, MSRC and
> the python-oracledb notes, each opened and read, MSRC recorded as a scope
> boundary and not a clean source.
>
> **Two sources were NOT re-reached this pass, and no closure rests on them.**
> The CISA KEV catalog answered nothing at any of its three official URLs
> (`22:25:11Z`, `22:25:23Z`, `22:25:36Z`); per-CVE KEV status was obtained from
> NVD's syndicated `cisaExploitAdd` field, proven by the two positive controls —
> a second channel, not the catalog, which cannot surface an entry whose CVE was
> not queried. The PSF advisory page was refused at `22:25:24Z`. Consequently no
> advisory is called closed on unreachable evidence and the dependency
> consultation is **not** called clean. The four advisories are named by
> identifier with the fixed versions measured that day: `CVE-2024-6345` (8.8
> High, fixed `70.0.0`), `CVE-2025-47273` (7.7 High, fixed `78.1.1`),
> `CVE-2026-59890` (6.1 Medium, fixed `83.0.0`) and `GHSA-xmj3-9gf7-h52w` (Low,
> fixed `84.1.0`). `pyproject.toml` floors the build requirement at
> `setuptools>=84.1.0`, at or above all four; the venv carries `84.2.1`. All
> four are cleared for this build requirement by version, none by exception.
>
> **The nine declared security headings were re-read at this blob.** Seven are
> byte-identical to `1aaa4e2`; §11.2 changed in exactly one cell (`SE-2`'s
> `Expiry (UTC)`, ceiling unchanged); §16.8 gained one bullet, the mask norm, as
> a member clause of `R-A-03`. `R-A-12`, `R-A-13` and `SE-1` are untouched
> (0/0 on the frozen-clause sweeps) and `### 11.3` matches none of the nine
> declared prefixes. Budget: 15 items, 15 checks, 24 `S1` markers, 44 `## `, 3
> `### 11.`, 11 increment rows, 11 requirement blocks, one unblocked item
> `R-A-06`.
>
> **The mask norm is normative and the code satisfies it.** The masked form
> prints whole; `clip()` and `fit()` never split it; the 200-character cap stays
> exact; and every surface that prints a stored line passes it through
> `redact_text` first — the CLI pretty path, `--follow`, the MCP tool, the GUI
> tail and its diagnostics pane, `views`' `--raw` arm and `external`'s.
> `ITSO-01`, `ITSO-02`, `ITSO-03`, `ITSO-04`, `ITSO-05`, `ITSO-07` and `ITSO-09`
> are closed on that measurement.
>
> **The two accepted risks are neither narrower nor wider.** `SE-2` keeps 8
> residual items, the ceiling `2027-03-06T00:00:00Z` unchanged and a single
> instant per carrier, its own earlier event consumed by the landing that fires
> it; `SE-1` keeps its 2 residual items byte-identical, including the
> self-contradicting `Expiry` sentence recorded as `F2`. The mask dimension is
> narrower than at the previous pin, where four leaks were live.
>
> **Conditions, all blocking for delivery:** `C-2` withdraw
> `spec/orchestrator_gui.spec` from `spec/`, still tracked here; `C-3` correct
> the release document's SECURITY STATUS and Authority rows, which still bind
> `ef668c20`/3237; `C-4` re-consult the CISA KEV catalog and the PSF page with a
> stamp and a control before publication, the gap standing as a time-bound
> acceptance owned by `itso` and re-issued as WITHHELD if it cannot be closed;
> `C-5` record `BLK-RAW-UNMASKED`'s at-rest residue as the formal six-field
> acceptance `D-13` requires, which no carrier holds yet; `C-6` keep
> `CVE-2018-20225` on `pip` visible and tracked, disposed of by a reachability
> determination and no exception. `F2`, `F3`, `F4`, `F5` and `F6` are recorded in
> this section, none blocking.
>
> **This verdict does not cover** any capability, any Part B increment, any
> block code, or any claim that a `BLK-*` or `NT-*` code is closed; not a Part A
> §12 result (`NT-PARTA-SUITE` stays open); not `SE-1`/`SE-2` beyond their being
> bounded, adequate and unchanged; and not any blob other than `ce646b64`. A
> later write under `spec/` voids it.

### 7.1 What the verdict discharges

It re-issues the **REJECT** the `itso` issued against plan revision v1. That
reject is neither overridden nor waived — it is discharged at this blob, on
measurement. **Counted from the two lists the review itself gives:** the seven
findings `ITSO-01`, `ITSO-02`, `ITSO-03`, `ITSO-04`, `ITSO-05`, `ITSO-07` and
`ITSO-09` are **closed**, and the three that are not — `ITSO-06`, `ITSO-08` and
`ITSO-10` — are carried as the conditions `C-2`, `C-3` and `C-5`, blocking for
delivery rather than for this blob. The review's summary sentence reads "nine of
its ten findings" for the closed set; the two enumerations beside it name seven
closed and three carried, which is ten, and this note states the arithmetic its
lists support rather than the numeral. `C-1` (the re-pin) closed during the
review at `e24f168`, on measurement.

### 7.2 The findings at this blob

| Id | Finding | Disposition | Owner | Reopen condition or expiry |
| --- | --- | --- | --- | --- |
| `F1` | `CVE-2018-20225` on `pip` 26.2.1: 7.8 HIGH, `Modified`, **no fix version**, not KEV (controlled), EPSS `0.017800` | unchanged and re-measured; disposed by the reachability evidence (no `--extra-index-url` on any path, `--require-hashes` refuses an alternative version, tampered hashes fail closed) and by `pip` being the installer, not a runtime dependency. Tracked, not blocking | `developer` | any `--extra-index-url` on an install path; any install without `--require-hashes`; a published fix |
| `F2` | `SE-1`'s `Expiry (UTC)` cell still reads that the authority records `SE-1` "without a bound" while carrying the bound in the same row; all three carriers | persists at this blob; correctable only by a `spec/` write, which would void this verdict. No claim rests on it | `spec_specialist` | the next `spec/` write that touches `R-A-14` |
| `F3` | `monitor._public_row`'s snapshot allowlist is asserted by no test | persists; the control is implemented | `developer` | the next `monitor.py` change |
| `F4` | the bare `GRANTED` token now occurs in more tracked rows than `AC-13` expects (3 before `L4`) | a count, not a security property; the expectation must be re-derived after `L4`, not carried | `documentalist` / `tester` | `AC-13`'s expectation re-derived at `L5`/`L6` |
| `F5` | shape 8's anchor removal also widens at-rest masking, because `redact()` shares the shape set — `redact_text('task-sketchbook')` → `ta***REDACTED***`, and a line written after `L1` stores that | fail-closed, and the spec says so; pinned by a case | `developer` | an operator-cited stored field the shape swallows |
| `F6` | `_stderr_line` clips without masking and relies on its single caller's `redact()` | proven safe today through both public renderers; the new norm puts the obligation on every surface | `developer` | any new caller |

`F4` is the row this landing affects without closing: the set it counts grows
with every record that states the verdict — this note and the release document's
`SECURITY STATUS` row both do — so the count is re-derived by the landing that
owns `AC-13`, and no numeral here is offered as the new expectation. The value in
the row is the verdict's, measured before this note.

### 7.3 The conditions, with their owners and reopen conditions

| Id | Condition | Owner | Measured state at this landing | Reopen condition |
| --- | --- | --- | --- | --- |
| `C-1` | the re-pin names the blob the write created | `developer` | **closed during the review** at `e24f168`, on measurement (`AC-16`) | a pin naming a blob its commit does not carry |
| `C-2` | `spec/orchestrator_gui.spec` must be withdrawn from `spec/`: a spec opening a socket listener cannot stay published beside Part A §2 and Part B §20.2 `V7`/`V9`/`V10` | `spec_specialist` + `documentalist` (`L6`, `D-12`/`Q1`/`Q4`) | **open**: still tracked | any `spec/` file that opens a listener surface, or the file still tracked at the delivery commit |
| `C-3` | the release document must stop claiming a grant at the void blob: the SECURITY STATUS row and the Authority row | `documentalist` (`L4`/`L5`) | **closed by this landing**, on measurement: the granted sentence returns `0`, the shipped blob is named in both rows, `5364a72a` occurs 3 times, `did not move it` 0 times, and `## ` still 10 | any record asserting a granted verdict at `ef668c20`/3237, or omitting `ce646b64`/3298 |
| `C-4` | re-consult the CISA KEV catalog and the PSF advisory page with a stamp and a control; until then no record may call the dependency consultation clean. A time-bound evidence acceptance owned by `itso`, expiring at the publication of `v2.3.0`, re-issued as WITHHELD if it cannot be closed | `itso` | **open**: three official `cisa.gov` URLs refused; `python.org/news/security` refused | the acceptance's expiry instant, or any advisory putting a pinned distribution in scope first |
| `C-5` | `BLK-RAW-UNMASKED`'s at-rest half must be carried as the formal six-field acceptance `D-13` requires, in the cut note and the closure note's per-landing table; no rule-8 reservation may stand in for it | `itso` (record) + `documentalist` (carrier, `L5`) | **closed by `L5`'s record**, section 7.4: the acceptance is carried here and in the closure note's per-landing table, at six fields with its owner, its ceiling and its reopen trigger; `grep -c 'DB-16' docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md` → `1`, `1` — `DB-16` is a different debt and is now carried by both | the acceptance's own expiry; any at-rest scrub; any new transcript reader |
| `C-6` | `CVE-2018-20225` on `pip` stays visible and tracked in every subsequent review | `developer` | **open by design**: re-measured today, no fix version, not KEV, EPSS `0.017800` | any `--extra-index-url` on an install path; any install without `--require-hashes`; a published fix |

`C-3` is the only condition this landing closes, and it closes it on the
commands of section 3.4 rather than on a claim: the two rows moved in the same
edit, and the falsified clause they carried does not survive anywhere in the
document. `C-1` closed earlier, during the review, at `e24f168`. The four that
remain open — `C-2`, `C-4`, `C-5`, `C-6` — are blocking for delivery and each
names the instant or the event at which it stops being accepted.

**One standing rule, restated because the tree is moving:** a write under `spec/`
after this landing voids this verdict, exactly as the verdict's own last paragraph
says. The concurrent write section 6 records is such a write; it is not this
landing's, it is not judged here, and nothing in this section is re-issued for it.

### 7.4 The at-rest residue of `BLK-RAW-UNMASKED`, accepted at six fields (`L5`, `C-5`, `D-13`)

Added by `L5`, the landing this note names as the next one. The ITSO's condition
`C-5` requires this residue to be carried as a **formal, time-bound risk
acceptance**, and `D-13` adds the constraint that no rule-8 reservation may stand
in for it: a reservation is a promise about a future review, while this row names
the instant at which the thing stops being accepted. It is not a new accepted
risk of the authority and it takes **no** `SE-` identifier — the authority's
identifier set stays `{SE-1, SE-2}`, which `tests/test_release_docs.py` compares
across the three carriers.

**Why the residue exists at all.** `L1`'s fixes are presentation-side plus the
writer's shared shape set. A transcript written **before** `9b8166e` was captured
with the shape set the module carried then, so a secret in one of those stored
lines is still in the file; the renderer masks it on the way out, and nothing
rewrites the file. No at-rest scrub is authorised by this cut.

| Field | Content |
| --- | --- |
| Subject | The at-rest residue of `BLK-RAW-UNMASKED`: a transcript written before the `L1` mask landing still carries its secret in the stored line |
| Residual scope | (1) every transcript file written before `9b8166e` and not rotated since; (2) the writer's shared shape set, so a stored line captured after `L1` is masked at capture and one captured before it is not; (3) no scrub: this acceptance rewrites no file, rotates nothing and deletes nothing |
| Owner | `itso` |
| Expiry (UTC) | `2027-03-06T00:00:00Z` — the one ceiling this release delegates, measured at this landing. A concurrent landing re-issued the delegated ceiling in all three carriers while this one was open; the authority's accepted risks and this acceptance must be read at the same instant, so whichever ceiling the authority's `SE-2` cell carries at the delivery commit is this row's ceiling too, and the earlier of the two expiries governs |
| Expiry, earlier event | The first landing whose authority `Version` row is not `v2.3.0`, whether it comes before or after that ceiling |
| Reopen trigger | Any at-rest scrub, any new transcript reader, or any landing that changes the writer's shape set |

**What closes, and what does not.** This row closes the ITSO's condition `C-5` on
record — the acceptance now exists in this note and in the closure note's
per-landing table, with its owner, its ceiling and its reopen trigger — and it
closes nothing else. `BLK-RAW-UNMASKED`'s **live** half stays closed by `L1`'s
measurement (section 4.2); the residue above stays accepted, not fixed, and no
`BLK-` or `NT-` code is called closed by it.

### 7.5 The re-issued verdict at the blob the tree now carries (`C1`, `a0354c3`)

Transcribed from the review that issued it, at the commit named below, read-only.

> Written by the `itso` at the review commit. It binds one blob and one commit, because `AGENTS.md`
> ("Specification custodianship and the blob pin") makes a specification verdict a verdict on a **blob**:
> a later write under `spec/` voids it, and no earlier verdict carries over.
>
> **Verdict: WITHHELD.** Two of the sources `agents/itso.md` section 1 mandates - the CISA KEV catalog and the
> PSF advisory pages - were refused again at this pass, so the consultation cannot be called complete, and
> section 1's default at an unreached source is a blocked verdict rather than a clean one.
>
> Authority blob sha256 `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, **3304**
> lines, introduced by `a0354c3e7b2042efe30a789ce2f35d8c405ae6fa`; `HEAD` at issue
> `595687568cfff37976acdb29e1fcc8cc06d764f1`, which carries the same blob on disk and in the commit.
> Component spec `spec/monitoring.spec` did not move: `8140ed22...` / **127** lines, on disk and at HEAD.
> The verdict this one supersedes bound `ce646b64...` / **3298** at
> `7ff8e799a248667bd0e67948b0a3c57bd7647c7b` and is **void**, because that blob was written again.
>
> **What the later write changed**, measured with `git diff 7ff8e79 HEAD -- spec/acpgen_and_monitor.spec`:
> 8 insertions, 2 deletions, two hunks. `SE-2`'s `Expiry (UTC)` cell now reads `2027-02-06T00:00:00Z`; its
> `Expiry, earlier event` cell now scopes the trigger to the authority **file** and consumes the landing
> that writes it; `### 11.4 Component specification of the purchase component` is added, a pointer to
> `spec/achat-web.spec` that states no behaviour here. Both changed cells sit in `R-A-14`, which is part of
> the authority's security clause set, so the voiding is the standing rule and not a judgement call.
>
> **Measured on win64 CPython 3.14.7** (`MSC v.1944 64 bit (AMD64)`), platform
> `Windows-11-10.0.26300-SP0`, `os.name` `nt`, sqlite 3.50.4, between `2026-12-07T06:37:41Z` and
> `06:44:12Z`. This repository's documentation is measured on win64 CPython 3.14.7 only: POSIX owner-only
> permissions, a POSIX pty, real Tk rendering, a real ACP backend process, Oracle, ODT, a browser and any
> POSIX result are **not verified on this host**, and nothing below asserts them.
>
> **The section 1 consultation was performed afresh at this blob**, `06:38:46Z`-`06:44:12Z` on `2026-12-07`,
> one UTC stamp and one discriminating control per source. Reached: NVD/CVE (controls `CVE-2022-22965` ->
> `cisaExploitAdd` `2022-04-04` and `CVE-2021-44228` -> `2021-12-10`; zero-answer control
> `keywordSearch=python-oracledb` -> 0 records); the GitHub advisory pages on `github.com` (control
> `GHSA-h35f-9h28-mq5c` "affected < 83.0.0, patched 83.0.0" agreeing with NVD's range for
> `CVE-2026-59890`); OSV over `osv.dev` (control `CVE-2021-44228` -> alias `GHSA-jfh8-c2jp-5v3q`); EPSS
> over `api.first.org` (controls `0.999990` and `0.996380`, feed date `2026-12-06`); the Oracle CPU
> index, the PyPA setuptools advisory page and the python-oracledb release notes.
>
> **NOT reached, and no closure rests on them:** the CISA KEV catalog, refused at three official URLs
> (`known_exploited_vulnerabilities.json` `06:38:46Z`, the CSV feed and the catalog page `06:39:05Z`); the
> PSF security pages, refused at `python.org/news/security` `06:38:46Z` and at two further `python.org`
> paths `06:42:57Z` and `06:42:59Z`; `api.github.com/advisories` and `api.osv.dev`, both refused
> `06:38:46Z`. Per-CVE KEV status was taken from NVD's syndicated `cisaExploitAdd` field, proven by two
> positive controls and six in-scope negatives; that is a second channel, not the catalog, and it cannot
> surface an entry for a CVE the review never enumerated. MSRC answered a JavaScript shell with no readable
> content and is recorded as a scope boundary, not a clean source. `CVE-2018-20225` returned no record at
> its `osv.dev/vulnerability/` path and is carried from NVD and EPSS only.
>
> **The nine declared security headings were re-read at this blob.** `### 9.4`, `## 10`, `### 16.5`,
> `### 16.8`, `## 19`, `### 19.2`, `### 11.2` and `## 13` in the authority and `## 4` in the component
> spec are all present, all matched by their declared prefix and part, and the set equality in
> `tests/test_spec_blob_pin` is green: `Ran 26 tests`, `OK`. `R-A-12`, `R-A-13` and the six `SE-1` rows
> are byte-identical to `7ff8e79`, because neither hunk touches them. `### 11.4` matches none of the nine
> declared prefixes. Budget, re-derived rather than inherited: `**R-A-` **15**, `*Check:*` **15**, `S1`
> **24**, `## ` **44**, `### 11.` **4**, `| v1.` **11**; the same commands on `7ff8e79` give the same five
> counts and `### 11.` **3**.
>
> **The accepted risks are unchanged in scope and tighter in one bound.** `SE-2` keeps its 8 residual
> items at `2027-02-06T00:00:00Z`, `SE-1` keeps its 2 at `2027-03-06T00:00:00Z`, the identifier set stays
> `{SE-1, SE-2}`, and `tests/test_release_docs` measures the carriers field-wise (`Ran 71 tests` with
> `tests/test_spec_truthup`, `OK`). `R-A-12`'s rendering norm and `R-A-13`'s provenance column are
> untouched by the later write.
>
> **The dependency set, re-measured at this tree.** Declared: build requirement `setuptools>=84.1.0`,
> `ruamel.yaml>=0.18,<0.20`, the `db` extra `oracledb>=3,<5`, the `test` extra `pytest>=8,<10`,
> `requires-python >=3.11`. Installed in `.venv`: `setuptools 84.2.1`, `ruamel.yaml 0.19.1`,
> `pytest 9.2.0`, `pluggy 1.7.0`, `packaging 26.4`, `Pygments 2.21.0`, `colorama 0.4.6`,
> `iniconfig 2.3.1`, `pip 26.2.1`, plus `acpgen 2.3.0` editable. `requirements.lock` pins those eight and
> **zero drift** was measured against the installed set. `requirements-db.lock` pins `oracledb 4.0.2`,
> `cryptography 51.0.1`, `cffi 2.1.1`, `pycparser 3.12`, `typing_extensions 4.16.0`, and **none of the
> five is installed here**, so they are audited from their locks and from the feeds, not from a running
> import: a documented gap, not a clean result. The four earlier setuptools advisories stay cleared by
> version - `CVE-2024-6345` fixed `70.0.0`, `CVE-2025-47273` fixed `78.1.1`, `CVE-2026-59890` fixed
> `83.0.0`, `GHSA-xmj3-9gf7-h52w` fixed `84.1.0` - all at or below `84.2.1`, none carrying
> `cisaExploitAdd`. `CVE-2026-4539` on Pygments affects `2.19.0`-`2.19.2` only, so `2.21.0` is clear.
>
> **`CVE-2026-145817` is carried for the first time, and it is a Medium with no fix.** Verified against
> NVD, OSV, the VulnCheck advisory and the two upstream fix requests: setuptools **through 84.2.1**, an
> exclusion-pattern bypass in `build_py.exclude_data_files` and `discovery._Filter` caused by byte-exact
> `fnmatch` without Unicode normalization (an NFC pattern against an NFD on-disk name), so author-excluded
> data files or packages are silently included in a published wheel or sdist; CVSS 4.0 **5.7** and CVSS 3.1
> **4.7**, both Medium, `CWE-176`, status `Received`, published `2026-12-06T19:16:58Z`. **No fix exists at
> this review**: PyPI's latest release and the newest upstream tag are both `84.2.1`, and the two fix pull
> requests are unreleased. The installed `84.2.1` is inside the affected range. EPSS carries **no score**
> for it (7 of 8 identifiers answered at feed date `2026-12-06`).
>
> **Disposition: non-exploitable in this repository's actual usage, on measurement, and not closed.** The
> bypass needs an author-declared exclusion to bypass one, and this tree declares **none** - no
> `MANIFEST.in` (absent and untracked), no `[tool.setuptools.exclude-package-data]`, no `package-data`, and
> `[tool.setuptools.packages.find]` carries `include = ["acpgen*", "achat*"]` with no `exclude` - so the
> comparison runs over an empty pattern set. It needs a name that differs in normalization:
> `git ls-files | grep -P '[^\x00-\x7F]' | wc -l` returns **0** tracked non-ASCII paths and
> `acpgen.egg-info/SOURCES.txt` carries **0** non-ASCII lines, on win64 NTFS rather than the
> normalization-preserving, case-sensitive file system the advisory describes. And the sink it names has no
> subject here: there is no `.github` directory at all, so no publish or wheel workflow, no `dist/` and no
> tracked sdist, and the only build is an editable install (`__editable__.acpgen-2.3.0.pth` and its finder)
> through `setuptools.build_meta`. That is **enough** for the section 3 non-exploitability route: the
> vulnerable decision is never handed an exclusion, the mismatch it needs cannot occur, and the disclosure
> it would cause has nothing to disclose. It is **not** a closure and is not called one: no fix exists to
> reach, so the finding stays open in every later review and expires the moment an exclusion, a non-ASCII
> path or a publish path appears. Had any one of the three existed, this finding would be blocking: this is
> the excluded case, not the rule.
>
> **Why the token is WITHHELD rather than GRANTED WITH CONDITIONS.** Every in-scope advisory is either
> cleared by version or dispositioned above on evidence, and no blocking severity is open - what remains is
> the consultation itself. Section 1 makes an unreached source a finding whose default is a blocked
> verdict, and section 3 forbids approving with an unresolved finding. The previous verdict converted this
> same gap into the time-bound acceptance `C-4` and stated that it would be re-issued as `WITHHELD` if it
> could not be closed; it was not closed, at a second pass, by two channels. Converting the default a
> second time would make the rule advisory, so this record keeps the rule and puts the decision where it
> belongs: the primary thread may grant an explicit, time-bound, written acceptance of this gap, and this
> verdict then re-issues as `GRANTED WITH CONDITIONS` at this same blob with nothing else changed. Until
> then no record may call this dependency consultation clean.

The quoted `Ran 26 tests` is the count at the review commit `5956875`; the module reports **28** from `b82def9`, which pinned the third document, and `OK` either way.

**The consultation of that pass, source by source.** One row per source `agents/itso.md` section 1
mandates, with the feed actually used, the UTC stamp, the answer for the distributions in scope and the
control that proves the source answered truthfully.

| Source | Feed / URL used | UTC stamp | Answer for the distributions in scope | Control, and what it proves | Reached |
| --- | --- | --- | --- | --- | --- |
| NVD / CVE | `services.nvd.nist.gov/rest/json/cves/2.0?cveId=...` | `06:38:46Z` (`CVE-2026-145817`), `06:38:46Z` (`CVE-2021-44228`), `06:41:38Z` (`CVE-2022-22965`), `06:42:28Z` (`CVE-2026-4539`), `06:43:01Z`-`06:43:04Z` (6345/47273/59890), `06:44:05Z`-`06:44:06Z` (69248/69249), `06:39:18Z` (setuptools sweep) | **New: `CVE-2026-145817`** on setuptools <= 84.2.1, CVSS 4.0 5.7 / 3.1 4.7 Medium, `CWE-176`, `Received`, published `2026-12-06T19:16:58Z`, **no fixed version**. Cleared by version: `CVE-2024-6345` (<70.0), `CVE-2025-47273` (<78.1.1), `CVE-2026-59890` (<83.0.0), `CVE-2026-4539` on Pygments (2.19.0-2.19.2 only). `CVE-2018-20225` on pip 7.8 HIGH, `Modified`, disputed, no fix. `python-oracledb` sweep -> 0; `python-cryptography` sweep -> 7, newest two affected `<49.0.0`, so locked 51.0.1 is clear | Positive: `CVE-2022-22965` carries `cisaExploitAdd` `2022-04-04`, `CVE-2021-44228` `2021-12-10`; zero-answer: `keywordSearch=python-oracledb` -> `totalResults 0`. Proves the endpoint answers truthfully at both ends and that per-CVE KEV status is really present when it exists | **Yes** |
| GitHub Security Advisories | `github.com/advisories/GHSA-...` and `github.com/advisories?query=...` (HTML) | `06:38:46Z`, `06:39:18Z`, `06:42:08Z`, `06:42:16Z`, `06:43:58Z` | `GHSA-xmj3-9gf7-h52w` Low, `>=38.2.2,<84.1.0`, patched `84.1.0`; `GHSA-h35f-9h28-mq5c` Moderate, `<83.0.0`, patched `83.0.0`; `CVE-2026-145817` appears as *Unreviewed, Moderate*; `cffi` 4 hits none for `cffi`; `typing_extensions` 0; `oracledb` 0; `ruamel.yaml` 0 | `GHSA-h35f`'s "affected < 83.0.0 / patched 83.0.0" agrees with NVD's range for `CVE-2026-59890`, so two independent sources agree on a package-specific fact; the `typing_extensions` query returning `0 advisories` shows a genuine zero rather than a failure | **Yes** (the `api.github.com/advisories` endpoint was refused at `06:38:46Z`) |
| OSV | `osv.dev/vulnerability/<id>` (HTML) | `06:39:05Z` (`CVE-2026-145817`), `06:42:36Z` (`CVE-2024-6345`, control) | `CVE-2026-145817` present, OSV published `2026-12-06T18:29:17Z`, modified `2026-12-06T20:00:08Z`, `CVSS_V4 5.7 Medium`; `CVE-2024-6345` with aliases `GHSA-cx63-2mw6-8hw5`, `PYSEC-2026-1918`. `CVE-2018-20225` returned the index rather than a record - **not obtained** there, carried from NVD and EPSS only | `CVE-2021-44228` -> alias `GHSA-jfh8-c2jp-5v3q`: proves the OSV channel serves real records for a CVE it should know | **Yes for records; `api.osv.dev` refused at `06:38:46Z`, so no package-scoped query** |
| CISA KEV | `.../feeds/known_exploited_vulnerabilities.json`, `.../csv/known_exploited_vulnerabilities.csv`, `cisa.gov/known-exploited-vulnerabilities-catalog` | `06:38:46Z`, `06:39:05Z`, `06:39:05Z` | **Nothing - all three refused** ("site does not allow automated access"). No KEV determination is claimed from this source | Per-CVE KEV status was taken from NVD's syndicated `cisaExploitAdd`: two positive controls pass, six in-scope CVEs carry none. Proves the substitute works **per queried CVE** and cannot surface an entry for a CVE never enumerated - a second channel, not the catalog | **NO** |
| Vendor - Oracle | `oracle.com/security-alerts/` (CPU index) | `06:42:36Z` | Opened and read. No in-scope product: the Oracle dependency is the *driver* `python-oracledb`, not a CPU-covered Oracle product; no Oracle DB is used by this host | The page enumerates current CPU advisories - a live advertisement, so "no match" is meaningful for the products it covers; it proves nothing about the driver, which is covered by its own channel | **Yes** (scope-limited) |
| Vendor - MSRC | `msrc.microsoft.com/update-guide/vulnerability` | `06:42:36Z` | JavaScript shell only ("You need to enable JavaScript to run this app"), no readable advisory content | None obtainable: an unreadable vendor page is a **scope boundary, not a clean source**, exactly as recorded before | **Reached, not readable** |
| Vendor - PSF | `python.org/news/security/`, `python.org/security/` | `06:38:46Z`, `06:42:57Z`, `06:42:59Z` | **Nothing - all refused** | None: no CPython/PSF advisory position is claimed at this blob | **NO** |
| Vendor / project - PyPA setuptools | `github.com/pypa/setuptools/security/advisories` | `06:38:46Z`, `06:42:36Z` | Page shell ("View known security vulnerabilities..."), no enumerable list; the enumeration came from the GitHub Advisory Database search above and from the repo's tags | The tags page (`github.com/pypa/setuptools/tags`) is the discriminating control: newest tag `v84.2.1` (Oct 20, 2026) - proves **no fix release** exists for `CVE-2026-145817` | **Yes (shell) / via the advisory DB** |
| Vendor - python-oracledb | `python-oracledb.readthedocs.io/en/latest/release_notes.html` | `06:42:36Z` | Opened and read; no security entry touching the locked `4.0.2` line | Release notes are the vendor's own change log - a live source whose silence on security is meaningful for the driver | **Yes** |
| EPSS | `api.first.org/data/v1/epss?cve=...` | `06:38:46Z`, `06:42:47Z` | Feed date `2026-12-06`. `CVE-2018-20225` `0.017800`, `CVE-2024-6345` `0.019780`, `CVE-2025-47273` `0.016200`, `CVE-2026-59890` `0.005300`, `CVE-2026-4539` `0.001740`. **`CVE-2026-145817` has no score**: 7 of 8 requested ids returned | Controls `CVE-2021-44228` `0.999990` (percentile 1.0) and `CVE-2022-22965` `0.996380`: proves the feed scores what it covers, so the absence is a real absence and not an empty answer | **Yes** |

**Findings at this blob.** `F1`-`F6` are the previous verdict's, re-measured here and not renumbered;
`F7` onward are new.

| Id | Finding | Disposition | Owner | Reopen condition |
| --- | --- | --- | --- | --- |
| `F1` | `CVE-2018-20225` `pip` 26.2.1: 7.8 HIGH, no fix, not KEV, EPSS `0.017800` | non-exploitable, tracked | `developer` | an `--extra-index-url`, or a fix |
| `F2` | `SE-1`'s `Expiry` cell says "without a bound" while carrying it | persists; no claim rests on it | `spec_specialist` | a `spec/` write touching `R-A-14` |
| `F3` | `monitor._public_row`'s allowlist is asserted by no test | persists, control unmeasured | `developer` | the next `monitor.py` change |
| `F4` | the bare `GRANTED` token sits in more rows than `AC-13` expects; this note adds | a count, not a property | `documentalist` / `tester` | `AC-13`'s expectation re-derived |
| `F5` | shape 8's anchor removal also widens at-rest masking through `redact()` | fail-closed, pinned by a case | `developer` | a field the shape swallows |
| `F6` | `_stderr_line` clips without masking, relying on its caller's `redact()` | safe through both renderers | `developer` | any new caller |
| `F7` | `CVE-2026-145817`: setuptools <= 84.2.1, 5.7 / 4.7 Medium, `CWE-176`, no fix, no EPSS | non-exploitable, **unresolved** | `developer` | an exclusion, a non-ASCII path, a publish path, a fix |
| `F8` | the release document's "Authority pin" row bound `ef668c20...` / 3237 as live and "granted" | corrected in the same landing; `C-3` closed again | `documentalist` | any record binding `ef668c20` as current |
| `F9` | EPSS answered 7 of 8 ids: `CVE-2026-145817` has **no** score at feed `2026-12-06` | evidence gap, documented | `itso` | the first feed that scores it |

**Conditions.** `C-1`, `C-2`, `C-3` and `C-5` are closed on measurement, and `C-4`, `C-6`, `C-7` and
`C-8` are open. `C-4` is the token's only blocking item.

| Id | Condition | Owner | Measured state | Reopen condition |
| --- | --- | --- | --- | --- |
| `C-1` | the re-pin names the blob the write created | `developer` | **closed**: `a0354c3` carries `2df8299c...` / 3304 | a pin naming a blob its commit lacks |
| `C-2` | `spec/orchestrator_gui.spec` withdrawn from `spec/` | `spec_specialist` | **closed**: absent; 3 `.spec` files tracked | a `spec/` file opening a listener |
| `C-3` | no record binds a void blob as live, or claims a grant at it | `documentalist` | **closed in the same edit** that carries this verdict: the `Security status`, `Authority pin` and section 6 paragraphs name the shipped blob and withdraw the `ef668c20` grant (`F8`) | a grant asserted at `ef668c20` |
| `C-4` | CISA KEV and the PSF pages must answer with a stamp and a control | `itso` | **open, blocking**: 3 KEV and 3 PSF URLs refused at a second pass | both reached, or a written time-bound acceptance |
| `C-5` | `BLK-RAW-UNMASKED`'s residue carried as `D-13`'s six fields | `itso` + `documentalist` | **closed**: section 7.4 carries it and the closure note's per-landing table repeats it | its expiry; an at-rest scrub |
| `C-6` | `CVE-2018-20225` stays visible and tracked in every review | `developer` | **open by design**: re-measured, no fix, not KEV | an `--extra-index-url`, or a fix |
| `C-7` | the release document's corrections land in one edit with this verdict | `documentalist` | **closed**: the three cells and the two section 6 paragraphs moved in the landing that carries this section | another token stated for `2df8299c...` |
| `C-8` | a rule for exclusion-pattern review is pinned, so `F7` cannot re-open silently | `spec_specialist` | **open**: no rule states it; that write voids this verdict | the rule pinned in `R-A-03` |

**What this verdict does not cover.** It approves **no** capability, **no** Part B increment and **no**
`BLK-*` or `NT-*` code; it reports no Part A section 12 result (`NT-PARTA-SUITE` stays open); it says
nothing about `SE-1` or `SE-2` beyond their being bounded, adequate and unchanged; it does not close `F7`;
and it binds one blob, `2df8299c`, and no other. A later write under `spec/` voids it, and the next
consultation that reaches the CISA KEV catalog and the PSF pages must re-issue it rather than inherit it.

### 7.6 What moved between section 7 and section 7.5, and what it costs

The verdict of section 7 was issued at `ce646b64...` / 3298. This section records, once, what changed
between it and the retry you are reading, because three of its conditions moved and one of them moved
back:

1. **`C-2` closed** at `bf2a923`: `spec/orchestrator_gui.spec` is absent from `spec/`, and the
   the repository tracked three `.spec` files at the review commit (`ls spec/*.spec | wc -l` -> 3) and tracks four at this head, once the third component spec `spec/achat-web.spec` landed at `5ef03cf` after it.
2. **`C-5` closed** at `4c5eaf9` plus section 7.4: the at-rest residue acceptance is carried at six
   fields in this note and in the closure note's per-landing table.
3. **`C-3` was closed and reopened.** It was closed at `2698d68`, then reopened by the `Authority pin`
   row, which still bound `ef668c20...` / 3237 as the current pin and called the grant live at it
   (`F8`). The three cells and the two section 6 paragraphs of `docs/releases/v2.3.0.md` are corrected in
   the landing that carries this section, and the row now names the pin the tree carries.
4. **`C-4` did not close, at a second pass, by two channels.** The CISA KEV catalog was refused at
   three official URLs and the PSF security pages at three `python.org` paths, after a first pass had
   already failed on both. This is what keeps the token at `WITHHELD`, and it is the only reason: every
   in-scope advisory is cleared by version or dispositioned on measurement.
5. **`CVE-2026-145817` entered scope.** It was published 3 hours before section 7's consultation window
   closed (`2026-12-06T19:16:58Z` against `22:24:45Z`) and appeared in no record until section 7.5. It is
   now carried, dispositioned non-exploitable on measurement and left open (`F7`), and `C-8` records what
   would stop it recurring silently.

**What the mirrors cost, and what was repaired.** Three regressions were committed at `08c61a6` in the
human-readable mirrors, none recorded by any note: the two `acpgen_and_monitor` mirrors claimed three
parts while listing only Part A; both `monitoring` mirrors lost their safety-rules section; and the
French mirror kept three blank lines where the deleted bullets had been, unmirrored by the English one.
All three are repaired in the landing that carries this section, by restoring the pre-regression text
from `262da8a` - so the mirror again states what the authority states - and the four mirrors' dead link
to the withdrawn `spec/orchestrator_gui.spec` is replaced by a sentence that says the component is
withdrawn and points at what remains. No `.spec` byte of the two pinned documents moved: `sha256sum spec/acpgen_and_monitor.spec spec/monitoring.spec` returns `2df8299c...` and `8140ed22...`, so this landing voids no verdict and the one it records stands; the third document, `spec/achat-web.spec`, is pinned separately, by its own module, from `5ef03cf` on.

**Residual, not repaired here because another run owns it.** `spec/achat-web-cli.md` and
`spec/achat-web-cli.fr.md` still link the withdrawn `spec/orchestrator_gui.spec`, and the two
`orchestrator_gui` mirrors still describe the withdrawn surface as existing. Both belong to the
`achat`-web and orchestrator-gui runs; neither is cited as in force here.

**Re-measured at the landing, because the head kept moving (`D-27`).** Another run landed seven commits in
this worktree while this documentation was being written (`a258dc7`, `5ef03cf`, `b82def9`, `175c75b`,
`cfd6b8a`, `d6539bd`, and later `5b89b56`); `b82def9` took `HEAD` from `5956875` to `175c75b`, and
`d6539bd` is the tip the figures below were read at, the tip having moved once more since. The two values this section's verdict binds did
**not** move with it: `sha256sum spec/acpgen_and_monitor.spec` still answers `2df8299c…` and
`wc -l` still answers **3304**, and `tests.test_spec_blob_pin` is green (`OK`), which is the module that
would redden if either changed. So the verdict recorded here still binds the blob the tree carries, and
the commit named in section 7.5 stays the commit the review was performed at rather than a claim about the
tip. Two consequences of that concurrent work are recorded rather than absorbed: the third component spec
`spec/achat-web.spec` and its discipline test now exist, which is why `ls spec/*.spec | wc -l` answers `4`
and `^### 11.` answers `4`; and the full-suite discovery line at the moment of writing is `Ran 1493 tests`,
`OK (skipped=11)` at head `d6539bd` — neither the `1431` the plan's `AC-23` chain ends at (`L6`) nor the
`1440` this note measured at the delivery head `fec84a2`, because concurrent landings added four test
modules in this worktree (`tests/test_achat_web_spec.py` 19 cases,
`tests/test_web_ownership.py` 8, `tests/test_web_models.py` 12, `tests/test_web_static_scans.py` 12) and
grew the pin module from 26 to 28. No test of this landing's own paths — `tests/test_release_docs`,
`tests/test_spec_truthup`, `tests/test_spec_blob_pin` — is red.
