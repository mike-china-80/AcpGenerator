# Task note: the console never waits on stdin

Source: direct operator request. Governing text:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec) Part A,
`R-A-20`, §18 and `S1-28`.

## What changes for the user

- `orchestration start` prints open operator decisions and exits `1`. It no
  longer prompts, even in a terminal.
- `start --stdin` restores the prompts, on a terminal only.
- `--no-stdin` is removed; a command that still passes it is refused.
- `create` no longer asks whether to resume: it prints the resume command and
  creates a fresh run.
- The `acpgen` application step and delivery's `git` calls get no stdin;
  `GIT_TERMINAL_PROMPT=0` makes a `git` credential request fail.
- `start --max-retries` defaults to `50` (was `3`).

## How to try it

```text
python -m orchestration start RUN_ID           # never waits
python -m orchestration questions RUN_ID       # reads the open decisions again
python -m orchestration start RUN_ID --stdin   # prompts
```

## Verification

Windows, `cd tests && python -B -m unittest discover -s . -p "test_*.py" -t .`
before the commit: `Ran 1569 tests`, `failures=3, skipped=11`.

- `test_the_pinned_commit_carries_the_pinned_authority_blob`: expected until the
  authority write is committed and `PINNED_COMMIT` names that commit.
- The two TTY-refusal tests of `test_acpgen_selection` and
  `test_acpgen_suggest`: the run's stdin was the Windows `NUL` device, which
  reads as a terminal. Both modules and `test_orchestration_no_stdin` rerun with
  a piped stdin: `Ran 120 tests`, `OK`.

After the re-pin, same command with a piped stdin: `Ran 1569 tests`,
`OK (skipped=11)`.

## Authority blob

| When | `HEAD` | sha256 | Lines |
| --- | --- | --- | --- |
| before | `970d90c` | `58cd2caf…` | 3733 |
| after | `7e9d2a2` | `cd3ce4c4…` | 3745 |

The blob differs, so the specification gate and the ITSO verdict are owed at the
new blob before the next landing.

## Known limits

- A step that asks for a decision stops the run at once; the retry budget is not
  spent on it.
- `start --stdin` on a failed step runs that step again before it can prompt.
- A step that fails without asking anything can now be retried 50 times.
