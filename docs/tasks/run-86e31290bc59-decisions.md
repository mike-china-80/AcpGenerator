
## Questions to the Project Lead: plan

- Question: Which Ollama Measure verdicts are barred from a run?
  Answer: Only 'Discussions only', refused at run creation and step start by one function; 'tools only' and 'not measured' stay selectable with a warning; amend R-OG-13.4.
- Question: vibe update prompts; how should the console update vibe?
  Answer: Fixed `uv tool upgrade mistral-vibe` only for a uv tool install, else tell the operator to run `vibe update`; the confirmation names the command and the spec records why.
- Question: Should the Test confirmation offer to test without updating?
  Answer: Yes: 'Update and test', 'Test only', 'Cancel'.
- Question: When does the wheel zoom the 3D view?
  Answer: Only when the graphic is focused or Ctrl is held; keep zoom buttons.
- Question: Allow 3D below 640 px?
  Answer: Yes: amend R-OG-63.4 and 69.7; opt-in, with 2D the default.
- Question: How are dev 'no impact' reasons quoted?
  Answer: Verbatim, only from a line holding both the exact role id and 'no impact'; otherwise say nothing is recorded.
- Question: Should a Windows console bridge to the WSL clients?
  Answer: No wsl.exe bridge: the console acts on the clients its own host resolves and says when one is not found.
- Question: Which vibe catalogue cache entry is used?
  Answer: The newest stored_at_timestamp; name source and date; record that it may belong to another credential.
- Question: Port the unmerged v2.9.4 spec draft?
  Answer: No; record the differences as reservations and add none to v2.9.6 scope.
- Question: Change orchestration/__version__?
  Answer: No, keep 1.17.0; the release version comes from the spec's first version row.
- Question: Fix the Windows idle watchdog in production or only in the test stubs?
  Answer: In production, excluding the baseline descendants, with a test that a later command still counts as running.

## Questions to the Project Lead: plan-review

- Question: team_lead: what in the draft plan is missing, weakened or out of order?
  Answer: Add the reader increment and move screenshot tooling early; cover every provider; reorder omission reasons; add the ITSO-296-09 clause; close the review loop. All folded in.
- Question: team_lead: what happens when a catalogue refresh is impossible?
  Answer: Absence is not established: start with a warning naming catalogue, date, source and error; a client refusal is not retried.
- Question: architect: do interrupt, omission, watchdog and model-check paths hold in the code?
  Answer: No: handle parallel waves and repeated signals, check never-reached first, add evidence routes, baseline the watchdog at handshake, and fix the declared-task model bypass.
- Question: developer: what are the failing tests, provider sources, vibe updater and the right Measure probe?
  Answer: Three watchdog plus one sqlite failure; openrouter, qwen and kimi have no agent; keep uv tool upgrade for vibe; make the second probe a real vibe-acp turn.
- Question: ux_analyst: what does the operator see on Ctrl+C?
  Answer: A stopping line, then a not-retried line with the retry command (not resume), exit 130; a second signal after 2 s forces exit.
- Question: ui_designer: how do items 3, 6, 7 and 8 look?
  Answer: Existing chips, tables and confirm dialog, no new tokens, stacked tables below 40rem; add the missing dialog CSS.

## L0 decisions and reservations (spec_specialist)

Each entry is applied by the specification of v2.9.6 and waits for no answer (phase dev).

- OD-1. When a catalogue refresh is impossible, the step starts with a warning and stale data does not refuse (`R-OG-80`). Reason: absence of a model is not established by an old list. Question to the operator: should an impossible refresh fail the step instead?
- OD-2. The second probe of "Measure" is a real `vibe-acp` turn (`R-OG-75`). Reason: a plain API call does not reproduce the empty final message. Question: is the cost of one real turn per "Measure" accepted?
- OD-3. Omission reasons follow the order never reached, delegation failed, dev "no impact", predates the record, agent does not report, passed with no delegation, no recorded reason (`R-OG-77`). Reason: the earlier cause explains the later ones. Question: is another order wanted?
- OD-4. A further Ctrl+C within 2 s is ignored (`R-OG-74`). Reason: a held key sends many signals and must not force exit before the record is written. Question: is 2 s the wanted delay?
- OD-5. vibe is updated with `uv tool upgrade mistral-vibe`, the command its own prompt runs, for a POSIX uv install only (`R-OG-79`). Reason: `vibe update` prompts and has no yes flag. Question: is running that command from the console accepted?

Reservations (owner; reopen condition):

- RS-1. The newest vibe cache entry may belong to another credential (developer; a wrong list is seen).
- RS-2. v2.9.4 draft differences are not ported: role totals, reasons written by the Project Lead, project removal, Consult link in the header, provider-reported default (spec_specialist; operator request).
- RS-3. No ITSO verdict, vulnerability feed or dependency audit at planning (ITSO; L10).
- RS-4. Updates install unverified latest code (ITSO; accepted since the operator starts them).
- RS-5. The `ollama_container.sh` image is pinned by tag and its volume accepts a host path (developer; L10).
- RS-6. The UI contract has no rendered specimen or computed contrast (ui_designer; L4-L8 screenshots).
- RS-7. `agents kill` is retried like a crash (architect; operator request).
- RS-8. Lazy helper processes still count as running commands (developer; a hung turn is seen).
- RS-9. The short "Measure" probe may pass a model that fails a long step (developer; such a failure).
- RS-10. `old_spec/acpgen_and_monitor.spec` is not yet amended for v2.9.4 to v2.9.6 (documentalist; the `S1-66` item at L10).

- OP-1 (developer, L1). `test_design_asbuilt` line anchors of `launch-surface.md` fail at `71245f2`, before L0; this is one failure more than the four the request names. Question to the operator: none, fix it in L1.
- OP-2 (developer, L1). The Windows `.venv` lacked `tzdata`, which `requirements.txt` declares: 17 tests failed for it. `tzdata==2026.6` was installed with the hash of `requirements.lock`; no tracked file changed. Question to the operator: none.
- RS-11. On `system/init` the process scan takes about 1.5 s on Windows; a command claude started within that scan would join the baseline and not count as running (developer; a long command is ended as idle).
- RS-12. Row 38 of `docs/design/as-built/launch-surface.md` cites line numbers in prose that no test reads and that are out of date (documentalist; L10).

## L2 decisions and reservations (developer)

- A step that passed although the signal arrived keeps `passed`; the run stops before the next step (`R-OG-74.1`, `74.5`).
- `R-OG-74.2` gives no wording for an interrupt in a usage wait or after a failed attempt: the console prints `Interrupted at step <step>. To continue: python -m orchestration retry <RUN_ID> <step>`, with `--acknowledge-uncertain` for an uncertain attempt.
- Ctrl+C in the web console's terminal reaches the runs it launched, which share its process group, and interrupts them. Intended.
- RS-13. `consult-run` records an interrupt on SIGINT only; Ctrl+Break ends it without a record (developer; a consultation left `running`).
- RS-14. A refused model is terminal at the two existing refusals (step check, agy and Ollama entry); the check for declared tasks is L3.
- RS-15. A forced exit does not end the agent process of a hung turn (developer; a process left behind).

## L4a and L3 (developer)

- OP-3. `vibe-acp --model x` (3.2.9) and `codex app-server --stdio --model x` (0.177.4) exit with "unrecognized arguments": a vibe or codex run with a chosen model cannot start, whatever the catalogue says (checked in WSL). Launch always fills a model. Not fixed: outside L4a and L3. Proposed: vibe `session/set_config_option` (`configId` `model`) after `session/new`, codex the `model` of `thread/start`; neither verified. Question: none; to be taken before the release.
- OP-4. At 390 px the "What will run" box of Launch is clipped on the right (present before this change).
- RS-16. vibe and codex have no verified wording for a refused model (`R-OG-80.4`), so such a failure is retried (developer; reopen with OP-3).
- RS-17. The refresh lock is per process: the console and a run may list the same agent at once (developer; a listing client that fails when run twice).
- The "cannot be selected" sentence stays for an agent with no way to take a model, and for agy and Ollama refusing at entry; a model absent from a fresh catalogue reads as `R-OG-80.2`.

## OP-3 closed (developer)

- OP-3 is fixed: vibe takes the model with `session/set_config_option`, codex with `thread/start`;
  both verified with the installed clients (task note). agy and claude were already right.
- RS-16 is closed: both refusals are verified and end the step without a retry.
- RS-18. vibe 3.1.5 and 3.2.2 may save the chosen model to the operator's vibe configuration
  (read from source, not run) (developer; an operator runs an old vibe).

## L4 decisions and reservations (developer)

- `qwen` and `kimi` join `backends.CATALOGUE_KINDS` so that "Test" stores their lists like the
  others (`R-OG-78.1`); no agent picker offers them.
- "Plan:" and "Pay-as-you-go:" are on the Mistral card only: only `vibe-app-server` reports them.
- The count reads `1 models detected.` for one model: the wording of `R-OG-78.4` is kept.
- RS-19. The card header may read "version not reported" until the page is loaded again after the
  first usage read (present before L4) (developer; an operator request).
- RS-20. At 390 px the closed model select clips the end of "(recommended)" (ux_analyst; L10).

## L5 decisions and reservations (developer)

- opencode, qwen and kimi read `This client has no update command.`: none is installed here and
  no update command of theirs is verified (the opencode CLI page documents none).
- The command shown and run carries full paths (`/…/claude update`, `/…/uv tool upgrade mistral-vibe`).
- vibe is upgraded only when its executable resolves under `~/.local/share/uv/tools/mistral-vibe`;
  a custom `UV_TOOL_DIR` reads the "run `vibe update`" sentence, because the updater's environment
  does not carry that variable.
- The reservation is a lock on `client-update.lock` in the state folder, so it ends with its process;
  `start`, `resume`, `retry`, `create`, Launch and Consult refuse under it.
- RS-21. A console closed during an update leaves the updater running without the reservation
  (developer; an update is found running after a restart).
- RS-22. On Windows a process whose parent has already exited is not reached by the tree kill
  (developer; a left-over process is seen).
- RS-23. `sandbox run` is not refused during an update (developer; a sandbox run meets one).
- RS-24. A consultation left `running` with no lock stops counting after 60 s (developer).

## L6 decisions and reservations (developer)

- The second probe runs on a scratch `VIBE_HOME` with a 600 s limit and refuses every permission
  request; reading a file in its folder needs none (seen with vibe 3.2.9). Once the prompt is sent,
  any failure reads `tools only`; before that, `not measured`.
- The `ollama` agent's environment is the allowlist of the claude child, plus the display variables
  of a sandbox run. Proxy variables are not passed: the endpoint is loopback.
- A verdict comes only from the console's own record. The native-tool flag of the seeded host state
  no longer gives one, and the card's "Scope" column (OpenCode) is removed.
- A run with no model named takes the first installed one (`R-OG-73.2`); if that one is
  `Discussions only` the run is refused by name. The pickers preselect the first model that may run.
- RS-25. One probe is one sample: `qwen3.5:9b` passed 1 of 4 real turns, the other three ended with
  an empty message (developer; a verdict changes between two Measures, or a `can hold a step` model
  fails steps).
- RS-26. At 390 px the closed model select clips a long verdict; the `tools only` warning repeats it
  under the field, the other verdicts show in the opened list (ux_analyst; L10).

## L7 decisions and reservations (developer)

- "The step <step> passed with no delegation reported." is told when no delegation went to that
  link's role, even if the step reported others; the evidence says how many, and none to the role.
- An "answers", "approves" or "rejects back" link asks about the role it starts from; a reply whose
  delegation was answered reads "No recorded reason" (only delegations are recorded).
- A run awaiting approval, or with a pending step, "stopped" at it; a usage wait "is still running".
- "evidence no longer present" is told for the plan file of a dev run whose plan step passed; no
  other file is known to have existed.
- RS-27. A "no impact" line is matched on the role id alone, so a line about several roles is quoted
  for each of them (developer; a misleading quote is seen).
- RS-28. The 2D map has no click detail: its sentence is in the arrow's title and in the list
  (ux_analyst; an operator request).

## L8 decisions and reservations (developer)

- The floor holds phase (left to right) and role (back to front); height is the model. The plan put
  roles vertical: with one model per run that is a flat sheet, which the operator rejected.
- The view is refitted to the frame at every draw, so a turn never leaves the drawing out of it.
- `test_web_hygiene` now counts five `.focus(` calls (two are the 3D view's), and the map test of the
  640 px hide rule now asserts it is gone (`R-OG-76.6`).
- RS-29. On a phone a far turn makes the drawing small (developer; an operator request).
- RS-30. The 3D behaviour in the browser has no test in the suite, which has no browser driver
  (tester; a 3D regression is seen).

## L10 review (tester, ITSO, spec_specialist at `30fe6c5`)

Verdicts at `30fe6c5`: tester reject (R-OG-73.4 only), ITSO pass with reservations in dev (1 Medium),
spec_specialist not conform (B1, the 3D axes). Fixed: the three blocking or Medium findings, the
tester's F2 to F5, ITSO F3 and F5, and the specification wording B1 and N1 to N9.

- OD-6. A read-only step of `vibe` or `ollama` now refuses every permission request (`R-OG-73.9`,
  ITSO-296-12), as `agy` did. Reason: a model misled by repository text could otherwise run a command
  during review. Question to the operator: a `vibe` or `ollama` validate step can no longer run a
  command that needs approval (for example a test run); is that accepted? No real `vibe` step was run.
- OD-7. The web Launch page now passes its per-role choices to the run (`--role`); it dropped them
  since before v2.9.6. Reason: a control that does nothing. Question: none.
- RS-31. Measure, "Test" and a catalogue refresh can start a client while it is updated (ITSO F2; an
  update breaks one of them).
- RS-32. The Consult preview may refresh a catalogue, so it can start a listing command before the
  send is confirmed (ITSO F4; developer; an operator objects).
- RS-33. The qwen and kimi readers open the client's settings file, which may also hold a key; only
  model names are returned (ITSO F6; `R-OG-78.2`; either client is installed).
- RS-34. The update command is resolved again at the POST and may differ from the path shown; the
  DevTools port of `tools/shoot.py` is open to local users during a capture; the container image is
  pinned by tag and runs as root (ITSO F7; a shared host is used).
- RS-35. Vendor advisories of Microsoft, Python, Node.js and Oracle were not consulted (ITSO F8;
  blocks a `prod` approval).

## L10 re-check at `244fa0a`

spec_specialist: conform. ITSO: pass with reservations (dev). Tester: reject, the analysis table was
cut off on phones; fixed (rows stack below 48rem), and the proxy-password pattern narrowed (tester F2,
F3). Recorded:

- RS-36. A password holding `/` or a space, before a host with no scheme, is not masked (developer; such
  an updater message is seen).
- RS-37. With readers that never pause, a register save can still raise `PermissionError` on Windows
  (developer; `projects add` fails).
- RS-38. Masking a very long updater line is slow in the older `redact_text`; the updater's output is
  cut before it (developer; a slow card).
- RS-39. `R-OG-73.9` governs only requests the client sends; a tool that vibe's own settings approve is
  not stopped. A consultation may accept when the operator allowed commands (`R-OG-59.2`), which the
  clause does not say (spec_specialist; next write of the pair).
- RS-40. A model name with one trailing newline passes `CHOICE_PATTERN` (developer; before v2.9.6).
- RS-41. Specification notes for the next write: `R-OG-63.4` has no inline amendment note; `R-OG-73.9`
  sits in the Ollama section; case 6 of `R-OG-77.2` reads oddly when other roles were reported.

## L10 last sweep (developer)

- RS-42. The Runs list (`/`) scrolls sideways at 768 px and prints its dates one character per line.
  `main` does the same (both measured 843 px in 768). Not changed: older than this release. Question to
  the operator: fix in the next release, or now? (developer; the operator asks).
- RS-43. Consult scrolls sideways at 320 and 390 px (its table of consultations, 445 px), as on `main`.
  Not changed, same question (developer; the operator asks).
- RS-44. The narrowed password pattern keeps what follows `@` when it reads as a version, so a password
  before a host written as one to three numbers is shown (ITSO-2, ITSO-3; no real proxy is so named).

- RS-45. At 390 px some words of the map list split mid-word (tester at `a0603dc`; the phone rules are
  unchanged by the last diff) (ux_analyst; an operator request).
- RS-46. No test covers the narrow-screen breakpoints, the Ollama probe's earlier-clock case or the
  write service's quick stop (tester; a regression is seen).
