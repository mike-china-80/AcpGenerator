# Review 5 — run `0f551bf6afd1`, release `v2.5.0`, at `3771385`

Read-only review of `task/orchestrator-gui-v2.5.0` at
`3771385b4ce69972019202e61d947ad5266a7295`, against the approved plan
([run-0f551bf6afd1-plan.md](run-0f551bf6afd1-plan.md), revision 2) and the request
(`spec/orchestrator_gui.md`). Phase `dev`: nothing here blocks a step
(`agents/team_lead.md` rule 10), but **a defect the implement step can fix still
fails review** (`L16`), so the increment whose own acceptance cell a finding
touches is not accepted.

The landing under judgement is `dbe9226..3771385` — two commits: `185aaec` (the
fourth review's note and its register section) and `3771385` (the closure of
`RV-10`…`RV-13`, four documents, `+151/−16`, no test row, no product byte). All
ten increments have landed, so nothing is taken against an increment that has not
been attempted; only `I7`, whose acceptance cell `RV-10`…`RV-13` sit in, is
re-judged. Nothing accepted earlier is re-failed (`RD-314`, `RD-327`, `RD-328`,
`RD-345`, `RD-351`, `RD-352`, `RD-356`, `RD-381`…`RD-383`, `RD-390`, `RD-403`,
`RD-417`, `RD-424`): `P0`, `I1`, `I2a`, `I2b`, `I3`, `I4a`, `I4b`, `I5` and `I6`
keep the verdicts they hold.

`git status --porcelain` was empty before this step, at the same `HEAD`. This step
writes two files: this note and §3r of the run register
(`docs/tasks/run-0f551bf6afd1-decisions.md`). It writes no `spec/`, `old_spec/`,
`agents/`, `orchestration/` or test byte, and it does not touch the task note —
the correction §9 hands to the note owner is the implement step's to make.
Interpreters: gate `.venv/Scripts/python.exe` = CPython **3.14.10**
(`os.name = nt`, no `AF_UNIX`, measured); census `/usr/bin/python3` =
**3.11.16**. The authority blob in review is `2d27b805…f192` / **4702** lines at
pin `9d3c7fb`, `pins.verdict()` = `pinned`, measured here.

## 1. The verdict in one paragraph

`RV-10`, `RV-11`, `RV-12` and `RV-13` **close on their own reproductions**: the
census paragraph states 29 at `3e0beb8` and 33 here, both of which I re-derived
by `ast`; the sentence on the six failure rows now describes three of the six
that carry `BLK-POSIX-MODE`; the `ast` census is named at the three sites and the
`grep -c` over-count of 31/35 is recorded beside it; and the `grep` statement is
dated, with the three lines this tree answers stated and `RS-361` marked closed.
The gate (`Ran 1959`, `OK (skipped=6)`, exit 0, 201.233 s here), the AST census
(1959 over 70 modules), `SUITE_FLOOR` and the independent literal, the
specification gate (`Ran 143`), `test_carrier_figures` (33 on both interpreters),
the four-row pin table, the blob, the finding-id sets (21 / 21 / 21), the 68
resolved anchors and the twelve increment suites all reproduce exactly as the
landing states them. What does not hold is one sentence the landing itself
introduced: **`RV-14`** — the note's closing paragraph says *this landing opens*
`RS-364` and `RS-366`, where the note's own reservation table, `RD-422`/`RD-423`
and `RD-427` all place their opening in the fourth review and their carriage in
this landing. So `I7` is **not accepted**: one sentence, of the class this
release has returned in five consecutive rounds, introduced by the commit that
closes the class. The tester returns the same sentence as `TST-1` and accepts
`I7` with three low findings, two of which I carry rather than return (§4); the
ITSO re-issues its **withheld** verdict at the unchanged blob
`2d27b805…f192` / 4702, which blocks nothing in `dev`.

## 2. Readings this review took itself (`L17`)

| # | Command (cwd the worktree, gate interpreter `.venv/Scripts/python.exe`) | Output |
| --- | --- | --- |
| 1 | `git rev-parse HEAD`; `git status --porcelain` | `3771385b4ce6…7295`; empty, before and after | 
| 2 | `-m unittest discover -s tests` | **`Ran 1959 tests in 201.233s`**, `OK (skipped=6)`, exit 0 (one sample; `RS-349`/`RS-362` own the bound) |
| 3 | `-m unittest tests.test_spec_truthup tests.test_spec_blob_pin tests.test_spec_authority tests.test_carrier_figures tests.test_static_scans tests.test_release_docs` | **`Ran 143`**, `OK` in 2.43 s |
| 4 | the same six modules one at a time (`test_static_scans` by `discover -p`) | `44` · `23` · `6` · `33` · `16` · `21` — the sum the note states |
| 5 | `scan_test_methods(tests/)`; `contracts.SUITE_FLOOR`; `contracts.SUITE_HISTORY`; `grep -n FLOOR tests/test_v250_floor.py` | **1959 over 70 modules**; `1959`; `(1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)`; `61:FLOOR = contracts.SUITE_FLOOR` beside `91: self.assertEqual(FLOOR, 1959, …)` |
| 6 | `-m unittest tests.test_carrier_figures` on **both** interpreters; `tests.test_v250_floor` | `Ran 33`, `OK` (3.14.10) · `Ran 33`, `OK` (3.11.16) · `Ran 3`, `OK` |
| 7 | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`; `pins.verdict()`, `pins.measure()`, `pins.PINNED_COMMIT` | `2d27b805…f192`, **4702**; `pinned`, `{'sha256': '2d27b805…f192', 'lines': 4702}`, `9d3c7fb` |
| 8 | `ast` census of `def test_` for `test_carrier_figures`, `test_design_asbuilt`, `test_design_checklist`, `test_web_providers` at `72b1cb0`, `a0b55f8`, `3e0beb8`, `dbe9226`, `HEAD` | `23 / 28 / 49 / 32` · `27 / 31 / 52 / 34` · **`29`** / 31 / 52 / 34 · **`33`** / 31 / 52 / 34 · `33` / 31 / 52 / 34 |
| 9 | `git show <rev>:tests/test_carrier_figures.py \| grep -c 'def test_'` at `3e0beb8`, `dbe9226`, `HEAD` | `31` · `35` · `35` — the over-count `RV-10`/`RV-12` describe |
| 10 | `git rev-parse --short 3e0beb8^` | `e6658f8` — the worktree the census paragraph names |
| 11 | `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/`, and the same text at `dbe9226` | **3 lines**, all in `tests/test_carrier_figures.py` (`:378`, `:380`, `:418`), none inside a row; the same three at `dbe9226` |
| 12 | `grep -o "RF-[0-9]*" <doc> \| sort -u` over the note, the register and the release record | `RF-1`…`RF-21` in each — 21 / 21 / 21 (each of the two run documents also carries one bare `RF-` in prose) |
| 13 | the anchor row's own collection, imported | **68** anchors: 9 note, 1 release record, 56 register, 2 `CHANGELOG.md` |
| 14 | the twelve increment suites, one module per process (`test_web_server`, `test_web_hygiene`, `test_web_transcript`, `test_web_usage` beside them) | `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 / 74 / 52 / 31`; `46` · `42` · `32` · `45 (skipped=1)` — every count the note, the release record and the register state |
| 15 | the census table's six `failures=` rows, `grep -n "BLK-POSIX-MODE"` | three carry `RS-262` **and** `BLK-POSIX-MODE` (`test_web_gate`, `test_web_runtime`, `test_web_server`); `test_orchestration_sandbox` `RS-271`, `test_web_security` `RS-262/276/313`, `test_web_service` `RS-267` carry `RS-` ids alone |
| 16 | `git diff --stat dbe9226 3771385`; `git show --stat 185aaec` | five files: `185aaec` adds the review note and 82 register lines; `3771385` = `CHANGELOG.md`, the release record, the note, the register — **no test, product, `spec/` or `old_spec/` byte** |
| 17 | `git grep -l "/mnt/c/"` at `HEAD`, `dbe9226`, `main` | **42** · **41** · **45** — this landing adds one, its own review note (`185aaec`) |
| 18 | `/usr/bin/python3 -m unittest tests.test_v250_floor` | `Ran 3`, **`OK (skipped=1)`** — the row the census table states as `3 OK` (`RS-370`) |
| 19 | `run_choices` on the release record's own example `--model fast --choice implement::slow` | accepted: `implement` → `('', 'slow')` over the default — the documented usage is legal |

Taken again **after this step's two writes**, so the records this step adds are
inside the measured tree: the full gate `Ran 1959`, `OK (skipped=6)`, exit 0 in
198.427 s; the specification gate `Ran 143`, `OK` in 2.268 s; and
`tests.test_carrier_figures` `Ran 33`, `OK` on 3.14.10 and on 3.11.16. No floor
moves: the AST census is still 1959 over 70 modules and this step adds no test
row.

## 3. The four returned defects, judged on their own reproductions

| Defect | Reproduction re-run here | Verdict |
| --- | --- | --- |
| `RV-10` — the census paragraph stated 31 for `3e0beb8` | rows 8 and 9, then `sed -n '281,296p' docs/tasks/orchestrator-gui-v2.5.0.md` | **closes**: the paragraph states **29** at `3e0beb8` with the commit named and **33** for this landing, "the four rows of `RV-7` to `RV-9` added to that 29"; 29 is the `ast` census and the number `unittest` collects, 31 is `grep -c`'s over-count of two prose lines, and the module's own census row (`:342`) still states 33 |
| `RV-11` — "not a `BLK-` id" | row 15, then `sed -n '292,297p'` of the note and `docs/releases/v2.5.0.md` around `:153` | **closes**: the paragraph now states a reading, `failures=N`, the `RS-` id that owns the cause, "and beside a `BLK-` id too where the cause is a limb this host cannot measure — which is what `test_web_gate`, `test_web_runtime` and `test_web_server` carry". Three of six is exactly right |
| `RV-12` — the collecting command named did not print its own figures | rows 8 and 9; `grep -n "ast\` census"` over the note and the register | **closes**: `note:476`, register `:1042` and register `:1097` name the `ast` census — "class-level `def test_`, the count `unittest` collects" — and record the `grep -c` over-count rather than deleting it. Every figure the rows state reproduces |
| `RV-13` — two statements the landing itself falsified | row 11; `sed -n '415,419p'` of the note; `sed -n '1058,1064p'` and `:1103,1108p` of the register | **closes**: the reservation row dates the claim to `8577345`, states the three lines this tree answers, and marks `RS-361` closed; the register's `RV-9` row now says the transcript is "kept and verifies it at `a0b55f8` — `54:`/`84:` with the `1953` literal", which `git show a0b55f8:tests/test_v250_floor.py \| grep -n FLOOR` confirms |

## 4. Findings

### `RV-14` — returned, low, blocking by class: the note says this landing *opens* two reservations the fourth review opened

`sentence` — `docs/tasks/orchestrator-gui-v2.5.0.md:537-538`:

> The two reservation rows it opens, `RS-364` and `RS-366`, are carried in the
> same register.

Its own artefacts place the opening elsewhere:

1. The note's reservation table, `:417-418`, ends both rows with "`RS-364`,
   opened by the close-out review" and "`RS-366`, opened by the close-out
   review".
2. The register opens them in §3p: `RD-422` (`:1203`) and `RD-423` (`:1204`),
   and both rows sit under `### Reservations opened or closed by this step`
   (`:1206`).
3. `RD-427` (`:1273`) states the opposite of the sentence: "`RS-361` **closes**
   and `RS-358` **closes**; `RS-364` and `RS-366` are **carried from this
   step**".

Reproduction: `sed -n '537,538p' docs/tasks/orchestrator-gui-v2.5.0.md`;
`sed -n '417,418p'` of the same file; `grep -n "RD-42[23]\|carried from this step"
docs/tasks/run-0f551bf6afd1-decisions.md`. Fix: one word — "carries" (or "leaves
open") for "opens", as the register's own wording has it.

It is one sentence and it moves no figure, id, set or condition, which is why it
is **low**; it is counted **blocking** because it is the class this release has
returned in five consecutive rounds (`L1`), because the landing introduced it
while closing that class, and because the sentence is the note's own send-off:
what a reader takes from it is the wrong owner for two live reservations. Two
precedents apply and point the same way: `RV-8`(b), returned in review 3, was an
attribution of a sentence to a document that never carried it, and `RD-418`
counted a one-digit carrier defect blocking for the same reason. The alternative
— accepting `I7` and carrying this as a reservation — is available under rule 10
and I did not take it, because the defect is one word in a file the implement step
already owns and `L16` sends that back rather than filing it.

### Observations — recorded, not raised as returns

- **The census row for `test_v250_floor` omits its skip** (`TST-2`). `:362` reads
  ``| `test_v250_floor` | 3 OK |``, and `/usr/bin/python3 -m unittest
  tests.test_v250_floor` answers `OK (skipped=1)` (row 18) — while `:374` states
  `test_web_runtime` as `failures=1, skipped=3`, so the table's own convention
  records a skip when it has one. The count is right; the reading is partial.
  **Carried, not returned**: the fourth review's tester measured exactly this
  reading (`Ran 3`, `OK (skipped=1)`) and the review accepted the census table's
  figures at `dbe9226` (`RD-407`, "its counts and per-module causes are recorded
  in the task note"), so re-failing it now would re-fail accepted evidence
  (`RD-351`). `RS-370`.
- **"The twelve increment suites" names two memberships** (`TST-3`). The register
  `:1190` lists `23 / 5 / 45 / 34 / 63 / 32 / 17 / 7 / 12 / 14 / 39 / 21`
  (runtime, heartbeat, usage, providers, orchestration_transcripts, transcript,
  launch, choices, themes, limbs, pages, orchestration_choices); the note `:442`
  and the release record `:89` list `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 /
  74 / 52 / 31` (the plan's twelve, with `test_web_service`, `test_design_
  checklist` and `test_design_asbuilt`). Every individual value is true of the
  module it belongs to (row 14 and `test_orchestration_transcripts` 63 in the
  census table). **Carried**: the register's list reproduces the fourth review's
  own twelve, which its note declares and annotates ("every one matches the
  note's string where the two overlap"), so the ambiguity is inherited from that
  record rather than introduced here. `RS-369`.
- **A document's own line pointer is read by no row, and one has already
  drifted** (`TST-4`). `register:1181` and `:1223` cite `note:411` for the
  `RS-361` reservation row; at `185aaec` that row *was* line 411 and at this tree
  it is `:417`, because `3771385` shifted the row by **six** lines (measured:
  `185aaec:411` → `3771385:417`; the tester's contribution calls it eight, which
  is the added-line count of the same region, not the net shift) — `HEAD:411` is
  a table separator. The pointer is correct at its date and lives in a dated
  record, which is why it is not returned; `CitationAnchorTests` reads only
  `module.py:NN`, so nothing else would see it. `RS-371`.
- **The host-path census rises by one.** `git grep -l "/mnt/c/"` reads 42 at this
  tree, 41 at `dbe9226` and 45 at `main` (row 17); the addition is this run's own
  review notes, which quote a workspace root as evidence. No document of the four
  states a host-path figure (searched), so no claim is contradicted; recorded
  because the release's evidence does not read the count.
- **The ITSO's `O-3`.** `R-OG-10.6`'s *Check*, as amended by `S1-45`, says the
  route table's mutating entries "equal the constant the tier enumerates"; the
  tier holds no such constant and the independent literal is
  `contracts.MUTATING_ACTIONS`. The equality measures true, so this is a wording
  gap of the `RS-301` class with no security effect, carried by the ITSO.
- **All four corrections are prose, and no row reads them** (`RS-366`, and the
  tester's reading in §5): the `29` at `3e0beb8`, the six-row sentence, the
  instrument names and the dated `grep` are unarmed; the one armed half of
  `RV-10` is the `33`, which the census row and the release table already read.
  That is why `RV-10` reached four green suites before a reviewer re-derived it,
  and why `RV-14` — a sentence — reached this review only through a reader. The
  class has an owner and a reopen condition; no reviewed finding required a row,
  so it stays a reservation.

## 5. The tester's contribution, reproduced in full for the task-note owner

## tester — independent acceptance verification, run `0f551bf6afd1`, release v2.5.0

**Reviewed commit:** `3771385b4ce69972019202e61d947ad5266a7295` (`task/orchestrator-gui-v2.5.0`), landing `dbe9226..3771385` (`185aaec` review note, `3771385` the closure of `RV-10`..`RV-13`). **Phase:** `dev`. **Gate interpreter:** `./.venv/Scripts/python.exe` CPython 3.14.10, `os.name=nt`. **Census interpreter:** `/usr/bin/python3` 3.11.16 (command policy allowed it; it was **not** refused, so I used it). `git status --porcelain` empty before and after; every command below is read-only, no tracked file was written, nothing was committed, no Oracle connection was made and no credential touched. Scratch scripts live in `/tmp` and were fed to Python on stdin because the Windows interpreter cannot read `/tmp`.

**Addressed to:** the owner of `docs/tasks/orchestrator-gui-v2.5.0.md`.

---

### (a) Verdict per increment

| Increment | Verdict at `3771385` | Basis (my own readings, §b) |
| --- | --- | --- |
| **P0** | **Accepted — evidence still reproduces** | pin table = `pins.py` = blob `2d27b805…f192`/4702 (`pinned`, pin `9d3c7fb`); the three pin commits touch `orchestration/pins.py` alone; spec gate modules 44/23/6/21 green, `test_static_scans` 16 by discover, the six together `Ran 143 OK`; `LAST_S1_ITEM = 48` and both `v2.5.0` rows read `S1-42` to `S1-48` in three writes; 24/7/17 module lines in the authority equal 24/7/17 files on disk |
| **I1** | **Accepted with reservations — evidence still reproduces** | `test_web_runtime` 23 (`skipped=4`), `test_web_server` 46, `test_orchestration_heartbeat` 5, all green; the production beat is reachable (`state.py:1279`, caller `__main__.py:562`). `AF_UNIX` absent on the gate interpreter (measured), so `R-OG-16.1/16.3`'s socket limb stays unmeasurable here — as the note states (`RS-276`, `BLK-AF-UNIX`) |
| **I2a** | **Accepted — evidence still reproduces** | `test_web_service` 74 green; set equality at `tests/test_web_service.py:1108-1111` present and asserted both ways (`RF-21`) |
| **I2b** | **Accepted — evidence still reproduces** | `test_web_providers` 34 green; `OLLAMA_MODEL_CELLS` present; `COMPONENT_NAMES` = 39; design corpus pages named in the release exist |
| **I3** | **Accepted — evidence still reproduces** | `test_web_transcript` 32 green; `orchestration/web/document.py` present; `DECLARED_COUNT = 24` equals the 24 files on disk |
| **I4a** | **Accepted — evidence still reproduces** | `test_orchestration_choices` 21 green |
| **I4b** | **Accepted — evidence still reproduces** | `test_web_choices` 7, `test_web_pages` 39 green; the note's own label figure reproduces: **23** `<label for>` over the nine served documents, **15** on `/launch` |
| **I5** | **Accepted with reservations — evidence still reproduces** | `test_web_launch` 17 green; `docs/design/as-built/launch-surface.md` present; `AS_BUILT_PAGES` = 9. `/launch` carries no live region (measured: `refresh_block('/launch') == ''`), so `RS-338` stands as stated |
| **I6** | **Accepted with reservations — evidence still reproduces** | `test_web_themes` 12, `test_web_hygiene` 42 green; 10 `[data-theme]` blocks and `THEME_OPTIONS` = 11 (measured) |
| **I7** | **Accepted — `RV-10`, `RV-11`, `RV-12`, `RV-13` close on their own reproductions at this tree; three low findings and five reservations recorded, none touching the increment's acceptance cell** | RV-10: 29 at `3e0beb8`, 33 here (my AST census), paragraph states exactly that; RV-11: the sentence now states what the six failure rows carry and three of them do carry `RS-262` + `BLK-POSIX-MODE`; RV-12: `ast` census named at `note:476`, `register:1042`, `register:1097` and the `grep -c` over-count 31/35 recorded, both measured; RV-13: the grep is dated and answers exactly three lines (`tests/test_carrier_figures.py:378,380,418`, all inside docstrings), and the register no longer calls the `RV-9` transcript "dropped" — it is kept and verified at `a0b55f8` (`54:`/`84:` with the `1953` literal, measured). Gate 1959 = AST census 1959 = `SUITE_FLOOR` 1959 = the independent literal at `tests/test_v250_floor.py:91`; the landing adds no test row and changes no product byte (`git diff --stat dbe9226 3771385` = five documents) |

Nothing accepted earlier is re-failed. Nothing in this verdict is withheld: `dev` blocks on nothing, and no finding below is marked blocking.

---

### (b) Commands and their outputs (every number measured by me at `3771385`)

| # | Command | Output |
| --- | --- | --- |
| 1 | `git rev-parse HEAD`; `git status --porcelain` | `3771385b4ce69972019202e61d947ad5266a7295`; empty, before and after every check |
| 2 | `./.venv/Scripts/python.exe -m unittest discover -s tests` | `Ran 1959 tests in 206.120s` · `OK (skipped=6)` · exit 0 |
| 3 | `scan_test_methods(Path("tests"))` (the release's own scanner); `contracts.SUITE_FLOOR`; `test_v250_floor.FLOOR` | **1959 over 70 modules**; `1959`; `FLOOR = contracts.SUITE_FLOOR` (`:61`) beside `self.assertEqual(FLOOR, 1959, …)` (`:91`) — the runner, the census and both declarations agree |
| 4 | AST census of `def test_` per commit (12 revisions) | `762b96e` 1723 · `4d1a297` **1752** · `2093c85` 1802 · `e01112d` 1834 · `db8d04b` 1918 · `9d3c7fb` 1918 · `792f1e1` 1930 · `72b1cb0` 1941 · `a0b55f8` 1953 · `3e0beb8` 1955 · `dbe9226` 1959 · `3771385` **1959** (70 modules from `db8d04b` on) — the whole ladder the note and `SUITE_HISTORY = (1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)` state reproduces |
| 5 | `-m unittest tests.test_spec_truthup / test_spec_blob_pin / test_spec_authority / test_carrier_figures / test_release_docs` | `Ran 44` · `Ran 23` · `Ran 6` · `Ran 33` · `Ran 21`, all `OK` |
| 6 | `discover -s tests -p test_static_scans.py` (run by name it cannot import `support`: `ModuleNotFoundError: No module named 'support'`, as the release states) | `Ran 16 tests` · `OK` |
| 7 | `discover -s tests -k` the six spec-gate filters | `Ran 143 tests` · `OK` — the `Ran 143` figure is reproducible in one command |
| 8 | AST census `test_carrier_figures` at `3e0beb8` / `dbe9226` / `3771385`; `git show <rev>:tests/test_carrier_figures.py \| grep -c 'def test_'` | **29 / 33 / 33**; grep **31 / 35** — exactly the over-count `RV-10`/`RV-12` describe |
| 9 | Regex over the note's census table (`^\| \`test_x\` \| reading \|`) | **70 rows**; **42** `N OK` rows, **every one** equal to that module's AST census (no mismatch); **22** `import error`; **6** `failures=` rows; cause labels: 17 `ruamel` + 5 `support`-by-name; families 42+17+5+6 = 70 and 3+10+1+8+2+1 = **25** runtime failures |
| 10 | `/usr/bin/python3 -m unittest tests.<module>` for all **42** counted rows | every reading equals the table: 29, 24, **33**, 31, 52, 21, 20, 11, 2, 4, 5, 4, 3, 7, 8, 6, 7, 32, 20, 4, 39, 42, 17, 63, 21, 6, 23, 44, 3, 7, 42, 17, 14, 39, 24, 34, 44, 26, 24, 12, 32, 45 |
| 11 | `/usr/bin/python3 -m unittest tests.<module>` for the **6** failure rows | `test_orchestration_sandbox` `failures=3` · `test_web_gate` `failures=10` · `test_web_runtime` `failures=1, skipped=3` · `test_web_security` `failures=8` · `test_web_server` `failures=2` · `test_web_service` `failures=1` — all six exactly as tabled |
| 12 | Spot-check of the two import classes | `tests.test_acpgen_diff` → `ModuleNotFoundError: No module named 'ruamel'`; `tests.test_runner_parity` → `No module named 'support'` |
| 13 | `grep -o "RF-[0-9]*" <doc> \| sort -u` | note 21 ids (`RF-1`…`RF-21`), register 21, release record 21 — the `21 / 21 / 21` claim holds; each of the first two also carries one bare `RF-` in prose |
| 14 | `git show <rev>:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l` at `c0f48f4`, `7a30598`, `6541d59`, `c2c7476`, `9d3c7fb`, `3771385` | `7e5988f4…f94c`/4554 · `e3c5db54…461a`/4662 · `6020f2fd…eed9`/4674 · `2d27b805…f192`/4702 · same/4702 · same/4702 — the four-row pin table is exact; `pins.verdict()` = `pinned`, `pins.PINNED_COMMIT = 9d3c7fb`; `git show --stat` on `7a30598`, `6541d59`, `c2c7476` = `orchestration/pins.py` alone |
| 15 | `grep -c '^orchestration/' old_spec/…spec`; `grep -c '^orchestration/web/.*\.py'`; files on disk | **24** · **7**; disk 24 / 7 / 17 outside — equal to `AUTHORITY_MODULE_COUNT` / `AUTHORITY_WEB_MODULE_COUNT` / `AUTHORITY_OUTSIDE_MODULE_COUNT` and to `DECLARED_COUNT = 24` |
| 16 | AST per module at `792f1e1` → `72b1cb0` → `a0b55f8` → `3e0beb8` → `dbe9226` → `3771385` (`test_carrier_figures`, `test_design_asbuilt`, `test_design_checklist`, `test_web_providers`, `test_web_service`) | `16,28,47,30,74` → `23,28,49,32,74` (**+11**) → `27,31,52,34,74` (**+12**) → `29,31,52,34,74` (**+2**) → `33,31,52,34,74` (**+4**) → same (**+0**) — every per-landing delta in the note, the release record and `CHANGELOG.md` reproduces |
| 17 | `grep -n "GATE_INTERPRETER = \|^FLOOR = \|self.assertEqual(FLOOR" tests/test_v250_floor.py`; the same at `a0b55f8` and `3e0beb8`; `git show 3e0beb8:tests/test_v250_floor.py \| sed -n 54p` | here `:58` / `:61` / `:91`; `a0b55f8` `:54` / `:84` with the `1953` literal; `3e0beb8` `:57` / `:87` with `1955`; `3e0beb8:54` = `GATE_INTERPRETER = "3.14"` — the `RV-9` evidence is exact |
| 18 | `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/`, and `git grep -c` over `tests/` at `8577345`, `dbe9226`, `3771385` | here **3 lines**, all in `tests/test_carrier_figures.py` (`:378`, `:380`, `:418`, inside `FloorCitationTests`'/`CitationAnchorTests`' docstrings, none in a row); **nothing** at `8577345`; 3 at `dbe9226` — the `RV-13` dating and the CHANGELOG's "from `dbe9226` on" are both true |
| 19 | The test's own anchor regex over the four documents | **68** anchors, **9 / 1 / 56 / 2** over note / release / register / CHANGELOG — the register's figure is exact |
| 20 | `git diff --stat dbe9226 3771385`; `git show --stat 3771385` | 5 files, all documents (`CHANGELOG.md`, `docs/plans/…-review-4.md`, `docs/releases/v2.5.0.md`, the note, the register); `3771385` alone = the four documents — "no test row, no product code" is true |
| 21 | Label scan with the module's own fixtures (`fixtures.RunningServer`, `live_documents()`) | 9 documents served `200`; `<label for>` = **23** total, **15** on `/launch` — the `RF-19` prose figure is exact |
| 22 | Themes / components / pages | `[data-theme="…"]` blocks **10**; `server.THEME_OPTIONS` **11**, `ROUTE_TABLE` 31; `COMPONENT_NAMES` **39**; `AS_BUILT_PAGES` **9** |
| 23 | Content of cited anchors | `server.py:767` = `'<p id="launch-result"></p>'` (no `aria-live`); `state.py:1279` = `store.heartbeat(self.attempt_id)`; `__main__.py:562` = `with Heartbeat(store.directory, attempt_id):`; `interaction-guidelines.md:300` = the "**Keys.**" paragraph; `test_web_service.py:1108-1111` = the two set-equality assertions; `refresh_block('/launch') == ''` and the rendered `/launch` document carries no `id="live"` |
| 24 | My own plants against the rows added at `dbe9226` (`FloorCitationTests`), fed a `/tmp` copy | shipped note **GREEN** · one site reverted to `self.assertEqual(FLOOR, 1953,` **GREEN (defect survives)** · all sites reverted **RED** |
| 25 | My own plants against `CitationAnchorTests`, `DOCUMENTS` re-pointed at a `/tmp` copy | shipped **GREEN** · `tests/test_v250_floor.py:54` appended (the exact `RV-9` defect) **GREEN** · anchor at an existing but wrong line **GREEN** · anchor past the module's end **RED** |
| 26 | `hasattr(socket, "AF_UNIX")` | gate interpreter **False**, census interpreter **True** — the `BLK-AF-UNIX` limitation is real, not a convenience |
| 27 | `-m unittest tests.test_orchestration_heartbeat`; the twelve increment suites, one module per invocation | heartbeat `Ran 5 OK`; `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 / 74 / 52 / 31` — the note's, the release record's and the register's figures all reproduce |

---

### (c) Findings

### TST-1 — the note says this landing *opens* two reservations that the register says the review opened and this landing carries

- **Severity:** Low. **Blocking:** no.
- **Where:** `docs/tasks/orchestrator-gui-v2.5.0.md:537-538` — "The two reservation rows it opens, `RS-364` and `RS-366`, are carried in the same register."
- **Contradicted by:** `docs/tasks/run-0f551bf6afd1-decisions.md:1203-1204` (`RD-422`, `RD-423`, the review step opening both), `:1210` and `:1212` (both rows inside §3p's "Reservations opened or closed by this step"), and `:1273` (`RD-427`: "`RS-364` and `RS-366` are **carried from this step**").
- **Reproduction I ran:** `grep -n "The two reservation rows it opens" docs/tasks/orchestrator-gui-v2.5.0.md` → `537:`; `grep -n "RS-364\|RS-366" docs/tasks/run-0f551bf6afd1-decisions.md` → `1203, 1204, 1210, 1212, 1227, 1273, 1283, 1284, 1294, 1295`; the two §3p rows sit under the heading `### Reservations opened or closed by this step` (`:1206`), the §3q wording is "carried".
- **Fix:** one word — "carries" for "opens". It touches no figure, id, set or condition, so it does not touch `I7`'s acceptance cell; recorded because this landing's whole subject is carrier prose.

### TST-2 — the census table states `3 OK` for a row whose 3.11.16 reading carries a skip, while the same table records skips elsewhere

- **Severity:** Low. **Blocking:** no.
- **Where:** `docs/tasks/orchestrator-gui-v2.5.0.md:362` — ``| `test_v250_floor` | 3 OK | collects and passes | n/a |`` — against `:374`, ``| `test_web_runtime` | failures=1, skipped=3 |``.
- **Reproduction I ran:** `/usr/bin/python3 -m unittest tests.test_v250_floor` → `Ran 3 tests in 0.895s` · **`OK (skipped=1)`** (the module's own `skipTest(... "BLK-GATE-CENSUS")` on a non-3.14 interpreter). The count `3` is right; the skip is not recorded, and the note's families paragraph ("42 modules collect and pass on this interpreter too") reads the row as a clean pass.
- **Why it is not blocking:** `CensusTableFigureTests` reads `N` and compares it with the module's `def test_` census, and no figure is falsified. The table states a *reading*, and the reading it states is incomplete against the convention it follows three rows later.
- **Fix:** `3 OK (skipped=1)`.

### TST-3 — "the twelve increment suites" names two different sets of twelve

- **Severity:** Low. **Blocking:** no.
- **Where:** `docs/tasks/run-0f551bf6afd1-decisions.md:1190-1191` — "the twelve increment suites at `23 / 5 / 45 / 34 / 63 / 32 / 17 / 7 / 12 / 14 / 39 / 21`" — against `docs/tasks/orchestrator-gui-v2.5.0.md:442` ("the twelve increment suites collect `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 / 74 / 52 / 31`") and `docs/releases/v2.5.0.md:89`.
- **Reproduction I ran:** the two literals; then each value against its module (§b row 27): the register's twelve are `test_web_runtime 23`, `test_orchestration_heartbeat 5`, `test_web_usage 45`, `test_web_providers 34`, `test_orchestration_transcripts 63`, `test_web_transcript 32`, `test_web_launch 17`, `test_web_choices 7`, `test_web_themes 12`, `test_web_limbs 14`, `test_web_pages 39`, `test_orchestration_choices 21`; the note's and the release's twelve are the same minus `test_web_usage` and `test_orchestration_transcripts`, plus `test_web_service 74`, `test_design_checklist 52`, `test_design_asbuilt 31`.
- **Why it is not blocking:** every individual value is true of the module I mapped it to; the defect is the identity "the twelve increment suites", used for two memberships. The plan's `I7` cell requires the *finding-id* sets to be equal both ways, and they are (§b row 13).
- **Fix:** one declared tuple (`contracts.INCREMENT_SUITES`, twelve names) read by both documents, or both lists spelled with module names.

---

### (d) Reservations I open or change

| ID | Statement | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-T1` | **opened:** "the twelve increment suites" has no declared membership, so two documents can state two twelves under one name (`TST-3`) | note owner + register owner | one constant lists the twelve, **and** the note, the release record and the register read that constant — or each document names its twelve modules |
| `RS-T2` | **extends `RS-364`, now with my own measurement:** `FloorCitationTests` is a whole-document containment check. I fed it a `/tmp` copy of the note with **one** site reverted to `RV-6`'s `self.assertEqual(FLOOR, 1953,` and the row stayed `OK`; reverting every site reddens it (§b row 24) | tester | a row reddens on the **shipped** document with one stale site restored — i.e. the per-site limb lands, not only the "no second occurrence survives" premise |
| `RS-T3` | **extends `RS-347`:** the two `…_reddens_…` rows added at `dbe9226` plant a string and assert on that string; they never revert a shipped line. My external plants (§b rows 24-25) are the only evidence that the shipped rows can redden | tester | a plant is claimed for the shipped row only when the shipped line is reverted at a reviewed SHA |
| `RS-T4` | **opened:** `CitationAnchorTests` reads only `module.py:NN`. A document's pointer at **its own** line is read by no row, and this landing already drifted one: the review's handover cites `note:411` (`register:1227`, `:1233`) and the row lives at `note:417` here, because `3771385` inserted eight lines above it (I verified `185aaec:411` is that row). The pointer's content survived; the number did not | note owner + register owner | a row resolves a document's own `note:NN` / "this file`:NNN`" pointer, **or** such pointers are replaced by the row's heading |
| `RS-T5` | **opened:** no row reads a census row's `skipped=` limb — `CensusTableFigureTests` matches `N OK` only, so `3 OK` and `OK (skipped=1)` are indistinguishable to it (`TST-2`) | tester | the row parses a `skipped=N` limb, or a row states a reading only in the form the table's convention records |

`RS-364` and `RS-366` as filed by the close-out review stand, and my plants confirm both are described accurately rather than over- or under-stated. `RS-347`, `RS-363`, `RS-349`, `RS-362`, `RS-358`, `RS-361` unaffected by this verification.

---

### (e) What reproduced as claimed

1. **The gate, three ways.** Runner `Ran 1959`, `OK (skipped=6)`, exit 0; AST census 1959 over 70 modules; `contracts.SUITE_FLOOR` 1959 and the independent literal at `tests/test_v250_floor.py:91`. The three agree, at the figure the note, the release record and the register all state.
2. **The whole suite ladder** at twelve revisions (1723 → 1752 → 1802 → 1834 → 1918 → 1930 → 1941 → 1953 → 1955 → 1959 → 1959), including the "1752 post-landing tree" row the note carries and every `SUITE_HISTORY` entry.
3. **The specification gate**: 44 / 23 / 6 / 33 / 16 / 21, sum 143, reachable in one `discover` invocation.
4. **The 3.11.16 census table, row by row**: 70 rows, 42 counted rows all equal to the module's own `def test_` census, 22 import errors split 17 `ruamel` / 5 `support`-by-name, 6 failure rows at `failures=3 / 10 / 1+skipped=3 / 8 / 2 / 1`, summing to 25, and 42+22+6 = 70. Every module I ran matched.
5. **`RV-10`**: 29 at `3e0beb8`, 33 here; `grep -c 'def test_'` 31 and 35; the paragraph now states 29 with the commit named.
6. **`RV-11`**: the sentence states a reading, the owning `RS-` id, and a `BLK-` id "where the cause is a limb this host cannot measure", and names exactly the three rows that carry `BLK-POSIX-MODE`.
7. **`RV-12`**: the `ast` census named as the collecting instrument at `note:476`, `register:1042`, `register:1097`; the over-count recorded rather than deleted.
8. **`RV-13`**: the grep dated to `8577345` (0 lines there, 3 here, all in docstrings, none in a row), and the register's `RV-9` row keeping and verifying the transcript at `a0b55f8` (`54:`/`84:`, `1953`) rather than calling it dropped.
9. **The pin table** equals `pins.py` equals the blob: four rows, three pin commits touching `orchestration/pins.py` alone, `pinned` at `9d3c7fb`.
10. **The module-list pair** 24 / 7 / 17 in the authority equals 24 / 7 / 17 on disk; `DECLARED_COUNT` 24.
11. **The finding-id sets** 21 / 21 / 21 (`RF-1`…`RF-21`), and `RF-17` correctly carried open as `RS-301` in the release record while the register counts eighteen closed plus `RF-20`/`RF-21` = 21.
12. **The landing's own declarations**: five documents changed, four of them by `3771385`; no test row, no product byte; the floor unchanged at 1959; the blob unchanged.
13. **The prose anchors I could resolve by content** (`server.py:767`, `state.py:1279`, `__main__.py:562`, `interaction-guidelines.md:300`, `test_web_service.py:1108-1111`, the 23/15 label count, 39 components, 9 pages, 10 theme blocks, 11 options, `/launch` with no live region).

### What the landing's own added rows do and do not read

This landing (`dbe9226..3771385`) **adds no test row at all**, and says so (`RD-394`, `RD-426`). The rows that now carry the carrier discipline are the four added at `dbe9226` and the earlier figure rows, and their reach is exactly:

- **They read:** a declaration string *anywhere* in a document (containment), an anchor's **existence** (its number ≤ the module's line count and not backwards), every `` | `test_x` | N OK | `` census row against that module's AST census, every four-digit `Ran` reading in the two release documents against `SUITE_HISTORY` plus the floor, the finding-id sets, the authority's module-list line counts, and the release table's module counts.
- **They do not read:** a figure stated in a sentence (the `29` at `3e0beb8`, the `31`/`35` over-count, the `68` anchors — the row asserts `>= 40` —, the `23`/`15` labels — the row asserts `>= 15` —, any duration); a stale form restored at **one** site (my plant: green); an anchor's **content** (my plant: `tests/test_v250_floor.py:54` appended, green — and `:54` is a blank line today, which is the whole `RV-9` defect); a bare `:NN` or `note:NNN` self-pointer (out of scope by construction, `RS-363`, and `RS-T4` shows the drift already happened); a census row's `skipped=` limb (`RS-T5`).
- **Unarmed new claims:** all four corrections of this landing are prose and every one of them is read by no row — the `29`-at-`3e0beb8` figure, the six-failure-rows sentence, the instrument names, the `31`/`35` over-count, and the dated grep sentence. The only armed half of the `RV-10` correction is the `33`, which the census row and the release table already read; `29` is unarmed, which is why `RV-10` reached four green suites before a reviewer re-derived it. The note states this honestly (`RS-366`), and no reviewed finding required a row, so this is a reservation, not a defect — but it is the reason a fifth round is likely if the next carrier claim is again a paragraph.

### (f) Missing evidence, stated honestly

- **Timings are samples by other roles.** My one gate sample is `206.120 s` on a tree another process was running the same suite on; I claim no bound and cannot confirm the note's or the register's durations (`209.827 s`, `200.484 s`, `228.742 s`, `200.420 s`, `202.667 s`, `193.3–197.3 s`). No row reads a duration (`RS-362`), so this is reproducible only by re-running.
- **The `R-OG-16` end-to-end socket limb is unmeasurable on this host** (no `AF_UNIX` on the gate interpreter — measured). I verified presence and wiring of `ServiceThread`/`Heartbeat` and the POSIX halves only through the census interpreter's module runs. `I1`'s five-actions-on-one-real-socket acceptance stays owed exactly as the note states.
- **POSIX mode limbs** (`RS-262`, `BLK-POSIX-MODE`) I could only observe as the table states them (`test_web_gate` 10, `test_web_server` 2, `test_web_runtime` 1); I did not cause them.
- **Provider surfaces** were not exercised: no provider CLI ran, no model pulled (`RS-265`, `RS-266`, `RS-278`), so `R-OG-17.1`'s three sources and the model pickers' disabled-with-reason remain unverified here too.
- **Painted pixels / browser behaviour** (`BLK-WEB-RENDER`, `RS-264`, `RS-272`, `RS-281`): I verified markup and source-level contrast expectations only; no renderer ran.
- **Security**: the ITSO's verdict at the `S1-48` blob is issued and withheld (`RD-347`); I neither reproduce nor judge it, and `RS-296`/`RS-297` are outside my gate.
- **Plants recorded by earlier steps** I did not re-run one by one; I re-derived two of the classes myself (§b rows 24-25) and took the rest from green suites. Where a row's plant is a self-plant, I say so (`RS-347`, `RS-T3`) rather than counting it as evidence.
- **Not all 22 import-error rows were run individually**; I verified the two causes (`ruamel`, `support`) and the 17/5 split by the table's own labels, plus the 42 + 6 rows in full.
- **The "eleven `RV-7` lines and six `RV-9` lines" site counts** (`note:417`, `register:1062`) depend on a site definition the documents do not enumerate in one place; I verified the ten sites the register names at `8577345` item by item (`:222`, `:281-282`, `:322`, `:323`, `:324`, `:360`, `CHANGELOG:116`, register `:857`, `:865`, `:885` — all hold there) but not the aggregate "eleven".

**State of the working tree after this verification:** unchanged. `git status --porcelain` empty; `HEAD` still `3771385b4ce69972019202e61d947ad5266a7295`; every scratch artefact of mine is under `/tmp`; nothing committed.

## 6. The ITSO's contribution, reproduced in full for the task-note owner

## itso — security review of the landing `dbe9226..3771385`, release `v2.5.0`, run `0f551bf6afd1`, phase `dev`

Addressed to the owner of `docs/tasks/orchestrator-gui-v2.5.0.md`. Read-only: the worktree was clean before and after (`git status --porcelain` empty at `3771385b4ce69972019202e61d947ad5266a7295`, before and after every probe); all scratch is under `/tmp` (`/tmp/itso5_posix_probe.py`, `/tmp/itso5_posix_mode.py`, `/tmp/itso5_posix_storemode.py`, `/tmp/itso5_old.txt`, `/tmp/itso5_new.txt`, seeded roots under `/tmp/itso5*`, which the Windows interpreter addresses as `C:\tmp\...`). No `spec/`, `old_spec/`, `agents/`, `orchestration/`, test or dependency byte was written; no store, database or credential was touched; no provider CLI was run.

### 1. Verdict

**Security verdict re-issued (restated, not re-made) and still WITHHELD, at the authority blob `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` / 4702 lines, `pins.verdict()` = `pinned`, `PINNED_COMMIT = 9d3c7fb`, measured at commit `3771385b4ce69972019202e61d947ad5266a7295` on branch `task/orchestrator-gui-v2.5.0`, 2026-12-09T04:39Z.** No verdict is **owed at a new blob**: the landing writes five files (its review note and four documents), **zero** paths under `orchestration/ spec/ old_spec/ agents/ tests/`, and the blob is byte-identical at `dbe9226`, `185aaec`, `3771385`, `HEAD` and on disk (`sha256sum old_spec/acpgen_and_monitor.spec`), so the verdict issued at `9d3c7fb` still describes this tree and I re-issue it in effect without re-making it. It is withheld for one **Critical** (`IS-25-01`, `pip==26.2.1` inside `CVE-2026-133949`) and one **High** (`IS-25-03`, the `nt` endpoint inside the workspace), with two **Medium** (`IS-25-02`, `IS-25-04`) and eight **Low** carried, and one source gap (`IS-25-09`: CISA KEV unreachable again, so KEV membership of the three CVEs is unverified). In `dev` the withheld verdict blocks neither this step nor the delivery (`agents/team_lead.md` rule 10, `agents/itso.md` §3); it would block in `prod`. **No security finding is attributable to this landing**: the secret scan of its 685 added lines is clean, no dependency moved, no clause set moved, and every control I re-measured either holds or fails in the way an already-recorded reservation owns. Two brief corrections and three observations are recorded in §4; none is a security defect.

### 2. What I ran (cwd the worktree; gate `.venv/Scripts/python.exe` = CPython 3.14.10, `os.name=nt`; census `/usr/bin/python3` = 3.11.16, reached through a script file — see "Missing evidence")

| # | Command | Output |
| --- | --- | --- |
| 1 | `git rev-parse HEAD`; `git status --porcelain` | `3771385b4ce…7295`; empty, before and after |
| 2 | `git diff --name-status dbe9226 3771385`; `git show --numstat --format="" 3771385`; same for `185aaec` | 5 files: `A docs/plans/run-0f551bf6afd1-review-4.md` (447, from `185aaec`), `M CHANGELOG.md` 15/0, `M docs/releases/v2.5.0.md` 22/1, `M docs/tasks/orchestrator-gui-v2.5.0.md` 48/11, `M docs/tasks/run-0f551bf6afd1-decisions.md` 66/4 (`185aaec` also adds 82 register lines). **No test byte** |
| 3 | `git diff --name-only dbe9226 3771385 -- spec/ old_spec/ agents/ orchestration/ tests/ \| wc -l` | `0` |
| 4 | `for c in dbe9226 185aaec 3771385 HEAD main; do git show $c:old_spec/acpgen_and_monitor.spec \| sha256sum; done`; `wc -l`; `sha256sum old_spec/…spec` | `2d27b805…f192` at all four commits, on disk and at `HEAD`; **4702** lines; `main` is `950124c7…` |
| 5 | `.venv/Scripts/python.exe -c "from orchestration import pins; pins.verdict(), pins.measure(), pins.PINNED_COMMIT, pins.AUTHORITY_LINE_COUNT"` | `pinned`, `{'sha256': '2d27b805…f192', 'lines': 4702}`, `9d3c7fb`, `4702` |
| 6 | `git diff --name-only dbe9226 3771385 -- '*requirements*' pyproject.toml setup.py setup.cfg uv.lock poetry.lock`; `git diff --name-status main...HEAD -- '*requirements*' pyproject.toml setup.py setup.cfg` | landing: **none**; run: `pyproject.toml` only (console scripts removed, `include = ["acpgen*"]`) |
| 7 | `git rev-parse HEAD:requirements.lock HEAD:requirements.txt HEAD:requirements-db.lock` | `0891928b…`, `4473c17f…`, `cceed6d8…` — the lock is the `main` lock |
| 8 | `grep -oE "^[A-Za-z0-9._-]+==[^ \\\\]+" requirements.lock requirements-db.lock` | lock: `pip==26.2.1`, `pytest==9.2.0`, `ruamel.yaml==0.19.1`, `packaging==26.4`, `Pygments==2.21.0`, `pluggy==1.7.0`, `iniconfig==2.3.1`, `colorama==0.4.6`; db closure: `oracledb==4.0.2`, `cryptography==51.0.1`, `cffi==2.1.1`, `pycparser==3.12`, `typing_extensions==4.16.0` |
| 9 | `.venv/Scripts/python.exe -m pip list`; `importlib.metadata.version(…)` | `acpgen 2.5.0 (editable)`, `pip 26.2.1`, `setuptools 84.2.1`, `ruamel.yaml 0.19.1`, `pytest 9.2.0`, `pluggy 1.7.0`, `packaging 26.4`, `Pygments 2.21.0`, `iniconfig 2.3.1`, `colorama 0.4.6`; `certifi`/`oracledb`/`wheel` **absent** |
| 10 | `.venv/Lib/site-packages/pip/_vendor/vendor.txt` + `_vendor/certifi/cacert.pem` | pip vendors `certifi==2026.6.17`; **8** `eMudhra` / **12** `emSign` occurrences, 118 certificates; the four names are `emSign ECC Root CA - C3/G3`, `emSign Root CA - C1/G1` |
| 11 | `.venv/Scripts/python.exe` in-process server, `build_server(root, 0, allow_degraded=True, start_service=False)`: `GET /`, `GET /nope`, `PUT /`, `DELETE /api/runs`, `PATCH /api/flows`, `POST /app.css`, 6 × `POST` mutating rows with own `Origin`, 1 with `http://evil.example` | `200`; `404`; `405 Allow=HEAD, GET`; `405 Allow=HEAD, GET`; `405 Allow=POST`; `405 Allow=HEAD, GET`; six rows `foreign→403`, `own→503`; five security headers and `Content-Security-Policy == server.CSP_LITERAL` **True** on 200/403/404/405/503; **no `Server` header**; body `{"error": "The console state is unavailable."}` |
| 12 | same server, stderr captured | one `Error: the host-side write service is unavailable.` per mutating request (7 of 7), `0` `File "` markers, no `/tmp` or `C:\tmp` path |
| 13 | planted synthetic key `sk-itso5QX7WZ3K1M8VD4T2NB6PR9` (mine, never in the suite) written **through** `TranscriptWriter.capture` into the `plan` attempt of a seeded root, and a second copy written **raw into the JSONL file** by me; then 12 routes served | key / suffix-8 `T2NB6PR9` / suffix-4 `6PR9` absent from every body, the transcript file, the store bytes and stderr; `***REDACTED***` present twice on both the step page and `?raw=1`; benign marker `benignmarkerITSO5` **present** on the page and in the raw view (non-vacuity control) — masking holds at **write** time and at **read** time |
| 14 | provider-usage sidecar carrying the key in a non-secret field, then `GET /providers`, `/api/providers` | `200`; key, suffix and marker absent — the reading surfaces its four fields and no unknown key |
| 15 | `git diff dbe9226 3771385 \| grep -nE "^\+.*(sk-…\|ghp_…\|github_pat_\|AKIA…\|BEGIN … PRIVATE KEY\|xox[baprs]-\|eyJ…\|api_key=…\|password=…)"` | **no match** in 685 added lines; `***`/`***REDACTED***`: 0; long-blob hits are commit SHAs and the authority sha256 only |
| 16 | `git ls-files \| grep -iE "(api[_-]?key\|secret\|token\|credential\|\.pem$\|\.p12$\|id_rsa\|\.env$)"` | **no tracked path** carries a key name |
| 17 | `git grep -l "/mnt/c/"` at `HEAD` vs `dbe9226` | **42** vs **41** files; the one added is this landing's own `docs/plans/run-0f551bf6afd1-review-4.md` (nothing removed) |
| 18 | `python3`: `bridge.peer_refusal(Foreign uid 12345 / own uid / raising peer / bare object / socketpair)` | `'The request came from another user.'` / `None` / **`None`** / **`None`** / `None`; gate interpreter (`nt`): all `None`, `SO_PEERCRED` **False**, `getuid` **False**; `grep -rn peer_refusal tests/*.py` → **0** |
| 19 | `python3`: `bridge.runtime_root()`, `endpoint(root)`, `prepare_endpoint_directory(root)`, `stat` of the directory | `/run/user/1000`; `/run/user/1000/acpgen-orchestrator/538e2557c1098f13.sock`, **outside** the workspace; `None`; directory mode **`0o700`** |
| 20 | gate interpreter: `runtime_root()`, `endpoint(root)`, `prepare_endpoint_directory(root)` | `None`; `<root>\service.sock`, **inside** the workspace; `None` (no mode measured); `family_available()` **False** |
| 21 | `state.validate_choice()` over `a;b`, `$(id)`, `a b`, `-x`, `../m`, `a/b`, `a:b`, `a\b`, `model:tag`, `user@host`, `a+b` | the first five **refused** (`WorkflowError`); **`a/b` → `'a/b'`**, **`a:b` → `'a:b'`**, `model:tag`, `user@host`, `a+b` accepted; `CHOICE_PATTERN = ^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$` |
| 22 | `python3`: `views_json.plan_text(workspace, run_id)` with `docs/plans/run-<id>-plan.md` a symlink to a file outside the workspace | **reads it** (`OUTSIDE-THE-WORKSPACE-CONTENT`, 29 bytes); in-workspace control renders; `../outside` and `../../etc/passwd` → `''` |
| 23 | `bridge.handle(root, …)` socket-free: no `confirm`; unknown action; confirmed action on an absent root; `spawn` counter and a before/after census of the parent | `{'code':'declined', …}` twice, **0 spawns**; `{'code':'bad_request','reason':'Unknown action.'}` for `"../../etc"`; `{'code':'no_state', …}` twice, **0 spawns**, parent directory still empty, the root **not created** |
| 24 | `bridge.model_action(root, {"model":"../m;x","verb":"measure"})` with `loopback_json` stubbed | `ok`; the value lands as a **JSON key** in `<root>/ollama/models.json`; no file outside the root; sidecar mode `0o666` on `nt`, **`0o600`** on `python3` |
| 25 | `python3`: `state.Store(root)` on a fresh root, `create(...)` | root **`0o700`**, `state.sqlite3` **`0o600`** |
| 26 | route table vs the amended clause: `POST` rows, their targets, `contracts.MUTATING_ACTIONS`, non-POST rows | 6 `POST` rows with targets `mutate:control/rotate/launch/usage/provider/model`; set equality with `contracts.MUTATING_ACTIONS` **True**; 25 non-`POST` rows, **none** carrying `POST`; `bridge.ACTIONS` = the same six |
| 27 | `grep -rn "\.audit(" orchestration/*.py orchestration/web/*.py`; `grep -rn peer_refusal orchestration/bridge.py` | **1** call site, `bridge.py:602`; `peer_refusal` defined `:363`, called `:1314` and `:1391` — before `serve_connected`, structure right, control absent |
| 28 | `./.venv/Scripts/python.exe -m unittest tests.test_web_security tests.test_orchestration_redaction tests.test_web_hygiene` | `Ran 139`, `OK` (55 / 42 / 42); `test_web_service` 74, `test_web_runtime` 23, `test_web_usage` 45 not re-run here |
| 29 | AST census of `def test_`, `contracts.SUITE_FLOOR`, `tests.test_v250_floor.FLOOR` | **1959 over 70 modules** = `1959` = `1959`, three readings equal — the landing lowered no floor |
| 30 | `date -u` at each consultation batch | `2026-12-09T04:36:44Z`, `04:36:56Z`, `04:37:20Z`, `04:37:25Z`, `04:37:37Z`, `04:37:42Z` (tables in §3) |

### 3. Systematic vulnerability-intelligence consultation (`agents/itso.md` §1), 2026-12-09

Scope carried from the pinned closure (`requirements.lock`, `requirements-db.lock`, the editable project) and the verdict interpreter (CPython 3.14.10 / 3.11.16, `sqlite3 3.50.4`).

| Source | URL / feed | Attempt (UTC) | Reading |
| --- | --- | --- | --- |
| NVD | `services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-133949` | `04:36:44Z` (NVD stamp `04:36:52Z`) | **Reached.** CVSS 4.0 **9.3 CRITICAL**, `Awaiting Analysis`, published 2026-11-20, affected `pip < 26.2.2` |
| NVD | `…cveId=CVE-2026-145817` | `04:36:44Z` (`04:36:48Z`) | **Reached.** **5.7** CVSS4 / **4.7** CVSS3, MEDIUM, affected `setuptools ≤ 84.2.1` |
| NVD | `…cveId=CVE-2026-115557` | `04:36:44Z` (`04:36:49Z`) | **Reached.** **9.4 CRITICAL**; affected `0–<3.11.18`, `3.12.0–<3.12.16`, `3.13.0–<3.13.18`, **`3.14.0–<3.14.10`**, `3.15.0–<3.15.2` → the gate interpreter **3.14.10 is the fixed release**, the census **3.11.16 is in range** |
| OSV | `api.osv.dev/v1/vulns/CVE-2026-133949` | `04:36:44Z` | **Reached.** `fixed 26.2.2`; "not vulnerable when using a Python version that rejects the compromised certificates" |
| OSV | `api.osv.dev/v1/vulns/CVE-2026-145817` | `04:36:44Z` | **Reached.** `last_affected 84.2.1` |
| GitHub advisories | `api.github.com/advisories?cve_id=CVE-2026-133949` | `04:36:44Z` | **Reached.** `GHSA-jg88-vh4g-v698`, severity **critical** |
| GitHub advisories | `…cve_id=CVE-2026-145817` | refuted at `04:36:56Z`, **reached** at `04:37:37Z` | `GHSA-c283-v27w-33x5` — the limb that was refused in the previous three reviews answers here |
| GitHub advisories | `…cve_id=CVE-2026-115557` | `04:36:56Z` | `GHSA-x547-2835-q547`, severity **critical** |
| EPSS | `api.first.org/data/v1/epss?cve=CVE-2026-133949` | `04:36:44Z` | **Reached.** `0.00581`, percentile `0.49289`, date `2026-12-08` |
| EPSS | `api.first.org/data/v1/epss?cve=CVE-2026-145817` | `04:37:20Z` | **Reached.** `0.00215`, percentile `0.12589`, date `2026-12-08` |
| **CISA KEV** | `cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json` | `04:36:44Z` | **NOT REACHED** — "the site does not allow automated access" (304-byte refusal). No mirror, archive, cache or proxy used, on the connector's own instruction. **KEV membership of the three CVEs is unverified at this commit** (`IS-25-09`, `RS-359`) |
| **CISA KEV** | `cisa.gov/known-exploited-vulnerabilities-catalog` | `04:36:44Z` | **NOT REACHED**, same refusal |
| Vendor (PSF) | `python.org/news/security/` | `04:36:44Z` | **NOT REACHED** → new reservation `RS-367` |
| Vendor (PSF, as CNA) | `cveawg.mitre.org/api/cve/CVE-2026-115557`, `…/CVE-2026-133949` | `04:36:56Z` | **Reached.** `state PUBLISHED`, `assignerShortName PSF`, affected versions as NVD reports them |
| Vendor (Oracle) | `oracle.com/security-alerts/cspunov2026verbose.html` | `04:37:37Z` | **Reached**, truncated at 32 793 chars; carries the Oracle Database Server matrix; **no `oracledb` mention**; the db closure is hash-pinned and not installed here |
| NVD keyword sweep | `…?keywordSearch=<name>` for the nine pinned names | `04:37:25Z` | `ruamel.yaml` 1 · `pytest` 8 · `packaging` 80 · `pygments` 6 · `pluggy` 2 · `iniconfig` 0 · `colorama` 0 · **`oracledb` 0** · `cryptography` 186 (generic-name noise) |
| NVD follow-up | `CVE-2026-27584`, `-46700`, `-5271`, `-74890`, `-27614` | `04:37:30Z` | All **out of scope**: the affected products are `actualbudget`, `pymanager`, `openssl_encrypt`, `bugsink`. The installed `pluggy 1.7.0`/`pytest 9.2.0` ranges are not among them |
| NVD KEV mirror field | the three CVE records | `04:37:42Z` | no `cisaExploitAdd` and no "Known Exploited" phrase in any readable prefix — **corroboration only, not a consultation** |

**Dependency audit — the landing moved no dependency, and no drift exists.** Declared ⟷ resolved: `ruamel.yaml >=0.18,<0.20` → locked `0.19.1`, installed `0.19.1`; `pytest >=8,<10` → `9.2.0` / `9.2.0`; `setuptools >=84.1.0` (build backend) → **in no lock**, installed `84.2.1` (`IS-25-02`); `pip` not declared → locked `26.2.1`, installed `26.2.1` (`IS-25-01`); transitive `colorama 0.4.6`, `iniconfig 2.3.1`, `packaging 26.4`, `pluggy 1.7.0`, `Pygments 2.21.0` — locked and installed, **no drift anywhere**; the db closure (`oracledb 4.0.2`, `cryptography 51.0.1`, `cffi 2.1.1`, `pycparser 3.12`, `typing_extensions 4.16.0`) is hash-pinned and **not installed on this host**; the delivered console adds **no** dependency (std-lib `http.client`/`http.server` only).

### 4. Findings, re-issued at `3771385` (severities per `agents/itso.md` §3; in `dev` each is a reservation and blocks nothing)

#### `IS-25-01` — **Critical** — `pip 26.2.1` sits inside `CVE-2026-133949` (open)
Evidence: `requirements.lock` blob `0891928b…` is the `main` blob and pins `pip==26.2.1`; installed `26.2.1`; NVD `9.3 CRITICAL`, `affected < 26.2.2`; OSV `fixed 26.2.2`; `GHSA-jg88-vh4g-v698` critical; EPSS `0.00581`. The wheel vendors the compromised trust store **measured at this commit**: `pip/_vendor/certifi/cacert.pem` carries 8 `eMudhra` / 12 `emSign` occurrences over 118 certificates. Mitigation limb measured, not assumed: `CVE-2026-115557`'s affected range is `3.14.0 < 3.14.10`, so the **gate** interpreter rejects the certificates and pip is not exploitable there, while the **census** `3.11.16 < 3.11.18` is in range and is not mitigated — and the lock is installed into whichever interpreter the operator uses. Fix: regenerate the lock at `pip ≥ 26.2.2` and re-run the gate at the new lock. Owner: developer.

#### `IS-25-02` — **Medium** — `setuptools 84.2.1` inside `CVE-2026-145817`, no fixed release (open, non-exploitable with evidence)
NVD 5.7 CVSS4 / 4.7 CVSS3, `affected ≤ 84.2.1`, `GHSA-c283-v27w-33x5`, EPSS `0.00215`; `84.2.1` is in **no** lock. Reachability measured here: `MANIFEST.in` **absent**, no `exclude_package_data`/`include_package_data` in `pyproject.toml`/`setup.cfg`, **0** non-ASCII and **0** NFD names among tracked files — the normalisation path is unreachable in this tree, which is §3's "Medium unless proven non-exploitable" discharge. No fixed release exists, so a **time-bound risk acceptance** is the only closure; it is not mine to sign.

#### `IS-25-03` — **High** — the `nt` endpoint falls inside the workspace, with no mode and no peer identity (open)
Measured at `3771385` on the verdict interpreter: `runtime_root() → None`, `endpoint(root) → <root>\service.sock` (**inside** the workspace), `prepare_endpoint_directory → None` (no mode measured), `SO_PEERCRED`/`getuid` absent, `family_available()` **False** (latent: every mutating route answered `503`). POSIX control in the same tree: `/run/user/1000/acpgen-orchestrator/<digest>.sock`, **outside** the workspace, directory **`0o700`**. Owner: developer + architect.

#### `IS-25-04` — **Medium** — `peer_refusal()` fails open, and no row drives it (open)
POSIX: a **foreign uid is refused** (`'The request came from another user.'`), the operator's own admitted, but a peer whose credential query **raises** and a bare object both answer `None` → **admitted**; `socketpair` skips. `nt`: every path answers `None`. `grep -rn peer_refusal tests/*.py` → **0**, so `R-A-58`'s foreign-user limb has no red-capable control. Owners: developer + tester.

#### `IS-25-05` — **Low** — bind-before-listen collision window (unchanged; `bridge.py` byte-identical in this landing)

#### `IS-25-06` — **Low** — five of six mutating classes write no `audit` row (unchanged, re-measured)
`grep -rn "\.audit(" orchestration/*.py orchestration/web/*.py` → **one** site, `bridge.py:602` (the `control` action). Owners: developer + spec_specialist (`R-A-63` not yet in force).

#### `IS-25-07` — **Low** — the model action validates its name as non-empty only (re-measured, contained)
`bridge.model_action` accepts `'../m;x'`; measured: the value reaches the sidecar **as a JSON key** (`{"models": {"../m;x": …}}`), creates **no** file outside the root and no traversal. Not exploitable as delivered; the guard is a naming rule, not a path rule.

#### `IS-25-08` — **Low** — the `confirm: true` gesture is not a credential (measured again: one gate at `bridge.py:542`, no service token on the wire)

#### `IS-25-09` — **Medium (evidence gap)** — CISA KEV unreachable at this consultation; membership of the three CVEs **unverified** (open)
`04:36:44Z` both endpoints refused; the GHSA limb that was refused in the previous reviews **closes here** (`04:37:37Z`), and the OSV limb is answered; the NVD mirror fields are absent, which is corroboration, not a consultation. An unconsulted source is not a clean source.

#### `IS-25-10` — **Low** — the census-table control reads only the 42 `N OK` rows (carried from the third review; not re-measured, `RS-357` owns it)

#### `IS-25-11` — **Low** — a choice value carrying a path separator is accepted, against `R-A-60`'s body (re-measured)
`state.validate_choice('a/b') → 'a/b'` and `'a:b' → 'a:b'`, while the body at this blob says "a shell metacharacter, a whitespace, a leading `-` **or a path separator** is rejected before any process starts" and the *Check* enumerates only `a;b`, `$(id)`, `a b`, `-x`, `../m` — all five refused. Rule/code mismatch plus one unguarded class; no injection demonstrated (the value reaches an argv element (no shell), store columns and escaped page text). Pinned wording handed over below; owner: developer + spec_specialist.

#### `IS-25-12` (= `RS-305`) — **Low** — `views_json.plan_text` follows a symlinked plan file out of the workspace (reproduced again)
On `python3` at `3771385` the function returned the outside file byte for byte; `../outside` and `../../etc/passwd` are refused; the in-workspace control renders. Requires write access to `docs/plans/` (the operator's own trust domain), the route is loopback with `Host`/`Origin` checks and key material is masked on read. The fix pattern already exists in the tree (`transcripts.transcript_path:446-449` resolves and contains). Owner: developer.

#### Observations (recorded, not raised as findings)
- **`O-1`** — this landing is the **only** thing that raises the tracked host-path count in this run: 41 files at `dbe9226` → **42** at `HEAD`, the addition being `docs/plans/run-0f551bf6afd1-review-4.md` (a review record that quotes the workspace root as evidence). `L7` governs messages, and the console's messages are clean (row 12). Nothing to fix; the release document's "reduces tracked host paths" claim should be stated as dated to `dbe9226`.
- **`O-2`** — my brief describes `3771385` as "four document corrections **plus tests**". The tree disagrees: the commit writes four documents, `+151/−16`, **no test byte**, the AST census stays **1959**, and `SUITE_FLOOR`/`FLOOR` are `1959`. The note's own "no test row added, the floor stays at 1959" is the accurate statement.
- **`O-3`** — the amended `R-OG-10.6` *Check* says "the route table's mutating entries equal **the constant the tier enumerates**". The tier holds no such constant; the enumeration is the six `mutate:*` targets and the independent literal lives in `tests/support/contracts.py` (`MUTATING_ACTIONS`). The equality measures **True**; the wording is the gap (`RS-301` class), with no security effect.

### 5. Pinned rule wording owed to the `spec_specialist` (`agents/itso.md` §6)

These are what would block in `prod`; none may be folded inside this run without a fourth authority write, which would void the verdict at the current blob (`RD-333`).

1. **`R-A-58` (amended), for `IS-25-04`:** "The service SHALL compare each accepted connection's peer user id with its own before it reads a request, **and a peer whose user id cannot be read SHALL be refused, not admitted**: a credential query that raises, an object that exposes no credential API and a socket family that carries no peer identity SHALL each answer the same refusal, and the refusal SHALL be recorded with that reason. *Check:* a row drives a foreign, a raising, a bare and a `socketpair` peer; the raising and the bare peer are refused by the shipped line, and removing the fail-closed branch reddens that row."
2. **`R-A-43` (amended), for `IS-25-03`:** "On a host that carries no `AF_UNIX` family or no runtime root, the service SHALL **refuse to serve mutations** rather than fall back to an endpoint inside the workspace; a fallback endpoint that exists SHALL be owner-only and SHALL NOT be reachable by another user. *Check:* `family_available()` false or `runtime_root()` `None` answers the named refusal to every mutating request, and the endpoint path is never a descendant of the console root."
3. **`R-A-60` reconciliation, for `IS-25-11`:** either the *Check* enumerates a path separator — "`a/b` and `a:b` are refused before any child starts" — **or** the body names the accepted set ("letters, digits, dot, dash, underscore, slash, colon, at sign and plus, no `..`"). The body and its Check SHALL NOT disagree about a value class.

### 6. What reproduced as claimed

| Claim (plan / note / release record / register) | My reading at `3771385` |
| --- | --- |
| authority blob `2d27b805…f192` / 4702, pin `9d3c7fb`, `pins.verdict()` = `pinned`; "the blob did not move this landing" | rows 4–5: identical at `dbe9226`, `185aaec`, `3771385`, `HEAD` and on disk; `pinned` |
| "no product code changed", "no test row added, the floor stays at 1959" | rows 2, 3, 29: five documentation paths, `0` under `orchestration/ tests/ spec/ old_spec/ agents/`; census = floor = `1959`; three readings equal |
| "the landing moved no dependency" | rows 6–9: no manifest touched, lock blob unchanged, installed versions equal to locked pins, **no drift** |
| `R-A-50`/`R-A-51`: five headers, one CSP literal, no `Server` banner on every status | row 11: five headers and `CSP == CSP_LITERAL` on `200/403/404/405/503`; no `Server` header anywhere |
| `R-OG-8.5`: foreign `Origin` → `403` with the positive control served | row 11: `403` on all six mutating rows; the same request with the bound origin is served (`503` for the absent service, `Allow` sets on `405`) |
| amended `R-OG-10.6`: the mutating set is the enumerated six, each a `POST`; other methods `405` with `Allow` | rows 11, 26: six `POST` rows, targets equal to `contracts.MUTATING_ACTIONS`, 25 read rows none of which carries `POST`, `Allow=HEAD, GET` / `Allow=POST` |
| `R-OG-8.6`: service absent → every mutating row `503` with one sanitised `Error: ` line and no path | row 12: 7 of 7 `Error: the host-side write service is unavailable.`, `0` tracebacks, no path |
| `R-OG-8.7` / `R-A-45`: no key or four-character suffix on any surface | row 13: absent from 12 served bodies, the transcript bytes, the store bytes and stderr, with the benign marker present; `***REDACTED***` in both views — and the raw-planted line is masked **on read** too |
| `R-A-58`: one confirmed gesture, unconfirmed acts declined, no connection, no byte created | row 23: `declined` twice with **0 spawns**, `no_state` before the store is opened, parent directory empty, root not created |
| `R-A-58`: peer compared before a request is read | row 27: `peer_refusal` called at `:1314`/`:1391` before `serve_connected` — **structure right, control absent** (`IS-25-04`) |
| `R-A-43`/`RD-271`: endpoint directory `0700`, outside the workspace, one root one endpoint | rows 19–20: POSIX `/run/user/1000/acpgen-orchestrator/<digest>.sock`, `0o700`, outside; `nt` fallback inside the root (`IS-25-03`) |
| `RD-273`: reading at `<root>/usage/<provider>.json`, `0600` | row 24: **`0o600`** on `python3`; `0o666` on `nt`, which reports no POSIX bits (`RS-368`) |
| `R-OG-9.1`/`R-A-43` store modes | row 25: `Store` creates the root **`0o700`** and `state.sqlite3` **`0o600`** under POSIX |
| `R-A-60`'s five forbidden values refused before a spawn | row 21: all five refused; `a/b`/`a:b` accepted (`IS-25-11`) |
| `R-A-60`: a chosen model that is unavailable fails by name, no fallback | code path read; the failure row is `test_orchestration_choices`' (not re-run here) |
| `RS-305` recorded as "reproducible" in the previous review | row 22: **reproduced again** at this commit |
| the landing's own figures (blob row, floor row, "no product byte") | every one of them matches what I measured; the four `RV-10`…`RV-13` corrections sit in documents I read and did not find a security claim among |
| landing secret scan | row 15–16: 685 added lines, no credential, token, key or suffix shape, no tracked key-name path |

### 7. Reservations I open or change (owner, reopen condition)

| Id | Statement | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-296` / `IS-25-01` **Critical** | **re-issued with refreshed evidence** (`NVD`/`OSV`/`GHSA`/EPSS at `04:36–04:37Z`): lock byte-identical to `main`, `pip==26.2.1` installed, trust store measured | developer | the lock is regenerated at `pip ≥ 26.2.2` and the gate re-run at the new lock |
| `RS-297` / `IS-25-03` **High** | **re-measured at `3771385`**: `nt` endpoint inside the workspace, no mode, no peer identity; POSIX control outside, `0700` | developer + architect | a real `AF_UNIX` peer on `nt` runs the endpoint and peer rows, **or** the `nt` surface refuses mutations (`R-A-43` wording in §5) |
| `RS-328` / `IS-25-04` **Medium** | **re-measured**: a raising and a bare peer are admitted on POSIX; a foreign uid is refused; **0** test references | developer + tester | a row drives a foreign, a broken and a bare peer and the fail-open branch reddens when removed (`R-A-58` wording in §5) |
| `RS-359` / `IS-25-09` **Medium (evidence)** | **stands, narrowed again**: the KEV feed and catalogue refused at `04:36:44Z`; OSV **and** GHSA answered this round, so only the KEV limb is open | itso (feeds) + primary thread | the KEV feed answers at a reviewed commit and the three CVEs are looked up in it, **or** an equivalent first-party source is authorised |
| `RS-307` / `RS-353` (GHSA) | **closes**: `api.github.com/advisories` answered for `CVE-2026-145817` at `04:37:37Z` (`GHSA-c283-v27w-33x5`) and for the other two at `04:36:56Z`, after a single transient refusal at `04:36:56Z` | itso | — |
| `RS-365` / `IS-25-11` | **unchanged, re-measured** (`a/b`, `a:b` accepted; the five Check values refused) | developer | `a/b` and `a:b` are refused by a red-capable row, **or** `R-A-60`'s body/Check are reconciled at the next write |
| `RS-305` / `IS-25-12` | **reproduced again** on the POSIX interpreter; the defect and its fix pattern are unchanged | developer | `plan_text` resolves and contains as `transcripts.transcript_path` does, with a plant |
| `RS-367` (**new**) | the PSF vendor bulletin `python.org/news/security/` refused the tool at `04:36:44Z`, so the vendor limb is met only through PSF's CNA records at `cveawg.mitre.org`; a CNA record is first-party for the assigner but is not the vendor's advisory page | itso (feeds) | the PSF advisory page or its feed answers at a reviewed commit, with URL and timestamp |
| `RS-368` (**new**) | `RD-273`'s `0600` and the store's `0700`/`0600` are unmeasurable on the **verdict** interpreter: the mode is `0o666` there and `nt` reports no POSIX bits, while the same writes read `0o600` on `python3`. The claim is measured on the census interpreter only | developer + tester | a mode reading exists on the verdict interpreter's file system (an ACL report, or a host that reports modes) |
| `RS-362`, `RS-363`, `RS-357`, `RS-360`, `RS-364`, `RS-366`, `RS-301`, `RS-336`, `RS-337`, `RS-338`, `RS-348`, `RS-347`, `RS-349`, `RS-262`…`RS-277`, `RS-281`, `RS-295`, `RS-303`, `RS-313`, `RS-319`, `RS-330`, `RS-333`, `RS-346`, `RS-285`, `RS-299`, `RS-141`, `RS-315`, `RS-259`, `RS-260`, `RS-261`, `RS-265`, `RS-266` | carried unchanged: this landing writes no product, `spec/`, `old_spec/`, `agents/`, test or dependency byte and moves no blob, so nothing of theirs was re-measured. `RS-315` is firmer: `CVE-2026-115557`'s range confirms 3.14.10 as the fixed release and 3.14.11 is newer still | as each names | each row's own condition |

### 8. Missing evidence

- **CISA KEV.** Refused at `04:36:44Z`; no mirror, archive, cache or proxy was attempted, by the connector's instruction and by policy. I make **no** "no KEV entry in scope" claim for `CVE-2026-133949`, `-145817` or `-115557`. The NVD records carry no `cisaExploitAdd` field, which is corroboration and not a consultation.
- **The PSF vendor bulletin** (`python.org/news/security/`) refused at `04:36:44Z`; `RS-367`.
- **The second uid.** `R-A-58`'s foreign-user limb is measured against a synthetic peer object, not a real second account: creating one needs host privileges I do not have. On POSIX the `SO_PEERCRED` branch is taken first, so a duck-typed `getpeereid` test would be green vacuously.
- **A real write service.** `AF_UNIX` is absent from the verdict interpreter, so no mutating route could be exercised end to end: the six rows answered `503`, the gesture, the peer comparison and the socket mode (`0600`) are unmeasured as delivered. The socket **mode** in particular is inferred from the directory mode (`0o700`, measured) and the code, not from a bound socket.
- **The 3.11.16 census.** `/usr/bin/python3` and `python3` are refused as **standalone** commands by this session's policy ("not allowed as a standalone command") and my heredoc form was refused with them; `-c` and a script file under `/tmp` were allowed, so I ran the POSIX control probes above but **did not** re-measure the 70 per-module census rows, the four families or the six failure rows. `BLK-GATE-CENSUS` stands with `RS-271`.
- **`BLK-` limbs I did not measure**: painted contrast and the focus ring in ten themes, the opened window and the appended record (`BLK-WEB-RENDER`, `RS-264`/`RS-272`/`RS-281`); the five end-to-end actions and the mount limb (`BLK-AF-UNIX`, `RS-276`/`RS-277`); a live provider CLI (`BLK-PROVIDER-CLI`, `RS-265`/`RS-278`); an Ollama pull (`BLK-OLLAMA-PULL`, `RS-266`); the POSIX mode limbs on the workspace (`BLK-POSIX-MODE`, `RS-262`, now `RS-368`).
- **`pip` exploitability is not functionally demonstrated.** I measured the pin, the lock's identity with `main`, the vendored trust store and the advisory ranges; I did not drive a TLS handshake against a certificate under a compromised root.
- **Not re-run here**: the full `discover` gate (the landing changes no product or test byte, and the three security-relevant modules I did run are green), the twelve increment suites, and the carrier rows of the note and the release record (tester's fit, not mine).
- **`R-OG-8.7`'s `.gitignore` limb** (`git check-ignore` on a key file): `RS-261` records it unsatisfiable as worded; I verified the measurable halves only (no key or suffix in the tree, no tracked key name).

### 9. Handover

- **Task-note owner** (`docs/tasks/orchestrator-gui-v2.5.0.md`): record this review's re-issued verdict at `3771385`, the blob `2d27b805…f192` / 4702 / `pinned` and that nothing was owed at a new blob; carry `IS-25-01`…`IS-25-12` with their severities, `RS-367` and `RS-368`, and close the GHSA limb (`RS-307`/`RS-353`). The two brief corrections are `O-1` and `O-2`.
- **Spec specialist** (next authority write, under the blob-pin procedure): `R-A-58` fail-closed peer text, `R-A-43` `nt` refusal text, `R-A-60` body/Check reconciliation (§5), plus the carried `RS-141`, `RS-301`, `RS-285`, `RS-345`, `RS-299`.
- **Developer**: the lock at `pip ≥ 26.2.2` (`IS-25-01`), the `setuptools` position (`IS-25-02`, no fixed release — acceptance must come from the primary thread, time-bound), the `peer_refusal` fail-closed branch with its row (`IS-25-04`), the `nt` endpoint (`IS-25-03`), `views_json.plan_text` containment (`IS-25-12`), `CHOICE_PATTERN` or the clause (`IS-25-11`).
- **Tester and ITSO**: re-review the corrected commit on `task/orchestrator-gui-v2.5.0`. The blob is `2d27b805…f192` / 4702 and the ITSO verdict is issued and withheld at it, so nothing re-issues unless a correction writes `spec/` or `old_spec/` — at which point the verdict **must** be re-issued at the new blob before the next landing.

This review authorises no push, no merge, no tag, no `spec/` write and no change to the authority; no question is put to the operator, because in `dev` a withheld verdict, an open reservation and an advisory block neither a step nor the delivery (`agents/team_lead.md` rule 10). No secret is recorded here, and none is committed.

## 7. Increment verdicts at `3771385`

| Increment | Verdict | Carried as |
| --- | --- | --- |
| `P0` | accepted (`RD-314`), unchanged | — |
| `I1` | accepted with reservations (`RD-327`), unchanged | `RS-276`, `RS-277`, `RS-313` |
| `I2a` | accepted (`RD-352`), unchanged | `RS-330` |
| `I2b` | accepted with reservations (`RD-381`), unchanged | `RS-333`, `RS-336`, `RS-337` |
| `I3` | accepted with reservations (`RD-328`), unchanged | `RS-281` |
| `I4a` | accepted with reservations (`RD-345`), unchanged | `RS-295`, `RS-303`, `RS-319` |
| `I4b` | accepted (`RD-345`), unchanged | — |
| `I5` | accepted with reservations (`RD-382`), unchanged | `RS-335`, `RS-338`, `RS-348` |
| `I6` | accepted with reservations (`RD-356`), unchanged | `RS-336`, `RS-337` |
| `I7` | **not accepted** (`RV-14`, returned low and blocking by class); `RV-10`…`RV-13` close | `RS-369`, `RS-370`, `RS-371`, `RS-366`, `RS-362`, `RS-301` |

## 8. Reservations opened or carried by this step

| Id | Statement | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-369` | "the twelve increment suites" has no declared membership: register `:1190` lists `23 / 5 / 45 / 34 / 63 / 32 / 17 / 7 / 12 / 14 / 39 / 21` (the fourth review's twelve) and the note `:442` with the release record `:89` list `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 / 74 / 52 / 31` (the plan's), so one name carries two sets even though every value is true of its module (the tester's `RS-T1`) | note owner + register owner | one constant lists the twelve and all three documents read it, **or** each document names its twelve modules |
| `RS-370` | no row reads a census row's `skipped=` limb: the table states `test_v250_floor` as `3 OK` where the 3.11.16 reading is `OK (skipped=1)`, and `CensusTableFigureTests` matches `N OK` only, so a reading with a skip and one without are indistinguishable (the tester's `RS-T5`, `TST-2`) | tester | the row parses a `skipped=N` limb, **or** the table states a reading only in the form its own convention records |
| `RS-371` | a document's pointer at **its own** line is read by no row, and one has drifted: `register:1181` and `:1223` cite `note:411` for the `RS-361` row, which `3771385` moved to `:417` (the tester's `RS-T4`); `CitationAnchorTests` resolves `module.py:NN` only (`RS-363`) | note owner + register owner | a row resolves a document's own `note:NN` pointer, **or** such pointers are replaced by the row's heading |
| `RS-367` | the PSF vendor bulletin `python.org/news/security/` refused the tool at `04:36:44Z`; the vendor limb is met only through PSF's CNA records at `cveawg.mitre.org`, which is first-party for the assigner but is not the advisory page | itso (feeds) | the PSF advisory page or its feed answers at a reviewed commit, with URL and timestamp |
| `RS-368` | `RD-273`'s `0600` and the store's `0700`/`0600` are unmeasurable on the verdict interpreter (`0o666` there, and `nt` reports no POSIX bits) while the same writes read `0o600` under POSIX: the mode claim is measured on the census interpreter only | developer + tester | a mode reading exists on the verdict interpreter's file system (an ACL report, or a host that reports modes) |
| `RS-364` (**extended**) | unchanged in substance, now with the tester's one-site plant: `FloorCitationTests` stays green when **one** current-tense site is reverted to `RV-6`'s stale form, and reddens only when every site is | tester + note owner | a row asserts the declaration quote **per site**, **or** no document carries a line citation for `tests/test_v250_floor.py` in a current-tense sentence, **and** one anchor is resolved to the content it must name |
| `RS-347` (**extended**) | the two `…_reddens_…` rows added at `dbe9226` plant a string inside the module they live in; the evidence that the **shipped** rows redden is the tester's and this review's external plants | tester | a plant is claimed as a plant of the shipped row without reverting the shipped line at a reviewed SHA |
| `RS-366` | unchanged and now the reason `RV-14` travelled: every figure and every sentence this release has returned in five rounds lived in prose, and no row reads one — including the four corrections of this landing | tester + note owner | one row reads each prose figure a landing states, **or** the documents stop stating a figure outside a table a row parses |
| `RS-307` / `RS-353` | **close**: `api.github.com/advisories` answered for all three CVEs this round, so the GHSA limb is no longer an unconsulted source | itso | — |
| `RS-296`, `RS-297`, `RS-328`, `RS-359`, `RS-365`, `RS-305`, `RS-285`, `RS-345`, `RS-299`, `RS-141`, `RS-301`, `RS-315`, `RS-259`…`RS-267`, `RS-276`, `RS-277`, `RS-281`, `RS-295`, `RS-303`, `RS-313`, `RS-319`, `RS-330`, `RS-333`, `RS-336`, `RS-337`, `RS-338`, `RS-348`, `RS-349`, `RS-357`, `RS-360`, `RS-362`, `RS-363` | carried unchanged: this landing writes no product, `spec/`, `old_spec/`, `agents/`, test or dependency byte and moves no authority blob, so nothing of theirs was re-measured here | as each names | each row's own condition |

## 9. Handover

- **Implement** (`I7` only): one edit in a file the landing already owns —
  `docs/tasks/orchestrator-gui-v2.5.0.md:537-538`, "the two reservation rows it
  **opens**" → "**carries**" (or "leaves open"), which is the register's own
  wording at `RD-427`. Then re-run the full gate, the specification gate and
  `test_carrier_figures`, and raise the floor only if a row is added (`RD-394`).
- **Task-note owner**: that edit, a landing row for `3771385` if the note's
  verification table needs one, and the reservation rows `RS-369`, `RS-370`,
  `RS-371` beside the ITSO's `RS-367`/`RS-368` and the closed `RS-307`/`RS-353`.
- **Documentalist** (`docs/releases/v2.5.0.md`): no figure moves; the `RV-14`
  sentence lives in the note alone, and the release record's `RV-10`…`RV-13` row
  is accurate as shipped.
- **Spec specialist**: `RS-365`, `RS-141`, `RS-301`, and the ITSO's three pinned
  wordings (`R-A-58` fail-closed peer, `R-A-43` `nt` refusal, `R-A-60` body
  against Check) at the next authority write, with the ITSO verdict re-issued at
  that new blob.
- **Tester and ITSO**: re-review the corrected commit on
  `task/orchestrator-gui-v2.5.0`; the blob is `2d27b805…f192` / 4702 with the
  verdict issued and withheld there, so nothing re-issues unless a correction
  writes `spec/` or `old_spec/`.

## 10. What this step does not decide

The console owns plan approval, the merge with `--no-ff`, the push and the
version branch. This review authorises no push to the default branch, no tag, no
`spec/` write and no change to the authority. No question is put to the operator:
`RV-14` is one word in a file the implement step already writes, the other two
tester findings and the ITSO's items are carried as reservations with owners and
reopen conditions, and in `dev` a withheld verdict, an open reservation and an
advisory block neither a step nor the delivery (`agents/team_lead.md` rule 10).
No secret is recorded here, and none is committed.
