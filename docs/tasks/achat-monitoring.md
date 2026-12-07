# `achat` monitoring layer — task note and specification conformance register

| Key | Value |
| --- | --- |
| Task | `achat-monitoring`: the twelve-verb monitoring layer of [spec/monitoring.spec](../../old_spec/monitoring.spec) |
| Plan | [Reviewed plan, revision 4](../plans/achat-monitoring-plan.md) (approved; §4 increments I1–I6, §5 rulings, §5a register, §6 matrix) |
| Branch | `task/acpgen-v2.3.0` (delivery ruling OD-5: commits on this branch, non-default-branch push, **no default-branch integration in this task**) |
| Base of record | `cd3191a`, immutable cut point. Every baseline measurement is taken on a `git archive` extraction of a commit, never on a live worktree |
| Documentation scope of this step | This note and [the operator guide](../achat-monitoring.md). The changelog and documentation-index entries below are **proposals**, written here and applied later by their single writer: `.gitignore`, `pyproject.toml`, `CHANGELOG.md`, `docs/README.md` and `docs/releases/` are shared files owned by concurrent lanes (plan §3, gaps G16 and G45) |
| Register authority | From I3 the one authoritative copy of the `D/I/U` register is section 3 of this note (plan §5a). Corrections after approval land here and never back into the plan |
| Scope of the delivered code | Offline: no network listener, no third-party dependency, no Oracle or RDV access, no credential, and no signalling of foreign processes. The terminal rows of the confirm and token-surface modules do start one child process (the CLI itself) under a pseudo-terminal, because nothing short of a real pty can prove the prompt-before-answer ordering |

## 1. User-visible changes

### 1.1 The verb surface

Eleven subcommands carrying twelve verbs, and no others:

```text
achat runs list
achat status RUN_ID [--watch]
achat show RUN_ID ETAPE [--ordinal N]
achat transcript RUN_ID [ETAPE] [--raw] [--last N] [--ordinal N]
achat stop RUN_ID {--token T | --confirm}
achat resume RUN_ID {--token T | --confirm}
achat retry RUN_ID ETAPE {--token T | --confirm}
achat rotate-transcripts [--max-bytes N] [--dry-run] [--token T]
achat issue-token RUN_ID {stop,resume,retry,rotate-transcripts} [--etape ETAPE] [--ttl 300]
achat monitor [--interval SECONDES]
achat mcp
```

`achat --help` lists exactly that choice set (`runs`, `status`, `show`, `transcript`, `stop`,
`resume`, `retry`, `rotate-transcripts`, `issue-token`, `monitor`, `mcp`) plus `--version` and
`--verbose`. There is no purge verb, no report verb, no seeding verb and no `--confirm` on
rotation. `--version` prints `achat 0.1.0`.

### 1.2 One state root, one set of surfaces

Everything an operator can see lives in the git-ignored `.achat-cli/` root of the project:

| Entry | Content |
| --- | --- |
| `state.sqlite3` | Runs, steps, attempts and issued tokens. Rollback journal, `synchronous=FULL`, `application_id 0x41434854`, `user_version 1`, and the covering index `attempts_step` on `(run_id, step, id)` |
| `state.sqlite3` (append-only `attempts`) | A `BEFORE DELETE` trigger, `attempts_append_only`, raises `attempts are append-only: …`. The transcript stem is the attempt's rank in its step, so a middle delete would re-attribute a survivor's file to a shorter rank and hand the re-attributed stem to the next attempt (R26). No column is added: `table_info(attempts)` is unchanged (R43). The writer re-asserts that one object when it opens a store created before `29bc594` — additively, with no column and no `user_version` change — and a read-only open never creates it |
| `transcripts/<run>/<step>/<ordinal>.jsonl` | The redacted capture of one attempt, stem = the attempt's rank in its step |
| `transcripts/<run>/<step>/<ordinal>.jsonl.N.gz` | A rotated archive, `N = max(existing) + 1`, a gap never refilled |
| `achat.log` | The file log: INFO, DEBUG with `--verbose`; console shows WARNING and above unless `--verbose` |
| `<run>.lock` | The per-run lock a worker holds, taken non-blocking by rotation |
| `reports/` | Reserved name, created and read by nothing in this task |

Read verbs open the store `mode=ro` with `query_only=ON`, materialise and close each cursor, never
create the root, never take the run lock and never write. One module per job:
`monitoring/record.py` is the only writer, `monitoring/state.py` owns the schema and `ReadStore`,
and `views.py`, `monitor.py`, `mcp.py`, `gui.py` read only.

### 1.3 Read verbs

- `runs list` prints `id`, `kind`, intention and creation time per run, and `No runs.` on a missing
  root **and** on an existing empty store. The intention is printed redacted.
- `status` prints `<run>  <kind>  <state>` plus `  Permissions: <verdict>` and one block per step:
  `  <step>  <status>  attempt <n|->  <timestamp|not started>`. `--watch` adds
  `  refreshed HH:MM:SS  (Ctrl+C to exit)` and refreshes once per second; Ctrl+C exits `130`.
- `show` prints one `Attempt <n>` block per attempt of a step — status, start, `Finished:` when it
  has one, `Transcript: transcripts/...` or `Transcript: not captured`, then the result wrapped at
  80 columns with a two-space hanging indent and never clipped. `--ordinal` selects one attempt.
- `transcript` prints `RUN_ID  STEP  attempt <n>` then the timeline; `--raw` prints the stored
  redacted JSONL; `--last N` limits it (`N` must be at least 1). Without `ETAPE` it selects the
  newest step that has an attempt, else the first step. `No transcript captured.` and
  `No transcripts for run <id>.` are the two empty answers.

### 1.4 Control verbs and the token gate

`stop`, `resume`, `retry` and `rotate-transcripts` are gated. Off a terminal, and for every MCP
mutation, a single-use token from `issue-token` is mandatory. On a terminal, `--confirm` opens the
`D-1` challenge instead: the scope is echoed (`Scope: <verb> <run> [<step>]`) and only the literal
`YES` authorises; Enter, an empty line or anything else cancels with
`ERROR: <verb> not applied: no confirmation was given.` (exit 1), and every applied confirmation
writes exactly one `WARNING: confirm …` audit line. `--token` with `--confirm` is misuse (exit 2).
The successes print `Stop requested.`, `Resume requested.`, `Retry scheduled.`. An issued token never
begins with `-`, so the `Next:` line is usable exactly as printed: `argparse` would read a leading
dash as an option and the value would be unusable through `--token <value>`.

A refusal is one byte-identical line for an absent, empty, unknown, expired, reused or wrong-scope
token — `ERROR: stop not applied: no valid, unused, unexpired operator token.` — with empty stdout
and exit 1, never a token echo and never a local path.

### 1.5 Rotation

`rotate-transcripts` gzips every live transcript above the threshold (`--max-bytes`, default
`10_485_760`), publishes the archive completely before truncating the live file, and reports every
candidate with one of four phrases: `skipped: run lock held`, `skipped: not a regular file`,
`skipped: outside the transcripts root`, `skipped: below threshold`. A file at or below the
threshold reports `skipped: below threshold` — the fourth phrase, with no separate `kept:` wording. A run whose
lock a live worker holds is reported once, and nothing of that run is truncated. `--dry-run` needs
no token, writes nothing and ends with `--dry-run wrote nothing.`. A root without a store answers
`Nothing to rotate.` (exit 0).

### 1.6 Permissions, the derived `uncertain` state, redaction

- The verdict is one of `ENFORCED`, `DEGRADED`, `UNMEASURED`, decided by `stat` alone so that a read
  verb can print it without writing. `DEGRADED` emits exactly one `WARNING: permissions …` line and
  keeps exit 0; `ACHAT_REQUIRE_0600=1` promotes it to one `ERROR: ` line and exit 1, and any other
  value of that variable is misuse (exit 2). `UNMEASURED` (absent root, `0500` root) degrades rather
  than erroring.
- `uncertain` is **displayed**, never stored: a `running` attempt whose `started` is at least 900 s
  old renders `  <step>  uncertain  attempt <n>  <HH:MM:SS>  (no outcome after 900 s)`, with exactly
  one `WARNING: attempt <n> of <step> has recorded no outcome after 900 s.` and, in the one-shot
  `status` and in `show` only, one `Next: check for partial effects with achat show <run> <step>,
  then retry.` A reader never transitions the state; only a writer changes truth.
- Redaction runs **before persistence** on every stored text (transcript keys and payload,
  `attempts.result`, the run intention) and again at read on every path (`transcript`,
  `transcript --raw`, `show`, `runs list`, rotation report, MCP, GUI tail), plus a filter on both log
  handlers. `***REDACTED***` is produced by one module, `achat/monitoring/redact.py`, and by nothing
  else under `achat/`.

A credential carried in the prose header form is masked as a whole — `Authorization: Bearer
<credential>`, `Authorization: Basic …`, `Authorization: Digest …`, `authorization=<value>`, a bare
`Bearer …` and `x-api-key: …` — on every persisted text and on every read path. Only the scheme word
is kept; the credential goes. A scheme word on its own is not a secret, so plain prose such as "Basic
authentication is required" is untouched, and a Digest credential set is masked to the end of its
line, so its `response=…` and `nonce=…` go with it. A bare scheme followed by a credential shorter
than eight characters, with no assignment word, is still not masked; that is the best-effort limit of
the pattern, and the claim stays "redacted on every read path", never "no secrets at rest".

### 1.7 The two extra surfaces

`achat mcp` serves JSON-RPC 2.0 over newline-delimited stdio: `initialize`, `ping`, `tools/list` and
`tools/call`, four read tools (`runs_list`, `status`, `show`, `transcript`), three token-gated
mutations, frames capped at 1 MiB, and one fixed `-32603` text that never interpolates an exception.
It never recovers a hot journal and never confirms a mutation.

`achat monitor` opens a local read-only Tk window over a tkinter-free view model: header with the
permission verdict, one row per run carrying its state as text, a 1000-line live tail reset at
rotation, `F5` to refresh and `Ctrl+I` to interrupt behind a modal whose default answer is No. It is
token-free by design: the window is not the confirmation channel of section 1.4.

### 1.8 The enabling edits

| File | Change |
| --- | --- |
| `.gitignore:16` | `achat-cli/` → `.achat-cli/`, so the state root is ignored wherever it appears |
| `tests/test_suite_size.py` | The permitted first-party set is derived from the `[tool.setuptools.packages.find]` include of `pyproject.toml` plus the named `UNINSTALLED_FIRST_PARTY = {"orchestration", "support"}`; the literal set is gone and an unparseable include fails hard |
| `pyproject.toml` | `include = ["acpgen*", "achat*"]` and the `achat = "achat.cli:main"` console script |

## 2. How to try it

Every example below is synthetic: run names, step names and payloads are made up, and every state
root is a throwaway directory. Run the commands from the repository root.

`<py>` is the venv interpreter `./.venv/Scripts/python.exe` (3.14.7, win32) and `<py311>` is
`/usr/bin/python3.11` (3.11.16). The venv rows pass `-B` and forward the documentation variables
through `WSLENV`, because that interpreter receives no arbitrary variable from WSL otherwise; its
state root must also be repository-relative, because it reads `/tmp` as `C:\tmp`.

### 2.1 The surface, with no store at all

```bash
<py> -B -m achat --help                      # eleven choices, rc 0
<py> -B -m achat --version                   # achat 0.1.0, rc 0
WSLENV=ACHAT_STATE_DIR ACHAT_STATE_DIR=build/achat-accept/try \
  <py> -B -m achat runs list                 # No runs., rc 0, root NOT created
<py> -B -m achat bogus                       # usage stanza + one achat: error: line, rc 2
<py> -B -m achat show                        # two-line usage, rc 2
ACHAT_STATE_DIR=$(mktemp -d)/absent <py311> -B -m achat runs list   # No runs., rc 0
```

On the venv the same read prints one extra line, `WARNING: permissions: the state root does not
enforce owner-only access on this filesystem`: on `win32` the verdict is `DEGRADED` by definition.

### 2.2 A throwaway store (test fixture, not a product verb)

The twelve verbs are twelve: nothing in `achat` creates a run. To see the read verbs answer, seed a
store with the test fixture, which drives the real writer and therefore its redaction and
validation. The snippet is synthetic.

```bash
S=build/achat-accept/try
rm -rf "$S"
WSLENV=ACHAT_STATE_DIR ACHAT_STATE_DIR=$S <py> -B -c "
import sys; sys.path.insert(0, 'tests')
import support.seed as seed
from achat.monitoring import state
root = state.state_root()
run = seed.seed_run(root, intention='buy a kettle')
seed.seed_attempt(root, run, 'Fetch', status='passed', result='one kettle')
seed.seed_attempt(root, run, 'Parse', status='running', started=seed.iso(950))
print(run)
"

WSLENV=ACHAT_STATE_DIR ACHAT_STATE_DIR=$S <py> -B -m achat runs list
WSLENV=ACHAT_STATE_DIR ACHAT_STATE_DIR=$S <py> -B -m achat status <run>
WSLENV=ACHAT_STATE_DIR ACHAT_STATE_DIR=$S <py> -B -m achat show <run> Fetch
WSLENV=ACHAT_STATE_DIR ACHAT_STATE_DIR=$S <py> -B -m achat transcript <run> Fetch
```

`status` renders three blocks (`Fetch` passed, `Parse` uncertain after 950 s, `Checkout` pending as
`  Checkout  pending  attempt -  not started`), exactly one `WARNING: attempt 1 of Parse has recorded
no outcome after 900 s.` and one `Next: check for partial effects with achat show <run> Parse, then
retry.` On 3.11 use `ACHAT_STATE_DIR=$(mktemp -d)` instead of `$S`.

### 2.3 The token gate, and the terminal challenge

```bash
<py> -B -m achat stop <run>
# stderr: ERROR: stop not applied: no valid, unused, unexpired operator token.   rc 1, stdout empty

<py> -B -m achat issue-token <run> stop
# Token: <43-character value>
# Scope: stop <run>
# Expires: in 300s
# Next: stop <run> --token <value>

<py> -B -m achat stop <run> --token <value>    # Stop requested., rc 0
<py> -B -m achat stop <run> --token <value>    # refused: the token is single use, rc 1
<py> -B -m achat stop <run> --confirm </dev/null
# ERROR: --confirm needs an interactive terminal, rc 2, and no state root is created
```

On a real terminal, `--confirm` alone is enough: the scope is echoed, `YES` applies the stop, and a
`WARNING: confirm stop <run> - -` audit line appears. `retry` needs `--etape`, `stop`/`resume` refuse
it, and `--ttl` must be a positive integer.

### 2.4 Rotation

```bash
<py> -B -m achat rotate-transcripts --dry-run
# transcripts/<run>/Fetch/1.jsonl: skipped: below threshold
# --dry-run wrote nothing.                                        rc 0, no token needed

<py> -B -m achat issue-token <run> rotate-transcripts
<py> -B -m achat rotate-transcripts --token <value>    # rotates what is above 10 MiB
<py> -B -m achat rotate-transcripts --confirm          # refused, rc 2, nothing rotated
```

### 2.5 The two extra surfaces

```bash
<py> -B -m achat monitor                    # needs a display; without one: Error: ... rc 1
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | <py> -B -m achat mcp
printf '%s\n' '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"stop","arguments":{"run":"<run>"}}}' \
  | <py> -B -m achat mcp                    # isError: true, the CLI refusal sentence
```

A full operator reference — the verdicts, the `uncertain` rule, redaction, retention, the MCP codes
and the `Error:`/`ERROR:` split — is [the operator guide](../achat-monitoring.md).

## 3. Specification conformance register

**Authority.** This table is the authoritative copy of the register created by plan §5a; content
comes from the `analyst` and the `documentalist` owns it. Numbering is allocated once and never
renumbered: `D-n` changes spec text, `I-n` reads a normative clause one way, `U-n` adds a surface the
spec does not define. The "Delivered behaviour" column states what the branch implements, with the
row that proves it. Decisions that are not deviations from `spec/monitoring.spec` are recorded as
adjudications 1–10 below, not as new numbers.

| ID | Clause | Spec text | Delivered behaviour | Why | Cost if refused |
| --- | --- | --- | --- | --- | --- |
| **D-1** | `spec:35` | "Sans token, les actions mutantes sont refusées … aucune action mutante n'est déclenchée sans confirmation opérateur séparée" | On a TTY, `--confirm` plus the literal `YES` authorises in one invocation: the scope is echoed first, the answer is read second (proved through a pseudo-terminal, R30a), and the applied mutation writes one audit `WARNING: confirm` (R30a, R30c). Off a TTY, and for every MCP mutation, the token stays mandatory (R17, R19). `--token` with `--confirm` is rc 2 | An interactive operator will not perform a two-step dance; the two-channel pair is what OD-1 approved | I4 ships no mutation verb and I6 loses its interrupt |
| **I-1** | `spec:39` vs `:11`, `:7` | the log lives "dans le répertoire de travail" | `achat.log` lives in the state root: `<root>/achat.log` holds the INFO lines and no `achat.log` appears in the working directory (R46) | `:11` and `:7` make one state root; `:39` governs the name, the level and the routing | state split across the working directory, a second ignore line, a log a run can leave behind |
| **I-2** | `spec:11` | "Tout l'état console vit dans … `.achat-cli/` à la racine du projet" | `ACHAT_STATE_DIR` overrides the root, an empty value means unset, and the default stays `./.achat-cli` below the working directory (R39, R1). A venv row must use a repository-relative value (adjudication 10) | It is the only way to test a state root without touching the working directory, and the operator's escape hatch | R1, R3, R5, R6, R25, R36, R39 re-derived against a fixed root; no isolated test |
| **I-3** | `spec:22` | "État one-shot du run et de chaque étape (statut, tentative, horodatage)" | `uncertain` is **displayed** for a `running` attempt with no outcome after 900 s, through one pure seam `views.is_uncertain(started, now, threshold=900)`; one WARNING and one `Next:` in `status` and `show`, none in `--watch` or `transcript`; nothing is written and `attempts` gains no derived column (R24c, R24d, R43, R48, R49) | The spec's vocabulary has no such state and OD-4 requires it; it is derived, so a reader never writes | a crashed run reports `running` forever |
| **U-1** | `spec:24` | "résultat complet" only | `--ordinal N` selects one attempt on `show` and `transcript`; every surface still prints the ordinal, never `attempts.id` | An operator needs one attempt without paging its whole history | none material; the flag is additive |
| **U-2** | `spec:15`, `:61` | `0600` on transcripts | `ACHAT_REQUIRE_0600=1` promotes `DEGRADED` to one `ERROR: ` line and exit 1, and any other value is misuse (rc 2: R41, and the dedicated test) | A test and a CI gate need a fatal mode | the verdict stays a warning nobody can enforce |
| **U-3** | `spec:7` | "monitoring est read-only par défaut" | `ACHAT_NO_RECOVER=1` forces the recovery refusal path: `ERROR: ` rc 1 with the journal preserved (R24b). The flag defaults off, and MCP and GUI never recover anyway | The recovery open needs an off switch to be tested and to be disabled on a hostile mount | R24b unprovable; no way to forbid recovery |
| **U-4** | `spec:29`, `:34` | `rotate-transcripts` listed; tokens enumerated for `stop`/`resume`/`retry` | `rotate-transcripts` requires a single-use token (its own scope, `issue-token RUN_ID rotate-transcripts`) and refuses `--confirm` with rc 2 and nothing rotated (R18, R30d); `--dry-run` stays free | Rotation truncates the audit trail, so it must not be reachable by a keystroke | rotation stays an ungated destructive verb |
| **U-5** | `spec:40` | exit `0` on success, `1` with `ERROR: …` on failure | rc 2 for misuse, rc 130 for an interrupted watch and for a `KeyboardInterrupt` anywhere in a verb; the four codes are fixed constants (R14, and the dedicated exit-code tests) | The spec enumerates two codes; a usage error is neither | misuse indistinguishable from a failed run |
| **U-6** | `achat-web-cli.spec:168` | the CLI is drawn with `typer` | No third-party CLI dependency: `argparse` only, and the only module importing it is `achat/cli.py`. `grep -rn 'typer' achat/ pyproject.toml` returns no match (G6 row) | The committed packaging gate forbids it (`tests/test_acpgen_packaging.py:187-189`) | packaging gate red |

### 3.1 Adjudications recorded during implementation

These are decisions, not new spec deviations. Each one is stated as a decision because a reader of
the plan would otherwise expect different wording or a different shape.

1. **R9 versus the "Archive naming" ruling — the ruling wins.** The writer implements
   `N = max(existing) + 1`. Two consequences, and only one of them is R9's: an **interior** gap is
   never refilled (archives `.1`, `.2`, `.3` exist, delete `.2`, the next rotation writes `.4` and
   `.2` stays missing), while deleting the **newest** archive makes its number the current maximum
   again (archives `.1`, `.2` exist, delete `.2`, the next rotation writes `.2`). R9's parenthetical
   ("delete `.2.gz`, rotate again, get `.3.gz`") describes the second case and expects `.3.gz`; it is
   **superseded** by the ruling. Recorded, not silently dropped; both properties are pinned by
   `tests/test_achat_redaction.py::ArchiveNumberingTests`.
2. **R34's phrase.** A file at or below the threshold is reported as `skipped: below threshold`, the
   fourth skip phrase of the ruling, and the internal kept bucket is reported with that same phrase
   rather than with a `kept:` wording of its own. The CLI reports the same phrase for a
   `running`/`stopping` attempt whose run lock is free: the row is stale, and the file is left intact.
3. **Refusal shape — a deviation from plan §5's "Refusal shape" ruling.** The plan added "plus one
   `Next: ` line" to CLI refusals; the delivered refusal emits **no** `Next:` line, because R17
   requires an empty stdout and one byte-identical `ERROR:` line across the six token cases. The
   `Next:` pointer survives where it cannot break byte-identity: in the `issue-token` output
   (`Next: <verb> <run> [<step>] --token <value>`) and in the MCP refusal payload, which is not a
   CLI stream.
4. **R40 is satisfied in one invocation.** A mutating verb measures the root (`stat` only) before the
   token preflight, so a `DEGRADED` root plus a tokenless `stop` produce both the
   `WARNING: permissions …` line and the `ERROR: ` line in the same process, in that order
   (`test_achat_permissions.py::ConsoleFormatTests::test_warning_and_error_lines_carry_the_colon`).
5. **R35's "two-line usage" is literal only for the short case.** `achat show` (a missing argument)
   prints two lines; `achat bogus` wraps its usage stanza over **three** lines at 80 columns
   (two usage lines plus one `achat: error: …` line). The asserted shape is therefore: one usage
   head, one error line, the exact eleven-subcommand choice set, exit 2 — never a line count.
6. **Platform split of the permission rows.** On `win32` the verdict is `DEGRADED` by definition, so
   every venv invocation carries one `WARNING: permissions` line; R5, R6, R36 and R41 therefore have
   a POSIX half and a venv half, and the venv half never claims `0600`. The delivered `/mnt/c` mount
   is `DEGRADED`: `DEGRADED` means **no POSIX-mode confidentiality and no POSIX-mode integrity** —
   `0600` was requested, never verified, and the Windows ACL is unmeasured and not claimed.
7. **GUI.** The tkinter-free `ViewModel` carries one extra optional seam, `confirm(prompt, default)`;
   `interrupt()` applies `request_stop` only after a Yes, only from `running`/`uncertain` state, only
   on an existing store, and it is **token-free** because the GUI modal is not the `D-1` channel
   (plan §5). The window itself, focus order, focus visibility and contrast stay **declared blocked**,
   never "passed".
8. **MCP.** `runs_list` requires no argument; an oversize frame is answered with `-32700` and the
   process stays alive; a message with no `id` is answered nothing and executed nothing; `status`
   carries `Permissions: `; MCP never recovers a hot journal and never confirms a mutation.
9. **An undocumented-before defect fixed during implementation.** The writer's first ordinal
   computation ranked a single inserted row and always returned 1, so every transcript of every
   attempt landed in `1.jsonl`. The ordinal is now the append-only rank counted inside the same
   `BEGIN IMMEDIATE` that inserts the row (`record.Store.start_attempt`), which is exactly why R26
   (delete a middle attempt) and R11 (two attempts, two files) bite.
10. **Environment.** The venv interpreter receives no arbitrary variable from WSL without
    `WSLENV=ACHAT_STATE_DIR:ACHAT_REQUIRE_0600:ACHAT_NO_RECOVER`, and a venv state root must be
    repository-relative because that interpreter reads `/tmp` as `C:\tmp`. `setuptools` had to be
    installed into the venv once (`pip install "setuptools>=68"`) for the single editable reinstall
    that makes the `achat` console script resolvable. That is an **environment change, not a
    repository change**: `setuptools` is not added to any requirements file.

### 3.2 Review findings of the `6b9d6ac` review and their closure

Five blocking findings were raised against `6b9d6ac` and closed by `8a339f4` ("fix(achat): close the
five blocking review findings"). Each finding was reproduced on `6b9d6ac` before it was corrected,
and each correction is pinned by the rows named in the last column.

| Finding | Reproduced on `6b9d6ac` | Seam corrected | Row |
| --- | --- | --- | --- |
| A control token issued for one run mutated another, because the token row was looked up by digest alone | yes, a token for run `A` stopped run `B` | `Store.consume_token` now compares the stored `run_id` as well as the verb and the step, inside the same write transaction, and the cross-run refusal is the byte-identical single `ERROR: ` line (rc 1) | the three run-binding `TokenScopeBindingTests` rows, and the retry step-binding row, in `tests/test_achat_tokens.py` |
| The static scan could not fail on three of the four reader-boundary clauses: single-name call matching missed attribute calls, and the read-write names were compared for equality instead of substring, so a planted `record.try_run_lock(...)`, a `"?mode=rw"` URI and a `connection.isolation_level = None` all passed | yes, all three planted violations passed | `support.staticscan.reader_boundary_findings` decides the four clauses from the AST (recover, run lock, read-write open, connection write attribute), four at this anchor and six after the follow-ups of section 3.3; each clause has a planted fixture that must be caught and a docstring-only fixture that must not be | `ReaderBoundaryTests` in `tests/test_achat_static_scans.py` |
| R26: a middle delete shifted the derived ordinal, so the survivor was shown beside another attempt's file and the next attempt appended into the re-attributed orphan | yes, ranks became `[(1,1),(3,2)]` and the next attempt wrote `3.jsonl` | the schema refuses the delete and the writer refuses an insert whose stem another attempt owns, inside the insert transaction | the three R26 rows in `tests/test_achat_state.py` |
| `Authorization: Bearer <credential>` lost only the scheme word and the credential was persisted | yes, the value survived in `attempts.result` | the scheme-then-credential form is masked as a whole before the assignment pattern, which then tolerates a scheme word | the four `CredentialHeaderRedactionTests` rows of `tests/test_achat_redaction.py`, as they stood at `8a339f4` |
| `retry --confirm` applied the retry, then died on an attribute the writer never had and wrote no audit line | yes, exit 1 with the retry row already committed | the audit ordinal comes from `Store.latest_ordinal` | the pty row `test_yes_applies_a_retry_and_audits_the_ordinal_it_created` and the three `AuditLineTests` rows in `tests/test_achat_confirm.py` |

The five corrections change no visible string, no verb, no exit code and no file layout, so sections 1
and 2 of this note stand as written, apart from the two additions they now carry: the append-only row
of section 1.2 and the header-form paragraph of section 1.6.

### 3.3 Review follow-ups closed in `29bc594`

Four follow-ups were raised on the review of `8a339f4` and closed by `29bc594` ("fix(achat): close the
review follow-ups on redaction, the scan and the token value").

| Follow-up | Raised by | Seam corrected | Row |
| --- | --- | --- | --- |
| About 1.6 % of issued tokens began with `-`, which `--token <value>` cannot pass because `argparse` reads a leading dash as an option: the value `issue-token` printed was unusable through the `Next:` line it prints, and the token rows were non-deterministic | `tester` | issuance regenerates such a value, so a printed token is always usable as printed | `test_an_issued_token_never_starts_with_a_dash` in `tests/test_achat_tokens.py`, under a mocked generator |
| A scheme word was masked wherever it appeared, so ordinary prose was mangled, while a Digest credential set lost only its first token and `response=`/`nonce=` stayed | `itso` | a scheme word is masked only in a header or an assignment context, and a Digest credential set is masked to the end of its line | `test_a_scheme_word_alone_is_ordinary_prose`, `test_a_digest_credential_set_is_masked_to_the_end_of_its_line` and `test_a_short_credential_is_masked_after_a_scheme_word` in `CredentialHeaderRedactionTests`, `tests/test_achat_redaction.py` |
| The scan missed `allow_recovery=True`, file writes (`open` with a write mode, `os.open` with a write flag, `os.replace` and friends, the path write methods), a name reached through `getattr`/`eval`/`__import__`, a banned callable imported under an alias, a read-write URI assembled from adjacent literals, and `os.open(..., os.O_RDWR)` | `tester` | six clauses instead of four, with eleven planted fixtures each caught alone; the docstring-only fixture and the four real reader modules yield nothing, and one row fails if `achat/monitoring/` holds a module that is neither a scanned reader nor a named non-reader | `test_the_scan_detects_each_planted_violation`, `test_every_monitoring_module_is_a_scanned_reader_or_a_named_non_reader`, `test_no_reader_module_violates_a_boundary_clause` and `test_a_docstring_mention_is_not_a_reader_finding` in `ReaderBoundaryTests`, `tests/test_achat_static_scans.py` |
| The append-only trigger existed only on stores created with it, so a store opened from an earlier build carried the table without the schema-level refusal | `itso` | the writer re-asserts that one object on open, additively, with no column and no `user_version` change, and a read-only open still creates nothing | `test_the_writer_restores_the_trigger_on_a_store_written_before_it` and `test_the_writer_refuses_an_occupied_stem_it_did_not_create` in `RankingTests`, `tests/test_achat_state.py` |

The five findings of section 3.2 and these four follow-ups are closed, and no visible string, no verb,
no exit code and no file layout changed.

## 4. Acceptance evidence

Every number below is a measured result, on the interpreter and the command named. A row is quoted
with its count; no row is a whole-suite claim on both interpreters.

### 4.1 Suite rows

| Scope | Interpreter | Command | Observed |
| --- | --- | --- | --- |
| Clean tree: `git archive` of `4b850af` extracted in `build/base-check`, with only this task's files applied | venv 3.14.7 | `./.venv/Scripts/python.exe -B -m unittest discover -s tests` | `Ran 715 tests` / `OK (skipped=11)` |
| Same clean tree | `/usr/bin/python3.11` | `python3.11 -m unittest discover -s tests` | `Ran 297 tests` / `FAILED (failures=3, errors=22, skipped=3)` |
| **Verification anchor: `git archive` of the committed task commit `94156e7`** | venv 3.14.7 | `./.venv/Scripts/python.exe -B -m unittest discover -s tests` | `Ran 801 tests` / `OK (skipped=11)` |
| Same committed commit | `/usr/bin/python3.11` | `python3.11 -m unittest discover -s tests` | `Ran 299 tests` / `FAILED (failures=3, errors=26, skipped=3)` |
| Live worktree, whole suite | venv | `-B -m unittest discover -s tests` | `Ran 801 tests` / `FAILED (failures=17, skipped=11)` |
| `achat` modules only | venv | `-B -m unittest discover -s tests -p 'test_achat_*.py'` | `Ran 192 tests` / `OK (skipped=10)` |

The 3.11 rows carry the **same failure signature** as the pinned baseline at `cd3191a`
(`Ran 105` / `FAILED (failures=3, errors=22)`): all of it is the pre-existing `ruamel` truncation,
modules that do not import on 3.11, which yields one `_FailedTest` placeholder plus one
`test_every_module_executes_at_least_one_item` subtest failure per module — the 22 errors at
`4b850af`, and 26 at the committed task commit because the branch head added two more importing
modules (thirteen modules, thirteen placeholders, thirteen subtest failures). The collected total
grew with every added module; the green/red shape did not change, and **no `achat` id fails on
either interpreter** (`Ran 192` / `OK (skipped=1)` on 3.11).

The 17 live-worktree failures are all the concurrent L5 lane, in files this task neither edited nor
committed: `test_acpgen_odt` 8, `test_acpgen_deploy_dryrun` 6, `test_acpgen_rules_multi_active` 3.
**No `achat` id fails.**

### 4.2 Per-module rows for `achat`

Both interpreters, `-p 'test_achat_<module>.py'`:

| Module | Tests | Venv | 3.11 |
| --- | --- | --- | --- |
| `test_achat_state.py` | 35 | OK (skipped=4) | OK |
| `test_achat_exitcodes.py` | 16 | OK | OK (skipped=1) |
| `test_achat_redaction.py` | 11 | OK | OK |
| `test_achat_permissions.py` | 12 | OK | OK |
| `test_achat_tail.py` | 8 | OK | OK |
| `test_achat_tokens.py` | 11 | OK | OK |
| `test_achat_token_surface.py` | 6 | OK (one skip: the pty row is POSIX-only) | OK (one skip: the installed script exists on the venv only) |
| `test_achat_confirm.py` | 9 | OK (skipped=4: the pty rows) | OK |
| `test_achat_mcp.py` | 39 | OK | OK |
| `test_achat_gui_headless.py` | 25 | OK | OK |
| `test_achat_layering.py` | 8 | OK | OK |
| `test_achat_static_scans.py` | 12 | OK | OK |

### 4.3 Enabling-change and static rows

| Row | Interpreter | Command | Observed |
| --- | --- | --- | --- |
| G3/G32 | venv | `-B -m unittest discover -s tests -p 'test_suite_size.py'` | `Ran 6 tests` / OK. The derived first-party set is the `pyproject.toml` packaging include plus `UNINSTALLED_FIRST_PARTY = {orchestration, support}`; the literal set is gone |
| parity | venv, clean tree | `-B -m unittest discover -s tests -p 'test_runner_parity.py'` | `Ran 2 tests` / OK |
| G5 | both | `git check-ignore -v .achat-cli/x` | `.gitignore:16:.achat-cli/` |
| G6 | both | `grep -rn 'typer' achat/ pyproject.toml` | no match. The measurement is on the source tree; a raw `grep -r` over a used worktree can also hit git-ignored `__pycache__/*.pyc` bytes (`.gitignore:27-28`), which are not part of the tree |
| G38 | both | `EXPLAIN QUERY PLAN` of `state.STATUS_QUERY` | `SEARCH attempts USING COVERING INDEX attempts_step (run_id=?)`, no `TEMP B-TREE` |

### 4.4 End-to-end CLI rows (3.11, state root on tmpfs)

| Row | Command | Observed |
| --- | --- | --- |
| R1 | `runs list` with an absent root | exactly `No runs.`, rc 0, and the root stays absent |
| R2 | a zero-byte database; then a mode-`000` root | one `ERROR: ` line, rc 1, no traceback, in both cases |
| R3 | a state root named `a#b` | reads its run (the `file:` URI is escaped, not truncated at `#`) |
| R39 | `ACHAT_STATE_DIR` unset, `runs list` under a temporary cwd | `No runs.`, rc 0, and no `.achat-cli` created by a read |
| R44 | `stop RUN_ID --confirm` with a non-TTY stdin | rc 2, and the state root is **not** created (the gate precedes every `Store`) |
| R30d | `rotate-transcripts --confirm` | rc 2, nothing rotated |
| R18 | `rotate-transcripts` without a token; then `--dry-run` | rc 1 with one `ERROR: ` line; `--dry-run` rc 0 ending with `--dry-run wrote nothing.` |
| R48/R24c/R49 | one `status` frame over `E1` (running, past 900 s), `E2` (running, fresh), `E3` (untouched) | `  E1  uncertain  attempt 1  02:41:36  (no outcome after 900 s)`, `  E2  running  attempt 1  <iso>`, `  E3  pending  attempt -  not started`, with exactly one `WARNING: attempt 1 of E1 has recorded no outcome after 900 s.` and exactly one `Next: check for partial effects with achat show <run> E1, then retry.` |
| R34 | a transcript of exactly `10485760` bytes, then `10485761` | the first reports `skipped: below threshold`; the second rotates to `1.jsonl.1.gz` and then truncates |
| R10 | rotation while a worker holds the run lock | exactly one `skipped: run lock held` line and no truncation |
| R46 | `runs list`, with and without `--verbose` | `<root>/achat.log` exists and holds INFO lines (DEBUG with `--verbose`), and no `achat.log` appears in the working directory |

### 4.5 Spot checks re-measured while writing this note

Read-only rows, run from the repository root; they create nothing.

| Command | Observed |
| --- | --- |
| `./.venv/Scripts/python.exe -B -m achat --help` | rc 0; one usage head over two lines, the eleven-choice set, the twelve-verb epilog |
| `./.venv/Scripts/python.exe -B -m achat bogus` | rc 2; two usage lines plus one `achat: error: argument command: invalid choice: 'bogus' (choose from …)` |
| `./.venv/Scripts/python.exe -B -m achat --version` and `/usr/bin/python3.11 -B -m achat --version` | `achat 0.1.0` on both; `.venv/Scripts/achat.exe --version` prints the same, so the console script resolves on the venv |
| `WSLENV=ACHAT_STATE_DIR ACHAT_STATE_DIR=build/achat-accept/try-absent <py> -B -m achat runs list` | one `WARNING: permissions: the state root does not enforce owner-only access on this filesystem`, then `No runs.`, rc 0, root absent |
| `ACHAT_STATE_DIR=<absent> <py311> -B -m achat stop R1` | `WARNING: permissions: the state root modes could not be measured`, then `ERROR: stop not applied: no valid, unused, unexpired operator token.`, rc 1, stdout empty |
| `ACHAT_STATE_DIR=<absent> <py311> -B -m achat stop R1 --confirm </dev/null` | the same WARNING, then `ERROR: --confirm needs an interactive terminal`, rc 2 |
| `ACHAT_STATE_DIR=<absent> <py311> -B -m achat rotate-transcripts --confirm` | `ERROR: rotate-transcripts refuses --confirm: rotation destroys the audit trail`, rc 2 |
| `ACHAT_STATE_DIR=<absent> <py311> -B -m achat rotate-transcripts --dry-run` | `Nothing to rotate.`, rc 0 (a root without a store never reaches the report) |

### 4.6 Verification anchors 8a339f4 and 29bc594

Two anchors are recorded here. `8a339f4` closed the five review findings of section 3.2; `29bc594`,
its successor, closed the four follow-ups of section 3.3 and is the **anchor of record** of this note.
Every row below is measured on a `git archive` extraction of the commit named, never on the shared
worktree. Two commits sit between the anchors and belong to no part of this task: `86188c5` (the plan
approval record) and `b3b0799` (a concurrent `acpgen` ODT fix).

| Anchor | Scope | Interpreter | Command | Observed |
| --- | --- | --- | --- | --- |
| `8a339f4` | Whole suite | venv 3.14.7 | `./.venv/Scripts/python.exe -B -m unittest discover -s tests` | `Ran 904 tests` / `OK (skipped=13)`, rc 0, 63.0 s |
| `8a339f4` | Whole suite | `/usr/bin/python3.11` | `python3.11 -m unittest discover -s tests` | `Ran 318 tests` / `FAILED (failures=3, errors=32, skipped=4)`, rc 1, 9.8 s |
| `8a339f4` | `achat` modules only | venv 3.14.7 | `-m unittest discover -s tests -p 'test_achat_*.py'` | `Ran 208 tests` / `OK (skipped=12)` |
| `8a339f4` | `achat` modules only | `/usr/bin/python3.11` | same, 3.11 | `Ran 208 tests` / `OK (skipped=2)` |
| `29bc594` | Whole suite | venv 3.14.7 | `./.venv/Scripts/python.exe -B -m unittest discover -s tests` | `Ran 922 tests` / `OK (skipped=13)`, rc 0, 39.4 s |
| `29bc594` | Whole suite | `/usr/bin/python3.11` | `python3.11 -m unittest discover -s tests` | `Ran 323 tests` / `FAILED (failures=3, errors=32, skipped=4)`, rc 1, 8.2 s |
| `29bc594` | `achat` modules only | venv 3.14.7 | `-m unittest discover -s tests -p 'test_achat_*.py'` | `Ran 213 tests` / `OK (skipped=12)` |
| `29bc594` | `achat` modules only | `/usr/bin/python3.11` | same, 3.11 | `Ran 213 tests` / `OK (skipped=2)` |

The 213 `achat` items are green on both interpreters, against 208 at the first anchor and 192 at
`6b9d6ac`. The `achat` skip counts are one higher on an extraction than in a worktree run, where they
are `skipped=11` and `skipped=1`, because the row that shells out to `git check-ignore` skips in a
tree without `.git`.

The 3.11 row's shape is the pre-existing `ruamel` truncation of section 4.1, mapped to named
non-monitoring modules, and it is identical at both anchors: no `ERROR:` or `FAIL:` line names an
`achat` module, the 32 errors are the unimportable placeholders plus
`test_every_module_executes_at_least_one_item`, and the 3 failures are `test_suite_size` collection
rows — six more errors than `6b9d6ac`'s 26, because the concurrent `acpgen` lane added unimportable
modules. Sections 4.1 and 4.2 stay pinned to the anchors they name.

## 5. Known limitations and open items

1. **POSIX modes are requested, not proven, on the delivered mount.** `/mnt/c` states `777` on every
   state-root entry and `chmod` is a no-op there, so the verdict is `DEGRADED`: no POSIX-mode
   confidentiality and no POSIX-mode integrity. `0600` was requested and never verified. The
   operative control is the Windows ACL, which is **unmeasured and not claimed**. `ENFORCED` is
   observable only on a real POSIX filesystem; `UNMEASURED` is the absence of a measurement, not a
   fourth state.
2. **Redaction is pattern-based.** A secret no pattern anticipates is persisted. The documentation
   therefore says "redacted on every read path", never "no secrets at rest".
3. **`uncertain` can be wrong.** A live worker silent for 900 s reads as crashed; the state is
   display-only, nothing is written, and the hint never claims that a retry is safe.
4. **Declared blocked, never "passed"**: the interactive Tk window, its focus order, focus
   visibility and contrast; a third-party MCP host (only raw stdio JSON-RPC is exercised); any
   Oracle-backed row (never, by repository rule). The TTY `--confirm` path is *not* on this list: a
   real pseudo-terminal proves the ordering and both answers.
5. **No retention verb.** The state root grows without expiry and `achat.log` is the unbounded item;
   the manual procedure is in [the operator guide](../achat-monitoring.md#retention).
6. **`achat` cannot create a run.** The twelve verbs stay twelve, so a fresh checkout can only see
   `No runs.`; run creation belongs to the achat CLI this layer monitors and is not part of this
   task. Every demonstration in section 2 seeds its store through `tests/support/seed.py`, a test
   fixture that drives the product writer.
7. **One test docstring names the wrong phrase.** `test_achat_redaction.py`'s threshold test says the
   kept file is reported as `kept:`; the renderer prints `skipped: below threshold` and the assertion
   pins the bucket, not the phrase. The behaviour is correct, the docstring is stale.
8. **The 3.11 whole suite is not a target.** It is red on the base of record for the same reason; a
   red suite passes review only when every id is mapped to a named non-monitoring task.
9. **Review-time drift.** The shared worktree is dirty with the concurrent L5 lane, which is why every
   baseline here is pinned to a `git archive` extraction.
10. **The trigger reaches every store the writer opens, and only through that writer.** A store whose
    trigger another tool dropped keeps only the writer's stem guard: the guard refuses an insert whose
    transcript stem another attempt owns, so that step becomes un-appendable until the offender is
    removed. That is fail-closed by design, and it is reachable by any principal that can write the
    state root — which on the delivered mount is exactly what `DEGRADED` means.
11. **Header-form redaction is an enumeration.** Redaction remains pattern-based, and the six header
    forms enumerated in section 1.6 are a closed list, not a proof: a credential in a form no pattern
    anticipates is still persisted.
12. **The 3.11 whole suite is red at both anchors.** It is red for the same pre-existing,
    non-monitoring reasons recorded in section 4.6, and a red 3.11 suite stays acceptable only while
    every failing identifier maps to a named non-monitoring task at that commit.
13. **A refused mutation consumes its token.** The token is marked used in its own transaction before
    the effect is applied, so a mutation that then fails — a `retry` on a perturbed store, say —
    leaves a spent token and an unchanged state. A fresh `issue-token` is the recovery.
14. **The token travels in `argv`.** `--token <value>` is visible in the process table and in the shell
    history for that one invocation; the exposure is bounded by the default 300 s TTL, by single use,
    and by the fact that only the sha256 is stored.
15. **The scan decides direct syntax.** A form it does not name — a banned callable reached through a
    wrapper the scan does not model, for instance — is a documented residual, not a proof of the
    reader boundary.

## 6. Changelog proposal

Not applied: `CHANGELOG.md` is a shared file. Proposal for its single writer, to insert under
`## [Unreleased]` in [CHANGELOG.md](../../CHANGELOG.md). The `### Fixed` block carries the five
findings of section 3.2 and the four follow-ups of section 3.3; adjudication 9 is not there, because
it was found and corrected before anything was published.

```markdown
### Added

- `achat`, a monitoring and control layer for the web-purchase CLI: twelve verbs in eleven
  subcommands (`runs list`, `status RUN_ID [--watch]`, `show RUN_ID ETAPE`, `transcript RUN_ID
  [ETAPE]`, `stop`, `resume`, `retry`, `rotate-transcripts`, `issue-token`, `monitor`, `mcp`). One
  git-ignored state root `.achat-cli/` holds the SQLite state (rollback journal, `synchronous=FULL`,
  identity `application_id 0x41434854` / `user_version 1`, index `attempts_step`), the redacted
  transcripts at `transcripts/<run>/<step>/<ordinal>.jsonl`, `achat.log`, the per-run lock files and
  the reserved `reports/` name. Read verbs open the store `mode=ro` with `query_only`, never create
  the root, never recover a journal by default and never take the run lock. Source:
  `spec/monitoring.spec`.
- Gzip rotation `achat rotate-transcripts [--max-bytes N] [--dry-run]`: the archive is
  `<ordinal>.jsonl.N.gz` with `N = max(existing) + 1`, published completely before the live file is
  truncated, and every candidate is reported with one of four skip phrases; `--dry-run` writes
  nothing. Rotation requires a single-use token and refuses `--confirm`.
- Two-phase control tokens: `achat issue-token RUN_ID {stop,resume,retry,rotate-transcripts}
  [--etape ETAPE] [--ttl 300]` stores only the sha256 of a `secrets.token_urlsafe(32)` value; a
  mutation without a valid, unused, unexpired, in-scope token is refused with one `ERROR:` line and
  exit 1. On a terminal, `--confirm` plus the literal answer `YES` authorises the same verbs in one
  invocation.
- A stdio MCP server (`achat mcp`, JSON-RPC 2.0, standard library only) with four read tools and
  three token-gated mutations; frames are capped at 1 MiB and an oversize frame is refused with
  `-32700` without ending the session.
- A local read-only monitoring window (`achat monitor [--interval SECONDES]`), keyboard operable
  (`F5` refresh, `Ctrl+I` interrupt behind a modal defaulting to No), with a 1000-line live transcript
  tail reset at rotation.
- 213 tests (`tests/test_achat_*.py`) covering state and identity, exit codes, permission verdicts,
  redaction at write and at read, rotation, the token channel, the terminal challenge through a
  pseudo-terminal, the MCP protocol surface and the headless GUI view model.

### Changed

- `.gitignore:16` is `.achat-cli/` instead of `achat-cli/`, so the state root is ignored wherever it
  appears.
- `tests/test_suite_size.py` derives the permitted first-party imports from the
  `[tool.setuptools.packages.find]` include of `pyproject.toml` plus a named
  `UNINSTALLED_FIRST_PARTY = {"orchestration", "support"}`, instead of a literal set; a missing or
  unparseable include fails hard.
- `pyproject.toml` adds `achat*` to the packaging include and the `achat = "achat.cli:main"` console
  script.

### Fixed

- A control token issued for one run no longer mutates another, as the separate operator confirmation
  of `spec/monitoring.spec` requires: the stored `run_id` is checked with the verb and the step inside
  the same write transaction, and a cross-run token is refused with the single byte-identical
  `ERROR: ` line and exit 1.
- The reader-boundary static scan now fails on every clause of the read-only default of
  `spec/monitoring.spec`: recover, run lock, read-write open and connection write attribute are
  decided from the AST, so an attribute call, a `"?mode=rw"` URI and an `isolation_level` assignment
  are caught instead of passing.
- `attempts` is append-only in the schema: a `BEFORE DELETE` trigger refuses a middle delete, and the
  writer refuses an insert whose transcript stem another attempt owns, so a transcript file is no
  longer re-attributed to a shorter rank or appended to by the next attempt.
- A credential carried in a prose header form (`Authorization: Bearer …`, `Authorization: Basic …`,
  `Authorization: Digest …`, `authorization=…`, a bare `Bearer …`, `x-api-key: …`) is masked as a
  whole before persistence and again on every read path, instead of losing only the scheme word and
  reaching `attempts.result`.
- `retry --confirm` writes its audit line: the audit ordinal comes from the writer's
  `Store.latest_ordinal`, so an applied confirmation no longer fails after the retry row was
  committed.
- `issue-token` never prints a value beginning with `-`, so the `Next:` line it prints is usable as
  printed and `--token <value>` is not read as an option.
- Redaction masks a scheme word only in a header or an assignment context, so ordinary prose such as
  "Basic authentication is required" is left intact, and a Digest credential set is masked to the end
  of its line instead of losing only its first token.
- The reader-boundary scan also fails on `allow_recovery=True`, on file writes through `open`,
  `os.open`, `os.replace` and the path write methods, on a name reached through
  `getattr`/`eval`/`__import__`, on a banned callable imported under an alias, on a read-write URI
  assembled from adjacent literals, and on a module under `achat/monitoring/` that is neither a
  scanned reader nor a named non-reader.
- The append-only trigger reaches every store the writer opens: a store created before the trigger
  existed has it re-asserted on open, additively, with no column and no `user_version` change, while a
  read-only open still creates nothing.

### Security

- Every persisted text is redacted before persistence and again on every read path: transcript keys
  and payload, `attempts.result`, the run intention, and both log handlers. Pattern redaction is best
  effort, and the documentation says "redacted on every read path", never "no secrets at rest".
- `state.sqlite3`, its journal, the transcripts, the archives, `achat.log` and the run lock are
  requested `0600` and the directories `0700` under `umask 077`. On a filesystem that cannot carry
  POSIX modes the layer reports `Permissions: DEGRADED` with one warning, and `ACHAT_REQUIRE_0600=1`
  makes that verdict fatal.
- Recovery of a hot journal is confined to one function behind one hard-coded statement, reachable
  only from the store factory and only for the four CLI read verbs: the MCP server and the GUI refuse
  instead, and `ACHAT_NO_RECOVER=1` disables it everywhere.

### Known limitation

- The delivered `/mnt/c` mount reports world access on every state-root entry and `chmod` is a no-op
  there, so `DEGRADED` means no POSIX-mode confidentiality and no POSIX-mode integrity: `0600` was
  requested, never verified, and the Windows ACL is unmeasured and not claimed. The Tk window's focus
  order, focus visibility and contrast, and any third-party MCP host, are declared blocked rather
  than verified.
```

## 7. Documentation index proposal

Not applied: [docs/README.md](../README.md) is a shared file. Proposal for its single writer: one row
in the page table, immediately after the "Command-line monitoring" row.

```markdown
| [achat monitoring](achat-monitoring.md) | Operator guidance for the `achat` monitoring layer: the twelve verbs, the three environment variables, the permission verdicts and their delivered-mount truth, the derived `uncertain` rule, redaction, the rotation and retention procedures, the `Error:`/`ERROR:` split, the MCP codes and the monitoring window. |
```

No second row is needed for this task note: the existing `[tasks/](tasks/)` row already covers
`docs/tasks/<id>.md`. The "Marked documents" list is untouched, because both new documents carry
reproducible evidence and therefore need no evidence-status banner.

## 8. What this step does not deliver

- **No `docs/releases/vX.Y.Z.md`.** Plan §10 `R-1` (release identity) stays open for release time,
  and the recommendation recorded there stands: the `achat` CLI needs a release later than `v2.3.0`,
  because it cannot be an ancestor of the `v2.3.0` commit while integration stays deferred. A version
  note must not describe behaviour that is merged nowhere yet. The inputs that note will need are
  prepared in section 10.
- **No default-branch integration.** `origin/main` is `71d4fa8` and holds none of the prerequisites;
  §3 of the plan forbids the changelog edit, and this task deliberately touches neither
  `CHANGELOG.md`, `README.md`, `docs/README.md` nor `docs/releases/`.
- **No changelog or index edit.** Sections 6 and 7 are proposals, applied by their single writer once
  both lanes have merged (gaps G16 and G45).

## 9. Pushed range (OD-5, R45)

The delivery ruling publishes this work as a **non-default branch**: commits land on
`task/acpgen-v2.3.0`, only verified commits are pushed, and the branch name is never merged into the
default branch in this task. Publication is not approval, and that matters here because a push of
this branch also publishes the concurrent L5 lane's commits before their own independent reviews.

At the time this note was written the branch had not been pushed (`origin` carries only `main`), and
it was **14 commits ahead of `origin/main` (`71d4fa8`)**; this documentation commit adds one more.
The first push publishes every commit on the branch, so the operator records the range immediately
before pushing:

```bash
git log --oneline origin/task/acpgen-v2.3.0..HEAD      # before the first push: use origin/main..HEAD
git ls-remote origin refs/heads/task/acpgen-v2.3.0     # after: the SHA must equal git rev-parse HEAD
git ls-remote origin refs/heads/main                   # after: must still be 71d4fa8
```

No SHA list is written here, because the push has not happened in this step and a pre-written list
would describe commits that do not exist yet. The list is captured at push time and appended to this
section by the operator, together with the two `ls-remote` answers.

## 10. Version documentation inputs (for `docs/releases/vX.Y.Z.md`, at release time)

Release identity is item **R-1** of [the plan](../plans/achat-monitoring-plan.md#10-decisions): open,
and deferred to release time. This task writes no `docs/releases/` file and no changelog entry, and
R23 is a post-integration row: the changelog proposal of section 6 and the index proposal of section 7
are applied by their single writer once both lanes have merged. The inputs below are prepared here so
that the release note is a selection, not an investigation; they describe behaviour that is merged
nowhere yet, so the note must not be written before the release identity is decided. The commit
`29bc594` is the anchor of record of this note, and section 4.6 carries its measured rows beside the
first anchor's.

| Subject | What the release note must say |
| --- | --- |
| The twelve verbs and the read-only default | One monitoring and control layer, twelve verbs in eleven subcommands, one git-ignored state root, and a read-only default: `runs list`, `status [--watch]`, `show`, `transcript` never create the root, never recover a journal unless a read verb asks once for it, never take the run lock and never write |
| The two-phase token and the terminal challenge | `issue-token` stores only the sha256 of a single-use value scoped to a run, a verb and a step; off a terminal, and for every MCP mutation, that token is mandatory. On a terminal, `--confirm` echoes the scope and applies the mutation only for the literal answer `YES`, and every applied confirmation writes one audit `WARNING: confirm` line |
| The three permission verdicts | `ENFORCED`, `DEGRADED` and `UNMEASURED`, decided by `stat` alone; `DEGRADED` means **no POSIX-mode confidentiality and no POSIX-mode integrity on this mount** — the modes were requested, never verified, and the Windows ACL is unmeasured and not claimed — and `ACHAT_REQUIRE_0600=1` makes that verdict fatal |
| The derived `uncertain` state | A `running` attempt with no recorded outcome after 900 s is **displayed** as `uncertain`, with one warning and one next-step hint in `status` and `show`; nothing is stored and no reader ever transitions the state |
| The four MCP read tools with gated mutations | `achat mcp` serves JSON-RPC 2.0 over stdio with four read tools (`runs_list`, `status`, `show`, `transcript`) and three token-gated mutations; it never recovers a hot journal, never confirms a mutation, caps frames at 1 MiB and answers `-32603` with one fixed text |
| The local GUI | `achat monitor` is a local read-only Tk window over a tkinter-free view model: the permission verdict in the header, text-carried state, a 1000-line tail reset at rotation, `F5` and `Ctrl+I` behind a modal whose default answer is No. Focus order, focus visibility and contrast stay declared blocked |
| The five fixes | The token scope bound to its run, the reader-boundary scan that fails on every clause it declares, the append-only `attempts` schema with the writer's stem guard, the prose header credential masked as a whole, and the audit line of an applied `retry --confirm` (section 3.2) |
| The four follow-ups | An issued token is always usable as printed, redaction leaves ordinary prose alone while masking a Digest credential set to the end of its line, the scan also fails on file writes, dynamic access, aliased imports, assembled read-write URIs and `allow_recovery=True`, and every store the writer opens carries the append-only trigger (section 3.3) |

The lifecycle a release note has to convey, in one diagram:

```mermaid
stateDiagram-v2
    [*] --> created: the monitored CLI records the run
    created --> running: the worker inserts its first attempt
    running --> passed: an attempt records an outcome
    running --> stopping: stop requested by token or by YES
    stopping --> stopping: the worker finishes the attempt in flight
    stopping --> passed: the worker honours the stop
    passed --> invalidated: a retry of an upstream step
    invalidated --> running: the retry inserts a new attempt
    passed --> [*]
    invalidated --> [*]
    note right of running
        uncertain is displayed, never stored:
        a running attempt silent for 900 s
    end note
    note right of passed
        every attempt writes transcripts/RUN/STEP/ORDINAL.jsonl;
        above max-bytes the file becomes ORDINAL.jsonl.N.gz
    end note
```

The run's state is derived from its steps and attempts, and `state.sqlite3` stores no run-level status
column; `uncertain` is a display, and rotation archives are numbered `max(existing) + 1` with a gap
never refilled.

The links a release note needs, written from `docs/releases/vX.Y.Z.md`:

| Target | Link | What it supplies |
| --- | --- | --- |
| This task note | [`../tasks/achat-monitoring.md`](../tasks/achat-monitoring.md) | The delivered surface, the operator-facing strings, the `D/I/U` register and sections 5 and 6 |
| The operator guide | [`../achat-monitoring.md`](../achat-monitoring.md) | Usage guidance: the verbs, the three environment variables, the verdicts, redaction, rotation and retention, the `Error:`/`ERROR:` split and the MCP codes |
| The plan (reviewed, revision 4) | [`../plans/achat-monitoring-plan.md`](../plans/achat-monitoring-plan.md) | The rulings, the increments and the decisions, with release identity as R-1 |
| The verification anchors | [`../tasks/achat-monitoring.md#46-verification-anchors-8a339f4-and-29bc594`](../tasks/achat-monitoring.md#46-verification-anchors-8a339f4-and-29bc594) | The measured suite and `achat`-module rows of section 4.6 on both interpreters, at `8a339f4` and at `29bc594`, the anchor of record |
