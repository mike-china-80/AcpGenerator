# Launch page: redline sheet

Derived from: ## 22. The console's web surface and its two declared listeners (normative)

Owner: `ui_designer` (`agents/ui_designer.md`). Flow: [flows/launch-a-run.md](flows/launch-a-run.md).
Specimen: `build/previews/launch-page-<width>.html` (local, not committed; see
"Specimen" below). Copy: [launch-page-copy.md](launch-page-copy.md).

## Redline against the v2.6.0 page

| Element | v2.6.0 | v2.7.0 | Note |
| --- | --- | --- | --- |
| Spec file field | Text input, default `orchestrator_gui.md` | Unchanged | |
| Typed request | Textarea, `disabled`, with a reason | Textarea, enabled, `rows="4"`, one help line | R-OG-31.1 |
| Project | Absent | Select: "The console's own checkout" plus the allow-list | R-OG-24.1, 24.3; a select, never a free path |
| Phase | Select `dev` / `prod` | Unchanged | |
| Developers at once | Absent | Number input, `min="1"`, default `20` | R-OG-23.2; empty means the default |
| Deliver at the end | Absent (the argv always suppressed delivery) | Checkbox, checked, label "Deliver at the end", one help line | R-OG-29; the label is bound with `for` |
| Branch | Text input with a placeholder | Unchanged | R-OG-21.1 |
| Agent and model per step | Five steps, selects and model inputs with `datalist` | Unchanged in shape | R-OG-20, 31.2 |
| Launch button | Enabled | Enabled; disabled only with neither spec nor request, and then with a text reason | R-OG-31.3 |

## Layout rules

- The Flow fieldset stacks its rows in this order: spec file, typed request, project,
  phase, developers at once, deliver, branch. The reading order is the order of
  the flow.
- Every field has a visible label bound with `for`. A checkbox's label follows the
  box and is bound with `for` too.
- Under 320 px nothing sits beside anything else: each row is one column, and the
  page has no horizontal scrollbar.
- Help lines use the existing `reason` class, so they read the same in every theme.

## Widths the specimen is checked at

320, 768, 1024, 1440 and 2560 CSS pixels. At each width the specimen is checked for
a horizontal scrollbar and for every label being associated with its control.

## Specimen

The specimen is a local HTML file per width under `build/previews/` (ignored by
git, see `.gitignore`). The themes are three candidate stylesheets under
`build/previews/themes/`. The `dev` phase carries the three candidates; the operator
picks one in the next run.
