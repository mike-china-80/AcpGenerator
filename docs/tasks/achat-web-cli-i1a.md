# `I1a` — component-spec ownership in `AGENTS.md`

Plan: [docs/plans/achat-web-cli-plan.md](../plans/achat-web-cli-plan.md) revision
v7, increment `I1a` of §4, the text of §7.4 and row `AC-24` of §8.1.
Request: [spec/achat-web-cli.spec](../../old_spec/achat-web-cli.spec), the operator's
French request, byte-unchanged (`git diff --quiet 1aaa4e2 --
spec/achat-web-cli.spec` exits `0`).
Authoring rules: plan §5 (ownership), §6.2 `D-46`, §6.4 `D-86`, §7.4.
Writer of the content: the `developer`. Reviewers, none of them the writer: the
`documentalist` for prose, the `itso` for the security clause, the
`spec_specialist` for the verdict (`D-107`).
Run phase: `dev`, the declared default of `runs.phase`; the console owns the
`runs.phase_source` cell, so this note does not read it.

## 1. What this landing is

One gate, two files, no executable product code: `AGENTS.md` gains one bullet in
the custodianship section, and `tests/test_web_ownership.py` is the predicate
that bullet is measured by. The rule the bullet states is `AR-04`'s and `D-86`'s
in prose: a file under `spec/` that carries a `Component version` row and no
`Version` row has exactly one accountable owner — content by the `developer`,
security redaction by the `itso`, verdict by the `spec_specialist` — and the set
of such files is **derived from the enumeration**, never typed.

| File | Writer | What it carries |
| --- | --- | --- |
| [`AGENTS.md`](../../AGENTS.md) | `developer` | the `**Component-spec ownership.**` bullet: one owner per component spec, the two prohibited rows (a `Version` row, membership of `AUTHORITY_SPEC_PATH`), the writer/reviewer separation, and the reopen condition for a spec the bullet does not name |
| [`tests/test_web_ownership.py`](../../tests/test_web_ownership.py) | `developer` | `AC-24`'s predicate, one test class of eight assertions, each with its own planted control |

## 2. The measured set, and the plan's two stale values

The plan says the component-spec set is **2** today (`monitoring.spec`,
`orchestrator_gui.spec`) and **3** after `I1` (`D-86`). The enumeration says
otherwise, and the row is written to read the enumeration:

```
grep -lE '^\| *Component version' spec/*.spec | xargs grep -LE '^\| *Version'
    → spec/monitoring.spec                                               → 1 file
ls spec/
    → achat-web-cli.spec, achat-web-cli.fr.md, achat-web-cli.md,
      acpgen_and_monitor.spec, acpgen_and_monitor.fr.md,
      acpgen_and_monitor.md, monitoring.spec, monitoring.fr.md,
      monitoring.md
```

`spec/orchestrator_gui.spec` is **not in the tree**: its own request withdrew it
at `bf2a923` (`docs(release): withdraw the orchestrator_gui spec and close the
cut's record`), before this increment. So the derivation reads **1 today and 2
after `I1`**, not 2 and 3 — exactly the case `D-86` says the row must survive
without amendment, because the row quotes the enumeration rather than a number.
The bullet therefore names the two live component specs and states the reopen
condition for any third one, instead of naming a withdrawn file as its owner.

## 3. How to try it

```
cd tests
python3 -B -m unittest discover -s . -p "test_web_ownership.py" -k Predicate
sed -n '/Component-spec ownership/,/^## Language/p' ../AGENTS.md
```

The first command is `AC-24`'s own invocation. The second shows the bullet as a
reader sees it.

Expected result: `Ran 8 tests … OK`, and a bullet naming
`spec/monitoring.spec` and `spec/achat-web.spec` with the three roles.

## 4. Verification evidence

Measured on this working tree, `python3` (`CPython 3.11.16`), repository
`/mnt/c/DEV/AcpGenerator`. The numbers are this landing's, not a prediction.

```
python3 -B -m unittest discover -s . -p "test_web_ownership.py" -k Predicate
    (from tests/)                                                       → Ran 8 tests, OK
python3 -B -m unittest test_spec_truthup test_spec_authority
        test_release_docs test_acpgen_packaging test_web_ownership       → Ran 127 tests, OK
python3 -B -m unittest test_orchestration_phase_migration test_spec_blob_pin
                                                                        → Ran 45 tests, OK
```

`AC-24`'s four assertions, each with its control:

| Assertion | Control that reddens it |
| --- | --- |
| the derived set is non-empty before any subset claim | an empty `spec/` would pass every subset test vacuously, so the universe is asserted first |
| zero unnamed component specs over the derived set | deleting the Part C line from the bullet leaves `spec/monitoring.spec` unnamed |
| a component spec the bullet does not name reddens | a constructed `spec/brand-new.spec` is reported unnamed |
| the set is derived, not typed | in a temporary copy: a file with neither row does not join the set, a file with a `Version` row does not join it, and a new `Component version` file joins it with no code change |

Two limits on that evidence, stated rather than implied:

- **The suite is not runnable in this environment.** The full discovery reads
  `Ran 610 tests, FAILED (failures=8, errors=45)` on a **clean** tree here,
  because `ruamel.yaml` and the other declared dependencies are absent from the
  interpreter available in this worktree: every `test_acpgen_*` module errors at
  import. The governance modules and the new module are stdlib-only and are the
  ones quoted above. The Windows environment the earlier notes quote
  (`.venv/Scripts/python.exe`) is not available from this shell.
- **`-k Predicate` selects by class name.** The filter matches because the class
  is `ComponentSpecOwnershipPredicateTests`; a rename that drops `Predicate`
  would make the invocation select nothing and print `OK` over zero tests, so
  the count `Ran 8` in the same output is part of the evidence.

## 5. Blob-pin state (`AGENTS.md`, "Specification custodianship and the blob pin")

No byte under `spec/` moves with this landing.

| Item | Value |
| --- | --- |
| `git rev-parse HEAD` at the landing parent | `595687568cfff37976acdb29e1fcc8cc06d764f1` |
| `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum` | `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd` |
| `git show HEAD:spec/acpgen_and_monitor.spec \| wc -l` | `3304` |
| Previous pin (`tests/test_spec_blob_pin.py`, `C2` of `I0b`) | the same sha256 and the same line count at `a0354c3` |
| Blob differs from the previous pin | **no** |

So the specification gate is neither re-triggered nor discharged by this
landing, and the ITSO verdict owed at `2df8299c…` is the one `I0b` records. This
landing writes no specification text and issues no verdict of its own.

## 6. Known limitations

- The bullet is prose that a test parses by path and by role name. It cannot
  detect a wrong owner (for example the `itso` named as content owner); it
  detects only an ownerless spec. That limit is the plan's, which asks for
  "0 unnamed component specs" and nothing about the quality of the naming.
- `spec/achat-web.spec` does not exist yet: the bullet names the file the next
  increment lands, and `test_the_purchase_spec_is_named_before_it_exists`
  asserts the naming rather than the file. `AC-24`'s set therefore reads 1 here
  and 2 after `I1`, as section 2 states.
- The three roles are stated once for the whole set rather than repeated per
  path. A reader who deletes one path's line still reddens the predicate; a
  reader who deletes one **role** word reddens
  `test_every_owner_role_is_named_once_for_the_set` but keeps the ownership
  claim, because the claim is about owners, not about the triad.
