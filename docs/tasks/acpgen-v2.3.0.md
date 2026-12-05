# AcpGenerator v2.3.0 — the aggregate task note (T9)

| Key | Value |
| --- | --- |
| Task | `T9` of [the plan](../plans/acpgen-and-monitor-plan.md) revision v7, section 3; final task of the wave |
| Owner | `documentalist`; reviewers `team_lead`, `product_designer`, `itso` |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan), tree clean at `313f19a` when this note was written |
| Scope | Documentation only. No code file, no test module, no `spec/` text and no `docs/design/` page is edited by this task |
| Request | the release authority [spec/acpgen_and_monitor.spec](../../spec/acpgen_and_monitor.spec); plan sections 3, 4, 5.2, 6 and 10 |
| Authority pin | `sha256` `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376`, **3074** lines — the constant `tests/test_spec_blob_pin.py` pins at `fc5fc24` and still measures on disk ([spec-blob-pin.md](spec-blob-pin.md)) |
| Host | win64 CPython **3.14.7** (`MSC v.1944 64-bit`, `Windows-11-10.0.26300-SP0`), repository `.venv`; `git`, `sha256sum`, `wc -l`, `grep` and `sed` rows are WSL2 on the same worktree |

Every numeral below carries the command that produced it and the host it was
measured on. A statement I did not measure is labelled `claimed by <role>`, and a
subject a blocked item denies carries its `blocked (<code>)` label; no figure in
this note is typed from memory.

## 1. The operator-visible outcome

This release carries the plan's section 3 task set —
`sed -n '/^## 3\./,/^## 4\./p' docs/plans/acpgen-and-monitor-plan.md | grep -c '^| \*\*T'`
→ **18** task rows — landed as **18** commits on `task/acpgen-v2.3.0`
(`git rev-list --count e26062a..313f19a` → `18`) that together do five things an
operator can see:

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
   publication, one `manifest.json` naming the three phases, one summary count
   derived from the tree.
5. **The sandbox spawn environment is default-deny with a run-scoped display
   grant**, and the refusal for a display it cannot grant is defined, printed
   once, and never echoes the value.

Three things the operator must **not** read into this release: no generated SQL
was executed, no ODT object was created, and no security approval exists. The
blocked items of section 5 and the "never claimed" list of section 7 say so.

## 2. The tasks and their notes

Each row is one landing on `task/acpgen-v2.3.0`, in landed order; the second row
records the four commits that predate the plan and were ratified as presence
(`O-1`), so it carries no landing commit of this plan. The note is the task's own
record; this note cites it rather than restating it.

| Task | Subject | Note | Landing |
| --- | --- | --- | --- |
| `T0` | Governance: `spec_specialist` registered at four sites, Part C owner, blob-pin rule, enumerated `IT-1`…`IT-11` | [plan-hygiene.md](plan-hygiene.md) | `fecd5ed` |
| `T0` | The three absorbed commits, ratified as presence | [absorbed-commit-a116679.md](absorbed-commit-a116679.md) | `69902f5`, `a116679`, `61a24be`, `37e826e` |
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
| `T2c` | Default-deny spawn env, run-scoped display grant, defined refusal | [sandbox-env.md](sandbox-env.md) | `bd20f50` |
| `T1b-2` | Code-dependent text, coupling rule, component `1.15.0` | [spec-truthup-format.md](spec-truthup-format.md) | `fc5fc24` |
| `T1b-3` | Component-version agreement test, four planted violations | [component-version-agreement.md](component-version-agreement.md) | `a70dadd` |
| `T11` | Reviewed-blob pin and the key-set agreement | [spec-blob-pin.md](spec-blob-pin.md) | `313f19a` |
| `T9` | This note, the changelog, the version document, the in-place corrections | this file, [../releases/v2.3.0.md](../releases/v2.3.0.md) | this landing |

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

In a workspace holding `acp_model.yaml` and `metadata/`, with no `conn.yaml`:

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
by `validate` and `generate`, for example
`Error: acp_model.yaml: satellite SAT_CUSTOMER_CDC has no attribute column`
(captured in `docs/design/demo/expected/07-…` and `08-…`, exit 1, no `out/`).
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
`key: ***REDACTED***`; a stored `command` keeps the argv form `***`. The
frozen format table and the per-shape evidence are
[transcript-renderer.md](transcript-renderer.md) section 4 and
[transcript-reader-redaction.md](transcript-reader-redaction.md).

### 3.7 A sandbox run with a display (`T2c`)

```text
$ .venv/Scripts/python.exe -B -m orchestration sandbox run NAME "REQUEST"
$ DISPLAY=example.invalid:0 .venv/Scripts/python.exe -B -m orchestration sandbox run NAME "REQUEST"
Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.
```

The child's environment is the eleven-name allowlist (`sandbox.ENV_ALLOWLIST`)
plus the grant; nothing else is inherited, and the grant is deleted when the run
ends. Evidence: [sandbox-env.md](sandbox-env.md) section 2 and section 3.

## 4. Verification evidence

### 4.1 The acceptance run

```text
$ cd /mnt/c/DEV/AcpGenerator/tests
$ ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
Ran 1315 tests in 49.439s

OK (skipped=11)
```

Host: win64 CPython 3.14.7 (`MSC v.1944 64-bit`,
`Windows-11-10.0.26300-SP0`). The working tree was clean
(`git status --porcelain` empty) when the suite ran, before this task's
documentation files existed. **This result is valid on this host only** — "suite
green" never stands alone: it is "green on win64 only", because the POSIX run is
a cross-check and its fixture defect is `BLK-POSIX-FIXTURE` (section 5). The same
tree also collects under `pytest`:
`python -B -m pytest tests --collect-only -q` → `1315 tests collected`.

The eleven skips are a declared set, not a count, and
`tests/test_orchestration_transcripts.py` asserts set equality against
`SKIPPED_TESTS` with an un-skip control:

| Reason (declared) | Ids | Subject |
| --- | --- | --- |
| `the pty harness needs a POSIX pseudo-terminal` | 6 | 5 in `test_achat_confirm.py`, 1 in `test_achat_token_surface.py` |
| `a Windows interpreter cannot deny read access to a 0000 file` | 1 | `test_achat_exitcodes.UnreadableStoreTests` |
| `a Windows interpreter carries no POSIX owner-only mode` | 4 | `test_achat_state.PermissionTests` |

The last five are the at-rest permission control of `IT-3`: they are skipped on
win64 by platform, which is why no non-skipped test asserts
`PERMISSIONS_ENFORCED` there.

### 4.2 The runnable render of the release

`docs/design/demo/demo.py` replays seventeen captured files and diffs them
against the committed tree: `17 files`, `validate/generate refusal parity:
identical`, `four renderer surfaces at width 80: byte-identical`, `diff against
docs/design/demo/expected: empty`, exit 0 (section 3.2). It is a check that can
fail: one changed byte in any captured file reddens it, and
`tests/test_design_asbuilt.py` compares the as-built fences against the same
sources.

### 4.3 The planted-control discipline

Every control this release added is demonstrated fail-able. A green assertion
nobody has seen red is not evidence.

| Control | Where | What must redden it |
| --- | --- | --- |
| Authority uniqueness | `tests/test_spec_authority.py` | a second `Version` row planted in a temporary copy of `spec/` |
| Label set and identifiers | `tests/test_spec_truthup.py` | deleting the supersession sentence; restoring the old `_render_item` branch |
| Component agreement | `tests/test_orchestration_component_version.py` | four planted violations: cell bumped alone, module left alone, §16.12 left alone, a duplicated `Component version` row (locator cardinality) |
| Reviewed blob and key set | `tests/test_spec_blob_pin.py` | an absent security heading, a stray one at another section number, a key the detector drops or masks beyond the authority's list |
| Renderer shapes | `tests/test_orchestration_transcripts.py` | a fixture carrying ESC and BEL; a reset path that stops redacting; the skip set with one test un-skipped |
| Redaction shapes | `tests/test_orchestration_redaction.py` | one positive and one prose negative per shape, red before green |
| Sandbox environment | `tests/test_orchestration_sandbox.py`, `tests/test_orchestration_state.py` | a display variable back in the static allowlist; a child that inherits the console environment; the sentinel variable absent without a grant |
| GUI navigation and reflow proxy | `tests/test_acpgen_gui.py` | a deleted `nav` link (0), a duplicated one (2), an inline `style="width:960px"` |
| Selection keys | `tests/test_acpgen_selection.py` | a planted key the code rejects, and a code key section 7 omits |
| Generated SQL shape | `tests/test_acpgen_sql_validity.py` | a `.` before `(`, a `[` or `]`, a bare `None`/`True`/`False` in any generated `.sql` |
| Hub key list | `tests/test_acpgen_hub_uniqueness.py` | the golden DDL key list, the hash-key-only guard, the section 10.3 rule located by heading |
| Design derivative rule | `tests/test_design_checklist.py` | a row carrying both `blocked` and `met`; a page whose `Derived from:` locator resolves to no heading or to two |

### 4.4 The pins

| Pin | Value | Command |
| --- | --- | --- |
| Authority blob | `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376`, 3074 lines | `sha256sum spec/acpgen_and_monitor.spec`; `wc -l spec/acpgen_and_monitor.spec` |
| Pinned commit of that blob | `fc5fc24d5f31a782ffae722ceb0b66cde07693c4` (`tests/test_spec_blob_pin.py`) | `git rev-parse HEAD` at `T1b-2`; the pin is unchanged since, and the test asserts the on-disk blob still hashes to it |
| Component spec | `spec/monitoring.spec`, `8140ed22…`, 127 lines | the same two commands |
| Component version | `orchestration.__version__` = `1.15.0`; Part B `Component version` = `2.3.0` | `python -m orchestration --version`; `python -m acpgen --version` |
| Release version | `v2.3.0` | `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` |

A pin detects **movement** of a blob; it is not a judgement of the text and not
a security verdict. The re-pin procedure is in
[AGENTS.md](../../AGENTS.md), "Specification custodianship and the blob pin".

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
| `BLK-POSIX-FIXTURE` | See the block below: the fixture's missing `chmod 0600` and the `achat` at-rest permission verdict a win64 host cannot assert | owner `developer` when reopened; evidence by a second `tester` session, reviewed by `itso` |
| `BLK-POSIX-MODE-01`, `BLK-POSIX-MODE-02` | The POSIX at-rest permission verdicts, already declared in `acpgen/config.py`, `acpgen/deploy.py` and `acpgen/log.py` | **cross-referenced, never duplicated** by `BLK-POSIX-FIXTURE`; measured: `grep -n BLK-POSIX-MODE acpgen/*.py` → 4 lines in 3 modules |
| `NT-PARTA-SUITE` | The Part A suite: it does not exist | recorded, not built (OD-14); the authority's section 12 sentence now states only what is tracked |
| `NT-PARTA-PRESENT` | The presence claims for Part A's own surfaces — `about_text()`, `format_agent`, `agents_list_text([])` and the §16.12 embedding — as tested obligations | recorded; owner `tester`, reopen when Part A's suite is scheduled |
| `NT-PARTA-GUARD` | The guard claims of Part A (no-signal scan, `agents list` purity, kill guard, MCP token gate) as tested obligations | recorded; owner `tester`, reopen with the same suite |
| `BLK-REDACT-OPEN-KEYS` | A secret under a key outside the closed eight is masked only when its value carries a shape: `{"client_secret": "opaque"}` keeps its value | `T2b`'s residue; reopen when the closed key set is widened in the authority |
| `BLK-REDACT-PROSE-VALUE` | A letters-only value after a bare scheme word stays readable: `Basic dXNlcjpwYXNz` is unchanged, `Basic dXNlcjpwYXNzMQ==` is masked | `T2b`'s residue; reopen with a shape rule that separates prose from a base64 credential |

**`BLK-POSIX-FIXTURE`, in full.** It carries **two subjects, kept distinct**.
(1) *The fixture*: `tests/test_acpgen_discovery_live.py` writes `conn.yaml` with
`write_text` and never `chmod 0600`, so `acpgen/config.py`'s `file_mode_ok`
returns `REFUSED_WORLD_READABLE` on a POSIX host with a permissive umask — a
test defect, fixed in one line, **not authorised by this plan**. (2) *The at-rest
permission control*: on win64 `achat/monitoring/state.py` returns
`PERMISSIONS_DEGRADED` by platform, so `PERMISSIONS_ENFORCED` and the mode-`0000`
read refusal are asserted by no non-skipped test. **The ITSO's acceptance, in its
own words:** "Accepted residual risk, time-bound to v2.3.0's implement boundary;
`BLK-POSIX-FIXTURE` is a control, not a waiver: it changes no code, widens no
claim, and no check may say 'suite green' without 'win64 only' in the same
sentence." **Expiry:** the acceptance expires at the implement boundary, and an
expired-unreopened acceptance blocks the `v2.3.0` release. **Reopen trigger:** the
first POSIX run at default umask, at a pinned commit, showing 0 failures and 0
errors **and** asserting `PERMISSIONS_ENFORCED`. No POSIX run is required at the
implement boundary.

**Named residues, carried without a code because they are behaviour, not an
unmeasured claim:**

- **`WAYLAND_DISPLAY` without `XDG_RUNTIME_DIR`.** `XDG_RUNTIME_DIR` is not in
  the allowlist, so a `WAYLAND_DISPLAY` grant alone cannot open a Wayland
  surface. Recorded in [sandbox-env.md](sandbox-env.md) and in the authority's
  §19; not fixed, because the fix is an environment decision rather than a
  document.
- **A sandbox run's working directory.** A `sandbox run` spawns in the sandbox
  worktree, and the child's `cwd` is not part of the env allowlist contract: a
  tool that writes a relative path writes it inside the worktree, which is
  isolation of the code tree, not of the credentials. Recorded in the same note
  and in [docs/monitoring.md](../monitoring.md)'s sandbox section.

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
`authority@39d7620b` (3074 lines) and the named artifact carries it. `open`
means it does not, or that half of it is a verdict owed at this blob. Every
`open` row names what would close it. No row joins a blocked code with a pass.

| Condition | Source | Requirement | Owner task | Evidence: artifact, command, pinned blob | State |
| --- | --- | --- | --- | --- | --- |
| **C1** | request §5.2/§16.8/§16.10; plan §4.3 | One closed label set, one shape per label, `TOOL <name>` superseded on both render paths, absent fields `-`, missing timestamp `--:--:--`, `RAW` defined | `T1b-1` (norm), `T2` (code) | authority §5.2 `R-A-01` at `authority@39d7620b`; `grep -c 'TOOL <' spec/acpgen_and_monitor.spec` → `1` (the supersession sentence); `tests/test_spec_truthup.py`; `tests/test_orchestration_transcripts.py` | closed |
| **C2** | measured duplicate `v1.12`; plan §4.3 | One identifier per normative block: renderer `v1.15`, `S1-20`, `S1-21`, §13 rows for `v1.10`, `v1.11`, `v1.14`, `v1.15` keyed by subject, the Status row naming both namespaces | `T1b-1`, `T1b-1a` | `grep -c 'v1\.12' spec/acpgen_and_monitor.spec` → `3`, being the rename record in the amendment trail, the §13 row keyed by `v1.12`, and the `### 16.12` heading itself; `grep -c 'S1-21'` → `3`; `tests/test_spec_truthup.py` | closed |
| **C3** | `agents/spec_specialist.md` §1.2, §1.4, §1.5 | Requirement IDs, one RFC 2119 keyword and one acceptance check inside each amended block; the document-wide retrofit recorded as out of scope | `T1b-1`, `T1b-1a` | the amended blocks carry `R-A-01`, `R-A-02`, `R-A-03`, `R-A-11` (authority §5.2 and §7) and one out-of-scope sentence; `tests/test_spec_truthup.py` asserts per-block identifiers. Amendment-scoped by decision: the document-wide retrofit is recorded as out of scope, not performed | closed |
| **C4** | request §16.5/§16.8, refuted by measurement; plan §1.5 | "Redaction is unchanged" made true: the sentence, `views.transcript_text` and `monitor._tail_reset` agree, the masked form `key: ***REDACTED***` is norm text, the key set is derived once | `T1b-1` (norm), `T2`/`T2b` (code), `T11` (agreement) | authority §16.8 `R-A-03`; `tests/test_orchestration_redaction.py`; the key-set agreement in `tests/test_spec_blob_pin.py` reads the set out of `R-A-03` and compares it with `redact()` | closed |
| **C5** | operator addition OD-16 A, not request-sourced | Part A console width rule: one clause citing Part B §5.2 item 8, a soft budget of 80, a preserved-token floor, a three-step clip order; a line over 80 exists only when it carries a preserved token | `T1b-2` (norm), `T2` (code) | the Part A width clause; `awk 'length($0) > 80' docs/design/demo/expected/12-render-transcript.txt` → 2 lines, both carrying timestamps, labels, status words and `USAGE` field names; `tests/test_orchestration_transcripts.py` | closed |
| **C6** | `AGENTS.md` Language + Q1 = A | Part C's disposition, its §0 inversion, its normative home, and the byte-identity record pinned to a commit | `T1b-1` | `grep -c '^## Part C — ' spec/acpgen_and_monitor.spec` → `1`; `spec/monitoring.spec` is English and carries a `Component version` row (`grep -c '^| *Component version' spec/monitoring.spec` → `1`) with no `Version` row (`grep -c '^| *Version' spec/monitoring.spec` → `0`); `S1-20` records the one-shot, commit-pinned byte identity in the authority's §1.4 table | closed |
| **C7** | request §15, Q2, `S1-19` | The self-citations, the self-link and the dead link: an exact occurrence set, the false self-identification gone, the dead test link retired | `T1b-1` | `grep -c 'spec/acpgen\.spec\|tests/test_orchestration\.py' spec/acpgen_and_monitor.spec` → `2`: the retired path stated as retired, and `S1-19`'s rename record. `git ls-files tests \| grep -c 'test_orchestration.py$'` → `0` | closed |
| **C8** | request §12/§13 | Version self-declaration: §13 rows, the Status row, the false "no `tests/` tree is tracked" sentence corrected, the §12 unmet list, Part B references, the Mermaid diagram dropped | `T1b-1` (rows, sentence), `T1b-2` (statuses) | `git ls-files tests \| wc -l` → `114` (the sentence now matches); `grep -c 'mermaid' spec/acpgen_and_monitor.spec` → `0` | closed |
| **C9** | `agents/team_lead.md` §11 under O-2 | The verdict re-issued against the frozen blob that is approved, with a record per phase of verdict + sha256 + line count + interpreter + platform + umask | process: every landing | the pins in each note (for example [spec-truthup-format.md](spec-truthup-format.md), [sandbox-env.md](sandbox-env.md)); `tests/test_spec_blob_pin.py` carries the blob and the commit | **open** — every landing carries its pin, but no gate verdict is a pass: the `spec_specialist` gate has returned FAIL at every re-issue, and the current blob has no ITSO verdict. Closing it needs a re-issued verdict at `authority@39d7620b` |
| **C10** | `37e826e` added 19 normative lines with no identifier | The `v1.14` governance amendment: requirement ID, RFC 2119 keyword, acceptance check, Status-row mention, and the statement that it is a governance amendment with no capability | `T1b-1` | the `v1.14` block in the authority's amendment trail carries its ID, keyword and check; the Status row names `v1.14`; the ITSO's FAIL record is quoted verbatim in [plan-hygiene.md](plan-hygiene.md) §8 | closed |
| **C11** | Q3 = A and the measured absence of any derivation | The coupling rule written once, V5 given its disambiguating sentence, the agreement requirement made normative and asserted | `T1b-2`, `T1b-3` | the coupling rule in the authority; `python -m orchestration --version` → `1.15.0`; `tests/test_orchestration_component_version.py` with four planted violations | closed |
| **C12** | ITSO under O-2's live writers | The security clause set pinned to a reviewed blob: sha256 and line count as a declared constant, the enumerated headings asserted by set equality, the re-pin procedure written down | `T11`, with the procedure in `AGENTS.md` from `T0` | `tests/test_spec_blob_pin.py`: `PINNED_COMMIT` `fc5fc24`, `39d7620b…`, 3074 lines, seven locators, set equality, red on absent and on stray; [spec-blob-pin.md](spec-blob-pin.md) | **open** — the pin control is landed and green at this blob; the "reviewed" half is owed, because the security clause set was written after the ITSO's last review and a write voids the verdict until re-review at the new blob |
| **C13** | `agents/product_designer.md` §4, `agents/spec_specialist.md` §1.11, the ITSO's blocked-subject rule | Design artifacts derivative and never a second source; key set equals the norm's; one `Derived from:` locator per artifact; exactly one verdict token per checklist row; no row marks a blocked subject met | `T10a`, `T10b` | `tests/test_design_checklist.py` (five `surface:` markers, verdict tokens, planted row carrying both tokens reddens); `tests/test_design_asbuilt.py` (fence bytes, one locator); six checklist subjects read `blocked (BLK-WEB-RENDER)` | closed |
| **IT-1** | plan §8 `itso` row: the numeral contradiction | The security condition set is enumerated, never counted; every total is a derivation | `T0`, `T9` | [plan-hygiene.md](plan-hygiene.md) §7 enumerates eleven; this section's three commands derive 13 + 11 = 24 and the table carries one row per condition | closed |
| **IT-2** | plan §8 `itso` row: the `file_mode_ok` coverage correction | `file_mode_ok` takes `platform` and both branches are asserted unskipped on win64; the POSIX failure is a fixture defect, not a guard gap | `T9` (Known limitations); `developer` when `BLK-POSIX-FIXTURE` reopens | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_acpgen_discovery_live.FileModeTests` → `Ran 3 tests`, `OK`, no skip; the two subjects are stated in section 5 and in [../releases/v2.3.0.md](../releases/v2.3.0.md). The documentation duty is this task's; the fix itself stays `blocked (BLK-POSIX-FIXTURE)` | closed |
| **IT-3** | plan §8 `itso` row: the unasserted at-rest permission control | `PERMISSIONS_ENFORCED` and the mode-`0000` read refusal have no non-skipped assertion on the acceptance host | no task in this plan closes it; `developer` when reopened | the five skipped ids in section 4.1 (four `test_achat_state.PermissionTests`, one `test_achat_exitcodes.UnreadableStoreTests`) | **open** — closes with the first POSIX run asserting `PERMISSIONS_ENFORCED` |
| **IT-4** | plan §8 `itso` row: the `BLK-POSIX-MODE-01/02` duplication | The existing codes are cross-referenced, never re-declared | `T9` | section 5's row names both codes and cross-references them; `grep -n BLK-POSIX-MODE acpgen/*.py` → 4 lines in 3 modules (`config.py`, `deploy.py`, `log.py`) | closed |
| **IT-5** | plan §8 `itso` row: the display refusal and the `ssh -X` conflict | The refusal is defined: `:N` local, loopback TCP a forwarded display requiring the grant, any other host refused, `XAUTHORITY` only with a display grant, no value echoed | `T2c` | `tests/test_orchestration_sandbox.py`; the measured line `Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.` in [sandbox-env.md](sandbox-env.md) §2 | closed |
| **IT-6** | plan §8 `itso` row with OD-17 and precedence rule 2 | The three display variables are a run-scoped grant deleted when the run ends, and the allowlist is handed to the spawn | `T2c` | the set-equality test over `child.keys() == ENV_ALLOWLIST ∪ granted`, granted and ungranted, plus the authority's §19 amendment in the same commit | closed |
| **IT-7** | plan §8 `itso` row: the checklist blocked-subject rule | No design artifact marks a subject a blocked item denies; one verdict token per row; the six blocked WCAG subjects read `blocked (BLK-WEB-RENDER)` | `T10a`, `T10b` | `tests/test_design_checklist.py` with one planted violation per assertion | closed |
| **IT-8** | plan §8 `itso` row: the synthetic-data sentence for design artifacts | Design artifacts, the demo and its expected output are synthetic; the demo touches no `conn.yaml`, database or live session, and says so | `T10a`, `T10b` | `docs/design/demo/demo.py` and its re-run (section 3.2); the sentence is in the artifacts | closed |
| **IT-9** | plan §4.3 `C4` with §1.5's measurement | One redaction invariant across reset and delta; the closed key set derived once from the authority; the masked form is norm text; no surface un-masks | `T1b-1`, `T2`/`T2b`, `T11` | `tests/test_orchestration_redaction.py` per shape with a red-before-green control; the `R-A-03` sentence; the key-set agreement of `tests/test_spec_blob_pin.py` | closed |
| **IT-10** | plan §4.3 `C12`, the pin the ITSO required under O-2 | The security clause set is pinned to a reviewed blob: declared constant, enumerated headings, re-pin procedure written down | `T11`; procedure in `AGENTS.md` from `T0` | as `C12`; [spec-blob-pin.md](spec-blob-pin.md) §1 and §5 | **open** for the same single reason as `C12`: the mechanism is closed, the review at this blob is owed |
| **IT-11** | plan §8 `itso` row: OD-9 still outstanding | The dependency-advisory consultation (OSV/NVD/GHSA/KEV with source, feed and timestamp) and a hash-pinned complete lock, executed before the implement boundary | `team_lead` coordinates, `itso` owns it | `grep -c . requirements.lock` → `9` lines, `grep -ci oracledb requirements.lock` → `0`, last touched at `b8e95cc`; `grep -rln 'OSV\|GHSA\|advisory' docs` returns the plan, two task notes stating the requirement and this note — **no advisory record with a source, feed and timestamp exists** | **open** — the requirement is unmet and the `v2.3.0` release gate blocks while it is open |

## 7. What this note does not claim

- **No security approval.** The ITSO withheld the condition set at every review
  to date, including the plan's final revision; no exception was granted. The
  blob pin is a movement detector, not a verdict.
- **No conformance.** No WCAG result, no browser-rendered check, no Oracle
  execution, no ODT instance, no load.
- **No POSIX claim.** The suite figure is win64 only; the POSIX run is a
  cross-check that does not exist yet.
- **No claim that the SQL goldens prove §15.6 or §15.7**, that generated link
  SQL executes today, that hub business keys are unique today, or that a PIT may
  be modelled over any multi-active satellite.
- **No claim about `.acp-orchestrator/`-derived figures** and no claim that the
  worktree is reproducible while a writer is live.
- **No claim that `requirements.lock` is complete** or its pins clean.
- **No typed total** for the condition set, the skip set or any test count: each
  is a derivation whose command is printed with it.
