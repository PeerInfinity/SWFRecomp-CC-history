
## 34. Session 33 (2026-12-24 → 26) — dual-axis fan-out #25, CLOUD-FIRST, FLASH OVER RUFFLE, pictures and speed: trace passes 5,237 → @@TP@@ (rows 5,397 → @@TR@@; not passing 160 → @@TN@@), pixels 711 → @@PP@@ pass (71 → @@PF@@ failing), flash_fixes 188 → @@FF@@

Commits `22ac52ed8..ecd4d7731` on master. Seven waves of cloud slots, all Opus. The N ladder stayed PARKED and the N procgen arc CANCELLED.
Every report, patch, capture and per-run row list is under `SWFRecomp-CC-history:SWFRecompDocs/plans/session33-fanout-reports/`; the expected and measured moves per landing are in its `LEDGER.md`.
Six coordinators ran it in turn.

| run | code | trace pass / rm / failing | pixels pass / fail |
|---|---|---|---|
| `51735087421`, NG `51735102746` baseline | `d69e2afb5` | 5,237 / 86 / 74 | 711 / 71 |
| `51757031786` to `51799063774` interims 1 to 6 | `e30d52b7d` to `97eb01fd0` | 5,273 / 85 / 76 at #6 | see the ledger |
| `51812075615`, NG `51812078560` interim 7 | `fb8712707` | 5,304 / 85 / 80 | 758 / 55 |
| `51822222287`, NG `51822225276` interim 8 | `3974aed13` | 5,318 / 81 / 79 | 786 / 44 |
| `51829416395`, NG `51829419096` interim 9 | `8db0a63b1` | 5,341 / 81 / 75 | 815 / 44 |
| `51842389556`, NG `51842392029` interim 10 | `7273812f6` | 5,356 / 82 / 78 | 832 / 41 |
| `51851584261`, NG `51851593952` interim 11 | `0d31a7b94` | 5,377 / 81 / 77 | 844 / 41 |
| `51858307825`, NG `51858310602` interim 12 | `e9ecbed1f` | 5,391 / 81 / 76 | 854 / 41 |
| `51867332619`, NG `51867335084` interim 13 | `a9af2899b` | 5,413 / 81 / 75 | 865 / 41 |
| `51879825415`, NG `51879827536` **FINAL** | `ecd4d7731` | **@@FT@@** | **@@FP@@** |

### 34.0 Closeout facts

@@FACTS@@

### 34.1 Ledger

One line per group of landings; the history repo's ledger has a row for each of them.

| commits | what changed |
|---|---|
| `60b0a690e`, `ce8346f2b`, `71ee370c3`, `0dfb5f230`, `40b8be441` | HIGH: shapes of loaded movies, morphs and their bitmap lines are scanned as the parent's shapes are |
| `3a8fbcfd0`, `e89027e44`, `abcd77ed4`, `127386131` | thick curves, round joins and caps, turned strokes, strokes in a scaled window, field borders |
| `a921213d9`, `851fc30fc`, `6cd9c8de8`, `8db0a63b1` | mask edges by their 16 sub-pixels, a pixel summed once for the scene, cff text with its contrast curves |
| `53fc8a94a`, `86167da26`, `5a43aa968`, `113df143b`, `fb8712707` | linear, radial and focal gradients walked as Flash walks them; a matrix for every gradient |
| `b016b71bd`, `7bd84834b`, `3bb72c77c`, `fb8712707` | translucent paint, blends and translucent bitmaps in Flash's whole levels |
| `a02a2584e`, `cfe44c85a`, `3646b3cf2`, `39b361707`, `2e1562aea`, `3592fb1c4` | text at HIGH on Flash's grid, text into a `BitmapData`, "advanced" text with its alignment zones, text as a mask |
| `62f86f0c2`, `c373b97fa` | device text with FreeType where a test asks for it; DefineFont4 |
| `62c45e3ef`, `046472452` | Stage3D on the GPU: AGAL to WGSL, mip levels, disposal |
| `3f66c6930`, `2d8a37495` | edges by the SWF version of the ROOT movie: fixed point up to 12, float from 13 |
| `2ed752dc9`, `d10ed48d9`, `3d0c42eaa`, `e6654c691` | `scrollRect` on the root and in `draw`, cached clips as bitmaps of their own, background, blend mode, mask and filters of clips made by scripts |
| `b45faa5e3`, `7fc871139`, `905936003`, `d9da8209b`, `6167daff9`, `d9f4da8b2`, `43ac468ba`, `874af0674` | AVM1 gotos, target paths and the timeline of loaded movies |
| `234836988`, `b21b3133c`, `bed2a2e4e`, `3f9465ffd` | AVM1 loads, mouse events and hit tests in Flash's order; text fields bound to variables |
| `5c11161ae`, `3b98f0ce9` | E4X names, namespaces and enumeration |
| `acd6e697e`, `4568598b5`, `df075de6c`, `d0f9ae27c`, `e56e29afd` | the frame loop, clip tables and property deletion linear in the clip count; display lists freed |
| `241729ad5`, `dc42ae19b`, `d0c6c6be5`, `b0b826f6c` | GPU uploads of changed blocks only, cheaper AVM2 operations, the HIGH scan in the fragment shader, in bands |
| `d457425b5`, `95c0fdc5b` | browser builds hold both ways of drawing edges, "Fast / Accurate" on the page, accurate by default (⚖ the maintainer 2026-12-25); the vertex buffer grows |
| `20a9d325c`, `2596f6627` | goldens and test settings from FP32 captures, some by the maintainer's rulings |

### 34.2 Standing verdicts that fell

- **"Real-time builds cannot have Flash's edges"** (s32: 14 to 26 ms per frame). With the scan in the fragment shader (300 moving shapes: 9.3 to 2.2 ms of CPU, the slot's measurement), N, Snake and Doodle Jump lose no frames on a real GPU, and accurate is the browser's default.
- **"Text at HIGH on the 4 x 4 grid moves rows away from Flash, cause unknown"**: glyphs, their pens and the text origin round to a quarter pixel, and paint is cut to a whole level over the stage colour. Plain text over the stage colour is exact (`a02a2584e`).
- **"The edge rule is one rule"**: it depends on the version of the root movie. A golden taken through a wrapper movie has the wrapper's version (`ruffle-tests/wrapper_goldens.txt`).
- **`from_shumway/acid/acid-text-4`** needs "advanced" text with alignment zones: 34,959 to 1,605 wrong channels.

### 34.3 Method notes (deltas vs s32)

- **Ask Flash at every version, not at two.** A slot put the change of edges at version 12 from two probes; one movie recorded as root at versions 5 to 15 showed 13.
- **"Pass" is not "exact".** A picture test passes inside its budget. Read the count before calling a build exact; a coordinator sent a slot after 120 px that the graded build had too.
- **Capture the slot's open questions before the landing goes public.** `b21b3133c` left some fields empty; the capture that showed it came minutes after the landing was prepared, and the fault was on the Pages site for half an hour.
- **The harness draws a frame again for its picture.** Whatever happens only the first time (a buffer that grows) is not in the graded picture; force it on every frame (`-DDYN_VTX_REGROW`).
- **A browser arm needs a browser.** `swf.c`'s live input path compiles in no graded build. `replay_probe.py` (history repo, `coord-scripts/`) plays a test's `input.json` in Chrome with real mouse events and compares the trace with `output.txt`: it found a button's methods running twice, live on the public page.
- **Launch cloud slots one after another:** three at once raced on `git fetch`.
- **A quiet window for real-GPU timing** is agreed with the box's scheduler: ask, wait for START, send END.

### 34.4 Left on the board (session 34)

**Trace**
- The rows of register §1a; `avm2_gradient_focal_steps` (1 of 81,920 pixels, ours).
- `SetVariable` with the name `this.v` or `:v` sets nothing in Flash; in SWF 6 a clip called `number` or `object` is hidden by the global class (`w7-field-variables-report.md`).
- Mouse, not captured: two overlapping buttons that both have methods; `enabled = false` on a clip with clip events or `trackAsMenu`.

**Pixels**
- "Advanced" text: near ties in "pixel" fields (one picture per glyph pair at 1/20 px pen steps would settle it); the ramp of `duplicate_font` (try the font renamed); fonts with the same outlines share zones in Flash.
- Curve steps of circles: 20 px per circle one sub-pixel too wide (`avm1_mask_edges_high`); 768 roundings tried.
- `hqs_cxform_alpha`; a nested clip with a blend mode loses its crop; blur alone; root pictures for the 11 rows of `wrapper_goldens.txt`.
- An object at x.45 px at LOW rounds up in a direct capture and down through `draw`.
- Fields without "use outlines" when `embedFonts` is false: Flash uses the machine's font (NO-GO, priced; reopen when a graded picture has one).

**Browser**
- "Accurate" leaves out `HIGH_SCENE` and `EXACT_BLEND`: 69 of 437 pictures have more pixels off than the graded build.
- A button's actions run when the frame is drawn, not at the mouse event as in graded builds (`tagShowFrame`, `swf.c`), so `rollOut` of a button comes after `rollOver` of a clip. Moving them to the event is the clean fix; it changes when actions run in every game, so test the games with it.
- The recompiler page has no switch on it (`?edges=` works); it would have to keep the dropped SWF over the reload.
