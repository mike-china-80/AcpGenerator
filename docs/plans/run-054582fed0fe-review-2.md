# Review of run `054582fed0fe`, second attempt — release `v2.6.0`

Written by the orchestration console from the `review` step, phase `dev`.
Read-only against the working tree: this step wrote this record, the run's
register and the two independent contributions, and nothing else. **No code and no
spec byte changed, and no approval is recorded.**

**Object under review.** Branch `task/orchestrator-gui-v2.6.0`, implementation base
`c9d96be`, head `936eadc` (`936eadc86bc88c1d086dcc34558d30af7ce26f70`), worktree
clean (`git status --porcelain` empty). `git diff c9d96be..HEAD`: 67 files,
+7120/−470, 19 commits — thirteen increments, three carrier commits, one plan
commit, one plan-review commit, one review commit, and `eafc0f4`, which this run did
not author (`RD-498`). The fix commit `936eadc` is the object: 18 files,
+1660/−126.

**Approved plan.** [`run-054582fed0fe-plan.md`](run-054582fed0fe-plan.md) §1
(scope), §2 (increments), §4 (the authority write), §5 (per-increment acceptance
checks), §9 (the defect classes), §10 (what it does not claim).

**Findings under test.** `F1`…`F11` of
[`run-054582fed0fe-review.md`](run-054582fed0fe-review.md) §4, the first attempt's
eleven blocking findings.

**Independent roles.** Two generic subagents were dispatched, each given its role
id, its scope and its exact profile path in this worktree, and each instructed to
read `AGENTS.md` and that profile before acting: `tester` (`agents/tester.md`) and
`itso` (`agents/itso.md`). Both read-only; neither wrote a file in the repository
and neither changed git state. Their contributions are recorded as delivered in
[`run-054582fed0fe-contributions-2.md`](run-054582fed0fe-contributions-2.md) and
summarised in §8.

**Host of every reading below.** Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10`, `sqlite3` 3.54.1, 24
cores, no `pytest`, no Oracle driver, mode bits reading `777`/`0700` whatever a
file says (`RS-400`). A census, never the release's verdict.

---

## 1. Verdict

**Not approved.** `RV-22`: **not approved**, with findings `RF-23` = `F12`…`F20`
of §4.

The eleven findings of the first attempt are **really closed**. Each was re-run by
both roles, each row reddens under a mutant applied independently in a copy of the
tree, and the behaviour behind each was driven by hand: the posted-model refusal
(`F1`), the listing child's exit status and absolute resolution (`F2`, `F3`),
`git check-ref-format` and the two-creation concurrency limb (`F4`), eighteen
provider-verb rows (`F5`), the per-provider usage record (`F6`), the restored
`v2.5.0` carriers (`F7`), the floor stated as the floor (`F8`), the census as one
function with its plants (`F9`), the closed catalogue kind on three tiers (`F10`),
and the out-of-scope profile row (`F11`). Nothing in this review asks for a rewrite:
thirteen increments, their order and their commit granularity stand.

**Nine findings block** (`F12`…`F20`). Seven are defects the `implement` step can
fix inside the approved plan; two are incomplete deliverables the plan names
increment by increment. Three of them are the release's *own* defect class — a
served control that does nothing, or does the wrong thing — on the operator's first
priorities:

- `F12`: the launch page's **Branch field never reaches the service**; `R-OG-21.1`'s
  "or from a Branch field" limb is dead, and no row asserts that the value travels.
- `F13`: **"Refresh models" answers a body the page cannot render** — the served
  reply drops `catalogue` — so the click blanks the list it was meant to fill.
- `F14`: **a failed catalogue read destroys the measurement** it was meant to leave
  alone, after which every posted model is refused. `R-A-62`'s "a reading that
  fails writes no partial catalogue" is not met for the whole class.

What this review does **not** find: no regression (§6), no problem with the
increment order, and no question for the operator. Phase `dev`
(`agents/team_lead.md` rule 10): the ITSO's withheld verdict and every reservation
of §5 are recorded, not returned.

---

## 2. The eleven findings of the first attempt, re-decided

Decided from the rows, not from their names: the tester reverted each fix in a copy
of `HEAD` (`git archive HEAD`, never this worktree) and ran the same row against the
mutant; the console re-read every row and re-ran every module.

| id | Clause | Verdict | The row, and the plant that reddens it |
| --- | --- | --- | --- |
| `F1` | `R-OG-20.5`, `D.19` | **closed** | `test_web_launch.py:177` (`:198` the paired control, `:210` a role pair, `:227` an unmeasured catalogue); deleting `catalogue_refusal` from `bridge.launch` reddens it. Served path: `400` with the `runs` count unchanged |
| `F2` | `R-A-62` | **closed** | `test_web_launch.py:660` (`exit_status` recorded), `:672` (a failing child keeps the previous catalogue and its reading time), `:690` (no previous reading) |
| `F3` | `R-A-62` | **closed** | `test_web_launch.py:442`, `:473`, `:486`, `:499`, `:533`, `:550`; bypassing the resolver reddens two of them |
| `F4` | `R-A-61`, §11.10 | **closed** | `test_orchestration_task_branch.py:154` (the clause's child runs before the fetch and the creation), `:170` (its verdict refuses), `:182` (four shapes before any child), `:230` (two real creations over a store) |
| `F5` | `R-OG-22.1`, `22.2` | **closed**, one limb weak | `tests/test_web_provider_verbs.py`, 18 rows through `bridge.handle`, each asserting the request, the sidecar, the single `audit` row and the card |
| `F6` | `R-OG-17.1`, `D.18` | **closed as evidence, not as a row** | the seven-row table is in the note `:211-231` and the release `:111-131` and reproduces on this host; no row regenerates it (§4 `F20`) |
| `F7` | plan `W10`, §9 row 1 | **closed** | the two `v2.5.0` documents are byte-identical to `c9d96be`; `test_carrier_figures.py:684` reads them back and reddens on a planted count |
| `F8` | plan `W10`, §9 row 13 | **closed** | both carriers state the floor as `1959`, last measured at `v2.5.0`, and this release's verdict as **owed**; no borrowed `Ran` remains |
| `F9` | plan §9 rows 3–5 | **closed for the three named limbs** | `test_web_controls.py:398`, `:415`, `:426`, `:439` and `:478`/`:482`/`:486`; `test_web_hygiene.py:584`. Ten rows of the same class remain (`F20`) |
| `F10` | `R-OG-20.5`, security | **closed** | `test_web_launch.py:699` (read and write path), `test_web_read_api.py:186` (served `400` **plus** the `200` control); a planted `..\..\` kind answers `400` |
| `F11` | plan §1 | **closed** | `test_release_docs.py:306`, `:315`, `:325`, naming `eafc0f4`; `product_designer.md` identical to `c9d96be`, `tester.md` written once in the range |

Plan §1's out-of-scope claim is upheld with `eafc0f4` as the named exception
(`RD-498`, `RS-433`).

---

## 3. Per-increment state

| Increment | Clause | Verdict | The evidence |
| --- | --- | --- | --- |
| `W0` | `R-OG-22.4` | pass, one unfalsifiable row (`F20`) | 9 pages at their declared counts (`2/6/1/2/1/1/31/4/46`), `unbound_controls == []` on each, three plants named, `VERBS_BY_ROUTE` equal to the POST rows both ways |
| `W1a` | `S1-50`…`S1-56`, `R-A-61`, `R-A-62` | pass | `S1` to `S1-56`, `R-A-62` in §11.10, `D.17`…`D.23` landed, `LAST_S1_ITEM = 56`, `LAST_REQUIREMENT = "R-A-62"`; `test_spec_truthup` 44 `OK` |
| `W1b` | the pin pair | pass | `2bdbf77`, `9e9abeb0…190116`, 4993 lines on the committed text; `pins.verdict()` = `pinned`; `test_spec_blob_pin` 23 `OK` |
| `W1c` | `R-A-24`, `S1-54` | pass, non-vacuously | `display_columns("e\u0301"*2) = 2` where `len = 4`; `views._ascii_only` gone; closing pair 59 + 38; a French block renders whole at 80 display columns; `U+202E` and `\x07` render `?`; `test_orchestration_questions` 45 `OK` |
| `W2` | `R-OG-22.1`, `22.2` | pass | 7 cards, 0 `inert-control`, 1 `dialog id="confirm"`, 0 `type="password"`, 0 `<meter>`; every verb acts through the served tier with one `audit` row; `test_web_provider_verbs` 18 `OK` |
| `W3` | `R-OG-22.3` | pass; rendering Not Tested | 0 `nowrap`, 0 `ellipsis`, one `overflow-x` carrier, no `min-width` above the 24 px target; `test_web_hygiene` 48 `OK` |
| `W4` | `R-OG-17.1` | **pass on admission, two plan limbs unmet** (`F16`, and `RS-452` carried) | `GET` → `405` `Allow: POST`; `POST` without `confirm` admitted; audit delta 0; store digest unchanged. The sidecar hardening (`RS-424`) and the absolute resolution of the probe child (`F16`) are not delivered |
| `W5` | `R-OG-20.5`, `R-A-62` | **fail** (`F13`, `F14`) | the field, the datalist, the reading time, the agent-change reload and the posted-value `400` all pass; the served Refresh reply drops `catalogue`, and a failed read overwrites the measurement |
| `W6` | `R-OG-20.7` | **pass except one limb** (`F15`) | one nullable `role_choices` with `json_valid`, `NULL` never `{}`, `--role` validated against `agents/*.md`, the role block in `step_prompt`, `table.role-pairs` on the run page; `test_orchestration_choices` 31 `OK`. The "client that cannot receive a pair" limb has neither code nor row |
| `W7` | `R-OG-20.6` | pass on behaviour, **design corpus undelivered** (`F17`) | one `<details>`, no `open`, the count on its summary, both pinned regexes moved, `summary` in the focus and 24 px rules |
| `W8` | `R-OG-21`, `R-A-61` | **fail** (`F12`) | the CLI and the store are right — branch before the run, the run id suffix, eight shapes refused before any child, the order dirty → running → name → fetch, the run page; the **window's Branch field is dropped at the tier**, so `21.1`'s served limb does nothing |
| `W9` | `R-OG-16.5`, `12.8` | pass, measured end to end | a stale worker reads `running` with no write, one `stop` → one `audit` row and `stopped`; a live worker still reads `stop requested`; emptied `PATH` → 7 cards, "Not installed" with where and how, no `<meter>` |
| `W10` | the carriers and the gate | **pass with the census gaps of `F19`/`F20`** | six gate modules green at their published counts; the `v2.5.0` pair restored; both `v2.6.0` carriers state the floor and the owed verdict; the census counts reproduce module by module, but the carrier that certifies them verifies a `def test_` count, not the `OK` it prints |

---

## 4. Blocking findings

Each is a defect the `implement` step can fix within the approved plan. Each is an
instance of a class the plan's own §9 names, and none is a closed decision, an
advisory or a withheld verdict (`RD-519`).

| id | Clause, plan | What is wrong at `936eadc` | Fix |
| --- | --- | --- | --- |
| `F12` | `R-OG-21.1`, `S1-51`, plan `W8` | the window's Branch field never reaches the service: `app.js:346` posts `branch`, `bridge.py:893` reads it and appends `--branch`, and **`server.py:1889-1900` forwards `spec`, `phase`, `choices` and `roles` and never `branch`**, so the value is dropped at the tier boundary; the POST answers `200` and the derived name is used. The only row for the field (`test_orchestration_task_branch.py:478-491`) asserts the label and the input exist; the `22.4` census cannot see it, because a labelled input is bound | forward `branch` on the launch row, and add the row the plan names: the field's value reaches the created name, and the window shows the same sentence the CLI prints |
| `F13` | `R-OG-20.5`, plan `W5` | the served answer to "Refresh models" is `200 {"code": "ok"}`: `server.py:1920` forwards the fixed key list `("count", "reading", "spawned", "provider", "selected", "mode")` and **`catalogue` is not in it**, while `app.js:390` fills the datalist and the reading time from `reply.catalogue` and `app.js:502-521` rewrites the list from `payload.models \|\| []`. The click therefore empties that step's model list and blanks its reading time | forward `catalogue` (and `kind`) on that row, and add the served row: the reply carries the measured list and the reading time, and the field keeps its list |
| `F14` | `R-A-62`, plan `F2` | a read that fails **without a status** is indistinguishable from "no listing command", so `bridge.py:1533-1548` writes `{models: [], source: "no catalogue read"}` over the stored measurement. Reproduced twice, independently: a hanging child (`TimeoutExpired`) and a Refresh on an agent with no listing command and no config each turn `['large-1']` into `[]`; `backends.catalogue_models` then returns `[]` and `catalogue_refusal` refuses a model the field still offered. `R-A-62`: "a reading that fails writes no partial catalogue". `test_web_launch.py:672-705` covers only status ≠ 0 | separate the three outcomes in `listing_reading` — no such command, a failed read, a measured read — keep the previous catalogue on failure, record the reason, and add the paired rows for the timeout, the absent executable and the empty answer |
| `F15` | `R-OG-20.7`'s Check, plan `W6`, `RD-479` | the "a client that cannot run a role on another model has that role's controls disabled with the reason, and the command line refuses it" limb has no code (`grep 'incapab\|cannot receive' orchestration/` → nothing on the release's path) and no row. `RD-479` states that the disabled limb "is asserted for a client marked incapable"; it is not | mark a client incapable of receiving a role pair, render that role's controls disabled with one reason sentence, and assert the two limbs separately, as `RD-479` says |
| `F16` | plan `W4` bullet, `R-A-59`'s children | the usage probe and the model verbs still spawn **bare `PATH` names** (`bridge.py:1137`, `:1646`; `test_web_usage.py:198` pins the bare argv), and `default_git` (`delivery.py:298-311`) does the same **and** hands the child the whole environment. The plan asks the probe to resolve its executable absolutely with the same permission discipline `R-A-62` gave the listing child; that discipline is on the confirm-free load path's two children nowhere. A `claude`/`agy`/`codex` sitting in the service's working directory — the operator's checkout — is executed on every `/providers` load | resolve every spawn through the one resolver, refuse an unresolvable child with one sentence, give `git` the closed environment plus `GIT_TERMINAL_PROMPT`, and add the shadowing-stub row |
| `F17` | plan `W5`, `W6`, `W7` (design corpus) | the corpus was not moved: `docs/design/as-built/launch-surface.md` is untouched and now refuted by its own commands — `def render_launch_page` is at `:744` not `:670`, `fieldset class="one-step"` at `:791` not `702-720`, `id="step-picker"` at `:817` not `:722`, `id="launch-phase"` at `:865` not `:744`, `id="launch-result"` at `:892` not `:767`, and its shipped half states `Ran 29` where the two modules now carry 57; the `role-pairs` (`W6`) and `role-model-section` (`W7`) inventory rows are absent from `component-inventory.md` and `COMPONENT_NAMES`; `interaction-guidelines.md`'s focus and target sentences were not moved for `summary` although the CSS carries `summary:focus-visible` and `summary,` in the 24 px rule | move the as-built record to this build's measured lines, add the two inventory rows with their names in the same commit, and move the two guidance sentences |
| `F18` | `R-OG-12.8`, `RD-517`, `F3`'s discipline | one executable name now lives in three tables and only two were moved: `PROVIDER_CLI_NAMES["google"] = ("agy", "antigravity")` and `PROVIDER_STATUS_COMMANDS["google"] = ("agy", "--usage")`, while **`PROVIDER_MODEL_COMMANDS["google"]` still carries `("antigravity", "models")`** — an executable no vendor ships, on this host absent while `agy` is present. The Google card therefore reads "installed" and its "Test" spawns nothing. No row compares the three tables' executable names (`test_web_usage.py:821` checks the slug keys only) | derive the three tables from one literal, or assert the names equal in both directions, and move the third row in the same commit |
| `F19` | plan `W10`, §9 row 13 | two carriers state something the tree denies: the note's census row says `test_orchestration_delivery` "collects and passes standalone at this head" while the register's `RS-395` stays open and the module raises `ImportError: No module named 'orchestration'` under `cd tests && python3 -m unittest test_orchestration_delivery` (it passes only under the note's own `tests.<module>` form); and the release document attributes `R-OG-20.7` to `test_web_choices`, which carries no role row (the rows are `test_orchestration_choices` and `test_web_launch.RoleSectionTests`) | state the invocation the claim is true under and close `RS-395` or the sentence, and point the clause at the module that carries its rows |
| `F20` | plan §9 rows 3–5 (a check that cannot redden) | ten rows of the class `F9` was meant to close still cannot fail for what they claim: the allowlist "paired control" (`test_web_controls.py:449-463`) asserts a tautology on its own literal; `F11`'s paired control (`test_release_docs.py:325-334`) compares two *different* files; the census row (`test_carrier_figures.py:622-636`) compares `N` and never the `OK` it prints, so a red module satisfies its row; the card-change limb (`test_web_provider_verbs.py:120-131`) asserts a static slot on the projection; a picker row depends on what this machine has installed (`test_web_launch.py:334-347`); the second scroll container re-runs an inline copy of the regex (`test_web_hygiene.py:592-597`); `F3`'s permission row asserts the private helper first and reddens as an `AttributeError` (`test_web_launch.py:486-499`); the citation sweep aggregates over seven documents and the two `v2.6.0` carriers carry **zero** `path:line` anchors (`test_carrier_figures.py:431-476`); the usage-form table is a published figure no row regenerates; and the "no `type="password"`" row has no plant (`test_web_providers.py:224-228`) | one row each: hand the plant to the function the shipped row runs, compare the revision a wrong value would differ on, verify the `OK` token as well as the count, and give the two carriers the anchors the sweep expects |

`F12`, `F13` and `F17` are blocking on their class, not on a status word: the first
two are served controls of this release's headline defect class on the operator's
first and fourth priorities, and the third is a set of deliverables the plan names
increment by increment, one of which a measured document now refutes.

---

## 5. Non-blocking observations

- **The sidecar hardening** (`O_NOFOLLOW|O_EXCL`, a bounded `communicate()`, a
  concurrency cap, a sidecar outside the store root) is a plan `W4` sentence and is
  not delivered; it is carried as `RS-424`/`IT-07`…`IT-09` from the first attempt
  and re-affirmed, not re-raised (`RD-519`).
- **`PROVIDER_MODEL_COMMANDS`' seven rows** are `RD-513`/`RS-441`, accepted with a
  reservation at the implement step; they are re-affirmed and do not block
  (`RD-519`). `F18` is a different defect in the same table: the *name*, not the
  number of rows.
- **The choice `audit` row names no target** (`IT-24`): a `use` or a `mode` row
  cannot say which provider or which mode, and the schema offers no column
  (`RS-454`).
- **The launch tier's branch predicate** is weaker than `delivery.py`'s, and the
  ref-format child runs for explicit names only and fails open (`IT-22`, `IT-23`,
  `RS-455`).
- **The two clause-text hazards** stay open at the pinned blob: `R-A-59`/§2 calls a
  billable `claude -p /usage` "uncredentialed" (`RS-420`), and §2 and `views.py`'s
  docstring still claim the questions block masks "only the characters that can
  reorder a row" while printable RTL letters and combining marks print as
  themselves (`RS-422`).
- **`CVE-2026-145817`** on the admitted `setuptools>=84.1.0` build range, judged
  non-exploitable on this project's configuration with the evidence recorded
  (`RS-449`).
- **`sqlite3` 3.54.1 on this host meets `RS-386`'s reopen condition** (`≥ 3.54.0`);
  the reservation may close without a code change (`RS-459`).
- **One operator-absolute path enters the range**: the worktree row of
  `docs/plans/run-054582fed0fe-plan.md:36` (`RS-458`).
- **Two row names do not match their assertions**: `test_a_second_choice_replaces_
  the_first_and_adds_no_row` asserts two `audit` rows (`test_web_provider_verbs.py:133`),
  and `running_body()` is an alias for `self.body()` (`:129`).

---

## 6. Regressions and the suite

**No regression attributable to `c9d96be..936eadc`.** Measured independently by
both roles, module level, with the base taken from `git archive c9d96be`:

| Module | base `c9d96be` | head `936eadc` | attributable? |
| --- | --- | --- | --- |
| `test_acpgen_deploy_dryrun` | 8 F + 1 E | 8 F + 1 E | no (no Oracle driver) |
| `test_acpgen_discovery_live` | 24 F | 24 F | no (no Oracle driver) |
| `test_web_gate` | 10 F | 10 F | no (mode bits read `0700`) |
| `test_web_runtime` | 1 F + 3 S | 1 F + 3 S | no (`AF_UNIX`) |
| `test_web_service` | 1 F | 1 F | no (endpoint family) |
| `test_orchestration_sandbox` | 3 F | 3 F | no (`DISPLAY`) |
| `test_suite_size` | 1 F | 1 F | no (pre-existing, untouched) |
| `test_web_server` | 3 F | **2 F** | no — one fewer |
| `test_web_security` | 9 F | **8 F** | no — one fewer |

| Reading | Figure | Provenance |
| --- | --- | --- |
| Head `936eadc`, the tester's two runs | `Ran 2093`, `FAILED (failures=58, errors=1, skipped=4)`, 242.8 s and 239.3 s | `python3 -m unittest discover -s tests < /dev/null` |
| Head `936eadc`, this step's two runs | `Ran 2093`, `FAILED (failures=58, errors=2, skipped=4)` 237.3 s and `FAILED (failures=59, errors=1, skipped=4)` 235.8 s | same command, overlapping the tester's runs; the extra row is host- and order-dependent — the module it lands in is green when run alone, and the row is untouched by the diff (`RS-457`) |
| Base `c9d96be` | `Ran 1957`, `FAILED (failures=58, errors=1, skipped=4)` | the register's §14; module-level re-measured from `git archive` |
| The gate modules | `test_spec_blob_pin` 23, `test_spec_truthup` 44, `test_carrier_figures` 36, `test_v250_floor` 3, `test_release_docs` 24, `test_orchestration_module_manifest` 7 — all `OK` | run by name, both roles, at this head |
| The modules the diff moves | `test_web_launch` 45, `test_web_controls` 19, `test_web_provider_verbs` 18, `test_web_read_api` 45, `test_orchestration_task_branch` 26 (153 `OK` together); `test_web_usage` 51, `test_web_hygiene` 48, `test_web_providers` 34, `test_orchestration_choices` 31, `test_orchestration_questions` 45 (209 `OK` together) | the invocation this host needs; the plan's `-t .` form refuses its start directory (`RS-443`) |
| The authority's pin | `2bdbf77`, `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` | the committed text, both roles |
| The working texts | `spec/orchestrator_gui.md` 850 lines, `spec/orchestrator_gui.fr.md` 762 lines | `wc -l` — the register's figures reproduce; the first review's `RS-437` reading is closed |
| The carrier id sets | every `RD-`/`RS-` the note and the release cite is defined in the register | `grep`/`comm`, both directions |

---

## 7. What the next attempt must do

1. `F12`…`F20`, each with the row the plan names — three of them (`F12`, `F13`,
   `F14`) are served behaviour and get a driven row, not a projection assertion.
2. Re-measure the suite at the new head with its provenance beside the figure, and
   keep the floor where `RD-495` put it until the gate interpreter prints a new one.
3. Keep the thirteen increments, their order and their commit granularity: nothing
   here asks for a rewrite.
4. Leave the reservations alone. `RS-424`, `RS-441`, `RS-382`, `RS-390` and
   `RS-409` were accepted with reservations in `dev` and are not reopened by this
   review; the two clause-text hazards (`RS-420`, `RS-422`) and the withheld ITSO
   verdict (`RS-449`) close with an `S1` write, a re-pin and a verdict, not with a
   code change.

---

## 8. The contributions of the two independent roles

Delivered as they stand in
[`run-054582fed0fe-contributions-2.md`](run-054582fed0fe-contributions-2.md), which
the task-note owner folds into
[`docs/tasks/orchestrator-gui-v2.6.0.md`](../tasks/orchestrator-gui-v2.6.0.md).

| Role | Contribution |
| --- | --- |
| `tester` | The eleven findings re-run against mutants applied in a copy of the tree (each reddens); the suite and its module-level base comparison; a hand probe of every plan §5 acceptance check; six new defects (`D-A`…`D-F` = `F12`…`F16` here); ten unfalsifiable rows; seven missing-evidence rows; no regression; and an explicit Not Tested list |
| `itso` | The blob re-pin record; the clause set judged item by item against the `S1-49` blob; six code findings (`IT-19`…`IT-24`, of which `IT-19`, `IT-20` and `IT-21` are Medium); eight residual risks re-measured; the privacy record (`P-1` closed, no secret in the diff, one worktree path); six things verified sound with their evidence; a consultation record with stamps; the **withheld** verdict with four reasons; and five pieces of normative wording (`R-A-63`…`R-A-67`) |
| `review` (this step) | The reconciliation against the plan, `F12`…`F20` after deduplicating the two contributions, the re-measurement of the pin, of the suite, of the carrier figures and of the id sets, the decision on which reservations are re-affirmed rather than reopened, and `RD-518`…`RD-524`, `RS-449`…`RS-460` |

No required role is missing. `operator_delegate` was not consulted: phase `dev`,
`agents/team_lead.md` rule 10, and no `OD` is open.
