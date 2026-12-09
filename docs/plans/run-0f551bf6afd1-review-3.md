# Review 3 — run `0f551bf6afd1`, release `v2.5.0`, at `3e0beb8`

Read-only review of `task/orchestrator-gui-v2.5.0` at
`3e0beb8afb380ad21eaf0d72beef5b96a8c39fc5`, against the approved plan
([run-0f551bf6afd1-plan.md](run-0f551bf6afd1-plan.md), revision 2) and the request
(`spec/orchestrator_gui.md`). Phase `dev`: nothing here blocks a step
(`agents/team_lead.md` rule 10), but **a defect the implement step can fix still
fails review** (`L16`), so the increment whose own acceptance cell a finding
touches is not accepted.

The landing under judgement is `e6658f8..3e0beb8` — two commits: `e6658f8` (the
previous review's note) and `3e0beb8` (the two returned carrier defects). Nothing
accepted by the validation or by either review is re-failed (`RD-351`, `RD-373`,
`RD-385`, `RD-390`). All ten increments have landed, so no finding is taken
against an increment that has not been attempted; only `I7`, whose cell `RV-5`
and `RV-6` sit in, is re-judged.

`git status --porcelain` was empty before and after this step. No `spec/`,
`old_spec/`, `agents/`, `orchestration/` or `tests/` byte is written by it; the
files it writes are this note and §3m of the run register. Every plant ran in a
throwaway tree outside the repository (`/mnt/c/DEV/plants-review17/{lead,plant-a,
plant-b,plant-c}`, built with `git archive 3e0beb8 | tar -x`).
Interpreters: gate `.venv/Scripts/python.exe` = CPython **3.14.10**
(`os.name = nt`, no `AF_UNIX`); census `/usr/bin/python3` = **3.11.16**.

## 1. The verdict in one paragraph

`RV-5` and `RV-6` **close on their own reproductions**: the four census rows now
read the numbers their modules carry, a row regenerates every counted row of the
table and reddens on a changed digit in either direction, and the two sentences
the tree contradicted are gone. The corrections themselves, however, carry
**three fresh carrier defects of the same class** — the pre-correction readings
are attributed to `a0b55f8` where they held at `72b1cb0` (`RV-7`), the floor is
cited at `:54`/`:84` where this landing's own `+3` docstring lines moved it to
`:57`/`:87` (`RV-9`), and three sentences state something the tree does not
support (`RV-8`). Each is one edit in files this step is already writing, so `I7`
is **not accepted** at `3e0beb8`; every other increment keeps the verdict it
already holds. The tester and the ITSO reproduce the closure independently and
both refuse `I7` on the same class; the ITSO re-issues its withheld verdict at
the unchanged authority blob, which blocks nothing in `dev`.

## 2. Readings this review took itself (`L17`)

| Reading | Command | Result at `3e0beb8` |
| --- | --- | --- |
| Full gate, gate interpreter | `.venv/Scripts/python.exe -m unittest discover -s tests` | `Ran 1955`, `OK (skipped=6)`, exit 0 in **231.453 s** — one sample, inflated by a 70-module census running beside it on the same host (`RS-349`; the tester's two runs at this SHA read 229.476 s and 193.485 s) |
| AST census of `def test_` | `ast` over `tests/test_*.py` | **1955 over 70 modules**; the four rows `RV-5` named read **29 / 31 / 52 / 34** (23 / 28 / 49 / 32 at `72b1cb0`, 27 / 31 / 52 / 34 at `a0b55f8`) |
| Every counted row of the note's census table | `census_figures()` + one `census_of()` per row | **42 rows parsed, 0 mismatches**; the table carries 70 rows for 70 modules |
| The census table against a real 3.11.16 run | `/usr/bin/python3 -m unittest tests.<module>`, one process per module, all 70 | **42 green, 22 import errors (17 × `'ruamel'`, 5 × `'support'`), 6 modules carrying 25 runtime failures** — every stated reading and every stated cause matches, including `failures=3 / 10 / 1, skipped=3 / 8 / 2 / 1` |
| Floor, three readings | `grep -n` on `tests/support/contracts.py` and `tests/test_v250_floor.py`; `-m unittest tests.test_v250_floor` | `SUITE_FLOOR = 1955` (`contracts.py:80`), `FLOOR = contracts.SUITE_FLOOR` (`:57`), `self.assertEqual(FLOOR, 1955, …)` (`:87`), `Ran 3`, `OK` — `1955 = 1955 = 1955` and the runner's `Ran` |
| Specification gate | the five modules, once together and once each | `Ran 123`, `OK` = 44 (`test_spec_truthup`) + 23 (`test_spec_blob_pin`) + 6 (`test_spec_authority`) + 21 (`test_release_docs`) + 29 (`test_carrier_figures`); `test_static_scans` collects **16** through `discover` and cannot import `support` by name |
| Authority blob and pin | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l`; `pins.measure()`, `pins.verdict()` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / **4702**, `pinned`, `PINNED_COMMIT = 9d3c7fb` — unchanged |
| The landing's scope claim | `git diff --stat e6658f8..3e0beb8`; the same over `orchestration/ spec/ old_spec/ agents/` | 7 files, `+238 −32`; the second command answers **nothing** |
| No guard weakened (`L12`) | `git diff e6658f8..3e0beb8 -- tests/ \| grep '^-'` | 13 removed lines: two docstring paragraphs, `SUITE_FLOOR = 1953`, `SUITE_HISTORY = (… 1941)` and `assertEqual(FLOOR, 1953, …)` — each replaced by a stricter value, **no `assert` removed** |
| Figure registers | `grep -oE "RF-[0-9]+"` over the three documents; `contracts` | **21 / 21 / 21** `RF-` ids, the same set `{RF-1…RF-21}`; floor 1955, `SUITE_HISTORY` seven readings (1953 appended), `SUITE_CENSUS` 1083 |
| No secret | `git grep` for key shapes over the branch diff and the tracked tree | prose about masking only; no key, token or credential value |
| `RV-5`'s control, planted on the shipped text | in `plant-a`: `` \| `test_carrier_figures` \| 29 OK \| `` → `27 OK` and `` \| `test_web_providers` \| 34 OK \| `` → `32 OK`, then `-m unittest tests.test_carrier_figures` | `Ran 29`, **`FAILED (failures=2)`** — `29 != 27` and `34 != 32`, both on `CensusTableFigureTests.test_every_count_the_census_table_states_is_its_module_s_census` |
| The other direction (`L4`) | in `plant-b`: delete one test method from `tests/test_design_checklist.py`, leaving the note alone | `Ran 2`, **`FAILED (failures=1)`** — `51 != 52 : the census table states 52` |
| `RV-3`'s control after the floor rose | in `plant-c`: `Ran 1955` → `Ran 1930` in the release record only | `Ran 4`, **`FAILED (failures=2)`** — `1930 != 1955 : v2.5.0.md's highest reading is the floor the tree asserts` |

## 3. The two returned defects: both close

| Id | Increment | Status | This review's own re-run |
| --- | --- | --- | --- |
| `RV-5` | `I7` — census and per-module figures | **closed** | The four returned rows read `29 / 31 / 52 / 34`, which is both the AST census of those modules and the 3.11.16 runner's own reading (§2); the paragraph no longer claims a re-read it did not take; `CensusTableFigureTests` parses every `\| `test_x` \| N OK \|` row and compares it with `census_of(module)`, an `ast` count of the module on disk. **Both plants redden the shipped row** — a wrong digit in the note (`failures=2`) and a deleted test in the module (`51 != 52`) — so the control is red-capable in both directions and reads 42 of the table's 70 rows. `RS-354`'s comparing branch is met (`RD-390`). |
| `RV-6` | `I7` carrier | **closed** | `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py` → `9 7` over three hunks, as the row now states; the phrase "no other word of that module changed" survives nowhere in force; the landing row names the pair `FLOOR = contracts.SUITE_FLOOR` beside the independent `1955` literal, which is what the module is. **The correction introduces a fresh defect in how it cites that pair** — the lines are `:57` and `:87` at this SHA, not `:54`/`:84` — returned below as `RV-9`. |

`RS-340`…`RS-343` stay closed. `RS-354` closes for the rows it names; its limits
are `RS-357` and `RS-360`, opened here.

**A correction to the previous review's own record.** `RV-6`(a) was cited there to
`docs/tasks/run-0f551bf6afd1-decisions.md:745`; at `a0b55f8` that line is empty
(`git show a0b55f8:docs/tasks/run-0f551bf6afd1-decisions.md | sed -n '745p'` →
nothing) and `git grep -n "no other word" a0b55f8 -- docs/` answers only
`docs/tasks/orchestrator-gui-v2.5.0.md:194`. The finding was real and the file
was wrong; the register's `RD-392` diagnoses it correctly and the implement step
fixed the sentence where it lives.

## 4. Findings

Each is a defect the implement step can fix on this branch (`L16`), each is one
edit, and each is the class the two returned defects belong to: a carrier
sentence the tree contradicts.

| Id | Increment | Finding | Reproduction | Owner |
| --- | --- | --- | --- | --- |
| **`RV-7`** | `I7` — the corrected census rows | **Blocking (wrong commit named, ten sites).** The rows and the paragraph now say the pre-correction readings were the state "at `a0b55f8`" — "`test_carrier_figures` **29** (23 at `a0b55f8`, 27 after the `RV-1`…`RV-4` rows)", "`test_design_asbuilt` **31** (28 at `a0b55f8`)", the cells "(49 at `a0b55f8`)" and "(32 at `a0b55f8`)", the `RV-5` row's "with the value each held at `a0b55f8`", `CHANGELOG.md:116`, and the register's `RD-391`, §3l row and handover line. **At `a0b55f8` those modules read 27 / 31 / 52 / 34**; `23 / 28 / 49 / 32` is `72b1cb0`. The note contradicts its own `RV-5` row (`:222`, "where the modules carry 27 / 31 / 52 / 34") and its `test_carrier_figures` cell states both "23 at `a0b55f8`" and "27 after the `RV-1`…`RV-4` rows", which are the same commit. The release record's row (`docs/releases/v2.5.0.md:95`) is accurate and stays. | `ast` census of `git show <rev>:tests/<module>.py` for the four modules: `a0b55f8` → `27 / 31 / 52 / 34`, `72b1cb0` → `23 / 28 / 49 / 32`. Sites: `docs/tasks/orchestrator-gui-v2.5.0.md:222, 281-282, 322, 323, 324, 360`; `CHANGELOG.md:116`; `docs/tasks/run-0f551bf6afd1-decisions.md:857, 865, 885` | note owner + documentalist + register owner (one word each: `a0b55f8` → `72b1cb0`, and "27 after the `RV-1`…`RV-4` rows" → "27 at `a0b55f8`") |
| **`RV-8`** | `I7` carrier — three sentences | **Blocking (low).** (a) The landing row says "one sample of the same command …, **202.5 s** and **197.6 s**, a spread of 4.9 s" (`:246`): two timings are two samples, and the release record quotes only 202.5 s. (b) The release record says the two corrected sentences were "the register's `RV-4` row and the note's floor quote" (`:124-125`); the register never carried that sentence at `a0b55f8`, and the note's own `RV-6` row says so. (c) The census paragraph says "A row whose figure no command of this note regenerates carries its `BLK-` identifier instead of a number" (`:285-286`), and `test_orchestration_sandbox` (`:342`) states `failures=3` with `RS-271` — a number and no `BLK-` id. | `sed -n '246p' docs/tasks/orchestrator-gui-v2.5.0.md`; `sed -n '124,125p' docs/releases/v2.5.0.md` beside `git grep -n "no other word" a0b55f8 -- docs/`; `sed -n '285,286p;342p' docs/tasks/orchestrator-gui-v2.5.0.md` | note owner + documentalist |
| **`RV-9`** | `I7` carrier — the floor citation | **Blocking (the class `RV-6` was returned for).** The floor is cited as "`FLOOR = contracts.SUITE_FLOOR` at `:54`" and "`self.assertEqual(FLOOR, 1955, …)` at `:84`" in the note's `RV-6` row (`:223`) and landing row (`:246`), the release record (`:95`), `CHANGELOG.md:119-120`, and the register's §3l row (`:858`) and `RD-393` (`:867`). At `3e0beb8` the declarations read **`:57`** and **`:87`**: this landing's own two rewritten docstring paragraphs inserted three lines above them. `:54` is `GATE_INTERPRETER = "3.14"` and `:84` is `self.total, self.files = scan_test_methods(TESTS_DIR)`. The two historical citations — the note's `RV-1`…`RV-4` landing row (`:189`) and the a0b55f8 gate row (`:245`) — were correct at `a0b55f8` and stay. | `grep -n "FLOOR" tests/test_v250_floor.py` → `57`, `87`; `git show a0b55f8:tests/test_v250_floor.py \| grep -n FLOOR` → `54`, `84`; `sed -n '54p;84p' tests/test_v250_floor.py` → `GATE_INTERPRETER = "3.14"`, `self.total, self.files = …` | note owner + documentalist + register owner (two digits, six places — or name the declaration instead of a line) |

## 5. Observations — recorded, not raised as returns

| Id | Subject | Reading |
| --- | --- | --- |
| `RS-357` (itso's `IS-25-10`, tester's row count) | the control's reach | `CensusTableFigureTests` reads the **42** rows that state `N OK`; the **28** that state `import error` or `failures=N` are read by nothing, so `\| test_web_security \| failures=8 \| → 55 OK` leaves a shipped row green while the cause column still records eight failures. A missing control, not a false statement — hence a reservation with an owner, not a return. The note's only over-claim about it is `RV-8`(c). |
| `RS-360` (tester's `TN-3`) | the table's row set | `assertGreaterEqual(len(figures), 40)` is the only presence guard: deleting `test_web_read_api`'s row leaves `Ran 53`, `OK`. The note states "70 modules, one row each" and "42 modules collect and pass" — both true here, neither pinned. |
| `RS-358` (itso's `O-1`) | this review's own class | opened for the stale `:54`/`:84` citations and **carried as `RV-9`**, which the implement step must fix; it closes when the six sites name the travel-proof anchor. |
| `RS-359` (itso) | the consultation | the CISA KEV feed and catalogue page refused the tool at `03:10:06Z`/`03:10:19Z`, so `IS-25-09`'s evidence limb does not re-close at this commit; NVD's absent `cisaExploitAdd` fields are corroboration, not a consultation. |
| `RS-349` | the gate timing | 231.453 s here (one sample, beside a 70-module census), 229.476 s and 193.485 s in the tester's two runs, 202.5 / 197.6 s claimed by the implement step, against `RS-325`'s record: a sample, no bound exists. |
| `RS-347` | self-plants | the `..._reddens_...` rows inside `test_carrier_figures` remain self-plants; the shell plants of §2 — this review's and the tester's, five of them — are the evidence that the **shipped** rows redden. |
| itso `O-2` | `PYTHONPATH` on the launch allowlist | the child inherits `PYTHONPATH` while every proxy variable and provider key is dropped; same uid, same cwd, so no boundary is crossed, but the row would read better with the member named deliberately. Forwarded to the developer and `spec_specialist`. |
| itso `O-3` | corrections to the previous contribution | `orchestration/pins.py` is **58** lines, not the `336` the previous note printed; `emSign` appears on 12 lines of pip's vendored `cacert.pem`, not 20; digests must name blob or worktree bytes. None changes a finding. |
| review-2 | self-correction | `RV-6`(a)'s file citation was wrong (§3 above); the implement step's `RD-392` is correct. |

## 6. Increment verdicts at `3e0beb8`

| Increment | Verdict | Basis |
| --- | --- | --- |
| `P0` | accepted with reservations (`RD-314`) — **unchanged** | no `spec/` or `old_spec/` byte in the delta |
| `I1` | accepted with reservations (`RD-327`) — **unchanged** | `RS-276`, `RS-277`, `RS-313` stand |
| `I2a` | **accepted** (`RD-369`) — unchanged | — |
| `I2b` | **accepted with reservations** (`RD-381`) — unchanged | `RS-265`, `RS-266` stand |
| `I3` | accepted with reservations (`RD-328`) — **unchanged** | — |
| `I4a` | accepted with reservations (`RD-345`) — **unchanged** | — |
| `I4b` | accepted (`RD-345`) — **unchanged** | — |
| `I5` | **accepted with reservations** (`RD-382`) — unchanged | `RS-338`, `RS-348`, `RS-272` stand |
| `I6` | accepted with reservations (`RD-356`) — **unchanged** | `RS-336`, `RS-337` stand |
| `I7` | **not accepted** (`RV-7`, `RV-8`, `RV-9`) | `RV-5` and `RV-6` close, but the corrections carry three carrier defects of their own class, each one edit, each fixable here |

Everything the figures state is true: `1955`, the four census rows
`29 / 31 / 52 / 34`, the specification gate `44 + 23 + 6 + 21 + 29`, 39
components, 9 as-built pages, `{RF-1…RF-21}`, the blob `2d27b805…f192` / 4702.
`I7` is not accepted because three sentences say the wrong thing about how they
were obtained, not because a figure is wrong.

## 7. The tester's contribution, reproduced in full for the task-note owner

*(verbatim; the role was delegated as `tester`, profile `agents/tester.md`; the
reviewed SHA, the interpreter and the plant locations are the ones stated in its
header.)*

## Tester contribution — independent acceptance verification of `RV-5` and `RV-6`

**Reviewed commit:** `3e0beb8afb380ad21eaf0d72beef5b96a8c39fc5` (`task/orchestrator-gui-v2.5.0`, HEAD; landing under judgement `e6658f8..3e0beb8`).
**Gate interpreter:** `/mnt/c/DEV/AcpGenerator/.venv/Scripts/python.exe` = CPython **3.14.10** (`os.name = nt`) — every verdict below.
**Census interpreter:** `/usr/bin/python3` = CPython **3.11.16** (`os.name = posix`) — a **census, never a verdict**; used only to check the note's cause column.
**Hygiene:** `git status --porcelain` in `/mnt/c/DEV/AcpGenerator` was empty before and after this step; I wrote nothing inside the repository. All runs, plants and AST scans happened in throwaway clones outside it (`/mnt/c/DEV/tester-r3/repo` at `3e0beb8`, plus `plantA`…`plantE`, each `git clone --no-hardlinks` + `git checkout 3e0beb8`, byte edits only, never committed — real `.git` so the three git-shelling rows behave as in a checkout). No network, no Oracle, no credential.

### 1. What I measured at `3e0beb8`

| # | Reading | Command (cwd = `/mnt/c/DEV/tester-r3/repo` @ `3e0beb8`) | Result |
|---|---|---|---|
| 1 | Full gate, sample 1 | `.venv/Scripts/python.exe -m unittest discover -s tests` | `Ran 1955 tests in 229.476s`, `OK (skipped=6)`, **exit 0**, wall **230.264 s** |
| 2 | Full gate, sample 2 | same | `Ran 1955 tests in 193.485s`, `OK (skipped=6)`, **exit 0** |
| 3 | AST census of `def test_` | `ast.walk` over `tests/test_*.py`, gate interpreter | **1955 over 70 modules** (same 70 at `a0b55f8`, `e6658f8`, `3e0beb8`) |
| 4 | The floor, three readings | `grep -n "^SUITE_FLOOR" tests/support/contracts.py`; `grep -n FLOOR tests/test_v250_floor.py`; `-m unittest tests.test_v250_floor` | `tests/support/contracts.py:80: SUITE_FLOOR = 1955`; `:57: FLOOR = contracts.SUITE_FLOOR`; `:87: self.assertEqual(FLOOR, 1955, "the floor is the release's own count")`; `Ran 3`, `OK` — **1955 = 1955 = 1955 = the runner's `Ran`** |
| 5 | Specification gate (one command) | `-m unittest tests.test_spec_truthup tests.test_spec_blob_pin tests.test_spec_authority tests.test_release_docs tests.test_carrier_figures` | `Ran 123`, `OK` = **44 + 23 + 6 + 21 + 29** |
| 6 | Specification gate, one module each | the same five, one `-m unittest tests.<module>` per invocation | 44 / 23 / 6 / 21 / 29, each `OK` |
| 7 | Modules of the touched cells | `-m unittest tests.test_v250_floor` / `test_design_asbuilt` / `test_design_checklist` / `test_web_providers` | 3 / 31 / 52 / 34, each `OK` |
| 8 | `test_static_scans` by name | `-m unittest tests.test_static_scans` | `Ran 1`, `FAILED (errors=1)` — the documented invocation artefact (no `support` on the path by name); its 16 rows are collected by `discover` |
| 9 | Census table, rows I read | `re.match("^\| \`(test_[a-z0-9_]+)\` \| ([^\|]+?) \| …")` over `### The 3.11.16 census` | **70 rows for 70 modules on disk**, no duplicate, none missing, none extra; **42 rows carry a numeric `N OK`**, 22 `import error`, 6 `failures=N` |
| 10 | Every numeric row vs its module | `census_of()`-equivalent AST scan for each of the 42 | **0 mismatches**; total AST census 1955 |
| 11 | The 3.11.16 census, all 70 modules, one process each (census only) | `for f in tests/test_*.py; /usr/bin/python3 -m unittest tests.$f` | **42 green, 22 import errors (17 × `No module named 'ruamel'`, 5 × `'support'`), 6 modules carrying 25 runtime failures**; every stated reading and every stated cause matches — see §3 |
| 12 | Five figure documents | `grep -o "RF-[0-9]\+"`; `len(COMPONENT_NAMES)`; `len(AS_BUILT_PAGES)` | RF id sets **exactly {RF-1…RF-21}, equal in all three documents** (register / note / release); `COMPONENT_NAMES` **39** with `docs/design/component-inventory.md:41` "The thirty-nine components" and `docs/design/README.md:91` "thirty-nine"; `AS_BUILT_PAGES` **9** with the index's nine rows and its "The nine pages" |
| 13 | Authority blob (unchanged) | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l`; `pins.verdict()` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192`, **4702** lines, `pinned`, pin `9d3c7fb` |
| 14 | Landing scope | `git diff --name-status e6658f8 3e0beb8`; `git diff --stat … -- orchestration/ spec/ old_spec/ agents/ .venv pyproject.toml requirements.lock requirements-db.lock` | 7 files, all **M** (`CHANGELOG.md`, the release record, the note, the register, `tests/support/contracts.py`, `tests/test_carrier_figures.py`, `tests/test_v250_floor.py`), `+238 −32`; **the second command answers nothing** — no product, spec or profile byte moved |
| 15 | Guard inversion (`L12`) | `git diff e6658f8 3e0beb8 -- tests/ \| grep -E "^-" \| grep -v "^---"` | 13 removed lines: 3 + 2 + 1 **docstring** lines, `SUITE_FLOOR = 1953`, `SUITE_HISTORY = (… 1941)`, and `self.assertEqual(FLOOR, 1953, …)` — every one replaced by a **stricter** value (floor raised, ladder appended, not truncated). No `assert` removed, no test deleted or renamed away, no file dropped |

### 2. Acceptance rows (`3e0beb8`)

| Id | Criterion | Status | Method | Evidence |
|---|---|---|---|---|
| `A1` | `RV-5`(a): the AST census of each module equals the number the note's row states, **for every row** | **Pass** | AST scan of all 42 counted rows vs `tests/` on disk, gate interpreter | §1 row 10: **0 mismatches**; the four the review returned read 29 / 31 / 52 / 34 |
| `A2` | `RV-5`(a): the row count the parser reads | **Pass** | my own regex + `census_figures()` semantics | 70 table rows = 70 modules, 42 numeric; the note's "70 modules, one row each" and "42 modules collect and pass" both hold. *Presence* of rows is unguarded — `TN-3` |
| `A3` | `RV-5`(b): my own plant on the shipped table text reddens a shipped row | **Pass** | clone `plantA`, `` \| `test_carrier_figures` \| 29 OK \| `` and `` \| `test_web_providers` \| 34 OK \| `` → `999 OK`, then `-m unittest tests.test_carrier_figures` | `Ran 29`, **`FAILED (failures=2)`** — `CensusTableFigureTests.test_every_count_the_census_table_states_is_its_module_s_census` with `AssertionError: 29 != 999` and `34 != 999` |
| `A4` | `RV-5`(b), stronger: a row the module's self-plant does **not** name also reddens | **Pass** | clone `plantB`, plus `` \| `test_web_read_api` \| 44 OK \| `` → `43 OK` | `Ran 29`, `FAILED (failures=3)`, third subtest `44 != 43` |
| `A5` | `RV-5`(c): the cause text per row is true | **Pass** (70/70 rows) | full 3.11.16 census, one process per module; each row's reading **and** its cause compared | 42 green rows: every `N` equals the census's `Ran N`; 22 import rows: 17 answer `No module named 'ruamel'`, exactly the 5 named answer `'support'` (`test_acpgen_gui`, `test_acpgen_packaging`, `test_runner_parity`, `test_static_scans`, `test_suite_size`); 6 failure rows read exactly `failures=3` (sandbox), `failures=10` (gate), `failures=1, skipped=3` (runtime), `failures=8` (security), `failures=2` (server), `failures=1` (service) = **25**, as stated. Spot checks of the causes: server → "a held store is not removed" (`test_web_server.py:449`) + socket constructed for a refused store; runtime → `test_a_runtime_directory_open_to_others_is_refused`; service → `test_both_branches_are_exercised_on_this_host` (`RS-267`); security → the four `503`/mode rows. One nuance, not a falsehood: `test_v250_floor` reads `OK (skipped=1)` — the floor row skips by design (`BLK-GATE-CENSUS`), so its "3 OK" is green-with-a-skip |
| `A6` | `RV-6`(a): "no other word of that module changed" is gone and the real diff is stated | **Pass** | `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py`; `git diff … \| grep -c "^@@"`; `grep -rn "no other word" docs/` | **`9 7`** over **3 hunks** — reproduced; the phrase survives only as a quotation inside the fix rows, the review record and `CHANGELOG.md`; the note's `RV-4` row now states "`9 +/7 −` over three hunks" |
| `A7` | `RV-6`(b) substance: the floor is two declarations, pinned at 1955 | **Pass** | `grep -n FLOOR tests/test_v250_floor.py`; `-m unittest tests.test_v250_floor` | `:57 FLOOR = contracts.SUITE_FLOOR` beside `:87 self.assertEqual(FLOOR, 1955, …)`; `Ran 3`, `OK`. The independent literal exists and the value is right |
| `A8` | `RV-6`(b) form: the cited anchors resolve at the reviewed SHA | **Fail** | `sed -n '54p;84p' tests/test_v250_floor.py` | `:54` is `GATE_INTERPRETER = "3.14"`, `:84` is `self.total, self.files = scan_test_methods(TESTS_DIR)`. The landing's own docstring grew **+3** lines above both, so `:54`/`:84` became `:57`/`:87` — `TN-2` |
| `A9` | Gate: `Ran N`, `OK`, exit 0, wall time | **Pass** | §1 rows 1–2 | 1955 / `OK (skipped=6)` / 0, **229.476 s** and **193.485 s** (runner); two consecutive clean runs at this SHA, a **sample**, no bound (`RS-349`) |
| `A10` | `N` = AST census = `contracts.SUITE_FLOOR` = the literal in `test_v250_floor.py` | **Pass** | §1 rows 3–4 | 1955 = 1955 = 1955; and 1955 is the floor the census table's own ladder ends at |
| `A11` | The specification gate and its counts | **Pass** | §1 rows 5–6 | `Ran 123`, `OK`; 44 / 23 / 6 / 21 / 29, each green alone |
| `A12` | The five figure documents agree | **Pass** | §1 row 12, `FindingIdSetTests`, `ReleaseDocumentFigureTests`, `ModuleListFigureTests` (all inside the green 29) | RF sets {1..21} in all three, equal both ways; 39 components stated in the test module **and** in both design documents; 9 pages stated in the test module and in the index; authority pair 24 / 7 / 17 re-read from the committed list |
| `A13` | The landing changed no byte under `orchestration/`, `spec/`, `old_spec/`, `agents/` | **Pass** | §1 row 14 | empty diff over all four trees plus the dependency declarations; the authority blob did not move (`2d27b805…`/4702, `pinned`) |
| `A14` | No test or assertion weakened or deleted (`L12`, guard inversion) | **Pass** | §1 row 15; plus the floor plant below | removed lines enumerated; **the floor is red-capable at 1955**: renaming one `def test_` in `tests/test_web_themes.py` gives `Ran 3`, `FAILED (failures=1)`, `1954 not greater than or equal to 1955 : the tests tree carries 1954 test methods, below the floor 1955`, and the census row reddens too (`12 != 11`) |
| `A15` | The 3.11.16 census is not used as a verdict | **Pass** | read of the note/release labels; `tests/test_v250_floor.py` skip branch | the note states "a census, never a verdict (`BLK-GATE-CENSUS`)", keeps "not a regression" withdrawn, and `test_v250_floor` skips its floor row on 3.11.16 (measured `OK (skipped=1)`); `SUITE_CENSUS = 1083` sits apart from `SUITE_FLOOR`; no criterion row in the note or the release takes a verdict from a 3.11.16 reading |
| `A16` | The **first** review's `I7` findings that touch `I7` (`RV-3`: `GateFigureTests`, `SUITE_HISTORY`) still hold after the floor rose to 1955 | **Pass** | clone `plantC`, `Ran 1955` → `Ran 1930` in the note **and** the release record, then `-m unittest tests.test_carrier_figures.GateFigureTests` | clean: `Ran 4`, `OK`; plant: **`Ran 4`, `FAILED (failures=4)`** — `test_the_current_figure_of_both_documents_is_the_floor` (`1953 != 1955` for the note, `1930 != 1955` for the release) and the paired-plant row, once per document; whole module `Ran 29`, `FAILED (failures=4)`. `SUITE_HISTORY` gained 1953 by **append** (`(… 1930, 1941)` → `(… 1930, 1941, 1953)`), so the ladder the documents state is still exactly the ladder the contract allows, and only the `max == floor` row carries the current figure |
| `A17` | The census table is a control *per row value* | **Pass** for values (`A3`, `A4`) | plants `plantD`, `plantE` | **Partial for row presence**: deleting `test_web_providers`'s row reddens only incidentally (`Ran 29`, `FAILED (errors=2)`, `KeyError: 'test_web_providers'`, because the self-plant indexes that key); deleting `test_web_read_api`'s row leaves `Ran 53`, **`OK`**, and deleting `test_web_reader`'s as well leaves `Ran 29`, **`OK`** at **40** counted rows — `TN-3` |

### 3. The two returned defects, judged on their own reproductions

`RV-5` — **closed on all three limbs asked, and on a wider one than asked.** The four stale rows now read 29 / 31 / 52 / 34, which is the AST census of those modules (§1 rows 10, 11) and also what the state was at `a0b55f8` for the three the review named (27 / 31 / 52 / 34) — measured on `git show <rev>:tests/<mod>.py`. The paragraph above the table no longer claims the rows "were re-read at this landing"; it names this worktree and its parent. A row now exists (`CensusTableFigureTests`, 2 rows) that reads **every** counted row of the table and compares it with its module's own `def test_` census, and my own plants redden it — on the two rows the module's self-plant names (`A3`) and on a third it does not (`A4`). The cause column is true row by row against my own 70-module census (`A5`). `RS-354`'s reopen condition is met on its **comparing** branch (`RD-390`).

`RV-6` — **closed for (a) in full, and closed in substance for (b), with a new formal defect in (b).** The "no other word" sentence is gone from the note and the register (it lived in the note at `:194`, not in the register at `:745`; `RD-392` says so), the real `9 +/7 −` over three hunks is stated, and the floor is described as the pair it is (`FLOOR = contracts.SUITE_FLOOR` + the independent `1955` literal). The two line numbers the sentence prints as the output of `grep -n "FLOOR" tests/test_v250_floor.py` are `:57` and `:87` at `3e0beb8`, not `:54`/`:84` — those were the lines at `a0b55f8`, before this landing's own +3-line docstring insertion pushed them down (`TN-2`). The figure the row is judged on is right; the citation does not reproduce.

### 4. Findings

| Id | Severity | Finding | Reproduction at `3e0beb8` | Expected / actual | Owner |
|---|---|---|---|---|---|
| **`TN-1`** | **carrier, fixable ⇒ blocking under `L16`** (no product risk; no verdict reads it) | **The corrected census rows attribute the wrong value to `a0b55f8`.** Four table rows and one paragraph cell now read "23 at `a0b55f8`, 27 after `RV-1`…`RV-4`" / "28 at `a0b55f8`" / "49" / "32", and `RD-391` states "each cell also names the value it held at `a0b55f8` (23 / 28 / 49 / 32)". At `a0b55f8` the modules held **27 / 31 / 52 / 34**; 23 / 28 / 49 / 32 is the state at **`72b1cb0`**. The note therefore contradicts itself: its own `RV-5` row (`docs/tasks/orchestrator-gui-v2.5.0.md:221`) says "…where the modules carry 27 / 31 / 52 / 34 at `a0b55f8`", and the row for `test_carrier_figures` says both "23 at `a0b55f8`" **and** "27 after the `RV-1`…`RV-4` rows", which are the same commit | `ast` census of `git show <rev>:tests/<mod>.py`: `a0b55f8` → 27 / 31 / 52 / 34; `72b1cb0` → 23 / 28 / 49 / 32. Cited at `docs/tasks/orchestrator-gui-v2.5.0.md:279-283` (paragraph) and `:322, :323, :324, :360` (rows), `docs/tasks/run-0f551bf6afd1-decisions.md:865` (`RD-391`) | expected: each cell names the commit whose tree holds the value it prints. actual: the historical value is attributed to the wrong commit | note owner + register owner (one word per row: `a0b55f8` → `72b1cb0`) |
| **`TN-2`** | **carrier, fixable ⇒ blocking under `L16`** | **The floor citation does not resolve.** The note's `RV-6` row prints `grep -n "FLOOR" tests/test_v250_floor.py` → "`54:FLOOR = contracts.SUITE_FLOOR`, `84: self.assertEqual(FLOOR, 1955, …)`", and the landing row, the release record, `CHANGELOG.md`, the register's `3l` row and `RD-393` all repeat "`:54`" and "`:84`" as current readings | `grep -n "FLOOR" tests/test_v250_floor.py` → **`57:FLOOR = contracts.SUITE_FLOOR`**, **`87:  self.assertEqual(FLOOR, 1955, …)`**; `sed -n '54p;84p'` → `GATE_INTERPRETER = "3.14"` / `self.total, self.files = scan_test_methods(TESTS_DIR)`; `git diff e6658f8 3e0beb8 -- tests/test_v250_floor.py` → the two hunks above the literal net **+3** lines | expected: the named command's output at the reviewed SHA. actual: off by the three lines this landing itself inserted above the anchors; the pair and its value are true | note owner + register owner + documentalist (two digits, six places) |
| **`TN-3`** | low — **coverage gap, red-capable control missing** (no false claim) | **The census table's row *set* is not pinned.** `assertGreaterEqual(len(figures), 40)` is the only row-count guard, and no row compares the table's module set with the 70 modules on disk; the note nevertheless states "70 modules, one row each" and "42 modules collect and pass" as fact | `plantE`: delete `` \| `test_web_read_api` \| 44 OK \| `` → `-m unittest tests.test_carrier_figures tests.test_release_docs tests.test_v250_floor` → **`Ran 53`, `OK`**; delete `test_web_reader`'s row too → 40 counted rows, **`Ran 29`, `OK`**. Only the two rows the self-plant names are guarded (deleting `test_web_providers`'s raises `KeyError` → `errors=2`) | expected: a vanished row reddens, as a changed digit does. actual: two named/silent row losses stay green; a new module given no row stays green | tester (row set vs `sorted(TESTS_DIR.glob("test_*.py"))`), note owner (`RS-357` at the register owner's numbering) |
| **`TN-4`** | observation | **"one sample" carrying two timings and a spread.** The landing row reads "one sample of the same command …, **202.5 s** and **197.6 s**, a spread of 4.9 s"; the release record quotes only 202.5 s and the register calls it "one sample". My two samples at this SHA are 229.476 s and 193.485 s | `sed -n '246p' docs/tasks/orchestrator-gui-v2.5.0.md`; my §1 rows 1–2 | expected: one sample states one figure, two samples are called two. actual: the sentence is internally inconsistent; the implementer's timings are unverifiable from the tree (`RS-349`, `RS-325` stand — no bound is claimed anywhere, which is correct) | note owner (one word) |

No finding is taken against a criterion this step did not measure, and nothing previously accepted is re-failed (`RD-351`, `RD-373`, `RD-385`). `RV-1`…`RV-4` and the six `VF-`/`RF-` rows they closed were re-measured only as regression: `test_carrier_figures` 29, `test_design_checklist` 52, `test_design_asbuilt` 31, `test_web_providers` 34, all `OK`.

**My verdict on `I7`'s cell.** Its acceptance text — "every figure row regenerated by its named command" — is met by measurement, and the two returned defects no longer reproduce (`RV-5`) or reproduce only in substance-correct form (`RV-6`). `TN-1` and `TN-2` are, however, the same class one notch weaker: they are false statements about the tree introduced by this landing's own corrections, both fixable by the implement step in a single edit, and neither has a red-capable control. Per `L16` I do not sign `I7` as accepted until they are corrected — but I record explicitly that they carry no product, spec, data or security risk, and that an `I7` verdict must not be read as failing because of the figures: 1955, 29 / 31 / 52 / 34, 44 / 23 / 6 / 21 / 29, 39, 9 and {RF-1…RF-21} are all true at `3e0beb8`.

### 5. Coverage limits

- **Gate interpreter only for verdicts.** Every verdict above is 3.14.10 (`os.name = nt`). My 3.11.16 run is a **census**: I used it to test the note's cause column (`A5`), never to accept or refuse a row, and the six modules that fail there (`25` runtime failures, `22` import errors) are the recorded host families, not regressions — "not a regression" stays withdrawn until a parent-commit comparison exists.
- **The implementer's figure samples are unverifiable from the tree.** Their 202.5 s / 197.6 s and the release record's ladder of timings cannot be re-measured at their commits; my two samples are at `3e0beb8` only, and a sample is not a bound (`RS-349`).
- **No mutation run and no coverage measurement** were taken for this landing, so the profile's §1 mutation and ≥80 % targets remain unevidenced for this release (`RS-355` stands).
- **Rendered behaviour untouched:** painted contrast, focus-ring appearance, the opened window, the collapsed `<details>` and the appended record stay `BLK-WEB-RENDER` (`RS-264`, `RS-272`, `RS-281`); `AF_UNIX` limbs stay `BLK-AF-UNIX` (`RS-276`).
- **My plants are in-memory or byte edits in throwaway clones, not committed mutants**, and the three `..._reddens_...` rows of the module (`test_a_changed_census_digit_reddens_the_row`, `test_a_changed_figure_reddens_the_pair`, `test_a_dropped_row_reddens_the_equality`) remain self-plants (`RS-347`); my shell plants — not those rows — are the evidence that the shipped rows redden.
- **No doc-citation control exists.** Nothing in `tests/` reads a `:line` citation of `docs/`, so `TN-2`'s class is unguarded by construction; only `tests/test_carrier_figures.py` reads the note at all.
- **Two clean full discovers are recorded at `3e0beb8`** (§1 rows 1–2); `RS-290`'s reopen condition asks three at one reviewed SHA, and the third is not mine to claim.
- Out of my scope and not re-measured: the ITSO verdict at the unchanged blob (`2d27b805…`/4702, `pinned` — issued and withheld, `RD-331`/`RD-347`), `RS-351`…`RS-353`, and the `prod` answers owed to the next run's `OD` report. No secret, credential or personal datum is recorded here; no Oracle endpoint was contacted and no network request was made.

## 8. The ITSO's contribution, reproduced in full for the task-note owner

*(verbatim; the role was delegated as `itso`, profile `agents/itso.md`.)*

## ITSO contribution — security re-review of release `v2.5.0` at `3e0beb8`

**Reviewed SHA:** `3e0beb8afb380ad21eaf0d72beef5b96a8c39fc5` (HEAD of `task/orchestrator-gui-v2.5.0`).
**Landing under judgement:** `e6658f8` + `3e0beb8`. Measured precisely: `git log --oneline e6658f8..3e0beb8` → **1 commit** (`3e0beb8`); the two-commit landing is `a0b55f8..3e0beb8` → **2 commits** (`e6658f8` the review note, `3e0beb8` the carrier fix). Both notations are used below wherever the distinction matters.
**Interpreters:** gate `.venv/Scripts/python.exe` = CPython **3.14.10**, `os.name = nt`, no `AF_UNIX`, no `getuid` — every verdict reading. Census `/usr/bin/python3` = CPython **3.11.16**, `os.name = posix`, `AF_UNIX`/`SO_PEERCRED` present — labelled *census* wherever used, never a verdict.
**Hygiene:** every plant, clone and probe ran outside the repository (`/mnt/c/DEV/itso-r3/{lead,clone,census,plant1..4,probes}`, built with `git archive 3e0beb8 | tar -x` or `git clone --no-hardlinks`). No Oracle connection, no credential, secret or key value handled or recorded. **Phase `dev`**: everything below is a reservation and blocks neither this step nor the delivery (`agents/team_lead.md` rule 10); `agents/itso.md` §3's blocking rules apply in `prod`.

### 1. Acceptance rows

| Id | Criterion (what the landing claims or what a security control needs) | Status | Method | Evidence at `3e0beb8` |
|---|---|---|---|---|
| `A1` | The landing touches no product code, no `spec/` and no `old_spec/` byte | **Pass** | `git diff --name-status e6658f8 3e0beb8`; path filter; **tree-hash equality** | 7 paths: `CHANGELOG.md`, `docs/releases/v2.5.0.md`, `docs/tasks/orchestrator-gui-v2.5.0.md`, `docs/tasks/run-0f551bf6afd1-decisions.md`, `tests/support/contracts.py`, `tests/test_carrier_figures.py`, `tests/test_v250_floor.py`, `+238 −32`. `git diff --name-only a0b55f8 3e0beb8 -- orchestration/ spec/ old_spec/ agents/ pyproject.toml requirements.lock requirements-db.lock docs/design/` → **empty**. `git rev-parse <rev>:<path>` tree comparison → `orchestration` `1fca74c4…`, `spec` `0cb2c0dc…`, `old_spec` `065561f9…`, `agents` `83f9d00c…`, `pyproject.toml`, both locks and `README.md` **identical** at `a0b55f8` and `3e0beb8`; only `tests`, `docs`, `CHANGELOG.md` differ |
| `A2` | The two-commit framing is accurate | **Pass, with a range correction** | `git log --oneline` on both ranges | `e6658f8..3e0beb8` = 1 commit; `a0b55f8..3e0beb8` = 2 commits, `8 files, +609 −32`. `e6658f8` alone = 2 files, `+371 −0` (the review note and the register) |
| `A3` | The authority blob and the pin did not move; `pins.verdict()` still says `pinned` | **Pass** | `git show 3e0beb8:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l`; `pins.measure()`, `pins.verdict()` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / **4702** — byte- and line-identical at `9d3c7fb`, `c2c7476`, `72b1cb0`, `a0b55f8`, `e6658f8`, `3e0beb8`; `PINNED_COMMIT = 9d3c7fb`, `measure() = {'sha256': '2d27b805…f192', 'lines': 4702}`, `verdict() = pinned` |
| `A4` | The verdict issued at the previous SHA still describes this tree | **Pass** | comparison of `A1` + `A3` + dependency declarations | the security clause set (the authority blob) and every product module are byte-identical across both landings, and no dependency declaration moved, so the `a0b55f8` verdict is **re-issued, not re-made** |
| `A5` | Endpoint ownership and peer identity | **Partial** — census **Pass**, verdict interpreter **Blocked/Fail** (`IS-25-03`, `IS-25-04` stand) | `probe_a_endpoint.py` (census), `probe_b_peer.py` (both), `probe_c_controls.py` §A (both) | census: `endpoint(root)` → `/run/user/1000/acpgen-orchestrator/01515696bc550028.sock`, dir mode **0o700**, socket mode **0o600**, `endpoint_is_live` **True**, second bind → `BridgeUnavailable: The host-side write service already holds its endpoint.`, after unlink `endpoint_is_live False`. Gate: `runtime_root() None`, `endpoint(root)` → `<root>\service.sock` (**inside the workspace**), `prepare_endpoint_directory(root) None`, `family_available() False`, `bind_listener` → `… this host has no AF_UNIX.` |
| `A6` | `peer_refusal()` fails closed | **Fail** (carried, Medium) | `probe_b_peer.py` on both interpreters; `grep -rn peer_refusal tests/ \| wc -l` | gate: `Bare() / Broken() / object() / ForeignCred(12345)` → **all `None`** (admitted). census: `Bare/Broken/object` → `None`; foreign uid → `'The request came from another user.'`; real `socketpair` own uid → `None`. `tests/` drives it **0** times; `orchestration/` references it 3 times |
| `A7` | Six mutating route classes sit behind `Host` + same-`Origin` + `confirm` | **Pass** | source read + `tests.test_web_security` | `server.py:102-107` = six `mutate:{control,rotate,launch,usage,provider,model}` rows; `_host_ok` `:1458` exact authority equality; `_origin_ok` `:1461` absent-`Origin` only for `GET/HEAD`, else exact `http://<authority>`; `"confirm": payload.get("confirm") is True` `:1641`; dispatch guard `:1724` → `403`; suite `Ran 55, OK` |
| `A8` | Launch/probe environment allowlist | **Pass, with a named limb** | `probe_c_controls.py` §D, both interpreters | `LAUNCH_ENV_KEYS = ('PATH','SYSTEMROOT','PYTHONPATH','HOME','LANG')` (`bridge.py:178`); planted `HTTP_PROXY/HTTPS_PROXY/ALL_PROXY/NO_PROXY/OPENAI_API_KEY/ANTHROPIC_API_KEY/AWS_SECRET_ACCESS_KEY/PYTHONSTARTUP/NODE_OPTIONS` → **none survived**; child keys `['HOME','PATH','PYTHONPATH','SYSTEMROOT']` (gate) / `['HOME','LANG','PATH','PYTHONPATH']` (census); **planted `PYTHONPATH=/tmp/itso-planted-modules` survives** (see §5, `O-2`) |
| `A9` | Agent/model literal validation before any spawn | **Pass** | `probe_c_controls.py` §B | `validate_choice`: `'glm-4.6'`, `'claude-sonnet-4-5'` accepted; `'a;b'`, `'$(id)'`, `'a b'`, `'-x'`, `'../m'`, `'m/../x'`, 200×`x` → one fixed echo-free `WorkflowError`; `''`/`None` → `None`. Pattern `^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$`, max 128 (`state.py:71-72,219`) |
| `A10` | Egress custody and loopback pinning | **Pass** | `probe_c_controls.py` §C; source read | `loopback_refusal`: `127.0.0.1`, `localhost`, `::1` → `None`; `example.com`, `10.0.0.1`, `0.0.0.0` → refusal sentence; `OLLAMA_HOST = 127.0.0.1` module literal; `loopback_json` (`bridge.py:944`) builds `http.client` only, compares `status != 200`, follows no redirect, builds no TLS context |
| `A11` | One audit row per mutation | **Fail** (carried, Low) | `grep -rn "\.audit(" orchestration/*.py orchestration/web/*.py` | **`bridge.py:602` only** — the `control` verb; `rotate`, `launch`, `usage`, `provider`, `model` write none |
| `A12` | Secret absence — six surfaces and tracked files | **Pass on the measured surfaces / Partial on the audit-row limb** | `tests.test_web_transcript`; `git ls-tree -r --name-only 3e0beb8 \| grep -Eic …`; `git grep -E '<key shapes>' 3e0beb8`; delta scan | transcript suite `Ran 32, OK` (`***REDACTED***` asserted); suspicious tracked names → **0**; key-shape sweep → prose compounds (`sk-accepted`, `sk-branches-and-releases`) and synthetic literals (`tests/support/web_fixtures.py:40`, `tests/test_web_transcript.py:202,350`) only; the delta adds **2 prose lines** about secrets and no value |
| `A13` | No security assertion weakened in the delta | **Pass** | `git diff e6658f8 3e0beb8 -- tests/ \| grep -E '^-[^-]'` | 14 removed lines, all figure prose and the two floor literals (`SUITE_FLOOR = 1953`, `assertEqual(FLOOR, 1953, …)`); **no `assert` removed without a stronger replacement**; `MUTATING_ACTIONS`, `LAUNCH_ENV_KEYS`, `PROVIDERS`, `OLLAMA_MODEL_CELLS` untouched (`git diff -U0 … \| grep -E '^[+-][A-Z_]+ = '` → only `SUITE_FLOOR`, `SUITE_HISTORY`) |
| `A14` | The delta does not weaken or accidentally couple a security control | **Pass, plus one new Low** | 4 plants (§5) + AST census | anti-deletion coupling **strengthened** (P2); one evidence gap opened (`IS-25-10`, Low) |
| `A15` | `RV-5` and `RV-6` are actually closed at this SHA (the landing's own claim) | **Pass on the figures; `O-1` on one citation** | my own plant + census re-read + `grep -n FLOOR` | P1: the tester's `999 OK` plant → `Ran 29, FAILED (failures=2)`, `32 != 999`; census rows re-read on 3.11.16 → `29 / 31 / 52 / 34` (as the note now states); `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py` → `9 7`; `FLOOR = contracts.SUITE_FLOOR` and `assertEqual(FLOOR, 1955, …)` exist — **at `:57` and `:87`, not the `:54`/`:84` the delta states** (`O-1`) |
| `A16` | `agents/itso.md` §1 consultation complete at this commit | **Partial — one source blocked** | see §6 | NVD, EPSS, OSV (per-vuln), GHSA, PSF, Oracle, MSRC, PyPI answered and are timestamped; **CISA KEV refused the tool** (304-byte refusal, both feed and catalogue page) → `IS-25-09`'s evidence limb does not re-close here |
| `A17` | Dependency severities re-stated at this SHA | **Pass** | §7 | one Critical, one Medium, one mitigated interpreter, four packages clean against their advisory ranges |
| `A18` | Gate is green at this SHA | **Pass** | `.venv/Scripts/python.exe -m unittest discover -s tests` in a clean clone | `Ran 1955`, `OK (skipped=6)`, exit 0, **200.244 s** — one sample, inflated by a concurrent tester suite on the same host, no bound claimed (`RS-349`) |

### 2. What the landing touches, and the "no product byte" claim

```
git diff --numstat e6658f8 3e0beb8
16  0  CHANGELOG.md
14  2  docs/releases/v2.5.0.md
48 17  docs/tasks/orchestrator-gui-v2.5.0.md
67  0  docs/tasks/run-0f551bf6afd1-decisions.md
 9  8  tests/support/contracts.py
76  0  tests/test_carrier_figures.py
 8  5  tests/test_v250_floor.py
```

**The claim is verified, and by a stronger method than a path filter.** A path list can miss a rename or a case change; a tree hash cannot. `git rev-parse <rev>:orchestration` returns the same object id at `a0b55f8` and `3e0beb8` (`1fca74c436ebf106ca641f51e48bd40df61b5cc0`), and the same holds for `spec`, `old_spec`, `agents`, `pyproject.toml`, `requirements.lock`, `requirements-db.lock`. No product module, no working spec, no authority text and no role profile moved. Two per-file readings confirm it at blob level: `orchestration/bridge.py` = `d32d8484a282ac9f76626fac…` / 1457 lines at both SHAs, `orchestration/web/server.py` = `e64a3be9071fc3fb2a98d9f5…` / 1912 lines at both.

*Convention note recorded so the next review is not misled:* those digests are **blob** bytes (`git show <rev>:path | sha256sum`, LF). The same files hash differently on disk (`sha256sum orchestration/bridge.py` → `355dc76b87cb9c302f0cbaf9…`) because `core.autocrlf=input` and the worktree carries CRLF. The previous note's `orchestration/` triple was taken on worktree bytes; both conventions must name themselves (`O-3`).

### 3. The authority blob, the pin, and the standing blob-pin rule

| Reading | Command | Result at `3e0beb8` |
|---|---|---|
| Authority blob | `git show 3e0beb8:old_spec/acpgen_and_monitor.spec \| sha256sum` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` |
| Line count | `git show 3e0beb8:old_spec/acpgen_and_monitor.spec \| wc -l` | `4702` |
| Pin constants | `pins.PINNED_COMMIT / AUTHORITY_SHA256 / AUTHORITY_LINE_COUNT` | `9d3c7fb` / `2d27b805…f192` / `4702` |
| Verdict function | `pins.measure()`, `pins.verdict()` | `{'sha256': '2d27b805…f192', 'lines': 4702}`, **`pinned`** |
| Identical across the release line? | `for r in 9d3c7fb c2c7476 72b1cb0 a0b55f8 e6658f8 3e0beb8` | every SHA → `2d27b805…` / `4702` |

**The blob did not move and the pin did not move, so the specification verdict issued at `2d27b805…f192` still binds, and the ITSO verdict issued at `a0b55f8` still describes this tree.** Nothing was written under `spec/` or `old_spec/`, so the standing blob-pin rule (`AGENTS.md`) is not engaged and no re-review of the security clause set is owed at a new blob. The verdict below is therefore **re-issued, not re-made** — the same posture the register records at `RD-387`.

### 4. Carried findings re-measured at `3e0beb8`

Every reading below was taken by me at this SHA; none is copied from the previous note.

| Id | Subject | Severity at `3e0beb8` | Command that proves the state | Reading |
|---|---|---|---|---|
| `IS-25-01` | `pip 26.2.1` inside `CVE-2026-133949` | **Critical — stands** | `NVDCVE-2026-133949` (§6); `grep -c 'eMudhra\|emSign' .venv/Lib/site-packages/pip/_vendor/certifi/cacert.pem`; `grep -i '^certifi' .venv/Lib/site-packages/pip/_vendor/vendor.txt`; `git rev-parse <rev>:requirements.lock` | CVSS 4.0 **9.3 CRITICAL** (`cna@python.org`), `pip < 26.2.2`; the wheel's `cacert.pem` is 234 354 bytes with **8 `eMudhra` and 12 `emSign` lines**, incl. `emSign Root CA - G1`, `emSign ECC Root CA - G3`, `emSign Root CA - C1`; `vendor.txt` lists `requests==2.34.2`, `setuptools==70.3.0` and **no `certifi` line**; `requirements.lock` is byte-identical to what the previous review measured; fix available (`pip 26.3`, §6) |
| `IS-25-02` | `setuptools 84.2.1` inside `CVE-2026-145817`, unpinned | **Medium — stands** | NVD record; `https://pypi.org/pypi/setuptools/json` | CVSS 4.0 **5.7** / CVSS 3.x **4.7** MEDIUM, `setuptools through 84.2.1`; PyPI latest is still **84.2.1** → **no fixed release exists**; the artefact is in no lock; needs a time-bound acceptance |
| `IS-25-03` | `nt` endpoint inside the workspace, no mode, no peer identity | **High — stands, re-measured** | `probe_c_controls.py` §A on the gate interpreter | `runtime_root() None`; `endpoint(root)` → `<root>\service.sock`, i.e. *inside the console workspace*; `prepare_endpoint_directory(root) None` (measures nothing); `family_available() False` → the service cannot bind at all on this interpreter, which is why the finding stays latent |
| `IS-25-04` | `peer_refusal()` fails open; no control drives it | **Medium — stands, re-measured** | `probe_b_peer.py` on both interpreters; `grep -rn peer_refusal tests/ \| wc -l` → `0` | gate: **every** input admitted including a parsed foreign uid 12345 (`os.getuid` absent → `None`); census: bare/broken peer admitted, foreign uid refused; the function is driven by no test on either interpreter |
| `IS-25-05` | bind-before-listen collision window | **Low — stands** | `sed -n '1285,1294p' orchestration/bridge.py`; module byte-identical to `a0b55f8` | `listener.bind(path)` → `os.chmod(path, ENDPOINT_MODE)` → `listener.listen(8)`: a bound-but-unlistening socket answers `ECONNREFUSED`, so `endpoint_is_live` can read a live service as stale in that window |
| `IS-25-06` | five of six mutating classes unaudited | **Low — stands** | `grep -rn "\.audit(" orchestration/*.py orchestration/web/*.py` | one row, `bridge.py:602` (`action=f"control:{verb}"`); `rotate`, `launch`, `usage`, `provider`, `model` write none, and the destructive model uninstall is among them |
| `IS-25-07` | model literal validated by non-empty only | **Low — stands** | `sed -n '1197,1200p' orchestration/bridge.py` | `if not isinstance(name, str) or not name.strip()` — no shape, length or `..` check, unlike `state.validate_choice`; the name lands as a JSON body key, and `measurements_path()` is fixed |
| `IS-25-08` | `confirm` is a boolean, not a credential | **Low — stands** | `grep -n '"confirm"' orchestration/web/server.py`; `grep -rn "token" orchestration/web/assets/*.js` | `server.py:1641` `payload.get("confirm") is True`; no service token on the wire, so a scripted same-origin `POST` carries the gesture |
| `IS-25-09` | evidence gap: mandatory source unconsultable | **Medium — re-opens at this consultation** | §6, KEV rows | the CISA KEV feed and catalogue page both refused the tool at `03:10:06Z` / `03:10:19Z` (304-byte refusal). NVD's own KEV mirror fields are absent on all three CVEs (`cisaExploitAdd` absent, `03:10:27–28Z`), and the same catalogue was read by this role at `02:44:07Z` today with membership verified absent — corroboration, not a consultation |

**None of `IS-25-01`…`IS-25-08` moves at this landing**, because no product byte moved: the findings are properties of unchanged code and an unchanged dependency closure.

### 5. Did the delta weaken or couple a security control?

The delta's only executable content is two new test rows (`CensusTableFigureTests`) plus figure literals. Four plants, all in throwaway trees outside the repository:

| Plant | Command | Reading | Verdict |
|---|---|---|---|
| `P1` — the tester's plant, rebuilt on the shipped text: two census rows → `999 OK` in `docs/tasks/orchestrator-gui-v2.5.0.md` | `.venv/Scripts/python.exe -m unittest tests.test_carrier_figures` in `plant1` | `Ran 29`, **`FAILED (failures=2)`** — `AssertionError: 32 != 999 : the census table states 999` | the **shipped** row reddens; `RV-5` genuinely closes |
| `P2` — **delete one security test** (`test_headings_start_at_three_and_never_mint_a_seventh`) from `tests/test_web_transcript.py` in `plant2` | `-m unittest tests.test_carrier_figures` then `tests.test_v250_floor` | census row `FAILED (failures=1)`; floor row `FAILED (failures=1)` | **the delta strengthens an anti-deletion control over a security suite**: before this landing only the total floor caught a deleted security test; now the module's own census row catches it too. No security control weakened, one gained |
| `P3` — rewrite the census row `\| test_web_security \| failures=8 \| … into `\| test_web_security \| 55 OK \|`, leaving the "8 failures in two classes" sentence in the next cell (`plant4`) | `-m unittest tests.test_carrier_figures` | `Ran 29`, **`OK`** — the false pass is not caught | **new gap** → `IS-25-10`: the row that records the security suite's *eight failures on the census interpreter* can be turned into an asserted pass, because `CENSUS_ROW` only matches `\| \`test_x\` \| N OK \|` |
| `P3′` — control for `P3`: the same row at `54 OK` | same command | `FAILED (failures=1)` | the row *is* live where it is read, so the gap is coverage, not a dead check |

Measured coverage: the note's census table carries **70** rows; `census_figures()` reads **42**; **28** rows are read by no control, including `| test_web_gate | failures=10 |` and `| test_web_security | failures=8 |`. `CensusTableFigureTests` also introduces no new execution: `census_of()` only `ast.parse`s a module file, and `census_figures()` only reads a document — so no security test decision now depends on the figure machinery, and the new rows are interpreter-independent (a static `def test_` count, not a 3.11.16 reading).

### 6. Mandatory vulnerability-intelligence consultation (`agents/itso.md` §1)

Consultation window **2026-12-09T03:09:25Z – 03:11:37Z** (UTC), taken by me at `3e0beb8`. Only public identifiers were sent (package names, versions, CVE ids) — no project name, path, schema or datum.

| Source | URL / feed | Consulted (UTC) | Result at `3e0beb8` |
|---|---|---|---|
| NVD / CVE API 2.0 | `https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=…` | `03:09:50.003Z`, `03:09:50.884Z`, `03:09:51.756Z` | **Reached.** `CVE-2026-133949` 9.3 CRITICAL `pip < 26.2.2`; `CVE-2026-145817` 5.7 / 4.7 MEDIUM `setuptools through 84.2.1`; `CVE-2026-115557` 9.4 CRITICAL, mitigated release list below |
| NVD KEV mirror fields | same records | `03:10:27Z`, `03:10:27.896Z`, `03:10:28.744Z` | **Reached.** `cisaExploitAdd` absent on all three — corroboration only |
| EPSS (FIRST) | `https://api.first.org/data/v1/epss?cve=…` | `03:09:58.162Z`, `03:09:59.043Z`, `03:10:00.072Z` | **Reached.** `133949` **0.00581** (pct 0.49289), `145817` **0.00215** (0.12589), `115557` **0.00871** (0.60220); all dated `2026-12-08` |
| GitHub Security Advisories | `https://api.github.com/advisories?ecosystem=pip&affects=<pkg>` and `/advisories/<GHSA>` | `03:10:29Z`–`03:11:12.549Z` | **Reached.** pip `GHSA-qwm4-qh6w-59xr` `< 26.2.0` → pin **not** affected; setuptools `GHSA-xmj3-9gf7-h52w` `>= 38.2.2, < 84.1.0` → pin **not** affected; cryptography `GHSA-m2h6-j472-rp4c` `>= 45.0.0, < 49.0.0` → **not** affected; pytest `GHSA-6w46-j5rx-g56g` `< 9.0.3` → **not** affected; Pygments `GHSA-5239-wwwm-4pmq` `< 2.20.0` → **not** affected; certifi `GHSA-6q48-6c7w-9gw2` (`CVE-2026-144304`) `>= 2019.03.09, < 2026.10.18` → covers pip's vendored vintage, and **certifi is neither installed nor in any lock** (`import certifi` → `No module named 'certifi'`; 0 hits in both locks and `pyproject.toml`); oracledb and `ruamel.yaml` → **0 advisories** |
| OSV | `https://api.osv.dev/v1/vulns/<cve>`; `https://api.osv.dev/v1/query` | `03:10:16.775Z`, `03:10:17.586Z`, `03:10:18.654Z`; query `03:10:09.523Z` | **Per-CVE reached; per-package query blocked.** `CVE-2026-133949` record `modified 2026-12-08T06:45:53Z` lists **`26.2.1`** in `versions` and `introduced 0 → fixed 26.2.2`; `CVE-2026-145817` `last_affected 84.2.1`; `CVE-2026-115557` too. `POST /v1/query` is the documented per-package form and the tool refuses automated `GET` on it |
| CISA KEV | `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`; `https://www.cisa.gov/known-exploited-vulnerabilities-catalog` | `03:10:06.869Z`, `03:10:19.933Z` | **NOT REACHED — evidence gap.** Both answered a 304-byte "the site does not allow automated access" refusal; the tool forbids mirrors, archives and proxies, so no substitute path was taken. Membership of the three CVEs is therefore **unverified at this consultation**, and an unconsulted source is not a clean source (`IS-25-09` re-opens; `RS-359`) |
| Vendor — PSF releases | `https://www.python.org/downloads/release/python-31410/`, `…-31411/` | `03:11:13.893Z`, `03:11:16.378Z` | **Reached.** 3.14.10 exists (superseded by 3.14.11, released Dec 8 2026) |
| Vendor — PSF incident statement | `https://discuss.python.org/t/information-for-python-users-regarding-emudhra-emsign-ca-certificate-security-incident/109576` | `03:11:36.814Z` | **Reached.** Mitigated releases **3.15.2, 3.14.10, 3.13.18, 3.12.16, 3.11.18**; the denylist is compiled into `_ssl` |
| Vendor — Oracle | `https://www.oracle.com/security-alerts/` + keyword sweep | `03:11:18.267Z`, `03:11:31.909Z` | **Reached.** No occurrence of `oracledb`, `Data Transforms` or `python` in the 17 008-byte listing |
| Vendor — Microsoft MSRC | `https://api.msrc.microsoft.com/cvrf/v3.0/updates` | `03:11:19.430Z` | **Reached.** Windows / Mariner product documents; no product in this closure |
| PyPI (fix availability) | `https://pypi.org/pypi/pip/json`, `…/setuptools/json` | `03:10:01.151Z`, `03:10:02.517Z` | **Reached.** `pip` latest **26.3** (fix exists); `setuptools` latest **84.2.1** (**no** fixed release) |

### 7. Dependency findings, severity re-stated at `3e0beb8`

The closure is unchanged from the previous review (`requirements.lock`, `requirements-db.lock`, `pyproject.toml` tree-identical), so this is a re-statement, not a re-discovery.

| Artefact | Resolved | Advisory / score | State at this tree | Disposition |
|---|---|---|---|---|
| `pip` | **26.2.1** (lock- and hash-pinned, installed) | **`CVE-2026-133949`** 9.3 CRITICAL, CWE-295, EPSS 0.00581, not KEV per NVD mirror | the wheel vendors the compromised roots (8 `eMudhra` / 12 `emSign`); mitigation is the interpreter denylist — present on gate 3.14.10, **absent** on census 3.11.16 | **`IS-25-01` Critical, open.** Fix exists: regenerate the lock at `pip ≥ 26.2.2` (26.3) |
| `setuptools` | **84.2.1** (in no lock) | **`CVE-2026-145817`** 5.7 / 4.7 MEDIUM, CWE-176, EPSS 0.00215 | no `exclude_package_data`, no `MANIFEST.in`; the normalisation path is unreachable here | **`IS-25-02` Medium, open**; **no fixed release** → time-bound acceptance required |
| CPython gate | **3.14.10** | `CVE-2026-115557` 9.4 CRITICAL, EPSS 0.00871 | a **mitigated** release per PSF; denylist compiled (not functionally exercised here) | **Pass with a declared gap** |
| CPython census | **3.11.16** | below the mitigated 3.11.18 | census interpreter only; any `pip install --require-hashes` under it is unmitigated | **Recorded, outside the verdict path** |
| `cryptography` 51.0.1, `oracledb` 4.0.2, `cffi` 2.1.1, `pycparser` 3.12, `typing_extensions` 4.16.0 | **not installed** | GHSA cryptography `>= 45.0.0, < 49.0.0` → 51.0.1 outside; oracledb 0 records | no reachable path in this tree | **Not affected; latent** |
| `ruamel.yaml` 0.19.1, `pytest` 9.2.0, `pluggy` 1.7.0, `packaging` 26.4, `Pygments` 2.21.0, `colorama` 0.4.6, `iniconfig` 2.3.1 | match the lock exactly | every range ends below the pin (pytest `< 9.0.3`, Pygments `< 2.20.0`) | console/test closure only | **Not affected** |

### 8. Findings

#### `IS-25-10` — **Low** — the delta's new figure control cannot see the rows that record security outcomes

*New at this landing; an evidence-integrity defect, not an exploitable vulnerability; it changes no verdict.*

**Impact.** `tests/test_carrier_figures.CensusTableFigureTests` (new in `3e0beb8`) compares every census row that reads `| \`test_x\` | N OK |` with the module's own `def test_` count. Of the note's **70** census rows it reads **42**; the **28** rows that record a non-pass outcome are read by nothing — including `| test_web_gate | failures=10 |` and `| test_web_security | failures=8 | … 8 failures in two classes …`. The security suite's census outcome can therefore be stated as a pass with the failure sentence left standing beside it, and no shipped row reddens. The claim `RV-5` was returned for ("every figure row regenerated by its named command") holds for 42 of 70 rows.

**Reproduction** (throwaway tree, `git archive 3e0beb8 | tar -x -C /mnt/c/DEV/itso-r3/plant4`):

```
cd /mnt/c/DEV/itso-r3/plant4
.venv/Scripts/python.exe -m unittest tests.test_carrier_figures     # Ran 29, OK   (baseline)
sed -i 's/^| `test_web_security` | failures=8 |/| `test_web_security` | 55 OK |/' \
    docs/tasks/orchestrator-gui-v2.5.0.md
.venv/Scripts/python.exe -m unittest tests.test_carrier_figures     # Ran 29, OK   <-- not caught
sed -i 's/^| `test_web_security` | 55 OK |/| `test_web_security` | 54 OK |/' …
.venv/Scripts/python.exe -m unittest tests.test_carrier_figures     # FAILED (failures=1) <-- control
```

**Owner:** tester + note owner. **Reopen condition:** a row compares every row of the census table — including those stating `failures=N`, with their cause column — or the note may state a pass only where the number equals the census run's own outcome. **`RS-357`.**

#### `O-1` — carrier, non-security — the delta's own citations are stale in the commit that writes them

`RV-6(b)` returned "`FLOOR = 1953`" against `FLOOR = contracts.SUITE_FLOOR`; the closure now cites the pair `:54` / `:84` in **four** places — `docs/tasks/orchestrator-gui-v2.5.0.md:223` and `:246`, `docs/releases/v2.5.0.md:95`, `CHANGELOG.md:120` — while `tests/test_v250_floor.py` at `3e0beb8` reads:

```
57:FLOOR = contracts.SUITE_FLOOR
87:        self.assertEqual(FLOOR, 1955, "the floor is the release's own count")
```

The two docstring paragraphs this same commit rewrote pushed both lines down by three. `git show 3e0beb8:tests/test_v250_floor.py | grep -n FLOOR` → `57`, `87`. This is exactly the class `RV-6` was returned for (a sentence the tree contradicts), produced by the fix for it, and it is a defect the implement step can fix in one line each (`L16`). It is **not** a security finding. **Owner:** note owner, release-record owner, CHANGELOG owner. **`RS-358`.**

#### `O-2` — observation — `PYTHONPATH` is on the launch allowlist

`LAUNCH_ENV_KEYS` (`bridge.py:178`, mirrored by `contracts.LAUNCH_ENV_KEYS` and asserted set-equal at `tests/test_web_service.py:1108`) includes `PYTHONPATH`, so a planted `PYTHONPATH=/tmp/itso-planted-modules` in the parent reaches the launched child on both interpreters, while every proxy variable and every provider key is dropped. The child runs `sys.executable -m orchestration start <abs path>` with the same uid, `cwd` and filesystem access as its parent, so no privilege boundary is crossed and the row stays **Pass**; but the previous review's "child env keys `['HOME','PATH','SYSTEMROOT']` only" was a *measurement of an environment*, not a proof of the allowlist's content, and the prompt/launch rows would read better with `PYTHONPATH` named as a deliberate member. Forwarded to the developer and the `spec_specialist` for a one-word justification in the pinned rule, not as a finding.

#### `O-3` — observation — self-corrections to the previous contribution

(a) The previous note's `orchestration/` triple read `1457 + 336 + 1912` lines; `orchestration/pins.py` is **58** lines at `3e0beb8` (and at `a0b55f8`), so the middle figure is a transcription error and is corrected here. (b) `emSign` occurrences in pip's vendored `cacert.pem` are **12** lines by my count, not 20. (c) Digests quoted in §2 name blob bytes; the previous note's named worktree bytes (`O-3` above). None of the three changes any finding.

### 9. Verdict

> **ITSO verdict — issued and withheld, re-issued at `3e0beb8afb380ad21eaf0d72beef5b96a8c39fc5`.**
>
> **The landing changes no security surface.** `e6658f8` writes two documents; `3e0beb8` writes two test files, one support module, three documents and the CHANGELOG. `orchestration/`, `spec/`, `old_spec/`, `agents/`, `pyproject.toml` and both locks are **tree-identical** to `a0b55f8`, so the "no product code, spec or old_spec byte" claim is **verified**, and the authority blob is unmoved at `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / **4702** with `pins.verdict()` = `pinned` (`PINNED_COMMIT = 9d3c7fb`). The verdict issued at the previous SHA therefore **still describes this tree** and is re-issued, not re-made. The delta weakens no security assertion, and it **strengthens** one: deleting a security test now reddens a module-level census row as well as the floor (`P2`).
>
> It remains **withheld** for the unchanged blocking set: one **Critical** (`IS-25-01`, `pip 26.2.1` inside `CVE-2026-133949`, 9.3, with the compromised eMudhra/emSign roots still inside pip's vendored trust store), one **High** (`IS-25-03`, the `nt` endpoint inside the workspace, without mode or peer identity), and two **Medium** (`IS-25-02`, `setuptools 84.2.1` inside `CVE-2026-145817` with **no fixed release**; `IS-25-04`, `peer_refusal()` admitting a foreign peer on the verdict interpreter with no control driving it). `IS-25-05`…`IS-25-08` stand as Low and tracked. **`IS-25-09` does not re-close at this commit**: the CISA KEV source refused the tool at `03:10:06Z` and `03:10:19Z`, and an unconsulted source is not a clean source (`RS-359`), even though the CVE set is unchanged and membership was verified absent 26 minutes earlier in this run. One new **Low** (`IS-25-10`) and two carrier observations (`O-1`, `O-2`) are recorded; none of the three is attributed to a product change.
>
> **Phase `dev`: this withheld verdict is recorded and blocks nothing** — not this review step, not the integration, not the delivery (`agents/team_lead.md` rule 10, `agents/itso.md` §3). In `prod` it would block. No finding above is caused by `3e0beb8`'s own delta.

### 10. Normative rule wording for the `spec_specialist` (`agents/itso.md` §6)

Blocking findings must arrive as requirements, not as recurring review findings. `R-A-61`…`R-A-63` remain **not in force** (`contracts.LAST_REQUIREMENT = "R-A-60"`); the wording below is handed over verbatim for the next amendment write and the next blob.

| Id | Status | RFC 2119 wording | Acceptance check |
|---|---|---|---|
| `R-A-61` | **owed** (was owed at `a0b55f8` too) | The host-side write service **MUST** place its endpoint in a directory only its owner can enter, on **every** host, and **MUST** refuse to start when it cannot measure that directory's mode. A host that cannot provide such a directory **MUST** refuse mutations rather than fall back to a path inside the console workspace. | a probe on the gate host reads the endpoint's parent mode; a `0777` parent and an `nt` host with no owner-only directory each produce a refusal sentence and no bound socket; a plant that restores the workspace fallback reddens. |
| `R-A-62` | **owed** | The service **MUST** establish the peer identity of every connection **before** it reads a request byte, and **MUST** close a connection it cannot attribute. An unavailable peer-credential mechanism **MUST** be recorded as an unenforced skip and **MUST NOT** be treated as an admitted peer. | a test **MUST** drive the peer check with a foreign uid, a broken socket and a socket with no credential, and each **MUST** be refused; a plant that makes any of the three `None` reddens. |
| `R-A-63` | **owed** | Every mutating route class **MUST** write exactly one audit row per attempted mutation, carrying the action, the outcome and the actor, and **MUST** write it on the refusal path as well. | a scripted `POST` to each of the six `mutate:` classes produces one audit row; a plant that removes the row from any class reddens a suite-wide count. |
| `R-A-64` | **new, for `IS-25-01`/`IS-25-02`** | The runtime dependency closure **MUST NOT** pin an artefact at a version inside a known-affected advisory range, and where **every** interpreter permitted to execute that artefact is not at or above a release that mitigates it, the closure **MUST** be regenerated. An artefact with no fixed release **MUST** carry a time-bound, documented risk acceptance naming the interpreter and the permitted use. | the review records, per pinned artefact, the advisory id, the affected range, the fixed version and the mitigation state of every interpreter that may run it; the lock regeneration reddens a test that reads pin ⇄ advisory. |
| `R-A-65` | **new, for `IS-25-10`** | A carrier figure **MUST** be regenerated by a named command, and a cell that records a non-pass outcome **MUST** state that outcome and its cause in a form a shipped row reads, and **MUST NOT** be stated as a pass anywhere in the same table. | rewriting any census cell to `OK` while its cause column still records a failure **MUST** redden a shipped row. |

Under the `dev` rule these arrive as reservations; under `prod` they would be conditions of approval.

### 11. Reservations opened or closed by this step

| Id | Statement | Owner | Reopen condition |
|---|---|---|---|
| `RS-357` | the delta's census-table control reads 42 of 70 rows; the 28 that record non-pass outcomes — including `test_web_security failures=8` and `test_web_gate failures=10` — are read by nothing, and a false `N OK` beside a standing failure sentence reddens no row (`IS-25-10`, plant `P3`) | tester + note owner | a row compares the `failures=N` rows with a census run on that interpreter and their cause column, **or** the note states a pass only where the number is that outcome |
| `RS-358` | the delta's own citations of the floor (`:54` / `:84` in the note ×2, the release record and the CHANGELOG) are stale by three lines at `3e0beb8`, where the declarations read `:57` and `:87` (`O-1`) | note owner + release-record owner + CHANGELOG owner | each citation names the declaration rather than a line, **or** the three line numbers are re-anchored at the commit that writes them |
| `RS-359` | the CISA KEV feed and catalogue page were refused by the tool at this consultation (`03:10:06Z`, `03:10:19Z`), so KEV membership of `CVE-2026-133949`, `CVE-2026-145817`, `CVE-2026-115557` is unverified at `3e0beb8`; corroboration only from NVD's absent `cisaExploitAdd` fields and this role's `02:44:07Z` reading (`catalogVersion 2026.12.08`, count 1815) | itso (feeds) + primary thread | the KEV feed answers at one commit and the three CVEs are checked in it, **or** an equivalent first-party KEV source is authorised for automated consultation |
| `RS-353` | **closes**: OSV now carries `CVE-2026-133949` with `26.2.1` listed in `versions` and `introduced 0 → fixed 26.2.2` (record `modified 2026-12-08T06:45:53Z`, read `03:10:16.775Z`), so the "OSV answers 0" premise no longer holds. The multi-source cross-check stays this role's standing procedure | itso (feeds) | — |
| `RS-354` | **its closure stands for the rows it names** (42 of 70, `P1` reddens) — recorded here only so the register knows the limit; the uncovered 28 are `RS-357`, not a re-opening | tester + note owner | as `RS-357` |
| `RS-351`, `RS-352`, `RS-355`, `RS-356`, `RS-344`…`RS-350`, `RS-301`, `RS-325`, `RS-336`, `RS-337`, `RS-338` | **carried unchanged**: this landing regenerates no lock, holds no fixed `setuptools` release, runs no mutation or coverage measurement, replays no historical delta, and writes no `orchestration/` byte | as each names | each row's own condition |

`IS-25-01`…`IS-25-08` remain visible in every subsequent review by `agents/itso.md` §3; nothing here is formally risk-accepted.

### 12. Coverage limits

- **One interpreter carries the verdict.** Every verdict reading is 3.14.10 (`os.name = nt`). The `AF_UNIX` endpoint, the peer-credit path and the socket modes are therefore **unmeasurable on the verdict interpreter** (`family_available() False`); the readings in `A5`/`A6` on 3.11.16 are a **census** and are labelled as such. `IS-25-03`/`IS-25-04` are exactly the findings this asymmetry creates, and no review of this run can close them on `nt`.
- **One gate sample**, 200.244 s with a concurrent tester suite on the host: a sample, not a bound (`RS-349`). Two further clean discovers were recorded by the previous step and the tester at `a0b55f8`; the tree's suite content changed by two rows.
- **No mutation run and no coverage measurement** was taken for this landing, so the tester's §1 targets stay unevidenced (`RS-355`); my four plants are byte edits in throwaway trees, not committed mutants.
- **OSV's per-package query could not be issued** (POST-only endpoint, automated `GET` refused); affectedness was verified per CVE record and per GHSA range instead. The KEV catalogue could not be consulted at all (`RS-359`), so this review's §1 consultation is **complete on six sources and incomplete on one**.
- **Not measured, by design of this landing**: rendered pixels, painted contrast, focus-ring appearance and window-or-tab behaviour (`BLK-WEB-RENDER`, `RS-264`, `RS-272`); live provider CLIs (`BLK-PROVIDER-CLI`, `RS-265`); Ollama download progress (`RS-266`); POSIX-mode limbs on a POSIX *application* host (`BLK-POSIX-MODE`, `RS-262`, `RS-276`, `RS-313`); live-token masking through a real provider stream.
- **`IS-25-01` is not functionally demonstrated.** I measured the compromised roots inside pip's vendored trust store and the mitigation asymmetry between the two interpreters; I did not exercise a TLS handshake against a certificate under a compromised root, so the exploitability statement rests on the advisory's own `pip < 26.2.2` range plus the file-level reading.
- **No byte of the repository was written** by this step. The tests, clones, plants and probes live under `/mnt/c/DEV/itso-r3/`; `git status --porcelain` at `3e0beb8` reads `0` lines, before and after.

*No secret, credential, key or personal datum is recorded in this contribution; no Oracle endpoint and no database were contacted; the only network requests were the public advisory sources of §6, carrying package names, versions and CVE identifiers and nothing project-internal.*

## 9. Reservations opened or carried by this step

| Id | Statement | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-357` | the census-table control reads 42 of 70 rows; the 28 that record `import error` or `failures=N` are read by nothing, so a false `N OK` beside a standing failure sentence reddens no shipped row (`IS-25-10`, the tester's row count) | tester + note owner | a row compares every row of the table — including the `failures=N` rows against a census run and their cause column — **or** the note states a pass only where the number is that outcome |
| `RS-358` | the landing's own floor citations (`:54`/`:84`) are three lines stale at `3e0beb8` (`:57`/`:87`); tracked as **`RV-9`** | note owner + documentalist + register owner | the six sites name the declaration or the corrected lines, and a citation row reads them |
| `RS-359` | the CISA KEV feed and catalogue page were refused at this consultation (`03:10:06Z`, `03:10:19Z`), so KEV membership of the three CVEs is unverified at this commit; `IS-25-09`'s evidence limb does not re-close | itso (feeds) + primary thread | the KEV feed answers at a reviewed commit and the three CVEs are checked in it, **or** an equivalent first-party source is authorised |
| `RS-360` | the census table's row **set** is not pinned: a deleted row leaves the suite green (`Ran 53`, `OK`), and a module added without a row would read as complete | tester + note owner | a row compares the table's module set with `sorted(TESTS_DIR.glob("test_*.py"))` |
| `RS-354` | **closes for the rows it names** (42 of 70; changed digit and deleted test both redden); its two limits are `RS-357` and `RS-360` | tester + note owner | as `RS-357` / `RS-360` |
| `RS-351`, `RS-352`, `RS-353`, `RS-355`, `RS-356` | carried unchanged — this landing regenerates no lock, holds no fixed `setuptools` release, adds no feed, runs no mutation or coverage measurement and replays no historical delta (`RS-353` closes on the ITSO's reading: OSV now carries `CVE-2026-133949` with `26.2.1` listed) | as each names | each row's own condition |
| `RS-344`…`RS-350`, `RS-301`, `RS-325`, `RS-336`, `RS-337`, `RS-338` | carried unchanged: this landing writes no `orchestration/`, `spec/` or `old_spec/` byte and moves no authority blob | as each names | each row's own condition |
| `IS-25-01`…`IS-25-08` | carried at the same severities (one Critical, one High, two Medium, four Low); `IS-25-10` is new and Low | itso | each finding's own disposition |

## 10. Handover

- **Task-note owner** (`docs/tasks/orchestrator-gui-v2.5.0.md`): a paragraph
  naming this review and its SHA; `RV-5` and `RV-6` re-confirmed with their
  reproductions; the three returned rows `RV-7`, `RV-8`, `RV-9` with the
  corrected readings (`72b1cb0` for 23 / 28 / 49 / 32, `:57`/`:87` for the floor,
  "two samples" for 202.5 s and 197.6 s); this review's one gate sample
  (`231.453 s`, beside a 70-module census on the same host).
- **Documentalist** (`docs/releases/v2.5.0.md`): its `RV-5` row is accurate and
  stands; its `RV-6` row must stop naming the register (`:124-125`), and its floor
  citation (`:95`) must read `:57`/`:87`. `CHANGELOG.md` carries `RV-7` and
  `RV-9` in its bullet.
- **Register owner** (`docs/tasks/run-0f551bf6afd1-decisions.md`): §3m, the
  decisions `RD-395`…`RD-402` and the reservations `RS-357`…`RS-360`, written by
  this step.

## 11. What this step does not decide

`RV-7`, `RV-8` and `RV-9` go back to implement; the console owns the step
transition and the merge. The `prod` answers to the open questions stay owed to
the next run's `OD` report (`agents/team_lead.md` rule 10): the `nt` endpoint,
`peer_refusal`, the audit row, the lock regeneration and the `/launch` key map.
No secret is recorded here, and none is committed.
