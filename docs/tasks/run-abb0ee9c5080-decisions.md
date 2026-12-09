# Decisions — run `abb0ee9c5080`, release v2.6.1

Carrier of record for this run, per `agents/team_lead.md` rule 10 (phase `dev`:
nothing blocks; every choice here is the most prudent reversible option) and
`R-A-56`. The standing component carrier
[`orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md) keeps the rows
it already holds; this file holds this run's rows only.

Phase provenance: `runs.phase = dev` (default). Branch `task/v2.6.1`,
implementation base `8a86706` (the commit that wrote section 32 into
`spec/orchestrator_gui.md`). This plan step wrote no code and no spec byte; it
writes this file only.

Scope: `spec/orchestrator_gui.md` section 32 only (`R-OG-32.1`…`R-OG-32.5`).
`R-OG-23`…`R-OG-31` stay reserved and unimplemented.

Each row is one decision: the choice, the reason, the question the operator
would have been asked in `prod`, and the reservation that keeps the choice
visible. A defect the implement step can fix still fails review; a result
accepted in `dev` with reservations is closed.

Numbering: this run starts at `RD-602` and `RS-548` (measured maxima `RD-601`
and `RS-547` at `8a86706`); review ids continue `RV-25` and `RF-27`.

---

## 1. Plan decisions (`RD-602`…`RD-619`)

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| `RD-602` | Section 32 alone is implemented; every `R-OG-23`…`R-OG-31` clause stays absent, and `R-OG-32.4`'s citations of `R-OG-23.3`/`R-OG-24.2` are repaired by citing `R-OG-11.3` and `R-A-20` instead | the operator reserved that range; a clause citing ids that exist nowhere cannot be verified (`SS-7`) | — | — |
| `RD-603` | The delivered interface is the CLI's headless streaming mode (`claude -p --output-format stream-json --verbose`); the ACP-adapter branch is implemented but exercised by stubs only | measured on this host: no `claude-code-acp`/`zed-acp-claude` on `PATH`, in `~/.local/bin` or in `~/.npm-global/bin`; `R-OG-32.2` names the adapter first, so the detection and the vocabulary are built and recorded (`acp adapter` / `headless stream-json`) | Is a stub-only adapter branch acceptable evidence for `R-OG-32.2`'s first limb? | `RS-548` |
| `RD-604` | The catalogue child receives exactly one written control line, then end-of-file; `S1-57` writes that limb into `R-A-62` **and** records it | measured: 2.1.341 has no listing flag, `models` is not a subcommand, control subtype `supported_models` is refused, `~/.claude/settings.json` carries only `theme`, and `--model <bogus>` lists nothing — the `initialize` control request is the only machine-readable catalogue, and `R-A-62` forbids standard input | Do you accept the one-line `R-A-62` amendment, or should claude ship with no measured catalogue (the configuration limb and a stated reason)? | `RS-01` (ITSO), `RS-548` |
| `RD-605` | The model list is the measured `response.models[].value` set, projected by allowlist; `R-OG-32.3`'s four example ids are recorded as unverified and are never offered | measured: 14 values, none of them `claude-haiku-5-5`/`claude-sonnet-5-5`/`claude-opus-5-5`/`claude-fable-5-2`; the clause says "when the account offers them" | — | `RS-549` |
| `RD-606` | The interface record is two nullable `attempts` columns — `interface` (`claude-stream-json`, `claude-acp`, `vibe-acp`, `codex-app-server`, legacy `not recorded`) and `model_resolved` — written inside the existing `record_context` transaction, rendered in the agent-and-model cell | `R-OG-32.2` asks for "the interface used" per attempt; the CLI reports the model it actually served in its own `init` event, which the requested literal cannot answer (`default` resolves to `claude-opus-5-5`) (`DB-1`, `DB-3`, `PD-05`) | — | `RS-555` |
| `RD-607` | The interrupt signals only the `Popen` handle the attempt spawned, through a `signal_child` seam in `orchestration/control.py`; no pid scan, no `taskkill /T`, no `killpg` | `agents/team_lead.md` rule 6 and `agents.py`'s read-only doctrine; the static scan keeps `SIGNAL_MODULES == {orchestration/control.py}` (`IT-05`) | — | — |
| `RD-608` | The step child gets an explicit environment allowlist (`HOME`, `USERPROFILE`, `APPDATA`, `PATH`, locale, temp) even without a sandbox row, and `ANTHROPIC_*`/`*KEY`/`*TOKEN`/`*SECRET` are dropped; a prompt beginning with `-` is refused before any child and the prompt is never persisted in `agents.command`/`agents.endpoint` | the operator's own sign-in lives in the profile, not in a forwarded token (`R-OG-32.4`); a prompt is one argv element, so a leading dash would be parsed as a flag (`IT-01`, `IT-03`) | — | `RS-552`, `RS-553` |
| `RD-609` | The transcript stores an allowlisted projection of each stream-json event; `SECRET_KEYS` stays the closed nine and no tenth key is minted | `credential_expires_at`, `account.email`, `stored_login_organization_uuid`, `rate_limit_event` and cost fields match no closed-set key and would otherwise be stored unredacted (`IT-04`) | — | — |
| `RD-610` | Verdicts are measured on the per-module loop (`~/.venvs/acpgen/bin/python3 -B -m unittest <module> < /dev/null`); the single-process Windows discover (`Ran 2146`, `FAILED (failures=3, errors=3, skipped=8)`) is a census, and its six red modules are named as inherited, never as this release's | `RD-600` already switched the reading interpreter for the same reason; the three errors are `WinError 32` temp-cleanup, the three failures are host probes | — | `RS-550`, `RS-556` |
| `RD-611` | The Part A `Component version` cell and `orchestration/__init__.py`'s `__version__` stay at `1.17.0`; the release moves the authority `Version` row to `v2.6.1` and the Part B derived row to `2.6.1` | `SS-3`: Part A is independent, no test equates it with the release, and v2.6.0 minted two requirements without a `v1.18`; moving it would need three more texts | Should the component reach `v1.18.0` for a third agent kind? | `RS-551` |
| `RD-612` | Both mirrors' version-history table keeps one row per release, gains the `v2.6.1` row, and its header is corrected from `Version` to `Component version` | `AGENTS.md` requires every file under `spec/` to declare a `Component version` row and never a `Version` row; the header today reads `Version` (`DOC-5`) | — | — |
| `RD-613` | The figure discipline is: the floor is quoted as the floor, no `Ran` claim is borrowed from another release, every digit in a carrier has a row that regenerates it, and the six inherited red modules are named outside the census table | four earlier runs refused for exactly this class (`F25`, `RV-16`, `RD-552`) | — | `RS-550` |
| `RD-614` | The design corpus gains the interface token inside the existing `choice-column` component; no component and no page is added | `COMPONENT_NAMES` and `AS_BUILT_PAGES` are compared by equality (`DOC-8`, `DOC-9`) | — | `RS-554` |
| `RD-615` | `bridge.launch` forwards one `--role ROLE:AGENT:MODEL` per recorded pair, and the per-role model field becomes a catalogue-fed list like the step's | v2.6.0 resolves `role_choices` and then drops them, and the role field is a bare text input, so `R-OG-32.1`'s "a role can name it" is unreachable from the window (`AR-10`, `PD-08`) | — | — |
| `RD-616` | `claude` joins `MODEL_ARGUMENT` and the role-pair capability is derived from it rather than restated; the two shipped rows that use `claude` as the incapable client are re-anchored to a kind in neither set | one capability must not be written twice (`AR-03`, `FE-03`) | — | — |
| `RD-617` | No new module under `orchestration/`: `class Claude` lives in `backends.py` | `DECLARED_COUNT = 24` and `contracts.py` compare the module set with the authority (`FE-05`, `SS-9`) | — | — |
| `RD-618` | The kind's availability, the card and the dispatch go through `bridge.spawnable_executable`, never `shutil.which` and never another kind's executable | measured: `agent_server_command("claude")` returns the codex argv today, and `shutil.which` never sees `~/.local/bin` (`PL-01`, `FE-04`) | — | — |
| `RD-619` | The catalogue sidecar for `claude` is written through `write_json_owner_only` with `version: 1`, and a failed read keeps the previous measurement | `R-A-62` and the `F14` class: a failed read must not replace a measurement (`DB-6`) | — | — |

## 2. Reservations opened by this step (`RS-548`…`RS-556`)

| ID | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-548` | No ACP adapter is installed on this host, so `R-OG-32.2`'s adapter limb is verified by stub alone | `itso` | An adapter appears on `PATH`, in `~/.local/bin` or in `~/.npm-global/bin` |
| `RS-549` | The measured catalogue (14 values) is one reading of one account, taken 2026-12-09 | `spec_specialist` | A second measurement, another account, or a CLI upgrade |
| `RS-550` | Three `WinError 32` temp-cleanup errors and three host-probe failures predate this release on the Windows driver | `tester` | A run fixes the cleanup or makes the probes hermetic; this release makes two of them hermetic in `W1` |
| `RS-551` | The Part A component version stays `1.17.0` while the console gains a third agent kind | `documentalist` | `v1.18` is ever minted, then all three declarations move together |
| `RS-552` | `cwd` is not an OS boundary: the child can still reach `~/.ssh` and `~/.claude` | `operator_delegate` | Any real confinement (container, namespace) is available |
| `RS-553` | The prompt travels as one argv element and is therefore visible in the OS process list for the duration of the turn | `developer` | `--input-format stream-json` is measured to accept a user message, or the child runs in a container |
| `RS-554` | No as-built page exists for `/runs/{id}`, and adding a tenth page would redden `AS_BUILT_PAGES` | `documentalist` | The as-built corpus is regenerated with the page and its index row |
| `RS-555` | `attempts.model_resolved` is only as good as the CLI's `init` event; an older CLI that omits it records NULL | `developer` | A CLI upgrade changes the event shape |
| `RS-556` | The full per-module gate loop has not been printed at the tested commit yet (three modules were measured individually) | `tester` | The tested commit's loop is printed and quoted in the task note |

## 3. Operator answers

No answer is required for this run to proceed: phase `dev`, so every row above
is a recorded choice, and each question is open for `prod` or for a later
release. Answers written into this file are binding.
