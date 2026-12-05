# Dependency-advisory consultation — the `v2.3.0` closure

Record of the dependency-advisory consultation required by plan section 8 (the
`itso` row) and closed as `IT-11`. It is a **record of measurement**, not a
security verdict: the ITSO owns that verdict, and nothing here may be cited as an
approval.

| Key | Value |
| --- | --- |
| Subject | the pinned closure of `requirements.lock` (8 distributions) and `requirements-db.lock` (5 distributions) |
| Performed | **2026-12-05**, UTC timestamps per source below, from the console host |
| Method | one query per distribution and exact version against each source; a **control row** per source with a version that is known to carry advisories, so a source that answers nothing is distinguishable from a source that finds nothing |
| Feeds | OSV (`api.osv.dev`), GitHub Advisory Database (`api.github.com/advisories`), CISA KEV catalog (`cisa.gov`, `catalogVersion 2026.12.04`) |
| Result | **zero advisories and zero KEV entries** for all 13 pinned distributions at their pinned versions |
| Owner | `itso` (the verdict); `developer` (the measurement and this record) |

The lock itself is [requirements.lock](../requirements.lock) and
[requirements-db.lock](../requirements-db.lock); the procedure that regenerates
them, and every decision behind them, is in
[tasks/dependency-lock.md](tasks/dependency-lock.md).

## 1. OSV — one query per distribution

Feed: `POST https://api.osv.dev/v1/query` with
`{"package":{"name":"<name>","ecosystem":"PyPI"},"version":"<version>"}`.
Consulted at **2026-12-05T23:34:15Z**.

| Distribution | Version | Advisories returned |
| --- | --- | --- |
| `colorama` | 0.4.6 | none |
| `iniconfig` | 2.3.1 | none |
| `packaging` | 26.4 | none |
| `pip` | 26.2.1 | none |
| `pluggy` | 1.7.0 | none |
| `Pygments` | 2.21.0 | none |
| `pytest` | 9.2.0 | none |
| `ruamel.yaml` | 0.19.1 | none |
| `oracledb` | 4.0.2 | none |
| `cryptography` | 51.0.1 | none |
| `cffi` | 2.1.1 | none |
| `pycparser` | 3.12 | none |
| `typing_extensions` | 4.16.0 | none |

**Control, same source, same session.** The instrument discriminates:

```text
$ curl -s -X POST https://api.osv.dev/v1/query \
    -d '{"package":{"name":"urllib3","ecosystem":"PyPI"},"version":"1.26.0"}'
{"vulns":[{"id":"GHSA-2xpw-w6gg-jr37","summary":"urllib3 streaming API improperly
handles highly compressed data", …}]}
$ curl -s -X POST https://api.osv.dev/v1/query \
    -d '{"package":{"name":"pyyaml","ecosystem":"PyPI"},"version":"5.3"}'
{"vulns":[{"id":"GHSA-6757-jp84-gxfx","summary":"Improper Input Validation in
PyYAML", …}]}
```

Both controls return advisories, and an HTTP status probe on the same endpoint
answers `200`. A source that had failed, been rate-limited or been pointed at the
wrong ecosystem would have returned nothing for the control rows too.

## 2. GitHub Advisory Database — one query per distribution

Feed: `GET https://api.github.com/advisories?ecosystem=pip&affects=<name>@<version>`.
Consulted at **2026-12-05T23:41:28Z**. The `ecosystem` value for Python is
`pip`, not `pypi`: the feed answers `422` for `pypi`, which is why the wrong value
would have produced a silent "no advisories" reading rather than an error.

| Distribution | Version | `ghsa_id` rows returned |
| --- | --- | --- |
| all 13 pinned distributions above | as pinned | **0** |

**Control, same source, same session:** `affects=urllib3@1.26.0` → **12**
`ghsa_id` rows. The same query with a package version that carries no advisory
returns `0`, so the count is the measurement and not the instrument's shape.

## 3. CISA KEV — one catalog download, thirteen lookups

Feed: `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`.
Downloaded at **2026-12-05T23:41:37Z** (1,915,270 bytes, `catalogVersion`
`2026.12.04`), then searched for each distribution's product name.

| Distribution | KEV product/vendor hits | Reading |
| --- | --- | --- |
| `colorama`, `iniconfig`, `packaging`, `pluggy`, `Pygments`, `pytest`, `ruamel`, `oracledb`, `cffi`, `pycparser`, `typing_extensions` | 0 | absent from the catalog |
| `pip` | 4 | **not this product**: the four hits are `FatPipe`, `FatPipe WARP, IPVPN, and MPVPN Configuration Upload exploit`, `Dirty Pipe.` and a FatPipe description — the substring, not the package |
| `cryptography` | 1 | **not this product**: the hit is the phrase "Elliptic Curve Cryptography" inside the `Microsoft Windows CryptoAPI (Crypt32.dll)` entry |

The two non-zero rows are recorded rather than smoothed away: a substring match
is not a match on the package, and the entries name different products entirely.

## 4. What this record does not claim

- **No verdict, no exception.** It states what three sources answered on one UTC
  date for one pinned set. The ITSO's assessment of that evidence is `IT-11`'s
  closure and it is not written here.
- **No claim about a future advisory.** A clean consultation is a point
  measurement: an advisory published after 2026-12-05 is outside it. Regenerate
  the consultation whenever the lock moves, and re-run it before a release.
- **No claim about the `spec/` blob.** This record is a dependency artifact; it
  moves no specification text, so it neither voids nor restores a spec verdict.
- **No database, no ODT and no Oracle claim.** `oracledb` is consulted here as a
  distribution, never connected: no live database was contacted for this record.
