
## Questions to the Project Lead: plan

- Question: Name and wording of the fourth marking?
  Answer: Class 'unreported', pinned literal 'declared, not reported for this run' (ui_designer/spec_specialist over analyst's 'no record for this run'); one literal in all surfaces (DOC-BF-4).
- Question: Visual encoding of the fourth state?
  Answer: Open dashed ring at the arrow start, neutral opacity, own CSS class with explicit opacity:1 guard; shaft dash stays the link-kind channel; legend 4th item when a run is chosen (ui_designer).
- Question: When may a link be 'declared, not used'?
  Answer: Only with a positive source: >=1 delegation record, or transcripts present for a reporting agent kind (reports_delegations(kind)); SENTENCE_NONE_REPORTED counts as positive (analyst/architect/tester).
- Question: Scope of surfaces?
  Answer: All: 2D map, 3D view, list, legend, run analysis; one derivation in run_overlay -> overlay_flow(reported=...), no stored field (R-OG-70.3/70.4); 2D desc uses the OVERLAY_WORDS word (R-OG-63.5).
- Question: Version label?
  Answer: v3.9.11 as first row of the version table in both spec mirrors, as the request names it (spec_specialist, R-OG-25 mirror rule); blob re-pin in its own commit, spec gate re-run, ITSO verdict re-issued at the new blob.
- Question: Does the request touch a database or pipeline?
  Answer: No — dba_dwh_specialist recorded 'no impact': render-time only, delegations.SCHEMA byte-unchanged (R-OG-70.3); no subagent launched per the dev-phase cost rule.

## Questions to the Project Lead: plan-review

- Question: Is the draft plan docs/plans/run-b045073fd084-plan.md ready for operator approval, and what corrections does the Project Lead require (Reconnaissance accuracy, UX/UI scope fit, R-OG-81.2 structure, dev role coverage, consistency with the decisions file)?
  Answer: READY WITH CORRECTIONS: structure, UX/UI scope, role coverage and decisions-consistency all pass; correct three Reconnaissance facts — PINNED_COMMIT is 643ef283a4948170503120800e95b90f1fdde0fc (not 548401c…), the version-table first row is v2.9.11 in both mirrors (not v2.9.10; the pins.py comment is stale and should be fixed in the re-pin commit), and run_overlay has three callers (render_run_page:942, run_timeline:3579, _map_page:4891), not two; minor line drift re-anchored by heading. All corrections applied in the revised plan returned above.

## Questions to the Project Lead: plan-review

- Question: Is the draft plan ready for operator approval, and what corrections does the Project Lead require (Reconnaissance accuracy, R-OG-81.2 structure, UX/UI scope fit, dev role coverage, decisions-file consistency)?
  Answer: READY WITH CORRECTIONS: all checks pass except one — R-OG-63.5 does not exist in the spec pair (section 63 carries only R-OG-63.1–63.4); present it as a new clause added by T1-spec in both mirrors. All other Reconnaissance facts, the acp-tasks structure, UX/UI scope fit, dev role coverage and decisions consistency were confirmed verbatim.

## Questions to the Project Lead: plan-review

- Question: Is the revised plan docs/plans/run-b045073fd084-plan.md ready for operator approval — Reconnaissance accuracy, R-OG-81.2 structure, UX/UI scope fit, dev role coverage, decisions-file consistency — and does any required-role gap or material decision remain?
  Answer: READY. All five checks verified against the repo; no corrections needed, no required-role gap, no unresolved material decision. R-OG-63.5 correctly presented as a new clause; acp-tasks block count = 1 with ta***REDACTED*** prose and named shared serial files; ux_analyst then ui_designer order satisfied; dba_dwh_specialist no-impact with reason; decisions file consistent.
