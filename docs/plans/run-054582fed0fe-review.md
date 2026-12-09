# Review of run 054582fed0fe — release v2.6.0

Written by the orchestration console from the `review` step, phase `dev`. Read-only
against the working tree: this step wrote this record and the run's register, and
nothing else. **Nothing was fixed, and no approval is recorded.**

**Object under review.** Branch `task/orchestrator-gui-v2.6.0`, implementation base
`c9d96be`, head `85eed1b`, worktree clean (`git status --porcelain` empty).
`git diff c9d96be..HEAD`: 51 files, +4726/−507, 17 commits — thirteen increments
(`W0`, `W1a`, `W1b`, `W1c`, `W2`…`W10`), two carrier commits, one plan commit, and
`eafc0f4`, which this step did not author (see `RD-498`).

**Approved plan.** [`run-054582fed0fe-plan.md`](run-054582fed0fe-plan.md), §2
(increments), §4 (the authority write), §5 (per-increment acceptance checks), §9
(the defect classes), §10 (what it does not claim).

**Independent roles.** Two generic subagents were dispatched, each given its role
id, its scope and its exact profile path in this worktree, and each instructed to
read `AGENTS.md` and that profile before acting: `tester` (`agents/tester.md`,
`## Tester verification contribution`) and `itso` (`agents/itso.md`,
`## ITSO security review contribution`). Both read-only; neither wrote a file or
changed git state.

**Host of every reading below.** Linux over 9p, CPython 3.14.10, `sqlite3` 3.54.1,
no `pytest`, no Oracle driver, mode bits reading `777`/`0700` whatever a file says
(`RS-400`). A census, never the release's verdict.

---

## 1. Verdict

**Not approved.** Ten of the thirteen increments meet the acceptance checks the
plan states for them, measured. Three do not (`W4`, `W5`, `W10`), and eleven
blocking findings stand (`F1`…`F11`, §4). Every one is a defect the `implement`
step can fix within the approved plan, and each is an instance of a class the
plan's own §9 names: a `*Check:*` the landed text cannot pass, a carrier figure
reproduced by no row, a planted control that cannot redden, and a dormant document
asserting what its own table denies.

Two things this review does **not** find: no regression (§6), and no problem with
the increment order or the operator's priorities — `R-OG-22.1` is genuinely fixed
on the served page, `R-OG-22.3`, `R-OG-17.1`, `R-OG-20.5`…`20.7` and `R-OG-21` all
behave as the clauses ask when driven by hand (§2, `W2`, `W8`).

---

## 2. Per-increment state

| Increment | Clause | Verdict | The evidence |
| --- | --- | --- | --- |
| `W0` | `R-OG-22.4` | pass, with two planted rows that cannot redden (`F9`) | `test_web_controls` 13 `OK`; `CONTROL_ALLOWLIST = {}`, `ALLOWLIST_SIZE = 0`; nine page rows against an independent literal; a planted `<button>` and a planted `inert-control` span each raise the measured count |
| `W1a` | `S1-50`…`S1-56`, `R-A-61`, `R-A-62` | pass | `S1` to `S1-56`, `R-A-62` present in §11.10, Part D's `D.17`…`D.23` landed, `LAST_S1_ITEM = 56`, `LAST_REQUIREMENT = "R-A-62"`; `test_spec_truthup` 44 `OK` |
| `W1b` | the pin pair | pass | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, measured on the committed text; `pins.verdict()` = `pinned`; `test_spec_blob_pin` 23 `OK` |
| `W1c` | `R-A-24`, `S1-54` | pass, and non-vacuously | `display_columns("e\u0301"*2) = 2` where `len = 4`; closing pair 59 + 38 columns; `_ordinal` outside `1..999` → `-`; ` (recommended)` stripped after masking; a control or bidi character still renders `?`; `test_orchestration_questions` 45 `OK` |
| `W2` | `R-OG-22.1`, `22.2` | behaviour pass, **acceptance evidence absent** (`F5`) | zero `inert-control` on all nine served pages, one `dialog id="confirm"` per acting page, no `type="password"`, `app.js` announces a missing dialog instead of returning silently — but `bridge.provider_choice` is referenced by no row |
| `W3` | `R-OG-22.3` | pass, one planted row weaker than the plan (`F9`) | zero `white-space: nowrap`, zero `text-overflow: ellipsis`, one `overflow-x` carrier; `p, li, td, th` and `pre` carry the wrap rules; no `min-width` above 320 px |
| `W4` | `R-OG-17.1` | **fail** (`F6`) — admission limb passes | `GET` on the usage route → `405` with `Allow: POST`; a `POST` without `confirm` admitted for `usage` and only `usage`; the closed mutating set still equal. The per-provider "which form works" record the clause's Check requires is absent |
| `W5` | `R-OG-20.5` | **fail** (`F1`, `F2`, `F3`, and `PROVIDER_MODEL_COMMANDS`) | the catalogue, the combo box, the datalist, the reading time and the agent-change reload all pass; the posted-value refusal exists only at the CLI attempt, and the listing child records no exit status and is not resolved absolutely |
| `W6` | `R-OG-20.7` | pass | one nullable `role_choices` with `json_valid`, `NULL` never `{}`, `--role` validated against `agents/*.md`, the role block in `step_prompt`, `table.role-pairs` under the step table; `test_orchestration_choices` 31 `OK` |
| `W7` | `R-OG-20.6` | pass | one `<details>` with no `open`, `<summary>` carrying the count, `summary` in the focus and 24 px rules with both pinned regexes moved |
| `W8` | `R-OG-21`, `R-A-61` | behaviour pass, two limbs unmet (`F4`) | refusal order dirty → running → name → fetch; one-line refusals naming no path; 22 items `OK`; the branch recorded with its provenance and checkout, the run page and the launch field wired |
| `W9` | `R-OG-16.5`, `R-OG-12.8` | pass, measured end to end | a paused run with a stale worker reads `stopped` with the store's digest unchanged; one `stop` → one `audit` row; an emptied `PATH` still renders seven cards, "Not installed" with where and how, and no `<meter>` |
| `W10` | the carriers and the gate | **fail** (`F7`, `F8`) | the gate modules are green and reproduce; the carrier literals and the floor did not move, the `v2.5.0` record was rewritten with this run's counts, and the note publishes a `Ran` its own release document calls owed |

---

## 3. The contributions of the two independent roles

Both sections are as delivered, condensed only where a table repeated a command
already stated. The full text is in this step's console transcript.

### Tester verification contribution

Measured suite at head, the invocation the plan does not state but this host
requires (`tests/` carries no `__init__.py`, so `-t .` makes `discover` refuse its
start directory, and without the redirect the run blocks in
`test_acpgen_selection.InteractiveTests`): `Ran 2043 tests in 228.236s`,
`FAILED (failures=58, errors=1, skipped=4)`. The same profile as the base
(`58/1/4` at `c9d96be`), 86 more items executed. Every module the note's census
table states reproduces count for count; the authority blob reproduces
byte-identically.

Defects it raised, all reproduced by this step:

1. `agents/tester.md` is modified inside the range (`eafc0f4`) although the request
   and plan §1 place it out of scope, and the check the plan says asserts it does
   not exist (`grep 'tester.md' tests/*.py` → nothing).
2. `bridge.provider_choice` — the write path behind the operator's first priority —
   is referenced by no test at all.
3. The `W4` sidecar write carries no `O_NOFOLLOW`/`O_EXCL`, and the sidecar sits
   inside the state root, against the plan's sentence.
4. A posted model outside the measured catalogue is not refused by the web launch.
5. `PROVIDER_MODEL_COMMANDS` still carries seven rows and "Test" spawns
   `claude|codex|vibe|qwen|kimi|antigravity models`, the six the plan forbids.
   Inherited from the base, unmet as a release criterion.
6. The name is validated by a module regex, never by `git check-ref-format`.
7. The carrier literals did not move, the floor stayed `1959`, and the `v2.5.0`
   note and release record were rewritten with this run's counts.
8. The note publishes `Ran 1959` while the release document says the verdict is
   owed.
9. The note claims three governance landings; two of the three files did not
   change in this range (`3f29e34`, one commit, precedes the base).
10. `RS-398`'s anchor is stale: `server.py:1067-1082` is the usage renderer at this
    commit, the questions block is at `:1285-1303`.
11. The release document prints its `RS-410` bullet twice.

Vacuous or unfalsifiable checks it named, and this step confirmed: the `W0`
planted `<button>` and inert-span rows hand the census a body it can never be
given (`tests/test_web_controls.py:318-330`); `VERBS_BY_ROUTE` has no equality row
against the route table (`:101-109`); the planted `nowrap` row never runs the scan
over the planted text (`tests/test_web_hygiene.py:574-576`); a census row compares
a `def test_` count and never the `OK` it prints
(`tests/test_carrier_figures.py:113-121`).

Measured figures it could not reproduce: the register's `Ran 2015` and `Ran 1957`
(the tree now collects 2043, and the register's own §9 says no full run was
published); the note's `Ran 1959`; the register's EN/FR line counts (852 and 764 at
this head, recorded as 850 and 762); `RS-386`'s `sqlite3` 3.50.4 (this host reports
3.54.1, i.e. the reservation's reopen condition is met).

### ITSO security review contribution

Blob re-pin record: `git rev-parse HEAD` = `85eed1b`; the authority at `2bdbf77` =
`9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116`, 4993 lines;
differs from the `S1-49` pin (`1264d59`, `6bb59f0a…a60bf4`, 4709 lines). The write
touches the security clause set (`R-A-24`, `R-A-32`, `R-A-58`, `R-A-59`, `R-A-60`,
`R-OG-8.1`, and the two new requirements), so no earlier verdict carries over.

Clause set at the new blob: no amended clause lowers an existing control — the
`R-OG-8.1` closed set grows from three actions to seven *and* gains a
both-directions equality Check, which strengthens it. Two clauses admit hazards
they deny: `R-A-59`/`S1-50` calls the load-time sources "uncredentialed" while one
of them is `claude -p /usage`, a billable turn the run's own `RS-384` records; and
`R-A-24`/`R-A-32`/§2 claims the block "masks only the characters that can reorder a
row" while printable RTL letters and combining marks still reorder and overprint.

Code findings, by severity (blocking = a confirmed defect or a pinned Check the
tree fails; advisory = recorded, not a blocker in `dev`):

| id | class | file:line | failure mode |
| --- | --- | --- | --- |
| `IT-01` | blocking | `bridge.py:1339-1372`, `:1375-1406` | `R-A-62`: no exit status in the sidecar, and a non-zero exit's stdout is parsed as models and overwrites the previous catalogue |
| `IT-02` | blocking | `bridge.py:1347-1358` | `R-A-62`: the listing child is spawned as a bare `PATH` name, not an absolute executable |
| `IT-03` | blocking | `delivery.py:104-114`, `:208` | `R-A-61` names `git check-ref-format --branch`; the tree carries a regex, and a trailing-dot name reaches `git checkout -b` |
| `IT-04` | blocking | `delivery.py:186-208` | `R-A-61`'s concurrency Check cannot redden: the second simultaneous creation passes, and the row is proved by `running_fn=lambda: True` |
| `IT-05` | blocking (clause text) | `bridge.py:199-207`, `:1233-1240` | the load-time read runs a billable credentialed turn on every `/providers` load, in a clause that calls its load-time sources uncredentialed |
| `IT-06` | blocking | `views_json.py:439-450`, `backends.py:80-83` | the catalogue `kind` reaches a file name unchecked, so a `..\..\` kind reads outside `<root>/catalogue/` on the Windows gate host |
| `IT-07` | advisory | `bridge.py:1182` | no `O_NOFOLLOW`/`O_EXCL`; a predictable `.tmp` |
| `IT-08` | advisory | `bridge.py:1362`, `:1110` | `communicate()` reads stdout unbounded |
| `IT-09` | advisory | `bridge.py:1218-1264` | the read runs inline on a single-threaded server, stamped after the spawn; no concurrency cap |
| `IT-10` | advisory | `delivery.py:196` | `git fetch origin` is not refspec-scoped and carries no `--no-tags` |
| `IT-11` | advisory | `views_json.py:59-61` | `GET /api/runs{,/{id}}` projects `checkout`, the operator's absolute worktree path |
| `IT-12` | advisory | `state.py:840-844` | a refused run insert leaves a created, checked-out branch with no run |
| `IT-13` | advisory | `bridge.py:1436-1466` | the provider sidecar is written before its `audit` row, in two transactions |
| `IT-14` | advisory | `bridge.py:1375-1390` | `agent_catalogue(refresh=False)` would spawn despite its own docstring (unreachable today) |
| `IT-15` | advisory | `bridge.py:269` | `AUTO_SOURCES` is declared as what a load reaches and gates nothing |
| `IT-16` | advisory | three modules | the branch-name predicate exists three times with three strictness levels |
| `IT-17` | advisory | `delivery.py:104-114` | `task/x.` is refused only by `git checkout -b`, i.e. by the child's stderr |
| `IT-18` | advisory | `server.py:1676-1684` | the confirm-free route's only gate is a client-supplied `Host`/`Origin` pair; no peer-uid comparison |

Verified sound, so the record is not one-sided: the confirm-free read is `POST`-only
and `405` on `GET` with `Allow`, is not reachable cross-origin (a non-safe method
without `Origin` is refused, a foreign `Origin` is refused, `Host` must equal the
bound authority), and the bypass is scoped to one action name rather than one verb;
the catalogue child's constant argv, no-shell spawn, `DEVNULL` stdin, minimal
environment and 10 s kill are right; the branch refusals and their order are the
clause's; the provider `use`/`mode` sidecars are console-owned, `0600`, credential
free and one `audit` row each; every interpolated value in the new markup passes
through `html.escape`, `app.js` has no `innerHTML` sink, and the CSP and header set
is byte-identical to the base; the diff commits no credential, token or private
path.

**ITSO verdict at the blob: withheld.** Under `agents/itso.md` §3 and §5 there is
no "approved with open findings" state. `RS-414` stays owed, and this review
records it as `RS-431`.

---

## 4. Blocking findings, each with its fix

| id | Clause | What is wrong, at `85eed1b` | Fix |
| --- | --- | --- | --- |
| `F1` | `R-OG-20.5`, `D.19` | the served launch never consults the measured catalogue: `bridge.launch` (`bridge.py:821-890`) validates phase, choices format, roles, spec and branch only, so a posted model outside the list answers `200` and creates a run; `backends.select_model` runs only on the CLI path (`__main__.py:457-459`). The `*Check:*` — "a posted value outside the list answers `400` naming the model with the `runs` count unchanged" — fails, and the shipped row (`test_web_launch.py:323-331`) asserts the helper, not the launch | refuse the posted pair in `bridge.launch` against `backends.catalogue_models`, `400` naming the model, before any child, and add the posted-value row |
| `F2` | `R-A-62`, `D.19` | no exit status is recorded (`grep exit_status orchestration/` → nothing) and a non-zero exit's stdout becomes the model list, overwriting the previous catalogue (`bridge.py:1339-1372`, `:1375-1406`) — both closing `*Check:*` limbs fail | record `returncode` in the sidecar; on a non-zero exit return the previous catalogue and a reason, writing no model list; add the two paired rows |
| `F3` | `R-A-62` | the listing child is spawned as the bare name `opencode` and resolved through `PATH` (`bridge.py:1347-1358`), while the clause says "resolves its executable to an absolute path" — the tree owns the resolver (`views_json.detect_cli:225-253`) and does not use it | resolve absolutely, require a regular file with no group/other write bit, refuse with a sentence, and assert a shadowing stub |
| `F4` | `R-A-61`, §11.10 | `git check-ref-format --branch`, which the clause names, is run nowhere; `task/a.`, `task/a//b` and `task/a/.b` pass `_refusable_branch_name` (`delivery.py:104-114`) and reach `git checkout -b` (`:208`), where the refusal becomes the child's stderr. Its concurrency `*Check:*` is proved by a stub flag (`test_orchestration_task_branch.py:165-170`), not by two creations | run the child as the clause says (or amend the clause to the predicate the code carries), extend the pre-child predicate, and make the concurrency row two real creations |
| `F5` | `R-OG-22.1`, `R-OG-22.4`, plan `W2` | the release's first priority has no acceptance test: `provider_choice` is referenced by no row, and the census asserts that a control names a resolvable route, not that its handler acts. The plan's W2 checks — each verb against a stub service, the card change, one `audit` row, the six zones, the verbatim confirm sentence, focus return — are all uncovered | one row per provider verb through `bridge.handle` against a stub service, asserting the request, the sidecar, the single `audit` row and the card change; and the service-stopped sentence |
| `F6` | `R-OG-17.1`, `D.18`, plan `W4` | the per-provider record of which of the three forms works is absent from the note and the release document, though the clause's `*Check:*` says "the note carries one row per provider naming the form that worked", and the plan asks for a measured seven-row table | measure it on this host and add the table to the note, one row per card |
| `F7` | plan `W10`, §9 row 1 | the shipped `v2.5.0` record was rewritten with this run's counts: `docs/tasks/orchestrator-gui-v2.5.0.md` and `docs/releases/v2.5.0.md:89` now state `test_web_launch` 30, `test_orchestration_questions` 45, `test_web_hygiene` 48, `test_web_routes` 34, `test_web_usage` 51, `test_orchestration_choices` 31 — figures never true of v2.5.0. `RD-486`'s premise was that `W10` re-homes them; `RD-495` declined | restore the `v2.5.0` figures exactly, and move `test_carrier_figures`' three document literals and this branch's counts into the `v2.6.0` carriers |
| `F8` | plan `W10`, §9 row 13 | the note states "The gate's verdict for this release is `Ran 1959`, `OK (skipped=6)`" (`orchestrator-gui-v2.6.0.md:127-131`) while the release document calls the verdict owed (`v2.6.0.md:89`), the register says no `Ran` is published (`:169`), and this branch collects 2043 | state the floor as `1959`, last measured at `v2.5.0`, and this release's verdict as owed — one sentence, no borrowed `Ran` |
| `F9` | plan §9 rows 3–5, `R-OG-22.4` | three planted rows cannot redden: the `W0` census is handed a planted body it can never receive (`test_web_controls.py:318-330`), `VERBS_BY_ROUTE` has no equality row against the route table (`:101-109`), and the planted `nowrap` row never runs the scan over the planted text (`test_web_hygiene.py:574-576`) | route each planted body through the census function it claims to test, and assert `VERBS_BY_ROUTE` equals the mutating rows in both directions |
| `F10` | `R-OG-20.5`, security | `views_json.catalogue` (`:439-450`) and `backends.catalogue_path` (`:80-83`) interpolate `kind` with no membership check, so `GET /api/catalogue/..%5C..%5Cx` reads and parses JSON outside `<root>/catalogue/` on the Windows gate host; `_safe_component` (`:797-803`) exists and is unused there, and `catalogue_action` (`bridge.py:1409-1424`) refuses `/` and a leading dot only | validate `kind` against the closed agent set on both the read and the write path, with a planted `..\..\` kind answering `400` |
| `F11` | plan §1 | the plan says no write to `agents/product_designer.md` or `agents/tester.md`, "asserted by a check"; `agents/tester.md` is modified by `eafc0f4`, and no check exists (`grep 'tester.md' tests/*.py` → nothing) | add the row that asserts both files are unchanged against the implementation base, and record `eafc0f4` for the operator (`RD-498`) |

`IT-05` is recorded as a reservation (clause text, `RS-420`), not as a defect: it
is a hazard the amendment admits, and closing it is a further write plus an
operator decision, exactly what `RS-384` already holds open.

---

## 5. Non-blocking observations

- `PROVIDER_MODEL_COMMANDS` still carries seven rows and "Test" spawns six
  subcommands that do not exist on this host (`bridge.py:223-231`). Inherited from
  `c9d96be`; the plan's W5 names it a release criterion (`RS-435`).
- The sidecar write is `O_WRONLY|O_CREAT|O_TRUNC` on a predictable `.tmp`, the read
  runs inline on the serving thread with no concurrency cap, and `communicate()`
  reads stdout unbounded (`IT-07`, `IT-08`, `IT-09`, `RS-424`).
- `git fetch origin` is not refspec-scoped (`IT-10`, `RS-425`).
- `GET /api/runs{,/{id}}` projects the operator's absolute `checkout` path
  (`IT-11`, `RS-426`).
- The register's EN/FR line counts read 850 and 762; the working texts are 852 and
  764 at this head (`RD-494`'s choice has no regenerating row, `RS-437`).
- `RS-398`'s anchor no longer resolves to the questions block (`RS-438`).
- The release document prints its `RS-410` bullet twice
  (`docs/releases/v2.6.0.md:119-122`), and `tests/test_web_controls.py:96-102`
  repeats its own comment block. Cosmetic, in a carrier the tester signs.
- The note's census table omits 28 of 72 modules — including every module that is
  red here — while calling itself "the census of this run" (`RS-436`).
- `RS-386`'s reopen condition is met on this host (`sqlite3` 3.54.1): the
  reservation may close.
- `3f29e34`, `78fba8d`, `eafc0f4` are on the branch but are not increment commits,
  so the tally is 13 increments against 13 increment commits, not 17 commits.

---

## 6. Regressions

**None attributable to the diff.** Measured independently by both roles, with the
same profile as the base:

| Reading | Figure | Provenance |
| --- | --- | --- |
| Base `c9d96be` | `Ran 1957`, `FAILED (failures=58, errors=1, skipped=4)` | the register's §6, re-read |
| Head `85eed1b`, this step | `Ran 2043`, `FAILED (failures=58, errors=1, skipped=4)` | `python3 -m unittest discover -s tests < /dev/null`, CPython 3.14.10 over 9p, 227.719 s |
| Head `85eed1b`, tester | `Ran 2043`, `FAILED (failures=58, errors=1, skipped=4)` | same command, 228.236 s |

The failure count is the host in both readings, and 86 more items execute. Every
module that reddens is a host family the base already carried — an absent Oracle
driver, an absent `DISPLAY`, mode bits read `0700`, an `AF_UNIX` endpoint under
`XDG_RUNTIME_DIR`, a service that binds on this interpreter. The two modules the
diff touches that carry host failures (`test_web_security`, `test_web_service`)
pass the rows the diff moved.

The plan's literal command does not start on this host: `discover -s tests -t .`
raises `ImportError: Start directory is not importable`, because `tests/` carries
no `__init__.py`; and without `< /dev/null` the run blocks in
`test_acpgen_selection.InteractiveTests`. Recorded as `RD-503`.

---

## 7. What the next attempt must do

1. `F1`…`F11`, each with the row the plan named, and the suite re-measured at the
   new head with its provenance beside the figure.
2. Re-issue the ITSO verdict at the amended blob, or land the clause-text fixes
   (`IT-05`, and the mask claim of `R-A-24`/`R-A-32`/§2) in a further `S1` item and
   re-pin.
3. Keep the thirteen increments, their order and their commit granularity: nothing
   in this review asks for a rewrite, and the delivered behaviour is right where it
   is measured.

---

## 8. Consultations of this step

| Role | Contribution |
| --- | --- |
| `tester` | The measured suite at head, the per-increment verification table, eleven defects, three regressions reviewed (one unattributable new red in `test_suite_size`, not in the diff), ten missing-evidence rows, eight vacuous-check rows, and eight published figures re-measured |
| `itso` | The blob re-pin record, the amended security clause set judged item by item, eighteen code findings, the soundness record, the withheld verdict at `2bdbf77`, and seventeen reservations `RS-416`…`RS-432` |
| `review` (this step) | The reconciliation against the plan, `F1`…`F11`, the re-measurement of the suite, of the blob, of the carrier literals, of the id sets, and of every figure the note publishes; `RD-497`…`RD-504`; `RS-416`…`RS-439` |

No required role is missing. `operator_delegate` was not consulted: phase `dev`,
`agents/team_lead.md` rule 10, and no `OD` is open.
