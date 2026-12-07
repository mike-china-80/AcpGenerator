# Implementation-review record — orchestrator GUI re-entry

| Key | Value |
| --- | --- |
| Step | review, read-only with respect to product code. Branch `task/acpgen-v2.3.0`, tree clean at `edbadbd150fbae92552cbc7b48a491fb2b7080f5`. |
| Reviewed range | `e3a06b0..edbadbd` (20 commits): the eight staged increments `I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7`. `e3a06b0` carries the approved plan revision v8. |
| Reviewed artefacts | the diff; the approved plan [`orchestrator-gui-reentry-plan.md`](orchestrator-gui-reentry-plan.md) v8 (§4, §6.1, §5, §8); the task note [`../tasks/orchestrator-gui.md`](../tasks/orchestrator-gui.md); the authority blob. |
| Authority at the tip | `spec/acpgen_and_monitor.spec`, `sha256 c607f6d626e31751b60258b11e8afd70fab909a69da2b7fd12f29e9b8ec4a3d0`, `3498` lines; `PINNED_COMMIT = 5668747`. Blob and pin agree at the tip. |
| Independent sessions | two, both read-only, both briefed with their role ID, profile path and `AGENTS.md`: `tester` (`agents/tester.md`, verification) and `itso` (`agents/itso.md`, security). Neither shared a context with the other or with the primary thread. No required role was unavailable. |
| Primary-thread measurement | every figure this record states as "measured" was re-run by the primary thread on the tip before it was written; where a claim came from a reviewer it is attributed. |
| Files written | this record and one `CHANGELOG.md` bullet. Nothing under `spec/`, `orchestration/`, `acpgen/`, `tests/`, `docs/design/`, `docs/tasks/` or `pyproject.toml`. |

---

## 1. Verdict

**REJECT — the landing is not ready to integrate.** The increments are built, the counts the implement step reported are true, and 33 of the plan's 35 staged rows reproduce green on an independent walk. Three findings block:

| # | Blocking finding | Owner |
| --- | --- | --- |
| `RV-01` | `print_questions` writes before it prints and lets `sqlite3.Error` escape: on a locked or unwritable store the run prints **neither** the `R-A-20` sentence **nor** the `R-A-24` block. The clause's `SHALL` fails exactly where a person needs it, and no test covers the path. | `developer` |
| `RV-02` | Two shipped documents carry a malformed heading line: the new `## Open operator questions (v2.3.0)` heading is glued onto the previous heading in `docs/monitoring.md:89` and `docs/orchestration.md:167`, so the new section has no heading of its own and both files carry a duplicate, run-on title. | `documentalist` |
| `RV-03` | The security gate is **withheld**, not passed: CISA KEV unreachable, `CVE-2026-19553` (7.6 HIGH) in range and unaccepted, `CVE-2026-119371`'s scoping incomplete against the measured `777` store. The disposition is the operator's. | `itso` + operator |

Two staged acceptance rows are **Partial** rather than green (`AC-19`'s artefact limb, `AC-33b`'s "cannot be softened" limb), and the plan text itself was edited in five §6.1 cells after approval without a revision bump. Those are recorded as material, not blocking, in §5.

The tester's verdict is **TEST-REJECT**; the ITSO's is **WITHHELD**. Both are recorded in their own words in §7 and §8.

---

## 2. Re-measured claims — the implement step's numbers are true

| Claim | Command | Measured at `edbadbd` |
| --- | --- | --- |
| Full suite `1566 OK, 11 skipped` | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py' -t .` | `Ran 1566 tests`, `OK (skipped=11)`, 79.1 s — reproduced by the primary thread and twice by the tester |
| Guard set `189 OK` | `… -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 189 tests`, `OK`; per module `28 / 12 / 46 / 28 / 21 / 54` |
| Authority blob `c607f6d6 / 3498` | `sha256sum`, `wc -l`, `git show HEAD:…` | reproduced, and `PINNED_COMMIT` names `5668747`, the `C1` that carries it |
| `test_orchestration_questions` `Ran 40` | `… -m unittest test_orchestration_questions` | `Ran 40 tests`, `OK` |
| Plan rows `35` green | the plan's §6.1 census | **35 rows** (not 36); 33 green, 2 Partial (§3) |
| Design registry `6 / 19 / 4 / 8` | `grep -rh '^surface:' docs/design \| wc -l`; the dict sizes | `6` surfaces, `COMPONENT_NAMES 19`, `SHIPPED_SURFACES 4`, `AS_BUILT_PAGES 8`; the five blocked cells still read `blocked (BLK-WEB-RENDER)` |
| The note is disjoint from `spec/` | `git show --name-only` over every commit touching the note | 7 commits examined, `0` carry a `spec/` path |
| No container, no listener, no secret | `git ls-files \| grep -ci docker`; `git ls-files 'orchweb/*'`; the diff's secret scan | `0`; `0`; two added strings, both the synthetic `password=hunter2` seed |

The rejection does **not** rest on a false count. Every headline figure holds.

---

## 3. The staged rows — independent walk

The `tester` walked all 35 rows of §6.1 with command and measured value; the ten plant-bearing rows were planted and reverted, tree clean after each. Condensed:

| Rows | Status | Notes |
| --- | --- | --- |
| `AC-01`, `02`, `03`, `04` | Pass | the withdrawn path absent, banners byte-identical to `N-3`, four claim greps `0`, dead citations `0` (baseline `4` at `ac15120` reproduced) |
| `AC-05`, `06` | Pass | markers `5` at `242/255/318/588/598`, parent occurrence lines `10 of 10`, notice line 9, `### Added` line 11; note `10` sections, `1` annex, `0` of 7 commits touching `spec/` (control `2 of 5` on the cut note) |
| `AC-07`, `08` | Pass | all four pin pairs exact at all twelve named revisions; `test_spec_blob_pin` red by construction at each `C1` and green at each `C2`, plus a live plant reddens it |
| `AC-09`, `10`, `11`, `12`, `13a`, `14` | Pass | `### 11.5` present once, `### 11.` `5`, region prohibitions `0`, locators `9`; the absent-package forms exit `1` and are asserted; the planted `import socket` reddens `test_static_scans` |
| `AC-17`, `18`, `52` | Pass | `6` surfaces, `6/8/4`, locators resolve to exactly one heading, `questions-block.md` carries no `surface:` line, `COMPONENT_NAMES 19` = inventory rows |
| `AC-19` | **Partial** | in-module limb green (`0` lines > 80, header `80`, one marker, one `operator_delegate`), adversarially green under 120 questions × 12 options, ANSI/`\n`/`\t`, a 500-character word, an empty label; **the row's literal artefact commands are red on this host** (`awk` `1`, `grep '[^ -~]'` `10`) because a redirected artefact is CRLF — `tr -d '\r'` first reads `0`/`0` |
| `AC-20` | Pass | `DropRunTests` `Ran 4 OK`; removing the sandbox statement reddens the reference limb; removing the register deletes fails under `foreign_keys OFF` and errors under `ON`; `executescript` still `1` |
| `AC-21a`, `23` | Pass | `3` literal `REDACTED = ` definitions, the plant reddens `MaskedFormKnownersTest`; `application_id 0x41434f52` ≠ `0x41434854`, second open moves neither mtime nor sha, `user_version 0`, counts `3`/`0`, the stamp plant reddens two tests, a rolled-back `write()` leaves the stamp at `0` |
| `AC-28`, `29` | Pass | parametric shape `165 → 189`; `777`/`777` on `9p`, `chmod` inert on a temporary root (`0o777`, `0o666`) — the live store was not touched |
| `AC-30` | Pass *(one limb proxy — see `RV-08`)* | two commits moving the pin, `^## 20` `2`, `operator_delegate` `3`, `clarification loop` `0`, profile set `11` = `ls agents/*.md`, `R-A-24` cited `6`, `AMENDED_BLOCKS ("## 20. …", 4)` |
| `AC-32`, `33b` | `32` Pass (N/A held), **`33b` Partial** | `0` docker; the five cells exact and `met` reddens it, **but** `WCAG 2.2 AA compliant and fully satisfies SC 1.4.4` on the same cell leaves the suite green — the conformance guard is narrower than "cannot be softened" (`RV-09`) |
| `AC-34`, `39`, `47`, `48`, `49`, `50` | Pass | the advisory table carries feed, URL, stamp and scope per id, with `CVE-2026-12890` struck; the id tuple carries `1–15, 20, 21, 23–27, 30–33` and asserts `R-A-22/-28/-29` absent; `mode=ro` `0` with exit `1` asserted; `R-A-22` has no clause; `orchweb/` `0`, socket importer `acpgen/gui.py` alone, the reservation row present at `acpgen-v2.3.0-closure.md:111` |
| `AC-40a`, `40b` | Pass as record rows | note `125` lines / `12` files / `432` occurrences at `11:53Z`; the primary thread's own census at `2026-12-07T13:09Z` reads `432` occurrences in `12` files and `83` `.jsonl` (the note says `82`, the plan `81`) — instant drift, correctly not pinned; `redact_text` changes `125 of 125` sampled lines, and the two modes still read `777`/`777` |
| `AC-46` | Pass | stored `text` equals `transcripts.redact(<seed>)`, `0` occurrences of the seed in a raw byte read, the prose control unchanged, and removing the masking call fails the sealed assertion |

---

## 4. Blocking findings

### `RV-01` — `R-A-20`'s `SHALL` fails when the register write fails (`developer`)

`print_questions` (`orchestration/__main__.py:338-351`, new in `I3a`) persists before it prints, and its local handler catches only `(WorkflowError, ValueError)`; `sqlite3.Error` escapes to `main()`'s outermost handler.

Reproduced twice, independently, in a temporary root with a second connection holding the write lock — the same contention a concurrent `orchestration start` or `achat retry` produces:

| Shape | Measured |
| --- | --- |
| `sqlite3.OperationalError` escapes | stdout **empty**: neither `The agent needs operator decisions …` nor the block is printed; `main()` prints `Error: database is locked` and returns `1` |
| `WorkflowError`/`ValueError` caught | stdout `The agent needs operator decisions (rerun in an interactive terminal to answer):` then `No open questions for <RUN>.` — an empty block that reads as "nothing is pending", while the questions are lost |

`R-A-20` (pinned at `I2a`, blob `c607f6d6…`) says the sentence **followed by the block of `R-A-24`** is printed and the run exits `1`. At the base the same path printed from memory and could not fail: **this is a regression introduced by `I3a`**, and `test_orchestration_no_stdin` drives a free store, so no test sees it.

Direction: keep the in-memory questions as the printing source and treat the register write as best-effort, or catch `sqlite3.Error` and print the questions from `questions` as well; either way add the failure-path test (locked store, read-only store) and a regression case named for this row.

### `RV-02` — two shipped documents carry a malformed heading (`documentalist`)

| File | Line | Current text |
| --- | --- | --- |
| `docs/monitoring.md` | 89 | `## Agent control plane (processes and ACP servers)## Open operator questions (v2.3.0)` |
| `docs/orchestration.md` | 167 | `## Generating from a specification file## Open operator questions (v2.3.0)` |

The real `## Agent control plane (processes and ACP servers)` and `## Generating from a specification file` headings still exist at `:120` and `:193`, so each file now carries a run-on line that is neither the old heading nor the new one. Consequences: the new section has no heading of its own (no anchor, no TOC entry), the two documents each carry a duplicate title, and the insertion is exactly the class of defect the plan's `I1c` exists to repair. No test covers heading shape in `docs/`, which is why the guard set stayed green.

Direction: split the line into the two headings it names, then add the one-line check that would have caught it (`grep -cE '^#{2,3} .*#{2,}' docs/*.md` → `0`).

### `RV-03` — the security gate is withheld and the disposition is the operator's (`itso` + operator)

The ITSO's verdict at this blob is **WITHHELD**, on three sources of its own measurement (§8). None of them is caused by this range; all three are disclosed in the plan's §8.1 and the release document already reads `WITHHELD`. They cannot be closed by this step: two need an upgrade or a written acceptance, and one cannot be reached from this host at all. The operator questions are in §10.

---

## 5. Material findings

| ID | Finding | Owner | Evidence |
| --- | --- | --- | --- |
| `RV-04` | `R-A-24` is self-contradictory: it mandates **one** closing line reading a sentence of **98** columns, and forbids **any** line above 80. The implementation wraps the sentence into two lines; `docs/design/questions-block.md:44` still says "one line". The clause cannot be satisfied as written. | `spec_specialist` (correction write) | `print(len("Answer through the operator_delegate in the primary thread; nothing is answered from this command."))` → `98`; the verb prints two lines; `views.QUESTIONS_CLOSING` equals the clause text byte for byte |
| `RV-05` | `AC-19`'s artefact limb is unachievable **as written** on this host: the clause's own `*Check:*` mandates `awk 'length>80'` → `0` and `LC_ALL=C grep -c '[^ -~]'` → `0`, and a redirected artefact is CRLF (`1`, `10`). The row is recorded green only through the substituted method the note discloses. | `spec_specialist` + `tester` | measured by both sessions; `tr -d '\r'` → `0`/`0` |
| `RV-06` | `AC-30`'s "`0` width/cadence/conformance claims" is not literally reproducible: the word `conformance` occurs **twice** in the Part A `## 20` window, both inside disclaimers, and `R-A-32`'s own `*Check:*` forbids "a conformance word" inside the section that contains it. The test substitutes the needle `conforms` (0 occurrences), so the limb is vacuous. This is the self-referential shape the earlier correction write fixed for `R-A-30`; it survived in `R-A-32`. | `spec_specialist` | `grep -c conformance` → `2`, `grep -c conforms` → `0`; `tests/test_spec_truthup.py:561` |
| `RV-07` | `R-A-24`'s "at most one ` (recommended)` appears per question" is not enforced against data: a label that already carries the literal is stored as-is and the renderer appends a second marker, so one question prints two occurrences (`  2) cut - close the version (recommended) (recommended)`). No test covers it; the existing assertion "the marker never rides the question line" would fail on a question text carrying the literal. | `developer` | reproduced in a temporary root; `grep -c 'recommended)' tests/test_orchestration_questions.py` has no such fixture |
| `RV-08` | `record_questions` is a per-ordinal upsert, not a set replacement: recording `[a,b,c]` then `[z]` on one `(run, attempt)` leaves `['z','b','c']` open. The docstring implies a set. | `developer` | reproduced: `['z', 'b', 'c']` |
| `RV-09` | `AC-33b`'s "cannot be softened" is wider than its mechanism: `CONFORMANCE_WORD_RE = \b(?:met\|pass\|conforms)\b` lets `WCAG 2.2 AA compliant and fully satisfies SC 1.4.4` sit on a blocked cell with the suite green. | `tester`/`product_designer` | planted twice: `met` reddens (`2` failures), `compliant … satisfies` does not (`Ran 46, OK`) |
| `RV-10` | No shipped code closes a question, and `Store.questions()` selects `state='open'` across **all** attempts, so after a retry the superseded question and the current one print together (`Q1/2 old`, `Q2/2 new`). The verb's own help text is "a run's open operator questions". | `developer` | reproduced; no writer of `answered`/`withdrawn` exists (`grep -rn "INTO audit"` → the test only) |
| `RV-11` | `INSERT OR REPLACE` erases a recorded answer: re-recording the same key resets `state` to `open` and nulls `answer`, `answered_at`, `answered_by`, with `foreign_key_check` still empty. Latent this cycle (`R-A-23` records the answering limb as unenforced), armed by the route that limb reserves. | `developer` | reproduced by both sessions: `('answered','operator','yes')` → `('open',None,None)` |
| `RV-12` | The approved plan **text** was edited during implementation in five §6.1 cells (`AC-05` positions, `AC-07` two → four writes, `AC-21a` mechanism, `AC-23` count `1`→`3`, `AC-30` `clarification loop`) with no revision bump — the H1 still reads "revision v8" — and the note records three of the five. A reader of the plan at the tip cannot tell which cells are the approved text. | `team_lead` + `documentalist` | `git diff e3a06b0..edbadbd -- docs/plans/orchestrator-gui-reentry-plan.md`; the note's "four plan cells" paragraph |
| `RV-13` | `audit.token_prefix` is bare `TEXT` with no bound and no masking requirement, its eight-character bound lives only in the deferred web plan, and the audit row is immortal inside a `777` directory. No producer exists today. | `itso` + `developer` | the ITSO's 64-character insert survived `drop_run`; no clause states the bound |
| `RV-14` | The retention table names the transcript residue only. This landing adds a second at-rest corpus — question text and option labels inside `state.sqlite3`, masked by shape only — and the pre-existing `run_env` table stores granted values in clear; neither is a row. `OD-4` asks the operator to accept an inventory that is incomplete. | `documentalist` + `itso` | `git grep -n "INSERT INTO run_env"` → one unmasked insert; the note's §10 has no `run_env` or `state.sqlite3` row |

---

## 6. Advisory

| ID | Finding |
| --- | --- |
| `RV-15` | `docs/tasks/orchestrator-gui.md:196` still says the `spec_specialist` "fills the placeholders in a later pass"; every value is already filled, so the sentence now contradicts the blocks that follow it. |
| `RV-16` | The note's §3 sample prints `Q2/2 Ou ranger le rapport de passation ?`; the code prints `Q2/2 O? ranger le rapport de passation ?` — the one place the note illustrates the ASCII substitution, and it does not show it. |
| `RV-17` | `views._wrap` never splits a word longer than the width (`_wrap('a'*120 + ' b', 80)` → `[120, 1]`). Unreachable today (the only caller wraps a fixed 98-column sentence) but it is the one path in the block that can exceed 80 columns. |
| `RV-18` | `_fit` can exceed its budget below the mask floor (17 columns), by design of `transcripts.truncate`; no producer-shaped ordinal reaches it (`80 - len("  100) ") - 14` = `59`), but an ordinal injected straight into `question_options` would. |
| `RV-19` | The `questions` verb is not side-effect-free on a store predating the landing: a plain open runs `_migrate_register`, takes `BEGIN IMMEDIATE` and moves the file digest (measured). The migration is `R-A-27`'s requirement and every verb shares the constructor, so nothing is widened — but the verb must not be documented or later served as read-only, and it will fail on a read-only mount. |
| `RV-20` | Commit shapes mix ownership: four of the seven commits touching the note also carry another task's exclusively-owned paths (`3357dd6`, `ac197d5`, `5d165fc`, `ab098d9`). The stated rule (no `spec/` path in a note commit) holds; the §5 one-writer shape does not describe what landed. |
| `RV-21` | Some note figures omit their revision or range: the full-suite row names `bb69a4a` while the guard row names none, and `git diff --numstat -- docs/tasks/acpgen-v2.3.0-closure.md` reads empty at HEAD (the `2 1` value is `987e442^..987e442`). |

---

## 7. `tester` — independent verification (verbatim contribution)

> **TEST-REJECT** — verified commit `edbadbd150fbae92552cbc7b48a491fb2b7080f5`. 34 of the plan's staged rows reproduce green, 2 are Partial, and one BLOCKING behaviour defect breaks the `SHALL` of the clause this cycle itself pinned (`R-A-20`), with three material register-semantics defects beside it. The implement step's headline claims (suite, guard set, plan rows, authority blob) are all reproduced exactly — the rejection rests on behaviour the plan's rows do not cover, not on a false count.
>
> Method: every row of §6.1 run with its command and value; the ten plant-bearing rows planted in a tracked file, measured, and reverted (`git status --porcelain` empty after each); probes in `mktemp` roots outside the repository; `.acp-orchestrator` opened `mode=ro` for four counts and otherwise untouched; the live `chmod` probe replaced by a temporary root, the plan's own stated limit (`TS-R-38`).
>
> Findings, in its own IDs: `D-1` BLOCKING — `print_questions` loses the questions on a locked store and `sqlite3.Error` escapes (recorded here as `RV-01`); `D-2` `record_questions` per-ordinal upsert (`RV-08`); `D-3` questions never closed, both attempts print (`RV-10`); `D-4` `INSERT OR REPLACE` erases an answer (`RV-11`); `D-5` `R-A-24`'s artefact `*Check:*` unachievable on this host (`RV-05`); `D-6` `AC-33b` softer than advertised (`RV-09`); `D-7` `_wrap` long word (`RV-17`); `D-8` `_fit` below the mask floor (`RV-18`); `D-9` the note's sample does not show the `?` substitution (`RV-16`); `D-10` figures without a revision (`RV-21`); `D-11` commit shapes (`RV-20`).
>
> Positive adversarial results: the 80-column invariant held with `0` over-width and `0` non-ASCII/control characters under 120 questions × 12 options, ANSI/`\n`/`\t`, a mask straddling both cuts, a 500-character word and an empty label; every statement is bound and the one `f`-string SQL interpolates a module integer; all sorts are on integers; `_stamp_identity` is transactional and idempotent; `drop_run` holds under `foreign_keys` ON and OFF; the CLI's three exits are correct; `executescript` remains the single pre-existing call.
>
> Could not reproduce: `AC-19`'s artefact limb by its stated command; `AC-33b`'s "cannot be softened"; "all 35 rows green with their plants" (the counts are green, two plant limbs are Partial, and no row covers `print_questions`'s failure path); the `81`/`82` transcript-file figures at any instant (`83` today); the advisory feed contents (no external query path in its session).
>
> Reproducibility: `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py' -t .` (the quotes matter: an unquoted `-p test_*.py` is glob-expanded and fails).

The primary thread reproduced `RV-01`, `RV-08`, `RV-09`, `RV-11`, `RV-17`, `RV-18` and `RV-19` independently before recording them.

---

## 8. `itso` — independent security review (verbatim contribution)

> **Verdict: `WITHHELD`** at commit `edbadbd…` and blob `c607f6d6…`/`3498`. Two separable halves: **the reviewed code carries no blocking security finding** (the four surfaces below held on its own synthetic evidence), and **the dependency and vulnerability-intelligence gate is not satisfied at this blob**. The verdict is the role profile's fail-closed default, not a criticism of this range's work.

### 8.1 Consultation (all stamps UTC, this session)

| Source | URL / query | Stamp | Result |
| --- | --- | --- | --- |
| NVD API 2.0 | `…?cveId=CVE-2026-119371` | `13:01:15Z` | 6.8 MEDIUM, `AV:LOCAL`, SQLite `< 3.54.0` |
| NVD API 2.0 | `…?cveId=CVE-2026-19553` | `13:01:17Z` | 7.6 HIGH, `AV:NETWORK`, `ssl.SSLContext.wrap_bio()`; PSF CNA |
| NVD API 2.0 | `…?cveId=CVE-2026-145817` | `13:01:19Z` | 5.7 MEDIUM, `AC:HIGH`, setuptools `≤ 84.2.1` |
| NVD API 2.0 | `…?cveId=CVE-2026-12890` | `13:01:21Z` | `totalResults 0` — the struck row stands |
| OSV | `/v1/vulns/{119371,19553,145817}` | `13:01:03Z` | three records, consistent with NVD |
| GitHub Advisory DB API | `?ecosystem=pip&affects=setuptools` | `13:02:23Z` | 6 advisories, highest `>= 38.2.2, < 84.1.0` → installed `84.2.1` is above every fix; `CVE-2026-145817` absent |
| GitHub Advisory DB API | `affects=ruamel.yaml`, `oracledb`, `sqlite` | `13:02:16Z` | `[]`, `[]`, `[]` — zero-result rows |
| **CISA KEV** | the JSON feed and the catalogue page | `13:01:27Z`, `13:01:46Z` | **REFUSED** on both |
| PSF | `www.python.org/news/security/`, `/security/` | `13:01:46Z`, `13:03:33Z` | **both REFUSED**; the `security-announce` September 2026 archive **was reached** and carries `19553` |
| EPSS | `api.first.org/data/v1/epss?cve=…` | `13:01:27Z` | `19553` `0.00568`; `119371` `0.00285`; none for the other two |
| Oracle CPU, PyPI | `oracle.com/security-alerts/`, `pypi.org/project/setuptools/` | `13:03:33Z` | no entry touches this tree; `84.2.1` still latest |

Gaps recorded as findings, not as clean rows: KEV unreachable (G-1); the OSV package-version query is `POST`, so a `GET` cannot discriminate method from refusal (G-2); the GitHub advisories HTML facet is client-side rendered (G-3); the PSF `www` pages refused, mitigated but not closed by the archive (G-4).

### 8.2 Findings

| ID | Sev | Finding |
| --- | --- | --- |
| `B-1` | BLOCKING | the mandatory consultation is incomplete — CISA KEV unreachable on two official URLs; no positive statement about active exploitation is possible (`RV-03`) |
| `B-2` | BLOCKING | `CVE-2026-19553` (7.6 HIGH, CPython `ssl`, installed `3.14.7`) is in range; `0` first-party `ssl`/`wrap_bio`/`wrap_socket` call sites is true but scoped (an `import http.server` pulls `ssl` transitively), and §3 grants a High no unreachability exemption |
| `B-3` | BLOCKING | `CVE-2026-119371`'s disclosure rests on a call-site argument alone; the vector's **second** precondition — an untrusted database file — is met by the measured `777` store, so the row moves from "scoped to first-party SQL" to "one precondition met, one not" |
| `M-1` | MEDIUM, non-exploitable | `CVE-2026-145817`: `0` non-ASCII tracked paths, the exploit's precondition, measured; tracked, not closed |
| `L-1` | LOW | `INSERT OR REPLACE` re-opens an answered question and discards its answer (`RV-11`) |
| `L-2` | LOW | `audit` row immortal, unmasked, `token_prefix` unbounded, no producer (`RV-13`) |
| `L-3` | LOW | `R-A-24`'s closing sentence is 98 columns against an 80-column ceiling (`RV-04`) |
| `L-4` | LOW | the retention inventory omits `state.sqlite3`'s question corpus and the plaintext `run_env` (`RV-14`) |
| `A-1` | advisory | the `questions` verb can perform DDL on a pre-landing store (`RV-19`) |

Verified as holding: masking at write reaches no clear byte of the seed and a directly planted unmasked row still prints masked; the block is ASCII, ≤ 80, one marker, header exactly 80, French to `?`, a mask straddling a cut kept whole; `drop_run` leaves `0` question/option/sandbox rows and an empty `foreign_key_check` under `foreign_keys ON`, and a raw `DELETE FROM runs` is refused by the FK where `drop_run` succeeds; the identity stamp is `0x41434F52`, written once inside `write()`'s transaction, with a second open moving neither digest nor mtime; a partial register is refused with one sentence and the seven base tables untouched; every data-bearing statement is parameterised; **no credential, token, key or private key enters the tree, a log, an image or an environment variable in this range**.

### 8.3 Pinned normative wording, mandated by `agents/itso.md` §6

Next free identifier in the authority is `R-A-34` (`R-A-3[4-9]` occurs `0` times). Allocation and landing are the `spec_specialist`'s, under rule 11 and the blob-pin procedure.

- **`R-A-34` (the consultation record and the refusal default).** Each security review SHALL record, per source of the mandatory consultation set, its source name, its URL, its UTC stamp and its result, and SHALL record a source that refuses automated access as a refusal rather than as a clean row. While any source of the set is unconsulted for the reviewed blob, the verdict issued at that blob MUST read `WITHHELD`, and no task note, plan, changelog entry or release document SHALL describe the consultation as clean or a security identifier as closed. Only a written, time-bound acceptance by the primary thread that names the gap and the blob MAY lift the default, and the gap MUST remain visible in every later review. *Check:* one row per source with a UTC stamp and an explicit `REFUSED` row wherever a source refused; `grep -c WITHHELD docs/releases/v2.3.0.md` reads `>=1` while a refusal stands; a plant that replaces a `REFUSED` row with `clean` reddens the row that reads the table.
- **`R-A-35` (a disclosure names each precondition of the vector).** A record that discloses an in-range vulnerability SHALL name the vector's preconditions and SHALL state, per precondition, whether the tree meets it, on measured evidence. A scoping sentence MUST NOT rest on a call-site search alone where the vector's precondition is a file the tree opens, a mode the tree can be read from, or an artefact the tree can be handed. *Check:* `CVE-2026-119371`'s row names both preconditions with the measurement for each, and a plant that deletes the file-precondition clause reddens the row.
- **`R-A-36` (an in-range High or Medium blocks the landing).** A confirmed vulnerability of High or Critical severity in an in-range component SHALL block the landing that ships it, regardless of measured unreachability. A Medium SHALL block unless the ITSO demonstrates non-exploitability with evidence whose precondition the tree actually fails to meet. The block is lifted only by an upgrade that moves the component out of range, re-measured at the same blob, or by a written, time-bound acceptance that names the identifier, the component, the version and the blob, and it MUST remain visible in every subsequent review. *Check:* the release document's security-status row names each in-range identifier with one of the three dispositions and no bare `disclosed`; a plant that removes `CVE-2026-19553`'s disposition reddens the row.

Offered as advisory, not blocking: a clause for `L-1` — "an already-answered question SHALL NOT be re-opened by a later recording of the same key: the recording MUST refuse the key or leave `state`, `answered_at`, `answered_by` and `answer` untouched, and MUST NOT rely on `INSERT OR REPLACE` semantics to do it."

### 8.4 Status of the four items the implement step left open

| Item | Status |
| --- | --- |
| CISA KEV unconsulted | still stands, unimproved: two official URLs refused this session; no sentence in the range converts the gap to clean |
| `CVE-2026-119371` | still stands and is **sharper**: the record is confirmed at NVD and OSV, and the vector's second precondition is met by the `777` store (`RV-03`) |
| `CVE-2026-19553` | still stands; evidence improved (EPSS `0.00568`, `AV:NETWORK`, PSF archive confirmation), disposition unchanged |
| at-rest residue under `OD-4`/`I9` | still stands, `777` re-measured; this landing changes none of it but **enlarges the inventory** (`RV-14`) |

---

## 9. For the task-note owner

The note is otherwise sound and its own corrected paragraphs are honest. Folding these in would close the gap between the note and what this review measured:

1. §3's sample block: print the `?` substitution (`RV-16`).
2. §6: drop the "fills the placeholders in a later pass" sentence (`RV-15`).
3. §10: add the failure path `RV-01` records, once fixed — the note currently claims the `--no-stdin` pairing without stating what a refused write does.
4. §10: add one row for `state.sqlite3`'s question corpus and `run_env` (`RV-14`), and one for `audit.token_prefix` (`RV-13`).
5. §10: state that `AC-19` and `AC-33b` are Partial and why (`RV-05`, `RV-09`), or record the re-cut.
6. §6's "four plan cells" paragraph: five cells were edited, and it should say which (`RV-12`).
7. A `docs/` heading-shape check, so `RV-02` cannot recur.

## 10. Operator decisions

None of these is a design choice the roles may take; each spends an irreversible act or a nominative acceptance.

1. **`RV-03` — the withheld security gate.** The three items need an upgrade, a written acceptance, or a withhold decision at the next landing. Nothing in this cycle's roles can lift them.
2. **`RV-01` and `RV-02`** are corrections on this branch and are the `developer`'s and `documentalist`'s to make; they are listed here only so the disposition is explicit.
3. **`RV-04`, `RV-05`, `RV-06`** need a further authority write (`R-A-24`'s closing line, `AC-19`'s artefact method, `R-A-32`'s self-referential Check), which moves the blob and voids the gates again. Whether to spend that write this cycle or carry it to the next is the operator's.
4. **`OD-1`, `OD-3`, `OD-4`** remain open as the plan records them; this review adds no disposition to any of the four.
