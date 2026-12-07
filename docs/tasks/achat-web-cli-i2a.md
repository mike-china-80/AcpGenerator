# `I2a` — the purchase component's frozen contract

Plan: [docs/plans/achat-web-cli-plan.md](../plans/achat-web-cli-plan.md) revision
v7, increment `I2a` of §4, ownership of §5, decisions `D-78`, `D-106`, `D-117`,
`D-118` and row `AC-12`'s first landing of §8.1.
Request: [spec/achat-web-cli.spec](../../old_spec/achat-web-cli.spec), the operator's
French request, byte-unchanged and non-normative (`D-10`).
Binding text: [`spec/achat-web.spec`](../../old_spec/achat-web.spec) — rules `AR-20`
to `AR-30`, `DBA-28`, `DBA-29`, `DV-30` to `DV-36` and `IS-SEC-01`.
Authoring rules: plan §4 (`I2a`), §5, §6.4 `D-85`, `D-117`, `D-118`, §8.1
`AC-12` and `AC-15`, §8.3.
Writer: the `developer`, the increment's owner. Reviewer, never the writer: the
`documentalist` for this note, the `itso` for the security clause set, the
`tester` for the two acceptance rows, each in an independent session.
Run phase: `dev`, the declared default of `runs.phase`.
Register rows: [`REG-13`](../plans/achat-web-cli-intake.md) is this increment's
own row; no other row moves (section 6).

## 1. What this landing is

Increment `I2a` is a **gate**, not a demoable slice: its evidence is a green
module set and a measured predicate, and no user outcome is claimed before `I2b`
(plan §4). It is **three commits of this increment on the shared task branch**:
`d6539bd` the landing, `5b89b56` the corrections the independent reviews required,
and `724e01c` the executed oracle for the entry point's failure branches — the
last two are the record of the verification procedure, not extra scope. The
note's own documentation corrections follow them, and a commit cannot name the
commit that carries it (`DV-01`), so those are counted here rather than quoted.
Every path below is the `developer`'s except the `CHANGELOG.md` bullet and the
`docs/README.md` index row, which are the `documentalist`'s carriers (the seat
wrote the index row) and are folded into the same landing as `D-80` folds the two
carriers of `C1` — one writer per file, and the landing is never split.

| Path | What it carries |
| --- | --- |
| [`achat_web/__init__.py`](../../achat_web/__init__.py) | the package document, the `0.1.0` component version and the fifteen-module statement |
| [`achat_web/__main__.py`](../../achat_web/__main__.py) | `python -m achat_web`, reaching the same `main` as the console script |
| [`achat_web/errors.py`](../../achat_web/errors.py) | `EXIT_DECLINED = 3`, the closed exit table and its meanings; the four base codes are imported, never re-declared |
| [`achat_web/config.py`](../../achat_web/config.py) | `RUN_KIND`, the one `DECLARED_MODULES` literal (fifteen), `PROVIDER_VARIABLE`, `DEFAULT_PROVIDER`, `DEFAULT_SOURCES` and `RETAINED_OFFERS` |
| [`achat_web/models.py`](../../achat_web/models.py) | `SCHEMA_VERSION`, the nine `STEP_NAMES`, the fourteen `OFFER_FIELDS`, the eleven `JSON_KEYS`, the recommendation's two names, the four delivery codes and the four deliberately absent document keys |
| [`achat_web/cli.py`](../../achat_web/cli.py) | the parser, the intention argument and the exit table it emits |
| [`pyproject.toml`](../../pyproject.toml) | **two changes**: `[project.scripts]` gains exactly `achat-web = "achat_web.cli:main"`, and the packaging include gains `"achat_web*"` |
| [`docs/README.md`](../../docs/README.md) | the `I2a` index row, written by the `documentalist` in the correction commit |
| [`tests/support/staticscan.py`](../../tests/support/staticscan.py) | **additive only**: `import_triples`, the one `closure(root, roots)` resolver and its `ImportClosure` result |
| [`tests/test_web_models.py`](../../tests/test_web_models.py) | `AC-15`'s `I2a` half: both literals, the step names, the exit surface, each with planted controls |
| [`tests/test_web_static_scans.py`](../../tests/test_web_static_scans.py) | `AC-12`'s `I2a` half: the declared literal, the subset, the empty network set, the reverse equality and the two resolver proofs |
| [`CHANGELOG.md`](../../CHANGELOG.md) | one `Added` bullet |
| this note | the landing record |

Nine of the fifteen declared modules do not exist yet — `console`, `extract`,
`fetch`, `normalize`, `pipeline`, `providers`, `rank`, `report` and `sources` —
on purpose: `AC-12` is staged, and this landing asserts **containment**
(`set(created) ⊆ set(declared)`, `len(created) ≥ 1`) rather than the file-set
equality, which is `I7`'s. Six modules are created: `__init__`, `__main__`,
`cli`, `config`, `errors` and `models`.

## 2. The frozen contract, value by value

`D-112` is the rule applied here: where a **literal is the carrier**, the literal
is the assertion and quoting it is required — so every value below is enumerated,
never counted.

| Constant | Module | Value |
| --- | --- | --- |
| `DECLARED_MODULES` | `config` | fifteen, sorted: `__init__`, `__main__`, `cli`, `config`, `console`, `errors`, `extract`, `fetch`, `models`, `normalize`, `pipeline`, `providers`, `rank`, `report`, `sources` — `actions` absent by design (`D-78`, `D-85`) |
| `RUN_KIND` | `config` | `achat-web` |
| `SCHEMA_VERSION` | `models` | `1`, the document's shape version, distinct from the store's `USER_VERSION` |
| `STEP_NAMES` | `models` | nine, in pipeline order as `D-64` pins them: `criteria`, `plan`, `fetch`, `normalize`, `extract`, `rank`, `confirm`, `pay`, `report`; each passes `state.validate_component`, and `test_the_step_tuple_is_the_one_the_plan_pins` reads the tuple out of the `D-64` row rather than out of a copy of itself |
| `OFFER_FIELDS` | `models` | fourteen, sorted: `avis`, `delai_jours`, `devise`, `disponibilite`, `fiche_technique`, `justification_note`, `mode_livraison`, `note`, `offre_id`, `prix_cents`, `score`, `titre`, `url`, `vendeur` |
| `JSON_KEYS` | `models` | eleven: `schema_version`, `dry_run`, `phase`, `statut`, `motif_echec`, `criteres`, `offres`, `recommandation`, `offre_confirmee_id`, `rang_confirme`, `mode_livraison` |
| `RECOMMENDATION_FIELDS` | `models` | `recommandation_offre_id`, `justification` |
| `MODE_LIVRAISON_CODES` | `models` | `standard`, `express`, `pickup`, `unspecified`; `None` is the absent case and is not a code |
| `ABSENT_DOCUMENT_KEYS` | `models` | `intention`, `confirmation_utilisateur`, `confirmation_paiement`, `rapport_html` — each with its reason in the module docstring |
| `EXIT_DECLINED` | `errors` | `3`, the component's only `EXIT_*` declaration |
| `CLOSED_EXITS` | `errors` | `(0, 1, 2, 3, 130)`, built from the four imported base codes |
| `CLOSED_EXIT_MEANINGS` | `errors` | one line per code, emitted in the parser's epilog |
| `PROVIDER_VARIABLE`, `DEFAULT_PROVIDER` | `config` | `ACHAT_LLM_PROVIDER`, `mock` |
| `DEFAULT_SOURCES`, `RETAINED_OFFERS` | `config` | `5`, `5` |

**The two pyproject changes are the whole packaging change** (`D-18`): the script
entry the request's §6 invocation was narrowed to (`DEV-WEB-2`), and the include
that makes `test_suite_size`'s allowlist self-heal — it derives its first-party
set from `[tool.setuptools.packages.find].include`, so no test constant moves.

**The static-scan surface grows beside its old helpers** (`AR-27`, `AR-29`). The
three existing helpers are byte-unchanged, because ten test modules read them as
their oracle; the diff is **106 insertions and 0 deletions**. `import_triples`
keeps a dotted name whole, where `imported_modules` truncates it — the truncating
behaviour is asserted as the positive control in
`test_the_triple_reader_keeps_a_dotted_name_whole`, not silently tolerated. One
`closure(root, roots)` answers both callers that need a closure (`AC-12` here and
`AC-05` at `I6b`), so neither re-derives name-to-path resolution.

**The shipped CLI surface is deliberately thin.** `python -m achat_web --help`
prints the usage, the intention argument and the exit table; a real invocation
refuses with one `ERROR:` line and `rc 1`, because the pipeline is not wired in
this increment. The eight options of request §6 land at `I2b`, which is the row
that asserts their set (`AC-01`, `AC-07`).

## 3. How to try it

```
# from the repository root
python3 -m achat_web --help            # rc 0, the exit table in the epilog
python3 -m achat_web "aspirateur"      # rc 1, one ERROR: line, nothing searched
python3 -m achat_web                   # rc 2, one ERROR: line, nothing written

cd tests
python3 -B -m unittest test_web_models test_web_static_scans
python3 -B -m unittest test_web_models -k OfferKeys
python3 -B -m unittest test_web_static_scans -k ImportBoundary
```

Expected: `Ran 30 tests … OK` for the pair, and `Ran 13 tests … OK` for each of
the two filtered commands `AC-15` and `AC-12` name.

## 4. Verification evidence

Measured on this working tree, `python3` = **CPython 3.11.16 on Linux (POSIX)**,
at `cfd6b8a` plus the paths of section 1, and re-measured at `d6539bd` and at the
correction commit of section 8.

| Command | Result |
| --- | --- |
| `python3 -B -m unittest test_web_models test_web_static_scans` | `Ran 30 tests`, `OK` |
| `python3 -B -m unittest test_web_models -k OfferKeys` (`AC-15`) | `Ran 13 tests`, `OK` |
| `python3 -B -m unittest test_web_static_scans -k ImportBoundary` (`AC-12`, `I2a` half) | `Ran 13 tests`, `OK` |
| `python3 -m achat_web --help` | rc `0`, the closed exit table printed |
| `python3 -m achat_web "aspirateur robot"` | rc `1`, one `ERROR:` line |
| `python3 -m achat_web` | rc `2` |
| `ls achat_web/*.py \| wc -l` | `6` created against `15` declared |
| `git diff --stat tests/support/staticscan.py` | `106` insertions, `0` deletions |
| `git diff pyproject.toml` | `2` insertions, `1` deletion — **two changes** (`[project.scripts]` at line 21, the include at line 27 of a 31-line file) in **one contiguous git hunk**, because the two edit sites are six lines apart |

The governance modules that this landing could disturb are green, each measured
on its own (a module-selective run of `test_suite_size` is not admissible, `T-12`):

| Module | Result |
| --- | --- |
| `test_achat_static_scans` | `OK` — `achat/` untouched, its three oracles still read the old helpers |
| `test_web_ownership` | `OK` — the component-spec set reads **two** (`spec/achat-web.spec`, `spec/monitoring.spec`); `D-86`'s "3 after `I1`" is stale, because `spec/orchestrator_gui.spec` is out of `spec/` |
| `test_achat_web_spec` | `OK` — `Ran 19`, the rule set unmoved |
| `test_spec_authority`, `test_spec_blob_pin`, `test_spec_truthup`, `test_release_docs` | `OK` each |
| `test_static_scans`, `test_acpgen_packaging`, `test_orchestration_phase_migration` | `OK` each |

`test_acpgen_packaging` asserts one entry point (`acpgen`) and does not enumerate
the script table, so the second script does not redden it; `first_party_packages`
reads the include, so `achat_web` enters the allowlist without a test constant
moving.

## 5. Blob-pin state (`AGENTS.md`, "Specification custodianship and the blob pin")

| Item | Value |
| --- | --- |
| `git rev-parse HEAD` at the measurement | `cfd6b8a8d8eb1266261b2c6fc074ec59aa17f6c8`, the landing's parent; the landing itself is `d6539bd` and the pin is unchanged at both |
| authority `sha256` / lines, committed and on disk | `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd` / `3304` — **identical**, `git show HEAD:` and `sha256sum` agree |
| blob differs from the previous pin | **no** — no `.spec` byte moves with this landing, so no new specification blob exists to bind |
| component document | `spec/achat-web.spec`, `329f723f…` / `1124`, unmoved |
| the four human-readable mirrors | **they did move**, at another request's `e4ae175` ("repair the mirrors"), which is not part of this landing and is not read by the pin: the blob-pin rule binds the `.spec` bytes, not their `.md` restatements. The distinction is stated because "no byte under `spec/` moved" would be false |
| verdict owed by this landing | **none** — it writes no `.spec` byte, so it produces no new blob and voids nothing. Two standing obligations are untouched by it and are **not** discharged here: the authority's withheld verdict at `2df8299c…` / `3304`, and the review owed for `spec/achat-web.spec` at `329f723f…` / `1124` |

The worktree also carries another request's **unstaged** edits to the release
documents and to the four human-readable mirrors (`D-119`). None of them is
staged by this landing and no value above is measured on them; the `.spec` bytes
are clean, which is why the pin reads the same on both sides.

## 6. Register rows, and the debt this landing leaves

| Row | Effect | Evidence |
| --- | --- | --- |
| [`REG-13`](../plans/achat-web-cli-intake.md) — the staticscan residual `DB-WEB-6` closes at `I2a` | **its work lands here**: `import_triples` and the one `closure(root, roots)` are added beside the three legacy helpers, and both consumers read the resolver | section 2; `test_the_triple_reader_keeps_a_dotted_name_whole`, `test_the_one_closure_resolver_reaches_the_entry_chain`, `test_the_closure_follows_relatives_and_stops_at_a_foreign_import` |
| `DB-WEB-6`, restated by `D-118` | **stays open as a residual**, owner `developer`, reopen on any fourth import-family assertion written through a legacy helper instead of `import_triples` | the positive control asserting that `imported_modules` returns `achat` for `import achat.monitoring.record` |
| [`REG-02`](../plans/achat-web-cli-intake.md) — the entry point is `achat-web` plus `python -m achat_web` | **its carrier lands here** (`__main__.py` and the `[project.scripts]` change); the row's own equality is asserted at `I2b` by `AC-01` | section 3, the three measured exit codes |

**No other `REG-nn` row moves.** None of the remaining twelve cites this landing
as its carrier, and this landing neither opens nor closes a `CR-nn` consignment.

## 7. Known limitations and reopen conditions

- **The first runnable slice is `I2b`, not this landing.** `main` refuses instead
  of inventing an offer: no search, no criteria, no report. A reader who tries
  `python -m achat_web "…"` gets `rc 1` by design, and no acceptance row claims
  otherwise.
- **Nine declared modules do not exist yet** — `console`, `extract`, `fetch`,
  `normalize`, `pipeline`, `providers`, `rank`, `report` and `sources`.
  `AC-12`'s file-set equality, the reachability of every declared module and the
  network set of exactly `fetch.py` are `I3` and `I7`; this landing asserts
  containment, so a module added without being declared still reddens.
- **The reverse equality is non-vacuous but not yet symmetric.** It reads zero
  over `achat/`'s complete file set against the full fifteen-name universe, which
  is why it can run here; `test_achat_static_scans`' own reverse half still names
  only `acpgen` and is amended by the landing that makes it meaningful (`I7`).
- **The full suite is not runnable in this environment.** `ruamel.yaml` is absent
  from the available interpreter, so every `test_acpgen_*` module errors at
  import and `test_suite_size` under `discover` cannot be measured here; a
  module-selective run of it is inadmissible (`T-12`) and is not quoted. The
  modules of section 4 are stdlib-only and were each run on their own.
- **The Windows record is not reproduced here.** Every value above is POSIX
  CPython 3.11.16. The plan's platform of record is win64 CPython 3.14.7; no
  Windows-only behaviour is asserted by this landing, and none of its rules is
  host-dependent.
- **Two upstream defects stay registered, not repaired** (`D-57`):
  `orchestration/views.py:249` and `achat/monitoring/redact.py:150`.
- **Two steady-state checks read `0` here and are not claimed.** `IS-SEC-18`'s
  audit hook is owed at `I6b` (`grep -c addaudithook` over `tests/` → `0`), and
  `IS-SEC-01`'s `urllib.request` parsed in exactly `achat_web/fetch.py` is owed at
  `I3` (`grep -l urllib.request achat_web` → nothing). Both read `Not Tested`,
  never a pass.
- **The transport set this gate scans is broader than the six modules it has.**
  `NETWORK_MODULES` names the socket, HTTP-client, browser and subprocess
  families, so a future `httpx`, `requests` or `subprocess` import in a component
  module reddens before `I3` re-scopes the assertion; `I3` then asserts the
  equality with `fetch.py` instead of an empty set.
- **`docs/README.md` did not index this note in the landing commit.** The
  `documentalist` holds that file and lands its row in the correction commit of
  section 8; the note states the seam rather than writing another role's file.
- **`CHANGELOG.md` carries this landing's bullet only.** The file also holds
  another request's unstaged `### Security` and `### Fixed` bullets (`D-119`);
  the staged hunk is the `### Added` entry of this increment and nothing else.

## 8. Correction record — the two independent reviews

The landing commit `d6539bd` was reviewed independently by the `tester` (verdict
REJECT, one blocking finding) and the `itso` (verdict APPROVE, no blocking
finding), and the note by the `documentalist` (verdict REJECT). Every accepted
finding is either corrected in this section's commit or recorded as a residual at
the end of it, and each row says which.

| Source | Finding | Correction |
| --- | --- | --- |
| `tester`, blocking | `STEP_NAMES` diverged from `D-64`, which pins `criteria`, `plan`, `fetch`, `normalize`, `extract`, `rank`, `confirm`, `pay`, `report`: the landing shipped `intent` for `plan` and `analyse` for `extract`, and its test compared the tuple with a copy of itself | the tuple is now `D-64`'s, verbatim; `test_the_step_tuple_is_the_one_the_plan_pins` reads it out of the plan's `D-64` row with a planted control, so a future divergence reddens instead of passing |
| `tester`, `itso`, documentalist | the note said **twelve** declared modules were absent, and the test docstring repeated it | **nine**, enumerated in both places; the note's own evidence read six created of fifteen |
| `tester`, `itso` | "the component-spec set still reads three" | **two**, with the reason `D-86`'s value is stale |
| `tester`, `itso`, documentalist | "`rc 2`, one usage line" | `rc 2` with one `ERROR:` line, and `CLOSED_EXIT_MEANINGS` now says exactly that |
| `itso` | `main` caught only `KeyboardInterrupt` and `AchatError`, so an unexpected error would print a traceback with a local path once the pipeline lands | a generic branch prints one `ERROR:` line naming the exception type and returns `EXIT_FAILURE`; `BrokenPipeError` returns `0` as the base CLI does |
| `itso` | transport and egress sentence without its reservation in the same sentence (`IS-SEC-02`, `IS-SEC-03`, `IS-SEC-13`) | `achat_web/__init__.py` and `achat_web/config.py` name `BLK-WEB-EGRESS`, `BLK-WEB-LLM` and `BLK-WEB-PAY` in the sentence that makes the claim |
| `itso` | the exit-surface proof counted **names**, not sites, so a second `EXIT_DECLINED` in an earlier-sorting module was overwritten | the reader returns a list and the test asserts one site, with a planted double assignment as its control |
| `tester` | containment was **stem**-based, so `achat_web/extra/models.py` escaped it | a new assertion compares the created **relative paths** with the declared file names, with a planted nested module |
| `tester` | the declared-module site scan read `ast.Assign` only | `ast.AnnAssign` is read too |
| `tester` | `test_every_declared_name_maps_to_one_module_path` was a tautology | renamed to `test_every_declared_name_is_a_flat_module_identifier`, which asserts identifier form and the absence of an extension, with a path as the planted control; the containment work is the flat-relative-path test beside it |
| `tester` | the network set named six roots | sixteen transport families, including `subprocess`, `smtplib`, `ftplib`, `httpx` and `requests` |
| `documentalist` | `config.py` carries four literals beyond the two the note named | all four enumerated in §1 and §2 |
| `documentalist`, `itso` | the note hard-coded a host path | repository-relative steps and one host line in §4 only |
| `tester`, `itso`, documentalist | "two hunks" for `pyproject.toml` reads as two git hunks; git shows one, because the edit sites are adjacent | stated as two changes in one contiguous hunk |
| `itso` | the no-traceback guarantee had no execution behind it, so a later edit could restore the leak silently | `EntryPointTests` drives every branch of `main` with a raising oracle: the generic failure (one line, no traceback, no path, `rc 1`), the broken pipe (`rc 0`), a base refusal (`rc 2`) and a missing intention (`rc 2`) |

Recorded, not repaired:

- the fourteen-row `REG-nn` restatement (`D-58`) is a note-set convention that
  `i1` and `i1a` already deviate from identically;
- the landing commit's message says "eleven governance modules" where the note
  names ten — the number here is ten, all ten green;
- **`DV-32`'s check command reads `0` on correct code**: it greps
  `grep -c "'pay'" achat_web/models.py` and the tuple is double-quoted, so the
  rule's own command, not the code, needs amending. The property it states holds:
  `pay` is in the nine-name tuple and the step constructs nothing. Owner:
  `spec_specialist`, in the next write under `spec/achat-web.spec`; this landing
  does not edit another role's carrier;
- **the generic refusal discards the cause.** `achat`'s base CLI logs the
  traceback to the state log; this component has no log sink yet, so the branch
  prints one line and nothing else. The sink arrives with run persistence at
  `I7`, and until then an unexpected failure leaves no diagnostic trail. Owner:
  `developer`, reopen at `I7`;
- **`BrokenPipeError` exits `0`**, inherited from the base CLI. Correct today,
  because the only writer is stdout; at `I5` and `I6b` a truncated report or
  console write must not be able to exit `0`, so the branch is the report
  writer's reopen trigger.

Every branch of `main` is now executed by a raising oracle rather than asserted
by eye: `EntryPointTests` drives the unexpected-failure branch (one line, no
`Traceback`, no path, `rc 1`), the broken pipe (`rc 0`), a base refusal
(`rc 2`) and a missing intention (`rc 2`, and `--help` exiting `0`).
