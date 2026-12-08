# Plan of run 0f551bf6afd1

Written by the orchestration console from the `plan` step (passed), phase dev.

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

I'll start by reading the governing documents: AGENTS.md, the task spec, and the role files I need.

Context is clear enough to delegate. I'll run the consultations in waves: framing first (analyst, spec specialist, architect), then focused specialists, then an independent critic on my draft.

The baseline run came back red, which the plan must account for. Let me look closely.

All nine consultations are in. Before I fix the plan, I'll have an independent critic attack my draft decisions and increment split.

All consultations and the independent critique are in, and I have measured the baseline on both interpreters. Writing the plan.

# Plan — release v2.5.0, run `0f551bf6afd1`

**Request:** `spec/orchestrator_gui.md` (707 lines) implements clauses `R-OG-16`…`R-OG-20` on top of v2.4.0.
**Branch:** `task/orchestrator-gui-v2.5.0` · **Phase:** `dev` (`agents/team_lead.md` rule 10: nothing blocks)
**Plan revision:** 1, proposed for approval · **This step wrote no file and committed nothing** (worktree clean at `2619392`).

---

## 1. Scope

**Delivered this run, in the operator's priority order:** `R-OG-16` (actions that work on this host), `R-OG-17` with `R-OG-12.4–12.6` and `R-OG-13.3–13.5` (usage read from the CLI first, "Test", the Ollama model actions), `R-OG-19` (run phases, readable transcript, run plan), `R-OG-20` (launch window, agent and model per phase), `R-OG-18` (ten themes), then the release record. Seven increments, one task branch, one synchronized commit per increment; the run is delivered only when all of them have landed (`R-A-55`).

**Extended, not rewritten:** `orchestration/web/{server,views_json,gate,reader,client}.py`, `orchestration/web/assets/`, `orchestration/bridge.py`, `orchestration/state.py`, `orchestration/{views,__main__,backends,delivery}.py`, and their tests. One new module all run: `orchestration/web/document.py`.

**Not in this run** (unchanged deferrals, `R-OG-14.5`): image, healthcheck, published port, `SIGTERM`, container limbs, Ollama stop, and any `0600`/`0700` claim on the workspace mount.

**No live database, no Oracle connection, no credential.** Every check runs offline on seeded stores and synthetic provider data.

---

## 2. Measured starting point (this step, `2619392`)

| Fact | Measured value |
| --- | --- |
| Authority blob | `7e5988f4…f94c`, **4554** lines, `pins.verdict()` = `pinned` |
| Working spec | `4a836a28…e729`, 707 lines; French mirror 613 lines |
| Gate, Windows interpreter `.venv/Scripts/python.exe` **3.14.10** | `-m unittest discover -s tests` → **Ran 1723 tests, OK, exit 0**, 166.8 s |
| Gate, this host's `/usr/bin/python3` **3.11.16** | Ran 1083, **FAILED (failures=21, errors=34)**, exit 1 — 34 module `ImportError`s (`ruamel` and peers absent), 21 filesystem/mode-dependent items. Not a regression: not a suite |
| `orchestration/` module count | **23** (`DECLARED_COUNT`, `tests/test_orchestration_module_manifest.py:44`) |
| Route table | 23 reads + 3 mutating rows; **five** `not in this build` rows still served |
| `AF_UNIX` under `/mnt/c` (9p) | bind → **EOPNOTSUPP (errno 95)**; `/run/user/1000` is `0700` and binds |
| Test item total | 1723 static `def test_` over 59 modules — equals the 3.14.10 `Ran` figure |

The v2.4.0 note's `Ran 2016` describes a pre-withdrawal tree; this tree's figure is 1723. Every later figure in this run names its command, interpreter, host and commit.

---

## 3. Decisions

Each is the most prudent reversible option; each becomes a row in `docs/tasks/run-0f551bf6afd1-decisions.md` (numbering continues at **RD-270** / **RS-259**).

| ID | Decision | Reason | Rejected |
| --- | --- | --- | --- |
| D-OG-01 | `bridge.serve_in_thread(root)` daemon thread, started by `server.main()` after the store gate and before the bind | `R-OG-14.4` + AST scans forbid `Store`/`worker_lock`/`audit`/`popen` under `orchestration/web/`; `__main__.py` must not gain a `--service` flag (`test_no_web_service_dispatch_exists`) | a second command, a subprocess, or a `--service` dispatch |
| D-OG-02 | Endpoint `/run/user/<uid>/acpgen-orchestrator/<sha256(root)[:16]>.sock`, dir `0700`, socket `0600`, refused on absent/symlinked/foreign-owner/`mode & 0o077`; `nt` keeps `<root>/service.sock`; `endpoint(root)` signature kept | `R-OG-16.2` forbids a Windows mount; `os.getuid()` is a process credential, not an environment name, so `R-OG-9.1`'s three names hold | `tempfile.gettempdir()` (reads `TMPDIR`, a fourth name), a uid-only path (cross-root collisions) |
| D-OG-03 | Sources 1 (CLI status) and 2 (on-disk CLI data) implemented; source 3 narrowed to loopback-only in `P0`; no source → reason, no gauge | `R-A-48` forbids `urllib` package-wide; `R-OG-17.3` already provides the honest path | striking source 3 outright (narrows the request without a rule) |
| D-OG-04 | A reading lives in `<root>/usage/<provider>.json`, `0600`, atomic `replace`, written only by the service, read by one `views_json` accessor; absent/corrupt/stale version → no reading, no gauge | a third `Store(` in `bridge.py` inverts pinned scans; `host_state.json` is forgeable test input | a store table; `host_state.json` |
| D-OG-05 | `steps.agent`/`steps.model` (`TEXT NULL`) + `attempts.agent`/`attempts.model` snapshot; one `_migrate_scope()` shaped on `_migrate_phase`; `create()`'s step INSERT names its columns; the read tier never migrates; absence renders `not recorded` | `state.py:367-370` inserts positionally — a new column breaks every later `create` | a `step_scope` table (new `STORE_TABLES` entry, FK, `drop_run` limb) |
| D-OG-06 | `attempts.owner` = `<os-family>/<host>/<pid>/<start-tick>`, `attempts.heartbeat` (60 s write, 180 s grace), vetoing in `recover()` **and** `stop()`'s orphan limb | the two OS families do not see each other's locks; a seeded worker-less attempt must still recover | family-only comparison (never self-heals, or is not a veto) |
| D-OG-07 | "New run" is `<a id="new-run" target="_blank" rel="noopener">` to `/launch`; pickers are `<select>`s; submission is a JSON `fetch` POST from `app.js` | the pinned CSP is `form-action 'none'`; `window.open(` is scanned; a `target=_blank` link opens a separate window or tab with no popup blocker | `window.open`, an HTML `<form>` |
| D-OG-08 | Glossary pins `step` = a row of the run's `steps` table, vocabulary `backend.AGENT_STEPS` (six); `phase` = `runs.phase` (`dev`/`prod`). Role profiles are not edited | `agents/team_lead.md:9` is narrative prose, not the storage vocabulary; editing profiles is outside the request | rewriting a role profile to match a table |
| D-OG-09 | Gate is three named rows, never one identity: 3.14.10 full discover (the only "green"), 3.11.16 census with per-module exclusions, and web+orchestration subset rows for clause verdicts. Floor re-derived at 1723 | the recurring review failure is a green claim that does not reproduce | one `Ran N` line |
| D-OG-10 | Every closed set is re-derived from one data constant plus an independent literal contract in `tests/support/contracts.py`; existing pinned counts are re-aimed with their plants kept | a test reading its expected value from the module under test cannot fail | hand-edited counts per increment |
| D-OG-11 | No nonce in rendered HTML (`R-OG-14.3` forbids a rendered authorising value). The new outbound actions are POST-only with `confirm: true`, with a crawl proving zero service calls and zero spawns; the residual ("a script can POST `confirm:true`") is a reservation. `SO_PEERCRED` checked where a real socket exposes it, skipped with a named reason on `socketpair`, never claimed on `nt` | keeps `R-OG-14.3`'s Check true and states what is not enforced | a rendered nonce; "refused where absent" (breaks the offline surface) |
| D-OG-12 | A typed request reuses the console's existing `create vibe "<request>"` through the service; if it cannot be proven offline it renders disabled with its reason and a reservation opens | `R-OG-11.3`'s argv is the file form only; `spec/` is never written by a route | a temporary file under `spec/` |

---

## 4. Increments, order, ownership and acceptance

Two writers only, disjoint file sets. **A (backend):** `orchestration/{bridge,state,views,__main__,backends,delivery}.py` + the one `main()` edit in `web/server.py`. **B (web):** `orchestration/web/{server,views_json,gate,reader,client,document}.py`, `orchestration/web/assets/*`. **Fixtures:** one owner (developer) for `tests/support/{seed_orchestration,web_fixtures}.py`. **Tests:** tester owns every new module and every re-aimed assertion; the developer amends only the inversions the plan names.

| # | Increment | Owner | Depends on | Acceptance checks (all with a paired plant) |
| --- | --- | --- | --- | --- |
| **P0** | Register + amendment A: `S1-42` (§10 item 2 fourth form; `R-A-48` body **and** Check corrected, discharging `RS-141`/`RS-163`), `S1-43` (§2 synopsis gains `web` and `bridge serve`; mints `R-A-58` confirmed gesture, `R-A-59` egress custody, `R-A-60` per-step agent and model); working-spec text: glossary `step`/`phase`, §17.1 source 3 loopback-only, §19.2/19.3/20.1/20.3 wording, §20.1 "a separate window or tab"; French mirror; **re-pin #1**; spec gate; ITSO re-verdict #1 with its §1 consultation record | spec_specialist (register rows: team_lead) | — | `pins.verdict() = pinned` at the new pair; `tests.test_spec_truthup` with `range(1,44)`/`range(43,61)`; new mirror id-set equality test; new `test_no_og_clause_is_stated_in_two_files`; `git status --porcelain -- agents/` empty |
| **I1** | `R-OG-16.1–16.4`: `serve_in_thread`, endpoint relocation, stale-endpoint probe, peer-uid, `_migrate_scope` (owner + heartbeat), cross-OS veto | A | P0 | One command serves and acts, planted `start_service=False` → `503` + one `Error: ` line; `0777` runtime dir → exit 1, one `Error: ` line, no socket; modes asserted on tmpfs only, state-root modes stay `BLK-POSIX-MODE`; `EOPNOTSUPP` on `/mnt/c` and a bound socket on `/run/user` as two measured rows; foreign-OS attempt (heartbeat 10 s) stays `running` from `status` and `stop`, 600 s finishes it; legacy row with no owner/heartbeat still recovers (`test_web_reader.py:133-149` green) |
| **I2** | `R-OG-17.1–17.3`, `R-OG-12.4/12.5/12.6`, `R-OG-13.3/13.4/13.5`: probe spawn + parse + sidecar in `bridge.py`, gauges, estimate label, "Test", Ollama list/Measure/Download/Uninstall, **five** refusal rows retired | B + A (bridge) | I1 | Stub CLI status renders percentages, windows, reset dates, source and time; page crawl spawns nothing and makes zero service calls; no-source card renders the reason and **zero** gauge element; estimate labelled; "Test" → `3` / unreachable → state + one `Error: ` line; Measure gives both verdicts, text-only unselectable; each model action acts once after confirmation, none after refusal; refusal census `0` with a planted row reddening it; probe env is a default-deny allowlist naming none of the nine key variables; no 4-character key suffix in body, stderr, audit row or sidecar; deadline asserted as a band over five samples |
| **I3** | `R-OG-19.1–19.4` + `S1-44` (module `orchestration/web/document.py`, §4 list 23 → 24) + **re-pin #2** + ITSO re-verdict #2 | B | I2 | Six steps in `AGENT_STEPS` order with attempt count and derived duration (`null`, never `0`, when no attempt); `approval` reads `awaiting approval` on page, JSON and status line 3; three chunks → one paragraph, no `{`, no line of another step, raw view one click, secret masked in both views; plan renders headings and a table with its `#` starting at `<h3>`, absent plan says so, planted `<script>` renders as text; console golden byte-identical |
| **I4** | `R-OG-20.2/20.3`: `steps`/`attempts` scope columns, console operands, `session/new`/`thread/start`, per-attempt record | A (+ `views_json` fields by B) | I3 | Two different pairs both stored; each attempt records its pair and keeps it across `retry`; vanished model fails the attempt naming it, no fallback; `a;b`, `$(id)`, `a b`, `-x`, `../m` rejected before any spawn; fresh vs migrated `table_info` equal; half-migration refused with one `WorkflowError`; the read tier migrates nothing (store `sha256` identical on a v2.4.0-shaped root) |
| **I5** | `R-OG-20.1/20.4`: `/launch` document, availability list with disabled reasons, window-follows-run | B | I4 | One `<a>` with `target`/`rel`, no `window.open(`; `/launch` carries no `<form>` and no inline handler (CSP untouched); five pickers with "apply to all" writing all five; confirmed launch creates exactly one run and the page follows it, declined creates none; unavailable model disabled with its reason; typed request either works end to end or renders disabled with its reason |
| **I6** | `R-OG-18.1–18.3`: ten `[data-theme]` blocks, `:root` Light + `@media (prefers-color-scheme: dark)`, one `<select>` with System + ten ids, storage persistence | B | I1 (independent of I2–I5) | Ten distinct ids, each redefining all tokens; all fifteen pairs meet 4.5:1 / 3.0:1 unrounded with the worst case recorded; planted `#cccccc` in Sand reddens Sand only; eleven options incl. System; cleared storage follows the system; no `<button>`, no inline style or script; the `color-scheme`, focus-count and endpoint-list pins re-derived with their plants |
| **I7** | Release record: note `docs/tasks/orchestrator-gui-v2.5.0.md` (34 → full), register closure, `docs/releases/v2.5.0.md`, `CHANGELOG.md`, `docs/README.md` row, `docs/team-workflow.md` eleven-profile reconciliation, `tests/test_carrier_figures.py` | documentalist | all | Every figure row regenerable by its named command; register ⇄ note ⇄ release id sets equal both ways; no verified row cites a deferred limb or a `BLK-*` code; the pin table equals `pins.py`; the note's section count equals its own declared count |

**Previews** (after I1, I2, I3): `git archive <sha> | tar -x -C build/previews/<sha>`, then `./.venv/Scripts/python.exe -m unittest discover -s tests`, `python3 -m orchestration web --root <seeded> --port 0` with one confirmed action per increment, and the expected state read back. Known limits travel with each preview.

---

## 5. Specification amendment and blob pin

Two writes, two pins, two ITSO re-verdicts. Each write records `git rev-parse HEAD`, `sha256sum` and `wc -l` measured on the committed text, and whether the blob differs; each re-pin lands in its own commit in `orchestration/pins.py:27-29` (never in a test); each citation in flight is re-anchored by heading. The sentence owed verbatim in the note, the register and the release document: *the authority blob moved from `7e5988f4…f94c`/4554 to `<new sha>`/`<n>` at `<rev>`; the specification gate is re-run and its verdict re-issued at the new blob, and the ITSO verdict must be re-issued at the new blob before the next landing.*

---

## 6. Lessons from earlier reviews

Each class below is drawn from the records of runs `b4123a8825d5`, `174c396c2829` and `4bd0ee82e6c9`. They are records, not instructions; each row is a rule and the check that enforces it **from the first increment**.

| # | Class of error seen in those reviews | Rule | Check that prevents it |
| --- | --- | --- | --- |
| L1 | A carrier figure its own artefact contradicts (counts of runs, sections, files, rows) | `R-A-61`: one figure, one home, one command, one revision | `tests/test_carrier_figures.py` re-runs every figure row; one changed digit reddens |
| L2 | A withdrawn or superseded act restated as live (the `SE-2` table) | `R-A-63` claim ceiling; superseded text keeps its marker | no verified row cites `BLK-*` or `R-OG-4.1/4.3/4.4/8.3/14.5`; a plant reddens |
| L3 | A check that cannot fail (masking, escaping, "no path" limbs) | `R-V25-T-04`: no clause without a red-capable control or a `BLK-` id | the clause matrix; a row carrying neither fails review |
| L4 | A plant that stays green when the fix is reverted, or an expected value read from the module under test | plant reverts the shipped line; expected sets live in `tests/support/contracts.py` | red-first ledger row per fix; changing the contract literal **and** the module constant each redden |
| L5 | A refusal path that creates a byte (`state.sqlite3`, `-shm`, unencoded `file:` URI, stale socket) | a refusal creates nothing | whole-root census before/after on five adversary roots with a planted creator |
| L6 | A timing claim with no band, or a bound quoted as an identity ("under 1 s" at 1.00–1.02 s) | a timing assertion states bound, samples, measured range, margin | probe deadline asserted as a band over five samples; the note carries the range |
| L7 | Local paths or tracebacks in a message (absolute account path, `File "` lines, a `Server:` banner) | `R-OG-8.4` widened: one sanitized `Error: ` line, no path, no traceback | scan of every body and stderr line for the workspace root, `/mnt/`, `/home/`, `/run/`, `File "`; a handler that raises reddens it |
| L8 | Evidence claiming more artefacts than it measured (five roots, one control) | an evidence row enumerates exactly what was measured | the row's count equals its enumerated list length, parsed by the carrier census |
| L9 | An environment-dependent red counted as green, or a green counted twice (2 of 6 red; 10 green of 13) | `R-V25-T-01/02/03` + D-OG-09 | three gate rows, exclusions named per module with error class, floor re-derived |
| L10 | Citations that do not resolve, or ids stated twice (`R-OG-8.11`, `R-OG-4.9` twice, Part D duplication) | every cited id resolves in force in exactly one file | `ClauseCitationTests` extended, mirror id-set equality, duplicate-id scan |
| L11 | A closed-set pin drifting (`>=14` over 23 rows, the 23-file list, focus count, refusal count) | `DEV-1`/`DEV-3`: one data constant, re-derived in the same commit, independent contract literal | manifest `DECLARED_COUNT` = `ls orchestration/**/*.py`, route/refusal/theme/focus sets re-derived, each with its plant |
| L12 | A guard weakened or deleted in the commit that makes it pass | `R-V25-T-03` guard inversion, never deletion | `git diff` shows no removed `assert` without a named replacement that proves the same violation; the note's inversion table |
| L13 | A fourth environment name, or a spawn path read from `PATH`/`HOME` | `R-OG-9.1` + `SPEC-OG-03` | AST equality over `os.environ` reads extended to subprocess env; a planted fourth name reddens; the probe path comes from seeded host state |
| L14 | A secret or its 4-character suffix reachable on a new egress path | `R-OG-8.7` + `S-4` | planted-key scan over the crawl corpus, stderr, audit rows, the sidecar and `git ls-files`; the `.gitignore` limb is declared unsatisfiable (`RS-149`), never claimed |
| L15 | Accumulation or a sweep swallowed by a live handle (`1008` temp roots, `22 790` files) | any check naming a temp or runtime directory proves a before/after census and an open-handle limb | I1's endpoint census with a planted stale socket **and** a planted open handle |
| L16 | A defect the implement step could have fixed still failing review | pre-review self-audit: one table, one command per row | the developer's hand-off table is in the note; the tester runs a read-only carrier audit before the note closes |

---

## 7. Roles consulted, and gaps

Ten consultations, three waves, all read-only in this worktree.

| Role | Contribution (recorded in full in the plan's task note) |
| --- | --- |
| team_lead | Coordination, wartime precedence, this reconciliation; no code |
| analyst | Increment backlog, Given/When/Then per clause, the five refusal rows coupled to delivery, ambiguity readings, `BLK-` markers |
| spec_specialist | `S1-42`/`S1-43`/`S1-44` framing, the endpoint-vs-`R-OG-9.1` conflict, pin constants in `pins.py`, mirror and citation-sweep obligations |
| architect | Design and interfaces: service thread, per-root endpoint, `owner`+heartbeat veto, `document.py`, ten theme blocks, no new opener name |
| dba_dwh_specialist | Additive schema and idempotent migration, positional-insert defect, duration derivation, sidecar carrier, indexes |
| itso | Endpoint directory and peer-uid ruling, probe gate/credential/scrub, model literal validation, `R-A-48` correction, the reservations it keeps |
| developer | Feasibility, corrected dependency edges (only real ones), file ownership, red-first plan, comment overclaims, self-audit table |
| tester | The gate statement, per-clause matrix with paired controls, guard inversions, regression naming, carrier census, what it refuses as evidence |
| documentalist | Carrier structure, figure discipline, register numbering, release-document claim ceiling, the eleven-profile reconciliation |
| product_designer | Design impact: **yes** — token set and computed contrast for ten themes, launch-window interaction, transcript grammar, gauges, disabled controls, in-process accessibility contract |

**No impact:** none — every listed role reported actionable findings.
**Required-role gaps:** none. `operator_delegate` was not consulted: rule 6's pre-check resolved every decision from an active rule or an endorsed recommendation, so no OD was posed. `spec_specialist` was consulted although the operator's list does not name it, because `S1` amendments route through that gate. The tester's and ITSO's independent review of the synchronized commit remain owed in the review phase, at the same SHA, with the ITSO verdict re-issued at the new blob.

---

## 8. Reservations opened in `dev` (owner, reopen condition)

`RS-259` provider source 3 loopback-only (itso; reopen when a vendor documents a loopback endpoint) · `RS-260` a scripted `POST` can carry `confirm:true` (itso; reopen when a gesture-bound credential exists) · `RS-261` `.gitignore` key-pattern limb unsatisfiable, `RS-149` second limb (itso) · `RS-262` POSIX mode limbs `BLK-POSIX-MODE` (itso) · `RS-263` cross-OS liveness proven in process only, `BLK-CROSS-OS` (tester) · `RS-264` rendered pixels, focus visibility and the window limb, `BLK-WEB-RENDER` (product_designer) · `RS-265` live provider CLIs and their versions unverified, `BLK-PROVIDER-CLI` (itso) · `RS-266` Ollama download progress, `BLK-OLLAMA-PULL` (developer) · `RS-267` peer-uid skipped on `socketpair` and on `nt` (itso) · `RS-268` typed request disabled if unproven (analyst) · `RS-269` vulnerability consultation owed for 3.14.10, the committed record binds 3.14.7 (itso) · `RS-270` stale-endpoint unlink race (developer) · `RS-271` 3.11.16 gate is a census, never a verdict (tester).

---

## 9. Verification, delivery, and what this step does not authorise

1. Every increment: green 3.14.10 full discover (`Ran N`, `OK`, exit 0 — N ≥ 1723 and rising with new tests), the re-derived floor, `git status --porcelain` empty, then one commit on `task/orchestrator-gui-v2.5.0`, pushed.
2. Tester and ITSO review the same synchronized SHA; any commit change revalidates the affected controls. A defect the implement step can fix still fails review (L16).
3. The console owns approval, merging with `--no-ff`, the push and the release branch; this plan authorises no push to the default branch and no tag.
4. Phase `dev`: findings above are reservations, not blockers. Nothing here permits committing a secret.

**Open items for the next run's OD report** (decided, to be folded by the spec_specialist): the `nt` endpoint location, the typed-request argv, AAA vs AA for the two high-contrast themes, per-CLI model-selection verification, and source 3's reopen.
