# Designer routing and handoff

## Changes

The Project Lead consults the Designer for changes to user interaction,
visual interfaces, terminal presentation, or visual deliverables. The
plan records the Designer's contribution or a no-impact finding, and
plan review checks that the routing matches the task's scope.
[Planning workflow](../../AGENTS.md#planning)

The Designer sets visual direction and observable interaction and
accessibility criteria. Terminal criteria can cover legibility, keyboard
operation, and cues that work without color. Web work uses the relevant
viewports and applicable accessibility guidance, including WCAG 2.2 AA
where it applies. The Designer passes decisions and any preview evidence
to the developer, the tester, and the task-note writer. The deliverables
for this task are the role profile and planning behavior.
[Designer profile](../../agents/designer.md)

## Try it

Run the focused synthetic planning check from the repository root.

```powershell
py -3 -B -m unittest discover -s tests -p test_orchestration.py -k designer_applicability
```

| Request in the fixture | Expected planning result |
| --- | --- |
| Improve the layout and filter feedback of interactive `rdvgen select`. | The plan records Designer input on terminal presentation and keyboard interaction. |
| Correct the column order of a composite Oracle constraint. | The plan records no design impact because the change affects internal SQL behavior. |

## Verification

The offline suite passed 30 tests, including the two routing scenarios as
subtests. A synthetic App Server verifies the role finding in plan and plan
review and confirms that both scenarios await approval before implementation.
Live client delegation and rendered interface behavior remain unverified.
[Orchestration tests](../../tests/test_orchestration.py)
