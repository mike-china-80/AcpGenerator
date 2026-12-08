# Decisions — run `0f551bf6afd1`, release v2.5.0

Carrier of record for this run, per `agents/team_lead.md` rule 10 (phase `dev`:
nothing blocks; every choice here is the most prudent reversible option) and
`R-A-56`. The standing component carrier
[`orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md) keeps the
v2.1–v2.4.0 rows it already holds; this file holds this run's rows only.

Phase provenance: `runs.phase = dev` (default, `orchestration/state.py:28`).
Branch `task/orchestrator-gui-v2.5.0`. Plan reviewed read-only at `cfc31a7`;
nothing in this step changes `spec/`, `old_spec/` or `agents/`.

Each row is one decision: the choice, the reason, the question the operator
would have been asked in `prod`, and the reservation that keeps the choice
visible. A defect the implement step can fix still fails review; a result
accepted in `dev` with reservations is closed.

---

## 1. Plan decisions

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-270 | The write service runs as a daemon thread started inside `web.server.build_server()`, between the store gate and the `ConsoleServer` construction | `R-OG-16.1` wants one command; `R-A-48` confines the socket family; `__main__.py` may not gain a `--service` flag. Starting inside `build_server` keeps `main()` untouched, so no file has two writers | — (rule 1: architect recommendation) | — |
| RD-271 | Endpoint `/run/user/<uid>/acpgen-orchestrator/<sha256(resolved root)[:16]>.sock`, directory `0700`, socket `0600`; liveness by `connect` (`ENOENT`/`ECONNREFUSED` ⇒ stale ⇒ unlink), `EADDRINUSE` ⇒ one `Error: ` line and no unlink; on `nt`, `<root>/service.sock` when `AF_UNIX` is absent | `R-OG-16.2` forbids a Windows mount; `os.getuid()` is a process credential, not an environment name (`R-OG-9.1`) | Does the `nt` fallback satisfy `R-OG-16.2`, or must the `nt` surface refuse instead? | RS-267 |
| RD-272 | Usage sources 1 (CLI status) and 2 (the CLI's on-disk data) implemented; source 3 exercised on loopback only, with the clause text of `R-OG-17.1` left unchanged | `R-A-48` bans `urllib` package-wide; `R-OG-17.3` already provides the honest path; rewriting the request's own clause is not the operator's authorisation | Should the third source reach a non-loopback documented interface, and under which egress limbs? | RS-259 |
| RD-273 | A reading lives at `<root>/usage/<provider>.json`, `0600`, atomic `replace`, written only by the service, read by one `views_json` accessor; absent, corrupt or stale version ⇒ no reading and no gauge | A third `Store(` in `bridge.py` inverts pinned scans; `host_state.json` is forgeable fixture input | — | — |
| RD-274 | `steps.agent`/`steps.model` (`TEXT NULL`) plus `attempts.agent`/`attempts.model` snapshot; `_migrate_scope()` shaped on `_migrate_phase`; `create()`'s step INSERT names its columns; the read tier never migrates; absence renders `not recorded` | `state.py:367-370` inserts positionally, so a new column breaks every later `create` | — | — |
| RD-275 | `attempts.owner` = `<os-family>/<host>/<pid>/<start-tick>` with `attempts.heartbeat` (60 s write, 180 s grace), vetoing in both `recover()` and `stop()`'s orphan limb | The two OS families do not see each other's locks; a seeded worker-less attempt must still recover | — | — |
| RD-276 | "New run" is `<a id="new-run" target="_blank" rel="noopener" href="/launch">`; pickers are `<select>` elements inside a `<fieldset>` with a `<legend>` and one `<label>` each; submission is a JSON `fetch` POST from `app.js` | the pinned CSP is `form-action 'none'`; `window.open(` is scanned; a `target=_blank` link opens a separate browsing context with no popup blocker | — | RS-272 |
| RD-277 | Glossary: `step` = a row of the run's `steps` table, vocabulary `backends.AGENT_STEPS` (six); `phase` = `runs.phase` (`dev`/`prod`). Role profiles are not edited; the authority's own glossary already reads this way (`old_spec:...` §3) | `agents/team_lead.md:9` is narrative prose, not the storage vocabulary; editing role profiles is outside the request | — | — |
| RD-278 | The gate is three named rows: 3.14.10 full discover (the only "green"), 3.11.16 census with a per-module exclusion table, and the web+orchestration subsets for clause verdicts. Floor 1723, asserted by a constant created in P0 | the recurring review failure is a green claim that does not reproduce; `tests/test_suite_size.py:16` `MIN_TESTS = 55` never asserts this suite | — | RS-271 |
| RD-279 | Every closed set is re-derived from one data constant plus an independent literal contract in `tests/support/contracts.py` (owned by the tester, created in P0); existing pinned counts are re-aimed with their plants kept | a test reading its expected value from the module under test cannot fail | — | — |
| RD-280 | No nonce in rendered HTML (`R-OG-14.3` forbids a rendered authorising value); the new outbound actions are POST-only with `confirm: true`; a crawl proves zero service calls and zero spawns; `SO_PEERCRED` checked where a real socket exposes it, skipped with a named reason on `socketpair`, never claimed on `nt` | keeps `R-OG-14.3`'s Check true and states what is not enforced | — | RS-260 |
| RD-281 | A typed request reuses the console's existing `create vibe "<request>"` through the service; if it cannot be proven offline it renders disabled with its reason, and the check asserts that branch only | `R-OG-11.3`'s argv is the file form only; `spec/` is never written by a route; a check that passes on both branches cannot fail | — | RS-268 |

---

## 2. Plan-review decisions

The plan-review step reviewed revision 1 read-only with the Project Lead in three
waves (team_lead, spec_specialist, tester → product_designer, itso, architect →
team_lead again). The rows below are what the review changed.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-282 | `R-OG-20.1`'s text is kept verbatim: no "a separate window or tab" rewrite. The delivery is one `<a target="_blank" rel="noopener">`, and the check asserts one new browsing context opened by one confirmed gesture | the operator authorised S1 amendments against `old_spec/acpgen_and_monitor.spec`, not edits to the request's own clauses; which of window or tab a browser opens is the browser's decision, and `BLK-WEB-RENDER` keeps it visible | Should the request's own clause read "a separate window or tab", accepting that the browser decides? | RS-272 |
| RD-283 | `R-OG-17.1`'s third source is exercised on loopback only and its clause text is untouched (replaces RD-272's wording change) | same reason as RD-282; the narrowing is recorded, reversible, and does not rewrite scope | Recorded above, RD-272 | RS-259 |
| RD-284 | The amendment set grows from three S1 items to six: `S1-42` (§10 item 2 fourth form, `R-A-48` body and Check), `S1-43` (§2 in-scope bullet, §11 CLI block gains `python -m orchestration web`, mints `R-A-58` gesture and peer uid, `R-A-59` egress custody, `R-A-60` per-step agent and model), `S1-44` (§22's stale "fifteen files" sentence), `S1-45` (`R-A-43` + `R-A-44` restated for the in-process service and the gesture; `R-OG-10.6`'s closed three mutating routes replaced by the enumerated set), `S1-46` (Part D: strike "Refused in this build (`RS-06`)" on `R-OG-12.4/12.5/12.6/13.3/13.4`, mark each superseded in place, restate Part D `R-OG-13.5` as disabled-with-reason, retire `RS-06`), and `S1-47` at I3 (`orchestration/web/document.py`, §4 list 23 → 24) | Part D is the component's single live text and still forbids five behaviours the request asks for; without `S1-45` the serviced mutations contradict `R-A-44`; without `S1-43`'s §11 line `R-OG-16.1` has no declared command; `S1-46` is the operator's own "amend where a clause forbids" instruction | — | — |
| RD-285 | Three spec writes, three pins, three ITSO verdicts: P0 (`S1-42`…`S1-46`), I3 (`S1-47`), I7 (the end-of-run authority documentation `AGENTS.md` requires) | `AGENTS.md` "End-of-run authority documentation" makes the third write mandatory; the blob-pin procedure re-issues the verdict at each new blob | — | — |
| RD-286 | I2 splits into I2a (service half, writer A) and I2b (served half, writer B); I4 into I4a (storage and console operands, A) and I4b (page fields, B). Order A → B, seam one-way, `pins.py` belongs to writer A | two writers with no split and no order is an ownership defect; a B-first commit makes `views_json` select a column that does not exist yet | — | — |
| RD-287 | `tests/support/contracts.py` is created in P0 and owned by the tester; the carrier census `tests/test_carrier_figures.py` starts there with the rows P0 can already regenerate, and gains a row per increment | the file does not exist today, so three lessons and `RD-279` rested on nothing | — | RS-274 |
| RD-288 | The service is started and stopped inside `build_server()` on a `threading.Event`; the thread prints nothing on success; the failed-bind path stops and joins before answering one `Error: ` line; `signal` and `threading` stay out of `orchestration/web/` | `main()` sees one call (`server.py:1429`), the `accept()` loop exits only on `KeyboardInterrupt` (`bridge.py:612-640`), and a failed bind otherwise leaves a live second `AF_UNIX` listener | — | — |
| RD-289 | `orchestration/web/document.py` is a pure renderer (`render(text)`), emits no link and no inline style; `plan_text(workspace, run_id)` and the masking seam stay in `views_json` | `test_web_reader.py:577-581` asserts the path-opening module set equals `{server.py}`; `href` from file content trips `REFERENCE_PATTERN` | — | — |
| RD-290 | Every user-facing increment carries design rows in the existing corpus (`docs/design/component-inventory.md`, `interaction-guidelines.md`, `orchestrator-console.md`, `wcag-2-2-aa-checklist.md`) in its own commit, with `COMPONENT_NAMES` and `CRITERION_ROW_COUNT` re-derived and their plants kept | the corpus and its two tests exist and pin those sets; `RS-271`… `RS-81`/`RS-251` reopen on the next commit touching `docs/design/README.md`, which I7 is | Should a design row use the corpus's `measured / proxy / blocked (<CODE>)` vocabulary where the profile says "pass/fail"? (decided yes, RD-290) | RS-264 |
| RD-291 | The suite floor lives in a new `tests/test_v250_floor.py` with `FLOOR = 1723`, asserted only on the gate interpreter (3.14.10) and skipped with a named reason elsewhere | `MIN_TESTS = 55` would let a commit delete 1 600 tests and stay green; 3.11.16 collects 1083 and is a census, never a verdict | — | RS-271 |
| RD-292 | The lessons cite only ids that resolve in force; the plan-local labels (`DEV-1`, `DEV-3`, `V25-T-*`, `SPEC-OG-03`) are marked as plan-local, and `L17` is added: a finding closes only by re-running its original reproduction at the reviewed SHA | two lessons cited `R-A-61`/`R-A-63`, which do not exist; the recorded `RG-46`→`RG-51` class had no row | — | — |
| RD-293 | The 3.11.16 row is recorded as a census: `Ran 1083`, `FAILED (failures=21, errors=34)`, 163 s, measured twice at `cfc31a7`; the words "not a regression" are withdrawn until a parent-commit comparison exists, and a per-module table (module, count, error class, cause, `BLK-*`/`RS-` id) is written at I7 | 34 errors are not 34 modules: 17 modules fail to import (`ruamel` and peers absent) and 17 errors are runtime; the 21 failures are unclassified | — | RS-271 |
| RD-294 | The working specification gains a version/date/changelog table and the `step`/`phase` harmonisation in §19–§20 and the two headings, in the same P0 write; the French mirror follows in the same commit | `spec/orchestrator_gui.md` carries no version row, and §19.1/§19.2/§19.3/§20.1–20.4 call the six `AGENT_STEPS` "phases" while `runs.phase` is `dev`/`prod` | — | — |
| RD-295 | `R-OG-17.2`'s scan covers five surfaces (response body, response stderr, audit row, sidecar, store bytes and `git ls-files`), and the probe reuses `bridge.LAUNCH_ENV_KEYS` with set equality raised from `⊆` | `R-OG-8.7` names the process log and tracked files; `tests/test_web_service.py:1103`'s subset assertion admits an inline dict | — | RS-261 |

---

## 2a. Implement-phase decisions

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-296 | The amendment write is `S1-42`..`S1-46` as the plan words it, plus the working specification's version table and the `step`/`phase` harmonisation of `R-OG-19.1`-`19.4` and `R-OG-20.2`-`20.4`; `R-OG-20.1`'s window wording is untouched (`RD-282`) | the plan's P0 increment names each edit, and `RD-294` records the harmonisation; the request's own clause text keeps the reading `RD-282` protects | — | — |
| RD-297 | The specification gate's measurable checks (`test_spec_truthup`, `test_spec_blob_pin`, `test_spec_authority`, `test_release_docs`, `test_static_scans`, `test_carrier_figures`) pass at the new pin; the ITSO verdict at the new blob is recorded as **owed in review**, not as taken | in `dev` nothing blocks and no role's verdict is taken by the implement step; a verdict recorded as taken would be a false claim (`L17`) | — | RS-275 |
| RD-298 | `tests/support/contracts.py` carries the closed sets `AGENT_STEPS`, `RUN_PHASES`, `MUTATING_ACTIONS`, `LAUNCH_ENV_KEYS`, `SUITE_FLOOR = 1723`, `LAST_S1_ITEM = 46` and `LAST_REQUIREMENT = R-A-60`; `tests/test_v250_floor.py` counts `def test_` definitions by AST (1726 on disk) instead of re-discovering the suite inside the running one | a second `discover()` inside a running suite re-imports every module and measures the loader rather than the tree; the two readings are stated apart (`L8`) and the AST census reddens on a deleted test | — | RS-274 |
| RD-299 | `tests/test_carrier_figures.py` opens with the rows P0 can already regenerate - the authority's pair, the last `S1` marker, the last requirement id, the request's 18 clauses and the mirror's identifier set - and each later increment adds its own row | a figure row that cannot regenerate its figure is not written as a figure (`L1`); the file is created here because three lessons and `RD-279` rested on a file that did not exist | — | — |

| RD-305 | `I2a` and `I2b` land in **one** commit on this branch, with the seam still one-way (service half first inside the diff, served half second) | the served half is the only caller of the three new service actions: a commit carrying only `I2a` would ship actions no test on this host can reach (`RS-276` records that the gate interpreter has no `AF_UNIX`), and `RD-286`'s order is preserved inside the diff. The plan's one-commit-per-increment rule is met for the file set, not for the two labels | — | — |
| RD-306 | A usage probe answers `no_value` (HTTP `502` at the route) and writes **no** sidecar when no window parsed | a sidecar that states nothing is a byte a later reader could mistake for a measurement (`RD-273`); the card renders the reason from the response (`R-OG-17.3`) | — | — |
| RD-307 | The three sources are implemented in the clause's order: the CLI status command, the data the CLI keeps under `HOME` (`PROVIDER_DATA_FILES`), then a documented interface **only when a caller names one on loopback** - the service never does | `R-A-59` confines egress to loopback in this build (`RS-259`); `HOME` is already in `LAUNCH_ENV_KEYS`, so `R-OG-9.1`'s closed set stays closed. Every provider form is recorded `unverified` (`RS-265`) and the reading names the source that answered | Does one installed CLI report a window in the form this build parses? | RS-265, RS-278 |
| RD-308 | The five `not in this build` rows are retired; the same scan is inverted (rows must be absent, plants kept), and a control the write service cannot reach renders `<button disabled>` with `Disabled: <reason>` in text | `S1-46` lifts Part D's refusal; `R-OG-13.5` asks for disabled-with-reason and forbids a refusal row for these five clauses. The service state is read from the page's own `ServiceThread`, never from a connection, so a page load still opens no socket (`R-OG-17.1`) | — | — |
| RD-309 | Measure, Download and Uninstall act against `127.0.0.1:11434` and record at `<root>/ollama/models.json`, `0600`, atomically; a download records `progress: unmeasured` | `R-OG-13.2` pins the loopback address; `RS-266` keeps the progress limb honest rather than inventing a percentage | — | RS-266, RS-264 |

| RD-310 | A transcript page answers `200` with a sentence when the step has no attempt or no transcript yet, and `404` only when the run does not carry the step | the step exists and the operator asked for it, so "nothing captured yet" is an answer and not a missing document; the crawl that resolves every served reference to `200` stays true. A foreign step name is still a `404` | — | — |
| RD-311 | The live tail appends the console's own rendered line, labelled `Transcript`, rather than parsing records a second time in the browser | one renderer for the console's text (`views.transcript_text`), no record-to-HTML path in the page, and the append writes text nodes only, so a mask stays a mask and a planted tag stays text (`R-OG-19.3`) | — | RS-264 |
| RD-312 | A run's plan is read from `<workspace>/docs/plans/run-<RUN_ID>-plan.md`, where `<workspace>` is the tree the tier was installed in, and a run id that is not one path segment names no file | `R-A-54` fixes the path and the tier must not depend on the process's working directory; `_safe_component` keeps a served run id inside that directory | — | — |
| RD-313 | `S1-47` declares `orchestration/web/document.py` in §4's list (twenty-four files, nine web modules); the pin moves to `e01112d` / `6020f2fd…eed9` / 4674 lines in its own commit | `DECLARED_COUNT` equals the module set on disk, so the specification line and the module ship in one commit (`RD-284`); a commit cannot carry its own digest | — | RS-275 |

| RD-300 | The write service is one `bridge.ServiceThread` started by `web.server.build_server()` between the store gate and the bind, `start_service=True` by default and `False` for a caller that measures the served tier alone; `serve()` stops and joins it in its `finally` | `R-OG-16.1` wants one command; `RD-270`/`RD-288` fix the insertion point and the stop path, and `main()` keeps its one call so no file gains a second writer | — | — |
| RD-301 | On a host without `AF_UNIX` the page still serves and every mutating row answers the pinned `503` with one `Error: ` line; `build_server` raises the bind sentence only when the family is present and the bind still failed | the gate interpreter has no `AF_UNIX` (`RS-72`), so refusing to start would make the page unusable on the operator's own host; the pinned `503` is the honest answer, and the refusal path stays reachable where the family exists | — | RS-276 |
| RD-302 | The endpoint is `/run/user/<uid>/acpgen-orchestrator/<sha256(resolved root)[:16]>.sock`, directory `0700` and socket `0600`, keyed by the resolved root; `nt` keeps `<root>/service.sock`; liveness is a `connect`, and a stale endpoint is unlinked before the bind | `R-OG-16.2` forbids a Windows mount for the socket; `RD-271` fixes the shape; no environment name is read, so `R-OG-9.1`'s closed three stay closed | — | RS-267, RS-277 |
| RD-303 | `attempts.owner`/`attempts.heartbeat` carry `<os-family>/<host>/<pid>/<start-tick>` and the last beat; the grace is 180 s, `recover()` and `stop()`'s orphan limb both consult the veto, and an owner-less row is never protected; the host name comes from `platform.node()` | `RD-275`; `R-A-48` compares the network family by equality, so a fourth `socket` import for a hostname would widen a closed set | — | RS-263 |
| RD-304 | The two columns are added to the fresh `attempts` DDL **and** to `_migrate_scope()`, so a new store takes no `ALTER` and a v2.4.0-shaped one gains the pair once; a half-migrated file is refused with one sentence and the connection closed | the phase migration's own test forbids an `ALTER` on a fresh store; a half-migration is the defect `_migrate_phase` already refuses | — | — |

---

## 3. Reservations opened in `dev`

Owner in parentheses, reopen condition after the semicolon. A reservation is
closed by measurement, never by a later review's opinion.

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-259 | `R-OG-17.1`'s third source is exercised on loopback only | itso | the operator authorises a non-loopback egress carrying `R-A-59`'s limbs |
| RS-260 | A scripted `POST` can carry `confirm: true`; the gesture is not a credential | itso | a gesture-bound credential exists (a per-session secret the page must hold) |
| RS-261 | `R-OG-8.7`'s `.gitignore` key-pattern limb is unsatisfiable as written, and `RS-149`'s second limb with it | spec_specialist + developer | the clause's Check is amended to a measurable predicate |
| RS-262 | POSIX mode limbs on the workspace (`BLK-POSIX-MODE`): the state root is on a 9p mount and reports no mode | itso | the state root moves to a file system that reports modes |
| RS-263 | Cross-OS liveness (`R-OG-16.4`) is proven in process only (`BLK-CROSS-OS`) | tester | a second OS writes `attempts.owner` against the same root |
| RS-264 | Three limbs of the rendered surface are not measured: painted pixels and painted contrast; focus-ring appearance in ten themes; the behaviour of the opened window (`BLK-WEB-RENDER`) | product_designer | a browser or headless renderer runs on the host, or a manual pass over `build/previews/<sha>` |
| RS-265 | Live provider CLIs and their versions are unverified, so which of `R-OG-17.1`'s forms works per provider is unrecorded (`BLK-PROVIDER-CLI`) | itso | a provider CLI is installed and its status command run once, recorded per provider |
| RS-266 | Ollama download progress is not measured (`BLK-OLLAMA-PULL`); the control's design is source-level and owed | developer | a model pull is driven against a live Ollama |
| RS-267 | Peer-uid is skipped on `socketpair` and on `nt`; the `nt` endpoint falls back to `<root>/service.sock` | itso | a real `AF_UNIX` socket exists on `nt`, or the `nt` surface is made to refuse |
| RS-268 | The typed request renders disabled with its reason; end-to-end creation is unproven | analyst | `create vibe "<request>"` is proven offline through the service |
| RS-269 | No vulnerability consultation is recorded for 3.14.10, and the committed record binds 3.14.7 | itso | three re-verdicts (P0, I3, I7) carry a consultation for the gate interpreter |
| RS-270 | Stale-endpoint unlink races a concurrent start; the liveness rule is measured, not proven atomic | developer | two starts on one root are driven concurrently and the loser creates no byte |
| RS-271 | The 3.11.16 gate is a census, never a verdict; its 21 failures and 17 runtime errors are unclassified until I7's table | tester | I7 writes the per-module table with a cause per row |
| RS-272 | A browser opens a window or a tab; `target`/`rel` is measured, the opened surface is not (`BLK-WEB-RENDER`) | product_designer | a manual pass over one preview opens the window and records what it got |
| RS-273 | The `state.sqlite3` handle and `worker_lock` stay on the 9p mount while only the socket moves (architect's advisory) | architect | an open+lock is measured on the mount, or the state root moves |
| RS-274 | The suite floor is asserted by an AST census of `def test_` (1726 at the pin) while the gate reports 1723 collected; the two readings differ by the tests the loader does not collect | tester | a runner-reported count is captured into a file the suite reads, so one number serves both |
| RS-275 | The ITSO verdict at the `S1-42`..`S1-46` blob is owed, not taken: the implement step records the gate's measurable checks only | itso | the review phase re-issues the verdict at this blob |
| RS-276 | `R-OG-16.1`'s one-command end-to-end limb, `16.2`'s mount limb and `16.3`'s five actions on a real socket are unmeasured on the gate interpreter: this host has no `AF_UNIX` (`BLK-AF-UNIX`, `RS-72`), so the page serves and its mutations answer `503` | tester | a host whose gate interpreter carries `AF_UNIX` runs `tests/test_web_runtime.py` and the five actions end to end |
| RS-277 | The POSIX halves of the endpoint scheme - the runtime directory, its `0700` mode, the digest name and the unlink of a stale endpoint - are measured on a POSIX interpreter only, and that interpreter is the census, never the verdict | tester | the gate interpreter runs on a host with a runtime root |
| RS-278 | The on-disk data paths of `PROVIDER_DATA_FILES` are provisional: no installed provider CLI was inspected, so a path this build names may be one a CLI does not write. The reading names the source that answered, so an absent file costs a fallback, never a false figure | itso | one provider CLI is installed and its data file inspected once, recorded per provider |
| RS-279 | The five refusal rows are retired and the scan is inverted; its plants prove the absence, not that a future clause's row would be refused again | tester | a clause is added to `REFUSAL_CLAUSES` and its row reappears, reddening the census |
| RS-280 | `tests/test_web_server.StartupTests.test_the_bind_plants_intercept_the_class_that_opens_the_socket` errored once under a discovery run that already carried another failure, and two subsequent full runs were clean; not reproduced in isolation | tester | a run reproduces it at a reviewed SHA with its command recorded (`L17`) |
| RS-281 | The transcript block's collapsed `<details>`, the plan's painted table and the append without a reload are measured at source and projection level only: the projection grows by one record, and the browser's rendering is `BLK-WEB-RENDER` | product_designer | a browser or headless renderer runs on the host, or a manual pass over one preview appends a record |

---

## 3a. What this attempt did not deliver

The plan's ten increments are listed in section 4 of
[the run's plan](../plans/run-0f551bf6afd1-plan.md). The attempt at `4d1a297`
delivered `P0` and `I1`; this attempt delivered `I2a`/`I2b` in one commit
(`RD-305`) and `I3` with its re-pin (`RD-313`); the rest stay owed, in the
operator's priority order, and each one is listed here so the next attempt starts
from a list rather than from a reading of the whole plan:

| Increment | What it owes | Why it is not delivered |
| --- | --- | --- |
| `I4a` | the storage and console operands of `R-OG-20.2`/`20.3`: `steps.agent`/`steps.model`, the attempt snapshot and the literal validation of `R-A-60` | not started |
| `I4b` | the page fields and the per-attempt display | not started |
| `I5` | `R-OG-20.1`/`20.4`: the launch surface, the five pickers and the reflow checks | not started |
| `I6` | `R-OG-18.1`-`18.3`: ten theme blocks and the per-block token parser | not started |
| `I7` | the release record and the third authority write, with re-pin #3 and ITSO verdict #3 | not started |

No release document (`docs/releases/v2.5.0.md`) is written by this attempt, so no
version-documentation input is handed to the documentalist: a release record
whose figures describe features this branch does not carry would be the defect
`L1` names. `CHANGELOG.md`, `docs/README.md` and the release note stay owed with
`I7`.

---

## 4. What this file does not decide

The `prod` answers to the questions above; the twelve typed-request, `nt`,
source-3, AAA-contrast, per-CLI model-selection and design-vocabulary items
belong to the next run's OD report, which the `spec_specialist` folds in under
the blob-pin procedure. No secret is recorded here, and none is committed.
