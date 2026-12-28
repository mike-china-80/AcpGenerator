# Using the console on another git project

The console can run its whole flow (plan, plan review, approval, implement, review, validate,
delivery) on a git repository other than its own. This note says how to add one, what the console
creates in it, what it never touches, how to launch, deliver and clean up, and the known limits
(`R-OG-24`, `R-OG-88`). The example paths are synthetic.

## Add a project

The console keeps an allow-list in its own `.acp-orchestrator/projects.json`. A project must be on it.

```text
python -m orchestration projects add /work/greeter
python -m orchestration projects list
python -m orchestration projects remove /work/greeter
```

The page does the same from the Launch page, "Add a target git project": **List this path** echoes the
resolved path, **Add this project** adds it once you confirm the echo.

A path is accepted only when it is:

- a local path (no URL, no `..`, no symbolic link that leaves its own location);
- the top of a git repository, checked out on a **branch** (a detached HEAD is refused);
- clean (no uncommitted change) and carrying an `origin` that answers.

Each refusal is one line naming the folder, and it creates no run, no branch and no store entry. A
`VERSION` file at the project's root (`v1.2.3` or `1.2.3`) names the release the delivery tags.

Paths may be Windows paths (`C:\work\greeter`) on a Windows console or WSL paths (`/mnt/c/work/greeter`)
on a WSL console. The console never converts one form into the other: add the project with the form
of the host the console runs on.

## Launch

From the command line, `--project` takes a listed path:

```text
python -m orchestration create vibe --project /work/greeter --agent vibe "Add a greeting file"
python -m orchestration start <run id>
```

From the page, the Launch page's **Project** selector (inside "Advanced") lists the allow-list; the
run starts as `start <spec file> --project <path>`. The run list and the run page name the project of
each run by its folder name (`project greeter`); a run on the console's own checkout reads
"the console's own checkout". Two projects can have runs at the same time: each run has its own task
branch in its own project and its own store entry.

## What the console creates in the project

Only the project's own work, and only through git:

- the task branch `task/<slug>`, created from the project's latest `origin/<default branch>`;
- the commits of the developers' changes, and the commits of the run's notes: `docs/plans/run-<id>-plan.md`,
  `docs/tasks/run-<id>-decisions.md`, and the task and release notes under `docs/tasks/` and `docs/releases/`;
- at delivery: a `--no-ff` merge commit on the default branch (`main` or `master`, resolved from the
  project's own `origin`), its push, and the release branch and annotated tag `vX.Y.Z` from `VERSION`.

## What it never touches

- Its own state: the store, the transcripts, the worktrees and the requests live in the console's
  `.acp-orchestrator/` (worktrees under `projects/<key>/`), never in the project.
- Nothing of the console is written into the project: not `AGENTS.md`, `CLAUDE.md`, `agents/`, `.claude/`,
  `.acp-orchestrator/`, `orchestration/`, CI workflow files or launch scripts. A merge or a commit whose
  diff names one of them is refused and the task fails (`R-OG-24.8`).
- The console's own checkout: no branch, commit or file is created in it by a run on a project.
- A project without `AGENTS.md` or `agents/` is still served: the step prompt names the exact path of the
  console's `AGENTS.md` and of each role profile (`R-OG-88.2`). A project's own copy, when it has one,
  wins for that file, and the console only reads it.

## Deliver

Delivery runs at the end of the run (unless "Deliver at the end" is unchecked or `--no-deliver` is given). It
fetches `origin`, merges the task branch into the default branch with `--no-ff`, pushes, verifies the pushed
commit and tags the release. When a delivery fails, the run reads `completed, delivery failed`, the page and the
list show the masked git message and the commit waiting, and the command to retry is
`python -m orchestration deliver --release` from the project.

## Clean up

- `python -m orchestration projects remove <path>` takes the project off the allow-list and touches nothing in it.
- A delivered task branch stays (merged branches are ancestors of the default branch); delete it yourself in the
  project if you want it gone: `git branch -d task/<slug>` and `git push origin --delete task/<slug>`.
- `python -m orchestration drop <run id> --transcripts` removes the run's store entry and its transcripts.
- The release branch and tag the delivery created are the project's own; remove them with git if unwanted.

## Known limits

- The agents read the console's profiles at absolute paths outside their working directory; an agent client
  that sandboxes reads to the working directory cannot open them.
- Windows and WSL paths are not translated into each other (see "Add a project").
- A project needs a `VERSION` file for the delivery to tag a release; without it the delivery stops before the merge.
- The stub-agent proof of this flow runs on a POSIX host (a `vibe-acp` shim); on Windows the path, refusal and
  label checks run and the end-to-end check is "not run" there.
