# Spec orchestrator GUI — web interface in a Docker container to manage the ACP flow and the ACP agent profiles

| Key               | Value                                                                 |
|-------------------|-----------------------------------------------------------------------|
| Component version | v1.2 (independent of the release version, Part A §20 V1)             |
| Date              | 2026-12-06                                                            |
| Deliverable       | Web UI in a Docker container over the ACP run flow and `agents/` profiles |

Changelog: v1.0 proposed a local tkinter window. v1.1 replaces it with a web
interface served from a Docker container and adds the full monitoring feature
set of [spec/monitoring.spec](monitoring.spec) (runs, status, show,
transcript, stop/resume/retry, rotate-transcripts, issue-token, read-only MCP
tools) exposed over HTTP. v1.2 adds the hub REST API (R-OG-10): pending
interrogations, answer delivery under a hub token, aggregated status and job
monitoring, audit-logged and redacted. This document is the single live text of
this component.

## 0. Priority of technical and UX proposals

This document is normative. A proposal from the **Product Designer (UX)** or
from the **Architect** on a client technology or on a UX question covered by
this document SHALL NOT override a clause of this document by itself. A
proposal enters this text only through the approval gate of this repository:
the specialist states it, the `spec_specialist` gate reviews the amended blob,
and the primary thread approves the change (`AGENTS.md`, "Specification
custodianship and the blob pin"; `agents/team_lead.md`, Strict Decision Rules
rule 4).

## 1. Vision

One web page, served from a Docker container, shows the whole ACP: the run
flow (what runs, which step is active, which operator decisions are open) and
the agent profiles (which roles exist, what each gates). The interface is
read-only by default; every mutating action requires a separate operator
confirmation through a two-phase token.

## 2. Scope

**In scope.**

- The monitoring feature set of `spec/monitoring.spec`, exposed over HTTP:
  runs list, run status, step history (`show`), redacted transcript with
  `--raw`/`--last N` equivalents, stop/resume/retry behind tokens,
  transcript rotation with `--dry-run`, token issuance, and the read-only MCP
  tools (`runs_list`, `status`, `show`, `transcript`) mirrored as JSON routes.
- Live ACP flow view: runs, per-step status, phase, pending ODs with their
  multiple-choice options and the `recommended` option marked.
- Profile browser over `agents/*.md`: role id, gated quality dimension, full
  text; profile draft edits behind an explicit confirmation.
- The OD follow-up report ("determine before next run") rendered read-only.
- Hub REST API: pending interrogations (analyst clarification questions and
  ODs), delivery of their answers under a hub token, aggregated status, and
  job monitoring for the external hub (R-OG-10).

**Out of scope.**

- Executing a run step from the UI (steps run in the console, not here).
- Direct writes under `spec/` from the UI; a `spec/` write made elsewhere
  triggers the re-pin pair and the UI shows the pin state read-only.
- Any payment, cart or live e-commerce action (reserved by the `achat` web
  component, `spec/achat-web-cli.spec`).

## 3. Glossary

- **ACP**: agent control plane, the `orchestration` console (`docs/orchestration.md`).
- **Run**: one tracked execution with named steps (spec, analysis, plan, plan-review, approval, implement, review, validate).
- **OD**: operator decision, a multiple-choice question posed to the operator (`agents/team_lead.md`, rule 6).
- **Profile**: one role definition file `agents/<id>.md`.
- **Recommended option**: the OD option endorsed by the Architect, ITSO, team_lead or spec_specialist ruling.
- **Container**: the Docker image built from this spec's Dockerfile; the only supported runtime.
- **Loopback bind**: the default listen address `127.0.0.1`, reachable only from the container host.

## 4. Platform constraints (R-OG-4)

- R-OG-4.1 The component SHALL ship as a Docker image built from a
  `Dockerfile` next to this spec: `FROM python:3.14-slim`, a non-root user,
  the application copied read-only, `EXPOSE 8080`, `HEALTHCHECK` on the
  loopback status route. *Check:* `docker build` succeeds offline from the
  vendored wheels; `docker run` starts and the healthcheck turns healthy.
- R-OG-4.2 The server SHALL bind `127.0.0.1` by default; the port SHALL be
  configurable only through the `ORCHESTRATOR_GUI_PORT` environment variable,
  and a non-loopback bind SHALL be refused with one `Error: ` line, exit 1,
  without echoing the value. *Check:* `ORCHESTRATOR_GUI_BIND=0.0.0.0` is
  refused.
- R-OG-4.3 The container SHALL mount the console state read-only
  (`-v .acp-orchestrator:/state:ro`) and SHALL NOT receive credentials: the
  image and its default environment carry no secret; provider keys stay in the
  operator environment, never in the container. *Check:* `docker inspect` of
  the built image shows no secret-named env.
- R-OG-4.4 The server SHALL shut down cleanly on SIGTERM (close listeners,
  flush logs, exit 0). *Check:* `docker stop` exits 0 within the grace period.
- R-OG-4.5 The UI SHALL meet WCAG 2.2 AA: keyboard-operable (Tab order
  follows visual order, Enter activates, Escape closes dialogs), no meaning by
  color alone, focus visible. *Check:* a keyboard-only pass over every page is
  recorded in the task note.
- R-OG-4.6 Pages SHALL be static HTML plus minimal same-origin JavaScript; no
  external URL, no CDN, no inline remote script. *Check:* a rendered page
  contains no `http://`/`https://` external reference.

## 5. HTTP surface — monitoring features (R-OG-5)

All routes answer JSON and HTML. Read routes are safe (GET, no side effect).

- R-OG-5.1 `GET /api/runs` SHALL list every run with id, kind, intention,
  phase and creation date — the `runs list` verb. *Check:* row count equals the
  console's `runs list` on a seeded store.
- R-OG-5.2 `GET /api/runs/{id}` SHALL return the one-shot status of the run
  and of each step (status, attempt, timestamp), refreshed client-side every
  second — the `status` verb, `--watch` equivalent. *Check:* body equals
  `orchestration status {id}` fields on a seeded run.
- R-OG-5.3 `GET /api/runs/{id}/steps/{step}` SHALL return the attempt history
  of one step — the `show` verb. *Check:* attempts list matches `show`.
- R-OG-5.4 `GET /api/runs/{id}/transcript?raw=&last=` SHALL return the
  redacted timeline — the `transcript` verb; `raw` prints the stored redacted
  JSONL; `last` limits the output. *Check:* a planted secret pattern renders
  `***REDACTED***`, also under `raw`.
- R-OG-5.5 `POST /api/tokens` with an explicit `confirm: true` body field SHALL
  issue a single-use token for `{run, verb, step?, ttl}` — the `issue-token`
  verb; the token's sha256 SHALL be stored, never the token. *Check:* the
  response shows the token once; a replay of the body does not mint a second
  token without a new confirmation.
- R-OG-5.6 `POST /api/runs/{id}/{stop|resume|retry}` SHALL accept the action
  only with a valid, unused, unexpired token in the body; without it the route
  SHALL refuse with `403` and a pointer to token issuance — the `stop`,
  `resume`, `retry` verbs. *Check:* no token, expired token, reused token all
  refuse; a fresh token performs the action.
- R-OG-5.7 `POST /api/transcripts/rotate?dry_run=` SHALL gzip the transcripts
  over the limit (10 MiB default) into `.jsonl.N.gz`, truncate the live file,
  and report the rotated and skipped paths — the `rotate-transcripts` verb;
  `dry_run=true` SHALL only report. *Check:* a dry run writes nothing.
- R-OG-5.8 `GET /api/mcp/{runs_list|status|show|transcript}` SHALL mirror the
  read-only MCP tools of `spec/monitoring.spec` §7 as JSON, with the same
  redaction. *Check:* mutating verbs are absent from the route table.

## 6. ACP flow and OD panel (R-OG-6)

- R-OG-6.1 The main page SHALL render the run list, the selected run's steps,
  and a pending-OD panel listing each open OD with its numbered options; the
  option marked `recommended` SHALL be visually marked and default-focused.
  *Check:* a seeded OD renders the marker on exactly the recommended option.
- R-OG-6.2 The UI SHALL NOT answer ODs: answers go to the `operator_delegate`
  through the primary thread; the panel is display-only. *Check:* no OD-answer
  write route exists.
- R-OG-6.3 `GET /api/od-report` SHALL render the team_lead's OD follow-up
  report (one row per OD: question, answer, determining rule, spec clauses
  modified), marked "determine before next run". *Check:* a seeded report
  renders one row per OD entry.

## 7. Agent profiles view (R-OG-7)

- R-OG-7.1 `GET /api/profiles` SHALL list every `agents/*.md` file as a role
  id with its gated quality dimension (the gatekeeping table of
  [AGENTS.md](../AGENTS.md), "Team workflow"). *Check:* the route's id set
  equals `sorted(f for f in os.listdir("agents") if f.endswith(".md"))`.
- R-OG-7.2 `GET /api/profiles/{id}` SHALL return the profile's full text.
  *Check:* body equals the file bytes decoded as UTF-8.
- R-OG-7.3 `POST /api/profiles/{id}/draft` with `confirm: true` SHALL write
  the draft to `agents/<id>.md`; without confirmation the file SHALL stay
  byte-identical. *Check:* declined write leaves the file unchanged; accepted
  write lands and the GET re-reads it.
- R-OG-7.4 The UI SHALL NOT write under `spec/`; if the authority blob pin
  moved on disk, the UI SHALL show `pin: moved (re-pin required)` read-only.
  *Check:* a perturbed pin constant renders the banner.

## 8. Security and guardrails (R-OG-8)

- R-OG-8.1 The interface is read-only by default; every mutating route
  (R-OG-5.5, R-OG-5.6, R-OG-5.7, R-OG-7.3) SHALL require a valid two-phase
  token or an explicit `confirm: true` in the same request; no mutating action
  SHALL run without that separate operator confirmation.
- R-OG-8.2 The UI SHALL never initiate a process kill or autonomous stop;
  managed-agent control stays in the console's ACP path. *Check:* a static
  scan finds no `kill`/`terminate` call in the web module.
- R-OG-8.3 Transcripts SHALL be redacted at write time and at read time by
  pattern (`password|token|secret|…` → `***REDACTED***`), including under
  `raw`; transcript files SHALL carry permissions `0600`.
  *Check:* planted secrets never appear in any route response.
- R-OG-8.4 Error responses SHALL be sanitized: no local path, no credential,
  no environment value. *Check:* a forced error body matches `^Error: [^/]*$`
  without a slash-led path.
- R-OG-8.5 All state-changing routes SHALL require same-origin requests
  (Origin/Referer checked when present) plus the token/confirmation of
  R-OG-8.1. *Check:* a cross-origin POST with a valid token is refused.

## 9. Logs and exit codes (R-OG-9)

- R-OG-9.1 The server SHALL log to stdout (container logs) at INFO, DEBUG with
  `ORCHESTRATOR_GUI_VERBOSE=1`; WARNING and above on stderr. *Check:* a refused
  mutation writes one WARNING line.
- R-OG-9.2 Exit code `0` on clean start and SIGTERM shutdown, `1` with a
  sanitized `Error: …` on bind refusal or missing state mount. *Check:*
  starting without the state mount prints `Error: …` and exits 1.

## 10. Hub REST API — interrogations, answers, status, job monitoring (R-OG-10)

The external hub (the "paradous hub") drives and monitors the project through
these routes. They reuse the read-only, redaction and same-origin rules of
R-OG-8.

- R-OG-10.1 `GET /api/hub/status` SHALL return the aggregated project status:
  runs by state, the active run and step, the open OD count, the open
  clarification-question count, blocking findings, the authority pin state and
  the last validation verdicts. *Check:* on a seeded store the counts match the
  console's `runs list`/`status` and the review records.
- R-OG-10.2 `GET /api/hub/questions` SHALL return every pending interrogation
  (analyst clarification questions and ODs): id, kind, run, the numbered
  options with their descriptions, the `recommended` option marked, and the
  asked-at timestamp. *Check:* a seeded OD appears with all its options.
- R-OG-10.3 `POST /api/hub/questions/{id}/answer` SHALL deliver an answer
  `{option: <number> | "recommended" | "free", text?}`; it SHALL require a
  valid, unused, unexpired hub token in the body, issued by
  `POST /api/hub/tokens` with `confirm: true` and scope `answer`; the answer
  SHALL be recorded in the run state and forwarded to the analyst/team_lead
  flow, and `option: "recommended"` SHALL apply the recommended option.
  *Check:* missing, expired or reused token → 403; a valid token records the
  answer row in the run state.
- R-OG-10.4 `GET /api/hub/jobs` SHALL return the job monitoring view: per run,
  the steps with status/attempt, retries and elapsed time, phase, validation
  state, and the decisions-and-bypassed-findings register rows
  (`agents/documentalist.md`). *Check:* the body matches `status`/`show` and
  the register file on a seeded store.
- R-OG-10.5 Every hub route SHALL be audit-logged (timestamp, route, question
  id, answer option, token sha256 prefix only) and redacted at write.
  *Check:* the audit log contains no secret, only `***REDACTED***` values.
- R-OG-10.6 Only R-OG-10.3 and token issuance SHALL mutate; every other hub
  route SHALL be GET. *Check:* the route table lists no other mutating hub
  route.

## 11. Tests (no auth, no external network)

- Dockerfile builds offline; healthcheck route answers on loopback.
- Every read route on a seeded store matches the console verb's output.
- Refusals: mutations without token/confirmation (403), expired/reused token,
  cross-origin POST, non-loopback bind refusal.
- Redaction at write and read, `0600` permissions, rotation with `--dry-run`.
- OD panel marks exactly the recommended option; OD report renders one row per
  OD; profiles route set equals `agents/*.md`; declined draft leaves the file
  byte-identical.
- Accessibility: keyboard-only pass recorded; pages carry no external URL.

## 12. Increments

| Increment | Content | Status |
| --- | --- | --- |
| OG-W1 | Docker image + web shell + runs/steps view (R-OG-4, R-OG-5.1-5.3, R-OG-6.1) | proposed |
| OG-W2 | Transcript, rotation, MCP read routes (R-OG-5.4, R-OG-5.7, R-OG-5.8) | proposed |
| OG-W3 | Tokens and mutating routes with refusals (R-OG-5.5, R-OG-5.6, R-OG-8) | proposed |
| OG-W4 | OD panel, OD report, profiles browser and draft (R-OG-6.2-6.3, R-OG-7) | proposed |
| OG-W5 | Logs, exit codes, healthcheck, SIGTERM (R-OG-9) | proposed |
| OG-W6 | Hub REST API: status, questions, answers, jobs, audit log (R-OG-10) | proposed |

## 13. References

- [spec/monitoring.spec](monitoring.spec) — monitoring feature set exposed over HTTP here.
- [spec/achat-web-cli.spec](achat-web-cli.spec) — the `achat` web-purchase CLI whose runs the ACP drives.
- [AGENTS.md](../AGENTS.md) — team workflow, role gatekeeping, blob pin.
- [agents/team_lead.md](../agents/team_lead.md) — Strict Decision Rules, OD handling, OD follow-up report.
- [agents/operator_delegate.md](../agents/operator_delegate.md) — recommended-answer delegate.
- [docs/orchestration.md](../docs/orchestration.md) — the ACP console this UI watches.
- [docs/monitoring.md](../docs/monitoring.md) — command-line monitoring reference.
- [docs/team-workflow.md](../docs/team-workflow.md) — canonical role profiles.
