
## Questions to the Project Lead: plan-review

- Question: Developer: is the draft feasible and which real code paths does it touch?
  Answer: Feasible. The plan-review gate already exists (plan_coverage_errors); the gaps are the identical-failure count, the retry-prompt carriage, the choose verb and CHOICE_CHANGE_STATUSES for item 5, the missing console report commit for item 4, and extra usage formatters in server.py, app.js, bridge.py and views_json.py.
- Question: Tester: are the acceptance checks falsifiable and what is missing?
  Answer: Item 5 inverts an existing test in test_step_retry.py; add a CLI argparse test, register the new screenshots in the owed-image list, give the usage scan a paired plant and a derived page census, test item 3 on a real temporary git repo, add the boundary and negative cases, and scan the fixtures for identifiers. Run commands: .venv Windows pytest and unittest; WSL /home/mike/venvs/AcpGenrator/bin/python3.
- Question: ITSO: what security risks and masking rules apply?
  Answer: Allowlist masking writer for fixtures, no raw captures committed, read-only cache access, explicit-path report commit with a validated hex run id, no auto-acknowledge, audit row for the acknowledgement, with a fixture scan and a planted leak.
- Question: UX analyst: what is the flow contract for items 2, 3 and 5?
  Answer: One usage wording everywhere with age, stale marker, reset date in the operator time zone and the limit-reached text; a neutral 'completed, delivered by hand' badge; an uncertain-retry dialog with a required 'I accept partial effects' checkbox and Cancel as the default focus.

## Questions to the Project Lead: plan-review

- Question: Is the draft's acp-tasks block and prose coverage accepted by the console's own parser?
  Answer: No. 'Implement-turn' was reported as an undeclared increment. After renaming the heading to 'Work written by the implement turn, outside the declared tasks', parse_tasks returns 4 tasks and validate_plan_coverage returns no error.
- Question: Do the UX Analyst and UI Designer contributions match the task scope?
  Answer: Yes. The UX flow contract covers items 2, 3 and 5. The UI designer is recorded as consuming it at implement, because there is no new component. Items 1 and 4 have no visual impact.
- Question: Does any declared task own a path the console never merges?
  Answer: No. denied_paths on all declared files returns an empty list. orchestration/, agents/ and AGENTS.md are written by the implement turn.

- **Full-suite gate.** the full suite is red on the integrated branch (shard 1, shard 3, shard 4, shard 5, shard 6, shard 7, shard 8, shard 9, shard 10, shard 12, shard 13, shard 14, shard 17, shard 18). Phase dev.

## Implement turn (run 804a21a90a58): decisions recorded by the console agent

- **D-I1. The spec example block is un-indented (choice).** `R-OG-95.1` showed the `acp-tasks` example indented two spaces inside a list item. A fenced block indented that way is not read by `TASKS_BLOCK_RE` (closing fence at column 0), so the spec's own example did not parse and could not equal the shared constant. Choice: dedent the six lines of the example in `spec/orchestrator_gui.md` and `.fr.md` (no wording change), then re-pin the pair in its own commit. Reason: a literal example that does not parse defeats the clause. Question for the operator: accept that the example sits outside the list item in the rendered spec? Reopen if a Markdown renderer breaks the list.
- **D-I2. Delivered-by-hand is read from local refs only (choice).** The state is derived with `git merge-base --is-ancestor <waiting commit> <branch>` over `origin/HEAD` (when recorded), `main` and `master`, never with `ls-remote`, so a page load makes no network call. Question: should it read the integration branch with `resolve_integration_branch` (network) instead? Recommended: no.
- **D-I3. Test fix.** `tests/test_readonly_report_commit.py::porcelain` listed `git status --porcelain`, which folds an untracked folder into `?? docs/`; it now passes `--untracked-files=all` so it names the files, as the delivery refusal does. No assertion was weakened.
- **D-I4. Release constants moved to v2.9.10** in `tests/test_release_docs.py`, `tests/test_orchestration_phase_migration.py` and `tests/test_orchestration_delivery.py` (the first row of the version table is the release authority).
- **D-I5. Windows usage fixtures not written (reservation).** `tools/read_usage.py` was run on WSL only (`host: linux`); the Windows clients were not read. Owner: operator. Reopen when the Windows clients are signed in and `python tools/read_usage.py` is run there.
- **D-I6. Reservation, agy fixture.** The fixture `agy-1.6.4.txt` says `not run: interactive-only`, while the console's own stored reading for Antigravity shows a weekly window read through another source. The fixture records what the probe of `tools/read_usage.py` could do, not what the console can; owner: operator; reopen if the fixture should use the console's source.
- **D-I7. Older tests moved to the new wording.** `test_web_v292`, `test_web_usage_page`, `test_provider_test_models`, `test_operator_interrupt` and the porcelain helper of `test_readonly_report_commit` asserted v2.9.9 behaviour the clauses replace (script-side wording, `Plan: not reported`, four identical retries). Assertions were rewritten, not removed. Question for the operator: accept.
- **D-I8. Windows suite not run.** WSL to Windows interop failed (`accept4 failed 110`). Owner: operator; reopen: run `.venv\Scripts\python.exe -m unittest discover -s tests` on Windows at the final SHA.
