# Contributions — orchestrator GUI web console, component v2.0 (plan step, run `30ab5bcbe71e`)

Read-only consultations collected for [orchestrator-gui-v2-plan.md](orchestrator-gui-v2-plan.md).
Ten seats contributed: Project Lead, Functional Analyst, Spec Specialist, Architect,
DBA/DWH Specialist, ITSO, Developer, Tester, Documentalist, Product Designer, plus the
Operator Delegate's five answers. Each contribution keeps its stable finding IDs, its
normative rule wording and its `*Check:*` line, so the task notes can quote a rule by ID
after approval.

Measurements are the seats' own, taken at `eac5d1c` on branch `task/orchestrator-gui`
unless a row states otherwise; the tree was clean at `7d9a83c` when this record was
written, and both pinned blobs are byte-identical at the two commits. The acceptance
matrix is the Tester's (§9); the refusals, the fixtures and the protocol live there too.

---

## 1. Project Lead (`team_lead`) — coordination frame

Baseline: `git rev-parse HEAD` → `7d9a83c`; `git status --porcelain` → empty before this
step's two files (77 paths at 20:51 from a concurrent `spec/ → old_spec/` sweep, withdrawn).
Request blob `28ab347f…ae08` / 268 lines; authority `cd3ce4c4…941e8` / 3745, pin `7e9d2a2`.
Guard set run in this step: `test_spec_blob_pin test_web_ownership test_static_scans
test_spec_truthup test_design_checklist test_spec_authority
test_orchestration_component_version` → **Ran 174, OK**.

### 1.1 Seats and waves

| Wave | Seats | Why this seat, this wave |
| --- | --- | --- |
| 1 | analyst, spec_specialist, architect, itso | The analyst fixes the outcomes and the increment cut; the spec_specialist owns the amendment package and the gate; the architect settles the process boundary the operator's open point 1 created; the ITSO owes the open-point-3 ruling the operator is waiting for |
| 2 | dba_dwh_specialist, developer, product_designer | The DBA needs the single-writer boundary before ruling on locks and the store gate; the developer sequences after the transport and the key ruling; the designer needs the failure states the boundary creates |
| 3 | tester, documentalist, operator_delegate | The tester writes the matrix against the 49 items and the settled routes; the documentalist needs every landed ID; the delegate answers the batch once the blocking rows exist |

Nested delegation is not available to `team_lead` in this client: its assignments were
dispatched from the primary thread in these three waves. **No role was unavailable.**

---

## 2. Functional Analyst (`analyst`)

Measurements: 49 requirement items / 49 `*Check:*` / 57 `SHALL` + 3 `SHALL NOT` + 1 `MAY`;
10 tables in `state.py`; `views.py:37 RECOMMENDED_MARKER`; partial unique index
`question_options_recommended`; `ls agents/*.md` → 11; `P test_orchestration_questions
test_web_ownership test_spec_blob_pin` → **Ran 76, OK**. Carried `AN-03`, `AN-05` and
`T-OG-0` are **already shipped**: the OD panel's data layer exists and is not re-cut.

### 2.1 BLOCKING — pin before approval

| ID | Problem | Rule to pin | `*Check:*` |
| --- | --- | --- | --- |
| `OG2-Analyst-01` | `§13.1` offers two write carriers; `OD-1` answered one, and `R-OG-4.3` still reads read-only while `§5`/`§8` assume writes | **`R-OG-4.7`** — the console state SHALL be mounted read-only; every mutating action SHALL be carried by one host-side write service; the only writable mount SHALL be the request spool, holding no secret | after a page walk plus one mutating attempt the store's `sha256` and `total_changes == 0` are unchanged and `docker inspect` shows the state `ro` |
| `OG2-Analyst-02` | v2.0 never says how the container reaches the host; the authority's §2 refuses a listener and `V15` counts importers | **`R-OG-8.6`** — the channel SHALL be one declared `AF_UNIX` socket, never TCP; the container SHALL import no socket module beyond its own listener and client | network-importer set equality; `grep -rn 'host.docker.internal\|11434\|create_connection'` in the container roots → 0 |
| `OG2-Analyst-03` | `R-OG-5.5` restores a minting route with a constant `confirm: true`, which is not a second factor | **`R-OG-5.5`** — no route SHALL mint, extend or list a token; a token SHALL be issued only by `issue-token`, printed once, stored as sha256 only | `POST /api/tokens` and `POST /api/hub/tokens` answer **404 exactly**; no GET body matches `[0-9a-f]{64}` |
| `OG2-Analyst-04` | `R-OG-10.5` mandates a store write on a read route, against read-only state | **`R-OG-10.7`** — a hub read SHALL write one masked line to stderr and SHALL NOT write the store | 20 hub reads → 20 masked stderr lines, `audit` count unchanged, `total_changes == 0` |
| `OG2-Analyst-05` | `R-OG-4.2` (loopback bind, refuse non-loopback) is unsatisfiable once the UI is published | **`R-OG-4.8`** — the container SHALL bind the literal `0.0.0.0`; the only supported publication SHALL be `127.0.0.1:PORT:PORT`; any other SHALL be refused with one `Error: ` line and exit 1 | `PortBindings` → `{"8080/tcp":[{"HostIp":"127.0.0.1","HostPort":"8080"}]}`; `-p 8080:8080` refused |
| `OG2-Analyst-06` | `R-OG-11.1`'s "after confirmation" is the only gate on a run creation, which `R-OG-8.1` requires a token for | **`R-OG-11.3`** — a launch SHALL carry a console-minted single-use token, SHALL accept only an existing `.spec`/`.md` file inside `spec/`, and SHALL record the phase at creation | without a token → 403; `../AGENTS.md` → one `Error: ` line, no run; `runs.request` equals the file bytes |
| `OG2-Analyst-07` | `R-OG-12.3` requires showing the last characters; `OD-3` forbids any key character until the ITSO ruling | **`R-OG-8.7`** — no key character SHALL be rendered or returned; a stored key SHALL render as the constant masked form | a planted key ending `fedc`: no response body contains it; the card renders the constant |
| `OG2-Analyst-08` | `R-OG-7.3` (profile edit) is restored and no authority clause says `agents/` is writable | **`R-OG-7.5`** — the profile view SHALL be GET-only; no route SHALL write under `agents/` or `spec/` | no POST under `/api/profiles`; `git status --porcelain -- agents/ spec/` empty after a page walk |
| `OG2-Analyst-09` | Three `*Check:*` lines name non-executable operands (an `achat` verb, a tool slug, an operand-less pin) | **`R-OG-2.1`** — every cited verb SHALL resolve in the console parser or `mcp.TOOLS`; the slug map SHALL be one declared table | per cited token, membership in the verb set; slug map total over the four read tools only |
| `OG2-Analyst-10` | `R-OG-13.2` (Ollama on `127.0.0.1:11434` only) cannot be read from inside the container, and `13.1`'s Stop is a host action | **`R-OG-13.5`** — the Ollama card SHALL render state obtained from the write service; the container SHALL open no connection to port 11434 | static scan for `11434` in the container roots → 0; Stop requires a token |

### 2.2 NON-CRITICAL — bypass candidates (owner · reopen)

`OG2-Analyst-11` usage fallback applies to any provider publishing no percentage (owner
`developer`, reopen when one does) · `OG2-Analyst-12` "Connected"/"Ready for agents" has no
per-provider source (owner `developer`, reopen when a CLI exposes a stable status) ·
`OG2-Analyst-13` `0600` unmeasurable on this mount, container-scoped evidence plus `icacls`
(owner `tester` + `itso`, reopen on a POSIX host) · `OG2-Analyst-14` `12.7` names an
untracked host script (owner `documentalist`, reopen when tracked) · `OG2-Analyst-15` the
Ollama items sit under heading `## 12` while `## 13` is *Open points* (owner
`spec_specialist`, reopen at the next component fold) · `OG2-Analyst-16` §2 forbids a
question log under `docs/` while `6.3` renders one (owner `developer`, reopen if it gains
a write route).

### 2.3 The eleven increments and the operator-visible boundary

The cut is `I1`…`I11` (crosswalked in the plan, §4.3). **No confirmation, any page:** run
list, run status and phase, step history, redacted transcript, MCP read mirrors, open ODs
with options, the OD report, the eleven profiles, the pin banner, provider and Ollama
state, hub reads. **A console-minted token plus an in-page confirmation:** run control,
rotation, launch, key replace/save/remove, Ollama actions. **Never from the UI:** answering
an OD, minting or listing a token, editing `agents/`, any `spec/` write, any process kill,
any writable handle on the console state.

Verdict: **accept with conditions** — the ten blocking clauses pinned at `T1`, `T2`'s §2 and
Part B §20.2 narrowing, the transport named before `W6`, and the six bypasses carrying
written reservations.

---

## 3. Spec Specialist (`spec_specialist`)

Measured budget: 49 items, 49 checks, only 4 checks name a pasteable command, **0** declare
a blocked code. Internal contradictions by section: §4 (`4.2` × `4.1`/`4.3`, unsatisfiable
pair), §5 (`5.5` × `8.1`, circular), §10 (`10.6` names an issuance no route defines), §6
(`6.2`'s body permits what its check forbids), §2 ("the single mutating action" × `8.1`'s
seven), §12 (`12.3` × §13.3), §14 ("no auth" × §8/§10), §13.1 (the write-path contradiction
the operator has now answered), the header ("Part A §20 V1" — `V1`/`V2` are Part B §20.1),
§15 (cites the mirror only), plus 15 route literals against `AD-02`'s eight-path set.

### 3.1 BLOCKING

| ID | Problem | Pinned wording | `*Check:*` |
| --- | --- | --- | --- |
| `OG2-SS-01` | The standing amendment set quotes clause bodies v2.0 rewrote (34 items/33 checks at v1.2 → 49/49) | each amendment re-issued against the v2.0 clause id, never its v1.2 quotation; `R-OG-4.2` regains the three lost limbs (default port, override only from the environment variable, no listen address read from environment or configuration) | the three literals asserted; `grep -c 'environ'` on address reads → 0 |
| `OG2-SS-02` | Two proposed mints collide with existing ids (`R-OG-12.1`, `R-OG-13.1`) | a minted requirement SHALL take the next free id and every id SHALL appear exactly once | duplicate-id set empty; item count equals check count |
| `OG2-SS-03` | No clause defines the host-side write service the operator chose | new `R-OG-14.1`–`R-OG-14.5`: the service carries the seven enumerated write actions; binds one literal; not reachable from the container except through the declared channel; accepts a mutation only with a console-minted single-use token | a request from a second interface is refused; a non-loopback bind exits 1 with one `Error: ` line |
| `OG2-SS-04` | `R-OG-4.2` conflates publication with bind, so no container can pass | two declared literals: the container binds `0.0.0.0`, the host publishes `127.0.0.1:PORT` only; the refusal limb rejects a non-loopback publication | both literals as AST constants; `-p 0.0.0.0:…` refused |
| `OG2-SS-05` | `5.5`/`10.6` mint tokens over HTTP while `8.1` makes issuance a mutation | no HTTP route mints a token; minting is a console invocation with enumerated scopes, sha256 storage, single use | no minting path in the route table; missing, expired and reused each refused |
| `OG2-SS-06` | `12.3`'s hint contradicts the operator's decision 3 | until the ITSO rules at the governing blob, the UI SHALL NOT display any character of a stored key; the hint limb is HELD | a seeded key renders fully masked; no response carries a suffix |
| `OG2-SS-07` | The amendment moves the pin's security set and the plan did not say so | the new section's locator joins `DECLARED_HEADINGS` in the same blob; the landing re-issues the gate and the ITSO review at the new blob | `DECLARED_HEADINGS` set equality with the new locator; `PINNED_COMMIT` names `T2a` |
| `OG2-SS-08` | Citation and mirror defects (header, §15, both mirrors' banner, CHANGELOG wording) | every citation names the part and heading; each `.spec` has both mirrors, banner-identical, regenerated in the same landing | `grep -c 'Part A §20 V1'` → 0; both mirrors carry the mandated banner; every link resolves |
| `OG2-SS-09` | Two live route enumerations (15 literals vs `AD-02`'s set) | the spec's route table SHALL be the single enumeration and SHALL record `AD-02`'s disposition | one enumeration in the tree; literal count equals the declared count |
| `OG2-SS-10` | Ordering: increments must not precede the amendment | the component write, the authority write, the gate and the ITSO verdict **before** the first code increment; no increment writes under `spec/` | the first code commit's diff names no `spec/` path |

### 3.2 NON-CRITICAL (owner · reopen at the next component write unless stated)

`OG2-SS-11` glossary misses `hub`, `console state`, `publication`,
`host bridge` · `OG2-SS-12` §14's "no auth" contradicts §8/§10 · `OG2-SS-13` §2's "single
mutating action" is vague · `OG2-SS-14` `8.3` restates redaction instead of citing `R-A-03`
(owner `itso`, reopen on a POSIX-mode host) · `OG2-SS-15` `13.1` pins an Ollama tag with no
expiry rule (owner `developer`, reopen at the Ollama increment).

**No impact:** Part C is not amended (the component exposes existing `achat` read verbs by
pointer); `SE-2` reads `EXPIRED` and no re-issue is authorised here; no `Dockerfile` exists
and no `orchestration/` module imports `http.server`, so the new scan clause is what makes
the boundary enforceable.

Verdict: **accept with conditions** — the six conditions are `OG2-SS-01`…`-10`.

---

## 4. Architect (`architect`)

Measurements: 49 items / 49 checks; `git ls-files | grep -ci docker` → 0; `orchestration/*.py`
= 15 (Part A §4's closed list); `stat -c '%a'` on the store → `777`; `git grep -n 'store\.'`
→ `views.py:168,169,236,298` (the four withheld-name sites); `mcp` 14 tools, 7 mutating;
`test_static_scans` **Ran 12, OK** with an empty `orchestration/` network set; 6 `surface:`
markers in `docs/design/`.

### 4.1 BLOCKING

| ID | Problem | Rule to pin | `*Check:*` |
| --- | --- | --- | --- |
| `OG2-AR-01` | No channel is declared, and `4.2` read literally makes the container unreachable | **`R-OG-14.9`** — the channel SHALL be exactly one `AF_UNIX` socket at a single declared host path, bind-mounted, never TCP; the container binds one literal; the port is published as `127.0.0.1:PORT:PORT` from the tracked compose file only; no bind address from the environment | `docker port` prints one `127.0.0.1:` mapping and a LAN-IP request is refused; `grep -c 'ORCHESTRATOR_GUI_BIND'` → 0; `git grep -n 'AF_INET' -- orchestration/` → 0 |
| `OG2-AR-02` | The operator's ruling fires `OD-4`'s own reopen trigger and the gate is unpaid (store measures `777`) | **`R-OG-4.7`** — no listener before the store's at-rest posture is verified, and the ITSO verdict is re-issued at the blob carrying the clause | the store reads `0600` before the first listener commit; a commit that adds a listener while it reads `777` fails the row |
| `OG2-AR-03` | The write path would be a second writer with no stated discipline | **`R-OG-14.10`** — the container SHALL write nothing; the host service SHALL be the only writable opener, one `Store` per mutation in `try/finally`, none held between requests, `worker_lock(run_id)` on every mutation, no `signal`/`os.kill`/`control.*`, and every mutating route answers `503` when the channel is absent | `grep -c 'Store(' orchestration/web` → 0; the signal/kill grep → 0; concurrent stop+retry leaves one `paused` transition and no `SQLITE_BUSY`; unmounted socket → `503` |
| `OG2-AR-04` | The read contract cannot be met by handing `views.py` a `Store` | **`R-OG-14.4`** — a served reader SHALL expose exactly `{close,current,history,list_runs,questions,run,steps}` plus `transcript_path`, open `mode=ro` with `query_only` per request, and the web tier SHALL pass `recover=False` and call a path-taking renderer | `grep -n 'store\.' -- orchestration/web` → 0; a transcript body equals the console's; an out-of-range attempt → 400 |
| `OG2-AR-05` | `4.3` forbids the one secret the chosen architecture requires | **`R-OG-4.3`** amended — no third-party credential and no operator key; the one admitted credential is a per-start random capability token, `0600`, mounted read-only, single-purpose, `hmac.compare_digest`, rotated each start, never rendered | `docker inspect` shows no key; a planted provider key appears nowhere; the capability token appears in no response or log line |
| `OG2-AR-06` | `R-OG-11` does not say how a run is created, and a second scheduler is the obvious wrong answer | **`R-OG-11.3`** — create only by executing the console's own verb as a detached child with `stdin=DEVNULL`, workspace `cwd`, the id read from the first stdout line, no construction of runs, steps or schedulers, output to one `0600` file redacted at write | the created row equals the terminal `start <file> --phase dev` row field for field; `DEVNULL` present; no `AGENT_STEPS`/`store.create` in the web roots |
| `OG2-AR-07` | A UI launch button would auto-merge and push to the default branch | **`R-OG-11.4`** — a UI-launched run SHALL pass `--no-deliver` unless delivery is named in the same confirmation | the recorded argv contains `--no-deliver`; a launch without the confirmation leaves `origin/<default>` unmoved |
| `OG2-AR-08` | `AR-N1` still governs, and the file list now includes the bridge | **`R-OG-14.1`** amended — the amendment names every new module and the `Dockerfile` in Part A §4's list; the network-import equality is the named three-path set; the signal set stays `{orchestration/control.py}` | the amendment names `orchestration/bridge.py`; planting `import socket` in a fourth module reddens `test_static_scans` |
| `OG2-AR-09` | The MCP mirror would reach a private function and the mutating tools | **`R-OG-14.8`** — `5.8` delegates to a public `mcp.read_tool` and refuses every name outside `TOOLS − MUTATING` with `404`; no web route names a `_`-prefixed function | `git grep -n '\._' -- orchestration/web` → 0; a mutating name → 404; the served set equals `TOOLS − MUTATING` |

### 4.2 NON-CRITICAL (owner · reopen)

`OG2-AR-10` provider and Ollama cards, blocked twice (host secrets, the key ruling) ·
`OG2-AR-11` hub REST reads, deferred as `I5` with nothing in code carrying "hub" ·
`OG2-AR-12` `4.4` clean SIGTERM, `BLK-SIGTERM` measured · `OG2-AR-13` `4.5` WCAG,
`BLK-WEB-RENDER` open · `OG2-AR-14` profile edit, the OD report producer and the hub answer
route — landing the last one without amending `R-A-23`'s *unenforced* sentence makes the
authority false (owner `spec_specialist` + `developer`).

**No impact / discharged:** `AR-05` is discharged, not repeated (the register tables and the
one-marker index exist); `AD-01`/`AD-02` inherited as written; `R-OG-6.4`'s carrier exists
(`Store.questions`, `views.questions_text`, the `questions` verb); agent and provider
detection is host-namespaced, so a container sees no agents and every such card must be
bridge-served.

Verdict: **accept with conditions** — the store gate paid or accepted in writing, the
`§2`/`§4`/`§20` amendment in the same act as the scan edit, and five clauses re-worded
before the component text is called approvable.

---

## 5. ITSO (`itso`)

**Verdict at the authority blob `cd3ce4c4…`/3745: `WITHHELD`.** It binds the blob and
therefore gates **landing, not plan approval**. The component text is judged as a proposal.

### 5.1 The open-point-3 ruling

**Masked, ZERO characters shown. "Last characters only" is REFUSED.** Grounds: it is the
only requirement in the component that makes the host service *read* key material; the
mask bound by `R-A-03` is one form and §11.5 forbids a second; `12.3`'s own check cannot
fail on a suffix leak, and a check that cannot fail is not a control; and the store and
transcripts measure `0777`, so a persisted suffix becomes at-rest key material in a
world-writable file.

`*Check:*` — with a synthetic key saved on a seeded machine, every route body, the verbose
capture, and a raw byte read of the store and the transcripts hold **0** occurrences of the
key and **0** of any suffix of length ≥ 4; a plant that renders the last four characters
reddens.

### 5.2 BLOCKING

`OG2-ITSO-01` the hint clause, per the ruling above · `OG2-ITSO-02` no served route mints,
extends, lists or consumes a token · `OG2-ITSO-03` `Host` **and** `Origin` equal to the bound
loopback authority, absent/foreign/rebinding → 403 with the generic body, no CORS header,
CSP + `nosniff` + `DENY` + `no-referrer` + `no-store` · `OG2-ITSO-04` the write service is
not reachable from the container's network namespace, is the single read-write opener, mints
nothing, and reaches the audit row, the mutation and the token spend in **one** transaction ·
`OG2-ITSO-05` the amendment names **six** authority loci (§2 *Out of scope*; the version
history's v1.4 amendment; §10 item 2; Part B §2; Part B §19; Part B §20.2 `V15`) and extends
the allowlist as an **enumerated path list**, never a widened pattern, with the scan edit
reviewed · `OG2-ITSO-06` one masker only, every persisted row and every response including
`raw` through it, and a refusal to start unless the at-rest posture verifies, failing closed ·
`OG2-ITSO-07` digest-pinned base image with a scan record, no `pip install`, `.dockerignore`
excluding `.acp-orchestrator/`, `build/`, `docs/`, `.venv/`, and no secret in any layer;
**escalated, not bypassable**: `import http.server` loads `ssl`, which puts
**`CVE-2026-19553`** (7.6 HIGH, public PoC) in range on a code path, and Part A §21 `R-A-36`
blocks a High regardless of measured unreachability.

### 5.3 NON-CRITICAL (owner · reopen)

`OG2-ITSO-A` the `0700`/`0600` **evidence** is unobtainable on this mount while the refusal
rule stays blocking (owner `developer`, reopen on a POSIX-mode host) · `OG2-ITSO-B` usage
percentages, the "Test" button, Measure and Ollama download need egress and spawns; pages
deferred, the no-egress rule binds any landing (owner `developer` + `team_lead`) ·
`OG2-ITSO-C` the hub boundary has no issuance, identity or transport model (owner
`architect` + `developer`).

**Refusals carried, restated for this cycle:** `SEC-01`→`ITSO-05/07`, `SEC-02`→`-02`,
`SEC-03`→`-03`, `SEC-04`→`-06`, `SEC-06`→ **`R-OG-7.3` withdrawn outright**, `SEC-07`→`-06`,
`SEC-10`→`-07`, `SEC-13`→`-03`, `IT-N1`→`-04`, `IT-N4`→`-02/-03`, `IT-N5`→`-07/-04`,
`IT-N12`→`-06`, `IT-N13`→`-07`. Out of range: `ITSO2-01`…`-09`, which bind the register and
the closure landing.

**What it refuses to land:** a rendered key character; a token-minting route; a page served
before the `Host`/`Origin` refusal exists; the write service inside the container's reach; a
route writing under `agents/` or `spec/`; a build context containing `.acp-orchestrator/`;
a listener while `CVE-2026-19553` is in range; a second redaction implementation; a scan
allowlist edit other than an enumerated, ITSO-reviewed path list.

**Measurements:** `ssl` loaded `False` → **`True`** after `import http.server`; `redact`
masks `api_key`, `password`, `client_secret` and leaves **`private_key`**, **`pwd`**,
**`session_key`**, **`bearer`** and prose unmasked; `3.14.7` / `sqlite3 3.50.4`; the
advisory APIs were unreachable from this seat and are recorded `REFUSED`/unconsulted,
never clean.

---

## 6. DBA/DWH Specialist (`dba_dwh_specialist`)

Measurements: `findmnt` → `/mnt/c … 9p rw,noatime` **without `metadata`** (modes
synthesised); `777` on directory, DB and transcripts; `journal_mode=delete`,
`application_id=0x41434f52`, `user_version=0`, `integrity_check=ok`, `foreign_key_check=[]`;
`page_count/freelist_count` 240/211; a `mode=ro` handle refuses a write with
`attempt to write a readonly database`; `con.total_changes` 0 → 0 across reads; read cost
median 6.02 ms / p95 13.09 / max 30.59 (n=150); `flock` is a real mutex in-process and
across processes; `grep -n 'redact' orchestration/state.py` → only the questions path, so
`attempts.result` (max 1593 chars) is written raw.

### 6.1 BLOCKING

| ID | Problem | Rule | `*Check:*` |
| --- | --- | --- | --- |
| `OG2-DBA-01` | The web tier must not construct a writable store: `Store.__init__` runs `executescript` DDL plus two migrations on every construction | the served readers SHALL be a new read-only opener (`mode=ro`, `query_only=ON`, declared `busy_timeout`, no create, no lock, no recovery) exposing the eight names | `grep -c 'Store(' orchestration/web` → 0; the reader answers `query_only` → 1 and has no write or recover attribute |
| `OG2-DBA-02` | The write service must hold `worker_lock(run_id)` around **every** run-mutating route: `Store.retry` rewrites `steps`/`runs` with no lock, and `stop` writes before taking it | the service SHALL map `WorkflowError` to `409` with the generic body | one thread holding the lock: `POST /api/runs/R/retry` → 409 and the step statuses unchanged |
| `OG2-DBA-03` | The launch route must not insert a run itself, and must refuse a second launch for an unfinished run: `start <file>` already creates the run inside the child | — | two clicks on one file → `runs` +1, not +2; a kill between commit and spawn leaves a resumable run, no phantom `running` step |

### 6.2 NON-CRITICAL (owner · reopen)

`OG2-DBA-04` the carried store gate is not bypassable **in substance** but bypassable **in
timing**, and **no migration is owed**; a binary "fail closed unless `0700`/`0600`" is
unimplementable here, so the clause MUST take the three-verdict shape (`ENFORCED` /
`DEGRADED` / `UNMEASURED`), report `DEGRADED` with one `WARNING`, and offer a strict opt-in
(owner `itso` + `dba`, reopen at the first listener) · `OG2-DBA-05` one verified whole-store
copy of `state.sqlite3` (DB only; the transcript tree is out of scope and must be said so),
verified by `sha256` **plus** read-only `quick_check`, never by byte size · `OG2-DBA-06` a
`mode=ro` open of a dirty store fails `SQLITE_READONLY_ROLLBACK`; the web tier must not
recover, so the console owns recovery and the surface degrades to a generic `503` ·
`OG2-DBA-07` readers declare 250 ms and materialise each cursor; no connection, `Store`,
cursor or row cache may survive a request · `OG2-DBA-08` `attempts.result` is unmasked free
text the GUI would serve; name it in the served-corpus inventory · `OG2-DBA-09` WAL stays
off, and the reader gate refuses a store whose `journal_mode` is not `delete` rather than
converting it · `OG2-DBA-10` an enforced `0600` store read by a non-root container user is
`EACCES` when the uid differs, so the compose file pins the store owner's uid · `OG2-DBA-11`
rotation MUST pass `running_attempt_ids()` and refuse while a run is unpaused.

**No impact:** `OG2-DBA-12` **no DWH impact** — `grep -rln 'cx_Oracle|oracledb|CDC_view'`
over `orchestration` and `achat` → **0 files**; `import acpgen` → 0; `acpgen/` untouched ·
`OG2-DBA-13` the register data layer needs no re-cut · `OG2-DBA-14` no served mint means no
`tokens` row written by the web tier · `OG2-DBA-15` no growth risk (211 free pages; the
106 MB is the transcript tree).

Verdict: **accept with conditions** — `OG2-DBA-01`/`-02`/`-03` and the three-verdict
posture of `OG2-DBA-04`.

---

## 7. Developer (`developer`)

### 7.1 BLOCKING

| ID | Finding |
| --- | --- |
| `OG2-DEV-01` | The worktree was being mutated under the seats: a whole-corpus `spec/ → old_spec/` relocation appeared uncommitted, `AUTHORITY_SPEC_PATH` and `transcripts.py` dangled, and **nothing under `orchestration/` imported** (`WorkflowError: The redaction invariant's authority is unreadable`). Withdrawn before this record was written; owner `team_lead`, reopen = clean tree **and** `python -m orchestration --help` exit 0 |
| `OG2-DEV-02` | No read-only store opener exists for the console store (only the `achat` half has one), so the reader contract cannot be met by `state.Store`, which writes on open. Blocks four increments. New `orchestration/web/reader.py` ≈ 60 lines + a parity test, **before any route** |
| `OG2-DEV-03` | `R-OG-4.4` contradicts the signal-set ruling: a clean SIGTERM handler has no legal home and `docker stop` would report 143, not the check's 0. Re-word at `T1`, or keep the interim `trap 'exit 0' TERM` in the entry point |
| `OG2-DEV-04` | The allowlist is per-file while the scan is per-package: `NETWORK_MODULES` includes `urllib` and `ssl`, so query-string parsing, percent-decoding and `Host` parsing must live inside `server.py`, and `gate.py`/`reader.py`/`views_json.py` must import none of the six names |
| `OG2-DEV-05` | Four clause families are refused and still stand in the text (`5.5`, `5.6`, `7.3`, `10.3`, plus `12.3`'s hint); code written against them is dead on arrival. `T1` must strike them **before** `W2`/`W6`/`W7` |
| `OG2-DEV-06` | `R-OG-7.4` has no production home for the pin: the constants live only in `tests/test_spec_blob_pin.py`, and a served module may not import `tests/`. Move them beside `AUTHORITY_SPEC_PATH` |
| `OG2-DEV-07` | The image half cannot ship in this cycle: no Docker artefact is tracked, `R-A-36` blocks a High at the first `http.server` import, and there is neither an out-of-range interpreter record nor a scanner |

### 7.2 NON-CRITICAL (owner · reopen)

`OG2-DEV-08` the request gate must be written **twice** (`orchestration` may never import
`acpgen`, and `acpgen/gui.py`'s resolver takes no `Origin`), closed by a test-only parity
assertion · `OG2-DEV-09` provider cards ship on seeded state, live probes deferred ·
`OG2-DEV-10` Ollama ships dry-run · `OG2-DEV-11` the OD report has no register of its own:
build it as a projection of the questions register · `OG2-DEV-12` `0777` on the directory
and the DB, so only the `:ro` mount stops container writes · `OG2-DEV-13` never seed the
live store (two runs live, the file moved under the seats) · `OG2-DEV-14` a new
environment-gated skip reddens the declared skip pin, so re-pin it in the same commit ·
`OG2-DEV-15` `--max-retries` 50 is the parser default; do not hard-code it.

**No impact:** no new dependency (all stdlib), `pyproject.toml` untouched,
`orchestration/web/` is a legal home while a top-level package is not; nothing under
`spec/` or `agents/` is written by this code; one masker only; `test_static_scans` stays
green while the six network names live in the three named files.

### 7.3 Feasibility, order, seams

Buildable today: `§5` minus `5.5`/`5.6`, `§6`, `§7` minus `7.3`, `§8`, `§9`, `§10` minus
`10.3`, `§11`, partly `§12`/`§13`. Real order: `reader → server+gate (security headers in
the same commit, never after) → read routes → logs/exit → write half + launch → rotate and
the MCP mirror → profiles → hub → providers → Ollama`. The two inversions not to take: no
route before the reader, no mutation before the gate.

Reuse seams per route are in the plan's `§4.4`; the launch argv is
`[python, -m, orchestration, start, <abs path>, --phase, <dev|prod>, --no-deliver]` with
`stdin=DEVNULL`, `env=sandbox.minimal_env()`, the id read from the child's first stdout
line, the remainder drained into a `0600` redacted per-run log.

**Five cheapest wins:** `reader.py`; the `mcp.read_tool` extraction; moving the pin
constants; one `gate.py` with a test-only parity assertion; the launch argv and drain.
**The sinker:** writing code before `T1`.

Verdict: **accept with conditions**.

---

## 8. Product Designer (`product_designer`)

Personas: first-look operator (opens `/` during a live run, reads, never clicks) and power
operator (drives launch, keys, Ollama). Journeys: see the live run and its phase with zero
clicks; read why a run is blocked and which option is recommended in one; find which
profile gates a dimension in one; stop spending a provider quota in two.

### 8.1 Build rulings

| ID | Ruling |
| --- | --- |
| `OG2-PD-01` | **Four pages, six routes, three nav links.** `/` is the master-detail: run list (live-first, then newest-first) + the selected run's steps + the OD panel + a collapsed transcript tail; `/runs/{id}`; `/profiles` and `/profiles/{id}`; `/providers` (seven cards, then the Ollama section). First paint is server-rendered, never a skeleton |
| `OG2-PD-02` | The OD panel mirrors `R-A-24` character for character: `Q{j}/{n}`, `  {j}) {label}`, the literal ` (recommended)` after the endorsed label, **0 or 1 per question**, never a substitute marker. No answer control, not even a disabled one |
| `OG2-PD-03` | Profiles: a table of eleven rows; `operator_delegate` renders the constant `none — operator proxy`; the page is read-only (no draft pane, no Save) |
| `OG2-PD-04` | Provider cards in fixed order (Anthropic, Google, OpenAI, Mistral, OpenRouter, Qwen, Kimi): name, version, state chip as **word + shape**, mode (subscription | API key), usage meter, actions. Codex carries no key field. The key area renders `R-A-03`'s one masked form and the auth state only. Ollama card: enabled, image, version, GPU, Stop, model rows, Measure/Download/Uninstall |
| `OG2-PD-05` | The pin banner is global, one line, read-only, wording exactly `pin: moved (re-pin required)`; the quiet state is no banner |
| `OG2-PD-06` | The 1 s refresh is one same-origin GET poll applied to the steps region only, with a state chip `live (1 s)` / `paused`, a real `<button>` carrying `aria-pressed`, and **no meta refresh**; `<noscript>` gets a same-origin Refresh link |
| `OG2-PD-07` | Loading, empty and last-good states: server-rendered first paint, `aria-busy` with no layout shift, a failed poll keeps the last values and says so with the time, an empty run list names a real command, an empty register reuses the console's own sentence |
| `OG2-PD-08` | The three failure states: write service absent → every mutating control disabled plus one constant line and the console command that does the same work, the page still readable and the line carrying no path or version; pin moved → `OG2-PD-05`; key stored → the constant masked form with zero key characters anywhere |
| `OG2-PD-09` | Progressive disclosure: the transcript tail behind a closed `<details>`, attempt history per step, the OD report behind a disclosure, tables → definition lists below 720 px |
| `OG2-PD-10` | One confirm pattern, inline, never a modal: a consequence sentence naming the object, the effect and what is kept, then Confirm and Cancel with **Cancel first in DOM and first focus**, `Esc` closes, nothing autofocused. Safe defaults: rotate dry-run on; launch phase `dev` and `--no-deliver` on |
| `OG2-PD-11` | The browser carries no secret this cycle: the confirmation is two-phase without a typed token; where a console token is required the UI shows the console command instead of an action |
| `OG2-PD-12` | Visual direction: system font stack, base 16 px, scale 1.25, 4/8 spacing grid, 6 px radius, one accent, elevation by border, 1/2/3 columns with a 1600 px max, no horizontal overflow at 320 px, 150 ms ease-out on the confirm region only, `prefers-reduced-motion` honoured, light/dark by `prefers-color-scheme` in the same-origin stylesheet |
| `OG2-PD-13` | Design registration owed: a new `docs/design/` page with one `Derived from:` locator to the amended authority section, the README surface table and counts, nine component-inventory rows, the interaction shortcuts, and the checklist re-cut — **all in the same commit as the page**, because `test_design_checklist` pins the sizes |

### 8.2 BLOCKING

`OG2-PD-14` the CSP in force is the literal `default-src 'none'`, which admits no stylesheet,
script or fetch — the delivered set must be stated (plan `D-12`) · `OG2-PD-15` six stale
checklist rows are falsified the moment a 1 s poll and a password-shaped field exist ·
`OG2-PD-16` the registration is a same-commit obligation · `OG2-PD-17` `5.5`/`5.6` and `10.3`
have no operable UI and must be struck · `OG2-PD-18` `12.3`'s hint limb must be struck ·
`OG2-PD-19` `7.3` has no UI and must be struck · `OG2-PD-20` `6.1` must read "at most one,
and none when the producer endorsed none".

### 8.3 NON-CRITICAL (owner · reopen)

`OG2-PD-21` responsive breakpoints, contrast and reflow are declared, unverified
(`BLK-WEB-RENDER`) · `OG2-PD-22` no theme toggle · `OG2-PD-23` no command palette this cycle
(three links; a palette needs script-grade JavaScript) · `OG2-PD-24` an estimate renders as a
numeral plus the word, never a filled bar · `OG2-PD-25` a poll slower than 1 s must read
`slow (Ns)` rather than silently degrade · `OG2-PD-26` no copy-to-clipboard control.

**No impact:** the questions data layer; the transcript renderer and its mask; the store's
modes and size; the network allowlist and the advisory; the MCP mirror (no route of its own).

**Accessibility, no conformance claim:** structure, labels, focus order, keyboard
operability, no meaning by colour alone and declared target size are asserted in-process on
the served bytes; contrast, 200 % text, reflow, the painted focus ring, screen-reader
traversal and rendered target size stay `blocked (BLK-WEB-RENDER)` with a named declarant.

Verdict: **accept with conditions** — the seven blocking text/CSP items and the same-commit
registration; the six non-critical rows bypassed under rule 8, no rendered-pixel or
conformance claim made anywhere.

---

## 9. Tester (`tester`)

**Verdict: `PLAN-REJECT` for verification readiness** — not on the design: on three
verifiable facts (`OG2-TS-01`, `OG2-TS-02`, `OG2-TS-04`), all repairable without code.

### 9.1 The 49-row acceptance matrix, condensed

| Evidence | Count | Ids |
| --- | --- | --- |
| Wholly executable offline | **33** | `4.2` `4.6` `5.1`–`5.4` `5.6`–`5.8` `6.1` `6.2` `6.3` `7.1` `7.2` `7.4` `8.1` `8.2` `8.4` `8.5` `9.1` `9.2` `10.1`–`10.6` (minus `10.3` as struck) and the negatives of `7.3` `11.1` `11.2` `12.3` |
| Executable with one blocked limb | **2** | `4.3` (secret scan `E`, `docker inspect` blocked), `8.3` (redaction `E`, mode `BLK-POSIX-MODE`) |
| Host observation only | **1** | `13.2` — measured today: `127.0.0.1:11434` open, `172.27.229.64` and `172.17.0.1` closed, `LISTEN` on loopback |
| Blocked with a code | **3** | `4.1` and `4.4` → `blocked (BLK-IMAGE-PULL)` / `BLK-SIGTERM`; `4.5` → `blocked (BLK-WEB-RENDER)` |
| Refused with a runnable negative | **10** | `7.3` `11.1` `11.2` `12.1`–`12.7` `13.1` `13.3` `13.4` |

Traceability finding: the plan of record names 20 of the 49 ids in full and 32 by any form;
**17 are never named in full** and 13 (`6.4` `6.5` `11.1` `11.2` `12.2`–`12.7` `13.2`–`13.4`)
appear nowhere at all.

### 9.2 The Check lines

24 executable as written; **10 need rewriting because the named operand does not resolve**
(`4.2` sets a variable that no clause admits; `4.3` contradicts the mount decision; `5.5`
names a deleted route and a flag that does not exist; `6.3` is self-referential; `6.4` names
a verb that does not exist; `6.5` "status line 1" has two candidates; `8.5` says nothing
about an **absent** `Origin`; `10.5`'s log is replaced by one `audit` row; `10.6` names an
issuance that is deleted; `12.7` names an untracked script); 3 cannot be evidenced offline;
12 are refusals.

### 9.3 Refusal matrix

17 rows: absent / expired / reused token; cross-origin POST with a valid token; foreign
`Host`; non-loopback publication; **write service absent → 503**; **a key character in any
response, log or audit row**; a second socket module or unallowlisted import; unknown run or
step; wrong method with `Allow` asserted exactly; a mutating MCP name → **404**; `raw`/`last`
unredacted; a store needing migration → 503 with the sha256 unchanged; **a full read crawl
leaving the store and the transcripts byte-identical**; a torn transcript line. The three in
bold have no row in the plan of record and are added.

### 9.4 Fixtures, protocol, risk

Fixtures seed through `tests/support/seed.py` (the product writer, never raw SQL) into an
explicit Windows-absolute temporary root; the live store is never opened read-write and never
defaulted to `Path.cwd()`; a perturbed authority is a **copy** under `tests/fixtures/web/`;
preview **seeds** are tracked because `build/` is gitignored; no POSIX mode is asserted on a
temp root. A count is admissible only with its interpreter, cwd, collected set, skip **set**
and exit status, and only from a Windows-path worktree — the `tester` proved a UNC checkout
fails two git-calling tests with `fatal: detected dubious ownership`.

Counts actually run: faithful `git archive` export at `eac5d1c` → **Ran 1569 in 116.7 s**,
1 failure + 1 error (both the UNC defect), `skipped=15`; two clones → 1569 in 106.6 s and
110.0 s, same two cells, exit 1; the dirty tree at 19:57Z → **Ran 1194**, 10 failures +
69 errors, 11 modules uncollected — one cause, not a suite count.

**Risk register (top six):** the plan reviewed on an unmeasurable tree (mitigation: one
commit, then re-measure); 17 untraceable items (one 49-row table); a false blocked code
(`BLK-IMAGE-PULL`, not `BLK-DOCKER`); two operands that do not exist (two cells); a
double-minted requirement id (renumber before the fold); the two refusals with no row (two
tests).

---

## 10. Documentalist (`documentalist`)

Six documents owed, one writer each: the task note (this seat, exclusively), the OD
follow-up report (same note), the CHANGELOG entry (the implement step), the design
registration (`product_designer`), the release document (at the version cut) and the
end-of-run authority documentation (`spec_specialist` alone writes the authority).

- **The task note is extended, never forked.** Its §1 says the component spec is **absent**
  and that a check reads `0`; at `HEAD` it is present (268 lines, v2.0, restored at
  `0337b35`). Its pin chain stops at `c607f6d6…`/3498, three writes before `HEAD` (3745).
  Its "`R-A-22` is absent from the authority" is grep-false (4 occurrences, all inside the
  `S1` record as held). §2, §3, §4, §5, §8 and §9 keep true and gain only a date anchor;
  §10's block-code sentence becomes conditional on the rename that falsifies it.
- **The OD follow-up report** carries: a preamble naming who answered (open points 1–3 the
  operator, the rest the delegate); the marker line exactly `**Determine before next run**`;
  and a four-column table — question, answer with its provenance token, determining rule or
  role, spec clauses modified. It reconciles against the run state's register rows, and every
  row here must say "no register row" because run `30ab5bcbe71e` has **0** question rows.
- **The CHANGELOG** owes one `### Changed` bullet (the component restored as v2.0, a draft,
  realigned on the French mirror, source: operator request) and one `### Added` bullet per
  capability the landing proves, each citing the authority by heading. The notice's
  "withdrawn at `bf2a923`" is annotated, never corrected; the five markers and the
  occurrence floor are pinned by `test_release_docs`. The entry is **not** written in this
  worktree: a concurrent writer held the file with 71 rewritten lines, and the rule is
  `git add -p`, never `git commit <path>` or `-a`.
- **The design registry** stays at **6** `surface:` markers this cycle — a page that records
  as-built state uses the other marker, so a seventh surface cannot appear by accident. The
  README's own pin (`0794e92`/2907 against 3745) owes a re-measure in the commit that next
  touches it.
- **The release document** is not due from the implement step: `docs/releases/` holds
  `v2.3.0`, the authority's `Version` row reads `v2.3.0`, and the request carries no
  `release vX.Y.Z` marker. `v2.4.0.md` is due at the version cut, and only if the `Version`
  row moves at the same landing. `v2.3.0.md` may not be rewritten; a correction takes one
  `Correction notice:` line.
- **End-of-run authority documentation:** Part A §20 already carries the seven-stage flow,
  the eleven profiles and the citation pointer. Four things are still missing: the console
  surface's status in the authority's own voice; the host-side service pointer with the
  ITSO ruling as its precondition; the Part C pointer, which a `spec/ → old_spec/` rename
  would kill (which is why the authority write is gated on a ruling about the rename); and
  the pin/verdict discipline for this cycle.
- **One reader-facing page:** not this cycle. `docs/orchestration.md` stays the console's
  page and gains only the repair of its merged heading at line 168
  (`## Generating from a specification file## Open operator questions (v2.3.0)`); a GUI page
  is due when a surface ships.

**Blocking documentation findings** `OG2-DOC-B1`…`B7`: the sweep that re-points records and a
shipped release document without a correction notice (`B1`), prose false about the code it
documents (`B2`), the release document silently re-pointed (`B3`), the note's three false
statements (`B4`), the frozen banner still saying the component was withdrawn (`B5`), the
merged heading (`B6`), the stale design pin (`B7`). **No approval of any documentation file
in this worktree while `B1`–`B3` hold** — all three are closed by the sweep's withdrawal,
which happened before this record was written.

---

## 11. Operator Delegate (`operator_delegate`) — five answers

All five ODs carried a `recommended` option, so all five are resolved
`auto (recommended, <role>)` by `agents/team_lead.md` rule 6, and **none is returned to the
console**. The full French table is in the plan, `§9`. In one line each:

- `OD-4` → option 1: fail closed by default, `DEGRADED` + one `WARNING`, a degraded start
  requiring the explicit environment opt-in, recorded as a dev-phase reservation
  (`auto (recommended, architect + dba_dwh_specialist)`).
- `OD-5` → option 1: one `AF_UNIX` socket at a declared path, never TCP, allowlist of three
  paths (`auto (recommended, architect)`); its incidental "no port published at all"
  wording is corrected by plan `D-15` — the read UI is still published on loopback.
- `OD-6` → option 1: the image stays out of this cycle; previews on loopback
  (`auto (recommended, itso)`; `R-A-36`'s block recorded, never lifted).
- `OD-7` → option 1: strike `5.5`, `5.6`, `7.3`, `10.3` and `12.3`'s hint limb at `T1`; run
  control and answering go to the console `issue-token` (`auto (recommended, itso +
  product_designer)`).
- `OD-8` → option 1: move the pin constants beside `AUTHORITY_SPEC_PATH`, the test imports
  them (`auto (recommended, developer + tester)`).

---

## 12. What this record does not claim

No gate is green. No file under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`,
`agents/`, `docs/design/` or `pyproject.toml` was written by this step, and `CHANGELOG.md`
was left to its owner. No acceptance check is `Pass`: 37 of 49 are forecast executable, 3
are blocked with a code, 9 are refused, and all of them are `Not Tested` until the
increments land. No external request carried project data. No Oracle connection, no
credential and no live query was made by any seat.
