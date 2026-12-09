# Validation of run `054582fed0fe`, second validation — release `v2.6.0`

Written by the orchestration console from the `validate` step, phase `dev`.
Read-only against the tree: this step wrote this record, §41–§43 of the run's
register and the two roles' contributions carrier, and nothing else. **No code and
no spec byte changed, and no approval is recorded.**

**Object.** Branch `task/orchestrator-gui-v2.6.0`, implementation base `c9d96be`,
head `6bc9f7f` (`6bc9f7fc5e1277d973e0c0a3f34bb3e3c96c72bb`); the code under
validation is the fifth attempt's `05d4156`, and
`git diff --name-only 05d4156..HEAD` names three documents only, so no later
commit moves the code. Worktree clean.

**Criteria validated.** The operator's scope (`R-OG-22.1`, `22.2`, `22.3`,
`22.4`, `R-OG-17.1`, `20.5`, `20.6`, `20.7`, `R-OG-21`, `16.5`, `12.8`, the UTF-8
questions block of `R-A-24`, the authority amendment set `S1-50`…`S1-56` with
`R-A-61`/`R-A-62` and its re-pin), the per-increment acceptance checks of the
approved plan (`run-054582fed0fe-plan.md` §5), and the two carriers the plan
makes mandatory (`W10`): the task note and the version document.

**Host of every reading.** Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`),
CPython `3.14.10` from `~/.venvs/acpgen/bin/python3`, `sqlite3` 3.54.1, no
`pytest`, no Oracle driver, mode bits reading `777` (`RS-400`). A discover-level
figure is a **census, never the release's verdict**.

**Independent roles.** Two generic subagents, each given its role id, its scope
and its exact profile path in this worktree, each instructed to read `AGENTS.md`
and that profile first: `tester` (`agents/tester.md`) and `documentalist`
(`agents/documentalist.md`). Both read-only; neither wrote a file in the
repository and neither changed git state. Their contributions are reproduced in
[`run-054582fed0fe-contributions-7.md`](run-054582fed0fe-contributions-7.md).

---

## 1. Verdict

**`ok = false`.** Eleven of the thirteen increments meet their acceptance criteria
on evidence measured in this session. Two owe evidence:

- **`W7` (`R-OG-20.6`) — met in part.** The section renders closed, carries its
  count, and is optional; but the row that certifies "closed by default" cannot
  redden for the natural spelling of the defect it names (`D1`, §4.1).
- **`W10` (the carriers) — not met.** Three statements of the mandatory version
  document are what the tree denies or cannot resolve: the provenance claimed for
  its own seven-row usage table (`D2`), a component count no row regenerates
  (`D3`), and four citations naming a path that does not exist (`D4`), §4.2–§4.4.

All four are defects the `implement` step can fix inside the approved plan, and
none is a closed decision, an advisory, a withheld verdict or a reservation
accepted in `dev`. The owed gate-interpreter verdict (`RS-409`), the withheld ITSO
verdict (`RS-448`, `RS-530`), the floor at `Ran 1959` and every open reservation
are **declared debts with an owner and a reopen condition**: phase `dev`
(`agents/team_lead.md` rule 10) records them and does not fail this step for them
(`RD-587`, `RD-593`).

No question is returned: `dev` forbids it, and no decision here belongs to the
operator.

---

## 2. Clause by clause

| Clause | Status | Evidence measured in this step | Gap |
| --- | --- | --- | --- |
| `R-OG-22.1` (controls act) | **met** | served bodies of all nine pages through `support.web_fixtures.RunningServer`: counts equal the census's independent literal (`/` 2, `/runs/{id}` 6, `…/steps/{step}` 1, `/questions` 2, `/profiles` 1, `/profiles/{id}` 1, `/providers` 31, `/ollama` 4, `/launch` 46), **0** `inert-control`, **1** `dialog id="confirm"` on `/providers`, `/ollama`, `/runs/{id}` and `/launch`, **0** `type="password"`; `tests.test_web_controls` 19 `OK`, allowlist closed (`{}`, `CONTROL_ALLOWLIST_OPEN = False`, `ALLOWLIST_SIZE = 0`); `test_web_provider_verbs` 18 `OK` through `bridge.handle`; plant `A` turns "Use this provider" back into an inert span and `test_web_controls` goes to 12 failures | every verb is asserted against the stub service and the card, never a browser (`RS-484`); the census binds a control, it does not check its operand (`RS-483`) |
| `R-OG-22.2` (a failure says so) | **met** | the same 18 rows include the service-absent sentence; `app.js` reports a missing dialog instead of returning silently | never driven by a click; no JS engine here (`RS-484`) |
| `R-OG-22.3` (pages fit) | **met**, rendering Not Tested | `orchestration/web/assets/app.css`: `white-space: nowrap` **0**, `text-overflow: ellipsis` **0**, `overflow-x` carriers **1** (`main`, `auto`), `overflow-wrap: anywhere` **4**, no `width`/`min-width` above 320 px; `test_web_hygiene` 48 `OK`; plant `D` adds a `nowrap` on profile text and the module goes to 2 failures | the 320/768/1280 px rendering is the operator's preview (`RD-468`, `RS-526`) |
| `R-OG-17.1` (automatic reading) | **met** | route `/api/providers/{id}/usage` is `POST`-only (`server.py:106`); `test_web_usage` 63 `OK`, with `JoinedRenderTests` joining the service's read to the numbers the page renders and `NoTimerTests` asserting no timer and no meta refresh; `primeUsage()` fires once per load inside the cards guard (`app.js:478-513`) | the per-provider form record states "none" for all seven cards, honestly (`RS-444`) |
| `R-OG-20.5` (measured catalogue in a combo box) | **met, two limbs narrow** | `test_web_launch.CatalogueTests` 17, `ApplyToAllTests` 4, `ListingChildTests` 10, `LaunchSpawnTests` 8, all `OK`; served `/launch` carries 5 `<input list>` and 5 `<datalist>` and 5 Refresh controls; each step's datalist, reading time, `data-name` and `data-route` come from `views_json.step_agent` (`server.py:816-848`); the default reloads and retargets (`app.js:299-332`); a posted value outside the list answers one sentence naming the model with no child and the `runs` count unchanged; a failed read keeps the previous catalogue with its time | "typing filters them" is the datalist's native behaviour and no row asserts it (`RS-538`); the unreadable-catalogue limb offers the agent's default *by leaving the field empty*, and no carrier claims more (`RS-537`) |
| `R-OG-20.6` (closed section) | **met in part** | `<details class="role-models" id="role-models">` **1**, `open` **0**, summary carries the count; `test_web_launch.RoleSectionTests` 7 `OK` | **`D1`, §4.1**: the "closed by default" row cannot redden |
| `R-OG-20.7` (a pair per role) | **met** | `test_orchestration_choices` 33 `OK` with the command-line and form limbs in separate rows; the incapable client's command line refuses in one `Error: ` line and the form disables that role with one reason; the run page carries one `table.role-pairs` under the step table; a blank role reads "uses the step's pair" | the pair is conveyed, not enforced (`RS-382`); no shipped client is incapable, so the disabled limb runs against a stub (`RS-462`) |
| `R-OG-21` (a branch per request) | **met** | `test_orchestration_task_branch` 34 `OK`, including `ConsoleWiringTests` driving `main()` and the `git check-ref-format --branch` child before the fetch; the tester measured a real creation on a stub repository: tip equal to `origin/main`'s, `main` unmoved, a taken name suffixed with the run id, each refusal leaving the branch list identical, a resume from another branch refused naming both; served `id="launch-branch"`; the run page's `branch_line` | a launch outside a repository records no branch (`RD-491`, `RS-411`); the console call is proved with a stub delivery double (`RS-497`) |
| `R-OG-16.5` (a stop never stays pending) | **met** | `test_web_routes.StopNeverPendingTests` 4 `OK`; served: a paused run with a 2000-01-01 heartbeat renders `stopped` with the store's `sha256` unchanged by the read, a live worker still reads "stop requested" | — |
| `R-OG-12.8` (seven cards always) | **met** | `test_web_providers` 34 `OK`; with `PATH=""` the page renders 7 `class="card"`, `Providers (7)`, 6 "Not installed", 0 `<meter>`; one executable literal per provider (`views_json.PROVIDER_EXECUTABLES`) | six of seven clients publish no usage this console can read (`RS-444`) |
| `R-A-24` (UTF-8 questions block) | **met** | `test_orchestration_questions` 45 `OK`; `display_columns("e\u0301"*2)` is 2 where `len` is 4; a decomposed 200-code-point French label yields lines whose maximum display width is 80 while the maximum `len` is 138; the closing pair is 59 + 38 = 98; the ordinal prints `-` outside 1..999; the marker is stripped; plant `C` (`display_columns` → `len`) reddens two rows | wide and emoji code points count one and can paint two (`RS-397`) |
| `S1-50`…`S1-56`, `R-A-61`, `R-A-62` (the authority write) | **met** | `test_spec_blob_pin` 23, `test_spec_truthup` 44, `test_spec_authority` 6 `OK`; the blob `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`; `LAST_S1_ITEM` 56 and `LAST_REQUIREMENT` `R-A-62` equal the authority's own maxima | the ITSO verdict at that blob is owed (`RS-530`) |

---

## 3. Increment by increment (the plan's §5 checks)

| # | Clause | Verdict | Note |
| --- | --- | --- | --- |
| `W0` | `R-OG-22.4` | **met** | census in the suite, 19 rows, three plants, closed-set route equality, the allowlist empty; my plant `A` reddens it |
| `W1a` | `S1-50`…`S1-56` | **met** | 44 + 6 `OK`; the registry literals equal the authority's maxima |
| `W1b` | the pin pair | **met** | `2bdbf77`, `9e9abeb0…190116`, 4993 lines, identical on disk and in `pins.py` |
| `W1c` | `R-A-24`, `S1-54` | **met** | 45 `OK`; my plant `C` reddens the display-column rows |
| `W2` | `R-OG-22.1`, `22.2` | **met** | 18 verb rows; no inert control on any page; one dialog; no password field |
| `W3` | `R-OG-22.3` | **met** | the declaration scan above; my plant `D` reddens it; rendering Not Tested |
| `W4` | `R-OG-17.1` | **met** | the read is joined to what the page renders and no timer fires |
| `W5` | `R-OG-20.5`, `R-A-62` | **met** | per-step catalogue, the default's reload and retarget, one sentence per outcome, the posted-value refusal, a failed read keeping the measurement |
| `W6` | `R-OG-20.7` | **met** | record, conveyance, run page, incapable limb |
| `W7` | `R-OG-20.6` | **met in part** | **`D1`**: the "closed by default" row cannot redden |
| `W8` | `R-OG-21` | **met** | the module and the console's own call, the field, the page |
| `W9` | `R-OG-16.5`, `12.8` | **met** | derived word, seven cards, one executable literal |
| `W10` | the carriers and the gate | **not met** | **`D2`**, **`D3`**, **`D4`**; the gate verdict stays owed by decision (`RD-593`) |

---

## 4. The defects that fail this validation

Each was measured in this step, and each is an instance of a class the plan's own
§9 names. Each is fixable inside the approved plan.

### 4.1 `D1` — the "closed by default" row cannot redden (`R-OG-20.6`, `W7`)

`tests/test_web_launch.py:1173` asserts `assertNotIn("<details open", body)`, a
literal substring. The shipped tag is
`<details class="role-models" id="role-models">` (`orchestration/web/server.py:884`),
so the natural spelling of the defect — `open` as the last attribute — is
`<details class="role-models" id="role-models" open>`, which contains no
`"<details open"`. Measured in a copy outside the worktree: with that attribute
planted, `test_web_launch` + `test_web_controls` run **75 rows, `OK`** — a section
open on load passes the whole web tier. The class is the plan's §9 row 3, and
`W7`'s own `*Check:*` already reads "`grep -c '<details'` → 1 with no `open`", so
the row must judge the matched tag (`re.search(r"<details[^>]*>")`, `" open"` not
on it) rather than one spelling. The `tester` found it; I reproduced it.

### 4.2 `D2` — the release document's usage-table provenance is not what its row does (`W10`)

`docs/releases/v2.6.0.md:198-202` states: "**The usage form table has seven rows,
and they are regenerated.** The seven-row table above is read back from the
service's own tables by `tests/test_carrier_figures.py`'s `UsageFormTableTests`".
`UsageFormTableTests.rows()` (`tests/test_carrier_figures.py:626-643`) reads
`NOTE_DOCUMENT` only; no row opens the release document's table. Measured in a
copy: the release table's `~/.claude/usage.json` cell changed to
`~/.claude/other.json`, and `test_carrier_figures` runs **49 `OK`**. The note's own
table is guarded (the same plant in the note reddens one row), so the defect is
the release's claim, not the note's table. This is `F19`/`F22`/`F27`'s class in
the newest carrier; `RD-531` built the row for the note and the release sentence
overstated it.

### 4.3 `D3` — a component count no row regenerates (`W10`)

`docs/releases/v2.6.0.md:207` states "the closed \"Models per role\" section as two
component rows (42 in all, named in `COMPONENT_NAMES`)". No row reads that number
from the document: `test_design_checklist` compares `COMPONENT_NAMES` with the
inventory, never with the release's prose. Measured: `(42 in all` → `(43 in all`
leaves `test_carrier_figures` 49 `OK` and `test_design_checklist` 52 `OK`. Plan
§9 row 1: a number is stated only where a row reproduces it.

### 4.4 `D4` — four citations naming a path that does not exist (`W10`)

`docs/tasks/orchestrator-gui-v2.6.0.md:299`, `:326` and
`docs/releases/v2.6.0.md:253`, `:277` cite `assets/app.js:299`, `:308` and `:557`.
There is no `assets/` directory at the repository root — the file is
`orchestration/web/assets/app.js`, and the line numbers do hold
`reloadCatalogue`, `applyToAll` and `retargetCatalogue`. `CHANGELOG.md` writes the
full path for the same two lines, so the run contradicts itself. No row can see
it: `tests/test_carrier_figures.py:60` and `:521` are `.py`-only, so the anchor
sweep neither counts nor resolves a `.js` citation. Plan §9 row 2: a line citation
only where the same commit's sweep resolves it.

### 4.5 The two `Check` limbs satisfied by their parts (recorded, not failing)

- **`R-OG-17.1`**'s "the builder SHALL verify each form against the installed CLI
  version and record, per provider, which one works" is **recorded** as "none" for
  all seven, with the reason (`RS-444`): an honest absence is the measured answer.
- **`R-OG-20.7`**'s "the builder verifies this for each client installed" is a
  proxy —`ROLE_PAIR_CAPABLE` equals `AGENT_KINDS`, so no installed client is
  incapable and the disabled limb is proven against a stub (`RS-462`).

Both are reservations accepted in `dev`; neither is raised (`RD-587`).

---

## 5. Task note and version document, for the approved scope

Both carriers exist, are substantial (the note 499 lines, the release document 315
lines) and cover the delivered scope: every clause the request names is stated
with its behaviour, and the note carries "How to try them" (four runnable test
commands, all four executed green: 75, 5, 2 and 109 rows), the operator-decision
tally (**1 applied, 3 carried, 3 recorded, 1 not applicable**, identical in the
note, the release document and `RD-552`), the census table (**45 rows, 45 equal**
to the runner in count and verdict word), the pin's four lines (the committed text
verbatim), the usage-form table read back from the service's tables, and fourteen
known limitations.

Against the plan's `W10` acceptance and `AGENTS.md`'s documentation rule, four
items are wrong (`D1`, `D2`, `D3`, `D4`) and five are narrower than the clause:

1. **Figures restated in prose have no row**: the note's `:331-332` and the
   release's `:285` repeat `test_web_launch` 56 / `test_carrier_figures` 49 and
   the as-built record's `Ran 75` inside the review sections; the canonical cells
   are guarded by `CensusTableFigureTests` and `RecordedRunnerFigureTests`, the
   restatements are not (`RS-539`).
2. **`R-OG-20.6` is named by no evidence row in either carrier**; the row exists
   (`tests/test_web_launch.py.RoleSectionTests`).
3. **The note's characterisation of its own coverage** (`:108`): "the 28 this
   table does not name are the acpgen and host families" — 19 are `test_acpgen_*`
   and nine are orchestration or host families; three of the nine
   (`test_static_scans`, `test_runner_parity`, `test_suite_size`) are neither an
   acpgen family nor red on this host (`RS-540`). The counts 73/45/28 are right.
4. **"How to try them" omits the mandatory `< /dev/null`**, and its preview seeds
   `/tmp/acp-state`, a path this host reaps mid-run (`RS-520`, `RS-529`).
5. **`docs/README.md` indexes `v2.6.0`** (`:19`), which closes `RS-487`'s second
   half; the `v2.5.0` pair is the text published at `c9d96be` and no figure was
   found in it that was never true of that release.

Declared debts, recorded and **not** added to the remaining list because `dev`
closes them with an owner and a reopen condition: the release's verdict at the
gate interpreter (`RS-409`, `RD-495` — so `SUITE_FLOOR` stays `1959` and
`SUITE_HISTORY` carries no `v2.6.0` reading, deliberately), the ITSO verdict at
the blob (`RS-530`, withheld), and the four `spec/` items `RS-531` hands to the
next authority write.

---

## 6. The readings of this step

Every figure states its host, interpreter and filesystem (`RD-481`).

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery at this head | `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`, 254.8 s | `python3 -m unittest discover -s tests < /dev/null`; the same profile and the same `Ran` as the fifth review at `05d4156`, whose code this is |
| The gate modules | 23 + 44 + 49 + 3 + 24 + 7 + 6 = **156** `OK`, and `test_static_scans` **16** `OK` under the invocation the release document states (`cd tests && python3 -m unittest test_static_scans`) | run by name at this head; the same module imported from the root without the `tests.` prefix raises `ModuleNotFoundError: support`, a pre-existing bootstrap gap (`RS-395`'s class) |
| The operator's priority modules | `test_web_controls` 19, `test_web_hygiene` 48, `test_web_provider_verbs` 18, `test_web_usage` 63, `test_web_launch` 56, `test_web_read_api` 45, `test_orchestration_task_branch` 34, `test_orchestration_questions` 45, `test_orchestration_choices` 33, `test_web_providers` 34, `test_design_asbuilt` 36, `test_orchestration_delivery` 11 — every one `OK` | one process per module, `python3 -m unittest tests.<module> < /dev/null` |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116`, 4993 lines, `pins.verdict()` = `pinned`; `git diff --name-only 05d4156..HEAD -- spec/ old_spec/` names none | `git show 2bdbf77:… \| sha256sum`, `\| wc -l`, against `pins.py:31-33` |
| The carriers' anchors | the note **32**, the release **11**, `CHANGELOG` **19**, this register **25** `.py` anchors (23 before this step's own two), every one resolving — the four counts `AnchorCountTests` regenerates; **four** `.js` citations do not resolve as written (`D4`) | the suite's own pattern per document, plus the `.js`/`.css` census of §4.4 |
| The stylesheet | 0 `nowrap`, 0 `ellipsis`, 1 `overflow-x` carrier (`main`, `auto`), 4 `overflow-wrap: anywhere`, no width above 320 px | `orchestration/web/assets/app.css`, scanned in this step |
| The served pages | nine rows, every control count equal to the census's literal, 0 inert control, 1 dialog on the four acting pages, 0 password field | `support.web_fixtures.RunningServer`, in process |
| The rendered `/launch` | 5 datalists, 5 `>Refresh models`, 46 controls, the closed `<details>`, `id="launch-branch"` | `server.render_launch_page(...)` |

### The five plants this step ran, in copies outside the worktree

| Plant | Reverts | Result |
| --- | --- | --- |
| "Use this provider" back to `<span class="inert-control">` | `R-OG-22.1`/`22.4` | `test_web_controls` `FAILED (failures=12)`, `8 != 1 : unexempted, it is named` |
| `views.display_columns` → `len(str(text))` | `R-A-24`/`S1-54` | `test_orchestration_questions` `FAILED (failures=2)`, `len 80 is not greater than 80` |
| `.profile-text { white-space: nowrap; }` added | `R-OG-22.3` | `test_web_hygiene` `FAILED (failures=2)`, `['white-space: nowrap'] != []` |
| the release's `(42 in all` → `(43 in all` and one usage-table cell | `W10`'s two figures | `test_carrier_figures` 49 `OK`, `test_design_checklist` 52 `OK` — **unguarded**, `D2`/`D3` |
| the role section rendered `… id="role-models" open>` | `R-OG-20.6` | `test_web_launch` + `test_web_controls` 75 `OK` — **unguarded**, `D1` |

No plant is committed; each ran on a `git archive HEAD` copy under `/var/tmp`,
and this worktree's `git status --porcelain` was empty before and after.

---

## 7. The two independent contributions

| Role | Contribution |
| --- | --- |
| `tester` | Verified ten clauses against its own measurements and eleven plants: `R-OG-22.1`/`22.4`, `22.3`, `17.1`, `20.5`/`R-A-62`, `20.7`, `21`, `16.5`, `12.8`, `A-24` all redden under their plants; a real creation on a stub repository; the command line's one `Error: ` line as a process (`rc=1`, 0 runs); the served pages' counts. It returned **`D1`**: the `R-OG-20.6` row's literal `<details open`, measured green across 169 rows with the section planted open. It reported the gate modules 7 of 8 green and `test_static_scans` failing only under a different invocation than the one the carriers state |
| `documentalist` | Verified coverage, the documentation rule, the figures and their rows, the operator tally, the pin record, 49 anchors, and the claims that touch the four priority clauses. Twenty plants: **seven named classes all redden**, and **six figures with no regenerating row** (the release's usage table and component count among them). It returned **`D2`**, **`D3`** and the anchor class of **`D4`**, and confirmed the `v2.5.0` pair states no figure that was never true of it |
| `validate` (this step) | The clause, increment and carrier verdicts of §2, §3 and §5; plants `A`, `C`, `D`, the release-figure pair and the role-section plant; the reproduction of `D1`, `D2`, `D3` and `D4`; the re-measured census, gate, pin, anchors and stylesheet; the register's `RD-587`…`RD-593` and `RS-533`…`RS-540` |

No required role is missing. `operator_delegate` was not consulted: no `OD` is
open, and rule 10 forbids returning a question in `dev`.

---

## 8. What `implement` must deliver next

The console continues with `implement` while its list is not empty
(`orchestration/backends.py`, `REMAINING_PREFIX`). The two increments that still
owe acceptance evidence:

1. **`W7` — `R-OG-20.6`.** Judge the served `<details>` tag rather than one literal
   spelling: read the matched tag and assert `open` is not among its attributes,
   with the paired plant being the same body with `open` appended to the tag it
   already carries. One row, no new scope.
2. **`W10` — the carriers.** Narrow the release's usage-table sentence to what the
   row proves, or extend `UsageFormTableTests` to read both documents through one
   parameter — the second is the prudent choice, since the two tables are the same
   figure and the note's is already guarded; give the `42 in all` component count
   a row (the checklist's declared set is the operand) or drop the number from the
   prose; and write the four `assets/app.js` citations as
   `orchestration/web/assets/app.js`. Optionally close `RS-539` with one row over
   the prose restatements.

The thirteen increments, their order and their commit granularity stand: this
validation asks for two increments' evidence to be completed, not for a rewrite.
