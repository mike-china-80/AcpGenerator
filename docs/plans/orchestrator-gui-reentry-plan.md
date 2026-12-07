# Proposed plan — orchestrator GUI re-entry (revision v8, plan-review step)

| Key | Value |
| --- | --- |
| Status | **Revised plan (v8), prepared read-only by the plan-review step.** The four operator decisions of v7 are superseded by a decision record (§3.2): `OD-1` and `OD-3` are resolved `auto` on the status-quo branch, `OD-2` is withdrawn as moot, `OD-4` becomes a reservation with its own increment. **No operator decision is outstanding and none is recorded as answered** — the operator replied "use your judgment" to all four, which authorises no irreversible act and no risk acceptance. Approvable as a **staging plan of eight increments** once the three gate re-issues named in §8.4 land: `product_designer` for `I2a`/`I3a`/`I3b`, `documentalist` for `I1a`/`I1b`, `tester`'s re-cut rows. Implementation authorisation is **not** granted by this document; the console owns approval. |
| Request | The operator request "Orchestrator GUI — miroir lisible par un humain (français)", i.e. `spec/orchestrator_gui.fr.md`. It names `spec/orchestrator_gui.spec` as "l'unique autorité"; **that file is absent** — withdrawn at `bf2a923` (record: [`docs/tasks/acpgen-v2.3.0-release-cut.md`](../tasks/acpgen-v2.3.0-release-cut.md) §2.9). |
| Base | `ac15120792fcdb642ba2d6c6e047b83296f9c2b8`, branch `task/acpgen-v2.3.0` — the commit this review measured at, and the fifth base the steps have used (`cfd6b8a` → `d6539bd` → `5b89b56` → `e4ae175` → `02afa0b` → `0b5420a` → `95e5796` → `ac15120`). Every tree figure names the commit it was measured at; every live-state figure names an instant (§1.1). |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, **3304** lines, **byte-identical** at `95e5796` and `ac15120` (`git diff --stat 95e5796..ac15120 -- spec/` → empty). The gate record and the ITSO verdict therefore **stand at this blob and no re-run is owed**; two re-issues fall due at the two writes this cycle schedules (`I2a`, `I7`). |
| Consultations | **Plan step:** nine sessions in three waves. **Review v5 → v6:** eight in two waves. **Review v6 → v7:** ten in two waves plus two follow-ups. **Review v7 → v8 (this step): seven in two waves** — wave 1 `team_lead` + `product_designer`; wave 2 `spec_specialist`, `itso`, `tester`, `documentalist`, `architect`. Record: [`orchestrator-gui-reentry-review.md`](orchestrator-gui-reentry-review.md) §10. **No required role is unavailable.** `team_lead` reports no delegation tool in its runtime for the fourth session; its briefs and its arbitration were dispatched from the primary thread. |
| Review mode | read-only. This step wrote no file under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`. |
| Language | Committed content is English (`AGENTS.md`, "Language"); the operator-facing notices in §3.2 and §8.5 and the retained decision questions are French. |
| ID space | Three spaces are kept apart and each citation names its document inline (§7.5): the plan-step IDs (`TL-R-*`, `SS-*`, `PD-*`, `IT-*`, `DV*`, `TS-R-*`, `DBA-*`, `DOC-*`, `AM-OG-*`, `ARC-*`), this step's rows (`TL8-*`, `PD-R-35`…, `SS-R-04`…, `TS-R-26`…, `DOC-R-*`, `IT-R-*`, `ARC-R-*`), and another plan's IDs (`DOC-13 (achat-web-cli-contributions)`). |

---

## 0. What this revision changed (v7 → v8)

v7 was a sound analysis of a plan that could not start: it was conditional on four operator decisions, three of which no rule resolved, and the operator declined all four. v8 replaces the condition with a decision record, re-measures every figure at the new base, and folds seven consultations.

| # | v7 said | v8 says | Source |
| --- | --- | --- | --- |
| 1 | "approvable as a **staging plan conditional on four operator decisions** (§3.2)" | Conditional on **three gate re-issues** (§8.4); the four ODs become a decision record with dispositions and no signature (§3.2) | `TL8-R-13`, `TL8-R-01`…`04` |
| 2 | `OD-1` open: authorize the surface or defer | **`auto` — deferred to the status quo**; a deferral is neither a refusal nor an acceptance; "use your judgment" authorises no scope change and no irreversible act | `TL8-R-01`, `SS-R-09` |
| 3 | `OD-2` open: accept the loopback residue | **Withdrawn as moot** — no listener, nothing accepted; the exposure survives independently and is carried by `OD-4` | `TL8-R-02` |
| 4 | `OD-3` open: delete the two mirrors or keep them | **`auto` — keep both, repaired**; the repair is rule-determined, the deletion is not authorised | `TL8-R-03` |
| 5 | `OD-4` open: relocate or leave the store | **A reservation with its own increment `I9`**: owner, reopen condition, disclosed figures, and a hard gate that no listener opens first. Not a risk acceptance | `TL8-R-04`, `TL8-R-14`, `IT-R-11` |
| 6 | The base is `95e5796` | Base `ac15120`; the `+26` lines are v7's own changelog bullet | `TL8-R-10` |
| 7 | The five changelog anchors are `171/189/252/506/514` | `197/215/278/532/540`, anchored by content; the raw lines moved **+23** then **+26** across two windows | `TL8-R-10`, `TS-R-30`, `DOC-R-02` |
| 8 | The notice is "the first non-blank line under `## [Unreleased]` (**line 8 today**)" | Inserted as **line 9** with a blank at 10, pushing `### Added` from 9 to 11 — line 8 is blank today | `TL8-N-02`, `DOC-R-01`, `TS-R-30` |
| 9 | `AC-05` expects `10 → 16` | `parent + 6`, the parent measured at `git rev-parse <I1b>^`; `16` holds only because the registered marker templates name the path once each | `TS-R-29`, `DOC-R-03` |
| 10 | `AC-28` expects `Ran 165` at the landing | **Parametric**: `165` at `ac15120`; `I1b` adds one case, so its landing measures `166` with `test_release_docs` at `21` | `TS-R-26` |
| 11 | `AC-02` compares mirror bytes to the template registered by `T-1b` | The template's bytes are **fixed in this plan** (§3.3), so `T-1a` does not wait on `T-1b`; the row reads each file with `sed -s` | `TS-R-27`, `TS-R-28`, `DOC-35` |
| 12 | `I2a` mints **eight** ids `R-A-20`…`R-A-27` | **Seven**: `R-A-20`, `-21`, `-23`, `-24`, `-25`, `-26`, `-27`. `R-A-22` is **held** for the reader's fingerprint and lands with `R-A-28`/`R-A-29` in the surface blob — a clause may not be pinned with its only carrier outside the approved set | `SS-R-05`, `SS-R-06`, `ARC-R-02` |
| 13 | `I2a`'s `:467` tuple is `(*range(1, 16), *range(20, 28))` | `range(1, 16)` plus `20, 21, 23, 24, 25, 26, 27` — 22 ids; `S1` to `range(1, 26)`, `AMENDED_BLOCKS` declares **7**, `### 11.` headings 4 → 5 | `SS-R-06` |
| 14 | The plan's §3.1 says "the **nine** declared security prefixes" | **Eight** for the authority; the ninth belongs to `spec/monitoring.spec` | `SS-R-12` |
| 15 | `### 11.5` may carry any body | Four further prohibitions: the region `### 11.3` → `## 12.` is read by a live test that forbids `CR-\d\d`, `\| Residual scope`, `\| Expiry, earlier event` and `DEV-WEB-` lines | `SS-R-07` |
| 16 | `R-A-24` pins the marker literal only | `R-A-24` carries the block's **whole normative form** — the 80-column constant header (measured `__main__.py:334` → `80`), the `Q{j}/{n} ` question prefix, the two-space option row, the ` (recommended)` reservation, the budget, mask → clip → truncate, and the ASCII rule with its house precedent (`acpgen/presentation.py:87`, `ascii_only`, used at `:118`/`:182`) | `PD-R-40`, `PD-R-43`, `PD-R-44`, `PD-R-52` |
| 17 | The clause texts are "frozen in the plan (rung 0′)" — no clause text existed | The texts are **written out in this plan** (§3.3), because both the `product_designer` gate and the spec gate compare `C1`'s bytes to a wording | `PD-R-52`, `TL8-R-12` |
| 18 | `I2a`'s gate set omits `product_designer`, although §7.4 calls it material | `T-2a` **gains the slot**; the contradiction with rule 3 is removed | `TL8-R-12`, `PD-R-38` |
| 19 | `I3a` grows `COMPONENT_NAMES` but owns no design path | `T-3a` owns `docs/design/questions-block.md`, three inventory rows and `interaction-guidelines` §3.3, sequenced `T-1c → T-3a`; `COMPONENT_NAMES` 16 → 19 with the five "sixteen" strings | `PD-R-41`, `PD-R-42` |
| 20 | The block does not say where an answer is given | `I3a` prints one closing line naming the `operator_delegate` in the primary thread | `PD-R-45` |
| 21 | "the register" is used 19 times for the questions store | It is **the questions register** everywhere; `§11.3`'s recommendation register keeps its name | `PD-R-47` |
| 22 | A recorded no-impact finding said `I5` and `I7` have none | Contributions `:581` and review §5 were wrong; `I5`/`I7`/`I8` are **narrow**, and the set is 6 material / 3 narrow / 3 none | `PD-R-35`, `PD-R-36`, `PD-R-37` |
| 23 | `AC-17` expects `5 → 6 → 7` and `5/7/3 → 6/8/4 → 7/9/4` | `5 → 6` and `5/7/3 → 6/8/4` this cycle; the later term is stated as withheld, not as failing | `PD-R-49`, `ARC-R-05` |
| 24 | `AC-12`, `AC-16`, `AC-21`'s second half count a grep under an absent root | Split **a/b** and a rule: a count over a `grep` whose operand does not exist exits `2` and prints nothing, so it is **not** evidence; every such row asserts its exit status | `ARC-R-04`, `TS-R-32` |
| 25 | `AC-40` pins live figures | A **record** row (probe, UTC instant, base SHA) plus a **runnable** row with a non-vacuity floor; the literals move to the note's retention table | `TS-R-34`, `IT-R-05` |
| 26 | The transcript residue figures are `80` files, `30` attempts, `256` masked occurrences | `81`, `31`, `419` at 2026-12-07T11:40Z; the residue reproduces exactly (`125` lines, `12` files, `432` occurrences) | `TS-R-34`, `TL8-N-04`, `IT-R-05` |
| 27 | `R-A-23` loses its only evidence with the reader | `AC-46` — the shaped secret is masked **at write** and on the console path, with a prose control so the row cannot pass by over-masking | `IT-R-01`, `IT-R-02` |
| 28 | The advisory row carries `IT-N20`'s reader-side mitigation | `AC-47` — `CVE-2026-119371` is **disclosed, not mitigated**; `R-A-22` is pinned without an implementation and no mitigation is claimed | `IT-R-08`, `ARC-R-02` |
| 29 | `SE-1` "is reopened by `I4`… if `OD-1` is refused it is never owed" | **Neither fired nor reopened**: no rendering surface lands, `BLK-WEB-RENDER` stays open, `I2a`/`I7` move no `Version` row. **Dormant, not discharged** — the obligation passes to the first run that admits a surface | `TL8-R-08`, `SS-R-08`, `SS-R-09`, `IT-R-06`, `ARC-R-07` |
| 30 | `IT-C8` (a `0700`/`0600` gate) was a plan-step condition | **Re-worded by its own owner**: it binds the start gate of a *listener* and never the existing writer's writes, which run at `0777` on this host with `os.chmod` inert | `IT-R-03` |
| 31 | `R-A-26` was described only as a stamp | It is **identity only**: it makes this store refused by `achat.monitoring.state.check_identity` with its "belongs to another application" sentence, and `I3b`'s gate runs `test_achat_state` | `ARC-R-06` |
| 32 | The eight-path route table is a decision of this plan | It is a **proposed** record (`AD-02`), bound to the `I2b` blob; no artefact outside `spec/` may carry a second route enumeration, and `AC-45` compares `V10`'s parsed set with `ROUTES`, never a literal | `ARC-R-03` |
| 33 | The reader's surface ruling lives in a §3.1 cell | It becomes **`AD-01`**, a numbered decision record with a lifetime, transcribed in the task note | `ARC-R-01` |
| 34 | `I7`'s new section is `## 21` and its ids are "the next free id after `I2a`'s mint" | Part A takes **`## 20`** (Part A runs `## 1`…`## 19`; Part B restarts at `## 1`), ids from **`R-A-30`**, `S1-26` added, `R-A-22`/`-28`/`-29` held by a stated hold table | `SS-R-10`, `SS-R-14` |
| 35 | "the orphan set is now empty" | Under the deferral the SIGTERM element's carrier is deferred; it is **transferred in writing** to that run, not claimed delivered | `TL8-R-11` |
| 36 | The bypass reservation had no carrier | `T-1b` writes one reservation row in `docs/tasks/acpgen-v2.3.0-closure.md` §2 — the carrier rule 8 names — and may not touch §12.1, §12.2 or mint an `SE-\d` | `TL8-R-07`, `DOC-R-06`, `DOC-R-07` |
| 37 | `AC-06` counts the note's sections with no floor | Floor `≥ 1` commit examined; control `docs/tasks/acpgen-v2.3.0-release-cut.md` → **2** commits touching `spec/` out of 5 | `DOC-R-09` |
| 38 | The note's ten sections carry the advisory and retention tables by implication | Both tables are **in the contract** (owner `documentalist`, landing `T-1b`); the cross-reference to "§7.1's ten sections" is corrected to contributions **B.8** | `TS-R-35` |
| 39 | `AC-19`, `AC-23` name no working directory | Both name `cd "$(mktemp -d)"` for the artefact and keep the in-module assertion under `cd tests` | `TS-R-36`, `TS-R-37` |
| 40 | "`absolute_modules` is blind to `ImportFrom`" | **Wrong as worded**: `ImportFrom` is parsed (`tests/support/staticscan.py:100-106`); the blindness is to knowledge acquired through an imported symbol, so a "knows sqlite3" row needs its second assertion | `ARC-R-08` |
| 41 | The record cites `SS-R-04` with no row | The row exists in §3.1: the two-write consistency rule | `SS-R-11` |
| 42 | The provider, Ollama and container notices are worded as refusals | A deferral is not a refusal: `I2b`/`I4`/`I5`/`I8` and the provider cards are **deferred**, and the changelog says so with the literal word and an owner | `DOC-R-05` |
| 43 | Live figures were quoted without an instant | Every live figure carries command, UTC instant and base SHA, and no acceptance row may pin one (§1.1) | `TL8-N-04`, `IT-R-05` |

---

## 1. Measurements this plan rests on

`PY` = `./.venv/Scripts/python.exe -B` (CPython 3.14.7 `win32`). Every suite runs as `cd tests && ../.venv/Scripts/python.exe -B -m unittest <module>`; the root form `PY -m unittest tests.<module>` fails with `ModuleNotFoundError: No module named 'support'`.

### 1.1 The two conventions

- **Tree figures** are reproducible from a git object and carry the commit.
- **Live-state figures** are an observation of a mutable, git-ignored store. They carry a probe command and a UTC instant, never a commit, and **no acceptance row may pin one** (`IT-N28`, `TS-R-34`).

| Measurement | Command | Value |
| --- | --- | --- |
| Base | `git rev-parse HEAD` | `ac15120…` |
| Named authority absent | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec` | `0` |
| Withdrawal | `git log --oneline -1 -- spec/orchestrator_gui.spec` | `bf2a923` |
| Authority pin | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | `2df8299c…` / `3304` |
| The pin did not move between the last two bases | `git diff --stat 95e5796..ac15120 -- spec/` | empty — **no gate re-run owed at this blob** |
| `spec/` inventory | `git ls-tree --name-only HEAD spec/ \| wc -l` | `12` |
| `orchweb/` absent | `git ls-files 'orchweb/*' \| wc -l`; `git status --porcelain -- orchweb/` | `0`; empty |
| The only socket importer | `git grep -ln '^import socket' -- 'acpgen/*.py' 'orchestration/*.py' 'achat/*.py'` | `acpgen/gui.py` |
| Part A excludes a web surface | `sed -n '282,285p' spec/acpgen_and_monitor.spec` | "A web interface, and any interface other than the L5 local desktop monitoring GUI (§16) … **no sockets, no network listener**" |
| Part A section series | `grep -n '^## ' spec/acpgen_and_monitor.spec` | Part A `## 1`…`## 19`; Part B restarts at `## 1` and reaches `## 20` (`:2924`) |
| `### 11.` headings | `grep -c '^### 11\.'` | `4` |
| Requirement ids in force | `grep -oE 'R-A-[0-9][0-9]' spec/acpgen_and_monitor.spec \| sort -u` | `R-A-01`…`R-A-15`; `R-A-16`…`R-A-29` free (`0` occurrences anywhere in `spec/`) |
| `S1` items | `grep -cE '^[0-9]+\. \*\*S1-[0-9][0-9] '` | `24` |
| Whole-file keyword parity | `grep -cE '\b(MUST\|SHALL\|SHOULD\|MAY\|REQUIRED)\b'` | `15` = `15` requirement items |
| The id walk | `sed -n '467p' tests/test_spec_truthup.py` | `range(1, 16)` |
| The `S1` walk and the heading count | `sed -n '485p;646,649p'` | `range(1, 25)`; `4` headings |
| The region a live test reads | `sed -n '557,558p;686,735p'` | `### 11.3` → `## 12.`; forbids `CR-\d\d`, a `\| Residual scope` line, a `\| Expiry, earlier event` line, `DEV-WEB-` |
| Declared security prefixes | `sed -n '120,136p' tests/test_spec_blob_pin.py` | **eight** for the authority (the ninth belongs to `spec/monitoring.spec`) |
| `SE-1` | `sed -n '1090,1097p' spec/acpgen_and_monitor.spec` | expiry `2027-03-06T00:00:00Z`; trigger "any rendering or disclosure change on the loopback surface, `BLK-WEB-RENDER` closing, …" |
| `SE-2`'s earlier event | `sed -n '1075,1084p'`; `:1096` | limbs (a) `Version` row, (b) a write touching `R-A-12`/`-13`/`-14` or that file's security clause set; `SE-1`'s own sentence names limb (a) only |
| The authority's `Version` row | `sed -n '5p'`; `spec_release('.')` | `v2.3.0` — unchanged by this cycle |
| The console block today | `sed -n '333,340p' orchestration/__main__.py` | the header string's length, measured: **`80`**; options rendered `  {index}) {question}` |
| `ascii_only` exists | `grep -n 'def ascii_only' acpgen/presentation.py`; `:118`, `:182` | `:87`, applied to every printed line and table cell |
| The block's prefix convention | `grep -n 'Q{i}' docs/plans/orchestrator-gui-reentry-contributions.md` | `:593`, "header line unchanged at 80 columns; `Q{i}/{n}`" |
| `recommended` has no producer | `grep -rc recommended orchestration/*.py` | `0` everywhere |
| `PRAGMA application_id` / `user_version` | `grep -c 'PRAGMA application_id' orchestration/state.py`; same for `user_version` | `0`; `0` |
| The pragma invariant | `sed -n '307p;309p' tests/test_orchestration_phase_migration.py` | `def test_no_schema_version_pragma_is_used`; `assertNotIn("PRAGMA user_version", …)` |
| `achat`'s identity | `sed -n '42,43p;403,416p' achat/monitoring/state.py` | `APPLICATION_ID = 0x41434854`, `USER_VERSION = 1`; three refusal branches, incl. "carries no identity" and "belongs to another application" |
| That taxonomy is unpinned | `grep -rn 'carries no identity' --include=*.py \| grep -c tests/` | `0` |
| No read contract exists today | `grep -rn 'mode=ro\|query_only' orchestration/ \| wc -l` | `0` |
| The reader's derivation | `grep -n 'store\.directory'`; `grep -o 'store\.[a-z_]*' monitor.py` | `views.py:155`, `:217`, `__main__.py:253`; `attempt 2`, no `attempt` in `views.py` |
| Port range | `sed -n '64,65p' acpgen/gui.py` | `MIN_PORT = 1`; `validate_port(0)` → exit `2` |
| Guard suite | `cd tests && PY -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 165`, `OK`; per module `28 / 12 / 31 / 23 / 20 / 51` |
| A missing root scans as `set()` | `support.staticscan.modules_importing(<absent root>, ('socket',))` | `set()` — fails closed only in a set-equality row |
| `ImportFrom` is parsed | `sed -n '88,107p' tests/support/staticscan.py` | `from sqlite3 import Connection` → `{"sqlite3"}`; `from orchestration.state import Store` → `{"orchestration"}` — blind to *knowledge gained through* a symbol, not to the node |
| A count over an absent operand | `grep -rc 'Store(' orchweb/ \| wc -l`; `echo $?` | `0`, exit **`2`** — indistinguishable from a clean scan |
| Design registry | `grep -rh '^surface:' docs/design \| wc -l`; `ls docs/design/as-built/*.md \| wc -l`; dict sizes | `5`; `7`; `5 / 7 / 3` |
| Registry literals | `sed -n '391p;457p;461p;472p;499p' tests/test_design_checklist.py` | `5`, `5`, `6`, `5`, floor `8` |
| Component inventory | `grep -c '^\| ' docs/design/component-inventory.md`; `COMPONENT_NAMES` | `18` (16 rows + 2); **16** names; "sixteen" at `:4`, `:7`, `:36`, `:73`, `:79` |
| A design page may carry no `surface:` marker | `sed -n '9p' docs/design/review.md` | precedent: locator only, `Derived from: ## 15. Acceptance criteria` |
| The blocked vocabulary | `grep -n 'BLOCKED_TOKEN\|CONFORMANCE_WORD_RE\|BLOCKED_SUBJECTS' tests/test_design_checklist.py` | `:142`, `:102`, `:150-157`, asserted `:691-707` |
| The changelog census | `git show HEAD:CHANGELOG.md \| grep -n 'orchestrator_gui\.spec'` | `52, 197, 215, 256, 266, 278, 532, 540, 705, 829` — ten lines, one occurrence each, no duplicates |
| The five present-tense bullets | `sed -n '197p;215p;278p;532p;540p'` | `197`/`215` cite the withdrawn source; `278`/`532`/`540` describe it in the present tense |
| The five that already state it | `:52, :256, :266, :705, :829` | nothing owed |
| The notice's insertion point | `sed -n '7,9p' CHANGELOG.md` | `## [Unreleased]`, blank, `### Added` — the notice becomes line 9, `### Added` moves to 11 |
| Changelog counters | `grep -c 'orchestrator_gui\.spec'`; `grep -c '^## '`; `grep -c '^### '`; `grep -cE '^  \*\*(Not in force\|Citation corrected)'` | `10`; `1`; `17`; `0` |
| Only one test reads the changelog, and not this region | `sed -n '276,283p' tests/test_release_docs.py` | it slices `## [Unreleased]` → `### Added`, which discards the region the notice lands in |
| Each content block must cite the authority and the word `phase` | `sed -n '285,292p'` | Added and Changed; Security needs the authority and `SE-2` |
| The closure note's carrier table | `sed -n '88,100p' docs/tasks/acpgen-v2.3.0-closure.md` | preamble "**none of these landings took one**"; five columns, `Reservation` last |
| The note's closed sections | `sed -n '96,105p;112,118p;119,125p;165,167p' tests/test_release_docs.py` | §12.1/§12.2 field-wise equal to the authority; `SE-\d` set equal; thirteen `## \d.` sections in order; **§2 is free** |
| The cut note's spec-touching commits | `git show --name-only` over its five commits | **2** touch `spec/` — the control value |
| `docs/README.md` conventions | `grep -c '^### ' docs/README.md`; `sed -n '81,85p'` | `3` (`:64`, `:79`, `:103`); house rule: one line, one `grep`, never reworded |
| Dead citations | `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' \| grep -vc '^HEAD:spec/orchestrator_gui'` | `4` — `agents/spec_specialist.md:69`, `:77`, `spec/achat-web-cli.md:47`, `.fr.md:50` |
| The mirrors' shape and size | `sed -n '1,4p' spec/orchestrator_gui.md`; `wc -l` both | H1 line 1, blank 2, blockquote 3–4; `116` / `130` |
| The claim copies | `grep -c 'release authority of the repository\|autorité de release du dépôt\|WCAG 2.2 AA\|Olloma\|décission'` | EN `:16`, `:41`; FR `:16`, `:27`, `:49`, `:54` — **6** lines, 6 instances |
| The task note | `ls docs/tasks/orchestrator-gui.md` | absent; 57 notes exist |
| The gatekeeping table | `sed -n '151,161p' docs/team-workflow.md`; `ls agents/*.md \| wc -l` | 9 rows for 11 profiles |
| `R-OG` ids | `git show bf2a923^:spec/orchestrator_gui.spec \| grep -oE 'R-OG-[0-9]+(\.[0-9]+)*' \| sort -u \| wc -l` | `41` unique; `0` resolve in the authority |
| `--no-stdin` has no normative home | `grep -c no-stdin spec/acpgen_and_monitor.spec`; `grep -n 'no.stdin' orchestration/__main__.py` | `0`; `:132`, `:359-361` |
| `hunter2` masking | `redact('password=hunter2')` | `password=***REDACTED***` — the masker masks the **shape**, so bare prose is left readable by design |

### 1.2 The live store — observations, with an instant

Probe: one connection opened as `file:.acp-orchestrator/state.sqlite3?mode=ro` through `PY`, plus `find`, `stat`, `ls`, at **2026-12-07 (UTC), base `ac15120`**. Two sessions read it independently at 11:40Z and 11:41Z; agreeing values are stated once.

| Fact | Value |
| --- | --- |
| Rows | `runs 8`, `steps 48`, `attempts 31`, `agents 16`, `tokens 0`, `sandboxes 0`, `run_env 0` |
| Identity | `application_id 0`, `user_version 0`, `schema_version 11` (a fresh store measures `9` — **not** a fingerprint key), `journal_mode delete`, `state.sqlite3` `954 368` B |
| Modes | `.acp-orchestrator` `777`, `state.sqlite3` `777`, mount `v9fs` (9p); `os.chmod(0o700)` then `stat` → `0o777`, on 9p **and** on ext4 over the WSL share |
| Transcripts | **81** `*.jsonl`; 24 lock files, 0 bytes, no owner recorded |
| At-rest residue | **125** lines in **12** files carry a literal `password=hunter2` (432 occurrences); `419` occurrences are already `***REDACTED***`; `redact_text` **would** change the 125, so they were not masked at write. The read path re-masks (`views.py:62-70`, applied `:179`, `:224`), so nothing **served** leaks |
| Requests | 4 of 8 contain the **word** `password` as prose about masking; `0` contain `hunter2`; `0` contain a shaped assignment carrying a value |
| Tree | `151 619 456` B at 11:40Z (the figure moves; it is an observation, not a baseline) |

---

## 2. Scope

### 2.1 In scope — eight increments, none of which needs a new authority

1. **`I0`** — the gate record at the current blob, released as `### Annex A` of the task note (no `spec/` write).
2. **`I1a`** — the two mirrors repaired, the four live dead citations repointed, the `--phase` block added to the English mirror, the six unauthorised claims withdrawn from both.
3. **`I1b`** — the changelog annotated, the index convention registered, the task note created and completed, `tests/test_release_docs.py` extended by one case, the closure note's §2 reservation row written.
4. **`I1c`** — the shipped `agent-monitoring` surface registered in the design record.
5. **`I2a`** — one authority write: `### 11.5` carrying **seven** clauses, two commits (`C1` text, `C2` re-pin), its forced test edits, both authority mirrors, a gate pass and an ITSO re-verdict **at the new blob**.
6. **`I3a`** — the questions register in code: tables, migration contract, delete inside `drop_run`, masking at write, the `questions` verb with the block's normative form, its design record.
7. **`I3b`** — the `recommended` producer, the answer's masking, the writer's identity stamp, the pragma invariant's amendment.
8. **`I7`** — the end-of-run authority documentation `AGENTS.md` mandates: a **second** authority write, Part A `## 20`.
9. **`I9`** — chartered here, **not** run here: the store's access control (`OD-4`'s reservation).

### 2.2 Deferred, not refused — and the difference is recorded

A deferral is not a refusal: it postpones a build for want of authorisation and extinguishes nothing. `I2b`, `I4`, `I5`, `I8` and the hub answer route are **deferred with their analysis intact** — their clauses, acceptance rows and gates are carried in §6.2 with the commit that must reinstate each.

| # | Deferred | Why it cannot run this cycle | Reopens when |
| --- | --- | --- | --- |
| 1 | `I2b` — the scope admission (`§2`, `§4`, `V9`–`V15`, `R-A-28`, `R-A-29`) | Part A `§2:282-285` excludes the surface; opening it is a scope change **and** a disclosure change, and the operator gave no explicit authorisation | a run holding explicit authorisation for one read-only loopback surface |
| 2 | `I4` — `orchweb/` and its pages | needs `I2b`'s clauses and `OD-2`'s named acceptance of the listening residue | the same run, plus `I9` |
| 3 | `I5` — the hub read API | needs `I4` | the same run |
| 4 | `I8` — the `SE-1` re-issue | no rendering surface lands, so the trigger has not fired; the obligation is **dormant, not discharged** | the first run that lands any rendering surface, **before** that surface's first commit |
| 5 | the hub answer route (`I6`) | no transport terminating inside the single writer, and no consumer of a delivered answer (`IT-N10`, `ARC-04`, `DV5-C3`) | a run that lands both |

### 2.3 Refused, with the clause, the owner and what would reopen it

| # | Refused | Refusing text | Owner | Reopens when |
| --- | --- | --- | --- | --- |
| 1 | A container-served surface, a published port, `docker build`/`docker run`, a read-only state mount, and "aucun secret n'entre dans l'image" as an **image** property | Part A `§2:282-285`; `AR-02`; no tracked `Dockerfile`; the authority says `docker` **0** times | `architect` | an authority clause admits a container |
| 2 | Provider API-key entry, replacement or removal on a page | `§10` item 5 *Secrets* (`:907-912`); `SEC-03`; the request's only citation (`R-OG-4.3`) resolves to nothing | `itso` — never | nothing |
| 3 | Editing `agents/*.md` from a browser, even behind a draft | `SEC-04`; eleven self-binding profiles | `itso` | an authority clause and an ITSO review of the write path |
| 4 | Any route that mints, extends, lists **or consumes** a token | `§10.2`; `SEC-02`, `ARC-04`; `V9`'s re-scope makes this a consequence | `itso` | a transport terminating inside the single writer |
| 5 | Ollama controls, and the "Olloma: docker traffic monitoring and inspect" line | `§10` item 2 (`:894-897`) spends the single state-changing action; `PD-R-09` | `itso` | an authority clause awarding a second one |
| 6 | Replacing or removing the tkinter monitoring GUI | `§16` owns it; `V7`–`V15` govern `acpgen gui` only | `product_designer` — additive only | an authority clause retiring `§16` |
| 7 | Any `0.0.0.0` bind, any address from the environment or configuration | `V7` (`:2984-2988`); `AR-03` | `architect` | an amendment naming another literal address |
| 8 | `<script>`, `<form>`, `<input>`, `<button>`, `http-equiv="refresh"`, inline style, external URL, `Refresh:` header, `aria-live` | `V11`, `V12`, `V13`; `PD-R-05` | `product_designer` | `V11`/`V12`/`V13` move in one blob with the pages, plus a designed pause control (SC 2.2.2) |
| 9 | Launching a run on a `.spec`/`.md` file from a page | `V10` admits no `POST` path; `V14` bars any route reaching a command | `architect` | `V10` and `V14` re-open with the single-action budget |
| 10 | The 1-second automatic refresh **on a served page** | `V11`/`V12`; SC 2.2.2; `PD-R-05` | `product_designer` | `V12` admits a mechanism and a pause control is designed |
| 11 | The `spec/monitoring.spec` GUI (`achat monitor`) — the request says it is not built | the request's own words; Part C pointer | nobody — out | the operator asks for it with its own spec pass |
| 12 | A decision/question log written to `/docs/<spec_name>.spec` | one release authority (`AUTHORITY_SPEC_PATH`); the gate reads `spec/`; a pushed `.spec` is irrevocable and unmaskable | `spec_specialist` + `itso` | an amendment moving `AUTHORITY_SPEC_PATH` |
| 13 | Any change to the **content** of the eleven role profiles | `SEC-04`; a path repair inside `agents/spec_specialist.md` is a factual correction | `itso` reviews the diff | — |
| 14 | Packaging `orchweb` in the wheel | `ARC-12`: `orchestration` is first-party **unpackaged** (`tests/test_suite_size.py:27`); `orchweb` joins `UNINSTALLED_FIRST_PARTY` instead | `architect` | one decision that packages the whole control plane together |
| 15 | An audit row written into the store by a read surface | `ARC-13`, `AC-24`, `V14`'s "do not write a file": the access record is a masked line on **stderr**, and `total_changes == 0` is asserted | `itso` + `architect` | a mutating route lands |
| 16 | A block code minted by the plan or a design page (`BLK-AT-TRAVERSAL`) | the registered code is `BLK-WEB-RENDER` (`spec:1097`, `:2851`, `:3035`); `PD-R-20`, `SS-20` | `itso` | an authority write registering a second code with its subject, owner and reopen condition |
| 17 | Relocating or re-permissioning the state root **inside this plan** | `DBA-10`, `IT-N27`, `TL-R-31`: the root is hard-coded at six sites and a `st_mode` gate cannot pass under this interpreter on any host | `dba_dwh_specialist` + `itso` | `I9` (§4) |
| 18 | The literal SIGTERM **delivery** on this interpreter | measured: `os.kill(pid, SIGTERM)` → child return code `15`, handler never run, win32 CPython 3.14.7; precedent `BLK-SIGINT-130` | `tester` | a platform where delivery is observable; the clean-stop obligation is carried by `I4` |
| 19 | A second route enumeration in any artefact outside `spec/` | `AD-02` (§3.3); the two predecessor documents (`orchestrator-gui-plan.md` 6 rows, `orchestrator-gui-contributions.md` 18, including mutating routes this plan refuses) are records of the withdrawn component, not authorities | `architect` | the `I2b` blob |

### 2.4 Where each requested element lands

| Requested (French mirror) | Delivered by | Status |
| --- | --- | --- |
| List runs, per-step status, transcript viewer, redaction | `achat runs list`, `achat status --watch`, `achat show`, `achat transcript` | **shipped, terminal**; the page is deferred (`I4`) |
| Transcript live follow | `orchestration transcript --follow` (`__main__.py:145`) and the `§16.8` live tail — **not** `achat transcript`, which has no `--follow` | shipped, terminal; the page cannot tail (rows 8, 10 of §2.3) |
| "Rafraîchi chaque seconde" | `status RUN_ID --watch` (`sleep(1)`); `agent-monitoring --interval 1` | shipped, terminal; the page cannot carry it |
| Pending decisions with numbered options and the endorsed one marked | `I2a`'s `R-A-24`/`R-A-25` + `I3a`'s renderer and verb | **console after `I3a`**; the page is deferred |
| Where an answer is given | one printed closing line naming the `operator_delegate` in the primary thread (`I3a`) | **console after `I3a`** |
| Browse `agents/*.md` with the dimension each gates | the reader route in `I4`; on disk today | **page deferred** |
| Profile edit behind a draft and a confirmation | — | **refused** (row 3) |
| Hub REST API | `I5` read half; the answer route is withdrawn this cycle | **deferred** |
| AI providers page (7 cards, subscription or key, usage, Tester) | — | **deferred** by rule: no authority clause states it. Substitute: the provider CLIs on the machine are the truth and `agents/*.md` the profile inventory (`./host_bridge/agent_clis_setup.sh` does not exist) |
| Ollama model card | — | **deferred** (row 5); Ollama stays usable outside this product's UI |
| "Déclencher un flux sur les .spec ou .md" | — | **refused** (row 9); `create` + `start FILE` stays the path |
| `--no-stdin`; phase recorded per run and immutable | shipped (`__main__.py:132`, `:359-361`); `--no-stdin` gains its clause as `R-A-20` | **`I2a`** |
| Container, published port, loopback-only bind | — | **refused** (row 1); a local process, loopback only, in a later run |
| "Aucun secret n'entre dans l'image ni dans son environnement" | — | **refused with the image** (row 1); the same invariant is **carried** for a local process: no secret in the served environment, no secret on a page |
| "Arrêt propre sur SIGTERM" | **transferred in writing** to `I4`'s run: a printed stop line, `server_close()` in a `finally`, `KeyboardInterrupt` → `130`, no `signal` import; the literal delivery is **blocked** and measured | **deferred with its carrier named** — not delivered, not dropped |
| MCP stdio server and the control/maintain verbs | shipped under Part C: `achat mcp`, `achat issue-token`, `achat stop`, `resume`, `retry`, `achat rotate-transcripts` | already delivered |
| The console, the ACP flow and the eleven profiles documented in the authority | `I7` | **owed by `AGENTS.md`; absent today** |

### 2.5 The French-only elements

Measured at HEAD: the French mirror is `130` lines / 22 top-level bullets, the English `116` / 20; every English bullet maps onto a French one; **three** French-only elements and **no** English-only element.

| Element | FR line | Basis | Disposition |
| --- | --- | --- | --- |
| The `--phase` block | `:28-36` | shipped and normative (`### 11.2`, `R-A-12`–`R-A-14`) | **add to the English mirror**; the French text omits `unrecorded` from the provenance set — corrected in `I1a` |
| "Les questions et décission sont log dans /docs/<spec_name>.spec" | `:27` | none; the path cannot exist (row 12) | **refused**, with a pointer to the questions register and the task note |
| "**Olloma** : docker traffic monitoring and inspect" | `:54` | none; a misspelling; a control surface would spend the single state-changing action | **refused** (row 5), one sentence, no silent drop |
| The `R-OG-*` citations | `:92`, `:128` | `0` resolve anywhere; 41 unique in the withdrawn file | repointed by `I1a` to the authority by heading; present in both mirrors, so not French-only |

---

## 3. Decisions

### 3.1 Resolved by an active rule (`auto`, with the determining rule)

| Decision | Resolution | Determining rule |
| --- | --- | --- |
| Where this component's normative text lives | A Part A amendment of `spec/acpgen_and_monitor.spec`; no new component spec | withdrawal record §2.9; `AGENTS.md` one-authority |
| Container or process | **Local process**; the operator is owed a notice, not a question | rule 1 — `AR-02` final |
| **The four operator decisions** | **None is posed.** `OD-1`/`OD-3` are `auto` on the status-quo branch; `OD-2` is withdrawn as moot; `OD-4` is a reservation with its own increment (§3.2) | rules 6 and 2; `AGENTS.md` "Planning"; governance escalation |
| Where the listener lives (later run) | **`orchweb/`**, repository-local, **unpackaged**: `server.py` the sole network importer, `pages.py` no `sqlite3` and no network, `readstore.py` the only other `sqlite3` knower and the only file reader, `api.py` the machine routes, `__main__.py` the entry | rule 2 — `SEC-05`; `tests/test_static_scans.py:80-81`; `AR-01`; `ARC-12` |
| Route surface (later run) | The eight enumerated `GET`/`HEAD` paths, recorded as **`AD-02`** — proposed, not in force | rule 1 — `ARC-09`, `ARC-R-03` |
| The scope amendment's size (later run) | Part A `§2` + `§4` **and** Part B `V9`, `V10`, `V11`, `V12`, `V14`, `V15` in **one blob**, plus `R-A-28`, `R-A-29` and the `SE-1` re-issue | `ARC-10`, `IT-N17` |
| The reader's contract (later run) | **`AD-01`** — path-free, `{close, current, history, list_runs, questions, run, steps}` + `transcript(run, step, attempt)`; no `directory`, no `lock`, no `recover`, no write method; every transcript read passes `check_transcript_path` | rule 1 — `ARC-08`, `ARC-R-01` |
| Mask before render | Every served and printed line passes `§16.8 R-A-03`; one masked form, through `orchestration/transcripts.py`; an answer **and a question's text** are masked **at write**; `R-A-23` **cites** `§16.8` and amends nothing there | rule 2 — `SEC-01`, `SEC-08`, `IT-N12`, `IT-N25`, `SS-29` |
| New state tables | Deleted by an **explicit statement inside `drop_run`'s transaction**; `ON DELETE CASCADE` is defence in depth; the audit table's retention is stated and outlives the run by design | `R-A-21`, `DBA-01`, `DBA-13`, `TS-R-05` |
| The questions register's creation contract | Statement-by-statement inside **one** `write()` transaction, **never `executescript`**, additive only, a partial register refused with one `Error:` line | `DBA-08`, `R-A-27`, `SS-24` |
| The questions register's key and columns | `(run_id, attempt_id, ordinal)`; one `recommended` per question as a partial unique index; its own `text`; `REFERENCES runs(id)`; a lifecycle (`state`, `created`, `answered_at`, `answered_by`, `answer`) | `DBA-01`, `DBA-03`, `DBA-14`, `DV5-15` |
| The store shapes (later run) | **Three**: `S0` seven tables + `(0,0)`; `S1` the writer's declared set + `(0,0)`; `S2` declared set + the stamp. Keys: table set, `runs` columns, identity pair, `journal_mode`. **Never `schema_version`** | `DBA-07`, `IT-N20`, `SS-25` |
| The identity stamp | `R-A-26`; inside `write()`'s transaction; **reads `PRAGMA application_id` and skips when present**; identity **only** — it makes the store refused by `achat`'s reader, which `I3b` asserts | `DBA-03`, `DBA-04`, `DBA-09`, `ARC-R-06` |
| `(recommended)` presentation | Numbered options, the endorsed one carrying the literal ASCII ` (recommended)`; reserved before truncation; never colour, weight or a glyph; no marker when the producer set none | rule 3 — `PD-13`, `R-A-24`/`R-A-25`; `agents/operator_delegate.md` rule 2 |
| The block's form | Constant header measured at exactly `80` columns (today `__main__.py:334`), one question line prefixed `Q{j}/{n} `, options `  {j}) {label}`, budget `80 − len(prefix) − 14`, order **mask → clip → truncate**, ASCII with `?` substitution | rule 3 — `PD-R-15`, `PD-R-26`, `PD-R-40`, `PD-R-43`, `PD-R-44` |
| ASCII and French input | The authority binds "plain ASCII, no ANSI escapes"; a non-ASCII character is rendered `?` through the house helper, so a French question prints with `?` for its accents | rule 3 — `PD-R-43`; precedent `acpgen/presentation.py:87` |
| The name of the questions store | **The questions register**; `§11.3`'s recommendation register keeps its name | rule 3 — `PD-R-47`; principle 5 |
| Design registration | One surface per commit: `I1c` registers `agent-monitoring`; `I3a` registers `recommended-marker`, `option-row`, `question-block` and grows `COMPONENT_NAMES` 16 → 19; `I4` would register the web surface in the commit that lands it | rule 3 — `PD-12`, `PD-R-03`, `PD-R-24`, `PD-R-41` |
| Design gates | **Every material increment carries its `product_designer` gate** — `I1c`, `I2a`, `I3a`, `I3b`, and narrow for `I7` | `PD-R-23`, `TL8-R-12` |
| Blocked evidence | `blocked (BLK-WEB-RENDER)` only; no plan-minted code; no conformance word on a blocked subject | rule 2 — `PD-R-20`, `PD-R-21`, `IT-N26` |
| `--no-stdin`'s home | A **new `### 11.5`**, never `§11.2` (a declared security heading) and never a change to `§2`, `§10`, `§16.8` or Part B `§20.2`; its **title begins with none of the eight authority security prefixes**, and its body adds none of the four forbidden shapes of the `### 11.3` → `## 12.` region | rule 11 — `SS-02`, `SS-09`, `SS-11`, `SS-R-07`, `SS-R-12` |
| Requirement IDs | **Seven** land in `I2a`: `R-A-20`, `-21`, `-23`, `-24`, `-25`, `-26`, `-27`. `R-A-22` is **held** with `R-A-28`/`R-A-29` for the surface blob; `I7` mints from `R-A-30`. A clause lands only with a carrier inside its landing's approved set | rule 5 + rule 11 — `SS-R-05`, `SS-R-06`, `SS-R-10`, `ARC-R-02` |
| **The two writes' consistency (`SS-R-04`'s row)** | **Two authority writes, two blobs**: `I2a` first, `I7` second, each as `C1`/`C2`, each owing its own gate pass, ITSO re-verdict and mirror regeneration. One allocation per id from the next number neither minted nor held; a hold binds only where **this** plan states it and names the consuming landing; the `:467` tuple registers what has **landed** and this table registers what is **held**, disjointly; each write's `S1` item names the ids it mints | `SS-R-11`, `SS-R-04` |
| The pin's shape | **Two commits**: `C1` the text (red by design), `C2` the re-pin; gate record and ITSO verdict are **void at the new blob** and re-issued there | rule 11; `SS-13` |
| The notice's position and owner | Line **9** of `CHANGELOG.md` (first non-blank line of the section body, blank at 10, `### Added` moves to 11) and line **3** of each mirror (first line of the banner block, below the H1); the verbatim text is fixed in §3.3 and registered in a fourth `###` subsection of `docs/README.md` (five strings) | `SS-10`, `IT-N14`, `DOC-07`, `DOC-35`, `DOC-R-01`, `DOC-R-11` |
| Deferral is not refusal | A changelog entry records a deferred element with the literal word `deferred`, the deciding act and its owner, never as `refused`/`withdrawn`/`abandoned`, and never with a `**Not in force:**` marker | `DOC-R-05`, `TL8-R-01` |
| `V15`'s scope (later run) | Rewritten to name the `§4` package roots, one importer **per served surface**, and the three `sqlite3` knowers | `IT-N15`, `ARC-11` |
| The task note | **One writer, the `documentalist`**, from creation; ten `## ` sections + `### Annex A` + the advisory table + the retention table; **commit-disjointness** from `spec/` is the authorship check, with a floor | `DOC-23`, `DOC-31`, `TS-R-35`, `DOC-R-09` |
| The bypass reservation's carrier | One row appended to `docs/tasks/acpgen-v2.3.0-closure.md` **§2**, plus one preamble sentence; §12.1/§12.2 and every `SE-\d` mint stay closed to it | `TL8-R-07`, `DOC-R-06`, `DOC-R-07`, `DOC-R-08` |
| The two residual mirrors | Repaired in place by their owner in `I1a`; deletion remains the operator's | rule 4 — `SS-03`, `DOC-19` |
| The four live dead citations | Corrected in place, same landing; `CHANGELOG.md` is a **record** and is annotated, never corrected | rule 2 — `TS-R-11`, `DOC-26` |
| Version | None claimed; `v2.3.0` is delivered | `AGENTS.md` "Task branches and releases" step 4; `DOC-22` |
| Pipeline impact | **Nil** — no RDV/`CDC_view`/Oracle path is touched | `dba_dwh_specialist` |
| **The accepted risks** | `SE-2` is **not** fired by the `### 11.5` route; **`SE-1` is neither fired nor reopened** — no rendering surface lands, `BLK-WEB-RENDER` stays open, neither write moves the `Version` row. **Dormant, not discharged** | rule 2 — `IT-N17`, `IT-N18`, `SS-R-08`, `SS-R-09`, `IT-R-06`, `ARC-R-07` |
| The access record (later run) | One masked line per request on **stderr**; no file; `Connection.total_changes == 0` | `ARC-13`, `IT-N23` |
| The ephemeral port (later run) | `V7` amended in the same blob to admit `--port 0` on this surface | `DV6-06` |
| **`IT-C8`** | A **listener** refuses to start unless the directory is `0700` and the database `0600`, and is not started while the measured mode is `0777`; it binds a serving surface's start gate only, **never** the existing writer's writes | `IT-R-03` (re-worded by its owner) |
| Reuse of recorded input | Lawful — and six recorded claims were corrected rather than repeated (§8.2) | `AGENTS.md` "Planning" |

### 3.2 Decision record — the four operator decisions, none answered

The operator was given the four questions below and answered "use your judgment" to each. A judgment that spent an irreversible act or a nominative risk acceptance would exceed what silence authorises, so each is resolved on the status-quo branch, or carried as a reservation. **Nothing in this cycle may be read as the operator's answer.**

| Decision | Question (verbatim, French) | Status | Determining rule / role | Open for the next run |
| --- | --- | --- | --- | --- |
| `OD-1` | **Ouvrir la surface web locale dans l'autorité ?** — option 1 autoriser l'écriture unique qui ouvre la surface ; option 2 ajourner et livrer les huit incréments ; option 3 refuser | **`auto` — deferred to the status quo** (option 2). Eight increments run; `I2b`, `I4`, `I5`, `I8` and the hub answer route wait | `agents/team_lead.md` Governance and Escalation; rule 2 (a disclosure change is never traded for schedule); `TL8-R-01` | **yes** — the question is not extinguished, and a deferral is neither a refusal nor an acceptance |
| `OD-2` | **Accepter le résidu d'écoute sur la boucle locale, et à quelles conditions ?** | **Withdrawn as moot** — no listener, so nothing to accept. The exposure that exists **without** a listener is `OD-4`'s | `TL8-R-02`, `IT-R-03` | no — it revives only with `OD-1` option 1 |
| `OD-3` | **Sort des deux miroirs `spec/orchestrator_gui.md` et `spec/orchestrator_gui.fr.md` ?** | **`auto` — kept, repaired** (option 1). The repair is rule-determined; the **deletion is not authorised** and stays open | rule 4 (superseded content is documented, never silently deleted); `AGENTS.md` "Autonomy"; `TL8-R-03` | **yes** — deletion remains the operator's |
| `OD-4` | **Sort du magasin lisible par tout compte local (indépendant de la surface web) ?** | **Reservation, not an acceptance** (option 1): increment **`I9`**, owner `dba_dwh_specialist` + `itso`, a host-fact reopen condition, and a hard gate that **no listener opens before it lands** | rule 7(b)/8 (a reservation is a written carrier with owner and reopen condition); rule 2 (a nominative acceptance is the operator's alone); `TL8-R-04`, `TL8-R-14`, `IT-R-11` | **yes** — the acceptance is the operator's to give or refuse |

**The `OD-4` reservation, as it must be worded and transcribed in the note.** Owner: `dba_dwh_specialist` (relocation, migration, reconciliation) and `itso` (write path, access control). Disclosed at 2026-12-07T11:40Z on base `ac15120`: `.acp-orchestrator` and `state.sqlite3` measure `777`, `os.chmod(0o700)` is inert on this mount, the tree holds `8` runs / `48` steps / `31` attempts, `81` transcript files, `24` lock files, and `125` transcript lines in `12` files carry `password=hunter2` in clear (`432` occurrences) while the read path re-masks. **Hard gate:** no listener opens — `git ls-files 'orchweb/*' | wc -l` → `0` **and** `git grep -ln '^import socket' -- 'acpgen/*.py' 'orchestration/*.py' 'achat/*.py'` → `acpgen/gui.py` alone — until `I9` lands with a verified migration and its own ITSO review. **Reopen condition is a host fact**: a second local account reaching the tree, a `--network host` container, a proposed listener, or a mode a `stat` proves. A count over a `grep` whose operand is absent is not evidence: it exits `2`.

### 3.3 Frozen texts — the notice, the markers, the block, the clauses, the held ids

These texts are fixed **before** `T-1a` and **before** `T-2a` starts, each with one owner, so that a gate can compare bytes and no writer improvises a template.

**N-1 — the changelog notice** (one blockquote line, `CHANGELOG.md` line 9, blank at 10):

```
> **Not in force:** the component specification `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; the bullets below are retained as the record of what was decided then, and none of them is a current requirement.
```

**N-2 — the two marker forms** (each on its own line, indented exactly two spaces, appended to its bullet; each names the path once):

```
  **Not in force:** `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; this bullet records what was decided then and states no current requirement.
  **Citation corrected:** the `spec/orchestrator_gui.spec` source named above was withdrawn at `bf2a923`; the current authority is `spec/acpgen_and_monitor.spec`, cited by heading.
```

Applied: `**Not in force:**` to `278`, `532`, `540`; `**Citation corrected:**` to `197`, `215`. The five at `52`, `256`, `266`, `705`, `829` already state the withdrawal and get nothing.

**N-3 — the two mirror banners** (line 3 of each file, one line each, never reworded per page):

```
> **Not in force:** this mirror is not the authority. The governing text is `spec/acpgen_and_monitor.spec`, and the component it described was withdrawn at `bf2a923`.
> **Non en vigueur :** ce miroir n'est pas l'autorité. Le texte gouvernant est `spec/acpgen_and_monitor.spec`, et le composant qu'il décrivait a été retiré à `bf2a923`.
```

**B-1 — the block's normative form, to be carried by `R-A-24`**: a constant header line printed once per invocation and filling exactly 80 columns; one question line per question prefixed `Q{j}/{n} `; one option line per option, indented two spaces and shaped `  {j}) {label}`, the endorsed option appending the literal ASCII ` (recommended)`; the marker reserved before truncation, so an endorsed label's budget is `80 − len(prefix) − 14`; the order mask → clip → truncate; plain ASCII with a non-ASCII character rendered `?`; no line above 80 columns; and one closing line, `Answer through the operator_delegate in the primary thread; nothing is answered from this command.`

**C-1 — the seven clauses of `### 11.5`, in reading order** (house form: lowercase parenthetical title, exactly one RFC 2119 keyword each, one `*Check:*` each, and **no** keyword in the preamble or in the `S1` item, so the file's parity stays `22 == 22`):

| Id | Subject | What the clause must state | Its `*Check:*` |
| --- | --- | --- | --- |
| `R-A-20` | `--no-stdin` | `orchestration start` SHALL NOT read standard input; when a step ends with open operator decisions it SHALL print `The agent needs operator decisions …` and exit `1`, exactly as on a non-TTY | `grep -c no-stdin`, and the printed sentence with exit `1` on a fixture |
| `R-A-21` | the questions register and `drop_run` | `drop run` SHALL delete every table referencing `runs(id)`, statement by statement inside the same transaction, before the referenced row; `ON DELETE CASCADE` is defence in depth; the audit table's retention SHALL be stated and SHALL outlive the run | `DropRunTests` under `foreign_keys` **`ON` and `OFF`** |
| `R-A-23` | masking at write | A question's text, an option's label, an answer and `answered_by` SHALL be stored masked through `§16.8 R-A-03`, and every printed line SHALL pass the same form | `AC-46`, with the prose control |
| `R-A-24` | the block's form | The `questions` verb SHALL print the block of `B-1`, character for character, with at most one ` (recommended)` per question | `AC-19`, with a 300-column label, a 300-column question text and a French label |
| `R-A-25` | the unmarked state | When the producer set no endorsement, the block SHALL print no marker and no substitute for one | `AC-19`'s unmarked fixture |
| `R-A-26` | the identity stamp | The writer SHALL stamp `PRAGMA application_id` inside `write()`'s transaction, idempotent by a presence read, with a value distinct from `achat`'s `0x41434854`, and the stamp SHALL make the store refused by `achat`'s reader | `AC-23` + `test_achat_state` |
| `R-A-27` | the register's creation | The migration SHALL add tables statement by statement inside one `write()` transaction, SHALL NOT call `executescript`, and SHALL refuse a partial register with one `Error:` line | `AC-20`'s injected-failure row |

**H-1 — the held ids** (`R-A-22`, `R-A-28`, `R-A-29`) are named here, with their consuming landing, and nowhere else; the `:467` tuple registers only what has landed.

**D-1 — the decision records the note transcribes.** **`AD-01`** (the reader's surface, `ARC-08`) and **`AD-02`** (the eight-path route set, `ARC-09`) carry the status *accepted, not yet built*. **A deferral postpones the build, not the decision:** neither lapses when the surface is deferred; each may be reopened only by a recorded ruling of the `architect` that names the served renderer dereferencing a withheld name — never by a later plan's silence, never by an operator decision that does not name it, never by the absence of its mint, and every later plan that touches the surface cites it by ID and states that it inherits it as written.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B`; every suite runs `cd tests && ../.venv/Scripts/python.exe -B -m unittest …`; previews under `build/previews/`; any probe of a store uses a **temporary working directory** — the root is `<cwd>/.acp-orchestrator` — never the live one.

### I0 — "The gate pass at the blob we have" *(no `spec/` write)*

- **Outcome:** the phase that follows starts on a specification somebody has read at the current blob, and the record says so.
- **Owner:** `spec_specialist` — **no file**; the record is released to the `documentalist` as `### Annex A`. **Depends on:** nothing. **Gate:** its own record.
- **Changes:** the record names `2df8299c…`/3304, that it is byte-identical to `95e5796`, and the **twelve** files under `spec/`. Verdict: admit `I0`, `I1a`, `I1b`, `I1c`, `I3a`, `I3b`, `I7`; admit `I2a` on the seven-id mint; withhold `I2b`, `I4`, `I5`, `I6`, `I8`.
- **Test steps:** `git show HEAD:spec/acpgen_and_monitor.spec | sha256sum` → `2df8299c…`; `| wc -l` → `3304`; `git status --porcelain -- spec/` → empty.

### I1a — "The mirrors stop claiming authority" *(no authority write)*

- **Outcome:** a reader of `spec/` cannot mistake either mirror for the governing text, and no live page cites a withdrawn path or a rule the authority never stated.
- **Owner:** `spec_specialist` — the eight `spec/*.md` mirrors, `agents/spec_specialist.md`. **Depends on:** `T-0d`, the frozen text `N-3`. **No pin move.**
- **Changes:** `N-3` as line 3 of each mirror; the H1 and derivation line re-pointed; the pasted authority paragraph removed from both GUI mirrors; the `--phase` block added to the English mirror; the six unauthorised claim lines withdrawn from both; the **four** dead citations repointed by heading; the profile's own citation repaired.
- **Test steps:** `sed -s -n '3p' spec/orchestrator_gui.md spec/orchestrator_gui.fr.md` → the two banners, one line each; `grep -c 'release authority of the repository\|autorité de release du dépôt'` → `0` on both; `grep -c 'WCAG 2.2 AA'` → `0` on both; `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' | grep -vc '^HEAD:spec/orchestrator_gui'` → `0` (measured `4` at `ac15120`); the pinned files' sha256 and line count unchanged; `cd tests && PY -m unittest test_release_docs test_spec_blob_pin test_spec_authority` → OK.
- **Gate:** `documentalist` wording review + `tester`.

### I1b — "The record tells one story" *(no authority write)*

- **Outcome:** the changelog stops describing a withdrawn component in the delivered tense without deleting a historical record; the index registers the notice convention; the task note exists; the reservation has its carrier.
- **Owner:** `documentalist` — `CHANGELOG.md`, `docs/README.md`, `docs/tasks/orchestrator-gui.md` (sole writer from `T-0d`), `tests/test_release_docs.py` (one case), **`docs/tasks/acpgen-v2.3.0-closure.md` §2** (one row + one preamble sentence).
- **Changes:** `N-1` at line 9; `N-2`'s five markers at the content anchors; a **fourth `###` subsection** in `docs/README.md` `## Documentation conventions` carrying `N-1`, `N-2` (both forms) and `N-3` (both languages) verbatim, plus one table row for the task note; the note completed with ten `## ` sections (the list in contributions **B.8**, re-scoped for a deferred surface), `### Annex A`, the **advisory table** and the **retention table**; the closure note's §2 row (five cells: this plan's landing, the commit that carries it, `docs + one test`, the paths, the `OD-4` reservation) and the preamble sentence "A row entered after `L7` belongs to another plan's landing; its fourth cell names that plan, and the reservation rule is the same for every row."
- **Forbidden here:** any `SE-\d` mint, any new `## ` section in the closure note, any edit inside `§12.1`/`§12.2`, any route enumeration.
- **Test steps:** `sed -n '7,9p' CHANGELOG.md` → heading, blank, `N-1`; `sed -n '11p'` → `### Added`; `grep -cE '^> \*\*Not in force'` → `1`; `grep -cE '^  \*\*(Not in force|Citation corrected):'` → `5` (`3` + `2`); `grep -c '^\*\*'` → `0`; `grep -c '^## '` → `1`; `grep -c 'orchestrator_gui\.spec'` → `parent + 6` with the parent measured at `git rev-parse <I1b>^` (`16` when the parent is `10`); the presence invariant over the parent's occurrence lines → no `MISSING`; `grep -c '^### ' docs/README.md` → `4`; `grep -c 'tasks/orchestrator-gui.md' docs/README.md` → `2`; `git diff --numstat <I1b>^..<I1b> -- docs/tasks/acpgen-v2.3.0-closure.md` → `+2 -1`; `grep -c '^## ' docs/tasks/orchestrator-gui.md` → `10`; `grep -c '^### Annex A'` → `1`; `cd tests && PY -m unittest test_release_docs` → OK **at 21 cases**, with the new case observed **red first**.
- **Gate:** `documentalist` + `tester`.

### I1c — "The shipped surface stops being invisible" *(design, no `OD-1`)*

- **Outcome:** the tkinter surface that ships as `orchestration agent-monitoring` gets the design record every other shipped surface has.
- **Owner:** `product_designer` — `docs/design/agent-monitoring.md`, `docs/design/as-built/agent-monitoring.md`, `docs/design/as-built/index.md`, `docs/design/README.md`, `docs/design/component-inventory.md`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`.
- **Changes:** `surface: agent-monitoring` with a locator on the single `## 16. Monitoring GUI` heading; an as-built page whose `measured` rows are in-process captures of shipped code and whose rendered/traversal rows are `blocked (BLK-WEB-RENDER)`; **no new code**; `SURFACE_PAGES` + 1, `AS_BUILT_PAGES` + 1, `SHIPPED_SURFACES` + 1; four count literals (`:391 5→6`, `:457 5→6`, `:461 6→7`, `:472 5→6`), floor `:499`/`8` untouched; the four stale "five" strings (`:387`, `:392`, `:397`, `:482`), the docstring `:11-12` and the comment `:69`; the as-built pages' own seven/eight strings (`tests/test_design_asbuilt.py:7`, `:48`, `:291`; `docs/design/as-built/index.md:1`, `:5`, `:16`); the surface page carries its **own** SC→verdict table, because `CHECKLIST_HEADER` has no surface column and the six `BLOCKED_SUBJECTS` are SC-keyed globally.
- **Test steps:** `grep -rh '^surface:' docs/design | wc -l` → `6`; the three dict sizes → `6 / 8 / 4`; `cd tests && PY -m unittest test_design_checklist test_design_asbuilt` → OK; `grep -rc 'seven pages\|exactly seven\|the five operator-facing'` on the six named lines → `0`; the page carries `blocked (BLK-WEB-RENDER)` on every rendered row and **no conformance word**.
- **Gate:** `documentalist` + `tester` + `product_designer` (independent session, named).

### I2a — "What already ships gains its normative home" *(authority write, two commits)*

- **Outcome:** the console's no-stdin rule, the questions register's deletion and creation contracts, masking at write, the block's form and the writer's identity become requirements a reader can find, **before** the plan that depends on them is approved.
- **Owner:** `spec_specialist` — `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/acpgen_and_monitor.md`/`.fr.md`.
- **Depends on:** `T-0d`, `T-1a`, `T-1c`, the frozen texts (§3.3). The `OD-1` deferral changes `I2a`'s **content**, not its lawfulness.
- **Changes — `C1`:** a new `### 11.5` whose title begins with none of the eight authority security prefixes, carrying **seven** clauses `R-A-20`, `-21`, `-23`, `-24`, `-25`, `-26`, `-27` in the form of `C-1`, with the block's form inside `R-A-24` (`B-1`), and no line of the four forbidden shapes of the `### 11.3`→`## 12.` region. Forced edits, by anchor not by line: `:467` → `range(1, 16)` plus `20, 21, 23, 24, 25, 26, 27` (**22 ids**); `:485` → `range(1, 26)` (one `S1-25` item added); `R-A-10`'s check re-derived to `1..25`; `AMENDED_BLOCKS` gains `("### 11.5 <title>", 7)` — a **non-vacuity condition, not a red**; the `4 → 5` headings assertion and its message.
- **Changes — `C2`:** `PINNED_COMMIT` = `C1`, the new sha256 and line count, the provenance comment; both authority mirrors regenerated. `DECLARED_HEADINGS` (`:122-136`) unedited.
- **Red/green, named:** `test_spec_blob_pin` **red at `C1` by design**, **green at `C2`**; both SHAs in the note with the pre-write triple and the post-write pair.
- **Test steps:** `grep -c no-stdin` → `≥1`; `grep -c '^### 11\.5 '` → `1`; `grep -c '^### 11\.'` → `5`; `grep -cE '^- \*\*13\.[0-9]'` → `6` (unchanged — no `13.7`); the whole-file parity stays `22 == 22`; `git diff -U0` touches no `§2`, `§10`, `§16.8`, `V7`–`V15` hunk; `cd tests && PY -m unittest test_spec_truthup` → OK at `C1`; `test_spec_blob_pin` → red at `C1`, OK at `C2`.
- **Gate:** spec gate **re-issued at the new blob** + ITSO verdict **re-issued there** + `documentalist` + **`product_designer`** (the block's form is what it gates). Approval attaches to those bytes.

### I3a — "The questions a run is blocked on become data" *(no socket)*

- **Outcome:** an open operator decision or clarification is persisted with its numbered options and its lifecycle; one console verb prints them in a form readable in an 80-column terminal; the form has a design record.
- **Owner:** `developer` — `orchestration/state.py`, `views.py`, `__main__.py`, `tests/test_orchestration_questions.py`; `docs/monitoring.md` + `docs/orchestration.md` (sequenced to the `documentalist`); **`product_designer`** — `docs/design/questions-block.md`, three `component-inventory` rows, `docs/design/interaction-guidelines.md` §3.3, `tests/test_design_checklist.py` (sequenced `T-1c → T-3a`).
- **Depends on:** `I2a` (`C2`), `T-1c`.
- **Changes:** the register tables (key `(run_id, attempt_id, ordinal)`; the question row carries `text`, `state`, `created`, `answered_at`, `answered_by`, `answer`, `REFERENCES runs(id)`; the option rows carry `ordinal`, `label`, `recommended INTEGER CHECK (0,1)` with a partial unique index; an audit table without a foreign key and with a stated retention); the migration statement-by-statement inside one `write()` (`_migrate_register()`), **never `executescript`**, additive only, a partial register refused with one `Error:` line; the writer exports its declared table set from **one** declaration so a fresh store's `sqlite_master` table set equals it, and a test asserts the equality; the explicit delete inside `drop_run`'s transaction; `record_questions` masking through `orchestration/transcripts.py`; the `questions` verb rendering the block of `B-1`, ending with the closing line naming the `operator_delegate`; the design registration of `recommended-marker`, `option-row`, `question-block` (`COMPONENT_NAMES` 16 → 19, the five "sixteen" strings, three inventory rows with every state cell in words, the templates in `interaction-guidelines` §3.3) in the **same commit**.
- **Test steps:** empty store → `No open questions for RUN.`, exit `0`; three options → three `  N) ` rows and exactly one ` (recommended)`; the header line measures `80`; under `cd "$(mktemp -d)"`, `awk 'length>80' build/previews/questions.txt | wc -l` → `0`; `LC_ALL=C grep -c '[^ -~]'` → `0` **on a French fixture** (`décision — «Oui», à valider`) with the marker intact and the budget `80 − len(prefix) − 14` respected; a 300-column option and a 300-column question text both fit; `grep -c 'operator_delegate'` in the block → `1`; a copy of the populated fixture after one open gains exactly the declared set with rows `8/48/31/16` unchanged, `quick_check ok`, `foreign_key_check` empty; an injected failure before the commit leaves `7` tables; a half-register fixture refused with the named sentence; `drop run` under **both** pragma states; `grep -c 'executescript' orchestration/state.py` → the pre-existing count only; `cd tests && PY -m unittest test_orchestration_questions test_design_checklist test_design_asbuilt` → OK.
- **Gate:** `tester` + `itso` at one commit SHA + `product_designer`.

### I3b — "The endorsed option, and the identity a future reader will check"

- **Outcome:** the questions register can mark one option as recommended from data, and the store carries an identity a **future** read-only reader can verify without being able to write it; no reader is built this cycle.
- **Owner:** `developer` — `orchestration/backends.py`, `state.py`, the same test module, `tests/test_orchestration_phase_migration.py`; `tests/test_achat_state` joins the gate.
- **Changes:** `recommended` in the question envelope (optional, validated `< len(choices)`, at most one, never on the free-text row); masking at write extended to `answer` and `answered_by`, recorded as a retention decision naming the at-rest residue; `R-A-26`'s stamp inside `write()`'s transaction, idempotent by a presence read, distinct from `achat`'s id, with the identity-only sentence and the cross-consumer refusal asserted; the invariant test (`def :307`, `assert :309`) amended to admit exactly **one** `PRAGMA application_id` write and **no** `user_version` write or read.
- **Test steps:** an unmarked question renders zero markers; two markers refused at write; the free-text row cannot take one; a fresh temporary root measures a non-zero pair with `application_id != 0x41434854`; a second open moves neither mtime nor sha; `grep -c 'PRAGMA user_version' orchestration/state.py` → `0`; `grep -c 'PRAGMA application_id' orchestration/state.py` → `1`; `cd tests && PY -m unittest test_orchestration_questions test_orchestration_phase_migration test_orchestration_phase test_orchestration_no_stdin test_achat_state` → OK, with the invariant test observed **red before** its amendment and the refusal sentence asserted.
- **Gate:** `tester` + `itso` + `product_designer` (narrow: it defines the unmarked state and the free-text row).

### I7 — "The console, the flow and the eleven profiles enter the authority" *(second authority write)*

- **Outcome:** the ACP flow, the eleven profiles, the console and the monitoring pointer are documented where `AGENTS.md` says the run's authority must record them.
- **Owner:** `documentalist` (text), `spec_specialist` (the single physical writer, re-pin, gate pass) — same file, two roles in sequence, never concurrently. **Depends on:** `I2a` (`C2`) and the run's last landing.
- **Changes:** Part A **`## 20`** (Part A runs `## 1`…`## 19`; Part B's `## 20` is part-local, and numbering already restarts per part), carrying intake → clarification loop → phase sequence, the **eleven** profiles with the dimension each gates (`operator_delegate` among them; `-` where the gatekeeping table has no row), the console surface **citing** `R-A-24`/`R-A-25` by ID and restating no width, cadence or conformance claim, and the Part C monitoring pointer; ids from **`R-A-30`** upward; `S1-26` added (`range(1, 27)`), `R-A-10`'s check re-derived to `1..26`; the forced test edits; the `C1`/`C2` re-pin; both mirrors.
- **Cost, stated:** a second blob, a second re-pin pair, a second gate pass, an ITSO verdict **re-issued at that blob**.
- **Test steps:** `grep -c operator_delegate` → `≥1`; `grep -c 'clarification loop'` → `≥1`; the profile names as a set `==` `ls agents/*.md` (`11`); `grep -c '^## 20'` → `2` (one per part); the Part A window's claim greps (`80 columns`, `every second`, `WCAG`, a conformance word) → `0` and `grep -c 'R-A-24'` → `≥1`; `cd tests && PY -m unittest test_spec_blob_pin test_spec_truthup test_spec_authority` → OK at the new pin; the note carries the pair.
- **Gate:** spec gate + ITSO re-issue + `documentalist` + `product_designer` (narrow, on the console wording).

### I9 — "The store gets an access control" *(chartered here, run later)*

- **Outcome:** the operative store stops being readable by every local account, with a verified migration.
- **Owner:** `dba_dwh_specialist` (root, migration, reconciliation) + `itso` (write path, access control). **Depends on:** `OD-4`'s reservation being carried in the note, and its own plan revision.
- **Scope to charter:** a configurable state root (the root is hard-coded at six sites: `__main__.py:485`, `:541`, `mcp.py:157`, `:199`, `:235`, `monitor.py:112`); a verified migration (copy, verify, reconcile 15 run directories and 52 files with no `runs` row, 24 lock files); a `st_mode` gate that can actually fail under this interpreter; the residue's remediation or its explicit retention. **Cost, measured:** 149–151 MB, 81 transcript files, 24 locks.
- **Gate:** ITSO + DBA + `tester`. **Hard rule:** no listener opens before it lands (§3.1).

---

## 5. Task order, ownership, gates

| Task | Owner | Files owned exclusively | Depends on | Gates |
| --- | --- | --- | --- | --- |
| T-0 = `I0` | `spec_specialist` | none — the record is released as an annex | — | its own record |
| T-0d = "the note opens" | `documentalist` | `docs/tasks/orchestrator-gui.md` (creates it: §1 request/authority/ruling + the four OD outcomes + `### Annex A`) | T-0 | `spec_specialist` on annex fidelity; `tester` |
| T-1a = `I1a` | `spec_specialist` | the eight `spec/*.md` mirrors, `agents/spec_specialist.md` | T-0d, `N-3` | documentalist, tester |
| T-1b = `I1b` | `documentalist` | `CHANGELOG.md`, `docs/README.md`, the same note (§2–§10), `tests/test_release_docs.py`, **`docs/tasks/acpgen-v2.3.0-closure.md` §2** | T-0d | spec_specialist wording, tester |
| T-1c = `I1c` | `product_designer` | `docs/design/*` for `agent-monitoring`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py` | T-0d | documentalist, tester, an independent design session |
| T-2a = `I2a` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/acpgen_and_monitor.md`/`.fr.md` | T-0d, T-1a, T-1c, §3.3's freeze | spec gate **at the new blob**, ITSO re-issue, documentalist, **product_designer** |
| T-3a = `I3a` | `developer` + `product_designer` | `orchestration/state.py`, `views.py`, `__main__.py`, `tests/test_orchestration_questions.py`; `docs/monitoring.md` + `docs/orchestration.md` (sequenced to the `documentalist`); **`docs/design/questions-block.md`, `docs/design/component-inventory.md`, `docs/design/interaction-guidelines.md`, `tests/test_design_checklist.py`** (sequenced after T-1c) | T-2a, T-1c | tester, itso, product_designer |
| T-3b = `I3b` | `developer` | `orchestration/backends.py`, `state.py`, the same test module, `tests/test_orchestration_phase_migration.py` | T-3a | tester, itso, product_designer (narrow) |
| T-7 = `I7` | `documentalist` (text) + `spec_specialist` (write) | the authority, the two spec tests, both mirrors | T-2a, end of run | spec gate, ITSO re-issue, documentalist, product_designer (narrow) |
| T-9 = `I9` | `dba_dwh_specialist` + `itso` | its own plan, then the root and the migration | `OD-4`'s reservation | ITSO, DBA, tester |

**Sequencing rule.** Every path has exactly one writer slot, *exclusive* or *sequenced* (the later task's base must contain the earlier task's commit, proven by `git merge-base --is-ancestor`). `pyproject.toml` has **no writer** (`ARC-12`). `tests/test_design_checklist.py` and `tests/test_design_asbuilt.py` are sequenced **T-1c → T-3a**. `docs/tasks/orchestrator-gui.md` has **one** writer. `docs/tasks/acpgen-v2.3.0-closure.md` is sequenced **T-1b (§2) → T-8 (§12)** and the two sections may not share a commit; the note's `I7` row lands in its own commit touching no `spec/` path. `docs/monitoring.md` and `docs/orchestration.md` are sequenced T-3a → `documentalist`. A task that finds a path it does not own already modified stops and reports. Concurrent writers stay in separate worktrees cut by full SHA; `tester` and `itso` verify the **same** synchronized commit in independent sessions.

---

## 6. Acceptance checks

`S` = staged (runs this cycle); `W` = withheld (its subject is deferred); `N/A` = refused by rule, and the check is that the refusal holds. `cwd` is the repository root unless stated; every `unittest` row runs `cd tests && ../.venv/Scripts/python.exe -B -m unittest <module>`.

### 6.1 Staged rows

| # | Verifies | Command | Expected | | Ref |
| --- | --- | --- | --- | --- | --- |
| AC-01 | the named authority is absent; the withdrawal is recorded | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec`; `git log --oneline -1 -- spec/orchestrator_gui.spec` | `0`; `bf2a923` | S | |
| AC-02 | the banners sit on line 3 of each mirror and equal `N-3` byte for byte | `sed -s -n '3p' spec/orchestrator_gui.md spec/orchestrator_gui.fr.md`; `grep -cE '^> \*\*(Not in force\|Non en vigueur)'` per file | two lines in file order, equal to the frozen text; `1` each | S | `SS-10`, `TS-R-27`, `TS-R-28` |
| AC-03 | the mirrors state no unauthorised rule, **both files** | `grep -c 'release authority of the repository\|autorité de release du dépôt'` and `grep -c 'WCAG 2.2 AA'` per mirror | `0` on all four greps (6 claim lines today: EN `:16`, `:41`; FR `:16`, `:27`, `:49`, `:54`); the refused-surface claims stay `≥1` | S | `PD-R-32`, `TS-R-31` |
| AC-04 | no live mirror, profile or index cites the withdrawn path | `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' \| grep -vc '^HEAD:spec/orchestrator_gui'` | `0` at the `I1a` landing; **`4` at `ac15120`**, the four files named | S | `TS-R-15` |
| AC-05 | the changelog is annotated, not deleted, and no occurrence line is lost | `git rev-parse <I1b>^`; the presence invariant over the parent's occurrence lines; `grep -cE '^> \*\*Not in force'`; `grep -cE '^  \*\*(Not in force\|Citation corrected):'`; `grep -c '^## '`; `grep -c 'orchestrator_gui\.spec'`; `sed -n '9p;11p'` | no `MISSING`; `1`; **`5`** (`3`+`2`) at `242`/`255`/`318`/`588`/`598` (corrected at measurement: the positions were written from the pre-landing draft and have never matched the committed note); `1`; `parent + 6`; notice then `### Added` | S | `TS-R-29`, `TS-R-30`, `DOC-R-02`, `DOC-R-03` |
| AC-06 | the note has one writer, ten sections, one verbatim annex, both tables, and is disjoint from `spec/` | `grep -c '^## ' docs/tasks/orchestrator-gui.md`; `grep -c '^### Annex A'`; both table headers present; every commit touching the note: `git show --name-only` carries no `spec/` path, with `≥1` commit examined | `10`; `1`; `2`; `0` (control: the cut note → **2** of 5) | S | `DOC-31`, `DOC-R-09`, `TS-R-35` |
| AC-07 | the pin pair, before and after **each** `spec/` write | `git rev-parse HEAD`; `git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | one four-line pair per write — **three** this cycle (`I2a`, `I7` and the correction write, corrected at measurement: the correction pair is a pair, not an exception); previous `ce646b64…`/3298 (`7ff8e79`), two back `5364a72a…`/3251 (`1aaa4e2`); a fourth only if `I2b` or another correction is authorised | S | `DOC-25` |
| AC-08 | the pin test reddens then greens, both SHAs named | `cd tests && PY -m unittest test_spec_blob_pin` at `C1` and `C2` | red at `C1` by design, OK at `C2`; both SHAs recorded before the landing | S | `SS-13` |
| AC-09 | `--no-stdin` has its home, under a lawful title, in a lawful region | `grep -c no-stdin spec/acpgen_and_monitor.spec`; `grep -c '^### 11\.5 '`; `grep -c '^### 11\.'`; the `### 11.3`→`## 12.` region's four prohibitions; the nine declared locators' count | `≥1` (today `0`); `1`; `5`; `0`; `9` unchanged | S | `SS-11`, `SS-R-07` |
| AC-10 | the surface stays excluded until a run is authorised | `grep -c "no sockets, no network listener" spec/acpgen_and_monitor.spec` | `1` this cycle — the `0` term belongs to the deferred `I2b` and is stated as withheld | S | `ARC-R-05` |
| AC-11 | one socket importer, one other `sqlite3` knower, a non-vacuous scan | `git ls-files 'orchweb/*' \| wc -l`; `git status --porcelain -- orchweb/`; `git grep -ln '^import socket' -- orchweb/` | `0`; empty; nothing — the absent-package form, because the set-equality form has no left side this cycle | S | `ARC-R-04`, `DV6-07` |
| AC-12 | no route constructs the writer or consumes a token | the same absent-package form; the `orchweb/` grep is **withheld** | `0` by index and empty status; **not** a count over a missing operand (which exits `2`) | S | `ARC-R-04` |
| AC-13a | the three live scan modules stay green and redden on a plant | `cd tests && PY -m unittest test_static_scans test_achat_static_scans test_web_static_scans` | OK (`Ran 40`); a planted importer reddens the matching module | S | `DV5-12`, `TS-R-32` |
| AC-14 | nothing is packaged and the suite still imports what exists | `git diff <base>..HEAD -- pyproject.toml`; `grep -n 'UNINSTALLED_FIRST_PARTY' tests/test_suite_size.py`; `cd tests && PY -m unittest test_suite_size` | empty diff (no surface increment this cycle); `{"orchestration", "support"}` today, `orchweb` added by the surface run; OK | S | `ARC-12`, `DV6-05` |
| AC-17 | the design registry moves one surface per commit | `grep -rh '^surface:' docs/design \| sort`; the three dict sizes; `cd tests && PY -m unittest test_design_checklist test_design_asbuilt` | `5 → 6`; `5/7/3 → 6/8/4`; OK; the four literals move, `:499`'s floor stays; the `→ 7` term is stated as withheld, not as failing | S | `PD-R-49`, `ARC-R-05` |
| AC-18 | every design page's locator resolves to exactly one authority heading | `cd tests && PY -m unittest test_design_checklist.DerivationTests.test_every_artifact_carries_one_locator_resolving_to_one_heading` | `Ran 1 test`, OK | S | `TS-R-10` |
| AC-19 | the block renders inside 80 columns, ASCII, one marker, **in the module and on an artefact** | in-module `max(len(line)) <= 80` under `cd tests`; then `cd "$(mktemp -d)"`, a fixture store, `PY -m orchestration questions <RUN> > ../../build/previews/questions.txt`; `awk 'length>80'`; `LC_ALL=C grep -c '[^ -~]'`; `grep -c ' (recommended)'`; `grep -c 'operator_delegate'`; the header's length | `0`; `0`; `1`; `1`; `80`; with a 300-column option, a 300-column question text and a French label each holding the marker and the budget | S | `TS-R-20`, `TS-R-36`, `PD-R-40`, `PD-R-43`, `PD-R-44` |
| AC-20 | `drop run` takes the register with it, both pragma states, and the audit row obeys its rule | same module, `DropRunTests`; the injected-failure and half-register rows | `0` rows left, `foreign_key_check` empty with `foreign_keys` **ON and OFF**; the audit row equals its stated retention; a partial register refused with one `Error:` line; `executescript` unchanged | S | `DBA-13`, `R-A-27` |
| AC-21a | one masked form, three knowners, the exit status asserted | `grep -rn 'REDACTED = ' --include=*.py acpgen/ orchestration/ achat/`; `echo $?`; `cd tests && PY -m unittest test_orchestration_redaction.MaskedFormKnownersTest` | `3` lines; exit `0`; the plant reddens — **through the test, not the grep** (a fourth `REDACTED = ` definition fails `MaskedFormKnownersTest`, added at `5d165fc`; the grep alone stays green on an alias) | S | `IT-N25`, `TS-R-32` |
| AC-23 | the writer stamps a distinct identity once, and a second open moves no mtime | under `cd "$(mktemp -d)"`, a `PY -c` probe over a temporary root; `grep -c 'PRAGMA application_id' orchestration/state.py`; `grep -c 'PRAGMA user_version' orchestration/state.py` | non-zero pair, `application_id != 0x41434854`; `mtime_2 == mtime_1` with equal sha; `3` (docstring, presence read, write — corrected at measurement, the `1` was written before the presence read); `0` | S | `DBA-03`, `DBA-09`, `TS-R-37` |
| AC-28 | the guard suite is green at the base and at each landing, **parametrically** | `cd tests && PY -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | base `ac15120`: `Ran 165`, OK, `28/12/31/23/20/51`; `I1b`'s landing: `Ran 166`, `…/21/51`; each later landing records its own shape | S | `TS-R-26` |
| AC-29 | the mode state is red, and no `st_mode` gate may be pinned | `ls -ld .acp-orchestrator`; `stat -c '%a' .acp-orchestrator/state.sqlite3`; the `os.chmod` probe | `777`/`777`; `0o777` after `chmod` — a permanent red whose cause is measured; the ephemeral-port limb is withheld with `I2b` | S | `DBA-10` |
| AC-30 | the end-of-run documentation landed as a second blob under Part A `## 20` | `git log --oneline <I2a>..<I7>`; `grep -c '^## 20'`; `grep -c operator_delegate`; `grep -c 'clarification loop'`; the profile set; the Part A window's claim greps | two commits each moving the pin; `2`; `≥1`; `0` (the correction write replaced the self-referential check, so the phrase is the one thing the clause refuses; `test_spec_truthup` asserts its absence and the stage order instead — corrected at measurement); set-equal (`11`); `0` width/cadence/conformance claims and `≥1` citation of `R-A-24` | S | `SS-23`, `SS-R-14`, `PD-R-51` |
| AC-32 | no container is published | `git ls-files \| grep -ci docker` | `0` | N/A | |
| AC-33b | the blocked set is unchanged and cannot be softened | `sed -n '86p;87p;89p;90p;126p' docs/design/wcag-2-2-aa-checklist.md`; `cd tests && PY -m unittest test_design_checklist`; a planted conformance word | each cell exactly `blocked (BLK-WEB-RENDER)`; OK; the plant reddens | S | `TS-R-18`, `TS-R-33`, `IT-N26` |
| AC-34 | the advisory table is evidenced, and an unreturned identifier is struck in writing | the note's advisory table: feed, URL, UTC stamp, returning record per id | `CVE-2026-145817` cited; `CVE-2026-119371` cited (6.8, `0.00285`); `CVE-2026-19553` cited (7.6 HIGH, `0` `ssl` imports); `CVE-2026-12890` **struck** with its zero-result query and stamp; the KEV/GHSA/PSF refusal recorded | S | `IT-N22`, `IT-R-09`, `IT-R-10` |
| AC-39 | the seven ids are registered and re-derived | `cd tests && PY -m unittest test_spec_truthup`; `grep -c '^### 11\.'`; `grep -cE '^- \*\*13\.[0-9]'` | OK with the seven ids in the tuple and `AMENDED_BLOCKS` declaring `7`; `5`; `6` | S | `SS-R-05`, `SS-R-06` |
| AC-40a | the at-rest residue is **recorded**, never pinned | the note's retention table: `grep -rho 'password=hunter2' .acp-orchestrator/transcripts \| wc -l`; `find … -name '*.jsonl' \| wc -l`; the masker-fixed-point count | `125` lines / `12` files / `432` occurrences and `81` files at the recorded instant (`2026-12-07T11:40Z`, base `ac15120`), with the read path's re-mask named as the interim control | S | `DBA-12`, `TS-R-34`, `IT-R-05` |
| AC-40b | the disclosure is **runnable** | the same probe over the live store, and `redact_text` on a sampled line | an integer recorded; a non-vacuity floor `≥ 1` file; `redact_text` changes the sampled line | S | `TS-R-34` |
| AC-46 | a shaped secret is masked **at write** and on the console path | after one `record_questions` on a fresh temporary root: the stored `text` equals `orchestration.transcripts.redact(<seed>)` (imported, never a duplicated literal); `grep -c hunter2` over a raw byte read of the new `state.sqlite3`; the printed block; a prose control | `0`; `password=***REDACTED***` present and `grep -c hunter2` → `0`; the prose control renders unchanged; reddens when the masking call is removed | S | `IT-R-01`, `IT-R-02`, `IT-N25` |
| AC-47 | `CVE-2026-119371` is disclosed, not mitigated | the note's advisory row; `git grep -c 'mode=ro' -- 'orchweb/*.py'`; `echo $?` | the row carries feed, URL, stamp and scope, states `R-A-22` is pinned **without an implementation** and claims no mitigation; `0` occurrences and the command's exit status asserted | S | `IT-R-08`, `IT-N20` |
| AC-48 | an absent subject is never measured by counting nothing | the checks of `AC-11`, `AC-12`, `AC-47`, and every count row over a grep | each uses an index form (`git ls-files`), a `unittest` module that errors, or a set equality against a non-empty set; every count over a grep asserts its exit status | S | `ARC-R-04` |
| AC-49 | the reservation's hard gate holds | `git ls-files 'orchweb/*' \| wc -l`; `git status --porcelain -- orchweb/`; `git grep -ln '^import socket' -- 'acpgen/*.py' 'orchestration/*.py' 'achat/*.py'`; the note's reservation row | `0`; empty; `acpgen/gui.py` alone; one row with owner, reopen condition and the gate, in `docs/tasks/acpgen-v2.3.0-closure.md` §2 | S | `TL8-R-14`, `IT-R-11`, `DOC-R-06` |
| AC-50 | the deferred decisions do not decay | `grep -c 'AD-01' docs/tasks/orchestrator-gui.md`; `grep -c 'AD-02'` | `≥1` each, with the inheritance sentence ("inherits it as written") and the reopen condition | S | `ARC-R-01` |
| AC-52 | the block has its own design record | `grep -c '^surface:' docs/design/questions-block.md`; its locator; `COMPONENT_NAMES`; `grep -c '^\| ' docs/design/component-inventory.md` | `0`; exactly one authority heading; `19` = the inventory's row count; the three rows' state cells all in words | S | `PD-R-41`, `PD-R-42`, `PD-R-24` |

### 6.2 Withheld rows — deferred with their analysis intact

`AC-13b`, `AC-15`, `AC-16`, `AC-21b`, `AC-22`, `AC-24`, `AC-31`, `AC-33a`, `AC-33c`, `AC-35`, `AC-36`, `AC-37`, `AC-41`, `AC-42`, `AC-43`, `AC-44`, `AC-45`. Each keeps its ID, the requirement it enforces, its owning increment (`I2b`, `I4`, `I5`, `I8`), the base measurement that reds it, and the commit that reinstates it; command and expected value **do not change** while withheld, and the `W` marker is removed only by a commit that records the reinstatement measurement. `AC-22` and `AC-42` join this set this cycle (§0 rows 12 and 29); `AC-33b` leaves it, because both its halves run today. **A withheld row may never stand in for an obligation a staged increment lands** — for those, a row exists in §6.1 that is red at the base and green at the landing.

---

## 7. Role contributions — what each role gave, and where it stands

### 7.1 Plan step (nine sessions, three waves — reused, not repeated)

| Role | Contribution | Status |
| --- | --- | --- |
| `team_lead` | Coordinated the assignment; no delegation tool in its runtime; supplied the per-role briefs; consolidated the OD classification | Delivered; **nested delegation unavailable** — the primary thread dispatched |
| `spec_specialist` | Gate record at `2df8299c…`/3304: pass for the truth increments, withheld for every write; `### 11.5` placement; the two-blob order | Delivered; gate withheld for every write |
| `analyst` | French mirror is a superset; the `/docs/<spec_name>.spec` claim is unsatisfiable; `--phase` ships; 41 `R-OG` ids resolve to nothing | Delivered |
| `architect` | Local process, not container; the `achat` reader refuses this store; `recover=False`; no lawful transport for an answer route | Delivered; rulings final under rule 1 |
| `dba_dwh_specialist` | The register's key and constraints; the explicit delete; the reader's fingerprint; **pipeline impact nil** | Delivered |
| `itso` | Verdict at the blob; `IT-N7`–`IT-N13`; the disclosure of 8 request texts; the answer route withheld | Delivered; no listener admitted |
| `developer` | Feasibility, ownership, sequencing; I6 not implementable; the I3 split; `orchweb/`'s file set | Delivered; two claims corrected by measurement |
| `tester` | PLAN-ACCEPT for the staging set on condition; the red/green pairing rule; the working-directory rule | Delivered; no verification claim — no commit exists |
| `documentalist` | The ten-section note; the changelog annotation; the mirror repair; `I7`'s placement and cost | Delivered |
| `product_designer` | Design impact material; the block's format and overflow; `(recommended)` has no producer | Delivered; design gate passed for `I1c` only |

### 7.2 Review v5 → v6 (eight sessions) and v6 → v7 (ten sessions, two follow-ups)

Both are recorded in the [review record](orchestrator-gui-reentry-review.md) §8 and §9 and are **not** repeated here. Their dispositions stand, with three corrections this step found in them: contributions `:581` and review §5 recorded `I5`/`I7` and `I2a`/`I2b` as no-impact where the plan and the designer make them narrow or material (`PD-R-35`…`PD-R-37`), and the v5 → v6 arithmetic is the record's §9.6 version (20 closed, 1 with a residue, 4 re-opened, 1 uncertifiable).

### 7.3 Review v7 → v8 (seven sessions, two waves — [review record](orchestrator-gui-reentry-review.md) §10)

| Role | Contribution to **this** revision | Status |
| --- | --- | --- |
| `team_lead` | Verdict **REVISE ONCE, then approve**; `TL8-R-01`…`-04` the four dispositions lawful; `TL8-R-05`/`-06` the clause-carrier and evidence rules; `TL8-R-07` the reservation's missing carrier; `TL8-R-08` `SE-1`'s obligation passes, it is not extinguished; `TL8-R-09` the withheld-row census; `TL8-R-10` the base and the `+26`; `TL8-R-11` the SIGTERM transfer; `TL8-R-12` the `I2a` design-gate contradiction; `TL8-R-14` the `I9` charter; `TL8-N-01`…`-06` errata | Delivered; **no delegation tool (fourth session)**; three gate re-issues required before approval |
| `product_designer` | **Scope-match: MATCHES SCOPE**, and three of its own recorded claims corrected (`PD-R-35`…`-37`); `PD-R-38` material increments with no gate slot; `PD-R-40` `I2a` pins no block; `PD-R-41` `I3a` owns no design path; `PD-R-42` the locator; `PD-R-43` ASCII vs French input (8 of 8 request texts carry non-ASCII); `PD-R-44` the prefix; `PD-R-45` the missing next step; `PD-R-46` the free-text row; `PD-R-47` the name collision; `PD-R-48` `I1c`'s stale strings; `PD-R-49` `AC-17`'s deferred term; `PD-R-50` the untracked artefact; `PD-R-51` `I7`'s unasserted gate; `PD-R-52` no frozen text | Delivered; design gate **passed for `I1c`**, **withheld for `I2a`/`I3a`/`I3b`** pending the frozen texts of §3.3, narrow for `I7` |
| `spec_specialist` | `SS-R-05`/`-06` the seven-id mint and the seven forced edits; `SS-R-07` the region's prohibitions; `SS-R-08` `SE-1`'s sentence names limb (a) only; `SS-R-09` the refusal sentence is wrong; `SS-R-10` the id space; `SS-R-11` the `SS-R-04` row; `SS-R-12` eight prefixes; `SS-R-13` `I3b`'s outcome; `SS-R-14` Part A `## 20`; `SS-R-15` contributions B.3 not reusable | Delivered; gate **admits seven increments, conditionally admits `I2a`, withholds the surface** |
| `itso` | `IT-R-01`/`-02` `R-A-23` loses its row, and rendered masking is not at-rest masking → `AC-46`; `IT-R-03` `IT-C8` re-worded by its owner; `IT-R-04` `IT-C5` split; `IT-R-05` `AC-40` pinned live state; `IT-R-06` `SE-1` needs no re-issue and `I8` is not owed; `IT-R-07` what a later run owes; `IT-R-08` `AC-47`; `IT-R-09` `CVE-2026-12890` not wholly unresolvable; `IT-R-10` the consultation gap; `IT-R-11` the OD-4 gate; `IT-R-12` the blob-void rule | Delivered; **ADMITTED WITH CONDITIONS** for the eight, listeners withheld, `I8` not owed |
| `tester` | **PLAN-ACCEPT re-confirmed** on the eight; `TS-R-26` `AC-28` cannot stay `165`; `TS-R-27` `sed` reads one file; `TS-R-28` the template's ordering; `TS-R-29` `16` needs one path per marker; `TS-R-31` `AC-03`'s census; `TS-R-32` `AC-13`/`AC-21`; `TS-R-33` `AC-33b` is staged; `TS-R-34` `AC-40` pins live state; `TS-R-35` two tables with no owner and a wrong cross-reference; `TS-R-36`/`-37` working directories; `TS-R-38` two rows not re-measured, and why | Delivered; **PLAN-REJECT for `AC-28`, `AC-40` and the note's contract as written**, accepted on the replacements |
| `documentalist` | `DOC-R-01` the notice's line; `DOC-R-02`/`-03` the anchors and the count; `DOC-R-04` the markers unchanged; `DOC-R-05` deferral ≠ refusal; `DOC-R-06`/`-07`/`-08` the carrier and its closed sections; `DOC-R-09` `AC-06`'s floor and control; `DOC-R-10` the `I7` row's own commit; `DOC-R-11` five strings in the fourth subsection; `DOC-R-12` the notice's only reader; plus the verbatim `W-1`…`W-6` | Delivered; gate **conditionally re-issued** — `I1a` passes on this text, `I1b` and the reservation row stay withheld until the listed rows close |
| `architect` | `ARC-R-01` `AD-01`'s lifetime; `ARC-R-02` **the read contract may not be pinned whole** (six clauses lawful, `R-A-22` is not); `ARC-R-03` the route table's status and its two predecessor documents; `ARC-R-04` the absent-subject rule; `ARC-R-05` deferred terms; `ARC-R-06` `R-A-26` identity-only; `ARC-R-07` `SE-1` dormant; `ARC-R-08` the `ImportFrom` erratum | Delivered; rulings final under rule 1 and applied in §3.1/§3.3 |

**Availability.** No required role was unavailable. Two gaps are recorded and named by `AGENTS.md`: the `team_lead`'s runtime exposes no delegation tool (fourth session), and the ITSO's dependency consultation could not reach **CISA KEV**, the **GitHub advisory API** or the PSF page (all refused automated access), so no KEV membership is claimed or denied. Independence: seven separate sessions this step, each briefed with its role ID, profile path and `AGENTS.md`, none sharing a context with another or with the earlier thirty.

### 7.4 Per-increment design impact — with the reason for each "no impact"

| Increment | Impact | Reason (or the material ground) |
| --- | --- | --- |
| `I0` | none | A gate record in a task note: no surface, no design artefact, no user-visible string. |
| `I1a` | none | Documentation truth: banners, derivation lines, citation repair. No UI bytes and no design page; the one user-facing consequence is that a page stops claiming a conformance it never measured, and the banner's position and wording are the registered template. |
| `I1b` | none | Changelog annotations, one index subsection, one note: no rendered interface and no design artefact. |
| `I1c` | **material** | Registers the shipped `agent-monitoring` surface — the ground is that it owes `agents/product_designer.md` §4's artefacts (wireframe, inventory rows, checklist mapping) for a **shipped** surface, not merely that "the registry moves"; every blocked row uses the registered code, and the surface page carries its own SC table because the checklist header has no surface column. |
| `I2a` | **material** | It pins the presentation rules themselves — the block's header width, line classes, prefix, budget, truncation order and ASCII rule, and the literal ` (recommended)` — so its gate is owed, and a gate cannot compare bytes to a wording that does not exist: hence §3.3. |
| `I3a` | **material** | Creates the terminal block a human reads when a run blocks, and registers `recommended-marker`, `option-row`, `question-block` in the same commit — the defect `I1c` exists to repair must not recur one increment later. |
| `I3b` | **material** | Produces the marker and therefore defines the unmarked state and the free-text row's immunity. |
| `I7` | narrow | Documents the console in the authority: a wording review only, so that no width, cadence or conformance claim enters the spec unmeasured and the presentation clauses are cited by ID. |
| `I2b` | **material** (deferred) | Rewrites what a page may render (`V9`–`V15`) and re-issues the accepted risk the rendering surface reopens. Its gate is owed **before that run**, not before this one. |
| `I4` | **material** (deferred) | The page: five documents, layout, states, masked rendering, `Status as of` plus reload link, the answer sentence, the profile list, the stop path, the registry `6 → 7`/`7 → 8`. |
| `I5` | narrow (deferred) | A machine interface, but the payload is the only machine carrier of the endorsement and the lifecycle. |
| `I8` | narrow (deferred) | Re-issues the accepted risk's rendering bounds; the design role co-signs the bounds, not a surface. |
| `I9` | narrow (chartered) | Its only interface is an operator-visible error and an access mode; the design dimension is the failure message and nothing else. |

Count corrected: **6 material, 3 narrow, 3 none** over twelve increments (the v7 record said six of eleven and omitted `I8`).

### 7.5 The three ID spaces

Each finding ID belongs to exactly one document, and a citation names its document inline. `DOC-13 (achat-web-cli-contributions)` is a different rule from `DOC-13` here. This step's rows are `TL8-*`, `PD-R-35`…`-52`, `SS-R-04`…`-15`, `IT-R-01`…`-12`, `TS-R-26`…`-38`, `DOC-R-01`…`-12`, `ARC-R-01`…`-08`; nothing is re-minted, and every ID cited in this plan has a row in the review record §10.

---

## 8. Gaps, corrections, and what this plan does not claim

### 8.1 Gaps no increment closes

| Gap | Impact |
| --- | --- |
| **The at-rest transcript residue** (125 lines, 12 files, 432 occurrences; `DBA-12` counts 1 039 records outside the masker's fixed point across 48 files) | Nothing **served** leaks, but nothing **written** is fixed either: it is `I9`'s scope and `OD-4`'s reservation, not this cycle's. |
| The store is `0777` on a 9p mount and `os.chmod` is inert | The exposure exists **without** a listener; the hard gate keeps it that way (§3.2). |
| The store is git-ignored, mutable, 149–151 MB, with 15 run directories and 52 files holding no `runs` row and 24 ownerless locks | A relocation is `I9`; no figure from it may be pinned as evidence. |
| `CVE-2026-19553` (CPython `ssl`, 7.6 HIGH, installed `3.14.7`) and `CVE-2026-119371` (SQLite `3.50.4` < `3.54.0`, 6.8) are both in range | Neither is called closed on unreachability alone: `0` `ssl` imports measured, `0` `WITH RECURSIVE` call sites; `AC-47` discloses rather than mitigates. The remediation boundary (`3.14.8`+, SQLite `3.54.0`) is recorded for the operator. |
| `CVE-2026-145817` (setuptools ≤ `84.2.1`, no fix) in range, unexploitable here (`0` non-ASCII tracked paths) | Cited with its feed, URL and stamp; not closed. |
| `CVE-2026-12890` returns **no record** at NVD and OSV, but a third-party advisory names the identifier | **Struck in writing** with its query and stamp, without asserting that the identifier does not exist. |
| CISA KEV, the GitHub advisory API and the PSF page refused automated access | No KEV membership is claimed **or denied**; the release verdict is in the same state (`docs/releases/v2.3.0.md:13` reads `WITHHELD`), and this plan's admission does not convert it. |
| Real assistive-technology traversal is unavailable | `AC-33a` measures structure headlessly in a later run; traversal stays `blocked (BLK-WEB-RENDER)` and is never cited as evidence. |
| The `tester` and the `itso` have not verified one synchronized commit — none exists | No verification claim and no security verdict above the scoped one until they sign the same SHA. |
| A concurrent run holds paths and has moved the base five times | Every landing rebases, re-measures and re-states its base; no figure without its SHA (tree) or its instant (live state). |
| **A concurrent run is editing the two mirrors in this worktree at the moment this plan is committed**: `git status --porcelain` lists `spec/orchestrator_gui.md` (27 lines changed) and `spec/orchestrator_gui.fr.md` (17), carrying an `I1a`-shaped banner plus new content this plan does not specify (an `OLLAMA_CONTEXT_LENGTH` paragraph, a `--phase` block) | `I1a` may already be landing elsewhere: the increment's owner must reconcile before writing, the two files are **not** staged by this step, and no acceptance row of §6.1 may be measured against a dirty tree. The authority blob is unaffected — `spec/acpgen_and_monitor.spec` is clean |
| `AC-29`'s `chmod` probe and `AC-25`/`AC-26`'s refusals are state-changing | The tester did not re-run them in a read-only session (`TS-R-38`); they are re-measured at the landing SHA inside an approved test environment. |

### 8.2 Corrections this revision applies — including to the reviewers

| Claim | Correction |
| --- | --- |
| v7: eight clauses, `R-A-20`…`R-A-27` | **Seven**; `R-A-22` has no carrier this cycle and lands with the reader |
| v7: `R-A-24` pins the marker literal only, and the clause texts are "frozen" while no text exists | `R-A-24` carries the block's whole form, and the seven texts are written out in §3.3 |
| v7: `AC-28` expects `165` at the landing | Parametric: `165` at the base, `166` at `I1b`'s landing |
| v7: `AC-05` expects `10 → 16` | `parent + 6`, and `16` only because the templates name the path once each |
| v7: the notice lands on "line 8" | Line **9**; line 8 is blank |
| v7: `AC-02` reads two files with one `sed` | `sed -s`, or one invocation per file |
| v7: `AC-12`, `AC-16`, `AC-21`'s second half are runnable | A count over an absent operand exits `2` and reads as `0`; split `a`/`b` and assert exit status |
| v7: `AC-33b` may be blocked | Both halves run today; it is staged, with a planted red |
| v7: `AC-40` asserts live literals | A record row plus a runnable row with a floor; the literals move to the note |
| v7: `AC-17` expects the `→ 7` term | Frozen at `→ 6`; the later term is withheld |
| v7: the note's ten sections suffice | They gain the advisory and retention tables, and the cross-reference to "§7.1" becomes contributions **B.8** |
| v7: `AC-06` counts sections | Plus a floor of one examined commit, and the control value `2`, not `5` |
| v7: `absolute_modules` is blind to `ImportFrom` | It parses `ImportFrom`; it is blind to knowledge acquired through an imported symbol |
| v7: "the nine declared security prefixes" | Eight for the authority |
| `product_designer` (v7 record): `I5` and `I7` have no design impact; `I2a`/`I2b` had none | `I5`/`I7`/`I8` are **narrow**; `I2a`/`I2b` are **material**; the recorded cells were wrong and are corrected in place |
| `product_designer` (v7 record): "the 575-column probe" | Measured `506` for the longest OD line, `522` for the choices line, `281` for the longest single option — the conclusion stands |
| `team_lead` (v7 record): `modules_importing` "returns `[]`" | It returns `set()`; the vacuity risk is real, the mechanism is empty-set-equals-empty-set |
| `team_lead` (v7 record): "three call sites need `store.directory`" | Four, and only the transcript renderers need it |
| `itso` (v7 record): `IT-N19`'s nine names; and `IT-C8` as written | Superseded by `AD-01`; and `IT-C8` binds a listener's start gate, never the existing writer's writes |
| `developer` (v7 record): `attempt` in the surface; `pyproject.toml` load-bearing | Both overridden by rule 1 (`AD-01`, `ARC-12`) and recorded as such |
| v4/v5 errata: `tests/test_spec_blob_pin.py:112` | `:131` (`:112` is `ACHAT_WEB_LINE_COUNT`) |

### 8.3 What this plan does not claim

It does not claim the request is implementable as written, and it does not claim a container result, a test count for unwritten code, a scan result, an accessibility conformance, or any security verdict above the scoped admission the ITSO re-issued at `2df8299c…`/3304. It does not resurrect the withdrawn component spec, and it does not carry an earlier finding forward where measurement contradicted it.

**It is approvable as a staging plan of eight increments** (`I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7`), of which **`I2a` is the price of approval** — ordered by rule, two commits, gate and verdict re-issued at the new blob — **once the three gate re-issues of §8.4 land**. Five increments and one route are deferred, not refused; `OD-4` is a reservation with its own increment; `OD-3`'s deletion stays the operator's.

### 8.4 Governance status of this phase

Plan step — nine independent consultations in three waves · review v5 → v6 — eight in two waves · review v6 → v7 — ten in two waves plus two follow-ups · **review v7 → v8 — seven in two waves** · no required role unavailable; nested delegation unavailable to the Project Lead and recorded, so its briefs and rulings were dispatched from the primary thread · consultation-source gap recorded (CISA KEV, GitHub advisories, PSF) · spec gate re-issued at the current blob, admitting seven increments, conditionally admitting `I2a`, withholding the surface · ITSO verdict re-issued at the current blob, **eight admitted with conditions**, listeners withheld, `I8` not owed · design gate **passed for `I1c`**, withheld for `I2a`/`I3a`/`I3b` on §3.3's texts, narrow for `I7` · tester: **PLAN-ACCEPT re-confirmed** for the eight on the re-cut rows · **three gate re-issues are owed before approval**: the `product_designer` on the frozen texts of `I2a`/`I3a`/`I3b`, the `documentalist` on `I1a`/`I1b` and the reservation row, the `tester` on §6.1 as re-cut · implementation authorisation **not** granted · files written by this step: this plan, the review record and one changelog bullet, and nothing else.

### 8.5 What the operator must decide or authorise (French)

Aucune décision n'est reposée : les quatre questions de la v7 sont traitées au §3.2 et **aucune ne vous revient à l'identique**. Ce que ce cycle attend de vous est une **approbation**, pas un arbitrage.

1. **Approuver le plan de mise en scène des huit incréments** (§2.1), sachant que la surface web n'est pas livrée : elle est **reportée**, faute d'autorisation explicite, et le restera tant que vous ne l'ouvrez pas.
2. **`OD-1` reste ouvert** : si vous voulez la surface web locale, il faut le dire explicitement — une seule écriture d'autorité, puis `I2b`, `I4`, `I5`. Ni le silence ni le « à votre jugement » ne l'ouvrent, et ce plan ne l'a pas ouvert.
3. **`OD-3` reste ouvert** pour la seule **suppression** des deux miroirs ; leur réparation est faite dans tous les cas.
4. **`OD-4` est une réserve, pas une acceptation** : `.acp-orchestrator` est en `0777` et 125 lignes de transcripts portent un secret en clair ; l'acceptation nominative est à vous, et l'incrément `I9` est déjà encadré (propriétaire, condition de réouverture, interdiction d'écoute avant).
5. **Deux coûts visibles à accepter** : le bloc de questions est en **ASCII** (les accents français sortent en `?`, contrainte de la Part A) ; et `I2a` comme `I7` déplacent le pin de l'autorité, chacun avec sa re-validation de gate et son verdict ITSO.
