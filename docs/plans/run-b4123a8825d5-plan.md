# Plan of run b4123a8825d5

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

release v2.4.0
Implement spec/orchestrator_gui.md. That file is the request and defines the scope.
Do not edit old_spec/.
Start from a new plan: do not follow the older plans under docs/plans/.
The existing code in orchestration/web/ may be rewritten.
Split into increments if useful; this run delivers every one of them.
Work on branch task/orchestrator-gui-v2.4.0 and leave the worktree committed.

## Plan

I'll start by reading the worktree context: AGENTS.md, the spec, the plan, and the recorded decisions.

Draft plan and register read. Now dispatching the Project Lead's review plus three targeted follow-ups in one parallel wave, and starting a baseline suite run to confirm the plan's measured numbers.

Baseline reproduces at the current HEAD: `Ran 1660 tests`, `OK (skipped=11)` in 93.1 s. Waiting on the remaining three consultations.

All four consultations are in with substantive findings. Dispatching wave 2 for the three gaps that need a specialist's own text: the `DBA-*` rows, the security-side reservations, and three architecture rulings.

All nine consultations are complete: the lead's review plus four wave-1 and three wave-2 follow-ups. Reconciling and writing the reviewed artifacts now.

Now writing the register additions: eighteen review decisions and twelve new reservations, plus the twelve `DBA-OG-*` rows the plan step left uncarried.

The Project Lead approved the draft with changes. No increment is dropped, no scope change, no blocking finding — phase `dev`, so rule 10 governs and each open item is a reservation with an owner and a reopen condition. Nine specialists were consulted read-only across the plan and review steps (`team_lead`, `product_designer`, `tester`, `developer` in parallel, then `dba_dwh_specialist`, `itso`, `architect` in parallel). Twenty corrections are adopted. Suite re-measured green at `ccaf880` and again after this commit: `Ran 1660 tests`, `OK (skipped=11)`. Committed as `673c53c` on `task/orchestrator-gui-v2.4.0`.

# Run `b4123a8825d5` — plan, revision 2 (phase `dev`, step `plan-review`)

**Request:** implement `spec/orchestrator_gui.md` and release `v2.4.0`. The specification file is the request and defines the scope.

**Worktree:** `/mnt/c/DEV/AcpGenerator`, branch `task/orchestrator-gui-v2.4.0`.
**Plan of record:** this file, revision 2. It supersedes revision 1 (`7f12547`) after the plan-review of `ccaf880`; older plans under `docs/plans/` are **not** followed (operator instruction).
**Decisions and reservations:** [`docs/tasks/run-b4123a8825d5-decisions.md`](docs/tasks/run-b4123a8825d5-decisions.md) — 34 `RD-*`, 35 `RS-*`, 12 `DBA-OG-*`.
**Review record:** [`docs/plans/run-b4123a8825d5-plan-review.md`](docs/plans/run-b4123a8825d5-plan-review.md).

## 0. What the review changed

Verdict of the Project Lead: **approve with changes**. Phase `dev`, so under rule 10 nothing blocks; every finding is either corrected here or carried as a reservation with an owner and a reopen condition. Twenty corrections are adopted, four decisions are withdrawn or replaced, and no increment is dropped.

| Correction | Where |
| --- | --- |
| Counting: 34 `RD-*` (not seventeen), 35 `RS-*` (not twenty), nine specialist consultations (not eight) in three consultation waves plus the lead's wave 0 | §3, §8, §9 |
| Coverage restated: 55 behavioural + 5 refusal-rendered + 3 deferred, never "63/63 demonstrated" | §5, §10.3 |
| Clause ownership completed: `14.4`, `13.4`, `13.2`, `4.5`'s focus limb, `9.1`/`9.2` and the `8.x` scans each gained an owning increment | §6.4 |
| `DBA-OG-01`…`12` recorded with owner and reopen condition instead of imported by reference | register §2.2 |
| Verification modules fixed to eight, with the increment that creates each | §6.1, `RD-79` |
| Gate floor 1860; the "eleven guard modules / `Ran 210`" figure replaced by a named twelve-module set measured at `Ran 193, OK, skipped=0` | §10.1, `RD-80`, `RD-81` |
| Network allowlist split into R-A-48's three-path equality over `orchestration/` and the existing `acpgen/gui.py` equality | §6.3, `RD-79` |
| `web --service` and `bridge --check` withdrawn; one documented `serve` entry point | `RD-83`, `RS-93` |
| `8.5`/`8.6` route evidence moved to W6; W5 keeps the service limb | `RD-82` |
| Designer review added to W3 and W6; eight design artifacts scheduled | §6.1, §11, `RD-86`…`RD-89` |
| Design substrate conflict resolved surface-scoped and red-first | `RD-86`, `RS-92` |
| Previews corrected: real URLs, the degraded-store opt-in on every served row, `cwd`, seed recipe | §7 |
| Seven page documents, one auto-refresh toggle, live region on state changes only | `RD-87`, `RD-88` |
| Dry run without locks, `O_EXCL` archive, token semantics "at most once applied" | `RD-95` |
| Spec defects recorded for the next write: `13.3` vs `13.5`, `13.2` unreachable, `4.5` unscoped, `14.4` miscount | `RS-85`, `RS-86`, `RS-87` |

## 1. What this run delivers

| # | Increment | User outcome | Owner, review gate |
| --- | --- | --- | --- |
| `W0` | Refactor, route seam and golden | the console behaves exactly as today, on a pattern route table, with a sanitised access line and a committed golden | developer |
| `W1` | JSON read API and the opener limb | a machine, or the page's own JavaScript, reads runs, status, attempts, transcripts, questions, profiles and the hub views | developer |
| `W2` | Console pages, `app.js`, refresh toggle | runs with per-step status refreshed every second and pausable, step history, the redacted transcript, open questions with the recommended option marked | developer; **reviewed by `product_designer`** |
| `W3` | Profiles and the pin banner | the eleven role profiles are browsable read-only; `pin: moved (re-pin required)` only when the authority moved | developer; **reviewed by `product_designer`** |
| `W4` | Providers, Ollama and the selection rule | seven provider cards without one key character, the Ollama card, the delivered text-only selection rule, one honest `not in this build` row per refused control | developer; reviewed by `product_designer` and `itso` |
| `W5` | Host-side write service | run control, rotation and launch behind one service that owns the write and the token; no page opens anything for writing; one documented `serve` entry point | developer; reviewed by `itso` and `dba_dwh_specialist` |
| `W6` | Connector and the three mutating rows | the three executable actions reachable from the served surface, `503` when the service is absent, wrong origin refused, the header set on every status | developer; **reviewed by `product_designer`** and `itso` |
| `W7` | Carriers, design record and closure | note, register, release document, changelog, design record, component inventory, interaction guidelines, amended checklist | documentalist; **reviewed by `product_designer`** |

Every increment lands in this run (`R-A-55`; operator: "this run delivers every one of them"). Each is one commit that leaves the suite green and is demonstrable from a terminal. Scope boundary: nothing under `old_spec/`, no write under `spec/` (`RD-63`), no merge, push, tag or version branch (`RD-77`).

## 2. Framing and the specification gate

### 2.1 Measured baseline

| Fact | Value |
| --- | --- |
| HEAD at review | `ccaf880` (plan commit `7f12547`; `spec/` last written at `d03f26a`) |
| Suite, project driver | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'` → `Ran 1660 tests`, `OK (skipped=11)`, **93.1 s** (re-measured at `ccaf880`; the plan step measured 89.8 s at `98cee4a`) |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; four latent skip sites exist elsewhere and are unchanged (`RS-89`) |
| Working spec | `spec/orchestrator_gui.md`, sha256 `efceb487…c49ea`, 626 lines, 67 `R-OG-*` ids (63 live, 4 withdrawn), 63 `*Check:*` limbs |
| French mirror | `spec/orchestrator_gui.fr.md`, 525 lines, in step at `d03f26a`; the English file wins |
| Authority | `old_spec/acpgen_and_monitor.spec`, sha256 `1f721272…5420`, 4572 lines, `pins.verdict()` = `pinned` |
| Interpreter | CPython 3.14.10, `sqlite3` 3.50.4, `os.name == "nt"`; WSL `python3` 3.11.16 is **not** the driver |
| Landed tier | `orchestration/web/{__init__ 9, gate 256, reader 267, server 319}.py`, `assets/{index.html 30, app.css 80}`; `ROUTE_TABLE` has **2** rows (`server.py:65-68`); `app.js` absent |
| Guards | `DECLARED_COUNT = 23`, `PENDING` = the three absent modules; `NETWORK_ALLOWLIST = {"acpgen/gui.py", "orchestration/web/server.py"}` over both roots; `MIN_TESTS = 55` |
| Absent | `INSERT INTO audit` occurs nowhere under `orchestration/`; no `bridge.py`; no `/api/*` route |
| `AF_UNIX` | absent on the project driver and `ENOTSUP` binding under `/mnt/c` from WSL (`RD-66`, `RS-72`) |

### 2.2 Specification gate

The `spec_specialist` issued the gate **pass, with conditions**, and this review re-read the spec against the plan without writing it. Conditions carried: the `WARNING` line belongs to the `DEGRADED` limb; the three container checks are dormant this cycle; Ollama's "Stop" has no specified outcome and joins no refusal row; `R-OG-13.2`'s live reachability is not assertable here; `R-OG-14.1`'s `worker_lock(run_id)` is the store's own run lock; Part D's "draft not in force" describes the release authority's component status and does not void this run's scope; the French mirror states two rules the English file does not, and the English file wins.

**Four spec defects found at review, all recorded and none blocking in `dev`:**

1. `R-OG-13.3`'s check asserts that the three refused controls "each render their confirmation", which `R-OG-13.5` forbids. `13.5` governs checks: the confirmation limb is not run (`RS-87`).
2. `R-OG-13.2`'s check requires an off-loopback probe the host cannot make: the clause is demoted to a source claim and its reachability limb is deferred, never claimed (`RS-86`).
3. `R-OG-4.5`'s check counts "one `<button aria-pressed>` control" without saying where; this run scopes it to the three polling routes (`RD-88`, `RS-85`).
4. `R-OG-14.4` says "exactly the nine names" and then lists nine plus `transcript_path`, and its check forbids the `lock`/`recover`/`write` names the clause body requires; the corrected amendment is recorded in the register (`RD-84`, `RS-85`).

No spec write is made (`RD-63`), so no re-pin pair is owed, the pin stays `pinned` and the ITSO verdict stays `WITHHELD` (`RS-14`).

## 3. Consultations

### 3.1 Mechanism

Nested delegation was **unavailable** to the Project Lead's session, so per `AGENTS.md` ("if the client limits delegation to the primary thread, that thread dispatches the Project Lead's assignments") the primary thread dispatched the lead's assignments to generic subagents, one per role, each given its role id, the worktree, the exact profile path `agents/<id>.md`, and the instruction to read `AGENTS.md` and that profile first. Every consultation was read-only: no child created, modified or deleted a file.

### 3.2 Waves

| Wave | Roles | Result |
| --- | --- | --- |
| 0 | `team_lead` | framing, measured baseline, wave design, spec-gate question, the delegation gap |
| 1 (plan) | `spec_specialist`, `analyst`, `architect`, `product_designer` | four delivered; requirements and the page model fixed before architecture review |
| 2 (plan) | `itso`, `dba_dwh_specialist`, `developer` | three delivered, focused by wave 1 |
| 3 (plan) | `tester`, `documentalist` | two delivered; acceptance design and carriers |
| R1 (review) | `team_lead`, `product_designer`, `tester`, `developer` | four delivered in parallel: plan verdict, design scope, verification accounting, feasibility |
| R2 (review) | `dba_dwh_specialist`, `itso`, `architect` | three delivered in parallel: the twelve store rows, the security reservations, three architecture rulings |

Nine specialists were consulted, in three consultation waves plus the lead, then two targeted review waves of four and three parallel consultations.

### 3.3 Contributions, and what each changed

| Role | Contribution | Effect |
| --- | --- | --- |
| `team_lead` | framing, baseline, rule-10 draft at the plan; at review the verdict, thirteen findings, the clause arithmetic and the role-coverage ruling | §0, §6.4, §13; `RS-88`; the `DBA` carrier gap |
| `spec_specialist` | gate verdict with conditions; deferrals; the finding that the working spec is guarded by no test; the four spec defects confirmed at review | §2.2; `RS-84`, `RS-85`, `RS-86`, `RS-87` |
| `analyst` | clause coverage, ten outcomes, thirteen ambiguities with the reading in force, F1–F12 | §1, §5, §10 |
| `architect` | module map inside the closed list; pattern route table; the `AF_UNIX` line protocol; at review three rulings: the allowlist split, the `503` split, the single `serve` entry point | §4, §6.3, `RD-79`, `RD-82`, `RD-83`, `RS-93` |
| `product_designer` | eight-document IA (corrected to seven), wireframes, accessibility contract, refusal-row wording, evidence ceiling; at review the W3/W6 gap, the substrate conflict, ten contract additions | §4.5, §11, `RD-86`…`RD-89`, `RS-92` |
| `itso` | control-by-control table; three required changes; measured `ENOTSUP`; normative wording; at review the narrowed `13.2`, the `13.3`/`13.5` ruling, the substrate extension, the `send_error` escape | §4.3, §10.6, `RS-72`–`RS-79`, `RS-86`, `RS-87`, `RS-92` |
| `dba_dwh_specialist` | store-operation matrix, transaction and lock shape, concurrency risks, fixture delta, no schema change; at review the twelve `DBA-OG` rows and five corrections | register §2.2, `RD-95`, `RS-95`, `RS-97` |
| `developer` | feasibility and effort, two-lane ownership, guard moves, the measured baseline; at review the withdrawal of the two drafted flags, the allowlist and preview corrections, the golden gap | §6.2, §6.3, §7, `RD-81`, `RD-83`, `RD-91`, `RD-93`, `RD-94` |
| `tester` | gate with two amendments, the clause → check → plant map, mode-limb adjudication, seven modules plus a support module; at review the honest coverage restatement, the eight-module set, floor 1860, the `Ran 193` measurement | §10 in full, `RD-79`, `RD-80`, `RD-81`, `RS-88`…`RS-90` |
| `documentalist` | carrier decision, register skeleton, release outline, CHANGELOG and design rulings; at review the design-artifact carriers | §11, `RD-75`, `RD-76`, `RS-80`…`RS-84` |

**No-impact role: none.** The task changes user interaction, store access, the security surface, verification and documentation, so every role is applicable. The `product_designer` record is a **delivered contribution**, not a no-impact finding, and that is correct: a no-impact finding would be inadmissible here (`AGENTS.md`, Planning) because seven pages, an auto-refresh control and three mutating actions are user-facing. What the record got wrong was its **scope**, and the review closes that by assigning the designer to W3, W6 and W7 rather than by a reservation.

**Unavailable role: none at consultation level.** The mechanism gap (the lead could not delegate from its own session) cost no consultation and is recorded as a mechanism note.

### 3.4 Conflicts resolved

| Conflict | Resolution |
| --- | --- |
| analyst's ten increments / architect's eight commits / tester's seven modules | one list `W0`…`W7`; eight verification modules (`RD-79`) |
| developer's `web --service` and `bridge --check` vs architect's ruling | both withdrawn; one `serve` entry point (`RD-83`) |
| tester's eight modules vs `RD-74`'s seven vs §6.1's eight | the eight created modules, each with its increment (`RD-79`) |
| floor 1805 vs the plan's own "200 new items" | 1860, with per-module floors (`RD-80`) |
| ITSO's "eleven guard modules, 210" figure vs tester's measurement | the named twelve-module set at `Ran 193, OK, skipped=0` (`RD-81`) |
| W5 claims `8.6` vs the routes landing at W6 | `8.5`/`8.6` close at W6 (`RD-82`) |
| designer's "no live region" substrate vs `R-OG-4.5`/`5.2` | substrate amended surface-scoped, red-first (`RD-86`) |
| designer's eight documents vs the route table's seven pages | seven documents (`RD-87`) |
| `aria-pressed` on a momentary refresh vs the toggle | one "Auto-refresh" toggle on three routes (`RD-88`) |
| architect's `<root>/service.sock` vs measured `ENOTSUP` | `RD-62` keeps one declared path; `RD-66` adds the seam; `RS-72` |
| ITSO's rotation lock vs `worker_lock` raising when held | `RD-71` plus rotation enumerating runs first (`DBA-OG-03`) |
| dry run vs a locking rotation | the dry run takes no lock (`RD-95`, `DBA-OG-04`) |
| analyst's one page vs designer's IA | one template, seven documents, links not client routing, one `<h1>` each |
| `R-OG-14.4`'s ten-name set unsatisfiable | twelve names with a private handle (`RD-84`, `RS-85`) |

## 4. Target design

### 4.1 Module map (closed 23-module list, unchanged)

| Path | Responsibility | Allowed imports | Lands |
| --- | --- | --- | --- |
| `orchestration/views.py` | one extracted helper `run_state()` returning the state word **and** the current step; `status_lines()` becomes its wrapper, output unchanged | as today | `W0` |
| `web/__init__.py` | docstring telling the truth about the four modules | — | `W7` |
| `web/gate.py` | unchanged: presence before verdict, three verdicts, three env names, loopback authority, `mode_of` seam | as today | — |
| `web/reader.py` | one read-only opener; **`db` becomes private** so the public set is the ten names plus `lock`, `recover`, `write`, `close` | as today | `W1` |
| `web/views_json.py` | every projection, JSON and escaped HTML; mirror set; profile parser; host snapshot reader. Receives an opener, never opens one | `html`, `json`, `..views`, `..pins`, `..transcripts`; **no** `sqlite3`, `socket`, `http`, `state`, `mcp` | `W1` |
| `web/client.py` | connector only: encode, connect, send, read one reply, raise a named unavailability; no mint, no digest, no status mapping | `json`, `socket`, `pathlib` | `W6` |
| `web/server.py` | pattern route table, `Host`/`Origin`, caps, timeouts, five headers on every answer **including `send_error`**, the `503` decision, one masked access line naming the route template | as today plus `.views_json`, `.client` | `W0`, `W1`, `W2`, `W6` |
| `orchestration/bridge.py` | the host-side write service, outside the served tier: one endpoint, one `Store` per mutation, run lock, token custody, audit writer, rotation, launch; one entry point `python -m orchestration.bridge serve` | `json`, `os`, `subprocess`, `sys`, `socket`, `threading`, `pathlib`, `.state`, `.transcripts` | `W5` |
| `orchestration/state.py` | three additive writable-only methods: `audit()`, `consume_token_in_transaction()`, and the audit write that joins the caller's transaction; `sha256[:8]` stays here | as today | `W5` |
| assets | `index.html` (one template, five slots), `app.css`, `app.js`, and the refreshed copy (`RD-90`) | — | `W2`, `W4`, `W6` |

The architect's ruling carried: `bridge.py` is not part of the served tier; `R-OG-14.1`'s zero over `orchestration/web/**` holds by putting the only writable opener beside `pins.py`, and the same assertion reads `Store(` **at least once** in `bridge.py` so the zero is not vacuous.

### 4.2 Route table

`ROUTE_TABLE` becomes rows of `(pattern, methods, target, content type)`; placeholders compile once into anchored segment classes, the path is never percent-decoded, pattern matches before method, a known row with a foreign method answers `405` with that row's own `Allow`.

Read rows (14): `/api/runs`, `/api/runs/{id}`, `/api/runs/{id}/steps/{step}`, `/api/runs/{id}/transcript`, `/api/questions/{id}`, `/api/od-report`, `/api/profiles`, `/api/profiles/{id}`, `/api/mcp/{slug}`, `/api/hub/status`, `/api/hub/questions`, `/api/hub/jobs`, `/api/providers`, `/api/ollama`.

Page rows (7, `RD-87`): `/`, `/runs/{id}`, `/questions`, `/profiles`, `/profiles/{id}`, `/providers`, `/ollama`; assets `/app.css`, `/app.js`.

**Mutating rows, exactly three** (`R-OG-10.6`): `POST /api/runs/{id}/control` (`stop`/`resume`/`retry` in the body), `POST /api/transcripts/rotate`, `POST /api/flows`. Run control is one row carrying three verbs precisely so the count is three and the withdrawn per-verb routes stay withdrawn. No row mints or spends a token, and no row answers a question.

### 4.3 The service protocol and its entry point

One endpoint (`service.sock`, one module literal, under the console state root); one JSON line each way; codes `ok`, `declined`, `busy`, `running_attempts`, `unknown_run`, `unknown_step`, `bad_request`, `bad_phase`, `path_outside_spec`, `too_large`, `internal`; absence, refusal or timeout maps to `503`. The endpoint is created owner-only, the peer's uid is checked before a request byte is read, and a declined confirmation is decided in `server.py` **before** any connection. R-A-48's custody holds: `bridge.py` is the only module that creates the endpoint.

**Corrected at the ninth review (`RG-45`, `RD-190`).** The peer-uid limb above is
**planned, not shipped**: `SO_PEERCRED`/`getpeereid` occur nowhere in `orchestration/`,
so what authorises the service today is the endpoint's `0o600` mode — inert on this
mount (`RS-02`) — and the loopback-only served tier. `RS-73` reads as if the check
existed and `RS-106` records its absence; the owed rule is `R-OG-8.8` in register §2.3.
A review must not read this sentence as a delivered control.

**Transport seam (`RD-66`, `RD-93`).** `bridge.serve(connected_socket)` and `bridge.connect(root)` are separated so the protocol can be exercised at `socket.socketpair()`; `connect(root)` raises the named unavailability when the family is absent. One two-branch landmark item asserts the round trip where the family exists and the named refusal where it does not — no skip, because a skip would breach the gate. The seam is exercised at the real `serve()` call site, so it never becomes a constant compared with itself.

**One entry point (`RD-83`).** `python -m orchestration.bridge serve [--root PATH]` starts the service; `python -m orchestration web` never writes. The package's second `if __name__ == "__main__"` block is named in the design record. No `web --service` dispatch and no `--check` flag exist.

**Rotation discipline (`RD-71`, `RD-95`).** Rotation enumerates runs first, then takes each run's lock in ascending **id** order with skip-if-held, so a held lock is never confused with an unknown run; the **dry run takes no lock and writes nothing**; archives are created `O_EXCL`. `retry` acts only with `acknowledge_uncertain: true` (`RD-72`), the admitted literal only, any other value `declined` with the token unspent.

### 4.4 Read parity with the console verbs

`views.py` stays the single source of truth for every decision-bearing value; `views_json.py` the single source for field names. `status_lines`' state-word block becomes `views.run_state()`, called by both renderers; no `views_json` module may import `sqlite3`, `state`, `Store` or `mcp`, asserted by an AST guard. Differentials compare **id sets and counts** against the console verbs on one seeded root, plus byte equality for the transcript, which is the same function.

### 4.5 Pages, accessibility and refusal rows

One template, seven documents, links rather than client routing, so one `<h1>` per page is structural. Per page: exactly one `<nav aria-label="Main">` with one `aria-current="page"`, one `<main>`, one `<title>` equal to the `<h1>`, an `lang` attribute, a heading sequence that never skips a level, no `<form>` anywhere, no inline script or style under the pinned CSP, and every subresource a same-origin path.

The refresh control is **one toggle** named "Auto-refresh" on `/`, `/runs/{id}` and `/questions`, and zero elsewhere; it stops the interval when switched off. The `aria-live` region carries **state changes only** — a step moved, a run finished, an action result, an error — never the one-second tick, and the "updated" timestamp sits outside it. A refresh moves no focus, resets no scroll and replaces no visible selection.

The contract's in-process assertions (all source-level; `BLK-WEB-RENDER` stands, `RS-04`):

| Criterion | Assertion |
| --- | --- |
| `1.4.3`, `1.4.11` | every declared token pair parsed from `app.css` reaches ≥ 4.5:1 for text and ≥ 3:1 for non-text |
| dark theme | either a `prefers-color-scheme: dark` token block or a single `color-scheme` declaration — not both |
| `2.4.7` | `:focus-visible` covers `a` and `button`, `outline-style` ≠ `none`, width ≥ 2 px, no rule resets it |
| `2.4.3` | focus order equals the declared DOM order |
| `1.4.4` | no fixed text height, no `overflow: hidden` on text, body ≥ 16 px relative |
| `1.4.10` | no `min-width` above 320 px; wide tables scroll; viewport meta present |
| `2.5.8` | every `button` and `a` declares ≥ 24 × 24 px |
| `2.3.3` | `prefers-reduced-motion` zeroes declared transitions, or none are declared |
| `4.1.3` | the region is empty in served markup, `aria-live="polite"`, `aria-atomic="true"`, written only on change |
| `3.3.1`, `3.3.3` | every rendered failure is one plain sentence naming cause and next step |
| `2.4.6` | heading order plus one `<h1>` per document |
| empty, loading | both states exist in the served markup before `app.js` runs |

A refusal row is an `<article data-clause="R-OG-x.y">` with a noun-phrase heading, the literal `not in this build` once, one clause token equal to its attribute, and **no interactive descendant and no disabled control**. `/providers` carries exactly five, in the order `12.4`, `12.5`, `12.6`, `13.3`, `13.4`; `/` carries one naming `14.5` with `RS-01`. The Ollama URL renders as `127.0.0.1:11434/v1` with no `://` literal, and the no-external-reference scan is a **reference** scan (`src`, `href`, `action`, `poster`, `cite`, `@import`, `url(`), not a literal-substring scan.

## 5. Scope

**In scope, 55 clauses.** `4.2` (host half), `4.3` (opener half), `4.5`, `4.6`, `4.7`, `4.8` (host half), `4.9`, `4.10` (host half); `5.1`–`5.4`, `5.7`–`5.10`; `6.1`–`6.5`; `7.1`, `7.2`, `7.4`, `7.5`; `8.1`–`8.7`; `9.1`, `9.2`; `10.1`, `10.2`, `10.4`–`10.7`; `11.1`–`11.4`; `12.1`–`12.3`, `12.7`; `13.1`, `13.2` (source claim only, `RS-86`), `13.4` (**delivered selection rule**, `RD-85`), `13.5`; `14.1`–`14.4`.

**Refusal-rendered, 5 clauses, no behaviour asserted** (`R-OG-13.5`): `12.4`, `12.5`, `12.6`, `13.3` (its confirmation limb is inadmissible, `RS-87`), and `13.4`'s **probe** limb.

**Deferred, 3 clauses** (`R-OG-14.5`): `4.1`, `4.4`, `14.5`; and within in-scope clauses only the publication or container halves of `4.2`, `4.3`, `4.8`, `4.10`.

**Withdrawn at v2.1, asking nothing:** `R-OG-5.5`, `5.6`, `7.3`, `10.3`.

55 + 5 + 3 = **63 live clauses**, accounted for clause by clause; 55 carry a behavioural assertion (`RS-88`).

**Out of scope:** `old_spec/` and `spec/` writes, profile editing, served token mint or spend, a served answer path, a question log under `docs/`, payment or cart actions, a second `achat monitor`, any `docker` command.

## 6. Increments, ownership and acceptance

### 6.1 Per increment

`W0` **Refactor, route seam, golden** — developer. Files: `views.py`, `web/server.py`, `tests/test_web_routes.py` (new), `tests/test_web_server.py`, the committed golden fixture. Acceptance: today's two routes and two assets still answer; `runs_text`, `status_lines`, `history_text`, `questions_text` byte-identical to the golden captured **in this commit**; `run_state` returns the state word and the current step and is called by both renderers; `recover=True` confined to `status_lines`; the access line records the route template at INFO **and** at `VERBOSE=1` (`RD-69`); `views.py:188-189`'s second "awaiting approval" render is covered (`RD-94`, `RS-91`).

`W1` **JSON read API and the opener limb** — developer. Files: `web/views_json.py` (new), `web/reader.py`, `web/server.py`, `tests/test_web_read_api.py` (new), `tests/test_web_reader.py`, `tests/support/seed_orchestration.py`, manifest `PENDING`. Acceptance: `R-OG-5.1`–`5.4`, `5.8`–`5.10`, `6.3`, `6.4`, `10.1`, `10.2`, `10.4`, `10.5`, `10.7`, `4.7`, and **`14.4`** with its plant (`RD-84`). Evidence: id sets and counts equal to the console verbs; four mirror slugs `200`, ten other tool names `404` with one proven present in `TOOLS`; one masked stderr line per call; `audit` count identical before and after; no body matches a 64-hex digest; store, transcript and `.lock` byte identity across the crawl; a planted secret renders `***REDACTED***` under `raw=1` as well as `raw=0` with a benign marker beside it; the opener's public set equals the fourteen declared names and a plant that re-exposes `db` reddens; the held-writer refusal is proved against a real `Store.write()` and the writer's commit still lands (`DBA-OG-02`).

`W2` **Console pages, `app.js`, refresh toggle** — developer, **reviewed by `product_designer`**. Files: `web/server.py`, `web/views_json.py`, `assets/index.html`, `assets/app.css`, `assets/app.js` (new), `tests/test_web_pages.py` (new), `tests/test_web_hygiene.py` (new), `tests/test_web_server.py`. Acceptance: `R-OG-4.5`, `4.6`, `4.8`, `6.1`, `6.2`, `6.5`, `5.2`'s one-second refresh. Evidence: the per-document matrix covering **the documents that exist at each commit** (`RD-87`); the §4.5 assertion table; the crawl over every page resolving every subresource to the bound authority with a planted external `<script src>` reddening it; the OD marker on exactly one option; no answer control anywhere; focus order equals the declared order; the toggle present on exactly three routes; `index.html`'s copy refreshed (`RD-90`).

`W3` **Profiles and the pin banner** — developer, **reviewed by `product_designer`**. Files: `web/views_json.py`, `web/server.py`, `assets/index.html`, `tests/test_web_profiles.py` (new). Acceptance: `R-OG-7.1`, `7.2`, `7.4`, `7.5`, `4.5`. Evidence: the id set equals `agents/*.md`; bodies byte-identical to the files; every non-safe method under `/api/profiles` answers `405` with its own `Allow`; a page walk leaves `git status --porcelain -- agents/` empty; a perturbed authority copy renders the banner and the unperturbed file renders none; each profile page's heading tree yields exactly one `<h1>` equal to its `<title>`, no skipped level, and the pin banner is static `role="status"` text carrying the literal.

`W4` **Providers, Ollama and the selection rule** — developer, reviewed by `product_designer` and `itso`. Files: `web/views_json.py`, `web/server.py`, assets, `tests/test_web_providers.py` (new), `tests/test_web_hygiene.py`, `tests/support/web_fixtures.py` (new), `tests/test_static_scans.py` (the equality split, `RD-79`). Acceptance: `R-OG-12.1`–`12.3`, `12.7`, `13.1`, `13.2` (source claim), `13.4`'s delivered selection rule, `13.5`, plus the five refusal rows. Evidence: seven cards from seeded host state; the Codex card carries no key field; zero key characters in the key area, one constant eight-character mask across three seeded key states, no `/replace|save|remove/i` control, no `type="password"`, the host command inside no form; **a text-only model cannot be selected for a run on seeded model state** while a native-tool model can; one refusal row per refused clause and a planted row naming no clause reddens the scan; no outbound request recorded; the bound authority is one module literal and the `BIND` variable only withdraws it (`RS-86`).

`W5` **Host-side write service** — developer, reviewed by `itso` and `dba_dwh_specialist`. Files: `orchestration/bridge.py` (new), `state.py`, `tests/test_web_service.py` (new), `tests/test_web_security.py` (new), `tests/support/seed_orchestration.py`, `tests/support/web_fixtures.py`, `tests/test_static_scans.py`, `tests/test_orchestration_module_manifest.py`. Acceptance: `R-OG-14.1`, `14.3`, `8.1`, `5.7`, `14.2`, `11.3`, `11.4`, plus the service-side absence precondition. Evidence: one mutation = one `Store` open and one run lock released in `finally`; an injected failure leaves no audit row, no mutation and **no spend**, and the paired success leaves all three; a failed mutation's token replays into the same refusal (`RS-95`); the token is required on all three actions and refused when withheld, expired or reused; no token value in any body, asset or log line; the `connect(root)` absence limb raises the named unavailability, creates no endpoint byte and leaves the store digest unchanged on both landmark branches; the **dry run takes no lock** and is byte-identical including the `.lock` set; one running attempt answers `409` and none rotates; a second rotation creates a distinct archive with `O_EXCL` and a third rotation on the same stem raises rather than overwrites; rotation enumerates runs, orders by `id` and skips a held lock without swallowing an unknown run; a planted symlink answers `404`; the launch argv, `cwd`, `DEVNULL`, minimal environment key set and first-line run id are recorded against a stub interpreter, and the paired outside-`spec/` path creates no run; `python -m orchestration.bridge serve --root <seed>` answers one round trip at `socketpair()`.

`W6` **Connector and the three mutating rows** — developer, **reviewed by `product_designer`** and `itso`. Files: `web/client.py` (new), `web/server.py`, assets (the launch confirmation), `tests/test_web_service.py`, `tests/test_web_security.py`, `tests/test_static_scans.py`, `tests/test_web_reader.py`, `tests/test_orchestration_module_manifest.py` (`PENDING` empty). Acceptance: `R-OG-8.4`, `8.5`, **`8.6`**, `11.1`, `11.2`, `10.6`, `10.7`, `9.1`, `9.2`. Evidence: each action acts exactly once **through the transport seam** (on this host the same route answers `503`, `RS-72`); each is refused when the token or the confirmation is withheld; a foreign `Origin` answers `403` without a service call; **with the socket absent each mutating route answers `503`, writes exactly one `Error: ` line and leaves the store digest unchanged, on both landmark branches**; the five headers appear on `400`, `414`, `501`, `505` **and** on every library-generated status, a planted `send_error` reddening it; `POST /api/tokens` and `POST /api/hub/tokens` answer `404` with the page's own `Origin`; a forced error is one sanitised line; the confirmation copy is quoted from the interaction guidelines, defaults to the safe choice, and returns focus to the trigger.

`W7` **Carriers, design record and closure** — documentalist, **reviewed by `product_designer`**. Files: `docs/tasks/orchestrator-gui-v2.4.0.md` (new), `docs/releases/v2.4.0.md`, `CHANGELOG.md`, `docs/design/orchestrator-console.md` (new), `docs/design/component-inventory.md` (new), `docs/design/interaction-guidelines.md` (new), `docs/design/wcag-2-2-aa-checklist.md`, `docs/design/README.md`, `docs/README.md`, `tests/test_design_checklist.py`, `web/__init__.py`. Acceptance: the documentation gate in §11 and the guard moves of `RD-86`.

### 6.2 Ownership

One worktree, one writer at a time: `web/server.py` is touched by four increments, the assets by three, and both guard modules by more than one, so parallel lanes would collide (`RD-92`). **Lane A:** `views.py`, `web/views_json.py`, `web/reader.py`, `web/server.py`, assets, `tests/support/seed_orchestration.py` (shared), `tests/test_web_{routes, read_api, pages, profiles, providers, hygiene}.py`, `tests/test_web_{gate, reader, server}.py`. **Lane B:** `state.py`, `orchestration/bridge.py`, `web/client.py`, `tests/test_web_{service, security}.py`. **Shared, sequentially edited:** `tests/support/seed_orchestration.py` (W1, W5), `tests/support/web_fixtures.py` (W4, W5), `tests/test_static_scans.py` (W4, W5, W6), `tests/test_orchestration_module_manifest.py` (W1, W5, W6). `orchestration/__main__.py` is **not** edited this run (`RD-83`).

### 6.3 Guard moves (in the commit that creates the need, red-first)

| Commit | Move |
| --- | --- |
| `W0` | the golden fixture is created and pinned |
| `W1` | `PENDING` loses `web/views_json.py`; the opener's public-set assertion lands with its plant |
| `W2` | the per-document matrix and the asset rows (`index.html`, `app.css`, `app.js`) are created; `tests/test_web_server.py`'s no-`<script>` assertions become "no inline script, one same-origin `app.js` under the pinned CSP" — written red first (`RS-92`) |
| `W4` | the network equality is **split**: `TIER_NETWORK_ALLOWLIST = {"orchestration/web/server.py"}`, the `acpgen/gui.py` equality untouched, a non-empty assertion on both; the refusal-row scan lands in `test_web_hygiene.py` |
| `W5` | `TIER_NETWORK_ALLOWLIST` gains `orchestration/bridge.py` (red first: the set names it while the file is absent); `PENDING` loses `orchestration/bridge.py` |
| `W6` | `PENDING` becomes empty; `TIER_NETWORK_ALLOWLIST` gains `orchestration/web/client.py` and now equals R-A-48's three paths, `acpgen/gui.py` never entering it |
| `W7` | the design substrate: checklist rows `2.2.2`, `4.1.3`, `1.4.13`, `2.3.1`, `3.2.1`, the counts in `tests/test_design_checklist.py` and the `docs/design/README.md` row — all red-first (`RD-86`, `RS-92`) |

A stale guard is corrected in the commit that breaks it, with a comment naming the clause; no guard is deleted to make a check pass, and `DECLARED_COUNT` stays 23.

### 6.4 Clause ownership — the ten clauses the first revision left unowned

| Clause | Owner | Assertion |
| --- | --- | --- |
| `R-OG-14.4` | `W1` | the opener's public set, the three `WorkflowError` refusals, the `recover=True` control |
| `R-OG-13.4` (delivered limb) | `W4` | a text-only model cannot be selected; a native-tool model can |
| `R-OG-13.2` | `W4` | source claim: one bind literal, the variable only withdraws it, no second port (`RS-86`) |
| `R-OG-4.2`, `4.9`, `4.10` | `W0`/`W6` | already green in `test_web_gate.py`/`test_web_server.py`; W6 adds the `Origin`-before-routing and `405` limbs |
| `R-OG-8.2`, `8.3`, `8.7` | `W5`/`W6` | the kill scan, redaction at write and read, and the key-absence scan over the crawl, stderr, `audit`, store bytes and `git ls-files` |
| `R-OG-9.1`, `9.2` | `W6` | three environment names, one `Error: ` line before the bind, exit `1` without the mount |
| `R-OG-4.5` (focus limb) | `W2` | `:focus-visible` ≥ 2 px, no reset rule |

No other live clause is unowned: each appears in exactly one increment's acceptance list or in the deferred table of §5.

## 7. Task order and previews

| Step | Task | Owner | Preview (native Windows shell, `cwd` = worktree root) | Expected |
| --- | --- | --- | --- | --- |
| 1 | `W0` | developer | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_server test_web_routes` | `OK`, the page and the golden unchanged |
| 2 | `W1` | developer | `$env:ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1; .venv/Scripts/python.exe -m orchestration web --root <seed> --port 8765`, then `curl.exe -s http://127.0.0.1:8765/api/runs` | JSON id set equals `python -m orchestration list` |
| 3 | `W2` | developer | open `http://127.0.0.1:8765/` | runs, live steps, open questions, the Auto-refresh toggle, one refusal row |
| 4 | `W3` | developer | `curl.exe -s http://127.0.0.1:8765/api/profiles/developer` | body identical to `agents/developer.md` |
| 5 | `W4` | developer | `curl.exe -s http://127.0.0.1:8765/api/providers` | seven cards, five refusal rows |
| 6 | `W5` | developer | `.venv/Scripts/python.exe -m orchestration.bridge serve --root <seed>`, then `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_service test_web_security` | one `ok`/`declined` round trip at `socketpair()`, or the named unavailability with exit 1 (`RS-72`) |
| 7 | `W6` | developer | `curl.exe -X POST -H "Origin: http://127.0.0.1:8765" "http://127.0.0.1:8765/api/transcripts/rotate?max_bytes=1&dry_run=1"`, then again with the service stopped | rotated nothing; `503` and one `Error: ` line with an unchanged store digest |
| 8 | `W7` | documentalist | `git show --stat <sha>` | the carriers of §11 in the commit |

A fresh temp root reports `0777`/`0666`, so **every served preview** takes `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` (`RD-93`, `DBA-OG-11`). The seed is built with `tests/support/seed_orchestration.py` from `tests/`; it has no CLI, so the preview names the helper call.

## 8. Material decisions

Thirty-four decisions stand (`RD-62`…`RD-95`); eighteen were taken at this review. What a reader should look at first:

1. **`AF_UNIX` is treated as absent (`RD-66`, `RS-72`).** Measured on both drivers. One declared endpoint, a transport seam and `503` on the mutating routes — the spec's own absent-service limb. Reversible by one constant.
2. **No `spec/` or `old_spec/` write (`RD-63`, `RS-85`).** The failing clauses are implemented to the stricter reading; six clause corrections are recorded verbatim for the next write.
3. **The token is required on all three actions (`RD-67`), and the guarantee is "at most once applied" (`RS-95`).**
4. **Header totality (`RD-68`) and log sanitisation (`RD-69`)** — both are measured escape paths.
5. **The green criterion is the project driver (`RD-64`), floor 1860 (`RD-80`), the mode limb planted (`RD-65`).**
6. **Rotation takes each run's lock with skip-if-held (`RD-71`); `retry` needs an explicit acknowledgement (`RD-72`); the dry run takes no lock (`RD-95`).**
7. **The service has one entry point (`RD-83`); the run commits on the task branch only (`RD-77`).**

## 9. Reservations

**Forty-seven rows.** Thirty-five `RS-*`: `RS-72`–`RS-85` from the plan step, `RS-86`–`RS-97` from this review, and the nine carried. Twelve `DBA-OG-*`, recorded in the register with an owner and a reopen condition each (`RD-78`). Load-bearing: `RS-72` (`AF_UNIX`), `RS-86` (`13.2` demoted), `RS-88` (coverage is 55 of 63), `RS-92` (the amended design substrate), `RS-14` (the withheld ITSO verdict), `RS-84` (the authority documentation this run may not write), and `DBA-OG-01` (a mutation can make the poll answer `503`).

## 10. Verification

**10.1 Gate.** Green = the project driver, two commands, no exclusion, no new skip, floor **1860**: `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'` → `Ran ≥ 1860 tests`, `OK (skipped=11)`, exit 0. The skip limb is an **identity**: 11 skipped, 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`, plus a **static** limb — no skip decorator in the new modules and no new skip site outside `test_achat_*` (`RS-89`). Each new module declares its own item floor; `MIN_TESTS = 55` is untouched and is not the justification (`RS-90`). WSL is not evidence.

**10.1.1 Inside-guard set.** The named twelve modules — `test_static_scans`, `test_web_static_scans`, `test_achat_static_scans`, `test_orchestration_module_manifest`, `test_suite_size`, `test_web_ownership`, `test_spec_authority`, `test_spec_blob_pin`, `test_design_checklist`, `test_design_asbuilt`, `test_release_docs`, `test_runner_parity` — measured at the review as `Ran 193`, `OK`, `skipped=0`. Re-measured, never predicted (`RD-81`).

**10.2 Mode limb.** Verdict expectations derived from measured `facts`; both branches proved by planting `gate.mode_of` (`0o700/0o600` and `0o777/0o666`) with a "seam was used" assertion, so a plant cannot pass vacuously; one item keeps an honest self-consistency read of the mount. OS enforcement stays unproven (`RS-02`).

**10.3 Clause → check → plant.** The map **accounts for** all 63 live clauses: 55 carry a behavioural assertion with a permanent plant, 5 are verified only as refusal renderings, 3 are deferred; of the 55, four assert the host half only. Coverage is stated per clause and never as a percentage, and the phrase "63/63" is not used as demonstrated coverage (`RS-88`). A check whose plant cannot be written is demoted with a reservation.

**10.4 Red-first.** Write the check against the pre-fix code, paste the observed failure line into the note, land the change, keep the plant as a shipped control, record what it proves. Guard moves are red-first too, and no plant is left applied.

**10.5 Fixtures.** `seed_orchestration.py` gains defaulted keywords (`transcripts`, `open_questions`, `attempts`, `paused`); `tests/support/web_fixtures.py` supplies the synthetic provider and Ollama host state, a perturbed authority copy, hostile page values, **one named fixture per refusal row**, a held `.lock`, an `uncertain`/`failed`/`paused` step, a zero-run store, a used and an expired token row, and the `recover=True` copy helper; it **reuses** `tests/support/renderer_fixtures.write_transcript` rather than growing a second transcript builder (`DBA-OG-10`). Nothing opens the live `.acp-orchestrator/`.

**10.6 Not claimed.** No container, image, healthcheck or `SIGTERM` (`RS-01`, `RS-03`); no Ollama stop; no live reachability of `127.0.0.1:11434` (`RS-06`, `RS-86`); no usage percentage, model count or native tool-call probe; no rendered pixel, contrast measurement or assistive-technology pass (`RS-04`, `RS-92`); no `0600`/`0700` evidence (`RS-02`); no live agent spawn; no real `AF_UNIX` bind (`RS-72`); no security clearance (`RS-14`); no repo-wide key-name scan beyond the five measured paths (`RS-64`); no rotation or launch audit row (`RS-94`).

**10.7 Validate checklist.** (1) clean tree at the reviewed commit on `task/orchestrator-gui-v2.4.0`; (2) full discover `Ran ≥ 1860`, `OK (skipped=11)`, exit 0; (3) skip census 11 = 6 PTY + 5 Windows, none outside `test_achat_*`, plus the static skip limb; (4) the twelve-module guard set, re-measured, `skipped=0`; (5) authority and working-spec digests unchanged, no re-pin owed; (6) byte identity across the read crawl — store digest, transcript digest set, `.lock` name set, `audit` row count — with the paired `recover=True` copy showing one lock and a moved digest; (7) `git grep -n docker -- tests/ orchestration/web/` → 0; (8) every `HTTPConnection(` in `tests/` resolves to loopback (`127.0.0.1` or `gui.HOST_ADDRESS`); (9) `--root <absent>` → exit 1, one `Error: ` line, nothing created; (10) both seam branches exercised and the mutating route's live answer is `503`; (11) `PENDING` empty and all 23 declared modules on disk; (12) the five refusal rows on `/providers` in order plus one `14.5` row on `/`; (13) one matrix row per document; (14) the checklist still has its 55 rows, six blocked subjects pinned and no conformance word; (15) a red-first failure line recorded for every guard move; (16) clean tree after the suite. Tester and ITSO approve **the same commit** before integration.

## 11. Documentation deliverables

`docs/tasks/orchestrator-gui-v2.4.0.md` (new note: twelve sections plus annex, one read-with line about the older note, per-increment status and evidence); this run's register; `docs/releases/v2.4.0.md` (compact: what it carries, how to use it, verification results filled at `validate`, limitations, and a status paragraph saying plainly that merge, push, tag and the `v2.4.0` branch are the console operator's acts); `CHANGELOG.md` entries inside the existing category blocks, the `Not in force` notice verbatim with one `Read with:` line (`RD-76`); `docs/design/orchestrator-console.md` (design record: derived-from line, wireframes, the ADR for the transport seam and the second `__main__` block, no `surface:` or `as-built:` marker); `docs/design/component-inventory.md` (refresh toggle, live region, refusal article, provider card, pin banner, confirmation, empty state — seven states each); `docs/design/interaction-guidelines.md` (refresh timing, reduced motion, the console's keys, the web `Error:` templates); `docs/design/wcag-2-2-aa-checklist.md` (amended rows, `proxy` kept, no conformance word beside a `BLK-*` code); `docs/design/README.md` (the registry row, discharging or re-declaring `RS-81`); one `docs/README.md` index row.

Design artifacts owed: wireframes (ASCII, one per page) and a walkthrough = the W2/W6 previews exercised at 320/768/1440 px **at source level**; the component inventory, the interaction guidelines and the checklist rows. Not owed: image mockups (no tool, plain-text channel), SUS and ta***REDACTED*** measurement (no test population), rendered-pixel and assistive-technology evidence (`RS-04`).

Documentation gate: both green commands reproduce with the same 11 skips; every anchor present and in order; every figure reproducible or labelled with its commit; register and note agreeing row for row; the three documentation predicate modules green; no conformance word beside a `BLK-*` code; no secret, token value or absolute local path in any carrier.

## 12. Risks

| Risk | Mitigation |
| --- | --- |
| `AF_UNIX` absent, so the three actions answer `503` live | the seam proves the protocol and the refusal; the real bind is supplementary; `RS-72`, `RS-93` |
| A mutation makes the poll answer `503` with corruption wording | fail-closed asserted; wording recorded; `DBA-OG-01`, `RS-97` |
| `views.run_state` moves bytes the suite pins | a golden captured in W0, asserted byte-identical after |
| The template refactor breaks the accessibility contract on a later page | a per-document matrix, so a new page without a row reddens |
| The design substrate blocks the script the spec requires | the split amendment is scheduled at W7 and red-first; `RD-86`, `RS-92` |
| 200 new items slow the suite | baseline 93.1 s for 1660 items; new modules targeted; one discover run |
| Guard widening hides a regression | every widening is red-first, in the commit that creates the need |
| Rotation overwrites an archive or loses appended bytes | `O_EXCL` create and a "raise rather than overwrite" check; `DBA-OG-12` |
| A token replays after a failed mutation | the guarantee is stated as "at most once applied" and the replay is asserted; `RS-95` |
| Coverage reads as complete when 8 clauses carry no behavioural check | per-clause wording, never a percentage; `RS-88` |

## 13. Role coverage

| Role | Recorded contribution | Where |
| --- | --- | --- |
| `team_lead` | framing, baseline, waves, rule-10 draft; at review the verdict, thirteen findings, clause arithmetic, role ruling | §0, §3, §6.4, §13 |
| `spec_specialist` | gate with conditions; deferrals; four spec defects; normative wording | §2.2, `RS-84`–`RS-87` |
| `analyst` | clause coverage, ten outcomes, readings in force | §1, §5, §10 |
| `architect` | module map, route table, protocol, parity; at review the allowlist split, the `503` split, the single entry point | §4, §6.3, `RD-79`, `RD-82`, `RD-83` |
| `dba_dwh_specialist` | store matrix, transaction shape, fixtures, no schema change; at review the twelve `DBA-OG` rows | register §2.2, §10.5 |
| `itso` | control table, three required changes, `ENOTSUP`; at review the narrowed `13.2`, the `13.3`/`13.5` ruling, the substrate extension | §4.3, §10.6, `RS-72`–`RS-79`, `RS-86`, `RS-87` |
| `developer` | feasibility, ownership, guard moves, baseline; at review the withdrawn flags and the corrected previews | §6, §7, `RD-83`, `RD-91`, `RD-93` |
| `tester` | gate amendments, the clause map, modules, validate checklist; at review the honest coverage restatement and floor 1860 | §10, `RD-79`–`RD-81`, `RS-88`–`RS-90` |
| `documentalist` | carriers, register skeleton, release outline; at review the design-artifact carriers | §11, `RD-75`, `RD-76` |
| `product_designer` | **delivered, applicable, not no-impact**: IA, wireframes, in-process accessibility contract, refusal-row wording, evidence ceiling; at review the W3/W6 review gap and ten contract additions | §4.5, §11, `RD-86`–`RD-89`, `RS-92` |

**Required-role gaps: none unresolved.** The one gap the review found — designer review absent from W3 and W6 — is closed by assignment, not by a reservation, because the role is available. The `dba_dwh_specialist` carrier gap is closed by recording its twelve rows. The mechanism note (the lead could not delegate from its own session; the primary thread dispatched) cost no consultation.

**Unavailable roles and their impact: none.** Every role was applicable and delivered.

## 14. Operator authorisations outstanding

None of these blocks the run in `dev`; each is recorded here and in the register so the operator can answer at approval or later.

1. **Delivery boundary.** This run commits on `task/orchestrator-gui-v2.4.0` only. Merge to the default branch with `--no-ff`, the push, the `v2.4.0` branch and the tag are the console operator's acts after both verdicts (`RD-77`).
2. **A separate `spec/` write** would pin the six clause corrections (`RS-85`, `RS-86`, `RS-87`). Until the operator authorises it, those clauses are implemented to the stricter reading and reported.
3. **W5/W6 land at seam level on this host.** "This run delivers every increment" therefore means the three actions answer `503` live while the protocol, the refusals and the lock discipline are proved in-process (`RS-72`).
4. **The console page auto-refreshes**, which required amending two pinned accessibility substrate rows (`RD-86`). The alternative — a manual refresh only — is one commit of difference if the operator prefers it.
