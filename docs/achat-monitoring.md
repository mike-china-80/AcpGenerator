# `achat` monitoring and control — operator guide

Everything an operator needs to watch, inspect, rotate and (with a token) control achat runs. The
layer is the twelve verbs of [spec/monitoring.spec](../old_spec/monitoring.spec), delivered by the
[achat-monitoring task note](tasks/achat-monitoring.md); its conformance register lives there and not
here.

Run the commands from the repository root. The examples write `achat`; resolve it to the installed
console script `achat.exe` in the virtual environment's `Scripts` directory, or to the module form
`python -m achat`, which is the same entry point.

All console state lives in the git-ignored `.achat-cli/` directory at the project root:

| Entry | Content |
| --- | --- |
| `state.sqlite3` | Runs, steps, attempts and issued tokens. Rollback journal, `synchronous=FULL` |
| `transcripts/<run>/<step>/<ordinal>.jsonl` | The redacted capture of one attempt; `<ordinal>` is the attempt's rank in its step |
| `transcripts/<run>/<step>/<ordinal>.jsonl.N.gz` | A rotated archive |
| `achat.log` | The file log: INFO, or DEBUG with `--verbose`; console shows WARNING and above |
| `<run>.lock` | The per-run lock a worker holds |
| `reports/` | Reserved name. Nothing in this layer creates or reads it |

## Who writes, and who only reads

```mermaid
flowchart LR
  subgraph reads["read paths"]
    R["CLI read verbs<br/>runs list, status, show, transcript"]
    G["monitor<br/>window view model"]
    M["mcp<br/>stdio server"]
  end
  subgraph writes["write paths"]
    C["CLI control verbs<br/>stop, resume, retry, rotate-transcripts"]
    T["issue-token"]
  end
  D[("state.sqlite3")]
  X["transcripts/run/step/ordinal.jsonl"]
  L["achat.log"]
  R -->|"ReadStore: mode=ro, query_only"| D
  G -->|"ReadStore, never recovers"| D
  M -->|"ReadStore, never recovers"| D
  C -->|"Store: BEGIN IMMEDIATE"| D
  T -->|"Store"| D
  R --> X
  G --> X
  M --> X
  C -->|"archive then truncate"| X
  R --> L
  G --> L
  M --> L
  C --> L
  T --> L
```

The read paths never create the root, never take the run lock and never write; the four CLI read
verbs are the only callers allowed to roll back a hot journal, and even they only after the store
factory has decided to. `mcp` and `monitor` never recover: they refuse and leave the journal in place.

## The twelve verbs

| Verb | What it does |
| --- | --- |
| `achat runs list` | Every run: id, kind, intention and creation time, one line each. `No runs.` on a missing root and on an existing empty store |
| `achat status RUN_ID` | One-shot state: the run line with `Permissions: <verdict>`, then one block per step |
| `achat status RUN_ID --watch` | The same block refreshed once per second, with `refreshed HH:MM:SS (Ctrl+C to exit)`. Ctrl+C exits `130` |
| `achat show RUN_ID ETAPE [--ordinal N]` | Every attempt of one step: `Attempt <n>`, status, start, `Finished:`, `Transcript:` pointer, then the result wrapped at 80 columns and never clipped |
| `achat transcript RUN_ID [ETAPE] [--raw] [--last N] [--ordinal N]` | The redacted timeline of one attempt; `--raw` prints the stored redacted JSONL; `--last N` keeps the last N records (`N` at least 1) |
| `achat stop RUN_ID {--token T \| --confirm}` | Asks the worker to stop at its next milestone; prints `Stop requested.` |
| `achat resume RUN_ID {--token T \| --confirm}` | Clears the stop request and resumes at the first unfinished step; prints `Resume requested.` |
| `achat retry RUN_ID ETAPE {--token T \| --confirm}` | Opens a new attempt for one step, invalidates every downstream result; prints `Retry scheduled.` |
| `achat rotate-transcripts [--max-bytes N] [--dry-run] [--token T]` | Gzips live transcripts above the threshold and truncates them |
| `achat issue-token RUN_ID {stop,resume,retry,rotate-transcripts} [--etape ETAPE] [--ttl 300]` | Phase 1 of the token pair: prints `Token:`, `Scope:`, `Expires:` and `Next:`; only the sha256 is stored |
| `achat monitor [--interval SECONDES]` | The local read-only window |
| `achat mcp` | The MCP server over stdio |

Global flags: `--version` prints `achat 0.1.0`; `--verbose` logs DEBUG to the file and lifts the
console to DEBUG as well. `achat --help` lists eleven subcommands and no others.

Reading conventions worth knowing before the first run:

- The ordinal is the only attempt number any surface prints. `attempts.id` is an SQLite key and is
  never shown; almost every bug report about "the wrong attempt" is a report about the id.
- `transcript` without `ETAPE` selects the newest step that has an attempt, else the first step.
- Timestamps are UTC ISO-8601 as stored; the status blocks and the watch header print `HH:MM:SS`.
- `show` results and every refusal wrap at 80 columns with a two-space hanging indent; `runs list`
  prints one unwrapped line per run, four columns separated by two spaces.
- Each run of non-printable characters becomes exactly one `?`, so a control character smuggled into
  a transcript can never reach a terminal or a widget.

## The three environment variables

Exactly three exist. Every one of them is an escape hatch, and each row of the matrix has an unset
counterpart, so nothing passes only because a variable is set.

| Variable | Effect | Unset behaviour |
| --- | --- | --- |
| `ACHAT_STATE_DIR` | The state root, absolute or relative to the working directory | `./.achat-cli` below the working directory. An empty value counts as unset, so `export ACHAT_STATE_DIR=` cannot redirect state by accident |
| `ACHAT_REQUIRE_0600` | Only the value `1` is accepted: it turns a `DEGRADED` verdict into one `ERROR: ` line and exit `1`. Any other value is misuse, exit `2` | `DEGRADED` stays a warning |
| `ACHAT_NO_RECOVER` | Only the value `1` is accepted: it forces the recovery refusal path, so a hot journal stays in place | the four CLI read verbs may roll back one hot journal |

Two numeric options follow different rules, and both refuse rather than guess: `--ttl` must be a
positive integer, and `--interval` accepts a finite number of seconds in `(0, 3600]`. Anything else is
misuse, exit `2`.

## Permissions: three verdicts, and what the delivered mount really is

The verdict is decided by `stat` alone, so a read verb can print it without writing anything:

| Verdict | When | Console |
| --- | --- | --- |
| `ENFORCED` | The root is `0700`, the database `0600`, and no entry of the transcripts tree grants group or other access | `Permissions: ENFORCED` |
| `DEGRADED` | At least one entry grants group or other access; **and always on `win32`**, by definition | `Permissions: DEGRADED` plus exactly one `WARNING: permissions …` line, exit `0` |
| `UNMEASURED` | The root or the database is absent, or the root's owner modes cannot be read (for example `0500`) | `Permissions: UNMEASURED` plus one `WARNING:`, exit `0`. It degrades rather than erroring, so no read verb fails because it could not measure |

The delivered mount is **`DEGRADED`**. On `/mnt/c` every entry states `777` and `chmod` is a no-op, so
`DEGRADED` means **no POSIX-mode confidentiality and no POSIX-mode integrity**: `0600` was requested,
never verified, and the operative control is the Windows ACL, which is unmeasured and not claimed.
Redaction before persistence and sha256-only tokens do not restore either property.

`ACHAT_REQUIRE_0600=1` is the only way to make the verdict fatal. It promotes `DEGRADED` and never
`UNMEASURED`, so a CI gate that sets it still reads a `0500` root instead of failing to.

## The `uncertain` rule

`uncertain` is **displayed, never stored**. When an attempt's stored status is `running`, `finished`
is empty and its `started` timestamp is at least 900 seconds old, the status block reads:

```text
  Parse  uncertain  attempt 1  02:41:36  (no outcome after 900 s)
```

and the same invocation prints exactly one
`WARNING: attempt 1 of Parse has recorded no outcome after 900 s.` plus, in the one-shot `status` and
in `show` only, one `Next: check for partial effects with achat show <run> Parse, then retry.`

The rules that keep this honest:

- Nothing is written. `attempts` has no derived column, the stored status stays `running`, and only a
  writer changes truth. Two readers may therefore disagree at different instants; the transition is
  monotone.
- `--watch` and `transcript` do not print the `Next:` line, and the watch loop does not repeat the
  warning every second. `show` adds `No outcome recorded at HH:MM:SS; the worker may have stopped
  silently.`; `transcript` adds `Note: this attempt has no recorded outcome; records above are all.`
- The hint never claims a retry is safe. It tells you to look for partial effects first.
- An unparseable, absent or future `started` renders `running` plus exactly one ambiguity warning: the
  display degrades instead of inventing a crash.
- Age is the only evidence. A directory scan, a per-row `stat` or a lock probe is deliberately not
  used, because a lock probe on the delivered mount can silently report "not held" and would declare a
  live run crashed.

## Redaction

Redaction runs **before persistence**, on every stored text: transcript keys and payloads,
`attempts.result`, the run intention, and both log handlers. It runs **again at read time** on every
path that can show text: `transcript`, `transcript --raw`, `show`, `runs list`, the rotation report,
the MCP tools and the window's tail. A hand-written unredacted `.jsonl` is therefore still safe to
print or to forward, and `--raw` is not a bypass.

Pattern redaction is best effort. The supported statement is **"redacted on every read path"**; the
unsupported one is "no secrets at rest", and this page does not make it. A value no pattern
anticipates, written by something other than the product writer, can survive in the database. Treat
the state root as sensitive regardless of the verdict: `***REDACTED***` is substituted for
`password=…`-style assignments, `Bearer` credentials, JWT `eyJ…` values, URL userinfo and
`sk-…`/`ghp_`/`github_pat_` tokens, and for a fixed list of secret-looking keys.

## The token gate

```mermaid
flowchart TD
  A["stop / resume / retry"] --> B{"--token and --confirm<br/>together?"}
  B -->|yes| U["ERROR: --token and --confirm cannot be combined<br/>exit 2"]
  B -->|no| C{"--confirm given?"}
  C -->|yes| D{"stdin a terminal?"}
  D -->|no| E["ERROR: --confirm needs an interactive terminal<br/>exit 2, no Store constructed, no root created"]
  D -->|yes| F["print Scope: verb run step<br/>then read one line"]
  F -->|"the literal YES"| G["apply, one WARNING: confirm audit line,<br/>print Stop requested. / Resume requested. / Retry scheduled."]
  F -->|"Enter, empty or anything else"| H["ERROR: verb not applied:<br/>no confirmation was given.<br/>exit 1"]
  C -->|no| I{"token given?"}
  I -->|no| J["ERROR: verb not applied: no valid, unused,<br/>unexpired operator token.<br/>exit 1, stdout empty"]
  I -->|yes| K{"valid, unused, unexpired,<br/>in scope?"}
  K -->|no| J
  K -->|yes| L["consume the token, apply,<br/>print the confirmation"]
```

`issue-token` prints the value once:

```text
Token: <43-character value>
Scope: stop 4f2a9c1b7d30
Expires: in 300s
Next: stop 4f2a9c1b7d30 --token <value>
```

`--etape` is mandatory for `retry` and meaningless for `stop` and `resume`. A token is scoped to one
verb, one run and (for `retry`) one step, is single use, and expires after `--ttl` seconds. The
printed value is the authorisation itself: only its sha256 is stored, so it cannot be recovered, only
reissued. Treat it as a secret and keep it out of tickets, transcripts and pasted logs.

The rotation token is different in one respect: it is issued against a run (`achat issue-token RUN_ID
rotate-transcripts`) but is checked by its digest alone, because rotation is not a per-run action.

Refusals are byte-identical for an absent, empty, unknown, expired, reused and wrong-scope token: one
`ERROR: ` line, empty stdout, exit `1`, no token echo, no local path. The refusal carries no `Next:`
line, because the six cases must stay byte-identical; the pointer to the next move lives in the
`issue-token` output and in the MCP payload.

Residual risk, stated rather than hidden: a principal that owns the terminal can answer the
challenge, and the window's modal is **not** a confirmation channel — it issues and consumes no token.

## Rotation

```mermaid
flowchart TD
  S["rotate-transcripts<br/>--max-bytes N, --dry-run"] --> DRY{"--dry-run?"}
  DRY -->|yes| FREE["no token needed,<br/>report only, nothing written"]
  DRY -->|no| TOK{"single-use token?"}
  TOK -->|no| REF["ERROR: rotate-transcripts not applied:<br/>no valid, unused, unexpired operator token.<br/>exit 1"]
  TOK -->|yes| LOCK{"a worker holds the run lock?"}
  LOCK -->|yes| SKIP1["skipped: run lock held<br/>one line per run, nothing truncated"]
  LOCK -->|no| PROT{"attempt running or stopping?"}
  PROT -->|"yes, and the lock is free: stale row"| SKIP2["skipped: below threshold<br/>left intact"]
  PROT -->|no| SIZE{"size above the threshold?"}
  SIZE -->|"no, at or below 10485760 bytes by default"| SKIP3["skipped: below threshold"]
  SIZE -->|yes| ARCH["write ordinal.jsonl.N.gz completely,<br/>fsync, rename, then truncate the live file"]
  ARCH --> NEXT["N = max existing + 1"]
```

Details that matter when you read the report:

- The threshold is exactly `10485760` bytes by default. At or below it nothing moves; one byte more
  and the file rotates.
- Archives are `1.jsonl.1.gz`, `1.jsonl.2.gz`, … A gap is never refilled: deleting an **interior**
  archive leaves a permanent hole. Deleting the **newest** archive makes its number the current
  maximum again, so the next rotation reuses that name — the ruling defines `N = max(existing) + 1`
  and that is what the writer does. Remove archives per run and as a set, never one by one.
- A file at or below the threshold, and a stale protected attempt whose lock is free, are both
  reported with the fourth phrase, `skipped: below threshold`; the report has exactly four skip
  phrases and no fifth.
- `--dry-run` writes nothing, needs no token, and ends with `--dry-run wrote nothing.`. On a root that
  has no store at all, rotation answers `Nothing to rotate.` with exit `0`.
- `--confirm` is refused for this verb with exit `2`: rotation destroys the audit trail, so it must
  not be reachable by a keystroke. Issue a token instead.

Typical loop while a run is live:

```bash
achat status RUN_ID --watch                  # terminal 2
achat show RUN_ID Parse                      # what the last attempt did
achat transcript RUN_ID Parse --last 20       # the last exchanged records
```

## Logs and the two prefixes

One file, `achat.log`, in the state root: INFO by default, DEBUG with `--verbose`. The console shows
WARNING and above, or DEBUG with `--verbose`. Both handlers apply the same redaction filter, and the
console format is `%(levelname)s: %(message)s` — with the colon, which is what makes every
`WARNING: …` and `ERROR: …` line assertable.

**`Error:` and `ERROR:` are two different prefixes and both are correct.** The CLI writes its
failures as `ERROR: <sentence>` (`spec:40`); the monitoring window writes `Error: <sentence>`
(`spec:50`). Scripts, tests and greps must use the one the surface actually emits. The duplicated
`orchestration/` precedent this layer copies emits only `Error: `, so a habit taken from that console
will not match the `achat` CLI. The MCP server emits neither: its refusal is the CLI sentence inside a
`result` with `isError: true`.

Exit codes: `0` success with durable effects, `1` failure with one sanitized line, `2` misuse with a
usage stanza and no side effect, `130` an interrupted watch. A failure line never carries a local path
and never carries a credential; the cause goes to `achat.log`.

`achat bogus` wraps its usage stanza over three lines at 80 columns; a missing argument (`achat show`)
yields the two-line form. In both cases stdout stays empty and the usage head is the first line.

## The MCP server

`achat mcp` speaks JSON-RPC 2.0 over newline-delimited stdio. It answers `initialize`, `ping`,
`tools/list` and `tools/call`, and nothing else.

| Tool | Arguments | Notes |
| --- | --- | --- |
| `runs_list` | none | Requires no argument at all |
| `status` | `run` | The payload carries `Permissions: <verdict>` |
| `show` | `run`, `step`, optional `ordinal` | |
| `transcript` | `run`, optional `step`, `ordinal`, `raw`, `last` | Redacted at read, including `raw` |
| `stop`, `resume` | `run`, optional `token` | Refused without a valid token |
| `retry` | `run`, `step`, optional `token` | Refused without a valid token |

`token` is an *optional* schema property on purpose: an ungated mutation comes back as a tool result
with `isError: true` carrying the CLI's refusal sentence and a next step a model host can act on,
rather than as a schema failure. Protocol codes are bounded: `-32700` for a frame that cannot be
decoded, including one over the 1 MiB cap; `-32600` for a message that is not a JSON-RPC object;
`-32601` for an unknown method; `-32602` only for an unknown tool, non-object arguments or a value
outside a declared enum; `-32603` with one fixed text that never interpolates the exception. An
oversize frame is refused once and the next frame is still answered, so the session survives. A
message with no `id` is answered nothing and executed nothing.

MCP never confirms and never recovers. A mutation needs a token issued through the CLI, and a hot
journal makes a read fail rather than be repaired.

## The monitoring window

`achat monitor [--interval SECONDES]` opens a local Tk window over a tkinter-free view model. The
header reads `<n> runs  Permissions: <verdict>  updated HH:MM:SS`; one row per run carries its id, kind
and state, spelled as text so a monochrome or inverted screen loses nothing.

- `F5` refreshes, `Ctrl+I` interrupts, and the interrupt is the only mutating action: it goes through
  a modal whose default answer is No, applies only to a run in `running` or `uncertain` state, only
  when the store is still readable, and changes nothing otherwise.
- The transcript pane tails the selected attempt: newest 1000 lines, redacted at read, restarting at
  the live file when a rotation publishes an archive.
- The poll is one fresh `mode=ro` store per frame, read-only and never recovering; a frame that cannot
  be read is skipped and the previous rows stay on screen.
- `--interval` accepts a finite number of seconds in `(0, 3600]`. Without tkinter or without a
  display the verb prints one `Error: …` line on stderr and exits `1`.

The window, its focus order, focus visibility and contrast are **not** verified here: they are
declared blocked in the task note. Nothing on this page claims accessibility conformance beyond the
keyboard bindings and the text-not-colour rule.

<a id="retention"></a>

## Retention

There is no purge verb and nothing expires. `.achat-cli/` grows until an operator prunes it, and
`achat.log` is the unbounded item. The procedure, to be done by hand with the runs you name:

1. **Transcripts, per run and as a set.** Delete `transcripts/<run>/` for a run that no worker holds.
   Never delete one `.jsonl.N.gz` on its own: an interior archive leaves a permanent gap, and the
   newest archive lets the next rotation reuse its number.
2. **The log.** Truncating `achat.log` while no verb is running loses only diagnostics; it is an
   unlogged operator act. `*.log` is already git-ignored, and so is the whole root.
3. **The database.** Never touch `state.sqlite3` or its `-journal` while a run is active: the journal
   is the crash-recovery record, and a database removed under a live worker is a corrupt run. Removing
   it deletes the run history, and a file that carries no identity or another version is refused
   rather than migrated — there is no import or export verb in this layer.
4. **`reports/`** stays reserved and empty. Nothing in this layer creates or reads it; the static
   report of `achat-web-cli.spec` will be its only writer.

```mermaid
flowchart LR
  A["transcripts/run/"] -->|"run idle: remove the whole directory"| B["archive set gone,<br/>no gap to reuse"]
  C["transcripts/run/step/2.jsonl.2.gz"] -->|"never alone"| D["gap or reused number"]
  E["achat.log"] -->|"truncate while idle"| F["diagnostics only"]
  G["state.sqlite3"] -->|"never while a run is active"| H["run history lost<br/>or run corrupted"]
```

## Troubleshooting the first five minutes

| Symptom | Cause, and what to do |
| --- | --- |
| `No runs.` with exit `0` | There is no store yet. The twelve verbs do not create runs; the achat CLI does. A demonstration store is seeded through `tests/support/seed.py` (see the task note) |
| `ERROR: the state database is empty and cannot be read` | A zero-byte `state.sqlite3`. It is not an empty store: an empty store has a schema and prints `No runs.` |
| `ERROR: the state database carries no identity` (or "belongs to another application", "written by another version", "not in rollback-journal mode") | The file is not this layer's. It is refused, never migrated. Point `ACHAT_STATE_DIR` at the right root; do not edit the file |
| `WARNING: permissions …` on every venv invocation | The verdict is `DEGRADED` by definition on `win32`. Not an error; set `ACHAT_REQUIRE_0600=1` only if you want it fatal |
| `ERROR: the store was left mid-write and has not been recovered` | A hot journal from a crashed writer, reached by `mcp` or `monitor`, which never recover. Run one CLI read verb (`achat runs list`) so that it rolls the journal back, then retry |
| A refusal with empty stdout | That is the gated-verb shape. Issue a token, or use `--confirm` on a terminal |
| `ERROR: --confirm needs an interactive terminal` | Exit `2` before anything is created. Use a token, or run the verb from a terminal |
| `skipped: run lock held` | A live worker owns that run. Rotate after it finishes, or accept the skip |
| `Transcript: not captured` | The attempt recorded no transcript. Capture is best effort and never fails a run, so this is not an error |

## Related

- [achat-monitoring task note](tasks/achat-monitoring.md) — the authoritative conformance register, the
  acceptance evidence and the known limitations.
- [spec/monitoring.spec](../old_spec/monitoring.spec) — the request this layer implements.
- [Command-line monitoring](monitoring.md) — the `orchestration` console this layer duplicates
  conventions from, and the differences are deliberate: the log location, the `ERROR:`/`Error:` split
  and the missing `Next:` line on refusals.
- [Documentation index](README.md) — all project documentation.
