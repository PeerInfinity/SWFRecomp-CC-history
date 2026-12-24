# w1-3d-objects: turned (3D) display objects (s32, wave 1, implementation)

Measured on `origin/master` `da00181c6`, then merged with `a3b285c0c` (the first seven sibling landings) and checked again. The patch is against `a3b285c0c`.
Slot branch `fanout/w1-3d-objects`. Patch: `w1-3d-objects.patch`.
**Grade with `categories=full` and `images=true`.** No recompiler change, no `--recompile` needed.

## Verdicts

| Item | Verdict |
|---|---|
| 1. `turned_container` | **GO, done.** 17 of 17 lines (was 11). The brief's rule for `hitTestObject` is refuted, see below |
| 2. `curve_split`, `cubic_split` | **GO, done.** Flash halves a cubic until one quadratic misses it by at most half a pixel. The split of a thick quadratic at 90 degrees is confirmed |
| 3. Text on turned fields | **GO, done**, and the `width` / `height` of a turned field, which was wrong too |
| 4. The bitmap step | **GO, done**, for an object with only flat content. `avm2_turned_paint` 6,125 channels over 16 before, 15 after |
| 5. Filter, mask, cache, `draw()`, `perspectiveProjection` | **HOLD.** No capture answers them. The probe `turned_layers` (20 cells) ships as a build script |

No corpus row flips. One failing row comes closer to its Flash golden: `avm2/graphics_draw_path` goes from 68 wrong channels to 12 (its budget is 0). The rest of the yield is three new fixtures with Flash goldens and two old ones that now have
tight budgets.

## New files

- `ruffle-tests/tests/swfs/regression/avm2_turned_container/`: `Test.as`, `test.swf`, `test.toml`, `output.txt` (Flash)
- `ruffle-tests/tests/swfs/regression/avm2_cubic_split/`: `Test.as`, `test.swf`, `test.toml`, `output.txt` (empty), `output.expected.png` (Flash)
- `ruffle-tests/tests/swfs/regression/avm2_turned_text/`: `Test.as`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png` (Flash)
- `SWFRecompDocs/plans/session32-fanout-reports/w1-3d-objects-oracle/turned_layers/`: `make_swf.py`, `test.toml`, `output.txt` (empty), `README.md`, `ours.high.png`, `ours.txt`
- this report and `w1-3d-objects.patch`

No new `.c` or `.h` file.

**Changed:** `avm2_display.c`, `render_webgpu.c`, `render_webgpu.h`, `renderer.h`, `render_stub.c`, `stroke_outline.h` (a comment), `render_canary_tests.txt` (3 lines at EOF),
`test.toml` of `regression/avm2_curve_split` and `avm2_turned_paint` (budgets). All of these are in the patch.
**On the branch, not in the patch** (append-only or one row, take them from the commit): `regression/README.md`, `RUFFLE_VS_FLASH_DIFFERENCES.md` (section at EOF), `PROJECT_STATE.md` §2 item 3.

## Before and after (same box, -O2, `--mode=graphics`, lavapipe)

Before = clean `origin/master`. For the pictures: channels that differ from Flash by more than 16 / by more than 64.

| Test | Before | After |
|---|---|---|
| `regression/avm2_turned_container` trace | 11 of 17 lines | pass |
| `regression/avm2_turned_text` trace | mismatch, 6 of 10 lines off | pass |
| `regression/avm2_turned_text` picture | 19,804 / 8,088, max 255 | 5,526 / 125, max 111 |
| `regression/avm2_cubic_split` picture | 28,192 / 23,260, max 255 | 8,154 / 2,662, max 255 |
| `regression/avm2_curve_split` picture | 13,096 / 6,004, max 255 | 9,058 / 1,898, max 128 |
| `regression/avm2_turned_paint` picture | 6,125 / 262, max 131 | 15 / 0, max 54 |
| `avm2/displayobject_z` picture | 237 / 31 | 237 / 31, the same bytes |
| `avm2/graphics_draw_path` picture (LOW) | 68 / 68, fail | 12 / 12, still fails |
| `avm2/graphics_direct_commands` picture | 2,329 / 179, max 113 | 2,315 / 173, max 97 |
| `avm2/geom_transform`, `avm2/matrix3d*`, `avm2/perspective*`, `avm2/utils3d` | pass | pass, no text or byte moved |
| `regression/avm2_turned_query`, `avm2_rotation3d`, `avm2_hole_ties` | pass | pass |

What is left in the pictures: in `avm2_turned_text` the antialiasing of glyphs (the flat control field alone has 987 of the 5,526); in `avm2_cubic_split` and `avm2_curve_split` the
edges, plus about a third of a pixel at the bottom of the loop in cell 5 of `avm2_cubic_split`.

## Checks

- **Canary** (`render_canary.py`, all 236 standing tests, 299 pictures): 295 identical by md5, 4 moved, no trace or image status changed. The four: `regression/avm2_turned_paint`, `regression/avm2_curve_split`,
  `avm2/graphics_direct_commands`, `avm2/graphics_draw_path`. All four hold turned objects or cubics and all four moved towards Flash.
- **A/B of 74 more rows** that name 3D, `z`, a cubic or a matrix (`displayobject_z`, `displayobject_rotation_z`, `geom_transform`, all `matrix3d*`, `perspective*`, `utils3d`, `stage3d_*`, `cab_mask_*`, the shumway
  geometry classes, eight more `regression/` rows, the three new fixtures): 23 of 25 pictures identical, the other two are new fixtures. Trace: the two new trace fixtures go to pass, nothing else moved.
- **After the merge with `a3b285c0c`:** 24 rows, clean master against master plus this patch, among them the new `lowq_cap_probe`, `avm1_loaded_image_high`, `avm2_turned_bitmap_*` and `avm2_bitmap_keep`. The same six pictures move as above and
  no other; the numbers in the table are unchanged. The full canary was not repeated on the merged tree. The merge conflicts were only lines appended at the end of the policy file and the canary list.
- **Regression suite:** the rows above plus the ones in the canary; none lost. `avm2_turned_container`, `avm2_turned_text`, `avm2_turned_query`, `avm2_rotation3d` and `avm2_cubic_split` also pass without `--mode=graphics`.
- **AddressSanitizer** on the probe (20 cells): no memory error, only the exit leaks of existing allocations. It ran before the last two edits (`m3d_getter_size` and a moved comment).
- `categories=full` itself was not run here (no full suites in the cloud).

## EXPECTED-FLIP LEDGER

| Row | Trace | Pixels |
|---|---|---|
| `regression/avm2_turned_container` | new row, pass | none |
| `regression/avm2_turned_text` | new row, pass | new, pass (budget 5,700 over 16, 150 over 64) |
| `regression/avm2_cubic_split` | new row, pass (empty) | new, pass (budget 8,300 / 2,750) |
| `regression/avm2_curve_split` | pass, unchanged | pass, bytes change, budget tightened to 9,200 / 1,950 |
| `regression/avm2_turned_paint` | pass, unchanged | pass, bytes change, budget tightened to 20 / 0 |
| `avm2/graphics_draw_path` | unchanged | still fails, 68 to 12 outliers |
| `avm2/graphics_direct_commands` | pass, unchanged | pass, bytes change |

Every other row: no trace change and no byte change expected. CI grades on another CPU than this box; if a budget is missed there by a few channels, widen it, the picture is not wrong.

## Mechanism

**1. Queries** (`avm2_display.c`)
- `hit_object_box` (used by `do_hit_test_object`). **Refuted: "the child's box is the flat one".** The flat box covers 50..90 x 60..100 and could not touch the only probe that hits.
  What fits all four rows of the capture is an EMPTY box at the stage's corner (0, 0), which still touches a box that covers the corner.
- `m3d_size_px`: a flat object with something turned in it takes its own box to the twip, then the scale as it was SET (not the truncated 16.16 matrix), a half up. Gives 60.95 and 115.95.
- `xf3_project`, `xf3_unproject`: behind the eye they still return the point the division gives, mirrored through the eye. Boxes ignore it, `localToGlobal` answers it.
- `m3d_getter_size` (new find, from the trace of `avm2_turned_text`): `width` and `height` of a turned `TextField` are its projected ones, but only on the stage.
  `avm2/edittext_autosize_lazy_bounds_props` turns fields that were never added and reads the flat size; my first version broke that row, the final one passes it.

**2. Cubics** (`gfx_add_cubic`, `gfx_add_cubic_part`)
- Flash halves the cubic, each midpoint rounded to the nearest twip, while `|p3 - 3 c2 + 3 c1 - p0| * sqrt(3) / 36 > 0.5 px`; each part becomes the quadratic with control `(3 (c1 + c2) - p0 - p3) / 4`.
  The nine cells bound the limit between 0.481 and 0.674 px; half a pixel is the round value inside. This replaces the port of lyon's splitting.
- The cut of a thick quadratic (`stroke_outline.h`): cell 4 holds quadratics that turn by 92 degrees. A software model of the outline is off by 320 pixels when they are cut and 2,666 when they are not. With the
  90-degree one of `curve_split` that is not cut, the limit lies in 90..92, so 90 stands. No code change.
- Held out of the fit: `avm2/graphics_draw_path`, a Flash picture at LOW with eight cubics. 56 of its 68 wrong channels are gone. `regression/avm2_pen_rounding` and `graphics_path_swf_12` did not move.

**3 and 4. The bitmap step**
- `avm2_turned_layer` (`avm2_display.c`): the box of the object to whole pixels, two texels wider at the left and top and three at the right and bottom, painted flat with `avm2_render_node` under the identity,
  then drawn over the projected quad. Text takes the same road, so its glyphs are the flat ones.
- `render_webgpu_begin_turned_layer`, `render_webgpu_end_turned_layer` (`render_webgpu.c`, one block before `render_webgpu_free`): a pool of at most 64 bitmaps, kept from frame to frame and found by size, so an
  object of constant size allocates nothing. It is repainted each frame. One pipeline, made on first use, with `MSAA_SAMPLES`.
- `avm2_flat_paintable` decides who takes it. It refuses an object that holds another turned object, a filter, a blend mode, a blend shader, or a mask that lies outside it. Those keep the s31 way (geometry grown by
  half a pixel, `avm2_w3_grow`), as does a box over 4M texels.
- `note_pass_target` records which pass is open, so that the quad returns into it (main surface, filter layer, group layer).
- A movie with no 3D property never reaches any of it: `flat` needs `is_3d`.

## Not finished, and what completes it

- **HOLD: turned inside turned, filters, blends and outer masks in a turned object** are still drawn as geometry. Completion: one bitmap per turned object, with the flat content before and after a turned child in its
  own bitmap, once cells 6 to 8 of `turned_layers` show Flash's order and nesting. `begin_turned_layer` is not re-entrant yet.
- **HOLD: `BitmapData.draw` of a turned object** (ours: flat, or its 2D matrix) and **a `perspectiveProjection` set by the script** (ours: ignored). Completion: cells 14 to 17.
- **Unverified:** whether Flash applies the alpha to the bitmap as a group, the texel size on a scaled stage or under a scaled parent, and the filter at LOW (we filter at both). Cells 5, 12 and 13, and the LOW picture.
- **Not run:** the browser build (no emsdk in the cloud). The new code uses only calls and descriptor fields that this file already uses there.

## New unclaimed leads

- **`avm2/graphics_draw_path` is 6 pixels from a pass:** (48, 52), (48, 53), (13, 57) and the same three 30 rows lower. They are the tips of curves that turn back in x, drawn one pixel short at LOW. That is the curve
  walk (`w1-lowq-curves`, `lqs_bent`), not the splitting: at (48, 52) the cubic is one quadratic either way. Grade that slot's patch together with this one.
- The flat control field of `avm2_turned_text` has 987 channels over 16 against Flash: device-font glyph antialiasing at HIGH, not a 3D matter (`w1-device-text`).
- `hitTestObject` of a flat child in a turned container is a Flash bug (empty box). `hitTestPoint` has a similar one (s31). Nothing else of that family was tested: `contains`, `getObjectsUnderPoint`, drag targets.

## LOCAL ORACLE REQUESTS

- FLASH: `session32-fanout-reports/w1-3d-objects-oracle/turned_layers/` (700 x 560, 1 frame). `python3 make_swf.py test.swf` there writes the SWF; it needs no compiler. `.gitignore` keeps SWFs out of that folder, so it is not on the branch. Wanted: the picture at HIGH and at LOW, direct; one more with `--screen` for cell 10 (multiply); and the
  trace. Compare each cell with `ours.high.png` and each line with `ours.txt`; the README there lists what each cell decides. The SWF is hand-assembled and has not run in Flash: if it throws, the trace says where.

Upstream test mirrors: `download_tests.sh` on 2026-12-24, Ruffle `8ac301c9348f11229d988b301eec4727d758e2fe`.
