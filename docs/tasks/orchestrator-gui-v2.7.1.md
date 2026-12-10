# Task note: release v2.7.1 (`R-OG-34`, `R-OG-35`, `R-OG-36`)

Run `dcf84289da0f`. The decisions behind this note are in
[`docs/tasks/run-dcf84289da0f-decisions.md`](run-dcf84289da0f-decisions.md); the plan is
[`docs/plans/run-dcf84289da0f-plan.md`](../plans/run-dcf84289da0f-plan.md). The
specification is [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md) sections 34
to 36, and the version row `v2.7.1` is its first row (`R-OG-25`).

## User-visible changes

- **Favicon on every page** (`R-OG-34.5`). The console's pages link one SVG icon, with a
  16/32 px `favicon.ico` fallback and a 180 px touch icon, served from `/favicon/<name>`.
- **Themes** (`R-OG-34.2`, `34.3`). The ten themes are measured; none fell under WCAG 2.2
  AA, so no colour changed. Each theme block defines seven tokens once. See
  [`docs/design/theme-revision.md`](../design/theme-revision.md).
- **Candidate themes are offered, not adopted** (`R-OG-34.4`). `console`, `graphite` and
  `rose` have specimens and favicons under `build/previews/themes/` (local). The picker
  still offers ten themes.
- **Ollama card reads Ollama** (`R-OG-35.1` to `35.4`). On each load the card asks the
  Ollama on `127.0.0.1:11434` for `/api/version` and `/api/tags`. While it answers, the
  card reads Enabled with the reported version and models, and Measure, Download and
  Uninstall are enabled. While it does not answer, the card reads Disabled with its reason,
  the recorded rows stay visible with their actions disabled, and the GPU and image lines
  read `not reported`.
- **Usage gauges read the CLI's wording** (`R-OG-36.1` to `36.5`). The Providers page
  parses `Current session: 7% used · resets Dec 10, 6:20am (Europe/Brussels)` and any
  `Current week (...)` line. Each reset is shown in the viewer's system zone, or as the CLI
  wrote it when its zone cannot be placed. The sign-in warning is a notice in text. The CLI
  version comes from `--version` and reads `not reported` when silent.
- **Launch window shows usage** (`R-OG-36.6`). Beside each agent, the most consumed window
  of its stored reading: `claude - Current week (all models): 27% used`. At 80 percent or
  more the line carries a warning in text, and the agent stays offered. An agent with no
  reading reads `usage not reported`. Loading the window starts no child.

## How to try it

- Start the console: `python -m orchestration web`, then open `/providers`, `/ollama` and
  `/launch`.
- Ollama: with a local Ollama on loopback, `/ollama` reads Enabled with its version. Stop
  it, reload `/ollama`, and the card reads Disabled with its reason and no action enabled.
- Usage: the Providers page reads the installed Claude CLI's `/usage` on load, once per
  interval. A synthetic report is in `tests/test_web_gauges.py`.
- Themes: the picker offers the same ten themes; the favicon shows in the tab.

## Verification evidence

- Spec pin: the write is `c6a70f4` and the pin is `842e595`. Both files of the pair measure
  to their pins (`orchestration.pins.pair_verdict` returns `pinned`):
  - `spec/orchestrator_gui.md`: sha256 `f5dd6510ef29a1981bd49e504585e4ba1174376e917a782a936d109e73efa14a`, 1427 lines. The previous pin was `ce9f912f…` at 1427 lines, so the blob differs.
  - `spec/orchestrator_gui.fr.md`: sha256 `5bb0be55a55fe79478b133f5f1897849d704de1fd06c9505577abb1293a5d92b`, 1387 lines. The previous pin was `2aeb43ff…` at 1388 lines.
  - The first rows of both files are `v2.7.1` (`R-OG-25`).
- Themes: `python -m unittest tests.test_web_themes` (17 tests) covers the seven-token set,
  the default and dark identity, the two R-OG-34.7 plants (a removed `--meter-track` in
  `ember`, a grey ink in Sand) and the favicon checks on live pages.
- Ollama: `python -m unittest tests.test_web_ollama` (21 tests) runs against a stub on a
  loopback port or a closed port: probe, card, actions, the write-service precedence, the
  served card across a stub that goes away, and the two R-OG-35.5 plants.
- Usage: `python -m unittest tests.test_web_gauges` (14 tests) covers the sample, a third
  window, the out-of-range sentence, the escaped label, the version, the no-command sentence,
  the launch line and its warning, the zero-spawn load, and the two R-OG-36.7 plants.
- The parser's old 140 percent assertion is flipped in the same commit as the parser change
  (`tests/test_web_usage.py`): a value over 100 is kept and drawn as text.
- Full suite: see the decisions file for the final count against the baseline.

## Known limits

- A model action reloads the Ollama page on success, so the list is read again from the
  console; the one-line result message is replaced by the reload.
- A reset whose instant is at or before the read rolls to the next year (the plan's rule).
  A CLI that reports a reset already past by the console's clock gets the next year's date.
- The Ollama probe runs on each load of `/ollama` with a two-second bound per request and a
  one-second memory between loads of the same endpoint.
- The candidate specimens and the measurement tool are local (`build/` is not committed).
- The gauge's fill is not held to 3:1 against its track (see the design note, section 1).
- A `/usage` report's sign-in warning wording is not known; the parser shows every
  non-window line as text.
