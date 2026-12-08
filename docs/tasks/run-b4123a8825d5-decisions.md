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
`RD-61` and `RS-71`, so this file starts at **`RD-62`** and **`RS-72`**. Rows imported
from a specialist review keep the ids that review gave them (`DBA-01` … `DBA-12`), and
rows already in force keep their own (`RS-01`, `RS-02`, `RS-03`, `RS-04`, `RS-06`,
`RS-14`, `RS-64`, `RS-66`, `RS-68`).

What this file never authorises: committing a secret, signing a security acceptance on
the operator's behalf, lowering an operator decision, claiming a gate green, or writing
under `spec/` or `old_spec/` outside an authorised landing.

| Key | Value |
| --- | --- |
| Run | `b4123a8825d5`, phase `dev`, step `plan`; request: implement `spec/orchestrator_gui.md`, release `v2.4.0` |
| Phase | **`dev`** (recorded in `runs.phase`, provenance `runs.phase_source`) — rule 10 in force |
| Branch | `task/orchestrator-gui-v2.4.0`, started from `98cee4a`; per-step commits in §4 |
| Plan of record | [`docs/plans/run-b4123a8825d5-plan.md`](../plans/run-b4123a8825d5-plan.md). Older plans under `docs/plans/` are **not** followed (operator instruction) |
| Operator answers in force | [`docs/tasks/orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md) — binding, not edited by this file |
| Blobs | working spec `spec/orchestrator_gui.md` sha256 `efceb487681a5ad4843f65b39ffcb490fb8cbd16f1da269fda4be764889c49ea`, 626 lines; authority `old_spec/acpgen_and_monitor.spec` sha256 `1f72127240b1c2b6e16748ba5d87c04d43616049d9447b7687a7d8d0f94c5420`, 4572 lines. **Both unchanged this run**, so no re-pin pair and no gate row is owed (§5) |
| Baseline suite | project driver, `98cee4a`: `Ran 1660 tests`, `OK (skipped=11)`, 89.8 s |
| Clauses | 67 `R-OG-*` ids, 63 live + 4 withdrawn (`R-OG-5.5`, `5.6`, `7.3`, `10.3`) |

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
| `RS-66` | The header-totality classes asserted are `400`, `414`, `501`, `505`; the tier's own `431` already carries the five headers | `developer` | the next review that re-measures the status set |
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
| `RS-85` | The two clause corrections owed by `RD-63` (`R-OG-8.1`'s "or"; header totality) and the ITSO's normative wording for `R-OG-8.8`–`8.11`, `9.3`, `14.6`, `14.7` and the `R-OG-14.4` amendment are **recorded here verbatim and not pinned**: the security clause set is not written this run | `spec_specialist` | the next `spec/` write, which pins them and re-issues the ITSO review at the new content |

### 2.1 ITSO normative wording owed to the spec (kept verbatim for the next write)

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
- **`R-OG-14.4` (amendment).** The opener's public attribute set **SHALL** equal the ten
  names plus `close`, and its connection handle **SHALL** be private. (Measured today:
  fifteen public names, `db` and `close` included; as worded the check cannot pass.)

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

---

## 5. Gate rows

| Blob | Measured at `98cee4a` | This run | Verdict owed |
| --- | --- | --- | --- |
| `spec/orchestrator_gui.md` | sha256 `efceb487…c49ea`, 626 lines | **unchanged** (`RD-63`) | the gate was issued at the plan step; re-issue only if a later landing writes it |
| `old_spec/acpgen_and_monitor.spec` | sha256 `1f721272…5420`, 4572 lines, `pins.verdict()` = `pinned` | **unchanged** | no re-pin pair owed; the ITSO verdict stays `WITHHELD` (`RS-14`) |
