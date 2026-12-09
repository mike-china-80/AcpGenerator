# Review of run `054582fed0fe`, fifth attempt — release `v2.6.0`

Written by the orchestration console from the `review` step, phase `dev`.
Read-only against the working tree: this step wrote this record, the run's
register and the two independent contributions, and nothing else. **No code and
no spec byte changed, and no approval is recorded.**

**Object under review.** Branch `task/orchestrator-gui-v2.6.0`, implementation
base `c9d96be`, head `05d4156` (`05d41565402f16bed5aa054c13749211bdb64632`),
worktree clean (`git status --porcelain` empty). `git diff c9d96be..HEAD`:
65 files, +12441/−618, **28 commits**. **The object of this review is the fifth
attempt**: `git diff 38d058f..HEAD` = 8 files, +539/−54 — `app.js`, the two test
modules, and the seven carriers the fix commit re-states. No file under `spec/`
or `old_spec/` is among them (`git diff --name-only 38d058f..HEAD -- spec/
old_spec/` is empty), so the pin stays at `2bdbf77`.

**Approved plan.** [`run-054582fed0fe-plan.md`](run-054582fed0fe-plan.md) §1
(scope), §2 (increments), §4 (the authority write), §5 (per-increment acceptance
checks), §9 (the defect classes), §10 (what it does not claim).

**Findings under test.** `F24`…`F26` of
[`run-054582fed0fe-review-4.md`](run-054582fed0fe-review-4.md) §4, and `F27`,
which the `documentalist` found inside the same commit (a carrier's `Ran 74`
where the runner collects 75).

**Independent roles.** Two generic subagents were dispatched, each given its role
id, its scope and its exact profile path in this worktree, and each instructed to
read `AGENTS.md` and that profile before acting: `tester` (`agents/tester.md`) and
`itso` (`agents/itso.md`). Both read-only; neither wrote a file in the repository
and neither changed git state. Their contributions are reproduced as delivered in
[`run-054582fed0fe-contributions-6.md`](run-054582fed0fe-contributions-6.md) and
summarised in §6.

**Host of every reading below.** Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10` from
`/home/mike/.venvs/acpgen/bin/python3` (`acpgen` 2.6.0 metadata present, no
`pytest`, no Oracle driver), mode bits reading `777` whatever a file says
(`RS-400`). The discover-level figure is a **census, never the release's
verdict**.

---

## 1. Verdict

**Approved, with reservations.** `RV-24`: **approved**, no new `RF`.

All four findings of the fourth review are **closed as defects**, and I decided
that by restoring each historical defect in a copy of the tree and watching the
named row go red, then by removing each half of a fix and watching it go red
again — not by reading the claim:

| Finding | The plant this step ran | Result |
| --- | --- | --- |
| `F24` — the one default changed an agent without reloading that step's list | `reloadCatalogue(control);` removed from `applyToAll`'s body (`app.js:327`) | `test_web_launch` `Ran 56`, `FAILED (failures=1)`, `['the default reloads no catalogue'] != []` |
| `F24`, second limb — the Refresh left behind | `retargetCatalogue(step, control.value);` removed from `reloadCatalogue` | `Ran 56`, `FAILED (failures=1)`, `['retargetCatalogue(step, control.value);', "the step's Refresh is not retargeted"] != []` |
| `F25` — the register restated the plan's tally | `RD-552` back to `**5 applied, 3 carried, 0 recorded, 0 not applicable**` | `DecisionTallyTests` `Ran 2`, `FAILED (failures=2)`, `+ (5, 3, 0, 0) … : the register contradicts both carriers` |
| `F26` — the attribution scan could not redden for its own defect | the release document's `R-OG-20.7` row attributed to `test_web_choices`, **its `never` clause intact** | `AttributionTests` `Ran 3`, `FAILED (failures=2)` — where the fourth review measured `Ran 3`, **`OK`** for the same plant |
| `F27` — a carrier printed the old runner count | `CHANGELOG`'s `Ran 75` back to `Ran 74` | `RecordedRunnerFigureTests` `Ran 2`, `FAILED (failures=1)`, `74 != 75 : CHANGELOG.md states 74 for ('test_web_launch', 'test_web_controls')` |

No module gained a failure relative to the merge base (§4), the pin holds, and
every figure the commit moves is re-stated in the same commit (§5). The
reservations that remain are named in §7; none is a defect the `implement` step
can fix inside the approved plan, and the two independent roles' own concerns are
dispositioned in §6.

---

## 2. What each fix does, and what it does not do

**`F24` is fixed in production code, not only in a row.**
`reloadCatalogue(control)` (`orchestration/web/assets/app.js:299-306`) reads the
step from `data-catalogue`, then calls `retargetCatalogue(step, control.value)`
and `loadCatalogue(step, control.value)`; `applyToAll` calls it for every agent
picker it writes, after the write (`:308-332`, the call at `:327`). The reload is the **read** route
(`GET /api/catalogue/<id>`), never the Refresh action, so the default spawns no
listing child (`RD-568`). The served markup gives every step's picker its
`data-catalogue` (`orchestration/web/server.py:831`), so the call reaches the four
steps the default writes.

**`F26` is fixed by judging the clause, not the line.**
`AttributionTests.misleading` splits on cell, clause and sentence
(`tests/test_carrier_figures.py:76-83`), joins wrapped lines first, and reads an
attribution in exactly two shapes (`:914-948`): a module followed by a
parenthesised clause list holding the id, or a module named after the id; a
mention a negation governs is the only exempt one. The plant now restores the
historical defect **with** its denial intact, on both documents that state the
correction (`:997-1020`) — the shape that survived the previous scan.

**`F25` is fixed in the carrier and read by one predicate.**
`RD-552` states the note's four-way tally and names the plan's pair as the figure
the note departs from, with the reason
(`docs/tasks/run-054582fed0fe-decisions.md:621`). `DecisionTallyTests` reads the
note's digits, the release document's words and the register's digits through one
`tally_of` (`tests/test_carrier_figures.py:1023-1050`), asserts the three agree
and that the four outcomes sum to eight.

**`F27` is fixed and the class is closed.** The note, `CHANGELOG` and the
as-built record now print `Ran 75`, and `RecordedRunnerFigureTests` compares every
`Ran N` a live carrier prints for a named module list with what the runner
collects (`:1099-1150`); the register is deliberately outside it, because it
states each attempt's own reading scoped to the revision it was taken at.

**What none of them does.** `F24`'s row is a source predicate: it reads
`applyToAll`'s own body and its order against the write, and cannot prove the
click, the network answer, the datalist or the rendering. `F26`'s scan reads two
shapes and two documents, so a third shape passes. Neither limit is new and both
are reservations (`RS-522`, `RS-523`), not silent claims: the note states the
first in its own words.

---

## 3. The reconciliation against the approved plan

The plan's thirteen increments are all delivered, in the plan's order, with no
renumbering and none added. The four the validation once left owing evidence
(`W4`, `W5`, `W8`, `W10`) and the three the plan-review put behind them (`W1a`,
`W1b`, `W1c`) landed in the commits named in the note's landing table; the
authority write is `2bdbf77`, the re-pin `fcd8cc5`, the UTF-8 questions block
`4300a75`, the task branch `e0f4ba9`.

| Priority (operator's order) | Clause | The increment | Evidence in this tree |
| --- | --- | --- | --- |
| 1 | `R-OG-22.1` the Providers buttons do nothing | `W2` | `test_web_provider_verbs` 18 rows through `bridge.handle`, one per verb, each asserting request, sidecar, one `audit` row and the card (`F5`); the census of `R-OG-22.4` reddens on an unbound control (`test_web_controls`, measured by the tester's plant P5) |
| 2 | `R-OG-22.3` no sideways scroll | `W3` | `test_web_hygiene` 48 rows, the planted `nowrap` going through the scan; the three-width rendering is **Not Tested** by design (`RD-468`) |
| 3 | `R-OG-17.1` the read on every load | `W4` | one resolver for every child (`ShippedResolverTests`), the rendered reading joined to the read (`JoinedRenderTests`), no timer (`NoTimerTests`); the rendered read itself stays a reservation (`RD-562`) |
| 4 | `R-OG-20.5` measure each agent's catalogue | `W5` | `CatalogueTests` (per step, its own agent, its own list and time), `ApplyToAllTests` (the default now reloads), the launch refusing a model outside the list (`F1`), a failed read keeping the catalogue (`F14`) |
| 5 | `R-OG-20.6` a closed section per role | `W7` | `RoleSectionTests` closed on load, count visible, one row per role, an untouched launch sending nothing; `RoleChoiceTests` storage side |
| 6 | `R-OG-20.7` a role's own pair | `W6` | `RoleChoiceTests` (stored, one `Error: ` line for a client that cannot, the run page's own table), the attribution row now clause-wise |
| 7 | `R-OG-21` a task branch per request | `W8` | `test_orchestration_task_branch` 34 rows, including the console's own call (`ConsoleWiringTests`) and `git check-ref-format --branch` before the fetch (`F4`) |

The authority is amended where the old spec forbade what these clauses ask:
`S1-50`…`S1-56`, `R-A-61` and `R-A-62` at `2bdbf77`, `pins.verdict()` =
`pinned`, no write under `spec/` or `old_spec/` in this attempt.

---

## 4. The regression question, and the one figure that looked wrong

**No module gained a red row.** Two independent lines, in two workspaces:

| Where | Base `c9d96be` | Head `05d4156` | Delta |
| --- | --- | --- | --- |
| This worktree (`/mnt/c/DEV/AcpGenerator`) | the run's own record: `Ran 1957`, `58`/`1`/`4` | **measured here**: `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`, 250.124 s | +187 rows, same profile |
| A fresh clone (`/home/mike/.cache/acpgen-review/rv5`) | **measured here**: `Ran 1957`, `FAILED (failures=59, errors=1, skipped=5)`, 137.9 s | **measured here**: `Ran 2144`, `FAILED (failures=59, errors=1, skipped=5)`, 140.1 s | +187 rows, same profile |

The `tester` compared the failure **names** at both commits in its own clone and
found the red set identical modulo one random run id inside a subtest label
(`test_acpgen_discovery_live` 24, `test_web_gate` 10, `test_web_security` 8,
`test_acpgen_deploy_dryrun` 8+1, `test_web_server` 3,
`test_orchestration_sandbox` 3, `test_web_service` 1, `test_web_runtime` 1,
`test_suite_size` 1).

**The figure that looked wrong, and why it is not.** The `tester` returned `D1`
against the register's profile: it measured `59`/`1`/`5` where the register states
`58`/`1`/`4`. Its own reading proves the cause is the workspace, not the commit —
and the two readings above show it directly: **in one workspace, base and head
print the same profile; across workspaces, the profile moves by one failure and
one skip.** The fresh clone is the setting in which `test_runner_parity` skips
(no `pytest`), which makes `test_suite_size`'s collection row red as the 59th, and
adds the packaging skip; the worktree, which carries `.venv/` and the editable
distribution, is the setting the register's figures were taken in. The register's
figure reproduces exactly where it was taken, and the `Ran` figure — the one a
release quotes — is identical in both settings. **`D1` is therefore not sustained
as a defect**; what remains is the scope question `RS-527` records: a carrier
should state the workspace with the interpreter, because its profile is a property
of both.

---

## 5. Figures re-measured

| Reading | Figure measured here | Provenance |
| --- | --- | --- |
| The modules this attempt moves | `test_web_launch` **56**, `test_carrier_figures` **49**, `test_design_asbuilt` **36**, each `OK`; at `38d058f` the same modules carry 55 / 45 / 36 | `python3 -m unittest tests.<module>` |
| The operator's five priority modules | `test_web_controls` 19, `test_web_hygiene` 48, `test_web_provider_verbs` 18, `test_web_usage` 63, `test_web_launch` 56, `test_web_read_api` 45, `test_orchestration_task_branch` 34, `test_orchestration_questions` 45, `test_orchestration_choices` 33, `test_web_providers` 34 — every one `OK` | the same, one process per module |
| The census table | 45 rows, summing **1128**, every row equal to its module's own census, its runner count and the verdict word (`CensusTableFigureTests`, `ReleaseDocumentFigureTests`) | the table read mechanically, not by eye |
| The carriers' anchors | the note **32**, the release document **11**, `CHANGELOG` **19**, this register **17** | `grep -oE '[A-Za-z0-9_/]+\.py:[0-9]+(-[0-9]+)?'`, the suite's own pattern, per document |
| The as-built record's shipped half | `Ran 75 tests` = `test_web_launch` 56 + `test_web_controls` 19 | both modules run in one process |
| The as-built record's anchors | `app.js` 674/676 and 335/345/347; `server.py` 803/805/874/876/935/610/586/560; eleven theme rows | `FigureClaimTests` reads each back from the tree (`test_design_asbuilt` `Ran 36`, `OK`) |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`; `git diff --name-only 38d058f..HEAD -- spec/ old_spec/` names none | `tests.test_spec_blob_pin` `Ran 23`, `OK`, and the module's own verdict |
| The floor | `SUITE_FLOOR` 1959, untouched by this attempt, verdict **owed** at the gate interpreter | `tests/support/contracts.py`, `tests.test_v250_floor` |
| The plan's own tails | `docs/tasks/run-054582fed0fe-decisions.md` ids continue with no duplicate (`RD-567`…`RD-575`, `RS-511`…`RS-521`), and this step continues them | a duplicate scan over the register's row starts |

---

## 6. The two independent contributions, and where this step departs from them

| Role | Delivered | This step's disposition |
| --- | --- | --- |
| `tester` | **Pass with reservations** on behaviour: `F24`…`F27` materially closed, fourteen plants of its own (including `P3c`, the same defect passing under the pre-fix module, and `P7`, the shipped functions executed against a stub DOM — 5 reads / 5 retargets / 5×2 options at this head, 0 / 0 / 0 at `38d058f`), 401 rows across ten modules `OK`, no module red against base, every figure reproduced except the suite profile | Accepted, including its behaviour evidence. Its `D1` is **not sustained** as a defect (§4) and becomes `RS-527`; its `R1`…`R8` are carried into §7 as `RS-522`…`RS-529`. Its `R5` (`R-OG-20.6`'s blank-role limb) is carried as a reservation, not returned as a finding: the approved plan's `W7` check list (`run-054582fed0fe-plan.md:57`) omits that limb, so a row for it is not a defect inside the approved plan, and the carrier's own claim ("leaving the section closed is a complete launch: the roles consulted inside each step use that step's pair", `docs/releases/v2.6.0.md:98-99`) is evidenced by two rows (`test_a_launch_that_names_no_role_sends_no_role_choice`, `test_a_run_with_no_role_adds_no_block`) |
| `itso` | A **withheld** verdict in `dev`, sixteen properties verified (`P1`…`P16`), six sources consulted with three named gaps, and thirteen reservations — `IT-08` (Critical, `pip` 26.2.1's vendored `certifi` 2026.6.17 inside `GHSA-6q48-6c7w-9gw2`), `IT-19` (the reopen condition names the tool, not the vendored library), `IT-15` (a hygiene row that names an enumeration it does not perform), `IT-14`/`IT-17` (two `spec/` clarifications), `IT-18` (four rules the previous review handed over are still not in the authority) and seven it re-measures unchanged | Accepted as the release's standing security position. A withheld verdict does not fail a `dev` step (`agents/team_lead.md` rule 10, `RS-517`); every reservation becomes an `RS` row with its owner, and `IT-08`'s reopen condition is restated as this review's own reading (`RS-530`) so the Critical cannot close on a proxy. `IT-15` is confirmed here: `tests/test_web_hygiene.py:357-361` asserts three substrings present and one absent, and was already in that shape at the base `c9d96be` (`tests/test_web_hygiene.py:328` there), so it is a reservation against the release, not a defect this attempt introduced |
| `review` (this step) | The five plants of §1, the two regression readings of §4, the figures of §5, and the disposition above (`RV-24`, `RD-576`…`RD-586`, `RS-522`…`RS-532`) | — |

No required role is missing. `operator_delegate` was not consulted: phase `dev`,
`agents/team_lead.md` rule 10, and no `OD` is open.

---

## 7. What remains, and what the next attempt owes

None of these blocks this step. Each is a reservation with an owner and a reopen
condition, recorded in the register (`RS-522`…`RS-532`).

1. **`IT-08` still withholds the release in `prod`**, and only a lock move closes
   it. `RS-506`'s condition is restated against the vendored `certifi`, not the
   `pip` version, so it cannot close on a proxy.
2. **The attribution scan reads two shapes** (`RS-522`), the **reload row is a
   source predicate** (`RS-523`), and **the tick of "apply to all" repaints
   nothing until Launch** (`RS-524`): the first two are the price of a host with
   no browser and no DOM runner, the third is a product-designer question about
   `R-OG-22.1`'s "visible outcome".
3. **`R-OG-20.6`'s blank-role limb is stated, not demonstrated** (`RS-525`), and
   **`R-OG-22.3`'s rendering remains the operator's preview** (`RS-526`).
4. **A suite profile is a property of the workspace and the interpreter together**
   (`RS-527`): the carriers should say which, as they already do for the
   interpreter.
5. **The census covers 45 of 73 test modules** and no carrier states that scope
   (`RS-528`); **`/tmp` is reaped mid-run on this host** and the note's "How to try
   them" still seeds it (`RS-529`).
6. **The four `spec/` items the ITSO hands over** (`RS-531`: `R-A-67`, `R-OG-8.1`'s
   enumeration sentence, `R-A-62`'s refresh-only spawning, and the `R-A-63`…`R-A-66`
   pin the previous review's rules await) go to the `spec_specialist` at the next
   authority write, through the approval gate.
7. **The authority stays untouched** by this step: no write under `spec/` or
   `old_spec/`, so the blob stays `2bdbf77` and no re-pin is triggered.

The thirteen increments stay as delivered, in their order and their commit
granularity. No increment is renumbered, none is added, and nothing already
accepted in `dev` is reopened by this review.
