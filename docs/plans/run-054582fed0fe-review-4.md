# Review of run `054582fed0fe`, fourth attempt — release `v2.6.0`

Written by the orchestration console from the `review` step, phase `dev`.
Read-only against the working tree: this step wrote this record, the run's
register and the two independent contributions, and nothing else. **No code and
no spec byte changed, and no approval is recorded.**

**Object under review.** Branch `task/orchestrator-gui-v2.6.0`, implementation
base `c9d96be`, head `09037c0` (`09037c035ec831528b925e460bfa3df103de6e88`),
worktree clean (`git status --porcelain` empty). `git diff c9d96be..HEAD`:
63 files, +11024/−616, **26 commits** — thirteen increments, four carrier
commits, one plan commit, one plan-review commit, three review commits, one
validate commit, one reservations commit and `eafc0f4`, which this run did not
author (`RD-498`). **The object of
this review is the fourth attempt**: `git diff 5459f11..HEAD` = 18 files,
+1779/−125, the fix commit `09037c0` and the carriers it writes.

**Approved plan.** [`run-054582fed0fe-plan.md`](run-054582fed0fe-plan.md) §1
(scope), §2 (increments), §4 (the authority write), §5 (per-increment acceptance
checks), §9 (the defect classes), §10 (what it does not claim).

**Findings under test.** `F21`…`F23` of
[`run-054582fed0fe-review-3.md`](run-054582fed0fe-review-3.md) §4, and the four
increments `W4`, `W5`, `W8`, `W10` that §1 of
[`run-054582fed0fe-validate.md`](run-054582fed0fe-validate.md) returned as owing
acceptance evidence.

**Independent roles.** Two generic subagents were dispatched, each given its role
id, its scope and its exact profile path in this worktree, and each instructed to
read `AGENTS.md` and that profile before acting: `tester` (`agents/tester.md`) and
`itso` (`agents/itso.md`). Both read-only; neither wrote a file in the repository
and neither changed git state. Their contributions are reproduced as delivered in
[`run-054582fed0fe-contributions-5.md`](run-054582fed0fe-contributions-5.md) and
summarised in §8.

**Host of every reading below.** Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10`, `sqlite3` 3.54.1, no
`pytest`, no Oracle driver, mode bits reading `777` whatever a file says
(`RS-400`). The discover-level figure is a **census, never the release's
verdict**.

---

## 1. Verdict

**Not approved.** `RV-23`: **not approved**, with findings `RF-24`…`RF-26` = `F24`…`F26`
of §4.

The three findings of the third review are **closed as defects**, and I decided
that by removing each fix in a copy of the tree and watching its row go red, not
by reading the claim:

- `F21` — the per-step catalogue is real at the render **and** at the action. The
  served body derives each step's agent, list, reading time, `data-agent`,
  `data-name` and `data-route` from one resolution
  (`orchestration/web/server.py:816`), and `app.js` retargets the step's Refresh
  on a change. Reverting the render to the first agent reddens
  `test_web_launch.py:570` (`'vibe' != 'codex'`), measured here.
- `F22` — four of its five row classes now drive what they claim: the shipped
  resolver (`ShippedResolverTests`, three failures under a `return name` plant),
  the console's own call (`ConsoleWiringTests`, `0 != 1` under a neutered
  `begin_task_branch`), the as-built figures (`FigureClaimTests`, red under a
  `path:line` moved forty on) and the four anchor counts (`AnchorCountTests`,
  `[45, 8, 15, 15] != [31, 10, 18, 17]` under the falsified figures). Its
  **fifth** class, the attribution scan, does not redden for the defect it
  certifies — `F26`.
- `F23` — seven listing outcomes, three sentences for the three list-less
  failures. Mapping the timeout back to the empty answer reddens
  `ListingChildTests`, measured here.

**Three findings fail this review**, all defects the `implement` step can fix
inside the approved plan:

- `F24` — **"Apply to all five steps" changes every step's agent without
  reloading that step's list.** `applyToAll()` assigns the first step's agent to
  all five pickers (`orchestration/web/assets/app.js:295-316`, called at `:338`)
  and fires no change event, so the only reload and retarget
  (`:556-562`) never runs. `R-OG-20.5`'s "Changing the agent SHALL reload the
  list" is therefore unproven on the one control that changes five agents at
  once, and after a refused launch the page keeps four datalists belonging to the
  previous agent — the `F21` class, reachable from a different control.
- `F25` — **the register's tally of the operator's decisions contradicts both
  other carriers.** `RD-552` states the note tallies them "**5 applied / 3
  recorded**" (`run-054582fed0fe-decisions.md:616`); the note states "**1 applied,
  3 carried, 3 recorded, 1 not applicable**"
  (`docs/tasks/orchestrator-gui-v2.6.0.md:365`) and its eight-row table supports
  it, and the release document repeats the note's figure
  (`docs/releases/v2.6.0.md:263-264`). This is the class `F19` and `F22` were
  returned for: a carrier stating what another carrier denies.
- `F26` — **`AttributionTests`' `F19` limb cannot redden for the attribution it
  certifies.** `misleading()` skips any line carrying the word `never`
  (`tests/test_carrier_figures.py:881-891`), and the release document's
  attribution table row and the correct sentence "never `test_web_choices`" share
  line 120. Restoring the historical defect on that line — `test_orchestration_choices`
  → `test_web_choices` beside `R-OG-20.7` — leaves `AttributionTests` **`Ran 3`,
  `OK`**, measured here. It reddens only when the `never` sentence is broken too,
  which is the test's own plant, not the shape that survived.

What this review does **not** find: no regression (§7), no problem with the
increment order, no dead control on the pages this attempt touches (§8's census), and no
question for the operator. Phase `dev` (`agents/team_lead.md` rule 10): the
ITSO's withheld verdict, the owed gate-interpreter verdict and every reservation
of §5 are recorded, not returned.

---

## 2. `F21`, `F22`, `F23` re-decided

Decided from the rows and from the tree, never from the finding's own words.

| id | Clause | Verdict | The evidence at `09037c0`, and the plant that reddens |
| --- | --- | --- | --- |
| `F21` | `R-OG-20.5`, `W5` | **closed** | `views_json.step_agent` (`orchestration/web/views_json.py:436`) resolves the agent one step shows, `render_launch_page` takes it as `step_agents` and derives that step's catalogue, reading time, `data-agent`, `data-name` and `data-route` (`server.py:808-849`), and `retargetCatalogue` (`app.js:541`) keeps the button on the picker a person sets. Plant: `kind = agents[0][0] if agents else ""` at `server.py:816` → `test_web_launch.CatalogueTests` `Ran 17`, `FAILED (failures=1)`, `'vibe' != 'codex'` at `test_web_launch.py:570`. Second limb: removing `retargetCatalogue(step, select.value);` reddens `test_the_script_keeps_a_step_s_refresh_on_that_step_s_agent` — measured by the `tester`, reproduced by the source read (`app.js:556-561`) |
| `F22` (a) | `F16`, plan §9 row 3 | **closed** | `spawnable_executable` (`bridge.py:1480-1493`) read by the shipped function: `ShippedResolverTests` `Ran 3`, `FAILED (failures=3)` under `return name` — a bare name, an unknown name and a group-writable file each red, measured here. The `git` limb is the same resolver at `orchestration/delivery.py:332` and is proved by that class, not by `GitChildTests`, which patches it (`RS-490`'s own shape) |
| `F22` (b) | `F17` | **closed** | `FigureClaimTests` reads every `` `744:def render_launch_page(…` `` and every `` `Ran 74 tests` `` back from the tree and the runner: moving one anchor to `784` reddens `Ran 36`, `FAILED (failures=1)`, naming `('launch-surface.md', 'orchestration/web/server.py', 784, 'def render_launch_page(…')`, measured here |
| `F22` (c) | `F19` | **not closed** → `F26` | the delivery-module row is guarded (`test_the_delivery_module_s_row_states_the_invocation_that_passes`), but the attribution limb passes under the defect it certifies: see §4.3 |
| `F22` (d) | §22's four counts | **closed** | `AnchorCountTests` regenerates `31`/`10`/`18`/`17` from the four documents and compares the register's row with them; planting `this register 13` reddens `[31, 10, 18, 17] != [31, 10, 18, 13]`, measured here. The counts are the tree's at this head, where the third review measured `29/8/17/13` at `1bf8b33` |
| `F23` | `R-A-62`, `R-OG-20.5` | **closed** | the timeout branch is its own `except subprocess.TimeoutExpired` (`bridge.py:1539-1546`) with `LISTING_TIMEOUT` (`:1404`), the spawn failure its own `except OSError` (`:1547`) with `LISTING_FAILED`, and the sentence map gives each its own text (`:1599-1607`, `:1414-1426`). Plants: `LISTING_TIMEOUT: REFUSAL_LISTING_EMPTY` and `LISTING_FAILED: REFUSAL_LISTING_EMPTY` each redden `ListingChildTests` `Ran 10`, `FAILED (failures=1)`, measured here |

**`R-OG-17.1`'s two unjoined limbs, closed.** The read a load starts is rendered
by the page (`JoinedRenderTests`: a stub CLI's report through `bridge.handle`,
then `render_providers_page` with no seed and no click, its windows, percentages,
reset dates and read time asserted), with the paired control a read that found no
value; breaking the sidecar's shape reddens that row, measured here. "A page load,
not a timer" is asserted on the script's read function and on the served markup,
and a `setInterval` planted inside `primeUsage` reddens the same scan
(`NoTimerTests`). No timer is added, and the run list's own poll stays exempt and
declared.

---

## 3. Increment acceptance

Against the plan's §5 checks, for the four increments the validation returned.

| # | Clause | Verdict | Evidence measured in this step | Gap |
| --- | --- | --- | --- | --- |
| `W4` | `R-OG-17.1`, `R-A-62` | **met in part** | `test_web_usage` **63** `OK`; the joined render and the no-timer scan are rows and both redden under their plants (§2); the route stays `POST`-only, the throttle and the five-source admission rows are unchanged | the join is asserted at the service tier, never by driving a click (no JS engine, `RS-484`); the seven-row form table records "no source answered" for all seven providers (`RS-444`) |
| `W5` | `R-OG-20.5`, `R-A-62` | **not met in full** | `F21` and `F23` are closed with reddening plants, `test_web_launch` **55** `OK`, `test_web_controls` **19** `OK`, and the served body carries five per-step lists and five per-step buttons | **`F24`**: the "apply to all" control changes the agent on four steps without reloading their lists or retargeting their Refresh |
| `W8` | `R-OG-21.1`…`21.3`, `R-A-61` | **met** | `ConsoleWiringTests` drives `main()` and reddens under a neutered `begin_task_branch` (`0 != 1`), measured here; `test_orchestration_task_branch` **34** `OK`; the served Branch field still reaches the tier (`server.py:1946-1947`) | the creation itself is proved on a stub delivery object, not by `git init` (`RS-497`, unchanged) |
| `W10` | carriers, plan §9 rows 1/3/13 | **not met** | the note's 45 census rows are the tree's 45 (§6); "How to try them" exists and its commands run; the pin is `2bdbf77`/`9e9abeb0…190116`/4993 lines, re-measured here; anchors resolve | **`F25`**: `RD-552`'s tally contradicts the note and the release document. **`F26`**: the attribution limb does not redden. No row regenerates the increment tally, and `SUITE_HISTORY` gained no reading (`RS-409`, `RD-495`) |

---

## 4. The defects that fail this review

Each is an instance of a class the plan's own §9 names, each was measured here,
and each is fixable inside the approved plan.

### 4.1 `F24` — "apply to all" changes the agent without reloading the list (`R-OG-20.5`, `W5`)

`applyToAll()` (`orchestration/web/assets/app.js:295-316`) copies `#agent-plan`'s
value into every `[data-choice="agent"]` control, and it is called from
`launchFlow()` (`:338`). A programmatic `.value` assignment fires no `change`
event, and the only place a step's list is reloaded and its Refresh retargeted is
the picker's own listener (`:556-562`). So after the control runs:

- four of the five pickers show an agent whose datalist, reading time and
  `data-name`/`data-route` still belong to the previous agent — the state `F21`
  was returned for, reached without the picker;
- the model a person then picks is offered from the wrong agent's list, so it is
  outside the list the launch measures against and `R-A-62`'s refusal names it;
- the launch normally navigates away and hides this, but a refused launch
  (`R-OG-21.2`'s dirty tree, a second run, an unreachable `origin`) leaves the
  page in that state, on the same screen the operator is reading the refusal on.

The clause is explicit — "Changing the agent SHALL reload the list" — and
`applyToAll` is a control that changes the agent. The fix is inside `W5`: after
copying, call `retargetCatalogue` and `loadCatalogue` per step (or dispatch the
`change` event on each picker), with a row that drives the shipped function's
token set for that call path.

### 4.2 `F25` — the register's decision tally contradicts the carriers (`W10`)

`RD-552` (`docs/tasks/run-054582fed0fe-decisions.md:616`) states the note carries
the operator's eight decisions "tallied **5 applied / 3 recorded**". The note's
section "The operator's decisions, tallied" classifies them **one applied, three
carried, three recorded, one not applicable**, with a row per decision
(`docs/tasks/orchestrator-gui-v2.6.0.md:344-366`, total line at `:365`), and the
release document states the same
(`docs/releases/v2.6.0.md:262-266`). `5 applied / 3 recorded` is the **plan's**
`W10` wording (`run-054582fed0fe-plan.md:126`), carried into the register's cell
as though it described the delivered note.

Two carriers agree and one does not, so the fix is one cell: RD-552 states the
note's four-way tally, or states the plan's figure as the one the note **departs
from**, with the reason. The note's own classification is defensible — the
operator's block writes some decisions as one line covering two — but a carrier
may not assert a figure the other carriers deny, and the note does not explain the
departure from the approved plan's figure.

### 4.3 `F26` — the attribution limb cannot redden for its own defect (`F22` (c), `W10`)

`AttributionTests.misleading()` (`tests/test_carrier_figures.py:881-891`) returns
a line only when it names `R-OG-20.7` **and** `test_web_choices` **and** carries
neither `never` nor `rather than`. The release document's attribution row and the
correct sentence sit on **one line** (`docs/releases/v2.6.0.md:120`): "…

`test_orchestration_choices` (`R-OG-20.7`, …); the role-pair rows of `R-OG-20.7`
are the `RoleChoiceTests` of `test_orchestration_choices` and the
`RoleSectionTests` of `test_web_launch`, **never** `test_web_choices`, which
carries no role row". Restoring the second attempt's defect on that line — the
clause attributed to `test_web_choices` — leaves the row green, because the
line's last clause still says `never`. Measured here:
`python3 -m unittest tests.test_carrier_figures.AttributionTests` → `Ran 3`, `OK`
with the wrong attribution in place; it fails only once the `never` clause is
broken too, which is the row's own plant.

This is `F22`'s class exactly — a claim its row cannot redden — reproduced in the
row that closed it, so the note's sentence "no carrier pairs `R-OG-20.7` with a
module carrying no role row" is not what the row proves. The fix is inside
`W10`: judge the attribution per clause rather than per line (split the row's
cells, or require the module named beside the clause to be a role-row module
rather than scanning for a forbidden pair), and plant the historical defect
**with** the `never` clause intact, which is the shape that survives today.
`RS-493` records the weaker form of this hazard (a wrapped line); this is the
form the carriers actually take.

---

## 5. The plants this step ran, and their results

Every plant ran on a copy outside the worktree (`git clone --no-hardlinks` at
`09037c0`), was restored with `git checkout` immediately after, and left the
worktree's `git status --porcelain` empty.

| Plant | Reverts | Command | Result |
| --- | --- | --- | --- |
| `server.py:816` back to `kind = agents[0][0] if agents else ""` | `F21`'s render limb | `python3 -m unittest tests.test_web_launch.CatalogueTests` | `Ran 17`, `FAILED (failures=1)`, `'vibe' != 'codex'` |
| `LISTING_TIMEOUT: REFUSAL_LISTING_TIMEOUT` → `REFUSAL_LISTING_EMPTY` | `F23`, the timeout sentence | `python3 -m unittest tests.test_web_launch.ListingChildTests` | `Ran 10`, `FAILED (failures=1)`, the two sentences differ |
| `LISTING_FAILED: REFUSAL_LISTING_NOT_STARTED` → `REFUSAL_LISTING_EMPTY` | `F23`, the not-started sentence | same | `Ran 10`, `FAILED (failures=1)` |
| `spawnable_executable`'s return → `return name` | `F16`, `F22` (a) | `python3 -m unittest tests.test_web_usage.ShippedResolverTests` | `Ran 3`, `FAILED (failures=3)` |
| `begin_task_branch`'s guard → `if True: return None` | `R-OG-21.1`'s wiring, `F22` | `python3 -m unittest tests.test_orchestration_task_branch.ConsoleWiringTests` | `Ran 2`, `FAILED (failures=1)`, `0 != 1 : the console asked for exactly one branch` |
| an as-built anchor `744:def render_launch_page(…` → `784:…` | `F17`, `F22` (b) | `python3 -m unittest tests.test_design_asbuilt` | `Ran 36`, `FAILED (failures=1)`, `an as-built page quotes a line that is not there` |
| the register's `this register 17` → `13` | `F22` (d) | `python3 -m unittest tests.test_carrier_figures.AnchorCountTests` | `Ran 2`, `FAILED (failures=1)`, `[31, 10, 18, 17]` expected |
| the sidecar's `windows` key renamed | `R-OG-17.1`'s join | `python3 -m unittest tests.test_web_usage.JoinedRenderTests` | `Ran 2`, `FAILED (failures=1)` |
| the release document's `R-OG-20.7` row attributed to `test_web_choices`, `never` clause intact | `F19`'s attribution, `F22` (c) | `python3 -m unittest tests.test_carrier_figures.AttributionTests` | `Ran 3`, **`OK`** — the finding, `F26` |
| the same, with the `never` clause broken as well | the row's own plant | same | `Ran 3`, `FAILED (failures=2)` |

**A limit this step records rather than hides.** A census of bindings cannot see
an operand, which is how `F21` survived `R-OG-22.1`'s census (`RS-483`). This
attempt fixes the defect through an explicit row and a seam (`step_agents`) the
handler never passes (`RS-489`), so the served page is self-consistent because
the picker's default *is* the agent whose list it renders. `F24` is the same class
on the one control that changes an agent without the picker.

---

## 6. Figures re-measured

One process per module from the repository root
(`python3 -m unittest tests.<module> < /dev/null`), compared mechanically with
the note's census table.

| Figure | The carriers state | I measure | Provenance |
| --- | --- | --- | --- |
| the note's census table | 45 rows, each `N OK` | **45 of 45 rows match, number and verdict word**; the 45 total **1123** rows | every module of the table, one process each |
| the five modules this attempt moves | `test_web_launch` 55, `test_web_usage` 63, `test_orchestration_task_branch` 34, `test_design_asbuilt` 36, `test_carrier_figures` 45 | identical: **55 / 63 / 34 / 36 / 45**, each `OK` | the same runs; the deltas `+4 / +8 / +2 / +5 / +5` are the validation's figures plus this attempt's rows |
| the whole discovery | `Ran 2139`, `FAILED (failures=58, errors=1, skipped=4)`, 242.8 s | `Ran 2139`, `FAILED (failures=58, errors=1, skipped=4)`, **233.475 s** | `python3 -m unittest discover -s tests < /dev/null`; the duration is one sample, never a bound |
| the pin | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines | identical, and `pins.verdict()` = `pinned` | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l` |
| the four anchor counts | note 31, release 10, `CHANGELOG` 18, register 17 | identical, regenerated by `AnchorCountTests` | the suite's own pattern on the four carriers |
| the authority after the pin | no write under `spec/` or `old_spec/` after `2bdbf77` | `git diff --name-only 2bdbf77..HEAD -- spec/ old_spec/` → empty | so the ITSO verdict stays **owed** at that blob and is not re-voided |
| the served `/launch` | five lists, five Refresh buttons, one agent each | 5 datalists, 5 `>Refresh models`, `unbound_controls` `[]` on the rendered body | the shipped `unbound_controls` on a seeded root |
| the floor | `Ran 1959`, `SUITE_FLOOR` 1959, verdict owed | `tests/support/contracts.py:83` reads 1959; `test_v250_floor` `Ran 3`, `OK` | **Not Tested** at the gate interpreter — owed (`RS-409`, `RD-495`) |

**One figure that does not reproduce.** The commit message of `09037c0` states
"822 rows OK over 27 modules". The note's census table covers **45** modules and
sums to **1123** rows at this head, and no 27-module subset of it that this step
could construct equals 822. The figure states a scope no carrier defines, which is
plan §9's honesty rule on a claim rather than on a carrier; the commit cannot be
rewritten, so it is recorded as a reservation with an owner rather than returned
(`RS-505`).

---

## 7. Regressions

None. The `tester` compared all 42 of the note's modules that exist at base
`c9d96be` against this head in a separate clone (`git clone --no-hardlinks`,
checked out at base): every one is `OK` at both, and no module differs. Row counts
rose in ten modules and fell in none; five test names disappeared since base, each
with an explicit successor and each declared in the plan (`W1c`'s
`…renders_utf8_and_keeps_its_marker`, `RD-469`'s scroll row, the usage-admission
rename of `S1-50`, the reading-stamp row and the resolved-argv row), and the two
renames the tester read in full weakened no assertion. `test_web_security`'s eight
red rows are host-limited and identical at base and head. This step adds no
reading of its own to that comparison: the three modules this attempt did not
touch (`test_web_server`, `test_web_gate`, `test_web_runtime`) were re-read by the
tester and are unchanged.

---

## 8. The contributions of the two independent roles

Delivered as they stand in
[`run-054582fed0fe-contributions-5.md`](run-054582fed0fe-contributions-5.md),
which the task-note owner folds into
[`docs/tasks/orchestrator-gui-v2.6.0.md`](../tasks/orchestrator-gui-v2.6.0.md).

| Role | Contribution |
| --- | --- |
| `tester` | **Pass with reservations** on behaviour: all three findings materially fixed, eight reservations, and eight plants of its own. It reproduces the 45 census rows and their total (1123), the discovery at `Ran 2139` / `58` / `1` / `4`, the pin, the four anchor counts, the stylesheet declaration scan and the served `/launch`; it confirms no regression against base in a separate clone and lists five declared renames. Its reservations include the ones this review acts on and two it does not: that the census cannot catch a control acting on the wrong entity (proved: the wrong-entity plant leaves `test_web_controls` `19 OK`), that a control losing `class="action"` is invisible on `/ollama` (106 rows stay green), that `W10`'s id-set equality and increment tally are not rows, and that `SUITE_FLOOR` did not move |
| `itso` | A **withheld** verdict in `dev`, with thirteen reservations: the seven re-measured (`IT-01`…`IT-07`, `RS-469`…`RS-475`) and six new. The new `Critical` is `IT-08`: `pip` 26.2.1 vendors `certifi` 2026.6.17 (`.venv/Lib/site-packages/pip/_vendor/vendor.txt`), inside `GHSA-6q48-6c7w-9gw2`'s affected range, with the named root present in the bundle (`pip/_vendor/certifi/cacert.pem:2037-2039`), and neither identifier is in the tree's consultation record (`docs/dependency-advisories.md`, whose section 4 states KEV "0 entries" for a catalog it could not reach). It re-measures the pin independently and confirms the verdict is owed at it; it verifies eleven controls sound (one resolver for four children, `git`'s closed environment, the credential-free read, the five outcomes writing no byte, the closed kind set at three layers, the branch-name refusals, the CSRF pair, the escaping of this attempt's new attributes, `S1-54`'s masking, the script's `setAttribute`-only retarget, and the absence of any secret in either diff); and it supplies four normative rules (`R-A-63`…`R-A-66`) for the `spec_specialist` |
| `review` (this step) | The reconciliation against the plan, `F21`…`F23` re-decided from reddening plants, the three new findings `F24`…`F26`, ten plants of its own, the re-measurement of the census, the discovery, the pin, the anchors and the floor (`RV-23`, `RF-24`…`RF-26`, `RD-558`…`RD-566`, `RS-498`…`RS-508`) |

No required role is missing. `operator_delegate` was not consulted: phase `dev`,
`agents/team_lead.md` rule 10, and no `OD` is open.

---

## 9. What the next attempt must do

1. `F26`: make the attribution scan judge the clause beside the module, and plant
   the historical attribution with the `never` clause intact. The note's sentence
   may then stay as it stands.
2. `F24`: reload and retarget each step's catalogue in `applyToAll`, with a row
   that reddens when that call is removed — `R-OG-20.5`'s "Changing the agent
   SHALL reload the list" is what it closes.
3. `F25`: align `RD-552`'s cell with the note's tally, or state the plan's figure
   as the one the note departs from and why.
4. Re-state the figures this change moves - the five module counts, the census's
   limited rows and the four anchor counts - in the same commit, and keep
   `SUITE_FLOOR` at `1959` until the gate interpreter prints a new one.
5. Keep the thirteen increments, their order and their commit granularity. No
   increment is renumbered and none is added.
6. Leave the closed reservations alone. `RS-424`, `RS-441`, `RS-382`, `RS-390`,
   `RS-409`, `RS-444`, `RS-461`…`RS-465`, `RS-469`…`RS-475`, `RS-482`…`RS-484`
   and `RS-489`…`RS-497` were accepted with reservations in `dev`; the withheld
   ITSO verdict and `IT-08` close with a lock move and a re-issued verdict, not
   with a code change in this cycle.
7. Keep the authority untouched: no write under `spec/` or `old_spec/`, so the
   blob stays `2bdbf77` and no re-pin is triggered.
