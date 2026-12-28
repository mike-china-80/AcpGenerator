# AcpGenerator documentation

Entry point of the project documentation. Start with [README.md](../README.md)
for the project overview and install, and with [AGENTS.md](../AGENTS.md) for the
rules that AI agents follow in this repository.

| Page | What it covers |
| --- | --- |
| [README.md](../README.md) | Project overview, virtual environment, `acpgen` commands, team workflow quick start, workflow console quick reference. |
| [AGENTS.md](../AGENTS.md) | Agent instructions: autonomy, team workflow policy, language, verification, out-of-scope decisions, task branches and releases, commit and push. |
| [spec/acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec) | **The release authority**: Part A (control plane, `orchestration/`), Part B (the `acpgen` console application: CDC_view metadata to Raw Data Vault 2.1 model, generation, ODT deployment) and the `Version` row every reader resolves. |
| [Team workflow per client](team-workflow.md) | How to use the team workflow from each AI client: Codex, Claude Code, Mistral Vibe, Google Antigravity, generic subagents; role gatekeeping model; model selection per client. |
| [Git and ACP best practices](git-acp-practices.md) | Git branch/push/merge rules (task branches cut from the default branch, `--no-ff` merge commits into it, persisted `vX.Y.Z` version branches on the remote) and ACP run practices (allowlist, resume, heartbeat, cancellation, capture). |
| [The `claude` agent](claude-agent.md) | How the console drives the Claude Code CLI: command, permissions, environment, models and the model served. |
| [Orchestration console](orchestration.md) | How to drive the team workflow with the `python -m orchestration` commands and ACP manifests. |
| [Dependency-advisory consultation](dependency-advisories.md) | The committed consultation of the pinned dependency closure against the six sources `agents/itso.md` §1 makes mandatory — NVD/CVE, GitHub Advisory Database, OSV, CISA KEV, the vendor channels and EPSS: feed, UTC timestamp and one discriminating control row per source, and the one advisory in scope. Evidence for `IT-11`; no security verdict. |
| [Dependency lock](tasks/dependency-lock.md) | `requirements.txt` as the input, the hash-pinned `requirements.lock` (console and test closure) and `requirements-db.lock` (the `db` extra), the install proof under `--require-hashes`, and the decisions behind them. |
| [Using another project](using-another-project.md) | Add a git project, launch a run on it, what the console creates there and never touches, delivery, clean-up and known limits (`R-OG-88`). |
| [v2.9.8 note](tasks/v2.9.8.md) | The seven fixes of v2.9.8, with the [replay](tasks/v2.9.8-replay.md) detail and the [test report](tasks/v2.9.8-test-report.md). |
| [tasks/](tasks/) | Per-task notes `docs/tasks/<id>.md`: user-visible changes, how to try them, verification evidence, known limitations. |
| [Orchestrator GUI re-entry note](tasks/orchestrator-gui.md) | The request, the authority and its ruling; the eight staged increments; the questions register and its `questions` verb; the mirrors' disposition and their dead links; the changelog annotations quoted before and after; the re-pin record of the two authority writes; the OD follow-up report; the `BLK-*` list; the decisions `AD-01` and `AD-02` with the bypassed findings; the verification evidence and the ceiling on claims, with the advisory table, the at-rest retention table and the specification gate record as Annex A. |
| [Orchestrator GUI — v2.7.0 note](tasks/orchestrator-gui-v2.7.0.md) | Parallel implementation (`R-OG-23`), target projects (`R-OG-24`), the version authority (`R-OG-25`), sharded tests (`R-OG-26`), the launch window fields (`R-OG-29`, `R-OG-31`), the design flows (`R-OG-33`). Release document: [v2.7.0](releases/v2.7.0.md). |
| [Orchestrator GUI — v2.6.0 note](tasks/orchestrator-gui-v2.6.0.md) | The thirteen increments `W0`…`W10` of `spec/orchestrator_gui.md`, delivered in that order: the control census over the served pages, the provider cards' controls acting through the service, wrapping and reflow, the automatic usage reading, a measured catalogue in a combo box per step, an agent and a model per role, a task branch created before the first step, a stop that never stays pending, the seven cards, the UTF-8 questions block, the authority write `S1-50`…`S1-56` with its re-pin, and the carriers. Also the three defects the third review found and the four increments the validation left owing: the per-step catalogue Refresh, one sentence per listing outcome, the rows that certify what they claim, and "How to try them" in the note. Release document: [v2.6.0](releases/v2.6.0.md). Decisions: [run 054582fed0fe](tasks/run-054582fed0fe-decisions.md), with the two reviews and the validation in [docs/plans/](plans/). Design record: [orchestrator-console.md](design/orchestrator-console.md) and its [as-built launch surface](design/as-built/launch-surface.md). |
| [Orchestrator GUI — v2.5.0 note](tasks/orchestrator-gui-v2.5.0.md) | The ten increments `P0`, `I1`…`I7` of `spec/orchestrator_gui.md`: working actions on the host, usage read from the provider CLI first, the run page with its transcript and plan, an agent and a model per step, ten themes and the release record; the three authority writes with their pins; the four `I1` defects closed by re-running their reproductions; the verification table and the limitations that stay owed. Release document: [v2.5.0](releases/v2.5.0.md). Decisions: [run 0f551bf6afd1](tasks/run-0f551bf6afd1-decisions.md). Design record: [orchestrator-console](design/orchestrator-console.md), with [launch-surface](design/as-built/launch-surface.md) for the launch surface and the theme picker. |
| [Orchestrator console — v2.4.0 note](tasks/orchestrator-gui-v2.4.0.md) | The eight increments `W0`…`W7` of `spec/orchestrator_gui.md` with their commits; the seven documents and the three mutating rows; clause coverage stated per clause (55 behavioural, 5 refusal-rendered, 3 deferred); the verification table; the decisions `RD-96`…`RD-101` and the reservations this step opened; the delivery boundary. Release document: [v2.4.0](releases/v2.4.0.md). Design record: [orchestrator-console](design/orchestrator-console.md). |
| [Run entry phase closure note](tasks/acpgen-v2.3.0-closure.md) | The `v1.17` run entry phase: the declaration (`§11.2`, `R-A-12` to `R-A-14`), the renderer and the provenance column `runs.phase_source`, the render grammar and strings table, the five creation paths and the five refusals, the design-review evidence, the blob pin before and after, the numeral ledger, and the two accepted risks `SE-2` and `SE-1`. |
| `docs/releases/` | Version documents `docs/releases/vX.Y.Z.md`, written by the Documentalist at each agreed version. |

## Specification authority

- **One authority, one row.** `spec/acpgen_and_monitor.spec` is the **release
  authority**: its top `Version` row is the release version, and it is the only
  file under `spec/` that carries a `Version` row. Every other specification file
  declares a `Component version` row, whose key and cell `SPEC_VERSION_RE`
  cannot match (spec Part A §20 V1 and V2).
- **One path constant.** The authority is named once, by the module constant
  `AUTHORITY_SPEC_PATH` in `orchestration/delivery.py`, and read by
  `delivery.spec_release()`, which returns `v2.3.0` for this tree. The pattern
  `SPEC_VERSION_RE` is frozen; the file it opens is not (spec Part A §20 V4). The
  runnable check is in [tasks/spec-authority.md](tasks/spec-authority.md).
- **The uniqueness control.** `tests/test_spec_authority.py` asserts that exactly
  one file under `spec/` carries a `Version` row and that it is the file
  `spec_release` resolves, and it proves that control fail-able by planting a
  second row in a temporary copy.
- **A verdict binds to a blob.** A specification approval or review holds for the
  sha256 and line count it was taken on, not for a branch. A write that touches
  the security clause set voids the ITSO verdict until the set is re-reviewed at
  the new blob. The re-pin procedure is in [AGENTS.md](../AGENTS.md),
  "Specification custodianship and the blob pin".
- **The retired file.** `spec/acpgen.spec` was retired at the authority switch
  (plan [acpgen-and-monitor-plan.md](plans/acpgen-and-monitor-plan.md), task
  `T1a`). It is not restored and not recreated: the 2489-line merged text stays
  recoverable from the object store —
  `git cat-file blob 0a51818ca85c78f0a7f41afb89195d6696494e70` (2489 lines,
  sha256 `328bd134…`), also reachable as `git show 97924a0:spec/acpgen.spec` —
  and the 292-line `acpgen2` proposal it briefly held stays at
  `32a998d:spec/acpgen.spec` (292 lines, sha256 `789baa78…`). The records are
  [tasks/spec-authority.md](tasks/spec-authority.md) and
  [tasks/plan-hygiene.md](tasks/plan-hygiene.md).

## Documentation conventions

### Correction notice for a retired path

A page that cites a retired or superseded specification path is **corrected in
place**: never deleted, never silently re-pointed. The correction is exactly one
blockquote line, placed with the page's other banner lines:

> Correction notice: this page cites `spec/acpgen.spec`, retired at the authority switch; read each citation against `spec/acpgen_and_monitor.spec`.

Rules for the notice: keep it on one line so that a single
`grep "Correction notice"` finds it; do not reword it per page (if the wording
must change, change this template first); a corrected page keeps its historical
claims and its historical section numbers, qualified by part; the sweep that
applies the notice is the documentation task of the plan that retires the file,
not the code change that retires it.

### Evidence status banner

Part of the task and release notes kept in this tree describe work whose files,
branches, commits and results are absent from this repository's history. They
stay as history: their claims are not rewritten and not deleted, and the first
element of the document is exactly one blockquote line:

> Evidence status: not evidenced in this history. The files, branches, commits and test counts cited below are absent from this repository's history and cannot be reproduced. Read this document as a description of intent, not as verification evidence.

Rules for the banner: keep it as the first line of the file, before the title;
keep it on one line so that a single `grep "Evidence status"` finds it; do not
reword it per document (if the wording must change, change this template
first). A note that gains reproducible evidence, or that is replaced by a
verified note, no longer needs the banner.

Marked documents: [tasks/acp1.md](tasks/acp1.md),
[tasks/acpgen-v2.2.md](tasks/acpgen-v2.2.md),
[tasks/acpgen-v2.2.1.md](tasks/acpgen-v2.2.1.md),
[tasks/acpgen-v1.9-gui.md](tasks/acpgen-v1.9-gui.md),
[tasks/acpgen-v1.12-v2.3.md](tasks/acpgen-v1.12-v2.3.md),
[releases/v2.1.0.md](releases/v2.1.0.md),
[releases/v2.2.0.md](releases/v2.2.0.md),
[releases/v2.2.1.md](releases/v2.2.1.md).

### Specification history line

Notes written before the two specification files were merged into
`spec/acpgen.spec` carry this sentence next to the banner or at the top of the
body:

> Specification history: this note predates the merge of the two specification files into spec/acpgen.spec; section numbers are qualified by part where the mapping is known.

A section reference in such a note names its part: "Part A §16.8" for the
control plane, "Part B §15.7" for the mapping generator. Each part was a
separate specification file before the merge. Where the mapping to a numbered
section is not established, keep the historical wording and add "(now Part A of
spec/acpgen.spec)" or "(now Part B of spec/acpgen.spec)" instead of inventing a
number.

### Retired-component notice, markers and mirror banner

A component specification retired from `spec/` leaves three texts behind: one
notice at the head of the changelog block it governed, one marker line per bullet
that claimed a rule from it, and one banner on each human-readable mirror. The
three are frozen, and they are reproduced here as templates: a page that must
carry one copies it verbatim, and **this subsection is changed first, never the
page**. The note that applies them is
[the orchestrator GUI re-entry note](tasks/orchestrator-gui.md).

**N-1 — the changelog notice** (one blockquote line, in the `## [Unreleased]`
body, above the first category heading):

> **Not in force:** the component specification `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; the bullets below are retained as the record of what was decided then, and none of them is a current requirement.

**N-2 — the two marker forms** (each on its own line, indented exactly two
spaces, appended as the last line of its bullet, and naming the withdrawn path
once):

      **Not in force:** `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; this bullet records what was decided then and states no current requirement.
      **Citation corrected:** the `spec/orchestrator_gui.spec` source named above was withdrawn at `bf2a923`; the current authority is `spec/acpgen_and_monitor.spec`, cited by heading.

**N-3 — the two mirror banners** (line 3 of each mirror, one line each, never
reworded per page):

> **Not in force:** this mirror is not the authority. The governing text is `spec/acpgen_and_monitor.spec`, and the component it described was withdrawn at `bf2a923`.
> **Non en vigueur :** ce miroir n'est pas l'autorité. Le texte gouvernant est `spec/acpgen_and_monitor.spec`, et le composant qu'il décrivait a été retiré à `bf2a923`.

Rules for the three texts: keep each on one line so that a single `grep` finds
it; apply a marker as the last line of the bullet it annotates and apply a banner
with the page's other banner lines; never delete the bullet, the block or the
page the text annotates, because the annotation is what makes a historical claim
readable — deleting a retired path's record is a separate decision, not a sweep;
the sweep that applies the texts is the documentation task of the plan that
retires the file. A marker whose bullet also cites a live rule states the
current authority by heading, never by line.
