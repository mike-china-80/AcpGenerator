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

## Launch v2.7.0 (parallel implementation)

Start it only after v2.6.0 is delivered on `main`: update this branch first
(`git fetch origin && git merge origin/main`), then run:

```bash
cd /mnt/c/DEV/AcpGenerator-v2.7.0
source ~/.venvs/acpgen/bin/activate
git switch task/orchestrator-gui-v2.7.0

REQUEST=$(cat <<'REQ'
release v2.7.0
Implement spec/orchestrator_gui.md section 23 (R-OG-23.1 to R-OG-23.8): the implement step
runs independent tasks in parallel.
Build on the delivered code: fix and extend it, do not rewrite it.
The plan declares, per task, an identifier, its dependencies and the files it owns; the
console computes the waves and runs each wave concurrently, one developer agent per task,
in its own worktree and sub-branch, up to --max-parallel N (default 20, 1 = sequential).
Merge one task at a time with --no-ff; a conflict goes to the Project Lead agent; a failed
task blocks only its dependents; resume runs only tasks not merged.
Show the tasks on the run page, with no inert control and no horizontal scrollbar.
Implement section 24 (R-OG-24.1 to R-OG-24.7): --project PATH, the projects allow-list, the project's
profile overrides and its VERSION file, so the console can work on another git repository.
Implement section 25 (R-OG-25): the release version and the blob pin come from spec/orchestrator_gui.md and
spec/orchestrator_gui.fr.md, no longer from old_spec/acpgen_and_monitor.spec (update pins.py, delivery.py,
AGENTS.md, README.md and the tests). R-OG-24.8: never write any console file into a target project.
Implement section 26 (R-OG-26): each developer runs its task's checks in its own worktree, the test command takes
--jobs N (sharded, isolated state), tester and ITSO reviews start in parallel, and one full-suite gate runs
after the last merge.
Implement section 27 (R-OG-27): every time the pages show is in the viewer's system time zone, through one
formatter; stored values stay UTC.
Implement section 28 (R-OG-28): no placeholder line in the readable transcript, one line per tool call that
follows its status, repeated lines counted.
Implement section 29 (R-OG-29): a "Deliver at the end" checkbox in the launch window, checked by default, that
drops --no-deliver from the spawned argv (amends R-OG-11.3); every gate of the command line still applies.
Implement section 30 (R-OG-30): UTF-8 is the standard at every boundary, the ASCII fold of R-A-24 is withdrawn
everywhere (S1 item, re-pin), unsafe characters show as '?', widths are per code point.
Implement section 31 (R-OG-31): the launch page has nothing disabled for lack of proof; the typed request works,
each model field is a choice among the available models read on load, with a single default entry otherwise.
Implement section 32 (R-OG-32): a `claude` agent kind (the CLI is at ~/.local/bin/claude in WSL), driven through a
non-interactive interface, with its models (for example claude-haiku-5-5) in the combo box of each step.
Implement section 33 (R-OG-33): agents/ux_analyst.md and agents/ui_designer.md are already written on this branch,
do not rewrite them; delete agents/product_designer.md and wire the two roles everywhere the eleven were counted.
The ux_analyst writes docs/design/flows/ for 'launch a run' and 'follow a run and act on it', then the ui_designer
delivers the launch page specimen, redline sheet and copy deck before the page is built.
Cover it offline with stub backends and a scratch repository, with the two plants of R-OG-23.8.
Raise the version to v2.7.0 in the authority with an S1 item, re-pin, and re-run the spec gate.
Split into increments if useful; this run delivers every one of them.
Work on branch task/orchestrator-gui-v2.7.0 and leave the worktree committed.
REQ
)

RUN_ID=$(python -m orchestration create claude "$REQUEST" --phase dev --model haiku | tail -n 1)  # the claude agent (R-OG-32); drop --model for the CLI default
echo "$RUN_ID" > .acp-orchestrator/last-run-id
mkdir -p build/previews
tmux new-session -d -s acpgen270 \
  "python -u -m orchestration start $RUN_ID --acknowledge-uncertain 2>&1 | tee -a build/previews/run-$RUN_ID.log"
```

This checkout is separate from the v2.6.0 one, so both runs can exist; deliver v2.6.0 first.

## Launch v2.7.0 from the orchestrator GUI

Same request as the command-line block above, started from the "New run" window instead.

Before you start:

1. v2.6.0 is delivered (merged into `main`, tagged). The GUI features below (R-OG-20, R-OG-21)
   come from it.
2. The v2.7.0 specification is on `main`. A new request creates its task branch from the latest
   `origin/main` (R-OG-21.1) and never reuses an existing branch, so the spec commits of
   `task/orchestrator-gui-v2.7.0` must be merged there first:

   ```bash
   cd /mnt/c/DEV/AcpGenerator
   git switch main && git pull
   git merge --no-ff task/orchestrator-gui-v2.7.0   # only the spec, notes and changelog commits
   git push origin main
   ```

   Asking the operator before the push is the rule of `AGENTS.md`.
3. The working tree of the checkout is clean (R-OG-21.2) and no other run is `running` on it.

Start the page, from that checkout:

```bash
cd /mnt/c/DEV/AcpGenerator
source ~/.venvs/acpgen/bin/activate
tmux new-session -d -s acpweb "python -m orchestration web --port 8765"
```

Open `http://127.0.0.1:8765/`, then:

1. Click **New run**; the launch form opens in its own window.
2. Choose **Typed request** and paste the `REQUEST` text of the "Launch v2.7.0" block above (the
   lines between the quotes), with the sections 23 to 28 lines.
3. Set the phase to **dev**.
4. Optional: open the collapsed section to give a role its own agent and model, for example a
   larger model for the architect and a fast one for the developer.
5. Leave the branch field empty: the branch is derived from the request (`task/v2.7.0`). Type
   `task/orchestrator-gui-v2.7.1` or another free name to choose one.
6. Confirm. The window follows the run: steps, transcripts, plan.

Differences from the command line:

- The window's **Deliver at the end** box is checked by default (R-OG-29, from v2.7.0): the run
  merges into `main`, pushes and cuts the release when its last step has passed, like `start` from
  a terminal. Uncheck it to start with `--no-deliver`, then deliver from a terminal with
  `python -m orchestration resume "$RUN_ID"`. Before v2.7.0 is delivered the GUI launch always
  starts with `--no-deliver` (R-OG-11.3), so the first v2.7.0 run delivers from the terminal.
- The run id is shown in the window and written to `.acp-orchestrator/last-run-id`.
- Stop is the **Stop** button; it closes a run no worker holds (R-OG-16.5).
- The worker runs in the page's service: restart the service after a delivery
  (`tmux kill-session -t acpweb`, then the command above), because it reads the checkout as it is.

## Launch v2.7.1 (themes, the Ollama card, the usage gauges) from the orchestrator GUI

Prerequisites: the v2.7.1 specification is on `main` (`git push origin main`), no other run is
`running`, the checkout is clean, and the page's service was restarted after the v2.7.0 delivery.

In **New run**, fill the form:

- Branch: `task/v2.7.1` (leave it empty and the console derives the same name from the request).
- Phase: `dev`. Agent: `claude`, model of your choice (ask for `sonnet` explicitly: `haiku` is served as
  Sonnet 5.5 today, see `docs/claude-agent.md`).
- Typed request:

```
release v2.7.1
Implement spec/orchestrator_gui.md sections 34, 35 and 36 (R-OG-34.1 to R-OG-34.7, R-OG-35.1 to R-OG-35.5 and R-OG-36.1 to R-OG-36.7) and nothing else.
Build on the delivered v2.7.0 code: fix and extend it, do not rewrite it.
The ux_analyst and the ui_designer do the theme work: measure the ten themes first, repair every pair under WCAG 2.2 AA,
define each token once, add a favicon to every page, and propose the candidate themes (3 in dev, one drawn from the
project's context, each with its specimen at the five sizes and its favicon). The candidates are offered, not adopted.
Make the Ollama card read Ollama itself on loopback (version and models), enable Measure, Download and Uninstall while it
answers, and say not reported where nothing is measured.
Make the usage gauges of the Providers page read the wording the CLI prints for /usage (current session and current
week lines, reset times placed by their named zone), show the sign-in warning and the CLI version, and show the usage percentage beside each agent in the launch window.
Cover it offline with a stub Ollama, a synthetic usage report, the two plants of R-OG-34.7, the two of R-OG-35.5
and the two of R-OG-36.7.
Raise the version to v2.7.1 in the authority with an S1 item, re-pin, and re-run the spec gate.
Work on the task branch the console creates and leave the worktree committed.
```

Leave **Deliver at the end** checked to merge, push and cut the release when the last step passes.

## Launch the v2.7.2 completion (R-OG-37.3) from the orchestrator GUI

`v2.7.2` is already released (tag on `origin`). This run only writes what its task note leaves open,
and keeps the version.

Prerequisites: `main` is up to date, no other run is `running`, the checkout is clean.

In **New run**:

- Branch: `task/v2.7.2`. Phase: `dev`. Agent: `claude`.
- **Uncheck "Deliver at the end"**: the tag `v2.7.2` exists, so the delivery would merge and push
  `main`, then fail on the release.
- Typed request:

```
complete release v2.7.2
Implement what docs/tasks/usage-limit-stop.md lists as not done for spec/orchestrator_gui.md section 37, and nothing else.
Cover R-OG-37.1 through the retry loop with a stub step: the run ends at once with exit status 1, names the limit line and keeps its retry count, and a step failing with any other message still retries.
Cover R-OG-37.2 on a real branch: after a plan step returned a plan, a later step returning the limit notice leaves the plan file byte for byte and creates no commit.
Write the two plants of R-OG-37.3: one makes the console retry on a usage-limit notice, one lets the notice overwrite the plan, and each reddens a check.
Everything offline, with no agent. Change the console code only if one of these checks fails.
Do not raise the version, do not write under spec/, do not tag or cut a release.
Update docs/tasks/usage-limit-stop.md and CHANGELOG.md, work on the task branch and leave the worktree committed.
```

When the run completes, merge it yourself (no `resume`, it would try the release again):

```bash
git switch main && git pull
git merge --no-ff task/v2.7.2
git push origin main
```

## Launch a visual refresh (R-OG-38) from the orchestrator GUI

Prerequisites: the v2.7.2 completion above is merged into `main` (both runs touch the tests), no other
run is `running`, the checkout is clean, the page's service was restarted, `main` carries `R-OG-38`, `docs/design/brief.md` (the references R1 to R4 are chosen; save the four screenshots under
`docs/design/references/`, see its README), `tools/shoot.py` and `docs/design/journeys.json`.
Check the renderer once: `python tools/shoot.py --pages /launch --themes system --widths 1024`
(it uses the Chrome or Edge of the host; set `CHROME` to its path otherwise).

In **New run**: Branch `task/v2.8.0`, phase `dev`, agent `claude`, **Deliver at the end** checked. Do not leave the visual work to the smallest model: in the
collapsed role section give `ux_analyst`, `ui_designer` and `developer` the strongest model you have
(`sonnet` at least; the v2.7.1 implement step ran on `haiku`), and set the `implement` step's model the same.
Typed request:

```
release v2.8.0
Implement spec/orchestrator_gui.md section 38 (R-OG-38.1 to R-OG-38.6): a visual refresh of the Launch, Runs and Providers pages; and section 39 (R-OG-39.1 to R-OG-39.7): the usage of the Providers page; and section 40 (R-OG-40.1 and R-OG-40.2): the agent and model of every step; and section 41 (R-OG-41.1 to R-OG-41.4): the refresh of the pages; and section 42 (R-OG-42.1 to R-OG-42.4): a stricter test of UX and UI and at least three design rounds; and section 43 (R-OG-43.1 to R-OG-43.4, SQLite 3.54.0 or later included): measure again on CPython 3.14.8 or later and re-issue the ITSO verdict; and section 44 (R-OG-44.1): UTF-8 stays the standard; and section 45 (R-OG-45.1 to R-OG-45.4): a shorter test suite that passes whoever runs it; and section 46 (R-OG-46.1 to R-OG-46.4): no step waits without working; and nothing else.
For R-OG-39.4, measure the real usage output of each installed provider yourself; do not ask the operator for it.
Read docs/design/brief.md first; name the reference or the brief line each decision follows.
The ui_designer follows R1 (AgentOS, dark green) for the look; the ux_analyst studies R2 to R4 for how a run of agents is shown and read, and proposes the run page as a graph of its steps (one node per step with its agent, model and state, the selected node's details in a side panel).
The ux_analyst adds to docs/design/journeys.json the budget of each daily task of the brief (see which run needs me; launch a run; read why a step failed; check my allowance and my agents), with current measured and a target, and the ui_designer designs from that contract.
Define the tokens once, apply one visual language to the three pages (cards, status chips, one primary action per card, the Launch button visible without scrolling at 1024 px), keep the ten themes at WCAG 2.2 AA.
Propose the dark-green theme agentos, the brief's first candidate, in build/previews/themes/: offered, not adopted, the picker keeps its ten themes.
Every design is rendered with python tools/shoot.py at the five widths, the PNGs are opened and looked at by the signing role, and two render-critique-fix rounds are recorded in docs/design/visual-refresh.md.
Lower the launch task's controls_before towards its target without raising any other task; tests/test_web_journeys.py must stay green.
Cover it with the two plants of R-OG-38.6 and the two of R-OG-39.6 and the one of R-OG-40.2 and the one of R-OG-41.4. Raise the version to v2.8.0 in spec/orchestrator_gui.md and spec/orchestrator_gui.fr.md with the S1 item S1-61, re-pin, and re-run the spec gate.
Work on the task branch the console creates and leave the worktree committed.
```

## Launch v2.9.2 (from WSL)

Prerequisites: `main` up to date, checkout clean, no other run `running`.
A usage limit is waited out by the console itself; `stop "$RUN_ID"` ends the run at a step boundary.

```bash
cd /mnt/c/DEV/AcpGenerator
source ~/.venvs/acpgen/bin/activate
export PATH="$HOME/.local/bin:$PATH"
RUN_ID=$(python -m orchestration create claude "$(cat docs/design/v2.9.2-request.txt)" --phase dev --branch task/v2.9.2 --model sonnet | tail -1)
python -m orchestration start "$RUN_ID" --max-retries 50 2>&1 | tee build/launch/run-v2.9.2.log
```

After the delivery, restart the web console: `python -m orchestration web --port 8765`.

## Launch v2.9.6 (open points of v2.9.4 and v2.9.5) from the orchestrator GUI

Prerequisites: `main` is up to date (`v2.9.5`), the console was restarted after the delivery, no
other run is `running`, the checkout is clean. A run may stop on a usage limit and resume by
itself: let it loop.

In **New run**:

- Branch: `task/v2.9.6`. Phase: `dev`. Agent: `claude` (a local Ollama model cannot hold a plan
  step: see item 3 of the request). "Deliver at the end" stays checked.
- Typed request:

```
Release v2.9.6: finish what v2.9.4 and v2.9.5 left open. Work in phase dev. This request may loop across several usage-limit stops: resume after each one and carry on until every item below is done or proven impossible. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on.

Rules for the whole run
- Spec first: the spec_specialist writes the new clauses (R-OG-74 and following) in spec/orchestrator_gui.md AND spec/orchestrator_gui.fr.md, then the pin procedure of AGENTS.md (own commit, re-pin orchestration/pins.py, version row v2.9.6 first in both tables).
- This time RUN THE TESTS: the full suite, on Windows and from WSL. Report the real result of each run. Never claim a test passed that was not run.
- Anything visual or scripted (3D view, drop-downs, header, Ollama page) is verified in a real browser with tools/shoot.py and by reading the screenshots, not only by unit tests: the 3D toggle and the model fields both passed their unit tests and were broken in Chrome.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.6.md up to date.

1. Tests and independent review
- Find the cause of the 4 tests that fail on main without any change of this release and fix them (not the tests' expectations unless they are wrong): test_idle_watchdog (TurnTests x3, PlantTests x1) and test_web_v292 (test_a_number_the_text_carries_is_written_once: an sqlite file still open when the temp folder is removed on Windows). If a failure is only Windows-specific, say so and fix the cause or make the test portable.
- A tester and an ITSO, in separate sessions, review the delivered v2.9.4 and v2.9.5 and this release at the same synchronized commit: tester on the acceptance checks of R-OG-67 to R-OG-73, ITSO on the new surfaces (the ollama agent and its VIBE_HOME configuration, the model actions that now run on a thread, tools/ollama_container.sh, the loopback-only port). Re-issue the specification and ITSO verdicts at the new blobs of the pair. Record findings; fix the blocking ones.

2. Ctrl+C starts dozens of retries (defect to confirm, then fix)
- Seen once: attempts 380 to 428 of a run were 49 "implement" attempts ending "worker was interrupted" within about 25 seconds, with --max-retries 50 --acknowledge-uncertain. Reproduce it with a stub child (SIGINT / KeyboardInterrupt during a step) and find the cause.
- Fix: an interrupt requested by the operator stops the run at that step and is never retried automatically, whatever --max-retries or --acknowledge-uncertain say. A genuine crash keeps its retries. Add a spec clause and a test for both.

3. "Measure" says "agent runs" for a model that cannot hold a plan step
- Today Measure only checks that the model answers a request with a native tool call. qwen3.5:9b passes it, yet its plan steps fail 8 times in a row with "Vibe did not return a structured result": it calls tools, then ends the turn with an empty message.
- Extend Measure to a short second probe: after a tool result the model must end its turn with a final message carrying the OUTCOME line of the console (see backends.parse_outcome). Verdicts: tool calls and final line ("can hold a step"), tool calls only ("tools only: its steps are likely to fail"), neither ("Discussions only"). Show the verdict as such on the Ollama page and in the pickers, and keep the "cannot be selected for a run" rule coherent with R-OG-13.4 (amend it through the spec). Test with stubs for the three outcomes.

4. Bring what is missing from the old branches into main
- task/v2.7.1 (1 commit: notes), task/orchestrator-gui-v2.7.0 (1 commit: about 90 lines on the claude agent, its interface, models and requested versus served model) and task/v2.9.4-spec (13 commits: spec and notes history of v2.9.4). For each: git diff main...<branch>, decide what is still true and not already in main, port only that (docs/design, docs/, notes.md), and list what was left out and why in the task note. Do not merge the branches, do not delete them.

5. The 3D view of the map is not a real 3D graphic
- Today map_3d (orchestration/web/server.py) emits an SVG whose nodes and arcs are projected by a script: flat circles, no depth cue, no lighting. Make the 3D view of /map a convincing 3D graphic: perspective, depth-based size/opacity/fog, nodes drawn as shaded spheres, arcs with a visible third dimension, labels that stay readable, drag to turn, wheel to zoom, the existing controls and the playback of R-OG-69 kept, prefers-reduced-motion respected, usable on a phone, keyboard reachable. It must work offline and without a network request: no CDN, no remote asset. Vendoring a small library is allowed only if its licence is recorded and it is served from the console itself; plain canvas or SVG is preferred. Keep the 2D map and the list authoritative (R-OG-63.4). Check it in a real browser at 390, 1024 and 1440 px.

6. Explain much better why a step or a link was left out
- R-OG-70 gives one generic sentence for a declared link that was not used. The operator needs the real reason for each omission, on the 2D map, the 3D view and the run analysis section, from one function so they never differ (R-OG-70.4).
- Derive the reason from what the console already records, and say which: the step was never reached (the run stopped, failed or is still running at an earlier step); the run is in phase dev, which consults only the specialists the request touches and records the others as "no impact" in docs/tasks/run-<RUN_ID>-decisions.md or the plan (read those lines and quote the recorded reason); the role's step passed with no delegation reported; the agent of the run does not report delegations; the delegation was made but failed (name the outcome); the run predates the record. When nothing can be said, say exactly that.
- Show for every omitted step: the sentence, the evidence (step, attempt, file and line it comes from) and a link to it. Add the clauses, the tests with seeded runs of each case, and a screenshot of each on the run page.

7. The Test button, the model lists and the usage of each provider (Mistral first)
- Seen with Vibe 3.2.9: on the Providers page "Test" answers 0, and Launch offers only mistral-large-latest while the Vibe console lists 7 models. Cause: the console looks for the models of vibe in ~/.vibe/config.json (backends/bridge AGENT_MODEL_FILES) and in a listing command; neither exists any more. Vibe now keeps its catalogue in ~/.vibe/model_catalog_cache.json (id, label, aliases, capabilities, max_context_length, recommended). Read it (read-only, size-bounded, names checked against the same syntax as typed choices, R-OG-67.5) for the catalogue of the vibe agent, for the count of "Test", and for every model in "Details of the report".
- The default model of Mistral (mistral-large-latest) is no longer in that catalogue: take the entry marked recommended (today mistral-large-4-0) and fall back to the table of R-OG-67.1 only when no catalogue exists. A model in the catalogue is chosen by id; its aliases are not offered twice.
- Do the same for every provider: "Test" reads the models through the client's own source (list command, configuration or cache), stores them as that agent's catalogue exactly like "Refresh models", so Launch, the per-step pickers and Consult list them after one Test, and the count shown equals the length of the list. A provider whose source cannot be read says which source and why.
- Usage: Vibe now shows its plan and usage (plan name, "0% used", reset date, "Pay-as-you-go off", agent statistics). Show the plan name and the pay-as-you-go state on the card when vibe-app-server reports them, and make "Authentication api_key" and a subscription plan both visible when both are true, so the card never contradicts the client.
- Seeded fixtures for Vibe 3.2.2 and 3.2.9 outputs; offline tests; screenshot of the card and of Launch after a Test.

8. Update the clients when testing
- "Test" also updates the provider's client, because the clients change their output between versions (vibe went from 3.2.2 to 3.2.9 by itself and its CLI changed). Per provider, a fixed table of the client's own update command (claude update, the codex and agy equivalents, vibe's own update; find each in the installed client and record it in the spec; never a shell string, no network address written by the console, minimal environment, bounded time).
- The confirmation names the exact command for each client before anything runs. After the run show the version before and after, or the client's own message when it fails or has nothing to update. Then re-read the models and the usage with the new version.
- Never update silently, never from a page load, never while a run is running. A client with no update command says so. ITSO review of this surface (it runs installers on the operator's machine). Offline tests with stub clients: update done, nothing to update, failure, run in progress.

9. A model the catalogue does not know must never fail a run
- Seen: run b40d6a500f54 failed at its first step, 10 attempts in 1 second, with "The step's model claude-sonnet-5-5 cannot be selected by the claude agent on this machine": the stored catalogue of claude was 16 days old and did not list it.
- Before a run is created and before each step starts, when the step's model is not in the agent's stored catalogue, the console refreshes that catalogue itself (the same measurement as "Refresh models", bounded in time) and judges the model against the fresh list. Only a model still absent after the refresh fails, with a reason that names the catalogue, its date and its source.
- A refusal of the model is not retried: it ends the step at once, whatever --max-retries says (same rule as item 2). The Launch page also refreshes a catalogue older than a day when it is shown, and says so.
- Spec clause, test with a stub catalogue (stale then fresh; absent after refresh; refresh impossible), and a note in the task file.

Done means: all nine items delivered or explained, the full suite green on Windows and WSL (or each remaining failure named with its cause), screenshots of items 3, 5, 6 and 7 read and described in the task note, the version v2.9.6 integrated into main with --no-ff, and the release note written.
```

## Kill every web frontend

Stops every `python -m orchestration web` server, on any port. Runs (`start`) are not touched.

From WSL:

```bash
pkill -f 'orchestration( .*)? web( |$)'
```

From Windows PowerShell (Windows servers, then WSL servers):

```powershell
Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object CommandLine -match 'orchestration( .*)? web( |$)' | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
wsl.exe -e bash -c "pkill -f 'orchestration( .*)? web( |`$)'"
```

Check that none is left (WSL): `pgrep -af 'orchestration( .*)? web( |$)'`

## Launch v2.9.3 (from WSL)

Prerequisites: checkout clean, no other run `running`. The spec is merged into `main` and pinned.

### 1. Update and launch

```bash
cd /mnt/c/DEV/AcpGenerator
git pull --ff-only
git status --short          # must print nothing
source ~/.venvs/acpgen/bin/activate
export PATH="$HOME/.local/bin:$PATH"
RUN_ID=$(python -m orchestration create claude "$(cat docs/design/v2.9.3-request.txt)" --phase dev --branch task/v2.9.3 --model sonnet | tail -1)
echo "$RUN_ID"
mkdir -p build/launch
python -m orchestration start "$RUN_ID" --max-retries 50 2>&1 | tee build/launch/run-v2.9.3.log
```

A usage limit is waited out by the console itself. The run delivers to `main` at the end.

### 2. Follow (other terminal)

```bash
cd /mnt/c/DEV/AcpGenerator
source ~/.venvs/acpgen/bin/activate
RUN_ID=<the id printed at launch>
python -m orchestration status "$RUN_ID"
python -m orchestration questions "$RUN_ID"
tail -f build/launch/run-v2.9.3.log
```

### 3. Stop, resume, retry

```bash
python -m orchestration stop "$RUN_ID"      # stop at the next step boundary
python -m orchestration resume "$RUN_ID"    # continue a stopped run
python -m orchestration start "$RUN_ID"     # restart after a failure
```

### 4. Web console

```bash
python -m orchestration web --port 8765
```

The page files are read at start: restart it after a delivery, then `Ctrl+F5`.
To kill every web server, see "Kill every web frontend".

## Launch v2.9.7 (what the v2.9.6 run showed) from the orchestrator GUI

Branch `task/v2.9.7`, phase dev, agent claude, model `sonnet` (the catalogue now refreshes itself), Deliver at the end checked. Paste the block below as the typed request.

```text
Release v2.9.7: fix what the v2.9.6 run showed. Work in phase dev. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on. Resume after each usage-limit stop.

Rules for the whole run
- Spec first (R-OG-81 and following, EN and FR, own pin commit, version row v2.9.7 first), as in AGENTS.md.
- RUN THE TESTS (full suite, Windows and WSL) and report the real result; never claim a test passed that was not run. Anything visual is checked in a real browser with tools/shoot.py and by reading the screenshots.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.7.md up to date.

1. Implementation never ran in parallel
- Seen in run 86e31290bc59: the plan said "One developer writes at a time" and contained no acp-tasks block, so the console ran implement as one claude attempt (26 min, developers called one after another). The console only parallelises a plan that declares its tasks in an acp-tasks block with the files each task owns (parallel.parse_tasks).
- The plan step and the plan-review step must say, for the increments of a plan: which ones own disjoint files and can run at once (declared in an acp-tasks block with id, depends_on, files), and which ones share a file and must be serial, naming the shared file. Update the plan prompt, agents/team_lead.md and agents/developer.md, and make plan-review reject a plan with several increments that declares neither a block nor the shared file that forces serial work.
- The run page says why implement was serial or parallel: "serial: the plan declares no tasks", "serial: tasks T2 and T3 both own <file>", or "N tasks, at most M at once". Spec clause, tests with plans of each kind, a screenshot of each.
- Measure and record, in the task note, how long a run of this size takes serial and parallel on a stub, so the gain is known.

2. "unidentified" delegations
- The analysis table shows 20 delegations with the role "unidentified". The transcripts show why: the team lead calls generic helpers (subagent_type general-purpose, Explore or claude) that name no role file, so delegations.identify finds no role.
- Show such a delegation as "helper (<subagent_type>)" instead of "unidentified", keep the subagent type in the record (the type only, nothing of the prompt), and say on the page what a helper is: a generic agent doing exploration or work for the team lead, not one of the twelve roles. Runs recorded before this release read "helper, type not recorded".
- Where the prompt names a role file (agents/<id>.md) or the description a role, keep attributing it to that role. The flow table and the omission reasons (R-OG-77) must not count a helper as the delegation of any role. Test with the three subagent types and an old record; screenshot of the table.

3. Delivery failed after "Run completed"
- At the end of run 86e31290bc59 the console printed "git push origin task/... failed: Access to the path 'C:\Windows\system-commandline-sentinel-files' is denied. could not read Username for 'https://github.com'". The run was marked completed, nothing was merged, and the operator had to merge by hand.
- Find why the git child of delivery has no credentials (its environment, its working directory, the credential helper) and fix it without passing any secret, token or password through the console and without a shell string. A delivery that fails must leave the run marked "delivery failed", say so in the run list and on the run page, and print the exact command to retry (python -m orchestration deliver --release) and which commit is waiting. Spec clause, test with a stub git that refuses the push, ITSO review of the environment the git child gets.

4. A better 3D view
- The v2.9.6 view is still not convincing. Rework it until it reads as a real 3D scene: real lighting on the spheres (diffuse and specular, one light that does not turn with the scene), soft shadows on the floor, arcs drawn as tubes with shading and a clear start and end, depth fog, atmospheric colour by phase, axes gizmo with the labels phase, role, model, smooth inertial rotation with damping, double-click to focus a node and fly the camera to it, camera presets (front, top, side, reset), labels that never overlap (leader lines), highlight of the node and its arcs on hover or focus, a clear difference between used, omitted and failed.
- Use plain WebGL2 written in the console's own script, with the SVG view kept as the fallback when WebGL is missing, and the 2D map and the list authoritative (R-OG-63.4). No library, no remote asset, CSP unchanged, works offline, prefers-reduced-motion respected, usable on a phone with touch (one finger turns, two fingers zoom), reachable by keyboard.
- Check it in a real browser at 390, 1024 and 1440 px, light and dark, read every screenshot and describe it in the task note; try real drag, wheel and touch through CDP and mark what was not tested.

Done means: all items delivered or explained, the full suite green on Windows and WSL (or each failure named with its cause), the screenshots of items 1, 2 and 4 read and described in the task note, v2.9.7 integrated into main with --no-ff, and the release note written. If delivery fails again, say so plainly and print the command to run.
```

## Launch v2.9.8 (what the v2.9.7 run still got wrong) from the orchestrator GUI

Branch `task/v2.9.8`, phase dev, agent claude, model `sonnet`, Deliver at the end checked. Paste the block below as the typed request.

```text
Release v2.9.8: fix what the v2.9.7 run still got wrong. Work in phase dev. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on. Resume after each usage-limit stop.

Rules for the whole run
- Spec first (R-OG-85 and following, EN and FR, own pin commit, version row v2.9.8 first), as in AGENTS.md.
- The spec_specialist writes, in the same landing and in EN and FR, one normative clause (RFC 2119 keyword, stable id, *Check:*) for EVERY item below, items 5, 6 and 7 included: R-OG-xx.1 "a task never owns a file the console does not merge, and the plan gate refuses it by name before approval" (item 6), R-OG-xx.2 "the agent and model of a step that has not run can be changed by an audited, confirmed command and page action, never by editing the store" (item 7), and R-OG-xx.3 "usage is never shown empty: it is a value or a reason" (item 5). The spec is amended through the GUI run itself, with the blob-pin procedure, never by hand.
- RUN THE TESTS (full suite, Windows and WSL) at the final commit and report the real result with host, interpreter and SHA; never claim a test passed that was not run, and never cite a run made on an earlier tree. Anything visual is checked in a real browser with tools/shoot.py and by reading the screenshots.
- Do not make any declared task write orchestration/pins.py (or any other file the console never merges from a task, see implementation.py): the re-pin is its own commit after the spec landing. The v2.9.8 run failed 17 times on exactly this: its S0-spec task owned pins.py and the console refused the merge.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.8.md up to date.

1. Delivery failed again (cause measured, fix it for real)
- v2.9.7 added git_environment() to orchestration/delivery.py, but the delivery still fails on Windows: "fatal: Access to the path 'C:\Windows\system-commandline-sentinel-files' is denied. fatal: could not read Username for 'https://github.com'". Reproduced with git_environment() as it stands: `git push --dry-run origin main` fails; the same push succeeds once USERPROFILE (or TEMP and TMP) is added to the child environment. The allowlist (bridge.LAUNCH_ENV_KEYS = HOME, LANG, PATH, PYTHONPATH, SYSTEMROOT) gives Git Credential Manager no profile and no temporary folder, so it falls back to C:\Windows.
- Give the git child of delivery the non-secret variables Windows git needs (USERPROFILE, TEMP, TMP, and what else the measurement shows is needed: test LOCALAPPDATA, APPDATA, ProgramData one by one), only on Windows, derived from the process environment, never a token, never GIT_ASKPASS, never a shell string. Keep the allowlist closed and say in the spec which variables and why. A test must fail on the v2.9.7 code: build the child environment, run a real `git push --dry-run` against a local bare repository and a real `git ls-remote` of origin when the network is on (skipped, and said so, when it is off), and assert the sentinel message never appears.
- A run that completes but whose delivery fails must NOT read "completed": it reads "completed, delivery failed" in the list and on the run page, with the failing git message (masked), the commit waiting and the exact command to retry. Run the delivery of this very release through the console and say in the task note whether it worked; if it did not, print the reason and the command.

2. 3D view: Play must show the whole flow, serial and parallel
- Today, in the 3D view, Play only ever shows the phase being studied. It must replay the run: phases in order, each step lit while it runs, steps that ran in parallel lit together (use the recorded start and end times of the attempts and of the delegations), serial ones one after the other, with a time bar, the elapsed time, a speed control (x1, x4, x16), pause, step forward and back, and the phase name and the roles active at that moment. The 2D map and the list keep the same playback and stay authoritative (R-OG-63.4, R-OG-69).
- Improve the design again: readable at a glance, a clear difference between serial and parallel work (parallel branches drawn side by side with a join point), colour by status (running, passed, failed, omitted, uncertain) that never relies on colour alone, labels for the phases and roles always visible, a legend, a calmer background, consistent with the light and dark themes and the other pages. Keep the buttons (zoom, views, reset, earlier/later phase, play). WebGL2 with the SVG fallback stays; offline, no library, CSP unchanged, reduced motion respected, usable on a phone, keyboard reachable.
- Seed runs for a serial case, a parallel case and a failed case; a test per case on the served data; screenshots at 390, 1024 and 1440 px, light and dark, read and described in the task note; real drag, wheel, touch and Play through CDP, and say what was not tested.

3. The detail of a step must paginate its transcripts
- The page of one step of a run prints every attempt's transcript at once, which is far too long. Show the latest attempt first and a short list of the other attempts (number, status, start, duration); load one attempt at a time, and within an attempt show the messages by pages (for example 50 per page, with Previous, Next, a page number and "n messages") and a "show all" that asks first when the attempt is large. The server cuts the pages; the browser never receives a whole big transcript. Keep the deep links to an attempt and to a message, the masking of secrets, the escaping, and the layout on a phone.
- Spec clause, tests with a seeded transcript of 5, 50, 51 and 5000 messages (page counts, first and last message of each page, no message lost or repeated), a measurement of the size of the reply before and after, a screenshot of each state.

4. Use the orchestrator on another git repository, and prove it
- I want to run the console on a different git project and have it work end to end. Verify it for real, then fix what breaks: create a throwaway git repository with a local bare repository as its origin (synthetic files only), add it with `python -m orchestration projects add`, launch a run on it from the web page (Project selector) and from the command line (--project) with a stub agent, and go through plan, review, approval, implement, review, validate and delivery up to the merge on that project's default branch and its push to the local bare origin.
- Check on that run, and record the result of each line in the task note: the task branch is created in the target project and never in the console's checkout; the plans, decisions, requests and transcripts go where the spec says and none leaks into the target's history unless it is meant to; a project without AGENTS.md or agents/ still gets the role profiles of the console (the earlier run on /mnt/c/DEV/gameapp had none and its plan failed); the default branch is resolved there (main or master); a dirty tree, a missing origin, a detached HEAD and a project outside the allow-list are refused with a clear reason that changes nothing; two projects can have runs at once; the run list and the pages say which project each run belongs to; Windows paths and WSL paths (/mnt/c/...) both work.
- Write docs/using-another-project.md (English): how to add a project, what the console creates in it, what it never touches, how to launch, deliver and clean up, and the known limits. Tests for each check above with synthetic repositories; any check that cannot be run here is named "not run" with the reason.

5. Usage shown empty on the Providers and Launch pages
- Both pages show "usage not reported" (or an empty usage) for some agents (seen: vibe and ollama) even when the client does report one. Find, for each agent, where its usage is read and why it comes back empty, fix it, and where the client truly reports none say so with the reason ("this client reports no usage") instead of leaving it empty. Same sentence on both pages, from one function. Spec clause (see the rules). Test with fixtures of each client's usage output (reported, not reported, unreadable); screenshot of both pages.

6. A plan must not give a task a file the console never merges
- Plan-review (and the plan gate in code) must refuse an acp-tasks block whose task owns orchestration/pins.py or any other path implementation.py denies, naming the task and the file, before approval, so the run cannot burn its retries on it. Spec clause (see the rules) and a test with a plan that declares such a file.

7. A step whose agent or model cannot be changed after creation
- The agent and model of a step are fixed when the run is created (R-OG-20.3), so a run started with an unusable model (seen: mistral-5-0-nano, "Vibe did not return a structured result" on every attempt) can only be changed by editing the store. Give the operator a supported way: "python -m orchestration retry <run> <step> --agent A --model M" (and the same on the run page, with the confirmation naming the pair), allowed only for a step that is failed, stopped or pending and never while it runs, recorded in the audit table with the old and new pair. Spec clause, tests, screenshot.

Done means: all items delivered or explained, the full suite green on Windows and WSL at the final SHA (or each failure named with its cause), screenshots of items 2, 3, 5 and 7 read and described in the task note, the proof of item 4 recorded, v2.9.8 integrated into main with --no-ff by the console (or, if delivery fails again, the exact command printed), and the release note written.
```

## Launch v2.9.X (lessons learned from the v2.9.6 to v2.9.8 runs) from the orchestrator GUI

Launch only after the v2.9.8 run is delivered. Branch `task/v2.9.X` (X is the patch number that follows the first row of the version table of spec/orchestrator_gui.md on the day of the launch; replace it in the branch field), phase dev, agent claude, model `sonnet`, Deliver at the end checked. Paste the block below as the typed request.

```text
Release v2.9.X: lessons learned from the v2.9.6 to v2.9.8 runs, written into the specification and fixed through this run. Work in phase dev. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on. Resume after each usage-limit stop.

Rules for the whole run
- Spec first: the spec_specialist writes one normative clause (RFC 2119 keyword, stable id, *Check:*) per lesson below, EN and FR, in one landing, with the blob-pin procedure of AGENTS.md (own pin commit, version row v2.9.X first). The spec is amended through this GUI run, never by hand. Add a section "Lessons learned" to docs/team-workflow.md that lists each lesson, its evidence (run id, attempt, message) and the clause that now covers it.
- The release number is v2.9.X, where X is the patch number that follows the first row of the version table of spec/orchestrator_gui.md at the start of the run (read it, do not guess it, and write the real number everywhere: version rows in both spec files, release note, CHANGELOG, task notes, pins).
- No declared task writes orchestration/pins.py or any file the console never merges.
- RUN THE TESTS (full suite, Windows and WSL) at the final commit and report the real result with host, interpreter and SHA; never claim a test passed that was not run, never cite a run made on an earlier tree. Anything visual is checked in a real browser with tools/shoot.py and by reading the screenshots.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.X.md up to date.

Lessons learned (each one: clause, fix, test, evidence in the task note)

L1. A run is started, followed and recovered from the GUI, not from a terminal
- Seen: a run started by a command line from an agent session died 42 s later when that session closed ("The Claude Code closed before a final result"), the step stayed "uncertain", the page said only "needs inspection", and the operator could not tell the run was alone. Another run was seen by the command line but not by the GUI for a while.
- The GUI must show for every run whether a worker is alive (process id, host, last heartbeat) and say "no worker is running this run since <time>" when it is not; "needs inspection" must always carry its reason and the one action to take (Resume, Retry with acknowledgement). The GUI launch and Resume start the worker detached from the page and from any terminal, on the host that owns the run. A worker started from a terminal is shown as such ("started from a terminal; it stops when the terminal closes").
- Test with a stub worker that exits, a stale heartbeat, and a worker started from a terminal; screenshots of each state.

L2. A run belongs to one host
- Seen: a run created under WSL could not be continued from Windows: its worktrees are /mnt/c/... paths, and git said "the task worktree could not be created".
- Record the host (Windows or WSL distribution) and the interpreter that created each run and its worktrees. Starting, resuming or retrying it from another host is refused before any step, with the reason and the host to use. The run page says which host owns it.
- Test with a stub store recording each host; screenshot.

L3. Never retry the same failure blindly
- Seen: 17 attempts in a row failed with the identical result ("Vibe did not return a structured result") and 10 attempts failed in one second on a refused model.
- After 3 consecutive failures with the same result text on the same step, auto-retry stops and the step reads "stopped after 3 identical failures", quoting the result, with the likely causes and the fix (change the model of the step, see L4). A refusal that cannot change between attempts (model refused, file the console never merges, host mismatch) is never retried at all. --max-retries keeps its meaning as the upper bound.
- Test with stubs: identical failures, different failures, a refusal.

L4. The agent and model of a step can be changed before it runs
- The choice is fixed when the run is created, so a run started with an unusable model could only be changed by editing the store. Provide "python -m orchestration retry <run> <step> --agent A --model M" and the same action on the run page (confirmation naming the old and new pair), for a step that is failed, stopped, uncertain or pending, never while it runs, recorded in the audit table. If v2.9.8 already delivered it, verify it end to end and close any gap.
- Test with stubs; screenshot of the confirmation.

L5. A plan is checked before it is approved
- Seen: a plan gave a task a file the console never merges, and the run burnt its retries on it.
- If v2.9.8 delivered the plan gate, verify it with three seeded plans (forbidden file, two tasks sharing a file without a dependency, a task with no files) and extend it to those cases, each refusal naming the task and the file. Plan-review reads the same function.
- Test and screenshot of the refusal on the run page.

L6. Models and clients move under the console
- Seen: a stale model catalogue refused a new model; Vibe changed its CLI between versions; a weak local model passed "Measure" yet could not end a step.
- Verify items 7, 8 and 9 of v2.9.6 on the real clients installed on this machine, read-only where a real update would run, and list in the task note, per client, what was checked and what was not. Fix what is broken. Every provider card shows "last checked <time>, client version <v>".

L7. A delivery either happens or says exactly why not
- Verify that the delivery environment fix of v2.9.8 works through the console: deliver this very release and record whether the push, the merge --no-ff, the version branch and the tag were done. A failed delivery reads "completed, delivery failed" with the masked git message and the retry command; show it in the list and on the run page.

L8. A prompt is not lost on the way
- Seen: a typed request of about 9 KB was refused by two size limits that disagreed with the documented 64 KiB; a relaunch reused an older request text.
- The Launch page shows, before confirming, the size of the request and a short fingerprint, and the run page shows the fingerprint of the request it runs, so the operator can tell that two runs share a text. A request refused for size says which limit and its value. Test with a request of 8 KB, 60 KB and 64 KB plus one byte; screenshot.

L9. A run diagnosis in the GUI as precise as an operator's own investigation
- Seen: to answer "what is happening with this step?" a person had to read the store, the worker log, the process list, the git log of the task branch, the transcript of each task and the plan. The run page said only "running, 7 (619), not finished" or "needs inspection". The GUI must give that analysis itself, on the run page and on the step page, in a section "What is happening" built by one function from what the console records.
- For a running step: the worker (process id, host, started, last heartbeat, "alive" or "gone"), the agent session, the time since the last activity and what it was (writing, running a tool, thinking), the attempts of the step with their outcome ("7 attempts: 6 failed on T0-spec, 1 running since 01:23"), the meaning of every column that reads "not finished" or "not recorded", the commits made on the task branch since the step began (subject lines, newest first, from git, read-only), the files modified and not yet committed, and the next step with what it waits for.
- For a failed or uncertain step: the cause chain with its evidence, each link quoting the record it comes from: what failed, which task, the result text, whether the task's own transcript shows the work was done and only the structured result is missing (the case seen: the work and its commit were there, the OUTCOME line was not), whether the failure repeats identically (see L3), and the one action that follows (Resume, Retry, change the model with L4, fix the plan). When the cause is not established, say exactly that and what was ruled out.
- For a plan with declared tasks: why tasks run serial or parallel, which task blocks which, and any task that can never merge (L5).
- Everything is read-only, masked and size-bounded, with no new write path; it refreshes with the page. Spec clause, tests with seeded runs (running, failed with work done, failed with no work, worker gone, uncertain), one screenshot of each state, and a section in docs/using-the-console.md or the nearest existing guide.

Done means: each lesson delivered or explained with its clause, the section in docs/team-workflow.md written, the full suite green on Windows and WSL at the final SHA (or each failure named with its cause), screenshots of L1, L2, L3, L4, L8 and L9 read and described in the task note, v2.9.X integrated into main with --no-ff by the console (or, if delivery fails again, the exact command printed), and the release note written.
```

## Launch v2.9.10 (L10 to L13: block format, usage everywhere, delivery by hand, read-only reports) from the orchestrator GUI

Branch `task/v2.9.10`, phase dev, agent claude, model `sonnet`, Deliver at the end checked. Paste the block below as the typed request.

```text
Release v2.9.10: close what the v2.9.9 delivery and the montage_beat run showed. Work in phase dev. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on. Resume after each usage-limit stop.

Rules for the whole run
- Spec first: the spec_specialist writes one normative clause (RFC 2119 keyword, stable id, *Check:*) per item below, EN and FR, in one landing, folding in L10 to L13 of spec/orchestrator_lessons.md (and its .fr.md mirror), with the blob-pin procedure of AGENTS.md (own pin commit, version row v2.9.10 first in both files). The spec is amended through this GUI run, never by hand.
- No declared task writes orchestration/pins.py or any other path the console never merges from a task. Code under orchestration/ is therefore written on the task branch by the implement turn, not by declared tasks (see D-8 of run 6b88cd91ef8c); say so in the plan.
- RUN THE TESTS (full suite, Windows and WSL) at the final commit and report the real result with host, interpreter and SHA; never claim a test passed that was not run, never cite a run made on an earlier tree. Anything visual is checked in a real browser with tools/shoot.py and by reading the screenshots.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.10.md up to date.

1. The acp-tasks block: say exactly what it is, once, everywhere (L12)
- Seen: run e3e23116f488 (montage_beat) failed plan-review 24 times with "the acp-tasks block must be a non-empty JSON list": two models (mistral-large-4-0 and sonnet) wrote {"tasks": [...]} and were never told why it was refused. Cause: the instructions that models read (backends.py around lines 481 and 504, agents/developer.md, agents/team_lead.md) say "a fenced acp-tasks JSON block, one entry per task" and give no literal example; the only example sits in the docstring of parallel.py, which no model sees. d5b89c8 made parse_tasks accept the {"tasks": [...]} wrapper and name both shapes in its refusal; the spec still says "list".
- Put ONE literal example of the block (fence, a bare JSON list of two tasks, with id, depends_on, files) in every place a model is told to write it: the plan and plan-review prompts, agents/developer.md, agents/team_lead.md, and a single constant shared by all of them so they cannot drift. Amend the spec clause to say what the parser accepts (a bare list, or {"tasks": [...]} with no other key) and show the example. A test fails if any of those places lacks the example or if the example does not parse.
- The plan-review prompt must tell the reviewer to read the parser's verdict, not to claim it ("validated programmatically" was written without running anything): the console runs parse_tasks and validate_plan_coverage on the plan before the review's result is accepted, and puts the exact refusal in front of the model on the retry. Stop auto-retry after 3 identical failures of a step (L3), "stopped after 3 identical failures", quoting the result. Test with a stub model that keeps writing the wrong shape: one refusal text, then stop at 3, never 24.

2. Usage of every provider, correct everywhere, once and for all (L13)
- Seen repeatedly: "vibe usage not reported", "ollama usage not reported", an empty or contradictory usage on Providers and Launch, codex "100% used" with a reset date that no one could check, and the Vibe card contradicting the client (plan and pay-as-you-go not shown). v2.9.8 added one function and still did not close it. This time prove it on the real clients.
- Inventory every place usage is shown or read and make each call the ONE function (views_json.usage_state or its successor): the Providers page (card and "Details of the report"), the Launch page ("Usage of the agents"), the header, the Runs list, the run page, the Ollama page, the Map, Consult, the JSON routes and the CLI (python -m orchestration agents list or a new "usage" command). A static test lists these places by scanning the code and fails when one formats a usage itself.
- For each of claude, codex, agy, vibe, ollama (and the cards of openrouter, qwen, kimi): read the client's own source on this machine (command, app-server, cache or file), record which source and which client version, and write the real output (masked, no identifier) as a fixture under tests/fixtures/usage/<client>-<version>.txt. Windows and WSL both. Every reading returns one of: a value (used percent, window, reset date, plan name, pay-as-you-go state), or a reason in one sentence ("this client reports no usage", "not installed", "not signed in", "the source could not be read: <which, why>", "older than <time>"). Never an empty line, never "not reported" alone.
- Show the age of every reading and refresh it on Test and on "Read usage"; a reading older than a day says so. A value that exhausts a window ("100% used") shows the reset date in the operator's time zone and what the console does about it (the usage-limit stop of R-OG-37/38).
- Vibe: plan name and pay-as-you-go state beside "Authentication api_key" when both are true. Ollama: the local models, the container state and the context actually served, not a percent.
- Tests: fixtures of each client in each state (reported, none, signed out, unreadable, stale), one served-page test per place above asserting no empty usage anywhere, and screenshots of Providers, Launch, the header and the run page read and described in the task note. Where a client cannot be run here, say "not run" with the reason; never invent a figure.

3. L10: a delivery done outside the console is recorded
- A delivery completed by `deliver` or any other path clears "completed, delivery failed"; a run in that state whose waiting commit is already merged reads "completed, delivered by hand" with the merge commit. Seen on run 1027f6f3c9ed (v2.9.9): it was merged and tagged by hand and still read "delivery failed". Tests with seeded runs, screenshots of the list and of the run page.

4. L11: a read-only step never leaves the delivery blocked
- The console commits the review and validate report files (docs/plans/run-<id>-review.md, -validate.md) on the task branch after the step passes, because those steps run read-only with git denied; seen on run 1027f6f3c9ed where the delivery was refused for those two untracked files. An unclean tree at delivery lists the files, the step that wrote each and the one command that commits them. Test with a stub review step that writes its report and cannot commit: the tree is clean and the delivery succeeds.

5. A step that is uncertain can change its model
- Seen: to move run e3e23116f488 from mistral to sonnet the operator had to mark the whole run failed first, because retry --agent --model refuses an uncertain step. Allow an uncertain step to change its agent and model through the same audited, confirmed command and page action, provided the operator acknowledges partial effects (--acknowledge-uncertain). Test and screenshot of the confirmation.

Done means: all items delivered or explained, each with its clause; the full suite green on Windows and WSL at the final SHA (or each failure named with its cause); the screenshots of items 2, 3 and 5 read and described in the task note; the real usage fixtures of item 2 committed and described; v2.9.10 integrated into main with --no-ff by the console (or, if delivery fails again, the exact command printed); and the release note written.
```

Addendum (fixed directly on main before the v2.9.10 run): lesson L14 of spec/orchestrator_lessons.md (OUTCOME format stated in every prompt, a missing structured result with work present is not a lost task, real agent in the task table). The v2.9.10 run SHALL fold R-OG-L14 into spec/orchestrator_gui.md (+ .fr.md) under the blob-pin procedure and add the scan of R-OG-L14.1.
