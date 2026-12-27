# W2-webgl2-scene — the 3D view is a real WebGL2 scene (R-OG-84)

Run 54c9b6d78d59, release v2.9.7, phase dev. Increment W2 of the approved plan
(`docs/plans/run-54c9b6d78d59-plan.md`). Owner: Developer. Depends on W1 and D1.
Tree the evidence below was measured on: HEAD `dc55005db3f634985d41638bec60d2ee08bed483`
(branch `task/v2.9.7`) **plus the uncommitted W2 changes listed below** — nothing was
committed or pushed by this task.

## User-visible changes

The 3D view on `/map` is now drawn in plain WebGL2 by the console's own `app.js`, with the
existing SVG view kept as the fallback when WebGL2 is unavailable (`R-OG-84.1`). No library,
no remote asset, no external address, CSP unchanged, works offline (`R-OG-84.2`). The 2D map
and the list stay authoritative; the 3D view reads the same server-rendered nodes and links
(`R-OG-84.3`).

The scene (`R-OG-84.4`):

- **Lighting**: diffuse + Blinn-Phong specular shading on every sphere and tube, from one
  light fixed in the world — turning the scene turns the light relative to the viewer, it
  does not turn with the scene.
- **Soft shadows** on the floor under every node (radial falloff, fading with depth).
- **Arcs as shaded tubes** with capped ends and an arrowhead mark where each arc meets its
  node, so start and end read clearly.
- **Depth fog** toward the theme's paper colour; **atmospheric colour by phase** (the accent
  hue walked per phase).
- **Axes gizmo** at the front-left floor corner, labelled `phase`, `role`, `model` in words.
- **Inertial rotation with damping**: a drag keeps turning after release and eases out;
  disabled under `prefers-reduced-motion`.
- **Double-click a node** to focus it: the camera flies to it, its description opens, and it
  takes the focus.
- **Camera presets**: new buttons `Front view`, `Top view`, `Side view` beside the existing
  `Reset the view`.
- **Labels that never overlap**, with leader lines from displaced labels to their nodes.
- **Highlight** of the hovered or focused node and its arcs (rim light + full label).
- **Used / omitted / failed** stay distinct: a ring marker for a used link, a faded tube for
  a declared-not-used link, a square marker for an undeclared link, and a red-tinted tube with
  a cross marker for a link whose delegation failed (`data-failed`, from the R-OG-77
  omission result).

Input (`R-OG-84.5`): one finger turns, two fingers pinch-zoom, wheel zooms when the graphic is
focused or Ctrl is held, arrows/`+`/`-`/`0`/Esc act, every control is a button of at least
44 px, and a vertical touch swipe still scrolls the page (`touch-action: pan-y` kept).

## How to try it

1. `python -m orchestration` (or any served console), open `/map`, choose a run, press
   **Show the 3D view** (or open `/map?run=<id>#3d`).
2. Drag to turn (release mid-swing to feel the inertia), wheel or pinch to zoom, double-click
   a sphere to fly to it, try `Front view` / `Top view` / `Side view` / `Reset the view`.
3. Hover or tab to a node: it and its arcs highlight and its full label shows.
4. With WebGL2 disabled in the browser, the same view falls back to the SVG painter unchanged.

## Files changed (all inside W2 ownership)

- `orchestration/web/server.py` — `map_3d` takes an optional `omissions` and marks a failed
  omission with `data-failed` on its `link3`; `map_3d_controls` renders the three preset
  buttons; `render_map_page` passes the overlay's omissions; `MAP3D_NOTE` documents the new
  interactions.
- `orchestration/web/assets/app.js` — the WebGL2 renderer inside the existing 3D closure
  (+951 lines): canvas creation, context guard, shaders, geometry, lighting/fog/shadows,
  tubes, billboards, gizmo, camera focus, inertia, presets, label layout with leader lines.
  The SVG closure, its pinned strings and its painter are unchanged; the GL path activates
  only inside `if (gl)` and only adds the `gl-live` class there.
- `orchestration/web/assets/app.css` — the canvas layer (`.flow-3d-gl`), the `gl-live`
  suppression rules (opacity, never `display:none`), `.leader3`, `.gizmo3`, narrow-layout
  canvas height. Every pinned rule kept.
- `tests/test_web_map3d_player.py` — new `WebGL2SceneTests` class (8 tests, red-first).
- `tests/test_static_scans.py` — read; no change needed (its AST scans cover Python modules
  only; the JS-side scans live in `test_web_map3d_player.py` and `test_web_hygiene.py`).

Throwaway verification scripts and screenshots live under the gitignored `build/`
(`build/w2_probe.py`, `build/w2_shoot.py`, `build/w2_clip.py`, `build/w2_fallback.py`,
`build/shots/w2/`); nothing under `orchestration/` or `tests/` was added for them.

## Verification evidence

### Red first

`~/.venvs/acpgen/bin/python -m unittest tests.test_web_map3d_player` on the pre-change tree
(HEAD `dc55005`): **Ran 21 tests — FAILED (failures=12, errors=1)**; all 13 red rows are the
new `WebGL2SceneTests`, the 8 pre-existing tests passed. One assertion was adjusted after
implementation, with its meaning unchanged: the gizmo test now matches the `gizmoLabel("phase"`
call prefix because the helper takes a second argument (the three axis words are still proved
present).

### Full suite, WSL (final tree, run twice clean, plus once on the carrier-fixed tree)

Command: `~/.venvs/acpgen/bin/python -m unittest discover -s tests`
Tree: HEAD `dc55005db3f634985d41638bec60d2ee08bed483` + the uncommitted W2 changes including
this note. Two clean runs on the tree **before** the carrier fixes below:
**Ran 2161 tests — FAILED (failures=6, skipped=7)** (399 s and 454 s), the 6 failures being
exactly the carrier rows. One clean run on the tree **after** the primary thread applied the
carrier fixes: **Ran 2161 tests in 459 s — OK (skipped=7), exit 0** (log
`build/w2_suite4_wsl_final.txt`, read back and verified). Earlier logs:
`build/w2_suite2_wsl.txt`, `build/w2_suite3_wsl_final.txt`. Every non-carrier test passes on
every run, including all hygiene, flowmap, visual, server, times (node execution of the whole
script) and the 8 new WebGL tests. (An earlier run was contaminated by editing files while it
ran — one spurious `inspect.getsource` failure; its log was deleted. Do not cite contaminated
runs.)

### Full suite, Windows

Command: `.venv/Scripts/python.exe -m unittest discover -s tests` (via WSL interop).
Two clean runs on the tree **before** the carrier fixes: **Ran 2163 tests — FAILED
(failures=6, skipped=11)** (385 s and 394 s), the same 6 carrier rows and nothing else (logs
`build/w2_suite_windows.txt`, `build/w2_suite2_windows_final.txt`). One clean run on the
carrier-fixed tree: **Ran 2163 tests in 422 s — OK (skipped=11), exit 0, zero failures**
(log `build/w2_suite3_windows_final.txt`, read back and verified).

### Owned module, final

`~/.venvs/acpgen/bin/python -m unittest tests.test_web_map3d_player -v`: **Ran 21 tests — OK**.

### Browser (R-OG-84.4/84.5/84.6)

Host: WSL, Chromium `/home/mike/.local/bin/chromium`, `--headless=new`. Measured with
`build/w2_probe.py`: this host returns **null** for `getContext("webgl2")` with
`tools/shoot.py`'s default flags and with no flags, and a working WebGL2 only with
`--enable-unsafe-swiftshader` (SwiftShader). `tools/shoot.py` was therefore not modified; the
captures used `build/w2_shoot.py` / `build/w2_clip.py`, which seed a run **with delegation
records** (used, undeclared `wizard`, and a failed `team_lead → ux_analyst` in plan) so the
markings show, and pass the flag. All images in `build/shots/w2/`.

Required captures, all read with `read_file`:

- `map-run-system-390.png`, `map-run-dark-390.png` — narrow page: controls wrap to two
  columns, the scene renders dense but legible (labels placed with leader lines, phase names
  along the front edge, role names left, gizmo labels at the corner). `scrollWidth ==
  innerWidth == 390`: no sideways scroll. (The topbar nav clipping at 390 px is pre-existing
  `flex-wrap: nowrap` behaviour, untouched by W2.)
- `map-run-system-1024.png`, `map-run-dark-1024.png` — full page: lede, "Recorded while this
  run ran: 5 delegations. 4 answered, 1 failed.", legends, all controls including
  `Front view` / `Top view` / `Side view`, playback, the WebGL stage, the note, the list.
- `map-run-system-1440.png`, `map-run-dark-1440.png` — wide page, same content, list as a
  table with its Why column; no sideways scroll.

Stage clips and zooms, all read: `stage-{system,dark}-{390,1024,1440}.png`,
`zoom-left-{system,dark}.png`, `zoom-right-dark.png`, `zoom-ball.png` (5x), `zoom-failed.png`,
`zoom-hover.png`, `input-after-drag.png`, `input-preset-top.png`, `input-after-dblclick.png`,
`fallback-no-webgl.png`. What they show:

- **Lighting**: every sphere carries a diffuse gradient and a specular highlight; in
  `zoom-right-dark.png` the highlights sit consistently upper-left on all balls and the tubes
  carry a specular streak — one world-fixed light. After the drag capture the highlights stay
  world-fixed while the scene has turned.
- **Soft shadows**: gray soft-edged blobs on the floor under each ball (`stage-system-1440`,
  `zoom-right-system.png`, `zoom-right-dark.png`), fading with distance; they read as soft
  rounded rectangles rather than perfect ellipses (a radial falloff over a floor quad).
- **Tubes**: shaded cylinders in the kind colours with a lighter top edge, capped, ending in
  an arrowhead that sits on the sphere surface (`zoom-right-dark.png`, `zoom-right-system.png`,
  `zoom-ball.png`).
- **Fog**: far arc ends blend into the paper colour (`stage-system-1024`, upper right).
- **Phase colour**: balls run blue → purple → pink across phases.
- **Gizmo**: three axis lines labelled `model`, `phase`, `role` at the front-left corner
  (`zoom-left-dark.png` shows all three words clearly); it rotates with the scene
  (`input-after-drag.png`).
- **Labels**: no two labels overlap in any capture; displaced labels carry thin leader lines
  to their nodes (`zoom-left-dark.png`, `stage-system-1440.png`).
- **Used / omitted / failed**: ring markers at used arc starts and square markers at
  undeclared ones are visible in the top cluster (`stage-dark-1024.png`, `zoom-left-dark.png`,
  `zoom-left-system.png`); `zoom-failed.png` shows the failed link as a red err-tinted tube
  with a cross marker at its start; unused links are visibly faded.
- **Left cluster, light** (`zoom-left-system.png`): blue/purple spheres with highlights and
  arrowheads at their surfaces, role names down the left edge, the gizmo's three words at the
  bottom-left corner, an olive `approves` tube with its arrowhead, a square undeclared marker
  near `analyst`; spheres are clean (an earlier build showed the end arrow painted over the
  ball — fixed by offsetting markers to the sphere surface).
- **Presets**: `input-preset-top.png` (full page after clicking `Top view`) shows the top-down
  layout — phases along the bottom, roles as rows.
- **Double-click**: `input-after-dblclick.png` shows the camera flown to `operator, approval`
  with the node detail open below the stage and the node highlighted.
- **Fallback**: `fallback-no-webgl.png` (browser without the SwiftShader flag, so WebGL2 is
  null) shows the SVG painter exactly as before — gradient spheres, drop lines, dashed arcs,
  ring/square marks; `gl-live` absent, canvas hidden, ball opacity 0.77 (the painter's own
  fog attribute).

Real input through the DevTools protocol (`build/shots/w2/report.json`, 1024 px light):

- drag: turned (hit circle 572.5,94.2 → 517.2,38.2; rail path changed) — and kept turning
  after release (inertia), visible in `input-after-drag.png`;
- wheel (stage focused): zoomed;
- `Top view` preset: camera moved to the top-down layout;
- one-finger touch: turned; two-finger touch: zoomed (CDP `Input.dispatchTouchEvent` with
  touch emulation enabled);
- double-click on a node: detail opened ("team_lead in review: team_lead assigns tester
  (declared in AGENTS.md …)") and the camera flew;
- keyboard `ArrowRight` with the stage focused: turned;
- hover over `primary|delivery`: its label expanded to the full "primary, delivery" form.

Reduced motion (`build/w2_fallback.py`, `prefers-reduced-motion: reduce` emulated): the GL
path stays active, and after a drag release the camera is still 0.6 s later (no inertia).

## Findings for the primary thread — CLOSED (fixes applied by the primary thread)

Both carrier breakages below were reported to the primary thread during this task and were
**applied by the primary thread at ~12:57 on 2026-12-27** (phase-dev rule 10, prudent
reversible option, recorded in the decisions file). W2 did not edit either file. Both were
verified green on the pre-change tree (stashed) and red only with the W2 changes before the
fixes.

1. **`tests/test_web_controls.py` census** — applied as recommended: `EXPECTED["/map"]`
   14 → 17 with a v2.9.7 (R-OG-84.4) comment, and `SCRIPT_TOGGLES` extended with
   `"view-front"`, `"view-top"`, `"view-side"`. This closes the three census rows
   (`test_every_page_serves_the_number_of_controls_it_declares`,
   `test_every_button_acts_or_is_disabled_with_its_reason`,
   `test_no_page_carries_an_unbound_control`).
2. **`docs/design/as-built/launch-surface.md`** — applied as recommended: the two stale line
   citations updated, `server.py:4455` → `4465` and `server.py:3941` → `3951`, closing
   `test_design_asbuilt.FigureClaimTests.
   test_every_line_an_as_built_page_cites_carries_what_it_quotes`.

**Reservation: closed.** Owner: primary thread. Evidence: WSL full suite green on the fixed
tree (`build/w2_suite4_wsl_final.txt`, Ran 2161, OK, skipped=7) and Windows full suite green
on the fixed tree (`build/w2_suite3_windows_final.txt`, Ran 2163, OK, skipped=11); the
pre-fix runs on both hosts showed only the six carrier rows and nothing else.

## Known limitations

- All browser evidence is SwiftShader (software GL) in headless Chromium on WSL: no hardware
  GPU, no Firefox/Safari, no physical phone. Touch was synthetic CDP touch events.
- Inertia damping is per frame (×0.94), so its feel varies with frame rate.
- An undeclared link whose only record failed is marked undeclared (square); its failed
  outcome rides in the description text. The failed cross/tint marks declared links whose
  delegation failed (the R-OG-77 omission case), via `data-failed`.
- Theme colours are re-read on `data-theme` mutation and `prefers-color-scheme` change; a
  theme switched while the 3D view is open repaints on the next frame.
- The hover rim light was verified through the shared `item.hover` flag and the label probe,
  not isolated in its own screenshot.
- `tools/shoot.py` default flags yield no WebGL2 on this host, so its own captures of `/map`
  show the SVG fallback; the WebGL captures came from `build/w2_shoot.py`.

## Not tested

- Hardware GPU rendering, non-Chromium browsers, real mobile devices, real screen readers
  (the SVG layer keeps the accessibility tree; no AT was driven).
- Playback scrubbing while the GL path is live was exercised only through the filter path
  (the same `applyMapFilter` → `drawScene` route), not by dragging the scrubber in the browser.
- Long-session context loss was simulated only by code inspection of the
  `webglcontextlost` handler, not by forcing a loss in the browser.
