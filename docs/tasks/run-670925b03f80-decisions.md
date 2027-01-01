
## Questions to the Project Lead: plan

- Question: Backfill historical vibe runs from ACP-shaped transcripts, or live-only?
  Answer: Backfill (R-OG-64.8), so run b045073fd084 itself becomes answerable; live recording covers runs from v2.9.12 on.
- Question: Store prompt/rawInput text in delegation records?
  Answer: No (R-OG-100.4): role resolution only via identify(), subagent_type bounded to 64 chars; itso reservations R-ITS-3.9.12-1/.2.
- Question: Which kinds keep the 'does not report delegations' sentence and unreported marking?
  Answer: Only kinds outside REPORTING_KINDS=(claude,vibe): codex, agy, ollama (amended R-OG-77.2 case 5, R-OG-70.5).
- Question: Which vibe tool calls count as delegations and how is the outcome read?
  Answer: The task tool only; terminal tool_call_update status -> answered/failed, refused permission -> failed, open at finish -> never answered; permission-request-only calls count as a fallback start keyed by toolCallId.
- Question: Close the 3D unreported-shape gap in this change?
  Answer: Yes (ui_designer blocking F2, R-UI-3.9.12-1): 3D view draws unreported as a dashed ring in WebGL and SVG fallback.
- Question: One deliberate test-expectation change?
  Answer: Yes: tests/test_delegations.py:415 vibe-seeded run now expects SENTENCE_NONE_REPORTED; SENTENCE_NO_REPORT_KIND moves to a codex/agy-seeded run; documented in the task note (DOC-3.9.12-2).

## Plan-review step record (phase dev, rule 10: nothing blocks)

Consultations were read-only; nested delegation was unavailable, so the primary thread
dispatched the Project Lead's assignments in two waves (team_lead + ux_analyst +
ui_designer, then analyst + tester as targeted follow-ups). Questions asked and answers:

- Question: Is keying the `reported` flag off REPORTING_KINDS=("claude","vibe") the most
  prudent reversible option for vibe runs?
  Answer (team_lead): Yes. server.py:3822 hard-codes kind == "claude", which is exactly why
  vibe runs show all links "declared, not reported". One declared set read in the one flag
  site is additive and centrally reversible (shrink the set); case-5 / unreported stays
  reserved for kinds outside the set (codex/agy/ollama). The flag must be re-keyed in the
  same commit as the delegations.py set so flag and tracker never disagree.
- Question: Is backfilling old vibe runs from ACP-shaped transcripts safe and reversible?
  Answer (team_lead): Yes. from_transcripts is read-only over the redacted transcripts and
  emits additive rows with source='transcript' and subagent_type=None (D-6); deleting the
  rows fully reverses it. Edge cases are now normative, not limitations: R-OG-100.6
  (unparseable transcript lines are skipped, never abort the backfill, never stored) and
  R-OG-100.8 (backfill idempotent, keyed on toolCallId), drafted by the analyst in wave 2.
- Question: Does the plan deliver all increments in one cycle without deferring?
  Answer (team_lead): Yes. P1-spec, then P2-tests and P3-docs in parallel, with the
  console-owned orchestration/ implementation in the same implement turn; nothing is
  deferred to a later run.

Reservations (open findings with owner and reopen condition; non-blocking per rule 10):

- ITSO verdict owed at the new spec blobs: any write under spec/ voids the verdict until
  the pair is re-pinned in orchestration/pins.py and re-reviewed (owner: itso;
  reopen: the P1-spec write + re-pin).
- R-UI-3.9.12-1 3D unreported dashed ring must land in BOTH 3D renderers: WebGL
  (new BILL_FS shape branch + billboard dispatch in app.js) and SVG fallback (map_3d mark
  element + repositioning + app.css rule incl. the gl-live opacity-0 list); the tester
  plant asserts both renderers (owner: developer; contract ui_designer; plant tester).
- tests/test_delegations.py:415 remains the ONLY deliberate expectation change
  (owner: developer/tester; reopen: any further vibe-seeded expectation flip is carrier
  drift, Lesson 4).
- FR first-row anchor (~line 134 of spec/orchestrator_gui.fr.md) to be confirmed by the
  spec_specialist when writing the pair, per R-OG-25 (owner: spec_specialist).
- This record was committed on the task branch if the approval callback allowed git;
  when it denies git (as in earlier runs), the record stays in the working tree.

## Questions to the Project Lead: plan-review

- Question: Is keying the `reported` flag off REPORTING_KINDS=("claude","vibe") the most prudent reversible option for vibe runs?
  Answer: Yes (team_lead): server.py:3822 hard-codes kind == "claude", which is why vibe runs show all links 'declared, not reported'; one declared set read in the one flag site is additive and centrally reversible (shrink the set), keeps case-5/unreported reserved for codex/agy/ollama, and the flag must be re-keyed in the same commit as the delegations.py set.
- Question: Is backfilling old vibe runs from ACP-shaped transcripts safe and reversible?
  Answer: Yes (team_lead): from_transcripts is read-only over redacted transcripts and emits additive rows with source='transcript' and subagent_type=None (D-6); deleting rows reverses it; edge cases now normative via R-OG-100.6 (corrupt lines skipped, never stored, never abort) and R-OG-100.8 (idempotent, keyed on toolCallId), drafted by the analyst in wave 2.
- Question: Does the plan deliver all increments in one cycle without deferring?
  Answer: Yes (team_lead): P1-spec, then P2-tests and P3-docs in parallel, with the console-owned orchestration/ implementation in the same implement turn; nothing deferred.
- Question: What normative wording should R-OG-100 carry for the backfill edge cases (unparseable transcripts, unidentified-role fallback)?
  Answer: Analyst wave 2: R-OG-100.6 (skip unparseable lines, never abort, never store fragments, never fall to case 5), R-OG-100.7 (non-role agent stored as target='helper', subagent_type=None, rendered 'helper, type not recorded' per R-OG-82.2, never counted per R-OG-82.4), plus new R-OG-100.8 (backfill idempotent, keyed on toolCallId).
- Question: Does the recorded tester contribution (AC-A1..C5) cover the wave-1 confirmed gaps?
  Answer: Tester wave 2: COMPLETE — both 3D renderers for the unreported dashed ring, test_vibe_delegations.py in the validation set, single-expectation-change guard, reddening plants, full-suite output on the reviewed commit, and all vibe edge cases; recommended validation list folded into P2-tests.
