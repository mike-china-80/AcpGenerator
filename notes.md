# Notes: orchestration runs

Run in WSL, where `vibe-acp` is installed, with the project interpreter (CPython 3.14.10,
sqlite 3.54.1, built by `uv`): `source ~/.venvs/acpgen/bin/activate` in every new terminal. Goal: deliver as fast as possible, in
phase `dev`.

## Launch

```bash
cd /mnt/c/DEV/AcpGenerator
source ~/.venvs/acpgen/bin/activate
git switch task/orchestrator-gui-v2.6.0

REQUEST='release v2.6.0
Implement spec/orchestrator_gui.md: R-OG-20.5 to R-OG-20.7 and R-OG-21 are new.
Build on the code delivered in v2.5.0: fix and extend it, do not rewrite it.
agents/product_designer.md and agents/tester.md are already rewritten on this branch: do not touch them.
Priority: R-OG-22.1 (the Providers buttons do nothing) and R-OG-22.3, then R-OG-17.1
(automatic reading), then R-OG-20.5 (measure each agent catalogue), R-OG-20.6 and R-OG-20.7,
then R-OG-21.
The operator's answers to the open questions of runs 4bd0ee82e6c9 and 30ab5bcbe71e are in
spec/orchestrator_gui.md (Decisions of the operator for this release) and in
docs/tasks/orchestrator-gui-decisions.md: apply them, including the UTF-8 questions block.
Where a clause of old_spec/acpgen_and_monitor.spec forbids what these ask,
amend it with an S1 item and re-pin.
Split into increments if useful; this run delivers every one of them.
Work on branch task/orchestrator-gui-v2.6.0 and leave the worktree committed.'

RUN_ID=$(python -m orchestration create vibe "$REQUEST" --phase dev | tail -n 1)
echo "$RUN_ID" > .acp-orchestrator/last-run-id
mkdir -p build/previews

tmux new-session -d -s acpgen \
  "python -u -m orchestration start $RUN_ID --acknowledge-uncertain 2>&1 | tee -a build/previews/run-$RUN_ID.log"

sleep 3   # the log appears once the tmux session has started
tail -F build/previews/run-$RUN_ID.log   # Ctrl+C leaves the run alone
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
