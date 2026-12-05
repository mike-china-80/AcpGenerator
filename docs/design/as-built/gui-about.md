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

## 5. Where the shipped surface differs from the intent page

`../gui-about.md` records the surface as not shipped, `acpgen gui` as refusing
(`Error: gui is not implemented in this build`, its `M9`), `acpgen/gui.py` as
absent, and the identity labels as "written by `T5`". At `0794e92` the page
serves with the three labels above, and the module exists. `../review.md`
finding `FR-3` carries the disposition and names the page's owner.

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
