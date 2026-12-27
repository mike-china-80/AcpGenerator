
## Questions to the Project Lead: plan

- Question: Role attribution versus ITSO subagent_type-only restriction
  Answer: The request wins: keep role attribution when the prompt names agents/<id>.md or the description names a role.
- Question: Delivery failure representation
  Answer: Use an additive runs.delivery_error column; the run derives and shows delivery failed.
- Question: Helper storage
  Answer: Use an additive nullable subagent_type column with target=helper; derive helper (<type>) at read time.
- Question: Plan-review rejection trigger
  Answer: Reject when several increments are prose-only and the acp-tasks block does not cover each increment or the shared serial file is not named.
- Question: Shared serial file
  Answer: Name the actual shared files and serialize only those; CHANGELOG.md is owned solely by DOC-release.
- Question: Old transcript-reconstructed records
  Answer: Read helper, type not recorded.
- Question: Helpers on maps
  Answer: Only in the analysis table and omission table, never as pseudo-role rows on the 2D or 3D maps.
- Question: Limit of 1 wording
  Answer: serial: N tasks, at most 1 at once.
- Question: Browser widths
  Answer: Capture the requested 390, 1024, and 1440 px in light and dark, plus the standing 320, 768, 1024, 1440, and 2560 set where the tool allows.
- Question: Dark palette
  Answer: Respect the existing theme scheme; no new palette.

## Questions to the Project Lead: plan-review

- Question: Does every increment of the operator request map to a declared acp-tasks task, are waves/shared-files consistent, are there unresolved conflicts, do UX/UI consultations match scope, and is any required-role gap or ok=false trigger present?
  Answer: All increments map (one gap found: the full-suite test rule had no owner; fixed with VERIFY-full-suite). Dependencies and shared-file table are consistent wave-by-wave. No unresolved conflicts; the 10 decisions-file answers match D-1..D-10. UX/UI scope fit confirmed. No required-role gap; nothing forces ok=false in dev. Verdict: accept with the two corrections now applied.

## Open decisions recorded during implement (phase dev — nothing blocks)

### From G1-delivery-env (subagent report)

- **OD-1**: Whether `LAUNCH_ENV_KEYS` (bridge.py) should gain `USERPROFILE` on Windows.
  **Choice taken**: derive `HOME` from `USERPROFILE` instead, keeping R-OG-83.1's "exactly the
  closed allowlist" literally true. **Reason**: the spec pins the allowlist; adding a key would
  need a spec change. **Question for the operator**: should `USERPROFILE` be added to the
  allowlist in a future spec clause?
- **OD-2**: The v2.9.6 root cause (missing `HOME` on Windows) is inferred from the symptom, not
  proven from run logs. **Reservation**: owner ITSO, reopen condition: if the delivery fails again
  with a credential error after this fix.
- **OD-3 (finding)**: `tests/test_release_docs.py::test_the_release_version_did_not_move`
  hard-codes `v2.9.6` and fails against the spec's `v2.9.7` first row. **Reservation**: owner
  DOC-release, reopen condition: when that test file is updated.

### From P1-plan-gate (subagent report)

- **OD-4**: The spec pins no machine-readable marker for "several increments" or "names the shared
  serial file"; the console reads task-id headings and the `shared (serial) file` phrase.
  **Choice taken**: prose heuristics documented in the prompts and role profiles.
  **Question for the operator**: should the spec specialist pin an exact marker (e.g. a
  `serial-file:` line) in a future clause?
- **OD-5 (finding)**: Pre-existing full-suite failures (stale carrier figures, frozen `v2.9.6`
  version tests in `test_release_docs.py`). **Reservation**: owner VERIFY-full-suite /
  DOC-release, reopen condition: at integration review.

### From the primary thread (implement session)

- **OD-6**: Item 4 (WebGL2 3D view, R-OG-84) was not implemented in this session. The spec clauses
  are written; the v2.9.6 SVG 3D view remains. **Choice taken**: defer W2, document as a
  limitation in the release notes. **Reason**: the WebGL2 rework is a very large change (est.
  2000+ lines of JavaScript) and the session context was exhausted after delivering items 1–3 and
  the supporting infrastructure. **Question for the operator**: schedule W2 as a dedicated follow-up
  run?
- **OD-7**: Windows test suite and browser screenshots were not run (WSL-only environment).
  **Choice taken**: report as "not run" rather than claim success. **Reservation**: owner
  VERIFY-full-suite, reopen condition: when a Windows environment is available.
