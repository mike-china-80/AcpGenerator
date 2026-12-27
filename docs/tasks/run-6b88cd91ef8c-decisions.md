
## Questions to the Project Lead: plan

- Question: May the plan gate refuse the whole orchestration/ prefix, or only pins.py and the merge-denied paths?
  Answer: Dev prudent choice: refuse orchestration/pins.py plus every path implementation.py denies under the same merge condition; recorded as D-1 for the operator.
- Question: Should 'completed, delivery failed' be a new stored state?
  Answer: No: a label over the existing delivery failed state, no new column (D-3), reversible.
