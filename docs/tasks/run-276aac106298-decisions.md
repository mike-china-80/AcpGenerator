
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
