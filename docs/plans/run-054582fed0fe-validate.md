# Validation of run `054582fed0fe` — release `v2.6.0`

Written by the orchestration console from the `validate` step, phase `dev`.
Read-only against the tree: this step wrote this record, §26–§28 of the run's
register and the two independent contributions, and nothing else. **No code and
no spec byte changed, and no approval is recorded.**

**Object.** Branch `task/orchestrator-gui-v2.6.0`, implementation base `c9d96be`,
head `5459f11` (`5459f111c4ac92a6570c234d190ff0f5742f4e2d`), worktree clean.
`git diff --name-only 1bf8b33..HEAD` = three documents, so the code under
validation is the third attempt's code head `c11037e`/`1bf8b33` and no later
commit moves it.

**Criteria validated.** The operator's scope (`R-OG-22.1`, `22.2`, `22.3`,
`22.4`, `17.1`, `20.5`, `20.6`, `20.7`, `21`, `16.5`, `12.8`, the UTF-8 questions
block, the authority amendment set and its re-pin) and the acceptance checks the
approved plan states per increment (`run-054582fed0fe-plan.md` §5), plus the two
carriers the plan makes mandatory (`W10`).

**Host of every reading.** Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`),
CPython `3.14.10`, `sqlite3` 3.54.1, no `pytest`, no Oracle driver, mode bits
reading `777` (`RS-400`). The discover-level figure is a **census, never the
release's verdict**.

**Independent roles.** Two generic subagents, each given its role id, its scope
and its exact profile path in this worktree, each instructed to read `AGENTS.md`
and that profile first: `tester` (`agents/tester.md`) and `documentalist`
(`agents/documentalist.md`). Both read-only; neither wrote a file and neither
changed git state. Their contributions are reproduced in
[`run-054582fed0fe-contributions-4.md`](run-054582fed0fe-contributions-4.md) and
summarised in §7.

---

## 1. Verdict

**`ok = false`.** Nine of the thirteen increments meet their acceptance
criteria on evidence I measured in this session. Four do not:

- **`W5` (`R-OG-20.5`, `R-A-62`) — not met.** The catalogue Refresh acts on the
  console's **first** agent instead of the step's chosen one (`F21`), and a
  listing child that never answered is reported with the empty-answer sentence
  (`F23`). It is worse than the review measured: the **served** datalist of every
  step carries the first agent's models, so a step whose agent is `codex` renders
  vibe's list before any script runs.
- **`W4` (`R-OG-17.1`) — met in part.** The read, its admission, its throttle and
  its five outcomes have rows; the clause's two remaining limbs have none: "the
  percentages appear after a page load with no click" is never joined end to end,
  and **no row asserts that no timer fires**.
- **`W8` (`R-OG-21.1`) — met in part.** The delivery module's rows are real, but
  the console's own call (`__main__.py:617` `begin_task_branch`, called at `:909`
  and `:936`) is referenced by **zero** tests: neutering it leaves 115 rows of
  three modules green, so "every launch begins by creating its branch" is proven
  by its parts and not by the whole.
- **`W10` (the carriers) — not met.** `F22` stands: three of the attempt's own
  row claims do not redden under their own plant, and the register states
  `45`/`8`/`15`/`15` anchor counts where the suite's pattern measures
  **29**/**8**/**17**/**13**. Two further `W10` acceptance items are absent:
  the operator-decision tally and "how to try them" in the task note.

The other three `F21`…`F23` limbs reported by the review are confirmed, not
refuted, and none is a closed decision, an advisory or a withheld verdict: each
is a defect the `implement` step can fix inside the approved plan (`RD-540`).
The withheld ITSO verdict (`RS-466`), the owed gate-interpreter verdict
(`RS-409`) and the owed floor (`RD-495`) are **declared debts with an owner and a
reopen condition**, so phase `dev` (`agents/team_lead.md` rule 10) records them
and does not fail this step for them (`RD-544`).

No question is returned: `dev` forbids it, and no decision here belongs to the
operator.

---

## 2. Clause by clause

| Clause | Status | Evidence measured in this step | Gap |
| --- | --- | --- | --- |
| `R-OG-22.1` (controls act) | **met** | `tests.test_web_controls` 19 `OK`: 9 pages at their declared counts, `unbound_controls == []`, the allowlist closed (`CONTROL_ALLOWLIST_OPEN = False`, expected size 0), the declared routes equal the served mutations both ways; `test_web_provider_verbs` 18 `OK` through `bridge.handle`; served `/providers`: **0** `inert-control` spans, **1** `<dialog id="confirm">`, **0** `type="password"`; three plants redden the census through the shipped function | `F21` is a bound-but-mis-targeted control on the same page: the census proves a binding, never the operand (`RS-483`) |
| `R-OG-22.2` (a failure says so) | **met** | the same 18 rows include one sanitised sentence with the service absent and the `app.js` dialog guard; the script's every failure path ends in `announce([...])` (`:355`, `:380-423`, `:466-499`) | asserted on the service and on the script, never by driving a click (no JS engine here, `RS-484`) |
| `R-OG-22.3` (pages fit) | **met**, rendering Not Tested | measured on `orchestration/web/assets/app.css` in this step: `white-space: nowrap` **0**, `text-overflow: ellipsis` **0**, `overflow-x` carriers **1** (`main`, `auto`), `overflow-wrap: anywhere` **4**, no `width`/`min-width` above 320 px (the one `min-width` is 24 px); `test_web_hygiene` 48 `OK` | the 320/768/1280 px rendering is the operator's preview (`RD-468`, `RS-390`) |
| `R-OG-17.1` (automatic reading) | **met in part** | route row `/api/providers/{id}/usage` is `POST`-only (`server.py:108`); `test_web_usage` 55 `OK` incl. `test_an_unconfirmed_usage_read_is_admitted_and_spawns_once` (`S1-50`), the interval throttle, the credentialed source making no call without a click, the resolved-executable rows and `ClosedSetTests`; `primeUsage()` defined at `app.js:466` and called at `:545` on every load; the seven-row form table regenerated by `test_carrier_figures.UsageFormTableTests` | **no row for "no timer fires"** (0 hits for `setInterval`/timer in `tests/`), and the load's own numbers reach the page on the **next** load, so "renders after a page load with no click" is unjoined (`RS-485`) |
| `R-OG-20.5` (measured catalogue in a combo box) | **not met** | the datalist, the reading time, the agent-change reload and the posted-value `400` all pass; `test_web_launch` 51 `OK` | **`F21`**: see §4.1. `F23`: see §4.3 |
| `R-OG-20.6` (closed section) | **met** | rendered in this step: `<details>` **1**, `open` **0**, `<summary>Models per role (optional, <span data-role-count="0">0</span> set)</summary>`; `test_web_launch.RoleSectionTests` green | — |
| `R-OG-20.7` (a pair per role) | **met** | `state.py:97` `ROLE_PAIR_CAPABLE`, `:104` `role_pair_refusal`, `:378` refusal; `test_orchestration_choices` 33 `OK` with the command-line and form limbs in **separate** rows; the run page's `table.role-pairs` at `server.py:610` | the pair is conveyed, not enforced (`RS-382`) |
| `R-OG-21` (a branch per request) | **met in part** | `delivery.create_task_branch` at `:219` with the refusal order and the resolved default; `test_orchestration_task_branch` 32 `OK`; the served field is `id="launch-branch"` and the run page's `branch_line` at `:568`; `runs.branch`/`branch_source`/`checkout` migrated | **the console's own call has no row** (`RS-486`): `begin_task_branch` is referenced by 0 tests |
| `R-OG-16.5` (a stop never stays pending) | **met** | `views.run_state` `:237-247` derives `stopped` for a paused run whose worker is not live, through `worker_is_live` → `heartbeat_is_fresh` (`views.py:273`), and the read writes nothing; `test_web_routes.StopNeverPendingTests` 34 `OK` | the "same request" row asserts the stored status, the word is proved by the neighbouring row |
| `R-OG-12.8` (seven cards always) | **met** | `test_web_providers` 34 `OK` (`:154`, `:555`); one executable literal `views_json.PROVIDER_EXECUTABLES` (`:205`) with detection and both argv tables deriving from it (`F18`) | "how to install it" is asserted on the card dict, not in the served HTML |
| `R-A-24` (UTF-8 questions block) | **met** | `test_orchestration_questions` 45 `OK` | — |
| `S1-50`…`S1-56`, `R-A-61`, `R-A-62` (authority write) | **met** | gate modules green (§6); the pin re-measured, see §6 | the ITSO verdict at that blob is owed (`RS-466`) |

---

## 3. Increment by increment (the plan's §5 checks)

| # | Clause | Verdict | Note |
| --- | --- | --- | --- |
| `W0` | `R-OG-22.4` | **met** | census in the suite, 19 rows, three plants, closed-set route equality, the allowlist empty |
| `W1a` | `S1-50`…`S1-56` | **met** | 44 `OK` in `test_spec_truthup`, 23 in `test_spec_blob_pin`; `LAST_S1_ITEM`/`LAST_REQUIREMENT` at the declared values |
| `W1b` | the pin pair | **met** | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, named by `pins.py:31-33`, identical on disk |
| `W1c` | `R-A-24`, `S1-54` | **met** | 45 `OK`; the ASCII fold is a declared exception for that block alone |
| `W2` | `R-OG-22.1`, `22.2` | **met** | 18 verb rows; no inert control; one dialog; no password field |
| `W3` | `R-OG-22.3` | **met** | the declaration scan above; rendering Not Tested |
| `W4` | `R-OG-17.1` | **not met in full** | the read is delivered and rowed; the two limbs of §2's row have no row |
| `W5` | `R-OG-20.5`, `R-A-62` | **not met** | `F21`, `F23` |
| `W6` | `R-OG-20.7` | **met** | record, conveyance, run page, incapable limb |
| `W7` | `R-OG-20.6` | **met** | closed section, count, focus and target rules |
| `W8` | `R-OG-21` | **not met in full** | the module is proved, the console's call is not |
| `W9` | `R-OG-16.5`, `12.8` | **met** | derived word, seven cards, one executable literal |
| `W10` | the carriers and the gate | **not met** | `F22`; the decision tally and "how to try them" absent (§5) |

---

## 4. The defects that fail this validation

Each is an instance of a class the plan's own §9 names. Each was **measured in
this step**, in a copy outside the worktree where a plant was needed.

### 4.1 `F21` — the Refresh measures the first agent (`R-OG-20.5`, `W5`)

`orchestration/web/server.py:803` computes one `kind = agents[0][0]` outside the
step loop and uses it for every step's `measured`, its `data-name` (`:831`) and
its `data-route` (`:833`). Rendered here with two sidecars (`vibe` → `vibe-big`,
`codex` → `codex-mini`), the served body carries:

```
refresh buttons (name, step): [('vibe','plan'), ('vibe','plan-review'), ('vibe','implement'), ('vibe','review'), ('vibe','validate')]
routes: ['/api/catalogue/vibe/action']
datalists: models-plan -> <option value="vibe-big">, models-plan-review -> <option value="vibe-big">
```

while each step's `<select … data-choice="agent">` offers `vibe` and `codex`.
`app.js:155` takes `pending.name` from `data-name` and `:380-392` posts
`/api/catalogue/<data-name>/action`, then fills **that step** from the reply, so
a step set to `codex` receives vibe's models and vibe's reading time. A plant
hard-coding another kind at `:831`/`:833` leaves `test_web_controls` +
`test_web_launch` at 70 `OK`: nothing guards it. The review's own anchor for this
finding (`server.py:795`) resolves to `role_agents[0][1] if role_agents`, not to
the line; the correct anchor is `:803-804` (`RS-482`).

### 4.2 `F22` — three row claims do not redden, and one figure is not the tree's

Measured here, three plants, each reverting a fix the note certifies:

| Plant | Reverts | Result |
| --- | --- | --- |
| `docs/design/as-built/launch-surface.md`: `` `744:def render_launch_page` `` → `` `670:…` `` and `` `Ran 70 tests` `` → `` `Ran 29 tests` `` | `F17` | `tests.test_design_asbuilt` `Ran 31` — **`OK`**, so the claim is unguarded |
| the note's `test_orchestration_delivery` row → "collects and passes standalone", and the release's attribution → `test_web_choices` | `F19` | `tests.test_carrier_figures` `Ran 40` — **`OK`** (the one error in the paired run is the copy's missing git history, not the plant) |
| `bridge.spawnable_executable` → `return name` | `F16` | `tests.test_web_usage` + `tests.test_orchestration_task_branch` `Ran 87`, `FAILED (failures=1)` — the shadowing-stub row only; `:229`, `:239`, `:448` and the three `GitChildTests` stay green under the module-wide patch at `test_web_usage.py:82-97` |

The note's sentence that this contradicts is
`docs/tasks/orchestrator-gui-v2.6.0.md:189-191`: "All nine are fixed in commit
`c11037e`, and every row below names the test that reddens when its fix is
removed."

The count limb, measured with the suite's own pattern
(`[\w/]+\.py:(?:\d+)(?:-\d+)?`): the note **29**, the release **8**,
`CHANGELOG` **17**, the register **13** — against `45` / `8` / `15` / `15` in the
register's §22 row, so three of four are wrong in the table that certifies the
anchor work. No row regenerates those four counts
(`CitationAnchorTests` proves existence per document, not the count).

### 4.3 `F23` — one sentence for two listing outcomes (`R-A-62`, `R-OG-20.5`)

`bridge.py:1573-1583`: `LISTING_FAILED` is returned for a child that could not be
spawned, for a child that never answered (`subprocess.TimeoutExpired`) **and** for
an answer naming no model, and the `else` branch assigns
`REFUSAL_LISTING_EMPTY` ("answered no model") to all three. A timeout therefore
tells the operator the agent answered when it did not, which is exactly what
`R-OG-20.5`'s "the field SHALL say why" forbids. `REFUSAL_LISTING_FAILED` exists
but is reachable only through `LISTING_STATUS`.

### 4.4 The two clauses whose Check is satisfied by parts, not by the whole

- **`R-OG-21.1`**: `orchestration/__main__.py:617` `begin_task_branch` is called
  at `:909` and `:936` and referenced by **no** test (`grep -rln begin_task_branch
  tests/*.py` → empty). Neutering it to `return None` leaves
  `test_orchestration_task_branch` + `test_orchestration_phase` +
  `test_web_launch` (115 rows) green, and no test runs `git init`, so "a launch on
  a stub repository" is a stubbed git object rather than a launcher.
- **`R-OG-17.1`**: no row asserts that no timer fires (0 hits for
  `setInterval`/timer under `tests/`), and the load's numbers reach the page on
  the following load (`app.js:466-499` rewrites the note; the gauges are read
  from the stored sidecar when the page renders), so the Check's "renders its
  percentages and reset dates after a page load with no click" is unjoined.

---

## 5. Task note and version document, for the approved scope

The two carriers exist and are substantial — the task note 362 lines, the release
document 249 lines — and both describe the delivered scope, the verification they
were written against and their known limitations (14 and 8 bullets). Against the
plan's `W10` acceptance and `AGENTS.md`'s documentation rule, four items are
missing or false:

1. **Neither carrier records the review that is blocking the release.** `F21`,
   `F22` and `F23` appear **0** times in both; the release's newest review is the
   second one, and its `State` section says only "Prepared, not delivered".
2. **Fourteen statements are falsified by those three defects**, measured
   sentence by sentence by the `documentalist` (§7). By `F21`, five: the
   combo-box bullet `docs/releases/v2.6.0.md:23-26`, the "Refresh models keeps the
   list" paragraph `:161-164`, `CHANGELOG.md:241-243`, the note's `W5` State word
   `delivered`, and the design-corpus row `docs/design/component-inventory.md:83`.
   By `F22`, six: the note's "every row below reddens" `:189-191`, its `F16`,
   `F17` and `F19` rows `:199-202`, the release's "each names its row" `:70`, and
   the register's anchor row `:462`. By `F23`, three:
   `docs/releases/v2.6.0.md:165-169`, the note `:207-210`, `CHANGELOG.md:254-257`.
   The as-built record's own `data-name="<kind>"` claim is the same class: the
   build emits `vibe` five times.
3. **The operator-decision tally the plan's `W10` requires is absent** from all
   four carriers ("5 applied / 3 recorded": 0 hits), while the operator's block
   carries eight decisions.
4. **"How to try them" is absent from the task note** (`AGENTS.md`: the note
   records "the user-visible changes, how to try them, the available verification
   evidence, and known limitations"); 0 runnable console invocations. The release
   document has the runbook (`:81-107`), which is not where the rule puts it.

Declared debts, recorded and **not** added to the remaining list because `dev`
closes them with an owner and a reopen condition: the release's verdict at the
gate interpreter (`RS-409`, `RD-495` — so `SUITE_FLOOR` stays `1959` and
`SUITE_HISTORY` carries no `v2.6.0` reading, deliberately), the ITSO verdict at
the blob (`RS-466`), the as-built pages' unguarded figures (`RS-478`), and
`docs/README.md` not yet indexing `v2.6.0` (`RS-487`).

---

## 6. The readings of this step

Every figure states its host, interpreter and filesystem (`RD-481`).

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery at `5459f11` | `Ran 2115`, `FAILED (failures=58, errors=1, skipped=4)`, 239.2 s | `python3 -m unittest discover -s tests < /dev/null`; the 59 red rows are the nine host-limited families, and the figure equals the review's at `1bf8b33`, whose code is this code |
| The gate modules | 23 + 44 + 40 + 3 + 24 + 7 + 6 = **147** `OK` | `test_spec_blob_pin`, `test_spec_truthup`, `test_carrier_figures`, `test_v250_floor`, `test_release_docs`, `test_orchestration_module_manifest`, `test_spec_authority`, run by name; `test_static_scans` **16** `OK` under `cd tests && python3 -m unittest test_static_scans` (`RS-395`'s class) |
| The 20 modules of the delivered scope | **651** rows, every module `OK` | `tests.test_web_controls` 19, `test_web_hygiene` 48, `test_web_provider_verbs` 18, `test_web_launch` 51, `test_web_usage` 55, `test_orchestration_task_branch` 32, `test_orchestration_choices` 33, `test_orchestration_questions` 45, `test_design_asbuilt` 31, `test_design_checklist` 52, `test_web_providers` 34, `test_web_read_api` 45, `test_web_pages` 39, `test_web_themes` 12, `test_web_profiles` 24, `test_web_transcript` 32, `test_web_routes` 34, `test_web_reader` 26, `test_web_choices` 7, `test_web_limbs` 14 |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116`, 4993 lines, `pins.verdict()` = `pinned` | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`; `pins.py:31-33` names the three values |
| The carriers' anchors | note **29**, release **8**, `CHANGELOG` **17**, register **13**, every one resolving | the suite's own pattern, applied to each document at this head |
| The stylesheet | 0 `nowrap`, 0 `ellipsis`, 1 `overflow-x` carrier (`main`, `auto`), 4 `overflow-wrap: anywhere`, no width above 320 px | `orchestration/web/assets/app.css`, scanned in this step |
| The rendered `/launch` | 5 `Refresh models` buttons, each `data-name="vibe"` and `/api/catalogue/vibe/action`; 5 datalists carrying vibe's models; 1 `<details>`, no `open`, count on the summary; `id="launch-branch"` present | `server.render_launch_page(...)` in process, with two sidecars planted in a temporary root |
| The worktree | clean at `5459f11`; no byte under `spec/` or `old_spec/` moved by this step | `git status --porcelain` empty before and after |

### The plants this step ran, in copies outside the worktree

| Plant | Reverts | Result |
| --- | --- | --- |
| the as-built record's line and `Ran N` | `F17` | `test_design_asbuilt` 31 — `OK`, unguarded |
| the note's delivery row and the release's attribution | `F19` | `test_carrier_figures` 40 — `OK`, unguarded |
| `spawnable_executable` → `return name` | `F16` | `test_web_usage` + `test_orchestration_task_branch` `Ran 87`, `FAILED (failures=1)`, one row of six |

Each was applied to a `git archive HEAD` copy under `/tmp`, never in this
worktree; no plant is committed.

---

## 7. The two independent contributions

| Role | Contribution |
| --- | --- |
| `tester` | **Withholds a testing approval** with five reservations. Verified with gaps: `R-OG-22.2`, `R-OG-21.2`, `R-OG-21.3`, `R-OG-16.5`, `R-OG-12.8`; verified in part: `R-OG-22.1`, `R-OG-17.1`, `R-OG-21.1`. Confirmed all three reported defects: the five Refresh buttons name one agent (with a plant proving nothing guards it), the never-answered child takes the empty-answer sentence (probed with a stub `TimeoutExpired`), and the as-built figures stay green (three figures falsified, 123 rows `OK`). Its two new findings — the unguarded `begin_task_branch`, and the missing timer and joined-render limbs of `R-OG-17.1` — are §4.4 above, re-measured by this step |
| `documentalist` | **Withholds documentation approval** at `5459f11`: the release document is structurally complete (scope, verification, upgrade note, limitations) and all 67 anchors across the four carriers resolve, but 13 sentences plus one design-corpus row are falsified by `F21`…`F23`, neither reader-facing carrier records the blocking review, and two `W10` rows (the verdict/floor and the decision tally) do not exist. Measured the anchor counts independently (29/8/17/13 against 45/8/15/15) and the missing "how to try them" limb (§5) |
| `validate` (this step) | The clause and increment verdicts of §2 and §3, the four failing increments, three plants of its own, the re-measured pin, census, gate and stylesheet, the anchor correction of `F21`'s citation, and the register's `RD-540`…`RD-545`, `RS-482`…`RS-489` |

No required role is missing. `operator_delegate` was not consulted: no `OD` is
open, and rule 10 forbids returning a question in `dev`.

---

## 8. What `implement` must deliver next

The console continues with `implement` while its list is not empty
(`orchestration/backends.py`, `REMAINING_PREFIX`). The increments that still owe
acceptance evidence:

1. **`W5` — `R-OG-20.5`/`R-A-62`.** Make the Refresh act on the step's chosen
   agent (derive the kind at action time from `[data-catalogue="<step>"]`, or drop
   the per-step button in favour of the step's own reload), render each step's
   datalist from its own agent, and add the two-kind paired row: two agents with
   distinct catalogues, the second step set to the second agent, one Refresh, that
   step's list and reading time asserted as its own. Then one reason sentence per
   listing outcome — a child that never answered says so, with its status or its
   timeout; only an answer with no model uses the empty sentence — with one row
   per sentence.
2. **`W4` — `R-OG-17.1`.** A row that joins the stub CLI's report to the numbers a
   page load renders, and a row that no timer fires.
3. **`W8` — `R-OG-21.1`.** A row that drives the console's own call
   (`begin_task_branch` reached from `main()` against a stub repository, or the
   seam called from `__main__`), so neutering the wiring reddens.
4. **`W10` — the carriers.** A row that reddens for `F16`'s resolver, `F17`'s
   as-built figures and `F19`'s two sentences (lift the module-wide patch, read
   the as-built figures back, assert the two corrected claims); a row that
   regenerates the four anchor counts; the corrected counts in the register; the
   third review's findings recorded in the note, the release document and
   `CHANGELOG`; the operator-decision tally; and "how to try them" in the task
   note. Each sentence §5 lists becomes true or is narrowed to what a row proves.

The thirteen increments, their order and their commit granularity stand: this
validation asks for four increments' evidence to be completed, not for a rewrite.
