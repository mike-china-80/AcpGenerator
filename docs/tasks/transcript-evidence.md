# Renderer evidence (T3) — the stored fixtures, the sentinel and the skip set

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T3` (plan §3 row `T3`, acceptance checks §4.9, the T2/T3 gate
in §4.10, the substitutions in §4.13, host scope in §4.0.3).

Shape authority: [docs/tasks/transcript-renderer.md](transcript-renderer.md) §4 —
the **frozen format table** written and signed by `T2`. This note restates no
rendered string of its own: every shape below is a citation of a table row, and
where this evidence and the table disagree, the table wins and this note is
wrong. `T3` changed **no** rendered string and no file under `orchestration/`.

**Status sheet.**

| Field | Value |
| --- | --- |
| Task | `T3` — renderer evidence |
| Owner | `tester` |
| Merged into | one synchronized commit with `T2` (plan §4.10) |
| Review | a **second `tester` session** and the `itso` (redaction clauses of `R-A-03`), both still pending |
| Code changed | none — `orchestration/` is `T2`'s, in the same commit |
| Tests changed | `tests/test_orchestration_transcripts.py` (30 → 57 items), `tests/support/renderer_fixtures.py` (new) |
| Authority changed | none (`git status --porcelain spec/` is empty at this landing) |
| Verdict | module green, 57 items; the five measured properties red at `T2`'s parent and green here; six planted violations all redden the evidence |

## 1. Pins and host

Every figure in this note was measured on the host below, at the commit below,
in a working tree that also carries `T2`'s uncommitted renderer and the live
files of two other writers. A `tester` verdict binds to a tree, so the moving
parts are named: the suite total moved three times while this note was written
(1090, 1169, 1171 items) because other tasks were adding tests; the **module
under this task** did not move.

| Item | Measured value | Command |
| --- | --- | --- |
| `git rev-parse HEAD` | `30482db77ca3015b449998d5a2432a11013f95ed` | `git rev-parse HEAD` |
| Authority blob (on disk and at `HEAD`) | sha256 `7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94`, 2907 lines | `sha256sum spec/acpgen_and_monitor.spec`; `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`; `wc -l` |
| Interpreter | `CPython 3.14.7 (tags/v3.14.7:823f032, Aug 5 2026) [MSC v.1944 64 bit (AMD64)]` | `../.venv/Scripts/python.exe -V` from `tests/` |
| Platform | win64, `platform.machine()` → `AMD64` | `../.venv/Scripts/python.exe -c "import platform;print(platform.machine())"` |
| Tree state while measuring | `M orchestration/*.py` (`T2`), `M acpgen/presentation.py`, `M acpgen/selection.py`, `M tests/test_acpgen_selection.py`, `?? tests/test_acpgen_hub_uniqueness.py` (other writers) | `git status --porcelain` |
| This task's own paths | ` M tests/test_orchestration_transcripts.py`, `?? tests/support/renderer_fixtures.py`, `?? docs/tasks/transcript-evidence.md` | `git status --porcelain -- tests docs` |

`T3` is a test-only task, so under plan §4.0.3 its result is valid **on this
host only**: win64 CPython 3.14.7. No POSIX measurement is claimed; the POSIX
residue of `BLK-POSIX-FIXTURE` (§4.14) is unchanged by this landing.

`docs/tasks/transcript-renderer.md` and `orchestration/` are **not** edited here:
the table is `T2`'s authority for shape, and a `tester` who corrected a rendered
string in place would be authoring the thing under test.

## 2. The stored fixture builder

`tests/support/renderer_fixtures.py` (277 lines) writes every fixture this
module needs. Its docstring states the rule and this note repeats the reason:

- A **stored** fixture is a record literal in the repository. A reviewer reads
  the exact input in the diff; a failing assertion is reproducible from the
  repository alone, on any host, at any later date; and no tool version can
  change what the test asserts.
- A **captured** fixture would be a transcript of one run: bytes produced by one
  agent build on one clock, with whatever the capture path masked at that moment
  already applied. It would drift whenever the tool drifted, and it could never
  carry a byte the capture path removes.

That last clause is not stylistic. Two fixture sets exist only because a capture
cannot produce them:

| Set | What it must contain | Why a capture cannot carry it |
| --- | --- | --- |
| `control_byte_records()`, `control_byte_raw_line()` | `chr(27)` (ESC) and `chr(7)` (BEL), an ANSI colour sequence, a tab, a carriage return, a newline | a real terminal does not send colour escapes into a JSON-RPC payload, and `clip()` on the capture path had already removed them |
| `sentinel_records()` | a secret in a stored field the renderer prints (`api_key`) | `TranscriptWriter.capture` redacts at capture time, so a captured file never holds the secret that read-time redaction must mask (`R-A-03`) |

The builder writes a file only where a file is the subject: `seeded_run(root)`
drives the **real** `Store` through `create` and `claim` and then writes the
stored set with `write_transcript`, so the CLI, the MCP tool and the GUI tail
read a real run, step and attempt. A test that renders in memory calls
`records()` and touches no file.

The stored set is 17 records covering all 11 labels of the frozen table plus the
envelope, result, error-response, `RAW` and both stderr forms
(`renderer_fixtures.records()`; measured by
`StoredFixtureTest.test_every_label_of_the_closed_set_is_covered`).

## 3. One row per assertion class, with its control

57 items in 13 classes. "Control" is the planted violation that must redden the
property — a check that cannot fail is not a check.

| Class | Items | Property | Control |
| --- | --- | --- | --- |
| `RenderSessionUpdateTest` | 12 | the `session/update` shapes of the frozen table: `TOOL`, `AGENT`, `THOUGHT`, `USAGE`, `UPDATE` | `test_usage_update_prints_missing_for_every_absent_counter` states the withdrawn `?` form and forbids it; the four `TOOL` rows are red at `T2`'s parent (§6) |
| `RenderPermissionTest` | 6 | the `PERMISSION` and result rows, full-line equality | none added — unchanged by `T3`; these rows were already asserted at full-line equality, so a one-character change reddens them |
| `RenderRegressionTest` | 4 | envelope, `STATUS`, `ERROR`, stderr envelopes, `--last` window | none added — unchanged by `T3` |
| `RenderHygieneTest` | 5 | the `MAX_TEXT` cap, the ASCII ellipsis, `RAW` for a non-JSON line, `UPDATE - 123` for a bare scalar, the window over a blob with a blank line | the control byte property moved out of this class: §4.13 records that its old fixture (`"x" * 500`) contained no control byte, so `ControlByteTest` replaces it |
| `RenderExternalTextTest` | 3 | the external journal's three shapes (§7 of the table) | the two rewritten expectations are red at `T2`'s parent (§6) |
| `MonitorTailHumanReadableTest` | 2 | the tail reset and delta carry rendered lines, not raw JSONL | none added — unchanged by `T3` |
| `StoredFixtureTest` | 3 | the fixture is stored data: JSON round-trip, label coverage, no capture call | `test_the_builder_never_captures` runs the same AST scan over the real builder and over a planted `writer.capture(...)` source |
| `SentinelTest` | 5 | the sentinel is masked on the tail reset, the tail delta, the CLI and the MCP text, and sits in a rendered field | `test_the_sentinel_sits_in_a_rendered_field_not_an_envelope_key` rejects a planted top-level envelope key **and** a planted `params.api_key` |
| `RedactionPlantedViolationTest` | 7 | each redaction gate is called, and removing a gate reddens the sentinel property | this class **is** the control for both `SentinelTest` and the invariant; each method makes the evidence redden or shows a gate doing its work |
| `ControlByteTest` | 4 | one physical line: no ESC, no BEL, no `[31m` remnant, no control byte, no trailing space | `test_the_withdrawn_clip_reddens_on_the_same_fixture` runs the withdrawn `clip()` on the same bytes and finds all three |
| `ReaderCompletionTest` | 2 | the body reader reads `text` **or** the ACP `content` shape | `test_the_old_flat_text_fixture_renders_an_empty_agent_for_the_withdrawn_reader` |
| `SixProducerEqualityTest` | 1 | six producers, one record set, equal width, byte-identical lines | the expected list is asserted against a literal table shape and against `len(records)`, so an empty or shared-wrong producer cannot pass; `planted_violations.py` plant 5 diverges one producer |
| `SkipSetTest` | 3 | the skip set by set equality against a declared constant | `test_un_skipping_one_test_reddens_the_set_equality` |

## 4. The eight assertions that encoded the withdrawn shape

`T2`'s note (§10) lists the eight. They were **rewritten to the frozen table**,
not weakened: every one now asserts the whole line or the whole list rather than
a substring. "Parent" is `b2bfd7f` (T2's parent); the parent's renderer was
extracted with `git show` into a temporary package and run against the same
fixtures, so the column is a measurement, not an inference.

| # | Test | Withdrawn expectation | Now asserted | Frozen-table clause |
| --- | --- | --- | --- | --- |
| 1 | `RenderSessionUpdateTest.test_tool_call_update_with_content` | `TOOL [] -- first output line second line` | `TOOL [-] - id=call-1 -- first output line second line` | §4 `TOOL` row: `-` in every absent segment; title falls back to `id=<toolCallId>` before `-`; `R-A-01` (b) |
| 2 | `…test_tool_call_update_status_on_content_tool_call` | `TOOL [completed] Run tests` (substring) | whole line `… TOOL [completed] - Run tests` | §4 `TOOL` row: the kind prints `-` when the record carries none |
| 3 | `…test_bare_tool_call_update_falls_back_to_tool_call_id` | `TOOL [completed] id=call-9` | `TOOL [completed] - id=call-9` | §4 `TOOL` row: status, kind, title are three segments, each printable as `-` |
| 4 | `…test_tool_call_update_keeps_id_only_when_no_title_and_no_text` | `TOOL [] -- out` | `TOOL [-] - id=call-1 -- out` | §4 `TOOL` row, same clause as row 1 |
| 5 | `RenderHygieneTest.test_render_text_line_labels_a_non_json_line_raw` (was `…passes_non_json_through`) | `not json at all` / `123` | `RAW not json at all` / `UPDATE - 123` | §4 `RAW` row; `R-A-01` (d): a kind the set does not name takes `UPDATE` |
| 6 | `…test_render_text_lines_window_and_blanks` | `garbage line` | `RAW garbage line` | §4 `RAW` row, same clause as row 5 |
| 7 | `RenderExternalTextTest.test_vibe_journal_line_uses_external_renderer` | contains `USER_MESSAGE` | `42 <- UPDATE user_message {"text": "hi"}` (equality) | §7 of the table: the journal's own kind takes the shared `UPDATE` shape; `R-A-01` (a) |
| 8 | `…test_codex_rollout_line` | contains `RESPONSE_ITEM` | `14:10:43 <- UPDATE response_item {"kind": "message"}` (equality) | §7 of the table, same clause as row 7 |

Four of the eight changed because `R-A-01` (b) made `-` printable in every
segment of `TOOL`; two because `R-A-01` (d) gave a non-JSON stored line the
`RAW` label instead of passing it through; two because the external journal lost
its second, upper-cased label family.

Measured, `.venv/Scripts/python.exe build/previews/renderer-evidence/rewritten_assertions.py`
(9 expectations from 8 tests; the `RAW` test has two):

```text
parent: red 9 of 9
current: red 0 of 9
```

## 5. The reset/delta sentinel

`fixtures.SENTINEL` = `SENTINEL7f3a`, the value of `api_key` inside the payload
of a record whose kind (`futureKind`) the closed label set does not name. The
frozen table renders such a record as `UPDATE <kind> <clipped JSON>`, so the
secret sits in a field the renderer **prints**.

Two rules, both asserted:

1. **Never on a top-level envelope key.** A secret on one would be masked by the
   capture path of any real run and would prove nothing about rendering
   (`SentinelTest.test_the_sentinel_sits_in_a_rendered_field_not_an_envelope_key`).
   The path of the secret is `(record, "params", "update", "api_key")`; the
   control rejects a top-level `api_key` and a `params.api_key`.
2. **One assertion per path.** `SentinelTest` has one method per production path,
   four in total: the tail reset load (`MonitorModel._tail_reset` through
   `_refresh_tail`), the tail delta (`_tail_append` through the same), the CLI
   (`views.transcript_text` at `TRANSCRIPT_WIDTH = 80`) and the MCP text
   (`mcp._call_tool("orchestration_transcript", …)`). Each asserts the sentinel
   is absent **and** `"api_key": "***REDACTED***"` is present, so the line is
   shown to be masked rather than truncated.

`api_key` is the payload's **first** key on purpose: `fit()` keeps only the head
of an `UPDATE` line's detail at 80 columns, so a secret further right would be
dropped by the width step, a leak would be invisible on the fitted line, and the
assertion could not fail. The fixture records that reason where the reader sees
it.

`RedactionPlantedViolationTest` is the meta test the plan asks for, split per
call site because `redact()` recurses through its own module global:

| Method | Instrument | Expected |
| --- | --- | --- |
| `test_the_reset_path_calls_the_gate_on_the_unredacted_record` | spy on `monitor.redact` | the gate is called and every call sees the stored secret; the lines are masked (two calls in the measured code: the diagnostics snapshot and the rendered lines) |
| `test_the_renderer_gate_alone_masks_the_reset_lines` | `monitor.redact` → identity | still masked, so the renderer's own gate holds the invariant on its own |
| `test_the_reset_property_reddens_when_both_gates_stop_redacting` | both gates → identity | the sentinel appears: the property can fail |
| `test_the_delta_property_reddens_without_the_gate` | `transcripts.redact` → identity | the delta line carries the sentinel |
| `test_the_views_gate_is_called_and_the_renderer_gate_alone_still_masks` | spy on `views.redact`, then identity | called; masked with its own call disabled |
| `test_the_cli_and_mcp_text_redden_when_both_gates_stop` | `views` and `transcripts` → identity | both surfaces print the sentinel |
| `test_every_surface_masks_once_the_gates_are_restored` | none | the patches are scoped: the next call is masked again |

## 6. Control bytes, and the fixture that contains them

`fixtures.control_byte_records()` stores a chunk whose text is
`colour ESC[31mred ESC[0m bell BEL tab\there cr\rhere nl\nhere`, a thought with
`ESC[1m`, and a stderr payload with `ESC[33m` and a BEL; `control_byte_raw_line()`
adds a non-JSON line with ESC and BEL. `ControlByteTest` asserts, on the bytes
the fixture **contains** (plan §4.13's replacement for the check that could not
fail):

- the fixture carries ESC, BEL and `[31m`
  (`test_the_fixture_contains_the_bytes_it_asserts_about`; the class has 4 items);
- no rendered line at width 80, at no width, or through `render_text_lines`
  carries ESC, BEL, a `[31m` remnant, any byte below `0x20` or `0x7f`, a trailing
  space, or is empty (10 lines over 3 records and 1 raw line);
- the escape sequence is removed **whole** while the text survives:
  `14:10:43 <- session/update  AGENT colour red bell tab here cr here nl here`;
- the withdrawn `" ".join(text.split())` leaves `[31m`, ESC and BEL on the same
  input, which is the planted violation.

One honest residue: `str.split()` treats `\x1c`–`\x1f` as whitespace, so a
renderer that collapsed whitespace alone would also drop those four; the fixture
uses ESC and BEL, which it does not drop, and the property is asserted per line
rather than by the difference between two implementations.

## 7. The reader completion, pinned both ways

`ReaderCompletionTest` uses `fixtures.flat_text_item()`: an `agentMessage` item
whose body is carried only in the ACP `content` shape. The withdrawn reader read
`item["text"]` and nothing else, so the same stored record rendered as a label
with **no body**; the current reader reads `text` or `content` (frozen table,
`AGENT` row) and renders it.

| Side | Line |
| --- | --- |
| withdrawn reader (planted) | `AGENT ` — a label, a space, no body, and trailing-spaced, which two frozen rules forbid |
| current renderer | `14:10:43 <- item/completed  AGENT the body the flat reader never saw` |

Both sides are asserted, so the completion is pinned rather than claimed: a
reader that reverts to the flat field reddens the first assertion of the pair.

## 8. Six producers at equal width

`SixProducerEqualityTest.test_six_producers_agree_on_one_stored_set_at_equal_width`
runs the 17 stored records through `R-A-02`'s six producers at
`TRANSCRIPT_WIDTH = 80` — `views.transcript_text`, `transcripts.render`,
`transcripts.render_text_line`, `views.follow_transcript`, `external.render_external_text`
and the tail queue (`MonitorModel._tail_reset`) — and requires line-for-line
equality with `transcripts.render` **and** 17 lines from each. `--follow` is
driven with an injected `sleep` that raises `KeyboardInterrupt`, the documented
`Ctrl+C` path, so its first window is captured without polling and without a
terminal.

The equality is not the only assertion: the expected list must contain the
literal `TOOL` line of the frozen table, so six producers agreeing on a wrong
renderer cannot pass. `planted_violations.py` plant 5 makes one producer diverge
and the test reddens with `1 != 17`.

## 9. The skip set, measured

Measured on the host of §1 with the plan's own command, grepping the skip lines:

```text
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t . -v 2>&1
```

- `grep -o "skipped '[^']*'" | wc -l` → **11**
- the summary line → `OK (skipped=11)`
- composition → `6` `the pty harness needs a POSIX pseudo-terminal`, `1` `a Windows interpreter cannot deny read access to a 0000 file`, `4` `a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition`

The plan says 12. The measurable number at this tree is **11**: the plan's figure
was written before `T5` removed two skips and `T1b-1a` removed one (the brief for
this task states both), and this note records the measured value rather than the
plan's numeral. `DECLARED_SKIP_COUNT = 11` and `SKIPPED_TESTS` (11 ids, 3
reasons) are the pin; `SkipSetTest.test_the_declared_set_is_the_measured_set`
compares them by **set equality** against a load of the whole suite:

| Test id | Reason |
| --- | --- |
| `test_achat_confirm.ConfirmationOnATerminalTests.test_a_negative_or_empty_answer_cancels_identically_for_every_verb` | the pty harness needs a POSIX pseudo-terminal |
| `test_achat_confirm.ConfirmationOnATerminalTests.test_yes_applies_a_retry_and_audits_the_ordinal_it_created` | the pty harness needs a POSIX pseudo-terminal |
| `test_achat_confirm.ConfirmationOnATerminalTests.test_yes_applies_the_stop_after_the_scope_was_echoed` | the pty harness needs a POSIX pseudo-terminal |
| `test_achat_confirm.InteractiveGateTests.test_a_terminal_on_stdout_only_is_not_enough` | the pty harness needs a POSIX pseudo-terminal |
| `test_achat_confirm.InteractiveGateTests.test_rotation_refuses_confirm_on_a_terminal_too` | the pty harness needs a POSIX pseudo-terminal |
| `test_achat_exitcodes.UnreadableStoreTests.test_a_mode_zero_database_is_one_error_line` | a Windows interpreter cannot deny read access to a 0000 file |
| `test_achat_state.PermissionTests.test_a_root_that_cannot_be_probed_is_unmeasured` | a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition |
| `test_achat_state.PermissionTests.test_a_transcript_that_grants_group_access_is_degraded` | a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition |
| `test_achat_state.PermissionTests.test_an_absent_root_is_unmeasured` | a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition |
| `test_achat_state.PermissionTests.test_an_owner_only_root_is_enforced` | a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition |
| `test_achat_token_surface.TokenChannelTests.test_stop_with_a_valid_token_on_a_terminal_never_prompts` | the pty harness needs a POSIX pseudo-terminal |

Two controls, because two things can go wrong:

- `test_un_skipping_one_test_reddens_the_set_equality` un-marks one **really
  skipped** test (a `unittest.mock.patch.object` on the test function's
  `__unittest_skip__`, restored on exit; the test body never runs, so no
  terminal is needed), re-measures, and requires the measured set to lose
  exactly that id and to differ from the declared set. Nothing on disk is
  edited: `tests/test_achat_*.py` is not this task's.
- `test_the_declared_count_is_the_declared_set` pins the count (11), the number
  of distinct ids (11) and the number of distinct reasons (3), so editing one
  side of the pin alone reddens.
- Outside the module, `planted_violations.py` plant 6 drops one id from the
  declared constant and the set equality reddens.

The maintenance rule is in the test docstring: the task that adds or removes a
skip re-measures with the command above and updates the pin.

## 10. Executed twice: both runs

Plan §4.10 requires the evidence at `T2`'s parent and at the synchronized commit.
No git write was used and no worktree was checked out; the parent was reached by
extraction, which keeps the two other writers' files untouched.

**Where the harness lives.** The three scripts named below are under
`build/previews/renderer-evidence/`, which `.gitignore` excludes (`/build/`), as
`T2`'s preview script is. They are not part of the commit, so the runs are
reproducible only while that directory is present; the **committed** half of the
same evidence is the in-module meta tests of §3–§8, which need no script and are
what a reviewer in a fresh clone can run.

| Run | Command | Result |
| --- | --- | --- |
| Parent, five measured properties | `.venv/Scripts/python.exe build/previews/renderer-evidence/red_then_green.py --impl parent` | `green 0, red 5`, exit 1 |
| Current tree, the same five | `… --impl current` | `green 5, red 0`, exit 0 |
| Parent, the eight rewritten assertions | `.venv/Scripts/python.exe build/previews/renderer-evidence/rewritten_assertions.py` | `parent: red 9 of 9`, `current: red 0 of 9` |
| Planted violations, six | `.venv/Scripts/python.exe build/previews/renderer-evidence/planted_violations.py` | `plants that reddened the evidence: 6 of 6`, exit 0 |
| This module | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_orchestration_transcripts` | `Ran 57 tests`, `OK` |
| Whole suite, this tree | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1171 tests`, `OK (skipped=11)` |

The parent run reddens exactly plan §4.10's five: control bytes, `TOOL`
kind/title, `USAGE` field parsing, stderr clip and reset redaction. The parent's
lines are quoted in the run's own output; the reset one is the whole point —
`UPDATE futureKind {"sessionUpdate": "futureKind", "api_key": "SENTINEL7f3a", …}`
— because the parent's `_tail_reset` called `render(recent)` with no redaction
(`git show b2bfd7f:orchestration/monitor.py`, `_tail_reset` caller) and the
parent's `render` had no gate either.

The suite total in the last row is a moving number while the other two writers
are live: `Ran 1090 tests` at the start of this session, `Ran 1169` and
`Ran 1171` later. One run in between reported `FAILED (failures=1, skipped=11)`
and the next run of the same command, about a minute later, was `OK`; that
failure was in a module outside this task's ownership, appeared while another
writer's file changed, and is not attributed to this landing either way. The
module under this task reported `Ran 57 tests`, `OK` in every run of this
session, including the one with the transient failure elsewhere.

## 11. What this evidence does not cover

1. **No real terminal.** The CLI and MCP rows are exercised at the call the
   surfaces make — `views.transcript_text(..., width=TRANSCRIPT_WIDTH)` and
   `mcp._call_tool("orchestration_transcript", …)` — not through `argparse`, not
   through `python -m orchestration transcript`, and not on a TTY. Exit codes,
   `--raw`, `--last` and the four states are other modules' and `T2`'s preview
   script's evidence, not this note's.
2. **No browser and no GUI pane.** Contrast, zoom, screen-reader traversal and
   browser-side rebinding stay `BLK-WEB-RENDER`; the Tk pane (`wrap`, `xview()`,
   the 300-character token) is `T2`'s preview script, which is git-ignored and
   not a committed test, so this landing claims no in-process Tk measurement.
3. **No POSIX measurement.** Eleven tests skip on this host and four of them are
   the at-rest permission controls; `BLK-POSIX-MODE-01/02` keep their reopen
   trigger. Nothing here says "suite green" without "win64 only" in the same
   sentence.
4. **The skip measurement reads load-time markers.** A `self.skipTest()` that
   fires inside a test body is only observable by running that test. Six such
   call sites exist outside this module (measured: `cd tests && grep -rn
   "self.skipTest(" *.py` → 7 lines, one of them this module's docstring:
   `test_achat_exitcodes` 1, `test_achat_state` 2, `test_achat_token_surface` 1,
   `test_acpgen_packaging` 1, `test_spec_truthup` 1) and none fired at this tree,
   which is why the load-time set (11) and the run's `skipped=11` agree. A
   body-level skip that fired would make the two numbers disagree, and the
   disagreement — not this test — would be the finding.
5. **`ENVELOPE_KEYS` is this test's own statement** of an envelope's top-level
   keys, not a set read out of the authority. `T2b` is the task that reads a
   closed key set from the authority; §4.13's "read it, do not restate it" rule
   applies there, not here, and this note does not claim otherwise.
6. **The redaction gates are asserted for the key-set stage only.** `R-A-03`'s
   eight *shapes* (`sk-…`, `eyJ…`, `scheme://user:pass@`, …) are `T2b`'s; the
   sentinel uses `api_key`, a key-set name, so this evidence says nothing about
   the shape stage and does not pretend to.
7. **`fit()`'s width behaviour is asserted only where this module needs it.**
   The six-producer test asserts equality at 80 and the `USAGE` row asserts the
   head-only overflow; the companion property "a line over 80 exists only when
   it carries a preserved token" is `T2`'s preview check, not a committed test.
8. **No coverage percentage is claimed.** No coverage tool was run for this
   landing; the plan does not ask for one and none of the figures above is a
   coverage figure.

## 12. What the second `tester` session and the `itso` should look at

- **The sentinel is in a rendered field, not an envelope key.** If a reviewer
  reads it as a capture-time concern instead, the meta tests in
  `RedactionPlantedViolationTest` are the ones to re-run.
- **The `api_key`-first fixture choice** (§5): it is a deliberate fixture
  property, not a renderer property, and the note says so where the assertion
  lives.
- **The declared skip pin** (§9) will redden for any later task that adds or
  removes a skip. That is the intended behaviour, not a defect, and the command
  to re-measure is in the docstring and here.
- **`T2`'s table is unchanged by this landing.** `T3` asserts the table; if a
  row is wrong, the correction is `T2`'s to make, and this note's shapes are
  cited from it.

## 13. Signature

Signed by the **tester** for `T3`, on the host of §1 and the pin of §1: the
stored fixtures, the sentinel, the control-byte set, the reader control, the
six-producer equality and the skip set are asserted, each with a control that
reddens. This note claims **no** approval from the second `tester` session or the
`itso`; both remain pending, and a later commit — or a later spec write that
changes what this evidence cites — voids this signature.
