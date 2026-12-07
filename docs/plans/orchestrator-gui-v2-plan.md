# Proposed plan — orchestrator GUI web console, component v2.0 (plan step, run `30ab5bcbe71e`)

| Key | Value |
| --- | --- |
| Status | **Proposed plan**, plan step, attempt 11 of run `30ab5bcbe71e`, phase **`dev`**, prepared **read-only**. The console owns approval and the step transition; nothing here authorises implementation. |
| Request | [`spec/orchestrator_gui.spec`](../spec/orchestrator_gui.spec) — component type of the request; the operator's verbatim request is quoted in §1.1. Component text: 268 lines, `sha256` `28ab347f08f3adaa43cb6a65160d7e3a4ee486e1db0d1543001b5e2b76bbae08`, `Component version v2.0`, 49 requirement items and 49 `*Check:*` lines, status *Draft, not in force*. |
| Base | `7d9a83c` (`docs: move the run launch commands to notes.md`), branch `task/orchestrator-gui`, worktree clean. The nine seats measured at `eac5d1c`; a concurrent writer's uncommitted `spec/ → old_spec/` sweep was withdrawn before this file was written, and both pinned blobs are byte-identical at `7d9a83c`, so every measurement below stands unchanged. |
| Authority blob | `spec/acpgen_and_monitor.spec`, `sha256` `cd3ce4c48b6ac8baffbb5cbb96505ede8a63d7dfc55fbdba47aa8f4916e941e8`, **3745** lines, pinned by `tests/test_spec_blob_pin.py` (`PINNED_COMMIT` `7e9d2a2`). Cited by **part and heading only**. |
| Gate | **Not green**, and none is claimed: the `spec_specialist` returns *accept with conditions*, the ITSO verdict is **`WITHHELD` at `cd3ce4c4…`/3745** (it gates landing, not approval), the `tester` returns **`PLAN-REJECT` for verification readiness**, the `documentalist` returns eight open findings, the design gate is *accept with conditions*. §8 names each gate, the artefact it judges and what closes it. |
| Contributions | [`orchestrator-gui-v2-contributions.md`](orchestrator-gui-v2-contributions.md) — the nine Markdown contributions this plan compiles, with stable finding IDs, normative wording and `*Check:*` lines for the task notes. |
| Mode | read-only. No byte under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`, `docs/design/`, `CHANGELOG.md` or `pyproject.toml` was written by this step. Files written: this plan and its contributions record. |
| Language | Committed content is English (`AGENTS.md`, "Language"). The operator-facing decision block (§9) stays French. |

---

## 1. What this plan proposes

### 1.1 The request, and the three decisions the operator already took

> "Implement spec/orchestrator_gui.spec (component v2.0). Goal: deliver as fast as possible. This is a dev phase run: bypass non-critical issues (agents/team_lead.md rule 8), record them, keep increments small. Operator decisions: open point 1 is a host-side service for the write actions, the UI staying in Docker; open point 2, amend Part A section 2 of the authority through the normal gate; open point 3 is the ITSO ruling, and no key characters are shown until it is given. Answer every other OD through the operator_delegate with the recommended option instead of returning questions to the console."

The component text calls itself a draft that binds no build (`§0`). Its `§13` leaves three points open; the operator closed all three: **open point 1** = a host-side service carries every write action while the UI stays in Docker; **open point 2** = Part A section 2 of the authority is amended through the normal approval gate; **open point 3** = the key-hint question is the ITSO's to rule, and **no key character is shown until that ruling**.

**The ITSO ruled during this step:** masked, **zero characters shown**; "last characters only" is **refused** (§9, `OG2-ITSO-01`). The operator's interim instruction therefore became the permanent rule, and `R-OG-12.3`'s hint limb is struck at `T1`.

### 1.2 The three facts that shape the plan

1. **Nothing may be built before the authority admits it.** Part A §2 *Out of scope* still reads "A web interface, and any interface other than the L5 local desktop monitoring GUI … no sockets, no network listener", Part A §4 closes the module list at exactly 15 files and calls any deviation "a defect: the run must fail loudly", and Part B §20.2 `V7`/`V9`–`V12`/`V15` name `acpgen/gui.py` as the single socket module. The amendment (`T2`) is therefore not ceremony: it is the cheapest increment in the cycle, and it comes **first** (`OG2-SS-10`, `OG2-DEV-05`).
2. **The container half cannot ship in this cycle.** `CVE-2026-19553` (CPython `ssl`, 7.6 HIGH) is in range from the first `http.server` import, Part A §21 `R-A-36` blocks a High regardless of measured unreachability, and no scanner exists on this host; the base image also has to be pinned by digest with a scan record. The delegate answered `OD-6`: **the image stays out of this cycle**, and previews run the server on loopback on the host (`OG2-ITSO-07`, `OG2-DEV-07`).
3. **Reads and writes separate cleanly.** `Store.__init__` writes DDL and runs two migrations on *every* open, so no route may hold a `Store`; a new read-only opener serves the reads, and one host-side service is the only writable opener. That boundary is settled here, not at implementation time (`OG2-DBA-01`, `OG2-AR-03`).

### 1.3 The shape

- **Two specification acts first** (`T1` component text, `T2` authority amendment in the two-commit pin shape), then **ten increments** `W1`…`W10`, each with a user outcome, one owner, disjoint file ownership and an executable acceptance check.
- **Reads before writes:** `W1` (reader, gate, server shell) → `W2` (read routes) → `W3`/`W4`/`W5` in parallel (OD panel, profiles, hub reads) → `W6` (write service) → `W7`/`W8`/`W9` in parallel (launch, providers, Ollama) → `W10` (documentation and registration).
- **Eleven requirement items are out of this cycle** and recorded as refusals or reservations, never silently dropped (§3.2, §7).
- Increment ids are **`W`**-prefixed on purpose: the three earlier plans use three id spaces (`T-OG-*`, `I0`–`I9`, `R-1`–`R-10`), and a fourth reuse of `I` is what `OG2-TS-25` flags. §4.3 carries the crosswalk to the analyst's `I1`…`I11`.

---

## 2. Measured baseline

| Measurement | Value | Taken by |
| --- | --- | --- |
| `git rev-parse HEAD`; `git status --porcelain` | `7d9a83c`; **0** dirty paths before this file (77 at 20:51, withdrawn) | `team_lead` |
| component text | `28ab347f…ae08` / 268 lines; 49 items, 49 `*Check:*`, 57 `SHALL`, 3 `SHALL NOT`, 1 `MAY`, 0 `MUST`/`SHOULD`; 15 route literals (11 GET, 4 POST) | `analyst`, `spec_specialist` |
| authority | `cd3ce4c4…941e8` / 3745; pin `7e9d2a2`; 13 files under `spec/` | `spec_specialist`, `documentalist` |
| guard set (this step, at `7d9a83c`, interpreter `.venv/Scripts/python.exe -B`) | those eleven guard modules — `test_spec_blob_pin`, `test_web_ownership`, `test_static_scans`, `test_spec_truthup`, `test_design_checklist`, `test_spec_authority`, `test_orchestration_component_version`, `test_release_docs`, `test_suite_size`, `test_design_asbuilt`, `test_runner_parity` → **Ran 231, OK**, before and after this step's two files. The same set under the bare system `python` reddens 28 collection errors: that interpreter lacks the project's third-party dependencies, which is why the `tester`'s five-field protocol names the interpreter | `team_lead` |
| full suite, faithful export at `eac5d1c` | **1569 collected**, 1 failure + 1 error, both `fatal: detected dubious ownership … '//wsl.localhost/…'` (Windows `git` refusing a UNC checkout), `skipped=15` | `tester` |
| full suite on the dirty tree at 19:57Z | **Ran 1194**, 10 failures + 69 errors, 11 modules uncollected — one cause (`import orchestration` dead) | `tester` |
| store at rest | `.acp-orchestrator` and `state.sqlite3` both **`0777`** on a 9p mount without `metadata` (modes synthesised, `chmod` inert); `journal_mode=delete`, `integrity_check=ok`, `foreign_key_check=[]`, `application_id=0x41434f52`; register tables present (questions 6 / options 19 / audit 0); DB 983 040 B, transcripts 105 MB (63 `.jsonl`) | `dba_dwh_specialist` |
| read cost | `mode=ro` open + 2 queries + close: median **6.02 ms**, p95 13.09 ms, max 30.59 ms (n=150) | `dba_dwh_specialist` |
| existing modules | `orchestration/` = **15** `.py` files (Part A §4's closed list); 0 Docker artefacts tracked; 0 `orchestration/` module imports `socket`/`http.server`; `signal` set = `{orchestration/control.py}`; `mcp.TOOLS` 14, `mcp.MUTATING` 7 | `architect`, `developer` |
| design registry | 6 `surface:` markers, 8 `as-built:` pages, 19 component names, 55 WCAG rows; `docs/design/README.md` pin reads `0794e92`/2907 (stale by 838 lines) | `product_designer`, `documentalist` |
| environment | CPython `3.14.7`, `sqlite3` `3.50.4`, Docker daemon 29.9.3 reachable (image pull not authorised), no vulnerability scanner | `itso`, `tester` |

---

## 3. Scope

### 3.1 In scope for this cycle

- The **authority amendment** admitting one web surface, its host-side write service and the module-list extension (`T2`).
- The **component text** repair that makes the increments lawful (`T1`).
- **Reads**: runs, run status and phase, step history, redacted transcript, MCP read mirrors, the questions register and its OD report, the eleven profiles and the pin banner (`W1`–`W5`).
- **Writes** through one host-side service: transcript rotation, run control by console-minted token, flow launch (`W6`, `W7`).
- **Provider and Ollama cards** as read-only renderings of seeded state, with the key area limited to the constant masked form (`W8`, `W9`).
- **Documentation**: the task note, the OD follow-up report, the CHANGELOG entry, the design registration, the release document owed at the version cut (`W10`).

### 3.2 Out of this cycle, with the rule that puts it out

| Item | Why out | Where recorded |
| --- | --- | --- |
| The Docker image, compose file, healthcheck, SIGTERM limb (`R-OG-4.1`, `4.4`) | digest pin + scan record unobtainable here; `R-A-36` blocks a High until then (`OD-6`) | §7 reservation `RS-01`, `RS-02` |
| Served token mint/consume (`R-OG-5.5`, `5.6`), hub answer route (`R-OG-10.3`) | minting over a served route makes phase two optional (`SEC-02`); the answer route would enforce `R-A-23`'s `answered` limb, which the authority records as *unenforced, no surface carries it* | struck at `T1` (`OD-7`) |
| Profile edit (`R-OG-7.3`) | no key discipline makes a gatekeeping text web-writable (`SEC-06`), refused outright | struck at `T1` |
| Key characters (`R-OG-12.3` hint) | ITSO ruling: zero characters (`OG2-ITSO-01`) | struck at `T1` |
| Live provider probes: usage percentages, "Test" models, Ollama download/uninstall (`R-OG-12.4`–`12.6`, `13.1` controls) | need egress and process spawns; untestable offline, and the no-egress rule binds any landing that implements them | §7 `RS-05` |
| Monitoring and inspection of Docker traffic for Ollama | refused by the component's own `§2` and by the single-mutating-action rule | no work |
| A seventh design `surface:` marker | the registry reserves the marker for measured, rendered surfaces; nothing renders this cycle | §7 `RS-04` |

---

## 4. Task order, ownership and increments

### 4.1 The two specification acts (before any code)

| Act | Owner | Content | Acceptance check |
| --- | --- | --- | --- |
| **`T1`** component text, one commit | `spec_specialist` (content by `developer`, redaction by `itso`) | strike `R-OG-5.5`, `5.6`, `7.3`, `10.3` and `12.3`'s hint limb; pin `R-OG-2.1` (verb/slug resolution), `4.7` (store gate, three verdicts), `4.8` (the two bind literals + the one publication), `7.5` (profiles GET-only), `8.6` (the one `AF_UNIX` channel), `8.7` (zero key characters), `10.7` (hub reads write no store), `11.3` (launch = console verb, token, `.spec`/`.md` inside `spec/`), `13.5` (Ollama state comes from the service); mint the host-service clauses as `R-OG-14.1`–`R-OG-14.5` and the next free ids elsewhere (never `R-OG-12.1`/`13.1`, which exist); one route enumeration, `AD-02` recorded as superseded; mirrors regenerated with their banner naming the `.spec` | `grep -cE '^- R-OG-[0-9]+\.[0-9]+ '` equals its own `*Check:*` count; no duplicate id; `grep -c 'Part A §20 V1'` → 0; every cited verb resolves in `achat.cli` or `mcp.TOOLS`; both mirrors carry the mandated banner |
| **`T2`** authority amendment, two commits `T2a` text → `T2b` re-pin | `spec_specialist` alone | Part A §2: narrow the web-interface out-of-scope bullet, add one in-scope bullet pointing at a new **§22** (ids from `R-A-42`: web surface admitted and singular; two listeners two rules; token custody stays with the console; no secret in the container; no route writes under `spec/`; no kill path added; the second socket module named and last; redaction is `R-A-03`, never a second invariant; citation-not-copy). Part A §4: closed list gains exactly the new modules. Part B §20.2 `V7`/`V9`–`V12`/`V15` narrowed to `acpgen gui`, never relaxed. `DECLARED_HEADINGS` gains the `§22` locator in the same blob; `tests/test_spec_blob_pin.py` re-pinned; `tests/test_static_scans.py` allowlist becomes the named three-path set | spec gate re-issued **at the new blob**; ITSO verdict re-issued there; `test_spec_blob_pin` green at `T2b`; `MUST NOT` change: §2's other out-of-scope bullets, §16/§19/§9.4/§10 mechanism text, `R-A-07`/`R-A-33` pointers, Part B §20.1 `V1`–`V6`, exactly two `Component version` rows, `AUTHORITY_SPEC_PATH` |

No increment may write under `spec/`; the spec gate (rule 11) therefore passes once, at `T2b`, and no phase later in the cycle re-opens it.

### 4.2 The ten increments

`P` = `cd tests && ../.venv/Scripts/python.exe -B -m unittest`. Every store probe uses a seeded temporary root, never `.acp-orchestrator/`. Preview artefacts land under `build/previews/og2-wN/`; their **seeds** are tracked, because `build/` is gitignored (`OG2-TS-23`).

| # | User outcome | Covers | Owner | Depends | Acceptance check | Preview · steps → expected |
| --- | --- | --- | --- | --- | --- | --- |
| **W1** | A page opens on loopback and shows the runs; the store cannot be written by any request | `4.2` (rewritten), `4.6`, `8.4`, `8.5`, `9.1`, `9.2`, `R-OG-8.3` read half | `developer` (lane A) | `T1`, `T2` | new read-only opener answers `PRAGMA query_only` → 1 and exposes `{close,current,history,list_runs,questions,run,steps}` + `transcript_path`; `grep -c 'Store(' orchestration/web` → 0; `HOST_ADDRESS`/`CONTAINER_BIND_ADDRESS` as AST literals, zero `environ` address reads; `Host`/`Origin` absent or foreign → 403, no `Access-Control-*` header; `state.sqlite3` sha256 and the transcripts tree hash unchanged after a full crawl; `https?://` count 0 | `python -m orchestration web --port 0` on a seeded root → `curl /` returns the run list; `curl -XPOST /api/anything` → 405 with `Allow: HEAD, GET` |
| **W2** | A run's status, phase, step history and transcript read as the console prints them, and a planted secret appears nowhere — `raw` included | `5.1`, `5.2`, `5.3`, `5.4`, `5.8` | `developer` (lane B) | `W1` | row sets equal `views.runs_text`/`status_lines`/`history_text`; sentinel planted **through the writer** absent from `/transcript`, `?raw=1`, `?last=1`, all three carrying `***REDACTED***`; served MCP names == `TOOLS − MUTATING`, mutating tool → **404**, a `_`-prefixed name → 404; `mcp.read_tool` public, no route names a private function | seeded sentinel → both views clean; `GET /api/mcp/orchestration_sandbox_create` → 404 |
| **W3** | Every open OD and clarification question is on the page, numbered, with at most one endorsed option, and cannot be answered there | `6.1`, `6.2`, `6.3`, `6.4`, `6.5` | `developer` (lane A) | `W2` | exactly one literal ` (recommended)` in the served HTML; DOM text after unescape equals the `questions` block; no answer control, no `/api/hub` on any page or asset; OD report rows equal the register projection; phase equals `achat status RUN` line 1 verbatim | seeded OD → panel `Q1/1` + one marker; an unendorsed fixture → zero markers |
| **W4** | The eleven profiles and their gatekeeping dimension are readable, and the pin banner tells the truth | `7.1`, `7.2`, `7.4`, `7.5` | `developer` (lane B) | `W2` | id set equals `agents/*.md` (**11**); `operator_delegate` renders `no gated dimension`; body equals the file bytes; a perturbed **copy** of the authority renders `pin: moved (re-pin required)`; no POST under `/api/profiles` | 11 rows, one without a dimension; perturb the copy, reload |
| **W5** | A machine consumer reads status, questions and jobs over REST, and the reads write nothing | `10.1`, `10.2`, `10.4`, `10.6`, `10.7` | `developer` (lane A) | `W2`, `W3` | counts equal the console verbs; one masked stderr line per call and `audit` row count unchanged; every hub route is GET; `POST /api/hub/tokens` → **404** | `curl` the three reads → equal `list`/`questions`/`show` output |
| **W6** | Write actions exist and are visibly governed: without the service nothing changes and the page says so; with it, one rotation happens exactly once | `4.3` (amended), `4.7`, `8.1`, `8.6`, `5.7`, `9.1` | `developer` (lane C) | `W1`, `W2` | bridge is the only writable opener, one `Store` per request in `try/finally`, `worker_lock(run_id)` on every mutation, no `signal`/`os.kill`/`control.*`; service absent → every mutating route `503` with one sanitized `Error: ` line and the store byte-identical; rotate refuses while a run is unpaused and a dry run writes nothing; the capability token is `0600`, mounted read-only, `hmac.compare_digest`, never rendered | `og2-w6`: mint, rotate dry-run (no byte moves), rotate live (63 → 64 files), then stop the service → 503 |
| **W7** | The operator launches a flow on a `spec/` file from the page, after a token, and exactly one run appears | `11.1`, `11.3` | `developer` (lane C) | `W6` | child argv `[python, -m, orchestration, start, <abs path>, --phase, dev|prod, --no-deliver]`, `stdin=DEVNULL`, `env=minimal_env()`, run id read from the first stdout line; two clicks → `runs` +1 not +2; a path outside `spec/` → one `Error: ` line, no run; `test_orchestration_no_stdin` green | temp workspace → launch `spec/orchestrator_gui.md`, then `achat status <id>` → phase `dev` |
| **W8** | Seven provider cards render state, with the key area limited to the constant masked form | `12.1`, `12.2`, `12.3` (struck → constant mask), `12.7` | `developer` (lane A) | `W6` | seven cards, fixed order, Codex card carries no key field; a stored key renders `***REDACTED***` and its last four characters appear in **no** response, log line, audit row or `raw` transcript; `12.7` renders its text marked *host prerequisite, not carried* | seeded key ending `fedc` → grep every response for the tail → absent |
| **W9** | The Ollama card shows state and models from the service, and a text-only model cannot be chosen for a run | `13.1` state half, `13.3`, `13.4`, `13.5` | `developer` (lane B) | `W6`, `W8` | model list identical before and after a Stop (Stop is a dry-run against seeded state this cycle); every mutating action needs the confirmation region and the token; no `11434` in the container roots | seeded state → Stop keeps the models listed |
| **W10** | The cycle's record exists and reads true | docs | `documentalist` (+ `product_designer` for the registration) | `W1`…`W9` | task note §11/§12 written, §1's "the spec is absent" corrected to restored-at-`0337b35`, §6's pin chain closed; `docs/orchestration.md:168`'s merged heading repaired; CHANGELOG entry under `## [Unreleased]` naming the originating spec; `docs/design/` as-built pair in the same commit as the page; `test_design_checklist`, `test_release_docs`, `test_spec_blob_pin` green | `git log --oneline` shows one commit per increment; the note's commands run as printed |

### 4.3 Crosswalk to the analyst's cut

`I1` (authority write) = `T2`; `I2` (page, run list, phase) = `W1`; `I3` (transcript, MCP mirror) = `W2`; `I4` (write path) = `W6`; `I5` (OD panel) = `W3`; `I6` (profiles, pin) = `W4`; `I7` (hub reads) = `W5`; `I8` (container) = **out of this cycle** (`OD-6`); `I9` (launch) = `W7`; `I10` (providers) = `W8`; `I11` (Ollama) = `W9`; the analyst's `I1` also carried the component text, which is `T1` here; the analyst's `I11` was `§14`'s test bundle, which is not an increment and is spread over `W1`…`W9`.

### 4.4 File ownership (disjoint, for parallel writers)

| Lane | Paths | Reuses |
| --- | --- | --- |
| **A** | `orchestration/web/{__init__,server,gate,views_json}.py`, `web/assets/{index.html,app.css,app.js}` | `views.*`, `mcp.read_tool`, `transcripts.redact` |
| **B** | `orchestration/web/reader.py`, the profiles and Ollama pages | the reader's own queries, bound by a parity test on a seeded store |
| **C** | `orchestration/bridge.py`, `orchestration/web/client.py` | `state.Store`, `state.worker_lock`, `sandbox.minimal_env`, `agents.mask_command`, `transcripts.redact_text` |
| **D** | `tests/test_web_*.py`, `tests/test_bridge_service.py` | `tests/support/{seed,staticscan,collection}.py` |

Modified existing files, one writer each, serialised: `orchestration/mcp.py` (`read_tool` extraction), `orchestration/delivery.py` (pin constants, `OD-8`), `tests/test_spec_blob_pin.py` (import them), `tests/test_static_scans.py` (the named three-path set).

---

## 5. Acceptance checks

### 5.1 Requirement coverage

The `tester`'s matrix keys every row on the **requirement id**, all 49, with the carrier test, the evidence availability and the blocked code. Totals, computed not estimated: **33 rows wholly executable offline**, **2 with one blocked limb** (`4.3`, `8.3`), **1 host observation only** (`13.2` — measured today: `127.0.0.1:11434` open, `172.27.229.64` and `172.17.0.1` closed), **3 blocked with a code** (`4.1`, `4.4`, `4.5`), **10 refused with a runnable negative**. The 49-row table lives in the contributions record, `§Tester`.

### 5.2 Refusal matrix

Seventeen rows (`R1`…`R17`): absent, expired and reused token; cross-origin POST with a valid token; foreign `Host`; non-loopback publication; write service absent → `503`; a key character in any response, log or audit row; a second socket module or unallowlisted network import; unknown run or step; wrong method with `Allow` asserted exactly; a mutating MCP name and a minting route → **404**, not 405; `raw`/`last` unredacted; a store needing migration → `503` with the file's sha256 unchanged; a full read crawl leaving the store and the transcripts byte-identical; a torn transcript line.

Three of them have **no row in the plan of record** and are added here: `R7` (write service absent → `503`, asserted with a patched writer factory), `R8` (no response returns a key), `R16` (a read crawl cannot write). They are exactly the refusals the component's own open points left dangling.

### 5.3 Fixtures and protocol

Fixtures seed through `tests/support/seed.py` — the product writer, never raw SQL — into an explicit Windows-absolute temporary root; the live `.acp-orchestrator/` is never opened read-write and never defaulted to `Path.cwd()`. A count is admissible only with its interpreter, cwd, collected set, skip **set** and exit status (`OG2-TS-22`), and only from a **Windows-path** worktree: the `tester` proved a UNC checkout fails two git-calling tests with `fatal: detected dubious ownership`.

---

## 6. Decisions taken

| # | Decision | Determining rule or role | Supersedes |
| --- | --- | --- | --- |
| `D-01` | The component text (`T1`) and the authority amendment (`T2`) land **before** any code, in the two-commit pin shape | `AGENTS.md` "Pin findings into the requirements before review" + `agents/team_lead.md` rule 11; `OG2-SS-10`, `OG2-DEV-05` | the earlier ordering that built reads first |
| `D-02` | The container↔host channel is exactly one `AF_UNIX` socket at a declared host path, never TCP; the network-import allowlist becomes `{web/server.py, web/client.py, bridge.py}` | `agents/team_lead.md` rule 1 (architect); `OG2-AR-01`, `OG2-AR-08` | the analyst's `/outbox` spool (`OG2-Analyst-02`), recorded and not adopted |
| `D-03` | Key hint: **zero characters**; `R-OG-12.3`'s hint limb struck; the card renders the constant masked form and the authentication state only | rule 2 (ITSO, never overridden); `OG2-ITSO-01` | v2.0's "last characters only"; the operator's interim instruction becomes permanent |
| `D-04` | No served route mints, extends, lists or consumes a token; run control is the console's `issue-token` | rule 2 (`OG2-ITSO-02`) + rule 3 (`OG2-PD-17`) | `R-OG-5.5`, `5.6`, `10.3`, `10.6`'s issuance limb |
| `D-05` | Store gate in the three-verdict shape (`OK`/`DEGRADED`/`REFUSED`), **fail closed by default**, `DEGRADED` + one `WARNING`, a degraded start requiring the explicit `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` | rule 1 + rule 2; delegate `OD-4`; `OG2-DBA-04`, `OG2-AR-02`, `OG2-ITSO-06` | a binary `0700/0600` gate that can never pass on this mount |
| `D-06` | The image is out of this cycle; previews run the server on loopback on the host; `R-A-36`'s block is recorded, never lifted | rule 2 (ITSO); delegate `OD-6`; `OG2-ITSO-07`, `OG2-DEV-07` | `R-OG-4.1`/`4.4` as shipped claims |
| `D-07` | Profiles are GET-only; no route writes under `agents/` or `spec/` | rule 2 (`SEC-06`, `OG2-ITSO-06`), rule 3 (`OG2-PD-19`) | `R-OG-7.3` |
| `D-08` | Reads go through a **new** read-only opener (`mode=ro`, `query_only`, `busy_timeout`, no create, no lock, no recovery); `Store` is constructed only by the bridge | rule 1 + DBA; `OG2-DBA-01`, `OG2-AR-04` | handing `views.py` a `Store` |
| `D-09` | Every mutating route takes `worker_lock(run_id)`; `WorkflowError` → `409` generic; the service never creates a run itself | `OG2-DBA-02`, `OG2-DBA-03`, `OG2-AR-06` | the assumption that only `stop` needs the lock |
| `D-10` | A UI-launched run passes `--no-deliver` unless delivery is named in the same confirmation | rule 1 (`OG2-AR-07`); `AGENTS.md` "Autonomy" (irreversible outward actions) | R-OG-11 as written |
| `D-11` | The pin constants move beside `AUTHORITY_SPEC_PATH` in `orchestration/delivery.py`; the pin test imports them | delegate `OD-8`; `OG2-DEV-06` | two constants a served module may not import |
| `D-12` | The CSP is the **delivered** set (`default-src 'none'; style-src 'self'; script-src 'self'; connect-src 'self'; img-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`), stated in the authority text at `T2` | `OG2-PD-14`; reconciled with `OG2-ITSO-03`, which forbids widening by pattern | `default-src 'none'` alone, which admits no stylesheet, script or fetch |
| `D-13` | The design registration (as-built pair) travels in the **same commit** as the page it records; no seventh `surface:` marker this cycle | `OG2-PD-13`/`-16`, `OG2-DOC-06`; `test_design_checklist` pins the sizes | a "docs commit" that lands before its page |
| `D-14` | The task note is **extended, never forked**; its §1 "the spec is absent" is corrected to restored-at-`0337b35`; the CHANGELOG entry is written at the implement step, not by this step | `OG2-DOC-02`/`-05` | a second note for the same subject |
| `D-15` | The delegate's `OD-5` wording — "plus aucun port publié, le socket remplace la liaison boucle locale" — is **corrected**: the read UI is still published on `127.0.0.1:PORT`, the socket carries write requests only | rule 1 (`OG2-AR-01`, genuinely two channels); a delegate's incidental phrasing does not amend an architect ruling | — |

---

## 7. Reservations (dev-phase bypasses, rule 8)

Every row is a **written** reservation with an owner and a reopen condition, and none lifts a critical finding or an ITSO zero-tolerance rule (`agents/team_lead.md` rule 8). The two carriers rule 8 admits are this plan and the task note; both must hold the row.

| # | What is bypassed, and why | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-01` | The image, compose file and healthcheck (`R-OG-4.1`, `4.4`) are not built: `CVE-2026-19553` is in range from the first `http.server` import, `R-A-36` blocks a High regardless of reachability, and no scanner exists here | `itso` + `developer` | a digest-pinned base image outside the advisory range **with** its scan record, or a six-field operator acceptance with a UTC expiry |
| `RS-02` | `0600`/`0700` evidence is unobtainable on this 9p mount (everything measures `0777`, `chmod` inert); the refusal rule itself still binds | `developer` + `itso` | the first landing on a mode-honouring host, or any non-loopback publication |
| `RS-03` | `R-OG-4.4`'s clean SIGTERM is unobservable on this interpreter (precedent `BLK-SIGTERM`) | `tester` | a platform where delivery is observable; the claim to strike is "`docker stop` exits 0" |
| `RS-04` | Rendered-pixel criteria (contrast, 200 % text, focus ring, screen-reader traversal, target size) stay `blocked (BLK-WEB-RENDER)`; structure, labels, focus order and no-meaning-by-colour are asserted in-process | `product_designer` | the first measurement of a rendered surface |
| `RS-05` | Provider usage percentages, the "Test" button and Ollama download/uninstall are rendered from **seeded** state, not probed: egress and process spawns are out of scope, and the no-egress rule binds any landing that implements them | `developer` | the increment that cuts a usage or Measure/Test action |
| `RS-06` | The hub boundary has no identity, issuance or transport model; the reads are projections, the answer route is struck (`D-04`) | `architect` + `developer` | any proposal of a hub token route or an out-of-process answer transport |
| `RS-07` | The design registry's own pin is stale (`0794e92`/2907 against 3745) and the responsive-contrast rows are declared, not verified | `product_designer` + `documentalist` | the commit that next touches `docs/design/README.md` |
| `RS-08` | The base could not be measured cleanly at the start of this step: a concurrent writer staged and unstaged a `spec/ → old_spec/` sweep (67 files, 379 lines, 10 staged renames), leaving `import orchestration` dead. It was **withdrawn** before this plan was written; the tree is clean at `7d9a83c` and both pinned blobs are unchanged | the sweep's owner, reported by `team_lead` | `git status --porcelain` empty **and** `python -m orchestration --help` exit 0 — both true now, kept as the reopen test |

---

## 8. Gates of record

No gate is green, and this plan does not claim one. Each row names the verdict, the subject it binds and the event that closes it.

| Gate | Verdict, and on what | What closes it |
| --- | --- | --- |
| **spec** (`spec_specialist`) | *accept with conditions* on v2.0: the text is plannable once `T1` re-issues the stale amendment set against v2.0's clause ids, frees the two colliding ids, pins the host-service clauses, and the `T2` package is written with its `DECLARED_HEADINGS` locator | `T1` and `T2b`, with the gate re-issued at the new blob |
| **ITSO** | **`WITHHELD` at `cd3ce4c4…`/3745** — seven blocking rules; it states itself that it gates **landing, not approval** | the amendment at the new blob, the ITSO verdict re-issued there, and (for a container landing) `RS-01` |
| **design** (`product_designer`) | *accept with conditions*: seven blocking text/CSP items (`OG2-PD-14`…`-20`) and the same-commit registration; no rendered-pixel or WCAG conformance claim made anywhere | `T1`'s clause strikes, `D-12`'s CSP text, and `W10`'s as-built pair |
| **verification** (`tester`) | **`PLAN-REJECT` for verification readiness** — on three facts: the base was unmeasurable at the start, 17 of the 49 items carried no row, and one blocked code was false here | `RS-08` (closed), §5.1's 49-row matrix, and the `BLK-IMAGE-PULL` / `BLK-POSIX-MODE` / `BLK-SIGTERM` re-coding |
| **documentation** (`documentalist`) | eight open findings (`OG2-DOC-B1`…`B7`); it refuses to write in a worktree whose records were re-pointed rather than annotated, and it will not approve any documentation file while that holds | `RS-08` closed; `W10`'s note revision; the release document deferred to the version cut |
| **data** (`dba_dwh_specialist`) | *accept with conditions* on three rules (`OG2-DBA-01`/`-02`/`-03`); **no migration owed**, no DWH/Oracle/`acpgen` coupling (0 files), `integrity_check ok` | `W1`'s reader, `W6`'s lock discipline, `W7`'s no-second-run rule |
| **architecture** (`architect`) | *accept with conditions*: the store gate paid or accepted in writing, the §2/§4/§20 amendment in the same act as the scan edit, and five clauses re-worded at `T1` | `D-05`, `T2`, `T1` |
| **operator_delegate** | answered `OD-4`…`OD-8`, all five on option 1; no OD returned to the console | §9 |

---

## 9. Les décisions opérateur — rapport de suivi, « à déterminer avant la prochaine exécution »

Vos trois points ouverts sont tranchés par vous ; les cinq autres décisions de ce cycle ont été répondues par l'`operator_delegate`, toujours sur l'option marquée **recommended**, donc résolues `auto (recommended, <rôle>)` au titre de la règle 6. **Aucune question n'est renvoyée au pupitre.**

| Id | Question | Réponse | Règle ou rôle déterminant | Clauses modifiées |
| --- | --- | --- | --- | --- |
| `OD-1` | Qui porte les actions d'écriture ? | une **service côté hôte**, l'UI restant dans Docker | vous (point ouvert 1) | `R-OG-4.3`, `4.7`, §13.1 |
| `OD-2` | Comment la surface web devient-elle légale ? | amender la **Part A section 2** de l'autorité par la porte normale | vous (point ouvert 2) | Part A §2, §4, Part B §20.2, nouvelle §22 |
| `OD-3` | Que montrer d'une clé fournisseur ? | **aucun caractère**, forme masquée constante | vous (point ouvert 3) puis **ITSO**, règle 2 | `R-OG-12.3` rayée, `8.7` épinglée |
| `OD-4` | Le magasin en `0777` avant tout listener | **1** — refus par défaut (*fail closed*), `DEGRADED` + `WARNING`, opt-in explicite `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` consigné | règle 6, `auto (recommended, architect + dba_dwh_specialist)` | `R-OG-4.7` (trois verdicts), `9.1`, `9.2` |
| `OD-5` | Le transport conteneur → service | **1** — un seul `AF_UNIX`, jamais TCP, allowlist à trois chemins | règle 6 et 1, `auto (recommended, architect)` | `R-OG-8.6`, `4.2`, Part A §22 |
| `OD-6` | L'image et `CVE-2026-19553` | **1** — image **hors** de ce cycle ; prévisualisations en boucle locale sur l'hôte | règle 6 et 2, `auto (recommended, itso)` | `R-OG-4.1`, `4.4`, `R-A-36` (blocage maintenu) |
| `OD-7` | Les clauses que le texte doit abandonner | **1** — rayer `5.5`, `5.6`, `7.3`, `10.3`, `12.3` au `T1` ; contrôle de run par `issue-token` | règle 6, 2 et 3, `auto (recommended, itso + product_designer)` | `R-OG-5.5`, `-5.6`, `-7.3`, `-10.3`, `-12.3`, `8.1`, `6.2`, `10.6` |
| `OD-8` | Les constantes du pin sans hôte importable | **1** — les déplacer à côté de `AUTHORITY_SPEC_PATH`, le test les importe | règle 6 et 11, `auto (recommended, developer + tester)` | `R-OG-7.4`, contrat de `tests/test_spec_blob_pin.py` |

**Ce qui reste au pupitre, et rien d'autre :** l'**approbation de ce plan** (acte de la console, pas un `OD`), puis, en fin de cycle, la signature du **document de version** et l'autorisation de publication de la branche de version. Aucun `OD` ne subsiste ; aucune acceptation de sécurité n'est demandée, puisque `RS-01` laisse l'image hors du cycle plutôt que de la faire accepter.

---

## 10. Chaque rôle : apport, absence d'impact, ou indisponibilité

| Rôle | Apport | Verdict |
| --- | --- | --- |
| `analyst` | 11 increments, the user-outcome cut, ten blocking clause repairs (`R-OG-2.1`, `4.7`, `4.8`, `5.5`, `7.5`, `8.6`, `8.7`, `10.7`, `11.3`, `13.5`), the read/write boundary the operator sees, six bypass candidates | accept with conditions |
| `spec_specialist` | The `T2` amendment package (six loci, `R-A-42` ids, `DECLARED_HEADINGS`), the `T1`/`T2` order and two-commit pin shape, ten gate conditions, the mirror and citation repairs | accept with conditions |
| `architect` | The process and trust boundary, the route table against the existing verbs, the single-writer rules, the launch path, file ownership, and the cardinality of the surface | accept with conditions |
| `itso` | **The open-point-3 ruling**, seven blocking rules, the second-privileged-control analysis, the supply-chain measurement (`CVE-2026-19553` in range), the list of what it refuses to land | `WITHHELD` at the blob (gates landing, not approval) |
| `dba_dwh_specialist` | No migration owed (measured), the read-only opener, `worker_lock` on every mutation, hot-journal recovery, WAL stays off, the UID contract, the copy rule; **no DWH impact** proven by grep | accept with conditions |
| `developer` | Feasibility per increment, the module plan with disjoint lanes, the reuse seams, the launch argv and drain, the test additions, the guard set; the sinker named (code before `T1`) | accept with conditions |
| `product_designer` | 4 pages / 6 routes, the OD panel mirroring `R-A-24`, the read-only profiles page, the provider cards, the global pin banner, the 1 s poll with a real pause control, one inline confirm pattern, the CSP correction, the design registration | accept with conditions |
| `tester` | The 49-row acceptance matrix, the 17-row refusal matrix, the fixture discipline, the counts it actually ran, the risk register; `PLAN-REJECT` with a repair list that needs no code | **plan-reject for readiness** |
| `documentalist` | The six documents owed and their one writer each, the OD report shape, the CHANGELOG rule and the concurrent hunk, the design registration, the release document, the end-of-run authority documentation | eight open findings, no approval in this worktree |
| `operator_delegate` | Answered `OD-4`…`OD-8` on the recommended option, in French, with the determining rule and the clauses each changes | all five answered |
| `team_lead` | Framing, waves, reconciliation, decisions `D-01`…`D-15`, this plan | proposes; the console approves |

**No role was unavailable.** Nested delegation (`agents/team_lead.md` fan-out) is not available to `team_lead` in this client, so its assignments were dispatched from the primary thread, in three waves: wave 1 = analyst, spec_specialist, architect, itso; wave 2 = dba_dwh_specialist, developer, product_designer; wave 3 = tester, documentalist, operator_delegate. Wave 1's rulings focused wave 2 (the transport, the key ruling, the amendment order), and waves 1–2 focused wave 3 (the refusal matrix, the documentation blocker, the OD batch).

---

## 11. Matières à revue

1. **Two acts, not one approval.** `T1` and `T2` are specification writes whose gates are re-issued at their own blobs; the increments are a second act. The console approves the plan; the spec gate and the ITSO verdict are role acts that follow it (`D-01`, §8).
2. **Five clause families are struck at `T1`.** `R-OG-5.5`, `5.6`, `7.3`, `10.3` and `12.3`'s hint limb disappear because a served surface may not mint a token, a gatekeeping text may not be web-writable, and no key character may be shown. A reviewer who expects those features must read `§3.2` before reading the increments — nothing downstream will provide them.
3. **The container is the deferred half.** `R-OG-4.1`, `4.4` and the Ollama controls ship as reservations, and the reason is a High advisory in range plus the absence of a scanner. That is the one decision in this plan a reviewer may want to revisit: pinning an image outside the range is cheap if a scanner and a digest are available on the review host.
4. **17 of the 49 requirement items were untraceable in the plan of record.** This plan answers with §5.1's 49-row matrix, keyed on the requirement id rather than on an increment id, and with the `W`-prefixed crosswalk in §4.3.
5. **The base was unmeasurable for part of this step.** A concurrent writer's `spec/ → old_spec/` sweep made `import orchestration` fail and dropped 375 items from collection; it was withdrawn before this plan was written. `RS-08` keeps the reopen test, and the `tester`'s warning stands: no clean full-suite baseline exists on this host until a Windows-path worktree at `7d9a83c` is measured.

Files written by this step: this plan and [`orchestrator-gui-v2-contributions.md`](orchestrator-gui-v2-contributions.md). Nothing under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`, `docs/design/` or `pyproject.toml` was written, and `CHANGELOG.md` was left to its owner.
