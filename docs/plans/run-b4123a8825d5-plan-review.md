# Run `b4123a8825d5` — plan-review record (phase `dev`, step `plan-review`)

**Reviewed:** `docs/plans/run-b4123a8825d5-plan.md` revision 1 (`7f12547`, rewritten by the
console at `ccaf880`) and `docs/tasks/run-b4123a8825d5-decisions.md`.
**Phase:** `dev`, so `agents/team_lead.md` rule 10 governs: nothing blocks, and every open
item becomes a reservation with an owner and a reopen condition.
**Verdict:** **approve with changes.** No increment is dropped, no scope change, no blocking
finding. Twenty corrections adopted; twelve reservations and twelve store rows added; four
operator authorisations recorded (plan §14).

## 1. How the review was run

The draft was read in full against `spec/orchestrator_gui.md` (63 live clauses, 63 `*Check:*`
limbs), the register, `AGENTS.md`, `docs/team-workflow.md` and the landed code. The Project
Lead's review was dispatched as part of the first wave (nested delegation was unavailable to
it, so the primary thread dispatched), together with three targeted follow-ups chosen from the
gaps the primary thread measured; a second wave closed the three gaps the first could not
close itself.

| Wave | Role | Scoped assignment | Result |
| --- | --- | --- | --- |
| R1 | `team_lead` | full plan review, five measured inconsistencies, role-coverage ruling | verdict, 13 findings, corrected arithmetic |
| R1 | `product_designer` | applicability, W3/W6 review coverage, artifacts, WCAG contract | 12 findings, 10 contract additions |
| R1 | `tester` | 63/63 map, floor, module set, guard moves, validate checklist | 10 findings, floor 1860, `Ran 193` measurement |
| R1 | `developer` | feasibility, file-level accuracy, route semantics, previews | 12 findings, two drafted flags withdrawn |
| R2 | `dba_dwh_specialist` | the twelve unrecorded store rows, transaction claims | 12 `DBA-OG` rows, 5 corrections |
| R2 | `itso` | `13.2` demotion, `13.3`/`13.5`, design-substrate amendment | 2 reservations, 7 findings |
| R2 | `architect` | network allowlist, `503` split, service entry point | 3 rulings |

Every consultation was read-only; no child created, modified or deleted a file. Nine
specialists were consulted across the plan and review steps (three consultation waves plus the
lead, then two review waves of four and three parallel consultations).

## 2. Findings and dispositions

| # | Finding (role) | Sev | Disposition |
| --- | --- | --- | --- |
| 1 | "Seventeen decisions" against 16 `RD` rows (lead) | med | corrected to 34 |
| 2 | "Twenty rows" of reservations against 23 `RS` rows (lead) | med | corrected to 47 (35 `RS` + 12 `DBA-OG`) |
| 3 | "Eight consultations / eight subagents" and "three waves" against nine specialists in waves 0–3 (lead) | med | corrected in §3 |
| 4 | `DBA-01`…`12` imported by reference, so twelve reservations had no owner or reopen condition (lead) | high | `RD-78`, register §2.2 |
| 5 | Designer review absent from W3 (`/profiles`) and W6 (asset, three mutating controls) (lead, designer) | high | assigned, `RD-86`…`RD-89` |
| 6 | `R-OG-14.4`'s opener limb unimplemented and unowned; `reader.py` marked "unchanged" while the amendment needs a private handle (lead, developer) | med | `RD-84`, `W1` |
| 7 | `RD-74`'s module list names a module no increment creates and omits one it does (lead, tester) | med | `RD-79`, eight modules |
| 8 | `R-OG-13.4`'s delivered selection rule unassigned (lead, tester) | med | `RD-85`, `W4` |
| 9 | `R-OG-13.2` counted in scope yet unassertable, with no reservation (lead, tester, itso) | med | `RS-86`, source claim |
| 10 | "Eleven guard modules, `Ran 210`" has no referent in the repository (lead, tester) | high | `RD-81`, named twelve-module set at `Ran 193` |
| 11 | Floor 1805 contradicts the plan's own "200 new items"; it also cited `MIN_TESTS = 55` (lead, tester, developer) | high | `RD-80`, 1860 plus per-module floors, `RS-90` |
| 12 | "63/63" reads as demonstrated coverage when 8 clauses carry no behavioural check (tester) | high | `RS-88`, §10.3 restated |
| 13 | `NETWORK_ALLOWLIST` wording would drop `acpgen/gui.py` and `bridge.py` and fail R-A-48 (developer, tester, architect) | high | architect ruling, split equality, §6.3 |
| 14 | `web --service` dispatch is unclaused and would redden four green `StartupTests` items (developer, architect) | med | withdrawn, `RD-83` |
| 15 | `bridge --check` is unclaused and unbuilt (developer, architect) | med | withdrawn, preview is the unit invocation |
| 16 | W5 claims `R-OG-8.6` but serves no route (developer, architect) | med | `RD-82`, `8.5`/`8.6` at W6 |
| 17 | `orchestration/__main__.py` sat in no lane and `seed_orchestration.py` in two (lead, developer) | med | `RD-92` |
| 18 | Preview URLs malformed; the degraded-store opt-in is needed on every served row; `cwd` unstated (developer) | high | `RD-93`, `DBA-OG-11` |
| 19 | W0's golden has no home, and `run_state` must also return the current step (developer) | med | `RD-91`, `RD-94` |
| 20 | The design substrate forbids the script and the live region the spec requires (designer, itso) | high | `RD-86`, `RS-92`, red-first at W7 |
| 21 | The existing no-`<script>` assertions in `tests/test_web_server.py` are `R-OG-4.5`'s own check today (itso) | high | guard move at W2 |
| 22 | "Two more sources" for `confirmation`; `2.2.2`, `4.1.3`, `1.4.13`, `2.3.1`, `3.2.1` all rest on "no script" (itso) | med | amendment extended, surface-scoped |
| 23 | Eight documents against seven page rows (designer, lead) | low | `RD-87`, seven |
| 24 | `aria-pressed` on a momentary refresh is invalid; a one-second `aria-live` tick abuses `4.1.3` (designer) | med | `RD-88` |
| 25 | `R-OG-4.5`'s focus limb unasserted though `app.css` already declares it (designer) | high | §4.5 assertion table |
| 26 | `index.html`'s "read-only in this build" copy contradicts the page after W6 and fails the refusal scan (designer) | med | `RD-90` |
| 27 | Only one design artifact scheduled; inventory, guidelines and checklist unassigned (designer) | med | §11, W7 |
| 28 | `RS-81`'s stale registry pin not discharged (designer) | low | W7 discharges or re-declares it |
| 29 | `1.3.4` row still says the pages carry no stylesheet (designer) | low | amended with the substrate |
| 30 | Dry-run byte identity impossible if the dry run locks, since `worker_lock` creates `<run_id>.lock` (`DBA-OG-04`) | med | `RD-95`, dry run takes no lock |
| 31 | Skip-if-held cannot separate "held" from "unknown run" (`DBA-OG-03`) | med | rotation enumerates first, `RD-95` |
| 32 | Archive naming is check-then-use and `os.replace` overwrites (`DBA-OG-12`) | med | `O_EXCL` plus a raise-rather-than-overwrite check |
| 33 | The spend is last, so rollback unspends and the token replays (`DBA-OG-08`) | med | `RS-95`, "at most once applied" |
| 34 | No fixture expresses the refusal states the service must answer (`DBA-OG-10`) | med | §10.5 expanded, one fixture per refusal row |
| 35 | A mutation can make the poll answer `503` reading as corruption (`DBA-OG-01`) | high | `RS-97` |
| 36 | Skip identity is a census with four latent sites elsewhere (tester) | med | `RS-89`, static limb |
| 37 | `R-OG-10.7`'s `404` needs the page's own `Origin`, or `403` answers first (tester) | low | restated in W6 evidence |
| 38 | `RS-80`'s exemption predicate has no owning module (tester) | low | `test_web_hygiene.py`, `RD-79` |
| 39 | `R-OG-13.3`'s check contradicts `R-OG-13.5` (itso) | med | `RS-87` |
| 40 | Two additive `state.py` methods are not enough: the audit write must join the caller's transaction (dba) | med | §4.1 corrected |

## 3. What the review confirmed, not corrected

- The clause arithmetic: 55 in scope + 5 refusal-rendered + 3 deferred = 63 live.
- `RD-70`'s mechanism: the spend rolls back with the mutation, so no `declined` audit row.
- No schema change is owed: `audit` exists, `user_version` is never written, `application_id` is one read and one write.
- Route semantics: pattern before method, `405` with the row's own `Allow`, unknown path `404`, exactly three mutating rows.
- W1 → W5 → W6 `PENDING` removals are forced and green against `DECLARED_COUNT = 23`.
- W0's `run_state()` extraction is byte-safe: no module outside `views.py` renders the state words.
- `views_json` importing no `sqlite3`, `socket`, `http`, `state` or `mcp` remains the right boundary.
- `RS-72`'s two measurements (`ENOTSUP` under `/mnt/c`; `AF_UNIX` absent on the driver) stand.
- The measured baseline reproduces: `Ran 1660 tests`, `OK (skipped=11)`, 93.1 s at `ccaf880`.

## 4. Conflict resolution order applied

`agents/team_lead.md` precedence: architecture first (the allowlist split, the `503` split, the
single entry point), then security (the `13.2` demotion and the `13.3`/`13.5` ruling are
ITSO's, and neither is overridden), then UX (the designer's contract additions and the
substrate amendment), then the most recent spec on conflict, then the tester's verification
design, and rule 10 for every remaining item.

## 5. Operator authorisations recorded, not asked

Plan §14 lists the four: the task-branch-only delivery boundary; a separate `spec/` write that
would pin six clause corrections; acceptance that W5/W6 land at seam level with `503` live;
and the auto-refresh decision behind `RD-86`. In `dev` none blocks, each is in the register,
and the answers the operator writes in the register are binding.
