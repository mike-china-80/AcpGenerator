# Plan of run 2cbd34e6ebc3

Written by the orchestration console from the `plan` step (passed), phase dev.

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

`ExitPlanMode` isn't available in this session, so I'll follow the original orchestration-console instruction instead: output the plan directly as my final message, ending with the OUTCOME line.

# Plan — release v2.7.1 (R-OG-34, R-OG-35, R-OG-36)

Run `2cbd34e6ebc3`, phase `dev`. This is the **plan** step: read-only, produced on task branch `task/v2.7.1`. Prior attempts of this same run already completed the **spec** phase (commits `084ad4b`, `a05607d`, `a5c2ac6`, `bba767a`, "spec(v2.7.1): …") and left two abandoned, incomplete candidate-theme stub files in `build/previews/themes/`. Both are accounted for below.

## Context

The operator asked for v2.7.1, implementing exactly spec sections 34–36 (R-OG-34.1–34.7, R-OG-35.1–35.5, R-OG-36.1–36.7) on top of the delivered v2.7.0 code — fixing and extending it, not rewriting it. Three defects motivate the release: (1) the theme set has never been measured against WCAG 2.2 AA and its tokens aren't guaranteed single-defined; no page carries a favicon; (2) the Ollama card assumes Ollama always runs as a managed container, so a host running Ollama natively (answering on `127.0.0.1:11434`) is wrongly shown as disabled with no version and no models; (3) the usage-gauge parser expects an invented wording instead of what the installed CLI actually prints for `/usage`, so the Providers page draws no gauge on a real host and the launch window shows no usage at all. R-OG-34.1 scopes the whole release tightly: only the theme tokens/picker/favicon, the Ollama card, and R-OG-35/36 may change — no other route, behaviour, or control.

**Verified ground truth (read, not assumed):** the spec text for sections 34–36 is already committed at `spec/orchestrator_gui.md:1286-1427`, and `orchestration/pins.py`'s `PINS`/`PINNED_COMMIT` already match HEAD — the spec phase of this run already did this work. No further spec write or re-pin is needed for this plan; see "Decisions" below for the S1-item tension this raises instead.

## Lessons from earlier reviews

Records of recurring defect classes from this project's long review history (runs `054582fed0fe`, `b4123a8825d5`, `0f551bf6afd1`, `174c396c2829`, `4bd0ee82e6c9`), each paired with the rule and the acceptance check in this plan designed to catch it from the first increment rather than at review time.

- **Buttons/refresh acting on the wrong target or not reloading state** (F21, F24, RG-61-class). Rule: any control reading live state must be gated by the exact reachability it just measured. Check: I9 separates "write-service up" from "Ollama reachable" as two independent gates and tests both combinations.
- **Figures in a task note/release doc that don't reproduce** (F25, RG-56, RG-41, RV-14..17 — recurring across nearly every review). Rule: every quoted count must be the literal output of a command run at pin time. Check: "Final gate run" names exact commands whose output must be quoted verbatim; the task note requires the test command next to its result.
- **Tests that can't redden when the defect is reintroduced** (F26, RG-57, RG-59, TS-6-04/06). Rule: every new test must be proven red-first (baseline green, temp-copy mutation red). Check: every plant increment (I6, I11, I18) requires both halves, following `tests/test_design_checklist.py:580-596`.
- **Invented values instead of a literal "not reported"/"not measured" sentinel** (RG-65; this project's own `OLLAMA_IMAGE` hardcode is the same class). Rule: nothing measured ⇒ the spec's exact sentinel, never a dash or a hardcoded example. Check: I8/I10 assert the literal strings and assert the old hardcoded value is absent.
- **Scope creep beyond the request's named sections** (several W5-class findings). Rule: R-OG-34.1's control-census constraint applies to review waves too. Check: final gate run includes `tests/test_web_controls.py` to catch census drift before review.
- **A version/authority citation contradicting the governing document's own rule** (RD-552; this run's S1-item tension). Rule: mint no new amendment-numbering item if the governing text says that numbering is closed. Check: Decision D-1 below.

## Specialist consultation record

This client dispatches delegated work from the primary thread (no nested subagent delegation available), per AGENTS.md's fallback clause.

- **Wave 0 — ux_analyst**: flow contract for the theme picker + candidate-theme offer, the Ollama card's new states (`Enabled`/`Disabled`+reason, per-model `not measured` vs. shown verdict, each action's enabled/disabled state+reason), and the usage card (one gauge per window, a text notice for a non-window line, `not reported` fields, the launch-window usage line). Output feeds `docs/design/` state notes only — no visual decisions, no new routes/pages.
- **Wave 1 — ui_designer**, consuming Wave 0's contract: R-OG-34.2 ten-theme contrast measurement/repair; R-OG-34.4's three candidates with specimens; R-OG-34.5's favicon; R-OG-36.2's gauge contrast/width. Candidates offered, not adopted — picker stays at ten + system.
- **Wave 2 — analyst, architect, dba_dwh_specialist, itso, developer, tester, documentalist** (parallel, each confined to its domain):
  - analyst: confirms every R-OG-34/35/36 Check is covered by exactly one increment, none unassigned.
  - architect: confirms the Ollama probe (I7) and parser rewrite (I12) extend `bridge.py`'s existing `loopback_json`/`cli_reading` abstractions rather than adding a parallel path; no route/interface change beyond I4's three favicon asset rows.
  - dba_dwh_specialist: no impact — no stored schema touched; the usage-reading sidecar's on-disk shape is unchanged.
  - itso: reviews I7's egress discipline (reuse of `loopback_refusal`/`LOOPBACK_NAMES`) and I4's favicon assets for CSP compliance (`img-src 'self'` already covers same-origin icons). A withheld verdict doesn't block this dev run.
  - developer: confirms each increment's file-level guidance names a real, already-verified function to extend; no increment requires a rewrite.
  - tester: confirms the six required plants (I6×2, I11×2, I18×2) are each assigned with a named, runnable test command.
  - documentalist: confirms the task-note/decisions-file templates match `docs/tasks/orchestrator-gui-v2.7.0.md` and `docs/tasks/run-ab5c99cb072f-decisions.md`.

No role was unavailable; all contributions above are recorded directly.

## Scope discipline (R-OG-34.1)

Every increment touches only: `orchestration/web/` (`assets/app.css`, `assets/app.js`, `server.py`, `views_json.py`), `orchestration/bridge.py`, their tests, `docs/design/`, `build/previews/`, and the two task/decisions docs. The only route-table change permitted is I4's three favicon asset rows. The control census (`tests/test_web_controls.py`) must stay unchanged except for the theme picker's own markup and the Ollama card's own controls.

## Increments

### Theme track

**I1 — Ten-theme WCAG 2.2 AA measurement + repair.** Outcome: a design note shows every token/text/control/focus-ring/gauge pair's computed contrast for all ten themes (reusing `tests/test_web_themes.py`'s `theme_blocks`/`block_tokens`/`failing_pairs`); any sub-floor pair repaired in `orchestration/web/assets/app.css` with before/after. Owner: ui_designer. Dependencies: none. Check: R-OG-34.2 — design note holds the table; existing plants (`test_a_planted_grey_reddens_its_own_theme_only`, `test_one_planted_pair_per_theme_reddens_that_theme`) stay green against the repaired CSS. Artifact: `docs/design/wcag-2-2-aa-checklist.md`, `build/previews/`. Test: `python -m pytest tests/test_web_themes.py -v`.

**I2 — Five-width renders of launch/run/questions pages.** Outcome: reproducible renders at 320/768/1024/1440/2560 CSS px in `docs/design/` and `build/previews/design/v2.7.1/<width>/<page>.html`. Owner: ui_designer. Dependencies: I1. Check: R-OG-34.2's render requirement + R-OG-36.2's 320px no-scroll — a width-scan test asserts no element exceeds the viewport at 320px on `/providers` and `/launch`. Test: `python -m pytest tests/test_web_static_scans.py -k width -v`.

**I3 — Token single-definition guard + planted missing-token ***REDACTED*** Outcome: the existing per-theme token-completeness check (cross-checked against `tests/support/contracts.py::THEME_TOKENS = ("ink","paper","rule","accent")`) gets the explicit planted test R-OG-34.3 names. Owner: developer + tester. Dependencies: I1. Check: on a **temporary copy** of `app.css`, delete one block's `--rule` declaration and assert the check fails; unmodified file still passes. Test: `test_a_planted_missing_token_reddens_the_token_presence_check`, via `python -m pytest tests/test_web_themes.py -k missing_token -v`.

**I4 — Favicon: SVG + ICO (16/32px) + 180px touch icon, same-origin.** Outcome: every page carries exactly one `<link rel="icon">` (+ apple-touch-icon), legible at 16px, no external asset. Owner: ui_designer + developer. Dependencies: none (sequenced after I1). Files: new `orchestration/web/assets/favicon.svg`/`favicon.ico`/`touch-icon.png`; three new `ROUTE_TABLE` rows in `orchestration/web/server.py`; head-builder gets the `<link>` tags. Check: R-OG-34.5 — fetch every page, assert exactly one icon link; the three asset routes return 200 with correct content-type. Test: `python -m pytest tests/test_web_pages.py -k favicon tests/test_web_routes.py -k favicon -v`.

**I5 — Three candidate themes, offered not adopted.** Outcome: `build/previews/themes/` holds 3 complete candidates (all four tokens, specimens at five sizes, favicon, rationale; one drawn from this project's own context); picker stays at eleven. Owner: ui_designer. Dependencies: I1, I4. **Abandoned stubs:** `theme-a-neutral.css`/`theme-b-warm.css`/`theme-c-cool.css` exist today with only 3 of 4 tokens (confirmed: none defines `--rule`), no specimens/favicon/rationale — leftovers from an earlier incomplete attempt at this same run, redone in place under this increment, not extended. Check: R-OG-34.4 — picker option count unchanged at eleven despite the files existing; each candidate parses with all four tokens. Test: `python -m pytest tests/test_web_themes.py -k picker_options -v`. Recorded as open in RS-2 (no candidate adopted yet).

**I6 — R-OG-34.7 plants (2 of 6): contrast + missing token.** Owner: tester. Dependencies: I1, I3. Reuses I1's existing contrast plants (re-run against repaired CSS) + I3's new test. Test: `python -m pytest tests/test_web_themes.py -v`.

### Ollama-card track

**I7 — Live probe of `127.0.0.1:11434` (`/api/version`, `/api/tags`).** Outcome: on each `/ollama` load, enabled/version/model-list come from a live bounded-timeout probe, not seeded `host_state.json`; closed port ⇒ `Disabled`+reason; nothing sent off-loopback. Owner: developer. Dependencies: none. Files: new `bridge.ollama_probe(host=OLLAMA_HOST, port=OLLAMA_PORT, timeout=...)` built on existing `bridge.loopback_json`/`loopback_refusal`/`LOOPBACK_NAMES` (`orchestration/bridge.py:346-354,1119-1157`); wired into `views_json.ollama(snapshot, measured=None)` (`:1153`) as the live `snapshot["ollama"]` at request time (keeping `ollama()` pure); probe runs server-side inside the existing `GET /api/ollama` route (no new route beyond I4); extend the stub HTTP server (`LoopbackOllama`, currently `tests/test_web_usage.py:376-424`) to also answer `/api/version`/`/api/tags`. Check: R-OG-35.1 — enabled case, closed-port case, and an egress test (pattern: `EgressTests::test_a_non_loopback_target_is_refused_without_connecting`) proving nothing leaves loopback. Test: `python -m pytest tests/test_web_usage.py -k ollama -v`.

**I8 — Live model list + measured-verdict display.** Outcome: model table is exactly Ollama's own `/api/tags` reply; literal `not measured` before a Measure, real verdict after, on that row only. Owner: developer. Dependencies: I7. Files: `views_json.ollama()`'s merge logic (`:1191-1205`) is structurally correct but defaults the verdict field to an empty string, not the literal `not measured` — fix the default; ensure `render_ollama_page()`'s row template renders it. Check: R-OG-35.2 — two-model stub renders two `not measured` rows; `bridge.model_action(root, {"model": ..., "verb": "measure"}, ...)` (verb is a dict key, not a kwarg — confirmed at `orchestration/bridge.py:1920-1934`) then re-render shows the verdict on that row only. Test: `python -m pytest tests/test_web_usage.py -k "ollama and model" -v`.

**I9 — Action gating by live reachability, not write-service liveness.** Outcome: Measure/Download/Uninstall enabled iff Ollama answers, independent of write-service state; `Stop` stays disabled regardless. Owner: developer. Dependencies: I7, I8. Files: `render_ollama_page()` currently gates the three buttons only on `service` — add an independent gate keyed to I7's reachability, rendering `bridge.REFUSAL_NO_OLLAMA` when unreachable even if `service` is up. Check: R-OG-35.3 — extend `DisabledControlTests::test_the_model_controls_are_disabled_with_the_reason_too` with the service-up/Ollama-down case and its paired enabled case. Test: `python -m pytest tests/test_web_usage.py -k "model_action or DisabledControl" -v`.

**I10 — `not reported` for image/GPU instead of a hardcoded literal.** Outcome: `OLLAMA_IMAGE = "ollama/ollama:0.40.21"` (`orchestration/web/views_json.py:158`) no longer appears for a native Ollama; image/GPU show measured value or literal `not reported`, never a dash. Owner: developer. Dependencies: I7. Check: R-OG-35.4 — native stub with no image/GPU info renders `not reported` on both; the hardcoded string appears nowhere in the page. Test: `python -m pytest tests/test_web_usage.py -k "image or gpu" -v`.

**I11 — R-OG-35.5 plants (2 of 6): ignored model list + wrongly-enabled action.** Owner: tester. Dependencies: I7, I8, I9. Plant A: substitute a model name/size different from the stub's real reply — baseline green, substitution reddens. Plant B: force the I9 reachability flag `True` while the stub is closed — baseline green, forced flag reddens. Test: `python -m pytest tests/test_web_usage.py -k planted -v`.

### Usage-gauge track

**I12 — Parser: the real CLI wording (R-OG-36.1).** Outcome: `bridge.parse_status()` (`:1030`) understands `<label>: <N>% used` + (`·`|`;`) + `resets <date/time> (<zone name>)`, open-ended label, reset placed by its named IANA zone (stdlib `zoneinfo`) and shown in viewer's system tz (R-OG-27); unplaceable zone shown as-written. Owner: developer. Dependencies: none. Files: new parse branch alongside existing `STATUS_PERCENT`/`STATUS_EXHAUSTED` (`:331-338`), not a deletion; rewrite `tests/test_web_usage.py`'s `STATUS_REPORT` fixture (`:62-68`) to the literal spec wording. Check: R-OG-36.1 — the spec's three-line synthetic report renders three gauges correctly; a fourth unparseable line is captured as text, never dropped (feeds I14). Test: `python -m pytest tests/test_web_usage.py -k parse_status -v`. Decisions D-2 (reset-year assumption) and D-3 (scope of `USAGE_WINDOWS`'s closed set) recorded below, non-blocking.

**I13 — Gauge rendering: meter/value/label, out-of-range as text, 320px fit (R-OG-36.2).** Owner: developer + ui_designer. Dependencies: I12, I1. Adds render-layer refusal (no `<meter>` for >100/<0) alongside the existing parse-layer drop. Test: `python -m pytest tests/test_web_usage.py -k gauge -v`.

**I14 — Sign-in warning / non-window notice (R-OG-36.3).** Owner: developer. Dependencies: I12. `parse_status()` surfaces unmatched lines (new `notices` field) instead of discarding them, rendered as text with no gauge. Test: `python -m pytest tests/test_web_usage.py -k notice -v`.

**I15 — CLI `--version` read (R-OG-36.4).** Owner: developer. Dependencies: none. New `bridge.cli_version(slug, ...)` mirroring `cli_reading()` (`:1170`), new `PROVIDER_VERSION_COMMANDS` table alongside `PROVIDER_STATUS_COMMANDS`/`PROVIDER_MODEL_COMMANDS` (`:211-218,237-238`). Check: stub `2.1.341` renders it; silent stub renders literal `not reported`. Test: `python -m pytest tests/test_web_usage.py -k version -v`.

**I16 — Regression: no-usage-command provider keeps its sentence (R-OG-36.5).** Owner: tester. Dependencies: I12. No production change expected — re-run `test_no_source_states_the_reason_and_no_window` and `ServedUsageTests::test_no_reading_states_its_reason_and_draws_no_gauge` against the post-I12 parser.

**I17 — Launch-window usage line per agent (R-OG-36.6).** Owner: developer. Dependencies: I12, I15. New `AGENT_KIND_TO_PROVIDER` mapping from `views_json.PROVIDER_EXECUTABLES` (`:206-214`) and `backends.AGENT_KINDS = ("vibe","codex","claude")` (`orchestration/backends.py:20`) — `{"vibe":"mistral","codex":"openai","claude":"anthropic"}`, cross-checked independently in `tests/support/contracts.py`. `render_launch_page()` (`:803`) reads only the already-persisted reading via `views_json.usage_readings(root)` (`:941`) — never spawns a child. Check: R-OG-36.6 — seeded 7/27% shows 27; seeded 85% shows warning with Launch still enabled; no sidecar shows `usage not reported`; no-spawn assertion (pattern: `PageLoadTests::test_rendering_both_pages_spawns_nothing_and_connects_nowhere`) passes. Test: `python -m pytest tests/test_web_launch.py -v`.

**I18 — R-OG-36.7 plants (2 of 6): dropped window + invented gauge.** Owner: tester. Dependencies: I12, I13. Plant A: mutate the parser's label match to miss a window — baseline 3→3 green, mutation 3→2 reddens. Plant B: inject an extra window dict with no report line into the renderer's input — baseline meter-count==window-count green, extra meter reddens. Test: `python -m pytest tests/test_web_usage.py -k planted -v`.

## Decisions (for `docs/tasks/run-2cbd34e6ebc3-decisions.md` at implement time; nothing blocks in dev)

- **D-1 — Version bump/re-pin already satisfied; no new S1 item.** Choice: treat the already-landed v2.7.1 row (citing no S1 item) and the already-matching pin as satisfying the request. Reason: `old_spec/acpgen_and_monitor.spec` states S1 numbering stops at 58 since authority moved to `spec/orchestrator_gui.md` (R-OG-25); minting S1-59 would contradict that text. No operator question — informational.
- **D-2 — Year assumed for a reset date with no year.** Choice: current UTC year, no rollover heuristic absent a concrete failing case. Reason: spec is silent.
- **D-3 — `USAGE_WINDOWS`'s closed set unchanged for disk/interface sources.** Choice: I12's open-label parsing applies only to the CLI-wording path. Reason: R-OG-36.1 names "the wording its own CLI prints" specifically.

## Reservations

- **RS-1 — Stale intro-blockquote version mentions** in `spec/orchestrator_gui.md`/`.fr.md` (not the version table). Owner: documentalist, future pass. Reopen: a future edit to those sections, or an explicit operator request. Left alone — outside R-OG-34.1's scope.
- **RS-2 — Candidate themes offered, none adopted.** Owner: operator. Reopen: operator names a candidate in the decisions file, becoming the picker's eleventh option.

## Verification plan (final gate)

```
python -m pytest tests/test_web_themes.py tests/test_web_usage.py \
  tests/test_web_launch.py tests/test_web_controls.py \
  tests/test_web_providers.py tests/test_web_pages.py \
  tests/test_web_routes.py tests/test_web_static_scans.py -v
python -m pytest -q
```
Compare the full-suite count against `tests/support/contracts.py::SUITE_FLOOR` (currently `1959`); update `SUITE_FLOOR`/`SUITE_HISTORY` only once, at the final landing commit, from the actual command output — never from memory. Regenerate `docs/tasks/<id>.md` and `docs/releases/v2.7.1.md` following `docs/tasks/orchestrator-gui-v2.7.0.md`'s conventions; the "Pin of the release pair" table is expected to show no change since the pin already matches HEAD.

## Critical files (verified present in the current tree)

- `orchestration/bridge.py` — `loopback_json`, `loopback_refusal`, `LOOPBACK_NAMES`, `OLLAMA_HOST`/`OLLAMA_PORT`, `REFUSAL_NO_OLLAMA`, `PROVIDER_STATUS_COMMANDS`, `PROVIDER_MODEL_COMMANDS`, `cli_reading`, `parse_status`, `usage_reading`, `model_action`.
- `orchestration/web/views_json.py` — `PROVIDER_EXECUTABLES`, `OLLAMA_IMAGE`, `ollama()`, `usage_readings()`.
- `orchestration/web/server.py` — `ROUTE_TABLE`, `CSP_LITERAL`, `render_launch_page`, `render_providers_page`, `render_ollama_page`.
- `orchestration/backends.py` — `AGENT_KINDS`.
- `orchestration/web/assets/app.css`, `app.js`.
- `tests/test_web_themes.py`, `tests/test_web_usage.py`, `tests/test_web_launch.py`.
- `tests/support/contracts.py` — `USAGE_WINDOWS`, `THEME_OPTIONS`, `THEME_TOKENS`, `SUITE_FLOOR`.
- `tests/support/web_fixtures.py` — stub infra to extend (`LoopbackOllama` currently in `tests/test_web_usage.py:376-424`).
- `build/previews/themes/theme-a-neutral.css`, `theme-b-warm.css`, `theme-c-cool.css` — existing incomplete stubs, redone under I5.

## How to try it (once implemented)

1. `python -m orchestration`.
2. Theme picker: cycle all eleven options; confirm contrast and favicon.
3. Ollama card: no local Ollama ⇒ `Disabled`+reason; a real/stub Ollama on `127.0.0.1:11434` ⇒ `Enabled`+version+models, with Measure/Download/Uninstall enabled.
4. Providers page: with Claude Code CLI installed and signed in, `/usage` parses into gauges matching `claude -p "/usage"` run directly in a terminal.
5. Launch window: each agent shows its stored usage percentage beside its name; no new process spawned on load (observable via a process monitor).
