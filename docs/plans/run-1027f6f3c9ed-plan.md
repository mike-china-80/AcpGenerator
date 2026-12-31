# Plan of run 1027f6f3c9ed

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

pour version 2.9.9 je veux que tu reprennes améliores ce que https://github.com/Marescaa/wavemascot/forks fait mieu que nous 

corriges aussi 
"Usage of the agents
vibe The provider's CLI reported no usage percentage and no other source gave a value." /usage est maintenant disponible en vibe

## Plan

I'll start by reading the draft plan and its Reconnaissance section, plus the repo instructions.The draft plan is already a revised plan from a prior pass. Let me check the run's recorded context — decisions file, contributions, and the team_lead rules — before reviewing.One command was denied; let me retry the repo state checks separately.The decisions file already records the prior Q&A. Now let me read the team_lead role profile and check the subagent tooling available for dispatching the Project Lead review.The `cd` prefix seems to trigger the denial. Let me use absolute paths instead.Single piped commands work; chained commands get denied. I'll keep to one pipe per call.grep works; sed is denied. I'll use read_file for spec sections.Small indexing bug on my side — fixing and re-running the validation.The team_lead review subagent is spawned. Waiting for its report.Plan-review complete: the team_lead subagent verdict is **approve with no required edits** — R-OG-81.2 passes, every Reconnaissance claim verified against the tree, UX/UI contributions match scope, and the plan is consistent with the recorded decisions. This step is read-only, so no file was modified and there is nothing to commit (git is denied in this environment). Below is the complete revised plan, which the console saves as the run's plan file.

---

# Plan of run 1027f6f3c9ed — revised at plan-review (read-only, phase `dev`)

**Run:** v2.9.9 on branch `task/v2.9.9`, repo `/mnt/c/DEV/AcpGenerator`. **Phase:** `dev` — per `agents/team_lead.md` rule 10 nothing blocks; open decisions and reservations are recorded here and in `docs/tasks/run-1027f6f3c9ed-decisions.md`.

**Plan-review outcome:** the draft plan was reviewed read-only with the Project Lead (team_lead, `agents/team_lead.md`) via a primary-thread subagent (nested delegation unavailable — only the generic `explore` config exists). Verdict: **approve, no required edits**. R-OG-81.2 structural validation PASS (one `acp-tasks` block, 6 tasks with id/depends_on/files, every increment prose headed by its task id, shared serial files named); all Reconnaissance claims independently verified against the tree (version row `v2.9.8` at EN `:123`/FR `:134`, 2725/2814 lines, pins `3a0729ca…`/`0472c905…` at `pins.py:42/:46`, `bridge.py` and `views_json.py` line references all exact, `LAUNCH_ENV_KEYS` at `:222`); UX/UI contributions confirmed to match the task scope; reconciliation with the decisions file consistent. No file was modified; the working tree is clean.

## Request

pour version 2.9.9 je veux que tu reprennes améliores ce que https://github.com/Marescaa/wavemascot/forks fait mieu que nous

corriges aussi
"Usage of the agents
vibe The provider's CLI reported no usage percentage and no other source gave a value." /usage est maintenant disponible en vibe

## Plan

**Scope in one paragraph.** Two limbs. (1) *Fork-inspired improvements* (WaveMascot forks do better than the console: proactive attention alerts with action buttons, per-event screen/sound notification settings, full command shown before approving, persona styles): port the **attention alert banner** on polled pages when a run's open-question count rises, the **per-event Alerts card** (screen/sound toggles per event), and keep the existing full-operand confirmation dialog as the "full command before approving" analog; **decline** mascot personas (persona ≡ the existing header theme picker, per `docs/design/brief.md` "no decoration that carries no information") and **decline** Telegram-style remote Allow/Deny (non-loopback egress is refused, `REFUSAL_EGRESS` `bridge.py:203`; the hub stays GET/HEAD-only, R-OG-10.7). (2) *The Vibe `/usage` fix*: read the `mistral`/Vibe provider's usage from the Vibe CLI's `/usage` first (measured form), keep the `vibe-app-server` JSON-RPC `account/read` as in-source fallback, and reword `REFUSAL_NO_READING` (`bridge.py:204`) so a client whose CLI now reports usage is never answered "reported no usage percentage".

## Reconnaissance

Spec clauses (file + heading), files and functions the request touches, and the facts later steps need — so no later step re-explores:

- `spec/orchestrator_gui.md` (and mirror `spec/orchestrator_gui.fr.md`, blob-pinned pair, `orchestration/pins.py` `PINS`/`PINNED_COMMIT`; current blobs sha256 `3a0729ca…`/2725 lines EN, `0472c905…`/2814 lines FR, equal to the pins): version table first row `v2.9.8` (`:123`, EN / `:134` FR) — the `v2.9.9` row goes above it in **both** mirrors (R-OG-25 pair rule); R-OG-12.4/12.5 (usage gauges, `:528-535`); R-OG-17.1/17.3 (CLI-first source order, `:686-709`); R-OG-36.6 (launch agent usage line, `:1444-1453`); R-OG-52.1-52.6 (`:1807-1826`, **R-OG-52.3 already says Vibe is read from "its own CLI or app server"** and "the run records the measured form"); R-OG-6.2 / R-OG-10.5 / R-OG-10.7 (`:375-378`, `:468-479` — hub read-only, no token, masked logs); R-OG-55/56 (`:1863-1889` — Questions page, answers via write service); R-OG-18 (theme picker, persistence pattern); R-OG-22.1/22.4 (controls act or disabled-with-reason; census); R-OG-81/81.2 (plan `acp-tasks` block, `:2517-2530`) and R-OG-90 (`:2702-2710` — no task owns a file the console does not merge — **`orchestration/pins.py` is never a declared task file**; the pin update lands in its own commit outside declared tasks); R-OG-89.1 (`:2690-2699` — usage never empty, one function both pages call).
- Code: `orchestration/bridge.py:204` `REFUSAL_NO_READING` (used `:2145`, `:2251`); `:229-246` `VIBE_APP_SERVER` (`:230`), `PROVIDER_STATUS_COMMANDS["mistral"] = (VIBE_APP_SERVER,)` (`:241-245`) and the now-outdated comment that vibe has no usage subcommand (`:239`); `:1494-1504` `PROVIDER_PARSERS`; `:1615` `parse_vibe` (app-server form); `:1765` `_rpc_reading`; `:2058` `cli_reading`; `:2093` `usage_reading` (CLI → disk `~/.vibe/usage.json` → interface); `probe_usage` `:2213+` (30 s throttle `USAGE_INTERVAL_SECONDS` `:339`, stamp-only on no-value); `write_json_owner_only` `:2156-2176` (0700/0600 sidecars); `LAUNCH_ENV_KEYS` `:222`, `STATUS_TIMEOUT_SECONDS` `:380` (10.0), `RPC_TIMEOUT_SECONDS = 15.0` `:1515`, `REFUSAL_EGRESS` `:203`.
- Web: `orchestration/web/views_json.py:1527` `AGENT_PROVIDER` (vibe→mistral), `:1533-1535` `NO_USAGE_REASON`/`NO_USAGE_CLIENTS`/`UNREADABLE_USAGE`, `:1538-1572` `usage_reason`/`usage_state` (the one function both pages call), `:468-500` `state_urgency`/`is_waiting`; `orchestration/web/server.py` `ROUTE_TABLE` `:86-127` (hub GET/HEAD-only `:116-118`), `CSP_LITERAL` `:52-56`, usage sentence slots `:2562`/`:2622`/`:2997`, nav badge `:606-608`, theme block `:467-500`, run row `:4130-4160`; `orchestration/web/assets/app.js` (poll `:690`, `patchRunExtras` `:305-341`, theme persistence `:2271-2312`, usage redraw `:1206-1351`, confirm dialog `:1069-1168`), `app.css`, `index.html` (`{{THEME}}`).
- Tests: `tests/test_provider_forms.py:162`, `tests/test_usage_state.py:42`, `tests/test_web_usage.py:256` assert `bridge.REFUSAL_NO_READING`; fixtures `tests/fixtures/usage/vibe_*.json` (app-server forms only — **no CLI `/usage` fixture exists yet**); `tests/test_web_controls.py` (closed census, `CONTROL_ALLOWLIST = {}`); plant/redden pattern throughout.
- External fact (web-verified at plan-review): WaveMascot forks add Telegram Allow/Deny and per-event alert toggles (screen/sound/Telegram switches per event), mascot persona styles, and a Dynamic Island attention display; upstream already has per-event settings and five mascot styles. The console ports the attention banner and the per-event Alerts card; Telegram and mascots are declined as above.

## Lessons from earlier reviews

Records, not instructions — each class of error that applies to this request, with the rule and the acceptance check that prevents it from the first increment:

1. **Carrier sentences drifting from the tree** (RV-5/6/7, RV-15/16/17, RG-62/63). Rule: every operator-facing sentence lives in one constant/function and is asserted by a served-surface test with a paired plant. Check: a literal sweep over `tests/` plus `assertNotIn(old_sentence, served_body)` on `/providers` and `/launch` for a reporting client; a planted second wording reddens.
2. **Missing served-surface tests** (run 54c9b6d78d59, finding B2). Rule: every new control, state or banner has a served-markup assertion and a census row in the same commit. Check: `tests/test_web_controls.py` census reddens on any handler-less control; banner presence/absence asserted on seeded stores both ways.
3. **Contradictory test records** (run 54c9b6d78d59, B1: "179 OK" vs "not run"). Rule: every figure quoted in a task note is regenerated by a test row; anything not executable is named "not run" with the reason. Check: the v2.9.9 task notes cite only test-regenerated counts.
4. **Assuming an unmeasured CLI form** (ITSO A4: a wrong argv could read `/usage` as a prompt, call a model and spend allowance). Rule: measure `vibe /usage < /dev/null` on the host first, store the raw capture as the fixture, and record the measured form in the task note (R-OG-52.3). Check: a stub-spawn test asserts the exact argv, `stdin=DEVNULL`, and that only status text is parsed.
5. **Plan hygiene** (R-OG-81.2, R-OG-90): this plan declares exactly one `acp-tasks` block below and never assigns `orchestration/pins.py` to a task; the spec pair is re-pinned in its own commit after the spec write, with sha256/line counts of both mirrors recorded before and after.
6. **Spec pair divergence** (R-OG-25): the EN and FR mirrors are written in the same landing with the same first row; any write to either voids the blob verdicts until re-pinned and re-reviewed.

## Consultations and role summary (dev wave — only touched roles consulted, one subagent each, via primary-thread dispatch; nested delegation unavailable, only the generic `explore` config exists)

| Role | Input (Markdown report received) |
| --- | --- |
| analyst | FR-A-01..06 mapped fork capabilities onto the console within R-OG-6.2/10.7/56 constraints; FR-B-01..07 for the Vibe `/usage` read; 8 multiple-choice open questions with recommendations. |
| architect | New `vibe_cli` parser form + CLI-first/app-server-fallback inside `SOURCE_CLI`; zero new routes for the GUI features (server-rendered chrome + browser-local or sidecar state); file-ownership table. |
| spec_specialist | Draft normative wording for amended R-OG-52.3 / R-OG-89.1 and new sections 92-94 (R-OG-92/93/94); v2.9.9 version rows for both mirrors; blob-pin before/after measurements. |
| developer | Exact edit list for `bridge.py` (constant, status-command row, parser form, dispatch); measured-form caveat; 4-task file-ownership proposal with parallelization analysis. |
| tester | AC-a1..a6 (parser fixtures, one-function-both-pages, old sentence never shown for a reporting client, three test sites coherent, ollama unchanged, spawn discipline) and AC-b1..b5 for the new surfaces, all with reddening plants. |
| itso | No confirmed vulnerability; reservations A4 (measured argv, no model call), B1 (hub stays GET-only, no token), C1/C2 (owner-only sidecar, masking + `textsafe` folding of stored strings); §1 vuln-intel owed at the synced-commit review. |
| documentalist | Task-note per implementation task, `docs/releases/v2.9.9.md` structure, CHANGELOG `## [Unreleased]` categories, blob-pin recording duties, EN/FR wording of the corrected sentence. |
| ux_analyst (wave 1) | Flow tables with counts, state inventories, friction logs for both limbs; flow contract handed to the UI Designer; recommendation to skip mascots and map persona→theme. Contribution matches the task scope (confirmed at plan-review). |
| ui_designer (wave 2, consumed the flow contract) | Visual/component contract: five usage states on both surfaces, banner component spec (placement, dismiss, announce via `#live`, ≤250 ms motion), Alerts card (4 events × screen/sound, `aria-pressed` toggles), persona declined (persona = theme picker), CSP-safe WebAudio sound, WCAG 2.2 AA + five reference sizes, census/journey guards. Contribution matches the task scope (confirmed at plan-review). |
| dba_dwh_specialist | **No impact** (recorded without a subagent, per the dev-phase rule): the request changes no store schema and no pipeline — usage readings are owner-only JSON sidecars under `<root>/usage/`, written via `write_json_owner_only`; `state.sqlite3` is untouched. |
| team_lead | Draft plan reviewed read-only at plan-review via one primary-thread subagent (this step): verdict **approve, no required edits** — R-OG-81.2 validation PASS, Reconnaissance claims independently verified PASS, UX/UI scope match PASS, decisions-file reconciliation consistent, rule 6 `auto` recording of the declines confirmed, `LAUNCH_ENV_KEYS` `:222` confirmed. |

## Material decisions (most prudent reversible option taken in `dev`; recorded for the operator)

1. Vibe usage source order: `vibe` CLI `/usage` first (measured non-interactive form), `vibe-app-server account/read` fallback inside `SOURCE_CLI`, disk third, interface on confirmed click only. Reason: R-OG-17.1 CLI-first order and R-OG-52.3 "CLI or app server"; protects older Vibe installs.
2. `REFUSAL_NO_READING` reworded to a sentence that no longer asserts the CLI reported nothing (e.g. "No source gave a usage value for this provider."), reserved for the genuine all-sources-empty case; one sentence on both pages via `usage_state` (R-OG-89.1).
3. Fork scope: attention banner + per-event Alerts card + existing full-operand confirmation. **Auto-resolved per team_lead rule 6** (recorded `auto`, determining rules cited): mascots/personas declined (rule 3, UX Analyst + UI Designer recommendation endorsed; persona ≡ theme picker per `docs/design/brief.md`); Telegram/remote Allow-Deny declined (`REFUSAL_EGRESS` `bridge.py:203`, R-OG-10.7 hub GET/HEAD-only, R-OG-6.2 — an active rule determines the answer, so it is not posed to the operator).
4. Alert preferences persist as one owner-only JSON sidecar under the console root via the write service (`write_json_owner_only`), served read-only — not `localStorage` (the tester/ITSO "honoured at event" argument wins) and never `~/.vibe/`.
5. No new served mutating route for answering; the hub stays GET/HEAD-only (R-OG-6.2/10.7).

## Required-role gaps

None blocking in `dev`. `dba_dwh_specialist` recorded as no-impact. The ITSO §1 vulnerability-intelligence consultation has no dependency delta to match yet and is owed at the integration review of the synced commit (reservation, does not block in `dev`). The exact measured form of `vibe /usage` must be captured on the host at the start of T1 (unverified in this read-only step).

## Increments, order and ownership

```acp-tasks
[
  {
    "id": "T0-spec-v2.9.9",
    "depends_on": [],
    "files": ["spec/orchestrator_gui.md", "spec/orchestrator_gui.fr.md"]
  },
  {
    "id": "T1-usage-vibe-cli",
    "depends_on": ["T0-spec-v2.9.9"],
    "files": ["orchestration/bridge.py", "tests/fixtures/usage/vibe_usage_cli.txt", "tests/test_provider_forms.py", "tests/test_usage_state.py", "tests/test_web_usage.py"]
  },
  {
    "id": "T2-usage-web-sentence",
    "depends_on": ["T1-usage-vibe-cli"],
    "files": ["orchestration/web/views_json.py", "orchestration/web/server.py", "tests/test_web_usage_page.py", "tests/test_web_gauges.py"]
  },
  {
    "id": "T3-attention-banner",
    "depends_on": ["T0-spec-v2.9.9"],
    "files": ["orchestration/web/assets/app.js", "orchestration/web/assets/app.css", "orchestration/web/assets/index.html", "tests/test_web_attention.py", "tests/test_web_journeys.py"]
  },
  {
    "id": "T4-alerts-card",
    "depends_on": ["T2-usage-web-sentence"],
    "files": ["orchestration/web/server.py", "orchestration/web/views_json.py", "orchestration/web/document.py", "tests/test_web_controls.py", "tests/test_web_notifications.py", "tests/test_web_themes.py", "tests/test_web_visual.py"]
  },
  {
    "id": "T5-docs-v2.9.9",
    "depends_on": ["T1-usage-vibe-cli", "T2-usage-web-sentence", "T3-attention-banner", "T4-alerts-card"],
    "files": ["docs/tasks/v2.9.9-spec.md", "docs/tasks/v2.9.9-usage-vibe.md", "docs/tasks/v2.9.9-attention.md", "docs/tasks/v2.9.9-alerts.md", "docs/tasks/v2.9.9.md", "docs/releases/v2.9.9.md", "CHANGELOG.md", "docs/design/visual-refresh.md", "docs/design/journeys.json"]
  }
]
```

### T0-spec-v2.9.9 — the spec pair and the blob pin
The spec_specialist writes, in one landing on both mirrors: the `v2.9.9` version row above `v2.9.8`; amended R-OG-52.3 (Vibe read from the CLI `/usage` in its measured form first, app server as fallback, measured form recorded); amended R-OG-89.1 (a provider whose CLI reports usage is never answered the no-usage refusal; the refusal sentence is reserved for the all-sources-empty case and reworded); new sections for the attention banner and the per-event Alerts card (draft R-OG-92/93 wording from the spec_specialist report). Before the write it records `git rev-parse HEAD` and sha256/line count of both files (current: `3a0729ca…`/2725, `0472c905…`/2814 — equal to the pins); after the write it re-measures, and the `PINS`/`PINNED_COMMIT` update in `orchestration/pins.py` goes in its own commit **outside the declared task files** (R-OG-90); the spec gate is re-run and verdicts re-issued at the new blobs. Acceptance: `tests/test_spec_blob_pin.py` and `test_spec_truthup.py` green at the new blobs; both mirrors carry the identical first row.

### T1-usage-vibe-cli — the Vibe `/usage` probe (parallel-safe with T3)
First act: measure `vibe /usage < /dev/null` on the host (raw bytes, exit code, installed CLI version) and store the capture as `tests/fixtures/usage/vibe_usage_cli.txt`. Then in `bridge.py`: change `PROVIDER_STATUS_COMMANDS["mistral"]` to the measured CLI argv (executable from `views_json.PROVIDER_EXECUTABLES["mistral"]`, one literal, F18 rule), add a `vibe_cli` parser form with `parse_vibe_usage` next to `parse_vibe`, route it in `cli_reading` through the existing `_cli_child` with fallback to `_rpc_reading` inside `SOURCE_CLI`, and reword `REFUSAL_NO_READING`. Acceptance (tester AC-a1/a3/a4/a6): the fixture parses to windows; a silent CLI stub falls back to the RPC stub; all-sources-empty still yields the refusal constant at the three test sites; `assertNotIn(REFUSAL_NO_READING, served_body)` for a reporting client; stub asserts exact argv + `stdin=DEVNULL`; page loads spawn at most once per 30 s. No reading-schema change (`READING_VERSION` untouched).

### T2-usage-web-sentence — one sentence on both served pages (after T1)
Land the reworded reason through `views_json.usage_reason`/`usage_state` (the single function both pages call) and verify the slots at `server.py:2562`/`:2622`/`:2997`; literal-grep that no served template or asset still carries the old sentence. Acceptance (AC-a2/a5): served `/providers` card and `/launch` agent line carry byte-identical sentences for every state; ollama's distinct no-usage sentence unchanged; a plant that inlines a second sentence on one page reddens the equality test.

### T3-attention-banner — the fork's "needs you" alert (parallel with T1/T2; assets only)
Client-side banner on the polled routes when the open-question count rises 0→N: "Run `<id>` waits for your answer — N open question(s)." + Answer link + session-scoped Dismiss; announced once via the existing `#live` region; WebAudio two-tone sound gated by the Alerts toggles; `data-attention` chip on run rows fed by the poll. Acceptance (AC-b1, UI contract §8): banner hidden at 0, shown on 0→N, dismissed stays hidden until the next change, auto-hides on N→0; journey counts in `tests/test_web_journeys.py` do not rise; plants both ways redden.

### T4-alerts-card — per-event screen/sound preferences (after T2, shares `server.py`/`views_json.py`)
The Alerts card (4 event types × Screen/Sound, `aria-pressed` toggle buttons), each toggle acting through the write service to the owner-only sidecar or disabled with its reason; census `EXPECTED` rows updated in the same commit; contrast pairs declared for all ten themes. Acceptance (AC-b2/b3/b5, UI contract §8): toggles persist and are honoured (a stub event with sound off emits nothing); any handler-less control reddens `test_web_controls.py`; mode test 0600/0700 on the sidecar; control-char/bidi fixture renders as `?`; `CSP_LITERAL` byte-identical, no new asset.

### T5-docs-v2.9.9 — task notes, release doc, changelog (last)
One note per task with user-visible changes, how to try, verification evidence (test-regenerated figures only; "not run" named with reason), known limitations; `docs/releases/v2.9.9.md` with usage guidance, Mermaid, verification results, known limitations (mascots and Telegram deliberately not ported, with reasons); CHANGELOG `## [Unreleased]` entries under versioned category subheadings; the spec note carries the blob-pin table. Acceptance: every note exists with all sections, repo-relative links, synthetic examples only, and agrees with the run decisions file.

## Shared files that force serial work

- `orchestration/web/server.py` — owned by **T2-usage-web-sentence** and **T4-alerts-card** → T4 waits for T2.
- `orchestration/web/views_json.py` — owned by **T2-usage-web-sentence** and **T4-alerts-card** → same constraint.
- `tests/test_web_usage.py`, `tests/test_usage_state.py`, `tests/test_provider_forms.py` — owned solely by **T1-usage-vibe-cli**; any other usage assertion must land on T1's branch.
- The spec pair `spec/orchestrator_gui.md` / `spec/orchestrator_gui.fr.md` — owned solely by **T0-spec-v2.9.9**; `orchestration/pins.py` is console-owned and never declared (R-OG-90).

Parallel-safe pairs: T1 ∥ T3 (disjoint files); T0 precedes both. T2 after T1; T4 after T2; T5 after all. This run delivers all six increments, one after another, in dependency order.
