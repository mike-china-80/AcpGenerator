# Review 2 — run `0f551bf6afd1`, release `v2.5.0`, at `a0b55f8`

Read-only review of `task/orchestrator-gui-v2.5.0` at
`a0b55f834ee01bd297f074579852a0309e41482d`, against the approved plan
([run-0f551bf6afd1-plan.md](run-0f551bf6afd1-plan.md), revision 2) and the request
(`spec/orchestrator_gui.md`). Phase `dev`: nothing here blocks a step
(`agents/team_lead.md` rule 10), but a **defect the implement step can fix still
fails review** (`L16`), so the increment whose own acceptance cell a finding
touches is not accepted.

The landing under judgement is `72b1cb0..a0b55f8` — two commits: `656f2f3` (the
previous review's note) and `a0b55f8` (the four returned defects). Nothing
accepted by the validation or by the previous review is re-failed (`RD-351`,
`RD-373`).

`git status --porcelain` was empty before and after this step. No `spec/`,
`old_spec/`, `agents/`, `orchestration/` or `tests/` byte was written by it; the
only files it writes are this note and §3k of the run register. Every plant ran
in a throwaway tree outside the repository
(`/mnt/c/DEV/plants-review16/lead`, `git archive a0b55f8 | tar -x`).
Interpreters: gate `.venv/Scripts/python.exe` = CPython **3.14.10**
(`os.name = nt`, no `AF_UNIX`); census `/usr/bin/python3` = **3.11.16**.

## 1. What is judged

All ten increments (`P0`, `I1`, `I2a`, `I2b`, `I3`, `I4a`, `I4b`, `I5`, `I6`, `I7`)
have landed, so nothing is still to come and no finding is taken against an
increment that has not been attempted. Only the four increments the previous
review returned — `I2b` (`RV-1`), `I5` (`RV-2`), `I7` (`RV-3`, `RV-4`) — are
re-judged, because `a0b55f8` claims to close them. Everything the validation and
the previous review accepted keeps its verdict.

## 2. Readings this review took itself (`L17`)

| Reading | Command | Result at `a0b55f8` |
| --- | --- | --- |
| Full gate, gate interpreter | `.venv/Scripts/python.exe -m unittest discover -s tests` | `Ran 1953`, `OK (skipped=6)`, exit 0 in **199.259 s** — one sample, not a bound (`RS-349`; the tester's two runs read 197.245 s and 190.827 s) |
| AST census of `def test_` | `ast` over `tests/test_*.py`, HEAD against `72b1cb0` | **1953 over 70 modules** at HEAD, **1941** at `72b1cb0`, delta **+12**: `test_carrier_figures` 23 → 27 (+4), `test_design_asbuilt` 28 → 31 (+3), `test_design_checklist` 49 → 52 (+3), `test_web_providers` 32 → 34 (+2); no module added or removed |
| The floor | `contracts.SUITE_FLOOR`, `tests/test_v250_floor.py` | `SUITE_FLOOR = 1953`; `FLOOR = contracts.SUITE_FLOOR` with the independent literal at `tests/test_v250_floor.py:84` (`assertEqual(FLOOR, 1953, …)`); `Ran 3`, `OK` |
| Authority blob and pin | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l`, `pins.verdict()` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / **4702**, `pinned`, `PINNED_COMMIT = 9d3c7fb` — **the blob did not move at this landing** |
| Specification gate | `tests.test_spec_truthup test_spec_blob_pin test_spec_authority test_release_docs test_carrier_figures` | `Ran 121`, `OK` (44 + 23 + 6 + 21 + 27) |
| The modules the four closures own | one `-m unittest tests.<module>` per module | `test_web_providers` **34**, `test_carrier_figures` **27**, `test_design_checklist` **52**, `test_design_asbuilt` **31**, `test_web_service` **74**, `test_v250_floor` **3** — every count the note states, each `OK` |
| The landing's scope claim ("no product code changed") | `git diff --name-only 72b1cb0..HEAD` | 13 paths: the six test files, `tests/support/contracts.py`, `CHANGELOG.md`, three documents, two design pages, and the previous review note — **no `orchestration/`, `spec/`, `old_spec/` or `agents/` byte** |
| No guard weakened (`L12`) | `git diff 72b1cb0..HEAD -- tests/ \| grep '^-'` | removed lines are the raised floor literals, two docstring paragraphs, and one assertion pair replaced by an equality against a contract literal — no `assert` removed without a replacement that catches the same violation |
| Finding-id sets | `grep -oE "RF-[0-9]+"` over the three documents | **21 / 21 / 21** |
| No secret | `git grep` for key shapes over the branch diff and the tracked tree | prose about masking only; no key, token or credential value |
| Census interpreter, re-read where this review needed it | `/usr/bin/python3 -m unittest tests.<module>` | `test_carrier_figures` `Ran 27` `OK`; `test_design_checklist` `Ran 52` `OK`; `test_design_asbuilt` `Ran 31` `OK`; `test_web_providers` `Ran 34` `OK`; `test_web_service` `Ran 74` `FAILED (failures=1)` (the `RS-267` endpoint row) — see `RV-5` |

## 3. The four returned defects: all four close

Each row is this review's own re-run in a throwaway tree, with its own plant, and
each plant reddens the **shipped** row rather than a copy of it (`L4`, `L17`).

| Id | Increment | Status | Reproduction re-run here |
| --- | --- | --- | --- |
| `RV-1` | `I2b` | **closed** | `tests/support/contracts.py:45` holds `OLLAMA_MODEL_CELLS` — `("llama3:8b-instruct", "4.7 GB", "Q4_K_M")`, `("mistral:7b-text", "4.1 GB", "Q4_0")` — compared with the seeded fixture by one row and with the served table by another, both through one `model_cell_problems()`. **The plant reddens the shipped row**: `views_json.ollama`'s two keys read from each other's field → `Ran 34`, `FAILED (failures=3)`, `test_each_model_renders_its_size_and_its_quantization` answering `"llama3:8b-instruct: the size column states 'Q4_K_M', not '4.7 GB'"`. Restored: `Ran 34`, `OK` |
| `RV-2` | `I5` | **closed** | `WireframeTests` reads the record's first fence, holds the eight labels to its own tuple and resolves them against the page rows of `server.ROUTE_TABLE`; `IndexRowTests` holds the index's nine rows and their markers to `AS_BUILT_PAGES`. **Both plants redden shipped rows**: the `/launch` box cut from `docs/design/orchestrator-console.md:56-75` → `Ran 52`, `FAILED (failures=1, errors=1)` on `test_the_eight_documents_of_the_record_are_drawn` (`'/launch'` absent); the `launch-surface.md` row deleted from `docs/design/as-built/index.md` → `Ran 83`, `FAILED (failures=2)` on `test_the_index_introduces_exactly_the_nine_pages` |
| `RV-3` | `I7` | **closed** | `GateFigureTests` reads every four-figure `Ran` reading of both documents, holds each to `contracts.SUITE_HISTORY` plus the floor and the census, and requires each document's highest reading to be the floor. **The plant reddens it**: `Ran 1953` → `Ran 1930` in the note and in the release record → `Ran 27`, `FAILED (failures=4)` — the current-figure row and the plant row, once per document |
| `RV-4` | `I7` carrier | **closed** | `tests/test_v250_floor.py:9` now reads "the twelve tests those closures add"; the AST census agrees, `1930 − 1918 = 12`, and this landing's own delta is `1953 − 1941 = 12` over the four modules of §2 |

`RS-340`, `RS-341`, `RS-342` and `RS-343` are closed by those measurements. The
two independent reviews reproduce the same result: the `tester` re-ran all four
with its own clones and its own plants (§7), and the `itso` found no security
regression in the delta (§8).

## 4. Findings

Each is a defect the implement step can fix on this branch (`L16`), so `I7` is
not accepted at this commit.

| Id | Increment | Finding | Reproduction | Owner |
| --- | --- | --- | --- | --- |
| **`RV-5`** | `I7` — the 3.11.16 census table and the note's per-module figures | **Blocking (stale figure + no control).** The note states four census readings this landing invalidated: `test_carrier_figures` **23** where the module now carries **27**, `test_design_asbuilt` **28 → 31**, `test_design_checklist` **49 → 52**, `test_web_providers` **32 → 34** (`docs/tasks/orchestrator-gui-v2.5.0.md:291,292,293,329`). The paragraph above the table still says those five rows "were re-read at this landing" and that "no test of its module was added, removed or renamed by this landing" — false for four of them at HEAD. No row regenerates the note's per-module or census figures either: `ReleaseDocumentFigureTests` reads the **release record** only and its `FIGURE_PAIR` needs a space after the backticked module name, so `\| \`test_x\` \| 23 OK \|` cannot match | `/usr/bin/python3 -m unittest tests.test_carrier_figures` → `Ran 27`, `OK`; `…tests.test_design_asbuilt` → `Ran 31`; `…tests.test_design_checklist` → `Ran 52`; `…tests.test_web_providers` → `Ran 34`. The tester's plant sets two census rows to `999 OK` in a clone and runs `tests.test_carrier_figures tests.test_release_docs tests.test_v250_floor` → `Ran 51`, **`OK`** | tester + note owner (re-read the four rows on 3.11.16, and either give each row its measuring commit or add a row that compares it with the module) |
| **`RV-6`** | `I7` carrier | **Blocking (two false claims, one line each).** (a) The register's `RV-4` row says "no other word of that module changed" (`docs/tasks/run-0f551bf6afd1-decisions.md:745`); `tests/test_v250_floor.py` moves **9 insertions / 7 deletions** in three hunks — both docstring paragraphs were rewritten to state 1941 and 1953. (b) The note's landing row says "`test_v250_floor.py`'s own literal (`FLOOR = 1953`)" (`docs/tasks/orchestrator-gui-v2.5.0.md:220`), and the module reads `FLOOR = contracts.SUITE_FLOOR` (`:54`); the independent literal is the assertion at `:84`. The figure is right in both cases and the pin is independent; the statements about how are not | `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py` → `9 7`; `grep -n "FLOOR" tests/test_v250_floor.py` → `54:FLOOR = contracts.SUITE_FLOOR`, `84: self.assertEqual(FLOOR, 1953, …)` | note owner + register owner (one sentence each) |

## 5. Observations — recorded, not raised as blockers

| Id | Subject | Reading |
| --- | --- | --- |
| `TN-4` (tester) | the gate timing | 199.259 s here, 197.245 s and 190.827 s in the tester's two runs, against the note's `221.6 s` / `202.9 s` and the `193.3–197.3 s` band: a sample, no bound exists (`RS-349` stands) |
| `RS-347` | the `..._reddens_...` rows remain self-plants inside the modules that own the controls | unchanged; the shell plants of §3 — this review's and the tester's — are the evidence that the shipped rows redden |
| tester artefact | a git-less extraction of `git archive a0b55f8` reads `FAILED (failures=2, errors=1)` | three rows shell out to `git` (`test_release_docs`, `test_web_profiles`, `test_web_security`); all three pass in a checkout. An invocation artefact, not a defect |
| `RS-301`, `RS-325`, `RS-336`, `RS-337`, `RS-338` | carried | untouched: this landing writes no `orchestration/`, `spec/` or `old_spec/` byte |
| `IS-25-01`…`IS-25-08` | carried, severities re-measured | `IS-25-09` **closes** (every mandatory source answered at this commit, KEV membership verified absent); its lock limb continues as `RS-351` |

## 6. Increment verdicts at `a0b55f8`

| Increment | Verdict | Basis |
| --- | --- | --- |
| `P0` | accepted with reservations (`RD-314`) — **unchanged** | no `spec/` or `old_spec/` byte in the delta |
| `I1` | accepted with reservations (`RD-327`) — **unchanged** | `RS-276`, `RS-277`, `RS-313` stand |
| `I2a` | **accepted** (`RD-369`) — unchanged | `VF-1`'s set equality and its plant re-verified at this tree |
| `I2b` | **accepted with reservations** (`RV-1` closes) | size and quantization now compared with a contract literal and with the served body; plant reddens. `RS-265`, `RS-266` (no provider CLI run here) stand |
| `I3` | accepted with reservations (`RD-328`) — **unchanged** | no product byte in the delta |
| `I4a` | accepted with reservations (`RD-345`) — **unchanged** | — |
| `I4b` | accepted (`RD-345`) — **unchanged** | — |
| `I5` | **accepted with reservations** (`RV-2` closes) | the wireframe and the index row now red-capable. `RS-338`, `RS-348`, `RS-272` stand |
| `I6` | accepted with reservations (`RD-356`) — **unchanged** | `RS-336`, `RS-337` stand |
| `I7` | **not accepted** (`RV-5`, `RV-6`) | `RV-3` and `RV-4` close, but the census table states four stale readings and carries no regenerating row, and two carrier sentences contradict the tree |

## 7. The tester's contribution, reproduced in full for the task-note owner

*(verbatim; the role was delegated as `tester`, profile `agents/tester.md`; the
reviewed SHA, the interpreter and the plant locations are the ones stated in its
header.)*

Verification complete. Here is the contribution.

---

## Tester contribution — independent acceptance verification of `RV-1`…`RV-4`

**Reviewed commit:** `a0b55f8` (`task/orchestrator-gui-v2.5.0`, HEAD, `git status --porcelain` empty before and after).
**Gate interpreter:** `.venv/Scripts/python.exe` CPython 3.14.10. **3.11.16** (`/usr/bin/python3`) used for no verdict.
**Method:** one clean clone of `a0b55f8` under `/mnt/c/DEV/plants-tester/` plus one throwaway clone per plant (byte edits only, never committed); no product code, no Oracle, no credentials, no network. Nothing was written inside the repository.

### Acceptance rows

| Id | Criterion | Status | Command | Reading |
| --- | --- | --- | --- | --- |
| `RV-1a` | The served size/quantization now fails when the value is wrong | **Pass** | `-m unittest tests.test_web_providers` in the clone, then in a clone with `views_json.ollama`'s two keys swapped (`size` reads `quantization`, `quantization` reads `size`) | clean: `Ran 34`, `OK`. Plant: `Ran 34`, `FAILED (failures=3)`; shipped row `ModelListValueTests.test_each_model_renders_its_size_and_its_quantization` → `Lists differ: ["llama3:8b-instruct: the size column states 'Q4_K_M', not '4.7 GB'", …] != []` |
| `RV-1b` | The expectation is independent of the module under test | **Pass** | `grep -n OLLAMA_MODEL_CELLS tests/support/contracts.py tests/test_web_providers.py`; read `ModelListValueTests` | one literal tuple in `tests/support/contracts.py:45`, compared with the seeded fixture (`support/web_fixtures.py:696-701`) by one row and with the parsed served body by another. Neither comparison reads `views_json`'s cells |
| `RV-2a` | The `/launch` wireframe is guarded | **Pass** | `-m unittest tests.test_design_checklist tests.test_design_asbuilt`, then in a clone with the `/launch` drawing cut from `docs/design/orchestrator-console.md` (1356 chars from line 56 to the `/profiles/{id}` label, the row's own cut span) | clean: `Ran 83`, `OK`. Plant: `Ran 83`, `FAILED (failures=1, errors=1)`; shipped row `WireframeTests.test_the_eight_documents_of_the_record_are_drawn` (`'/launch'` missing from the set); the plant row errors `ValueError: substring not found`; `test_design_asbuilt` unaffected |
| `RV-2b` | The as-built index row is guarded | **Pass** | same pair, in a clone with the `` | `launch-surface.md` | `` row deleted from `docs/design/as-built/index.md` | clean: as above. Plant: `Ran 83`, `FAILED (failures=2)`; shipped row `IndexRowTests.test_the_index_introduces_exactly_the_nine_pages` (`launch-surface.md` absent); the plant row also fails (`104 != 103`) |
| `RV-2c` | The drawing resolves against a route table, not prose | **Pass** | read `served_page_routes()` | set built from `server.ROUTE_TABLE` GET/page rows; a drawn label the build does not serve reddens |
| `RV-3a` | The gate figure in note **and** release record regenerates | **Pass** | `-m unittest tests.test_carrier_figures`, then in a clone with `Ran 1953` → `Ran 1930` in both documents (4 + 1 occurrences) | clean: `Ran 27`, `OK`. Plant: `Ran 27`, `FAILED (failures=4)` — `test_the_current_figure_of_both_documents_is_the_floor` and `test_a_lowered_gate_figure_reddens_both_rows`, each once per document |
| `RV-3b` | Each document is guarded on its own | **Pass** | `-m unittest tests.test_carrier_figures.GateFigureTests` in a clone with only `docs/releases/v2.5.0.md` lowered (`Ran 1953` → `Ran 1941`) | `Ran 4`, `FAILED (failures=2)`, both subtests naming `v2.5.0.md` only; the note's subtest stays green |
| `RV-4a` | The delta word is correct | **Pass** | `grep -n "the twelve tests those closures add" tests/test_v250_floor.py` | `tests/test_v250_floor.py:9`; `grep "the ten tests"` on the tree answers nothing |
| `RV-4b` | The census agrees with the floor and with `contracts.SUITE_FLOOR` | **Pass** | AST scan of `def test_*` over `tests/test_*.py`; `git grep -h 'def test_' <sha> -- 'tests/test_*.py' \| wc -l`; module run | census **1953 over 70 modules** = `SUITE_FLOOR = 1953` = runner's `Ran 1953`; `FLOOR = contracts.SUITE_FLOOR` and the row at `:84` pins the literal `1953`; delta verified: 1930 at `792f1e1` − 1918 at `db8d04b` = **12**; `test_v250_floor` `Ran 3`, `OK` |
| `GATE` | The gate at `a0b55f8` | **Pass** | `cd <clone> && .venv/Scripts/python.exe -m unittest discover -s tests` | sample 1: `Ran 1953 tests in 197.245s`, `OK (skipped=6)`, exit 0, 198 s wall. sample 2: `Ran 1953 tests in 190.827s`, `OK (skipped=6)`, exit 0, 191 s wall |
| `REG-1` | Modules the four closures touch | **Pass** | one line per module in the clone | `test_web_providers` 34 `OK`; `test_carrier_figures` 27 `OK`; `test_design_checklist` 52 `OK`; `test_design_asbuilt` 31 `OK`; `test_v250_floor` 3 `OK`; `test_web_service` 74 `OK` |
| `REG-2` | Specification gate | **Pass** | `-m unittest tests.test_release_docs`, `tests.test_spec_truthup`, `tests.test_spec_blob_pin`, `tests.test_spec_authority` | 21 / 44 / 23 / 6, all `OK` — matches the note's "21 + 44 + 23 and 6" |
| `REG-3` | Nothing previously accepted (`P0`, `I1`, `I3`, `I4a`, `I4b`, `I6`) reddens | **Pass** | the two clean full discovers above | 1953/1953 collected, 0 failures, 0 errors, 6 named skips |
| `FIG-1` | Shipped figures hold | **Pass** | `len(COMPONENT_NAMES)`, `len(AS_BUILT_PAGES)`, `grep -oE "RF-[0-9]+" ... \| sort -u \| wc -l`, contract read | **39** components, **9** pages, **8** wireframes, **21 / 21 / 21** `RF-` ids (register / note / release), floor 1953, `SUITE_HISTORY` six readings, `SUITE_CENSUS` 1083, authority triple 24/7/17, census table **70** rows |
| `FIG-2` | This landing changed no product byte | **Pass** | `git diff --stat 656f2f3 a0b55f8` | 12 files, 494/37 lines, none under `orchestration/`, `spec/`, `old_spec/`, `agents/` |
| `FIG-3` | Every figure row regenerated by its named command | **Partial** | plants on the note's census rows and on the release record's module pair | release record guarded (see `TN-1`); the note's per-module figures are regenerated by **no** row, and four of them are stale at `a0b55f8` |

### Findings

| Id | Severity | Reproduction | Expected / actual | Owner |
| --- | --- | --- | --- | --- |
| `TN-1` | low (documentation carrier; `L1` class, not a verdict) | In a clone: `` `test_web_providers` \| 32 OK `` → `999 OK` and `` `test_carrier_figures` \| 23 OK `` → `999 OK` in the note, then `-m unittest tests.test_carrier_figures tests.test_release_docs tests.test_v250_floor`; contrast in a second clone: `test_carrier_figures` 27 → 26 in `docs/releases/v2.5.0.md`, then `-m unittest tests.test_carrier_figures` | expected: a figure row reddens (plan `I7`: "every figure row regenerated by its named command"). actual: note plant `Ran 51`, `OK`; release plant `Ran 27`, `FAILED (failures=1)` on `ReleaseDocumentFigureTests.test_every_module_the_release_document_names_is_collected_at_that_count`. Consequence: the 3.11.16 census rows read `test_web_providers` 32, `test_carrier_figures` 23, `test_design_checklist` 49, `test_design_asbuilt` 28 where the tree carries **34 / 27 / 52 / 31** | task-note owner (documentalist) |
| `TN-2` | low (claim accuracy) | `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py` | §3j's `RV-4` row says "no other word of that module changed". actual: 9 insertions / 7 deletions in three hunks — both docstring paragraphs rewritten to state 1941 and 1953, beside "ten" → "twelve" and the floor literal | task-note owner |
| `TN-3` | low (wording) | `grep -n "FLOOR =" tests/test_v250_floor.py` | the note states "`test_v250_floor.py`'s own literal (`FLOOR = 1953`)". actual: `FLOOR = contracts.SUITE_FLOOR`; the independent literal is the assertion at `:84`. The independent pin exists, the code quote does not | task-note owner |
| `TN-4` | observation | my two full discovers | gate timing is a sample: **197.245 s** and **190.827 s** here, against 202.9 / 221.6 s in the note; `RS-349` stands and no bound is claimed | tester |

Recorded, not raised as defects: the three `..._reddens_...` rows remain self-plants inside the modules that own the controls (`RS-347`); my shell plants — not those rows — are the evidence that the **shipped** rows redden. An extra environment artefact, reported so nobody mistakes it for a defect: a git-less extraction of `git archive a0b55f8` yields `Ran 1953 … FAILED (failures=2, errors=1)` purely from rows that shell out to git (`test_release_docs.ChangelogTests.test_the_notice_and_the_five_markers_pin_the_withdrawal`, `test_web_profiles.ReadOnlySurfaceTests.test_git_sees_no_change_under_agents`, `test_web_security.KeyAbsenceTests.test_no_key_name_is_tracked_by_git`); all three pass in the repository checkout.

### Coverage limits

All verdict runs were on 3.14.10 in a clone at `a0b55f8`; the 3.11.16 census was **not** re-run (census, never a verdict) — its 70 rows were counted, not measured, so `TN-1`'s staleness is a reading of the table, not a re-measurement of the interpreter. My plants are byte edits in throwaway clones, not committed mutants; no mutation run and no coverage measurement was taken for this landing, so the role's `§1` mutation and ≥80 % coverage targets are unevidenced here. Two clean full discovers are recorded at this SHA; the third that `RS-290` asks for belongs to the review. The rendered page, painted contrast, focus-ring appearance and window-or-tab behaviour stay `BLK-WEB-RENDER` and were not tested. Nothing previously accepted was re-failed, no new blocking defect was found, and the tree was left clean.

---

*This review measures what `TN-1`'s staleness claim asserts: the four census
rows re-read on the census interpreter itself read `27 / 52 / 31 / 34`, not
`23 / 49 / 28 / 32` (§2), and the note's rows are regenerated by no row. `RV-5`
is returned on that measurement; `TN-2` and `TN-3` are folded into `RV-6`.*

## 8. The ITSO's contribution, reproduced in full for the task-note owner

*(verbatim; the role was delegated as `itso`, profile `agents/itso.md`.)*

Read-only review complete; the repository is untouched (`git status --porcelain` → 0 lines before and after). Contribution follows.

---

## ITSO security re-review — run `0f551bf6afd1`, release `v2.5.0`

**Reviewed SHA:** `a0b55f834ee01bd297f074579852a0309e41482d` (HEAD of `task/orchestrator-gui-v2.5.0`), landing range `72b1cb0..a0b55f8` = **two** commits (`656f2f3` review note + `a0b55f8` the fix landing).
**Interpreters:** gate `.venv/Scripts/python.exe` = CPython **3.14.10** (`os.name = nt`, `family_available() False`, no `SO_PEERCRED`, no `getuid`) — every verdict reading below; census `/usr/bin/python3` = **3.11.16** — labelled census only, never a verdict.
**Hygiene:** nothing written inside the repository; plants, probes and consultation artefacts under `/tmp/itso-consult/`. No Oracle connection, no credential or secret value handled or recorded. Phase `dev`: everything below is a **reservation**, blocking neither the step nor the delivery (`agents/team_lead.md` rule 10).

### 1. The "no product byte" claim at `a0b55f8`

| Claim | Command | Reading |
|---|---|---|
| the landing writes tests, support, two design pages and notes only | `git show --stat a0b55f8` | 12 files, `+494 −37`: `CHANGELOG.md`, `docs/design/as-built/index.md`, `docs/design/orchestrator-console.md`, `docs/releases/v2.5.0.md`, `docs/tasks/orchestrator-gui-v2.5.0.md`, `docs/tasks/run-0f551bf6afd1-decisions.md`, `tests/support/contracts.py`, `tests/test_{carrier_figures,design_asbuilt,design_checklist,v250_floor,web_providers}.py`. **Verified** (six test-closure files, two design pages, four documents) |
| nothing product-side moved | `git diff --stat 72b1cb0 a0b55f8 -- orchestration/ spec/ old_spec/ agents/ .venv pyproject.toml requirements.lock requirements-db.lock` | empty output. The range adds only `docs/plans/run-0f551bf6afd1-review.md` (from `656f2f3`, the review note itself). **Verified** — with the note that the landing is two commits, not one |
| no security assertion was weakened in the one touched web test module | `git diff 72b1cb0 a0b55f8 -- tests/test_web_providers.py` | the value expectation leaves the renderer for `contracts.OLLAMA_MODEL_CELLS` and gains a paired control; egress, Origin, confirm and masking assertions untouched |
| **authority blob did not move** (so `2d27b805…`/4702 still describes the tree) | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` / `\| wc -l`; `pins.verdict()` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / **4702**; `pins.measure()` identical; `verdict()` → **`pinned`**, `PINNED_COMMIT = 9d3c7fb`. **Verified** |
| `orchestration/` is byte-identical to what the last measurements read | `sha256sum orchestration/{bridge.py,pins.py,web/server.py}` | `355dc76b…bb78` / `e3092d85…bf08` / `6bd9c4f6…12fd`, 1457 + 336 + 1912 lines |

### 2. Mandatory vulnerability-intelligence consultation (2026-12-09, UTC)

| Source | URL / feed | Consulted | Result at this commit |
|---|---|---|---|
| NVD / CVE API 2.0 | `https://services.nvd.nist.gov/rest/json/cves/2.0` (14 keyword queries, 14 per-CVE records, 6 per-version `virtualMatchString`) | 02:37:23Z–02:40:58Z | **Reached.** Two affected artefacts (below). Per-version CPE walk: `0` for pip 26.2.1, setuptools 84.2.1, cryptography 51.0.1, pytest 9.2.0, Pygments 2.21.0; CPython 3.14.10 → 2 hits, both third-party (Odoo `CVE-2020-29396`, Django `CVE-2021-32052`) |
| EPSS (FIRST) | `https://api.first.org/data/v1/epss` | 02:37:25Z, 02:40:2xZ | **Reached.** Fourteen scores, all dated `2026-12-08` |
| GitHub Security Advisories | `https://api.github.com/advisories?ecosystem=pip&affects=<pkg>` | 02:37:24Z, then 02:38–02:39Z | **Reached** (API answers; 14 packages, 68 advisories screened). No advisory range covers any pinned version |
| OSV | `https://api.osv.dev/v1/query` | 02:37:23Z, queries 02:38–02:39Z | **Reached.** `GET` → `405` *by design*; `POST` answers `0 vulnerabilities` for all fourteen pinned versions — **including `pip 26.2.1`, which NVD and PSF say is affected**: an OSV coverage gap, not a clean sheet |
| CISA KEV | `…/feeds/known_exploited_vulnerabilities.json`; `https://www.cisa.gov/known-exploited-vulnerabilities-catalog` | 02:37:23Z / 02:44:07Z | **Reached.** `catalogVersion 2026.12.08`, `count 1815`. `CVE-2026-133949`, `CVE-2026-145817`, `CVE-2026-115557` → **not in KEV**; keyword sweep for all package names → no in-scope entry (only Windows `CVE-2020-0601`, DrayTek, Heartbleed) |
| Vendor — PSF releases | `https://www.python.org/downloads/release/python-31410/`, `…-31411/` | 02:41:16Z | **Reached.** 3.14.11 released 2026-12-08 |
| Vendor — PSF incident statement | `https://discuss.python.org/t/…emudhra-emsign-ca-certificate-security-incident/109576` | 02:41:18Z | **Reached.** Mitigated releases are **3.15.2, 3.14.10, 3.13.18, 3.12.16, 3.11.18**; the denylist is compiled into `_ssl` (DER SPKI match) |
| Vendor — Oracle | `https://www.oracle.com/security-alerts/` | 02:41:29Z | **Reached.** No entry naming `python-oracledb`; driver is thin-mode only and not installed here |
| Vendor — Microsoft MSRC | `https://api.msrc.microsoft.com/cvrf/v3.0/updates` | 02:41:30Z | **Reached.** No MSRC product is in the dependency closure |
| PyPI (fixed-version availability) | `https://pypi.org/pypi/{pip,setuptools}/json` | 02:43Z | **Reached.** `pip` latest **26.3** (fix exists); `setuptools` latest **84.2.1** — **no fixed release exists** |

### 3. Dependency findings

| Package | Resolved | Advisory / score | Reachability at this tree | Disposition |
|---|---|---|---|---|
| **pip 26.2.1** (lock-pinned, hash-pinned, installed) | 26.2.1 | **`CVE-2026-133949`**, CVSS 4.0 **9.3 CRITICAL**, CWE-295, EPSS 0.00581, **not KEV** | vendored `certifi 2026.06.17` `cacert.pem` carries the compromised roots: 8 `eMudhra` + 20 `emSign` occurrences, incl. `emSign Root CA G1/G3`; mitigation limb "an interpreter that rejects the compromised certificates": gate 3.14.10 is a mitigated release, **census 3.11.16 is below 3.11.18 and is not** | **Critical, open** (`IS-25-01`). Fix available: regenerate the lock at `pip ≥ 26.2.2` (26.3) |
| **setuptools 84.2.1** (installed, in **no** lock; build floor `>=84.1.0`) | 84.2.1 | **`CVE-2026-145817`**, CVSS 4.0 **5.7 / CVSS3 4.7 MEDIUM**, CWE-176, EPSS 0.00215, **not KEV** | no `exclude_package_data`, no `MANIFEST.in`, **0 non-ASCII and 0 NFD names** among 380 tracked files, host is NTFS → the normalisation path is unreachable here | **Medium, open** (`IS-25-02`) and **no fixed release exists** — needs a time-bound risk acceptance |
| CPython 3.14.10 (gate) | 3.14.10 | `CVE-2026-115557` (9.4, CWE-299, EPSS 0.00871, not KEV) is **fixed in** 3.14.10 per PSF; no CPE records at 3.14.10 | mitigated release; the denylist is compiled, so I did not verify it functionally | **Pass with a declared gap** |
| CPython 3.11.16 (census) | 3.11.16 | below the mitigated 3.11.18 | census interpreter only, never a verdict; any pip 26.2.1 run under it is unmitigated | **Recorded, not in the verdict path** |
| cryptography 51.0.1, oracledb 4.0.2, cffi 2.1.1, pycparser 3.12, typing_extensions 4.16.0 | **not installed** (`requirements-db.lock` is a live-environment closure by design) | 0 GHSA/OSV records match 51.0.1; all listed ranges end below it | no reachable code path in this tree | **Not affected; latent** |
| ruamel.yaml 0.19.1, pytest 9.2.0, pluggy 1.7.0, packaging 26.4, Pygments 2.21.0, colorama 0.4.6, iniconfig 2.3.1 | match the lock exactly (8/8) | every GHSA range ends below the pin (`pytest <9.0.3`, `Pygments <2.20.0`, …); `CVE-2025-71176` is "through 9.0.2" | console/test closure only | **Not affected**; NVD keyword corpora for `pip`/`packaging`/`cryptography` are dominated by unrelated products — resolved per-version instead |

### 4. Security controls re-checked at `a0b55f8`

| Control | Verdict | Evidence (command → reading) |
|---|---|---|
| Per-root AF_UNIX endpoint, runtime dir `0700`, socket `0600`, liveness by `connect`, one writer per root | **Pass (census) / Blocked on the verdict interpreter** | `/usr/bin/python3 -B posix2.py` → `endpoint /run/user/1000/acpgen-orchestrator/e849b571aeac7802.sock`, `dir mode 0o700`, `socket file mode 0o600`, `endpoint_is_live True`, second bind → `BridgeUnavailable … already holds its endpoint.`, after unlink `live False`. Gate interpreter: `family_available() False` → unmeasurable (`bridge.py:91-92, 1259-1291`) |
| `nt` fallback inside the workspace, no mode, no credential query | **Fail** (`IS-25-03`) | gate `-B surface.py` → `runtime_root() None`, `endpoint(root) \tmp\itso-consult\root\service.sock`, `prepare_endpoint_directory(root) None`, `has SO_PEERCRED False \| has getuid False` (`bridge.py:287-345`) |
| `peer_refusal()` fail-closed on a foreign peer | **Fail** (`IS-25-04`) | `peer_refusal(object()) / (Broken→OSError) / (AttrBroken) / (Foreign uid 12345)` → **all `None`**, i.e. admitted; `grep -rn peer_refusal tests/` → **0 matches** (`bridge.py:363-385`) |
| Six mutating route classes behind `Host` + same-`Origin` + `confirm` | **Pass** | `server.py:98-107` (`mutate:{control,rotate,launch,usage,provider,model}`); `_host_ok` `:1458-1459`; `_origin_ok` absent-`Origin` only for `GET/HEAD`, else exact `http://<authority>`; `"confirm": payload.get("confirm") is True` `:1641`; `tests.test_web_security` → `Ran 55, OK` |
| Confirm gesture is a credential | **Fail, Low** (`IS-25-08`) | `grep -n "confirm" orchestration/bridge.py` → one gate at `:542`; no service token on the wire |
| Launch subprocess environment allowlist | **Pass** | `surface.py` with planted `HTTP(S)_PROXY/ALL_PROXY/NO_PROXY/OPENAI_API_KEY/ANTHROPIC_API_KEY/AWS_SECRET_ACCESS_KEY` → child env keys `['HOME','PATH','SYSTEMROOT']` only, `planted keys survived: []`, `planted values: []` (`bridge.py:178, 843-846`) |
| Agent/model literal validation before any spawn | **Pass** | `state.validate_choice`: `'a;b'`, `'$(id)'`, `'a b'`, `'-x'`, `'../m'` → refused with one fixed echo-free sentence; `'glm-4.6'`, `'claude-sonnet-4-5'` accepted; `''` → `None` (no value, not a literal); `grep -rn "shell=True" orchestration/` → none |
| Provider probe / egress custody (no proxy env, no redirect, host pinned, no `CERT_NONE`) | **Pass** | `loopback_refusal`: `127.0.0.1`/`localhost` → `None`; `example.com`, `10.0.0.1` → refusal sentence; `grep -n "CERT_NONE\|HTTP_PROXY" orchestration/*.py` → docstring only; `http.client`, status compared never chased (`bridge.py:944-984`) |
| Model action literal | **Fail, Low** (`IS-25-07`) | `model_action('../m;x')` gates on non-empty only; `measurements_path()` fixed, name lands as a JSON key |
| One audit row per mutation | **Fail, Low** (`IS-25-06`) | `grep -rn "\.audit(" orchestration/*.py orchestration/web/*.py` → `bridge.py:602` only |
| Secrets on the six surfaces (page body, stderr, process log, audit rows, sidecar, store bytes) and in tracked files | **Pass on the measured surfaces / Partial on audit rows** | `tests.test_web_transcript` `Ran 32, OK` with `***REDACTED***` asserted at `:205,:355`; `git ls-files \| grep -Eic 'anthropic\|openai\|api[_-]?key\|\.env\|secret\|credential\|\.pem\|id_rsa\|\.p12\|\.key$'` → **0**; `git grep -E 'sk-[A-Za-z0-9_-]{20,}\|ghp_…\|AKIA…\|BEGIN … PRIVATE KEY'` → documentation prose only |
| Carried web/security suites as red-capable controls | **Pass** | `.venv/Scripts/python.exe -m unittest tests.test_web_security …test_web_transcript …test_web_service …test_web_launch …test_web_providers` → `Ran 55 / 32 / 74 / 17 / 34`, all **OK** |

### 5. Carried findings and reservations

| Id | Severity at `a0b55f8` | Status |
|---|---|---|
| `IS-25-01` pip `CVE-2026-133949` | **Critical** | **Stands**; refined — mitigation limb holds at gate 3.14.10, fails at census 3.11.16; fix available (26.2.2/26.3) |
| `IS-25-02` setuptools `CVE-2026-145817` + no lock pin | **Medium** | **Stands**; no fixed release exists (84.2.1 is latest on PyPI) → needs time-bound acceptance |
| `IS-25-03` `nt` endpoint inside the workspace, no peer identity | **High** | **Stands**, re-measured today; latent (no `AF_UNIX` on the verdict interpreter) |
| `IS-25-04` `peer_refusal()` fails open, no test drives it | **Medium** | **Stands**, re-measured; `tests/` still holds 0 references |
| `IS-25-05` bind-before-listen collision window | **Low** | **Stands**, byte-identical code |
| `IS-25-06` five of six mutating classes unaudited | **Low** | **Stands** (`bridge.py:602` only) |
| `IS-25-07` model literal validated by non-empty only | **Low** | **Stands** |
| `IS-25-08` `confirm` is a boolean, not a credential | **Low** | **Stands** |
| `IS-25-09` three mandatory sources unreachable, KEV membership unverified | **Medium (evidence gap)** | **Closed at this commit** — KEV, OSV, GHSA and PSF all answered and are timestamped above; KEV membership of the three CVEs is *verified absent*. Replaced by the OSV-coverage reservation below |
| `RS-344` `nt` endpoint + `peer_refusal` | carried | **Stands** (owner developer + architect + tester) |
| `RS-345` audit rows | carried | **Stands** (developer + spec_specialist) |
| `RS-346` feeds unreachable | carried | **Evidence limb closed** (all sources answered); its lock limb continues as `RS-351` |
| `RS-301`, `RS-325`, `RS-336`, `RS-337`, `RS-338` | carried | **Stand**, untouched by this landing (no `orchestration/`, `spec/` or `old_spec/` byte) |
| `RS-359`-class | — | **No `RS-359` exists** in `docs/tasks/run-0f551bf6afd1-decisions.md` at this SHA; the register ends at `RS-350`. The new reservations below therefore take `RS-351`… (proposed ids, for the register owner) |

| New reservation | Statement | Owner | Reopen condition |
|---|---|---|---|
| `RS-351` | `pip==26.2.1` is pinned and hash-pinned while `certifi` in its wheel carries the compromised eMudhra/emSign roots; the only mitigation in force is the interpreter denylist, present on the gate interpreter (3.14.10) and absent on the census interpreter (3.11.16) | developer (+ itso for the mitigation asymmetry) | the lock is regenerated at `pip ≥ 26.2.2` and the gate re-run beside it, **or** a time-bound acceptance names every interpreter permitted to run `pip install --require-hashes` |
| `RS-352` | `setuptools 84.2.1` sits inside `CVE-2026-145817` and **no fixed release exists**; the artefact is unpinned and appears in no lock, so declared and resolved versions can drift silently | developer + primary thread | a release above 84.2.1 exists **and** the build floor is hash-pinned in a lock, **or** a time-bound risk acceptance is recorded |
| `RS-353` | OSV reports **0** vulnerabilities for `pip 26.2.1` while NVD and PSF confirm affectedness below 26.2.2 — an OSV-only pipeline would publish a false clean, so no single source may stand alone in a future review | itso (feeds) | OSV carries a record for the pinned `pip`, **or** the review procedure records the multi-source cross-check as its standing rule |

**Registers still owed** (`agents/itso.md` §6): the pinned rules `R-A-61` (endpoint ownership), `R-A-62` (peer identity as a precondition, fail-closed) and `R-A-63` (one audit row per mutation) remain **not in force**; until `spec_specialist` mints them at a new blob, `IS-25-03`, `IS-25-04` and `IS-25-06` cannot be prevented at review.

### 6. Verdict wording for the review record

> **ITSO verdict — issued and withheld, re-issued at `a0b55f834ee01bd297f074579852a0309e41482d`.**
> The authority blob did not move (`old_spec/acpgen_and_monitor.spec` = `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / 4702 lines, `pins.verdict()` = `pinned`, `PINNED_COMMIT = 9d3c7fb`), `orchestration/`, `spec/`, `old_spec/`, `agents/` and the dependency declarations are byte-identical across `72b1cb0..a0b55f8`, so the verdict issued at that blob still describes the tree and is **re-issued, not re-made**. It is **withheld** for one **Critical** (`IS-25-01`, `pip 26.2.1` inside `CVE-2026-133949`), one **High** (`IS-25-03`, the `nt` endpoint outside the owner-only runtime directory and without peer identity) and two **Medium** (`IS-25-02`, `setuptools 84.2.1` with no fixed release; `IS-25-04`, `peer_refusal()` failing open with no control driving it), plus the new reservations `RS-351`…`RS-353`. `IS-25-09` **closes**: every mandatory source of `agents/itso.md` §1 answered at this commit and CISA KEV membership of the three CVEs is verified **absent**. Under `agents/team_lead.md` rule 10 the withheld verdict blocks neither this review step nor the delivery in `dev`; it would block in `prod`, and no finding above is attributed to `a0b55f8`'s own delta, which introduces none.

*No secret, credential, key or personal datum was recorded in this contribution; no database or Oracle endpoint was contacted.*

---

## 9. Reservations opened or carried by this step

| Id | Statement | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-351` | `pip==26.2.1` is lock- and hash-pinned while the `certifi` wheel inside it carries the compromised eMudhra/emSign roots; the mitigation is the interpreter denylist, present on the gate interpreter (3.14.10) and absent on the census interpreter (3.11.16) | developer + itso | the lock is regenerated at `pip ≥ 26.2.2` and the gate re-run beside it, **or** a time-bound acceptance names every interpreter allowed to run `pip install --require-hashes` |
| `RS-352` | `setuptools 84.2.1` sits inside `CVE-2026-145817`, no fixed release exists, and the artefact is in no lock | developer + primary thread | a release above 84.2.1 exists **and** the floor is hash-pinned, **or** a time-bound acceptance is recorded |
| `RS-353` | OSV answers `0` vulnerabilities for `pip 26.2.1` while NVD and PSF confirm affectedness: one source may not stand alone | itso (feeds) | OSV carries the record, **or** the multi-source cross-check becomes the standing review rule |
| `RS-354` | the note's per-module and 3.11.16 census figures are regenerated by no row, and four of them were stale at `a0b55f8` (`RV-5`); `ReleaseDocumentFigureTests` reads the release record only | tester + note owner | one row compares each census reading with the module it names **or** the table states the commit each row was measured at, and a changed digit reddens |
| `RS-355` | the tester's profile §1 mutation-testing and ≥80 % coverage targets are unevidenced for this release: no mutation run and no coverage measurement was taken at any landing | tester | a mutation run over the changed modules turns surviving mutants into rows, **and** a coverage reading is taken on the changed modules |
| `RS-344`…`RS-349`, `RS-301`, `RS-325`, `RS-336`, `RS-337`, `RS-338` | carried unchanged | as each names | each row's own condition |

`RS-340`, `RS-341`, `RS-342` and `RS-343` **close**: `RV-1`…`RV-4` are re-run here
and independently by the tester, and each plant reddens a shipped row.

## 10. Handover

- **Task-note owner** (`docs/tasks/orchestrator-gui-v2.5.0.md`): a paragraph
  naming this review and its SHA; the four closed rows with their reproductions
  (already in the note — re-confirmed, not changed); the two returned rows
  `RV-5` and `RV-6`; the corrected 3.11.16 census rows (`27 / 52 / 31 / 34`) with
  the commit each was re-read at; the corrected "`FLOOR = 1953`" quote; and this
  review's one gate sample (`199.259 s`).
- **Documentalist** (`docs/releases/v2.5.0.md`): nothing to change for `RV-3`,
  `RV-4`, `RV-1`, `RV-2` — the release record already carries them and its own
  figures regenerate; the release record need not restate the census table.
- **Register owner** (`docs/tasks/run-0f551bf6afd1-decisions.md`): §3k, the
  decisions `RD-381`…`RD-389` and the reservations `RS-351`…`RS-355`, written by
  this step.

## 11. What this step does not decide

`RV-5` and `RV-6` go back to implement; the console owns the step transition and
the merge. The `prod` answers to the open questions stay owed to the next run's
`OD` report (`agents/team_lead.md` rule 10): the `nt` endpoint, the third usage
source, the audit row, the lock regeneration and the `/launch` key map. No secret
is recorded here, and none is committed.
