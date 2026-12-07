# Revised plan — orchestrator GUI web console, component v1.2 (revision v2, plan review)

| Key | Value |
| --- | --- |
| Status | **Revision v2, produced by the plan-review step (2026-12-06), prepared read-only.** The Project Lead reviewed revision v1 with eight seats re-consulted in three waves (`§10`). **No decision remains an open choice**: the seven the draft left to the operator are auto-resolved or reclassified (`§3.2`), and **four authorisations** go to the operator (`§3.3`). Submitted for the console's approval; the console owns approval and the step transition. |
| Request | [`spec/orchestrator_gui.spec`](../spec/orchestrator_gui.spec) — 261 lines, `sha256` `dd9fbb8e15cc80a2a1b4c1d0946be361d2fa5a2a82a6e19b999fc1c4b8ec4388`, `Component version v1.2`, no `Version` row. Its reference [`spec/monitoring.spec`](../old_spec/monitoring.spec) is `8140ed22…c18ac` / 127 lines, unchanged by this work. |
| Base | `54903a710b3b3f314600c1859a66e193c6f5debe`, branch `task/acpgen-v2.3.0` (the plan step's own commit; revision v1 measured `d0341de`, its parent). The review ran at `54903a7`; a concurrent writer advanced the branch to `922451b` (its own release-cut plan files) before this step committed. Every task branch is cut from the post-review HEAD by full SHA. |
| Tree submitted from | `54903a7`. This step wrote only `docs/plans/orchestrator-gui-plan.md`, `docs/plans/orchestrator-gui-contributions.md` and one `CHANGELOG` bullet. A concurrent writer holds `CHANGELOG.md` and `docs/plans/acpgen-v2.3.0-release-*.md` in this worktree; those paths are not mine and are staged by nobody in this step. |
| Authority blob | `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines, measured on disk at `54903a7`. `tests/test_spec_blob_pin.py` pins the same pair and runs **green**: `Ran 26 tests … OK` (re-measured in this pass). |
| Gate | **WITHHELD** by the `spec_specialist`, on a **split** sequencing ruling (`SS-SEQ-1`, `§5.0`): the twelve request-side amendments (`A1`–`A10`, `A14`, `A15`) must fold **before** submission; the three authority-side ones (`A11`–`A13`) land as `T-OG-7b` and move the pin. Five ITSO findings still refuse a landing on the current text (`§10.3`). |
| Contributions | [`orchestrator-gui-contributions.md`](orchestrator-gui-contributions.md) — `§11` is this review's six contributions; `§1`–`§10` are the plan step's ten. |
| Mode | read-only. No `spec/`, `orchestration/`, `acpgen/`, `tests/`, `docs/design/`, `docs/tasks/` or `pyproject.toml` byte was written. |
| Language | Generated content is English (`AGENTS.md`, "Language"). The conversation with the operator stays French. |

---

## 0. What the review changed

Revision v1 was a correct measurement of a request that contradicts itself, submitted with seven decisions left to the operator. Eight seats re-read it in three waves (`§10`). Four results:

1. **The seven "operator decisions" were not operator choices.** Each carried an endorsed recommendation, which `agents/team_lead.md` Strict Decision Rules rule 6 resolves as `auto (recommended, <role>)`. The review found that three recommended options contradicted an active rule and had to be corrected before they could be posed at all (`PR-01`, `PR-02`, `PR-04`). The result is `§3.2`: zero choices, seven auto rows.
2. **Four internal contradictions in the draft's own repair list.** Amendment `A2` re-mounted `/state` read-only and `agents/` read-write, the opposite of what four findings require (`PR-05`, `SEC-09`); `A5` exempted `raw=true` from read-time redaction, weakening the clause it was written to fix (`PR-06`); the audit record had two carriers, one of which cannot join a transaction (`PR-07`, `DBA-R-06`, `SEC-08`); and the loopback-bind versus published-port contradiction was assigned to a decision that does not decide it (`PR-08`, `AR-09`, `A14`).
3. **The draft's own riskiest check would have failed a correct implementation.** AC-01 asserted `server_address[0] == "127.0.0.1"`, which the container entry point cannot satisfy once the publish model is settled; AC-04 demanded a CSP that blocks the same-origin script the design requires. Both rewritten (`§6`).
4. **Two role deliverables were mis-cut.** The design registration could not land one increment after the surface it documents (`PD-R-01`, `OG-PD-4` restated), and the image gate needed its own test module rather than sharing `tests/test_static_scans.py` with the server shell (`AR-11`, `AR-13`).

The check matrix grows from 27 to **31** rows; the task count stays nine, with `T-OG-7` split into a pre-submission fold and a post-approval authority write.

---

## 1. Measured baseline

| Measurement | Command | Value |
| --- | --- | --- |
| Base identity | `git rev-parse HEAD`; `git status --porcelain` at the review's opening | `54903a7…5debe`, clean |
| Blobs | `sha256sum spec/*.spec`; `wc -l spec/*.spec` | authority `5364a72a…`/3251; monitoring `8140ed22…`/127; request `dd9fbb8e…`/261; `achat-web-cli` `64d175dc…`/186 |
| Pin | `… -m unittest test_spec_blob_pin` | `Ran 26` **OK** — re-measured; the authority pin is current |
| Design pair | `… -m unittest test_design_checklist test_design_asbuilt` | `Ran 54` **OK** — re-measured |
| Full suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | **1419 tests, OK, 11 skipped** (plan step: 58.4 s developer, 70.4 s tester). Not re-run by the review: no source file changed. |
| Request budget | `grep -cE '^- R-OG-[0-9]+\.[0-9]+ '`; keyword regex; `grep -cF '*Check:*'` | items **34**, keywords **49** (45 `SHALL` + 4 `SHALL NOT`, zero MUST/SHOULD/MAY), `*Check:*` **33** — re-measured. A check naming a pasteable invocation: **4.1**, **4.3**, **4.4** only (`SS-15b`) |
| Web surface today | `grep -rn "http.server\|BaseHTTPRequestHandler" orchestration/*.py`; `find . -name "Dockerfile*"` | **no match**; **0 files** |
| Store schema | `PRAGMA` on `.acp-orchestrator/state.sqlite3` | 7 tables; `user_version` **0**; **no `application_id`** (`grep -c "application_id\|user_version" orchestration/state.py` → **0**); `journal_mode` **delete** |
| Store permissions | `stat -c '%a'`; `cmd /c icacls` | **`777`** on WSL view; `BUILTIN\Users:(RX)`, `NT AUTHORITY\Authenticated Users:(M)`. `state.py:66-76` *requests* `0700/0600` inside `except OSError: pass` — the request does not survive this host (`SEC-12`) |
| Read-only store | `sqlite3.connect("file:…?mode=ro")` + DDL | opens on a migrated file; one missing table → `attempt to write a readonly database`; **two connections coexist**: a `mode=ro` reader and a read-write writer, reader sees committed writes (`DBA-R-07`) |
| Live polling | two connections, `journal_mode` delete | reader 0.2 ms during an uncommitted write; a reader holding a transaction stalls the writer **5533 ms** (reproduced at **5257 ms**) then `database is locked`; 4 polls at 1 Hz vs 10 100 writes → **0 errors** |
| Rotation race | rotate 5.75 MB under a concurrent appender | **5 of 355** appended records lost; `dry_run` byte-identical |
| Questions today | `grep -rc recommended orchestration/*.py` | **0**; `ask_operator` reads a **TTY** (`__main__.py:299`); `outcome_questions:126` parses an in-turn `OUTCOME` |
| Tokens today | `state.py:568-600` | `issue_token` begins `self.run(run_id)` and `consume_token` refuses actions outside stop/resume/retry — a hub scope cannot ride either (`DV-R-04`) |
| Redaction | `transcripts.SECRET_KEYS` vs `achat/monitoring` redact | **9** names vs 19; `private_key`, `pwd`, `session_key` pass **unmasked**; the 9-name set is authority-derived (`R-A-03`) and no amendment widens it (`SEC-04`) |
| Authority cross-check | `grep -n "V7-V15" spec/acpgen_and_monitor.spec` | §20.2 at **2936**; `V7` literal bind; `V10` `GET /`, `GET /about` only, "no static files"; `V12` no `<script>`; `V15` `acpgen/gui.py` the single socket module — the component is **excluded**, not merely unnamed (`A11`–`A13`) |
| Container reality | `docker images`; registry lookup | `29.9.3`; no `python:3.14-slim` in the local store (3.11-slim, 3.12-slim, 3.12-alpine, 3.12-bookworm). Tag resolved **without a pull**: `python:3.14.7-slim` index `sha256:51dafde8…`, `linux/amd64` `sha256:7bf6c3111fe094f8ee1a1cbcdc63c4cfb345b0e3df42d5aa9a90b3b4b022ab6d`. No scanner on this host (`docker scout` → unknown command) |
| Profiles | `ls agents/*.md \| wc -l`; gatekeeping table | **11** files vs **10** table rows (`operator_delegate` has no row) |
| Packaging | `tests/test_suite_size.py:21-27`; `pyproject.toml` | first-party set = packaged include (`acpgen*`, `achat*`) ∪ `{orchestration, support}`; **no wheel carries `orchestration/`** |

---

## 2. Scope

### 2.1 In scope

- The monitoring feature set over HTTP: runs list, run status, step history, redacted transcript with `raw`/`last`, read-only MCP mirrors (`R-OG-5.1`–`5.4`, `5.8`).
- Mutating verbs behind single-use tokens minted **out of band by the console** (`R-OG-5.6`, `5.7`, `R-OG-8.1`, `8.5`; `SEC-02` corrected, `§3.2`).
- The ACP flow page: runs, per-step status, phase, display-only OD panel (`R-OG-6.1`, `6.2`), the OD follow-up report (`R-OG-6.3`).
- The profile browser over `agents/*.md`, read-only (`R-OG-7.1`, `7.2`) and the pin banner (`R-OG-7.4`).
- The container: image, non-root user, healthcheck, SIGTERM, exit codes, logs (`R-OG-4.1`, `4.4`, `R-OG-9`), on the publish model of `R-OG-4.10` (`A14`).
- The hub REST API — status, questions, jobs, audit row (`R-OG-10.1`, `10.2`, `10.4`, `10.5`, `10.6`) — and its answer route (`R-OG-10.3`) under a hub-scoped console token.

### 2.2 Out of scope, stated so a review can hold the line

- Running, approving, retrying or resuming a **step** from the browser. Steps run in the console.
- Answering an OD **from the browser session** (`R-OG-6.2`, `AN-04`): no `/api/hub` affordance on any page (`AC-29`).
- Minting a token from the browser: `POST /api/tokens` and `POST /api/hub/tokens` do not exist (`SEC-02`, `A19`).
- Any write under `spec/` (`R-OG-7.4`) and any write under `agents/` (`R-OG-7.3` is withdrawn, `SEC-06`, `R-OG-7.5`).
- Any process signal or kill (`R-OG-8.2`; `orchestration/control.py` stays the single signal user on the console side).
- Any Oracle connection, RDV object, `CDC_view` read or `acpgen` pipeline artifact: `grep -rciE "oracle|oracledb|rdv|cdc_view" orchestration/*.py` → no nonzero line, and `tests/test_static_scans.py:104` forbids `orchestration` importing `acpgen` at all.
- Payment, cart, any live commerce action (reserved by `spec/achat-web-cli.spec`).

### 2.3 How a person notices a boundary violation

| Boundary | What a person sees if it is crossed |
| --- | --- |
| No OD answering in the browser | a control, or a hub URL reachable from a page, that records an answer without a token minted outside the browser |
| No browser minting | a route that returns a token, or a page that displays one |
| No step execution | a button that starts, approves or retries a step |
| No `spec/`/`agents/` write | a profile or pin that changed after a page interaction, with no task branch and no commit |
| No kill | any page action that ends a process, or a `kill`/`terminate` call in the web module |
| No database | any credential field, any connection string in the image or the volume |

---

## 3. Decisions

### 3.1 Settled — not re-litigable

| ID | Decision | Determining rule |
| --- | --- | --- |
| `D-OG-01` | The HTTP layer is the package `orchestration/web/`, never a top-level package and never inside `acpgen/` | `AR-01`, `TL-02`/`TL-04`; a top-level package reddens `tests/test_suite_size.py:112` |
| `D-OG-02` | Route bodies are projections of existing console functions wherever a clause says "equals the console verb" | `TL-03`; `views.py` owns the text projections |
| `D-OG-03` | One `state.Store` per request, in the serving thread, closed in `finally`; `MonitorModel` never shared. `web/store.py` is the only opener | `AR-04`, `AR-13` |
| `D-OG-04` | Every read calls `views.status_lines(..., recover=False)` | `AR-04`; `recover=True` writes (`views.py:74-81`) |
| `D-OG-05` | Read routes open the database `mode=ro`; a store needing migration is refused with one sanitized line (`503`) | `SEC-07`, `DV-05`, `DBA-R-01`, `DBA-R-08` |
| `D-OG-06` | The `journal_mode` stays `delete`; WAL is refused | `DBA-05`, `DBA-R-07` (a `mode=ro` reader on WAL creates `-wal`/`-shm`, i.e. a read that writes) |
| `D-OG-07` | One redaction implementation: `transcripts.redact`/`redact_text`, applied at write **and** at read, `raw` included | `SEC-04`, `SEC-08`, `A5` corrected |
| `D-OG-08` | Tokens are sha256-only, single-use, TTL-bounded, action-scoped, **minted only by the console**; the hub scope reuses the sandbox precedent | `DBA-06`, `SEC-02`, `state.py:603-611` |
| `D-OG-09` | `R-OG-5.7` (rotation) lands in the mutating increment, not a read one | `TL-01`, `TL-05`, `AN-09` |
| `D-OG-10` | `R-OG-5.8`'s slugs map to the measured tool names through a public `mcp.read_tool` | `AR-08`, `TL-08` |
| `D-OG-11` | UI chrome is English; OD and clarification text renders verbatim in French under `lang="fr"` | `PD-05`; `AGENTS.md` "Language", `agents/team_lead.md` rule 6 |
| `D-OG-12` | An environment-gated check is a skipped **script** under `build/`, never a `@unittest.skip`, and is pinned positively by a discovered test | `T-01`, `DV-03`; the skip pin is a set equality on 11 ids |
| `D-OG-13` | **One** writable mount, `/state`, read-write `0700`; `agents/` and `spec/` read-only; no second application-owned store or ledger | `AR-15` (revising `AR-02`), `DBA-R-04`, `DBA-R-06`, `SEC-07`, `AN-01` |
| `D-OG-14` | The audit record is **one `audit` table row** in `state.sqlite3`, committed with the answer and the token spend; no audit file | `DBA-R-06`, `SEC-08`, `PR-07` |
| `D-OG-15` | The container binds the literal `0.0.0.0`; the only supported publication is `-p 127.0.0.1:8080:8080`; the `Host`/`Origin` allowlist is the **published** authority | `AR-09`, `A14`, `SEC-03` |
| `D-OG-16` | The gate exists twice — `acpgen/gui.py` and `orchestration/web/gate.py` — held equivalent by one fixture table in `tests/support/gate_fixtures.py` | `AR-10`, `DV-R-02.2`; `orchestration` may import neither `acpgen` nor `tests.support` |
| `D-OG-17` | The response CSP is one constant in `gate.py`: `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`; CSP is a declared per-surface divergence | `AR-09`, `AR-16`, `SEC-13`, `T`-control of AC-04 |
| `D-OG-18` | Operator-supplied text reaches the DOM only as text nodes; no `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `new Function` | `SEC-13`, `OG-PD-1` |
| `D-OG-19` | `T-OG-7` splits: `7a` folds the request-side amendments before submission (no pin constant names that file), `7b` writes the authority after approval (moves the pin, voids the ITSO verdict until re-issued) | `SS-SEQ-1` |
| `D-OG-20` | The design registration is one commit, at the landing that completes every affordance it documents | `PD-R-01` (restated `OG-PD-4`), `DOC-07` |

### 3.2 The seven draft decisions, resolved

Revision v1 posed seven decisions to the operator. `PR-01` rules that each carried an endorsed recommendation and is therefore resolved under rule 6, subject to the corrections in the rightmost column.

| Draft ID | Question | Resolution | Recorded as |
| --- | --- | --- | --- |
| `MD-1` | Which mount may write | **One writable `/state`, `0700`, `agents/` + `spec/` read-only; reads still `mode=ro`.** `AR-15` revises `AR-02`: a second store cannot satisfy `R-OG-10.3`'s "recorded in the run state" and `DBA-R-04`'s single transaction | `auto (recommended, architect)` — `D-OG-13` |
| `MD-2` | The authority already excludes this component | **Amend the authority**: narrow `V7`/`V10`/`V11`/`V12`/`V15` to `acpgen gui`, add the web-console clauses, add the Part A pointer | `auto (recommended, spec_specialist)` — `A11`–`A13`, landed by `T-OG-7b` |
| `MD-3` | The data the OD and hub routes read does not exist | **`T-OG-0` first**: `interrogations`, `answers`, `audit`, `user_version = 1`, the `attempts_step` index, a writer at the console prompt | `auto (recommended, analyst + dba)` |
| `MD-4` | The hub has no identity and no path | **Same host, token out of band from the console `issue-token` verb**, hub answer route last | `auto (recommended, itso)`; exposure question moved to `A14`/`§7` |
| `MD-5` | The base image cannot be built offline today | **Digest-pinned `python:3.14.7-slim@sha256:7bf6c311…`**, one recorded pull, scan owed at `T-OG-5` (`SEC-10`) | `auto (recommended, developer)` — `R-DV-04.2`, authorisation `Q3` |
| `MD-6` | `R-OG-7.3` writes a profile from the browser | **Withdrawn**: the profile view is GET-only | `auto (recommended, itso)` — rule 2, zero tolerance |
| `MD-7` | The gate cannot be imported across the scan wall | **Two definitions + one conformance table** (no third placement exists) | `auto (recommended, architect)` — `D-OG-16`, `R-DV-02.2` |

### 3.3 What the operator must authorise

Not choices: capabilitity changes, a risk acceptance and an environment action, which `agents/team_lead.md` governance reserves for the explicit approval of the primary thread.

| # | Authorisation | Why it is not the plan's to take | Recommended answer |
| --- | --- | --- | --- |
| `Q1` | **The spec writes and their order**: `T-OG-7a` folds `A1`–`A10`, `A14`, `A15` into `spec/orchestrator_gui.spec` **before** submission (`SS-SEQ-1`), `T-OG-7b` writes the authority after approval and moves the pin | Both are writes the request does not itself contain; `7b` also voids the ITSO verdict until re-issued at the new blob | Authorise both, in that order |
| `Q2` | **Token minting leaves the HTTP surface**: `POST /api/tokens` (`R-OG-5.5`) and `POST /api/hub/tokens` do not exist; the console `issue-token` verb gains the hub scope and the operator pastes the token into the mutating request | It removes a route the request names; `SEC-02` refuses any landing otherwise (rule 2, never overridden) | Accept the removal |
| `Q3` | **One recorded pull of the base image**, digest-pinned at CPython ≥ 3.14.7, with an owed scan record | `R-OG-4.1` says "builds offline from the vendored wheels"; nothing is vendored, and the digest does not resolve from the local store | Authorise the pull; `T-OG-5` records tag→digest and the scan is owed |
| `Q4` | **Risk acceptance**: under `-p 127.0.0.1:8080:8080` a co-resident container still reaches the read routes and the mutating routes (it cannot mint) | `SEC-01` is only partly closed by the publish model; 16 sibling containers were measured on this host | Accept with the reservation of `§7` (owner `itso`, reopen when the hub gains authentication) |

### 3.4 Required-role gaps and what they cost

| Gap | Owner | Cost | Impact |
| --- | --- | --- | --- |
| No machine-readable register for `R-OG-10.4`'s decisions-and-bypassed-findings rows | documentalist | `/api/hub/jobs` answers `unavailable`, never `[]` (`DOC-05`) | field lands as a placeholder with a named reopen condition |
| No hub client, no hub protocol in the tree (`grep -rn "paradous"` → 0) | operator, then architect | `§10` payload shapes are unverified against a consumer | `MD-4` auto row; `Q4` |
| No browser and no assistive technology on this host (`BLK-WEB-RENDER`) | product_designer | contrast, 200 % zoom, 320 px reflow, screen-reader traversal unprovable | rows declare `proxy` or `blocked (BLK-WEB-RENDER)`, never `measured` |
| No POSIX mode on this host (`0o600` → `S_IMODE 0o666`, and the store measures `777`/`Authenticated Users:(M)`) | tester, itso | `R-OG-8.9`'s custody half is container-scoped | `blocked (BLK-POSIX-MODE)`; `icacls` is the measurable half |
| No deliverable `SIGTERM` on this host (`TerminateProcess`; the handler never ran) | tester | `R-OG-4.4` is container-scoped | `blocked (BLK-SIGTERM)`, `build/check_sigterm.py` |
| No base image in the local store and no scanner on this host | developer, itso | `R-OG-4.1`'s build and `SEC-10`'s scan are owed | `blocked (BLK-DOCKER)` until `T-OG-5`; `Q3` |
| `agents/*.md` count is **11** against the authority's "ten role profiles" | documentalist | end-of-run documentation must say eleven | `DOC-08`, carried, not fixed here |

No role was unavailable in either wave.

---

## 4. Task order, ownership, dependencies, gates

Task order is revision v1's re-cut (`TL-01`), corrected by `AR-11`–`AR-13` and `DV-R-01`.

| Task | User outcome | Owner | Files owned | Depends on | Gate |
| --- | --- | --- | --- | --- | --- |
| **T-OG-0** interrogation carrier | an open OD or clarification question is persisted, numbered, marked `recommended`, visible in the console before any web route exists | developer | `orchestration/{state,__main__,backends}.py`, `tests/test_orchestration_questions.py`, `docs/tasks/og-w0.md` | approval | tester + itso (`AC-28`) |
| **T-OG-1** web shell, read path, lifecycle | open the page, see runs and the selected run's steps, pause the refresh, stop cleanly | developer | `orchestration/web/{__init__,server,routes,gate,store,html,shutdown,profiles}.py`, `web/assets/*`, `tests/test_static_scans.py`, `tests/support/gate_fixtures.py`, `tests/test_orchestration_web_{shell,read,gate}.py`, `docs/tasks/og-w1.md` | architect placement, `D-OG-13`, `D-OG-15`–`17` | tester + itso |
| **T-OG-2** transcript, rotation, MCP mirrors | read a step's transcript as the console prints it; a dry run writes nothing | developer | `orchestration/web/transcript.py`, `orchestration/mcp.py`, 2 test modules, note | T-OG-1 | tester + itso |
| **T-OG-3** tokens and refusals | a stop without a token refuses with a readable reason; with a console-minted one it stops | developer | `orchestration/web/tokens.py`, test module, note | T-OG-1, `T-OG-0` (scope minting) | tester + itso |
| **T-OG-4** OD panel, OD report, profile browser | ODs on the page with their recommended option; the follow-up report; the eleven roles | developer | `orchestration/web/{od}.py`, `tests/test_orchestration_web_{od,profiles}.py`, note; appends one `routes.py` row | T-OG-0, T-OG-1, `MD-6` | tester + documentalist + product_designer |
| **T-OG-5** image, healthcheck, publish assertion | `docker build` and `docker run` start a healthy container published on loopback only | developer | `spec/Dockerfile`, `.dockerignore`, `tests/test_orchestration_web_image.py`, `docs/tasks/og-image.md` | T-OG-1 (entry point), `Q3` | itso |
| **T-OG-6** hub REST API | the hub reads status, questions and jobs, and delivers one answer under its own token | developer | `orchestration/web/hub.py`, test module, note | T-OG-0, T-OG-3, `MD-4` | tester + itso |
| **T-OG-7a** request-side fold | the request stops contradicting itself and the gate can be issued | spec_specialist | `spec/orchestrator_gui.spec` | `Q1`, before submission | spec gate at the new blob |
| **T-OG-7b** authority write and re-pin | the authority stops excluding this component | spec_specialist | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py` | `Q1`, approval of `§5` | spec gate + ITSO re-verdict at the new blob |
| **T-OG-8** design registration | the console has a design record like every other surface | product_designer | `docs/design/orchestrator-gui.md`, `docs/design/as-built/orchestrator-gui.md`, `docs/design/demo/**`, `docs/design/component-inventory.md`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py` | **T-OG-1, T-OG-2, T-OG-4** | documentalist |

**Ownership is disjoint.** One writer per file; `routes.py` has one writer (T-OG-1) and T-OG-4/T-OG-6 add bodies only, never a path (a declared path whose module is absent answers `404`). `tests/test_static_scans.py` has **one** writer (T-OG-1) because `AR-11` moved the signal half into it. `spec/` has one writer (`T-OG-7a`/`7b`), `docs/design/` one (T-OG-8).

**Shortest path to something a person can run.** `T-OG-1` on a seeded temporary workspace, on an ephemeral port, one page: the operator sees real runs before any token exists (`DV-07`: measured in-process loopback HTTP answers 200 and leaves nothing behind).

---

## 5. The gate, and the amendment register

### 5.0 Sequencing ruling (`SS-SEQ-1`)

`AGENTS.md` "Planning" has no exception clause: blocking findings are folded "before the reviewed plan is submitted". The gate splits that obligation by cost, not by kind.

| | Request side — `spec/orchestrator_gui.spec` (`A1`–`A10`, `A14`, `A15`) | Authority side — `spec/acpgen_and_monitor.spec` (`A11`–`A13`) |
| --- | --- | --- |
| When | **Before submission**, one write, one gate pass | **May defer** to `T-OG-7b`, after approval |
| Blob effect | the request's own blob changes (`dd9fbb8e…`/261 → a new pair); no constant names it and `test_spec_blob_pin` stays green, so **no ITSO verdict is voided** | moves `5364a72a…`/3251, re-pins `tests/test_spec_blob_pin.py`, **voids the ITSO verdict** until re-issued at the new blob |

Both writes need the operator's authorisation (`Q1`). The gate **withholds** until the request-side fold lands; it cannot pass on text it has not seen.

### 5.1 Amendments — 15 from the gate, 5 carried from the security dimension

`A1`–`A15` are the gate's authoritative set (`§11.5` of the contributions). `A16`–`A20` are the ITSO's findings that carry normative text and need a gate-assigned number at the fold; the numbering here is provisional and marked as such.

| ID | Finding | What it changes | Lands |
| --- | --- | --- | --- |
| `A1` | `SS-01` | `R-OG-4.2`: default port `8080`, override only from `ORCHESTRATOR_GUI_PORT`, range-checked `1..65535` before the socket, no address from the environment | T-OG-1 |
| `A2` | `SS-02`, `SS-13`, `SEC-09` | new `R-OG-4.7`: state mounted **read-write** at `/state` `0700` as the only writable mount, `agents/` and `spec/` read-only, no credential, reads still `mode=ro` | T-OG-1…6 |
| `A3` | `SS-03` | `R-OG-6.2`: no browser-side answer surface; `R-OG-10.3` is the only answer route | T-OG-4/6 |
| `A4` | `SS-04`, `SEC-02` | `R-OG-8.1`: each mutating route requires its own phase-1 factor; no confirmation field ever mints or mutates alone | T-OG-3 |
| `A5` | `SS-05`, `SEC-04` | `R-OG-8.3`: redacted at write **and** at read on every route **including `raw=true`**; no response returns stored bytes unredacted | T-OG-2 |
| `A6` | `SS-06` | `R-OG-4.5`: keyboard criteria enumerated, full WCAG carried as `BLK-WEB-RENDER` owned by `product_designer` | T-OG-1 |
| `A7` | `SS-07` | new `R-OG-12.1`: each clause in exactly one increment row, with preview, test steps, expected result | all |
| `A8` | `SS-08` | new `R-OG-2.1`: one table stating, per authority `V7`–`V15`, superseded / adopted / unaffected | T-OG-7b |
| `A9` | `SS-15` | new `R-OG-13.1`: the authority reaches this component by a Part A pointer; this file keeps a `Component version` row and no `Version` row | T-OG-7b |
| `A10` | `SS-10`–`SS-12` | `R-OG-10.5` rewritten to **one `audit` table row** (fields, 8-hex prefix, one transaction with the answer and the token spend), `6.3` names the report path, `10.2` gives one object shape for an OD and a clarification question | T-OG-6 |
| `A11` | `MD-2`, `V15` | authority §20.2: `V7` and `V15` narrowed to `acpgen gui`; the single-socket rule becomes an allowlist naming `orchestration/web/server.py` and `shutdown.py`; the console's bind literal is the container's `0.0.0.0` | T-OG-7b |
| `A12` | `MD-2`, `V10`, `V11`, `V12` | authority §20.2: the `/api/` namespace with declared methods; one same-origin relative script; the page structure rules narrowed to `acpgen gui` | T-OG-7b |
| `A13` | `SS-15` | authority Part A: one pointer paragraph naming `spec/orchestrator_gui.spec` as this component's single live text, non-governing for `v2.3.0` until the operator rules | T-OG-7b |
| `A14` | `PR-08`, `AR-09`, `SEC-01`, `SEC-03` | new `R-OG-4.10`: in-container literal `0.0.0.0`, only publication `-p 127.0.0.1:8080:8080`, `Host` + `Origin` on the **published** authority on every mutating request | T-OG-1, T-OG-5 |
| `A15` | `PD-R-01`, §0 of the request | `R-OG-6.1`: the recommended option carries the visible text `recommended`; the OD panel is a non-interactive labelled region; nothing in it is focusable; no script moves focus into it | T-OG-4 |
| `A16` *(carried, `SEC-12`)* | store custody is unmeasured (`777`, `Authenticated Users:(M)`) | `R-OG-8.9` names properties and evidence, not a location: excluded from the index and the build context, measured as `0700`/`0600` in the container or as an ACL with no `Users`/`Authenticated Users`/`Everyone`/`Administrators` ACE, refusal to start otherwise, `blocked (BLK-POSIX-MODE)` when the host cannot produce it | T-OG-5, T-OG-1 |
| `A17` *(carried, `SEC-04`)* | the 9-name key set leaves `private_key`, `pwd`, `session_key` unmasked and is authority text (`R-A-03`) | widen the redaction key set to the 19 measured names in the authority (`R-A-03`), and state that inline prose is masked by pattern | T-OG-7b, T-OG-2 |
| `A18` *(carried, `SEC-10`)* | no scanned, pinned base image | `R-OG-4.1`: `FROM python:3.14.7-slim@sha256:<64 hex>`, never a moving tag; tag→digest resolution recorded in the task note; a scanned-digest record owed before the landing is accepted; `gzip` makes zlib reachable so its unfixed HIGH must be disproven | T-OG-5 |
| `A19` *(carried, `SEC-02`)* | a constant `confirm: true` is not a second factor | `R-OG-5.5` and `R-OG-10.3`: no route mints a token; tokens come only from the console `issue-token` verb (hub scope included) and are presented in the mutating request body | T-OG-3, T-OG-6 |
| `A20` *(carried, `SEC-13`)* | CSP alone does not stop injected operator text | new clause: operator- and agent-supplied strings reach the DOM only as text nodes; no `innerHTML`/`outerHTML`/`insertAdjacentHTML`/`document.write`/`eval`/`new Function`, asserted by a static scan; the CSP carries no `'unsafe-inline'`/`'unsafe-eval'` | T-OG-4, T-OG-1 |

Post-fold budget, stated so the gate can check it: **39 normative items** (34 + `R-OG-2.1`, `4.7`, `4.10`, `12.1`, `13.1`), rules without a `*Check:*` → 0, rules without a keyword → 0. `R-OG-7.3` is withdrawn, so the item count is net +5.

---

## 6. Acceptance checks

Thirty-one rows. `P` abbreviates `cd tests && ../.venv/Scripts/python.exe -B -m unittest`. ● runs on this host; ◆ is environment-gated and declared as a `build/` script (`D-OG-12`), pinned positively by a discovered test so a POSIX host reddens instead of passing silently.

| AC | Verifies | Command | Expected observed | Task |
| --- | --- | --- | --- | --- |
| AC-01 ● | two declared bind literals, published authority (`AR-06`, `AR-09`, `A14`) | `P test_orchestration_web_shell.BindTests test_orchestration_web_shell.HostAllowlistTests` | `HOST_ADDRESS == "127.0.0.1"`, `CONTAINER_BIND_ADDRESS == "0.0.0.0"` as AST literals, zero address reads from `environ`; host boot binds loopback, container boot binds `0.0.0.0`; `allow_reuse_address is False`; `ALLOWED_HOSTS == {"127.0.0.1:8080", "localhost:8080"}` derived from the **published** authority, unchanged under an ephemeral port; `Host: 0.0.0.0:8080` → 403, `Host: 127.0.0.1:8081` → 403; exactly one `-p 127.0.0.1:8080:8080` (`grep -cE '\-p +8080:8080'` → 0) | T-OG-1, T-OG-5 |
| AC-02 ● | `Host` allowlist (`V8`) | `P …web_shell.HostTests` | 403 for foreign, absent or wrong-port `Host`; 200 for both allowlisted names | T-OG-1 |
| AC-03 ● | page method surface (`V10` narrowed, `A12`) | `P …web_shell.MethodTests` | page paths: 405 **with** `Allow: HEAD, GET` (asserted exactly — a default handler answers 501); `/api/` paths: only their declared method; unknown → 404; no 3xx | T-OG-1 |
| AC-04 ● | response headers and the CSP constant (`V11`, `A12`, `SEC-13`) | `P test_orchestration_web_headers.HeaderTests` | the eight directives byte-for-byte on every page and every `/api/` response, no `'unsafe-inline'`, no `'unsafe-eval'`, one CSP literal in `gate.py`, no concatenation; plus `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`; no `Server`, no `X-Powered-By`; the divergence from `acpgen/gui.py` asserted by AST read of both constants, never an import | T-OG-1 |
| AC-05 ● | served page structure (`V12`, `R-OG-4.6`) | `P …web_shell.PageTests` | one `<h1>` equal to `<title>`, one `<main>`, one `<nav aria-label="Main">`, no `<form>`, no `<img>`, `https?://` count 0 | T-OG-1 |
| AC-06 ● | sanitized refusals (`V13`, `R-OG-8.4`) | `P …web_shell.RefusalBodyTests` | body matches `^Error: [^/]*$` (or `^[0-9]{3}$`); no `C:`, no state path, no traceback | T-OG-1 |
| AC-07 ● | shutdown leaves nothing (`V15`) | `P …web_shell.LifecycleTests` | serving thread dead, connect refused after `shutdown()`, `server_close()` called | T-OG-1 |
| AC-08 ● | the two import scans (`AR-01`, `AR-13`, `A11`) | `P test_static_scans` | per-root set equality: `orchestration` network imports `== {"orchestration/web/server.py"}`, `acpgen` unchanged `{"acpgen/gui.py"}`; signal users `∪` `os.kill` callers `== {"orchestration/control.py", "orchestration/web/shutdown.py"}`; probes pass **tuples** (a bare-string probe is a measured false green) | T-OG-1 |
| AC-09 ● | `R-OG-5.1` equals `runs list` | `P …web_read.RunsRouteTests` | row count and `(id, kind, intention, phase, created)` equal `views.runs_text` on a seeded store | T-OG-1 |
| AC-10 ● | `R-OG-5.2` equals `status` | `P …web_read.StatusRouteTests` | fields equal `views.status_lines(id, recover=False)` | T-OG-1 |
| AC-11 ● | `R-OG-5.3` equals `show` | `P …web_read.HistoryRouteTests` | attempt list equals `views.history_text` | T-OG-1 |
| AC-12 ● | `R-OG-5.4`, `A5` | `P …web_transcript.TranscriptRouteTests` | a sentinel planted **through the writer** is absent from `/transcript`, `?raw=1` and `?last=1`, `***REDACTED***` present in all three; a line appended by hand is masked on every route, proving read-time redaction; the constant is imported, never re-typed | T-OG-2 |
| AC-13 ● | `R-OG-5.7` dry run writes nothing | `P …web_transcript.RotateTests.test_dry_run_writes_nothing` | directory listing and every `.jsonl` sha256 identical before/after | T-OG-2 |
| AC-14 ● | `R-OG-5.8` mirrors only read tools (`D-OG-10`) | `P …web_mcp.MirrorTests` | slug→tool map total over the four read tools, naming no mutating one; `GET /api/mcp/orchestration_sandbox_create` → 404 | T-OG-2 |
| AC-15 ◆ | custody `0700`/`0600` or an ACL (`A16`) | `build/check_modes.py` + AST read of the write sites | `stat -c '%a'` → `700 600 600 700` in the container; on this host `icacls` shows no `Users`/`Authenticated Users` ACE, else the row reads `blocked (BLK-POSIX-MODE)`; `grep -c 'acp-orchestrator' .dockerignore` ≥ 1; pin: `test_orchestration_web_host…test_mode_zero_is_not_measurable_here` | T-OG-2, T-OG-5 |
| AC-16 ● | `R-OG-5.5` becomes a console verb (`A19`) | `P …web_tokens.MintAbsenceTests` + console test | `issue-token --scope` prints the token once and stores only its sha256; `POST /api/tokens` and `POST /api/hub/tokens` are **absent** (404 exactly); no GET body matches `[0-9a-f]{64}` | T-OG-3 |
| AC-17 ● | `R-OG-5.6` refusals then success | `P …web_tokens.ActionTests` | absent / expired / reused token → 403; fresh console-minted token → 200 and the run state changes | T-OG-3 |
| AC-18 ● | two-phase + same-origin (`A4`, `A14`, `SEC-03`) | `P …web_tokens.TwoPhaseTests`, `…web_shell.OriginTests` | `confirm: true` alone never mutates; `Host` and `Origin` must both be present and equal to the published authority, else 403; no prefix matching | T-OG-3 |
| AC-19 ● | `R-OG-6.1`, `A15`, `OG-PD-1` | `P …web_od.PanelTests` | exactly the `recommended` option carries the word **in the served HTML**; ordinals 1..N; no `tabindex`, no `.focus()`, no `<button>` inside the region; not cited as contrast or focus evidence | T-OG-4 |
| AC-20 ● | `R-OG-6.2`, `R-OG-10.6` | `P …web_od.RouteTableTests` | mutating set equals `{POST /api/runs/{id}/{stop,resume,retry}, POST /api/transcripts/rotate, POST /api/hub/questions/{id}/answer}`; no OD-answer route outside the hub path; no minting route | T-OG-4 |
| AC-21 ● | `R-OG-7.1`, `7.2`, `7.4` | `P …web_profiles` | id set equals `sorted(f[:-3] for f in os.listdir("agents") if f.endswith(".md"))` (**11**), the stem↔filename mapping recorded in the note; body equals the file bytes; `operator_delegate` renders `no gated dimension (not listed in the gatekeeping table)` as text; a perturbed pin prints `pin: moved (re-pin required)` | T-OG-4 |
| AC-22 ● | `R-OG-9.1`, `9.2` | `P …web_exit` | a refused mutation writes exactly one WARNING line; no state mount → one `^Error: [^/]*$` line and exit 1 | T-OG-1 |
| AC-23 ◆ | `R-OG-4.4` SIGTERM | `build/check_sigterm.py` | handler installed before `serve_forever`, exit 0 in a container; `blocked (BLK-SIGTERM)` here; pin on the measured non-deliverability | T-OG-1 |
| AC-24 ◆ | `R-OG-4.1`, `4.3`, `A18` | `build/check_image.py`, `P test_orchestration_web_image` | `FROM python:3.14.7-slim@sha256:<64 hex>` exactly once; non-root `USER`; `EXPOSE 8080`; `HEALTHCHECK`; no `pip install`; no secret-named `ENV`; `docker inspect` `PortBindings` → `{"8080/tcp":[{"HostIp":"127.0.0.1","HostPort":"8080"}]}`, `NetworkMode` default; tag→digest recorded; build and scan `blocked (BLK-DOCKER)` here | T-OG-5 |
| AC-25 ● | `R-OG-10.1`–`10.5`, `D-OG-14` | `P …web_hub` | counts equal the console verbs; after one answer `SELECT count(*) FROM audit` → 1 **and** `tokens.used = 1`, committed together; `length(token_prefix) <= 8`; `run_ref` unchanged after `drop_run`; `find /state -name '*audit*'` empty; a submitted sentinel appears in no column | T-OG-6 |
| AC-26 ● | `R-OG-4.5`, `OG-PD-3` | `P test_design_checklist test_design_asbuilt` + one line per `OG-PD-3` table row | the pair stays green; no row moves to `measured` for a rendered subject; existing console `measured` rows preserved and re-derived to name this surface as `proxy` or `blocked`; no `met`/`pass`/`conforms` in a re-derived row | T-OG-4, T-OG-8 |
| AC-27 ● | `D-OG-05`, `D-OG-06`, `DBA-R-08` | `P …web_read.ReadOnlyTests` | `mode=ro` read succeeds alongside a writer; a write raises `attempt to write a readonly database`; a store at `user_version` not in `{0 on a (0,0) store, 1}` answers 503 generic and the file's sha256 is unchanged; a `(0,0)` store is migrated to 1 by the console and then serves 200 | T-OG-1, T-OG-0 |
| AC-28 ● | `R-OG-6.0`, `DBA-03`, `DBA-R-08`, `DBA-R-09` | `P test_orchestration_questions` | a seeded OD persists as one `interrogations` row with contiguous `n` 1..N and exactly one `recommended: true`; a clarification uses the same shape; `grep -c recommended orchestration/*.py` > 0; `PRAGMA user_version` → 1; `EXPLAIN QUERY PLAN` of `state.history()` names `attempts_step` and not `SCAN attempts`; a forced `user_version = 2` is refused by both paths | T-OG-0 |
| AC-29 ● | no hub affordance, three page views (`R-OG-6.2`, `V12`) | `P …web_shell.PageAssetScanTests` | for `/`, `/profiles`, `/od-report`: the AC-05 structure holds on each, and the assets and all three documents carry **zero** occurrences of `/api/hub` | T-OG-1, T-OG-4 |
| AC-30 ● | text-nodes only (`A20`, `OG-PD-1`) | `P …web_od.OdTextNodeTests …web_od.PayloadTests` | 0 hits for `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, `new Function` in `assets/*`; a seeded OD whose text is `<img src=x onerror=alert(1)>` is served escaped | T-OG-4 |
| AC-31 ● | no minting route (`A19`, `R-OG-10.6`) | `P …web_tokens.RouteTableTests …web_tokens.MintAbsenceTests` | the dumped route table contains no token-returning route; a `POST` to either minting path answers **404 exactly**, not 405 | T-OG-3 |

**Planted controls** (one per row, the tester's, kept verbatim in the contributions file). A bind to `0.0.0.0` on the host entry point reddens AC-01; deriving `ALLOWED_HOSTS` from the bound address instead of the published authority reddens AC-01; a missing `Host` reddens AC-02; deleting the 405 branch must be asserted `501 ≠ 405`; a dropped CSP directive or a per-response concatenation reddens AC-04; an injected `https://` reddens AC-05 and an `<a href="/api/hub/questions">` reddens AC-29; `WorkflowError(str(path))` reddens AC-06; a skipped `server_close()` reddens AC-07; a **bare-string** import probe is a measured false green and the control asserts the tuple form; two `recommended` markers redden AC-28; dropping the `attempts_step` index reverts the plan to `SCAN attempts` and reddens AC-28; re-adding `POST /api/tokens` reddens AC-31; `innerHTML` for `textContent` reddens AC-30; a raw value appended to the audit row reddens AC-25.

**Verification protocol.** The tester and the ITSO verify the **same synchronized commit** (task branch after merging `origin/<default>`), each in an independent session, recording `git rev-parse HEAD`, both blobs (`sha256` + `wc -l`), the full-suite count and duration, and the design pair. A moving worktree cannot be verified: `git status --porcelain` must be empty of the task's paths at the recorded SHA — a concurrent writer held `CHANGELOG.md` and `docs/plans/acpgen-v2.3.0-release-*.md` throughout this pass. Re-verification is triggered by a spec blob change, a new skip, a route-table change, the design landing, or a change to `tests/support/staticscan.py`.

---

## 7. Risks carried openly

| Severity | Risk | Mitigation in this plan |
| --- | --- | --- |
| High | `Q1` unanswered: the request keeps five self-contradictions and the gate cannot pass | `§5.0`; `T-OG-7a` is the first landing; no code task starts before the gate is issued |
| High | `Q2` unaccepted: any landing carries a constant `confirm: true` as its only phase-one factor | `A19`, `AC-16`, `AC-31`; the minting routes are absent from the route table |
| High | Co-resident containers reach the read routes and the mutating routes under `-p 127.0.0.1` (`SEC-01`, 16 siblings measured); they can no longer mint | `Q4` risk acceptance; `A14`; reservation owner `itso`, reopen when the hub gains authentication or the host runs untrusted containers |
| High | `T-OG-0` is the only task whose failure voids four routes and the hub scope, writes on a live 7-table store with no migration mechanism, and edits the blocking TTY prompt | `DBA-R-08`'s both-paths ruling (`(0,0)` migrates, anything else refuses), `AC-28`, `AC-27`; the prompt writer is one function with a test that fails rather than hangs |
| Medium | The 9-name redaction key set leaves `private_key`, `pwd`, `session_key` in clear, and it is authority text | `A17` widens `R-A-03`; `D-OG-07` keeps one implementation so a fix lands once |
| Medium | A 1 s poller against a `delete`-journal store stalls a writer ~5.5 s if a read transaction is held | `D-OG-04`: one statement per read, never a cursor across a response |
| Medium | Rotation loses appended records (measured 5 of 355) | `DBA-05`: archive exactly the measured byte range; the GUI never rotates while a run writes |
| Medium | The `state.sqlite3` measures `777` with an `Authenticated Users:(M)` ACE on this host | `A16`, `AC-15`; the container refuses to start on a path it cannot measure; `blocked (BLK-POSIX-MODE)` otherwise |
| Medium | The skip pin is a set equality on 11 ids | `D-OG-12`: gated checks are `build/` scripts, positively pinned |
| Low | `orchestration/` is outside `pyproject`'s include, so the wheel cannot carry the console | declared debt; the image copies the tree, and the gate is duplicated by rule (`D-OG-16`) with a payback trigger: a third HTTP surface, or a change to `test_static_scans.py:104` or the packaging include |

---

## 8. Previews

| Task | Preview artifact | Location | Test steps → expected |
| --- | --- | --- | --- |
| T-OG-0 | seeded workspace with one open OD and one clarification | `build/previews/og-w0/` | `python -m orchestration status <run>` shows the pending question → the seeded OD prints its options with the recommended one marked |
| T-OG-1 | seeded workspace + `run-local.sh` on an ephemeral port | `build/previews/og-w1/` | open the page, compare with `python -m orchestration list` → same run ids and phases; Tab reaches "Pause refresh", Enter stops the polling |
| T-OG-2 | planted transcript `planted.jsonl` | `build/previews/og-w2/` | open the transcript, then `?raw=1` → `***REDACTED***` in both, the sentinel in neither |
| T-OG-3 | console mint → `stop.sh` with and without the token | `build/previews/og-w3/` | POST without a token → 403 with a pointer; with a fresh console token → 200 and the run stops; a replay → 403 |
| T-OG-4 | seeded interrogation + the three views | `build/previews/og-w4/` | the panel marks exactly the recommended option; no control answers it; `/profiles` lists eleven ids, one with no gated dimension |
| T-OG-5 | `docker build` log + healthcheck transcript + `docker inspect` mounts | `build/previews/og-w5/` | `docker run`, healthcheck turns healthy on the loopback publication, `docker stop` exits 0; `/state` is the only `RW` mount |
| T-OG-6 | seeded hub session | `build/previews/og-w6/` | `GET /api/hub/questions` lists the OD; the answer route refuses a reused token; one `audit` row appears with the answer |
| T-OG-7a/7b | the two folded blobs and the re-run gate output | `build/previews/og-w7/` | the gate's verdict at the new request blob; the authority pair and `PINNED_COMMIT` in one commit |
| T-OG-8 | the design pair output and the two demo captures | `build/previews/og-w8/` | `test_design_checklist test_design_asbuilt` green with the surface marker at 6 in the same diff |

Preview artifacts stay out of the tree's contract surface: `build/` is ignored, and each preview names its commit, command and expected result in its task note.

---

## 9. Documentation plan

One note per task (`docs/tasks/og-w0.md`, `og-w1.md`, `og-w2.md`, `og-w3.md`, `og-w4.md`, `og-image.md`, `og-w6.md`, `og-w7.md`, `og-w8.md`, plus `docs/tasks/orchestrator-gui.md`), writer never reviewer, skeleton: user-visible change, how to try it, conformance register (one row per claimed `R-OG` id, each a command with its observed value or `blocked (<CODE>)`), verification evidence, documentation pointers moved, changelog as landed, decisions and bypassed findings, authority pin record, known limitations, what the note does not claim.

- `docs/README.md`: rewrite the `spec/orchestrator_gui.spec` row (line 12, today "local GUI") and add one design-deliverables row after the command-line monitoring row.
- `docs/monitoring.md`: a new `## Web console` section after `## Local desktop GUI (L5)` (ends line 191), settling that line's "The console keeps no web interface of its own" (`DOC-02`).
- `docs/orchestration.md`: a new section between the monitoring GUI section and the long-run section; `README.md` lines 204-207 gain the component's row.
- `CHANGELOG.md`: bullets at the top of each **existing** first `### Added` / `### Changed` / `### Security` block under `## [Unreleased]`, each reading `(source: spec/orchestrator_gui.spec, component v1.2, non-governing for v2.3.0 pending the operator's ruling)`.
- Register and OD report: the written carriers only — `runs.request` and the closure note's per-landing table — and one append-only `## 7` table per task note; the OD follow-up report at `docs/tasks/<run>-od-report.md` (`§11`), one row per OD, headed "Determine before next run".
- End of run: the Documentalist adds the Part A section (ACP flow, the **eleven** profiles, the console verbs, the Part C pointer, this component's pointer), re-pins, and records that the ITSO verdict is owed at the new blob. No `docs/releases/v1.2.md`: the release reader answers `v2.3.0`, and component versions are independent.

---

## 10. Seats: contribution, no impact, or gap

Wave order of the plan step: analyst, spec_specialist, architect, itso → dba, developer, product_designer → tester, documentalist. Wave order of this review: team_lead, architect, itso, product_designer → dba, spec_specialist → tester, developer. Every seat delivered in both waves.

| Role | Plan-step input | Review input | Verdict |
| --- | --- | --- | --- |
| Project Lead (`team_lead`) | `TL-01`–`TL-08`, the re-cut, three decisions | `PR-01`–`PR-11`: rule 6 on all seven decisions, five authorisations, four contradictions, the `AGENTS.md` "Planning" audit per task | Re-cut accepted; `§3.2`/`§3.3` are its rulings; three of its own recommended options corrected before posing |
| Functional Analyst (`analyst`) | `AN-01`–`AN-10` | re-used; `AN-01`/`AN-03`/`AN-04`/`AN-05` drive `D-OG-13` and `T-OG-0` | Material; `AN-02` closed by `A14` |
| Architect (`architect`) | `AR-01`–`AR-08`, route table, placement | `AR-09` publish model, `AR-10` gate duplication, `AR-11`–`AR-13` ownership, `AR-15` mount (revising `AR-02`), `AR-16` CSP and `R-OG-4.6` | Binding; `AR-02` withdrawn by its author on the DBA's transaction requirement |
| Spec Specialist (`spec_specialist`) | gate audit `SS-01`–`SS-15`, `A1`–`A10` | `SS-SEQ-1` split fold, the corrected `A1`–`A15` set, the budget re-measurement (30 of 33 checks name no pasteable command) | **Gate WITHHELD**; `§5` is its register |
| DBA/DWH Specialist (`dba_dwh_specialist`) | `DBA-01`–`DBA-07` | `DBA-R-06` audit carrier, `DBA-R-07` mount and read path, `DBA-R-08` schema version, `DBA-R-09` index ownership, `DBA-R-10` no-impact finding | **No DWH/Oracle impact**, re-issued with its lapse condition |
| ITSO (`itso`) | `SEC-02`–`SEC-07`, withheld verdict | advisory consultation completed (no CPython, SQLite or base-image KEV entry in the Sept-2026 additions; CPython ≥ 3.14.7 required), `SEC-08` audit framework, `SEC-09` mount conflict, `SEC-10` image digest, `SEC-12` custody, `SEC-13` text nodes | **Verdict WITHHELD**; six findings refuse a landing on the current text |
| Developer (`developer`) | `DV-01`–`DV-08` | `DV-R-01` ownership corrections, `R-DV-02.2` gate rule, `R-DV-04.2` base image, minting-route impact (`DV-R-04`), effort ≈ 9.25 days, riskiest task `T-OG-0` | Feasibility accepted with the corrected rules |
| Tester (`tester`) | `AC-01`–`AC-27` | AC-01/04/16/25 rewritten, AC-28–AC-31 added, `build/` script paths and positive pins named | Matrix adopted (31 rows); protocol unchanged |
| Documentalist (`documentalist`) | `DOC-01`–`DOC-08` | re-used; `DOC-05` and `DOC-07` shape `AC-21` and `D-OG-20` | Adopted; end-of-run "eleven profiles" still carried |
| Product Designer (`product_designer`) | `PD-01`–`PD-06` | scope-match check per item (two in-scope consequences missed, `PD-R-04`/`PD-R-05`), `OG-PD-4` restated, AC-26 over-claim corrected | **Design impact: material**, no item outside the request's scope; envelope claim re-cut |

---

## 11. OD follow-up report — determine before next run

Compiled by the Project Lead for the `spec_specialist`; the answers are the determining rule or the authorisation, not a preference. `§11` of the contributions file carries the wording.

| OD | Question | Answer | Determining rule or role | Clauses modified |
| --- | --- | --- | --- | --- |
| OD-1 | Which mount may write (`MD-1`) | One writable `/state`, `0700`; `agents/` and `spec/` read-only; reads still `mode=ro` | `auto (recommended, architect)` — `AR-15`, `DBA-R-04`, `SEC-07` | `R-OG-4.3`, `4.7`, `8.9` |
| OD-2 | The authority excludes this component (`MD-2`) | Amend §20.2 `V7`/`V10`/`V11`/`V12`/`V15` and add the Part A pointer | `auto (recommended, spec_specialist)` | authority §20.2, Part A |
| OD-3 | The OD and hub data does not exist (`MD-3`) | `T-OG-0` first: three tables, `user_version = 1`, the index, a prompt writer | `auto (recommended, analyst + dba)` | `R-OG-6.0`, `10.2`, `10.4` |
| OD-4 | The hub has no identity and no path (`MD-4`) | Same host, token out of band from the console verb, answer route last | `auto (recommended, itso)` | `R-OG-10.3` |
| OD-5 | The base image cannot be built offline (`MD-5`) | Digest-pinned `python:3.14.7-slim@sha256:7bf6c311…`, one recorded pull, scan owed | `auto (recommended, developer)` | `R-OG-4.1` |
| OD-6 | The browser writes a profile (`MD-6`) | `R-OG-7.3` withdrawn; the profile view is GET-only | `auto (recommended, itso)` — rule 2 | `R-OG-7.3` (removed), `7.5` (added) |
| OD-7 | The request gate cannot be imported (`MD-7`) | Two definitions, one conformance fixture table | `auto (recommended, architect)` | `R-OG-14.1`, `R-DV-02.2` |
| `Q1` | The spec writes and their order | **Awaiting the operator** | governance: a write the request does not contain | `A1`–`A15`, `T-OG-7a`/`7b` |
| `Q2` | Token minting leaves the HTTP surface | **Awaiting the operator** | `SEC-02`, rule 2 | `R-OG-5.5`, `10.3`, `A19` |
| `Q3` | One recorded pull of the base image | **Awaiting the operator** | `SEC-10`, `R-DV-04.2` | `R-OG-4.1`, `A18` |
| `Q4` | Risk acceptance: co-resident container read exposure | **Awaiting the operator** | `SEC-01`, rule 2's exception path | `R-OG-4.10`, `A14` |

---

## 12. What this plan does not claim

- It does not claim the request is implementable as written: five clauses contradict each other and `§5` is the repair list, withheld by the gate until `T-OG-7a` lands.
- It does not claim any container result: no image was built, pulled or run in either pass, and `R-OG-4.1`, `4.3`, `4.4` and `SEC-10`'s scan stay text-level until `T-OG-5`.
- It does not claim accessibility beyond structure: contrast, zoom, reflow and screen-reader traversal stay `blocked (BLK-WEB-RENDER)`.
- It does not claim the hub is secure by construction: it has no identity in the tree and its exposure is a risk acceptance, not a control (`Q4`).
- It does not claim a verdict at a new blob: neither spec was written by this step, and the ITSO must re-issue at whatever blob `T-OG-7b` produces.
- It does not claim the seven former decisions were answered by the operator: they were resolved by rule, and `§11` records each with its determining rule.
