# Visual brief, render tool and task budgets (R-OG-38)

## What changed

- `docs/design/brief.md`: the visual brief both design roles read first (audience, references to
  fill, visual language, what is rejected, evidence required).
- `tools/shoot.py`: renders the console's pages to PNG at 320, 768, 1024, 1440 and 2560 px with the
  host's Chrome or Edge, no package to install (`python tools/shoot.py --pages /launch`).
- `docs/design/journeys.json` and `tests/test_web_journeys.py`: the launch task costs 31 controls
  before its primary action today (`current`), the target is 12; the count may not rise.
- `agents/ui_designer.md` (principles 1, 3, 8, 9) and `agents/ux_analyst.md` (evidence rule 6): the
  brief is read first, the render is looked at, tasks carry a budget, a browser-default look is a defect.
- `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`: section 38, `R-OG-38.1` to `38.6`.

## How to try it

`python tools/shoot.py --pages /launch --themes system --widths 1024`, then open
`build/shots/launch-system-1024.png`; `python -m unittest tests.test_web_journeys tests.test_shoot_tool`.

## Blob pin of the release pair

Written in its own commit after the spec write (`dc607ce`; previous pin at `b11b810`).

| | before | after |
| --- | --- | --- |
| `spec/orchestrator_gui.md` sha256 | `2f765a0cc1fd2a03fb0059189455af5f4c353b1805d3c35ee1eee5204647ac1e` | `4bf393703125790def7a8f6fc97a333f72d06fca793599888c4df46d7f40424c` |
| `spec/orchestrator_gui.md` lines | 1451 | 1485 |
| `spec/orchestrator_gui.fr.md` sha256 | `f2d5acac13b2077ce0b2d0303ff0a646c03404a697e120cbf0c5924bff8f2585` | `9256f20ddff0f021ac0c60f59f0d922130989cefebb7fed720c90f582d20b307` |
| `spec/orchestrator_gui.fr.md` lines | 1413 | 1452 |

Both blobs differ from the previous pin. `PINS` and `PINNED_COMMIT` in `orchestration/pins.py` are
re-pinned; the ITSO verdict must be re-issued at the new blobs before the next landing.

## Known limitations

- The brief's reference table is a default until the operator names `R4`.
- The images of the refresh itself belong to the run that implements it; only the renderer is here.
- `R-OG-38.1` to `38.5` bind the future refresh run; `38.4` and the image check of `38.6` are covered now.
