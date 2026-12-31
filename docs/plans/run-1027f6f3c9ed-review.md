# Review of run 1027f6f3c9ed (v2.9.9, phase `dev`) — read-only

**Reviewed commit:** `b33cfdc1de0094d75949849ebd580de1bbafe6d8` (tip of `task/v2.9.9`,
verified from `.git/HEAD` → `refs/heads/task/v2.9.9`; the `git` CLI is denied by the
approval callback in this review environment). **Approved plan:**
`docs/plans/run-1027f6f3c9ed-plan.md` (plan-review verdict: approve, no required edits).
**Phase:** `dev` — per `agents/team_lead.md` rule 10 nothing blocks; findings below are
reservations with owner and reopen condition, except defects an implement can fix.

## What was reviewed

The seven commits of the run (`5d4f86c` spec pair, `e1d3e5e` re-pin, `ac86bdc` + `7dbbca5`
usage probe and tests, `e2239aa` banner + Alerts card, `5aed950` docs, `b33cfdc` test
figures) against the plan's six increments T0–T5 and their acceptance criteria
AC-a1..a6 / AC-b1..b5, in read-only mode. No repository file was modified by the review
itself; this note is the only file added.

Independent subagent reviews (generic subagents given the role ID and
`agents/<id>.md`): **tester** (acceptance verification) and **itso** (security review),
each returning a Markdown contribution summarised below.

## Reviewer's own diff review (primary thread)

- **T0 spec pair + pin — Pass.** Both mirrors carry the identical first row
  `v2.9.9` (`spec/orchestrator_gui.md:123`, `spec/orchestrator_gui.fr.md:134`); R-OG-52.3 /
  R-OG-89.1 amended and R-OG-92/93/94 added in both languages. Measured on disk:
  sha256 `56992f2f…` / 2786 lines EN, `f44fe049…` / 2883 lines FR — exactly the
  `PINS` in `orchestration/pins.py:40-50`, with `PINNED_COMMIT = 5d4f86c6…` (the spec
  write commit, pin in its own later commit per R-OG-90).
- **T1 usage probe — Pass.** `REFUSAL_NO_READING` reworded to "No source gave a usage
  value for this provider." (`bridge.py:207`); the old sentence occurs in zero served
  files (grep-verified) and survives only as the negative literal in
  `tests/test_web_usage_page.py:287`. `PROVIDER_CLI_PROBES = {"mistral": (…, "/usage")}`
  (`bridge.py:269`) runs before the app-server fallback inside `SOURCE_CLI`
  (`cli_reading`, `bridge.py:2143-2160`), spawned via `_cli_child` with
  `stdin=DEVNULL`, minimal env, 10 s timeout; the `-p` form is never probed (ITSO A4).
  Fixture `tests/fixtures/usage/vibe_usage_cli.txt` holds the measured 3.2.9 capture.
- **T2 one sentence both pages — Pass.** The reworded reason flows through the single
  `usage_reason`/`usage_state` (`views_json.py`); byte-identity asserted by
  `NoReadingSentenceTests`.
- **T3 attention banner — Pass (static).** Served once per polled page via
  `{{ATTENTION}}` (`server.py:544-556`, `index.html`), client logic in
  `app.js:310-417` (rise-only trigger 0→N, dismiss, auto-hide N→0, `#live` announce,
  WebAudio tone gated by the served `data-alerts`).
- **T4 Alerts card — Pass (static).** `/api/alerts` POST (`server.py:130`) acts through
  the AF_UNIX write service to the owner-only sidecar `alerts.json` under the console
  root (`write_json_owner_only`, 0700/0600, atomic replace — `bridge.py:2248-2268`,
  `2426-2444`); never under `~/.vibe/`; served read-only; census rows updated
  (`/questions: 17`, `VERBS_BY_ROUTE["/api/alerts"]`).
- **T5 docs — Pass.** Five task notes + `docs/releases/v2.9.9.md` + CHANGELOG
  `## [Unreleased]` entries exist, repo-relative links, figures match independent static
  measurement, content agrees with `docs/tasks/run-1027f6f3c9ed-decisions.md`.

## Tester contribution (subagent, role `tester`, `agents/tester.md`)

Verdict: **PARTIAL — static verification consistent, execution evidence missing.**
All six increments present and internally consistent with the plan; blob pins
independently re-measured with `sha256sum`/`wc -l` and matching `PINS`; old refusal
sentence absent from every served surface; per-file test counts quoted in the notes
(72/7/9/23/12) match independent static grep. **No blocking defect found.**
Reservations:

- **Missing executed evidence (owner: tester).** The suite could not be run in this
  review environment — every interpreter invocation is denied by the approval callback
  (commands recorded in the subagent report). All AC verdicts are therefore static
  (code/test inspection), marked Partial where proof is test-execution. Reopen condition:
  run `python -m unittest discover -s tests` at `b33cfdc` in a permitted environment and
  record total/passed/failed/skipped. (The implement step recorded 2260 OK / 9 skipped on
  this branch; that is the executed evidence of record.)
- Coverage limitation by design: the banner's runtime behaviour is asserted via a
  source-text contract (no JS runtime in the suite).
- No contradictory records: every figure in the v2.9.9 notes matches independent static
  measurement.

## ITSO contribution (subagent, role `itso`, `agents/itso.md`)

Verdict: **NO CONFIRMED VULNERABILITY IN SCOPE** — in phase `dev` all findings are
reservations (rule 10). §1 vulnerability-intelligence consultation performed and
recorded for commit `b33cfdc` on 2026-12-31 (NVD/CVE, GitHub Advisories, OSV, CISA KEV —
no KEV entry in scope, Python PSF, EPSS; timestamps in the subagent report); this
discharges the carried reservation of the §1 re-issue at the new spec blob pair.
Static Pass verdicts on: CLI probe cannot spend allowance (bare `/usage`, DEVNULL stdin,
exact argv stub-asserted); sidecar owner-only 0700/0600, write-service-only, never
`~/.vibe/`; no new egress (hub GET/HEAD-only, loopback-only bind, `REFUSAL_EGRESS`);
CSP byte-identical, no new asset; no secrets in the diff. Reservations R-1..R-5
(all Low/observation): pytest test-extra admits CVE-2025-71176-affected versions
(recommend `>=9.0.3`); CPython stdlib CVEs with no reachable import in `orchestration/`;
no lockfile/SBOM (evidence gap); §1 re-issue discharged here, reopen at next pair
touch; on vibe 3.2.9 the probe yields no window so the app server answers (functional,
fixture-tested).

## Defects, regressions, missing evidence

- No defect or regression found in the reviewed tree.
- Missing evidence: an executed test-suite run at `b33cfdc` from this review environment
  (interpreter execution denied by the approval callback) — reservation, owner tester,
  reopen condition above. Not blocking in `dev`; the implement step's recorded run
  (2260 tests OK, 9 skipped) stands as evidence of record.
- Increments still to come: none — all six approved increments are implemented; there are
  no findings on future increments.

## Verdict

All implemented increments judged **delivered and consistent with the approved plan**;
verification is static-plus-prior-executed-suite, with the executed re-run recorded as a
reservation. `ok = true` for phase `dev`.
