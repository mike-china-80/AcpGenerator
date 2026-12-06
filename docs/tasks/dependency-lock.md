# The dependency lock and its advisory record (`K-4`, `IT-11`)

| Key | Value |
| --- | --- |
| Correction | **`K-4`** of [the review record](acpgen-v2.3.0-review.md) section 7; closes `IT-11` of [plan-hygiene.md](plan-hygiene.md) section 7 |
| Owner | `developer` (the lock and this record), `itso` (the advisory verdict). Coordinated by `team_lead`, per the plan's section 8 `itso` row |
| Branch | `task/acpgen-v2.3.0`; worktree `/mnt/c/DEV/AcpGenerator` |
| Host | win64 CPython **3.14.7** (`.venv/Scripts/python.exe`, `MSC v.1944 64-bit`, `Windows-11-10.0.26300-SP0`); WSL2 `git`, `sha256sum`, `curl` on the same worktree |
| Files | [requirements.txt](../../requirements.txt) (the input), [requirements.lock](../../requirements.lock) (the closure), [requirements-db.lock](../../requirements-db.lock) (the `db` extra), [dependency-advisories.md](../dependency-advisories.md) (the consultation) |

`IT-11` asked for two things and got neither before this correction: a lock whose
distributions are hash-pinned and complete, and a dependency-advisory
consultation committed with its source, feed and timestamp. What was measured at
`3a9a07f`, per the review record: `grep -c . requirements.lock` → **9** lines and
`grep -c -- --hash requirements.lock` → **0** pins, `requirements.txt` a single
comment line, `grep -ci oracledb requirements.lock` → **0** and no consultation
in the tree at all.

## 1. The lock, regenerated and hash-pinned

**Direct requirements.** `requirements.txt` is now the real input: the generator's
runtime dependency (`[project].dependencies` → `ruamel.yaml>=0.18,<0.20`) and the
test runner (`[project.optional-dependencies].test` → `pytest>=8,<10`), each
under the comment that says what it is and how the closure is regenerated.

**The closure, from the measured environment.** The pins are the versions the
repository `.venv` actually carries (§3), downloaded as wheels and hashed:

```text
$ .venv/Scripts/python.exe -m pip download --only-binary=:all: --dest /tmp/lockwheels \
    colorama==0.4.6 iniconfig==2.3.1 packaging==26.4 pip==26.2.1 pluggy==1.7.0 \
    Pygments==2.21.0 pytest==9.2.0 ruamel.yaml==0.19.1
→ 8 wheels saved
$ cd /tmp/lockwheels && for f in *.whl; do sha256sum "$f"; done
→ the eight hashes written into requirements.lock
```

`requirements.lock` carries **one `--hash=sha256:` pin per distribution** and no
editable VCS requirement. The `-e git+https://…@e199c134…#egg=acpgen` line the
review flagged is **removed**, not hashed: an editable checkout of this
repository is what `pip install -e .` installs from the worktree, pip cannot
hash-pin it, and it is not a dependency of anything here. Leaving it in a
`--require-hashes` file is not possible — pip refuses — so the choice was
between removing it and keeping a lock that cannot be enforced.

**Proof that the lock installs and that the gate can redden** (two commands, run
this session):

```text
$ .venv/Scripts/python.exe -m pip install --require-hashes --target /tmp/locktarget \
    -r "C:/DEV/AcpGenerator/requirements.lock"
Successfully installed Pygments-2.21.0 colorama-0.4.6 iniconfig-2.3.1 packaging-26.4
pip-26.2.1 pluggy-1.7.0 pytest-9.2.0 ruamel.yaml-0.19.1

$ sed 's/07acdcf8…/0000…/' requirements.lock > build/tampered.lock
$ .venv/Scripts/python.exe -m pip install --require-hashes --target build/tamptarget \
    -r "C:/DEV/AcpGenerator/build/tampered.lock"
ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE. …
        Expected sha256 0000000000000000000000000000000000000000000000000000000000000000
```

The second command is the control: a lock whose bytes are not the measured bytes
is refused, so "the install succeeded" is a property of the pins and not of pip's
goodwill. The tampered copy and its target directory were deleted afterwards;
`git status --porcelain build` was empty.

## 2. The decisions this correction takes

| Question the review asked | Decision | Reason |
| --- | --- | --- |
| `oracledb`: pin it, or decide it? | **Pinned, in a second lock** — [requirements-db.lock](../../requirements-db.lock), `oracledb==4.0.2` with its four transitive distributions (`cryptography`, `cffi`, `pycparser`, `typing_extensions`), every one hash-pinned | The driver sits behind `pyproject.toml`'s `db` extra and is imported lazily (`acpgen/discovery.py`), so the console, the generator's offline path and the whole offline suite run without it — and this repository's spawn environment is default-deny. A single lock would force a database driver and a large binary wheel into every install, including the console's. Two locks keep the console closure driver-free and still leave the database path pinned and enforceable. Measured install: `pip install --require-hashes -r requirements-db.lock` → `Successfully installed cffi-2.1.1 cryptography-51.0.1 oracledb-4.0.2 pycparser-3.12 typing_extensions-4.16.0`. |
| The editable VCS pin | **Removed** | See §1: it cannot be hash-pinned, and it is not a dependency. |
| `pip` in a requirements file | **Kept, pinned** | It is in the measured environment and reproducing that environment exactly is what a lock is for; it installs under `--require-hashes` like the rest. |
| `requirements.txt` | **A real input** | §1: the two direct requirements of `pyproject.toml`, and nothing else — the closure belongs in the lock. |

**The `db` lock is host-shaped, and that is recorded, not hidden:** its wheels are
the measured host's tags (`cp314`/`win_amd64`). A POSIX environment regenerates
that file with the same procedure and different bytes; it must not be installed
from on a host whose platform it does not carry. The console lock has the same
property in principle — its eight distributions are pure-Python wheels, so in
practice it installs anywhere Python 3.11+ does.

## 3. The measured environment the pins come from

```text
$ .venv/Scripts/python.exe -m pip list --format=freeze
colorama==0.4.6
iniconfig==2.3.1
packaging==26.4
pip==26.2.1
pluggy==1.7.0
Pygments==2.21.0
pytest==9.2.0
ruamel.yaml==0.19.1
```

Nine lines before this correction, the editable `acpgen` checkout among them;
eight distributions after it, in the lock.

## 4. The advisory consultation

The consultation is committed as a file of its own —
[dependency-advisories.md](../dependency-advisories.md) — because `IT-11` asked
for a **record** carrying source, feed and UTC timestamp per source, and because
a record inside a task note is easy to lose. It holds:

- **OSV** (`api.osv.dev`, 2026-12-05T23:34:15Z): 13 queries, zero advisories, one
  control row (`urllib3 1.26.0`) that returns advisories;
- **GitHub Advisory Database** (`api.github.com/advisories`, 2026-12-05T23:41:28Z):
  13 queries, zero rows, one control row (`urllib3 1.26.0` → 12 rows);
- **CISA KEV** (`catalogVersion 2026.12.04`, downloaded 2026-12-05T23:41:37Z):
  zero product matches, and the two substring hits (`FatPipe`/`Dirty Pipe` for
  `pip`, "Elliptic Curve Cryptography" for `cryptography`) recorded as **not this
  product** rather than silently recounted;
- **NVD / CVE** (`services.nvd.nist.gov`, CPE discovery then one
  `cves/2.0?cpeName=` query per distribution, `2026-12-06T01:15:12Z` to
  `01:15:43Z`): only **4** of the 13 distributions name a CPE at all — `pip`
  **240** CPE names (`pypa:pip`, `pip-installer:pip`), `Pygments` **10**,
  `ruamel.yaml` **211**, `cryptography` **353**; the other nine name none, so the
  version-scoped channel cannot see them. The four exact-version queries answer
  **1** for `pip` 26.2.1 and **0** for the other three, with the control
  `pypa:pip` 19.0 → **6** CVEs at `2026-12-06T01:17:30Z`;
- **EPSS** (`api.first.org/data/v1/epss`, scores dated `2026-12-04`): read **per
  identifier**, and the two identifiers answer different scores —
  `CVE-2018-20225` `0.017800` (percentile `0.790130`) and `CVE-2025-71176`
  `0.001540` (`0.046730`), which is what makes the feed's answer per-row rather
  than a page; the scores prioritise and decide nothing;
- **Vendor channels** (`oracle.com/security-alerts/` at `2026-12-06T01:17:51Z`,
  the python-oracledb release notes at `01:17:52Z`, the PSF security channel,
  PyCA and Microsoft MSRC, the last three on 2026-12-06): Oracle names no
  `oracledb` entry, the driver's release notes carry no CVE id and list newer
  releases (26.0.0 / 26.0.1, September 2026) as a **currency observation with no
  verdict**, no PSF advisory names 3.14.7, PyCA publishes through the GitHub
  Advisory Database already consulted, and MSRC answers while seeing no Microsoft
  product in either lock — a **scope boundary, not a clean source**. **The gap is
  a gap:** ten of the thirteen distributions publish no vendor advisory channel
  this consultation could reach, so GHSA, OSV and NVD are the only channels that
  exist for them;
- **The one in-scope finding: `CVE-2018-20225` on `pip` 26.2.1.** `vulnStatus`
  `Modified` and **tagged disputed** by `cve@mitre.org`; CVSS v3.1 **7.8 HIGH**;
  the configuration is `pypa:pip:*`, so **every** pip version is affected and
  **no fix version exists**; it applies only with `--extra-index-url` and only
  while the requested name is absent from the public index; and the mitigation
  this repository already holds is the `--require-hashes` gate of both locks,
  where a substituted wheel fails on its digest rather than on its version. The
  full row, its references and its EPSS line are §1.3 of
  [dependency-advisories.md](../dependency-advisories.md). No verdict is written
  here.

The control rows are the point: the first-pass review recorded an NVD instrument
that did not discriminate, so a "no advisories" answer from an unverified
instrument is not evidence. Every source here answers on a version that is known
to carry advisories in the same session as the reads it calibrates — which is
what makes the **one** advisory in scope a measurement rather than a headline,
and why the first version's "zero advisories for all 13 pinned distributions"
could not stand.

## 5. What this correction does not claim

- **No security verdict.** `IT-11` closes on the **evidence**, and the ITSO's
  assessment of it is what closes the condition; this note is the developer's
  measurement.
- **No claim of a permanent clean result.** An advisory published after
  2026-12-06 is outside this consultation — and its answer is not "clean" anyway:
  `CVE-2018-20225` is in scope and undisposed. The consultation is regenerated
  when the lock moves.
- **No change to the running environment.** The repository `.venv` was not
  reinstalled; the two locks were proven by installing into a throwaway
  `--target` directory, so no operator environment moved.
- **No `spec/` text moved** for this correction, so no spec verdict is affected
  by it.
