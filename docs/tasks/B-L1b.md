# B-L1b — live discovery through `oracledb` behind an injectable source

| Key | Value |
| --- | --- |
| Task | `B-L1b` of [the rebuild plan](../plans/acpgen-rebuild-plan.md) §3 (wave 4) |
| Owner | developer |
| Branch | `task/B-L1b` |
| Scope | The only database-gated increment. No Oracle connection, no credentials, no network: the query path is proven offline through an injected fake connection, and the real read stays Blocked |
| Request | `spec/acpgen.spec`, Part B §5.1, §6, §6.1, §13, §14, §14.1, §15.1 |

## User-visible outcome

- **`acpgen discover` reads a real data dictionary.** `--conn conn.yaml --schema
  CDC_VIEW` now fills `metadata/<schema>.json` from the ten `ALL_*` dictionary
  views of §6 through `oracledb`: objects and comments, columns with their
  display types and comments, PK/UK/FK constraints, unique indexes, recursive
  view lineage and `NUM_ROWS`. One connection serves the whole snapshot, it is
  opened on first use and closed when the command ends.
- **The driver is optional.** `oracledb` lives in the `db` extra and is imported
  lazily, inside one function. On an install without it the command prints one
  line and exits 1:

  ```
  Error: oracledb is not installed; install acpgen[db] to run live discovery
  ```

  No traceback, no `ImportError` text, and `metadata/` is not created.
- **Secrets fail closed.** `--conn` is containment-checked first, then the file
  mode is checked, then the file is read and validated, then a DSN carrying
  embedded credentials is refused **before any connection attempt**, then
  `password_env` is resolved. A missing or empty variable exits 1 without
  prompting, without reading stdin, and without echoing the value.
- **`--verbose` shows a connection identity and nothing else.** The dsn, the
  user, the `password_env` **name**, the configured `active_tables` keys, the
  objects visible in the schema, the visible views when an `active_tables` key is
  missing, and the raw `oracledb.Error` text of a failed connection or query
  appear on the `--verbose` console stream only (VERBOSE-DIAG, §14.1, accepted
  risk `SE-1`). At default verbosity none of them appears, the log file never
  receives a DEBUG record, and the password value reaches no sink at all.
- **The two §6.1 amendments are live behaviour, not just fixture behaviour.** A
  configured active table outside the visible lineage logs a WARNING and is used
  as-is; a key that matches no object of the schema still fails with
  `Error: active_tables key XREF_V is unavailable in schema CDC_VIEW`.

## The query set (§6)

`QUERY_SET` in `acpgen/discovery.py` is the pinned list, in the order the source
uses it. Every statement is read-only, and the fake cursor sees nothing else.

| Family | Statement touches | Shape it fills |
| --- | --- | --- |
| `objects` | `ALL_VIEWS`, `ALL_TABLES`, `ALL_TAB_COMMENTS` | `name`, `kind` (`VIEW`/`TABLE`), `comment` |
| `row_counts` | `ALL_TABLES.NUM_ROWS` | `row_count`; `NULL` statistics stay `None` and print as `-` |
| `columns` | `ALL_TAB_COLUMNS`, `ALL_COL_COMMENTS` | `Column(name, data_type, nullable, position, comment)`, ordered by `COLUMN_ID` |
| `constraints` | `ALL_CONSTRAINTS`, `ALL_CONS_COLUMNS` (self-join on `R_CONSTRAINT_NAME`) | PK/UK/FK with referenced schema, table and columns |
| `unique_indexes` | `ALL_INDEXES`, `ALL_IND_COLUMNS` | `UniqueIndex(name, columns)`, `UNIQUENESS = 'UNIQUE'` only |
| `lineage` | `ALL_DEPENDENCIES` | `base_tables[]` of a view |

Details that are part of the contract:

- **Display types.** `ALL_TAB_COLUMNS` returns a bare type plus its length or
  precision, so `display_type()` recomposes `VARCHAR2(10)`, `VARCHAR2(120)` from
  CHAR semantics (`CHAR_USED = 'C'`, `CHAR_LENGTH`), `CHAR(1)`, `NUMBER(19)`,
  `NUMBER(9,2)`, `NUMBER`, `DATE` and `TIMESTAMP(6)` exactly as a `DESCRIBE`
  prints them.
- **Recursive lineage with cycle protection.** `lineage()` walks
  `ALL_DEPENDENCIES` level by level in Python: a `TABLE` reference is a base
  table, a `VIEW` reference is expanded unless it was already visited, and the
  walk is bounded by `MAX_LINEAGE_DEPTH` (8). A dependency loop terminates and
  logs `discover lineage cycle: MID_V -> ORDER_LINE_V` at DEBUG instead of
  hanging.
- **One connection.** `OracleSource` resolves its connection on first use, keeps
  it for the whole snapshot and closes it once, so the snapshot never sees two
  read-consistency points from two connections.
- **Read-only, twice over.** The query set contains no DDL/DML keyword, and
  `_rows()` refuses a statement carrying
  `INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|TRUNCATE` before it is sent.
- **Injectable factory.** `OracleSource(factory=...)` supplies the connection
  instead of `oracledb.connect`, which is how the suite runs the whole path
  without a client; the default is `oracledb.connect(user=..., password=...,
  dsn=...)`, never created at import time and never at construction time.

## Files

| File | Change |
| --- | --- |
| `acpgen/discovery.py` | Live section appended (driver, DSN guard, `OracleSource`, diagnostics, `_live_source`) and the `run_discover` live wiring rerouted through it; the fixture source and the snapshot algorithm are untouched |
| `acpgen/config.py` | One capability added: the optional `source.active_tables` mapping on `ConnSource` (see below) |
| `tests/test_acpgen_discovery_live.py` | 29 offline tests: the reviewed snapshot, byte identity, query-set coverage, read-only statements, both amendments, driver absence, credential refusals, the diagnostic contract, the file-mode enum, workspace order, the injected factory, the display types |
| `docs/tasks/B-L1b.md` | This note |

**Why `acpgen/config.py` changed.** §6.1 makes `source.active_tables` part of
`conn.yaml` and `README.md` documents it, but `ConnConfig.from_mapping` refuses
unknown keys, so every `conn.yaml` carrying the mapping was rejected with
`CONFIG_UNKNOWN_KEY`: the live path could not have honoured §6.1 at all. The
mapping is optional, validated like every other key (a non-empty string, or an
`[owner, table]` pair; `OWNER.TABLE` is reduced to the table part because
`ALL_DEPENDENCIES` reports `REFERENCED_NAME` unqualified), stored sorted, and it
holds identifiers only. No other module needed a change: `log.register_secret`,
`register_password_env`, the value-based filter and the INFO-only file sink were
already sufficient.

## How to try it without a database

Everything below needs no Oracle client, no credential and no network. The fake
driver is a `types.ModuleType` installed in `sys.modules["oracledb"]` for one
block, returning canned rows for each §6 family and recording every statement.

### 1. The fake-connection test

```powershell
.\.venv\Scripts\python.exe -B -m unittest tests.test_acpgen_discovery_live -v
```

`QuerySetTests.test_the_snapshot_matches_the_reviewed_structure` runs the real
`acpgen discover` entry point against the fake and compares `metadata/CDC_VIEW.json`
with the reviewed expected document written in the test (four objects: two tables
with native constraints, two views whose PK/UK/FK and unique index are transposed
from the base table named by `active_tables` or by the lineage).
`test_two_runs_of_the_same_rows_are_byte_identical` repeats it with a fresh fake
and compares the bytes. `test_every_dictionary_view_of_the_query_set_is_touched`
asserts that the statements the cursor received reference exactly the ten
dictionary views of §6 and are all members of `discovery.QUERY_SET`;
`test_no_statement_carries_a_ddl_or_dml_keyword` asserts the read-only posture.

### 2. The verbose diagnostic, captured

```powershell
.\.venv\Scripts\python.exe -B build\previews\b-l1b\preview.py
```

The preview script lives under the git-ignored `build/previews/b-l1b/` and is not
part of the suite. Observed output, with `ACPGEN_L1B_PWD` set to a per-run
sentinel:

```
--- default: exit 0
stdout:
schema CDC_VIEW: 2 view, 2 table, 20 columns -> metadata/CDC_VIEW.json
stderr:
statements executed: 19
connects: 1
sentinel in streams: False
--- --verbose: exit 0
stdout:
schema CDC_VIEW: 2 view, 2 table, 20 columns -> metadata/CDC_VIEW.json
stderr:
DEBUG credentials file mode is not checked on this platform
DEBUG discover source: oracle CDC_VIEW
DEBUG discover schema: CDC_VIEW
DEBUG discover connection dsn: db.example.test:1521/CDB1
DEBUG discover connection user: CDC_READER
DEBUG discover connection password_env: ACPGEN_L1B_PWD
DEBUG discover active_tables keys: CUSTOMER_V
DEBUG discover schema object: PRODUCT (TABLE)
DEBUG discover schema object: CUSTOMER_V (VIEW)
DEBUG discover schema object: ORDER_LINE_V (VIEW)
DEBUG discover schema object: CATEGORY (TABLE)
DEBUG discover lineage cycle: MID_V -> ORDER_LINE_V
statements executed: 19
connects: 1
sentinel in streams: False
snapshot bytes: 6867
sentinel in snapshot: False
sentinel in acpgen.log: False
DEBUG in acpgen.log: False
```

Nineteen statements, one connection, no sentinel anywhere, and no DEBUG record
in `acpgen.log`.

### 3. The refusals, from a real process

An install without the `db` extra (this worktree), with `conn.yaml` present and
`password_env` set:

```
Error: oracledb is not installed; install acpgen[db] to run live discovery
exit=1
```

`metadata/` is absent afterwards. A DSN carrying credentials:

```
Error: source.dsn carries a user/password before '@'; remove it
exit=1
```

The connection factory is never called for that shape. An `active_tables` key
that matches no object, through the fake driver:

```
--- default: exit 1
Error: active_tables key XREF_V is unavailable in schema CDC_VIEW
--- --verbose: exit 1
DEBUG ... discover visible view: CUSTOMER_V
DEBUG ... discover visible view: ORDER_LINE_V
Error: active_tables key XREF_V is unavailable in schema CDC_VIEW
```

## Verification

Commands run in this worktree, with the observed result.

```
./.venv/Scripts/python.exe -B -m unittest tests.test_acpgen_discover_fixture tests.test_acpgen_discovery_live tests.test_acpgen_packaging tests.test_acpgen_selection tests.test_acpgen_snapshot tests.test_acpgen_yaml_io tests.test_orchestration_delivery tests.test_runner_parity tests.test_static_scans tests.test_suite_size
Ran 194 tests in 7.825s

OK (skipped=1)
```

```
./.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider tests/test_acpgen_discover_fixture.py tests/test_acpgen_discovery_live.py tests/test_acpgen_packaging.py tests/test_acpgen_selection.py tests/test_acpgen_snapshot.py tests/test_acpgen_yaml_io.py tests/test_orchestration_delivery.py tests/test_runner_parity.py tests/test_static_scans.py tests/test_suite_size.py
193 passed, 1 skipped, 308 subtests passed in 7.90s
```

The module list is explicit because this worktree is shared with the parallel L2
task, whose modules are not part of this increment; on this task's commit the
suite is exactly the modules above. (The pytest subtest count includes one
subtest per module on disk from `test_suite_size`, so it follows the worktree.)

```
./.venv/Scripts/python.exe -B -m unittest tests.test_acpgen_discovery_live
Ran 29 tests in 0.141s

OK
```

```
./.venv/Scripts/python.exe -B -m unittest tests.test_acpgen_discover_fixture
Ran 21 tests in 0.129s

OK
```

```
./.venv/Scripts/python.exe -B -m unittest discover -s tests -p 'test_static_scans.py'
Ran 12 tests in 0.816s

OK (skipped=1)
```

```
./.venv/Scripts/python.exe -B -m unittest discover -s tests -p 'test_suite_size.py'
Ran 6 tests in 4.520s

OK
```

The baseline was 165 items with one skip; this increment adds 29 and changes no
existing test. `MIN_TESTS` (55) is untouched. The single skip is still L0's
`GuiDenylistTests` (no `acpgen/gui.py` yet, task G1). The static scans keep
`oracledb` confined to `acpgen/discovery.py`, and the lazily imported driver is
what `test_the_module_imports_without_the_db_extra` pins. On the task commit -
where the list above is the whole suite - `unittest discover -s tests -p
'test_*.py'` reports the same 194 items, and pytest the same item set.

The verbose-stream assertion, in one place:
`test_the_verbose_stream_names_the_connection_but_never_the_password` asserts the
four permitted values on stderr and the sentinel in none of `stdout`, `stderr`,
`acpgen.log`, `metadata/**` and `out/**`; `test_default_verbosity_prints_none_of_the_diagnostics`
asserts that none of them appears at default verbosity;
`test_a_query_failure_shows_the_raw_driver_text_only_at_verbose` asserts the raw
`ORA-00942` text on the verbose stream against the coded
`Error: the source query failed (ORA-00942)` at default verbosity, and that the
log file never receives it; `test_a_driver_message_carrying_the_password_is_redacted`
feeds the sentinel inside a driver message and asserts it arrives as
`***REDACTED***`.

## Blocked

No line below is a claim of verification.

| Code | Criterion | What exists instead | Owner | Reopen condition |
| --- | --- | --- | --- | --- |
| `BLK-15.1-live` | §15.1: live `CDC_view` metadata acquisition against a real schema | The full query set, the recursive lineage walk, the §6.1 amendments and the diagnostic contract exercised through an injected fake connection; the snapshot compared with a reviewed expected structure and proven byte-identical across two runs | developer | An approved Oracle environment is reachable through `discover` |
| `BLK-POSIX-MODE-01/02` | `conn.yaml` and `acpgen.log` created `0600` on a POSIX host | `config.file_mode_ok` returns the `FileMode` enum from an injected `st_mode` (`0o600`/`0o400` -> `OK`, `0o640`/`0o604` -> `REFUSED_WORLD_READABLE`) and `nt` -> `UNSUPPORTED_PLATFORM`; a refused verdict stops `discover` before any connection | itso | The suite runs on a POSIX host |
| `BLK-DEP-AUDIT-08` | Dependency vulnerability audit of the `db` extra | **NOT EXECUTED** - `oracledb` is not installed here and no approved audit tool or index is available | itso | An approved audit tool and index |

`BLK-15.1-live` is the precise gap: no statement in this increment was ever sent
to an Oracle server, no real `CDC_view` was read, and a live schema may differ
from the canned rows in dictionary behaviour this increment cannot prove (column
type rendering for exotic types, `ALL_DEPENDENCIES` visibility under grants,
`NUM_ROWS` staleness, NLS-sensitive text).

## Known limits and observations

- **`--profile` remains unimplemented.** The option is accepted and changes
  nothing; profiling (§6) belongs to a later increment.
- **`source.active_tables` keys are exact.** §6.1 and the README call them exact
  dictionary identifiers, so a lower-case key does not match and fails with the
  "unavailable in schema" error. Case folding would be a behaviour change for the
  analyst to decide, not a silent convenience.
- **A qualified active table is reduced to its table part.** `CDC_VIEW.CUSTOMER`
  and `[CDC_VIEW, CUSTOMER]` both resolve to `CUSTOMER`, because the snapshot
  records base tables as `ALL_DEPENDENCIES.REFERENCED_NAME` gives them. A
  configured table in *another* schema therefore lands on the "outside the visible
  lineage" WARNING path and its columns are looked up in the source schema.
- **Lineage stops at a foreign-schema view.** A nested view owned by another
  schema cannot be expanded by a query bound to the source owner; it is treated as
  a leaf and the visible lineage is partial, which is exactly the case §6.1
  amendment 1 covers with its WARNING.
- **`conn.yaml.example` documents a top-level `profile:` block** that
  `config.ConnConfig` still refuses with `CONFIG_UNKNOWN_KEY`. It is out of this
  task's scope (`--profile` is not implemented) and is raised for L2 and the
  analyst rather than fixed here.
- **In-process repeated runs need `log.reset()`.** `log.get_logger` caches its
  handlers per log path, so a second run in the same process keeps the first
  run's console stream. The product runs one command per process, so this only
  affects previews and tests, which reset the logger.
- **`oracledb` is imported only inside `discovery.driver()`.** No module-scope
  import, no connection at import time, and the AST scan keeps that boundary
  pinned.

## Tester

Independent checks, in this worktree, with the expected result. No database, no
credential and no network are needed.

1. **Both runners agree and the suite is green**

   ```powershell
   .\.venv\Scripts\python.exe -B -m unittest discover -s tests -p 'test_*.py'
   .\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
   ```

   Expected on the integrated task commit: `OK (skipped=1)` with 194 items under
   `unittest`; `193 passed, 1 skipped` under `pytest`; the same module and item
   set; the one skip is `GuiDenylistTests`. A shared worktree that also carries
   the parallel L2 modules reports their items too, and their state is L2's to
   answer for.

2. **The new module executes real items**

   ```powershell
   .\.venv\Scripts\python.exe -B -m unittest tests.test_acpgen_discovery_live -v
   ```

   Expected: `Ran 29 tests ... OK`, no skip, and every test name readable in the
   verbose listing.

3. **Nothing in the snapshot is hand-waved** - re-derive, do not re-read

   Read `EXPECTED` in the test and the `DEFAULT_DATA` rows next to it, then
   confirm by hand that `PRODUCT` keeps its native `PK_PRODUCT`, `CATEGORY`
   carries `row_count` 42 from `NUM_ROWS`, the two views show `row_count` `null`
   (no `ALL_TABLES` row for a view), `CUSTOMER_V` transposes
   `PK_CUSTOMER`/`UK_CUSTOMER_EMAIL`/`UK_CUSTOMER_EMAIL` from its configured
   `CUSTOMER`, and `ORDER_LINE_V` transposes both FKs and `UX_ORDER_LINE` from
   `ORDER_LINE` while dropping the `NONUNIQUE` index. A silent change to
   `discover` then fails a test instead of passing review.

4. **The refusal order is the contract**

   ```powershell
   .\.venv\Scripts\python.exe -B -m unittest tests.test_acpgen_discovery_live.CredentialTests
   .\.venv\Scripts\python.exe -B -m unittest tests.test_acpgen_discovery_live.WorkspaceOrderTests
   .\.venv\Scripts\python.exe -B -m unittest tests.test_acpgen_discovery_live.FileModeTests
   ```

   Expected: `OK`. Check that each test asserts the connection factory stayed
   unused (`oracle.connects == []`), that the workspace probe raises on access
   rather than merely returning, and that the missing-`password_env` test patches
   `builtins.input` and replaces `sys.stdin` with a probe whose `reads` counter
   must stay 0.

5. **No secret reached a sink**

   ```powershell
   .\.venv\Scripts\python.exe -B -m unittest tests.test_acpgen_discovery_live.VerboseDiagnosticTests -v
   ```

   Expected: `OK`. The sentinel is generated per run with `secrets.token_hex(16)`;
   the tests scan `stdout`, `stderr`, `acpgen.log`, `metadata/**` and `out/**`,
   and `conn.yaml` is deliberately excluded because it holds the DSN and the
   variable name by design.

6. **Nothing leaked into the repository**

   ```powershell
   git status --porcelain
   git ls-files '*.pyc'
   ```

   Expected: this task's three files (`acpgen/config.py`, `acpgen/discovery.py`,
   `tests/test_acpgen_discovery_live.py`) plus this note, and nothing else from
   this increment; `git ls-files '*.pyc'` prints nothing. Previews stay under the
   git-ignored `build/previews/b-l1b/`.

## Proposed CHANGELOG entry (Unreleased)

```markdown
## [Unreleased]

### Added

- `acpgen discover` reads a live Oracle data dictionary: `ALL_VIEWS`,
  `ALL_TABLES`, `ALL_TAB_COMMENTS`, `ALL_TAB_COLUMNS`, `ALL_COL_COMMENTS`,
  `ALL_DEPENDENCIES` (recursive lineage with cycle protection), `ALL_CONSTRAINTS`,
  `ALL_CONS_COLUMNS`, `ALL_INDEXES`, `ALL_IND_COLUMNS` and `ALL_TABLES.NUM_ROWS`,
  through one lazily connected `oracledb` source that an injected factory can
  replace. Every statement is read-only, and a NULL `NUM_ROWS` stays an unknown
  row count that prints as `-` (`spec/acpgen.spec` Part B §6, §6.1).
- `source.active_tables` is accepted in `conn.yaml` (a table, `OWNER.TABLE` or an
  `[owner, table]` pair), which is what makes §6.1 usable through the live path.
- `--verbose` diagnostics for discovery: the dsn, the user, the `password_env`
  name, the configured `active_tables` keys, the visible objects, the visible
  views when a key is missing, and the raw `oracledb.Error` text of a failed
  connection or query, on the `--verbose` console stream only (§5.1, §14.1,
  accepted risk `SE-1`). The password value reaches no stream, no `acpgen.log`
  record and no artifact; `acpgen.log` stays INFO only.
- Credential-free DSN guard: a dsn carrying an inline `user/password@`, a
  `PASSWORD=` clause or a `PWD=` clause is refused before any connection attempt,
  and a missing or empty `password_env` exits 1 without prompting and without
  echoing the value (§13, §14.1).
- 29 offline tests over an injected fake `oracledb` module, including a reviewed
  expected snapshot that two runs reproduce byte for byte. Live acquisition
  against a real schema remains Blocked (`BLK-15.1-live`).
```
