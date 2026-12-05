# T7 - the `--target all` closure

| Key | Value |
| --- | --- |
| Task | `T7` of [the plan](../plans/acpgen-and-monitor-plan.md) §3 (one synchronized commit with `T4`) |
| Owner | developer; reviewer `tester`, `product_designer` for the summary line |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan) |
| Scope | Offline only: `acp_model.yaml`, the snapshot and `out/` are read and written; no database, no credential, no network, no `oracledb` import, no child process |
| Request | `spec/acpgen_and_monitor.spec` Part B §5 (the `generate` line), §5.2 item 9, §11, §12, §13, §15.6, §20.1 V6; plan §3 row `T4`+`T7`, §4.11, §4.13 |
| Baseline | `git rev-parse HEAD` = `b2bfd7f574876bd27a0f82f1b3ac7dfc0c529206`; authority at HEAD = `authority@f129d102` = 2812 lines; win64 CPython **3.14.7**, umask **0022** |

## 1. What closed

`acpgen generate --target all` (and therefore `generate` with no `--target`, its
default) now writes the **whole** tree of §11 in one atomic publication:
`out/ddl`, `out/load` **and** `out/odt`. Before this change, `all` was the two
SQL phases and the ODT phase existed only behind an explicit `--target odt`,
because seven committed L3/L4 assertions pinned the two-phase tree; those
assertions are re-pinned in this same commit (§3) and the reason for the old
split (`docs/tasks/L5.md`) is superseded.

```text
acpgen generate --target all
PHASE  ARTIFACT                        OBJECT
ddl    ddl/00_control.sql              RDV_LOAD_CONTROL
ddl    ddl/10_hubs.sql                 HUB_CUSTOMER
ddl    ddl/20_links.sql                LNK_ORDER_PRODUCT
ddl    ddl/30_satellites.sql           SAT_CUSTOMER_CDC
load   load/HUB_CUSTOMER.sql           HUB_CUSTOMER
...
odt    odt/entities.py                 ENTITIES
odt    odt/dataflows/HUB_CUSTOMER.py   HUB_CUSTOMER
...
odt    odt/workflow.py                 WORKFLOW
odt    odt/deploy.py                   DEPLOY
meta   manifest.json                   manifest
Generated 24 files in out for 1 hub, 1 link, 4 satellites.
```

- **One run, three phases, one table, one manifest, one publish.** The phase set
  is `generate.TARGETS["all"]` = `(ddl, load, odt)`; `build_phases` already
  assembled the SQL phases from `sqlgen` and the ODT phase from `odtgen` into one
  `files` mapping, so the closure is one constant and no new code path: the
  staging directory, `os.replace` publication, pruning pass and report table are
  the ones the tree already used.
- **`manifest.json` names the three phases.** Measured on the fixture model:
  `sorted({entry["phase"] for entry in objects})` = `["ddl", "load", "odt"]`, and
  `model_sha256` is the digest of `acp_model.yaml` on disk.
- **The summary count is `len(tree)`, asserted, never pinned.** The line is
  `Generated <n> files in <out> for <h> hubs, <l> links, <s> satellites.`, and
  `n` is the number of files the publication wrote - which is the number of files
  the tree holds, because the tree holds exactly the file set
  `manifest.json` names. The tests derive `n` from the tree for all four
  `--target` values (`test_the_summary_count_is_the_number_of_files_the_tree_holds`)
  instead of asserting a numeral that a later artifact would silently falsify.
- **`deploy --dry-run` sees the ODT steps of an `all` tree, and none of an
  explicit `--target ddl` tree.** Measured on the fixture model:

  ```text
  (all tree)   Plan from out/manifest.json: entry point odt/deploy.py, 9 ODT steps.
               ...
               Dry run: 9 ODT steps, 26 artifacts verified, nothing written.

  (ddl tree)   No ODT artifact to deploy.
               Dry run: 0 ODT steps, 8 artifacts verified, nothing written.
  ```

  `acpgen/deploy.py` was **not edited**: it builds its plan from the phase
  entries of the manifest, so the contrast is a consequence of the closure and
  not a second rule.

## 2. What was not touched

- `acpgen/deploy.py`, `acpgen/cli.py` (`--target` already offers the four
  values), `acpgen/manifest.py` (it already accepts the `odt` phase),
  `acpgen/odtgen.py`, `acpgen/presentation.py` (the summary line renders through
  the existing `emit_summary`) and `acpgen/selection.py`.
- The `out/` tree of a narrower target: `--target ddl` still writes the DDL phase
  only, `--target load` the load phase only, `--target odt` the ODT phase only,
  and the pruning pass still removes the files of a generated phase the new tree
  no longer names.

## 3. The re-pinned assertions

Nine assertion methods pinned the two-phase `all`; the twelve-site table with the
`T4` SQL pins is in
[sql-golden-defects.md](sql-golden-defects.md) §5. Two of them are worth naming
here because they carry this task's own claims:

- `test_acpgen_generate_ddl.ModuleApiTests.test_phases_of_a_target` - the pure
  helper: `phases_of("all")` is `(ddl, load, odt)`, `phases_of("odt")` is
  `(odt,)`.
- `test_acpgen_generate_ddl.RefusalTests.test_the_all_target_generates_the_three_phases_of_this_build`
  - the end-to-end tree of one `all` run, file by file, plus the derived count in
  the summary line.

## 4. The golden consequence

The five committed `manifest.json` files were regenerated **once** with the rest
of the goldens (evidence in [sql-golden-defects.md](sql-golden-defects.md) §4).
Four of the five sets now declare `--target all`, so their manifests name the
three phases; each golden directory still commits the slice it documents (the
`root`, `link` and `satellites` sets keep the SQL artifacts, `bv` keeps the two
Business Vault artifacts, `odt` keeps the ODT artifacts of its own
`--target odt` run). No committed golden file was added or removed, and no file
outside `tests/fixtures/golden/**` changed apart from the six fixture-model
header lines the same commit repoints.

## 5. What this note does not claim

- **No ODT instance.** `BLK-ODT-07` stands: the closure proves that one command
  writes the three phases and that the dry run plans them, **never** that
  `deploy` creates the data entities, data flows or workflow on a real instance.
- **No Oracle.** `BLK-ORACLE-05`/`BLK-ORACLE-06` stand: the tree's SQL is proven
  as text, not by execution on an empty schema or by a load.
- **The dry run is still the offline half only** (§15.8a). It reads no
  credential, imports no driver, constructs no client, spawns no child and writes
  nothing; that is unchanged by this task and is not a claim about §15.8b.
- **`BLK-NLS-HASH`** is untouched by the closure.
- **The three phases are the artifacts §11 names for an RDV model.** A model that
  declares a PIT or a Bridge carries them inside the same three phases; a model
  that declares neither carries no `ddl/40_pit_bridge.sql`, which is why the
  root golden has no such file.

## 6. Rollback

Reverting `generate.TARGETS["all"]` to `(rules.PHASE_DDL, rules.PHASE_LOAD)`
restores the two-phase default in one line, but the goldens and the nine
assertions must be reverted with it: a manifest that names three phases while a
run writes two cannot be regenerated, which is exactly the state this task
removes.
