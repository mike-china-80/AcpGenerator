# Specialist contributions — orchestrator GUI re-entry (plan step, revision v3)

These are the read-only contributions collected during the plan step, in the form
the task note [`docs/tasks/orchestrator-gui.md`](../tasks/orchestrator-gui.md)
will summarise after approval. Base `bbb494c`, branch `task/acpgen-v2.3.0`,
authority pin `2df8299c…` / 3304 lines. Every figure carries the file, line or
command that produced it. Nothing under the repository was written by a
consulted role.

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
