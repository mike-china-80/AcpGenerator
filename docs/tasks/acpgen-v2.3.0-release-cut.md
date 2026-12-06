# AcpGenerator v2.3.0 release cut — the one `spec/` write, the mask fix and the verdict at the shipped blob

| Key | Value |
| --- | --- |
| Task | `L4`, and the record half of `L5`, of [the plan](../plans/acpgen-v2.3.0-release-cut-plan.md) revision v2, sections 3, 4 (`AC-15`…`AC-23`) and 10; the plan orders eight landings `V0`, `L1`, `L1b`, `L2`, `L3`, `L4`, `L5`, `L6` |
| Owner | `documentalist`, one writer for this note. The verdict in section 7 is the `itso`'s text, transcribed from the review that issued it; no fact, stamp, identifier, condition or owner in it is restated, softened or dropped |
| Branch | `task/acpgen-v2.3.0`, base `922451b`, head at this landing `b2168dd` (`git rev-parse --short HEAD`). No branch named `task/acpgen-v2.3.0-cut` exists and no worktree `build/wt/v2.3.0-cut` was created — section 1.3 records that deviation and its reason |
| Scope | Documentation only. Three files: this note (new), [the aggregate note](acpgen-v2.3.0.md) section 8, and [the release document](../releases/v2.3.0.md) — two table rows moved together, one falsified clause deleted, and one additive supersession note at the head of its section 6 (section 1.3(c)). No file under `spec/`, `orchestration/`, `acpgen/`, `tests/` or `docs/design/` is edited; `pyproject.toml`, `CHANGELOG.md`, `AGENTS.md`, `agents/` and the closure note belong to other landings or to other runs |
| Measurement frame | win64 CPython **3.14.7** (`MSC v.1944 64 bit`, `Windows-11-10.0.26300-SP0`), sqlite **3.50.4**, repository `.venv`, `git`, `sha256sum`, `wc -l`, `grep` and `sed` on the same worktree. Every figure below is quoted with the command that produced it and the commit it was measured at |
| Authority pin | `sha256` `ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00`, **3298** lines, introduced by `7ff8e79` and re-pinned at `e24f168` (the constants `PINNED_COMMIT`, `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` of `tests/test_spec_blob_pin.py`). **The pairs, so no reader has to infer them:** before it `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines at `1aaa4e2`, and before that `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237** lines at `6639bbf`, the blob whose verdict is **void** (section 7) |
| Component pin | `spec/monitoring.spec` `sha256` `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, **127** lines, unchanged by the cut |
| Request | the release authority [spec/acpgen_and_monitor.spec](../../spec/acpgen_and_monitor.spec), `Version` `v2.3.0`, `Environment` **DEV**; the plan's sections 3, 4 and 10 |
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
re-pin, and the two verdicts re-issued at the blob that ships. **This landing,
`L4`, delivers the second verdict and the records that carry it**: the `itso`
re-read the clause set at `ce646b64` / 3298 and returned **GRANTED WITH
CONDITIONS** with five blocking conditions `C-2`…`C-6` (section 7), and this note
plus two rows of the release document and one supersession block in the aggregate
note say so in the carriers a reader opens.

**What it writes, and nothing else.**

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
| `L4` | **this landing** | the ITSO verdict at the shipped blob, and its record carriers: this note, the aggregate note's section 8 block, and the release document's two rows | `1430`, `OK (skipped=11)` |
| `L5` | **the next landing** | the corrections of fact and the design discharge: the closure note's per-landing table and the `DB-16`/`C-5` carriers, the as-built row, `docs/README.md`, `docs/design/review.md`, `docs/tasks/transcript-renderer.md` (`product_designer` review) | plan: `1431` |
| `L6` | **the landing after** | the release documentation: the `CHANGELOG.md` bullet, the withdrawal record of `spec/orchestrator_gui.spec`, the OD follow-up report and this note's final revision | plan: `1431` |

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

### 2.6 `L4` — the verdict, and these records (this landing)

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
record this landing replaces. **Test steps.** `./.venv/Scripts/python.exe -B -m
unittest tests.test_release_docs` and the four `grep -c` rows of section 4.
**Expected.** `Ran 19`, `OK`; `5364a72a` at least 3 times in the release
document, `did not move it` 0 times, `## ` still 10. **Limits.** a verdict binds a
blob: a later write under `spec/` voids it, and it approves no capability, no
Part B increment and no block code (section 6).

### 2.7 `L5` — the next landing: corrections of fact and the design discharge

**Not this landing, and named so the split is legible.** `L5` owns the closure
note's per-landing table (with the `DB-16` and `C-5` rows it owes), the as-built
row of `docs/design/as-built/transcript-renderer.md`, `docs/README.md`'s
description of the component, the design review sheet `docs/design/review.md`,
and the discharge of the renderer's pending `product_designer` verdict in
`docs/tasks/transcript-renderer.md`. Its gate is `AC-18`…`AC-22` and a
`product_designer` review; its corrections are additive, so no row a test counts
is replaced (`D-10`). Measured now, so the next landing starts from a value and
not from a memory: `grep -c 'DB-16' docs/releases/v2.3.0.md
docs/tasks/acpgen-v2.3.0-closure.md` → `0`, `0` (`AC-19`, condition `C-5`), and
`grep -n 'product_designer' docs/tasks/transcript-renderer.md` shows the
design verdict still open at `:22` and at `:303`, in the form
`` `product_designer` **pending** ``. The plan's `AC-22` pattern omits the
backticks around the id, so the plan's own command returns `0` on this file —
measured, and the reason `L5` must re-derive that expectation instead of
inheriting it. **`L5` landed and did exactly that:** the sheet now reads the
designer **approved at `2698d68`**, code `ASB-ACCEPT-RENDERER-MASK-01`, and the
same file's review paragraph names the widths the walk covered. Measured after
that edit: `grep -c 'product_designer` → `1` for the approved row and `0` for the
pending form.

### 2.8 `L6` — the landing after: the release documentation

**Not this landing.** `L6` owns the `CHANGELOG.md` bullet inserted at a text
anchor inside its own bullet and adding no heading (`D-25`), the withdrawal
record of `spec/orchestrator_gui.spec` with its text and its reason (`D-12`,
`Q1`/`Q4`, condition `C-2`), and the OD follow-up report marked *determine before
next run* (`D-23`). Its gate is `AC-24`…`AC-27`. Measured now:
`ls spec/orchestrator_gui.spec` still answers, so `C-2` is **open**, and the file
is another writer's path today.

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

Measured at this landing unless the row names another commit. The `R` column is
what reddens when the row stops being true.

### 4.1 The suite chain, landing by landing

| Landing | Commit | Discovery line | `R` |
| --- | --- | --- | --- |
| base | `922451b` | `Ran 1419`, `OK (skipped=11)` | any red module nobody named |
| `L1` | `9b8166e` | `Ran 1426` | a surface restored to plain `clip()` |
| `L1b` | `1649698` | `Ran 1428` | a floor left as a literal, or below `84.1.0` |
| `L2` | `7ff8e79` | `Ran 1430`, `FAILED (failures=1, skipped=11)`, the one failure named `test_the_authority_blob_is_the_pinned_blob` | a second failure, or a declared red that another landing contradicts |
| `L3` | `e24f168` | `Ran 1430`, `OK (skipped=11)` | a re-pin inside the write's own commit |
| `L4` | `b2168dd` (this landing) | `Ran 1430`, `OK (skipped=11)` — measured twice, `Ran 1430 tests in 58.087s` before the records were written and `Ran 1430 tests in 59.171s` after their last edit; the duration is machine-dependent and part of no claim | a documentation edit that reddens a test |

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

### 4.5 What this landing did **not** make green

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
| `D-12` | `spec/orchestrator_gui.spec` is **withdrawn from `spec/`**, its text and reason recorded | **open**: `L6` (`C-2`) |
| `D-13` | the at-rest residue of `BLK-RAW-UNMASKED` is a formal, time-bound risk acceptance with six fields, owner `itso`; no rule-8 reservation stands in for it | **open**: recorded in section 6, carried by `L5` (`C-5`) |
| `D-14` | the cut runs in its own worktree; a precondition, not a preference | **not obtained** — section 1.3(a) records the deviation and its consequence |
| `D-15` | the task note is `docs/tasks/acpgen-v2.3.0-release-cut.md`, one writer, the **seven** sections in order | held: this file, `documentalist`, seven `## ` sections |
| `D-16` | `AGENTS.md`'s end-of-run paragraph must say **eleven** profiles, not ten, and name `operator_delegate` | **open**, and not mine to write: measured `ls agents/*.md \| wc -l` → `11`, while `AGENTS.md:123` still reads "the ten `agents/` role profiles". `AGENTS.md` belongs to another run |
| `D-17` | withdrawn: the §12 numeral is not restated, both numerals are true at their commits | held: `L2` did not touch that sentence |
| `D-18` | no advisory closure rests on this pass; the record names the four advisories by identifier | held in the verdict (section 7) |
| `D-19` | the `achat` plan re-derives its counts and renumbers from `R-A-16`, `^### 11.` from 3 | **open by design**, that plan's obligation; nothing here schedules it |
| `D-20` | no `v1.x` increment row is added | held (`AC-10` → `11`) |
| `D-21` | each revision records, per cited finding, whether it was adopted, withdrawn or rejected | held by the plan's section 13; this note cites the ids it rests on |
| `D-22` | the mount finding is `DB-24`; `DB-02` is never reused | held here: this note would carry `DB-24` and never `DB-02` |
| `D-23` | operator decisions are dispatched in one batch to `operator_delegate`, carried by the OD follow-up report | held — section 5.2 |
| `D-24` | a landing editing a design-owner document names `product_designer` in its gate column | held for `L5`, which owns the discharge; this landing edits no design document |
| `D-25` | the `CHANGELOG.md` bullet is inserted at a text anchor inside its own bullet, never by ordinal or heading count, and adds no heading | `L6`'s; this landing adds no `CHANGELOG` line |
| `D-26` | every surface printing a stored line passes it through `redact_text`, and each carries its own asserted case | held (`AC-08`) |
| `D-27` | every measurement row names the commit it was taken at and is re-measured at the review head | held everywhere in this note; it is the reason section 1.3(a) is survivable at all |

### 5.2 The OD follow-up report

The three operator decisions and the two authorisation questions of the cut were
answered in one delegated batch, and the report that carries them is
[the plan](../plans/acpgen-v2.3.0-release-cut-plan.md) section 9, *OD follow-up
report — determine before next run*: `Q1` (`OD-RC-1`) withdraw
`spec/orchestrator_gui.spec`; `Q2` (`OD-RC-2`) re-issue `SE-2` at the same
ceiling; `Q3` (`OD-RC-3`) a formal six-field risk acceptance for the at-rest
residue; `Q4` authorise the removal of the committed foreign spec; `Q5`
authorise one-batch delegation of the next cycle's decisions. Every one carried an
endorsed recommended option, so none went back to the operator. Their landing
effect: `Q2` is **delivered** at `L2` and measured in section 4.3; `Q1`, `Q3` and
`Q4` are **open** at this landing, owned by `L6` (`C-2`) and `L5` (`C-5`); `Q5` is
a standing channel decision that needs no landing of its own. No required role was
unavailable during the cut: ten review seats delivered and the delegate answered
all five questions.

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
- **`D-16` is open and belongs to another run**: `AGENTS.md:123` still says "the
  ten `agents/` role profiles" while `ls agents/*.md | wc -l` → `11`. Recorded,
  not edited.
- **The release document's history is history.** Its section 6 still records the
  verdict issued at `ef668c20` / 3237, and this landing adds the lead-in that
  marks that verdict **void** without deleting the record of what was decided
  then. The two superseded pins stay named; the shipped pair is `ce646b64` / 3298
  at `7ff8e79`.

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
