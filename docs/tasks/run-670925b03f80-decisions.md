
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
