# Design record - the console's questions block

**A record of one console block, not an intent page for a surface.** A `surface:`
marker is reserved for the operator-facing intent pages, so this page carries
none: what it registers is the block a run's open questions are printed in, the
form section 11.5 `R-A-24` freezes, and the three components the inventory now
names for it. `T3a` is the landing that registers it, in the same commit as the
verb that prints it. The three line-class templates are drawn in
[`interaction-guidelines.md`](interaction-guidelines.md) section 3.4; this page
states the block's rules, its states and the measurement they rest on.

Derived from: ### 11.5 Console questions, masking and writer identity (normative)

## 1. What the block is for

A run that blocks on an operator decision or a clarification question stops at a
step boundary, and the questions it waits on are persisted in the store the
console writes. The block is how a person reads them: one verb prints it, and
section 11.5 keeps that single writer, single mask and single key set. Three
clause rules bound this page and nothing here adds to them:

- `R-A-24` fixes the block **character for character** and says what an empty
  register prints;
- `R-A-23` masks a question's text, an option's label, an answer and
  `answered_by` **at write**, and applies the same form again on every line that
  prints them;
- `R-A-25` fixes what the block does when the producer endorsed nothing: no
  marker and no substitute for one.

The operator does not answer in the block. `R-A-20` is the companion rule that
makes that safe: with `--no-stdin` the console never reads standard input, the
run prints `The agent needs operator decisions …` and then the block, and it
exits `1`, exactly as it would on a non-TTY.

## 2. The form, line class by line class

| Line class | What it carries | Anchor |
| --- | --- | --- |
| the header | one constant line per invocation, filling **exactly 80 columns**; its literal is the clause's and this page does not restate it | `R-A-24` |
| the question line | one per open question, prefixed `Q{j}/{n} `, with `j` from 1 and `n` the number of questions, then the question's text masked, clipped and truncated to the budget left by the prefix | `R-A-24`, `R-A-23` |
| the option row | one per option, indented two spaces and shaped `  {j}) {label}`, the label masked, clipped and truncated to the budget left by the prefix | `R-A-24`, `R-A-23` |
| the endorsed row | the same row with the literal ASCII ` (recommended)` appended - fourteen characters, at most one per question | `R-A-24` |
| the unmarked row | the same row and nothing else: no marker, no colour, no weight, no glyph, no singled-out ordinal | `R-A-25` |
| the closing pair | two lines at column 0 naming the reader's next step: `Answer through the operator_delegate in the primary thread;` and `nothing is answered from this command.` - widths 59 and 38, recovered by joining the break with one space | `R-A-24` |
| the empty register | `No open questions for RUN.` and exit `0`; no header, no rows and no closing line | `R-A-24` |

Two properties hold across those classes and are the reason the form is frozen
rather than conventional: **no line is above 80 display columns**, measured one
per code point with a combining mark counting none, and **printable text is
printed as itself in UTF-8, while a control, format or bidi character renders
`?`** (`S1-54`, `RD-472`, `RD-473`). A label typed in French therefore keeps its
accents and its width, and an operator's `awk` and `grep` see what the eye sees.


## 3. The order, and the budget it leaves

The order is **mask, then clip, then truncate**, and it is not an implementation
detail - it is what keeps a masked value whole:

1. **mask** - the stored text arrives already masked, and every printed line
   passes the same form a second time (`R-A-23`);
2. **clip** - collapsing whitespace and dropping control bytes keeps one field on
   one line, before any cut can land inside a masked token;
3. **truncate** - only then is the field shortened to its budget, so a cut can
   never split `***REDACTED***` or leave half a marker.

The budget follows from the order: the header fills the full width, a question
line has `80 - len("Q{j}/{n} ")` to work with, and an endorsed option has
**`80 - len(prefix) - 14`**, because the marker is reserved *before* the label is
truncated. Fourteen is the marker's own width, so an endorsed row and an
unendorsed row of the same label do not print at different widths.

## 4. The states of the block

| State | What the operator sees | Anchor |
| --- | --- | --- |
| nothing open | the one sentence `No open questions for RUN.`, exit `0` | `R-A-24` |
| one question, no endorsement | one question line and its option rows, with no marker anywhere | `R-A-25` |
| one question, one endorsement | the endorsed row ending in ` (recommended)`, and no other row carrying it | `R-A-24` |
| two questions | `Q1/2`, `Q2/2`, each with its own options - the counter is per invocation, not per question | `R-A-24` |
| a label wider than the terminal | the label truncated to its budget, the row still within 80 columns, the marker still intact | `R-A-24` |
| a label in French | its accents printed as themselves, a control or bidi character rendered `?`, the marker intact and the budget respected | `R-A-24` |
| a shaped secret in a label or a question | the masked form of section 16.8 `R-A-03` on every line that prints it | `R-A-23` |
| a register found half-created | one `Error:` line naming the file, and the store's seven tables untouched - the block is not printed at all | `R-A-27` |

## 5. The three components this block registers

The inventory gains exactly three rows, each with all seven state cells in words
(`docs/design/component-inventory.md` section 2): **`recommended-marker`** (the
fourteen-character ASCII marker and its reserved budget), **`option-row`** (the
`  {j}) {label}` line and its truncation) and **`question-block`** (the whole
block, header to closing line, with no line above 80 columns). They are declared
there, not here, and `COMPONENT_NAMES` holds the three names.

## 6. The measurement this record rests on

`MQ1`, declared with its command and its observed output on
[`interaction-guidelines.md`](interaction-guidelines.md) section 3.4, renders
four fixtures through `orchestration.views.questions_text`: two questions with
one endorsement, an unmarked question, a French question with a 300-column text
and a 300-column endorsed label, and an empty register. It observed a header line
of exactly 80 columns, no line above 80 display columns, exactly one marker per
endorsed question and none in the unmarked fixture, the French fixture's accents
and guillemets printed as themselves, the endorsed label's 61 columns plus the
14-character marker, `operator_delegate` once in the closing pair, and the empty
sentence for the empty register.

The in-module half of the clause is the developer's: `display_columns(line) <= 80`
and one marker per endorsed question are asserted where the renderer lives, beside
a decomposed French label that proves the measure is not `len`, and `R-A-23`'s
masking is checked by `AC-46`-shaped probes over a raw byte read of the store.
This page repeats neither as a claim of its own.

## 7. Fail-able check and honest limits

- Checked by machine today: exactly one `Derived from:` locator on this page,
  resolving to exactly one authority heading; the three component names present
  in the inventory's declared set with none of their state cells blank; no
  conformance word on any line carrying a blocked token, here or anywhere else
  under `docs/design/`; and the guide's section 3.4 holding the clause's own
  literals - the marker, the question prefix, the budget formula, the closing
  line and the empty register's sentence - with whitespace collapsed before the
  comparison, so a paraphrase reddens it.
- Measured, not asserted by this page: `MQ1`. Everything else stated above is
  quoted from section 11.5 with its clause id.
- Not claimed: that the header's literal wording is decided here. It is the
  clause's, and this page describes the line's width rather than restating a
  string it does not own.
- Not claimed: anything about a rendered terminal - the code page, the font, or
  where the 80 columns land on a given window. The block's bytes are `R-A-24`'s
  and `MQ1`'s; the rendering is the terminal's.
- Not claimed: that answering is ever done from the console. `R-A-20` and the
  closing line both say otherwise, and this page adds no path.
