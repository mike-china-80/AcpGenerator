# Spec orchestrator GUI — web interface in a Docker container for the ACP flow, the agent profiles and the AI providers

| Key               | Value                                                                 |
|-------------------|-----------------------------------------------------------------------|
| Component version | v2.1 (independent of the release version, Part B §20.1 V1)            |
| Date              | 2026-12-07                                                            |
| Status            | Draft, not in force (see §0 and §13)                                  |
| Deliverable       | Web UI over the ACP run flow, `agents/` profiles and local AI providers, served on the host on loopback this cycle; the container limb is deferred (R-OG-14.5) |

Changelog: v1.0 to v1.2 were withdrawn from `spec/` at `bf2a923`. v2.0 restored
the text and realigned it on [orchestrator_gui.fr.md](orchestrator_gui.fr.md):
flow launch from the UI (R-OG-11), the AI providers page (R-OG-12), the local
Ollama model (R-OG-13) and the three open points of §13, which v2.1 decides.

Changelog: v2.1 retires four ids as items (R-OG-5.5, R-OG-5.6, R-OG-7.3 and R-OG-10.3 become rows of the withdrawn table of §2), replaces R-OG-12.3 in full (zero key characters, a constant masked form, no key control, ITSO ruling), records the five provider ids refused in this build (R-OG-12.4, R-OG-12.5, R-OG-12.6, R-OG-13.3, R-OG-13.4), mints eighteen ids from one allocation table (R-OG-4.7 to R-OG-4.10, R-OG-5.9, R-OG-5.10, R-OG-7.5, R-OG-8.6, R-OG-8.7, R-OG-10.7, R-OG-11.3, R-OG-11.4, R-OG-13.5 and R-OG-14.1 to R-OG-14.5), adds section 14 (served store access and the host-side write service), moves Tests to §15 and References to §16, decides the three open points of §13, and cites the version rule as V1 of Part B §20.1.

## 0. Standing of this text

This text is a draft. It binds no build until it re-enters through the approval
gate as an amendment of Part A section 2 of
[acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec). Where it and that authority
disagree, the authority wins. The console's own rules are defined there and are
cited here, not restated.

A proposal from the **Product Designer (UX)** or from the **Architect** SHALL
NOT override a clause of this document by itself; it enters through the same
gate (`AGENTS.md`, "Specification custodianship and the blob pin").

## 1. Vision

One web page, served on the host on loopback this cycle, to drive the flow of
ACP runs and the agent profiles of `agents/`, and to manage the AI providers of
this machine. It replaces the earlier idea of a local tkinter window. It is
read-only by default; every mutating action goes through the host-side write
service of §14 after an explicit operator confirmation. The image, the compose
file and the lifecycle limbs are deferred to the next cycle (R-OG-14.5).

## 2. Scope

**In scope.**

- The `orchestration` console seen from the web: runs, steps, phase, open
  decisions, and the launch of a flow on a `.spec` or `.md` file written in
  French or English (R-OG-11).
- The monitoring features of the `achat` component exposed over HTTP (R-OG-5).
- The agent profiles of `agents/`, read-only (R-OG-7).
- The hub REST reads (R-OG-10).
- The AI providers page with subscriptions and usage; the key area holds no key
  character and no control (R-OG-12).
- The local Ollama model (R-OG-13).
- The served store access and the host-side write service that carry every read
  and the three executable actions (R-OG-14).

**Out of scope.**

- Building a GUI for [monitoring.spec](../old_spec/monitoring.spec): the local `achat
  monitor` tkinter window stays what that component defines.
- Docker traffic monitoring and inspection for Ollama: refused, because a second
  control would spend the single mutating action of the local surface
  (`docs/tasks/orchestrator-gui.md`).
- A question log written under `docs/`: open decisions live in the console's
  questions register.
- Direct writes under `spec/` from the UI.
- Any payment, cart or live e-commerce action.
- Key characters and the `Replace`, `Save` and `Remove` controls of the provider
  card: the key area holds zero key characters and no control (R-OG-12.3).
- Served token issuance and consumption, and the hub answer route: no served
  surface mints a token or answers a question (R-OG-10.7, R-OG-6.2).
- Profile editing: no key discipline makes a gatekeeping text web-writable
  (R-OG-7.5).
- The image, the compose file, the healthcheck and the SIGTERM limb: deferred to
  the next cycle with their reopen condition (R-OG-14.5).

### 2.1 Withdrawn ids (v2.1)

These four ids ask nothing in force. Their row states what each one asked, why
it is withdrawn, and where the capability lives now. Their numbers are never
reused: a live id and a withdrawn id together form one dense sequence per
section, so a citation of one of them always resolves to this table.

| Id | What it asked | Why withdrawn | Where the capability lives now |
| --- | --- | --- | --- |
| `R-OG-5.5` | `POST /api/tokens` minted a single-use token for `stop`, `resume` or `retry`, storing only its sha256 | no served surface may mint a token | minted, held and spent by the host-side write service (R-OG-14.3) |
| `R-OG-5.6` | `POST /api/runs/<id>/stop`, `/resume` and `/retry` acted only with a valid, unused, unexpired token | the route only consumed the token withdrawn above | run control behind the same token discipline of the service (R-OG-14.3, R-OG-8.1) |
| `R-OG-7.3` | a profile edit through a draft pane and an explicit confirmation | no key discipline makes a gatekeeping text web-writable | the profile surface is read-only; profile edits stay in the repository (R-OG-7.5) |
| `R-OG-10.3` | `POST /api/hub/questions/<id>/answer` accepted an answer with a single-use hub token | no served surface may mint a token, and the `answered` limb belongs to no surface | answers stay with the `operator_delegate` in the primary thread (R-OG-6.2, R-OG-10.7) |

### 2.2 Allocation of the eighteen ids minted at v2.1

One row per minted id, with the increment that materialises it.

| Id | Subject | Materialised by |
| --- | --- | --- |
| `R-OG-4.7` | the read tier opens the console state read-only: `mode=ro`, `PRAGMA query_only=1`, `busy_timeout` 250 ms, no create, lock or recovery, `application_id` verified | `W1a` |
| `R-OG-4.8` | pages and assets are served same-origin only, with no external asset and no CDN (host limb of the container clause) | `W1b` |
| `R-OG-4.9` | the store gate: `ENFORCED`, `DEGRADED`, `UNMEASURED`, presence before the verdict, fail closed, an opt-in that admits only the literal `1` and only `DEGRADED`, refused before the bind, one `WARNING` | `W1a` |
| `R-OG-4.10` | every request: a mandatory `Host` equal to the bound loopback authority, `Origin` same-origin when present and required on non-safe methods, `405` with the row's own `Allow` set, connection timeout and header cap | `W1b` |
| `R-OG-5.9` | REST reads for machine consumers: counts equal the console verbs, one masked stderr line per call, `audit` unchanged | `W5` |
| `R-OG-5.10` | every read route has no side effect: a full crawl leaves the store, the transcripts and the `.lock` set byte-identical | `W1a` |
| `R-OG-7.5` | profile bodies are read-only, no `POST` under `/api/profiles`, the page walk leaves `agents/` byte-identical | `W4` |
| `R-OG-8.6` | the write service absent: every mutating route answers `503`, one sanitized `Error: ` line, the store byte-identical | `W6` |
| `R-OG-8.7` | no key character and no suffix of length 4 or more in any response, log line, audit row, store byte or tracked file, with the git-side limb | `W8` |
| `R-OG-10.7` | every hub read is a GET, and no served route mints or consumes a hub token | `W5` |
| `R-OG-11.3` | the launch: the exact argv, `cwd` the workspace, `stdin` `DEVNULL`, a minimal environment, stdout drained to EOF and never waited on | `W7` |
| `R-OG-11.4` | a path outside `spec/` is refused: one `Error: ` line, no run | `W7` |
| `R-OG-13.5` | a refused control renders as one `not in this build` row naming its clause, and no acceptance check asserts the behaviour of a refused control | `W8` |
| `R-OG-14.1` | one host-side write service is the only writable opener: one `Store` per mutation inside `try`/`finally`, `worker_lock(run_id)`, no signal, no `os.kill` | `W6` |
| `R-OG-14.2` | transcript rotation: the dry run is the default and moves no byte, `409` on `Store.running_attempt_ids()`, an archived transcript still reads, no archive is overwritten, no route deletes or prunes | `W6` |
| `R-OG-14.3` | run control through the console's token discipline: the service mints, holds and spends the token, and never renders it | `W6` |
| `R-OG-14.4` | the read-only opener contract: nine names plus `transcript_path`, `lock`, `recover` and `write` raising `WorkflowError`, `recover=False` on every call, no `state.Store` under `orchestration/web/` | `W1a` |
| `R-OG-14.5` | the container limb is deferred to the next cycle with its reopen condition, and nothing in this cycle claims it | `W10` (the record); the limb itself is out of this cycle (`RS-01`) |

## 3. Glossary

- **ACP**: agent control plane, the `orchestration` console (`docs/orchestration.md`).
- **Run**: one tracked execution with named steps.
- **OD**: operator decision, a multiple-choice question posed to the operator.
- **Profile**: one role definition file `agents/<id>.md`.
- **Recommended option**: the OD option marked `recommended`.
- **Provider**: a vendor whose agent CLI can run on this machine.
- **Loopback bind**: the listen address `127.0.0.1`.
- **Read-only opener**: the one access path that opens the console state with
  `mode=ro` and never writes (R-OG-14.4).
- **Store gate**: the start-time verdict on the console state, `ENFORCED`,
  `DEGRADED` or `UNMEASURED` (R-OG-4.9).
- **Host-side write service**: the one process that opens the console state for
  writing, reached on its declared local socket (R-OG-14.1).
- **Service token**: the single-use value the write service mints for one run
  control action, holds and spends; it is never rendered (R-OG-14.3).
- **Refused in this build**: contracted here, not delivered this cycle, rendered
  as one `not in this build` row naming its clause (R-OG-13.5).

## 4. Platform constraints (R-OG-4)

- R-OG-4.1 The component SHALL ship as a Docker image built with `docker build`
  from a `Dockerfile` next to this spec: `FROM python:3.14-slim`, a non-root
  user, the application copied read-only, a `HEALTHCHECK` on the loopback status
  route. The image is deferred with R-OG-14.5 (`BLK-IMAGE-PULL`). *Check:* the
  build succeeds and the healthcheck turns healthy.
- R-OG-4.2 The port SHALL be published on `127.0.0.1` only; a non-loopback bind
  SHALL be refused with one `Error: ` line and exit 1, without echoing the
  value. The publication half of this clause is deferred with R-OG-14.5. *Check:*
  `ORCHESTRATOR_GUI_BIND=0.0.0.0` is refused at exit 1 with one `Error: ` line
  and no socket, while the paired loopback start opens its listener.
- R-OG-4.3 The console state SHALL be mounted read-only, and no secret SHALL
  enter the container: not the image, not its environment, not a request it
  serves. The container half of this clause is deferred with R-OG-14.5; its
  opener limb is R-OG-4.7. *Check:* `docker inspect` shows no secret, and a
  planted provider key is found nowhere in the container.
- R-OG-4.4 The server SHALL shut down cleanly on SIGTERM. This life cycle limb is
  deferred with R-OG-14.5 (`BLK-SIGTERM`). *Check:* `docker stop` exits 0 within
  the grace period.
- R-OG-4.5 The UI SHALL meet WCAG 2.2 AA: keyboard-operable, no meaning by color
  alone, focus visible. Rendered pixels are out of reach of this host
  (`BLK-WEB-RENDER`); the in-process limb is asserted. *Check:* a keyboard-only
  pass is recorded in the task note, and the in-process accessibility test
  asserts one `aria-live` region, one `<button aria-pressed>` control, visible
  focus styles and one `<h1>` per page.
- R-OG-4.6 Pages SHALL be static HTML plus minimal same-origin JavaScript, with
  no external URL and no CDN. *Check:* a rendered page loads nothing from a
  non-loopback address, and its markup carries no `https?://` occurrence outside
  a comment, while the paired page carrying one external `<script src>` reddens
  the same scan.
- R-OG-4.7 The read tier SHALL open the console state through one read-only
  opener: a `file:` URI opened with `mode=ro`, `PRAGMA query_only=1` on every
  connection, `busy_timeout` 250 ms, no creation of a missing file, no lock file
  and no recovery, and the store's `application_id` verified before the first
  query. *Check:* on a seeded root the opener opens with `query_only` at `1` and
  a `CREATE TABLE` on it raises `OperationalError`; a root without
  `state.sqlite3` and a store whose `application_id` differs are each refused
  with one `Error: ` line; and the gate corpus (hot journal, unstamped store, a
  concurrent writer past `busy_timeout`, an absent file) fails closed.
- R-OG-4.8 The host SHALL serve every page and every asset from its own origin
  only: no external URL, no CDN, no remote font, and no `<script src>`,
  `<link href>` or `@import` outside the bound loopback authority. The container
  limb of this clause is deferred with R-OG-14.5 (`BLK-IMAGE-PULL`). *Check:* a
  crawl of every served page resolves every subresource URL to the bound
  loopback authority and finds zero `https?://` occurrence outside a comment,
  and the paired page carrying one external `<script src>` makes the same crawl
  fail.
- R-OG-4.9 The start SHALL take a store gate with three verdicts, `ENFORCED`,
  `DEGRADED` and `UNMEASURED`, and SHALL order presence before the verdict: the
  store is found first, measured second, never the reverse. The gate SHALL fail
  closed. `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE` SHALL admit the literal `1`
  and nothing else, and SHALL lift `DEGRADED` only. A refusal SHALL happen
  before the bind and SHALL write exactly one `WARNING` line. *Check:* four legs
  on one seeded root: an `UNMEASURED` store with the opt-in at `1` exits `1`,
  writes no `WARNING` and opens no socket; a `DEGRADED` store with the opt-in
  unset exits `1`; a `DEGRADED` store with the opt-in at `1` exits `0`, writes
  exactly one `WARNING` and serves; a planted `ENFORCED` verdict exits `0` with
  zero `WARNING`.
- R-OG-4.10 Every request SHALL carry a `Host` header equal to the bound loopback
  authority; an absent, foreign or foreign-port `Host` SHALL be refused before
  routing. `Origin`, when present, SHALL equal the page's own origin, and SHALL
  be required on every method other than `GET` and `HEAD`. A wrong method on a
  known path SHALL answer `405` with the `Allow` set of that path's own method
  set. Every connection SHALL carry a read timeout and a header-size cap. The
  container limb of this clause is deferred with R-OG-14.5
  (`BLK-IMAGE-PULL`). *Check:* a `Host` naming another port answers `403` before
  routing; a `POST` on a `GET`-only path answers `405` whose `Allow` equals that
  path's declared method set, and answers `403` when `Origin` is withheld; an
  absent `Origin` on `GET /` answers `200`; a header block past the cap answers
  `400` or `431` with no traceback; and a connection that sends nothing is
  closed at the timeout.

## 5. Monitoring over HTTP (R-OG-5)

Read routes are GET and have no side effect (R-OG-5.10). Every read route is
served through the read-only opener of R-OG-14.4.

- R-OG-5.1 `GET /api/runs` SHALL list every run with id, kind, intention, phase
  and creation date (`achat runs list`). *Check:* rows match the verb.
- R-OG-5.2 `GET /api/runs/{id}` SHALL return the status of the run and of each
  step, refreshed client-side every second (`achat status`). *Check:* fields
  match the verb.
- R-OG-5.3 `GET /api/runs/{id}/steps/{step}` SHALL return the attempt history of
  one step (`achat show`). *Check:* attempts match the verb.
- R-OG-5.4 `GET /api/runs/{id}/transcript?raw=&last=` SHALL return the redacted
  transcript with a live tail (`achat transcript`). *Check:* a planted secret
  renders `***REDACTED***`, also under `raw`, and the same body carries a benign
  marker so the absence cannot pass on an empty response.
- R-OG-5.7 `POST /api/transcripts/rotate?max_bytes=&dry_run=` SHALL gzip
  oversized transcripts (`achat rotate-transcripts`), under the discipline of
  R-OG-14.2. *Check:* a dry run at `max_bytes` `1` leaves every transcript
  byte-identical, and the paired live rotation gzips the oversized file.
- R-OG-5.8 `GET /api/mcp/{runs_list|status|show|transcript}` SHALL mirror the
  read-only MCP tools with the same redaction (R-OG-14.4). *Check:* the four
  slugs answer `200` and the ten non-mirrored tool names answer `404`, with one
  of those names proven present in `TOOLS`.
- R-OG-5.9 The REST reads SHALL serve machine consumers the same rows the console
  verbs print: every id set and every count SHALL equal the console verb's on
  the same seeded root. Each call SHALL write exactly one masked line to stderr.
  A read SHALL write no `audit` row. *Check:* `GET /api/runs`,
  `GET /api/hub/questions` and `GET /api/hub/jobs` return the id sets and counts
  of the console's run list, its questions register and its step history; one
  stderr line appears per call; the `audit` row count is identical before and
  after; and no served body matches `[0-9a-f]{64}`.
- R-OG-5.10 Every read route SHALL have no side effect: one crawl over every
  served read route SHALL leave the store, the transcripts and the `.lock` set
  byte-identical. *Check:* the `sha256` of the seeded store, the `sha256` of
  every transcript and the sorted set of `.lock` names are identical before and
  after the crawl, while the paired `recover=True` read of the same run creates
  one `.lock` and changes the store `sha256` on a copy of that root.

## 6. Flow and open questions (R-OG-6)

- R-OG-6.1 The main page SHALL show the run list, each step's status refreshed
  every second, and every open OD and clarification question with its numbered
  options and the `recommended` one clearly marked. *Check:* a seeded OD carries
  the marker on exactly one option.
- R-OG-6.2 The page SHALL NOT answer a question: answers go through the
  `operator_delegate` in the primary thread, and no served route answers one
  (R-OG-10.7). *Check:* no page carries an answer control and no route accepts
  an answer.
- R-OG-6.3 `GET /api/od-report` SHALL render the OD follow-up report read-only.
  *Check:* one row per OD entry.
- R-OG-6.4 Open questions SHALL be read from the console's questions register
  (authority §11.5), which a run fills when it stops on them without reading
  stdin (`R-A-20`), and the run phase SHALL be the one recorded at creation for
  `dev` or `prod` (authority §11.2). *Check:* the page and `orchestration
  questions RUN_ID` list the same questions, and both carry the phase the run
  was created with.
- R-OG-6.5 The run phase SHALL be shown as recorded by the console (authority
  §11.2), and SHALL NOT be editable. *Check:* the value matches `status` line 1,
  and the page carries no control that would set it.

## 7. Agent profiles (R-OG-7)

- R-OG-7.1 `GET /api/profiles` SHALL list every `agents/*.md` profile with the
  quality dimension it gates. *Check:* the id set equals the files.
- R-OG-7.2 `GET /api/profiles/{id}` SHALL return the profile's full text.
  *Check:* body equals the file.
- R-OG-7.4 If the authority blob pin moved on disk, the UI SHALL show `pin:
  moved (re-pin required)` read-only. *Check:* a perturbed copy of the authority
  file renders it, and the unperturbed file renders no banner.
- R-OG-7.5 The profile surface SHALL be read-only: no route SHALL serve `POST`,
  `PUT`, `PATCH` or `DELETE` under `/api/profiles`, and no page or asset SHALL
  carry an edit, save, upload or draft control. *Check:* every non-safe method
  under `/api/profiles` answers `405` with its `Allow` set, `POST
  /api/profiles/developer` answers `405`, and a full page walk leaves the
  `sha256` of every `agents/*.md` byte-identical with `git status --porcelain --
  agents/` empty.

## 8. Security and guardrails (R-OG-8)

- R-OG-8.1 Every mutating action SHALL go through the host-side write service of
  §14: run control (R-OG-14.3), transcript rotation (R-OG-14.2) and flow launch
  (R-OG-11.3), each with the service's single-use token or an explicit
  confirmation. *Check:* each of the three is refused when the token is withheld
  and when the confirmation is declined, and each acts exactly once when both
  are given.
- R-OG-8.2 The UI SHALL never initiate a process kill or an autonomous stop.
  *Check:* a scan of `orchestration/web/` finds zero `os.kill`, `signal.` and
  `control.` call, and the same scan finds a planted `os.kill(` in a copy of one
  of those modules.
- R-OG-8.3 Transcripts SHALL be redacted at write and at read, with permissions
  `0600`; the mode limb is blocked on this host (`BLK-POSIX-MODE`) and is never
  claimed green. *Check:* planted secrets appear in no response, and a planted
  `os.stat_result` with a widened mode makes the refusal check redden.
- R-OG-8.4 Error responses SHALL carry no local path, credential or environment
  value. *Check:* a forced error is one sanitized `Error: ` line.
- R-OG-8.5 State-changing routes SHALL require same-origin requests. *Check:* a
  `POST` carrying a valid service token and a foreign `Origin` answers `403`,
  and the same `POST` with the page's own `Origin` acts.
- R-OG-8.6 When the host-side write service of §14 is absent, every mutating
  route SHALL answer `503`, write one sanitized `Error: ` line (R-OG-8.4), and
  leave the store byte-identical. *Check:* with the socket absent each mutating
  route answers `503`, exactly one `Error: ` line is written per call, and the
  store `sha256` is unchanged; with the service listening on the same socket the
  same route answers other than `503`.
- R-OG-8.7 No key character and no suffix of length 4 or more SHALL appear in any
  response, log line, audit row, store byte or tracked file, and not one of the
  nine provider key names SHALL be tracked by git. *Check:* a scan over the
  crawl corpus, stderr, the `audit` rows, the store bytes and `git ls-files`
  finds no suffix of length 4 or more of a planted key and no tracked path
  carrying one of the nine key names, while the paired planted key in a served
  body is found, and `git check-ignore` confirms the key file is ignored.

## 9. Logs and exit codes (R-OG-9)

- R-OG-9.1 The server SHALL log to stdout at INFO, DEBUG with
  `ORCHESTRATOR_GUI_VERBOSE=1`, and WARNING and above on stderr. Exactly three
  environment names SHALL be read: `ORCHESTRATOR_GUI_BIND` (R-OG-4.2),
  `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE` (R-OG-4.9) and
  `ORCHESTRATOR_GUI_VERBOSE`, each admitting the literal `1` only, each misuse a
  usage error before the bind. *Check:* a refused mutation writes one WARNING
  line, `ORCHESTRATOR_GUI_VERBOSE=2` exits `1` with one `Error: ` line before
  the bind, and a planted fourth environment name changes no served value.
- R-OG-9.2 Exit code SHALL be `0` on clean shutdown and `1` with a sanitized
  `Error: ` line on bind refusal or missing state mount. *Check:* a start without
  the mount exits 1.

## 10. Hub REST API (R-OG-10)

- R-OG-10.1 `GET /api/hub/status` SHALL return the aggregated status of the
  project. *Check:* counts match the console.
- R-OG-10.2 `GET /api/hub/questions` SHALL return every pending question with its
  options and the `recommended` one marked. *Check:* a seeded OD appears whole.
- R-OG-10.4 `GET /api/hub/jobs` SHALL return, per run, steps, attempts, retries,
  elapsed time and the decisions register. *Check:* it matches `status`/`show`.
- R-OG-10.5 Every hub call SHALL be logged to the process log with its secrets
  masked; a hub read SHALL write no `audit` row (R-OG-14.1). *Check:* a crawl of
  the hub reads writes one masked line per call to the process log, and no line,
  body or audit row holds a planted secret.
- R-OG-10.6 No hub route SHALL mutate: the only mutating routes of the served
  surface are the three actions of §14. *Check:* every hub route in the route
  table is a read, the route table's mutating entries are exactly the three
  actions of §14, and every other method on a hub path answers `405` with its
  `Allow` set.
- R-OG-10.7 Every hub read SHALL be a GET, and no served route SHALL mint or
  consume a hub token. *Check:* the route table's hub entries are `GET` only, a
  scan of `orchestration/web/` finds no token mint and no token spend while the
  same scan finds the service's own mint in its module, `POST /api/hub/tokens`
  and `POST /api/tokens` answer `404`, and `GET /api/hub/status` answers `200`
  on a seeded root.

## 11. Flow launch (R-OG-11)

- R-OG-11.1 The UI SHALL let the operator launch a flow on a `.spec` or `.md`
  file of `spec/`, written in French or English, after confirmation. *Check:* one
  run is created from the chosen file's content; a declined confirmation creates
  none.
- R-OG-11.2 A launched run SHALL follow the console's rules: no read of stdin
  (`R-A-20`), the `--max-retries` default of 50, and a phase `dev` or `prod`
  chosen at creation (authority §11.2). *Check:* the created run matches `start
  <spec-file>` from the terminal.
- R-OG-11.3 The launch SHALL spawn the child `[sys.executable, "-m",
  "orchestration", "start", <absolute path>, "--phase", <dev or prod>,
  "--no-deliver"]` with `cwd` the workspace, `stdin` `DEVNULL`, a minimal
  environment, and `stdout` drained to EOF; the request SHALL NOT wait on the
  child. *Check:* a stub interpreter records exactly that argv, that `cwd`,
  `DEVNULL` and the minimal environment key set, the run id is read from the
  first `stdout` line, the request returns before the child exits, and a
  declined confirmation records no spawn.
- R-OG-11.4 A path outside `spec/` SHALL be refused: one `Error: ` line and no
  run. *Check:* a relative path with a `..` segment, an absolute path outside
  `spec/` and a symlink resolving outside `spec/` each write one sanitized
  `Error: ` line with the `runs` count unchanged, and the paired
  `spec/orchestrator_gui.md` creates exactly one run.

## 12. AI providers (R-OG-12) and local model (R-OG-13)

Everything on this page is local to this machine: subscriptions and keys SHALL
NOT be shared with a common project.

- R-OG-12.1 The page SHALL show one card per provider: Anthropic (Claude Code),
  Google (Antigravity), OpenAI (Codex CLI), Mistral (Vibe CLI), OpenRouter
  (through OpenCode), Qwen Code (Alibaba) and Kimi Code (Moonshot AI), each with
  a "Use this provider" button, the installed version and the state "Connected"
  or "Ready for agents". *Check:* seven cards on a seeded machine state.
- R-OG-12.2 A card SHALL offer subscription mode, with no key field, or API key
  mode. Codex CLI SHALL be subscription only. *Check:* the Codex card has no key
  field.
- R-OG-12.3 In API key mode the card SHALL carry no key control. The key area
  SHALL hold zero key characters, a constant masked form `********` identical
  for every seeded key state, and SHALL offer no `Replace`, `Save` or `Remove`
  control; the host command that sets the key SHALL appear as inert text with no
  form target (ITSO ruling). *Check:* a scan of every served page and asset finds
  zero key characters in the key area, one constant masked form across every
  seeded key state, no control matching `/replace|save|remove/i` and no
  `type="password"` field, and the host command present as text inside no form.
- R-OG-12.4 The page SHALL show usage as a percentage with its reset (session,
  `weekly_all`, 7-day window, monthly subscription); an exhausted quota SHALL
  show the refusal date and the reading taken at the CLI's last call. Refused in
  this build (`RS-06`): no usage probe leaves the machine. *Check:* the
  R-OG-12.4 row renders one `not in this build` row naming this clause
  (R-OG-13.5), and the crawl records no outbound request.
- R-OG-12.5 Where a provider publishes no percentage (Antigravity), the page
  SHALL show the hub's own measure: tokens used in the current window, an
  estimate drawn from exhausted windows, and the runs behind it. Refused in this
  build (`RS-06`). *Check:* the R-OG-12.5 row renders one `not in this build` row
  naming this clause, and the seeded tokens-used figure is absent from every
  served body.
- R-OG-12.6 A "Test" button SHALL report the number of models detected. Refused
  in this build (`RS-06`): the probe needs a live provider call. *Check:* the
  R-OG-12.6 row renders one `not in this build` row naming this clause, and a
  disconnected card still renders its state.
- R-OG-12.7 For an agent not yet connected (Qwen Code, Kimi Code), the page SHALL
  show how to sign in from a WSL terminal: `qwen`, then `kimi login --region
  global`, or the optional host script `./host_bridge/agent_clis_setup.sh`, which
  this repository does not carry and which is a host prerequisite. The Kimi for
  Coding subscription is not read; API key mode shows the Moonshot balance.
  *Check:* the instructions render for a disconnected card.
- R-OG-13.1 The Ollama card SHALL show whether it is enabled, the image
  `ollama/ollama:0.40.21`, the started version, the NVIDIA GPU and a "Stop"
  button. Stopping SHALL keep the models; that limb needs a live container and is
  deferred with R-OG-14.5. *Check:* the card renders its state from seeded host
  state, and the model list is identical before and after a stop request.
- R-OG-13.2 The OpenAI-compatible API SHALL listen on
  `http://127.0.0.1:11434/v1` only, because Ollama has no authentication.
  *Check:* the port is not reachable on another address.
- R-OG-13.3 The card SHALL list models with size and quantization, with
  "Measure", "Download" and "Uninstall". Refused in this build (`RS-06`): each is
  an egress or a process spawn. *Check:* the three controls each render their
  confirmation, and confirming one renders one `not in this build` row naming
  R-OG-13.3 with the model list unchanged.
- R-OG-13.4 "Measure" SHALL probe native tool calls: a model that answers with a
  native tool call MAY serve agent runs through OpenCode; one that answers in
  text SHALL be limited to Discussions. The selection rule is delivered, the
  probe is refused in this build (`RS-06`). *Check:* a text-only model cannot be
  selected for a run on seeded model state, and confirming a "Measure" renders
  one `not in this build` row naming R-OG-13.4.
- R-OG-13.5 A control refused in this build SHALL render as one `not in this
  build` row naming the clause that refuses it, and no acceptance check SHALL
  assert the behaviour of a refused control: a refused clause is verified by its
  refusal rendering, never by the action it describes. *Check:* each of
  R-OG-12.4, R-OG-12.5, R-OG-12.6, R-OG-13.3 and R-OG-13.4 renders exactly one
  `not in this build` row naming its own clause, and a planted refusal row that
  names no clause makes the scan redden.

## 13. Open points (decided at v2.1)

1. **Write path. DECIDED.** Launching a flow, rotating a transcript and
   controlling a run write on the host, while R-OG-4.3 mounts the state
   read-only. The decision is the host-side write service of §14 (`D-02`,
   `D-05`): one service opens the store for writing, no page and no route does,
   and the secret exclusion of R-OG-4.3 stands.
2. **Authority. DECIDED.** Part A section 2 admits no web surface and no network
   listener. That is amended through the approval gate at Part A section 22, in
   `T2` of this cycle, which carries this component's minimum clauses.
3. **Key hint. DECIDED.** Showing the last characters of a key is refused. The
   key area carries zero key characters and no key control (`D-04`, R-OG-12.3).

## 14. Served store access and the host-side write service

Every read goes through the read-only opener of R-OG-14.4; every write goes
through the one host-side write service of R-OG-14.1, reached on its declared
local socket, and no route opens the console state for writing. R-OG-14.1 to
R-OG-14.3 state the service, R-OG-14.4 the access path every read uses, and
R-OG-14.5 the limb this cycle does not carry.

- R-OG-14.1 One host-side write service SHALL be the only writable opener of the
  console state: one `Store` per mutation inside a `try`/`finally`, under
  `worker_lock(run_id)`, with no signal sent and no `os.kill` call. The `audit`
  table SHALL be written only inside a mutation transaction of that service,
  together with the mutation and the token spend; a hub read SHALL log to the
  process log only (R-OG-10.5). *Check:* a static scan of `orchestration/web/`
  finds zero `Store(` open, zero `worker_lock`, zero `os.kill` and zero
  `signal.` call, one mutation records one `Store` open and one
  `worker_lock(run_id)` with the `finally` releasing it, an injected failure
  leaves neither the audit row nor the mutation nor the spent token, and the
  paired successful mutation leaves all three.
- R-OG-14.2 Transcript rotation SHALL be a mutation of that service: the dry run
  SHALL be the default and SHALL move no byte, the call SHALL answer `409` while
  `Store.running_attempt_ids()` is non-empty and SHALL NOT key that refusal on
  `runs.paused`, a rotated transcript SHALL still read, a second rotation SHALL
  NOT overwrite an existing archive, and no route SHALL delete or prune a
  transcript. *Check:* a dry run at `max_bytes` `1` leaves every transcript
  byte-identical; with one `running` attempt seeded the call answers `409` and
  with none it rotates; the rotated transcript still serves its text; a second
  rotation on the same stem creates a distinct archive; a planted symlink path
  answers `404`; and the route table carries no delete and no prune route.
- R-OG-14.3 Run control SHALL go through the console's token discipline: the
  service SHALL mint the single-use token, hold it and spend it, and no token
  SHALL be rendered, logged or returned to a page. *Check:* stop, resume and
  retry each act once with a fresh token and are refused with no token, an
  expired token and a reused one; a scan of every served body, page, asset and
  of the process log finds no token value; and the same call with the token
  withheld is refused.
- R-OG-14.4 Every read SHALL use one read-only opener that exposes exactly the
  nine names `directory`, `run`, `list_runs`, `steps`, `current`, `history`,
  `attempt`, `questions` and `list_agents`, plus `transcript_path`; `lock`,
  `recover` and `write` SHALL raise `WorkflowError`; every call SHALL pass
  `recover=False`; and no module under `orchestration/web/` SHALL import
  `state.Store`. *Check:* the opener's public attribute set equals those ten
  names and no other, `lock()`, `recover()` and `write()` each raise
  `WorkflowError`, a scan of `orchestration/web/**.py` finds zero `state.Store`
  import and zero `recover=True`, and the paired
  `views.status_lines(store, run_id, recover=True)` control creates one `.lock`
  on a copy of the seeded root.
- R-OG-14.5 The container limb of this component SHALL be deferred to the next
  cycle: R-OG-4.1, the container half of R-OG-4.3, R-OG-4.4, the publication
  half of R-OG-4.2, the container limbs of R-OG-4.8 and R-OG-4.10, and the
  container limbs of this section. The UI and the write service run on the host
  on loopback only. The limb SHALL reopen with a digest-pinned image and its
  vulnerability-scan record, and nothing in this cycle SHALL claim it
  (`BLK-IMAGE-PULL`, `BLK-SIGTERM`, `RS-01`). *Check:* no check in this text runs
  `docker build`, `docker stop`, `docker inspect` or an image pull, and each of
  the clauses named here is recorded as deferred with its reopen condition in
  the cycle's register.

## 15. Tests (no auth, no external network)

- Each check above runs offline, on a seeded store and synthetic provider data:
  `tests/support/seed_orchestration.py` drives `orchestration.state.Store`,
  stamps `application_id`, seeds one `running` attempt and writes a stub
  `AGENTS.md` where a console verb is compared. No browser, no image, no network
  call and no `achat` verb as evidence.
- Every assertion that could pass vacuously carries a paired control: the
  `recover=True` read creates one `.lock` on a copy, a planted external
  `<script src>` reddens the crawl, a planted symlink answers `404`, a withheld
  token refuses the same call, a planted `ENFORCED` verdict runs with zero
  `WARNING`, and a planted refusal row that names no clause reddens R-OG-13.5.
- Refusals: absent, expired and reused service token; cross-origin POST on a
  mutating route; non-loopback bind; a path outside `spec/`; a foreign `Host`; a
  wrong method with its `Allow` set; a store that fails the gate.
- Redaction at write and at read, `0600` permissions, the rotation dry run, and
  the key-absence scan over responses, log lines, audit rows, store bytes and
  tracked files.
- No authentication is offered: one operator, loopback only. No request leaves
  the machine, and no test opens the live `.acp-orchestrator/` read-write.

## 16. References

- [orchestrator_gui.fr.md](orchestrator_gui.fr.md): the text this version follows.
- [orchestrator_gui.md](orchestrator_gui.md): the English mirror of this file.
- [acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec): the governing authority.
- [monitoring.spec](../old_spec/monitoring.spec): the `achat` verbs mirrored in §5.
- [AGENTS.md](../AGENTS.md): team workflow and the blob pin.
