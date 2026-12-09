# Review of run `054582fed0fe`, third attempt — release `v2.6.0`

Written by the orchestration console from the `review` step, phase `dev`.
Read-only against the working tree: this step wrote this record, the run's
register and the two independent contributions, and nothing else. **No code and
no spec byte changed, and no approval is recorded.**

**Object under review.** Branch `task/orchestrator-gui-v2.6.0`, implementation
base `c9d96be`, head `1bf8b33` (`1bf8b33c4c3546b4715c0b8eb444a6744c91341d`),
worktree clean (`git status --porcelain` empty). `git diff c9d96be..HEAD`: 57
files, +8735/−610, 22 commits — thirteen increments, three carrier commits, one
plan commit, one plan-review commit, two review commits, and `eafc0f4`, which
this run did not author (`RD-498`). **The object of this review is the third
attempt**: `git diff 936eadc..HEAD` = 27 files, +2252/−216, the fix commit
`c11037e` and the carrier commit `1bf8b33`.

**Approved plan.** [`run-054582fed0fe-plan.md`](run-054582fed0fe-plan.md) §1
(scope), §2 (increments), §4 (the authority write), §5 (per-increment acceptance
checks), §9 (the defect classes), §10 (what it does not claim).

**Findings under test.** `F12`…`F20` of
[`run-054582fed0fe-review-2.md`](run-054582fed0fe-review-2.md) §4, the second
attempt's nine blocking findings.

**Independent roles.** Two generic subagents were dispatched, each given its role
id, its scope and its exact profile path in this worktree, and each instructed to
read `AGENTS.md` and that profile before acting: `tester` (`agents/tester.md`) and
`itso` (`agents/itso.md`). Both read-only; neither wrote a file in the repository
and neither changed git state. Their contributions are recorded as delivered in
[`run-054582fed0fe-contributions-3.md`](run-054582fed0fe-contributions-3.md) and
summarised in §8.

**Host of every reading below.** Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10`, `sqlite3` 3.54.1, no
`pytest`, no Oracle driver, mode bits reading `777`/`0700` on the `/mnt/c` mount
and `0755` on `/home` (`RS-400`). A census, never the release's verdict.

---

## 1. Verdict

**Not approved.** `RV-22`: **not approved**, with findings `RF-24` = `F21`…`F23`
of §4.

The nine findings of the second attempt are **really closed as defects**. Each
was re-read, and each fix was driven by hand or reverted in a copy of the tree:
the served Branch field reaches the tier's request (`F12`), the Refresh reply
carries the measured catalogue and its time (`F13`), five listing outcomes tell a
failed read from "no command" and no failed read writes a byte (`F14`), the
incapable client's role renders disabled with one sentence and its command line
is refused (`F15`), every child of the bridge, delivery and sandbox-git tiers goes
through one resolver and `git` gets a closed environment (`F16`), the design
corpus is re-measured against this build (`F17`), one literal feeds the three
executable tables (`F18`), the two carrier claims the tree denied are corrected
(`F19`), and ten rows that could not redden now carry a paired control (`F20`).
Nothing in this review asks for a rewrite: thirteen increments, their order and
their commit granularity stand.

**Three findings block**, and all three are defects the `implement` step can fix
inside the approved plan:

- `F21` — **"Refresh models" measures the wrong agent.** Each step's button is
  rendered with the *first* agent's name and route
  (`server.py:795`, `data-name="vibe"`), and `app.js:390` fills the step from the
  reply. A step whose agent the operator set to `codex` is therefore filled with
  **vibe's** models and vibe's reading time — the class the operator named first
  (`R-OG-22.1`, `R-OG-20.5`).
- `F22` — **three of this attempt's own row claims do not redden when the fix is
  removed, and one carrier figure is not the tree's count.** The note states that
  "every row below names the test that reddens when its fix is removed"; `F16`'s
  probe rows, `F17`'s as-built half and `F19`'s two sentences stay green under
  their own plant, and the register states `45/8/15/15` anchor counts where the
  suite's pattern measures `29/8/17/13`. This is `F20`'s own class, reproduced by
  the commit that closed it.
- `F23` — a failed listing read whose child never answered is reported with the
  **empty-answer sentence**, so the card says "answered no model" where
  `R-A-62` asks the reason to name why.

What this review does **not** find: no regression (§6), no problem with the
increment order, and no question for the operator. Phase `dev`
(`agents/team_lead.md` rule 10): the ITSO's withheld verdict and every
reservation of §5 are recorded, not returned.

---

## 2. The nine findings of the second attempt, re-decided

Decided from the rows and from the tree, never from the finding's own words.

| id | Clause | Verdict | The evidence at `1bf8b33` |
| --- | --- | --- | --- |
| `F12` | `R-OG-21.1`, `W8` | **closed** | `server.py:1931-1932` forwards `branch`; driven through the real route with `client.request` patched, `POST /api/flows` sends `branch: "task/release-v2.6.0-models"` and the no-field control sends no `branch` key. Reverting the two lines reddens `test_orchestration_task_branch.py:550` (`KeyError: 'branch'`), measured here |
| `F13` | `R-OG-20.5`, `W5` | **closed** | the reply's key tuple now carries `catalogue` and `kind` (`server.py:1957`); driven: `{"code":"ok","kind":"vibe","catalogue":{…"models":["large-1","fast-2"],"read_at":"2026-12-09T10:00:00Z"}}`. Cutting `"catalogue"` from the tuple reddens `test_web_launch.py:404`, measured here |
| `F14` | `R-A-62` | **closed** | `listing_reading` answers `(models, exit_status, outcome)` over five outcomes (`bridge.py:1399-1403`, `:1484-1539`) and `agent_catalogue` keeps the stored measurement through `_kept_catalogue` (`:1604-1624`) with no write. Reverting the outcome test to `LISTING_STATUS` only reddens three `ListingChildTests` rows, measured here; the timeout, unresolvable and empty cases each keep `['m1','m2']` and `read_at=10:00` |
| `F15` | `R-OG-20.7`, `RD-479` | **closed** | `state.py:97` `ROLE_PAIR_CAPABLE`, `:104` `role_pair_refusal`, `:378` refuses the pair; the form disables the incapable client's option and, when no offered client is capable, the role's model field with **one** sentence (`server.py:777-790`, `:855-865`). Form row and resolver row redden under a planted `role_pair_refusal → ""`, measured here |
| `F16` | `R-A-62`, plan `W4` | **closed as a code fix** | one resolver (`bridge.py:1468`) at the probe (`:1139`), the provider action (`:1724`) and `git` (`delivery.py:332`), the last with `git_environment()` (`:66`) and `GIT_TERMINAL_PROMPT=0`. `spawnable_executable → name` reddens the shadowing-stub row, measured here; on this host `spawnable_executable("git")` = `/usr/bin/git`, `("claude")` = `~/.local/bin/claude` (both `0755`) |
| `F17` | plan `W5`…`W7` | **closed as a corpus move** | `docs/design/as-built/launch-surface.md` now cites `server.py:744`, `:839`, `:893`, `:920` and `Ran 70`, and every one of them resolves (re-measured line by line); the inventory gains `role-pairs` (`:84`) and `role-model-section` (`:85`), 42 rows, `COMPONENT_NAMES` 42 ± the declared set (`test_design_checklist.py:753`). The figures are **not guarded** (`F22`) |
| `F18` | `R-OG-12.8`, `RD-517` | **closed** | `views_json.PROVIDER_EXECUTABLES` (`:205`) is the one literal; `PROVIDER_CLI_NAMES` (`:221`) and `PROVIDER_ALIASES` (`:218`) derive, and `bridge`'s two argv tables index it (`bridge.py:210-217`, `:236-238`). Re-introducing `("antigravity","models")` in the model table reddens `test_web_usage.py:905`, measured here; renaming the one literal reddens nothing, which is the point of a single literal |
| `F19` | plan `W10` §9 row 13 | **closed as prose, unguarded** | the note's census row states the package-name invocation and the bare-module `ImportError` (`RS-395` open — reproduced here: `cd tests && python3 -m unittest test_orchestration_delivery` → `Ran 1`, `FAILED (errors=1)`), and the release attributes `R-OG-20.7` to `test_orchestration_choices` and `test_web_launch.RoleSectionTests` (`docs/releases/v2.6.0.md:119`). No row reddens if either sentence is reverted (`F22`) |
| `F20` | plan §9 rows 3–5 | **closed for the ten rows named** | each named row now runs the shipped function on a plant it hands in: `test_web_controls.py:474` (`unbound_controls` on the planted body), `test_web_hygiene.py:134` (`scroll_carriers`, one scan), `test_web_launch.py:335` (both halves declared), `test_web_provider_verbs.py:151`, `test_web_providers.py:60` (`secret_shapes`), `test_release_docs.py:325` (one path at two revisions), `test_carrier_figures.py:771` (the verdict word) and `:555` (the usage table). All eight read at `1bf8b33` and each carries a paired control |

Plan §1's out-of-scope claim is upheld: `agents/product_designer.md` and
`agents/tester.md` are unchanged in `936eadc..HEAD`
(`git diff --name-only 936eadc..HEAD -- agents/` → empty), with `eafc0f4` the
recorded exception (`RD-498`, `RS-433`).

---

## 3. Per-increment state

| Increment | Clause | Verdict | The evidence |
| --- | --- | --- | --- |
| `W0` | `R-OG-22.4` | pass | 9 pages at their declared counts, `unbound_controls == []` on each; three plants redden the census through the shipped function; `VERBS_BY_ROUTE` equal to the POST rows both ways |
| `W1a` | `S1-50`…`S1-56`, `R-A-61`, `R-A-62` | pass | unchanged by this attempt; `test_spec_truthup` 44 `OK` |
| `W1b` | the pin pair | pass | re-measured here: `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum` = `9e9abeb0…190116`, `wc -l` = 4993, identical on disk; `pins.py` names those three values |
| `W1c` | `R-A-24`, `S1-54` | pass | unchanged; `test_orchestration_questions` 45 `OK` |
| `W2` | `R-OG-22.1`, `22.2` | pass, one limb weak | 18 verb rows `OK` through `bridge.handle`; no inert control, one dialog, no `type="password"`. `F21` is a *different* control (the catalogue Refresh) on the same page |
| `W3` | `R-OG-22.3` | pass; rendering Not Tested | 0 `nowrap`, 0 `ellipsis`, one `overflow-x` carrier, `overflow-wrap: anywhere` ×4; `test_web_hygiene` 48 `OK` |
| `W4` | `R-OG-17.1` | pass on admission | `GET /api/providers/anthropic/usage` → `405 Allow: POST`; the load-time `POST` admitted without `confirm` (`S1-50`); `primeUsage()` runs on every `/providers` load (`app.js:466-500`, called at `:544`); every child through the resolver (`F16`) |
| `W5` | `R-OG-20.5`, `R-A-62` | **fail** (`F21`) | the combo box, the datalist, the reading time, the agent-change reload and the posted-value `400` all pass; **the Refresh control measures the first agent, not the step's chosen one** |
| `W6` | `R-OG-20.7` | pass | one nullable `role_choices` with `json_valid`, `NULL` never `{}`, `--role` validated against `agents/*.md`, the role block in `step_prompt`, `table.role-pairs` on the run page (`server.py:586-616`), and the incapable limb now has code and two separate rows (`F15`); `test_orchestration_choices` 33 `OK` |
| `W7` | `R-OG-20.6` | pass, corpus rows delivered | one `<details>` with no `open`, count on the `<summary>`, `summary` in the focus and 24 px rules, both inventory rows and both names in `COMPONENT_NAMES` (`F17`) |
| `W8` | `R-OG-21`, `R-A-61` | pass | branch before the run, the refusals ordered dirty → running → name, `git check-ref-format --branch` run as the clause names it, the run-id suffix, two real creations, the run page's branch line, and the served Branch field (`F12`); `test_orchestration_task_branch` 32 `OK` |
| `W9` | `R-OG-16.5`, `12.8` | pass | three executable tables, one literal (`F18`); the stop and the card sentences unchanged by this attempt |
| `W10` | the carriers and the gate | pass with `F22` open | six gate modules green at 141 `OK`; both `v2.6.0` carriers carry resolving anchors (note 45, release 8); the `v2.5.0` pair restored |

---

## 4. Blocking findings

Each is a defect the `implement` step can fix within the approved plan. Each is
an instance of a class the plan's own §9 names, and none is a closed decision, an
advisory or a withheld verdict (`RD-519`).

| id | Clause, plan | What is wrong at `1bf8b33` | Fix |
| --- | --- | --- | --- |
| `F21` | `R-OG-20.5`, plan `W5` | **the Refresh control measures the wrong agent.** `render_launch_page` computes one `kind = agents[0][0]` outside the step loop (`orchestration/web/server.py:795`) and renders every step's button with it: five buttons, each `data-name="vibe"`, `data-route="/api/catalogue/vibe/action"` (measured on the rendered page), while each step's `<select id="agent-<step>">` offers `vibe` and `codex`. `app.js:155` reads `data-name`, `:380-392` posts `/api/catalogue/<data-name>/action` and then fills **that step** from `reply.catalogue`. So a step whose agent is `codex` is refreshed with **vibe's** catalogue and vibe's `read_at`; the confirmation text also says "provider vibe". No row catches it: `test_web_launch.py:404` posts a fixed kind, and the `22.4` census sees the button as bound | derive the kind from the step's own select at action time (`app.js` already has `[data-catalogue="<step>"]`), or drop the per-step button in favour of the step's own reload. Add the paired row: two kinds with distinct catalogues, the second step set to `codex`, one Refresh, assert that step's list and reading time are codex's and not vibe's |
| `F22` | plan §9 rows 3–5, `W10` | **three of this attempt's own row claims do not redden for the fix they certify, and one carrier figure is not the count the tree has**, while the note states that "every row below names the test that reddens when its fix is removed" (`docs/tasks/orchestrator-gui-v2.6.0.md:188`). Measured: (a) `F16` — `spawnable_executable → name` is caught by **one** row (`test_web_usage.py:247`); `:229`, `:239`, `:448` and `GitChildTests:455,467,475` stay green because `tests/test_web_usage.py:82-97` patches `bridge.spawnable_executable` module-wide; (b) `F17` — restoring the as-built record's `670:`/`Ran 29` leaves `test_design_asbuilt` 31 `OK` (planted here); (c) `F19` — reverting both corrected sentences leaves `test_carrier_figures` 40 `OK` and `test_release_docs` 24 `OK`; (d) the register's §22 anchor row states `45` / `8` / `15` / `15` anchors for the note, the release, `CHANGELOG` and the register, while the suite's own pattern measures **29**, 8, **17** and **13** — three of four figures wrong in the table that certifies the anchor work | re-anchor each finding's "row that proves it" on the row that reddens (`F16`: the stub-shadowing row and the resolver's own rows, with the module-wide patch lifted for them; `F17`: one row comparing `launch-surface.md`'s declared lines and `Ran N` with a re-measured figure; `F19`: one row asserting the delivery module's invocation claim and the `R-OG-20.7` attribution), and give the anchor counts a row that regenerates them, as the census and the usage table already have. Where a row is right but not the fix's guard, name it for the limb it proves |
| `F23` | `R-A-62`, plan `W5` | **one sentence for two outcomes.** `agent_catalogue` sends `LISTING_FAILED` — a child that never answered **and** an answer naming no model — through `REFUSAL_LISTING_EMPTY` ("answered no model", `bridge.py:1576-1583`). Measured in a copy: a `TimeoutExpired` child answers `reason="The agent's listing command answered no model…"`, which misdescribes what happened | one sentence per outcome: a `LISTING_FAILED` child that never answered says so (its status or its timeout), and only an answer with no model uses the empty sentence. One row per sentence |

`F21` and `F23` are one clause each; `F22` is three rows and two sentences. None
requires a new increment, a new module or a spec write.

---

## 5. Non-blocking observations

- `F12`'s note row names three rows (`:550`, `:591`, `:613`); `:591` and `:613`
  prove the *shared refusal sentence* of `R-OG-21.2`, not the forwarding, so they
  stay green under the `F12` plant. True and intended, but the finding's sentence
  reads as if all three guard the forwarding (`RS-466`).
- `F20`’s usage-table row compares three of the six cells (`the command`, `the
  data file`, `declined at load`); the measured "CLI found" and "the form that
  worked" columns are host facts no table can regenerate, and the note's sentence
  says "regenerated from `bridge`'s own tables", which is exactly what it does
  (`RS-467`).
- `F15`’s command-line row reddens by **hanging** (`run … still running` for over
  60 s) rather than by one assertion, because the mutant lets `main()` reach the
  spawn. The row is right; its failure mode is expensive (`RS-468`).
- `docs/design/interaction-guidelines.md` §6.1 still quotes five stale `app.js`
  line numbers — `RS-464`, carried, unaffected by this attempt.
- `test_orchestration_delivery`, `test_release_docs` and `test_runner_parity` need
  their package-name invocation (`RS-395`, §6); the note now states it for the
  first.
- The `v2.6.0` carriers' anchors **resolve**: every `path:line` in the note, the
  release document, `CHANGELOG`, the register and this review record names a
  module this tree carries and a line inside it, read one by one with the suite's
  own pattern (`[\w/]+\.py:(?:\d+)(?:-\d+)?`), and the twelve I opened by hand name
  what the sentence says they name. The **counts** the register's §22 states
  (`45` / `8` / `15` / `15`) are wrong for three of the four documents: the same
  pattern measures **29** in the note, 8 in the release, **17** in `CHANGELOG` and
  **13** in the register (`F22`, limb (d)).

---

## 6. Regressions and the suite

**No regression attributable to `936eadc..1bf8b33`.** Measured here, and
independently by both roles:

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery at `1bf8b33` | `Ran 2115`, `FAILED (failures=58, errors=1, skipped=4)`, 245.1 s | `python3 -m unittest discover -s tests < /dev/null` |
| The second attempt `936eadc` | `Ran 2093`, same `58 F + 1 E + 4 S` | the register's §18 |
| The base `c9d96be` | `Ran 1957`, same `58 F + 1 E + 4 S` | the register's §14, re-measured module by module |
| **The delta** | **+22 rows, no new red** | the 59 red rows are the nine host-limited families (no Oracle driver, mode bits, no `AF_UNIX`, no `DISPLAY`) and no module this attempt touched is among them |
| The gate modules | 23 + 44 + 40 + 3 + 24 + 7 = **141** `OK` | `test_spec_blob_pin`, `test_spec_truthup`, `test_carrier_figures`, `test_v250_floor`, `test_release_docs`, `test_orchestration_module_manifest`, by name |
| The census table of the note | **45 of 45 rows** equal, count and verdict | `python3 -m unittest tests.<module> < /dev/null`, one process per module; the console re-ran 23 of them and the tester all 45 |
| The modules this attempt moves | `test_carrier_figures` 36 → 40, `test_orchestration_choices` 31 → 33, `test_orchestration_task_branch` 26 → 32, `test_web_launch` 45 → 51, `test_web_usage` 51 → 55, `test_release_docs` 21 → 24, `test_web_controls` 13 → 19, `test_web_providers` 34 → 34 | each `OK`; the same numbers are what the carriers collect |
| The base comparison, module level | no module loses a test and no verdict flips; the additions are the rows this attempt wrote | `git archive c9d96be` (modules that need history are read from the tester's clone) |
| The authority's pin | `2bdbf77`, `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` | the committed text; this step wrote no byte under `spec/` |

### The plants this step ran itself

Applied in copies (`git archive HEAD` into a scratch directory outside the
repository), never in this worktree:

| Plant | Reverts | Result |
| --- | --- | --- |
| `request["branch"] = …` → `pass` | `F12` | `LaunchFieldTests` 4 run → `FAILED (errors=1)`, `KeyError: 'branch'` |
| `"catalogue"` cut from the reply tuple | `F13` | `CatalogueTests` 15 run → `FAILED (errors=1)` |
| `if outcome in (LISTING_STATUS, LISTING_FAILED, LISTING_UNRESOLVED)` → `(LISTING_STATUS,)` | `F14` | `ListingChildTests` 8 run → `FAILED (failures=3)` |
| `role_pair_refusal` → `""` | `F15` | the form row and the resolver row redden; the `main()` row hangs (`RS-468`) |
| `spawnable_executable` → `return name` | `F16` | `ProbeEnvironmentTests` 5 run → `FAILED (failures=1)`, the shadowing-stub row |
| `PROVIDER_MODEL_COMMANDS["google"]` → `("antigravity","models")` | `F18` | `test_web_usage` 55 run → `FAILED (failures=1)`, `- antigravity + agy` |
| the as-built record back to `670:` and `Ran 29` | `F17` | `test_design_asbuilt` 31 run → **`OK`** — unguarded (`F22`) |

---

## 7. What the next attempt must do

1. `F21`: make the Refresh control act on the step's chosen agent, and add the
   two-kind paired row. No plan change: this is `W5`'s own control.
2. `F22`: re-anchor the three claims on rows that redden — one row lifted out of
   the module-wide resolver patch, one re-measured as-built figure row, one row
   for the two corrected carrier sentences — and give the four anchor counts a
   row that regenerates them from the documents. The note's sentence must become
   true or be narrowed to what the rows prove.
3. `F23`: one reason sentence per listing outcome, with a row each.
4. Re-measure the suite at the new head with its provenance beside the figure,
   and keep `SUITE_FLOOR` at `1959` until the gate interpreter prints a new one.
5. Keep the thirteen increments, their order and their commit granularity.
6. Leave the reservations alone. `RS-424`, `RS-441`, `RS-382`, `RS-390`,
   `RS-409`, `RS-461`…`RS-465` were accepted with reservations in `dev` and are
   not reopened here; the withheld ITSO verdict (`RS-466`) and the clause-text
   hazards (`RS-420`, `RS-422`) close with an `S1` write, a re-pin and a verdict,
   not with a code change.

---

## 8. The contributions of the two independent roles

Delivered as they stand in
[`run-054582fed0fe-contributions-3.md`](run-054582fed0fe-contributions-3.md),
which the task-note owner folds into
[`docs/tasks/orchestrator-gui-v2.6.0.md`](../tasks/orchestrator-gui-v2.6.0.md).

| Role | Contribution |
| --- | --- |
| `tester` | **Pass with reservations** on behaviour: all nine findings are materially fixed, and 45 of 45 census rows and the six gate modules reproduce the note. Two venues (a clone, then `git clone --no-hardlinks`) because `/tmp` copies were reaped; a driven probe of `F12`/`F13`/`F14` with the service patched; the mutation table (which shows `F12` rows 2–3, four `F16` rows, `F17`'s as-built half and `F19` unguarded — `F22`); a full UI census of `/launch` 46, `/runs/{id}` 6, `/providers` 31, `/ollama` 4 controls with **no dead control**; `T-7` (the shared empty-answer sentence, `F23`); `test_web_server`/`test_web_gate`/`test_web_runtime`/`test_orchestration_sandbox` identical at base and head; and an explicit Not Tested list |
| `itso` | A **withheld** verdict with four reasons; the blob re-pin re-measured independently (`9e9abeb0…190116`, 4993 lines) and the verdict stated as owed at it (`RS-466`); seven reservations `IT-01`…`IT-07` (three Medium: the `nt` writability limb inert, the stat-then-exec window, the sidecar's temp-name symlink and the inert `chmod` on 9p) as `RS-469`…`RS-475`; the vulnerability consultation with sources, URLs and stamps (NVD 12 exact-version queries, `totalResults 0`; CISA KEV applied per the operator's 2026-12-09 decision; `CVE-2025-71176` examined and closed); two unreachable sources recorded as gaps; eight things verified sound (closed-set kind at three layers, the five outcomes writing no byte, no user string reaching a path or argv, the CSRF posture, escaping, no egress, no secret in the diff); the privacy record (`IT-07`: one username in `run-054582fed0fe-contributions-2.md`, `RS-476`); and two pieces of normative wording (`R-A-63`, `R-A-64`) for the `spec_specialist` |
| `review` (this step) | The reconciliation against the plan, `F12`…`F20` re-decided from the rows, the new `F21`…`F23`, the re-measurement of the pin, of the suite, of the census and of the anchors, seven plants of its own, and the register's `RD-534`…`RD-539`, `RS-466`…`RS-481` |

No required role is missing. `operator_delegate` was not consulted: phase `dev`,
`agents/team_lead.md` rule 10, and no `OD` is open.
