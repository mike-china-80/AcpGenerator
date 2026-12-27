# The `claude` agent

The orchestration console can drive the Claude Code CLI as an agent that runs a
run's steps, beside `vibe`, `codex`, `agy` and `ollama` (`R-OG-32`, delivered in
v2.6.1). This page records how it works and how to use it. It does not replace the
specification ([spec/orchestrator_gui.md](../spec/orchestrator_gui.md), sections
32 and 80).

## What it is

- A run, a step or a role can name the agent `claude`. `python -m orchestration
  create claude "<request>"` creates a run driven by it, and the Launch page offers
  it when the CLI is found.
- The CLI is found through the console's executable resolver, which searches the
  absolute entries of `PATH`, then `~/.local/bin` and the usual install folders. A
  file named `claude` in the working directory is never run.
- Without the CLI the agent is "Not installed", and `create` refuses the run with
  one `Error: ` line. A step never falls back to another agent.

## How the console drives it

Interface used: the CLI's headless **stream-json** mode, never its interactive
terminal.

| Aspect | Behaviour |
| --- | --- |
| Command | `claude -p --input-format stream-json --output-format stream-json --verbose`, plus `--session-id`, `--permission-prompts none`, a permission mode and, when the step has a model, `--model`. |
| Input | One stream-json user line carrying the prompt, then end of input. The prompt is never in the argument vector, so it does not appear in `ps` or in the stored command. |
| Permission mode | `acceptEdits` with the tools Read, Edit, Write, Glob, Grep and Bash for `implement` (and the declared tasks of a parallel implement); `plan` for every other step. Permission prompts are never answered by a host: what is not allowed is denied. |
| Environment | An allowlist (`CLAUDE_ENV_ALLOWED`: home, `PATH`, locale, temporary folders, a few platform variables), plus the two variables that switch off client self-update. Nothing named `ANTHROPIC_*`, `*KEY`, `*TOKEN` or `*SECRET` is on the list. The CLI uses the operator's own sign-in. |
| Result | The `result` event carries the final message, read for the `OUTCOME:` line. Background subagents make the CLI emit one `result` per wake-up: a result without an `OUTCOME:` line is held and reading goes on to the last one. An error result fails the step with its text. |
| Stop | A stop asked of the console ends the child through its own process handle and the step reads `stopped`; resuming starts a fresh session, and the prompt asks it to inspect partial work. Ctrl+C on a run is different: the attempt is `uncertain` and is not retried (`R-OG-74`). |
| Idle | A turn with no new record and no running child command for the idle limit is ended (`R-OG-46`). |
| Transcript | Every line is captured, and masked when shown, like the other agents'. |
| Delegations | The console reads the subagent calls in the stream and records each one (delegator, role, outcome) for the run page and the map (`R-OG-64`). |

## Models

The catalogue is read from the CLI itself: one control request on standard input
(`initialize`), then end of input. Only the model names of the reply are kept; the
account, the organisation and the command list in the same reply are not read.
That listing child gets its own, smaller environment (the console's launch
variables), not the one of a turn.

- The default model of the Anthropic provider is declared once, in
  `PROVIDER_DEFAULT_MODEL` of `orchestration/bridge.py` (`R-OG-67.1`).
- A chosen model that is neither in the stored catalogue nor the default makes the
  console refresh the catalogue once and judge again. Still absent after a
  successful refresh, the step fails once and the message names the catalogue, its
  source and its date. When the refresh is impossible, the step starts with a
  warning (`R-OG-80.1` to `80.3`).
- When the CLI itself refuses the model, the step ends without a retry
  (`R-OG-80.4`).

### The model asked for is not always the model served

The console records, per attempt, the interface used and the model the CLI
reports: the one of its start event, then the first one listed in the `modelUsage`
of a `result` event. A turn whose subagents use other models lists several, so this
is one name and not the full usage. No check fails a step when it differs from the
choice. The step page (`/runs/<id>/steps/<step>`) shows it in the line `Interface
used: headless stream-json · model served: …`.

For the record, a measurement of 2026-12-09 with CLI 2.1.341 (not repeated for
this page): a turn that asked for `haiku` announced `claude-haiku-5-5` in its start
event, while its replies and usage were counted on `claude-sonnet-5-5`. If a run
must use a given model, read that line on the first attempt.

## Using it

From a terminal in WSL:

```bash
source ~/.venvs/acpgen/bin/activate
RUN_ID=$(python -m orchestration create claude "$REQUEST" --phase dev --model sonnet | tail -n 1)
python -u -m orchestration start "$RUN_ID"
```

A step can name another agent or model with `--choice STEP:AGENT:MODEL`, a role
with `--role ROLE:AGENT:MODEL`. Follow a run with `python -m orchestration status
"$RUN_ID" --watch`.

## Verification

Offline, with stub children and no account: `tests/test_orchestration_claude.py`
(the kind, the command, one line then end of input, later results, stop, masking,
the catalogue and its projection, the interface record).

## Known limits

- The model given to a role is conveyed in the prompt text: it is a record, not a
  control.
- A resumed step starts a fresh session, not the previous one.
