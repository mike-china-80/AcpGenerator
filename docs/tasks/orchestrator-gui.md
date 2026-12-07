# Orchestrator GUI re-entry — task note

This note records the documentation half of the orchestrator GUI re-entry
landing: what a reader can see, how to try it, what was deferred and refused,
what the record now says, and what the evidence does and does not support. It is
a note, not a second specification: every rule it repeats is cited from the
authority by part and heading, or from the approved plan by section, and nothing
here adds one.
Single writer: the `documentalist`. Repository-relative links only; every example
in it is synthetic.

## 1. Request, authority and ruling

The request is [the French request document](../../spec/orchestrator_gui.fr.md).
The file it names as its authority, `spec/orchestrator_gui.spec`, is **absent**:
it was withdrawn at `bf2a923`, and `git ls-tree --name-only HEAD spec/ | grep -c
orchestrator_gui.spec` reads `0`. Nothing in this landing re-creates it.

The governing text is [the release authority](../../old_spec/acpgen_and_monitor.spec)
at the blob this work starts from: sha256
`2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, `3304` lines,
byte-identical since `95e5796`. The specification gate record taken at that blob
is **Annex A**. It is cited here by **part and heading** — Part A `### 11.2` (the
run entry phase), Part A `### 11.5` (the console's questions, mask and identity),
Part A `## 20` (the ACP flow, the profiles and the console) and the Part C
monitoring pointer — never by line, because a line number is not a stable
citation across a blob.

The approved plan is
[the re-entry plan](../plans/orchestrator-gui-reentry-plan.md), **revision v8**;
its consultations and its review record are
[the contributions file](../plans/orchestrator-gui-reentry-contributions.md) and
[the review file](../plans/orchestrator-gui-reentry-review.md).

The ruling of that plan is: **eight staged increments** — `I0` (the gate pass at
the blob we have), `I1a` (the mirrors stop claiming authority), `I1b` (the record
tells one story, this note among its carriers), `I1c` (the shipped surface stops
being invisible), `I2a` (what already ships gains its normative home), `I3a` (the
questions a run is blocked on become data), `I3b` (the endorsed option and the
identity a future reader will check), `I7` (the console, the flow and the eleven
profiles enter the authority); **five deferred items and one route** — `I2b`,
`I4`, `I5`, `I8` and the hub answer route, each deferred, not refused (section 7);
and **the console's approval path** — the served surface's own approval is `OD-1`,
it was not given, and this landing therefore ships no rendering surface and no
listener.

## 2. User-visible changes

- **The console's no-stdin rule has a normative home.** The rule that
  `orchestration start` does not read standard input, and that a step ending with
  open operator decisions prints the operator-decisions sentence and exits `1`
  exactly as on a non-TTY, shipped before this landing and had no clause a reader
  could find. It is now `R-A-20`, in Part A `### 11.5`. The shipped behaviour does
  not change; its home does.
- **A run's open operator decisions are printed by one verb.** The questions
  register stores a question with its numbered options, its endorsed option and
  its lifecycle, and `python -m orchestration questions RUN_ID` prints them. The
  block is the form `R-A-24` fixes: it stays inside 80 columns, it is plain ASCII
  with `?` in place of a non-ASCII character, and the endorsed option carries the
  literal ASCII ` (recommended)`. When the producer set no endorsement, `R-A-25`
  prints no marker and no substitute for one. A run with nothing open prints
  `No open questions for RUN.` and exits `0`.
- **The identity stamp.** The writer stamps `PRAGMA application_id` inside
  `write()`'s transaction, idempotent by a presence read, with a value distinct
  from the `achat` component's id, so a second consumer's reader refuses the
  store (`R-A-26`). A second open moves neither the file's mtime nor its sha256.
- **The mirrors no longer claim authority.** Each of `spec/orchestrator_gui.md`
  and `spec/orchestrator_gui.fr.md` opens with the frozen banner `N-3`, and no
  live page cites the withdrawn path or states a rule the authority never
  stated.

## 3. How to try it

From the repository root, with a run that exists in the local store:

```
python -m orchestration questions RUN_ID
```

The block it prints — synthetic run, synthetic questions, no line above 80
columns. The header fills the width, each option row is two spaces and an
ordinal, and the closing lines are the form's own sentence naming the
`operator_delegate`, wrapped to the same width:

```
Open operator questions---------------------------------------------------------
Q1/2 Which delivery mode should the next phase run in?
  1) dev - land the increment and keep the version
  2) cut - close the version document and defer this increment (recommended)
  3) decide later - leave the question open
Q2/2 Ou ranger le rapport de passation ? (accents print as ?)
  1) docs/tasks/ - the note beside the plan (recommended)
  2) nowhere - no carrier for the report
Answer through the operator_delegate in the primary thread; nothing is answered
from this command.
```

The tests of the register, the block and the stamp:

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest test_orchestration_questions
```

Measured while this note was written: a run with nothing open prints the one-line
`No open questions for RUN.`, prints no header, and exits `0`; an identifier the
store does not know is refused with one `Error: Unknown run <id>.` line and exits
`1`, never a silent empty block. A run with two open questions prints two
`Q1/2`-shaped lines in the order the register holds them, and at most one
` (recommended)` per question.

## 4. The mirrors' disposition and the dead links

- **Four dead citations were repointed**, and none of them was deleted:
  `agents/spec_specialist.md` (twice — its two citations of the withdrawn
  component spec), `spec/achat-web-cli.md` and `spec/achat-web-cli.fr.md`. Each
  now cites the authority by heading, and the check that measures the sweep is
  `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' | grep -vc
  '^HEAD:spec/orchestrator_gui'`, which reads `0` at this landing and read `4`
  before it.
- **The banner.** Line 3 of each mirror is `N-3`, one line, in the file's own
  language, and it is the template of
  [the documentation conventions](../README.md), not a per-page wording.
- **Two French-only claims were refused, each with its clause and its owner**
  (see the plan's section 2.5). A decision and question log written to
  `/docs/<spec_name>.spec` is refused: there is one release authority, named once
  by `AUTHORITY_SPEC_PATH`, the gate reads `spec/`, and a pushed `.spec` is
  irrevocable and unmaskable — owner `spec_specialist` with the `itso`, reopened
  only by an amendment that moves `AUTHORITY_SPEC_PATH`. The `**Olloma**` line
  (docker traffic monitoring and inspect) is refused: the authority spends a
  single state-changing action and awards no second one — owner `itso`, reopened
  only by a clause awarding one. Neither claim was silently dropped; each mirror
  keeps the line with its refusal beside it.
- **Reconciliation note, recorded rather than absorbed.** A concurrent run was
  editing the same two mirrors in this worktree while the plan was approved, and
  its in-flight edit carried an `OLLAMA_CONTEXT_LENGTH` paragraph that **neither
  this request nor the approved plan contains**. It was withdrawn at `I1a`. It is
  recorded here, and not only in the increment's log, because it is exactly the
  landing hazard the plan's section 8.1 names: a dirty tree is not an
  authorisation, and no acceptance row may be measured against edits no approved
  text specifies.

## 5. Changelog annotations, quoted before and after

The notice `N-1`, which is the first non-blank line of the `## [Unreleased]`
body, above the first category heading:

> **Not in force:** the component specification `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; the bullets below are retained as the record of what was decided then, and none of them is a current requirement.

The five markers, each the last line of its bullet and indented exactly two
spaces; the first form three times, the second twice:

```
  **Not in force:** `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; this bullet records what was decided then and states no current requirement.
  **Citation corrected:** the `spec/orchestrator_gui.spec` source named above was withdrawn at `bf2a923`; the current authority is `spec/acpgen_and_monitor.spec`, cited by heading.
```

`**Not in force:**` sits after the bullets whose subject is a component that does
not exist in this build; `**Citation corrected:**` sits after the two bullets
whose facts are true but whose citation named the withdrawn file. The five bullets
that already stated the withdrawal in their own words were left untouched — the
entry that recommends withdrawing the file from `spec/`, the two whose text
records the withdrawal as a past event, the `Fixed` entry that reports the four
mirrors' dead link to it, and the `Removed` entry that withdraws it. A bullet
that names the path and already says the file is not in force needs no second
annotation, and the marker is not a substitute for reading the bullet.

One bullet, before (its last two lines, in the parent of this landing):

```
  withheld and the ITSO verdict stays withheld with six findings; no
  specification, code, test or design byte was written by this step.
```

and after:

```
  withheld and the ITSO verdict stays withheld with six findings; no
  specification, code, test or design byte was written by this step.
  **Citation corrected:** the `spec/orchestrator_gui.spec` source named above was withdrawn at `bf2a923`; the current authority is `spec/acpgen_and_monitor.spec`, cited by heading.
```

No bullet was deleted, no `## ` heading was added, and the ten occurrence lines
the parent commit carried are all still present.

## 6. The re-pin record, four lines per `spec/` write, on four writes

Two writes touch `spec/` this cycle by plan, `I2a` and `I7`, each on two commits
(`C1` writes the text, `C2` re-pins), plus **two correction writes**: the first
after the independent `ITSO` review found two defects in the text `I7` had just
pinned (a check that named a phrase whose only occurrence was itself, and a mask
limb with no writer), the second after the same review refused the first one's
`R-A-21`, whose subject excluded the table `drop run` also has to clear. Each
correction has the same two-commit shape and is recorded below. The four lines below are owed **before and after
each** write, as `AGENTS.md` ("Re-pin procedure") requires: the revision, the
sha256, the line count, and whether the blob differs from the previous pin. The
`spec_specialist` is the single physical writer and fills the placeholders in a
later pass.

**Write `I2a`** — Part A `### 11.5`, the seven requirement ids. Before the write,
at `e3a06b0` on disk:

```
git rev-parse HEAD:                  e3a06b06651c37ffc707399fc42e593fc3c86c47
sha256 spec/acpgen_and_monitor.spec: 2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd
line count:                          3304
differs from the previous pin:       no — byte-identical since `95e5796`, so no gate re-run was owed at it
```

After the write, at `C1` (`24ccdaf`) and at `C2` (`bd30d7c`):

```
C1  git rev-parse HEAD:               24ccdafad78b24fad172d1b099a78dc86b30af4c
C1  sha256 spec/acpgen_and_monitor.spec: 59de1d0e703e251fdf1ff2500cb8c15b0c34bee40a9e705effc9e7daa8e7b981
C1  line count:                       3406
C1  differs from the previous pin:    yes — `2df8299c…`/3304 → `59de1d0e…`/3406 (`+102`)
C2  git rev-parse HEAD:               bd30d7c8f57d2aa46500eaf4873661846495c745 (the re-pin; the text is `C1`'s)
C2  sha256 / line count:              unchanged from `C1` — nothing under `spec/` is written by `C2`
C2  differs from the previous pin:    no — `PINNED_COMMIT` now names `24ccdaf`
```

**Write `I7`** — Part A `## 20`, the flow, the eleven profiles and the console.
Before the write, at `7ee32e2` (the code landing, which touches no `spec/` path):

```
git rev-parse HEAD:                  7ee32e212c08bc28b64ceb332f0e75f511341ba4
sha256 spec/acpgen_and_monitor.spec: 59de1d0e703e251fdf1ff2500cb8c15b0c34bee40a9e705effc9e7daa8e7b981
line count:                          3406
differs from the previous pin:       no — the pin of `C2` above still names it
```

After the write, at `C1` (`af15a06`) and at `C2` (`a06630d`):

```
C1  git rev-parse HEAD:               af15a06f7a3567a19225847a49c29d1c7ad91921
C1  sha256 spec/acpgen_and_monitor.spec: cd6c25ba361777b00b54d3391e5b9ccfd99eeca7a1954b2172a9b272e839d22f
C1  line count:                       3486
C1  differs from the previous pin:    yes — `59de1d0e…`/3406 → `cd6c25ba…`/3486 (`+80`)
C2  git rev-parse HEAD:               a06630dbb5fb38e04b9a55e0f6166632c8856b5a (the re-pin)
C2  sha256 / line count:              unchanged from `C1`
C2  differs from the previous pin:    no — `PINNED_COMMIT` now names `af15a06`
```

**Correction write** — `R-A-23` and `R-A-30` only, after the review. Before it,
at `b2220f5`:

```
git rev-parse HEAD:                  b2220f52638c2a79b04512b407bb9aab8a527caf
sha256 spec/acpgen_and_monitor.spec: cd6c25ba361777b00b54d3391e5b9ccfd99eeca7a1954b2172a9b272e839d22f
line count:                          3486
differs from the previous pin:       no — the `I7` `C2` pin still named it
```

After it, at `C1` (`7240750`) and at `C2` (`bb69a4a`):

```
C1  git rev-parse HEAD:               72407505b938bab902410d788433aaa3032c05d6
C1  sha256 spec/acpgen_and_monitor.spec: c4755aebe8f219540f866d7cd58a299843fe25607e779c830bdd5a787265eb9f
C1  line count:                       3491
C1  differs from the previous pin:    yes — `cd6c25ba…`/3486 → `c4755aeb…`/3491 (`+5`)
C2  git rev-parse HEAD:               bb69a4a (the re-pin)
C2  sha256 / line count:              unchanged from `C1`
C2  differs from the previous pin:    no — `PINNED_COMMIT` now names `7240750`
```

**Second correction write** — `R-A-21`'s predicate and Check. Before it, at
`ac197d5` on disk:

```
git rev-parse HEAD:                  ac197d5e3832c971c177a766a17e6fd665f3197a
sha256 spec/acpgen_and_monitor.spec: c4755aebe8f219540f866d7cd58a299843fe25607e779c830bdd5a787265eb9f
line count:                          3491
differs from the previous pin:       no - the first correction's pin still named it
```

After it, at `C1` (`5668747`) and at `C2` (this commit's parent chain):

```
C1  git rev-parse HEAD:               56687472359a9afd610cfbd71ae8c74ce765118e
C1  sha256 spec/acpgen_and_monitor.spec: c607f6d626e31751b60258b11e8afd70fab909a69da2b7fd12f29e9b8ec4a3d0
C1  line count:                       3498
C1  differs from the previous pin:    yes - `c4755aeb…`/3491 → `c607f6d6…`/3498 (`+7`)
C2  git rev-parse HEAD:               3357dd6 (the re-pin; the text is `C1`'s)
C2  sha256 / line count:              unchanged from `C1`
C2  differs from the previous pin:    no - `PINNED_COMMIT` now names `5668747`
```

All four writes were **red at `C1` and green at `C2`**: `test_spec_blob_pin` is the
mechanism, not an accident, and the two SHAs of each write are recorded above
before the landing. No verdict taken at an earlier blob carries over: the
specification gate and the ITSO review are re-issued at `59de1d0e…`/3406, again
at `cd6c25ba…`/3486, again at `c4755aeb…`/3491 after the correction write, and
again at `c607f6d6…`/3498 after the second correction write, and nothing may be
called delivered before both name the blob they were taken at.

## 7. The OD follow-up report

The four operator decisions, as the plan resolves them. **None of the four was
answered by the operator** — each question was answered "use your judgment", and
a judgment that spends an irreversible act or a nominative risk acceptance would
exceed what silence authorises. **No row below may be read as the operator's
answer.**

**Determine before next run**

| Decision | Resolution | Determining rule or role | Open for the next run |
| --- | --- | --- | --- |
| `OD-1` — open the local web surface in the authority | **Deferred to the status quo** (`auto`, option 2): the eight increments run, `I2b`, `I4`, `I5`, `I8` and the hub answer route wait | `agents/team_lead.md` Governance and Escalation; rule 2 | **yes** — the question is not extinguished |
| `OD-2` — accept the listening residue, and on what terms | **Withdrawn as moot**: no listener, so nothing to accept; the exposure that exists without a listener is `OD-4`'s | rule 2; the ITSO cannot accept it itself | no — it revives only with `OD-1` option 1 |
| `OD-3` — the fate of the two mirrors | **Kept and repaired** (`auto`, option 1): the repair is rule-determined, and the **deletion stays the operator's** | rule 4; `AGENTS.md` "Autonomy" | **yes** — deletion only |
| `OD-4` — the store readable by every local account | **A reservation, not an acceptance**: increment `I9`, owners `dba_dwh_specialist` and `itso`, a host-fact reopen condition, and a hard gate | rule 7(b)/8 and rule 2 | **yes** — the acceptance is the operator's to give or refuse |

The `OD-4` reservation, as carried in
[the run's closure note](acpgen-v2.3.0-closure.md) section 2: owner
`dba_dwh_specialist` (relocation, migration, reconciliation) and `itso` (write
path, access control); reopen condition is a **host fact** — a second local
account reaching the tree, a `--network host` container, a proposed listener, or a
mode a `stat` proves; **hard gate:** no listener opens until `I9` lands with a
verified migration and its own ITSO review. A count over a `grep` whose operand
is absent is not evidence of that gate holding: it exits `2`.

## 8. The `BLK-*` list

Ten distinct block codes are registered across the files under `spec/` at this
landing: six in the authority — `BLK-ODT-07`, `BLK-ORACLE-05`, `BLK-ORACLE-06`,
`BLK-POSIX-FIXTURE`, `BLK-TTY-INTERACTIVE` and `BLK-WEB-RENDER` — and four in the
`achat` web-purchase component spec: `BLK-WEB-EGRESS`, `BLK-WEB-LLM`,
`BLK-WEB-PAY` and `BLK-WEB-RENDER-ACHAT`. This note **mints no code** and asserts
no registration that does not exist. The four codes below are reported with the
state each one actually has, and that state is not the same for all four.

| Code | Registered where | How it applies to this landing |
| --- | --- | --- |
| `BLK-WEB-RENDER` | the authority; the design checklist's blocked set | **Stays open.** No rendering surface lands, so every rendered and traversal row stays `blocked (BLK-WEB-RENDER)` and no conformance claim of any kind is made. It is not closed by this landing and must not be cited as evidence. |
| `BLK-POSIX-MODE` | **no file under `spec/`**, so it is not a registered block code; the shape is carried by code comments (`acpgen/config.py`, `acpgen/log.py`, as `BLK-POSIX-MODE-01/02`) and by plan records | Not minted here. The state it describes is measured and carried instead: `.acp-orchestrator` and its `state.sqlite3` measure `777` on a 9p mount where `os.chmod(0o700)` is inert (section 10). The carrier is `OD-4`'s reservation and increment `I9`, not a block code. |
| `BLK-SIGTERM` | **no file under `spec/`**, so it is not a registered block code; the shape is carried by the re-entry plan's own record | Not minted here. The measured fact is that literal `SIGTERM` delivery is not observable on this interpreter — the child returns `15` and the handler never runs — and the clean-stop obligation is transferred in writing to the deferred `I4` run. Nothing in this landing pins the delivery. |
| `BLK-DOCKER` | **no file under `spec/`**, so it is not a registered block code; the shape is carried by the withdrawn component's plan records | Not minted here. No container is published by this landing: `git ls-files \| grep -ci docker` reads `0`. The container route is refused with its clause and its owner (the plan's section 2.3, owner `architect`), so the code blocks nothing this cycle. |

## 9. Decisions and bypassed findings

Two decision records are transcribed, both **accepted, not yet built**, and both
carried in the plan's frozen texts:

- **`AD-01`, the reader's surface.** The reader is described path-free: it names
  no route, no file and no package, so the reader's placement is a decision that
  is not a layout. Every later plan that touches the surface cites it by ID and
  states that it **inherits it as written**.
- **`AD-02`, the eight-path route set.** One enumeration of the routes, in one
  place, so that no artefact outside `spec/` opens a second one. Every later plan
  that touches the surface cites it by ID and states that it **inherits it as
  written**; the two predecessor documents (six rows and eighteen rows, including
  mutating routes this cycle refuses) are records of a withdrawn component, not
  authorities.

Each may be reopened **only by a recorded ruling of the `architect` that names
the served renderer dereferencing a withheld name** — never by a later plan's
silence, never by an operator decision that does not name them, never by the
absence of a mint. **A deferral postpones the build, not the decision:** neither
record lapses because the surface is deferred this cycle.

**Bypassed findings.** The findings that were not fixed in this landing were not
fixed by choice and not silently: the at-rest transcript residue, the store's
`777` mode on a mount where `chmod` is inert, the two dependencies in range and
the one identifier no NVD record answers are carried as the disclosed gaps their
own records name (section 10), each with an owner and a reopen condition, and the
three consultation sources that refused automated access are carried as a gap in
the consultation, not as a clean result. **No rule-8 reservation was taken this
cycle**: the only reservation this landing carries is the `OD-4` one above, and it
is a reservation of scope with an owner and a reopen condition, not a bypass of a
finding.

## 10. Verification evidence, known limitations and the ceiling on claims

Measured at this landing, each with its command and its value:

| Check | Value |
| --- | --- |
| `grep -cE '^  \*\*(Not in force\|Citation corrected):' CHANGELOG.md` | `5` |
| `grep -cE '^> \*\*Not in force' CHANGELOG.md` | `1` |
| `grep -c '^## ' CHANGELOG.md` | `1` |
| `grep -c 'orchestrator_gui\.spec' CHANGELOG.md` | `16` — the parent commit's `10`, plus `6` (the notice once, each of the five markers once) |
| occurrence lines of the parent commit still present | `10` of `10`, none missing |
| `grep -c '^### ' docs/README.md` | `4` |
| `grep -c 'tasks/orchestrator-gui.md' docs/README.md` | `2` |
| `git diff --numstat -- docs/tasks/acpgen-v2.3.0-closure.md` | `2  1` (`+2 -1`) |
| `grep -c '^## ' docs/tasks/orchestrator-gui.md` | `10` |
| `grep -c '^### Annex A' docs/tasks/orchestrator-gui.md` | `1` |
| `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_release_docs` | `Ran 21 tests`, `OK`, with the new case observed **red first** |
| `git ls-files 'orchweb/*' \| wc -l` | `0` |
| `git grep -ln '^import socket' -- 'acpgen/*.py' 'orchestration/*.py' 'achat/*.py'` | `acpgen/gui.py` alone |
| `git ls-files \| grep -ci docker` | `0` |

The code, spec and design landings, each command with its value:

| Check | Value |
| --- | --- |
| `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_orchestration_questions` | `Ran 40 tests`, `OK` (38 at the landing; the truncate floor and the sandbox clearing plant add one each) |
| `… -m unittest test_orchestration_phase_migration` | `Ran 20 tests`, `OK`, the identity-stamp case observed **red before** its amendment |
| `… -m unittest test_design_checklist test_design_asbuilt` | `Ran 74 tests`, `OK` |
| `… -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 189 tests`, `OK` - the guard set, at `bb69a4a` |
| `… -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1566 tests`, `OK` (skipped=11), 79.4 s (1562 at the landing; the review's corrections add four) |
| `grep -c no-stdin spec/acpgen_and_monitor.spec` (AC-09) | `3` |
| `grep -c '^### 11\.' spec/acpgen_and_monitor.spec` (AC-09) | `5` |
| `grep -cE '^- \*\*13\.[0-9]' spec/acpgen_and_monitor.spec` (AC-39) | `6`, unchanged: no `13.7` |
| whole-file keyword parity (AC-39) | `26 == 26` |
| `grep -c '^## 20' spec/acpgen_and_monitor.spec` (AC-30) | `2` - one per part |
| `grep -c "no sockets, no network listener" spec/acpgen_and_monitor.spec` (AC-10) | `1` - the surface stays excluded; the `0` term belongs to the deferred `I2b` |
| `grep -rh '^surface:' docs/design | wc -l` (AC-17) | `6`, from `5`; the `-> 7` term is withheld with `I4` |
| the three design sizes (AC-17) | `SURFACE_PAGES 6`, `SHIPPED_SURFACES 4`, as-built pages `8` |
| `grep -c '^surface:' docs/design/questions-block.md` (AC-52) | `0` |
| `grep -c '^| ' docs/design/component-inventory.md` (AC-52) | `21` = 19 component rows + the header and the alignment row; `COMPONENT_NAMES` reads `19` |
| locator resolution (AC-18, AC-52) | `agent-monitoring.md` and its as-built page reach `## 16. Monitoring GUI (L5 — implemented)`, one heading each; `questions-block.md` reaches `### 11.5 ...`, one heading |
| the absent-package form (AC-11, AC-49) | `git ls-files 'orchweb/*'` reads `0`, `git status --porcelain -- orchweb/` is empty, and the socket importer set is `acpgen/gui.py` alone - never a count over a missing operand |
| `git diff --stat e3a06b0..HEAD -- pyproject.toml` (AC-14) | empty - nothing is packaged this cycle |
| `grep -c 'executescript' orchestration/state.py` (AC-20) | `1`, the pre-existing base-schema call |
| `grep -c 'PRAGMA application_id' orchestration/state.py`; `grep -c 'PRAGMA user_version' orchestration/state.py` (AC-23) | `3` - the docstring, the presence read and the write; `0`. The pin is one **write**, which the abbreviation test asserts line by line rather than by this count |

### Advisory consultation

One row per identifier, each with its feed, its query, its UTC stamp and its
scope. The stamps are the instants of this landing's queries; a record's own
`timestamp` field is quoted where it differs.

| Identifier | Feed and query | UTC stamp | Scope and disposition |
| --- | --- | --- | --- |
| `CVE-2026-145817` | NVD API 2.0, `https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-145817`, `totalResults 1` | `2026-12-07T11:56:10.838Z` (response `timestamp` `2026-12-07T11:41:38.260`) | `setuptools` through `84.2.1`, **no fixed release at the stamp** - upstream references list the fixes in `pypa/setuptools` PR #5375 and #5398, which is not the same statement as "no fix exists" - in range (the locked build backend is `84.2.1`), measured **unexploitable here**: `0` non-ASCII tracked paths. Open, not closed. |
| `CVE-2026-119371` | OSV, `https://api.osv.dev/v1/vulns/CVE-2026-119371` | `2026-12-07T11:56:12.329Z` | SQLite before `3.54.0` (installed `3.50.4`), CVSS `6.8`, vector value `0.00285`: **DISCLOSED, NOT MITIGATED** — the reader clause `R-A-22` is **held**, not pinned - it is absent from the authority by design and lands with the reader - and **no mitigation is claimed**. |
| `CVE-2026-119371` (vector) | OSV record read at `2026-12-07T12:28:01Z`: the vector is a **`WITH` chain** exhausted in `selectExpander()`, not specifically a recursive one, so the reachable statement is not "no `WITH RECURSIVE` call site" but **no `WITH` construct in any SQLite-facing statement**: `orchestration/state.py` and `achat/monitoring/{state,record}.py` carry none, and the `sqlgen` CTEs target Oracle | the same stamp | Scopes the disclosure: the plan's `0` `WITH RECURSIVE` figure under-scoped the vector, and `acpgen/sqlgen.py` emits seven `WITH` constructs that never reach SQLite. No mitigation is claimed, before or after. |
| `CVE-2026-19553` | NVD API 2.0, `https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-19553`, `totalResults 1` | `2026-12-07T11:56:13.604Z` (response `timestamp` `2026-12-07T11:41:37.880`) | CPython `ssl`, `7.6` HIGH, installed interpreter `3.14.7` in range. **No first-party TLS call site**: `0` `ssl` imports and no `wrap_socket`/`wrap_bio` use across `acpgen/`, `orchestration/` and `achat/`; an `import http.server` does load `ssl` transitively, so the claim is scoped to what was measured and the CVE stays open. |
| `CVE-2026-12890` | NVD API 2.0, `https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-12890`, `totalResults 0` | `09:27:22.512Z` (the instant the figure was recorded) and re-queried at `2026-12-07T11:56:14.788Z`, still `totalResults 0` | **STRUCK in writing.** NVD returns no record, and a third-party advisory names the identifier. The row asserts that **no NVD record was returned**, never that the identifier does not exist. |
| `ruamel.yaml` `0.19.1` | PyPI release index and the third-party indexes the review reached | `2026-12-07T12:17Z`-`12:18Z` | **No in-range advisory returned**; the installed version is the latest non-vulnerable release. A zero result is a row, not an omission. |
| `oracledb` `4.0.1` | same indexes | same window | **Not installed** (optional `db` extra) and no in-range advisory returned for the released line; nothing in this landing reaches it, because `orchestration` imports no database driver. |

**One gap the review closed and one it could not.** The PSF security-announce page
was reached by the review (the 2026-09-30 post carrying `CVE-2026-19553`), so the
earlier "three sources refused" was one source too many. CISA KEV and the GitHub
advisory API were refused again, by the review as by the writer, so KEV
membership stays **unknown** rather than clean.

**The consultation gap.** CISA KEV and the GitHub advisory API refused automated
access in this cycle's consultation and again in the review's, so the gap is
**two** sources and not three: the PSF page was reached. No KEV membership is
therefore claimed **or denied** for any identifier above, and the release verdict
[the v2.3.0 release document](../releases/v2.3.0.md) is in the same state: this
note does not convert it.

### At-rest residue and retention

An observation with its instant, **never asserted as a pinned literal**: a
retention note that pins a live figure is a figure that is wrong on the next run.

| Observation | Instant (UTC) |
| --- | --- |
| `.acp-orchestrator` measures `777`, and `state.sqlite3` measures `777`, on a 9p mount where `os.chmod(0o700)` is inert | `2026-12-07T11:53Z`, base `e3a06b0` |
| the store holds `8` runs, `48` steps, `33` attempts, `1` agent, `0` tokens, `0` sandboxes, `application_id 0`, `user_version 0`, `journal_mode delete` | same instant and base |
| `82` `*.jsonl` transcript files | same instant and base |
| `125` lines in `12` files carry the literal `password=hunter2` (`432` occurrences), while `6266` occurrences are already `***REDACTED***` | same instant and base |
| the read path re-masks at read time (`orchestration/views.py`), so nothing **served** leaks, but nothing **written** is fixed | same instant and base |

The two `777` readings were re-measured while this note was written
(`2026-12-07T11:59Z`) and are unchanged; that re-measurement is a spot check of a
mode, not a new census of the store.

**The retention decision.** The questions register stores a question and its
options **masked at write**, through the one masking function in
`orchestration/transcripts.py`, so a shaped secret in a question never reaches the
stored row in clear (`R-A-23`), and every line the console prints passes the same
form. The audit row **outlives the run by design** — it is intended as the record
that the register existed and was answered — while the register tables themselves
are deleted with the run, statement by statement inside the same transaction,
before the referenced row (`R-A-21`). One limit on that sentence, measured by the
tester: **no shipped code writes an audit row.** `grep -rn 'INTO audit' --include=*.py
orchestration/ acpgen/ achat/` returns nothing, and the only insert is inside
`DropRunTests`, so what `AC-20` verifies is that a row, **once written**, survives
`drop run` — a proxy for the retention rule and not evidence of a producer.
`R-A-21` imposes no producer, so no clause is violated; the sentence above is
narrowed to what the tree supports, and the producer belongs to the increment that
gives the register its first consumer. Nothing in this landing rewrites, rotates or
scrubs a transcript written before the mask landed: that residue is disclosed
above and carried by `OD-4`'s reservation and increment `I9`.

**Known limitations.** No listener exists, so nothing here is evidence about a
served surface. One finding the design review recorded and this landing does not
repair: section 16.4 states that the read-only `Text` panes of the monitoring
window are focusable and keyboard-scrollable, and an in-process `tk_focusNext`
walk of the built window reaches four stops only - `Treeview`, `TButton`,
`TNotebook`, `TButton` - with none of the four panes among them, so a
keyboard-only operator cannot reach the agent detail, the live tail or the
transcript. It is recorded on both `agent-monitoring` pages as `proxy` plus a
finding, and it is the developer's to fix before any change to that window is
integrated; this landing changes no GUI byte. No container is built or run. No accessibility conformance is
measured or claimed: traversal by assistive technology is unavailable and stays
`blocked (BLK-WEB-RENDER)`. No `tester` and no `itso` has verified one
synchronized commit carrying the whole cycle at this writing, so the evidence
above is the documentation writer's own, taken on the tree it names.

**Corrected against measurement, after the tester's report.** Four plan cells read
red at the tip for reasons the plan could not have seen, and each is corrected
where the measurement was taken rather than argued: `AC-21a`'s plant limb now
names the test that gives it a mechanism (a fourth `REDACTED = ` definition fails
`MaskedFormKnownersTest`; the grep alone stays green on the alias the tester
planted); `AC-23`'s literal count is `3`, not `1`, because the presence read
landed beside the docstring and the write; `AC-30`'s `clarification loop` count is
`0`, because the correction write replaced the self-referential check with an
assertion of its absence and a measured stage order; and `AC-19`'s `awk
'length>80'` and artefact one-liners are method-bound on this host - the artefact
is CRLF, so `awk` reads the `\r`, and the CLI needs a working directory carrying
`AGENTS.md`, so the row is reproduced through `main(argv)` from a temp cwd rather
than as one line. `transcripts.truncate` now states its floor: below 17 columns
the ellipsis and the token alone when a masked value straddles the cut, so the
mask is never split and the budget is over-run rather than the mask cut; a
maskless text under the floor keeps its budget, which is what makes this a bound
on the tie-break and not a raise of every narrow request. The note's own four defects the tester found -
the section 6 title counting two writes for three, two advisory rows orphaned
below the table, a hyphen where the authority prints an em dash, and an audit row
described as written when no shipped code writes one - are fixed rather than
recorded.

**Discharged, not carried.** The first version of this paragraph carried
`R-A-21`'s sandbox gap as "one table short ... one word", and the independent
review refused that reading, correctly: the clause's subject was *every table that
references `runs(id)`*, and `sandboxes.run_id` deliberately carries no foreign key,
so naming the table in an enumeration would have contradicted the predicate, and
the Check - "no row in the three tables and an empty `foreign_key_check`" - could
not see a table with no foreign key at all. The duty is now written: the predicate
is conjunctive over the tables **and** the rows that name a run without a foreign
key, clearing is defined as deleting the row or setting its reference to `NULL`,
the audit row is the named exception, and the Check gains the limb that reads
`sandboxes.run_id` back and reddens on a plant that removes the statement. The
plant is in `DropRunTests.test_removing_the_sandbox_clearing_statement_reddens_the_reference`,
which removes `UPDATE sandboxes ...` through the connection so the production
method runs unchanged around it.

**The ceiling on claims.** This note claims no security verdict above the scoped
admission the `itso` re-issued at the blob of Annex A. It does not call a
dependency closed, does not call the consultation clean, does not claim a
conformance result, and does not carry any figure without its revision (tree) or
its instant (live state).

## 11. The first landing: `L1` (`W1a` + `W1b`)

The cycle's minimum deliverable, as
[the plan of record](../plans/orchestrator-gui-v3-plan-review.md) cuts it,
landed on `task/orchestrator-gui` above base `88df1b9`: the two specification
acts this landing needs (`T1`, `T2a-1`), the re-pin that binds them (`T2b-1`),
then the two commits of `L1` (`W1a` and `W1b`). The consultations behind that
plan are
[the v3 contributions record](../plans/orchestrator-gui-v3-contributions.md) and
the draft it supersedes is
[the v3 plan](../plans/orchestrator-gui-v3-plan.md). **This section revises
nothing above it.** Sections 1, 4, 6, 7, 8, 10 and Annex A are still false where
the plan's section 6.1 says they are false; the revision that fixes them, the
correction sweep and the design pin are `W10` and `W11`, owed (below,
"Documentation still owed"). The gate rows and the reservation ids cited here
live in [the run's decisions carrier](run-174c396c2829-decisions.md).

### The chain

| Artefact | Commit | What it is |
| --- | --- | --- |
| `T1` | `57833b4` | [the component text](../../spec/orchestrator_gui.spec) to v2.1: 63 items, 63 `*Check:*` limbs, the four withdrawn ids as table rows, 18 minted ids from one allocation table, the new section 14, Tests to section 15, References to section 16, section 13 decided, the header citing Part B §20.1 `V1`; both mirrors name v2.1 |
| `T2a-1` | `2621e1b` | authority amendment, the loci `L1` needs: Part A section 2 narrowed to one loopback listener plus one declared `AF_UNIX` socket, section 4 naming the web tier's eight modules and admitting three assets (no `Dockerfile`), the new section 22 with `R-A-42`…`R-A-53` and `S1-30`, the declared ranges to `R-A-53`; `DECLARED_HEADINGS` gains one locator, and the truthup's landed-id and `S1` registers move with the act |
| `T2b-1` | `fbc9f0c` | `orchestration/pins.py`: the tree's single `AUTHORITY_PATH` literal, the three pin constants, `measure()` and `verdict()`; delivery aliases it, transcripts folds into it, and the pin guard reads the constants from `pins`; re-pin to `T2a-1` = `47d2e0b8…` / `3964` lines |
| `W1a` | `0224d75` | `orchestration/web/gate.py` (the store gate: `ENFORCED` / `DEGRADED` / `UNMEASURED`, fail closed, the opt-in admitting only the literal `1`, the bind refusal before any socket), `orchestration/web/reader.py` (nine read names plus `transcript_path` over `mode=ro` and `query_only`, `busy_timeout` 250 ms, journal `delete` required, the console `application_id` checked, `lock`/`recover`/`write` raising `WorkflowError`), `tests/support/seed_orchestration.py`, `tests/test_web_gate.py` (13 items) and `tests/test_web_reader.py` (13 items) |
| `W1b` | `93fc0ae` | `orchestration/web/server.py` and its two assets (`index.html`, `app.css`), the `web` subcommand of `orchestration/__main__.py`, `tests/test_web_server.py` (17 items), the static-scan allowlist and the module-manifest guard |

The two `spec/` writes of this landing carry their pin pair, and no verdict is
given here: the component text measures `cc62a748…dd18f` / `549` lines at `T1`
and is unchanged at this landing, and the authority measures `47d2e0b8…df323` /
`3964` lines at `T2a-1`, which is the pair `orchestration/pins.py` now holds and
`tests/test_spec_blob_pin.py` reads from it. The gate rows for those commits,
and the `WITHHELD` ITSO verdict at this blob (`RS-14`), are recorded in
[the run's decisions carrier](run-174c396c2829-decisions.md) section 5. Section
6 above is not extended here — the chain's own extension is `W10`'s — and no
verdict taken at an earlier blob carries over to this one.

### User-visible changes

- **The console's own output, from a copy of its state.** A person can point the
  tool at a copy of the console state and read exactly what the console prints:
  `python -m orchestration.web.reader --root PATH`.
- **One page, on loopback, that says what it is.** A person can open
  `http://127.0.0.1:PORT` and see every run with its recorded phase, on a page
  that prints the sentence `This page is read-only in this build.` and loads
  nothing from another address: the two assets are same-origin and the CSP
  literal admits them alone.
- **The page refuses what it should, before or without a socket.** A foreign or
  absent `Host`, a foreign `Origin`, a wrong method (`405` with
  `Allow: HEAD, GET`), an unknown path (`404`), an oversized header (`431`), a
  store it cannot measure, and any bind that is not loopback — each refused
  where the check says it is refused.

### How to try it

The preview artifact is local and not committed (`build/` is ignored):
`build/previews/og2-w1/README.md` carries the three commands, the captured serve
log, the response headers and the fetched page. In short: seed a throwaway root
with [the seed helper](../../tests/support/seed_orchestration.py), print it with
the reader, then serve it:

```
python -m orchestration web --root <root> --port 0
```

The opt-in `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` must be set in a **native
Windows** shell: the store is `DEGRADED` on this mount (`RS-02`), and WSL
interop does not pass the variable to a Windows process. Port `0` binds a free
port, and the two banner lines name the port that was bound. Expected: the
reader's output is the console's own rows, and `GET /` answers `200` with the
five headers, the CSP literal and the seeded runs carrying their phase.

### Verification evidence

| Check | Value |
| --- | --- |
| interpreter, driver, working directory, skip set | CPython `3.14.10` (`.venv/Scripts/python.exe -B`), `sqlite3` `3.50.4`, cwd `tests/`, skip set empty |
| the plan's eleven guard modules at `fbc9f0c` | `Ran 232 tests`, `OK`, exit `0`, `38.954 s` — the developer's measurement at that commit, not re-run here (a run at `fbc9f0c` needs that tree) |
| `git show 93fc0ae:tests/test_web_gate.py \| grep -cE '^    def test_'`, and the same over `test_web_reader.py`, `test_web_server.py` and `test_orchestration_module_manifest.py` | `13`, `13`, `17`, `7` at `93fc0ae`. **Corrected by the review (`TS-4-12`):** `test_web_server.py` carried `20` items at `f34021a`, because `c65a2d9` added three, `24` after this landing's fix commit (section 12), and `29` after section 13's; `test_web_reader.py` carries `17` since section 13 |
| `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gate test_web_reader test_orchestration_module_manifest` | `Ran 33 tests`, `OK` — re-measured while this note was written, against the landed `13`/`13`/`7` |
| the landed `test_web_server.py`, read from the commit (`git show 93fc0ae:tests/test_web_server.py`) | `Ran 17 tests`, `OK`, `1.298 s`; the working-tree copy carried another writer's uncommitted edit while this note was written, so the figure is the landed text's. **Corrected by the review (`TS-4-12`):** the note's summary row read this figure against `f34021a`, where the file has `20` items |
| the read path's invariance | a full crawl leaves the store's `sha256`, its `.lock` set and its attempt statuses unchanged, while the paired `recover=True` control on a copy creates one lock and finishes the running attempt — measured, not asserted |
| the page's headers and its CSP literal | **This row was false as written and is corrected at section 12.** The landed check read its expected names from `server.HEADERS` and its only `POST` leg withheld `Origin`, so it answered `403` and no `405` leg asserted a header at all (`TS-4-01`). After the fix: the five names and values are literal in the test, compared on `200`, `403` (absent `Host`, absent `Origin`), `404`, `405` and the `503`, a sixth header reddens, a dropped name reddens, and no answer carries a `Server` banner |

### Known limitations

- **The page is the run list and the phase, and nothing else.** Status, steps,
  the transcript behind a pause control, the four MCP mirrors, the questions
  register, the profiles and the provider cards are `W2`…`W8` and are not in
  this landing.
- **Nothing on the page writes.** The host-side write service is `W6`; the page
  prints the deferral in one line and offers no control that could be mistaken
  for one.
- **`ENFORCED` is unreachable on this 9p mount** (`0777`/`0666`, `chmod` inert),
  so the standing verdict is `DEGRADED` with the opt-in (`RS-02`); the
  restrictive branch is proved on a planted mode, not measured on this host.
- **The preview probes did not run from WSL.** WSL cannot reach a Windows
  process bound to `127.0.0.1`, and interop does not pass the opt-in variable to
  a Windows process, so the probes ran from a `.cmd` file.
- **The module-manifest guard lands with `W1b`, not with `T2b-1`**, because its
  subject — Part A section 4's whole 23-file list — exists in the tree only once
  the page's modules are committed. Recorded, not waived.
- **`W2`…`W10`, `T3` and `W11` remain owed** if the cycle stops here (`RS-20`),
  with their acceptance checks unproven.

### Documentation still owed (not this landing)

- **The revision of this note's sections 1, 4, 6, 7, 8, 10 and Annex A**, the
  correction sweep and the design pin: `W10` and `W11` of the plan of record
  (`RS-24`). Those sections are read here as the record of an earlier landing,
  not as statements about this tree.
- **No version document is written**: the cycle cuts no version, so
  `docs/releases/vX.Y.Z.md` is not in the approved plan and this section does
  not reach it.

### Annex A — the specification gate record at the blob this work starts from

`spec/acpgen_and_monitor.spec`, sha256
`2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, `3304` lines,
byte-identical since commit `95e5796`; **twelve** files under `spec/`. Verdict:
**admits** `I0`, `I1a`, `I1b`, `I1c`, `I3a`, `I3b` and `I7`; **admits** `I2a` on
the seven-id mint — `R-A-20`, `-21`, `-23`, `-24`, `-25`, `-26` and `-27`, with
`R-A-22` held for the reader's fingerprint; and **withholds** `I2b`, `I4`, `I5`,
`I6` and `I8`. The gate is re-issued at each new blob, and no earlier verdict
carries over to one.

## 12. The fix the review returned: `L1`'s second commit (`3c874a8`)

The review of `f34021a` returned this landing to implement on four blocking
findings (`RD-24`), and this section is their closure. The four touched three
modules and three test modules; nothing under `spec/`, `old_spec/`, `agents/` or
`docs/design/` was written, so no specification gate row and no re-pin is owed
here, and the ITSO verdict stays `WITHHELD` at `47d2e0b8…`/`3964` (`RS-14`).

### 12.1 The four findings, and what closed each

| # | Was | Now |
| --- | --- | --- |
| `TS-4-01` | the header check read its expected names off `server.HEADERS`; its only `POST` leg withheld `Origin` and answered `403`, so no `405` asserted a header; nothing forbade a sixth header | `tests/test_web_server.py` carries `R-A-50`'s literal and `R-A-51`'s four companions as its own constants, compares them on `200`, both `403`s, `404` and a real `405` (a `POST` carrying the page's own `Origin`, so the answer comes from the route table), refuses any name outside the five plus `Content-Type`, `Content-Length`, `Date` and the one `Allow`, and carries two plants — a dropped `X-Frame-Options` and an added `Access-Control-Allow-Origin` — that each redden the set |
| `TS-4-02` | `F10` (hot journal) and `F12` (concurrent writer past `busy_timeout`) had no fixture; the `REFUSAL_JOURNAL` branch was unexercised; a hot-journaled store was **served** | `F10`: a sidecar carrying SQLite's own journal magic, 8720 bytes, is `UNMEASURED` at the gate and refused by the opener **before the open** (`RD-27`), with its own reason; `F12`: a writer holding `BEGIN EXCLUSIVE` past `busy_timeout` is refused as *locked*, named with its own reason and never reported as unstamped. Each fixture is paired with the released store measuring `DEGRADED` again, and the lock fixture asserts the store's bytes did not move. The reader's CLI prints one `Error: ` line for a hot journal and no path |
| `TS-4-03` | `R-A-51` forbids a `Server` banner and every answer carried `Server: orchestrator-web`; no check existed | `ConsoleHandler.send_response` sends the status line and `Date` alone; the two version strings it would have printed are not declared either. Asserted on four statuses in process and on the raw header block |
| `ISO-4-02` | `sqlite3.Error` was in neither catch tuple, so a store that connected and then failed answered **no status line** and stderr carried a traceback naming local paths | `sqlite3.Error` joins the tuple: the answer is the fixed `503` body with the five headers, and stderr carries exactly one line, masked through `_masked()` so SQLite's own text is never printed. Proved on a file that carries the console's `application_id` and no schema, with a seeded store as the control |

### 12.2 User-visible changes

- **No banner names the software.** A response carries five security headers,
  `Content-Type`, `Content-Length` and `Date` — nothing else. An operator
  reading `curl -i` sees no `Server:` line.
- **A store it cannot read is refused, not half-answered.** A store left with a
  hot journal, or one another process still holds, is now refused: the console
  exits `1` with one `Error: ` sentence before the bind, the reader exits `1`
  with one `Error: ` sentence, and a read that fails after a good open answers
  `503` with the console's own fixed body.
- **A held store answers within the read tier's budget.** The gate's own read of
  `application_id` carries the read tier's 250 ms budget instead of the library's
  5 s default, which is what it waited before. Measured on a seeded root held by
  a `BEGIN EXCLUSIVE` writer, timing `gate.measure(root)` end to end: `0.77 s`
  against the shipped `gate.BUSY_TIMEOUT_SECONDS = 0.25` and `7.49 s` with the
  library's default restored — the budget bounds the wait, and the rest of the
  elapsed time is the fixture's own open. **Corrected (`TS-5-04`, section 13):**
  this bullet read "measured 15.0 s against the pre-fix gate and 0.25 s against
  this one". Neither absolute reproduces; `0.25 s` is the budget, not a
  measurement, and the bounded wait is about ten times shorter, not sixty.

### 12.3 How to try it

The same commands as section 11's *How to try it*, plus the two refusals:

```
python -m orchestration.web.reader --root <root-with-a-state.sqlite3-journal>
python -m orchestration web --root <root-with-a-state.sqlite3-journal> --port 0
```

Expected: one `Error: ` line naming a hot journal, exit `1`, and no socket bound
in the second case. Removing the sidecar makes both commands answer normally
again — that is the control the tests assert.

### 12.4 Verification evidence

| Check | Value |
| --- | --- |
| interpreter, driver, working directory, skip set | CPython `3.14.10` (`.venv/Scripts/python.exe -B`), `sqlite3` `3.50.4`, cwd `tests/`, skip set empty |
| the landing's four modules (`test_web_gate`, `test_web_reader`, `test_web_server`, `test_orchestration_module_manifest`) | `Ran 63 tests`, `OK` — items per module `16`, `16`, `24`, `7`; the reviewed commit had `13`, `13`, `20`, `7` |
| the plan's eleven guard modules | `Ran 232 tests`, `OK`, exit `0`, `41.153 s` |
| the full suite | `Ran 1634 tests`, `OK (skipped=11)`, exit `0`, `75.657 s` — against `1624` at `f34021a`, the ten new items being this section's |
| falsifiability, six plants | the `Server` banner restored, a dropped `Referrer-Policy`, an added `Access-Control-Allow-Origin`, the pre-fix catch tuple, the gate blind to a hot journal, the opener blind to a hot journal — **each reddens the check that names it**, measured by re-running that check against the planted defect |
| the header set | five names and values literal in the test, compared on five statuses; `server.CSP_LITERAL` pinned equal to the test's `R-A-50` literal, so a weakened module literal reddens |
| the refusals' own words | hot journal, held by a writer, absent, unstamped and unreadable are five distinct fixed sentences, none carrying a path — asserted by string equality, not by a substring |

### 12.5 Known limitations, and what this section does not claim

- **The classes the HTTP library answers before routing still carry no
  headers** (`RS-26`): measured, `TRACE /` answers `501` with no
  `Content-Security-Policy` and no `X-Content-Type-Options`. `R-A-51`'s "every
  response" is true of every status *this tier* answers; the library's own
  `400`, `414`, `431`, `501` and `505` are owed to the commit that routes
  `send_error` through `_send`.
- **Still owed from the review, and unchanged here** (`RS-29`…`RS-31`): the
  per-request stdout line echoes the raw request target, so a client can put
  control bytes into the operator's terminal; `mode=ro` is never asserted
  directly; `R-OG-14.4`'s zero-`recover=True` scan does not exist; the clean
  shutdown exit `0` is untested; `R-OG-4.6`/`4.8`'s crawl has no planted
  external `<script src>`; the reader differential is self-referential; and the
  accessibility set is asserted in `tests/test_web_server.py` rather than the
  `tests/test_web_accessibility.py` (`D-48`) names.
- **`D-34`'s second-bind refusal is still disproof, not proof** (`RS-28`): with
  the port listening, a second `HTTPServer` binds it on this host. No
  interception was observed.
- **No version document is written** — the cycle cuts no version (`RD-23`), so
  `docs/releases/vX.Y.Z.md` is not in the approved plan and this section does
  not reach it.
- **No rendered surface, no POSIX mode, no SIGTERM delivery, no image and no
  provider probe is claimed**; sections 1, 4, 6, 7, 8, 10 and Annex A of this
  note remain the record of an earlier landing and stay owed to `W10`/`W11`
  (`RS-24`).

## 13. The second fix the review returned: the error path, and three checks that could not fail (`d46cd40`)

The review of `3c874a8` returned this landing to implement a second time on four
blocking findings (`RD-32`): one defect on the error path, which reproduced, and
three checks that could not fail. This section is their closure. Two modules and
two test modules were touched; nothing under `spec/`, `old_spec/`, `agents/`,
`docs/design/` or `CHANGELOG.md` was written, so no specification gate row and no
re-pin is owed, and the ITSO verdict stays `WITHHELD` at `47d2e0b8…`/`3964`
(`RS-14`).

### 13.1 The four findings, and what closed each

| # | Was | Now |
| --- | --- | --- |
| `TS-5-01` (also `ISO-4-03`) | a store stamped with the console `application_id` whose `runs` table lacks a column measured `DEGRADED`, was admitted, and `render_page` raised `IndexError`; the catch tuple was an enumerated class list, so the client received **no status line** and stderr carried a traceback naming local paths | the read path is **total** (`RD-33`): `_dispatch` catches by outcome (`READ_FAILURES = (Exception,)`, a named seam so a test can narrow it), `ConsoleServer.handle_error` replaces `socketserver`'s traceback printer, and `reader.masked` prints an exception's **class name** rather than its text, so no line can carry a path. Proved on a drifted-schema fixture: `503`, the five headers, the fixed body, exactly one `warning` line naming no path and no traceback — and the same check reddens under the pre-fix catch list, where the client gets `RemoteDisconnected` again |
| `TS-5-02` | the masking limb could not fail: the fixture's SQLite text was `no such table: runs`, which carries no path, so "the line names no path" was satisfied by the unmasked text too | the fixture now raises `sqlite3.OperationalError` whose text **is** the state file's own path; the line must name neither the root nor `state.sqlite3`, and the check carries its own control — demoting `masked` to `str` puts the path back, which is what reddens it |
| `TS-5-03` | `html.escape` is the page's only injection defence behind the CSP and nothing locked it; an identity `_escape` left all items green | a seeded store carries `<script>alert(1)</script>` as a run id and `<img src=x onerror=alert(1)>` as its kind: the page must contain both escaped forms and neither raw tag, and the control replaces `_escape` with the identity function, which puts the tags back and reddens the check |
| `TS-5-04` | the note's `§12.2` and `RD-29` said "measured 15.0 s against the pre-fix gate and 0.25 s against this one" | both figures are corrected in this note and in `RD-29` (section 13.2): the budget is `0.25 s` and the measured wait is `0.77 s` against it, `7.49 s` with the library's 5 s default restored |

The same commit closes `RS-34`: the mask moved to `reader.masked`, so the
reader's own CLI line (`Error: …`) is masked on the page's terms, and a test
plants an `OSError` whose text is the state file's path, with its demotion as the
control. What `masked` keeps verbatim is a `WorkflowError`'s own sentence — the
read tier's module literals — because each names the cause the operator needs and
none carries a path; that assumption is `RS-39`.

### 13.2 User-visible changes

- **A failed read always answers, and never explains itself with a path.** Any
  exception raised after a good open — the schema drifted, a column missing, an
  asset unreadable — answers `503` with the console's fixed body and the five
  headers, and writes exactly one `warning the console state could not be read
  (IndexError)`-shaped line naming the class. Before this fix a drifted schema
  answered nothing at all: the client saw the connection close, and the operator
  saw a traceback naming local paths.
- **The reader's error line is masked too.** `python -m
  orchestration.web.reader --root <path>` still prints one `Error: ` line for a
  refusal, and now prints no path when the failure is not one of its own
  refusals: `Error: the console state could not be read (OSError)`.
- **A held store waits the budget, not the library default.** `0.25 s` of budget,
  measured `0.77 s` end to end against a held store and `7.49 s` with the
  library's 5 s default restored — roughly ten times shorter.

### 13.3 How to try it

A drifted schema is the shortest way to see the fix:

```
python -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]+'/state.sqlite3'); c.execute('PRAGMA application_id = 1094930258'); c.execute('CREATE TABLE runs (id TEXT, created TEXT)'); c.execute(\"INSERT INTO runs VALUES ('run-1','2026-01-01T00:00:00Z')\"); c.commit()" <root>
ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1 python -m orchestration web --root <root> --port 0
curl -i http://127.0.0.1:<port>/
```

`1094930258` is the console's own `orchestration.state.APPLICATION_ID`
(`0x41434F52`), written here as a decimal because the pragma takes no hex
literal.

Expected: `503`, the five fixed headers and the body `The console state is
unavailable.`; the terminal shows one `warning the console state could not be
read (IndexError)` line and no traceback.

### 13.4 Verification evidence

| Check | Value |
| --- | --- |
| interpreter, driver, working directory, skip set | CPython `3.14.10` (`.venv/Scripts/python.exe -B`), `sqlite3` `3.50.4`, cwd `tests/`, skip set empty |
| the landing's four modules (`test_web_gate`, `test_web_reader`, `test_web_server`, `test_orchestration_module_manifest`) | `Ran 69 tests`, `OK`, `5.530 s` — items per module `16`, `17`, `29`, `7`, against `16`, `16`, `24`, `7` at `3c874a8` |
| the plan's eleven guard modules | `Ran 232 tests`, `OK`, exit `0`, `41.879 s` |
| the full suite | `Ran 1640 tests`, `OK (skipped=11)`, `77.221 s` — against `1634` at `3c874a8`, the six new items being this section's |
| falsifiability, four plants | the pre-fix catch list (the client loses the status line — measured as `RemoteDisconnected`), the mask demoted to `str` (the path returns), `_escape` replaced by the identity function (both raw tags return), a handle raising before routing (one masked line, no traceback) — each reddens the check that names it |
| the pre-fix defect, reproduced | with `orchestration/web/server.py` at `3c874a8` and this section's tests, `TotalErrorPathTests.test_a_drifted_schema_answers_503_with_one_masked_line` fails as the review reported: `http.client.RemoteDisconnected: Remote end closed connection without response` |
| the corrected timing | a seeded root held by a `BEGIN EXCLUSIVE` writer, `gate.measure(root)` timed end to end: `0.77 s` at `gate.BUSY_TIMEOUT_SECONDS = 0.25`, `7.49 s` with `5.0` restored; the released store measures `DEGRADED` again |

### 13.5 Known limitations, and what this section does not claim

- **`masked` still prints a `WorkflowError`'s own sentence.** Those sentences are
  module literals in `reader.py` and `gate.py`, written to carry no path; a future
  `WorkflowError` carrying a value would reach the log. Recorded as `RS-39`, not
  waived.
- **`ConsoleServer.handle_error` cannot send a status line.** It prints the one
  masked line for a request that was never routable — a request line the parser
  rejects, a socket that went away. The answer stays absent by design; the log
  no longer carries a traceback. The library's own `400`, `414`, `431`, `501` and
  `505` still carry no headers (`RS-26`, unchanged).
- **Unchanged and still open** (`RS-28`…`RS-33`, `RS-35`…`RS-38`): the second
  bind, the raw target on stdout, `mode=ro` unasserted, `serve()` unexercised,
  the four MCP mirrors still writing until `W2`, the dependency register, the
  unconsulted KEV feed, the unenumerated `F1`…`F13` ids, the protocol-relative
  asset the crawl cannot see. None is waived here.
- **The review's six tester conditions (`C1`…`C6`) are not claimed closed.** They
  are additive test work, recorded in the carrier's `§8.1` with four of them
  already carried by `RS-30`/`RS-31`; the review enumerated them outside this
  note, so this section neither restates nor closes them. They keep their owners
  and reopen at `W2`/`W10` as the carrier records.
- **No version document is written** — the cycle cuts no version (`RD-23`), so
  `docs/releases/vX.Y.Z.md` is not in the approved plan and this section does
  not reach it. `CHANGELOG.md`'s existing `Added` bullet already claims this
  behaviour, so it is left untouched now that the claim holds.
- **No rendered surface, no POSIX mode, no SIGTERM delivery, no image and no
  provider probe is claimed**; sections 1, 4, 6, 7, 8, 10 and Annex A remain the
  record of an earlier landing and stay owed to `W10`/`W11` (`RS-24`).
