# Dependency-advisory consultation — the `v2.3.0` closure

Record of the dependency-advisory consultation required by plan section 8 (the
`itso` row) and closed as `IT-11`. It is a **record of measurement**, not a
security verdict: the ITSO owns that verdict, and nothing here may be cited as an
approval.

**This record is the one review finding `B-1` asked for.** The first version
consulted three of the six sources `agents/itso.md` section 1 makes mandatory
(OSV, GHSA, KEV) and headlined "zero advisories and zero KEV entries for all 13
pinned distributions"; NVD — one of the three it omitted — answers **1** for a
distribution in the lock, so that headline could not stand. The sections below
carry one row per mandatory source, each with its feed, its UTC stamp and a
control, and the zero-advisory headline is replaced by a per-source statement
plus the one real finding (`CVE-2018-20225`, section 1.3). The three sections of
the first version stay, re-dated where they were re-run, with their controls.

| Key | Value |
| --- | --- |
| Subject | the pinned closure of `requirements.lock` (8 distributions) and `requirements-db.lock` (5 distributions) |
| Performed | **2026-12-06**, UTC timestamp per source below, from the console host |
| Method | one query per distribution and exact version against each source, and a **control row** per source with a version or identifier that is known to carry advisories, so a source that answers nothing is distinguishable from a source that finds nothing |
| Feeds | the six of `agents/itso.md` §1: NVD/CVE (`services.nvd.nist.gov` and `nvd.nist.gov`), GitHub Advisory Database (`api.github.com/advisories`), OSV (`api.osv.dev`), CISA KEV (`cisa.gov`), vendor advisories (Oracle, python-oracledb, PSF, PyCA, Microsoft MSRC), EPSS (`api.first.org/data/v1/epss`) |
| Result | **one advisory in scope**: `CVE-2018-20225` on `pip` 26.2.1 (section 1.3). Per-source, at the pinned versions: NVD 1 (the CVE above, and **0** for the three other distributions that carry a CPE name), OSV 0, GHSA 0, KEV 0 entries, EPSS scored (`0.017800`), vendor channels silent for the pinned versions with one scope boundary and one gap (section 5) |
| Owner | `itso` (the verdict); `developer` (the measurement and this record) |

The lock itself is [requirements.lock](../requirements.lock) and
[requirements-db.lock](../requirements-db.lock); the procedure that regenerates
them, and every decision behind them, is in
[tasks/dependency-lock.md](tasks/dependency-lock.md).

## 0. The per-source statement

| Source | Feed | Consulted (UTC) | Answer for the 13 pinned distributions | Control, same source, same session |
| --- | --- | --- | --- | --- |
| NVD / CVE | `services.nvd.nist.gov/rest/json/cpes/2.0`, `…/cves/2.0` | `2026-12-06T01:15:12Z` – `01:17:30Z` (per query, section 1) | **1** advisory (`CVE-2018-20225`, `pip` 26.2.1); 4 of 13 name a CPE at all, and the other three of those answer 0 at their pinned version | `pypa:pip` 19.0 → **6** CVEs; the five version-scoped ones do not match 26.2.1 |
| OSV | `POST api.osv.dev/v1/query` | `2026-12-05T23:34:15Z`, re-run 2026-12-06 (UTC) | **0** | `urllib3` 1.26.0 → `GHSA-2xpw-w6gg-jr37` |
| GitHub Advisory Database | `GET api.github.com/advisories?ecosystem=pip&affects=<name>@<version>` | `2026-12-05T23:41:28Z`, re-run 2026-12-06 (UTC) | **0** rows | `affects=urllib3@1.26.0` → **12** rows |
| CISA KEV | `cisa.gov/…/known_exploited_vulnerabilities.json`, `catalogVersion 2026.12.04` | `2026-12-05T23:41:37Z`, re-checked 2026-12-06 (UTC) | **0** entries; the three identifiers this record carries are all absent | a full-text search for `pip` matches **4** entries, none of them PyPI `pip` |
| Vendor advisories | Oracle security alerts, python-oracledb release notes, PSF, PyCA, MSRC | `2026-12-06T01:17:51Z` and `01:17:52Z`, then 2026-12-06 (UTC) | silent for the pinned versions, with one currency observation, one scope boundary and one gap (section 5) | each channel opened and read (section 5); no vendor page names a CVE for a pinned version |
| EPSS | `GET api.first.org/data/v1/epss?cve=<id>` | 2026-12-06 (UTC), scores dated **2026-12-04** | scored for the one advisory and for the one keyword hit, not "unscored" | the two identifiers answer **different** scores (`0.017800` vs `0.001540`), so the feed is read per identifier |

A source that had failed, been rate-limited or been pointed at the wrong
ecosystem answers nothing for its control row too; that is what every control
column above is for. The second-level stamps of the OSV, GHSA, KEV, CPE-discovery
and EPSS re-runs were not retained for this revision — those rows carry the date
`2026-12-06` and no clock time, which is stated here rather than smoothed over
(section 7).

## 1. NVD / CVE — CPE discovery, then one exact-version query per CPE name

### 1.1 Discovery: which distribution has a CPE name at all

Feed: `GET https://services.nvd.nist.gov/rest/json/cpes/2.0` with
`cpeMatchString=cpe:2.3:a:*:<product>:*`. Consulted 2026-12-06 (UTC). A CPE
name is what makes a version-scoped CVE query possible, so the discovery comes
first and its answer is a fact about coverage, not a clean bill.

| Distribution | CPE names found | Vendor/product | Reading |
| --- | --- | --- | --- |
| `pip` | **240** | `pypa:pip`, `pip-installer:pip` | two vendors carry the product; both spellings were queried |
| `Pygments` | **10** | `pygments:pygments` | one vendor |
| `ruamel.yaml` | **211** | `ruamel.yaml_project:ruamel.yaml` | one vendor, 211 versioned names |
| `cryptography` | **353** | `cryptography.io:cryptography` | one vendor |
| `colorama`, `iniconfig`, `packaging`, `pluggy`, `pytest`, `oracledb`, `cffi`, `pycparser`, `typing_extensions` | **0** | — | **no CPE name exists**, so NVD's version-scoped channel cannot see them at all; the keyword channel of section 1.5 is their only NVD channel |

**Control, same instrument:** the same query answers **0** for nine of the
thirteen and **240** for `pip`, so the discovery discriminates a product the
dictionary carries from one it does not, instead of returning a page of
near-matches for every name.

### 1.2 The exact-version queries

Feed: `GET https://services.nvd.nist.gov/rest/json/cves/2.0?cpeName=<cpe>`, one
query per distribution that has a CPE name, at the pinned version.

| Query | Consulted (UTC) | `totalResults` |
| --- | --- | --- |
| `cpe:2.3:a:pypa:pip:26.2.1` | `2026-12-06T01:15:12Z` | **1** (section 1.3) |
| `cpe:2.3:a:pip-installer:pip:26.2.1` | `2026-12-06T01:15:20Z` | **0** |
| `cpe:2.3:a:pygments:pygments:2.21.0` | `2026-12-06T01:15:28Z` | **0** |
| `cpe:2.3:a:ruamel.yaml_project:ruamel.yaml:0.19.1` | `2026-12-06T01:15:36Z` | **0** |
| `cpe:2.3:a:cryptography.io:cryptography:51.0.1` | `2026-12-06T01:15:43Z` | **0** |

`pip` is present under two vendors and only one of them answers; both rows are
recorded rather than the matching one alone.

### 1.3 The one finding: `CVE-2018-20225` on `pip` 26.2.1

Stated in the ITSO's terms, and **not assessed here**: the verdict is the ITSO's
and it is owed at this blob (review finding `B-3`).

| Field | Value |
| --- | --- |
| Identifier | `CVE-2018-20225` |
| `vulnStatus` | `Modified`, and **tagged `disputed` by `cve@mitre.org`** |
| CVSS v3.1 | **7.8 HIGH**, `AV:L/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H`, scored by `nvd@nist.gov` |
| CVSS v2 | 6.8 |
| Published / last modified | `2020-05-08` / `2026-06-17` |
| Configuration | `cpe:2.3:a:pypa:pip:*` — **every** pip version, with **no** fix version |
| References | including the pip release notes at `pip.pypa.io`, tagged `Vendor Advisory` |
| EPSS | `0.017800`, percentile `0.790130` (section 6) |
| CISA KEV | absent from the catalog (section 4) |

What the record says, quoted in substance: `pip install` selects the **highest
version number** of a package even when the user meant a private index, so an
attacker who publishes a higher version on the public index can win the
resolution. It **applies only when `--extra-index-url` is in play**; with a
single index there is nothing to substitute. Exploitation additionally requires
the requested name to be **absent from the public index** — otherwise the real
project's version is the one compared. The record notes that the behaviour was
reported as **intended functionality**, which is why it carries `disputed`.

**The mitigation this repository already holds is the hash gate, not the pin.**
Both locks are installed with `pip install --require-hashes -r <lock>`, and one
substituted wheel changes the digest, so the install fails on the hash rather
than on the version. The pin **cannot** remove this finding: no fix version
exists to pin to, and every pip version carries the same configuration. Whether
that mitigation is sufficient is the ITSO's call; it is not decided in this
record.

### 1.4 The version control: the instrument discriminates by version

`cpe:2.3:a:pypa:pip:19.0` → **6** CVEs, consulted `2026-12-06T01:17:30Z`:
`CVE-2018-20225`, `CVE-2019-20916`, `CVE-2021-3572`, `CVE-2023-5752`,
`CVE-2026-8643`, `CVE-2026-13346`. Five of the six are version-scoped and **none
of them matches 26.2.1**, so the `1` of section 1.2 is a version-specific
answer and not the whole pip history counted back.

### 1.5 The keyword channel for the nine CPE-less names

Feed: `GET …/cves/2.0?keywordSearch=<name>`, consulted 2026-12-06 (UTC). No CPE
name exists for these nine, so this is the only NVD channel that can see them —
and it is a substring search over every product in the dictionary, so every hit
has to be read rather than counted.

| Distribution | Hits | Reading |
| --- | --- | --- |
| `colorama`, `iniconfig`, `oracledb`, `pycparser`, `typing_extensions` | **0** | nothing in NVD carries the name |
| `packaging` | **80** | every hit names another product (`SCO UnixWare`, `Actual Budget`, `NetBox`, `openssl_encrypt`, Google ADK, `rssn`, `clamav`); none is PyPA `packaging` |
| `pluggy` | **2** | other products |
| `pytest` | **8** | seven other products, and one row that needs its own record (below) |
| `cffi` | **2** | other products |

**One hit needs its own row.** `CVE-2025-71176` — "pytest through 9.0.2 on UNIX
relies on /tmp/pytest-of-{user}" — is the only keyword hit that names the
package rather than a product whose name contains it. The pinned `pytest` is
**9.2.0**, above the last affected version `9.0.2`: **no action, and no
finding**. Two facts are recorded with it because they scope the reading: NVD
carries **no CPE name for pytest**, so only the keyword channel finds this at
all, and a keyword channel is a substring search that returns other products 7
times out of 8 for this name.

## 2. OSV — one query per distribution

Feed: `POST https://api.osv.dev/v1/query` with
`{"package":{"name":"<name>","ecosystem":"PyPI"},"version":"<version>"}`.
Consulted at **2026-12-05T23:34:15Z** and re-run on **2026-12-06** (UTC) for the
`pip` row below.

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

**Re-run, 2026-12-06 (UTC):** `pip` 26.2.1 → `{}`, unchanged. OSV's answer for
`CVE-2018-20225` is therefore nothing, which is a difference between two sources
and not a contradiction: OSV's advisory corpus does not carry that CVE for the
PyPI package, and section 1.3 records what NVD does carry.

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

## 3. GitHub Advisory Database — one query per distribution

Feed: `GET https://api.github.com/advisories?ecosystem=pip&affects=<name>@<version>`.
Consulted at **2026-12-05T23:41:28Z** and re-run on **2026-12-06** (UTC). The
`ecosystem` value for Python is `pip`, not `pypi`: the feed answers `422` for
`pypi`, which is why the wrong value would have produced a silent "no advisories"
reading rather than an error.

| Distribution | Version | `ghsa_id` rows returned |
| --- | --- | --- |
| all 13 pinned distributions above | as pinned | **0** |

**Re-run, 2026-12-06 (UTC):** `ecosystem=pip&affects=pip@26.2.1` → HTTP `200`,
**0** rows.

**Control, same source, same session:** `affects=urllib3@1.26.0` → **12**
`ghsa_id` rows. The same query with a package version that carries no advisory
returns `0`, so the count is the measurement and not the instrument's shape.

## 4. CISA KEV — one catalog download, thirteen lookups

Feed: `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`.
Downloaded at **2026-12-05T23:41:37Z** (1,915,270 bytes, `catalogVersion`
`2026.12.04`, 1814 entries, released `2026-12-04T18:49Z`), then searched for
each distribution's product name; re-checked on 2026-12-06 (UTC) by identifier.

| Distribution | KEV product/vendor hits | Reading |
| --- | --- | --- |
| `colorama`, `iniconfig`, `packaging`, `pluggy`, `Pygments`, `pytest`, `ruamel`, `oracledb`, `cffi`, `pycparser`, `typing_extensions` | 0 | absent from the catalog |
| `pip` | 4 | **not this product**: the four hits are `FatPipe`, `FatPipe WARP, IPVPN, and MPVPN Configuration Upload exploit`, `Dirty Pipe.` and a FatPipe description — the substring, not the package |
| `cryptography` | 1 | **not this product**: the hit is the phrase "Elliptic Curve Cryptography" inside the `Microsoft Windows CryptoAPI (Crypt32.dll)` entry |

**By identifier, 2026-12-06 (UTC):** the three identifiers this record carries —
`CVE-2018-20225` (section 1.3), `CVE-2025-71176` (section 1.5) and
`CVE-2021-3572` (from the control of section 1.4) — are **all absent** from the
catalog. A KEV entry in scope would be an immediate blocking finding under
`agents/itso.md` §3; there is none.

The two non-zero rows are recorded rather than smoothed away: a substring match
is not a match on the package, and the entries name different products entirely.

## 5. Vendor security advisories — five channels opened, one gap

Feed per channel, each with the UTC stamp of the consultation:

| Vendor channel | URL | Consulted (UTC) | Reading |
| --- | --- | --- | --- |
| Oracle security alerts | `oracle.com/security-alerts/` | `2026-12-06T01:17:51Z`, HTTP `200` | no `oracledb` entry and no "Oracle Database Python" string on the page. The driver ships under the Oracle vendor umbrella, so this is the channel that would carry it |
| python-oracledb release notes | `python-oracledb.readthedocs.io` release notes | `2026-12-06T01:17:52Z`, HTTP `200` | the page's newest recorded entry is "oracledb 4.0.2 (July 2026)" — the pinned version — with **zero** CVE identifiers on it, and newer releases (26.0.0 / 26.0.1, September 2026) listed. **Currency observation, no verdict:** the pinned driver is not the newest release line, and this record draws no conclusion from that |
| Python PSF | `python.org/news/security/` (follows to `/blogs/`) | 2026-12-06 (UTC), HTTP `200` | the latest 3.14 releases named are **3.14.9** and **3.14.10**, and **no PSF advisory names 3.14.7**. Recorded as an observation about the **host**, not a finding about either lock: the acceptance interpreter `3.14.7` is three patch releases behind `3.14.10`, and **CPython is in neither lock** |
| PyCA cryptography | GitHub Advisory Database (the channel of section 3) and `cryptography.io/en/latest/security/` | 2026-12-06 (UTC) | PyCA publishes through GHSA, which is already consulted and answers **0** rows for `51.0.1`; the project's own security page carries **no CVE table**, so there is no second channel to read |
| Microsoft MSRC | `api.msrc.microsoft.com/cvrf/v3.0/updates` | 2026-12-06 (UTC), HTTP `200` | the endpoint answers, and **no Microsoft product appears in either lock**: the host operating system is outside the dependency tree. This is a **scope boundary, not a clean source** — MSRC was consulted because `agents/itso.md` §1 lists it, and it has nothing to say about a PyPI closure |

**The gap, stated as a gap.** Ten of the thirteen pinned distributions —
`colorama`, `iniconfig`, `packaging`, `pluggy`, `Pygments`, `pytest`,
`ruamel.yaml`, `cffi`, `pycparser`, `typing_extensions` — publish **no vendor
advisory channel** that this consultation could reach. For those ten, GHSA, OSV
and NVD are the only advisory channels that exist, and NVD's version-scoped
channel reaches only two of them (`Pygments` and `ruamel.yaml`, the two that
carry a CPE name): the other eight have no CPE name either, so the keyword
channel of section 1.5 carries the whole NVD side for them. A missing channel is
**missing evidence**, not a clean result, and `agents/itso.md` §2 makes that an
explicit finding for the reviewer to weigh. `oracledb`, the ninth of the
CPE-less set, is the one distribution that has a vendor page without a CPE name,
which is why its row is in section 5 row 2 rather than in this list.

## 6. EPSS — exploit prediction for the two identifiers in scope

Feed: `GET https://api.first.org/data/v1/epss?cve=<id>`. Consulted 2026-12-06
(UTC); the feed dates the scores it served **2026-12-04**.

| Identifier | EPSS | Percentile |
| --- | --- | --- |
| `CVE-2018-20225` | `0.017800` | `0.790130` |
| `CVE-2025-71176` | `0.001540` | `0.046730` |

**Control, same instrument:** the two identifiers answer **different** scores, so
the endpoint is read per identifier and a fixed page would have shown it. Scores
prioritise; they do not decide, and neither row is a verdict.

## 7. What sections 0-7 do not claim

- **No verdict, no exception.** It states what six sources answered on one UTC
  date for one pinned set. The ITSO's assessment of that evidence is `IT-11`'s
  closure and it is not written here; the security verdict at
  `authority@8fc1bd41` is owed (review finding `B-3`), and nothing in this
  document may read as an approval.
- **One advisory, not a clean bill.** `CVE-2018-20225` is open in scope by the
  ITSO's rules until the ITSO disposes of it; this record states it, quotes its
  disputed status and names the hash gate that mitigates it, and decides nothing.
- **No claim about a future advisory.** A consultation is a point measurement: an
  advisory published after 2026-12-06 is outside it. Regenerate the consultation
  whenever the lock moves, and re-run it before a release.
- **Day-granularity on five rows.** The OSV, GHSA, KEV, CPE-discovery and EPSS
  re-runs of this revision carry the date `2026-12-06` and no clock time, because
  their second-level stamp was not retained. The first consultation's stamps
  (`2026-12-05T23:34:15Z`, `2026-12-05T23:41:28Z`, `2026-12-05T23:41:37Z`) stay
  beside them.
- **No claim about the `spec/` blob.** This record is a dependency artifact; it
  moves no specification text, so it neither voids nor restores a spec verdict.
- **No database, no ODT and no Oracle claim.** `oracledb` is consulted here as a
  distribution, never connected: no live database was contacted for this record,
  and the Oracle security-alert page is a published page, not a support channel.
- **No CPE-based coverage for nine of thirteen.** Five distributions have no CPE
  name at all and the other four cover only part of their name space; the keyword
  channel is a substring search, so "0 hits" there means the name is absent from
  NVD, not that the distribution was audited.

## 8. The 2026-12-07 re-consultation, and the fifth advisory

The record above was measured on 2026-12-06 for the pinned closure. The `v2.3.0`
release cut's second pass re-ran the same six sources at the authority blob the
tree now carries, and this section records what moved. It is a record of
measurement, like the rest of the page, and not a verdict.

- **New advisory in scope.** `CVE-2026-145817` on `setuptools` **through
  `84.2.1`**: an exclusion-pattern bypass in `build_py.exclude_data_files` and
  `discovery._Filter` caused by byte-exact `fnmatch` without Unicode
  normalization, so an author-excluded data file or package can be silently
  included in a published wheel or sdist. CVSS 4.0 `5.7` / CVSS 3.1 `4.7`, both
  Medium, `CWE-176`, published `2026-12-06T19:16:58Z`. **No fixed version is
  published**: PyPI's latest release and the newest upstream tag are both
  `84.2.1`. The installed `setuptools` is `84.2.1`, so it is inside the range.
- **EPSS has no score for it.** The feed answered 7 of 8 requested identifiers
  at feed date `2026-12-06`; the absence is a real absence, proven by two
  positive controls on the same instrument (`0.999990`, `0.996380`).
- **The two unreachable sources stayed unreachable.** The CISA KEV catalog was
  refused at three official URLs and the PSF security pages at three
  `python.org` paths, at a second pass, after the first had already failed on
  both. No KEV membership and no PSF advisory position is claimed for any
  package, and no source is called clean.
- **The disposition is in the cut note, not here.** `docs/tasks/acpgen-v2.3.0-release-cut.md`
  section 7.5 carries the non-exploitability measurement (no exclusion
  declaration anywhere in the tree, `0` non-ASCII tracked paths, no publish
  path), the verdict token it supports and the reason the token is `WITHHELD`
  rather than a grant. **What sections 0-8 do not claim**, together: no verdict, no
  exception, no closure and no clean bill for any distribution; a consultation is a
  point measurement, so an advisory published after `2026-12-07` is outside it; and
  the six sources are recorded per pass, with the two that answered nothing recorded
  as unreached rather than as clean.
