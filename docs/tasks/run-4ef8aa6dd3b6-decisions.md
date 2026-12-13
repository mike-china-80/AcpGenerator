# Decisions of run 4ef8aa6dd3b6 (phase dev)

Scope: complete release v2.7.2. Offline coverage of `R-OG-37.1` to `R-OG-37.3`
(`spec/orchestrator_gui.md` §37). No version raise, no write under `spec/`, no tag.

## D1: the stale known-limit line of `docs/releases/v2.7.2.md`

- **Choice:** the release document's known-limit bullet said the plants were "not
  written". It is rewritten to state the coverage that now exists. No other line of the
  document changed.
- **Reason:** the approved plan includes a v2.7.2 known-limit line (D1). Keeping a
  statement that has become false would mislead the next reader. The edit is one bullet
  and is reversible.
- **Question for the operator:** should the release document be left untouched until the
  Documentalist's next release pass?

## D2: plants as in-suite mocks

- **Choice:** P1 and P2 are `unittest.mock` patches inside `PlantTest`, and each one checks
  that its check fails with `AssertionError`. The plants make no edits to the code under
  `orchestration/`.
- **Reason:** the suite stays green, and the plants keep running on every pass with no agent.
- **Question for the operator:** should a plant also be kept as a patch file to apply by
  hand?

## Reservation R1: five failures in the R-OG-36 usage tests (pre-existing, out of scope)

- `test_web_gauges.ReportTests.test_the_sample_gives_two_windows_and_the_warning_as_a_notice`,
  `test_web_usage.JoinedRenderTests.test_a_load_s_own_read_is_what_the_page_renders`,
  `test_web_usage.ParserTests.test_a_reset_in_december_placed_in_january_takes_the_next_year`
  (`'' != '2027-01-03T01:00:00Z'`),
  `test_web_usage.ParserTests.test_the_sample_gives_two_windows_with_their_reset_instants_and_one_notice`,
  `test_web_usage.ServedUsageTests.test_a_seeded_reading_renders_a_gauge_value_source_and_time_per_window`.
- They fail the same way on the tree without this change (stash check). Each one involves
  reset-time parsing, which looks dependent on the date or the host (the run date is
  2026-12-13).
- **Owner:** developer (usage parser, `R-OG-36`).
- **Reopen condition:** a run whose scope includes `R-OG-36`, or any release delivery that
  needs a green full suite.
- **Question for the operator:** should these be fixed in a separate task?
