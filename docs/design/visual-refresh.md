# Visual refresh of Launch, Runs and Providers (v2.8.0; R-OG-38, R-OG-42)

Derived from: ### D.22 The console's themes and its run page (R-OG-18, R-OG-19)

Start: `docs/design/brief.md`. Each decision names the brief section or reference it follows
(R1 AgentOS look; R2 workflow node editor, R3 IBM ACP, R4 AWS numbered calls for the run page).
Images: `python tools/shoot.py --pages /,/launch,/providers,/runs/{run} --themes light,dark-high-contrast
--out build/previews/design/roundN` (five widths each, 40 PNGs per round, local: `build/` is not versioned).

## Tokens (once, `orchestration/web/assets/app.css`, second `:root` group)

| Decision | Follows |
| --- | --- |
| Spacing 4/8/12/16/24/32 (`--sp-*`), radii 4/8/12, three elevations, type ratio 1.25 from 16 px | brief "Scale" |
| Surfaces, muted text, chip tints derived with `color-mix` from the seven theme tokens; the ten themes are untouched | brief "Colour"; R1 "Surface" |
| Top bar: product name, page title, controls, tabs with an underline for the current page | R1 "Layout" |
| Card = one idea, a title, a body, at most one filled button | brief "Structure"; R1 "Cards" |
| Status chip = dot + word, tinted; completed/passed green, failed red, running accent, waiting orange | brief "Status"; R1 "Accent" |
| Run page: one numbered node per step (number, name, state chip, attempts, duration, start, agent and model), dotted link between nodes, current node outlined | R2 "one node per step", R4 numbered order |
| Usage windows stay `<meter>` bars (CSP forbids inline widths) | brief "Scale"; decision D1 |

Not done and recorded as D15: the side panel of the selected node (R2 "properties panel"). Rows are
keyed table rows patched by the poll (R-OG-41); a panel needs a second keyed view and a selection state
with no JavaScript runtime on the host to test it (D12). Every node already shows its details inline.

## Round 1 - tokens, cards and chips on Runs, Launch and the run page

Images: `build/previews/design/round1/`.

| Page | Weak | Changed | Opened PNG |
| --- | --- | --- | --- |
| Launch | Textarea overflowed its fieldset by its padding; Launch button visible at 1024 px (y about 780) | next round | `launch-light-1024.png` |
| Run page | Plan, questions and run control sat outside cards; "Agent and model" wrapped to three lines | next round | `runs-run-dark-high-contrast-1024.png` |

## Round 2 - box sizing, node rows, Providers

Images: `build/previews/design/round2/`. Changes: `box-sizing: border-box` for all; the agent and model
cell spans the node row; plan and run control in cards; questions get an accent edge.

| Page | Weak | Changed | Opened PNG |
| --- | --- | --- | --- |
| Providers | Reason sentences squeezed beside their buttons and selects | next round | `providers-light-1024.png` |
| Runs at 320 px | Run table collapsed to one-letter columns | next round | `runs-light-320.png` |

## Round 3 - answers to the tester's findings

Images: `build/previews/design/round3/`. Changes: `.reason` sits under its control; at 640 px and below a
run is a stacked card with labelled lines instead of a table.

| Page | After | Opened PNG |
| --- | --- | --- |
| Runs at 320 px | Whole words, chips with dot and word, no horizontal scroll visible | `runs-light-320.png` |
| Providers at 768 px, dark high contrast | Two columns, reasons under controls, "Read usage" filled once at the top | `providers-dark-high-contrast-768.png` |

## Offered theme `agentos` (not adopted)

`build/previews/themes/agentos.css` (brief: first candidate; R1 palette `#0b120e`, `#e6efe9`, `#5f8a70`,
`#3ddc84`). Rendered `build/previews/design/agentos/launch-system-1024.png`, opened: green accent, filled Launch,
readable body. The picker keeps its ten themes (`tests/test_web_visual.py`).

## Journey budgets (R-OG-38.4)

Launch 31 to 11 controls before the button (target 12 beaten); see-which-run-needs-me 9 (floor is the nine
chrome controls); read-why-a-step-failed 9; check-allowance 8. `tests/test_web_journeys.py` is green.

## Reservations (dev, not blocking)

- RS-PNG: not every PNG of the three rounds was opened; the ones above were. The rest were generated
  with the same stylesheet and are listed by the missing-image check. Owner: tester. Reopens: when a signing
  role opens the remaining images (each at five widths, both themes).
- D15: side panel not built (above).

## v2.9.9: the attention banner and the Alerts card (R-OG-92/93)

Two new components, both built from the declared tokens only, so the ten-theme contrast
pairs are untouched (`tests/test_web_themes.py`, `tests/test_web_visual.py` green):

- The banner is an accent-filled strip (`--paper` on `--accent`, a declared pair of every
  theme) above the main column; the served markup holds the hidden container only and the
  script fills it on a rise from zero, so no journey budget moved.
- The Alerts card on `/questions` is a plain table card; a pressed toggle is an accent
  border and accent text (`--accent` on `--paper`, declared), and the disabled state carries
  its reason in text. The eight toggles are counted by the control census (`/questions`
  9 to 17), not by a journey.
