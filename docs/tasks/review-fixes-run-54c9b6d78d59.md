# Review fixes — implement step 2 of run 54c9b6d78d59 (release v2.9.7)

Owner: Developer (primary thread). Scope: the blocking findings and implement-owned
reservations returned by the review of commit `8718455`
(`docs/tasks/review-run-54c9b6d78d59.md`), plus the defects that reading the browser
screenshots exposed. Phase dev: open decisions are recorded in
`docs/tasks/run-54c9b6d78d59-decisions.md`.

## What was fixed

| Finding | Fix | Evidence |
|---|---|---|
| B1 contradictory Windows test records | Windows suite run for real via `.venv/Scripts/python.exe` (Windows interop from WSL); VERIFY note rewritten with real per-host results | `docs/tasks/VERIFY-full-suite.md` |
| B2 missing served-surface tests | R-OG-82.4, R-OG-82.5, R-OG-83.3 surface tests added | `tests/test_omission_reasons.py`, `tests/test_web_analysis.py`, `tests/test_orchestration_state.py` |
| C `from_transcripts` captured the type | transcript path never records `subagent_type` (D-6); role attribution survives | `orchestration/delegations.py`, `TranscriptTests` |
| R-1 raw git stderr stored (D-12) | `delivery.sanitize_reason` scrubs URLs, credentials, absolute paths; applied in `default_git` and again before storing | `orchestration/delivery.py`, `SanitizeReasonTests` |
| R-a manual retry did not clear | `deliver` marks the run on failure and clears on success, by branch | `orchestration/__main__.py`, `Store.run_id_by_branch`, `ManualDeliverTests` |
| R-3 unbounded `subagent_type` | bounded to 64 chars of `[A-Za-z0-9._-]` | `orchestration/delegations.py` |
| Poll patched a wrong explanation over the page's (found by screenshot) | `projection` reads the plan from the console's checkout, same tree as the page route | `orchestration/web/server.py`, `ServedExplanationTests` (red-first verified) |
| Runs-list Failed filter missed `delivery failed` (found by test) | app.js `STATE_GROUPS.failed` carries the word | `orchestration/web/assets/app.js` |
| Stale carriers (pre-existing at HEAD) | version literals to `v2.9.7`; census skip-list entries; 24 as-built anchors re-derived | `tests/test_carrier_figures.py`, `docs/design/as-built/launch-surface.md` |

## Browser screenshots — captured, read and described

Captured with the `tools/shoot.py` machinery (headless Chromium over CDP, loopback synthetic
console, no real run, no secret) by `build/previews/shoot_v297.py`; images in
`build/previews/v297-shots/` (untracked). Widths 390, 1024, 1440 px; light (`system`) and dark.
Every image below was read; what was NOT tested is named at the end.

- `parallel-system-1024.png` — run page, TASKS section: the explanation reads
  **"2 tasks, at most 4 at once"**, "At most 4 developers at once. The list is read-only.", and
  the table lists T1/T2 queued with agent vibe. Light theme, cards stacked, no overflow.
- `shared-system-1024.png` and `shared-dark-1440.png` — the shared-file kind reads
  **"serial: tasks T1 and T2 both own shared.py"** above the same read-only table; the dark
  1440 px capture shows the same string in the dark palette with the wide two-column inspection
  layout intact.
- `limit1-system-1024.png` — the limit-one kind reads **"serial: 2 tasks, at most 1 at once"**
  and "At most 1 developers at once." (singular grammar is spec-pinned; recorded as a
  reservation in the decisions file).
- `noplan-system-1024.png` — the no-plan kind reads **"serial: the plan declares no tasks"**
  with the single T1 row listed.
- `helper-system-1024.png` — the analysis section reads "Recorded while this run ran: 2
  delegations.", then the helper note **"A helper is a generic subagent doing exploration or
  work for the team lead, not one of the twelve roles."**, then the table: one row
  `implement / team_lead / helper (general-purpose) / answered / recorded` whose Why says the
  flow table does not declare the link, and one `developer` row whose Why says the link is
  declared and answered. R-OG-82.1/82.5 served.
- `helper-system-390.png` — the same page at 390 px: every card stacks full-width, the steps
  and inspection blocks reflow to one column, no card content overflows sideways; the top
  navigation row clips at the right edge (pre-existing scrollable-nav behaviour, recorded as a
  reservation).
- `delivery-system-1024.png` and `delivery-dark-1024.png` — the run page state chip reads
  **"delivery failed"** (red dot) with phase dev, the implement step shows passed and "Current
  step: none: the run is complete"; light and dark palettes both render the chip and tables
  legibly. R-OG-83.3 served on the run page.
- `runs-list-system-1024.png` — the Runs page overview strip counts **FAILED 1** and "NEEDS YOU
  FIRST … failed"; the first row's State cell reads **"delivery failed"** and its Blocked-by
  cell reads **"delivery failed; run: python -m orchestration deliver --release"**; the footer
  reads "Version v2.9.7". R-OG-83.3/83.4 served in the list.

The first capture pass exposed the poll/page disagreement: every explanation kind rendered
"serial: the plan declares no tasks" in the browser although the server-rendered HTML was
correct, because the auto-refresh poll recomputed the string from the state directory. The fix
and its red-first regression test are listed above; all images here are from the post-fix pass.

Not tested: real drag, wheel and touch through CDP (no interactive driver in this session — the
captures are static loads); the 320/768/2560 px standing widths for these specific surfaces
(the standing suite covers them for the pages generally); item 4 (WebGL2) has no implementation
to photograph (OD-6).

## Verification

- Targeted modules (WSL, `~/.venvs/acpgen/bin/python`, CPython 3.14.10): all green — see
  `docs/tasks/VERIFY-full-suite.md` for the full-suite results on both hosts at the final SHA.
- Red-first: `ServedExplanationTests` was run against the reintroduced bug (fails) and the fix
  (passes); the new B2/C/R-1/R-a/R-3 tests were written against the fixed code and each asserts
  the served surface, the stored row or the printed line, not an internal helper alone.
