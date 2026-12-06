# AcpGenerator v2.3.0 — the aggregate task note (T9)

| Key | Value |
| --- | --- |
| Task | `T9` of [the plan](../plans/acpgen-and-monitor-plan.md) revision v7, section 3; final task of the wave |
| Owner | `documentalist`; reviewers `team_lead`, `product_designer`, `itso` |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan). This revision was measured on **2026-12-05** (UTC) at `135cc4b`; the first landing of this note was written at `313f19a`. The worktree was **not** clean while it was measured — this revision's own two files were uncommitted, and so were the two documentation edits of the same pass (`docs/README.md`, `transcript-reader-redaction.md`) — so every figure below is anchored to the commit that carries the code it describes, and section 4.1 states which tree ran the suite |
| Scope | Documentation only. No code file, no test module, no `spec/` text and no `docs/design/` page is edited by this task |
| Request | the release authority [spec/acpgen_and_monitor.spec](../../spec/acpgen_and_monitor.spec); plan sections 3, 4, 5.2, 6 and 10 |
| Authority pin | `sha256` `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, **3079** lines — the constant `tests/test_spec_blob_pin.py` pins at `d876aec`; section 4.5 records the move ([spec-blob-pin.md](spec-blob-pin.md) §5) |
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
→ **18** task rows — delivered by **26** landings on `task/acpgen-v2.3.0`
(`git rev-list --count e26062a..HEAD` → `26`, measured at `135cc4b` with this revision's own files uncommitted,
2026-12-05 UTC). The count is a derivation, never a typed total; section 2
classifies every one of the 26, because a task row and a commit are not the same
unit: two rows carry two commits each, and the branch also carries review and
governance landings that no task row names. Together the 26 do **eight** things an
operator can see
(`sed -n '/^This release carries/,/^Three things/p' docs/tasks/acpgen-v2.3.0.md | grep -c '^[0-9]\+\. \*\*'`
→ `8`, one per numbered item below):

1. **One specification answers the version question.** `spec/acpgen.spec` is
   retired; `spec/acpgen_and_monitor.spec` is the release authority and
   `delivery.spec_release()` reads it through one named constant. Its Part B
   `Component version` row is `2.3.0`, its Part A row and
   `orchestration.__version__` are `1.15.0`, and a test asserts the three
   declarations agree.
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
   (sections 3.6 and 6).
7. **A sandbox child works in the sandbox worktree.** The start call site
   resolves the managed row's path once, so a `sandbox run` spawns its child in
   `resolve_contained(workspace, row["path"])` and an ordinary run in the console
   workspace; the child's own recorded `cwd` proves both (section 3.7).
8. **A hash-pinned install and a committed advisory record.** `requirements.txt`
   is the real input, both locks carry one `--hash=sha256:` pin per distribution,
   and the consultation is a file with a source, a feed and a UTC timestamp per
   source (section 4.6).

Three things the operator must **not** read into this release: no generated SQL
was executed, no ODT object was created, and **no security approval exists** —
in particular none at the blob the implement pass wrote (`8fc1bd41`, 3079 lines).
The blocked items of section 5 and the "never claimed" list of section 7 say so,
and so does section 6's `C9` row: the security verdict at the new blob is owed,
and no verdict taken at `39d7620b` carries over to it (review finding `K-6`).

## 2. The tasks and their notes

Each row is one landing on `task/acpgen-v2.3.0`, in landed order; the second row
records the four commits that predate the plan and were ratified as presence
(`O-1`), so it carries no landing commit of this plan. The note is the task's own
record; this note cites it rather than restating it.

The table has **four kinds of row**, and the count of each is a derivation:

| Kind | Rows | Landings | Derivation |
| --- | --- | --- | --- |
| **plan task** — one row per plan §3 task row, with the commits that carry it | `T0`…`T11`, 18 task rows | **20** | `git rev-list --count e26062a..2c957dd` → `20`: two rows carry two commits (`T1a` = `324b7b9` + `fed055d`, `T10b` = `64effed` + `a1ac68c`), and `2c957dd` closes the design pair's residue |
| **review record** — the independent acceptance and security review's two passes | 2 | **2** | `git log --oneline e26062a..HEAD \| grep -c '^[0-9a-f]* docs(review)'` → `2` (`3a9a07f`, `1fae4ea`) |
| **record** — governance profile landings that belong to no plan task | 1 | **2** | `git log --oneline e26062a..HEAD \| grep -c 'delivery-first'` → `2` (`4621a3f`, `b593ac1`) |
| **implement** — the landings of this pass | 2 | **2** | `d876aec` (landing A), `135cc4b` (landing B, the re-pin) |
| **total** | | **26** | `git rev-list --count e26062a..HEAD` → `26`, measured at `135cc4b` |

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
python.exe -m orchestration 1.15.0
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
`RAW`); `--raw` prints the stored redacted JSONL unchanged. The width is 80 for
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
`cookie` (`K-2`). Measured at `135cc4b` on win64 CPython 3.14.7 through the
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
{'set-cookie': 'opaque'}
```

The last line is the residue, not an oversight: the key stage is an
**exact-membership** test, so the hyphen-family **dict key** `{"set-cookie": …}`
stays readable and is named by `BLK-REDACT-OPEN-KEYS` (section 5), whose row
carries it. The frozen format table and the per-shape evidence are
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

```text
$ cd /mnt/c/DEV/AcpGenerator/tests
$ ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t . -v
…
Ran 1325 tests in 51.681s

OK (skipped=11)
```

**Model of that figure:** win64 CPython 3.14.7 (`MSC v.1944 64-bit`,
`Windows-11-10.0.26300-SP0`), repository `.venv`, at commit `135cc4b`,
2026-12-05 UTC, exit 0. The run was taken with `discover … -v` so the skip lines
are visible, and the summary line above is quoted from it unchanged. When it ran,
the only file differing from `d876aec` in the worktree was
`tests/test_spec_blob_pin.py`, whose content is exactly what `135cc4b` commits,
so the tree that ran is the tree at `135cc4b`. **This result is valid on this
host only** — "suite green" never stands alone: it is "green on win64 only",
because the POSIX run is a cross-check that does not exist and its fixture defect
is `BLK-POSIX-FIXTURE` (section 5). The same tree also collects under `pytest`:
`python -B -m pytest tests --collect-only -q` → `1325 tests collected`.

**The eleven skips, by test id** (measured: the `-v` run's `skipped '…'` lines,
win64 CPython 3.14.7 at `135cc4b`). The set is declared and asserted by set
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
| Redaction shapes | `tests/test_orchestration_redaction.py` | one positive and one prose negative per shape, red before green; `ArgvArrayTest` adds one fixture per flag spelling (`--password`, `-password`, `--password=`, `--db-password`, `--api-key`), one prose negative, a red-before-green control, the writer's own stored file, and every read surface (`--raw`, CLI pretty, MCP, GUI tail) |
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
| Authority blob | `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, 3079 lines | `sha256sum spec/acpgen_and_monitor.spec`; `wc -l spec/acpgen_and_monitor.spec` |
| Pinned commit of that blob | `d876aec4d3c3dc0a8d202b2501b9fff2568f97a9` (`tests/test_spec_blob_pin.py`, set by landing `135cc4b`) | `git rev-parse HEAD` at that landing; the test re-hashes `git show <PINNED_COMMIT>:spec/…` and the on-disk text, and requires both to equal the constant |
| Component spec | `spec/monitoring.spec`, `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, 127 lines — **unchanged** by the implement pass | the same two commands |
| Component version | `orchestration.__version__` = `1.15.0`; Part B `Component version` = `2.3.0` | `python -m orchestration --version`; `python -m acpgen --version` |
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
- The consultation is committed: [../dependency-advisories.md](../dependency-advisories.md)
  (OSV queried 2026-12-05T23:34:15Z, GitHub Advisory Database 2026-12-05T23:41:28Z,
  CISA KEV catalog `2026.12.04` downloaded 2026-12-05T23:41:37Z; **zero**
  advisories and zero KEV entries for the **13** pinned distributions, with one
  discriminating control row per source). `13` is the sum of the two closures,
  `8 + 5`, and `grep -c 'zero advisories' docs/dependency-advisories.md` → `1`.
  The record is a **consultation**, not a security verdict: the ITSO's assessment
  of `IT-11` is outstanding (section 6).

**The stale count of `V-14`, re-run.** The note's `IT-11` evidence used to say
that a grep for the advisory vocabulary returned "the plan, two task notes stating
the requirement and this note". Re-run at `135cc4b` on 2026-12-05 (UTC):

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
other writers edit `docs/` in the same pass (`git status --porcelain` listed
`docs/README.md` and `docs/tasks/transcript-reader-redaction.md` as modified while
this note was being written, neither of them by this task), so it is quoted with
its command and its moment rather than as a fact about the repository.

## 5. Blocked items

Every code the plan carries is here, with what it denies and who owns it. A code
is never joined with "passed" anywhere in this repository.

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
| `BLK-REDACT-OPEN-KEYS` | A secret under a key **outside the closed nine** is masked only when its value carries a shape: `{"client_secret": "opaque"}` keeps its value. It also now names the **hyphen-family dict key** the key stage cannot reach: the stage is an exact-membership test, so `{"set-cookie": "opaque"}` stays readable even though `set-cookie:` in **text** is masked (measured, section 3.6) | `T2b`'s residue, widened by `K-2`; reopen with a key stage that normalises `-` to `_` (then this form closes) or with a further authority write |
| `BLK-REDACT-PROSE-VALUE` | A letters-only value after a bare scheme word stays readable: `Basic dXNlcjpwYXNz` is unchanged, `Basic dXNlcjpwYXNzMQ==` is masked | `T2b`'s residue; reopen with a shape rule that separates prose from a base64 credential |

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
`authority@8fc1bd41` (3079 lines, pinned at `d876aec`) and the named artifact
carries it. `open` means it does not, or that half of it is a verdict owed at this
blob. Every `open` row names what would close it. No row joins a blocked code with
a pass, and **no row may read `closed` as an approval**: `C9`, `C12`, `IT-10` and
`IT-11` are the security dimension's rows, and the security verdict at the new
blob is owed (review finding `K-6`).

| Condition | Source | Requirement | Owner task | Evidence: artifact, command, pinned blob | State |
| --- | --- | --- | --- | --- | --- |
| **C1** | request §5.2/§16.8/§16.10; plan §4.3 | One closed label set, one shape per label, `TOOL <name>` superseded on both render paths, absent fields `-`, missing timestamp `--:--:--`, `RAW` defined | `T1b-1` (norm), `T2` (code) | authority §5.2 `R-A-01` at `authority@8fc1bd41`; `grep -c 'TOOL <' spec/acpgen_and_monitor.spec` → `1` (the supersession sentence); `tests/test_spec_truthup.py`; `tests/test_orchestration_transcripts.py` | closed |
| **C2** | measured duplicate `v1.12`; plan §4.3 | One identifier per normative block: renderer `v1.15`, `S1-20`, `S1-21`, §13 rows for `v1.10`, `v1.11`, `v1.14`, `v1.15` keyed by subject, the Status row naming both namespaces | `T1b-1`, `T1b-1a` | `grep -c 'v1\.12' spec/acpgen_and_monitor.spec` → `3`, being the rename record in the amendment trail, the §13 row keyed by `v1.12`, and the `### 16.12` heading itself; `grep -c 'S1-21'` → `3`; `tests/test_spec_truthup.py` | closed |
| **C3** | `agents/spec_specialist.md` §1.2, §1.4, §1.5 | Requirement IDs, one RFC 2119 keyword and one acceptance check inside each amended block; the document-wide retrofit recorded as out of scope | `T1b-1`, `T1b-1a` | the amended blocks carry `R-A-01`, `R-A-02`, `R-A-03`, `R-A-11` (authority §5.2 and §7) and one out-of-scope sentence; `tests/test_spec_truthup.py` asserts per-block identifiers. Amendment-scoped by decision: the document-wide retrofit is recorded as out of scope, not performed | closed |
| **C4** | request §16.5/§16.8, refuted by measurement; plan §1.5 | "Redaction is unchanged" made true: the sentence, `views.transcript_text` and `monitor._tail_reset` agree, the masked form `key: ***REDACTED***` is norm text, the key set is derived once | `T1b-1` (norm), `T2`/`T2b` (code), `T11` (agreement), implement pass (`K-1`, `K-2`) | authority §16.8 `R-A-03` at `authority@8fc1bd41`, which now states the argv positional rule and carries nine key names; `tests/test_orchestration_redaction.py` including `ArgvArrayTest` (one fixture per flag spelling, one prose negative, a red-before-green control, the writer's own stored file, every read surface); the key-set agreement in `tests/test_spec_blob_pin.py` reads the set out of `R-A-03` and compares it with `redact()` | closed |
| **C5** | operator addition OD-16 A, not request-sourced | Part A console width rule: one clause citing Part B §5.2 item 8, a soft budget of 80, a preserved-token floor, a three-step clip order; a line over 80 exists only when it carries a preserved token | `T1b-2` (norm), `T2` (code) | the Part A width clause; `awk 'length($0) > 80' docs/design/demo/expected/12-render-transcript.txt` → 2 lines, both carrying timestamps, labels, status words and `USAGE` field names; `tests/test_orchestration_transcripts.py` | closed |
| **C6** | `AGENTS.md` Language + Q1 = A | Part C's disposition, its §0 inversion, its normative home, and the byte-identity record pinned to a commit | `T1b-1` | `grep -c '^## Part C — ' spec/acpgen_and_monitor.spec` → `1`; `spec/monitoring.spec` is English and carries a `Component version` row (`grep -c '^| *Component version' spec/monitoring.spec` → `1`) with no `Version` row (`grep -c '^| *Version' spec/monitoring.spec` → `0`); `S1-20` records the one-shot, commit-pinned byte identity in the authority's §1.4 table | closed |
| **C7** | request §15, Q2, `S1-19` | The self-citations, the self-link and the dead link: an exact occurrence set, the false self-identification gone, the dead test link retired | `T1b-1` | `grep -c 'spec/acpgen\.spec\|tests/test_orchestration\.py' spec/acpgen_and_monitor.spec` → `2`: the retired path stated as retired, and `S1-19`'s rename record. `git ls-files tests \| grep -c 'test_orchestration.py$'` → `0` | closed |
| **C8** | request §12/§13 | Version self-declaration: §13 rows, the Status row, the false "no `tests/` tree is tracked" sentence corrected, the §12 unmet list, Part B references, the Mermaid diagram dropped | `T1b-1` (rows, sentence), `T1b-2` (statuses) | `git ls-files tests \| wc -l` → `114` (the sentence now matches); `grep -c 'mermaid' spec/acpgen_and_monitor.spec` → `0` | closed |
| **C9** | `agents/team_lead.md` §11 under O-2 | The verdict re-issued against the frozen blob that is approved, with a record per phase of verdict + sha256 + line count + interpreter + platform + umask | process: every landing | the pins in each note (for example [spec-truthup-format.md](spec-truthup-format.md), [sandbox-env.md](sandbox-env.md)); `tests/test_spec_blob_pin.py` carries the blob and the commit | **open** — every landing carries its pin, but no gate verdict is a pass: the `spec_specialist` gate has returned FAIL at every re-issue, and the current blob has no ITSO verdict. Closing it needs a re-issued verdict at `authority@8fc1bd41`, and no part of the `39d7620b` verdict carries over (`K-6`) |
| **C10** | `37e826e` added 19 normative lines with no identifier | The `v1.14` governance amendment: requirement ID, RFC 2119 keyword, acceptance check, Status-row mention, and the statement that it is a governance amendment with no capability | `T1b-1` | the `v1.14` block in the authority's amendment trail carries its ID, keyword and check; the Status row names `v1.14`; the ITSO's FAIL record is quoted verbatim in [plan-hygiene.md](plan-hygiene.md) §8 | closed |
| **C11** | Q3 = A and the measured absence of any derivation | The coupling rule written once, V5 given its disambiguating sentence, the agreement requirement made normative and asserted | `T1b-2`, `T1b-3` | the coupling rule in the authority; `python -m orchestration --version` → `1.15.0`; `tests/test_orchestration_component_version.py` with four planted violations | closed |
| **C12** | ITSO under O-2's live writers | The security clause set pinned to a reviewed blob: sha256 and line count as a declared constant, the enumerated headings asserted by set equality, the re-pin procedure written down | `T11`, with the procedure in `AGENTS.md` from `T0`; pin moved by the implement pass (`K-2`) | `tests/test_spec_blob_pin.py`: `PINNED_COMMIT` `d876aec`, `8fc1bd41…`, 3079 lines, **eight** locators (the eighth is `### 16.8`, which `K-2` enumerated), set equality, red on absent, on a declared prefix at another section number, on a renamed or reworded declared heading and on a duplicate — **not** on a novel-title heading (`V-10`/`S-11`, measured in section 4.3); [spec-blob-pin.md](spec-blob-pin.md) §5 | **open** — the pin control is landed and green at the new blob; the "reviewed" half is owed, because the implement pass wrote the security clause set (`R-A-03` widened to nine names, the argv positional rule added, `### 16.8` enumerated) and a write voids the verdict until re-review at `8fc1bd41`. The security verdict there is owed, not granted (`K-6`) |
| **C13** | `agents/product_designer.md` §4, `agents/spec_specialist.md` §1.11, the ITSO's blocked-subject rule | Design artifacts derivative and never a second source; key set equals the norm's; one `Derived from:` locator per artifact; exactly one verdict token per checklist row; no row marks a blocked subject met | `T10a`, `T10b` | `tests/test_design_checklist.py` (five `surface:` markers, verdict tokens, planted row carrying both tokens reddens); `tests/test_design_asbuilt.py` (fence bytes, one locator); six checklist subjects read `blocked (BLK-WEB-RENDER)` | closed |
| **IT-1** | plan §8 `itso` row: the numeral contradiction | The security condition set is enumerated, never counted; every total is a derivation | `T0`, `T9` | [plan-hygiene.md](plan-hygiene.md) §7 enumerates eleven; this section's three commands derive 13 + 11 = 24 and the table carries one row per condition | closed |
| **IT-2** | plan §8 `itso` row: the `file_mode_ok` coverage correction | `file_mode_ok` takes `platform` and both branches are asserted unskipped on win64; the POSIX failure is a fixture defect, not a guard gap | `T9` (Known limitations); `developer` when `BLK-POSIX-FIXTURE` reopens | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_acpgen_discovery_live.FileModeTests` → `Ran 3 tests`, `OK`, no skip; the two subjects are stated in section 5 and in [../releases/v2.3.0.md](../releases/v2.3.0.md). The documentation duty is this task's; the fix itself stays `blocked (BLK-POSIX-FIXTURE)` | closed |
| **IT-3** | plan §8 `itso` row: the unasserted at-rest permission control | `PERMISSIONS_ENFORCED` and the mode-`0000` read refusal have no non-skipped assertion on the acceptance host | no task in this plan closes it; `developer` when reopened | the five skipped ids in section 4.1 (four `test_achat_state.PermissionTests`, one `test_achat_exitcodes.UnreadableStoreTests`) | **open** — closes with the first POSIX run asserting `PERMISSIONS_ENFORCED` |
| **IT-4** | plan §8 `itso` row: the `BLK-POSIX-MODE-01/02` duplication | The existing codes are cross-referenced, never re-declared | `T9` | section 5's row names both codes and cross-references them; `grep -n BLK-POSIX-MODE acpgen/*.py` → 4 lines in 3 modules (`config.py`, `deploy.py`, `log.py`) | closed |
| **IT-5** | plan §8 `itso` row: the display refusal and the `ssh -X` conflict | The refusal is defined: `:N` local, loopback TCP a forwarded display requiring the grant, any other host refused, `XAUTHORITY` only with a display grant, no value echoed | `T2c` | `tests/test_orchestration_sandbox.py`; the measured line `Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.` in [sandbox-env.md](sandbox-env.md) §2 | closed |
| **IT-6** | plan §8 `itso` row with OD-17 and precedence rule 2 | The three display variables are a run-scoped grant deleted when the run ends, and the allowlist is handed to the spawn | `T2c` | the set-equality test over `child.keys() == ENV_ALLOWLIST ∪ granted`, granted and ungranted, plus the authority's §19 amendment in the same commit | closed |
| **IT-7** | plan §8 `itso` row: the checklist blocked-subject rule | No design artifact marks a subject a blocked item denies; one verdict token per row; the six blocked WCAG subjects read `blocked (BLK-WEB-RENDER)` | `T10a`, `T10b` | `tests/test_design_checklist.py` with one planted violation per assertion | closed |
| **IT-8** | plan §8 `itso` row: the synthetic-data sentence for design artifacts | Design artifacts, the demo and its expected output are synthetic; the demo touches no `conn.yaml`, database or live session, and says so | `T10a`, `T10b` | `docs/design/demo/demo.py` and its re-run (section 3.2); the sentence is in the artifacts | closed |
| **IT-9** | plan §4.3 `C4` with §1.5's measurement | One redaction invariant across reset and delta; the closed key set derived once from the authority; the masked form is norm text; no surface un-masks | `T1b-1`, `T2`/`T2b`, `T11`, implement pass (`K-1`, `K-2`) | `tests/test_orchestration_redaction.py` per shape with a red-before-green control, now including `ArgvArrayTest`: an argv secret is masked in the stored JSONL, on `--raw`, on the CLI pretty path and on every read surface, and the flag spellings `--password`, `-password`, `--password=`, `--db-password` and `--api-key` each carry a fixture; the `R-A-03` sentence at `8fc1bd41`; the key-set agreement of `tests/test_spec_blob_pin.py`, which now reads **nine** names | closed |
| **IT-10** | plan §4.3 `C12`, the pin the ITSO required under O-2 | The security clause set is pinned to a reviewed blob: declared constant, enumerated headings, re-pin procedure written down | `T11`; procedure in `AGENTS.md` from `T0` | as `C12`; [spec-blob-pin.md](spec-blob-pin.md) §1 and §5, and the re-pin record in this note's section 4.5 | **open** for the same single reason as `C12`: the mechanism is closed and re-aimed at `8fc1bd41` (the pin moved in landing `135cc4b`), and the re-review at that blob is owed. Nothing carries over from `39d7620b` |
| **IT-11** | plan §8 `itso` row: OD-9 still outstanding | The dependency-advisory consultation (OSV/NVD/GHSA/KEV with source, feed and timestamp) and a hash-pinned complete lock, executed before the implement boundary | `team_lead` coordinates, `itso` owns it; delivered by the implement pass (`K-4`) | **Delivered**: `requirements.txt` names the two direct requirements; `requirements.lock` is the eight-distribution closure and `requirements-db.lock` the five-distribution `db` extra, one `--hash=sha256:` pin each (`grep -c '^[A-Za-z].*=='` → `8` and `5`; `grep -c '^    --hash=sha256:'` → `8` and `5`; `wc -l` → `27` and `24` lines); the editable VCS requirement is removed; the consultation is [../dependency-advisories.md](../dependency-advisories.md) with a UTC timestamp per source (OSV 2026-12-05T23:34:15Z, GitHub Advisory 2026-12-05T23:41:28Z, CISA KEV `2026.12.04` downloaded 2026-12-05T23:41:37Z) and zero advisories for the 13 pinned distributions. What the record does **not** carry is a security assessment | **open** — the requirement is delivered, and the ITSO's assessment of the record is outstanding; no sentence here may read that assessment as granted (`K-6`) |

## 7. What this note does not claim

- **No security approval.** The ITSO withheld the condition set at every review
  to date, including the plan's final revision; no exception was granted. The
  blob pin is a movement detector, not a verdict. The implement pass wrote the
  security clause set, so the blob moved from `39d7620b` to `8fc1bd41`, and **no
  security verdict exists at the new blob**: nothing in this note, in section 6's
  `closed` rows or in the release document may be read as one (`K-6`). A granted
  verdict at `8fc1bd41` is the ITSO's to issue, and it has not been issued.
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
  published after 2026-12-05 is outside it, and the ITSO's assessment is
  outstanding (section 6, `IT-11`).
- **No typed total** for the condition set, the skip set or any test count: each
  is a derivation whose command is printed with it.
