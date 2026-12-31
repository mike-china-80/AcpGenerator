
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
