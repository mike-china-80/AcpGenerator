# Run `174c396c2829` — decisions and reservations (phase `dev`)

**Determine before next run**

This file is the carrier rule 10 admits (`agents/team_lead.md` rule 10, `AGENTS.md`, `agents/itso.md` §6, plan `P-OG2-05` corrected by `OG3-TL-04`). In a `dev` run nothing blocks: an open decision, a withheld verdict or an advisory — security included — is recorded here as a **reservation** with an owner and a reopen condition, and stops neither a step nor a landing. This file replaces the "request text + closure note" pair the previous record named, which no longer carries the rule.

Every `RD` and `RS` row is attributed to the **Project Lead** (rule 10 names the lead as the recorder); the `documentalist` edits presentation only (`OG4-DOC-06`, plan `D-46`).

What this file never authorises: committing a secret, signing a security acceptance on the operator's behalf, lowering an operator decision, claiming a gate green, or writing under `spec/`/`old_spec/` outside `T1`, `T2`, `T3`.

| Key | Value |
| --- | --- |
| Run | `174c396c2829`, kind `vibe`, request: implement `spec/orchestrator_gui.spec` (component v2.0), apply the operator answers, reuse the committed plan work, deliver fast in small increments |
| Phase | **`dev`** (recorded in `runs.phase`, provenance `runs.phase_source`) |
| Branch, commit | `task/orchestrator-gui`; the plan step wrote at `61122b2` and committed `53e9050`; the review of the first fix returned `L1` at `3c874a8`, the second fix is `d46cd40`, the review of that second fix wrote §10 and returned `L1` a third time (`RD-39`), and the third fix is `9478b21` + `f14f4d9` with this record commit beside it (§11) — the review of that third fix is `3644d46` (§12) and the validate step's record is the commit that carries §13; the per-step rows are in §4 |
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
| `RD-28` | The hot-journal fixture is a **synthesized 8720-byte sidecar carrying SQLite's journal header magic**, and a **zero-byte** sidecar is *not* treated as hot | this host cannot crash a writer mid-transaction deterministically, so the fixture is an image of the file such a writer leaves; presence alone would refuse a clean writer's empty leftover and make the control unreadable. Reversible: one predicate in `gate.hot_journal` | "Say so if you want the refusal keyed on presence only, or on a recovered test store instead." |
| `RD-29` | "Locked" is read from SQLite's own words (`locked`, `busy`) and named by both the gate and the opener; the gate's `application_id` read carries the read tier's **250 ms** budget instead of the library's 5 s default | `TS-4-02` asks the gate to distinguish "locked" from "unstamped", and the wait against a held store is bounded by that budget instead of the library's default; a read path that waits on a lock is a denial of service on loopback. Both refusals are fixed sentences carrying no path. **Corrected at `d46cd40` (`TS-5-04`):** this row read "the measured wait was 15.0 s per request"; the measured wait is **0.77 s** at the shipped `0.25 s` budget and **7.49 s** with `5.0` restored, so the bound is roughly ten times shorter, not sixty | "None." |
| `RD-30` | `R-A-50`/`R-A-51`'s expectation is a **literal in `tests/test_web_server.py`**, written from the authority, plus one pin asserting `server.CSP_LITERAL` equals it; the permitted-other set is the test's own `Content-Type`, `Content-Length`, `Date` and the `405`'s `Allow` | `R-A-51`'s `*Check:*` forbids reading the names from the module's own constant (`TS-4-01`), so the oracle must be outside the module; the permitted-other set is what "no sixth security header" means once framing is admitted, and it is stated rather than implied | "Say so if you would rather the CSP literal be read from the authority's blob instead of written in the test." |
| `RD-31` | The `503` stderr line is masked for `sqlite3.Error` only: `the console state could not be read (<ErrorType>)`; a `WorkflowError` still prints its own fixed sentence, and `OSError` keeps its previous treatment | `ISO-4-02` asks for a masked line, and SQLite's text is the one that can carry a path or a schema fragment; widening the mask to `OSError` changes behaviour no finding names and `RS-29` already holds the log surface | "Say so if `W2` should mask every exception class, `OSError` included." |
| `RD-32` | The review of the fix **returns `L1` to implement again**, in one commit: four blocking findings, `TS-5-01`…`TS-5-04` (§8) | the four findings of the first review are closed and falsifiable, but the served tier still answers a status-less reply with a traceback naming local paths on a drifted store (`TS-5-01`, reproduced here), and three of the landing's checks cannot fail (`TS-5-02`, `TS-5-03`, `TS-5-04` is a record figure that does not reproduce) — the class the plan-review itself was called to correct | "None: fixing a check that cannot fail is not an open decision." |
| `RD-33` | The error path is made **total** rather than enumerated: `_dispatch` catches by outcome and `ConsoleHandler` overrides the library's `handle_error`, so no exception class reaches the default traceback printer | `ISO-4-03` shows the enumeration approach losing again to the next subclass (`IndexError` on a drifted `runs` row); a mask that must be extended per class is the defect, and the override is the one place the library prints an uncaught handler error | "Say so if you would rather keep the tuple and enumerate classes explicitly." |
| `RD-34` | `_masked()` is made **total in the same commit** (`OSError` and any non-`WorkflowError` class print no text), closing `RD-31`'s remaining limb now that the function is being edited | the cheapest reversible option: one predicate in a file the fix already touches beats a second landing, and `R-OG-9`'s "no local path" sentence admits no class exemption | "None — `RD-31` already asked and this answers it." |
| `RD-35` | The dependency register is **corrected, and the environment is not upgraded** by this step: `RD-03`'s "no fix" premise for `pip` is false (`CVE-2026-133949`, fixed in `26.2.2`), and the reviewed interpreter's `setuptools` 84.2.1 sits at the ceiling of `CVE-2026-145817` with no fixed release | upgrading the venv is an operator/developer act on a shared environment, not a review step's, and the shipped tier imports nothing from either distribution; the record must not keep asserting three components where nine are installed | "Authorise `python -m pip install -U \"pip>=26.2.2\"` in `.venv` now, or record the six-field acceptance with a UTC expiry?" |
| `RD-36` | The mask is **one function in `reader.masked`**, used by the page and by the reader's CLI, and it keeps a `WorkflowError`'s own sentence while masking every other class by name; `_masked` in `server.py` is removed | `RS-34` names both limbs and reopens at this commit, so the cheapest reversible option is one predicate in the file the fix already touches; the refusals are module literals with no path, and each names a cause the operator acts on. Reversible: one `isinstance` limb | "Say so if you want every class masked to a single fixed sentence, refusals included." |
| `RD-37` | The library's printer is replaced by a **`ConsoleServer(HTTPServer)`** subclass, and the two existing plants that intercepted `server.HTTPServer` now intercept `server.ConsoleServer` | `socketserver` prints the traceback from the **server's** `handle_error`, not the handler's, so the override has to live there; leaving the plants on `HTTPServer` would have kept them green while intercepting nothing, which is the `D-42` defect class. `ConsoleServer` remains a plain `HTTPServer` in every other respect | "None." |
| `RD-38` | Each new check carries its **plant inside its own item** - the pre-fix catch tuple, the demoted mask, the identity `_escape`, a handle that raises before routing - rather than a mutation run | no mutation tool is installed in `.venv` and installing one is an operator act on a shared environment; the plant is the falsifiability idiom the plan already uses (`D-42`), and each plant is measured to redden the item that names it | "Authorise a `mutmut` run over the read tier, or keep the plant idiom?" |
| `RD-39` | The review of the second fix **returns `L1` to implement a third time**, in one commit: four blocking findings — `TS-6-01`, `TS-6-03`+`ISO-5-01` (one item family), `TS-6-04`, `TS-6-06` (§10) | `TS-6-01` is a defect implement can fix in one line and it is the class this very commit removed one file away: the reader's CLI keeps an enumerated catch, so the drifted store the note's own §13.3 recipe builds prints a 25-line traceback naming local paths instead of one `Error: ` line. The other three are checks that cannot fail for a limb they claim (`D-42`), each measured by planting the defect. All four are single-commit and reversible | "None: a defect implement can fix fails review. Say so if you would rather the reader keep the enumeration and the path leak stand until `W2`." |
| `RD-40` | The eight non-blocking findings are **recorded as reservations, never waived**: the transport line's wrong sentence and the `NoneType` branch (`RS-42`), the over-broad `"<script"` substring that will false-red at `W2` (`RS-43`), `RS-41`'s measured-false premise (`RS-44`), the "exactly one line" wording (`RS-45`), the diagnostic loss under `RD-33`/`RD-34` (`RS-46`), the sub-1.0 answer that carries no header (`RS-47`), and the dependency register's corrections (`RS-48`) | each is measured and none makes a served surface wrong today; `AGENTS.md` forbids a silent waiver and rule 10 admits the row with an owner and a reopen condition | "None." |
| `RD-41` | The increment's own counts are **adopted as measured at `d46cd40`**: the landing's four modules `Ran 69`, items `16`/`17`/`29`/`7`; the eleven guard modules `Ran 232`; the full suite `Ran 1640`, `OK (skipped=11)`, exit 0; the bounded wait `0.76`–`0.78 s` at the `0.25 s` budget and `7.31`–`7.49 s` at `5.0` | three seats measured the same counts and the same two timing bands (≈2 % spread, wall-clock only); nothing in the note's §13.4 is overstated except the two wordings `RS-44`/`RS-45` carry | "None." |
| `RD-42` | `TS-6-01` is closed by making the reader's **command line** total, not enumerated: `reader.READ_FAILURES = (Exception,)`, a named seam so a test can narrow it back, replaces the `(WorkflowError, sqlite3.Error, OSError)` tuple | the class that escaped is the one this cycle had already removed from the page, one file away; catching by outcome is the code change and the three items are its evidence (the drifted store in process, its narrowed-tuple control, the CLI in a subprocess). Reversible: one tuple | "None — a defect implement can fix fails review. Say so if you would rather the CLI keep the enumeration and let the next subclass escape." |
| `RD-43` | The escaping item covers **every printed field** — `runs.id`, `runs.kind`, `runs.created`, the authority and the verdict — one `subTest` each, plus the `"`/`'` pair so `quote=True` has a subject; the `phase` field is proved through `views.phase_label`'s whitelist, not through the escaper; the identity and `quote=False` demotions are the two controls | the review's own remedy is "extend the item to every store field", which is what landed; a forged phase never reaches the escaper because `phase_label` maps it to the fixed `unknown`, which is stricter than escaping, so the limb asserts the whitelist. `R-OG-4.11`'s "four items, not one" wording is a proposed mint not in force; the reading is recorded as `RS-50` | "Say so if you want one item per field now, before the clause lands (`RS-50`)." |
| `RD-44` | The two no-path limbs are **re-planted, not deleted**: the drifted-schema item gains a second limb whose `IndexError` text is the state file's path, and the outside-dispatch plant raises `RuntimeError(<state file path>)`; each carries its own demotion control | deleting the assertions would drop the property the review asked to keep; a plant whose text carries no path cannot fail, so the plant had to change. One predicate, no behaviour touched | "None." |
| `RD-45` | The two bind plants' target is locked by three limbs: the runtime interception (`ConsoleServer` reached exactly once through `server.main` on a store the gate admits), a scan over `server.py` (one import, one base class, one bind), and a scan over this test module (no plant names the library alias; the needle is assembled so the item's own text is not its subject) | the finding offers `wraps=` plus `assert_called_once()` **or** a static ban on the alias; both are cheap, and the textual pair is what reddens when the plants are retargeted to `HTTPServer` — the mutation the review measured as green. Recorded as textual in `RS-49` | "None." |
| `RD-46` | This fix's counts are **re-derived per commit, and the previous ones stand**: at `9478b21` the landing modules `Ran 76` (items `16`/`20`/`33`/`7`), guard modules `Ran 232`, full suite `Ran 1647` `OK (skipped=11)`; at `f14f4d9` `Ran 77` (items `16`/`21`/`33`/`7`), `Ran 232`, `Ran 1648` `OK (skipped=11)`; `RD-41`'s `69` and `1640` remain `d46cd40`'s measurement and are not rewritten | count protocol `D-41`: one row per commit, never a silently corrected figure; the eight new items are `RD-42`…`RD-45`'s and the verification seat's | "None." |
| `RD-47` | The verification seat's **blocking finding is closed in a second commit of the same fix** (`f14f4d9`): the path property of the reader's line moves to its own item, planted with an `IndexError` whose text is the state file's path and paired with the mask demotion; the drifted-store item and the subprocess leg keep only the limbs their fixture can prove | the seat measured that a demoted mask left the two `assertNotIn` limbs green, because that fixture's text (`No item with that key`) carries no path — the `TS-6-04` class, reintroduced in the item closing `TS-6-01`. A defect implement can fix fails review whatever the phase | "None." |
| `RD-48` | The plants' lock is **spelling-tolerant**: the two scans are regular expressions over the module text rather than fixed double-quoted needles, and the brittle `HTTPServer` occurrence count is replaced by a ban on a second bind (`HTTPServer((`) plus the one `ConsoleServer((` | the seat measured a single-quoted retarget passing the double-quoted needle, which is the same defect class one level down; `RS-49` keeps the residual (the scan still reads text) | "None." |
| `RD-49` | The pre-existing vacuous limb in `UnreadableStoreTests` is **replaced, not dropped**: it asserted that a line naming no path named no path, on a fixture whose text is `no such table: runs`; it now asserts the line's exact sentence and the traceback's absence | the seat's second advisory, of the class the review calls blocking; the property itself is proved in `test_the_masked_line_names_no_path_when_the_error_text_carries_one`, which the item's comment names | "None." |
| `RD-50` | The note's `§13.4` figures (`69`, `16`/`17`/`29`/`7`, `1640`) are **left as they are**: they are that section's own measurement at `d46cd40`, and this fix's figures belong to the new `§14` | the seat's fourth advisory reads them as stale; they answer "what did `d46cd40` measure", which is what that section is. Correcting them would be the silent rewrite count protocol `D-41` forbids | "Say so if you want every section's counts repointed to the latest commit instead." |
| `RD-51` | `L1` is **not returned a fourth time**: the third fix's four findings are closed **and falsifiable** — eight plants measured by this step (§12.2, each reddening the item that names it), 26 by the `tester` seat, and the pre-fix defect reproduced independently by the `itso` — and the sixteen findings the review records (seven `TS-7-*`, eight `ISO-7-*`, one assignment error of this step) are **reservations**, not a return | rule 7 (delivery-first) and rule 10; three review rounds have returned the same increment, the class they returned (`D-42`, a check that cannot fail) is now closed for every limb the findings named, and what is left is *unasserted* behaviour — `RS-52`'s journal refusal and `RS-38`'s `mode=ro` are implemented and unproved, which is a gap of evidence, not of behaviour. Reversible: the next landing closes them with two items | "Say so if you want the two fail-closed gaps (`RS-52`, `RS-53`) closed **before** the first preview is shared instead of at `W2`." |
| `RD-52` | The carrier's §11.1 `TS-6-04` row is **corrected by an appended row**, never rewritten: it says the mask demotion reddens "`2` in `CliErrorPathTests`"; measured at `f14f4d9` by two independent seats and by this step, it reddens **3** — the figure §14.4 publishes | count protocol `D-41`: a measured figure is corrected forward, in the open, with the measurement beside it. The `2` was `9478b21`'s reading, taken before `f14f4d9` re-planted the class; `TS-7-06` is the seat's finding | "None — unless you would rather every superseded figure be struck in place, which `D-41` forbids." |
| `RD-53` | The `itso` seat's assignment named `orchestration/web/models.py`, a file that **does not exist** in the tier (`ls orchestration/web/` → `__init__.py gate.py reader.py server.py assets/`). The seat reported the disagreement and reviewed `__init__.py` and the modules the tier binds to. Recorded as **this step's assignment error**, not a defect of the landing | the assignment was written from the plan's artefact list, not from the tree; the seat's own read is the correction, and no module went unreviewed — the tier has four modules and all four were read | "None." |
| `RD-54` | `RS-39`'s premise is **corrected, the row kept**: `masked()` returns a `WorkflowError`'s text verbatim, and `reader.py:151,170` already raise `WorkflowError(f"Unknown run {run_id}.")` / `f"Unknown step {name}."`, so "safe only while those sentences are the module literals" is already false. The channel is latent — no route passes a store value into it today — and `W2`'s reads will | `ISO-7-02` measured it on both surfaces; a reservation whose premise is false protects nothing. The row stays because the property it names (a masked line that names no path) is still unproved for a value-carrying `WorkflowError` | "None." |
| `RD-55` | The gap `ISO-7-01`/`TS-7-05` measure is **recorded and not repaired here**: `server.py`'s docstring says "no exception reaches stderr as a traceback either", which holds for `Exception` and not for a `BaseException` in a handler, nor for a `handle_error` whose own body raises. This step is read-only, so the sentence and the guard belong to the next write to the tier | the claim is the defect: the code's behaviour is defensible (a Ctrl-C traceback is the interpreter's), the sentence that says otherwise is not. `RS-56` carries it with the owner and the reopen condition | "Say so if you want the docstring corrected now, before the guard, so the record and the code agree in the meantime." |
| `RD-56` | The note's `§14` remains **owed to `W10`** and this review's outcome is handed as `§15`: the carrier hands the Markdown, the note owner writes it (`RS-24`'s shape). The note carries neither section at `d631d01`, which is a documentation debt of the increment, not a false claim in it | `AGENTS.md` ("the Project Lead assigns one writer per task note"); two seats confirmed the absence, and `RD-50` already left the `§13.4` figures there | "Say so if you want the two sections written into the note by this run rather than at `W10`." |

| `RD-57` | `L1` is **validated for the approved scope and the cycle closes**: nine criteria `Pass`, six `Partial`, one `Not Tested` and two disclosed gaps over the plan's `L1` cell (§13.2), measured at `3644d46` by four seats and by this one | no `Partial` is a failure of the served code; each is carried by a row with an owner and a reopen condition (`RS-30`, `RS-33`, `RS-37`, `RS-38`, `RS-52`, `RS-53`, `RS-54`, `RS-61`), and rule 10 admits the increment with them (`RD-23` cuts the cycle after `L1`) | "Say so if you want `RS-38` and `RS-52` — the two fail-closed properties that are implemented and unproved — closed **before** the first preview is shared, instead of at `W2`." |
| `RD-58` | The carrier's §4 paragraph at line 189 is **re-anchored by an appended note, never rewritten**: it says "measured at this record's commit" and its figures `53`/`232`/`1624` are `f34021a`'s, the commit the first review reviewed, not the commit that carries it (`77`/`232`/`1648` here) | count protocol `D-41` corrects a measured figure forward, in the open, with the measurement beside it; the figures are right, the anchor was lost when the carrier was extended, and the note now names both | "None." |
| `RD-59` | The review record's §4 is **corrected by three appended rows** in §13.5, never by rewriting it: the `Store(` cell's `0` needs the item's lookbehind predicate (the literal count is `3`); "six of the behaviours are measured" is eight with items and a ninth unasserted; "the six conditions (`TS-6-02`…`TS-6-09`, `RS-42`…`RS-46`)" names six conditions, **eight** ids and **five** rows, with no mapping published | three seats reached the same three readings independently, and a record that cannot be reproduced is the class `D-42` calls a defect; the review text stands as measured at its commit | "None." |
| `RD-60` | The note's `§9` register, its `§11` census tail, and `§14`/`§15` **stay owed to `W10`**; this step is read-only and writes no note byte | `AGENTS.md` assigns one writer per task note, `RD-56` already handed the two sections, and `RS-24` owns the revision; the note declares seven of its own sections false, which is why the undeclared two are recorded rather than repaired here | "Say so if you want the note corrected by this run rather than at `W10`." |
| `RD-61` | The CSP literal's pin is **attributed to `T1` by `D-31`/`RD-15` but landed in the authority at `T2a-1`**; this step records the disagreement and takes no act | `git log -S 'R-A-50'` names `2621e1b` and `T1`'s component text carries no CSP or header clause, so `T1`'s predicate could not have reddened; correcting a decision row and a component spec is `T2a-2`/`T3`'s write, not a validate step's (`RS-67`) | "None — unless you want the attribution corrected in the plan record now." |

---

## 2. Reservations (owner · reopen condition)

`RS-01`…`RS-15` stand as written; `RS-16`…`RS-24` are added by the plan-review step, `RS-25` by the implement step, `RS-26`…`RS-31` by the review of `L1` at `f34021a`, `RS-32`…`RS-38` by the review of the fix at `3c874a8` (§8, which also extends `RS-30` and re-measures `RS-26`), `RS-39`…`RS-41` by the second fix at `d46cd40` (§9), which closes `RS-34`, `RS-42`…`RS-48` by the review of that second fix (§10), which returns `L1` to implement (`RD-39`), and `RS-49`…`RS-51` by the third fix at `9478b21`/`f14f4d9` (§11), and `RS-52`…`RS-61` by the review of that third fix (§12), and `RS-62`…`RS-71` by the validate step (§13). A reservation whose evidence this host cannot produce names exactly one blocked-word code (`D-44`).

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
| `RS-26` | `R-A-51`'s "every response" is false for the classes the HTTP library answers before routing: measured, `TRACE /` answers `501` with no `Content-Security-Policy` and no `X-Content-Type-Options` (`400`, `414`, `431` from the library, `505`). Re-measured at `3c874a8`: all six classes still carry none of the five, and none carries a `Server` banner either, so `TS-4-03`'s fix does reach them | `developer` + `itso` | the commit that routes `send_error` through `_send`, or a wording correction naming the class set |
| `RS-27` | **Closed at `3c874a8`** (§7). A `sqlite3.Error` raised after a good connect escaped `_dispatch`'s catch tuple: reproduced on a stamped store with no `runs` table, where the client received a zero-byte reply with no status line and stderr carried a traceback naming local paths. Now `503`, fixed body, one masked line, with a seeded store as the control | `developer` | `itso` re-verifies with the schema-less stamped store |
| `RS-28` | `D-34`'s "a second bind refuses" does not hold on this host: with the port bound and listening, a second `HTTPServer` binds it successfully (`SO_REUSEADDR`); no interception was observed, so what is disproved is the control, not a hijack | `architect` + `developer` | the increment that measures the refusal, or any non-loopback publication |
| `RS-29` | The per-request stdout line echoes the raw request target, so a client can put control bytes into the operator's terminal; the process log is an audit surface and a forgeable line is not evidence | `developer` + `itso` | the log-sanitising commit |
| `RS-30` | Evidence still owed after the fix: `mode=ro` is never asserted (a `mode=rw` opener with `query_only=1` stays green, measured), `R-OG-4.7`'s `CREATE TABLE → OperationalError` limb is unasserted, `R-OG-14.4`'s "zero `recover=True`" scan does not exist, `serve()` is exercised by no test (replacing `server.serve` with a raiser leaves 24/24 green, so the banner check and clean-shutdown exit `0` are unexercised), `R-OG-4.6`/`4.8`'s crawl has no planted external asset, `431`'s header set, the `405` `Allow` on `/app.css` and a foreign-*port* `Host` are unasserted, and the reader differential is self-referential (`D-36`'s own wording) | `tester` + `developer` | the `W2` landing, or the `L1` cell re-cut |
| `RS-31` | The accessibility set is asserted in `tests/test_web_server.py`, not in the `tests/test_web_accessibility.py` that `D-48` names, and `R-OG-4.5`'s `*Check:*` (one `aria-live` region, one `<button aria-pressed>`) cannot pass before `W2` | `product_designer` + `documentalist` | the `W2` and `W10` commits |
| `RS-32` | `R-OG-4.8`'s crawl cannot see a **protocol-relative** subresource: serving a page carrying `<link rel="stylesheet" href="//cdn.example.test/x.css">` leaves all 24 server items green, because the check is `"://" not in body`. The delivered `index.html` is clean (0 `://`, 0 `<script`, one same-origin `<link>`), so this is a check defect, not a served-asset defect | `developer` + `tester` | the `W2` commit, or `R-OG-4.8`'s check re-cut |
| `RS-33` | The four MCP mirrors still call `views.status_lines` **without** the flag (`orchestration/mcp.py:168,240`), so a mirrored status of a `running` run still takes a lock and writes (`RD-18`, `D-35`). Outside the `L1` cell, which is bounded to `web/`; `W2` owns the flag | `developer` | the `W2` commit |
| `RS-34` | The masked line is not total: `_masked(OSError)` returns the exception's text, which carries a local absolute path, and `reader.main` prints `Error: {exc}` for every class unmasked (`RD-31`'s remaining limb). Reachable only through a deployment defect — a missing asset or an unreadable file — never through a request path. **Closed at `d46cd40`** (`RD-36`): one `masked()` in `reader.py` serves the page and the CLI, and a planted `OSError` and a planted `sqlite3.OperationalError`, each carrying the state file's path, each print a line naming neither the root nor `state.sqlite3`; demoting the mask puts the path back | `developer` + `itso` | closed; a `WorkflowError` that formats a value reopens it as `RS-39` |
| `RS-35` | The dependency register under-counts the reviewed environment: nine distributions are installed, not the three `RD-03` names; `pip` 26.2.1 is in range of `CVE-2026-133949` (CVSS 4.0 **9.3**, EPSS 0.58 %, **fixed in 26.2.2**) — so `RD-03`'s "no fix" premise is false — and `sqlite3` 3.50.4 sits inside **twelve** ranges on `sqlite.org/cves.html`, all EPSS < 0.005. `setuptools` 84.2.1 is the `last_affected` version of `CVE-2026-145817` (5.7 Medium) with **no fixed release**, and is not reachable from the reviewed code, which imports neither distribution | `itso` + `developer` | `R-A-34`'s six-source record at `T3`, or the venv upgrade `RD-35` asks about |
| `RS-36` | The **CISA KEV catalogue could not be consulted**: all three feeds (JSON, CSV, catalogue page) were refused by the connector, so this step makes **no** "no KEV entry in scope" claim. Per `agents/itso.md` §1 an unconsulted source is not a clean source; indirect search-level evidence only | `itso` | a recorded KEV read covering `CVE-2026-133949`, `-145817`, `-6357`, `-8643`, `-115557` and the twelve SQLite ids |
| `RS-37` | `F1`…`F13` is an **unenumerated subject**: the plan's `L1` cell names the range, `OG3-DBA-05` names the nine-fixture corpus, `D-35` names `F10`…`F13` by cause, and only five ids (`F1`, `F2`/`F5`, `F7`, `F10`, `F12`) appear anywhere in the tests, in docstrings. The behaviours are covered and falsifiable; the id-by-id mapping cannot be checked as written | `tester` + `documentalist` | the thirteen-row fixture table in the note's next revision (`W10`) |
| `RS-38` | `mode=ro` is asserted by no check (a `?mode=rw` plant keeps 16/16 reader items green) and neither is `R-OG-4.7`'s write refusal; the behaviour holds — `CREATE TABLE` on the opener raises `attempt to write a readonly database` and moves no byte — but nothing locks it | `developer` + `tester` | the `W2` commit |
| `RS-39` | `masked()` prints a `WorkflowError`'s own sentence verbatim. That is safe only while those sentences are the module literals in `reader.py` and `gate.py`; a `WorkflowError` that formats a run id, a path or a step name would reach the process log unmasked | `developer` + `itso` | any `WorkflowError` raised with a formatted value, or `RS-29`'s log-sanitising commit |
| `RS-40` | `ConsoleServer.handle_error` prints one masked line but **sends no status line**, so a request the parser rejects mid-way (`414`, `431`, `505`, a malformed request line) still answers nothing; the log is clean, the client is not answered | `developer` | the commit that routes the library's `send_error` through `_send` (`RS-26`'s closure) |
| `RS-41` | The escaping check plants its hostile values with a raw `UPDATE runs` on the test's own store, bypassing `Store`'s writer validation. The fixture proves the page escapes what the schema admits today; it does not prove the writer refuses such a value, because the writer never sees one | `tester` + `dba_dwh_specialist` | `W10`'s thirteen-row fixture table, or the first migration adding a `CHECK` on `runs.kind` |
| `RS-42` | `ConsoleServer.handle_error` reuses `masked`, whose sentence is a **read** sentence, for every failure it cannot route: measured, three early-closed `GET`s print three `warning the console state could not be read (ConnectionResetError)` lines (the ITSO measured `ConnectionAbortedError`), and a call with no active exception prints `(NoneType)`. The answer stays absent by design (`RS-40`); what is wrong is the cause the line asserts | `developer` + `tester` | `RS-29`'s log-sanitising commit or the `W2` landing |
| `RS-43` | `EscapingTests` asserts `"<script"` and `"<img"` absent from the **whole document**, so the CSP-legal same-origin `<script src>` that `D-48`'s poll implies reddens a correct page — measured: adding it reddens both the escaping item and the pre-existing accessibility item. A false red waiting for `W2`, and an invitation to weaken the item | `tester` | `W2`'s commit, which narrows the assertion to the served values or to the `<tbody>` region |
| `RS-44` | `RS-41`'s premise is measurably **false**: `Store.create` accepts `<img src=x onerror=alert(1)>` as a run kind and the reader prints it back, so the writer *does* see such a value and the page's escaping is the only defence on a reachable path. The fixture's raw SQL is therefore avoidable for the `kind` limb; only the `id` limb needs it, because the writer generates hex ids. This strengthens `TS-5-03` and narrows `RS-41` | `tester` + `dba_dwh_specialist` | `W10`'s thirteen-row fixture table, or the first fixture that plants `kind` through `Store.create` |
| `RS-45` | Carrier §9.2's "stderr carrying **exactly** `warning the console state could not be read (IndexError)`" measures **two** lines under the recipe's own `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` — the admission warning first. The read line is exact; the word "exactly" is not. The same wording stands in the note's §13.3 | `documentalist` | the note owner's next revision, which says "exactly one line for the failed read" |
| `RS-46` | With the mask total (`RD-33`/`RD-34`), an operator gets a class name and nothing else: a missing column, a corrupt asset and a bug in `render_page` are indistinguishable, and `ORCHESTRATOR_GUI_VERBOSE=1` reaches only `log_message`. Deliberate, recorded because no row owned the loss of diagnostic detail | `developer` | the first incident that needs the cause, or the verbose-only diagnostic commit |
| `RS-47` | A version-less request line (`GET /\r\n`, parsed as HTTP/0.9) is answered `403` with **no status line and no header** by the library: a class outside `RS-26`'s list, measured (the client reads exactly `Forbidden.`, `CSP=False`). Pre-existing, harmless body, and it extends `R-A-50`/`R-A-51`'s "every response" | `developer` + `itso` | `RS-26`'s `send_error`-routing commit, which closes both in one act |
| `RS-48` | The dependency register is corrected again from the environment: **fourteen** NVD ranges on `sqlite3` 3.50.4, not twelve (the `sqlite.org/cves.html` page the earlier row read is truncated by the connector at 32 793 bytes); `setuptools` 84.2.1 is installed but **absent from `requirements.lock`**, so the build backend sits in no locked closure; `pip` 26.2.1 is in range of `CVE-2026-133949` (9.3) and `CVE-2018-20225` (7.8); and the CISA KEV catalogue was retried at `22:33:24Z`, `22:33:30Z`, `22:34:0xZ`, `22:35:46Z` and refused by the connector on all four endpoints, so this step makes **no** "no KEV entry in scope" claim either. Extends `RS-35`, `RS-36` | `itso` + `developer` | `R-A-34`'s six-source record at `T3`/`W10`, or the venv upgrade `RD-35` asks about |
| `RS-49` | The lock on the two bind plants' **target** is still partly textual: `server.py` is scanned for a second bind (`HTTPServer((`) and the test module for a plant naming the library alias, both as regular expressions, so either quoting style is seen — but a plant written through `getattr`, a renamed `server` alias or a multi-line `patch(` call would not be. A comment naming the class no longer reddens the scan, and the runtime limb proves `ConsoleServer` is reached exactly once through `server.main` | `developer` + `tester` | the static-scan commit that replaces the text scan with an AST equality, or `W2`'s landing |
| `RS-50` | `R-OG-4.11`, the clause `ISO-5-01` proposes, asks for "four items, not one" and for a `runs.phase` limb rendered in its escaped form. The delivered item carries one `subTest` per field (so a one-field regression names the field) and proves `phase` through `views.phase_label`'s whitelist, because a forged phase never reaches the escaper. The behaviour is stronger than the clause's wording and does not match it | `spec_specialist` + `itso` | the write that lands `R-OG-4.11` (`T2a-2`), which either admits the whitelist or forces the split |
| `RS-51` | The command line's `READ_FAILURES = (Exception,)` masks every `Exception` behind one line that names only the class, so a genuine programming error - `MemoryError`, `RecursionError`, a `TypeError` in a view - reaches the operator as `Error: the console state could not be read (TypeError)` with no diagnosis, and `ORCHESTRATOR_GUI_VERBOSE` does not reach the CLI at all. `BaseException` (`KeyboardInterrupt`, `SystemExit`) is still not caught | `developer` | `RS-46`'s verbose-only diagnostic commit, or the first incident that needs the cause |
| `RS-52` | The opener's **journal refusal** is implemented and unproved: a console-stamped `journal_mode = WAL` store *is* refused with `REFUSAL_JOURNAL` (measured by both seats), and no item in the four landing modules names `reader.REFUSAL_JOURNAL` — deleting `reader.py:120-122` leaves `test_web_reader` 21/21 green. The earlier review named the branch (`TS-4-02`); no carrier row had carried it until now. `D-42`'s class, in its "no check at all" form. Also unclaimed: `D-42`'s git-side limb — no `git check-ignore` for the state root and no `git ls-files` scan for the nine key names and eight shapes; the root is ignored and untracked today, so nothing is committed and nothing would redden | `tester` + `developer` | the item that builds a stamped WAL store and asserts the exact sentence, plus the two git-side limbs; `W10`'s guard commit at the latest |
| `RS-53` | `test_an_absent_store_is_refused_before_the_bind` cannot see the bind it names: constructing `ConsoleServer` **before** `gate.measure` leaves that item green, and only its sibling (which plants the class with a raiser) reddens | `tester` | the same commit as `RS-54`: the raiser planted in this item too |
| `RS-54` | The lock on the two bind plants' target is **idiom-bound**, which extends `RS-49`: the dotted-string retarget `mock.patch("orchestration.web.server.HTTPServer", …)` leaves 33/33 green with both plants intercepting nothing, and the `server.py` limbs are formatting-brittle (`source.count("class ConsoleServer(HTTPServer)")` needs one space; `assertNotIn("HTTPServer((")` false-reds on a comment). The runtime limb (`assert_called_once()` through `server.main`) is a real positive control | `developer` + `tester` | the AST assertion that every patch target in `tests/` equals `ConsoleServer`, reddening on the dotted form; `W2`'s landing at the latest |
| `RS-55` | `runs.phase` is one of the six printed store values and its **escaper is not locked**: removing `_escape` around `views.phase_label(...)` leaves 33/33 green, because a forged phase never reaches the escaper. The whitelist limb *is* falsifiable. Confirms `RS-50`'s reading: the claim "every printed field is escaped, one `subTest` each" is true of the code and not of the item | `spec_specialist` + `itso` | the write that lands `R-OG-4.11` (`T2a-2`), which either admits the whitelist or forces the split |
| `RS-56` | The tier's totality is **`Exception`-deep**: a `BaseException` in a handler, a `handle_error` whose own body raises, and `orchestration.__main__`'s enumerated tuple (which lets `AssertionError`/`TypeError`/`KeyError` out of `server.main`) all still write a traceback naming the module path, the store root and the interpreter — measured by two seats, on both surfaces, including `reader.py` and the `old_spec/` import path. `server.py`'s own docstring says "no exception reaches stderr as a traceback either", which is true for `Exception` only. A real SIGINT was not delivered (`RS-03`, `BLK-SIGTERM`), so the Ctrl-C instance is reasoned, not reproduced | `developer` | the `BaseException` guard on both surfaces, the wrapped `handle_error`, and the three items `ISO-7-01` names; or a carrier wording that says "a failed read" instead of "no exception" |
| `RS-57` | `reader --root ""` is silently `Path("")`, the cwd, so `D-36`'s "the root is named, never defaulted" is enforced by practice and not by a predicate. Measured as a refusal only because the repository root carries no store | `developer` | the one-predicate refusal and its item |
| `RS-58` | `masked()` returns a `WorkflowError`'s text **verbatim**, and two shipped `WorkflowError`s already format a value (`reader.py:151,170`), so a store value can reach the operated line; a newline in one would also break "exactly one line". Latent, not reachable from a route today. Corrects `RS-39`'s premise (`RD-54`) | `developer` + `itso` | `W2`, whose status and transcript reads will pass store values into that path, or the total-mask commit |
| `RS-59` | The request target reaches stdout **unfiltered** (`GET /A\x1b[2JB\x08C\x07D 404` measured — ESC, BS, BEL on the process log), and `Origin` being optional on `GET`/`HEAD` lets any page the operator visits write printable text to that line. Extends `RS-29`, which owned the raw target without the amplification | `developer` | `RS-29`'s log-sanitising commit: escaped or `%r`-quoted, control bytes stripped, with the two items |
| `RS-60` | `render_page` substitutes `{{ROWS}}` **before** `{{AUTHORITY}}`/`{{VERDICT}}`, so a store value equal to a placeholder renders the constant instead of itself — measured with `runs.id = '{{AUTHORITY}}'`. No attacker-controlled value reaches it, so no injection; a data-integrity seam and a trap for the next writer | `developer` | `W2`'s page revision, with the planted-placeholder item |
| `RS-61` | `D-42`'s **git-side limb** is a rule without a check: `grep` finds one `git check-ignore` in `tests/test_achat_state.py:603`, for `.achat-cli/` only, and **no** `git ls-files` scan anywhere — so the nine key names and eight shapes `D-42` promises have no subject, and nothing would redden if a state file or a token were committed under `.acp-orchestrator/` (which is ignored and untracked today) | `tester` + `itso` | `W10`'s guard commit: `git check-ignore -v` with a positive control, and the name/shape scan over `git ls-files` with a planted violation in a temp clone |

| `RS-62` | `pins.measure()` and `pins.verdict()` resolve `AUTHORITY_PATH` against the **process cwd**: on the unchanged tree, `verdict()` returns `moved {'sha256': None, 'lines': None}` from `C:/tmp-val-cwd` (measured) and `pinned` only from the repository root. No item exercises either function; `W4`'s "pin: moved (re-pin required)" banner is their first consumer, where the defect renders a false notice | `spec_specialist` | the commit that lands `W4`'s banner, or the first consumer of `pins.verdict()` outside the repository root |
| `RS-63` | The component spec's blob is pinned **in prose only**: `grep -rn cc62a748 --include=*.py` → `0`, so a write to `spec/orchestrator_gui.spec` reddens no test, while the authority, `monitoring.spec` and `achat-web.spec` each carry their own constants in `tests/test_spec_blob_pin.py` | `spec_specialist` | the next write under `spec/`, or `T2b-2`'s re-pin row |
| `RS-64` | `D-42`'s promised `git ls-files` scan for the nine key names **cannot be green as worded**: five tracked paths carry one of them (`achat/monitoring/tokens.py`, `tests/test_achat_token_surface.py`, `tests/test_achat_tokens.py`, `docs/tasks/spec-authority.md`, `tests/test_spec_authority.py`), so the check needs its subject scoped — the state root and the key-bearing files — before it is written | `spec_specialist` + `itso` | the commit that writes the scan, or `T2a-2`'s wording of `R-OG-8.7` |
| `RS-65` | Two sentences in force are not the check anyone can implement: `D-32`/`RD-16`/`R-OG-9.1` say the three environment names are "each literal-`1` only" while `ORCHESTRATOR_GUI_BIND` admits `127.0.0.1` (`gate.py:246-256`; measured `BIND=1` → exit 1), and `R-OG-4.9` asks for "exactly one `WARNING`" on a refusal whose own `*Check:*` measures **zero**. The code follows the check in both cases, so no gap exists in the served tier | `spec_specialist` | `T2a-2`'s authority write, which corrects both sentences |
| `RS-66` | `RS-26`'s class list mis-names `431`: the tier's cap fires at `MAX_HEADER_COUNT = 40`, long before the library's `100`, and its `431` goes through `_send` with the five headers and no banner. The classes that carry none of the five are `400`, `414`, `501`, `505` — all re-measured at `3644d46`. Appended correction to `RS-26`; the row's property (not "every response") stands | `developer` + `itso` | the commit that routes the library's `send_error` through `_send`, or a wording correction that names the four classes |
| `RS-67` | The CSP literal is attributed to `T1` by `D-31` and `RD-15`, but `git log -S 'R-A-50'` names `2621e1b` (`T2a-1`), and `T1`'s component text carries **no** CSP or header clause — so `T1`'s predicate could not have reddened if the literal were absent. The literal itself is byte-equal to the authority's and served on every routed status, so this is a record defect | `spec_specialist` | `T2a-2`/`T3`, which either add the clause to the component text or correct the attribution |
| `RS-68` | The task note's `§9` register says "**No rule-8 reservation was taken this cycle**" (`docs/tasks/orchestrator-gui.md:366`) against `56` `RD` and `61` `RS` rows in this carrier, and its `§11` census tail reads "reader `17` since section 13 … server `29`" where `HEAD` measures `21` and `33`. Neither is in the note's own list of declared-false sections, so the debt list under-reports itself | `documentalist` | `W10`, with `§14`/`§15` (`RD-56`) and the whole-section revision `RS-24` owns |
| `RS-69` | `CHANGELOG.md`'s header still reads "**Not in force:** the component specification `spec/orchestrator_gui.spec` was withdrawn at `bf2a923` … none of them is a current requirement", while its `[Unreleased]` `Added` bullet (`:1125-1144`) sources this landing from that spec at v2.1 §14 and the file exists at `HEAD` (`cc62a748…`/549). One of the two is wrong and the file cannot be read as one statement | `documentalist` | `W10`/`T3`, which corrects the header or the bullet; `RS-24` names the notice |
| `RS-70` | Re-pin drift in the record: `RD-17` and `D-33` cite `transcripts.py:61`, measured `:62`; and `delivery.py:64` is the docstring carrying the **stale** `spec/acpgen_and_monitor.spec` path, while `V4`'s citation sits at `:68`. Extends `RS-22` | `spec_specialist` | the next edit of `orchestration/delivery.py` or `orchestration/transcripts.py`, or `T2a-2` |
| `RS-71` | `T1`'s gate row omits the authority pair the `AGENTS.md` re-pin procedure asks for on **every** `spec/` write — `6a43e5a8…`/`3753` at `57833b4`, measured there and unchanged from its parent, present only in the plan-review row — and "six spec tests" is unenumerated. Measured, the six are `test_spec_blob_pin` `28`, `test_spec_truthup` `54`, `test_spec_authority` `6`, `test_web_ownership` `8`, `test_achat_web_spec` `19`, `test_orchestration_component_version` `20` → `Ran 135`, `OK`, `skipped=0` | `spec_specialist` | the appended gate row at the next `spec/` write, or `T2a-2` |

`RS-28` is **restated with two more measurements**: a second `ConsoleServer` on an already-bound loopback port succeeds (`SO_REUSEADDR`), and a request carrying **two** `Host` headers is answered `200` on the first (`RFC 7230 §5.4` asks for `400`). Both measured by the `itso` at `d631d01`; owner and reopen condition unchanged.

**Local numbering of the review's seats** maps onto the rows above: `architect` `RS-16/17/18` → `RS-16/17/18`; `itso` `RS-16` (KEV) → `RS-19`; `spec_specialist` `RS-16/17` → `RS-21/22`; `analyst` `RS-16/17` → `RS-20` (cut line) and closed in the plan text (one carrier per item); `developer` `RS-16` → closed by `RD-16`; `product_designer` `RS-16`…`RS-19` → `RS-23` and the design rows of `RS-04`; `dba_dwh_specialist` `RS-16/17` → closed by `RD-18`, `D-35` and `D-37`; `tester` `RS-16`…`RS-19` → `RS-23` (checklist), `RS-24` (documentation) and closed in the plan text by `D-41`, `D-42`; `documentalist` `RS-16`…`RS-19` → `RS-24`. The review of the third fix adds: `tester` `TS-7-01`…`TS-7-05` → `RS-52`, `RS-53`, `RS-54`, `RS-55` and `RS-56`, `TS-7-06` → `RD-52`, `TS-7-07` → `RS-57`; `itso` `ISO-7-01` (with `TS-7-05`) → `RS-56`, `ISO-7-02` → `RS-58` (with `RD-54`), `ISO-7-03` → `RS-59`, `ISO-7-04` and `ISO-7-08` → `RS-28` restated, `ISO-7-05` → `RS-60`, `ISO-7-06` → `RS-35`/`RS-36`/`RS-48`, `ISO-7-07` → `RS-61`.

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
| review | `b91c537` | none taken from the operator: `L1` is **returned to implement** on four blocking findings (`RD-24`) and the four closures are recorded as reservations `RS-26`…`RS-31`; no gate is claimed green | §1 `RD-24`…`RD-27`, §2 `RS-26`…`RS-31`, §6 |
| implement (fix) | `3c874a8`, then this record commit | none taken from the operator: the four findings the review returned are closed in one commit; `T2a-2`, `T2b-2`, `W2`…`W11` still return with `RS-20` (`RD-23`); `RS-27` closes and `RS-26`, `RS-28`…`RS-31` stand | §1 `RD-28`…`RD-31`, §7 |
| review (fix) | this record commit | none taken from the operator: the four findings of the first review are **closed and falsifiable**, and `L1` is **returned to implement a second time** on four new blocking findings (`RD-32`) — one defect on the error path and three checks that cannot fail; `RS-26`, `RS-30` and `RS-31` stand, `RS-32`…`RS-38` are added, no gate is claimed green | §1 `RD-32`…`RD-35`, §2 `RS-32`…`RS-38`, §8 |
| implement (fix 2) | `d46cd40`, then this record commit | none taken from the operator: `TS-5-01`…`TS-5-04` are closed in one code commit, `RS-34` closes and `RS-39`…`RS-41` are added; `T2a-2`, `T2b-2`, `W2`…`W11` still return with `RS-20` (`RD-23`); no specification byte is written, so no gate row is owed and no gate is claimed green | §1 `RD-36`…`RD-38`, §2 `RS-39`…`RS-41`, §9 |
| review (fix 2) | this record commit | none taken from the operator: the four findings of the second review are **closed and falsifiable**, and `L1` is **returned to implement a third time** (`RD-39`) on four blocking findings — one defect on the reader's command line, of the class this commit removed from the server, and three checks that cannot fail for a stated limb; `RS-42`…`RS-48` are added, `RD-40` records the eight non-blocking findings, and no gate is claimed green | §1 `RD-39`…`RD-41`, §2 `RS-42`…`RS-48`, §10 |
| implement (fix 3) | `9478b21`, `f14f4d9`, then this record commit | none taken from the operator: the four findings `RD-39` returned are closed in one code commit — the reader's command line made total (`RD-42`), the escaping item extended to every printed field and to `quote=True` (`RD-43`), the two no-path limbs re-planted with root-carrying texts (`RD-44`), and the bind plants' target locked (`RD-45`); `RS-49`…`RS-51` are added; `T2a-2`, `T2b-2`, `W2`…`W11` still return with `RS-20` (`RD-23`); no specification byte is written, so no gate row is owed and no gate is claimed green | §1 `RD-42`…`RD-46`, §2 `RS-49`…`RS-51`, §11 |
| review (fix 3) | this record commit | none taken from the operator: the four findings of the third review are **closed and falsifiable** — eight plants measured here, 26 by the `tester`, the pre-fix defect reproduced by the `itso` — and `L1` is **not returned a fourth time** (`RD-51`). The increment is accepted with conditions: seven `TS-7-*` and eight `ISO-7-*` findings, all advisory or Low/Info, are recorded as `RS-52`…`RS-61` with owners and reopen conditions, `RS-28` is restated with two more measurements, `RD-52` corrects a carrier figure forward, `RD-54` corrects `RS-39`'s premise, `RD-53` records this step's own assignment error, and no gate is claimed green | §1 `RD-51`…`RD-56`, §2 `RS-52`…`RS-61`, §12 |
| validate | this record commit | none taken from the operator: read-only at `3644d46`, four independent seats plus this one, and **`L1` validated for the approved scope** — nine criteria `Pass`, six `Partial`, one `Not Tested`, two disclosed gaps, no `Fail` against the served code (§13.2). `RS-62`…`RS-71` are added, `RD-58`…`RD-61` correct the record forward, `T2a-2`, `T2b-2`, `W2`…`W11` still return with `RS-20` (`RD-23`); no gate is claimed green and the ITSO verdict stays `WITHHELD` at `47d2e0b8…`/`3964` (`RS-14`) | §1 `RD-57`…`RD-61`, §2 `RS-62`…`RS-71`, §13 |

Measured at the review of the third fix, same interpreter, same cwd, same skip set ∅, exit 0: the landing's four modules (`test_web_gate`, `test_web_reader`, `test_web_server`, `test_orchestration_module_manifest`) `Ran 77 tests, OK`, `8.921 s`, items per module `16`/`21`/`33`/`7`; the plan's eleven guard modules `Ran 232 tests, OK`, `43.794 s`; the full suite `Ran 1648 tests, OK (skipped=11)`, `87.820 s`. The `tester` measured `8.054 s` / `47.603 s` / `83.449 s` and the `itso` `8.054 s` / `49.545 s`; counts and skip set agree across the three seats and only wall-clock differs (`RD-41`). Eight plants were applied to a copy outside the worktree and each reddened the item that names it (§12.2). Nothing wider is claimed.

Measured at this record's commit, `.venv/Scripts/python.exe -B`, cwd `tests/`, skip set ∅: the plan's eleven guard modules `Ran 232 tests, OK`, exit 0, 38.236 s; the four modules this landing adds `Ran 53 tests, OK`; the full suite `Ran 1624 tests, OK (skipped=11)`, exit 0, 69.942 s. CPython 3.14.10, `sqlite3` 3.50.4. Nothing wider is claimed: no rendered surface, no POSIX mode, no SIGTERM delivery, no image and no provider probe.

Re-measured at `3c874a8`, same interpreter, same cwd, same skip set ∅: the plan's eleven guard modules `Ran 232 tests, OK`, exit 0, 41.153 s; the landing's four modules (`test_web_gate`, `test_web_reader`, `test_web_server`, `test_orchestration_module_manifest`) `Ran 63 tests, OK`, items per module `16`/`16`/`24`/`7` against `13`/`13`/`20`/`7` at the reviewed commit; the full suite `Ran 1634 tests, OK (skipped=11)`, exit 0, 75.657 s. The ten new items are §7's.

Measured at `d46cd40`, same interpreter, same cwd, same skip set ∅: the plan's eleven guard modules `Ran 232 tests, OK`, exit 0, 41.879 s; the landing's four modules `Ran 69 tests, OK`, 5.530 s, items per module `16`/`17`/`29`/`7`; the full suite `Ran 1640 tests, OK (skipped=11)`, exit 0, 77.221 s. The six new items are §9's, one of them in `test_web_reader.py`. Nothing wider is claimed.

Measured at the review of the second fix, same interpreter, same cwd, same skip set ∅: the landing's four modules `Ran 69 tests, OK`, 6.296 s, items per module `16`/`17`/`29`/`7`; the plan's eleven guard modules `Ran 232 tests, OK`, 47.655 s; the full suite `Ran 1640 tests, OK (skipped=11)`, exit 0, 79.370 s. The `tester` measured `6.739 s` / `42.675 s` / `77.550 s` and the `itso` `6.018 s` / `48.903 s` / `80.086 s`; the counts and the skip set agree across the three seats and only wall-clock differs (`RD-41`). Nothing wider is claimed.

Measured at `9478b21`, same interpreter, same cwd, same skip set ∅: the landing's four modules `Ran 76 tests, OK`, `7.278 s`, items per module `16`/`20`/`33`/`7` (`test_web_gate`/`test_web_reader`/`test_web_server`/`test_orchestration_module_manifest`); the plan's eleven guard modules `Ran 232 tests, OK`, exit 0, `44.060 s`; the full suite `Ran 1647 tests, OK (skipped=11)`, exit 0, `75.616 s`. The seven new items are this fix's: `RD-42`'s three in `test_web_reader.py`, and in `test_web_server.py` `RD-43`'s three and `RD-45`'s one — `RD-44` extends two existing items in place rather than adding one.

Measured at `f14f4d9`, same interpreter, same cwd, same skip set ∅: the landing's four modules `Ran 77 tests, OK`, `5.925 s`, items per module `16`/`21`/`33`/`7`; the plan's eleven guard modules `Ran 232 tests, OK`, exit 0, `43.925 s`; the full suite `Ran 1648 tests, OK (skipped=11)`, exit 0, `80.241 s`. The eighth item is `RD-47`'s; `RD-49`'s item is reworked in place. Nothing wider is claimed. Nothing wider is claimed: no rendered surface, no POSIX mode, no SIGTERM delivery, no image, no provider probe, no mutation tool (each plant is in-item, `RD-38`) and no coverage measurement.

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
| implement (fix 2, read-only) | `d46cd40` | `spec/orchestrator_gui.spec` | `cc62a748…dd18f` | 549 | unchanged; no write, so no gate row is owed |
| implement (fix 2, read-only) | `d46cd40` | `old_spec/acpgen_and_monitor.spec` | `47d2e0b8…df323` | 3964 | unchanged; ITSO `WITHHELD` (`RS-14`) |
| review (fix 2, read-only) | `d46cd40` | `spec/orchestrator_gui.spec` | `cc62a748…dd18f` | 549 | unchanged; no write, so no gate row is owed |
| review (fix 2, read-only) | `d46cd40` | `old_spec/acpgen_and_monitor.spec` | `47d2e0b8…df323` | 3964 | unchanged; ITSO `WITHHELD` at the blob (`RS-14`), environment reservations refined as `RS-48` |
| implement (fix 3, read-only) | `9478b21` | `spec/orchestrator_gui.spec` | `cc62a748…dd18f` | 549 | unchanged; no write, so no gate row is owed |
| implement (fix 3, read-only) | `9478b21` | `old_spec/acpgen_and_monitor.spec` | `47d2e0b8…df323` | 3964 | unchanged; ITSO `WITHHELD` at the blob (`RS-14`), so nothing here revives an earlier verdict |
| review (fix 3, read-only) | `d631d01` | `spec/orchestrator_gui.spec` | `cc62a748…dd18f` | 549 | unchanged; no write, so no gate row is owed |
| review (fix 3, read-only) | `d631d01` | `old_spec/acpgen_and_monitor.spec` | `47d2e0b8…df323` | 3964 | unchanged; ITSO `WITHHELD` at the blob (`RS-14`), environment refinements `RS-35`/`RS-36`/`RS-48` restated |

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

## 7. The fix commit `3c874a8`: the four findings, closed

One commit, three modules and three test modules. No specification write, so no gate row and no re-pin is owed; the component blob stays `cc62a748…dd18f`/549 and the authority stays `47d2e0b8…df323`/3964, so the ITSO verdict remains `WITHHELD` at that blob (`RS-14`) and nothing here revives an earlier one.

| Finding | Closed by | Evidence measured here |
| --- | --- | --- |
| `TS-4-01` (`R-A-50`/`R-A-51`) | `tests/test_web_server.py`: the five names and values are literal in the test, written from the authority; compared on `200`, both `403`s, `404` and a real `405`; any name outside the five plus `Content-Type`, `Content-Length`, `Date` and `Allow` reddens; `server.CSP_LITERAL` is pinned equal to the test's `R-A-50` literal | the set comparison is green on all five statuses and **reddens** on a dropped `Referrer-Policy`, on an added `Access-Control-Allow-Origin`, and on the module's own list read from `server.HEADERS` — the defect the review named |
| `TS-4-02` (`F10`, `F12`, `R-OG-4.7`) | `tests/test_web_gate.py`, `tests/test_web_reader.py`: a magic-carrying 8720-byte `-journal` sidecar and a `BEGIN EXCLUSIVE` writer past `busy_timeout`, each with the released store as its control; `gate.hot_journal`, `gate.StateLocked`, `reader.REFUSAL_HOT_JOURNAL`, `reader.REFUSAL_LOCKED` | a hot-journaled store is `UNMEASURED` with its own reason and refused by the opener **before the open** (`RD-27`); a held store is refused as locked and never as unstamped, in 0.25 s against 15.0 s before; the lock fixture moves no byte; both checks redden when the predicate is blinded |
| `TS-4-03` (`R-A-51`, `RD-26`) | `orchestration/web/server.py`: `ConsoleHandler.send_response` sends the status line and `Date` alone | `Server` and `X-Powered-By` are absent on four statuses and from the raw header block; the check reddens when the base class's `send_response` is restored |
| `ISO-4-02` | `orchestration/web/server.py`: `sqlite3.Error` joins the catch tuple, `_masked()` prints no SQLite text | on a file stamped with the console `application_id` and carrying no schema: `503`, the fixed body, the five headers, exactly one stderr line naming no path, no traceback — and the same harness serves `200` once the store has a schema. Reddens on the pre-fix tuple |

**What this commit does not close.** `RS-26` (the library's own `400`/`414`/`431`/`501`/`505` classes carry no headers), `RS-28` (a second bind succeeds on this host), `RS-29` (the per-request stdout line echoes the raw target), `RS-30` (`mode=ro` unasserted, the zero-`recover=True` scan absent, clean-shutdown exit 0 untested, no planted external `<script src>`, a self-referential differential) and `RS-31` (the accessibility set's home, and `R-OG-4.5`'s `W2` limb). Each keeps its owner and its reopen condition; none is waived here.

**Documentation owed and handed, not written elsewhere.** The task note carries this commit as its section 12 and its section 11 rows are corrected for `TS-4-12`; `CHANGELOG.md`'s existing `Added` bullet for the read tier is amended rather than duplicated, because the tier is still unreleased. No version document is written: the approved plan cuts no version this cycle (`RD-23`), so `docs/releases/vX.Y.Z.md` is not owed here and no Documentalist input is invented for it.

## 8. The review of the fix at `3c874a8`: four findings returned

Read-only step: the worktree was clean when it started (`b960fa3`) and clean when it ended, and nothing under `spec/`, `old_spec/`, `orchestration/`, `acpgen/`, `tests/`, `agents/`, `docs/design/` or `CHANGELOG.md` was written. Two independent seats contributed at `3c874a8` (the code is byte-identical to `HEAD`, `git diff 3c874a8..HEAD -- orchestration tests` empty): `tester` (acceptance verification) and `itso` (security review). Their contributions are returned in this step's Markdown and are owed to the task-note owner at the next landing.

### 8.1 The verdict of this step

| Dimension | Verdict | On what |
| --- | --- | --- |
| verification (`tester`) | **accept with conditions**, no blocking finding | the four closures of the first review reproduce and every planted defect reddens; six conditions (`C1`…`C6`), all additive test work, four of them already carried by `RS-30`/`RS-31`; no acceptance-cell item *fails* on behaviour |
| security (`itso`) | **reservations only** at `3c874a8`; the verdict at the authority blob stays **`WITHHELD`** (`RS-14`) | `ISO-4-01` re-verified (`TRACE` → `501` with no CSP and no banner), `ISO-4-02` **closed by reproduction**, and `ISO-4-03`…`ISO-4-08` new; nothing revives an earlier verdict |
| data | unchanged from §6.1: `F10`–`F13`, the lock instrument and the seeder hold; the paired `recover=True` control creates exactly one lock on a copy | this seat re-ran the lock fixture and the crawler's invariance |
| review (this seat) | **reject**: four blocking findings | `L1` is returned to implement a second time (`RD-32`). The four findings of the first review are closed; what fails is one defect on the error path and three checks that cannot fail |

### 8.2 The four blocking findings

| # | Where | What is wrong | What closes it |
| --- | --- | --- | --- |
| `TS-5-01` (= `ISO-4-03`) | `orchestration/web/server.py:128,214`; `R-OG-4.7`, `R-OG-8.4`, `R-OG-9` | a store stamped with the console `application_id` whose `runs` table lacks a column measures `DEGRADED`, is admitted, and `render_page` raises `IndexError` on `run['kind']`. Measured here on such a store: the client receives **`RemoteDisconnected` — no status line at all** — and stderr carries **33 lines**, a `Traceback`, and the local path `…\orchestration\web\server.py`. The catch tuple enumerates classes, so the next subclass wins again: this is `ISO-4-02`'s defect class surviving its own fix | make the error path **total** (`RD-33`): catch by outcome and override the library's `handle_error`, so no class reaches the default printer; add a drifted-schema fixture asserting `503`, the five headers, exactly one `warning` line naming no path, and a planted `IndexError` that reddens it |
| `TS-5-02` | `tests/test_web_server.py:304`; `RS-27`'s closure | the masking limb of the `ISO-4-02` closure **cannot fail**: with `_masked` demoted to `str(error)` all 24 server items stay green, because the fixture's SQLite text is `no such table: runs` and carries no path, so "the line names no path" is satisfied by the unmasked text too | a fixture whose error text carries the root — `sqlite3.OperationalError(str(root / "state.sqlite3"))` planted through `_body` is enough — asserting the line names neither the root nor `state.sqlite3`; the demoted `_masked` reddens it |
| `TS-5-03` | `tests/test_web_server.py` (no item reads `_escape`); `R-OG-4.6` | `html.escape` is the page's only injection defence behind the CSP, and **nothing locks it**: with `server._escape` replaced by the identity function, all 24 server items stay green. The behaviour is correct today — planted `<script>alert(1)</script>` and `<img src=x onerror=alert(1)>` store values come out as `&lt;script&gt;…` / `&lt;img …&gt;`, measured by this seat and independently by the `itso` — but a one-line regression would ship a cross-site scripting path with a green suite | one item planting a hostile `runs.kind` and `runs.id` and asserting the escaped form is present and the raw tag absent; the identity-`_escape` plant must redden it |
| `TS-5-04` | `docs/tasks/orchestrator-gui.md` §12.2; `RD-29` | the timing claim does not reproduce: "measured 15.0 s against the pre-fix gate and 0.25 s against this one" reads **0.78 s** at the shipped 250 ms budget and **7.46 s** with the library's 5 s default restored, measured here on a seeded root with a `BEGIN EXCLUSIVE` writer (the `tester` measured `0.78 s`/`7.49 s` independently). The property holds — a bounded, roughly ten-times shorter wait — but both absolutes are overstated by about 3× in a row that says "measured" | correct the two figures in the note and in `RD-29`, or state the ratio and the budget instead of two wall-clock absolutes |

### 8.3 What the fix does close

Measured by this seat at `3c874a8`, not read off the note:

| First-review finding | Closed by | Evidence |
| --- | --- | --- |
| `TS-4-01` | the five names and values are literals in `tests/test_web_server.py`, compared on `200`, both `403`s, `404` and a real `405` (`POST` carrying the page's own `Origin`), with a sixth-header prohibition and two plants | the literals match `R-A-50`/`R-A-51` in the authority byte for byte; dropping `X-Frame-Options`, adding `Access-Control-Allow-Origin: *`, replacing the served CSP with `default-src 'none'` and restoring `server.HEADERS` as the oracle each redden 8 items |
| `TS-4-02` | `F10`: an 8720-byte sidecar carrying SQLite's journal magic is `UNMEASURED` with its own reason and refused by the opener **before** the connect; `F12`: a `BEGIN EXCLUSIVE` writer past `busy_timeout` is refused as *locked* and never as unstamped; both paired with the released store, and the lock fixture moves no byte | each refusal reddens when its predicate is blinded; blinding `is_locked` reddens the *distinguishing* assertion, which is what the finding asked for |
| `TS-4-03` | `ConsoleHandler.send_response` sends the status line and `Date` only | `Server` and `X-Powered-By` are absent from four statuses and from the raw header block, and absent from the library's own `501` too; restoring the base class's `send_response` reddens 13 items |
| `ISO-4-02` | `sqlite3.Error` joins the catch tuple and `_masked()` prints no SQLite text | on a stamped store with no schema: `503`, the fixed body, the five headers, exactly one stderr line, no traceback — and the same harness answers `200` once the store has a schema. Removing `sqlite3.Error` from the tuple reddens exactly the one item. **But** the masking limb is `TS-5-02` |

### 8.4 Measurements of this step

`.venv/Scripts/python.exe -B`, cwd `tests/`, CPython 3.14.10, `sqlite3` 3.50.4, skip set ∅: the landing's four modules `Ran 63 tests, OK` (16/16/24/7, 4.962 s); the plan's eleven guard modules `Ran 232 tests, OK` (48.233 s); the full suite `Ran 1634 tests, OK (skipped=11)` (86.545 s). The three counts agree with §4 and with the implement step's figures; only wall-clock differs. Nothing wider is claimed: no rendered surface, no POSIX mode, no SIGTERM delivery, no image, no provider probe, no mutation tool and no coverage measurement.

### 8.5 What stays open

`RS-26` (the library's own classes carry no headers, re-measured), `RS-28` (a second bind succeeds), `RS-29` (the raw target on stdout), `RS-30` (extended: `mode=ro` and the write-refusal limb unasserted, `serve()` unexercised so the banner check and clean-shutdown exit `0` cannot fail, no planted external asset, `431`/`Allow`/foreign-port limbs missing, a self-referential differential), `RS-31`, and the new `RS-32`…`RS-38` — including the two that matter beyond the landing: the MCP mirrors still write until `W2` (`RS-33`) and the dependency register is wrong about the environment (`RS-35`), with the CISA KEV feed **unconsulted** (`RS-36`), so this step makes no "no KEV entry in scope" claim. No risk acceptance is signed, `RD-03`'s "no fix" premise is corrected rather than waived, and the `WITHHELD` verdict stays at the authority blob.

### 8.6 Documentation owed, and not written elsewhere

The task note's next section owes this review's verdict, the four findings, the six tester conditions and the corrected `§12.2` figures; that section is handed to the note owner with this record rather than written here (`RS-24`'s shape). No version document: the plan cuts no version this cycle (`RD-23`). `CHANGELOG.md` is untouched by this step — the read tier is still unreleased and its bullet already exists.

## 9. The second fix at `d46cd40`: four findings returned, closed

One code commit and one record commit, two modules (`orchestration/web/server.py`,
`orchestration/web/reader.py`) and two test modules (`tests/test_web_server.py`,
`tests/test_web_reader.py`). No specification byte was written, so no gate row and
no re-pin is owed; the component blob stays `cc62a748…dd18f`/549 and the authority
stays `47d2e0b8…df323`/3964, so the ITSO verdict remains `WITHHELD` at that blob
(`RS-14`) and nothing here revives an earlier one.

### 9.1 The four findings

| # | Closed by | Evidence measured here |
| --- | --- | --- |
| `TS-5-01` (also `ISO-4-03`) | `server.READ_FAILURES = (Exception,)` catches the read by outcome; `ConsoleServer.handle_error` replaces `socketserver`'s traceback printer; `reader.masked` prints a class name and never a text | a console-stamped store whose `runs` table has `id` and `created` and no `kind` answers `503`, the fixed body, the five headers and **exactly one** `warning …(IndexError)` line with no `Traceback` and no path; against the same fixture at `3c874a8`'s `server.py` the same item fails with `RemoteDisconnected` — the review's reproduction, re-measured |
| `TS-5-02` | the fixture raises `sqlite3.OperationalError` whose text **is** the state file's absolute path; the line must name neither the root nor `state.sqlite3` | green under `masked()`, and the item's own control — `masked` demoted to `str` — puts `state.sqlite3` back on the line, so the check can fail |
| `TS-5-03` | a seeded store carries `<script>alert(1)</script>` as `runs.id` and `<img src=x onerror=alert(1)>` as `runs.kind`; the page must carry both escaped forms and neither raw tag | green as delivered; the control replaces `_escape` with the identity function and both raw tags return, so the check can fail |
| `TS-5-04` | the note's `§12.2` bullet and `RD-29` state the budget and the ratio, with the measured figures | a seeded root held by a `BEGIN EXCLUSIVE` writer, `gate.measure(root)` timed end to end: `0.77 s` at `gate.BUSY_TIMEOUT_SECONDS = 0.25` and `7.49 s` with `5.0` restored; the released store measures `DEGRADED` again. `0.78 s`/`7.46 s` measured by the review and `0.78 s`/`7.49 s` by the `tester` agree within harness noise |

`RS-34` closes with the same commit (`RD-36`): the mask is one function in
`reader.py`, the reader's CLI line uses it, and a planted `OSError` carrying the
state path is masked, with its demotion as the control.

### 9.2 Measurements of this step

`.venv/Scripts/python.exe -B`, cwd `tests/`, CPython `3.14.10`, `sqlite3` `3.50.4`,
skip set ∅: the landing's four modules `Ran 69 tests, OK` (16/17/29/7, 5.530 s);
the plan's eleven guard modules `Ran 232 tests, OK` (41.879 s); the full suite
`Ran 1640 tests, OK (skipped=11)` (77.221 s). Nothing wider is claimed: no rendered
surface, no POSIX mode, no SIGTERM delivery, no image, no provider probe, no
mutation run and no coverage measurement.

The end-to-end recipe the note prints was run as written: a drifted store built by
the note's own command, `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1`, one `GET /` →
`503`, the five headers, `The console state is unavailable.`, and stderr carrying
exactly `warning the console state could not be read (IndexError)`.

### 9.3 What stays open

`RS-26` (the library's own error classes carry no headers), `RS-28` (a second bind
succeeds), `RS-29` (the raw target on stdout), `RS-30` (`mode=ro` and the
write-refusal limb unasserted, `serve()` unexercised, no planted external asset,
`431`/`Allow`/foreign-port limbs missing, a self-referential differential), `RS-31`,
`RS-32` (protocol-relative subresource invisible to the crawl), `RS-33` (the four
MCP mirrors still write until `W2`), `RS-35` (the dependency register), `RS-36` (the
CISA KEV feed unconsulted — this step makes no "no KEV entry" claim either),
`RS-37` (`F1`…`F13` unenumerated) and `RS-38` (`mode=ro` unasserted), plus the new
`RS-39` (a `WorkflowError`'s own sentence is printed verbatim), `RS-40`
(`handle_error` sends no status line) and `RS-41` (the escaping fixture plants
through raw SQL, bypassing the writer). No risk acceptance is signed and the
`WITHHELD` verdict stays at the authority blob.

### 9.4 Documentation handed, and not written elsewhere

The task note carries this commit as its **section 13**, and its `§11` count row
(`29`/`17`) and `§12.2` timing bullet are corrected there rather than here
(`RS-24`'s shape: the carrier hands, the note owner writes). No version document:
the plan cuts no version this cycle (`RD-23`), so `docs/releases/vX.Y.Z.md` is not
in the approved plan and no Documentalist input is invented for it. `CHANGELOG.md`
is untouched: its existing `Added` bullet already claims "a schema it cannot parse
— is refused closed with one fixed `503` body and one masked stderr line", which
this commit makes true rather than amends.

## 10. The review of the second fix at `d46cd40`: four findings returned

Read-only step: the worktree was clean at `b595f31` when it started and clean when it
ended apart from this record and the review record, and nothing under `spec/`,
`old_spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`,
`docs/design/` or `CHANGELOG.md` was written. Two independent seats contributed at
`d46cd40` — `tester` (acceptance verification, verdict **reject**) and `itso`
(security review, **accept with conditions** on the code, `WITHHELD` on the
environment) — and the commit the code was reviewed at is byte-identical to `HEAD`
for `orchestration/` and `tests/` (`git diff d46cd40..HEAD` touches `docs/` only).
Their contributions are returned verbatim in
[`docs/plans/orchestrator-gui-v3-review.md`](../plans/orchestrator-gui-v3-review.md)
§7 and §8, for the task-note owner.

### 10.1 The verdict of this step

| Dimension | Verdict | On what |
| --- | --- | --- |
| verification (`tester`) | **reject**, one blocking defect and six conditions | `TS-6-01`: the reader's CLI keeps the enumerated catch tuple and prints a 25-line traceback naming local paths on the drifted store the note's own recipe builds; conditions `TS-6-02`…`TS-6-09`, all additive |
| security (`itso`) | **accept with conditions** on the code; **`WITHHELD`** on the environment (`RS-35`, `RS-36`) | four low findings (`ISO-5-01`…`ISO-5-04`), no fail-closed property weakened, the escape harder than before; `pip` 26.2.1, `setuptools` 84.2.1 and the refused KEV catalogue withhold the environment limb in `prod` only |
| data | unchanged from §6.1 and §8.1: `F10`–`F13`, the lock instrument and the seeder hold | this seat re-ran the invariance items and the paired `recover=True` control |
| review (this seat) | **reject**: four blocking findings | `L1` returned to implement a third time (`RD-39`). The four findings of the second review are **closed and falsifiable**; what fails is the increment's reach — the same defect class on the twin surface, and three checks that cannot fail for a limb they claim |

### 10.2 The four blocking findings

| # | Where | What is wrong | What closes it |
| --- | --- | --- | --- |
| `TS-6-01` | `orchestration/web/reader.py:247–249` | the enumerated catch tuple `(WorkflowError, sqlite3.Error, OSError)` survives on the read tier's other surface, so a `IndexError` from `views.runs_text` escapes to `sys.excepthook`: measured on the console-stamped store whose `runs` table has no `kind`, the CLI prints **25 non-empty lines**, a `Traceback`, and five lines naming `C:\DEV\AcpGenerator` — no `Error: ` line at all, `masked()` never reached. The `masked(exc)` call site is inside the hunk this commit edited | catch by outcome there too (a `READ_FAILURES`-style seam in `reader.py`), plus one item driving the drifted fixture through `reader.main` asserting exit `1`, one `Error: ` line, no `Traceback`, no root, with the narrowed tuple as its control |
| `TS-6-03` + `ISO-5-01` | `tests/test_web_server.py:482–500`; `orchestration/web/server.py:112,128–131` | the escaping item locks `html.escape` for two of the six values the page prints and not its `quote=True`: measured, removing `_escape` from `runs.created` alone leaves **29/29 green**, and `quote=False` leaves the escaping item green | extend the item to every printed store field and to a value carrying `"`/`'`, so the identity plant reddens per field and `quote=False` reddens the quote limb |
| `TS-6-04` | `tests/test_web_server.py:399–401`, `:462–465` | two "the line names no path" limbs plant errors whose text carries no path (`No item with that key`, `planted`), so with `masked` demoted they redden on the class-name limb only — the property they name is unproven by them | give each plant a text carrying the root (the `sqlite3.OperationalError(str(root / …))` idiom already in the same class) |
| `TS-6-06` | `tests/test_web_server.py:551,575` | the two plants `RD-37` retargeted to `ConsoleServer` are not themselves locked: reverting both to `HTTPServer` leaves `StartupTests` **7/7 green** — the plant intercepts nothing and stays green, the `D-42` class `RD-37` was written to avoid | assert the interception (`wraps=` plus `assert_called_once()` on the positive-control path), or ban the `HTTPServer` alias in `server.py` by static scan |

### 10.3 What this review confirms closed, measured here

Each of the four findings of §8 is closed and each plant reddens the item that names
it: the drifted schema answers `503` with the fixed body, the five headers and one
masked line (and `RemoteDisconnected` under the pre-fix catch list); the mask
demoted to `str` puts the state path back on the line; the identity `_escape` puts
both raw tags back on the page; and reverting `build_server` to the library
`HTTPServer` reddens the outside-dispatch item with 34 stderr lines including a
`Traceback` and the local module path. The note's §13.3 recipe was run as written
and reproduces: `503`, the five headers byte for byte, and the read line
`warning the console state could not be read (IndexError)` with no traceback.

### 10.4 What stays open

`RS-26` (the library's own classes carry no headers), `RS-28` (a second bind
succeeds), `RS-29` (the raw target on stdout), `RS-30` (`mode=ro` and the
write-refusal limb unasserted, `serve()` unexercised, no planted external asset,
`431`/`Allow`/foreign-port limbs missing, a self-referential differential), `RS-31`,
`RS-32` (protocol-relative subresource invisible to the crawl), `RS-33` (the four
MCP mirrors still write until `W2`), `RS-35` (the dependency register), `RS-36` (the
CISA KEV feed unconsulted — this step makes no "no KEV entry" claim), `RS-37`
(`F1`…`F13` unenumerated), `RS-38` (`mode=ro` unasserted), `RS-39` (a
`WorkflowError`'s own sentence printed verbatim, re-measured as a latent forging
channel), `RS-40` (`handle_error` sends no status line), `RS-41` (its premise
corrected by `RS-44`), and the new `RS-42`…`RS-48`. No risk acceptance is signed and
the `WITHHELD` verdict stays at the authority blob.

### 10.5 Documentation handed, and not written elsewhere

The note's **section 14** owes this review's verdict, the four blocking findings and
the eight conditions; the review record carries the two seats' contributions
verbatim for that purpose (`RS-24`'s shape: the carrier hands, the note owner
writes). The note's `§13.4` counts are re-derived here and stand (`69` = `16`/`17`/
`29`/`7`, `232`, `1640` `skipped=11`); the two wordings owed are `RS-44`'s premise
and `RS-45`'s "exactly". No version document: the plan cuts no version this cycle
(`RD-23`). `CHANGELOG.md` is untouched — the read tier is still unreleased and its
`Added` bullet already claims the behaviour this landing makes true.

## 11. The third fix at `9478b21`: four findings returned, closed

One code commit and one record commit, one module (`orchestration/web/reader.py`)
and two test modules (`tests/test_web_server.py`, `tests/test_web_reader.py`).
`orchestration/web/server.py` is read and **not** written: the three findings
that named it were defects of the checks that watch it, so the fix is in the
tests. No specification byte was written, so no gate row and no re-pin is owed;
the component blob stays
`cc62a748…dd18f`/549 and the authority stays `47d2e0b8…df323`/3964, the ITSO
verdict remains `WITHHELD` at that blob (`RS-14`), and nothing here revives an
earlier verdict.

### 11.1 The four findings, and what closed each

| # | Closed by | Evidence measured here |
| --- | --- | --- |
| `TS-6-01` | `reader.READ_FAILURES = (Exception,)` replaces the enumerated tuple in the command line's `except`, with the module docstring stating the totality (`RD-42`); `tests/test_web_reader.py` gains `CliErrorPathTests`, four items: the drifted store through `reader.main`, the no-path item planted with an `IndexError` whose text is the state file's path (`RD-47`), its narrowed-tuple control, and the CLI in a subprocess | on the drifted store the CLI's old tuple prints **25 non-empty stderr lines**, a `Traceback` and the module's local path — reproduced here at `d46cd40`, `returncode 1`, `stdout` empty. With this commit: exit `1`, `stdout` empty, exactly one `Error: the console state could not be read (IndexError)` line, no `Traceback`, no root, no `state.sqlite3`. Patched back to the pre-fix tuple the item reddens (in process `assertRaises(IndexError)`, and the subprocess leg fails on `returncode 1`) |
| `TS-6-03` + `ISO-5-01` | `EscapingTests` now asserts the escaped form of **every printed field** — `runs.id`, `runs.kind`, `runs.created`, the authority and the verdict — one `subTest` per field, plus `&quot;` and `&#x27;` for the `quote=True` limb; a value carrying both quote characters is the fixture's `created`; the `phase` field is proved through `views.phase_label`'s whitelist (`RD-43`) | eight mutations, each reddening the item that names it: `_escape` dropped from `runs.id` (2 failures), from `runs.kind` (2), from `runs.created` (2), from the authority (1), from the verdict (1); `quote=True` → `quote=False` (3). The two controls inside the item demote `_escape` to the identity function and to `quote=False`, and each reddens its own limb |
| `TS-6-04` | the drifted-schema item gains a second limb whose `IndexError` text **is** the state file's path, with the mask demotion as its control; the outside-dispatch plant raises `RuntimeError(<state file path>)` instead of `RuntimeError("planted")`, likewise with its demotion (`RD-44`) | with `reader.masked` demoted to `str`, `TotalErrorPathTests` reddens **4** items and `CliErrorPathTests` **2** — before this commit the two limbs named in the finding reddened on the class-name limb only. As delivered both items assert one line, no `Traceback`, no root and no `state.sqlite3` |
| `TS-6-06` | three limbs (`RD-45`): a new `StartupTests` item patches `server.ConsoleServer` (`autospec`) and asserts it is reached exactly once through `server.main` on a store the gate admits; a scan over `server.py` asserts one import of `HTTPServer`, one base class and one bind; a scan over this test module forbids a plant naming the library alias, the needle assembled so the item's own text is not its subject | retargeting the plants to `HTTPServer` — the mutation the review measured as `7/7 green` — reddens the new item (`3` sites replaced, 1 failure). The runtime limb is the positive control: on an admitted store the patch intercepts, so the two refusal plants above patch a name that is really taken |

### 11.2 What this fix does not change

`orchestration/web/server.py` is byte-identical to `d46cd40`: no behaviour on the
served surface moves, and the three findings that pointed at it are defects of
the checks, not of the page. `reader.py` changes on the command line's failure
path only — one tuple, one `except`, one docstring paragraph — so the page's read
path, the gate, the opener's refusals and the five second-boundary items are
untouched. Nothing under `spec/`, `old_spec/`, `orchestration/mcp.py`,
`orchestration/views.py`, `tests/support/`, `agents/`, `docs/design/`,
`docs/releases/` or `CHANGELOG.md` is written. `CHANGELOG.md` stays untouched for
the reason §9.4 gives: its `Added` bullet for the read tier already claims that a
store the console cannot read "is refused closed with one fixed `503` body and one
masked stderr line", and the reader's traceback was a defect against that
sentence, so this commit makes the claim true rather than amending it.

### 11.3 What stays open

`RS-26` (the library's own error classes carry no headers), `RS-28` (a second
bind succeeds), `RS-29` (the raw target on stdout), `RS-30` (`mode=ro` and the
write-refusal limb unasserted, `serve()` unexercised, no planted external asset,
`431`/`Allow`/foreign-port limbs missing, a self-referential differential),
`RS-31`, `RS-32` (protocol-relative subresource invisible to the crawl), `RS-33`
(the four MCP mirrors still write until `W2`), `RS-35`/`RS-36` (the dependency
register; the CISA KEV feed **unconsulted**, so this step makes no "no KEV
entry" claim), `RS-37` (`F1`…`F13` unenumerated), `RS-38` (`mode=ro`
unasserted), `RS-39`…`RS-48`, and the new `RS-49` (the plant lock is partly
textual), `RS-50` (`R-OG-4.11`'s "four items, not one" wording against the
delivered per-field `subTest`s and the phase whitelist) and `RS-51` (the CLI's
total catch masks a programming error behind one class name). The six tester
conditions of the second review (`TS-6-02`…`TS-6-09`, filed as `RS-42`…`RS-46`)
are **not** claimed closed: this step implements the four blocking findings
`RD-39` names and nothing else. No risk acceptance is signed and the `WITHHELD`
verdict stays at the authority blob.

### 11.4 Documentation handed to the task-note owner

The note `docs/tasks/orchestrator-gui.md` owes this commit as its **section 14**.
The owner writes it; this carrier hands the Markdown, in the note's own voice,
below (`RS-24`'s shape: the carrier hands, the note owner writes). The three
things the section must not claim are stated in it: no gate is green, no
rendered surface is measured, and the six conditions of the second review stay
open.

````markdown
## 14. The third fix the review returned: the reader's line, and three checks that could not fail (`9478b21`)

The review of `d46cd40` returned this landing to implement a third time on four
blocking findings (`RD-39`): one defect on the read tier's other surface — the
command line — and three checks that could not fail for a limb they named. This
section is their closure. One module and two test modules were touched, and
`orchestration/web/server.py` is **unchanged**: the three findings that pointed
at it are defects of the checks that watch it. Nothing under `spec/`,
`old_spec/`, `agents/`, `docs/design/` or `CHANGELOG.md` was written, so no
specification gate row and no re-pin is owed, and the ITSO verdict stays
`WITHHELD` at `47d2e0b8…`/`3964` (`RS-14`).

### 14.1 The four findings, and what closed each

| # | Was | Now |
| --- | --- | --- |
| `TS-6-01` | the read tier's error path was total on the page and **enumerated on the command line**: `except (WorkflowError, sqlite3.Error, OSError)`. On a console-stamped store whose `runs` table has no `kind`, `views.runs_text` raised `IndexError`, which no class in the tuple named, so it reached `sys.excepthook`: measured, **25 non-empty lines**, a `Traceback` and the module's local path, and no `Error: ` line at all | the command line catches by outcome (`RD-42`): `reader.READ_FAILURES = (Exception,)`, a named seam so a test can narrow it back. The same store now gives exit `1`, an empty stdout and exactly one `Error: the console state could not be read (IndexError)` line, with no traceback and no path — and the check reddens when the tuple is narrowed to the pre-fix list |
| `TS-6-03` + `ISO-5-01` | the escaping item locked `html.escape` for two of the six values the page prints: removing `_escape` from `runs.created` alone left the module green, and `quote=False` left the item green | the item asserts the escaped form of **every printed field** — `runs.id`, `runs.kind`, `runs.created`, the authority and the verdict — one `subTest` per field, and a value carrying `"` and `'` makes `quote=True` observable (`RD-43`). The `phase` field is proved through `views.phase_label`'s whitelist instead, because a forged phase renders the fixed `unknown` and never reaches the escaper |
| `TS-6-04` | two "the line names no path" limbs planted errors whose text carries no path (`No item with that key`, `planted`), so with the mask demoted they reddened on the class name only and the property they named was unproven | each plant now carries the state file's path — an `IndexError` whose text is that path in the drifted-schema item, and `RuntimeError(<state file path>)` outside the dispatch — and each is paired with the mask demotion as its control (`RD-44`) |
| `TS-6-06` | the two startup plants `RD-37` retargeted to `ConsoleServer` were not themselves locked: reverting both to `HTTPServer` left `StartupTests` green while the plant intercepted nothing | the plants' target is locked by three limbs (`RD-45`): `ConsoleServer` is reached exactly once through `server.main` on a store the gate admits; a scan over `server.py` allows one import, one base class and one bind; and a scan over the test module forbids a plant naming the library alias. Retargeting the plants to `HTTPServer` now reddens the item |

### 14.2 User-visible changes

- **The reader command never explains itself with a traceback.** `python -m
  orchestration.web.reader --root <path>` printed a traceback naming local paths
  when the store had drifted — the very store this note's §13.3 recipe builds.
  It now prints one `Error: the console state could not be read (IndexError)`
  line and exits `1`, exactly as the page answers `503` on the same store. The
no-path property has its own item, planted with an `IndexError` whose text **is**
the state file's path and paired with the mask demotion, because this store's own
message (`No item with that key`) carries none (`RD-47`).
- **Nothing else on the served surface moves.** The page, its five headers, its
  CSP literal, the gate, the opener's refusals and the `503` path are
  byte-identical to `d46cd40`.

### 14.3 How to try it

The same drifted store, read instead of served — no opt-in, no port:

```
python -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]+'/state.sqlite3'); c.execute('PRAGMA application_id = 1094930258'); c.execute('CREATE TABLE runs (id TEXT, created TEXT)'); c.execute(\"INSERT INTO runs VALUES ('run-1','2026-01-01T00:00:00Z')\"); c.commit()" <root>
python -m orchestration.web.reader --root <root>
```

`1094930258` is the console's own `orchestration.state.APPLICATION_ID`
(`0x41434F52`), written as a decimal because the pragma takes no hex literal.

Expected: exit `1`, one line on stderr —
`Error: the console state could not be read (IndexError)` — and nothing else.
Before this fix the same command printed 25 lines and a traceback.

### 14.4 Verification evidence

| Check | Value |
| --- | --- |
| interpreter, driver, working directory, skip set | CPython `3.14.10` (`.venv/Scripts/python.exe -B`), `sqlite3` `3.50.4`, cwd `tests/`, skip set empty |
| the landing's four modules (`test_web_gate`, `test_web_reader`, `test_web_server`, `test_orchestration_module_manifest`) | `Ran 77 tests`, `OK`, `5.925 s` — items per module `16`, `21`, `33`, `7`, against `16`, `17`, `29`, `7` at `d46cd40` |
| the plan's eleven guard modules | `Ran 232 tests`, `OK`, exit `0`, `43.925 s` |
| the full suite | `Ran 1648 tests`, `OK (skipped=11)`, `80.241 s` — against `1640` at `d46cd40`, the eight new items being this section's |
| falsifiability, the reader's line | the tuple narrowed back to `(WorkflowError, sqlite3.Error, OSError)` reddens both the in-process item (`assertRaises(IndexError)`) and the subprocess leg; the mask demoted to `str` reddens two of the three |
| falsifiability, the escaping item | `_escape` dropped from `runs.id`, `runs.kind`, `runs.created`, the authority and the verdict reddens the item **per field** (`2`, `2`, `2`, `1`, `1` failures), and `quote=True` → `quote=False` reddens it too (`3`) |
| falsifiability, the no-path limbs | `reader.masked` demoted to `str` reddens `4` items in `TotalErrorPathTests` and `3` in `CliErrorPathTests`; a mask that keeps the class name but leaks the text reddens the reader's path item and the page's `UnreadableStoreTests` sentence item |
| falsifiability, the plants' target | the two startup plants retargeted from `ConsoleServer` to `HTTPServer` redden the new lock item; the runtime limb patches a name that really is taken |
| the pre-fix defect, reproduced | at `d46cd40`, the §14.3 store through the CLI: `returncode 1`, `stdout` empty, **25** non-empty stderr lines, `Traceback` present, the module's local path present |
| the plants are in-item, not a mutation run | no mutation tool is installed in `.venv` (`RD-38`); each plant is a `mock.patch` inside the item it belongs to, and each was measured to redden that item |

### 14.5 Known limitations, and what this section does not claim

- **The plants' lock is partly textual.** Two of the three limbs read source
  text: `server.py` for a second bind, and this test module for a plant naming
  the library alias, both as regular expressions so either quoting style is
  seen. A plant written through `getattr` or a renamed alias would not be.
  Recorded as `RS-49`, not waived.
- **The command line now masks a programming error too.** `(Exception,)` catches
  `MemoryError`, `RecursionError` and a `TypeError` in a view as readily as a
  SQLite failure, so an operator sees one `Error: the console state could not be
  read (TypeError)` line and nothing else. `ORCHESTRATOR_GUI_VERBOSE` reaches the
  server's log level, not this command. Recorded as `RS-51`.
- **`R-OG-4.11`, the clause the security seat proposes, asks for more than
  landed.** It wants "four items, not one" and a `runs.phase` limb rendered in
  its escaped form; the delivered item carries one `subTest` per field and proves
  `phase` through the whitelist, which is stricter than escaping. The behaviour
  is not weaker, the wording does not match. Recorded as `RS-50` for the spec
  write that lands the clause.
- **The second review's six conditions (`TS-6-02`…`TS-6-09`) are not claimed
  closed.** They are additive test work carried by `RS-42`…`RS-46`; this section
  implements the four blocking findings and nothing else.
- **Unchanged and still open** (`RS-26`…`RS-33`, `RS-35`…`RS-48`): the library's
  own error classes carrying no headers, the second bind, the raw target on
  stdout, `mode=ro` unasserted, `serve()` unexercised, the four MCP mirrors still
  writing until `W2`, the dependency register, the unconsulted KEV feed, the
  unenumerated `F1`…`F13` ids, the protocol-relative asset the crawl cannot see.
- **No version document is written** — the cycle cuts no version (`RD-23`), so
  `docs/releases/vX.Y.Z.md` is not in the approved plan and this section does not
  reach it. `CHANGELOG.md` is untouched: the read tier is still unreleased and its
  `Added` bullet already claims the refusal this landing makes true.
- **No rendered surface, no POSIX mode, no SIGTERM delivery, no image and no
  provider probe is claimed**; sections 1, 4, 6, 7, 8, 10 and Annex A remain the
  record of an earlier landing and stay owed to `W10`/`W11` (`RS-24`).
````

### 11.5 The verification seat's four findings

An independent `tester` seat verified the four closures in a copy of the tree, at
the bytes of `9478b21`, and returned **`reject`** on one blocking finding of the
same class as `TS-6-04` — reintroduced, by this fix, in the items that close
`TS-6-01`. All four assigned findings it measured as closed and falsifiable; its
baseline was `Ran 76`, `OK`, matching `RD-46`. Its measurements that agree with
mine within the same plant: `_escape` dropped per field (`2`/`2`/`2`/`1`/`1`
failures), `quote=False` (`3`), the pre-fix tuple (`25` stderr lines, no
`Error: ` line), the plants retargeted (`StartupTests` red), the bind swapped
(new item red).

| # | The seat's finding | Disposition |
| --- | --- | --- |
| `NF-1` (**blocking**) | the two `assertNotIn` limbs in the new `CliErrorPathTests` items cannot fail: the drifted store's text is `No item with that key` and names no path, so a mask that leaked its text left the items green | **closed** in `f14f4d9` (`RD-47`): the path property moves to `test_the_error_line_names_no_path_when_the_text_carries_one`, an `IndexError` whose text is the state file's path, paired with the mask demotion; the drifted item and the subprocess leg keep only what their fixture proves. Re-measured: the leaking mask reddens it (`3` failures in the class), and the pre-fix tuple still reddens three |
| `NF-2` (advisory, pre-existing) | `UnreadableStoreTests`' `assertNotIn("state.sqlite3")` sits on a fixture whose text is `no such table: runs`, so it stayed green under both mask demotions | **closed** in `f14f4d9` (`RD-49`) by asserting the line's exact sentence; the text-leaking mask now reddens that item |
| `NF-3` (advisory) | the `TS-6-06` lock was spelling-bound: retargeting both plants with single quotes left `StartupTests` 8/8 green, and the `HTTPServer` occurrence count would false-red on a comment naming the class | **closed** in `f14f4d9` (`RD-48`) by regular expressions over either quoting style and by a second-bind ban instead of a count; re-measured, single-quoted and double-quoted retargets both redden, as does the bind swap. The residual — a text scan, not an AST equality — stays in `RS-49` |
| `NF-4` (advisory, documentation) | the note's `§13.4` counts (`69`, `16`/`17`/`29`/`7`, `1640`) read as stale against this fix's figures | **recorded as a reading** (`RD-50`): `§13.4` measures `d46cd40` and is what that section is; the new figures are the note's `§14`, handed below |

The seat also recorded what a verification copy needs and this carrier keeps:
`orchestration/transcripts.py` executes `_authority_text()` at import time, so a
copy of `orchestration/` and `tests/` alone does not import without
`old_spec/acpgen_and_monitor.spec` — the next seat's copy must carry it. Nothing
else in the seat's report is unaccounted for, and no product-code defect was
found by it in `reader.py`, `server.py` or `views.py`.

### 11.6 The version document, and why there is none

`docs/releases/vX.Y.Z.md` is **not** in the approved plan: `RD-14` names `L1` as
the cycle's minimum deliverable, `RD-23` records that the cycle stops after it,
and the plan's artefact table cuts no version. So no Documentalist input is
invented for a version document here, and none is owed by this step. When a
version is agreed, the material to select from this cycle is this carrier's §6
to §11 and the note's §11 to §14.

### 11.7 The seeds this step leaves

- The `#: What the page prints, ...` block in `tests/test_web_server.py` names
  every hostile value the escaping family needs, so `W2`'s poll and `W10`'s
  thirteen-row fixture table can extend it instead of restating it.
- `reader.READ_FAILURES` is the seam both surfaces now share, so a future
  surface (the `W5` REST reads) inherits the totality by importing it.
- `drifted_store` exists twice — in `tests/test_web_server.py` and in
  `tests/test_web_reader.py` — because the page's item and the CLI's item must be
  able to fail separately; if `W10`'s fixture table centralises it in
  `tests/support/`, both sites move in one commit.

## 12. The review of the third fix at `d631d01`: `L1` accepted with conditions

Read-only step: the worktree was clean at `d631d01` when it started and clean when it
ended apart from this record and the review record
([`docs/plans/orchestrator-gui-v3-review-of-fix-3.md`](../plans/orchestrator-gui-v3-review-of-fix-3.md)),
and nothing under `spec/`, `old_spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`,
`agents/`, `docs/design/`, `docs/releases/` or `CHANGELOG.md` was written. Three seats
contributed at the same commit — `tester` (acceptance verification, **accept with
conditions**), `itso` (security review, **accept with conditions** on the code and
**`WITHHELD`** on the environment and at the authority blob) and this one — and the
commit the code was reviewed at is byte-identical to `HEAD` for `orchestration/` and
`tests/` (`git diff f14f4d9..HEAD` touches `docs/` only). Their contributions are
returned verbatim in the review record's §7 and §8, for the task-note owner.

### 12.1 The verdict of this step

| Dimension | Verdict | On what |
| --- | --- | --- |
| verification (`tester`) | **accept with conditions**, seven advisory findings, **no blocking one** | `TS-7-01`…`TS-7-07`: one fail-closed predicate with no check, one bind-blind item, one idiom-bound plant lock, one unlocked escaper, one `BaseException` surface, one wrong carrier figure, one unfenced `--root ""`. All four assigned findings measured **closed and falsifiable** |
| security (`itso`) | **accept with conditions** on the code; **`WITHHELD`** on the environment (`RS-35`, `RS-36`, `RS-48`) and at the authority blob (`RS-14`) | eight Low/Info findings (`ISO-7-01`…`ISO-7-08`), no fail-closed property of `R-OG-4.7`/`R-OG-8`/`R-OG-9`/`R-A-50`/`R-A-51` weakened, the escape harder than at `d46cd40`; the environment limb is `pip` 26.2.1 (9.3 in range, fix 26.2.2), `setuptools` 84.2.1 (5.7, no fix, unlocked) and the KEV catalogue refused on every endpoint again |
| data | unchanged from §6.1 and §8.1: `F10`–`F13`, the lock instrument and the seeder hold; the paired `recover=True` control was re-measured on a copy by the security seat | §12.4's `L1` cell, the `recover=False` rows |
| review (this seat) | **accept with conditions**; `L1` **not** returned a fourth time (`RD-51`) | the four closures are falsifiable by eight plants here (§12.2); what remains is unasserted behaviour and idiom-bound locks, recorded as `RS-52`…`RS-61`, not waived |

### 12.2 The four closures, measured falsifiable by this step

Each plant was applied to a copy of the tree outside the worktree (`C:/DEV/rev-copy`),
the named modules were re-run there, and the copy was restored byte-identical.

| # | Plant | Item that reddened | Result |
| --- | --- | --- | --- |
| `M1` | `reader.READ_FAILURES` back to the pre-fix tuple | `CliErrorPathTests` (3) | `FAILED (failures=1, errors=2)` on `Ran 21` |
| `M2` | `_escape` dropped from `runs.created` | `test_every_printed_store_field_is_escaped` | `FAILED (failures=2)`, the field named in the `subTest` |
| `M3` | `_escape` dropped from `runs.kind` | the same item | `FAILED (failures=2)` |
| `M4` | `_escape` dropped from the authority | `test_the_authority_and_the_verdict_are_escaped_too` | `FAILED (failures=1)` |
| `M5` | `quote=True` → `quote=False` | both escaping items | `FAILED (failures=3)` |
| `M6` | the phase escaped instead of whitelisted | `test_every_printed_store_field_is_escaped` | `FAILED (failures=1)` |
| `M7` | `reader.masked` demoted to `str(error)` | 4 in `TotalErrorPathTests`, 3 in `CliErrorPathTests`, 1 in `ReaderDifferentialTests`, 1 in `UnreadableStoreTests` | `Ran 54`, `FAILED (failures=9)` — every one on the **path** limb |
| `M8` | both bind plants retargeted to `server."HTTPServer"` | `test_the_bind_plants_intercept_the_class_that_opens_the_socket` | `FAILED (failures=1)` |

One observation the plants produced and this record keeps: the item named
`test_narrowing_the_catch_back_to_a_class_list_reddens_the_check` stays **green** under
`M1`, because it plants its own narrowing — it demonstrates the mechanism, and the two
sibling items are the lock. Not a defect; recorded so the next reader does not read that
name as the guard.

### 12.3 The findings, and where each lives

Sixteen findings, no blocking one. §12's rows `RS-52`…`RS-61` carry them with owners and
reopen conditions; `RD-52`…`RD-55` carry the four choices this step took about them.

| Finding | Severity | Row |
| --- | --- | --- |
| `TS-7-01` the journal refusal has no check at all | advisory (`D-42`'s class) | `RS-52` |
| `TS-7-02` the absent-store item cannot see a bind | advisory | `RS-53` |
| `TS-7-03` the plant lock is idiom-bound (dotted-string retarget) | advisory, extends `RS-49` | `RS-54` |
| `TS-7-04` the `phase` escaper is not locked | advisory, confirms `RS-50` | `RS-55` |
| `TS-7-05` `BaseException` and import-time tracebacks | advisory | `RS-56` |
| `TS-7-06` §11.1's "`2` in `CliErrorPathTests`" is 3 | advisory, carrier correction | `RD-52` |
| `TS-7-07` `--root ""` is the cwd | advisory (low) | `RS-57` |
| `ISO-7-01` the totality is `Exception`-deep | Low | `RS-56` |
| `ISO-7-02` `masked()` prints a `WorkflowError`'s text verbatim | Low, corrects `RS-39` | `RS-58`, `RD-54` |
| `ISO-7-03` the raw target reaches stdout; `Origin`-optional `GET` amplifies it | Low, confirms `RS-29` | `RS-59` |
| `ISO-7-04` loopback is a call-site literal; a second bind succeeds | Low, confirms `RS-28` | `RS-28` restated |
| `ISO-7-05` `render_page`'s placeholder order | Info | `RS-60` |
| `ISO-7-06` `pip` / `setuptools` / the unread KEV catalogue | Medium (environment) | `RS-35`, `RS-36`, `RS-48` |
| `ISO-7-07` `D-42`'s git-side limb is missing | Low (verification gap) | `RS-61` |
| `ISO-7-08` two `Host` headers answered `200` | Info | `RS-28` restated |
| — this step's assignment named `orchestration/web/models.py`, which does not exist | process | `RD-53` |

### 12.4 What this review confirms, and what it does not

**Confirmed, measured by at least one seat at this commit:** the note's §13.3 recipe is
`503` with the five headers and one masked line; §14.3 is exit `1`, empty stdout, one
`Error: ` line; the pre-fix defect still reproduces at `d46cd40`'s `reader.py` (25 stderr
lines, a `Traceback`, five local paths, no `Error: ` line); `recover=False` on every call
with the paired `recover=True` control creating one lock on a copy; a full crawl moves no
byte, adds no lock and changes no `attempts.status`; `Store(` under `web/` is 0 and no
`urllib` is imported, both with planted controls; the bind refusal has its loopback
positive control; the escaping is total in the code and field-falsifiable in the item;
`query_only` is locked; the gate's mode facts are measured rather than invented.

**Partial or unproved, and named:** `mode=ro` (the URI is unasserted — `RS-38`), the
`/app.css` `Allow` leg and `serve()`'s banners (`RS-30`), `F1`…`F13` as an **id set**
(`RS-37`), the journal refusal (`RS-52`), the git-side never-committed limbs (`RS-61`),
`D-42`'s six conditions from the second review (`RS-42`…`RS-46`), and the protocol-relative
asset the crawl cannot see (`RS-32`).

**Not claimed:** no gate is green, no rendered surface, no POSIX mode, no SIGTERM
delivery, no image, no provider probe, no egress, no coverage figure, no mutation tool
(`RD-38`). The environment limb is `WITHHELD` and **no risk acceptance is signed** on the
operator's behalf.

### 12.5 Documentation handed to the task-note owner

The note `docs/tasks/orchestrator-gui.md` owes **two** sections at `d631d01`, and carries
neither: its **section 14** (handed in its §11.4) and **section 15**, this
review's outcome. The owner writes both at `W10` (`RS-24`'s shape: the carrier hands, the
note owner writes); the material for section 15 is the review record's §1 to §6, with the
two seats' contributions following verbatim as §7 and §8. The three sentences that section
must not lose: no gate is green; the environment limb is `WITHHELD` and no acceptance is
signed; and `RS-38`/`RS-52` mean the read-only guarantee and the journal refusal are
implemented, one of them unproved. No version document is owed — the cycle cuts no version
(`RD-23`), and `CHANGELOG.md` stays untouched because the read tier's `Added` bullet
already claims the behaviour this landing makes true.

---

## 13. The validate step: each approved criterion, its evidence, and its gap

Read-only step, phase `dev`, at `HEAD` = `3644d46` (branch `task/orchestrator-gui`): the
worktree was clean when the step started and clean when it ended apart from this section.
The approved scope is the plan of record's `L1` cell and nothing else
([`orchestrator-gui-v3-plan-review.md`](../plans/orchestrator-gui-v3-plan-review.md) §6.1;
`RD-14`/`RD-23`, `RS-20`): `W2`…`W10`, `T3` and `W11` are not owed this cycle and their
criteria are not validated here. Four independent seats ran at that commit —
`tester` (acceptance verification), `itso` (security), `documentalist` (task note and
version document), `spec_specialist` (specification evidence) — and this seat re-measured
the counts itself; on the counts the four agree (`77` / `232` / `1648`, `skipped=11`,
exit `0`). Nothing under `spec/`, `old_spec/`, `orchestration/`, `acpgen/`, `achat/`,
`tests/`, `agents/`, `docs/design/`, `docs/releases/` or `CHANGELOG.md` was written: every
mutation and every copy lived outside the worktree (`/tmp/val-copy`, `/tmp/val-journal`,
`/tmp/spectask`, `C:/tmp-*`), was measured there, and was thrown away. The
`orchestration/` and `tests/` bytes validated are `f14f4d9`'s (`git diff f14f4d9..HEAD`
touches `docs/` only).

### 13.1 The verdict

| Dimension | Verdict | On what |
| --- | --- | --- |
| acceptance (`tester`) | 11 Pass, 5 Partial, 1 Not Tested, 0 Fail on its 17-row reading | `Ran 77` / `232` / `1648`; 14 plants in a copy, 8 red on the property they name and 6 green on the gaps `RS-38`, `RS-52`, `RS-30`, `RS-53`, `RS-54` name; a live crawl left a `running` store byte-identical with `total_changes 0 → 0` |
| security (`itso`) | **accept with conditions** on the code; **`WITHHELD`** on the environment and at the authority blob, unchanged (`RS-14`) | 13 raw-answer legs: the CSP literal byte-equal to `R-A-50`'s (152 chars) and the five headers present on `200`, four `403`s, `404`, `405` and the `503`, no `Server` banner on any; 11 environment legs refused **before** a socket; a sentinel planted into six tables never reaches the body; no secret in the 376 tracked files; no acceptance signed on the operator's behalf |
| documentation (`documentalist`) | 9 Pass, 3 Partial, 3 Fail, 1 Not Tested | the note's four required elements are present for `L1` and its counts reproduce; three of its claims are false and **already declared** false by the note itself; §14/§15 are absent and owed (`RD-56`); no version document is owed; the `CHANGELOG` `[Unreleased]` entry for `L1` is present and contradicts the file's own header (`RS-69`) |
| specification (`spec_specialist`) | 3 Pass, 2 Partial, 0 Fail | both blobs reproduce (`cc62a748…56dd18f` / `549`, `47d2e0b8…04df323` / `3964`); `pins` holds the same pair; `T2a-1`'s own commit is red on the pin by **construction** (measured: the constants there are the pre-amendment ones); the `T1` predicate is 63/63 with `skipped=0`; no `spec/` byte moved after `fbc9f0c` |
| this seat | **`L1` validated for the approved scope**, `9` Pass / `6` Partial / `1` Not Tested / `2` disclosed gaps over §13.2's 18 rows | the cell's own wording, the note's recipes, the pre-fix defect, the read-only invariance, and the falsifiability of the checks that claim each |

No criterion is claimed `Pass` that is `Partial`, and nothing here claims a gate green. The
one thing validation changes is the record: five Partial criteria and two disclosed gaps are
now *checked against the tree* rather than carried forward from the review, and each names
the row that owns it. Under rule 10 that is enough to proceed in `dev` (`RD-57`); none of
them is a failure of the served code, and the two that are behaviourally load-bearing
(`RS-38`'s `mode=ro`, `RS-52`'s journal refusal) are *implemented and unproved*, which is a
gap of evidence, not of behaviour.

### 13.2 The `L1` acceptance cell, validated row by row

| # | Criterion (plan §6.1 `L1` cell, or the note's evidence rows) | Status | Evidence | Gap, and the row that carries it |
| --- | --- | --- | --- | --- |
| 1 | `F1`…`F13` green **as an id set** | **Not Tested** | six `F`-ids exist anywhere in the tree and all six are in docstrings: `F1` `tests/test_web_gate.py:41`, `F2`/`F5` `:99`, `F7` `:208`, `F10`/`F12` `:144`, `tests/test_web_reader.py:218`; no id→item table in the tree, the note or the carrier | `RS-37` (the thirteen-row fixture table is `W10`'s) |
| 2 | the same, **as behaviours** | **Partial** | eight behaviours carry falsifiable items (gate facts, opt-in literal, bind, hot journal, unstamped file, locked-not-unstamped, absent root and file, planted `ENFORCED`); the ninth — the journal-mode refusal — behaves correctly and has **no item**: deleting `orchestration/web/reader.py:120-122` leaves `test_web_reader` **21/21 OK** (measured here) | `RS-52` |
| 3 | `mode=ro` | **Partial** | the URI is at `orchestration/web/reader.py:109` and the behaviour holds (`CREATE TABLE` → `attempt to write a readonly database`, no byte moved); `?mode=ro`→`?mode=rw` in a copy leaves the landing's four modules **77/77 OK** (measured here: same result as the `tester`'s 37/37 on the two modules) | `RS-38` |
| 4 | `query_only` | **Pass** | `tests/test_web_reader.py:144` asserts `PRAGMA query_only = 1`; dropping the pragma reddens it (the `tester`'s `P2`, 1 failure) | — |
| 5 | `recover=False` on **every** call | **Pass** in `orchestration/web/`; **Partial** in the tree | `orchestration/web/reader.py:239` is the tier's only `status_lines` call and passes `recover=False`; the spy item `tests/test_web_reader.py:177` asserts `recover is False`; `orchestration/mcp.py:168,240` still take the default `recover=True` | `RS-33` (`W2`'s four mirrors) |
| 6 | the paired `recover=True` control on a **copy** | **Pass** | `tests/test_web_reader.py:126`: `sha256` moves, one `.lock` appears, one attempt becomes `uncertain`; re-measured by two seats on their own copies | — |
| 7 | `sha256`, `.lock` set and `attempts.status` unchanged after a full crawl | **Pass** | `tests/test_web_reader.py:119`, positive control `assertTrue(crawled["runs"])`; this step's own crawl on a seeded `running` root: `sha256` before = after, locks `[] → []`, `(1,'running')` unchanged, and the live `.acp-orchestrator/state.sqlite3` unchanged across a full-suite run (28 locks before and after) | — |
| 8 | `Store(` count under `web/` = 0 | **Pass**, under the shipped predicate | `tests/test_web_reader.py:451` scans with `(?<!ReadOnly)\bStore\(` over a path set it asserts non-empty, and reddens on a planted writable opener; the cell's **literal** `grep -c 'Store('` reads `3`, all three `ReadOnlyStore(` (`reader.py:227,237`, `server.py:220`), so the wording of the record is corrected in `§13.5` not the code | — (wording: `RD-59`) |
| 9 | no `urllib` | **Pass + control** | `tests/test_static_scans.py:94` over both roots and `tests/test_web_reader.py:465` (the network stack is `server.py`'s alone); planting `import urllib.request` in `gate.py` reddens (the `tester`'s `P6`) | — |
| 10 | bind refusal with its loopback positive control | **Pass for the refusal; Partial for the lock on the plants' target** | three items (`tests/test_web_server.py:665`, `:679`, `:689`); a permissive `bind_address` plant reddens 8 limbs; but the dotted-string retarget `mock.patch("orchestration.web.server.HTTPServer", …)` leaves **33/33 OK** with both plants intercepting nothing (the `tester`'s `P11`, reproducing `TS-7-03`) | `RS-54` (extends `RS-49`) |
| 11 | `Allow` per row class | **Partial** | the `/` row is asserted (`tests/test_web_server.py:325`, `Allow: HEAD, GET`); a live `POST /app.css` answers `405 Allow: HEAD, GET` and yet widening that row's method set leaves **33/33 OK** — the row class, not only the leg, is unasserted | `RS-30` |
| 12 | exit `0` on `--help` | **Pass** | `tests/test_web_server.py:637`; `python -m orchestration web --help` → exit `0`, stderr empty | — |
| 13 | exit `0` on clean shutdown | **Partial** | no item reaches the real `serve()`: every startup item patches `server.serve`, and the banner item composes `BANNER_SECOND` by hand (`:743`); deleting both banner prints leaves **33/33 OK** (the `tester`'s `P4`), while a real `serve()` does return `0` with both banners — measured by two seats, not by the suite | `RS-30` |
| 14 | the note's §13.3 recipe, page half | **Pass** | `HTTP/1.0 503`, the five headers in module order with the CSP literal byte for byte, `Content-Length: 33`, `The console state is unavailable.`, one masked line, no `Traceback` (the `tester`, `itso` and the review) | one note-side wording: "one `warning …` line" is two under the opt-in — `RS-45` |
| 15 | the handed §14.3 recipe, CLI half | **Pass** | `python -m orchestration.web.reader --root <drifted>` → exit `1`, stdout `0` bytes, **one** non-empty stderr line `Error: the console state could not be read (IndexError)`, no path | the recipe is handed by §11.4, not yet written into the note — `RD-56`, `RD-60` |
| 16 | the pre-fix defect reproduced | **Pass** | `git archive d46cd40` into a copy, same drifted store: exit `1`, empty stdout, **25** non-empty stderr lines, `Traceback`, **5** lines naming the module's local path, **0** `Error: ` lines (the `documentalist` and the review; the `tester` measured the same) | — |
| 17 | the never-committed list, git side | **Not delivered** | `grep -rn 'ls-files' --include=*.py` → no hit; the one `git check-ignore` covers `.achat-cli/` only (`tests/test_achat_state.py:603`). The state of the discipline is clean — `.acp-orchestrator/` is untracked (`git ls-files` `0`) and ignored (`.gitignore:12`), and no secret is in the 376 tracked files | `RS-61`, and `RS-64` for the reason the promised scan cannot be green as worded |
| 18 | the six conditions of the second review (`TS-6-02`…`TS-6-09`) | **Not claimed** | they stay open as `RS-42`…`RS-46`; the third fix implemented the four blocking findings and nothing more (`RD-46`) | `RS-42`…`RS-46`; the id span is mis-stated — `RD-59` |

### 13.3 What this step measured itself

`.venv/Scripts/python.exe -B`, cwd `tests/`, CPython `3.14.10`, `sqlite3` `3.50.4`, at
`3644d46`, exit `0` throughout:

- the landing's four modules **`Ran 77`, `OK`** (items `16`/`21`/`33`/`7`);
- the plan's eleven guard modules **`Ran 232`, `OK`**, skip set ∅;
- the full suite **`Ran 1648`, `OK (skipped=11)`**;
- `(?<!ReadOnly)\bStore\(` over `orchestration/web/*.py` → `0`; `urllib` → `0`; the network
  stack imports in `server.py` alone;
- `?mode=ro` → `?mode=rw` in a copy → the landing's four modules **77/77 OK** (`RS-38`);
- `orchestration/web/reader.py:120-122` deleted in a copy → `test_web_reader`
  **21/21 OK** (`RS-52`);
- `pins.verdict()` from a foreign cwd (`C:/tmp-val-cwd`) on the unchanged tree →
  `moved` (`RS-62`);
- `grep -rn cc62a748 --include=*.py` → **0** (`RS-63`); `git ls-files` matched against
  the nine key names → **5** tracked paths (`RS-64`);
- the blobs: component `cc62a748d25ac688eb621cd0be6ea9dd574fc6c652ca1416ca70cc80356dd18f`
  / `549`, authority
  `47d2e0b888b9802a8f5ad92b5660b6b8bb23bb34443614c22ae08aced04df323` / `3964`, both equal
  to what the carrier and the note publish and to what `orchestration/pins.py` holds.

### 13.4 Task-note and version-document evidence for the approved scope

| Requirement (`AGENTS.md` "Documentation", `D-46`) | Status | Evidence | Gap and owner |
| --- | --- | --- | --- |
| the note carries the user-visible changes | **Pass** | `docs/tasks/orchestrator-gui.md:576-590`, `:682-702`, `:781-797`; re-measured: the reader prints the console's rows at exit `0`, `GET /` answers `200` with the read-only sentence, `POST /` `405 Allow: HEAD, GET`, foreign `Host`/`Origin` `403`, unknown path `404`, drifted store `503` | — |
| … and how to try it | **Pass**, one wording defect | `:592-610`, `:703-715`, `:798-815`; the note's own recipes reproduce (seeded root, hot journal, absent root), including the WSL-interop limitation it states | `:806-807` says one `warning` line where the recipe prints two — `RS-45` |
| … and verification evidence that is measured | **Pass** | `:611-643`, `:716-727`, `:816-827`: every item census and total reproduces (`13/13/17/7`, `16/16/24/7`, `16/17/29/7`, `16/20/33/7`, `16/21/33/7`; `63`, `69`, `77`, `232`, `1648`, `skipped=11`) | the suite totals `1634`/`1640` and `232` at `fbc9f0c` stay **not re-run** (a read-only step cannot check those trees out) — `D-41` |
| … and known limitations | **Partial** | `:623-643`, `:728-754`, `:828-855` carry `RS-26`…`RS-38`, `RS-49`…`RS-51` | the third review's `RS-52`…`RS-61` appear in no note section — the `§15` debt, `RD-56` |
| the note states what it knows to be false about itself | **Pass, and it is honest** | `:547-550` declares §1, §4, §6, §7, §8, §10 and Annex A false for `L1`; measured: `git ls-tree HEAD spec/` reads `1` not `0` (`:15-17`), the authority is `47d2e0b8…`/`3964` not `2df8299c…`/`3304` (`:19-22`), the heading census is `13` not `10` (`:385`), `spec/` holds `3` files not twelve (`:657`) | all owned by `RS-24` and `W10` |
| … but §9 is false and **not** in that list | **Fail** | `:366` "**No rule-8 reservation was taken this cycle**" against `56` `RD` and `61` `RS` rows in this carrier; the note's own debt list omits §9 | `RS-68` (`D-46` requires the register to carry the run's rows) |
| … and one present-tense tail is false at `HEAD` | **Fail** | `:617`'s tail, "reader carries `17` since section 13 … server `29`", reads `21` and `33` at `HEAD` | `RS-68` (`RD-56`'s section publishes the right figures) |
| is a version document owed? | **Pass — none is owed** | no version artefact in plan §6.1; `RD-23` cuts the cycle after `L1`; §11.6 and §12.5 say so; `docs/releases/` tops out at `v2.3.0.md` and no commit this cycle touches it; the authority still reads `Version v2.3.0` | — (the `documentalist` writes one only if a version is agreed) |
| the `CHANGELOG` entry for the change | **Pass in substance, contradictory in context** | `CHANGELOG.md:1125-1144` carries the `Added` bullet naming `L1`, the source clause and the task note | the file's header (`:9`) still says the component spec "was withdrawn at `bf2a923` … none of them is a current requirement" while that bullet cites it at v2.1 §14 and the file exists at `HEAD` — `RS-69` |
| the carrier itself | **Pass**, with one anchor corrected | `RD-01`…`RD-56` and `RS-01`…`RS-61` are present, gapless, and attributed as `D-46` requires; `§4`'s last row is this step's | `:189`'s paragraph is anchored to "this record's commit" but measures `f34021a` (`53`/`232`/`1624`) — corrected forward in `RD-58`, not rewritten |

### 13.5 What the four seats found beyond the cell

Ten findings were not in the review's register and are recorded here, never waived
(`RS-62`…`RS-71`); the eleventh row is a correction of the record, not of the code
(`RD-59`, `D-41`'s protocol).

| # | Seat | Finding | Row |
| --- | --- | --- | --- |
| 1 | `spec_specialist` + this seat | `pins.measure()`/`pins.verdict()` resolve `AUTHORITY_PATH` against the **cwd**, so an unchanged tree reports `moved {'sha256': None, 'lines': None}` from any other directory (measured from `C:/tmp-val-cwd`), and no item exercises either function; `W4`'s re-pin banner is their first consumer | `RS-62` |
| 2 | `spec_specialist` | the component blob is pinned in **prose only**: the digest `cc62a748…` appears in no `.py`, so a write to `spec/orchestrator_gui.spec` reddens no test, while the authority, `monitoring` and `achat-web` each carry their own constants | `RS-63` |
| 3 | `itso` | `D-42`'s promised `git ls-files` scan for the nine key names **cannot be green as worded**: five tracked paths carry one of them (`achat/monitoring/tokens.py`, `tests/test_achat_token_surface.py`, `tests/test_achat_tokens.py`, `docs/tasks/spec-authority.md`, `tests/test_spec_authority.py`), so the check needs scoping before it is written | `RS-64` |
| 4 | `itso` | two sentences in force are not the check anyone can implement: `D-32`/`RD-16`/`R-OG-9.1` say the three environment names are "each literal-`1` only" while `ORCHESTRATOR_GUI_BIND` admits `127.0.0.1` (`gate.py:246-256`, `BIND=1` refused), and `R-OG-4.9` asks for "exactly one `WARNING`" on a refusal its own `*Check:*` measures as **zero** | `RS-65` |
| 5 | `itso` | `RS-26`'s class list mis-names `431`: the tier's cap fires at `MAX_HEADER_COUNT = 40`, long before the library's `100`, and its `431` goes through `_send` with the five headers; the classes that carry none are `400`, `414`, `501`, `505` (all re-measured) | `RS-66` (appended correction to `RS-26`) |
| 6 | `itso` | `D-31`/`RD-15` pin the CSP literal at **`T1`**, but `git log -S 'R-A-50'` shows it entered the **authority** at `2621e1b` (`T2a-1`) and `T1`'s component text carries no CSP or header clause — so nothing in `T1`'s predicate would redden if the literal were absent | `RS-67` |
| 7 | `documentalist` | the note's `§9` register and its `§11` census tail are false at `HEAD` and are **not** in the note's own false-sections list (§13.4) | `RS-68` |
| 8 | `documentalist` + this seat | `CHANGELOG.md`'s header contradicts its own `[Unreleased]` entry and the tree: "withdrawn at `bf2a923` … none of them is a current requirement" beside a bullet sourcing `L1` from that spec at v2.1 §14 | `RS-69` |
| 9 | `spec_specialist` | re-pin drift in the record: `RD-17`/`D-33` cite `transcripts.py:61` (measured `:62`), and `delivery.py:64` is the docstring carrying the **stale** `spec/acpgen_and_monitor.spec` path while the `V4` citation sits at `:68` | `RS-70` (extends `RS-22`) |
| 10 | `spec_specialist` | `T1`'s gate row omits the authority pair the `AGENTS.md` re-pin procedure asks for on **every** `spec/` write (`6a43e5a8…`/`3753` at `57833b4`, present only in the plan-review row), and "six spec tests" is unenumerated — measured, the six modules are `test_spec_blob_pin` `28`, `test_spec_truthup` `54`, `test_spec_authority` `6`, `test_web_ownership` `8`, `test_achat_web_spec` `19`, `test_orchestration_component_version` `20` → `Ran 135`, `OK`, `skipped=0` | `RS-71` |
| 11 | `tester`, `documentalist`, `spec_specialist` | three record-precision items in the review's §4: the `Store(` row's "`0` and `0`" needs the item's lookbehind predicate (the literal count is `3`); "six of the behaviours are measured" understates the corpus (eight with items, a ninth unasserted); and "the six conditions (`TS-6-02`…`TS-6-09`, `RS-42`…`RS-46`)" is six conditions, **eight** ids and **five** rows with no mapping published | `RD-59` (appended, `D-41`'s protocol) |

### 13.6 What this step does not claim

No gate is green and none is claimed: the specification gate's rows are `T1`, `T2a-1` and
`T2b-1` as before, and the ITSO verdict stays **`WITHHELD`** at `47d2e0b8…`/`3964` (`RS-14`).
No security acceptance is signed on the operator's behalf, no environment limb is re-opened
(`RS-35`, `RS-36`, `RS-48` stand as written), and the KEV catalogue was not read first-party.
No rendered pixel (`BLK-WEB-RENDER`), no POSIX mode (`BLK-POSIX-MODE`), no SIGTERM delivery
(`BLK-SIGTERM`), no image, no provider probe and no egress is claimed. The suite totals at
`fbc9f0c`, `3c874a8`, `d46cd40` and `9478b21` are **not** re-run; the reader differential
remains self-referential (`D-36`'s own wording); and `F1`…`F13` is validated as behaviours,
not as an enumerated id set (`RS-37`). Nothing in `W2`…`W11` or `T3` is validated
(`RS-20`).
