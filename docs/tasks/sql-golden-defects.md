# T4 - confirmed generator defects, one golden regeneration

| Key | Value |
| --- | --- |
| Task | `T4` of [the plan](../plans/acpgen-and-monitor-plan.md) §3 (one synchronized commit with `T7`) |
| Owner | developer; refusal copy reviewed by `product_designer`; reviewer `dba_dwh_specialist` |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan) |
| Scope | Offline only. `acp_model.yaml`, `metadata/<schema>.json` and the committed goldens are read; no database, no credential, no network, no `oracledb` import and **no generated SQL is executed** |
| Request | `spec/acpgen_and_monitor.spec` Part B §5, §5.2, §10, §10.3, §11, §13, §15, §15.6; plan §3 row `T4`+`T7`, §4.11, §4.13, decision `OD-12` |
| Baseline | `git rev-parse HEAD` = `b2bfd7f574876bd27a0f82f1b3ac7dfc0c529206`; authority at HEAD = `authority@f129d102` = **2812** lines; win64 CPython **3.14.7**, umask **0022** |

The authority's worktree file carried **another task's uncommitted write**
(`99` insertions) while this task ran. Every citation below is therefore
anchored by **heading plus quoted sentence**, never by line, and the measured
baseline above is the blob at HEAD, not the worktree copy (§4.0.3: a code-only
check keeps its result across a spec write and its citations are re-anchored by
heading).

## 1. The five defects, confirmed before the change

Five findings arrived as `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23`. What each
one was, measured on the committed goldens at HEAD, and what it is now.

### `DB-1` - a Python tuple reached the load SQL of every link

`_hub_statement` built the `first_seen` column list from
`[hk] + business + owners`, and `owners` holds `(hash key, columns)` pairs. The
pair was formatted into the statement, so the generated text carried a repr:

```text
first_seen AS (
  SELECT
    s.HK_ORDER_PRODUCT, s.('HK_ORDER', ['ORDER_NO']),
    s.('HK_PRODUCT', ['PRODUCT_CODE']), MIN(s.LOAD_DTS) AS LOAD_DTS
  FROM src s
  GROUP BY
    s.HK_ORDER_PRODUCT, s.('HK_ORDER', ['ORDER_NO']),
    s.('HK_PRODUCT', ['PRODUCT_CODE'])
)
```

Measured before: **12** repr lines per committed link load file
(`git show HEAD:tests/fixtures/golden/link/load/LNK_ORDER_PRODUCT.sql | grep -c
"s\.(\|\["` -> `12`; the same count in
`tests/fixtures/golden/satellites/load/LNK_ORDER_PRODUCT.sql`). Measured after:
`0` in every committed `.sql` (the token-shape scanner asserts it, §3).

After - the projected list is names, never pairs:

```text
first_seen AS (
  SELECT
    s.HK_ORDER_PRODUCT,
    MIN(s.HK_ORDER) KEEP (DENSE_RANK FIRST ORDER BY s.LOAD_DTS,
      s.CDC_SCN) AS HK_ORDER,
    MIN(s.HK_PRODUCT) KEEP (DENSE_RANK FIRST ORDER BY s.LOAD_DTS,
      s.CDC_SCN) AS HK_PRODUCT,
    MIN(s.LOAD_DTS) AS LOAD_DTS
  FROM src s
  GROUP BY s.HK_ORDER_PRODUCT
)
```

A column-arity check would not have caught this: the insert list and the
projection both name five columns today, so the statement is arity-correct and
unparseable. That is why the assertion is a **token-shape** scan and not a count.

### `DB-3` - the hub and link `first_seen` grouped by the business key too

`GROUP BY HK, <business key...>` gives one hash key **two** rows when two source
rows hash to the same key but carry different business-key text (case,
whitespace, `NULL` against `null_replacement`). Both failure branches were
reachable: with equal timestamps the target's `(HK, LOAD_DTS)` key refuses the
second row with `ORA-00001`, and with different timestamps a duplicate hash key
is inserted. Both branches are now stated in the artifact itself, in the comment
block that precedes `first_seen`, and the business key is projected from the
first appearance:

```text
-- one row per hash key: the business key of that row is the value of the
-- key's first appearance, ordered by LOAD_DTS and then by the SCN.
-- Grouping by the business key as well would give one hash key two rows:
-- the target's (hash key, LOAD_DTS) key then refuses the second row with
-- ORA-00001 when the two timestamps are equal, and accepts a duplicate
-- hash key when they differ. KEEP (DENSE_RANK FIRST) is what keeps the
-- projection single-valued without that second grouping column.
```

`MIN(<column>) KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)` is the ruled
shape (`OD-12`). `MIN` is only the aggregate the syntax demands: it applies to
the rows already tied on both tie-break columns of one hash key.

### `DB-19` - a standard-satellite load collapsed a batch to its last version

`ROW_NUMBER() OVER (PARTITION BY HK ORDER BY CDC_TS DESC, CDC_SCN DESC,
HASHDIFF DESC)` kept **one** row per hash key for the whole batch, so two CDC
updates of one key inside one batch became one row and the first version was
lost. §10.3 asks the satellite to insert when `HASHDIFF` differs from the latest
known value, **ordered within the batch delta** - which the collapse made
impossible.

After: one representative per `(hash key, LOAD_DTS)` pair, then a `LAG` chain in
`(CDC_TS, CDC_SCN)` order, so every changed version survives:

```text
candidates AS (
  SELECT
    s.HK_CUSTOMER, s.LOAD_DTS, s.CDC_SCN, s.HASHDIFF, s.FIRST_NAME, s.LAST_NAME,
    s.BIRTH_DATE, s.EMAIL,
    ROW_NUMBER() OVER (
      PARTITION BY s.HK_CUSTOMER, s.LOAD_DTS
      ORDER BY s.CDC_TS, s.CDC_SCN) AS RN
  FROM src s
),
versions AS (
  SELECT
    v.HK_CUSTOMER, v.LOAD_DTS, v.CDC_SCN, v.HASHDIFF, v.FIRST_NAME, v.LAST_NAME,
    v.BIRTH_DATE, v.EMAIL,
    LAG(v.HASHDIFF) OVER (
      PARTITION BY v.HK_CUSTOMER
      ORDER BY v.LOAD_DTS, v.CDC_SCN) AS PREV_HASHDIFF
  FROM candidates v
  WHERE v.RN = 1
),
```

and the insert filter states both cases - the first version of a key in the
batch is compared with the stored state, every later version with its
predecessor:

```text
WHERE (
  l.PREV_HASHDIFF IS NULL
  AND (k.HK_CUSTOMER IS NULL
    OR k.HASHDIFF <> l.HASHDIFF))
  OR (l.PREV_HASHDIFF IS NOT NULL
    AND l.PREV_HASHDIFF <> l.HASHDIFF);
```

**The multi-active load file is untouched.** `MSAT_ORDER_PRODUCT_LINE.sql`
carries no `PREV_HASHDIFF`, no `versions AS (` and no `LAG(` after this change
(`test_the_multi_active_load_is_untouched_by_the_satellite_repair`), and
`git diff tests/fixtures/golden/satellites/load/MSAT_ORDER_PRODUCT_LINE.sql` is
**one line**, the `-- model sha256:` line, because this task also repointed the
citations in the fixture models (§4). Its body is byte-identical:

```text
git diff --numstat tests/fixtures/golden/satellites/load/MSAT_ORDER_PRODUCT_LINE.sql
-> 1       1       tests/fixtures/golden/satellites/load/MSAT_ORDER_PRODUCT_LINE.sql
                   (one line removed, one line added - both the hash line)

git show HEAD:tests/fixtures/golden/satellites/load/MSAT_ORDER_PRODUCT_LINE.sql \
  | tail -n +4 | sha256sum        -> 17f73dc6c3009425db2ded2a049a0618797256e1a6cc8adaa240aee71a1fa3b1
tail -n +4 tests/fixtures/golden/satellites/load/MSAT_ORDER_PRODUCT_LINE.sql \
  | sha256sum                     -> 17f73dc6c3009425db2ded2a049a0618797256e1a6cc8adaa240aee71a1fa3b1
```

The plan's sentence is "`MSAT_ORDER_PRODUCT_LINE.sql` byte-identical
afterwards". Full byte-identity is impossible in the same commit, because the
authority's retirement removes `spec/acpgen.spec` from the fixture header and
the model hash in the header line follows it. The body - every statement line  - 
is byte-identical, and the single diff line is the declared consequence of the
fixture-header repoint the same task authorises.

### `DB-20` - an attribute-less standard satellite generated a constant `HASHDIFF`

A standard satellite with `columns: []` hashes an empty attribute list, so its
`HASHDIFF` is the same value for every source row and §10.3's "differs from the
latest known `HASHDIFF`" can never be true again. Now refused, before anything
is written.

### `DB-23` - a PIT over a multi-active satellite generated an unaddressable key

A PIT stores one `(HK_<sat>, LOAD_DTS_<sat>)` pair per satellite, and
`MAX(LOAD_DTS) <= SNAPSHOT_DTS` selects **one row** per key. A multi-active
satellite holds several rows per key at one `LOAD_DTS`, so the pair cannot
address them. Now refused, before anything is written.

## 2. The two refusal strings, and the tokens they render through

Both refusals are one list, `sqlgen.refusals(current)`, consumed by two
surfaces: `validate` raises the first pair as its own coded error and `generate`
raises the same pair, so the two commands print **one identical line** and exit
`1` (measured: `test_an_attribute_less_standard_satellite_is_refused_twice` and
`test_a_pit_over_a_multi_active_satellite_is_refused_twice` compare the two
`stderr` strings byte for byte). The copy, quoted from the code:

```text
DB-20  code SATELLITE_NO_ATTRIBUTE
       acp_model.yaml: satellite {name} has no attribute column

DB-23  code PIT_MULTI_ACTIVE
       acp_model.yaml: multi-active {satellite} in pit {pit}
```

With the shipped fixture names the console shows, exactly:

```text
Error: acp_model.yaml: satellite SAT_CUSTOMER_CDC has no attribute column
Error: acp_model.yaml: multi-active MSAT_CUSTOMER_EMAIL in pit PIT_CUSTOMER_MAIL
```

- **Tone shape.** `Error: ` plus one line, no sentence case change inside the
  message, the model file named first, then the offending object: the shape
  `acpgen/presentation.py` already fixes (`ERROR_PREFIX`, `sanitize`,
  `MAX_LINE = 80`). Nothing here invents a second wording for a coded failure.
- **The tokens are the existing ones.** `acpgen/presentation.py` was **not
  edited** by this task (`git status acpgen/presentation.py` -> no change); the
  refusal travels `errors.CodedError -> cli -> presentation.error()`, which is the
  same path every other coded failure takes.
- **Why a refusal and not a finding.** `validate` reports findings as
  `ERROR <CODE>  <message>` rows **on stdout** (§5.2 item 4). A refusal is not a
  finding: it says the model cannot be built at all, so both commands put the
  same line on the **error** stream (item 1 and item 2) and print no report.
  A model that validates can therefore never later generate a wrong artifact,
  and a model that generates never validated clean.
- **Both refusals name the object** taken from the model path
  (`tables[].satellites[]`, `pits[].satellites[]`), never a derived SQL name, so
  the operator can find the line to edit.
- **Two controls.** The same fixture model without the defect validates (`is
  consistent`) and generates (`Generated ...`); and each refusal appears only when
  its own shape is planted (`test_the_same_model_without_the_defect_validates_and_generates`).

## 3. The token-shape scanner

`tests/test_acpgen_sql_validity.py` scans **every generated `.sql`** of every
committed golden model - four sets, DDL plus load plus the Business Vault group
file - for four shapes: `.` followed by `(`, `[`, `]`, and a bare
`None`/`True`/`False` token. String literals and `--` comment tails are removed
before the scan: a literal is data the generator may write (`'^^'`, `'SHA256'`,
`NLS_NUMERIC_CHARACTERS=''.,'''`) and a comment cannot break a parse, so
excluding them keeps the assertion from reddening on explanatory prose.

It can fail: planting the historical line
`s.('HK_ORDER', ['ORDER_NO'])` plus a bare `None` yields exactly the four shapes
(`test_the_scanner_reddens_on_the_defect_it_was_written_for`), and a clean file
yields none. Planting `projected = list(business) + list(owners)` back into
`sqlgen` reddens `test_no_generated_sql_carries_a_leaked_repr_or_literal` with
an error on the link set - measured, then reverted.

## 4. The single regeneration

The five `manifest.json` files and every affected golden were regenerated
**once**, by `tests/support/goldens.py`:

```text
cd tests
../.venv/Scripts/python.exe support/goldens.py --plan    # prints same/write/remove per artifact
../.venv/Scripts/python.exe support/goldens.py --write   # the one regeneration
-> 41 artifact(s) written; 5 golden set(s).
../.venv/Scripts/python.exe support/goldens.py --plan
-> 0 artifact(s) planned; 5 golden set(s).          # the round trip
```

- **One declared set per committed directory.** Each set names its model, its
  snapshot, its `--target` and the artifacts it keeps; a set may keep a slice of
  the tree it generates, which is why `bv` commits the two Business Vault
  artifacts plus its manifest and nothing else.
- **Recompute on disk is the acceptance.** `goldens.verify_manifest` recomputes
  every `objects[].sha256` from the bytes the generator just wrote and aborts
  before one file is touched on a disagreement;
  `GoldenRecomputeTests.test_every_committed_manifest_entry_is_recomputed_on_disk`
  does the same over every entry of all five manifests, and
  `test_every_committed_golden_equals_a_fresh_generation` compares every
  committed golden file byte for byte with a fresh generation.
- **It can fail.** `test_a_manifest_entry_that_disagrees_is_refused` rewrites one
  digest and requires the refusal.

Golden diffs, summarised (`git diff --shortstat tests/fixtures`):
**47 files changed, 598 insertions, 216 deletions**, no file added and none
removed. By set:

| Set | What moved | Why |
| --- | --- | --- |
| `golden/` (root) | `load/HUB_CUSTOMER.sql`, `load/SAT_CUSTOMER_CDC.sql`, `manifest.json` | `DB-3`, `DB-19`, the new hashes |
| `golden/link/` | all seven files | `DB-1`, `DB-3`, the model header, the new hashes |
| `golden/satellites/` | all fourteen files | `DB-19`'s satellite body, the model header, the new hashes |
| `golden/odt/` | all eleven files | the model header only |
| `golden/bv/` | the five kept artifacts plus `manifest.json` | the model header only |

Every `.sql` diff is one of three things: the `DB-1`/`DB-3`/`DB-19` statement
change, the `-- model sha256:` line that follows the fixture-header repoint, or
the model hash inside `manifest.json`. No committed fixture changed for a reason
this task does not authorise; nothing beyond the plan moved.

## 5. The re-pinned assertion sites

The plan says "the seven committed L3/L4 assertions are re-pinned in this
commit". Measured, **twelve** assertion methods pinned the changed output and all
twelve are re-pinned - **nine** of them pinned the two-phase `all` target
(`T7`), and **three** pinned the `T4` SQL shape. The plan's numeral is therefore
a count of the sites its author could see, not of the sites that pin the output;
the difference is reported here rather than absorbed.

| # | Site | Pinned before | Pins now |
| --- | --- | --- | --- |
| 1 | `test_acpgen_generate_ddl.ModuleApiTests.test_phases_of_a_target` | `all` -> ddl, load | `all` -> ddl, load, odt |
| 2 | `test_acpgen_generate_ddl.RefusalTests.test_the_all_target_generates_the_three_phases_of_this_build` | the two-phase tree | the three-phase tree; count = `len(tree)` |
| 3 | `test_acpgen_rules_multi_active.GenerateCommittedModelTests.test_the_committed_model_generates_instead_of_refusing` | tree = 14 files | tree = the SQL slice plus the ten ODT files |
| 4 | `test_acpgen_rules_multi_active.GenerateCommittedModelTests.test_every_satellite_reaches_the_shared_satellite_artifact` | 8 entries, 2 phases | 12 entries, 3 phases |
| 5 | `test_acpgen_rules_multi_active.GoldenTreeTests.test_the_generated_tree_equals_the_golden_tree` | tree = the goldens | tree = the SQL slice plus the ODT slice |
| 6 | `test_acpgen_rules_multi_active.PresentationTests.test_the_summary_line_counts_the_four_satellites` | `14` files | `len(tree("third"))`, derived |
| 7 | `test_acpgen_rules_effectivity.GenerateTests.test_the_manifest_names_the_shared_satellite_artifact` | 2 artifacts | 3 artifacts, 3 phases |
| 8 | `test_acpgen_rules_record_tracking.GenerateTests.test_the_manifest_names_the_shared_satellite_artifact` | 2 artifacts | 3 artifacts, 3 phases |
| 9 | `test_acpgen_pit_bridge.TreeTests.test_the_manifest_names_the_bv_objects_after_every_rdv_object` | PIT/bridge/batch last | the same order inside the SQL phases, ODT tail named separately |
| 10 | `test_acpgen_generate_load.InsertMissingTests.test_a_hub_keeps_one_row_per_hash_key_of_the_batch` | `GROUP BY` on two columns | `DB-3`: hash key alone, `KEEP ...`, both failure branches |
| 11 | `test_acpgen_generate_load.InsertMissingTests.test_a_satellite_compares_the_hashdiff_with_the_latest_known_value` | the old single `WHERE` | `DB-19`'s stored-state branch |
| 12 | `test_acpgen_generate_load.InsertMissingTests.test_a_satellite_keeps_every_changed_version_of_the_batch` | one row per key | `DB-19`'s `(HK, LOAD_DTS)` partition and `LAG` chain |

One test was **added** rather than re-pinned:
`test_acpgen_generate_load.InsertMissingTests.test_a_link_projects_the_hub_keys_of_the_first_appearance`,
because no L3 module asserted the link shape that `DB-1` and `DB-3` both reach.

## 6. What this note does not claim

- **No Oracle.** `BLK-ORACLE-05` and `BLK-ORACLE-06` stand. Not one generated
  statement was executed: there is no approved non-production schema reachable
  through `acpgen`'s own entry points. The goldens prove **text** - that the
  artifact parses as SQL-shaped text, carries no leaked repr, and is byte-stable
  - never that §15.6's DDL runs on an empty schema or that §15.7's initial load
  then micro-batch yields a compliant RDV. **Nothing here closes, weakens or
  narrows either block.**
- **No ODT.** `BLK-ODT-07` stands: no real `deploy` ran, no ODT object was
  created.
- **`BLK-NLS-HASH` stands.** The hash expressions are textually pinned; their
  behaviour under a real session's NLS settings is unchanged and still unproven.
- **`DB-19` is repaired for the standard satellite only.** The effectivity and
  record-tracking statements still collapse a batch to the latest row per key
  (`RN = 1` over the hash key). Their goldens are byte-identical in this commit
  and the rule sentences of §10.3 for those two patterns are not amended here:
  the ruled repair (`OD-7`) names the `(HK, LOAD_DTS)` partition plus the `LAG`
  chain, which is the standard-satellite versioning. The remaining collapse is
  raised to `dba_dwh_specialist` through the plan as an open data-quality
  finding, not silently fixed and not silently accepted.
- **One generator limit is unchanged and now visible.** A hub or link whose
  business-key column name is long enough to push the `KEEP` line past 80
  columns is refused with the existing coded `GENERATE_LINE_WIDTH` error rather
  than emitting a wrapped statement. The committed fixtures are far from that
  limit; the limit is a refusal, never a silent defect.
- **The scanner is a token-shape scan, not a parser.** It catches the shapes
  this defect class produced; it cannot prove a statement is valid SQL, which is
  exactly why the block codes above stay open.

## 7. Recorded, not fixed

- `presentation.py` is `T6`'s file and was not edited.
- `acpgen/manifest.py` needed no change: it already accepts the `odt` phase.
- **Eleven** other `acpgen` module docstrings still cite the retired
  `spec/acpgen.spec` (`grep -l "spec/acpgen.spec" acpgen/*.py | wc -l` -> `11`
  after this task): `deploy`, `discovery`, `errors`, `manifest`, `model`,
  `odt_api`, `odtgen`, `presentation`, `rules`, `selection`, `snapshot`. This
  task's scope names `sqlgen.py` (fixed here) and `generate.py` (rewritten for
  `T7`, so corrected in the same lines). Repointing the rest is a documentation
  sweep outside this task: recorded, not silently absorbed.
