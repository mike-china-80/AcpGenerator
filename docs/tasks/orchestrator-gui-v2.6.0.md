# Task: orchestrator GUI v2.6.0

## User-visible changes

The [working specification](../../spec/orchestrator_gui.md) asks for a model
combo box fed by each agent's catalogue and an optional model per role
(R-OG-20.5 to R-OG-20.7), a task branch created before the first step of every new
request (R-OG-21), controls that work on every page, an automatic usage reading on
each load of the Providers page, and pages with no horizontal scrollbar (R-OG-22,
R-OG-17.1). The release version is `v2.6.0`. This run implements it on branch
`task/orchestrator-gui-v2.6.0`, base `c9d96be`, phase `dev`
(`agents/team_lead.md` rule 10: nothing blocks, so every open point is a
reservation in [`run-054582fed0fe-decisions.md`](run-054582fed0fe-decisions.md)).

## Governance landings

Three role profiles were rewritten on the operator's own authorisation of
2026-12-09, in one commit that **precedes this branch's base**: `3f29e34`
(`agents/product_designer.md`: runnable, measured results, the existing baseline
first, a generic-interface check; `agents/tester.md`: section 1b, a census of
every control and a paired plant; `agents/team_lead.md`: rule 6, the pre-check of
operator decisions is a gate). This release inherits them and writes neither file
(`F11`): the one profile change inside the range is `eafc0f4`, another client's
commit which rewrote `agents/tester.md`'s and `agents/dba_dwh_specialist.md`'s
Oracle sentence at 14:50, mid-run - recorded, not reverted (`RD-498`, `RS-433`),
and bounded by the row `tests/test_release_docs.ProfileOutOfScopeTests`.

## What this run delivers

Thirteen increments, in the operator's priority order, and the eleven findings the
review of the first attempt returned. Each increment is one commit on the branch
and states the clause it closes; the second attempt **fixes** what the review
measured rather than rewriting it, so `W0`, `W1a`…`W1c`, `W2`, `W3`, `W6`…`W9`
keep their behaviour and gain the evidence they lacked, and `W4`, `W5`, `W10` are
made to pass their own checks.

| # | Increment | Clause | State |
| --- | --- | --- | --- |
| `W0` | Control census in the suite | `R-OG-22.4` | delivered, and its three plants now run the census function itself (`F9`) |
| `W2` | The provider cards' controls act | `R-OG-22.1`, `22.2` | delivered, and every verb has an acceptance row (`test_web_provider_verbs`, `F5`) |
| `W3` | Wrapping and reflow | `R-OG-22.3` | delivered, the planted `nowrap` now going through the scan (`F9`) |
| `W4` | Automatic usage read | `R-OG-17.1` | delivered, and the per-provider form record is written (`F6`) |
| `W5` | Measured catalogue and combo box | `R-OG-20.5`, `R-A-62` | delivered: the posted value is refused at the launch (`F1`), the child's exit status is recorded (`F2`) and it is spawned by its absolute path (`F3`) |
| `W6` | A role's own pair, recorded and shown | `R-OG-20.7` | delivered |
| `W7` | The closed "Models per role" section | `R-OG-20.6` | delivered |
| `W9` | Stop never pending; every card explains itself | `R-OG-16.5`, `12.8` | delivered |
| `W8` | A task branch per request | `R-OG-21`, `R-A-61` | delivered: `git check-ref-format --branch` runs as the clause names it (`F4`), and the concurrency limb is two real creations |
| `W1a` | The authority write | `S1-50`…`S1-56`, `R-A-61`, `R-A-62` | delivered |
| `W1b` | Re-pin | the pin pair | delivered; `pins.verdict()` = `pinned` |
| `W1c` | The UTF-8 questions block | `R-A-24`, `S1-54` | delivered |
| `W10` | Carriers and the gate | this note, the release record, `CHANGELOG`, the register | delivered: the `v2.5.0` record is restored, this release's counts live in its own carriers and the floor is stated as the floor (`F7`, `F8`) |

## The findings of the first attempt, and the row that closes each

The review of this branch at `85eed1b` returned eleven defects, each one an
instance of a class the plan's own §9 names (`F1`…`F11` of
[the review](../plans/run-054582fed0fe-review.md)). None was a closed decision, an
advisory or a withheld verdict, so each is fixed here rather than accepted.

| Finding | Clause | The fix, and the row that proves it |
| --- | --- | --- |
| `F1` | `R-OG-20.5`, `D.19` | `bridge.launch` refuses a posted pair against the measured catalogue with `400` naming the model and no child and no run; `test_web_launch.LaunchSpawnTests` (three rows, one for a role pair, one unmeasured-catalogue control) |
| `F2` | `R-A-62` | the listing child's `returncode` is recorded as `exit_status`, and a non-zero exit writes no list and keeps the previous catalogue; `test_web_launch.ListingChildTests` |
| `F3` | `R-A-62` | the child is resolved to an absolute executable (regular file, no group/other write bit) and spawned by it; the same class, three rows and a `nt` skip for the POSIX mode limb |
| `F4` | `R-A-61` | `git check-ref-format --branch` runs before the fetch, the predicate refuses `task/a.`, `task/a//b` and `task/a/.b` before any child, and the concurrency row is two real creations over a store; `test_orchestration_task_branch` (four rows) |
| `F5` | `R-OG-22.1`, `22.2` | eighteen rows through `bridge.handle` asserting the request, the sidecar, the single `audit` row and the card, plus the service-absent sentence: `tests/test_web_provider_verbs.py` |
| `F6` | `R-OG-17.1` | the per-provider record of the three forms, measured here, one row per card, in this note and in the release document |
| `F7` | plan `W10` | the `v2.5.0` note and release record are restored byte for byte, this release's counts are the `v2.6.0` carriers, and `test_carrier_figures.ShippedRecordTests` reads both files back from `c9d96be` |
| `F8` | plan `W10` | the floor is `Ran 1959`, last measured at `v2.5.0`; this release's verdict is **owed**, stated as owed in both carriers and in the register - no borrowed `Ran` |
| `F9` | `R-OG-22.4` | the census is one function (`unbound_controls`), the plants are handed to it, `VERBS_BY_ROUTE` is compared with the route table both ways, and the planted `nowrap` runs the scan |
| `F10` | `R-OG-20.5` | the catalogue kind is checked against the closed set `backends.CATALOGUE_KINDS` on the read and the write path, with a planted `..\..\` kind answering `400` |
| `F11` | plan §1 | a row asserts both out-of-scope profiles are unchanged, with `eafc0f4` named as the recorded exception (`RD-498`): `test_release_docs.ProfileOutOfScopeTests` |

## Authority blob pin

| | `HEAD` | sha256 | lines |
| --- | --- | --- | --- |
| Earlier pin | `9d3c7fb` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` | 4702 |
| The `S1-49` pin | `1264d59` | `6bb59f0ad9bcd112d4c2e3d49e4a47c17d3a8933d11c2d72a2e1a20649a60bf4` | 4709 |
| This release's write (`S1-50`…`S1-56`) | `2bdbf77` | `9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116` | 4993 |
| This release's pin (`W1b`) | `orchestration/pins.py` names `2bdbf77` and the blob above | — | — |

The blob differs from the `S1-49` pin, so the specification gate and the ITSO
verdict are owed at the new blob before the next landing; no earlier verdict
carries over to it. The pin was measured with `git show 2bdbf77:old_spec/
acpgen_and_monitor.spec | sha256sum` and `| wc -l`, on the committed text and
never on the disk.

## The census of this run

This host is Linux over 9p with CPython **3.14.10**, no `pytest` and no Oracle
driver, and mode bits that read `777` whatever a file says. The discover-level
reading of this worktree is **a census, never a verdict** (`RD-481`, `RS-400`);
the verdict is the gate interpreter's, and it is **owed** for this release.

**What this table covers** (`RD-514`, closing `RS-436`): the modules the `v2.5.0`
census read, plus the one this release adds (`test_web_provider_verbs`). It is not
the whole tree - `tests/` carries **73** modules, and the 28 this table does not
name are the acpgen and host families, whose readings belong to the whole-suite
discovery recorded in [the register](run-054582fed0fe-decisions.md)'s §14 - so no
row here claims to be the tree's.

Per module, one process each (`python3 -m unittest tests.<module> < /dev/null`),
because a discover-level number answers one figure for two different causes.
**Every counted row below is regenerated by a row of its own**
(`tests/test_carrier_figures.CensusTableFigureTests`, `RV-5`): it parses each
``| `test_x` | N OK |`` row and compares `N` with the module's own `def test_`
census, so a changed digit reddens instead of drifting.

### The 3.14.10 census

| Module | reading | Cause | Id |
| --- | --- | --- | --- |
| `test_acpgen_hub_uniqueness` | 29 OK | collects and passes | n/a |
| `test_acpgen_snapshot` | 24 OK | collects and passes | n/a |
| `test_carrier_figures` | 36 OK | collects and passes; `+3` for the restored-record rows (`F7`) | n/a |
| `test_design_asbuilt` | 31 OK | collects and passes | n/a |
| `test_design_checklist` | 52 OK | collects and passes | n/a |
| `test_orchestration_choices` | 31 OK | collects and passes | n/a |
| `test_orchestration_component_version` | 20 OK | collects and passes | n/a |
| `test_orchestration_delivery` | 11 OK | collects and passes standalone at this head | n/a |
| `test_orchestration_delivery_stale` | 2 OK | collects and passes | n/a |
| `test_orchestration_dev_force` | 4 OK | collects and passes | n/a |
| `test_orchestration_heartbeat` | 5 OK | collects and passes | n/a |
| `test_orchestration_increments` | 4 OK | collects and passes | n/a |
| `test_orchestration_lessons` | 3 OK | collects and passes | n/a |
| `test_orchestration_module_manifest` | 7 OK | collects and passes | n/a |
| `test_orchestration_monitor_follow` | 8 OK | collects and passes | n/a |
| `test_orchestration_monitoring_gui` | 6 OK | collects and passes | n/a |
| `test_orchestration_no_stdin` | 7 OK | collects and passes | n/a |
| `test_orchestration_phase` | 32 OK | collects and passes | n/a |
| `test_orchestration_phase_migration` | 20 OK | collects and passes | n/a |
| `test_orchestration_plan_file` | 4 OK | collects and passes | n/a |
| `test_orchestration_questions` | 45 OK | collects and passes | n/a |
| `test_orchestration_redaction` | 42 OK | collects and passes | n/a |
| `test_orchestration_state` | 17 OK | collects and passes | n/a |
| `test_orchestration_task_branch` | 26 OK | `+4` for `R-A-61`'s child and its two-creation row (`F4`) | n/a |
| `test_orchestration_transcripts` | 63 OK | collects and passes | n/a |
| `test_release_docs` | 24 OK | `+3` for the out-of-scope profile rows (`F11`) | n/a |
| `test_spec_authority` | 6 OK | collects and passes | n/a |
| `test_spec_blob_pin` | 23 OK | collects and passes | n/a |
| `test_spec_truthup` | 44 OK | collects and passes | n/a |
| `test_v250_floor` | 3 OK | collects and passes | n/a |
| `test_web_choices` | 7 OK | collects and passes | n/a |
| `test_web_controls` | 19 OK | `+6` for the one census function and its plants (`F9`) | n/a |
| `test_web_hygiene` | 48 OK | collects and passes; the planted `nowrap` now runs the scan (`F9`) | n/a |
| `test_web_launch` | 45 OK | `+11` for `R-OG-20.5`'s posted value and `R-A-62`'s child (`F1`…`F3`, `F10`) | n/a |
| `test_web_limbs` | 14 OK | collects and passes | n/a |
| `test_web_pages` | 39 OK | collects and passes | n/a |
| `test_web_profiles` | 24 OK | collects and passes | n/a |
| `test_web_provider_verbs` | 18 OK | the census of `R-OG-22.1`'s verbs, added by this attempt (`F5`) | n/a |
| `test_web_providers` | 34 OK | collects and passes | n/a |
| `test_web_read_api` | 45 OK | `+1` for the served `400` on a catalogue kind (`F10`) | n/a |
| `test_web_reader` | 26 OK | collects and passes | n/a |
| `test_web_routes` | 34 OK | collects and passes | n/a |
| `test_web_themes` | 12 OK | collects and passes | n/a |
| `test_web_transcript` | 32 OK | collects and passes | n/a |
| `test_web_usage` | 51 OK | collects and passes | n/a |

The **floor** is `Ran 1959`, `OK (skipped=6)`: the reading the `v2.5.0` gate printed
on the Windows gate interpreter (CPython 3.14.10, `C:\` NTFS). **This release's
verdict at that interpreter is owed** - it has not been read there, and this
document borrows no figure for it (`F8`, `RD-495`, `RS-409`). The floor module
carries the figure as `FLOOR = contracts.SUITE_FLOOR` beside
`self.assertEqual(FLOOR, 1959, "the floor is the release's own count")` - quoted
by its declarations rather than by a line number (`RV-9`).

This worktree is Linux over 9p with CPython 3.14.10, no `pytest` and no Oracle
driver: its discover-level reading is **a census, never a verdict** (`RD-481`,
`RS-400`), and the reading is recorded in this run's register
([`run-054582fed0fe-decisions.md`](run-054582fed0fe-decisions.md)) rather than
stated here as a release figure.

## Known limitations

- The rendering at 320, 768 and 1280 px is **not measured** here: `R-OG-22.3`'s
  rendering limb is the operator's hands-on preview (`RD-468`, `RS-390`), and the
  suite asserts only that no stylesheet rule forbids the wrapping that preview
  would look for.
- Six of the seven agents have no listing command on this host, so their model
  catalogue is read from the configuration file or states its reason (`RS-391`).
- Per-role model choice is **conveyed**, not enforced: the console spawns one
  agent per attempt, and no installed client runs a subagent on another model
  (`RS-382`).
- The usage read writes one sidecar on a page load: a read with one declared
  cache (`RS-383`), owned by the ITSO.
- The release's own verdict at the gate interpreter is **owed**: the floor stays
  `Ran 1959`, the reading `v2.5.0` printed there, because this host's own reading
  is a census and a floor raised to it would publish a count the gate never
  printed (`RD-495`, `RS-409`, `F8`). The carrier literals now name **this**
  release's note and record (`RD-505`), and the `v2.5.0` pair is restored to the
  figures it was published with.
- The checkout-scoped lock the plan of `R-OG-21` named is the console's own
  "another run is running" refusal, not a file held for the run's life
  (`RD-492`, `RS-410`), and a launch outside a git repository records no branch
  (`RD-491`, `RS-411`).
- Part D's `D.22`/`D.23` state the boundary of `R-OG-18`/`R-OG-19` instead of
  transcribing them, so those sections still live in the working text only
  (`RD-496`, `RS-413`).
- The ITSO verdict is **owed** at the `S1-50`…`S1-56` blob (`2bdbf77`,
  `9e9abeb0…190116`, 4993 lines): the `S1-48` verdict does not carry over
  (`RS-414`).
- The provider verbs are asserted against the stub service and the rendered card,
  never against a browser (`RS-412`).
- The three usage forms gave no value for any of the seven providers on this host,
  so no card draws a gauge (`RD-512`, `RS-444`).
- `PROVIDER_MODEL_COMMANDS` still carries seven rows: six name subcommands no
  installed client documents here, and "Test" answers their state rather than a
  count (`RD-513`, `RS-441`).

## The three usage forms, measured per provider (`R-OG-17.1`, `F6`)

One row per card, whether or not the provider is installed. Source 1 is the
provider's own status command, source 2 the data its CLI keeps on this machine,
source 3 its documented interface; measured on 2026-12-09 with the service's own
predicates (`bridge.cli_reading`, `bridge.disk_reading`, `views_json.detect_cli`).
**No provider CLI was executed for this table**: the status command of
`anthropic` is a billable turn (`RS-384`, `IT-05`) and the other six are
subcommands no installed client documents here, so running them would spend or
invent (`RD-512`).

| Provider | CLI found | Source 1: status command | Source 2: data on this machine | Source 3: interface | The form that worked |
| --- | --- | --- | --- | --- | --- |
| Anthropic (Claude Code) | `~/.local/bin/claude` | not run: `claude -p /usage` is a billable turn | `~/.claude/usage.json` absent | declined at load | none; the card states its reason, draws no gauge |
| Google (Antigravity) | `~/.local/bin/agy` | not run: `agy --usage` is undocumented here | `~/.antigravity/usage.json` absent | declined at load | none |
| OpenAI (Codex) | `~/.local/bin/codex` | `unverified`: `codex usage` is no documented subcommand here | `~/.codex/usage.json` absent | declined at load | none |
| Mistral (Vibe) | `~/.local/bin/vibe` | `unverified`: `vibe usage` is no documented subcommand here | `~/.vibe/usage.json` absent | declined at load | none |
| OpenRouter (OpenCode) | `~/.nvm/versions/…/bin/opencode` | `unverified`: `opencode usage` is no documented subcommand here | `~/.local/share/opencode/usage.json` absent | declined at load | none |
| Qwen Code | `~/.nvm/versions/…/bin/qwen` | `unverified`: `qwen usage` is no documented subcommand here | `~/.qwen/usage.json` absent | declined at load | none |
| Kimi Code | `~/.nvm/versions/…/bin/kimi` | `unverified`: `kimi usage` is no documented subcommand here | `~/.kimi/usage.json` absent | declined at load | none |

The card renders the source that answered and its time (`R-OG-12.4`); with no
source it states the reason and draws no gauge (`R-OG-17.3`). That is the state
of this host, recorded rather than papered over, and the reopen condition of
`RS-444`.

## The commits of this release

| Increment | Commit | What it closes |
| --- | --- | --- |
| `W0`…`W9` (first attempt) | `8c7d2d0`…`6fdb8a1` | the census, the controls, the wrapping, the usage read, the catalogue, the role pair, the closed section, the stop and the cards |
| `W1c` | `4300a75` | `R-A-24`'s four UTF-8 and display-column limbs |
| `W8` | `e0f4ba9` | `R-OG-21.1`…`21.3`, `R-A-61`, the `runs` branch group |
| `W1a` | `2bdbf77` | `S1-50`…`S1-56`, `R-A-61`, `R-A-62`, Part D's `D.17`…`D.23` |
| `W1b` | `fcd8cc5` | the pin at the new blob |
| `W10` | `85eed1b` | this note, the register, `docs/releases/v2.6.0.md`, `CHANGELOG` |
| `W4`, `W5`, `W10` re-delivered (second attempt) | this commit | `F1`…`F11` of the review, each with its row; the restored `v2.5.0` record; this note's census, findings and usage tables |
