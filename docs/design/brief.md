# Visual brief of the console

Derived from: ### D.22 The console's themes and its run page (R-OG-18, R-OG-19)

The first file the `ux_analyst` and the `ui_designer` read before any design work (`R-OG-38.2`).
Every design decision names the line of this brief it follows. The operator owns this file;
a role that wants to depart from it says so in its deliverable and waits for the operator.

## Who and what

- **User:** one operator, on a laptop, who starts runs, follows them for minutes to hours and
  answers a few decisions. Not a visitor: density and speed matter more than showmanship.
- **Daily tasks, in order:** see which run needs me; launch a run; read why a step failed;
  check what my allowance and my agents can still do.
- **Tone:** a calm professional tool, close to the consoles of a developer platform. Clear
  hierarchy, generous but regular spacing, no decoration that carries no information.

## References (the operator fills this list)

The roles cannot judge "good" without something to compare with. Until the operator names
references here, a role uses the default below and says so.

| # | Reference | What to take from it |
| --- | --- | --- |
| R1 | `Primer` (GitHub's design system) | component states, density of tables and lists, status labels |
| R2 | `Linear` | calm hierarchy, restrained colour, keyboard-first lists |
| R3 | `Vercel` dashboard | cards that group one idea, large readable numbers, empty states with one action |
| R4 | *(operator: add a screenshot or a URL)* | |

Put screenshots under `docs/design/references/` and cite them as `R4`.

## Visual language (what "not minimal" means)

- **Structure:** every page is a column of cards; a card holds one idea and has a title, a
  body and at most one primary action. A form is split into the few things a first run needs
  and a collapsed "advanced" part.
- **Status:** a state is a coloured chip with a word (`running`, `passed`, `failed`,
  `waiting for you`), never a colour alone and never a bare word in a paragraph.
- **Primary action:** one filled button per card, placed where the eye ends the card. The
  launch button is visible without scrolling at 1024 px.
- **Scale:** spacing on a 4/8 px grid, one radius scale (4, 8, 12 px), at most three
  elevation levels, a type scale of ratio 1.25. Body text 16 px.
- **Colour:** neutral surfaces, one accent, status colours only for state. Every pair keeps
  the contrast of WCAG 2.2 AA in all ten themes.
- **Icons:** a small set, each next to a word. Never an unlabelled row of icons.
- **Words:** what happened, why, what to do. The wording is the `ux_analyst`'s.

## What is rejected

A page that looks like the browser's defaults; a form of more than seven fields before the
primary action; a state shown only by colour; a number with no unit or no time; a screen
nobody rendered and looked at.

## Evidence required with every design

1. The PNG of each changed page at 320, 768, 1024, 1440 and 2560 px, produced by
   `python tools/shoot.py`, and **looked at** by the role that signs it.
2. At least two rounds recorded as render, critique, fix: what the role saw, what it
   changed, the new render.
3. The journey budget of the task in `docs/design/journeys.json`, lowered towards its
   `target` and enforced by `tests/test_web_journeys.py`.
