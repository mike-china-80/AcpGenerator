# Specialist contributions — plan step, run `174c396c2829` (re-base at `61122b2`)

Contributions collected **read-only** on branch `task/orchestrator-gui` at `61122b2`, in three waves: wave 1 `team_lead`, `analyst`, `spec_specialist`, `architect`, `itso`; wave 2 `dba_dwh_specialist`, `developer`, `product_designer`; wave 3 `tester`, `documentalist`. Each seat read `AGENTS.md` and its own `agents/<id>.md` first, and was scoped to the **delta** the re-base creates, not to a re-derivation of [`orchestrator-gui-v2-plan.md`](orchestrator-gui-v2-plan.md) and its [review](orchestrator-gui-v2-plan-review.md).

This file is the input for `docs/tasks/orchestrator-gui.md` after approval: the plan ([`orchestrator-gui-v3-plan.md`](orchestrator-gui-v3-plan.md)) compiles it; the task note cites it. Finding ids are stable and are quoted by the plan and by the run decisions carrier.

| Id prefix | Seat | Findings |
| --- | --- | --- |
| `OG3-TL-` | `team_lead` | 12 |
| `OG3-AN-` | `analyst` | 9 |
| `OG3-SS-` | `spec_specialist` | 10 |
| `OG3-AR-` | `architect` | 12 |
| `OG3-ITSO-` | `itso` | 12 |
| `OG3-DBA-` | `dba_dwh_specialist` | 10 |
| `OG3-DEV-` | `developer` | 11 |
| `OG3-PD-` | `product_designer` | 13 |
| `OG3-TS-` | `tester` | 11 |
| `OG3-DOC-` | `documentalist` | 8 |

---

## 1. Project Lead — `team_lead`

Routing and governance. No nested delegation is available to `team_lead` in this client, so the primary thread dispatched its assignments.

- **`OG3-TL-01`** The request text **did move**: `09a9e73` rewrote four links to `../old_spec/…`, so `spec/orchestrator_gui.spec` is `2f38e053…` at HEAD and not `28ab347f…`. *Rule:* **rule 11 is engaged** — a file under `spec/` changed since the plan phase last ran, so this plan phase SHALL begin with a `spec_specialist` pass, and every artefact SHALL name the blob it was cut from. *Check:* `git show 32c2258:spec/orchestrator_gui.spec | sha256sum` ≠ `sha256sum spec/orchestrator_gui.spec`.
- **`OG3-TL-02`** Both committed records cite a dead authority triple (`spec/…`, `cd3ce4c4…`, 3745, pin `7e9d2a2`). *Rule:* the plan SHALL supersede it **by measurement**, with one reconciliation table. *Check:* `grep -c 'cd3ce4c4\|3745\|7e9d2a2'` → 0 in the new artefacts; `6a43e5a8` and `09a9e73` each ≥ 1.
- **`OG3-TL-03`** `RS-08` is closed as an **event**, not as a reservation: the sweep landed as `09a9e73`. *Rule:* a reservation SHALL be keyed by commit SHA, never by stash index; the plan SHALL NOT apply, pop or drop either stash. *Check:* `git stash list` naming a SHA; `git diff stash@{1} -- spec/ old_spec/` empty, recorded.
- **`OG3-TL-04`** Rule 10's carrier does not exist yet. *Rule:* the carrier is `docs/tasks/run-174c396c2829-decisions.md` plus the closure note; `P-OG2-05`'s "request text + closure note" list is stale. *Check:* the file exists and `grep -c '^| RS-'` ≥ the reservation count, each row naming an owner and a reopen condition.
- **`OG3-TL-05`** The container-out answer re-bases the whole limb set. *Rule:* each deferred row SHALL cite `docs/tasks/orchestrator-gui-decisions.md` item 1 and SHALL NOT claim a security acceptance was given. *Check:* no row claims `4.1`/`4.4` delivered.
- **`OG3-TL-06`** The interpreter is lifted, so `RS-09` closes — only if re-measured with the **six-field** protocol at `61122b2`. *Check:* the contribution carries interpreter, cwd, commit, collected set, skip **set** and exit status; a bare count is a finding.
- **`OG3-TL-07`** With UI *and* service on the host, `R-OG-8.6`'s single `AF_UNIX` channel has nothing to cross. *Rule:* the `architect` SHALL rule whether it stays declared-and-unexercised or the host pair uses loopback plus the console-minted token. Resolved in this plan as `D-03` + `D-05` on the architect's ruling.
- **`OG3-TL-08`** No OD is open, so no `operator_delegate` seat: the three returned items are answered and `OD-1`…`OD-15` stand. *Check:* the plan carries the marker once with zero unanswered rows.
- **`OG3-TL-09`** Nothing blocks, but nothing is claimed green. A plan under rule 10 **may** carry an open finding, and **may not** commit a secret, sign a security acceptance on the operator's behalf, lower an operator decision, claim a gate green, or write under `spec/` outside `T1`/`T2`/`T3`.
- **`OG3-TL-10`** Gate row per spec write: `T1`, `T2a`, `T2b`, `T3` each followed by a row naming that commit's blob hash; a later correction re-opens the gate; no code commit's diff touches `spec/`.
- **`OG3-TL-11`** Numbering confirmed free: Part A ends at §21, `R-A-41` is the highest id, `bc5dcca` minted none.
- **`OG3-TL-12`** Artefacts of this step: new files, with the committed `v2-*` records left as history. Adopted as `v3` on the documentalist's naming (`D-24`).

**Waves proposed by the lead:** `W0` `spec_specialist` alone (rule 11), `W1` `{itso, architect, analyst}`, `W2` `{developer, dba_dwh_specialist, product_designer}`, `W3` `{tester, documentalist}`, `W4` closing pass. Followed, with the lead seated in wave 1.

---

## 2. Functional Analyst — `analyst`

- **`OG3-AN-01`** The order still runs smallest-first and the first runnable preview is **`W1b`**, with `W1a` as preview 0. *Rule:* the increment order SHALL NOT be resequenced, and no increment SHALL be placed ahead of `T1` while its `Covers` cell cites an id `T1` mints.
- **`OG3-AN-02`** Two items have no carrier: `4.6` and `8.2` appear only inside the tester's partition. *Rule:* every current item SHALL appear in exactly one `Covers` cell or in the out-of-cycle list. Fixed in the plan: `4.6` → `W1a` (reader half) and `W1b`; `8.2` → `W6`.
- **`OG3-AN-03`** Operator answer 1 reverses the reason for striking `4.2`. *Rule:* `4.2` SHALL keep its non-loopback refusal and its `ORCHESTRATOR_GUI_BIND` check, read as the host server's own refusal; `4.8`'s container bind literal is next-cycle.
- **`OG3-AN-04`** Answer 3 gives `4.7` its admissible limb: promote `DEGRADED` only, loopback only, off by default, exactly one `WARNING`, never lifting `UNMEASURED`.
- **`OG3-AN-05`** The citation base moved, no clause moved. *Rule:* a record SHALL cite the blob measured at the commit it names, and a link-only re-point SHALL be recorded as such. *Check:* `git show 09a9e73 -- spec/orchestrator_gui.spec | grep -c '^[+-]R-OG'` → 0.
- **`OG3-AN-06`** `T1`'s per-heading predicate is red for `13.1`–`13.4`, which sit under the combined heading `## 12. AI providers (R-OG-12) and local model (R-OG-13)`. Discharge at `T1` by accepting the combined heading as resolving, or split it.
- **`OG3-AN-07`** `RS-08`'s reopen test is literally unmet while `git stash list` still shows the sweep. *Rule:* re-word it as an event; record both entries verbatim; never pop.
- **`OG3-AN-08`** Folds available without changing an id: `W4→W2`, `W5→W3`, `W9→W8`. Forbidden: `W1a+W1b`, `W2+W3`, `W6+W7`, `T1+T2`, and `W10`/`T3` into any increment.
- **`OG3-AN-09`** The lift is **host-scoped**. *Rule:* every count SHALL name its interpreter, and a WSL measurement (`3.11.16`, `3.14.4`) SHALL be refused as evidence.

**Acceptance checks written for a person:** `W1a` — seeded root, reader matches `achat runs list`, `query_only` 1, store byte-identical, refusal with one `Error: ` line and no listener; opt-in gives one `WARNING`. `W1b` — open the printed URL, see the runs with their phase equal to `achat status <id>` line 1, no request leaves `127.0.0.1`, `POST` → `405`. Known limits stated for both.

---

## 3. Spec Specialist — `spec_specialist`

- **`OG3-SS-01`** Every gate row, pin pair and act header SHALL name `2f38e053…`/268, not `28ab347f…`.
- **`OG3-SS-02`** `T2`/`T3` SHALL name `old_spec/acpgen_and_monitor.spec`; no act may name `spec/acpgen_and_monitor.spec` as a live path; `AUTHORITY_SPEC_PATH` and `DECLARED_HEADINGS` need no path edit (both derived).
- **`OG3-SS-03`** New `T2` locus: Part B §20.1 `V4` states the constant's value as `spec/acpgen_and_monitor.spec`, which the code no longer carries. *Rule:* a normative clause SHALL NOT name a value the code does not carry.
- **`OG3-SS-04`** New `T2` locus: 22 live `spec/…` citations inside the authority are dead (24 lines), five of them executable `*Check:*` text, one a broken markdown link, four Quickstart commands; **two are historical (`git show fed055d:spec/…`) and MUST NOT be rewritten**.
- **`OG3-SS-05`** `T2a`'s write moves three hard-coded registers in `tests/test_spec_truthup.py` in the same landing: the §13 rows, `S1-01…S1-29`, the landed id set, the keyword count and `AMENDED_BLOCKS`. A `v1.18` **governance** row keeps the derived component version at `1.17.0`; a capability row would force `1.18.0` and a code edit. `R-A-05`'s check becomes `→ 12`.
- **`OG3-SS-06`** `test_static_scans.py` SHALL NOT be edited at `T2b`: its subject does not exist yet, and the enumerated three-path allowlist lands with the first importing module (`W1b`).
- **`OG3-SS-07`** The move narrowed two predicates: `test_web_ownership.SPEC_DIR` is now `spec/` (one file), so an unnamed component spec in `old_spec/` no longer reddens. *Rule:* `T2`'s gate record SHALL state both universes, and the ownership predicate SHALL cover the three component specs.
- **`OG3-SS-08`** `T1`'s predicate needs three corrections: "exactly one RFC 2119 keyword per item" is **false** (nine items carry two or three; 61 occurrences against 49 items); the citation is **Part B §20.1 `V1`**, not Part A §20; and `6.4` needs a `dev`/`prod` limb because `R-A-20` now re-runs a decided step in `dev`.
- **`OG3-SS-09`** `T2` remains the first act in `dev`; rule 10 does not reach rule 11. The dev rule is cited as **§21's preamble + `S1-29`**, not `R-A-33` (which is the monitoring pointer). *Prudent reading:* rule 11's "under `spec/`" and `R-A-30` read as *the spec set* (`spec/` ∪ `old_spec/`).
- **`OG3-SS-10`** A verdict binds a blob: `T1`'s blob, `T2a`'s blob and each `T3` blob each need a gate row; the security verdict is re-issued at each new authority blob and, in `dev`, recorded as a reservation.

**`T1` predicate (reproducible):** `63` items, `63` `*Check:*`, duplicate-id output empty, struck ids `0`, `^## 14./15./16.` one each, `Part A §20 V1` → 0 and `Part B §20.1 V1` → 1, one check per item, section numbers resolving, mirrors re-bannered, `test_web_ownership` green.

---

## 4. Architect — `architect`

- **`OG3-AR-01`** The web tier **SHALL** keep two roles on one host — a read process that opens the store read-only, and a write service that is the only writable opener. A single-process variant **SHALL NOT** be introduced.
- **`OG3-AR-02`** The channel **SHALL** stay one `AF_UNIX` socket at a single declared path, never TCP; only the container limbs are deferred.
- **`OG3-AR-03`** The capability token **SHALL** be kept, held inside the console state root, compared with `hmac.compare_digest`, never rendered; custody is **containment**, not mode — no route and no asset may read any path under the state root.
- **`OG3-AR-04`** Read routes **SHALL** carry no token and serve redacted data only; the loopback read is UID-agnostic and is named debt.
- **`OG3-AR-05`** `4.8`'s container limb and `4.10`'s no-secret-in-container limb are **void, not waived**; limb 2 binds on the host: one literal `127.0.0.1`, no address from the environment, a requested non-loopback address refused with one `Error: ` line and exit 1. Keeping an observable refusal matters: it is what keeps `4.2`/`9.2` executable today.
- **`OG3-AR-06`** The `web` verb **SHALL** import its package inside the handler and **SHALL** be built through `commands.add_parser` so the pinned formatter is inherited; no module-level import of `orchestration.web` (the static scan would not catch a relative import).
- **`OG3-AR-07`** The reader **SHALL** expose **nine** names — `close, current, directory, history, list_runs, questions, run, steps` plus `transcript_path` — because `views.transcript_text`/`follow_transcript` read `store.directory`; `views`' public signatures SHALL NOT change.
- **`OG3-AR-08`** The MCP mirror **SHALL** be the enumerated four slugs; `TOOLS − MUTATING` **SHALL NOT** be the predicate, because `orchestration_agents_detect` is outside `MUTATING` and writes the registry.
- **`OG3-AR-09`** Every route **SHALL** be a row of one table object; no handler dispatchable outside it; one route, one runtime provider.
- **`OG3-AR-10`** No module outside `{web/server.py, web/client.py, bridge.py}` **SHALL** import any name of the network family, **`urllib` included**.
- **`OG3-AR-11`** Part A §4 gains **eight** `.py` paths (23 files) and the assets by one sentence; **no `Dockerfile`**; `pins.py` is a leaf landing at `T2b`; one authority literal remains in `orchestration/`.
- **`OG3-AR-12`** `8.1` **SHALL** enumerate four contracted actions and mark Ollama control **state-only** this cycle: three are delivered, the fourth has a blocked limb.

**Frozen for later increments:** the nine reader names; the route-table shape; the bridge envelope; the header set and CSP literal; `views.*` signatures; `pins.py`'s contents; one token, one spend, one audit row.

---

## 5. ITSO — `itso`

- **`OG3-ITSO-01`** The interpreter limb of `RS-09` is **paid**: `3.14.10` is out of range for both identifiers, which also lifts the already-shipped `acpgen/gui.py`. *Check:* the in-range table carries a CPython row reading out of range.
- **`OG3-ITSO-02`** It does **not** empty the in-range set: `sqlite3` 3.50.4 (6.8 Medium), `setuptools` 84.2.1 (5.7 Medium), `pip` 26.2.1 (7.8 High, disputed, no fix). *Rule:* one in-range row per identifier with component, installed version, severity and disposition each; a Medium SHALL NOT be landed on unreachability alone without a re-measured non-exploitability row; the pip High needs the operator's six-field acceptance because no upgrade lifts it.
- **`OG3-ITSO-03`** `R-A-36`'s fail-closed default is live and `R-A-34`'s carrier pointer is wrong: `docs/tasks/acpgen-v2.3.0-closure.md §12` carries `SE-1`/`SE-2`, not the consultation rows. *Rule:* `T2` SHALL correct the pointer, and the landing that writes a security record SHALL write the table with it.
- **`OG3-ITSO-04`** The verdict is **void at the new blob**: `bc5dcca` rewrote `R-A-20`'s refusal limb and added `S1-29`; `09a9e73` moved the file. The standing verdict at `6a43e5a8…`/3753 reads `WITHHELD`, and it will read `WITHHELD` after each spec write.
- **`OG3-ITSO-05`** With §21 a `prod` gate, the landing set is `T1`, `T2a`, `T2b`, `W1a`…`W8`, `T3` **plus one written reservation record**, which does not exist today. No artefact SHALL describe the security gate as green.
- **`OG3-ITSO-06`** `SE-2`'s earlier-event trigger was disarmed by the path move: its expiry names "the first write under the authority file `spec/acpgen_and_monitor.spec`", which no longer exists. *Rule:* re-anchor the carrier's path limb; this is a correction of a quote, not a re-scope.
- **`OG3-ITSO-07`** The opt-in the operator kept is executable only as: literal `1` and nothing else; `DEGRADED` only; refuse before bind so a refusal opens no listener; bind unchanged; exactly one `^WARNING: ` line on stderr per process; refuse inside a containerised namespace; waive neither the `0600`-at-write refusal nor any served write nor redaction.
- **`OG3-ITSO-08`** The opt-in is **unbuilt** (`0` occurrences in code) and SHALL NOT appear before `T1` pins `4.7`. A security exception in code with no normative text is the defect the ordering prevents.
- **`OG3-ITSO-09`** A `http.server` handler has no connection timeout, no header cap and parses bodies by default. *Rule:* per-connection timeout, capped request line and headers, one request per connection, no `do_*` reading a body, no version disclosure, generic refusal without a traceback.
- **`OG3-ITSO-10`** The capability token on a mode-blind mount: `0600` is unverified, so compensating controls are mandatory — single-purpose, action- and run-bound, single-use, expiring, service-held, `compare_digest`, spent inside the audit transaction, never rendered or logged.
- **`OG3-ITSO-11`** The rulings confirmed at this blob: zero key characters; no served token minting; no served write under `spec/` or `agents/`; one masker (`SECRET_KEYS` 9, `SECRET_SHAPES` 8, fail-closed on an unreadable authority); the header set with `Host` **and** `Origin` on every request; the CSP literal byte-compared; the one-transaction spend.
- **`OG3-ITSO-12`** Never committed, with three testable layers: the store is `0777`, so **mode is not a control**. Write-side: no route accepts a key. Persistence-side: the only writer masks before the row exists. Commit-side: a tracked-file scan for the eight masked shapes and nine secret names, plus `git check-ignore` on the store and the custody path.

**Reservations required before the first landing:** `OG3-R-1` SQLite Medium in range · `OG3-R-2` pip High, no fix · `OG3-R-3` six-source record absent for the landed blob · `OG3-R-4` reservations carrier missing · `OG3-R-5` WSL interpreters · `OG3-R-6` `0600` unevidenced on `0777` · `OG3-R-7` container half deferred · `OG3-R-8` both stash entries never restored · `OG3-R-9` `SE-2` trigger unmeasurable. Compiled into plan §8 and the run decisions carrier.

---

## 6. Database and Data Warehouse Specialist — `dba_dwh_specialist`

- **`OG3-DBA-01`** Store re-measured: 983 040 B, `journal_mode=delete`, `integrity_check=ok`, `foreign_key_check=[]`, `application_id=0x41434F52`, `total_changes=0` after a full crawl. *Rule:* the reader **MUST** verify `application_id` before serving and **MUST NOT** serve a store whose identity differs.
- **`OG3-DBA-02`** What changed: `questions 6→9`, options `19→27`, transcripts `63→66` and `105 MB→114.9 MB`. Two corrections of the earlier text: files measure `0666` (not `0777`), and read cost is **0.24 ms** (the 6.02 ms figure is withdrawn as load-contaminated).
- **`OG3-DBA-03`** The nine names with their SQL and connection discipline: one connection per request, `mode=ro`, `query_only`, `busy_timeout` 250 ms, identity check, rows materialised, `close()` in `finally`; URI escaping written by hand, never `urllib`. *Rule:* the reader **MUST** call `views.status_lines(..., recover=False)`, because `recover=True` creates and locks a `.lock` file on a read path.
- **`OG3-DBA-04`** A reader **MUST NEVER** set `journal_mode=wal`, recover, open `rw`/`rwc`/`immutable`, `executescript`, take a lock file, or treat `PRAGMA foreign_keys` as a safety argument; deletion and rotation are out of its reach.
- **`OG3-DBA-05`** The gate corpus is **nine** fixtures `F1`…`F9` (four on real filesystem state, five on a planted `os.stat_result` corpus). `ENFORCED` is **unreachable on `nt`**, so the opt-in is the delivery host's **standing mode**, not an exception.
- **`OG3-DBA-06`** Rotation, on this store: the default `max_bytes` is a **no-op** (0 of 66 files exceed it), so a check must pass an explicit value; the delivered function has **no refusal** — it skips by `path.stem`, which is over-broad because `14.jsonl` exists in two run directories; the `409`-while-unpaused is new service work, keyed on `run_id`.
- **`OG3-DBA-07`** Nineteen run directories against three `runs` rows: ~90 % of the 114.9 MB is unreferenced. *Rule:* no route MAY delete, prune or move a transcript; deletion is a separate authorised act.
- **`OG3-DBA-08`** **No migration owed**; the separate opener stands because `Store.__init__` runs DDL and two migrations on every open.
- **`OG3-DBA-09`** `tests/support/seed.py` seeds the **`achat`** store, not `orchestration.state`; orchestration fixtures **MUST** seed through a new `tests/support/seed_orchestration.py` driving the product writer.
- **`OG3-DBA-10`** No DWH, Oracle or `acpgen` coupling in this cycle's file set (measured); the only process edge is `W7`'s launch of the `acpgen` executable, which owns its own connection.

**No DWH impact:** no RDV/Hub/Link/Satellite design, no ODT deployment, no warehouse object, no credential, no Oracle connection.

---

## 7. Developer — `developer`

- **`OG3-DEV-01`** The eight modules are the right eight and no ninth; `views_json.py` owns the route table and JSON, `server.py` owns transport and dispatch, so neither becomes a second home for projection logic.
- **`OG3-DEV-02`** `orchestration/views.py` is a missing single writer: it gains one extraction (`run_state(run, steps)`), and no web call may pass `recover=True`.
- **`OG3-DEV-03`** The bind refusal is the only live environment read: `HOST_ADDRESS` a module literal; `ORCHESTRATOR_GUI_BIND` read **once, before bind, only to refuse**, never echoed, never bound.
- **`OG3-DEV-04`** The `web` action **must return before** `Store(` at `__main__.py:559`, or every start writes DDL while `grep -c 'Store(' orchestration/web` stays green.
- **`OG3-DEV-05`** The scan allowlist is the three named paths and `urllib` counts; `SIGNAL_MODULES` stays `{orchestration/control.py}`, so shutdown is `shutdown()`/`KeyboardInterrupt`, never `signal`.
- **`OG3-DEV-06`** `pins.py` SHALL hold only the measured pins and `measure(path)`/`verdict(path)`; the `AUTHORITY_SPEC_PATH` literal stays in `delivery.py` because `V4` names that home and is in `T2`'s *MUST NOT change* set; served modules import neither.
- **`OG3-DEV-07`** The mirror is four literal slugs; `read_tool(store, name, arguments)` so the web layer passes the reader and `_call_tool` keeps its `Store`.
- **`OG3-DEV-08`** §22's heading must not start with a declared prefix (the bare `Guardrails` prefix is declared), or it reddens at `T2b` as a stray.
- **`OG3-DEV-09`** No component-version bump at `T2a`: the header cell, the §16.12 literal and `orchestration/__init__.py:3` must agree.
- **`OG3-DEV-10`** Test additions: `T2b` `test_orchestration_module_manifest.py`; `W1a` `test_web_store_gate.py`, `test_web_reader.py`; `W1b` `test_web_server.py`; `W2` `test_web_transcript_mirror.py`; plus `test_spec_blob_pin.py`, `test_static_scans.py` and `test_spec_truthup.py` changes with their reasons.
- **`OG3-DEV-11`** Order sensitivity: `T1` before `T2a` means the component text cites a §22 that does not exist yet, so the citations must say so; `W1b` before `W1a` skips the gate; `W2` before `W1b` forces `read_tool` to open a `Store`; `W6` before `W2` leaves `503` untestable.

**Effort and stopping rule:** `T1` ~½ day, `T2a` ~1 day, `T2b` ~2 h, `W1a` ~1 day, `W1b` ~1 day. If the cycle had to stop after three landings it would stop on spec-only work with no preview, so the prudent cut is to **finish `W1a`+`W1b` as one unit** and return the rest to reservations.

---

## 8. Product Designer — `product_designer`

The design dimension **is** in scope: the task ships a user interface, a CLI interaction and a visual deliverable.

- **`OG3-PD-01`** The start banner is the only place the loopback deployment is announced: two plain-ASCII lines through the pinned 80-column formatter, naming the **bound** port, no `docker`/`container`/`image`/`mount`/`publish` wording.
- **`OG3-PD-02`** The deferred half is named exactly once, inside the `Not in this build` region, with `RS-01`; the word appears in no asset, no other page, no console line.
- **`OG3-PD-03`** The store banner has two states because `UNMEASURED` has no page: no banner when `ENFORCED`, one non-dismissible banner before the first data region when `DEGRADED`, exit 1 with one `Error: ` line when `UNMEASURED`; the page never repeats the ITSO's `WARNING`.
- **`OG3-PD-04`** The phase renders the console's own token over four values (`dev`, `prod`, `-`, `unknown`), with the `(<source>)` marker where the console prints it, and is non-editable; the `dev` consequence quotes rule 10 rather than paraphrasing it.
- **`OG3-PD-05`** The pin banner is one global, path-free line, wording exactly `pin: moved (re-pin required)`, quiet when clean; banner order is store, pin, deferral.
- **`OG3-PD-06`** Five page paths, **eight** served paths, two same-origin assets, no dead navigation, no inline style, no `on*` handler, no `eval`.
- **`OG3-PD-07`** One inline confirmation pattern, never a dialog: consequence sentence, Cancel first in DOM and first focus, `Escape` bound, nothing autofocused, safe defaults (rotate dry-run, phase `dev`, `--no-deliver`).
- **`OG3-PD-08`** A 1 s same-origin poll on the steps region with `aria-live="polite"` and a real pause button, `<noscript>` refresh, no `http-equiv`; **no** liveness claim before `W2` (the `W1b` shell carries none).
- **`OG3-PD-09`** Two CSP literals, never harmonised: the console's delivered literal byte-compared on every response class, `acpgen gui` keeping its own.
- **`OG3-PD-10`** The `gui-root.md` extension keeps one `as-built:` marker, mints no `surface:` marker, keeps one `Derived from:` locator, uses only the nineteen declared component names, adds no untraced fence, and carries eight named content items.
- **`OG3-PD-11`** Accessibility: the in-process set (structure, labels, headings, table scopes, focus order, `aria` state, no `autofocus`, no positive `tabindex`, ASCII at 80/120/200 columns) is asserted; contrast, 200 % text, reflow, focus visibility, target size and traversal stay `RS-04`; no conformance level is claimed.
- **`OG3-PD-12`** Three absence states, never merged — `not in this build`, `not running now`, `refused` — each naming what, why by clause id, and the inert command; never a disabled-only control; `W1a`/`W1b` carry one `this page is read-only in this build` line.
- **`OG3-PD-13`** Eleven checklist rows state what the console falsifies and must be re-identified to name both surfaces or the console alone; no row may state a surface count.

---

## 9. Tester — `tester`

- **`OG3-TS-01`** The partition at `2f38e053` is **32 / 4 / 1 / 3 / 9 = 49** and the re-base does not change it.
- **`OG3-TS-02`** No id changes class because the container left or the interpreter was lifted; the lift changes the admissibility of counts, not classes. At `T1`: **47 / 7 / 1 / 3 / 5 = 63**.
- **`OG3-TS-03`** The earlier `W2` name-set check was wrong: `TOOLS − MUTATING` is 7 and includes `agents_detect`, which writes the registry. The mirror is four slugs, the other three answering `404`.
- **`OG3-TS-04`** The `4.2` strike is reversed and the matrix must carry it; a refusal check without a positive control is trivially gamed by `sys.exit(1)`, so the guard is a paired control in one test.
- **`OG3-TS-05`** The opt-in has no implementation to test. *Rule:* refuse before binding when `UNMEASURED`, or `DEGRADED` without the literal `1`; with it, `DEGRADED` only, one `WARNING:` line, never lifting `UNMEASURED` or the `0600`-at-write refusal.
- **`OG3-TS-06`** Two new reader refusals: `application_id` verified before serving (`R19`), and `recover=False` so no `.lock` is created on a read path (the count of 28 is the instrument).
- **`OG3-TS-07`** Rotation checks must pass an explicit `max_bytes`; the `409` is new service work, not a regression; the over-broad by-stem skip is probed with two attempts sharing a stem.
- **`OG3-TS-08`** Fixtures seed through a new `tests/support/seed_orchestration.py`; no test issues raw SQL, defaults to `Path.cwd()`, or opens the live store read-write.
- **`OG3-TS-09`** The count protocol is **six** fields and a Windows-path worktree.
- **`OG3-TS-10`** What this host cannot measure, with the only permitted wording on the row: `BLK-WEB-RENDER`, `BLK-POSIX-MODE`, `BLK-SIGTERM` (measured: `os.kill` raises `WinError 5`), `BLK-IMAGE-PULL`, `BLK-EGRESS`. `13.2` re-measured as a host observation.
- **`OG3-TS-11`** `7.4`'s fixture subject moved: a perturbed-pin fixture must copy `old_spec/acpgen_and_monitor.spec`.

**The 22-row refusal matrix** `R1`…`R22` is reproduced in plan §10.2, with `R1`–`R4` and `R7` retargeted, `R18`–`R22` added, and the note that `R7`'s publication half drops to a reservation with the container.

**The most gameable check** is `W2`'s redaction assertion; the guard is a positive control inside the same response.

---

## 10. Documentalist — `documentalist`

- **`OG3-DOC-01`** The base was not the base the assignment named: HEAD measured `main`@`d01f3b0`, not `task/orchestrator-gui`@`61122b2` (identical tree). *Rule:* every record SHALL name **branch and commit** together, and a landing SHALL commit on a task branch.
- **`OG3-DOC-02`** The landed sweep re-pointed the documentation set **target-only** (74 files, 41 documentation carriers) with the link label left reading `spec/…`, which `docs/README.md` forbids ("never deleted, never silently re-pointed"). *Rule:* the retire-notice template is amended once, each live page takes one `> Correction notice:` line, and no page is re-pointed a second time.
- **`OG3-DOC-03`** `CHANGELOG.md` contradicts itself inside one `[Unreleased]` body: a notice labelling the *live* bullets non-current sits above them. *Rule:* amend the notice to state both facts (withdrawn `bf2a923`, restored `0337b35`), in the same commit as its guard, deleting no occurrence line and no marker.
- **`OG3-DOC-04`** The CHANGELOG guard is substring-blind: `"old_spec/acpgen_and_monitor.spec"` contains `"spec/acpgen_and_monitor.spec"`, so it cannot catch a dead citation. *Rule:* make the assertion path-bounded.
- **`OG3-DOC-05`** The task note's false sections and their corrections: §1 (spec absent → restored; authority pair; plan superseded), §2/§4 (mirror banner dead), §4 (a vacuous `git grep` count), §6 (four-write chain → five), §7 (OD rows), §8 (ten block codes under `spec/` → 0 there, 10 under `old_spec/`), §10 (`Ran 1566` → `1569`, guard 189 → 231, interpreter row), Annex A (the pair and the verdict, marked superseded, never deleted).
- **`OG3-DOC-06`** `docs/design/README.md`'s pin is stale and its `Derived from:` convention says `spec/…` while the mechanism reads `old_spec/`. *Rule:* re-measure at the commit that next touches it, recording commit, sha256, line count, whether the pair moved and that every locator resolves.
- **`OG3-DOC-07`** `docs/releases/v2.3.0.md` names a pair that no longer ships. *Rule:* one `> Correction notice:` line, body untouched.
- **`OG3-DOC-08`** A stash cited by index moved: `stash@{0}` is now an interrupted plan-review edit (`337f3c9`), the sweep is `stash@{1}` (`a13c4ac`, 77 files, 64 documentation carriers). *Rule:* cite a stash by SHA and subject; both are recorded as never popped by this run.

**Documents this cycle owes**, one writer each — the run decisions carrier (this step, skeleton), the CHANGELOG notice amendment and entry, the task-note revision, the design registration (same commit as the page, `product_designer`), the design pin re-measure, the OD follow-up report, the correction sweep, the end-of-run authority documentation (`T3`). No release document is due until a version cut.

**Naming:** `orchestrator-gui-v3-*`; the `v2-*` triple is the record of run `30ab5bcbe71e` and is not rewritten.

---

## 11. Availability

**No role was unavailable.** `operator_delegate` had no seat because no operator decision is open. Nested delegation (`agents/team_lead.md` fan-out) is not available to `team_lead` in this client, so the primary thread dispatched its assignments in three waves and collected every contribution above. No seat wrote a file, made a commit, touched a stash, wrote the store, opened an Oracle connection, or carried project data in an external request.
