# Design intent - the two `generate` refusals

surface: generate-refusals

**Design intent - the copy is not shipped.** Both refusals exist in the code at
`fed055d`; their wording is quoted verbatim below, not designed here. What this
page fixes is their *shape*: one line, on stderr, naming what is missing and
what to do next, with `out/` untouched. The copy that `T4`/`T7` add for the
`--target all` closure is intent and is not invented here.

Derived from: ## 5. CLI commands

## 1. The two refusals, quoted

The two precondition refusals of `generate`. Both are one `Error: ` line on
stderr, exit 1, and no file written.

| # | When | The line as the code emits it | Source |
| --- | --- | --- | --- |
| R1 | `acp_model.yaml` is absent from the workspace | `Error: acp_model.yaml is missing.` | `acpgen/generate.py`, `GENERATE_MODEL_MISSING` |
| R2 | the metadata snapshot of the model's source schema is absent | `Error: metadata/<schema>.json is missing; run acpgen discover first` | `acpgen/generate.py`, `GENERATE_SNAPSHOT_MISSING` |

R1 was measured end to end (M4): in an empty directory,
`generate --target all` printed exactly that line on stderr, exited 1, and
created no `out/`. The only file it wrote was the console log `acpgen.log`,
which every command writes in its working directory.

Two adjacent refusals belong to the same surface but are **not** among the two
above; they are quoted in the tone guide with the rest of the emitted
templates: the schema-mismatch refusal and the two `--target` refusals of
`GENERATE_TARGET`, whose CLI form is unreachable because the parser restricts
`--target` to four values first (measured M5, exit 2 with the argparse pair of
section 5.2 item 3).

## 2. Shape of the surface

```text
$ acpgen generate --target all
Error: acp_model.yaml is missing.
$ echo $?
1
```

Rules of the shape, each anchored in the authority:

| Rule | Intent | Anchor |
| --- | --- | --- |
| one line | never a traceback, never a multi-line explanation, never a stack excerpt | section 5.2 item 1 and item 2 |
| stderr only | stdout stays empty, so a caller can pipe stdout without filtering prose | section 5.2 item 1 |
| fixed prefix | `Error: ` - exactly one space after the colon, stripped of a doubled prefix | section 5.2 item 2 |
| plain ASCII | no colour, no glyph, no box drawing, `...` for truncation | section 5.2 item 5 |
| at most 80 columns | a long path is sanitised and clipped before it is printed | section 5.2 item 8 |
| names the recovery | R2 says which command fixes it; R1 names the file to create | section 5.2 item 2 by analogy, and the copy itself |
| nothing written | a refusal leaves `out/` absent, or exactly the previous tree | `acpgen/generate.py` module docstring |
| exit 1 | a reported failure, not command-line misuse | section 5, exit-code table |

## 3. States of the surface

| State | Intent | What exists today |
| --- | --- | --- |
| R1, no model | one line, exit 1, no `out/`, no staging directory left behind | shipped; measured M4 |
| R2, no snapshot | one line naming the relative snapshot path and the command that creates it | shipped |
| stale snapshot for another schema | one line naming the file and both schema names | shipped (`GENERATE_SNAPSHOT_SCHEMA`) |
| a message carrying a control byte or a non-ASCII character | the byte becomes `?` and the line is clipped to 74 columns, so a refusal can never carry a colour sequence | shipped (`presentation.sanitize`) |
| no refusal | the table and the summary line of `generate-summary.md` | shipped |

There is no hover, no focus and no pointer on this surface: it is one plain
console line. Those three state cells are recorded as not applicable in the
component inventory, never left blank.

## 4. Tone, in the guide

The full tone guide - the rule set, the eight tone sentences and every emitted
template including these two - is `interaction-guidelines.md` section 3, and it
quotes each template verbatim. The two rules that matter most here: say what is
missing and which command supplies it; never blame the operator and never print
a path or a credential.

## 5. Fail-able check and honest limits

- Checked by machine: the `surface:` marker set, the single `Derived from:`
  locator, and the presence of both templates, verbatim, in the tone guide.
- Not checked by machine: whether the tone is calm and actionable. That is a
  review judgement, bounded by the verbatim-string check.
- Not claimed: that `T4`/`T7`'s new refusal copy is written yet. It is not.
- Blocked: nothing on this surface. The browser-rendered properties recorded as
  `blocked (BLK-WEB-RENDER)` in the checklist belong to the two GUI pages.
