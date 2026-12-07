# The agreement test — the component version in three declarations (T1b-3)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T1b-3` (plan §3 row `T1b-3`, acceptance checks §4.7, condition
`C11` in §4.3, host scope §4.0). Test module:
[tests/test_orchestration_component_version.py](../../tests/test_orchestration_component_version.py).
Authority: [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec).

**Hosts.** Every Python row below is win64 CPython 3.14.7
(`.venv/Scripts/python.exe`, `MSC v.1944 64-bit`, Windows 11 on WSL2), `unittest`
run from `/mnt/c/DEV/AcpGenerator/tests` and the preview script run from the
repository root. Every `git`, `sha256sum`, `wc -l` and `grep` row is WSL2 on the
same worktree. Each numeral carries the command that produced it; a figure I did
not measure is marked as such.

## 1. The pin, and the files

The blob this test is valid at, recorded because the test reads the authority's
two places and a write under `spec/` moves both:

| Point | `git rev-parse HEAD` | Authority lines | Authority sha256 |
| --- | --- | --- | --- |
| this landing (no commit run; the Lead commits) | `fc5fc24d5f31a782ffae722ceb0b66cde07693c4` | 3074 | `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376` |

Commands: `git rev-parse HEAD`; `wc -l spec/acpgen_and_monitor.spec`;
`sha256sum spec/acpgen_and_monitor.spec`. **No file under `spec/` is written by
this task**, so there is no re-pin and no ITSO re-review trigger here; the pin is
recorded because the values the test reads belong to that blob.

| File | Written by this task | Lines | sha256 |
| --- | --- | --- | --- |
| `tests/test_orchestration_component_version.py` | yes, new | 827 | `95fb73d4c258208861e79a9dfdd176ba614ac79563ca59b43d00482427f604ab` |
| `docs/tasks/component-version-agreement.md` (this note) | yes, new | — | — |
| `build/previews/T1b-3/red_check.py` | yes, new, **git-ignored** (`/build/` in `.gitignore`) | 197 | `192b503e9ecbb3f29f2ef2f8af7e9a3c2c924ad3310cdfa774a69bc0878e6242` |

Read, never written: `orchestration/__init__.py` (3 lines,
`514325a273eae013350d9456318fc7c4b5219352256a524fab1572031f7238fe`, one
`__version__` literal and nothing else).

`git status --porcelain=v1` at the time of writing lists my two files plus
`tests/test_spec_blob_pin.py` and `docs/tasks/spec-blob-pin.md`, which belong to
the other live writer on this branch. **Neither is opened for editing here**, and
§8 explains the one place their presence changes a numeral I report.

## 2. The three declarations

| # | Declaration | Where | Value at this blob | Measured by |
| --- | --- | --- | --- | --- |
| 1 | Part A `Component version` cell, first token | line 58, row `\| Component version \| 1.15.0 (Part A; independent) \|` | `1.15.0` | `grep -n "^\| Component version" spec/acpgen_and_monitor.spec` |
| 2 | §16.12 embedded literal | heading at line 1671, literal on line 1678 | `1.15.0` | `grep -n "^### 16.12" spec/acpgen_and_monitor.spec`, `grep -n '__version__ = "' spec/acpgen_and_monitor.spec` |
| 3 | `orchestration/__init__.py` module-level `__version__` | line 3 | `1.15.0` | `grep -n '__version__ = "' orchestration/__init__.py` |

The Part B row on line 1900 (`2.3.0 (Part B; derived from the release version,
§20 V1)`) is a **fourth** declaration and deliberately **not** one of the three
compared here; §7 item 1 says who asserts that pair.

**Why the second locator is heading-scoped, measured:**
`grep -n '__version__ = "' spec/acpgen_and_monitor.spec` returns **two** lines —
1678 (the console package, inside §16.12) and 2751 (§20 V3, `acpgen`'s own
literal). A whole-file search for the assignment shape therefore has two
candidate values in this file, and first-match would be right only by layout.
The locator reads the block the §16.12 heading opens and nothing else, and the
control in §5 keeps that honest.

## 3. The derivation rule the authority states

Quoted from the Part A version-history note (the sentence `T1b-2` landed, cited
here by heading, not by line):

> The value is **derived, not chosen**: the component is the **highest delivered
> capability amendment id** of §13, id-ordered and not delivery-ordered, and it
> excludes the governance amendment `v1.14` and the structural extraction
> `v1.16`/`S1-21`, because neither adds a component capability.

**This test does not re-derive that rule and cannot.** §13's register of
amendment identifiers is prose: its rows state delivery in sentences, not in a
machine-readable field, so "highest delivered capability id" has no predicate to
assert. What is asserted here is the *agreement* of the three declarations and
the uniqueness of each locator; the numeral's warrant under the rule above is
reviewed by `spec_specialist` and `team_lead`, and the landing that moved it is
`T1b-2`. §6 states this limit as the note's honest one.

## 4. How each declaration is read

`disagreements(spec_text, module_text) -> list[str]` is the comparison: three
readers, then every pair that differs contributes one finding naming both
declarations and both values. An empty list is agreement, and agreement is
reachable **only** when every locator resolved uniquely — a locator that refuses
returns a finding of its own, so a text with a missing anchor can never read as
agreement.

- **Part A cell.** Rows whose line begins `| Component version |`; the count must
  stay **2** (`ROW_CARDINALITY`); exactly one row must carry `(Part A` and
  exactly one `(Part B`, and the `(Part B` row must not carry `(Part A`. The
  annotated row must also sit inside the block the `## Part A` heading opens,
  closed by the next heading of the same or a higher level — the part's preamble,
  measured at lines 53–216, which is where its header table is. Only then is the
  cell's first token read. The plan's phrase "the row annotating `(Part A`, so
  the cardinality of 2 stays asserted" is implemented literally: annotation picks
  the row, cardinality guards the pick.
- **§16.12 literal.** The heading is matched by its section number at the start
  of a heading line; exactly one heading may match; the block runs to the next
  heading of the same or a higher level; exactly one `__version__ = "<literal>"`
  shape may appear inside it. Both cardinalities are findings, never first-match
  resolutions.
- **Module literal.** `ast.parse`, module-level `Assign` or `AnnAssign` targeting
  `__version__`, exactly one, value a string constant. A comment, a docstring or
  a prose sentence carrying the assignment shape is invisible because the text is
  parsed; an implicitly concatenated literal (`"1" ".15.0"`) is joined by the
  parser before it is read. The package is never imported.

## 5. The four controls the plan requires, the extra one, and their measured red results

Four planted-violation meta tests over `tempfile` copies: one declaration moved at
a time, and a fourth whose two shapes must redden on **locator cardinality** — the
plan's "a duplicated heading **or** second `Component version` row", implemented
as two tests so each red is attributable to one shape. One further locator
control is mine, not the plan's, and exists because the plan's fourth exercises
the §16.12 heading and leaves the row's *part block* unproven; §8 item 4 declares
it.

Each control asserts the finding text, not merely that the list is non-empty, so
a red for the wrong reason fails the control itself.

| Control | Plant | Findings |
| --- | --- | --- |
| 1 — cell bumped alone | the Part A cell's first token replaced in the copy | 2 |
| 2 — module bumped alone | `orchestration/__init__.py`'s literal (the spec left alone) | 2 |
| 3 — §16.12 left alone | the embedded literal only | 2 |
| 4a — heading duplicated | the `### 16.12` heading line repeated | 1 |
| 4b — second `Component version` row | a copy of the Part A row appended, **same numeral** | 2 |
| 5 — row moved out of its part block | the Part A row moved to the end of the file, numeral unchanged, row count and annotations intact | 1 |

The exact red text of each control, as `disagreements` returned it (measured on
win64 CPython 3.14.7; the bumped value is the computed one, quoted here as it
appeared):

```text
1  Part A `Component version` cell reads '2.15.0' but section 16.12 embedded literal reads '1.15.0'
   Part A `Component version` cell reads '2.15.0' but orchestration/__init__.py `__version__` reads '1.15.0'

2  Part A `Component version` cell reads '1.15.0' but orchestration/__init__.py `__version__` reads '2.15.0'
   section 16.12 embedded literal reads '1.15.0' but orchestration/__init__.py `__version__` reads '2.15.0'

3  Part A `Component version` cell reads '1.15.0' but section 16.12 embedded literal reads '2.15.0'
   section 16.12 embedded literal reads '2.15.0' but orchestration/__init__.py `__version__` reads '1.15.0'

4a section 16.12 embedded literal: expected exactly one heading for section 16.12, found 2 at lines [1671, 1672]

4b Part A `Component version` cell: expected 2 `Component version` rows in the authority, found 3 at lines [58, 1900, 3076]
   Part A `Component version` cell: expected exactly one `Component version` row annotated `(Part A`, found 2 at lines [58, 3076]

5  Part A `Component version` cell: expected exactly one `Component version` row inside the
   block Part A's heading opens (lines 53-216), found 0 at lines []
```

Control 5's message is one line in the run; it is wrapped here only to fit.

The bumped numeral is **computed** (`bumped()` increments the head of the value it
reads), so no control carries a version literal of its own. Controls 4b and 5
plant a *value-identical* defect on purpose: a first-match locator would return
the correct numeral and stay green, which is exactly what these two forbid.

**The same measurement one level up**, so the *test* and not only the function is
measured red: `build/previews/T1b-3/red_check.py` copies `spec/`,
`orchestration/` and the test module into a temporary root, plants one state,
and runs the module there. Measured on win64 CPython 3.14.7, command
`.venv/Scripts/python.exe build/previews/T1b-3/red_check.py`:

| State | whole module | `AgreementTests.test_the_three_sources_agree_in_this_tree` |
| --- | --- | --- |
| baseline | `Ran 20 tests` — OK | OK |
| cell bumped alone | `Ran 20 tests` — FAILED (failures=8) | FAILED (failures=1) |
| module bumped alone | `Ran 20 tests` — FAILED (failures=8) | FAILED (failures=1) |
| §16.12 left alone | `Ran 20 tests` — FAILED (failures=8) | FAILED (failures=1) |
| heading duplicated | `Ran 20 tests` — FAILED (failures=10) | FAILED (failures=1) |
| second row planted | `Ran 20 tests` — FAILED (failures=12) | FAILED (failures=1) |
| row moved out of its block | `Ran 20 tests` — FAILED (failures=11) | FAILED (failures=1) |

The whole-module failure counts exceed one because the other controls in the same
module assert the baseline agreement too, and a planted tree breaks that
precondition as well; the single-test column is the measurement that matters, and
it is red in every planted state and green only at the baseline.

## 6. The self-scan the plan requires, and its two positive controls

`T1b-3` may not become a fourth declaration and may not become a derivation.
Both prohibitions are predicates over this file's own source, each with a control
that must redden.

- **No version numeral.** Two stages: every contiguous numeral in the text, and
  every numeral carried by a string constant of the parsed module. A numeral
  split across adjacent literals is invisible to the text stage — the parser has
  already joined it — which is why the second stage exists. Measured: the real
  source yields `[]` from both stages; a temp copy carrying a contiguous plant
  yields the planted numeral from both; a temp copy carrying the split plant
  yields `[]` from the text stage and the planted numeral from the parsed stage.
  The self-scan forbids the numeral in this file's comments and docstrings too,
  so a fix for a bump is the cell, the §16.12 literal and the module — never the
  test.
- **No release reader, no release token.** Four shapes are scanned: a bare name,
  an attribute, an imported name, and a string constant (the constant shape is
  what catches `getattr(module, "<reader>")`). A separate predicate refuses an
  import of the release reader's module at all, which is **stricter than the
  plan's two prohibitions** and deliberate: importing the module for any reason
  would leave the derivation one call away. Measured: the real source yields `[]`
  from both predicates and imports nothing from `orchestration`; a temp copy
  carrying `from orchestration import delivery` plus `delivery.<reader>(ROOT)`
  reddens both; a temp copy carrying two `getattr` calls on the literals reddens
  the name/token stage.

Both forbidden identifiers are **assembled from parts** in this file
(`"spec" + "_release"`, `"RELEASE" + "_TOKEN"`), so the guard carries neither
token and can scan its own source without an exemption — the same discipline the
numeral scan imposes.

## 7. Coverage, and what it does not cover

Asserted here: the three declarations agree at this blob; the row cardinality is
2 with one carrier per annotation; each row sits in its own part's block; the
§16.12 block holds exactly one literal; an earlier decoy with the same assignment
shape is ignored; a commented decoy is ignored by the module reader; an
implicitly concatenated literal is read correctly; each of the three declarations
moving alone reddens; a duplicated heading, a duplicated row and a row moved out
of its block each redden on the locator, not on a value; the module carries no
numeral and reaches no release reader.

Not covered, declared:

1. **The Part B pair.** `acpgen/__init__.py`'s literal against §20 V3 and the
   release row belongs to `tests/test_acpgen_packaging.py`, which asserts
   `acpgen.__version__` against the first `Version` row and that exactly one row
   of the authority matches `SPEC_VERSION_RE` (`Ran 39 tests` — OK at this
   commit). Its `test_component_version_rows_are_not_release_rows` also pins the
   row count at 2 from the other angle: mine adds that the two rows are
   *distinguishable* by annotation, which is what makes the locator unambiguous.
   Two angles on one hazard is intended.
2. **§16.12's own test bullet** — that `python -m orchestration --version` prints
   the value and that the About text builder is pure — is not asserted by this
   module, and no committed module asserts it today: `grep -rn "orchestration
   --version" tests/` → 0 matches, while the `--version` assertions in
   `tests/test_acpgen_packaging.py` are the `acpgen` console's. §12 of the
   authority records this as part of `NT-PARTA-SUITE`; this landing does not
   close it and does not claim a Part A suite.
3. **The numeral's correctness.** See §8 item 1.

## 8. The honest limits, and what the Lead must know

1. **This asserts agreement, not correctness.** If the cell, §16.12 and
   `orchestration/__init__.py` all move together to a numeral the derivation rule
   of §3 forbids, this test stays green; if all three stay where they are while
   §13's register gains a delivered capability amendment, it also stays green.
   The first is caught only by review of the numeral against §13; the second —
   a *missing* bump — would need a machine-readable register of amendment ids,
   which §13 is not. The reopen trigger is a delivered capability amendment
   landing in §13: at that moment the numeral must move, and only review enforces
   it.
2. **The fourth-declaration limit is a discipline, not a proof.** The numeral
   scans stop a literal in *this* file; they cannot stop the same value being
   typed (correctly or not) into a note, a plan or another test.
3. **No git write, no `spec/` write.** Both files are untracked and the Lead
   commits. `build/previews/T1b-3/red_check.py` is git-ignored by `/build/`: it is
   evidence for this note, not part of the delivered change. The delivered,
   committed evidence is the six planted controls inside the test module; a
   reader can still reproduce the two-level table of §5 because every plant it
   uses is the plant a control already contains.
4. **One planted control is mine, and one splits a plan item.** The plan asks for
   four, and 1–3 above are the first three. Its fourth ("a duplicated heading or
   second `Component version` row") is rows 4a and 4b, split so a failure says
   which shape broke. Row 5 is not in the plan and exists because the plan's
   fourth never leaves the §16.12 heading: without row 5 nothing would prove the
   Part A row is read from the block its own part heading opens, and a row that
   drifted into another part's text would be accepted. Drop row 5 and that
   property goes unasserted.
5. **A renamed section heading reddens as cardinality, not as a value.** If
   §16.12 is ever renumbered, `AgreementTests` fails with
   `expected exactly one heading for section 16.12, found 0`, which is a
   re-anchor task, not a version disagreement. That is intentional: a silent
   zero-match would otherwise read as agreement.
6. **The suite count I can state.** `support.collection.collected_items()` — the
   unittest loader, no execution — reports **1315** items in this tree: **20**
   from my new module, **24** from the other writer's untracked
   `tests/test_spec_blob_pin.py` (`grep -c "def test_" tests/test_spec_blob_pin.py`
   → 24), and 1271, the run count the brief reports at `fc5fc24`. I did **not**
   run the full suite, per the assignment; the totals in §9 are per-module runs.

## 9. Verification evidence

Commands run from `/mnt/c/DEV/AcpGenerator/tests` with
`../.venv/Scripts/python.exe`, win64 CPython 3.14.7:

| Command | Result |
| --- | --- |
| `-m unittest test_orchestration_component_version` | `Ran 20 tests in 0.110s` — OK |
| `-m unittest test_acpgen_packaging` | `Ran 39 tests in 1.895s` — OK |
| `-m unittest test_suite_size` | `Ran 6 tests in 24.796s` — OK |
| `-m unittest test_spec_authority` | `Ran 6 tests in 0.038s` — OK |
| `-m unittest test_spec_truthup` | `Ran 42 tests in 0.065s` — OK |
| `-m unittest test_static_scans` | `Ran 12 tests in 1.186s` — OK |
| `-m unittest test_acpgen_odt` | `Ran 57 tests in 1.548s` — OK |
| `-m unittest test_acpgen_selection` | `Ran 49 tests in 0.297s` — OK |
| `-m unittest test_design_asbuilt` | `Ran 23 tests in 0.046s` — OK |
| `-m unittest test_orchestration_sandbox` | `Ran 30 tests in 0.464s` — OK |
| `-m unittest test_runner_parity` | `Ran 2 tests in 0.646s` — OK |

The affected set was chosen by what reads the new file from disk:
`tests/test_suite_size.py` (collection integrity: expected set = collected set,
so a new module must be discovered and must execute at least one item),
`tests/test_acpgen_packaging.py` (walks **every** test module's AST for a
`spec_release()`-against-`__version__` comparison, which is `V5`'s prohibition, so
it reads this file), `tests/test_spec_authority.py` and `tests/test_spec_truthup.py`
(the two modules that read the same authority), and the five modules that enumerate
`tests/` paths. Green in every one.

The baseline of §5 and each planted red were measured on win64 CPython 3.14.7
through the preview script; the same table is what the note claims and nothing in
it was inferred.
