# Design intent - the two `generate` refusals

surface: generate-refusals

**Design intent, shipped in `T4`+`T7` (`30482db`).** The two refusals are the two
shapes the generator cannot build: `DB-20`, a standard satellite with no
attribute column, and `DB-23`, a PIT over a multi-active satellite. Both ship as
one `Error: ` line on stderr, exit 1, naming the object from the model. The
wording below is quoted verbatim, not designed here; the byte-identical record
with sample data is `T10b`'s as-built page.

Derived from: ## 5. CLI commands

## 1. The two refusals, quoted

| # | Defect | When the line is emitted | The line as the code emits it | Source |
| --- | --- | --- | --- | --- |
| R1 | `DB-20` | a selected standard satellite with no attribute column | `Error: acp_model.yaml: satellite {name} has no attribute column` | `acpgen/sqlgen.py`, `SATELLITE_NO_ATTRIBUTE_TEXT` |
| R2 | `DB-23` | a PIT that lists a multi-active satellite | `Error: acp_model.yaml: multi-active {satellite} in pit {pit}` | `acpgen/sqlgen.py`, `PIT_MULTI_ACTIVE_TEXT` |

Both were measured end to end (M12, M13): `acpgen generate --target all` printed
exactly that line on stderr, exited 1, and wrote no `out/` - only the console log
`acpgen.log`. `acpgen validate` on the same model printed the identical line and
exited 1, and that agreement is the point of the design: one list,
`sqlgen.refusals`, feeds both commands, so a model that validates cannot fail
generation on this class, and a model that fails generation cannot validate
clean. `tests/test_acpgen_sql_validity.py` asserts the pair on both surfaces with
a planted-violation control.

The shape of the line is the model file, then the object, then the fact.
`acp_model.yaml: satellite <NAME> has no attribute column` names the file to
edit and the object to fix. R2 names both objects, because the fix may be either
the satellite's type or the PIT's membership, and the operator is the one who
knows which the model meant.

Two precondition refusals share the surface and are quoted in the tone guide
with the rest of the emitted templates: `acp_model.yaml` absent (measured M4),
and the metadata snapshot of the source schema absent. The added refusal fires
**before** the snapshot is read, before anything is built and before anything is
written, so a model carrying both a `DB-20` shape and a missing snapshot reports
`DB-20` - the model is the thing the operator can fix without leaving the
command.

## 2. Shape of the surface

```text
$ acpgen generate --target all
Error: acp_model.yaml: satellite SAT_CUSTOMER_CDC has no attribute column
$ echo $?
1
$ acpgen generate --target all
Error: acp_model.yaml: multi-active SAT_CUSTOMER_CDC in pit PIT_CUSTOMER
$ echo $?
1
```

Both blocks are the measured output of M12 and M13, with the synthetic fixture
name the measurement used.

Rules of the shape, each anchored in the authority:

| Rule | Intent | Anchor |
| --- | --- | --- |
| one line | never a traceback, never a multi-line explanation, never a stack excerpt | section 5.2 item 1 and item 2 |
| stderr only | stdout stays empty, so a caller can pipe stdout without filtering prose | section 5.2 item 1 |
| fixed prefix | `Error: ` - exactly one space after the colon, stripped of a doubled prefix | section 5.2 item 2 |
| plain ASCII | no colour, no glyph, no box drawing, `...` for truncation | section 5.2 item 5 |
| at most 80 columns | a long object name is sanitised and clipped before it is printed | section 5.2 item 8 |
| names the file and the object | the line starts with `acp_model.yaml:` and then names what to fix | the copy itself, and section 5.2 item 2 for the prefix |
| one refusal at a time | the first pair in model order is reported, so the operator fixes one thing and re-runs | `sqlgen.refusals`, model order |
| nothing written | a refusal leaves `out/` absent, or exactly the previous tree | `acpgen/generate.py` module docstring |
| exit 1 | a reported failure, not command-line misuse | section 5, exit-code table |

## 3. States of the surface

| State | Intent | What exists today |
| --- | --- | --- |
| R1, `DB-20` | one line, exit 1, no `out/`, no staging directory left behind | shipped; measured M12 |
| R2, `DB-23` | one line naming the satellite and the PIT, exit 1, no `out/` | shipped; measured M13 |
| both shapes in one model | the first pair in model order, one line, no list to read through | shipped (`sqlgen.refusals`, model order) |
| the same model through `validate` | the identical line and exit 1, so the two commands never disagree | shipped; measured M12 and M13 |
| precondition: no model | `Error: acp_model.yaml is missing.` | shipped; measured M4 |
| precondition: no snapshot | one line naming the relative snapshot path and the command that creates it | shipped |
| a message carrying a control byte or a non-ASCII character | the byte becomes `?` and the line is clipped to 74 columns, so a refusal can never carry a colour sequence | shipped (`presentation.sanitize`) |
| no refusal | the table and the summary line of `generate-summary.md` | shipped |

There is no hover, no focus and no pointer on this surface: it is one plain
console line. Those three state cells are recorded as not applicable in the
component inventory, never left blank.

## 4. Tone, in the guide

The full tone guide - the rule set, the eight tone sentences and every emitted
template, these two included - is `interaction-guidelines.md` section 3, and it
quotes each template verbatim. The two rules that matter most here: name the
object the operator must fix; never blame the operator and never print a path or
a credential.

## 5. Fail-able check and honest limits

- Checked by machine: the `surface:` marker set, the single `Derived from:`
  locator, and the presence in the tone guide of every template the three
  console modules raise with a literal message. These two are formatted in
  `acpgen/sqlgen.py` rather than written inside a call, so the guide carries
  them by hand and the page quotes them from the same two constants.
- Checked in-process since `T4`+`T7`: both pairs on both surfaces, with a
  planted-violation control that must redden (`tests/test_acpgen_sql_validity.py`).
- Not checked by machine: whether the tone is calm and actionable. That is a
  review judgement, bounded by the verbatim-string check.
- Not claimed: that the printed line matches this page band for band with sample
  data. That is `T10b`'s as-built record, and the object names move with the
  model, so this page states the templates and not a rendering.
- Blocked: nothing on this surface. The browser-rendered properties recorded as
  `blocked (BLK-WEB-RENDER)` in the checklist belong to the two GUI pages.
