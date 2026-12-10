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

## References

The operator chose these on 2026-12-10. **R1 is the visual reference of the `ui_designer`**; R2 to R4
are references of the `ux_analyst` for how a flow of agents is shown and read. A role names the
reference behind each decision. Put the screenshots under `docs/design/references/` as
`R1-agentos.png`, `R2-workflowbuilder.png`, `R3-ibm-acp.png`, `R4-aws-acp.png` (the roles read the
images; until they are there, this description stands for them).

| # | Reference | For | What to take from it |
| --- | --- | --- | --- |
| R1 | AgentOS, "Workflow Agent Research Pipeline" (dark dashboard) | **UI** | See below. |
| R2 | workflowbuilder.io, node editor (light) | UX | A run as a graph: one node per step with its agent, its state and its tool or memory; a node library on the left; a properties panel on the right for the selected node; the selected node outlined. |
| R3 | IBM Research, "The Agent Communication Protocol" (dark green) | UX | The simplest picture of agents talking: a client, a system box, labelled agents, small labelled links. Few words per node, one accent, a dotted frame for the system boundary. |
| R4 | AWS, ACP and MCP servers on a cloud diagram | UX | Numbered arrows for the order of calls (1 to 6), the protocol written on each link (`HTTP`, `SSE`), servers grouped in labelled boxes. |

### R1 in detail (what the `ui_designer` reproduces, in tokens)

- **Surface:** a near-black page with a green tint, one raised panel on it, and nested cards one level
  lighter. Depth comes from a 1 px border tinted with the accent and a faint glow, never from heavy shadows.
- **Accent:** one green for the primary action, the selected tab, the live status dot and the links
  between nodes; white or grey for text; a second hue only for a warning (orange) or a fault (red).
- **Shape:** large radius on panels (12 to 16 px), smaller on controls (8 px), pill chips for tags such as
  `Data Pipeline` or `AI Core`.
- **Layout:** a slim icon rail on the left (icon only, one selected state), a top bar with the product
  name, a search field and the primary action (`Run Workflow`), a large title, tabs with an underline for the
  current one, a main canvas and a side panel of figures.
- **Cards:** each node card shows a title, a status dot, a small image or glyph and three label-value rows
  (`Type`, `Status`, `Tag`), values right-aligned. The same card pattern serves a step of a run.
- **Numbers:** a large figure with a small unit and a delta beside it (`112 Tasks Completed`, `4 Pending`,
  `1 Overdue`), then rows with a chevron, a title and a muted second line.
- **Type:** one sans-serif family, a large light title, small muted labels, values in the brighter colour.

The light themes keep the same structure with the palette inverted; a dark-green theme named `agentos`
is the first candidate of the refresh, and the other nine themes keep AA contrast.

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
- **Colour:** a dark tinted surface or its light inversion, one accent, status colours only for state. Every pair keeps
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
