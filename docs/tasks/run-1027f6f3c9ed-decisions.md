
## Decisions taken at implement (dev, rule 10 — recorded, nothing blocked)

- Measured form of the Vibe CLI `/usage` read (owner: T1 first act, done 2026-12-31 on
  vibe 3.2.9): `vibe /usage < /dev/null` exits 1 with `Error: Interactive mode needs a
  terminal. Use -p/--prompt to run without one.` and an empty stdout (fixture
  `tests/fixtures/usage/vibe_usage_cli.txt`); `vibe -p "/usage"` sends the word as a
  prompt and spends a model call, so it is never used (ITSO A4). Question for the
  operator: none — the measured form is pinned and stub-asserted.
- CLI probe table (choice): the `/usage` probe lives in a new `bridge.PROVIDER_CLI_PROBES`
  table run before the app-server fallback inside `SOURCE_CLI`, instead of rewriting
  `PROVIDER_STATUS_COMMANDS["mistral"]`. Reason: `tests/test_carrier_figures.py` pins the
  historical carrier table in `docs/tasks/orchestrator-gui-v2.6.0.md` to the app-server
  argv; behaviour is identical (CLI first, RPC fallback in-source). Question for the
  operator: none.
- Reservation: ITSO §1 vulnerability-intel re-issue at the new spec blob (owner: ITSO, at
  the integration review of the synced commit). Reopen condition: the next landing. Accepted
  in dev with this reservation; not a blocker.
- Reservation: on vibe 3.2.9 the CLI probe never yields a window (the command is
  interactive-only), so the app server remains the source that reports the allowance on
  this host (owner: T1; reopen condition: a Vibe release with a non-interactive `/usage`
  form, then the measured form is re-captured into the fixture).

## Questions to the Project Lead: plan

- Question: Exact non-interactive form of the Vibe CLI /usage read?
  Answer: Measure `vibe /usage < /dev/null` on the host first and code against the captured bytes (fixture vibe_usage_cli.txt); prefer the non-interactive -p form; keep vibe-app-server account/read as in-source fallback (analyst/architect/developer/itso/spec_specialist all recommended this; ITSO A4: a wrong argv could spend allowance, so the measured form is pinned and stub-asserted).
- Question: Reword REFUSAL_NO_READING or keep it?
  Answer: Reword so it no longer asserts the CLI reported no percentage (e.g. 'No source gave a usage value for this provider.'), reachable only when CLI, app server, disk and interface all gave nothing; one sentence on both pages via usage_state (R-OG-89.1); the three test sites keep asserting the constant on the genuine no-source path.
- Question: Which WaveMascot-fork features are in v2.9.9 scope?
  Answer: Attention alert banner + per-event screen/sound Alerts card + existing full-operand confirmation dialog as the Allow/Deny/full-command analog. Declined: mascot personas (persona maps to the existing theme picker, per the design brief's no-decoration rule) and Telegram-style remote actions (non-loopback egress refused; hub stays GET/HEAD-only per R-OG-10.7). Recorded as operator questions with these recommended options.
- Question: Where do alert preferences persist?
  Answer: One owner-only JSON sidecar under the console root written only by the write service (write_json_owner_only, 0700/0600), served read-only — not localStorage (must be honoured at event time) and never ~/.vibe/ (ITSO C1, tester AC-b2).
- Question: Does the plan own orchestration/pins.py?
  Answer: No — R-OG-90 forbids a task owning a file the console does not merge; the PINS re-pin lands in its own commit after the spec write, outside declared tasks.

## Questions to the Project Lead: plan-review

- Question: Should the Telegram/remote-actions and mascot-persona declines be posed to the operator as open questions, or resolved by the Project Lead?
  Answer: Auto-resolved per team_lead rule 6: an active rule already determines them (REFUSAL_EGRESS bridge.py:203, R-OG-10.7 hub GET/HEAD-only, R-OG-6.2; persona decline endorsed by UX Analyst and UI Designer under rule 3), so they are recorded as auto with the determining rules cited, not posed. In dev (rule 10) this blocks nothing either way.
- Question: Does the draft plan pass R-OG-81.2 and are the Reconnaissance claims and UX/UI contributions accurate?
  Answer: Yes: exactly one acp-tasks block with 6 tasks each carrying id/depends_on/files, every increment prose headed by its task id and covered, shared serial files (server.py, views_json.py) named with owning tasks; all spot-checked code/spec/blob claims verified exact except LAUNCH_ENV_KEYS at :222 not :227 (corrected). Verdict: approve with the two edits, both applied.

## Questions to the Project Lead: plan-review

- Question: Does the draft plan pass R-OG-81.2 (one acp-tasks block, task-headed increments, named shared serial files) and are the Reconnaissance claims and UX/UI contributions accurate?
  Answer: Yes — team_lead subagent verdict: approve with no required edits; all structural checks PASS, every Reconnaissance line reference verified against the tree (LAUNCH_ENV_KEYS confirmed at bridge.py:222), UX/UI contributions match the banner + Alerts-card scope, decisions file consistent.
- Question: Should the Telegram/remote-actions and mascot-persona declines be posed to the operator or auto-resolved?
  Answer: Auto-resolved per team_lead rule 6 with determining rules cited (REFUSAL_EGRESS bridge.py:203, R-OG-10.7, R-OG-6.2; persona = theme picker per rule 3 UX/UI endorsement); recorded as auto, not posed — confirmed by the plan-review subagent.
- Question: Any unresolved material decision or required-role gap that should make this plan-review fail?
  Answer: No. In dev (rule 10) nothing blocks: dba_dwh_specialist recorded no-impact (no schema/pipeline change); the measured vibe /usage form and the ITSO §1 vuln-intel are recorded as reservations with owners (T1 first act; integration review), not operator questions.

## Questions to the Project Lead: plan-review

- Question: Does the draft plan pass R-OG-81.2 (one acp-tasks block, task-headed increments, named shared serial files) and are the Reconnaissance claims accurate?
  Answer: Yes — team_lead subagent verdict: approve with no required edits; all structural checks PASS, every Reconnaissance line reference verified against the tree (LAUNCH_ENV_KEYS confirmed at bridge.py:222), blobs and pins match.
- Question: Do the ux_analyst and ui_designer contributions match the task scope?
  Answer: Yes — both limbs (fork-inspired banner/Alerts card and the Vibe /usage sentence) carry matching UX/UI contributions; no user-facing work lacks one and no internal-only work carries one; dba_dwh_specialist correctly recorded no-impact.
- Question: Should the Telegram/remote-actions and mascot-persona declines be posed to the operator or auto-resolved?
  Answer: Auto-resolved per team_lead rule 6 with determining rules cited (REFUSAL_EGRESS bridge.py:203, R-OG-10.7, R-OG-6.2; persona = theme picker per rule 3 UX/UI endorsement); recorded as auto, not posed — confirmed by the plan-review subagent.
- Question: Any unresolved material decision or required-role gap that should make this plan-review fail?
  Answer: No. In dev (rule 10) nothing blocks: dba_dwh_specialist recorded no-impact (no schema/pipeline change); the measured vibe /usage form and the ITSO §1 vuln-intel are recorded as reservations with owners (T1 first act; integration review), not operator questions.

## Questions to the Project Lead: plan-review

- Question: Does the draft plan pass R-OG-81.2 (one acp-tasks block, task-headed increments, named shared serial files) and are the Reconnaissance claims accurate?
  Answer: Yes — team_lead subagent verdict: approve with no required edits; all structural checks PASS with zero Error lines, every Reconnaissance line reference verified against the tree (version rows v2.9.8 EN:123/FR:134, 2725/2814 lines, pins 3a0729ca/0472c905 equal to on-disk blobs, REFUSAL_NO_READING bridge.py:204, LAUNCH_ENV_KEYS :222, hub GET/HEAD-only server.py:116-118), blobs and pins match.
- Question: Do the ux_analyst and ui_designer contributions match the task scope?
  Answer: Yes — both limbs (fork-inspired banner/Alerts card and the Vibe /usage sentence) carry matching UX/UI contributions; no user-facing work lacks one and no internal-only work carries one; dba_dwh_specialist correctly recorded no-impact.
- Question: Should the Telegram/remote-actions and mascot-persona declines be posed to the operator or auto-resolved?
  Answer: Auto-resolved per team_lead rule 6 with determining rules cited (REFUSAL_EGRESS bridge.py:203, R-OG-10.7, R-OG-6.2; persona = theme picker per rule 3 UX/UI endorsement); recorded as auto, not posed — confirmed by the plan-review subagent.
- Question: Any unresolved material decision or required-role gap that should make this plan-review fail?
  Answer: No. In dev (rule 10) nothing blocks: dba_dwh_specialist recorded no-impact; the measured vibe /usage form and the ITSO §1 vuln-intel are recorded as reservations with owners (T1 first act; integration review), not operator questions.

## Questions to the Project Lead: validate

- Question: In phase dev, when every approved acceptance criterion has concrete evidence but the suite cannot be re-executed in the validate environment and remaining findings are dev-accepted reservations, should validate return ok=true with remaining=[] or does any rule require ok=false?
  Answer: ok=true with remaining=[] — team_lead rule 10 (nothing blocks in dev), rule 12 / R-OG-46.3 (concluded-without-re-run stated in OUTCOME, evidence of record carried from implement), dev-phase closure of results accepted with reservations; only an undelivered increment or an evidence-less blocker would force ok=false.
