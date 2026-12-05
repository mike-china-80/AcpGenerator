# Design deliverables - intent, committed before the surfaces

Plan task `T10a`, acceptance check section 4.12, condition `C13`. These
artifacts are **derivative** of the release authority: they state no key
binding, no state string and no acceptance result that the authority does not
state, and each names the single authority heading it derives from.

Everything in this directory describes **design intent**. No surface described
here has shipped. `T10b` records the as-built state later, in its own
`as-built/` pages and its own `review.md`; it never rewrites the pages below.

## The five operator-facing surfaces

| # | Surface | Intent page | What the operator does there |
| --- | --- | --- | --- |
| a | the `select` prompt | `select-prompt.md` | narrows and selects the source objects of the model |
| b | the `generate` summary | `generate-summary.md` | reads what was generated, where, and for how many objects |
| c | the two `generate` refusals | `generate-refusals.md` | reads why nothing was written and what to do next |
| d | the GUI `/` page | `gui-root.md` | reaches the loopback front end and the About page |
| e | the GUI `/about` page | `gui-about.md` | reads the application identity and version |

## Files

| File | Kind | `surface:` marker |
| --- | --- | --- |
| `select-prompt.md` | wireframe / intent page | `select-prompt` |
| `generate-summary.md` | wireframe / intent page | `generate-summary` |
| `generate-refusals.md` | wireframe / intent page | `generate-refusals` |
| `gui-root.md` | wireframe / intent page | `gui-root` |
| `gui-about.md` | wireframe / intent page | `gui-about` |
| `component-inventory.md` | component inventory, seven states per row | none |
| `interaction-guidelines.md` | keyboard map, error-message tone guide, timings | none |
| `wcag-2-2-aa-checklist.md` | WCAG 2.2 AA checklist, evidence classes | none |
| `README.md` | this index; states no design claim | none |

## Conventions the checks rely on

- **`surface:` marker.** Exactly five lines of the form `surface: <name>` exist
  under this directory, one per intent page, and the five names are the ones in
  the table above. The marker is **reserved for the five intent pages**: a page
  that records as-built state uses `as-built:` instead, so a sixth surface
  cannot appear by accident. A bare `surface:` inside prose does not count; the
  marker must be alone on its line.
- **`Derived from:` line.** Every artifact carries exactly one line
  `Derived from: <heading>`, and `<heading>` is one heading line of
  `spec/acpgen_and_monitor.spec` written with its `#` marks and with its inline
  backticks dropped. Resolution is **exactly one** heading: a locator that
  matches no heading, or two, is a defect. Headings are cited, never line
  numbers, so a spec write re-anchors by heading alone.
- **Evidence classes.** In the checklist, `measured` means a command named in
  that page's measurement table ran on the acceptance host and printed the
  evidence; `proxy` means a structural stand-in exists or is specified and can
  be asserted in-process; `blocked (<CODE>)` means a recorded blocked item
  denies the evidence and no claim is made. These are evidence classes, not a
  conformance score.
- **No shipped claim.** Every intent page carries the words "design intent" and
  "surface not shipped" so that a reader of one page alone cannot mistake it for
  an as-built record.

## The checks

`tests/test_design_checklist.py` asserts: exactly five surface markers naming
the five surfaces; one `Derived from:` locator per artifact resolving to exactly
one authority heading; the component-name set and the seven non-empty state
cells; every `Error: ` template of the two console surfaces quoted verbatim in
the tone guide; one permitted verdict token per checklist row; the six blocked
subjects pinned to `blocked (BLK-WEB-RENDER)`; and no conformance word on any
line that carries a blocked token. Each has a planted-violation control that
must redden it.

One assertion is deliberately **skipped**: the equality between the keyboard
map below and the key map of Part B section 7 is not reachable until `T1b-1a`
writes that section. The skip reason names `T1b-1a`.

## Pin and host

Measured at `fed055d` (T1a commit 2) on win64 CPython 3.14.7, WSL2 host, default
umask:

```text
git rev-parse HEAD                             -> fed055de9c54f71323bc06e507c3fd132418f32d
sha256sum spec/acpgen_and_monitor.spec         -> 247734afdf30bbf4bb1b39f750d8febf0e3e7bb134da65528c8e08a3e38cebe3
wc -l spec/acpgen_and_monitor.spec             -> 2675
```

The pin is recorded here once, not repeated on every page: a page repeats a
locator, never a line number.

## What is not claimed here

- No surface described in this directory has shipped, and no page is a record of
  what the application does today.
- WCAG 2.2 AA conformance is not claimed. The six blocked subjects of
  `BLK-WEB-RENDER` stay blocked and are recorded as such.
- Alignment, spacing and the visual balance of the ASCII sketches are not
  machine-checkable. The evidence for them is `T10b`'s hands-on record at 80,
  120 and 200 columns, taken by running the commands, not by reading this
  directory.
- The key bindings of the `select` prompt are **not** decided here. Part B
  section 7 is their norm home and `T1b-1a` freezes it before `T6` implements
  it.
