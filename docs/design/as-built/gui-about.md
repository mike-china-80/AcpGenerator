# As built - the GUI `/about` page

as-built: gui-about

**As built at `0794e92`.** The About page of the loopback front end carries the
application name, the version and the constructor line, and nothing else. The
intent page is `../gui-about.md` (`T10a`); the served bytes are quoted from
`docs/design/demo/expected/16-gui-about.html`.

Derived from: ### 20.1 Version authority (V1-V6)

## 1. What the page carries

| Item | As built | Source |
| --- | --- | --- |
| application name | `AcpGenerator` | `acpgen/gui.py`, `APP_NAME` |
| version | `2.3.0`, the **imported** `acpgen.__version__`, never a second copy of it | `acpgen/gui.py`, `identity()`; V3 |
| constructor line | `Constructor: FPS Mobility and Transports - DBBI`, byte-identical to the specification | `acpgen/gui.py`, `CONSTRUCTOR_LINE`; V12 |
| structure | one `<title>` equal to the one `<h1>`, one `<nav aria-label="Main">` with exactly one link back to `/`, one `<main>`, no script, no form, no image, no external URL | V12 |
| identity source | the three values come from the one declared source `identity()`, so a page cannot drift from `acpgen --version` | V3 |

## 2. The served document, captured

```text
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>About AcpGenerator</title>
</head>
<body>
<h1>About AcpGenerator</h1>
<nav aria-label="Main">
<a href="/">Front page</a>
</nav>
<main>
<h2>Application</h2>
<p>Name: AcpGenerator</p>
<p>Version: 2.3.0</p>
<p>Constructor: FPS Mobility and Transports - DBBI</p>
</main>
</body>
</html>
```

The body is 353 bytes. The version shown is the release literal of
`acpgen/__init__.py`, which `python -m acpgen --version` prints as
`acpgen 2.3.0`: the About page and the `--version` line therefore cannot
disagree, because both read one literal and neither holds a copy.

## 3. States observed

| State | Observed | How |
| --- | --- | --- |
| served | `200`, the document above, 353 bytes | live loopback probe on a system-assigned port |
| `HEAD` | the same headers, no body | the same probe, `HEAD` |
| foreign `Host` | `403`, the generic body, the request never routed | the gate order of V8 |
| wrong method | `405`, `Allow: GET, HEAD`, body `405` | the same probe, `POST` |
| unknown path | `404`, body `404` | the same probe |
| token absent or wrong | `403`, the generic body, no page and no hint | the same probe, no token |
| after stop | `fileno()` is `-1`, a fresh connect is refused | the same probe, after `shutdown()` |

## 4. What is not observable, and is not claimed

The page is a plain server-rendered document with one link and no script, so
there is no focus trap, no dynamic update and no live region to inspect. The
target size of the link, its focus ring, its contrast, the 200 percent text
behaviour, the 320 px reflow behaviour, screen-reader traversal and browser-side
rebinding are all denied by `BLK-WEB-RENDER`; the honest structural proxies are
the four of `../as-built/gui-root.md` §5 and the committed `ReflowProxyTests`.

## 5. The intent page after the `a1ac68c` correction

`../gui-about.md` was corrected at `a1ac68c` and now opens
"Design intent, shipped in `T5` (`8f7dca8`)". Measured in the current tree, the
three statements this record first called stale are gone rather than restated:

| The first intent page said | The intent page says now | What this record captures |
| --- | --- | --- |
| the surface is not shipped, and every served state is unreachable | all five rows of its states table read that `T5` shipped them, and it says each one is asserted in-process by `tests/test_acpgen_gui.py` | the seven states of §3, observed by the loopback probe of `../review.md` §4 |
| `acpgen gui` refuses, measured as `M9` | `M9` is the bounded serving run of the sibling page: the `Serving` line, the stop hint, stderr empty | the served page of §2 |
| `acpgen/gui.py` does not exist, and the identity labels are "written by `T5`" | the module exists, and the three labels "ship with `T5`" while the values around them stay fixed by the norm | the identity block of §2: `Name:`, `Version: 2.3.0` and the constructor line |

The one string whose bytes the authority itself fixes is unchanged on both
pages: the constructor line. The norm home is the same on both: section 20.1 and
V3/V12 of section 20.2. `../review.md` `FR-3` records the finding and its closure
at `a1ac68c`.

## 6. What is a check and what is a judgement

- Checked by machine: the demo's recursive diff over the served bytes, the
  marker set, the single `Derived from:` locator, the byte-identity of every
  fence line with a declared source, and - in the committed suite - the presence
  of the name, the imported version and the constructor line in the served body,
  the title equality of V12, and the constructor line's byte-identity with the
  authority.
- A review judgement, not an assertion: whether the identity block is laid out
  so a reader finds the version, and the tone of the labels. No test asserts
  either.
- Not claimed: that a browser renders it as the reviewer sees it.
