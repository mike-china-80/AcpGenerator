# Review of run b4123a8825d5 — second round

Step `review`, phase `dev`. Reviewed commit **`ae56d83`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the twelve findings
of the first review. Worktree clean before and after every measurement.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
First review of this run:
[`run-b4123a8825d5-review.md`](run-b4123a8825d5-review.md) (`fail` at `1cc2ec0`).
Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass with findings** | gate, floor, skip census, per-module counts, guard set and every `RV-*` closure reproduce; six plants re-proven red on a copy; two low documentation defects, three missing-evidence rows, three advisories |
| `itso` (independent session) | **fail-at-this-commit** | one `SHALL` limb (`R-OG-14.2`'s "no byte" on a root with no store), one vacuous control (the `send_error` plant), one plan decision not implemented (`RD-67`), four advisories |
| Project Lead (this record) | **fail** | four defects (`RG-01`…`RG-04`) and two missing-evidence rows (`RG-05`, `RG-06`) returned to the developer; two specialist findings **not** sustained, with the reason recorded in §7 |

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10): every
open item is a defect returned on this branch or a reservation with an owner and a
reopen condition. A defect the implement step can fix still fails the review, and
`RG-01`…`RG-04` are all fixable in that step.

**What changed since the first review.** `RV-01`…`RV-12` are **closed**, and this
review re-proved the closure rather than reading it: six plants were reverted on a
throwaway copy and each reddened exactly as the note records (`RV-01`, `RV-02`,
`RV-03`, `RV-04`, `RV-05`, `RV-08`, `RV-09`, `RV-11`, `RV-12`). The delivered
increments `W0`…`W7` are all present and their evidence reproduces. The findings
below are new ground, not re-opened ground.

## 2. What was executed

Project driver (`cd tests && ../.venv/Scripts/python.exe -B -m unittest …`),
CPython 3.14.10 / `sqlite3` 3.50.4 / `os.name == "nt"`. The two specialists
measured independently; the figures below are the Project Lead's own runs.

| # | Command | Observed |
| --- | --- | --- |
| 1 | full discover | `Ran 1944 tests in 127.728s`, `OK (skipped=11)`, exit 0 — floor 1860 met |
| 2 | the twelve-module guard set of plan §10.1.1 | `Ran 197 tests in 67.149s`, `OK` — `skipped=0` |
| 3 | the eight new modules, one run each | 24 / 44 / 28 / 24 / 29 / 37 / 53 / 40 = **279**, all `OK` — the note's Annex table exactly |
| 4 | the four `test_achat_*` modules that carry the skips | `Ran 74 tests`, `OK (skipped=11)` — the census is 6 PTY + 5 Windows-interpreter |
| 5 | `git status --porcelain` after 1–4 | empty |
| 6 | authority and working spec at HEAD | `1f721272…5420`, 4572 lines; `efceb487…c49ea`, 626 lines — both unchanged, no re-pin owed |
| 7 | `git log --oneline 98cee4a..HEAD -- spec/ old_spec/` | 0 commits — `RD-63` holds for this run |
| 8 | `git log --oneline main..HEAD -- old_spec/ spec/` | one commit, `d03f26a`, an ancestor of the run base `98cee4a` (§8) |
| 9 | `git grep -n docker -- tests/ orchestration/web/` | 0 |
| 10 | `git grep -n 'HTTPConnection(' -- tests/` | 6 sites, every one `127.0.0.1` or `gui.HOST_ADDRESS` |
| 11 | `PENDING`, `DECLARED_COUNT` | `frozenset()`, 23 — the manifest guard is green with all 23 modules on disk |
| 12 | `CHANGELOG.md` headings under `[Unreleased]` | one `### Added` (`:14`), one `### Changed` (`:42`), one `### Fixed` (`:86`) — `RV-06` closed |
| 13 | `bridge.handle(<root with no state.sqlite3>, {"action":"rotate","confirm":true})` | `{'code': 'ok', 'dry_run': True, 'rotated': []…}` **and** the root gains `state.sqlite3` — `RG-01` |
| 14 | the same with `{"action":"control","confirm":true,"verb":"stop","run":"nope"}` on an absent parent | `unknown_run`, and the root **is created** with `state.sqlite3` — `RG-01` |
| 15 | live rotation then read, on a seeded root | 17 records before, 17 after, `present: True` — the behaviour of `R-OG-14.2`'s "still serves its text" **holds**, and no item asserts it (`RG-05`) |
| 16 | `grep -n "    def test" tests/test_web_service.py` | 55 items; none reads a transcript back after a live rotation |
| 17 | `grep -c "^## [0-9]" docs/tasks/orchestrator-gui-v2.4.0.md` | 11 numbered sections, one unnumbered Annex interposed between §9 and §10 — `RG-04` |
| 18 | review-fix table of note §11 | 8 rows for the 10 defects its own sentence names (`RV-10`, `RV-11` absent) — `RG-06` |
| 19 | `tests/test_web_security.py:459-478` read | the "planted `send_error`" is a hand-made `Bare` class asserting on its own empty dict — `RG-03` |

## 3. Closure of the first review's findings

| Finding | Status | Proof |
| --- | --- | --- |
| `RV-01` rotation defaults to the dry run, non-boolean refused | **closed** | `bridge.py:329-331`; items at `tests/test_web_service.py:429`, `:442`; reverted default reddens both |
| `RV-02` the rotate row reads `R-OG-5.7`'s query shape | **closed** | `server.py:205-231`, wired at `:973`/`:1034`; over-HTTP item `tests/test_web_security.py:585`; neutered query branch reddens five items |
| `RV-03` the route table is a closed set | **closed** | 23 read rows asserted as an equality, 26 rows in all; a planted 27th reddens |
| `RV-04` the two narrowed markup assertions | **closed**, with a disclosed substitution (`RS-125`) | `style=` verbatim at both sites; `<script` as a count identity of one plus no inline `<script>`; a second script element reddens three items |
| `RV-05` `R-OG-9.1`'s `WARNING` limb recorded and measured | **closed** | `RS-113`, `RD-108`; item `tests/test_web_security.py:534`; a planted `WARNING` reddens it |
| `RV-06` one `### Changed` block | **closed** | row 12 above |
| `RV-07` citations and headings | **closed** | `bridge.py:224` cites `RS-98`; the plan-path citation reads line 35; `### 2.3` occurs once |
| `RV-08` the crawl covers every read row | **closed** | derived from `ROUTE_TABLE`; 23 rows, 23 paths, a planted 24th |
| `RV-09` the checklist's 55 rows pinned | **closed** | `CRITERION_ROW_COUNT = 55` plus a planted `4.1.1` row |
| `RV-10` one red-first line per plan §6.3 move | **closed** | note §11 carries the seven moves in the plan's order, the creations labelled `new file, no red state` |
| `RV-11` the launch symlink plant | **closed**, planted branch only on this host | `tests/test_web_service.py:713`; `symlink_to` fails with `WinError 1314` here, which the note discloses |
| `RV-12` the widened-mode plant below `mode_of` | **closed** | `tests/test_web_gate.py:43-70`, item at `:108`, both branches |

## 4. Defects returned to the developer

| # | Sev | Defect | Evidence | Fix |
| --- | --- | --- | --- | --- |
| `RG-01` | major | **The write service initialises a console store where no console state exists.** `bridge.rotate` opens a writable `Store` before it decides the dry run, and `run_control` opens one before it can answer `unknown_run`; `Store.__init__` creates the directory, `state.sqlite3` and the schema. So a **dry run** — the clause's safe path — writes a file, and a mistyped `--root` creates a fresh console state instead of refusing. Every other tier refuses: the gate answers `UNMEASURED` and exits `1`, the reader refuses an absent file before connecting | `bridge.py:332` (and `run_control`'s `Store`); `state.py:157-168`; measured at rows 13–14 of §2; `R-OG-14.2` "SHALL move no byte", `R-OG-14.1`'s "creates no endpoint byte" by analogy | Refuse with a code when `state.sqlite3` is absent — the reader's own precondition — and open the `Store` only on the path that will act. Add the item: a dry run against an absent root creates nothing, and a refused control against one creates nothing |
| `RG-02` | major | **`RD-67` is not implemented for two of the three actions.** The decision says "the token is **required on all three mutating actions**; a confirmation alone never acts", and the recurrence guarantee is justified by it. `issue_token` is called from `run_control` only, so `rotate` and `launch` act on `confirm: true` alone and a second rotate is applied twice. `R-OG-8.1`'s "token **or** an explicit confirmation" is met, so the clause is not breached — the plan's own stricter decision is | `RD-67` (`…-decisions.md:54`), plan §8 item 3; `bridge.py:222-235`, `:270`; the two actions measured acting with no token (row 15 and the ITSO's reproducer) | Either mint and require the token on `rotate` and `launch` as `RD-67` says, or amend `RD-67` to the landed state with the reason, and state the recurrence guarantee for the two un-tokened actions. A register that claims a property the code does not carry misleads the next cycle |
| `RG-03` | minor | **The `send_error` control is vacuous.** `test_a_planted_send_error_without_the_headers_reddens_the_same_check` builds a `Bare` class with an empty `headers` dict, calls its own `send_response`, and asserts the dict it never filled lacks a header. It reddens nothing and cannot: the real escape is `BaseHTTPRequestHandler.send_error` on `ConsoleHandler`, which plan §6.1 `W6` names — "a planted `send_error` reddening it" | `tests/test_web_security.py:459-478`; the ITSO measured the real plant: `0/5` headers and the library echoing the client's request line | Plant `BaseHTTPRequestHandler.send_error` on the shipped handler (or delete `ConsoleHandler.send_error` in a copy) and assert the same five-header check reddens; keep the wire items as they stand |
| `RG-04` | minor | **The task note is not the document the plan fixes and its annex is out of order.** Plan §11 schedules "twelve sections plus annex"; the note carries eleven numbered sections, and the Annex sits between `§9` and `§10`, so the sequence the documentation gate calls "present and in order" is broken | `docs/tasks/orchestrator-gui-v2.4.0.md:165` (`§9`), `:171` (Annex), `:188` (`§10`) | Add the twelfth section the plan names or correct the figure, and move the Annex after `§11` |

`RG-01` and `RG-02` are the two that matter: the first is the write path's
fail-closed precondition, the second is a plan decision the carriers still claim.

## 5. Missing evidence

| # | Claim | Gap | Owner |
| --- | --- | --- | --- |
| `RG-05` | `R-OG-14.2`'s "a rotated transcript SHALL still read" | no item reads a transcript after a live rotation in any delivered module. The behaviour **holds**: 17 records before the rotation, 17 after, `present: True`, through the shared `transcripts.read_transcript` and its `1.jsonl.0.gz` fallback (row 15). One item closes it | `tester` |
| `RG-06` | note §11 "the review defects (`RV-01`…`RV-05`, `RV-08`…`RV-12`) … sit in their own table" | the table carries eight rows; `RV-10` and `RV-11` have none. `RV-10` is the §11 rewrite itself and `RV-11`'s substance sits at `:154`, so this is a census gap, not a lost item | `documentalist` |

## 6. Advisories, recorded as reservations and not as defects

| # | Subject | Measured |
| --- | --- | --- |
| `RS-131` | `max_bytes` is coerced where `dry_run` is strictly typed: `true` → 1, `1.9` → 1, `"1"` → 1; only a non-numeric, a negative and an absent value are refused | `bridge.py:324-328`; the query shape needs the string form, the other two spellings are unasked |
| `RS-132` | A repeated `?dry_run=` resolves last-wins, and the query overrides a body that names the safe value: `rotation_request({"dry_run": True}, {"dry_run": "0"})` → `{"dry_run": False}`, a live rotation | `server.py:211-231`. The caller authors both halves of one request, so no privilege boundary is crossed (`RS-124`); the precedence is `RD-109`'s and is recorded rather than changed |

The ITSO's `RS-133`/`RS-134` (a duplicate `Host` routing, and the different
rotation mode discipline) are **not** re-raised here: the first is already `RS-120`
in force, and the second does not hold — `bridge._exclusive_archive` creates the
archive `O_EXCL` at `0o600` (`bridge.py:398-400`) and the truncated transcript keeps
its writer's mode, which the transcript writer already sets `0o600`.

## 7. Specialist findings not sustained

| Finding | Why it is not sustained |
| --- | --- |
| `tester` `D-OG-01` — the design record's "derived from" line names a heading with no document | heading-only `Derived from:` is the repository's convention: all ten `docs/design/*.md` use it (`agent-monitoring.md:15`, `component-inventory.md:17`, `gui-root.md:12`, …), and `AGENTS.md`'s re-pin procedure requires citations to be re-anchored **by heading rather than by line**. The heading exists at `old_spec/acpgen_and_monitor.spec:3625`. Naming a file on this one page only would diverge from the convention |
| `itso` `D-04`/`D-05`/`D-06` as defects | each is a caller-side property of one request with no privilege boundary (`RS-124`), so each is an advisory. `D-05`/`D-06` are recorded as `RS-132`, `D-04` as `RS-131`; none names a `SHALL` the code fails |

## 8. Scope boundary, measured

No merge (`git rev-list --merges main..HEAD` → 0), no tag (`git tag --points-at
HEAD` empty, no `v2.4*`), no write under `spec/` or `old_spec/` by any commit of
this run (`98cee4a..HEAD` → 0 commits). `main...HEAD` does list five changed files
under `spec/` and `old_spec/`: they are `d03f26a`, the spec step that made
`orchestrator_gui.md` the working spec and moved the release version to `v2.4.0`,
which is an **ancestor of the run base `98cee4a`** and was re-pinned by `89cca5b`
under the standing blob-pin rule. It is not attributable to these increments, and
the authority blob it left is the one the plan measured (`1f721272…5420`, 4572
lines). `RD-117` records the reading.

## 9. Not claimed by this review

No browser, rendered pixel, contrast measurement, focus traversal or
assistive-technology pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind, so
the service-present limb of `R-OG-8.6` and the query-string-to-live-rotation round
trip stay mock-level (`RS-72`, `RS-93`, `RS-126`); no real symlink on this host
(`WinError 1314`), so `R-OG-11.4` and rotation's symlink limbs run their planted
branch; no `0600`/`0700` evidence (`BLK-POSIX-MODE`, `RS-02`); no container, image,
healthcheck or `SIGTERM` (`RS-01`); no live Ollama reachability (`RS-86`); no
security clearance — the ITSO's release-level verdict stays `WITHHELD` (`RS-14`)
because no security clause of the authority moved. The live `.acp-orchestrator/`
was never opened, nothing but `127.0.0.1` was contacted, no Oracle connection was
made and no secret, token value or absolute local path is carried here.

## 10. Reservations opened here

`RS-127`…`RS-132` in
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md)
§2.8, each with an owner and a reopen condition. Load-bearing: `RS-127` (`RG-01`,
the write path's absent-store precondition), `RS-128` (`RG-02`, `RD-67`), `RS-129`
(`RG-03`, the vacuous control) and `RS-130` (`RG-05`, the unread rotated
transcript).

## 11. Contributions for the task-note owner

Markdown the `documentalist` folds into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) when
the next implement commit closes `RG-01`…`RG-06`; the figures are this review's,
not predictions.

**Verification, second review (commit `ae56d83`).**

| Check | Result |
| --- | --- |
| full discover, project driver | `Ran 1944 tests`, `OK (skipped=11)`, exit 0, floor 1860 |
| twelve-module guard set | `Ran 197 tests`, `OK`, `skipped=0` |
| the eight verification modules | 24 / 44 / 28 / 24 / 29 / 37 / 53 / 40 = 279 |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*` |
| blobs | authority `1f721272…5420`/4572, working spec `efceb487…c49ea`/626 — unchanged |
| `RV-01`…`RV-12` | all twelve closed; nine closures re-proven by reverting the behaviour on a copy |

**Open at the second review:** four defects (`RG-01`…`RG-04`) and two
missing-evidence rows (`RG-05`, `RG-06`); six advisories as `RS-131`/`RS-132` and
the rows they reaffirm. The increments themselves are present and demonstrated;
coverage stays **55 behavioural + 5 refusal-rendered + 3 deferred of 63** (`RS-88`),
and `RG-05` is one limb inside that 55.
