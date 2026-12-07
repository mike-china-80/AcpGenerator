# Plan-review record — `achat` web-purchase CLI, V1

| Key | Value |
| --- | --- |
| Purpose | The durable record of the ten read-only consultations held during the **plan-review** step for [`spec/achat-web-cli.spec`](../old_spec/achat-web-cli.spec), and the reconciliation the plan revision v2 applies. Before this file, no consultation of either step existed outside a chat transcript; `agents/team_lead.md` rule 5 and `AGENTS.md` ("Planning") both require each contribution to be recorded, and a digest whose IDs resolve to no artifact counts as no consultation (`F-TL-03`). This file closes that defect for the review step only. |
| Date | 2026-12-06, UTC |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0` at `9cbd867`. Read-only: no seat wrote, staged or committed; the only worktree change is the pre-existing `M spec/acpgen_and_monitor.spec`. |
| Method | Two waves, one generic child per role, each given its role id, the exact `agents/<id>.md` path and the order to read `AGENTS.md` first. Wave 1: `team_lead`, `product_designer`, `itso`, `spec_specialist`. Wave 2, focused by wave 1: `analyst`, `architect`, `dba_dwh_specialist`, `developer`, `tester`, `documentalist`. Nested delegation is unavailable in this client, so the Project Lead's assignment sheet was dispatched from the primary thread. All ten seats reported; none was unavailable. |
| Not recoverable | The contributions of the **plan** step (ten seats, three waves) were delivered as chat results and were never written to an artifact. Their IDs (`G-1…G-7`, `AW-1…AW-3`, `ACW-01…12`, `IT-S1…S8`, `DBI-01…08`, `RW-01…06`, `DOC-01…08`, `D-ACHAT-01…06`, `F-SPEC-01…03`, `AW-R-01…23`) therefore had no body a reviewer could test. Every body below was **re-derived** in this review by the seat that owns the dimension; where a re-derived body supersedes the earlier one, it does so explicitly. |

## 1. Facts every seat measured

| Measurement | Value |
| --- | --- |
| `HEAD` | `9cbd867`; 21 commits ahead of `origin/task/acpgen-v2.3.0` |
| `origin/main` | `71d4fa8` "initial": **76 files**, no `achat/`, no `tests/`, no `acpgen/`, no `spec/acpgen_and_monitor.spec`; `pyproject` scripts `acpgen` only, include `["acpgen*"]` |
| Local `main` | `e199c13`, 3 ahead of `origin/main`, same absence of code and tests |
| Authority committed at `HEAD` and at `5ce5d71` | `ef668c20…` / **3237** lines — the pin is satisfied by the commit |
| Authority on disk | `5364a72a…` / **3251** lines — the uncommitted 14-line write (`OD-1`) |
| Request / monitoring | `64d175dc…` / 186 lines; `8140ed22…` / 127 lines |
| Suite at `9cbd867` | `Ran 1419 tests in 59.864s`, `FAILED (failures=1, skipped=11)`; the failure is `test_spec_blob_pin.py:384`, caused only by the dirty tree |
| `pyproject` | runtime `ruamel.yaml` only; extras exactly `["db","test"]`; `packages.find.include = ["acpgen*","achat*"]`; six package names refused as substrings |
| `achat/` | 3536 source lines, 15 files; 4538 test lines, 12 modules; eleven subcommands (`test_achat_layering.py:88`); `EXIT_USAGE = 2` in `achat/errors.py` |
| `docs/design/` | exactly five `surface:` markers; every page carries one `Derived from:` resolving to one `spec/acpgen_and_monitor.spec` heading (109 headings, none purchase-related) |
| `.gitignore` | `:16` `.achat-cli/`, `:17` `rapport-*.html` |

## 2. Contributions

Each entry gives the dimension, what the seat contributed, its blocking count, and what it could not verify. Rule bodies are normative: RFC 2119 keyword, stable ID, acceptance check.

### 2.1 `team_lead` — governance

Nine findings; seven blocking: `F-TL-01` spec gate owed at this boundary and deferred to `I1`; `F-TL-02` blocking findings not pinned into the governing spec before review; `F-TL-03` the consultation record is not reviewable; `F-TL-04` the increments are cut from a base that carries none of their dependencies; `F-TL-05` an architect recommendation overridden by a plan default; `F-TL-06` request §13 deviations declared decided by the plan; `F-TL-07` deferrals read as accepted and the run phase unrecorded. Non-blocking: `F-TL-08` `packages.find` under-stated; `F-TL-09` baseline drift.

Rule-6 pre-check of the open decisions: `OQ-1` operator-owned, with (b) *discard* available only as an explicit deletion authorisation, because AGENTS.md requires approval to delete content the agent did not create; `OQ-2` **not** operator-owned as posed — rule 1 makes the architect's entry point final until the architect re-recommends; `OQ-3` operator-owned with (b) *amend v2.3.0* withdrawn; `OQ-4` **auto-resolved** to (a) on rule 2 and `agents/itso.md` §1.

Verdict recorded at the time: **refused for approval at revision v1**. The refusal was of the governance state, not of the scope.

Could not verify: the full suite (ran `test_spec_blob_pin` only), the previous consultations, the run state, the hour estimate.

### 2.2 `analyst` — requirements

Twelve re-derived findings (`ACW-01…12`) with bodies, plus seven new coverage gaps (`ACW-13…19`). Blocking: `ACW-01` integer note (confirms `D-03`); `ACW-02` `score` undefined and model-supplied (confirms `D-05`, but the formula is still unpinned); `ACW-03` a dated header versus a byte-identical re-render; `ACW-04` `--yes` scope; `ACW-05` `statut` transitions; `ACW-06` `--dry-run` state and marking; `ACW-07` the JSON/table output contract; `ACW-08` isolation with no observable consequence; `ACW-09` the positional colliding with eleven subcommands; `ACW-11` report default and `--no-rapport` scope; `ACW-13` request §2/§5.5 name `délai`, `avis` and `mode de livraison`, which no field, increment or check carries; `ACW-14` model intervention 2 (which sources, in what order) has no increment; `ACW-15` `--vendeur` and the `--sources` default appear in no increment or check; `ACW-16` normalization, dedup and top-N have no check.

Non-blocking: `ACW-10` persistence contract; `ACW-12` request §13 deviations need operator-accepted rows; `ACW-17` "in parallel" is unasserted; `ACW-18` "confirm or modify" has no modify path; `ACW-19` URLs and decisions are not traced.

Increment corrections: §0 says eight increments but §3 lists nine; the whole §6 option surface belongs in `I2`; `I6` splits into gate 1 and the payment guard; `I5`'s `file://` preview is the second public preview.

Functional gate **withheld** until every blocking row has an owner, a pinned rule and a check.

### 2.3 `architect` — architecture

Six findings, four blocking. **`ARCH-01`** — the plan's stated ground for rejecting the architect's entry-point hook is wrong: a `from achat_web import cli` inside `main()` reddens `test_achat_static_scans.ThirdPartyTests.test_achat_imports_the_standard_library_only` (the third-party set has no first-party exemption), not the network scan, and a `runpy.run_module` hook stays green. Both were probed. The decisive ground is that `achat bogus` and `achat aspirateur` are lexically indistinguishable, and `test_achat_token_surface.py:208` plus `test_achat_exitcodes.py:158` pin the misuse contract. **The earlier hook is withdrawn; final recommendation (a), a separate `achat-web` console script plus `python -m achat_web`.** Deviation requiring operator authorisation: request §6's `achat "<intention>"` form.

`ARCH-02` the pinned offer key set with types and a `SCHEMA_VERSION`, compared by `AC-07`, with the renames `prix→prix_cents`, `note_sur_5→note`, `score→score_milli` listed as deviations. `ARCH-03` the dedup key fixes the function but not *canonical*: drop query, fragment, default port and trailing slash, lowercase the host, NFC-normalize and collapse whitespace and case-fold seller and title, and resolve collisions by a pinned total order. `ARCH-04` `offre_id` must be content-derived, or the tie-break is not total across processes. `ARCH-05` `I2`'s "no file written" contradicts `D-15`'s "one run record". `ARCH-06` the writer boundary is unscanned in `achat_web`.

Non-blocking: `ARCH-07` the never-instantiated transport factory is false comfort without a test that injects through it and proves fail-closed; `ARCH-08` a provider failure must degrade like a source; `ARCH-09` the clock rule must be scoped to `achat_web`; `ARCH-10` `I1` gates before the contract exists, so the code becomes the spec.

Confirmed the run-kind/no-migration reading (`state.SCHEMA` has no CHECK, `attempts.result` TEXT, `views.run_state` degrades to `pending`) and the one-way dependency. Could not verify the full suite or `dist`-level behaviour of two console scripts.

### 2.4 `dba_dwh_specialist` — data layer

Seven findings. No impact on the RDV, `CDC_view`, GoldenGate, `acpgen` or Oracle: the purchase component writes only to the local state root and adds no table, column, migration or CDC path. `DBA-01` the run kind really is unconstrained, **but step names pass `state.SAFE_COMPONENT`** (`[A-Za-z0-9][A-Za-z0-9._-]{0,63}`, casefold-unique), so the nine names are constrained; `USER_VERSION 1` survives. `DBA-02` `Store.finish_attempt` applies `redact_text` to the serialized `result`, so scraped free text with a header shape yields **invalid JSON** (measured, 3 of 3), and a key-shaped secret stays in clear — the payload must be a code-only envelope and the free text must go to the transcript writer. `DBA-03` writable step status is exactly `pending|running|passed|failed`; `statut` belongs in the terminal step's result. `DBA-04` ordering integer cents across currencies is not a total order; one currency per run, a second refused. `DBA-05` nothing distinguishes a rehearsed run from an executed one; `dry_run` must be recorded. `DBA-06` the request's own `--rapport rapport.html` example leaves an untracked file in the repository root. `DBA-07` record `schema_version` and guard any JSON1 query with `json_valid`.

Withholds acceptance of `I7` until the schema-object assertion, the corrupt-and-leak fixture, the four-word status assertion, the dry-run discriminator and a read-only post-run pass exist.

### 2.5 `itso` — security

Advisory consultation with feed and UTC stamp: NVD, EPSS, OSV and GitHub Advisories answered this time; **CISA KEV and the PSF advisory page were unreachable** — the position of the plan step stands, so no live closure can be approved today. Six findings, all blocking. `SEC-PIN-1` the uncommitted write is a **security-governance clause**, not an environment row: it consigns "every ITSO recommendation raised after the implement pass" to the next release, which reclassifies findings in the spec instead of the ITSO and is not a time-bound operator acceptance. `SEC-WEB-1` a pinned `urllib.request` importer is a naming allowance, not a control: V1 must perform no network request, the import must live in one factory the CLI never instantiates, and `webbrowser` must stay forbidden. `SEC-WEB-2` gate 2 must read the literal `pay` from a TTY, both confirmation fields must be written by code only and discard inbound values, no prompt may name a payment instrument, and the recording adapter must raise before any state write. `SEC-WEB-3` redaction must run on the object graph before serialization through the single key-aware implementation; `redact_text(json.dumps(...))` was measured to leave `"password"` and its value in clear, and to break the JSON when a header shape swallows the closing quote. `SEC-WEB-4` a closed exit-code table, with a refused confirmation never sharing the usage code. `SEC-WEB-5` no invented price, URL-safe warnings, one attempt per source. `SEC-WEB-6` escaping and `href` scheme allowlisting, which the external-resource scan does not cover. `OBS-2` `transcripts.update_line` serializes without `redact`; callers not traced.

`OQ-4` is determined and must be recorded as `auto (recommended, itso) → (a)`; the operator must not be prompted. `OQ-1` (a) is the only option that produces a reviewable blob, and only with `SEC-PIN-1` applied; (c) is not safe inaction.

### 2.6 `developer` — feasibility

Ten findings, six blocking. `DEV-01` the grant "the script entry only" is insufficient: `[project.scripts]` gains `achat-web`, and `packages.find.include` gains `"achat_web*"` — setuptools already matches `achat*`, the include entry exists so `test_suite_size.first_party_packages()` (which strips the glob) yields the allowlist. `DEV-02` `achat_web` is not importable from the directory the suite runs in: the editable finder maps only `achat` and `acpgen`, so each new test module must insert `REPO_ROOT` on `sys.path` (the repository's own precedent), or the shared venv is re-installed — which the plan does not authorise. `DEV-03` `origin/main` carries no `achat/`, no `tests/`, no `acpgen/`, so no increment can run there. `DEV-04` the "one `urllib.request` importer" pin is **not expressible** with the shipped helper, which reduces every import to its top-level name, so a pin on `urllib` would forbid `urllib.parse`; `AC-12` must state the AST predicate. `DEV-05` the amendment types are partly wrong: `MIN_TESTS` is a floor and must not be raised; `test_acpgen_packaging` needs **no** amendment; `test_runner_parity` is an equality and interacts with `DEV-02`. `DEV-06` the design page's `Derived from:` must resolve to an authority heading, so the writer has a dependency on the authority.

Non-blocking: `DEV-07` the rendered artefact must not name its own timestamped filename; `DEV-08` the accepted TTY path is unverifiable on this interpreter (6 `skipIf(PTY_SKIP)` sites), so a skip is *unverified*, not a pass; `DEV-09` the estimate is 0.88 test lines per source line against the shipped layer's measured 1.28; `DEV-10` `I5` is not independent of `I3`.

Confirmed as correct and untouched by this work: the three `achat/`-scoped scans, and `achat bogus` → rc 2 under recommendation (a).

### 2.7 `tester` — verification

Eleven findings, ten blocking. `TST-01` the "planted-violation control" claim is false for two of three families and the table has no Control column. `TST-02` no increment is executable on `origin/main`; evidence must name a reviewed commit SHA. `TST-03` rc 2 for a refused confirmation contradicts the shipped contract (`test_achat_confirm.py:298` returns `EXIT_FAILURE`); a closed table `0/1/2/3/4/130` is required. `TST-04` escaping and scheme allowlisting are unproven. `TST-05` the confirmation fields are not proven code-only. `TST-06` determinism versus a dated header. `TST-07` 80 columns is asserted without a wrapping assertion, and the shipped `presentation.wrap` gives every line the same indent (the `index == 0` ternary is a no-op), so a naive check passes wrongly. `TST-08` "the request's key set" is undefined and contradicts `D-03`/`D-05`. `TST-09` **`AC-12` passes vacuously today**: the scan over an absent `achat_web` returns empty sets, so the equality holds on an unimplemented tree — a file-set equality guard is needed. `TST-10` `RW-01…06` have no body; the amended table supersedes them.

The amended table (`AC-01…AC-13`) with one control per row is reproduced in the plan's §7. `TST-11` (non-blocking) "`git diff` empty" is false today; use write confinement. Count discipline: `Ran N` measured once at the reviewed commit, never predicted; `MIN_TESTS` never raised; skips stay 11 unless justified row by row.

Verdict: **not approved as written**.

### 2.8 `documentalist` — documentation and release

Eight findings, six blocking. `DOC-F1` open `v2.4.0`: `docs/releases/v2.3.0.md` is anchored to one landing set, one blob and one verdict, and the purchase work cannot belong to it; a released document may be corrected only as a correction of fact, never as a capability. `DOC-F2` a release document must not link a path absent from its landing commit; while `v2.3.0` is unpublished the next number is re-decided, not assumed. `DOC-F3` four carriers are assigned to nobody: `tests/test_release_docs.py` (hard-codes `v2.3.0` at line 137 and its `RELEASE` path), `docs/monitoring.md`, `docs/design/README.md`, `docs/achat-monitoring.md`. `DOC-F4` `CHANGELOG.md` forces an entry per increment, so the documentalist is required at **each** landing, and each task note carries the four pin fields. `DOC-F5` three rule bodies survive, five do not. `DOC-F6` `docs/achat-monitoring.md:335` says the static report "will be its only writer" of the reserved `reports/`, which `D-08` contradicts; the guide sentence must be corrected in the same landing. `DOC-F7` no test reads the documentation index. `DOC-F8` a new design page's obligations.

Re-derived bodies: `DOC-05` (one English live text per component, the French request byte-unchanged and declared non-normative by a keyword-free sentence), `DOC-06` (no ambient wall-clock read inside the renderer and no duration or elapsed value inside the artefact; the header date of request §8 is an explicit input to the render, so determinism means *same data and same date → same bytes*; `DRY RUN` is a fixed literal), `DOC-08` (one stated report home, worded identically in the three carriers; `.achat-cli/reports/` never created, written or read).

Documentation gate **withheld**.

### 2.9 `product_designer` — user interface

Required, not zero-impact: the scope has a five-state terminal dialogue with two safety gates and a standalone HTML artefact specified down to its cells and glyphs. The recorded contribution **over-claims**: reading order, narrow-width stacking, WCAG 2.2 AA criteria, colour-free signalling and the hanging indent appear in the digest but in no decision and no check, and `I5` claims a "design review" before any artefact exists.

Nine findings, seven blocking: `D-ACHAT-05` 80 columns with a real wrapping and hanging-indent rule, no clipping, invariance at 120 and 200 columns; `D-ACHAT-06` one function for both renderings, integer 0–5, five ASCII cells in the console and five `★`/`☆` cells in the report, floats and out-of-range refused; `D-ACHAT-07` `aria-hidden` glyph run plus the visible text `N out of 5`, `th scope="col"`, no `aria-label`; `D-ACHAT-08` no state by colour alone, a visible `Recommended` label, ratios ≥ 4.5:1 / 3:1; `D-ACHAT-09` the two gates distinguishable by their first line, gate 2 stating title, vendor and integer price and containing the word `payment`, TTY refusal without hanging; `D-ACHAT-10` request §8 reading order in DOM order and 320 px / 200 % reflow with in-cell labels; `D-ACHAT-11` the role's mandatory artefacts — wireframes, a scripted demo, inventory rows, the WCAG checklist and a review record naming commands and observed output — and no design approval before they exist. Non-blocking: `D-ACHAT-12` dark-scheme and link/focus ratios; `D-ACHAT-13` the console/HTML star split diverges from request §7.5–7.6 and must be an `OQ` row.

Corrected the plan's `test_design_checklist` sentence: the locator must resolve to an `spec/acpgen_and_monitor.spec` heading (not the purchase spec), `docs/design/demo-achat/**` is covered by the same recursion, the `component-inventory.md` set equality is a second pin, and a sixth `surface:` marker reddens the count.

### 2.10 `spec_specialist` — specification gate

Eleven findings, eight blocking. `F-SS-01` the Part C pointer must avoid `removed`, `legacy`, `superseded`, `informational`, `acheter`, `achat issue-token` and `Règle de priorité`; "superseded" — the natural wording — reddens today. `F-SS-02` the authority carries exactly 14 keywords and 14 `R-A-\d\d` items under an equality, and exactly one `## Part C` heading, so the pointer must be keyword-free and create no Part. `F-SS-03` the exact constant set is `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`; `MONITORING_*` stays; a fourth pair is owed if `F-SPEC-01` is done properly; `test_spec_truthup`'s own `PINNED_COMMIT` measures a historical `tests/` tree and does not move. `F-SS-04` the silent failure mode: constants naming a commit whose object is absent make the anchor `skipTest`, so a re-pin must never be skipped. `F-SS-05` `F-SPEC-01`'s tenth locator is decorative without a document constant, a `documents_from_disk()` entry, a `PREFIXES_BY_DOCUMENT` entry and its own sha/line pair. `F-SS-06` two of `AW-R-01…23` (entry point, provider) are open questions and must be `OQ` rows, never pinned rules. `F-SS-07` `I1`'s check cannot pass as written (`grep -c` over `spec/*` prints three lines). `F-SS-08` §9.1 is accurate: AGENTS.md names an owner for Part C only; a general component-spec ownership sentence is required and its landing needs operator approval.

Non-blocking: `F-SS-09` the `HEAD` is `9cbd867` and the committed blob satisfies the pin — the red is the working tree only; `F-SS-10` dangling IDs (`F-SPEC-02/03` have no text, slot 14 bundles two rules); `F-SS-11` declaring the request non-normative is a supersession that must be recorded, never silent.

Sufficiency: pinning the rules before implementation is right but not sufficient, because no test polices the new document's own discipline.

## 3. Reconciliation

| Subject | Positions | Resolution carried by the plan |
| --- | --- | --- |
| Entry point | Plan rejected the architect's hook; architect `ARCH-01` withdraws the hook and re-recommends (a) | `D-06` records (a) as the **architect's final recommendation**, corrects the false ground, and keeps the deviation from request §6 as an operator authorisation (`OD-3`). Rule 1 is satisfied; nothing is overridden by the lead. |
| Wrapping shape | `product_designer` said the hanging-indent shape ships in `presentation.wrap`; `tester` measured the `index == 0` ternary as a no-op | Both are right about different things: the helper block-indents, so `achat_web` implements its own renderer and `D-ACHAT-05` checks the shape it produces. `achat/` is not modified. |
| Packaging | `team_lead` said "script key only" understates; `developer` measured that setuptools already matches `achat*` but the include entry is still owed for the derived allowlist | `D-18`: exactly two pyproject hunks, in one commit; `test_acpgen_packaging` needs no amendment. |
| Report on failure | Plan: `no_match`/`sources_down` produce no report; analyst `ACW-16`/§8: the report is the only rendering of `statut final` | `D-16`: a run that reaches the analysis step writes the report with `statut echec`; only a failure before the criteria step, or `--no-rapport`, writes none. |
| Report home | Plan read `docs/achat-monitoring.md` as merely reserving `reports/`; documentalist found `:335` says the purchase report "will be its only writer" | `D-08` keeps the request's default and adds the correction of the guide sentence to the same landing. |
| `OQ-4` | Plan left it open; ITSO and lead both determine it | Recorded as `auto (recommended, itso) → (a)`; the operator is not prompted. |
| `OQ-3` | Plan left it open; lead pruned (b), documentalist recommends (a) | (b) is withdrawn by the blob-pin rule and by `DOC-F1`; (a) is posed as a release-scope authorisation, with the caveat that the number is re-decided if `v2.3.0` never lands. |
| `OQ-2` | Plan posed three choices with a default | Replaced by `OD-3`, an authorisation of the deviation the architect's final recommendation requires. |
| Design-page locator | `developer` `DEV-06`: the authority must gain a purchase heading before a design page lands; `product_designer`: the existing `## Part C — Programme monitoring` heading resolves to exactly one heading today | `D-22` uses the measured Part C locator, so V1 needs no extra authority write; if the `spec_specialist` prefers a dedicated level-3 heading it joins `I1`'s write set and the same re-pin, and the design page then cites that heading instead. |
| Base | Plan said `origin/main`; three seats measured that it carries nothing | New `OD-2`, because no active rule can pick a base that AGENTS.md itself forbids (the default branch does not carry the code). |

## 4. Residual defects this review could not close

1. The plan-step consultations remain unrecoverable; §2 of this file replaces their bodies for the dimensions reviewed, and nothing can restore the ones not re-derived (for example the six `RW-01…06` texts, which the tester's amended table supersedes).
2. `IT-S1…S8` are quoted, not verified: their bodies were never recorded and the ITSO did not re-derive eight security items from nothing.
3. The accepted TTY path is unverified on this interpreter (`DEV-08`), so `AC-05`/`AC-09` can only record a skip as unverified.
4. Browser rendering across four browsers stays the operator's manual check (`BLK-WEB-RENDER`).
5. Two mandatory advisory sources stayed unreachable, so no live closure can be approved in this run.
