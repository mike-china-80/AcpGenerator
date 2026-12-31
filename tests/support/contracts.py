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
# the route table's mutating rows. `S1-45` replaces the closed three by this
# enumerated set: the v2.4.0 three, then the usage probe, the provider action and
# the local model's action (`R-OG-17.1`, `R-OG-12.6`, `R-OG-13.3`); `R-OG-71.1`
# adds the project action for adding a target git project from the Launch page.
MUTATING_ACTIONS = ("control", "rotate", "launch", "usage", "provider", "model", "catalogue",
                     "consult", "project", "alerts")

# The seven provider cards of `R-OG-12.1` and the four usage windows of
# `R-OG-12.4`, written independently of `orchestration.bridge` and
# `orchestration.web.views_json` (`RD-279`).
PROVIDERS = ("anthropic", "google", "openai", "mistral", "openrouter", "qwen", "kimi")
USAGE_WINDOWS = ("session", "weekly_all", "seven_day", "monthly")

# The three local-model verbs of `R-OG-13.3`, and the port `R-OG-13.2` pins on
# loopback only.
OLLAMA_MODEL_VERBS = ("measure", "download", "uninstall")
OLLAMA_ADDRESS = ("127.0.0.1", 11434)

# The two seeded local models as `(name, size, quantization)` (`RV-1`, `TN-1`):
# the pair the model list must state, written here rather than read back out of
# `orchestration.web.views_json.ollama` or out of the fixture, so a card that
# renders the quantization where the size belongs reddens instead of agreeing
# with itself.
OLLAMA_MODEL_CELLS = (
    ("llama3:8b-instruct", "4.7 GB", "Q4_K_M"),
    ("mistral:7b-text", "4.1 GB", "Q4_0"),
)
# The version a stub Ollama reports on loopback (`R-OG-35.1`), with the models above.
OLLAMA_STUB_VERSION = "0.40.21"

# The minimal environment a launched child receives (`R-OG-11.3`, `L13`): no key,
# no console variable, nothing the process did not name.
LAUNCH_ENV_KEYS = ("HOME", "LANG", "PATH", "PYTHONPATH", "SYSTEMROOT")

# The authority's module-list pair (`S1-48`, `VF-2`, `RS-331`): twenty-four module
# lines in the list of Part A section 4, seven of them under `orchestration/web/`,
# seventeen outside it. Written independently of the text they count, so the
# sentence that promises this regeneration has a row that can redden.
AUTHORITY_MODULE_COUNT = 33
AUTHORITY_WEB_MODULE_COUNT = 7
AUTHORITY_OUTSIDE_MODULE_COUNT = 26

# The findings this run's review register carries - `RF-1` to `RF-21` - and the
# documents that must state every one of them (`VF-3`, `RS-332`): the register,
# the task note and the release record are compared with this count, so a
# document that stops naming one reddens instead of drifting.
REVIEW_FINDINGS = 21

# The suite's floor on the gate interpreter: 1723 at `762b96e` (`RD-291`), 1802 at
# the `I2a`/`I2b` landing, 1834 at `I3`, 1918 at the landing that closes `I1`,
# `I4a`, `I4b`, `I5` and `I6`, 1930 at the landing that closes the second
# review's five blocking findings (`RF-12`…`RF-16`, plus `RF-18` and `RF-19`),
# 1941 at the landing that closes four increments' own finding rows
# (`VF-1`…`VF-6`), 1953 at the landing that closes the review's four returned
# defects (`RV-1`…`RV-4`, twelve rows), 1955 at the landing that closes the
# second review's two carrier defects (`RV-5`, `RV-6`, two rows), and **1959** at
# the landing that closes the second validation's three carrier defects (`RV-7`,
# `RV-9`, `RV-8`, four rows: the floor's declaration quote and the anchor a
# document cites) - the AST
# census of `def test_` on disk, which equals the runner's `Ran` at that commit
# (`RF-8`: the two readings do not differ, and the earlier note that claimed they
# did is corrected). The earlier figures stay in `SUITE_HISTORY` below, so the
# two documents may state them and no document may state another one.
SUITE_FLOOR = 1959

# The floor of the tree as it is now. v2.7.0 deleted the Oracle generator and its tests on
# purpose, so the live census (1230) is below the v2.5.0 release's own figure above, which the
# v2.5.0 records keep quoting.
LIVE_SUITE_FLOOR = 1230

# The gate's own discover figures, one per landing of this release, in the order
# they were measured on 3.14.10 (`RV-3`, `TN-3`). `docs/tasks/orchestrator-gui-v2.5.0.md`
# and `docs/releases/v2.5.0.md` state each of them as a `Ran N` row; a document
# may state these, the floor itself and the census, and no other reading.
# Written independently of the two documents (`RD-279`).
SUITE_HISTORY = (1723, 1802, 1834, 1918, 1930, 1941, 1953, 1955)

# The census interpreter's collection (`RD-293`): a reading, never a verdict, so
# a document may state it and no document may state another one as the suite's
# size (`RS-271`).
SUITE_CENSUS = 1083

# The ten themes of `R-OG-18.1`, in the order the picker offers them, and the
# eleven selectable options of `R-OG-18.2` - the ten plus the system's own
# setting. Written independently of `orchestration.web.server.THEME_OPTIONS` and
# of the `[data-theme]` blocks in `app.css` (`RD-279`).
THEMES = (
    "light",
    "dark",
    "light-high-contrast",
    "dark-high-contrast",
    "sand",
    "slate",
    "forest",
    "ocean",
    "plum",
    "ember",
)
THEME_OPTIONS = ("system",) + THEMES

# The seven tokens every theme block redefines (`R-OG-18.3`, `R-OG-34.3`): the four
# of the text and boundary pairs, the focus ring and the two parts of a gauge.
THEME_TOKENS = ("ink", "paper", "rule", "accent", "focus", "meter-fill", "meter-track")

# The five steps the launch form picks for (`R-OG-20.2`) and the two agents this
# console can drive itself (`R-OG-20.4`).
LAUNCH_STEPS = ("plan", "plan-review", "implement", "review", "validate")
AGENT_KINDS = ("vibe", "codex")

# The one page of this build that carries controls of its own (`R-OG-20.1`).
CONTROL_DOCUMENTS = ("/launch",)

# The authority's own counts at the `v2.5.0` pin (`S1-48`): the amendment record's
# last marker and the last requirement identifier.
LAST_S1_ITEM = 66
LAST_REQUIREMENT = "R-A-62"
