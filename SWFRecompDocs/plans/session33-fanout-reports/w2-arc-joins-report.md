# s33 `w2-arc-joins` (wave 2, implementation): thick strokes at HIGH and LOW

**Status: final.** Branch `fanout/w2-arc-joins`, patch `w2-arc-joins.patch`, against `origin/master` `8af36205`.

## Verdicts

| item | verdict |
|---|---|
| 1. Control points of a round join's arcs | **GO, solved.** Flash reads its sine from a table with one entry per quarter degree and interpolates with a quarter of the right weight. `arc_joins` is exact in all 180 cells at HIGH and all 180 at LOW. The 531 channels at LOW are 0; the 8,845 at HIGH are 540 |
| 2. Width of a turned stroke | **GO, solved for the brief's rows.** The width is found in whole quarter px with an integer square root. 6,261 channels are 72 |
| 3. Caps and corners of a 3 px snapped stroke | **GO, solved without a capture.** Two rules: a leg that is moved sideways keeps its midpoint; legs that were moved apart are always joined round. 1,941 channels in four rows are 0; `avm1_stroke_pixel_snap_matrix` keeps 30 of 84, all in curves |
| 4. `shape_test` at HIGH | **Yes: an open contour runs to the end of the redrawn region at HIGH too.** GO for the part inside the shape's box (9,182 channels to 7,738); **HOLD** for the rest, which needs the redrawn region itself |

Priced flips: **no trace flip and no pixel pass/fail flip** is expected on CI. Every row named here passed before under a budget; 17 budgets are lowered to what is left, ten of them to 0 at the tightest check.

### New files

- `ruffle-tests/tests/swfs/regression/avm2_arc_joins_high/` (`test.swf`, `test.toml`, `output.txt`, `output.expected.png`)
- `ruffle-tests/tests/swfs/regression/avm2_arc_joins_low/` (same four)
- `ruffle-tests/tests/swfs/regression/avm1_turned_widths_high/` (same four)
- `SWFRecompDocs/plans/session33-fanout-reports/w2-arc-joins/make_probes.py`, `sine_table_90.swf` (an optional capture, below)

Changed: `SWFModernRuntime/src/rendering/render_webgpu.c` (the only source file), `ruffle-tests/render_canary_tests.txt` (three members at the end), `regression/README.md` and 17 `test.toml`. All of them except the two probe files are in the patch.

## Before and after

`origin/master` (before) against the patch (after), same box, `--mode=graphics`. Channels more than 2 away from the Flash picture / largest difference. Every row passes on both legs.

| `regression/` row | before | after |
|---|---|---|
| `avm1_drawapi_stroke_snap` | 81 / 32 | 0 / 0 |
| `avm1_drawing_stroke_scale` | 36 / 64 | 0 / 0 |
| `avm1_stroke_hinting_caps` | 0 / 0 | 0 / 0 |
| `avm1_stroke_join_cap_snap` | 1131 / 64 | 0 / 0 |
| `avm1_stroke_noscale_signed` | 4299 / 112 | 63 / 112 |
| `avm1_stroke_pixel_snap` | 0 / 0 | 0 / 0 |
| `avm1_stroke_pixel_snap_matrix` | 84 / 56 | 30 / 56 |
| `avm1_stroke_seam_caps` | 648 / 192 | 0 / 0 |
| `avm1_stroke_turned_curves` | 717 / 144 | 9 / 16 |
| `avm1_stroke_turned_hinting` | 1245 / 255 | 0 / 0 |
| `avm1_thick_stroke` | 0 / 0 | 0 / 0 |
| `avm2_cubic_split` | 2388 / 112 | 44 / 32 |
| `avm2_curve_split` | 2582 / 112 | 24 / 32 |
| `avm2_drawapi_stroke_snap` | 81 / 32 | 0 / 0 |
| `avm2_stroke_curve_scale_s16_w16_k0` | 0 / 0 | 0 / 0 |
| `avm2_stroke_curve_scale_s16_w16_k1` | 1764 / 94 | 0 / 0 |
| `avm2_stroke_curve_scale_s16_w4_k0` | 0 / 0 | 0 / 0 |
| `avm2_stroke_curve_scale_s16_w4_k1` | 0 / 0 | 0 / 0 |
| `avm2_stroke_curve_scale_s1s4` | 0 / 0 | 0 / 0 |
| `avm2_stroke_translucent_round` | 0 / 1 | 0 / 1 |
| `avm2_thick_curve_paint` | 1280 / 112 | 430 / 80 |
| `avm2_thick_stroke_paint` | 0 / 0 | 0 / 0 |
| `avm2_tight_quadratics` | 831 / 80 | 42 / 48 |
| `avm2_timeline_stroke_gradient` | 0 / 0 | 0 / 0 |
| `lowq_cubics_probe` | 0 / 0 | 0 / 0 |
| `lowq_curve_probe` | 0 / 0 | 0 / 0 |
| `lowq_joins2_probe` | 9 / 255 | 0 / 0 |
| `lowq_limits_probe` | 72 / 255 | 0 / 0 |
| `lowq_stroke_probe` | 0 / 0 | 0 / 0 |
| `lowq_thick_curves_probe` | 0 / 0 | 0 / 0 |
| `lowq_thin_curve_probe` | 0 / 0 | 0 / 0 |
| `lowq_wide_joins_probe` | 531 / 255 | 0 / 0 |
| `avm2_arc_joins_high` | 6315 / 96 | 0 / 0 |
| `avm2_arc_joins_low` | 927 / 255 | 0 / 0 |
| `avm1_turned_widths_high` | 19998 / 255 | 255 / 128 |

## The rules (all in `render_webgpu.c`)

1. **Sine** (`lqs_sin`). The angle is folded into 0 to 90 degrees. The table holds `sin` for every quarter degree in 16.16. Between two entries Flash adds the difference times what is left of the angle **in degrees**, not in quarter degrees, so it goes only a quarter of the way. That is why its points lie 0.1 to 0.3 % inside the circle and why multiples of 22.5 degrees are exact. The cosine is the sine of the complement. The same function gives the radius `round(h / cos(half the arc))` in `lqs_fan`. Points are rounded half up.
2. **How many arcs** (`lqs_join`). The sweep is cut to whole degrees first: 45.6 degrees is one arc, 46.1 is two.
3. **Width** (`stroke_scaled_px`, new). `x = round(w * |a + c|)`, `y = round(w * |b + d|)`, `L = round(sqrt(x*x + y*y))`, `u = round(L / sqrt 2)`, all in quarter px; the pen is `2 * (u / 2)`. 17.889 px gives 17.75 and is drawn as 17.5. An upright uniform scale is unchanged.
4. **Side offset** (`lqs_side`). An exact tie only: 5.4999 is 5.
5. **Midpoint of a straight leg** (`LqsSeg` `mid`, set in `lqs_stroke`). A leg's direction runs from its start to its floored midpoint, and that midpoint is a point of its own. With pixelHinting it is found from the points before they are snapped, and then snapped. When a level leg moves sideways to whole px, the midpoint stays where it was. For a 3 px pen centred on a whole px the leg moves by half a px, a short leg then tilts enough for its side offset to become (1, 6) instead of (0, 6), and the arcs of caps and joins start there. Any other offset moves the leg by a quarter px or not at all, which rounds away.
6. **Separated corners** (`lqs_join`). If snapping moved the two legs of a corner apart, Flash joins them round, also for mitre and bevel. In the capture of `avm1_stroke_seam_caps` the three joint styles are identical pixel for pixel in the six columns where legs move, and differ only in columns where they do not.
7. **Open contours** (`lqs_path`). The end of an open row is now the right side of the shape's box at HIGH as at LOW.

## Evidence

- **Hold-out.** The weight 1/4 is the only constant in the sine. Fitted on the even cells of `arc_joins` alone it is the only value of 0, 0.2, 0.24, 0.25, 0.26 and 0.3 that is exact in 180 of 180 (HIGH and LOW together; the others 164, 173, 174, 179, 171). The odd cells were held out and give 180 of 180 (165, 174, 175, 178, 170).
- **Pictures not used to find the interpolation:** `lowq_wide_joins_probe`, `lowq_limits_probe` and `lowq_joins2_probe` went to 0, and the hinted 10 px squares of `turned_widths` from 24 to 30 of 30. `avm2_stroke_curve_scale_s16_w16_k1`, `avm1_drawing_stroke_scale` and `avm2_curve_split` had each shown one table entry before the rule was known, so they are weaker evidence.
- **Last bit.** That table entries are rounded up and results down rests on five LOW cells whose points are ties but for 1/65536. The other four roundings tried miss two, three, three and five of them.
- **`turned_widths`** (240 squares): 40, 100 and 200 twips exact in all 180; 60 twips exact in 20 of 30 plain and 22 of 30 hinted.
- **3 px caps:** all cells of `avm1_stroke_join_cap_snap` are exact.
- **`shape_test` at HIGH:** below the text, Flash's HIGH and LOW pictures differ in only 20 channels, and none of them in the filled areas.

## What was refuted

- Tables of 256, 512 or 1024 steps per turn, and a sine that is cut to the entry below (329 of 360 cells). An earlier interim commit had eight table entries measured one by one; the interpolation explains all eight and replaces them.
- 3 px caps: moved centre, other radius, two to four arcs, or the whole cap turned by a fixed angle. None was exact at all four offsets. The angle is not fixed; it depends on the length of the leg.
- Snapping the midpoint of a sideways-moved leg twice as far instead of not at all: no better than before.

## Checks

- **Sweep:** 360 tests, 446 pictures, on `origin/master` `acd6e697` and on the patch: every member of `render_canary_tests.txt` as it then stood (but `stage3d/scissor_rectangle`, which is not in the downloaded corpus), the 35 stroke rows and 44 more corpus rows with shapes, lines, drawing and text. 419 pictures are byte-identical, 27 moved. No trace result and no picture verdict changed. All 27 are in the ledger.
- **After the last merge of `origin/master`:** 121 rows again on both legs, `8af36205` against the merged tree: all stroke rows, and all canary rows with text, gradients, masks or turned clips. The same rows moved, nothing else, and every verdict is the same. The table above is from this run. Merge conflicts were two appended lists only (the canary list and `regression/README.md`).
- **Compile check:** `HIGH_SCAN` 0 and 2 and one sample per pixel give no error and no new warning in the changed code.
- **No-graphics:** `avm2_arc_joins_high`, `avm1_turned_widths_high` and `avm1_stroke_seam_caps` pass their trace.
- `render_canary.py` itself was not run; the sweep above renders its members with the same build and compares the PNG bytes. No full suite was run here.

## Expected-flip ledger

- **Trace:** none.
- **Pixels, pass/fail:** none. The three new fixtures are new passing rows.
- **Pictures that move** (all nearer to Flash unless said otherwise):
  - the 20 rows of the table above whose numbers change, three of them the new fixtures;
  - `avm2/graphics_direct_commands` (162 channels to 122), `from_shumway/acid/acid-shapes` (687 to 563), `from_shumway/acid/acid-small` `output.01` (9,921 to 9,906) and `output.05` (10,239 to 10,221), `regression/avm1_child_shapes_high` (968 to 966), `regression/avm2_child_shapes_high` (486 to 484);
  - `from_shumway/3_joystick`: 3 channels move, 1,871 before and after.
- CI may show further corpus pictures with turned or thick strokes moving; none was found here that got worse by more than one channel.

## Not finished

| what | how it gets finished |
|---|---|
| `turned_widths`, 60 twips: 255 channels in 18 of 60 squares | Tips of 3 px round corners that face left or right are off by up to 6 of 16 samples in one pair of pixels. The control points are right; probably how `lqs_quad` walks a curve only a few units long. The new fixture shows it |
| `avm2_thick_curve_paint` 430, `avm2_cubic_split` 44, `avm2_tight_quadratics` 42, `avm2_curve_split` 24 | Not arcs of joins any more. Offset curves of tight quadratics (`lqs_offset_ctl`) |
| `avm1_stroke_noscale_signed` 63 | Four corners under strong shears |
| `shape_test` beyond the shape's box, HIGH and LOW | Needs the region Flash redraws, which the renderer does not know |

The triangle path that draws strokes when the scan is off still uses the old width.

## New unclaimed leads

- Flash's sine probably also serves other round things: round ends drawn by other code paths and `drawCircle` / `drawEllipse` control points at large sizes have not been compared with it.
- `avm2_timeline_stroke_gradient` has a budget of 736 and no outliers on either leg. It can be lowered.

## LOCAL ORACLE REQUESTS

1. FLASH, optional, low priority: `w2-arc-joins/sine_table_90.swf`, image, frame 1, quality **HIGH**, stage 3840 x 2400. One arc at every quarter degree. It would confirm the last bit of the table's rounding, which now rests on five cells. Nothing waits for it.
