# Review 3 — run 54c9b6d78d59, step `review` (third round), release v2.9.7

Commit under review: `fe2c87f` (branch `task/v2.9.7`, HEAD). Delta since review round 2
(`94b551a`): 12 files, +1744/−32 — the W2-webgl2-scene delivery plus docs and the two OD-8
carrier files. Full release diff: `origin/main...HEAD` (49 files, +5060/−135). Phase **dev**.
Mode: read-only review — no file under review was modified by the reviewers.

Independent reviews were delegated to generic subagents with the shared role profiles
(`agents/tester.md` for acceptance verification, `agents/itso.md` for security review); both
read `AGENTS.md` and their role file before acting. This note carries their verification
contributions (condensed) for the task-note owner, plus the primary thread's own diff review.

## Execution limitation (affects every pass claim)

The approval callback of this review environment denies interpreter execution (`python`,
`python.exe`) and background process start; the primary thread and both subagents hit the same
denial. **No test was executed by anyone in this review step.** All pass claims rest on the
implement session's recorded evidence (`docs/tasks/VERIFY-full-suite.md`,
`docs/tasks/W2-webgl2-scene.md`, logs `build/final_suite_wsl.txt` and
`build/final_suite_windows.txt`). What the reviewers verified independently by reading:

- The spec blob pins reproduce by direct measurement: `sha256sum`/`wc -l` of both spec files at
  HEAD equal `PINS` in `orchestration/pins.py` (EN `3b1e57a0…d09d9`/2602, FR `63ba5741…aff2`/2680);
  `PINNED_COMMIT = d582746` (the spec write), pin in its own commit `2ff47d1`.
- Both spec mirrors carry `v2.9.7` as the first version row (EN line 123, FR line 134) and carry
  clauses R-OG-81 to R-OG-84 (EN lines 2518–2602, FR lines 2587–2680+).
- The final-suite logs end `Ran 2161 tests in 431.265s — OK (skipped=7) — WSL_EXIT=0` and
  `Ran 2163 tests in 391.558s — OK (skipped=11) — WIN_EXIT=0`, matching the decisions file's
  confirmation-run claims. **Neither log carries a command or commit header**, so the logs alone
  do not anchor the runs to `fe2c87f` (reservation, below).

## Tester contribution (acceptance verification, condensed)

Subagent `tester-review3`, verdict **ok=true, no blocking findings**. Per-increment status
against the approved plan (`docs/plans/run-54c9b6d78d59-plan.md`):

| Increment | Status | Note |
| --- | --- | --- |
| S0-spec | carried | Clauses R-OG-84.1..84.6 present; `v2.9.7` first row read at EN:123 |
| P1-plan-gate, P2-parallel-measure, G1-delivery-env, W1-run-page-explain | carried (accepted in dev with reservations) | Spot-checked; no new defect |
| D1-helper-labels | carried (round 2; B2/C closed) | Served-surface tests re-verified |
| **W2-webgl2-scene** | **Pass** | Detail below |
| G2-delivery-state | carried (round 2; R-a closed) | `DeliveryFailedServedTests` re-verified |
| VERIFY-full-suite | carried | Final logs end OK (2161/2163); no command/commit header |
| DOC-release | carried | `docs/tasks/DOC-release.md` exists; release note §4 marks R-OG-84 delivered |

**W2 detail (R-OG-84.1..84.6), all verified in code and by reading the artifacts:** the WebGL2
closure in `app.js` (`ensureGL` at `:3697-3733`: canvas `aria-hidden`, `getContext("webgl2")`
null-checked, `gl-live` added only inside the guard, `webglcontextlost` hands the stage back to
the SVG painter); suppression is `opacity`, never `display:none` (`app.css`), so the SVG keeps
labels, hit areas and focus; `grep` finds zero `http` in `app.js` (namespace inherited via
`parent.namespaceURI`); shaders carry diffuse + Blinn-Phong specular from one world-fixed light,
soft floor shadows, tube arcs with caps/arrowheads, depth fog to the paper colour, per-phase
tint, gizmo labelled `phase`/`role`/`model`, inertia (×0.94, disabled under reduced motion),
dblclick focus+fly, presets served (`server.py:3599-3603`) and wired, collision-checked label
layout with leader lines, hover/focus highlight, and ring/faded/square/red-cross used-omitted-
failed marking via `data-failed` (escaped, `server.py:3574`); pointer events give one-finger turn
and two-finger pinch, wheel zoom when focused/Ctrl, keyboard on the focusable scene. The tester
**read all six required screenshots** (`build/shots/w2/map-run-{system,dark}-{390,1024,1440}.png`)
and the CDP input report (`report.json`: drag, wheel, one- and two-finger touch, keyboard,
dblclick, preset all `true`, `scrollW == innerW` at every width). The 8 `WebGL2SceneTests` are
honestly doc-stringed as static/structural. **Not run (execution denied)** — no test was executed
by the tester and none is claimed.

**OD-8 carrier fixes verified:** `tests/test_web_controls.py` `EXPECTED["/map"]` 14 → 17 with
`SCRIPT_TOGGLES` extended by `view-front`/`view-top`/`view-side`; `launch-surface.md` cites
`server.py:4465` and `:3951`, both verified verbatim against the tree.

**Closure spot-check:** B1/B2/C and R-1/R-a/R-3 verifiably stay closed (served-surface tests on
route replies/rendered HTML; `from_transcripts` stores `subagent_type: None`;
`sanitize_reason` applied at source and before store/print; manual deliver marks on failure and
clears on success; `SUBAGENT_TYPE_RE` bound).

Tester reservations (all non-blocking, owner + reopen condition in the decisions file): the
W2-carried ones (SwiftShader-only browser evidence; per-frame inertia; undeclared-failed-link
marking; `shoot.py` default flags show the SVG fallback) plus the carried items from earlier
rounds (R-2/RES-2, RES-1/RES-3/RES-4/RES-5, PlanError edge, cosmetic grammar, OD-1/OD-2, R-g).

## ITSO contribution (security review, condensed)

Subagent `itso-review3`, verdict for `fe2c87f`: **no blocking security findings.** Controls
checked with evidence:

- **WebGL2 renderer:** `CSP_LITERAL` (`server.py:52-55`) strict and untouched by the diff (zero
  `CSP_LITERAL` lines in the `server.py` diff); no remote asset, no external address, no library,
  offline; zero `innerHTML`/`document.write`/`eval`/`new Function` in the `app.js` diff, all DOM
  text via `textContent`; same-origin relative fetches only; `localStorage` holds only the theme
  preference; canvas `aria-hidden` + `hidden` until a context exists; `data-failed` escaped with
  `html.escape(quote=True)`.
- **Git child environment (R-OG-83.1/R-OG-83.5):** closed allowlist
  `("PATH","SYSTEMROOT","PYTHONPATH","HOME","LANG")` plus `GIT_TERMINAL_PROMPT=0`; Windows `HOME`
  derived from the `USERPROFILE` value only; argv-list spawn, no `shell=True`; planted-credential
  and stub-refusal tests present; `sanitize_reason` at the source and before storing/printing in
  both deliver paths. **The R-OG-83.5 ITSO verdict on the git child environment is issued by this
  review: the control conforms.**
- **Helper labelling:** `SUBAGENT_TYPE_RE` bound; nothing of the prompt stored; display escaped.
- **Secret scan** of the full 49-file diff: clean (synthetic fixtures only).
- **Vulnerability-intelligence consultation** performed 2026-12-27 via web search of NVD, GitHub
  Advisories, OSV, CISA KEV, EPSS and PSF (recorded in the subagent report; direct raw feeds
  unreachable — RES-2 gap class). One confirmed in-scope advisory: pinned `pip==26.2.1` < 26.2.2
  (CVE-2026-133949, Critical, not in KEV, low EPSS) — `requirements.lock` is **not changed** in
  this diff, hash-pinning mitigation in place; carried as RES-1, blocks in prod.

ITSO reservations carried, unchanged: RES-1 (pip advisory), RES-2 (§1 direct-feed gap), RES-3
(sanitizer heuristics), RES-4 (`_delivery_run` write side effect), RES-5 (unsanitized prints).
No new reservation this round.

## Primary thread diff review

Independently read the `94b551a..HEAD` diff: `server.py` (`map_3d` optional `omissions` with
escaped `data-failed`, the three preset buttons, `MAP3D_NOTE`, `render_map_page` passing the
overlay's omissions), `app.css` (canvas layer, `gl-live` opacity suppression, `leader3`/`gizmo3`,
narrow-layout canvas height), `app.js` (WebGL2 closure: palette from theme tokens, shaders,
geometry, tubes, gizmo, camera, inertia, label layout, input handlers, context-loss fallback —
activation only behind a null-checked context), the 8 new `WebGL2SceneTests`, the OD-8 carrier
files (`tests/test_web_controls.py` census 14 → 17 + `SCRIPT_TOGGLES`; `launch-surface.md`
citations 4455 → 4465 and 3941 → 3951, **both reproduced** by `grep` against the tree), and the
docs (`CHANGELOG.md`, `docs/releases/v2.9.7.md` §4 and Limitations, `docs/tasks/DOC-release.md`,
decisions file): the OD-6 deferral wording is superseded consistently, limits are stated
honestly. Spec pins and version rows reproduce (above). No defect, regression or undocumented
change found in the increment.

## Blocking findings

**None.** Both independent reviews and the primary thread's diff review found no defect that
implement can still fix in the delivered increments. All increments of the approved plan are
delivered (S0, P1, P2, G1, W1, D1, W2, G2, VERIFY-full-suite, DOC-release); the six findings of
round 1 (B1, B2, C, R-1, R-a, R-3) are verifiably closed and stay closed.

## Reservations (open, non-blocking — owner + reopen condition)

Carried, unchanged: OD-1/OD-2 (G1), OD-4 (plan-gate marker), OD-8 operator question (plan
template carrier ownership), the PlanError edge and pinned cosmetic-grammar items, the 390 px
nav clipping, R-2/RES-2, RES-1, RES-3, RES-4, RES-5, R-g, and the W2-carried reservations
(SwiftShader-only browser evidence; per-frame inertia; undeclared-failed-link marking;
`shoot.py` default flags show the SVG fallback).

**New this round (minor, not blocking):**

- **N-1 (documentation drift, pre-existing):** `docs/design/as-built/launch-surface.md` cites
  `def new_run_link():` "at line 1619" in prose; the function is at line 1766 at `fe2c87f` (and
  was already at 1766 at `94b551a` — the W2 diff touches no server.py line before 3497, so the
  drift pre-dates this increment). The as-built anchor test
  (`test_design_asbuilt.FigureClaimTests`) only re-derives anchors of the `` `NNN:literal` ``
  format, so prose citations are not covered by any test. Owner: documentalist. Reopen: at
  integration review (update the citation to 1766 or convert it to the checked anchor format).
- **N-2 (evidence anchoring):** the final-suite logs `build/final_suite_wsl.txt` /
  `build/final_suite_windows.txt` carry no command or commit header; the green runs cannot be
  anchored to `fe2c87f` from the logs alone (the decisions file states they ran at the final
  tree). Owner: VERIFY-full-suite. Reopen: at integration review (re-run the suite at the
  integration commit with the command and SHA recorded in the log header).

## Missing evidence (reported, not hidden)

- No test execution was possible in this review step (approval callback denial of interpreter
  execution and process start); no pass claim was independently re-verified by execution. The
  2161/2163 OK claims rest on the implement session's recorded evidence and logs.
- The browser/CDP evidence (screenshots, `report.json`) was produced by the implementer's scripts
  under `build/`; the tester read the artifacts but could not re-run the browser.
- "CSP unchanged" was verified as "the literal is untouched by the diff and admits nothing
  external", not by re-deriving the header at runtime.
