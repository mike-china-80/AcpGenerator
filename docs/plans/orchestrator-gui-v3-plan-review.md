# Plan-review — orchestrator GUI web console, run `174c396c2829` (component v2.0 → v2.1)

| Key | Value |
| --- | --- |
| Status | **Plan of record after review**, plan-review step, phase **`dev`**, prepared **read-only**. **Supersedes** [`orchestrator-gui-v3-plan.md`](orchestrator-gui-v3-plan.md) wherever the two differ (§2). The console owns approval and every step transition; nothing here authorises implementation. |
| Subject of review | the draft plan committed as `53e9050` (branch `task/orchestrator-gui`, base `61122b2`), for request: implement `spec/orchestrator_gui.spec` (component v2.0), apply the operator answers, reuse the committed plan work, deliver fast in small increments |
| Consultations | **ten seats in two waves**, all read-only, all at `53e9050`: wave 1 `team_lead`, `analyst`, `spec_specialist`, `architect`, `itso`; wave 2 `dba_dwh_specialist`, `developer`, `product_designer`, `tester`, `documentalist`. `operator_delegate`: **no seat**, no OD open. Nested delegation is unavailable to `team_lead` in this client, so its assignments were dispatched from the primary thread. |
| Recorded input reused | [`-v3-contributions.md`](orchestrator-gui-v3-contributions.md) (108 findings), [`-v2-plan-review.md`](orchestrator-gui-v2-plan-review.md), [`-v2-plan.md`](orchestrator-gui-v2-plan.md) — not re-derived; each seat reviewed the draft **against** its own recorded findings |
| Blobs (measured this step) | component `2f38e053c3b6ccc497aa1c5891f9262e70890e75333aa45938d9633256e4374c` / 268 lines / 49 items / 49 `*Check:*`; authority `6a43e5a892e7e6f39fcf720a70e43e24fe853c32161bdd51524a57d61aa70e0f` / 3753; both unchanged by this step |
| Guards measured this step | eleven guard modules named in `§8`, `.venv/Scripts/python.exe -B`, CPython 3.14.10, `sqlite3` 3.50.4, cwd `tests/`, commit `53e9050`, skip set ∅ → **Ran 231 tests, OK, exit 0, 38.292 s**. Nothing wider is claimed; the full suite is the operator's measurement, not re-run here. |
| Decisions and reservations | all rows live in [`docs/tasks/run-174c396c2829-decisions.md`](../tasks/run-174c396c2829-decisions.md): `RD-01`…`RD-19`, `RS-01`…`RS-24`. Rule 10 carrier. |
| Language | committed content English (`AGENTS.md`, "Language"); the operator-facing block (§10) is French |

---

## 1. The review's verdict, and what it changes

**All ten seats accept the draft with conditions; none rejects it; none needs an operator decision.** The scope, the order and the evidence model hold. What does not hold is a set of plan-level defects that would each ship a check that cannot fail, an increment that cannot be built as written, or a record that contradicts itself. They are corrected here, not waived.

Six of them change the shape of the plan and are worth reading before the increments:

1. **The first runnable preview is five landings away, not two.** `T1`, `T2a`, `T2b`, `W1a`, `W1b` — roughly 3.75 working days at the developer's own estimates. The plan now says so, splits `T2` so the first landing needs only the loci it uses (`D-30`), and names `L1 = W1a + W1b` as the cycle's minimum deliverable with one landing, one owner, one preview and the seeder inside it (`D-29`, `RD-14`).
2. **Two read paths write.** `views.status_lines(store, run_id, recover=True)` is the default, and `orchestration/mcp.py:168,240` call it without the flag, so a mirrored status of a `running` run takes a lock and mutates the store — measured by the DBA as a changed `sha256` plus a created `.lock`. The mirrors now pass `recover=False` and the opener refuses `recover`/`lock` instead of raising `AttributeError` (`D-35`, `RD-18`).
3. **The CSP literal was a control in name only.** The only delivered literal is `default-src 'none'` (`acpgen/gui.py:85`), which admits no stylesheet, script or poll: the "byte-exact on every response" check would have passed on a page that cannot render. The console now pins its own literal at `T1` (`D-31`, `RD-15`).
4. **`Origin` on every request was unbuildable.** The draft refused an absent `Origin` on every request while `R-OG-8.5` requires same-origin only on **state-changing** routes, so `curl /` was a `403`. `Host` is mandatory, `Origin` is checked when present and required only on non-safe methods (`D-32`, `RD-16`).
5. **The rotation refusal was keyed on the wrong column.** `runs.paused` is reset to `0` when a run finishes (`orchestration/state.py:804`), so "409 while any run is unpaused" refuses forever on this store. It now keys on `Store.running_attempt_ids()` (`D-37`, measured present at `state.py:806`).
6. **One authority-path literal, not two.** `orchestration/delivery.py:43` and `orchestration/transcripts.py:61` both define one; `pins.AUTHORITY_PATH` becomes the single literal and both sites alias it, superseding the draft's `D-09` and the previous cycle's reading (`D-33`, `RD-17`).

Everything else is a correction of a check, an id, a count, a citation or a carrier — enumerated by seat in §8 and by decision in §4. **Nothing in this cycle is a critical finding.** The security verdict stays **`WITHHELD`** at the authority blob and is a reservation (`RS-14`), not a gate this step waits on: in `dev`, §21's preamble and `S1-29` make it a `prod` gate. `R-A-33` — which the draft cited as the dev rule — is the monitoring pointer and is cited correctly here.

---

## 2. Delta against the draft (the draft is superseded wherever it differs)

| # | The draft said | This record says | Forced by |
| --- | --- | --- | --- |
| 1 | "the first thing a person can run is two landings away"; nine increments, ten rows | **five landings**, ~3 days; **`L1`** is the minimum deliverable, `W2`…`W10` reserved if the cycle stops; **sixteen** artefacts (`T1`, `T2a-1`, `T2b-1`, `L1`, `W2`…`W8`, `T2a-2`, `T2b-2`, `W10`, `T3`, `W11`) | `OG4-TL-05`, `OG4-AN-04`, `OG4-DEV-05`, `RD-14` |
| 2 | `T2a` is one act of twelve loci before the code | **`T2a-1`/`T2b-1` before `L1`**, `T2a-2`/`T2b-2` after, one gate row per blob | `OG4-TL-05`, `RD-13` |
| 3 | `W1a` and `W1b` never fold | two **commits**, one **landing**, one owner, one preview — the refusals stay provable in isolation | `OG3-AN-08` kept, `OG4-DEV-05` adopted |
| 5 | "`Host`/`Origin` absent → `403` before routing" on any request | `Host` mandatory and equal to the bound authority; `Origin` checked when present, required only on non-safe methods | `OG4-DEV-01` vs `R-OG-8.5` |
| 6 | two CSP literals, the console's "delivered literal byte-compared" | the console pins **its own** literal at `T1`; `acpgen gui`'s `default-src 'none'` stays untouched; a planted-loss control reddens | `OG4-ITSO-01`, `OG4-AR-04`, `OG4-PD-02` |
| 7 | `pin` constants move to `pins.py`; the authority literal **stays** in `delivery.py` | **one** literal: `pins.AUTHORITY_PATH`; `delivery.AUTHORITY_SPEC_PATH` aliases it; `transcripts.py:61` folds in | `OG4-AR-05`, `OG4-DEV-04`, measured twice |
| 8 | `W2`'s redaction guard plants a sentinel "through the writer" | the writer masks before writing, so that proves the writer: a **read-side** fixture writes the line directly on disk, and the served body must show `***REDACTED***` | `OG4-TS-04` |
| 9 | rotation `409` "while any run is unpaused" | `409` while `Store.running_attempt_ids()` is non-empty; the dry run stays the default; a rotated transcript still reads; a second rotation never overwrites | `OG4-DBA-01`, `-06` |
| 10 | `W8` covers `13.3` (list) and `13.4` (selection) and asserts "the list is identical before and after a Stop" | `13.3` and `13.4` are **refused**: no model store exists in `orchestration.state` (tables: runs, steps, attempts, agents, tokens, sandboxes, run_env, questions, question_options, audit); a refused control's behaviour is asserted by **no** check | `OG4-PD-04`, `OG4-DEV-09`, measured |
| 11 | the `.lock` instrument is the literal `28 → 28`; store figures frozen (`attempts 14`, `66` transcripts, "~90 % unreferenced") | the instrument is self-measuring on a seeded root with a paired `recover=True` control; figures at this commit are `attempts 15`, `67` transcripts, **73.0 %** unreferenced | `OG4-TS-03`, `OG4-DBA-03/04`, measured |
| 12 | "eleven guard modules → `Ran 231`", no module list, no exit status | the eleven modules are named, with interpreter, cwd, commit, skip set ∅ and exit 0 (§8) | `OG4-TS-07`, `OG4-TL-07` |
| 13 | `RS-01`…`RS-13`; §8 asserts every row lives in the carrier | the plan carries `RS-01`…`RS-24`; `RS-14`/`RS-15` included; each row one blocked-word code where the host cannot measure | `OG4-TL-03`, `OG4-TS-02`, `OG4-AN-07` |
| 14 | §12: "Rien n'est renvoyé au pupitre" | three questions are recorded in the carrier (`RD-03`, `RD-05`, `RD-09`); none blocks and none is an OD | `OG4-TL-08` |
| 15 | `T1`'s predicate: identifier count, mirrors re-bannered | also: each `§13` open point marked **decided** with its deciding act, one `Changelog: v2.1` entry, `Part A §20 V1` → 0 and `Part B §20.1 V1` → 1, one `*Check:*` per item, ids unique | `OG4-SS-01`, `-08` |
| 16 | `T2b` "green" on six tests | green **and `skipped=0`**: the pin test turns an unreadable commit into `skipTest` (`tests/test_spec_blob_pin.py:538,552`); `T2a`'s own commit is **red** on the pin by construction and is recorded as such | `OG4-SS-05` |
| 17 | `T2a` touches "three registers" in `test_spec_truthup.py` | **five** literals move in the same landing, `R-A-05`'s check becomes `→ 12`, and a **governance** row keeps the component version at `1.17.0` | `OG4-SS-02`, `-05` |
| 18 | the sweep lands after the last `spec/` write | after **`T3`**, the last write of the spec set, with a recorded selector and one notice line per carrier | `OG4-DOC-05` |
| 19 | `41 documentation carriers` | the count carries its selector; 39 files by the documentalist's selector, 30 naming the inner authority; the number is re-derived at `W11` | `OG4-DOC-02` |
| 20 | `W4`'s eleven rows, dimension strings from nowhere | the ten dimension names come verbatim from `docs/team-workflow.md` "Role gatekeeping" (lines 151–162) and `operator_delegate`'s `none — operator proxy` is a **declared** literal in the spec at `T1` | `OG4-AN-05` |
| 21 | eleven design checklist rows | **fourteen** rows state a property this cycle falsifies, `4.1.3` forbids the poll's `aria-live` region; both corrected at `W10` | `OG4-PD-03`, `-10` |
| 22 | counts: "nine seats", "nine increments", "eleven clause families struck", "nine provider items refused", "the other three `orchestration_*` → `404`" | ten seats, sixteen artefacts, **five** struck ids (`5.5`, `5.6`, `7.3`, `10.3`, `12.3`), **five** refused provider ids (`12.4`–`12.6`, `13.3`, `13.4`), **ten** non-mirrored tool names (`TOOLS` 14, `MUTATING` 7, mirrored 4) | `OG4-TL-07`, `-04`, `-06`, measured |

---

## 3. Where the seats disagreed, and how it is resolved

| Question | Positions | Resolution, and the rule that settles it |
| --- | --- | --- |
| Which CSP literal the console serves | `itso` and `product_designer` want a console-specific literal; `architect` says the delivered `default-src 'none'` cannot serve the page; the draft kept "byte-compare the delivered literal" | `D-31`: the console's own literal, pinned at `T1`, admitting the two same-origin assets and the poll, no wildcard, no `unsafe-*`, no `data:`, no nonce; `acpgen gui` untouched. Rule 1 + rule 2 + rule 3 all point the same way, and the measured literal makes the draft's check unfalsifiable |
| Does `Origin` belong on every request | `developer` reads `R-OG-8.5` as state-changing routes only; the draft (following a security reading) required `Host` **and** `Origin` always | `D-32`: `Host` always, `Origin` when present, required on non-safe methods. The spec's own sentence decides; the security property (no cross-origin write) is preserved and proved by `R4` with a positive control |
| Where the authority-path literal lives | `developer` and `architect`: one literal in `pins.py`, `delivery` aliases it. The draft `D-09`: the literal stays in `delivery.py` | `D-33`, architect ruling (rule 1): one literal at `pins.AUTHORITY_PATH`; Part B §20.1 `V4` pins the **value**, not the home, and is corrected at `T2a-2`. Two literals are measured today, which is what `V4` forbids |
| `W1a` and `W1b` folded or not | `analyst` forbade the fold (the refusal needs a commit with no listener); `developer` asked for one landing | both held: **two commits, one landing, one owner, one preview** (`D-29`) |
| Whether the reservation set is 13 or 15 rows | `team_lead`, `itso`, `analyst`, `dba` measured the carrier at 15 while §8 lists 13 | `D-46`: the plan carries every carrier row by id; the review adds `RS-16`…`RS-24` and maps each seat's local numbering onto them (carrier §2) |
| Who writes `T3` | `AGENTS.md` names the Documentalist for the end-of-run authority documentation; §5.1 assigns the write to `spec_specialist` | `D-47`: `spec_specialist` writes under the blob-pin procedure, content from `documentalist` — recorded as a reading, like `RS-13`; `agents/documentalist.md`'s "ten profiles" is corrected to eleven |
| Lane ownership | §5.2 gives `W1a` to lane A while `web/reader.py` sits in lane B; `W4`/`W8` write lane A's route table and assets | `D-38`: ownership is by **path**, one owner per path; page/asset files of an increment move to that increment's lane; the route table has one writer and route-adding increments serialise through it |

---

## 4. Decisions of record

`D-01`…`D-28` of the draft stand unless a row below amends them. `D-09` is superseded by `D-33`; `D-16` by `D-31`; `D-18` by `D-41`; `D-22`'s partition stands but is published per id (`D-39`).

| # | Decision | Rule or role |
| --- | --- | --- |
| `D-29` | `L1 = W1a + W1b` is the cycle's minimum deliverable: two commits, one landing, one owner, one preview, the seeder in its first commit; `W2`…`W10`, `T3` and `W11` return as `RS-20` if the cycle stops early; the estimate to first preview is stated (~3 days) | rule 7, rule 9; `OG3-DEV-11`, `OG4-DEV-05`, `OG4-AN-04`, `OG4-TL-05` |
| `D-30` | `T2` splits: `T2a-1` (§2 bullet and pointer, §4's eight modules, §22's minimum clauses) → `T2b-1` (re-pin) → `L1` → `T2a-2` (§10 item 2, the v1.4 annotation, the version trail, `V4`, the dead citations, `R-A-34`'s pointer) → `T2b-2` (re-pin). No clause struck; one gate row per blob | rule 11; `OG4-TL-05`, `RD-13` |
| `D-31` | CSP: the console serves `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`, pinned at `T1`, byte-compared on `200/403/404/405`, with a planted-loss control; no wildcard, `unsafe-*`, `data:` or nonce; `acpgen gui` keeps `default-src 'none'` | rules 1–3; `OG4-ITSO-01`, `OG4-AR-04`, `OG4-PD-02` |
| `D-32` | `Host` mandatory and equal to the bound loopback authority; `Origin`, when present, equal to the page's own origin; absent `Origin` admissible on `GET`/`HEAD`, refused on every other method; exactly three environment names read (`ORCHESTRATOR_GUI_BIND`, `…_ALLOW_DEGRADED_STORE`, `…_VERBOSE`), each literal-`1` only, each misuse a usage error **before bind**; `Allow` computed from the row's own method set | `R-OG-8.5`, `R-OG-9.1`; `OG4-DEV-01`, `OG4-ITSO-02`, `OG4-AR-06`, `OG4-TS-09` |
| `D-33` | One authority-path literal, `pins.AUTHORITY_PATH`; `delivery.AUTHORITY_SPEC_PATH` aliases it; `transcripts.py:61` folds into it; the manifest test asserts the defining-module set; no served module imports `delivery`; `Part A section 20 V4` in `delivery.py:64` corrected at `T2a-2` | rule 1; `OG4-AR-05`, `OG4-DEV-04`, `OG4-SS-06` |
| `D-34` | Custody by containment: one path constructor for the whole web tier from validated components, no route or asset resolves the state root, `..` refused (`404` with a benign positive control); the channel stays one declared `AF_UNIX` socket, the client probing with one connect and a short timeout; service absent → `503` with the store byte-identical; a second bind refuses | rule 1; `OG4-AR-01`, `-02`, `-06` |
| `D-35` | Read path: the nine-name opener exposes `recover`/`lock` as `WorkflowError` raisers; the four MCP mirrors pass `recover=False` literally; `read_tool` serves the four declared slugs and refuses every other name **before** touching the store; no module under `orchestration/web/` imports `state.Store`, calls `worker_lock`/`Store.lock`/`detect_agents`/`Store.write`; the gate corpus gains `F10`–`F13` (hot journal, unstamped store, concurrent writer past `busy_timeout`, absent file) | rule 1 + DBA; `OG4-AR-03`, `OG4-DBA-03/04/05` |
| `D-37` | Rotation: `409` while `Store.running_attempt_ids()` is non-empty, never on `runs.paused`; the dry run is the default and moves no byte; a rotated transcript still reads (the `.gz` fallback); a second rotation never overwrites an archive; the served transcript path passes `check_transcript_path` (a planted symlink → generic `404`); no route deletes or prunes | DBA + tester; `OG4-DBA-01`, `-06`, `-07`, `OG4-TS-07` |
| `D-38` | Ownership by path: one owner, one increment, no path in two lanes; page and asset files of an increment belong to that increment; the route table has one writer and route-adding increments serialise through it; `W7` spawns `[sys.executable, "-m", "orchestration", "start", <abs>, "--phase", <dev\|prod>, "--no-deliver"]` with `cwd=<workspace>`, `stdin=DEVNULL`, `env=minimal_env()`, then drains stdout/stderr to EOF and never waits | rule 1 + developer; `OG4-TL-01`, `OG4-AR-08`, `OG4-AN-03`, `OG4-DEV-03` |
| `D-39` | One `Covers` carrier per id, limbs qualified; `T1`'s allocation table lists all 18 minted ids with the increment that materialises each or "out of cycle"; the partition is published **per id** at 49 and at 63; each `R1`…`R22` names its proving increment and its owner | `OG3-AN-02`, `OG4-TL-04`, `-06`, `OG4-AN-03`, `OG4-DEV-08`, `OG4-TS-01` |
| `D-40` | `13.3` and `13.4` are refused (no model store), rendered as `refused` states naming the clause and the inert console command; no acceptance check asserts the behaviour of a refused control; the three absence states stay distinct and never merge | rule 3; `OG4-PD-04`, `OG4-DEV-09`, measured |
| `D-41` | Count protocol applied to this plan: the eleven guard modules named, interpreter, cwd, commit, skip set and exit status with every count; the `.lock` instrument self-measuring on a seeded root with a paired `recover=True` control; store figures re-derived at each landing (`attempts 15`, `67` transcripts, `73.0 %` unreferenced at this commit); a mode reading names its interpreter (`os.stat` 0666 under the Windows venv, `stat(1)` 777 under WSL) | tester + DBA; `OG4-TS-03`, `-07`, `OG4-TL-07`, `OG4-DBA-04`, `OG4-ITSO-11` |
| `D-42` | A check that cannot fail is a defect, not a bypass: `R18`/`R22` become one test with four legs (`UNMEASURED` + `1` → exit 1, zero `WARNING`, no socket; `DEGRADED` unset → exit 1; `DEGRADED` + `1` → exit 0, one `WARNING`, listener; planted `ENFORCED` → exit 0, zero `WARNING`); every "absent" assertion is paired with a control proving the subject was served; every path-scoped grep asserts its path set non-empty and its exit status; the never-committed list gains a git-side limb (`git check-ignore`, a tracked-file scan for the nine key names and eight shapes) | rule 2, rule 7a; `OG4-ITSO-03`, `-07`, `-08`, `OG4-TS-05` |
| `D-43` | Security records: `T2a-2` corrects `R-A-34`'s carrier pointer and names the file holding the six source rows; a pip-High acceptance carries identifier, component, version, landed blob, a UTC expiry and the earlier event; the KEV limb becomes `RS-19`; the `0600`-at-write refusal is proved with a planted `os.stat_result` (the technique exists), not reserved | rules 2, 6; `OG4-ITSO-05`, `-09`, `-10` |
| `D-44` | Every reservation whose evidence the host cannot produce names exactly one of `BLK-WEB-RENDER`, `BLK-POSIX-MODE`, `BLK-SIGTERM`, `BLK-IMAGE-PULL`, `BLK-EGRESS` in the row itself; the opt-in's "refused when containerised" limb is **dropped** with `RS-01` (no predicate, no image); the loopback refusal stays | rule 2; `OG4-TS-02`, `OG4-ITSO-04` |
| `D-45` | The correction sweep is `W11`, lands **after** `T3`, records its selector so its count reproduces, writes at most one `> Correction notice:` line per carrier and never re-points a corrected page; the `test_release_docs.py` citation assertion becomes path-bounded with a planted-violation control; `docs/releases/v2.3.0.md` takes one notice line | documentalist; `OG4-DOC-02`…`-05` |
| `D-46` | Carrier discipline: every `RD`/`RS` row is attributed to the Project Lead; the plan carries every carrier row by id (`RS-14`, `RS-15` included); §10's French block says "no OD opened; three questions recorded, none blocking"; the task note's `§9` register carries this run's rows; `R-A-33` is cited only as the monitoring pointer | rule 10; `OG4-TL-02`, `-03`, `-08`, `OG4-DOC-01` |
| `D-47` | `T3`: `spec_specialist` writes under the blob-pin procedure, content from the `documentalist`, the reading recorded like `RS-13`; `agents/documentalist.md`'s "ten profiles" corrected to eleven; `T3` names the two headings it updates and the note's Annex A carries the before/after blob pairs | `AGENTS.md`, `R-A-31`; `OG4-DOC-06` |
| `D-48` | Design carriers: one inline confirmation pattern (consequence, Cancel first in DOM and first focus, `Escape` bound, nothing autofocused, safe defaults); one 1 s same-origin poll repainting the steps region with `aria-live="polite"`, a real `<button aria-pressed>` pause, `<noscript>` refresh, no `http-equiv`; banner order store → pin → deferral, no banner when clean; `Not in this build` exactly once; one `this page is read-only in this build` line per `W1b` page; the `gui-root.md` extension's **eight** named items; `tests/test_web_accessibility.py` asserts the in-process set; `W4`'s ten dimension names from `docs/team-workflow.md` with `operator_delegate` declared; the fourteen checklist rows and `4.1.3` corrected at `W10` | rule 3; `OG4-PD-01`, `-03`, `-05`…`-10`, `OG4-AN-05` |
| `D-49` | Spec-act predicates: `T1` marks each `§13` open point decided with its act and adds one `Changelog: v2.1` entry; `Part A §20 V1` → 0 and `Part B §20.1 V1` → 1; `T2a-1`/`-2` state the exact `R-A-42…` set, the governance row at `1.17.0`, `R-A-05`'s `→ 12` and the five truthup literals; `T2b` records `skipped=0` and the three pin constants; `T2a`'s own commit is red on the pin by construction; `T1 §14` states that hub reads log to the process log only and the `audit` table is written only inside `W6`'s transaction; the ownership universe widens at `T2b-2` | spec gate; `OG4-SS-01`…`-05`, `OG4-AR-07`, `RS-21`, `RS-22` |

---

## 5. Reservations

The authoritative rows, with owners and reopen conditions, are `RS-01`…`RS-24` in [`docs/tasks/run-174c396c2829-decisions.md`](../tasks/run-174c396c2829-decisions.md) §2. The review adds `RS-16`…`RS-24` (channel, custody, UID-agnostic read, KEV limb, cut line, ownership universe, the dead `Part A §20 V4` pointer, the checklist rows, the documentation owed late) and maps each seat's local numbering onto the canonical set. `RS-09` stands closed as an event. No row lifts a critical finding, signs a security acceptance on the operator's behalf or claims a gate green.

---

## 6. The plan of record: artefacts, owners, order

`P` = `cd tests && ../.venv/Scripts/python.exe -B -m unittest`. Every store probe uses a seeded temporary root; the live `.acp-orchestrator/` is never opened read-write.

### 6.1 Artefacts and the cut line

| # | Artefact | Owner (lane) | Depends | The one thing it must prove |
| --- | --- | --- | --- | --- |
| `T1` | component text → **v2.1** (63 items / 63 checks, `## 14`, allocation table, mirrors) | `spec_specialist` (content `developer`, redaction `itso`) | — | `D-49`'s predicate: 63/63, unique ids, `§13` decided, one `Changelog: v2.1`, `Part B §20.1 V1` → 1, ownership test green |
| `T2a-1` | authority amendment, the loci `L1` uses: §2's bullet and pointer, §4's **eight** `.py` modules, §22's minimum clauses from `R-A-42` | `spec_specialist` | `T1` | each named locus differs; `^## 22.` one; no declared heading prefix; `DECLARED_HEADINGS` gains exactly one locator |
| `T2b-1` | re-pin to `T2a-1`; `pins.py` lands (the single `AUTHORITY_PATH` literal); the manifest test | `spec_specialist` | `T2a-1` | `PINNED_COMMIT`/`AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` agree; six spec tests green with `skipped=0`; `T2a-1`'s own commit recorded as red on the pin |
| **`L1`** | **`W1a` commit then `W1b` commit, one landing**: the read-only opener + store gate + reader differential, then the loopback page with the banner, the five headers, the CSP literal, the read-only line | `developer` (lane A), `tester` supports | `T2b-1` | `F1`…`F13` green; `mode=ro`/`query_only`; `recover=False` on every call and the paired `recover=True` control creating one lock on a **copy**; store `sha256`, `.lock` set and `attempts.status` unchanged after a full crawl; `Store(` count under `web/` = 0; no `urllib`; bind refusal with its loopback positive control; `Allow` per row class; exit 0 on clean shutdown and on `--help` |
| `W2` | status, phase, steps, transcript behind a pause control, the four MCP mirrors | `developer` (A) | `L1` | the four slugs `200`, ten non-mirrored names `404`; the **read-side** redaction fixture (`***REDACTED***` present, no suffix ≥ 4) with a positive control; the mirrors pass `recover=False` |
| `W3` ∥ `W4` | questions register and OD panel; the eleven profiles, the dimension names, the pin banner | `developer` (A) for `W3`, (B) for `W4` | `W2` | one ` (recommended)` marker at most; no answer control, no `/api/hub`; 11 ids equal `agents/*.md`; `operator_delegate` renders the declared literal; a perturbed copy of `old_spec/…` renders `pin: moved (re-pin required)` |
| `W5` | REST reads for machine consumers | `developer` (A) | `W3` | counts equal the console verbs; one masked stderr line per call and `audit` unchanged; no GET body matches `[0-9a-f]{64}` |
| `W6` | the host-side write service: rotation, run control, governed affordances | `developer` (C) | `W2` | one `Store` per mutation in `try/finally`, `worker_lock(run_id)`; audit + mutation + token spend in one transaction; service absent → `503` with the store byte-identical; rotation `409` on `running_attempt_ids()` with the two-root discriminating check; token never rendered |
| `W7` ∥ `W8` | flow launch after a confirmation; the seven provider cards and the Ollama card | `developer` (C) and (B) | `W6` | `W7`: the exact argv, `cwd`, `DEVNULL`, drained stdout, run id from the first line, two clicks → `runs` +1, a path outside `spec/` → one `Error: ` line and no run; `W8`: seven cards in fixed order, no key control, `***REDACTED***` only, `13.3`/`13.4` rendered `refused` |
| `T2a-2` | the rest of the authority: §10 item 2, the v1.4 annotation, the version trail, `V4`'s value, the 22 dead citations, `R-A-34`'s pointer | `spec_specialist` | `L1` (may run beside `W2`…`W8`) | each locus differs; the two historical `git show fed055d:` lines byte-identical; the truthup's five literals move; `RS-21` and `RS-22` close |
| `T2b-2` | re-pin to `T2a-2` | `spec_specialist` | `T2a-2` | as `T2b-1` |
| `W10` | the cycle's record: task note revised section by section, design registration, design pin, checklist corrections | `documentalist` (+ `product_designer` for the registration) | `L1`…`W8`, `T2b-2` | the note's `§9` carries this run's rows; the `gui-root.md` extension in the same commit as the page; fourteen checklist rows and `4.1.3` corrected; `RS-23`, `RS-24` close |
| `T3` | end-of-run authority documentation, two commits | `spec_specialist` writes, content `documentalist` | `W10` | the console surface in the authority's own voice, the host-service pointer, the Part C pointer, this cycle's pin and verdict discipline; gate and ITSO verdict re-issued at that blob |
| `W11` | the correction sweep, selector-bearing, after `T3` | `documentalist` | `T3` | the selector reproduces its own count; one notice per carrier; the path-bounded guard reddens on a planted `spec/…`-only body |

**Time to the first runnable preview:** `T1` ~½ d, `T2a-1` ~½ d, `T2b-1` ~2 h, `L1` ~2 d → **~3 working days**, against ~3.75 for the unsplit draft. The figures are the developer's estimates, not measurements.

**Dependency graph.** `T1 → T2a-1 → T2b-1 → L1 → W2 → {W3 → W5, W4, W6 → {W7, W8}}`; `L1 → T2a-2 → T2b-2`; `{L1…W8, T2b-2} → W10 → T3 → W11`. Layers: `L1` → `L2 {W2, T2a-2}` → `L3 {W3 ∥ W4, W6}` → `L4 {W5, W7 ∥ W8, T2b-2}` → `L5 W10` → `L6 T3` → `L7 W11`.

### 6.2 What may fold, and what may not

May fold without changing an id or a `Covers` cell: `W4` into `W2`, `W5` into `W3`. Must not fold: `W1a`+`W1b` (two commits, one landing), `W2`+`W3`, `W6`+`W7`, `T1`+`T2`, `T2a`+`T2b`, and `W10`/`T3`/`W11` into any increment — each carries a refusal or a blob whose isolation is the evidence.

---

## 7. Gates of record

No gate is green and this record claims none. Under rule 10 each verdict is a reservation (`RS-14` for the security one), not a stop. Each row names its owner and the blob it binds; §5 of the carrier carries the per-commit gate rows.

| Gate | Verdict, on what, at which blob | Owner | What closes it |
| --- | --- | --- | --- |
| **spec** | *accept with conditions*: `T1`'s predicate corrected (`D-49`), `T2b`'s `skipped=0`, `T2a` red by construction, the ownership universe at `RS-21` | `spec_specialist` | one row per write: `T1`, `T2a-1`, `T2b-1`, `T2a-2`, `T2b-2`, `T3` |
| **ITSO** | **`WITHHELD`** at `6a43e5a8…`/3753; `prod`-only gate (§21 preamble, `S1-29`); `RS-14` | `itso` | the verdict re-issued at each new authority blob; `RS-11`'s record or the operator's six-field acceptance; `RS-19` |
| **design** | *accept with conditions*: `D-48`, and **all four surfaces** named — `L1` (banner, read-only line), `W2` (poll, pause), `W4` (pin banner), `W6` (confirmation); `W5` is design-no-impact (§9) | `product_designer` | `T1`'s clause set, `L1`, `W2`, `W4`, `W6`, `W8`, `W10` |
| **verification** | *accept with conditions*: per-id partition (`D-39`), the gameable-check guards (`D-42`), the read-side redaction fixture, the named guard modules (`D-41`) | `tester` | `L1`…`W8`, `W11` |
| **documentation** | *accept with conditions*: `D-45`, `D-46`, `RS-24` | `documentalist` | `W10`, `T3`, `W11` |
| **data** | *accept with conditions*: `F10`–`F13`, the lock instrument, rotation on running attempts, the seeder; **no migration owed**; no DWH coupling | `dba_dwh_specialist` | `L1`, `W6` |
| **architecture** | *accept with conditions*: `D-33`, `D-34`, `D-35`, `D-38`; the frozen contracts unchanged | `architect` | `T1`, `L1`, `W2`, `W6` |
| **lead** | *accept with conditions*: this record; no OD open; three questions recorded and non-blocking | `team_lead` | the console's approval act |

---

## 8. Each seat: what it contributed, what it changed, and its verdict

| Seat | Recorded contribution reused | New findings this step | Disposition | Verdict |
| --- | --- | --- | --- | --- |
| `team_lead` | routing, the re-base findings `OG3-TL-01`…`-12` | `OG4-TL-01`…`-09`: lanes, gate rows, carrier divergence, refusal owners, time-to-preview, `Covers`, counts, §10 wording, re-base details | `-01`→`D-38`, `-02`→§5 of the carrier + `D-46`, `-03`→`D-46`, `-04`→`D-39`, `-05`→`D-29`/`D-30`, `-06`→`D-39`, `-07`→`D-41`, `-08`→`D-46`, `-09`→§2 rows 1/19 | accept with conditions |
| `analyst` | order, orphans `4.6`/`8.2`, the `4.2` restoration, the folds | `OG4-AN-01`…`-07`: workspace naming, `4.7`'s limbs, one carrier per item, cut line, dimension strings, amendment provenance, §8 completeness | `-01`→`D-36`, `-02`→`L1` cell + `D-39`, `-03`→`D-39`, `-04`→`D-29`, `-05`→`D-48`, `-06`→`D-46`, `-07`→`D-46`/`D-44` | accept with conditions |
| `spec_specialist` | the three acts re-anchored, `T1`'s predicate, `T2`'s loci, the test registers | `OG4-SS-01`…`-06`: `§13` undecided at v2.1, the minted namespace and the five truthup literals, one gate row per blob, the ownership universe, `skipped=0`, the dead `Part A §20 V4` pointer | `-01`/`-02`/`-05`→`D-49`, `-03`→§7 + `D-46`, `-04`→`RS-21`, `-06`→`RS-22` | disagree with §5.1 → corrected by `D-49`, `D-30` |
| `architect` | nine reader names, four slugs, channel, `pins.py`, `web`-before-`Store`, heading prefix | `OG4-AR-01`…`-08`: custody predicate, channel carrier, **the mirrors write**, CSP, the second authority literal, `Allow`, audit semantics, lane collision | `-01`/`-02`→`D-34` + `RS-16`/`RS-17`, `-03`→`D-35`, `-04`→`D-31`, `-05`→`D-33`, `-06`→`D-32`, `-07`→`D-49`, `-08`→`D-38` | accept with conditions |
| `itso` | the lift with residuals, the void-at-blob verdict, the opt-in's exact form, token custody, nine reservations | `OG4-ITSO-01`…`-10` plus `G-01`…`G-10`: CSP unfalsifiable, the three env names, the four-leg gate test, the containerised limb without a predicate, the `0600` proof, the header-name set, the git-side limb, key-absence subjects, `R-A-34`'s pointer, the KEV limb | `-01`→`D-31`, `-02`→`D-32`, `-03`→`D-42`, `-04`→`D-44`/`RS-01`, `-05`→`D-43`, `-06`→`D-34`, `-07`→`D-42`, `-08`→`D-42`, `-09`→`D-43`, `-10`→`RS-19` | accept with conditions; `WITHHELD` at the blob |
| `dba_dwh_specialist` | the store re-measured, `application_id`, `recover=False`, nine fixtures, rotation, the seeder | `OG4-DBA-01`…`-07`: the `paused` predicate, the CLI as reference, `F10`–`F13`, the locked read proven (sha + lock), `read_tool` closed set, rotation readability, transcript path check | `-01`→`D-37`, `-02`/`-03`→`D-35`/`D-36`, `-04`→`D-35`, `-05`→`D-35`, `-06`/`-07`→`D-37`; figures→`D-41` | accept with conditions |
| `developer` | the eight modules, `views.py` single writer, the bind shape, the scan allowlist, the stopping rule | `OG4-DEV-01`…`-09`: the `Origin` impossibility, the seeder in no dependency, the argv/`cwd`/drain, `pins.py`'s second literal, the landing shape, slug-vs-tool-name, the OD report's source, the unpublished allocation table, refused ids in `W8` | `-01`→`D-32`, `-02`→`D-36`/`D-38`, `-03`→`D-38`, `-04`→`D-33`, `-05`→`D-29`, `-06`→`D-35`, `-07`→`D-36`, `-08`→`D-39`, `-09`→`D-40` | accept with conditions |
| `product_designer` | **scope claim confirmed** (§9), 13 findings, no conformance claim | `OG4-PD-01`…`-10`: the confirmation carrier, the CSP literal, the checklist rows, the refused controls, the absence literals, banner states, the poll, the accessibility module, the phase domains, the extension items | `-01`/`-05`…`-09`→`D-48`, `-02`→`D-31`, `-03`/`-10`→`D-48` + `RS-23`, `-04`→`D-40` | accept with conditions |
| `documentalist` | the note's false sections, the CHANGELOG contradiction, the sweep, the design pin, the stash by SHA | `OG4-DOC-01`…`-06`: the note's `§9` register, the CHANGELOG carriers, the path-bounded guard, `v2.3.0.md`, the sweep's selector and its order, the `T3` writer question | `-01`…`-05`→`D-45`/`RS-24`, `-06`→`D-47` | accept with conditions |
| `operator_delegate` | **no seat**: no OD open; the three answers are the operator's own and are binding | — | — | n/a |
| *Availability* | **no role unavailable**; nested delegation is not available to `team_lead` in this client, so its assignments were dispatched from the primary thread in two waves, each wave's findings feeding the next | — | — | — |

**Required-role gap: none.** Every role AGENTS.md lists for planning reviewed; the design seat carried a measured impact, not a no-impact statement.

---

## 9. The design question the step asks, answered

**Does the product designer's contribution match the task scope? Yes — and it is an impact finding, not a no-impact one.** The request ships a served user interface (five page paths, two assets, a poll), a terminal presentation (the start banner, the refusal line, the one-line error discipline) and a visual deliverable (the design registration). The design seat's thirteen recorded findings are grounded in nine increments (`L1`, `W2`, `W3`, `W4`, `W6`, `W7`, `W8`, `W10`). The one increment with **no** design finding is `W5`, and this record states it as **no impact, with a reason**: `W5` adds JSON reads for machine consumers and one masked stderr line per call; it renders no page, adds no asset and no navigation, and its only design obligation is that no response body carries a banner or a secret, which `W2`'s read-side redaction control already asserts. `W1a`'s terminal output gains the width and absence-state check it lacked (`D-48`). No design-impact finding is overstated: the rendered-pixel criteria stay `BLK-WEB-RENDER` under `RS-04`, and no conformance level is claimed.

---

## 10. Les décisions — rapport de suivi, « à déterminer avant la prochaine exécution »

**Rien n'est renvoyé au pupitre et aucune décision opérateur n'est ouverte.** Vos trois réponses restent acquises et lient ce plan : la moitié conteneur hors du cycle (l'image au cycle suivant), l'interpréteur porté à `3.14.10` (`Ran 1569 OK`, `skipped=11`), l'opt-in magasin dégradé conservé aux conditions de l'ITSO. Les quinze décisions précédentes restent acquises ; aucun délégué n'a siégé ; aucune acceptation de sécurité n'est signée en votre nom.

**Trois questions sont consignées, aucune ne bloque** (`docs/tasks/run-174c396c2829-decisions.md` §1) : l'acceptation du High `pip` en six champs avec expiration UTC (`RD-03`), l'éventuel volume honorant les modes si vous voulez une preuve `ENFORCED` (`RD-05`), et le sort des deux entrées de stash (`RD-09`). Le plan prend à chaque fois l'option réversible la plus prudente.

**Ce qui reste au pupitre, et rien d'autre :** l'**approbation de ce plan**, acte de la console. Puis, en fin de cycle, la signature du document de version et l'autorisation de publication de la branche de version, si un cycle de version est ouvert.

**Deux points que vous voudrez peut-être trancher, et que le plan tranche par défaut :** le premier aperçu exécutable arrive après les deux actes de spécification (~3 jours de travail estimés), pas avant ; et la moitié conteneur reste hors du cycle.

---

## 11. What this record does not claim

No gate is green, no acceptance check is `Pass`, and no count is claimed outside the guard set measured at `53e9050` (the eleven modules named in §8, `Ran 231`, `OK`, exit 0, CPython 3.14.10, `sqlite3` 3.50.4, cwd `tests/`, skip set ∅). The full suite (`Ran 1569 OK (skipped=11)`) is the operator's measurement and is recorded as input, not re-measured. No rendered surface, no POSIX mode, no SIGTERM delivery, no image, no provider probe and no egress is claimed. One seat's arithmetic on the partition and the corpus was re-derived independently by the tester and agrees with the draft's `49 → 63`; the three store figures that drifted during the review are recorded at their new values in `D-41`.

Files written by this step: `docs/plans/orchestrator-gui-v3-plan-review.md`
(this record) and `docs/tasks/run-174c396c2829-decisions.md` (extended with
`RD-13`…`RD-19`, `RS-16`…`RS-24` and the gate rows).
