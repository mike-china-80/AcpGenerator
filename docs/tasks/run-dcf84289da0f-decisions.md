# Decisions of run dcf84289da0f (release v2.7.1, phase dev)

Phase `dev`: nothing blocks (`agents/team_lead.md` rule 10). Each open choice below is
recorded with the choice made, the reason and the question for the operator. Open
findings are reservations with an owner and a reopen condition. No operator answer
exists in this file yet, so none is binding.

The plan's decisions are `docs/plans/run-dcf84289da0f-plan.md`, Decisions 1 to 16.

## Decisions taken as the plan set them

| # | Decision | Implemented as | Question for the operator |
|---|---|---|---|
| 1 | Seven tokens, each defined once; `:root` and light merged | `app.css`: `:root, [data-theme="light"]` is one block; dark-media default kept as a copy, identical to `[data-theme="dark"]` (tested) | none |
| 2 | Accent on rule inside a gauge is not a required pair | Not required; the track on paper and the label on paper are the governing pairs; stated in the design note | none (a spec pin of this text is a reservation, R4) |
| 3 | One favicon route `/favicon/<name>`, closed list of three | `server.py` `FAVICON_FILES`, `_serve_favicon`, `_send_bytes`; spec sentence in R-OG-34.1 (commit `c6a70f4`) | none |
| 4 | Container versus native provenance from the console's own record | Image shown only with a `container` flag in the console's record; otherwise `not reported` | none |
| 5 | The Ollama probe lives in `bridge.py`; `views_json` keeps no I/O | `bridge.ollama_probe()`, called from `server.py` at both call sites | none |
| 6 | Two independent gates; the write-service reason wins | `server.ollama_gate()`; the test `test_the_write_service_reason_wins_when_both_limbs_fail` | none |
| 7 | `PROVIDER_NO_VERSION` becomes `not reported` | Renamed `NOT_REPORTED` = `not reported`; no `-` remains on the card | none |
| 8 | Usage-window labels are free text for CLI readings | `reading_summary` gates the closed `USAGE_WINDOWS` for the disk source only | none |
| 9 | Out-of-range percentages kept; text only at render | Parser and disk path keep them; `in_range` decides the bar; test flipped in the same commit | none |
| 10 | `parse_status` returns `{windows, notices}`; `READING_VERSION` 2; `cli_version` | Done; the persistence guard is `windows or notices or cli_version` | none |
| 11 | Reset placed by its named zone; year rolls forward | `bridge.resolve_reset()`; zone unknown or missing: shown as the CLI wrote it | none (see reservation R8) |
| 12 | Launch line is label plus percentage; exhausted is 100; warning at 80 | `server.agent_usage_text()`; spec R-OG-36.6 corrected in `c6a70f4` | none |
| 13 | Three-entry agent map; `most_consumed_window` | `views_json.AGENT_PROVIDER`, `most_consumed_window()` | none |
| 14 | Security pins: escape, throttle, minimal environment | Labels escaped (test `test_the_label_is_escaped_and_never_raw_markup`); `--version` uses `_cli_child` and `_environment()`; the Ollama probe throttle differs, see deviation D5 | none |
| 15 | Three candidate themes, offered only | `console`, `graphite`, `rose`; specimens and favicons under `build/previews/themes/` (local); not in the picker | Adopt one of the three? Default: none. |
| 16 | Documentation | `docs/tasks/orchestrator-gui-v2.7.1.md`, `docs/design/theme-revision.md`, `docs/releases/v2.7.1.md`, CHANGELOG entry | none |

## Deviations and additions made while implementing

- **D1 - closed Ollama shows the recorded rows, disabled.** The plan said the card reads
  `No model reported` when Ollama is closed. R-OG-35.3 requires the three actions to be
  disabled with their reason, and the Stop note says the models are kept, so the recorded
  rows stay visible with disabled actions. `No model reported` is shown when nothing is
  recorded. The rows say `The rows are the models recorded before; Ollama did not report
  them on this load.` A recorded model is not selectable while Ollama is closed.
- **D2 - GPU always `not reported`.** No GPU is measured by this build; the seeded GPU
  value is not shown (R-OG-35.4).
- **D3 - the usage read runs two children.** The status child and the `--version` child
  each run through `_cli_child`. The spawn-count tests count status calls only. A read
  therefore costs two spawns, once per interval as before.
- **D4 - a model action reloads the page on success.** R-OG-35.3 asks that the list be
  read again; the reload does that. The one-line result is lost on the reload (reservation R9).
- **D5 - Ollama probe throttle.** Decision 14 asked for the reload throttle that
  `probe_usage()` uses. R-OG-35.1 requires a probe on each load, so the throttle is a
  one-second memory of the last answer for the same endpoint, and the page reads the live
  answer again after that second. The ITSO reservation is open (R5).
- **D6 - stale carrier figures frozen, not re-stated.** `tests/test_carrier_figures.py`
  compares the v2.6.0 census table and release document with live counts. Three web
  modules changed on purpose (`test_web_providers` 34, `test_web_themes` 12,
  `test_web_usage` 63 at v2.6.0), so `PUBLISHED_BEFORE_V270` now keeps those published
  figures, with a comment (reservation R6).
- **D7 - S1-59 named in the version row; a second spec write and re-pin.** The carrier test
  reads the current release row and requires it to name the last S1 item. The v2.7.1 row
  now names `S1-59` in both files (`6efab8e`), and the pin moved again (`cfeeaa0`). The
  pins are `md e363bcd5…645d`, 1427 lines, and `fr ff68be12…3ec`, 1387 lines.
- **D8 - pre-existing stale as-built claim corrected.** `docs/design/as-built/launch-surface.md`
  said the typed-request field is disabled; R-OG-31 (v2.7.0) made it enabled. The row now
  states the current line and state, and its anchors follow the moved code.
- **D9 - test isolation from the host's Ollama.** This host runs a real Ollama 0.40.21 on
  `127.0.0.1:11434` with models. The suite never reads it: `RunningServer` points the card
  at a closed port by default, or at a stub the test names.

## Reservations (open findings, non-blocking in dev)

| ID | Finding | Owner | Reopen condition |
|---|---|---|---|
| R1 | The tester's independent verification and the ITSO's independent security review were not run as separate sessions in this step; the implementer's own checks are recorded instead. | `tester`, `itso` (Project Lead to assign) | Before integration into `main`; the reviews are then run on the synchronized commit. |
| R2 | The Documentalist's review of the task note, the design note and the release note was not run as a separate session. | `documentalist` | Before integration. |
| R3 | The plant reverts were run in-test (each plant is a planted variant in the same test). A reviewer has not reverted each change in the tree and seen it go green. | `tester` | At the independent verification of R1. |
| R4 | Decision 2's acceptance text was not written into R-OG-36.2 (the spec touch-up listed only Decisions 3 and 12). | `spec_specialist` | At the next spec write under `spec/`. |
| R5 | The Ollama probe throttle is a one-second memory, not the `probe_usage` reload throttle (D5). | `itso` | At the ITSO's review of the loopback probe (R1). |
| R6 | The frozen figures of D6 keep the v2.6.0 counts for three modules; the census is not re-stated for v2.7.1. | `tester` | At the next release's census note. |
| R7 | The clean baseline (`df47bb9`) already had 34 failing tests on this host (environment: POSIX modes, `AF_UNIX`, sqlite on `/mnt/c`, the spec-count tests). The final run has 31 failures, all in that set. | Project Lead | On a host with POSIX modes and `AF_UNIX`. |
| R8 | A reset whose instant is at or before the read's clock rolls to the next year (the plan's rule). A reset the CLI prints for a time just passed would show a year later. | `architect` | When the CLI prints a reset already past. |
| R9 | A model action reloads the Ollama page; the one-line result is not kept (D4). | `developer` | At UX review of the Ollama card. |
| R10 | The GPU line is always `not reported` (D2). | `developer` | When a GPU source is measured. |
| R11 | Candidate themes are offered, not adopted (Decision 15). | operator | When the operator names one in this file. |

## Verification at the implementation commit

- Spec pin: `pins.pair_verdict('.')` returns `pinned` at `cfeeaa0`.
- Targeted modules, all green at the final tree: `tests.test_web_themes` (17),
  `tests.test_web_ollama` (21), `tests.test_web_gauges` (14), `tests.test_web_usage`,
  `tests.test_web_providers`, `tests.test_web_launch`, `tests.test_web_pages`,
  `tests.test_web_controls`, `tests.test_web_read_api`, `tests.test_design_checklist`,
  `tests.test_design_asbuilt`, `tests.test_release_docs`.
- Full suite on this host (`python3 -m unittest discover tests`, final tree): `Ran 1533 tests`,
  `FAILED (failures=31, skipped=4)`. The clean baseline (`df47bb9`) had 1485 tests and 34
  failures. Against that baseline, no failing test is new, and three baseline failures are
  fixed (the as-built line-cite test and two web-server banner/fixture tests). The 31
  remaining failures are the baseline's environment set (R7).
