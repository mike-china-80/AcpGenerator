# As built - the `generate` summary

as-built: generate-summary

**As built at `0794e92`.** `acpgen generate` with no `--target` writes the whole
tree of section 11 in one atomic publication and prints one table plus one
summary line. The intent page is `../generate-summary.md` (`T10a`); this page
states what shipped and quotes `docs/design/demo/expected/05-generate-tree.txt`
and `06-out-tree.txt`.

Derived from: ## 11. Generated deliverables (generate)

## 1. What the operator runs

| Item | As built | Source |
| --- | --- | --- |
| command | `acpgen generate [--target {ddl,load,odt,all}] [--out PATH]`; the default is `all` | `acpgen/cli.py`, the `generate` subparser; `acpgen/generate.py`, `TARGETS` |
| phases of `all` | `ddl`, `load`, `odt`, written by one run into one `out/` | `acpgen/generate.py`, `TARGETS["all"]` and `build_phases` |
| table columns | `PHASE`, `ARTIFACT`, `OBJECT` at the declared widths 5 / 30 / 30 | `acpgen/generate.py`, `HEADERS` and `COLUMN_WIDTHS` |
| manifest row | phase `meta`, artifact `manifest.json`, object `manifest` | `acpgen/generate.py`, `META_PHASE`, `MANIFEST_OBJECT` |
| summary line | `Generated <n> files in <out> for <h> hubs, <l> links, <s> satellites.`, `<n>` the number of files the publication wrote | `acpgen/generate.py`, `SUMMARY` and `summary_line` |
| exit code | `0` | section 5, the exit-code table |
| last line | exactly one summary line, always last | section 5.2 item 9 |

## 2. The table and the summary, captured

```text
PHASE  ARTIFACT                        OBJECT
ddl    ddl/00_control.sql              RDV_LOAD_CONTROL
ddl    ddl/10_hubs.sql                 HUB_CUSTOMER
ddl    ddl/20_links.sql                LNK_ORDER_PRODUCT
ddl    ddl/30_satellites.sql           SAT_CUSTOMER_CDC
ddl    ddl/30_satellites.sql           SAT_ORDER_PRODUCT_LINE
load   load/HUB_CUSTOMER.sql           HUB_CUSTOMER
load   load/LNK_ORDER_PRODUCT.sql      LNK_ORDER_PRODUCT
load   load/SAT_CUSTOMER_CDC.sql       SAT_CUSTOMER_CDC
load   load/SAT_ORDER_PRODUCT_LINE...  SAT_ORDER_PRODUCT_LINE
load   load/run_batch.sql              RUN_BATCH
odt    odt/entities.py                 ENTITIES
odt    odt/dataflows/HUB_CUSTOMER.py   HUB_CUSTOMER
odt    odt/dataflows/LNK_ORDER_PRO...  LNK_ORDER_PRODUCT
odt    odt/dataflows/SAT_CUSTOMER_...  SAT_CUSTOMER_CDC
odt    odt/dataflows/SAT_ORDER_PRO...  SAT_ORDER_PRODUCT_LINE
odt    odt/workflow.py                 WORKFLOW
odt    odt/deploy.py                   DEPLOY
meta   manifest.json                   manifest
Generated 17 files in out for 1 hub, 1 link, 2 satellites.
```

Three rows carry a `...` in the `ARTIFACT` cell: the path does not fit the 30
declared columns, so it is clipped inside its column and the `OBJECT` cell
disambiguates. The widest line of the table is 61 columns and no line of this
surface reaches the 80-column budget of section 5.2 item 8, so nothing wraps at
80, 120 or 200 columns.

## 3. The tree the summary names, captured

```text
ddl/
ddl/00_control.sql
ddl/10_hubs.sql
ddl/20_links.sql
ddl/30_satellites.sql
load/
load/HUB_CUSTOMER.sql
load/LNK_ORDER_PRODUCT.sql
load/run_batch.sql
load/SAT_CUSTOMER_CDC.sql
load/SAT_ORDER_PRODUCT_LINE.sql
manifest.json
odt/
odt/dataflows/
odt/dataflows/HUB_CUSTOMER.py
odt/dataflows/LNK_ORDER_PRODUCT.py
odt/dataflows/SAT_CUSTOMER_CDC.py
odt/dataflows/SAT_ORDER_PRODUCT_LINE.py
odt/deploy.py
odt/entities.py
odt/workflow.py
```

The tree and the count agree: the listing holds seventeen files, `out/manifest.json`
among them, which is the `Generated 17 files` of the summary line, and three
directories. The
`ddl/30_satellites.sql` row appears twice because one artifact holds both
satellites, which is the shipped shape and not a duplicate.

## 4. States observed

| State | Observed | How |
| --- | --- | --- |
| default (`--target all`) | the twenty-line table above, exit `0` | demo run `05`, `06` |
| repeated run, same input | the second table and the second `out/manifest.json` are byte-identical to the first | `generate` twice in one workspace |
| refused | nothing on stdout, one `Error: ` line on stderr, exit `1`, `out/` untouched | `../as-built/generate-refusals.md` |
| `deploy --dry-run` on this tree | `Plan from out/manifest.json: entry point odt/deploy.py, 6 ODT steps.` then `Dry run: 6 ODT steps, 17 artifacts verified, nothing written.` | the same workspace, after `generate` |
| an explicit `--target ddl` tree | `No ODT artifact to deploy.` and `Dry run: 0 ODT steps, 8 artifacts verified, nothing written.` | `docs/tasks/generate-target-all.md` §1 |

## 5. Where the shipped surface differs from the intent page

| Intent (`../generate-summary.md`) | As built | Why |
| --- | --- | --- |
| "shipped for `ddl` / `load` / `odt`; `--target all` closes in `T7`" | `--target all` is the default and closes in one run, three phases, one manifest | `T7` landed in the same commit as `T4` |
| "the `out/` tree: `ddl/`, `load/`, `odt/` and `manifest.json`" listed as `T7`'s closure | shipped, and the demo records the tree file by file | as above |

## 6. What is a check and what is a judgement

- Checked by machine: the demo's recursive diff, the marker set, the single
  `Derived from:` locator, and the byte-identity of every fence line with a
  declared source. The committed suite separately asserts that the summary count
  equals the number of files the tree holds, so the count is derived, never
  pinned (`tests/test_acpgen_generate_ddl.py`,
  `tests/test_acpgen_rules_multi_active.py`).
- A review judgement, not an assertion: the readability of the clipped
  `ARTIFACT` cells and the balance of the three bands (see `../review.md` §5).
- Not claimed: that the generated SQL executes. `BLK-ORACLE-05`,
  `BLK-ORACLE-06` and `BLK-ODT-07` stand: this page records the bytes of a
  publication and nothing about a database.
