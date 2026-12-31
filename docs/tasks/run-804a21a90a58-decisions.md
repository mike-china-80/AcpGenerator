
## Questions to the Project Lead: plan-review

- Question: Developer: is the draft feasible and which real code paths does it touch?
  Answer: Feasible. The plan-review gate already exists (plan_coverage_errors); the gaps are the identical-failure count, the retry-prompt carriage, the choose verb and CHOICE_CHANGE_STATUSES for item 5, the missing console report commit for item 4, and extra usage formatters in server.py, app.js, bridge.py and views_json.py.
- Question: Tester: are the acceptance checks falsifiable and what is missing?
  Answer: Item 5 inverts an existing test in test_step_retry.py; add a CLI argparse test, register the new screenshots in the owed-image list, give the usage scan a paired plant and a derived page census, test item 3 on a real temporary git repo, add the boundary and negative cases, and scan the fixtures for identifiers. Run commands: .venv Windows pytest and unittest; WSL /home/mike/venvs/AcpGenrator/bin/python3.
- Question: ITSO: what security risks and masking rules apply?
  Answer: Allowlist masking writer for fixtures, no raw captures committed, read-only cache access, explicit-path report commit with a validated hex run id, no auto-acknowledge, audit row for the acknowledgement, with a fixture scan and a planted leak.
- Question: UX analyst: what is the flow contract for items 2, 3 and 5?
  Answer: One usage wording everywhere with age, stale marker, reset date in the operator time zone and the limit-reached text; a neutral 'completed, delivered by hand' badge; an uncertain-retry dialog with a required 'I accept partial effects' checkbox and Cancel as the default focus.
