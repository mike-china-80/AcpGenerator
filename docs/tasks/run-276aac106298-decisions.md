
## Questions to the Project Lead: plan

- Question: D1: which Windows variables the delivery git child receives
  Answer: USERPROFILE, TEMP, TMP on Windows always; LOCALAPPDATA/APPDATA/ProgramData only if the one-by-one measurement proves GCM needs them; delivery-only in delivery.py, LAUNCH_ENV_KEYS untouched (confirmed, team_lead)
- Question: D2: exact state wording for a completed run whose delivery failed
  Answer: 'completed, delivery failed' on list and run page via the single run_state decision point, spec amendment reconciles the single-word rule (confirmed)
- Question: D3: how the run page shows the waiting commit
  Answer: Persist it additively as runs.delivery_waiting_commit in the delivery-failure transaction (confirmed)
- Question: D4: retry command ambiguity for project runs (deliver has no --project)
  Answer: Keep the command unchanged; record the limitation; the run page shows the command with its working directory (confirmed with mitigation)
- Question: D5: time source for whole-run and parallel playback
  Answer: Record started/finished on delegations and tasks (additive columns) - required, attempt-level timing cannot separate parallel turns (confirmed)
- Question: D6: /map while a run is live
  Answer: Static snapshot plus always-visible 'reload to refresh' wording (confirmed)
- Question: D7: 'show all' threshold
  Answer: Confirmation dialog when the attempt holds more than 200 messages (confirmed)
- Question: D8: playback scope of the 2D map and list
  Answer: Same whole-run playback, both stay authoritative (confirmed, per the request)
- Question: D9: project label placement
  Answer: Inside the Run cell of the Runs list plus a 'Project:' line on the run page with three honest cases (confirmed)
- Question: D10: pagination unit and JSON compatibility
  Answer: 50 JSONL records per page, per-message anchor = global record ordinal, whole-text JSON shape kept for the MCP mirror, paged shape opt-in (confirmed)
- Question: D11: step prompts for a target project without AGENTS.md/agents/
  Answer: Record as known limitation; verify via the item-4 E2E run; fix prompt paths only if that run fails (confirmed)
- Question: D12: console's own checkout as a target project
  Answer: The registry path lacks the refusal (it exists only at merge-diff time); add the refusal with a clear reason that changes nothing (confirmed, team_lead verified)
- Question: D13: browser tooling gaps (--disable-gpu, no CDP Input domain)
  Answer: Add a --webgl flag plus a webgl2 CDP assertion; attempt CDP Input for drag/wheel/touch/Play; whatever cannot be driven is named 'not run' with the reason (confirmed)
- Question: D14: CHANGELOG.md multi-writer risk
  Answer: Single writer (T7-docs-release) preserving the test_release_docs markers and regenerating carrier rows (confirmed)

## Plan-review round (read-only review with team_lead, ux_analyst, ui_designer + targeted follow-ups)

### Review findings and rulings (team_lead review subagent)

- R1 (stray French fragment in Request): Reservation — owner: team_lead via primary thread. Reopen condition: before plan approval, the operator confirms whether "-corriges le usage de vide dans provider + launch" is a request item; if yes, it gets a task or an explicit out-of-scope decision. See OD-FRAG below.
- R2 (ui_designer finding-count mismatch 85.1-85.10 vs 85.1-85.8 pinned): Reservation — owner: spec_specialist. Reopen condition: before the S0 spec-write commit, every ui_designer blocking finding ID is mapped to a clause in §85/86/87 or recorded as deliberately not pinned with reason. Superseded by team_lead follow-up ruling Q3 (pin ALL).
- R3 (analyst's 27 questions, only D1-D14 mapped): Reservation — owner: team_lead + analyst. Reopen condition: before plan approval, a question→decision/no-impact mapping for all 27 analyst questions is added to the decisions file.
- R4 (show-all vs no-whole-transcript contradiction): Reservation — owner: spec_specialist (clause §86 wording) with developer. Reopen condition: during S0, §86 states show-all behavior above the D7 threshold such that "the browser never receives a whole big transcript" holds (client-side paging or size cap); decision recorded in the decisions file.
- R5 (T1 red-carrier ambiguity): Decision — the planted-Windows-env assertion test is the designated red-on-v2.9.7 carrier for T1; the bare-repo push and ls-remote limbs are integration/regression checks expected green on both trees. Owner: tester. Reopen condition: if the env-assertion test cannot be made red on v2.9.7, escalate to the primary thread.
- R6 (end-of-run authority documentation duty not covered by any task): Reservation — owner: documentalist. Reopen condition: at end of run, verify whether ACP flow/roles/console content changed; if yes, write Part A + re-pin pair + spec gate + ITSO re-verdict before delivery.
- R7 (task note filenames deviate from docs/tasks/<id>.md convention): Decision — accepted for this run; task-id → note-file mapping recorded here. Owner: documentalist. Reopen condition: if any tooling keys on docs/tasks/<task-id>.md, rename before integration.
- R8 (per-task owners and preview locations not stated for T1-T7): Decision — default owners assigned (T1-T6 developer, dba_dwh on T2/T5 schema seams, ui_designer review on T4, documentalist on T7); each task note must state its preview commit/artifact. Owner: team_lead.
- R9 (reservations lack explicit reopen conditions; A1-A3 not yet in decisions file): Decision — when writing this file, every reservation gets an owner and a reopen condition, and A1-A3 are added. Owner: team_lead. (Done in this edit.)
- R10 (architect ADRs D-85a/b/c named but never traced): Decision — record the subject of ADRs D-85a/b/c in the decisions file or drop the reference. Owner: team_lead. Low.
- R11 (draft plan file embeds session narration): Decision — the console emits a clean plan (no session narration) at the approval step. Owner: console/team_lead.

### Targeted follow-up rulings (team_lead follow-up subagent)

- Q1 (French fragment "-corriges le usage de vide dans provider + launch"): Ruling — record as an explicit open decision with the operator's answer pending (option b). Cannot be tasked (referent indeterminable; plausible reading points at bridge.LAUNCH_ENV_KEYS which this plan freezes) and cannot be dismissed as noise (operator conversation language is French per team_lead intake rule 6; silently dropping operator request text is forbidden). Posed to the operator in French as a multiple-choice OD with no recommended option. Owner: operator via primary thread. Reopen condition: operator confirms it was meant for v2.9.8 → plan revision adds a task with approval. Blocks nothing in dev, provided no task touches the provider/launch env surface until answered.
- Q2 (T3 item-1b display had no ux_analyst/ui_designer contribution): Ruling — close the gap now through the follow-ups (both delivered in this round) before T3 implementation, and record as a reservation with owner and reopen condition until the contributions are pinned into S0-spec. Owner: ux_analyst → ui_designer → spec_specialist. Reopen condition: if the pinned delivery-failed display clauses are absent from S0-spec or the follow-up contributions are not delivered, T3 does not begin.
- Q3 (S0-spec pins only a subset of ui_designer findings): Ruling — S0-spec pins ALL ui_designer findings (R-OG-85.1-85.10, 86.1-86.8, 87.1-87.4), renumbering as needed. Explicit disposal with recorded reasons is permitted only as a documented exception, never as a silent subset. Owner: spec_specialist.

### UX Analyst follow-up (item 1b / T3 delivery-failed display)

State inventory, wording rules and recovery flow for the 'completed, delivery failed' display delivered. Key points folded into the revised plan:
- The new state word 'completed, delivery failed' is a refinement of 'completed' (work done, push failed), never collapsing into 'failed' (step failed).
- Ripple warning: every consumer of the state word (FAILED_STATES, STATE_URGENCY, blocker_text, sort keys, overview counts, data-status chip attribute) must accept the new word in the same landing (T3).
- Wording rules: state word byte-identical everywhere via views.run_state; masked message labeled as delivery error, masked at write AND at read; waiting commit labeled 'Waiting commit'; retry command verbatim 'python -m orchestration deliver --release'; working directory labeled 'Run from:' on the run page.
- Recovery flow: run page carries a delivery card with all five elements; operator copies command, runs it in the stated directory; on success clear_delivery_error clears the mark.
- Friction log F1-F5 recorded (delivery_error not served in RUN_FIELDS; waiting commit stdout-only; retry command only in list Blocked-by; state word conflation; state word is a data-contract key).
- Flow notes to persist: docs/design/flows/recover-a-failed-delivery.md (new), amendment of docs/design/flows/follow-a-run-and-act.md, docs/design/journeys.json row.
- Recommended spec clause wording for R-OG-83.2/83.3 amendments delivered to spec_specialist (fold into S0-spec).

### UI Designer follow-up (item 1b / T3 delivery-failed display)

Visual design for the delivery-failed display delivered. Key points folded into the revised plan:
- Chip: reuse the existing triangle + --err treatment of failed states (no new shape — violates the brief's five-shape set). Word always --ink (contrast: --ok/--warn on --surface reach only 4.10-4.46:1 in light themes, below AA 4.5:1).
- Critical: exact-match data-status selector [data-status="completed, delivery failed"] must be added in T3; substring matching would render the wrong shape; missing selector falls back to ring (idle) — a wrong-state signal.
- Detail block: reuse the .attention component (1px --err border, --radius-2, --tint-err background); labelled definition list; masked message in pre-wrap monospace; waiting commit monospace with honest 'not recorded' when absent; retry command as plain selectable monospace text; 'Run from: <path>' under the command.
- Runs list: state cell carries the chip; Blocked-by cell stays a scan surface with ≤200-char masked excerpt + link to run page (multi-line git message in a table cell is a reflow hazard at 320 px).
- Live behaviour: slot always served, hidden when empty, filled by poll (R-OG-41.2), role="status" for assistive technology.
- New findings suggested: R-OG-83.7 (triangle chip + exact-match selector), R-OG-83.8 (detail block on run page, excerpt on list), R-OG-83.9 (all exact-match state-word comparisons updated in same landing).
- Contrast evidence: WCAG 2.2 measurements over all ten themes recorded.
- Acceptance addition: shoot.py at five widths (320/768/1024/1440/2560), light and dark, each PNG read.

## Questions to the Project Lead: plan-review

- Question: Is the stray French fragment '-corriges le usage de vide dans provider + launch' a request item for v2.9.8?
  Answer: Record as explicit open decision OD-FRAG posed to the operator in French with no recommended option; no task until the operator answers; no task may touch the provider/launch env surface meanwhile (team_lead Q1).
- Question: Should the T3 item-1b display gap (no ux_analyst/ui_designer contribution) be closed before implementation?
  Answer: Yes — closed now via targeted follow-up consultations (both delivered), folded into S0-spec and T3, with a reservation until the clauses are pinned (team_lead Q2).
- Question: Should S0-spec pin all ui_designer blocking findings or a subset?
  Answer: Pin ALL: R-OG-85.1-85.10, 86.1-86.8, 87.1-87.4, renumbering as needed; disposal only with a recorded reason (team_lead Q3).
- Question: Which test is the designated red-on-v2.9.7 carrier for T1?
  Answer: The planted-Windows-env assertion test; the bare-repo push and ls-remote limbs are integration/regression checks expected green on both trees (ruling R5, owner tester).
