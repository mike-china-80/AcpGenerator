# Run `174c396c2829` — decisions and reservations (phase `dev`)

**Determine before next run**

This file is the carrier rule 10 admits (`agents/team_lead.md` rule 10, `AGENTS.md`, `agents/itso.md` §6, plan `P-OG2-05` corrected by `OG3-TL-04`). In a `dev` run nothing blocks: an open decision, a withheld verdict or an advisory — security included — is recorded here as a **reservation** with an owner and a reopen condition, and stops neither a step nor a landing. This file replaces the "request text + closure note" pair the previous record named, which no longer carries the rule.

Every `RD` and `RS` row is attributed to the **Project Lead** (rule 10 names the lead as the recorder); the `documentalist` edits presentation only (`OG4-DOC-06`, plan `D-46`).

What this file never authorises: committing a secret, signing a security acceptance on the operator's behalf, lowering an operator decision, claiming a gate green, or writing under `spec/`/`old_spec/` outside `T1`, `T2`, `T3`.

| Key | Value |
| --- | --- |
| Run | `174c396c2829`, kind `vibe`, request: implement `spec/orchestrator_gui.spec` (component v2.0), apply the operator answers, reuse the committed plan work, deliver fast in small increments |
| Phase | **`dev`** (recorded in `runs.phase`, provenance `runs.phase_source`) |
| Branch, commit | `task/orchestrator-gui`; the plan step wrote at `61122b2` and committed `53e9050`; this review commit is the row of §4 |
| Blobs | component `spec/orchestrator_gui.spec` `2f38e053c3b6ccc497aa1c5891f9262e70890e75333aa45938d9633256e4374c` / 268 lines; authority `old_spec/acpgen_and_monitor.spec` `6a43e5a892e7e6f39fcf720a70e43e24fe853c32161bdd51524a57d61aa70e0f` / 3753 lines, pin `09a9e73` |
| Blobs after the implement landing | component `cc62a748d25ac688eb621cd0be6ea9dd574fc6c652ca1416ca70cc80356dd18f` / 549 lines, 63 items and 63 `*Check:*` limbs; authority `47d2e0b888b9802a8f5ad92b5660b6b8bb23bb34443614c22ae08aced04df323` / 3964 lines, pinned at `2621e1b` (`T2a-1`) and re-pinned at `T2b-1` (`fbc9f0c`) |
| Plan of record | [`docs/plans/orchestrator-gui-v3-plan-review.md`](../plans/orchestrator-gui-v3-plan-review.md), which supersedes [`-v3-plan.md`](../plans/orchestrator-gui-v3-plan.md) wherever the two differ; contributions [`-v3-contributions.md`](../plans/orchestrator-gui-v3-contributions.md) |
| Operator answers in force | [`docs/tasks/orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md) — binding, not edited by this file |

---

## 1. Decisions this run takes itself (rule 10)

Each row is a choice taken because a `prod` gate would have stopped the step. Each names the reason, and the question the operator would have been asked.

| # | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| `RD-01` | The container half is **not built** this cycle: no `Dockerfile`, no compose, no healthcheck, no `docker stop` claim. Previews run the server on `127.0.0.1` on the host | operator answer 1 confirms it; the alternative costs a digest-pinned image and a scan record no host tool can produce here, and `CVE-2026-19553` no longer grounds it | "Confirm again that the image waits for the next cycle, or authorise the supply-chain work now?" |
| `RD-02` | `RS-09` is **closed as an event**: the interpreter lift is paid at CPython 3.14.10 (`sqlite3` 3.50.4), measured by the operator as `Ran 1569 OK (skipped=11)` and by this run as `Ran 231, OK` on the guard set | `R-A-36`'s first lift act is satisfied; re-measuring the same blob is the whole condition | "None — but the WSL interpreters (3.11.16, 3.14.4) are refused as evidence, and a future landing measured there reopens it." |
| `RD-03` | Residual in-range identifiers are **reserved, not accepted**: `sqlite3` 3.50.4 (6.8 Medium), `setuptools` 84.2.1 (5.7 Medium), `pip` 26.2.1 (7.8 High, disputed, no fix). No six-field acceptance is signed | the pip High has no upgrade path, so only the operator can sign it; a critical would have stopped the step even in `dev` and none is in range | "Accept the pip High at the landed blob in six fields with a UTC expiry, or withhold and keep the reservation?" |
| `RD-04` | The degraded-store opt-in is **implemented exactly** as the ITSO admitted it: literal `1` only, `DEGRADED` only, refuse before bind, one `WARNING` on stderr, never lifting `UNMEASURED` or the `0600`-at-write refusal | operator answer 3 keeps it; narrowing it to the admitted form is the prudent reversible reading | "None — but note `ENFORCED` is unreachable on this mount, so the opt-in is the host's standing mode, not an exception (`RD-05`)." |
| `RD-05` | `ENFORCED` is **not claimed** on this host: root `0777`, files `0666`, `chmod` inert, so the honest verdict is `DEGRADED` with the opt-in and every mode claim is withheld (`RS-02`) | measured; claiming `ENFORCED` would be a false security statement | "Provide a mode-honouring volume if you want `ENFORCED` evidence, or keep the degraded mode as the operating state." |
| `RD-06` | The ITSO verdict stays **`WITHHELD` at `6a43e5a8…`/3753** and is recorded as a reservation, not as a gate the step waits on | §21's preamble and `S1-29` make §21 a `prod` gate (`R-A-33` is the monitoring pointer and is **not** the dev rule); the blob moved after `bc5dcca`, so no earlier verdict carries over | "None this cycle — a `prod` promotion would need the verdict re-issued plus `R-A-34`'s six-source record." |
| `RD-07` | The specification acts come **before** the code: `T1` at the component text, `T2a`/`T2b` at the authority, `T3` after the increments | `AGENTS.md` "Pin findings into the requirements before review" and rule 11, which `09a9e73` re-engaged by writing under `spec/` | "None — landing code first is the alternative, and it is the defect this ordering prevents." |
| `RD-08` | Rule 11 and `R-A-30` are read as **the spec set** (`spec/` ∪ `old_spec/`) | the authority now lives outside `spec/`, so the literal wording would leave the gate without a trigger | "Say so if you want the literal wording changed in `AGENTS.md` instead of this reading." |
| `RD-09` | The two stash entries stay **in place and unpopped**, cited by SHA (`337f3c9`, `a13c4ac`) | a pop would conflict with work that already landed as `09a9e73`; dropping is destructive and needs the operator | "Authorise dropping `a13c4ac` (superseded by `09a9e73`) and `337f3c9` (superseded by `3f197b8`), or keep them?" |
| `RD-10` | `12.4`–`12.6`, `13.3`, `13.4` and Ollama's real stop/start stay **refused**, rendered as `not in this build` rows; `13.3`'s model list is refused too, because no model store exists in `orchestration.state` | egress and process spawns for the probes; the list itself has no source of record (`D-40`) | "Name the increment if you want the usage probes wired, and the egress they need." |
| `RD-11` | **Superseded by `RD-17`.** The previous reading kept the single authority-path literal in `delivery.py` | the review measured **two** literals (`orchestration/delivery.py:43`, `orchestration/transcripts.py:61`), so the premise ("one literal, in `delivery.py`") did not hold; Part B §20.1 `V4` pins the constant's **value**, not its home | — |
| `RD-12` | The plan artefacts are **new files** (`-v3-plan.md`, `-v3-contributions.md`, `-v3-plan-review.md`); the `v2-*` records stay as history | the previous run's record is a landed fact, not a draft to overwrite | "None." |
| `RD-13` | `T2` splits into **two pairs of commits**: `T2a-1`/`T2b-1` (the loci the first landing needs) before the code, `T2a-2`/`T2b-2` (the remaining loci) after it, each blob with its own gate row | halves the distance to the first runnable preview without striking a clause; reversible, and rule 11 is satisfied at every blob (`D-30`) | "None — say so if you prefer one authority write before any code." |
| `RD-14` | The cycle's minimum deliverable is **`L1` = `W1a` + `W1b`**: two commits, one landing, one owner, one preview, the seeder in its first commit; `W2`…`W10` and `T3` are returned as `RS-20` if the cycle stops early | the developer's own stopping rule and the operator's "as fast as possible, small increments"; the first runnable artefact is five landings from the plan commit, not two (`D-29`) | "None — but the first thing you can see arrives after the two spec acts, not before." |
| `RD-15` | The console serves **its own** CSP literal, pinned at `T1`, admitting `script-src 'self'`, `style-src 'self'`, `img-src 'self'` and `connect-src 'self'`; `acpgen gui`'s `default-src 'none'` is untouched | three seats measured that the only delivered literal is `default-src 'none'` (`acpgen/gui.py:85`), which blocks the console's own assets and poll while the check still reads green | "None — a security control that makes the page unrenderable is not a control." |
| `RD-16` | `Host` is mandatory and equal to the bound authority; `Origin`, when present, must be same-origin; an **absent** `Origin` is admissible on `GET`/`HEAD` and refused on every other method | the draft's "Origin on every request" contradicts `R-OG-8.5` ("state-changing routes SHALL require same-origin requests") and made `curl /` a `403`; the web tier reads exactly three environment names, each literal-`1` only (`D-32`) | "None." |
| `RD-17` | **One** authority-path literal, `pins.AUTHORITY_PATH`; `delivery.AUTHORITY_SPEC_PATH` aliases it and `transcripts.py:61`'s literal folds into it; no served module imports `delivery`. Supersedes `RD-11` | Part B §20.1 `V4` pins the value and is corrected at `T2a-2`; two literals under `orchestration/` are what `V4`'s "no second path literal" forbids (architect ruling, `D-33`) | "None — this supersedes the previous cycle's `OD-11` as well." |
| `RD-18` | The read path is read-only **including the MCP mirrors**: `orchestration/mcp.py:168,240` call `views.status_lines` without the flag, so a mirrored status of a `running` run takes a lock and writes; no `achat` verb is evidence for an orchestration item | measured: `views.status_lines(store, run_id, recover=True)` and `achat` reads `.achat-cli/state.sqlite3`, not `.acp-orchestrator/` (`D-35`, `D-36`) | "None." |
| `RD-19` | The 41-carrier correction sweep lands **after** `T3`, which is the last write of the spec set, and records its selector | the draft put the sweep after the last `spec/` write while `T3` still writes `old_spec/`, so `T3` would re-create citations the sweep had just corrected (`D-45`) | "None." |
| `RD-20` | The truthup's landed-id and `S1` registers move **with `T2a-1`**, not with the later pair | the twelve mints and `S1-30` redden those two literals at `T2a-1`'s own commit, and `T2b-1`'s predicate is six spec tests green with `skipped=0`; the move is two literals, reversible, and it records what landed (`D-49`) | "None — say so if you want the register to move only at `T2a-2`." |
| `RD-21` | The module-manifest guard for Part A §4's closed list lands with **`W1b`**, not with `T2b-1` | its subject is the whole 23-file list, which exists in the tree only once the page's modules are committed; landing it earlier would ship a check whose "declared but absent" limb could not be green at the commit it names. Recorded, not waived (`D-42`) | "None." |
| `RD-22` | The four withdrawn ids are **not renumbered**: `5.5`, `5.6`, `7.3` and `10.3` stay holes in their sections and appear as table rows | a renumber would move ids that `Covers` cells, plans and the CHANGELOG cite, and the spec's own stability rule outranks a cosmetic gap; the allocation table publishes the 18 mints per id (`D-39`) | "None." |
| `RD-23` | **This cycle stops after `L1`**: `W2`…`W10`, `T3` and `W11` return with `RS-20` and their acceptance checks unproven | the plan's own cut line: `L1` is the cycle's minimum deliverable and the operator asked for the fastest first increment (`D-29`, `RD-14`). The next run adopts or re-cuts the rest | "None — the remaining increments are additive and independently landable." |
| `RD-24` | The review **returns `L1` to implement**, in one commit on this branch: four blocking findings, `TS-4-01`, `TS-4-02`, `TS-4-03` and `ISO-4-02` (§6) | each is a defect implement can fix, each is single-commit, and `D-42` classifies a check that cannot fail as a defect rather than a bypass; waving them would leave the landing's own evidence rows false (§6, `TS-4-12`) | "None — say so if you would rather the wave-1 landing stand and the four close with `W2`." |
| `RD-25` | The review's own measurements are adopted as this step's record: eleven guard modules `Ran 232`, `OK`, exit 0, 40.517 s; the four landing modules `Ran 53`, `OK`; full suite `Ran 1624`, `OK (skipped=11)`, exit 0, 75.502 s; both `spec/` blobs reproduce | measured here and independently by the `tester` (41.250 s / 2.603 s / 75.674 s), so the record's counts, skip set and digests hold and only its wall-clock differs | "None." |
| `RD-26` | `R-A-51`'s "no `Server` banner" sentence is **kept** and the code is corrected, not the clause | the sentence was written by this landing's own `T2a-1`, so weakening it would be the landing marking its own authority text to fit its code; suppressing one banner is one override and reversible | "None." |
| `RD-27` | A store carrying a `state.sqlite3-journal` sidecar is **refused** by the reader once `TS-4-02` is fixed, rather than served | `R-OG-4.7`'s check asks the gate corpus to fail closed on a hot journal; the delivered tier serves one (measured, §6), so the two cannot both stand and the clause outranks the current code | "Say so if you would rather the clause be reworded to admit a read of a hot-journaled store." |

---

## 2. Reservations (owner · reopen condition)

`RS-01`…`RS-15` stand as written; `RS-16`…`RS-24` are added by the plan-review step, `RS-25` by the implement step and `RS-26`…`RS-31` by the review step. A reservation whose evidence this host cannot produce names exactly one blocked-word code (`D-44`).

| # | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-01` | Container half out of cycle (`4.1`, `4.2` publication, `4.4`, container limbs of `4.3`/`4.8`/`4.10`/`14.5`); the opt-in's "refused when containerised" limb is **dropped** with it (no predicate, no image) | `itso` + `developer` | next cycle's digest-pinned image with its scan record |
| `RS-02` | `0600`/`0700` unevidenced; mode is not a control on this mount. Code `BLK-POSIX-MODE` | `developer` + `itso` | a mode-honouring host, or any non-loopback publication |
| `RS-03` | `4.4`'s clean SIGTERM unobservable (`os.kill` raises `WinError 5`; `terminate()` never enters the handler). Code `BLK-SIGTERM` | `tester` | a platform where delivery is observable |
| `RS-04` | Rendered-pixel and AT criteria blocked. Code `BLK-WEB-RENDER`; in-process structure asserted instead | `product_designer` | the first measurement of a rendered surface |
| `RS-05` | No seventh `surface:` marker, no ninth as-built page | `product_designer` | a rendered surface of its own |
| `RS-06` | Provider usage, "Test", Ollama download/uninstall, `13.3`'s list and real stop/start refused. Code `BLK-EGRESS` | `developer` | the increment that cuts a usage or Measure/Test action |
| `RS-07` | Hub boundary has no identity, issuance or transport model; the answer route is struck | `architect` + `developer` | any proposal of a hub token route |
| `RS-08` | Design registry pin stale (`0794e92`/2907 against 3753) and contrast rows declared, not verified | `documentalist` | the commit that next touches `docs/design/README.md` |
| `RS-09` | **Closed as an event** (`RD-02`); WSL interpreters stay refused as evidence | `tester` | any landing measured under a WSL interpreter |
| `RS-10` | Write service's container-reachability limb untestable without an image | `architect` + `itso` | the first landing of an image |
| `RS-11` | Residual in-range identifiers with no fix (`OG3-R-1`, `-2`), and `R-A-34`'s six-source record owed for this blob (`OG3-R-3`). Any acceptance of the pip High must carry identifier, component, installed version, landed blob, a **UTC expiry** and the **earlier event** that lifts it; the record itself is lifted by one act only, the written table | `itso` | one row per source and identifier at the landed blob, or the operator's six-field acceptance |
| `RS-12` | Both stash entries (`337f3c9`, `a13c4ac`) never restored | `team_lead` | `git stash list` no longer naming them, or the operator's authorisation |
| `RS-13` | Rule 11 / `R-A-30` read as the spec set (`RD-08`) | `team_lead` | the operator asks for `prod` standing or an `AGENTS.md` wording change |
| `RS-14` | The ITSO verdict is `WITHHELD` at every blob this cycle writes; it gates `prod`, not this run | `itso` | a `prod` phase, or a landing that changes the security clause set in `prod` |
| `RS-15` | `SE-2`'s earlier-event trigger names the retired `spec/acpgen_and_monitor.spec` path, so it cannot fire (`OG3-ITSO-06`) | `spec_specialist` + `itso` | the re-anchored acceptance in both carriers |
| `RS-16` | The channel stays one declared `AF_UNIX` socket and is **unexercised** on this host (`AF_UNIX` on `nt`/9p unmeasured); the loopback bridge is the only transport the checks prove (`OG4-AR-02`) | `architect` + `developer` | the `W6` landing, or the first non-loopback publication |
| `RS-17` | Token custody is proven by **containment** (no route or asset reads the state root, one path constructor, `..` refused), not by mode, on a `0777` mount (`OG4-AR-01`, `-03`) | `developer` + `itso` | the `W6` landing |
| `RS-18` | The loopback read is UID-agnostic — named debt, recorded because the draft dropped it (`OG4-AR-04`) | `itso` | with `RS-02`'s reopen condition |
| `RS-19` | `R-A-36` carries no CISA KEV limb (`SEC-A-05`); no identifier in range is KEV-listed on the reviewer's reading (`OG4-ITSO-10`) | `itso` | the KEV limb written into `R-A-36` and approved by the operator |
| `RS-20` | If the cycle stops after `L1`, `W2`…`W10` and `T3` return with this row and their acceptance checks unproven (`RD-14`) | `team_lead` | the next run's plan adopts or re-cuts them |
| `RS-21` | The ownership predicate covers `spec/` only (`tests/test_web_ownership.py:28`), so an unnamed component spec under `old_spec/` cannot redden until `T2b-2` widens the universe (`OG4-SS-07`) | `spec_specialist` | the `T2b-2` landing |
| `RS-22` | `orchestration/delivery.py:64` still cites "(spec Part A section 20 V4)"; `V4` lives in Part B §20.1 and is corrected at `T2a-2` (`OG4-SS-06`) | `spec_specialist` | the next edit of `orchestration/delivery.py` |
| `RS-23` | The design checklist's rows that forbid what this cycle builds (14 rows, not 11; `4.1.3`'s "no live region may be introduced" against `W2`'s poll) are corrected at `W10` (`OG4-PD-03`, `-10`) | `product_designer` + `documentalist` | the `W10` commit |
| `RS-24` | Documentation owed late: the task note's `§9` register, the CHANGELOG notice, the path-bounded citation guard, the `v2.3.0.md` correction line and the selector-bearing sweep (`OG4-DOC-01`…`-05`) | `documentalist` | the `W10` and `T3` commits |
| `RS-25` | The design registration — the `docs/design/as-built/gui-root.md` extension with its eight named items (`D-17`, `D-48`) — is **not** in the commit that lands the page, as the plan's table has it; this landing lands the page without it | `product_designer` + `documentalist` | the `W10` commit, which the plan already owns the registration at; no rendered surface is claimed before it (`RS-04`, `RS-05`) |
| `RS-26` | `R-A-51`'s "every response" is false for the classes the HTTP library answers before routing: measured, `TRACE /` answers `501` with no `Content-Security-Policy` and no `X-Content-Type-Options` (`400`, `414`, `431` from the library, `505`) | `developer` + `itso` | the commit that routes `send_error` through `_send`, or a wording correction naming the class set |
| `RS-27` | A `sqlite3.Error` raised after a good connect escapes `_dispatch`'s catch tuple: reproduced on a stamped store with no `runs` table, where the client receives a zero-byte reply with no status line and stderr carries a traceback naming local paths | `developer` | `RD-24`'s fix commit; `itso` re-verifies with the schema-less stamped store |
| `RS-28` | `D-34`'s "a second bind refuses" does not hold on this host: with the port bound and listening, a second `HTTPServer` binds it successfully (`SO_REUSEADDR`); no interception was observed, so what is disproved is the control, not a hijack | `architect` + `developer` | the increment that measures the refusal, or any non-loopback publication |
| `RS-29` | The per-request stdout line echoes the raw request target, so a client can put control bytes into the operator's terminal; the process log is an audit surface and a forgeable line is not evidence | `developer` + `itso` | the log-sanitising commit |
| `RS-30` | Evidence still owed after the fix: `mode=ro` is never asserted (a `mode=rw` opener with `query_only=1` stays green), `R-OG-14.4`'s "zero `recover=True`" scan does not exist, clean-shutdown exit 0 is untested, `R-OG-4.6`/`4.8`'s crawl has no planted external `<script src>`, and the reader differential is self-referential (`D-36`'s own wording) | `tester` + `developer` | the `W2` landing, or the `L1` cell re-cut |
| `RS-31` | The accessibility set is asserted in `tests/test_web_server.py`, not in the `tests/test_web_accessibility.py` that `D-48` names, and `R-OG-4.5`'s `*Check:*` (one `aria-live` region, one `<button aria-pressed>`) cannot pass before `W2` | `product_designer` + `documentalist` | the `W2` and `W10` commits |

**Local numbering of the review's seats** maps onto the rows above: `architect` `RS-16/17/18` → `RS-16/17/18`; `itso` `RS-16` (KEV) → `RS-19`; `spec_specialist` `RS-16/17` → `RS-21/22`; `analyst` `RS-16/17` → `RS-20` (cut line) and closed in the plan text (one carrier per item); `developer` `RS-16` → closed by `RD-16`; `product_designer` `RS-16`…`RS-19` → `RS-23` and the design rows of `RS-04`; `dba_dwh_specialist` `RS-16/17` → closed by `RD-18`, `D-35` and `D-37`; `tester` `RS-16`…`RS-19` → `RS-23` (checklist), `RS-24` (documentation) and closed in the plan text by `D-41`, `D-42`; `documentalist` `RS-16`…`RS-19` → `RS-24`.

---

## 3. Operator answers in force

Restated from [`orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md), which is binding and is not edited by this file: (1) the container half is out of this cycle, UI and service on the host on loopback only, the image in the next cycle; (2) CPython upgraded to 3.14.10 with `sqlite3` 3.50.4, full suite `Ran 1569 tests`, `OK (skipped=11)`, WSL unchanged at 3.11.16 and 3.14.4; (3) `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` kept as the ITSO admits it.

No operator decision (OD) is open, so no `operator_delegate` seat was taken and **no question blocks the console**. Three questions are recorded above (`RD-03`, `RD-05`, `RD-09`) with their choices; none of them gates this step, and none is posed as an OD.

---

## 4. Landing log

One row per step that takes a bypass. Extended by the implement, review and validate steps.

| Step | Commit | Bypass taken | Carried by |
| --- | --- | --- | --- |
| plan | `53e9050` | none: the step wrote three documents and touched no protected path | §1, §2 |
| plan-review | `88df1b9` | none: read-only; ten consultations, no byte outside `docs/plans/` and this file | §1 `RD-13`…`RD-19`, §2 `RS-16`…`RS-24` |
| implement | `57833b4`, `2621e1b`, `fbc9f0c`, `0224d75`, `93fc0ae`, `c65a2d9`, then this record commit | `T2a-1`'s own commit is **red on the blob pin by construction** and `T2b-1` closes it in the next commit; the cycle stops after `L1` (`RD-23`); the module-manifest guard moves to `W1b` (`RD-21`); the truthup registers move at `T2a-1` (`RD-20`) | §1 `RD-20`…`RD-23`, §5 |
| review | this commit | none taken from the operator: `L1` is **returned to implement** on four blocking findings (`RD-24`) and the four closures are recorded as reservations `RS-26`…`RS-31`; no gate is claimed green | §1 `RD-24`…`RD-27`, §2 `RS-26`…`RS-31`, §6 |

Measured at this record's commit, `.venv/Scripts/python.exe -B`, cwd `tests/`, skip set ∅: the plan's eleven guard modules `Ran 232 tests, OK`, exit 0, 38.236 s; the four modules this landing adds `Ran 53 tests, OK`; the full suite `Ran 1624 tests, OK (skipped=11)`, exit 0, 69.942 s. CPython 3.14.10, `sqlite3` 3.50.4. Nothing wider is claimed: no rendered surface, no POSIX mode, no SIGTERM delivery, no image and no provider probe.

## 5. Gate rows

One row per specification write, at that commit's blob (`AGENTS.md`, rule 11; `OG4-TL-02`). Filled by the steps that write; a row is never written at a blob that does not exist yet.

| Act | Commit | Path | sha256 | Lines | Verdict |
| --- | --- | --- | --- | --- | --- |
| plan-review (read-only) | `88df1b9` | `spec/orchestrator_gui.spec` | `2f38e053…e4374c` | 268 | unchanged; no spec gate owed |
| plan-review (read-only) | `88df1b9` | `old_spec/acpgen_and_monitor.spec` | `6a43e5a8…a70e0f` | 3753 | unchanged; ITSO `WITHHELD` (`RS-14`) |
| `T1` | `57833b4` | `spec/orchestrator_gui.spec` | `cc62a748…dd18f` | 549 | *accept with conditions*: 63 items, 63 checks, unique ids, `§13` decided, one `Changelog: v2.1`, `Part B §20.1 V1` = 1; `test_web_ownership` green |
| `T2a-1` | `2621e1b` | `old_spec/acpgen_and_monitor.spec` | `47d2e0b8…df323` | 3964 | owed and re-issued as a reservation in `dev`: blob moved, so the ITSO verdict is `WITHHELD` here (`RS-14`); the commit itself is red on the pin by construction |
| `T2b-1` | `fbc9f0c` | `old_spec/acpgen_and_monitor.spec` | `47d2e0b8…df323` | 3964 | pin green (`test_spec_blob_pin`, `skipped=0`); the three constants live in `orchestration/pins.py` and this act recorded them |
| `T2a-2` | — | `old_spec/acpgen_and_monitor.spec` | — | — | owed with `RS-20`; `RS-21`, `RS-22` close here |
| `T2b-2` | — | `old_spec/acpgen_and_monitor.spec` | — | — | owed with `RS-20`; re-pin pair recorded |
| `T3` | — | `old_spec/acpgen_and_monitor.spec` | — | — | owed with `RS-20`; ITSO re-review at the new blob |

## 6. The review of `L1` at `f34021a`

Read-only step: the worktree was clean at `f34021a` when it started and clean when it ended, and nothing under `spec/`, `old_spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/` or `docs/design/` was written. Two independent seats contributed: `tester` (acceptance verification, verdict **reject**) and `itso` (security review, verdict **`WITHHELD`** at `47d2e0b8…`/3964). Their contributions are returned in the step's Markdown and owed to the task-note owner at the fix commit.

### 6.1 The verdict of this step

| Dimension | Verdict | On what |
| --- | --- | --- |
| verification (`tester`) | **reject**, two blocking findings | `TS-4-01` (the `R-A-50`/`R-A-51` header check reads its expected names from the module's own constant, has no `405` leg and asserts no "no sixth header"), `TS-4-02` (`F10`/`F12` have no fixture and a hot-journaled store is served) |
| security (`itso`) | **`WITHHELD`**, no blocking finding, two behavioural defects | `ISO-4-01` (the library's own error classes carry none of the five headers), `ISO-4-02` (`sqlite3.Error` escapes the `503` path); `RS-14` hardens: the blob moved and gained twelve security mints |
| data | accept with conditions | `F11` and `F13` present and falsifiable; the lock instrument real (a paired `recover=True` control on a copy creates one lock and moves `sha256` and `attempts.status`) |

### 6.2 The four blocking findings this step returns to implement

| # | Where | What is wrong | What closes it |
| --- | --- | --- | --- |
| `TS-4-01` | `tests/test_web_server.py:112–125`; authority `R-A-50`, `R-A-51`; component `R-OG-4.10`; claim `docs/tasks/orchestrator-gui.md:621` | the header check's `POST` case withholds `Origin`, so it answers `403` and **no `405` leg asserts a header**; the expected set is read from `server.HEADERS`, which `R-A-51`'s `*Check:*` forbids in so many words; measured, dropping `X-Frame-Options` or adding `Access-Control-Allow-Origin: *` stays green. The note's "byte-compared on `200`, `403`, `404` and `405`" is false for `405` | read the names off the response, compare against a literal five-name set, assert no sixth security header, and add a real `405` leg |
| `TS-4-02` | `tests/test_web_gate.py`, `tests/test_web_reader.py`; `D-35`; `R-OG-4.7` `*Check:*`; plan §6.1 `L1` cell | two of the four new corpus fixtures do not exist (hot journal, concurrent writer past `busy_timeout`) and the `REFUSAL_JOURNAL` branch is untested; measured here, a store with an 8720-byte `-journal` measures `DEGRADED` and is **served** with the sidecar left in place, so "fails closed" is unproven | add both fixtures, refuse the hot-journaled store (`RD-27`), assert the `503` and the one `Error: ` line, and distinguish "locked" from "unstamped" in the gate's reason |
| `TS-4-03` | `orchestration/web/server.py:135–136`; authority `R-A-51` | `R-A-51` forbids a `Server` banner and every response carries `Server: orchestrator-web`; no check exists for it, so it cannot redden | suppress the banner (one override, `RD-26`) and assert its absence |
| `ISO-4-02` | `orchestration/web/server.py:219`; `orchestration/web/reader.py:109` | the catch tuple is `(WorkflowError, OSError)` and `sqlite3.Error` is neither: reproduced on a stamped store with no `runs` table, the client receives **no status line at all** and stderr carries a traceback naming local paths, against `R-OG-4.7`'s fail-closed `503` and `R-OG-9`'s one-line discipline | add `sqlite3.Error` to the tuple, keep the fixed `503` body and the one masked line |

### 6.3 What the landing proves, and what the fix owes beside the four

Proved and falsifiable, measured at `f34021a`: `mode=ro` plus `query_only=1` with a real paired `recover=True` control; full-crawl invariance of the store's `sha256`, its `.lock` set and its `attempts.status`; zero writable opener under `web/` in two planted forms; zero `urllib`; the CSP literal byte-exact on every status the tier answers itself; `Allow: HEAD, GET` with its set and order; absent, foreign and foreign-port `Host` refused before routing; `Allow` per row; `--help` exit 0; the absent-root and flag-misuse refusals at exit 1 with one `Error: ` line and no echoed value; the non-loopback refusal with its live loopback control; the read-only sentence on the page; `skipped=0` in the eleven guard modules. Owed beside the four blocking findings: `RS-26`…`RS-31`, and the correction of the note's own evidence rows (`TS-4-12`: `test_web_server.py` is 20 items at the reviewed commit, not 17).
