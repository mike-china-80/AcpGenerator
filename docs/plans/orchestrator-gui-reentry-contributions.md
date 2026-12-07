# Specialist contributions — orchestrator GUI re-entry

Two collections, in the form the task note
[`docs/tasks/orchestrator-gui.md`](../tasks/orchestrator-gui.md) will summarise
after approval. **Part A** (below to the end of §11) is the plan step that
produced revision v3: base `bbb494c`, branch `task/acpgen-v2.3.0`, authority pin
`2df8299c…` / 3304 lines. **Part B** (after §11) is the plan step that produced
revision v5: base `175c75b`, nine independent sessions in three waves, and the
corrections measurement forced on Part A. Every figure carries the file, line or
command that produced it, and the SHA it was measured at. Nothing under the
repository was written by a consulted role.

Waves: **wave 1** `analyst`, `architect`, `dba_dwh_specialist`, `itso`,
`developer` (dispatched together, independent sessions) · **wave 2** `tester`,
`documentalist`, `product_designer`, each briefed with wave 1's results · plus
the Project Lead's consolidated pass, which included the `spec_specialist`
framing required by `AGENTS.md` before planning.

---

## 1. Project Lead (`team_lead`) — consolidated pass

Delivered: framing, spec-gate verdict, reconciliation, twelve decisions resolved
by rule, five then-open decisions, increments, ownership.

- **Spec gate (rule 11): R EQUIRED, WITHHELD.** `spec/` moved since this
  pipeline's last phase: 3251 → 3304 lines and the component text deleted
  (`git diff --stat e24f168..HEAD -- spec/` → 10 files, +492 / −263). No earlier
  verdict carries over (`AGENTS.md`, standing blob-pin rule). The only carrier
  is a **Part A §2 amendment**, re-issued at the blob it creates.
- **Delivery-first still delivers:** I1 and I2 need no authority write, so rule
  7's "never hold delivery hostage" is satisfied without a `dev`-phase bypass,
  and no bypass is taken for a critical or zero-tolerance finding (rules 2, 7,
  8).
- **Reconciliation:** nine conflicts, resolved by rule — the authority over the
  withdrawn text (rule 4); ITSO over the analyst's POC pressure (rule 2); the
  architect's placement over the developer's caution (rules 1 then 2); no script
  over a 1-second refresh (rules 1, 3, forced by 2); the register as data over
  the mirrors' prose; one authority write instead of the prior plan's two.
- **Honest limitation it reported:** its runtime exposed no subagent spawning, so
  its nine consultations ran in one session. The primary thread then dispatched
  eight independent per-role sessions; the contributions below are theirs.

---

## 2. Spec Specialist (`spec_specialist`) — framing only, as assigned

| ID | Finding |
| --- | --- |
| SS-01 | Deliverable type: **a Part A §2 (and §10) amendment in the authority, plus the disposition of two residual mirrors** — not a component spec, not code. The carrier is fixed by the withdrawal record §2.9. |
| SS-02 | Affected components: Part A §2 (scope), §10 item 2 and item 5 (gestures, secrets), §11/§11.2 (console verbs, `--no-stdin`), `tests/test_spec_blob_pin.py` (re-pin), `docs/README.md`, `CHANGELOG.md`, the two mirrors. Part B §20.2 `V7`–`V15` is **not** edited: those clauses keep governing `acpgen gui`. |
| SS-03 | Any write under `spec/` moves the pin, and a write touching the security clause set **voids the ITSO verdict** until re-issued at the new blob. |
| SS-04 | Normative budget: none of the request's clauses carries an RFC 2119 keyword, a stable ID or a pasteable check. The prior run's `A1`–`A15` register is re-mappable in substance, unusable as text (its target file no longer exists). |
| SS-05 | `spec/monitoring.spec` (`8140ed22…` / 127) is unchanged and untouched; Part C ownership (developer content, ITSO redaction review) is unaffected. |
| SS-06 | The mirrors are bilingual by exception; withdrawing them removes no English-only obligation. |

**Gate verdict: WITHHELD.** No phase may proceed on the current text.

---

## 3. Functional Analyst (`analyst`)

| ID | Class | Finding |
| --- | --- | --- |
| AN-01 | BLOCKING | The request names an authority that does not exist, so it yields no valid acceptance criterion; every clause is re-derived from the authority in force. |
| AN-02 | BLOCKING | Six requested capabilities are absent from the tree and excluded by two texts: Part A §2 (`:274-282`, "no sockets, no network listener") **and** Part B §20.2 `V9`/`V10` (`:2992-3005`, `POST` → 405, no REST, no form). Mitigation the Lead missed: **a loopback HTTP surface already exists and is tested** (`acpgen/gui.py:305`, `tests/test_acpgen_gui.py`), so the question is about *which* surface, not feasibility. |
| AN-03 | BLOCKING | `--no-stdin` ships (`orchestration/__main__.py:132-135`, `tests/test_orchestration_no_stdin.py`) with **no authority clause**: `grep -c no-stdin spec/acpgen_and_monitor.spec` → 0. Sibling flags are documented (`:945`, `:53`, `:166`, `:333`), so this is one specific omission, not a policy. |
| AN-04 | non-blocking | The whole phase paragraph is already delivered and normative — `__main__.py:44-46`, `state.py:81-83`, `views.py:31-56`, §11.2 `:983ff`, tests at §12 `:1173-1177`. **Nothing owed.** |
| AN-05 | non-blocking | The `monitoring.spec` GUI is out of scope; Part C `:3280-3304` has no behaviour clause; the excluded clause lives at `spec/monitoring.spec:83-107`. |
| AN-06 | BLOCKING | The two tracked mirrors assert a surface that does not exist and are cited as its documentation by `CHANGELOG.md:16-17` and `:19-25`. |
| AN-N1 | BLOCKING | "Recommended option marked" is unimplementable from the data model: `backends.py:129-143` builds `{question, choices}` only; `grep -c recommended orchestration/*.py` → 0. Rule wording: *a question envelope SHALL carry `recommended` (int index or null), and any surface rendering decisions SHALL print it as `N) choice (recommended)`.* Check: `grep -c recommended orchestration/backends.py` → ≥1 (today 0). |
| AN-N2 | BLOCKING | `CHANGELOG.md:404-420` states the withdrawn component "gains the hub REST API" and "becomes a web interface served from a Docker container", while `:689-705` states no such surface exists. Rule wording: *a changelog entry SHALL NOT describe a surface absent from the tree in the delivered tense.* Check: `grep -c 'api/hub' CHANGELOG.md` → 0 after correction (today 4). |
| AN-N3 | non-blocking | `--release vX.Y.Z` in §11:934 contradicts §11.1:946 ("takes no argument"). Out of this request's scope. |
| AN-08 | — | The request's `R-OG-*` IDs are unresolvable: 52 in the withdrawn text, 0 in any `*.spec`, 2 in each mirror. New IDs must be minted in the authority. |

**Deliverable without any amendment:** the read-only run/step/transcript views and
a 1-second refresh **already exist** (`status --watch`; `agent-monitoring
--interval 1`, `__main__.py:216,533`; §16.2 `:1389`). Everything else needs one.
**Increment order:** I1 mirrors and changelog closed · I2 `--no-stdin` clause ·
I3 decision panel · I4 read-only provider inventory · I5 read-only Ollama card ·
I6 container/REST only after a §2 amendment.

---

## 4. Architect (`architect`) — rule 1, these are final

| ID | Verdict and ruling |
| --- | --- |
| AR-01 | **CONFIRMED.** No server module under `orchestration/`; `tests/test_static_scans.py:80-82` asserts `_scanned("orchestration", NETWORK_MODULES) == set()`. Placement is a **new top-level package**, and the amendment must be a **spec** amendment naming the files first, the test amendment second: Part A §4 enumerates 15 normative files and any deviation is a defect. |
| AR-02 | **CONFIRMED on facts, CORRECTED on model.** "Read-mostly second process" is wrong: the repository already ships the sanctioned reader — `ReadStore` (`achat/monitoring/state.py:303-320`), `mode=ro` + `query_only`, one fresh store per poll. Clone it; never a second writer. |
| AR-03 | **CONFIRMED** (`:2984-2989`): two literals, no address from environment or configuration. |
| AR-04 | **CORRECTED evidence, conclusion stands.** `git grep "api/hub"` has hits in `CHANGELOG.md:405-409` and the prior contributions file, and **zero** under `*.py`. Hub token minted out of band by `issue-token`; no route issues a token. |
| AR-05 | **CONFIRMED** (`V10`–`V12` `:3004-3023`); `V14` also bars every mutating route. |
| AR-06 | **CORRECTED.** `mcp.py:235-255` shares `views.py`'s ASCII width-fitted projection, not a model. Share the projection, add an HTML adapter; never push HTML through `views.py`. |
| AR-N1 | **BLOCKING.** The surface must not be specified or landed until Part A §2 and the §4 file list are amended to name every new module. Check: `grep -n "orchestration/web" spec/acpgen_and_monitor.spec` → one line per file; `grep -c "no sockets, no network listener"` → 0. |
| AR-N2 | **BLOCKING.** The web process SHALL NOT construct `Store`, call `worker_lock`, `consume_token` or any `control.*`. Check: `git grep -c "Store(\|worker_lock\|consume_token" -- orchestration/web` → 0. |
| AR-N3 | **BLOCKING.** No provider credential accepted, stored, transmitted or rendered; no write to any repository file. Check: `git grep -n "write_text\|open(.*\"w"` in the package → 0; `git grep -in "api_key"` → 0. |
| AR-N4 | non-blocking. No WAL (`:1484`); a 1 Hz poller contends on commit, so the cadence stays unnormative and the refresh user-initiated. |
| AR-N5 | non-blocking. Detection is host-namespaced (`agents.py:110` `/proc`, `:141` `ps -W`); a container sees no agents. |

**(d) Ruling: a local process, not a container.** No tracked `Dockerfile`
(`git ls-files | grep -ic docker` → 0); the state, the agents and the git tree are
on the host, so a container adds a namespace that hides what it must read.
**(e) Boundary:** `orchestration/readstore.py` + `orchestration/web/{__init__,
server, pages}.py`; `server.py` the sole socket importer, `pages.py` no
`sqlite3` and no network, `readstore.py` the only other `sqlite3` knower.
Direction: web → (readstore, views, transcripts), never back; nothing imports
`orchestration.web`; never `acpgen` (`tests/test_static_scans.py:104-112`).

**Non-negotiable checks:** `tests.test_static_scans` OK with the network equality
now a **named single-module set**, and a planted second importer failing it ·
`git grep -c sqlite3 -- orchestration` → exactly `readstore.py`, `state.py` ·
`git grep -n "getenv\|environ" -- orchestration/web acpgen/gui.py` → empty.

---

## 5. Database and Data Warehouse Specialist (`dba_dwh_specialist`)

| ID | Verdict |
| --- | --- |
| DBA-01 | **CORRECTED (substance confirmed).** A **current-schema** file opens and reads under `0444` with no write and no sidecar; only a pre-v1.17 file fails (`OperationalError: attempt to write a readonly database`). The sharper hazard is silent re-permissioning: `os.chmod(directory, 0o700)` (`state.py:66`) and `:74` turned a `0555` mount into `drwx------`. The impossibility is of *using `Store`*, not of SQLite. |
| DBA-02 | **CONFIRMED**, schema detail corrected: seven tables (`agents, attempts, run_env, runs, sandboxes, steps, tokens`), **no `user_version`** (`grep -n user_version` → empty; migrations are `PRAGMA table_info` sniffs at `:125-132`); existing DBs measure `application_id/user_version = 0 0`. |
| DBA-03 | **CONFIRMED, remedy corrected.** WAL must be refused (`journal_mode` measures `delete`; `achat/monitoring/state.py:17-18,414-415` forbids it as sticky). A `mode=ro` reader beside a `BEGIN IMMEDIATE` writer returned in 0.000 s, no `-wal`/`-shm`. Use `mode=ro` + `query_only` + a 250 ms `busy_timeout`. |
| DBA-04 | **CORRECTED.** Atomic token consumption already exists (`state.py:582-601`); an audit log cannot live in a read-only mount and needs a hub-owned writable file with one writer, while answers become claim rows the console drains. |
| DBA-05 | **CONFIRMED on Oracle/DWH** (`grep -rn "oracledb\|conn.yaml\|RDV" orchestration` → none; stdlib only). **REFUTED on the path**: the surface reads `orchestration/state.py`, not `acpgen/`; `acpgen/gui.py:19-21` (V14) forbids any handler touching a file or a database, so that module cannot be extended. |
| DB-N1 | **BLOCKING.** State root `0700`, DB `0600`, so a container of another UID cannot read the mount. *Rule:* the surface MUST read the console state only through a read-only store (`mode=ro`, `query_only=ON`, no mkdir/chmod/DDL/migration/`PRAGMA journal_mode`). *Check:* open the mounted file with `mode=ro` → a row count, then `ls` shows no `-journal`. |
| DB-N2 | **BLOCKING.** `drop_run` deletes an explicit list (`:221-259`) under `PRAGMA foreign_keys=ON` (`:71`); any new `REFERENCES runs(id)` table breaks `drop run`. *Rule:* every new state table MUST be deleted inside `drop_run`'s transaction or declare `ON DELETE CASCADE`, and `PRAGMA foreign_key_check` MUST be empty afterwards. |
| DB-N3 | **BLOCKING.** "Recommended option marked" is un-derivable from the data model (`backends.py:129-143`; answers are stdin-only, `__main__.py:308-345`). *Rule:* an interrogation row MUST store `ordinal`, `label`, `recommended` (0/1), `answer`, `answered_at`, `answered_by`. |

**Non-negotiable checks:** a `:ro` mount with no sidecar and an unchanged tree ·
`PRAGMA user_version` stable across two opens · a 60 s poll at 1 Hz during a live
console write with zero `database is locked` and an empty `foreign_key_check`.

---

## 6. ITSO (`itso`) — rule 2, never overridden, zero tolerance

**Verdict at this phase: WITHHELD.** A network control-plane surface is proposed;
no test, image or scan exists to review. **No verdict is in force at the shipped
blob** `2df8299c…` / 3304 — the last verdict bound `ce646b64…` / 3298.

| ID | Verdict and binding wording |
| --- | --- |
| SEC-01 | **CORRECTED.** The mask norm is **§16.8 `R-A-03`** (`:1597`), not §11.3 (the recommendation register, `:1103`). The residual is narrower than the Lead said: a `-p 127.0.0.1:` publish is reachable only from processes sharing the host network namespace (a `--network host` sibling, WSL2 loopback forwarding), which reach everything on the host loopback. *Rule:* a read surface over `.acp-orchestrator/` SHALL be reachable only from the loopback address actually published, SHALL refuse a `Host` other than `127.0.0.1:<port>` or `localhost:<port>`, and SHALL NOT serve a transcript, a request text or an `agents.command` line before the whole line is masked. |
| SEC-02 | **CONFIRMED.** Precedent §7 (`:713`) and §9.4 (`:824`): sha256-only storage (`:832`), single-use, TTL, atomic consume. *Rule:* every state-changing route SHALL require a one-time token issued by a separate `issue-token` invocation, SHALL refuse without it, and SHALL NOT expose a route that issues, extends or lists a token. |
| SEC-03 | **CONFIRMED, anchor corrected:** §10 has no "10.5" heading; the clause is §10 item 5, *Secrets* (`:911`). *Rule:* the surface SHALL NOT accept, transmit, display or store a provider API key, and SHALL display authentication state only. |
| SEC-04 | **CONFIRMED.** *Rule:* the surface SHALL render `agents/*.md` read-only and SHALL expose no route that writes, renames or deletes a role profile. |
| SEC-05 | **CONFIRMED, widened:** the listener SHALL NOT live under `orchestration/` — the allowlist edit is refused, not reviewed (`tests/test_static_scans.py:82` asserts `set()`). |
| SEC-06 | **CONFIRMED.** §10 item 2 (`:892-899`) accepts three gestures and **one** state-changing GUI action (§16.3 `:1434`); a second contradicts it. Ollama lifecycle control is refused. |
| SEC-07 | **CONFIRMED.** `git ls-files | grep -i docker` → rc 1. *Rule:* the image SHALL pin its base by digest, carry no secret in any layer or environment, refuse a non-loopback publish, and stop cleanly on SIGTERM. |
| SEC-08 | non-blocking, tracked. Every hub call audit-logged **and** redacted through the one masker `R-A-03` binds (`achat/monitoring/redact.py:86`). |
| IT-N1 | **BLOCKING.** A request handler MUST NOT open a `Store` — `state.py:65-77` does `mkdir`, `chmod`, `executescript` and `ALTER TABLE` (`:127`, `:161`) on every open. One writer process only. |
| IT-N2 | **BLOCKING.** The surface MUST refuse to start unless `.acp-orchestrator/` is `0700` and `state.sqlite3` `0600`; the `chmod` in `try/except OSError: pass` (`:67`, `:75`) fails open. Measured: both `0777` today. |
| IT-N3 | **BLOCKING.** No listener SHALL land at a blob without a verdict naming that blob. |
| IT-N4 | **BLOCKING.** A mutating route MUST take the token in a request header, MUST refuse any request carrying `Origin`, `Cookie` or `Authorization`, MUST emit no CORS header, and MUST answer with the V13 generic body only. |
| IT-N5 | **BLOCKING.** The image (if ever authorised) MUST NOT mount the Docker socket, MUST run non-root with a read-only rootfilesystem, MUST pin its base by digest, and the process MUST NOT open an outbound connection — an operator-supplied Ollama base URL is otherwise an SSRF channel. |
| IT-N6 | non-blocking. Agent-controlled text MUST be newline-escaped in audit lines and HTML-escaped in views; run ids and profile names reuse the §5.1 regex and containment (`:421-425`). |

**Numbering:** `R-A-16`…`R-A-19` are **reserved** to the achat plan
(`docs/plans/acpgen-v2.3.0-release-cut-plan.md:210`, `D-19`). These clauses pin as
`R-A-30`…`R-A-40`, each carrying the `V7`–`V13` invariant (`:2981-3020`).

**Serious addition the Lead did not carry:** `.acp-orchestrator/` and
`state.sqlite3` are `0777` today — every local process can rewrite the control
plane's state, listener or not. That is a finding independent of this plan.

---

## 7. Developer (`developer`)

| ID | Verdict |
| --- | --- |
| DV-01 | **CORRECTED.** The guards are real (`tests/test_design_checklist.py:387-407`; `tests/test_spec_blob_pin.py:89-91` green at `a0354c3` / `2df8299c` / 3304) but **not red**: `tests/test_static_scans.py:15-17,33-37` scans only `acpgen/` and `orchestration/`, so a new top-level package passes **silently**. |
| DV-02 | **CONFIRMED**, one correction: the `spec/` writer must be the `spec_specialist`; "web package one writer" is moot before the amendment. |
| DV-03 | **CONFIRMED.** `find . -maxdepth 2 -iname Dockerfile* -o -iname .dockerignore -o -iname host_bridge` → nothing; only prose in the two mirrors. `./host_bridge/agent_clis_setup.sh` describes a file that does not exist. |
| DV-05 | **CONFIRMED.** `__main__.py:132,359,361`; refusals `:499-513`; `grep -rn no-stdin docs/` → 0 hits. |
| DV-06 | **CONFIRMED.** `views.py:74,81,119,135`; mask `views.py:19-21,62`; precedent `monitor.py:335`. |
| DE-N1 | **BLOCKING.** The surface SHALL NOT be implemented before Part A §2 and §4 are amended. Check: `grep -c "A web interface" spec/acpgen_and_monitor.spec` → 1 today, 0 after. |
| DE-N2 | **BLOCKING.** Every writable path SHALL be named in the spec. Measured: `executescript("CREATE TABLE IF NOT EXISTS")` succeeds on a read-only connection, while `ALTER TABLE runs ADD COLUMN` raises. |
| DE-N3 | **BLOCKING** — but its evidence was **refuted** by the primary thread: the withdrawn text's only provider hit is *"provider keys stay in the [host file]"* (`git show bf2a923^:… | grep -in provider` → 1 line, `:87`), a rule about the image, not a prohibition of a page. The conclusion holds for another reason: **no authority states the page at all**. |
| DE-N4 | **BLOCKING.** The network allowlist SHALL be extended to any new package; only `tests/test_suite_size.py:100-115` reddens today. |
| DE-N5 | **BLOCKING.** Bind semantics SHALL be reconciled — resolved by the local-process ruling: one literal, `127.0.0.1`. |
| DE-N6 | **BLOCKING (refused).** `agents/*.md` SHALL NOT be web-writable: eleven self-binding profiles, no clause, no guard. |

**Measured entry points:** `./.venv/Scripts/python.exe -V` → 3.14.7 (bare `python`
→ 3.11.16) · the verb is `list`, not `runs list` · `select count(*) from runs` →
0, so `status`/`show`/`transcript` are **not measurable today without a seeded
store** · `python -m orchestration --help` exits 0.

---

## 8. Tester (`tester`)

**Phase verdict: PLAN-REJECT for the request as specified; PLAN-ACCEPT for I1–I3
plus the amended surface. Nothing is implementable as written.**

| ID | Verdict |
| --- | --- |
| TS-01 | **CORRECTED: all four guards are green at `bbb494c`, none red.** `test_no_network_import_under_orchestration` (`== set()`, `:81`); `test_acpgen_network_import_is_empty_or_gui_only` (`== {"acpgen/gui.py"}`, `:83-89`); `test_exactly_five_markers_name_the_five_surfaces` (`:218-254`); `AuthorityBlobPinTests` — four tests (`:386-436`), OK. The roots are only `acpgen/`, `orchestration/` (`:24-25`): a third root passes silently. |
| TS-03 | **CORRECTED on Docker:** `/usr/bin/docker` exists, no `Dockerfile` is tracked, executing it here is not authorised → `BLK-DOCKER-RUN`. Confirmed: `BLK-WEB-RENDER` (`NO_BROWSER_ON_PATH`), `BLK-POSIX-MODE` (`ls -ld .acp-orchestrator` → `drwxrwxrwx`), `BLK-SIGTERM`. |
| TS-04/05 | **CONFIRMED.** New regression tests required: spec-absent, mirrors-not-in-force, no key route, profiles read-only. Independence: the tester and the ITSO sign **one synchronized commit SHA** in sessions independent of each other (`AGENTS.md:72`, `:205`); no earlier verdict carries. |
| TS-06 | **BLOCKING.** The surface MUST NOT be implemented under the authority in force (Part A §2 `:282-287`; `V10` `:3000-3005`; `V14` `:3021-3023`; `V15` `:3025-3031`). Check: `grep -n "no sockets, no network listener" spec/acpgen_and_monitor.spec` → 1 hit (`:286`). |
| TS-07 | **BLOCKING.** A module importing the socket stack under `orchestration/` reddens a green scan and breaks `V15`. Check: `python -B -m unittest test_static_scans -v` → OK, test count unchanged. |
| TS-08 | **BLOCKING.** The network scans MUST cover every first-party root before any new package. Check: `grep -rn "modules_importing(" tests/*.py` → 2 roots today; ≥3 plus a planted-violation test after. |
| TS-09 | non-blocking. The changelog self-contradiction (`grep -c orchestrator_gui.spec CHANGELOG.md` → 8). |

**Matrix:** 13 rows, 9 runnable today; `BLK-STORE` covers every
`list`/`status`/`transcript`/register row until a seeded fixture exists.

---

## 9. Documentalist (`documentalist`)

| ID | Verdict |
| --- | --- |
| DOC-01 | **CONFIRMED, reasoning corrected.** "Absent from the index" is not the defect — **no** spec mirror has an index row (`grep -c acpgen_and_monitor.md docs/README.md` → 0); an index row would break the convention. The defects are the governance sentence and six dead links (DOC-07). |
| DOC-02 | **CONFIRMED, sharpened.** `CHANGELOG.md:10-17` is **true** (`__main__.py:132`, `tests/test_orchestration_no_stdin.py`); only its citation is wrong. `:19-25` describes a surface that does not exist. **Two different annotations, not one.** |
| DOC-03 | **CONFIRMED.** `docs/tasks/orchestrator-gui.md` absent; the pin pair today `bbb494c7…` / `2df8299c…` / 3304, previous `5364a72a…` / 3251 → **differs**. |
| DOC-04 | **CONFIRMED, precedent found.** Release cut `AC-24` (`docs/tasks/acpgen-v2.3.0-release-cut.md:508`) expects `grep -c 'orchestrator_gui.spec' docs/README.md` → 0. |
| DOC-05 | **CONFIRMED, measured absent.** In the 3304-line authority: `grep -c Documentalist` → 0, `operator_delegate` → 0, `clarification` → 0; "eleven" there means transcript labels (`:533`), not profiles. |
| DOC-07 | **BLOCKING.** The repository MUST NOT cite or link a specification path it does not track; a live page citing a withdrawn path MUST carry the withdrawal notice, corrected in place by its owner in the same landing. Offenders: `spec/acpgen_and_monitor.md:33`, `.fr.md:38`, `spec/monitoring.md:32`, `.fr.md:34`, `spec/achat-web-cli.md:47`, `.fr.md:50`, `agents/spec_specialist.md:69-70,77`. Check: `grep -rn 'orchestrator_gui\.spec' spec/*.md agents/ | grep -vc '^spec/orchestrator_gui'` → 0 (today 8). |
| DOC-08 | **BLOCKING.** A shipped console behaviour SHALL have a normative Part A clause; it MUST NOT be documented only by a changelog bullet and a withdrawn mirror. Check: `grep -c 'no-stdin' spec/acpgen_and_monitor.spec` → ≥1 (today 0). |
| DOC-09 | **BLOCKING.** `docs/README.md` conventions SHALL register the withdrawal-notice template beside the correction-notice and evidence-status ones; the index SHALL gain one row per live file and none for a file not in force. |
| DOC-10 | non-blocking. `docs/releases/v2.3.0.md:794-796` still says the verdict is "granted at one blob — `ef668c20`, 3237 lines", contradicting its own header row (`:13`). Owner: release cut `C-3`. |
| DOC-11 | non-blocking. One `## [Unreleased]` and zero version headings in 1329 lines; shipped and planned entries are indistinguishable — the root cause of the `:404`/`:689` contradiction. This plan MUST NOT add a heading. |
| DOC-12 | **BLOCKING.** The plan SHALL state, per refused surface, the clause that refuses it and the follow-up owner. |

**Deliverable texts.** Line 1 of `spec/orchestrator_gui.md`:

> `> **Not in force:** this mirror derives from spec/orchestrator_gui.spec, withdrawn at bf2a923 (docs/tasks/acpgen-v2.3.0-release-cut.md §2.9). No surface described below exists in this build; the only authority is spec/acpgen_and_monitor.spec, and this page re-enters force only through that spec's gate.`

Line 1 of `spec/orchestrator_gui.fr.md`:

> `> **Non en vigueur :** ce miroir dérive de spec/orchestrator_gui.spec, retirée à bf2a923 (docs/tasks/acpgen-v2.3.0-release-cut.md §2.9). Aucune surface décrite ci-dessous n'existe dans ce build ; la seule autorité est spec/acpgen_and_monitor.spec, et cette page ne revient en vigueur que par la porte de cette spec.`

Changelog annotations — appended after `:17` and after `:25` respectively, never
deleted, no new heading:

> `**Citation corrected:** the flag ships (orchestration/__main__.py:132); the mirrors cited here derive from a withdrawn spec (### Removed), and its normative home is the Part A clause this plan adds — grep -c no-stdin spec/acpgen_and_monitor.spec → 0 until that clause lands.`

> `**Not in force:** the AI-providers page belongs to the spec withdrawn at bf2a923; no card, key field, usage meter or Ollama control exists in this build, and the mirrors carrying this description are banner-marked, not authority.`

**Task-note skeleton (eight sections):** request, authority and ruling · the
mirrors' disposition and their dead links · the changelog annotations, quoted
before and after · the pin record (four lines, before and after each `spec/`
write) · the OD follow-up report · the `BLK-*` list · decisions and bypassed
findings, matching the run state · verification evidence and known limitations.

---

## 10. Product Designer (`product_designer`) — rule 3, design impact material

| ID | Verdict |
| --- | --- |
| PD-01 | **CORRECTED — not a sixth surface, a seventh.** `orchestration/monitoring_gui.py` (tracked, 486 lines, tkinter, 2 s poll) ships as `orchestration agent-monitoring` (`__main__.py:215-217`) and is unregistered. Registry = 5 (`tests/test_design_checklist.py:70-99`); `grep -rh '^surface:' docs/design | wc -l` → 5. |
| PD-02 | **CONFIRMED.** Nothing retires the tkinter GUI; `V7`–`V15` (`:2924-3045`) govern `acpgen gui` only. The web surface is additive. |
| PD-03 | **CORRECTED.** No toggle is possible: `V11` `default-src 'none'` and `V12` no form also block CSS and any state-persisting `POST` (405, `V10`). One reload link and a server timestamp. |
| PD-04 | **CONFIRMED, tightened.** Presence only, no masked fragment: `docs/design/review.md:263` (`FR-17`) proves masks print as fragments. |
| PD-05 | **CORRECTED.** A live region is refused — no script means no dynamic content (`docs/design/wcag-2-2-aa-checklist.md:127`, 4.1.3). Focus, contrast, zoom and target size are UA defaults, not ours. |
| PD-06 | **CONFIRMED.** `BLK-WEB-RENDER`, owner `product_designer` (`:3034`). |
| PD-11 | **BLOCKING.** The surface SHALL NOT serve a time-based, meta or script refresh: one `GET` reload link plus a server-rendered `Status as of <UTC ISO-8601>` line, and no `http-equiv="refresh"`, `<script>`, `<form>`, `<input>` or `<button>`. Link text `Reload run status`; timestamp line `Status as of 2026-…, reload to see newer events`. Check: `grep -rEi 'http-equiv="refresh"|<script|<form|<input|<button' orchestration/web/ | wc -l` → 0. |
| PD-12 | **BLOCKING.** A surface SHALL land with intent page, `surface:` marker, as-built page and registry update in **one commit**. Touch points: `tests/test_design_checklist.py:70,:94,:390,:457,:472`; `tests/test_design_asbuilt.py:50,:71`; `docs/design/README.md:19-23,43`; `component-inventory.md:4,36,117`. Check: `grep -rh '^surface:' docs/design | wc -l` → 6. |
| PD-13 | **BLOCKING.** Options SHALL be numbered `<ol>` items and the endorsed one SHALL carry the literal text `(recommended)` — never colour or weight alone — matching `__main__.py:314` and `agents/operator_delegate.md` rule 2. Check: `grep -c '(recommended)' docs/design/run-decisions.md` → ≥1, and the console echo string appears verbatim. |
| PD-14 | advisory. Every nav link 403s once the token is kept out of links (`V9`; `review.md:255` `FR-9`): a multi-page site of dead links needs an authority change first. |

**Non-negotiable checks:** zero `http-equiv="refresh"`, `<script`, `<form`,
`<input`, `<button` and zero `aria-live` in the package · registry count 6 after
the landing · one `<h1>`, one `<main>`, one `<nav aria-label="Main">` in the
served bytes · empty state naming the first action · `(recommended)` as text.
**Blocked:** contrast, non-text contrast, 200 % zoom, 320 px reflow, screen
reader, focus ring.

---

## 11. OD follow-up report — determine before next run

Compiled by the Project Lead for the `spec_specialist` once the operator answers
§3.2 of the plan. The answers are rulings, not preferences.

| OD | Question | Resolution so far | Determining rule or role | Clauses touched |
| --- | --- | --- | --- | --- |
| OD-1 | Authorise the normative write that opens a surface | **Awaiting the operator** | rule 4 + rule 11; withdrawal record §2.9 | Part A §2, §11 |
| OD-2 | Confirm the container refusal, or override | **Awaiting the operator**; the architect's ruling stands until overridden | rule 1 — `AR-02`, `AR-N5` | Part A §2 |
| OD-3 | Risk acceptance for a loopback listener | **Awaiting the operator** (the ITSO cannot accept it itself) | rule 2 — `SEC-01`, `IT-N3` | the new mask and bind clauses |
| OD-4 | The two residual mirrors | **Awaiting the operator** | rule 4 — `DOC-01`, `AN-06` | `spec/orchestrator_gui.*.md`, `CHANGELOG.md` |
| OD-5 | Provider and Ollama card scope | **Awaiting the operator** | rule 2 — `SEC-03`, `SEC-06` | none today |
| OD-6 | The eight dead citations and `agents/spec_specialist.md` | **Awaiting the operator** | `DOC-07` | six mirrors, one profile |
| OD-7 | Target version | **Awaiting the operator** | delivery discipline | none claimed |

Resolved without the operator, recorded as `auto` with the determining rule, in
§3.1 of the plan: the carrier (Part A amendment), the process form (local), the
route surface, the refresh policy, the reader's placement, the store's read
contract, mask-before-render, header-only tokens, `(recommended)` presentation,
design registration timing, `--no-stdin`'s home, and the withdrawn component's
non-resurrection.

---

# Part B — the plan-step consultations for revision v5

Nine independent sessions, three waves, dispatched from the primary thread because
the Project Lead's runtime exposed no delegation tool (record: §B.0). Every figure
below was measured by the role that states it, at HEAD `175c75bb…` unless a
different SHA is named. The authority blob is `2df8299c…` / 3304 at every commit
from `623152e` to `175c75b`. Clause IDs are stable and continue each role's
sequence; they are plan identifiers, not yet specification text.

## B.0 Dispatch and independence

- **Project Lead (`team_lead`)** was asked to coordinate the waves. It reported
  `tools.agents.spawn` unavailable in its runtime and returned the verbatim
  per-role briefs instead, with its consolidated pass and OD classification.
- **The nine briefs were therefore dispatched from the primary thread**
  (`AGENTS.md`: "If the client limits delegation to the primary thread, that
  thread dispatches the Project Lead's assignments"). Each child received its
  role ID, scope, worktree, the exact `agents/<id>.md` path, the instruction to
  read `AGENTS.md` and that profile first, the read-only constraint and an
  evidence standard.
- **Waves were used, not one pass:** wave 1 (`analyst`, `architect`,
  `spec_specialist`) framed wave 2 (`dba_dwh_specialist`, `itso`, `developer`),
  which framed wave 3 (`tester`, `documentalist`, `product_designer`). Each later
  brief pasted the earlier findings with an instruction to verify or refute them.
- **No required role was unavailable.** Independence is real: nine separate
  sessions, none sharing a context with another.
- **Concurrency.** A second run committed four times during the step
  (`a258dc7`, `5ef03cf`, `b82def9`, `175c75b`) and held ten uncommitted paths.
  Each role re-stated its own base; the drift is recorded in the plan §0 and §1.

## B.1 Functional Analyst (`analyst`)

**Findings**

| ID | Sev | Finding |
| --- | --- | --- |
| `AN-5-01` | BLOCKING | The French mirror is a **superset** of the English one: 130 vs 116 lines, 22 vs 20 bullets, no element present only in English. Three elements are French-only: the decisions log at `:27`, the `--phase` block at `:28-36`, the "Olloma" line at `:54`. |
| `AN-5-02` | BLOCKING | `/docs/<spec_name>.spec` cannot exist: `git ls-files 'docs/**/*.spec'` → 0, the one-authority constant is `orchestration/delivery.py:42`, and the gate reads `spec/` only. The authority already says where decisions go (`R-A-06`, `:199-227`). |
| `AN-5-03` | BLOCKING | The `--phase` block is **already delivered and normative** (`### 11.2`, `R-A-12`–`R-A-14`, `__main__.py:83,114,176,192`, refusal strings matching verbatim, 35 tests green). Only its documentation is owed. One accuracy defect: the French text omits `unrecorded` from the provenance set (`state.py:30`). |
| `AN-5-04` | BLOCKING | No `R-OG` ID resolves anywhere: 41 unique in the withdrawn 261-line file (63 occurrences), 0 in the authority. |
| `AN-5-05` | BLOCKING | Three increments lacked a user outcome (`I2b`, `I5`, `I6`), five lacked a preview (`I1b`, `I1c`, `I2b`, `I5`, `I6`), one lacked an acceptance check (`I6`). |
| `AN-5-06` | material | Five request elements had no owner: the decisions log, the docker-traffic line, the `R-OG` citations, the French copy defects, and the `AGENTS.md` end-of-run authority documentation. |

**Clauses**

- `AM-OG-01` — A specification MUST live only under `spec/`; an operator decision
  SHALL be recorded in the run state and the governing spec's OD annotation, then
  folded into the authority under the blob pin. *Check:* `git ls-files | grep -cE
  '^docs/.*\.spec$'` → 0.
- `AM-OG-02` — A mirror SHALL NOT state a rule its authority does not state.
  *Check:* `grep -cE 'Olloma|docs/<spec_name>|R-OG-4\.3' spec/orchestrator_gui.fr.md` → 0.
- `AM-OG-03` — Every request element SHALL be carried by exactly one increment or
  refused with its clause and owner. *Check:* the ledger and the refusal table
  cover every French bullet; the orphan set is empty.
- `AM-OG-04` — The plan SHALL carry the `AGENTS.md` end-of-run authority
  documentation as an increment with owner, blob, gate and re-verdict. *Check:*
  `grep -cE 'operator_delegate|clarification loop' spec/acpgen_and_monitor.spec` → ≥2.
- `AM-OG-05` — Every increment SHALL state its user outcome before approval.
  *Check:* `grep -c '\*\*User outcome:\*\*' docs/plans/orchestrator-gui-reentry-plan.md` ≥ increments.

**Verdict:** REVISE AGAIN for the v4 baseline; the six no-write increments met
Definition of Ready, and `I2b`/`I5`/`I6` did not. Recommended the seventh
increment that became `I7`.

## B.2 Architect (`architect`)

**Rulings re-validated at HEAD**

| Ruling | Status | Basis |
| --- | --- | --- |
| Local process, not a container | **Final (rule 1)** | the authority mentions `docker`/`container` 0 times; no tracked `Dockerfile`; `host_bridge/` does not exist |
| Listener in `orchweb/` | **Final (rule 1)** | `tests/test_static_scans.py:81` asserts `_scanned("orchestration", NETWORK_MODULES) == set()` |
| "Clone `ReadStore`" | **CORRECTED (material)** | `ReadStore` raises *"the state database carries no identity"* on this store (`application_id 0`, `user_version 0`); only the connect protocol is reusable |
| The projection is side-effect free | **CORRECTED (material)** | `views.status_lines` defaults `recover=True` → `store.lock()` + `store.recover()` (`:81-88`); `lock()` creates a per-run lock file; `recover=False` is the seam (`monitor.py:335`) |
| One masker | **CORRECTED** | three ship (`transcripts.py:67`, `achat/monitoring/redact.py:15`, `acpgen/log.py:27`) |
| The route-shape inheritance | CONFIRMED | `V7`, `V10`, `V11`, `V12`, `V13`, `V14` read at HEAD, unchanged |
| `V9`'s token model | **cannot be inherited verbatim** | `V9` mints one token per run with `token_hex`; `§9.4` mints per action with `token_urlsafe(32)` and consumes inside `Store.write()` |
| `V10` and `V15` | **must be amended with `§2`** | `V10` admits no `POST`; `V15` names `acpgen/gui.py` as the single network importer |

**Clauses**

- `ARC-01` — The admission write SHALL amend Part A `§2`, the `§4` file list and
  Part B `V10`/`V12`/`V15` in one blob. *Check:* the `V15` literal
  `is the **single** module` → 0, and `orchweb/server.py` named → ≥1.
- `ARC-02` — A listener SHALL NOT call the projection without `recover=False` and
  SHALL NOT expose `lock`/`recover`/`write`. *Check:* `grep -rn 'status_lines('
  orchweb/ | grep -vc 'recover=False'` → 0.
- `ARC-03` — The reader SHALL assert its own identity and SHALL NOT import the
  `achat` reader. *Check:* `grep -rc 'achat.monitoring.state' orchweb/` → 0, and a
  foreign-schema fixture refused with the generic body.
- `ARC-04` — No route SHALL consume a token or construct `Store`, and the answer
  route SHALL NOT be planned until the authority names the transport. *Check:*
  `grep -rc 'consume_token\|Store(' orchweb/` → 0.
- `ARC-06` — Every static invariant SHALL be an AST set-equality over a named root
  or a `*.py`-restricted grep, with a non-vacuity floor. *Check:* the `comm -3`
  pair, floor ≥ 4.
- `ARC-07` — The page SHALL mask through the one implementation bound to the
  authority. *Check:* no `REDACTED` literal under `orchweb/`.

**Verdict:** hold the surface. I0, I1a, I1b, I1c, I2a, I3 unaffected; I2b/I4/I5
gated on `OD-1` plus `ARC-01/02/03/06/07`; **I6 blocked outright** by `ARC-04`.

## B.3 Spec Specialist (`spec_specialist`) — the gate record

**Gate at `2df8299c…` / 3304, HEAD `5956875`**

| Field | Value |
| --- | --- |
| Files under `spec/` | 11, no `orchestrator_gui.spec` |
| Pin declared | `tests/test_spec_blob_pin.py:89-91` → `a0354c3` / `2df8299c…` / 3304, monitoring `8140ed22…` / 127 |
| Differs from previous pin | yes — previous `ce646b64…` / 3298 (`e24f168`); the immediately earlier pair `5364a72a…` / 3251 is **two** pins back |
| Complete | pass for I0/I1a/I1b/I1c; fail for I3 (no clause exists) |
| Unambiguous | pass for the clauses those increments read |
| Consistent | fail — the two mirrors and one dead component pointer |
| **Verdict** | **PASS for I0, I1a, I1b, I1c; WITHHELD for I2a, I2b, I3–I6 and the end-of-run write** |

**Rulings:** `### 11.5` is the only admissible home for the new clauses
(`### 11.2` is a declared security heading, `tests/test_spec_blob_pin.py:112`,
three pinned members, `tests/test_spec_truthup.py:99`); the two authority writes
are **two blobs, `11.5` first**, because I3 must implement a clause already in
force, while the run-end record is owed only at the end; the minted IDs are
`R-A-20`…`R-A-24` because `R-A-16` is the `achat` plan's start (`D-19`); forced
test edits are `tests/test_spec_blob_pin.py:89-91` and
`tests/test_spec_truthup.py:85-103`, `:467`, `:646-649`, with `:112` and `:99`
untouched; `## 2. Scope` occurs twice (`:250`, `:2114`) so every citation names
its part; the schema-version marker test pins `1..24` and moves with each write.

**Finding** `SS-01` — the authority cited `spec/achat-web.spec` at `:1135`, absent
at `623152e`/`5956875`; the file is tracked at `5ef03cf`, so the finding is
historical. **Verdict per increment:** pass I0/I1a/I1b/I1c; write required for
I2a and the run-end record; withheld for I2b and I4–I6.

## B.4 Database and Data Warehouse Specialist (`dba_dwh_specialist`)

**Data model (admissible, with a corrected key).** Tables `question`,
`question_option`, `question_answer`, `question_audit`; key
`(run_id, attempt_id, ordinal)` — `attempt_id` is in scope where answers are
collected and v4's three-column key aliases two attempts of one step;
`recommended` as `INTEGER CHECK (0,1)` with a **partial unique index** so "at most
one" is an engine constraint; the audit row has **no foreign key** and survives
the run; `answered_by` has no source at HEAD
(`git grep -n "getuser\|getpass" -- orchestration/ achat/` → 0), so the clause
must name the value it records.

**`drop_run` measured** (`state.py:232-240`, `BEGIN IMMEDIATE`, `PRAGMA
foreign_keys = ON`): seven statements, no cascade anywhere, no `unlink` of lock
files. Reproduction of the same list with a `REFERENCES runs(id)` table:
`FK=ON` + no delete → `IntegrityError`, the run **cannot be dropped**; `FK=OFF` +
no delete → silent orphan; cascade alone → fires only with the pragma on;
explicit delete → clean in both. **Therefore the explicit delete is mandatory and
cascade is defence in depth.**

**Reader.** `achat/monitoring/state.py:403-416` refuses the store. The reader must
assert a fingerprint it measures: closed table set, `runs` column set,
`application_id = 0`, `user_version = 0`, `journal_mode = delete`; a missing path
must create nothing (measured), unlike `Store()`.

**Pipeline:** `git grep -in "rdv\|cdc_view\|oracle" -- orchestration/ achat/` → 0.
**Impact nil** — no Hub/Link/Satellite, no `CDC_view`, no dataflow, no Oracle
transform, no dependency is touched; the control-plane store is not a DWH source.

**Clauses:** `R-A-25` (explicit delete inside `drop_run`'s transaction, before the
referenced row; `foreign_key_check` empty), `R-A-26` (reader fingerprint,
`recover=False`, no `achat` import, no `Store`), `R-A-27` (one masked form, mask
at write recorded as a retention decision). **Retracted:** "no seeded store,
blocked". **Verdict:** withheld for I3–I6 until `R-A-25` lands; no data objection
to I0, I1a, I1b, I1c, I2a.

## B.5 ITSO (`itso`) — verdict re-issued

**Verdict at `2df8299c…` / 3304, HEAD `5956875` (nothing under `spec/`, code or
`tests/` changed between `623152e` and it):** ADMITTED — `I0`, `I1a` (`IT-C1`,
`IT-C3`), `I1b` (`IT-C2`), `I1c`, `I2a` clause text (`IT-C4`–`IT-C8`), `I3` with
conditions (`IT-C5`–`IT-C8`, gated at its commit). **WITHHELD** — `I2b`, `I4`,
`I5`, `I6` and every blob not named in that row.

**New and re-stated clauses**

| ID | Wording (abridged) | Check |
| --- | --- | --- |
| `IT-N7` | A listener SHALL refuse to start unless the state directory is `0700` and the file `0600`, verified after any `chmod`, and SHALL fail closed. | start at `0777` → non-zero, no socket |
| `IT-N8` | The world-readable store SHALL be disclosed before any listener is proposed, with the acceptance recorded nominally, time-bounded, with a host-fact reopen trigger. | the task note's Security section quotes it |
| `IT-N9` | A decision or answer log SHALL NOT be written outside `.acp-orchestrator/`; the durable shareable record is a redacted task note. | `git ls-files 'docs/*.spec'` → 0 |
| `IT-N10` | An answer SHALL NOT be accepted from any process but the single writer; no route mints, extends, lists or consumes a token; no spool carries an answer. | `grep -c 'do_POST\|consume_token' orchweb/` → 0 |
| `IT-N11` | A reader SHALL resolve one path at startup, refuse a symlink or an escaping path, and verify a schema fingerprint before rendering. | a substituted file refused before render |
| `IT-N12` | A new surface SHALL mask through the implementation bound to `§16.8 R-A-03` and SHALL NOT add a fourth. | `grep -rn 'REDACTED = ' orchweb/` → 0 |
| `IT-N13` | No I3 commit SHALL be approved while an advisory naming an installed version is unresolved or unevidenced. | the note's advisory table |

**Disclosures:** the store holds 8 `runs.request` texts (largest 204 317 bytes)
and 16 `agents.command` lines, all unmasked; the mount answers `0777` for
everything, so the `chmod` in `state.py:65-75` is inert and the clause's only
reachable outcome here is a refusal; the answer route is withheld pending a
transport that terminates inside the writer; `CVE-2026-12890` could not be
evidenced this session, and `CVE-2026-145817` (setuptools ≤ 84.2.1) is in range
but demonstrably unexploitable here.

## B.6 Developer (`developer`)

**Findings**

| ID | Sev | Finding |
| --- | --- | --- |
| `DV5-01` | BLOCKING | `I0` as scoped owns no file, and `I1b` owned the task note the gate record needs; one file, two increments. |
| `DV5-02` | BLOCKING | The mode gate cannot sit in I3's write path: it would refuse on this host. It binds the process that opens a listener. |
| `DV5-03` | BLOCKING | `I6` is unbuildable: the only answer readers are three `input(` calls, and under `--no-stdin` the run exits 1 before an answer could arrive. |
| `DV5-05` | BLOCKING | A scan over a new root is vacuous: `modules_importing(<missing root>, …)` → `set()`, so an equality assert passes. Prove it by a planted violation and a floor. |
| `DV5-06` | BLOCKING | `V15` is falsified the day a listener lands; `V10`/`V12` forbid the shape; nothing reddens because the scan covers two roots. |
| `DV5-07` | material | `drop_run`'s delete list plus `PRAGMA foreign_keys = ON` makes a new referencing table break `drop` — with nothing reddening today. |
| `DV5-09` | advisory | `hub` already means a Data Vault hub (`acpgen/model.py:53`); the module is `orchweb/api.py`, the route prefix a request artefact. |
| `DV5-11` | advisory | Previews must use a temporary root: `create`, `Store.__init__` and `status` (which recovers by default) all write. |

**I3 split and preview.** `state.py` gains the DDL, the explicit delete and two
functions; `views.questions_text` becomes the one renderer the console calls;
one subparser; `backends.outcome_questions` gains one optional key. Smallest
runnable preview: a temporary root, a seeded run, `PY -m orchestration questions
RUN` → three `N) ` rows and one ` (recommended)`.

**Command form.** 22 test modules match the `support` import pattern; 17 fail
alone as `tests.<module>` from the root. The batch result is order-dependent:
`tests.test_static_scans` alone fails, and passes when an earlier module put
`tests/` on `sys.path`. Every acceptance command must name its working directory.

**Verdict:** approved for scheduling — I1c, I2a, I3a; approved with conditions —
I0, I1a, I1b, I2b, I4, I5, I7; **not implementable this cycle — I6.**

## B.7 Tester (`tester`)

**No implementation commit exists to verify**, and the section says so.

| ID | Sev | Finding |
| --- | --- | --- |
| `TS-R-01` | BLOCKING | Rows said "at base" without a SHA; the base moved four times during the step. Every row MUST name SHA, cwd and interpreter. |
| `TS-R-02` | BLOCKING | Sixteen rows stated commands that fail or mislead as written; every command SHALL name its working directory, and a batch result SHALL NOT be evidence for a member module. |
| `TS-R-03` | BLOCKING | The green is stolen: `tests.test_static_scans` alone errors, and passes when a preceding module repairs `sys.path`. Capture the unpiped exit code per module. |
| `TS-R-04` | BLOCKING | Nine rows were green at base and prove nothing (AC-01, AC-02, AC-05's heading count, AC-09, AC-11, AC-18, AC-19, AC-24); each needs a paired red at a named SHA or a `regression lock` label. |
| `TS-R-05` | BLOCKING | AC-20 tested only the pragma-on world; the pragma-off case silently orphans. |
| `TS-R-06` | BLOCKING | AC-21 fused a permanent host failure with a runnable guard; the mode outcome is a **permanent red**, not a blocked host fix. |
| `TS-R-07` | BLOCKING | AC-03 could not fail — its parenthetical admitted the opposite state. |
| `TS-R-08` | BLOCKING | Every new root's scan is vacuous unless it asserts a named inventory and reddens on a planted violation. |

**Two-SHA evidence re-measured:** AC-01 `0` at `bf2a923`, `623152e`, `5956875`,
`5ef03cf`; AC-18 exit `1`; AC-19 exit `2`; AC-24 exit `0`; AC-09 `1`; the
`drop_run` reproduction `IntegrityError` / orphan / clean.

**Verdict:** PLAN-REJECT for the table as written; **PLAN-ACCEPT for the staging
set on condition** — I0, I1a, I1b, I1c, I2a, I3a and the run-end increment — once
`TS-R-01`…`TS-R-08` are applied. Rejects I4/I5/I6 as unverifiable here and affirms
the withheld security verdict.

## B.8 Documentalist (`documentalist`)

**The task note** `docs/tasks/orchestrator-gui.md`, single writer
`documentalist`, ten sections: request/authority/ruling (citations by part and
heading) · user-visible changes · how to try it · mirrors' disposition and dead
links · changelog annotations quoted before and after · the re-pin record, four
lines per `spec/` write, twice · the OD follow-up report · the `BLK-*` list ·
decisions and bypassed findings · verification evidence, known limitations and
the ceiling on claims.

**Changelog.** One bullet, a single insert in the same `### Added` block after the
v4 bullet and before the `--no-stdin` bullet, anchored by content. A concurrent
edit is resolved by rebase, never by rewriting a sibling bullet. No new `## `
heading.

**Mirrors.** A banner alone leaves two truths (`DOC-19`): the notice goes with the
page's other banner lines, the `Derived from` line is re-pointed rather than left
asserting derivation from an absent file, the pasted authority paragraph is
removed, and the `--phase` block is added to the English file. Rule-determined:
the notice, its position, the re-point, the removal. Operator's: deletion (`OD-3`).

**`I7`** — Part A gains the ACP flow, the eleven profiles with the dimension each
gates, the console and the Part C pointer; owner: text by the documentalist,
written and re-pinned by the spec specialist; two blobs, `11.5` first; a second
gate pass and a second ITSO verdict.

**Version documentation:** none owed — no version is agreed, and writing one now
would name an unauthorised version and perturb a release document under
assertion. **Verdict:** withhold documentation approval until its blocking items
close; `DOC-22` (a stale verdict line in `docs/releases/v2.3.0.md`) does not block.

## B.9 Product Designer (`product_designer`)

**Design impact: MATERIAL in six of eleven increments** — `I1c`, `I2a`, `I2b`,
`I3a`, `I3b`, `I4`; **none** in `I0`, `I1a`, `I1b`, `I5`, `I7`, each with its
reason recorded.

| ID | Sev | Finding |
| --- | --- | --- |
| `PD-R-01` | BLOCKING | The register's terminal form is unspecified, and the shipped one overflows: three choices render **219 columns** against an 80-column budget. |
| `PD-R-02` | BLOCKING | `(recommended)` has **no producer** (`grep -rc recommended orchestration/*.py` → 0); v4's "matching `__main__.py:314`" is refuted — `:314` is the marker-free header. |
| `PD-R-03` | BLOCKING | The two surfaces cannot share a commit: different dependencies, per-marker planted baselines, and an as-built page cannot precede the bytes it records. |
| `PD-R-04` | BLOCKING | No lawful `Derived from:` locator exists for a web page before `I2b`: four headings are duplicated and the unique one governs a different surface. |
| `PD-R-05` | BLOCKING | The page SHALL serve no script, form, input, button, `http-equiv="refresh"`, `Refresh:`/timer header or live region, and SHALL carry one `Status as of` line and one reload link; the 1-second cadence is the terminal's and SHALL NOT be claimed for the page. |

**Exact terminal format** (header line unchanged at 80 columns; `Q{i}/{n}`
prefix; `  {j}) ` options; the marker as literal ASCII reserved before
truncation; mask → clip → truncate; plain ASCII only). **Registry:**
`5 → 6 → 7` markers and `7 → 8 → 9` as-built pages, one surface per commit.
**Answer route:** the page may read questions and must state, beside the options,
that answers go through the operator delegate in the primary thread.

**Verdict:** design gate **withheld** for `I3a`, `I3b`, `I4` until its clauses pin;
**passed** for `I1c`, the only design change this cycle may land.

## B.10 Cross-role corroborations and refutations

| Claim | Status |
| --- | --- |
| The store is populated and readable read-only | confirmed independently by `architect`, `dba_dwh_specialist`, `developer`, `itso`, `product_designer` |
| The `achat` reader refuses this store | confirmed by `architect`, `dba_dwh_specialist`, `tester` |
| The projection has a write path by default | confirmed by `architect`, `dba_dwh_specialist`, `developer`, `product_designer` |
| `I6` has no transport and no consumer | confirmed by `architect`, `itso`, `developer` |
| The French mirror is a superset | confirmed by `analyst`, `documentalist`, `product_designer` |
| `developer`: 7 unique `R-OG` IDs | **refuted** — 41 unique full IDs; its pattern matched only the section prefix |
| `documentalist`: previous pin `5364a72a…`/3251 | **refuted** — `ce646b64…`/3298 (`e24f168`); the gate said so first |
| `tester`: 22 modules fail from the root | **corrected** — 22 match the import pattern, 17 fail alone |
| `architect`: `V15` is already false in the tree | **corrected** — the scan covers package roots; the sentence becomes false only when a second package imports the network stack |
| `spec_specialist`: dead path at `:1135` | **narrowed** — true at `5956875`, resolved at `5ef03cf` |

## B.11 OD follow-up report — determine before the next run

Compiled for the `spec_specialist` once the operator answers the plan's §3.2.
Three decisions carry **no** `recommended` option, because marking one would
answer the question in the act of posing it (`agents/operator_delegate.md`).

| OD | Question | Resolution so far | Determining rule or role | Clauses touched |
| --- | --- | --- | --- | --- |
| `OD-1` | Authorise the single write that opens a read-only local surface (Part A `§2` + `§4`, Part B `V10`/`V12`/`V15`) | **Awaiting the operator** | scope change; `ARC-01`, `SS-03` | Part A `§2`, `§4`; Part B `V10`, `V12`, `V15` |
| `OD-2` | Accept the loopback-listener residual, nominally and time-bounded, and fix or accept the `0777` host modes | **Awaiting the operator** — the ITSO cannot accept it | `IT-N7`, `IT-N8` | the mask, bind and startup clauses |
| `OD-3` | Keep the two repaired mirrors or delete them | **Awaiting the operator** — the repair is auto | `DOC-19`, `DOC-07` | `spec/orchestrator_gui.*.md` |
| — | Provider, Ollama and "Olloma" pages | **auto — deferred by rule**, refusing clause and owner named | rule 4; `PD-R-09`, `SEC-03` | none today |
| — | Version | **auto — none claimed** | `AGENTS.md` "Task branches and releases" step 4 | none |

Resolved without the operator, recorded as `auto` with the determining rule in the
plan §3.1: the carrier, the local process, the `orchweb/` placement, the route
surface (read-only, no mutating route this cycle), the refresh policy, the
reader's contract, mask-before-render, the explicit-delete rule for new tables,
the `(recommended)` presentation, one surface per design commit, `--no-stdin`'s
home, the two-blob order, the mirror repair, and the withdrawn component's
non-resurrection.
