# B-L1a — metadata snapshot, fixture discovery, `select`, `acp_model.yaml` round-trip

| Key | Value |
| --- | --- |
| Task | `B-L1a` of [the rebuild plan](../plans/acpgen-rebuild-plan.md) §3 (wave 3) |
| Owner | developer |
| Branch | `task/B-L1a` |
| Scope | Offline only: no Oracle connection, no credentials, no network |
| Request | `spec/acpgen.spec`, Part B §6, §6.1, §7, §8, §10.2, §15.1, §15.2, §5.1, §5.2 |

## User-visible outcome

- **A versioned metadata snapshot.** `acpgen discover --conn <path> --schema <name>`
  writes `metadata/<schema>.json`: the views *and* tables of the source schema,
  each with `kind` (`VIEW`/`TABLE`), comments, columns, constraints, unique
  indexes, `row_count` and `lineage`. The document has a `snapshot_version`, a
  stable order (objects by `(kind, name)`, columns by position, constraints and
  unique indexes by name) and a deterministic byte form, so it reviews and diffs
  like source code. A malformed snapshot is refused with a coded `SNAPSHOT_*`
  error instead of being half-read.
- **`discover` fails closed.** `--conn` is containment-checked before the file is
  opened: an absolute path, a drive-relative path (`C:x`), a UNC path
  (`\\server\share`) or any `..` escape exits 1 with `Error: ...` and touches
  nothing. A missing credentials file prints `Error: conn.yaml is missing.`
- **`acpgen select` writes the selection.** `--file selection.yaml` (an
  `include`/`exclude` list of glob patterns) and `--kind view|table|all` narrow
  what is selected and print a fixed-width table:

  ```
  name                        columns  rows      status
  PRODUCT                     6        -         new
  CUSTOMER_V                  8        1200      new
  ORDER_LINE_V                9        48321     new
  3 object listed, 2 selected, 3 new, 0 changed.
  ```

  The status words are exactly `new`, `already-modelled` and `changed`; `-` means
  an unknown row count; an empty listing prints `No object to select.`; the
  summary is always the last line. The choice is persisted as
  `tables[].selected` in `acp_model.yaml` **without disturbing the hand-written
  parts**: comments, quoting and the order of the file survive an edit.
- **`--interactive` never hangs a script.** Without a terminal it prints one
  `Error: ` line, exits 1 and reads **zero** bytes from stdin.
- **`acp_model.yaml` has a structural model.** Hubs, links, satellites (with the
  four types of §8), multi-active sub-sequences, PITs and bridges load into
  dataclasses with a default for every field, and the structural rules of §8 are
  enforced with coded `MODEL_*` errors (unknown satellite type, a satellite whose
  parent names no hub or link of its table, duplicate object names).

## How to try it (preview P2a)

Everything below runs at the repository root of the task worktree. `metadata/`,
`out/`, `build/` and `acpgen.log` are git-ignored.

### 1. A selection on the committed synthetic snapshot

```bash
mkdir -p metadata
cp tests/fixtures/metadata/CDC_VIEW.json metadata/
printf 'include:\n  - CUSTOMER_V\n  - "ORDER_*"\nexclude:\n  - "*_TMP_V"\n' > selection.yaml
./.venv/Scripts/acpgen.exe select --file selection.yaml
```

Observed:

```
name                        columns  rows      status
PRODUCT                     6        -         new
CUSTOMER_V                  8        1200      new
ORDER_LINE_V                9        48321     new
3 object listed, 2 selected, 3 new, 0 changed.
```

`acp_model.yaml` now holds the defaults of §8 and:

```yaml
tables:
  - name: CUSTOMER_V
    selected: true
    origin: suggested
    hubs: []
    links: []
    satellites: []
  - name: ORDER_LINE_V
    selected: true
    origin: suggested
    hubs: []
    links: []
    satellites: []
pits: []
bridges: []
```

### 2. Re-run it: the report and the kind filter

```bash
./.venv/Scripts/acpgen.exe select --kind table
```

Observed:

```
name                        columns  rows      status
PRODUCT                     6        -         new
1 object listed, 0 selected, 1 new, 0 changed.
```

A second `select --file` run reports `already-modelled` for the objects it wrote:

```bash
./.venv/Scripts/acpgen.exe select --file selection.yaml
```

Observed:

```
name                        columns  rows      status
PRODUCT                     6        -         new
CUSTOMER_V                  8        1200      already-modelled
ORDER_LINE_V                9        48321     already-modelled
3 object listed, 2 selected, 1 new, 0 changed.
```

### 3. Comments and order survive (hand-edited file)

```bash
cp tests/fixtures/models/acp_model.yaml acp_model.yaml
printf 'include:\n  - CUSTOMER_V\nexclude: []\n' > selection.yaml
./.venv/Scripts/acpgen.exe select --file selection.yaml
grep -n 'order-line view comes first' acp_model.yaml
grep -n 'name: ORDER_LINE_V\|name: CUSTOMER_V\|selected:' acp_model.yaml | head
```

Observed:

```
name                        columns  rows      status
PRODUCT                     6        -         new
CUSTOMER_V                  8        1200      already-modelled
ORDER_LINE_V                9        48321     already-modelled
3 object listed, 1 selected, 1 new, 0 changed.
24:  # The order-line view comes first on purpose: a writer must never re-sort it.
25:  - name: ORDER_LINE_V
26:    selected: false
45:  - name: CUSTOMER_V
46:    selected: true
```

The comment is still on its line, `ORDER_LINE_V` is still the first table, and
only the two `selected:` values changed (`false`, then `true`).

### 4. The refusals

```bash
./.venv/Scripts/acpgen.exe select --interactive < /dev/null ; echo "[exit $?]"
./.venv/Scripts/acpgen.exe discover --conn ../conn.yaml --schema CDC_VIEW ; echo "[exit $?]"
./.venv/Scripts/acpgen.exe discover --conn conn.yaml --schema CDC_VIEW ; echo "[exit $?]"
```

Observed (stderr):

```
Error: this command needs a terminal; run it without --interactive
[exit 1]
Error: the path escapes the workspace
[exit 1]
Error: conn.yaml is missing.
[exit 1]
```

### 5. Re-run discovery and compare the bytes (§15.1, offline)

The frozen parser of L0 has **no** fixture option (and PD-1 forbids adding one),
so the offline source is reached through the documented in-process seam
`run_discover(args, source=FixtureSource(path))`. Write this script to
`build/p2a/discover_fixture.py`:

```python
import argparse, pathlib
from acpgen import discovery, log

args = argparse.Namespace(
    command="discover", conn="conn.yaml", schema="CDC_VIEW", profile=False, verbose=False
)
for run in (1, 2):
    code = discovery.run_discover(
        args,
        source=discovery.FixtureSource("tests/fixtures/metadata/raw_dict.json"),
        workspace_root=pathlib.Path("."),
        log_path=pathlib.Path("acpgen.log"),
    )
    print(f"run {run}: exit {code}")
log.reset()
```

```bash
./.venv/Scripts/python.exe -B build/p2a/discover_fixture.py
cmp metadata/CDC_VIEW.json tests/fixtures/metadata/CDC_VIEW.json && echo "identical"
```

Observed:

```
schema CDC_VIEW: 2 view, 1 table, 23 columns -> metadata/CDC_VIEW.json
run 1: exit 0
schema CDC_VIEW: 2 view, 1 table, 23 columns -> metadata/CDC_VIEW.json
run 2: exit 0
identical
```

Both runs write 6820 bytes and are byte-identical to the committed fixture.
With `verbose=True` the same call also writes the source identity to stderr and
nothing else:

```
DEBUG discover source: fixture raw_dict.json
DEBUG discover schema: CDC_VIEW
```

Clean up the walkthrough: `rm -rf metadata acp_model.yaml selection.yaml acpgen.log build/p2a`.

## What was built

| File | Content |
| --- | --- |
| `acpgen/snapshot.py` | `SNAPSHOT_VERSION`, `Column`, `Constraint`, `UniqueIndex`, `Lineage`, `SnapshotObject`, `Snapshot`, `to_dict`/`from_dict`, `to_json_bytes`, `load`/`save`, `atomic_write_bytes` |
| `acpgen/discovery.py` | the source protocol, `FixtureSource`, `discover_snapshot`, `resolve_active_table`, `run_discover`, and the reserved live section (`driver`, `LiveSource`) |
| `acpgen/yaml_io.py` | the only `ruamel` boundary: `load`, `dump`, `to_bytes`, `MAX_BYTES`, `MAX_DEPTH` |
| `acpgen/model.py` | `Model`, `Source`, `Target`, `Conventions`, `Cdc`, `Table`, `Hub`, `Link`, `LinkHub`, `Satellite`, `Pit`, `Bridge`, `load_model`, `save_model`, `model_bytes`, `model_sha256`, `get_table` |
| `acpgen/selection.py` | `run_select`, `load_selection`, `matches`, `status_of` |
| `tests/fixtures/metadata/raw_dict.json` | synthetic data-dictionary rows: three CDC source objects, the four base tables behind them (`CUSTOMER`, `CUSTOMER_HIST`, `ORDER_LINE`, `PRODUCT`) and 48 column rows |
| `tests/fixtures/metadata/CDC_VIEW.json` | the golden snapshot those rows produce |
| `tests/fixtures/models/acp_model.yaml` | the §8 example model, with comments and a non-alphabetical table order |
| `tests/test_acpgen_snapshot.py` | format, determinism, storage, coded validation, the fixture's content |
| `tests/test_acpgen_yaml_io.py` | round-trip, caps, duplicate keys, the `ruamel` boundary, and the model's load/save plus its structural errors |
| `tests/test_acpgen_discover_fixture.py` | §15.1 offline, re-run identity, the two §6.1 amendments, `--conn` refusals, the coded live path |
| `tests/test_acpgen_selection.py` | file mode, kind filter, statuses, empty state, comment preservation, the non-TTY refusal, the guards |

## Verification

Commands run in this worktree, with the observed result.

```
./.venv/Scripts/python.exe -B -m unittest discover -s tests -p 'test_*.py'
...
Ran 165 tests in 6.041s

OK (skipped=1)
```

```
./.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider
164 passed, 1 skipped, 286 subtests passed in 6.49s
```

The single skip at this commit is L0's
`test_static_scans.py::GuiDenylistTests` (no
`acpgen/gui.py` yet, task G1). That file landed in task `T5` (`8f7dca8`), so the
test no longer skips and the suite's declared skip set holds eleven ids, none of
them this test. `MIN_TESTS` (55) was not touched: the suite now
collects 165 items. `git status --porcelain` after the run lists only this task's
files (see the task report) plus the pre-existing A2 changes in the shared
worktree.

## Known limits

- **The interactive menu was not implemented at this commit.** `select
  --interactive` refused twice over: without a TTY (one `Error:` line, exit 1,
  zero stdin bytes) and, on a TTY, with `Error: the interactive selector is not
  implemented in this build`. Task `T6` (`6f8a69c`) removed the second line and
  implemented the prompt of Part B §7 `R-A-11`, so only the non-TTY refusal
  remains, as `presentation.require_tty`; `BLK-TTY-INTERACTIVE` and
  `NT-TTY-SELECT` are still open because no scripted-input option was added
  (PD-1) and the proof on a real terminal is still owed.
- **Live lineage is absent.** `discover` cannot read a schema: `oracledb` is not
  installed and the query set is task B-L1b's. The live path fails with one coded
  line (`DISCOVERY_DRIVER_MISSING` without the `db` extra,
  `DISCOVERY_LIVE_UNAVAILABLE` with it). `BLK-15.1-live` records it; nothing here
  claims a real `CDC_view` was read.
- **The offline source is an in-process seam, not a CLI option.** The parser is
  frozen at L0, so `metadata/<schema>.json` is produced from the fixture through
  `run_discover(args, source=FixtureSource(path))`. P2a step 5 shows the exact
  command.
- **`select -h` does not name the `-` column.** §5.2 item 13 asks the command's
  help text to state which columns may carry `-`; `acpgen/cli.py` is L0-owned and
  frozen, so the `rows` column and its `-` convention are documented here and in
  the `acpgen/selection.py` docstring instead. Raised for the Product Designer
  and R1 rather than fixed here.
- **`changed` means one thing in this increment.** It reports a column the model
  refers to that the snapshot no longer has. New source columns and removed
  columns as a drift report belong to `acpgen diff` (task L6); `select` does not
  guess.
- **A first `select` creates a comment-free model.** There is nothing to preserve
  when `acp_model.yaml` does not exist yet; from the first hand edit onwards every
  comment, quote and the ordering survive.
- **No `acpgen.log` rotation.** The file is opened `0600` and INFO-only (§14); a
  size-based rotation is not in this task's scope.
- **The fixture's base tables are not snapshot objects.** `raw_dict.json` serves
  the three CDC objects as `objects` rows and reaches `CUSTOMER`,
  `CUSTOMER_HIST`, `ORDER_LINE` and `PRODUCT` through the constraint, index and
  dependency families - exactly the read a schema where the base tables sit
  behind grants produces. The fixture is synthetic: no real schema name, object,
  column or statistic appears in it.
- **`oracledb` is imported only inside `acpgen.discovery.driver()`.** The AST scan
  of L0 pins `acpgen/discovery.py` as the driver boundary, so the lazy import
  exists before the query set does; no module-scope import happens and the test
  `test_the_module_imports_without_the_db_extra` pins it.

## Tester

Independent checks, in this worktree, with the expected result. No database, no
credential and no network are needed.

1. **Both runners agree and the suite is green**

   ```bash
   ./.venv/Scripts/python.exe -B -m unittest discover -s tests -p 'test_*.py'
   ./.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider
   ```

   Expected: `OK (skipped=1)` with 165 items under `unittest`; `164 passed, 1
   skipped` under `pytest`; the same module and item set. The one skip must be
   `GuiDenylistTests`.

2. **The four new modules execute real items**

   ```bash
   ./.venv/Scripts/python.exe -B -m unittest tests.test_acpgen_snapshot tests.test_acpgen_yaml_io tests.test_acpgen_discover_fixture tests.test_acpgen_selection
   ```

   Expected: `Ran 95 tests ... OK` (24 + 26 + 21 + 24), no skip.

3. **§15.1 offline, byte for byte**

   ```bash
   ./.venv/Scripts/python.exe -B -m unittest tests.test_acpgen_discover_fixture.FixturePathTests
   ```

   Expected: 9 tests, `OK`. Then P2a step 5 above: `cmp` prints nothing and the
   echo confirms identity, twice.

4. **The refusals read correctly**

   ```bash
   ./.venv/Scripts/python.exe -B -m unittest tests.test_acpgen_selection.InteractiveTests
   ./.venv/Scripts/python.exe -B -m unittest tests.test_acpgen_discover_fixture.ContainmentTests
   ```

   Expected: `OK`. Confirm by reading the tests that the stdin sentinel raises on
   `read`/`readline` (`assertEqual(sentinel.reads, 0)`) and that the containment
   probe sets `touched = True` on the first source access, so a refusal that
   opened the file would fail the test rather than pass it.

5. **Nothing leaked into the repository**

   ```bash
   git status --porcelain
   git ls-files '*.pyc'
   git check-ignore -v metadata/ out/ acpgen.log
   ```

   Expected: only this task's files are listed, `git ls-files '*.pyc'` prints
   nothing, and `git check-ignore` names `.gitignore:21:/metadata/`,
   `.gitignore:22:/out/` and `.gitignore:24:/acpgen.log`.

6. **Independent eyes on the pinned literals.** Re-derive, do not re-read: the
   summary line, the status words and the empty sentence are pinned in
   `tests/test_acpgen_selection.py`, and `tests/fixtures/metadata/CDC_VIEW.json`
   is pinned by `test_the_fixture_is_canonical_json`, so a silent format change
   fails a test instead of passing review.

## Proposed CHANGELOG entry (Unreleased)

```markdown
## [Unreleased]

### Added

- `acpgen discover` writes a versioned, deterministic metadata snapshot
  (`metadata/<schema>.json`) of a source schema: views and tables with their
  `kind`, columns, transposed PK/UK/FK, unique indexes, row counts and lineage;
  `--conn` is containment-checked before the file is opened, and a malformed
  snapshot is refused with a coded `SNAPSHOT_*` error. The live `oracledb` read
  is not part of this increment (`spec/acpgen.spec` Part B §6, §6.1).
- `acpgen select` applies an `include`/`exclude` `selection.yaml` and a
  `--kind view|table|all` filter, prints a fixed-width `name / columns / rows /
  status` table with the `new`, `already-modelled` and `changed` status words,
  refuses `--interactive` without a terminal (one `Error:` line, exit 1, zero
  bytes read) and persists `tables[].selected` in `acp_model.yaml` while keeping
  the file's comments and ordering (Part B §7, §5.2).
- `acpgen model` and `acpgen yaml_io` land the structural model of
  `acp_model.yaml` (hubs, links, the four satellite types, multi-active
  sub-sequences, PITs, bridges) with coded `MODEL_*` errors, a size and depth cap,
  duplicate-key refusal, and `ruamel` confined to one module (Part B §8).
- Synthetic offline fixtures and 95 tests for the above, including a committed
  golden snapshot that `discover` reproduces byte for byte.
```
