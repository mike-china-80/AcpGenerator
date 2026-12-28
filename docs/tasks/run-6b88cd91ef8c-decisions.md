
## Questions to the Project Lead: plan

- Question: May the plan gate refuse the whole orchestration/ prefix, or only pins.py and the merge-denied paths?
  Answer: Dev prudent choice: refuse orchestration/pins.py plus every path implementation.py denies under the same merge condition; recorded as D-1 for the operator.
- Question: Should 'completed, delivery failed' be a new stored state?
  Answer: No: a label over the existing delivery failed state, no new column (D-3), reversible.

## Questions to the Project Lead: plan-review

- Question: Does implementation.py's merge denial of orchestration/ apply to the console's own checkout, so that a declared task owning orchestration/*.py fails like pins.py did?
  Answer: Yes. parallel.DENIED_PREFIXES includes orchestration/, and implementation.py applies it in _commit_developer_work and merge in every workspace, with no exemption. The block declares only mergeable files (D-8), and code edits under orchestration/ land on the task branch outside declared tasks. R-OG-90.2 puts the gate and the merge on one denial list. Operator question: exempt the console's own checkout?
- Question: May the plan gate refuse the whole orchestration/ prefix, or only pins.py and the merge-denied paths?
  Answer: It uses the same denial list as the merge (parallel.denied_paths), which includes the whole orchestration/ prefix, plus orchestration/pins.py by name (D-1).
- Question: Are the ux_analyst and ui_designer a no-impact case for items 2, 3, 5 and 7?
  Answer: No. They are an availability gap in this read-only session (reservation RS-1, owner developer and tester, reopen if a screenshot reads badly). The plan carries a flow contract and design constraints inside T4, T5, T6 and T9.

## Implement step: decisions and reservations

- D-9 (replay): lit/done/future are shown in a dedicated replay panel; the WebGL scene follows the clock only through its phase cutoff. Reason: the scene has no per-role state; reversible. Operator question: should the 3D scene itself light roles?
- D-10 (item 4): a project without `AGENTS.md` or `agents/` receives the console's absolute profile paths in each step prompt. Reason: the plan failed without them. Operator question: copy profiles into the project instead?
- D-11 (item 4): the run guard and the `runs.branch` unique index are per checkout. Reason: two projects could not run at once. Reversible with the additive index migration.
- D-12 (item 5): `ollama` reports "this client reports no usage" as its reason. Operator question: read Ollama's loaded-model memory instead?
- RS-2 (item 7): the retry/choice panel was not screenshotted (needs the write service); owner tester; reopen when a browser run with the service is available.
- RS-3 (item 4): the Windows drive-path project was not run; owner tester; reopen on a Windows host with a project on a drive path.
- RS-4: touch input on the replay and 3D scene was not tested; owner ui_designer (unavailable, RS-1); reopen when a touch device or emulation is available.
- ITSO verdict at the new spec blob is withheld in dev (reservation per D-8); owner itso; reopen before the next landing.
