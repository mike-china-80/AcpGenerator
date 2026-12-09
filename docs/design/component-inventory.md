# Component inventory - the reusable components of the console and page surfaces

**Design intent, and the shipped state of each row.** This page was committed
before the surfaces existed (`T10a`). Eighteen of the nineteen components it
declared now
ship: nine console components in `acpgen/presentation.py`, `acpgen/selection.py`
and `acpgen/generate.py`, two prompt components in `T6` (`6f8a69c`), four page
components in `T5` (`8f7dca8`) and the three components of the console's
questions block, registered by `T3a` against section 11.5. The one refused
component, a leading selection-marker cell, never shipped: Part B section 7
refuses it, and section 5 records why. The byte-level as-built record is `T10b`'s
(`docs/design/as-built/`); this page records the component set and its states.
The tkinter monitoring window is not inventoried here: its widget allowlist is
section 16.4's and its capture belongs to
[`agent-monitoring.md`](agent-monitoring.md).

Derived from: ### 5.2 CLI presentation contract (v2.3 — normative)

## 1. How to read the state columns

Every row carries all seven states: **default, hover, focus, active, disabled,
error, loading**. No cell is blank.

Three values are honest non-findings and are written out, never left empty:

- `not applicable (plain ASCII, no pointer)` - the console has no pointer, so
  hover and active cannot exist. This is the truth for every console component,
  and it is recorded as a finding rather than as an omission.
- `not applicable (<reason>)` - the component genuinely has no such state, and
  the reason says why.
- `browser-rendered, unobservable in-process` - the state exists but belongs to
  the browser, not to the document we serve. It is not a claim that the state is
  missing, and it is not an as-built record.

The rule behind the split: a console component can be described completely,
because the bytes we write are the bytes on screen. A page cannot: hover, focus
and active come from the browser, and this inventory refuses to describe them as
if we owned them. Contrast and focus-ring visibility of those states are
`blocked (BLK-WEB-RENDER)` in the checklist.

## 2. The thirty-nine components

| Component | Shipped | Default | Hover | Focus | Active | Disabled | Error | Loading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| table | yes | header row then one line per record, columns left-aligned, two spaces between, trailing spaces removed (`presentation.table`) | not applicable (plain ASCII, no pointer) | not applicable (a console table is not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a table is never dimmed; an empty listing prints the empty-state sentence instead) | a row with a different cell count raises `PRESENTATION_TABLE_SHAPE` instead of printing | not applicable (the tree of lines is built in full, then emitted once by `render_table`) |
| header-row | yes | one line naming the columns: `name`, `columns`, `rows`, `status` for selection, `PHASE`, `ARTIFACT`, `OBJECT` for generation | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a header is never dimmed) | not applicable (a bad header is a code defect, caught by `ascii_only` and `assert_line`) | not applicable (no progressive header) |
| row | yes | four cells at the declared widths 26 / 7 / 8 / 17, or three at 5 / 30 / 30 | not applicable (plain ASCII, no pointer) | not applicable - the frozen norm gives a row no visual focus: `R-A-11` names neither a cursor glyph nor a marker character, so `T6` states the position in the counter (`row <i> is <name>`) instead | not applicable - a row has no separate pressed state, and `Tab` changes the selection without drawing it in the cell: the selection is stated in words in the selection band, per `R-A-11` | not applicable (a row is never dimmed) | a cell wider than its column is truncated with `...`; a non-ASCII cell raises `PRESENTATION_NON_ASCII` | not applicable (rows are emitted together with their table) |
| cell-null | yes | `-` for an unknown value (`presentation.NULL`), the one placeholder of section 5.2 item 13 | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a NULL is data, not a missing state) | not applicable (a NULL is not a failure) | not applicable (a NULL is known before the table is emitted) |
| status-word | yes | one of `new`, `already-modelled`, `changed` (`selection.STATUS_*`), the only three words of the status column | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a status is never dimmed) | not applicable (the set is three constants; a fourth word is a code defect) | not applicable (the status is computed before the table is emitted) |
| summary-line | yes | one line, always last: `{n} object listed, {m} selected, {k} new, {j} changed.` or `Generated {files} in {out} for {hubs}, {links}, {satellites}.` | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a command with no work still prints one summary line) | an empty summary raises `PRESENTATION_EMPTY_SUMMARY` instead of printing a blank last line | not applicable (the summary line is the end state, not a progress state) |
| empty-state | yes | an explicit sentence instead of a zero-row table, per section 5.2 item 12 - and two sentences in all, because the operator acts differently on the two states: `No object to select.` (`selection.EMPTY_LISTING`) for a snapshot with no object, `No object matches this pattern.` (`selection.EMPTY_FILTER`) for a pattern that matches no row | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (an empty result is not a disabled result) | not applicable (an empty result is data, not a failure) | not applicable (the sentence is the end state of an empty result) |
| error-line | yes | one `Error: ` line on stderr and exit 1 (`presentation.error`), with no doubled prefix | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (an error line is never suppressed by a state) | the component cannot fail: a control byte or a non-ASCII character becomes `?` and the line is clipped to 74 columns, never raised | not applicable (a refusal is the end state of the command) |
| finding-row | yes | `ERROR <CODE>  <message>` with the token in a five-column field, section 5.2 item 4; `generate` prints none | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (a finding is never dimmed) | an unknown token or a malformed code raises `PRESENTATION_FINDING_TOKEN`, `PRESENTATION_FINDING_CODE` or `PRESENTATION_FINDING_MESSAGE` | not applicable (findings are emitted with the report) |
| filter-field | yes (`T6`, `6f8a69c`) | one editable line above the table, labelled `pattern: ` (`selection.PATTERN_LABEL`); the pattern search of section 7 narrows the listing as characters arrive | not applicable (a terminal has no pointer hover) | the pattern line owns the focus while the prompt is open | not applicable (there is no press state on a console input) | not applicable (the pattern line is the only input of the prompt) | not applicable (any pattern is accepted; an empty pattern widens the listing) | not applicable (the listing narrows without a progress state) |
| selection-marker | no - refused by `R-A-11` | the proposed leading cell per row never shipped. `R-A-11` (`2805180`) freezes the header row as a literal that starts at the first column and freezes no marker characters, so a leading cell would leave the header above no column; `T6` instead states the live selection in words in a band, `selected (<k>): ` (`selection.SELECTED_LABEL`) then the selected names, or the word `none` (`selection.NOTHING`), and section 5.2 item 14 also forbids a meaning carried by a glyph alone | not applicable (plain ASCII, no pointer) | not applicable - there is no cell to focus, and the row cursor is stated in the counter (`row <i> is <name>`) rather than drawn | not applicable (plain ASCII, no pointer) | not applicable (the refused cell is not dimmed; a row outside the current filter is not listed) | not applicable (the band carries no error state) | not applicable (the band is redrawn with each frame) |
| key-hint | yes (`T6`, `6f8a69c`) | three footer lines naming the seven keys (`selection.PROMPT_KEY_LINES`); the keys are frozen by `R-A-11` and the hint wording is code copy | not applicable (plain ASCII, no pointer) | not applicable (not focusable) | not applicable (plain ASCII, no pointer) | not applicable (the footer is always shown) | not applicable (the footer carries no error state) | not applicable (the footer is static while the prompt is open) |
| page-title | yes (`T5`, `8f7dca8`) | one `<h1>` with a `<title>` carrying the same text, section 20.2 V12 | browser-rendered, unobservable in-process (a heading has no hover state) | not applicable (a heading is not focusable) | not applicable (a heading has no press state) | not applicable (a heading is never disabled) | not applicable (the page either serves or V13 returns the generic body) | not applicable (the document is served complete; no script fills it in) |
| nav-link | yes (`T5`, `8f7dca8`) | one link inside `<nav aria-label="Main">`, labelled by the module that serves it | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process (ring visibility is `blocked (BLK-WEB-RENDER)`) | browser-rendered, unobservable in-process | not applicable (the single link is never disabled) | not applicable (an unknown path returns 404 and a wrong method 405, per V10) | not applicable (no navigation happens in the document) |
| about-entry | yes (`T5`, `8f7dca8`) | one identity block: application name, `__version__` and the constructor line, section 20.2 V12 | browser-rendered, unobservable in-process (plain text has no hover state) | not applicable (plain text is not focusable) | not applicable (plain text has no press state) | not applicable (the block is always shown) | not applicable (the block carries no error state; a refusal returns the generic body) | not applicable (the values are read before the page is served) |
| refusal-body | yes (`T5`, `8f7dca8`) | a short generic body naming the status code and nothing else, section 20.2 V13 | browser-rendered, unobservable in-process (one short paragraph) | not applicable (there is nothing to focus) | not applicable (there is no action) | not applicable (a refusal is never disabled) | this component is the error state of both pages: 403, 404 or 405 and nothing else | not applicable (the body is the whole response) |
| recommended-marker | yes (`T3a`) | the literal ASCII ` (recommended)` - fourteen characters - appended to the endorsed option row and to no other, and reserved before truncation so an endorsed label's budget is the width minus the prefix minus fourteen (`R-A-24`, `R-A-25`) | not applicable (plain ASCII, no pointer) | not applicable (the block is printed, not focused) | not applicable (plain ASCII, no pointer) | not applicable (a marker is printed or absent, never dimmed) | not applicable (a marker is not a failure of the block) | not applicable (the block is built in full, then printed once) |
| option-row | yes (`T3a`) | one line per option, shaped `  {j}) {label}`: two spaces, the option ordinal, `) `, then the label masked, clipped and truncated to its budget (`R-A-24`) | not applicable (plain ASCII, no pointer) | not applicable (a printed row is not focusable) | not applicable (plain ASCII, no pointer) | not applicable (an option row is never dimmed) | not applicable (the refusal of a register is one `Error:` line, which `R-A-27` names, not a row state) | not applicable (the row is built with its block, then printed once) |
| question-block | yes (`T3a`) | the whole block of `R-A-24`: the constant header line filling exactly 80 columns once per invocation, one question line per question prefixed `Q{j}/{n} `, one option row per option, and the closing line naming the `operator_delegate`; plain ASCII, a non-ASCII character rendered `?`, and no line above 80 columns | not applicable (plain ASCII, no pointer) | not applicable (the block prints to standard output and is not focusable) | not applicable (plain ASCII, no pointer) | not applicable (the block is never dimmed) | an empty register prints `No open questions for RUN.` and exits 0 (`R-A-24`); a half-created register is refused with one `Error:` line naming the file (`R-A-27`) | not applicable (the block is printed when the verb runs, with no progress state) |
| refresh-toggle | yes (`W2`, `v2.4.0`) | one `button` labelled `Auto-refresh` with `aria-pressed="true"`, on `/`, `/runs/{id}` and `/questions` and on no other document (`RD-88`); it stops the one-second interval when switched off | `browser-rendered, unobservable in-process` | a 3 px `:focus-visible` ring at 2 px offset | `browser-rendered, unobservable in-process` | not applicable (the toggle is never disabled: switching it off is the refusal) | the poll's failure is silent by design; a state change is what writes the live region | `aria-pressed="true"` while the interval runs: the pressed state **is** the loading state |
| live-region | yes (`W2`, `v2.4.0`) | `div#live` with `aria-live="polite"` and `aria-atomic="true"`, **empty in the served markup**, written only on a state change (`RD-88`) | not applicable (no pointer target of its own) | not applicable (not focusable) | not applicable (no press state) | not applicable (a region is never disabled) | one plain sentence naming the change that occurred, never the one-second tick | not applicable (an empty region is the resting state, not a loading state) |
| refusal-row | yes (`W4`, `v2.4.0`) | `article.refusal` with `data-clause`, a noun-phrase `h3`, the literal `not in this build` exactly once and one clause token equal to its attribute (`R-OG-13.5`) | not applicable (a refusal row is not a pointer target) | not applicable (static text, not focusable) | not applicable (no press state) | not applicable - the row carries **no** disabled control: a refused control is not rendered as one | not applicable (the row **is** the refusal) | not applicable (a row does not load) |
| provider-card | yes (`W4`, `v2.4.0`) | `article.card` with `data-provider`, its label, its state word, its version, the `Use this provider` label as inert text and the sign-in sentence when the provider is not connected (`R-OG-12.3`); a provider that carries a key field also renders the constant `********` key area and its host command, and a provider with no key area (Codex, subscription sign-in) renders neither | `browser-rendered, unobservable in-process` | `browser-rendered, unobservable in-process` | `browser-rendered, unobservable in-process` | the `Use this provider` label is a `span`, not a dimmed control: `RD-73` renders it inert this cycle | not applicable (a card never carries a failure of its own) | not applicable (the version reads `-` when the host publishes none) |
| pin-banner | yes (`W3`, `v2.4.0`) | `p.pin` with `role="status"` and the literal `pin: moved (re-pin required)`, rendered on the profile pages only and absent when the pin holds (`R-OG-7.4`) | not applicable (static text) | not applicable (not focusable) | not applicable (no press state) | not applicable (the banner has no control) | not applicable (an unmeasured pin measures `moved`, which is the banner itself) | not applicable (a banner does not load) |
| confirmation-dialog | yes (`W6`, `v2.4.0`) | `dialog#confirm` naming the action and the run; it opens on **Cancel** - the safe choice - and closing it returns focus to the button that opened it (`R-OG-8.1`) | `browser-rendered, unobservable in-process` | `browser-rendered, unobservable in-process`; the initial focus is Cancel | `browser-rendered, unobservable in-process` | not applicable (the dialog is never disabled: cancelling is the refusal) | one plain sentence in the live region naming the service's code | not applicable (the dialog is not a progress state) |
| web-empty-state | yes (`W2`, `W4`, `v2.4.0`) | an explicit sentence instead of a zero-row table: `No runs recorded.`, `No steps recorded.`, `No open questions.`, `No open question for this run.`, `No profile found.`, `No model measured.` | not applicable (static text) | not applicable (not focusable) | not applicable (no press state) | not applicable (an empty register is not a disabled one) | not applicable (an empty result is data, not a failure) | not applicable (the sentence is the end state of an empty read) |
| usage-gauge | yes (`I2b`, `v2.5.0`) | one `<meter min="0" max="100">` per recorded window with its text value, its reset date, the source the reading came from and the time it was read (`R-OG-12.4`); an exhausted window renders `exhausted, refused <date>` and no meter, and a provider with no reading renders its reason and no gauge (`R-OG-17.3`) | browser-rendered, unobservable in-process (the meter's own track) | not applicable (a meter is not focusable) | not applicable (no press state) | not applicable (a recorded value is never dimmed) | not applicable (an unreadable sidecar is no reading, and the reason says so) | not applicable (the reading is in the document before it is served) |
| provider-action | yes (`I2b`, `v2.5.0`) | `button.action` with `data-scope="provider"`, `data-action="usage"` or `"test"` and `data-name`, labelled `Read usage` or `Test` (`R-OG-17.1`, `R-OG-12.6`); the confirmed click is the dialog's, and the Test answer is written into the card's own count slot | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process (ring visibility is `blocked (BLK-WEB-RENDER)`) | browser-rendered, unobservable in-process | `disabled` with the reason in text when the write service cannot act (`R-OG-13.5`); a disabled control is never replaced by a refusal row | the reply's code is announced in one sentence and the count slot is left as it was when the answer carries none | not applicable (the answer arrives as one JSON reply; no progress state is drawn) |
| model-action | yes (`I2b`, `v2.5.0`) | `button.action` with `data-scope="model"`, `data-action="measure"`, `"download"` or `"uninstall"`, `data-name` and, for a download, `data-size` in gigabytes; the confirmation names the model and its size (`R-OG-13.3`) | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process (ring visibility is `blocked (BLK-WEB-RENDER)`) | browser-rendered, unobservable in-process | `disabled` with the reason in text when the write service cannot act (`R-OG-13.5`) | the reply's code is announced and the result paragraph says the action could not act; the answer's record is never invented | a download's progress limb is deferred (`RS-266`) and no percentage is drawn: the state word says `downloaded` when the pull answered |
| usage-estimate | yes (`I2b`, `v2.5.0`) | `p.estimate`, one sentence: `{tokens} tokens used in the current window, estimate {value} drawn from exhausted windows, {runs} runs behind it ({label}; {source}).` - the tokens used, the word `estimate`, the runs behind it, its label and its source, rendered **instead of** a gauge when the provider publishes no percentage (`R-OG-12.5`) | browser-rendered, unobservable in-process (a paragraph has no pointer state of ours) | not applicable (a paragraph is not focusable) | not applicable (a paragraph has no press state) | not applicable (a paragraph is never dimmed) | the word `estimate` is what marks a derived value as derived: a provider with no reading renders its reason and no estimate, so a guessed percentage is never dressed as a measured one (`R-OG-12.5`, `R-OG-17.3`) | not applicable (the sentence is in the document before it is served) |
| disabled-control | yes (`I2b`, `v2.5.0`) | `<button type="button" ... disabled>` followed by `Disabled: <reason>` in text (`<span class="reason">`), never an inert span that still looks pressable and never a `not in this build` row (`R-OG-13.5`); the same action on a reachable service renders as the plain button, so the two states never look alike | browser-rendered, unobservable in-process (a disabled control takes no pointer state of ours) | not applicable (a disabled button is outside the focus order) | not applicable (a disabled control has no press state) | this component **is** the disabled state: the button carries `disabled` and its reason stands beside it in text rather than in a colour (`R-OG-13.5`) | the reason sentence is the service's own wording, and the control is not replaced by a refusal row - `S1-46` retired those five rows and the check now proves their absence | not applicable (the control does not become enabled by waiting; a served page states the reason once) |
| transcript-block | yes (`I3`, `v2.5.0`) | one step's records as readable markup (`R-OG-19.2`): a speech paragraph naming the speaker, the agent's chunks joined, a tool call on one line with its outcome and an expandable detail, a thought collapsed, an error highlighted, a stored non-JSON line labelled `RAW`, and never a JSON dump | browser-rendered, unobservable in-process | not applicable (a paragraph is not focusable) | the two `<summary>` elements are the only focusable parts, and opening one changes no state outside the block | not applicable (a transcript is never dimmed) | an error record renders in `p.rt-error` and the mask of `R-OG-5.4` replaces a secret in both views | the block grows by one appended record from the script's poll (`R-OG-19.3`); a rotated or truncated transcript is re-read rather than duplicated |
| plan-document | yes (`I3`, `v2.5.0`) | a run's plan rendered from `docs/plans/run-<RUN_ID>-plan.md` (`R-OG-19.4`, `R-A-54`): headings from `<h3>`, lists, tables with `<th scope="col">`, prose paragraphs and fenced blocks; no link, no inline style, no executed tag, and a planted `<script>` arrives as text | browser-rendered, unobservable in-process | not applicable (a document is not focusable) | not applicable (no press state) | not applicable (a plan is never disabled) | a run without a plan states `No plan recorded for this run yet.` rather than rendering an empty block | not applicable (the file is read before the page is served; no plan is streamed) |
| choice-column | yes (`I4b`, `v2.5.0`) | one `td` per step row carrying `data-choice-for="<run>/<step>"` and the phrase of `views_json.choice_text` - `agent <name>, model <name>` - or the constant `not recorded` for a run written before the pair existed (`R-OG-20.3`); the cell sits under its own header, `Agent and model`, so the run page's step table has six headers for six cells (`RF-14`) | not applicable (static text) | not applicable (a cell is not focusable) | not applicable (no press state) | not applicable (a recorded pair is never dimmed) | `not recorded` is the error state: an absent pair is named, never blank | not applicable (the pair is in the document before it is served) |
| launch-form | yes (`I5`, `v2.5.0`) | `fieldset#launch-form` with `<legend>Flow</legend>`, a labelled spec-file `input`, a labelled phase `select` of `dev`/`prod`, and a labelled `textarea` that renders `disabled` with its reason (`R-OG-20.1`, `RS-268`) | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process (ring visibility is `blocked (BLK-WEB-RENDER)`) | browser-rendered, unobservable in-process | the typed request is `disabled` with `Disabled: <reason>` in text (`R-OG-13.5`) | a refused launch writes one sentence into `#launch-result` and nothing is invented | not applicable (the launch answers once; no progress state is drawn) |
| step-picker | yes (`I5`, `v2.5.0`) | `fieldset#step-picker` holding five `fieldset.one-step` legends - plan, plan-review, implement, review, validate - each with a labelled agent `select` and a labelled model `input`, both carrying `data-step` and `data-choice` (`R-OG-20.2`) | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | an agent the machine cannot drive is a `disabled` `<option>` naming its reason, and an unmeasured model catalogue disables the model field with its sentence (`R-OG-20.4`) | not applicable (a picker carries no failure of its own) | not applicable (the choice is in the document before it is served) |
| apply-to-all | yes (`I5`, `v2.5.0`) | one `input[type=checkbox]#apply-to-all` labelled `Apply to all five steps`; the script copies the plan step's agent and model into every other enabled picker before the launch is confirmed (`R-OG-20.2`) | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | not applicable (the default is never disabled: an unchecked box is the resting state) | not applicable (there is nothing to fail: a disabled picker is skipped) | not applicable (one gesture, no progress state) |
| availability-list | yes (`I5`, `v2.5.0`) | the options of one agent picker plus the sentence beneath it: an available agent is a plain `<option>`, an unavailable one is `disabled` and names its reason in its own text, and a model catalogue this build cannot ask for renders `Disabled: <reason>` (`R-OG-20.4`, `RS-265`) | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | the reason sentence is the disabled state, written in text rather than in a colour | not applicable (an unmeasured catalogue is not an error, and the sentence says which it is) | not applicable (the list is measured before the page is served) |
| model-combo-box | yes (`W5`, `v2.6.0`) | one labelled `input[type="text"][list]` per step with its own `<datalist>` beside it, filled from the chosen agent's measured catalogue (`R-OG-20.5`): the entries are the models the service read, the reading's source and time render under the field, and one `button.action` (verb `refresh`, route `/api/catalogue/{kind}/action`) re-measures it. Changing the agent reloads that step's list and never clears a typed value | browser-rendered, unobservable in-process (a datalist popup is the browser's) | the field takes the page's one focus ring, at the accent's 3:1 | not applicable (typing is the browser's own) | a catalogue that could not be read states its reason under the field and offers no entry, so the field is never disabled for it - the clause asks for the reason, not a dead field | a value outside the measured list is refused by the launch, by name (`R-OG-20.4`) | the reading's time is the loading state: it is written when the catalogue is read, and a re-read moves it |
| theme-picker | yes (`I6`, `v2.5.0`) | one `select#theme` in the header of every page, labelled `Theme`, with eleven options - `Follow the system` and the ten themes - and the choice written to `document.documentElement.dataset.theme` and to `localStorage` (`R-OG-18.1`, `R-OG-18.2`) | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | browser-rendered, unobservable in-process | not applicable (the picker is never disabled: the system option is the resting state) | not applicable (a cleared storage falls back to the system rather than to an error) | not applicable (the theme applies on the first frame the script runs) |

## 3. Deliberate omissions

The role profile names components that the surfaces inventoried here do not
have, and listing them would invent interface: a button, a dialog, a modal
confirmation, a toast, a command palette, a tab strip, a table sort control, a
drag handle and a tooltip. None of the inventoried surfaces carries one (the
monitoring window's buttons, tabs and modal confirmation are recorded on its own
page, not invented here):

- section 20.2 V10 serves two read-only routes and refuses every other method,
  so there is no form target and no action to confirm;
- section 20.2 V12 forbids a script, a form and an image on `acpgen gui`'s pages,
  so no component there could react, pop up or animate. The orchestrator console
  carries **one** script and **one** `<dialog>`: both are inventoried above
  (`refresh-toggle`, `live-region`, `confirmation-dialog`), the script only reads
  the served markup and writes two existing nodes, and the dialog is a single
  confirmation, not a modal stack - a toast, a palette, a tab strip and a
  tooltip stay absent from every surface;
- the console surfaces have no pointer, so no hover, press, drag or tooltip
  state can exist.

`T5` and `T6` added no component of their own: the rows recorded as intent
shipped as the table describes them, except the marker cell, which the norm
refused. `T3a` is the one landing that grew the set, by the three components of
the console's questions block, and `W7` of v2.4.0 grew it by the seven components
of the orchestrator web console. The v2.5.0 increments added the last thirteen:
`I2b` the five usage and action components, `I3` the two of the readable
transcript and the plan document, `I4b` the one pair column, `I5` the four of the
launch surface and `I6` the one theme picker - so the set is thirty-nine and the
`T10b` as-built pages describe the states of the components that ship.

## 4. Fail-able check and honest limits

- Checked by machine: the component names of this table equal the declared set
  of thirty-nine, and none of the seven state cells is empty. Deleting a
  component, adding one, or blanking a state cell reddens
  `tests/test_design_checklist.py`.
- Not checked by machine: the `Shipped` column. It is a statement of state, not
  an assertion, and the task id and commit in it were read from the tree rather
  than proved by the suite.
- Not checked by machine: whether `not applicable` is the right verdict for a
  given state. That is a design judgement, reviewed by the `analyst` and the
  `team_lead`.
- Not claimed: that every state here was observed on a running surface.
  Eighteen of the thirty-nine components shipped with the two console surfaces,
  seven with the web console of v2.4.0 and thirteen with v2.5.0, and the one the
  norm refused never shipped at all; the console states are quoted from the code,
  the page states stay `browser-rendered, unobservable in-process`, and the
  refused component is recorded as refused rather than shipped.
  The three questions-block rows are quoted from section 11.5 and from the block
  the `questions` verb prints; the rendered terminal is not claimed.

## 5. The one component the norm refused

This page proposed a leading selection-marker cell, one glyph per row, and left
its characters "to be frozen by `T1b-1a`". `R-A-11` (`2805180`) refused it, and
the `selection-marker` row of section 2 records the decision rather than the
proposal:

- the header row is a **literal that starts at the first column**, and the block
  freezes the column set as `name`, `columns`, `rows`, `status`, so a leading
  marker cell would leave the header above no column;
- the block freezes **no marker characters**, so a glyph pair here would be a
  binding the norm does not state, which is exactly what condition `C13` forbids
  a derivative artifact from inventing;
- section 5.2 item 14 forbids a meaning carried by a glyph alone, so a marker
  would still need a word beside it.

What ships instead is the selection band, `selected (<k>): ` then the selected
names or the word `none`, which survives a width that truncates a cell and
carries the selection twice: once as a count and once as names. The row stays in
the table because the component set is a declared set that the machine check
compares exactly - deleting the row, or adding a `selection-band` row, would
redden `tests/test_design_checklist.py` in a page correction, so the correction
records the refusal in place and the component set stays as `T10a` declared it.
That is the honest shape of the record: the inventory says what shipped and what
did not, and it does not quietly rewrite its own list.
