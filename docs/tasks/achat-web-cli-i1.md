# `I1` — the purchase component's rule set

Plan: [docs/plans/achat-web-cli-plan.md](../plans/achat-web-cli-plan.md) revision
v7, increment `I1` of §4, the identifier list of §8.2, the gate row of §8.3 and
row `AC-24`'s derived set of §8.1.
Request: [spec/achat-web-cli.spec](../../old_spec/achat-web-cli.spec), the operator's
French request, byte-unchanged and non-normative (`D-10`).
Binding text: [`spec/achat-web.spec`](../../old_spec/achat-web.spec) — the one live
text of the component, reached from `spec/acpgen_and_monitor.spec` §11.4, which
`I0b` landed.
Authoring rules: plan §5, §6.4 `D-103`, `D-104`, `D-106`, §8.2, §8.3.
Writer: the `spec_specialist`. Reviewer, never the writer: the `itso` for the
security clause set, at the blob this note names in section 5.
Run phase: `dev`, the declared default of `runs.phase`.

## 1. What this landing is

Increment `I1` is a **gate**, not a demoable slice: its evidence is the rule text
plus its discipline test, and no user outcome is claimed before `I2b`. It is
**two commits**, as `C1`/`C2` were at `I0b` (`D-103`):

| Commit | File | Writer | What it carries |
| --- | --- | --- | --- |
| `R1` | [`spec/achat-web.spec`](../../old_spec/achat-web.spec) | `spec_specialist` | 296 rule items over the ten families of plan §8.2, one RFC 2119 keyword and one `*Check:*` each, with a `Component version` row and no `Version` row |
| `R1` | [`tests/test_achat_web_spec.py`](../../tests/test_achat_web_spec.py) | `spec_specialist` | the discipline test: the identifier set, the keyword and check parity, the header rule, the literal and bare-token prohibitions, and one planted control per assertion |
| `R1` | [`CHANGELOG.md`](../../CHANGELOG.md) | `documentalist` | one `Added` bullet |
| `R1` | this note | `spec_specialist` | the landing record |
| `R2` | [`tests/test_spec_blob_pin.py`](../../tests/test_spec_blob_pin.py) | `spec_specialist` | the third document's pin: `ACHAT_WEB_PINNED_COMMIT` / `ACHAT_WEB_SHA256` / `ACHAT_WEB_LINE_COUNT`, one `documents_from_disk()` entry, one `PREFIXES_BY_DOCUMENT` entry, and **two** unconditional blob tests (`D-115`) |

`R2` exists because a commit cannot carry its own SHA: the pin constant has to
name the commit that carries the bytes it measures.

## 2. The rule set, family by family

The plan's §8.2 list was re-derived, not copied: an identifier with no body in
[docs/plans/achat-web-cli-contributions.md](../plans/achat-web-cli-contributions.md)
was either given one or dropped, and every dropped or inferred identifier is
recorded in section 4.

| Family | Identifiers | Items |
| --- | --- | --- |
| Requirements | `AW-R-30`, `AW-R-32`…`AW-R-50` | 20 |
| Architecture | `AR-01`…`AR-32` | 32 |
| Security | `IS-SEC-01`…`IS-SEC-18`, `SEC-PIN-1`…`4`, `SEC-PRE-1`…`2`, `SEC-ADV-1`, `SEC-V4-03`, `-04`, `-05`, `-11`, `-12` | 30 |
| Data | `DBA-08`…`DBA-29` | 22 |
| Implementation | `DV-01`…`DV-38`, `F-DEV-01`…`05` | 43 |
| Verification | `T-01`…`T-32`, `TST-01`…`07` | 39 |
| Governance | `TL-10`…`TL-31` | 22 |
| Design | `PD-01`…`PD-27` | 27 |
| Documentation | `DOC-01`…`DOC-33` | 33 |
| Specification | `SS-06`…`SS-26`, `F-SS-12`…`F-SS-18` | 28 |
| **Total** | | **296** |

The `SEC-V4-*` set is the five members the record carries; a sixth is not
invented. `AW-R-31` stays retired: §8.2 lists 30, 32 and 33 and never 31, and
`AW-R-50` is the reinstated rule the review pass restored.

Three values the record states differently are written in their later form, and
each is named here rather than silently resolved: `AR-20`/`DV-23` read **fifteen**
modules (`D-85`), `DV-04` reads `^### 11.` 2 → **4** (`D-85`), and
`AR-15`/`DV-35`/`DBA-28` carry the delivery mode as the **fourteenth** offer field
with the run scalar derived at acceptance (`D-95` superseding `D-64`/`D-81`).

## 3. How to try it

```
cd tests
python3 -B -m unittest test_achat_web_spec -v
grep -c '^\*\*' ../spec/achat-web.spec
grep -c '^\*Check:\*' ../spec/achat-web.spec
```

Expected: `Ran 19 tests … OK`, and `296` twice — the item count and the check
count, which the test also asserts item by item.

## 4. Verification evidence

Measured on this working tree, `python3` (`CPython 3.11.16`), repository
`/mnt/c/DEV/AcpGenerator`, at `R1`'s parent `a258dc7`.

```
wc -l spec/achat-web.spec                                   → 1124
grep -c '^\*\*' spec/achat-web.spec                         → 296
grep -c '^\*Check:\*' spec/achat-web.spec                    → 296
grep -cE '\b(SHALL NOT|SHALL|MUST NOT|MUST|SHOULD NOT|SHOULD|MAY)\b' \
    spec/achat-web.spec                                     → 296
grep -c '^| Component version' spec/achat-web.spec           → 1
grep -c '^| Version' spec/achat-web.spec                     → 0
sha256sum spec/achat-web.spec     → 329f723fe2f548937a1cf11bc7dcb47bb47bba2b4397c9a7a7b01b69c617ea33
python3 -B -m unittest test_achat_web_spec          (from tests/) → Ran 19 tests, OK
python3 -B -m unittest test_web_ownership test_spec_truthup test_spec_authority \
        test_release_docs test_spec_blob_pin \
        test_orchestration_phase_migration          (from tests/) → Ran 130 tests, OK
```

The parity is the gate fact: item count = keyword count = check count, and the
test asserts it **per item**, not only in total, so an item with two keywords and
an item with none cannot cancel out.

Ten assertions, each with its planted control:

| Assertion | Control |
| --- | --- |
| the text carries rule items at all | an empty file would pass every item assertion |
| the identifier set is exactly the required one | a deleted item reddens, a planted `ZZ-99` reddens |
| one keyword per item | a second keyword in one body reddens that item |
| one check per item, carrying a command | a removed check reddens; a bare `*Check:* reads true` reddens |
| the adopted `SEC-V4-*` set is carried | renaming `SEC-V4-11` reddens |
| the header is a component specification | a planted `| Version |` row reddens |
| no release literal and no commit SHA | a planted `v9.9.9` reddens |
| no foreign identifier appears bare | a bare `AC-33` reddens, a qualified `plan §8.1 AC-33` does not |
| the ten family headings are present in order | renaming `### 10 Specification` reddens |

## 5. Blob-pin state (`AGENTS.md`, "Specification custodianship and the blob pin")

| Item | Value |
| --- | --- |
| `git rev-parse HEAD` at `R1`'s parent | `a258dc7a2937db778a30a89efb9e7773125ce53a` |
| authority `sha256` / lines | `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd` / `3304` |
| blob differs from the previous pin | **no** — the authority is not written by this increment |
| third document | `spec/achat-web.spec`, `329f723f…` / `1124` at `R1`, entering the pin at `R2` with its own three constants (`D-115`) |
| pin module count | `Ran 26` before this landing, `Ran 28` after `R2` adds the third document's two tests — measured `Ran 28 tests … OK` on this tree |

`R2` measures the third document on both sides and records both:
`git show 5ef03cf:spec/achat-web.spec | sha256sum` → `329f723f…`, `| wc -l` →
`1124`, equal to the worktree bytes because the file is LF both ways. Its two
tests are **unconditional**: the authority's pair turns an unreadable object into
`skipTest`, which prints `OK (skipped=1)` beside a wrong constant, and `D-115`
closes that hole for the document it adds. `PINNED_COMMIT` keeps its meaning —
the third document has its own `ACHAT_WEB_PINNED_COMMIT` — so a later landing
that pins another document never re-points the authority's constant.

The specification gate is **not** discharged by this landing. It is *re-triggered*
in the sense `D-103` describes: a new document now carries a rule set with no
verdict, so the gate and the ITSO redaction review must be issued **at the new
blob** before any later increment lands on it. This note records the obligation
and does not discharge it.

## 6. Known limitations

- **The discipline test asserts structure, not adequacy.** It proves that every
  identifier is present, carries one keyword and one check, and that the header,
  literal and token rules hold. Whether a body states the right rule is the
  gate's and the ITSO's judgement at this blob, and both are owed.
- **Thirteen identifiers carry an inferred body**, because the contribution
  record
  has a finding for them and no rule wording: `AR-31` (the child-interpreter
  audit window of `D-118`), `DV-18` (the authority diff is confined to its
  declared anchors), `DV-25`…`DV-27` (one grouped record row, split into three
  rules), `T-18` (a refuted measurement is replaced, not carried), `TST-05`…
  `TST-07` (binding, enumeration, skip), `PD-15` (standard-error width),
  `TL-14` (the `SE` routing reading), `TL-17` (no per-phase gate record),
  `SEC-PRE-2` (a reservation is signed at its own class). Each is the seat's
  reading of its own record, and the seat that owns the dimension may re-word it
  without touching the identifier set.
- **Most checks read `Not Tested` at this blob**: their subjects are modules and
  carriers later increments create (`test_web_cli.py`, `test_web_report.py`,
  `docs/achat-web-cli.md`, the reservation rows of note `i8`). `D-51` forbids
  reporting one of those as a pass, and the test does not.
- **`DBA-19`'s carrier is out of step.** The intake artefact landed at `4ff87ce`
  restates the run-state cell as `no-run-row (SE-2 residual 3)` where `DBA-19`
  now reads `no-run-row (this request, kind achat-web)`; that check therefore
  reads 0 until the carrier is corrected. Owner: the `documentalist`, in the
  first landing that touches the intake artefact; this note records the gap and
  does not edit another writer's file.
- **Two upstream defects stay registered, not repaired** (`D-57`):
  `orchestration/views.py:249` and `achat/monitoring/redact.py:150`.
- **The full suite is not runnable in this environment**: on a clean tree here it
  reads `FAILED (failures=8, errors=45)` because `ruamel.yaml` and the other
  declared dependencies are absent from the available interpreter, so every
  `test_acpgen_*` module errors at import. The modules quoted above are
  stdlib-only. The Windows environment earlier notes quote is not reachable from
  this shell.
