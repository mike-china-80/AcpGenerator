# Mission control: the identity of the console (v2.9.0, `R-OG-47` to `R-OG-49`)

Derived from: ### D.22 The console's themes and its run page (R-OG-18, R-OG-19)

The design note of release v2.9.0. It holds the three directions compared before the choice
(`R-OG-47.1`), the roles that carried the work (`R-OG-49.1`) and every critique round with its renders,
its score and its five weaknesses (`R-OG-49.2`). The request is `docs/design/v2.9.0-master-prompt.md`;
the look is the direction block of `docs/design/brief.md`.

## Directions compared (`R-OG-47.1`)

A random seed (`fa8ddb80`, drawn with `secrets.token_hex(4)`) was used only as a prompt for unusual
associations: it gave "a ring with a heading tick", which became the brand mark. It is not shown anywhere.

| | A. Mission control | B. Industrial intelligence | C. Living agent network |
| --- | --- | --- | --- |
| Identity | An operations centre: states first, instruments, a clock of what is running. | A precision part: tactile controls, hairline engineering drawing. | An ecosystem: agents, models and providers as an observable graph. |
| Colour | Graphite, slate, one electric blue, amber for attention. | Neutral greys, one signal orange. | Deep blue-black with several node hues. |
| Type | Host sans, host monospace for ids. | Condensed caps, mono figures. | Rounded sans. |
| Navigation | Persistent bar: product, environment, health, search, six pages. | Left rail of labelled dials. | Graph as navigation. |
| Dashboard | A strip of instruments, then executions. | A grid of gauges. | A full-page topology. |
| Data viz | Counters, state shapes, one map. | Meters everywhere. | Force-directed graph. |
| Interaction | Filter, inspect, open. | Dials and toggles. | Drag, zoom, pan. |
| Signature | The state shape + word; the Agent Activity Map. | The meter. | The graph. |
| Cost to this console | Fits every page it has; no new route. | Needs controls the console lacks (dials). | A graph on every page forces data the store does not record. |

**Choice: A, with B's discipline and C reduced to one map.** Mission control gives the six pages one language
without a control the console does not have. Industrial intelligence keeps its meter (the existing usage
gauge) and its restraint (hairlines, monospace for figures, no decoration). The living network is
reduced to the show/hide Agent Activity Map of the Runs page (`R-OG-48.2`), drawn only from what the store
records: a graph "on every page" would show relations nobody recorded.

## What the design system is

One stylesheet, `orchestration/web/assets/app.css`, revised in place: the themes, the scales, the semantic
colours, the shell, the components, the pages, the narrow layouts, in that order. Each token is defined once;
there is no second layer over the first. The default look is the new identity in dark and in light; the eight
other themes keep their measured values.

## Roles (`R-OG-49.1`)

| Role | Who | Sees | Does |
| --- | --- | --- | --- |
| Designer and developer | the `ui_designer` and `developer` of the run | everything | builds, captures, corrects |
| Design critic | a separate subagent in a fresh context | only the PNGs rendered with `python tools/shoot.py` and the intended direction | scores, lists five weaknesses and corrections |
| Quality assurance | the `tester` | the tree, the tests, the pages | checks function, responsiveness, compatibility; approves nothing the builder wrote alone |

No role approves its own work.

## Rounds (`R-OG-49.2`)

The critic is a separate subagent with a fresh context. It received only the PNGs rendered with `python tools/shoot.py --themes dark --widths 320,1024,1440` and this intended direction: "mission control: one coherent design system, graphite and slate surfaces, a single electric-blue accent, state as a word plus a shape, calm dense layout, persistent top navigation, no gradient, glow or glass, technically credible rather than generic". It scored identity, composition, typography, hierarchy, spacing, clarity, consistency, usability, technical credibility and absence of generic design out of 10, and named the five worst weaknesses. The PNGs are under `build/design/round1/` and `build/design/round2/` (not versioned; `build/` is ignored).

### Round 1

PNGs: `build/design/round1/*-dark-{320,1024,1440}.png`. Overall **4.7 / 10**.

Five worst weaknesses:

1. Providers: every card repeats the disabled-control explanation and "console state unavailable".
2. Runs at 1024 and 320: headers split mid-word ("AGE/NT") and the timestamp wraps to three lines.
3. All pages: body text is large and bright against tiny labels; "not recorded" filler at full weight.
4. Run detail: steps are loosely aligned fragments with repeated "not finished".
5. Empty states: empty Agent Activity Map columns, Ollama headers wrap per letter, long unused areas.

Corrections applied: table headers no longer break inside a word (`th[scope="col"]`); the Kind and Phase columns hide between 640 and 1200 px; created times are monospace; an empty map column reads "<title>: none recorded".

### Round 2

PNGs: `build/design/round2/*-dark-{320,1024,1440}.png`. Overall **5.4 / 10**.

Five worst weaknesses:

1. Providers: card clutter, repeated "Disabled: ..." text per control.
2. Run detail: pending steps repeat "Attempts 0 (-)", "not finished", "not recorded".
3. Runs at 320: stacked label lists; the map dumps long link lists.
4. Questions, Ollama, Launch at 1440: unframed content on a mostly empty canvas.
5. Header at 320: the brand wraps over three lines; the KPI strip is unaligned.

Correction applied: the "Mission control" tag is hidden at 320 px so the brand stays on one line.

### Remainder after round 2

Rounds stopped at two, short of the 9/10 target, because the remaining corrections change markup that existing tests pin (the per-control "Disabled:" reason text required by R-OG-20, the step-row fields, the question and Ollama page structure). Recorded in `docs/tasks/run-9044db6c9e39-decisions.md` as reservation R2: owner `ui_designer`, reopen condition: the next design cycle (a page-level read-only banner for Providers, a compact step table, panels around Questions and Ollama, a two-column Launch with the "What will run" summary).
