# Proposed plan — `achat` web-purchase CLI, V1 (revision v4)

| Key | Value |
| --- | --- |
| Status | **Revision v4, produced by the plan step (2026-12-06), prepared read-only. Submitted for plan review and approval; the console owns approval and the step transition.** Nine seats contributed read-only (§9). The specification gate is **WITHHELD** at the current blob and can pass only after the `OD-1(a)` write of §7.1 and its re-pin (§8.3). |
| Request | [`spec/achat-web-cli.spec`](../spec/achat-web-cli.spec) — 186 lines, French, `sha256` `64d175dc…`, committed at `a22ac7b`. It is the operator's request and defines its scope. Its reference [`spec/monitoring.spec`](../spec/monitoring.spec) is `8140ed22…` / 127 lines, gate-`GRANTED`, unchanged by this work. |
| Base of every measured value | **`1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`** = `origin/task/acpgen-v2.3.0`, the last commit that moved the contract surface. Every increment branch is cut from it by full SHA (§6 `D-48`). |
| Tree the plan is submitted from | `ffcda510b61c28d95e75e8fa17cb1024515502e5`, branch `task/acpgen-v2.3.0`, `git status --porcelain` → 0 lines, **3 commits ahead of `origin/task/acpgen-v2.3.0`** (all docs: `CHANGELOG.md`, `docs/plans/**`). `git diff --name-only 1aaa4e2 ffcda51 -- spec/ achat/ orchestration/ tests/ pyproject.toml` → **empty**. The tip moved twice while this revision was prepared; that is why the base is a SHA and never `HEAD`. |
| Authority blob | on disk and at `ffcda51`: `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines. Pinned in `tests/test_spec_blob_pin.py:82-84`: `ef668c20…` / **3237** at `PINNED_COMMIT` `5ce5d71`, so `test_spec_blob_pin` is **red at a clean tree** (`Ran 26 … FAILED (failures=1)`, `skipped=0`). |
| Contributions | [`achat-web-cli-contributions.md`](achat-web-cli-contributions.md) — the nine contributions of this step, every rule body and every `*Check:*` line. [`achat-web-cli-review.md`](achat-web-cli-review.md) holds the earlier plan-review pass. |
| Gate | **WITHHELD** at `5364a72a…` / 3251. The standing ITSO verdict at `ef668c20…` / 3237 is **void** for every later blob. |
| Mode | read-only. This step wrote only this plan and its contributions record. No `spec/`, `achat/`, `orchestration/`, `tests/` or `pyproject.toml` byte was written. |
| Language | Generated content is English (`AGENTS.md`, "Language"). The French request stays byte-unchanged and is non-normative (`D-10`). The conversation with the operator stays French. |

---

## 0. What revision v4 changes, and why

The operator answered the five open decisions of revision v3. Revision v4 folds each answer into a decision, a carrier, an increment and a check, and repairs what the nine consultations measured wrong in v3. The corrections, in order:

1. **The base is a SHA, not the tip** (`TL-01`, `AR-01`, `AN-7`). v3 called `1aaa4e2` "HEAD, 0/0 vs origin"; the tip is `ffcda51`, 3 ahead and unpublished. `D-27` is amended by `D-48`: base `1aaa4e2` by full SHA, ancestor of `origin/task/acpgen-v2.3.0` at cut time, later documentation absorbed by merge, never by rebase or by advancing the base.
2. **The authority write is two commits, not one** (`DV-01`, `DV-02`). A commit cannot name its own blob, so `C1` writes and `C2` re-pins; `PINNED_COMMIT` must name a commit that already carries the blob. Naming an unreachable commit makes the locator tests **skip** and still print `OK`, so `skipped=0` is part of the proof.
3. **The write set is enumerated, not asserted** (`TL-02`, `SS-01`…`SS-04`, `DV-03`…`DV-08`, `TST-01`): authority hunk A (lines 10-20 → one keyword-bearing `R-A-15`), hunk B (`### 11.3` carrier), hunk C (keyword-free purchase pointer, `PD-01`), `tests/test_spec_truthup.py:464` `range(1, 15)` → `range(1, 16)`, one `### Changed` bullet, one task note. Counts move to 15 items / 15 keywords / 15 `*Check:*`; the `S1` list stays 23; `AMENDED_BLOCKS` does not move. LF-only (`DV-07`).
4. **The Version row does not move in `W1`** (`SS-03`, `AR-02`, `TL-03`, `AN-3`, `DOC-11`). `OD-4(a)` opens `v2.4.0` in the register and in `docs/releases/v2.4.0.md`; the authority `Version` row moves once, at `I8`, together with five pinned literals and the `SE-1`/`SE-2` re-decision (`OD-9`).
5. **The four reservations are written rows, never media** (`IS-SEC-02`…`05`, `AR-05`, `DBA-09`, `DBA-10`, `PD-07`, `DOC-17`): owner, reopen, dated expiry, no `SE-2` earlier-event copy, no dormant module, and a disambiguated `BLK-WEB-RENDER-ACHAT` because the bare token already belongs to another owner.
6. **`OD-8(b)` splits the fixture tree in three** (`AN-4`, `AR-06`, `DV-10`, `DBA-12`, `PD` §6): `synthetic/` canonical, `golden/` report bytes, `operator/` operator-owned with `PROVENANCE.md`. The corpus moves `BLK-WEB-EGRESS`; it does not close it, and it changes no acceptance expectation.
7. **The acceptance set is closed at thirty-two rows with two commit cells each** (`TST-01`…`TST-04`, `D-40` superseded by `D-50`), plus three check-discipline rules: line-anchored patterns, a positive control over an absent universe, and no claimed rendered or live measurement.
8. **`DBA-07` is withdrawn, not corrected** (`DBA` §5): SQLite JSON1 is compiled in but used nowhere; a `json_valid` guard would have no subject and no `ALTER` path. `DB-WEB-3` is reworded and the plan no longer claims the guard is created.
9. **The release number is derived, never typed** (`DV-12`, `DOC-13`, `D-43`): `docs/plans/acpgen2-plan.md:83,106` assigns `docs/releases/v2.4.0.md` to a plan withdrawn at its own `OD-15`; `v2.4.0` stays this work's number, and `I8` re-checks it.
10. **The console renderer and the report gain pinned vocabularies** (`PD-03`…`PD-06`): six columns at 80/120/200, a hanging-indent wrap modelled on `acpgen/selection.py:321-324` (**not** `presentation.wrap`, which does not exist), one confirmation token, a closed `statut` set, and a closed `motif_echec` set.
11. **Each increment states a user outcome, a preview and test steps** (`AN-13` carried, `TL` §5.9), and the order gains `I0a`, `I0b`, `I1a`, `I3b`.
12. **Every measured statement names its commit** (`TL-01`): `1aaa4e2` appears as the base and in `from → to` records, never as "HEAD".

Revision v3 remains the record of the nine-seat pass of 2026-12-05; v2 and v1 remain superseded and their line numbers are not citable.

---

## 1. Baseline, measured

| Measurement | Command | Result |
| --- | --- | --- |
| Base | `git rev-parse origin/task/acpgen-v2.3.0` | `1aaa4e2…`; `git merge-base --is-ancestor 1aaa4e2 origin/task/acpgen-v2.3.0` → rc 0 |
| Tree submitted from | `git rev-parse HEAD`; `git status --porcelain` | `ffcda51…`; 0 lines; `git rev-list --left-right --count origin/task/acpgen-v2.3.0...HEAD` → `0 3` |
| Contract surface since base | `git diff --name-only 1aaa4e2 ffcda51 -- spec/ achat/ orchestration/ tests/ pyproject.toml` | empty |
| Full suite at `ffcda51` | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests in 55.0s`, `FAILED (failures=1, skipped=11)` |
| The one failure | the same run | `test_spec_blob_pin…test_the_authority_blob_is_the_pinned_blob`: `'5364a72a…' != 'ef668c20…'` |
| Governance modules | `… -m unittest test_spec_truthup test_release_docs test_spec_authority test_acpgen_packaging` | `Ran 65 … OK`; `test_spec_truthup` alone `Ran 43 … OK` |
| Skips | `-v` filtered on `skipped` | 6 PTY, 1 Windows mode-zero, 4 POSIX owner-only |
| Normative budget | `grep -oE '^\*\*R-A-[0-9]{2} \(' … \| wc -l`; keyword regex; `grep -o '\*Check:\*' \| wc -l` | items **14**, keywords **14**, `*Check:*` **15** — the operator's clause added a marker with no item |
| Clause self-check | `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` | **2** where its own check claims 1 |
| Existing product | `wc -l achat/*.py achat/monitoring/*.py` | 3536 source lines, 15 files, eleven subcommands; no provider, HTTP client, extractor, offer model or renderer |
| `achat_web` | `git ls-tree -r --name-only 1aaa4e2 \| grep -c '^achat_web/'` | **0** |
| Fixtures | `ls tests/fixtures` | `golden metadata models`; no `web/` tree |
| State schema | `state.SCHEMA` in `:memory:` | `{attempts, runs, steps, tokens}`, `USER_VERSION = 1`, `APPLICATION_ID = 0x41434854`, journal `delete`; JSON1 used nowhere |
| Packaging | `pyproject.toml:18-27` | runtime `ruamel.yaml`; extras exactly `["db","test"]`; include `["acpgen*","achat*"]` |
| Release answer | `delivery.spec_release('.')` | `v2.3.0`; `docs/releases/v2.4.0.md` absent |
| Ignored artefacts | `.gitignore:14-17,23` | `.achat-cli/`, `rapport-*.html`, `build/` |
| Delivery in flight | `docs/tasks/acpgen-v2.3.0-review.md` | revision 3, pass 5, **not accepted**, blocking `C-1` (`orchestration/views.py:249`) |

The tree is red **before** this plan runs, for a cause this work does not own (`D-57`). No purchase increment may be cut from a red base, so `I0b` is the first work increment and it restores the pin.

---

## 2. What the five answers settle

Each row is settled and not re-litigable. `auto` rows were resolved by a rule before being posed (`agents/team_lead.md` rule 6).

| OD | Answer | Decision | Carriers | Increment | Accepting check |
| --- | --- | --- | --- | --- | --- |
| `OD-1` | (a) amend the consignment clause | `D-44` | authority hunk A + `### 11.3`; task note `i0b`; version document §6 | `I0b` | `AC-21`, `AC-29`, `AC-30` |
| `OD-4` | (a) open `v2.4.0` | `D-43`, `D-49` | register; `docs/releases/v2.4.0.md`; authority `Version` at `I8` | `I8` | `AC-22` |
| `OD-6` | (a) sign four reservations | `D-45` | task note `i8`; version document §6 §9 | `I2a`, `I8` | `AC-23`, `AC-28` |
| `OD-7` | (a) `AGENTS.md` ownership landing | `D-46` | `AGENTS.md`; task note `i1` | `I1a` | `AC-24` |
| `OD-8` | (b) operator-recorded corpus | `D-47` | `tests/fixtures/web/operator/**` + `PROVENANCE.md`; note `i3b` | `I3b` | `AC-25`, `AC-26` |
| `OD-9` | **open** — re-decision of `SE-1`/`SE-2` spent by the `Version` move | `D-49` | task note `i8`; version document §6 | `I8` | `AC-22` |
| `OD-2` `OD-3` `OD-5` | `auto`, unchanged from v3 | `D-06`, `D-13`, `D-19` | plan §6 | — | — |

---

## 3. Scope

**In V1.** Intention to structured criteria with an explicit CLI option overriding a contradicting model criterion (`D-30`); a provider-chosen source list over a closed allowlist; **parallel** fixture fetch with per-source isolation; normalization, canonical deduplication, top-N retention, `--vendeur`, `--sources`; technical-sheet extraction; integer note with justification; comparative ranking and a justified recommendation; accept-or-select at gate 1 and a separate payment gate; a deterministic standalone HTML report for **every** terminal state; the `ACHAT_LLM_PROVIDER` switch over a recorded transport; a purchase persisted as one monitoring run; the design artefacts the profile requires, on committed carriers; the authority amendment, the ownership landing and the corpus of §7.

**Out of V1, each a signed reservation (`D-45`).** Live egress, `robots.txt`, per-domain throttling and an identifiable User-Agent (`BLK-WEB-EGRESS`); real Mistral calls (`BLK-WEB-LLM`); any live payment rail (`BLK-WEB-PAY`); browser rendering across four browsers (`BLK-WEB-RENDER-ACHAT`). GUI, MCP and multiuser surfaces: Won't (request §3). `ruff`/`mypy`: `D-13`, `OD-5`.

---

## 4. Increments

Each increment is a vertical slice or an explicitly labelled **gate**, runnable and verifiable alone. `Cut from` is `1aaa4e2…` for every branch; `Measured at` is the landing that makes the expected value observable — no expected value is typed ahead of its landing (`D-50`).

| # | Increment | Kind | Owner | Depends on | Preview / how to try it | Expected result |
| --- | --- | --- | --- | --- | --- | --- |
| `I0a` | Intake artefact and register seed | gate | `documentalist` | — | `docs/plans/achat-web-cli-intake.md` | framing, every question with its options, the five answers, the analyst's closure; `REG-01…REG-10` seeded in the note |
| `I0b` | **The one authority write** `C1` + re-pin `C2` (§7.1, §8.3) | gate | `spec_specialist` (`C1`, `C2`), `documentalist` (note, `CHANGELOG`) | `I0a` | `… -m unittest test_spec_truthup test_spec_blob_pin` | `test_spec_truthup` OK; `test_spec_blob_pin` `Ran 26 … OK` with **`skipped=0`**; suite back to `FAILED(failures=0)` with the eleven known skips |
| `I1a` | `AGENTS.md` component-spec ownership landing (§7.4) | gate | `developer` (content), `documentalist` (prose), `itso` (security review), `spec_specialist` (verdict) | `I0b` | read the new bullet; run the ownership predicate | every `spec/*.spec` carrying a `Component version` row is named once, in both directions |
| `I1` | The purchase component's live text, its rules and its pointer | gate | `spec_specialist` (+ `itso` redaction review) | `I1a` | `grep -c 'Component version' spec/achat-web.spec` → 1; the equalities of §8.2 | the file carries every rule of §8.2 with a `*Check:*`, a keyword-free Part C pointer, a `Component version` row and **no** `Version` row; gate re-run and ITSO verdict re-issued at the new blob |
| `I2a` | Frozen contract: key set, types, `SCHEMA_VERSION`, run kind, nine step names, exit table, CLI entry | gate | `developer` | `I1` | `python -m achat_web --help` | `OFFER_FIELDS`, `JSON_KEYS`, `STEP_NAMES` (all `SAFE_COMPONENT`), `EXIT_*`, the two `pyproject.toml` hunks, one commit |
| `I2b` | Offline dry-run skeleton over the whole §6 option surface | slice | `developer` | `I2a` | `python -m achat_web "aspirateur robot silencieux pour 100m2" --budget 350 --dry-run --format json` | one JSON document, criteria plus a deterministic mock offer set, rc 0, one run record |
| `I3` | Synthetic fixture sources, **parallel** fetch, normalization, canonical dedup, top-N, `--vendeur`, `--sources`, visible degradation | slice | `developer` | `I2b` | `--sources 3` over `tests/fixtures/web/synthetic/` with one failing source and one duplicate pair | deduplicated ranked set, exactly one `WARNING:` naming the failed source, rc 0, output identical to the sequential reference |
| `I3b` | The operator's recorded corpus and its redaction review (§7.5) | gate | operator (records and commits), `itso` (review), `developer` (`PROVENANCE.md` check) | `I3` green | `find tests/fixtures/web/operator -type f`; the manifest test | ≥ 1 page, one `PROVENANCE.md` row per file, scrub scan clean against a planted positive control |
| `I4` | Technical sheets, integer note, justification, ranking, console renderer, **design artefacts first** (§7.6) | slice | `developer`; artefacts by `product_designer` | `I3b` | same command, `--format table` | every retained offer carries `N/5` plus five ASCII cells and a wrapped justification; ranked; justified recommendation; the design pages committed before the code |
| `I5` | Static report for every terminal state, and its design record | slice | `developer`; artefacts by `product_designer` | `I4` | `--rapport build/previews/<ts>.html`, open via `file://`; then a `no_match` run | one self-contained HTML file, inline CSS, zero external reference, `★`/`☆` per row, `N out of 5`, byte-identical re-render at two injected clocks, and one page per failure mode |
| `I6a` | Gate 1: accept or select among retained offers | slice | `developer` + `itso` review | `I4` | interactive run, default `N`, then picking rank 2 | gate 1 defaults to `N`; the chosen offer is what gate 2 and the report carry |
| `I6b` | Gate 2 and the payment guard | slice | `developer` + `itso` review | `I6a` | same run declining with `y`, `yes`, `PAY`, empty, EOF | only the literal `pay` on a TTY passes; the recording adapter raises before any state write; decline = rc 3 with the report rendered |
| `I7` | Provider switch proof, run persistence, register consolidation | slice | `developer` + `documentalist` | `I6b` | `ACHAT_LLM_PROVIDER=mistral` with an injected transport; `achat show RUN STEP` | a second provider class with the same contract; one run of kind `achat-web`, nine steps, `dry_run` and `phase` in the terminal envelope; live calls fail closed with rc 1 |
| `I8` | **W2**: `Version` row move, four reservations signed, `OD-9`, release document | gate | `spec_specialist` (`W2` + re-pin), `documentalist` (release document, note), `itso` (verdict at the new blob) | `I7`, `OD-9` | `delivery.spec_release('.')`; read `docs/releases/v2.4.0.md` | `v2.4.0`, one `Version` row under `spec/`, five literals moved, `SE-1`/`SE-2` reading `EXPIRED — re-decision required` or re-issued, pin green, verdict re-issued |

Order: `I0a → I0b → I1a → I1 → I2a → I2b → I3 → I3b → I4 → {I5, I6a} → I6b → I7 → I8`. `I5` and `I6a` are the only parallel pair. `I2a`, `I1a` and `I0b` are **gates**, not demoable slices: their evidence is a green module and a measured predicate, and no user outcome is claimed before `I2b`.

---

## 5. Ownership

One branch per increment, cut from `1aaa4e2…`, one worktree each. No file has two writers; the operator is a writer for the corpus and for nothing else.

| Writer | Owns |
| --- | --- |
| `spec_specialist` | `spec/**`; `tests/test_spec_blob_pin.py` (the **sole** writer of the pin constants, `F-DEV-03`); `tests/test_spec_truthup.py` constants; `tests/test_achat_web_spec.py` |
| `developer` | `achat_web/{__init__,__main__,errors,config,models,cli,fetch,sources,normalize,extract,providers,rank,console,report,actions,pipeline}.py`; `pyproject.toml` (**two** hunks, one commit); `tests/test_web_*.py`; `tests/fixtures/web/synthetic/**` and `golden/**`; **`AGENTS.md`** (`I1a` content) |
| operator | `tests/fixtures/web/operator/**` and its `PROVENANCE.md` — recorded, committed and edited by the operator alone |
| `product_designer` | `docs/design/achat-web-{report,gates}.md`, `docs/design/demo-achat/**`, `docs/design/review-achat-web.md`, and the purchase rows of `docs/design/{component-inventory,interaction-guidelines,wcag-2-2-aa-checklist}.md` |
| `documentalist` | `docs/plans/achat-web-cli-intake.md`, `docs/tasks/achat-web-cli-*.md`, `docs/achat-web-cli.md`, `docs/achat-monitoring.md`, `docs/monitoring.md`, `docs/design/README.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/releases/*`, `tests/test_release_docs.py` |
| `tester`, `itso`, `dba_dwh_specialist`, `analyst`, `architect`, `team_lead` | review only; no writes |

Non-negotiable in a diff: `achat/` is byte-unchanged; no module under `achat/` may name or import `achat_web`; `achat_web` imports only `achat.monitoring.{record,state,redact}` and nothing from `orchestration`; `achat/cli.py` has no owner row, so the eleven-verb equality is never edited; `AGENTS.md` has exactly one writer (`developer`) and one prose reviewer (`documentalist`).

---

## 6. Decisions

### 6.1 Carried from revisions v2/v3 (the record is revision v3 at `6585a3c`, in this file's history; the identifiers are stable so §9 and §8.2 can cite them)

`D-01` `I0b` first · `D-02` one run of kind `achat-web`, nine steps, existing `record.Store`, code-only envelope · `D-03` integer note 0–5 · `D-04` integer cents, one currency per run · `D-05` total order `(-score_milli, prix_cents, offre_id)`, content-derived id · `D-06` entry point `achat-web` plus `python -m achat_web` · `D-07` no live payment adapter; gate 2 reads the literal `pay` · `D-08` report default `./rapport-<timestamp>.html`, explicit header date · `D-09` four-word step status · `D-10` English live text, French request non-normative · `D-11` redaction from `achat.monitoring.redact` alone, never `orchestration`, never `redact.safe` (`ARCH-11`, `ARCH-12`) · `D-12` a `spec/` write lands with its re-pin pair · `D-13` no `ruff`/`mypy` in V1 · `D-14` console `N/5` plus ASCII cells, stars only in the report, one function for both · `D-15` `--yes` satisfies gate 1 only · `D-16` a failing source never aborts the run; all-failing is `echec/sources_down`; no match is `echec/no_match`; an unparseable price is rejected and counted; every terminal state renders · `D-17` closed exit table `0/1/2/3/4/130` · `D-18` exactly two `pyproject.toml` hunks · `D-20` nullable `delai_jours`/`avis`; the action names product, vendor and delivery mode · `D-21` one source-plan request per run from a closed allowlist · `D-22` one `Derived from:`, no sixth `surface:` marker · `D-23` HTML-escape every scalar, `http`/`https` allowlist on `href` · `D-24` provider env-selected, recorded transport only · `D-25` phase `dev` and its source recorded · `D-26` provider failure degrades like a source · `D-28` the re-pin is its own commit · `D-30` an explicit CLI option wins over a contradicting model criterion · `D-31` parallel fetch, `D-05` order restored after completion · `D-33` gate 1 is selection only · `D-34` every terminal state renders, suppressed only by `--no-rapport` · `D-35` `redact_text`, never `redact.safe` · `D-36` new normative rules land in `spec/achat-web.spec`, not in the authority · `D-37` the decisions-and-bypassed-findings register, ten rows, eight cells · `D-38` `docs/releases/v2.3.0.md` gets a correction of fact, never a capability · `D-39` the intake artefact is the first artefact · `D-40` closed acceptance set (superseded by `D-50`) · `D-41` `achat_web` owns its console renderer and its width check · `D-42` every design artefact names one committed carrier and one writer, committed before the code it specifies. Amended by this revision: `D-19` and `D-27` (the base rule, → `D-48`), `D-29` (the committed clause was recorded as an open question until `OD-1`; discharged by `D-44`), `D-32` (fixture provenance, → `D-47`), `D-40` (the closed set, → `D-50`).

### 6.2 Added or amended by revision v4

| ID | Decision | Source |
| --- | --- | --- |
| `D-43` | The release number is **derived, never typed**: `docs/releases/vX.Y.Z.md` MUST equal `delivery.spec_release(<base>)` once `W2`'s `Version` row lands, and no such file may exist before that landing. `docs/plans/acpgen2-plan.md:83,106` assigns `v2.4.0` to a plan withdrawn at its own `OD-15` (its lines 3-8); that is history, not a claim. `v2.4.0` stays this work's number and is re-decided at `I8` if the predicate is not `v2.3.0` on the target base, if the file already exists, or if a re-authorised `acpgen2` request takes the number. | `documentalist`, `DV-12`, AGENTS.md "One release authority" |
| `D-44` | `OD-1(a)` lands as **one authority write in two commits**: `C1` = hunk A (`R-A-15`) + hunk B (`### 11.3`) + hunk C (keyword-free purchase pointer) + `tests/test_spec_truthup.py:464` + one `### Changed` bullet + one task note; `C2` = the re-pin naming `C1`. Budget moves to **15 items / 15 keywords / 15 `*Check:*`**, `S1` stays 23, `AMENDED_BLOCKS` does not move. LF-only. The literal `DEV environment — recommendations after implementation` appears exactly once. | `spec_specialist`, `itso`, `developer`, `tester` |
| `D-45` | `OD-6(a)` signs four reservations as **written rows** in the register, the task note and the version document: `BLK-WEB-EGRESS` (High, `itso`, 2027-03-06), `BLK-WEB-LLM` (Medium, `itso`, 2027-01-20), `BLK-WEB-PAY` (High, `itso`, 2027-01-05), `BLK-WEB-RENDER-ACHAT` (Low, `tester`, 2027-02-04). They are signable under `agents/team_lead.md` rule 7(b) and `agents/itso.md` §5 as an explicit, time-bound, re-reviewed operator approval — **not** under rule 8, which forbids bypassing a zero-tolerance finding. A row MUST NOT copy `SE-2`'s earlier event, MUST NOT be a dormant module or standby import, and MUST NOT be written into the authority. | `itso`, `architect`, `dba_dwh_specialist`, `product_designer`, `documentalist` |
| `D-46` | `OD-7(a)` lands `AGENTS.md` as a `Component-spec ownership.` bullet inside the existing custodianship section: one accountable owner per component spec (developer content, ITSO security review, `spec_specialist` verdict), the prohibitions of `AR-04`, and the correction that the request document carries neither row. Writer `developer`; prose review `documentalist`; security review `itso`; verdict `spec_specialist`. `I1a` lands **before** `I1`, because the ownership predicate reports a component spec that `AGENTS.md` does not name. No re-pin, no spec gate: no test reads `AGENTS.md`. | `developer`, `documentalist`, `spec_specialist`, `architect` |
| `D-47` | `OD-8(b)` splits the fixture tree: `tests/fixtures/web/synthetic/**` canonical (developer), `golden/**` report bytes (developer), `operator/**` operator-owned with `PROVENANCE.md`. Operator bytes are read-only to agents, never packaged, never an input to a golden or to any acceptance expectation, deleted in the commit that deletes the extractor they exercise, and scrubbed of eight families before commit (`IS-SEC-06`). Two reviewers, never the writer. The corpus moves `BLK-WEB-EGRESS`; it does not close it. | `itso`, `architect`, `analyst`, `dba_dwh_specialist`, `developer` |
| `D-48` | Amends `D-27`: the base is `1aaa4e2…` **by full SHA**, ancestor of `origin/task/acpgen-v2.3.0` at cut time; a later documentation-only tip is absorbed by merge, never by rebase and never by advancing the base. No row of this plan may call the base `HEAD`. | `architect` (rule 1, final), `team_lead`, `analyst` |
| `D-49` | `OD-4(a)` opens the **number** now and the **row** at `I8` (`W2`): authority `Version` `v2.4.0`, line 28, lines 1083/1096, then the five pinned literals (`test_spec_truthup.py:606`, `test_release_docs.py:137`, `test_orchestration_phase_migration.py:305`, `test_acpgen_packaging.py:42`, `test_orchestration_delivery.py:34`), then the re-pin. `SE-1`/`SE-2` expire on it, so `OD-9` is due at `I8`. | `spec_specialist`, `architect`, `team_lead`, `documentalist` |
| `D-50` | The acceptance set is closed at **thirty-two rows**, each carrying `Cut from` and `Measured at` commits, one falsifiable control, and — where the measurement needs a browser, a TTY, real network or a live model — the marking `Host: unverifiable` plus its reservation id. No row may use `git status` for an ignored artefact. | `tester`, `team_lead`, `analyst` |
| `D-51` | Three check-discipline rules bind every `*Check:*`: a counted literal MUST be line-anchored on its subject; a scan whose subject does not exist yet MUST assert a non-empty universe first and read `Not Tested` at the base; no row MAY report a rendered, live or TTY measurement as `Pass`. | `tester`, `itso`, `spec_specialist` |
| `D-52` | `DBA-07` is **withdrawn**: SQLite JSON1 is compiled in and used nowhere, so a `json_valid` guard has no subject; the `achat` store has no `ALTER` path (`record.Store` writes `SCHEMA` only on a new file, `check_identity` refuses another `user_version`). `DB-WEB-3` reads: one TEXT envelope in `attempts.result` carrying `schema_version`; per-offer rows need a `USER_VERSION 2` contract that does not exist. No migration in V1. | `dba_dwh_specialist` |
| `D-53` | The register of `### 11.3` is **text**, not state: no table, column or row is added, and an expiry is enforceable because a clause reads it. A reservation row carries a run-state cell reading `no-run-row (SE-2 residual 3)` until a run row exists, and must never cite a run row that does not exist. | `dba_dwh_specialist` |
| `D-54` | The console and the report share one score function and one closed vocabulary: `statut` ∈ the request's four words, `motif_echec` a declared closed set stated only with `echec`, six columns at 80/120/200 with no cell dropped at any width, `N/5` in the console, `★`/`☆` inside `aria-hidden` beside a visible `N out of 5` in the report, one confirmation token (`pay`), both gate prompts committed verbatim. | `product_designer` (rule 3) |
| `D-55` | The justification **wraps**, it is not truncated, and the renderer copies the hanging-indent shape of `acpgen/selection.py:321-324`; it MUST NOT cite or call `presentation.wrap`, which does not exist. Six columns, never five. | `product_designer`, `tester` |
| `D-56` | Claim discipline: the guide and the version document may claim the fixture-only half of request §11 and MUST NOT claim egress conformance, a live Mistral call or a browser-rendered result; each reserved topic is cited by its identifier within the same sentence. The permitted and forbidden sentences are fixed in §7.7. | `analyst`, `itso`, `documentalist` |
| `D-57` | Two base defects are **registered, not repaired**: `orchestration/views.py:249` (the unaccepted landing's `C-1`) and `achat/monitoring/redact.py:150` (an import of a module that does not exist). Their owners are named; neither is in this work's diff. | `developer`, `architect`, `itso` |
| `D-58` | Ten task notes, one writer (`documentalist`); because the profile also makes the documentalist their reviewer, the tester reproduces each note's verification table at the landing SHA and the Project Lead approves integration — no note is self-reviewed. | `documentalist`, `team_lead` |

---

## 7. The texts this work writes

### 7.1 The authority write, `C1` + `C2`

**Hunk A** replaces `spec/acpgen_and_monitor.spec` lines 10-20 with one item, **one** RFC 2119 keyword, **one** `*Check:*`:

```text
**R-A-15 (DEV consignment envelope).** A post-implementation ITSO recommendation
that no released requirement covers is consigned forward as one `CR-nn` item of
the consignment register at Part A §11.3, and only through its fields: the ITSO's
own wording, one classification stated at the DEV verdict, exactly one
accountable owner, one dated UTC expiry, and one reopen condition per item. An
item missing any of those fields is not consigned, it stays open, and no item
outlives its expiry. This envelope SHALL NOT be read as a waiver of the
zero-tolerance decision rules of `agents/itso.md` §3: a finding blocking under
those rules when the DEV verdict is issued blocks the delivery of that release.
*Check:* `grep -cE '^\*\*R-A-15 \(' spec/acpgen_and_monitor.spec` → 1;
`grep -c '^### 11\.3 ' spec/acpgen_and_monitor.spec` → 1;
`grep -c '^| Reopen trigger |' spec/acpgen_and_monitor.spec` → 3.
```

**Hunk B** inserts the carrier after line 1101 (before `## 12. Tests`), where no declared block, no `SE` region and no `S1` item can absorb it (`DV-04`):

```text
### 11.3 Consigned recommendations (DEV — `R-A-15`)

This register is the only carrier of a consigned recommendation. One
`| Field | Content |` table per item is appended below, keyed `CR-nn`; the
register opens with no item at this blob. A reserved item that is not a
consignment uses the same fields and its own identifier.

| Field | Content |
| --- | --- |
| Subject | the recommendation in the ITSO's own wording, with the `BLK-` or `NT-` identifier it carries |
| Classification | the class the ITSO stated at the DEV verdict, and the blob the verdict was issued at |
| Owner | exactly one accountable role, named with its profile path under `agents/` |
| Expiry (UTC) | one dated instant; at it the item reads `EXPIRED — re-decision required` |
| Reopen trigger | the observable event that returns the item to open, named as a command or a file condition — never the release-version row |
| Evidence | the citation against the reviewed commit |
| Visible in | every carrier that must restate the row |
```

**Hunk C** adds one keyword-free sentence naming the purchase component as its own document, sibling of the Part C ownership paragraph, so that design pages have a resolvable authority locator (`PD-01`). If `tests/test_design_checklist.py` refuses a locator that is not a heading, the sentence becomes a declared `###` heading **and** `DECLARED_HEADINGS` moves to ten in the same commit, with its own check — measured at the landing, never typed.

**Companions in `C1`:** `tests/test_spec_truthup.py:464` `range(1, 15)` → `range(1, 16)`, plus one assertion pair (`**R-A-15 (`, `### 11.3`) with a planted control; one `### Changed` bullet at the top of the first `### Changed` block; one task note.

**`C2`** rewrites `tests/test_spec_blob_pin.py:82-84` only: `PINNED_COMMIT` = `C1`'s full SHA, `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` = the pair measured on `git show C1:spec/acpgen_and_monitor.spec`, `MONITORING_*` unchanged at `8140ed22…`/127, with the provenance comment naming this section.

### 7.2 What `W1` must not contain

No `Version` literal, no `v2.4.0`, no `BLK-WEB-*` identifier, no `OD-` reference, no replacement bound for `SE-1`/`SE-2`, no component version, and no sentence saying a finding "does not block the delivery" (`D-44`, `SS-05`). Check: `grep -c 'v2\.4\.0\|BLK-WEB-\|OD-[0-9]' spec/acpgen_and_monitor.spec` → 0 before and after `C1`.

### 7.3 `W2` at `I8`

Authority line 5 `| Version | v2.4.0 |`, line 28, lines 1083/1096 naming the closing version; then `tests/test_spec_truthup.py:606`, `tests/test_release_docs.py:137` (its `RELEASE` path stays the `v2.3.0` document until the release document's own move), `tests/test_orchestration_phase_migration.py:305`, `tests/test_acpgen_packaging.py:42`, `tests/test_orchestration_delivery.py:34`; then the re-pin. `docs/releases/v2.4.0.md` is written by the documentalist in the same landing, and `SE-1`/`SE-2` read `EXPIRED — re-decision required` or are re-issued under `OD-9`.

### 7.4 The `AGENTS.md` landing

One bullet block inside `## Specification custodianship and the blob pin`, in the four-bullet idiom already there: every file under `spec/` that carries a `Component version` row and no `Version` row gets exactly one accountable owner; `spec/monitoring.spec` and `spec/achat-web.spec` name `developer` for content and `itso` for security redaction, with `spec_specialist` issuing the verdict; a component spec MUST NOT carry a `Version` row, MUST NOT be named by `AUTHORITY_SPEC_PATH`, and MUST be reviewed by a role other than its only writer; an ownerless component spec reopens the question. Check: the ownership predicate equals the component-spec set in both directions.

### 7.5 The corpus

`tests/fixtures/web/operator/**` plus `PROVENANCE.md`: one row per file (scheme+host, redacted path, UTC capture stamp, recording seat, browser and UA, the verbatim authorisation sentence and the commit carrying it, the `robots.txt` note at retrieval, sha256 of the scrubbed bytes, scrubber version, reviewer and review commit). Bounds: ≤ 12 files, ≤ 64 KiB each, ≤ 512 KiB total, `text/html` UTF-8 only. Scrub families: cookies and `Set-Cookie`, session and CSRF values, bearer/basic/api tokens and `Authorization`, personal data (names, addresses, phones), tracking parameters, absolute local paths, e-mail addresses, order and transaction identifiers. Licensing: the repository holds no `LICENSE`, so each file carries a written permission or attribution note. Deletion: in the commit that deletes the extractor the page exercises. Never packaged: `pyproject.toml` include stays `["acpgen*", "achat*"]`.

### 7.6 The design artefacts, before `I4`/`I5` code

`docs/design/achat-web-report.md` (all six terminal renders), `docs/design/achat-web-gates.md` (both prompts verbatim, the `pay` token, the refusal set equality), `docs/design/demo-achat/**` (scripted, offline, recursive diff), the purchase rows of `component-inventory.md`, `interaction-guidelines.md` and `wcag-2-2-aa-checklist.md` (every rendered row exactly `blocked (BLK-WEB-RENDER-ACHAT)`, no conformance word), `docs/design/review-achat-web.md` (widths 80/120/200 with commands and observed output), and the index rows of `docs/design/README.md`. Each carries one committed path, one writer, and a growth of the closed equalities in the same commit (`PD-04`).

### 7.7 Claim discipline

Permitted: *"V1 satisfies the fixture-only path of request §11: no egress, no bank credential, secrets only from the environment. `robots.txt`, per-domain throttling and an identifiable User-Agent are not implemented (`BLK-WEB-EGRESS`, `itso`, 2027-03-06). The report is one standalone HTML file verified by byte identity and text assertions; no browser rendered it (`BLK-WEB-RENDER-ACHAT`, `tester`, 2027-02-04). `ACHAT_LLM_PROVIDER=mistral` selects a class over a recorded transport and a live path fails closed with rc 1 (`BLK-WEB-LLM`, `itso`, 2027-01-20)."* Forbidden: any sentence stating that V1 satisfies §11, that `robots.txt` is respected, that deliveries are throttled, that Mistral is called live, or that the report renders correctly in named browsers.

---

## 8. Acceptance checks

One falsifiable control per row; bodies, commands and control fixtures are in the contributions file. `Cut from` is always `1aaa4e2`; `Measured at` is the landing that makes the expected value observable.

### 8.1 Rows

| ID | Request clause | Check | Expected | Control | Measured at |
| --- | --- | --- | --- | --- | --- |
| `AC-01` | 14.1 | `python -m achat_web "<intent>" --budget 350 --dry-run --format json`, no `MISTRAL_API_KEY`, `socket.socket`/`HTTPConnection` patched to raise | rc 0, **offers ≥ 1**, 0 socket constructions | fixture transport calling `urlopen` → rc 1 | `I2b` |
| `AC-02` | 14.2, 10 | per offer `type(note) is int`, `0 ≤ note ≤ 5`, justification non-empty after `strip()`, provider calls = ids as a multiset | offers ≥ 1 asserted first, equality both ways | provider returns `4.5`, `""`, `True`, `6` → rc 1, `motif_echec=invalid_model_output` | `I7` |
| `AC-03` | 14.3, 8 | two renders at one injected date, a third a year later; no `<link`, `<script`, `@import`, `url(`, `src=`; every `href` `^https?://`; `★`+`☆` = 5 **per offer row**; `aria-hidden` plus `N out of 5`; hostile title, vendor and `javascript:` url; positive control: file ≥ 1 offer row and > 1 KiB | byte-identical for equal inputs; the later render differs **only** inside the dated header cell; zero external references; no raw markup | a renderer interpolating `datetime.now()` reddens; an unescaped render fails | `I5` |
| `AC-04` | 14.4 | tie set with equal `score_milli` **and** equal `prix_cents`, repeated and shuffled | order equals `(-score_milli, prix_cents, offre_id)`; `recommandation.offre_id` is rank 1 with a non-empty justification | reverse the `offre_id` order | `I4` |
| `AC-05a` | 14.5, 11 | spy adapter: `--dry-run`; `--yes` alone; gate 2 fed `y`, empty, EOF; a payload carrying `confirmation_paiement: true` | 0 calls, rc 0/0/3/3/3, both fields `false` | plants `finish_attempt` before `pay`; forced `True` must not reach the spy | `I6b` |
| `AC-05b` | 14.5 | the literal `pay` read from a TTY | accepted path — **`Host: unverifiable`** (`BLK-WEB-PAY`) | — | — |
| `AC-06` | 14.6, 9 | same argv, only `ACHAT_LLM_PROVIDER` differing; `os.walk` snapshot of the state root and the report directory (never `git status`: `.gitignore:14-17`) | provider class changes, criteria and offers identical, snapshot equal | divergent-output provider fails | `I7` |
| `AC-07` | 6, 10 | `--format json` key equality against `JSON_KEYS`; `--format table` at 80/120/200 | equality both ways; every line ≤ the width; six columns at each width; a 200-character justification wraps over ≥ 3 lines | a renderer reproducing the shipped `wrap` defect reddens | `I4` |
| `AC-08` | 4, 7.4 | one fixture source raising, one malformed price, one healthy; then all failing | rc 0, exactly **one** `WARNING:`, healthy offers retained, report carries `echec`; all-failing → rc 1 `sources_down`; the unparseable price is rejected **and counted** | healthy-only → rc 0 with no `WARNING:`; a defaulted price reddens | `I3` |
| `AC-09` | 7.7, 7.8 | gate 1 accepts the default `N` and allows rank 2; gate 2 refuses everything but `pay`; parsed option-set equality; the consumed exit table contains the shipped `{0,1,2,130}` | declined = rc 3; no `--pay` flag by equality; all six codes distinct | plants `EXIT_CONFIRM = EXIT_USAGE = 2` | `I6b` |
| `AC-10` | 8, 11 | sentinel secrets in the intention, a URL and a nested key; scan covers the state root including `.achat-cli/transcripts/`, the report, stdout and any traceback | ≥ 1 artefact scanned and the sentinel present in the input; zero sentinel hits; `***REDACTED***`; every written line parses as JSON | an unredacted fixture fails; a console sanitiser calling `redact.safe` raises (it does today: `ModuleNotFoundError`) | `I7` |
| `AC-11` | 11, 15 | `achat status RUN` and `achat show RUN STEP` after a purchase run, against an **asserted** fingerprint (normalized `sqlite_master` digest plus `(application_id, user_version, journal_mode)` = `(0x41434854, 1, delete)`) | `kind = achat-web`, the nine step names, `statut`, `dry_run` and `phase` in the terminal result envelope, URLs and the decision traced; fingerprint equal to `1aaa4e2`'s | plants a business word in the step-status column; a name-only list cannot detect a moved column | `I7` |
| `AC-12` | 11, 4 | AST scan over `achat_web`: file-set equality, network imports exactly `{fetch.py}`, third-party set empty, `urllib.request` in one module and one function, reverse equality for `achat_web` under `achat/`; `len(modules) ≥ 1` asserted first | equalities hold and are non-vacuous | one planted violation per family, including a second importer | `I2a` |
| `AC-13` | 12, 9 | patch the transport factory to raise, then to record; full dry run | rc 0 with zero instantiations; the patched attribute existed pre-patch | unpatched live path raises or returns rc 1 | `I3` |
| `AC-14` | 14.3, 8 | default argv writes `./rapport-<ts>.html`; an explicit path is honoured; `--no-rapport` writes none; `.achat-cli/reports/` never created; positive control finds the written file | exactly one file at the default path, none after `--no-rapport` | a run writing into `.achat-cli/reports/` reddens (real path asserted, never `git status`) | `I5` |
| `AC-15` | 10, 5 item 5 | offer key set equality against `OFFER_FIELDS` derived from request §10 plus `delai_jours`, `avis` and the action's delivery mode; every offer traced through the nine steps | equality both ways; an untraced offer reddens | one extra key and one missing key | `I2a` |
| `AC-16` | 10 | normalization: cents integer, integer note, whitespace and case collapse, unparseable price rejected and counted, **each integer named per fixture** | the named counts, measured | `"299,99 €"` and `"n/a"` redden the count | `I3` |
| `AC-17` | 7.4 | canonical dedup: query, fragment, default port and trailing slash dropped, host lowercased, NFC and case-fold on seller and title; collision resolved by the `D-05` order | a pair differing only by a tracking query collapses; two real pages stay two | collision pair planted to collide wrongly | `I3` |
| `AC-18` | 7.5 | top-N retention after ranking at N = 0, 1, 3, many; truncation disclosed | N=3 over 5 retains 3 | a control retaining 5 reddens | `I4` |
| `AC-19` | 6 | `--vendeur` filters **after** normalization on the case-folded vendor; an all-filtered run is `echec/no_match` rc 1 | the mixed-case vendor keeps its offer | a pre-normalization filter reddens | `I3` |
| `AC-20` | 6 | `--sources` defaults to 5; the model's list is truncated to N and unknown sources dropped; the 7-source fixture tree is listed first | with `--sources` absent and 7 sources, exactly 5 are touched | a control touching 7 reddens | `I3` |
| `AC-21` | 7.1 (`OD-1`) | `R-A` items = keywords = `*Check:*` = **15**; block 11.2's declared 3/3/3 unchanged; `### 11.3` once; the `Reopen trigger` field row three times; the literal appears once | measured now: 14 / 14 / 15, `### 11.3` 0, `Reopen trigger` 2, literal 2 | drop one keyword from `R-A-15` → `test_spec_truthup` red | `I0b` (`C1`) |
| `AC-22` | 7.3 (`OD-4`, `OD-9`) | `delivery.spec_release(REPO_ROOT)`; `test -f docs/releases/v2.4.0.md`; exactly one `Version` row under `spec/` | `v2.3.0` before `W2`, `v2.4.0` after; file absent then present; one row | plant a `Version` row in `spec/achat-web.spec` → `test_spec_authority` red | `I8` |
| `AC-23` | 7.2 (`OD-6`) | four rows, six pinned fields, owner ∈ `{itso, tester}`, expiry a full ISO-Z instant, reopen non-empty, `2027-03-06 / 2027-01-20 / 2027-01-05 / 2027-02-04` | measured now: 0 rows | an empty owner or a past expiry reddens | `I8` |
| `AC-24` | 7.4 (`OD-7`) | ownership predicate: `AGENTS.md` names every component spec, count equality both ways | measured now: 1 owner bullet vs 2 specs | delete one row → red | `I1a` |
| `AC-25` | 7.5 (`OD-8`) | every file under `tests/fixtures/web/operator/` has a `PROVENANCE.md` row; 12 files / 64 KiB / 512 KiB; `sha256sum -c` clean | measured now: directory absent → `Not Tested`, never `Pass` | one file without a row → red | `I3b` |
| `AC-26` | 7.5 (`OD-8`) | scrub scan over the corpus for the eight families; two reviewers ≠ writer; unpackaged | measured now: absent → `Not Tested`; include is `["acpgen*","achat*"]` | a planted fixture carrying all eight families reproduces 8/8 hits | `I3b` |
| `AC-27` | 7.7 (`§11`) | every `§11` occurrence in `spec/achat-web.spec` and `docs/achat-web-cli.md` within 120 characters of a `BLK-WEB-` identifier; occurrence count ≥ 1 | measured now: files absent → universe check first | "V1 conforms to §11." reddens | `I8` |
| `AC-28` | 7.2 | bare `BLK-WEB-RENDER` count does not increase; the purchase row uses `BLK-WEB-RENDER-ACHAT` | measured now: authority 3, `docs/releases/v2.3.0.md` 4 | a purchase row with the bare identifier under `tester` reddens | `I8` |
| `AC-29` | 7.1 | `### 11.3` once, its field set ⊇ the six `RISK_FIELDS` of `tests/test_release_docs.py` | measured now: 0 | swapping a field reddens the subset | `I0b` |
| `AC-30` | 7.1 | `PINNED_COMMIT`/`AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` equal `git show <C1>:spec/acpgen_and_monitor.spec`, `skipped=0` | measured now: `5ce5d71`/`ef668c20…`/3237 vs `5364a72a…`/3251, `Ran 26`, 1 failed, 0 skipped | a byte flip reddens; an unreachable SHA skips and still prints `OK`, so `skipped=0` is required | `I0b` (`C2`) |
| `AC-31` | 7.3 | the last-completing source leaves output byte-identical to the sequential reference **and** ≥ 2 fetches overlap | measured now: 0 modules | a sequential fetcher reddens the overlap counter | `I3` |
| `AC-32` | 8 bullet 2 | zero external reference, zero `http` in `link`/`src`, `blocked (BLK-WEB-RENDER-ACHAT)` present, the rendered half **never** `Pass` | measured now: no report | a `<link rel=stylesheet>` reddens | `I5` |

### 8.2 The rules `I1` must pin

Every blocking finding of §9 lands as a rule line with an RFC 2119 keyword, a stable ID and a `*Check:*` in `spec/achat-web.spec` (never in the authority, `D-36`): `AW-R-34`…`AW-R-40` (requirements), `ARCH-01`…`ARCH-12`, `IS-SEC-01`…`IS-SEC-09`, `SEC-PIN-1`…`SEC-PIN-4`, `SEC-PRE-1`, `DBA-08`…`DBA-12`, `DEV-01`…`DEV-08`, `F-DEV-01`…`F-DEV-05`, `TST-01`…`TST-04`, `TL-01`…`TL-05`, `PD-01`…`PD-07`, `DOC-11`…`DOC-17`, `SS-01`…`SS-05`. The file carries `Component version` and **no** `Version` row (`AR-04`), one keyword-free Part C pointer, and its own discipline test `tests/test_achat_web_spec.py`.

### 8.3 The gate

| Document | Verdict now, at `5364a72a…`/3251 | Condition that flips it |
| --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | **WITHHELD** | `C1`+`C2` land, `AC-21` and `AC-30` green, and the ITSO verdict is re-issued **at the new blob** |
| `spec/monitoring.spec` | **GRANTED** | any write touching it defers the Part C redaction verdict to the ITSO again |
| `spec/achat-web.spec` | **WITHHELD** — the file does not exist | `I1` lands it with every rule of §8.2 and its own check |
| `spec/achat-web-cli.spec` | **GRANTED as request scope only** | it stays byte-unchanged |

Disturbed governance checks and their amendment: `test_spec_truthup` (`:464`), `test_spec_blob_pin` (`C2`, again at `W2`), `test_release_docs` (the version literal and the `SE` identifier set at `W2`), `test_orchestration_phase_migration.py:305`, `test_acpgen_packaging.py:42`, `test_orchestration_delivery.py:34`, `test_design_checklist` (purchase rows and the `BLK-WEB-RENDER-ACHAT` token), `test_suite_size` (the derived allowlist gains `achat_web`; `MIN_TESTS` stays a floor). **No amendment** to `test_spec_authority`, `test_achat_static_scans`, `test_achat_layering` or `test_achat_token_surface` beyond their new siblings.

---

## 9. Role contributions

Nine seats, nine contributions, in the contributions file. None was unavailable. `product_designer` is **required** by rule 3, not advisory.

| Role | Contribution in this step |
| --- | --- |
| `team_lead` | The nine-seat assignment frame in three waves, the rule-6 pre-check of all five answers, the finding that the base moved twice and is unpublished, `OD-9` as the only remaining operator act, the imposed increment order with `I0a/I0b/I1a/I3b`, and five blocking findings — the SHA-per-row rule, the enumerated write set, the no-`v2.4.0`-before-`v2.3.0` rule, the identifier collision, and the missing `AGENTS.md` writer row. |
| `spec_specialist` | The form of the one write: hunk A's `R-A-15` with one keyword and one check, hunk B's `### 11.3` carrier placed after line 1101, the budget 15/15/15 with `S1` at 23 and `AMENDED_BLOCKS` untouched, `range(1, 16)`, the re-pin triple, the four-document gate, and the proof that the `Version` row cannot move in `W1`. Its four-item alternative is recorded as a form dissent and resolved in §7.1. |
| `itso` | **WITHHELD** at `5364a72a…`/3251; the consignable class list from `agents/itso.md` §3 and the six fields a consignment row must carry; the four reservations with owner, reopen, class and expiry; the ruling that three of them are rule-7(b) reservations and only the Low one is a consignment; `IS-SEC-01`…`IS-SEC-09` for corpus scrub, provenance, two reviewers and bounds; the advisory record (OSV and CISA KEV consulted, NVD 403, EPSS redirect, PSF not probed) and the statement that no closure can rest on it. |
| `architect` | The **final** base recommendation: `1aaa4e2` by full SHA, on three durability tests and the measurement that `ffcda51` is not an ancestor of the remote; at most one authority write per run with the re-pin after it; `v2.4.0` opened outside the authority; the `AGENTS.md` landing strengthens the authority invariant; `AR-04`'s five prohibitions for a component spec; the proof that `OD-8(b)` and `OD-6` move no module boundary; and the rule that a reservation is never a dormant module. |
| `developer` | The write as **two commits** with the reason a single commit cannot name its own blob, the skip path that prints `OK`, the LF-only constraint, the exact `AGENTS.md` shape and the measurement that no test reads it, the three fixture subtrees and the offline loader, the per-increment cost floor, the eleven-module chain that stays executable on the shipped toolchain, and `DV-11`/`DV-12` — the entry point needs a reinstall and `v2.4.0` is already named by another plan. |
| `dba_dwh_specialist` | No migration and no stored field for the register or the reservations, with the evidence that `record.Store` writes `SCHEMA` only on a new root and that no `ALTER` path exists; `DBA-08` (the `phase` cell is an envelope field, not a `runs` column), `DBA-09` (no `SE-2` earlier event on a reservation), `DBA-10` (the register is text), `DBA-11` (an asserted fingerprint, not a printed one), `DBA-12` (corpus lifecycle and licensing); and the withdrawal of `DBA-07`. |
| `analyst` | `AW-R-34`…`AW-R-40` for the five answers; the trace that `§7.3` (parallel fetch) and `§8 bullet 2` (browser opening) had no row and now do; the carrier audit that narrows five acceptance rows to the committed corpus; and the permitted and forbidden §11 sentences that `D-56` fixes. |
| `tester` | The thirty-two-row closed set with `Cut from` / `Measured at` cells, thirteen aimed corrections (an integer note is `D-03`'s reading, not the request's; a ratio is not a count; a scan over an absent tree is vacuously green; `git status` cannot see an ignored report), the three check-discipline rules, the split of `AC-05`, and the measured statement that the base set of exit codes is `{0,1,2,130}`. |
| `documentalist` | The `v2.4.0` release line with its writer, its increment, its enforced shape and the six conditions that must hold before the file exists; `D-43`'s resolution of the `acpgen2-plan.md` collision; the carrier split between plan, note and version document; the ten task notes with one writer and no self-review; the `CHANGELOG` placement rule and one wording per entry; and `DOC-11`…`DOC-17`. |
| `product_designer` | **Required.** `D-ACHAT-14` holds, `D-ACHAT-15` is strengthened in substance and broken in its carriers (zero purchase pages exist), `D-ACHAT-16` holds only with a separate reservation row; `PD-01`…`PD-07`: the resolvable locator, the re-pointed checks that never grep `build/previews/`, the hanging-indent wrap, the closed `statut`/`motif_echec` vocabularies, the two gate prompts verbatim, the separate `BLK-WEB-RENDER-ACHAT` row, and the accessibility rule that keeps the score readable without stars. |

---

## 10. Required-role gaps, governance findings and open items

1. **No seat was unavailable.** Nine seats delivered; `product_designer` is required.
2. **Two consultations must be repeated, not reused**: the ITSO verdict at the blob `C1` produces, and the tester's reproduction of `AC-01…AC-32` at the landing SHA.
3. **The gate cannot pass before `I0b`.** Both bars are independent: the blob is unpinned and the amended clause has not landed.
4. **`OD-9` is the only operator act still open**, due at `I8`: `SE-1` and `SE-2` expire at the landing whose `Version` row is not `v2.3.0`, and their re-decision needs an owner and a new expiry that no rule supplies.
5. **The version-name conflict is resolved by rule, not by a prompt** (`D-43`): `docs/plans/acpgen2-plan.md` names `v2.4.0` for a plan withdrawn at its own `OD-15`. If its predicate fails at `I8`, the number is re-decided before the release document exists.
6. **The tree is red and the branch is unpublished** (`D-48`, `TL-01`): `I0b` restores the pin, and integration absorbs the documentation-only tip by merge.
7. **Two base defects are registered, not repaired** (`D-57`): `orchestration/views.py:249` and `achat/monitoring/redact.py:150`.
8. **The corpus does not exist yet** (`OD-8(b)`): the operator records and commits it, the ITSO reviews the scrub, and until `I3b` every corpus row reads `Not Tested`, never `Pass`.
9. **Host limits**: no browser, no assistive technology, no TTY-verified `pay`, no live provider, no Oracle or ODT execution. Every record this pass writes carries: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real browser rendering and a live provider are not verified on this host, and nothing below asserts them."*

---

## 11. Risks, debt and limits

| ID | Risk | Mitigation |
| --- | --- | --- |
| `R-1` | The tree is red and the branch unpublished until `I0b` | §4 order; nothing purchase-facing starts before it |
| `R-2` | The authority write is the run's only one, so a defect in it costs the whole run | §7.1 fixes the text and the counts; `D-44` and `D-51` make each hunk falsifiable; the gate flips only on measured values |
| `R-3` | Operator pages diverge from a live site or carry identifiers | `D-47`: recorded extracts only, provenance rows, two reviewers, bounds, no golden input, never packaged |
| `R-4` | The determinism claim is over-stated | `AC-03`, `D-08`: no ambient clock inside the artefact, no duration, the filename is not rendered |
| `R-5` | The accepted TTY path is unverifiable here | `AC-05b` marked `Host: unverifiable`; the refusal half is proven over a pipe |
| `R-6` | The 2027 expiries are literals that nobody executes | `AC-23` asserts the literal and the field set; the firing is a review act at the date, recorded in the note |
| `DB-WEB-1` | No `ruff`, no `mypy`, no annotations | Debt, deviation signed at `OD-5` |
| `DB-WEB-3` | The offer set is one TEXT envelope; per-offer rows need a `USER_VERSION 2` contract that does not exist | `schema_version` in the envelope; `D-52`; debt named |
| `DB-WEB-4` | Nothing tests the documentation index | Debt with owner `documentalist` and a reopen condition; `DOC-09` adds the planted control |
| `DB-WEB-5` | `achat.monitoring.redact.safe` is unusable today | `D-35` forbids calling it; the base defect is registered (`D-57`) |

---

## 12. Next steps, in order

1. Record the five answers in this plan and in the intake artefact (`I0a`); seed `REG-01…REG-10`.
2. Plan review, then approval of this revision by the console operator.
3. `I0b` on `task/achat-web-i0` cut from `1aaa4e2…`: `C1` (write, 15/15/15, `test_spec_truthup` green), then `C2` (re-pin, `test_spec_blob_pin` `Ran 26 … OK`, `skipped=0`), then the gate re-run and the ITSO verdict re-issued at the new blob.
4. `I1a` the `AGENTS.md` ownership landing; then `I1` `spec/achat-web.spec` with the rules of §8.2 — this step is mandated by AGENTS.md ("Planning") and cannot be deferred to the approval.
5. `I2a … I8` in the order of §4 under the ownership of §5; tester and ITSO review the **same** synchronized commit and re-execute `AC-01…AC-32` from that SHA.
6. `I8` closes the documentation — guide, ten notes, register, the `v2.3.0` correction of fact, `CHANGELOG`, `docs/releases/v2.4.0.md` — then the integration procedure of AGENTS.md applies, with the version branch created only at the verified published commit.
