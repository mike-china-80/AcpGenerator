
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
