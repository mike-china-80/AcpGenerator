# S0-spec — spec and pins (v2.9.7)

Owner: Spec Specialist (implemented by the primary thread). Depends on nothing.

## What changed

- `spec/orchestrator_gui.md` (EN): added sections 81–84 (R-OG-81.1–81.5, R-OG-82.1–82.5,
  R-OG-83.1–83.5, R-OG-84.1–84.6) after section 80. Version table first row is now `v2.9.7`.
- `spec/orchestrator_gui.fr.md` (FR): same sections in French, version table first row `v2.9.7`.
- `orchestration/pins.py`: re-pinned to the new blobs in a separate commit.

## Blob measurements

| File | Before sha256 | Before lines | After sha256 | After lines |
|---|---|---|---|---|
| `spec/orchestrator_gui.md` | `5ce2b860…cfec16` | 2513 | `3b1e57a0…0d09d9` | 2602 |
| `spec/orchestrator_gui.fr.md` | `5d4e2403…f8993d` | 2582 | `63ba5741…b4aff2` | 2680 |

Before HEAD: `45ed92e51aedadaccfd9e45faced0c826fd5b891`.
Spec write commit: `d582746a9507b04ec60ddf8fbcaf111b631974e8`.
Pin commit: `2ff47d1` (on top of the spec write).

Blob differs from previous pin: yes, both files. The specification gate must be re-run at the new
blob before the next landing; the ITSO verdict must be re-issued at the new blob.

## Verification

- `~/.venvs/acpgen/bin/python -m unittest tests.test_spec_blob_pin tests.test_spec_authority`
  — 35 tests, OK (WSL, Python 3.14.10, at pin commit `2ff47d1`).
- Before the pin commit the same run showed exactly 2 failures (the expected pin mismatch on both
  files of the pair); after the pin commit all 35 pass.

## Known limitations

- The spec gate and ITSO verdict at the new blob are owned by later steps (plan-review of the next
  run, VERIFY-full-suite), not by this task.
