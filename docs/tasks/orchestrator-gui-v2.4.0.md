# Task note — orchestrator GUI, release v2.4.0

**Request:** `spec/orchestrator_gui.md` — implement the orchestrator web interface
and release `v2.4.0`. That file is the request and defines the scope.
**Plan of record:** [`docs/plans/run-b4123a8825d5-plan.md`](../plans/run-b4123a8825d5-plan.md),
revision 2, reviewed at
[`run-b4123a8825d5-plan-review.md`](../plans/run-b4123a8825d5-plan-review.md).
**Register of decisions and reservations:**
[`docs/tasks/run-b4123a8825d5-decisions.md`](run-b4123a8825d5-decisions.md).
**Branch:** `task/orchestrator-gui-v2.4.0`. **Phase:** `dev`.

> Read with: [`docs/tasks/orchestrator-gui.md`](orchestrator-gui.md) records the
> earlier planning cycle of the same component, under a different request. It is
> not superseded as a record of that cycle; its §1 pin is stale, and this note
> carries the pins of this one.

## 1. What this cycle delivers

Eight increments, all landed on the task branch in this run (`R-A-55`).

| # | Increment | Commit | State |
| --- | --- | --- | --- |
| `W0` | `views.run_state`, the pattern route table, the sanitised access line, the committed golden | `1ca7bd9` | landed |
| `W1` | `web/views_json.py`, the private connection, the JSON read API | `8ca91b0` | landed |
| `W2` | the three polling documents, `app.js`, the accessibility contract | `447c342` | landed |
| `W3` | the profile surface and the pin banner | `04caed9` | landed |
| `W4` | the provider cards, the Ollama card, the selection rule, the five refusal rows | `013653a` | landed |
| `W5` | `orchestration/bridge.py`, the three additive `state.py` methods | `8835a4a` | landed with `W6` (see §10) |
| `W6` | `web/client.py`, the three mutating rows, the `503` limb, the header totality | `8835a4a` | landed |
| `W7` | this note, the register, the release document, the design artifacts | `e8252ba` | landed |

The designer and ITSO findings on this step are closed in a follow-up commit on
the same branch, without touching the increments: socket timeouts on both ends of
the service, the symlink check ahead of `resolve()`, the audit row as the
injection point, `414`/`501`/`505` measured off the wire, and the document
corrections of §4 and `§6` of the interaction guidelines (`RS-106`…`RS-112`).
The second review's six findings (`RG-01`…`RG-06`) are closed in a third commit
on the same branch, without touching the increments; §12 records them. The third
review's six findings and three evidence rows (`RG-07`…`RG-15`) are closed in a
fourth commit on the same branch; §13 records them. The fourth review's five
defects and two evidence rows (`RG-16`…`RG-22`) are closed in a fifth commit on
the same branch; §14 records them.

## 2. What runs today

```
python -m orchestration web --root <state root> --port 8765     # reads, loopback only
python -m orchestration.bridge serve --root <state root>        # the write service
```

The write service refuses a root that carries no console store - `state.sqlite3`
absent, zero bytes, not a database, a directory, or a symlinked file, or a store
whose `application_id` is not the console's (code `no_state`, answered `503` by
the served tier) - and creates nothing there, so start it on a seeded root: the
same precondition the read tier applies (`RD-118`).

Seven documents are served: `/`, `/runs/{id}`, `/questions`, `/profiles`,
`/profiles/{id}`, `/providers`, `/ollama`. Fourteen read routes and **three**
mutating rows (`POST /api/runs/{id}/control`, `POST /api/transcripts/rotate`,
`POST /api/flows`). A root the opener refuses is answered `503` with one masked
line rather than a closed socket: `RG-08`'s schema limb made that refusal
reachable at request time, and `_serve_page`/`_serve_json` now open the store
inside the failure path (`RD-139`). The precondition's enumeration above is the
earlier one: the predicate all **three** tiers now apply is
`gate.probe_refusal`, the gate included, because it runs the probe before its
mode measurement (`RD-151`); it refuses a non-empty `-journal`, `-wal` or
`-shm` sidecar before any open (`RD-147`) and requires the console's own `runs`
columns rather than the table name (`RD-148`), so a stamped, forged, WAL,
stale-`-wal` or hot-journal root is refused **before the bind**, not only at
request time. One `serve` entry point for the service;
there is no `web --service` dispatch and no `bridge --check` flag (`RD-83`).

A fresh temporary root reports `0777`/`0666`, so every served preview takes
`ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` (`RD-93`, `DBA-OG-11`).

## 3. Clause coverage, stated per clause

63 live clauses. **55 carry a behavioural assertion**, 5 are verified only as
refusal renderings, 3 are deferred with the container limb. Coverage is never
stated as a percentage and the phrase "63/63" is not used as demonstrated
coverage (`RS-88`).

The eight verification modules are the plan's (`RD-79`):
`test_web_{routes, read_api, pages, profiles, providers, hygiene, service,
security}.py`. `test_web_security.py` lands with `W6` rather than `W5` because
its route-shape assertions cannot be green before the three mutating rows exist;
no test is skipped and no assertion is weakened to make that fit.

## 4. Verification results

| Check | Result |
| --- | --- |
| Project driver, full discover | **At the tree these carriers describe — `e669edf`, the merge commit — `Ran 2016 tests`, `OK (skipped=11)`, exit 0 in three runs of the reconcile round (187.996 s, 211.905 s and 203.376 s, the last two after the carrier edits); `2012 + 4 = 2016`, the four items coming from the merged `task/dev-force-continue` (`RD-252`, §24.2).** Every other figure in this row is the census its own commit measured: three green of three at `fd7388c` (`Ran 2012 tests`, §23.2); five of five at `9286db3` (`Ran 2011 tests`); **thirteen full discovers at `96597d6` across three sessions gave ten green and three red**, every red at `test_each_mutating_route_answers_503_with_one_line_and_no_change` → `fixtures.snapshot` → `connect` with the seeded root directory absent (`file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2`); five green of five at `5bf8a24` (`Ran 2009 tests`, 184.691 s and 187.441 s as a concurrent pair, then 177.003 s, 177.261 s and 173.457 s, §21.2); `Ran 2004 tests` at `96597d6`, `Ran 2001 tests` at `7671b43`, `Ran 1997 tests` at `35567bb`, `Ran 1995 tests` at `c9c3c39` and `Ran 1994 tests` on five consecutive runs at the sixth-review code (§16.2). Floor 1860 met on every run (`RD-80`). Green is stated as a census and never as an identity: this note said the `7671b43` flake was absorbed by a retry, and it was not (`RG-46`, `RG-48`, `RG-51`, `RG-53`, `RG-56`, `RD-228`) |
| Documentation and static-scan modules | the **named** set `test_static_scans`, `test_web_static_scans`, `test_achat_static_scans`, `test_spec_authority`, `test_design_checklist`, `test_design_asbuilt`, `test_release_docs` → `Ran 146 tests`, `OK`, 2.327 s, one run — the reproducible figure that replaces the `Ran 139 tests` row the tenth review could neither reproduce nor refute (`RG-47`'s evidence-gap row) |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; the eight verification modules carry no skip decorator (`RS-89`) |
| Mode limb | both branches planted at `gate.mode_of`; the mount reads `DEGRADED` and the opt-in admits it (`RD-65`) |
| Read crawl | store digest, transcript digest set, `.lock` name set and `audit` count identical before and after; the paired `recover=True` read creates one `.lock` and moves the digest |
| Mutating rows on this host | all three answer `503`, one sanitised `Error: ` line each, store byte-identical (`RS-72`) |
| Transport seam | one round trip at `socket.socketpair()` and the named refusal on the absence branch, no endpoint byte created on either (`RD-66`) |
| Wedged peer | a service that connects and never answers raises the one unavailability, and the reading loop ends on its own timeout; both proved with the timeout patched to 0.05 s |
| Header totality | `400` (malformed line), `414` (70 000-byte request line), `431` (refused header block), `501` (`TRACE`) and `505` (`HTTP/9.9`) each carry the five headers, `nosniff`, `X-Frame-Options: DENY` and no `Server:` line; a request line carrying **no** version, or the retired `HTTP/0.9`, is answered `400` with the same five headers instead of the bare `Forbidden.` body it used to answer, and putting the library's own `parse_request` back reddens that item (`RG-37`); a `HTTP/0.9` line whose header block the library refuses — 101 headers, or a 65 536-byte header line — answers **one** `431` with the five headers, one access line and no `Server:`, where the seventh-review fix answered a bare 30-byte body and then a complete `400` (`RG-39`, `RD-185`) |
| Authority and working spec | authority **moved by the merge of `task/dev-force-continue`**: `950124c7…86e2`, **4589** lines, written at `869ffad` (`S1-38`, `R-A-56`) and re-pinned by `b338210`, `pins.verdict()` = `pinned`; working spec `efceb487…c49ea`, 626 lines, unchanged by this run. This run writes neither file, so no re-pin pair of its own is owed; the ITSO verdict must be re-issued at the new blob (`RD-250`, `RS-234`, §24.2) |
| `docker` under `tests/` and `orchestration/web/` | zero occurrences |
| Key absence, read path | five read bodies and the stderr stream carry no suffix of four or eight characters of the planted key; the audit row carries an eight-character prefix and no token; the store **does** hold the planted key, because redaction happens at read and not at write (the paired control), so this row evidences the read path and not the write limb; none of the nine names is tracked by git |
| Clean tree after the suite | confirmed before each commit |
| A root with no console store (`RG-01`) | a root that does not exist, one that exists with nothing in it, one whose `state.sqlite3` is zero bytes, is not a database, is a directory, or is a symlinked store all answer `no_state` and gain no byte; the paired seeded root answers the same dry run `ok`, byte-identical |
| A rotated transcript still reads (`RG-05`) | the record sequence is unchanged after a live rotation, the live file is empty, one archive sits beside it and `read_transcript_details(...)["present"]` is `True` |
| Header totality's control (`RG-03`) | with `BaseHTTPRequestHandler.send_error` planted back on `ConsoleHandler`, the same five-header check reports `X-Frame-Options` missing; unpatched it reports none |
| A refused `POST` that carries a body (`RG-07`) | 200 consecutive `403`s with a foreign `Origin` and a body, 50 `404`s and 50 `405`s each answer their status **and** their sentence; with `_drain_body` patched to a no-op the same item is red on 5 of 5 runs (`RD-132`) |
| The write service's precondition (`RG-08`) | a stamped, schema-less store; a WAL-mode store; a store beside a 512-byte hot journal; a foreign `application_id`; and a store a writer holds all answer `no_state` and gain no byte — and the same call succeeds once the adversary is removed (`RD-133`, `RD-134`) |
| One percent-encoded `file:` URI (`RG-09`) | a valid store under `…/wei#rd/` is read by `bridge`, `reader` and `gate`, and no byte appears at the truncated prefix (`RD-135`) |
| The warning filter (`RG-10`) | `server.warning_lines` catches the lower-case `warning` line the shipped `ConsoleServer.handle_error` writes, and does not catch the refusal path's `Error: ` line (`RD-136`) |
| Clause citations (`RG-11`) | every `R-OG` id cited in `tests/` and `orchestration/` is in force except the two named planted ids; the guard reddened on `['R-OG-8.11']` before the last citation was removed (`RD-137`) |
| The run page's phase (`R-OG-6.5`) | a forged `staging<script>` prints `unknown` on the page **and** on `views.status_lines(...)[0]`; a recorded `prod` prints `prod` on both; the stored value is never echoed (`RS-145` closed) |
| A refusal path that carries a stale `-wal` (`RG-16`) | with the sidecar limb truncated to `-journal`, `gate.probe_refusal` answers `journal-mode` and the same root gains a 32 768-byte `state.sqlite3-shm`; shipped, `probe_refusal` answers `unfinished-wal` — one cause per sidecar, `RG-25` — the gate measures `UNMEASURED`, the opener and the write service refuse, and the whole-root census is identical before and after at all four call sites — three tier items red planted, green shipped (`RD-147`) |
| A forged `runs` table (`RG-17`) | the forgery `PRAGMA application_id` + `CREATE TABLE runs (tag TEXT)` answers `no-schema` at the probe and `no_state` at the confirmed dry run, which leaves it at 8 192 bytes and one table; the control — a real store whose `runs` lost `kind` — still passes the limb; three tier items red planted (`failures=3`, `errors=1`), green shipped (`RD-148`) |
| The drain's bound (`RG-18`, `RG-23`, `RG-26`) | a peer declaring `Content-Length: 60000` and sending ten bytes gets its `403` at the one-second budget plus the close allowance (measured at the fifth-review commit: 1.00–1.02 s of budget and 1.76–1.78 s of request over five samples; re-measured at this commit in the same shape, **1.755–1.776 s over 22 samples**, so the 1.0 + 0.75 s design maximum is a floor on the observation and not a bound — `RS-179`); with the pre-fix read planted back and the budget at 30 s the same call holds the connection 10.55 s and the client times out (`TimeoutError: timed out`); the item's own control widens the budget to 3.0 s and sees the answer after 2.5 s (`RD-149`, `RD-161`) |
| Removal controls on the three adversary roots (`RG-19`) | the stamped schema-less, WAL and foreign-`application_id` items each gained the removal control, so the sentence "each is paired with a control" is now true of all five roots (`RD-150`, `RS-144` closed) |
| The three tiers agree (`RG-20`) | `gate.measure` applies `gate.probe_refusal` before the mode measurement; `TierAgreementTests` reads the gate verdict, the opener sentence and the write service sentence on five adversary roots (stamped-empty, wal, stale-wal, foreign-id, hot-journal) plus the seeded control, and reddens 5 of 5 with `gate.probe_refusal` patched to `None`; a stamped, forged, WAL or stale-wal root is refused before the bind, asserted by `tests/test_web_hygiene.test_a_stamped_store_is_refused_before_the_bind`, the served `503` keeps its plant through a store whose `steps` table is gone, and `gate.measure` costs 0.44 ms per call on a seeded root (`RD-151`) |
| The flaky monitoring item (`RG-21`) | the mechanism is a single OS refusal on the directory `stat`/listing of the throwaway package directory created milliseconds earlier (`FileFinder` starts at `_path_mtime = -1`), so `from .monitor import …` reports a sibling the copy carries as missing; fixed in `tests/test_orchestration_monitoring_gui.py` by `IMPORT_ATTEMPTS = 3` with `forget_copy` (`importlib.invalidate_caches()`, the finder's cache entry, every `sys.modules` key of the synthetic package) and by raising the last error, so a broken copy still reddens — before/after on the same worst-case script: pre-fix W2/W3/W4/W5 red with the reported `ModuleNotFoundError`, post-fix W1–W4 green and W5 (a sustained refusal) red by design; after: 6 items, 10 of 10 module runs green, 600 items in one process, 80 in 40 cold processes, 400 under 4 churning workers, all green (`RD-152`) |
| 431 with a body, and a `%` in the path (`RG-22`) | 20 of 20 431 refusals carrying a body answer their status and sentence, and with `ConsoleHandler._drain_body` planted to a no-op the same item aborts and reports `IndexError: list index out of range` on the empty reply; a root named `pct%2froot` is served by all three tiers, the URI carries `%252f`, and no entry is created outside the named root — three items, one per tier (`RD-153`, `RS-155`, `RS-156` closed) |
| A drip on a refused route, with a concurrent client (`RG-23`) | one byte every half-budget, a declared 25 000-byte body and a second client on `GET /`: the concurrent answer arrives in **1.47 s** against 9.13 s before; with the pre-fix per-call read planted back the same client waits **5.0 s** and the item reddens on its own `> 2 × budget` limb. The budget is recomputed before **every** socket read, one `read1` per pass (`RD-161`, `RS-172` closed) |
| A mutating `POST` whose body outlives the budget (`RG-24`) | the declared body in two halves `STALL_PAUSE` (`1.2 s`) apart answers `400` with `The request could not be read.` and **466 readable bytes** (re-measured at the seventh-review fixes; the figure is the same one the fifth-review round measured at its own 1.5 s pause, `RG-35`), and the service is handed nothing; with both pre-fix halves planted back — the per-call read and `if not raw: return {}` — the same call forwards `{"action": "rotate", "confirm": false}`, drops `max_bytes`, and the answer is lost to the reset (`RD-162`, `R-OG-4.12`) |
| The three sidecar causes at the write service (`RG-28`) | one sentence per sidecar, not one for all three: `state_refusal` answers "…carries a hot journal" for `-journal`, "…an abandoned write-ahead log" for `-wal` and "…a residual wal-index" for `-shm`, the same causes and the same noun phrases the gate and the opener name; with `bridge.REFUSAL_CAUSES` emptied the tier answers "…cannot be read as a console store" again and `test_web_security.TierAgreementTests.test_all_three_tiers_name_a_lone_wal_index_and_not_a_hot_journal` reddens on `service != REFUSAL_STALE_WAL_INDEX` (`RD-171`) |
| The per-request worst case (`RS-179`) | four requests that never finish their declared body: the answer is readable at **1.754 / 1.774 / 1.768 / 1.758 s**, so the bound is the budget plus the close allowance (`1.0 + 0.75 s`) and not an exact 1.75 s (`RG-30`, `RD-173`) |
| The post-allowance boundary (`RS-180`) | the same body in two halves answers `400` + 466 readable bytes at **1.2 / 1.6 / 1.7 s** and is lost entirely at **1.8 / 2.0 s** (status `0`, `0` bytes) — the window is the allowance, not the shape of the peer (`RG-31`, `RD-173`) |
| The two stall items' margin (`RG-29`) | both pause `STALL_PAUSE = 1.2` s, 0.55 s inside the budget plus the close allowance (`1.0 + 0.75 s`) where 1.5 s sat 0.25 s inside it, so a miss is that much less likely — and the two miss modes are named apart: a reset miss reads status `0` and names the close allowance, a tail that lands inside the budget reads the shape's own status and names the budget (`RG-40`, `RD-186`); the shipped pause is 0.55–0.60 s inside the close boundary and ≤0.20 s above the budget boundary |
| A refused route whose body outlives the budget (`RG-24`) | the same `403` item with ten bytes sent and the rest at `STALL_PAUSE` (`1.2 s`) answers `403` with `Forbidden.` — 423 readable bytes, re-measured here — and no service call; with the pre-fix read planted back the reply is **0 bytes**, which is the shape the tester measured on the same fixture, and its failure goes through the same `stall_message` branch as `RG-40`'s (`RD-162`, `RG-35`) |
| A lone non-empty `-shm` (`RG-25`) | `stale-wal-index` at the gate, `The console state carries a residual wal-index; refusing to serve it.` at the opener and a refusal at the write service, with the whole-root census and the store's own bytes unchanged; with `SIDECAR_CAUSES` patched back to the three-to-one collapse the same root answers `hot-journal` again, and a stale `-wal` answers `unfinished-wal` (`RD-163`, `RS-171`) |

## 5. What this cycle does not claim

No container, image, healthcheck or `SIGTERM` (`RS-01`, `RS-03`); no Ollama stop;
no live reachability of `127.0.0.1:11434` (`RS-06`, `RS-86`); no usage percentage,
model count or native tool-call probe; no rendered pixel, contrast measurement or
assistive-technology pass (`RS-04`); no `0600`/`0700` evidence (`RS-02`); no live
agent spawn; no real `AF_UNIX` bind (`RS-72`); no security clearance (`RS-14`); no
repo-wide key-name scan beyond the five measured paths (`RS-64`); no rotation or
launch audit row (`RS-94`); no peer-uid check of the caller (`RS-106`); no
rendered-title distinction per record (`RS-110`); no unbounded drain: a refusal
of a request declaring more than 65 536 bytes still closes with bytes unread
(`RS-151`); no claim about a non-persisted journal mode
(`PRAGMA journal_mode = memory`), which no second connection can see (`RS-152`).

## 6. Decisions taken in this step

Recorded in the register as `RD-96`…`RD-101` and `RS-98`…`RS-103`, each with the
reason and the question the operator would have been asked. The four that shape
the landed code:

- `RD-96` — `tests/support/web_fixtures.py` lands at `W1`, not `W4`, so one
  loopback-server fixture serves all eight modules instead of four divergent ones.
- `RD-97` — `W5` and `W6` land in one commit: the manifest's `PENDING` set may not
  name a file that exists on disk, so the increment that lands `client.py` and the
  increment that empties the set cannot be separated without reddening it between
  them.
- `RD-98` — `test_web_security.py` lands with `W6` (§3).
- `RD-99` — `orchestration/web/client.py` is **not** in the tier's network
  allowlist: it delegates the socket to `bridge` and imports no network module
  itself, so `R-A-48`'s equality stays a measured equality (`RD-81`) rather than
  the plan's predicted three paths.

The review-defect fix round adds `RD-108`…`RD-112`. The three that change what a
reader should expect:

- `RD-109` — `R-OG-5.7`'s query form lands and supersedes `RD-103`'s body-only
  landing: the rotate row reads `max_bytes` and `dry_run` from the query first and
  the JSON body second, and any spelling of `dry_run` outside `1`/`true`/`0`/`false`
  is passed through so the service answers `bad_request` rather than the served
  tier guessing.
- `RD-110` — the bare `<script` literal `RV-04` asks for cannot pass on the page
  the spec requires, so it is restored as an identity (exactly one `<script`, the
  same-origin `app.js` element) plus `assertNotIn("<script>")`; `style=` is
  restored verbatim.
- `RD-112` — `RV-01` and `RV-02` carry red-first lines; `RV-03` and `RV-05` were
  green at `8b9d103` because the code was right and the assertion was weak or
  absent, so they are a strengthening and a measurement, not a guard move.

The third-review fix round adds `RD-132`…`RD-139`, which record this round's
eight choices — the drain and its cap, the shared predicate and its schema limb,
the header-read journal mode, the one URI constructor, the case-blind filter, the
citation guard, `R-A-48` kept as the measured pair, and the `503` the opener now
answers.

## 7. Reservations opened by this step

Load-bearing only; the register carries the rest.

| Row | Reservation | Owner | Reopen when |
| --- | --- | --- | --- |
| `RS-100` | the six spec clause defects (`13.3` vs `13.5`, `13.2` unreachable, `4.5` unscoped, `14.4` miscount) are implemented to the stricter reading and not written back | `spec_specialist` | the operator authorises a separate `spec/` write |
| `RS-101` | the served page exposes Stop/Resume/Retry behind one dialog; rotate and launch are reachable as rows with an explicit `confirm` field and no rendered button | `product_designer` | the next cycle renders a rotate or launch control |
| `RS-102` | the pin banner renders on the profile pages only, so it never shares a page with the polling live region | `product_designer` | a page carries both |
| `RS-98` | `R-OG-8.1`'s "token withheld" limb is proved against the store's API: the service token never crosses the protocol by design | `itso` | the protocol admits a caller-supplied token |
| `RS-113` | `R-OG-9.1`'s check asks for one `WARNING` line on a refused mutation, where the landed discipline is one `Error: ` line (`R-OG-8.4`, `R-OG-8.6`); the limb is demoted to the seventh clause correction and measured as zero `WARNING` lines (`RD-108`) | `spec_specialist` | the next `spec/` write |
| `RS-125` | the `R-OG-4.6` no-`<script` guard is an identity over the count rather than the bare substring, because every served document carries the one same-origin `app.js` element (`RD-110`) | `developer` + `tester` | a second script element, or a markup parser replacing the scan |
| `RS-126` | `R-OG-5.7`'s query form is measured at the projection and over HTTP with the connector mocked; the service cannot bind here (`RS-72`), so the query-to-live-rotation round trip is not measured end to end | `tester` | a host where `AF_UNIX` binds, or the container cycle |
| `RS-164` | `tests/test_orchestration_redaction.py:1010` carries the same synthetic-package load as `RG-21`'s helper — no `sys.modules` cleanup, no retry — so it has the same exposure to a one-shot refusal of the copy's directory scan; outside this round's defect list and the file the fix was scoped to | `developer` + `tester` | the next edit of that helper, or a red run naming `test_orchestration_redaction` |
| `RS-165` | the drain's bound is now a wall-clock budget (`BODY_TIMEOUT_SECONDS = 1.0`), so a legitimately slow client on a loaded box can have its declared body drained only in part and, in principle, meet the reset class `RG-07` closed; measured: 300 of 300 refusals answered with a body, 0 aborts on a 100 000-byte body, the item green 3 of 3 runs | `tester` + `developer` | one abort on a refused `POST` whose body is at most `MAX_DRAIN_BYTES` |
| `RS-166` | `RD-148`'s six-column limb raises the forgery cost from one statement to a copied schema; it does not make a store unforgeable — a forger who stamps the console id and reproduces those six column names is accepted, and the predicate has nothing left to distinguish by | `itso` + `developer` | a clause that names the full schema, or the first non-loopback publication |
| `RS-167` | `RS-158`'s figure moves again: the note carries fifteen numbered sections plus the Annex, while plan §11 fixes twelve plus an annex; no test pins the count | `documentalist` | the next note edit, or the plan's amendment |

The third-review fix round opens and closes reservations in the register:
`RS-151`…`RS-153` opened; **eight** rows of `RS-136`…`RS-145` closed with the
evidence in the register's §2.13. `RS-141` (`R-A-48`'s amendment) and `RS-142`
sit inside that range and **stay in force**, as do `RS-146`, `RS-148`, `RS-149`'s
`git check-ignore` limb and `RS-150`.

The fourth-review fix round opens `RS-164`…`RS-167` and no others, and discharges
three older rows: `RS-155`, `RS-156` and `RS-144` (the §7.1 rows below, closed by
`RD-153` and `RD-150`). `RS-159`'s first limb — the named mechanism — is
discharged as well (`RG-21`, `RD-152`); the reservation itself stays in force,
because what it still waits for is five consecutive green full-discover runs
**on an unloaded box**.

The fifth-review fix round opens `RS-179`…`RS-182` and discharges three more:
`RS-172` (the drip item now exists and is red-first), `RS-173` (the carriers no longer
state the bound unconditioned) and `RS-174` (the socket timeout is restored before every
answer). `RS-171`'s **cause** limb is discharged with them and its serving limb stays in
force (`RD-163`).

`RS-190`, `RS-191` and `RS-192` are this step's three new reservations: the stall items' client-side pause on a loaded box, the three cause sentences asserted through `state_refusal` with no `AF_UNIX` bind on this host, and the shape limbs on which the three tiers still answer different sentences.

### 7.1 Reservations discharged in this step

Each row was opened at the review step and is discharged by an assertion the fix
round landed; the register's own reopen conditions are the ones met here.

| Row | Reservation | Discharged by |
| --- | --- | --- |
| `RS-114` | `R-OG-5.7` names its parameters in the query (`?max_bytes=&dry_run=`); the served row read both from a JSON body and ignored the query, so the plan's own `W6` preview declined instead of rendering the dry run (`RV-02`, `RD-103`) | `server.rotation_request()` reads the query first and the body second (`RD-109`): `?max_bytes=1&dry_run=1` reaches `bridge.handle` as `max_bytes: "1"`, `dry_run: True`, a spelling the tier cannot read is passed through so the service answers `bad_request`, and a request naming neither leaves the dry run in force |
| `RS-115` | `R-OG-5.10`'s crawl covers 13 of the 23 read rows, so the pages, the two assets and the four remaining JSON routes are never snapshotted (`RV-08`) | `NoSideEffectTests.read_routes` derives every read path from `server.ROUTE_TABLE`, so a read row cannot escape it: `test_the_crawl_covers_every_read_row_of_the_route_table` pins the 23 rows and a planted read row moves the count, and the crawl walks all 23 plus the five query forms the clause reads on top of them |
| `RS-116` | the validate checklist's "the checklist's 55 rows" is measured by inspection, not asserted (`RV-09`) | `tests/test_design_checklist.py` pins `CRITERION_ROW_COUNT = 55` over the digit-leading criterion rows, and planting the deliberately omitted `4.1.1` row reddens the count |
| `RS-117` | plan §6.3 lists seven guard moves and the note's §11 recorded seven failure lines, but not the same seven: the `W0` golden pin and the `W5` `TIER_NETWORK_ALLOWLIST` gain for `bridge.py` carried no line, and four recorded lines are not §6.3 rows (`RV-10`) | §11 rewritten: one row per §6.3 move in the plan's order, the label `new file, no red state` where the move creates a file, and the four other observations kept in their own table of measurements outside the guard-move set |
| `RS-118` | `R-OG-11.4`'s "a symlink resolving outside `spec/`" limb has no reproducer (`RV-11`) | `test_a_symlink_resolving_outside_spec_creates_no_run` plants the rotation check's own symlink for `launch` - a real link where the host makes one, the resolved path planted where it does not - and asserts the refusal, an unspawned stub and the seeded root's one run, so the plant is what decides the answer (`R-OG-11.3`'s item stays the positive case) |
| `RS-119` | `R-OG-8.3`'s "a planted `os.stat_result` with a widened mode makes the refusal check redden" is asserted through the `gate.mode_of` seam only (`RV-12`) | `plant_stat_modes` patches `os.stat` one level below that seam with a real `os.stat_result` whose permission bits are replaced: with a group bit the gate measures `DEGRADED` and `admit` refuses it, the narrow plant beside it measures `ENFORCED` and is admitted, and the list of paths the plant served proves the gate read the planted `os.stat_result` rather than the mount |
| `RS-155` | `RG-07`'s own text names `431` and every attempt loop exercised `403`/`404`/`405`; the header-cap path had no body-carrying attempt | `RD-153`: `test_a_header_refusal_that_carries_a_body_keeps_its_answer` sends a declared body under an over-cap header 20 times and asserts `431` with its sentence, so 20 of 20 answer; with `_drain_body` planted back to a no-op the same item aborts on the empty reply |
| `RS-156` | no item covers a `%` in the root path, the character the URI hazard is really about | `RD-153`: one `%`-path item per tier — `gate.read_only_uri` carries `%252f`, `application_id_of` reads the file, the opener serves it and the write service answers `ok`, with no entry created outside the named root |
| `RS-144` | five adversary roots of the precondition have no item; the closure wording claimed a removal control for five where two carried one (`RG-19`) | `RD-150`: the three items that lacked the control now carry it (stamped schema-less, WAL, foreign `application_id`), so `RS-144`'s original sentence is true of all five rather than reworded to two |
| `RS-172` | the drip denial of service stayed open if `RG-23` was reworded rather than fixed, and note §14 claimed an item that did not exist | `RD-161`: `test_a_drip_cannot_extend_the_inbound_budget` ships with a concurrent second client and the pre-fix per-call read as its plant — 1.47 s shipped, 5.0 s planted. The five-consecutive-run limb stays open on the tester's box |
| `RS-173` | the note and the release document stated the drain's bound unconditioned, twice in one round (`RG-26`) | `RD-164`: note §4, §14 and §15 and the release document's verification row now read "at the one-second budget (measured 1.00–1.02 s)" and name the close allowance that follows it. This is the "next note edit" the reservation waited for |
| `RS-174` | the inbound budget shortened the outbound socket timeout and never restored it | `RD-162`: `ConsoleHandler._restore_timeout` restores `self.timeout` before every answer (`_send` and `send_error`), so a mutating reply is written under the connect timeout and not under `MIN_READ_SECONDS` — the close allowance made that leftover shorter than before, which is why the fix belongs to this round |

`RS-171`'s **cause limb** is discharged with `RS-172`: a lone non-empty `-shm` now answers
`stale-wal-index` at the gate and the opener and a refusal at the write service, instead of
"carrying a hot journal" (`RD-163`). What stands is the *serving* limb — whether such a root
should be refused at all — which is `RD-147`'s choice and the operator's to re-take.

## 8. Documentation

This note; the register; [`docs/releases/v2.4.0.md`](../releases/v2.4.0.md);
`CHANGELOG.md` inside the existing category blocks with the `Not in force` notice
kept verbatim (`RD-76`); [`docs/design/orchestrator-console.md`](../design/orchestrator-console.md)
with its wireframes and the two ADRs; the inventory rows, the interaction
guidelines and the amended checklist rows of the design substrate (`RD-86`).

## 9. Delivery boundary

This run commits on `task/orchestrator-gui-v2.4.0` only. Merge to the default
branch, the push, the `v2.4.0` branch and the tag are the console operator's acts
(`RD-77`); the release document says so in its own words.

## 10. The validate checklist, item by item

| # | Check | Result |
| --- | --- | --- |
| 1 | clean tree at the reviewed commit on `task/orchestrator-gui-v2.4.0` | confirmed before and after every commit |
| 2 | full discover | at the tree these carriers describe (`e669edf`): `Ran 2016 tests`, `OK (skipped=11)`, exit 0 in one run of the reconcile round, 187.996 s (§24.2). The figures that follow are the per-commit census: `Ran 2001 tests`, `OK (skipped=11)`, exit 0 in **five full discovers at that code** (174.424 s, 175.284 s, 169.582 s, 169.941 s, 167.990 s — §19.2), after `Ran 1997 tests` at `35567bb` (175.8 s; §18.2), `Ran 1995 tests` on three runs at the seventh-review-fixes code (167.8 s, 167.1 s, 169.8 s — the last at the commit itself, §17.2), `Ran 1994 tests` on five consecutive runs at the sixth-review code (169.7 s, 169.1 s, 168.0 s, 168.1 s, 165.1 s) and the tester's five at `5bf8a24` — floor 1860 met on every one |
| 3 | skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; the eight new modules carry no skip decorator, and the one latent `SkipTest` site (`test_runner_parity.py:67`) is pre-existing |
| 4 | the twelve-module guard set, re-measured at this commit | `Ran 197 tests`, `OK`, `skipped=0`, unchanged |
| 5 | authority and working-spec digests | working spec `efceb487…c49ea`/626, unchanged; authority **moved by the merge**: `950124c7…86e2`/**4589** at `869ffad`, re-pinned by `b338210`, `pins.verdict()` = `pinned` (`RD-250`, `RS-234`). This run writes neither file |
| 6 | byte identity across the read crawl | asserted in `test_web_read_api`, with the paired `recover=True` control |
| 7 | `git grep -n docker -- tests/ orchestration/web/` | 0 |
| 8 | every `HTTPConnection(` in `tests/` resolves to loopback | confirmed; none uses another address |
| 9 | `--root <absent>` | exit 1, one `Error: ` line, nothing created |
| 10 | both seam branches, and the live answer of a mutating route | exercised; `503` on this host |
| 11 | `PENDING` empty and all 23 declared modules on disk | confirmed |
| 12 | five refusal rows on `/providers` in order, one `14.5` row on `/` | confirmed |
| 13 | one matrix row per document | seven rows, the live subset equal to the route table's page rows |
| 14 | the checklist's 55 rows, the six blocked subjects, no conformance word | confirmed by `test_design_checklist` |
| 15 | a red-first failure line for every guard move | one row per plan §6.3 move in §11, in the plan's order, with the label `new file, no red state` where the move creates a file; the second-review fixes carry their lines in §12, the third-review fixes theirs in §13 and the fourth-review round's in §14 |
| 16 | clean tree after the suite | confirmed |

## 11. Red-first evidence

One row per guard move of the plan's §6.3, in the plan's own order. A move that
creates a file carries the label **new file, no red state**, because a creation
cannot be red; every other row carries the line the check printed before the
change landed. A move whose red-first intermediate state was not retained says so
rather than wearing a line it did not print (`RS-117`).

Two further tables follow the §6.3 one: the review-defect fixes of this step, and
the observations made while landing the increments that belong to no §6.3 move.

| Plan §6.3 move | Evidence |
| --- | --- |
| `W0` - the golden fixture is created and pinned | **new file, no red state**: the four rendered texts are captured into a fixture this commit creates, so there is no earlier state for the check to redden (`RD-91`, `RS-91`) |
| `W1` - `PENDING` loses `web/views_json.py`; the opener's public-set assertion lands with its plant | **new file, no red state**: `web/views_json.py` is created in the same commit that drops its `PENDING` row, so the guard reddened and was satisfied inside one commit and no line was retained for it (`RD-84`) |
| `W2` - the per-document matrix and the three asset rows; the no-`<script>` assertions become "no inline script, one same-origin `app.js`" (`RS-92`) | `AssertionError: '<script' unexpectedly found in '<!DOCTYPE html>…<script src="/app.js" defer></script>…'` |
| `W4` - the network equality is split; the refusal-row scan lands in `test_web_hygiene.py` | `AssertionError: 'not in this build' unexpectedly found in …` on `/` and on `/providers` - the prose paragraph and the `<h2>` both violated the predicate (`RS-80`) |
| `W5` - `TIER_NETWORK_ALLOWLIST` gains `orchestration/bridge.py`; `PENDING` loses the same path | **new file, no red state**: `orchestration/bridge.py` is created in this commit, so the move's own state is a creation and the allowlist entry lands with the file. The plan schedules the set naming the absent file first; the line that intermediate state printed was not retained (`RS-117`) |
| `W6` - `PENDING` becomes empty; `TIER_NETWORK_ALLOWLIST` gains `orchestration/web/client.py` | `AssertionError: Lists differ: ['orchestration/web/client.py'] != [] : a landed module is still listed as pending` (`RD-97`) |
| `W7` - the design substrate: the five checklist rows, the counts in `tests/test_design_checklist.py` and the `docs/design/README.md` row (`RD-86`) | **new file, no red state** for the three documents this commit creates; the widening that is not a creation is the `test_design_checklist` set, whose red state is the component-set line of the table below |

### Red-first evidence of the review-defect fixes

The review defects (`RV-01`…`RV-05`, `RV-08`…`RV-12`) are not plan §6.3 moves, so
they sit in their own table. `RV-01` and `RV-02` carry a line the check printed
against `8b9d103` in a throwaway worktree; the rest were green there and say so
(`RD-112`).

| Fix | Evidence at or after `8b9d103` |
| --- | --- |
| `RV-01` — the dry run is the default (`R-OG-14.2`) | `AssertionError: False is not True : the answer reports the default it applied`, with the paired snapshot of the same run showing `1.jsonl` emptied to `e3b0c44…` (the sha256 of no bytes) and a `.gz` archive beside it |
| `RV-02` — the query shape (`R-OG-5.7`) | `AttributeError: module 'orchestration.web.server' has no attribute 'rotation_request'` |
| `RV-03` — the closed set (`R-OG-10.6`) | green at `8b9d103`: the table already held 23 read rows while the assertion said `>= 14`, so it could not tell a closed set from a floor. Strengthening, not a red-first fix |
| `RV-04` — the two narrowed literals | green at `8b9d103`; the `style=` form is restored verbatim. The bare `<script` form measured `"<script" in body` → `True` on every served document, which is why it is restored as an identity (`RD-110`, `RS-125`) |
| `RV-05` — the `WARNING` limb (`R-OG-9.1`) | green at `8b9d103`, because the limb was neither implemented nor asserted; the item measures the landed discipline - one `Error: ` line, zero `WARNING` lines (`RD-108`, `RS-113`) |
| `RV-08` — the derived crawl (`R-OG-5.10`) | `AssertionError: 6 != 23 : one path per read row`, observed with a hand-written six-path list |
| `RV-09` — the 55 criterion rows | `AssertionError: 55 != 54 : the page declares 55 criterion rows; one added or dropped reddens here`, observed with the constant one short |
| `RV-12` — the widened `os.stat_result` (`R-OG-8.3`) | `WindowsPath(…)/state, WindowsPath(…)/state.sqlite3 : the gate must read the planted stat results, or this item proves nothing`, observed with the plant neutered |
| `RV-10` — one red-first line per plan §6.3 move | no line: `RV-10` is the rewrite of §11 itself. This section **is** the fix, and its seven rows are the §6.3 moves in the plan's order (`RD-112`, `RS-117`) |
| `RV-11` — the launch symlink plant | no line: the substance sits in §7.1 (`RS-118`'s discharge), where `test_a_symlink_resolving_outside_spec_creates_no_run` plants a real link or the resolved path and asserts `path_outside_spec`, no spawn and an unchanged run count |



Four red-first observations were made while landing the increments and belong to
no §6.3 move. They are kept because each is a real failure line, and none of them
is a guard move.

| Measure | Observed failure line |
| --- | --- |
| the reference scan (`R-OG-4.6`) | `AssertionError: 'stop' and 'resume' are not local paths` - a `data-action` matched an `action=` scan, so the scan was tightened to a reference attribute with a lookbehind and a test now asserts the difference |
| the MCP mirror set (`R-OG-5.8`) | `AssertionError: 11 != 10` - the four read tools are `orchestration_*`-prefixed, so the mirror table gained `MIRROR_TOOL_NAMES` |
| the component set (`RD-86`) | `test_design_checklist` compares the inventory's names with a declared frozenset, so the seven web rows reddened it until the set was widened in the same commit |
| the index's recommended marker (`R-OG-6.1`) | the served `/` carried no `(recommended)` at all - `AssertionError: 0 != 1` - because `render_page` did not render the questions block, so the block landed together with the assertion |

Four assertions added at the review's close-out were green on their first run -
the no-positive-`tabindex` scan, the `414`/`501`/`505` statuses, the wedged peer
and the audit row as the injection point. They measure behaviour that was already
there, so they are measurements and not guard moves, and none of them is a §6.3
move. The two code changes they accompany are `SOCKET_TIMEOUT_SECONDS` on both
ends of the connection (so a peer that accepts and never answers becomes the one
unavailability) and the symlink check moved ahead of `resolve()` in the rotation
walk; neither alters a served byte.

## 12. The second review's six findings, and their closure

[`run-b4123a8825d5-review-2.md`](../plans/run-b4123a8825d5-review-2.md) returned four
defects and two missing-evidence rows against `ae56d83`. All six are closed in this
commit: the decisions are `RD-118`…`RD-122`, and `RS-127`…`RS-130` are discharged in
the register (§2.10 there).

| # | Finding | What closed it | Evidence |
| --- | --- | --- | --- |
| `RG-01` | the write service created `state.sqlite3` on a dry run against a root with no console state | `bridge.state_refusal` is the reader's own precondition applied in `handle` before any `Store` and in `serve` before the bind: absent, a symlink, a directory, not a database, or an `application_id` that is not the console's; the code is `no_state` and the served tier answers `503` (`RD-118`); the third-review fixes widen it to the one shared predicate `gate.probe_refusal` (§13) | `AbsentStateTests`: sixteen items, now over a root that does not exist, an empty one, a zero-byte store, a junk file, `state.sqlite3` as a directory, a symlinked store, a stamped store with no schema, a WAL-mode store, a hot journal, a foreign `application_id`, a writer-held store and a path carrying `#` - each answers `no_state`; the zero-byte, junk and directory files are left exactly as they were and the symlink is not followed - plus the paired seeded root answering the same dry run `ok`, byte-identical |
| `RG-02` | `RD-67` claimed the token on all three actions while only run control mints one | `RD-67` is amended to the landed discipline with the reason measured, and the recurrence guarantee of `rotate` and `launch` is stated instead of implied (`RD-119`) | measured for the row: `Store.issue_token("rotate", …)` → `Unknown run rotate.`, and `consume_token_in_transaction(…, "rotate")` → `Unknown token action 'rotate'.`; `RS-134` records that the guarantee is per token, not per request |
| `RG-03` | the `send_error` control was vacuous - it asserted on a dictionary it never filled | the control is planted on the shipped handler: the library's `send_error` is patched back onto `ConsoleHandler` for one `TRACE` request and the same five-header check must redden (`RD-120`) | the item asserts all five present unpatched and `X-Frame-Options` missing with the plant; a second item pins `set(STATUS_FOR_CODE) == set(bridge.CODES)`, so `no_state` is a mapped code and not a guessed `502` |
| `RG-04` | the note carried eleven numbered sections with the Annex interposed between §9 and §10, where the plan fixes twelve plus annex | this section is the twelfth and the Annex now follows it (`RD-121`) | the sequence reads §1…§12 then the Annex, so the documentation gate's "present and in order" holds |
| `RG-05` | `R-OG-14.2`'s "a rotated transcript SHALL still read" was asserted nowhere | `RotatedTranscriptReadTests` reads the transcript through `transcripts.read_transcript` before and after a live rotation (`RD-122`) | the live file is empty, one archive sits beside it, the record sequence is unchanged and `present` is `True`; the paired dry run leaves no archive and an identical read |
| `RG-06` | §11's review-fix table named ten rows and carried eight | `RV-10` and `RV-11` now have their own rows, so the sentence and the census agree (`RD-121`) | the table carries ten rows; both new rows say why they have no failure line rather than inventing one |

### Red-first lines measured in this fix round

| Finding | Line |
| --- | --- |
| `RG-01` | with `bridge.state_refusal` patched to return `None` (the guard removed): an empty root → `{'code': 'ok', 'dry_run': True, 'rotated': []}`, and the root then holds `['state.sqlite3']`; with the guard, `no_state` and an empty directory. The bare file test was the first attempt's hole: a **zero-byte** `state.sqlite3` passed `is_file()`, the dry run answered `ok` and the file grew from 0 bytes to a whole schema, so the precondition now reads the console's `application_id` and the file stays at 0 bytes. |
| `RG-03` | the planted library `send_error` on `ConsoleHandler` → `['X-Frame-Options']` missing; the shipped handler → `[]` |
| `RG-05` | none: the behaviour held and the assertion was absent, so the item was green on its first run (`RS-130`) |
| `RG-02` | no line: a register amendment with a measurement, not a code change |
| `RG-04`, `RG-06` | no line: carrier census fixes - a numbering, an ordering and a row count |

## 13. The third review's six findings, and their closure

[`run-b4123a8825d5-review-3.md`](../plans/run-b4123a8825d5-review-3.md) returned six
defects and three missing-evidence rows against `495495c`. All nine are closed in this
commit: the decisions are `RD-132`…`RD-139`, and **eight** reservations are discharged in
the register's §2.13 (`RS-136`…`RS-140`, `RS-143`…`RS-145`; `RS-141` and `RS-142` sit
inside that range and stay in force, §7). Every figure below is this step's measurement,
not the review's.

| # | Finding | What closed it | Evidence |
| --- | --- | --- | --- |
| `RG-07` | the gate is not reliably green, and the cause was shipped: the tier answered `403`/`404`/`405`/`431` before consuming `Content-Length`, so the close carried a reset and the client could lose the answer it had not read | `ConsoleHandler._drain_body` reads and discards the declared body - bounded by the declared length, `MAX_DRAIN_BYTES` (65 536) and the connection timeout - before every early refusal, and `body_consumed` keeps a post-read answer from waiting on an empty stream (`RD-132`) | one item over 200 `403`s with a foreign `Origin` and a body, 50 `404`s and 50 `405`s, each asserting the status **and** the sentence: green on 5 of 5 runs, and red on 5 of 5 with `_drain_body` patched to a no-op |
| `RG-08` | the write service accepted a root that carried the console's `application_id` and no console schema, and the dry run then wrote ten tables and +90 112 bytes into it; a WAL store and a hot-journal root the reader refuses were accepted too | one predicate, `gate.probe_refusal`, is now the write service's and the opener's own rule: absent, a symlink, a directory or a file that is not a database, a non-empty journal sidecar, a journal mode other than `delete`, a foreign `application_id`, and `sqlite_master` carrying `runs`. It opens the file `mode=ro` and reads two PRAGMAs, one `sqlite_master` row and the file header, so the check itself creates nothing (`RD-133`, `RD-134`) | the stamped-empty dry run answers `no_state` and the file stays at 8 192 bytes; the WAL store, the 512-byte hot journal, the foreign `application_id` and the writer-held store are each refused with the store byte-identical and no sidecar created, and the same call succeeds once the adversary is removed |
| `RG-09` | the `file:` URI was not percent-encoded, so a root whose path carries `#` made a refusal path create a zero-byte file at the truncated prefix, in `bridge`, `reader` and `gate` | one constructor, `gate.read_only_uri` = `Path(os.path.abspath(...)).as_uri() + "?mode=ro"`, adopted by all three modules (`RD-135`) | one item per module: the store under `…/wei#rd/` is read by `bridge.state_refusal`, by `ReadOnlyStore` and by `gate.application_id_of`, and no byte appears at the truncated prefix; `read_only_uri` contains no `#` |
| `RG-10` | the zero-`WARNING` control filtered the wrong case: it tested `startswith("WARNING")` while the tier writes `warning`, so a lower-case plant left it green | `server.warning_lines` matches without regard to case, and the refusal item asserts through it (`RD-136`) | the control takes its plant from the shipped writer - `ConsoleServer.handle_error` under a planted exception - and the filter catches it; with the filter back to `WARNING` the control reddens |
| `RG-11` | a test cited `R-OG-8.11`, which is not in force; a second citation of the same id was in `test_web_service` | both citations now name the clause the items assert (`R-OG-8.6`, `R-OG-8.4`), and `ClauseCitationTests` compares every id cited under `tests/` and `orchestration/` with the spec's own set, with the two planted decoy ids named (`RD-137`) | the guard reddened on `['R-OG-8.11']` before the second citation was removed and is green after; its control asserts the returned id is absent from the spec |
| `RG-12` | `R-A-48`'s three-path Check does not hold and only a `RD-*` row carried it, with no owner and no reopen condition | the measured two-path equality stands — `web/client.py` imports no network module and delegates the socket to `bridge` — and `RS-141` carries the amendment owed to the next `spec/` write; the stale comment that promised the third path is replaced (`RD-138`) | `tests/test_static_scans.py` asserts the equality it measures and its comment now names `RS-141`; the amendment itself is **owed**, not made, because this run may not write `spec/` |
| `RG-13` | the implement step's evidence claimed a green the gate does not reliably produce | five consecutive full-discover runs are recorded, not one (`RS-143`) | `Ran 1972 tests`, `OK (skipped=11)` on all five (§4) |
| `RG-14` | five adversary roots of the write-service precondition had no item: a foreign `application_id`, a writer-held store, a stamped-but-empty database, a WAL store and a metacharacter in the path | the five land as items in `AbsentStateTests`, plus the hot-journal root the review folded in (`RS-144`) | each answers `no_state` with the root unchanged, and each is paired with the control that the same call is served once the adversary is gone |
| `RG-15` | `R-OG-6.5`'s "the value matches `status` line 1" was asserted nowhere | `PhaseMatchTests` compares the rendered run page's phase with `views.status_lines(...)[0]` on a forged value and on a recorded one (`RS-145`) | the forged `staging<script>` prints `unknown` on both surfaces and is never echoed; the recorded `prod` prints `prod` on both |

### Red-first lines measured in the third-review fix round

| Finding | Line |
| --- | --- |
| `RG-07` | with `ConsoleHandler._drain_body` patched to a no-op: `5 runs: 0 green, 5 red` on the 300-attempt item; shipped: `5 runs: 5 green` |
| `RG-08` | with `gate.probe_refusal` replaced by the previous stamp-only predicate: 4 items → 5 red entries (the stamped-empty, WAL and hot-journal roots among them); shipped: 4 green |
| `RG-09` | with `gate.read_only_uri` replaced by the unencoded form: 3 items → 3 red, and a stray byte at the truncated prefix; shipped: 3 green |
| `RG-10` | with the filter spelled `WARNING`: the control item reddens, because the shipped writer's line is lower case; shipped: green |
| `RG-11` | the guard itself, before the last citation was removed: `AssertionError: Lists differ: ['R-OG-8.11'] != []`; after: green |
| `RG-12` | no line: a reservation with an owner and a reopen condition, not a code change |
| `RG-13` | no line: five runs of the gate, recorded as five |
| `RG-14` | no line: the items are new and green on their first run against the fixed predicate; the predicate's red-first line is `RG-08`'s above |
| `RG-15` | with `views_json.run_detail` returning the raw stored phase: the differential reddens and the page answers `503`; shipped: green |

## 14. The fourth review's five defects and two evidence rows, and their closure

[`run-b4123a8825d5-review-4.md`](../plans/run-b4123a8825d5-review-4.md) returned five
defects and two missing-evidence rows against `5bf8a24`. All seven are closed in this
commit: the decisions are `RD-147`…`RD-153`, and `RS-155`, `RS-156` and `RS-144` are
discharged in the register's §2.17 (§7.1), with `RS-164`…`RS-167` opened in its §2.16
(§7). Every figure below is this step's measurement, not the review's.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-16` — a refusal path still creates a byte | a non-empty stale `-wal` beside a `delete`-mode store made every tier write a 32 768-byte `state.sqlite3-shm` before refusing, because the sidecar limb covered `-journal` only and the header still read `delete`; inherited from the earlier tier, but this commit's carriers claim the opposite (`RD-141`) | `gate.sidecar_cause` refuses all three names — `-journal`, `-wal`, `-shm` — when non-empty and before any open; that round left the reason at `PROBE_HOT_JOURNAL` so the three sentences did not move (`RD-147`), and the fifth-review round gives each name its own cause (`RD-163`) | `test_web_gate`, `test_web_reader`, `test_web_service`: three tier items red planted, green shipped (§4) |
| `RG-17` — the schema limb is a table name, not a console store | `PRAGMA application_id` plus one `CREATE TABLE runs (tag TEXT)` satisfied both tiers, so the confirmed dry run wrote the schema into the forgery; `RG-08`'s own class one PRAGMA further in (`RD-142`) | the limb is the console's own `runs` column set — `id`, `request`, `created`, `paused`, `phase`, `phase_source` — with `kind` deliberately outside it so the reader's drifted-store plant stays live (`RD-148`) | three tier items on the forged root, asserting the sha256 and the table census after a confirmed dry run: red planted (`failures=3`, `errors=1`), green shipped |
| `RG-18` — the drain's bound is per-receive, not a bound | each successful `recv` re-armed the per-operation timeout, so an under-delivered declared body blocked the single serving thread for the full read timeout and a drip held it without limit; the fix moved the refusal from immediate to up to 10 s (`RD-143`) | one deadline from the request's first byte, `server.BODY_TIMEOUT_SECONDS = 1.0`, recomputed before **every** socket read (`RD-161`), with `ConsoleHandler._body_read` the only reader both `_drain_body` and `_read_body` go through (`RD-149`) | `test_web_security`: an item asserting the refused answer's latency stays inside twice the budget while a drip is in flight, with its own per-call-read plant that reddens it (§4, §15) |
| `RG-19` — the evidence overstates the removal controls | register §2.13's `RS-144` closure and the note's §4 `RG-08` row both read "each is paired with a control", and two of the five named roots carried one; a closure whose stated control exists for two of five is the `RS-143`/`RG-13` class (`RD-144`) | the stamped schema-less, WAL and foreign-`application_id` items each gained the one-line removal control rather than the carriers being reworded, so the sentence is true of all five (`RD-150`) | `test_web_service`, the three items; no red state of its own — the control is the assertion |
| `RG-20` — a shipped docstring states a third tier's behaviour that is not true | `bridge.py`'s header said the gate answers `UNMEASURED` for the same roots the reader refuses; measured, `gate.measure` applied a weaker predicate and admitted a stamped-empty, a WAL and a stale-`-wal` root with the opt-in (`RD-145`) | `gate.measure` applies `gate.probe_refusal` before the mode measurement, and the served consequence is recorded rather than absorbed: such a root is refused **before the bind** instead of binding and answering `503` per read (`RD-151`) | `test_web_security.TierAgreementTests` and `test_web_hygiene.test_a_stamped_store_is_refused_before_the_bind` (§4) |
| `RG-21` — the gate's green identity is measured, not established | a second, order- or load-dependent failure beside `RS-122`: `test_orchestration_monitoring_gui.MutantConstructorControlTests` reddened one run in three with `ModuleNotFoundError` while green 12 of 12 in isolation, so ten green runs were ten observations and not a bound (`RD-146`) | the mechanism is named — a single OS refusal on the directory `stat`/listing of a package directory created milliseconds earlier — and the item retries the import three times, forgetting the attempt, and raises the last error so a broken copy still reddens (`RD-152`) | `tests/test_orchestration_monitoring_gui.py`: 6 items, 10 of 10 module runs green, 600 items in one process, 80 in 40 cold processes, 400 under 4 churning workers |
| `RG-22` — two of the shapes `RG-07`'s own text names have no item | `431` had no body-carrying attempt anywhere, and no item covered a `%` in the root path although the hazard the URI fix addresses is percent-*decoding*, not fragmenting (`RD-153`) | a `431` attempt loop that posts a declared body under an over-cap header, and one `%`-path item per tier seeding `pct%2froot` (`RD-153`) | `test_web_security` (the `431` loop), `test_web_gate`, `test_web_reader` and `test_web_service` (the `%` items); `RS-155` and `RS-156` discharged (§7.1) |

`RG-16` and `RG-17` are the two that matter: both are "a byte moves where the round
says none does", one on distance from the state file and one inside it. `RG-18` is the
only behavioural regression the fix round had introduced, and it is a bound, not a
breach.

### Red-first lines measured in the fourth-review fix round

| Finding | Line |
| --- | --- |
| `RG-16` | with the sidecar limb truncated to `-journal`: `gate.probe_refusal` answers `journal-mode` and the same root gains a 32 768-byte `state.sqlite3-shm`; shipped, `probe_refusal` answers `hot-journal`, the gate measures `UNMEASURED`, the opener and the write service refuse, and the whole-root census is identical before and after at all four call sites. Three tier items red planted, green shipped |
| `RG-17` | the forgery `PRAGMA application_id` + `CREATE TABLE runs (tag TEXT)` answers `no-schema` at the probe and `no_state` at the confirmed dry run, which leaves it at 8 192 bytes and one table; the control — a real store whose `runs` lost `kind` — still passes the limb. Three tier items red planted (`failures=3`, `errors=1`), green shipped |
| `RG-18` | a peer declaring `Content-Length: 60000` and sending ten bytes gets its `403` at the one-second budget plus the close allowance (measured 1.00–1.02 s of budget) shipped; with the pre-fix read planted back and the budget at 30 s the same call holds the connection 10.55 s and the client times out (`TimeoutError: timed out`). The item's own control widens the budget to 3.0 s and sees the answer after 2.5 s |
| `RG-19` | no red state: the control is the assertion itself, green on its first run (`RD-150`) |
| `RG-20` | with `gate.probe_refusal` patched to `None` the agreement item reddens 5 of 5, because a stamped-empty, a WAL, a stale-`-wal`, a foreign-id and a hot-journal root are then admitted by the gate while the other two tiers refuse them; shipped: green, with `gate.measure` costing 0.44 ms per call on a seeded root |
| `RG-21` | before/after on the same worst-case script: pre-fix W2/W3/W4/W5 red with the reported `ModuleNotFoundError` (a sibling the copy carries as missing, from one refused `stat`/listing of the throwaway package directory); post-fix W1–W4 green, and W5 — a sustained refusal — red by design (`RD-152`) |
| `RG-22` | `431` limb: with `ConsoleHandler._drain_body` planted to a no-op the same item aborts and reports `IndexError: list index out of range` on the empty reply, and 20 of 20 refusals carrying a body answer their status and sentence shipped. `%` limb: no red state: new coverage, green on its first run (`RD-153`) |

## 15. The fifth review's four defects, and their closure

[`run-b4123a8825d5-review-5.md`](../plans/run-b4123a8825d5-review-5.md) returned four
defects against `b160708` — six of its seven fourth-review rows verified closed
red-first, `RG-18` closed for the stall shape only. All four are closed in this commit:
the decisions are `RD-161`…`RD-164`, and `RS-172`, `RS-173` and `RS-174` are discharged in
the register's §2.20 while `RS-179`…`RS-182` are opened in its §2.19. Every figure below is
this step's measurement on the project driver, not the review's.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-23` — the "one inbound deadline" does not bound a drip | the remaining budget was recomputed only *between* `_body_read` calls while one `rfile.read(count)` spans many socket operations that each re-arm the socket timeout, so inbound progress still extended the budget without limit: 9.13 s and 4.02 s against a 1.0 s budget, with three shipped documents denying it and no `drip` item in `tests/` (`RD-154`) | `ConsoleHandler._body_read` reads with `read1` - at most one socket read per pass - and recomputes the remaining budget before **every** pass; a read that expires keeps what arrived and marks the request expired. Measured: a concurrent `GET /` answers in 1.47 s, and the pre-fix read planted back holds it 5.0 s (`RD-161`, `R-OG-4.11`) | `test_web_security.MutatingRouteTests.test_a_drip_cannot_extend_the_inbound_budget`, with its own planted read (§4, §15.1) |
| `RG-24` — a stalled body is forwarded as `{}` and its answer is lost | `_read_body`'s `if not raw: return {}` could not tell "no body" from "a body not read", so a truncated request became an empty payload - `confirm` flipped to `false`, `max_bytes` disappeared - and the answer was lost to the reset `RG-07` closed: 477 bytes at `5bf8a24`, **0** at `b160708` (`RD-155`) | a body not read in full is `None` → `400` `BODY_MALFORMED` with the service handed nothing, and the declared remainder is consumed under a separate fixed close allowance (`CLOSE_DRAIN_SECONDS = 0.75`) so the answer survives the close **inside the close allowance**; a stream the timeout spent is reopened, since this host refuses further reads on it (`RD-162`, `R-OG-4.12`) | two items, one per shape (a stalled valid body, a stalled refused body), each with the pre-fix pair planted back (§4, §15.1) |
| `RG-25` — a lone non-empty `-shm` makes a healthy store unbindable and is misreported as a hot journal | a wal-index carries no un-rolled-back transaction, the store is intact, SQLite recreates the file, and the same root was **served** at `5bf8a24`; `unfinished_sidecar` collapsed three names into `PROBE_HOT_JOURNAL`, against `gate.py`'s own "each cause names itself" (`RD-156`) | three causes, one per sidecar name: `hot-journal` (`-journal`), `unfinished-wal` (`-wal`), `stale-wal-index` (`-shm`), each named by the gate, the opener and the write service. The refusal itself stays `RD-147`'s limb, carried by `RS-171` (`RD-163`, `R-OG-4.13` amendment) | `test_web_gate` (the cause and its collapse plant), `test_web_security.TierAgreementTests` (all three tiers), `test_web_reader` (§4) |
| `RG-26` — "answered in under 1 s" is not what the code does | the answer follows the deadline it is spent on: five samples at 1.00 / 1.01 / 1.01 / 1.00 / 1.01 s, while the item's own threshold is `< 2.5 s`; the sentence stood in the note's §4 and §14 rows and in the release document's verification row (`RD-157`) | the three carriers say "at the one-second budget (measured 1.00–1.02 s)", and each now names the close allowance that follows it (`RD-164`) | note §4 and §14, [`../releases/v2.4.0.md`](../releases/v2.4.0.md) |

`RG-23` and `RG-24` are the two that matter: both are peer-controlled inputs, both
produced a state the round's own sentences denied, and both were correct before the
commit that claimed to bound them. Neither was a new class — `RG-23` is `RG-18`
unfinished and `RG-24` is `RG-07`'s class returning through the new budget — which is
why the fix moves them together: one deadline that progress cannot extend, and one
allowance whose only job is to leave no declared byte behind the answer.

**Two consequences, stated rather than absorbed.** The close allowance means a request
holds the single serving thread for the body budget plus the allowance (`1.0 + 0.75 s`;
measured **1.754–1.774 s** over four never-finished requests, the review's 1.76–1.79 s and
the ITSO's 1.754–1.788 s), inside `R-OG-4.11`'s twice-the-budget ceiling (`RS-179`).
And a declared remainder that arrives after both allowances loses its own answer —
**inside** the allowance it is kept (measured at 1.2, 1.6 and 1.7 s), outside it the
close resets and the client reads `0` bytes (1.8 s and beyond), whether the peer paused
or kept sending (`RS-180`).

### 15.1 Red-first lines measured in the fifth-review fix round

| Finding | Line |
| --- | --- |
| `RG-23` | with `ConsoleHandler._body_read` replaced by the pre-fix per-call read (one `stream.read(count)`, the budget recomputed once per call), a 10-byte drip at half-budget holds a concurrent `GET /` **5.0 s**, over the item's `2 × budget` bound; shipped, the same client is answered in **1.47 s** |
| `RG-24` | with both pre-fix halves planted back (`_body_read` per call and `_read_body`'s `if not raw: return {}`), a 466-byte body arriving in two halves is forwarded as `{"action": "rotate", "confirm": false}` with `max_bytes` gone, and the answer is lost; shipped, the same call answers `400` with 466 readable bytes and the service is never called |
| `RG-24`, refused route | with the pre-fix read planted back, the same `403` item delivers **0 bytes** after the declared tail; shipped, it answers `403` with `Forbidden.` |
| `RG-25` | with `gate.SIDECAR_CAUSES` patched back to the three-to-one collapse, the lone-`-shm` root answers `hot-journal` again and the item's own cause assertion reddens; shipped, it answers `stale-wal-index` at the gate, the opener **and the write service** |
| `RG-26` | no red state: a wording correction, and the measurement it now quotes is the item's own 1.00–1.02 s band against its `< 2.5 s` threshold (`RD-164`) |

## 16. The sixth review's six defects and one evidence row, and their closure

[`run-b4123a8825d5-review-6.md`](../plans/run-b4123a8825d5-review-6.md) verified the four
fifth-review closures on measurement and returned six defects — every one a carrier,
docstring, register or test-robustness row — plus one informational row. All seven are
closed in this commit: the decisions are `RD-170`…`RD-176`, and `RS-190`/`RS-191` are opened
in the register's §2.22 while `RS-179` and `RS-180` are amended to what was measured. No
increment is at stake and no behaviour on the five reviews' closures is wrong.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-27` — `body_expired` is written three times and read nowhere, while its comment says two callers read it | the drain's second phase reacts to `remaining > 0` and the body reader to `len(raw) < length`, so the flag was dead state in the function that bounds a peer-controlled resource, and the `_body_read` docstring carried a second false sentence | the attribute, its comment and both sentences are **deleted**: `hasattr(server.ConsoleHandler, "body_expired")` → `False`, every measurement unchanged, and the 50 `test_web_security` items stay green with the same figures (`RD-170`) | `orchestration/web/server.py` |
| `RG-28` — the write service names no sidecar cause, and five carriers plus one item name say it does | `bridge.state_refusal` mapped every non-absent probe reason to `REFUSAL_NOT_A_STORE` | `bridge.REFUSAL_CAUSES` maps the three sidecar causes to their own sentence, so the tier now says the file the gate and the opener say; the planted collapse reddens the three-tier item, and the two pinned `test_web_service` items moved to the cause they now receive (`RD-171`) | `orchestration/bridge.py`, `tests/test_web_service.py`, `tests/test_web_security.py` |
| `RG-29` — the two stall items sit 0.20–0.25 s inside the allowance and a miss reads as `RG-24` returning | kept at 1.6/1.7 s, lost from 1.8 s, while both items paused 1.5 s | both pause a named `STALL_PAUSE = 1.2` s with the margin stated where the constant is declared (`RD-172`) | `tests/test_web_security.py` |
| `RG-30` — "at most 1.75 × the budget" is exceeded by the carriers' own sample | 1.754–1.788 s measured against a 1.75 s design maximum | every carrier says "the budget plus the close allowance (`1.0 + 0.75 s`; measured 1.754–1.774 s here)", and `RS-179` states the same band (`RD-173`) | note §15, release limitation, `RS-179` |
| `RG-31` — "the answer survives the close" is worded for a peer that keeps sending | a peer that **stops** for 1.8 s and then sends its declared remainder also loses its answer, on the mutating route and on the refused route | the three sentences are conditioned to "inside the close allowance", and `RS-180` is widened to "a remainder that arrives after both allowances, whether the peer paused or kept sending" (`RD-173`) | `CHANGELOG.md`, note §15, release limitation, `RS-180` |
| `RG-32` — the owed amendment is labelled `R-OG-4.9 (amendment)`, an id in force for another subject | `4.9` is the store gate, so a `spec/` write applying the amendment would rewrite that clause or duplicate the id | the amendment is renumbered **`R-OG-4.13`** and the header clause `RS-183` owes moves to **`R-OG-4.14`**, which removes the collision the review's own two rows created (`RD-174`) | register §2.3, `RS-183` |
| `RG-33` — the round's item count is stated one short | 6 added `def test_` less 1 removed is five, `1989 + 5 = 1994` | the note's §4 row says five, four in `test_web_security` and one in `test_web_gate` (`RD-175`) | note §4 |

`RS-183`…`RS-189` stand as the review recorded them; `RS-184` is carried rather than
absorbed (`RD-176`), and `RS-189`'s suite budget is re-measured below.

**The independent `tester` session** verified the same four code closures on its own
fixtures and returned **pass on all four**, with one Low and four informational rows,
settled in place rather than absorbed: the `-journal` sentence of the write service now
reads "carries a hot journal", the same noun phrase the gate and the opener use, so "one
cause, one sentence" holds literally across the three tiers (`RG-28`); the drain row of §4
names the commit its band came from and adds this commit's 22-sample band, so the design
maximum is read as a floor; the release's lone-`-shm` row says the three tiers all name the
cause instead of only refusing it; and the divergence for a state file that is not a
database is recorded as `RS-192`, outside this round's clause. Its remaining informational
row — an ignored `__pycache__/server.cpython-314.pyc` that still contains the deleted
attribute's name — is not a source site: `git grep` and `grep --include=*.py` both read
zero, and the file is rebuilt on import.

### 16.1 Red-first lines measured in the sixth-review fix round

| Finding | Line |
| --- | --- |
| `RG-28` | with `bridge.REFUSAL_CAUSES` patched to `{}`, `state_refusal(<lone -shm root>)` answers "The root carries no console state: state.sqlite3 cannot be read as a console store." and the three-tier item reddens on `service != REFUSAL_STALE_WAL_INDEX`; shipped, the same call answers "…carries a residual wal-index" and the gate, the opener and the write service name one cause |
| `RG-27` | no red state by construction — deleting dead state cannot change a measurement, which is the review's own conclusion; the check is `hasattr(server.ConsoleHandler, "body_expired")` → `False` and an unchanged `test_web_security` |
| `RG-29` | the boundary the constant is chosen against, measured here: `400` + 466 bytes at 1.2 / 1.6 / 1.7 s, `0` bytes from 1.8 s on the same fixture |
| `RG-30` | four samples of a never-finished declared body: 1.754 / 1.774 / 1.768 / 1.758 s, against the 1.75 s design maximum the old sentence called an upper bound |
| `RG-31` | the same fixture stopped at 1.8 s: status `0`, `0` bytes — the shape the old sentence attributed to a peer that keeps sending |

### 16.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver, five consecutive runs | `Ran 1994 tests`, `OK (skipped=11)`, exit 0 each: **169.7 s, 169.1 s, 168.0 s, 168.1 s, 165.1 s** — floor 1860 met 5 of 5 (`RD-80`); the last two runs are at this exact tree |
| Twelve-module guard set, one run at this tree | `Ran 197 tests`, `OK`, no skip line (89.4 s) |
| `test_web_service`, `test_web_security`, `test_web_gate` at this tree | `Ran 150 tests`, `OK` (27.5 s) — the three modules the round changed |
| Eight verification modules, one run each | 24 / 44 / 30 / 40 / 24 / 29 / 74 / 50 = **315**, every module `OK` |
| `test_web_gate`, `test_web_service` | 25 and 74 items, both `OK`; the two pinned sidecar items now assert the cause `bridge` answers (`RG-28`) |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip decorator in the eight modules (`RS-89`) |
| Red-first lines | `RG-28` with `bridge.REFUSAL_CAUSES` emptied the tier answers "…cannot be read as a console store" and the three-tier item reddens; `RG-29`/`RS-180` kept at 1.2 / 1.6 / 1.7 s and lost from 1.8 s; `RS-179` four samples 1.754 / 1.774 / 1.768 / 1.758 s; `RG-27` `hasattr(server.ConsoleHandler, "body_expired")` → `False` with every figure unchanged |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626 — no re-pin owed, no `spec/` or `old_spec/` write |
| Scope | no merge (`git rev-list --merges main..HEAD` → 0), no tag, no version branch (`RD-77`) |

## 17. The seventh review's five defects, and their closure

[`run-b4123a8825d5-review-7.md`](../plans/run-b4123a8825d5-review-7.md) verified the seven
sixth-review closures on measurement — all seven closed — and returned five Low defects:
four sentences and one request-shape item. All five are closed in this commit, one item is
added for the shape that had none, and no increment is at stake (all eight criteria were
green at both ends of the round). The decisions are `RD-177`…`RD-181`; `RS-193` and
`RS-194` stay open exactly as the review recorded them, and `RS-47` of run
`174c396c2829` is discharged because this is the commit its reopen condition named
(register §2.24).

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-37` — header totality and `CHANGELOG.md`'s "every response" are false for a request line carrying no version | `GET /`, `GET / HTTP/0.9` and a `POST … HTTP/0.9` each answered the fixed `Forbidden.` body alone — ten bytes, no status line, none of the five headers — because the library reads a two-word line as `HTTP/0.9` and skips both the status line and every header for it | `ConsoleHandler.parse_request` normalises `request_version` to the declared `HTTP/1.0` and refuses that shape `400` through the one `send_error`, so it carries the five headers, the masked body and the sanitised access line; one item sits beside the malformed-line item with the library's own `parse_request` as its plant; `CHANGELOG.md` is narrowed to what the tier writes, and the ITSO's wording is recorded as `R-OG-4.15` (`RD-177`) | `orchestration/web/server.py`, `tests/test_web_security.py`, `CHANGELOG.md`, register §2.3 |
| `RG-34` — the `STALL_PAUSE` comment claims a miss will not read as `RG-24` returning, and a miss reads as exactly that | both items assert only `assertEqual(status, 400/403, text)`, so a miss at 1.9 s reddens with `0 != 400` and nothing says why | the comment now says what changed — 1.2 s is 0.55 s inside the allowance where 1.5 s was 0.25 s, and a miss still reads as the status the answer did not get — and both items fail with a message naming the pause and the margin (`RD-178`) | `tests/test_web_security.py` |
| `RG-35` — note §4 states two pauses for the same two items | the rows carried from the fifth-review round still said 1.5 s while the row six lines below said `STALL_PAUSE = 1.2` | both rows name `STALL_PAUSE` (1.2 s) and their figures were **re-measured at that pause**: `400` + 466 bytes and `403` + 423 bytes, `0` bytes at 1.9 s (`RD-179`) | note §4 |
| `RG-36` — `RD-163` still names the owed amendment `R-OG-4.9` | `4.9` is the store gate, so a reader who follows the pointer finds no sidecar check | repointed to `R-OG-4.13`, with the renumber stated inline (`RD-180`) | register §1.9 |
| `RG-38` — `server.py` keeps the `1.75 x the budget` figure `RG-30` took out of every carrier | it was the only remaining `1.75` under `orchestration/` or `tests/` | one sentence: the budget plus the close allowance (`1.0 + 0.75 s`; measured 1.75–1.79 s), inside the twice-the-budget ceiling (`RD-181`) | `orchestration/web/server.py` |

### 17.1 Red-first lines measured in the seventh-review fix round

| Finding | Line |
| --- | --- |
| `RG-37` | before the fix all three shapes answered the bare body — `AssertionError: False is not true : Forbidden.`, ten bytes, no status line and none of the five headers; with the library's own `parse_request` planted back on the shipped handler the same item reports the bare body again, so the override is what carries the headers; shipped, each shape answers `HTTP/1.0 400 Bad Request` with all five and no `Server:` line |
| `RG-34` | with `STALL_PAUSE` planted at 1.9 s, `AssertionError: 0 != 400 : no answer 1.9 s after the first half: the pause landed outside the close allowance, it is not RG-24 returning; body ''`, and `0 != 403` with the same message on the refused shape; green at 1.2 s |
| `RG-35` | the two rows' figures re-measured at their own pause: `400` + **466** bytes and `403` + **423** bytes at 1.2 s, status `0` and `0` bytes at 1.9 s |
| `RG-36` | the register's remaining `R-OG-4.9` mentions all name the store gate or the amendment's parent clause; the `RD-163` pointer reads `R-OG-4.13` |
| `RG-38` | `grep -rn "1\.75" orchestration/ tests/` before: one hit, `server.py:154`; after: the measured band `1.75-1.79 s` inside the stated design maximum, and no sentence claiming an upper bound |

### 17.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver, three runs at this code | `Ran 1995 tests`, `OK (skipped=11)`, exit 0 each: **167.785 s**, **167.069 s**, and **169.792 s** at the commit itself (`68652a9`, clean tree before and after) — floor 1860 met 3 of 3 (`RD-80`); between the first two only the `STALL_PAUSE` comment and the carriers changed, never an assertion |
| Twelve-module guard set, one run | `Ran 197 tests`, `OK`, no skip line (88.902 s) — unchanged by this round |
| Eight verification modules, one run each | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **51** = **316**, every module `OK` |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip decorator in the eight modules (`RS-89`) |
| `RG-37` | before: three shapes answered `Forbidden.` alone, ten bytes, no status line, none of the five headers; after: each answers `400` with the five headers and no `Server:`, and the library's `parse_request` planted back reddens the item; `test_web_security` 50 → **51** items |
| `RG-34`, `RG-35`, `RG-36`, `RG-38` | the four lines of §17.1; no behaviour moves and no item count changes on any of them |
| `R-OG-4.15` | recorded in register §2.3, **not** written back: no `spec/` write (`RD-63`), so the working blob is unchanged |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626 — no re-pin owed |
| Files touched | one code module (`orchestration/web/server.py`), one test module (`tests/test_web_security.py`), four carriers (`CHANGELOG.md`, this note, the register, the release document); no asset, no guard module, no `PENDING` move (`DECLARED_COUNT` stays 23) |
| Scope | no merge (`git rev-list --merges main..HEAD` → 0), no tag, no version branch, no `spec/` or `old_spec/` write (`RD-77`) |

## 18. The eighth review's two defects, and their closure

[run-b4123a8825d5-review-8.md](../plans/run-b4123a8825d5-review-8.md) verified the seventh
review's five rows at `c9c3c39` — four closed outright and `RG-37` closed for its three
named shapes — and returned two defects, both fixable by this step. Both are closed in code,
each with the item that carries its plant; two items are added and none removed
(`1995 + 2 = 1997`). No increment is at stake: all eight `W0`…`W7` criteria were green at
`c9c3c39` and stay green. The decisions are `RD-185`…`RD-187`; `RS-195` closes by its own
reopen condition, `RS-193` is discharged on both limbs, and the corrected `R-OG-4.15`
wording stays owed to the next `spec/` write as `RS-199`. The gate rows are §18.2 and the
red-first lines are §18.1.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-39` — one request line answers twice, and the totality claim is still false for that shape | `ConsoleHandler.parse_request` ran its `HTTP/0.9` guard **after** `super().parse_request()`, so a `GET / HTTP/0.9` line whose header block the library refuses (its cap of 100 headers, or a 65 536-byte header line) answered a 30-byte bare body **and** a complete `400` — 475 bytes, two responses and two access lines (`GET - 431`, `GET - 400`) where pre-fix it answered 30 bytes and one line; the same guard doubled `HTTP/9.9`, `HTTP/2.0`, `FOO/1.1` and a two-word non-`GET` line on CPython 3.11.16, while `pyproject.toml` declares `>=3.11` | the version is normalised inside `send_error`, through a named `_declared_version` called before the first byte, so no status this tier writes is headered-less whichever class decided it and the guard cannot fire on a path that has already answered; the guard keeps its refusal limb, which is the one answer an empty request line gets. One item sits beside the version-less one: a `GET / HTTP/0.9` line with 101 headers and one with a 65 536-byte header line must each read **exactly one** status line and one access line, and removing `_declared_version` reddens it (`RD-185`) | `orchestration/web/server.py`, `tests/test_web_security.py` |
| `RG-40` — the stall items' failure message explains one miss mode and would misname the other | both items said the pause landed "outside the close allowance", which is the reset's cause; the other miss — a tail landing *inside* the one-second budget — reads `200 != 400` at pauses of 1.00 / 0.90 / 0.60 s, so at the shipped 1.2 s the sentence would name the wrong cause | both items hand their failure to one `stall_message` helper that branches on `status == 0`: the reset names the close allowance, and any other status names the budget and prints the status it got. A control item reads both sentences and both call sites, and the `STALL_PAUSE` comment now states the ≤0.20 s lower margin beside the 0.55–0.60 s upper one (`RD-186`) | `tests/test_web_security.py` |

### 18.1 Red-first lines measured in the eighth-review fix round

| Finding | Line |
| --- | --- |
| `RG-39` | before the fix, both header-refusal shapes: `AssertionError: False is not true : 101 headers: the answer carries no status line: 'The request could not be read.HTTP/1.0 400 Bad Request\r\nDate'`, and the same on `65536-byte header line`. After: `HTTP/1.0 431 Request Header Fields Too Large`, 465 bytes, one access line `GET - 431`, the five headers and no `Server:`; with `_declared_version` removed the same shapes read 60 bytes, **two bare bodies**, **zero** status lines and two access lines (`GET - 431` then `GET - 400`) |
| `RG-39`, the nine-shape sweep (driver and CPython 3.11.16) | `GET /` → `400`, `GET / HTTP/0.9` → `400`, 101 headers → `431`, a 65 536-byte header line → `431`, an empty request line → `400`, `HTTP/9.9` → `505`, `HTTP/2.0` → `505`, `FOO/1.1` → `400`, a two-word non-`GET` line → `400`; every one answers exactly one status line and one access line, where the plant gives 3.11.16 two answers on the four shapes that interpreter leaves un-normalised |
| `RG-40` | at `STALL_PAUSE = 1.9` s: `AssertionError: 0 != 400 : no answer 1.9 s after the first half: the reset discarded it, so the pause landed outside the close allowance and this is not RG-24 returning; body ''`, and `0 != 403` with the same sentence on the refused shape; at `0.9` s: `AssertionError: 200 != 400 : the tail landed inside the one-second budget rather than past it: the tier read the body all at once and answered 200 where this item expects 400, so 0.9 s was not past the budget; body 'HTTP/1.0 200 OK\r\nDate: …'`; green at the shipped `1.2` s |

### 18.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver | `Ran 1997 tests in 175.808s`, `OK (skipped=11)`, exit 0 — floor 1860 met (`RD-80`); `1995 + 2 = 1997`, nothing removed |
| Eight verification modules, one run each | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **53** = **318**, every module `OK` |
| Twelve-module guard set, one run | `Ran 197 tests in 89.892s`, `OK`, no skip line (`RD-81`) |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip site added |
| Header totality, the new limb | the two header-refusal shapes on a `HTTP/0.9` line answer one `431` with the five headers; the nine-shape sweep answers once on the driver and on CPython 3.11.16 |
| Stall messages | the reset sentence at 1.9 s and the budget sentence at 0.9 s, green at 1.2 s; the control item reads both sentences and both call sites |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626; no re-pin owed, no `spec/` or `old_spec/` write (`RD-63`) |
| Coverage | unchanged at 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); no clause added |
| Scope | no merge, no tag, no version branch; only the task branch at `HEAD` (`RD-77`) |

## 19. The ninth review's four defects, and their closure

[run-b4123a8825d5-review-9.md](../plans/run-b4123a8825d5-review-9.md) verified the eighth
review's two rows at `35567bb` — both **closed** on measurement, on both interpreters and by
both independent sessions — and returned four defects, all fixable by this step. All four
are closed here; **four items are added** and none removed (`1997 + 4 = 2001`). No increment
is at stake: all eight `W0`…`W7` criteria were green at `35567bb` and stay green. The
decisions are `RD-194`…`RD-198`; `RS-200`, `RS-201` and `RS-193` close by their own reopen
conditions (register §2.30). Gate rows are §19.2, red-first lines §19.1.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-41` — Medium. The gate identity does not reproduce: 2 red of 6 full discovers at one fixture | two independent sessions read `FAILED (errors=1, skipped=11)` at `test_web_security.MutatingRouteTests.test_each_mutating_route_answers_503_with_one_line_and_no_change` → `support/web_fixtures.snapshot` → `connect` → `sqlite3.OperationalError: unable to open database file`, while `test_web_security` alone was green 53/53, and three carriers stated a flat green — a reservation records an absence, it does not license a claim no second session reproduces | `web_fixtures.connect` takes the `RD-152` shape: three attempts 0.05 s apart, the failed one forgotten, and the last failure re-raised carrying the path, `os.name`, the `errno`/`winerror`/`sqlite_errorname` attributes and whether the file **and** its directory exist at that instant — so an occurrence the retry does not absorb names itself. Two items in `test_web_server` hold each limb, and the carriers state the census instead of an identity. The mechanism stays **unnamed**: it was not reproducible on demand, and this note does not claim it was found (`RD-194`) | `tests/support/web_fixtures.py`, `tests/test_web_server.py` |
| `RG-42` — Low. The reason recorded for the stall control item is measurably false, and the mode it excludes is deterministic | the early-tail mode answers `200` in **3 of 3** repeats at 0.60 / 0.90 / 1.00 s, so a behavioural item was available and was not what shipped | one item runs the shipped rotating shape at a **local** `EARLY_TAIL_PAUSE = 0.6` s, asserts the `200` the tier answers after reading the declared body all at once, that the service was called exactly once (the body was forwarded, not refused), and the sentence the miss would carry; `stall_message` takes an explicit `pause` so that sentence prints the pause the observation used, and the control item pins the argument. The reason `RD-187` records for that control (`RD-186`'s round) is amended in place to "the shipped pause cannot reach it, so the control measures it at a pause that does" (`RD-195`) | `tests/test_web_security.py` |
| `RG-43` — Low. The refused-route plant limb names one cause for two misses | at a pause inside the one-second budget the plant keeps its `403` and nothing is discarded, so "the plant kept an answer the reset discards" named the reset for a tail that landed **inside** the budget | `plant_message` branches on the observation: a kept answer (the deadline was never spent) or a plant that answers nothing either (it no longer separates the shipped read from the pre-fix one). The control item reads both sentences and asserts the refused item routes its plant through it; the elapsed-time alternative was rejected because it would pin a wall-clock band into a budget whose margin this host has already moved twice (`RS-179`, `RS-180`) (`RD-196`) | `tests/test_web_security.py` |
| `RG-44` — Low. `RD-185`'s premise — the empty request line's one answer — is asserted by no item | the property is the reason the `send_error` normalisation was chosen over gating the guard on the parsed result, and `grep` found no item behind it, so it could regress unobserved | one item beside the version-less one sends `b"\r\n\r\n"` and requires exactly one `HTTP/1.0 400` with the five headers, no `Server:` and one access line, with `_declared_version` removed as its plant (`RD-197`) | `tests/test_web_security.py` |

### 19.1 Red-first lines measured in the ninth-review fix round

| Finding | Line |
| --- | --- |
| `RG-41` | with the pre-fix `connect` in place: `sqlite3.OperationalError: unable to open database file` straight out of the fixture after **one** attempt, and `AssertionError: 1 != 3 : unable to open database file` for the diagnostic item — no path, no interpreter, no existence fact. Shipped: three attempts over 1.05 s, the connection opens, `snapshot(root)["runs"] == 1`, and a permanent refusal reads `unable to open database file; 3 attempts on the fixture's store over 1.05 s [path=… file_exists=False directory_exists=True os.name=nt file_stat=unstatable:FileNotFoundError:2 directory_stat=directory sqlite_errorname=SQLITE_CANTOPEN]` — the window and the two `*_stat` subjects are the tenth-review fix's (§20.1) |
| `RG-42` | at the class constant instead of the local pause: `AssertionError: 400 != 200 : the tail was past the one-second budget after all: the tier answered 400 where the all-at-once mode answers 200, so 1.2 s was not inside the budget; body 'HTTP/1.0 400 Bad Request\r\nDate: Tue, 08 '`. Shipped: `200` at 0.6 s with one service call and the budget sentence naming `0.6 s` and `200` |
| `RG-43` | at a 0.9 s pause, where the subject passes and only the plant reddens: `AssertionError: 403 != 0 : the plant kept the answer (403) and nothing was discarded: the tail landed inside the one-second budget, so the pre-fix read drained it and the deadline was never spent; body 'HTTP/1.0 403 Forbidden\r\nDate: Tue, 08 De'`; this is the line the shipped assertion emits again after `RG-50` — the item asserts the two halves separately instead of one tuple, because `unittest` renders a tuple comparison as a diff and appends the message after it (§20.1) |
| `RG-44` | against the pre-`RG-39` handler (the library's own `parse_request` and no `_declared_version`): `AssertionError: False is not true : the answer carries no status line: ''` — the library returns `False` for a line with no word and writes nothing. Shipped: 445 bytes, one `HTTP/1.0 400`, five headers, no `Server:`, one access line |

### 19.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver | **eight green of ten full discovers across three sessions at `7671b43`**, the two reds at `test_each_mutating_route_answers_503_with_one_line_and_no_change` → `snapshot` → `connect` (`RG-46`, `RG-48`); this step's own runs at the fix commit are §20.2. The round's instruments measured `Ran 2001 tests`, `OK (skipped=11)`, exit 0 per run — floor 1860 met (`RD-80`); `1997 + 4 = 2001`, nothing removed (`RD-198`) |
| Eight verification modules, one run each | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320** (was 318), every module `OK` |
| Twelve-module guard set, one run | `Ran 197 tests`, `OK`, no skip line, re-measured after each round of carrier edits — 92.270 s, 87.192 s, 90.264 s, 92.702 s and 88.228 s (`RD-81`); neither touched module is a member |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip site or skip decorator added |
| The round's items | **4** added `def test_`, **0** removed; **2** removed lines matching `assert`, folded into one tuple assertion of equal strength, and **0** removed lines matching `skip` (`RG-47`); `1997 + 4 = 2001` |
| The fixture's retry | two attempts refused then the real open: the connection opens and the snapshot reads one run; three refusals raise one sentence carrying the path, `file_exists`, `directory_exists` and `os.name` (amended by the tenth-review fix: the window is `CONNECT_PAUSES = (0.05, 1.0)` = 1.05 s and the sentence carries `file_stat`/`directory_stat`, §20.1) |
| The early-tail mode | `200` at 0.6 s with one forwarded body — the mode `RD-186` called unreachable, measured at a pause inside the one-second budget |
| Header totality, the empty line | one `400` with the five headers and one access line for `b"\r\n\r\n"`; planted, zero status lines |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626; no re-pin owed, no `spec/` or `old_spec/` write (`RD-63`) |
| Coverage | unchanged at 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); no clause changes bucket |
| Scope | no merge, no tag, no version branch; only the task branch at `HEAD` (`RD-77`) |

## 20. The tenth review's five defects, and their closure

[run-b4123a8825d5-review-10.md](../plans/run-b4123a8825d5-review-10.md) re-proved
`RG-42`, `RG-43` and `RG-44` closed on its own probes and mutations, and returned **five
defects** (`RG-46` Medium, `RG-47`…`RG-50` Low), every one of them fixable by this step.
All five are closed here, in the five carriers the review named, and **three items are
added** and none removed (`2001 + 3 = 2004`). No increment is at stake: all eight
`W0`…`W7` criteria were green at `7671b43` and stay green. The decisions are
`RD-202`…`RD-206`; gate rows are §20.2, red-first lines §20.1.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-46` — Medium. `RG-41` is not closed: the retry does not absorb the mechanism, and one carrier said it did | ten full discovers across three sessions at `7671b43` gave eight green and two red, both at `test_each_mutating_route_answers_503_with_one_line_and_no_change` → `snapshot` → `connect`; the window the retry spanned was `3 × 0.05 = 0.10 s`, and the live diagnostic read `file_exists=False directory_exists=False`, which is what `Path.is_file()`/`is_dir()` return for **any** `OSError` | (a) `store_diagnostics` asks `os.stat` in `try/except OSError` and prints `file_stat=`/`directory_stat=` with the platform's own `errno`/`winerror`, so the next occurrence separates removed, unreadable and unstatable; (b) the fixture's root is no longer a `TemporaryDirectory` deleted in `close()`/`tearDownClass` — both `RunningServer`s build it with `new_root()` and `close()` only stops the server, so no teardown can delete a root a later item still reads, as every `achat` fixture already behaves; (c) the retry pauses are `CONNECT_PAUSES = (0.05, 1.0)`, a **1.05 s** window instead of 0.10 s; (d) the carriers state the census this review measured and **drop "absorbed"** — the mechanism stays unnamed (`RS-209`, `RS-210`) | `tests/support/web_fixtures.py`, `tests/test_web_server.py` |
| `RG-47` — Low. "0 removed line matching `assert` or `skip`" is false at this commit | `git diff 35567bb..7671b43 -- tests/` removes **2** lines matching `assert` — the `RG-43` plant pair, folded into one tuple assertion of equal strength — and 0 matching `skip` | the carriers now read "**2** removed `assert` lines, folded into one tuple assertion of equal strength; **0** removed `skip` lines" | note §4/§19.2, release row, register §5.7 |
| `RG-48` — Low. The register's §5.7 introduction states a run count its own table contradicts | the section opened "Three full-discover runs at this code" and its first row read "five full discovers … all green", and two of the five were themselves a later addition | one number in every place, stated as the aggregate census (`RD-203`) | note §4, §19.2, release row, register §5.7, `RD-194` |
| `RG-49` — Low. The two new fixture items are pinned to the constant they exist to protect | with `fixtures.CONNECT_ATTEMPTS = 1` — the retry disabled — **both items stayed green**, so they locked the diagnostic text and not the retry | each item now asserts the literal (`assertEqual(len(attempts), 3, …)`, `assertEqual(len(calls), 3, …)`) and keeps the constant as its second limb, and a third item records the pauses the loop actually takes and requires them to span more than the 0.10 s window the review measured the condition outliving | `tests/test_web_server.py` |
| `RG-50` — Low. The `RG-43` red-first line five carriers quote cannot be emitted by the shipped assertion | `unittest` renders a tuple comparison as a diff and appends the message after it, so the shipped tuple assertion emitted `- 'Forbidden.') : the plant kept the answer (403) …` | the refused-route item asserts the two halves separately, with `plant_message` on each, so the shipped line is again the `403 != 0 : the plant kept the answer (403) …` sentence the carriers quote — measured at a 0.9 s pause (§20.1) — and `plant_message`'s two branches are untouched | `tests/test_web_security.py`, note §19.1 |

### 20.1 Red-first lines measured in the tenth-review fix round

| Finding | Line |
| --- | --- |
| `RG-46`, root survival | with the pre-fix cleanup planted back into `RunningServer.close()`: `AssertionError: False is not true : C:\Users\<user>\AppData\Local\Temp\console-fixture-pmcod1xw\state\state.sqlite3` — the root the class had just seeded is gone. Shipped: the store is still a file after `close()` and `snapshot` reads `runs == 1` |
| `RG-46`, diagnostics | with the pre-fix `is_file()`/`is_dir()` form: `AssertionError: 'file_stat=unstatable:FileNotFoundError' not found in "unable to open database file; 3 attempts on the fixture's store over 0.10 s [path=… file_exists=False directory_exists=False os.name=nt]"` — two `False` facts and no reason. Shipped: `file_stat=unstatable:FileNotFoundError:2 directory_stat=directory` beside them |
| `RG-46`, window | at the pre-fix flat 0.05 s pauses: `AssertionError: 0.1 not greater than 0.1 : the window the retry spans: [0.05, 0.05]`. Shipped: `[0.05, 1.0]` |
| `RG-49` | with `fixtures.CONNECT_ATTEMPTS = 1`: `AssertionError: 1 != 3 : [(WindowsPath('C:/Users/<user>/AppData/Local/Temp/tmpd8jykq2c/state.sqlite3'),)]` and `AssertionError: 1 != 3 : unable to open database file; 1 attempts on the fixture's store over 1.05 s [path=… file_exists=False directory_exists=True os.name=nt file_stat=unstatable:FileNotFoundError:2 directory_stat=directory]` — the two items that exist to protect the retry redden when it is disabled |
| `RG-50` | at a 0.9 s pause, the shipped item's own line: `AssertionError: 403 != 0 : the plant kept the answer (403) and nothing was discarded: the tail landed inside the one-second budget, so the pre-fix read drained it and the deadline was never spent; body 'HTTP/1.0 403 Forbidden\r\nDate: Tue, 08 De'` |

### 20.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver | **five full discovers at this code, five green**: `Ran 2004 tests` each, `OK (skipped=11)`, exit 0 — 182.926 s, 184.878 s, 174.247 s, then a **concurrent pair** at 186.381 s and 181.054 s; floor 1860 met on every one (`RD-80`), and one more run at the committed tree read `Ran 2004 tests in 173.312s`, `OK (skipped=11)` |
| The round's items | **3** added `def test_`, **0** removed; **3** removed lines matching `assert` (the tuple opener replaced by two asserts, and the two constant comparisons tightened rather than relaxed), **0** removed lines matching `skip`; `2001 + 3 = 2004` |
| Eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320** — unchanged, because this round's three items are in `test_web_server` |
| Twelve-module guard set, one run | `Ran 197 tests`, `OK`, no skip line (`RD-81`) — 91.276 s before the carrier edits and **93.719 s** after them |
| Documentation and static-scan modules, one run | the named seven: `Ran 146 tests`, `OK`, 2.327 s — the reproducible figure that replaces `Ran 139 tests` |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip site and no decorator added (`RS-89`) |
| The fixture's sentence | `unable to open database file; 3 attempts on the fixture's store over 1.05 s [path=… file_exists=False directory_exists=True os.name=nt file_stat=unstatable:FileNotFoundError:2 directory_stat=directory sqlite_errorname=SQLITE_CANTOPEN]` |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626; no re-pin owed, no `spec/` or `old_spec/` write (`RD-63`) |
| Scope | no merge, no tag, no version branch; `PENDING` empty and 23 declared modules on disk |
| Coverage | unchanged at 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); no clause changes bucket |
| Not claimed | the fixture's mechanism is still unnamed (`RS-210`): five green runs here do not close it, and this note does not say the window "absorbs" the event |

## 21. The eleventh review's five defects, and their closure

[run-b4123a8825d5-review-11.md](../plans/run-b4123a8825d5-review-11.md) closed `RG-47`,
`RG-49`, `RG-50` and the evidence row on its own plants, left `RG-46` **open** and returned
**five defects** (`RG-51` Medium, `RG-52`…`RG-55` Low), every one of them fixable by this
step. All five are closed here, in the carriers and the two support modules the review
named, and **five items are added** and none removed (`2004 + 5 = 2009`). No increment is
at stake: `W0`–`W6` pass and `W7`'s carrier text is what `RG-52` and `RG-53` returned. The
decisions are `RD-212`…`RD-217`; red-first lines are §21.1, gate rows §21.2.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-51` — Medium. `RG-46` is not closed: the fixture's store refusal reproduces at `96597d6`, and the diagnostic names the seeded root absent | thirteen full discovers at `96597d6` across three sessions: ten green, three red, every red at `test_each_mutating_route_answers_503_with_one_line_and_no_change` → `fixtures.snapshot` → `connect`, `file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2`, the seeded root directory **absent**, all three roots gone from disk afterwards | (a) the roots leave the directory an actor outside the process owns: `new_root()` creates them in `build/tmp/console-fixtures/<pid>-<token>/` (`FIXTURE_TREE`) and `copy_root()` follows it; (b) a root whose directory is gone is **seeded again** before the next attempt (`restore_when_absent`, `_restored`), a limb that fires only on absence and so cannot sit under a byte-identity comparison; (c) the carriers state the census — ten green of thirteen at `96597d6`, **five green of five here** (184.691 s, 187.441 s, 177.003 s, 177.261 s, 173.457 s — `RG-56`, `RD-228`) — and none of them calls the event absorbed, named or eliminated (`RS-210`) | `tests/support/web_fixtures.py`, §4, §21.2, release row |
| `RG-52` — Low. `RD-194` still says the retry "absorbs the transient" | the register's answered-question column of `RD-194`, while `RD-202`/`RS-210` claimed the word was dropped | that column now reads "the retry **bounds** the transient and the carriers state the census; a red inside the bound names its own cause", and `RD-202`'s list names the column as a place the word was dropped | `docs/tasks/run-b4123a8825d5-decisions.md` (`RD-194`, `RD-202`, `RD-213`) |
| `RG-53` — Low. The run count is five where the same rows print six timings | note §20.2, register §5.9 and the release gate row stated "five full discovers" over six timings, while note §4 and the release Status stated five for the same set | one census and its own list in all four places: ten green of thirteen at `96597d6` across three sessions, then **five** full discovers at this code — 184.691 s, 187.441 s (a concurrent pair), 177.003 s, 177.261 s and 173.457 s — each `Ran 2009 tests`, `OK (skipped=11)`, exit 0 | §4, §21.2, register §5.11, release row |
| `RG-54` — Low. The new window item is satisfied by a 0.101 s window | `len(pauses) == 2 and sum(pauses) > 0.1` stayed green at `(0.05, 0.051)` and at `(0.05, 0.06)`, so an edit that cut the shipped 1.05 s by ninety percent stayed green | the item keeps the measurement of the shipped loop and pins the literal floor `assertGreaterEqual(sum(pauses), 1.0, …)` instead of comparing against `sum(CONNECT_PAUSES)`, which would restore the vacuity `RG-49` removed; the constant stays the second limb in the two items beside it | `tests/test_web_server.py` |
| `RG-55` — Low. Every full discover leaves ~236 roots and ~22 MB in the OS temp directory, with no retention rule and no cleanup | one full discover took `%TEMP%\console-fixture-*` from 0 to 236 roots / 304 files / 22 301 436 bytes and left them; a 38-item module run added 18 and deleted 0 | one retention rule for `console-fixture-*`, scoped to the process that made the roots: `PROCESS_ROOTS` holds the `pid`-named tree, `sweep_process_roots()` is registered with `atexit`, and `sweep_tree(path)` removes a named tree, so a sweep cannot delete anything a concurrent session still reads. Measured at exit in a child interpreter (§21.1), and after two concurrent full discovers `build/tmp/console-fixtures` holds **0 entries / 0 bytes** | `tests/support/web_fixtures.py`, §21.1 |

### 21.1 Red-first lines measured in the eleventh-review fix round

| Finding | Line |
| --- | --- |
| `RG-51`, root location | at `5431507`'s `new_root()`: `root= C:\Users\<user>\AppData\Local\Temp\console-fixture-n0urb01k`, `under_system_temp=True` — the pre-fix root is in the directory the review watched a population fall out of. Shipped: `build/tmp/console-fixtures/<pid>-<token>/console-fixture-*` |
| `RG-51`, the five new items | against the pre-fix support module (`96597d6`'s `web_fixtures.py` on a scratch `support` package): `AttributeError: module 'support.web_fixtures' has no attribute 'process_tree'`, `… 'sweep_tree'`, `… 'restore_when_absent'` — `Ran 10 tests … FAILED (failures=0, errors=5)`. **Four** of the five items redden that way, not five: `test_the_process_tree_is_swept_when_the_interpreter_exits` runs a child that imports whatever module is on disk, so a pre-fix module cannot redden it and it **passes** there. That item's own plant is the registration: `atexit.register(sweep_process_roots)` neutered gives `AssertionError: True is not false : the tree the child created: …\48744-p47spr4x`, and the twelfth review measured both halves of this row independently (`RG-57`, `RD-229`; tester `T12-02`) |
| `RG-51`, the absent root itself | with no restorer registered, the review's own sentence: `OperationalError: unable to open database file; 3 attempts on the fixture's store over 1.05 s [path=… file_exists=False directory_exists=False os.name=nt file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2:3 sqlite_errorname=SQLITE_CANTOPEN]`. Shipped: the root is seeded again before the next attempt and the store reads `runs == 1` |
| `RG-54` | with `CONNECT_PAUSES = (0.05, 0.051)`, the window `RG-54` measured: `AssertionError: 0.101 not greater than or equal to 1.0 : the window the retry spans: [0.05, 0.051]`. Shipped `(0.05, 1.0)`: `1.05`, green |
| `RG-55` | a four-fixture module run at the pre-fix module leaves four roots in the system temp directory (`%TEMP%\console-fixture-*`: 59 → 63); shipped, the same run leaves `0` there and `build/tmp/console-fixtures` with `0` entries at exit, measured again in a child interpreter that creates a root and exits |

### 21.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver | **five full discovers at this code, five green**: `Ran 2009 tests` each, `OK (skipped=11)`, exit 0 — 184.691 s and 187.441 s launched as a **concurrent pair**, then 177.003 s, 177.261 s and 173.457 s, the last two after the carrier edits; floor 1860 met on every one (`RD-80`) |
| The census this replaces | at `96597d6`: thirteen full discovers across three sessions, **ten green and three red**, every red at the fixture's store open with the root absent — the eleventh review's figure, restated and not disputed (`RG-51`) |
| The round's items | **5** added `def test_`, **0** removed; **1** removed line matching `assert` — `assertGreater(sum(pauses), 0.1, …)` replaced by the literal floor `assertGreaterEqual(sum(pauses), 1.0, …)`, a tightening — and **0** matching `skip`; `2004 + 5 = 2009` |
| The fixture's population | pre-fix `%TEMP%\console-fixture-*` grew by **4** in one four-fixture module run; at this code **0** there. `build/tmp/console-fixtures` held **0 entries / 0 bytes** after two concurrent full discovers — a figure this step states as **conditional and measured**, not as the rule: the twelfth review measured a store handle still open at interpreter exit defeating `rmtree`, with `ignore_errors=True` swallowing the refusal and leaving the whole tree (2 of 7 of its full discovers: 7 193 982 B and 10 208 638 B; `CLOSED … survived= False` against `OPEN … survived= True`). This step closes the handles the fixtures opened, retries three times and prints a survivor instead of swallowing it; the rule and this step's own census are §22.2 (`RG-58`, `RD-225`). The 63 roots the pre-fix runs left in `%TEMP%` fell to **0** within four minutes while no suite of this session was creating any — the deleter is outside the process (`RS-212`), and the roots now live where it does not reach |
| Eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320** — unchanged, because this round's five items are in `test_web_server` |
| Twelve-module guard set, one run | `Ran 197 tests`, `OK`, no skip line (`RD-81`) — 93.667 s after the carrier edits |
| Documentation and static-scan modules, one run | the named seven: `Ran 146 tests`, `OK`, 2.444 s |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip site and no decorator added (`RS-89`) |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626; no re-pin owed, no `spec/` or `old_spec/` write (`RD-63`) |
| Scope | no merge, no tag, no version branch; `PENDING` empty and 23 declared modules on disk; `orchestration/`, `acpgen/` and `achat/` byte-identical to `96597d6` |
| Coverage | unchanged at 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); no clause changes bucket |
| Not claimed | the deleter of a live root is still unattributed (`RS-212`) and a re-seeded store carries new run ids (`RS-217`): this round moves the roots out of the reaper's directory and re-seeds on absence, and it does not call the event absorbed or eliminated |

## 22. The twelfth review's five defects, and their closure

[run-b4123a8825d5-review-12.md](../plans/run-b4123a8825d5-review-12.md) closed `RG-51`,
`RG-52`, `RG-54` and `RG-55`'s population on its own plants, closed `RG-53` in the four places
it named and returned **five defects** (`RG-58` Medium, `RG-56`, `RG-57`, `RG-59`, `RG-60`
Low), every one of them fixable by this step. All five are closed here, in the two files the
review named and in its own carriers, and **two items are added** and none removed
(`2009 + 2 = 2011`). No increment is at stake: `W0`–`W6` pass and `W7`'s carrier text is what
`RG-56`, `RG-57` and `RG-60` returned. The decisions are `RD-225`…`RD-231`; red-first lines are
§22.1, gate rows §22.2, reservations §2.36 of the register.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-58` — Medium. The retention rule is conditional and silent: a store handle still open at interpreter exit leaves the **whole** per-process tree, and every carrier says it left nothing | `shutil.rmtree(..., ignore_errors=True)` turned one locked file into a silent no-op on the whole tree — reproduced directly (`CLOSED … survived= False` against `OPEN … survived= True`) and inside real runs (**2 of 7** full discovers ended with 7 193 982 B and 10 208 638 B) | all three limbs the review allows, not one: the exit sweep **closes the store handles the fixtures opened** (`STORE_HANDLES`, `_close_store_handles`) before it asks the file system to remove anything; `sweep_tree()` **retries** `SWEEP_ATTEMPTS = 3` times over `SWEEP_PAUSES = (0.05, 0.2)` and collects garbage between attempts; and a tree that still stayed is **recorded with its entry and byte count** (`SWEEP_SURVIVORS`, `_measure`) and printed once on stderr at exit (`_report_survivors`) instead of being swallowed. The exit item's child now seeds a store, opens it and leaves the handle open, so the item reddens on the shape it is the control for (§22.1), and the four carriers state the conditional outcome (§21.2, register §5.11 and §5.13, `CHANGELOG.md`, the release's gate row, Limitations and Status) | `tests/support/web_fixtures.py`, `tests/test_web_server.py`, §21.2, §22.2 |
| `RG-56` — Low. The note counts the same run set as three and as five | §4's own row said "five full discovers" and "three green of three at this code" in one sentence; the `RG-51` and `RG-53` closure rows said three | **five** in all three places, with the five timings under the number — the same set §21.2, the register and the release print | §4, §21, §21.2 |
| `RG-57` — Low. The red-first row for "the five new items" does not reproduce, and one of the five cannot redden that way at all | measured on a scratch `support` package carrying `96597d6`'s module: `Ran 10`, **failures 0**, errors 5, with `test_the_process_tree_is_swept_when_the_interpreter_exits` **passing** | the row is corrected rather than annotated: four of the five items redden against the pre-fix module, the fifth item's own plant is named (`atexit` registration neutered → `AssertionError: True is not false : the tree the child created: …`), and the row says why the child cannot redden on a pre-fix module | §21.1 |
| `RG-59` — Low. The restore limb is unguarded: a restorer that raises replaces the named refusal and loses `file_stat=`/`directory_stat=` | with `CONNECT_ATTEMPTS = 1` and a raising restorer: `PermissionError: [Errno 13] restore refused`, and `"file_stat=" in str(error)` → **False**; a dangling junction escapes the same way (`FileExistsError: [WinError 183]`) | the restore and the open are **one** `try` catching `(sqlite3.Error, OSError)`, so a refusing restorer is the attempt's own failure: it is retried and the last one is re-raised with the path, `file_stat=`, `directory_stat=` and the attempts sentence. Shipped: `PermissionError: [Errno 13] restore refused; 1 attempts on the fixture's store over 1.05 s [path=… file_exists=False directory_exists=False os.name=nt file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2 errno=13]`, measured red first (§22.1) | `tests/support/web_fixtures.py`, `tests/test_web_server.py` |
| `RG-60` — Low. One bare OS account name was added to a tracked carrier by the round that redacts them everywhere else | `docs/plans/run-b4123a8825d5-review-11.md:71` carried the local account name in a path | redacted at `:71`, in the twelfth review's own record that quotes it, and in this register's `RD-224` and §5.12 row, which quoted it while describing it. `git grep` for the account-name prefix returns **3** occurrences in **2** files, every one of them written before this run and outside this step's scope; the placeholder `<user>_` carries the count that remains (`RD-230`) | `docs/plans/run-b4123a8825d5-review-11.md`, `docs/plans/run-b4123a8825d5-review-12.md`, `docs/tasks/run-b4123a8825d5-decisions.md` |

### 22.1 Red-first lines measured in the twelfth-review fix round

| Finding | Line |
| --- | --- |
| `RG-58`, the sweep (`_close_store_handles` made a no-op in a copy of the support module) | `AssertionError: True is not false : the tree the child created: …\console-fixtures\36240-dfvei_xt`, and the independent probe prints what stayed: `web_fixtures: the sweep could not remove … (3 entries, 94208 bytes)`. Shipped, the same child reads `survived= False` and prints nothing |
| `RG-58`, the survivor record (the pre-fix one-shot `sweep_tree` planted back) | `AssertionError: 0 != 1 : []` — the sweep removed nothing and recorded nothing, which is the defect stated as an assertion |
| `RG-59` (the pre-fix `connect`, with the restore outside the `try`) | `AssertionError: 'file_stat=' not found in '[Errno 13] restore refused'`. Shipped: `PermissionError: [Errno 13] restore refused; 1 attempts on the fixture's store over 1.05 s [path=… file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2 errno=13]` |
| `RG-58`, the exit item's own subject | the child that only created a bare root could not redden on the open-handle shape; the child that opens a store and leaves the handle open reddens on it, and the item reads `runs == 1` from that handle first, so a child that failed to open cannot pass as the shape (`RD-226`, `RS-221`) |

### 22.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver | **five full discovers at this code, five green**: `Ran 2011 tests` each, `OK (skipped=11)`, exit 0 — 180.099 s, then a **concurrent pair** at 188.515 s and 188.691 s, then 186.336 s at the carrier tree and 176.064 s at the tree committed here, the tree clean after it; floor 1860 met on every one (`RD-80`). The pair ran after every code edit of this round, and the last run at the carrier tree committed here; the guard set and the named seven were re-measured after the carrier edits too |
| The census this joins | ten green of thirteen at `96597d6` across three sessions (`RG-51`), then five green of five at `9286db3` (§21.2), then these five: the aggregate is stated per commit and never merged into one figure (`RD-228`) |
| The round's items | **2** added `def test_`, **0** removed; **0** removed lines matching `assert` and **0** matching `skip`; the exit item's body was rewritten in place rather than replaced; `2009 + 2 = 2011`; `test_web_server` 43 → **45** |
| Eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320** by loader — unchanged, because this round's two items are in `test_web_server`, outside the eight |
| Twelve-module guard set, one run | `Ran 197 tests`, `OK`, no skip line, exit 0 — 97.098 s and 91.386 s, both after the carrier edits |
| Documentation and static-scan modules, one run | the named seven: `Ran 146 tests`, `OK`, exit 0 — 2.407 s and 2.346 s, both after the carrier edits |
| The fixture's population, measured | after each of the five full discovers: `build/tmp/console-fixtures` holds **0** trees / **0** files / **0** bytes and no survivor line is printed; `%TEMP%\console-fixture-*` **0**. Unlike the figures this replaces, these are stated with the mechanism that makes them hold: the handles are closed first, the sweep retries, and a survivor is printed rather than swallowed (`RD-225`, `RS-225`) |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip site and no decorator added (`RS-89`) |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626; no re-pin pair owed, no `spec/` or `old_spec/` write (`RD-63`) |
| Scope | no merge (`git rev-list --merges main..HEAD` → 0), no tag, no version branch; `PENDING` empty and 23 declared modules on disk; `orchestration/`, `acpgen/` and `achat/` byte-identical to `9286db3` |
| Coverage | unchanged at 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); no clause changes bucket |
| Redaction | a `git grep` for the account-name prefix, quoted with the placeholder the register writes it as (`<user>_`) → **3** occurrences in **2** files, every one written before this run; the occurrences this round and the round before added are redacted, and the two that quoted the bare prefix are among them (`RD-230`, `RG-63`) |
| Not claimed | the handles a caller opens outside the fixtures' own funnel are not in the registry (`RS-225`); the sweep is still `atexit`-only, so a killed interpreter keeps its tree (`RS-212`); the actor that clears fixture trees is still **not** attributed, and this round does not attribute it |

## 23. The thirteenth review's six defects, and their closure

Six findings, every one **Low**: four are carrier text, one is a diagnostic sentence in
`tests/support/web_fixtures.py`, and one is a stale echo in the plan's own acceptance. All six
are closed here and none is carried as a defect. `RS-226`…`RS-229` and `RS-232` are discharged,
`RS-230` (the `deliver-stale-*` family, outside this run's diff) and `RS-231` (an unattributed
red) stay open with their owners, and `RS-233` is opened by `RG-64`'s fix. No increment moves
and no clause changes bucket, so coverage stays 55 behavioural + 5 refusal-rendered + 3 deferred
of 63 (`RS-88`). Findings: [`run-b4123a8825d5-review-13.md`](../plans/run-b4123a8825d5-review-13.md).

| Finding | Closure |
| --- | --- |
| `RG-61` — register §5.13 counted its own run set as **four** over its five timings, and printed 172 / 167 as rows | the introduction reads **five**, and the census row prints the counting rule beside both readings: rows at line start, and ids anywhere — the difference being the five ids cited but never given a row plus `RD-92`, which the same sentence declares absent (`RD-242`) |
| `RG-62` — the release's Limitations counted this round's run set as **three** where the same document printed five twice | **five** at the Limitations, against the gate row and Status that already read five (`RD-243`) |
| `RG-63` — the row that closes the account-name finding quoted the bare prefix and stated a census its own command refuted | the placeholder the repository already uses (`<user>_`) is what all three rows quote — `RD-230`, §5.13 and §22.2 here — so the stated **3 occurrences in 2 files** is what the command returns, and the two bare names are removed by construction (`RD-244`) |
| `RG-64` — the survivor diagnostic printed an absolute account path whenever the tree lived outside the fixture tree | `web_fixtures._survivor_label` names a tree inside `FIXTURE_TREE` relative to it and any other tree by its own directory name, the entry and byte counts untouched; one new item proves both limbs, red first (`RD-245`, `RS-233`) |
| `RG-65` — the release stated that nothing accumulates in the system temporary directory, over 1008 `deliver-stale-*` roots beside it | the sentence is scoped to the **console roots**, as `CHANGELOG.md` already scoped it, and the `deliver-stale-*` family gets its own Limitations bullet with the census and `RS-230` (`RD-246`) |
| `RG-66` — plan `W1`'s acceptance named **twelve** declared names against the delivered fourteen | plan §6.1 now reads **fourteen**; `RD-84`, `RD-190`, plan §4.1 and `test_the_public_set_is_the_declared_fourteen_names` were already right (`RD-247`) |

### 23.1 The red-first line measured in the thirteenth-review fix round

The survivor line, before the fix (`RG-64`; the second tree's parent is elided here as `C:\…\Temp`,
and the line as printed carried the OS account name at that position):

```
AssertionError: 'C:\\DEV\\AcpGenerator\\build\\tmp\\console-fixtures' unexpectedly found in
'web_fixtures: the sweep could not remove C:\\DEV\\AcpGenerator\\build\\tmp\\console-fixtures\\4242-survivor (1 entries, 1 bytes)
web_fixtures: the sweep could not remove C:\…\Temp\held-tree-4242 (2 entries, 3 bytes)
' : a tree the fixture owns is named relative to it
```

Green shipped: the same two entries print `4242-survivor (1 entries, 1 bytes)` and
`held-tree-4242 (2 entries, 3 bytes)`, the assertions on the absolute path pass, and the item
stays as the control. No plant is left applied.

### 23.2 Gate rows measured at this commit

| Measurement | Result |
| --- | --- |
| Full discover, project driver | **three green of three** at this code: `Ran 2012 tests in 177.310s`, `207.544s` and `201.856s`, each `OK (skipped=11)`, exit 0 — floor 1860 met; `2011 + 1 = 2012` |
| Twelve-module guard set, one run | `Ran 197 tests in 99.166s` and `107.323s`, `OK`, no skip line, exit 0, both |
| Documentation and static-scan modules, one run | the named seven: `Ran 146 tests in 2.454s` and `3.022s`, `OK`, exit 0, both |
| Eight verification modules, from the loader | 24 / 44 / 30 / 40 / 24 / 29 / 74 / 55 = **320**, unchanged; `test_web_server` **46** (was 45), `FixtureStoreOpenTests` **13** (was 12) |
| The round's items | **1** added `def test_`, **0** removed; `0` removed lines matching `assert` and `0` matching `skip` |
| The fixture's population, after the run | `build/tmp/console-fixtures`: **0** trees, **0** files, **0** bytes; `%TEMP%\console-fixture-*`: **0**; `grep -c "could not remove"` over the run's stderr → **0** |
| Register census at this commit | **186** distinct `RD-` rows at line start (`RD-62`–`RD-248`, `RD-92` absent), **172** `RS-` rows at line start (`RS-01`…`RS-233`), **12** `DBA-OG-` rows; ids anywhere: **189** / **175**. The rule is printed with the figure (`RD-242`) |
| Redaction | the placeholder pattern `<user>_` → **3** occurrences in **2** files, both pre-dating this run. The round's first draft of its own `RS-228` row quoted the bare prefix and was corrected before the commit: the census read 4 in 3 files then and reads 3 in 2 now (`RD-244`) |
| Authority and working spec | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626; no re-pin pair owed, no `spec/` or `old_spec/` write |
| Scope | no merge (`git rev-list --merges main..HEAD` → 0), no tag, no version branch; `PENDING` empty and 23 declared modules on disk; `git grep -n docker -- tests/ orchestration/web/` → 0; `orchestration/`, `acpgen/`, `achat/` untouched |
| Not claimed | the `deliver-stale-*` leak (`RS-230`), the unattributed red (`RS-231`) and the standing limitations of §5 are unchanged: no browser, rendered pixel, contrast, focus traversal or AT pass; no real `AF_UNIX` bind; no `0600`/`0700` evidence; no container; no live Ollama |

## 24. The reconcile of the merged task branch

The console merged `task/dev-force-continue` into this branch after the thirteenth-review fix commit:
merge **`e669edf`**, carrying `S1-38` and `R-A-56` (a `dev` run does not loop on a refused check),
four new items in `tests/test_orchestration_dev_force.py`, three `orchestration/` files outside the
console tier — `__main__.py`, `backends.py`, `delivery.py` — a fourth, `pins.py`, carrying the new
pin, and a written release authority. This round is the reconcile and it delivers no increment
change: `W0`…`W7` stand as `RD-96`…`RD-101` delivered them, every closure of §23 stands, no clause
changes bucket, and coverage stays 55 behavioural + 5 refusal-rendered + 3 deferred of 63
(`RS-88`). The merge is another task's approved work and this run does not review it; what this run
owes is that its own carriers stop describing a tree that is no longer the one on disk
(`RD-249`…`RD-253`). Findings: none returned to this step; reservations `RS-234`…`RS-236`.

### 24.1 What the merge changes, and how each carrier answers it

| Change | Carrier | Answer |
| --- | --- | --- |
| the release authority moved: `1f721272…5420` / 4572 → **`950124c7…86e2` / 4589** (written at `869ffad`) | `orchestration/pins.py` re-pinned by `b338210`; §4 and the validate checklist's item 5 of this note; the register's blob row and §5 | the new blob is recorded where the old one stood, `pins.verdict()` reads `pinned`, and the ITSO verdict is recorded as owed at the new blob rather than carried over (`RD-250`, `RS-234`) |
| four items added by the merged module, so the suite reads `Ran 2016` where the thirteenth-review fix read `Ran 2012` | §4, §24.2, the register's §5.16 | `2012 + 4 = 2016`, with the cause measured — `test_orchestration_dev_force` loads **4** items — and the eight verification modules unmoved at 320 (`RD-252`) |
| three product files outside the console tier, and `R-A-56`'s acceptance appending to the register at run time | §4's scope rows, the register's §2.39 | named rather than absorbed: `orchestration/web/` and `acpgen/` are byte-identical to `9286db3`, and the console's own writer is recorded as `RS-235` |
| `git rev-list --merges main..HEAD` now reads **1** where every earlier row read 0 | §4, the register's §5.16 | the count is printed with the commit it names (`e669edf`), and the per-round rows keep their own figures rather than being rewritten (`RD-251`) |

### 24.2 Gate rows measured at `e669edf`

| Measurement | Result |
| --- | --- |
| Full discover, project driver | `Ran 2016 tests in 187.996s`, `211.905s` and `203.376s` — the last two after the carrier edits of this round — each `OK (skipped=11)`, exit 0; floor 1860 met |
| Twelve-module guard set, one run per tree | `Ran 197 tests in 94.769s`, `108.215s` and `104.226s`, `OK`, no skip line, exit 0, all three |
| Documentation and static-scan modules, one run | the named seven: `Ran 146 tests in 2.407s`, `OK`, exit 0 |
| Eight verification modules, from the loader | 24 / 44 / 30 / 40 / 24 / 29 / 74 / 55 = **320**; `test_web_server` **46**; `test_orchestration_delivery` **11** |
| The fixture's population, after the runs | `build/tmp/console-fixtures` **0** trees / **0** files / **0** bytes; `%TEMP%\console-fixture-*` **0**; no survivor line in any run's stderr |
| Authority and working spec | `950124c7…86e2` / **4589** at `869ffad`, re-pinned by `b338210`, `pins.verdict()` = `pinned`; `efceb487…c49ea` / 626 unchanged; no `spec/` or `old_spec/` write of this run's own |
| Scope | merges **1** (`e669edf`); tags at `HEAD` 0; no version branch; `PENDING` empty with 23 declared modules on disk; `git grep -n docker -- tests/ orchestration/web/` → 0; `orchestration/web/` and `acpgen/` byte-identical to `9286db3` |
| `--root <absent>` | exit **1**, one `Error: ` line, nothing created |
| Clean tree | `git status --porcelain` empty before and after every run |

### 24.3 What this round does not claim

- **No ITSO verdict at the new authority blob.** The thirteenth review's security verdict was issued at
  `1f721272…5420` and binds to that blob; the blob on disk is `950124c7…86e2`, so the verdict is owed
  again and `RS-14` stays `WITHHELD`, now at the new blob (`RS-234`).
- **No independent verdict of this commit.** The tester and the ITSO approved `fd7388c`; `e669edf` adds
  the merged branch's four product files, its four items and the moved authority beside them, and the
  next `review` must approve **this** commit on its own evidence (`RS-236`).
- **No claim about the merged work.** `R-A-56`'s behaviour, its four items and the authority write are
  another task's; this run exercises them through the suite and reports the count, nothing more.
- **The register is written by the console at run time.** `delivery.record_reservation()` appends its
  own block when a `dev` run accepts a repeatedly refused check, outside this file's numbering and
  structure (`RS-235`).
- **`RS-230` and `RS-231` stand** as §23 left them: the `deliver-stale-*` family still writes in the
  system temporary directory, and the actor that clears fixture trees is still unattributed.

---

## Annex — the eight modules and their floors

| Module | Increment | Items (was) |
| --- | --- | --- |
| `test_web_routes` | `W0` | 24 |
| `test_web_read_api` | `W1` | 44 |
| `test_web_pages` | `W2` | 30 (was 28) |
| `test_web_hygiene` | `W2` | 40 (was 39) |
| `test_web_profiles` | `W3` | 24 |
| `test_web_providers` | `W4` | 29 |
| `test_web_service` | `W5` | 74 (was 71) |
| `test_web_security` | `W6` | 55 (was 53) |

The eight modules now total **320** (24 / 44 / 30 / 40 / 24 / 29 / 74 / 55): the two items
added by the ninth-review fixes are `RG-44`'s empty-request-line item and `RG-42`'s
early-tail item, and the tenth-review fix adds none to these eight — its three items are in
`test_web_server`. `RG-41`'s two fixture items live in `test_web_server`, which belongs to the
increments' lane but not to this table's eight — so `test_web_server` reads **46** at this
commit, the last item being the survivor-line control of §23.1. The twelve-module guard set, read as one
run, re-measured `Ran 197 tests`, `OK`, `skipped=0` at this commit, re-measured after each round of carrier edits (92.270 s, 87.192 s, 90.264 s, 92.702 s, 88.228 s, 97.098 s, 99.166 s), unchanged
(§10 item 4); it is not a row of this table, which counts the eight verification modules of
the increments.
