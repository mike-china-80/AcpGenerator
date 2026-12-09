# Plan of run 054582fed0fe

Written by the orchestration console from the `plan` step (passed), phase dev.

## Request

release v2.6.0
Implement spec/orchestrator_gui.md: R-OG-20.5 to R-OG-20.7 and R-OG-21 are new.
Build on the code delivered in v2.5.0: fix and extend it, do not rewrite it.
agents/product_designer.md and agents/tester.md are already rewritten on this branch: do not touch them.
Priority: R-OG-22.1 (the Providers buttons do nothing) and R-OG-22.3, then R-OG-17.1
(automatic reading), then R-OG-20.5 (measure each agent catalogue), R-OG-20.6 and R-OG-20.7,
then R-OG-21.
The operator's answers to the open questions of runs 4bd0ee82e6c9 and 30ab5bcbe71e are in
spec/orchestrator_gui.md (Decisions of the operator for this release) and in
docs/tasks/orchestrator-gui-decisions.md: apply them, including the UTF-8 questions block.
Where a clause of old_spec/acpgen_and_monitor.spec forbids what these ask,
amend it with an S1 item and re-pin.
Split into increments if useful; this run delivers every one of them.
Work on branch task/orchestrator-gui-v2.6.0 and leave the worktree committed.

## Plan

I'll start by reading the worktree's AGENTS.md and the task materials before planning.

Baseline measured: `Ran 1959 tests, OK (skipped=6)` — matches the pinned gate figure. Now opening the Project Lead's wave.

The Project Lead returned a full framing: six `S1` items, one authority write, and a corrected increment order. Dispatching wave 1 — analyst, architect, ITSO, and the spec specialist it flagged as missing.

Wave 1 is in: one authority write with seven `S1` items, a POST-based automatic read, conveyance-only per-role models, and a checkout-scoped lock. Dispatching wave 2 (developer, tester, DBA) focused by those rulings.



Wave 2 complete: DBA found four blocking data rules and the tester gave measured per-module counts. Dispatching wave 3 — product designer (design impact is real here) and documentalist.

# Run `054582fed0fe` — plan, release `v2.6.0`, phase `dev`

**Request:** `release v2.6.0`, implementing `spec/orchestrator_gui.md` (new: R-OG-20.5–20.7, R-OG-21, R-OG-22.1–22.4, R-OG-17.1, R-OG-16.5, R-OG-12.8), extending v2.5.0's code, applying the operator's answers of 2026-12-09, amending the authority with `S1` items where a clause forbids what is asked, and re-pinning. This run delivers every increment.

**Worktree:** `/mnt/c/DEV/AcpGenerator`, branch `task/orchestrator-gui-v2.6.0`, HEAD `25039f1`, clean. The plan step wrote no file: the console saves this message as `docs/plans/run-054582fed0fe-plan.md`.

## 1. Scope

**In.** The provider cards' controls acting (R-OG-22.1, 22.2) and the pages fitting (R-OG-22.3); the control census as a suite test (R-OG-22.4); the automatic usage read on each Providers load (R-OG-17.1); a measured model catalogue and combo box (R-OG-20.5); an agent and model per role in the form, on the command line and on the run page (R-OG-20.6, 20.7); a task branch created before step one (R-OG-21.1–21.3); stop that never stays pending (R-OG-16.5); seven provider cards always, Claude included (R-OG-12.8); the operator's five applicable answers, including the UTF-8 questions block; the authority amendment set and its re-pin; the carriers.

**Out.** No new module under `orchestration/web/` (the authority's 24/7/17 figure is compared to disk; a new module costs a second write and a second re-pin). No write to `agents/product_designer.md` or `agents/tester.md` (operator instruction; asserted by a check). No container limb (R-OG-14.5, RS-01). No live Oracle, no credential, no network egress beyond the bounded `git fetch origin` and the provider-side probes the clauses already name. No merge, push, tag or version branch — the console owns those.

## 2. Increments, order and ownership

One commit each, suite green at each, demonstrable from a terminal. W1 is two commits by construction.

| # | Increment | User outcome | Owner | Review gate |
|---|---|---|---|---|
| `W0` | Control census + run register | the suite refuses a control that does nothing; `docs/tasks/run-054582fed0fe-decisions.md` exists | developer | tester |
| `W1a` | Authority write `S1-50`…`S1-56` + `R-A-61`, working text, mirror, registry literals | the amended rules exist in the authority (commit red by construction) | spec_specialist | ITSO (re-verdict at the new blob), architect |
| `W1b` | Re-pin | the pin holds again at the new blob | spec_specialist | tester, ITSO |
| `W2` | One dialog factory; Providers and Ollama controls act (R-OG-22.1, 22.2) | "Use this provider", the mode choice, "Test", "Refresh" and the model actions do what they say, or say why not | developer | product_designer, tester, ITSO |
| `W3` | Wrapping and reflow (R-OG-22.3) | no horizontal scrollbar from 320 px, profiles included | developer | product_designer, tester |
| `W4` | Automatic usage read (R-OG-17.1) | gauges fill on each Providers load with no click; the credentialed probe still needs one | developer | ITSO, tester |
| `W5` | Measured catalogue + combo box (R-OG-20.5) | the model field offers the agent's own models, filters as you type, refuses a value outside the list, shows the reading time | developer | developer-measured host record, tester, product_designer |
| `W6` | Per-role state, CLI, run page (R-OG-20.7) | a role's pair is recorded, conveyed and shown; a client that cannot is disabled with the reason | developer | architect, dba_dwh_specialist, tester |
| `W7` | The closed "Models per role" section (R-OG-20.6) | the section is closed on load, keyboard reachable, and an untouched launch records nothing | developer | product_designer, tester |
| `W8` | Task branch per request (R-OG-21) | every launch begins with its own `task/<id>`; the three refusals leave no run and no branch | developer | architect, dba_dwh_specialist, ITSO, tester |
| `W9` | Stop never pending; Claude always listed (R-OG-16.5, 12.8) | a stop closes a workerless run at once; seven cards always, "Not installed" where it looked | developer | ITSO, tester |
| `W10` | Carriers and gate | task note, run register, `docs/releases/v2.6.0.md`, `CHANGELOG`, figure rows, spec gate, ITSO verdict at the blob | documentalist | tester, ITSO, product_designer |

**Cross-cutting rule, every increment:** a change that moves any figure moves its regenerating row in the **same** commit — `contracts.SUITE_FLOOR`, `tests/test_v250_floor.py`, `contracts.LAST_S1_ITEM`, `contracts.LAST_REQUIREMENT`, the guard/manifest registries, `tests/test_carrier_figures.py`. A figure stated in a document without a row is not stated.

## 3. Measured baseline and the specification gate

| Fact | Value (measured here) |
| --- | --- |
| Suite at `25039f1` | `Ran 1959 tests`, `OK (skipped=6)`, 213.7 s, `/home/mike/.venvs/acpgen/bin/python` CPython 3.14.10 |
| Authority | `old_spec/acpgen_and_monitor.spec`, 4709 lines, sha256 `6bb59f0a…a60bf4`, `Version v2.6.0`, `S1` to `S1-49`, `R-A` to `R-A-60` |
| Working spec / mirror | `spec/orchestrator_gui.md` 849 lines, 97 `R-OG-n.m` ids; `spec/orchestrator_gui.fr.md` **761** lines, identical id set, 29 request clauses each |
| Registry constants | `contracts.SUITE_FLOOR = 1959`, `LAST_S1_ITEM = 49`, `LAST_REQUIREMENT = "R-A-60"`; `pins.AUTHORITY_SHA256`/`LINE_COUNT` = the blob above |
| Register numbering | `RD` max 460, `RS` max 381 → this run starts `RD-461`, `RS-382`; review ids continue `RV-18`, `RF-22` |
| Landed defect chain | `/providers` emits **14** `class="action"` controls and no `<dialog id="confirm">`; `app.js:141-143` returns silently, so every one is dead. `pre` wraps nowhere (`app.css:357-372`); profiles render one `<pre>` (`server.py:850`). `available_models` returns `None` (`backends.py:58-69`). |

Gate verdict: the working spec is **not approvable unamended** — the authority carries no `R-OG-15…22` while `D.0` claims to be the single live text; `R-OG-8.1` contradicts `R-OG-17.1`; `R-OG-16.5` contradicts `R-OG-5.10` and `R-OG-14.4`; `R-A-24` forbids the UTF-8 block the operator ordered; `R-OG-20.7` promises an enforcement no installed client offers. The seven `S1` items below are the remedy, in one write.

## 4. The authority write: `S1-50`…`S1-56` + `R-A-61`

One blob move, one ITSO re-verdict at the new blob, two commits in this order (a commit cannot carry its own digest; the red of `W1a` is the mechanism, not a regression):

- **`W1a`** — the authority text, `spec/orchestrator_gui.md`, its mirror, `contracts.LAST_S1_ITEM` 49 → **56**, `LAST_REQUIREMENT` → **`R-A-61`**, and the `test_spec_truthup` ranges. Red: `test_spec_blob_pin`, the authority figures. Named "red by construction" beside both revisions in the note.
- **`W1b`** — `orchestration/pins.py`'s three constants, measured with `git show <rev>:<path> | sha256sum` and `wc -l`. Green. The note quotes the committed text, never the disk.

| Item | Content | Amends |
| --- | --- | --- |
| `S1-50` | the load-time read: sources 1–2 only, once per provider per load, parallel, bounded, writing only its own sidecar; source 3 stays confirmed; the read is a same-origin `POST`, refused on `GET` | `R-A-59`'s "never on a page load or a timer", `R-A-58`'s confirm-only mutating route, the authority's own `R-OG-12.4` check sentence |
| `S1-51` | the run begins by creating `task/<id>` from the latest `origin/<default>`; refusal set and order; `--branch`; the branch recorded with the run | §11.1 "commits the plan file and nothing else", the §11 CLI block; **new `R-A-61`** in a new §11.10 |
| `S1-52` | agent and model per role: recordable, conveyable, shown; where a client cannot run a role on another model the controls are disabled with the reason and the command line refuses | `R-A-60` (step grain → step and role grain), `R-OG-20.7`'s "run each delegated role with its own pair" → conveyance, `R-OG-13.5`'s "clause" → "clause or host condition" |
| `S1-53` | admission of one short-lived, non-ACP, non-registry listing child per agent and load: no stdin, the minimal launch environment, the stated limit, its exit status recorded with the reading time | §10 prose (no uppercase keyword), Part D `R-OG-20.5`; `RS-265`'s withdrawal is recorded in the run register, not in the authority |
| `S1-54` | the questions block prints UTF-8 whatever the locale; 80 **display** columns (one per code point, a combining mark zero); the ASCII fold withdrawn | §5.2 item 5 ("no non-ASCII", one exception), item 8 (columns), `R-A-24` ("plain ASCII", the `LC_ALL=C grep -c '[^ -~]'` check) |
| `S1-55` | a read never writes: a run whose worker is gone renders `stopped`, and the row is closed by the next mutation; Stop closes in the same request as one transaction with one `audit` row | `R-OG-16.5` (landed by `S1-56`), §10 item 1's `worker_lock` as the enforcement point |
| `S1-56` | Part D lands §D.17–D.22 at the working text's wording (`R-OG-15`…`R-OG-22`, including 22.4, 16.5, 12.8); `D.16`'s inverted mirror corrected; Part D's revision bumped | `D.0`'s "single live text" claim, `D.16`, the Part D revision row |

Drafting constraints the spec specialist measured: the uppercase-keyword count before Part D must stay equal to the `R-A` item count (an `S1` item or Part B/§10/§11 prose carries no uppercase keyword; every amended `R-A` item keeps exactly one); every new `- R-OG-` item carries a `*Check:*`; the mirror lands in `W1a` with the same identifier set and the amended clauses translated.

## 5. Per-increment scope and acceptance checks

Seed with `tests/support/seed_orchestration.py`; serve with `python -m orchestration web --root <fixture> --port 8099`. Checks below are the ones the tester will re-run independently; each has a paired control that reddens when the behaviour is absent.

**`W0`** — `tests/test_web_controls.py` (new test module; test modules are free, only `orchestration/**` is figure-locked) enumerates the controls of every served page from the **served body**, page list from `ROUTE_TABLE`; bound = `data-action` ∈ the mutating set, a resolving POST `data-route`, **and** the page carries `<dialog id="confirm">`; or `disabled` plus a non-empty reason in the enclosing block. Benign marker: page-count equality plus a control floor, so an empty fetch reddens. A bounded, length-asserted inert allowlist keeps HEAD green and must be empty from `W2` (`CONTROL_ALLOWLIST_OPEN = False`). Plants are render strings, never file edits. *Check:* a planted `<button>` reddens naming it; reinstating one allowlist entry reddens without touching the census.

**`W2`** — `dialog_block(main)` in the assembler, `{{DIALOG}}` in `index.html`, the two hand-written dialog literals deleted, one `action_control(…, route, …)` emitter, `data-route` from an `ACTION_ROUTES` map; "Use this provider" and the mode choice act through the service on console-owned sidecars under `.acp-orchestrator/` (never a provider CLI config file, never a tracked file, one confirmation, one `audit` row); `#live` on `/providers` and `/launch`, empty in served markup; `app.js` reports a missing dialog instead of returning silently. *Check:* `curl -s :8099/providers | grep -c 'dialog id="confirm"'` → 1 (1 on `/ollama` too); each provider verb sends its expected request against a stub service and the card changes; with the service stopped every click shows one sanitised sentence and `audit` is unchanged; `grep -c 'type="password"'` → 0 and the key area holds no control.

**`W3`** — `p, li, td, th { overflow-wrap: anywhere }`, `.profile-text, pre, .rt-raw { white-space: pre-wrap; overflow-wrap: anywhere }`, the profile block named at `server.py:850`, no `min-width`/fixed width above 320 px, no `white-space: nowrap`, no `text-overflow: ellipsis`; the retained scroll container must never fire for text. *Check:* the declaration scan finds zero `nowrap` and the wrap rules present; a planted `white-space: nowrap` on profile text reddens; `tests/test_web_hygiene.py:244` flips in the same commit; the 320/768/1280 px rendering is **Not Tested** with a dated operator-preview row.

**`W4`** — the read is a same-origin `POST` on its own route, admitted without `confirm` and without a token, refused on `GET`, sources 1–2 only, source 3 `declined` there; the probe resolves its executable to an absolute path in the service `PATH` and the `~/.local/bin` set, requires a regular file with no group/other write bit, one constant argv, no shell, `stdin` `DEVNULL`, the closed environment, a bounded stdout read, the stated timeout; one spawn per provider per `USAGE_INTERVAL_SECONDS` (including failures), at most two concurrent, background so the serving thread is never held; the sidecar write uses `O_NOFOLLOW|O_EXCL`. *Check:* two loads inside the interval spawn once per provider and render the stored reading with its time; two loads apart spawn twice (injected clock); store, transcript and `.lock` digests identical across the crawl while the sidecar's own digest changes; the sidecar root is asserted **outside** the store root (and a planted constant inside reddens); seven 9-second stub CLIs leave `GET /providers` under a second; the credentialed probe makes zero calls across ten loads and one call after one confirmed click.

**`W5`** — the service, never a render, measures: config files on load (no egress), the listing command only on an explicit Refresh; per-client parsers, with `PROVIDER_MODEL_COMMANDS` carrying **only** `("opencode","models")` — `claude|vibe|codex|qwen|kimi models` are not subcommands on this host and must not be spawned (developer `DEV-1`); sidecar `<root>/catalogue/<kind>.json` `{version, kind, read_at, source, models[], reason}`; `available_models` is fed the sidecar by its caller at attempt start so a vanished model still fails by name. UI: `<input list>` + `<datalist>` (native type-ahead, no form, no inline script), the reading time, one Refresh per agent, an unreadable catalogue showing its reason and the default only. *Check:* a stub agent with three models yields three entries and typing filters them; a posted fourth value answers `400` naming the model with the `runs` count unchanged; a stub spawn records zero calls for the six clients without a listing command.

**`W6`** — `runs.role_choices TEXT NULL` with `CHECK (json_valid)`; the migration shaped on `_migrate_choices`, in its own commit; `resolve_choices` generalised with role names checked against `agents/*.md`; a role block appended to `step_prompt` (recorded in the transcript, so testable); the run page shows the pair each role used. *Check:* `start spec/orchestrator_gui.md --role product_designer:vibe:<model>` records it and the transcript carries the block; a blank role falls back to the step's pair; a client that cannot run a role on another model disables the control with one reason sentence, and the command line refuses it with one `Error: ` line — never ignored.

**`W7`** — `<details>` under the five steps, no `open`, `<summary>Models per role (optional, <n> set)</summary>` in the browser's own keyboard order; the count moves when a role is set and the line is always on screen. *Check:* `curl -s :8099/launch | grep -c '<details'` → 1 without `open`; a launch never opening it records `role_choices` NULL (not `{}`); two roles with different pairs are both recorded.

**`W8`** — `delivery.create_task_branch(workspace, request, run_id=None, name=None, git_fn=None)` reusing `resolve_integration_branch` and the coded `DeliveryError`; refusal order, each before any fetch: dirty tree → another `running` run on this checkout → `origin` unreachable; the name validated with `git check-ref-format --branch` plus the `R-A-60` character rule before any child; every refusal is the module's own literal sentence naming no path; the fetch bounded (`origin` only, `GIT_TERMINAL_PROMPT=0`, timeout) with a per-action client timeout above it; a checkout-scoped lock held for the run's life; `Store.create(run_id=…)` so no run row exists before its branch, with the id validated before it becomes a filename; `runs.branch`, `runs.branch_source`, `runs.checkout` (one nullable group, migrated in this commit), `runs_branch` unique index with `IntegrityError` caught into one sentence. *Check:* on a stub repo the branch tip equals `origin/<default>`'s tip before `plan` starts and the run count is 0 at branch creation; a taken name gains the run id and no existing branch moves; each refusal leaves `git branch --list` and the run count unchanged and prints one line matching no `/mnt/|/home/|[A-Za-z]:\\/`; `-x`, `a b`, `a..b`, `$(id)` are refused before any child; two concurrent creations yield one branch and one refusal; a resume from another branch is refused naming both.

**`W9`** — `views.run_state` derives `stopped` for a run whose recorded worker is not fresh, using `heartbeat_is_fresh` as the one predicate (the read tier widens `reader.steps()`'s SQL, not its ten names); Stop closes an orphan in the same request as one service transaction with exactly one `audit` row under a non-blocking `worker_lock`; R-OG-12.8 detects in the service's own `PATH` and the user's standard directories, renders "Not installed" with where it looked and how to install, and keeps all seven cards. *Check:* a seeded `running` run with no worker is `stopped` after one Stop with `audit` count +1; a "stop requested" run with a stale worker reads `stopped` with the store `sha256` unchanged and no new file; a live worker still reads "stop requested"; emptied `PATH` still yields seven cards and a `~/.local/bin` stub is detected.

**`W10`** — the note rewritten from "preparation only"; the register; `docs/releases/v2.6.0.md` with the upgrade note (four `runs` columns added on first open, additive and idempotent, no schema-version carrier moved, an existing run reads no branch); `CHANGELOG` under `[Unreleased]`; both spec version rows citing `S1-56`; the figure rows, including three the tree does not have today — the EN/FR line counts, the skip count and the increment tally; the re-pin record's four lines per write. *Check:* the full suite green at the measured count with the floor literal already moved; the carrier-figure, floor, blob-pin, truth-up, module-manifest and release-document modules green; the id sets of register, note and release equal in both directions.

## 6. Material decisions (`RD-461` onward)

1. **One authority write, seven items, two commits** (`RD-461`). Reason: splitting costs one ITSO re-verdict per landing for no benefit; `S1-49` itself says the markers run to 49 "until it does". Rule: architect ruling 1, spec precedence 4.
2. **The load-time read is a `POST`, sources 1–2, no token, refused on `GET`** (`RD-462`). Reason: a `GET` is reachable cross-origin through an `<img src>` under R-OG-4.10's `Origin` rule, and the credentialed probe must stay a click. Rule: ITSO 2.
3. **A read never closes a run; it renders `stopped` and the next mutation closes it** (`RD-463`). Reason: the read tier may not take `worker_lock`, may not import `Store`, and has no `write`. Rule: architect 1 + spec precedence 4.
4. **Per-role pairs are conveyed, not enforced** (`RD-464`). Reason: the console spawns one agent per attempt and no installed client runs a subagent on another model; the alternative is a failing check or a false claim. Consequence: the role model controls are disabled with that reason; the pair is still recorded, conveyed in the step prompt and shown on the run page. Rule: architect 1.
5. **"Use this provider" and the mode choice act through the service on console-owned sidecars** (`RD-465`); `R-OG-8.1`'s mutating list is extended in the working text and lands in Part D through `S1-56`. The analyst's read-only-navigation alternative is recorded and not taken (it leaves "the mode choice" doing nothing, which R-OG-22.1 names as the defect to fix). Rule: architect 1 + ITSO 2.
6. **No new module under `orchestration/web/`** (`RD-466`); all new symbols land in the seven existing modules, and a new *test* module is free. Reason: the authority's module figures are compared to disk.
7. **Three figure rows are added, not assumed** (`RD-467`): the EN/FR line counts, the suite's skip count and the increment tally have no regenerating row today; the note may state them only with the row in the same commit.
8. **The 320/768/1280 px rendering stays Not Tested** (`RD-468`), with a dated operator-preview row carrying the three widths and the page list; no test asserts a rendering verdict.
9. **Wrapping adjudication** (`RD-469`): `pre`/profile text reflow with `white-space: pre-wrap`, text and cells get `overflow-wrap: anywhere`; a scroll container may remain but must never fire for content or text. Product designer's rule 3 governs; the tester's predicate is adapted to it.
10. **`test_orchestration_delivery` fails standalone** (`RD-470`, non-blocking): it imports `orchestration` without inserting `REPO_ROOT`; the regression set is run as discovery, and the defect is a reservation, not a fix in this run.

## 7. Reservations opened (`RS-382` onward)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-382` | Per-role model selection is conveyed, not enforced (`RD-464`) | developer | a client exposes per-subagent model selection |
| `RS-383` | A page load writes a sidecar (a read with one declared cache) | ITSO | the read moves into the write service, or `R-OG-5.10` is re-read |
| `RS-384` | The Anthropic probe's argv (`claude -p /usage`) is a billable agent turn, i.e. egress with the operator's subscription | developer | the client ships a limits-only command |
| `RS-385` | The CISA KEV consultation was answered in the spec instead of consulted (operator decision 1) | ITSO | next release, or an identifier in scope is listed |
| `RS-386` | `sqlite3` is 3.50.4; 3.54.0+ is a host action (operator decision 4) | operator | `python -c "import sqlite3; print(sqlite3.sqlite_version)"` ≥ 3.54.0 |
| `RS-387` | The mutating route set grows by the provider actions | architect | a reading of `R-OG-10.6`'s closed list is found to forbid it |
| `RS-388` | `git fetch` runs inside a request on a serial accept loop | developer | a fetch exceeds the client timeout in practice |
| `RS-389` | The per-interval throttle makes "a second load repeats it once" literally unsatisfiable | spec_specialist | the next spec write |
| `RS-390` | The rendering at 320/768/1280 px is unmeasured (`BLK-WEB-RENDER`) | operator | the hands-on preview row |
| `RS-391` | Six of seven agents have no listing command; `antigravity` is not installed, so the catalogue is a config file or a stub | developer | a client ships a listing command |
| `RS-392` | The mirror's content parity beyond the identifier set is asserted by no row | documentalist | the next carrier pass |
| `RS-393` | Stale figures in a docstring (`test_orchestration_module_manifest.py`: "fifteen … plus eight") and in `agents/documentalist.md` ("ten profiles") | documentalist | next documentation pass (not this run: `agents/` is out of scope) |
| `RS-394` | `R-OG-12.8` falls outside `CLAUSE_RE`, so no row counts it | tester | the next clause-count row |
| `RS-395` | `test_orchestration_delivery` fails standalone (`RD-470`) | tester | the next test-module refactor |
| `RS-396` | Run completion from absent rows stays as is (operator decision 3) | developer | a wrong `stopped` is observed |

## 8. Consultations: what each role contributed

Nested delegation was unavailable to the Project Lead, so per `AGENTS.md` the primary thread dispatched its assignments to generic subagents, each given its role id, the worktree and the exact `agents/<id>.md` path, instructed to read `AGENTS.md` and that profile first. All ten were read-only; no child wrote a file.

| Wave | Role | Contribution |
| --- | --- | --- |
| 0 | `team_lead` | Framing, the seven-item amendment set and the one-write ruling, the corrected increment order, the rule-6 pre-check (nothing reaches the operator), the role gap (`spec_specialist` missing), six pinned findings, and the measured correction that the mirror is 761 lines — the plan's 849 was a carrier error |
| 1 | `analyst` | Clause-by-clause status against v2.5.0, the eight operator answers classified (five applied, three recorded), four contradictions verified and three added, terminal acceptance per increment, and the list of ways this could be narrowed |
| 1 | `architect` | Rulings on the items' class, the seventh item, the dialog factory in the assembler, catalogue placement and per-client parsing, the per-role storage shape and the conveyance ruling, `create_task_branch` placement, the checkout-scoped lock, and the interface table |
| 1 | `itso` | The load-time read as a trust-boundary change with four pinned rules (POST-only, probe bounds, sidecar `O_NOFOLLOW`, a read never closing a run), the branch-creation sanitisations, the mode-control custody rule, and the vulnerability posture: no direct KEV/OSV access (dev reservations), three component reservations |
| 1 | `spec_specialist` | The gate verdict, the five working-text defects, the exact pre-amendment text each item replaces, `R-A-61`, the `S1`-to-56 and `R-A-61` registry moves, the two-commit re-pin order, the drafting constraints (keyword count, module figures, `Check:` limbs), and the mirror's obligations |
| 2 | `developer` | Files, functions and order per increment; the dialog and `action_control` refactor with its broken tests; the combo box inside the CSP; the **measured** per-client catalogue table (only `opencode models` is real; `claude|vibe|codex|qwen|kimi models` do not exist — a blocking "must not spawn"); the CSS pass; seven risks; the per-commit table |
| 2 | `tester` | The census design (served-body controls, three-part predicate, benign marker, string plants, bounded allowlist that must close), per-requirement checks with fixtures and paired controls, the honest sidecar exclusion, the wrapping predicate, the error-class-to-check map, the measured regression set (`test_web_*` 584, skipped 6), and the seven grounds on which it refuses the landing in dev |
| 2 | `dba_dwh_specialist` | The schema delta as four nullable `runs` columns in two groups with a JSON check and a unique branch index, migrations shaped on `_migrate_choices` and refused on partial groups, the sidecar table with modes and corruption behaviour, four blocking data rules including the request-timeout and throttle findings, the volume budget, and the upgrade note |
| 3 | `product_designer` | **Design impact: yes, and this role is required for this request.** The card's six zones and order, the dialog copy and default focus, the launch form's combo box and Refresh grammar, the closed section's discoverability (the count in the summary), the disabled-wording rule with three examples, the wrapping delta, a five-minute preview script at three widths, the accessibility pass with two fixes (`summary:focus-visible`, borders never in enabled text), and the three design decisions a reviewer would call unproven |
| 3 | `documentalist` | The carrier set with section lists and what each must not claim, the figure-to-row table (three gaps: skip count, EN/FR lines, increment tally), the four-line re-pin record and how to document the red-by-construction pair, the release document's upgrade note and the 5/3 operator-decision tally rule, the register numbering (`RD-461`, `RS-382`), and the seven-item pre-submission checklist |

**Availability.** Every role named by the operator was consulted: analyst, architect, dba_dwh_specialist, itso, developer, tester, documentalist, and the product designer, whose design impact is real and recorded above rather than waived. `spec_specialist` was added because `AGENTS.md` and rule 11 require it at a phase boundary on changed specs, and it authors the amendment set. `operator_delegate` was not needed: no OD is open, and rule 10 forbids returning a question in `dev`. **Required-role gaps: none.** The one capability gap is external — the ITSO cannot reach NVD, OSV, GitHub advisories or the CISA KEV catalogue from this sandbox, recorded as `RS-385`.

**Conflicts reconciled.** (a) `team_lead` said six items, `architect` and `spec_specialist` seven — seven, because the authority does not carry `R-OG-15…22` at all. (b) The lead's `LAST_S1_ITEM` landing at 55 is corrected to **56**, the last marker. (c) `S1-50`'s target list loses `R-OG-8.1`/§10.2 (the authority's copies govern mutating actions only) and gains `R-A-58` and `R-A-59`'s two carriers. (d) The developer would remove `main{overflow-x:auto}`; the product designer keeps it as a last resort — the designer's rule stands, with the predicate asserting no content is wider than the viewport. (e) The analyst's navigation-based mode control is overruled by the architect and the ITSO (`RD-465`), recorded as a dissent.

## 9. Lessons from earlier reviews

Ten classes recur across runs `0f551bf6afd1`, `b4123a8825d5`, `174c396c2829` and `4bd0ee82e6c9`, and every one of them applies to this request. Each row is a rule plus the acceptance check that prevents it **from the first increment**.

| Class | Rule | Acceptance check |
| --- | --- | --- |
| A figure no row regenerates (RV-5, RV-6, RV-7, RV-10, RV-16, RG-61, RG-62, RV-13's note count, "Ran 55" for a command running 69) | A number is stated only where a row in the same commit reproduces it; otherwise it is not stated | `test_carrier_figures`, `test_v250_floor` and the release-document row move with the change; the three gap rows of `RD-467` are added at `W10`; a planted count reddens |
| A citation whose anchor does not resolve (RV-15's `:417`/`:418` in three documents, RV-8's nine sites, RF-20 naming a carrier row that does not exist) | Cite by id or by heading; a line citation is allowed only where the same commit's sweep resolves it | the note's citation sweep resolves every `path:line` against the tree at the commit; a planted stale line reddens |
| A check that cannot redden (RV-1's size row compared a page with its own view, RV-2's unguarded `/launch` wireframe, RV-4, RG-03's vacuous control, RG-20) | Every assertion naming behaviour carries a paired control that reddens it, built from a string or a fixture — never a file edit | the census, the wrapping scan, the launch argv, the census of R-OG-22.1 and the refusal legs each redden under their plant |
| A vacuous pass on an empty response | Every scan over a collection also asserts the collection's size against a declared figure | page-count equality and the control floor in `tests/test_web_controls.py`; a benign marker in every served-body assertion |
| A subset assertion where a closed set is claimed (RF-21's `test_web_service.py:1103`, RV-03's "closed set" measuring `>=14` over 23 rows) | Membership is an equality over the declared set, both directions | the route table's mutating entries equal `R-OG-8.1`'s list exactly; a planted extra or missing route reddens |
| A partial effect stated as a status (RG-58's silent tree, RG-24's lost answer, F6, `DBA-OG-11`'s `503` after the branch and run exist) | A refusal leaves no partial effect, and no status word stands in for an effect that may not have happened | each `R-OG-21.2` refusal asserts the branch list, the run count and the store digest unchanged; the launch timeout is above the git budget |
| A spec written without a re-pin, or a stale pin pair (RV-14, RV-16, RF-20, RS-14's withheld verdict at an unchanged blob) | One write, four recorded lines, the red-by-construction pair named with both revisions | `test_spec_blob_pin` is green only at `W1b`; the note quotes the committed text and names both commits |
| A mirror out of step (a new clause in one language only; the measured 849 vs 761) | The mirror lands in the same commit as the English text, with the same identifier set and the amended clauses translated | the identifier-set equality row plus the newly added line-count row; a clause present in one file only reddens |
| A dead control or an inert surface — this release's own defect | A page that emits a control emits its handler, its POST route and the dialog it binds to, or the control is disabled with a reason | the served-body census with a planted inert control; the allowlist must be empty from `W2` |
| A silent failure path (`app.js:117-121` and `141-143`, RG-20's misreported verdict) | Every failure a person caused shows one sanitised sentence on the page | with the service stopped every click shows a message and none is silent |
| A claim about what a landing did (RV-14's "this landing opens RS-364/RS-366" contradicted by its own table, RG-66's twelve against fourteen) | A landing claims only what its own table records, and the id sets agree in both directions | register, note and release id-set equality in `W10`; the increment tally row of `RD-467` |

## 10. Verification discipline and what this plan does not claim

- The tester and the ITSO verify the same synchronized commit independently; their evidence goes into the note before the console is asked to integrate.
- The suite is run as discovery (`cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'`); the count after each increment is **measured**, never predicted here. No total is promised in this plan.
- Database work is fixtures and the console's own store only: no Oracle connection, no credential, no live `.acp-orchestrator/` opened read-write by a test.
- Not claimed: the 320/768/1280 px rendering (`BLK-WEB-RENDER`, operator preview), "one browser window" for R-OG-20.1 (a browsing context the browser chooses, `RD-282`), the container limb, a vendor-measured catalogue for six of seven agents (`RS-391`), and any KEV clearance (`RS-385`).
- Open questions for the operator: **none**. Phase `dev` under rule 10; every residue above is a reservation with an owner and a reopen condition, and rule 6's pre-check found no decision without a governing rule or an endorsed recommendation.
- The worktree at the end of the plan step is clean: this step wrote no file, so there is nothing to commit; implementation commits begin with `W0` on `task/orchestrator-gui-v2.6.0` with the Mistral Vibe trailer.
