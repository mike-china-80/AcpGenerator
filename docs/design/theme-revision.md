# Theme revision and favicon (v2.7.1, `R-OG-34`)

The requirements this note answers are `R-OG-34` of `spec/orchestrator_gui.md`, whose
themes and picker are `R-OG-18` in the legacy authority.

Derived from: ### D.22 The console's themes and its run page (R-OG-18, R-OG-19)

This note records the measurement the revision starts with (`R-OG-34.2`), the
favicon, and the three candidate themes offered for the operator to adopt or not
(`R-OG-34.4`). The candidates are **offered, not adopted**: the picker still carries
the ten themes of `R-OG-18.1`.

## 1. Measured contrast, ten themes

Each value is the declared ratio computed from the hexadecimal tokens of the theme
block in `orchestration/web/assets/app.css` (WCAG 2.2 relative luminance). Text pairs
need 4.5:1, non-text boundaries 3:1 (`R-OG-4.5`, `R-OG-34.2`). The painted-pixel check
of the rendered page is `BLK-WEB-RENDER` (`RS-264`) and is not part of this table.

| Theme | `--ink` | `--paper` | `--rule` | `--accent` | ink on paper (text) | accent on paper (text) | rule on paper (non-text, also the gauge track) |
|---|---|---|---|---|---|---|---|
| light | `#1b1b1b` | `#ffffff` | `#6b6b6b` | `#0b4f8a` | 17.22 | 8.40 | 5.33 |
| dark | `#f2f2f2` | `#101010` | `#8a8a8a` | `#7cc4ff` | 17.00 | 10.15 | 5.51 |
| light-high-contrast | `#000000` | `#ffffff` | `#000000` | `#003a70` | 21.00 | 11.42 | 21.00 |
| dark-high-contrast | `#ffffff` | `#000000` | `#ffffff` | `#9fd0ff` | 21.00 | 12.94 | 21.00 |
| sand | `#33291a` | `#f5ecd7` | `#8a7a5c` | `#7a4b12` | 12.13 | 6.28 | 3.56 |
| slate | `#1d2733` | `#eceff3` | `#6f7b8a` | `#1f4e79` | 13.10 | 7.51 | 3.73 |
| forest | `#17281a` | `#eaf3e8` | `#5d7a5a` | `#1f5c2e` | 13.64 | 7.03 | 4.20 |
| ocean | `#0f2733` | `#e6f0f5` | `#56788a` | `#0b4f6c` | 13.36 | 7.72 | 4.08 |
| plum | `#2b1830` | `#f3eaf2` | `#7d5f80` | `#6a1b6d` | 14.00 | 8.97 | 4.68 |
| ember | `#2e1608` | `#f8ece4` | `#8d5a3c` | `#8a2b0b` | 14.67 | 7.45 | 4.95 |

The table is produced by `build/previews/themes/measure.py` (a local tool; the suite
asserts the same floors in `tests/test_web_themes.py`). Every pair of every theme reaches
its floor. The lowest margin is Sand's rule on paper at 3.56 against 3.0.

**Repair.** No pair fell under WCAG 2.2 AA, so no colour was repaired and none changed.
The revision is the consolidation: the tokens are defined once per theme block, with
`--focus`, `--meter-fill` and `--meter-track` added (`R-OG-34.3`).

**Gauge pairs.** The gauge's governing pairs are its track on paper (`--meter-track` on
`--paper`, the rule's value) and the label text on paper (`--ink` on `--paper`). The
fill on its track (`--meter-fill` on `--meter-track`) is not a required pair: it is
below 3:1 in seven of the ten themes (1.51 to 2.01), and the gauge's own label carries
the value in text, so the value never depends on that colour (`R-OG-36.2`).

## 2. Tokens

Seven tokens, each defined once per theme block. The values are literal `#rrggbb`
because the contrast check reads them literally.

| Token | Value |
|---|---|
| `--ink` | text colour |
| `--paper` | page background |
| `--rule` | header rule and the gauge track |
| `--accent` | links, the heading rule and the gauge fill |
| `--focus` | focus ring; the same value as `--accent` in every theme |
| `--meter-fill` | the filled part of a gauge; the same value as `--accent` |
| `--meter-track` | the unfilled part of a gauge; the same value as `--rule` |

The no-choice default (`prefers-color-scheme: dark`) repeats the dark block's values,
because the page must be readable before the script runs. A test asserts the two copies
are identical.

## 3. Favicon (`R-OG-34.5`)

The source is `orchestration/web/assets/favicon.svg`: a rounded square in the light
theme's accent (`#0b4f8a`) with two white bars. The accent square keeps its edge on a
dark tab bar, and the white bars carry the mark. The fallback files are generated from
the same design by `build/previews/themes/favicon.py`: `favicon.ico` (16 and 32 px) and
`apple-touch-icon.png` (180 px). Every page links them by one `rel="icon"` and the two
touch and fallback links; all three are served by `/favicon/<name>` with their types.

The 16 px render (`A` is the accent, `W` a white bar, `.` outside the rounded corner):

```
.AAAAAAAAAAAAAA.
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAWWWWWWWWAAAA
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAWWWWAAAAAAAA
AAAAWWWWAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAA
.AAAAAAAAAAAAAA.
```

The two bars stay separate at 16 px (each two pixels high), so the mark reads as a
gauge and not as a block.

## 4. Candidate themes (`R-OG-34.4`)

Three candidates for a `dev` run, one of them drawn from the project's own context.
Each has seven tokens and a one-line rationale. Their declared ratios, measured with the
same tool, pass the floors (`build/previews/themes/console.css`, `graphite.css` and
`rose.css`).

| Candidate | Origin | Ink | Paper | Rule | Accent | Ink on paper | Accent on paper | Rule on paper |
|---|---|---|---|---|---|---|---|---|
| `console` | project context: the orchestration console is a terminal-first surface, so its palette is a dark terminal with a green accent | `#cfe8d4` | `#0e1411` | `#6f8a76` | `#7fe0a0` | 14.33 | 11.60 | 4.95 |
| `graphite` | neutral, a light grey page with a blue-grey accent | `#1f2328` | `#f3f4f6` | `#7b828c` | `#3b4f8c` | 14.35 | 7.11 | 3.52 |
| `rose` | warm, a light rose page with a deep crimson accent | `#3d1424` | `#fdf3f5` | `#8e5f6e` | `#9c1d4f` | 14.59 | 7.15 | 4.81 |

One of the three is drawn from the project's context (`console`), as `R-OG-34.4`
requires one third in a `dev` run. Each has a specimen of the console's own layout at
320, 768, 1024, 1440 and 2560 CSS px, and a favicon in its own colours, under
`build/previews/themes/` (a local preview, not committed).

The candidates are not in the picker. To adopt one, the operator names it in the
decisions file; then it becomes the eleventh option, with every pair of section 1
measured for it.
