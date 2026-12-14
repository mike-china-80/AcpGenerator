# Interaction guidelines - keys, tone, timings

**Quoted evidence, plus design intent for what is still open.** Four of the five
surfaces ship today: the `select` prompt in `T6` (`6f8a69c`) and the two loopback
pages in `T5` (`8f7dca8`), and the `generate` summary and its refusals with the
generator. Every row below therefore says what exists, not what was planned; the
byte-level as-built record stays `T10b`'s.

Derived from: ### 5.1 Global options (v2.3 — normative)

## 1. Keyboard shortcut map

Three kinds of row, and the status column is the point of the table: a binding
either exists in the authority's global options (and is quoted from the code), or
is frozen in the authority's section 7 and shipped by `T6`, or belongs to the
browser and cannot be observed in-process.

| Key or gesture | Surface | Effect | Status |
| --- | --- | --- | --- |
| `-h`, `--help` | every console surface | prints the help page and exits 0; accepted at the top level and on every subcommand | exists: section 5.1; measured M2 |
| `--version` | every console surface | prints `acpgen 2.3.0` and exits 0, running nothing | exists: section 5.1; measured M10 |
| `--verbose` / `--no-verbose` | every console surface | raises the console level to DEBUG; accepted before and after the subcommand | exists: section 5.1 |
| interrupt (Ctrl+C) | every console surface | the command stops and exits 130 | exists: `acpgen/cli.py` catches the interrupt and returns the 130 code; section 5 |
| `text`, `Backspace` | the `select` prompt | the pattern line: a printable character narrows the listing to the objects whose name carries the pattern, `Backspace` deletes the last character | frozen: section 7 `R-A-11`; shipped in `T6` (`6f8a69c`) |
| `Up` | the `select` prompt | moves the row cursor one row up, without changing the selection | frozen: section 7 `R-A-11`; shipped in `T6` (`6f8a69c`) |
| `Down` | the `select` prompt | moves the row cursor one row down, without changing the selection | frozen: section 7 `R-A-11`; shipped in `T6` (`6f8a69c`) |
| `Tab` | the `select` prompt | selects, or deselects, the row under the cursor | frozen: section 7 `R-A-11`; shipped in `T6` (`6f8a69c`) |
| `Enter` | the `select` prompt | writes `tables[].selected` and returns | frozen: section 7 `R-A-11`; shipped in `T6` (`6f8a69c`) |
| `Esc` | the `select` prompt | returns without writing `acp_model.yaml` | frozen: section 7 `R-A-11`; shipped in `T6` (`6f8a69c`) |
| Tab, Shift+Tab | the two loopback pages | moves the browser's focus between the single link and the browser chrome | browser-side, `blocked (BLK-WEB-RENDER)` |
| Enter | the two loopback pages | follows the focused link | browser-side, `blocked (BLK-WEB-RENDER)` |

Reading rules:

- The prompt's keys are **not decided on this page**: Part B section 7 is their
  norm home and `R-A-11` froze them at `T1b-1a`, which is why the rows above
  quote seven keys and describe the six gestures the prompt has. A key added
  here and absent there, or the reverse, is a defect of this page.
- The set-equality assertion "the map's keys equal the key set of Part B section
  7" is therefore live: `tests/test_design_checklist.py` evaluates it in both
  directions, and the skip that named `T1b-1a` is retired.
- No row above binds a shortcut to a single printable character: the prompt's
  first row is text entry into a focused field, and the other five are
  `Backspace`, `Up`, `Down`, `Tab`, `Enter` and `Esc`. Section 2.1.4 of WCAG 2.2
  (character key shortcuts) therefore has nothing to constrain today, and
  `T10b`'s hands-on record observes the prompt itself, not this page.

## 2. Keyboard-only operation and focus order

- Console: every surface is driven by arguments and keystrokes only; there is no
  pointer, so keyboard-only operation is complete by construction (measured M2:
  `python -m acpgen --help` exits 0 with no input device involved).
- The `select` prompt: one focus loop inside the prompt - the pattern line, the
  table cursor and the footer. No nested mode, no dialog and no trap: cancel
  leaves from any position.
- Pages: two documents, one link each, no form and no script. The reading order
  is the document order, and the navigation band precedes the main region so the
  first thing the keyboard meets is the way to the other page.

## 3. Error-message tone guide

### 3.1 The shape

Every console refusal of the two surfaces is one line, on stderr, and follows
the same five rules, all anchored in the authority:

1. it starts with `Error: ` - exactly one space after the colon (section 5.2
   item 2), and never a doubled prefix;
2. it is plain ASCII with no escape byte and no non-ASCII character, and
   `presentation.sanitize` turns any offender into `?` (section 5.2 item 5);
3. it is at most 80 display columns, clipped to 74 for the message part
   (section 5.2 item 8);
4. stdout stays empty, so a caller can pipe stdout without filtering prose
   (section 5.2 item 1);
5. it exits 1 for a reported failure and 2 for command-line misuse, whose
   `usage:` pair is the one declared exception (section 5.2 item 3).

### 3.2 The tone

| # | Rule | Why |
| --- | --- | --- |
| T1 | name the missing thing, then the command that supplies it | the operator's next action is in the line, not in a document |
| T2 | write the actor as the file or the value, never as the person | "acp_model.yaml is missing." names the fact, not a fault |
| T3 | no blame, no surprise, no exclamation | a refusal is a normal outcome, not an incident |
| T4 | never print a local path, a credential, a token or a driver message | section 14 bounds the one exception, `VERBOSE-DIAG`, to the verbose console stream |
| T5 | keep the sentence in the present tense and the indicative mood | "is missing", not "could not be found" |
| T6 | one sentence, one full stop, no trailing ellipsis | the line is clipped mechanically, never rhetorically |
| T7 | a value in the message is quoted exactly as the code holds it, with no reformatting | the operator can search the tree for it |
| T8 | a refusal that names a count names it as a numeral, never as a word | the count is data, and data is compared, not read aloud |

### 3.3 Every template these surfaces emit, verbatim

Seventeen template rows are emitted by the console surfaces at `0794e92`:
fifteen raised inside the three console modules (nine by `select` - eight in
`acpgen/selection.py`, one in `acpgen/presentation.py` - and six by `generate` in
`acpgen/generate.py`), plus two carried by the shared refusal list of
`acpgen/sqlgen.py` and raised with the same code and message by both `generate`
and `validate`. Sixteen distinct texts, because one of them is used by both
commands. Each is quoted below with the `Error: ` prefix the operator sees. A
template in braces is a placeholder the code fills at run time; the "reachable"
column says whether a CLI invocation can produce it today.

| Code | Template as emitted on stderr | Reachable from the CLI today | Tone note |
| --- | --- | --- | --- |
| `GENERATE_MODEL_MISSING` | `Error: {MODEL_FILE} is missing.` | yes - measured M4 prints `Error: acp_model.yaml is missing.` | T2, T5: the file, then nothing else; the next step is obvious from the command the operator just ran |
| `GENERATE_SNAPSHOT_MISSING` | `Error: {relative} is missing; run acpgen discover first` | yes, once a model exists | T1: names the file and the command in one line |
| `GENERATE_SNAPSHOT_SCHEMA` | `Error: {relative} holds schema {found.schema}, not {schema}` | yes, once a model exists | T7: both values quoted as held, so the operator can compare them |
| `GENERATE_TARGET` | `Error: unknown --target value: {name}` | no - the parser restricts `--target` to four values first and exits 2 with the `usage:` pair | T7: the offending value is quoted verbatim |
| `GENERATE_TARGET` | `Error: no generation phase was requested` | no - no CLI path reaches it | T6: one sentence, no ellipsis |
| `GENERATE_TARGET_UNBUILT` | `Error: --target {name} is not implemented in this build` | no - the unbuilt set is empty today | T5, T6: states the limit of the build, nothing more |
| `SELECTION_FILE_MISSING` | `Error: {Path(str(selection_name)).name} is missing.` | yes | T2, T7: the base name only, never the resolved path |
| `SELECTION_UNKNOWN_KEY` | `Error: selection file has an unknown key: {sorted(unknown)[0]}` | yes | T7: one key named, so the operator can fix one thing at a time |
| `SELECTION_PATTERN_INVALID` | `Error: selection key {key} must be a list of patterns` | yes | T1: says which key and what shape it takes |
| `SELECTION_PATTERN_INVALID` | `Error: selection key {key} holds an empty pattern` | yes | T1: the same shape, one level deeper |
| `SELECTION_SNAPSHOT_MISSING` | `Error: {relative} is missing; run acpgen discover first` | yes | T1: identical wording to the generation surface, on purpose |
| `SELECTION_SNAPSHOT_MISSING` | `Error: no metadata snapshot; run acpgen discover first` | yes | T1: the case where there is no name to give |
| `SELECTION_SNAPSHOT_AMBIGUOUS` | `Error: {len(candidates)} snapshots in {METADATA_DIR}/; name one in {MODEL_FILE}` | yes | T8: the count is a numeral; the file to edit is named |
| `SELECTION_KIND_INVALID` | `Error: unknown kind {kind}; use view, table or all` | no - the parser restricts `--kind` to three values first | T7: the accepted values are named in the line |
| `SATELLITE_NO_ATTRIBUTE` | `Error: acp_model.yaml: satellite {name} has no attribute column` | yes - measured M12, and `validate` prints the identical line | T1, T7: the file, then the object, then the fact - the three things the operator needs to fix the model |
| `PIT_MULTI_ACTIVE` | `Error: acp_model.yaml: multi-active {satellite} in pit {pit}` | yes - measured M13, and `validate` prints the identical line | T1, T7: both objects named, because either one may be the fix |
| `INTERACTIVE_TTY_REQUIRED` | `Error: this command needs a terminal; run it without --interactive` | yes - measured M3 | T1: names the terminal and the alternative invocation |

The row this guide carried for `SELECTION_INTERACTIVE_UNAVAILABLE` is gone:
`T6` implemented the prompt, so the code no longer emits that line and a guide
that quoted it would document a refusal nobody can meet.

Two consequences worth knowing, both measured:

- two of the seventeen are unreachable from a CLI invocation because the parser
  refuses the value first (`--kind`, `--target`); they are still quoted here
  because an in-process caller can raise them, and because the guide's rule is
  that no emitted template is left undocumented;
- the loopback pages emit **no** `Error: ` string at all: section 20.2 V13
  returns a short generic body naming the status code. The `gui` command that
  serves them emits one line of its own for a bad port,
  `Error: --port must be between 1 and 65535; got 70000` (measured M11, exit 2),
  and quotes it on `gui-root.md`; the CLI default that used to answer
  `acpgen gui` with `Error: gui is not implemented in this build` no longer
  answers that command.

### 3.4 The console's questions block, three templates

The block of section 11.5 `R-A-24` is the one console output here that is not a
refusal: a run that blocks on an operator decision or a clarification question
prints it, and the operator reads it before answering through the
`operator_delegate`. Its line classes are frozen, so the drawings below are
**templates**, not examples - every literal in them is the clause's, and this
page decides none of them. The three tables of section 3.3 stay the only place
where a refusal is quoted verbatim; this block is printed on standard output and
refuses nothing.

**Template 1 - the header line, printed once per invocation.** A constant line
filling exactly 80 columns:

```text
{the constant header line, exactly 80 columns}
```

**Template 2 - one question line per question.** `j` runs from 1 and `n` is the
number of open questions:

```text
Q{j}/{n} {question text, masked, clipped, truncated to this line's budget}
```

**Template 3 - one option row per option.** Two spaces, the option's own ordinal,
`) `, then the label; the endorsed option appends the literal ASCII marker and
the others do not:

```text
  {j}) {label, masked, clipped, truncated to the budget} (recommended)
  {j}) {label, masked, clipped, truncated to the budget}
```

The rules the templates cannot draw, all quoted from the clause:

- **The order is mask, then clip, then truncate.** `R-A-23` masks at write and
  again at every print, so a shaped secret never reaches a cut; `R-A-24` fixes
  the order, which is why a truncated label ends in the code's ASCII ellipsis and
  never in half a masked token.
- **The marker is reserved before truncation.** An endorsed label's budget is
  `80 - len(prefix) - 14`, so the fourteen-character marker is never the part
  that is cut, and the row still ends on its full stop.
- **Printable UTF-8, and no line above 80 display columns.** A printable
  character - a French accent, a typographic dash, a guillemet - prints as
  itself, so a label typed in French keeps its accents; a control, format or
  bidi character renders `?`, because a question may not reorder its own row
  (`S1-54`). A display column is one per code point with a combining mark
  counting none (`RD-473`).
- **At most one marker per question.** `R-A-24` allows one ` (recommended)`, and
  `R-A-25` says what the unmarked case is: no marker and no substitute for one,
  because a colour, a weight, a glyph or a singled-out ordinal would each be a
  claim the data does not carry.
- **The closing pair names the reader's next step**, and it is the last two lines
  of the block at column 0, of widths 59 and 38: `Answer through the
  operator_delegate in the primary thread;` then `nothing is answered from this
  command.` The sentence is one of 98 columns and the pair recovers it, so the
  block reads `Answer through the operator_delegate in the primary thread;
  nothing is answered from this command.` across those two lines.
- **An empty register is its own sentence**, `No open questions for RUN.`, and
  the verb exits 0 - there is no block, no header and no closing line to print.

Measured, so the templates are not prose: a four-fixture probe (two questions
with one endorsement; an unmarked question; a French question with a 300-column
text and a 300-column endorsed label; an empty register) rendered through
`orchestration.views.questions_text` under the acceptance host.

| Id | Command | Observed |
| --- | --- | --- |
| MQ1 | the four-fixture probe over `views.questions_text(store, "RUN-1")` | header line 80 columns; longest line 80 display columns and no line above it; exactly one ` (recommended)` in each endorsed fixture and 0 in the unmarked one; printable UTF-8 in all four, so the French fixture keeps every accent and guillemet while a control or bidi character renders `?`; the endorsed label given `80 - 5 - 14 = 61` columns plus the 14-character marker; the closing pair of 59 and 38 columns carrying `operator_delegate` exactly once; the empty register printing `No open questions for RUN.` |

What this section does not claim: that a particular terminal paints those 80
columns the same way, or that a font renders the ASCII marker as anything but the
fourteen characters it is. The block's bytes are the clause's and MQ1's; the
terminal's rendering is nobody's to promise from here.

## 4. Animation timings

**Not applicable.** There is no animation, no transition, no spinner and no
progress indicator on any of the five surfaces, so no timing exists to specify.

The evidence is a grep for the escape byte, which is what a terminal animation,
a colour change or a spinner would need:

```text
$ grep -rlP '\x1b' acpgen/presentation.py acpgen/selection.py \
$ echo $?
1
```

No file matched (M1), and the only mention of the byte under `acpgen/` is the
guard that rejects it (`acpgen/presentation.py:49`, `if code == 0x1B or code >
0x7E:`, the second command of M1). On the pages, section 20.2 V12 forbids a
script and an image and V11 sends
`Content-Security-Policy: default-src 'none'`, so the document cannot animate;
whatever motion a browser adds is browser-side and recorded as
`blocked (BLK-WEB-RENDER)`.

If a later surface needs motion, this section gains a table of durations and an
easing curve, and the ESC grep stops being the evidence.

## 5. Fail-able check and honest limits

- Checked by machine: every template of section 3.3 is present verbatim, so an
  emitted refusal that the guide does not quote reddens
  `tests/test_design_checklist.py`; the five sentences of section 6.1 are read
  back out of `orchestration/web/assets/app.js` and compared with this guide in
  both directions, so a wording that drifts in the script and a quotation that
  drops out of the guide each redden the same check; the `surface:` and
  `Derived from:` checks of
  this page; and the equality between section 1's key set and the key set of
  Part B section 7, which that module evaluates in both directions.
- Not checked by machine: whether the tone is good. T1 to T8 are review
  criteria, bounded by the verbatim-template check above.
- Checked by machine, in the other direction: this page may not call a surface
  that ships unshipped, and the three shipped pages are pinned to the task that
  landed them.
- Not claimed: that the prompt's labels and empty sentences are decided on this
  page. They are not; the authority's section 7 states them and `T6` implemented
  them.

## 6. The orchestrator console (v2.4.0, `surface`-free: it is a section, not a page)

The console of `spec/orchestrator_gui.md` adds one refresh control, one live
region, one confirmation and two timing rules. The literals below are the ones
the served markup carries; `tests/test_web_hygiene.py` asserts them from the
stylesheet and the script, and `tests/test_web_pages.py` from the documents.

**Refresh timing.** The poll is one second (`R-OG-5.2`), it runs **only** while
the `Auto-refresh` toggle reads `aria-pressed="true"`, and switching the toggle
off stops the interval. A page without the toggle polls nothing: `/profiles`,
`/profiles/{id}`, `/providers` and `/ollama` carry no auto-refresh control. Since
`I2b` of v2.5.0 the two provider documents carry their own delivered action
buttons (`R-OG-12.6`, `R-OG-13.3`), which act once, on a confirmed click, and
never poll.

**The usage half of a provider card (`I2b`, v2.5.0).** One line states the source
and the time of the reading - `Read from <source> at <time>.` - and one line per
recorded window states its name, a native `<meter>` carrying the same value, the
percentage as text and, when the provider gave one, the reset date. An exhausted
window states `exhausted, refused <date>` and draws no meter. A provider with no
reading states its reason in text and draws no gauge (`R-OG-17.3`), and a
provider that publishes no percentage states the hub's own measure with the word
`estimate` (`R-OG-12.5`).

**A control that cannot act (`R-OG-13.5`).** It renders as a `<button disabled>`
immediately followed by `Disabled: <reason>` in text. It is never an inert span
that still looks pressable, and never a `not in this build` row: `S1-46` retired
those five rows, and the check that proved their order now proves their absence.
The model actions' confirmation names the model and, for a download, its size in
gigabytes - `Confirm download for model <name> (<size>)?` (`R-OG-13.3`).

**The live region.** `aria-live="polite"`, `aria-atomic="true"`, empty in the
served markup, and written **only** when a state changes - a step moved, a run
finished, an action returned, an error - never on the tick. The `Updated hh:mm:ss
UTC` timestamp sits outside it, so the clock is not announced.

**Reduced motion.** `@media (prefers-reduced-motion: reduce)` sets `transition:
none` and `animation: none` for every element; the console declares no other
motion.

**Focus.** Every control the console serves takes the one ring: `input`,
`summary`, `textarea`, `select`, `a` and `button` at `:focus-visible` carry a 3 px
outline at a 2 px offset (`app.css` lines 436 to 443) and no rule resets it - the
`<summary>` of the launch page's closed "Models per role" section included
(`R-OG-20.6`). The confirmation dialog opens on **Cancel** and
closing it returns focus to the button that opened it; a refresh moves no focus.

**Targets.** `nav a`, `summary`, `button` and `a` carry `min-height: 24px` and
`min-width: 24px` with a `0.25rem 0.5rem` padding (`app.css` lines 232 to 240), so
the `<summary>` that opens the closed section is a 24x24 target rather than a bare
line of text (SC 2.5.8, `R-OG-20.6`); whether the browser paints it at that size
is `blocked (BLK-WEB-RENDER)`.

**Keys.** The console binds no shortcut of its own: a browser tab order over the
skip link, the navigation, the toggle and the page's own controls is the whole
keyboard surface, and `2.4.3` is asserted by declaring no positive `tabindex`.

**The confirmation.** One `<dialog id="confirm">`, titled `Confirm this action`,
whose copy names the verb and the run - `Confirm <verb> for run <run id>?` - and
whose two buttons read `Cancel` and `Confirm`. `Cancel` takes the focus when the
dialog opens and closing it returns focus to the button that opened it, so the
safe choice is the default (`R-OG-8.1`).

**Error templates.** The console's own refusals, quoted verbatim:

| Template | Where |
| --- | --- |
| `Error: the host-side write service is unavailable.` | a mutating row with the service absent (`R-OG-8.6`) |
| `Error: the console page could not bind its loopback port.` | a bind that fails after the gate admitted the store |
| `Error: the host-side write service could not bind its loopback port.` | the service's own bind |
| `Error: The host-side write service already holds service.sock.` | a second `serve` on the same root |

The service's sentences are its own and carry the reason after the colon, so the
served page never invents wording:

| Template | Where |
| --- | --- |
| `The host-side write service is unavailable: this host has no AF_UNIX. Start the console from WSL, where it does.` | `bridge.REFUSAL_FAMILY`, no family on this host (`RD-66`) |
| `The host-side write service is unavailable: no endpoint at the declared path.` | `bridge.REFUSAL_ABSENT`, nothing listening |
| `The host-side write service is unavailable: the endpoint refused the connection.` | `bridge.REFUSAL_UNREACHABLE`, the endpoint refused, or a peer that timed out |
| `The request line is too long for the service.` | `bridge.REFUSAL_TOO_LARGE`, one line over `MAX_REQUEST_BYTES` |

### 6.1 The error tone of a web action

Five sentences carry an action's outcome on the console, and every one of them is
composed by the script rather than by the page: `orchestration/web/assets/app.js`
builds them from the reply, so the wording is code copy and this guide quotes it
rather than deciding it. The tone rules of section 3.2 hold here as they hold for
a console refusal: the actor is the action and never the operator (T2), the value
is quoted exactly as the service sent it (T7), and the sentence ends on one full
stop (T6).

Two destinations exist and they are not interchangeable. The three `answered`
sentences go to the one live region, `#live`, which is the console's single
announcement path (`R-OG-4.5`, `4.1.3`). The two `could not act` sentences go to
the node that owns the action's own result - `#model-result` for a model,
`#launch-result` for a launch - because the operator's next move differs: one is
a card to retry, the other is a run that was never created.

| Sentence, verbatim as the script writes it | Where it appears, and the placeholder it carries |
| --- | --- |
| `The provider action answered ` | the live region, from `reportProvider` (`app.js` line 191), when a `Test` reply carries no count. The placeholder is `reply.code`, followed by a full stop - the service's own code, never a paraphrase of it |
| `The model action answered ` | the live region, from `reportModel` (line 206), on every model reply that carries no applied record, after the `#model-result` paragraph has said the action could not act. The placeholder is `reply.code`, followed by a full stop |
| `The launch answered ` | the live region, from `reportLaunch` (line 263), when a launch reply carries no run, after `#launch-result` has said the launch could not act. The placeholder is `reply.code`, followed by a full stop |
| `The action could not act: ` | the `#model-result` paragraph, from `reportModel` (line 204), on a model reply this build cannot apply. The placeholder is `reply.error` when the reply carries one and `reply.code` otherwise, followed by a full stop: the service's reason first, its code second |
| `The launch could not act: ` | the `#launch-result` paragraph, from `reportLaunch` (line 261), on a launch reply that creates no run. The placeholder is `reply.error` when the reply carries one and `reply.code` otherwise, followed by a full stop |

Three consequences worth stating, all read from the script:

- **The launch page composes the third sentence and drops it.** `announce()`
  returns early when `#live` is absent, and the served `/launch` document carries
  no live region - `REFRESH_ROUTES` is `("/", "/runs/{id}", "/questions")` - so
  the third row above reaches no announcement there. The visible half, the
  sentence in `#launch-result` that names the service's reason or code, is what
  the operator reads on that page. The gap is recorded with its evidence on
  [`as-built/launch-surface.md`](as-built/launch-surface.md) §5 and belongs to the
  owner of `orchestration/web/`.
- **A success has its own sentence and never borrows an error one.** The script
  writes `Test found ` with the count of models, `Launched run ` with the run id,
  and one `<verb> on <name>: ` line per applied model action, each ending on the
  reply's code. No success path reaches the two `could not act` sentences, and no
  failure path writes a success sentence: the operator can tell the two apart
  from the words alone, without a colour.
- **The sentence interpolates the reply and nothing else.** The three `answered`
  sentences carry `reply.code`; the two `could not act` sentences carry
  `reply.error` when the reply has one and `reply.code` otherwise. No key, no
  request body, no header and no host path is built into any of the five, so an
  error line cannot become the place a masked field leaks out.
