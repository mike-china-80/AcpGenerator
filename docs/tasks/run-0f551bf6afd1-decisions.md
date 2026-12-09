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

## 2b. This attempt's decisions

The attempt that closes `I1`'s four blocking defects and delivers `I4a`, `I4b`,
`I5`, `I6` and `I7`. Phase `dev`, branch `task/orchestrator-gui-v2.5.0`: every
row is the most prudent reversible option, and each carries the question `prod`
would have asked.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-319 | `ServiceThread.start()` blocks on a `ready` event the thread sets as the last act of binding, and `stop()` unlinks the endpoint **only** when that thread set `bound` | `RF-3` is a race the caller cannot lose: `error` was read on the line after `start()`, so a bind that had not run answered `None`. `RF-2` is an ownership fact: a console refused at the bind holds no endpoint and must delete none, or one root acquires two writers | — | `RS-282`, `RS-283` |
| RD-320 | `main()` stops and joins the page's service in a `finally` around `serve(server)`, and `serve()`'s own `finally` keeps doing it | `RF-1`: a caller that replaces `serve` - the start-up plants of `test_web_server.py`, an embedder - skipped the only stop path, and the live thread kept the root's store open. Two stop paths are harmless because `stop()` is idempotent | — | `RS-290` |
| RD-321 | `state.Heartbeat` is a daemon thread with its own `Store`, beating once at `start` and once per `HEARTBEAT_SECONDS`, wired around `execute_step` in `run_steps`; a failed beat is recorded in `error` and never raised | `RF-4`: `Store.heartbeat` had no production caller, so a live worker was declared dead after the grace. A second connection is what SQLite requires (one connection is not shared between threads) and a beat failure must not fail the step it watches | — | — |
| RD-322 | The per-step pair is `steps.agent`/`steps.model` **and** the per-attempt snapshot; one migration adds all four columns in one transaction; the attempt's copy is written by `_new_attempt` from the step row | `R-OG-20.3` asks for the pair to survive a resume or retry and for the page to say what produced each attempt. A join at read time would answer with a later choice for an earlier attempt; one migration keeps a half-migrated file refused with one sentence | — | — |
| RD-323 | `set_model`'s availability limb reads `backends.available_models(kind)`, which answers `None` (not measured) on this host; `None` refuses nothing, a measured list refuses a model it no longer carries, and an agent with no model seam refuses the model by name | `R-OG-20.4` forbids a silent substitution. Enumerating an installed agent's catalogue needs that CLI (`RS-265`), so the honest answer is "not measured" - the mechanism exists and its input is recorded as owed, rather than a fabricated list refusing every choice | Should the console enumerate each agent's catalogue, and with which command per agent? | `RS-293` |
| RD-324 | The launch surface is a page row reached by one `<a target="_blank" rel="noopener">`, carries **no** `<form>`, and posts through the existing `/api/flows` row only after the page's own confirmation dialog | the pinned CSP is `form-action 'none'` and `window.open(` is scanned; `RD-276`/`RD-282` fix the link and leave window-versus-tab to the browser. Reusing the confirmation keeps one gesture for every mutating action (`R-OG-8.1`) | — | `RS-272` |
| RD-325 | The theme picker is one `<select>` in the header of every page with eleven options, and the choice is written to `document.documentElement.dataset.theme` and `localStorage`; `:root` carries Light, one `prefers-color-scheme` block carries Dark for a reader who chose nothing, and ten `[data-theme]` blocks follow | `R-OG-18.1`/`18.2` want ten themes on every page, remembered, with the system as the default. `dataset` is the only hook that needs no inline style or script (`R-OG-18.3`), and the media block must precede the ten so a stored choice wins by order as well as by attribute | — | `RS-264` |
| RD-326 | The authority's third write and the pin are two commits: `9d3c7fb` writes `S1-48` and corrects "nine" to "seven", `c2c7476` re-pins `pins.py` alone; the ITSO verdict at the new blob is recorded **owed**, not taken | a commit cannot carry its own digest, and the implement step takes no role's verdict (`RD-297`). `RF-10` is a figure, so it is corrected where it is stated twice, with the regeneration command beside each statement | — | `RS-275` |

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

## 3b. Review of `c41d77c`: the increments delivered so far

Reviewed read-only at `c41d77c`, gate interpreter `.venv/Scripts/python.exe`
3.14.10, census interpreter `/usr/bin/python3` 3.11.16, `git status
--porcelain` empty before and after. Scope: `P0`, `I1`, `I2a`/`I2b`, `I3`.
`I4a`, `I4b`, `I5`, `I6` and `I7` are owed (§3a) and are **not** findings.

The tester and the ITSO reviewed independently in separate sessions; the two
deciding findings below were then re-reproduced by the reviewer rather than
taken on report (`L17`).

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-314 | `P0`, `I2a`/`I2b` and `I3` are recorded **accepted with reservations**; `I1` is **not accepted** | P0's pins and gates reproduce; I2's and I3's modules pass (228 tests over the eight suites this review re-ran); I1 carries three reproduced defects (RF-1…RF-3) and one unwired clause (RF-4) | — | RS-275, RS-282…RS-284 |
| RD-315 | The red full-gate reading is recorded as a **defect** (`RF-1`), not as an environment flake, because it was reduced to a minimal reproduction | The review ran `-m unittest discover -s tests` twice at `c41d77c`: both `Ran 1834 … FAILED (errors=1, skipped=4)`, the same row. `bridge.serve_in_thread(root).start()` with no `stop()`/`join()` fails the temp-dir cleanup 3 times in 6 with `PermissionError [WinError 32] … state.sqlite3`; the same trial with `stop()` or `join()` fails 0 in 6 | Is a red gate on the operator's own host acceptable for a landing whose note records `OK`? | RS-290 |
| RD-316 | The ITSO verdict is recorded as **issued and withheld** at blob `6020f2fd…eeed9` / 4674, `PINNED_COMMIT = e01112d` | `RS-275` had it owed; the review re-issued it. In `dev` a withheld verdict blocks nothing (`agents/team_lead.md` rule 10), but the three security findings it raises are defects of the delivered code (`RF-2`, `RF-3`) and of the amendment write (`RS-285`, `RS-286`), and defects do | — | RS-275 (answered), RS-282…RS-288 |
| RD-317 | The amendment items `S1-42`…`S1-47` are **not** repaired in this step; the four text findings go to the `spec_specialist` as reservations | This step is read-only over `spec/`, `old_spec/` and `agents/`; a write here would move the blob a third time inside the review and void the verdict it just issued | Shall `R-OG-10.6`'s bound be restated non-tautologically, or withdrawn? | RS-285, RS-286, RS-291 |
| RD-318 | The only file this step writes is this carrier | `AGENTS.md` "Re-pin procedure": no write under `spec/`, no re-pin, no verdict voided | — | — |

### Review findings

Blocking means a defect the implement step can fix (`L16`); each carries its
reproduction, so a later attempt closes it by re-running that command (`L17`).

| ID | Increment | Finding | Reproduction | Owner |
| --- | --- | --- | --- | --- |
| **RF-1** | `I1` | **Blocking.** A started `ServiceThread` that is never stopped or joined keeps the root's `state.sqlite3` locked, so the full gate is red at random. `build_server` starts the service and stops it only when `service.error is not None and bridge.family_available()` (`web/server.py:1642-1649`); on this host the family is absent, so no stop, no join. The row that reddens is `test_web_server.StartupTests.test_the_bind_plants_intercept_the_class_that_opens_the_socket`, which calls `server.main()` with `serve` patched, so `serve()`'s `finally` never runs | two full `discover` runs at `c41d77c`: `Ran 1834 … FAILED (errors=1, skipped=4)`; minimal: start-only fails 3/6, `stop()` 0/6, `join()` 0/6 | developer |
| **RF-2** | `I1` | **Blocking.** `ServiceThread.stop()` unlinks the endpoint unconditionally (`bridge.py:1378`), so a console **refused** at the bind deletes the incumbent's socket; a third console then binds a second writer on one root — `R-A-43`'s "no second copy" is lost. Reached from `build_server`'s refused-bind path and from `serve()`'s `finally` | POSIX 3.11.16, seeded root: A binds → B refused (`…already holds its endpoint.`) → `stop(B)` → `endpoint exists: False`, A still listening → C **binds** (`C alive: True`). `bridge.py:1365-1381` | developer + tester |
| **RF-3** | `I1` | **Blocking.** The failed-bind guarantee races the thread it detects: `service.start()` then `if service.error is not None` with no join, so a page can be returned while the refusal is still being recorded — the opposite of `RD-288`'s "stops and joins before one `Error: ` line" | same transcript: `build_server` returned a page, `service.error` set a moment later | developer |
| **RF-4** | `I1` | **Blocking.** `R-OG-16.4` is unwired: `Store.heartbeat()` (`state.py:784`) has **no production caller**; the stamp is written once at `next_attempt` (`state.py:779`), so after `HEARTBEAT_GRACE_SECONDS` (180 s) `recover()` and `stop()` finish a worker that is still alive — the outcome the clause forbids | `grep -rn "\.heartbeat(" --include=*.py . \| grep -v ^./tests/` → empty; `HEARTBEAT_SECONDS` read nowhere in `orchestration/` | developer |
| **RF-5** | carrier | **Blocking.** The note's pin table records the **v2.4.0** blob as `New pin` and has no row for the `S1-47` write or its re-pin: `\| New pin \| c0f48f4 \| 7e5988f4…f94c \| 4554 \|` (`docs/tasks/orchestrator-gui-v2.5.0.md:23`). The plan's §5 sentence is absent | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` → `6020f2fd…eeed9`; `wc -l` → 4674; `pins.PINNED_COMMIT` → `e01112d`; re-pin commit `6541d59` touches `pins.py` alone | note owner |
| **RF-6** | carrier | **Blocking.** The `P0`+`I1` gate row claims the **pre-landing** count: `Ran 1723 ... OK` (note line 57). The tree at `4d1a297` carries 1752 test methods by the floor's own AST scan (a raw `def test_` grep reads 1757), and 1723 is the pre-landing baseline at `762b96e`, so the row cannot be the post-landing reading | `git archive 4d1a297 tests \| tar -x -C <tmp>` then the floor's `scan_test_methods` → 1752; `tests/test_v250_floor.py` records 1734 after the P0 commit `45e3910` | note owner |
| **RF-7** | `I3` | **Blocking (coverage).** `R-OG-19.2`'s "no line of another step is present" has no fixture and no assertion: every transcript test writes one step only, so a step page that resolves another step's transcript stays green | `grep -n "another step\|second step\|isolation" tests/test_web_transcript.py` → empty; forcing the resolved step to `plan` reddens on an unrelated sentence, not on leakage | tester |
| **RF-8** | carrier | **Blocking (false figure).** `RS-274` and `tests/test_v250_floor.py:14` explain a "1726 vs 1723" gap by "the tests the loader does not collect". The module's own scan reads **1723** at `762b96e` and **1834** at HEAD — the same numbers the runner reports. No gap and no exclusion exist | `scan_test_methods(tests)` on `762b96e` → 1723; at HEAD → 1834 | tester |
| RF-9 | `I2b` | `server.service_state()` cannot be made to fail: forcing `return SERVICE_AVAILABLE, ""` leaves all 1834 green, so the branch that decides `R-OG-13.5`'s disabled-with-reason is the one delivered guard with no control | mutation in a copy: `test_web_usage` 45 OK, `test_web_pages` 30 OK, full `discover` green apart from the copy's own git-dependent rows | tester |
| RF-10 | `P0` text | `S1-47` says "the web surface adds **nine** modules" while its own list carries **seven** under `orchestration/web/` (24 total, 17 outside). "Nine" regenerates only if the two assets are counted, which are not modules | `grep -c "^orchestration/web/" old_spec/acpgen_and_monitor.spec` → 7; `grep -c "^orchestration/"` → 24 | spec_specialist |
| RF-11 | `I2a`/`I3` | Eight limbs the plan names have no red-capable control: the five key-absence surfaces omit the sidecar (`<root>/usage/*.json`, `<root>/ollama/models.json`); "reads no proxy variable"; "a raising restorer keeps its named refusal"; P0's Part-D text plant ("Refused in this build" is referenced by no test); `threading` is not scanned while `signal` is; two tautologies (`tests/test_web_providers.py:277-280`, `tests/test_web_runtime.py:87-91`); the gate timing is one sample with no band (180.5 s recorded, 196.0 s measured); the served `data-count-for` slot of `R-OG-12.6` is unasserted | each line named in the tester's §4 (N2–N13) | tester |

### What reproduced as claimed

`Ran 1834 … OK (skipped=4)` on the gate interpreter — four full runs at `c41d77c`: two red for this reviewer, both on `RF-1` alone, and two clean (the tester's `Ran 1834 … OK (skipped=4)`, 196.0 s, and the ITSO's identical reading); `Ran 1802` at `2093c85` and 1834 at `e01112d` by the floor's scan; `tests/test_web_runtime.py` 19 (`skipped=3`), `test_web_usage.py` 45 (`skipped=1`), `test_web_transcript.py` 32, `test_carrier_figures.py` 11, `test_spec_blob_pin.py` 23, `test_spec_authority.py` 6, `test_orchestration_module_manifest.py` 7, `test_design_checklist.py` 47, `test_spec_truthup.py` 44, `test_static_scans.py` 16, `test_release_docs.py` 21; `DECLARED_COUNT = 24` = the 24 module lines = the 24 `.py` files on disk; `FLOOR = contracts.SUITE_FLOOR = 1834`, and a copy with one `def test_` removed reddens it (`1833 not greater than or equal to 1834`); `pins.verdict()` = `pinned`; every pin commit touches `orchestration/pins.py` alone (`7a30598`, `6541d59`); `git status --porcelain -- agents/` empty; no test file deleted and no per-module count lowered (1723 → 1834, `test_web_providers` 29 → 30).

### Reservations opened by this review

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-282 | A closing console unlinks the endpoint it did not bind, and a third console then binds a second writer on one root (`RF-2`) | developer + tester | a test drives A → B refused → `stop(B)`, asserts A's endpoint survives **and** a third bind is refused |
| RS-283 | The failed-bind "stop and join before one `Error: ` line" guarantee races the thread it detects (`RF-3`) | developer | `build_server` observes the bind outcome deterministically and the plant reddens on a reversal |
| RS-284 | On `nt` the endpoint sits inside the workspace with no measured mode and `peer_refusal` fails open (`RS-267` understated) | itso + architect | a real `AF_UNIX` peer on `nt` runs the endpoint and peer tests, or the `nt` surface refuses mutations |
| RS-285 | `R-A-43`'s single-use-authorisation limb and `R-A-44`'s gesture contradict each other; five of six mutating rows spend no token | spec_specialist + itso | the two clauses agree at the next blob and the `nt` gap is named where the gesture is permitted |
| RS-286 | `R-OG-10.6`'s bound became self-referential while `spec/orchestrator_gui.md` still closes the set at `R-OG-8.1`; the promised duplicate-guard test `test_no_og_clause_is_stated_in_two_files` does not exist | spec_specialist + tester | the test exists and reddens on a planted duplicate, or the two texts are reconciled |
| RS-287 | `R-OG-9.1`'s "exactly three environment names" is contradicted by `HOME` read in `orchestration/bridge.py:913`, invisible to the scan whose subject is `orchestration/web/` | spec_specialist + itso | the clause admits the fourth name (or the read goes) **and** the scan's subject covers `bridge.py` |
| RS-288 | No `audit` row for the three new action classes, including the destructive `model`/`uninstall` | developer + spec_specialist | a clause requires one row per mutating action and a test asserts it for all six |
| RS-289 | No direct access to NVD/OSV/GHSA/KEV/EPSS from the review environment; the consultation reached the reviewer through indexed results only, and no EPSS figure is claimed | itso | the feeds are consulted at the exact commit and source, timestamp and sha are recorded |
| RS-290 | The gate is not reliably green on the operator's own host (`RF-1`): two of two full runs reddened, and the note records `OK` | tester | three consecutive clean full runs at one reviewed SHA, recorded with their commands |
| RS-291 | `S1-47`'s "nine modules" does not regenerate from the list it describes (`RF-10`) | spec_specialist | `grep -c "^orchestration/web/"` equals the figure the clause states |
| RS-292 | Three dependency-intelligence items are outstanding: `pip` 26.2.1 is pinned inside a CVE's affected range (mitigated by hash pinning and by the interpreter), the compromised-intermediate mitigation is vendor-stated and not reproduced here, and `3.14.11` superseded the pinned interpreter one day before this review | developer | the lock is regenerated above `pip 26.2.2` and the interpreter reviewed |

The ITSO's proposed rule text (`R-A-61` endpoint ownership, `R-A-62` peer
identity as a precondition, `R-A-63` one audit row per mutation) is handed to
the `spec_specialist` through the next run's OD report; it is **not** in force
and no code may cite it before an `S1-48` mints it.

## 3c. What this attempt delivered and what it leaves

| Increment | State after this attempt |
| --- | --- |
| `P0`, `I2a`/`I2b`, `I3` | delivered before it and accepted with reservations at `RD-314` |
| `I1` | **repaired and closed**: the four blocking defects (`RF-1`…`RF-4`) are fixed with their plants, and each reproduction re-run is recorded in the task note (`L17`) |
| `I4a`, `I4b` | delivered: `R-OG-20.2`/`20.3`'s storage, console operands, per-attempt snapshot and page display |
| `I5` | delivered: `R-OG-20.1`/`20.4`'s launch surface, five pickers, reflow and focus at source |
| `I6` | delivered: `R-OG-18.1`…`18.3`'s ten themes, per-block contrast and the remembered choice |
| `I7` | delivered: `S1-48`, the re-pin, `docs/releases/v2.5.0.md`, `CHANGELOG.md`, this run's task note and the design corpus |

The carrier findings `RF-5`, `RF-6`, `RF-8` and `RF-10` are closed in the note
and in the authority; `RF-7`, `RF-9` and `RF-11` are closed by
`tests/test_web_limbs.py` and the two re-aimed rows of `tests/test_web_pages.py`
and `tests/test_web_usage.py`.

Reservations this attempt opens, in the same form as the table below:

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-293 | Each agent's model catalogue is unmeasured, so the launch form's model fields render disabled with their reason and `available_models` answers `None` | itso | one agent's catalogue is enumerated once and recorded per agent |
| RS-294 | The launch surface's confirmed gesture, its follow-the-run behaviour and the theme picker's painted result are measured at source and projection level only | product_designer | a browser or headless renderer runs on the host, or a manual pass over `build/previews/<sha>` |
| RS-295 | `--choice`/`--agent`/`--model` are exercised at the store and argv level; no live agent run received a model through them | developer | one real agent run is driven with a `--model`, recorded with its CLI version |

---

## 3d. Review of `fa9c445`: the increments delivered so far

Reviewed read-only at `fa9c445b9dcf139ac07323f6605be50d9e970072`, gate interpreter
`.venv/Scripts/python.exe` 3.14.10, `git status --porcelain` empty before and
after. Scope: the `I1` repair, `I4a`, `I4b`, `I5`, `I6`, `I7` and the carrier
findings `RF-5`…`RF-11` of §3b. The plan's remaining increments are owed and are
**not** findings; the review judges what is delivered.

The tester and the ITSO reviewed independently in separate sessions; every
deciding finding below was then re-reproduced by the reviewer rather than taken
on report (`L17`), and the two contributors' new reservation numbers collided
(both opened at `RS-296`) — this carrier is the single namespace (`RD-332`).

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-327 | `I1` is **repaired and accepted**: `RF-1`…`RF-4` are closed | each defect's own reproduction was re-run at `fa9c445` and each claimed plant reddens: `RF-1` start-only fails 0 in 12 where `c41d77c` failed 3 in 6; `RF-2`'s three-console transcript runs and passes on a real `AF_UNIX` socket (`/usr/bin/python3` 3.11.16) and the bound gate's removal reddens it; `RF-3`'s `ready` removal reddens `test_start_answers_with_the_bind_outcome_settled`; `RF-4`'s scan answers a production caller and disabling the block reddens two rows. Three consecutive clean full gates at this one SHA (199.3 s, 190.2 s, 195.9 s) close `RS-290` | — | — |
| RD-328 | `P0`, `I2a`/`I2b`, `I3` stay **accepted with reservations** at `RD-314` | a later step does not re-fail a result accepted in `dev`; nothing in this delta changes their evidence | — | RS-275 |
| RD-329 | `I4a`, `I5` and `I6` are **accepted with reservations**; `I4b` is **not accepted** on `RF-14` | `test_orchestration_choices` 21, `test_web_launch` 17, `test_web_themes` 12 and `test_web_choices` 7 run green with their plants, and the store, argv and CSS seams are as `R-A-60`/`R-OG-20.2`/`18.1` state; the run page's step table ships one column with no header | — | RS-308, RS-310 |
| RD-330 | `I7` is **not accepted**: the release record's own verification table and the note's census sentence do not regenerate, and one figure the run itself minted is stale | `RF-12`, `RF-15` and `RF-16` are measured facts about documents this run wrote; a figure that cannot regenerate is the `L1`/`RF-8`/`RF-10` class the plan raised a floor against | — | RS-301, RS-309, RS-311, RS-312 |
| RD-331 | The ITSO verdict at the `S1-48` blob is **issued and withheld**, binding `fa9c445` / `2d27b805…f192` / 4702 | `RS-275` is answered: the verdict owed by `RD-297` now exists. It is withheld for one **Critical** (`RS-296`) and one **High** (`RS-297`) that are unmeasured on this host. In `dev` a withheld verdict blocks nothing (`agents/team_lead.md` rule 10, `agents/itso.md` §3), and it is **not** by itself a review failure: the findings above are | — | RS-296…RS-307 |
| RD-332 | The two contributors' new reservations are renumbered into one namespace: the tester's four become `RS-308`…`RS-311`, the ITSO's keep `RS-296`…`RS-307`, and `RS-312` is the reviewer's own | two independent sessions opened `RS-296` for different findings, and a carrier with two rows for one id cannot be reopened by measurement | — | — |
| RD-333 | This step writes **this carrier alone**; no `spec/`, `old_spec/` or `agents/` byte is written | `RD-317`'s precedent: a write here would move the authority blob a fourth time inside the run and void the verdict the step just issued; the two text findings (`RF-16`, `RF-17`) go to the `spec_specialist` with their regeneration commands | — | RS-301, RS-312 |
| RD-334 | The next attempt closes the five blocking findings by re-running the reproductions below; nothing else in the delivered increments requires rework | `L16`/`L17`: a defect the implement step can fix still fails review, and a finding closes only by re-running its original reproduction at the reviewed SHA | — | — |

### Review findings

Blocking means a defect the implement step can fix (`L16`); each carries its
reproduction, so a later attempt closes it by running that command (`L17`).

| ID | Increment | Finding | Reproduction | Owner | Blocking |
| --- | --- | --- | --- | --- | --- |
| **RF-12** | `I7` | **Blocking.** `docs/releases/v2.5.0.md:83` claims ``test_spec_truthup`` **45** and ``test_carrier_figures`` **12**; the tree runs **44** and **11**, and no row of `tests/test_carrier_figures.py` regenerates either figure, so the release record cannot redden on its own table | `.venv/Scripts/python.exe -m unittest tests.test_spec_truthup tests.test_carrier_figures` → `Ran 44` and `Ran 11`; `grep -c "def test_" tests/test_carrier_figures.py` → 11 | note owner + documentalist | yes |
| **RF-13** | `I1` carrier | **Blocking.** The note's `RF-1` row (`docs/tasks/orchestrator-gui-v2.5.0.md:72`) records `Ran 55` for the command beside it; the command runs **69** (23 + 46) and has since `c41d77c` | `.venv/Scripts/python.exe -m unittest tests.test_web_runtime tests.test_web_server` → `Ran 69 … OK (skipped=4)` | note owner | yes |
| **RF-14** | `I4b` | **Blocking.** The run page's step table emits five `<th scope="col">` (`orchestration/web/server.py:549-551`) and six `<td>` per row (`step_rows`): the `data-choice-for` column `I4b` added has no header, so the pair is served in an unlabelled cell | `render_run_page` over a seeded run: five header cells, six body cells on the first row; `grep -n 'th scope="col"' orchestration/web/server.py` → 549-551 | developer | yes |
| **RF-15** | `I7` | **Blocking (missing evidence).** The note contradicts itself and neither statement is delivered: line 110 says "the 3.11.16 census with its per-module table (below)", line 120 says "the per-module cause table remains owed", and no table exists. `RS-271`'s reopen condition is unmet while `I7` is declared delivered | `grep -n "per-module" docs/tasks/orchestrator-gui-v2.5.0.md` → 110, 120 only; no census table in the note | note owner + tester | yes |
| **RF-16** | `I7` | **Blocking.** The request document and its mirror still state the amendment set the run has outgrown: "The authority's amendment set is `S1-42` to `S1-46`" (`spec/orchestrator_gui.md:123`, `spec/orchestrator_gui.fr.md:134`), where the run wrote `S1-47` and `S1-48` and `tests/support/contracts.py:82` declares `LAST_S1_ITEM = 48` | `grep -n "S1-42. to .S1-46" spec/orchestrator_gui.md spec/orchestrator_gui.fr.md` → both files; `grep -n LAST_S1_ITEM tests/support/contracts.py` → 48 | spec_specialist + documentalist | yes |
| RF-17 | `I7` authority text | `S1-48` names two regeneration commands; the second, ``grep -c '^orchestration/web/*.py'``, reads **0** against the committed list (``'^orchestration/web/.*\.py'`` reads 7). The figure is right, its command is not | `git show HEAD:old_spec/acpgen_and_monitor.spec > /tmp/a.spec; grep -c '^orchestration/web/*.py' /tmp/a.spec` → 0; `…'^orchestration/web/.*\.py'` → 7 | spec_specialist | no (needs the next blob) |
| RF-18 | `I1` carrier | The note (line 75) says the `RF-4` scan "now answers `state.py` and `__main__.py`"; the re-run answers `orchestration/state.py:1279` only, because the production caller is `with Heartbeat(...)`, not a `.heartbeat(` call | `grep -rn "\.heartbeat(" --include=*.py . \| grep -v "^./tests/"` → one line | note owner | no |
| RF-19 | `I5` coverage | No test binds `<label for>` to a control `id`: re-pointing `for="apply-to-all"` at a non-existent id leaves `test_web_launch` green at 17 | mutation in a copy: `for="apply-to-all"` → `for="apply-to-all-x"`; `test_web_launch` still 17 OK | tester | no |

### What reproduced as claimed

`Ran 1918 … OK (skipped=6)`, exit 0, three consecutive full runs at `fa9c445`
(199.3 s, 190.2 s, 195.9 s) — `RF-1`'s red does not return and `RS-290` closes;
the AST census reads 1918 = `FLOOR` = the runner's `Ran` (`RF-8` closed); a copy
with one `def test_` deleted reddens the floor (`1917 not greater than or equal
to 1918`); `test_web_runtime` 23 (`4` skips), `test_web_launch` 17,
`test_web_themes` 12, `test_web_choices` 7, `test_orchestration_choices` 21,
`test_orchestration_heartbeat` 5, `test_web_limbs` 14 (`1` skip),
`test_web_transcript` 32, `test_web_usage` 45 (`1` skip), `test_spec_blob_pin`
23, `test_spec_authority` 6, `test_static_scans` 16 (under `discover`),
`test_release_docs` 21, `test_v250_floor` 3; the four authority pins regenerate
(`7e5988f4…`/4554, `e3c5db54…`/4662, `6020f2fd…`/4674, `2d27b805…f192`/4702),
`pins.verdict()` = `pinned`, `PINNED_COMMIT = 9d3c7fb`, and each pin commit
touches `orchestration/pins.py` alone (`7a30598`, `6541d59`, `c2c7476`);
`grep -c '^orchestration/web/'` = 7 and `grep -c '^orchestration/'` = 24, so
`RF-10` is closed; `RF-5`, `RF-6`, `RF-7`, `RF-9`, `RF-11` close on the note's
new rows and on `tests/test_web_limbs.py` with their plants; no test file is
deleted and no per-module count lowered between `c41d77c` and `fa9c445`
(1834 → 1918 test methods).

### Reservations opened or changed by this review

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-296 | `pip==26.2.1` sits inside `CVE-2026-133949`'s affected range (`lessThan 26.2.2`, CVSS 9.3, EPSS 0.0058); hash pinning and the interpreter mitigate but do not cover `pip install -e .` | developer | the lock is regenerated at `pip ≥ 26.2.2` and the gate re-run at the new lock |
| RS-297 | On `nt` the endpoint sits inside the workspace with no measured mode and `peer_refusal` fails open, so any local account can issue the confirmed mutations | developer + architect | a real `AF_UNIX` peer on `nt` runs the endpoint and peer rows, or the `nt` surface refuses mutations (`RS-284` restated) |
| RS-298 | Five of the six mutating classes write no `audit` row; `bridge.py:602` is the only `store.audit(` call | developer + spec_specialist | `R-A-63` is in force and a test asserts one row for all six (`RS-288`) |
| RS-299 | One `confirm: true` covers a weights delete, a registry download and a provider CLI spawn; the gesture is not a credential | architect + spec_specialist | the service token is required for destructive verbs, or the acceptance is recorded (`RS-260`) |
| RS-300 | `endpoint_is_live` probes a socket that may be bound but not yet listening, and `start()` ignores `ready.wait()`'s result, so a slow bind leaves `error=None, bound=False` | developer | the endpoint is published atomically, or a plant reddens on the reversal (`RS-270`) |
| RS-301 | `S1-48`'s second regeneration command reads 0 where the figure is 7 (`RF-17`) | spec_specialist | both commands named in the clause reproduce 7 and 24 at the next blob (`RS-291`) |
| RS-302 | `R-OG-8.1` is stated twice with different content (three action classes in the blob, six in the request) and the blob carries `R-OG-18`/`R-OG-20` by reference only | spec_specialist + tester | one text, and the ids present or the claim removed (`RS-286`) |
| RS-303 | A model name reaches the sidecar key and the Ollama payload with only a non-empty check (`bridge.py:1194-1203`); no traversal reproduced | developer | `state.validate_choice` is applied at the model action |
| RS-304 | The sidecar key scan asserts absence of strings it never planted and then skips on `BLK-POSIX-MODE` | tester | a key is planted in the payload before the write, and the mode limb is its own row |
| RS-305 | The run plan is read through `_safe_component` but a symlink is followed; unreproducible here (symlink creation refused) | developer | resolved containment as in `transcripts.transcript_path`, measured on a POSIX host |
| RS-306 | `tests/test_web_security.py:385-399` states the inverse of `R-OG-8.3` ("redaction happens at read, not at write") while the writer masks at write | tester | the row is reworded to the read-side legacy case |
| RS-307 | `RS-289` is narrowed and `RS-292`'s interpreter limb closed: NVD, OSV record, EPSS and PSF were consulted directly with timestamps, the GitHub Advisories API, the KEV JSON feed, the 3.14.11 changelog and OSV package queries were unreachable, and `3.14.10` is a security release not superseded by a later one | itso | the four unreachable feeds are fetched and timestamped at one commit |
| RS-308 | The run page's step table ships an unlabelled column (`RF-14`) | developer + tester | a test asserts header/cell parity per row and reddens when the choice cell loses its header |
| RS-309 | No row regenerates the release record's verification table, so two false figures shipped green (`RF-12`) | tester + documentalist | a carrier row parses `docs/releases/v2.5.0.md`'s table and reddens on a changed digit |
| RS-310 | `<label for>` → control-`id` binding is unguarded (`RF-19`) | tester | a scan resolves every `for="…"` to an `id`, with its plant |
| RS-311 | `RS-271`'s per-module 3.11.16 census table is still owed after `I7` declared delivered (`RF-15`) | note owner + tester | the table exists, one row per module with its cause and its `BLK-*`/`RS-` id |
| RS-312 | The request document and its mirror name `S1-42`…`S1-46` as the amendment set (`RF-16`) | spec_specialist + documentalist | both rows name the run's last write, `S1-48` |

Answered and closed by this review: `RS-275` (verdict issued at the `S1-48`
blob), `RS-282` and `RS-283` (plants red), `RS-290` (three consecutive clean
gates at one SHA), `RS-279` (the inverted refusal scan and its plants),
`RS-289` (narrowed to four feeds, recorded) and `RS-292`'s interpreter limb.

---

## 3e. This attempt's decisions: closing the five blocking findings

Phase `dev`, so every row below is the most prudent reversible option and no
question was put to the operator (`agents/team_lead.md` rule 10). Each closure is
a re-run of the reproduction the review recorded, at this attempt's commit (`L17`),
and each is reproduced in the task note's own table.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-335 | `RF-14` is closed in the code: the run page's step table ships a sixth `<th scope="col">Agent and model</th>` and the empty-state row spans six, with `TableParityTests` asserting header/cell parity on every served table and reddening when that one header is struck | a page that answers "who produced this attempt" in an unlabelled column states the pair where a reader cannot find it; the row is the `L11` closed-set discipline applied to a header set | — | RS-308 closed |
| RD-336 | `RF-19` is closed in the same commit: `LabelBindingTests` resolves every `<label for>` on every served document to an `id` the page carries, with the re-pointed-`for` plant | it is the same class of unlabelled/unbound control, it costs one scan, and the implement step can fix it (`L16`) | — | RS-310 closed |
| RD-337 | `RF-12` is closed by shipping the measured figures (**44** and **16**, not 45 and 12) and by adding `ReleaseDocumentFigureTests`, which parses `docs/releases/v2.5.0.md`'s verification table, collects every module it names and compares the count | a figure with no command is the `L1` class; the expected value is now the runner's own collection, never a number read from the document | — | RS-309 closed |
| RD-338 | `RF-13` and `RF-18` are closed by re-measuring both readings: `Ran 69`, `OK (skipped=4)` for the runtime and server modules, and one production `.heartbeat(` line at `orchestration/state.py:1279` with its `with Heartbeat(...)` caller at `orchestration/__main__.py:562` | both rows state a figure their own command contradicts, which is the defect the carrier exists to prevent | — | — |
| RD-339 | `RF-15` is closed by the note's per-module 3.11.16 census: one row per module, each with its reading, its cause and its `BLK-`/`RS-` id, measured module by module at this commit | a discover-level number answers one figure for two causes (22 import failures, 25 runtime failures); `RS-271`'s reopen condition asks for the table | — | `RS-271` narrowed to `RS-313` |
| RD-340 | `RF-16` is closed by naming the run's own amendment set, `S1-42` to `S1-48` in three writes, in `spec/orchestrator_gui.md:123` and `spec/orchestrator_gui.fr.md:134`, with a carrier row holding both to `contracts.LAST_S1_ITEM` | the request document is the scope of the run and must not name a set the tree has outgrown; this is a working-spec row, **not** the authority, so no pin moves | — | RS-312 closed |
| RD-341 | `RF-17` stays open: `S1-48`'s second regeneration command remains `grep -c '^orchestration/web/*.py'`, which reads 0 where the figure is 7 | correcting it is a fourth authority write inside this run; that voids the ITSO verdict issued at the third blob and no verdict can be re-issued before the review phase, so fixing it would leave the release worse than leaving it recorded. The review classified it **not blocking** | (next run) correct the pattern in the authority, or drop the command and keep the figure | RS-301 open |
| RD-342 | The note and the release document state the ITSO verdict as **issued and withheld** at the `S1-48` blob (`RD-331`), not "owed", and the suite floor rises from 1918 to the measured **1930** in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s own literal | two documents claimed a verdict that exists, and a floor left at 1918 would let this run's twelve new tests be deleted silently (`L11`) | — | — |
| RD-343 | This attempt writes no byte of `old_spec/acpgen_and_monitor.spec`: the blob is `2d27b805…f192` / 4702 on disk and at `3197e76`, `pins.verdict()` reads `pinned`, and the spec gate is green at that blob | `RD-333`'s precedent: a fourth write voids the verdict the previous review issued; the one `spec/` write here is the request document's version row, which no pin covers | — | RS-301 |

Reservations this attempt opens or changes:

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-313 | The `503` refusal rows of `tests/test_web_security.py` assume a host whose service cannot bind: on 3.11.16 the endpoint binds and the same rows read `200`/`400`/`409`, so three subtests and two neighbours fail there | tester | the rows pass on an interpreter where the service binds, or they skip with `BLK-AF-UNIX` named (the `RS-276` limb restated for the test set) |
| RS-271 | narrowed: the per-module census table now exists in the note; what remains open is that the census is taken module by module because a discover-level number cannot separate the 22 import failures from the 25 runtime failures | tester | a discover-level reading with a per-module cause map at one commit |
| RS-308, RS-309, RS-310, RS-311, RS-312 | closed by this attempt: header/cell parity, the release-table carrier row, the label-binding scan, the census table and the request document's amendment set | — | each reopens on a changed digit, a struck header, a re-pointed `for`, a missing census row or a stale version row |
| RS-301 | still open (`RF-17`): `S1-48`'s second regeneration command reads 0 where the figure is 7 | spec_specialist | both commands named in the clause reproduce 7 and 24 at the next blob |

---

## 3f. Review of `95f8137`: five findings closed, two new ones

Reviewed read-only at `95f8137` on `task/orchestrator-gui-v2.5.0`, gate
interpreter `.venv/Scripts/python.exe` 3.14.10, census `/usr/bin/python3`
3.11.16, `git status --porcelain` empty before and after, no `spec/`,
`old_spec/`, `agents/` byte written. Scope: the closures of `RF-12`…`RF-19` and
the delta `fa9c445..95f8137`. All ten increments are delivered, so none of them
is still to come and every one is judged here.

The tester and the ITSO reviewed independently in separate sessions. Every
deciding finding below was re-reproduced by the reviewer rather than taken on
report (`L17`), and the two contributors' new reservation numbers collided a
second time (both opened at `RS-314`) — this carrier is the single namespace
(`RD-332`).

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-344 | `RF-12`, `RF-13`, `RF-14`, `RF-15`, `RF-16`, `RF-18` and `RF-19` are **closed**, each by re-running its own reproduction and each with a plant that reddens | `RF-12`: `test_spec_truthup`+`test_carrier_figures` `Ran 60 … OK` (44 + 16), and the release table's `44` → `45` reddens two rows; `RF-14`: header struck from `server.py` in a copy reddens four `TableParityTests` rows; `RF-19`: `for="apply-to-all"` → `-x` reddens two `LabelBindingTests` rows; `RF-15`: 70 census rows = the 70 modules on disk, and six sampled rows reproduce on 3.11.16; `RF-13`/`RF-18`: `Ran 69 … OK (skipped=4)` and the one production `.heartbeat(` line; `RF-16`: both version rows read `S1-42` to `S1-48` in three writes | — | RS-308…RS-312, RS-324 |
| RD-345 | `I2a` is **not accepted** (`RF-21`) and `I7` is **not accepted** (`RF-20`); `P0`, `I1`, `I2b`, `I3`, `I4a`, `I4b`, `I5` and `I6` are **accepted with reservations** | two defects the implement step can fix in this branch remain, and one carried decision row states as done what is not done. Nothing else in the delivered increments requires rework: the gate is green at `Ran 1930 … OK (skipped=6)`, the floor is asserted and red-capable, the census table is true, and the pins regenerate | — | RS-314…RS-329 |
| RD-346 | `RF-17` stays **open as `RS-301`** and is **not blocking** | `S1-48`'s second command reads `0` where the figure is `7` (`'^orchestration/web/.*\.py'` reads 7, `'^orchestration/'` reads 24); correcting it is a fourth authority write inside the run and voids the verdict at the current blob (`RD-341`) | — | RS-301 |
| RD-347 | The ITSO verdict is **restated, not re-issued**, at `95f8137`: it remains **issued and withheld**, binding `2d27b805…f192` / 4702, and no limb it rests on changed | the delta touches twelve files and one production line (`server.py` `2/+2−`, two HTML literals); `bridge.py`, `state.py`, `backends.py`, `__main__.py`, `gate.py`, `views_json.py` and every security test module are byte-identical to `fa9c445`; the blob is byte-identical at `9d3c7fb`, `c2c7476`, `fa9c445` and here, so `RD-331` stands. `SF-1`…`SF-4` are recorded as reservations, not as review failures: `SF-1`/`SF-4` are the withheld `High` (`RS-297`) and `RS-298` restated, `SF-3` is `RS-304`, and `SF-2`'s redirect limb is unsatisfiable as worded, so its correction needs the next blob | — | RS-296, RS-297, RS-298, RS-304, RS-328, RS-329 |
| RD-348 | The delta is a **carrier and test delta**: twelve files, `+561/−40`, no file added, **no test file deleted, no per-module count lowered**, and the floor rose `1918 → 1930` with the twelve `def test_` methods it adds | `L12`: a guard weakened in the commit that makes it pass would be a finding, and `git diff fa9c445 95f8137 -- tests/` shows the only removed lines are the two floor literals, raised | — | RS-327 |
| RD-349 | This step writes **this carrier alone**; the two blocking findings go back to implement with their reproductions, and the note-owner contributions are handed over in the step's own message | `RD-318`/`RD-333`'s precedent: a write here would move the authority blob a fourth time inside the run. `RF-20` needs one carrier row and `RF-21` one line, so neither closure runs into `RS-301`'s obstacle | — | — |
| RD-350 | The gate's timing figure is recorded as a **sample, not a bound**: three full `discover` runs at this one SHA read 202.2 s (reviewer), 203.5 s (tester) and 199.1 s (ITSO), all green, and they ran concurrently, so they do not measure a quiet tree | `L6`: a timing claim states bound, samples, range and margin; the note's `183.1 s` is a sample from a quieter host state and the release table quotes it as one | — | RS-325 |

### Review findings

Blocking means a defect the implement step can fix (`L16`); each carries the
command that reproduces it, so a later attempt closes it by running that command
(`L17`).

| ID | Increment | Finding | Reproduction | Owner | Blocking |
| --- | --- | --- | --- | --- | --- |
| **RF-20** | `I7` authority `S1-48` | **Blocking.** `S1-48` states that "`tests/test_carrier_figures.py` re-reads the pair" (`old_spec/acpgen_and_monitor.spec:4129`) — the `7` web modules beside the `24` of §4's list. No row of that file reads either figure, and no other test reads the `7`; only the `24` is guarded (`DECLARED_COUNT`, `test_orchestration_module_manifest`). A promised red-capable control that does not exist is the `L3`/`L8` class, and the fix is a test row — **no authority write**, so it does not meet `RS-301`'s obstacle | `grep -n "orchestration/web" tests/test_carrier_figures.py` → no match; `sed -n '4129p' /tmp/spec95.spec` → the sentence; `grep -rn "orchestration/web" tests/*.py` → the module-manifest and static-scan rows, none counting 7 | tester | yes |
| **RF-21** | `I2a` | **Blocking.** The plan's `I2a` acceptance check names one line — "probe env **set-equal** to `bridge.LAUNCH_ENV_KEYS` (`test_web_service.py:1103` raised from `⊆`)" — and `RD-295` records it as raised from `⊆`; at `95f8137` line 1103 still reads `assertTrue(set(stub.kwargs["env"]) <= set(bridge.LAUNCH_ENV_KEYS))`. The equality was added in a different module (`tests/test_web_usage.py:181`) for the probe, so the launched child's environment can silently **drop** an allowlisted name and every row stays green | `sed -n '1103p' tests/test_web_service.py`; plant in a copy: `bridge._environment()` returns `… and name != "PATH"` → `test_web_usage.test_the_probe_environment_is_set_equal_to_the_allowlist` reddens, `test_web_service`'s launch row stays `OK` | tester (one line) | yes |
| RF-17 | `I7` authority text | Unchanged: `S1-48`'s second regeneration command reads `0` where the figure is `7` (`RD-346`) | `grep -c '^orchestration/web/*.py' /tmp/spec95.spec` → `0`; `'^orchestration/web/.*\.py'` → `7` | spec_specialist | no (needs the next blob) |

### What reproduced as claimed

`Ran 1930 … OK (skipped=6)`, exit 0 at `95f8137` — three independent full runs
(202.2 s, 203.5 s, 199.1 s, concurrent, so not a quiet-tree band: `RS-325`); the
AST census reads `1930` = `Ran` = `FLOOR` = `contracts.SUITE_FLOOR`, and a copy
with one `def test_` disabled reddens it (`1929 not greater than or equal to
1930`); the specification gate's five modules `Ran 69 … OK`
(23 + 6 + 21 + 16 + 3); `pins.verdict()` = `pinned`, `2d27b805…f192` / 4702,
`PINNED_COMMIT = 9d3c7fb`, and each of `7a30598`, `6541d59`, `c2c7476` touches
`orchestration/pins.py` alone; the pin table's four rows regenerate
(`7e5988f4…`/4554, `e3c5db54…`/4662, `6020f2fd…`/4674, `2d27b805…`/4702); the
census table's 70 rows are the 70 modules on disk and its sampled rows read as
stated (`test_web_pages` 39, `test_web_limbs` 14, `test_web_usage` 45,
`test_web_themes` 12, `test_carrier_figures` 16, `test_spec_truthup` 44,
`test_web_gate` `failures=10`, `test_web_service` `failures=1`,
`test_web_server` `failures=2`); `§22` carries `S1-43`'s three ids in
`AMENDED_BLOCKS`, `test_spec_truthup` runs `range(1,49)` and `R-A-58`…`R-A-60`
each with a keyword and one `*Check:*`; the plants the tester ran beyond this
step's own redden on the Part D sentence, the refusal census, `service_state`,
the theme tokens, the transcript escaper and the probe environment.

One environment note for the next reviewer: the **gate interpreter cannot open a
SQLite store under a WSL `/tmp` path** (`sqlite3.OperationalError: database is
locked` — `\\wsl.localhost\…`); a plant that needs a store must run on
`/usr/bin/python3` or on a Windows-side path, and the interpreter must be named
beside each such red.

### Reservations opened or changed by this review

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-314 | `setuptools 84.2.1` sits inside `CVE-2026-145817` (`lessThanOrEqual 84.2.1`, CVSS 4.0 5.7) and is not hash-pinned: it resolves from `pyproject.toml:2`'s unpinned floor | developer | the build floor is raised above `84.2.1` and the resolved version pinned in the lock |
| RS-315 | The gate interpreter is one maintenance release behind: `3.14.11` was released 2026-12-08; `RS-307`'s "not superseded" no longer holds, and whether it carries an in-scope fix is unverified | developer + itso | `3.14.11`'s changelog is read for security items and the interpreter reviewed |
| RS-316 | `R-A-59`'s Check names six absence surfaces; "the process log" is covered only as the served process's stderr, and the audit-row limb scans the token prefix rather than a planted key's four-character suffix | tester | a planted key's suffix is asserted absent from the `audit` table's own bytes and from the process log stream, with the paired control |
| RS-317 | A non-sandbox run hands the agent child the whole console environment (`__main__.py:414-424`, `child_env = None`), contradicting `LAUNCH_ENV_KEYS`' docstring and `R-OG-11.3`; pre-existing, untouched by the delta | architect + spec_specialist | the clause states the agent-launch environment, or the child receives the allowlist plus its own credential only |
| RS-318 | `git` is spawned with the full environment (`delivery.py:94`), so a repository hook inherits every provider key the console carries; no test pins it | developer + architect | the git spawn receives the allowlisted environment, or hooks are disabled for delivery commits |
| RS-319 | The model name reaches the sidecar key and the Ollama payload after a non-empty check only: `state.validate_choice` is not applied at `bridge.py:1194-1197` (`RS-303` restated) | developer | `state.validate_choice` is applied at the model action |
| RS-320 | Dependency intelligence at this review (2026-12-09T00:52Z): NVD 2.0, EPSS and the GitHub Advisories API answered; the CISA KEV feed and OSV did not, so KEV membership of `CVE-2026-133949` is unverified here; `RS-289`/`RS-307`'s "consulted directly" wording is narrowed accordingly | itso | the KEV JSON feed and an OSV fetch succeed at one commit, with source, URL, timestamp and sha recorded |
| RS-321 | The store-byte limb is guarded by a row that asserts the inverse (`tests/test_web_security.py:385-399`, "redaction happens at read, not at write") while the writer masks at write (`RS-306` restated) | tester | the row plants through the writer and asserts the masked form on disk, with a plant that removes the write-side mask |
| RS-322 | `tests/test_web_providers.py:283` compares a literal five-tuple with itself; the real assertion is the `data-clause=` loop beneath it (`RF-11`'s tautology class, moved not removed) | tester | the row is rewritten against a derived set, or removed |
| RS-323 | `orchestration/__main__.py:250`'s `--help` still says the page is read-only in this build, while `build_server` starts the write service by default (`RS-142` restated) | developer | the help text names the in-process write service |
| RS-324 | `docs/releases/v2.5.0.md:84` mixes a `BLK-POSIX-MODE` skip into the verified increment-suites row, where the plan's `I7` check asks that no verified row cite a `BLK-*` code; the skip itself is honest and the row claims no measurement for it | documentalist | the skipped subtest is split out of the verified row |
| RS-325 | The gate timing is a sample, not a bound: 183.1 s recorded, 202.2/203.5/199.1 s measured here under concurrent load | tester | three timed runs at one SHA in a quiet tree, recorded with their commands |
| RS-326 | `tests/test_orchestration_module_manifest.py`'s docstring still says the web surface adds "eight" (23) where its own `DECLARED_COUNT` and the corrected authority say seven (24) — `RF-10`'s class not swept into the test's comment | tester + developer | both comments state 17 + 7 |
| RS-327 | `tests/test_v250_floor.py`'s docstring says "the ten tests those closures add" where the delta adds **twelve**; the note and the commit message say twelve, which is right | tester (one word) | the docstring states twelve |
| RS-328 | `bridge.peer_refusal()` fails open: a credential query that raises (`AttributeError`/`OSError`) is read as authorisation, and **no test anywhere drives it** — `grep -rn "peer_refusal" tests/` answers nothing — so `R-A-58`'s foreign-user limb has no red-capable control on any host, `nt` included (`SF-1`; `RS-284`/`RS-297` restated) | developer + tester | a row drives `peer_refusal` with a foreign, a broken and a bare peer object, and the fail-open branch reddens when it is removed |
| RS-329 | `R-A-59`'s Check names three plants (a `CERT_NONE`, a proxy read, a `follow_redirects`) in a temporary copy of the egress module and none exists (`SF-2`); the properties hold at source and the proxy row is an absence scan over `bridge.py`, but the redirect limb is unsatisfiable as worded — `http.client` has no redirect-follow to plant | itso + spec_specialist | the Check's redirect limb is restated measurably at the next blob and the two remaining plants exist, each reddening |

Answered or closed by this review: `RS-308`…`RS-312` (each re-run, not
reported), `RS-271`'s census limb (the table is delivered and true), and
`RS-290`'s reopen condition is met in the weak form only — three green full runs
at one SHA, taken concurrently, so `RS-325` keeps the band open.


---

## 3g. Validation of release `v2.5.0`: every criterion, its evidence, four blocked increments

Validated read-only at `e88590f` on `task/orchestrator-gui-v2.5.0`, gate
interpreter `.venv/Scripts/python.exe` 3.14.10, census `/usr/bin/python3`
3.11.16, `git status --porcelain` empty before and after. No `spec/`,
`old_spec/` or `agents/` byte is written and no test file is written: the task
note and the release document are read here and repaired by the increments that
own them.

Readings this step took itself rather than took on report (`L17`):

| Reading | Command | Result |
| --- | --- | --- |
| Full gate | `.venv/Scripts/python.exe -m unittest discover -s tests` | `Ran 1930`, `OK (skipped=6)`, exit 0, 195.4 s (a sample: `RS-325`) |
| Floor, census | `scan_test_methods(Path("tests"))`, `contracts.SUITE_FLOOR`, `test_v250_floor.FLOOR` | 1930 = 1930 = 1930 = `Ran` |
| Specification gate | `test_spec_truthup` `test_spec_blob_pin` `test_spec_authority` `test_release_docs` `test_static_scans` `test_carrier_figures` `test_v250_floor` `test_orchestration_module_manifest` | `Ran 136`, `OK` |
| Pin and blob | `pins.verdict()`, `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l` | `pinned`, `2d27b805…f192` / 4702, `PINNED_COMMIT = 9d3c7fb`; the four pin rows regenerate |
| Census table | `docs/tasks/orchestrator-gui-v2.5.0.md:141-240` against `tests/test_*.py` | 70 rows = 70 modules, no missing row, no extra |
| Module counts of the plan's checks | the 17 increment and gate modules, two at a time | every count reproduces except where `VF-9` says otherwise |
| Plant for `RF-21` | `_environment()` returning no `PATH` in a copy of `HEAD` | `test_web_service` `Ran 74`, `OK`; one `test_web_usage` row reddens |

### Criteria, one row per increment

An increment already accepted in `dev` at `RD-314`/`RD-327`/`RD-328`/`RD-345`
keeps that verdict for everything it was accepted on; a criterion that does not
reproduce here is a new finding, and a defect the implement step can fix fails
this step too (`L16`).

| Increment | Verdict | Evidence | Gap |
| --- | --- | --- | --- |
| `P0` | met | gate green at the pinned blob; `test_spec_truthup` `range(1,49)`; `R-A-58`…`R-A-60` each with a keyword and one `*Check:*`; `§22` in `AMENDED_BLOCKS`; both version rows name `S1-42` to `S1-48` in three writes (`RF-16` closed); `LAST_S1_ITEM = 48` | — |
| `I1` | met | `test_web_runtime` + `test_web_server` `Ran 69`, `OK (skipped=4)`; `ServiceThread` at `bridge.py:1328`; the heartbeat has a production caller (`__main__.py:562`, `with Heartbeat(...)`); the four reproductions of `RF-1`…`RF-4` do not return | `RS-276`, `RS-277`, `RS-313` (host limbs) |
| `I2a` | **not met** | `tests/test_web_service.py:1103` still reads `assertTrue(set(stub.kwargs["env"]) <= set(bridge.LAUNCH_ENV_KEYS))`; the plant drops `PATH` and the launch row stays green at 74 | `VF-1` (= `RF-21`) |
| `I2b` | **not met** | the five refusal rows are retired with the inverted scan and three plants, the census reads `0`, the gauges and the model actions have their rows — but no test asserts the model list's size or quantization, and the corpus carries three `I2b` components where the plan names five | `VF-4`, `VF-5` |
| `I3` | met with reservations | `test_web_transcript` 32, `document.py` 14 198 B with no `Path`/`socket`/`sqlite3`, `DECLARED_COUNT = 24` = the 24 module lines | `RS-281` (painted limbs) |
| `I4a` | met with reservations | `test_orchestration_choices` 21, `test_orchestration_heartbeat` 5, the four columns in the fresh DDL and in `_migrate_scope()` | `RS-295`, `RS-319`, `RS-303` |
| `I4b` | met | `TableParityTests` `tests/test_web_pages.py:593-604` asserts header/cell parity on every served table with three plants, so the `RF-14` cell is labelled | — |
| `I5` | **not met** | the one `<a target="_blank" rel="noopener">`, the five labelled pickers, the `apply-to-all` control, the reflow scans and the `LabelBindingTests` row all hold — but `docs/design/` carries **no `/launch` wireframe** and no as-built page for the launch surface, and the disabled-model branch is asserted only by its negated twin | `VF-6`, `VF-7` |
| `I6` | met with reservations | ten `[data-theme]` blocks each redefining the four tokens, `color-scheme` in all eleven, the system block emitted before the ten, the Sand plant reddening Sand only, one planted pair per theme | `VF-8`, `VF-9`, `RS-264` |
| `I7` | **not met** | the release table's figures regenerate (44 / 23 / 6 / 16 / 16 / 21, 17 / 12 / 7 / 39 / 21 / 5 / 14 / 23), the pin table equals `pins.py` and the blob, the census table is true — but `S1-48` promises a carrier row that does not exist, and the note carries no row for `RF-20`/`RF-21`, so the id sets are not equal both ways | `VF-2` (= `RF-20`), `VF-3`, `RS-324` |

### Findings of this step

Blocking means a defect the implement step can fix; each carries the command
that reproduces it, so a later attempt closes it by running that command.

| ID | Increment | Finding | Reproduction | Owner | Blocking |
| --- | --- | --- | --- | --- | --- |
| **VF-1** | `I2a` | **Blocking.** The launched child's environment is guarded by a subset assertion, so `_environment()` may drop an allowlisted name and every row stays green; the plan named this line and `RD-295` recorded it as raised from `⊆` | `sed -n '1103p' tests/test_web_service.py`; plant in a copy of `HEAD`: `and name != "PATH"` → `test_web_service` `Ran 74 OK`, `test_web_usage` reddens one row (`RF-21`, re-run) | tester (one line) | yes |
| **VF-2** | `I7` authority text | **Blocking.** `S1-48` states that `tests/test_carrier_figures.py` "re-reads the pair" of figures, the 7 web modules beside the 24; no row of that file reads either, and only the 24 is guarded elsewhere | `grep -n "orchestration/web" tests/test_carrier_figures.py` → no match; `sed -n '4129p' old_spec/acpgen_and_monitor.spec` → the sentence; `grep -c '^orchestration/'` → 24, `grep -c '^orchestration/web/.*\.py'` → 7 (`RF-20`, re-run) | tester | yes |
| **VF-3** | `I7` note | **Blocking.** The plan's `I7` check asks the register, the note and the release to hold the same id set both ways; the register carries `RF-1`…`RF-21`, the note `RF-1`…`RF-19` and the release six of them, so the two findings that decide `I2a`'s and `I7`'s own status have no row in the documents they block | `grep -o "RF-[0-9]*" docs/tasks/run-0f551bf6afd1-decisions.md \| sort -u` → 21 ids; the same over `docs/tasks/orchestrator-gui-v2.5.0.md` → 19; `docs/releases/v2.5.0.md` → 6 | note owner + documentalist | yes |
| **VF-4** | `I2b` | **Blocking (coverage).** The card renders each model's size and quantization (`orchestration/web/server.py:1021-1026`) and the fixture carries both, but no test reads either, so a row that states a wrong size stays green — the plan's "model list with size and quantization" has no control | `grep -rn "quantization\|data-size" tests/*.py` → empty; `sed -n '1021,1026p' orchestration/web/server.py` → the two cells | tester | yes |
| **VF-5** | `I2b` design corpus | **Blocking (missing evidence).** The plan asks design rows for the five new components and the `Error: ` tone; the corpus records "`I2b` of `v2.5.0` by the three usage and action components", and no row covers the estimate block or the disabled-with-reason sentence | `grep -n "I2b" docs/design/component-inventory.md` → three rows and the sentence naming three; `grep -rn "usage-none\|estimate" docs/design/*.md` → no row | product_designer | yes |
| **VF-6** | `I5` design corpus | **Blocking (missing evidence).** The plan names a `/launch` wireframe; `docs/design/` holds no launch wireframe and `docs/design/as-built/index.md` no page for the launch surface or the themes, so `R-OG-20.1`'s layout is designed nowhere | `grep -rln "launch" docs/design/` → `component-inventory.md` only; `ls docs/design/as-built/` → no launch page | product_designer | yes |
| VF-7 | `I5` | The unavailable-model branch (`listing is None` → `data-choice="model" disabled` plus `Disabled: <reason>`, `server.py:706-720`) is asserted only by its negated twin: `test_web_launch.py:250` asserts the field is *not* disabled when a catalogue is measured, and the one `assertIn("disabled", body)` at `:237` is satisfied by that same sentence on a host with no agent | `grep -rn 'data-choice="model" disabled' tests/*.py` → `:250` only | tester | no |
| VF-8 | `I6` | The contrast pairs a theme is judged on are parsed **out of the served stylesheet** (`PAIR` over `app.css`, `tests/test_web_themes.py:52`), and the ten blocks carry ten un-commented prose lines inside their declaration blocks (`app.css:56-60`, `:70-74`, … `:182-186`), which are invalid declarations a browser drops by error recovery. The tokens survive, no behaviour is lost, and no test reads CSS validity — but the expectation and the artifact are one text (`RD-279`'s class) | `sed -n '46,70p' orchestration/web/assets/app.css`; `grep -n "PAIR = " tests/test_web_themes.py` | developer + tester | no |
| VF-9 | `I6` | The pair count is a floor, not a derivation: `assertGreaterEqual(len(pairs), 3)` where `R-OG-18.3` names four subjects, and `test_web_themes.py:156` asserts only that the set is non-empty | `sed -n '115,120p' tests/test_web_hygiene.py`; `sed -n '154,160p' tests/test_web_themes.py` | tester | no |

### Decisions of this step

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-351 | Every criterion that reproduces here keeps its earlier verdict: `P0`, `I1`, `I3`, `I4a`, `I4b` stand as accepted with reservations (`RD-314`, `RD-327`, `RD-328`, `RD-345`) and nothing accepted is re-failed | a later step does not re-fail a result accepted in `dev`, and the evidence that decided those increments was not disturbed by this one | — | — |
| RD-352 | `I2a` is **not accepted**: `VF-1` is `RF-21` re-run, not a new reading | the plan named one line, `RD-295` recorded it as raised, and the line is still a subset assertion whose plant proves a name can be dropped in silence | — | `RS-330` |
| RD-353 | `I7` is **not accepted**: `VF-2` is `RF-20` re-run, and `VF-3` is the same class in the note — an `I7` criterion the review did not test | the authority promises a control that does not exist and the documents that would show it carry no row for the two findings that block them | — | `RS-331`, `RS-332` |
| RD-354 | `I2b` is **not accepted** on `VF-4` and `VF-5`: a rendered field with no assertion is the `RF-7` class, and a named design deliverable short by two rows is the `RF-15` class | both are one test row and two corpus rows, and both are inside the increment's own acceptance cell | — | `RS-333`, `RS-334` |
| RD-355 | `I5` is **not accepted** on `VF-6`: the wireframe is a named deliverable of the increment, not an advisory | a surface whose layout is designed nowhere is the one deliverable the increment cannot show; `RS-264`/`RS-294` cover painted measurements, not a missing document | — | `RS-335` |
| RD-356 | `I6` stays **accepted with reservations** (`VF-8`, `VF-9` recorded, not raised as blockers) | the tokens resolve, every contrast pair passes, the plants redden, and the stylesheet prose is a data channel the tests read: the defect is in how the expectation is held, not in what the page paints | Should the pair list move into a comment block **and** `contracts.py`, so the expectation is no longer the artifact? | `RS-336`, `RS-337` |
| RD-357 | This step writes **this carrier alone**; no `spec/`, `old_spec/` or `agents/` byte, no note or release write | `RD-318`/`RD-333`/`RD-349`'s precedent: a write under `spec/` moves the blob a fourth time and voids the verdict issued at it, and the note and release are `I2a`'s and `I7`'s own deliverables | — | — |
| RD-358 | The four increments go back to implement, in the operator's priority order: `I2a` and `I2b`, then `I5`, then the release record `I7`; `ok` is false and nothing else is owed | each finding is a defect the implement step can fix inside this branch, and the six accepted increments need no rework | — | — |
| RD-359 | The gate timing is recorded as the sample it is: 195.4 s here against 183.1 s in the release table, 202.2 / 203.5 / 199.1 s in the review (`RD-350`) | `L6`: a timing claim states bound, samples, range and margin, and no bound exists | — | `RS-325` |

### Reservations opened by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-330 | The launched child's environment is guaranteed by a subset assertion, so an allowlisted name can be dropped in silence (`VF-1`) | tester | `tests/test_web_service.py:1103` asserts set equality and the `PATH` plant reddens it |
| RS-331 | `S1-48` names a carrier row that re-reads the 7 / 24 pair and no row does (`VF-2`) | tester | a `test_carrier_figures.py` row re-reads both figures from the authority and reddens on a changed digit |
| RS-332 | The register, the note and the release do not hold the same id set both ways; `RF-20` and `RF-21` have no row in the note (`VF-3`) | note owner + documentalist | one command over the three documents returns the register's id set in each |
| RS-333 | The model list's size and quantization are served and unasserted (`VF-4`) | tester | a row asserts both cells from the seeded fixture and reddens on a changed size |
| RS-334 | The design corpus carries three `I2b` components where the plan names five, and no `Error: ` tone row for a web action (`VF-5`) | product_designer | the two missing rows exist and `COMPONENT_NAMES` and the corpus count are re-derived in the same commit |
| RS-335 | No `/launch` wireframe and no as-built page for the launch surface or the themes (`VF-6`) | product_designer | `docs/design/` holds the wireframe and the as-built row, with the corpus index updated |
| RS-336 | A theme's contrast expectation is parsed out of the served stylesheet, and ten un-commented prose lines sit inside the ten declaration blocks (`VF-8`) | developer + tester | the pair set has an independent literal in `contracts.py` and the prose sits in a comment block, or a CSS-validity row reddens on a stray line |
| RS-337 | The pair count is a `>= 3` floor where `R-OG-18.3` names four subjects (`VF-9`) | tester | the count is derived from the clause's subjects per theme and a removed pair reddens that theme only |
| RS-324 | unchanged: a `BLK-POSIX-MODE` skip sits inside a verified row of the release table (`docs/releases/v2.5.0.md:84`) | documentalist | the skipped subtest is split out of the verified row |

### What this step closes and what it leaves

Closed by reading, not by opinion: `RF-12`…`RF-19`'s closures hold at `e88590f` (`TestParity` 5 rows and `LabelBinding` 2 rows present with
their plants, the release table's figures regenerate, the census table is 70 rows
= 70 modules, `RF-16`'s two version rows name `S1-42` to `S1-48`); the five
refusal rows are retired with the inverted scan and three plants; `RS-271`'s
census limb is met. `RF-17` stays open as `RS-301` and is not blocking
(`RD-346`): correcting it is a fourth authority write inside the run.

Left for implement, in this order: `I2a` (one line, `VF-1`), `I7` (`VF-2`,
`VF-3` — one carrier row plus the note's two finding rows), `I2b` (`VF-4`,
`VF-5`), `I5` (`VF-6`). No release document is rewritten here and no authority
byte moves, so the ITSO verdict at `2d27b805…f192` / 4702 stays as issued and
withheld (`RD-347`) and blocks nothing in `dev`.

No secret is recorded here, and none is committed.

---

## 3h. The four returned increments implemented: `I2a`, `I2b`, `I5`, `I7`

Second attempt at the four increments the validation returned (`RD-358`), same
branch, same order. **No product code changed**: eleven test rows, one new design
page, five corpus pages, the task note and this release record. A defect fixed in
a test or a document is still a defect fixed by the implement step (`L16`), and no
clause's behaviour moved, so no preview needs re-taking.

Every reading below was taken in this worktree with the gate interpreter
`.venv/Scripts/python.exe` (3.14.10). The authority blob did **not** move:
`2d27b805…f192` / 4702 lines, pin commit `9d3c7fb`, `pins.verdict()` = `pinned` —
`I7`'s third write landed at the previous attempt (`RD-357`), and this one adds
none, so the ITSO verdict issued and withheld at that blob stands (`RD-347`).

| Finding | Increment | Closed by | Reproduction re-run here |
| --- | --- | --- | --- |
| `VF-1` (= `RF-21`) | `I2a` | `tests/test_web_service.py` `LaunchTests.test_the_recorded_argv_cwd_stdin_and_environment` asserts **set equality** in both directions, against `contracts.LAUNCH_ENV_KEYS` for the allowlist and against `contracts.LAUNCH_ENV_KEYS & os.environ` for the child's own environment | `tests.test_web_service` → `Ran 74`, `OK`; the plant (`bridge._environment` filtering `PATH`) reddens that row alone: `Items in the second set but not the first: 'PATH'` |
| `VF-4` (= `RS-333`) | `I2b` | `tests/test_web_providers.py` `ModelListValueTests` (2 rows and the `model_rows()` parser) asserts each seeded model's size and quantization cell by cell | `tests.test_web_providers` → `Ran 32`, `OK`; the plant (one served size cell replaced) reddens the row: `'4.1 GB' != '4.7 GB'` |
| `VF-5` (= `RS-334`) | `I2b` | `docs/design/component-inventory.md` gains `usage-estimate` and `disabled-control` with all seven state cells; `docs/design/interaction-guidelines.md` gains §6.1 quoting the five web-action sentences; `COMPONENT_NAMES` is widened to 39 in the same commit and a `ToneGuideTests` row holds the sentences in both directions | `tests.test_design_checklist tests.test_design_asbuilt` → `Ran 77`, `OK` |
| `VF-6` (= `RS-335`) | `I5` | `docs/design/orchestrator-console.md` gains the `/launch` row and the eighth wireframe; `docs/design/as-built/launch-surface.md` records the launch surface and the theme picker in a no-fence measurement table; the two indexes name it; `AS_BUILT_PAGES` is nine | same command → `Ran 77`, `OK`; `fences()` over the new page is `[]` and `untraced_fences()` is `[]` |
| `VF-2` (= `RF-20`) | `I7` | `tests/test_carrier_figures.py` `ModuleListFigureTests` re-reads the pair `S1-48` promises — the 24 module lines and the 7 under `orchestration/web/` — from the committed text, compares them with three literals in `tests/support/contracts.py`, and holds the seven against the files on disk | `tests.test_carrier_figures` → `Ran 23`, `OK`; removing one module line from a copy lowers both figures |
| `VF-3` (= `RS-332`) | `I7` | `tests/test_carrier_figures.py` `FindingIdSetTests` reads the register, the note and this release record with one command and requires the register's `RF-1`…`RF-21` in each; the note gained the `RF-20`/`RF-21` rows and the release its findings table | same command → `Ran 23`, `OK` |
| `VF-7` | `I5`, not blocking | kept as the validation recorded it (`RD-355` did not raise it); the disabled-model branch still has one positive control to gain | — |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-360 | `VF-1` closes with a set equality whose expected value is the contract's literal, compared with `bridge.LAUNCH_ENV_KEYS` first | `RD-279`: an expectation read out of the module under test cannot fail, and the two declarations are what makes a drifted allowlist visible | — | — |
| RD-361 | `S1-48`'s pair is one class of four rows in `test_carrier_figures.py`, with `AUTHORITY_MODULE_COUNT`, `AUTHORITY_WEB_MODULE_COUNT` and `AUTHORITY_OUTSIDE_MODULE_COUNT` in `tests/support/contracts.py` | the amendment names that module, so the row lives where the sentence points; the three literals are the tester's, so widening the list is a visible diff | — | — |
| RD-362 | The id-set equality is a row, not a review habit: `contracts.REVIEW_FINDINGS = 21` and one command over the three documents | `VF-3` was a criterion no step could check; a count and an equality over three files can redden | — | — |
| RD-363 | The two missing design rows are named `usage-estimate` and `disabled-control`, and the corpus's own figure is corrected from "thirty-one" to 39 rows | the prose said thirty-one while `COMPONENT_NAMES` and the table both held **thirty-seven** at `792f1e1`, so this is `L11`'s class (a closed-set pin drifted) and not only the two rows `VF-5` named | — | — |
| RD-364 | The launch surface is recorded as an as-built page **and** the eighth wireframe, and its as-built exclusion is recorded by name in `test_design_checklist.py` beside `index.md` and `transcript-renderer.md` | `R-OG-20.1` is declared by the request document and not by one of the authority's six surfaces, so it answers for a declared clause without inventing a seventh `surface:` marker | Should the launch surface gain an intent page of its own at the next wave, or stay a section of the console record? | — |
| RD-365 | `#launch-result` keeps its shipped shape: this step records the missing `aria-live` as `RS-338` instead of changing `orchestration/web/server.py` | the finding arrived from the design review, not from the increment's own acceptance cell; a markup change touches the live-region contract (`RD-88`) and the CSP assertions for a clause this run already accepted, so the prudent reversible option is a reservation with a named owner | Should `/launch` gain `aria-live="polite"` on its result paragraph, or a live region like `/` and `/runs/{id}` carry? Recommended: the attribute on the paragraph, one line, one test | `RS-338` |
| RD-366 | The floor rises to **1941** in `contracts.SUITE_FLOOR`, in `test_v250_floor.FLOOR` and in that module's own prose, in the same commit as the eleven tests | `RD-291`: a floor that a later commit can lower is not a floor; the census and the runner agree at 1941 (`RF-8`) | — | — |
| RD-367 | No `spec/`, `old_spec/` or `agents/` byte is written; `RS-324`'s `BLK-POSIX-MODE` skip leaves the verified row of the release table and gains its own row | a write under `spec/` moves the blob and voids the verdict at it, and `RS-324`'s reopen condition is a document split, not an amendment | — | — |
| RD-368 | `RS-336` and `RS-337` stay open exactly as the validation recorded them; this attempt changes neither the theme stylesheet nor the pair count | they are `I6`'s, `I6` is accepted with reservations, and neither is a defect the four returned increments own | Should the theme pair set move into `contracts.py` and a comment block, and the count become a derivation from `18.3`'s four subjects? Recommended: yes, next wave | `RS-336`, `RS-337` |

### Reservations opened or closed by this step

Closed, each by the reproduction above: `RS-330` (`VF-1`), `RS-331` (`VF-2`),
`RS-332` (`VF-3`), `RS-333` (`VF-4`), `RS-334` (`VF-5`), `RS-335` (`VF-6`),
`RS-324` (the skip is its own row of the release table).

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-338 | `/launch`'s result paragraph carries no `aria-live`, so a refused launch writes one sentence into a node no assistive technology announces (`orchestration/web/server.py:767`; `R-OG-8.1`'s dialog copy is announced, its outcome is not) | the owner of `orchestration/web/` (developer) | the paragraph gains `aria-live="polite"`, or the page gains a live region, and a served-markup test asserts it |
| RS-339 | The release record now names twenty-one findings and their dispositions, and the two documents that decide the increments were the last to carry them: the discipline is a test row, not a habit, and a future run's register can still be written after its note | note owner + documentalist | the note and the release are written in the same commit as the register that lists their findings, and `FindingIdSetTests` compares them |

Two readings this step took itself rather than took on report (`L17`): the gate
figure below is the runner's, not a census, and the plant of `VF-1` was executed
in this worktree rather than quoted from the validation.

| Reading | Command | Result |
| --- | --- | --- |
| Full gate, gate interpreter 3.14.10 | `.venv/Scripts/python.exe -m unittest discover -s tests` | `Ran 1941`, `OK (skipped=6)`, exit 0 in 200.3 s — a sample, not a bound (`L6`); the note carries four more at this tree |
| Census, same tree | `scan_test_methods(Path("tests"))` | 1941 test methods over 70 modules, equal to `Ran` |
| Specification gate | `test_spec_truthup test_spec_blob_pin test_spec_authority test_static_scans test_carrier_figures test_release_docs test_v250_floor test_orchestration_module_manifest` | `OK`; `pins.verdict()` = `pinned` at `2d27b805…f192` / 4702 |
| The four modules the findings own | `test_web_service`, `test_web_providers`, `test_design_checklist` + `test_design_asbuilt`, `test_carrier_figures` | `Ran 74`, `Ran 32`, `Ran 77`, `Ran 23` — all `OK`, each with its plant reddening |

No secret is recorded here, and none is committed.

---

## 3i. Review of `72b1cb0`: four increments re-judged, four defects returned

Reviewed read-only at `72b1cb0` against plan revision 2 and the request, phase
`dev`. The full note, with the `tester`'s and `itso`'s contributions reproduced
in full for the task-note owner, is
[`docs/plans/run-0f551bf6afd1-review.md`](../plans/run-0f551bf6afd1-review.md).
`git status --porcelain` was empty before and after; no `spec/`, `old_spec/`,
`agents/` or product byte was written; every plant ran in a throwaway tree outside
the repository.

**Six returned findings:** `VF-1`, `VF-2`, `VF-3` and `VF-5` **close** — the
control exists and its plant reddens, re-run here and independently by the tester.
`VF-4` and `VF-6` are **partial**: the rows exist, but neither can fail on the
defect its own finding named. Two further defects are returned with them, both
inside `I7`'s acceptance cell.

| Finding | Increment | Re-run here |
| --- | --- | --- |
| `RV-1` (= validation's `VF-4`, tester's `TN-1`) | `I2b` | `tests/test_web_providers.py:285-300` compares the served cells with `views_json.ollama(fixtures.host_state())` — the module under test. Swapping `size` and `quantization` in `views_json.ollama` in a throwaway tree leaves `ModelListValueTests` `Ran 2`, **`OK`**; the fixture's own literals (`4.7 GB`, `Q4_K_M`, `4.1 GB`, `Q4_0`) are asserted nowhere. The tester's whole-module plant in a clone: `Ran 32`, **`OK`** |
| `RV-2` (= validation's `VF-6`, tester's `TN-2`) | `I5` | the `/launch` wireframe (`docs/design/orchestrator-console.md:56-75`) and the as-built index row are guarded by no row: deleting the wireframe leaves `test_design_checklist` + `test_design_asbuilt` `Ran 77`, **`OK`**, and deleting the index row leaves `Ran 28`, **`OK`** |
| `RV-3` (tester's `TN-3`) | `I7` | `ReleaseDocumentFigureTests` parses only `` `test_<module>` <n> `` pairs (`FIGURE_PAIR`, `tests/test_carrier_figures.py:79`), so the gate figure `Ran 1941` in the note and in the release record is regenerated by no row; the tester's plant (`Ran 1941` → `Ran 1930` in both documents) leaves the six specification-gate modules `Ran 120`, **`OK`** |
| `RV-4` (= `RS-327`, tester's `TN-5`) | `I7` carrier | `tests/test_v250_floor.py:8-10` says `1930` came "with the **ten** tests those closures add"; the delta is **twelve** (`RD-348`: "the twelve `def test_` methods it adds"), and this landing edited that module's `FLOOR` lines without the word |

Recorded, not raised: `TN-4` (three `..._reddens_...` rows are self-plants inside
the module that owns the control — parser controls, not plants of the shipped
row), `TN-6` (the gate timing is a sample: `210.220 s` here, `212.459 s` in the
tester's run, against a `193.3–197.3 s` band; `RS-325` stands), the console's key
map (`docs/design/interaction-guidelines.md:300`) not naming `/launch`'s own tab
order — generic and true, but the plan's `I5` cell names a key map — and
`RS-338`, `RS-336`, `RS-337`, `RS-301` carried unchanged.

### Decisions of this step

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-369 | `I2a` is **accepted**: `VF-1` closes with set equality in both directions and a plant that reddens | the expectation now lives in `contracts.py`, not in the module under test, and the sentinel names both directions | — | — |
| RD-370 | `I2b` is **not accepted** (`RV-1`): the size and quantization control compares the page with the card, so a card that states a wrong value is green | the plan's cell asks the model list's size and quantization, and `RD-279`'s rule is that an expectation read out of the module under test cannot fail | — | `RS-340` |
| RD-371 | `I5` is **not accepted** (`RV-2`): the wireframe and the as-built index row are prose nothing regenerates | a named deliverable no row guards is the class `VF-5`/`VF-6` were held to; the page's marker, page set and `AS_BUILT_PAGES` are red-capable, the wireframe is not | — | `RS-341` |
| RD-372 | `I7` is **not accepted** (`RV-3`, `RV-4`): the gate figure is regenerated by no row and one carrier sentence states ten where the delta is twelve | the plan's cell asks every figure row to regenerate by its named command, and a wrong count in the release's own floor module is the `RF-13` class | — | `RS-342`, `RS-343` |
| RD-373 | Every increment the validation accepted keeps its verdict (`RD-345`, `RD-351`); nothing accepted is re-failed, and no product byte changed at this landing | the landing is tests and documents only (`git show --stat 72b1cb0`: 18 files, no `orchestration/`), so no accepted behaviour was disturbed | — | — |
| RD-374 | The four findings are returned to implement in the operator's priority order as one landing: `RV-1` and `RV-3` first (one row each in `tests/`), then `RV-2` (one row over the corpus index), then `RV-4` (one word) | each is a defect the implement step can fix on this branch, and none needs a product change or an authority write | — | — |
| RD-375 | The ITSO verdict is re-issued at the unchanged blob and stays **issued and withheld**; `IS-25-01`…`IS-25-09` are recorded as reservations with the owners `itso` names | the authority did not move at this landing, so the verdict issued at `2d27b805…f192` / 4702 (`RD-331`, `RD-347`) still describes the tree, and `R-A-61`…`R-A-63` cannot be minted inside this run without voiding it | Should the next run mint `R-A-61`…`R-A-63` at the first amendment write, so the `nt` endpoint, the peer precondition and the audit row stop being review findings? Recommended: yes, first item of the next run | `RS-344`, `RS-345`, `RS-346` |

### Reservations opened by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-340 | the model list's size and quantization are compared with the card that produces them, not with the seeded host state, so a wrong served value is green (`RV-1`) | tester | the expectation is a literal in `tests/support/contracts.py` (or `fixtures.HOST_OLLAMA`) and swapping the two keys in `views_json.ollama` reddens a row |
| RS-341 | the `/launch` wireframe and the as-built index row are prose no row regenerates (`RV-2`) | tester + product_designer | a row resolves every declared wireframe's surface id and the index set against `AS_BUILT_PAGES`, and deleting either reddens it |
| RS-342 | the gate figure `Ran 1941` is regenerated by no row in the note or in the release record (`RV-3`) | tester + note owner | one row compares both documents' discover figure with `contracts.SUITE_FLOOR`, and a changed digit reddens it |
| RS-343 | `tests/test_v250_floor.py:9` states "the ten tests" for a `1918 → 1930` delta of twelve (`RV-4`) | tester | the word matches the delta, or the row derives the number from the two figures it names |
| RS-344 | the `nt` endpoint falls inside the workspace with no mode and `peer_refusal()` fails open on every host, with no test driving it (`IS-25-03`, `IS-25-04`) | developer + architect + tester | a real `AF_UNIX` peer on `nt` runs the endpoint rows, **or** the `nt` surface refuses mutations, **and** a row drives `peer_refusal` with a foreign, a broken and a bare peer |
| RS-345 | five of the six mutating classes write no audit row, and the destructive model uninstall is unaudited (`IS-25-06`) | developer + spec_specialist | one audit row per mutation asserted, with `R-A-63` in force |
| RS-346 | three mandatory advisory sources were unreachable, so KEV membership of the three CVEs is unverified and `IS-25-09` stands (`IS-25-01`, `IS-25-02`) | itso (feeds) + developer (the `pip` lock at `≥ 26.2.2`, the `setuptools` floor above `84.2.1` and hash-pinned) | OSV and the KEV feed answer at one commit, and the lock is regenerated with the gate re-run beside it |

Readings this step took itself (`L17`): the full gate at `72b1cb0` — `Ran 1941`,
`OK (skipped=6)`, exit 0 in 210.220 s (one sample; the tester's own run read
212.459 s, `RS-325`); `pins.verdict()` = `pinned` with the blob at
`2d27b805…f192` / 4702 and `PINNED_COMMIT = 9d3c7fb`; the four modules the returned
findings own (`74`, `32`, `77`, `23`, each `OK`); the twelve figures of the
release record's increment-suite row; the note's `before → after` counts; 70
census rows over 70 modules; `COMPONENT_NAMES` 39 and `AS_BUILT_PAGES` 9; and the
`RV-1` plant in a throwaway tree.

No secret is recorded here, and none is committed.

---

## 3j. The review's four returned defects closed: `RV-1`…`RV-4`

Implemented on this branch from the review's return at `72b1cb0` (`RD-374`), phase
`dev`. Nothing the validation or the review accepted is re-failed (`RD-351`,
`RD-373`). Each of the four is re-run **here** rather than taken on report (`L17`),
and each fix reddens the shipped row, not only a copy of it. Twelve `def test_`
rows were added; no `orchestration/`, `spec/`, `old_spec/` or `agents/` byte
changed, and no secret is recorded or committed.

| Finding | Reproduction re-run here | Reading at this tree | Reservation it closes |
| --- | --- | --- | --- |
| `RV-1` (`I2b`) | `tests.test_web_providers`, then the same module with `views_json.ollama`'s `size` and `quantization` read from each other's field, written in place and restored from bytes | `Ran 34`, `OK`; with the plant `Ran 34`, `FAILED (failures=3)` — `llama3:8b-instruct: the size column states 'Q4_K_M', not '4.7 GB'` | `RS-340` |
| `RV-2` (`I5`) | `tests.test_design_checklist tests.test_design_asbuilt`, then the `/launch` box of `docs/design/orchestrator-console.md` deleted (`:56-75`), then the `launch-surface.md` row deleted from `docs/design/as-built/index.md`, each restored from bytes | `Ran 83`, `OK` (52 + 31); the deleted box `Ran 52`, `FAILED (failures=1, errors=1)` on `test_the_eight_documents_of_the_record_are_drawn`; the deleted row `Ran 31`, `FAILED (failures=2)` on `test_the_index_introduces_exactly_the_nine_pages` | `RS-341` |
| `RV-3` (`I7`) | `tests.test_carrier_figures`, then the review's own plant: the discover figure lowered in the note **and** the release record, restored | `Ran 27`, `OK`; with the plant `Ran 27`, `FAILED (failures=4)` — the current-figure row and the plant row, each for each document | `RS-342` |
| `RV-4` (`I7` carrier) | `grep -n "the ten tests" tests/test_v250_floor.py` beside `RD-348` and the AST census `1930 − 1918 = 12` | the sentence reads "the twelve tests those closures add", and `tests.test_v250_floor` `Ran 3`, `OK` | `RS-343` |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-376 | `RV-1` is closed by a contract tuple, `OLLAMA_MODEL_CELLS`, and one comparison function, `model_cell_problems()`, that both the shipped row and its plant drive | `RD-279`'s rule: an expectation read out of the module under test cannot fail. One value now stands against the seeded fixture and against the served table, so the parity the review found broken has one home instead of two | — | — (closes `RS-340`) |
| RD-377 | `RV-2` is closed by reading the record's own first fence, resolving each document label against the page rows of `server.ROUTE_TABLE`, and holding the index's nine rows and their markers to `AS_BUILT_PAGES` | a wireframe naming a route nobody serves is a drawing of nothing, and resolving against the route table keeps the guard from becoming a second prose list (`RD-279`). The review's two plants now redden shipped rows | — | — (closes `RS-341`) |
| RD-378 | `RV-3` is closed with a ladder (`SUITE_HISTORY`) beside the floor and the census in `contracts.py`, and with "each document's highest reading is the floor" rather than "every reading is the floor" | the note legitimately states earlier landings' figures; a rule that forbade them would force history to be rewritten. A figure the release never recorded still reddens, and the current one must equal the floor | — | — (closes `RS-342`) |
| RD-379 | `RV-4` is one word, and the floor rises 1941 → 1953 in `contracts.SUITE_FLOOR` and in `test_v250_floor.FLOOR` in the same commit | twelve rows are added, and `RD-291` asserts the floor on the gate interpreter only; the census reads the same 1953 over the same 70 modules | — | — (closes `RS-343`) |
| RD-380 | `TN-4`, `TN-6` and the `/launch` key-map observation stay recorded, not raised: the three `..._reddens_...` rows remain parser controls, the gate timing stays a sample, and `interaction-guidelines.md`'s paragraph is unchanged | the review classified all three as observations, no clause is contradicted, and `RV-1`'s plant now drives the shipped comparison, which is `TN-4`'s substance. Rewriting the key map for a surface whose tab order a renderer would have to confirm is not a `dev` trade | Should the next run record `/launch`'s own tab order in `docs/design/interaction-guidelines.md`, or wait for a manual pass over a preview? Recommended: wait for the pass, with `RS-348` open | `RS-347`, `RS-348` |

### Reservations opened by this attempt

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-347 | three rows named `..._reddens_...` are self-plants inside the module that owns the control (`TN-4`): they prove the parser, and the shell plants recorded in §3j are the evidence that the shipped rows redden | tester | a plant is claimed as a plant of the shipped row without reverting the shipped line at a reviewed SHA |
| RS-348 | the console's key map says nothing about `/launch`'s own tab order through the five pickers, and the plan's `I5` cell names a key map (`TN-4`'s neighbour, `RD-380`) | product_designer | a manual pass over a preview, or a keyboard row for `/launch` |
| RS-349 | the gate timing is a sample, not a bound: the review read 210.220 s and the tester 212.459 s, against a `193.3–197.3 s` band (`TN-6`, `RS-325`) | tester | a bound stated with its samples and measured range |
| RS-350 | `IS-25-01`…`IS-25-09` and `RS-336`, `RS-337`, `RS-338`, `RS-301` are carried unchanged: this landing writes no `orchestration/` byte and moves no authority blob | the owners `RS-344`, `RS-345`, `RS-346`, `RS-336`, `RS-337` name | each reservation's own reopen condition, unchanged |

### The two document contributions this step hands over

- **Task-note owner** (`docs/tasks/orchestrator-gui-v2.5.0.md`): the subsection
  "The review at `72b1cb0`: four returned defects, closed here", its per-file
  `def test_` table, the four-finding table with each reproduction and its
  reading, this landing's figures table, one landing row in the verification
  table, the corrected gate and per-module figure rows, and three reservation
  rows (`RS-347`, `RS-348`, `RS-349`).
- **Documentalist** (`docs/releases/v2.5.0.md`): the discover row's figure and
  the control that regenerates it, the specification-gate row's
  `test_carrier_figures` count, the increment-suite row's four counts, one row
  naming the four defects and their plants, and the paragraph that states the
  twelve rows and the raised floor. `CHANGELOG.md` carries the same facts as one
  bullet under `Fixed`, and the two design pages name the controls that now guard
  the drawing and the index (`RV-2`).

### What this attempt closes and what it leaves

Closed by a control that exists and a plant that reddens, re-run at this tree:
`RS-340`, `RS-341`, `RS-342`, `RS-343`. Left open with their owners: `RS-344`,
`RS-345`, `RS-346` (the ITSO's `IS-25-*` carried through three reviews), `RS-301`,
`RS-325`, `RS-336`, `RS-337`, `RS-338`, and this attempt's `RS-347`…`RS-350`. The
ITSO verdict issued at the unchanged blob (`2d27b805…f192` / 4702, pin `9d3c7fb`)
stays **issued and withheld** and blocks nothing in `dev` (`RD-375`).

---

## 3k. Review of `a0b55f8`: the four returned defects close, two carrier defects returned

Reviewed read-only at `a0b55f834ee01bd297f074579852a0309e41482d`, phase `dev`, on
the landing `72b1cb0..a0b55f8` (two commits: `656f2f3`, the previous review's
note, and `a0b55f8`). The full note, with the `tester`'s and the `itso`'s
contributions reproduced in full for the task-note owner, is
[`docs/plans/run-0f551bf6afd1-review-2.md`](../plans/run-0f551bf6afd1-review-2.md).
`git status --porcelain` was empty before and after; no `spec/`, `old_spec/`,
`agents/`, `orchestration/` or `tests/` byte was written; every plant ran in a
throwaway tree outside the repository (`/mnt/c/DEV/plants-review16/lead`).

**`RV-1`, `RV-2`, `RV-3` and `RV-4` close**, each re-run here with its own plant
and each reproduced independently by the `tester` with its own clones. Two
carrier defects the implement step can fix are returned with them, both inside
`I7`'s acceptance cell (`RV-5`, `RV-6`), so `I7` is not accepted at this commit.
Nothing the validation or the previous review accepted is re-failed (`RD-351`,
`RD-373`).

| Finding | Increment | Re-run here | Reading |
| --- | --- | --- | --- |
| `RV-1` | `I2b` | `tests.test_web_providers`, then `views_json.ollama`'s two keys read from each other's field in a throwaway tree and restored | `Ran 34`, `OK`; planted `Ran 34`, `FAILED (failures=3)`, the shipped row answering `llama3:8b-instruct: the size column states 'Q4_K_M', not '4.7 GB'` |
| `RV-2` | `I5` | `tests.test_design_checklist tests.test_design_asbuilt`, then the `/launch` box cut from `docs/design/orchestrator-console.md:56-75`, then the `launch-surface.md` row deleted from `docs/design/as-built/index.md`, each restored from `git archive` | `Ran 83`, `OK` (52 + 31); the cut box `Ran 52`, `FAILED (failures=1, errors=1)`; the deleted row `Ran 83`, `FAILED (failures=2)` |
| `RV-3` | `I7` | `tests.test_carrier_figures`, then `Ran 1953` → `Ran 1930` in the note **and** the release record, restored | `Ran 27`, `OK`; planted `Ran 27`, `FAILED (failures=4)` |
| `RV-4` | `I7` carrier | `tests/test_v250_floor.py:9`, beside the AST census of `72b1cb0` and of this tree | the sentence reads "the twelve tests those closures add"; `1941 → 1953` is **+12**, matching the four modules' row counts |

| Id | Increment | Finding | Reproduction re-run here | Reservation |
| --- | --- | --- | --- | --- |
| `RV-5` (= tester's `TN-1`) | `I7` census and per-module figures | four census rows state readings this landing invalidated — `test_carrier_figures` 23, `test_design_asbuilt` 28, `test_design_checklist` 49, `test_web_providers` 32 — where the modules carry 27 / 31 / 52 / 34, and the paragraph above the table still says they "were re-read at this landing"; no row regenerates the note's per-module or census figures either (`ReleaseDocumentFigureTests` reads the release record only, and `FIGURE_PAIR` needs a space after the backticked module, so `` `test_x` \| 23 OK `` cannot match) | `/usr/bin/python3 -m unittest tests.test_carrier_figures` → `Ran 27`, `OK`; `…test_design_asbuilt` → `Ran 31`; `…test_design_checklist` → `Ran 52`; `…test_web_providers` → `Ran 34`; the tester's `999 OK` plant leaves `tests.test_carrier_figures tests.test_release_docs tests.test_v250_floor` `Ran 51`, **`OK`** | `RS-354` |
| `RV-6` (= tester's `TN-2`, `TN-3`) | `I7` carrier | two sentences contradict the tree: this file's `RV-4` row says "no other word of that module changed" while `tests/test_v250_floor.py` moves `9 +/7 −` in three hunks, and the note's landing row says "`test_v250_floor.py`'s own literal (`FLOOR = 1953`)" while the module reads `FLOOR = contracts.SUITE_FLOOR` (`:54`) and pins the literal at `:84` | `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py` → `9 7`; `grep -n "FLOOR" tests/test_v250_floor.py` → `54:FLOOR = contracts.SUITE_FLOOR`, `84: self.assertEqual(FLOOR, 1953, …)` | — |

### Decisions of this step

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-381 | `I2b` is **accepted with reservations**: `RV-1` closes by a contract literal — `OLLAMA_MODEL_CELLS` — that the seeded fixture and the served body are each compared with through one `model_cell_problems()`, and the key swap reddens the shipped row | `RD-279`/`RD-376`: an expectation read out of the module under test cannot fail; two comparisons now stand against one literal, and neither reads the renderer | — | — (closes `RS-340`) |
| RD-382 | `I5` is **accepted with reservations**: `RV-2` closes by reading the record's first fence, resolving its eight labels against `server.ROUTE_TABLE`, and holding the index's nine rows and markers to `AS_BUILT_PAGES` | both of the previous review's plants now redden shipped rows, re-run here and by the tester; `RS-338`, `RS-348` and `RS-272` stand | — | — (closes `RS-341`) |
| RD-383 | `I7` is **not accepted** (`RV-5`, `RV-6`): the census table states four readings the tree contradicts and no row regenerates the note's per-module figures, and two carrier sentences state as done what the diff does not support | `L1`/`L16`: a figure that cannot regenerate is the class `RV-3` was returned for, and a claim the same commit contradicts is the class `RV-4` was returned for. Both are one-row fixes in the documents, so the implement step closes them | — | `RS-354` |
| RD-384 | `RV-3` and `RV-4` **close**: the gate figure is regenerated in both documents at the floor and reddens when lowered, and the delta word matches the census | re-run here (`FAILED (failures=4)` on the lowered figure) and independently by the tester, including a single-document plant that reddens that document alone | — | — (closes `RS-342`, `RS-343`) |
| RD-385 | Every increment the validation or the previous review accepted keeps its verdict (`RD-314`, `RD-327`, `RD-328`, `RD-345`, `RD-351`, `RD-356`, `RD-369`, `RD-373`); nothing accepted is re-failed and no product byte changed at this landing | `git diff --name-only 72b1cb0..HEAD` holds no `orchestration/`, `spec/`, `old_spec/` or `agents/` path, so no accepted behaviour was disturbed; the gate reads `Ran 1953`, `OK (skipped=6)`, exit 0 | — | — |
| RD-386 | The `tester`'s `TN-2` and `TN-3` are folded into `RV-6` and returned with `RV-5`; its `TN-4` (gate timing) stays an observation | the two claim-accuracy rows are one-line corrections in this run's own documents, and `L16` sends a fixable defect back rather than recording it; `RS-349` already carries the timing as a sample | — | `RS-349` |
| RD-387 | The ITSO verdict is **re-issued at the unchanged blob**, still **issued and withheld**: one **Critical** (`IS-25-01`, `pip 26.2.1`), one **High** (`IS-25-03`, the `nt` endpoint), two **Medium** (`IS-25-02`, `IS-25-04`) | the authority did not move (`2d27b805…f192` / 4702, `pinned`, `PINNED_COMMIT = 9d3c7fb`) and no dependency declaration changed, so the verdict issued at that blob still describes the tree. In `dev` a withheld verdict blocks nothing (`agents/team_lead.md` rule 10, `agents/itso.md` §3) | Should the next run mint `R-A-61`…`R-A-63` at its first amendment write, so the `nt` endpoint, the peer precondition and the audit row stop being review findings? Recommended: yes, first item of the next run | `RS-344`, `RS-345`, `RS-351`, `RS-352`, `RS-353` |
| RD-388 | `IS-25-09` **closes**: every mandatory source of `agents/itso.md` §1 answered at this commit and CISA KEV membership of the three CVEs is verified absent; the OSV gap on `pip 26.2.1` becomes `RS-353` | an unconsulted source is not a clean source, and a source that answers "clean" where NVD says otherwise may not stand alone | — | `RS-346` (evidence limb closed), `RS-353` |
| RD-389 | This step writes the review note and this section alone; the two returned defects go back to implement with their reproductions | a write under `spec/`, `old_spec/` or `orchestration/` in a review step would move the authority blob and void the verdict just re-issued; both findings are document rows, so no such write is needed | — | — |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-351 | `pip==26.2.1` is lock- and hash-pinned while the `certifi` wheel inside it carries the compromised eMudhra/emSign roots; the mitigation is the interpreter denylist, present on the gate interpreter (3.14.10) and absent on the census interpreter (3.11.16) | developer + itso | the lock is regenerated at `pip ≥ 26.2.2` and the gate re-run beside it, **or** a time-bound acceptance names every interpreter allowed to run `pip install --require-hashes` |
| RS-352 | `setuptools 84.2.1` sits inside `CVE-2026-145817`, no fixed release exists, and the artefact is in no lock | developer + primary thread | a release above 84.2.1 exists **and** the floor is hash-pinned, **or** a time-bound acceptance is recorded |
| RS-353 | OSV answers `0` vulnerabilities for `pip 26.2.1` while NVD and PSF confirm affectedness, so one source may not stand alone | itso (feeds) | OSV carries the record, **or** the multi-source cross-check becomes the standing review rule |
| RS-354 | the note's per-module and 3.11.16 census figures are regenerated by no row, and four of them were stale at `a0b55f8` (`RV-5`) | tester + note owner | one row compares each census reading with the module it names **or** the table states the commit each row was measured at, and a changed digit reddens |
| RS-355 | the tester's profile §1 mutation-testing and ≥80 % coverage targets are unevidenced for this release: no mutation run and no coverage measurement at any landing | tester | a mutation run over the changed modules turns surviving mutants into rows, **and** a coverage reading is taken on the changed modules |

`RS-340`, `RS-341`, `RS-342` and `RS-343` **close**: each defect's own
reproduction is re-run here and independently by the `tester`, and each plant
reddens a shipped row. `RS-344`…`RS-350`, `RS-301`, `RS-325`, `RS-336`, `RS-337`
and `RS-338` are carried unchanged.

Readings this step took itself (`L17`): the full gate at `a0b55f8` — `Ran 1953`,
`OK (skipped=6)`, exit 0 in 199.259 s (one sample; the tester's own two runs read
197.245 s and 190.827 s, `RS-349`); the AST census — **1953 over 70 modules**
against **1941** at `72b1cb0`, `+12` over the four modules of the table above; the
authority triple — `2d27b805…f192` / 4702, `pins.verdict()` = `pinned`,
`PINNED_COMMIT = 9d3c7fb`; the specification gate — `Ran 121`, `OK`
(44 + 23 + 6 + 21 + 27); the six modules the closures own — `34 / 27 / 52 / 31 /
74 / 3`; the census interpreter's four re-read rows — `27 / 52 / 31 / 34`; the
finding-id sets — 21 / 21 / 21; and the four plants of the table above.

No secret is recorded here, and none is committed.

---

## 3l. The second review's two carrier defects closed: `RV-5`, `RV-6`

Implemented on this branch from the second review's return at `a0b55f8` (its note
committed at `e6658f8`, `RD-383`), phase `dev`. Both findings sit inside `I7`'s
acceptance cell and both are one-row document fixes, so the implement step closes
them (`L16`); nothing the validation or either review accepted is re-failed
(`RD-351`, `RD-373`, `RD-385`). **Two `def test_` rows were added; no
`orchestration/`, `spec/`, `old_spec/` or `agents/` byte changed, and no secret is
recorded or committed.** Each finding is re-run here rather than taken on report
(`L17`), and the plant reddens the **shipped** row, not only a copy of it.

| Finding | Reproduction re-run here | Reading at this tree |
| --- | --- | --- |
| `RV-5` (`I7` census and per-module figures) | `.venv/Scripts/python.exe -m unittest tests.test_carrier_figures`, then the tester's own plant — `` \| \`test_carrier_figures\` \| 29 OK \| `` → `999 OK` and `` \| \`test_web_providers\` \| 34 OK \| `` → `999 OK` — in a throwaway tree outside the repository (`/mnt/c/DEV/plants-impl16/lead`), then `tests.test_carrier_figures` there | the shipped run reads `Ran 29`, `OK` at that landing (`33` after this landing's four rows), and the four returned rows now carry the commit each previous value belongs to (`72b1cb0`: 23 / 28 / 49 / 32) (23 / 28 / 49 / 32 at `72b1cb0`, `27 / 31 / 52 / 34` at `a0b55f8`); **the plant reddens the shipped row**: `Ran 29`, `FAILED (failures=2)` on `CensusTableFigureTests.test_every_count_the_census_table_states_is_its_module_s_census`, `29 != 999` and `34 != 999`. The tester's own command also named `tests.test_release_docs`, which is left out here because its `ChangelogTests` row shells out to `git log` and no tree without `.git` can answer |
| `RV-6` (`I7` carrier) | `grep -n "no other word" docs/tasks/orchestrator-gui-v2.5.0.md`; `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py`; `grep -n "FLOOR" tests/test_v250_floor.py` | the "no other word" sentence is gone: the note's `RV-4` row states the `9 +/7 −` over three hunks and both rewritten docstring paragraphs; the landing row names `self.assertEqual(FLOOR, 1955, …)` beside `FLOOR = contracts.SUITE_FLOOR`, by declaration rather than by line; `Ran 3`, `OK` |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-390 | `RV-5` is closed by the **comparing** branch of `RS-354`'s reopen condition, not the labelling one: `CensusTableFigureTests` parses every counted row of the note's census table and compares it with the module's own `def test_` census | a commit label on a row states where a figure came from, never whether it is still true; the comparison reddens on the tester's `999 OK` plant, which the note's table previously could not do at all (`FIGURE_PAIR` needs a space after the backticked module, so `` \| \`test_x\` \| 23 OK \| `` could not match) | — | — (closes `RS-354`) |
| RD-391 | The four returned rows now state `29 / 31 / 52 / 34`, and each cell also names the commit its previous value belongs to (`72b1cb0`: 23 / 28 / 49 / 32) | `L8`: a census row must enumerate what it measured; the pair makes the correction auditable instead of replacing one unverifiable number with another. `test_carrier_figures` reads 29, not 27, because this attempt's own two rows land in it | — | `RS-356` |
| RD-392 | `RV-6`(a) is fixed where the sentence actually lives: the note's `RV-4` row (`docs/tasks/orchestrator-gui-v2.5.0.md:196`), not the register the review cited (`:745`, an empty line in this file) | the defect is real and the citation is off by one table; the sentence is corrected in the file that carries it, and both the review's `RV-6` row below and this decision name where it was | — | — |
| RD-393 | `RV-6`(b) is fixed by naming both halves of the floor: the assignment `FLOOR = contracts.SUITE_FLOOR` and the independent literal `self.assertEqual(FLOOR, 1955, …)`, both named by declaration, because the line numbers this row first carried (`:54`, `:84`) were stale at the commit it describes (`RV-9`) | the figure was right and the description wrong; the pair is what makes the floor two-declaration (`RD-279`) instead of one number compared with itself | — | — |
| RD-394 | The floor rises 1953 → **1955** in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s independent literal, `SUITE_HISTORY` gains 1953, and both documents state `Ran 1955` as their highest reading | two rows are added and `RD-291` asserts the floor on the gate interpreter only; without the rise a reviewer could delete either row silently, which is the class `RV-3` exists for | — | — |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-356 | the per-module `before → after` deltas of the earlier landings (`test_web_providers` 32 → 34, `test_carrier_figures` 23 → 27, …) are historical claims no row replays: the new row reads the census table as it stands, not the delta each landing recorded | tester + note owner | a row recomputes a landing's delta from `git show <rev>:tests/` **or** each cell names the two commits it compares |
| RS-354 | **closes**: the note's census table is now regenerated row by row against the module each names, and a changed digit reddens a shipped row (plant `FAILED (failures=2)`) | — | — |
| RS-351, `RS-352`, `RS-353`, `RS-355` | carried unchanged: this landing regenerates no lock, holds no fixed `setuptools` release, consults no new feed and runs no mutation or coverage measurement | as each names | each row's own condition |
| `RS-344`…`RS-350`, `RS-301`, `RS-325`, `RS-336`, `RS-337`, `RS-338` | carried unchanged: this landing writes no `orchestration/` byte and moves no authority blob | as each names | each row's own condition |

### The document contributions this step hands over

- **Task-note owner** (`docs/tasks/orchestrator-gui-v2.5.0.md`): the subsection
  "The second review at `a0b55f8`: two carrier defects, closed here", its
  two-finding table with each reproduction and reading, the second review's own
  readings (`Ran 1953` in 199.259 s, census 1953, module rows 27 / 31 / 52 / 34),
  the corrected 3.11.16 census rows with the commit each previous value held at (`72b1cb0`), the
  corrected floor sentence, and one landing row in the verification table.
- **Documentalist** (`docs/releases/v2.5.0.md`): the discover row's `Ran 1955`
  and `SUITE_FLOOR = 1955`, its timing sample, the specification-gate row's
  `test_carrier_figures` 29, and the paragraph that names `RV-5` and `RV-6`, the
  row that now regenerates the census table, and the raised floor.
  `CHANGELOG.md` carries the same facts as one bullet under `Fixed`, and no
  `spec/` or `old_spec/` write is involved.

### What this attempt closes and what it leaves

Closed by a control that exists and a plant that reddens, re-run at this tree:
`RV-5` (with `RS-354`) and `RV-6`. Left open with their owners: `RS-351`…`RS-353`,
`RS-355`, this attempt's `RS-356`, and the carried `RS-344`…`RS-350`, `RS-301`,
`RS-325`, `RS-336`, `RS-337`, `RS-338`. The ITSO verdict issued at the unchanged
blob (`2d27b805…f192` / 4702, pin `9d3c7fb`) stays **issued and withheld** and
blocks nothing in `dev` (`RD-387`). Readings this step took itself: the full gate
— `Ran 1955`, `OK (skipped=6)`, exit 0 in **202.5 s** (one sample,
`RS-349`); the AST census — **1955 over 70 modules** (70 modules, none added or
removed); the four re-read 3.11.16 rows — `29 / 31 / 52 / 34`; and the plant of
the table above, `Ran 29`, `FAILED (failures=2)`.

No secret is recorded here, and none is committed.

## 3m. The third review at `3e0beb8`: two closures, three fresh carrier defects

Judged read-only at `3e0beb8afb380ad21eaf0d72beef5b96a8c39fc5` (landing
`e6658f8..3e0beb8`), phase `dev`, note
`docs/plans/run-0f551bf6afd1-review-3.md`. `RV-5` and `RV-6` **close** on their own
reproductions, re-run by this step, by the tester and by the ITSO. The corrections
they shipped carry **three carrier defects of the same class** — a reading
attributed to the wrong commit (`RV-7`), a floor citation this landing's own `+3`
docstring lines moved (`RV-9`), and three sentences the tree contradicts (`RV-8`).
Each is one edit in a file that step already writes, so `L16` returns `I7`;
nothing accepted by the validation or by either review is re-failed. **No
`orchestration/`, `spec/`, `old_spec/`, `agents/` or `tests/` byte was written by
this step, and no secret is recorded or committed.**

| Finding | Reproduction re-run here | Reading at this tree |
| --- | --- | --- |
| `RV-5` (`I7` census and per-module figures) | `-m unittest tests.test_carrier_figures` in a throwaway tree; then `` \| `test_carrier_figures` \| 29 OK \| `` → `27 OK` and `` \| `test_web_providers` \| 34 OK \| `` → `32 OK` (`/mnt/c/DEV/plants-review17/plant-a`), and, in the other direction, one test method deleted from `tests/test_design_checklist.py` (`plant-b`) | shipped: `Ran 29`, `OK`; the table's 42 counted rows equal the `ast` census of their modules and the 3.11.16 runner's own readings. Plant A: `Ran 29`, **`FAILED (failures=2)`**, `29 != 27` and `34 != 32`. Plant B: **`FAILED (failures=1)`**, `51 != 52`. Both directions redden the shipped row |
| `RV-6` (`I7` carrier) | `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py`; `git grep -n "no other word" 72b1cb0 a0b55f8 -- docs/`; `grep -n FLOOR tests/test_v250_floor.py` | `9 7` over three hunks; the sentence is in force nowhere (it lived in the note at `:194`, not in the register at `:745`, which is an empty line there — the previous review's citation was wrong and `RD-392` diagnoses it correctly); the floor is a pair. **The citation it ships is stale — `RV-9`** |
| `RV-3` regression after the floor rose | `-m unittest tests.test_carrier_figures.GateFigureTests` in `plant-c` with `Ran 1955` → `Ran 1930` in the release record | clean `Ran 4`, `OK`; plant **`FAILED (failures=2)`**, `1930 != 1955` — the earlier closure still holds at the raised floor |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-395 | `RV-5` closes on the **comparing** branch and on a wider measurement than it asked for: the 42 counted rows were read against the `ast` census of their modules *and* against a fresh 70-module 3.11.16 run, and both plants (note digit, module deletion) redden the shipped row | the finding asked for rows that regenerate; a control that only reddens one way would still let a test be deleted silently, which is the class `RV-3` exists for | — | — (closes `RS-354` for the rows it names) |
| RD-396 | `RV-6` closes, and the previous review's own `RV-6`(a) citation is corrected in the note: the sentence was `docs/tasks/orchestrator-gui-v2.5.0.md:194` at `a0b55f8`, not `docs/tasks/run-0f551bf6afd1-decisions.md:745` | a review that returns a wrong location has not proved its own defect; the defect was real and the register must not carry the mis-citation forward as fact | — | — |
| RD-397 | `RV-7` is returned: the pre-correction census readings (`23 / 28 / 49 / 32`) are said to have held "at `a0b55f8`" in ten sites, where they held at `72b1cb0` (`27 / 31 / 52 / 34` at `a0b55f8`) | the exact class `RV-5` was returned for — a figure whose commit is wrong — introduced by the correction and checkable in one command; the release record's own row is accurate and stays | — | — |
| RD-398 | `RV-8` is returned as three low, one-edit sentences: "one sample" carrying two timings; the release record naming the register for a sentence the register never carried; the "`BLK-` identifier instead of a number" claim contradicted by the `test_orchestration_sandbox` row | each states something the tree does not support, and each is fixable in the documents this step is already editing; leaving them would make the fourth review's carrier audit repeat the third's | — | — |
| RD-399 | `RV-9` is returned: the floor is cited at `:54`/`:84` in six places where this landing's own `+3` docstring lines put it at `:57`/`:87`; the two **historical** citations (`:189`, `:245`) were correct at `a0b55f8` and stay | the figure was right and the citation is what `RV-6` was about; a citation that does not reproduce is the same defect one notch down, and the fix is two digits or a declaration name | — | `RS-358` |
| RD-400 | the census table's **28 non-pass rows** and its **unpinned row set** are carried as `RS-357` and `RS-360`, not returned | they are missing controls, not false statements: the table's own paragraph claims only the counted rows, and its only over-claim about them is `RV-8`(c), which is returned. A control that must be designed belongs to the tester's backlog, not to a carrier return | — | `RS-357`, `RS-360` |
| RD-401 | `I7` is **not accepted** at `3e0beb8`; `P0`, `I1`, `I2a`, `I2b`, `I3`, `I4a`, `I4b`, `I5` and `I6` keep their verdicts unchanged | every figure the release states is true; what fails is three sentences about how they were obtained, all fixable in the increment that owns them (`L16`) | — | — |
| RD-402 | the ITSO verdict is **re-issued at the unchanged blob and withheld** (`2d27b805…f192` / 4702, pin `9d3c7fb`): `IS-25-01` Critical, `IS-25-03` High, `IS-25-02`/`IS-25-04` Medium, `IS-25-09` re-opened on an unreachable source, `IS-25-10` Low new | no product byte moved, so the verdict describes this tree; `agents/team_lead.md` rule 10 and `agents/itso.md` §3 make it block nothing in `dev` | — | `RS-359` |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-357 | the census-table control reads 42 of the table's 70 rows; the 28 that record `import error` or `failures=N` — including `test_web_security failures=8` — are read by nothing, so a false `N OK` beside a standing failure sentence reddens no shipped row (`IS-25-10`) | tester + note owner | a row compares every row of the table, including the `failures=N` rows against a census run and their cause column, **or** the note states a pass only where the number is that outcome |
| RS-358 | the landing's floor citations (`:54`/`:84`) are three lines stale at `3e0beb8` (`:57`/`:87`), tracked as **`RV-9`** | note owner + documentalist + register owner | the six sites name the declaration or the corrected lines, and a row reads them |
| RS-359 | the CISA KEV feed and catalogue page were refused at this consultation (`03:10:06Z`, `03:10:19Z`), so KEV membership of the three CVEs is unverified at this commit; `IS-25-09`'s evidence limb does not re-close | itso (feeds) + primary thread | the KEV feed answers at a reviewed commit and the three CVEs are checked in it, **or** an equivalent first-party source is authorised |
| RS-360 | the census table's row **set** is not pinned: deleting `test_web_read_api`'s row leaves `Ran 53`, `OK`, and a module added without a row would read as complete | tester + note owner | a row compares the table's module set with `sorted(TESTS_DIR.glob("test_*.py"))` |
| RS-354 | **closes for the rows it names** (42 of 70; a changed digit and a deleted test both redden); its two limits are `RS-357` and `RS-360` | tester + note owner | as `RS-357` / `RS-360` |
| RS-353 | **closes**: OSV now carries `CVE-2026-133949` with `26.2.1` in `versions` and `introduced 0 → fixed 26.2.2`, so the "OSV answers 0" premise no longer holds; the multi-source cross-check stays the standing rule | itso (feeds) | — |
| RS-351, `RS-352`, `RS-355`, `RS-356`, `RS-344`…`RS-350`, `RS-301`, `RS-325`, `RS-336`, `RS-337`, `RS-338` | carried unchanged: this landing regenerates no lock, holds no fixed `setuptools` release, runs no mutation or coverage measurement, replays no historical delta and writes no `orchestration/` byte | as each names | each row's own condition |

### The document contributions this step hands over

- **Task-note owner** (`docs/tasks/orchestrator-gui-v2.5.0.md`): a paragraph naming
  this review and its SHA; `RV-5` and `RV-6` re-confirmed with their
  reproductions; the three returned rows `RV-7`, `RV-8`, `RV-9` with the corrected
  readings (`72b1cb0` for `23 / 28 / 49 / 32`, `:57`/`:87` for the floor, "two
  samples" for `202.5 s` and `197.6 s`); this review's one gate sample
  (`231.453 s`, beside a 70-module census on the same host).
- **Documentalist** (`docs/releases/v2.5.0.md`): its `RV-5` row is accurate and
  stands; its `RV-6` row must stop naming the register, and its floor citation
  must read `:57`/`:87`. `CHANGELOG.md` carries `RV-7` and `RV-9` in its bullet.
- **Tester** (`tests/test_carrier_figures.py`): `RS-357` and `RS-360` are the two
  controls its own audit named.

### Readings this step took itself

The full gate — `Ran 1955`, `OK (skipped=6)`, exit 0 in **231.453 s** (one sample,
beside a 70-module census on the same host, `RS-349`); the AST census — **1955
over 70 modules**; the note's census table — **42 counted rows parsed, 0
mismatches**, against a fresh 3.11.16 run of all 70 modules (`42` green, `22`
import errors, `6` modules with `25` runtime failures); the specification gate —
`Ran 123`, `OK` (`44 + 23 + 6 + 21 + 29`); the authority blob —
`2d27b805…f192` / 4702, `pinned`, pin `9d3c7fb`; the landing's scope — 7 files,
`+238 −32`, **no byte** under `orchestration/`, `spec/`, `old_spec/` or `agents/`;
and three plants, `FAILED (failures=2)` / `FAILED (failures=1)` /
`FAILED (failures=2)`.

No secret is recorded here, and none is committed.

## 3n. Validation of `v2.5.0` at `8577345`: nine increments stand, `I7` returned

Validated read-only at `85773451d01705ff8fa75e48ce3459b626966526` on
`task/orchestrator-gui-v2.5.0`, phase `dev`, gate interpreter
`.venv/Scripts/python.exe` **3.14.10**, census `/usr/bin/python3` **3.11.16**,
`git status --porcelain` empty before and after. **No `orchestration/`, `spec/`,
`old_spec/`, `agents/` or `tests/` byte was written by this step**: it reads the
ten increments, their task note and their version document, and returns what
does not reproduce. No secret is recorded here, and none is committed.

The **spec gate** (`agents/team_lead.md` rule 11) has nothing to gate:
`git diff --name-only e88590f HEAD -- spec/ old_spec/` is empty, so no
specification moved since the previous validate (§3g) and this phase runs on the
same blob — `2d27b805…f192` / 4702 lines, `pins.verdict()` = `pinned`, pin
`9d3c7fb`. The gate suites were re-run anyway: `Ran 126`, `OK`.

### Readings this step took itself (`L17`)

| Reading | Command | Result |
| --- | --- | --- |
| Full gate | `.venv/Scripts/python.exe -m unittest discover -s tests` | `Ran 1955`, `OK (skipped=6)`, exit 0, **200.122 s** (one sample, `RS-349`) |
| Floor, census, runner | `-m unittest tests.test_v250_floor`; `contracts.SUITE_FLOOR = 1955` | `Ran 3`, `OK` — 1955 = 1955 = 1955 = the runner's `Ran` |
| Specification gate | `test_spec_truthup` `test_spec_blob_pin` `test_spec_authority` `test_release_docs` `test_carrier_figures` `test_v250_floor` | `Ran 126`, `OK` (`44 + 23 + 6 + 21 + 29 + 3`) |
| Pin and blob | `pins.py`, `git show <rev>:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l` | `pinned`, `2d27b805…f192` / 4702, `PINNED_COMMIT = 9d3c7fb`; the four pin rows regenerate (`c0f48f4` `7e5988f4…`/4554, `7a30598` `e3c5db54…`/4662, `6541d59` `6020f2fd…`/4674, `9d3c7fb` `2d27b805…`/4702) |
| Increment suites | each module by name | `test_web_runtime` 23 (4 skips), `test_web_server` 46, `test_orchestration_heartbeat` 5, `test_web_usage` 45 (1 skip), `test_web_service` 74, `test_web_providers` 34, `test_web_transcript` 32, `test_orchestration_choices` 21, `test_web_choices` 7, `test_web_pages` 39, `test_web_launch` 17, `test_web_themes` 12, `test_web_hygiene` 42, `test_web_limbs` 14 (1 skip), `test_design_checklist` 52, `test_design_asbuilt` 31 — every one `OK`, every one the figure its record states |
| Census interpreter | `/usr/bin/python3 -m unittest tests.test_carrier_figures` | `Ran 29`, `OK` — a census, never a verdict (`BLK-GATE-CENSUS`, `RS-271`) |
| Tree since the previous validate | `git diff --name-only e88590f HEAD` | `CHANGELOG.md`, seven files under `tests/`, and `docs/`; **no `orchestration/` byte** |

### Criteria, one row per increment

An increment already accepted in `dev` keeps that verdict for what it was
accepted on; a criterion that does not reproduce here is a new finding, and a
defect the implement step can fix keeps its increment open (`L16`).

| Increment | Status | Evidence at `8577345` | Gap |
| --- | --- | --- | --- |
| `P0` | met | `test_spec_truthup` 44 green at the pinned blob; `S1-42`…`S1-46` at `old_spec/acpgen_and_monitor.spec:4061-4093`; `LAST_S1_ITEM = 48`; `pins.verdict()` = `pinned` | — |
| `I1` | met with reservations | `test_web_runtime` 23 + `test_web_server` 46, `OK (skipped=4)`; `ServiceThread` at `orchestration/bridge.py:1328` with `start`/`stop`, `Heartbeat` at `state.py:1240` | `RS-276`, `RS-277`, `RS-313` (host limbs) |
| `I2a` | met | `VF-1`/`RF-21` closed: `tests/test_web_service.py:1108-1111` asserts **set equality** both ways, `test_web_service` 74 and `test_web_usage` 45, `OK` | `RS-330` (carried) |
| `I2b` | met with reservations | `VF-4` closed: `contracts.OLLAMA_MODEL_CELLS` at `tests/support/contracts.py:45`, `test_web_providers` 34; `VF-5` closed: the five web-action sentences in `test_design_checklist` 52 | `RS-333`, `RS-336`, `RS-337` |
| `I3` | met with reservations | `test_web_transcript` 32; `orchestration/web/document.py` present; the run page, transcript page and plan answer their rows | `RS-281` |
| `I4a` | met with reservations | `test_orchestration_choices` 21; `CHOICE_COLUMNS` at `orchestration/state.py:65`, `validate_choice`/`resolve_choices` at `:219`/`:242`; a half-migration is refused at `:443-444` | `RS-295`, `RS-303`, `RS-319` |
| `I4b` | met | `test_web_choices` 7, `test_web_pages` 39; six headers over six cells and every `<label for>` resolved | — |
| `I5` | met with reservations | `test_web_launch` 17; `VF-6` closed: `docs/design/as-built/launch-surface.md` exists and `AS_BUILT_PAGES` reads nine in `tests/test_design_asbuilt.py:50`, `test_design_asbuilt` 31 | `RS-338`, `RS-348` |
| `I6` | met with reservations | `test_web_themes` 12 and `test_web_hygiene` 42; ten `[data-theme]` blocks in `orchestration/web/assets/app.css` | `RS-336`, `RS-337` |
| `I7` | **not met** | the release record's figures regenerate (gate 1955, spec gate 126, the twelve increment suites), the pin table equals `pins.py` and the blob, the census table's 42 counted rows equal their modules — but the corrections it shipped state a wrong commit in ten sites, a stale line citation in six, and three sentences the tree contradicts | `RV-7`, `RV-8`, `RV-9`; `RS-357`, `RS-358`, `RS-360`, `RS-361` |

### Version-document and task-note evidence for the approved scope

| Document | What it must carry for the approved scope | Reading here |
| --- | --- | --- |
| `docs/releases/v2.5.0.md` | the delivered scope, a verification table whose rows regenerate, the review findings and the known limitations | the gate row reads 1955 (the floor), the specification-gate row reads `44 / 23 / 6 / 29 / 16 / 21`, the increment row reads `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 / 74 / 52 / 31` — **every one of those twelve was re-collected here and matches**; its `RV-5` row is accurate and stays. It carries two of the three returned defects: the floor citation (`RV-9`, its `:95`) and the register attribution (`RV-8`(b), its `:124-125`) |
| `docs/tasks/orchestrator-gui-v2.5.0.md` | one deliverable table, the pin table, the census table, a verification row per landing, the known limitations | the pin table's four rows regenerate from the four commits; the census table's 42 counted rows equal an `ast` census of their modules and the 3.11.16 runner (29 / 31 / 52 / 34 for the four rows `RV-5` named); 28 rows that record `import error` or `failures=N` are read by nothing (`RS-357`) and the row set is unpinned (`RS-360`). It carries all three returned defects |
| `CHANGELOG.md` | one entry per change under `[Unreleased]` | the `v2.5.0` entry carries the two landings; its `:116` repeats `RV-7` and its `:119-120` repeat `RV-9` |

### The three returned defects, re-run here rather than taken on report

| Finding | This step's command | Reading at this tree | Independent check |
| --- | --- | --- | --- |
| `RV-7` — the pre-correction census readings are attributed to the wrong commit | the `ast` census of `git show <rev>:tests/<module>.py` for the four modules at `72b1cb0`, `a0b55f8`, `3e0beb8` — the count `unittest` collects and `census_of` reads on disk; this row first named `grep -c 'def test_'`, which prints 31 at `3e0beb8` and 35 here for `test_carrier_figures` because two lines of that module mention `def test_` in prose (`RV-12`); `grep -n "at \`a0b55f8\`"` over the note, `CHANGELOG.md` and this register | `72b1cb0` → **23 / 28 / 49 / 32**; `a0b55f8` → **27 / 31 / 52 / 34**; `3e0beb8` → 29 / 31 / 52 / 34. **Ten sites** quote the first set as the state at `a0b55f8`: note `:222`, `:281-282`, `:322`, `:323`, `:324`, `:360`; `CHANGELOG.md:116`; this register `:857`, `:865`, `:885` | the `tester` reaches the same four censuses with `ast` and lists the same ten sites (eleven lines); the release record `:95` and `CHANGELOG.md:111-112` are the accurate halves |
| `RV-8` — three sentences the tree contradicts | `sed -n '246p'` of the note; `git grep -n "no other word" a0b55f8 -- docs/ CHANGELOG.md`; the census table's own rows | (a) `note:246`: "**one sample** … **202.5 s** and **197.6 s**, a spread of 4.9 s" — two timings and a spread are two samples, and `:245` says "two samples" for the same command; (b) `docs/releases/v2.5.0.md:124-125` names "the register's `RV-4` row", but the sentence lived at `note:194` and `git log -S` finds it in the register only from `e6658f8`, the review that quotes it; (c) `note:285-286`: "a row whose figure no command … regenerates carries its `BLK-` identifier instead of a number", against three of its own six failure rows that state a number with no `BLK-` id (`:342`, `:365`, `:367`) | the tester adds the second carrier of (b): this register contradicts itself at `:799` ("this file's `RV-4` row") and `RD-392` (`:934`, the note at `:194`), and the release record follows the wrong half |
| `RV-9` — the floor cited at `:54`/`:84` | `grep -n "FLOOR" tests/test_v250_floor.py`; `git show a0b55f8:tests/test_v250_floor.py \| grep -n FLOOR` | HEAD reads **`57:FLOOR = contracts.SUITE_FLOOR`** and **`87: self.assertEqual(FLOOR, 1955, …)`**; `a0b55f8` read `54`/`84` with the `1953` literal. **Six sites**: note `:223`, `:246`; `docs/releases/v2.5.0.md:95`; `CHANGELOG.md:119-120`; this register `:858`, `:867` | the tester measures the same six, and finds that `note:223`'s quoted `grep` transcript (`54:`/`84:` beside the `1955` literal) **reproduces at no commit** — `a0b55f8`'s line numbers with HEAD's value — so the fix keeps the transcript and verifies it at `a0b55f8` — `git show a0b55f8:tests/test_v250_floor.py \| grep -n "FLOOR"` prints `54:FLOOR = contracts.SUITE_FLOOR` beside `84: self.assertEqual(FLOOR, 1953, …)` — renumbering nothing (`RV-13`) |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-403 | `I7` is **not met** and goes back to implement; `RV-7`, `RV-8`, `RV-9` are re-confirmed here by this step's own commands and by the `tester`'s independent `ast` censuses | a defect the implement step can fix keeps its increment open (`L16`), and the three are one-edit document corrections in files that step already writes; nothing the earlier validate or either review accepted is re-failed (`RD-351`) | — | `RS-358` |
| RD-404 | the other nine increments keep their verdicts, and their suites were re-collected rather than trusted: `git diff --name-only e88590f HEAD` carries no `orchestration/` byte, so the code under them is the reviewed code | re-running a suite whose module did not move measures the same tree; the readings are recorded anyway so a later step can see they were taken (`L17`) | — | — |
| RD-405 | the version document is accepted as the evidence of the approved scope, with two of the three returns inside it: its figures regenerate and its `RV-5` row is accurate, while its floor citation and its register attribution are `RV-9` and `RV-8`(b) | the Documentalist owns it, and `L16` sends a fixable sentence back instead of recording it as a limitation | — | — |
| RD-406 | `RS-324` **closes**: the release document now names the `BLK-POSIX-MODE` and `BLK-AF-UNIX` limbs in a row of their own (`docs/releases/v2.5.0.md:90`, "named apart from the rows above") instead of inside a verified increment row | its reopen condition — "the skipped subtest is split out of the verified row" — is met at this tree | — | — (closes `RS-324`) |
| RD-407 | the tree's own census reading is used as a census only: `/usr/bin/python3` `Ran 29`, `OK` for `test_carrier_figures` | 3.11.16 fails 21 + 34 rows on this host by design (`RS-271`), so its numbers are counts and never a verdict | — | — |
| RD-408 | no question is put to the operator and nothing is escalated: the three returns are reversible document edits, their owners are this run's note and register writers, and `dev` blocks on neither a withheld verdict nor an advisory (`agents/team_lead.md` rule 10) | the choice this rule asks for is recorded here with its reason; nothing was bypassed that `prod` would keep (`RS-359` is the only security item and it is unchanged) | — | — |
| RD-409 | the handover to implement names the exact edits and forbids the blanket ones: `a0b55f8` → `72b1cb0` only where the value is `23 / 28 / 49 / 32`; `:54`/`:84` → the declaration names or `:57`/`:87` only in the six current-tense sites; the quoted `grep` transcript at `note:223` is removed rather than renumbered; `docs/releases/v2.5.0.md:95` and `CHANGELOG.md:111-112` are already right and must not be swept | a blanket search-and-replace would re-break the two historical citations (`note:189`, `note:245`) and the release record's accurate halves — the class the four earlier carrier rounds were returned for | — | — |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-361` | no row reads a document's **citation**: the eleven `RV-7` lines and the six `RV-9` lines are green in every suite, `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/` answered nothing at `8577345`, where this statement was written, and answers **three** lines at this landing — all inside `tests/test_carrier_figures.py`'s own docstrings and none inside a row (`RV-13`); the same gap covers durations (`202.5 s`, `197.6 s`, no row reads a timing) — four consecutive rounds have returned nine carrier defects of this one class | tester + note owner + register owner | one row resolves each `:NN` anchor a document cites for a named module against that module, **or** the documents name declarations instead of line numbers and state the commit a reading belongs to beside it — **met, closes at this landing** (`RD-427`): `CitationAnchorTests` resolves 68 anchors, the claim is dated, and §3q carries the three lines the grep answers |
| `RS-358` | carried unchanged: the six current-tense floor citations are two digits stale until implement lands `RV-9` | note owner + documentalist + register owner | the six sites name the declaration or the corrected lines, and a row reads them |
| `RS-357`, `RS-360` | carried unchanged: the census table's 28 non-pass rows are read by nothing, and its row set is not pinned | tester + note owner | each row's own condition |
| `RS-324` | **closes** (see `RD-406`) | documentalist | — |
| `RS-349`, `RS-301`, `RS-330`, `RS-333`, `RS-336`, `RS-337`, `RS-338`, `RS-348`, `RS-351`…`RS-356`, `RS-359`, `RS-344`…`RS-350`, `RS-325`, `RS-281`, `RS-295`, `RS-303`, `RS-319`, `RS-313`, `RS-276`, `RS-277`, `RS-271` | carried unchanged: this step writes no product, spec, test or dependency byte, so no condition it could meet has moved | as each names | each row's own condition |

### The handover this step leaves

- **Implement** (`I7` only): `RV-7` ten sites (`a0b55f8` → `72b1cb0` where the value
  is `23 / 28 / 49 / 32`), `RV-9` six sites (declaration names or `:57`/`:87`,
  and the `note:223` transcript removed), `RV-8` three sentences ("two samples",
  the note rather than the register, and the `BLK-` claim replaced by what the
  table does). Suites are the ones above; the gate floor stays `1955`.
- **Documentalist**: `docs/releases/v2.5.0.md:95` (floor citation) and `:124-125`
  (register attribution); `CHANGELOG.md:116` and `:119-120`. `:111-112` and the
  release record's `RV-5` row stay as they are.
- **Register owner**: `:799` and `RD-392` disagree about where the "no other word"
  sentence lived; `:857`, `:865`, `:885` carry `RV-7`, `:858` and `:867` carry
  `RV-9`.

---

## 3o. The second validation's three carrier defects, closed at this landing

Implemented at `d2d9555`, phase `dev`, on `task/orchestrator-gui-v2.5.0`; the
finding this step received is the validation's list, `I7` only. **Nine
increments keep their verdicts and are not re-failed here.** This landing writes
`tests/test_carrier_figures.py`, `tests/support/contracts.py`,
`tests/test_v250_floor.py`, the note, the release record, `CHANGELOG.md` and this
register. **No `orchestration/`, `spec/`, `old_spec/` or `agents/` byte was
written, the authority blob did not move (`2d27b805…f192` / 4702, pin `9d3c7fb`,
`pins.verdict()` = `pinned`), and no secret is recorded or committed.**

| Finding | Reproduction re-run here | Reading at this tree |
| --- | --- | --- |
| `RV-7` — the pre-correction census readings, ten sites | the `ast` census of `git show <rev>:tests/<module>.py` for `test_carrier_figures`, `test_design_asbuilt`, `test_design_checklist`, `test_web_providers` — the count `unittest` collects (`RV-12`: this row first named `grep -c 'def test_'`, which prints 31 and 35 for the first module from `3e0beb8` on because two of its lines mention `def test_` in prose); then `grep -n "a0b55f8"` over the note, `CHANGELOG.md` and this file | `72b1cb0` → **23 / 28 / 49 / 32**; `a0b55f8` → **27 / 31 / 52 / 34**; `3e0beb8` and this tree → **29 / 31 / 52 / 34** before this landing's four rows, **33 / 31 / 52 / 34** after. Every one of the ten sites now names the commit its value belongs to; no sentence says a `72b1cb0` reading held at `a0b55f8` |
| `RV-8` — three sentences the tree contradicts | `sed -n '246p'` of the note; `git show a0b55f8:docs/tasks/orchestrator-gui-v2.5.0.md \| grep -n "no other word"`; the census table's six failure rows | (a) two timings are now **two samples**; (b) the sentence lived in the note at `:194` at `a0b55f8`, not in this register at `:745`, and the release record now says so; (c) the paragraph states what the table does, and `test_orchestration_sandbox` (`failures=3`, `RS-271`) is a row it measures |
| `RV-9` — the floor cited at `:54`/`:84`, six sites | `grep -n "FLOOR" tests/test_v250_floor.py`; `git show a0b55f8:tests/test_v250_floor.py \| grep -n "FLOOR"`; `git show 3e0beb8:tests/test_v250_floor.py \| grep -n "FLOOR = \|self.assertEqual(FLOOR,"` | this tree reads `:61` and `:91`, `3e0beb8` reads `:57`/`:87`, `a0b55f8` reads `:54`/`:84` — every move a paragraph above the declarations. The six current-tense sites now name `FLOOR = contracts.SUITE_FLOOR` and `self.assertEqual(FLOOR, 1959, …)` and cite no line |

The two rows this landing adds, and their plants, run here:

- `tests/test_carrier_figures.FloorCitationTests` — `Ran 2`, `OK`; the plant
  replaces the quoted assignment with `FLOOR = 1953` and the quoted number with a
  floor the tree does not assert, and both redden the shipped comparison.
- `tests/test_carrier_figures.CitationAnchorTests` — `Ran 2`, `OK`; it resolves
  **68** anchors across the note, the release record, this register and
  `CHANGELOG.md`, and its plant moves the note's
  `tests/test_web_service.py:1108-1111` anchor past that module's last line.

Readings this step took itself: the full gate `Ran 1959`, `OK (skipped=6)`, exit 0
in **228.742 s**, **200.420 s** and **202.667 s** (three samples of one
command, a range of 200.420–228.742 s, no bound claimed: `L6`); the AST census **1959 over 70 modules**; the
specification gate `Ran 143`, `OK` (`44 + 23 + 6 + 33 + 16 + 21`).

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-410 | `RV-7` closes by naming the commit each reading belongs to, in all ten sites — `72b1cb0` for `23 / 28 / 49 / 32`, `a0b55f8` for `27 / 31 / 52 / 34`, `3e0beb8` for `29 / 31 / 52 / 34` — rather than by a blanket replacement of one string | the handover forbids the blanket edit because `27 / 31 / 52 / 34` and every later reading of the same modules legitimately name `a0b55f8`; a site that states both commits is auditable where a replaced one is not | — | — |
| RD-411 | `RV-9` closes by the **declaration** branch of its own condition, not by re-aiming two digits: `FLOOR = contracts.SUITE_FLOOR` and `self.assertEqual(FLOOR, 1959, …)`, and no line number at the six current-tense sites | the numbers moved twice in one run (`:54`/`:84` → `:57`/`:87` → `:61`/`:91`), each time because a paragraph landed above them; a line is the wrong home for this citation, and the declaration is the text a reader needs anyway | — | closes `RS-358` |
| RD-412 | `RV-8` closes in its three sentences, the third by stating what the census table does: a row the note does not measure carries its `BLK-` id, and a row it measures states its reading with the reservation that owns the cause | the `BLK-` sentence claimed a uniformity the table never had; the replacement describes the six failure rows as they are, without weakening the `L8` rule it was defending | — | — |
| RD-413 | the class is armed with two rows rather than with a promise: `FloorCitationTests` holds the two documents to the module's own declarations and plants `RV-6`'s stale quote, and `CitationAnchorTests` resolves every `module.py:NN` anchor the four documents state against the module it names and plants a moved anchor | four rounds have returned nine defects of this class and `RS-361` records why: no row read a citation. A figure is a row here, and a citation is a figure | — | closes `RS-361` |
| RD-414 | the floor rises 1955 → **1959** in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s independent literal, `SUITE_HISTORY` gains 1955, `test_carrier_figures` reads 33, and both documents state `Ran 1959` as their highest reading | `RD-394`'s rule: a landing that adds rows raises the floor to its census, or a reviewer can delete them silently. 1959 is the AST census of `def test_` on disk and the runner's own `Ran` at this landing | — | — |
| RD-415 | the two rows read an anchor's **existence**, not its meaning, and the note and this register say so in place | the honest limit is part of the control: `:54` existed and held `GATE_INTERPRETER = "3.14"`, so a resolver of existence alone would not have caught `RV-9`; the floor's own sites are therefore held to their declarations, and the gap is `RS-363` | — | `RS-363` |
| RD-416 | nothing is escalated and no question is put to the operator: the three returns are reversible document edits plus two test rows, and `dev` blocks on neither a withheld verdict nor an advisory (`agents/team_lead.md` rule 10) | rule 10's condition is met: every finding is either fixed here or carried as a reservation with an owner and a reopen condition, and the ITSO verdict stays issued and withheld at the unchanged blob (`RD-347`, `RD-402`) | — | — |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-358` | **closes**: the six current-tense floor citations name the two declarations and cite no line, and `FloorCitationTests` reads them back from the module with its plant | note owner + documentalist + register owner | — |
| `RS-361` | **closes for the class it names**: `CitationAnchorTests` resolves all 68 `module.py:NN` anchors the four documents state, and the floor's six sites name declarations instead of lines; the duration limb is split out as `RS-362` | tester + note owner + register owner | — |
| `RS-362` | no row reads a **duration**: the note's, this register's and the release record's timings are samples and every one says so, but a changed sample reddens nothing (`RS-349` carries the missing bound) | tester | a row bounds a timing with its samples and measured range, or reads each stated timing against a recorded run log |
| `RS-363` | a **bare** `:NN` anchor names no module, so `CitationAnchorTests` does not resolve it: the note's two historical sites (`:189`, `:245`) and several rows of this register cite bare lines that were correct at their own commit and can drift unread | note owner + register owner | each bare anchor states the commit it belongs to beside it, or the row widens to bare anchors read against that commit |
| `RS-357`, `RS-360` | carried unchanged: the census table's 28 non-pass rows are read by nothing and its row set is not pinned | tester + note owner | each row's own condition |
| `RS-324`, `RS-349`, `RS-301`, `RS-330`, `RS-333`, `RS-336`, `RS-337`, `RS-338`, `RS-348`, `RS-351`…`RS-356`, `RS-359`, `RS-344`…`RS-350`, `RS-325`, `RS-281`, `RS-295`, `RS-303`, `RS-319`, `RS-313`, `RS-276`, `RS-277`, `RS-271`, `RS-259`…`RS-273` | carried unchanged: this landing writes no product, spec, `old_spec`, `agents` or dependency byte and moves no authority blob | as each names | each row's own condition |

### The handover this step leaves

- **Tester and ITSO**: review the same synchronized SHA on
  `task/orchestrator-gui-v2.5.0`. The two new rows live in
  `tests/test_carrier_figures.py` (`FloorCitationTests`, `CitationAnchorTests`),
  the floor is 1959, and the blob is unchanged, so no verdict needs re-issuing.
- **Documentalist** (`docs/releases/v2.5.0.md`): the gate row's `Ran 1959` and its
  declaration citations, the specification-gate row's `test_carrier_figures` 33,
  the new row for `RV-7`…`RV-9`, the `RV-5`/`RV-6` row's `33 / 31 / 52 / 34`, and
  the paragraph naming the three closures and the four added rows.
- **Task-note owner** (`docs/tasks/orchestrator-gui-v2.5.0.md`): the corrected ten
  `RV-7` sites and six `RV-9` sites, the three `RV-8` sentences, the census row at
  33, one landing row, and the section "The three carrier defects of the second
  validation, closed at this landing".

## 3p. Review of `dbe9226`: two closures stand, two carrier defects returned

Reviewed read-only at `dbe922633f6cf2d9ed7cfb7b6380cbc4957aa631`, phase `dev`, on
the landing `3e0beb8..dbe9226` (four commits, only `dbe9226` writing anything but
records). The full note is
[`docs/plans/run-0f551bf6afd1-review-4.md`](../plans/run-0f551bf6afd1-review-4.md),
with both independent contributions reproduced in it. **Nine increments keep
their verdicts and are not re-failed here** (`RD-314`, `RD-327`, `RD-328`,
`RD-345`, `RD-351`, `RD-369`, `RD-373`, `RD-381`…`RD-383`, `RD-390`, `RD-403`).
This step writes two files (the review note and this section); no `spec/`,
`old_spec/`, `agents/`, `orchestration/` or test byte is written, the authority
blob did not move (`2d27b805…f192` / 4702, pin `9d3c7fb`, `pins.verdict()` =
`pinned`), and no secret is recorded or committed.

| Returned defect | Reproduction re-run here | Reading at this tree |
| --- | --- | --- |
| `RV-7` — the pre-correction census readings, ten sites | `git show <rev>:tests/<module>.py` parsed by `ast` for the four modules; then every `a0b55f8` site of the note, the release record, `CHANGELOG.md` and this file | **closes**: `23 / 28 / 49 / 32` at `72b1cb0`, `27 / 31 / 52 / 34` at `a0b55f8`, `29 / 31 / 52 / 34` at `3e0beb8`, `33 / 31 / 52 / 34` here — every site names the commit its value belongs to |
| `RV-9` — the floor cited at `:54`/`:84`, six sites | `grep -n "FLOOR = \|self.assertEqual(FLOOR" tests/test_v250_floor.py`; `git show a0b55f8:… \| sed -n '54p'`; `git show 3e0beb8:… \| sed -n '54p'` | **closes**: `:61`/`:91` here, `:57`/`:87` at `3e0beb8`, `:54`/`:84` at `a0b55f8` where `:54` was `FLOOR = contracts.SUITE_FLOOR` and `3e0beb8:54` was `GATE_INTERPRETER = "3.14"`; the six current-tense sites name the declarations and no line |
| `RV-8` — three contradicted sentences | `sed -n '245p'`; `sed -n '288,290p'`; the six `failures=` rows of the census table | (a) **closes** — "two samples"; (b) **closes** — the note's `RV-4` row at `:196` and its `FLOOR = 1953` quote; (c) **does not** — `RV-11` |

The two fresh carrier defects, and the two low returns beside them:

| Id | Finding | Severity |
| --- | --- | --- |
| `RV-10` | `docs/tasks/orchestrator-gui-v2.5.0.md:282` states `test_carrier_figures` **31** for `3e0beb8` where the module carried **29** (AST, loader and `Ran`, and the same sentence's own parenthetical) and the page's own census row states **33**; the landing's diff changes a correct `29` into `31`, the number `grep -c 'def test_'` prints because two lines mention `def test_` in prose | **blocking** |
| `RV-11` | `note:288-290` and `docs/releases/v2.5.0.md:96` state the six failure rows carry "a `RS-` id, **not a `BLK-` id**"; three of the six (`:358`, `:368`, `:370`) carry `RS-262`, `BLK-POSIX-MODE` | **blocking** |
| `RV-12` | `note:468`, this file `:1042` and `:1097` name `git show <rev>:tests/<module>.py \| grep -c 'def test_'` as the command behind `29 / 33`; it prints `31 / 35` for that module. The root cause of `RV-10` | returned, low |
| `RV-13` | `note:411` and this file `:1062` say `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/` "answers nothing" — it answers 3 lines in this landing's own rows; and `:1044` says the `RV-9` fix "drops the transcript", which the shipped `note:223` keeps and verifies | returned, low |

Readings this step took itself (`L17`): the full gate `Ran 1959`, `OK
(skipped=6)`, exit 0 in **204.102 s** (one sample; `RS-349`/`RS-362` own the
bound); the AST census **1959 over 70 modules**, equal to `FLOOR` and to
`contracts.SUITE_FLOOR`; the specification gate `Ran 143`, `OK`
(`44 + 23 + 6 + 33 + 16 + 21`); `test_carrier_figures` `Ran 33`, `OK` on both
interpreters; `FloorCitationTests` and `CitationAnchorTests` `Ran 4`, `OK`, with
**68** anchors collected (9 / 1 / 56 / 2 over the note, the release record, this
file and `CHANGELOG.md`); the twelve increment suites at `23 / 5 / 45 / 34 / 63 /
32 / 17 / 7 / 12 / 14 / 39 / 21`; and a scan of the run's added lines for key,
token, private-key and host-path shapes, which finds no secret.

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-417 | `I7` is **not accepted** at `dbe9226`; `P0`…`I6` keep their verdicts | `RV-10` and `RV-11` are defects the implement step can fix in files it is already writing, and `L16` makes that a review failure; re-failing anything already accepted would be the opposite error (`RD-351`) | — | — |
| RD-418 | `RV-10` is counted **blocking** although it is one digit | it is the class this release has returned in four consecutive rounds (`L1`, `L17`), it is a figure the same page contradicts twice, and the landing introduced it while fixing the site | — | — |
| RD-419 | `RV-11` is returned together with `RV-10` rather than carried | `RV-8`(c) was returned for exactly this shape and its replacement asserts the false half; the correction is one sentence in two files | — | — |
| RD-420 | `RV-12` and `RV-13` are returned as low in the same return, not deferred | they are one command name and two dates in files the same commit reopens; deferring a known carrier defect is `L16` | — | — |
| RD-421 | nothing is escalated and no question is put: no finding needs a decision that is not the implement step's, and `dev` blocks on neither a withheld verdict nor an advisory (`agents/team_lead.md` rule 10) | the ITSO verdict stays issued **and withheld** at the unchanged blob, so nothing is owed at a new blob and nothing here waits on it (`RD-347`, `RD-402`, `RD-416`) | — | — |
| RD-422 | the tester's `RS-T4` becomes `RS-364` and the ITSO's `IS-25-11` becomes `RS-365` | both ids were proposed as `RS-364` in the same step; one row per id keeps every citation resolvable (`L10`) | — | `RS-364`, `RS-365` |
| RD-423 | a new reservation records the deeper gap: **no row reads a prose figure** | the rows read table rows, `Ran` rows, declarations and anchors; every figure returned in four rounds lived in prose, so a repeat is likely without a row that reads one | — | `RS-366` |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-364` | `FloorCitationTests` is a whole-document containment check, not a site check: the tester's plant C restores the `RV-9` form at the note's `:247` and the release's `:87`, and both rows stay `OK`; `CitationAnchorTests` reads an anchor's existence, never its content | tester + note owner | a row asserts the declaration quote **per site**, or no document carries a line citation for `test_v250_floor.py` in a current-tense sentence, and one anchor is resolved to the content it must name |
| `RS-365` | a choice value carrying a path separator is accepted — `state.validate_choice("a/b") → 'a/b'` — against `R-A-60`'s body, while the clause's Check enumerates five other values and all five are refused | developer | `a/b` and `a:b` are refused by a red-capable row, **or** the clause body is amended at the next write to name the accepted set |
| `RS-366` | **no row reads a prose figure**: `CensusTableFigureTests` reads table rows, `GateFigureTests` the `Ran` rows, the two new rows declarations and anchors, and every figure returned in this run lived in a paragraph | tester + note owner | one row reads each prose figure a landing states, or the documents stop stating a figure outside a table a row parses |
| `RS-347` | **extends**: the two new `..._reddens_...` rows plant the document they read; the evidence that the *shipped* rows redden is the review's external plants | tester | a plant is claimed as a plant of the shipped row without reverting the shipped line |
| `RS-305` | **evidence limb changes**: the symlink read of `views_json.plan_text()` reproduces at `dbe9226` on POSIX, where the row recorded it as unreproducible; the defect and its fix pattern are unchanged | developer | `views_json.plan_text` contains the resolved path as `transcripts.transcript_path` does, with a plant |
| `RS-358`, `RS-361` | **stay closed**: the six floor sites name the declarations, and 68 anchors resolve; `RS-364` and `RS-366` carry what the rows still cannot see | note owner + tester | — |
| `RS-362`, `RS-363`, `RS-357`, `RS-360`, `RS-301`, `RS-296`, `RS-297`, `RS-328`, `RS-285`, `RS-345`, `RS-141`, `RS-299`, `RS-359`, `RS-307`, `RS-315`, `RS-259`, `RS-262`…`RS-267`, `RS-276`, `RS-277`, `RS-281`, `RS-295`, `RS-303`, `RS-313`, `RS-319`, `RS-330`, `RS-333`, `RS-336`, `RS-338`, `RS-306`, `RS-321` | carried unchanged: this landing writes no product, `spec/`, `old_spec/`, `agents/` or dependency byte and moves no authority blob, so no limb of theirs was re-measured. `RS-315` is firmer: 3.14.11 was released 2026-12-08 and the gate interpreter is 3.14.10 | as each names | each row's own condition |

### The handover this step leaves

- **Implement** (`I7` only): `RV-10` (`note:282`, `31` → `29` or the reading of
  this landing with its commit), `RV-11` (`note:288-290` and
  `docs/releases/v2.5.0.md:96`), `RV-12` (`note:468`, this file `:1042`, `:1097`),
  `RV-13` (`note:411`, this file `:1044`, `:1062`). Then the full gate, the
  specification gate and `test_carrier_figures` again, and the floor only if a
  row is added (`RD-394`).
- **Task-note owner**: the four edits above, one landing row for `dbe9226`, and
  the reservation rows `RS-364`, `RS-366`.
- **Documentalist** (`docs/releases/v2.5.0.md`): the `RV-11` sentence and this
  step's review row.
- **Spec specialist**: `RS-365`, `RS-141` and `RS-301` at the next authority
  write, with the ITSO verdict re-issued at the new blob.
- **Tester and ITSO**: re-review the corrected commit at the unchanged blob
  `2d27b805…f192` / 4702; the verdict is issued and withheld there, so nothing
  re-issues unless the correction writes `spec/` or `old_spec/`.

## 3q. The close-out review's four returned defects, closed at this landing

Implemented in phase `dev` on `task/orchestrator-gui-v2.5.0`; the finding this
step received is review 4's return of `I7` (`RV-10` and `RV-11` blocking,
`RV-12` and `RV-13` low). **Nine increments keep their verdicts and are not
re-failed.** This landing writes four documents — the task note,
`docs/releases/v2.5.0.md`, `CHANGELOG.md` and this register. **No
`orchestration/`, `spec/`, `old_spec/`, `agents/` or test byte is written, no
test row is added (the floor stays 1959), the authority blob is unchanged
(`2d27b805…f192` / 4702, pin `9d3c7fb`, `pins.verdict()` = `pinned`) so no ITSO
verdict is re-issued, and no secret is recorded or committed.**

| Finding | Reproduction re-run here | Reading at this tree |
| --- | --- | --- |
| `RV-10` — the census paragraph states `test_carrier_figures` **31** for `3e0beb8` | the `ast` census of `git show <rev>:tests/<module>.py` at `72b1cb0`, `a0b55f8`, `3e0beb8` and `dbe9226`, beside `git show 3e0beb8:tests/test_carrier_figures.py \| grep -c 'def test_'` | **29** class-level `def test_` methods at `3e0beb8` — the count `unittest` collects and the count the paragraph's own parenthetical states — **31** by `grep -c`, and **33** at `dbe9226` and here. The paragraph now reads 29 for `3e0beb8` with that commit named, and 33 for this landing because the four rows of `RV-7`…`RV-9` add to it |
| `RV-11` — "not a `BLK-` id" contradicted by three of the six rows it describes | `grep -n "BLK-POSIX-MODE" docs/tasks/orchestrator-gui-v2.5.0.md` beside the six `failures=` rows | three of the six — `test_web_gate`, `test_web_runtime`, `test_web_server` — carry `RS-262` **and** `BLK-POSIX-MODE`; the note and the release record now state a reading, the `RS-` id that owns the cause, and a `BLK-` id where the cause is a limb this host cannot measure |
| `RV-12` — the collecting command named prints 31 and 35, not 29 and 33 | `git show <rev>:tests/test_carrier_figures.py \| grep -c 'def test_'` beside the `ast` census of the same text | `31` at `3e0beb8` and `35` here against the census's `29` and `33`: two lines of that module mention `def test_` in prose. Note `:476`, this file `:1042` and `:1097` now name the `ast` census, the count the runner collects, and record the over-count instead of deleting it |
| `RV-13` — two statements the landing itself falsified | `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/`; `git show a0b55f8:tests/test_v250_floor.py \| grep -n "FLOOR"` | the grep answers **three** lines, all inside `tests/test_carrier_figures.py`'s own docstrings and none inside a row, against an "answers nothing" claim; and the transcript the `RV-9` fix was said to drop is kept and reproduces at `a0b55f8` (`54:FLOOR = contracts.SUITE_FLOOR`, `84: self.assertEqual(FLOOR, 1953, …)`). Both statements are dated and corrected |

Readings taken here rather than taken on report (`L17`): the full gate
`.venv/Scripts/python.exe -m unittest discover -s tests` read **`Ran 1959 tests`**,
`OK (skipped=6)`, exit 0 in **209.827 s** and again in **200.484 s** — two
samples of the same command on this tree, no bound claimed (`L6`, `RS-362`); the `ast` census of `def test_` reads **1959 over 70 modules**, equal
to `FLOOR` and to `contracts.SUITE_FLOOR`, with `SUITE_HISTORY` unchanged at
`(1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)`; the specification gate read
**`Ran 143`**, `OK` (`44 + 23 + 6 + 33 + 16 + 21`); `test_carrier_figures` read
**`Ran 33`**, `OK` on 3.14.10 **and** on 3.11.16; and the authority blob is
unchanged at `2d27b805…f192` / 4702 with `pins.verdict()` = `pinned` at pin
`9d3c7fb`. `git status --porcelain` lists these four documents and nothing else.

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-424 | `I7`'s four returns are closed as document corrections, and the other nine increments keep the verdicts they hold | each is one sentence or one command name in a file this step already owns; `L16` makes a fixable defect a failure, and re-failing an accepted increment would be the opposite error (`RD-351`) | — | — |
| RD-425 | the `ast` census is named as the collecting instrument in all three documents, and `grep -c 'def test_'` is recorded beside it as an over-count rather than deleted | the figures were right and the named instrument was wrong; deleting the mention would lose the evidence of why `31` and `35` appeared, which is what `L17` asks a closing row to carry | — | `RS-366`, `RS-364` |
| RD-426 | no test row is added, so the floor stays `1959` and `SUITE_HISTORY` does not move | no reviewed finding requires a row; a prose-figure row would move the floor, the census row and the history across four documents in the same commit that fixes prose, and the class already has an owner and a reopen condition (`RS-366`) | should the next run arm the prose-figure row before any further carrier claim? | `RS-366` |
| RD-427 | `RS-361` **closes** and `RS-358` **closes**; `RS-364` and `RS-366` are carried from this step | `RS-361`'s reopen condition names a row that resolves each `module.py:NN` anchor a document states — `CitationAnchorTests` does, over 68 anchors — and its own statement is now dated; `RS-358`'s condition is met by the six sites naming the declarations | — | `RS-364`, `RS-366` |
| RD-428 | review 4 §5's observation on the "twelve increment suites unchanged except `test_carrier_figures` at 33" sentence is corrected here | the reading was right and the sentence mislabelled a module that is not one of the twelve; it lives in a file this step already rewrites (`L16`) | — | — |
| RD-429 | nothing is escalated and no question is put: phase `dev` blocks on neither a withheld verdict nor an advisory (`agents/team_lead.md` rule 10), and no `spec/`, `old_spec/`, `agents/` or product byte is written | `RS-365`, `RS-141` and `RS-301` need the next authority write, which this landing is not authorised to make; the ITSO verdict stays issued and withheld at the unchanged blob, so nothing is owed at a new one | — | `RS-365`, `RS-141`, `RS-301` |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-361` | **closes**: the "answers nothing" claim is dated to `8577345`, the three lines this tree answers are stated, and `CitationAnchorTests` resolves every `module.py:NN` anchor the four documents state | tester + note owner + register owner | — |
| `RS-358` | **closes**: the six current-tense floor sites name `FLOOR = contracts.SUITE_FLOOR` and `self.assertEqual(FLOOR, 1959, …)` and cite no line | note owner + documentalist + register owner | — |
| `RS-364` | the citation rows read the document, not the site: `FloorCitationTests` is a whole-document containment check, so a stale form restored at one site keeps the row green, and `CitationAnchorTests` reads an anchor's existence and never its content | tester + note owner | a row asserts the declaration quote **per site**, or no document carries a line citation for `tests/test_v250_floor.py` in a current-tense sentence, **and** one anchor is resolved to the content it must name |
| `RS-366` | no row reads a prose figure: the census rows, the `Ran` rows, the declarations and the anchors are read, and every figure returned in four rounds lived in a paragraph | tester + note owner | one row reads each prose figure a landing states, **or** the documents stop stating a figure outside a table a row parses |
| `RS-362`, `RS-363`, `RS-349`, `RS-301`, `RS-365`, `RS-141`, `RS-296`, `RS-297`, `RS-357`, `RS-360`, `RS-271`, `RS-262`…`RS-267`, `RS-276`, `RS-277`, `RS-281`, `RS-295`, `RS-303`, `RS-305`, `RS-313`, `RS-319`, `RS-330`, `RS-333`, `RS-336`, `RS-338`, `RS-347`, `RS-348` | carried unchanged: this landing writes no product, `spec/`, `old_spec/`, `agents/` or test byte and moves no authority blob, so no condition it could meet has moved | as each names | each row's own condition |

### The handover this step leaves

- **Tester and ITSO**: re-review the corrected commit at the unchanged blob
  `2d27b805…f192` / 4702; the verdict is issued and withheld there, so nothing
  re-issues unless a correction writes `spec/` or `old_spec/`.
- **Spec specialist**: `RS-365`, `RS-141` and `RS-301` at the next authority
  write, with the ITSO verdict re-issued at the new blob.
- **Tester and note owner**: `RS-366` before the next carrier claim, and
  `RS-364`'s per-site limb.
- **Console**: the merge with `--no-ff`, the push and the version branch.

## 3r. Review 5 of `3771385`: the four closures stand, one fresh attribution returned

Read-only at `3771385b4ce69972019202e61d947ad5266a7295`, phase `dev`, gate
interpreter 3.14.10, census `/usr/bin/python3` 3.11.16; `git status --porcelain`
empty before the step. The landing under judgement is `dbe9226..3771385` — the
fourth review's note (`185aaec`) and its four document corrections
(`3771385`). Nine increments keep their verdicts and are **not** re-failed;
`I7` is re-judged on `RV-10`…`RV-13` and on what the correction itself ships.
This step writes this section and
[the review note](../plans/run-0f551bf6afd1-review-5.md) — no `spec/`,
`old_spec/`, `agents/`, `orchestration/` or test byte, no test row, no floor
move, no authority blob move, no secret.

| Reading | Command | Output |
| --- | --- | --- |
| the gate | `-m unittest discover -s tests` | `Ran 1959`, `OK (skipped=6)`, exit 0 in 201.233 s — one sample, no bound (`RS-362`) |
| the three floor readings | `scan_test_methods(tests/)`; `contracts.SUITE_FLOOR`; `test_v250_floor`'s literal | **1959 over 70 modules** = `1959` = `self.assertEqual(FLOOR, 1959, …)` (`:91`, beside `FLOOR = contracts.SUITE_FLOOR` at `:61`) |
| `SUITE_HISTORY` | `contracts.SUITE_HISTORY` | `(1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)` — unchanged, as the landing states |
| the specification gate | the six modules, together and one by one | `Ran 143`, `OK` = `44 + 23 + 6 + 33 + 16 + 21` |
| the carrier module | `tests.test_carrier_figures` on 3.14.10 and 3.11.16 | `Ran 33`, `OK` on both |
| the four `RV-10` figures | `ast` census of the four modules at `72b1cb0`, `a0b55f8`, `3e0beb8`, `dbe9226`, `HEAD`; `grep -c 'def test_'` at the last three | `23 / 28 / 49 / 32` · `27 / 31 / 52 / 34` · **29** / 31 / 52 / 34 · **33** / 31 / 52 / 34 · `33` / 31 / 52 / 34; grep `31` · `35` · `35` |
| the worktree the paragraph names | `git rev-parse --short 3e0beb8^` | `e6658f8` |
| the `RV-13` grep | `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/`, here and at `dbe9226` | **3 lines**, all in `tests/test_carrier_figures.py` (`:378`, `:380`, `:418`), none inside a row; nothing at `8577345` |
| the finding-id sets | `grep -o "RF-[0-9]*"` over the note, this file and the release record | `RF-1`…`RF-21` in each — 21 / 21 / 21 |
| the anchors | the resolver's own collection | **68** (9 / 1 / 56 / 2) |
| the twelve increment suites | one module per process | `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 / 74 / 52 / 31`; `test_web_server` 46, `test_web_hygiene` 42, `test_web_transcript` 32, `test_web_usage` 45 |
| the six failure rows | `grep -n "BLK-POSIX-MODE"` beside them | three carry `RS-262` **and** `BLK-POSIX-MODE`, three carry `RS-` ids alone — the sentence `RV-11` corrected is right |
| the blob and the pin | `git show HEAD:old_spec/…spec \| sha256sum`, `\| wc -l`; `pins.verdict()` | `2d27b805…f192` / **4702**, `pinned` at `9d3c7fb` — no verdict is owed at a new blob |
| what the landing writes | `git diff --stat dbe9226 3771385` | five files, documents only; no test, product, `spec/` or `old_spec/` byte |
| the census row `test_v250_floor` | `/usr/bin/python3 -m unittest tests.test_v250_floor` | `Ran 3`, **`OK (skipped=1)`** — the table states `3 OK` (`RS-370`) |

`RV-10`, `RV-11`, `RV-12` and `RV-13` **close** on their own reproductions: the
paragraph states 29 for `3e0beb8` and 33 for the landing; the six-row sentence
now describes what three of the six rows carry; the `ast` census is named at the
three sites with the `grep -c` over-count recorded beside it; and the grep
statement is dated with the three lines this tree answers and `RS-361` closed.

### The finding this review returns

| Id | Statement | Class |
| --- | --- | --- |
| `RV-14` | `docs/tasks/orchestrator-gui-v2.5.0.md:537-538` says "The two reservation rows it **opens**, `RS-364` and `RS-366`", where the note's own table (`:417-418`) ends both rows "opened by the close-out review", §3p opens them (`RD-422`, `RD-423`) and `RD-427` says they are "carried from this step" | returned, **low**, blocking by class (`L1`, `L16`) |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-430 | `RV-10`…`RV-13` close, each judged on its own reproduction at this tree | the four are re-run above; every figure, instrument, date and set the corrections state reproduces, and no closure is taken on report (`L17`) | — | — |
| RD-431 | `I7` is **not accepted** at `3771385`; `P0`, `I1`, `I2a`, `I2b`, `I3`, `I4a`, `I4b`, `I5` and `I6` keep their verdicts | every figure the release states is true; what fails is one sentence the correction itself introduced, in the file the implement step already writes (`L16`) | — | — |
| RD-432 | `RV-14` is counted **blocking** although it is one word | it is a carrier statement its own artefacts contradict, introduced by the commit that closes that class, and it mis-attributes two live reservations in the note's send-off paragraph — the shape `RV-8`(b) was returned for, and `RD-418`'s rule for a one-digit defect | — | — |
| RD-433 | the tester's `TST-2` (the census row's omitted skip) is **carried**, not returned | the fourth review's tester measured `Ran 3`, `OK (skipped=1)` and the review accepted the census table's figures at `dbe9226` (`RD-407`); re-failing accepted evidence would be the opposite error to `RD-351` | — | `RS-370` |
| RD-434 | the tester's `TST-3` (two memberships under "the twelve increment suites") is **carried**, not returned | this file's list reproduces the fourth review's own twelve, which its note declares and annotates; every value is true of the module it belongs to, so the defect is a missing declared membership rather than a false figure | — | `RS-369` |
| RD-435 | the tester's `TST-4` (a document's pointer at its own line) is **carried**, not returned | the pointer was correct at its date and lives in a dated record; the drift is the class `RS-363`/`RS-364` already own, and it is now measured rather than predicted | — | `RS-371` |
| RD-436 | the ITSO verdict is **re-issued at the unchanged blob and withheld**: `IS-25-01` Critical, `IS-25-03` High, `IS-25-02`/`IS-25-04` Medium, `IS-25-09` narrowed, eight Low carried | no product byte moved, so the verdict describes this tree; `agents/team_lead.md` rule 10 and `agents/itso.md` §3 make it block nothing in `dev` | — | `RS-296`, `RS-297`, `RS-359` |
| RD-437 | `RS-307` and `RS-353` **close**: the GitHub advisory API answered for all three CVEs this round, so the GHSA limb is no longer an unconsulted source; `RS-367` (PSF bulletin) and `RS-368` (mode readings on `nt`) **open** | an unconsulted source is not a clean source, and a measured source is evidence; the two new rows name the limbs that could not be measured on the verdict interpreter | — | `RS-367`, `RS-368` |
| RD-438 | nothing is escalated and no question is put to the operator | `RV-14` is one word in a file the implement step already writes, every other finding sits with an owner and a reopen condition, and `dev` blocks on neither a withheld verdict nor an advisory (`agents/team_lead.md` rule 10) | — | `RS-369`, `RS-370`, `RS-371` |
| RD-439 | the handover to implement names one edit and forbids a sweep: "opens" → "carries" at `note:537-538`, with the full gate, the specification gate and `test_carrier_figures` re-run, and the floor raised only if a row is added | a blanket edit of attributions would re-break the historical "opened by the close-out review" lines that are correct; the class has been swept before and returned for it | — | — |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-369` | "the twelve increment suites" has no declared membership: this file's `:1190` list and the note's `:442` list name two different sets under one name, each value true of its own module (the tester's `RS-T1`) | note owner + register owner | one constant lists the twelve and all three documents read it, **or** each document names its twelve modules |
| `RS-370` | no row reads a census row's `skipped=` limb: `test_v250_floor` is tabled `3 OK` where the 3.11.16 reading is `OK (skipped=1)`, and the row matches `N OK` only (the tester's `RS-T5`) | tester | the row parses a `skipped=N` limb, **or** the table states a reading only in the form its own convention records |
| `RS-371` | a document's pointer at its own line is read by no row and one has drifted: `:1181` and `:1223` cite `note:411`, which the landing moved to `:417`; the resolver reads `module.py:NN` only (`RS-363`) | note owner + register owner | a row resolves a document's own `note:NN` pointer, **or** such pointers are replaced by the row's heading |
| `RS-367` | the PSF vendor bulletin refused the tool at `04:36:44Z`; the vendor limb is met only through PSF's CNA records | itso (feeds) | the PSF advisory page or its feed answers at a reviewed commit, with URL and timestamp |
| `RS-368` | `RD-273`'s mode claims are measured on the census interpreter only: the verdict interpreter writes `0o666` and `nt` reports no POSIX bits | developer + tester | a mode reading exists on the verdict interpreter's file system |
| `RS-307`, `RS-353` | **close**: the GitHub advisory API answered for the three CVEs at `04:36:56Z` and `04:37:37Z` | itso | — |
| `RS-364`, `RS-347`, `RS-366` | extended or carried as the tester and this step measured them: the citation rows read the document and not the site (one stale site stays green), the `…_reddens_…` rows are self-plants, and no row reads a prose figure — which is how `RV-14` reached a review through a reader | tester + note owner | each row's own condition |
| `RS-362`, `RS-363`, `RS-349`, `RS-301`, `RS-365`, `RS-141`, `RS-305`, `RS-285`, `RS-345`, `RS-299`, `RS-296`, `RS-297`, `RS-328`, `RS-359`, `RS-315`, `RS-357`, `RS-360`, `RS-259`…`RS-267`, `RS-276`, `RS-277`, `RS-281`, `RS-295`, `RS-303`, `RS-313`, `RS-319`, `RS-330`, `RS-333`, `RS-336`, `RS-337`, `RS-338`, `RS-348` | carried unchanged: this step writes no product, `spec/`, `old_spec/`, `agents/` or test byte and moves no blob | as each names | each row's own condition |

### The handover this step leaves

- **Implement** (`I7` only): `note:537-538`, "opens" → "carries"; then the full
  gate, the specification gate and `test_carrier_figures`, with the floor raised
  only if a row is added (`RD-394`).
- **Task-note owner**: that edit, and the rows `RS-369`, `RS-370`, `RS-371`,
  `RS-367`, `RS-368` beside the closed `RS-307`/`RS-353`.
- **Spec specialist**: `RS-365`, `RS-141`, `RS-301` and the ITSO's three pinned
  wordings at the next authority write, the verdict re-issued at that blob.
- **Console**: the merge with `--no-ff`, the push and the version branch.

## 3s. Review 5's single carrier defect, closed at this landing

Read-only review 5 returned one finding at `3771385`: `RV-14`, one word of
attribution in this run's task note. This step closes it in that note and
records the reasons the diff is exactly the word returned. Phase `dev`, gate
interpreter `.venv/Scripts/python.exe` 3.14.10, census `/usr/bin/python3`
3.11.16; `git status --porcelain` empty at `50e7337` before the step. This step
writes four documents — [the note](orchestrator-gui-v2.5.0.md),
[the release record](../releases/v2.5.0.md), `CHANGELOG.md` and this section —
and no `spec/`, `old_spec/`, `agents/`, `orchestration/` or test byte, no test
row, no floor move, no blob move, no secret.

| Reading | Command | Output |
| --- | --- | --- |
| the returned sentence | `grep -n "The two reservation rows" docs/tasks/orchestrator-gui-v2.5.0.md` | `:537-538`, "opens" → "carries"; both lines keep their numbers, so the `:417`/`:418` citation in the review's own row still resolves |
| the attribution's three artefacts | this note's reservation table `:417-418`; `grep -n "RD-42[237]"` here | "opened by the close-out review" twice; `RD-422`/`RD-423` in §3p under "Reservations opened or closed by this step"; `RD-427` "carried from this step" |
| the full gate | `-m unittest discover -s tests`, on this landing's final tree | `Ran 1959`, `OK (skipped=6)`, exit 0 in **195.196 s** — one sample of the same command, no bound (`RS-362`); two earlier samples of this step read 198.166 s and 194.349 s, the first two taken while the documents were still being written |
| the three floor readings | `scan_test_methods(Path("tests"))`; `contracts.SUITE_FLOOR`; the module's literal | **1959 over 70 modules** = `1959` = `self.assertEqual(FLOOR, 1959, …)` (`:91`, beside `FLOOR = contracts.SUITE_FLOOR` at `:61`); `SUITE_HISTORY` `(1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)` unmoved |
| the specification gate | the six modules in one invocation, re-run **after** this landing's four documents were written | `Ran 143`, `OK` = `44 + 23 + 6 + 33 + 16 + 21` |
| the carrier module, both interpreters | `tests.test_carrier_figures` on 3.14.10 and 3.11.16; `tests.test_v250_floor` on 3.11.16 | `Ran 33`, `OK` · `Ran 33`, `OK` · `Ran 3`, `OK (skipped=1)` |
| the finding-id sets | `grep -o "RF-[0-9]*"` over the note, this file and the release record | `RF-1`…`RF-21` in each — 21 / 21 / 21, no id added by this step |
| the blob and the pin | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l`; `pins.verdict()`, `pins.measure()` | `2d27b805…f192` / **4702**, `pinned`, `9d3c7fb` — no verdict is owed at a new blob |
| what this step writes | `git status --short` before the commit | `CHANGELOG.md`, `docs/releases/v2.5.0.md`, the note, this file — documents only |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-440 | `RV-14` is corrected with the word the review names first — "**carries**" for "opens" — in `docs/tasks/orchestrator-gui-v2.5.0.md:537-538`, and nowhere else | the review gives the fix and the register's own wording; the paragraph keeps both its lines, so the `:417`/`:418` citation in the review's row and in this file still resolves | — | — |
| RD-441 | the second word the first draft also changed — "are carried in the same register" → "are recorded in the same register" — is **reverted**, and the sentence now reads "carries … are carried" | `RD-439` hands over **one** edit and forbids a sweep; a repeat of the verb inside one sentence is not a false statement, while a wider diff is the shape this release has returned for. The repetition is recorded here rather than removed (`L16`) | — | — |
| RD-442 | the five observations review 5 carries rather than returns — the omitted `skipped=` limb (`TST-2`, `RS-370`), the two memberships under "the twelve increment suites" (`TST-3`, `RS-369`), the document's own line pointer (`TST-4`, `RS-371`), the host-path census and the ITSO's `O-3` — are **carried unchanged** | each is accepted evidence at `dbe9226` (`RD-407`, `RD-433`…`RD-435`) or a wording gap with no security effect; re-failing them would be the error `RD-351` names | — | `RS-369`, `RS-370`, `RS-371` |
| RD-443 | no test row is added and the floor stays **1959** | the defect is one word in a document; `RS-364`/`RS-366` already own the reach of the rows, and a row that reads this sentence would be the prose-figure row those reservations ask for, not this step's scope (`RD-394`) | — | `RS-364`, `RS-366` |
| RD-444 | the release record gains **one verification row** naming the fifth review and its single closure, and `CHANGELOG.md` one `Unreleased` bullet; `docs/README.md` is unchanged | the version document's table is the record of what each round returned and how it closed, and every other document that carries the class does so there; the index row summarises the note generically and names no round | — | — |
| RD-445 | the two dated sentences a fifth round leaves looking stale — the note's `:417` "four consecutive rounds … nine carrier defects" and `:470` "four rounds in a row" — are **left as they stand** and flagged to the note owner | both are records of the rounds they were written in and both were true when written (`L2`: a superseded sentence keeps its place); sweeping them is what `RD-439` forbids, and the new section dates this round instead | — | — |
| RD-446 | nothing is escalated and no question is put to the operator; the ITSO verdict is not re-issued | the verdict stands at the unchanged blob `2d27b805…f192` / 4702 (`RD-436`), this landing writes no security clause, and `dev` blocks on nothing (`agents/team_lead.md` rule 10) | — | `RS-296`, `RS-297`, `RS-369`, `RS-370`, `RS-371` |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-369`, `RS-370`, `RS-371` | carried unchanged: the two memberships under "the twelve increment suites", the census row's unread `skipped=` limb, and a document's pointer at its own line | note owner + register owner; tester | each row's own condition, as §3r states it |
| `RS-364`, `RS-347`, `RS-366` | carried unchanged: the citation rows read the document and not the site, the `…_reddens_…` rows are self-plants, and no row reads a prose figure — which is why `RV-14`, a sentence, was closed by a reader and not by the suite | tester + note owner | each row's own condition |
| `RS-362`, `RS-349`, `RS-301`, `RS-305`, `RS-357`, `RS-359`, `RS-367`, `RS-368`, `RS-259`…`RS-268` | carried unchanged: this step writes no product, `spec/`, `old_spec/`, `agents/` or test byte and moves no blob; `RS-361` and `RS-358` stay closed, as §3o and §3q closed them | as each names | each row's own condition |

### The handover this step leaves

- **Review** (the console's next step): `RV-14` closes by re-running its own
  reproduction, `grep -n "The two reservation rows"` over the note, with the
  gate, the specification gate and `test_carrier_figures` readings above.
- **Task-note owner**: the landing section, and the two dated sentences `RD-445`
  leaves standing.
- **Documentalist**: the release record's new verification row, which reproduces
  in this step's readings.
- **Spec specialist**: nothing — no `spec/` or `old_spec/` byte moved, so no
  blob moved and no verdict is owed.
- **Console**: the merge with `--no-ff`, the push and the version branch.

## 3t. Review 6's three carrier findings at `8f723d7`

Read-only review 6 ([review-6](../plans/run-0f551bf6afd1-review-6.md)) re-judged
the landing `50e7337..8f723d7` — one commit, four documents, `+102/−1`, no
product, `spec/`, `old_spec/`, `agents/` or test byte — with the tester and the
ITSO in independent sessions. `RV-14` **closes on its own reproduction**: the
returned word is corrected, the three artefacts it rests on resolve, and the
release-record row, the `CHANGELOG.md` bullet and §3s agree with the tree. Three
carrier defects return, all **low** and counted blocking by class (`L1`, `L16`):
`RV-15` (a citation one line low, in three documents), `RV-16` (the `I7` cell's
`test_carrier_figures` figure), `RV-17` (five of six skips named). `I7` is
therefore not accepted; `P0` and `I1`…`I6` keep the verdicts they hold
(`RD-351`). Phase `dev`, gate interpreter `.venv/Scripts/python.exe` 3.14.10,
census `/usr/bin/python3` 3.11.16; `git status --porcelain` empty at `8f723d7`
before and after. This step writes two documents — the review note and this
section — and no test row, no floor move, no blob move, no secret.

| Reading | Command | Output |
| --- | --- | --- |
| the gate | `-m unittest discover -s tests`, twice: at `8f723d7` before this step's two documents, then on the final tree after them | `Ran 1959`, `OK (skipped=6)`, exit 0 in **210.248 s**, then `Ran 1959`, `OK (skipped=6)`, exit 0 in **196.620 s** — two samples, no bound (`RS-349`, `RS-362`) |
| the three floor readings | `scan_test_methods(Path("tests"))`; `contracts.SUITE_FLOOR`; the module's literal | **1959 over 70 modules** = `1959` = `self.assertEqual(FLOOR, 1959, …)` (`:91`, beside `FLOOR = contracts.SUITE_FLOOR` at `:61`); `SUITE_HISTORY` `(1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)` unmoved |
| the specification gate | the six modules `RD-297` names, one invocation, re-run **after** this step's two documents were written | `Ran 143`, `OK` = `44 + 23 + 6 + 33 + 16 + 21` |
| the carrier module, both interpreters | `tests.test_carrier_figures` on 3.14.10 and 3.11.16; `tests.test_v250_floor` on 3.11.16 | `Ran 33`, `OK` · `Ran 33`, `OK` · `Ran 3`, `OK (skipped=1)` |
| five census rows | `/usr/bin/python3 -m unittest tests.<module>`, one per process | `test_design_asbuilt` 31, `test_design_checklist` 52, `test_web_providers` 34, `test_web_usage` 45, `test_web_transcript` 32 — every one `OK` and equal to its tabled row |
| the skip decomposition | `-m unittest tests.test_web_runtime tests.test_web_limbs tests.test_web_usage` | `Ran 82`, `OK (skipped=6)` = 4 (`BLK-AF-UNIX`) + 1 (`BLK-POSIX-MODE`, limbs) + 1 (`BLK-POSIX-MODE`, usage) |
| the finding-id sets | `grep -o "RF-[0-9]*"` and `grep -o "RV-[0-9]*"` over the note, this file and the release record | `RF-1`…`RF-21` 21 / 21 / 21; `RV-1`…`RV-14` 14 / 14 / 14 |
| the `RV-14` row's citation | `grep -n "opened by the close-out review" docs/tasks/orchestrator-gui-v2.5.0.md`, then `sed -n '417,419p'` | the two rows end at **`:418`** and **`:419`**; `:417` is the `RS-361` row's tail |
| the `I7` cell's figure | `git show <rev>:tests/test_carrier_figures.py \| grep -c "    def test_"` at `9d3c7fb`, `c2c7476`, `72b1cb0`, `HEAD` | **11**, **11**, **23**, **33** — 23 is `72b1cb0`'s reading, and the cell names no commit |
| the blob and the pin | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l`; `pins.measure()`, `pins.verdict()` | `2d27b805…f192` / **4702**, `pinned` at `9d3c7fb` — the ITSO verdict is issued at this blob, so `RS-275` closes |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-447 | `RV-15` is **returned**, low and blocking by class: the `RV-14` row cites `:417`/`:418` for two rows that end at `:418` and `:419`, in three documents and in `RD-440`'s "still resolves" | the pointer was inherited from review 5's own reproduction but ships in the reviewed commit, and one register row asserts it resolves; `L1` counts a line its own artefact contradicts as blocking, `L16` because three edits fix it | — | — (`RS-364`, `RS-371` own the reach) |
| RD-448 | `RV-16` is **returned**, low: the `I7` cell states `test_carrier_figures` **23** (`Ran 23`) where the module reads **11** at `9d3c7fb`/`c2c7476`, **23** at `72b1cb0` and **33** at `HEAD`, and the note's own census row and the release record state 33 | the figure was true where the row was authored and names no commit where it ships; the same document states two figures for one module, which is the `RV-7` remedy this class asks for | — | — (`RS-366` owns the reach) |
| RD-449 | `RV-17` is **returned**, low: the release record's suite-limbs row names five of the six skips its own row above reports (`skipped=6`, measured 4 + 1 + 1) | a reader reconciles the two rows; the sixth, `test_web_usage.SidecarTests.test_the_reading_is_owner_only`, is measured skipped `BLK-POSIX-MODE` | — | — (`RS-324`'s row) |
| RD-450 | `P0`, `I1`, `I2a`, `I2b`, `I3`, `I4a`, `I4b`, `I5` and `I6` keep the verdicts they hold; only `I7` is re-judged, and it is **not accepted** | their acceptance cells did not move, and nothing accepted earlier is re-failed (`RD-314`, `RD-327`, `RD-328`, `RD-345`, `RD-351`, `RD-352`, `RD-356`, `RD-381`…`RD-383`, `RD-390`, `RD-403`, `RD-417`, `RD-424`, `RD-436`, `RD-442`) | — | — |
| RD-451 | `RS-275` **closes**: the ITSO issued its verdict in this step at the unchanged blob `2d27b805…f192` / 4702 | the standing blob-pin rule binds a verdict to a blob; the blob did not move, so the verdict is re-issued at it rather than owed for a new one | — | — |
| RD-452 | the ITSO's four new observations become `RS-372` (the reading writer follows a pre-planted symlink), `RS-373` (endpoint residue and the bind-failure sentence), `RS-374` (absolute paths in rendered documents) and `RS-375` (the security suite calibrated to a host without `AF_UNIX` and modes) | each was measured at this commit and none crosses a privilege boundary; `RS-372`'s pre-condition is write access inside `<root>/usage` (0700, same uid), and `RS-375` is tester-owned evidence hygiene, not a product defect | — | `RS-372`…`RS-375` |
| RD-453 | the ITSO's verdict stays **withheld with reservations** and the tester's `T-F1`…`T-F3` are the same three findings as `RV-15`…`RV-17`, carried once | in `dev` a withheld verdict blocks neither a step nor the delivery (`agents/team_lead.md` rule 10), and one carrier of record per finding keeps the note, the register and the release record in one set | — | `RS-372`…`RS-375` |
| RD-454 | nothing is escalated and no question is put to the operator | the three findings are one edit each, the console owns the step transition, and `dev` decides nothing that needs the operator | — | — |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-372` | the reading writer opens its temp file without `O_NOFOLLOW`/`O_EXCL` (`orchestration/bridge.py:1078`), so a pre-planted symlink at `usage/<provider>.json.tmp` is followed, truncated and chmod'd `0600` | developer | the temp file is opened with `O_NOFOLLOW`/`O_EXCL` (or `mkstemp` in the parent) and a planted symlink leaves its target untouched |
| `RS-373` | endpoints outlive their service (1024 stale `.sock` measured under `/run/user/1000/acpgen-orchestrator`) and every bind failure answers `REFUSAL_UNREACHABLE` where `RD-271` asks for the incumbent-held fact | developer + owner of `orchestration/bridge.py` | a bind failure on an occupied path names the incumbent **and** the stale set is bounded, measured over repeated starts |
| `RS-374` | a rendered plan or transcript prints an absolute path verbatim (`/home/mike/.ssh/id_rsa` measured), the clauses covering secrets only | spec_specialist (+ itso) | a clause requires path redaction in a rendered document |
| `RS-375` | `tests/test_web_security.py` is calibrated to a host without `AF_UNIX` and mode reporting: `8 failed, 50 passed` on the POSIX host, so the refused-mutation "writes no byte" property is untested there | tester | the same command passes on a host with `AF_UNIX`, a runtime root and mode reporting |
| `RS-275` | **closed** — the ITSO verdict is issued at the unchanged blob | itso | a `spec/` or `old_spec/` write moves the blob |
| `RS-364`, `RS-366`, `RS-370`, `RS-371`, `RS-347`, `RS-259`…`RS-268`, `RS-301`, `RS-305`, `RS-315`, `RS-357`, `RS-359`, `RS-362`, `RS-367`, `RS-368`, `RS-369` | carried unchanged: this step writes no product, `spec/`, `old_spec/`, `agents/` or test byte and moves no blob | as each names | each row's own condition |

### Observations this step records rather than returns

- one combined `/usr/bin/python3 -m unittest tests.test_carrier_figures
  tests.test_v250_floor` run, taken while another suite ran in a parallel
  process, read `Ran 36`, `FAILED (errors=1, skipped=1)`; two re-runs read
  `Ran 36`, `OK (skipped=1)` and each module alone is green — an invocation
  artefact at this tree, not a finding;
- the tester briefly copied a scratch script into the worktree and deleted it in
  the next command; `git status --porcelain` reads **0 paths** here, before and
  after, and no tracked or ignored path holds it;
- the ITSO measured on `/usr/bin/python3` 3.11.16 and did not drive the Windows
  gate interpreter, so its verdict is stated at that interpreter's behaviour of
  the same commit (`RS-315`, `RS-269`).

### The handover this step leaves

- **Implement** (the console's next step): the three edits of review-6 §4 —
  `:418`, `:419` in the note, `:418-419` in the release record and here, with
  `RD-440`'s "still resolves" withdrawn; the `I7` cell's figure at 33, or the 23
  attributed to `72b1cb0`; and the sixth skip named in the release record's
  suite-limbs row.
- **Task-note owner**: the landing section `RV-14` produced, and `RD-445`'s two
  dated sentences, which this review re-checked and leaves standing.
- **Documentalist**: nothing beyond the `RV-17` sentence.
- **Spec specialist**: nothing — no `spec/` or `old_spec/` byte moved, so no
  blob moved and no verdict is owed.
- **Console**: the merge with `--no-ff`, the push and the version branch, once
  `I7` is accepted on the corrected landing.

## 3u. The third validation at `f25d33f`: ten increments carry evidence, `I7` carries three reservations

The validate step ran read-only at `f25d33f368c4fad991bcdb38cd7caae0d311ceb7`,
phase `dev`, gate interpreter `.venv/Scripts/python.exe` 3.14.10 and census
`/usr/bin/python3` 3.11.16, with the `tester` and the `spec_specialist` in
independent sessions of their own and `git status --porcelain` empty before and
after. The per-increment findings are stated once, in
[the task note](../tasks/orchestrator-gui-v2.5.0.md) §"The third validation of
`v2.5.0` at `f25d33f`"; this section carries the readings, the decisions and the
reservations.

The specification gate of the phase (`agents/team_lead.md` rule 11) found that
nothing under `spec/` or `old_spec/` moved since review 6 — `git diff
--name-only 8f723d7 HEAD -- spec/ old_spec/` answers nothing — and the phase
still began with its `spec_specialist` pass, which read the working spec, its
mirror, the seven amendment items and the pin procedure and recorded its verdict:
every asked-for clause is in force in exactly one file, none is stated nowhere,
none is still refused, and the mirror's id set equals the English one.

| Reading taken at this step | Command | Value |
| --- | --- | --- |
| the gate | `-m unittest discover -s tests` | `Ran 1959`, `OK (skipped=6)`, exit 0 — two samples, **202.867 s** before this step's two documents and **201.380 s** after them, no bound claimed (`L6`, `RS-362`) |
| the floor, three ways | `scan_test_methods(Path("tests"))`; `contracts.SUITE_FLOOR`; the floor module's two declarations | **1959 over 70 modules** = `1959` = the assignment beside `self.assertEqual(FLOOR, 1959, …)` |
| the twelve increment suites | one `-m unittest` invocation over the twelve modules | `Ran 329`, `OK (skipped=5)` = 17 + 12 + 7 + 39 + 21 + 5 + 14 + 23 + 34 + 74 + 52 + 31 |
| the specification gate and the carrier module | the six modules `RD-297` names; then `tests.test_carrier_figures` on both interpreters and `tests.test_v250_floor` on 3.11.16 | `Ran 143`, `OK` = 44 + 23 + 6 + 33 + 16 + 21; `Ran 33`, `OK` · `Ran 33`, `OK` · `Ran 3`, `OK (skipped=1)` |
| five census rows, one module per process on 3.11.16 | `/usr/bin/python3 -m unittest tests.<module>` | `test_design_asbuilt` 31, `test_design_checklist` 52, `test_web_providers` 34, `test_web_transcript` 32, `test_web_usage` 45 — each equal to its tabled row |
| the six skipped limbs | `-m unittest -v` over the three modules that skip | 4 `test_web_runtime` + 1 `test_web_limbs` + 1 `test_web_usage`; three of the four runtime skips are the absent runtime root (`RS-267`) and the mode limb (`RS-262`), not `AF_UNIX` |
| the blob and the pin | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`; `pins.measure()`, `pins.verdict()`; `git show --name-only` on the four pin rows | `2d27b805…f192` / **4702**, `pinned` at `9d3c7fb`; every pin commit touches `orchestration/pins.py` alone and every row of the pin table reproduces |
| the finding-id sets | `grep -oE "\bRF-[0-9]+\b"` and `\bRV-[0-9]+\b` over the three documents | 21 / 21 / 21 review ids; `RV-1`…`RV-14` in the note and the release record, `RV-1`…`RV-17` here |
| the three carrier defects | the three reproductions of review-6 §4, re-run here | all three **stand** at this commit, unchanged: the two rows end at `:418`/`:419`, the `I7` cell states 23 where the module reads 33, and the release record names five of six skips |
| what this step writes | `git status --short` before the commit | this file and the task note — documents only |

### Decisions of this attempt

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-455 | the phase ran its own `spec_specialist` pass and the specification gate stands at the unchanged blob `2d27b805…f192` / 4702 | `agents/team_lead.md` rule 11 asks the pass of every phase boundary; the blob did not move, so no verdict is re-issued and the withheld ITSO verdict stays at the blob it binds (`RD-331`) | — | `RS-296`, `RS-297` |
| RD-456 | the ten increments are recorded as `P0` met; `I1`, `I2b`, `I3`, `I4a`, `I5`, `I6` and `I7` met with reservations; `I2a` and `I4b` met | each acceptance cell has its evidence at this commit, and review 6's acceptance of the run in `dev` with reservations at `5e260e8` closes the three carrier defects for this step (`agents/team_lead.md` rule 10); re-failing them would be the error `RD-351` names | — | `RV-15`, `RV-16`, `RV-17` carried, `RS-376`…`RS-381` opened |
| RD-457 | the run's remaining list is **empty**: all ten planned increments of the plan's §4 have landed | the plan scopes ten increments and delivers every one (`R-A-55`); nothing is deferred beyond reservations that carry an owner and a reopen condition | — | — |
| RD-458 | the `spec_specialist`'s and the `tester`'s observations that no reservation owned become `RS-376` (the retired `Refused in this build` status, four sites), `RS-377` (the stale "three executable actions" scope sentence), `RS-378` (`orchestration/pins.py:27`'s numeral), `RS-379` (the release record names neither `I4a` nor `I6`), `RS-380` (the plan's verbatim blob sentence is owed in three documents and sits in one) and `RS-381` (the release record's skip causes) | each was measured at this commit, each is one edit, and none crosses a privilege boundary or blocks a delivery in `dev`; `RS-381` is the measured cause of the row `RV-17` owns | — | `RS-376`…`RS-381` |
| RD-459 | this step fixes nothing: the three `RV-15`…`RV-17` edits stay with implement (`RD-447`…`RD-449`), no test row is added so the floor stays **1959** (`RD-394`'s rule), no blob moves, and no secret is recorded | a validation is read-only toward what it judges; a fix inside it would be the boundary `RD-374` drew, and a row added here would move a floor the release record states | — | — |
| RD-460 | nothing is escalated and no question is put to the operator | the findings are one edit each, `dev` blocks on nothing (`agents/team_lead.md` rule 10), and the console owns the step transition | — | — |

### Reservations opened or closed by this step

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-376` | the status `Refused in this build` is retired by `S1-46` and still defined at `spec/orchestrator_gui.md:211-212`, mirrored at `spec/orchestrator_gui.fr.md:202-203` and `old_spec/acpgen_and_monitor.spec:4275-4276`, while `old_spec/acpgen_and_monitor.spec:4251` still describes `R-OG-13.5` as rendering "one `not in this build` row naming its clause" — four sites the repeal did not reach | spec_specialist | each site is marked superseded in place, and one row reads the retired status's own sites |
| `RS-377` | the scope sentence "the served store access and the host-side write service that carry every read and the three executable actions (R-OG-14)" stands at `spec/orchestrator_gui.md:159-160` and `old_spec/acpgen_and_monitor.spec:4198-4199` while `R-OG-16.3` asks five actions and the route table declares six mutating rows | spec_specialist | the sentence names the route table's mutating set, **or** cites `R-OG-16.3` beside `R-OG-14` |
| `RS-378` | `orchestration/pins.py:27` reads "The six-item write of `S1-42`..`S1-46`": that range holds five items and this run's amendment set holds seven, so one of the two numerals is wrong either way | developer | the comment states a numeral its own range supports, and `git log -S` shows no other numeral moved with it |
| `RS-379` | the release record carries no per-increment section: `grep -c "I4a\|I6" docs/releases/v2.5.0.md` answers **0**, so two of the plan's ten increments are named by no row of the version document, though both outcomes are carried | documentalist | the record carries a row per increment, **or** names the ten it delivers |
| `RS-380` | the plan's §5 owes one sentence *verbatim* "in the note, the register and the release document"; only the task note carries it (its blob paragraph), the register paraphrases it and the release record carries neither its figures nor its re-issue clause | documentalist | all three carriers state the sentence with its two pairs of figures and the commit it moved at |
| `RS-381` | the release record's suite-limbs row attributes all four `test_web_runtime` skips to the absent `AF_UNIX`; three are the absent runtime root (`RS-267`) and the POSIX mode limb (`RS-262`), and the row names five of the six skips (`RV-17`) | note owner + documentalist | each skipped limb states its own cause in the row, and all six are enumerated there |
| `RS-296`, `RS-297`, `RS-315`, `RS-330`, `RS-336`…`RS-338`, `RS-348`, `RS-349`, `RS-362`, `RS-364`, `RS-366`, `RS-370`, `RS-371`, `RS-372`…`RS-375`, `RS-301`, `RS-259`…`RS-268` | carried unchanged: this step writes no product, `spec/`, `old_spec/`, `agents/` or test byte and moves no blob | as each names | each row's own condition |
| `RV-15`, `RV-16`, `RV-17` | carried, not reopened: the three carrier defects of review 6 stand at this commit and were closed for this step by the console's `dev` acceptance | implement (the three edits of `RD-447`…`RD-449`) | an edit lands on any of the six sites, or a row reads the claim |
| `RS-275` | stays **closed**: the ITSO verdict is issued at the unchanged blob and no `spec/` or `old_spec/` byte moved at this phase | itso | a `spec/` or `old_spec/` write moves the blob |

### The handover this step leaves

- **Implement**, when the console next runs it: the three edits of `RD-447`…`RD-449`
  (the note's `:418`/`:419` and the two documents that cite them, the `I7` cell's
  33 or its attribution to `72b1cb0`, and the sixth skip in the release record's
  limb row), then `RS-376`…`RS-381` as each owner is available.
- **Spec specialist**: `RS-376` and `RS-377`, both inside the authority or the
  working spec, so both are authority writes with their own pin when taken.
- **Documentalist**: `RS-379`, `RS-380` and the `RV-17` sentence, which `RS-381`
  extends.
- **Console**: the merge with `--no-ff`, the push and the `vX.Y.Z` branch at the
  verified published commit; every increment the plan scoped has landed, so the
  remaining list is empty.

## 4. What this file does not decide

The `prod` answers to the questions above; the twelve typed-request, `nt`,
source-3, AAA-contrast, per-CLI model-selection and design-vocabulary items
belong to the next run's OD report, which the `spec_specialist` folds in under
the blob-pin procedure. No secret is recorded here, and none is committed.

## Reservation accepted by the console: review

Accepted in dev with reservations after 2 returns:
RF-12..RF-16, RF-18 and RF-19 close with plants that redden; RF-20 (S1-48 names a carrier row that does not exist) and RF-21 (test_web_service.py:1103 still a subset assertion the plan named and RD-295 records as raised) block I7 and I2a; RF-17 stays open as RS-301, and the ITSO verdict is restated as issued and withheld over an unchanged blob, which blocks nothing in dev.

## Reservation accepted by the console: review

Accepted in dev with reservations after 2 returns:
RV-5 and RV-6 close on their own reproductions (census table regenerated row by row, both plant directions redden, floor 1955 = AST census = runner), but the corrections ship three one-edit carrier defects of the same class: RV-7 attributes the pre-correction census readings to a0b55f8 where they held at 72b1cb0 (ten sites), RV-9 cites the floor at :54/:84 where the tree reads :57/:87 (six sites), RV-8 states three sentences the tree contradicts. I7 not accepted; P0-I6 unchanged. Tester and ITSO independently reproduce the closure and the same three defects; ITSO re-issues its withheld verdict at the unchanged blob, which blocks nothing in dev. Committed at 83227a5.

## Reservation accepted by the console: review

Accepted in dev with reservations after 2 returns:
Review 6 at 8f723d7: RV-14 closes on its own reproduction and every measurable carrier figure reproduces (gate 1959 OK/skipped=6, spec gate 143 OK, carrier figures 33 on both interpreters, blob 2d27b805/4702 pinned), but three low carrier defects of the release's recurring class remain and each is one edit for implement: RV-15 (the RV-14 row cites :417/:418 for rows that end at :418/:419, in three documents), RV-16 (the I7 cell states test_carrier_figures 23 where the tree carries 33 and the note's own census row says 33), RV-17 (the release record names five of the six skips). I7 not accepted; P0 and I1-I6 keep their verdicts. Tester returns the same three independently; ITSO issues its verdict at the unchanged blob with RS-372..RS-375 and closes RS-275. Committed at 5e260e8.
