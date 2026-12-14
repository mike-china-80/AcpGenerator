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

The rounds are appended below as they are run.
