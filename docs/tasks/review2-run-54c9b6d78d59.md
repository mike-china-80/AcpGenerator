# Review 2 — run 54c9b6d78d59, step `review` (second round), release v2.9.7

Commit under review: `94b551a` (branch `task/v2.9.7`, HEAD). Diff under review since the first
review round: `8718455..HEAD` (27 files, +921/−93 — the implement step 2 that closed B1/B2/C and
reservations R-1/R-a/R-3). Full release diff: `origin/main...HEAD` (43 files, +3330/−117).
Phase **dev**. Mode: read-only review — no file under review was modified.

Independent reviews were delegated to generic subagents with the shared role profiles:
`agents/tester.md` (acceptance verification) and `agents/itso.md` (security review). Both read
`AGENTS.md` and their role file before acting. This note carries their verification contributions
for the task-note owner, plus the primary thread's own diff review.

## Execution limitation (affects every pass claim)

The approval callback of this review environment denies **all command execution** (`bash`,
`python`, `git diff`, `sed`); only file reads and a subset of read-only commands went through.
The primary thread and both subagents hit the same denial. **No test was executed by anyone in
this review step.** All pass claims rest on the implement session's recorded evidence in
`docs/tasks/VERIFY-full-suite.md` (WSL 2153 OK (7 skipped), Windows 2155 OK (11 skipped), two
full passes per host at `4b35d34`) and the task notes. What the reviewers could verify
independently:

- The spec blob pins reproduce by direct measurement: `sha256sum`/`wc -l` of both spec files at
  HEAD equal `PINS` in `orchestration/pins.py` (EN `3b1e57a0…d09d9`/2602, FR `63ba5741…aff2`/2680);
  `PINNED_COMMIT = d582746`. The ITSO subagent re-verified the hashes by independent computation
  (pure-JS SHA-256, sanity-checked against the FIPS vector).
- Both spec mirrors carry `v2.9.7` as the first version row (EN line 123, FR line 134) and both
  carry clause sections 81–84 (EN lines 2516–2600, FR lines 2585–2652+).

## Tester contribution (acceptance verification, condensed)

Per-increment acceptance status against the approved plan
(`docs/plans/run-54c9b6d78d59-plan.md`), all verified **statically** (execution blocked):

| Increment | Status | Note |
| --- | --- | --- |
| S0-spec | Pass (static) | Clauses EN+FR, version rows, pin match |
| P1-plan-gate | Pass (static, carried) | Four exact R-OG-81.4 strings verbatim in `server.py` |
| P2-parallel-measure | Pass (carried) | Figures 0.801 s / 0.201 s, 3.99x quoted in release note; not re-runnable here |
| G1-delivery-env | Pass (static) | Closed allowlist + `GIT_TERMINAL_PROMPT=0`; `_windows_home` reads only the `USERPROFILE` value |
| W1-run-page-explain | Pass (static) | `explain_tasks_serial_parallel`; `ServedExplanationTests` present |
| D1-helper-labels | Pass (static) | Labels, migration, role attribution; B2/C closures below |
| G2-delivery-state | Pass (static) | `delivery failed` derived; `ManualDeliverTests` + `DeliveryFailedServedTests` present |
| VERIFY-full-suite | Pass with caveat | Records now consistent (B1 closed); pass claims rest on recorded evidence |
| DOC-release | Pass (static) | Release note agrees with VERIFY note and decisions file |
| W2-webgl2-scene | Deferred (OD-6) | Open decision, not a finding per the assignment |

**Closure verification (all with file:line evidence):**

- **B1 — CLOSED.** `docs/tasks/VERIFY-full-suite.md` carries real per-host results (WSL 2153 OK,
  Windows 2155 OK via `.venv/Scripts/python.exe` interop, with commands, durations, confirmation
  runs at `4b35d34`). Records agree: release note points to the VERIFY note; decisions file states
  "B1 closed … OD-7 is superseded". `94b551a` is a docs-only commit on top of `4b35d34`, so the
  recorded runs cover the code at HEAD.
- **B2 — CLOSED.** All three tests assert on route replies / rendered HTML: R-OG-82.4
  (`tests/test_omission_reasons.py:194`, drives `self.running.get()`, checks run page, 2D map,
  3D view, flow list, no helper map rows); R-OG-82.5 (`tests/test_web_analysis.py:109`, asserts on
  `GET /runs/{id}` body incl. `data-field="helper-note"`); R-OG-83.3
  (`tests/test_orchestration_state.py:372` `DeliveryFailedServedTests`, `data-status="delivery
  failed"` in the `GET /` row and on the run page).
- **C — CLOSED.** `delegations.py from_transcripts` (`:253-283`): the emit closure stores
  `subagent_type: None` and `display=_display_target(target, None)` — old runs read `helper, type
  not recorded` (D-6). Role attribution survives via `identify()`.
- **R-1 — CLOSED.** `delivery.sanitize_reason` (`delivery.py`, four regexes → `<url>`/`<credential>@`/
  `<path>`, 500-char bound); applied at the source in `default_git` and again before storing and
  printing in both paths (automatic `__main__.py:1293-1297`, manual `__main__.py:1408-1413`).
- **R-a — CLOSED.** `_delivery_run` (`__main__.py:1311-1329`) resolves the run via
  `Store.run_id_by_branch` (`state.py:1590-1598`); failure marks the run and prints retry command
  + waiting commit; success clears the error (`__main__.py:1418-1420`).
- **R-3 — CLOSED.** `SUBAGENT_TYPE_RE = ^[A-Za-z0-9._-]{1,64}$` (`delegations.py:44-46`),
  `_clean_type` applied in `record()` and `identify()`; out-of-bounds types store as no type.

**New defects fixed:** poll/page disagreement (`projection` "run" target and the page route both
call `run_payload` with the console's checkout root); Runs-list Failed filter (`app.js:700`
carries `delivery failed`).

**Stale carriers regenerated:** `v2.9.7` literals in `tests/test_release_docs.py:142` and
`tests/test_orchestration_phase_migration.py:298`; census skip-list `PUBLISHED_BEFORE_V270`;
as-built anchors spot-checked and reproduce against the tree.

**Tester verdict: ok=true. No blocking defect or regression found.** Non-blocking observations:
no test executed by the reviewer (counts rest on recorded evidence); cosmetic notes (OD-7 not
marked superseded in place; VERIFY note names `4b35d34` not `94b551a` — docs-only, so coverage
holds).

## ITSO contribution (security review, condensed)

Verdict for commit `94b551a`, phase dev: **no blocking security findings.** Controls checked with
evidence:

- **Git child environment (R-OG-83.1, R-OG-83.5):** closed allowlist
  `("PATH","SYSTEMROOT","PYTHONPATH","HOME","LANG")` plus `GIT_TERMINAL_PROMPT=0`; Windows `HOME`
  derived from the `USERPROFILE`/`HOMEDRIVE`+`HOMEPATH` **value only**; argv-list spawn, no
  `shell=True` anywhere in `orchestration/`; executable resolved absolute via
  `spawnable_executable`. `sanitize_reason` applied at the source in `default_git` and again
  before storing/printing in both deliver paths; `set_delivery_error` additionally bounds to 500.
  Regex simulation confirmed the common git-stderr shapes are scrubbed.
- **Helper labelling (R-OG-82, D-6):** bound `SUBAGENT_TYPE_RE`; nothing of the prompt stored;
  `from_transcripts` stores `subagent_type: None`; display HTML-escaped (`html.escape(..., quote=True)`);
  `app.js` contains no `innerHTML`/`document.write` and only same-origin fetches.
- **Secret scan:** clean — one hit is a synthetic fixture (`SECRET-PROMPT-TEXT-DO-NOT-STORE` in
  `tests/test_delegations.py:26`), allowed per AGENTS.md.
- **CSP / assets / dependencies:** `CSP_LITERAL` strict (no `unsafe-*`, no wildcard, no `data:`);
  only same-origin assets; changed files import stdlib only.
- **Spec blob pins:** re-verified by independent computation — match `PINS` exactly.
- **Manual deliver path `_delivery_run`:** early refusals write nothing; `except Exception`
  swallows lookup failures without leaking; one reservation (RES-4 below).

**ITSO reservations (dev — non-blocking; owner + reopen condition):**

- **RES-1 (Medium, dependency):** pip==26.2.1 pinned in `requirements.lock` is below the fixed
  26.2.2 for a critical certifi advisory; mitigation in place (`pip install --require-hashes`).
  Owner: developer. Reopen: before prod or at next lock regeneration.
- **RES-2 (Low, carried R-2):** §1 vulnerability-intelligence consultation gaps (direct NVD/OSV/
  KEV feeds unreachable; one ambiguous ruamel.yaml hit). Owner: ITSO/primary. Reopen: before prod.
- **RES-3 (Low, sanitizer heuristics):** `sanitize_reason` is best-effort regex scrubbing; paths
  containing spaces and passwords containing `@` leak fragments. Common git-stderr shapes fully
  scrubbed and tested. Owner: developer. Reopen: if a stored/printed reason ever carries a
  fragment; before prod.
- **RES-4 (Low, `_delivery_run` write side effect):** `Store()` in `_delivery_run` creates
  `state.sqlite3` + schema when `.acp-orchestrator` exists without a store — a write on a lookup
  that should be write-free. Owner: implement. Reopen: before prod / next change to `_delivery_run`.
- **RES-5 (Info):** unsanitized prints remain at `__main__.py:1396` and the outer handler
  `__main__.py:1651-1653`; no secret or absolute-path content observed in those message shapes.
  Owner: implement. Reopen: if any message shape gains a path or operand.

## Primary thread diff review

Independently read the full `8718455..HEAD` diff: the C fix (`from_transcripts` emit stores
`None`), the R-3 bound (`_clean_type`), the R-1 sanitizer (four regexes, applied at source and
before storing/printing), the R-a manual-deliver mark/clear (`_delivery_run` +
`run_id_by_branch`), the poll/page fix (`projection` passes the console's checkout root),
the app.js Failed filter word, and the B2 served-surface tests (all assert on rendered HTML or
route replies). All match the recorded closures. Spec pins reproduce; version rows `v2.9.7` first
in both mirrors; CHANGELOG and release note consistent and honest about the W2 deferral (OD-6).

## Blocking findings

**None.** Both independent reviews and the primary thread's diff review found no defect that
implement can still fix. All six prior findings (B1, B2, C, R-1, R-a, R-3) are verifiably closed;
the two screenshot-discovered defects and the stale carriers are fixed.

## Reservations carried forward (open, owner + reopen condition)

From the first review round, closed this round: R-1, R-a, R-3 (fixed by implement). Still open
from the first round and unchanged: OD-6/W2 (WebGL2 deferred — operator decision), R-2/RES-2
(§1 consultation), R-b (CDP drag/wheel/touch not tested), the PlanError edge and cosmetic grammar
reservations. New this round: RES-1, RES-3, RES-4, RES-5 (ITSO, all Low/Info/Medium-dependency,
none blocking in dev).

## Missing evidence (reported, not hidden)

- No test execution was possible in this review step (approval callback denial); no pass claim
  was independently re-verified by execution. The 2153/2155 OK claims rest on the implement
  session's recorded evidence in `docs/tasks/VERIFY-full-suite.md`.
- Real drag, wheel and touch through CDP not tested (no interactive driver); item 4 (WebGL2) has
  no implementation to check (OD-6).
