# As built - the two `generate` refusals

as-built: generate-refusals

**As built at `0794e92`.** Two refusals guard the generator: the two the
generator itself raises for a model it cannot build (`DB-20`, `DB-23`, landed by
`T4`), and the missing-model precondition the command meets first. Both
`validate` and `generate` print the `T4` pair, byte for byte, and exit `1`; the
demo captures both streams of each so a drift in one command alone reddens.

Derived from: ### 10.3 Load patterns

## 1. The four command pairs, captured

`DB-20` - a standard satellite with no attribute column stores one constant
`HASHDIFF`, so the comparison of section 10.3 could never become true again:

```text
Error: acp_model.yaml: satellite SAT_ORDER_PRODUCT_LINE has no attribute column
```

`DB-23` - a PIT addresses one row per `(hash key, LOAD_DTS)` pair, and a
multi-active satellite holds several, so the pair cannot address them:

```text
Error: acp_model.yaml: multi-active MSAT_CUSTOMER_EMAIL in pit PIT_CUSTOMER_MAIL
```

The precondition, in a workspace with no model at all:

```text
Error: acp_model.yaml is missing.
```

## 2. Which command prints which

| Refusal | `acpgen validate` | `acpgen generate --target all` | Exit | Captured |
| --- | --- | --- | --- | --- |
| `DB-20` `SATELLITE_NO_ATTRIBUTE` | the same line | the same line | `1` | `expected/07`, `08` |
| `DB-23` `PIT_MULTI_ACTIVE` | the same line | the same line | `1` | `expected/09`, `10` |
| `GENERATE_MODEL_MISSING` | n/a | `Error: acp_model.yaml is missing.` | `1` | `expected/11` |

The demo compares the two streams of each pair and prints
`demo: validate/generate refusal parity: identical`. A model that can be built
is not refused: the same fixture without the defect prints
`acp_model.yaml is consistent: 2 tables, 1 hub, 2 satellites, 0 pits.` from
`validate`, and `generate` writes the seventeen-file tree of
`../as-built/generate-summary.md`.

## 3. Shape of the surface, as built

| Rule | As built | Anchor |
| --- | --- | --- |
| one line | never a traceback, never a stack excerpt | section 5.2 items 1 and 2 |
| stderr only | stdout stays empty on the run, so a caller can pipe stdout | section 5.2 item 1 |
| fixed prefix | `Error: ` with exactly one space after the colon | section 5.2 item 2 |
| plain ASCII | no colour, no glyph, no box drawing | section 5.2 item 5 |
| at most 80 columns | the longest of the five lines measures 80 columns, the shortest 33 | the demo's width report, `../review.md` §3 |
| names the recovery | the `T4` pair names the model file and the offending object; the precondition names the file to create | the copy itself |
| nothing written | `out/` absent, or exactly the previous tree | `acpgen/generate.py`, the staged publication |
| exit 1 | a reported failure, not misuse | section 5, the exit-code table |

## 4. Why a refusal and not a finding

`validate` reports findings as `ERROR <CODE>  <message>` rows on **stdout**
(section 5.2 item 4). A refusal is not a finding: it says the model cannot be
built at all, so both commands put the same line on the **error** stream and
print no report. A model that validates can therefore never later generate a
wrong artifact, and a model that generates was never refused.

## 5. The intent page after the `a1ac68c` correction

`../generate-refusals.md` was corrected at `a1ac68c` and now opens
"Design intent, shipped in `T4`+`T7` (`30482db`)". Measured in the current tree,
the two statements this record first called stale are closed, and the naming
question is answered by that page rather than left to the plan:

| The first intent page said | The intent page says now | What this record captures |
| --- | --- | --- |
| R1 is the missing model and R2 the missing snapshot, so "the two `generate` refusals" are preconditions | R1 is `DB-20` and R2 is `DB-23`, each with its template string and its source constant (`SATELLITE_NO_ATTRIBUTE_TEXT`, `PIT_MULTI_ACTIVE_TEXT`), which is the pair `T4` delivered | the four streams of §1 and §2, and the parity that makes the two commands print one identical line |
| `T4`/`T7`'s copy is not yet written | every row of its states table says the state ships, three of the eight naming the producer (`presentation.sanitize`, `sqlgen.refusals`) or the measurement | `expected/07` to `expected/11`, re-derived by the demo |
| the preconditions are "the two refusals" of the surface | they moved into that page's states table as preconditions, where this record also keeps them (`Error: acp_model.yaml is missing.`) | §1's third fence and the `expected/11` capture |

So the intent page and this record now agree on all three points, the norm home
being section 10.3 for the two generator refusals and section 5.2 for their
shape. `../review.md` `FR-4` records the finding and its closure at `a1ac68c`.

## 6. What is a check and what is a judgement

- Checked by machine: the demo's recursive diff and the parity comparison, the
  marker set, the single `Derived from:` locator, and the byte-identity of every
  fence line with a declared source. `tests/test_acpgen_generate_ddl.py` asserts
  the two-command parity independently of this demo.
- A review judgement, not an assertion: whether the copy is calm and actionable.
  `T1`-`T8` of `../interaction-guidelines.md` §3.2 bound it, and the strings
  themselves are quoted, not written, here.
- Not claimed: that the refusal copy of a later generator change is recorded on
  this page. It is not; this page records `0794e92`.
