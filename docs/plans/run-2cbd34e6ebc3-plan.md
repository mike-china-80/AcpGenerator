# Plan of run 2cbd34e6ebc3

Written by the orchestration console from the `plan-review` step (failed), phase dev.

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

I've written the complete reconciled plan-review to the plan file. Since the `ExitPlanMode` tool isn't available in this session, here's a summary for your review directly:

**What happened:** The on-disk draft plan for run `2cbd34e6ebc3` had been reduced to a stub by two failed `plan-review` attempts. I reconstructed the real plan from git history (commit `8e0db30`), verified every file/function/line reference against the current code (confirmed via direct `grep`/`ls`, not assumed), and reconciled it into a complete plan-review.

**Key findings:**
- The spec for v2.7.1 (sections 34-36) and its pin are **already in place and matching** — the operator's "raise version/re-pin/re-run spec gate" instruction is already satisfied (Decision D-1), not new work.
- The real 18-increment, 3-track plan (themes I1-I6, Ollama-card I7-I11, usage-gauges I12-I18) is sound and each increment now cites the exact existing function/file to extend (e.g. `bridge.loopback_json()`, `views_json.ollama()` at line 1153, `parse_status()` at line 1030, `OLLAMA_IMAGE` hardcode at line 158, `agent_options()` closure at line 833 — all verified present).
- UX Analyst/UI Designer contributions are reconciled and confirmed to match task scope (flow contract → visual/contrast/candidate work).
- Three non-blocking decisions (D-1, D-2 year assumption, D-3 USAGE_WINDOWS scope) and three reservations (RS-1 stale version mentions, RS-2 candidates not adopted, RS-3 new — the stub-overwrite process defect) are recorded; nothing blocks since this run is in `dev` phase.
- Six required offline test plants are named explicitly with red-first proof requirements.

The full plan (Lessons, Context, Specialist record, Decisions, Reservations, all 18 increments, verification/final-gate commands, critical files) is in the plan file at `/home/mike/.claude/plans/acpgenerator-orchestration-ste-harmonic-nest-of-ea006106-aa72-4505-96d4-2a0d76602464.md`.

Would you like me to proceed with this plan (e.g. hand it off for implementation), or do you want changes first?
