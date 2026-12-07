# T8 - `DB-16`: hub and link key uniqueness, the ruling and the section 15.6 contradiction

| Key | Value |
| --- | --- |
| Task | `T8` of [the plan](../plans/acpgen-and-monitor-plan.md) §3 (row `T8`), acceptance check §4.11, scope §2 item 9 |
| Owner | `dba_dwh_specialist`; reviewer `architect` (no session available in this phase - §0), then `team_lead` |
| Branch | `task/acpgen-v2.3.0` (one branch for the whole plan) |
| Scope | Offline only. The authority, the committed goldens and `acpgen/rules.py` are **read**; no database, no credential, no network, no `oracledb` import and **no generated SQL is executed**. `spec/`, `acpgen/**` and `tests/fixtures/**` are read-only for this task |
| Request | authority Part B §10, §10.2, §10.3, §11, §15 item 6; plan §3 row `T8`, §4.11, §6; the goldens `T4`+`T7` regenerated at `30482db`; decision `OD-6 (a)` and the DV decisions of [the rebuild plan](../plans/acpgen-rebuild-plan.md) §5 item 1, quoted in §2.7 |
| Baseline | `git rev-parse HEAD` = `30482db77ca3015b449998d5a2432a11013f95ed`; authority at HEAD = `authority@7176ab29` = **2907** lines (`git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum` -> `7176ab29…`, `\| wc -l` -> `2907`); committed blob equals the worktree copy (`git status --porcelain spec/` -> empty); win64 CPython **3.14.7**, `Windows-11-10.0.26300-SP0`, umask **0022** |

Every number below carries the command that produced it and the host it was
measured on. A statement about Oracle's behaviour that no command here can
produce is labelled **claimed**, and nothing in this note depends on one. Every
citation of the authority is anchored by **heading plus quoted sentence**, never
by line (§4.0.3 of the plan), so it survives the spec writes of `T1b-2`.

## 0. Precedence applied, and the review that is missing

`agents/team_lead.md` precedence rule 1 makes an architect recommendation final,
and the plan's §5.1 preamble adds that **data rules are the
`dba_dwh_specialist`'s with the architect**. Read together, the two mean this
ruling is the specialist's to make and the architect's to overturn, and neither
half is optional. **No architect session is available in this phase**, so the
review is missing and this note says so instead of implying it happened: the
ruling below is issued as the specialist's, **pending that review**, and it is
written so that the architect can overturn it without touching the measured
premise - §2 is measurement (key lists, guard shapes, token counts) and stays
true whatever the ruling becomes. Scheduling the outstanding `architect` review
of this note is `team_lead`'s, at `T8`'s integration review or, at the latest,
beside `T1b-2`'s §15.6 amendment.

Precedence rule 4 is the reason §4 of this note **records** a spec
contradiction instead of repairing it: the most recent spec is the truth and
superseded content is documented, never silently deleted. The authority is not
this task's file, and `T1b-2` carries its amendment.

## 1. Decision

**A hub's identity is its hash key, and a link's identity is its link hash key.
The generated DDL does not enforce either identity today, and this release must
not claim that it does.**

Three clauses, and they are one decision:

1. **The emitted key enforces the pair, not the identity.** Every RDV hub and
   link table carries `CONSTRAINT PK_<object> PRIMARY KEY (<HK_<object>>,
   LOAD_DTS)` (§2.1). The database therefore refuses a second row with the same
   hash key **and** the same `LOAD_DTS`, and accepts a second row with the same
   hash key and a different `LOAD_DTS`. The DV 2.1 key for these two object
   kinds - and the rule §10.3 states for them - is the hash key alone.
2. **Hash-key uniqueness today is a loader invariant, carried by the load SQL
   and by nothing else.** Two constructs hold it: `GROUP BY <alias>.<hk>` in
   `first_seen` (one row per hash key per batch) and the **hash-key-only**
   `NOT EXISTS` anti-join against the target (§2.3). Neither is a declarative
   constraint, so the invariant covers the generated loader and stops where the
   loader stops - a second session, an out-of-band write, or a future generator
   path that forgets the anti-join is refused by nothing.
3. **The corrective constraint is ruled, not emitted.** The DV-correct physical
   key for a hub and for a link is `HK_<object>` alone. It is **not** written by
   this task: the DDL is a golden, `T4` is the sole golden writer, and no
   approved plan row authorises a DDL change ahead of the authority amendment
   that would have to accompany it. `T1b-2`'s §15.6 sentence and this constraint
   land together or not at all (§4, option B). The pair key is **not** dropped
   by that change - it is the re-run safety net §2.7 records - it becomes
   implied by the key on the hash key alone, or it is kept beside a
   `UNIQUE (HK_<object>)`; either variant preserves what it is there for.

**Satellites are outside this ruling on purpose.** A standard satellite keeps
`(HK, LOAD_DTS)` and a multi-active satellite keeps `(HK, LOAD_DTS,
<sub-sequence>)`, because insert-only historization is exactly what those keys
exist for; there the composite key **is** the identity. Widening this ruling to
satellites would destroy history, so the test pins the satellite keys too, to
make that mistake redden.

**What this task delivers as enforcement** is a red-able assertion set and this
note: the key lists, the loader guard, the §10.3 rule and the note's own
quotations are asserted by `tests/test_acpgen_hub_uniqueness.py`, with planted
violations that must redden. It delivers **no schema change** and **no claim**.

## 2. Measured premise

Host for every figure in this section: win64 CPython **3.14.7**,
`Windows-11-10.0.26300-SP0`; commands run from the repository root of
`task/acpgen-v2.3.0` at `HEAD = 30482db`, `authority@7176ab29` = 2907 lines.

### 2.1 The key the generated DDL carries

Heading `### 10.2 Technical columns` of Part B fixes the column set; the key
comes from the rule table, not from the template. Each golden is cited by the
banner line that opens it and by the statement it contains, never by a line
number. The four committed hub and link DDL goldens carry exactly:

```text
tests/fixtures/golden/ddl/10_hubs.sql
  heading: "-- ddl/10_hubs.sql: one hub table per object, then its ghost row."
  statement CREATE TABLE RDV.HUB_CUSTOMER:
    CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)

tests/fixtures/golden/satellites/ddl/10_hubs.sql
  heading: "-- ddl/10_hubs.sql: one hub table per object, then its ghost row."
  statement CREATE TABLE RDV.HUB_CUSTOMER:
    CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)

tests/fixtures/golden/link/ddl/20_links.sql
  heading: "-- ddl/20_links.sql: one link table per object, then its ghost row."
  statement CREATE TABLE RDV.LNK_ORDER_PRODUCT:
    CONSTRAINT PK_LNK_ORDER_PRODUCT PRIMARY KEY (HK_ORDER_PRODUCT, LOAD_DTS)

tests/fixtures/golden/satellites/ddl/20_links.sql
  heading: "-- ddl/20_links.sql: one link table per object, then its ghost row."
  statement CREATE TABLE RDV.LNK_ORDER_PRODUCT:
    CONSTRAINT PK_LNK_ORDER_PRODUCT PRIMARY KEY (HK_ORDER_PRODUCT, LOAD_DTS)
```

`grep -rn "PRIMARY KEY" tests/fixtures/golden --include="*.sql" | wc -l` ->
**18**, and `grep -rc "CREATE TABLE" tests/fixtures/golden --include="*.sql" |
awk -F: '{s+=$2} END {print s}'` -> **18**: one key per table, no table without
one. The test locates the statements and their column lists, never a line
number, so a regenerated golden with a shifted offset cannot make this section
wrong while the key is unchanged.

The composite key is a **rule-level** choice, shared by both kinds:
`acpgen/rules.py` declares `LOAD_RULES[KIND_HUB]` and `LOAD_RULES[KIND_LINK]`
with `key_columns=("hash_key", "load_dts")`, and `sqlgen._key_columns` expands
those tokens into the `PRIMARY KEY` clause. Changing the key for hubs and links
without changing the satellites therefore means a **new rule record**, not an
edit to a template - which is why the corrective constraint of §1 clause 3 is a
design change with a golden regeneration in it, never a one-line fix.

### 2.2 What the DDL does not carry

```text
grep -ro "UNIQUE" tests/fixtures/golden --include="*.sql" | wc -l   -> 0
find tests/fixtures/golden -name "*.sql" | wc -l                   -> 28
```

**Zero** `UNIQUE` tokens over **28** committed `.sql` goldens, **18** tables and
**18** primary keys. The generated DDL declares no uniqueness beyond the primary
keys listed in §2.1, on any object of any kind, in any of the five golden trees
(`.`, `link/`, `satellites/`, `bv/`, `odt/`). In particular the hub's
business-key columns carry **no** constraint at all: `CUSTOMER_NO
VARCHAR2(10)` is nullable and unindexed by any key of its own.

Measured consequence, stated as the property this note refuses to overstate:
**the generated SQL does not enforce hash-key uniqueness.** A pair of rows
`(HK = X, LOAD_DTS = t1)` and `(HK = X, LOAD_DTS = t2)` satisfies every
constraint the DDL declares. Oracle would refuse the same-hash-key,
different-timestamp pair only if a key or unique constraint on the hash key
existed, and none is emitted (**claimed** for the refusal itself: no Oracle is
reachable from this task, `BLK-ORACLE-05` stands, and the reopen condition of §5
is the measurement that would replace this sentence).

### 2.3 The hash-key-only guard, quoted

Hub, `tests/fixtures/golden/load/HUB_CUSTOMER.sql`, cited by its banner line
`-- HUB_CUSTOMER (hub) from CUSTOMER_V.` and by its two statements (statement 1
of 2, the initial load; statement 2 of 2, the micro-batch delta):

```text
first_seen AS (
  SELECT
    s.HK_CUSTOMER,
    MIN(s.CUSTOMER_NO) KEEP (DENSE_RANK FIRST ORDER BY s.LOAD_DTS,
      s.CDC_SCN) AS CUSTOMER_NO,
    MIN(s.LOAD_DTS) AS LOAD_DTS
  FROM src s
  GROUP BY s.HK_CUSTOMER
)
SELECT
  f.HK_CUSTOMER, f.CUSTOMER_NO, f.LOAD_DTS, :record_source
FROM first_seen f
WHERE NOT EXISTS (
  SELECT 1 FROM RDV.HUB_CUSTOMER t
  WHERE t.HK_CUSTOMER = f.HK_CUSTOMER
);
```

Link, `tests/fixtures/golden/link/load/LNK_ORDER_PRODUCT.sql`, cited by its
banner line `-- LNK_ORDER_PRODUCT (link) from ORDER_LINE_V.`, likewise in both
statements:

```text
  GROUP BY s.HK_ORDER_PRODUCT
)
...
WHERE NOT EXISTS (
  SELECT 1 FROM RDV.LNK_ORDER_PRODUCT t
  WHERE t.HK_ORDER_PRODUCT = f.HK_ORDER_PRODUCT
);
```

The anti-join predicate names the hash key and nothing else - not `LOAD_DTS`,
not the business key, not a hub key of a link - so the guard is a
**hash-key-only** guard, and it is the only construct that keeps one row per
key. The probe is index-supported: the primary key's leading column is the hash
key, so the anti-join is a key-range probe rather than a scan (**claimed** for
the access path; `BLK-ORACLE-05` again).

`grep -c "WHERE t\." tests/fixtures/golden/load/HUB_CUSTOMER.sql` -> **2** and
the same on `link/load/LNK_ORDER_PRODUCT.sql` -> **2**: one anti-join per
statement, four across the two objects, all four on the hash key alone.
`grep -c "GROUP BY s\.HK_"` -> **2** for the hub and **2** for the link.

### 2.4 Why the second key column never constrains a loader row

Within one statement the loader produces at most one row per hash key:
`GROUP BY <alias>.<hk>` collapses the batch, and `MIN(<alias>.LOAD_DTS)` takes
the key's **first appearance**. Across statements the anti-join suppresses a
hash key already present in the target. So the pair a loader row carries is
`(HK, min LOAD_DTS of that HK in that batch)`, and for every key the loader
writes there is exactly one such pair.

That makes the `LOAD_DTS` component of the primary key a **no-op for
loader-produced rows**: it can never distinguish two rows the loader inserts,
because the loader never inserts two. The composite key therefore degenerates
to "one row per hash key" *for the loader*, and to "nothing at all" for any
other writer. Two readings follow, and the note records both because they are
not the same claim:

- **for the generated loader**, hash-key uniqueness holds by construction
  (measured on the text, §2.3);
- **for the table**, it holds for no reason the database enforces (§2.2).

### 2.5 What the guard is not

The anti-join is a **read-then-insert inside one statement**, not a lock and not
a constraint: `INSERT ... SELECT ... WHERE NOT EXISTS (...)` takes no lock on a
row that does not exist, and two statements that run concurrently over the same
hash keys can both find the target empty and both insert. The generator emits no
retry, no `MERGE`, no serialization hint and no unique constraint to convert the
race into an error. This is **reasoned from the emitted text, not measured** -
measuring it needs two sessions on an approved schema, which this task does not
have (`BLK-ORACLE-06`). It is recorded as a risk of the same ruling, not as a
finding against the loader, whose single-session re-run behaviour is idempotent
by the same anti-join.

### 2.6 One data-quality observation, recorded and not blocking

The `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)` projection keeps the
**first** business-key spelling of a hash key and silently drops any later
spelling of the same key. That is the ruled shape (`OD-12` of the plan) and it
is right for a hub, whose row must be single-valued. What it costs is
auditability: a divergent spelling (case, whitespace, `NULL` against
`null_replacement`) leaves no trace in the hub, and would leave one in a
satellite only if the diverging column is part of that satellite's column set.
Recorded as an observation on the ruled shape, not as a defect of this task and
not as a reason to reopen `DB-3`.

### 2.7 Why the pair key exists, and why that does not make it the identity

The composite key is not an accident of the template, and this note would be
wrong to call it one. [The rebuild plan](../plans/acpgen-rebuild-plan.md) §5
("Data Vault decisions to pin in the spec before L3"), item 1, rules it:

> `LOAD_DTS` derived deterministically from `CDC_TS`, plus unique constraints
> `(HK_x, LOAD_DTS)` and `(HK_x, LOAD_DTS, subsequence…)` - without them §10.4's
> idempotency claim is false.

That is a **re-run** argument, and it is sound: the pair key is the safety net
that turns a re-run which defeats the anti-join - two concurrent statements, a
stale read of the target - into an `ORA-00001` instead of a second row. It is
not a **key-identity** argument, and read as one it names the wrong key. The two
purposes are different, and one composite constraint cannot serve both:

- **idempotency** needs the pair, because a re-run must be refused when it
  re-presents the same `(key, appearance)`;
- **identity** needs the hash key alone, because a hub may hold exactly one row
  per key whatever the appearance.

The generator serves both goals with one construct - the pair key beside the
anti-join - so idempotency is *enforced* and identity is *convention*. `DB-16`
is the name of that gap, and §4 is where it meets the authority. Nothing in this
section contradicts the rebuild plan's ruling: the pair key stays for the reason
the plan gives, and the identity constraint is **additive** to it - the change
§4 calls Option B adds the hash-key key, it does not remove the pair.

## 3. Golden consequences

`T4`+`T7` regenerated every golden at `30482db`. Three consequences bear on this
ruling, and the first two are measurements against `HEAD^`.

### 3.1 The key list is unchanged by the regeneration

```text
git show HEAD^:tests/fixtures/golden/ddl/10_hubs.sql | grep "PRIMARY KEY"
  CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)
git show HEAD^:tests/fixtures/golden/link/ddl/20_links.sql | grep "PRIMARY KEY"
  CONSTRAINT PK_LNK_ORDER_PRODUCT PRIMARY KEY (HK_ORDER_PRODUCT, LOAD_DTS)
git grep -c "UNIQUE" HEAD^ -- 'tests/fixtures/golden/*.sql' | wc -l   -> 0
```

Identical to §2.1 and §2.2 at HEAD: the regeneration moved no key and added no
`UNIQUE`, before or after. So `DB-16` was **not** silently repaired by `T4`, and
this note is not describing a state that a later fingerprint could explain away:
the same measurement reddens if the key changes in either direction.

### 3.2 The guard's input became single-valued

`HEAD^` grouped `first_seen` by the hash key **and** the business key:

```text
first_seen AS (
  SELECT
    s.HK_CUSTOMER, s.CUSTOMER_NO, MIN(s.LOAD_DTS) AS LOAD_DTS
  FROM src s
  GROUP BY
    s.HK_CUSTOMER, s.CUSTOMER_NO
)
```

with no statement of what that costs. `HEAD` groups by the hash key alone and
projects the business key through `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS,
CDC_SCN)`, and the artifact now carries both failure branches in its own
comment block, immediately before `first_seen`:

```text
-- Grouping by the business key as well would give one hash key two rows:
-- the target's (hash key, LOAD_DTS) key then refuses the second row with
-- ORA-00001 when the two timestamps are equal, and accepts a duplicate
-- hash key when they differ. KEEP (DENSE_RANK FIRST) is what keeps the
-- projection single-valued without that second grouping column.
```

That comment is the artifact **stating this ruling's premise itself**, which is
why §2 can quote a golden instead of arguing: with the old grouping the
loader's own batch could hand the anti-join two rows for one hash key, and the
composite key then refused the second only when the timestamps were equal -
**accepting a duplicate hash key when they differed**. The hash-key-only guard
was already hash-key-only at `HEAD^`; what `T4` changed is that its input is now
guaranteed single-valued, so the guard is sound rather than merely present.

### 3.3 What follows for the §15.6 sentence

The offline substitute of §15 item 6 names `(HK, LOAD_DTS)` uniqueness. After
the regeneration that sentence is **exactly true about the text** and, read as
evidence for key integrity, **measurably insufficient**: the duplicate that
§15 item 7 forbids is the one the composite key accepts. §4 records the
contradiction; the amendment is `T1b-2`'s.

## 4. The section 15.6 contradiction, recorded and not repaired

Three sentences of the authority, cited by heading and quoted; the first is
line-wrapped in the file and is quoted here joined back into one line.

Part B §15, heading `## 15. Acceptance criteria`, item 6, its offline
substitute:

> Offline substitute accepted today: DDL text goldens that parse, carry
> `(HK, LOAD_DTS)` uniqueness, use NLS-pinned `TO_CHAR` and contain no
> `SYSDATE`.

*(Re-anchored by `T1b-2`: the quotation above is the **pre-amendment** form. Under
Option A the item now reads "parse, use NLS-pinned `TO_CHAR` and contain no
`SYSDATE`", then states that the pair key is the re-run's and that hash-key
uniqueness is a loader invariant the DDL does not enforce, with `DB-16` open - so
this note's contradiction §4 records is **closed in the authority** while the
debt it names stays open.)*

Part B §15, the same heading, item 7:

> Initial load then micro-batch on a test dataset yield a compliant RDV (no
> duplicates, correct history, idempotent re-run).

Part B §10.3, heading `### 10.3 Load patterns`, the two rows of its table:

> | Hub | Insert missing HKs (distinct over the batch). |
> | Link | Insert missing link HKs. |

**The contradiction, in one sentence.** §10.3 states the hub and link rule at
the level of the **hash key** ("insert missing HKs"), item 7 accepts a
substitute only for a compliant RDV with **no duplicates**, and item 6's
substitute names a key that is the **pair** `(HK, LOAD_DTS)` - so the authority
asserts a hash-key rule in one place and a pair-level key in another, with no
sentence reconciling them, and the goldens are consistent with item 6 and only
procedurally consistent with §10.3 (§2.2, §2.4).

Two readings, and they are both live today:

- **as a statement about the text**, item 6's substitute is true - measured,
  §2.1 - and it says nothing false;
- **as an offline substitute for a criterion about keys**, it is misleading:
  pair-level uniqueness is strictly weaker than the hash-key rule §10.3 states,
  and a reader who takes it as evidence for item 7's "no duplicates" is reading
  a property the DDL does not have.

**Disposition, and whose it is.** Two options, both outside this task's files:

- **Option A (`T1b-2`, no DDL change):** §15 item 6 keeps "parse", the
  NLS-pinned `TO_CHAR` and "no `SYSDATE`", and its `(HK, LOAD_DTS)` clause is
  replaced by a sentence that states what the key is **and** that hash-key
  uniqueness is a loader invariant the DDL does not enforce, with the two block
  codes unchanged. Cheap, truthful, and it leaves `DB-16` open as a named debt.
- **Option B (a ruling plus `T4`'s next golden write):** the DV-correct key is
  ruled - hubs and links on the hash key alone, satellites unchanged - §10.2's
  `Hub`/`Link` rows, §10.3's two rows and §15 item 6 change together, and the
  goldens are regenerated by their owner. Expensive, and the only option that
  makes item 7's "no duplicates" a database property rather than a loader habit.

I rule for **A now and B as the payback**, because B ahead of an approved
authority amendment would put the code ahead of its own norm, which is the
inversion this plan rejects everywhere else. `T1b-2` owns the §15.6 sentence;
`T4` owns any golden. This note edits neither, and precedence rule 4 is why the
contradiction is written down here instead of being deleted from the spec.

## 5. Reopen condition

The ruling of §1 stands until one of four conditions is met, each with what
closes it:

| Id | Condition | What closes it |
| --- | --- | --- |
| **R-1** | An approved non-production Oracle schema is reachable through `acpgen`'s own entry points - the reopen trigger `BLK-ORACLE-05` already carries - and one probe is measured there: `INSERT (HK = X, LOAD_DTS = t1)`, then `INSERT (HK = X, LOAD_DTS = t2)`. Nothing in today's schema refuses that pair (§2.2), so the probe is expected to succeed and to **confirm** this finding without changing a line of it | The same probe refused with `ORA-00001`, and `USER_CONSTRAINTS` showing the key on `HK_<object>` alone (or a `UNIQUE (HK_<object>)` beside it). Evidence attached to the task note of whichever task writes that DDL |
| **R-2** | The operator rules that `(HK, LOAD_DTS)` stays the emitted key permanently | The risk is recorded as accepted with the loader invariant named as its control, in `T9`'s Known limitations; then §15 item 6 must still stop implying key integrity, so Option A of §4 becomes mandatory rather than chosen |
| **R-3** | A second writer of hub or link rows appears - a manual fix script, another generator path, an ODT flow that does not carry the anti-join | The ruling is re-taken as **blocking** until the schema carries the constraint: the loader invariant cannot cover a writer that is not the loader |
| **R-4** | The `architect` review of this note, when it happens, overturns any clause of §1 | The ruling is restated and this note is corrected in place; the measured premise of §2 is deliberately independent of the ruling, so only §1, §4 and §5 can move |

Until R-1 or R-2 is measured, **no note, changelog entry or release document may
say that hub or link hash keys are unique today.** That sentence is the one this
task exists to withhold.

## 6. What this note does not claim

- **No Oracle.** `BLK-ORACLE-05` and `BLK-ORACLE-06` stand. Not one generated
  statement was executed; every Oracle-behaviour sentence above is labelled
  **claimed**. Nothing here closes, weakens or narrows either block.
- **Not that the goldens prove §15.6 or §15.7.** They prove **text** - a
  `PRIMARY KEY` on a named column list, an anti-join whose predicate is the hash
  key, and the absence of any `UNIQUE` token. They prove nothing about a load.
- **Not that hub business keys are unique.** They are not even constrained; what
  the normalization gives is that two spellings of one key hash to one value,
  which is a different statement (§10.1).
- **Not that the loader is concurrency-safe.** §2.5 is reasoning from the text.
- **No schema change, no golden change, no authority change.** `spec/`,
  `acpgen/**` and `tests/fixtures/**` were read, never written; the §15.6
  contradiction is recorded for `T1b-2`, and the DDL for `T4`.
- **The earlier findings stand unamended:** the rule-by-rule DV conformance
  review, the `DB-16` ruling as recorded here, and "Part B's SQL is not loadable
  today".

## 7. Verification

```text
cd tests && ../.venv/Scripts/python.exe -B -m unittest test_acpgen_hub_uniqueness
  -> Ran 29 tests ... OK
```

Host: win64 CPython **3.14.7**, `Windows-11-10.0.26300-SP0`. `T8` is a code-only
task, so by §4.0.3 of the plan its result holds across a spec write and is valid
on this acceptance host; nothing here is timed and the tree is otherwise held by
other writers, so the figure is the count at the moment of the run, not a pinned
total.

The module asserts the four properties of §1 and §2 - the key list of every hub
and link DDL golden, the absence of a `UNIQUE` token across the tree, the
hash-key-only guard in both statements, and the note's four fields with the
quotations they are allowed to make - and each one is paired with a planted
violation that must redden it: a single-column key, an added `UNIQUE` (named and
inline), a second primary key, a `LOAD_DTS`-bearing anti-join, a second grouping
column, a note quoting a key the code does not emit, a note carrying a `UNIQUE`
declaration, a note that drops its non-claim sentence, a note that drops the
`§10.3` quotation, a note that drops the pair key's origin, and a note carrying
two headings for one field.

**Where this check stops, deliberately.** It pins the `### 10.3 Load patterns`
rows - the rule the ruling rests on - and it does **not** pin item 6's sentence:
`T1b-2` owns that sentence and must be able to rewrite it under Option A without
a red from `T8`. The test locates item 6 by heading and asserts its block code
and its owner, which is what §4 relies on. Under Option B the `§10.3` rows and
the goldens change too, and then this module reddens **by design**: it carries
the premise of a ruling that has been re-taken, and the response is to re-issue
both, not to relax the check.
