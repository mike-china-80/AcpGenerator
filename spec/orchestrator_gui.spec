# Spec orchestrator GUI — web interface in a Docker container for the ACP flow, the agent profiles and the AI providers

| Key               | Value                                                                 |
|-------------------|-----------------------------------------------------------------------|
| Component version | v2.0 (independent of the release version, Part A §20 V1)             |
| Date              | 2026-12-07                                                            |
| Status            | Draft, not in force (see §0 and §13)                                  |
| Deliverable       | Web UI in a Docker container over the ACP run flow, `agents/` profiles and local AI providers |

Changelog: v1.0 to v1.2 were withdrawn from `spec/` at `bf2a923`. v2.0 restores
the text and realigns it on [orchestrator_gui.fr.md](orchestrator_gui.fr.md):
flow launch from the UI (R-OG-11), the AI providers page (R-OG-12), the local
Ollama model (R-OG-13) and the points still open (§13).

## 0. Standing of this text

This text is a draft. It binds no build until it re-enters through the approval
gate as an amendment of Part A section 2 of
[acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec). Where it and that authority
disagree, the authority wins. The console's own rules are defined there and are
cited here, not restated.

A proposal from the **Product Designer (UX)** or from the **Architect** SHALL
NOT override a clause of this document by itself; it enters through the same
gate (`AGENTS.md`, "Specification custodianship and the blob pin").

## 1. Vision

One web page, served from a Docker container, to drive the flow of ACP runs and
the agent profiles of `agents/`, and to manage the AI providers of this machine.
It replaces the earlier idea of a local tkinter window. It is read-only by
default; every mutating action requires a separate operator confirmation.

## 2. Scope

**In scope.**

- The `orchestration` console seen from the web: runs, steps, phase, open
  decisions, and the launch of a flow on a `.spec` or `.md` file written in
  French or English (R-OG-11).
- The monitoring features of the `achat` component exposed over HTTP (R-OG-5).
- The agent profiles of `agents/` (R-OG-7).
- The hub REST API (R-OG-10).
- The AI providers page with keys, subscriptions and usage (R-OG-12).
- The local Ollama model (R-OG-13).

**Out of scope.**

- Building a GUI for [monitoring.spec](../old_spec/monitoring.spec): the local `achat
  monitor` tkinter window stays what that component defines.
- Docker traffic monitoring and inspection for Ollama: refused, because a second
  control would spend the single mutating action of the local surface
  (`docs/tasks/orchestrator-gui.md`).
- A question log written under `docs/`: open decisions live in the console's
  questions register.
- Direct writes under `spec/` from the UI.
- Any payment, cart or live e-commerce action.

## 3. Glossary

- **ACP**: agent control plane, the `orchestration` console (`docs/orchestration.md`).
- **Run**: one tracked execution with named steps.
- **OD**: operator decision, a multiple-choice question posed to the operator.
- **Profile**: one role definition file `agents/<id>.md`.
- **Recommended option**: the OD option marked `recommended`.
- **Provider**: a vendor whose agent CLI can run on this machine.
- **Loopback bind**: the listen address `127.0.0.1`.

## 4. Platform constraints (R-OG-4)

- R-OG-4.1 The component SHALL ship as a Docker image built with `docker build`
  from a `Dockerfile` next to this spec: `FROM python:3.14-slim`, a non-root
  user, the application copied read-only, a `HEALTHCHECK` on the loopback status
  route. *Check:* the build succeeds and the healthcheck turns healthy.
- R-OG-4.2 The port SHALL be published on `127.0.0.1` only; a non-loopback bind
  SHALL be refused with one `Error: ` line and exit 1, without echoing the
  value. *Check:* `ORCHESTRATOR_GUI_BIND=0.0.0.0` is refused.
- R-OG-4.3 The console state SHALL be mounted read-only, and no secret SHALL
  enter the container: not the image, not its environment, not a request it
  serves. *Check:* `docker inspect` shows no secret, and a planted provider key
  is found nowhere in the container.
- R-OG-4.4 The server SHALL shut down cleanly on SIGTERM. *Check:* `docker stop`
  exits 0 within the grace period.
- R-OG-4.5 The UI SHALL meet WCAG 2.2 AA: keyboard-operable, no meaning by color
  alone, focus visible. *Check:* a keyboard-only pass is recorded in the task note.
- R-OG-4.6 Pages SHALL be static HTML plus minimal same-origin JavaScript, with
  no external URL and no CDN. *Check:* a rendered page loads nothing from a
  non-loopback address.

## 5. Monitoring over HTTP (R-OG-5)

Read routes are GET and have no side effect.

- R-OG-5.1 `GET /api/runs` SHALL list every run with id, kind, intention, phase
  and creation date (`achat runs list`). *Check:* rows match the verb.
- R-OG-5.2 `GET /api/runs/{id}` SHALL return the status of the run and of each
  step, refreshed client-side every second (`achat status`). *Check:* fields
  match the verb.
- R-OG-5.3 `GET /api/runs/{id}/steps/{step}` SHALL return the attempt history of
  one step (`achat show`). *Check:* attempts match the verb.
- R-OG-5.4 `GET /api/runs/{id}/transcript?raw=&last=` SHALL return the redacted
  transcript with a live tail (`achat transcript`). *Check:* a planted secret
  renders `***REDACTED***`, also under `raw`.
- R-OG-5.5 `POST /api/tokens` with `confirm: true` SHALL issue a single-use
  token for `stop`, `resume` or `retry` (`achat issue-token`), storing only its
  sha256. *Check:* the token is shown once.
- R-OG-5.6 `POST /api/runs/{id}/{stop|resume|retry}` SHALL act only with a
  valid, unused, unexpired token. *Check:* no token, an expired one and a reused
  one are all refused.
- R-OG-5.7 `POST /api/transcripts/rotate?max_bytes=&dry_run=` SHALL gzip
  oversized transcripts (`achat rotate-transcripts`). *Check:* a dry run writes
  nothing.
- R-OG-5.8 `GET /api/mcp/{runs_list|status|show|transcript}` SHALL mirror the
  read-only MCP tools with the same redaction. *Check:* no mutating verb is in
  the route table.

## 6. Flow and open questions (R-OG-6)

- R-OG-6.1 The main page SHALL show the run list, each step's status refreshed
  every second, and every open OD and clarification question with its numbered
  options and the `recommended` one clearly marked. *Check:* a seeded OD carries
  the marker on exactly one option.
- R-OG-6.2 The page SHALL NOT answer a question: answers go through the
  `operator_delegate` in the primary thread, or through the hub route of
  R-OG-10.3. *Check:* no page carries an answer control.
- R-OG-6.3 `GET /api/od-report` SHALL render the OD follow-up report read-only.
  *Check:* one row per OD entry.
- R-OG-6.4 Open questions SHALL be read from the console's questions register
  (authority §11.5), which a run fills when it stops on them without reading
  stdin (`R-A-20`). *Check:* the page and `orchestration questions RUN_ID` list
  the same questions.
- R-OG-6.5 The run phase SHALL be shown as recorded by the console (authority
  §11.2), and SHALL NOT be editable. *Check:* the value matches `status` line 1.

## 7. Agent profiles (R-OG-7)

- R-OG-7.1 `GET /api/profiles` SHALL list every `agents/*.md` profile with the
  quality dimension it gates. *Check:* the id set equals the files.
- R-OG-7.2 `GET /api/profiles/{id}` SHALL return the profile's full text.
  *Check:* body equals the file.
- R-OG-7.3 A profile edit SHALL go through a draft pane and an explicit
  confirmation. *Check:* a declined draft leaves the file byte-identical.
- R-OG-7.4 If the authority blob pin moved on disk, the UI SHALL show `pin:
  moved (re-pin required)` read-only. *Check:* a perturbed pin renders it.

## 8. Security and guardrails (R-OG-8)

- R-OG-8.1 Every mutating action (tokens, run control, rotation, profile edit,
  flow launch, key change, Ollama control) SHALL require a two-phase token or an
  explicit confirmation. *Check:* each is refused without it.
- R-OG-8.2 The UI SHALL never initiate a process kill or an autonomous stop.
  *Check:* a static scan finds no such call in the web module.
- R-OG-8.3 Transcripts SHALL be redacted at write and at read, with permissions
  `0600`. *Check:* planted secrets appear in no response.
- R-OG-8.4 Error responses SHALL carry no local path, credential or environment
  value. *Check:* a forced error is one sanitized `Error: ` line.
- R-OG-8.5 State-changing routes SHALL require same-origin requests. *Check:* a
  cross-origin POST with a valid token is refused.

## 9. Logs and exit codes (R-OG-9)

- R-OG-9.1 The server SHALL log to stdout at INFO, DEBUG with
  `ORCHESTRATOR_GUI_VERBOSE=1`, and WARNING and above on stderr. *Check:* a
  refused mutation writes one WARNING line.
- R-OG-9.2 Exit code SHALL be `0` on clean shutdown and `1` with a sanitized
  `Error: ` line on bind refusal or missing state mount. *Check:* a start without
  the mount exits 1.

## 10. Hub REST API (R-OG-10)

- R-OG-10.1 `GET /api/hub/status` SHALL return the aggregated status of the
  project. *Check:* counts match the console.
- R-OG-10.2 `GET /api/hub/questions` SHALL return every pending question with its
  options and the `recommended` one marked. *Check:* a seeded OD appears whole.
- R-OG-10.3 `POST /api/hub/questions/{id}/answer` SHALL accept an answer only
  with a single-use hub token. *Check:* a missing, expired or reused token is
  refused.
- R-OG-10.4 `GET /api/hub/jobs` SHALL return, per run, steps, attempts, retries,
  elapsed time and the decisions register. *Check:* it matches `status`/`show`.
- R-OG-10.5 Every hub call SHALL be audit-logged and redacted. *Check:* the log
  holds no secret.
- R-OG-10.6 Only R-OG-10.3 and hub token issuance SHALL mutate. *Check:* every
  other hub route is GET.

## 11. Flow launch (R-OG-11)

- R-OG-11.1 The UI SHALL let the operator launch a flow on a `.spec` or `.md`
  file of `spec/`, written in French or English, after confirmation. *Check:* one
  run is created from the chosen file's content; a declined confirmation creates
  none.
- R-OG-11.2 A launched run SHALL follow the console's rules: no read of stdin
  (`R-A-20`), the `--max-retries` default of 50, and a phase `dev` or `prod`
  chosen at creation (authority §11.2). *Check:* the created run matches `start
  <spec-file>` from the terminal.

## 12. AI providers (R-OG-12) and local model (R-OG-13)

Everything on this page is local to this machine: subscriptions and keys SHALL
NOT be shared with a common project.

- R-OG-12.1 The page SHALL show one card per provider: Anthropic (Claude Code),
  Google (Antigravity), OpenAI (Codex CLI), Mistral (Vibe CLI), OpenRouter
  (through OpenCode), Qwen Code (Alibaba) and Kimi Code (Moonshot AI), each with
  a "Use this provider" button, the installed version and the state "Connected"
  or "Ready for agents". *Check:* seven cards on a seeded machine state.
- R-OG-12.2 A card SHALL offer subscription mode, with no key field, or API key
  mode. Codex CLI SHALL be subscription only. *Check:* the Codex card has no key
  field.
- R-OG-12.3 In API key mode the card SHALL show a masked field (last characters
  only) with "Replace key", "Save" and "Remove key". The key SHALL stay on this
  machine, in a file reserved to the user account or in the CLI's own
  configuration, and SHALL NOT be shown again. *Check:* no response returns a
  saved key.
- R-OG-12.4 The page SHALL show usage as a percentage with its reset (session,
  `weekly_all`, 7-day window, monthly subscription); an exhausted quota SHALL
  show the refusal date and the reading taken at the CLI's last call. *Check:*
  seeded readings render.
- R-OG-12.5 Where a provider publishes no percentage (Antigravity), the page
  SHALL show the hub's own measure: tokens used in the current window, an
  estimate drawn from exhausted windows, and the runs behind it. *Check:* the
  figure is labelled as an estimate.
- R-OG-12.6 A "Test" button SHALL report the number of models detected. *Check:*
  nothing connected reads 0 models.
- R-OG-12.7 For an agent not yet connected (Qwen Code, Kimi Code), the page SHALL
  show how to sign in from a WSL terminal: `qwen`, then `kimi login --region
  global`, or the optional host script `./host_bridge/agent_clis_setup.sh`, which
  this repository does not carry and which is a host prerequisite. The Kimi for
  Coding subscription is not read; API key mode shows the Moonshot balance.
  *Check:* the instructions render for a disconnected card.
- R-OG-13.1 The Ollama card SHALL show whether it is enabled, the image
  `ollama/ollama:0.40.21`, the started version, the NVIDIA GPU and a "Stop"
  button. Stopping SHALL keep the models. *Check:* models are still listed after
  a stop and start.
- R-OG-13.2 The OpenAI-compatible API SHALL listen on
  `http://127.0.0.1:11434/v1` only, because Ollama has no authentication.
  *Check:* the port is not reachable on another address.
- R-OG-13.3 The card SHALL list models with size and quantization, with
  "Measure", "Download" and "Uninstall". *Check:* each action needs a
  confirmation when it mutates.
- R-OG-13.4 "Measure" SHALL probe native tool calls: a model that answers with a
  native tool call MAY serve agent runs through OpenCode; one that answers in
  text SHALL be limited to Discussions. *Check:* a text-only model cannot be
  selected for a run.

## 13. Open points (to decide before this text can be approved)

1. **Write path.** Launching a flow, saving a key, editing a profile and
   controlling Ollama all write on the host, while R-OG-4.3 mounts the state
   read-only and keeps secrets out of the container. A host-side bridge, or a
   server run outside Docker, has to carry these actions.
2. **Authority.** Part A section 2 does not admit a web surface or a network
   listener; it has to be amended for this component to exist.
3. **Key hint.** Showing the last characters of a key (R-OG-12.3) needs the
   ITSO's verdict against the authority's masking rules.

## 14. Tests (no auth, no external network)

- Each *Check* above, on a seeded store and synthetic provider data.
- Refusals: missing, expired and reused token, cross-origin POST, non-loopback
  bind.
- Redaction at write and read, `0600` permissions, rotation dry run.

## 15. References

- [orchestrator_gui.fr.md](orchestrator_gui.fr.md): the text this version follows.
- [acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec): the governing authority.
- [monitoring.spec](../old_spec/monitoring.spec): the `achat` verbs mirrored in §5.
- [AGENTS.md](../AGENTS.md): team workflow and the blob pin.
