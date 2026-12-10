# Plan of run dcf84289da0f

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

release v2.7.1
Implement spec/orchestrator_gui.md sections 34, 35 and 36 (R-OG-34.1 to R-OG-34.7, R-OG-35.1 to R-OG-35.5 and R-OG-36.1 to R-OG-36.7) and nothing else.
Build on the delivered v2.7.0 code: fix and extend it, do not rewrite it.
The ux_analyst and the ui_designer do the theme work: measure the ten themes first, repair every pair under WCAG 2.2 AA,
define each token once, add a favicon to every page, and propose the candidate themes (3 in dev, one drawn from the
project's context, each with its specimen at the five sizes and its favicon). The candidates are offered, not adopted.
Make the Ollama card read Ollama itself on loopback (version and models), enable Measure, Download and Uninstall while it
answers, and say not reported where nothing is measured.
Make the usage gauges of the Providers page read the wording the CLI prints for /usage (current session and current
week lines, reset times placed by their named zone), show the sign-in warning and the CLI version, and show the usage percentage beside each agent in the launch window.
Cover it offline with a stub Ollama, a synthetic usage report, the two plants of R-OG-34.7, the two of R-OG-35.5
and the two of R-OG-36.7.
Raise the version to v2.7.1 in the authority with an S1 item, re-pin, and re-run the spec gate.
Work on the task branch the console creates and leave the worktree committed.

## Plan

# Plan for run dcf84289da0f: release v2.7.1 (R-OG-34, R-OG-35, R-OG-36)

I reviewed the draft plan against the spec. The spec carries the version row `v2.7.1` and sections 34 to 36, and no code under `orchestration/` or `tests/` implements any of it yet.

I made no commit and wrote no `docs/tasks/run-dcf84289da0f-decisions.md`, because the session is in plan mode (read-only). The decisions below are the content that file should receive when implementation starts.

## Review result

I made three corrections to the draft:

1. **Spec touch-up goes first.** Two spec edits are needed: Decisions 3 and 12 below. They must land and be re-pinned before any code increment, because the spec gate forces a `spec_specialist` pass on a changed spec (`agents/team_lead.md` rule 11). I added this as Increment 0.
2. **The S1 item is to be added, not "verified".** A grep of `old_spec/acpgen_and_monitor.spec` finds no v2.7.1 item. The version-table row at `spec/orchestrator_gui.md:123` exists, but the authority needs an `S1-` item for the raise, following the v2.5.0 precedent (`S1-42` to `S1-48`).
3. **Decision 3's spec tension is stated explicitly.** R-OG-34.1 says "No route … changes", while R-OG-34.5 requires favicon files "served from the console's own assets". The single allow-listed `/favicon/<name>` route needs one clarifying sentence in R-OG-34.1, or the spec contradicts itself. Everything else in the draft stands.

## Context

Spec sections 34, 35 and 36 are written, mirrored in French and pinned (latest pin `de5fbf0`). This release implements them on the delivered v2.7.0 code, fixing and extending it. Its scope is limited by R-OG-34.1 to `orchestration/web/`, `orchestration/bridge.py` and their tests, plus design and preview documentation.

Three problems drive it:
- The themes have four duplicated tokens and no favicon.
- The Ollama card assumes a containerised Ollama and shows "Disabled" with no version or models on a native loopback Ollama.
- The usage parser expects wording the real Claude CLI does not print, so it finds no windows on this host.

## Reconnaissance

**Spec clauses** (`spec/orchestrator_gui.md`, mirrored in `spec/orchestrator_gui.fr.md`):
- `### 34. Theme revision (R-OG-34)`: R-OG-34.1 (scope limit) to R-OG-34.7 (offline, two plants).
- `### 35. A usable Ollama card (R-OG-35)`: R-OG-35.1 (live loopback probe) to R-OG-35.5 (offline, two plants).
- `### 36. Usage gauges that read what the CLI reports (R-OG-36)`: R-OG-36.1 (the CLI's own wording) to R-OG-36.7 (offline, two plants).
- Built on:
  - R-OG-13: the Ollama card.
  - R-OG-17.1 to 17.3: usage source order.
  - R-OG-18.1 to 18.3: ten themes, persistence, no inline style or script.
  - R-OG-22.4: the control census.
  - R-OG-27: system time zone, one client-side formatter.
  - R-OG-33.5: candidate themes (3 in `dev`, one project-drawn, specimen at five sizes).
- The version row `v2.7.1` is already first in both files (R-OG-25).

**Files and functions touched:**
- `orchestration/web/assets/app.css`:
  - Ten `[data-theme]` blocks plus `:root` and the dark-media defaults.
  - Four tokens today, duplicated.
- `orchestration/web/assets/index.html`: no `<link rel="icon">`.
- `orchestration/web/assets/app.js`: `THEME_KEY`, `applyTheme()`, `primeUsage()`, model-action POSTs.
- `orchestration/web/views_json.py`:
  - `ollama()` (~L1153) reads a seeded `host_state.json`, never Ollama live.
  - `providers()` (~L1061).
  - `reading_summary()` (~L968) filters windows through the closed `USAGE_WINDOWS`.
  - `usage_readings()` (~L941) starts no child.
  - `launch_agents()` (~L433).
  - `PROVIDER_NO_VERSION = "-"` (L113).
  - `PROVIDER_EXECUTABLES` (~L206).
- `orchestration/web/server.py`:
  - `render_ollama_page()` (~L1335).
  - `action_control()` and `service_state()` (~L1105-1169) gate on write-service liveness only.
  - `usage_block()` (~L1172) is a plain `<p>`.
  - `agent_options()` (~L833) has no usage text.
  - Route table (~L76-110) has no favicon routes.
  - `_body()` and `_send()` are text-only.
  - `time_cell()` (~L490) is the R-OG-27 formatter to reuse.
- `orchestration/bridge.py`:
  - `loopback_json` and `loopback_refusal` (~L1119-1155).
  - `parse_status()` with `STATUS_PERCENT` and `STATUS_EXHAUSTED`, which has the wrong wording and drops unmatched or out-of-range lines.
  - `PROVIDER_STATUS_COMMANDS` (~L212).
  - `cli_reading()` (~L1170).
  - `_environment()` (~L1024).
  - `USAGE_WINDOWS` (~L242).
  - `OLLAMA_HOST` and `OLLAMA_PORT` (~L345).
- Tests:
  - `tests/test_web_themes.py`
  - `tests/test_web_providers.py`
  - `tests/test_web_usage.py` (holds the only `LoopbackOllama` stub, module-local)
  - `tests/test_web_controls.py`
  - `tests/test_web_launch.py`
  - `tests/support/web_fixtures.py`
  - `tests/support/contracts.py` (`THEME_TOKENS` has 4 entries; `AGENT_KINDS` is stale at 2 against `backends.AGENT_KINDS` at 3)

**Facts later steps need:**
- All ten themes' existing four pairs pass WCAG 2.2 AA. The lowest margin is Sand, Slate, Forest and Ocean rule-on-paper at 3.56 to 4.20, against a floor of 3.0.
- `zoneinfo` is stdlib and unused so far. The project has zero runtime dependencies, so an unresolved zone falls back to "as the CLI wrote it" and no `tzdata` is added.
- `views_json.py` has an AST-enforced "never opens an I/O channel" contract (`tests/test_web_read_api.py`), so the live probe lives in `bridge.py`.
- The static-asset path is text-only (`read_text`, `textsafe.printable()`), so favicon binaries need a binary branch.
- The agent-to-provider-slug mapping is only implicit today. `backends.AGENT_KINDS = ("vibe","codex","claude")` maps to `mistral`, `openai` and `anthropic` through `PROVIDER_EXECUTABLES`.
- `docs/tasks/run-dcf84289da0f-decisions.md` does not exist yet.

## Lessons from earlier reviews

| Class of error | Rule applied here | Acceptance check from the first increment |
|---|---|---|
| Carrier or narrative figures that do not match the tree (RD-552, RG-61..66, RV-15..17) | Every count, ratio and test name comes from a direct read of the current files, not from memory or an earlier run. | The task note's contrast table and test-name list come from one recorded read-only pass. A reviewer re-running the contrast formula on the committed hex reproduces the table. |
| Claims that cannot redden when the fix is reverted (F23, F26, RG-57, RG-59, RV-14) | Each plant is an isolated local change (string copy or scoped `mock.patch`, never a shared module mutation). The check it reddens is named up front. | The task note records each plant's diff and a reviewer-run revert that restores green. |
| Register, note and release figures disagreeing (F25, RG-56, RG-62, RG-63) | One set of figures (control census, token count, test count) is reused verbatim in the task note, the design note and CHANGELOG. | A diff of the three carriers shows the same numbers. |
| A missing-evidence row presented as closed (RV-8..12) | The design note states "no repair needed, table below" instead of omitting the table or claiming a repair. | The measured table is present and the note says whether any pair changed. |
| An old test asserting what the new requirement reverses | The existing "140% is dropped at parse time" assertion in `tests/test_web_usage.py` contradicts R-OG-36.2. It is flipped in the same commit that changes the parser. | `git show` of that commit contains both the behaviour change and the flipped test. |
| A carrier stating a pin or blob that the spec touch-up has since moved | Pin figures are re-measured after Increment 0 and cited by heading, not by line. | `sha256sum` and `wc -l` of the pair match the task note. |

## Decisions (to be copied into `docs/tasks/run-dcf84289da0f-decisions.md`; nothing blocks in dev)

1. **Seven tokens, each defined once.**
   - The tokens are `--ink`, `--paper`, `--rule`, `--accent`, `--focus`, `--meter-fill` and `--meter-track`.
   - `--focus` and `--meter-fill` carry `--accent`'s literal hex in each theme block. `--meter-track` carries `--rule`'s hex. They are literals, not `var()`, because the `TOKEN` regex in `tests/test_web_themes.py` only matches `#rrggbb`.
   - `:root` and `[data-theme="light"]` merge into one selector.
   - The `dark` block and the dark-media default stay as two copies, because the pre-JS fallback requires it. A new test asserts they are byte-identical.
   - Reason: the measurement found every new pair already passes AA, so none needs repair.
2. **The accent-on-rule pair inside a gauge is not required.** It is unsatisfiable in 7 of 10 themes, with ratios of 1.51 to 2.01 against a floor of 3.0. The governing pairs are meter-track on paper and the label text on paper. This is pinned in R-OG-36.2's acceptance text.
3. **One favicon route.** `/favicon/<name>` with a closed allow-list (`favicon.svg`, `favicon.ico`, `apple-touch-icon.png`).
   - `server.py` gets a binary branch (`read_bytes()` and `_send_bytes()`, no `textsafe.printable()`).
   - The spec edit is one sentence in R-OG-34.1 naming R-OG-34.5 as the exception.
4. **Container versus native provenance is never read from Ollama.** It comes from the console's own container record (R-OG-13.1), because `/api/version` and `/api/tags` report neither.
5. **The Ollama probe lives in `bridge.py`.** `ollama_probe(host, port, timeout)` reuses `loopback_json` and `loopback_refusal`. It is called from `server.py`'s two Ollama call sites, never from `views_json.py`, which keeps its I/O-free contract and avoids a circular import.
6. **Two independent action gates.**
   - Measure, Download and Uninstall are disabled when the write service is down (today's `service_state()`) or when Ollama does not answer (new).
   - The write-service reason wins when both fail, so R-OG-13.5 still holds.
   - Stop is unchanged.
7. **`PROVIDER_NO_VERSION` becomes `not reported`.** One constant serves R-OG-35.4 (Ollama version, GPU, image) and R-OG-36.4 (CLI version). No test asserts the old `"-"`.
8. **The usage-window label is free text.**
   - `USAGE_WINDOWS` stops gating CLI-sourced readings in `reading_summary()`. Otherwise every real-wording window would be dropped, which is exactly the regression the R-OG-36.7 plant targets.
   - It stays the closed schema for the on-disk cache, which this release does not touch.
   - Any number of `Current week (...)` lines then works.
9. **Out-of-range percentages are kept by the parser and suppressed at render time.** This reverses the current drop in both `parse_status` and `_windows_from_disk`. R-OG-36.2's check ("a planted 140% draws no bar") needs the sentence to survive as text. The old test is flipped in the same commit.
10. **`parse_status` returns `{"windows": [...], "notices": [...]}`.**
    - It is threaded through `cli_reading`, `usage_reading`, the sidecar JSON, `reading_summary` and `usage_block`.
    - `READING_VERSION` is bumped in both `bridge.py` and `views_json.py`, because the cache is local.
    - A sibling `cli_version` field is added (R-OG-36.4).
    - The persistence guards relax to `windows or notices or cli_version`.
11. **Reset-time placement.**
    - A dedicated regex parses `<Mon> <day>[, <h>:<mm><am|pm>]`.
    - The year is the current UTC year, rolling forward one year if the instant, resolved through `zoneinfo.ZoneInfo(<named zone>)`, is at or before now. This handles the December-to-January wraparound.
    - A zone `zoneinfo` cannot resolve is shown as the CLI wrote it, with no new dependency.
    - The result renders through the existing `time_cell()` and R-OG-27 formatter.
12. **The launch-window line is label plus percentage only.**
    - This matches R-OG-36.6's worked example and Check. The prose "and reset time" is corrected in the Increment 0 spec edit.
    - An `exhausted` window ranks as 100%.
    - The text is appended to the existing `<option>` label, with no new control.
    - At 80% or above it carries a plain-text warning, never colour alone, and the option stays enabled.
13. **A 3-entry agent-to-provider map.** It is `claude→anthropic`, `vibe→mistral`, `codex→openai`, placed beside `PROVIDER_EXECUTABLES`, with a `most_consumed_window()` helper beside `reading_summary`. New tests use `backends.AGENT_KINDS`. The stale `contracts.AGENT_KINDS` is noted as out of scope.
14. **Security pins from the ITSO (Low or Medium, non-blocking in dev).**
    - The gauge label and notice text go through `_escape()`, with a test where a planted unescaped bypass reddens.
    - The Ollama probe and the `--version` child get the reload throttle that `probe_usage()` already has.
    - The `--version` child uses `_environment()`'s minimal environment only.
15. **Three candidate themes** (the dev quota): `console` (drawn from the project's own terminal and orchestration-console context), `graphite` and `rose`.
    - Each has seven tokens and a one-line rationale.
    - Each ships static specimens under `build/previews/themes/` at 320, 768, 1024, 1440 and 2560 px, plus its favicon.
    - They are offered only. The picker stays at ten options unless the operator names one in the decisions file.
16. **Documentation.**
    - One task note, `docs/tasks/orchestrator-gui-v2.7.1.md`.
    - One design note, `docs/design/theme-revision.md`: the ten-theme measured table (extended to the Providers page), the favicon's 16 px render, and the candidates' rationale.
    - The CHANGELOG v2.7.1 entry is rewritten from "specified and not yet implemented" to the actual changes.

## Specialist contributions

| Role | Contribution or reason for no impact |
|---|---|
| `ux_analyst` | Flow contract for card states, gauge and notice layout, launch-window line placement and candidate previews. Consumed by Decisions 4, 9, 12 and 15. Flagged the `<select>`-only visibility trade-off. Matches the scope (a visual interface is touched). |
| `ui_designer` | Measured the ten-theme table (zero repairs), the token set, the favicon design and the three candidates. Used in Decisions 1, 2, 3 and 15. Matches the scope. |
| `analyst` | Resolved the provenance and time-zone ambiguities. Named test ownership. Flagged the zone and year path as the riskiest plant and recommended the seventh plant. |
| `architect` | Designed the probe placement, parser and schema, time-zone design, launch-window wiring and mapping. Raised the favicon-route tension (Decision 3). |
| `itso` | No Critical or High findings. Three Low or Medium reservations pinned as Decision 14. No security dimension in the theme or favicon work. |
| `developer` | Confirmed feasibility. Corrected the probe placement and the binary-asset path. Supplied the increment sequence and the list of existing tests that break. |
| `tester` | Test-to-module mapping and the six plants' mechanics. Found that `LoopbackOllama` needs promoting. Found the 140% contradiction (Decision 9). |
| `documentalist` | Structure of the task note, design note, release note and CHANGELOG (Decision 16). |
| `spec_specialist` | Owns Increment 0 (two spec sentences, re-pin, S1 item). Consulted once, read-only, in the framing step. |
| `dba_dwh_specialist` | No impact. Only web assets, in-process HTTP and CLI-spawn logic, and their tests change. The sidecar `READING_VERSION` bump is a local cache, not a database artifact. |
| `operator_delegate` | No impact. No operator decision is open. |

## Increments (all delivered, one after another, on one task branch)

**Increment 0: spec touch-up and pin.** Owner: `spec_specialist`.
- Add the clarifying sentence to R-OG-34.1 (Decision 3) in both files.
- Correct R-OG-36.6's "and reset time" (Decision 12) in both files.
- Add the `S1-` item for the v2.7.1 raise in `old_spec/acpgen_and_monitor.spec`.
- Re-pin with `git rev-parse HEAD`, sha256 and line count of both files, before and after, in the task note.
- Re-run the spec gate.
- Acceptance: the pin commit is separate, the EN and FR first rows are equal (R-OG-25), and the gate is green.

**Increment A: themes, tokens and favicon (R-OG-34.1 to 34.7).** Owner: developer, with the `ui_designer` values.
- Files:
  - `app.css`: merge `:root` and light, add 3 tokens × 10 blocks plus the defaults.
  - `index.html`: three `<link rel="icon">`.
  - `server.py`: favicon route and binary branch.
  - `tests/test_web_themes.py`.
  - `tests/support/contracts.py`: `THEME_TOKENS` goes from 4 to 7.
  - `build/previews/themes/{console,graphite,rose}.css` and specimens.
  - `docs/design/theme-revision.md`.
- Acceptance:
  - `python -m unittest tests.test_web_themes` is green.
  - Plant 1 lowers Sand's rule or meter-track pair to a measured ratio of about 1.55 and reddens only Sand's row.
  - Plant 2 removes `--meter-track` from `ember` only and reddens only `ember`'s row.
  - Every served page carries one `<link rel="icon">` and the files are served with their types.
  - The 16 px render is in the design note.
- Preview: `python -m orchestration web`, then load `/`, `/launch`, `/questions` and `/providers` at five widths in all 11 picker options.

**Increment B: Ollama card (R-OG-35.1 to 35.5).**
- Files:
  - `bridge.py`: `ollama_probe()`.
  - `server.py`: two call sites and the combined gate.
  - `views_json.py`: `ollama()` takes a probe result, and `PROVIDER_NO_VERSION` changes.
  - `tests/support/web_fixtures.py`: promote `LoopbackOllama`.
  - `tests/test_web_usage.py`, `tests/test_web_providers.py` and `tests/test_web_controls.py`: rewire them to the live stub.
- Acceptance:
  - With the stub answering `/api/version` and `/api/tags`, the card reads Enabled with the live version and models. Actions are enabled and act once per confirmation. The list re-reads after each action.
  - With the stub closed, the card reads Disabled with a reason, all three actions are disabled with text, and it says "No model reported".
  - Where nothing is measured, it says `not reported`.
  - Plant 1: the card ignores the live model list.
  - Plant 2: an action is enabled while the stub is closed.
  - Each plant reddens on its own.
- Preview: start a stub on `127.0.0.1:11434`, load `/ollama`, and toggle the stub.

**Increment C: usage parser and schema (R-OG-36.1 to 36.5).** This lands before D.
- Files:
  - `bridge.py`: `parse_status`, `{windows, notices}`, `cli_version()`, `READING_VERSION`, zone and year resolution.
  - `views_json.py`: `reading_summary()` and `READING_VERSION`.
  - `tests/test_web_usage.py`: flip the 140% test and add the spec's three-line sample.
- Acceptance:
  - The sample (session 7%, week 27%, sign-in warning) gives two windows with correct reset instants and one notice, with nothing dropped.
  - A third `Current week (...)` line gives a third window.
  - Plant 1 (R-OG-36.7): the parser drops one window.
  - Plant 2 (R-OG-36.7): the renderer draws a gauge for an unreturned value.
  - Extra plant: a December-to-January wraparound resolves to the correct next year.
  - Each plant reddens on its own.
- Preview: a `python -c` snippet feeds `bridge.parse_status` the sample.

**Increment D: card and launch-window rendering (R-OG-36.2, 36.3, 36.4, 36.6).**
- Files:
  - `server.py`: `usage_block()` with `role="meter"`, the out-of-range text-only branch, notices and the version; `agent_options()` with the usage line.
  - `views_json.py`: the agent-to-provider map and `most_consumed_window()`.
- Acceptance:
  - A stored 7% and 27% reading renders two meters with labels, reset times and `role="meter"`.
  - A stored 85% reading shows the warning beside its agent, and Launch stays enabled.
  - An agent with no reading shows `usage not reported`.
  - A planted 140% draws text and no bar.
  - A stub CLI's `--version` renders, and a silent one renders `not reported`.
  - A provider with no usage command keeps R-OG-17.3's sentence with no meter.
  - Loading the launch window spawns zero children, asserted by a spawn-counting stub.
  - The unescaped-label plant reddens (Decision 14).
- Preview: seed a sidecar reading, load `/providers` and `/launch`, and check 320 px for no horizontal scroll.

**Increment E: documentation and close.**
- Write the task note, design note and CHANGELOG (Decision 16).
- Write the release document `docs/releases/v2.7.1.md`.
- Re-pin, re-run the spec gate and run the full suite.
- Record the reservations.

## Verification

- `python -m unittest discover tests` is green at each increment's commit. The seven plants (six required plus the extra) are each reverted and rechecked independently by a reviewer other than the implementer.
- The control census (R-OG-22.4) is diffed before and after. It may change only in the picker's options and the Ollama card's actions.
- R-OG-34.1's "no module outside `orchestration/web/`, `orchestration/bridge.py` and their tests" is checked by a `git diff --stat` review at integration, not by a unit test. The only other paths allowed are:
  - `spec/`, `old_spec/`, `orchestration/pins.py`
  - `docs/`, `build/previews/`, `CHANGELOG.md`
- Pin discipline: after any write under `spec/`, record the sha256 and line count of both files of the pair. The spec gate is re-run at the new blob and the ITSO verdict is re-issued. Citations are anchored by heading, not by line.
- The tester and ITSO review the same synchronized task commit independently. In dev their findings are recorded as reservations, with owner and reopen condition, in the decisions file and do not block.
- Delivery follows AGENTS.md: the console merges `--no-ff` into `main`, pushes and creates `v2.7.1`. The operator is asked "Commit and push / Commit only / Keep changes local" at the end.

## Operator decisions

None are required. The only item the operator may wish to answer is whether to adopt any of the three offered candidate themes. By default none is adopted.
