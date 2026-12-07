# Absorbed commits — `69902f5`, `a116679`, `61a24be`, `37e826e` (T0)

Record of the three commits (four SHAs) that landed on `task/acpgen-v2.3.0` while
the plan was under review, and the operator's decision **O-1 = RATIFY** (plan
§1.3, §5.1). Content owner: `tester`; reviewer: `itso` (plan §3, §4.1). Written
by the Documentalist as `T0`'s single writer. Authority at the time of writing:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec),
`authority@c688a1b4` = 2667 lines.

Host for every suite figure: win64, CPython 3.14.7 (MSC v.1944 64-bit,
Windows-11-10.0.26300-SP0). `git` plumbing measurements are host-independent.

## 1. The verdict this record carries

Quoted from plan §1.3, verbatim:

> The verdict those records must carry verbatim is **"authorised as present, not
> as conformance"**. The ratification is **not a security exception**: OD-8
> stands, the ITSO's rule-2 precedence is not overridden, the security verdict
> stays **FAIL**, and the unmet conditions travel into the enumerated `IT-`
> closure rows.

Three consequences, stated so the note cannot be read for more than it says:

1. The four commits are **authorised to be present** on the branch. Nothing in
   them is certified correct, and no acceptance check may cite this note as
   evidence of conformance.
2. `a116679` **closes none** of the enumerated `ITSO` conditions (plan §6,
   §8). The conditions stay open in
   [docs/tasks/plan-hygiene.md](plan-hygiene.md) sections 7 and 8.
3. The security verdict is **FAIL** and no sentence of this note claims an
   approval. See `plan-hygiene.md` section 8 for the ITSO's own words.

The operator's reasoning, recorded rather than assumed (plan §1.3): the branch is
published, `AGENTS.md` bars force-pushing it, a revert would delete 94 lines of
normative text that Q1, Q3, OD-8 and OD-16 rely on, and both `team_lead.md` and
`agents/spec_specialist.md` bar the silent deletion a revert implies. The
residual defect was **authorisation, not content**.

## 2. `69902f5` — restore the merged 2489-line `spec/acpgen.spec`

| Field | Value |
| --- | --- |
| SHA | `69902f56506446c4222f767f878000982fbb13a0` |
| Parent | `32a998dfd6fc602e43a6acb21106b26fbf341222` |
| Author / committer date | `2026-12-05T17:44:51+01:00` (both) |
| Subject | `fix(spec): restore spec/acpgen.spec to the merged 2489-line content` |
| Disposition | **Done**, authorised by the OD-5 answer |

`git show --stat --format='' 69902f5`:

```
 spec/acpgen.spec | 2759 ++++++++++++++++++++++++++++++++++++++++++++++++------
 1 file changed, 2478 insertions(+), 281 deletions(-)
```

Per-file numstat — `git show --numstat --format='' 69902f5`:

```
2478	281	spec/acpgen.spec
```

The `spec/acpgen.spec` blob, before and after:

| Point | Lines | sha256 |
| --- | --- | --- |
| `69902f5^` (the 292-line `acpgen2 v1.0.0` text) | 292 | `789baa78b6bc4747475921d324a92589f1d4f716982e17b2f38459c6bedfb281` |
| `69902f5` (the merged content) | 2489 | `328bd134a01b3d64e056b4c05b03606eac60057a50e133e6e4ae559e562e291e` |

`spec/acpgen_and_monitor.spec` is unchanged by this commit: 2587 lines,
`5533e4d69cdd2e0e0edd2a4ce469ade6b68871392dc57c76b3de4f19634574fe`, at both
`69902f5^` and `69902f5`.

**The preservation has a real object.** The 292-line text is not on any branch
tip, but it is committed at `32a998d`:

- `git cat-file -e 32a998d:spec/acpgen.spec` → exit 0.
- `git show 32a998d:spec/acpgen.spec | wc -l` → **292**.
- `git show 32a998d:spec/acpgen.spec | sha256sum` →
  `789baa78b6bc4747475921d324a92589f1d4f716982e17b2f38459c6bedfb281`.

Recovery of the merged text, for a future reader, is pinned to a blob as well:
`git cat-file blob 0a51818ca85c78f0a7f41afb89195d6696494e70` → 2489 lines, sha256
`328bd134a01b3d64e056b4c05b03606eac60057a50e133e6e4ae559e562e291e`, the same blob
as `97924a0:spec/acpgen.spec`. Working tree, index and `HEAD` agree for this path
today: `git show :spec/acpgen.spec | sha256sum` equals
`git show HEAD:spec/acpgen.spec | sha256sum` (both `328bd134…`), and nothing is
staged.

## 3. `a116679` — orchestration renderer and GUI selection follow

| Field | Value |
| --- | --- |
| SHA | `a1166796b435852e66fa4b3979e1d60da41dc3cd` |
| Parent | `69902f56506446c4222f767f878000982fbb13a0` |
| Author / committer date | `2026-12-05T17:48:16+01:00` (both) |
| Subject | `feat(orchestration): human-readable transcripts and GUI selection follow` |
| Disposition | **Ratified as baseline**, with two reviews pinned to that exact SHA |

`git show --stat --format='' a116679`:

```
 docs/monitoring.md                              |   2 +-
 docs/tasks/agent-selection-drives-transcript.md |  63 +++++
 docs/tasks/transcript-human-readable.md         |  85 ++++++
 orchestration/external.py                       |  25 +-
 orchestration/monitor.py                        |  95 ++++++-
 orchestration/monitoring_gui.py                 |  29 +-
 orchestration/transcripts.py                    | 138 +++++++++-
 spec/acpgen_and_monitor.spec                    |  75 +++++-
 tests/test_orchestration_monitor_follow.py      | 132 +++++++++
 tests/test_orchestration_transcripts.py         | 340 ++++++++++++++++++++++++
 10 files changed, 956 insertions(+), 28 deletions(-)
```

The `956` in that block is Git's arithmetic over the ten files. Plan §1.1 strikes
it as a citable figure, so it appears here only as part of the verbatim command
output and is not used anywhere else in this note.

Per-file numstat — `git show --numstat --format='' a116679`:

```
1	1	docs/monitoring.md
63	0	docs/tasks/agent-selection-drives-transcript.md
85	0	docs/tasks/transcript-human-readable.md
24	1	orchestration/external.py
82	13	orchestration/monitor.py
26	3	orchestration/monitoring_gui.py
135	3	orchestration/transcripts.py
68	7	spec/acpgen_and_monitor.spec
132	0	tests/test_orchestration_monitor_follow.py
340	0	tests/test_orchestration_transcripts.py
```

Code and tests: `transcripts.py` +135/−3, `external.py` +24/−1, `monitor.py`
+82/−13, `monitoring_gui.py` +26/−3, and two new test modules of 132 and 340
lines. Two published notes are added under `docs/tasks/`. `docs/monitoring.md`
changes by one line. `spec/acpgen.spec` is untouched (still 2489 lines,
`328bd134…`).

The specification amendment it carries, `spec/acpgen_and_monitor.spec`, before
and after:

| Point | Lines | sha256 |
| --- | --- | --- |
| `a116679^` | 2587 | `5533e4d69cdd2e0e0edd2a4ce469ade6b68871392dc57c76b3de4f19634574fe` |
| `a116679` | 2648 | `426bd2cf14fc7382ee9217db68c59fcef30d4f20f3200df423f791b399ff57fd` |

That is +68/−7 = **75 changed lines** (the v1.12 renderer amendment, the v1.13
GUI follow amendment, the §13 rows and the Part A Status row). The amendment was
written **before** the `ITSO` reviewed it, which is the authorisation defect the
ratification addresses and does not repair.

## 4. `61a24be` and `37e826e` — the two-line agent change and the 19-line amendment

| Field | `61a24be` | `37e826e` |
| --- | --- | --- |
| SHA | `61a24be1d523f5ff403d5b8b22ffcb5517c2ac51` | `37e826ea315bf77c48b88f6b195ab6a1f5f4cfbc` |
| Parent | `a1166796b435852e66fa4b3979e1d60da41dc3cd` | `61a24be1d523f5ff403d5b8b22ffcb5517c2ac51` |
| Author / committer date | `2026-12-05T17:53:19+01:00` | `2026-12-05T17:54:01+01:00` |
| Subject | `docs(agents): team_lead auto-follows role-endorsed recommended OD options` | `docs(spec): Part A v1.14 amendment backrefs the OD auto-resolve rule` |
| Disposition | **Ratified as baseline**; no prior review | **Ratified as baseline**; the 19 lines are repaired as `C10` in `T1b-1` |

`git show --stat --format='' 61a24be`:

```
 CHANGELOG.md        | 2 +-
 agents/team_lead.md | 2 +-
 2 files changed, 2 insertions(+), 2 deletions(-)
```

`git show --numstat --format='' 61a24be`:

```
1	1	CHANGELOG.md
1	1	agents/team_lead.md
```

`git show --stat --format='' 37e826e`:

```
 spec/acpgen_and_monitor.spec | 19 +++++++++++++++++++
 1 file changed, 19 insertions(+)
```

`git show --numstat --format='' 37e826e`:

```
19	0	spec/acpgen_and_monitor.spec
```

The specification blob at both points:

| Point | Lines | sha256 |
| --- | --- | --- |
| `61a24be^`, `61a24be` | 2648 | `426bd2cf14fc7382ee9217db68c59fcef30d4f20f3200df423f791b399ff57fd` |
| `37e826e^` | 2648 | `426bd2cf14fc7382ee9217db68c59fcef30d4f20f3200df423f791b399ff57fd` |
| `37e826e` (= `HEAD` at the time of writing) | 2667 | `c688a1b47b83423084f5d1f83bd7bef19664e8449404911e7b6a4839b1badcff` |

**Reviews:** none for either commit. Their compensating control is `C10`, owned
by `T1b-1` (plan §1.3, §4.3).

## 5. What the four commits did to code after `a116679`

- `git diff --name-only a116679 37e826e` → `CHANGELOG.md`, `agents/team_lead.md`,
  `spec/acpgen_and_monitor.spec`. **No code path changes after `a116679`.**
- `git diff --name-only a116679 0bbe670` → `CHANGELOG.md`, `agents/team_lead.md`,
  `docs/plans/acpgen-and-monitor-plan.md`, `spec/acpgen_and_monitor.spec`.
- `git diff --name-only 37e826e HEAD` (`HEAD` = `e26062a`) →
  `docs/plans/acpgen-and-monitor-plan.md` alone.

So the code, the tests and the two notes are exactly as `a116679` left them, and
every later commit is documentation, agent instructions or specification text.

## 6. The suite at these commits — command, host, and the 12 skips measured by id

The command every figure below belongs to (plan §4.0, §4.14):

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
→ Ran 963 tests in 35.3 s — OK (skipped=12), exit 0        [win64, CPython 3.14.7]
```

- The **963 / OK (skipped=12)** figure is `claimed by tester`, re-measured twice
  at the time (34.8 s and 39.8 s) with `git status --porcelain` empty before and
  after, and quoted in plan §1.1. This note does not re-run the whole suite; it
  measures the composition of the skip set instead, which is the part a reader
  needs to check.
- The **composition** is measured. Command, run at `e26062a` on win64 CPython
  3.14.7:

  ```
  cd tests && ../.venv/Scripts/python.exe -B -m unittest -v \
      test_achat_confirm test_achat_token_surface test_achat_state \
      test_achat_exitcodes test_static_scans
  ```

  → `Ran … tests`, `OK (skipped=12)`: the five modules that contribute a skip
  contribute **all twelve** of them.

| # | Test id | Reason string |
| --- | --- | --- |
| 1 | `test_achat_confirm.ConfirmationOnATerminalTests.test_a_negative_or_empty_answer_cancels_identically_for_every_verb` | `the pty harness needs a POSIX pseudo-terminal` |
| 2 | `test_achat_confirm.ConfirmationOnATerminalTests.test_yes_applies_a_retry_and_audits_the_ordinal_it_created` | `the pty harness needs a POSIX pseudo-terminal` |
| 3 | `test_achat_confirm.ConfirmationOnATerminalTests.test_yes_applies_the_stop_after_the_scope_was_echoed` | `the pty harness needs a POSIX pseudo-terminal` |
| 4 | `test_achat_confirm.InteractiveGateTests.test_a_terminal_on_stdout_only_is_not_enough` | `the pty harness needs a POSIX pseudo-terminal` |
| 5 | `test_achat_confirm.InteractiveGateTests.test_rotation_refuses_confirm_on_a_terminal_too` | `the pty harness needs a POSIX pseudo-terminal` |
| 6 | `test_achat_token_surface.TokenChannelTests.test_stop_with_a_valid_token_on_a_terminal_never_prompts` | `the pty harness needs a POSIX pseudo-terminal` |
| 7 | `test_achat_state.PermissionTests.test_a_root_that_cannot_be_probed_is_unmeasured` | `a Windows interpreter carries no POSIX owner-only mode: the verdict is DEGRADED by definition` |
| 8 | `test_achat_state.PermissionTests.test_a_transcript_that_grants_group_access_is_degraded` | same as row 7 |
| 9 | `test_achat_state.PermissionTests.test_an_absent_root_is_unmeasured` | same as row 7 |
| 10 | `test_achat_state.PermissionTests.test_an_owner_only_root_is_enforced` | same as row 7 |
| 11 | `test_achat_exitcodes.UnreadableStoreTests.test_a_mode_zero_database_is_one_error_line` | `a Windows interpreter cannot deny read access to a 0000 file` |
| 12 | `test_static_scans.GuiDenylistTests.test_gui_module_denylist` | `acpgen/gui.py has not landed yet (task G1)` |

Four distinct reason strings, twelve skips.

**Which skips are environment artefacts.** Rows 1–6 are artefacts of the host:
the pty harness needs a POSIX pseudo-terminal, which win64 does not offer, so
these tests are unasserted here and are exercised on a POSIX host. Rows 7–11 are
also host artefacts: a Windows interpreter has no POSIX owner-only mode and
cannot deny read access to a `0000` file. **Row 12 is not an environment
artefact**: it is a deliverable-dependent skip that `T5` removes when
`acpgen/gui.py` lands (plan §4.9, §4.11). Eleven of the twelve therefore say
nothing about code correctness on this host; the twelfth is a scheduled skip.

Rows 7–11 are the measured shape of `IT-3`: the `achat` at-rest permission
verdict and the mode-`0000` read refusal have no non-skipped assertion on the
acceptance host. The POSIX cross-check's own figure — "4 skips, of which 3 are
`git archive` export artefacts" — remains **`claimed by tester`**: the POSIX
interpreter carries no `yaml`, so that suite cannot be re-run there.

**The suite this note does not claim:** the 32 failures + 1 error on POSIX at
default umask are one fixture defect (`tests/test_acpgen_discovery_live.py` never
`chmod 0600`s the `conn.yaml` it writes) and are registered as
`BLK-POSIX-FIXTURE`; see `plan-hygiene.md` section 9. No figure from that run is
an acceptance result.

## 7. What is **not** verified by these commits or by this note

- **Rendered Tk.** The GUI code paths are asserted in-process or not at all on
  the acceptance host; no human saw the pane render, and `BLK-WEB-RENDER` denies
  contrast, zoom, screen-reader traversal and browser-side rebinding.
- **A real TTY.** Every terminal-interaction test that needs a pseudo-terminal is
  skipped on win64 (rows 1–6 above); `select --interactive` and the confirmation
  prompts are unproven on a real terminal (`BLK-TTY-INTERACTIVE`,
  `NT-TTY-SELECT`).
- **Oracle-backed paths.** No connection, no DDL, no initial load and no
  micro-batch ran: `BLK-ORACLE-05`, `BLK-ORACLE-06` and `BLK-ODT-07` stand. Every
  fixture in these commits is synthetic.
- **Any generic-reader conformance.** Plan §1.5 measures that the committed
  renderer meets four of the nine format conditions partly and five not at all,
  so `a116679` publishes a renderer that is measurably **not** human-readable,
  redacted or approved. Its completion is `T2`/`T3`'s work.
- **The per-sentence review record plan §4.1 asks the `tester` to supply** — a
  verdict per normative sentence of the 75 added lines, with reviewer role,
  session and files read, and the `ITSO`'s planted-violation results — exists
  **only in the phase transcript**, not as a repository artifact. This note
  records the gap rather than fabricating the table; `tester` and `itso` own that
  record, and plan §9 already says prior-phase findings are not repository
  artifacts.

## 8. Measurements

| Id | Command | Result |
| --- | --- | --- |
| A1 | `git show -s --format='%H%n%ad%n%cd%n%s' --date=iso-strict <sha>` for the four SHAs (git only) | the SHAs, dates and subjects in sections 2–4 |
| A2 | `git show --stat --format='' <sha>` and `git show --numstat --format='' <sha>` (git only) | the blocks quoted in sections 2–4 |
| A3 | `git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum` and `… \| wc -l`, for `a116679^`, `a116679`, `61a24be`, `37e826e^`, `37e826e` (git only) | 2587 / `5533e4d6…`; 2648 / `426bd2cf…`; 2648 / `426bd2cf…`; 2648 / `426bd2cf…`; 2667 / `c688a1b4…` |
| A4 | `git show <rev>:spec/acpgen.spec \| sha256sum` and `… \| wc -l`, for `69902f5^`, `69902f5`, `a116679`, `37e826e` (git only) | 292 / `789baa78…`; 2489 / `328bd134…`; 2489 / `328bd134…`; 2489 / `328bd134…` |
| A5 | `git cat-file -e 32a998d:spec/acpgen.spec`, `git show 32a998d:spec/acpgen.spec \| wc -l`, `… \| sha256sum` (git only) | exit 0; 292; `789baa78b6bc4747475921d324a92589f1d4f716982e17b2f38459c6bedfb281` |
| A6 | `git cat-file blob 0a51818c \| wc -l` and `… \| sha256sum` (git only) | 2489; `328bd134a01b3d64e056b4c05b03606eac60057a50e133e6e4ae559e562e291e` |
| A7 | `git show :spec/acpgen.spec \| sha256sum` vs `git show HEAD:spec/acpgen.spec \| sha256sum` (git only) | equal, both `328bd134…`; nothing staged |
| A8 | `git diff --name-only a116679 37e826e`, `… a116679 0bbe670`, `… 37e826e HEAD` (git only) | section 5 |
| A9 | `cd tests && ../.venv/Scripts/python.exe -B -m unittest -v test_achat_confirm test_achat_token_surface test_achat_state test_achat_exitcodes test_static_scans` (win64 CPython 3.14.7) | `OK (skipped=12)`; the twelve ids and four reason strings in section 6 |
| A10 | the full discovery command in section 6 | **963 tests, OK (skipped=12)** — `claimed by tester`; not re-run by this note |
