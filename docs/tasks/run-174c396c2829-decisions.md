# Run `174c396c2829` — decisions and reservations (phase `dev`)

**Determine before next run**

This file is the carrier rule 10 admits (`agents/team_lead.md` rule 10, `AGENTS.md`, `agents/itso.md` §6, plan `P-OG2-05` corrected by `OG3-TL-04`). In a `dev` run nothing blocks: an open decision, a withheld verdict or an advisory — security included — is recorded here as a **reservation** with an owner and a reopen condition, and stops neither a step nor a landing. This file replaces the "request text + closure note" pair the previous record named, which no longer carries the rule.

What this file never authorises: committing a secret, signing a security acceptance on the operator's behalf, lowering an operator decision, claiming a gate green, or writing under `spec/`/`old_spec/` outside `T1`, `T2`, `T3`.

| Key | Value |
| --- | --- |
| Run | `174c396c2829`, kind `vibe`, request: implement `spec/orchestrator_gui.spec` (component v2.0), apply the operator answers, reuse the committed plan work, deliver fast in small increments |
| Phase | **`dev`** (recorded in `runs.phase`, provenance `runs.phase_source`) |
| Branch, commit | `task/orchestrator-gui`, `61122b2` at the time this carrier was written; `main` carries `d01f3b0` (merge, identical tree) |
| Blobs | component `spec/orchestrator_gui.spec` `2f38e053c3b6ccc497aa1c5891f9262e70890e75333aa45938d9633256e4374c` / 268 lines; authority `old_spec/acpgen_and_monitor.spec` `6a43e5a892e7e6f39fcf720a70e43e24fe853c32161bdd51524a57d61aa70e0f` / 3753 lines, pin `09a9e73` |
| Plan of record | [`docs/plans/orchestrator-gui-v3-plan.md`](../plans/orchestrator-gui-v3-plan.md), contributions [`-v3-contributions.md`](../plans/orchestrator-gui-v3-contributions.md) |
| Operator answers in force | [`docs/tasks/orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md) — binding |

---

## 1. Decisions this run takes itself (rule 10)

Each row is a choice taken because a `prod` gate would have stopped the step. Each names the reason, and the question the operator would have been asked.

| # | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| `RD-01` | The container half is **not built** this cycle: no `Dockerfile`, no compose, no healthcheck, no `docker stop` claim. Previews run the server on `127.0.0.1` on the host | operator answer 1 confirms it; the alternative costs a digest-pinned image and a scan record no host tool can produce here, and `CVE-2026-19553` no longer grounds it | "Confirm again that the image waits for the next cycle, or authorise the supply-chain work now?" |
| `RD-02` | `RS-09` is **closed as an event**: the interpreter lift is paid at CPython 3.14.10 (`sqlite3` 3.50.4), measured by the operator as `Ran 1569 OK (skipped=11)` and by this run as `Ran 231, OK` on the guard set | `R-A-36`'s first lift act is satisfied; re-measuring the same blob is the whole condition | "None — but the WSL interpreters (3.11.16, 3.14.4) are refused as evidence, and a future landing measured there reopens it." |
| `RD-03` | Residual in-range identifiers are **reserved, not accepted**: `sqlite3` 3.50.4 (6.8 Medium), `setuptools` 84.2.1 (5.7 Medium), `pip` 26.2.1 (7.8 High, disputed, no fix). No six-field acceptance is signed | the pip High has no upgrade path, so only the operator can sign it; a critical would have stopped the step even in `dev` and none is in range | "Accept the pip High at the landed blob in six fields with a UTC expiry, or withhold and keep the reservation?" |
| `RD-04` | The degraded-store opt-in is **implemented exactly** as the ITSO admitted it: literal `1` only, `DEGRADED` only, refuse before bind, one `WARNING` on stderr, refused when containerised, never lifting `UNMEASURED` or the `0600`-at-write refusal | operator answer 3 keeps it; narrowing it to the admitted form is the prudent reversible reading | "None — but note `ENFORCED` is unreachable on this mount, so the opt-in is the host's standing mode, not an exception (`RD-05`)." |
| `RD-05` | `ENFORCED` is **not claimed** on this host: root `0777`, files `0666`, `chmod` inert, so the honest verdict is `DEGRADED` with the opt-in and every mode claim is withheld (`RS-02`) | measured; claiming `ENFORCED` would be a false security statement | "Provide a mode-honouring volume if you want `ENFORCED` evidence, or keep the degraded mode as the operating state." |
| `RD-06` | The ITSO verdict stays **`WITHHELD` at `6a43e5a8…`/3753** and is recorded as a reservation, not as a gate the step waits on | `R-A-33`/`S1-29` make §21 a `prod` gate; the blob moved after `bc5dcca`, so no earlier verdict carries over | "None this cycle — a `prod` promotion would need the verdict re-issued plus `R-A-34`'s six-source record." |
| `RD-07` | The specification acts come **before** the code: `T1` at the component text, `T2a`/`T2b` at the authority, `T3` after the increments | `AGENTS.md` "Pin findings into the requirements before review" and rule 11, which `09a9e73` re-engaged by writing under `spec/` | "None — landing code first is the alternative, and it is the defect this ordering prevents." |
| `RD-08` | Rule 11 and `R-A-30` are read as **the spec set** (`spec/` ∪ `old_spec/`) | the authority now lives outside `spec/`, so the literal wording would leave the gate without a trigger | "Say so if you want the literal wording changed in `AGENTS.md` instead of this reading." |
| `RD-09` | The two stash entries stay **in place and unpopped**, cited by SHA (`337f3c9`, `a13c4ac`) | a pop would conflict with work that already landed as `09a9e73`; dropping is destructive and needs the operator | "Authorise dropping `a13c4ac` (superseded by `09a9e73`) and `337f3c9` (superseded by `3f197b8`), or keep them?" |
| `RD-10` | `12.4`–`12.6`, `13.3`/`13.4` and Ollama's real stop/start stay **refused**, rendered as `not in this build` rows | egress and process spawns; the no-egress rule binds any landing that implements them | "Name the increment if you want the usage probes wired, and the egress they need." |
| `RD-11` | The generated pins are **measured**, `AUTHORITY_SPEC_PATH` stays in `orchestration/delivery.py`, and no served module imports it | Part B §20.1 `V4` names that home and sits in `T2`'s *MUST NOT change* set, so moving it would owe a seventh authority locus | "None — supersedes `OD-11` of the previous cycle, whose premise (`V4` unread) did not hold." |
| `RD-12` | The plan artefacts are **new files** (`-v3-plan.md`, `-v3-contributions.md`); the `v2-*` records stay as history | the previous run's record is a landed fact, not a draft to overwrite | "None." |

---

## 2. Reservations (owner · reopen condition)

| # | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-01` | Container half out of cycle (`4.1`, `4.2` publication, `4.4`, container limbs of `4.3`/`4.8`/`4.10`/`14.5`) | `itso` + `developer` | next cycle's digest-pinned image with its scan record |
| `RS-02` | `0600`/`0700` unevidenced; mode is not a control on this mount | `developer` + `itso` | a mode-honouring host, or any non-loopback publication |
| `RS-03` | `4.4`'s clean SIGTERM unobservable (`os.kill` raises `WinError 5`; `terminate()` never enters the handler) | `tester` | a platform where delivery is observable |
| `RS-04` | Rendered-pixel and AT criteria blocked (`BLK-WEB-RENDER`); in-process structure asserted instead | `product_designer` | the first measurement of a rendered surface |
| `RS-05` | No seventh `surface:` marker, no ninth as-built page | `product_designer` | a rendered surface of its own |
| `RS-06` | Provider usage, "Test", Ollama download/uninstall and real stop/start refused | `developer` | the increment that cuts a usage or Measure/Test action |
| `RS-07` | Hub boundary has no identity, issuance or transport model; the answer route is struck | `architect` + `developer` | any proposal of a hub token route |
| `RS-08` | Design registry pin stale (`0794e92`/2907 against 3753) and contrast rows declared, not verified | `documentalist` | the commit that next touches `docs/design/README.md` |
| `RS-09` | **Closed as an event** (`RD-02`); WSL interpreters stay refused as evidence | `tester` | any landing measured under a WSL interpreter |
| `RS-10` | Write service's container-reachability limb untestable without an image | `architect` + `itso` | the first landing of an image |
| `RS-11` | Residual in-range identifiers with no fix (`OG3-R-1`, `-2`), and `R-A-34`'s six-source record owed for this blob (`OG3-R-3`) | `itso` | one row per source and identifier at the landed blob, or the operator's acceptance |
| `RS-12` | Both stash entries (`337f3c9`, `a13c4ac`) never restored | `team_lead` | `git stash list` no longer naming them, or the operator's authorisation |
| `RS-13` | Rule 11 / `R-A-30` read as the spec set (`RD-08`) | `team_lead` | the operator asks for `prod` standing or an `AGENTS.md` wording change |
| `RS-14` | The ITSO verdict is `WITHHELD` at every blob this cycle writes; it gates `prod`, not this run | `itso` | a `prod` phase, or a landing that changes the security clause set in `prod` |
| `RS-15` | `SE-2`'s earlier-event trigger names the retired `spec/acpgen_and_monitor.spec` path, so it cannot fire (`OG3-ITSO-06`) | `spec_specialist` + `itso` | the re-anchored acceptance in both carriers |

---

## 3. Operator answers in force

Restated from [`orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md), which is binding and is not edited by this file: (1) the container half is out of this cycle, UI and service on the host on loopback only, the image in the next cycle; (2) CPython upgraded to 3.14.10 with `sqlite3` 3.50.4, full suite `Ran 1569 tests`, `OK (skipped=11)`, WSL unchanged at 3.11.16 and 3.14.4; (3) `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` kept as the ITSO admits it.

No operator decision is open, so no `operator_delegate` seat was taken and **no question is returned to the console** by this step.

---

## 4. Landing log

One row per step that takes a bypass. Extended by the implement, review and validate steps.

| Step | Commit | Bypass taken | Carried by |
| --- | --- | --- | --- |
| plan | (this commit) | none: the step wrote three documents and touched no protected path | §1, §2 |
