# Contributions — orchestrator GUI web console, component v1.2 (plan step, 2026-12-06)

Read-only consultations collected for the plan recorded in
[orchestrator-gui-plan.md](orchestrator-gui-plan.md). Ten seats contributed:
Project Lead, Functional Analyst, Architect, Spec Specialist, DBA/DWH
Specialist, ITSO, Developer, Tester, Documentalist, Product Designer. Each
contribution is reproduced with its stable finding IDs, its normative rule
wording and its `*Check:*` line, so the task notes can quote a rule by ID after
approval. Measurements are the seats' own, taken at `d0341de` on win64 CPython
3.14.7 unless a row states otherwise. The acceptance matrix lives in the plan
(`§5`); this file keeps the tester's controls, host constraints and protocol.

---

## 1. Project Lead (`team_lead`) — coordination frame

Baseline: `git rev-parse HEAD` → `d0341debfecd679111bae4ccd098380f660046d2`,
`git status --porcelain` → empty at the opening of the pass, branch
`task/acpgen-v2.3.0`. Request blob `dd9fbb8e…4388` / 261 lines, identical on disk
and at `d0341de`; `spec/monitoring.spec` `8140ed22…c18ac` / 127. Pin test: 26
tests, OK. `grep -rln orchestrator_gui tests/ orchestration/ acpgen/` → no match
(only `docs/README.md`).

### 1.1 Seats and waves

| Wave | Seats | Why this seat, this wave |
| --- | --- | --- |
| 1 | analyst, spec_specialist, architect, itso | The analyst fixes user outcomes and the increment cut; the spec_specialist owns the gate and the internal contradictions; the architect owns route table, reuse boundary and placement; the ITSO owns the mount, the token and same-origin gates, and the image |
| 2 | dba_dwh_specialist, developer, product_designer | The DBA needs the reuse boundary before ruling on concurrent access and the answer/audit store; the developer sequences after the route table exists; the designer needs the shell shape |
| 3 | tester, documentalist | The tester writes the evidence matrix against analyst rows plus architect routes; the documentalist needs every landed ID |

Fan-out is one level deep (`AGENTS.md`, "Team workflow"); the primary thread
dispatched the assignments and re-used wave-1 findings as the focus of waves 2
and 3. Every blocking finding must reach the `spec_specialist` as RFC 2119
wording before the reviewed plan is submitted (`AGENTS.md`, "Planning",
pin-findings bullet).

### 1.2 The §12 cut is wrong (TL-01)

`OG-W1` bundles image, HTTP layer and read path, so its first task cannot start
before the mount semantics, the base image and the module placement are
settled — three items not in the increment. `OG-W2` as cut contains `R-OG-5.7`,
which `R-OG-8.1` itself classifies as mutating, yet carries no token work.
`OG-W5` is not an end-to-end increment: `R-OG-9.2`, `4.2` and `4.4` are
properties of the process the first server must already have.

Re-cut: `OG-W1a` (server shell, runs list), `OG-W1b` (steps/status and the
static page), `OG-W2` (transcript and MCP reads), `OG-W3` (tokens, mutations,
rotation), `OG-W4` (OD panel, OD report, profiles), `OG-W5` (image, parallel),
`OG-W6` (hub). `W5` is schedulable in parallel with `W1b`: its only dependency
is the `python -m …` entry point and its file set is disjoint.

### 1.3 Rulings

- **TL-02** — module placement of the HTTP layer is the **architect's** decision
  and binding. Measured constraints: `tests/test_static_scans.py:84` asserts
  `_scanned("orchestration", NETWORK_MODULES) == set()`; line 92 asserts the
  `acpgen` hit set equals `{acpgen/gui.py}`; measured `staticscan.modules_importing`
  → orchestration `set()`, acpgen `{'gui.py'}`.
- **TL-03** — read-only reuse of `state.py`/`views.py` is required where a clause
  says "equals the console verb". Measured `third_party_modules` = `set()` for
  `state/views/transcripts/delivery/mcp`, so the container needs **no** wheel
  from `requirements.lock`. `views.status_lines(..., recover=False)` is the
  documented read-only poll path (`views.py:82`); `recover=True` writes and is
  forbidden in the UI.
- **TL-04** — a new top-level package would redden `tests/test_suite_size.py:112`,
  which allows only `sys.stdlib_module_names ∪ first_party_packages()` =
  pyproject include (`acpgen*`, `achat*`) `∪ {orchestration, support}`.
- **TL-05** — ordering: the read surface does not wait for the token surface;
  every mutation does, and `R-OG-5.7` moves into the mutating increment.
- **TL-06** — Dockerfile owner: developer, sole writer of `spec/Dockerfile`,
  `.dockerignore` and its task note; ITSO reviews, nobody else edits.
- **TL-07** — a read-only store open is safe only on a migrated database.
  Measured (CPython 3.14.7, sqlite 3.50.4): replaying the DDL with all objects
  present on `mode=ro` → OK; one object missing → `OperationalError: attempt to
  write a readonly database`.
- **TL-08** — `R-OG-5.8`'s slugs do not match the measured tool names:
  `mcp.TOOLS` carries `orchestration_list_runs`, `orchestration_status`,
  `orchestration_show`, `orchestration_transcript`.

### 1.4 Operator decisions the Lead posed

1. **State mount** — read-write with compensating controls (recommended),
   read-only plus a writable GUI volume, or cut the mutating routes.
2. **Hub scope** — GET-only hub routes then hold `10.3` (recommended), the whole
   of §10, or defer §10 to a later component version.
3. **Base image** — pre-pull `python:3.14-slim` and pin by digest (recommended for
   interpreter parity), the measured-present `3.12-slim`, or `3.12-alpine`.

### 1.5 Gaps the Lead wants carried openly

`R-OG-4.1`'s "vendored wheels" — `ls -d vendor* wheels*` → no match, and
`requirements.lock` hashes are the win64/CPython-3.14.7 wheels, unusable in a
Linux build. No `.dockerignore` exists, so the build context would carry
`.venv`, `Lib`, `Include`, `Scripts`, `.git`, `build`. The GUI spec has **no blob
pin and no test**, so its movement is undetected. Concurrency: the store sets
`PRAGMA busy_timeout = 5000`, and the UI must never take `store.lock()`. Not
assessed: anything requiring Docker.

---

## 2. Functional Analyst (`analyst`) — requirements

Baseline: HEAD `d0341de`, clean tree. Nothing web exists:
`grep -rn "http.server\|BaseHTTPRequestHandler\|wsgiref" orchestration/*.py` →
no match.

### 2.1 Traceability

Clauses with a functional home: `4.1`–`4.6`, `5.1`–`5.8`, `6.2`, `8.1`–`8.5`,
`9.1`–`9.2`. Clauses with **no** functional home: `6.1`, `6.3`, `7.1`–`7.4`,
`10.1`–`10.4`. Contradictions: `6.2` vs `10.3` (`AN-04`), `4.3` vs the writing
clauses (`AN-01`), `5.2` vs `4.5` (`AN-07`), `4.2` self-inconsistent (`AN-02`).

### 2.2 Blocking findings

**AN-01** — `grep -c "CREATE TABLE" orchestration/state.py` → 7 tables;
`issue_token` inserts into `tokens` (`state.py:568`) and rotation truncates
files. A `:ro` mount breaks every mutation.
> **R-OG-4.7** — The state directory SHALL be the only writable mount and SHALL
> be mounted writable; every other mount SHALL be read-only.
> *Check:* `docker run … -v .acp-orchestrator:/state:ro` then `POST /api/tokens`
> returns an error. Lands: OG-W1 mount decision, enforced OG-W3.

**AN-02** — `R-OG-4.2` names `ORCHESTRATOR_GUI_PORT` but its *Check* refuses
`ORCHESTRATOR_GUI_BIND`; a container binding `127.0.0.1` is unreachable through
`-p`, so the user sees "connection refused".
> **R-OG-4.8** — The clause SHALL declare one environment variable per setting
> it refuses, and the published loopback port SHALL answer the healthcheck from
> the host.
> *Check:* `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/api/runs`
> → `200` against a running container. Lands: OG-W1.

**AN-03** — `grep -rn "recommended\|od_report" orchestration/*.py` → no match;
no table holds ODs, questions, verdicts or register rows. `R-OG-6.1`, `6.3`,
`10.1`, `10.2`, `10.4` can only render empty.
> **R-OG-6.0** — Every `R-OG-6` and `R-OG-10` route SHALL read from a persisted
> state source written by the flow, and SHALL render "not recorded" rather than
> an empty list when that source is absent.
> *Check:* `sqlite3 .acp-orchestrator/state.sqlite3 ".tables"` names each source
> the routes read, or the route answers `not recorded`. Lands: OG-W6 with the
> console change it depends on.

**AN-04** — `R-OG-6.2` forbids answering ODs; `R-OG-10.3` answers them on the
same origin.
> **R-OG-10.7** — The browser UI SHALL expose no OD-answer control and no link to
> `/api/hub/`; answering SHALL require a hub token obtained outside the browser.
> *Check:* the route table has no GET-reachable `/api/hub/*/answer`. Lands: OG-W6.

**AN-05** — Questions exist only at runtime: `ask_operator` (`__main__.py:299`)
reads a TTY, `backends.outcome_questions` (`:126`) parses an in-turn `OUTCOME`.
An answer written to state consumes nothing; the operator sees "answered" while
the run waits.
> **R-OG-10.8** — An answer SHALL be delivered only to a live interrogation and
> SHALL return `409` when no attempt is waiting for it.
> *Check:* `POST /api/hub/questions/{id}/answer` on an idle run → `409`, state
> unchanged. Lands: OG-W6.

**AN-06** — `R-OG-4.3` mounts only `.acp-orchestrator:/state:ro`; `agents/` and
`spec/` are absent, so `7.1`–`7.4` and the pin banner render nothing. `7.1`'s
"gated dimension" has no machine source and no row for `operator_delegate`:
`ls agents/*.md | wc -l` → 11 against 10 rows in `docs/team-workflow.md:144-162`.
> **R-OG-7.0** — The profile and pin routes SHALL read from a read-only mount of
> `agents/` and `spec/`, and a profile without a gatekeeping row SHALL render
> "no gated dimension".
> *Check:* `GET /api/profiles` returns 11 ids including `operator_delegate`,
> that one with `no gated dimension`. Lands: OG-W3 read-only, OG-W4 otherwise.

**AN-07** — `R-OG-5.2` refreshes every second with no pause; WCAG 2.2.2 requires
a way to stop auto-update.
> **R-OG-4.9** — Auto-refreshing content SHALL offer a keyboard-operable pause,
> and the pause state SHALL be visible.
> *Check:* Tab reaches "Pause refresh", Enter stops the counter, announcements
> stop. Lands: OG-W1.

### 2.3 Non-blocking

**AN-08** — §3 names steps `spec` and `analysis`; `AGENT_STEPS`
(`backends.py:15`) has six steps without them. **AN-09** — `R-OG-5.7` omits
`--max-bytes` (`__main__.py:175`), and `R-OG-5.5`/`5.6` omit
`acknowledge_uncertain`, so a retry of an `uncertain` step can never succeed from
the UI (`state.py:545`). **AN-10** — `R-OG-7.3` bypasses the branch/commit
discipline, offers no diff or undo, and contradicts §1's "read-only by default".

### 2.4 User-visible acceptance criteria

`W1`: given a seeded store, the page's runs and step states match
`list`/`status` and the refresh pauses from the keyboard. `W2`: a planted secret
never appears. `W3`: 11 role cards, one without a dimension. `W4`: a stop without
confirmation refuses with a readable reason; a confirmed one stops. `W5`: a dry
run leaves files untouched. `W6`: an OD shows its recommended option and is
answered once.

### 2.5 Scope boundaries and how a violation shows

The UI must never answer ODs, never run, approve or retry a step, never write
`spec/`, never kill or interrupt an agent. A user notices by finding any control
that changes a run without a token, any URL that answers a question in a browser
session, or any page that lets `spec/` change.

---

## 3. Architect (`architect`) — design and interfaces

Baseline: `grep -n "^import\|^from" orchestration/monitoring_gui.py` → one
relative import; `grep -rn "html\|http" --include=*.py orchestration/` → 0;
`grep -rn "Origin\|Referer" --include=*.py .` → 0; `find . -type d \( -name static
-o -name templates \)` → 0. The in-repo precedent for a loopback server is
`acpgen/gui.py` (`HOST_ADDRESS = "127.0.0.1"` at `:62`, `ThreadingTCPServer`,
`allow_reuse_address = False`, `daemon_threads = True` at `:375-380`,
hand-parsed query "without importing urllib" at `:238`).

**AR-01 — BLOCKING: placement and layering are unstated and the scans forbid the
new layer.** Package `orchestration/web/` — `__init__.py`, `server.py` (bind,
lifecycle, threads), `routes.py` (the table), `html.py` (documents),
`assets/`. Allowed imports: `http.server`, `socketserver`, `html`, `..views`,
`..state`, `..transcripts`, `..mcp`. Forbidden: `monitor`, `control`, `agents`,
`acp`, `subprocess`, any third party, and `signal` outside the shutdown module.
> **R-OG-14.1** The web layer SHALL be the package `orchestration/web/`, and the
> static scan SHALL assert set equality — network imports equal
> `{"acpgen/gui.py", "orchestration/web/server.py"}`, signal users equal
> `{"orchestration/control.py", "orchestration/web/shutdown.py"}`.
> *Check:* `… -B -m unittest test_static_scans` → OK with both equalities.

**AR-02 — BLOCKING: the read-only mount contradicts every mutating route.**
Measured on a `Store` database opened `?mode=ro`: `INSERT tokens` →
`attempt to write a readonly database`; `ALTER runs` → same; `SELECT` → ok.
`Store.__init__` also calls `directory.mkdir` and `os.chmod` (`state.py:62-77`),
and `rotate_transcripts` writes `os.replace`/`write_text`
(`transcripts.py:678-682`).
> **R-OG-14.2** The container SHALL mount the console state read-only and SHALL
> NOT write under it: token issuance and consumption, rotation, drafts, answers
> and the audit log SHALL use a separate writable volume declared in the
> Dockerfile and the run command, and any mutating route SHALL answer `503` with
> one sanitized `Error: ` line when that volume is absent.
> *Check:* `docker run --read-only -v $PWD/.acp-orchestrator:/state:ro …` then
> `curl -XPOST /api/tokens` → `503`.

**AR-03 — BLOCKING: the transcript route cannot name a transcript.**
`transcripts.transcript_path(directory, run_id, step, attempt_id)` (`:434`) and
`views.transcript_text(store, run_id, step_name, attempt, raw, last, width)`
both require a step, and files live at
`.acp-orchestrator/transcripts/<run>/<step>/<attempt>.jsonl`.
> **R-OG-14.3** `GET /api/runs/{id}/transcript` SHALL require `step=` and accept
> optional `attempt=`, `raw=`, `last=`, delegating to `views.transcript_text`; a
> missing `step` SHALL answer `400` with `Error: ` and no path.
> *Check:* `curl '/api/runs/<seeded>/transcript?step=plan&last=2'` equals
> `python -m orchestration transcript <run> plan --last 2`; `attempt=99` → 400.

**AR-04 — BLOCKING: state access and thread binding are unspecified.** Measured:
a `Store` created on the main thread, `list_runs()` from a second thread →
`ProgrammingError: SQLite objects created in a thread can only be used in that
same thread`. `MonitorModel` owns "the only Store … on its single worker thread"
(`monitor.py:3-8`, `_get_store` `:110`) and publishes snapshots, so a
thread-per-request server cannot share it.
> **R-OG-14.4** Each request SHALL open and close its own `state.Store` in the
> serving thread (`try/finally`), SHALL read with
> `views.status_lines(..., recover=False)`, and SHALL NOT share a `Store`,
> cursor or `MonitorModel` across threads.
> *Check:* two-thread read test green; static grep shows `recover=False` at every
> web call site and `Store(` only inside the request scope.

**AR-05 — BLOCKING: interrogations, answers and the audit record have no store.**
Measured schema: 7 tables; `PRAGMA table_info(tokens)` → `id, run_id, action,
step, acknowledged, created, expires, used` — no question id, no scope column.
`Store.consume_token` applies `_stop/_resume/_retry` and refuses other actions
(`:594-601`), so `action='answer'` cannot ride it; `issue_sandbox_token` is the
precedent for a second scope (`run_id = "sandbox:<name>"`, `:603-611`). The
register has no machine-readable carrier (`spec/acpgen_and_monitor.spec:1080`).
> **R-OG-14.5** Answers SHALL be stored as an append-only `answers` row
> (`question_id, option, free_text, answered, token_sha256_prefix`) beside an
> `interrogations` table, consumed by a new `Store.consume_hub_token` mirroring
> `consume_sandbox_token`; the audit row SHALL record timestamp, route, question
> id, option and the token's sha256 **prefix only**, redacted with
> `transcripts.redact` at write.
> *Check:* `PRAGMA table_info(answers)` exists; a seeded answer writes one
> `answers` row and one audit row; `grep -Ei "token=[0-9a-f]{8,}" <audit>` → 0.

**AR-06 — BLOCKING: the bind model contradicts its own check and container
reachability.** `R-OG-4.2` declares only `ORCHESTRATOR_GUI_PORT`, yet its check
refuses `ORCHESTRATOR_GUI_BIND=0.0.0.0`; `R-OG-4.1` exposes 8080 while `4.2` binds
`127.0.0.1`. Docker publishes to the container's non-loopback address, so a
loopback-bound port is not reachable through `-p` (inference; no build was
authorised).
> **R-OG-14.6** The listen address SHALL be one declared literal, `127.0.0.1`,
> with no bind environment variable; the container SHALL publish the port through
> `--network host` or the spec SHALL declare the in-container bind address
> explicitly, and no other address SHALL be accepted.
> *Check:* `grep -n "ORCHESTRATOR_GUI_BIND" -r orchestration/ spec/orchestrator_gui.spec`
> → the refusal wording only; `ORCHESTRATOR_GUI_BIND=0.0.0.0 …` → one `Error: `
> line, exit 1.

**AR-07 — BLOCKING: error and report bodies leak paths today.** `state.py:155`
raises `WorkflowError(f"{path} carries phase_source …")` with an absolute path;
`rotate_transcripts` appends `str(path)` to `report["rotated"]`/`["skipped"]`
(`:659-676`) and `views.rotate_text` prints them.
> **R-OG-14.7** Every web response SHALL carry either a `views` projection or a
> path relative to the mounted state root, and every refusal SHALL be one
> `Error: ` sentence with no path separator, environment value or token.
> *Check:* the rotation body contains no `/`-led path; a refusal matches
> `^Error: [^/]*$`.

**AR-08 — BLOCKING: the MCP mirror would call a private function.**
`mcp._call_tool(workspace, name, arguments)` builds
`Store(Path(workspace)/".acp-orchestrator")` per call (`:229-236`) and returns a
`content`/`isError` envelope; `TOOLS` includes mutating entries.
> **R-OG-14.8** `R-OG-5.8` SHALL delegate to a public
> `mcp.read_tool(store, name, arguments)` that accepts an injected `Store` and
> refuses every name outside the four read tools; no web route SHALL name a
> `_`-prefixed function.
> *Check:* a static scan finds no `._` call into `mcp`;
> `GET /api/mcp/orchestration_sandbox_create` → 404.

### 3.1 Route table

| Method | Path | Request | Response | Delegates to |
| --- | --- | --- | --- | --- |
| GET | `/`, `/static/app.js`, `/static/app.css` | — | HTML/CSS/JS | `web/html.document` |
| GET | `/api/runs` | — | JSON | `store.list_runs`, `views.phase_label` |
| GET | `/api/runs/{id}` | — | JSON | `views.status_lines(recover=False)` |
| GET | `/api/runs/{id}/steps/{step}` | — | JSON | `views.history_text` |
| GET | `/api/runs/{id}/transcript` | `step,attempt,raw,last` | JSON | `views.transcript_text` |
| POST | `/api/tokens` | `run,verb,step?,ttl,confirm:true` | JSON, token once | `store.issue_token` |
| POST | `/api/runs/{id}/{verb}` | `token` | JSON | `store.consume_token` |
| POST | `/api/transcripts/rotate` | `dry_run` | JSON, relative paths | `transcripts.rotate_transcripts` |
| GET | `/api/mcp/{tool}` | read tools only | JSON | `mcp.read_tool` |
| GET | `/api/profiles`, `/api/profiles/{id}` | — | JSON | `agents/*.md` |
| POST | `/api/profiles/{id}/draft` | `confirm:true` | refuses under AR-02 | new |
| GET | `/api/od-report`, `/api/hub/{status,questions,jobs}` | — | JSON | new projections |
| POST | `/api/hub/tokens`, `/api/hub/questions/{id}/answer` | `confirm:true` / `{option,text?,token}` | JSON | `store.consume_hub_token` |

### 3.2 Server model, assets, risks

`ThreadingTCPServer` + `BaseHTTPRequestHandler`, `allow_reuse_address = False`,
`daemon_threads = True`; one `Store` per request; port from
`ORCHESTRATOR_GUI_PORT` validated to `1..65535` before `bind`; literal
`127.0.0.1`; `EXPOSE 8080`; SIGTERM handled in `web/shutdown.py` calling
`server.shutdown()` — CPython allows `signal.signal` only from the main thread,
so installation happens before `serve_forever` (inference); exit 0 on SIGTERM, 1
with one `Error: ` line on bind refusal or a missing state root.

Exact assets: `orchestration/web/assets/index.html`, `app.js`, `app.css`, read
once at startup from `Path(__file__).parent / "assets"` and served by extension
(no directory listing, no path join from the request). `grep -nE "https?://"
assets/*` SHALL return 0.

Risks: high — AR-02 (five mutating routes unimplementable under `:ro`), AR-06
(unreachable published port), AR-05 (no tables for questions, answers, audit);
medium — AR-04 (cross-thread `Store`), AR-07 (paths in error texts), AR-01
(relaxing `== set()` to a superset would disable the scan); low — `orchestration`
is outside `pyproject`'s include, so package data travels only with the tree copy.

Refused interfaces: WSGI/ASGI or a templating dependency; a second redaction
implementation; a web-side re-implementation of `views` text; exposing
`MonitorModel.request_kill` or `control.kill`; any cookie or session auth; an
answer route outside the hub-token path; publishing a token through a GET.

---

## 4. Spec Specialist (`spec_specialist`) — gate audit, verdict WITHHELD

Measured at `d0341de`: `sha256sum` → `dd9fbb8e…4388`, `wc -l` → 261.

### 4.1 Normative budget

| Measure | Value |
| --- | --- |
| Normative items (`grep -cE '^- R-OG-[0-9]+\.[0-9]+ '`) | 34 |
| Unique IDs / orphans / duplicates | 34 / 0 / 0 |
| RFC 2119 keywords | 49 = 45 `SHALL` + 4 `SHALL NOT`; zero MUST/SHOULD/MAY |
| `*Check:*` lines | 33 |
| Rules with no check | `R-OG-8.1` |
| Checks with no rule | none |
| Rules with no keyword | `R-OG-9.2` |
| Obligations outside any ID | §0's `SHALL NOT`; §11's six bullets (zero IDs) |
| Checks naming no runnable command | **16** of 33 |
| Untestable wording | `4.6` "minimal same-origin JavaScript"; `8.3`'s `password\|token\|secret\|…` (the closed key set exists in authority `R-A-03` and is pinned) |

### 4.2 Contradictions, both sides quoted

- **SS-01** — `4.2` "configurable only through `ORCHESTRATOR_GUI_PORT`" vs its own
  check "`ORCHESTRATOR_GUI_BIND=0.0.0.0` is refused". `grep -cE
  'ORCHESTRATOR_GUI_'` → 3 occurrences (lines 81, 83, 188);
  `ORCHESTRATOR_GUI_BIND` occurs nowhere else in the tracked tree. No default port
  is stated while `4.1` says `EXPOSE 8080`.
- **SS-02** — `4.3` "mount the console state read-only" vs `5.5` "the token's
  sha256 SHALL be stored", `5.7` "truncate the live file", `10.3` "recorded in the
  run state", `10.5` "audit-logged", `7.3` "write the draft to `agents/<id>.md`" —
  the last also blocked by `4.1`'s read-only application copy. `ls
  .acp-orchestrator` → `state.sqlite3`, `transcripts/`, 21 `*.lock`.
- **SS-03** — `6.2` "The UI SHALL NOT answer ODs … no OD-answer write route
  exists" vs `10.3` "`POST /api/hub/questions/{id}/answer` SHALL deliver an
  answer".
- **SS-04** — `8.1` "a valid two-phase token **or** an explicit `confirm: true`"
  vs `10.3` "SHALL require a valid, unused, unexpired hub token". As written,
  `8.1` makes the token optional everywhere, so the two-phase intent is
  unenforceable.
- **SS-05** — `5.4` "`raw` prints the stored redacted JSONL" vs `8.3` "redacted at
  write time **and at read time** … including under `raw`". The `5.4` check
  passes on write-time redaction alone and cannot distinguish the two behaviours.
- **SS-06** — §0 "a proposal from the Product Designer … SHALL NOT override a
  clause" vs `4.5` "SHALL meet WCAG 2.2 AA", incorporating an external standard,
  checked only by "a keyboard-only pass … recorded in the task note". The
  authority parks exactly these in §20.3 as `BLK-WEB-RENDER`; the clause
  re-asserts them with no owner and no blocker.
- **SS-07** — §12 `OG-W5` claims healthcheck (`4.1`) and SIGTERM (`4.4`), both
  claimed by `OG-W1`; `OG-W3` and `OG-W2` both cover `8.3`; no row names the
  `10.5` store; no row carries a preview artifact or test steps.
- **SS-08** — `5.5`/`5.6`/`7.3`/`10.3` require POST routes / authority §20.2 V10
  "Every other method … returns 405" and V14 "the pages … do not write a file";
  `grep -c 'orchestrator_gui' spec/acpgen_and_monitor.spec` → 0.
- **SS-09** (non-blocking, to `team_lead`) — monitoring §6 "No embedded X server,
  no web interface" vs this request §2 "The monitoring feature set of
  spec/monitoring.spec, exposed over HTTP". v1.2 is newer, so most-recent-wins
  applies, but §2 never marks the superseded set.

### 4.3 Coverage gaps

`SS-10` audit log: no sink path, format or retention, and under SS-02 no writable
location. `SS-11` OD report: no producer, path or schema; the check's "seeded
report" presumes a seed nothing defines. `SS-12` clarification questions made
first-class with no object, store or producer; "forwarded to the analyst/team_lead
flow" names no interface. `SS-13` transcript `0600` on a read-only mount with a
read-only application copy — the component cannot set a permission it must
guarantee. `SS-14` a partial mount (state present, transcripts absent) is
unspecified.

### 4.4 The pin and the authority

`git show d0341de:spec/acpgen_and_monitor.spec | sha256sum` → `5364a72a…9539`,
`wc -l` → 3251; `test_spec_blob_pin` → `Ran 26 … OK`; `test_orchestration_component_version
test_spec_authority` → `Ran 26 … OK`. No constant names `orchestrator_gui.spec`
and no test enumerates `spec/*.spec` (`grep -rn --include=*.py -E 'spec/\*\.spec|glob\('
tests/` → empty), so a bare write to the GUI spec leaves the pin suite green; the
cost is the task-note record plus a gate pass. A write that also edits the
authority moves the pair and triggers the full re-pin sequence: new constants, a
new `PINNED_COMMIT`, the gate re-run, the ITSO verdict re-issued at the new blob,
and the current constants red until then. **SS-15 (blocking)**: the component is
unreachable from the authority — §20 V2 names exactly two component cells and
`test_orchestration_component_version.py` asserts one component row per part, so a
row cannot declare it; only `R-A-07` obliges a Part C pointer, not Part A.

### 4.5 Amendments (A1–A10)

| ID | Finding | Rule wording and check | Lands |
| --- | --- | --- | --- |
| `A1` | `SS-01` | `R-OG-4.2`: "The server SHALL default to port 8080, SHALL take a port override only from `ORCHESTRATOR_GUI_PORT`, SHALL bind the literal `127.0.0.1`, and SHALL take no listen address from the environment or from configuration." *Check:* `ORCHESTRATOR_GUI_PORT=8080` answers on `127.0.0.1:8080`; `ORCHESTRATOR_GUI_PORT=70000` exits 1 with one `Error: ` line; the module contains no address read from `environ`. | OG-W1 |
| `A2` | `SS-02`, `SS-13` | New `R-OG-4.7`: "The container SHALL mount the console state read-only at `/state` and SHALL keep every write of its own (`state.sqlite3` writes, issued-token records, audit log) in a second writable mount `/var/lib/orchestrator-gui`; `agents/` SHALL be mounted read-write only for R-OG-7.3." *Check:* `docker inspect` shows `"RW": false` for `/state` and the writable mount present; `5.5`, `5.7`, `10.3`, `10.5` pass against it. | OG-W1, W3, W6 |
| `A3` | `SS-03` | `R-OG-6.2`: "The browser session SHALL expose no OD-answer route; an answer SHALL be delivered only by R-OG-10.3 under a hub token, and that route SHALL answer analyst clarification questions and ODs alike." *Check:* the dumped route table lists exactly one answer route, and it refuses without a hub token. | OG-W4/W6 |
| `A4` | `SS-04` | `R-OG-8.1`: "Each mutating route SHALL require its own phase-1 factor in the same request: R-OG-5.5 and hub token issuance SHALL require `confirm: true`; R-OG-5.6, R-OG-5.7, R-OG-7.3 and R-OG-10.3 SHALL require a valid, unused, unexpired token." *Check:* each POST without its factor → 403 with a pointer to its phase-1 route; with it → 200; a second use of the same token → 403. | OG-W3 |
| `A5` | `SS-05` | `R-OG-8.3`: "Transcripts SHALL be redacted at write time; every read route SHALL apply read-time redaction again, except `raw=true`, which SHALL return the stored bytes unmodified." *Check:* a secret present at write time renders `***REDACTED***` on every route including `raw=true`; a line appended by hand is visible under `raw=true` and masked elsewhere. | OG-W2 |
| `A6` | `SS-06`, `SS-14` | `R-OG-4.5`: "The UI SHALL meet the keyboard criteria enumerated here, and full WCAG 2.2 AA conformance SHALL be carried as an open blocker `BLK-WEB-RENDER` owned by `product_designer`, mirroring authority §20.3." *Check:* the task note carries the keyboard pass and the blocker row; `grep -c 'BLK-WEB-RENDER' spec/orchestrator_gui.spec` → 1. | OG-W1 |
| `A7` | `SS-07` | New `R-OG-12.1`: "Each R-OG clause SHALL appear in exactly one increment row, and each row SHALL name its preview artifact, test steps and expected result." *Check:* duplicated ids empty and all 34 present. | all |
| `A8` | `SS-08` | New `R-OG-2.1`: "This document SHALL state, for each of authority §20.2 V7-V15, whether that clause is superseded, adopted or unaffected, and the authority write SHALL mark each superseded clause." *Check:* a §2 table with one row per clause (`grep -c '^| V[0-9]'` → 9). | OG-W6 |
| `A9` | `SS-15` | New `R-OG-13.1`: "The release authority SHALL reach this component by a Part A pointer naming `spec/orchestrator_gui.spec` as its single live text; this file SHALL carry a `Component version` row and no `Version` row." *Check:* `grep -c 'spec/orchestrator_gui.spec' spec/acpgen_and_monitor.spec` ≥ 1; `grep -c '^| Version' spec/orchestrator_gui.spec` → 0. | OG-W6 with the re-pin pair |
| `A10` | `SS-10`–`SS-12` | `10.5`/`6.3`/`10.2`: "The audit log SHALL be one JSON object per line at the writable mount, `0600`, with the enumerated fields; the OD report SHALL be produced at a path this document names; a clarification question SHALL have the same object shape as an OD." *Check:* after one answer `wc -l` on the audit file → 1 and a seeded clarification renders with its options. | OG-W6 |

Not assessed by this seat: container runtime behaviour, the ITSO's redaction and
token verdict (owed at the new blob), the client-technology choice, the UX
dimension, and the hub wire contract (`ls spec/` lists four files and none
specifies a hub protocol).

---

## 5. DBA/DWH Specialist (`dba_dwh_specialist`) — data

All probes ran on copies under `%TEMP%`; the working store was only read
(`sha256 c4a519e5…`, 929 792 B, `journal_mode` delete, `user_version` 0).

**DBA-01 — a read-only mount works only on a store the console already migrated
(blocking).** `Store.__init__` **succeeds** on today's file (`mkdir(exist_ok)`,
both `chmod` swallowed by `except OSError`, `executescript` a no-op, the phase
migration never entered). Drop one table and the same open raises
`OperationalError: attempt to write a readonly database`; delete the file and it
raises `unable to open database file`. A plain connect on a 0444 file opens and
fails only at the first write — the refusal would surface *after* the operator
clicks.
> **DBA-R-01** The store open used for serving MUST verify the schema before any
> DDL runs and MUST refuse a store below the required schema with one sanitized
> `Error: ` line, rather than attempting a write on a read-only mount.
> *Check:* a `mode=ro` open of a copy with `run_env` dropped → one `Error: `
> line, no traceback. Lands in OG-W1a.

**DBA-02 — the store carries no schema version (blocking, with DBA-01).**
`PRAGMA user_version` = 0; migration is `table_info` probing; no test asserts the
table set or a version (`grep -rn sqlite_master tests/` hits only
`test_achat_state.py` and `test_orchestration_phase_migration.py`;
`tests/test_orchestration_state.py` asserts only the `0o700`/`0o600` requests and
the `run_env` grant). The sibling schema sets `APPLICATION_ID = 0x41434854`,
`USER_VERSION = 1` and refuses a mismatch (`achat/monitoring/state.py:42`,
`record.py:110-117`) — the precedent to reuse.
> **DBA-R-02** The store MUST record its schema version in `PRAGMA user_version`
> and MUST refuse, without migrating, a version other than the one it supports.
> *Check:* the version prints as declared, and a copy forced lower is refused.
> Lands in OG-W1a.

**DBA-03 — schema for the hub rows (blocking for OG-W6).** Ruled DDL, all
`CREATE TABLE IF NOT EXISTS`, safe on any existing store:

- `interrogations(id TEXT PRIMARY KEY, run_id TEXT REFERENCES runs(id) ON DELETE SET NULL, run_ref TEXT NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('od','clarification')), step TEXT, question TEXT NOT NULL, options TEXT NOT NULL, asked TEXT NOT NULL, answered INTEGER NOT NULL DEFAULT 0)`, indexes `interrogations_open(answered, asked)` and `interrogations_run(run_id)`; `options` is a JSON array of `{n, text, description, recommended}`.
- `answers(id TEXT PRIMARY KEY, question_id TEXT NOT NULL REFERENCES interrogations(id), run_id TEXT REFERENCES runs(id) ON DELETE SET NULL, run_ref TEXT NOT NULL, option INTEGER, option_kind TEXT NOT NULL CHECK (option_kind IN ('numbered','recommended','free')), text TEXT, token_prefix TEXT, answered TEXT NOT NULL)`, indexes `answers_question(question_id)` and `answers_run(run_id)`.
- `audit(id INTEGER PRIMARY KEY, at TEXT NOT NULL, route TEXT NOT NULL, method TEXT NOT NULL, question_id TEXT, answer_option TEXT, token_prefix TEXT, outcome TEXT NOT NULL)`, index `audit_at(at)`.

`ON DELETE SET NULL` plus a never-null `run_ref` keeps the decision record after
`drop_run` (measured: parent delete leaves `('a1', NULL, 'r1')`); cascade would
destroy the audit trail, which the mandate refuses.
> **DBA-R-03** Answers and audit rows MUST survive the deletion of their run,
> retaining the run identifier in a column that is never nulled, while the
> foreign key to `runs` MUST be set to NULL.
> *Check:* a drop-run case leaves the answer row with `run_ref` intact. Lands in
> OG-W6.

**DBA-04 — the answer must commit with the token spend (blocking for OG-W6).**
`consume_sandbox_token` spends `used = 1` **before** the action runs outside the
transaction (`:631-661`); for a pure-SQL answer that loses the answer while
burning the token.
> **DBA-R-04** The hub answer insert and the `tokens.used = 1` update MUST commit
> in a single transaction, so no accepted answer exists without a spent token or
> vice versa.
> *Check:* an injected crash between the two writes leaves both rows or neither.
> Lands in OG-W6.

Consequence for the mount decision: `10.3`/`10.5` write to the run state, so the
store mount must be read-write for the hub increment; a GUI-side audit JSONL
alone is a second, divergent store and cannot satisfy "recorded in the run
state".

**DBA-05 — live polling is safe; rotation of a live transcript is not
(blocking for OG-W2).** On `journal_mode` delete (`grep -c journal_mode
orchestration/state.py` → 0): a reader during an uncommitted write returns the
committed snapshot in 0.2 ms; a reader holding a read transaction blocks the
writer's commit for **5533 ms** then raises `database is locked`; 4 polls at 1 Hz
against 10 100 writer transactions → 0 errors, sub-millisecond. **WAL is
refused**: a `mode=ro` reader on a WAL file creates `-wal` and `-shm` (measured),
needing directory write access a read-only mount denies. Rotation: `dry_run`
byte-identical (tree sha256 unchanged, 43 rotated / 17 kept), but a concurrent
appender lost **5 of 355** records while a 5 754 221 B file was rotated (gzip
window 60.9 ms).
> **DBA-R-05** Rotation MUST archive exactly the byte range it measured and MUST
> preserve, not discard, records appended after that offset; every GUI read MUST
> hold a read transaction for one statement only and MUST NOT keep a cursor open
> across a response.
> *Check:* tree-sha256 equality for `dry_run=true`, the appender race reporting
> `LOST=0`, and a `timeout=0.25` probe showing no `database is locked`. Lands in
> OG-W2.

**DBA-06 — tokens (non-blocking).** Columns measured; `id` is sha256 hex; the
live table is empty; `tokens` is pruned only by `drop_run` (`grep -rn "DELETE
FROM tokens"` → one hit). Reuse one table — hub scope
`run_id = 'hub:<question id>'` (sandbox precedent `'sandbox:<name>'`),
`action = 'answer'`, `step = NULL`, TTL 300 s, single use; no pruning while
`used = 0`; rows with `used = 1` older than 30 days may be pruned by a console
verb only. Lands in OG-W6.

**DBA-07 — missing index (non-blocking).** `state.history()` plans as
`SCAN attempts`; 1.04 ms → 0.22 ms at 19 200 attempts with
`CREATE INDEX IF NOT EXISTS attempts_step ON attempts(run_id, step, id)`, which
the sibling schema already declares. Lands in OG-W1a.

**No impact — Oracle, RDV and DWH pipeline.** `grep -rciE
"oracle|oracledb|rdv|cdc_view" orchestration/*.py` → no nonzero line; Oracle
imports live only in `acpgen/{discovery,odt_api,deploy}.py` (12/5/1), never
reachable from `orchestration/`
(`test_orchestration_imports_stdlib_only_and_never_acpgen`,
`tests/test_static_scans.py:104`), and `oracledb` is denylisted per module with a
three-entry allowlist (`:28-40`). `pyproject.toml` keeps `oracledb` in the
optional `db` extra only, so the image needs no driver. No connection string, no
credential, no connection in this component; `orchestration/web/` sits under a
scanned root and inherits both gates. This component touches no `CDC_view`, no
RDV hub/link/satellite and no `acpgen` pipeline artifact.

Not assessed: reproduction of a POSIX read-only *mount* (only the NTFS
read-only attribute was available); true multi-process locking across the
Windows/WSL boundary (measurements used two connections in one process); the hub
answer-delivery path (no code exists); whether the operator accepts a read-write
store mount; and the final module placement.

---

## 6. ITSO (`itso`) — security, verdict WITHHELD

Advisory consultation at `2026-12-06T21:37Z` through the search connector:
NVD/GHSA/OSV summaries, CISA KEV pointers, `docs.docker.com`. No CPython-core or
Docker-image KEV entry appeared; the KEV JSON feed itself refused automated
access, so the consultation is incomplete and the verdict is withheld on that
ground alone.

### 6.1 Threat model

| Actor | Reach | Without a token | Blast radius |
| --- | --- | --- | --- |
| Operator browser (host) | Published port | Everything; auth material is in the request body | Full surface |
| Any host process or sibling container | Same routes | `POST /api/tokens` mints its own token | stop/resume/retry, rotate, drafts, answers |
| External hub | Must cross loopback; no publish or identity defined (0 occurrences of `-p`, `publish`, `network_mode`; only `EXPOSE 8080`) | Mints `POST /api/hub/tokens` freely | Reads all state; steers the run |
| Compromised page / DNS rebinding | Page origin becomes the rebound origin | Mints, reads the token, uses it | Full mutating set |
| Compromised container process | Holds token hashes, transcripts, the writable volume | Inserts its own token row | Impersonates operator actions |
| Log or audit reader | stdout, audit file | — | Any secret a route was handed |

`R-OG-4.2`'s loopback listener inside a container is not reachable through a
published port, while Docker publishes to all host addresses by default: either
the operator reaches it and it is not loopback-only, or it is loopback-only and
unreachable (**SEC-01**, corroborated by the Docker port-publishing
documentation).

### 6.2 Findings

**SEC-02 (blocking).** `R-OG-8.1`'s disjunction makes phase two optional: one
POST with `{"confirm": true}` performs the mutation. The stored-token mechanics
are sound where they exist (`secrets.token_urlsafe(32)`, sha256 only, `ttl=300`,
single-use consumed in one write transaction, `state.py:568-600`); the hub answer
token must reuse exactly that path, scoped `hub:<question_id>`, and `R-OG-10.6`
leaves `POST /api/hub/tokens` outside the route table and outside every scan.
> **R-OG-8.6** Every mutating route SHALL require a valid, unused, unexpired,
> action-scoped token minted by an earlier, separate request, and SHALL reject
> any request that carries no token regardless of any confirmation field; a
> token SHALL be scoped to exactly one `{run, verb, step}` or
> `{question id, "answer"}` pair.
> *Check:* `POST /api/runs/R/stop -d '{"confirm":true}'` → `403` (the request as
> written demands `200`). Lands OG-W3, hub half OG-W6.

**SEC-03 (blocking).** "Checked when present" is the exploit: browsers always
send `Origin` on POST, so "absent" means "not a browser" — precisely the
sibling-container actor. There is no cookie and no session
(`grep -ci cookie|session spec/orchestrator_gui.spec` → 0), so the live vectors
are header-less clients and DNS rebinding, where `Origin` and `Host` both carry
the attacker's name. The request carries no `Host` rule at all.
> **R-OG-8.7** Every state-changing request SHALL carry a `Host` and an `Origin`
> header equal to the configured loopback origin, and a request with either
> header absent SHALL be refused.
> *Check:* a valid token with `-H 'Origin:'` → `403`; `-H 'Host: evil.example'`
> → `403`. Lands OG-W3.

**SEC-04 (blocking).** Two redaction implementations exist: `transcripts`
(**9** names, authority-derived) and `achat/monitoring/redact.py` (**19**).
Probes: `transcripts.redact({'private_key':..})`, `{'pwd':..}`,
`{'session_key':..}` return the value **unmasked**; `redact.py` masks them. Both
leave `'my password is SYNTH-I'` and `'token SYNTH-F'` unmasked. "Redact at write
and at read" is therefore true only for whichever module the web layer happens to
import.
> **R-OG-8.8** The web layer SHALL import only `transcripts.redact`/`redact_text`,
> apply it at write time to every persisted row (transcript, audit, answer) and at
> read time to every response including `raw`; no response body, error body, log
> line or token response SHALL contain a secret value or the submitted token, and
> the audit row SHALL record only the option number and a sha256 prefix of at most
> 16 hex characters.
> *Check:* `-B -c "from orchestration import transcripts as t;
> print(t.redact({'private_key':'SYNTH'}))"` → `***REDACTED***` (today `SYNTH`).
> Lands OG-W2 and OG-W6.

**SEC-05 (blocking).** `git ls-files | grep -ciE 'dockerfile|compose|\.dockerignore'`
→ 0; `find . -maxdepth 3 -name '*.whl'` outside `.venv`/`build` → empty. The
"vendored wheels" claim has no artifact in the tree and no need: `state.py`,
`views.py` and `transcripts.py` import only the standard library, and
`ruamel.yaml` is reached only from `acpgen/yaml_io.py`.
> **R-OG-4.8** The Dockerfile SHALL `USER` a non-root uid, SHALL NOT run
> `pip install`, SHALL `COPY` the source read-only with
> `PYTHONDONTWRITEBYTECODE=1`, `EXPOSE` only 8080, and `docker inspect` of the
> image and of the running container SHALL show no environment variable whose
> name matches the `R-A-03` key set and no credential in any layer.
> *Check:* `grep -ci 'pip install' Dockerfile` → 0; the inspect env filtered on
> the key set → 0. Lands OG-W1a.

**SEC-06 (blocking).** `R-OG-7.3` writes `agents/<id>.md`. **Refused**: the
profiles are the gatekeeping text, the gate that reads them is the one that would
have blocked the write, and a token mintable without authentication is no
compensating control. A reviewed change on a task branch, through git, is the
only acceptable path.
> **R-OG-7.5** The component SHALL NOT write any file under `agents/` or `spec/`;
> both SHALL be mounted read-only and the profile view SHALL be GET-only.
> *Check:* `git diff --stat agents/ spec/` after exercising every route → empty.
> Lands OG-W4 (drop the route).

**SEC-07 (blocking).** `Store.__init__` (`state.py:67-72`) always `mkdir`s and
`executescript`s the DDL: no `mode=ro`, no `query_only` anywhere in
`orchestration/`. With the `:ro` mount every GET fails, so the read surface can
only work on a writable volume — the same directory `state.py:66` annotates as
holding bearer-token hashes.
> **R-OG-8.9** Read routes SHALL open the state database read-only (`mode=ro`)
> and SHALL exit 1 with one sanitized `Error: ` line when the schema is not
> migrated; only the mutating handler SHALL open it read-write, and the writable
> volume SHALL lie outside the repository tree with mode `0700`.
> *Check:* the image with a `:ro` mount and a migrated store answers `/api/runs`;
> `ls -ld` the volume → `drwx------`. Lands OG-W1b.

### 6.3 Verdict

Withheld. Refused to land: `OG-W1b` (SEC-01, SEC-07), `OG-W2` (SEC-04), `OG-W3`
(SEC-02, SEC-03), `OG-W4`'s draft route (SEC-06), `OG-W6` (SEC-02 hub scope,
SEC-04 audit), and `OG-W1a` until SEC-05 has a Dockerfile to measure. Not
assessed: image hardening and the healthcheck (no Dockerfile tracked); direct
NVD/GHSA/OSV/KEV API queries (the sandbox reaches only the search connector) —
re-run `agents/itso.md` section 1 at the landing commit; hub identity and
authentication (the request names the "paradous hub" but defines no credential, so
the external boundary is unmodelled); TLS (0 occurrences, acceptable only if
SEC-01 and SEC-03 hold); WCAG (the designer's dimension).

---

## 7. Developer (`developer`) — feasibility

**DV-01 — blocking: the static scans forbid the web server's own imports.**
`test_static_scans` → `Ran 12 … OK`; `NETWORK_MODULES` asserted empty under
`orchestration/` (`:80`), `SIGNAL_MODULES = {"orchestration/control.py"}` (`:23`,
`:59`). `http.server`, `socketserver`, `socket` and `signal` all land outside both
sets, in the very tree the architect's placement binds.
> **R-DV-01.1** The network-import scan SHALL be an allowlist whose only entries
> are the modules under `orchestration/web/`, and the signal-import scan SHALL
> admit exactly `orchestration/control.py` plus the single web module that
> installs the termination handler.
> *Check:* `… -m unittest test_static_scans` green with the widened constants, red
> with today's — network side OG-W1a, signal side OG-W5.

**DV-02 — blocking: the reusable gate may not be imported.** `acpgen/gui.py` (439
lines) already implements port validation, loopback bind, `Host` check, per-run
token via `hmac.compare_digest`, static refusals and a closed-listener assertion,
and `test_static_scans.py:104` asserts `acpgen` is never imported from
`orchestration/`. Duplication is a rule collision, not a coding preference.
> **R-DV-02.1** The request gate SHALL exist once in the tree as a
> standard-library-only first-party module that both HTTP surfaces import;
> `orchestration` SHALL NOT re-implement host, token and refusal handling.
> *Check:* `grep -rn "hmac.compare_digest" acpgen orchestration | cut -d: -f1 |
> sort -u` prints exactly one definition site. Lands OG-W1a.

**DV-03 — blocking: the pinned skip set.**
`tests/test_orchestration_transcripts.py:742-771` pins `SKIPPED_TESTS` (11 ids)
and `DECLARED_SKIP_COUNT = 11` by set equality, and asserts three distinct
reasons. Whole suite measured: `Ran 1419 tests … OK (skipped=11)` in 58.4 s (52
modules).
> **R-DV-03.1** A task that introduces an environment-gated skip SHALL re-measure
> and re-declare the pinned skip set and its reason count in the same commit.
> *Check:* the `SkipSetTest` class green after re-pinning — OG-W1a, then each
> increment that adds a row.

**DV-04 — blocking: `R-OG-4.1` is not satisfiable on this host as worded.**
`ls build/wheels` → `acpgen-2.3.0-py3-none-any.whl` only (16 K, 13 entries, no
`orchestration/`); `requirements.lock` is the win64/CPython-3.14.7 resolution; no
Dockerfile and no `.dockerignore` anywhere; `docker images | grep ^python` →
3.11-slim, 3.12-slim, 3.12-alpine, 3.12-bookworm (3.14-slim absent, 407 images,
daemon 29.9.3).
> **R-DV-04.1** The Dockerfile SHALL build with no network access from a base
> image measured present in the local store and from application files copied out
> of the worktree; until `python:3.14-slim` is measured present, the base image
> SHALL be `python:3.12-slim`.
> *Check:* `docker build --network=none -t acpgen-gui . && docker run --rm
> acpgen-gui python -c "import orchestration"` exits 0 — OG-W5,
> environment-gated.

**DV-05 — blocking: no read-only store path exists.** `sqlite3.connect('file:…?mode=ro')`
succeeds on an existing file, then DDL returns `attempt to write a readonly
database`; `state.py:62-74` does `mkdir`, `chmod 0700`, connect, `chmod 0600`,
DDL. The read path needs a distinct reader, ≈40–60 lines plus tests.
> **R-DV-05.1** The read path SHALL open an already-migrated store without
> executing any DDL or `chmod`, and SHALL fail with one `Error: ` line when the
> store needs migration.
> *Check:* a `mode=ro` URI store seeded by `Store` serves `GET /api/runs` without
> a write — OG-W1b.

**DV-06 — sizing (effort, not a rule).** W1a ≈350–450 lines (server + gate + two
pages, reusing `views.runs_text/status_lines/history_text`) plus ≈300 test lines;
W2 ≈90–120 (reuses `views.transcript_text:135`, `transcripts.rotate_transcripts:649`,
`views.rotate_text:303`, `mcp._call_tool:229`, and needs the public wrapper) —
lowest risk; W3 ≈180–220 (reuses `Store.issue_token:568`, `consume_token:582`; new
Origin check); W4 ≈150 but **no data source exists**, and `agents/`/`AGENTS.md`
sit outside any image; W5 ≈60; W6 ≈400+ (new tables plus a `consume_hub_token`
mirroring `consume_sandbox_token:631`). The real risk is W4 and W6 — absent data
— not the HTTP plumbing.

**DV-07 — testability on this host (measured).** In-process loopback HTTP works
(`ThreadingHTTPServer(('127.0.0.1',0))`, one GET → `200`, 1696 bytes, clean
shutdown), so checks run in-process on an ephemeral port with no subprocess.
`os.chmod(f, 0o600)` → `S_IMODE` reports `0o666` (POSIX-only; use the existing
`posix_modes_available()` idiom from `tests/test_achat_permissions.py:82`).
`os.replace` works (source gone, target intact). `signal.SIGTERM` is 15 but
delivery is `TerminateProcess`: a child with a handler returned `15` and the
handler never ran, so the SIGTERM check is container-scoped. Fixture: extend
`tests/support/renderer_fixtures.py:165 seeded_run()` (drives the real `Store`,
already imported by ten orchestration modules), so no new skip is needed.

**DV-08 — packaging confirmed.** `tests/test_suite_size.py` first-party set =
pyproject include ∪ `{"orchestration","support"}`; a top-level `web/` package
reddens it, `orchestration/web/` does not. `test_acpgen_packaging.py:205` pins
`scripts` equality (no new console script). `test_runner_parity.py` requires both
runners to collect each new module identically.

**Sequencing.** The shortest runnable path is W1a on a seeded temporary
workspace, an ephemeral port and one HTML page. Dependencies refused to be
inverted: the read-only reader before any page is wired; the question/audit
tables before W6; the consolidated gate before the second surface copies it. The
plan did ask for work before its prerequisite twice — W1a's read-only mount before
the mount decision, and W6's answer route before any question is persisted.

Could not assess: the split between `OG-W1a` and `OG-W1b` (not stated in the
brief; mapped as server shell versus reader, marked inference); the design gates
on new HTML assets; whether an operator accepts a 3.12 runtime; hub token scope
semantics.

---

## 8. Tester (`tester`) — acceptance and verification

Baseline: `git rev-parse HEAD` → `d0341de`. Full suite `Ran 1419 tests … OK
(skipped=11)` in 70.359 s (the developer's 58.4 s not reproduced); design pair
`Ran 54 … OK`; authority pin current; the request blob has **no** pin constant.

The matrix (`AC-01`…`AC-27`) is carried in the plan (`§5`), with the tester's
commands and expected values unchanged. Two rows are reconciled there and not
here: `AC-03`/`AC-04` are written against the **page** surface (`GET`/`HEAD`
only, 405 with `Allow`, V11 headers) because the authority's V10/V12 govern
`acpgen gui`, while the `/api/` namespace answers only its declared methods —
that reconciliation is `MD-2`/`A12`, not a tester decision.

### 8.1 Planted controls (one per check)

AC-01 bind `0.0.0.0` → red. AC-02 send no `Host` → red. **AC-03 must assert the
exact `405`** — a default handler answers **501**, so "not 200" survives (`T-05`).
AC-04 drop a header → red. AC-05 inject `https://` → red. AC-06 raise
`WorkflowError(str(path))` → red. AC-07 skip `server_close()` → red. **AC-08: a
bare-string import probe returns `[]` while the tuple form returns `['gui.py']` —
a measured false green (`T-06`)**; the control asserts the tuple form. AC-09…AC-14
and AC-16…AC-21, AC-25: echo the store row, drop the redaction gate, reuse a
consumed token, or append the raw value to the audit log → red. AC-15 `chmod
0o644` → AST control red. AC-23 no handler → red on the direct-call proxy.
AC-24 `FROM python:3.14` or `USER root` in a fixture Dockerfile → red.

### 8.2 Host constraints and findings

- Skip pin: `tests/test_orchestration_transcripts.py:742` `SKIPPED_TESTS` (11
  ids), `DECLARED_SKIP_COUNT = 11`, three distinct reasons, asserted by **set
  equality at load time** (`test_the_declared_set_is_the_measured_set`). A
  `@unittest.skipIf` in any new web test reddens it. **Declaration rule:** never
  decorate; put gated checks in non-`test_*` scripts (discovery is `test_*.py`,
  `MEASURE_COMMAND` line 775; precedents `build/control_t6.py`,
  `build/measure_t6.py`), and pin the gate positively in a discovered test so a
  POSIX host reddens and forces re-measurement instead of a silent pass.
- Loopback HTTP in-process works (ephemeral port, GET 200, `shutdown()` leaves
  the thread dead). `signal.SIGTERM` to a child with a handler: the handler never
  ran. `os.chmod` `0o600` → **`0o666`**, `0o400` → `0o444`; and `os.replace` onto
  an `0o444` target raises `PermissionError [WinError 5]` (`T-02`: fixtures must
  not make a state file read-only before replacing it). `os.replace` on a
  writable target: readback ok.
- Fixtures: `tests/support/renderer_fixtures.seeded_run(root)` builds a real
  run/attempt/transcript through `Store` (`{root, directory, run, step, attempt,
  path}`); `tests/support/seed.py` is `achat`-only and not reusable; OD rows need
  the DBA's `interrogations` DDL.

Findings refused to sign: **T-01** no `@unittest.skip` in new modules
(*Check:* `grep -rn "skipIf\|skipUnless\|skipTest" tests/test_orchestration_web*.py`
returns nothing); **T-02** fixtures never chmod a state file read-only (*Check:*
`os.replace` readback passes); **T-03** `R-OG-8.3`'s `0600` is unprovable here, the
row must read `proxy` + `blocked (BLK-POSIX-MODE)`; **T-04** `R-OG-4.4` likewise,
`docker stop` is not a check on this host; **T-05** 405 asserted exactly, never
"not 200" (the 501 trap); **T-06** scans must pass tuples (*Check:* the bare-string
control reddens); **T-08** no verification against a moving worktree —
`git status --porcelain` must be empty at the recorded SHA, and a concurrent
writer was observed editing `docs/plans/achat-web-cli-*.md` during this pass.

### 8.3 Refusals

| Request | Condition | Status | Body | Sanitization |
| --- | --- | --- | --- | --- |
| any path | `Host` not `127.0.0.1:<p>`/`localhost:<p>` | 403 | `^403$` | no state dir, no `\`, no `C:`, no `sqlite` |
| any method | outside the declared set | 405 | `^405$` | `Allow` present |
| unknown path | — | 404 | `^404$` | no path echo |
| `POST /api/runs/{id}/stop` | token absent/expired/reused | 403 | `^403$` | token absent from body and log |
| `POST /api/tokens` | `confirm` absent | 400 | `^400$` | no minted token |
| mutating POST | `Origin` missing/mismatched | 403 | `^403$` | — |
| read route | store not migrated | 503 | `^503$` | `no such table` never echoed |
| startup | no state mount | exit 1 | `^Error: [^/]*$` | no path |

### 8.4 Accessibility checks a non-browser tester can run

Accepted: `aria-live` count == 1, `position:\s*fixed` == 0, `role="alert"` == 0.
Tightened: `:focus-visible` present **and** `outline: none` unaccompanied by a
replacement rule is red; no `tabindex="-1"` on an interactive element; `lang="en"`
chrome with exactly one `lang="fr"` subtree containing every non-ASCII codepoint;
one pause control, `setInterval` only in `app.js` with its interval read from one
constant. Rejected: any claim of contrast, 200 % text, 320 px reflow or
screen-reader traversal — they stay `blocked (BLK-WEB-RENDER)`.

### 8.5 Protocol

The tester verifies the **synchronized commit** (task branch after merging
`origin/<default>`), recording `git rev-parse HEAD`, both blob pairs
(`sha256` + `wc -l`), the full-suite count and duration, and the design pair —
independently, in a separate session from the ITSO, on the same SHA.
Re-verification triggers: a spec blob change (a re-pin voids the results), a new
skip, a route-table or contract change, the design landing, and any change to
`tests/support/staticscan.py`.

---

## 9. Documentalist (`documentalist`) — documentation

Observed during the pass: the worktree was **not** clean —
`git status --porcelain` reported `M docs/plans/achat-web-cli-{contributions,plan}.md`
(or, minutes earlier, additionally `M CHANGELOG.md` and two untracked
`docs/plans/acpgen-v2.3.0-release-*.md`), i.e. a concurrent writer is active in
this worktree. Authority blob `5364a72a…`/3251 on disk and committed;
`test_release_docs test_design_checklist test_design_asbuilt` → 73 tests, OK,
0.41 s.

**DOC-01 (blocking, OG-W1a).** No note names this console (`ls docs/tasks/` → 47
files).
> Each increment SHALL land one note whose writer is never its reviewer, and the
> note SHALL carry one register row per `R-OG` id it claims, each row a command
> with its observed value or `blocked (<CODE>)`; no note SHALL carry the word
> "conforms".
> *Check:* `grep -cE '^\| `R-OG-[0-9]+\.[0-9]+`' docs/tasks/og-w1a.md` ≥ the ids
> the note declares; `grep -c conforms docs/tasks/og-*.md` → 0.

Skeleton (the intersection of `docs/tasks/achat-monitoring.md` §§1-10 and
`docs/tasks/acpgen-v2.3.0.md` §§1-8): 1 user-visible change (with ids), 2 how to
try it (preview under `build/previews/`, command, expected result), 3 conformance
register, 4 verification evidence (host, commit, command), 5 documentation
pointers moved, 6 changelog entry as landed, 7 decisions and bypassed findings,
8 authority pin record, 9 known limitations, 10 what the note does not claim.
Pairs: `og-w1a`, `og-w1b`, `og-w2`, `og-w3`, `og-w5`, `og-w6` writer developer /
reviewer documentalist; `og-w4` writer developer / reviewers documentalist +
product_designer; `docs/tasks/orchestrator-gui.md` writer documentalist /
reviewers team_lead + itso. Pin record (`docs/tasks/spec-blob-pin.md` §5 step 5):
`git rev-parse HEAD`, both `sha256` and both line counts, and
differs-from-previous-pin **per blob**, with the constants and `PINNED_COMMIT` in
the same landing. Every shared file to edit is LF (`grep -c $'\r'` → 0 for
`CHANGELOG.md`, `docs/README.md`, `docs/monitoring.md`, `docs/orchestration.md`,
`README.md`, `docs/design/README.md`); `docs/tasks/acpgen-v2.3.0.md` is CRLF on
1359/1359 lines and must not be converted.

**DOC-02 (blocking, OG-W1a).** Two carriers already say the opposite of what W1a
builds: `docs/monitoring.md:191` "The console keeps no web interface of its own",
and `tests/test_static_scans.py:80` asserts the empty network set.
> No page SHALL state that the console has no network listener once a module under
> `orchestration/` binds a port; the note SHALL name that module and the landing
> that permits the import.
> *Check:* `grep -rn 'no network listener\|keeps no web interface' docs/ README.md`
> → only hits whose paragraph names both.

**DOC-03 (blocking, OG-W1a).** `docs/README.md:12` says "local GUI" and
`CHANGELOG.md:20` describes v1.0's tkinter window, while the request declares
`Component version v1.2` and a container-served HTML deliverable.
> Every carrier SHALL describe the component as its `Component version` row
> states, or cite it as non-governing for `v2.3.0`.
> *Check:* `grep -c 'local tkinter GUI\|local GUI' docs/README.md CHANGELOG.md` →
> `0 0`.

**DOC-04 (blocking, OG-W4).** `R-OG-6.3` renders the OD follow-up report and no
carrier exists (`grep -rn 'determine before next run'` → the role files,
`AGENTS.md`, `CHANGELOG.md`, `spec/` only; `agents/team_lead.md:54` says "stored
with the run state and in the task note"; `state.py:78-122` creates no decision or
OD table).
> The report SHALL have one repository path named before the route lands, and the
> route SHALL read that path.
> *Check:* the path appears once in the plan and `test -f` succeeds.

**DOC-05 (blocking, OG-W6).** `R-OG-10.4`'s register rows have no machine-readable
carrier: closure `D-10`; `SE-2` residual (3) "rule 8's reservation record has no
machine-readable mechanism"; `agents/team_lead.md:101` names exactly two written
carriers — the run's request text (`runs.request`) and the closure note's
per-landing table (`docs/tasks/acpgen-v2.3.0-closure.md` §2, 11 rows, a
`Reservation` column).
> `GET /api/hub/jobs` SHALL read those carriers only, and SHALL answer the
> register field as the literal `unavailable` — never `[]` — when a carrier is
> absent.
> *Check:* a seeded store with no register row reads `unavailable`.

**DOC-06 (advisory).** `spec/orchestrator_gui.spec` is outside the pin: the pin
test covers the authority and `monitoring.spec` only, so 15 570 bytes of request
text have no pinned blob. Note it; do not invent a constant.

**DOC-07 (advisory).** A sixth `docs/design/` page may carry no `surface:` marker
— `test_design_checklist.py:387` pins the count at five and every non-index page
must carry exactly one `Derived from:` resolving to one authority heading (line
493); under `as-built/` the seven-marker dict (`test_design_asbuilt.py:48`) must
move in the same commit. The designer owns the page; the documentalist owns the
index rows.

**DOC-08 (blocking, end of run).** `AGENTS.md`'s end-of-run paragraph says "ten
`agents/` role profiles"; `ls agents/*.md` → **11**.

### 9.1 Indexes, changelog, version, report

- `docs/README.md`: rewrite the request row (line 12) and insert a design row after
  the command-line monitoring row (line 19) — the file has no design row today.
- `docs/monitoring.md`: new `## Web console` after `## Local desktop GUI (L5)`
  (ends line 191), before `## Tests` (line 193), plus one `## Related` bullet.
  `tests/test_release_docs.py` asserts this file contains `prove what ran` and
  slices `CHANGELOG.md` by `## [Unreleased]`, `### Added`, `### Changed`,
  `### Security`.
- `docs/orchestration.md`: new section between `## Monitoring GUI (L5)` (ends line
  405) and the long-run section (line 407), plus a `## Related` bullet; `README.md`
  lines 204-207 already describe `gui` as "serves a loopback-only web front end".
- `CHANGELOG.md`: one `## [Unreleased]` block (lines 7-1119); first-occurrence
  categories `Added` (9), `Changed` (183), `Fixed` (373), `Removed` (492),
  `Security` (506). New bullets go at the **top of each existing first block** — a
  new category heading before `### Changed` re-slices the regions the test reads.
  Categories: `Added` (per increment), `Changed` (index rows, page sections),
  `Security` (tokens, redaction, mount), and `Security` must keep the authority and
  `SE-2` in its region. Phrasing: `(source: spec/orchestrator_gui.spec, component
  v1.2, non-governing for v2.3.0 pending the operator's ruling)`.
- Register: the written carriers only; one append-only `## 7` table per note
  (`id | kind | owner | reopen condition | carrier`) and, if a single file is
  wanted, a new `docs/tasks/register.md` whose rows are compiled from those tables
  by one writer who only adds rows.
- No `docs/releases/v1.2.md`: `docs/releases/v2.3.0.md` exists and
  `delivery.spec_release('.')` → `v2.3.0` (asserted by `test_release_docs.py:156`);
  authority §20 `V1`/`V2` make one release version with component rows only. End
  of run, the documentalist writes the new Part A section (ACP flow: intake,
  clarification loop, phase sequence, fan-out; the **eleven** profiles with their
  gated dimensions; the console verbs; the Part C pointer; this component's pointer
  as non-governing until the operator rules), then re-pins and records that the
  ITSO verdict is owed at the new blob (`grep -c 'ACP flow'
  spec/acpgen_and_monitor.spec` → 0 today).
- OD report: `docs/tasks/<run>-od-report.md`, one row per OD (question, answer,
  determining rule or role, clauses modified), header line "Determine before next
  run", compiled by the documentalist from the Lead's rulings and bypassed
  findings, consumed by the spec_specialist.

Refused: any claim that this component is in force, any "no network listener"
claim, any verdict at `5364a72a…`/3251, any rendered-contrast claim
(`BLK-WEB-RENDER`), and any Docker runtime result — `docker` is outside the
documentalist's allowed commands, so `R-OG-4.1`/`4.4` stay
`blocked (DOC-NO-RUNTIME)`. Needed before writing: the module that binds and its
scan landing plus preview paths (developer); the page set and which page carries
which marker (product_designer); the acceptance command and observed result per
increment (tester); which sentences the ITSO's re-issued verdict covers (itso); the
register and OD-report rows with their ids (team_lead); confirmation that `A1`-`A10`
landed (spec_specialist).

**No impact** on Oracle, RDV/DWH or `acpgen`/Part B documentation, on
`docs/releases/`, or on Part C content.

---

## 10. Product Designer (`product_designer`) — UX and accessibility

Basis: `cd tests && … -m unittest test_design_checklist test_design_asbuilt` →
`Ran 54 … OK`; `ls orchestration/web` → no such directory, so every pixel is
intent, not observation; `grep -rn recommended orchestration/*.py | wc -l` → 0;
`grep -c "<script" acpgen/gui.py` → 0 with authority V12 forbidding a script on
those pages, so this UI must not be served by `acpgen/gui.py`.

### 10.1 Page inventory

```text
+ pin: moved (re-pin required) | refreshed 12:03:44 | [Pause refresh]      +
| runs (18rem)      | selected run R-0007 running phase implement          |
| R-0007 running    | steps: step | status | attempt | timestamp           |
| R-0006 stopped    | OD panel — display only                              |
| "No runs."        | transcript (redacted, last 200 lines)                |
```

`/` answers "what runs, which step, what needs me, what did it say" and carries
the run list, the selected-run header, the steps table, the OD panel, the
transcript and the pin strip. `/profiles` and `/od-report` are separate views
because they are run-independent, and eleven files of prose would push the steps
table off a 320 px screen. Progressive disclosure: steps always visible; the
transcript behind `<details>`, open by default only on error.

### 10.2 Findings

**PD-01 (blocking).** "Visually marked and default-focused" is half right and half
a defect: marking must be **text** (1.4.1 forbids meaning by colour and `R-OG-4.5`
repeats it), and default focus is an action affordance on a panel `R-OG-6.2`
declares display-only, while 3.2.1 treats a programmatic focus move as a context
change the operator did not ask for.
> **OG-PD-1 (MUST)** The pending-OD panel SHALL be a non-interactive labelled
> region in which the recommended option carries the visible text `recommended` in
> its own label and no option receives programmatic focus, Enter or Escape having
> no effect there.
> *Check:* `grep -nE 'tabindex|<button|autofocus|\.focus\(\)'
> orchestration/web/assets/{index.html,app.js}` finds no hit inside the OD region;
> a seeded OD shows the word on exactly one option. Lands OG-W4.

**PD-02 (blocking).** A 1 s auto-refresh that starts on load and lasts over five
seconds is exactly what 2.2.2 covers, and silence matters as much as the pause: a
live region on the whole status block would announce a timestamp every second and
make the page unusable with a screen reader.
> **OG-PD-2 (MUST)** The auto-refreshing page SHALL expose a persistent control
> that pauses and resumes the refresh, and SHALL announce nothing on a refresh that
> changes no step status; changes SHALL be announced through one
> `aria-live="polite"` region that never carries the refresh timestamp.
> *Check:* `grep -c 'aria-live="polite"' index.html` → 1; `setInterval` gated by
> one `paused` flag the control toggles. Lands OG-W1a.

**PD-03 (blocking).** `R-OG-4.5`'s check ("a keyboard-only pass recorded in the
task note") is not runnable. Each requirement maps to an existing checklist row
with a structural check:

| Requirement | Row | Check a tester runs |
| --- | --- | --- |
| tab order = visual order | 2.4.3 | document order of `a`/`button`/`input`/`summary` read once by eye |
| focus visible | 2.4.7 | `:focus-visible` rule with outline ≥ 2 px (`grep -c ':focus-visible' app.css`) |
| focus not obscured | 2.4.11 | `position:\s*fixed` → 0 under the focus ring |
| contrast | 1.4.3, 1.4.11 | in-process WCAG ratio over the `--fg`/`--bg` tokens — **proxy** only |
| zoom to 200 %, 320 px | 1.4.4, 1.4.10 | no fixed `px` font sizes or ≥ 3-digit min widths; type in `rem` |
| target size ≥ 24 px (profile 44 px) | 2.5.8 | one `--control-min: 44px` token used by every control rule |
| no meaning by colour | 1.4.1 | every status word renders text beside any class |
| error identification | 3.3.1, 3.3.3 | refusals render `Error: …` plus the next command |

> **OG-PD-3 (MUST)** Every accessibility requirement of `R-OG-4.5` SHALL carry, in
> the task note, one recorded structural check of the shipped
> `index.html`/`app.css`/`app.js`, and no rendered subject of `BLK-WEB-RENDER`
> SHALL be claimed as met.
> *Check:* one line per row above with its command and observed value. Lands
> OG-W1a.

**PD-04 (blocking).** The design machinery is hard-wired to five surfaces
(`grep -rh "^surface:" docs/design/*.md | wc -l` → 5; `SURFACE_PAGES` 5,
`AS_BUILT_PAGES` 7, `EXPECTED_FILES` 17, `COMPONENT_NAMES` 16, 56 checklist rows).
A sixth surface reddens three assertions unless registered in one landing.
Locators resolve only against the authority, so a page may not cite this request;
`### 16.4 Visual design and accessibility (normative)` is unique and is the honest
norm home. New files: `docs/design/orchestrator-gui.md` (`surface:
orchestrator-gui`, one `Derived from:`), `docs/design/as-built/orchestrator-gui.md`
(`as-built:` marker, every fence line byte-identical to a line of a `SOURCE_NOTES`
task note or `demo/expected/`), `demo/expected/17-…html` and `18-…json`. Edits: the
three test constants, `COMPONENT_NAMES`/`component-inventory.md` (`pin-banner`,
`od-panel`, `od-option`, `steps-table`, `live-region`, `view-link`), checklist rows
`2.2.2` and `4.1.3` (today "no auto-updating content" and "no live region … none
may be introduced", both false here), measurements `M14`–`M16`, and rows `1.4.1`
and `3.1.2` re-derived.
> **OG-PD-4 (MUST)** The landing that ships this component SHALL register its
> sixth `docs/design/` intent page, its as-built page, its demo captures, its
> component rows and its re-derived checklist rows in the same commit.
> *Check:* the design pair `OK` on that commit with the marker count moved from 5
> to 6 in the same diff. Lands OG-W4 and the design task.

**PD-05 (blocking).** Chrome and committed content stay English
(`AGENTS.md`, "Language"), but `agents/team_lead.md` rule 6 and
`agents/operator_delegate.md` rule 5 put OD and clarification question text in
**French** — the only French on the page is quoted flow content, and WCAG 3.1.2
then binds while the checklist row still reads "one language throughout, English".
> **OG-PD-5 (MUST)** Every UI string SHALL be English except the verbatim OD and
> clarification text, which SHALL render in an element carrying `lang="fr"`.
> *Check:* at least one `lang="fr"` and non-ASCII codepoints only inside that
> subtree. Lands OG-W4.

**PD-06 (minor, no rule).** 11 profile files against 10 gatekeeping rows: the
eleventh renders `not listed in the gatekeeping table` as text, never blank, never
dimmed.

### 10.3 Refusals and scope

Refused: colour-only status; a modal for the OD panel (2.1.2 trap, and `R-OG-6.2`
makes it display-only); icons or glyph marks (plain-ASCII project rule, V12); a
dark-only palette; focus stealing on refresh; and asserting any `BLK-WEB-RENDER`
subject as met. Out of scope: shell and module placement (architect), CSP and
header ownership, the route table, the Dockerfile and the base-image choice —
**no design impact** from 3.14-slim versus 3.12-slim, which changes no visible
state. No dimension is untouched: the design impact of this request is material.

Not assessed: no page exists to render, so contrast, focus ring, 200 % zoom, 320 px
reflow and screen-reader traversal stay blocked and the token checks are proxies;
OD panel states beyond the empty state are unassessable while `recommended` has
count 0 in the code; whether any mutating control appears at all depends on the
mount decision, and the hub decision decides whether `/` carries an answer
affordance the designer would refuse on `R-OG-6.2` grounds.

---

## 11. Plan-review pass (revision v2, 2026-12-06)

Eight seats re-read revision v1 at `54903a7` in three waves: `team_lead`,
`architect`, `itso`, `product_designer`; then `dba_dwh_specialist` and
`spec_specialist` (with the architect and the ITSO continuing); then `tester` and
`developer`. The analyst's, documentalist's and product designer's earlier
findings were re-used rather than re-run. All eight delivered; no role was
unavailable. Finding IDs below are the seats' own except where marked
"numbered by the plan review".

### 11.1 Project Lead (`team_lead`) — reconciliation

**PR-01 — the seven decisions are not operator choices.** Every `MD-*` in
revision v1 carries an endorsed recommendation, so Strict Decision Rules rule 6
resolves it as `auto (recommended, <role>)`; rule 6's last sentence forbids
posing an OD whose recommended option violates an active rule.

**PR-02 — three recommended options violated a rule and were corrected before
posing.** `MD-1` option 1 overrode the architect's then-standing `AR-02`; `MD-5`
option 1 contradicted the developer's `R-DV-04.1`; `MD-7` option 1 contradicted
its own "exists once" rule. All three were re-argued by the seat that owned the
finding rather than voted on.

**PR-03 — five of the seven are authorisations, not choices** (`spec/` write,
capability removal, environment action, rule-1 override, requirement change).
They became `§3.3` of the plan.

**PR-05 — amendment `A2` contradicted four findings.** As recorded it mounted
`/state` read-only and `agents/` read-write, while `AN-01`, `DBA-03`, `DBA-R-04`
and `SEC-06` require the opposite. Corrected by `AR-15` and by the gate's
rewritten `A2`.

**PR-06 — amendment `A5` weakened the clause it repaired.** Its `raw=true`
exemption contradicts `R-OG-8.3`'s own "including under `raw`", `SEC-04`,
`D-OG-07` and AC-12; worse, its existing `*Check:*` asserted the opposite of its
sentence. Rewritten to redact at read time on every route including `raw`.

**PR-07 — two audit carriers, unreconciled.** `DBA-03`'s table versus
`A10`/`AC-25`'s JSONL file. Ruled to the table (`D-OG-14`), which is the only
carrier that can join the answer transaction.

**PR-08 — the bind contradiction was assigned to a decision that cannot decide
it.** The plan's High risk row pointed at `MD-4`, which decides hub identity only;
the operator's own browser case was undecided. Split into `A14` (publish model)
and `MD-4` (hub identity).

**PR-09 — `AGENTS.md` "Planning" audit.** `T-OG-0`, `T-OG-7` and `T-OG-8` carried
no acceptance-check row and no preview/test-steps/expected-result entry. Closed
by AC-28, the `T-OG-7a`/`7b` split and `§8`.

**PR-10** — the pin-findings bullet has no exception clause; the gate's split
ruling (`SS-SEQ-1`) is the reconciliation. **PR-11** — §5's commands were elided;
`P` is now declared once and each command names its class.

**Verdict: not ready to submit until the request-side fold lands and `§3.3`'s
four authorisations are granted. The Lead does not approve implementation.**

### 11.2 Architect (`architect`) — interfaces, second pass

**AR-09 — the publish model (`SEC-01`, `AN-02`, `AR-06`).** `--network host` is
refused (an opt-in Docker Desktop setting on the measured host, no inspectable
`HostIp`, not reversible without changing the operator's command). Branch (b)
adopted: the container entry point binds the literal `0.0.0.0`, publication is
only `-p 127.0.0.1:8080:8080`, and the `Host`/`Origin` allowlist is the
*published* authority. The port must be identical on both sides of the mapping:
an existing `_host_allowed` compares the `Host` port to the bound port
(`acpgen/gui.py:250-260`), so `9090:8080` would refuse every request.
> **`R-OG-4.10`** (new) — the text carried by `A14`.

**AR-10 — the gate cannot exist once.** Measured walls: `orchestration → acpgen`
forbidden (`tests/test_static_scans.py:104`); a new top-level package reddens
`first_party_packages()`; the reverse import breaks the installed wheel (no
wheel carries `orchestration/`); `tests/support` is test-only and a root-level
`support/` would shadow it. Production code may not import `tests.support` at
all.
> **`R-DV-02.2`** (the developer's wording) — exactly two definitions, driven by
> one fixture table in `tests/support/gate_fixtures.py`; the table reuses
> `acpgen.gui.resolve_request(method, host, target, expected_token, port)`'s
> signature so both gates expose the same pure function.

**AR-11 — `shutdown.py`, exit codes and logging move to T-OG-1.** They are
properties of the first server, and AC-08's signal equality cannot go green
while `server.py` has no handler. This also removes the plan's only two-writer
file pair.

**AR-12 — `routes.py` lands complete in T-OG-1**, including `/healthz`; T-OG-4
and T-OG-6 add bodies, never a path. Otherwise T-OG-4 owns views it cannot wire.

**AR-13 — `web/store.py` is the single store interface** (`open_read` `mode=ro`,
`open_write`, one `Store` per request, `try/finally`), owned by T-OG-1 and
consumed by T-OG-3/T-OG-6; the migration predicate is `state.REQUIRED_TABLES`,
owned by T-OG-0.

**AR-15 — `AR-02` withdrawn by its author.** The security intent survives; the
mechanism cannot, because `R-OG-10.3` ("recorded in the run state") and
`DBA-R-04` (one transaction) are satisfiable only inside the one database, and
`consume_token` already wraps validation, action and `tokens.used = 1` in one
`with self.write():` (`state.py:581-600`). One writable mount, `/state`. A second
GUI-owned volume survives only as a post-commit derived copy that no route reads
and no write depends on.

**AR-16 — the CSP and `R-OG-4.6`.** One constant in `gate.py`; CSP is a declared
per-surface divergence (`A12` must cover `V11`, not only `V10`/`V12`). "Static
HTML" is false once the page fetches JSON: the rewritten clause requires one
same-origin script, no inline `<script>`, no `style=` attribute, no event-handler
attribute, and all state through `fetch()` on the same origin.

### 11.3 ITSO (`itso`) — security, second pass

**Advisory consultation completed** (2026-12-06T21:48–21:56Z, search connector
only, no project-internal data). No CPython-stdlib, SQLite or base-image entry in
the Sept-2026 KEV additions, which satisfies `agents/itso.md` §1 for this
component. New constraint: the digest must be CPython ≥ 3.14.7 (CVE-2026-11940).
`wsgiref`/`html.parser` CVEs are unreachable (`grep` → 0). SQLite FTS5
CVE-2026-11822 is non-exploitable here (no virtual table, all statements
parameterised). `http.server` has no `Host` validation of its own, which
reinforces `SEC-03`.

**SEC-08 — the audit framework (`R-OG-10.5` replaced).** One row in the `audit`
table of `state.sqlite3`, no second record; fields `at, route, method,
question_id, answer_option, run_ref (never nulled), outcome, token_prefix`
(≤ 8 lowercase hex of the token's SHA-256); every value through
`transcripts.redact_text` before insert; the `answers` row, its `audit` row and
`tokens.used = 1` commit in one transaction. Measured: a JSONL sink survives a
rolled-back transaction while `tokens.used` stays 0 — the two records disagree.

**SEC-09 — `A2` demanded two mounts, `MD-1` one.** Resolved by `AR-15`.

**SEC-10 — the base image is unscanned and unpinned.** The digest must be
CPython ≥ 3.14.7; `gzip` (used by `R-OG-5.7`) makes zlib reachable, so
CVE-2026-85091's unfixed HIGH must be disproven or the digest changed before
T-OG-5. `python:3.12-slim` measures 0 CRITICAL / 58 HIGH and is not a lower-risk
alternative.

**SEC-12 — the store's custody is unmeasured.** `stat -c '%a'` → `777` on the WSL
view, `icacls` → `BUILTIN\Users:(RX)`, `Authenticated Users:(M)`; `state.py`
requests `0700`/`0600` inside `except OSError: pass`. `R-OG-8.9` must name
properties and evidence, not a location: out of the index, out of the build
context (no `.dockerignore` exists), measured in the container or asserted absent
by ACL, refusal to start otherwise, `blocked (BLK-POSIX-MODE)` when the host
cannot produce it. A gitignored path in the worktree root does meet the commit
and package intent; it fails custody.

**SEC-13** *(numbered by the plan review)* — CSP alone does not stop injected
operator text: every operator-supplied string reaches the DOM only as a text node,
with a static scan over `assets/` and no `'unsafe-inline'`/`'unsafe-eval'`.

**Bind and same-origin.** `SEC-01` is only partly closed by the publish model (a
non-loopback literal inside the namespace is reachable by co-resident containers;
16 measured on this host). `SEC-03` holds and becomes load-bearing: `Host` and
`Origin` are compared exactly, after lowercasing, with no port defaulting and no
prefix matching (the Starlette and Kestra KEVs are that defect class). With
minting removed, a sibling container cannot obtain a token; it can read.

**Verdict stays WITHHELD.** `SEC-01`, `SEC-02`, `SEC-03`, `SEC-04`, `SEC-10` and
`SEC-12` refuse any landing on the text as it stands. Re-issue requires, at the
post-`T-OG-7b` blob: the folded sentences quoted by heading for `Host`/`Origin`,
the `R-A-03` widening, the mount scope, the audit row and the base-image digest;
the container `stat` quadruple `700/600/600/700`; the `icacls` output or a
`blocked (BLK-POSIX-MODE)` row; the scanned-digest record; a dumped route table
proving no token-minting route, no `raw` leak and no write under `agents/` or
`spec/`; and `grep -c acp-orchestrator .dockerignore` ≥ 1.

### 11.4 Product Designer (`product_designer`) — scope-match check

IDs are `PD-R-n`, numbered by the plan review to avoid a collision with the
Project Lead's `PR-n`.

| Item | Scope verdict |
| --- | --- |
| `PD-01` | in scope (`R-OG-6.1`; the "default-focused" correction is the request's own defect) |
| `PD-02` | in scope **through §4.5 only**; its origin clause is §5.2, outside the stated scope — the cross-reference must be declared |
| `PD-03` | in scope; makes `R-OG-4.5`'s check runnable |
| `PD-04` | content in scope; the envelope claim was scope creep into the Project Lead's dimension (`PD-R-01`) |
| `PD-05` | in scope (`AGENTS.md` "Language", `agents/team_lead.md` rule 6) |
| `PD-06` | in scope but landed nowhere in revision v1 (`PD-R-03`) |

**PD-R-01 — `OG-PD-4` restated (blocking).** Merging the registration into
T-OG-4's commit is wrong: `test_design_asbuilt.SOURCE_NOTES` is a literal
five-note tuple whose fence lines must match a note or `demo/expected/`, so a
sixth as-built page needs a capture of the shipped bytes; and
`test_design_checklist.test_a_shipped_surface_is_pinned_and_never_called_unshipped`
requires the page to name its landing task and the word `shipped`. Restated: the
registration set lands in **one commit**, at the landing that completes every
affordance it documents — so T-OG-8 depends on T-OG-1, T-OG-2 and T-OG-4.

**PD-R-03 — AC-21 does not carry `PD-06`.** The row asserted the id set, the file
bytes and the pin banner, not the fallback text for the one id with no
gatekeeping row. Two wordings also competed for that cell (`AN-06`'s "no gated
dimension", `PD-06`'s "not listed in the gatekeeping table"); one string now
wins, `no gated dimension (not listed in the gatekeeping table)`.

**PD-R-04 — the hub page consequence was deferred, not ruled.** `R-OG-10.2`/`10.3`
are JSON routes and create no page affordance — provided no page carries a link
or a control to `/api/hub/**`. AC-20 covered the route table and AC-05 covered
`<form>`/`<img>`, but nothing asserted the page itself; that is `AC-29`.

**PD-R-05 — two views had no page-structure row.** `AC-05` was written for `/`
alone while the inventory declares three views.

**PD-R-06 — AC-26 over-claimed in the restrictive direction.** "each row is
`proxy` or `blocked`, never `measured`" contradicts shipped checklist rows
`1.4.1`, `1.4.5`, `2.3.1`, which are honestly `measured` for the console
surfaces. Restated: no row moves to `measured` for a rendered subject; existing
`measured` rows are preserved and re-derived to name this surface as `proxy` or
`blocked`; `CONFORMANCE_WORD_RE` forbids `met`/`pass`/`conforms` in a re-derived
row; "+ §5 one-liners" names `OG-PD-3`'s table instead.

**No design impact** from the base-image choice (3.14.7-slim versus 3.12-slim
changes no visible state). No item of this contribution sits outside the request's
scope; two in-scope consequences were missing and are now carried by AC-29 and
AC-30.

### 11.5 DBA/DWH Specialist (`dba_dwh_specialist`) — data, second pass

**DBA-R-06 — the audit table wins.** Measured on a copy: a crash injected between
the three writes leaves `answers 0`, `used 0`, and the JSONL sink's appended line
**survives** — the two carriers disagree on exactly the case `DBA-R-04` exists
for. Retention is indefinite; a console verb may export rows as JSONL and prune
only what it has exported. `answers.run_id` and `interrogations.run_id` are
`REFERENCES runs(id) ON DELETE SET NULL` with a never-null `run_ref` beside them
(DBA-03's `audit` DDL lacked the column, so its own `DBA-R-03` was unsatisfied).

**DBA-R-07 — one writable directory, and the read path still works.** `/state`
holds `state.sqlite3`, its rollback journal, `transcripts/**` and the `<run>.lock`
files (`worker_lock` opens them `a+b`). One `mode=ro` reader and one read-write
connection coexist and the reader sees committed writes; the 5533 ms stall
reproduces at 5257 ms and is unchanged by the mount decision. WAL stays refused
for a sharper reason: a `mode=ro` reader on a WAL store **creates** `-wal`/`-shm`,
so a GET would write.

**DBA-R-08 — schema version, owned in two halves.** `USER_VERSION = 1`,
`APPLICATION_ID = 0x4F524348`, stamped and migrated by T-OG-0 (the only writer of
`state.py`); the refusal belongs to T-OG-1's reader through one shared helper. A
pre-existing `(0, 0)` store is migrated by the console and refused `503` by the
read path (a `mode=ro` open cannot stamp); any other pair is refused by both and
never migrated.

**DBA-R-09 — the index belongs to T-OG-0.** T-OG-1 does not own `state.py`.
Accepted evidence is the plan change, not a latency claim: `SCAN attempts` →
`SEARCH attempts USING INDEX attempts_step (run_id=? AND step=?)` with no temp
B-tree. Measured 3.29 → 2.68 ms over 8 steps, 26.5 → 29.8 ms on one fat step — any
latency claim must state the step spread.

**DBA-R-10 — no-impact finding, DWH/Oracle: none.** No Oracle, RDV, `CDC_view` or
`acpgen` artifact is read or written; `orchestration/` imports only the standard
library and `test_static_scans.py:104` forbids importing `acpgen`; the new DDL
lands in a console-local SQLite file with no counterpart in the warehouse. The
finding **lapses** if the audit export, the new tables or any route feeds a mart,
or if the web layer imports `acpgen`, and must then be re-issued.

### 11.6 Spec Specialist (`spec_specialist`) — the gate, second pass

**SS-SEQ-1 — the fold splits.** The request side (`A1`–`A10`, `A14`, `A15`) must
fold **before** submission: no constant names that file, `grep -rn orchestrator_gui
tests/ orchestration/ acpgen/` is empty, no test enumerates `spec/*.spec`, so
`test_spec_blob_pin` stays green and no ITSO verdict is voided. The authority side
(`A11`–`A13`) may defer to `T-OG-7b`: it moves `5364a72a…`/3251, re-pins the
constants and voids the ITSO verdict, which must not happen on the strength of a
plan the operator has not approved.

**The corrected set is `A1`–`A15`, 12 request-side and 3 authority-side.**
`A1` loses its bind sentence to `A14`; `A2` inverts the mount; `A5` removes the
`raw` exemption; `A10` names one table; `A11` must narrow `V7` as well as `V15`,
or it contradicts `A14`; `A12` inherits `V11`; `A15` gives the designer's
correction a spec home, because §0 forbids a proposal overriding a clause "by
itself".

**Budget re-measured.** 34 items, 49 keywords, 33 `*Check:*` lines — all three
confirmed. The draft's "16 checks with no runnable command" is not reproducible:
with the rule "a check naming a pasteable invocation", **30 of 33** name none
(27 of 33 if the four console verbs count). Rules without a check → 0; a
placeholder such as `R-OG-12.1` would have made one.

**Verdict: WITHHELD.** It passes only when the 12 request-side amendments land in
one write; §0's own `SHALL NOT` and §11's six ID-less bullets carry IDs or are
demoted; every `*Check:*` names a pasteable command with an expected observable
or declares `blocked (<CODE>)`; §2 marks `spec/monitoring.spec` §6 superseded
(`SS-09`, for the Project Lead); and the gate is re-issued at the new blob.

### 11.7 Tester (`tester`) — the matrix after the reconciliation

Five rows changed, four added; **31 total**. `AC-01` rewritten to two declared
literals and the published authority — its old assertion
`server_address[0] == "127.0.0.1"` is a **false red on a correct container
implementation**, recorded as a retired anti-pattern. `AC-04` rewritten to the
eight-directive CSP as one constant, with the two surfaces asserted by AST read of
both constants and never an import (the forbidden edge stays uncrossed). `AC-16`
retargets to the console `issue-token` verb; `AC-25` to the audit table; `AC-05`
to the served page. `AC-28` (T-OG-0 carrier, schema stamp, index plan), `AC-29`
(three page views, zero `/api/hub` affordance), `AC-30` (text nodes only,
escaped payload), `AC-31` (no minting route, 404 exactly) are new.

**Host-gated rows stay scripts, pinned positively.** `build/check_modes.py`,
`build/check_sigterm.py`, `build/check_image.py`, each paired with a discovered
test that asserts the host's *inability* (`posix_modes_available()` false,
SIGTERM undeliverable, no buildable base image), so a POSIX host reddens and
forces re-measurement instead of passing silently. Helper
`tests/support/hostprobe.py`; no `@unittest.skip*` anywhere in
`tests/test_orchestration_web*.py` (the skip pin is a set equality on 11 ids).

**Carried, not decided:** the audit prefix must be pinned at 8 hex (16 is the
other reading); any rule or doc still describing a JSONL audit file is stale; the
index and `user_version` belong in the DDL rulings, not only in tests.

### 11.8 Developer (`developer`) — feasibility after the rulings

**`DV-R-01` — ownership confirmed, four corrections.** `shutdown.py` in T-OG-1
removes the plan's only shared-file concurrency constraint. `GET /healthz` is a
row of T-OG-1's route table, else T-OG-5 writes `routes.py`. `orchestration/agents.py`
is the *process* scanner, not a profile reader, so `/profiles` is T-OG-1's and
`/od-report` alone is appended by T-OG-4. The migration predicate is
`state.REQUIRED_TABLES` in T-OG-0, read by `web/store.py`.

**`R-DV-04.2` — the base image, superseding `R-DV-04.1`.** `FROM
python:3.14.7-slim@sha256:<64 hex>`, never a moving tag; the tag→digest
resolution recorded in `docs/tasks/og-image.md` with command, date and the
`linux/amd64` digest. Measured without a pull: index `sha256:51dafde8…`,
`linux/amd64` `sha256:7bf6c311…ab6d`. Absence from the local store is not absence
of the tag; the old "hold at 3.12-slim" wording is retired. A **scan** cannot be
produced by this role (no scanner on the host, and a scanner runs as a container),
so the wording reads *pin proven, scan owed at T-OG-5*, with the named command.

**`DV-R-04` — minting leaves the HTTP surface.** `run_id = 'hub:<question id>'`
is not enough: `issue_token` begins `self.run(run_id)` and `consume_token` refuses
actions outside stop/resume/retry. Needed: `issue_hub_token`/`consume_hub_token`
mirroring `issue_sandbox_token`, or one `issue_scoped_token(scope, action, ttl)`;
`issue_token`'s run guard is never weakened. Flagged for the gate and the
architect: `POST /api/transcripts/rotate` is mutating but not run-scoped, so the
minting scopes must be enumerated (`hub:<question id>`, `workspace:<name>`, a run
id). Sizing: T-OG-3 −110…−130 lines, T-OG-6 −60…−80.

**Effort re-estimated** with the above: T-OG-0 220–280, T-OG-1 650–750, T-OG-2
90–120, T-OG-3 70–90, T-OG-4 200, T-OG-5 45, T-OG-6 300–340 — **1575–1825 code
lines, ≈1600 test lines, ≈9.25 days**, against ≈1230–1400 before the review.
**Riskiest task: T-OG-0** — the only task whose failure voids four routes and the
hub scope, the only one writing a live 7-table store with no migration mechanism,
and the one that edits the blocking TTY prompt.
