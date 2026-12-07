# Notes: orchestration runs

Run in WSL, where `vibe-acp` is installed. Goal: deliver as fast as possible, in
phase `dev`.

## Launch

```bash
cd /mnt/c/DEV/AcpGenerator
git switch task/orchestrator-gui 2>/dev/null || git switch -c task/orchestrator-gui

REQUEST='Implement spec/orchestrator_gui.spec (component v2.0).
Goal: deliver as fast as possible. This is a dev phase run: bypass non-critical
issues (agents/team_lead.md rule 8), record them, keep increments small.
Operator decisions: open point 1 is a host-side service for the write actions,
the UI staying in Docker; open point 2, amend Part A section 2 of the authority
through the normal gate; open point 3 is the ITSO ruling, and no key characters
are shown until it is given. Answer every other OD through the operator_delegate
with the recommended option instead of returning questions to the console.
Work on branch task/orchestrator-gui and leave the worktree committed.'

RUN_ID=$(python -m orchestration create vibe "$REQUEST" --phase dev | tail -n 1)
echo "$RUN_ID" > .acp-orchestrator/last-run-id
mkdir -p build/previews

tmux new-session -d -s acpgen \
  "python -u -m orchestration start $RUN_ID 2>&1 | tee -a build/previews/run-$RUN_ID.log"
```

When the run completes, `start` delivers: it merges the branch into `main`,
pushes, and cuts the release read from the authority's `Version` row. It retries
a failed step up to 50 times and never waits on stdin.

## Watch (from any new terminal)

```bash
cd /mnt/c/DEV/AcpGenerator
RUN_ID=$(cat .acp-orchestrator/last-run-id)

tail -f build/previews/run-$RUN_ID.log          # live output; Ctrl+C leaves the run alone
python -m orchestration status "$RUN_ID"        # state of each step
python -m orchestration show "$RUN_ID" plan     # result of one step
python -m orchestration questions "$RUN_ID"     # decisions the run is waiting for
```

## Act

```bash
python -m orchestration stop "$RUN_ID"           # stop at the next step boundary
python -m orchestration resume "$RUN_ID"         # continue a stopped run (delivers at the end)
python -m orchestration start "$RUN_ID"          # restart after a failure
python -m orchestration start "$RUN_ID" --stdin  # answer at the keyboard
python -m orchestration start "$RUN_ID" --acknowledge-uncertain  # after checking partial work
```

## Continue without delivering

`resume` takes no `--no-deliver`. Interrupt the worker instead, which loses the
step in progress, check for partial work, then restart:

```bash
tmux kill-session -t acpgen
git status
python -m orchestration start "$RUN_ID" --no-deliver --acknowledge-uncertain
```

## Answer a run's questions and restart it

Write the answers in `docs/tasks/orchestrator-gui-decisions.md`, commit them,
then start the run through this launcher, which adds that file to the prompt of
every step:

```bash
cd /mnt/c/DEV/AcpGenerator
RUN_ID=$(cat .acp-orchestrator/last-run-id)
mkdir -p build/previews

cat > build/previews/start_with_decisions.py <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, ".")
import orchestration.__main__ as console

DECISIONS = Path("docs/tasks/orchestrator-gui-decisions.md").read_text(encoding="utf-8")
original = console.step_prompt


def step_prompt(*args, **kwargs):
    return (original(*args, **kwargs)
            + "\n\nRecorded operator decisions. Apply them, do not ask them again:\n"
            + DECISIONS)


console.step_prompt = step_prompt
sys.exit(console.main(sys.argv[1:]))
PY

tmux new-session -d -s acpgen \
  "python -u build/previews/start_with_decisions.py start $RUN_ID 2>&1 | tee -a build/previews/run-$RUN_ID.log"
```
