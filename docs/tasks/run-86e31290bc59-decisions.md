
## Questions to the Project Lead: plan

- Question: Which Ollama Measure verdicts are barred from a run?
  Answer: Only 'Discussions only', refused at run creation and step start by one function; 'tools only' and 'not measured' stay selectable with a warning; amend R-OG-13.4.
- Question: vibe update prompts; how should the console update vibe?
  Answer: Fixed `uv tool upgrade mistral-vibe` only for a uv tool install, else tell the operator to run `vibe update`; the confirmation names the command and the spec records why.
- Question: Should the Test confirmation offer to test without updating?
  Answer: Yes: 'Update and test', 'Test only', 'Cancel'.
- Question: When does the wheel zoom the 3D view?
  Answer: Only when the graphic is focused or Ctrl is held; keep zoom buttons.
- Question: Allow 3D below 640 px?
  Answer: Yes: amend R-OG-63.4 and 69.7; opt-in, with 2D the default.
- Question: How are dev 'no impact' reasons quoted?
  Answer: Verbatim, only from a line holding both the exact role id and 'no impact'; otherwise say nothing is recorded.
- Question: Should a Windows console bridge to the WSL clients?
  Answer: No wsl.exe bridge: the console acts on the clients its own host resolves and says when one is not found.
- Question: Which vibe catalogue cache entry is used?
  Answer: The newest stored_at_timestamp; name source and date; record that it may belong to another credential.
- Question: Port the unmerged v2.9.4 spec draft?
  Answer: No; record the differences as reservations and add none to v2.9.6 scope.
- Question: Change orchestration/__version__?
  Answer: No, keep 1.17.0; the release version comes from the spec's first version row.
- Question: Fix the Windows idle watchdog in production or only in the test stubs?
  Answer: In production, excluding the baseline descendants, with a test that a later command still counts as running.

## Questions to the Project Lead: plan-review

- Question: team_lead: what in the draft plan is missing, weakened or out of order?
  Answer: Add the reader increment and move screenshot tooling early; cover every provider; reorder omission reasons; add the ITSO-296-09 clause; close the review loop. All folded in.
- Question: team_lead: what happens when a catalogue refresh is impossible?
  Answer: Absence is not established: start with a warning naming catalogue, date, source and error; a client refusal is not retried.
- Question: architect: do interrupt, omission, watchdog and model-check paths hold in the code?
  Answer: No: handle parallel waves and repeated signals, check never-reached first, add evidence routes, baseline the watchdog at handshake, and fix the declared-task model bypass.
- Question: developer: what are the failing tests, provider sources, vibe updater and the right Measure probe?
  Answer: Three watchdog plus one sqlite failure; openrouter, qwen and kimi have no agent; keep uv tool upgrade for vibe; make the second probe a real vibe-acp turn.
- Question: ux_analyst: what does the operator see on Ctrl+C?
  Answer: A stopping line, then a not-retried line with the retry command (not resume), exit 130; a second signal after 2 s forces exit.
- Question: ui_designer: how do items 3, 6, 7 and 8 look?
  Answer: Existing chips, tables and confirm dialog, no new tokens, stacked tables below 40rem; add the missing dialog CSS.
