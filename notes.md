# Notes: orchestration runs

Run in WSL, where `vibe-acp` is installed. Goal: deliver as fast as possible, in
phase `dev`.

## Launch

```bash
cd /mnt/c/DEV/AcpGenerator
git switch task/orchestrator-gui-w2 2>/dev/null || git switch -c task/orchestrator-gui-w2

REQUEST='Implement Part D (R-OG, component v2.1) of old_spec/acpgen_and_monitor.spec.
Goal: deliver as fast as possible, small increments, all delivered by this run.
Apply the operator answers in docs/tasks/orchestrator-gui-decisions.md and reuse
the plan work already committed under docs/plans/.
The release authority and the older specs live in old_spec/; leave them there.
Work on branch task/orchestrator-gui-w2 and leave the worktree committed.'

RUN_ID=$(python -m orchestration create vibe "$REQUEST" --phase dev | tail -n 1)
echo "$RUN_ID" > .acp-orchestrator/last-run-id
mkdir -p build/previews

tmux new-session -d -s acpgen \
  "python -u -m orchestration start $RUN_ID --acknowledge-uncertain 2>&1 | tee -a build/previews/run-$RUN_ID.log"
```

In phase `dev` nothing blocks: open points, security included, are recorded in
`docs/tasks/run-$RUN_ID-decisions.md`. Write your answers in that file.
`--acknowledge-uncertain` also retries an interrupted step.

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
