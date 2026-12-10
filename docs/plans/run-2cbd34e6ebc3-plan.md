# Plan of run 2cbd34e6ebc3

Written by the orchestration console from the `plan` step (failed), phase dev.

## Request

release v2.7.1
Implement spec/orchestrator_gui.md sections 34, 35 and 36 (R-OG-34.1 to R-OG-34.7, R-OG-35.1 to R-OG-35.5 and R-OG-36.1 to R-OG-36.7) and nothing else.
Build on the delivered v2.7.0 code: fix and extend it, do not rewrite it.
The ux_analyst and the ui_designer do the theme work: measure the ten themes first, repair every pair under WCAG 2.2 AA,
define each token once, add a favicon to every page, and propose the candidate themes (3 in dev, one drawn from the
project's context, each with its specimen at the five sizes and its favicon). The candidates are offered, not adopted.
Make the Ollama card read Ollama itself on loopback (version and models), enable Measure, Download and Uninstall while it
answers, and say not reported where nothing is measured.
Make the usage gauges of the Providers page read the wording the CLI prints for /usage (current session and current
week lines, reset times placed by their named zone), show the sign-in warning and the CLI version, and show the usage percentage beside each agent in the launch window.
Cover it offline with a stub Ollama, a synthetic usage report, the two plants of R-OG-34.7, the two of R-OG-35.5
and the two of R-OG-36.7.
Raise the version to v2.7.1 in the authority with an S1 item, re-pin, and re-run the spec gate.
Work on the task branch the console creates and leave the worktree committed.

## Plan

All three exploration agents are running in the background — gathering the spec text for sections 34-36, the current Ollama/usage-gauge/theme code state, and the project's review conventions (plant tests, role profiles). I'll report back once they land.
