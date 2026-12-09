# Plan of run abb0ee9c5080

Written by the orchestration console from the `plan` step (passed), phase dev.

## Request

release v2.6.1
Implement spec/orchestrator_gui.md section 32 only (R-OG-32.1 to R-OG-32.5): a `claude` agent kind beside `vibe` and `codex`.
R-OG-23 to R-OG-31 are reserved for the next release: do not implement them.
Build on the delivered v2.6.0 code: fix and extend it, do not rewrite it.
The Claude Code CLI is installed in WSL at ~/.local/bin/claude (it is not on the service PATH: R-OG-12.8 already looks there).
Verify against the installed CLI, not from memory, how it can be driven without its interactive terminal
(an ACP adapter if one is installed, otherwise its headless streaming mode) and how it lists and selects a model;
record the interface used per attempt and show it on the run page.
Models come from the agent own catalogue (R-OG-20.5), for example claude-haiku-5-5; a vanished model fails the step naming it.
Same guardrails as the other agents: stdin closed, writes confined to the workspace, masked transcript, heartbeat,
an interrupt that stops the turn, and no credential read, stored or forwarded by the console.
Cover it offline with stub executables and no network or account.
Raise the version to v2.6.1 (authority Version row, the spec version table, an S1 item), re-pin, re-run the spec gate,
and write docs/tasks and docs/releases for v2.6.1.
Do not touch old_spec beyond what the version bump requires, and do not reintroduce any Oracle wording.
Work on the task branch the console creates and leave the worktree committed.

## Plan

I'll start by reading the repository's operating instructions and the task context, then dispatch the Project Lead for specialist consultations.

Verified the installed CLI hands-on: `claude` 2.1.341, headless `-p --output-format stream-json`, model catalogue obtainable through its `initialize` control reply. Starting a baseline suite run and dispatching the consultations.

All ten consultations are in. Writing the run's decision register, then the plan.

Committed the register at `097b579`. Here is the plan.

---

# Plan — run `abb0ee9c5080`, release v2.6.1

**Step** `plan`, phase `dev`, branch `task/v2.6.1`, base `8a86706`.
**Request:** release v2.6.1; implement `spec/orchestrator_gui.md` **section 32 only** (`R-OG-32.1`…`R-OG-32.5`), a `claude` agent kind beside `vibe` and `codex`; build on the delivered v2.6.0 code, fix and extend it, never rewrite it.
**Register of record:** [`docs/tasks/run-abb0ee9c5080-decisions.md`](docs/tasks/run-abb0ee9c5080-decisions.md) (`RD-602`…`RD-619`, `RS-548`…`RS-556`), committed at `097b579`.

## 1. Scope and its boundary

| In scope | Out of scope (recorded, not implemented) |
| --- | --- |
| `R-OG-32.1`…`32.5`: the kind, its headless interface, its own catalogue and models, the unchanged guardrails, offline coverage | `R-OG-23`…`R-OG-31` — reserved for the next release; not one line of them lands here |
| The v2.6.0 seams the kind must enter: kind tables, dispatch, catalogue sidecar, role pairs, attempt record, served launch and run pages | Any rewrite of v2.6.0 code, any new page, any new component, any new module under `orchestration/` |
| The version bump: authority `Version` row, Part B derived row, one `S1` item, re-pin, spec gate, `docs/tasks` + `docs/releases` + `CHANGELOG` | `old_spec` beyond those rows, Oracle wording, the Part A component version, other releases' records |

## 2. Measured baseline (this host, `8a86706`)

| Fact | Value |
| --- | --- |
| HEAD / authority blob | `8a86706`; `old_spec/acpgen_and_monitor.spec` sha256 `9e9abeb0…190116`, 4993 lines, equal to `pins.AUTHORITY_SHA256` → verdict `pinned`; its `Version` row reads `v2.6.0`, its Part B row `2.6.0`, its Part A component `1.17.0` |
| Working spec | `spec/orchestrator_gui.md` section 32 at `:854-887`; version table at `:121-124` (header reads `Version`); French mirror at `:133-136`; the authority carries no `R-OG-32` id yet |
| Windows driver, single process | `Ran 2146 tests`, `FAILED (failures=3, errors=3, skipped=8)` |
| Those six, named | errors `test_orchestration_choices.RoleChoiceTests.test_the_command_line_refuses_that_pair_in_one_error_line` and two `test_orchestration_task_branch.ConsoleWiringTests` rows — all `WinError 32` temp cleanup; failures `test_web_launch.CatalogueTests`, `test_web_launch.RoleSectionTests`, `test_web_providers.ProviderCardTests` — host probes that need an agent CLI. **Inherited, not this release's** (`RS-550`) |
| Per-module readings | `test_orchestration_choices.RoleChoiceTests` 12 `OK`, `test_carrier_figures` 49 `OK`, `test_release_docs` 24 `OK` on `~/.venvs/acpgen/bin/python3 < /dev/null`; the full loop is owed (`RS-556`) |
| Installed CLI | WSL `~/.local/bin/claude` → **2.1.341**; the service host resolves `C:\Users\mike_\.local\bin\claude.exe` → **2.1.337** through `bridge.spawnable_executable` (verified); no ACP adapter anywhere on `PATH`, `~/.local/bin`, `~/.npm-global/bin` |

**The verified interfaces** (measured with the binaries, not from memory; they are the evidence base of `R-OG-32.2` and `32.3`):

1. **Headless turn** — `claude -p --output-format stream-json --verbose "<prompt>"` ran and streamed NDJSON (`system`/`init`, `assistant`, `rate_limit_event`, `result`), `apiKeySource: "none"` (the operator's own sign-in), `result` carrying `modelUsage`, `total_cost_usd`, `credential_expires_at`.
2. **Model selection** — `--model <alias|full name>`; `/model` in print mode answered "Available: sonnet, opus, haiku, fable, best, sonnet[1m], opus[1m], fable[1m], opusplan, default, or a full model ID."
3. **The catalogue** — `claude -p --input-format stream-json --output-format stream-json --verbose` fed exactly one line `{"type":"control_request","request_id":"r1","request":{"subtype":"initialize"}}` answers a `control_response` whose `response.models` carries **14** entries (`value`/`resolvedModel`/`displayName`): `default, opus, sonnet, fable, haiku, claude-fable-5-1, claude-haiku-4-5-20251001, claude-sonnet-5, claude-opus-5, claude-fable-5, claude-opus-4-8, claude-opus-4-7, claude-opus-4-6, claude-sonnet-4-6`. The same reply also carries `account` (email, organization), `stored_login_organization_uuid`, `commands`, `capabilities`. **No stdin-free listing exists**: `--help` has no listing flag, `models` is not a subcommand, the control subtype `supported_models` is answered "Unsupported control request subtype", `~/.claude/settings.json` holds only `theme`, and `--model <bogus>` lists nothing.

Consequence, decided as `RD-604`: the catalogue needs **one written line** where pinned `R-A-62` (`old_spec…:1462-1475`) says the child "receives no standard input". The operator authorised one `S1` item; that item writes the amended limb into `R-A-62` **and** records it, in the same write, and the task note carries the question.

## 3. Consultations — three waves, ten roles, all delivered

Nested delegation stayed with the primary thread, so per `AGENTS.md` the primary thread dispatched the Project Lead's assignments to generic subagents, each given its role id, the worktree, the exact `agents/<id>.md` path, the instruction to read `AGENTS.md` and that profile first, and read-only scope. No child wrote a byte.

| Wave | Role | Input |
| --- | --- | --- |
| 0 | `team_lead` | framing and gate sequence; twelve findings (`PL-01`…`PL-12`) led by `agent_server_command("claude")` returning the **codex** argv, four two-way kind comparisons, `control.py` re-spawning a recorded argv on interrupt, the stdin/`R-A-62` collision, the closed nine-name `SECRET_KEYS`, and the five declarations a bump moves |
| 1 | `analyst` | check-by-check mapping of `32.1`…`32.5` to increments; `FR-01`…`FR-11` (dispatch by table, availability resolver, `create claude`, no silent fallback, catalogue only from the measured set, credential-bearing keys never stored, one-line catalogue stdin, argv confinement, interrupt, `S1-57` contiguity); five ambiguities for the operator |
| 1 | `architect` | the table/seam design (`AR-01`…`AR-13`), the `Claude` contract against what the dispatch calls, the interface record's grain and migration, the seams to reuse unchanged, and the ruling that `R-A-62` does **not** admit the probe as written |
| 1 | `developer` | feasibility proved; file-by-file work order, ~14 commits; `FE-01`…`FE-15` including the no-new-module constraint, the env allowlist, `parse_outcome` on the `result` event, the `signal_child` seam, the stub shapes, and the host split 2.1.341 (WSL) / 2.1.337 (Windows) |
| 1 | `product_designer` | **design impact confirmed**: `PD-01`…`PD-11` — availability must not be read from `PATH`, the unmeasured field offers the agent default plus a reason, entries are the measured values with alias text, the interface line is a second line inside the existing cell (no new column, no scrollbar), the role field must become catalogue-fed, census counts unchanged with paired plants |
| 2 | `spec_specialist` | `SS-1`…`SS-9`: the five declarations, the ruling that Part A stays `1.17.0`, the **two-place** `S1-57` (clause + record, no RFC keyword in the record), the re-pin in its own commit, the mirror row, the citation repair, and an **admit-with-conditions** verdict |
| 2 | `itso` | verdict **pass with findings** in `dev`: `IT-01`…`IT-07` (minimal env even without a sandbox row, reply projection, prompt-in-argv exposure and the leading-dash refusal, the five stream fields the closed set cannot reach, interrupt through one seam, `--permission-prompts none`, escaped interface cell) plus four reservations |
| 2 | `dba_dwh_specialist` | `DB-1`…`DB-7`: the additive two-column migration with an inside-the-transaction re-read, no `CHECK`, no version pragma, one identity write; interface on `attempts` only; the read tier must not migrate and must be presence-tolerant; the sidecar through `write_json_owner_only`; explicit **no DWH impact** with what was checked |
| 2 | `tester` | twelve acceptance rows (`TK-1`…`TK-12`), each with module, class, expected result and the plant that reddens it; four rows that cannot redden as designed and their repairs; the stub matrix with the one POSIX-only skip; the guard rows this release moves; the baseline read honestly; the three carrier classes |
| 2 | `documentalist` | `DOC-1`…`DOC-11`: note and release structure, the limitations to state, `CHANGELOG` placement, the mirror rows, the figure discipline (`Ran 1959` as floor only, never `2146` as a `Ran`), the design corpus row, and the as-built gap |

**No-impact findings recorded:** no Oracle or Part B surface (`team_lead`, `analyst`, `architect`); no DWH/RDV pipeline artifact and no schema drift beyond `attempts` (`dba_dwh_specialist`); no new dependency, no new module, no `R-A-48` path (`itso`); no theme, type, motion or breakpoint change and no new control (`product_designer`); `spec/` declares `Component version`, never `Version` (`documentalist`).

**Required-role gaps:** none. The one evidence gap is stated rather than papered over: no role can run the installed CLI under an account, so `32.2`/`32.3`'s *account-side* evidence is the primary thread's measured transcript, committed as a redacted fixture, and the suite verifies stubs against it (`RS-548`, `RS-549`).

## 4. Increments — order, ownership, acceptance

Each increment is one commit or a small run of commits that leaves the measured gate at least as green as it found it, and each closes named clauses. Owner `developer` for `W1`…`W4` code; `documentalist` for `W5` carriers; `product_designer` reviews the served states of `W1`…`W3`; `itso` and `tester` verify independently at one SHA.

### `W1` — the kind and its runner (`R-OG-32.1`, `32.2` first limb, `32.4`)

- `backends.AGENT_KINDS` gains `claude`; one per-kind table carries the default command `[<absolute claude>, "-p", "--output-format", "stream-json", "--verbose"]`; `agent_server_command` answers `None` for a kind it does not carry (no codex fallback); dispatch becomes a mapping, no `kind ==` comparison; `create claude` exists; availability, card and launch picker all read `bridge.spawnable_executable`.
- `class Claude` in `backends.py` (no new module): prompt as one argv element after `-p`, `stdin=DEVNULL`, `cwd` = run workspace, no `--add-dir`, no `--fallback-model`, `--permission-mode acceptEdits` for `implement` and `plan` otherwise, always `--permission-prompts none`; environment from one allowlist (`HOME`, `USERPROFILE`, `APPDATA`, `PATH`, locale, temp; `ANTHROPIC_*`/`*KEY`/`*TOKEN`/`*SECRET` dropped) even without a sandbox row; heartbeat line at `HEARTBEAT_SECONDS`; OUTCOME through `parse_outcome` on the `result` event; `stopped` on an interrupted turn; prompt refused when its trimmed text begins with `-`, and never persisted in `agents.command`/`agents.endpoint`; interrupt via a `signal_child` seam in `control.py` that signals only the handle the attempt spawned.
- Checks: a stub step runs and passes; a kind outside the table renders "Not installed" with where it looked and refuses a run with one `Error: ` line and no run row; the ACP branch records `acp adapter` when a stub adapter resolves; a stub records stdin EOF, the allowlist and a single prompt element; a Stop ends a sleeping stub within the deadline; no `ANTHROPIC_API_KEY` sentinel reaches the child.

### `W2` — the agent's own catalogue and model selection (`R-OG-32.3`, `R-OG-20.5`)

- One narrow reader beside `listing_reading`: bounded child, absolute executable, no shell, timeout, exit status and reading time recorded, **one** control line then EOF, **per kind** (`opencode` keeps `DEVNULL`), reply projected by allowlist to `response.models[].value`. `AGENT_MODEL_COMMANDS` keeps no `claude` row. `claude` joins `MODEL_ARGUMENT`; the role-pair capability derives from it (the two shipped rows that use `claude` as the incapable client are re-anchored); `bridge.launch` forwards one `--role` per recorded pair; the per-role model field becomes a catalogue-fed list; the sidecar goes through `write_json_owner_only` and a failed read keeps the previous measurement.
- Checks: a three-model stub fills both the step field and the role field in reply order; a posted model outside the stored catalogue answers `400` naming it; a step whose model the catalogue no longer lists fails naming model and agent and spawns nothing; the sidecar contains no `@`, no `account`, no `organization`, no `credential`; `claude` absent from `AGENT_MODEL_COMMANDS` by assertion.

### `W3` — the interface record and its display (`R-OG-32.2` second limb)

- `attempts.interface` and `attempts.model_resolved`: nullable `TEXT`, added in one `BEGIN IMMEDIATE` transaction after re-reading `PRAGMA table_info(attempts)` inside it, no `CHECK`, no version pragma, one identity write; written by `record_context` and not by the attempt INSERT; the read tier never migrates and reads an absent column as `not recorded`.
- Served: `Interface used: headless stream-json · model served: claude-opus-5-5` as a second line inside the existing agent-and-model cell on the run page and the transcript page; no new column, no new page, no CSS rule, no census change.
- Checks: a v2.6.0 store migrates additively with an identical digest on second open; a bare half-present pair is refused with one sanitized sentence; a resumed step shows two attempts with two records; a legacy attempt renders `not recorded`; a planted email-shaped value is refused at write.

### `W4` — offline coverage and the guard sweep (`R-OG-32.5`)

- `tests/test_orchestration_claude.py`: the `TK-1`…`TK-11` rows, plants included, plus the one new invariant row (`MODEL_ARGUMENT` keys == `AGENT_KINDS`, `CATALOGUE_KINDS` derivation, `AGENT_MODEL_COMMANDS` keys ⊆ and `claude` ∉) and the contract literals (`AGENT_KINDS` 3, `LAST_S1_ITEM` 57, floor and history).
- The two host-dependent `test_web_launch` rows are made hermetic so no release measurement depends on an executable being installed; the three inherited `WinError 32` errors stay named and unclaimed.
- Checks: the new module is green on `nt` with no skip except the POSIX-only SIGINT stub; each plant reddens exactly one row when the fix is reverted in a copy; `test_web_controls` counts unchanged.

### `W5` — release v2.6.1

- Authority write in one commit: `Version` row → `v2.6.1`; Part B derived row → `2.6.1`; `R-A-62`'s amended limb and its `*Check:*` sentence; `S1-57` in prose with no RFC keyword, stating the one-line stdin exception, the projection, that the sign-in is read and never stored, and that the ITSO verdict is re-issued at the new blob. Part A component stays `1.17.0`.
- Mirrors: the `v2.6.1` row in `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md` with the same id set, the table header corrected to `Component version`, and §32's dangling `R-OG-23.3`/`R-OG-24.2` citations replaced by `R-OG-11.3`/`R-A-20`.
- Re-pin in its own commit (`PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`), spec gate re-run, `docs/tasks/orchestrator-gui-v2.6.1.md`, `docs/releases/v2.6.1.md`, `CHANGELOG` under `[Unreleased]` (`Added`, `Changed`), design-corpus token row.
- Checks: `spec_release() == "v2.6.1"`; one `Version` row and one `Component version` row; `pins.verdict() == "pinned"` at the new blob with pre/post sha256 and line count in the note; `test_spec_blob_pin`, `test_spec_truthup`, `test_spec_authority`, `test_spec_carrier_figures` green; the floor quoted as the floor and no `Ran` borrowed.

**Preview:** each increment is demonstrable from a terminal — `python -m orchestration create claude …`, a stub step pass, the catalogue Refresh on `/launch`, the interface line on `/runs/{id}`, and the runner's `stop` path — with commands and expected output in the task note.

## 5. Clause coverage

| Clause | Increment | The check that proves it |
| --- | --- | --- |
| `32.1` kind beside the others | `W1` | stub kind offered and a stub run executes its step; absent CLI → card "Not installed" with the searched directories, one `Error: ` line, no run, no fallback |
| `32.2` documented non-interactive interface, recorded | `W1` + `W3` | both interfaces covered by stubs; the recorded value shown per attempt on the run page |
| `32.3` its own catalogue and models | `W2` | three-model stub fills the field; a vanished model fails the step naming it |
| `32.4` unchanged guardrails | `W1` + `W2` + `W3` | stdin closed, workspace-bound writes, masked transcript, heartbeat, interrupt stops the turn, no credential read/stored/forwarded |
| `32.5` offline coverage | `W4` | the module green with no real `claude` and no account |

## 6. Guardrails, as checks rather than prose

| Guardrail | Implementation | Measured check |
| --- | --- | --- |
| No read of stdin | step child `stdin=DEVNULL`; the catalogue child receives exactly one line then EOF, per kind | stub records its stdin mode; a second write reddens |
| Writes confined | `cwd` = run workspace, no `--add-dir`, no workspace escape in argv | stub asserts cwd and the absence of `--add-dir`/`bypassPermissions` |
| Masked transcript | allowlisted projection per event; closed nine-name `SECRET_KEYS` unchanged | synthetic `result` with `credential_expires_at`, `account.email`, `stored_login_organization_uuid`, costs and a fake `sk-ant-…` leaves no PII and still prints `***REDACTED***` |
| Heartbeat | `HEARTBEAT_SECONDS` line inside `Claude.run` | a silent stub prints one heartbeat line |
| Interrupt stops the turn | `signal_child` on the attempt's own handle, bounded deadline, status `stopped` | sleeping stub ends; a sibling stub stays alive; no scan, no `taskkill /T` |
| No credential read/stored/forwarded | explicit env allowlist; reply projected; interface column escaped | sentinel token absent from child env, argv, transcript and pages |

## 7. Offline stubs

Resolvable-but-inert files named `claude`/`claude.exe` in a temp home for the resolver rows; real children through an injected `[sys.executable, "-c", PROGRAM]` argv for the stream-json turn, the ACP adapter conversation, the catalogue control reply, a permission-asking child, a never-answering child, and a child that ignores SIGINT (the only POSIX-only skip, because the `nt` path asserts `terminate()`). No network, no account, no real `claude`.

## 8. Lessons from earlier reviews

Each row is a class that refused a previous run of this project and that this release can commit. They are records of what failed, kept because they apply here.

| # | Class (source) | Rule | Acceptance check from `W1` on |
| --- | --- | --- | --- |
| L1 | A stated figure with no regenerating row (`F25`, `RV-16`, `RD-552`, the borrowed `Ran 1959`) | every number in a carrier has one row that recomputes it; a floor is quoted as a floor; no other release's reading is borrowed | `test_carrier_figures` row per figure; a changed digit reddens that row |
| L2 | A carrier sentence the tree denies (`RV-16`, "two carriers state what the tree denies") | every claim is read back from the tree by a row, or not written | claim rows read the module and the carrier; a softened sentence reddens |
| L3 | A check that cannot redden (`F22`, `F26`, "ten rows cannot redden") | each row is proved by reverting its fix in a copy and observing red | the plant table in `W4`; each plant reddens exactly one row |
| L4 | A witness that measures the wrong subject (`F21` Refresh measuring the first agent, `RV-1`) | a row names its subject and asserts the difference between two distinct subjects | each step's field names its own agent; two stubs give two different lists |
| L5 | An assertion that only measures a subset (`RV-02`'s `>=14`, `test_web_service.py:1103`) | closed-set equalities in both directions, exact counts | `MODEL_ARGUMENT`/`AGENT_KINDS`/`AGENT_MODEL_COMMANDS` equality row |
| L6 | Executable tables that disagree (`F18`, `R-OG-12.8`) | one home per table, and one invariant row tying the tables that must agree | the new invariant row; dropping a kind from one table reddens |
| L7 | A form value that never reaches the service (`F24` apply-to-all, the Branch field) | every served field has a row asserting the value arrives at the child, the store or the argv | a posted role pair appears as `--role`; a posted model appears in argv |
| L8 | A dropped reply or a failed read overwriting a measurement (`F13`, `F14`, `R-A-62`) | a reply carries the list it changed; a failed read keeps the previous measurement and states its reason | Refresh carries the list; a stub with a non-zero exit leaves the catalogue and its reason in place |
| L9 | Never-answered reported as an empty answer (`F23`) | distinct outcomes for no command, unresolved, failed, timeout, empty and answered, each with its own sentence | six stub outcomes, six distinct sentences |
| L10 | Anchor and count drift (`RV-15`, `RV-9`, `RF-20`, anchors 45/8/15/15 measuring 29/8/17/13) | anchors cite headings, counts are regenerated, a cited row must exist | anchor rows re-measured in `W5`; a stale anchor reddens |
| L11 | Wrong commit attribution (`RV-7`) | every attribution is measured with `git show <rev>:<path>` at that rev | the note's pin pair names the rev it measured |
| L12 | Bare `PATH` names for children (`W4`/`F16`) | every child is spawned by an absolute executable through one resolver | a stub in the working directory is never executed |
| L13 | Documentation drift across releases (`v2.5.0` record rewritten, `S1-48` naming a carrier row that does not exist) | a shipped record is never rewritten; a carrier names only rows that exist; the mirror carries the same id set | `ShippedRecordTests` reads the previous release back; mirror id-set equality |
| L14 | A credential or account value reaching a record (`RG-60`'s bare account name) | no email, account, uuid or credential field is stored, rendered, transcribed or written into a doc or test | sidecar, transcript, page and docs scanned for `@` and for the field names |
| L15 | Two records stating different verdicts (`SEC-A-24`'s live table beside a withdrawn narrative) | one figure, one verdict, in one home, quoted elsewhere | tally and marker-contiguity rows; `S1-57` present once and quoted |

## 9. Open decisions and reservations

Material decisions for review, all recorded: the one-line catalogue stdin as an `S1-57` amendment to `R-A-62` (`RD-604`); the headless interface as the only exercised one (`RD-603`); two attempt columns rather than one (`RD-606`); interrupt through one signalling seam (`RD-607`); Part A component staying `1.17.0` (`RD-611`); the role-pair and per-role catalogue repairs carried from v2.6.0 (`RD-615`). Nine reservations (`RS-548`…`RS-556`) carry owner and reopen condition. In `dev` none of them blocks; each is the most prudent reversible option, and the two questions a `prod` run would put to the operator — the `R-A-62` amendment and the new terminating path — are written in the register, not asked here.

## 10. Risks

The two shapes most likely to fail review, and their prevention: (1) the catalogued model list drifting from the measured reply — prevented by storing and rendering only `response.models[].value`, with a row that a posted outside value answers `400`; (2)`R-A-62` being amended in one place and denied in another — prevented by writing the clause and its `S1` record in the same commit, with the heading's keyword and check counts asserted.
