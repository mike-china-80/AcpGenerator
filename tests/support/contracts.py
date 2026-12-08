"""The closed sets this suite compares against, written **independently** (`RD-279`).

A test that reads its expected value out of the module under test cannot fail: it
compares a constant with itself and stays green while the constant drifts. Every
closed set therefore has two declarations - the module's own data constant, and
one literal here - and the test compares the two. The literal is the tester's, so
a writer who widens a set has to widen this file too, and that edit is visible in
the diff.

The floor is the release's own count (`RD-291`), not a number a later commit can
lower: :data:`SUITE_FLOOR` is the number the gate interpreter collected at
`762b96e`, and it rises with each increment.
"""

# The six steps a run records, in the order `orchestration.backends.AGENT_STEPS`
# carries them (`RD-277`).
AGENT_STEPS = ("plan", "plan-review", "approval", "implement", "review", "validate")

# The two run phases (`RD-277`): the console's own `runs.phase` values.
RUN_PHASES = ("dev", "prod")

# The mutations the served surface offers. Each is one route row and one service
# action, and the two sets are compared with `orchestration.bridge.ACTIONS` and
# the route table's mutating rows.
MUTATING_ACTIONS = ("control", "rotate", "launch")

# The minimal environment a launched child receives (`R-OG-11.3`, `L13`): no key,
# no console variable, nothing the process did not name.
LAUNCH_ENV_KEYS = ("HOME", "LANG", "PATH", "PYTHONPATH", "SYSTEMROOT")

# The suite's floor on the gate interpreter, measured at `762b96e` (`RD-291`).
SUITE_FLOOR = 1723

# The authority's own counts at the `v2.5.0` pin (`S1-46`): the amendment record's
# last marker and the last requirement identifier.
LAST_S1_ITEM = 46
LAST_REQUIREMENT = "R-A-60"
