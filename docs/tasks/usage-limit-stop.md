# Usage limit stops the run, and never overwrites the plan (R-OG-37)

## What changed

- `orchestration/__main__.py`: a failed step whose result carries the agent's usage-limit
  line stops the run (exit 1), names the line and spends no retry (`R-OG-37.1`).
- `orchestration/delivery.py`: `usage_limit_message` finds that line; `record_plan` writes
  nothing and commits nothing for it (`R-OG-37.2`).
- `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`: section 37, `R-OG-37.1` to `37.3`.
- The suite no longer depends on the host (agent and provider availability stated by the
  fixtures, sqlite handles closed, a refused symbolic link skips) and its figure tables and
  as-built page were re-anchored.

## How to try it

`python -m unittest tests.test_usage_limit_stop`, then the whole suite.

## Blob pin of the release pair

Written in its own commit after the spec write.

| | before (`6052bae`) | after (`6cebc9c`) |
| --- | --- | --- |
| `spec/orchestrator_gui.md` sha256 | `ce9f912f9160877d7b21eca23b1675e77701bd8f5fe0f721213933e8a92034ec` | `06e47e3e7c05b4cfbe7a1cecec4bcd111693232829494391bbf190ad7fd2cea7` |
| `spec/orchestrator_gui.md` lines | 1427 | 1451 |
| `spec/orchestrator_gui.fr.md` sha256 | `2aeb43ff64299c6b58ff7b6e9575d79b1e9c5ccdae96659ad80e406f5dcf0460` | `79f7feb3465b226ddcb5b7663eb4a889be7dd1a22ffa498d90e7e505f3f2ce0e` |
| `spec/orchestrator_gui.fr.md` lines | 1388 | 1414 |

Both blobs differ from the previous pin. `PINS` in `orchestration/pins.py` is re-pinned.
The specification-gate verdict (ITSO included) must be re-issued at the new blobs before
the next landing.

## Known limitations

- `R-OG-37.1` is covered at the helper (`usage_limit_message`), not through the retry loop;
  `R-OG-37.2` is covered through `record_plan`. The two plants of `R-OG-37.3` are not written yet.
