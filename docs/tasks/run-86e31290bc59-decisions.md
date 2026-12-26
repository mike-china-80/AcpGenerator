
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
