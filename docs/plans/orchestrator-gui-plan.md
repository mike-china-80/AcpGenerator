# Proposed plan — orchestrator GUI web console, component v1.2 (revision v1)

| Key | Value |
| --- | --- |
| Status | **Revision v1, produced by the plan step (2026-12-06), prepared read-only.** Ten seats contributed (`§7`). Submitted for plan review and operator approval; the console owns approval and the step transition. **Seven material decisions are open to the operator** (`§4.2`); everything else is a settled decision or a Project Lead ruling. |
| Request | [`spec/orchestrator_gui.spec`](../spec/orchestrator_gui.spec) — 261 lines, `sha256` `dd9fbb8e15cc80a2a1b4c1d0946be361d2fa5a2a82a6e19b999fc1c4b8ec4388`, committed at `d0341de`, `Component version v1.2`, no `Version` row. Its reference [`spec/monitoring.spec`](../spec/monitoring.spec) is `8140ed22…c18ac` / 127 lines, unchanged by this work. |
| Base | `d0341debfecd679111bae4ccd098380f660046d2`, equal to `origin/task/acpgen-v2.3.0` (`git rev-parse` of both names returns one object; `git rev-list --left-right --count` → `0 0`). Every increment branch is cut from it by full SHA. |
| Tree submitted from | `d0341de`, branch `task/acpgen-v2.3.0`. This step wrote only `docs/plans/orchestrator-gui-plan.md`, `docs/plans/orchestrator-gui-contributions.md` and one `CHANGELOG` bullet. A concurrent writer is editing `docs/plans/achat-web-cli-*.md` in the same worktree (`T-08`); those paths are not mine and are not staged. |
| Authority blob | `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines, on disk and at `d0341de`. `tests/test_spec_blob_pin.py` pins the same pair (`:82-84`) and runs **green**: `Ran 26 tests … OK`. |
| Gate | **WITHHELD** by the `spec_specialist` (`§6`). 34 normative items, 49 RFC 2119 keywords, 33 `*Check:*` lines, 16 of which name no runnable command. Ten amendments (`A1`–`A10`) plus three authority clauses (`A11`–`A13`) must be folded **after** approval and **before** implementation reads them as requirements. |
| Contributions | [`orchestrator-gui-contributions.md`](orchestrator-gui-contributions.md) — the ten contributions of this pass, every rule body and every `*Check:*`. |
| Mode | read-only. No `spec/`, `orchestration/`, `acpgen/`, `tests/`, `docs/design/` or `pyproject.toml` byte was written. |
| Language | Generated content is English (`AGENTS.md`, "Language"). The conversation with the operator stays French. |

---

## 0. What this plan is, and what it is not

This is the plan step's record for a component that does not exist yet: `grep -rn "http.server|BaseHTTPRequestHandler|wsgiref" orchestration/*.py` → no match, `ls orchestration/web` → no such directory, `git ls-files | grep -ciE 'dockerfile|compose|\.dockerignore'` → `0`. The tree is green (1419 tests, 11 skipped, `OK`), and this work reddens nothing until it lands, because everything it asks for is additive.

The plan is **not** an approval. Two gates stand in front of implementation and the plan does not pretend otherwise:

1. **The spec gate is WITHHELD.** `spec/orchestrator_gui.spec` v1.2 contradicts itself in five places a developer cannot resolve by reading harder (`§6`, `SS-01`…`SS-07`). The amendments are written and ready; folding them is a post-approval landing owned by `spec_specialist`, and the ITSO verdict must be re-issued at the new blob.
2. **The console's own surface is normatively occupied.** Authority `spec/acpgen_and_monitor.spec` §20.2 ("Loopback GUI control set (V7-V15)", line 2936) governs `acpgen gui` with the literal claim that **`acpgen/gui.py` is the single module that may import `http.server`, `socket`, `socketserver` or `ssl`**, that its only routes are `GET /` and `GET /about` with **"no static files … no form target"** (§20.2 V10), and that its pages carry **no `<script>`** (V12). A second loopback server with JSON routes and a same-origin script is therefore not merely unmentioned in the authority — it is **excluded** by it (`A11`–`A13`, `MD-2`).

Everything measured below was measured by a named seat at `d0341de` on win64 CPython 3.14.7 unless the row says otherwise; the full command of each row is in the contributions file.

---

## 1. Measured baseline

| Measurement | Command | Value |
| --- | --- | --- |
| Base identity | `git rev-parse HEAD origin/task/acpgen-v2.3.0`; `git rev-list --left-right --count …` | one object, `d0341de…`; `0 0` |
| Blobs | `sha256sum spec/*.spec; wc -l spec/*.spec` | authority `5364a72a…`/3251; monitoring `8140ed22…`/127; request `dd9fbb8e…`/261; `achat-web-cli` `64d175dc…`/186 |
| Pin | `… -m unittest tests.test_spec_blob_pin` | `Ran 26` **OK** — the authority pin is current, so the re-pin procedure is **not** triggered by this step |
| Full suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | **1419 tests, OK, 11 skipped**; 58.4 s (developer) and 70.4 s (tester) — duration is host-dependent |
| Design pair | `… -m unittest test_design_checklist test_design_asbuilt` | `Ran 54` **OK**; 5 `surface:` markers, 7 `as-built:` markers, 17 `EXPECTED_FILES`, 16 `COMPONENT_NAMES`, 56 checklist rows |
| Web surface today | `grep -rn "http.server\|BaseHTTPRequestHandler" orchestration/*.py`; `find . -name "Dockerfile*" -not -path "./.venv/*"` | **no match**; **0 files** |
| Normative budget of the request | `grep -cE '^- R-OG-[0-9]+\.[0-9]+ ' …`; keyword regex; `grep -cF '*Check:*' …` | items **34**, keywords **49**, `*Check:*` **33**, checks with no runnable command **16** |
| Console verbs to mirror | `grep -n "add_parser\|add_argument" orchestration/__main__.py` | create/start/status(`--watch`)/show/transcript(`--raw`,`--last`,`--follow`)/`issue-token`(`--ttl`)/`rotate-transcripts`(`--dry-run`,`--max-bytes`)/sandbox/deliver/gui/mcp |
| State schema | `PRAGMA` on `.acp-orchestrator/state.sqlite3` | 7 tables (`runs, steps, attempts, agents, tokens, sandboxes, run_env`); `user_version` **0**; `journal_mode` **delete**; `tokens.id` = sha256 hex; dir `0700`, file `0600` |
| Read-only store | `sqlite3.connect("file:…?mode=ro")` then DDL | opens on a **migrated** file; one missing table → `OperationalError: attempt to write a readonly database` |
| Live polling | two connections, `journal_mode` delete | reader 0.2 ms during an uncommitted write; a reader holding a transaction stalls the writer **5533 ms** then `database is locked`; 4 polls at 1 Hz vs 10 100 writes → **0 errors** |
| Rotation race | rotate a 5.75 MB file under a concurrent appender | **5 of 355** appended records lost; `dry_run` byte-identical |
| Questions today | `grep -rn "question" orchestration/*.py` | `ask_operator` reads a **TTY** (`__main__.py:299`); `backends.outcome_questions:126` parses an in-turn `OUTCOME`; nothing is persisted, no `recommended` marker (`grep -c recommended orchestration/*.py` → **0**) |
| Redaction | `transcripts.SECRET_KEYS` vs `achat/monitoring` redact | **9** names vs 19; `private_key`, `pwd`, `session_key` pass **unmasked** in the console module; inline prose secrets pass in both |
| Scans | `… -m unittest test_static_scans` | `Ran 12` **OK**; network imports under `orchestration/` must be **empty**, signal imports exactly `{orchestration/control.py}`, and `orchestration` never imports `acpgen` (`:104`) |
| Skip pin | `tests/test_orchestration_transcripts.py:742-771` | `SKIPPED_TESTS` **11** ids, `DECLARED_SKIP_COUNT = 11`, asserted by **set equality at load time** |
| Packaging | `pyproject.toml`; `build/wheels`; `requirements.lock` | include `acpgen*`, `achat*` (no wheel contains `orchestration/`); `build/wheels` holds one 16 K `acpgen` wheel; lock is the **win64/3.14.7** resolution |
| Docker | `docker --version`; `docker images` | **29.9.3**; `python:3.11-slim`, `3.12-slim`, `3.12-alpine`, `3.12-bookworm` — **no `python:3.14-slim`** |
| Profiles | `ls agents/*.md \| wc -l`; gatekeeping table | **11** files vs **10** table rows (`operator_delegate` has no gatekeeping row) |
| Authority cross-check | `grep -n "V7-V15" spec/acpgen_and_monitor.spec` | §20.2 at **2936**; V15 single-socket-module rule; V10 GET-only; V12 no `<script>`; §20.3 `BLK-WEB-RENDER` (owner `product_designer`) |
| Release answer | `orchestration.delivery.spec_release('.')`; `ls docs/releases` | `v2.3.0`; `v2.3.0.md` exists, **no `v1.2.md`** |

---

## 2. Scope

### 2.1 In scope

- The monitoring feature set, read over HTTP: runs list, run status, step history, redacted transcript with `raw`/`last`, read-only MCP mirrors (`R-OG-5.1`–`5.4`, `5.8`).
- Two-phase tokens and the mutating verbs (`R-OG-5.5`, `5.6`, `R-OG-8.1`, `8.5`), transcript rotation with a dry run (`R-OG-5.7`).
- The ACP flow page: runs, per-step status, phase, display-only OD panel (`R-OG-6.1`, `6.2`), the OD follow-up report (`R-OG-6.3`).
- The profile browser over `agents/*.md`, read-only (`R-OG-7.1`, `7.2`) and the pin banner (`R-OG-7.4`).
- The container: image, non-root user, healthcheck, SIGTERM, exit codes, logs (`R-OG-4.1`, `4.4`, `R-OG-9`).
- The hub REST API — status, questions, jobs, audit log (`R-OG-10.1`, `10.2`, `10.4`, `10.5`, `10.6`) — and its answer route only after `MD-1`/`MD-3`/`MD-4` are ruled (`R-OG-10.3`).

### 2.2 Out of scope, stated so a review can hold the line

- Running, approving, retrying or resuming a **step** from the browser. Steps run in the console; the UI shows them.
- Answering an OD **from the browser session** (`R-OG-6.2`, `SS-03`). The only answer route is the hub one, under a hub token minted out of band (`AN-04`).
- Any write under `spec/` (`R-OG-7.4`), and — on the ITSO's ruling — any write under `agents/` either (`SEC-06`, `MD-6`).
- Any process signal or kill (`R-OG-8.2`; `orchestration/control.py` stays the single signal user).
- Any Oracle connection, RDV object, `CDC_view` read or `acpgen` pipeline artifact. Measured: `grep -rciE "oracle|oracledb|rdv|cdc_view" orchestration/*.py` → no nonzero line, and `test_static_scans.py:104` forbids `orchestration` importing `acpgen` at all.
- Payment, cart, any live commerce action (reserved by `spec/achat-web-cli.spec`).

### 2.3 How a user notices a boundary violation

| Boundary | What a person sees if it is crossed |
| --- | --- |
| No OD answering in the browser | a control, or a hub URL reachable from the page, that records an answer without a token minted outside the browser |
| No step execution | a button that starts, approves or retries a step |
| No `spec/`/`agents/` write | a profile or pin that changed after a page interaction, with no task branch and no commit |
| No kill | any page action that ends a process, or a `kill`/`terminate` call in the web module |
| No database | any credential field, any connection string in the image or the volume |

---

## 3. Task order, ownership, dependencies, gates

The order below **re-cuts** the request's §12 (`TL-01`). The reasons are measured, not aesthetic: `OG-W1` as written bundles the image, the HTTP layer and the read path, so nothing is tryable until three undecided items are settled; `OG-W2` carries `R-OG-5.7`, which `R-OG-8.1` itself classifies as mutating, in a read increment; `OG-W5` (logs, exit codes, healthcheck) is a property of the first server's process, not an increment; and `OG-W1`/`OG-W5`/`OG-W3`/`OG-W2` each double-claim clauses (`SS-07`). A new leading task, `T-OG-0`, carries the data source that four clauses assume and no code provides (`AN-03`, `AN-05`, `SS-11`, `SS-12`, `DBA-03`).

| Task | User outcome | Owner | Files owned | Depends on | Lands | Gate |
| --- | --- | --- | --- | --- | --- | --- |
| **T-OG-0** interrogation carrier (console side) | an open OD or clarification question is persisted, numbered, and marked `recommended` — visible in the console before any web route exists | developer | `orchestration/state.py` (new tables + `consume_hub_token`), `orchestration/__main__.py` (writer at the operator prompt), `orchestration/backends.py`, `tests/test_orchestration_questions.py` | `MD-3` | data source for `6.1`, `6.3`, `10.2`, `10.3`, `10.4`; `DBA-03`, `DBA-04`, `DBA-R-02` | tester + itso |
| **T-OG-1** loopback web shell | open the page, see the runs and the selected run's steps, refreshed and pauseable | developer | `orchestration/web/{__init__,server,gate,read}.py`, `orchestration/web/assets/{index.html,app.js,app.css}`, `tests/test_orchestration_web_shell.py`, `tests/test_orchestration_web_read.py`, `tests/test_static_scans.py` (two set equalities) | architect placement (`AR-01`), `MD-1`, `MD-7` | `4.2`, `4.6`, `5.1`, `5.2`, `5.3`, `R-OG-9.1` (INFO/WARNING), `AR-01`, `AR-04`, `AR-06`, `AR-07`, `DV-01`, `DV-05`, `SEC-07`, `DBA-01`, `DBA-02`, `DBA-07`, `PD-02`, `PD-03` | tester + itso |
| **T-OG-2** transcripts, rotation, MCP mirrors | read a step's transcript as the console prints it; a dry run writes nothing | developer | `orchestration/web/transcripts.py`, `orchestration/mcp.py` (public `read_tool`), `tests/test_orchestration_web_transcript.py`, `tests/test_orchestration_web_mcp.py` | T-OG-1 | `5.4`, `5.7`, `5.8`, `4.6`; `AR-03`, `AR-08`, `DBA-05`, `SEC-04`, `SEC-08`, `SS-05` | tester + itso |
| **T-OG-3** two-phase tokens and refusals | a stop without a token refuses with a readable reason; with one it stops | developer | `orchestration/web/tokens.py`, `tests/test_orchestration_web_tokens.py` | T-OG-1, `MD-1` | `5.5`, `5.6`, `8.1`–`8.5`; `SEC-02`, `SEC-03`, `SS-04`, `DOC-02` | tester + itso |
| **T-OG-4** OD panel, OD report, profile browser | ODs on the page with their recommended option; the follow-up report; the eleven roles | developer | `orchestration/web/od.py`, `orchestration/web/profiles.py`, `tests/test_orchestration_web_od.py`, `tests/test_orchestration_web_profiles.py` | T-OG-0, T-OG-1, `MD-6` | `6.1`–`6.3`, `7.1`, `7.2`, `7.4`; `PD-01`, `PD-05`, `AN-06`, `DOC-04` | tester + documentalist + product_designer |
| **T-OG-5** image, healthcheck, SIGTERM, exit codes, logs | `docker build` and `docker run` start a healthy container that stops cleanly | developer | `spec/Dockerfile`, `.dockerignore`, `docs/tasks/og-image.md`, `orchestration/web/shutdown.py`, `tests/test_orchestration_web_exit.py` | T-OG-1 (entry point), `MD-5` | `4.1`, `4.3`, `4.4`, `9.1`, `9.2`; `SEC-05`, `DV-04`, `A11` | itso |
| **T-OG-6** hub REST API | the hub reads status, questions and jobs, and — once ruled — delivers one answer under its own token | developer | `orchestration/web/hub.py`, `tests/test_orchestration_web_hub.py` | T-OG-0, T-OG-3, `MD-1`, `MD-4` | `10.1`–`10.6`; `DBA-03`, `DBA-04`, `DBA-06`, `SEC-02`, `DOC-05` | tester + itso |
| **T-OG-7** authority amendment and re-pin | the authority stops excluding this component | spec_specialist | `spec/acpgen_and_monitor.spec`, `spec/orchestrator_gui.spec`, `tests/test_spec_blob_pin.py` | approval of `§6` | `A1`–`A13`; `SS-15`, `SS-08` | spec gate + ITSO re-verdict at the new blob |
| **T-OG-8** design deliverables | the console has a design record like every other surface | product_designer | `docs/design/orchestrator-gui.md`, `docs/design/as-built/orchestrator-gui.md`, `docs/design/demo/**`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`, `docs/design/component-inventory.md` | T-OG-4 (the pages exist) | `PD-04`; `4.5` | documentalist |

Ownership is disjoint: `T-OG-1`…`T-OG-6` are one writer (developer) on non-overlapping files under `orchestration/web/` plus one test module each, `T-OG-0` holds `state.py`/`__main__.py`/`backends.py` alone, `T-OG-7` is the only writer under `spec/`, `T-OG-8` is the only writer under `docs/design/`. Two tasks share `tests/test_static_scans.py` and must not run concurrently: `T-OG-1` (the two set equalities) and `T-OG-5` (the signal side). Sequencing rule from `TL-05`: the read-only increments do not wait for the token work; every mutation does.

**Shortest path to something a person can run.** `T-OG-1` on a seeded temporary workspace, on an ephemeral port, with one page: the operator sees real runs before any token exists (`DV-07`, measured in-process loopback HTTP works on this host).

---

## 4. Decisions

### 4.1 Settled — not re-litigable

| ID | Decision | Determining rule |
| --- | --- | --- |
| `D-OG-01` | The HTTP layer is the package `orchestration/web/`, never a top-level package and never inside `acpgen/` | `TL-02`/`TL-04`, architect binding; a top-level package reddens `tests/test_suite_size.py:112` (first-party set = pyproject include ∪ `{orchestration, support}`) |
| `D-OG-02` | Route bodies are projections of existing console functions wherever a clause says "equals the console verb"; no second text renderer | `TL-03`; `views.py` owns the text projections |
| `D-OG-03` | One `state.Store` per request, in the serving thread, closed in `finally`; `MonitorModel` is never shared | `AR-04` (measured: cross-thread `Store` use raises `ProgrammingError`) |
| `D-OG-04` | Every read calls `views.status_lines(..., recover=False)` | `AR-04`; `recover=True` writes (`views.py:74-81`) |
| `D-OG-05` | Read routes open the database `mode=ro`; a store needing migration is refused with one sanitized line | `SEC-07`, `DV-05`, `DBA-01`, `DBA-R-01` |
| `D-OG-06` | The `journal_mode` stays `delete`; WAL is refused | `DBA-05` (a `mode=ro` reader on WAL creates `-wal`/`-shm`, which a read-only mount denies) |
| `D-OG-07` | One redaction implementation: `transcripts.redact`/`redact_text`, applied at write and at read | `SEC-04`, `SEC-08`; the measured 9-name key set is the gap `A2` must not widen silently |
| `D-OG-08` | Tokens are sha256-only, single-use, TTL-bounded, action-scoped; the hub answer scope reuses the sandbox precedent (`run_id = "hub:<question id>"`) | `DBA-06`, `SEC-02`, `state.py:603-611` |
| `D-OG-09` | `R-OG-5.7` (rotation) lands in the mutating increment, not in a read one | `TL-01`, `TL-05`, `AN-09` |
| `D-OG-10` | `R-OG-5.8`'s slugs map to the measured tool names (`orchestration_list_runs`, `…_status`, `…_show`, `…_transcript`) through a public `mcp.read_tool` | `AR-08`, `TL-08` |
| `D-OG-11` | The UI chrome is English; OD and clarification text renders verbatim in French under `lang="fr"` | `PD-05`; `AGENTS.md` "Language" plus `agents/team_lead.md` rule 6 |
| `D-OG-12` | An environment-gated check is declared as a skipped **script** under `build/`, never as a `@unittest.skip` | `T-01`, `DV-03`; the skip pin is a set equality on 11 ids |

### 4.2 Material decisions for the operator

Each is a real fork: the plan cannot settle it by a rule, and each one changes a clause of the request.

**MD-1 — where the component may write.** `R-OG-4.3` mounts `.acp-orchestrator:/state:ro` and `R-OG-4.1` copies the application read-only, yet `R-OG-5.5` stores token hashes, `R-OG-10.3` records answers **"in the run state"**, `R-OG-10.5` audit-logs, `R-OG-7.3` writes a profile, and `R-OG-5.7` truncates transcripts. Measured: a `mode=ro` `Store` open works only on an already-migrated file, and every write raises `attempt to write a readonly database`.
1. *(recommended)* The state volume is mounted **read-write** at `/state` with mode `0700`, `agents/` and `spec/` read-only, and `R-OG-4.3` is amended to say exactly that. Read routes still open `mode=ro` (`D-OG-05`), tokens/`Host`/`Origin` carry the control, and the image stays credential-free. Satisfies `R-OG-10.3`'s "recorded in the run state" literally.
2. Keep `:ro` and add a separate writable volume for GUI-owned rows. Requires rewriting `R-OG-10.3` (the answer no longer lives in the run state), and the DBA's objection stands: a GUI-side store is a second, divergent record.
3. Keep `:ro` and cut **all** mutating routes from v1. Cheapest and safest, but deletes `R-OG-5.5`, `5.6`, `5.7`, `10.3` from the deliverable.
4. Free text.

**MD-2 — the console's normative surface is already occupied.** `V15` makes `acpgen/gui.py` the single module allowed to import `http.server`/`socket`/`socketserver`/`ssl`; `V10` allows only `GET /` and `/about` and says "no static files"; `V12` forbids a `<script>`. The request needs a second socket module, JSON routes, and a same-origin script.
1. *(recommended)* Amend the authority: narrow `§20.2` to `acpgen gui`, add `V16`–`V18` for the web console (second socket module named and allowlisted by the scan; page surface GET/HEAD only, `/api/` namespace with declared methods; page structure per `V12` plus one same-origin script), and add the Part A pointer to `spec/orchestrator_gui.spec` (`A11`–`A13`, `SS-15`).
2. Serve the UI from `acpgen/gui.py` itself. One socket module, no scan change — but `V10`/`V12` must be rewritten anyway, and Part B would own an orchestration feature.
3. Do not land this component until another task rewrites `§20`.
4. Free text.

**MD-3 — the data the OD and hub routes read does not exist.** Nothing persists an interrogation: `ask_operator` reads a TTY, `outcome_questions` parses an in-turn `OUTCOME`, and `grep -c recommended orchestration/*.py` → `0`. `R-OG-6.1`, `6.3`, `10.2`, `10.3`, `10.4` therefore render empty today.
1. *(recommended)* Land `T-OG-0` first: `interrogations`, `answers` and `audit` tables plus a writer in the console's operator prompt, with the DBA's DDL. The routes then read a source the flow actually writes.
2. Let the UI own the store. Refused by the DBA and the Documentalist (two divergent records), and it answers nothing the console consumes.
3. Drop `R-OG-6.1`/`6.3` and `R-OG-10.2`–`10.4` from v1.2.
4. Free text.

**MD-4 — the hub has no identity and no path.** The request names the external hub but defines no credential, no publish and no tunnel (`grep -c '\-p\|publish\|network_mode'` on the request → `0`; only `EXPOSE 8080`). A listener bound to `127.0.0.1` inside a container is not reachable through `-p`, while Docker publishes to all host addresses by default (`SEC-01`, `AR-06`, `AN-02`).
1. *(recommended)* The hub runs on the same host as the console and receives its token out of band from the console (the `issue-token` verb gains the hub scope). No new network exposure; the answer route (§`R-OG-10.3`) lands last, after `T-OG-0` and `MD-1`.
2. Put the hub routes behind TLS plus a hub API key — a new section of the request, materially more work.
3. Hold all of `§10` (`TL` OD-2, GET-only subset) to a later component version.
4. Free text.

**MD-5 — the base image cannot be built offline today.** `R-OG-4.1` says `FROM python:3.14-slim` and "builds offline from the vendored wheels". Measured: no `python:3.14-slim` in the local store (3.11-slim, 3.12-slim, 3.12-alpine, 3.12-bookworm present), `build/wheels` holds one 16 K `acpgen` wheel that **excludes** `orchestration/`, and `requirements.lock` is the win64/3.14.7 resolution. The component needs no distribution at all (`orchestration` imports the standard library only), so "vendored wheels" has nothing to vendor.
1. *(recommended)* Pull `python:3.14-slim` once, pin it **by digest**, and word `R-OG-4.1`'s check as "builds offline from the local image store" — interpreter parity with the measured 3.14.7 environment.
2. Use the measured-present `python:3.12-slim` and amend `R-OG-4.1`; builds offline today, `pyproject.toml:9` already allows `>=3.11`.
3. `python:3.12-alpine`, digest-pinned.
4. Free text.

**MD-6 — `R-OG-7.3` writes a profile from the browser.** The ITSO refuses it outright: the profiles are the gatekeeping text, the gate that reads them is the one that would have blocked the write, and a token mintable without authentication is no control (`SEC-06`). The analyst notes it bypasses the branch/commit discipline (`AN-10`).
1. *(recommended)* Drop the route; the profile browser is GET-only (`R-OG-7.1`, `7.2`) and the amendment says so.
2. Draft to a path outside the repository (`.acp-orchestrator/drafts/<id>.md`); the operator moves it under git.
3. Keep the direct write with a token — would require an explicit ITSO risk acceptance.
4. Free text.

**MD-7 — the request gate already exists and may not be imported.** `acpgen/gui.py` (439 lines) already implements port validation, loopback bind, `Host` check, per-run token and generic refusals; `tests/test_static_scans.py:104` forbids `orchestration` importing `acpgen`, so it cannot be reused (`DV-02`).
1. *(recommended)* Duplicate the ~60-line gate in `orchestration/web/gate.py` **and** ship an equivalence test that drives both implementations with the same fixtures, so divergence reddens.
2. Extract the gate into a new declared first-party package (pyproject include, `test_suite_size`, packaging test) and make both surfaces import it.
3. Duplicate silently. Refused.
4. Free text.

### 4.3 Required-role gaps and what they cost

| Gap | Owner | Cost | Impact |
| --- | --- | --- | --- |
| No machine-readable register for `R-OG-10.4`'s decisions-and-bypassed-findings rows; the carriers are the run's request text and the closure note's per-landing table (`SE-2` residual (3)) | documentalist | `/api/hub/jobs` answers `unavailable` for that field, never `[]` (`DOC-05`) | field lands as a placeholder with a named reopen condition |
| No hub client, no hub protocol in the tree (`grep -rn "paradous"` → 0) | operator, then architect | `§10` payload shapes are unverified against any consumer | `MD-4` |
| No browser and no assistive technology on this host (`BLK-WEB-RENDER`, authority §20.3) | product_designer | contrast, 200 % zoom, 320 px reflow, screen-reader traversal unprovable | `PD-03`, `T-26`; rows declare `blocked (BLK-WEB-RENDER)` |
| No POSIX mode on this host (`os.chmod 0o600` → `S_IMODE 0o666`) and no deliverable `SIGTERM` | tester | `R-OG-8.3`'s `0600` and `R-OG-4.4`'s clean shutdown are container/CI-scoped | `blocked (BLK-POSIX-MODE)`, `blocked (BLK-SIGTERM)` |
| No Docker base image and no allowed image build in a read-only pass | developer | `R-OG-4.1`/`4.3` checks are text-level today | `blocked (BLK-DOCKER)` until `T-OG-5` |
| CISA KEV feed refused automated access during the ITSO's mandatory advisory consultation | itso | the advisory check is incomplete | re-run `agents/itso.md` §1 at the landing commit |
| `agents/*.md` count is **11** against the authority's "ten role profiles" | documentalist | end-of-run documentation must say eleven | `DOC-08`, carried, not fixed here |

---

## 5. Acceptance checks

Twenty-seven rows, each with a runnable command, a planted control that proves it can redden, and a landing. `P` abbreviates `cd tests && ../.venv/Scripts/python.exe -B -m unittest`. ● runs on this host; ◆ is environment-gated and declared as a `build/` script (`D-OG-12`).

| AC | Verifies | Command | Expected observed | Inc |
| --- | --- | --- | --- | --- |
| AC-01 ● | bind is one literal, no reuse (`AR-06`, `SS-01`) | `P test_orchestration_web_shell.ServerTests.test_binds_literal_loopback` | `server_address[0] == "127.0.0.1"`; `allow_reuse_address is False`; a patched `ORCHESTRATOR_GUI_BIND=0.0.0.0` changes nothing | T-OG-1 |
| AC-02 ● | `Host` allowlist (`V8`) | `P …web_shell.HostTests` (6) | 403 for foreign, absent or wrong-port `Host`; 200 for both allowlisted names | T-OG-1 |
| AC-03 ● | page surface methods (`V10`, narrowed by `A12`) | `P …web_shell.MethodTests` | page paths: 405 **with** `Allow: HEAD, GET`; `/api/` paths: only their declared method; unknown → 404; no 3xx | T-OG-1 |
| AC-04 ● | response headers (`V11`) | `P …web_shell.HeaderTests` | `CSP default-src 'none'`, `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`; no `Server`, no `X-Powered-By` | T-OG-1 |
| AC-05 ● | page structure and no external URL (`V12`, `R-OG-4.6`) | `P …web_shell.PageTests` | one `<h1>` equal to `<title>`, one `<main>`, one `<nav aria-label="Main">`, no `<form>`/`<img>`; `grep -c "https\?://"` → 0 | T-OG-1 |
| AC-06 ● | sanitized refusals (`V13`, `R-OG-8.4`) | `P …web_shell.RefusalBodyTests` | body matches `^Error: [^/]*$` (or `^[0-9]{3}$`); no `C:`, no state path, no traceback | T-OG-1 |
| AC-07 ● | shutdown leaves nothing (`V15`) | `P …web_shell.LifecycleTests` | serving thread dead, connect refused after `shutdown()` | T-OG-1 |
| AC-08 ● | the two import scans (`AR-01`, `A11`) | `P test_static_scans` | network-import set **equals** the declared web modules (today `[]`); signal set equals `{orchestration/control.py, orchestration/web/shutdown.py}`; `os.kill` callers still `{control.py}` | T-OG-1, T-OG-5 |
| AC-09 ● | `R-OG-5.1` equals `runs list` | `P …web_read.RunsRouteTests` | row count and `(id, kind, intention, phase, created)` equal `views.runs_text` on a seeded store | T-OG-1 |
| AC-10 ● | `R-OG-5.2` equals `status` | `P …web_read.StatusRouteTests` | fields equal `views.status_lines(id, recover=False)` | T-OG-1 |
| AC-11 ● | `R-OG-5.3` equals `show` | `P …web_read.HistoryRouteTests` | attempt list equals `views.history_text` | T-OG-1 |
| AC-12 ● | `R-OG-5.4`, `R-OG-8.3` read side (`SS-05`) | `P …web_transcript.TranscriptRouteTests` | a planted sentinel is absent from `/transcript`, `?raw=`, `?last=1`; `***REDACTED***` present; the constant is imported, never re-typed | T-OG-2 |
| AC-13 ● | `R-OG-5.7` dry run writes nothing | `P …web_transcript.RotateTests.test_dry_run_writes_nothing` | directory listing and every `.jsonl` sha256 identical before/after | T-OG-2 |
| AC-14 ● | `R-OG-5.8` mirrors only read tools (`D-OG-10`) | `P …web_mcp.MirrorTests` | slug→tool map is total over the four read tools and names no mutating one; `GET /api/mcp/orchestration_sandbox_create` → 404 | T-OG-2 |
| AC-15 ◆ | `R-OG-8.3` `0600` | `build/check_modes.*` + AST | file mode `0o600` on POSIX; declared `blocked (BLK-POSIX-MODE)` where unmeasurable | T-OG-2 |
| AC-16 ● | `R-OG-5.5` token issued once | `P …web_tokens.IssueTests` | token shown once, 64 hex chars; the row holds its sha256 only; replay of the same body mints nothing | T-OG-3 |
| AC-17 ● | `R-OG-5.6` refusals then success | `P …web_tokens.ActionTests` | absent / expired / reused → 403; fresh → 200 and the run state changes | T-OG-3 |
| AC-18 ● | two-phase + same-origin (`SS-04`, `SEC-02`, `SEC-03`) | `P …web_tokens.TwoPhaseTests`, `…web_shell.OriginTests` | `confirm: true` alone never mutates; `Origin` and `Host` must be present and equal, else 403 | T-OG-3 |
| AC-19 ● | `R-OG-6.1`, `PD-01` | `P …web_od.PanelTests` | exactly the `recommended` option carries the visible word; ordinals 1..N; no `tabindex`, no `.focus()`, no `<button>` inside the region | T-OG-4 |
| AC-20 ● | `R-OG-6.2`, `R-OG-10.6` | `P …web_od.RouteTableTests` | mutating set equals the declared one; no OD-answer route exists outside the hub path | T-OG-4 |
| AC-21 ● | `R-OG-7.1`, `7.2`, `7.4` | `P …web_profiles` | id set equals `sorted(f[:-3] for f in os.listdir("agents") if f.endswith(".md"))` (**11**); body equals the file bytes; a perturbed pin prints `pin: moved (re-pin required)` | T-OG-4 |
| AC-22 ● | `R-OG-9.1`, `9.2` | `P …web_exit` | a refused mutation writes exactly one WARNING line; no state mount → one `^Error: [^/]*$` line and exit 1 | T-OG-5 |
| AC-23 ◆ | `R-OG-4.4` SIGTERM | `build/check_sigterm.*` | handler wired and exit 0 in a container; `blocked (BLK-SIGTERM)` here | T-OG-5 |
| AC-24 ◆ | `R-OG-4.1`, `4.3` | `build/check_image.*` | text: base image, `USER` non-root, `EXPOSE 8080`, `HEALTHCHECK`, no `pip install`, no secret-named `ENV`; build/healthcheck `blocked (BLK-DOCKER)` here | T-OG-5 |
| AC-25 ● | `R-OG-10.1`–`10.5` | `P …web_hub` (6) | counts equal the console verbs; answer row and `tokens.used = 1` commit together; the audit file holds `***REDACTED***` and at most an 8-hex token prefix | T-OG-6 |
| AC-26 ● | `R-OG-4.5`, `PD-03` | `P test_design_checklist test_design_asbuilt` + §5 one-liners | 54 tests stay green; each row is `proxy` or `blocked`, never `measured` | T-OG-4, T-OG-8 |
| AC-27 ● | `D-OG-05`, `DBA-01` | `P …web_read.ReadOnlyTests` | `mode=ro` read succeeds; a write raises `attempt to write a readonly database`; a missing table makes the route answer 503 generic | T-OG-1 |

**Planted controls** (one per row, from the tester, kept verbatim in the contributions file): a bind to `0.0.0.0` reddens AC-01; a missing `Host` reddens AC-02; deleting the 405 branch **must** be asserted as `501 ≠ 405` (`T-05` — "not 200" survives a default handler); a dropped header reddens AC-04; an injected `https://` reddens AC-05; `WorkflowError(str(path))` reddens AC-06; a skipped `server_close()` reddens AC-07; a **bare-string** import probe is a measured false green and the control asserts the tuple form (`T-06`); echoing a store row, dropping the redaction gate, reusing a consumed token, or appending a raw value to the audit log redden AC-09…AC-25.

**Verification protocol.** The tester and the ITSO verify the **same synchronized commit** (task branch after merging `origin/<default>`), each in an independent session, recording `git rev-parse HEAD`, both blobs (`sha256` + `wc -l`), the full-suite count and duration, and the design pair. A moving worktree cannot be verified (`T-08`: `git status --porcelain` must be empty at the recorded SHA), and re-verification is triggered by a spec blob change, a new skip, a route-table change, the design landing, or a change to `tests/support/staticscan.py`.

---

## 6. Spec amendments to fold after approval

The gate's list, unchanged. Each is a normative sentence with its `*Check:*` line in the contributions file; folding them is `T-OG-7`, a post-approval landing under the re-pin procedure (measure `git rev-parse HEAD`, the authority's `sha256` and `wc -l`, differ-from-previous-pin, re-run the spec gate, re-issue the ITSO verdict at the new blob).

| Amendment | Finding | What it replaces |
| --- | --- | --- |
| `A1` | `SS-01` | `R-OG-4.2`: one default port 8080, one override variable, one literal loopback bind, no address from the environment |
| `A2` | `SS-02`, `SS-13`, `SEC-04` | `R-OG-4.3`/`8.3`: one read-write state volume `0700`, everything else read-only; the 9-name key set cited by ID (`R-A-03`), not by an ellipsis |
| `A3` | `SS-03` | `R-OG-6.2`: no browser-side answer surface; `R-OG-10.3` is the only answer route |
| `A4` | `SS-04`, `SEC-02` | `R-OG-8.1`: each mutating route requires its own phase-1 factor; `confirm: true` never mutates |
| `A5` | `SS-05` | `R-OG-5.4`/`8.3`: read-time redaction on every route; `raw` returns stored bytes **after** write-time redaction, stated once |
| `A6` | `SS-06` | `R-OG-4.5`: the keyboard criteria enumerated, full WCAG carried as `BLK-WEB-RENDER` owned by `product_designer`, mirroring authority §20.3 |
| `A7` | `SS-07` | new `R-OG-12.1`: each clause in exactly one increment row, with preview, test steps and expected result |
| `A8` | `SS-08` | new `R-OG-2.1`: a table stating, for each of authority `V7`–`V15`, superseded / adopted / unaffected |
| `A9` | `SS-15` | new `R-OG-13.1`: the authority reaches this component by a Part A pointer; this file keeps a `Component version` row and no `Version` row |
| `A10` | `SS-10`–`SS-12` | `R-OG-10.5`/`6.3`/`10.2`: the audit sink path and fields, the OD report path, and one object shape for an OD and a clarification question |
| `A11` | `MD-2`, `V15` | authority §20.2 `V15`: the single-socket-module rule becomes an allowlist naming `orchestration/web/server.py` and `orchestration/web/shutdown.py` |
| `A12` | `MD-2`, `V10`, `V12` | authority §20.2 `V10`/`V12`: the `/api/` namespace with declared methods, and one same-origin relative script — narrowed to `acpgen gui` for the page rules |
| `A13` | `SS-15` | authority Part A: one pointer paragraph naming `spec/orchestrator_gui.spec` as this component's single live text, non-governing for `v2.3.0` until the operator rules |

---

## 7. Seat summary

| Role | Input | Verdict or impact |
| --- | --- | --- |
| Project Lead (`team_lead`) | Coordination frame: seat list and waves, the re-cut (`TL-01`), eight rulings (`TL-02`–`TL-08`), three operator decisions, check ownership, risks | Re-cut accepted as the plan's task order (`§3`); its three decisions are folded into `MD-1`, `MD-4`, `MD-5` |
| Functional Analyst (`analyst`) | `AN-01`–`AN-10`, traceability of all 34 clauses, re-cut, five operator questions, user-visible acceptance criteria | Material: `AN-01`/`AN-02`/`AN-03`/`AN-05` drive `MD-1`, `MD-4`, `MD-3`; `AN-06`, `AN-07`, `AN-09` folded into tasks |
| Architect (`architect`) | `AR-01`–`AR-08`, the full route table, package layout, server model, page/asset files, refused interfaces | Binding placement (`orchestration/web/`); route table adopted; `AR-05` schema handed to the DBA |
| Spec Specialist (`spec_specialist`) | Gate audit: normative budget, five quoted contradictions, four coverage gaps, the pin and the authority pointer, `A1`–`A10` | **Gate WITHHELD.** Ten amendments carried to `§6`; no implementation before they land |
| DBA/DWH Specialist (`dba_dwh_specialist`) | `DBA-01`–`DBA-07`: `mode=ro` behaviour, no schema version, ruled DDL, single-transaction answer, rotation race, token reuse, missing index | **No DWH/Oracle impact**, proven by the stdlib-only scan; store rulings adopted (`D-OG-05`, `D-OG-06`, `D-OG-08`) |
| ITSO (`itso`) | `SEC-02`–`SEC-07` plus the publish/bind finding, threat model, redaction probe, container hardening, `R-OG-7.3` refusal | **Verdict withheld; zero-tolerance.** `SEC-06` turns `R-OG-7.3` into `MD-6`; `SEC-07` becomes `D-OG-05`; advisory consultation incomplete (gap recorded) |
| Developer (`developer`) | `DV-01`–`DV-08`: scan collisions, the unreachable gate, the skip pin, the image reality, sizing, host testability, packaging | Feasibility accepted; `DV-02` becomes `MD-7`; sizing 350–450 / 90–120 / 180–220 / 150 / 60 / 400+ lines; the real risk is W4 and W6 (absent data) |
| Tester (`tester`) | `AC-01`–`AC-27` with commands, planted controls, host constraints, refusal table, accessibility rows, protocol | Matrix adopted wholesale (`§5`); `T-01`–`T-08` become `D-OG-12` and the protocol |
| Documentalist (`documentalist`) | `DOC-01`–`DOC-08`: note skeleton and writers, index anchors, CHANGELOG rules, register carriers, version position, OD report path | Adopted (`§10`); `DOC-02`/`DOC-03` open two stale claims in `docs/monitoring.md:191` and `docs/README.md:12` |
| Product Designer (`product_designer`) | `PD-01`–`PD-06`: page inventory, display-only OD panel, refresh pause, structural accessibility checks, the sixth design surface, language | **Design impact: yes.** `PD-01` corrects `R-OG-6.1`'s "default-focused"; `PD-04` adds `T-OG-8` |

No role was unavailable. One role's input is deliberately partial: the ITSO could not complete the mandatory advisory consultation (the CISA KEV feed refused automated access), so its verdict cannot be re-issued until that is rerun at the landing commit.

---

## 8. Risks carried openly

| Severity | Risk | Mitigation in this plan |
| --- | --- | --- |
| High | `MD-1` unanswered leaves five mutating clauses unimplementable | `T-OG-3` and `T-OG-6` are gated on it; the read-only increments proceed meanwhile |
| High | `MD-2` unanswered means the component cannot legally bind a socket | `A11`–`A13` written and ready; `T-OG-1` does not start before the amendment lands |
| High | `MD-3` unanswered makes four routes render empty | `T-OG-0` is the first task and carries the DBA DDL |
| High | The loopback bind and the published port cannot both hold (`SEC-01`, `AN-02`) | `MD-4`; the container check is text-level until `T-OG-5` |
| Medium | A 1 s poller against a `delete`-journal store stalls a writer for ~5.5 s if a read transaction is held | `D-OG-04`, `DBA-R-05`: one statement per read, never a cursor across a response |
| Medium | Rotation loses appended records (measured 5 of 355) | `DBA-05`: archive exactly the measured byte range; the GUI never rotates while a run writes |
| Medium | The 9-name redaction key set leaves `private_key`, `pwd`, `session_key` in clear | `A2`, `SEC-08`; `D-OG-07` keeps one implementation so a fix lands once |
| Medium | The skip pin is a set equality on 11 ids | `D-OG-12`; gated checks live in `build/` scripts |
| Low | `orchestration/` is inside `pyproject`'s include? No — it is outside, so the wheel cannot carry the console | recorded as declared debt; the image copies the tree |

---

## 9. Previews

| Task | Preview artifact | Location | Test steps → expected |
| --- | --- | --- | --- |
| T-OG-1 | seeded workspace + `run-local.sh` on an ephemeral port | `build/previews/og-w1/` | open the page, compare with `python -m orchestration list` → same run ids and phases |
| T-OG-2 | planted transcript `planted.jsonl` | `build/previews/og-w2/` | open the transcript, then `?raw=1` → `***REDACTED***` in both, the sentinel in neither |
| T-OG-3 | `stop.sh` with and without a token | `build/previews/og-w3/` | POST without a token → 403 with a pointer; with a fresh one → 200 and the run stops |
| T-OG-4 | seeded interrogation + `answer.sh` | `build/previews/og-w4/` | the panel marks exactly the recommended option; no control answers it |
| T-OG-5 | `docker build` log + healthcheck transcript | `build/previews/og-w5/` | `docker run`, healthcheck turns healthy, `docker stop` exits 0 |
| T-OG-6 | seeded hub session | `build/previews/og-w6/` | `GET /api/hub/questions` lists the OD; the answer route refuses a reused token |

Preview artifacts stay out of the tree's contract surface: `build/` is ignored, and each preview names its commit, command and expected result in its task note.

---

## 10. Documentation plan

One note per task (`docs/tasks/og-w1.md` … `og-w6.md`, plus `docs/tasks/orchestrator-gui.md`), writer never reviewer, skeleton: user-visible change, how to try it, conformance register (one row per claimed `R-OG` id, each a command with its observed value or `blocked (<CODE>)`), verification evidence, pointers moved, changelog as landed, decisions and bypassed findings, authority pin record, known limitations, what the note does not claim.

- `docs/README.md`: rewrite the `spec/orchestrator_gui.spec` row (line 12, today "local GUI") and add one design-deliverables row after the command-line monitoring row.
- `docs/monitoring.md`: a new `## Web console` section after `## Local desktop GUI (L5)` (ends line 191), and the settlement of `docs/monitoring.md:191`'s "The console keeps no web interface of its own" (`DOC-02`).
- `docs/orchestration.md`: a new section between the monitoring GUI section and the long-run section; `README.md` lines 204-207 gain the component's row.
- `CHANGELOG.md`: bullets at the top of each **existing** first `### Added` / `### Changed` / `### Security` block under `## [Unreleased]`, each reading `(source: spec/orchestrator_gui.spec, component v1.2, non-governing for v2.3.0 pending the operator's ruling)`.
- Register and OD report: the written carriers only — `runs.request` and the closure note's per-landing table — and one append-only `## 7` table per task note; the OD follow-up report at `docs/tasks/<run>-od-report.md`, one row per OD (question, answer, determining rule, clauses modified), headed "Determine before next run".
- End of run: the Documentalist adds the Part A section (ACP flow, the **eleven** profiles, the console verbs, the Part C pointer and this component's pointer), re-pins, and records that the ITSO verdict is owed at the new blob. No `docs/releases/v1.2.md`: the release reader answers `v2.3.0` and component versions are independent.

---

## 11. What this plan does not claim

- It does not claim the request is implementable as written: five clauses contradict each other and `§6` is the repair list.
- It does not claim any container result: no image was built or run in this read-only pass, and `R-OG-4.1`, `4.3` and `4.4` are checked at text level only until `T-OG-5`.
- It does not claim accessibility beyond structure: contrast, zoom, reflow and screen-reader traversal stay `blocked (BLK-WEB-RENDER)`.
- It does not claim the hub is secure by construction: the hub has no identity in the tree (`MD-4`), and the ITSO verdict is withheld.
- It does not claim a verdict at a new blob: the authority pin is untouched by this step and the ITSO must re-issue at whatever blob `T-OG-7` produces.
