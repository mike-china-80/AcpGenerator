# Plan of run 0f551bf6afd1

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

release v2.5.0
Implement spec/orchestrator_gui.md. That file is the request and defines the scope.
Build on the code already delivered in v2.4.0: fix and extend it, do not rewrite it.
Priority: R-OG-16, then R-OG-17 with R-OG-12 and R-OG-13, then R-OG-19, R-OG-20 and R-OG-18.
Where a clause of old_spec/acpgen_and_monitor.spec forbids what these ask (module
list, network family, mutating routes), amend it with an S1 item and re-pin.
Split into increments if useful; this run delivers every one of them.
Work on branch task/orchestrator-gui-v2.5.0 and leave the worktree committed.

## Plan

I'll start by reading the worktree instructions and locating the draft plan and recorded specialist input.

Baseline facts reproduce on disk. I'll start the gate in the background and hold the first consultation wave.

Wave 1 is in. Dispatching the targeted second wave on the remaining gaps (design scope, security amendment set, interface split).

Baseline reproduced on both interpreters (1723 OK on 3.14.10; 1083 / failures=21 / errors=34 on 3.11.16). Writing the dev-phase carrier now.

Wave 3 returned four corrections, all folded in. Here is the reviewed plan.

---

# Plan — release v2.5.0, run `0f551bf6afd1`

**Request:** `spec/orchestrator_gui.md` (707 lines) — clauses `R-OG-16`…`R-OG-20` with `R-OG-12.4`–`12.6` and `R-OG-13.3`–`13.5`, on top of the v2.4.0 code, extended and repaired, never rewritten.
**Branch:** `task/orchestrator-gui-v2.5.0` · **Phase:** `dev` (`agents/team_lead.md` rule 10: nothing blocks) · **Plan revision 2**, reviewed read-only at `cfc31a7` and `f43c3a1`.
**This step wrote one file and committed it:** `docs/tasks/run-0f551bf6afd1-decisions.md` (`f43c3a1`) — twenty-six decision rows (`RD-270`…`RD-295`) and fifteen reservations. `docs/plans/run-0f551bf6afd1-plan.md` is written by the console from this message (`R-A-54`); no `spec/`, `old_spec/` or `agents/` byte was written and no secret is in the tree.

---

## 1. Scope

**Delivered this run, in the operator's priority order:** `R-OG-16` (actions that work on this host), `R-OG-17` with `R-OG-12.4`–`12.6` and `R-OG-13.3`–`13.5` (usage read from the CLI first, "Test", the Ollama model actions), `R-OG-19` (run steps, readable transcript, run plan), `R-OG-20` (launch window, agent and model per step), `R-OG-18` (ten themes), then the release record. **Ten increments**, one task branch, one synchronized commit per increment; the run is delivered only when all have landed (`R-A-55`).

**Extended, not rewritten:** `orchestration/web/{server,views_json,gate,reader,client}.py`, `orchestration/web/assets/`, `orchestration/bridge.py`, `orchestration/state.py`, `orchestration/{views,__main__,backends,delivery,pins}.py`, the `docs/design/` corpus, and their tests. One new module all run: `orchestration/web/document.py` (`S1-47`).

**Not in this run** (unchanged deferrals, `R-OG-14.5`): image, healthcheck, published port, `SIGTERM`, container limbs, Ollama "Stop", any `0600`/`0700` claim on the workspace mount.

**No live database, no Oracle connection, no credential.** Every check runs offline on seeded stores and synthetic provider data.

---

## 2. Measured starting point

| Fact | Measured value (this step, `cfc31a7`) |
| --- | --- |
| Authority blob | `7e5988f4…f94c`, **4554** lines, `pins.verdict()` = `pinned`, pin commit `c0f48f4` |
| Working spec / French mirror | `4a836a28…e729` / 707 lines · `7e067a1e…6006` / 613 lines |
| Gate, `.venv/Scripts/python.exe` **3.14.10** | `-m unittest discover -s tests` → **Ran 1723, OK, exit 0**, 182.8 s (re-run by this review) |
| Census, `/usr/bin/python3` **3.11.16** | Ran 1083, **FAILED (failures=21, errors=34)**, exit 1, 163.0 s — **a census, never a verdict** (`RS-271`); 34 errors are not 34 modules: 17 modules fail to import (`ruamel` peers absent), 17 errors are runtime; "not a regression" is **withdrawn** until a parent-commit comparison exists (`RD-293`) |
| `orchestration/` modules | **23** on disk = `DECLARED_COUNT` (`tests/test_orchestration_module_manifest.py:44`) |
| Route table | 23 `GET` + 3 `POST` rows (`orchestration/web/server.py:76-102`); five `not in this build` rows served (`views_json.py:131`) |
| Suite floor | `MIN_TESTS = 55` (`tests/test_suite_size.py:16`) — asserts nothing about this suite; a floor constant is created at P0 (`RD-291`) |
| Contract literals | `tests/support/contracts.py` **does not exist**; created at P0, owned by the tester (`RD-287`) |

---

## 3. Decisions

Full rows, reasons, rejected options and operator questions: `docs/tasks/run-0f551bf6afd1-decisions.md`.

| ID | Decision |
| --- | --- |
| RD-270 | Write service is a daemon thread started **inside `web.server.build_server()`**, between the store gate (`:1386`) and `ConsoleServer(...)` (`:1387`); `main()` untouched, so no file has two writers. Failed bind stops and joins before one `Error: ` line — never a second listener |
| RD-271 | Endpoint `/run/user/<uid>/acpgen-orchestrator/<sha256(resolved root)[:16]>.sock`, dir `0700`, socket `0600`; liveness by `connect` not `exists()`; `nt` keeps `<root>/service.sock` (`RS-267`) |
| RD-272/283 | `R-OG-17.1` text untouched; source 3 exercised **loopback only** (`RS-259`) |
| RD-273 | Reading at `<root>/usage/<provider>.json`, `0600`, atomic `replace`, one `views_json` accessor |
| RD-274 | `steps.agent/model` + `attempts.agent/model` snapshots; `_migrate_scope()`; `create()`'s step INSERT names its columns (`state.py:367-370` is positional); read tier never migrates |
| RD-275 | `attempts.owner` = `<os-family>/<host>/<pid>/<start-tick>`, heartbeat 60 s / grace 180 s, vetoing in `recover()` **and** `stop()` |
| RD-276 | "New run" = `<a target="_blank" rel="noopener" href="/launch">`; `<select>`s in a `<fieldset><legend>` with a `<label>` each; JSON `fetch` POST — CSP is `form-action 'none'` |
| RD-277 | `step` = row of `steps`, vocabulary `AGENT_STEPS` (six); `phase` = `runs.phase` (`dev`/`prod`) — the authority's own glossary agrees |
| RD-278/291 | Three-row gate; floor `1723` asserted only on the gate interpreter, the census row carries a `BLK-` id |
| RD-279/287 | Every closed set from one data constant + an independent literal in `tests/support/contracts.py` (tester-owned, created P0); carrier census starts at P0 |
| RD-280 | No rendered nonce; outbound actions POST-only with `confirm: true`; peer-uid where a real socket exposes it; residual is `RS-260` |
| RD-281 | Typed request renders **disabled with its reason**; the check asserts that one branch (`RS-268`) |
| RD-282 | `R-OG-20.1` verbatim — no "or tab" rewrite; one browsing context, browser decides (`RS-272`) |
| RD-284/285 | Amendment set: **six S1 items** — five in P0 (`S1-42`…`S1-46`), one at I3 (`S1-47`); three writes, three pins, three ITSO verdicts |
| RD-286 | I2 → I2a/I2b, I4 → I4a/I4b; seam one-way A→B; `pins.py` belongs to A |
| RD-288 | `serve_in_thread(root) -> (thread, stop)` on a `threading.Event`; stop+join in `serve()`'s `finally`; `signal`/`threading` stay out of `orchestration/web/` |
| RD-289 | `document.py` is a pure renderer; `plan_text()` and masking stay in `views_json` (`test_web_reader.py:577-581` pins the opener set to `{server.py}`) |
| RD-290 | Every user-facing increment carries `docs/design/` rows in its own commit, with `COMPONENT_NAMES`/`CRITERION_ROW_COUNT` re-derived |
| RD-292/293/294/295 | Lessons cite resolving ids + `L17`; census recorded honestly; working spec gains a version row and the `step`/`phase` harmonisation; five scan surfaces and `LAUNCH_ENV_KEYS` set equality |

---

## 4. Increments, ownership, acceptance, previews

Two writers, disjoint files. **A (backend):** `orchestration/{bridge,state,views,__main__,backends,delivery,pins}.py`. **B (web):** `orchestration/web/{server,views_json,gate,reader,client,document}.py`, `orchestration/web/assets/*`, `docs/design/*`. **Fixtures:** developer, `tests/support/{seed_orchestration,web_fixtures}.py`. **Tests and contracts:** tester, every new module, every re-aimed assertion, `tests/support/contracts.py`. **Spec text:** spec_specialist. Integrator per increment: the writer whose half lands last; the other writer reviews before the commit.

| # | Increment | Outcome for the user | Owner | Needs | Acceptance checks (each with a paired plant) |
| --- | --- | --- | --- | --- | --- |
| **P0** | Amendment A: `S1-42` (§10 item 2 fourth form; `R-A-48` body **and** Check — egress holder is `bridge.py` reached through `http.client`, so `urllib` stays `0` and `test_static_scans.py:129-131` survives verbatim), `S1-43` (§2 in-scope bullet; **§11's CLI block gains `python -m orchestration web`**; mints `R-A-58` confirmed gesture + peer uid, `R-A-59` egress custody — no proxy env, no redirect, no `CERT_NONE`, host pinned, `R-A-60` per-step agent and model incl. literal validation), `S1-44` (§22's stale "closed the module list at fifteen files"), `S1-45` (`R-A-43`+`R-A-44` restated for the in-process service and the gesture; `R-OG-10.6`'s closed three mutating routes replaced by the enumerated set), `S1-46` (Part D: strike "Refused in this build (`RS-06`)" from `R-OG-12.4/12.5/12.6/13.3/13.4`, mark each superseded in place, restate Part D `R-OG-13.5` as disabled-with-reason, retire `RS-06`); working-spec version row + §19/§20 `step`/`phase` harmonisation + mirror; **re-pin #1**; spec gate; ITSO verdict #1 | The governing text and the request agree, so implementation reads a requirement instead of rediscovering a refusal | spec_specialist (register rows: team_lead) | — | `pins.verdict()` = `pinned` at the new pair, pin commit touches `orchestration/pins.py` alone; `test_spec_truthup` `range(1,47)` and `range(42,61)`, `R-A-58..60` each with one keyword and one `*Check:*`, `§22` entered in `AMENDED_BLOCKS` so a mint without its Check reddens; re-adding "Refused in this build" to a temporary copy of Part D reddens `S1-46`'s control; mirror id-set equality; `test_no_og_clause_is_stated_in_two_files` green with its plant; `contracts.py` + `test_carrier_figures.py` exist; `test_v250_floor.py` asserts `1723` on 3.14.10 and records `BLK-GATE-CENSUS` elsewhere; `git status --porcelain -- agents/` empty |
| **I1** | `R-OG-16.1`–`16.4` | One command serves the page, and Stop, Resume, Retry, rotation and launch all act on the real run | A | P0 | One command, **all five actions end-to-end on one real socket**, state read back, each with its refusal plant; planted `start_service=False` → `503` + one `Error: ` line; `0777` runtime dir → exit 1, one line, no socket; killed service restarts and Stop succeeds; two concurrent starts → loser creates no byte (census over root **and** runtime dir); workspace on `/mnt/c` binds and Stop succeeds from the page; failed bind leaves no second listener; foreign-OS attempt (heartbeat 10 s, injected clock) stays `running` from `status` and `stop`, 600 s finishes it; legacy owner-less row still recovers; banner equality-pinned; `signal`/`threading` scan stays `0` with a plant |
| **I2a** | Service half of `R-OG-17.1`–`17.3`, `R-OG-12.4`–`12.6`, `13.3`–`13.4` | The page can read usage and drive provider actions without leaving the machine | A | I1 | Stub CLI status parsed into percentages, windows, reset dates, source, time, persisted at `0600` atomically; probe env **set-equal** to `bridge.LAUNCH_ENV_KEYS` (`test_web_service.py:1103` raised from `⊆`), a dict carrying `ANTHROPIC_API_KEY` reddens; deadline asserted as a band over five samples; outbound call is loopback-only, follows no redirect, reads no proxy variable, pins the host; `POST` without `confirm:true` → `declined` **and** zero connections; a raising restorer keeps its named refusal |
| **I2b** | Served half: gauges, estimate, "Test", Ollama actions, **five refusal rows retired** | Each provider card states what it knows, and its controls act once confirmed | B | I2a | Gauge + text value + source + time per window; exhausted quota shows the refusal date; the no-percentage card shows the three values and the estimate label; "Test" → `3`, unreachable → state + one `Error: ` line; model list with size and quantization; Measure gives both verdicts, text-only unselectable; Download/Uninstall act once after a confirmation naming model and GB, none after refusal, list reflects the result; refusal census `0` with a planted row; `13.5` disabled-with-reason when the service is unreachable; page crawl spawns nothing, opens no connection; key suffix absent from body, stderr, **process log**, audit row, sidecar, store bytes and `git ls-files`; mutating set re-derived with per-row foreign `Origin` → `403` and the positive control; design rows for the five new components and the `Error: ` tone |
| **I3** | `R-OG-19.1`–`19.4` + `S1-47` (`document.py`, §4 list 23 → 24) + **re-pin #2** + ITSO verdict #2 | A run reads as a story: its six steps, a transcript a person can read, and its plan | B (+ spec_specialist for the text) | I2b | Six steps in `AGENT_STEPS` order with attempt count and derived duration (`null`, never `0`), current one marked in text not colour alone; who speaks (agent/tool/console); three chunks → one paragraph; tool call one line with outcome and expandable detail; thoughts collapsed; errors highlighted; no `{`, no line of another step; raw view one click; **an appended record appears without a reload**; secret masked in both views; plan renders headings and a table beginning at `<h3>`, absent plan says so, planted `<script>`, `</table><script>`, `javascript:` href and `" onerror=` render as text, no link emitted; `document.py` imports no `Path`/`socket`/`sqlite3`; console golden byte-identical; `DECLARED_COUNT = 24` with the authority fence line and `old_spec:381` in the same commit; `test_spec_truthup` re-aimed to `range(1,48)` |
| **I4a** | Storage and console operands of `R-OG-20.2/20.3` | A run can be told which agent and model to use, and keeps them | A | I3 | Two different pairs both stored; each attempt records its pair and keeps it across `retry`; a vanished model fails the attempt naming it, no fallback; `a;b`, `$(id)`, `a b`, `-x`, `../m` rejected before any spawn; fresh vs migrated `table_info` equal; half-migration refused with one `WorkflowError`; read tier migrates nothing (store `sha256` identical on a v2.4.0-shaped root) |
| **I4b** | Page fields and per-attempt display | The run page says who produced each attempt | B | I4a | The run page shows agent and model per attempt from a seeded store; a v2.4.0-shaped root renders `not recorded` and never a `503`; design rows updated |
| **I5** | `R-OG-20.1/20.4` | "New run" opens a launch surface that follows the run it creates | B | I4b | One `<a>` with `target`/`rel`, no `window.open(`, no `<form>`, no inline handler, CSP untouched; five pickers in a fieldset with labels and an "apply to all" writing all five; confirmed launch creates exactly one run and the page follows it (steps, transcripts, plan), declined creates none; unavailable model disabled with its reason; typed request renders **disabled with its reason** (one branch); reflow: no `min-width` above 320 px, no px `width`, `overflow-wrap:anywhere` on transcript and plan text, tables and `pre` scroll inside `main`, planted `min-width:90rem` reddens; focus-visible outline ≥2 px at ≥3:1 at source level on every new control; `/launch` wireframe, `launch-form`/`step-picker`/`apply-to-all`/`availability-list` component rows, key map |
| **I6** | `R-OG-18.1`–`18.3` | Ten themes that hold their contrast, chosen once and remembered | B | I5 | Ten `[data-theme]` blocks each redefining every token; `:root` Light plus one `prefers-color-scheme` block emitted **before** the ten; `color-scheme` in all eleven; per-block token parser replaces `tokens()` (one dict today, nine themes unmeasured); expected sets per theme in `contracts.py`; pair count derived from `18.3`'s subjects, not a stated 15; planted `#cccccc` in Sand reddens Sand only; one planted low-contrast pair per theme reddens; eleven options including System; cleared storage follows the system (proxy wording, `RS-264`); no `<button>`, no inline style or script, `dataset` only; `test_web_hygiene.py:94,120-129,254` re-derived with plants |
| **I7** | Release record **and the third authority write**, in this order: authority write → spec gate → **re-pin #3** → **ITSO verdict #3 at the new blob** → then the figures: `docs/tasks/orchestrator-gui-v2.5.0.md`, register closure, `docs/releases/v2.5.0.md`, `CHANGELOG.md`, `docs/README.md`, `docs/team-workflow.md` eleven-profile reconciliation, `docs/design/README.md` row + corpus pins, per-increment `N` table, 3.11.16 per-module table | The release is documented by figures that regenerate, at a blob whose verdict was re-issued for it | documentalist (+ spec_specialist) | all | Every figure row regenerated by its named command; register ⇄ note ⇄ release id sets equal both ways; no verified row cites a deferred limb or a `BLK-*` code; the pin table equals `pins.py`; the census table carries a cause per row; the note's declared section count equals its own count |

**Previews** after I1, I2b, I3, I5, I6: `git archive <sha> | tar -x -C build/previews/<sha>`, then `./.venv/Scripts/python.exe -m unittest discover -s tests`, `python3 -m orchestration web --root <seeded> --port 0`, one confirmed action per increment, and the state read back. Known limits travel with each preview.

---

## 5. Specification amendment and blob pin

**Three writes, three pins, three ITSO verdicts** (`RD-284`, `RD-285`). Each write records `git rev-parse HEAD`, `sha256sum` and `wc -l` on the committed text and whether the blob differs; each pin lands in its own commit in `orchestration/pins.py:27-30`; every citation in flight is re-anchored by heading; the French mirror moves in the same commit as the English.

| Write | Items | Why it is needed |
| --- | --- | --- |
| P0 | `S1-42`…`S1-46` | Part D is the component's single live text and still refuses five asked-for behaviours; §11 declares no `web` command; `R-A-48` bans the egress holder; `R-A-43/R-A-44` assume a served tier that holds no service; `R-OG-10.6` closes the mutating set at three |
| I3 | `S1-47` | `document.py` cannot be declared before it lands: `DECLARED_COUNT` equals the module set on disk, so the spec line and the module ship in one commit |
| I7 | End-of-run authority documentation (`AGENTS.md`) | ACP flow, the eleven profiles and the console are documented at each run's end; the figures are written only after the verdict at the new blob |

The sentence owed verbatim in the note, the register and the release document: *the authority blob moved from `7e5988f4…f94c`/4554 to `<new sha>`/`<n>` at `<rev>`; the specification gate is re-run and its verdict re-issued at the new blob, and the ITSO verdict must be re-issued at the new blob before the next landing.*

---

## 6. Lessons from earlier reviews

Drawn from the refusal records of runs `b4123a8825d5` (14 returns), `174c396c2829` (3) and `4bd0ee82e6c9` (2). Records, not instructions: each row is the rule and the check that prevents it **from the first increment**. Where a checker could not exist before the release document, the row says **armed at I7**.

| # | Class of error in those records | Rule | Check that prevents it |
| --- | --- | --- | --- |
| L1 | A carrier figure its own artefact contradicts (four runs over five timings, "three" where the same page says five, 172/167 against 169/164) | one figure, one home, one command, one revision (`R-A-53`,`R-A-55`) | `test_carrier_figures.py` re-runs every figure row; one changed digit reddens (created P0, complete at I7) |
| L2 | A withdrawn or superseded act restated as live (the SE-2 table asserting a re-issue the narrative withdrew) | a superseded sentence keeps its marker in place, never disappears | no verified row cites a deferred limb or a `BLK-*`; a plant that restates `RS-06`'s refusal reddens `S1-46`'s control |
| L3 | A check that cannot fail (masking, escaping, "no path" limbs, an `ENFORCED`/`DEGRADED` pair that never compares) | no clause without a red-capable control or a `BLK-` id | the clause matrix; a row carrying neither fails review — `RS-262/263/264/265/266/271` account for every blocked limb |
| L4 | A plant that stays green when the fix is reverted, or an expected value read from the module under test | the plant reverts the shipped line; expected sets live in `tests/support/contracts.py` | red-first ledger row per fix; editing the contract literal **and** the module constant each redden |
| L5 | A refusal path that creates a byte (`state.sqlite3`, a 32 768-byte `-shm`, an unencoded `file:` URI, a stale socket) | a refusal creates nothing | whole-root census before/after on adversary roots with a planted creator; I1's two-start and killed-service plants |
| L6 | A timing claim with no band, or a bound quoted as an identity ("under 1 s" at 1.00–1.02 s; the 1.75× bound) | a timing assertion states bound, samples, measured range, margin | the probe deadline as a band over five samples; the note carries the range |
| L7 | Local paths or tracebacks in a message (an absolute account path, `File "` lines, a `Server:` banner, a 25-line traceback) | one sanitized `Error: ` line, no path, no traceback, no banner | scan of every body and stderr line for the workspace root, `/mnt/`, `/home/`, `/run/`, `File "`; a raising handler reddens it; the readiness thread prints nothing |
| L8 | Evidence claiming more artefacts than it measured (five roots, one removal control) | an evidence row enumerates exactly what it measured | the row's count equals its enumerated list length, parsed by the carrier census |
| L9 | An environment-dependent red counted as green, or one green counted twice (2 of 6 red; 10 green of 13) | three gate rows, exclusions named per module with error class, floor asserted | `RD-278`/`RD-291`; the 3.11.16 row carries `BLK-GATE-CENSUS` and no verdict |
| L10 | Citations that do not resolve, or one id stated twice (`R-OG-8.11`, `R-OG-4.9` twice, Part D duplication) | every cited id resolves in force in exactly one file | `ClauseCitationTests` extended, mirror id-set equality, duplicate-id scan, `§22` in `AMENDED_BLOCKS` |
| L11 | A closed-set pin drifting (`>=14` over 23 rows, the 23-file list, focus count, refusal count, the mutating three) | one data constant, re-derived in the same commit, independent contract literal | `DECLARED_COUNT` = `ls orchestration/**/*.py`; route, refusal, theme, focus and mutating sets re-derived, each with its plant |
| L12 | A guard weakened or deleted in the commit that makes it pass | guard inversion, never deletion | `git diff` shows no removed `assert` without a named replacement proving the same violation; the note's inversion table |
| L13 | A fourth environment name, or a spawn path read from `PATH`/`HOME`; a probe env compared with `⊆` | `R-OG-9.1` and the allowlist are set-equality | AST equality over `os.environ` extended to subprocess env; a planted fourth name reddens; probe path from seeded host state |
| L14 | A secret or its four-character suffix reachable on a new egress path | `R-OG-8.7` + `R-A-45` on five surfaces | planted-key scan over crawl corpus, stderr, **process log**, audit rows, sidecar, store bytes and `git ls-files`; the `.gitignore` limb declared unsatisfiable (`RS-261`), never claimed |
| L15 | Accumulation, or a sweep swallowed by a live handle (1008 temp roots / 22 790 files; an atexit sweep that leaves the tree when a handle is open) | any check naming a temp or runtime directory proves a before/after census **and** an open-handle limb | I1's endpoint census with a planted stale socket and a planted open handle |
| L16 | A defect the implement step could have fixed still failing review (six and seven Low carrier rows returned late) | pre-review self-audit: one table, one command per row | the developer's hand-off table in the note; the tester's read-only carrier audit before the note closes |
| L17 | A finding declared closed whose reproduction still stands at the reviewed SHA; a diagnostic that stopped naming its cause while "one `Error: ` line" stayed green (`RG-46`→`RG-51`) | a finding closes only by re-running its original reproduction at the reviewed SHA | the review record carries the reproduction command and its output per closed row; a closing row without one is returned |

---

## 7. Roles: contributions, review waves, gaps

Ten consultations were made at the `plan` step (read-only, three waves) and are **reused**; this review added a second and third wave instead of re-running them.

| Role | Contribution (recorded; full text in the note) | Review |
| --- | --- | --- |
| team_lead | Coordination, precedence, this reconciliation; no code | Waves 1 and 3: plan completeness, ownership, dependency edges, S1 count, I7 ordering, the floor check. Ruled: approval-ready after four corrections, all folded |
| analyst | Increment backlog, Given/When/Then per clause, the five refusal rows coupled to delivery, ambiguity readings, `BLK-` markers | — |
| spec_specialist | `S1-42`…`S1-47` framing, the endpoint-vs-`R-OG-9.1` conflict, pin constants, mirror and citation sweep | Wave 1: found Part D still refusing five clauses (`S1-46`), the missing §11 command line, the unsatisfiable `range(43,61)`, the `step`/`phase` clause list, the third write |
| architect | Service thread, per-root endpoint, owner+heartbeat veto, `document.py`, ten theme blocks, no new opener | Wave 2: the `main()` insertion point does not exist (`build_server`), no stop path, `exists()` as liveness, `pins.py` unowned, `document.py` purity, the token-parser inversion |
| dba_dwh_specialist | Additive schema, idempotent migration, positional-insert defect, duration derivation, sidecar carrier, indexes | — |
| itso | Endpoint directory and peer-uid ruling, probe gate/credential/scrub, model literal validation, `R-A-48` correction, its reservations | Wave 2: `R-A-44`'s token custody vs the gesture (`S1-45`), `R-OG-10.6`'s closed three, the egress holder via `http.client`, five scan surfaces, the three-verdict obligation, reservation corrections |
| developer | Feasibility, corrected dependency edges, file ownership, red-first plan, comment overclaims, self-audit table | — |
| tester | The gate statement, per-clause matrix with paired controls, guard inversions, regression naming, carrier census, what it refuses as evidence | Wave 1: the floor with no asserting constant, the 3.11.16 taxonomy, three of five R-OG-16.3 actions unchecked, five `19.2/19.3` limbs unchecked, `tests/support/contracts.py` and `test_carrier_figures.py` absent, `L17` |
| documentalist | Carrier structure, figure discipline, register numbering, release-document claim ceiling, eleven-profile reconciliation | — |
| product_designer | Design impact **yes**: token set and computed contrast for ten themes, launch-window interaction, transcript grammar, gauges, disabled controls, in-process accessibility contract | Wave 2: the record was incomplete — it named no deliverable path and missed the `docs/design/` corpus; per-increment rows, screen sizes 320/768/2560, `RS-264` split into three limbs, the pair count, the `≥3`/`color-scheme` inversions, `<fieldset>` labels |

**No impact:** none — every consulted role reported actionable findings.
**Required-role gaps:** none. `operator_delegate` was not consulted: rule 6's pre-check resolved every decision from an active rule or an endorsed recommendation, so no OD was posed. The tester's and the ITSO's independent review of each synchronized commit remain owed in the review phase at the same SHA.

---

## 8. Reservations opened in `dev`

`RS-259` source 3 loopback-only (itso; reopen when a non-loopback egress carrying `R-A-59` is authorised) · `RS-260` a scripted `POST` can carry `confirm:true` (itso; a gesture-bound credential exists) · `RS-261` `R-OG-8.7`'s `.gitignore` limb unsatisfiable (spec_specialist+developer; the Check is amended to a measurable predicate) · `RS-262` POSIX mode limbs `BLK-POSIX-MODE` (itso; the state root reports modes) · `RS-263` cross-OS liveness in process only `BLK-CROSS-OS` (tester; a second OS writes `attempts.owner`) · `RS-264` three rendered limbs `BLK-WEB-RENDER` — painted pixels and contrast, focus-ring appearance in ten themes, the opened window (product_designer; a renderer runs on the host or a manual pass over a preview) · `RS-265` live provider CLIs unverified `BLK-PROVIDER-CLI` (itso; one status command run per provider) · `RS-266` Ollama download progress `BLK-OLLAMA-PULL` (developer; a live pull) · `RS-267` peer-uid skipped on `socketpair`/`nt`; `nt` endpoint fallback (itso; a real `AF_UNIX` socket on `nt`) · `RS-268` typed request disabled (analyst; `create vibe` proven offline) · `RS-269` 3.14.10 vulnerability consultation owed, the record binds 3.14.7 (itso; all three re-verdicts carry one) · `RS-270` stale-endpoint unlink race (developer; two concurrent starts driven) · `RS-271` 3.11.16 is a census `BLK-GATE-CENSUS` (tester; I7's per-module table) · `RS-272` window-or-tab (product_designer; one manual pass) · `RS-273` `state.sqlite3` and `worker_lock` stay on 9p (architect; an open+lock measured there).

---

## 9. Verification, delivery, what this does not authorise

1. Every increment: green 3.14.10 full discover (`Ran N`, `OK`, exit 0, `N ≥ 1723` and rising), the floor asserted, `git status --porcelain` empty, then **one commit** on `task/orchestrator-gui-v2.5.0`.
2. Tester and ITSO review the same synchronized SHA; any commit change revalidates the affected controls. A defect the implement step can fix still fails review (`L16`).
3. The console owns plan approval, merging with `--no-ff`, the push and the release branch; this plan authorises no push to the default branch and no tag.
4. Phase `dev`: findings above are reservations, not blockers. Nothing here permits committing a secret.

---

## 10. What the operator needs to decide or authorise

1. **Approve this plan** (revision 2). The console owns the approval and the step transition.
2. **Authorise the amendment route**: six S1 items, three authority writes, three pins and three ITSO verdicts — including `S1-46`, which lifts Part D's own refusal of the five provider behaviours.
3. **Answer later, not now** (next run's OD report, decided as the prudent reversible option here): `nt` endpoint fallback, the third usage source's loopback narrowing, `R-OG-20.1`'s window-versus-tab wording, AAA versus AA for the two high-contrast themes, per-CLI model-selection verification, and the `docs/design/` vocabulary where the profile says "pass/fail".

Nothing else is owed: no required role is missing, no increment is deferred, and every clause of `R-OG-12.4`–`12.6`, `13.3`–`13.5` and `R-OG-16`–`R-OG-20` has an owner, a check and a preview.
