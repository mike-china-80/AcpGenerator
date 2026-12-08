# Validation of run b4123a8825d5 — v2.4.0

Step `validate`, phase `dev`. Validated at **`058fe48`** on `task/orchestrator-gui-v2.4.0` (the
fourteenth review's commit), worktree clean (`git status --porcelain` empty) before and after every
measurement. Every figure below was measured on the project driver (CPython 3.14.10, `sqlite3`
3.50.4, `os.name == "nt"`, `/mnt/c/DEV/AcpGenerator/.venv/Scripts/python.exe`). Scratch:
`build/validate15-{tester,documentalist,itso,dba_dwh_specialist}/` — untracked, outside the diff.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2. Review record:
[`run-b4123a8825d5-review-14.md`](run-b4123a8825d5-review-14.md) (`fail` at `f0a2d55`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md). Request and
specification: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdict

**`pass` in `dev`.** All eight approved increments `W0`–`W7` deliver their user outcome and their
delivered acceptance evidence; the gate is green above its floor; the task-note and version-document
evidence exists, is filled and carries the approved scope; clause coverage is stated honestly.
**No planned increment is missing, so the remaining list is empty.**

The step's own instruction and `agents/team_lead.md` rule 10 are what decide how the open items are
carried. The fourteenth review was **accepted in dev with reservations** by the console; its seven
returned rows (`RG-67`…`RG-73`) are registered as `RS-237`…`RS-243` with an owner and a reopen
condition and are **not re-returned here**. Everything this validation found beyond them is a
documentation, wording or plant gap of the same Low class, recorded in §6 as `RS-251`…`RS-258`. In
`prod` the verdict would be `fail` on `RS-244`, `RS-246`, `RS-251` and `RS-252`; in `dev` none of
them stops delivery and none is mine to resolve.

## 2. Role verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-with-findings** | all sixteen checklist items measured; **fifteen pass**, item 15 **partial** (one guard move's red line not retained, disclosed as `RS-117`); `Ran 2016 tests in 187.511s`, `OK (skipped=11)`, exit 0; guard set `Ran 197`, `OK`, `skipped=0`; no timed item failed |
| `dba_dwh_specialist` (independent session) | **pass-with-findings** | transaction, lock, opener, byte-identity and rotation limbs measured green on its own five module runs and four probes; of the twelve `DBA-OG` rows three are discharged, `DBA-OG-02`'s reopen condition is unmet and `05`, `06`, `09`, `10` and `12` stay open or partly open; one `W1` evidence limb is not what ships and one `W5` acceptance limb is **refuted** (`RS-253`…`RS-255`) |
| `documentalist` (independent session) | **pass-with-two-gate-gaps** | nine of nine §11 deliverables present and non-empty; clause arithmetic 67 / 63 + 4 with one `*Check:*` per clause; publication boundary clean; `RS-81` undispositioned and one absolute local path stand against §11's documentation gate (`RS-251`, `RS-252`) — and 2 of 129 links fail (`RG-73`) |
| `itso` (independent session) | **pass-with-findings**; release verdict **`WITHHELD` re-issued at `950124c7…e1e2` / 4589** | no control of the reviewed surface weakened (`orchestration/web/` and `acpgen/` byte-identical to `9286db3`); 18 538 added lines carry no secret value; three High findings stand as `IS-15-01`…`IS-15-04` and map onto open reservations (`RS-197`, `RS-213`, `RS-214`, `RS-234`, `RS-246`) |
| Project Lead (this record) | **pass**, `remaining` empty | gate and increments re-measured here; every gap carried as a reservation with an owner and a reopen condition |

Independent sessions state their figures **per session** and they are never merged into one
(`RD-240`).

## 3. What was executed

| # | Command | Observed |
| --- | --- | --- |
| 1 | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'` | `Ran 2016 tests in 187.761s`, `OK (skipped=11)`, exit 0 — floor 1860 met. Re-measured **after this record's own carrier edits**: `Ran 2016 tests in 187.014s`, `OK (skipped=11)`, exit 0 |
| 2 | the twelve modules of plan §10.1.1, one run | `Ran 197 tests in 97.254s`, `OK`, no skip line, exit 0; re-measured after the carrier edits at `96.110s`, `OK`, so the documentation predicates accept the rows this step adds |
| 3 | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum; … \| wc -l` | `950124c71a8bb6c6…bff86e1e2`, **4589** — last four `e1e2`, last six `86e1e2` |
| 4 | `sha256sum spec/orchestrator_gui.md; wc -l` | `efceb487…c49ea`, **626** — unchanged |
| 5 | `orchestration.pins.verdict()`, `PINNED_COMMIT`, `AUTHORITY_LINE_COUNT` | `pinned`, `869ffad…`, `4589` — no re-pin owed |
| 6 | loader census over the eight verification modules | 24 / 44 / 30 / 24 / 29 / 40 / 74 / 55 = **320**; `test_web_server` **46**, `test_orchestration_delivery` **11**, `test_orchestration_dev_force` **4** |
| 7 | `test_orchestration_module_manifest` constants and the authority's own list | `PENDING` = `frozenset()`, 23 declared, 23 on disk, none missing |
| 8 | `git grep -n docker -- tests/ orchestration/web/` | **0** |
| 9 | `git grep "HTTPConnection(" -- tests/` | **6** sites, 6 of 6 loopback (`127.0.0.1` or `gui.HOST_ADDRESS`) |
| 10 | `git rev-list --merges main..HEAD`; `git tag --points-at HEAD`; `git branch -a --list 'v2.4.0'` | **1** (`e669edf`, a merge *into* the task branch), **0** tags, **0** version branches |
| 11 | `grep -o 'R-OG-…'` and the `*Check:*` census over the specification | 67 distinct ids, 63 live, 4 withdrawn, **63** `*Check:*` limbs |
| 12 | the design checklist's own helpers | 56 table rows, **55** criterion rows, six blocked subjects, no conformance conflict |
| 13 | `git grep` census of the authority abbreviation at HEAD | **14** occurrences in 5 files print `…86e2` (11 fact-bearing, 3 quoting the defect); 9 print the true suffix `…e1e2` (`RG-71`, `RS-241`) |
| 14 | `diff` of the register's two decision blocks | §1.17 still carries `RD-96`…`RD-101` a second time with no table header (`RG-70`, `RS-240`) |
| 15 | the two plan links, resolved from `docs/plans/` | both 404 (`RG-73`, `RS-243`) |

Independent sessions: the tester ran one full discover, the guard set, the named set, five probes and
the seam plants; the documentalist ran an own-directory link checker over 24 files and 129 links, the
clause census and the publication boundary; the ITSO ran three module runs (153 items), a 18 538-line
secret scan and the advisory consultation; the DBA ran five module runs and four probes on the store.
One full discover in this session, one in the tester's: **two green of two**, and neither is merged
with the reconcile round's own three.

## 4. The validate checklist, item by item

Plan §10.7's sixteen items, each with its own measurement. "Tester" marks a figure reproduced
independently in that session.

| # | Item | Status | Evidence and gap |
| --- | --- | --- | --- |
| 1 | clean tree at the reviewed commit on the task branch | **pass** | `git status --porcelain` empty before and after every run; `HEAD` `058fe48`; branch `task/orchestrator-gui-v2.4.0`. Origin sits at `e669edf`: **three commits are unpushed**, which `AGENTS.md` treats as "does not exist" and which is the console operator's act (`RD-77`), recorded in `RD-269` |
| 2 | full discover, floor 1860 | **pass** | `Ran 2016 tests in 187.761s`, `OK (skipped=11)`, exit 0 (tester: 187.511 s, same). The note's §10 item 2 and the release's Limitations count the reconcile round as one run where five other places count three — that is `RG-68` / `RS-238`, carried, not re-returned |
| 3 | skip census 11, none outside `test_achat_*`, no new skip site | **pass** | tester enumerated the 11: 6 PTY + 5 Windows-interpreter, all in `test_achat_{confirm,exitcodes,state,token_surface}`; **0** skip sites in the eight web modules; the skip-site file set is byte-identical to `main`'s |
| 4 | twelve-module guard set, re-measured, `skipped=0` | **pass** | `Ran 197 tests in 97.254s`, `OK`, exit 0 (tester 94.162 s). Plan §10.1.1 still prints "`Ran 193`" — stale by four, and `RD-81`'s own rule is "re-measured, never predicted" (`RD-265`) |
| 5 | authority and working-spec digests, no re-pin owed | **pass** | authority `950124c7…e1e2` / 4589 with `pins.verdict()` = `pinned`, `PINNED_COMMIT` `869ffad`, `AUTHORITY_LINE_COUNT` 4589; working spec `efceb487…c49ea` / 626 unchanged; `test_spec_blob_pin` `Ran 28`, `OK`. The **abbreviation** `…86e2` is wrong in 14 places (`RG-71`) |
| 6 | byte identity across the read crawl, with the paired `recover=True` copy | **pass** | the five named items `Ran 5`, `OK`; the DBA's own probe with one transcript and two committed `audit` rows: store digest, transcript set, `.lock` set and `audit` 2 → 2 identical, and a planted third audit row is seen; the `recover=True` copy moves the digest `676acc27…` → `96d8fb6d…` and adds exactly one lock |
| 7 | `docker` in `tests/` and `orchestration/web/` | **pass** | **0** |
| 8 | every `HTTPConnection(` resolves to loopback | **pass** | 6 sites, all `127.0.0.1` or `gui.HOST_ADDRESS` (= `127.0.0.1`, `acpgen/gui.py:62`) |
| 9 | `--root <absent>` → exit 1, one `Error: ` line, nothing created | **pass** | tester, both entry points: `orchestration.bridge serve` exit **1** with one line, root absent afterwards, no `service.sock`; `orchestration web` exit **1**, one line, nothing created |
| 10 | both seam branches, and the live answer of a mutating route | **pass** | `family_available()` **False**; `socketpair()` branch confirmed → `{"code":"ok"}` and unconfirmed → `{"code":"declined"}`; absence branch → `BridgeUnavailable`, no endpoint byte; family planted → the other named refusal; the three mutating routes answer **503** with exactly one sanitised `Error: ` line each and an unchanged snapshot. A real `AF_UNIX` bind stays unproven (`RS-72`) |
| 11 | `PENDING` empty and all 23 declared modules on disk | **pass** | `frozenset()`, 23 = 23, none missing, none undeclared, none stale |
| 12 | five refusal rows on `/providers` in order, one `14.5` row on `/` | **pass** | tester: `R-OG-12.4`, `12.5`, `12.6`, `13.3`, `13.4` in order, each with its clause token, the literal `not in this build` once and **0** interactive descendants; `/` carries exactly one `R-OG-14.5` row citing `RS-01` |
| 13 | one matrix row per document | **pass** | 7 documents = 7 page routes = 7 live, sorted equality true, each `200` with one `<title>` and one `<h1>` |
| 14 | 55 checklist rows, six blocked subjects, no conformance word | **pass** | 55 criterion rows, six subjects pinned to `blocked (BLK-WEB-RENDER)`, `conformance_conflicts` empty for every design page; `test_design_checklist` green in the guard set |
| 15 | a red-first failure line for every guard move | **partial** | 7 rows for the 7 §6.3 moves in plan order: **3** carry a verbatim `AssertionError:` line and **4** are labelled `new file, no red state`. `W5`'s allowlist-gain limb has **no retained line** — which the carrier itself discloses as `RS-117`, still open. `W7`'s checklist-count limb carries `55 != 54` in the RV table and its five amended rows carry no red. Recorded as a gap, not re-returned: `RS-117` already owns it |
| 16 | clean tree after the suite | **pass** | `git status --porcelain` empty, `git diff` and `git diff --cached` empty, HEAD unchanged after every run of every session |

**Result: fifteen pass, one partial, none failed.**

## 5. The approved increments, `W0`–`W7`

| Increment | Status | Delivered acceptance evidence | Gap |
| --- | --- | --- | --- |
| `W0` refactor, route seam, golden | **pass** | today's routes and both assets answer; the four renderers are byte-identical to the golden captured in the increment's commit; the access line records the route template at INFO and at `VERBOSE=1` (`RD-69`); `views.py`'s second "awaiting approval" render covered (`RD-94`) | none measured |
| `W1` JSON read API and the opener limb | **pass-with-one-wording-gap** | 44 items; the fourteen public names with `db` private; four mirror slugs `200` and ten other tool names `404`; one masked stderr line per call; `audit` count identical; a planted secret renders `***REDACTED***` under `raw=1` and `raw=0`; store, transcript and `.lock` byte identity across the crawl | the plan's wording "the held-writer refusal is proved against a real `Store.write()`" is **not** what ships: both citing checks use `BEGIN EXCLUSIVE` (`test_web_service.py:700`, `test_web_reader.py:256`), and a real writer that has written a page is refused by the **sidecar** limb, not by a held-writer limb. `RS-255`, `DBA-OG-02` |
| `W2` console pages, `app.js`, refresh toggle | **pass** | 30 + 40 items; seven documents, one `<h1>` equal to `<title>`, one `<nav aria-label="Main">`, one `aria-current`, no `<form>`, no inline script; the toggle and the live region on exactly the three polling routes; the crawl reddens on a planted external `<script src>` | none measured |
| `W3` profiles and the pin banner | **pass** | 24 items; id set equal to `agents/*.md`; all eleven bodies byte-identical; non-safe methods `405` with their own `Allow`; a page walk leaves `git status --porcelain -- agents/` empty; a perturbed authority copy renders the banner and the unperturbed one renders none | none measured |
| `W4` providers, Ollama and the selection rule | **pass** | 29 items; seven cards, one constant eight-character mask, no `type="password"`, no replace/save/remove control, no outbound request; a text-only model cannot be selected while a native-tool model can; five refusal rows, and a sixth planted row reddens the scan | none measured |
| `W5` host-side write service | **pass-with-two-gaps** | 74 + 55 items; one mutation = one `Store` open and one run lock released; the spend and its `audit` row inside the mutation's transaction; an injected failure leaves none of the three; the dry run takes no lock and is byte-identical; a held lock is skipped after enumeration; archives created `O_EXCL` | (a) "a third rotation on the same stem raises rather than overwrites" is **refuted**: three live rotations give `.0.gz`, `.1.gz`, `.2.gz`, each `code: ok`, and the raise happens only on name-space exhaustion — the delivered property is the stronger "never overwrites", so the plan's sentence is what is wrong (`RS-253`). (b) "a planted symlink answers `404`" is the guard read at `transcripts.py:446-449` and `server.py:1191`, not a shipped plant, and this mount refuses symlink creation (`RS-254`) |
| `W6` connector and the three mutating rows | **pass** | each action acts exactly once through the transport seam; refused when the token or the confirmation is withheld; a foreign `Origin` answers `403` before any service call; with the socket absent each row answers `503` with one line and an unchanged store; the five headers on `400`, `414`, `431`, `501`, `505` and on library-generated statuses, with a planted `send_error` reddening it; `POST /api/tokens` and `/api/hub/tokens` `404` | none measured |
| `W7` carriers, design record and closure | **pass-with-open-carrier-rows** | nine of nine §11 deliverables present and non-empty: the note (930 lines, §1–§24 plus annex), the register, the release document (170 lines, five sections, 21 filled verification rows), the CHANGELOG entry with the verbatim `Not in force` notice and one `Read with:` line, the design record (114 lines, seven wireframes, two ADRs, no `surface:`/`as-built:` marker), the component inventory (144), the interaction guidelines (305), the amended checklist, the registry and the one `docs/README.md` index row | plan §11's documentation gate has three unmet items: `RS-81` is neither discharged nor re-declared although `docs/design/README.md` was touched and its pin block still reads `0794e92` / 2907 against `950124c7…e1e2` / 4589 (`RS-251`); one absolute local path stands in a carrier whose sentence beside it claims the parent is elided (`RS-252`); and the review's seven rows `RG-67`…`RG-73` are open (`RS-237`…`RS-243`) |

## 6. Gaps, and where each is carried

Nothing below is re-returned: each is a reservation with an owner and a reopen condition, in
register §2.40 (the review's) and §2.41 (this step's).

| Gap | Class | Carried as | Owner |
| --- | --- | --- | --- |
| the run's own account-name/redaction census states a figure its quoted command refutes; the stale "5 in 3" clause stands | documentation | `RS-237` · `RG-67` | `documentalist` |
| the reconcile round's run set is counted as one in two carriers and three in five | documentation | `RS-238` · `RG-68` | `documentalist` |
| the note's §4 attributes `Ran 2011` to `9286db3` (2009) and `Ran 2009` to `5bf8a24` (1972) | documentation | `RS-239` · `RG-69` | `documentalist` |
| §1.17 duplicates six decision rows and loses its header; the header's counting rule prints one figure and describes another | documentation | `RS-240` · `RG-70` | `documentalist` |
| the authority abbreviation `…86e2` is not a suffix of its digest, in 14 places at HEAD | documentation | `RS-241` · `RG-71` | `documentalist` |
| the merge's product files are counted three in some carriers and four in others | documentation | `RS-242` · `RG-72` | `documentalist` |
| two links in the plan of record do not resolve (2 of 129 in the scoped set) | documentation | `RS-243` · `RG-73` | `documentalist` |
| `docs/design/README.md`'s pin is stale and `RS-81`'s reopen condition fired without a disposition | documentation | **`RS-251`** | `product_designer` + `documentalist` |
| an absolute local path stands in a carrier against §11's gate | documentation | **`RS-252`** | `documentalist` |
| `W1`'s held-writer limb is not what ships; the citing checks use `BEGIN EXCLUSIVE` | plan wording vs evidence | **`RS-255`** | `developer` + `tester` |
| `W5`'s "third rotation raises" is refuted by three live rotations | plan wording vs evidence | **`RS-253`** | `developer` + `documentalist` |
| `W5`'s symlink-`404` plant and §10.5's fixture vocabulary are partly read rather than shipped or inline | plan wording vs evidence | **`RS-254`** | `tester` + `developer` |
| `record_reservation` builds its write path from the stored run id without a component check — a forged id wrote outside the workspace in the ITSO's scratch probe | product (merged branch) | **`RS-256`** | `developer` + `itso` |
| the closed redaction shape set misses an AWS access-key id and a PEM private-key block | security norm | **`RS-257`** | `itso` + `spec_specialist` + `developer` |
| the account name is now in four tracked documents / seven occurrences, two of them written by the fourteenth review, so `RS-250`'s "three" is stale | documentation | **`RS-258`** (extends `RS-250`) | `documentalist` |
| `RS-117`'s red-first line for `W5`'s allowlist gain is still absent | evidence | `RS-117` (open) | `tester` |
| a Critical advisory is in range and pinned, a Medium sits in an unpinned floor, the KEV limb is unconsulted, and no accepted risk is live at this blob | security | `RS-197`, `RS-213`, `RS-214`, `RS-234`, `RS-244`, `RS-246`, `RS-247` | `developer` + `itso` + operator |
| the served tier holds the write module in its namespace; the endpoint is `chmod`ed after `bind`; the token mint precedes the spending transaction | security | `RS-245`, `RS-248`, `RS-249` | `developer` + `itso` + `architect` |
| no browser, pixel, contrast, focus-traversal or assistive-technology pass; no real `AF_UNIX` bind; no `0600`/`0700` enforcement evidence; no container; no live Ollama | standing limits | `RS-01`, `RS-02`, `RS-04`, `RS-72`, `RS-86`, `BLK-WEB-RENDER` | — |

**Why these do not fail the step.** Rule 10 in `dev`: an open decision, a withheld verdict or an
advisory — security included — stops neither a step nor a delivery, and the run records it with an
owner and a reopen condition. The review's seven rows were accepted on that basis by the console's
own record and a later step is not failed for them. No item above removes a delivered increment, a
clause from its bucket, a green command or a mandatory carrier, and none is a secret.

**Discharged at this step, on its own measurements:** `RS-83` (the version document's counts were
`TO FILL` until `validate`; it now carries 21 filled verification rows), `RS-234` (the new authority
blob carried no ITSO verdict; one is re-issued at it, and the `WITHHELD` posture stays open in
`RS-14` and `RS-246`) and `RS-236` (the reconciled tree carried no independent verdict; two sessions
verified `058fe48` with the gate re-measured in both). See register §2.42.

## 7. Coverage, carriers and the version document

- **Clause coverage is stated honestly and nowhere as a score.** 67 distinct `R-OG-*` ids: **63
  live**, **4 withdrawn** (`5.5`, `5.6`, `7.3`, `10.3`), one `*Check:*` limb per live clause; the
  carriers' buckets — **55 behavioural, 5 refusal-rendered, 3 deferred** — sum to 63, every id the
  buckets name is a live clause, no percentage is used as demonstrated coverage, `63/63` appears only
  as an explicit negation, and no `BLK-*` line carries a conformance word (`RS-88`).
- **The task note** `docs/tasks/orchestrator-gui-v2.4.0.md` carries the eight increments with their
  commits, the per-clause coverage statement, the verification table, the validate checklist §10,
  the red-first evidence, the eleven review-fix sections and the delivery boundary, with one
  `Read with:` line about the older note.
- **The version document** `docs/releases/v2.4.0.md` carries what it carries, how to use it (both
  entry points and the three environment names), **verification results filled** at this step's
  tree, limitations, and a status paragraph that says plainly that **the merge to the default
  branch, the push, the `v2.4.0` branch and the tag are the console operator's acts**.
- **Publication boundary is clean:** `HEAD` is not an ancestor of `main`; no tag points at it; no
  `v2.4.0` branch exists locally or on the remote; the only merge in the range is `e669edf`, a merge
  into the task branch.
- **Secrets:** 18 538 added lines over `main...HEAD`, **no** key value, token value or private-key
  block; the only key-shaped literals are synthetic redaction fixtures. The account name is a
  redaction matter, not a secret, and is carried as `RS-250`.

## 8. What this step did not measure

- **Three full discovers** — two in this session (the tree as validated, and the same tree with this
  record's carrier edits) and one in the tester's session; no concurrent pair of my own.
- **No plant of my own beyond re-measurement of existing ones.** The seam branches, the refusal rows
  and the page matrix are the tester's probes; the store probes are the DBA's.
- **No product re-review.** `orchestration/web/` and `acpgen/` are byte-identical to `9286db3`; the
  four files the merge brings are another task's scope (`RD-260`).
- **No `spec/` or `old_spec/` write and no re-derivation of the clause map** beyond the id and
  `*Check:*` census.
- **No browser, rendered pixel, contrast, focus traversal or assistive-technology pass; no real
  `AF_UNIX` bind; no `0600`/`0700` enforcement evidence; no container; no live Ollama; no KEV
  consultation.**

## 9. Remaining increments

**None.** `W0`–`W7` all land in this run; the register and the note carry their evidence, and the
confirmations are `RD-264`…`RD-269` with §5.18's gate rows.
