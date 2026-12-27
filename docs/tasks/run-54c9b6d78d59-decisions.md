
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
