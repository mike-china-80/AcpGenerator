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
  product** rather than silently recounted.

The control rows are the point: the first-pass review recorded an NVD instrument
that did not discriminate, so a "no advisories" answer from an unverified
instrument is not evidence. Every source here answers on a version that is known
to carry advisories in the same session as the clean reads.

## 5. What this correction does not claim

- **No security verdict.** `IT-11` closes on the **evidence**, and the ITSO's
  assessment of it is what closes the condition; this note is the developer's
  measurement.
- **No claim of a permanent clean set.** An advisory published after
  2026-12-05 is outside this consultation; it is regenerated when the lock moves.
- **No change to the running environment.** The repository `.venv` was not
  reinstalled; the two locks were proven by installing into a throwaway
  `--target` directory, so no operator environment moved.
- **No `spec/` text moved** for this correction, so no spec verdict is affected
  by it.
