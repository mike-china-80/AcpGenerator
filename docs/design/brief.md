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

The operator chose these on 2026-12-10. **R1 was the visual reference of the `ui_designer` until v2.8.0; v2.9.0 replaces its look with the direction below**; R2 to R4
are references of the `ux_analyst` for how a flow of agents is shown and read. A role names the
reference behind each decision. Put the screenshots under `docs/design/references/` as
`R1-agentos.jpg`, `R2-workflowbuilder.png`, `R3-ibm-acp.png`, `R4-aws-acp.png` (the roles open the images; the description below stands beside them).

| # | Reference | For | What to take from it |
| --- | --- | --- | --- |
| R1 | AgentOS, "Workflow Agent Research Pipeline" (dark dashboard) | **UI** (superseded in v2.9.0) | The node card and the figure; the look is the v2.9.0 direction below. |
| R2 | workflowbuilder.io, node editor (light) | UX | A run as a graph: one node per step with its agent, its state and its tool or memory; a node library on the left; a properties panel on the right for the selected node; the selected node outlined. |
| R3 | IBM Research, "The Agent Communication Protocol" (dark green) | UX | The simplest picture of agents talking: a client, a system box, labelled agents, small labelled links. Few words per node, one accent, a dotted frame for the system boundary. |
| R4 | AWS, ACP and MCP servers on a cloud diagram | UX | Numbered arrows for the order of calls (1 to 6), the protocol written on each link (`HTTP`, `SSE`), servers grouped in labelled boxes. |

### Direction of v2.9.0: mission control (supersedes R1 for this release, `R-OG-47.1`)

The operator's request of release v2.9.0 (`docs/design/v2.9.0-master-prompt.md`) replaces the look of R1.
R1 stays in the table as the reference for how a node card and a figure read; its green, its glow and its
rounded panels are no longer the look. The `ui_designer` reproduces this block, in tokens, and names the line
it follows.

- **Identity:** mission control crossed with industrial instrumentation. A premium command centre for
  intelligent software systems: calm, exact, dense where the operator works, quiet elsewhere.
- **Surface:** a graphite page, dark slate panels one step lighter, a 1 px hairline where two ideas
  meet. No gradient, no glow, no glass, no shadow but the one that floats (`R-OG-47.5`).
- **Colour:** one restrained electric blue for the current page, the primary action, a link and a
  running state; muted amber for what needs attention; green for success; red for failure. Outcome hues
  carry a light and a dark value and each keeps 3:1 on its paper. The ten themes and WCAG 2.2 AA stay.
- **State:** a word **and** a shape as well as a colour. Circle running, square passed, triangle failed,
  diamond waiting, ring idle. The same five shapes serve the chips, the figures and the map.
- **Type:** the host's technical sans-serif for prose, the host's monospace for identifiers, logs and
  payloads; tabular figures; section titles are small capitalised instrument labels. No web font.
- **Layout:** one persistent navigation (product, environment, health, search, six pages, count of questions
  that wait), a page bar, then the content. A card separates one idea from the next; not everything is a card.
- **Radius and depth:** radius 4 on chips and 8 on panels and controls; depth is a line.
- **Signature:** the Agent Activity Map of the Runs page, drawn only from what the store records.
- **Honesty:** a capability the console does not have is shown as unavailable or left out; no mock value
  is shown as real (`R-OG-47.4`).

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
- **Colour:** a graphite surface or its light inversion, one accent, status colours only for state. Every pair keeps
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
