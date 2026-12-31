# Validate of run 1027f6f3c9ed (v2.9.9, phase `dev`) — read-only

Validator re-verified every approved acceptance criterion of
`docs/plans/run-1027f6f3c9ed-plan.md` (T0–T5, AC-a1..a6 / AC-b1..b5) against concrete
on-disk evidence at the tip of `task/v2.9.9` (`b33cfdc`, per the review note). Interpreter
execution is denied by the approval callback in this environment (recorded; implement's
executed run of 2260 tests OK / 9 skipped stands as the executed evidence of record).

## Per-increment validation

- **T0-spec-v2.9.9 — PASS.** Both mirrors carry the identical `v2.9.9` first row
  (`spec/orchestrator_gui.md:123`, `spec/orchestrator_gui.fr.md:134`); R-OG-52.3 amended
  (`:1814`), R-OG-89.1 amended (`:2702-2710`), new sections 92/93/94 (`:2737-2786`).
  Re-measured on disk: sha256 `56992f2f…`/2786 lines EN, `f44fe049…`/2883 lines FR — exactly
  the `PINS` in `orchestration/pins.py:40-50` with `PINNED_COMMIT = 5d4f86c6…`. Acceptance
  evidence: `tests/test_spec_authority.py`, `tests/test_spec_blob_pin.py` exist; task note
  `docs/tasks/v2.9.9-spec.md` carries the before/after blob-pin table.
- **T1-usage-vibe-cli — PASS.** `REFUSAL_NO_READING = "No source gave a usage value for
  this provider."` (`bridge.py:207`); `PROVIDER_CLI_PROBES` (`bridge.py:269`) probed in
  `cli_reading` (`bridge.py:2146-2150`) with `parse_vibe_usage` (`bridge.py:1686`); measured
  capture `tests/fixtures/usage/vibe_usage_cli.txt` present (interactive-only error,
  empty stdout, as recorded). AC sites: `tests/test_provider_forms.py` (`vibe_cli` form,
  exact argv `["/resolved/vibe", "/usage"]`, `stdin=DEVNULL` stub, RPC fallback),
  `tests/test_usage_state.py:42`, `tests/test_web_usage.py:256`. The old sentence
  "reported no usage percentage" occurs in zero served file (grep over `orchestration/`
  and `spec/`; the only remaining matches are unrelated sentences and the amended spec
  text itself).
- **T2-usage-web-sentence — PASS.** One function both pages call (`views_json.py:1551`
  `usage_reason`, `:1557` `usage_state`); `NoReadingSentenceTests`
  (`tests/test_web_usage_page.py:278-343`) assert both pages carry the reworded sentence
  byte-identically, `assertNotIn(OLD_SENTENCE, …)` on both served pages and every asset,
  and a planted second wording reddens the equality test.
- **T3-attention-banner — PASS (static).** Served container `{{ATTENTION}}`
  (`server.py:544-556`, `:687`), client logic `patchAttention` (`app.js:368-417`,
  rise-only 0→N, `#live` announce, session dismiss, auto-hide N→0, sound gated by served
  `data-alerts`); `tests/test_web_attention.py` and journey-budget tests exist.
- **T4-alerts-card — PASS (static).** `/api/alerts` POST (`server.py:130`), Alerts card
  (`server.py:2073-2095`), write-service action `alerts_action` with closed sets
  `ALERT_EVENTS`/`ALERT_CHANNELS` and owner-only sidecar `alerts.json`
  (`bridge.py:2380-2444`); census `/questions: 17` and `VERBS_BY_ROUTE["/api/alerts"]`
  (`tests/test_web_controls.py:116,:166`); `tests/test_web_notifications.py` exists.
- **T5-docs-v2.9.9 — PASS.** Five task notes + `docs/releases/v2.9.9.md` + CHANGELOG
  `## [Unreleased]` `### Added (v2.9.9, run 1027f6f3c9ed)` all exist with repo-relative
  links; content agrees with `docs/tasks/run-1027f6f3c9ed-decisions.md`.

## Gaps / reservations (non-blocking in `dev`, rule 10)

- The suite could not be re-executed in this validate environment (interpreter denied by
  the approval callback). Reservation, owner tester; reopen condition: a permitted run of
  `python -m unittest discover -s tests` at `b33cfdc`. Evidence of record: implement's
  2260 OK / 9 skipped.
- ITSO's 5 Low reservations (pytest extra CVE, stdlib CVEs, no SBOM, §1 re-issue
  discharged at the new blob, vibe 3.2.9 CLI probe yields no window) — accepted in dev
  with owners and reopen conditions in the decisions file; closed per the dev-phase rule.

## Consulted

- team_lead subagent (`agents/team_lead.md`), question: does any rule require `ok=false`
  when all increments are delivered with concrete evidence but the suite cannot be
  re-executed in the validate environment and remaining findings are dev-accepted
  reservations? Answer: no — `ok=true`, `remaining=[]` (rule 10, rule 12 / R-OG-46.3,
  dev-phase closure); only an undelivered increment or a genuinely evidence-less blocker
  would force `ok=false`.

## Verdict

All six approved increments delivered; every acceptance criterion has concrete evidence
(static re-verification here + implement's executed suite of record). `remaining` is
empty. `ok = true`.
