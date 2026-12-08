# Plan of run b4123a8825d5

Written by the orchestration console from the `plan` step (passed), phase dev.

## Request

release v2.4.0
Implement spec/orchestrator_gui.md. That file is the request and defines the scope.
Do not edit old_spec/.
Start from a new plan: do not follow the older plans under docs/plans/.
The existing code in orchestration/web/ may be rewritten.
Split into increments if useful; this run delivers every one of them.
Work on branch task/orchestrator-gui-v2.4.0 and leave the worktree committed.

## Plan

I'll start by reading the project instructions and the spec that defines the scope.

The Project Lead could not spawn nested children in this session, so I dispatch its assignments from the primary thread. Wave 1: spec framing, requirements, architecture, design.

Wave 1 complete: requirements, architecture, design and the spec gate have delivered. Dispatching wave 2, focused by those findings.

Baseline confirmed on the project driver: `Ran 1660 tests … OK (skipped=11)`. Waiting on the last wave.

All eight consultations are in. Reconciling and writing the run's plan and decisions register.

Committed as `7f12547`; worktree clean. The plan below is the run's plan file (`docs/plans/run-b4123a8825d5-plan.md`), with the decisions register beside it in `docs/tasks/run-b4123a8825d5-decisions.md`.

---

# Run `b4123a8825d5` — plan (phase `dev`, step `plan`)

**Request:** implement `spec/orchestrator_gui.md` and release `v2.4.0`. The specification file is the request and defines the scope.

**Worktree:** `/mnt/c/DEV/AcpGenerator`, branch `task/orchestrator-gui-v2.4.0`, from `98cee4a`.
**Plan of record:** this file. Older plans under `docs/plans/` are not followed (operator instruction); this plan starts from the specification, the code on the branch, and eight read-only consultations.
**Decisions and reservations:** `docs/tasks/run-b4123a8825d5-decisions.md`.

## 1. What this run delivers

| # | Increment | User outcome | Owner |
| --- | --- | --- | --- |
| `W0` | Refactor and route seam | the console behaves exactly as today, on a pattern route table and with a sanitised access line | developer |
| `W1` | JSON read API | a machine, or the page's own JavaScript, reads runs, status, attempts, transcripts, questions, profiles and the hub views | developer |
| `W2` | Console pages and `app.js` | runs with per-step status refreshed every second, step history, the redacted transcript, open questions with the recommended option marked | developer, reviewed by `product_designer` |
| `W3` | Profiles and the pin banner | the eleven role profiles are browsable read-only; `pin: moved (re-pin required)` only when the authority moved | developer |
| `W4` | Providers and Ollama | seven provider cards without one key character, the Ollama card, one honest `not in this build` row per refused control | developer, reviewed by `product_designer` and `itso` |
| `W5` | Host-side write service | run control, rotation and launch behind one service that owns the write and the token; no page opens anything for writing | developer, reviewed by `itso` and `dba_dwh_specialist` |
| `W6` | Connector and the three mutating rows | the three executable actions reachable from the served surface, `503` when the service is absent, wrong origin refused | developer |
| `W7` | Carriers and closure | note, register, release document, changelog, design record | documentalist |

Every increment lands in this run (`R-A-55`; operator: "this run delivers every one of them"). Each is one commit that leaves the suite green and is demonstrable from a terminal. Scope boundary: nothing under `old_spec/`, no write under `spec/` (`RD-63`), no merge, push, tag or version branch (`RD-77`).

## 2. Framing and the specification gate

### 2.1 Measured baseline (project driver, at `98cee4a`, clean tree)

| Fact | Value |
| --- | --- |
| HEAD | `98cee4ae829a5ecea4250da556ffa45dfd2c5e85`; `spec/` last written at `d03f26a` (`HEAD~2`) |
| Working spec | `spec/orchestrator_gui.md`, sha256 `efceb487…c49ea`, 626 lines, 67 `R-OG-*` ids (63 live, 4 withdrawn), 63 `*Check:*` limbs |
| French mirror | `spec/orchestrator_gui.fr.md`, 525 lines, in step at `d03f26a` |
| Authority | `old_spec/acpgen_and_monitor.spec`, sha256 `1f72127240b1c2b6e16748ba5d87c04d43616049d9447b7687a7d8d0f94c5420`, 4572 lines, matches `orchestration/pins.py`; verdict `pinned` |
| Suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'` → `Ran 1660 tests`, `OK (skipped=11)`, 89.8 s; the 11 skips are host facts in `test_achat_*` (6 pty, 5 Windows-interpreter) |
| Interpreter | CPython 3.14.10, `sqlite3` 3.50.4, `os.name == "nt"`; WSL `python3` 3.11.16 imports 38 of 65 modules and is **not** the driver |
| Landed tier | `orchestration/web/{__init__ 9, gate 256, reader 267, server 319}.py`, `index.html` 30 lines, `app.css` 80 lines; `ROUTE_TABLE` has **2** rows |
| Declared module list | authority Part A §4: 23 modules, six under `orchestration/web/` (`__init__`, `gate`, `reader`, `server`, `views_json`, `client`) plus `orchestration/bridge.py`; `tests/test_orchestration_module_manifest.py` enforces `DECLARED_COUNT = 23` and `PENDING` = the three absent ones |
| Admitted assets | `index.html`, `app.css`, `app.js` — `app.js` absent today |
| Audit producer | `INSERT INTO audit` occurs **nowhere** under `orchestration/` |

### 2.2 Specification gate (`agents/team_lead.md` rule 11)

The `spec_specialist` issued the gate read-only: **pass, with conditions**. The working spec is complete, unambiguous and internally consistent for implementation: 63 live clauses each carry a `*Check:*` limb, the id sequence is dense and duplicate-free against the withdrawn table, the only non-live ids cited anywhere are the four withdrawn ones, and every clause body matches the authority's Part D apart from the in-part cross-reference spelling.

Conditions carried: the `WARNING` line belongs to the `DEGRADED` limb, not a refusal; the three container checks are dormant this cycle; Ollama's "Stop" has no specified outcome and must not join `R-OG-13.5`'s five rows; `R-OG-13.2`'s live reachability is not assertable here; `R-OG-14.1`'s `worker_lock(run_id)` is the store's own run lock; Part D's "draft not in force" describes the release authority's component status and does not void this run's scope; the French mirror states two rules the English file does not and the English file wins; the pin comment names a stale reason.

The gate must be re-issued before `implement` if a later step writes the working spec. This plan writes neither `spec/` nor `old_spec/`, so no re-pin pair is owed and the ITSO verdict stays `WITHHELD` at the current blob (`RS-14`).

## 3. Consultations

### 3.1 Mechanism

Nested delegation was **unavailable**: `agents.spawn` was not exposed to the Project Lead's session, and the lead reported that gap instead of faking consults. Per `AGENTS.md` ("if the client limits delegation to the primary thread, that thread dispatches the Project Lead's assignments"), the primary thread dispatched the lead's assignments to eight generic subagents, one per role, each given its role id, the worktree, the exact profile path `agents/<id>.md`, and the instruction to read `AGENTS.md` and that profile first. Every consultation was read-only; no child modified, created or deleted a file.

### 3.2 Waves

| Wave | Roles | Result |
| --- | --- | --- |
| 0 | `team_lead` | framing, measured baseline, wave design, the spec-gate question, the delegation gap |
| 1 | `spec_specialist`, `analyst`, `architect`, `product_designer` | all four delivered; requirements and the page model fixed before architecture review |
| 2 | `itso`, `dba_dwh_specialist`, `developer` | all three delivered, focused by wave 1's module map and increments |
| 3 | `tester`, `documentalist` | both delivered; acceptance design and carriers built on wave 2's findings |

Independent consultations ran in parallel inside each wave (four, three, two); waves were serialised because each needs the previous one's output.

### 3.3 Contributions, and what each changed

| Role | Contribution | Effect |
| --- | --- | --- |
| `team_lead` | framing; baseline (module list, `PENDING` set, absent `/api/*`, no audit producer); rule-10 draft; delegation gap | baseline adopted; its provisional decisions superseded by the specialists' findings |
| `spec_specialist` | gate verdict; F-1…F-8 conditions; D-1…D-4 deferrals; the finding that the working spec is guarded by no test | §2.2; `RS-84`; `RD-63` |
| `analyst` | clause coverage (5 satisfied, 15 partial, 35 missing, 4 deferred, 4 withdrawn); ten outcomes; thirteen ambiguities with the reading in force; F1–F12 | increment list; every "reading in force"; the green-criterion problem |
| `architect` | module map inside the closed list; pattern route table with exactly three mutating entries; `AF_UNIX` line protocol; `views.run_state` extraction; commit order; risks R1–R7 | §4, §6 in full; its `R1` became the plan's biggest measured surprise |
| `product_designer` | eight-document IA from one template; wireframes; in-process accessibility contract; refusal-row wording; evidence E1–E5 and its ceiling; FD-01…FD-08 | §4.5; the refusal-row scan; §10.6 |
| `itso` | control-by-control table; three required changes (token on all three actions, mandatory peer-uid check, header totality); measured `ENOTSUP` under `/mnt/c`; `RS-72`…`RS-79`; normative wording for `R-OG-8.8`–`8.11`, `9.3`, `14.6`, `14.7`, the `14.4` amendment; S-01…S-17 | `RD-66`–`RD-69`, `RD-71`, `RD-72`; `RS-85` |
| `dba_dwh_specialist` | store-operation matrix; transaction and lock shape; judgement on the `state.py` change; eleven concurrency risks; fixture delta; "no schema change" | `RD-70`, `RD-71`; §10.5; `DBA-01`…`DBA-12` imported by reference |
| `developer` | feasibility and effort per increment; two-lane ownership; eight fragile parts and de-risking; guard-move schedule; the measured green baseline and that WSL is not evidence; re-scopes | `§6.2`, §7, §8; `RD-64`, `RD-66`, `RD-74` |
| `tester` | gate with two amendments (skip identity, floor 1805); 63/63 clause → check → plant → evidence map; mode-limb adjudication; seven modules plus one support module; red-first protocol; claims not to make; validate checklist | §10 in full; `RD-64`, `RD-65`, `RD-74` |
| `documentalist` | carrier decision; register skeleton with `RD-62`/`RS-72` numbering; release outline; CHANGELOG and design rulings; `old_spec/` deferral wording; documentation gate | `RD-75`, `RD-76`; §11; `RS-80`…`RS-84` |

**No-impact role:** none — the task changes user interaction, store access, the security surface, verification and documentation. **Unavailable role:** none at consultation level; the lead could not delegate, so the primary thread dispatched. That is recorded as a mechanism note, not a coverage gap.

### 3.4 Conflicts resolved

| Conflict | Resolution |
| --- | --- |
| analyst's ten increments / architect's eight commits / tester's seven modules | one increment list `W0`…`W7`; the tester's modules verify it (`RD-74`) |
| architect's `<root>/service.sock` vs measured `ENOTSUP` and `hasattr == False` | `RD-62` keeps one declared path; `RD-66` adds the seam and the landmark; `RS-72` |
| ITSO's rotation lock vs `worker_lock` raising when held | `RD-71`: ascending order, skip-if-held, one `try`/`except` per path |
| analyst's one page vs designer's eight documents | eight documents from **one** template asset, links not client routing, one `<h1>` each |
| `R-OG-14.4`'s ten-name set unsatisfiable | implemented as ten plus `close` with a private handle; amendment `RS-85` |
| developer: mode limb out of scope vs tester: it breaks the gate | `RD-65`: in scope, planted through the existing `gate.mode_of` seam |
| new note vs extending the old one | new note (`RD-75`); the old note's debt carried as `RS-68` |

## 4. Target design

### 4.1 Module map (closed 23-module list, unchanged)

| Path | Responsibility | Allowed imports | Lands |
| --- | --- | --- | --- |
| `orchestration/views.py` | one extracted helper `run_state()`; `status_lines()` becomes its wrapper, output unchanged | as today | `W0` |
| `web/__init__.py` | docstring telling the truth about the four modules | — | `W7` |
| `web/gate.py` | unchanged: presence before verdict, three verdicts, three env names, loopback authority | as today | — |
| `web/reader.py` | unchanged: one read-only opener, ten names plus `transcript_path`, three refusals | as today | — |
| `web/views_json.py` | every projection, JSON and escaped HTML; mirror set; profile parser; host snapshot reader. Receives an opener, never opens one | `html`, `json`, `..views`, `..pins`, `..transcripts`; **no** `sqlite3`, `socket`, `http`, `state`, `mcp` | `W1` |
| `web/client.py` | connector only: encode, connect, send, read one reply, raise a named unavailability; no mint, no digest, no status mapping | `json`, `socket`, `pathlib` | `W6` |
| `web/server.py` | pattern route table, `Host`/`Origin`, caps, timeouts, five headers on every answer, the `503` decision, one masked access line | as today plus `.views_json`, `.client` | `W0`, `W1`, `W2`, `W6` |
| `orchestration/bridge.py` | the host-side write service, outside the served tier: one endpoint, one `Store` per mutation, run lock, token custody, audit writer, rotation, launch | `json`, `os`, `subprocess`, `sys`, `socket`, `threading`, `pathlib`, `.state`, `.transcripts` | `W5` |
| `orchestration/state.py` | two additive writable-only methods, `audit()` and `consume_token_in_transaction()`; `sha256[:8]` stays here | as today | `W5` |
| assets | `index.html` (one template, five slots), `app.css`, `app.js` | — | `W2` |

The architect's ruling carried: `bridge.py` is not part of the served tier; `R-OG-14.1`'s zero over `orchestration/web/**` holds by putting the only writable opener beside `pins.py`, and the same assertion reads `Store(` **at least once** in `bridge.py` so the zero is not vacuous.

### 4.2 Route table

`ROUTE_TABLE` becomes rows of `(pattern, methods, target, content type)`; placeholders compile once into anchored segment classes, the path is never percent-decoded, pattern matches before method, a known row with a foreign method answers `405` with that row's own `Allow`.

Read rows (14): `/api/runs`, `/api/runs/{id}`, `/api/runs/{id}/steps/{step}`, `/api/runs/{id}/transcript`, `/api/questions/{id}`, `/api/od-report`, `/api/profiles`, `/api/profiles/{id}`, `/api/mcp/{slug}`, `/api/hub/status`, `/api/hub/questions`, `/api/hub/jobs`, `/api/providers`, `/api/ollama`.
Page rows (7): `/`, `/runs/{id}`, `/questions`, `/profiles`, `/profiles/{id}`, `/providers`, `/ollama`, plus `/app.css` and `/app.js`.

**Mutating rows, exactly three** (`R-OG-10.6`): `POST /api/runs/{id}/control` (`stop`/`resume`/`retry` in the body), `POST /api/transcripts/rotate`, `POST /api/flows`. Run control is one row carrying three verbs precisely so the count is three and the withdrawn per-verb routes stay withdrawn.

### 4.3 The service protocol

One endpoint (`service.sock`, one module literal, under the console state root); one JSON line each way; codes `ok`, `declined`, `busy`, `running_attempts`, `unknown_run`, `unknown_step`, `bad_request`, `bad_phase`, `path_outside_spec`, `too_large`, `internal`; absence, refusal or timeout maps to `503`. The endpoint is created owner-only, the peer's uid is checked before a request byte is read, and a declined confirmation is decided in `server.py` **before** any connection.

**Transport seam (`RD-66`).** `bridge.serve(connected_socket)` and `bridge.connect(root)` are separated so the service can be exercised without `AF_UNIX`; `connect` raises the named unavailability when the family is absent. One two-branch landmark item asserts the round trip where the family exists and the named refusal where it does not — no skip, because a skip would breach the gate.

### 4.4 Read parity with the console verbs

`views.py` stays the single source of truth for every decision-bearing value; `views_json.py` the single source for field names. `status_lines`' state-word block becomes `views.run_state()`, called by both renderers; no `views_json` module may import `sqlite3`, `state`, `Store` or `mcp`, asserted by an AST guard. Differentials compare **id sets and counts** against the console verbs on one seeded root, plus byte equality for the transcript, which is the same function.

### 4.5 Pages, accessibility and refusal rows

One template, eight documents, links rather than client routing, so one `<h1>` per page is structural. Per page: exactly one `<nav aria-label="Main">` with one `aria-current="page"`, one `<main>`, one `aria-live` region carrying the refresh status, one `<button aria-pressed>` on the three polling routes and zero elsewhere (declared per route so drift reddens), no `<form>` anywhere, no inline script or style under the pinned CSP, and every subresource a same-origin path.

A refusal row is an `<article data-clause="R-OG-x.y">` with a noun-phrase heading, the literal `not in this build` once, one clause token equal to its attribute, and **no interactive descendant and no disabled control**. `/providers` carries exactly five, in the order `12.4`, `12.5`, `12.6`, `13.3`, `13.4`; `/` carries one naming `14.5` with `RS-01`. The Ollama URL renders as `127.0.0.1:11434/v1` with no `://` literal, and the no-external-reference scan is a **reference** scan (`src`, `href`, `action`, `poster`, `cite`, `@import`, `url(`), not a literal-substring scan.

## 5. Scope

**In scope:** `R-OG-4.2` host half, `4.3` opener half, `4.5` in-process, `4.6`, `4.7`, `4.8` host half, `4.9`, `4.10` host half; `5.1`–`5.4`, `5.7`–`5.10`; `6.1`–`6.5`; `7.1`, `7.2`, `7.4`, `7.5`; `8.1`–`8.7`; `9.1`, `9.2`; `10.1`, `10.2`, `10.4`–`10.7`; `11.1`–`11.4`; `12.1`–`12.3`, `12.7`; `13.1`, `13.2`, `13.5`; `14.1`–`14.4`.
**Rendered as a refusal** (`R-OG-13.5`, no behaviour asserted): `12.4`, `12.5`, `12.6`, `13.3`, `13.4`.
**Deferred with the container limb** (`R-OG-14.5`, `RS-01`, `BLK-IMAGE-PULL`, `BLK-SIGTERM`): `4.1`, the container half of `4.3`, `4.4`, the publication half of `4.2`, the container limbs of `4.8`, `4.10`, §14.
**Withdrawn at v2.1, asking nothing:** `R-OG-5.5`, `5.6`, `7.3`, `10.3`.
**Out of scope:** `old_spec/` and `spec/` writes, profile editing, served token mint or spend, a served answer path, a question log under `docs/`, payment or cart actions, a second `achat monitor`, any `docker` command.

## 6. Increments, ownership and acceptance

### 6.1 Per increment

`W0` **Refactor and route seam** — developer. Files: `views.py`, `web/server.py`, `tests/test_web_routes.py` (new), `tests/test_web_server.py`. Acceptance: today's two routes and two assets still answer; `runs_text`/`status_lines`/`history_text`/`questions_text` byte-identical to a golden captured at `98cee4a`; `run_state` called by both renderers; `recover=True` confined to `status_lines`; the access line records the route template at INFO **and** at `VERBOSE=1` (`RD-69`).

`W1` **JSON read API** — developer. Files: `web/views_json.py` (new), `web/server.py`, `tests/test_web_read_api.py` (new), `tests/support/seed_orchestration.py`, manifest `PENDING`. Acceptance: `R-OG-5.1`–`5.4`, `5.8`–`5.10`, `6.3`, `6.4`, `10.1`, `10.2`, `10.4`, `10.5`, `10.7`, `4.7`. Evidence: id sets and counts equal to the console verbs; four mirror slugs `200`, ten other tool names `404` with one proven present in `TOOLS`; one masked stderr line per call; `audit` count identical before and after; no body matches a 64-hex digest; store, transcript and `.lock` byte identity across the crawl; a planted secret renders `***REDACTED***` under `raw=1` as well as `raw=0` with a benign marker beside it.

`W2` **Console pages and `app.js`** — developer, reviewed by `product_designer`. Files: `web/server.py`, `web/views_json.py`, `assets/index.html`, `assets/app.css`, `assets/app.js` (new), `tests/test_web_pages.py` (new), `tests/test_web_server.py`. Acceptance: `R-OG-4.5`, `4.6`, `4.8`, `6.1`, `6.2`, `6.5`, `5.2`'s one-second refresh. Evidence: per-document matrix of `<h1>`/`aria-live`/`aria-pressed`/`<form>` counts; the crawl over every page resolves every subresource to the bound authority with a planted external `<script src>` reddening it; the OD marker on exactly one option; no answer control anywhere; focus order equals the declared order.

`W3` **Profiles and the pin banner** — developer. Files: `web/views_json.py`, `web/server.py`, `tests/test_web_profiles.py` (new). Acceptance: `R-OG-7.1`, `7.2`, `7.4`, `7.5`. Evidence: the id set equals `agents/*.md`; bodies byte-identical to the files; every non-safe method under `/api/profiles` answers `405` with its own `Allow`; a page walk leaves `git status --porcelain -- agents/` empty; a perturbed authority copy renders the banner and the unperturbed file renders none.

`W4` **Providers and Ollama** — developer, reviewed by `product_designer` and `itso`. Files: `web/views_json.py`, `web/server.py`, assets, `tests/test_web_providers.py` (new), `tests/support/web_fixtures.py` (new). Acceptance: `R-OG-12.1`–`12.3`, `12.7`, `13.1`, `13.2`, `13.5`, plus the five refusal rows. Evidence: seven cards from seeded host state; the Codex card carries no key field; zero key characters in the key area, one constant eight-character mask across three seeded key states, no `/replace|save|remove/i` control, no `type="password"`, the host command inside no form; one refusal row per refused clause and a planted row naming no clause reddens the scan; no outbound request recorded.

`W5` **Host-side write service** — developer, reviewed by `itso` and `dba_dwh_specialist`. Files: `orchestration/bridge.py` (new), `state.py`, `tests/test_web_service.py` (new), `tests/test_web_security.py` (new), `tests/support/seed_orchestration.py`, `tests/test_static_scans.py`, `tests/test_orchestration_module_manifest.py`, a `web --service` dispatch in `__main__.py`. Acceptance: `R-OG-14.1`, `14.3`, `8.1`, `8.6`, `5.7`, `14.2`, `11.3`, `11.4`. Evidence: one mutation = one `Store` open and one run lock released in `finally`; an injected failure leaves no audit row, no mutation and no spent token, and the paired success leaves all three; the token is required on all three actions and refused when withheld, expired or reused; no token value in any body, asset or log line; the socket-absent limb answers `503` with one `Error: ` line and an unchanged store digest on both landmark branches; the dry run at `max_bytes=1` is byte-identical; one running attempt answers `409` and none rotates; a second rotation creates a distinct archive; a planted symlink answers `404`; rotation takes each run's lock with skip-if-held; the launch argv, `cwd`, `DEVNULL`, minimal environment key set and first-line run id are recorded against a stub interpreter, and the paired outside-`spec/` path creates no run.

`W6` **Connector and the three mutating rows** — developer. Files: `web/client.py` (new), `web/server.py`, assets (the launch confirmation), `tests/test_web_service.py`, `tests/test_static_scans.py`, `tests/test_web_reader.py`, `tests/test_orchestration_module_manifest.py` (`PENDING` empty). Acceptance: `R-OG-8.4`, `8.5`, `8.6`, `11.1`, `11.2`, `10.6`, `10.7`. Evidence: each action acts once with token and confirmation and is refused when either is withheld; a foreign `Origin` answers `403` without a service call; mutating entries are exactly three and every hub row is `GET`; `POST /api/tokens` and `POST /api/hub/tokens` answer `404`; a forced error is one sanitised line.

`W7` **Carriers and closure** — documentalist. Files: `docs/tasks/orchestrator-gui-v2.4.0.md` (new), `docs/releases/v2.4.0.md`, `CHANGELOG.md`, `docs/design/orchestrator-console.md` (new), `docs/README.md`, `web/__init__.py`. Acceptance: the documentation gate in §11.

### 6.2 Ownership

Two lanes, one writer per file, joined by `W6`. **Lane A:** `views.py`, `web/views_json.py`, `web/server.py`, assets, `tests/support/seed_orchestration.py`, `tests/test_web_{routes,read_api,pages,profiles,providers}.py`, `tests/test_web_{gate,reader,server}.py`. **Lane B:** `state.py`, `orchestration/bridge.py`, `web/client.py`, `tests/test_web_{service,security,hygiene}.py`. **Shared, sequentially edited:** `tests/test_static_scans.py` (`W5`, `W6`), `tests/test_orchestration_module_manifest.py` (`W1`, `W5`, `W6`), `tests/support/web_fixtures.py` (`W4`).

Parallel pairs, if a second worktree were authorised: `W4`'s asset markup against `W5`'s `bridge.py`; the `test_web_providers.py` and `test_web_service.py` modules. This run keeps one writer at a time because `web/server.py` is touched by four increments.

### 6.3 Guard moves (in the commit that creates the need)

| Commit | Move |
| --- | --- |
| `W1` | `PENDING` loses `web/views_json.py` |
| `W2` | the page/asset corpus and the per-document matrix; `app.js` joins the asset rows |
| `W5` | `PENDING` loses `orchestration/bridge.py`; `NETWORK_ALLOWLIST` gains it |
| `W6` | `PENDING` becomes empty; the allowlist gains `web/client.py`; the network-import equality becomes `{server.py, client.py}` |

A stale guard is corrected in the commit that breaks it, with a comment naming the clause; no guard is deleted to make a check pass.

## 7. Task order and previews

| Step | Task | Owner | Preview (native Windows shell) | Expected |
| --- | --- | --- | --- | --- |
| 1 | `W0` | developer | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_server test_web_routes` | `OK`, the page unchanged |
| 2 | `W1` | developer | `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1 .venv/Scripts/python.exe -m orchestration web --root <seed> --port 8765`, then `curl.exe -s :8765/api/runs` | JSON id set equals `python -m orchestration list` |
| 3 | `W2` | developer | open `http://127.0.0.1:8765/` | runs, live steps, open questions, one refusal row |
| 4 | `W3` | developer | `curl.exe -s :8765/api/profiles/developer` | body identical to `agents/developer.md` |
| 5 | `W4` | developer | `curl.exe -s :8765/api/providers` | seven cards, five refusal rows |
| 6 | `W5` | developer | `.venv/Scripts/python.exe -m orchestration.bridge --root <seed> --check` | one `ok`/`declined` round trip, or the named unavailability (`RS-72`) |
| 7 | `W6` | developer | `curl.exe -X POST -H "Origin: http://127.0.0.1:8765" ":8765/api/transcripts/rotate?max_bytes=1&dry_run=1"`, then again with the service stopped | rotated nothing; `503` and one `Error: ` line with an unchanged store digest |
| 8 | `W7` | documentalist | `git show --stat <sha>` | the four carriers in the commit |

The opt-in is required for the live `0777` root only; a seeded fixture root takes the verdict its own modes give (`RD-65`).

## 8. Material decisions

Seventeen decisions are recorded (`RD-62`…`RD-77`). What a reviewer should look at first:

1. **`AF_UNIX` is treated as absent (`RD-66`, `RS-72`).** Measured on both drivers: binding under `/mnt/c` from WSL raises `ENOTSUP`, and the project driver has no `AF_UNIX` at all. One declared endpoint, a transport seam, and `503` on the mutating routes — the spec's own absent-service limb. Reversible by changing one constant.
2. **No `spec/` or `old_spec/` write (`RD-63`, `RS-85`).** The two failing clauses are implemented to the stricter reading; the ITSO's normative wording is recorded verbatim for the next spec write.
3. **The token is required on all three actions (`RD-67`).** `R-OG-8.1`'s "or" must not become a confirmation-only path.
4. **Header totality (`RD-68`) and log sanitisation (`RD-69`)** — both are measured escape paths.
5. **The green criterion is the project driver (`RD-64`); the mode limb is planted (`RD-65`).**
6. **Rotation takes each run's lock with skip-if-held (`RD-71`); `retry` needs an explicit acknowledgement (`RD-72`).**
7. **The run commits on the task branch only (`RD-77`).**

## 9. Reservations

Twenty rows — `RS-72`…`RS-85` plus the carried `RS-01`, `RS-02`, `RS-03`, `RS-04`, `RS-06`, `RS-14`, `RS-64`, `RS-66`, `RS-68`, and `DBA-01`…`DBA-12` imported by reference. Each has an owner and a reopen condition in the register. Load-bearing: `RS-72` (`AF_UNIX`), `RS-73` (capability, not credential), `RS-74` (rotation's advisory lock), `RS-14` (withheld ITSO verdict), `RS-84` (the authority documentation this run may not write).

## 10. Verification

**10.1 Gate.** Green = the project driver, two commands, no exclusion, no new skip, floor 1805: `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'` → `Ran ≥1805 tests`, `OK (skipped=11)`, exit 0. The skip limb is an **identity**: 11 skipped, zero outside `test_achat_*`. The count is a floor because `test_suite_size.MIN_TESTS` is a floor by design. WSL is not evidence.

**10.2 Mode limb.** Verdict expectations derived from measured `facts`; both branches proved by planting `gate.mode_of` (`0o700/0o600` and `0o777/0o666`) with a "seam was used" assertion, so a plant cannot pass vacuously; one item keeps an honest self-consistency read of the mount. OS enforcement stays unproven (`RS-02`).

**10.3 Clause → check → plant.** The tester's map covers all 63 live clauses; every assertion keeps a **permanent plant** in the shipped suite; a check whose plant cannot be written is demoted with a reservation. Coverage is claimed per clause, never as a percentage.

**10.4 Red-first.** Write the check against the pre-fix code, paste the observed failure line into the note, land the change, keep the plant as a shipped control, record what it proves. Guard moves are red-first too. No plant is left applied.

**10.5 Fixtures.** `seed_orchestration.py` gains defaulted keywords (`transcripts`, `open_questions`, `attempts`, `paused`); a new `tests/support/web_fixtures.py` supplies the synthetic provider/Ollama host state, a perturbed authority copy, hostile page values and the `recover=True` copy helper. Nothing opens the live `.acp-orchestrator/`.

**10.6 Not claimed.** No container, image, healthcheck or `SIGTERM` (`RS-01`, `RS-03`); no live reachability of `127.0.0.1:11434` (`RS-06`); no Ollama stop; no usage percentage, model count or native tool-call probe; no rendered pixel, contrast or AT pass (`RS-04`); no `0600`/`0700` evidence (`RS-02`); no live agent spawn; no real `AF_UNIX` bind (`RS-72`); no security clearance (`RS-14`); no repo-wide key-name scan beyond the five measured paths (`RS-64`).

**10.7 Validate checklist.** (1) clean tree at the reviewed commit on `task/orchestrator-gui-v2.4.0`; (2) full discover `Ran ≥1805`, `OK (skipped=11)`, exit 0; (3) skip census 11 total, 0 outside `test_achat_*`; (4) the eleven guard modules together `Ran 210`, `OK`, `skipped=0`; (5) authority and working-spec digests unchanged, no re-pin owed; (6) byte identity across the read crawl — store digest, transcript digest set, `.lock` name set, `audit` row count — with the paired `recover=True` copy showing one lock and a moved digest; (7) `git grep -n docker -- tests/ orchestration/web/` → 0; (8) `git grep -E "HTTPConnection\(" -- tests/` → every occurrence on `127.0.0.1`; (9) `--root <absent>` → exit 1, one `Error: ` line, nothing created; (10) clean tree after the suite. Tester and ITSO approve **the same commit** before integration.

## 11. Documentation deliverables

`docs/tasks/orchestrator-gui-v2.4.0.md` (new note, twelve sections plus annex, with a read-with line about the older note); this run's register; `docs/releases/v2.4.0.md` (compact: what it carries, how to use it, verification results filled at `validate`, limitations, and a status paragraph saying plainly that merge, push, tag and the `v2.4.0` branch are the console operator's acts); `CHANGELOG.md` entries inside the existing category blocks, the `Not in force` notice verbatim with one `Read with:` line (`RD-76`); `docs/design/orchestrator-console.md` at the design root with no `surface:` or `as-built:` marker and one `Derived from:` line resolving to exactly one authority heading; one `docs/README.md` index row.

Documentation gate: both green commands reproduce with the same 11 skips; every anchor present and in order; every figure reproducible or labelled with its commit; register and note agreeing row for row; the three documentation predicate modules green; no conformance word beside a `BLK-*` code; no secret, token value or absolute local path in any carrier.

## 12. Risks

| Risk | Mitigation |
| --- | --- |
| `AF_UNIX` absent makes the service unreachable, so three actions cannot be demonstrated end to end | the seam and the landmark prove the `503` limb and the protocol logic; the real bind is supplementary WSL evidence; `RS-72` |
| A store read while a writer holds it is refused as a hot journal, so reads look like corruption | quiesced fixtures; the fail-closed behaviour asserted; the wording recorded (`DBA-01`) |
| `views.run_state` moves bytes the suite pins | a golden captured at `98cee4a`, asserted byte-identical before and after |
| The template refactor breaks the accessibility contract on a later page | a per-document matrix, so a new page without a row reddens |
| 200 new items slow the suite | baseline 89.8 s for 1660 items; new modules are targeted; one discover run |
| Provider snapshot drifts from the machine | the card states its source; the reopen condition is a sanctioned offline probe |
| Rotation's crash window leaves a timeline gap | `RD-71` closes the lock and the exception path; `RS-74` carries the window |
| A guard is widened to make a commit green | every guard move is red-first, in the commit that creates the need |

## 13. Role coverage

| Role | Input recorded | Where |
| --- | --- | --- |
| `team_lead` | framing, baseline, wave design, rule-10 draft, delegation gap | §2.1, §3.2 |
| `spec_specialist` | gate verdict with conditions; deferrals; no-test-guard finding | §2.2, §9 |
| `analyst` | clause coverage, outcomes, readings in force, F1–F12 | §1, §5, §10 |
| `architect` | module map, route table, protocol, parity, commit order, risks | §4, §6 |
| `dba_dwh_specialist` | store matrix, transaction shape, concurrency risks, fixtures, no schema change | §4.3, §10.5, §9 |
| `itso` | control table, three required changes, `RS-72`–`RS-79`, normative wording | §4.3, §8, §9 |
| `developer` | feasibility, ownership, guard moves, green baseline, re-scopes | §6, §7, §10.1 |
| `tester` | gate amendments, 63/63 map, mode-limb decision, modules, validate checklist | §10 |
| `documentalist` | carriers, register skeleton, release outline, CHANGELOG and design rulings | §11 |
| `product_designer` | page IA, wireframes, accessibility contract, refusal rules, evidence ceiling | §4.5, §10.6 |

**Required-role gaps for review:** none. Every role was applicable and delivered. The one mechanism gap — the Project Lead could not delegate from its own session, so the primary thread dispatched — is recorded and cost no consultation. The reservations in §9 are the review's open items; in `dev` none blocks, and each names an owner and a reopen condition.
