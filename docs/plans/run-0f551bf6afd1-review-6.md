# Review 6 — run `0f551bf6afd1`, release `v2.5.0`, at `8f723d7`

Read-only review of `task/orchestrator-gui-v2.5.0` at
`8f723d7f4c3497aa41594950d3338e499e4f9129`, against the approved plan
([run-0f551bf6afd1-plan.md](run-0f551bf6afd1-plan.md), revision 2) and the request
(`spec/orchestrator_gui.md`). Phase `dev`: nothing here blocks a step
(`agents/team_lead.md` rule 10), but **a defect the implement step can fix still
fails review** (`L16`), so the increment whose acceptance cell a finding touches
is not accepted.

The landing under judgement is `50e7337..8f723d7` — one commit, `+102/−1` over
four documents (`CHANGELOG.md`, `docs/releases/v2.5.0.md`,
`docs/tasks/orchestrator-gui-v2.5.0.md`,
`docs/tasks/run-0f551bf6afd1-decisions.md`), no product, `spec/`, `old_spec/`,
`agents/` or test byte, no test row, so the floor stays **1959**. All ten
increments have landed; only `I7`, whose acceptance cell this landing's
documents belong to, is re-judged. Nothing accepted earlier is re-failed
(`RD-314`, `RD-327`, `RD-328`, `RD-345`, `RD-351`, `RD-352`, `RD-356`,
`RD-381`…`RD-383`, `RD-390`, `RD-403`, `RD-417`, `RD-424`, `RD-436`, `RD-442`):
`P0`, `I1`, `I2a`, `I2b`, `I3`, `I4a`, `I4b`, `I5` and `I6` keep the verdicts
they hold.

`git status --porcelain` was empty before and after this step, at the same
`HEAD`. This step writes two files: this note and §3t of the run register
(`docs/tasks/run-0f551bf6afd1-decisions.md`). It writes no `spec/`, `old_spec/`,
`agents/`, `orchestration/` or test byte, and it does not touch the task note —
the three corrections §4 hands to the implement step are that step's to make.
Interpreters: gate `.venv/Scripts/python.exe` = CPython **3.14.10**
(`os.name = nt`, no `AF_UNIX`, measured); census `/usr/bin/python3` =
**3.11.16**. The authority blob in review is `2d27b805…f192` / **4702** lines at
pin `9d3c7fb`, `pins.verdict()` = `pinned`, measured here. No file under `spec/`
changed since the plan-review phase, so the spec gate of `agents/team_lead.md`
rule 11 stands as the plan-review step recorded it.

## 1. The verdict in one paragraph

`RV-14` **closes on its own reproduction**: the one word the fifth review
returned is corrected, the sentence now reads "carries … are carried", the three
artefacts it rests on resolve, and the landing wrote nothing but four documents.
Every carrier figure the landing states that I could measure reproduces — the
gate (`Ran 1959`, `OK (skipped=6)`, exit 0, 210.248 s here), the AST census
(1959 over 70 modules), the floor's two declarations, the specification gate
(`Ran 143` = `44 + 23 + 6 + 33 + 16 + 21`), `test_carrier_figures` (33 on both
interpreters), the blob and the pin, the finding-id sets (21 / 21 / 21 and
`RV-1`…`RV-14`, 14 in each), and five 3.11.16 census rows sampled one module per
process. What does not hold is three carriers of the class five rounds have
returned, two of them introduced by the commit that closes that class:
**`RV-15`**, the `RV-14` row cites `:417`/`:418` for two reservation rows that
end at **`:418`** and **`:419`**, in three documents (the citation was inherited
from review 5, but it ships in the reviewed commit and one register row asserts
that it "still resolves"); **`RV-16`**, the `I7` increment cell states
`test_carrier_figures` **23** (`Ran 23`) while the same note's census row and the
release record state **33**, and 23 is the `72b1cb0` reading with no commit
named; **`RV-17`**, the release record's suite-limbs row names **five** of the
six skips the row above it reports. So `I7` is **not accepted**; three edits, no
test row, no product byte. The tester reaches the same three findings
independently (`T-F1`…`T-F3`) and accepts `I1`…`I6`; the ITSO re-issues its
**withheld** verdict at the unchanged blob with four new reservations, which
blocks nothing in `dev`.

## 2. Readings this review took itself (`L17`)

| # | Command (cwd the worktree, gate interpreter `.venv/Scripts/python.exe`) | Output |
| --- | --- | --- |
| 1 | `git rev-parse HEAD`; `git status --porcelain` | `8f723d7f4c3497aa41594950d3338e499e4f9129`; empty, before and after |
| 2 | `-m unittest discover -s tests` | **`Ran 1959 tests in 210.248s`**, `OK (skipped=6)`, exit 0 at `8f723d7`, and `Ran 1959`, `OK (skipped=6)`, exit 0 in **196.620 s** on this step's final tree — two samples, no bound (`RS-349`/`RS-362` own it) |
| 3 | `-m unittest tests.test_spec_truthup tests.test_spec_blob_pin tests.test_spec_authority tests.test_carrier_figures tests.test_static_scans tests.test_release_docs` | **`Ran 143 tests in 2.320s`**, `OK` = **44 + 23 + 6 + 33 + 16 + 21**, the six modules `RD-297` names |
| 4 | `-m unittest tests.test_carrier_figures` on 3.14.10, then `/usr/bin/python3 -m unittest tests.test_carrier_figures` | `Ran 33`, `OK` · `Ran 33`, `OK` |
| 5 | `/usr/bin/python3 -m unittest tests.test_v250_floor` | `Ran 3`, **`OK (skipped=1)`** |
| 6 | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`; `pins.measure()`, `pins.verdict()` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / **4702**; `{'sha256': '2d27b805…f192', 'lines': 4702}`, **`pinned`** at `PINNED_COMMIT = "9d3c7fb"` (`orchestration/pins.py:30-32`) |
| 7 | `grep -o "RF-[0-9]*" \| sort -u \| wc -l` over the note, the register and the release record | **21 / 21 / 21** (`grep -o` also counts the bare `RF-` of a `…RF-21` range, once per file) |
| 8 | `grep -o "RV-[0-9]*" \| sort -u \| tr '\n' ' '` over the same three | `RV-1`…`RV-14`, fourteen in each |
| 9 | `grep -n "FLOOR = contracts\|assertEqual(FLOOR" tests/test_v250_floor.py`; `grep -n "SUITE_HISTORY" tests/support/contracts.py` | `:61` `FLOOR = contracts.SUITE_FLOOR`, `:91` `self.assertEqual(FLOOR, 1959, …)`; `:90` `SUITE_HISTORY = (1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)`, unmoved |
| 10 | census rows, one module per process on `/usr/bin/python3` — `tests.test_design_asbuilt`, `test_design_checklist`, `test_web_providers`, `test_web_usage`, `test_web_transcript` | `Ran 31`, `Ran 52`, `Ran 34`, `Ran 45`, `Ran 32`, every one `OK` and **equal to its tabled row** (`:333`, `:334`, `:370`, `:380`, `:379`) |
| 11 | `-m unittest tests.test_web_runtime tests.test_web_limbs tests.test_web_usage` | `Ran 82`, `OK (skipped=6)` = **4** (`test_web_runtime`, `BLK-AF-UNIX`) + **1** (`test_web_limbs`, `BLK-POSIX-MODE`) + **1** (`test_web_usage.SidecarTests.test_the_reading_is_owner_only`, `BLK-POSIX-MODE`) |
| 12 | `git show <rev>:tests/test_carrier_figures.py \| grep -c "    def test_"` at `9d3c7fb`, `c2c7476`, `72b1cb0`, `a0b55f8`, `3e0beb8`, `dbe9226`, `HEAD` | **11, 11, 23, 27, 29, 33, 33** |
| 13 | `grep -n "opened by the close-out review" docs/tasks/orchestrator-gui-v2.5.0.md` | **`418`**, **`419`**, `551` (the `RV-14` row quoting both) |
| 14 | `grep -n "\| RD-42[237] " docs/tasks/run-0f551bf6afd1-decisions.md`; `sed -n '1206p'` | `1203`, `1204`, `1273`; `:1206` = `### Reservations opened or closed by this step` |

## 3. `RV-14` on its own reproduction

| Finding | Reproduction | Reading at this tree |
| --- | --- | --- |
| `RV-14`, the paragraph said this landing **opens** `RS-364` and `RS-366` | `git show --stat 8f723d7`; `grep -n "The two reservation rows" docs/tasks/orchestrator-gui-v2.5.0.md`; `sed -n '537,538p'` of the same file; `grep -n "RD-42[237]" docs/tasks/run-0f551bf6afd1-decisions.md` | **closed.** Four documents, `102 insertions(+), 1 deletion(-)`; the single deletion is `it opens,` → `it carries,`; `:537-538` read "The two reservation rows it carries, `RS-364` and `RS-366`, are carried in the same register." The three artefacts resolve: `RD-422` (`:1203`) and `RD-423` (`:1204`) sit under `:1206`'s "Reservations opened or closed by this step", and `RD-427` (`:1273`) states "carried from this step". `RD-441` records the surviving verb repetition instead of sweeping it, and `RD-445`'s two dated sentences check out at `:417` and `:470` |

## 4. Findings

Three, all **low** and counted blocking by class (`L1`: a carrier figure its own
artefact contradicts; `L16`: a defect the implement step could fix still failing
review). None touches product code, and each is one edit in documents the
implement step already owns.

### `RV-15` — the `RV-14` row's citation is one line low, in three documents

The note's `RV-14` row says this note's table "ends both rows … (`:417`,
`:418`)", the release record repeats `(:417-418)`, register §3s states both
forms — `:417`/`:418` in its first reading row, asserting that "the `:417`/`:418`
citation in the review's own row still resolves", and `:417-418` in its second —
and `RD-440`'s reason rests on the same claim.

```
grep -n "opened by the close-out review" docs/tasks/orchestrator-gui-v2.5.0.md
# 418, 419   (551 is this landing's own row, quoting both)
sed -n '417,419p' docs/tasks/orchestrator-gui-v2.5.0.md
# 417 = the `RS-361` row's tail ("What still carries the gap is `RS-364` … and `RS-366`")
# 418 = the `RS-364` row, ending "opened by the close-out review"
# 419 = the `RS-366` row, ending "opened by the close-out review"
```

The pointer was inherited from review 5's own reproduction (`review-5:106`),
which in the same note located the `RS-361` row at `:417` (`review-5:160-161`) —
so the range was wrong before this landing and this landing ships it in three
documents rather than in one review note. No row reads a document's own line
pointer (`RS-363`, `RS-364`, `RS-371`), and `test_carrier_figures` is `Ran 33`,
`OK`. **Fix:** `:418`, `:419` in the note, `:418-419` in the release record and
in §3s, and withdraw "still resolves" from `RD-440`'s reason.

### `RV-16` — the `I7` increment cell states `test_carrier_figures` **23** where the tree carries **33**

```
sed -n '66p' docs/tasks/orchestrator-gui-v2.5.0.md        # "test_carrier_figures **23** (`Ran 23`, `OK`)"
sed -n '332p' docs/tasks/orchestrator-gui-v2.5.0.md       # "| `test_carrier_figures` | 33 OK | … 23 at `72b1cb0`, 27 at `a0b55f8`, 29 at `3e0beb8`"
grep -n "test_carrier_figures" docs/releases/v2.5.0.md    # :88, :142, :151 — 33
```

The row was first written at `72b1cb0` (measured, row 12 above: the module
carried **23** there, **11** at `9d3c7fb` and `c2c7476`, **33** at `HEAD`), so
the figure was true where it was authored and names no commit where it ships.
The same note and the release record state 33, which makes this an internal
contradiction of the record rather than a stale reading of one round — the
remedy `RV-7` set for this class. No row reads the increment table (`RS-366`).
**Fix:** state 33 (`Ran 33`, `OK`) at `HEAD`, or name `72b1cb0` beside the 23.

### `RV-17` — the release record names five of the six skips

```
sed -n '87,90p' docs/releases/v2.5.0.md
# :87  "Ran 1959, `OK (skipped=6)`, exit 0 …"
# :90  "one `test_web_limbs` subtest … and four `test_web_runtime` limbs …"
.venv/Scripts/python.exe -m unittest tests.test_web_runtime tests.test_web_limbs tests.test_web_usage
# Ran 82, OK (skipped=6)
```

The row is the row a reader reconciles `skipped=6` against, and it names five:
`test_web_usage.SidecarTests.test_the_reading_is_owner_only` is skipped
`BLK-POSIX-MODE: the host reports no POSIX mode` and no sentence names it. **Fix:**
add that row to the sentence (it is the `RS-324` / `RS-370` class), or say "five
of the six".

## 5. Observations — recorded, not returned

| Subject | Reading |
| --- | --- |
| a transient census reading | on one combined `/usr/bin/python3 -m unittest tests.test_carrier_figures tests.test_v250_floor` run, taken while another suite ran in a parallel process, the pair read `Ran 36`, `FAILED (errors=1, skipped=1)`; two re-runs of the same command read `Ran 36`, `OK (skipped=1)`, and each module alone is green (`33 OK`, `3 OK (skipped=1)`). Recorded as an invocation artefact at this tree; a recurrence at a quiet tree is a flake worth a row (`RS-349`'s tester limb) |
| the tester's disclosure | while building its AST census the tester copied a scratch script into the worktree and deleted it in the next command; `git status --porcelain` reads **0 paths** here, before and after, and no tracked or ignored path holds it. No repository content was created, modified or staged |
| the ITSO's interpreter | the ITSO measured on `/usr/bin/python3` 3.11.16 and did not drive the Windows gate interpreter, so its verdict is stated at 3.11.16 behaviour of the same commit; it records that gap itself (`RS-315`, `RS-269`) |
| `RS-276`'s host limb | the ITSO measures `AF_UNIX`, `SO_PEERCRED` and `/run/user/1000` present **on 3.11.16**, which is the census interpreter, while the gate interpreter reports none of them; the two facts are consistent with `RD-293` and do not move the gate's readings |
| `RD-445`'s two dated sentences | `:417` carries "four consecutive rounds … nine carrier defects" and `:470` "four rounds in a row"; both are true of the rounds they were written in, and this note dates a sixth round rather than editing them |

## 6. The tester's contribution, condensed for the task-note owner (every figure as returned)

### tester — independent acceptance verification

**Reviewed commit** `8f723d7f4c3497aa41594950d3338e499e4f9129` on `task/orchestrator-gui-v2.5.0` (release `v2.5.0`, run `0f551bf6afd1`, phase `dev`).
**Worktree** `/mnt/c/DEV/AcpGenerator`; `git status --porcelain` empty before and after the whole session (`STATUS_LINES=0`).
**Interpreters** gate `.venv/Scripts/python.exe` **3.14.10**; census `/usr/bin/python3` **3.11.16**. **Date** 2026-12-09 (UTC).
**Read-only**: no repository file modified, no git state changed, no DB, no credentials. Scratch code lived in `/tmp`.

#### 1. Measured gate readings

```
cd /mnt/c/DEV/AcpGenerator && .venv/Scripts/python.exe -m unittest discover -s tests -v
  → Ran 1959 tests in 202.058s / OK (skipped=6) / EXITCODE=0
```

| Reading | Command actually run | Value |
| --- | --- | --- |
| Runner | the command above | **Ran 1959**, **OK (skipped=6)**, **exit 0**, 202.058 s (one sample) |
| `contracts.SUITE_FLOOR` | `-c "…contracts.SUITE_FLOOR"` | **1959** (`SUITE_HISTORY = (1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)`, `SUITE_CENSUS = 1083`) |
| `test_v250_floor.FLOOR` + literal | same, importing `test_v250_floor` | **1959**; `FLOOR = contracts.SUITE_FLOOR` at `:61`, `self.assertEqual(FLOOR, 1959, …)` at `:91` |
| Shipped AST census | `test_v250_floor.scan_test_methods(Path('tests'))` | **1959 over 70 modules** |
| My own class-level AST census | `/tmp/tester_census.py` (ast, class-level `def test_`) | **70 modules, 1959** |

**Floor arithmetic: 1959 = 1959 = 1959 = the runner's `Ran 1959`.** The three sources agree, as `RF-8` claims. Skips decompose as 4 (`test_web_runtime`, `BLK-AF-UNIX`) + 1 (`test_web_limbs`, `BLK-POSIX-MODE`) + 1 (`test_web_usage.SidecarTests.test_the_reading_is_owner_only`, `BLK-POSIX-MODE`) — see finding **T-F3**.

**Specification gate** (one invocation, six modules): **Ran 143, OK** = 44 + 23 + 6 + 33 + 16 + 21. `tests.test_static_scans` alone → `Ran 1`, `FAILED (errors=1)` (the documented by-name `support` invocation artefact, 16 rows by AST); the register's "one invocation" claim is nonetheless **true** as measured.

**Authority pin** — `git show <rev>:old_spec/acpgen_and_monitor.spec | sha256sum | wc -l`, all four rows of the note's table reproduced exactly: `c0f48f4` `7e5988f4…adf94c`/4554, `7a30598` `e3c5db54…75461a`/4662, `6541d59` `6020f2fd…cb9eeed9`/4674, `9d3c7fb` = `HEAD` `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192`/**4702**. `pins.verdict()` → `pinned`; the three re-pin commits each touch `orchestration/pins.py` alone; `S1-42`…`S1-48` are present in the authority, and `spec/orchestrator_gui.md:123` names `S1-42` to `S1-48` in three writes.

#### 2. Increment / clause verification

`CONV` = converged: an acceptance check exists and the tester ran it. `MUT` = the tester mutated the behaviour and the row reddened. Every module count is `-m unittest tests.<module>` on 3.14.10.

| Clause / increment | Status | Method | Command or artifact | Limitation |
| --- | --- | --- | --- | --- |
| `P0` `S1-42`…`S1-46` | Pass | text + pin + gate | `test_spec_truthup` **44 OK**, `test_spec_blob_pin` **23 OK**, `test_spec_authority` **6 OK** | clause text verified as present and pinned, not re-litigated |
| `I1` `R-OG-16.1` one command | Pass | CONV + **MUT** | `tests.test_web_runtime` **23 OK (skipped=4)**; mutant `build_server`: `service = None` → **3 errors**, incl. `test_the_page_starts_the_service_and_stops_it_before_closing` | the operator-typed limb is `BLK-AF-UNIX` (`RS-276`) |
| `R-OG-16.2` endpoint outside the workspace | Partial | CONV | `EndpointSchemeTests` 5 rows green | the `/mnt/c` mount limb cannot run: `hasattr(socket,"AF_UNIX")` → **False** |
| `R-OG-16.3` five actions on the real socket | Blocked (host) | CONV | `tests.test_web_server` **46 OK** | owed in `dev` (`RS-276`, `RS-313`) |
| `R-OG-16.4` no cross-system dead worker | Pass | CONV | `OwnerVetoTests` 6 rows green | none |
| `I1` heartbeat caller (`RF-4`) | Pass | CONV | `tests.test_orchestration_heartbeat` **5 OK**; `grep -rn "\.heartbeat(" --include=*.py . \| grep -v ^./tests/` → one production line | — |
| `I2a`/`I2b` `R-OG-17.1` source order | Pass (stub) | CONV | `tests.test_web_usage` **45 OK (skipped=1)**, `SourceOrderTests` | no provider CLI run (`RS-265`, `RS-266`, `RS-278`) |
| `R-OG-17`/`12.4` card states source **and** time | Pass | CONV + **MUT** | mutant `views_json.reading_summary`: `"source": ""`, `"read_at": ""` → **1 failure** | served bytes only, not painted |
| `R-OG-17.3` no value → reason, no gauge | Pass | CONV | `test_no_reading_states_its_reason_and_draws_no_gauge`, `assertNotIn('<meter')` | — |
| `R-OG-17.2` credential never leaks | Pass | gate | `tests.test_web_security` green in the full discover (`KeyAbsenceTests`) | synthetic key only |
| "Test" / model actions `12.4`–`12.6`, `13.3`–`13.5` | Pass (stub) | CONV | `ProviderActionTests`, `LocalModelActionTests`, `DisabledControlTests` | no live Ollama/provider |
| `I3` `R-OG-19.1` six steps in order | Pass | CONV | `tests.test_web_transcript` **32 OK**, `RunPageTests` | — |
| `R-OG-19.2` transcript readable, chunks joined | Pass | CONV + **MUT** | mutant `document.render_transcript` → **1 failure**, `test_three_chunks_are_one_paragraph`: `3 != 1` | masking rows green |
| `R-OG-19.3` live tail | Partial | CONV | `test_an_appended_record_reaches_the_projection_without_a_reload` | not observed in a browser (`BLK-WEB-RENDER`) |
| `R-OG-19.4` plan rendered | Pass | CONV | `PlanSectionTests` 5 rows, incl. `test_a_planted_tag_in_the_plan_renders_as_text` | — |
| `I4a` `R-OG-20.3` storage + CLI operands | Pass | CONV | `tests.test_orchestration_choices` **21 OK** | stub backends |
| `I4b` `R-OG-20.3` page fields | Pass | CONV | `tests.test_web_choices` **7 OK**, `tests.test_web_pages` **39 OK** | — |
| `R-OG-20.4` no silent model substitution | Pass | CONV + **MUT** | mutant `backends.select_model` `if listing is not None and model not in listing:` → `if False:` → **2 errors** on `VanishedModelTests` | catalogue unmeasured (`RS-265`) |
| `R-OG-20.2` five pickers + apply-to-all | Pass | CONV | `tests.test_web_launch` **17 OK** | — |
| `R-OG-20.1` `target=_blank` window | Partial | CONV | one link with `target`/`rel`, no `<form>`, no `window.open(` | the opened window is not observed |
| `I5` launch surface + design corpus | Pass | CONV | `test_web_launch` 17, `test_design_asbuilt` **31 OK**, `test_design_checklist` **52 OK**; `AS_BUILT_PAGES` **9**, `COMPONENT_NAMES` **39** | documents, not pixels |
| `I6` `R-OG-18.1` ten themes on every page | Pass | CONV + **MUT** | `tests.test_web_themes` **12 OK**; mutant `THEME_OPTIONS` minus one → **2 failures** (`'ember'` missing; `10 != 11`) | `contracts.THEME_OPTIONS` = 11 |
| `R-OG-18.2` persistence / system default | Partial | CONV | `test_the_choice_is_remembered_and_cleared_storage_follows_the_system`, `test_the_script_writes_dataset_only` | read from the script, not a browser |
| `R-OG-18.3` contrast | Partial | CONV | `ThemeContrastTests` 3 rows, per-block parse with two plants | pairs parsed from the stylesheet (`RS-336`, `RS-337`) |
| `I7` release record + third write | **Partial** | measurements + document audit | pin table, spec gate 143, `test_release_docs` **21 OK**, `test_carrier_figures` **33 OK**; RF ids 21 / 21 / 21 | three carrier defects stand (**T-F1**…**T-F3**) |

**`RV-14` — verified, sound.** `git show 8f723d7 --stat` = 4 documents, `102 insertions(+), 1 deletion(-)`, no product/spec/test byte; the single deletion is `The two reservation rows it opens,` → `…it carries,`; the shipped sentence at `:537-538` reads "carries … are carried". The three artefacts hold; §3s (`RD-440`…`RD-446`) exists and `RD-441`'s wording matches; the release-record row, the `CHANGELOG.md:156-162` bullet and `review-5:97` agree with the tree; `RD-445`'s two dated sentences check out at `:417` and `:470`.

**3.11.16 census sample** (one module per process): `test_carrier_figures` **33 OK**, `test_web_pages` **39 OK**, `test_web_themes` **12 OK**, `test_web_usage` **45 OK**, `test_web_launch` **17 OK**, `test_web_limbs` **14 OK**, `test_v250_floor` **OK (skipped=1)**, `test_web_runtime` **FAILED (failures=1, skipped=3)**, `test_web_service` **FAILED (failures=1)**. All nine sampled rows are truthful; 42 `N OK` rows + 22 import-error rows (17 `ruamel` + 5 by-name `support`) + 6 failure rows = 70.

#### 3. Findings

**T-F1 — the `RV-14` row's line pointers are off by one, in two documents.** Note `:551` says `(`:417`, `:418`)`, the release record `(:417-418)`; measured the rows end at **418** and **419** and `:417` is the `RS-361` row tail. Fix: `:418`, `:419` in the note and `:418-419` in the release record.

**T-F2 — the `I7` cell states `test_carrier_figures` 23 where the module reads 11 at I7's landing and 33 at `HEAD`**, internally inconsistent with the note's own census table (`33 OK`) and the release record (`33`), naming no commit, and read by no row. Fix: state 33 at `HEAD`, or 11 at `9d3c7fb`, or a declaration rather than a number.

**T-F3 — the release record's skipped-limb row names 5 of the 6 skips the gate reports.** `.venv/Scripts/python.exe -m unittest -v tests.test_web_usage | grep skipped` → `test_the_reading_is_owner_only … skipped 'BLK-POSIX-MODE: the host reports no POSIX mode'`. Fix: name the `test_web_usage.SidecarTests` mode row in the same row.

#### 4. Reservations (non-blocking, `dev` rule 10)

| Reservation | Owner | Reopen condition |
| --- | --- | --- |
| The POSIX socket limbs of `R-OG-16.1`/`16.2`/`16.3` are unmeasured here (`RS-276`, `RS-313`, `BLK-AF-UNIX`) | owner of `orchestration/bridge.py` + `orchestration/web/` | a gate host with `AF_UNIX` |
| No provider CLI and no Ollama were run (`RS-265`, `RS-266`, `RS-278`) | developer + operator probe environment | one recorded per-provider probe |
| Painted rendering out of reach (`RS-264`, `RS-272`, `RS-281`, `BLK-WEB-RENDER`) | product designer + developer | one manual preview pass recorded |
| The theme pair set is a `>= 3` floor where `R-OG-18.3` names four subjects (`RS-336`, `RS-337`) | developer + tester | an independent pair literal per theme |
| `#launch-result` carries no live region — `orchestration/web/server.py:767` (`RS-338`) | owner of `orchestration/web/` | `aria-live="polite"` (or a holding region) **and** a test |
| Three `..._reddens_...` rows are self-plants (`RS-347`) | tester | a plant of the shipped row at a reviewed SHA |
| The citation rows read the document, not the site, and no row reads a prose figure (`RS-364`, `RS-366`) — `T-F1`…`T-F2` are instances | tester + note owner | a per-site declaration row, or no figure outside a parsed table |
| No row reads the census rows' `skipped=` limb (`RS-370`) | note owner | the parser in `CensusTableFigureTests` reads the skip limb |
| Timings are samples with no bound (`RS-349`, `RS-362`); the tester's single sample was **202.058 s**, outside the recorded 194.3–198.2 s band | tester | a bound stated with its samples |
| `P0`/`I1`…`I6` keep the verdicts the earlier rounds recorded (`RD-351`) | console / review | new evidence at a changed line |

#### 5. What the tester could not verify, and why

- The full 3.11.16 census (70 modules one per process): nine rows sampled, all matched; the 17 `ruamel` rows and the 5 by-name `support` rows are taken on the note's word plus the one `test_static_scans` failure reproduced.
- Past gate readings were not re-run at their commits; the four module counts those rows turn on were re-derived by AST (`test_carrier_figures` 11 at `9d3c7fb`, 23 at `72b1cb0`, 27 at `a0b55f8`, 29 at `3e0beb8`, 33 at `dbe9226` and `HEAD`), so `RV-5`/`RV-7`/`RV-10` are exact.
- Timings and durations: one sample cannot bound a distribution, and the documents claim none.
- Live behaviour: no provider CLI, no Ollama, no browser, no `AF_UNIX` path (all four measured absent, not assumed).

## 7. The ITSO's contribution, condensed for the task-note owner (every figure as returned)

### itso — independent security review

**Run** 0f551bf6afd1 · phase `dev` · release v2.5.0 · branch `task/orchestrator-gui-v2.5.0` · worktree `/mnt/c/DEV/AcpGenerator`

#### 0. What was reviewed, and the pin

| Item | Measured value | Command |
| --- | --- | --- |
| Reviewed commit | `8f723d7f4c3497aa41594950d3338e499e4f9129` | `git rev-parse HEAD`, `git log -1` |
| Worktree at that commit | clean (0 changed paths) | `git status --porcelain \| wc -l` |
| Authority blob | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192`, **4702** lines | `git show 9d3c7fb:old_spec/acpgen_and_monitor.spec \| sha256sum`, `… \| wc -l` |
| `pins.py` constants | `PINNED_COMMIT="9d3c7fb"`, sha256 `2d27b80…f192`, `AUTHORITY_LINE_COUNT=4702` | `sed -n '1,58p' orchestration/pins.py` |
| Verdict at a **new** blob owed? | **No** — the blob did not move; the verdict is issued **at this blob** by this review, which satisfies `RS-275`'s reopen condition | comparison above |

Scope reviewed at source and by measurement: `orchestration/bridge.py`, `state.py`, `backends.py`, `__main__.py`, `pins.py`, `web/server.py`, `web/views_json.py`, `web/reader.py`, `web/document.py`, `web/client.py`, `web/gate.py`, `web/assets/app.js`, `web/assets/app.css`. All probes ran in `/tmp/itso-r16/` with `PYTHONDONTWRITEBYTECODE=1`; the repository was not written (`git status` re-checked after every run: 0 paths).

#### 1. Vulnerability-intelligence consultation (profile §1)

Interpreter used for these measurements: **3.11.16**. The gate interpreter (3.14.10, per `RS-315`) was not driven on this host — a gap, §5.

| Source | URL | Consulted (UTC, 2026-12-09) | Result |
| --- | --- | --- | --- |
| OSV (version-pinned, 13 packages) | `https://api.osv.dev/v1/querybatch` | 05:08:42Z | 0 advisories match any pinned version |
| OSV (all versions, control) | same | 05:08:46Z | API live: pytest 2, Pygments 10, pip 26, cryptography 42 — the 0s are matches, not silence |
| OSV vuln detail | `https://api.osv.dev/v1/vulns/{id}` | 05:08:54Z | pytest `CVE-2025-71176` fixed 9.0.3; Pygments `CVE-2026-4539` fixed 2.20.0 |
| NVD CVE API | `https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=…` | 05:08:59Z | `CVE-2025-71176` 6.8 MEDIUM; `CVE-2026-4539` 3.3 LOW |
| NVD CPE for CPython 3.14.10 | `…?virtualMatchString=cpe:2.3:a:python:python:3.14.10` | 05:13:21Z | 2 results, both false positives; no CPython 3.14.10 CVE |
| CISA KEV | `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json` | 05:09:03Z | catalog `2026.12.08`, 1815 entries; **no** in-scope entry |
| GitHub Security Advisories | `https://api.github.com/advisories?ecosystem=pip&affects=…` | 05:09:07Z | pytest 1, cryptography 24 (patched ≤ 50.0.0), Pygments 5 (patched ≤ 2.20.0), ruamel.yaml 0, oracledb 0 |
| EPSS | `https://api.first.org/data/v1/epss` | 05:09:29Z | `CVE-2026-4539` 0.00174; `CVE-2025-71176` 0.00154 |
| PSF | `https://www.python.org/blogs/`, `/downloads/` | 05:09:17Z | `3.14.11` and `3.11.18` published; both in-tree interpreters superseded |
| PSF 3.14.11 page | `https://www.python.org/downloads/release/python-31411/` | 05:09:27Z | maintenance release; **no** CVE enumerated → `RS-315`'s limb stays unproven |
| Oracle security alerts | `https://www.oracle.com/security-alerts/` | 05:09:29Z | page reached (HTTP 200); `oracledb` 0 OSV/GH advisories |

**Dependency posture** (declared → locked → advisory) from `requirements.txt`, `requirements.lock`, `requirements-db.lock`: ruamel.yaml `>=0.18,<0.20` → 0.19.1 (no advisory); pytest `>=8,<10` → 9.2.0 (`CVE-2025-71176` fixed 9.0.3 → not affected); pip → 26.2.1 (no advisory ≤ 26.2.1); Pygments → 2.21.0 (`CVE-2026-4539` fixed 2.20.0 → not affected); cryptography → 51.0.1 (24 advisories, all patched ≤ 50.0.0 → not affected); oracledb 4.0.2 / cffi 2.1.1 / pycparser 3.12 / typing_extensions 4.16.0 (none; oracledb 4.0.2 vs latest 26.2.0 is drift with no advisory). No Critical, no High, no KEV entry in scope; no declared-vs-resolved drift outside the declared ranges.

#### 2. Controls and clauses

| Control / clause | Sev | Status | Evidence | Disposition |
| --- | --- | --- | --- | --- |
| `R-OG-16.2` endpoint keyed by the resolved root | None | Holds | `bridge.py:303-319`; measured `endpoint(rootA)=828b3792b34de9a1.sock` ≠ `endpoint(rootB)=be388ab7af8cedee.sock` | none |
| `R-OG-16.2` runtime directory `0700` | None | Holds | `bridge.py:325-343`; measured `dir mode 0o700` | none |
| `R-OG-16.2` socket `0600` | None | Holds | `bridge.py:1286-1294`; measured `0o600`, fallback branch also `0o600` with parent `0o700` | none |
| another local user cannot reach the endpoint | None | Holds by mode; cross-uid untested | `/run/user/1000` `0700`, `acpgen-orchestrator` `0700`, socket `0600`; `peer_refusal` via `SO_PEERCRED` (`bridge.py:365-386`) returned `None` for self | `RS-267` |
| EADDRINUSE ⇒ one `Error:` line, no unlink | Low | refusal holds, **sentence wrong** | `bridge.py:1286-1296` maps every bind `OSError` to `REFUSAL_UNREACHABLE`; a second start measured the incumbent-held sentence and the incumbent inode unchanged (`1172 → 1172`) | `RS-373` |
| stale-endpoint liveness and unlink | Low | holds, race not atomic | `bridge.py:1269-1285`, `endpoint_is_live` (`:346-362`); **1024** stale `.sock` files retained in `/run/user/1000/acpgen-orchestrator` | `RS-270` (evidence added), `RS-373` |
| only the binder removes the endpoint | None | Holds | `ServiceThread.stop` gated on `self.bound` (`bridge.py:1382-1425`) | none |
| mutations require `confirm: true` exactly | None | Holds | `bridge.py:556-559`; `confirm:false` and `confirm:"true"` → `declined` | `RS-260` |
| CSRF: `Host` exact, `Origin` required | None | Holds | `server.py:1454-1464`; `Host: evil.example` → 403, `Origin: http://evil.example` → 403, POST without `Origin` → 403 | `RS-260` |
| no write route on a safe method / `Allow` | None | Holds | `ROUTE_TABLE` `server.py:76-120`; `PUT/DELETE/OPTIONS/POST /` → 405, `Allow: HEAD, GET` | none |
| path traversal in the served path | None | Holds | `server.py:118-127`; `/../../etc/passwd` → 404, `/%2e%2e/%2e%2e/etc/passwd` → 404 | none |
| launch path containment (`spec/` only) | None | Holds | `bridge.py:786-806`; `../../../etc/passwd` → `path_outside_spec`; `phase:"staging"` → `bad_phase` | none |
| command injection through agent/model/step | None | Holds | `validate_choice` `state.py:219-239`, `resolve_choices` `:242-268`; argv list, no shell (`bridge.py:770-780`); `--rm`, `-rf`, `a b`, `x;rm -rf /`, `$(id)`, `` `id` ``, `a\nb`, `..`, `\x00`, 129 chars, non-str all refused | none |
| `R-OG-20` allow-lists and the refusal path | None | Holds | `AGENT_KINDS` (`backends.py:21`), `MODEL_ARGUMENT` (`:37`), `select_model` (`:72-89`); `select_model("claude","gpt-5")` → refusal naming the model | `RS-293` |
| usage reading `0600`, atomic | None | Holds | `write_json_owner_only` `bridge.py:1068-1094`; `dir 0o700`, `file 0o600`, no `.tmp` left, `os.replace` | none |
| reading content cannot carry a key or outside path | None | Holds | fields `version/provider/source/read_at/windows/reason`; a planted `api_key=sk-…` window value rendered `REDACTED`, key and suffix absent | none |
| pre-planted symlink at the temp name | Low | **Defect** | `bridge.py:1078` `os.open(temp, O_WRONLY\|O_CREAT\|O_TRUNC)` without `O_NOFOLLOW`/`O_EXCL`, then `chmod` after `os.replace`; the symlink's target was overwritten and chmod'd `0600` | `RS-372` |
| CSP and static surface | None | Holds | `CSP_LITERAL` `server.py:45-48`; `app.js` has no `innerHTML`/`eval`/`document.write`; `test_static_scans` green | none |
| `R-OG-19.4` plan rendering | None | Holds | `document.py:1-120` (escape-first, no `href`); planted `<script>alert(1)</script>` rendered escaped; plan key masked | none |
| `R-OG-19.3` transcript masking | None | Holds | `redact_text("api_key: sk-…")` → `***REDACTED***` | none |
| absolute paths in a rendered plan/transcript | Low | verbatim (clause covers secrets only) | `/home/mike/.ssh/id_rsa` present as text in `/runs/{id}`; no page or log carries the console's own root (12 routes, `leaks=[]`) | `RS-374` |
| `R-OG-13.5` disabled-with-reason | None | Holds | `server.py:853-901`; with `start_service=False` every control rendered `disabled` + `Disabled: …` | `RS-276` |
| reader/writer separation | None | Holds | `grep 'Store(' orchestration/web/*.py` → only `ReadOnlyStore`; `mode=ro` + `PRAGMA query_only` | none |
| request bounding / no traceback on the wire | None | Holds | `MAX_BODY_BYTES` 4096, truncated body → `400`; a wedged peer → `503` after 10.01 s | none |

#### 3. Blocking findings

**None.** No Critical or High severity defect, no CISA KEV entry, and no Medium that is exploitable in this product's usage: every control in §2 was measured enforcing on this commit. The Medium-class items found are evidence-integrity and hygiene defects with no cross-boundary impact, and in `dev` they are reservations (`agents/team_lead.md` rule 10).

#### 4. Findings and reservations to open

**`RS-372` — symlink followed in the reading writer (Low).** Create `usage/mistral.json.tmp` as a symlink to a victim file, call `bridge.write_json_owner_only(<root>/usage/mistral.json, …)`: the victim is truncated, replaced and chmod'd `0600`. Pre-condition is write access inside `<root>/usage` (measured `0700`, same uid), so it is not a privilege boundary; `O_NOFOLLOW|O_EXCL` (or `tempfile.mkstemp` in the parent) is a one-line hardening. Owner **developer**; reopen when the writer opens its temp file with `O_NOFOLLOW`/`O_EXCL` and a pre-planted symlink leaves its target untouched.

**`RS-373` — endpoint residue and a misleading EADDRINUSE sentence (Low).** 1024 stale `*.sock` entries measured in `/run/user/1000/acpgen-orchestrator` (mode `0700`, all `0600`), so endpoints routinely outlive their service; every bind failure answers `REFUSAL_UNREACHABLE` where `RD-271` asks for the "already holds its endpoint" fact. Owner **developer**; reopen when a bind failure on an occupied path names the incumbent and the stale set is bounded (a reaper or an unlink on every exit path), measured over repeated starts.

**`RS-375` — the security suite is host-calibrated (Medium, evidence).** `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_web_security.py -q -p no:cacheprovider --basetemp=/tmp/…` on this commit: **8 failed, 50 passed, 131 subtests passed**. Named failures include `test_each_mutating_route_answers_503_with_one_line_and_no_change` (state digest moved — the mutation was applied) and two `TierAgreementTests` cases (`'ENFORCED' != 'DEGRADED'`). Cause: this host has `AF_UNIX`, `SO_PEERCRED`, `/run/user/1000` and mode-reporting filesystems, while the tests assume no `AF_UNIX` (`RS-276`/`RS-277`) and no mode reporting (`RS-262`). Consequence for security evidence: on a POSIX host the "no byte is written by a refused mutation" property is not tested at all. Owner **tester**; reopen when the suite passes on a host with `AF_UNIX` + a runtime root + mode reporting, with the same command recorded.

**`RS-374` — absolute paths are not redacted in rendered documents (Low, observation).** `/home/mike/.ssh/id_rsa` measured verbatim in `/runs/{id}` after being planted in a plan file. `R-OG-19.3`/`19.4` require **secret** masking (which holds) and `R-OG-8.4`'s no-path rule covers the console's own sentences (which holds). Owner **spec_specialist** (+ itso); reopen if a clause is written that requires path redaction in a rendered plan or transcript.

Reservations carried: `RS-275` **closed by this review** (verdict issued at `2d27b80…`/4702); `RS-259`, `RS-260`, `RS-262`, `RS-267`, `RS-270` (evidence added), `RS-276`/`RS-277` (**partly contradicted on 3.11.16**, still unmeasured on 3.14.10), `RS-293`/`RS-265`/`RS-278`, `RS-315` (both interpreters now one maintenance release behind, and 3.14.11's page enumerates no CVE), `RS-301`, `RS-264`/`RS-272`/`RS-281` — all unchanged.

#### 5. Gaps the ITSO could not close

1. **Gate interpreter not driven** (3.11.16 measured; 3.14.10 absent from the POSIX side), so nothing is a verdict at 3.14.10 (`RS-269`, `RS-315`).
2. **No second uid**: cross-user refusal read at source and by mode only.
3. **The worktree venv is empty for the closure** (`Lib/site-packages` carries `pip-26.2.1` only; `ruamel.yaml` and `pytest` absent; `pyvenv.cfg` reports 3.14.7), so the suite ran on the host interpreter — an installed-vs-locked evidence gap, not a product defect.
4. **No provider CLI, no Ollama, no browser**: `BLK-PROVIDER-CLI`, `BLK-OLLAMA-PULL`, `BLK-WEB-RENDER` stand.
5. **One source call failed**: NVD `keywordSearch=CPython` over 2026-10-01…2026-12-09 timed out (05:12:43Z–05:13:18Z, HTTP 000); substituted by the CPE query and recorded rather than papered over.

**Verdict.** Security review issued at `8f723d7` and at authority blob `2d27b80…`/4702: **no blocking finding; verdict withheld with the four reservations above and the carried ones**, which in `dev` blocks neither a step nor the delivery. No file in the repository was created, modified or deleted.

## 8. Increment verdicts at `8f723d7`

| Increment | Verdict | Basis |
| --- | --- | --- |
| `P0` | accepted with reservations (`RD-314`) — **unchanged** | no `spec/` or `old_spec/` byte in the delta; blob and pin unchanged, `pinned` |
| `I1` | accepted with reservations (`RD-327`, `RD-328`, `RD-352`) — **unchanged** | `test_web_runtime` 23 (`skipped=4`), `test_web_server` 46, heartbeat 5; the tester's mutant reddens the service rows |
| `I2a` | accepted with reservations (`RD-345`, `RD-356`) — **unchanged** | `test_web_usage` 45 (`skipped=1`), source/time mutant reddens |
| `I2b` | accepted with reservations (`RD-356`, `RD-381`…`RD-383`) — **unchanged** | `test_web_providers` 34, `test_web_service` 74; `RS-333`, `RS-336`, `RS-337` carried |
| `I3` | accepted with reservations (`RD-390`, `RS-281`) — **unchanged** | `test_web_transcript` 32; paragraph-join mutant reddens |
| `I4a` | accepted with reservations (`RD-403`) — **unchanged** | `test_orchestration_choices` 21; `select_model` mutant reddens two rows |
| `I4b` | accepted with reservations (`RD-417`) — **unchanged** | `test_web_choices` 7, `test_web_pages` 39 |
| `I5` | accepted with reservations (`RD-424`, `RS-272`, `RS-338`) — **unchanged** | `test_web_launch` 17; design corpus 39 components, 9 pages |
| `I6` | accepted with reservations (`RS-336`, `RS-337`, `RS-364`) — **unchanged** | `test_web_themes` 12; a removed theme reddens two rows |
| `I7` | **not accepted** (`RV-15`, `RV-16`, `RV-17`) | three carrier defects in the record, each one edit; `RV-10`…`RV-14` close |

## 9. Reservations opened or carried by this step

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-372` | the reading writer follows a pre-planted symlink at its temp name (`bridge.py:1078`, no `O_NOFOLLOW`/`O_EXCL`) | developer | the temp file is opened with `O_NOFOLLOW`/`O_EXCL` (or `mkstemp` in the parent) and a planted symlink leaves its target untouched |
| `RS-373` | endpoints outlive their service (1024 stale `.sock` measured) and every bind failure answers the unreachable sentence where `RD-271` asks for the incumbent-held one | developer + owner of `orchestration/bridge.py` | a bind failure on an occupied path names the incumbent **and** the stale set is bounded, measured over repeated starts |
| `RS-374` | absolute paths in a rendered plan or transcript are printed verbatim, the clauses covering secrets only | spec_specialist (+ itso) | a clause requires path redaction in a rendered document |
| `RS-375` | `tests/test_web_security.py` is calibrated to a host without `AF_UNIX`/modes: `8 failed, 50 passed` on a POSIX host, so the refused-mutation "writes no byte" property is untested there | tester | the same command passes on a host with `AF_UNIX`, a runtime root and mode reporting |
| `RS-364`, `RS-366`, `RS-370`, `RS-371`, `RS-347` | the citation rows read the document and not the site, no row reads a prose figure or a census skip limb, and the `…_reddens_…` rows are self-plants — `RV-15`, `RV-16` and `RV-17` are instances of this reach | tester + note owner | each row's own condition |
| `RS-259`…`RS-268`, `RS-301`, `RS-305`, `RS-315`, `RS-357`, `RS-359`, `RS-362`, `RS-367`, `RS-368`, `RS-369` | carried unchanged: this step writes no product, `spec/`, `old_spec/`, `agents/` or test byte and moves no blob | as each names | each row's own condition |
| `RS-275` | **closed** — the ITSO issued its verdict at the unchanged blob `2d27b805…f192` / 4702 in this step | itso | a `spec/` or `old_spec/` write moves the blob |

## 10. Handover

- **Implement** (the console's next step): the three edits of §4 — `:418`, `:419`
  in the note, `:418-419` in the release record and in register §3s, with
  `RD-440`'s "still resolves" withdrawn; the `I7` cell's `test_carrier_figures`
  figure stated at 33 (or the 23 attributed to `72b1cb0`); and the sixth skip
  named in the release record's suite-limbs row. No test row, no product byte,
  no floor move; the authority blob does not move, so no ITSO verdict is owed.
- **Task-note owner**: the landing section `RV-14` produced, and `RD-445`'s two
  dated sentences, which this review re-checked and leaves standing.
- **Documentalist**: nothing beyond the `RV-17` sentence; no figure in the
  release record moves except the two corrections.
- **Spec specialist**: nothing — no `spec/` or `old_spec/` byte moved, so no
  blob moved and no verdict is owed.
- **Console**: the merge with `--no-ff`, the push and the version branch, once
  `I7` is accepted on the corrected landing.

## 11. What this step does not decide

The `prod` answers to the questions the register carries, the citable wording of
`RS-372`…`RS-375` for the `spec_specialist`, and every increment already
accepted. No question is put to the operator and nothing is escalated
(`agents/team_lead.md` rule 10, phase `dev`).
