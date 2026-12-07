# AcpGenerator v2.3.0 — the aggregate task note (T9)

| Key | Value |
| --- | --- |
| Task | `T9` of [the plan](../plans/acpgen-and-monitor-plan.md) revision v7, section 3; final task of the wave |
| Owner | `documentalist`; reviewers `team_lead`, `product_designer`, `itso` |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan). This revision was measured on **2026-12-06** (UTC) at `406c238`; the first landing of this note was written at `313f19a`. The worktree was **not** clean while it was measured — the two test modules that carry the residue closures (`test_orchestration_redaction.py`, `test_spec_blob_pin.py`) and this revision's own seven documentation files were uncommitted — so every figure below is anchored to the commit that carries the code it describes, and section 4.1 states which tree ran the suite |
| Scope | Documentation only. No code file, no test module, no `spec/` text and no `docs/design/` page is edited by this task |
| Request | the release authority [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec); plan sections 3, 4, 5.2, 6 and 10 |
| Authority pin | `sha256` `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, **3237** lines, at commit `5ce5d719807aa8fb9cb6a2a145de10dd456c1135` — the constants `PINNED_COMMIT`, `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` of `tests/test_spec_blob_pin.py`, set by `C2c`. **The pair, so no reader has to infer it:** the previous pin was `8fc1bd41...` / 3079, and the one write that moved it is `C2a` (`git diff --stat f15564a..HEAD -- spec/` → `1 file changed, 181 insertions(+), 23 deletions(-)`). Re-measured for this revision on 2026-12-07 at `17f18a4`: **unchanged since `5ce5d71`**, in the worktree and in the committed text (`git show 5ce5d71:spec/acpgen_and_monitor.spec \| sha256sum` and `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum` both `ef668c20...`), so this pass re-pins nothing; section 4.5 records the move, and [spec-blob-pin.md](spec-blob-pin.md) §5 carries its movement row, its gate verdict and the new locator |
| Host | win64 CPython **3.14.7** (`MSC v.1944 64-bit`, `Windows-11-10.0.26300-SP0`), repository `.venv`; `git`, `sha256sum`, `wc -l`, `grep` and `sed` rows are WSL2 on the same worktree |

Every numeral below names its **model** — the host, the interpreter and the
commit it was measured at, not only its value — and carries the command that
produced it. A statement I did not measure is labelled `claimed by <role>`, and a
subject a blocked item denies carries its `blocked (<code>)` label; no figure in
this note is typed from memory. A derivation is a measurement at a stated
commit: re-run its command at the head you are reading.

## 1. The operator-visible outcome

This release carries the plan's section 3 task set —
`sed -n '/^## 3\./,/^## 4\./p' docs/plans/acpgen-and-monitor-plan.md | grep -c '^| \*\*T'`
→ **18** task rows — delivered on `task/acpgen-v2.3.0`, and the landing count is
a derivation, never a typed total: `git rev-list --count e26062a..17f18a4` →
**`46` at `17f18a4`**, and `git rev-list --count e26062a..3fcf7ef` → **`39` at
`3fcf7ef`**, the plan-review revision this release's closure pass started from,
so the pass adds **seven** landings (2026-12-07 UTC; `git log --oneline
3fcf7ef..17f18a4 | wc -l` → `7`). An earlier revision of this sentence typed the
count against `HEAD` (`30`, which is `git rev-list --count e26062a..406c238` →
`29` at that commit's parent plus the landing that carried it): that form cannot
state its own commit and is replaced here by the parent-derived one (`N-7`).
Section 2 classifies the landings by kind, and
[the closure note](acpgen-v2.3.0-closure.md) section 2 records the seven that no
v7 plan row owns, with their reservation column. Together they do **eight**
things an operator can see
(`sed -n '/^This release carries/,/^Three things/p' docs/tasks/acpgen-v2.3.0.md | grep -c '^[0-9]\+\. \*\*'`
→ `8`, one per numbered item below; the list is unchanged by this closure pass,
whose own operator-visible outcome — the run entry phase and its provenance — is
[the closure note](acpgen-v2.3.0-closure.md) section 1):

1. **One specification answers the version question.** `spec/acpgen.spec` is
   retired; `spec/acpgen_and_monitor.spec` is the release authority and
   `delivery.spec_release()` reads it through one named constant. Its Part B
   `Component version` row is `2.3.0`, its Part A row and
   `orchestration.__version__` are `1.17.0` (`python -m orchestration --version`
   → `python.exe -m orchestration 1.17.0`; they read `1.15.0` until `C2a`, the
   move recorded in `S1-23`), and a test asserts the three declarations agree.
2. **The console renders transcripts a person can read, and redacts them the
   same way on every surface.** One label set, one physical line per record, one
   width step, one redaction invariant across the reset path and the delta path.
3. **The application's two long-declared capabilities exist**: `acpgen gui`, a
   loopback-only front end serving `/` and `/about`, and `acpgen select
   --interactive`, the console selection prompt of Part B section 7. All eight
   `acpgen` commands now resolve to a real handler.
4. **The generator's confirmed defects are fixed and `--target all` writes the
   whole tree of section 11**: `out/ddl`, `out/load` and `out/odt` in one atomic
   publication **when `out/` does not exist yet** — a re-run over an existing
   `out/` prunes the files of a phase the new tree no longer names and replaces
   the rest phase by phase, so a file outside the three phases survives
   (measured, section 3.5) — one `manifest.json` naming the three phases, one
   summary count derived from the tree.
5. **The sandbox spawn environment is default-deny with a run-scoped display
   grant**, and the refusal for a display it cannot grant is defined, printed
   once, and never echoes the value.
6. **A secret handed to a secret flag in an argv array is masked by position.**
   `["deploy", "--password", "hunter2"]` stores and renders as
   `["deploy", "--password", "***REDACTED***"]` at capture, on `--raw`, on the
   CLI pretty path, in the MCP tool and in the GUI live tail; `set-cookie:` is
   masked in text form because the closed key set now carries `cookie`
   (sections 3.6 and 6). Since the closure pass the same name family masks as a
   **dict key** too, so `{"set-cookie": "opaque"}` no longer keeps its value
   (section 4.7).
7. **A sandbox child works in the sandbox worktree.** The start call site
   resolves the managed row's path once, so a `sandbox run` spawns its child in
   `resolve_contained(workspace, row["path"])` and an ordinary run in the console
   workspace; the child's own recorded `cwd` proves both (section 3.7).
8. **A hash-pinned install and a committed advisory record.** `requirements.txt`
   is the real input, both locks carry one `--hash=sha256:` pin per distribution,
   and the consultation is a file with a source, a feed and a UTC timestamp per
   source — now the **six** sources `agents/itso.md` §1 makes mandatory, and one
   real advisory in scope rather than a zero-advisory headline (section 4.6).

Three things the operator must **not** read into this release: no generated SQL
was executed, no ODT object was created, and **no security approval exists** —
in particular none at the blob this version ships (`ef668c20...`, 3237 lines,
written by `C2a`). The blocked items of section 5 and the "never claimed" list of
section 7 say so, and so does section 6's `C9` row: the security verdict at that
blob is owed, and no verdict taken at `39d7620b` or at `8fc1bd41` carries over to
it (review finding `K-6`). The closure pass of the previous revision **moved no
blob at all** (section 4.5), and that is now history: `C2a` did move it
(`8fc1bd41...` / 3079 → `ef668c20...` / 3237), so the verdict is owed at the
**new** blob, and the declarations of section 3 are what it is owed against. No
closure in this note, and neither of the two redaction closures recorded in
section 5, may be read as an approval (section 4.7).

## 2. The tasks and their notes

Each row is one landing on `task/acpgen-v2.3.0`, in landed order; the second row
records the four commits that predate the plan and were ratified as presence
(`O-1`), so it carries no landing commit of this plan. The note is the task's own
record; this note cites it rather than restating it.

The table has **five kinds of row**, and the count of each is a derivation, each
emitted at a named revision and never against `HEAD` (`N-7`):

| Kind | Rows | Landings | Derivation |
| --- | --- | --- | --- |
| **plan task** — one row per plan §3 task row, with the commits that carry it | `T0`…`T11`, 18 task rows | **20** | `git rev-list --count e26062a..2c957dd` → `20`: two rows carry two commits (`T1a` = `324b7b9` + `fed055d`, `T10b` = `64effed` + `a1ac68c`), and `2c957dd` closes the design pair's residue |
| **review record** — the independent acceptance and security review's three passes | 2 | **3** | `git log --oneline --grep='docs(review)'` → `3` (`3a9a07f`, `1fae4ea`, `0563aa0`) |
| **record** — governance profile landings that belong to no plan task | 1 | **2** | `git log --oneline e26062a..17f18a4 \| grep -c 'delivery-first'` → `2` (`4621a3f`, `b593ac1`) |
| **implement** — the landings of the two implement passes | 2 | **5** | previous pass, **three** commits: `d876aec` (landing A), `135cc4b` (landing B, the re-pin) and `5f6e1cb` (the release rows); this pass, **two**: `406c238` (the two closures by code and the `--raw` gate) and `dea977e`, the landing that carried the previous revision of this note |
| **closure pass** — the plan-review revisions and the seven landings of the v1.17 closure pass | 1 | **16** | `git rev-list --count e26062a..17f18a4` → `46` minus `git rev-list --count e26062a..dea977e` → `30` = **16**: four landings after the note's own (`290df3d`, `a2ff52a`, `e904c56`, `064e2bb`), five plan-review revisions (`f15564a`, `579dff4`, `9f42713`, `5bee32a`, `3fcf7ef`) and the seven of `C1b`…`C7`, classified per commit in [the closure note](acpgen-v2.3.0-closure.md) section 2 |
| **total** | | **46** | `git rev-list --count e26062a..17f18a4` → `46` at `17f18a4`, and `20 + 3 + 2 + 5 + 16 = 46`. The previous revision typed `30` at its own landing; a commit cannot state itself, so the total is now emitted at the parent of the landing that carries this revision |

The `T0` absorbed-commit row's four commits (`69902f5`, `a116679`, `61a24be`,
`37e826e`) predate `e26062a` and are outside that range on purpose: they were
ratified as presence, not landed by this plan.

**Files that landed outside the owned set a plan row declares** (review finding
`V-12`, re-measured with `git log --diff-filter=A --format=%h -1 -- <file>` and
`git log --format=%h -- <file>`): `tests/test_design_checklist.py` (added by
`3d9d16f`, touched by `2805180` and `a1ac68c`), `tests/test_design_asbuilt.py`
(`64effed`), `tests/support/goldens.py` (`30482db`, not the builder `T3`
declares), `docs/design/interaction-guidelines.md` (added by `3d9d16f`, then
**edited** by `2805180`), `docs/tasks/hub-key-uniqueness.md` (added by `0794e92`,
then **edited** by `fc5fc24`), and the `T9` landing `8a4158c` itself, which
`git show --name-only --format='' 8a4158c | sed '/^$/d' | wc -l` → `13` files,
six of them published notes (`A2.md`, `B-L1a.md`, `L0.md`, `L3.md`, `L5.md`,
`S1.md`) where plan §3 says "the two". Every ordering the plan declares rigid is
respected; what slips is file ownership, and it is recorded rather than
retro-fitted, because the plan is the operator's text.

**The closure pass's seven landings are recorded per commit, with a reservation
column (`N-11`).** This table classifies by kind; the closure pass needed one row
per commit, because a bypass of a non-critical issue requires a recorded
reservation (owner and reopen condition) and there is no machine-readable
reservation in `v2.3.0` (`D-10`), so the record has to name, per landing, whether
one was taken. That table is
[the closure note](acpgen-v2.3.0-closure.md) section 2: `C1b`, `C1`, `C2a` (with
`C2d` and `C2c` graded as one specification landing), `C2b`, `C2e` (evidence, no
commit), `C7` and this pass's own landing, each with its paths, its kind and its
reservation cell. No landing of this pass took a bypass.

| Task | Subject | Note | Landing |
| --- | --- | --- | --- |
| `T0` | Governance: `spec_specialist` registered at four sites, Part C owner, blob-pin rule, enumerated `IT-1`…`IT-11` | [plan-hygiene.md](plan-hygiene.md) | `fecd5ed` |
| `T0` | The absorbed commits, ratified as presence (`O-1`) — plan §1.3 calls them "three" while the absorbing record and this landing cell name four SHAs; the discrepancy is recorded, not resolved here, and it changes no count in this note | [absorbed-commit-a116679.md](absorbed-commit-a116679.md) | `69902f5`, `a116679`, `61a24be`, `37e826e` |
| `T1a` | Authority switch, commit 1: one path constant, amended seam clause, three path constants, two operator messages | [spec-authority.md](spec-authority.md) | `324b7b9` |
| `T1a` | Commit 2: `spec/acpgen.spec` retired, uniqueness control enabled | [spec-authority.md](spec-authority.md) | `fed055d` |
| `T10a` | Design intent for the five operator surfaces | [design-intent.md](design-intent.md) | `3d9d16f` |
| `T1b-1` | Closed label set, identifier assignment, Part C pointer, English translation of `spec/monitoring.spec` | [spec-truthup-labels.md](spec-truthup-labels.md) | `b2bfd7f` |
| `T1b-1a` | Part B section 7's `select` norm, before the prompt exists | [spec-truthup-select.md](spec-truthup-select.md) | `2805180` |
| `T2` + `T3` | One renderer for four surfaces, frozen format table, stored-not-captured evidence | [transcript-renderer.md](transcript-renderer.md), [transcript-evidence.md](transcript-evidence.md) | `9ebf554` |
| `T5` | `acpgen gui`, `/about`, the dispatch assertion | [L7.md](L7.md) | `8f7dca8` |
| `T6` | `select --interactive` | [select-interactive.md](select-interactive.md) | `6f8a69c` |
| `T4` + `T7` | Five generator defects, one golden regeneration, `--target all` closure | [sql-golden-defects.md](sql-golden-defects.md), [generate-target-all.md](generate-target-all.md) | `30482db` |
| `T2b` | Free-text redaction detector, two closed sets | [transcript-reader-redaction.md](transcript-reader-redaction.md) | `7a26ca7` |
| `T8` | `DB-16` hub and link uniqueness ruling | [hub-key-uniqueness.md](hub-key-uniqueness.md) | `0794e92` |
| `T10b` | As-built record, committed demo, hands-on review | [docs/design/as-built/](../design/as-built/index.md), [docs/design/review.md](../design/review.md) | `64effed`, correction `a1ac68c` |
| `T10a` + `T10b` | Design corpus closed to the shipped state: the residue of both design tasks, recorded nowhere before this note recorded it (review finding `V-5`) | [docs/design/](../design/README.md) | `2c957dd` |
| `T2c` | Default-deny spawn env, run-scoped display grant, defined refusal | [sandbox-env.md](sandbox-env.md) | `bd20f50` |
| `T1b-2` | Code-dependent text, coupling rule, component `1.15.0` | [spec-truthup-format.md](spec-truthup-format.md) | `fc5fc24` |
| `T1b-3` | Component-version agreement test, four planted violations | [component-version-agreement.md](component-version-agreement.md) | `a70dadd` |
| `T11` | Reviewed-blob pin and the key-set agreement | [spec-blob-pin.md](spec-blob-pin.md) | `313f19a` |
| `T9` | This note, the changelog, the version document, the in-place corrections | this file, [../releases/v2.3.0.md](../releases/v2.3.0.md) | `8a4158c` (first landing), and this landing |
| **record** | Acceptance and security review, first pass (`tester` session 1 and `itso` session 1, at `2c957dd`), with the reconciliation of that pass | [acpgen-v2.3.0-review.md](acpgen-v2.3.0-review.md) | `3a9a07f` |
| **record** | The same record's second pass (`tester` session 2 and `itso` session 2, at `3a9a07f`), the operator's five answers, the consolidated blocking set `K-1`…`K-7` and the decision `NOT ACCEPTED` / withheld | [acpgen-v2.3.0-review.md](acpgen-v2.3.0-review.md) | `1fae4ea` |
| **record** | Governance profile: the delivery-first rule 7 with a 6 h dev threshold (`agents/team_lead.md`), then the delivery-first thresholds per environment (6 h dev, 24 h prod) | [../../agents/team_lead.md](../../agents/team_lead.md) | `4621a3f`, `b593ac1` |
| **implement** | Implement pass, landing A: `K-1`, `K-2`, `K-3`, `K-4` closed, plus the non-blocking `V-6`, `V-11` and `S-7` corrections | this file sections 4.3, 4.6 and 6; [dependency-lock.md](dependency-lock.md), [../dependency-advisories.md](../dependency-advisories.md) | `d876aec` |
| **implement** | Implement pass, landing B: the re-pin of the reviewed blob to the write landing A carried, and `### 16.8` enumerated in `DECLARED_HEADINGS` | [spec-blob-pin.md](spec-blob-pin.md) §5; this file section 4.5 | `135cc4b` |
| **implement** | Implement pass, landing C: the release rows `K-5`, `K-7` and the `V-` set, in this note and in the version document — the third landing of that pass, which an earlier revision of the table above counted as two (`N-7`) | this file, [../releases/v2.3.0.md](../releases/v2.3.0.md) | `5f6e1cb` |
| **implement** | Closure pass (this revision's code and tests): `BLK-REDACT-OPEN-KEYS` closed by `transcripts.is_secret_key`, `BLK-REDACT-PROSE-VALUE` closed by the letters-only rule of `looks_like_credential`, and `--raw` re-redacted through `redact()`; the two test modules re-scoped with withdrawn-rule controls | this file sections 3.6, 4.1 and 4.7; [transcript-reader-redaction.md](transcript-reader-redaction.md) §4; [spec-blob-pin.md](spec-blob-pin.md) §3 | `406c238` |

## 3. How to try each capability

Run everything from the repository root with the repository interpreter
(`.venv/Scripts/python.exe` on Windows, `.\.venv\Scripts\python.exe` in
PowerShell). The expected output below is the measured output on the host named
in the header, not a description of it.

### 3.1 The two version commands

```text
$ .venv/Scripts/python.exe -B -m acpgen --version
acpgen 2.3.0
$ .venv/Scripts/python.exe -B -m orchestration --version
python.exe -m orchestration 1.17.0
```

### 3.2 One command replays every shipped surface

The committed demo is the shortest path through everything in section 1 that has
a console or wire surface:

```text
$ .venv/Scripts/python.exe -B docs/design/demo/demo.py
demo: captured 17 files in <temporary directory>
demo: validate/generate refusal parity: identical
demo: four renderer surfaces at width 80: byte-identical
diff against docs/design/demo/expected: empty
```

Exit code `0` only when the recursive diff against
[docs/design/demo/expected/](../design/demo/expected/) is empty. `--keep DIR`
keeps the tree so a reviewer can run `diff -r` by hand. The demo touches no
`conn.yaml`, no database and no live session: its input is synthetic.

### 3.3 The loopback front end (`acpgen gui`, task `T5`)

```text
$ .venv/Scripts/python.exe -B -m acpgen gui --port 8791
Serving http://127.0.0.1:8791/?token=<32 hex characters>
Stop it with the interrupt key (Ctrl+C) in this terminal.
```

Open the printed URL in a browser: `/` is the front page, `/about` carries the
application name, the imported `__version__` and the constructor line. A request
without the token answers 403, an unknown path with the token answers 404, and a
wrong method answers 405 with `Allow: GET, HEAD`. `--port 70000` exits 2 with
`Error: --port must be between 1 and 65535; got 70000`. The command is not a
console step: the ACP allowlist excludes `gui`.

### 3.4 The selection prompt (`select --interactive`, task `T6`)

In a workspace holding `acp_model.yaml` and `metadata/`:

```text
$ .venv/Scripts/python.exe -B -m acpgen select --interactive
pattern:
3 of 3 rows match; row 1 is PRODUCT.

name                        columns  rows      status
PRODUCT                     5        -         new
CUSTOMER_V                  7        1200      changed
ORDER_LINE_V                8        48321     already-modelled

selected (2): CUSTOMER_V, ORDER_LINE_V
keys: text narrows, Backspace deletes, Up and Down move
Tab selects or deselects the row under the cursor
Enter writes acp_model.yaml, Esc cancels.
3 object listed, 2 selected, 1 new, 1 changed.
```

Typing narrows the list; `Tab` toggles the row under the cursor; `Enter` writes
`tables[].selected` into `acp_model.yaml`; `Esc` prints `No selection written.`
The frames above are compressed from the demo's four captured frames; the
byte-exact capture is
[docs/design/demo/expected/01-select-prompt.txt](../design/demo/expected/01-select-prompt.txt)
and the prompt redraws in place rather than appending.
Without a terminal the command refuses before reading a byte:

```text
$ .venv/Scripts/python.exe -B -m acpgen select --interactive < /dev/null
Error: this command needs a terminal; run it without --interactive
```

The exact strings are frozen by Part B section 7 `R-A-11`; the byte-identical
wireframe is [docs/design/as-built/select-prompt.md](../design/as-built/select-prompt.md).

### 3.5 The generation tree and its dry run (tasks `T4`, `T7`, `L5`)

In a workspace holding `acp_model.yaml` and `metadata/`, with no `conn.yaml`. The
figures below are the **model** `tests/fixtures/models/acp_model.yaml` with
`tests/fixtures/metadata`, copied into a scratch directory, measured at
`135cc4b` on win64 CPython 3.14.7 (2026-12-05 UTC); the committed demo's own
model yields different counts (`17 files` captured, section 3.2), so the model is
part of every figure here and never implied:

```text
$ .venv/Scripts/python.exe -B -m acpgen generate --target all
PHASE  ARTIFACT                        OBJECT
ddl    ddl/00_control.sql              RDV_LOAD_CONTROL
...
odt    odt/deploy.py                   DEPLOY
meta   manifest.json                   manifest
Generated 24 files in out for 1 hub, 1 link, 4 satellites.

$ .venv/Scripts/python.exe -B -c "import json;print(sorted({e['phase'] for e in json.load(open('out/manifest.json'))['objects']}))"
['ddl', 'load', 'odt']

$ .venv/Scripts/python.exe -B -m acpgen deploy --dry-run
Plan from out/manifest.json: entry point odt/deploy.py, 9 ODT steps.
...
Dry run: 9 ODT steps, 26 artifacts verified, nothing written.
```

A model the generator cannot build is refused with one coded line, identically
by `validate` and `generate`, for example the line the committed captures carry:

```text
$ cat docs/design/demo/expected/07-refusal-satellite-no-attribute.validate.err \
      docs/design/demo/expected/08-refusal-satellite-no-attribute.generate.err
Error: acp_model.yaml: satellite SAT_ORDER_PRODUCT_LINE has no attribute column
Error: acp_model.yaml: satellite SAT_ORDER_PRODUCT_LINE has no attribute column
```

The object is `SAT_ORDER_PRODUCT_LINE`, because that is the satellite the demo's
own mutation empties (`docs/design/demo/demo.py`'s `MODEL_SATELLITE_NO_ATTRIBUTE`
replaces `columns: [QUANTITY, UNIT_PRICE]` with `columns: []`). An earlier
revision of this sentence quoted `SAT_CUSTOMER_CDC` beside that citation: the
string was right, the citation was not, and the example is now anchored to the
capture rather than to memory (review finding `V-7`). Both commands exit 1 — the
committed `docs/design/demo/expected/00-exit-codes.txt` records
`07-refusal-satellite-no-attribute.validate exit=1` and
`08-refusal-satellite-no-attribute.generate exit=1` — and the demo reports
`validate/generate refusal parity: identical`. That the rejected run writes no
`out/` is the review's measurement, **not re-measured in this pass**; and my
probes on the fixture model did not reproduce the refusal at all: emptying that
model's satellite `columns` was accepted by `validate`
(`acp_model.yaml is consistent`, exit 0) and generated `24 files`. The refusal is
therefore a property of the demo's model, not of `columns: []` in general, and
the captures are the only place its text is evidence.

**Publication is atomic on a first publication only** (review finding `V-8`).
Measured at `135cc4b`, in the same scratch workspace: after a successful
`generate --target all`, I added `out/STRAY.txt` and `out/ddl/STALE.sql` and ran
the same command again. `out/ddl/STALE.sql` was **pruned** and `out/STRAY.txt`
**survived**: a file whose path no phase names is not removed, because the re-run
prunes per phase and replaces the others rather than swapping the whole tree in
one `os.replace`. An operator who needs the one-publication guarantee publishes
into a directory that does not exist yet, or reads the tree as "the three phases
plus whatever else was already there".

The dry run is the offline half of section 15.8 only; the objects it would
create on a real instance stay `blocked (BLK-ODT-07)`.

### 3.6 A readable, redacted transcript (tasks `T2`, `T2b`, `T3`)

```text
$ .venv/Scripts/python.exe -B -m orchestration transcript RUN_ID STEP [--attempt N] [--last N]
$ .venv/Scripts/python.exe -B -m orchestration transcript RUN_ID STEP --follow
```

One line per record under one label of the closed set (`PROMPT`, `AGENT`,
`THOUGHT`, `TOOL`, `PERMISSION`, `USAGE`, `STATUS`, `UPDATE`, `ERROR`, `WARN`,
`RAW`); `--raw` prints the stored redacted JSONL unchanged for a file the current
writer produced — and for any other file it masks as it prints, because the raw
branch passes every record through `redact()` before `json.dumps` (section 4.7).
The width is 80 for
`transcript`, `--follow` and the MCP tool and the pane's column count for the
GUI; only free text is dropped, never a timestamp, a label, a status word or an
`id=`. On the committed fixture two lines exceed 80 columns because they carry
those tokens:

```text
$ awk 'length($0) > 80' docs/design/demo/expected/12-render-transcript.txt
 14:10:43 <- session/update  TOOL [in_progress] execute Starting team_lead -- first output line
 14:10:43 <- session/update  USAGE used=55245/400000 prompt=529440 completion=9549 cached=478080 total=538989
```

A secret-shaped value is masked at capture and at read time as
`key: ***REDACTED***`; a stored `command` keeps the argv form `***`. Since the
implement pass, an argv array is masked **by position** as well as by shape
(`K-1`), and `set-cookie:` is masked in text because the closed key set carries
`cookie` (`K-2`). Measured at `406c238` on win64 CPython 3.14.7 through the
module's own entry points:

```pycon
>>> from orchestration import transcripts as t
>>> len(t.SECRET_KEYS)
9
>>> t.redact(["deploy", "--password", "hunter2"])
['deploy', '--password', '***REDACTED***']
>>> t.redact(["deploy", "--db-password", "hunter2"])
['deploy', '--db-password', '***REDACTED***']
>>> t.redact_text("set-cookie: session=opaque")
'set-cookie: ***REDACTED***'
>>> t.redact({"set-cookie": "opaque"})
{'set-cookie': '***REDACTED***'}
>>> t.redact({"session": "opaque", "tableName": "T"})
{'session': 'opaque', 'tableName': 'T'}
```

The last two lines are the closure, measured on the module's own entry points at
`406c238` on win64 CPython 3.14.7: the dict-key stage is `is_secret_key()`, a
full match of the **same** derived alternation the text stage builds from the
authority's nine names, so `-` normalises to `_` and a prefix is reached — the
hyphen-family dict key masks exactly as the same name in a text line does, while
a name outside the family (no closed name, no shape) stays readable. What closes
it, and the two answers that scoped the pass, are section 4.7.

**One scope of the closed set, stated rather than discovered later (`N-5`).**
The norm closes nine **key names** and sanctions only the `--`/`-` flag form, so
a flag spelling outside that set stays readable by design, measured
`["deploy", "--pwd", "hunter2"]`, `["deploy", "-P", "hunter2"]` and
`["deploy", "/password", "hunter2"]` — all three keep the value. That is the
closed set's own scope and not a new residue, and it carries no new `BLK-` code.

The frozen format table and the per-shape evidence are
[transcript-renderer.md](transcript-renderer.md) section 4,
[transcript-reader-redaction.md](transcript-reader-redaction.md), and the argv
fixtures are section 4.3's `ArgvArrayTest` row.

### 3.7 A sandbox run with a display (`T2c`)

```text
$ .venv/Scripts/python.exe -B -m orchestration sandbox run NAME "REQUEST"
$ DISPLAY=example.invalid:0 .venv/Scripts/python.exe -B -m orchestration sandbox run NAME "REQUEST"
Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.
```

The child's environment is the eleven-name allowlist
(`python -c "from orchestration import sandbox; print(len(sandbox.ENV_ALLOWLIST))"`
→ `11` at `135cc4b`) plus the grant; nothing else is inherited, and the grant is
deleted when the run ends. The child's **working directory** is a second, separate
contract, and it now matches the norm: the start call site resolves
`store.sandbox_for_run(run_id)` once and hands the backend
`sandbox.resolve_contained(workspace, row["path"])` for a sandbox run and the
console workspace otherwise (`orchestration/__main__.py`, the `with backend(...)`
call). Evidence: [sandbox-env.md](sandbox-env.md) section 2 and section 3, the
seam test `tests/test_orchestration_sandbox.py::StartCallSiteTests`, and the
child's own recorded `cwd` in `ChildWorkingDirectoryTests` — one sandbox run and
one ordinary run (section 4.3).

## 4. Verification evidence

### 4.1 The acceptance run

**Corrected at the v1.17 landing, 2026-12-07 UTC.** The figure this section was
written with — `Ran 1337 tests … FAILED (failures=1, skipped=11)` at `406c238` —
is kept below as the **pre-landing record** of that commit, because it is what the
one failure was measured on. The tree's current figure is the landing's, and the
suite is green on win64 with the same eleven declared skips:

```text
$ cd /mnt/c/DEV/AcpGenerator/tests
$ ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
...
Ran 1400 tests in 57.878s

OK (skipped=11)
```

Model of the current figure: win64 CPython 3.14.7 (`MSC v.1944 64-bit`,
`Windows-11-10.0.26300-SP0`), sqlite 3.50.4, repository `.venv`, at `17f18a4`,
2026-12-07 UTC, exit **0**, tree clean. This is a `tests/`-tree count and never a
Part A section 12 count (`R-A-08`), and it is **win64 only**: "suite green" is
never written here without that qualifier. The delta from `1337` is `63` tests:
**6** in `tests/test_orchestration_monitoring_gui.py`, **32** in
`tests/test_orchestration_phase.py` and **19** in
`tests/test_orchestration_phase_migration.py` (measured with
`loadTestsFromName` over each module and a suite walk), plus a derived **6** in the
two modules the landings extended. The one failure is gone because `C1` landed
the composition it asserted — see the row's disposition below.

```text
$ cd /mnt/c/DEV/AcpGenerator/tests
$ ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
…
Ran 1337 tests

FAILED (failures=1, skipped=11)
```

**Model of that figure:** win64 CPython 3.14.7 (`MSC v.1944 64-bit`,
`Windows-11-10.0.26300-SP0`), repository `.venv`, at commit `406c238`,
2026-12-06 UTC, exit 1. The counts and the outcome are the summary line's; its
duration is elided because it is machine-dependent and part of no claim — two runs
of this same tree printed `52.698s` and `68.034s`. The run is quoted
**unchanged, not smoothed**: that tree was **not green**, it carried one failure,
and the failure was not the previous pass's to repair — it is repaired now, by
`C1`, and the row below says how.

| Field | Value |
| --- | --- |
| Failing test | `test_acpgen_gui.PageStructureTests.test_the_constructor_line_is_byte_identical_to_the_authority` |
| What it asserts | `acpgen/gui.py::CONSTRUCTOR_LINE` is byte-identical to the constructor literal of the authority |
| Why it reddens | commit `406c238` — an **external, out-of-plan edit landed in this worktree by the operator's own session** — changed `CONSTRUCTOR_LINE` in `acpgen/gui.py` and `CONSTRUCTOR` in `orchestration/monitoring_gui.py` from the authority's literal `Constructor: FPS Mobility and Transports - DBBI` to `Constructor: MC config`, with **no spec write** |
| This pass's relation to it | **outside this pass's scope and unchanged by it**: no file of the closure pass touches either constructor literal, and the pass neither repairs it nor re-pins the authority to match it |
| Disposition | **resolved by `C1`**, which landed the composition so both surfaces agree with the authority again and added `tests/test_orchestration_monitoring_gui.py`; the operator's two options (revert the literals, or write the authority and take the re-pin and the fresh ITSO review) were never needed. The `406c238` literals are history: the two constants read `FPS Mobility and Transports - DBBI` again (`acpgen/gui.py:55`, `orchestration/monitoring_gui.py:18`), and the four constructor assertions of that module plus its two mutant-copy controls (6 tests) are what keeps them composed from one source |

**The targeted runs, still named rather than implied.** A whole-suite figure
cannot show which module covers the code a pass changed, so the module-level runs
stay the evidence of the previous pass and each covers the code it touched (same
host, same tree, 2026-12-06 UTC):

```text
$ cd /mnt/c/DEV/AcpGenerator/tests
$ ../.venv/Scripts/python.exe -B -m unittest test_orchestration_redaction test_orchestration_transcripts
Ran 100 tests in 1.134s
OK
$ ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin
Ran 26 tests in 0.073s
OK
```

`1337` is `1325` plus the twelve tests this pass adds: **ten** in
`tests/test_orchestration_redaction.py` (`DictKeyFamilyTest` 4,
`BareSchemeLettersOnlyTest` 4, `RawSurfaceRedactsTest` 2, with `ResidueTest` →
`ClosedResidueTest` keeping its 2) and **two** in `tests/test_spec_blob_pin.py`
(24 → 26), which is why `Ran 1325` in an earlier revision of this section is a
different tree and not a contradiction. The redaction module now counts **43**
tests (`../.venv/Scripts/python.exe -B -m unittest test_orchestration_redaction`
→ `Ran 43 tests`, `OK`), and the transcripts module **57**.

**The acceptance run is not a green-suite claim in the abstract, and a green one
is not a verdict.** An earlier revision of this section printed `Ran 1325 tests …
OK (skipped=11)`; that figure belonged to `135cc4b` and is superseded here, not
deleted, because the difference is exactly the failure that landed after it. A
suite figure is valid on this host only — "suite green" never stands alone: it is
"green on **win64 only**", because the POSIX run is a cross-check that does not
exist and its fixture defect is `BLK-POSIX-FIXTURE` (section 5). At `17f18a4` the
tree **is** green on this host (the figure at the head of this section), and that
says nothing about Part A's section 12 list, about a security verdict, or about
any host but this one.

The same tree collects under `pytest` at the same count. Measured at `17f18a4`,
win64 CPython 3.14.7, 2026-12-07 UTC:

```text
$ python -B -m pytest tests --collect-only -q
1400 tests collected in 0.30s
```

**The eleven skips, by test id** (measured: the `-v` run's `skipped '…'` lines,
win64 CPython 3.14.7 at `406c238`; the set is unchanged by this pass). The set is
declared and asserted by set
equality in `tests/test_orchestration_transcripts.py` against `SKIPPED_TESTS`
with an un-skip control, and the declared reasons are `3`:

| Reason (declared) | Ids | Test ids |
| --- | --- | --- |
| `the pty harness needs a POSIX pseudo-terminal` | 6 | `test_achat_confirm.ConfirmationOnATerminalTests.test_a_negative_or_empty_answer_cancels_identically_for_every_verb`, `…test_yes_applies_a_retry_and_audits_the_ordinal_it_created`, `…test_yes_applies_the_stop_after_the_scope_was_echoed`, `test_achat_confirm.InteractiveGateTests.test_a_terminal_on_stdout_only_is_not_enough`, `…test_rotation_refuses_confirm_on_a_terminal_too`, `test_achat_token_surface.TokenChannelTests.test_stop_with_a_valid_token_on_a_terminal_never_prompts` |
| `a Windows interpreter cannot deny read access to a 0000 file` | 1 | `test_achat_exitcodes.UnreadableStoreTests.test_a_mode_zero_database_is_one_error_line` |
| `a Windows interpreter carries no POSIX owner-only mode` | 4 | `test_achat_state.PermissionTests.test_a_root_that_cannot_be_probed_is_unmeasured`, `…test_a_transcript_that_grants_group_access_is_degraded`, `…test_an_absent_root_is_unmeasured`, `…test_an_owner_only_root_is_enforced` |

The last four are the skipped half of the at-rest permission control of `IT-3`:
they are skipped on win64 by platform, which is why no non-skipped test asserts
`PERMISSIONS_ENFORCED` there — and why the one non-skipped `PermissionTests`
assertion is not evidence either (section 5, review finding `S-6`).

**How strong that set-equality assertion is** (review finding `V-9`, re-measured
here). `_skip_reason()` in `tests/test_orchestration_transcripts.py` reads
`__unittest_skip__` at **load time**, which is what a `@unittest.skip*` marker
sets; a test that calls `self.skipTest(...)` inside its body moves the run's
`skipped=` numeral **without reddening the set**, and no test compares the
run's summary numeral with `DECLARED_SKIP_COUNT` — that constant is compared with
the length of the declared frozenset, not with a run. Measured at `135cc4b`:
`grep -rn 'DECLARED_SKIP_COUNT' tests/*.py | wc -l` → `4` lines, all inside
`tests/test_orchestration_transcripts.py`: the constant `DECLARED_SKIP_COUNT = 11`
and three comparisons, each against the **declared** set (its length, its
distinct ids, and a filtered candidate list), never against a run's summary
numeral. So the composition table above is the evidence for this run's eleven,
and the module's own declared set is a **marker pin**, not a check on the run.

### 4.2 The runnable render of the release

`docs/design/demo/demo.py` replays seventeen captured files and diffs them
against the committed tree. Measured at `135cc4b` on win64 CPython 3.14.7
(2026-12-05 UTC), exit 0:

```text
demo: captured 17 files in <temporary directory>
demo: validate/generate refusal parity: identical
demo: four renderer surfaces at width 80: byte-identical
diff against docs/design/demo/expected: empty
```

It is a check that can fail: one changed byte in any captured file reddens it,
and `tests/test_design_asbuilt.py` compares the as-built fences against the same
sources.

### 4.3 The planted-control discipline

Every control this release added is demonstrated fail-able. A green assertion
nobody has seen red is not evidence.

| Control | Where | What must redden it |
| --- | --- | --- |
| Authority uniqueness | `tests/test_spec_authority.py` | a second `Version` row planted in a temporary copy of `spec/` |
| Label set and identifiers | `tests/test_spec_truthup.py` | deleting the supersession sentence; restoring the old `_render_item` branch |
| Component agreement | `tests/test_orchestration_component_version.py` | four planted violations: cell bumped alone, module left alone, §16.12 left alone, a duplicated `Component version` row (locator cardinality) |
| Reviewed blob and key set | `tests/test_spec_blob_pin.py` | an **absent** declared heading, a declared heading **at another section number**, a heading **renamed or reworded**, a duplicated one, and a key the detector drops or masks beyond the authority's list — but **not** a novel-title security heading: the collection only claims declared prefixes, so a new `## 21. Secrets and credentials` moves the blob and nothing else (`V-10`, `S-11`; re-measured below) |
| Renderer shapes | `tests/test_orchestration_transcripts.py` | a fixture carrying ESC and BEL; a reset path that stops redacting; the skip set with one test un-skipped |
| Redaction shapes | `tests/test_orchestration_redaction.py` | one positive and one prose negative per shape, red before green; `ArgvArrayTest` adds one fixture per flag spelling (`--password`, `-password`, `--password=`, `--db-password`, `--api-key`), one prose negative, a red-before-green control, the writer's own stored file, and every read surface (`--raw`, CLI pretty, MCP, GUI tail); since the closure pass `DictKeyFamilyTest` (4), `BareSchemeLettersOnlyTest` (4), `RawSurfaceRedactsTest` (2) and `ClosedResidueTest` (2) each carry a **withdrawn-rule control** — the exact-membership key stage, the guard without the letters-only rule, a pre-fix artifact and the old residue fixtures — so the closure is what the assertion measures, not the fixture |
| The closed key set as a name family | `tests/test_spec_blob_pin.py` | `test_the_detector_masks_every_authority_name_and_no_decoy` plus `test_each_authority_name_masks_in_its_hyphenated_and_prefixed_spellings` and a control that the withdrawn exact-membership stage reddens on those spellings (`assertNotIn` on `SECRET_KEYS`); a decoy must name no closed name at all, which is why `DECOY_NAMES` lost `auth_token` and gained `session` (section 4.7, [spec-blob-pin.md](spec-blob-pin.md) §3) |
| Sandbox environment | `tests/test_orchestration_sandbox.py`, `tests/test_orchestration_state.py` | a display variable back in the static allowlist; a child that inherits the console environment; the sentinel variable absent without a grant; and, since the implement pass, the **start call site** (`StartCallSiteTests`) and the child's own recorded `cwd` (`ChildWorkingDirectoryTests`: one sandbox run and one ordinary run) |
| GUI navigation and reflow proxy | `tests/test_acpgen_gui.py` | a deleted `nav` link (0), a duplicated one (2), an inline `style="width:960px"` |
| Selection keys | `tests/test_acpgen_selection.py` | a planted key the code rejects, and a code key section 7 omits |
| Generated SQL shape | `tests/test_acpgen_sql_validity.py` | a `.` before `(`, a `[` or `]`, a bare `None`/`True`/`False` in any generated `.sql` |
| Hub key list | `tests/test_acpgen_hub_uniqueness.py` | the golden DDL key list, the hash-key-only guard, the section 10.3 rule located by heading |
| Design derivative rule | `tests/test_design_checklist.py` | a row carrying both `blocked` and `met`; a page whose `Derived from:` locator resolves to no heading or to two |

**The blob control's real reach, re-measured** (`V-10`, `S-11`) at `135cc4b` on
win64 CPython 3.14.7, by calling the module's own helper on in-memory mutations
(`test_spec_blob_pin.heading_set_delta(documents)` returns
`(missing, stray, duplicated)`):

```pycon
>>> heading_set_delta(as_declared)                       # 8 declared rows, 8 found
([], [], [])
>>> heading_set_delta(appended_new_titles)               # "## 21. Secrets and credentials"
                                                         # and "## 5. Secrets at rest"
([], [], [])
>>> heading_set_delta(declared_prefix_at_16_5)           # a second "### 16.5 Guardrails…"
([], [('spec/acpgen_and_monitor.spec', 'C', '16.5', 'Guardrails and security')], [])
```

So `C12`'s "a stray one reddens" holds **only for a heading carrying a declared
prefix**: a new heading with a new title moves the sha256 and the line count and
nothing else. The sha256 pin still detects the write — which is why the re-pin
procedure, not the heading set, is the gate on a write (section 4.5).

**One stale numeral, closed in this pass.** `tests/test_spec_truthup.py` carried
a module docstring line that still said the eight key names while `R-A-03` carries
**nine**; the documentation task could not edit a test module, so it recorded the
line here (`:19`) with its owner. The `developer` writer closed it in the same
pass: `grep -n 'eight key names' tests/test_spec_truthup.py` → **0** hits,
`grep -n 'nine key names' tests/test_spec_truthup.py` → `1` hit at `:19`, and the
module's own assertions read the item.

### 4.4 The pins

| Pin | Value | Command |
| --- | --- | --- |
| Authority blob | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, 3237 lines — the pair is `8fc1bd41...` / 3079 before `C2a` | `sha256sum spec/acpgen_and_monitor.spec`; `wc -l spec/acpgen_and_monitor.spec` |
| Pinned commit of that blob | `5ce5d719807aa8fb9cb6a2a145de10dd456c1135` (`tests/test_spec_blob_pin.py`, set by landing `C2c`; the previous constant named `d876aec`) | `git rev-parse HEAD` at that landing; the test re-hashes `git show <PINNED_COMMIT>:spec/…` and the on-disk text, and requires both to equal the constant |
| Component spec | `spec/monitoring.spec`, `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, 127 lines — **unchanged** by the implement pass **and by `C2a`** | the same two commands |
| Component version | `orchestration.__version__` = `1.17.0`; Part B `Component version` = `2.3.0` | `python -m orchestration --version`; `python -m acpgen --version` |
| Release version | `v2.3.0` | `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` |

A pin detects **movement** of a blob; it is not a judgement of the text and not
a security verdict. The re-pin procedure is in
[AGENTS.md](../../AGENTS.md), "Specification custodianship and the blob pin".

### 4.5 The re-pin record the procedure requires

`AGENTS.md` and [spec-blob-pin.md](spec-blob-pin.md) §5 step 5 require the task
note to carry, for the write: `git rev-parse HEAD`, both sha256 values, both line
counts, and whether each blob differs from the previous pin. Measured on
2026-12-05 UTC, from `/mnt/c/DEV/AcpGenerator`:

```text
$ git rev-parse HEAD
135cc4b3941dfddda53823fdfa6f64def5893568
$ sha256sum spec/acpgen_and_monitor.spec spec/monitoring.spec
8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5  spec/acpgen_and_monitor.spec
8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac  spec/monitoring.spec
$ wc -l spec/acpgen_and_monitor.spec spec/monitoring.spec
  3079 spec/acpgen_and_monitor.spec
   127 spec/monitoring.spec
  3206 total
```

| Blob | Previous pin (`fc5fc24`) | This pin (`135cc4b`, text written at `d876aec`) | Differs? |
| --- | --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376`, 3074 lines | `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, 3079 lines | **yes**: `git diff --stat fc5fc24..HEAD -- spec/` → `1 file changed, 12 insertions(+), 7 deletions(-)` |
| `spec/monitoring.spec` | `8140ed22…`, 127 lines | `8140ed22…`, 127 lines | **no** |
| `git show fc5fc24:spec/acpgen_and_monitor.spec \| sha256sum` | `39d7620b…` — the old constant was true of the committed text, not only of a worktree | | |

The one spec write behind the move is the implement pass's: `R-A-03`'s key set
widened to nine names (`cookie` added), its cardinality word moved with the list,
the argv positional rule stated in the item, and `### 16.8` enumerated in
`DECLARED_HEADINGS` (`8` locators there now, `grep -c '^    (DOCUMENT_'
tests/test_spec_blob_pin.py` → `8`). **The verdict is owed at
`8fc1bd41`**: nothing taken at `39d7620b` carries over, and this record is a
movement record, not a review (section 6, `C9`, `C12`, `IT-10`; review finding
`K-6`).

**The closure pass re-did the procedure and re-pinned nothing.** Measured on
2026-12-06 UTC from `/mnt/c/DEV/AcpGenerator`:

```text
$ git rev-parse HEAD
406c23855eddd9a14cc7d1fe8af4900d56b13c51
$ sha256sum spec/acpgen_and_monitor.spec
8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5  spec/acpgen_and_monitor.spec
$ wc -l spec/acpgen_and_monitor.spec
3079 spec/acpgen_and_monitor.spec
$ git show HEAD:spec/acpgen_and_monitor.spec | sha256sum ; git show HEAD:spec/acpgen_and_monitor.spec | wc -l
8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5  -
3079
```

The worktree and the committed text agree on both measures, and `git status
--porcelain spec/` prints nothing: **the pin did not move, no `spec/` byte was
written, `PINNED_COMMIT` still names `d876aec`, and this pass therefore causes no
new ITSO re-review.** The verdict at `8fc1bd41` remains **owed** (`B-3`), and
nothing here may read as an approval: a pass that moves no blob is a pass that
grants no verdict either.

**The v1.17 landing did move it, once, and this is the pair.** `C2a` wrote the
authority and `C2c` re-pinned it; the procedure `AGENTS.md` requires is recorded
in full, with the gate verdict issued at the new blob, in
[spec-blob-pin.md](spec-blob-pin.md) §5, and the values are these (`git` plumbing,
host-independent, measured at `17f18a4`):

```text
$ git rev-parse HEAD                     # at C2a
5ce5d719807aa8fb9cb6a2a145de10dd456c1135
$ git show 5ce5d71:spec/acpgen_and_monitor.spec | sha256sum
ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f  -
$ git show 5ce5d71:spec/acpgen_and_monitor.spec | wc -l
3237
$ git show 5ce5d71:spec/monitoring.spec | sha256sum
8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac  -
$ git diff --stat f15564a..HEAD -- spec/
 spec/acpgen_and_monitor.spec | 204 ++++++++++++++++++++++++++++++++++++++-----
 1 file changed, 181 insertions(+), 23 deletions(-)
```

| Blob | Previous pin (`d876aec`, unchanged to `dd6ee4f`) | This pin (`C2a`, recorded by `C2c`) | Differs? |
| --- | --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | `8fc1bd41...`, 3079 lines | `ef668c20...`, 3237 lines | **yes**, one path, +181 / -23 |
| `spec/monitoring.spec` | `8140ed22...`, 127 lines | `8140ed22...`, 127 lines | **no** |

The verdict at the **new** blob is owed and is not this note's to issue (`C5`);
what this landing can state is that no `spec/` byte has been written since
`5ce5d71` (`git diff --name-only 5ce5d71..17f18a4 -- spec/` → no path), so the
blob the release ships is the blob the gate reviewed.

### 4.6 The lock and the advisory record

`K-4` of the review's blocking set. Measured at `135cc4b`:

```text
$ grep -c '^[a-z].*[<>=]' requirements.txt
2
$ grep -c '^[A-Za-z].*==' requirements.lock ; grep -c '^    --hash=sha256:' requirements.lock
8
8
$ grep -c '^[A-Za-z].*==' requirements-db.lock ; grep -c '^    --hash=sha256:' requirements-db.lock
5
5
```

- `requirements.txt` is the **input** and names the **two** direct requirements
  of `pyproject.toml` (`ruamel.yaml`, `pytest`); it is no longer one comment line.
- `requirements.lock` is the console and test closure: **eight** distributions
  (`colorama`, `iniconfig`, `packaging`, `pip`, `pluggy`, `Pygments`, `pytest`,
  `ruamel.yaml`), each with **one** `--hash=sha256:` pin. The editable VCS
  requirement is **removed**: an editable checkout is installed with
  `pip install -e .`, which pip cannot hash-pin.
- `requirements-db.lock` is the `db` extra: **five** distributions (`oracledb`
  4.0.2, `cryptography`, `cffi`, `pycparser`, `typing_extensions`), each with one
  pin. The `oracledb` question is decided, not left silent: the driver is in its
  own closure because the console, the offline path and the whole suite run
  without it.
- Both install under `pip install --require-hashes -r <lock>`, and a **tampered
  hash is refused** — measured by the developer in
  [dependency-lock.md](dependency-lock.md) §1, **not re-run in this pass** (this
  pass does not install packages).
- The consultation is committed and reworked: [../dependency-advisories.md](../dependency-advisories.md)
  now carries **all six** sources `agents/itso.md` §1 makes mandatory — NVD/CVE
  (CPE discovery plus a version-scoped query per CPE name, `2026-12-06T01:15:12Z`
  to `01:17:30Z`), GitHub Advisory Database (2026-12-05T23:41:28Z, re-run
  2026-12-06), OSV (2026-12-05T23:34:15Z, re-run 2026-12-06), CISA KEV
  (`catalogVersion 2026.12.04`, 2026-12-05T23:41:37Z, re-checked by identifier
  2026-12-06), vendor advisories (Oracle `01:17:51Z`, python-oracledb
  `01:17:52Z`, PSF, PyCA, MSRC) and EPSS (scores dated 2026-12-04) — each with its
  feed, a UTC stamp and a control. The **zero-advisory headline is withdrawn**
  (review finding `B-1`): NVD answers **1**, `CVE-2018-20225` on `pip` 26.2.1,
  disputed, CVSS v3.1 7.8, no fix version, `--extra-index-url` precondition, and
  the hash gate of both locks as the mitigation. `13` is the sum of the two
  closures, `8 + 5`; the record's own greps are
  `grep -c 'NVD\|EPSS' docs/dependency-advisories.md` → `19` and
  `grep -c 'zero advisories' docs/dependency-advisories.md` → `1`, the single hit
  being the withdrawn headline quoted as withdrawn. The record is a
  **consultation**, not a security verdict: the ITSO's assessment of `IT-11` is
  outstanding (section 6).

**The stale count of `V-14`, re-run.** The note's `IT-11` evidence used to say
that a grep for the advisory vocabulary returned "the plan, two task notes stating
the requirement and this note". Re-run at `135cc4b` on 2026-12-05 (UTC) and again
at `406c238` on 2026-12-06 (UTC), with the same answer both times:

```text
$ grep -rl 'OSV\|GHSA\|advisory' docs | wc -l
9
```

`9` files: `docs/README.md`, `docs/dependency-advisories.md` (the record itself),
`docs/plans/acpgen-and-monitor-plan.md`, `docs/plans/acpgen-plan.md`,
`docs/releases/v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-review.md`,
`docs/tasks/acpgen-v2.3.0.md` (this note), `docs/tasks/dependency-lock.md` and
`docs/tasks/plan-hygiene.md`. The conclusion the old sentence drew is unchanged
and now has a record behind it; the count itself is a **moving target**, because
other writers edit `docs/` in the same pass (an earlier revision listed
`docs/README.md` and `docs/tasks/transcript-reader-redaction.md` as modified while
*that* revision was being written, neither of them by this task; at this
revision's measurement the modified files were the two test modules that carry
the closures and this revision's own seven documentation files), so it is quoted with
its command and its moment rather than as a fact about the repository.

### 4.7 The implement pass of this revision: what closes the residues, and the state it leaves

**The operator's two answers scope this pass, and they are recorded as decisions,
not as preferences.** (1) **Close both redaction residues by code** — by the
detector, not by a register entry. (2) **Accept the two governance landings
`4621a3f` and `b593ac1` on this branch as a governance landing.** Review finding
`N-11` asked whose call the two `agents/team_lead.md` commits were, since no plan
§3 row owns that file; the operator's answer **closes `N-11` by that decision**,
and the pair stays what section 2 records it as: the `record` row, not an
unowned edit and not a plan task.

**What closes each residue, in one line each, with the link to its record.**
`BLK-REDACT-OPEN-KEYS`: the dict-key stage is `transcripts.is_secret_key(name)`, a
fullmatch of the **same** derived alternation the text stage builds from the
authority's nine names, so `-` normalises to `_` and a prefix is reached —
`{"client-secret", "set-cookie", "X-Api-Key", "client_secret",
"my_client_secret", "proxy-authorization"}` all mask and `{"session",
"tableName", "private_key"}` all stay readable. `BLK-REDACT-PROSE-VALUE`: a
letters-only token of **8** characters or more masks when it carries an uppercase
letter after position 0 **or** a run of **4+** consecutive consonants, so
`Basic dXNlcjpwYXNz` masks, `Basic dXNlcjpwYXNzMQ==` stays masked, and
`Basic authentication`, `Digest algorithm` and `Basic auth` stay readable. The
rule is **structural and not a scalar Shannon-entropy threshold**, and the reason
is measured: over the same two classes English words land at **2.25–3.57 bits**
and base64 reads at **2.66–3.91**, so a threshold masks prose and keeps values at
random. Section 5 carries both codes as a closure table with their owner
(`developer`) and what was open; section 3.6 carries the module's own output.

**The test re-scope is deliberate, not a weakening, and `T11` owns that file.**
`tests/test_spec_blob_pin.py`'s key-set agreement had to move with the closure:
`DECOY_NAMES` lost `auth_token` — a closed name with a prefix, which now masks
**by design** — and gained `session`; `test_the_detector_masks_exactly_the_authority_set`
became `test_the_detector_masks_every_authority_name_and_no_decoy`; a new test
asserts that **each** closed name masks in its hyphenated and prefixed spellings;
and a control asserts that the **withdrawn** exact-membership stage reddens on
those spellings (`assertNotIn` on `SECRET_KEYS`). The three properties the
agreement exists for are untouched: **every** closed name still masks, a decoy
outside the name family still does not, and the set is still derived once from
the authority, never a literal. The change follows from the operator's closure
decision and is recorded here because the file is `T11`'s
([spec-blob-pin.md](spec-blob-pin.md) §3 states the agreement in its new form).

**The authority pin did not move in that pass** (section 4.5): at `406c238`,
`8fc1bd41…`, 3079 lines, at that `HEAD` and on disk, so the pass re-pinned
nothing, landed no new blob and caused no new ITSO re-review — and therefore
granted no verdict either. The v1.17 landing is what moved it, once (`8fc1bd41…`
/ 3079 → `ef668c20...` / 3237, section 4.5), so the security verdict at the
**shipped** blob is still **owed**, and nothing in either pass may read as an
approval.

**The suite state, quoted honestly rather than smoothed** — as that pass found it
at `406c238`. The current figure is section 4.1's (`Ran 1400 tests … OK
(skipped=11)` at `17f18a4`); the block below is kept as the dated record of the
commit it was measured on:

```text
$ cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
…
Ran 1337 tests

FAILED (failures=1, skipped=11)
```

The single failure is
`test_acpgen_gui.PageStructureTests.test_the_constructor_line_is_byte_identical_to_the_authority`,
and it reddens because commit `406c238` — an **external, out-of-plan edit landed
in this worktree by the operator's own session** — changed `CONSTRUCTOR_LINE` in
`acpgen/gui.py` and `CONSTRUCTOR` in `orchestration/monitoring_gui.py` from the
authority's literal `Constructor: FPS Mobility and Transports - DBBI` to
`Constructor: MC config`, **without a spec write**. The edit was outside that
pass's scope and was **raised to the operator as a decision**; `C1` then closed it
the first way (the literals were reverted to the authority's, and the composition
is now asserted by `tests/test_orchestration_monitoring_gui.py`), so the failure
this block records no longer exists in the tree. **That tree was not green and
this note called it so**; the tree at `17f18a4` is green on win64 only, per
section 4.1. The module-level runs that pass could stand behind, whose failure
modes it owned, were:

```text
$ cd tests && ../.venv/Scripts/python.exe -B -m unittest test_orchestration_redaction test_orchestration_transcripts
Ran 100 tests in 1.134s
OK
$ ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin
Ran 26 tests in 0.073s
OK
```

Both were run on the acceptance host — win64 CPython 3.14.7, on this tree at
2026-12-06 UTC — and neither is a POSIX result, of which this repository still has
none (`BLK-POSIX-FIXTURE`, section 5).

## 5. Blocked items

Every code the plan carries is here, with what it denies and who owns it. A code
is never joined with "passed" anywhere in this repository. The two redaction
residues are no longer rows of the table: they are **closed by code** in this
pass, and the subsection below the table is their closure record — what was open,
what closes it, and what the closure measures. A closed code keeps its name here
so that a reader who greps for it finds the closure instead of nothing.

| Code | What it denies | Owner / reopen condition |
| --- | --- | --- |
| `BLK-ORACLE-05` | DDL on an empty schema: no generated DDL was executed against a schema | owner becomes the **operator** in an approved schema; the `dba_dwh_specialist` reviews attached evidence |
| `BLK-ORACLE-06` | Initial load and micro-batch execution: no generated load SQL was run | as above; depends on `BLK-ODT-07` once `DB-1` is fixed |
| `BLK-ODT-07` | Real ODT object creation: no instance is reachable, so no entity, data flow or workflow was created | owner `itso`; no real `deploy` before `DB-1`'s fix is verified, and none without an approved instance |
| `BLK-WEB-RENDER` | Rendering, contrast, zoom, 200 % text, 320 px reflow, screen-reader traversal and browser-side rebinding | owner `product_designer`, reopen condition only, no date; structural proxies are asserted in-process and no design artifact may mark these met |
| `BLK-TTY-INTERACTIVE`, `NT-TTY-SELECT` | `select --interactive` driven on a real terminal: the code path closes in-process, the pty proof does not | shares `BLK-POSIX-FIXTURE`'s reopen trigger |
| `BLK-NLS-HASH` | Hash-key stability under a non-default NLS: the masks are pinned, the behaviour under another NLS is not measured | re-registered in Part A §15 |
| `BLK-POSIX-FIXTURE` | See the block below: the fixture's missing `chmod 0600` and the `achat` at-rest permission verdict a win64 host cannot assert | **re-accepted for `v2.3.0`** by the operator's decision `D-5`, in the ITSO's terms; not repairable at this boundary, so no owner holds it until the reopen trigger fires — then owner `developer`, evidence by a second `tester` session, reviewed by `itso` |
| `BLK-POSIX-MODE-01`, `BLK-POSIX-MODE-02` | The POSIX at-rest permission verdicts, already declared in `acpgen/config.py`, `acpgen/deploy.py` and `acpgen/log.py` | **cross-referenced, never duplicated** by `BLK-POSIX-FIXTURE`; measured: `grep -n BLK-POSIX-MODE acpgen/*.py` → 4 lines in 3 modules |
| `NT-PARTA-SUITE` | The Part A suite: it does not exist | recorded, not built (OD-14); the authority's section 12 sentence now states only what is tracked |
| `NT-PARTA-PRESENT` | The presence claims for Part A's own surfaces — `about_text()`, `format_agent`, `agents_list_text([])` and the §16.12 embedding — as tested obligations | recorded; owner `tester`, reopen when Part A's suite is scheduled |
| `NT-PARTA-GUARD` | The guard claims of Part A (no-signal scan, `agents list` purity, kill guard, MCP token gate) as tested obligations | recorded; owner `tester`, reopen with the same suite |

**The two redaction residues, closed in the closure pass.** They are not rows of
the table above any more, and they are not "registered not waived" either: each
is closed by code, has its own measured evidence, and its owner is the
**`developer`**. What was open, what closes it, and what the closure measures:

| Code | What was open | What closes it | Measured evidence at `406c238` |
| --- | --- | --- | --- |
| `BLK-REDACT-OPEN-KEYS` | The dict-key stage was an exact-membership test — `str(key).lower() in SECRET_KEYS` — so a hyphenated or prefixed dict key escaped it and `{"set-cookie": "opaque"}` kept its value while `set-cookie: opaque` in a text line was masked | `transcripts.is_secret_key(name)`: a **fullmatch** of the **same** derived alternation the text stage builds from the authority's nine names (`_SECRET_KEY = KEY_PREFIX + [_-]? + names`), so `-` normalises to `_` and a prefix is reached. The key names still come from the authority, not from a literal, and the authority is unchanged | `{"client-secret", "set-cookie", "X-Api-Key", "client_secret", "my_client_secret", "proxy-authorization"}` — **all six masked**; `{"session", "tableName", "private_key"}` — **all three stay readable** (no closed name, no shape). Tests: `DictKeyFamilyTest` (4, with the withdrawn exact-membership stage as control) and `ClosedResidueTest` (2) |
| `BLK-REDACT-PROSE-VALUE` | `looks_like_credential()` kept a letters-only value after a bare scheme word readable, so a base64 `Basic` credential survived | The letters-only rule: a token of **8** characters or more carrying an uppercase letter after position 0 **or** a run of **4+** consecutive consonants masks. The rule is **structural, not a scalar Shannon-entropy threshold** — measured over the same two classes, English words land at **2.25–3.57 bits** and base64 reads at **2.66–3.91**, so a threshold masks prose and keeps values at random | `Basic dXNlcjpwYXNz` → `Basic ***REDACTED***`; `Basic dXNlcjpwYXNzMQ==` unchanged as masked; `Basic authentication`, `Digest algorithm`, `Basic auth` stay readable. Tests: `BareSchemeLettersOnlyTest` (4, with the withdrawn guard as control) and `ClosedResidueTest` (2) |

**The code now masks what the norm asked for**, and that sentence is the point of
the table: `R-A-03` closes the key set at nine names and masks those names with a
prefix and either separator, so a dict key spelled `set-cookie` is the same
secret in the same spelling the text stage already masked; and the bare-scheme
shape asks for a credential-shaped value, which a letters-only base64 read now
is. Both closures are in `orchestration/transcripts.py`, both are measured on the
module's own entry points, and neither widened the authority: the blob did not
move (section 4.5), which is why this closure pass triggers no new ITSO re-review
and grants no verdict either (`B-3`).

**One disclosure that is scope, not residue (`N-5`, no new code).** The closed
set names nine **key** names and sanctions only the `--`/`-` flag form, so a flag
spelling outside that set stays readable — `["deploy", "--pwd", "hunter2"]`,
`["deploy", "-P", "hunter2"]` and `["deploy", "/password", "hunter2"]` all keep
the value (section 3.6 states it beside the redaction examples). That is the
closed set's own boundary rather than a residue, and it carries no `BLK-` code
because nothing measured is being denied: the norm asks for nine names and the
two flag spellings, and the code delivers exactly that.

**`N-5` is registered with three fields, and mirrored with the same three in
[the release document](../releases/v2.3.0.md) section 3.2 and section 6**
(`AC-5`; `D-1`: registered, never widened):

| Field | Content |
| --- | --- |
| Scope: | argv masking is positional **on the sanctioned form**: a list element that is nothing but a closed key name in `--`/`-` flag form masks its immediate successor. The spellings `--pwd`, `-P` and `/password` are outside the closed set and stay readable by design — measured `["deploy", "--pwd", "hunter2"]`, `["deploy", "-P", "hunter2"]` and `["deploy", "/password", "hunter2"]`, all three keeping the value. |
| Expiry (UTC): | `2027-03-06T00:00:00Z` — the one ceiling delegated for the accepted risks of this release (approved at plan revision v12, not re-derived here); the registration also ends at the first landing whose authority `Version` row is not `v2.3.0`. |
| Reopen trigger: | any widening of the closed key set or of the sanctioned flag form (a `spec/` write touching `R-A-03`), or an operator request to mask a spelling outside the nine names and the two forms. |

**The consequence of the phase column, stated once (`N-6`).** A stored `explicit`
proves no act and `tokens.used = 1` cannot prove what ran: a direct `UPDATE` can
forge the provenance, and a token spent by a refused phase mismatch is
indistinguishable from one consumed by a successful call, so neither column may
be cited as evidence of an operator's choice or of an action's execution. The
measured basis is the `DB-10` and `DB-18` rows of the closure plan's section 6 and
the store-level measurement of the mismatch (`SELECT used` → `1` after a refused
call) in [the closure note](acpgen-v2.3.0-closure.md) section 5; the same
sentence is carried on [docs/monitoring.md](../monitoring.md).

**`N-3`, `--raw` re-redacted, in the same pass.** `orchestration/views.py`'s raw
branch now prints `json.dumps(redact(entry["record"]))`, so a transcript written
**before** the argv rule landed no longer shows its secret under `--raw`, and no
surface prints a line whose fields `redact()` would change. For a file the
current writer produced, `redact()` is idempotent, so `--raw` stays byte-identical
to the stored JSONL — measured: fresh artifact byte-identical `True`, pre-fix
artifact masked (`RawSurfaceRedactsTest`, 2 tests). The plain-sentence claim
"masked on `--raw`" is therefore true **without a qualifier**.

**`BLK-POSIX-FIXTURE`, in full — re-accepted for `v2.3.0`.** It carries **two
subjects, kept distinct.** (1) *The fixture*: `tests/test_acpgen_discovery_live.py`
writes `conn.yaml` with `write_text` (`:605`) and never `chmod 0600`, so on a
POSIX host with a permissive umask the file lands group- or other-readable and
`acpgen/config.py::file_mode_ok` answers `FileMode.REFUSED_WORLD_READABLE`
(`acpgen/config.py:276`), while the tests of that module expect the CLI run to
accept the file — a test defect, fixed in one line, **not authorised by this
plan**. (2) *The at-rest
permission control*: on win64 `achat/monitoring/state.py` returns
`PERMISSIONS_DEGRADED` by platform, so `PERMISSIONS_ENFORCED` and the mode-`0000`
read refusal are asserted by no non-skipped test.

**`D-5`, the operator's answer, in the ITSO's terms.** `BLK-POSIX-FIXTURE` is
**re-accepted for `v2.3.0`**. It is **not repairable at this boundary**: the
fixture's one-line fix and the at-rest control both stay out of scope, so the
acceptance is what carries the code, and the code is unchanged. The ITSO's
characterisation of the acceptance, quoted as recorded: "Accepted residual risk,
time-bound to v2.3.0's implement boundary; `BLK-POSIX-FIXTURE` is a control, not
a waiver: it changes no code, widens no claim, and no check may say 'suite
green' without 'win64 only' in the same sentence." The operator's answer moves
only the **time bound**: the acceptance now runs to **`v2.3.0`**, not to the
implement boundary. **Expiry:** the acceptance expires with `v2.3.0`; an
expired-unreopened acceptance blocks the next version, and it blocks nothing in
`v2.3.0` — the earlier wording ("expires at the implement boundary … blocks the
`v2.3.0` release") is superseded here and in
[../releases/v2.3.0.md](../releases/v2.3.0.md) section 7, where it had become
self-refuting. **Reopen trigger, verbatim:** the first POSIX run at default umask,
at a pinned commit, 0 failures / 0 errors and asserting `PERMISSIONS_ENFORCED`.
No POSIX run is required for `v2.3.0`.

**The sharpening the re-acceptance absorbs** (review finding `S-6`; re-measured
at `135cc4b` on win64 CPython 3.14.7, `os.name` → `nt`): the one **non-skipped**
`PermissionTests` assertion,
`tests/test_achat_state.py:501` (`…grants_group_or_other_access_is_degraded`,
assertion at `:506`, no `skipIf`), passes for **every** input on this host —
`measure_permissions()` returned `DEGRADED` for a default root, for `chmod 0o700`,
for `0o755` and for `0o777`. The `ENFORCED` and `DEGRADED` directions are
therefore indistinguishable here, and a win64 "permission control green" claim is
**not evidence**. The re-acceptance rests on the absence of the POSIX measurement,
not on that assertion.

**Named residues, carried without a code because they are behaviour, not an
unmeasured claim:**

- **`WAYLAND_DISPLAY` without `XDG_RUNTIME_DIR`.** `XDG_RUNTIME_DIR` is not in
  the allowlist, so a `WAYLAND_DISPLAY` grant alone cannot open a Wayland
  surface. Recorded in [sandbox-env.md](sandbox-env.md) and in the authority's
  §19; not fixed, because the fix is an environment decision rather than a
  document.
- **A sandbox run's working directory.** A `sandbox run` now spawns **in the
  sandbox worktree**: the start call site resolves `store.sandbox_for_run(run_id)`
  and hands `sandbox.resolve_contained(workspace, row["path"])` to the backend,
  while every other run keeps the console workspace (`K-3`; the seam and the
  child's recorded `cwd` are section 3.7's evidence). What remains a residue is
  the **limit** of that isolation: a sandbox agent runs as the same OS user as
  the operator, so the worktree isolates the **code tree**, not the credentials.
  Recorded in [sandbox-env.md](sandbox-env.md) and in
  [docs/monitoring.md](../monitoring.md)'s sandbox section.

## 6. Condition closure

**The row count is a derivation, never a typed total.** The `C-` rows are
section 4.3 of the plan and the `IT-` rows are section 7 of
[plan-hygiene.md](plan-hygiene.md); the table below has one row per condition of
each list, and the three commands agree:

```text
$ sed -n '/^### 4.3 /,/^### 4.4 /p' docs/plans/acpgen-and-monitor-plan.md | grep -c '^| \*\*C[0-9]'
13
$ grep -c '^| `IT-' docs/tasks/plan-hygiene.md
11
$ grep -c '^| \*\*\(C[0-9]\|IT-\)' docs/tasks/acpgen-v2.3.0.md
24
```

`closed` means the condition's check holds in this tree at
`authority@ef668c20` (3237 lines, pinned at `5ce5d71`) and the named artifact
carries it. `open` means it does not, or that half of it is a verdict owed at this
blob. Every `open` row names what would close it. A third state exists for one
row: `re-accepted for <version>` records a time-bound acceptance with its trigger
named, and it is neither of the two legend words — `IT-3` carries it, and it
authorises nothing beyond the version it names. No row joins a blocked code with
a pass, and **no row may read `closed` as an approval**: `C9`, `C12`, `IT-10` and
`IT-11` are the security dimension's rows, and their `closed` state means one
thing only - the ITSO issued a verdict at `authority@ef668c20` / 3237 (section 8,
`C5`, `B-3`). It closes no blocked code, waives no finding and covers no other
blob.

| Condition | Source | Requirement | Owner task | Evidence: artifact, command, pinned blob | State |
| --- | --- | --- | --- | --- | --- |
| **C1** | request §5.2/§16.8/§16.10; plan §4.3 | One closed label set, one shape per label, `TOOL <name>` superseded on both render paths, absent fields `-`, missing timestamp `--:--:--`, `RAW` defined | `T1b-1` (norm), `T2` (code) | authority §5.2 `R-A-01` at `authority@8fc1bd41`; `grep -c 'TOOL <' spec/acpgen_and_monitor.spec` → `1` (the supersession sentence); `tests/test_spec_truthup.py`; `tests/test_orchestration_transcripts.py` | closed |
| **C2** | measured duplicate `v1.12`; plan §4.3 | One identifier per normative block: renderer `v1.15`, `S1-20`, `S1-21`, §13 rows for `v1.10`, `v1.11`, `v1.14`, `v1.15` keyed by subject, the Status row naming both namespaces | `T1b-1`, `T1b-1a` | `grep -c 'v1\.12' spec/acpgen_and_monitor.spec` → `3`, being the rename record in the amendment trail, the §13 row keyed by `v1.12`, and the `### 16.12` heading itself; `grep -c 'S1-21'` → `3`; `tests/test_spec_truthup.py` | closed |
| **C3** | `agents/spec_specialist.md` §1.2, §1.4, §1.5 | Requirement IDs, one RFC 2119 keyword and one acceptance check inside each amended block; the document-wide retrofit recorded as out of scope | `T1b-1`, `T1b-1a` | the amended blocks carry `R-A-01`, `R-A-02`, `R-A-03`, `R-A-11` (authority §5.2 and §7) and one out-of-scope sentence; `tests/test_spec_truthup.py` asserts per-block identifiers. Amendment-scoped by decision: the document-wide retrofit is recorded as out of scope, not performed | closed |
| **C4** | request §16.5/§16.8, refuted by measurement; plan §1.5 | "Redaction is unchanged" made true: the sentence, `views.transcript_text` and `monitor._tail_reset` agree, the masked form `key: ***REDACTED***` is norm text, the key set is derived once | `T1b-1` (norm), `T2`/`T2b` (code), `T11` (agreement), implement pass (`K-1`, `K-2`) | authority §16.8 `R-A-03` at `authority@8fc1bd41`, which now states the argv positional rule and carries nine key names; `tests/test_orchestration_redaction.py` including `ArgvArrayTest` (one fixture per flag spelling, one prose negative, a red-before-green control, the writer's own stored file, every read surface); the key-set agreement in `tests/test_spec_blob_pin.py` reads the set out of `R-A-03` and compares it with `redact()`, and since the closure pass it also asserts every closed name in its hyphenated and prefixed spellings, with the withdrawn exact-membership stage as its control | closed |
| **C5** | operator addition OD-16 A, not request-sourced | Part A console width rule: one clause citing Part B §5.2 item 8, a soft budget of 80, a preserved-token floor, a three-step clip order; a line over 80 exists only when it carries a preserved token | `T1b-2` (norm), `T2` (code) | the Part A width clause; `awk 'length($0) > 80' docs/design/demo/expected/12-render-transcript.txt` → 2 lines, both carrying timestamps, labels, status words and `USAGE` field names; `tests/test_orchestration_transcripts.py` | closed |
| **C6** | `AGENTS.md` Language + Q1 = A | Part C's disposition, its §0 inversion, its normative home, and the byte-identity record pinned to a commit | `T1b-1` | `grep -c '^## Part C — ' spec/acpgen_and_monitor.spec` → `1`; `spec/monitoring.spec` is English and carries a `Component version` row (`grep -c '^| *Component version' spec/monitoring.spec` → `1`) with no `Version` row (`grep -c '^| *Version' spec/monitoring.spec` → `0`); `S1-20` records the one-shot, commit-pinned byte identity in the authority's §1.4 table | closed |
| **C7** | request §15, Q2, `S1-19` | The self-citations, the self-link and the dead link: an exact occurrence set, the false self-identification gone, the dead test link retired | `T1b-1` | `grep -c 'spec/acpgen\.spec\|tests/test_orchestration\.py' spec/acpgen_and_monitor.spec` → `2`: the retired path stated as retired, and `S1-19`'s rename record. `git ls-files tests \| grep -c 'test_orchestration.py$'` → `0` | closed |
| **C8** | request §12/§13 | Version self-declaration: §13 rows, the Status row, the false "no `tests/` tree is tracked" sentence corrected, the §12 unmet list, Part B references, the Mermaid diagram dropped | `T1b-1` (rows, sentence), `T1b-2` (statuses) | `git ls-files tests \| wc -l` → `114` (the sentence now matches); `grep -c 'mermaid' spec/acpgen_and_monitor.spec` → `0` | closed |
| **C9** | `agents/team_lead.md` section 11 under O-2 | The verdict re-issued against the frozen blob that is approved, with a record per phase of verdict + sha256 + line count + interpreter + platform + umask | process: every landing | the pins in each note (for example [spec-truthup-format.md](spec-truthup-format.md), [sandbox-env.md](sandbox-env.md)); `tests/test_spec_blob_pin.py` carries the blob and the commit | **closed** - the record of section 8 carries, at one commit, the verdict, the blob (`ef668c20...`), the line count (`3237`), `HEAD` (`6639bbf`), the interpreter, the platform and the umask, measured from this worktree. No part of the `39d7620b` verdict and none of the `8fc1bd41` figures carries over (`K-6`); the record binds to `authority@ef668c20` alone and a later `spec/` write voids it |
| **C10** | `37e826e` added 19 normative lines with no identifier | The `v1.14` governance amendment: requirement ID, RFC 2119 keyword, acceptance check, Status-row mention, and the statement that it is a governance amendment with no capability | `T1b-1` | the `v1.14` block in the authority's amendment trail carries its ID, keyword and check; the Status row names `v1.14`; the ITSO's FAIL record is quoted verbatim in [plan-hygiene.md](plan-hygiene.md) §8 | closed |
| **C11** | Q3 = A and the measured absence of any derivation | The coupling rule written once, V5 given its disambiguating sentence, the agreement requirement made normative and asserted | `T1b-2`, `T1b-3`, re-derived by `C2a` | the coupling rule in the authority; `python -m orchestration --version` → `1.17.0` (`1.15.0` before `C2a`, and the three declarations moved together); `tests/test_orchestration_component_version.py` with four planted violations | closed |
| **C12** | ITSO under O-2's live writers | The security clause set pinned to a reviewed blob: sha256 and line count as a declared constant, the enumerated headings asserted by set equality, the re-pin procedure written down | `T11`, with the procedure in `AGENTS.md` from `T0`; pin moved by the implement pass (`K-2`) | `tests/test_spec_blob_pin.py`: `PINNED_COMMIT` `5ce5d719807aa8fb9cb6a2a145de10dd456c1135`, `ef668c20...`, 3237 lines, **nine** locators (`### 9.4`, `### 10`, `### 16.5`, `### 16.8`, `### 19`, `### 19.2`, `### 11.2`, Part B `### 13`, and Part C `### 4`), set equality, red on absent, on a declared prefix at another section number, on a renamed or reworded declared heading and on a duplicate - **not** on a novel-title heading (`V-10`/`S-11`, measured in section 4.3); [spec-blob-pin.md](spec-blob-pin.md) section 5; at `HEAD` `6639bbf`, `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin` -> `Ran 26 tests ... OK`, and the three constants equal the shipped blob measured by `git show 6639bbf:spec/acpgen_and_monitor.spec | sha256sum` -> `ef668c20...` and `| wc -l` -> `3237` | **closed** - the pin control is landed and green at the shipped blob, and the "reviewed" half is the record of section 8, which re-reads the clause set at `authority@ef668c20` after the two writes (`39d7620b` -> `8fc1bd41` -> `ef668c20`). The verdict is issued there and nowhere else; a later `spec/` write voids it (`K-6`) |
| **C13** | `agents/product_designer.md` §4, `agents/spec_specialist.md` §1.11, the ITSO's blocked-subject rule | Design artifacts derivative and never a second source; key set equals the norm's; one `Derived from:` locator per artifact; exactly one verdict token per checklist row; no row marks a blocked subject met | `T10a`, `T10b` | `tests/test_design_checklist.py` (five `surface:` markers, verdict tokens, planted row carrying both tokens reddens); `tests/test_design_asbuilt.py` (fence bytes, one locator); six checklist subjects read `blocked (BLK-WEB-RENDER)` | closed |
| **IT-1** | plan §8 `itso` row: the numeral contradiction | The security condition set is enumerated, never counted; every total is a derivation | `T0`, `T9` | [plan-hygiene.md](plan-hygiene.md) §7 enumerates eleven; this section's three commands derive 13 + 11 = 24 and the table carries one row per condition | closed |
| **IT-2** | plan §8 `itso` row: the `file_mode_ok` coverage correction | `file_mode_ok` takes `platform` and both branches are asserted unskipped on win64; the POSIX failure is a fixture defect, not a guard gap | `T9` (Known limitations); `developer` when `BLK-POSIX-FIXTURE` reopens | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_acpgen_discovery_live.FileModeTests` → `Ran 3 tests`, `OK`, no skip; the two subjects are stated in section 5 and in [../releases/v2.3.0.md](../releases/v2.3.0.md). The documentation duty is this task's; the fix itself stays `blocked (BLK-POSIX-FIXTURE)` | closed |
| **IT-3** | plan §8 `itso` row: the unasserted at-rest permission control | `PERMISSIONS_ENFORCED` and the mode-`0000` read refusal have no non-skipped assertion on the acceptance host | no task in this plan closes it; `developer` when the trigger fires | the five skipped ids in section 4.1 (four `test_achat_state.PermissionTests`, one `test_achat_exitcodes.UnreadableStoreTests`); the operator's decision `D-2` | **re-accepted for `v2.3.0`** (`D-2`) — one state, one trigger: the acceptance records a state and authorises nothing beyond `v2.3.0`, and it ends at the first POSIX run at default umask that asserts `PERMISSIONS_ENFORCED` |
| **IT-4** | plan §8 `itso` row: the `BLK-POSIX-MODE-01/02` duplication | The existing codes are cross-referenced, never re-declared | `T9` | section 5's row names both codes and cross-references them; `grep -n BLK-POSIX-MODE acpgen/*.py` → 4 lines in 3 modules (`config.py`, `deploy.py`, `log.py`) | closed |
| **IT-5** | plan §8 `itso` row: the display refusal and the `ssh -X` conflict | The refusal is defined: `:N` local, loopback TCP a forwarded display requiring the grant, any other host refused, `XAUTHORITY` only with a display grant, no value echoed | `T2c` | `tests/test_orchestration_sandbox.py`; the measured line `Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.` in [sandbox-env.md](sandbox-env.md) §2 | closed |
| **IT-6** | plan §8 `itso` row with OD-17 and precedence rule 2 | The three display variables are a run-scoped grant deleted when the run ends, and the allowlist is handed to the spawn | `T2c` | the set-equality test over `child.keys() == ENV_ALLOWLIST ∪ granted`, granted and ungranted, plus the authority's §19 amendment in the same commit | closed |
| **IT-7** | plan §8 `itso` row: the checklist blocked-subject rule | No design artifact marks a subject a blocked item denies; one verdict token per row; the six blocked WCAG subjects read `blocked (BLK-WEB-RENDER)` | `T10a`, `T10b` | `tests/test_design_checklist.py` with one planted violation per assertion | closed |
| **IT-8** | plan §8 `itso` row: the synthetic-data sentence for design artifacts | Design artifacts, the demo and its expected output are synthetic; the demo touches no `conn.yaml`, database or live session, and says so | `T10a`, `T10b` | `docs/design/demo/demo.py` and its re-run (section 3.2); the sentence is in the artifacts | closed |
| **IT-9** | plan §4.3 `C4` with §1.5's measurement | One redaction invariant across reset and delta; the closed key set derived once from the authority; the masked form is norm text; no surface un-masks | `T1b-1`, `T2`/`T2b`, `T11`, implement pass (`K-1`, `K-2`) | `tests/test_orchestration_redaction.py` per shape with a red-before-green control, now including `ArgvArrayTest`: an argv secret is masked in the stored JSONL, on `--raw`, on the CLI pretty path and on every read surface, and the flag spellings `--password`, `-password`, `--password=`, `--db-password` and `--api-key` each carry a fixture; the `R-A-03` sentence at `8fc1bd41`; the key-set agreement of `tests/test_spec_blob_pin.py`, which now reads **nine** names | closed |
| **IT-10** | plan section 4.3 `C12`, the pin the ITSO required under O-2 | The security clause set is pinned to a reviewed blob: declared constant, enumerated headings, re-pin procedure written down | `T11`; procedure in `AGENTS.md` from `T0` | as `C12`; [spec-blob-pin.md](spec-blob-pin.md) section 1 and section 5, and the re-pin record in this note's section 4.5 | **closed** for the same single reason as `C12`: the mechanism is closed, and the re-review at the blob it is re-aimed at (`ef668c20`, pinned at `5ce5d71`) is section 8. Nothing carries over from `39d7620b` |
| **IT-11** | plan §8 `itso` row: OD-9 still outstanding | The dependency-advisory consultation (**six** sources — NVD/CVE, GHSA, OSV, KEV, vendor advisories, EPSS — with source, feed and timestamp) and a hash-pinned complete lock, executed before the implement boundary | `team_lead` coordinates, `itso` owns it; delivered by the implement pass (`K-4`) and reworked by the closure pass (`B-1`) | **Delivered**: `requirements.txt` names the two direct requirements; `requirements.lock` is the eight-distribution closure and `requirements-db.lock` the five-distribution `db` extra, one `--hash=sha256:` pin each (`grep -c '^[A-Za-z].*=='` → `8` and `5`; `grep -c '^    --hash=sha256:'` → `8` and `5`; `wc -l` → `27` and `24` lines); the editable VCS requirement is removed; the consultation is [../dependency-advisories.md](../dependency-advisories.md) with a UTC stamp per source and a control per source (NVD `2026-12-06T01:15:12Z`–`01:17:30Z`, OSV 2026-12-05T23:34:15Z, GitHub Advisory 2026-12-05T23:41:28Z, CISA KEV `2026.12.04` downloaded 2026-12-05T23:41:37Z, vendor channels `01:17:51Z`/`01:17:52Z`, EPSS scored 2026-12-04), and its answer is **one advisory in scope**, not zero: `CVE-2018-20225` on `pip` 26.2.1, disputed, CVSS v3.1 7.8, no fix version, `--extra-index-url` precondition, hash gate as mitigation (review finding `B-1`). What the record does **not** carry is a security assessment | **closed** — the requirement is delivered, and the ITSO's assessment of the record is section 8.2: the six sources were re-consulted at this commit (UTC stamp per source, a control per source), the one advisory in scope is disposed in section 8.5 as `F1`, and the assessment is the verdict of section 8 and no wider (`K-6`, `B-3`) |

## 7. What this note does not claim

- **No security approval beyond the one verdict of section 8.** The ITSO withheld
  the condition set at every review before this one, including the plan's final
  revision; no exception was granted. The blob pin is a movement detector, not a
  verdict. Two writes moved the security clause set - `39d7620b` -> `8fc1bd41`
  (the implement pass) and `8fc1bd41` -> `ef668c20` (the v1.17 declaration,
  `C2a`) - and the verdict that answers them was issued at
  `authority@ef668c20` / 3237, at `HEAD` `6639bbf`, in section 8 (`C5`, `B-3`).
  It binds to that blob and to nothing else: a later `spec/` write voids it, and
  no `closed` row of section 6, no sentence of the release document and no commit
  message may be read as a security approval of any other blob or of any other
  claim (`K-6`).
- **No conformance.** No WCAG result, no browser-rendered check, no Oracle
  execution, no ODT instance, no load.
- **No POSIX claim.** The suite figure is win64 only; the POSIX run is a
  cross-check that does not exist yet. `BLK-POSIX-FIXTURE` is **re-accepted for
  `v2.3.0`** by the operator's decision `D-5` (section 5), recorded in the ITSO's
  terms and not repaired; the re-acceptance is a time-bound acceptance of a
  residual risk, **not** an approval, and on this host the one non-skipped
  at-rest permission assertion is vacuous (section 5).
- **No claim that the SQL goldens prove §15.6 or §15.7**, that generated link
  SQL executes today, that hub business keys are unique today, or that a PIT may
  be modelled over any multi-active satellite.
- **No claim about `.acp-orchestrator/`-derived figures** and no claim that the
  worktree is reproducible while a writer is live.
- **No claim that the dependency records are a clean bill.** The locks name the
  wheels pip resolved on the measured host (`win64`, CPython 3.14.7) and the
  hashes were not re-verified in this pass — the `--require-hashes` install and
  the tampered-hash refusal are the developer's measurement
  ([dependency-lock.md](dependency-lock.md)); the advisory record is a
  consultation at one moment over the 13 pinned distributions, so an advisory
  published after 2026-12-06 is outside it, it carries **one advisory in scope**
  (`CVE-2018-20225`) rather than a zero-advisory headline, and the ITSO's
  assessment is outstanding (section 6, `IT-11`).
- **No unqualified green suite.** Section 4.1 states the landing's figure —
  `Ran 1400 tests … OK (skipped=11)` at `17f18a4` — and it is **win64 only**: a
  `tests/`-tree count is never a Part A section 12 count (`R-A-08`), the POSIX run
  this repository has never had is still missing (`BLK-POSIX-FIXTURE`), and a green
  tree is neither a security verdict nor a conformance result. The previous
  revision's `Ran 1337 tests … FAILED (failures=1, skipped=11)` at `406c238` is
  kept in section 4.1 as the dated record of that commit, and the failure it names
  was closed by `C1`, not by silence.
- **No typed total** for the condition set, the skip set or any test count: each
  is a derivation whose command is printed with it, emitted at a named revision
  and never against `HEAD`.

## 8. The ITSO verdict at the shipped blob (`B-3`, `C5`)

> **SUPERSEDED — this section is VOID.** The verdict below bound authority blob
> `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` / **3237**
> lines at `6639bbf`. That blob has since been superseded **three** times: first
> by `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251**
> lines, landed at `1aaa4e2`; then by
> `ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00` / **3298**
> lines, landed by the release cut's single `spec/` write at
> `7ff8e799a248667bd0e67948b0a3c57bd7647c7b` and re-pinned at `e24f168`, itself
> void since the next write; and then by the blob `v2.3.0` actually ships —
> `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd` / **3304**
> lines, written at `a0354c3` by the `achat` web-purchase `I0b` landing and
> re-pinned at `e72aa40`. Under the standing blob-pin rule of `AGENTS.md` no
> verdict carries over to a new blob, so every conclusion, stamp, probe and
> finding in this section is void for both of those blobs and may not be cited
> as evidence for either. The live verdict is
> [`docs/tasks/acpgen-v2.3.0-release-cut.md`](acpgen-v2.3.0-release-cut.md),
> section 7.5, and it has itself been re-issued at the blob the tree now
> carries: **`WITHHELD`** at
> `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd` / **3304**
> lines, reviewed at `5956875` on 2026-12-07 after a fresh `agents/itso.md` §1
> consultation of its own (`06:38:46Z`-`06:44:12Z`), because the CISA KEV
> catalog and the PSF advisory pages were refused again. The `ce646b64` / 3298
> grant this paragraph used to call live is **void**, `CVE-2026-145817` is
> carried for the first time, and the findings `F1`-`F9` with the conditions
> `C-1`-`C-8` are that section's. This section is kept as the history of the
> previous blob, and for nothing else.

Written by the `itso` at the landing commit, read-only. It binds to one blob and
to one commit: the specification verdict of `AGENTS.md` ("Specification
custodianship and the blob pin") is a verdict on a **blob**, so a later write
under `spec/` voids this section until the clause set is re-read at the new blob.
Every claim below carries the command or the probe that measured it, run from
`/mnt/c/DEV/AcpGenerator` on the acceptance host.

**Verdict (B-3, issued at this commit):** **GRANTED** - authority blob sha256 `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, 3237 lines; `HEAD` `6639bbf669e45ccedf71e5a23d13d50ee39dbe95`; interpreter CPython 3.14.7 (`tags/v3.14.7:823f032`, `MSC v.1944 64-bit (AMD64)`, `C:\DEV\AcpGenerator\.venv\Scripts\python.exe`); platform `Windows-11-10.0.26300-SP0` (`os.name` `nt`, sqlite 3.50.4); umask `0o0` (`os.umask(0o022)` returns `0o0` on this platform, and the POSIX shell's umask is `0022`); the `agents/itso.md` section 1 consultation **performed at this commit** on 2026-12-06 between `10:43:13Z` and `10:47:53Z` (six sources, a UTC stamp and a control per source, section 8.2); carrying `SE-2` (six fields, residual scope 8 items, ceiling `2027-03-06T00:00:00Z`, three earlier events) and `SE-1` (six fields, two residuals, the same ceiling, carried as a verbatim quote plus a registration row).

### 8.1 The measurement frame, and the blob it binds to

| Field | Value | Command |
| --- | --- | --- |
| `HEAD` | `6639bbf669e45ccedf71e5a23d13d50ee39dbe95` | `git rev-parse HEAD` |
| authority blob | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, **3237** lines | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l` |
| monitoring blob | `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, **127** lines | `git show HEAD:spec/monitoring.spec \| sha256sum`, `\| wc -l` |
| written text = committed text | yes, both digests and both line counts | `sha256sum spec/*.spec` and `wc -l spec/*.spec` over the worktree, compared to the two rows above |
| no `spec/` write after the declaration commit | **no path** | `git diff --name-only 5ce5d71..6639bbf -- spec/` -> empty |
| the test module's pins | `PINNED_COMMIT = "5ce5d719807aa8fb9cb6a2a145de10dd456c1135"`, `AUTHORITY_SHA256 = "ef668c20...c78f"`, `AUTHORITY_LINE_COUNT = 3237`, `MONITORING_SHA256 = "8140ed22...18ac"`, `MONITORING_LINE_COUNT = 127`, **nine** locators | `tests/test_spec_blob_pin.py:82-86`; `grep -c '^    (DOCUMENT_' tests/test_spec_blob_pin.py` -> `9` |
| the pins name the shipped blob | yes: the three constants equal the two rows above, at the commit whose blob `HEAD` carries | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin` -> `Ran 26 tests ... OK` |
| tree | clean before and after this review | `git status --porcelain` -> `0` lines |
| interpreter | CPython 3.14.7, `MSC v.1944 64-bit (AMD64)`, sqlite **3.50.4** | `./.venv/Scripts/python.exe -c "import sys,platform,sqlite3; ..."` |
| platform | `Windows-11-10.0.26300-SP0`, `os.name` `nt`, `machine` `AMD64`; the shell host is WSL2 `Ubuntu 26.04`, `6.18.33.2-microsoft-standard-WSL2` | the same probe; `uname -a` |
| umask | `os.umask(0o022)` -> **`0o0`**; POSIX shell umask **`0022`** | the same probe; `umask` |
| suite, `tests/`-tree count only | `Ran 1419 tests in 57.271s`, `OK (skipped=11)`, exit 0 | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` |
| the eleven skips, by id | the declared set of eleven, unchanged | a loader walk: `testsRun 1419`, `skipped 11`, each `case.id()` printed |

**The suite figure is a `tests/`-tree count and never a Part A section 12 count**
(`R-A-08`, `D-22`); `NT-PARTA-SUITE` is open, so it says nothing about a Part A
case list. The interpreter is win64 only, and the umask `0o0` is the reason the
POSIX at-rest permission control cannot be measured here at all (section 8.6).
The suite was run twice: once before this record was written and once after its
last edit, the second giving `Ran 1419 tests in 56.627s` / `OK (skipped=11)`, so
the record's own edit reddens nothing; the duration is machine-dependent and is
part of no claim.

### 8.2 The section 1 consultation, performed at this commit

Not carried forward: every query below was issued on 2026-12-06, between
`10:43:13Z` and `10:47:53Z`, from the acceptance host's own network stack. The
page-reader tool on this session answered "this page could not be read" for the
JSON feeds (`api.osv.dev`, `api.github.com`, `cisa.gov`, `services.nvd.nist.gov`)
because it renders pages rather than API payloads; that is recorded here rather
than smoothed over, and it is **not** an unavailable source - every one of the
six answered over the host's stack, with a control per source, and a source that
had failed would have answered nothing for its control row too.

| Source | Feed consulted | Consultation (UTC) | Answer for the 13 pinned distributions | Control, same source, same session |
| --- | --- | --- | --- | --- |
| NVD / CVE | `GET services.nvd.nist.gov/rest/json/cpes/2.0?cpeMatchString=...` then `.../cves/2.0?cpeName=...`, `?keywordSearch=...`, `?cveId=...` | `10:43:30Z` - `10:47:28Z` (13 + 5 + 9 + 2 queries) | CPE discovery: 4 of 13 carry a CPE name (`pip` 240, `Pygments` 10, `ruamel.yaml` 211, `cryptography` 353), the other 9 answer 0. Version-scoped: `pypa:pip:26.2.1` **1** (`CVE-2018-20225`), `pip-installer:pip:26.2.1` 0, `pygments:pygments:2.21.0` 0, `ruamel.yaml_project:ruamel.yaml:0.19.1` 0, `cryptography.io:cryptography:51.0.1` 0. Keyword channel for the 9 CPE-less names: 0 / 0 / **80** / **2** / **8** / 0 / **2** / 0 / 0 (`colorama`, `iniconfig`, `packaging`, `pluggy`, `pytest`, `oracledb`, `cffi`, `pycparser`, `typing_extensions`), and every hit but one names another product; the exception is `CVE-2025-71176` ("pytest through 9.0.2 on UNIX"), **above whose last affected version the pinned `pytest` 9.2.0 sits** -> no action | `cpe:2.3:a:pypa:pip:19.0` -> **6** CVEs (`CVE-2018-20225`, `CVE-2019-20916`, `CVE-2021-3572`, `CVE-2023-5752`, `CVE-2026-8643`, `CVE-2026-13346`), the version-scoped five not matching 26.2.1 |
| OSV | `POST api.osv.dev/v1/query` | `10:43:13Z` - `10:43:16Z` (13 + 1 queries) | **0** advisories for all 13 at their pinned versions | `urllib3` 1.26.0 -> **24** ids (`GHSA-...` and `PYSEC-...`) |
| GitHub Security Advisories | `GET api.github.com/advisories?ecosystem=pip&affects=<name>@<version>` | `10:43:16Z` - `10:43:22Z` (13 + 1 queries) | **0** `ghsa_id` rows for all 13 | `affects=urllib3@1.26.0` -> **12** rows |
| CISA KEV | `GET cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json` | `10:43:22Z` - `10:43:23Z` | catalog `catalogVersion` **2026.12.04**, **1814** entries, 1 915 270 bytes, released `2026-12-04T18:49:17Z`; **0 entries in scope**. `pip`'s only name hit is `CVE-2021-27860` on "WARP, IPVPN, and MPVPN software" (a substring of FatPipe, not the PyPI package); `cryptography` answers 0 hits on the product/vendor/name search this run used. By identifier: `CVE-2018-20225`, `CVE-2025-71176`, `CVE-2021-3572` and `CVE-2019-20478` are all **absent** | `CVE-2021-44228` present in the same catalog (`true`) |
| Vendor advisories | `oracle.com/security-alerts/`; `python-oracledb.readthedocs.io` release notes; `python.org/news/security/` (follows to `/blogs/`); `cryptography.io/en/latest/security/`; `api.msrc.microsoft.com/cvrf/v3.0/updates` | `10:47:51Z` - `10:47:53Z` (five channels, each HTTP 200) | Oracle alerts: no `oracledb` entry and no "Oracle Database Python" string. python-oracledb release notes: **no CVE identifier** anywhere on the page; newest release lines listed are 26.3.0, 26.2.0, 26.1.0, 26.0.1, 26.0.0 - a **currency observation** (the pinned driver 4.0.2 is not the newest line), not a finding. PSF: 3.14.9 and 3.14.10 named, no PSF advisory names 3.14.7, and CPython is in neither lock. PyCA: no CVE table on the page, and PyCA publishes through GHSA, which answers 0 rows. MSRC: the endpoint answers, and no Microsoft product appears in either lock - a **scope boundary, not a clean source** | each channel opened and read; the queries that returned non-zero are recorded with their reading above |
| EPSS | `GET api.first.org/data/v1/epss?cve=<id>` | `10:43:23Z` - `10:43:24Z` | `CVE-2018-20225` **0.017800** / percentile `0.790130`; `CVE-2025-71176` `0.001540` / `0.046730`; `CVE-2021-3572` `0.018290` / `0.795910`; `CVE-2019-20478` `0.068890` / `0.942360`; the feed dates these scores **2026-12-04** | the four identifiers answer four **different** scores, so the endpoint is read per identifier |

**Nothing in this section is a clean-source claim.** Nine of the thirteen
distributions have no CPE name (so NVD's version-scoped channel cannot see them
at all), and ten publish no vendor advisory channel this consultation could
reach; those gaps are the same ones the committed record states, and they are
**missing evidence**, which is why the answer is reported per source rather than
as a headline.

### 8.3 The security clause set, re-read at the blob

| Clause | Probe at `HEAD` | Measurement |
| --- | --- | --- |
| Part A 9.4 token gate, the v1.17 phase binding | `orchestration/state.py:603-662` read; a store probe issuing `sandbox_run` with `phase="prod"` and presenting `phase="dev"` | refusal `--phase does not match the token issued for this sandbox run.` (61 columns as the bare message, 68 as the surfaced `Error: ` line); `SELECT used` -> **1**; `SELECT COUNT(*) FROM runs` -> **0**; a retry on the matching value -> `Invalid, expired, used, or mismatched token.`; `tokens.step` holds `prod` |
| Part A 9.4 spend **committed** before the refusal | the code: `UPDATE tokens SET used = 1` inside `with self.write():`, and the `raise` **after** the block | measured by the same probe: the spend survives the refusal, and `DB-18` records that `used = 1` cannot separate a spend from a consumption |
| Part A 10 guardrails for control actions | `require_managed` at `orchestration/agents.py:303`, called at `control.py:30`; `control.kill` re-verifies a fresh live scan (kind + masked command) before terminating | the only `import signal` / `os.kill(` in `orchestration/` are `control.py:19` and `:85`, the sanctioned Part A 6.6 / 9.3a seam; `grep -c` -> **0** in every other module |
| Part A 16.5 GUI / static scans | per-file scan of `git ls-files 'orchestration/*.py'` for `import signal\|os.kill(\|import socket\|import http\|import urllib\|import ssl\|.eval(\|.subst(\|tk.call(\|PhotoImage` | **0** matches everywhere except `control.py` (2, above); the scan is asserted by `tests/test_static_scans.py` through `tests/support/staticscan.py` |
| Part A 16.5 no WAL in L5 | `git grep -n 'journal_mode\|WAL' -- orchestration/*.py achat/*.py` | **0** hits |
| Part A 9.5 state hardening | `orchestration/state.py:66,74` | directory `chmod 0o700`, `state.sqlite3` `chmod 0o600`; on win64 `os.umask` is `0o0`, so the POSIX mode is **unmeasurable here** (`BLK-POSIX-FIXTURE`, section 8.6) |
| Part A 19.2 sandbox guardrails | `orchestration/sandbox.py:33,91` and the static scan | spawn environment is default-deny (`ENV_ALLOWLIST` is the whole static set, interpolated); no `socket`/`listen` in the module; worktrees are local `git worktree` operations |
| Part B 13 connections and secrets | `guard_dsn` (`acpgen/discovery.py:638`), `password_env` only, `acpgen/log.py:66` `redact` | a credential-bearing DSN is refused **before** connecting and without echoing the secret; `CredentialTests` (`tests/test_acpgen_generate_ddl.py:929-963`) asserts **no** `dsn` / `password` / `password_env` / `acpgen_read` key in any generated file and no sentinel value in stdout, stderr or `acpgen.log` |
| Part B 14.1 bound 1 and bound 4 | `acpgen/cli.py:248` `resolve_verbose`, `acpgen/log.py:29` `FILE_LEVEL = logging.INFO`, `:106` the `0o600` file sink | verbose is opt-in and per-command; the file sink is INFO only and created `0600`; the value-based redaction filter runs before every sink and its test uses a per-run `secrets.token_hex(16)` sentinel (`tests/test_acpgen_discovery_live.py:581`) |
| Part B 14.1 bound 3 | `guard_dsn` + its markers | the refusal names the offending part only, and it happens before bound 1 could print the DSN |
| **v1.17 (a)** provenance written at creation only | `git grep -n 'UPDATE runs' -- orchestration/` | **4** hits, all `SET paused = ...`; the only write of `phase`/`phase_source` is the `INSERT` at `state.py:201`, so a choice cannot be retro-fitted (`DB-11`) |
| **v1.17 (b)** no refusal echoes an operand | the five literals; a probe of each on its real channel | refusal 1 -> 35 columns, exit **2**, one line, **identical for a 200-byte operand**; refusal 2 -> 77 columns, exit **1**, no store created; refusal 4 -> 67 columns, exit **2**, both directions; refusal 5 -> 26 columns at the seam (33 surfaced), `echoes_operand` **false** for `staging` and for a 200-byte value; `grep -rn 'Unknown phase' orchestration/` -> **0** |
| **v1.17 (c)** the mismatch spends the token, committed | section 8.3 row 2 | as measured above |
| **v1.17 (d)** the MCP tool refuses an undeclared argument | `mcp._validate_arguments` against the `orchestration_sandbox_run` schema | `required` is `["name","request","phase"]`; `phase` carries `{"type":"string","enum":["dev","prod"]}` derived from `PHASES`; an undeclared key -> `Unknown argument 'extra'.`; an out-of-set phase -> `Argument 'phase' must be one of ['dev', 'prod'].`; an omitted `phase` -> `Missing required argument 'phase'.` |
| **v1.17 (e)** no credential or token value on a rendered line, a snapshot, a log or an artifact | `views.phase_label` / `phase_token`; `git grep -c phase orchestration/monitoring_gui.py`; `monitor.py:573-580`; a logger sweep; the token path | the renderer maps the stored value and never echoes it: a newline-bearing value -> `unknown`, `''` -> `-`, `None` -> `-`, a 200-byte value -> `unknown`, and `status` line 1 prints `... phase unknown` with the marker suppressed; `phase` appears **nowhere** in `monitoring_gui.py` (no column added); the agent snapshot strips `endpoint` (`_public_row`); **no** `logger.*(...)` call in `orchestration/*.py` carries `request`, `endpoint`, `token` or `argv`; the one token value that is printed is the `issue-token` stdout line (Part A 9.4's designed one-time channel), and only its sha256 is stored |

### 8.4 The two accepted risks, as the authority states them

**`SE-2`** (authority Part A 11.2, `R-A-14`): six fields, **residual scope 8 items**, owner
`itso` (accountable) with the mechanism debts on `developer`, `Expiry (UTC)`
**`2027-03-06T00:00:00Z`**, and an expiry at the first of **three earlier
events** - (a) the first landing whose authority `Version` row is not `v2.3.0`
(executable: `orchestration.delivery.spec_release('.')`, measured -> `v2.3.0`),
(b) any `spec/` write touching `R-A-12`/`R-A-13`/`R-A-14` or the security clause
set, (c) the first bypass taken with no recorded reservation - plus a reopen
trigger. It authorises no bypass act and waives no finding.

**`SE-1`**: six fields, **residual scope 2 items** (the `--verbose` disclosure of
Part B 14.1, and the loopback front-end's disclosure residual), owners `itso`
and `product_designer`, `Expiry (UTC)` **the same instant** `2027-03-06T00:00:00Z`,
the same earlier event, carried as a **verbatim quote** of Part B 14.1 plus a
**separately labelled registration row**.

**Adequacy for this release.** Both are adequate, and neither is a waiver. Each
carries an absolute calendar ceiling that does not derive from the event it
bounds, an executable earlier event, named owners, and a reopen trigger that
edits the row in place to `EXPIRED - re-decision required`. `SE-2`'s eight
residuals are exactly the gaps this pass leaves (`DB-04`, `DB-08`, `DB-10`,
`DB-13`, `DB-18`, the forged-provenance path, the bypass-enabled default and the
live-token window), so the acceptance discloses rather than hides them; `SE-1`
carries a risk the authority already accepted and had never registered in a
release document, which is compliance, not new scope. Two limits on that
judgement, both recorded: `SE-2`'s act-level precondition is normative and
**unenforced** (no machine-readable reservation exists, `D-10`), and `SE-1`'s
`Expiry (UTC)` field carries a self-contradicting sentence (finding `F2`).

**No silent re-scope, measured.** The `SE-2` six fields are **field-wise equal**
across the authority, the release document and the closure note, and so is each
of its **8** residual items; the `SE-1` registration row is field-wise equal
across the three, and the quote is equal to the authority's text after
normalising whitespace and the quote markers (`python3` extraction over the three
files, comparing each `| Field |` row and each `Residual scope` item; item counts
8 / 8 / 8 and 2 / 2 / 2). The ceiling `2027-03-06T00:00:00Z` is byte-identical in
all three carriers, and `SE-` identifier sets are `{SE-1, SE-2}` in all three. No
carrier narrows, widens or re-dates either acceptance.

### 8.5 Findings and their disposition

| Id | Finding | Severity | Disposition |
| --- | --- | --- | --- |
| `F1` | **`CVE-2018-20225` on `pip` 26.2.1** - NVD `vulnStatus` `Modified`, CVSS v3.1 **7.8 HIGH** (`AV:L/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H`, `nvd@nist.gov`), configuration `cpe:2.3:a:pypa:pip:*` - **every** pip version, **no fix version**, so no pin can clear it. It is `disputed` in substance (NVD's own description records "it has been reported that this is intended functionality"), OSV and GHSA both answer **0** for `26.2.1`, KEV does not list it and EPSS is `0.017800` | High by score, **not exploitable in the shipped configuration** (below) | **Disposed by a reachability determination with measured evidence, not by an exception.** The exploit needs pip to *select a higher version* from an additional index whose name is absent from the public one. Measured at this commit: (1) no `--extra-index-url` exists in any install instruction or configuration - `git grep -n -- '--extra-index-url'` over tracked files returns only prose describing this CVE, and no `index-url` setting exists at all, so the precondition is absent from every path this repository documents; (2) under the lock's install mode the resolver **cannot** select an alternative version - `pip download --require-hashes --no-deps -r <file with 'colorama>=0.4'>` -> `ERROR: In --require-hashes mode, all requirements must have their versions pinned with ==`; (3) substituted bytes fail closed - the same command with a tampered `sha256` -> `ERROR: THESE PACKAGES DO NOT MATCH THE HASHES ...`, and the digest it reports as *got* (`4f1d9991...`) is the lock's own pin, so the gate measures the real wheel. `pip` is the installer in the closure, not a runtime dependency of the product. **Tracked remediation (not blocking):** owner `developer`, drop `pip` from `requirements.lock` or record a single-index discipline beside it; **reopen** on any `--extra-index-url` reaching an install path, any install performed without `--require-hashes`, or a published fix version |
| `F2` | `SE-1`'s `Expiry (UTC)` field reads "`2027-03-06T00:00:00Z` - one ceiling was delegated for the accepted risks of this release; **the authority itself records `SE-1` without a bound**" in all three carriers, so the row contradicts itself | Low (documentation) | The bound **is** present in the same row in all three carriers, so the acceptance is time-bound in fact and the contradiction is a wording defect. Owner `spec_specialist`; it can only be corrected by a `spec/` write, which voids this verdict and requires the clause set to be re-read at the new blob. **Not blocking**, and no claim in this section depends on the sentence |
| `F3` | The GUI snapshot's agent allowlist (`monitor._public_row`, which strips `endpoint`, the spawn argv) is **asserted by no test**: `git grep -rln 'endpoint' -- tests/` returns no file | Low (evidence gap) | The control is implemented and the spec claims it (Part A 16.2); the missing assertion is recorded as an evidence finding, not introduced by `v1.17`. Owner `developer`, reopen on the next `monitor.py` change |
| `F4` | `AC-13`'s own command cannot return exactly one row while the closure note quotes the token: `git grep -n 'GRANTED' -- docs/tasks docs/releases \| grep -v WITHHELD` returns **2** rows at this commit - the verdict line of this section and one quotation of the token in [the closure note](acpgen-v2.3.0-closure.md) `:744` (a second quotation, at `:681`, carries the word `WITHHELD` in the same line and is filtered by the command's own `grep -v`, and `:744`'s "0 rows" sentence self-refuted itself at the commit that carries it) | Low (record defect) | Exactly **one** of the two rows is a verdict. Correctable in documentation only, by rewording the surviving quotation so it does not carry the bare token; owner `documentalist`; **condition C-1 below** |

Nothing else surfaced: the five `v1.17` additions hold as declared, the static
scans are clean, the two governance landings carry one `agents/` path each, and
the `DB-19`/`DB-20` -> `DB-21`/`DB-22` renumbering of the designer's two
follow-ups is disclosed in the closure note rather than silent (the older
identifiers still name the Part B generator subjects in
[generate-refusals.md](../design/generate-refusals.md) and
[sql-golden-defects.md](sql-golden-defects.md)).

### 8.6 The known limits, named and weighed

None of these is by itself a ground to withhold; each is named here because a
verdict that hid them would be false.

- **`NT-PARTA-SUITE`** - no Part A section 12 suite exists, so no Part A test
  count, pass rate or "all green" statement is evidence (`R-A-08`). Weighed: this
  verdict rests on the `tests/`-tree run and on direct probes of the clause set,
  and it claims no Part A result.
- **`BLK-POSIX-FIXTURE`** - no POSIX host: the fixture's missing `chmod 0600`
  and the `achat` at-rest permission verdict (`PERMISSIONS_ENFORCED`, the mode
  `0000` read refusal) are asserted by no non-skipped test here, and four of the
  eleven skips are exactly that control. Weighed: `os.umask(0o022)` -> `0o0` on
  this interpreter, so the POSIX mode is not merely unasserted but
  **unmeasurable** on the acceptance host; the control is unproven, not defeated,
  and the repair is out of this pass's scope.
- **`IT-3`** - the at-rest permission control, re-accepted for `v2.3.0` under
  `D-2` with one state token and its trigger named (the first POSIX run at
  default umask asserting `PERMISSIONS_ENFORCED`). Weighed: the re-acceptance is
  time-bound, authorises nothing beyond this version, and this verdict carries
  **no POSIX claim**.
- **`BLK-ORACLE-05` / `BLK-ORACLE-06`** - no DDL executed against a schema and no
  initial load or micro-batch run. Weighed: nothing about Oracle-side execution
  can be claimed, and the credential-free artifact assertion is an in-process
  snapshot fact, not an execution result.
- **`BLK-ODT-07`** - no real ODT object creation, no instance reachable.
  Weighed: the same, for the ODT surface.
- **`BLK-WEB-RENDER`** - no browser rendering, contrast, zoom, 200 % text,
  320 px reflow or screen-reader traversal. Weighed: the loopback front end's
  disclosure residual rides `SE-1`, which is bounded; no WCAG conformance is
  claimed anywhere, and the six blocked subjects still read
  `blocked (BLK-WEB-RENDER)`.
- **`DB-08`** - the phase domain is unenforced at rest: `UPDATE runs SET
  phase='staging'` is accepted. Weighed: it makes a stored `explicit` forgeable
  (`SE-2` residual 5) and it is why `R-A-12` claims boundary enforcement plus
  renderer mapping and never at-rest enforcement; no credential or token is
  affected, and the renderer maps the value, so an out-of-set value cannot reach
  a line (measured: `unknown`).
- **`DB-10`** - `phase_source` reads `unrecorded` for every pre-landing row, so a
  run that did record a choice is not recoverable. Weighed: a historical run's
  provenance may not be cited as evidence; `SE-2` residual 2.
- **`DB-13`** - the bound phase lives in `tokens.step`, a column named for a
  step. Weighed: `step` is `NULL` for every other sandbox action, so no cross-talk
  exists today; `SE-2` residual 6; the reopen trigger is any other use of that
  column.
- **`DB-18`** - `tokens.used = 1` means "consumed by a matching call **or** spent
  by a refused mismatch". Weighed: the spend is the v1.17 control and its price,
  and the consequence sentence `N-6` asks for is carried in section 5 of this
  note and on [docs/monitoring.md](../monitoring.md) (its two copies are the two
  hits the `AC-6` sweep counts), so a reader cannot mistake the column for proof
  that an action ran.
- **`DB-21`** - `start`'s pre-existing path-or-run-id overloading: an argument
  that names a *file* is read as a spec file, so `--phase` applies to the run that
  call creates. Weighed: it cannot write a phase the operator did not name to
  **another** run, and refusal 2 still fires for the run-id form; recorded by the
  designer as `F1`/`DB-19` in the closure note's evidence block and renumbered
  here.
- **`DB-22`** - the GUI status pane is the only text pane without
  `font="TkFixedFont"`, so its columns do not align visually. Weighed: cosmetic;
  the token stays unambiguous as the last field, and the pane carries the same
  logical text as `views.status_lines`.

### 8.7 What this verdict does not claim

- **No Part A section 12 result** (`NT-PARTA-SUITE` is open, `R-A-08`).
- **No POSIX claim** (`BLK-POSIX-FIXTURE`, `IT-3`), and no POSIX mode measured:
  the umask this host reports is `0o0`.
- **No conformance**: no WCAG result, no browser-rendered check, no Oracle or ODT
  execution, no load (`BLK-WEB-RENDER`, `BLK-ORACLE-05/06`, `BLK-ODT-07`).
- **No clean bill on dependencies**: the consultation is a point measurement at
  `2026-12-06T10:43Z`-`10:47Z` over the 13 pinned distributions, nine of which
  have no CPE name and ten of which publish no vendor channel; an advisory
  published after this window is outside it.
- **No approval of anything else**: not of any `BLK-` or `NT-` code, not of any
  `DB-` debt, not of `SE-1`/`SE-2` beyond their being bounded and adequate, and
  not of any blob other than `ef668c20`. A later `spec/` write voids this section.

### 8.8 What this record closes, and the condition to close before publication

**Closed:** `B-3`, and with it `C9`, `C12`, `IT-10` and `IT-11` (section 6),
because each names one owed artifact and all four are this section at one commit.

**`C-1`, to close before publication (record only, no security condition):** the
one surviving quotation of the token in [the closure note](acpgen-v2.3.0-closure.md)
(`:744`) must be reworded so it does not carry the bare token, which leaves
`AC-13`'s command returning exactly one row - the verdict line above.
Owner `documentalist`; it changes no rendered string and no module. This verdict
does not depend on it, and it is not a `spec/` write, so closing it does not void
this section.

### 8.9 Paths changed by this record

`docs/tasks/acpgen-v2.3.0.md` only: the `B-3` condition rows (`C9`, `C12`,
`IT-10`, `IT-11`) and the two framing sentences that would otherwise assert the
verdict is owed (`section 6` preamble, `section 7` first bullet). No file under
`spec/`, `orchestration/`, `acpgen/`, `tests/` or `agents/` is touched; nothing is
committed; `git status --porcelain` after this record shows this one modified
path.
