# Design intent - the `generate` summary

surface: generate-summary

**Design intent - surface not shipped in full.** `generate` prints a table and
one summary line today for `--target ddl`, `--target load` and `--target odt`.
The surface this page fixes is the one the operator reads after `T7` closes
`--target all`: the same table, one summary line, and the `out/` tree it names.
This is intent, not an as-built record; `T10b` records what ships.

Derived from: ## 11. Generated deliverables (generate)

## 1. What exists today, quoted

| Element | String or value as it is emitted | Source |
| --- | --- | --- |
| table columns | `PHASE`, `ARTIFACT`, `OBJECT` | `acpgen/generate.py`, `HEADERS` |
| column widths | 5, 30, 30 | `acpgen/generate.py`, `COLUMN_WIDTHS` |
| manifest row | phase `meta`, artifact `manifest.json`, object `manifest` | `acpgen/generate.py`, `META_PHASE` / `manifest.MANIFEST_NAME` / `MANIFEST_OBJECT` |
| summary line | `Generated {files} in {out} for {hubs}, {links}, {satellites}.` | `acpgen/generate.py`, `SUMMARY` |
| plural rule | `1 file`, `2 files`, `1 hub`, `2 hubs` | `acpgen/generate.py`, `_plural` |
| output directory cell | clipped to 30 columns with `...` | `acpgen/generate.py`, `OUT_DISPLAY_WIDTH` |
| success exit | `0` | section 5, exit-code table |
| final line | exactly one summary line, always last | section 5.2 item 9 |

The three declared widths plus the two two-space separators make the widest
possible row 69 display columns (5 + 2 + 30 + 2 + 30), inside the 80-column
budget of section 5.2 item 8.

## 2. Structure of the surface (design intent)

Three bands, read top to bottom: the artifact table (one row per generated
object, plus the manifest row), then the summary line, then - when the operator
asks for it - the tree that the summary names. The tree is a separate read of
`out/` by the operator, not a printed band; it is sketched here because the
summary line makes a claim about a directory the operator must be able to find.

```text
PHASE  ARTIFACT                        OBJECT
-------------------------------------------------------------
ddl    10_hubs.sql                    HUB_<subject>
ddl    20_links.sql                   LNK_<subject>
load   <object>.sql                   HUB_<subject>
meta   manifest.json                  manifest
-------------------------------------------------------------
Generated <n> files in out for <h> hubs, <l> links, <s> satellites.
```

Band by band:

| Band | Content | Status |
| --- | --- | --- |
| 1 | the artifact table: phase, artifact path, object name | shipped for `ddl` / `load` / `odt`; `--target all` closes in `T7` |
| 2 | exactly one summary line: count of files, the `out` cell, then hubs, links and satellites | shipped; the counts of `--target all` are re-pinned in `T7` |
| 3 | the `out/` tree: `ddl/`, `load/`, `odt/` and `manifest.json` | shipped per target; the `all` closure is `T7`'s |

Determinism is part of the design, not an implementation detail: the same model
and the same snapshot print the same table and the same summary line, with no
clock, no host name and no locale in either (module docstring, section 5).

## 3. States of the surface

| State | Intent | What exists today |
| --- | --- | --- |
| default | the table, then the summary line, nothing else on stdout | shipped |
| many rows | one physical line per record, no wrapping, no page break | shipped |
| empty object set | the table keeps its header; the summary line still states `0 hubs, 0 links, 0 satellites` in words | shipped by the same summary template |
| refused | nothing on stdout, one `Error: ` line on stderr, exit 1, `out/` untouched (atomic publication) | shipped; see `generate-refusals.md` |
| interrupted | staging directory removed, `out/` left exactly as it was, exit 130 | shipped (module docstring, section 5) |
| loading | no progress band: the tree is built in memory, staged beside `out/`, then published in one step | shipped |
| repeated run, same input | byte-identical table, summary line and files | shipped |

## 4. Width behaviour

- 80 columns: the widest row is 69 columns (section 1); the `out` cell is
  clipped to 30 columns, so a long output path shortens with `...` instead of
  pushing the row past the budget.
- 120 and 200 columns: the table keeps its declared widths; it does not grow to
  fill the terminal, so the three bands stay vertically aligned at every width.
- The summary line is a single line at every width; the `out` cell inside it is
  clipped by the same 30-column rule.

## 5. Fail-able check and honest limits

- Checked by machine: the `surface:` marker set, the single `Derived from:`
  locator, and the verbatim `Error: ` strings of the two refusals in the tone
  guide.
- Not checked by machine: the alignment of the three bands and the readability
  of the `out/` tree at 80 columns. `T10b` supplies that evidence by running
  all four `--target` values and recording the observed output at 80, 120 and
  200 columns.
- Not claimed here: that `--target all` already produces the tree of section 11.
  It does not - `T7` closes it, and until then this page is intent.
- Blocked: browser-rendered properties of any page stay
  `blocked (BLK-WEB-RENDER)`; this console surface has none.
