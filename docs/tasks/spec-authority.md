# The authority switch — one spec path, one reader, one `Version` row (T1a)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T1a` (plan §4.2). Decisions applied: **OD-1 = B** (repoint the
readers and amend the frozen seam clause) and **Q2 = A** (`spec/acpgen.spec` is
deleted). Authority after this task:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec).

**Two commits, one unpushed window.** Commit 1 switches the reader, amends the
two specification clauses, repoints the three path constants, rewrites the two
operator messages, documents the authority and seeds the test module. Commit 2
retires `spec/acpgen.spec` and enables the uniqueness assertion. Neither commit
is meaningful alone, and the reason is recorded in section 5.

Host for every measurement: win64, CPython 3.14.7 (MSC v.1944 64-bit,
Windows-11-10.0.26300-SP0). `git` plumbing measurements are host-independent.

## 1. The blob pin, before and after

| Point | `git rev-parse HEAD` | Authority lines | Authority sha256 |
| --- | --- | --- | --- |
| before this task (working tree clean) | `e26062a` | 2667 | `c688a1b47b83423084f5d1f83bd7bef19664e8449404911e7b6a4839b1badcff` |
| after commit 1 | the commit the Lead creates | 2675 | `247734afdf30bbf4bb1b39f750d8febf0e3e7bb134da65528c8e08a3e38cebe3` |
| after commit 2 | the commit the Lead creates | 2675 | `247734afdf30bbf4bb1b39f750d8febf0e3e7bb134da65528c8e08a3e38cebe3` |

Commit 2 deletes a file next to the authority and does not touch the authority, so
the blob is identical at both points: the write of commit 1 is the only
specification write `T1a` makes. Measured with `sha256sum` and `wc -l` on
`spec/acpgen_and_monitor.spec` in the working tree, and with
`git show HEAD:spec/acpgen_and_monitor.spec` piped through the same two commands
before the edit.

**This voids the ITSO verdict** for the security clause set until the set is
re-reviewed at `authority@247734af`. The standing rule and the re-pin procedure
are in [AGENTS.md](../../AGENTS.md), "Specification custodianship and the blob
pin"; the record of the withheld set is
[docs/tasks/plan-hygiene.md](plan-hygiene.md) sections 7 and 8.

## 2. The three path constants

Three, not two (Q2 = A). Ordinary.

| Constant | Module or test | Before | After |
| --- | --- | --- | --- |
| `AUTHORITY_SPEC_PATH` (**new**) | `orchestration/delivery.py` | no constant; the path was the literal `"spec" / "acpgen.spec"` inside `spec_release` | `Path("spec") / "acpgen_and_monitor.spec"` |
| `SPEC_PATH` | `tests/test_orchestration_delivery.py` | `REPO_ROOT / "spec" / "acpgen.spec"` | `REPO_ROOT / "spec" / "acpgen_and_monitor.spec"` |
| `SPEC_PATH` | `tests/test_acpgen_packaging.py` | `REPO_ROOT / "spec" / "acpgen.spec"` | `REPO_ROOT / "spec" / "acpgen_and_monitor.spec"` |

The module carries the path **once**. `SPEC_VERSION_RE` is byte-identical: the
diff of `orchestration/delivery.py` is `9 4` by numstat and touches only the new
constant, the `spec_release` docstring and its path operand. The new constant is
defined immediately below `SPEC_VERSION_RE` with a two-line comment naming the
authority and §20 V4.

## 3. What commit 1 changes

| File | Change |
| --- | --- |
| `orchestration/delivery.py` | `AUTHORITY_SPEC_PATH` added; `spec_release()`'s docstring names the authority and the constant; its path operand is `Path(workspace) / AUTHORITY_SPEC_PATH`. Nothing else (numstat `9 4`) |
| `orchestration/__main__.py` | the two operator messages that named `spec/acpgen.spec`: the `deliver --release` help text now reads "the version is read from the release authority's Version row (delivery.spec_release), never passed as an argument", and the refusal reads `delivery: no Version found in the release authority header; skipping release` (numstat `3 3`) |
| `spec/acpgen_and_monitor.spec` | Part A §11.1 and Part B §20.1 V4 amended, below |
| `tests/test_acpgen_packaging.py` | the `SPEC_PATH` constant and the `_first_version_row` failure message. Its `__version__` assertion still reads the file text of the authority, and its component-row cardinality assertion still sees exactly **2** rows (the authority has two `Component version` rows and no third) |
| `tests/test_orchestration_delivery.py` | the `SPEC_PATH` constant, **exactly 1 insertion and 1 deletion**, assertion block byte-identical |
| `tests/test_spec_authority.py` | new: resolution, `None` verdicts and the planted-violation meta test; the uniqueness assertion is seeded here and skips itself until commit 2 |
| `docs/README.md` | the table row now names the authority plus `spec/monitoring.spec`; new section "Specification authority" (one authority, one path constant, the uniqueness control, the blob pin, the retired file with its recovery pins) and new subsection "Correction notice for a retired path" |
| this note | the record |

**Part A §11.1, amended clause.** The `--release` sentence now reads: the version
is always read from the `Version` row of the release authority,
`spec/acpgen_and_monitor.spec` (§20 V1), through `delivery.spec_release()`, which
names that file once by its module constant `AUTHORITY_SPEC_PATH`, while
`SPEC_VERSION_RE` stays frozen (§20 V4). The auto-delivery fallback sentence now
names "the release authority's `Version` row" instead of the retired header.

**Part B §20.1 V4, amended clause.** The frozen seam keeps its **mechanism** —
`SPEC_VERSION_RE` keeps its pattern byte for byte, and `spec_release()` keeps its
verdicts (first matching row wins; a missing file returns `None`; a file without a
matching row makes `deliver` refuse) — and the file it opens is named **once**, by
`AUTHORITY_SPEC_PATH`, whose value is `spec/acpgen_and_monitor.spec`. A change of
authority is one edit to that constant: never a second path literal in the
module, never a change to the pattern. Both amended blocks stay inside 80 columns;
the two 81-column lines that remain in §20.1 are pre-existing.

## 4. What commit 2 changes

| File | Change |
| --- | --- |
| `spec/acpgen.spec` | deleted. The removal is a plain file deletion in the working tree, so the index still lists the path until the Lead stages it; no `git rm`, no `git add` and no other git write was run by this task |
| `tests/test_spec_authority.py` | the `@unittest.skip(...)` decorator on `test_exactly_one_file_under_spec_carries_a_version_row` is removed, which enables the uniqueness assertion |

## 5. The unpushed window, stated once

`delivery.py` reads one path. If commit 2 landed **without** commit 1, the reader
would still point at `spec/acpgen.spec` — the file commit 2 deletes — so
`spec_release()` would return `None` and `deliver --release` would refuse on every
run. If commit 1 landed **without** commit 2, the reader would be correct while
`spec/` still carried two files with a `Version` row, which is the state the
uniqueness assertion exists to forbid. That is why both land in one window, in
that order, and why the tree between them is never published.

## 6. Checks, and what they returned

| Check | Command | Result |
| --- | --- | --- |
| the reader resolves the authority | `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` from the repository root | `v2.3.0`; the resolved path asserted separately: `delivery.AUTHORITY_SPEC_PATH` → `spec\acpgen_and_monitor.spec`, resolved to `C:\DEV\AcpGenerator\spec\acpgen_and_monitor.spec`, and `test_spec_authority` asserts the constant, the resolution and the decoy case |
| one carrier under `spec/` | `grep -rl '^| *Version' spec/` | exactly one match: `spec/acpgen_and_monitor.spec` — the file `delivery.spec_release` resolves. A `Component version` header does not match the pattern |
| the retired file is gone | `test -e spec/acpgen.spec` | exit 1 |
| the tracked set after the deletion is committed | `git ls-files spec/` | **4 paths while the deletion is unstaged** (`spec/acpgen.spec` is still in the index), `git ls-files --deleted spec/` → `spec/acpgen.spec`, and **3 paths once the deletion is staged**: `spec/achat-web-cli.spec`, `spec/acpgen_and_monitor.spec`, `spec/monitoring.spec` |
| the targeted modules | `cd tests && ../.venv/Scripts/python.exe -B -m unittest -v test_spec_authority test_acpgen_packaging test_orchestration_delivery` | `Ran 56 tests`, `OK` (before commit 2: `OK (skipped=1)`, the skip being the uniqueness assertion) |
| the two operator messages | `grep -n spec/acpgen.spec orchestration/__main__.py` | no match; `python -B -m orchestration deliver --help` prints the new help text |
| the delivery test's diff arithmetic | `git diff --numstat tests/test_orchestration_delivery.py` | `1 1` |
| the specification diff arithmetic | `git diff --numstat spec/acpgen_and_monitor.spec` | `18 10` |

`test_orchestration_delivery.py` has no path bootstrap of its own, so it imports
`orchestration` only after a module that adds the repository root to `sys.path`
has been imported; the command above lists `test_spec_authority` first for that
reason. That is pre-existing suite behaviour, not a property of this task.

## 7. Known limits

- **The full suite was not re-run here.** The phase boundary belongs to the
  Project Lead; the targeted modules above are this task's evidence, and the
  acceptance baseline is `963 tests, OK (skipped=12)` on win64 CPython 3.14.7,
  `claimed by tester` (plan §1.1). Commit 2's tree has no extra skip: the
  uniqueness assertion is enabled, not skipped.
- **Retired-path citations remain outside this task's files.** `docs/monitoring.md`,
  `docs/orchestration.md`, `README.md`, `docs/team-workflow.md` (two sites),
  `acpgen/*.py` and `orchestration/*.py` docstrings, and two `tests/` module
  docstrings still name `spec/acpgen.spec`. They are `T9`'s and `T4`'s per plan
  §3 and §5.1; the convention that governs their correction is in
  [docs/README.md](../README.md), "Correction notice for a retired path".
- **No changelog entry.** `CHANGELOG.md` is `T9`'s single-writer file; the
  `Removed` entry for the retired specification is `T9`'s to write (plan §3, §5.1).
- **The tombstone names a state one commit ahead of the file that describes it.**
  `docs/README.md` describes `spec/acpgen.spec` as retired inside commit 1, where
  the file still exists until commit 2 lands in the same window. The alternative —
  a second edit to the same paragraph in commit 2 — would make one page part of
  two staged commits, and the window is never published.
- **No security approval is implied.** The amendment touches §11.1 and §20.1 V4,
  neither of which is a security clause; the ITSO verdict stays withheld, and the
  blob changed, so the re-pin rule in section 1 applies to every later task.
- **`spec/monitoring.spec` was not touched.** Its `Component version` header keeps
  `SPEC_VERSION_RE` at one match across `spec/`.
