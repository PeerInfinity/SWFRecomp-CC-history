# w3-avm2-display-followups: AVM2 display rules settled by Flash Player 32

Base: SWFRecomp-CC master `301c80c6` (merged; the full before/after gate ran on `28748fbf`, and the two commits between
touch only AVM1 and the landing script). Upstream Ruffle: `a2040c9ae`. **Grade with `images=true`, `categories=full`.**
No recompiler change and no no-graphics-only code. `render_webgpu.c` is not touched.

**New files**
- `ruffle-tests/tests/swfs/regression/avm2_display_followups/` (`Test.as`, `test.swf`, `output.txt`, `test.toml`)
- `ruffle-tests/tests/swfs/regression/avm2_thick_stroke_paint/` (`Test.as`, `test.swf`, `output.txt` (empty), `output.expected.png`, `test.toml`)
- `SWFRecompDocs/plans/session31-fanout-reports/w3-avm2-display-followups-oracle/` (five probe sources; not in the patch)

Also edited: `ruffle-tests/render_canary_tests.txt` (two members, in the patch) and, **on the branch but outside the patch**,
`ruffle-tests/tests/swfs/regression/README.md` (two rows) and `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one section at the
end). The patch is a `--binary` diff.

## Verdicts

| Item | Verdict | Status flips |
|---|---|---|
| 1 pen coordinates round to the nearest twip | GO. Proven for `moveTo` and `drawRect` bounds only; the other methods lean the same way or are undecided (below) | none; 17 images move |
| 2 hole of a thick closed outline is painted | GO. Square and triangle holes match; the circle's is 880 px² too large (was 4,130 px² of paint too many) | fixture |
| 3 `pixelBounds` | GO, all captured lines | fixture |
| 4 `rotationZ` | GO, all captured lines. `rotationX`, `rotationY`, `scaleZ`: unchanged, probe source shipped | fixture |
| 5 `pixelDissolve` | GO. The probe's area is 2x1, and Flash writes nothing to an area one pixel wide or high | fixture |

No corpus row changes status on either axis. **No pass-to-fail.**

## Before and after

Same box, `--mode=graphics`. Before = clean `28748fbf`; after = the patch. All these rows were run again on the merged tree with
`--recompile`, with the same results.

| Test | Before | After |
|---|---|---|
| `regression/avm2_display_followups` | output_mismatch | pass |
| `regression/avm2_thick_stroke_paint` (trace) | pass (empty) | pass |
| `regression/avm2_thick_stroke_paint` (image) | fail: 12,522 channels over 16, 10,826 over 64 | pass at our own budget: 4,574 and 2,644 |
| `regression/avm2_thick_stroke_hit`, `avm2_bitmap_points`, `avm2_draw_triangles_bounds` | pass | pass, same trace |
| `avm2/displayobject_rotation_z`, `avm2/bounds_mode`, `avm2/graphics_draw_graphics_data`, `avm2/graphics_round_rects` | pass | pass, same trace |
| `avm2/bitmapdata_pixeldissolve`, `avm2/bitmapdata_pixeldissolve_image` | pass | pass, same trace and image |
| `from_shumway/getobjectsunderpoint`, `from_shumway/acid/acid-shapes-testing` | pass | pass, same trace |

## Expected-flip ledger

Trace axis: two new passing rows, `regression/avm2_display_followups` and `regression/avm2_thick_stroke_paint`. Nothing else.

Pixel axis: one new passing comparison, `regression/avm2_thick_stroke_paint`. No other status change. The images below move, by a few
edge pixels each, which is item 1. "Toward / away" counts the moved pixels that got closer to or further from the expected image; L1 is the sum of channel
differences. Golden: "Flash" = pixel for pixel in the s27 or s31 provenance tables, or a Flash capture put in by `flash_fixes`.

| Image | Golden | Status | Outliers | L1 | Toward / away |
|---|---|---|---|---|---|
| `avm2/graphics_simple_shapes` | Flash | fail | 116 -> 106 | 29,580 -> 27,030 | 5 / 0 |
| `avm2/mouse_pick_dobj_mask` | Flash | fail | 102 -> 96 | 26,010 -> 24,480 | 2 / 0 |
| `avm2/mouse_pick_non_interactive_dobj_mask` | twin of the above | fail | 93 -> 90 | 23,715 -> 22,950 | 1 / 0 |
| `avm2/displayobject_scrollrect` | Flash | fail | 158 -> 154 | 29,325 -> 28,305 | 2 / 0 |
| `from_shumway/acid/acid-bitmapData-draw` | Flash | pass | 0 -> 0 | 17,810 -> 16,580 | 17 / 5 |
| `from_shumway/acid/acid-shapes` | Flash | pass | 0 -> 0 | 2,093,972 -> 2,092,305 | 122 / 102 |
| `regression/avm2_stroke_translucent_round` | Flash | pass | 2 -> 2 (tolerance 64) | 38,940 -> 38,861 | 43 / 38 |
| `avm2/blend_scroll` | Flash (flash_fixes) | fail | 391 -> 391 | 45,233 -> 44,742 | 7 / 2 |
| `avm2/loader_loadbytes_events` | Flash (flash_fixes) | fail | 104 -> 104 | 15,912 -> 15,912 | 2 / 2 |
| `avm2/bitmapdata_draw` | not Flash | fail | 753 -> 753 | 280,596 -> 280,557 | 36 / 23 |
| `avm2/bitmapdata_drawwithquality` `output.high` | not checked | pass | 3,086 -> 3,073 | 280,596 -> 280,557 | 36 / 23 |
| `avm2/bitmapdata_drawwithquality` `output.low` | not checked | pass | 3,131 -> 3,094 | 306,089 -> 304,756 | 38 / 14 |
| `from_shumway/MaskTest` | not Flash | fail | 115 -> 115 | 29,325 -> 29,325 | 3 / 3 |
| **away:** `avm2/graphics_gradients` | Flash | fail | 289 -> 292 | 59,900 -> 60,411 | 2 / 3 |
| **away:** `avm2/graphics_bitmaps` | Flash | pass | 460 -> 470 (limit 600) | 57,781 -> 58,225 | 10 / 11 |
| **away:** `avm2/blend_shader_luma_lighten` | Flash | pass | 0 -> 0 | 72,097 -> 72,343 | 9 / 19 |
| **away:** `avm2/loader_events` | not Flash | fail | 124 -> 132 | 18,972 -> 20,196 | 0 / 4 |
| **away:** `avm2/displayobject_opaque_background` | not Flash | fail | 278 -> 282 | 70,890 -> 71,910 | 3 / 5 |

**The price of item 1 is three rows that move slightly away from a Flash golden**, none of which changes status.

## Item 1: what each drawing method's evidence is

| Method | Evidence for the nearest twip |
|---|---|
| `moveTo`, `drawRect` | FP32 bounds capture |
| `drawCircle` | Goldens lean toward it: `mouse_pick_dobj_mask`, `displayobject_scrollrect` 2 / 0 each; `acid-bitmapData-draw` 17 / 5 |
| `drawRoundRect` | Weak: 3 / 0 in `graphics_simple_shapes`, 1 / 2 in `graphics_gradients` |
| `drawEllipse` | **Undecided**: 2 / 0 in `graphics_simple_shapes`, 9 / 19 in `blend_shader_luma_lighten` |
| `lineTo`, `curveTo`, `cubicCurveTo`, `drawPath`, `drawRoundRectComplex` | **No separate evidence.** I found no golden that isolates one of them; `acid-shapes` mixes several methods |

An offline check without our renderer (exact outline, four sub-scanlines per row, against the HIGH goldens) gives a summed coverage
error, truncated / nearest, of 20.6 / 20.1 for the circle and 27.6 / 30.8 for the ellipse. With control points put on Flash's
quarter-pixel grid it is 19.7 / 18.8 for the circle and equal for the ellipse. So the goldens cannot settle the ellipse; all methods
keep one rule, in `gfx_pen_twips`. An exact half twip goes to the even one, unproven. Bounds use the same rounding.

## Mechanism

Owners in `SWFModernRuntime/src/avm2/avm2_display.c`: `gfx_pen_twips`, `gfx_quantize_twips`, `draw_union_stroke`,
`draw_union_quad`, `gfx_pts_*`, `gfx_fill_contours`, `gfx_post_hole`, `gfx_paint_outline`, `gfx_build_pick_outline`,
`transform_get_pixel_bounds`, `do_get_rotation`, `do_set_rotation_z`, and one line in `avm2_render_graphics`. In `avm2_bitmap.c`:
`bd_pixel_dissolve`.

1. **Pen** (`gfx_pen_twips`): recording functions and their bounds only. `x`, `y` and matrix translations still truncate.
2. **Hole** (`gfx_paint_outline`): the outline already built for hit testing is filled nonzero. If it covers less than the old
   triangles by more than a tenth of a square pixel, it replaces them; otherwise nothing changes. So a thick stroke without a hole
   keeps its pixels. No corpus image moved by anything like the size of a hole, but the two items were not measured apart. The outline's points also go through the device-space stroke rule: they
   are added to the stroke's snap data, and `gfx_post_hole` fills them afterwards.
3. **`pixelBounds`**: `trunc(origin)`, `ceil(max - min)`.
4. **`rotationZ`**: the skew goes, NaN gives 0, and a 3D object's `rotation` is not wrapped. Dropping the skew multiplies the y scale by
   the cosine of the skew. That fits the one captured matrix, (1, 0, 0.5, 1); keeping the y scale does not.
5. **`pixelDissolve`**: an area one pixel wide or high after clipping writes nothing and returns the seed. The author's comment in the
   source of `avm2/bitmapdata_pixeldissolve` states the same rule. An empty area or one off the bitmap also returns the seed (Flash
   golden, `avm1/bitmap_data_thorough/pixelDissolve`), where we returned 0.

**Browser**: it compiles the same two files, so nothing needs mirroring. Builds whose `renderer_stroke_snap` is a stub paint
`line_verts`, which has the hole too. Not run in a browser.

## Checks

- **Gate**: 309 tests, before and after: every AVM2 test outside Stage3D whose SWF names a drawing method, `pixelBounds` or
  `pixelDissolve`, plus all non-AVM1 canary members. 292 identical in trace and image, 17 with moved images (the table above, 18
  comparisons), 0 status changes.
- **3D rows**: 46 more tests (matrix3d, perspective, `displayobject_z`, `displayobject_rotation*`, PixelBender) for the `rotation`
  change, on the merged tree: all identical.
- **Canary**: every member of the standing set is covered by the gate or by a separate run of its 17 AVM1 and Gnash members, all
  identical.
- **AddressSanitizer**: `avm2_thick_stroke_paint` at quality low, no error.
- **No-graphics mode**: `avm2_display_followups`, `avm2_bitmap_points`, `avm2_thick_stroke_hit` pass.
- **Not run**: a full suite, the browser build, and the full gate on the merged tree.

## Not finished

- **The circle's hole.** Its edge in Flash bows inwards, 35 to 40 px from the centre, where our offset curve is 40 px away everywhere.
  Offsetting each quadratic by the mean of its end normals gives 35.4 px in the middle (measured 35.1), but not the cut corners at 45
  degrees. Completion: request 3.
- **`drawEllipse` and the curve methods, and exact half twips**: request 1.
- **`rotationX`, `rotationY`, `scaleZ`** still ignore writes: request 2.
- **AVM1 thick strokes.** Our AVM1 has the same gap by reading the code: `action.c` paints a union of segments and joins, and
  `drawingCmdStrokeHitTest` tests the distance to the path, so neither can show a hole. Whether Flash shows one in AVM1 is not known.
  Completion: request 4.
- **AVM1 `pixelDissolve`** on a one-pixel area: not checked. Request 5 covers AVM2 only.

## New unclaimed leads

- The outer round joins of a thick line differ from Flash by about 190 to 480 pixels per shape in `avm2_thick_stroke_paint`.
  Not new, and not touched here.
- AVM1 drawing coordinates were not looked at; whether they round or truncate needs its own capture.

## LOCAL ORACLE REQUESTS

Sources are in `w3-avm2-display-followups-oracle/`. **None of them has been compiled**: there is no `mxmlc` or `mtasc` in the cloud.
Build the AS3 ones with the `mxmlc` line of `w1-avm2-transform-oracle/build_swf.sh`; the AVM1 one has its `mtasc` line at the top.

1. FLASH: `pen_rounding`, trace and image, 1 frame, direct. Bounds of every drawing method at fractions of a twip, half twips included,
   and whether a far edge is round(x + w) or round(x) + round(w). The image shows the same in paint, at scale 16.
2. FLASH: `rotation3d`, trace, 1 frame, direct. `rotationX`, `rotationY`, `rotationZ`, `scaleZ`, their combinations, and more skews.
3. FLASH: `thick_curve_paint`, image, 1 frame, direct. Holes of circles, of 8, 16 and 64-sided polygons, and of single quadratics.
4. FLASH: `avm1_thick_stroke`, trace and image, 1 frame, direct. Is the hole painted, and is it hit?
5. FLASH: `pixel_dissolve`, trace, 1 frame, direct. One-pixel areas against 2x2 ones, and invalid points on a 3x3 area.
