# Run `b4123a8825d5` — decisions and reservations (phase `dev`)

**Determine before next run**

This file is the carrier rule 10 admits (`agents/team_lead.md` rule 10, `AGENTS.md`,
`agents/itso.md` §6, `docs/tasks/run-174c396c2829-decisions.md` as precedent). In a
`dev` run nothing blocks: an open decision, a withheld verdict or an advisory —
security included — is recorded here as a **reservation** with an owner and a
reopen condition, and stops neither a step nor a landing.

Every `RD-*` and `RS-*` row is attributed to the **Project Lead** (rule 10 names the
lead as the recorder); the `documentalist` edits presentation only.

Numbering continues the precedent file's single cross-run series: that file ends at
`RD-61` and `RS-71`, so this file starts at **`RD-62`** and **`RS-72`**. The plan step
closed at `RD-77` and `RS-85`; the plan-review adds **`RD-78`–`RD-95`** and
**`RS-86`–`RS-97`**; the implement step adds **`RD-96`–`RD-101`** and
**`RS-98`–`RS-112`**; the review step adds **`RD-102`–`RD-107`** and
**`RS-113`–`RS-124`**; the implement step's review fixes add **`RD-108`–`RD-112`** and
**`RS-125`**, **`RS-126`**, and re-bases the store findings the plan step imported by
reference as **`DBA-OG-01`–`DBA-OG-12`** (`RD-78`). Rows already in force keep their own
(`RS-01`, `RS-02`, `RS-03`, `RS-04`, `RS-06`, `RS-14`, `RS-64`, `RS-66`, `RS-68`).

What this file never authorises: committing a secret, signing a security acceptance on
the operator's behalf, lowering an operator decision, claiming a gate green, or writing
under `spec/` or `old_spec/` outside an authorised landing.

| Key | Value |
| --- | --- |
| Run | `b4123a8825d5`, phase `dev`, steps `plan` then `plan-review`; request: implement `spec/orchestrator_gui.md`, release `v2.4.0` |
| Phase | **`dev`** (recorded in `runs.phase`, provenance `runs.phase_source`) — rule 10 in force |
| Branch | `task/orchestrator-gui-v2.4.0`, started from `98cee4a`; per-step commits in §4 |
| Plan of record | [`docs/plans/run-b4123a8825d5-plan.md`](../plans/run-b4123a8825d5-plan.md). Older plans under `docs/plans/` are **not** followed (operator instruction) |
| Operator answers in force | [`docs/tasks/orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md) — binding, not edited by this file |
| Blobs | working spec `spec/orchestrator_gui.md` sha256 `efceb487681a5ad4843f65b39ffcb490fb8cbd16f1da269fda4be764889c49ea`, 626 lines; authority `old_spec/acpgen_and_monitor.spec` sha256 `1f72127240b1c2b6e16748ba5d87c04d43616049d9447b7687a7d8d0f94c5420`, 4572 lines. **Both unchanged this run**, so no re-pin pair and no gate row is owed (§5) |
| Baseline suite | project driver, re-measured at `ccaf880` for this review: `Ran 1660 tests`, `OK (skipped=11)`, 93.1 s (plan step measured 89.8 s at `98cee4a`) |
| Clauses | 67 `R-OG-*` ids, 63 live + 4 withdrawn (`R-OG-5.5`, `5.6`, `7.3`, `10.3`); coverage is **55 behavioural + 5 refusal-rendered + 3 deferred**, never "63/63 demonstrated" (`RS-88`) |
| Rows | 50 `RD-*` (`RD-62`–`RD-95`, `RD-96`–`RD-101`, `RD-102`–`RD-107`, `RD-108`–`RD-112`), 64 `RS-*` (`RS-72`–`RS-97`, `RS-98`–`RS-112`, `RS-113`–`RS-124`, `RS-125`, `RS-126`, plus 9 carried), 12 `DBA-OG-*` |

---

## 1. Decisions this run takes itself (rule 10)

Each row is a choice taken where a `prod` gate would have stopped the step. Each names
the reason and the question the operator would have been asked, in French.

| # | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| `RD-62` | The write service's endpoint is **one declared path** under the console state root (`service.sock`, one module literal), created owner-only, and **no endpoint byte is created when the service is absent** | `R-OG-14.1`/`R-A-43` ask for one declared local socket; a runtime-dir or temp-dir endpoint would add a second path constructor and break the containment rule | « Le socket doit-il rester sous `.acp-orchestrator/`, ou préférez-vous un chemin natif fourni par l'opérateur ? » |
| `RD-63` | **No write under `spec/` or `old_spec/` this run.** The two clauses that fail (`R-OG-8.1`'s "or", and header totality) are implemented to the **stricter** reading and reported as reservations | the operator forbids `old_spec/`; a `spec/` write would mint clauses absent from Part D, owe a gate row and re-open the pin mid-run | « Autorisez-vous les deux corrections de clause dans une écriture de spec séparée ? » |
| `RD-64` | The **green criterion is the project driver**: `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'` → `OK (skipped=11)`, skip set identical, no exclusion, no new skip, floor 1805 items | measured baseline at `98cee4a`; WSL interpreters are not evidence (`RS-09` keeps WSL refused) | — |
| `RD-65` | The mode limb is made host-independent **in this run**: expectations derived from `facts`, both branches proved by planting `gate.mode_of` with a "seam was used" assertion, one item keeping a self-consistency read of the mount | the seam already exists; a mount pin makes the suite pass or fail by filesystem, which breaks `RD-64`; a later fix would re-open landed acceptance checks | — |
| `RD-66` | **`AF_UNIX` is treated as absent** on both drivers for this worktree, so `bridge.py` gets a **transport seam** (`serve(connected_socket)` / `connect(root)` raising `BridgeUnavailable`) and one two-branch landmark test with no skip | measured: `errno 95 ENOTSUP` binding under `/mnt/c` from WSL, and `hasattr(socket, "AF_UNIX") == False` on the project driver; a skip would breach `RD-64` | « Acceptez-vous la couture de transport, ou financez-vous un point de terminaison natif ? » |
| `RD-67` | The token is **required on all three mutating actions**; a confirmation alone never acts | `R-OG-8.1`'s "or" read with `R-OG-14.3` and `R-A-44`: the stricter reading is the only one that keeps "a mutation cannot be applied twice" | — |
| `RD-68` | Every response, **including library-generated statuses**, carries the five headers: `send_error` is overridden; the asserted classes are `400`, `414`, `501`, `505` (the tier's own `431` already carries them) | `R-A-50`/`R-A-51` say "every response"; the measured escape is real | — |
| `RD-69` | The process log records the **matched route template**, never the request target or the library request line, at INFO **and** at `ORCHESTRATOR_GUI_VERBOSE=1` | measured: both lines echo whatever the client typed — terminal injection and an `R-A-45` channel | — |
| `RD-70` | `Store.audit()` is written **inside the caller's** `BEGIN IMMEDIATE` transaction, together with the mutation and the token spend; a refused mutation still rolls the spend back, so **no `declined` audit row exists this run** | nesting a second `write()` raises; R-OG-14.1's injected-failure limb needs one transaction; the spend-on-refusal discipline is `state.py`'s and changing it is a console-wide semantic change | « Voulez-vous une ligne d'audit pour les refus, au prix du motif « dépensé même si refusé » du sandbox ? » |
| `RD-71` | Rotation walks the runs in ascending id order, acquiring each run's lock with **skip-if-held** semantics and one `try`/`except` per path; a second rotation never overwrites an archive | `RS-74` (no run lock, no exception path) is cheap to close here; the alternative is a silent gap in a rendered timeline | — |
| `RD-72` | `retry` acts on an `uncertain` current step only when the request carries `acknowledge_uncertain: true`; otherwise `declined`, token unspent | `Store._retry` refuses without the flag; a default would acknowledge partial effects on the operator's behalf (`RS-78`) | — |
| `RD-73` | The providers and Ollama cards read a **seeded host snapshot** plus `shutil.which`; no spawn, no egress. Ollama "Stop" and "Use this provider" render **inert** and join no refusal row | `RS-06` refuses every probe; R-OG-13.5 fixes exactly five refusal rows and its own check reddens on a sixth; `R-OG-10.6` admits exactly three mutating entries | « Confirmez-vous que les commandes « Stop » et « Use this provider » restent inertes jusqu'au cycle suivant ? » |
| `RD-74` | The verification modules carry the tester's names (`test_web_routes`, `test_web_read_api`, `test_web_pages`, `test_web_providers`, `test_web_service`, `test_web_security`, `test_web_hygiene`), superseding the developer's earlier draft names | one naming set, chosen for the `R-OG-8.7` tracked-path scan (none of the nine secret names in a filename); both reviews agreed on content | — |
| `RD-75` | The carriers are a **new note** `docs/tasks/orchestrator-gui-v2.4.0.md`, the release document `docs/releases/v2.4.0.md`, one `CHANGELOG.md` `[Unreleased]` block and a design record `docs/design/orchestrator-console.md` | the existing note records a different run under a different request and its §1 pin is stale; a new note is covered by no predicate, so its anchors are contractual | — |
| `RD-76` | The CHANGELOG `Not in force` notice stays **verbatim**; one `Read with:` blockquote line is added under it naming `spec/orchestrator_gui.md` | `tests/test_release_docs.py` pins the notice's first line and ten parent lines; deleting it would redden the documentation gate | — |
| `RD-77` | This run **commits on the task branch only**: no merge to the default branch, no push, no `v2.4.0` branch, no tag; the release document says so in its own words | operator: "work on branch … leave the worktree committed"; merge, push, tag and the version branch are outward-facing and belong to the console operator | « Après les deux verdicts, faut-il fusionner sur `main` avec `--no-ff`, pousser, puis créer la branche `v2.4.0` et son tag ? » |

### 1.1 Decisions taken at the plan-review

Each row resolves a disagreement or a gap the review measured; every one is the prudent,
reversible option, per rule 10.

| # | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| `RD-78` | The store findings are carried as **`DBA-OG-01`…`DBA-OG-12`** in §2.2, with owner and reopen condition each, instead of the bare `DBA-01`…`DBA-12` imported by reference | the plan step recorded the range and no row, so twelve reservations had no owner and no reopen condition; the bare series already runs to `DBA-22` in another component's file | — |
| `RD-79` | The verification modules are **eight**: `test_web_{routes, read_api, pages, profiles, providers, hygiene, service, security}.py`, created at W0, W1, W2, W3, W4, W4, W5, W5 | `RD-74` named seven including a module no increment created and omitted the one W3 creates; the hygiene module is also the owner `RS-80`'s exemption predicate needs | — |
| `RD-80` | The gate floor is **1860 items** (1660 + 8 modules × 25), each new module declaring its own floor; `MIN_TESTS = 55` is untouched and is **not** the justification | the draft's 1805 contradicted its own "200 new items" risk row, and cited a constant (`MIN_TESTS`) that pins 55 | — |
| `RD-81` | The review's inside-guard set is the **twelve named modules** measured at `Ran 193, OK, skipped=0`; the draft's "eleven guard modules, `Ran 210`" is withdrawn as unreproducible | no module set in the repository answers to "eleven guard modules", and 210 is reachable only by arbitrary eleven-subsets | — |
| `RD-82` | `R-OG-8.5`/`8.6`'s **route-level** evidence closes at W6; W5 keeps the service-side absence limb (named unavailability from `connect`, no endpoint byte, unchanged store digest) | `8.6` is stated of "every mutating route" and the routes land at W6; W5 cannot answer a status it does not serve | — |
| `RD-83` | **No `web --service` dispatch and no `bridge --check` flag.** The service has one documented entry point, `python -m orchestration.bridge serve [--root PATH]`; the preview is the unit invocation | neither flag is defined by any clause; a `--service` branch reddens four green `StartupTests` items through a truthy `mock.Mock` attribute; the round trip is already evidenced by the landmark item | « Souhaitez-vous un lanceur `serve` documenté pour le service, ou le réserver au prochain cycle ? » |
| `RD-84` | `R-OG-14.4`'s opener limb is owned by **W1**: `db` becomes private so the public set is the ten names plus `lock`, `recover`, `write`, `close`; `reader.py` is a changed file, not "unchanged" | the check as worded cannot pass against fifteen public names; leaving `reader.py` untouched would leave the clause unowned | — |
| `RD-85` | `R-OG-13.4`'s **delivered** limb (a text-only model cannot be selected on seeded model state) is implemented and asserted at W4; only the probe is refusal-rendered | the clause says "The selection rule is delivered, the probe is refused"; the draft put the whole id in the refusal bucket | — |
| `RD-86` | The design substrate is **amended, surface-scoped, red-first at W7**: checklist rows `2.2.2`, `4.1.3`, `1.4.13`, `2.3.1`, `3.2.1`, the counts in `tests/test_design_checklist.py`, and the no-script assertions in `tests/test_web_server.py` | those rows say no surface carries a script or a live region, while `R-OG-4.5` requires one `aria-live` region and `R-OG-5.2` a one-second refresh; `acpgen gui`'s pages keep their no-script premise | « Acceptez-vous un rafraîchissement automatique pausable sur la page console, ou faut-il un rafraîchissement manuel ? » |
| `RD-87` | The information architecture is **seven page documents** (`/`, `/runs/{id}`, `/questions`, `/profiles`, `/profiles/{id}`, `/providers`, `/ollama`), and the per-document matrix has seven rows | the route table is the authority; the draft said eight documents and listed seven page rows, leaving the matrix without a denominator | — |
| `RD-88` | The refresh control is **one toggle** named "Auto-refresh" on `/`, `/runs/{id}` and `/questions` and zero elsewhere; the live region carries **state changes only**, never the one-second tick | `aria-pressed` on a momentary "refresh now" button is invalid, and announcing every tick abuses `4.1.3` and gives no pause under `2.2.2` | — |
| `RD-89` | §4.5's contract gains the in-process assertions the review found missing: token-pair contrast (light and dark), `:focus-visible` ≥ 2 px, 24 px targets, reduced motion, 320 px reflow, 200 % resize, one `title`/`lang` per page, heading order, empty and loading markup, plain-language errors | `R-OG-4.5`'s own check demands visible focus styles and the draft asserted none; every addition stays source-level with `BLK-WEB-RENDER` intact | — |
| `RD-90` | `index.html`'s copy is rewritten at W2/W6: "read-only in this build" is revoked where controls exist, and the footer row becomes an `R-OG-14.5` refusal row naming its clause | the served copy would otherwise contradict the page and fail `R-OG-13.5`'s own planted scan | — |
| `RD-91` | W0 **owns the golden**: it captures the four rendered texts and commits the fixture | no golden exists at `98cee4a`, and W0's byte-identity claim needs a baseline the repository carries | — |

### 1.2 Decisions taken at the implement step
| `RD-93` | The previews are corrected: `http://127.0.0.1:8765/…`, `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` on **every** served row, `cwd` the worktree root, and the seed recipe named | measured: `curl.exe -s ":8765/api/runs"` exits 3; a fresh temp root reports `0777`/`0666` so every served preview takes `DEGRADED`; `-m orchestration` fails outside the worktree | — |
| `RD-94` | `views.run_state()` returns the **state word and the current step**, and W0's acceptance cites `status_lines` rather than `runs_text` | `views.py` renders "awaiting approval" a second time from the current step, and `runs_text` renders the phase word, not the state | — |
| `RD-96` | **`tests/support/web_fixtures.py` lands at `W1`**, not at `W4` as the plan's file list put it: one loopback-server fixture, one seeded host state and one byte-snapshot helper serve all eight verification modules | four modules were already duplicating a 40-line server fixture; two divergent fixtures would make two modules' evidence incomparable, and the plan's own §6.2 lists the file as shared | — |
| `RD-97` | **`W5` and `W6` land in one commit.** The manifest's `PENDING` set may not name a file that exists on disk, so the increment that lands `web/client.py` and the increment that empties the set cannot be separated without reddening `test_orchestration_module_manifest` between them | measured: staging `PENDING = {"orchestration/web/client.py"}` with the file in the tree reddens the disjointness item; the two increments' work is otherwise exactly as planned | « Préférez-vous deux commits avec un manifeste temporairement incohérent, ou un commit unique ? » |
| `RD-98` | **`tests/test_web_security.py` lands with `W6`**, not with `W5` as the plan's file list put it | its route-shape assertions name the three mutating rows, which do not exist at `W5`; the alternative is a skip or a weakened assertion, and `RS-89` forbids both | — |
| `RD-99` | **`orchestration/web/client.py` does not join the tier's network allowlist.** The set is `{orchestration/web/server.py, orchestration/bridge.py}` over `orchestration/`, measured, plus the untouched `{acpgen/gui.py}` equality | measured: `client.py` imports `json` and `..bridge` and no network module, because it delegates the socket to the service; naming it would make the equality a prediction again, which `RD-81` forbids | — |
| `RD-100` | The served run page carries **Stop / Resume / Retry behind one confirmation dialog** (`dialog#confirm`, initial focus on `Cancel`, focus returned to the trigger); rotation and flow launch are reachable as their API rows with an explicit `confirm` field and carry **no rendered button** | `R-OG-8.1`'s confirmation limb needs one control surface, and `R-OG-10.6` counts rows not buttons; a rotate or launch control with no clause behind it would be a fifth refusal-shaped affordance | « Faut-il un bouton « Lancer un flux » et un bouton « Rotation » sur la page, ou suffit-il des routes confirmées ? » |
| `RD-101` | The **pin banner renders on the profile pages only**, and the console's five checklist rows are **surface-scoped** rather than rewritten: `acpgen gui`'s no-script premise stands and the web console's script and live region are stated in the same rows | `R-OG-7.4`'s check looks at the profile pages; rendering the banner on the three polling routes would put a `role="status"` element beside the polling live region and make "one live region" untrue of the page | — |
| `RD-95` | The dry run takes **no run lock and no write**: byte identity covers the store, the transcripts and the `.lock` set; the lock discipline applies to the live rotation only; the archive is created `O_EXCL`; a failed mutation leaves the token unspent and the replay asserts the same refusal | `worker_lock` creates `<run_id>.lock`, so a locking dry run could never be byte-identical (`DBA-OG-04`); check-then-use archive naming overwrites silently (`DBA-OG-12`); the spend is last, so the token guarantee is "at most once applied" (`RS-95`) | — |
| `RD-102` | **The rotation default is a defect and is returned to the developer**, not bypassed: `R-OG-14.2` says "the dry run SHALL be the default and SHALL move no byte" while `bridge.rotate` defaults `dry_run` to `False`, so a bare confirmed `POST /api/transcripts/rotate` truncates every oversized transcript. The check the clause writes tests the dry run and never the default, which is why it is green (`RV-01`) | a destructive default against an explicit `SHALL` is not a `dev` reservation: it is fixable in one line plus one assertion, and a bypass would leave a data-losing path on a served route | « Acceptez-vous un `dry_run` par défaut (seul `dry_run: false` écrit), ou préférez-vous que la valeur par défaut reste l'action réelle ? » |
| `RD-103` | **The body-only shape of the mutating row stands for this landing.** `R-OG-5.7` names `?max_bytes=&dry_run=`; the served row reads both from a JSON body and ignores the query, so the plan's `W6` preview command declines (`RV-02`). The developer may add the query fallback in the same fix; until then the delivered shape is the body's, and the mismatch is `RS-114` | changing the parser and the preview command together is one commit either way; the stricter option (accept both) is reversible and matches the clause | « La rotation doit-elle accepter les paramètres en query (`?max_bytes=&dry_run=`) comme la clause les nomme, ou le corps JSON suffit-il ? » |
| `RD-104` | **`RV-03` and `RV-04` are returned to the developer**: the route-table assertion becomes an equality over the 23 read rows, and the two narrowed text assertions (`<script>alert`, ` style=`) recover their broad form. No file is edited by this review | an assertion named "closed set" that asserts `>= 14` over 23 rows measures nothing a regression could move, and the narrowed literals admit exactly the markup the rewrite was supposed to forbid | — |
| `RD-105` | **`R-OG-9.1`'s "a refused mutation writes one `WARNING` line" limb becomes the seventh spec defect** (`RS-113`) instead of a code change: the refusal path is `R-OG-8.4`/`R-OG-8.6`'s one `Error: ` line, and a second `WARNING` line would break that count | two clauses cannot both be satisfied on one path; the pinned correction belongs in the next `spec/` write, which already owes six | « Autorisez-vous la septième correction de clause dans l'écriture de spec séparée ? » |
| `RD-106` | **The documentation defects are corrected in this review commit** — the duplicate `### Changed` block in `CHANGELOG.md` (`RV-06`), the `RS-96`/`RS-98` citation in `bridge.py`'s docstring and the register's `line 518` citation (`RV-07`) — and no code byte is touched by the reviewer | a carrier that misquotes its own register misleads the next cycle, and this review is the step that already owns the register's rows | — |
| `RD-107` | **Coverage stays 55 behavioural + 5 refusal-rendered + 3 deferred of 63** (`RS-88`), with the five evidence gaps of §4 named inside the 55 rather than moving a clause between buckets; no percentage is introduced | moving a clause out of "behavioural" would understate the landed assertions; the deployed shape is "asserted with a named gap", which is what the note already promises | — |
| `RD-108` | **`R-OG-9.1`'s `WARNING` limb is demoted and, from now on, measured.** `RS-113` carries the seventh clause correction (the refusal path owes `R-OG-8.4`/`R-OG-8.6`'s one `Error: ` line, not a second `WARNING` line), and one item asserts the refused mutation writes exactly one `Error: ` line and **zero** `WARNING` lines | a demotion that nothing measures is an unrecorded absence; a `WARNING` on that path would break the one-line count two clauses impose | « Autorisez-vous la septième correction de clause (`RS-113`) dans l'écriture de spec séparée ? » |
| `RD-109` | **`R-OG-5.7`'s query form lands, superseding `RD-103`'s body-only landing.** `rotation_request()` reads `max_bytes` and `dry_run` from the query first and from the JSON body second; `dry_run` admits the literals `1`/`true`/`0`/`false` and passes any other spelling through so the service answers `bad_request` rather than the served tier guessing a truth value. Measured over HTTP with the connector mocked: the request the service receives carries `max_bytes: "1"` and `dry_run: True` from the query alone | the clause names its parameters in the query, so the body-only shape declined the plan's own `W6` preview; the two-line fallback is reversible and keeps both callers working | « La rotation doit-elle accepter les paramètres en query (`?max_bytes=&dry_run=`) comme la clause les nomme, ou le corps JSON suffit-il ? » |
| `RD-110` | **The bare `<script` literal is restored as an identity, not as a substring.** Measured: every served document carries exactly one `<script` — the same-origin `app.js` element `R-OG-4.6` requires — so `RV-04`'s broader form is `assertEqual(body.count("<script"), 1)` plus `assertNotIn("<script>", body)`. `style=` is restored verbatim at both sites, where nothing legitimate carries it | the bare literal cannot coexist with the page the spec requires; an identity over the count catches exactly the regression the narrowed `<script>alert` literal let through, and a second script element still reddens | — |
| `RD-111` | **The five evidence gaps of the review close in this commit** (`RV-08`…`RV-12`): the read crawl is derived from `ROUTE_TABLE` and covers 23 of 23 rows, the checklist count is pinned at 55 with a planted row as its control, the launch symlink plant mirrors the rotation plant (real link, planted `resolve` fallback), and the widened `os.stat_result` plant sits below the `mode_of` seam with the narrow plant beside it | each gap was a claim in the note with no assertion behind it; deriving the crawl from the table means a new read row cannot escape the crawl again | — |
| `RD-112` | **`RV-03` and `RV-05`'s new assertions were green at `8b9d103`** — the code was right and the assertion was weak or absent — so they are recorded as a strengthening and a measurement, not as red-first fixes. `RV-01` and `RV-02` do carry red-first lines, reproduced in a throwaway worktree at `8b9d103` | the note's §11 distinguishes a guard move from a measurement; claiming a red state that never existed would be the same defect the review returned | — |

---

## 2. Reservations (owner · reopen condition)

| # | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-01` | Container half out of cycle (`BLK-IMAGE-PULL`): no `Dockerfile`, no digest, no scan record, no container limb | `itso` + `developer` | the next cycle's digest-pinned image with its vulnerability-scan record |
| `RS-02` | `BLK-POSIX-MODE`: `0600`/`0700` unevidenced; the mode is not a control on this mount and is now load-bearing for the endpoint | `developer` + `itso` | a mode-honouring host, or any non-loopback publication |
| `RS-03` | `BLK-SIGTERM`: a clean `SIGTERM` shutdown is unobservable here | `tester` | a platform where delivery is observable |
| `RS-04` | `BLK-WEB-RENDER`: no rendered pixel, no assistive-technology pass; in-process DOM and source assertions instead | `product_designer` | the first rendered-surface measurement |
| `RS-06` | Provider usage percentages, the hub's own measurement, "Test", Measure/Download/Uninstall and the native tool-call probe are refused (`BLK-EGRESS`); verified only by their refusal rendering (`R-OG-13.5`) | `developer` | the increment that cuts a usage, Test or Measure action |
| `RS-14` | The ITSO verdict stays **`WITHHELD`** at authority blob `1f72127…5420`/`4572`; `dev` blocks nothing | `itso` | a `prod` phase, or a landing that changes the security clause set |
| `RS-64` | The `R-OG-8.7` `git ls-files` key-name limb is scoped, not repo-wide: five tracked paths already carry one of the nine names (measured: `transcripts.SECRET_KEYS`, 9 names) | `itso` + `tester` | the landing that renames those five paths or narrows the nine-name set |
| `RS-66` | The header-totality classes asserted are `400`, `414`, `501`, `505`; the tier's own `431` already carries the five headers. Re-measured at this step's close-out: `414` (a 70 000-byte request line), `501` (`TRACE`) and `505` (`HTTP/9.9`) are each read off the wire with the five headers and no `Server:` line | `developer` | the next review that re-measures the status set |
| `RS-68` | The old note `docs/tasks/orchestrator-gui.md` keeps stale §1/§9/§11 content; this run's note does not rely on it and says so | `documentalist` | the commit that next touches that note |
| `RS-72` | **`AF_UNIX` is unusable for this worktree on both drivers** (`ENOTSUP` under `/mnt/c`, family absent on the project driver). The served tier therefore answers `503` for every mutating route on this host, and the real bind is evidenced only as supplementary WSL evidence with a `/tmp` root | `developer` + `architect` | the mount supports `AF_UNIX`, or the endpoint moves to a declared native path |
| `RS-73` | The service is authorised by a filesystem capability, not a credential: the token proves once-only, never identity; `SO_PEERCRED` is required before a request byte but is only as strong as the endpoint's mode, which is inert here | `developer` + `itso` | the peer-uid check lands **and** the endpoint directory measures `0700` |
| `RS-74` | Rotation's run lock is advisory (`RD-71`): a run claimed after the snapshot is not skipped, and a crash between archive publish and truncate leaves both copies until the live file empties | `developer` | the commit that adds the crash-window recovery or a store-level rotation transaction |
| `RS-75` | `views.rotate_text` formats absolute paths; the service's reply schema must not reuse it — no reply carries a path | `developer` | the commit that owns the reply schema, if it ever needs a path |
| `RS-76` | Header totality is closed for `400/414/501/505` (`RD-68`); the library's own `501`/`505` remain library-generated code paths and are asserted rather than removed | `developer` | the next review of the error path |
| `RS-77` | The access line and the `VERBOSE=1` line are sanitised (`RD-69`); the sanitisation is a logging change only and does not hide a request from an operator who asks for it another way | `developer` + `itso` | the next review of the log surface |
| `RS-78` | `retry`'s `acknowledge_uncertain` has no specified route field; this run implements the strict default (`RD-72`) and the clause is owed at the next spec write | `spec_specialist` + `developer` | the next `spec/` write |
| `RS-79` | Consultation completeness: the ITSO reached NVD/Red Hat/OSV/EPSS through search results; the CISA KEV catalogue and OSV were not queried directly | `itso` | the next review's consultation, and any `prod` gate |
| `RS-80` | `staticscan.reader_boundary_findings` reports one false positive over `orchestration/web/` (a `row_factory` assignment on a `mode=ro` handle); this run's scan is its own predicate with a declared exemption and a plant, and the `achat` predicate is untouched | `tester` | the commit that next edits `support/staticscan.py` |
| `RS-81` | `docs/design/README.md`'s registry pin is stale (`0794e92`/2907 against `1f72127…`/4572); the new design page inherits the gap and does not silently refresh it | `product_designer` + `documentalist` | the commit that next touches `docs/design/README.md` |
| `RS-82` | The CHANGELOG template still asserts that no bullet below the notice is a current requirement while `spec/orchestrator_gui.md` is the working specification; `RD-76` adds a `Read with:` line rather than rewriting a pinned notice | `documentalist` | the CHANGELOG template change |
| `RS-83` | `docs/releases/v2.4.0.md` cannot state measured results before `validate`; its counts stay `TO FILL` until then | `documentalist` | the `validate` step of this run |
| `RS-84` | **End-of-run authority documentation deferred.** The Part A section owed at the end of every run (the ACP flow, the eleven role profiles, the orchestrator console, the monitoring pointer) is not written: the operator forbids `old_spec/`, and a write there would void the ITSO verdict at the new blob | `documentalist` | the run authorised to write under `old_spec/`, which then owes the re-pin procedure, the `tests/test_spec_blob_pin.py` constants and a fresh ITSO verdict |
| `RS-85` | The two clause corrections owed by `RD-63` (`R-OG-8.1`'s "or"; header totality) and the ITSO's normative wording for `R-OG-8.8`–`8.11`, `9.3`, `14.6`, `14.7` and the `R-OG-14.4` amendment are **recorded here verbatim and not pinned**: the security clause set is not written this run. **Added at review:** the amendment below is corrected (`14.4` still unsatisfiable as first written) and four more clause corrections join it — `R-OG-13.3`'s confirmation limb (against `R-OG-13.5`), `R-OG-13.2`'s reachability limb, `R-OG-4.5`'s unscoped control count, and `R-OG-14.4`'s "nine"/ten miscount | `spec_specialist` | the next `spec/` write, which pins them and re-issues the ITSO review at the new content |

### 2.1 Reservations added at the plan-review (rule 10, phase `dev`)

| # | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-86` | **`R-OG-13.2` is demoted from a reachability claim to a source claim.** The clause's check ("the port is not reachable on another address") cannot run here: the endpoint is third-party, no repository code touches it (`grep 11434` over `orchestration/` → 0 hits) and container inspection is barred by `RS-01`. This run asserts the bound authority is one module literal, that `ORCHESTRATOR_GUI_BIND` only withdraws it, that no module under `orchestration/web/` opens or declares another port, and that the Ollama row renders `127.0.0.1:11434` as inert text. **Nothing here is claimed green about reachability** | `itso` + `developer` | a digest-pinned image (the container cycle), or any host able to probe the port off-loopback |
| `RS-87` | **`R-OG-13.3`'s confirmation limb is inadmissible this run.** Its check asserts the three refused controls "each render their confirmation", which `R-OG-13.5` forbids ("no acceptance check SHALL assert the behaviour of a refused control"). `13.5` governs checks, so the confirmation limb is not run; the admissible limb is the inert control plus its single `not in this build` row naming `R-OG-13.3` with the model list unchanged | `spec_specialist` + `tester` | the next `spec/` write, which rewrites `13.3`'s check to the refusal rendering or to rendered non-interactive confirmation text |
| `RS-88` | **Coverage is 55 of 63 behavioural, not "63/63".** Of the 63 live clauses, 55 carry a behavioural assertion with a permanent plant, 5 (`12.4`, `12.5`, `12.6`, `13.3`, `13.4`'s probe limb) are verified only as refusal renderings, and 3 (`4.1`, `4.4`, `14.5`) are deferred; of the 55, four (`4.2`, `4.3`, `4.8`, `4.10`) assert the host half only | `tester` | the clause whose missing plant lands, or the next cycle's rendered-surface measurement |
| `RS-89` | **The skip identity is a runtime census, not an invariant.** 11 skips = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; four latent skip sites already exist outside that prefix (`test_acpgen_packaging.py:362`, `test_spec_blob_pin.py:563,577`, `test_spec_truthup.py:1098`) and eight new modules could break the identity silently. The gate adds a static limb: no skip decorator in the new modules and no new site outside `test_achat_*` | `tester` | the commit that adds a skip site, or a platform change altering the PTY census |
| `RS-90` | **No per-module item floor is enforced.** `tests/test_suite_size.py:18` pins a global `MIN_TESTS = 55` only, so a new module with one item passes. Each new module declares its own floor in the run note; the global floor is untouched | `tester` | the commit adding a per-module floor predicate |
| `RS-91` | **The byte-identity golden for `views` is created by this run.** No golden exists at `98cee4a`, so W0 captures one over `runs_text`/`status_lines`/`history_text`/`questions_text` and W1+ assert against it | `developer` | any landing that changes `views` output |
| `RS-92` | **The design substrate is amended, not overridden.** `docs/design/wcag-2-2-aa-checklist.md` rows `2.2.2`, `4.1.3` (and the further "no script" premises `1.4.13`, `2.3.1`, `3.2.1`) state that no surface carries a script, a live region or auto-updating content, while `R-OG-4.5` requires one `aria-live` region and `R-OG-5.2` a one-second refresh. The amendment keeps every verdict `proxy`, keeps the six `BLOCKED_SUBJECTS` pinned, keeps `BLK-WEB-RENDER`, introduces no conformance word, and is **surface-scoped**: `acpgen gui`'s pages keep "no `<script>`" (`V12`), the console page carries one same-origin script under `R-OG-4.6`. `tests/test_design_checklist.py`'s counts (6 surfaces / 4 shipped / 8 as-built) and `tests/test_web_server.py`'s no-script assertions move red-first | `product_designer` + `documentalist` | the first rendered-surface measurement |
| `RS-93` | **The write service is reachable through one documented entry point only** — `python -m orchestration.bridge serve [--root PATH]`. The two drafted extras are withdrawn: no `web --service` dispatch (unclaused; a truthy `mock.Mock` attribute reddens four green `StartupTests` items) and no `bridge --check` flag. The transport seam is exercised at `socket.socketpair()`; the endpoint custody assertion stays where the socket is really created, so the seam never becomes a constant compared with itself | `developer` + `architect` | the mount gains `AF_UNIX`, or a second listener is proposed |
| `RS-94` | **Refusals are unattested and the audit table is write-only.** `RD-70` means no `declined` audit row exists; `audit` has no read path, no index on `run_id`/`recorded`, and survives `drop_run` by design (`state.py:391-396`). Rotation and launch cannot write an audit row inside a SQL mutation transaction at all (`DBA-OG-07`), so they log to the process log only | `developer` + `itso` | the first retention or read-path decision, or a `prod` phase |
| `RS-95` | **A rollback unspends the token.** The spend is the last statement of the transaction (`state.py:845-847`), so a failed mutation leaves `used = 0` and the same token replays until expiry: the guarantee is "at most once applied", never "at most once attempted". The plan's token evidence says exactly that and asserts the replay into the same refusal | `tester` + `developer` | the commit that moves the spend ahead of the mutation |
| `RS-96` | **Three patience budgets decide what the operator sees.** Writer 5000 ms (`state.py:153`), reader 250 ms (`web/reader.py:44`), gate 0.25 s (`web/gate.py:61`): the same contention is a stall for one caller and a refusal for another. Rotation also orders by `created, id`, which ties same-second runs, so its ascending order is by `id` | `developer` | one shared, declared budget constant |
| `RS-97` | **Every mutation can make the poll page unavailable.** `hot_journal` fires on a *healthy* rollback journal (`web/gate.py:127-139`), so a read landing inside a mutation answers `503` with wording that reads as corruption. The fail-closed behaviour is asserted; busy-awareness is not, and the first honest consequence is the operator seeing a false corruption report | `developer` + `dba_dwh_specialist` with `DBA-OG-01` | the increment that makes the read tier busy-aware, or the first `503` measured on a healthy poll |

### 2.2 `DBA-OG-*` rows — the store findings the plan step left uncarried

The plan step imported "`DBA-01` … `DBA-12`" **by reference and recorded none of them**, so
the plan's claim that every reservation carries an owner and a reopen condition was false for
twelve rows. They are re-derived here at the review, **re-based from `DBA-01`…`DBA-12` to
`DBA-OG-01`…`DBA-OG-12`** because the bare `DBA-*` series runs to `DBA-22` in another
component's contributions file (`docs/plans/achat-web-cli-contributions.md`). The count is
twelve: two further candidates were merged into `DBA-OG-05` and `DBA-OG-08`, none invented.

| # | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `DBA-OG-01` | A read landing inside a mutation is refused by the sidecar probe `hot_journal`, which fires on a **healthy** rollback journal, so the one-second poll answers `503` with text that reads as corruption | `developer` | the read tier becomes busy-aware, or the first `503` is measured on a healthy poll |
| `DBA-OG-02` | The "held by a writer" refusal is asserted only against `BEGIN EXCLUSIVE`, while `Store.write()` takes `BEGIN IMMEDIATE`, which never blocks a `mode=ro` reader: the live-writer case is unproven | `tester` | a check holding one real `Store.write()` open |
| `DBA-OG-03` | Skip-if-held cannot separate "lock held" from "unknown run": `worker_lock` raises the same `WorkflowError`, so rotation would swallow a real failure | `developer` | a distinct refusal type, or rotation enumerating runs before locking |
| `DBA-OG-04` | Dry-run byte identity is unachievable if the dry run takes run locks, because `worker_lock` opens and creates `<run_id>.lock` | `developer` + `tester` | the dry-run check defined over the whole root |
| `DBA-OG-05` | No global lock order is stated: mutations take the run lock then `BEGIN IMMEDIATE`, rotation takes N run locks; a reversed order burns the 5 s `busy_timeout` and surfaces as "database is locked" | `developer` | the written order plus one contention check |
| `DBA-OG-06` | Three patience budgets on one file (writer 5000 ms, reader 250 ms, gate 0.25 s), so the same contention is a stall for one caller and a refusal for another | `developer` | one shared, declared budget constant |
| `DBA-OG-07` | Rotation and launch cannot satisfy `R-OG-14.1`'s audit-in-the-mutation rule: their mutation is a rename+truncate or a spawn, not SQL, so an audit row could attest an act that then failed | `developer` + `dba_dwh_specialist` | the design that omits that row or fixes a write-ahead order |
| `DBA-OG-08` | The spend is the last statement, so a rollback leaves `used = 0` and a failing mutation lets the same token replay until expiry: "at most once applied", never "at most once attempted" | `tester` | the check that a failed mutation leaves `used = 0` and replays into the same refusal |
| `DBA-OG-09` | `audit` has no read path, no index on `run_id`/`recorded`, and survives `drop_run` by design: unbounded, unqueryable, unretained | `developer` + `documentalist` | the first retention or read-path decision |
| `DBA-OG-10` | No fixture expresses the states the service must refuse: no held `.lock`, no `uncertain`/`failed`/`paused` step, no transcripts, no zero-run store, no used or expired token row | `tester` | `tests/support/web_fixtures.py` landing with one named fixture per refusal row |
| `DBA-OG-11` | "A seeded fixture root takes the verdict its own modes give" is false here: `0700`-intent roots report `0777`/`0666`, which is why `tests/test_web_server.py:156` already passes `allow_degraded=True` | `tester` + `itso` | a mode-honouring host (`RS-02`) |
| `DBA-OG-12` | "A second rotation never overwrites an archive" is not enforced: the archive name is check-then-use and `os.replace` overwrites silently, and bytes appended between copy and truncate are lost | `developer` | an `O_EXCL` archive create plus one concurrent-rotation check |

### 2.3 ITSO normative wording owed to the spec (kept verbatim for the next write)

- **`R-OG-8.8` — socket peer authentication.** The write service **SHALL** create its
  endpoint inside a directory reachable by the owning account only, bind it `0600`, and
  verify the peer's uid equals its own effective uid **before** reading a request byte;
  where the endpoint cannot be created, the service **SHALL** be absent and every
  mutating route **SHALL** answer `503` without creating a byte in the root.
- **`R-OG-8.9` — header totality.** Every response **SHALL** carry the `R-A-50` literal
  and the five `R-A-51` headers, including any status the HTTP library generates.
- **`R-OG-8.10` — the log names no request.** The process log **SHALL** record the
  matched route template, the method and the status only.
- **`R-OG-8.11` — reply schema.** A reply **SHALL** carry a code, counts and run/step
  identifiers only: no absolute path, no token, no echo of a request field.
- **`R-OG-9.3` — the environment is closed over both processes.** The server and the
  write service together **SHALL** read exactly the three names of `R-OG-9.1`.
- **`R-OG-14.6` — rotation's lock discipline.** Rotation **SHALL** take each run's lock
  in ascending id order, skip a held run without failing, and answer `busy` rather than
  a partial rotation.
- **`R-OG-14.7` — retry never acknowledges on the page's behalf.** A `retry` **SHALL** be
  answered `declined`, token unspent, unless the request carries
  `acknowledge_uncertain: true`.
- **`R-OG-14.4` (amendment, corrected at review).** The opener's public attribute set

  **SHALL** equal the twelve names — the ten read names of this clause plus `lock`,
  `recover`, `write` and `close` — and its connection handle **SHALL** be private.
  (Measured today: fifteen public names, `db` included; the plan step's wording, "ten
  names plus `close`", was still unsatisfiable because the clause body itself requires
  `lock`, `recover` and `write` to exist. `RD-84` implements the corrected set at `W1`.)


### 2.4 Reservations opened at the implement step (rule 10, phase `dev`)

| # | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-98` | `R-OG-8.1`'s "the token is withheld" limb is proved against the **store's** API, not the protocol: the service mints, holds and spends the token, so a caller can never withhold one. The caller-side gate the protocol does carry is the explicit `confirm` field, asserted on all three actions | `itso` | the protocol admits a caller-supplied token |
| `RS-99` | A mutation can make the next poll answer `503` while the store is held; the wording is the fixed one and reads as unavailable rather than as corruption. Fail-closed is asserted; the operator-facing sentence is not re-tested under a concurrent writer | `developer` + `dba_dwh_specialist` | the first reported case of a poll refused during a mutation |
| `RS-100` | The **six spec clause defects** are implemented to the stricter reading and not written back: `R-OG-13.3`'s confirmation limb, `13.2`'s reachability limb, `4.5`'s unscoped control count, `14.4`'s nine/ten miscount, `8.1`'s "or" and header totality | `spec_specialist` | the operator authorises a separate `spec/` write, which pins them and owes a fresh ITSO review at the new blob |
| `RS-101` | Rotation and flow launch have **no rendered control**: they are route rows with an explicit `confirm` field. A page that gains one needs a designer review and an interaction-guidelines entry before it ships | `product_designer` | the first rendered rotate or launch control |
| `RS-102` | The pin banner renders on the two profile documents only (`RD-101`); a page carrying both the banner and the polling live region would make the "one live region" claim false | `product_designer` | a page carrying both |
| `RS-103` | The console binds no keyboard shortcut of its own; `2.4.3` is asserted as "no positive `tabindex`" plus the declared DOM order, not as a measured tab traversal | `product_designer` | the first rendered focus-order measurement |
| `RS-104` | `orchestration/web/assets/app.js` is exercised at source level only: no browser runs in this suite, so a defect in a branch no assertion reads would not be caught. The console's behaviour claims are therefore structural | `developer` + `tester` | a browser-driven test harness |
| `RS-105` | The design substrate is widened in place (`RD-86`, `RD-101`): seven inventory rows, five surface-scoped checklist rows and the `1.3.4` row. It is a documentation amendment with a machine check on the set, not a re-review of the criteria | `product_designer` | the next design review of `docs/design/` |
| `RS-106` | The service still authorises by filesystem capability alone: there is **no** peer-uid check, and `SO_PEERCRED` is absent from `orchestration/bridge.py`. `RS-73` reads as if such a check existed and is corrected here: what ships is the token's once-only discipline, the endpoint's `0o600` mode and the loopback-only served tier | `developer` + `itso` | the commit that adds a `SO_PEERCRED` comparison before the first request byte, together with a `0700` endpoint directory |
| `RS-107` | `R-OG-5.9` asks for one stderr line per call while `R-OG-9.1` sends every `INFO` line to stdout; this run keeps nine-to-stdout (the clause's own table) and writes only `Error: ` to stderr, so the two clauses are read together rather than literally | `spec_specialist` + `developer` | the next `spec/` write that splits or reconciles the two clauses |
| `RS-108` | The `R-OG-14.4` amendment's word "twelve names" is a miscount of its own list: `reader.PUBLIC_NAMES` is **fourteen** names (the ten read names plus `lock`, `recover`, `write`, `close`), which is what `RD-84` implements and what `tests/test_web_read_api.py` asserts | `spec_specialist` | the next `spec/` write, which owes the corrected count |
| `RS-109` | Refusal-row copy is the clause as object (`not in this build: R-OG-12.4.`), and one card sentence leaks an enum (`Authentication api_key.`); both are escaped and clause-named, so the property that matters holds, but the wording is not a designer-approved sentence | `product_designer` + `documentalist` | the next design review of `/providers` copy, or a spec clause that fixes the sentence |
| `RS-110` | Page titles are generic (`AcpGenerator console`, `Runs`, `Questions`, `Profiles`, `Providers`, `Ollama`): `2.4.2` holds because each title equals its single `h1`, but a title carrying the run id would read better and is not required by any clause | `product_designer` | the first rendered-title measurement, or the clause that requires a distinct title per record |
| `RS-111` | Two limbs of `R-OG-8.7` are asserted by predicate and not by the command the clause names: the `git check-ignore` limb is unasserted **and unsatisfiable as written** — `.gitignore` carries no pattern for a key file, so `git check-ignore -v` matches nothing to confirm — and the tracked-name scan uses `fixtures.KEY_NAMES`, which is not `transcripts.SECRET_KEYS` (nine names against the module's set, and the reviewer's tracked scan finds 5 pre-existing hits for the module's set and 0 for the fixture's) | `itso` + `tester` | the commit that adds the ignore pattern, unifies the two name sets and asserts the `check-ignore` limb |
| `RS-112` | The approved plan's §4.3 says the served tier declines an unavailable service "before any connection"; in the landed code the connection is attempted first and the refusal is the caught `ClientUnavailable` (`503`). The behaviour is the one the clause requires - one sanitised sentence and no mutation - and the plan's sentence is not rewritten, being the console's file | `architect` | the next plan revision for this surface |

The plan file `docs/plans/run-b4123a8825d5-plan.md` carries one absolute Windows
path at line **35** (it is 397 lines long; the earlier "line 518" in this row was
a miscitation, corrected at review, `RD-106`); it is the console's own file for
this run and was not rewritten by `implement`, which owes no plan text.

### 2.5 Reservations opened at the review step (rule 10, phase `dev`)

Every row below is open at commit `1cc2ec0` and was returned either to the
developer as a defect (`RV-01`…`RV-07` of
[`../plans/run-b4123a8825d5-review.md`](../plans/run-b4123a8825d5-review.md)) or
recorded here. None stops the step in `dev`.

| # | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-113` | `R-OG-9.1`'s check asks that "a refused mutation writes one `WARNING` line"; the landed refusal path writes one `Error: ` line (`R-OG-8.4`, `R-OG-8.6`) and nothing named `WARNING`, and no test asserts one. The clause body's "`WARNING` and above on stderr" limb holds | `spec_specialist` | the next `spec/` write, which owes the seventh clause correction (`RD-105`) |
| `RS-114` | `R-OG-5.7` names its parameters in the query (`?max_bytes=&dry_run=`); the served row reads both from a JSON body and ignores the query, so the plan's own `W6` preview declines instead of rendering the dry run (`RV-02`, `RD-103`) | `developer` + `spec_specialist` | the commit that reads the query as a fallback, or the `spec/` write that states the body-only shape |
| `RS-115` | `R-OG-5.10` says one crawl over **every** served read route; the crawl covers 13 of the 23 read rows, so the pages, the two assets, `/api/profiles`, `/api/profiles/{id}`, `/api/providers` and `/api/ollama` are never snapshotted | `tester` | the crawl iterated over `ROUTE_TABLE`'s GET rows (`RV-08`) |
| `RS-116` | The validate checklist's "the checklist's 55 rows" is measured by inspection, not asserted: `test_design_checklist` pins the structure, the six blocked subjects and the absence of a conformance word, and no item counts the rows | `tester` | one `assertEqual(len(rows), 55)` in `test_design_checklist` (`RV-09`) |
| `RS-117` | Plan §6.3 lists seven guard moves and the note's §11 records seven failure lines, but they are not the same seven: the `W0` golden pin and the `W5` `TIER_NETWORK_ALLOWLIST` gain for `bridge.py` carry no line, and four recorded lines are not §6.3 rows | `documentalist` + `developer` | the note's §11 corrected to one line per §6.3 move, or the two creations labelled "new file, no red state" (`RV-10`) |
| `RS-118` | `R-OG-11.4`'s "a symlink resolving outside `spec/`" limb has no reproducer: the containment code reads correctly and the `..`/absolute/absent limbs are asserted, the symlink limb is not | `tester` | the plant that the rotation check already uses, applied to `launch` (`RV-11`) |
| `RS-119` | `R-OG-8.3`'s "a planted `os.stat_result` with a widened mode makes the refusal check redden" is asserted through the `gate.mode_of` seam only; the widened-mode redden itself has no plant | `tester` | the widened-mode plant over `gate.measure` (`RV-12`) |
| `RS-120` | A **duplicate `Host`** header is accepted (first value wins, `200`) where a single equal authority is required. Not exploited: the header is client-chosen by any local process anyway (`RS-124`) | `developer` + `itso` | the commit that refuses more than one `Host` value |
| `RS-121` | The **bundled SQLite 3.50.4** carries CVEs fixed in 3.54.0 (authorizer bypass, FTS3/4/5 and RTree, page-cache disclosure, stack-exhaustion DoS); FTS3/4/5 and RTree **are** compiled in. Not reachable here: no attacker-controlled SQL, no FTS/RTree table, a local `mode=ro` reader with `query_only=1`; EPSS ≤ 0.35 %, no KEV entry. The ITSO's consultation record is in the review file | `itso` + `developer` | a runtime bump to a CPython build bundling SQLite ≥ 3.54.0, or any untrusted `.sqlite3` file in scope |
| `RS-122` | The suite is **not deterministic at this commit**: one full discover in five failed inside `test_orchestration_delivery_stale` (`DeliveryError: git push origin HEAD:trunk failed`) and passed in the other four and in isolation. The module and `orchestration/delivery.py` are byte-identical to the default branch, so this is a pre-existing order dependency, not a regression of this diff — but the gate cannot be described as reproducible until it is fixed | `developer` + `tester` | the first recurrence on a clean host, or the commit that makes the test order-insensitive |
| `RS-123` | The **confirmation is decided in the service, after the connection**: with the service absent a withheld confirmation, a `confirm: false` and a path outside `spec/` all answer `503`, so `403`/`400` are unreachable on this host. The property that matters — nothing acts unconfirmed — holds | `architect` + `developer` | the commit that decides the `confirm` precondition in the served tier before the connection (`RS-112`'s sibling) |
| `RS-124` | **Any local process can drive all three mutating routes unauthenticated**: the `Host` and `Origin` checks are set freely by a non-browser client. The request accepts this (`spec/orchestrator_gui.md` §15, "No authentication is offered: one operator, loopback only") and no operator answer overrides it; the register did not carry the plain statement | `itso` + `architect` | the container cycle (`R-OG-14.5`), or the first multi-user host |

### 2.6 Reservations opened at the implement step's review fixes (rule 10, phase `dev`)

| # | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-125` | The `R-OG-4.6` no-`<script` guard is an **identity over the count** (`assertEqual(body.count("<script"), 1)`) plus `assertNotIn("<script>")`, not the bare substring `RV-04` names: measured, every served document carries exactly one `<script`, the same-origin `app.js` element the clause requires, so a bare-literal scan cannot pass on the page the spec asks for (`RD-110`) | `developer` + `tester` | the commit that serves a second script element, or one whose markup is parsed rather than scanned |
| `RS-126` | `R-OG-5.7`'s query form is measured at `rotation_request()` and over HTTP with `client.request` mocked; on this host the service cannot bind (`RS-72`), so the round trip from a query string to a live rotation is never measured end to end | `tester` | a host where `AF_UNIX` binds, or the container cycle (`R-OG-14.5`) |

### 2.7 Reservations closed at the implement step's review fixes

Each row's reopen condition was met by this commit; the row above stays as written so
the record of what was open is not rewritten.

| # | Closed by | Evidence |
| --- | --- | --- |
| `RS-114` | the commit that reads the query as a fallback (`RD-109`) | `rotation_request()` reads the query first; one HTTP item asserts the service request carries both parameters; four items compose it into `bridge.handle` |
| `RS-115` | the crawl iterated over `ROUTE_TABLE`'s GET rows (`RV-08`) | 23 read rows, 23 crawl paths, a planted row taking it to 24 |
| `RS-116` | one `assertEqual(len(rows), 55)` in `test_design_checklist` (`RV-09`) | the item plus its planted `4.1.1` row, which moves the count to 56 |
| `RS-117` | the note's §11 corrected to one line per §6.3 move (`RV-10`) | seven rows in the plan's order, the four non-§6.3 lines in their own table, and the four creations (`W0`'s golden pin, `W1`'s `views_json.py`, `W5`'s `bridge.py`, `W7`'s three design documents) labelled "new file, no red state" |
| `RS-118` | the plant the rotation check already uses, applied to `launch` (`RV-11`) | a real symlink to a file outside `spec/` where the host allows one, a planted `Path.resolve` where it does not — the branch this host can take is exercised and the other is planted, the same two-branch shape the rotation check uses — and the reply is `path_outside_spec` with no spawn and the run count unchanged |
| `RS-119` | the widened-mode plant below the `mode_of` seam (`RV-12`) | a real `os.stat_result` with a group bit → `DEGRADED` and `admit` refusing; the narrow plant → `ENFORCED` and admitted; the plant's own read proved |

`RS-113` stays open to the next `spec/` write, as `RD-105` and `RD-108` record; its
measured limb (zero `WARNING` lines on the refusal path) lands here.

---

## 3. Operator answers in force

The three answers of [`docs/tasks/orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md)
remain binding and are not edited: the container half stays out of the cycle; the
degraded-store opt-in stays as the ITSO admitted it (host only, off by default, one
`WARNING` line, refused off loopback); the interpreter advice for the Windows host
stands. This run adds no operator answer of its own (§1 rows are questions, not answers).

---

## 4. Landing log

| Step | Commit | Note |
| --- | --- | --- |
| `plan` | this file and `docs/plans/run-b4123a8825d5-plan.md` | the plan is the console's plan file for this run |
| `plan-review` | `docs/plans/run-b4123a8825d5-plan.md` (revision 2), `docs/plans/run-b4123a8825d5-plan-review.md`, this file | the Project Lead's review plus seven targeted follow-ups; 18 decisions and 12 reservations added, 12 store rows carried, 20 corrections adopted, no increment dropped |
| `implement` | `1ca7bd9` … `8835a4a`, then this file and the carriers | eight increments `W0`…`W7`; `RD-96`…`RD-101` and `RS-98`…`RS-105` added; suite green at 1931 items, 11 skips |
| `implement` (review fixes) | this commit | the designer and ITSO findings of this step closed: socket timeouts on both ends of the service, the symlink check moved before `resolve()`, the audit row as the injection point, `414`/`501`/`505` measured with the five headers, no-positive-`tabindex` and the recommended marker on `/`, the checklist `2.4.3`, inventory `§3` and provider-card wording, the guidelines' confirmation copy and service sentences; `RS-106`…`RS-112` added |
| `review` | `1cc2ec0` reviewed; this file and [`run-b4123a8825d5-review.md`](../plans/run-b4123a8825d5-review.md) landed | tester and ITSO verified the same commit independently; suite, floor, skip census, per-module counts and guard set reproduced; verdict **fail** on five defects (`RV-01`…`RV-05`) and two documentation defects (`RV-06`, `RV-07`) returned to the developer, plus five missing-evidence gaps (`RV-08`…`RV-12`); `RD-102`…`RD-107`, `RS-113`…`RS-124` added, `RS-111` amended, the second `### 2.3` heading renumbered and the plan-path citation corrected (`RD-106`) |
| `implement` (review defects) | this commit | `RV-01`…`RV-05` closed on the code and `RV-08`…`RV-12` closed on the evidence: rotation's dry run is the default (`bridge.rotate`), the rotate row reads `R-OG-5.7`'s query shape (query first, body second), the route table is a closed set of 23 reads and 3 writes, the two narrowed markup literals are restored (`RD-110`), the `WARNING` limb is measured and demoted (`RD-108`), the read crawl is derived from `ROUTE_TABLE`, the checklist count is pinned at 55, and the launch-symlink and widened-`stat` plants land; also corrected the residual `RS-96`/`RS-98` citation in `tests/test_web_service.py`'s docstring (`RV-07`'s class, missed by the review); `RD-108`…`RD-112` and `RS-125`, `RS-126` added, `RS-114`…`RS-119` closed; suite green at 1944 items, 11 skips, guard set 197 `skipped=0` |

---

## 5. Gate rows

| Blob | Measured at `98cee4a` | This run | Verdict owed |
| --- | --- | --- | --- |
| `spec/orchestrator_gui.md` | sha256 `efceb487…c49ea`, 626 lines | **unchanged** (`RD-63`) | the gate was issued at the plan step; re-issue only if a later landing writes it |
| `old_spec/acpgen_and_monitor.spec` | sha256 `1f721272…5420`, 4572 lines, `pins.verdict()` = `pinned` | **unchanged** | no re-pin pair owed; the ITSO verdict stays `WITHHELD` (`RS-14`) |
