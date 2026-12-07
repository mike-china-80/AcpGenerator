> Evidence status: not evidenced in this history. The files, branches, commits and test counts cited below are absent from this repository's history and cannot be reproduced. Read this document as a description of intent, not as verification evidence.

# Task acpgen-v1.12-v2.3 — version embedding (Part A §16.12 / Part B §20) + Part B v2.3 CLI ergonomics

Specification history: this note predates the merge of the two specification
files into spec/acpgen.spec; section numbers are qualified by part where the
mapping is known.

Implements the normative v1.12/v2.3 delta of `spec/acpgen.spec` per the
operator-approved revised plan (plan-review of the v1.12/v2.3 delta, tasks
T1–T6; Part B §20 limited to the existing loopback GUI, §19 deferral stands,
Part B §15.6–15.8 DB-backed blocker carries over unchanged).

## What changed

- `orchestration/__init__.py` (new) — single source of truth
  `__version__ = "1.11.0"` (Part A §16.12).
- `orchestration/__main__.py` — `--version` prints `%(prog)s 1.11.0` and exits
  0 before any `.acp-orchestrator/` state is touched.
- `orchestration/monitoring_gui.py` — pure `about_text(version)` builder and a
  Help > About modal dialog showing the application name, the embedded
  `__version__`, and `Constructor: FPS Mobility and Transports - DBBI`.
- `acpgen/__init__.py` — `__version__` aligned on the release line (`2.2.0`).
- `acpgen/cli.py` — `--version` prints `acpgen 2.2.0` and exits 0;
  `-h`/`--help` accepted at the top level and on every subcommand
  (`context_settings={"help_option_names": ["-h", "--help"]}`);
  `--verbose`/`--no-verbose` accepted both before and after the subcommand,
  per-command flag wins over the global one (Part B §5.1).
- `acpgen/discovery.py` — `--conn` is resolved relative to the workspace and
  containment-checked: absolute paths and `..` escaping the workspace are
  refused with a non-zero exit (Part B §5.1); `discover --verbose` logs at
  DEBUG the connection identity (dsn, user, `password_env` name — never the
  password), the configured `active_tables` keys, the visible schema objects,
  and the raw `oracledb.Error` on failure.
- `acpgen/gui.py` — `/about` page linked in the nav bar of the loopback web
  GUI, rendering the application name, `__version__`, and the constructor
  line (Part B §20).
- `spec/acpgen.spec` — v1.12 (Part A §16.12) and v2.3 (Part B §5.1, §6.1
  amendment, §20) normative sections.
- `.gitattributes` — `* text=auto eol=lf` so committed text files keep LF
  line endings (Part A §14).
- Tests — `tests/test_version_embedding.py` (`--version` flags, pure About
  text builder, `/about` handler over a loopback server) and
  `tests/test_acpgen_v23_cli.py` (`-h`/`--help`, `--verbose` before/after the
  subcommand, `--conn` refusal of absolute and escaping paths).
- `CHANGELOG.md` — Unreleased entries citing `spec/acpgen.spec` §16.12/§20,
  §5.1 and §6.1.

## How to try it

```
.\.venv\Scripts\python.exe -m orchestration --version     # orchestration 1.11.0
.\.venv\Scripts\python.exe -m orchestration agent-monitoring   # Help > About
.\.venv\Scripts\python.exe -m acpgen --version            # acpgen 2.2.0
.\.venv\Scripts\python.exe -m acpgen -h                   # top-level help
.\.venv\Scripts\python.exe -m acpgen --verbose discover --conn conn.yaml --schema CDC_VIEW
.\.venv\Scripts\python.exe -m acpgen discover --conn ../outside.yaml --schema CDC_VIEW   # refused, exit 1
.\.venv\Scripts\python.exe -m acpgen gui                  # http://127.0.0.1:8734/about
```

## Verification

- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests` — 180 tests OK
  (2 display-guarded skips).
- `.\.venv\Scripts\python.exe -B -m pytest tests -q` — 219 passed, 2 skipped.
- Offline synthetic fixtures only; no Oracle connection, no credentials read
  or handled (AGENTS.md "Verification").

## Known limitations

- The GUI About dialog is exercised through the pure `about_text()` builder
  and the `/about` handler, not a live Tk dialog (headless environment);
  real-display rendering is not verifiable offline (Part A §16.6).
- Part B §15.6–§15.8 (DB/ODT-backed acceptance criteria) remain blocked: no
  approved test environment for this release; recorded as a known limitation
  in the release document.

## Release documentation inputs (for the Documentalist, docs/releases/vX.Y.Z.md)

- Version embedding is now single-sourced in both packages:
  `orchestration/__init__.py: __version__ = "1.11.0"` and
  `acpgen/__init__.py: __version__ = "2.2.0"`, surfaced by `--version` in both
  CLIs, by Help > About in the monitoring GUI, and by `/about` in the acpgen
  loopback web GUI; both About surfaces carry the constructor line
  `Constructor: FPS Mobility and Transports - DBBI`.
- acpgen CLI ergonomics (Part B §5.1): `-h`/`--help` everywhere,
  `--verbose`/`--no-verbose` before or after the subcommand (per-command
  wins), `discover --verbose` DEBUG diagnostics that never log secrets, and a
  workspace-contained `--conn` (absolute or `..`-escaping paths refused).
- Verification evidence: unittest 180 OK (2 skips), pytest 219 passed
  (2 skips), offline fixtures only; §15.6–§15.8 remain blocked (no approved
  test environment) and must stay listed as a known limitation.
