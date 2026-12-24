# s32 w1-lowq-curves: how Flash draws curves and thin curved strokes at quality LOW

Runtime only: one source file, `SWFModernRuntime/src/rendering/render_webgpu.c`. No recompiler change. Patch: `w1-lowq-curves.patch`, cut against `origin/master` `a3b285c0` (after the caps patch `8779dea5` landed; both fit together).

**New files**

- `ruffle-tests/tests/swfs/regression/lowq_flat_probe/` : `Test.as`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png`
- `ruffle-tests/tests/swfs/regression/lowq_turnback_probe/` : the same five files
- `ruffle-tests/tests/swfs/regression/lowq_thin_curve_probe/` : the same five files

Also edited: `ruffle-tests/render_canary_tests.txt` (three members at the end), `ruffle-tests/tests/swfs/regression/README.md` (three new rows, three notes updated), and the budgets of `regression/lowq_curve_probe`, `lowq_cap_probe`, `lowq_join_probe` and `lowq_stroke_probe`, all now 0.

## Verdicts

| goal | verdict |
|---|---|
| Curves that start flat | **GO, solved.** `lowq_flat_probe` 1,156 -> 0 px, `lowq_curve_probe` 52 -> 0 px. No fitted constant is left in the walk. |
| Curves that turn back | **GO, solved.** `lowq_turnback_probe` 503 -> 0 px, `heavy_tesselation` 3,199 -> 0 px. One whole-pixel threshold (2 rows) was read from that golden. |
| Thin curved strokes | **GO.** `lowq_thin_curve_probe` 5,242 -> 5 px. One threshold (bend 2) was fitted. |
| `visual/simple_shapes/heavy_tesselation`, `overlaps`, `avm2/loader_loadbytes_events`, both `avm2/mouse_pick_*dobj_mask` | **GO: 5 image comparisons fail to pass**, all at 0 px. |
| `from_shumway/acid/acid-shapes-testing` (not in the brief) | **GO: fail to pass**, 623 -> 0 px. |
| Rows whose goldens are Flash on master now (not in the brief) | **GO: 6 more fail to pass**, see the ledger. |
| `avm2/graphics_simple_shapes` (10 -> 7 px) | **HOLD.** What is left is the outline of a THICK curved stroke. Completion: oracle request 1. |
| `avm2/graphics_draw_path` (34 -> 34 px) | **HOLD.** All 34 px are on cubic curves, which we turn into quadratics Ruffle's way. Completion: oracle request 2. |
| `avm2/displayobject_scrollrect` (46 -> 43 px) | **HOLD, not a curve matter.** What is left is on the straight skewed edges of the scroll rects; it belongs to `w1-lowq-scenes`. |

## EXPECTED-FLIP LEDGER

**Pixel axis, corpus: 12 image comparisons fail to pass, 0 pass to fail.** All twelve were scored against the goldens on master today (`ruffle-tests/flash_fixes/` applied). Wrong px, before to after:

| test | before | after |
|---|---|---|
| `visual/simple_shapes/heavy_tesselation` | 3,199 | **0** |
| `visual/simple_shapes/overlaps` | 4 | **0** |
| `visual/simple_shapes/masks` | 111 | **0** |
| `visual/simple_shapes/masks_equal_clipdepth` | 111 | **0** |
| `from_shumway/acid/acid-shapes-testing` | 623 | **0** |
| `from_shumway/acid/acid-gradient-2` | 473 | **456** (inside its budget) |
| `from_shumway/MaskTest` | 16 | **0** |
| `from_shumway/doubleAndRegister` | 99 | **0** |
| `avm2/displayobject_opaque_background` | 18 | **0** |
| `avm2/loader_loadbytes_events` | 8 | **0** |
| `avm2/mouse_pick_dobj_mask` | 1 | **0** |
| `avm2/mouse_pick_non_interactive_dobj_mask` | 1 | **0** |

**Pixel axis, `regression/`:** three new rows, all pass (`lowq_flat_probe` 0 px, `lowq_turnback_probe` 0 px, `lowq_thin_curve_probe` 5 px = its budget of 15 channels). Four older probes now have budget 0 and are exact: `lowq_curve_probe` (was 156 channels), `lowq_cap_probe` (90), `lowq_join_probe` (27), `lowq_stroke_probe` (11).

**Trace axis:** no change to any existing row. Three new rows pass, in graphics and in no-graphics.

**HIGH:** no change. See "Gate".

## The rules

All owners are in `SWFModernRuntime/src/rendering/render_webgpu.c`.

**1. The walk (`lqs_bent`, line 5218).** Flash steps a curve that goes one way in y by plain forward differences. With h the curve's height in px and dt = 1/(2h):

    x += dx;  y += dy;  dx += ddx;  dy += ddy        (dx = x'(0) dt, ddx = x'' dt^2)

There is no second-order term, so it runs a little off the true curve. It steps until y reaches the next row. The chord from the point it left to the point it reached gives x on every row between them, and the next chord starts at that point.

**2. The arithmetic is single-precision float, on absolute device coordinates.** This is what decides exact ties. It is also why every earlier attempt at a tie rule failed.

**3. Strips.** Flash renders the stage in 16 strips of floor(height / 16) rows; the last takes the remainder. A strip enters a curve at its own first row, so on that row the chord runs from the curve's top end. The following rows do not change.

**4. A curve that only just turns back is not split (`lqs_quad`, line 5256).** If the control point is 1 or 2 rows past an end point, its y is pulled back to that end's row. The straight-line test and the walk then see the changed curve.

**5. A curve that really turns back** is split at its turning point (de Casteljau). Every new point rounds to the nearest whole px, half UP. The meeting point is taken between the two already rounded control points.

**6. Thin strokes, W <= 3 (`lqs_seg_thin`, line 5707).** Flash halves the curve, rounding new points DOWN, until a piece is nearly straight (bend <= 2) or keeps to one octant. Each piece is swept with one pen, that of its chord, and both sides are walked like a fill's edge. Pieces with different pens meet in a bevel on the outer side of the turn.

`lqs_chain`, `lowq_scan_segs`, `lqs_ahead` and the switches `SWF_LOWQ_SCAN_WALK` and `SWF_LOWQ_SCAN_SEGS` are gone. **Coordinator:** the "LOW path rasteriser" row of `SWFRecompDocs/plans/graphics-fanout-playbook.md` still describes the old walk and names `SWF_LOWQ_SCAN_WALK=0`.

## Every law tried, with counts

### The walk: wrong rows

`flat` = 5,200 rows of the new capture, `curves` = 3,300 rows of the s31 capture, `turnback` = rows of the 216 cells, `heavy` = wrong px of `heavy_tesselation`. Rule 1 was read from `flat` alone. `curves`, `turnback` and `heavy` had no part in it.

| law | flat | curves | turnback | heavy |
|---|---|---|---|---|
| rule 1, exact rational arithmetic, no strips | 52 | 8 | | |
| rules 1, 3 and 5, exact rational arithmetic | 10 | 4 | | |
| rules 1, 3 to 5, double, measured from the curve's own end | 44 | 3 | 12 | 2 |
| the same, double, absolute | 12 | 2 | 5 | 4 |
| the same, double, absolute, ties within 1e-7 to even | 10 | 2 | 10 | 0 |
| the same, float, from the curve's own end | 78 | 5 | 12 | 44 |
| the same, float, absolute, t accumulated instead of differences | 0 | 0 | 1 | 0 |
| **the same, float, absolute, forward differences** | **0** | **0** | **0** | **0** |

The way dt and the differences are multiplied out does not matter: all forward-difference float forms that I tried give 0 everywhere. The float choice was made on all these sets together, so it has no hold-out of its own; the check on it is the FP32 table further down, on tests that were not used. The scorer does fail when it should: rounding every tie down or up gives 1,037 and 1,057 wrong px in `heavy`.

The strips were found on `flat` (42 of its 52 wrong rows were strip rows). Two other tests confirm them: on `lowq_curve_probe`'s 792-px stage the strips are 49 rows and row 784 (= 16 x 49) is not a strip start, and the last 3 px of `acid-shapes-testing` lay on rows 64 and 320 of a 1,028-px stage (strip 64).

### The turning point

Wrong rows of `turnback`, with the double walk: old rounding (half to even, meeting point from the unrounded curve) 349, half up everywhere **19**, half to even for the y only 121, half down everywhere 81, floor 894, ceil 636. The rounding was chosen on the whole capture. `heavy_tesselation` is the independent check: of 400 combinations of roundings for the four values, half up everywhere came first there too (45 px, next 47), before rule 4 took its final form.

Rule 4 (wrong px in `heavy_tesselation`, everything else fixed):

| control point pulled back when it is at most N rows past an end | px |
|---|---|
| N = 0 (always split) | 3,081 |
| N = 1 | 1,599 |
| **N = 2** | **0** |
| N = 3 | 417 |
| N = 2, but straight-line test before the pull-back only | 45 |
| N = 2, also pulling x back | 2,194 |

Rule 4 was read from this golden, so 0 there is a fit, not a prediction. The turnback capture cannot test it: its shallowest bump goes 3 px past the end. The FP32 table below is the check.

### Thin strokes

Wrong rows of 6,499, 288 cells. The rules were read from the 96 cells of W = 1; the 192 cells of W = 2 and 3 are the check on their structure.

| law | wrong rows |
|---|---|
| shipped: fixed chord counts | 2,664 |
| halving with points rounded down, straight pieces only | 1,516 to 1,584 |
| pieces with one dominant axis walked as curves | 1,097 |
| pieces within one octant walked as curves | 444 |
| ... and pieces with bend <= T never split: T = 1 / **2** / 3 / 4 / 5 | 444 / **76** / 376 / 727 / 1,330 |
| ... at T = 2: W = 1, 2, 3 separately | 4, 21, 51 |
| ... with a bevel where the pen changes | 21 |
| ... only on the outer side | 6 (5 px in the real renderer) |

T was chosen on all three widths together. The pen of a piece is that of its chord; taking the first leg instead gives 137 wrong rows against 21.

## Before and after

Same box. "Before" is master's own `render_webgpu.c` in the same tree, "after" is this patch; the base is `6d130077` (caps patch included). All differing px against the golden, every comparison of the moved set.

| comparison | px before | px after | before | after |
|---|---|---|---|---|
| `avm2/away3d_advanced_shallow_water_demo` | 646,001 | 646,007 | fail | fail |
| `avm2/displayobject_opaque_background` | 18 | 0 | fail | pass |
| `avm2/displayobject_scrollrect` | 46 | 43 | fail | fail |
| `avm2/graphics_draw_path` | 34 | 34 | fail | fail |
| `avm2/graphics_gradients` | 800 | 799 | fail | fail |
| `avm2/graphics_simple_shapes` | 10 | 7 | fail | fail |
| `avm2/loader_events` | 98 | 94 | fail | fail |
| `avm2/loader_loadbytes_events` | 8 | 0 | fail | pass |
| `avm2/mouse_pick_dobj_mask` | 1 | 0 | fail | pass |
| `avm2/mouse_pick_non_interactive_dobj_mask` | 1 | 0 | fail | pass |
| `from_shumway/MaskTest` | 16 | 0 | fail | pass |
| `from_shumway/acid/acid-blend` | 217,681 | 217,679 | pass | pass |
| `from_shumway/acid/acid-color-0` | 131,108 | 131,107 | fail | fail |
| `from_shumway/acid/acid-gradient-2` | 473 | 456 | fail | pass |
| `from_shumway/acid/acid-shapes-testing` | 623 | 0 | fail | pass |
| `from_shumway/acid/acid-stroke-0` | 148 | 147 | fail | fail |
| `from_shumway/doubleAndRegister` | 99 | 0 | fail | pass |
| `regression/lowq_cap_probe` | 30 | 0 | pass | pass |
| `regression/lowq_curve_probe` | 52 | 0 | fail | pass |
| `regression/lowq_flat_probe` | 1,156 | 0 | fail | pass |
| `regression/lowq_glyph_probe_df2` | 1,772 | 1,727 | pass | pass |
| `regression/lowq_glyph_probe_df3` | 408 | 400 | pass | pass |
| `regression/lowq_join_probe` | 9 | 0 | pass | pass |
| `regression/lowq_sample_point_probe` | 181 | 169 | pass | pass |
| `regression/lowq_stroke_probe` | 4 | 0 | pass | pass |
| `regression/lowq_thin_curve_probe` | 5,242 | 5 | fail | pass |
| `regression/lowq_turnback_probe` | 503 | 0 | fail | pass |
| `text/style_changes_in_html` | 2,905 | 2,901 | fail | fail |
| `visual/avm2_button_scroll_rect` | 17 | 18 | fail | fail |
| `visual/filters/bevel` | 100,282 | 101,601 | fail | fail |
| `visual/filters/bevel_full` | 208,215 | 207,744 | fail | fail |
| `visual/filters/bevel_inner` | 69,200 | 69,248 | fail | fail |
| `visual/filters/bevel_outer` | 178,188 | 177,459 | fail | fail |
| `visual/filters/blur_scales_with_screen` | 30,218 | 30,211 | fail | fail |
| `visual/filters/blur_size_grows` | 47,661 | 47,646 | fail | fail |
| `visual/filters/color_matrix` | 16,627 | 16,626 | fail | fail |
| `visual/filters/displacement_map` | 38,765 | 38,511 | fail | fail |
| `visual/filters/drop_shadow` | 17,434 | 17,481 | fail | fail |
| `visual/filters/drop_shadow_angles` | 26,335 | 25,942 | fail | fail |
| `visual/filters/glow` | 14,807 | 14,449 | fail | fail |
| `visual/filters/glow_with_alpha_strength` | 115,287 | 114,535 | fail | fail |
| `visual/filters/glow_without_composite_source` | 14,905 | 14,577 | fail | fail |
| `visual/simple_shapes/heavy_tesselation` | 3,199 | 0 | fail | pass |
| `visual/simple_shapes/masks` | 111 | 0 | fail | pass |
| `visual/simple_shapes/masks_equal_clipdepth` | 111 | 0 | fail | pass |
| `visual/simple_shapes/overlaps` | 4 | 0 | fail | pass |
| `visual/simple_shapes/scroll_rect_mask` | 224 | 234 | fail | fail |

`avm2/graphics_simple_shapes`, `graphics_draw_path` and `displayobject_scrollrect` are the three targets that still fail.

### Rows that move away from their golden

| row | against its golden | against a real FP32 LOW capture |
|---|---|---|
| `visual/simple_shapes/scroll_rect_mask` | 224 -> 234 | 5,698 -> 5,684, **closer** |
| `visual/avm2_button_scroll_rect` | 17 -> 18 | 3 -> **0** |
| `visual/filters/bevel` | 100,282 -> 101,601 | 105,330 -> 96,928, **closer** |
| `visual/filters/bevel_inner` | 69,200 -> 69,248 | 79,705 -> 76,791, **closer** |
| `visual/filters/drop_shadow` | 17,434 -> 17,481 | 13,292 -> 9,502, **closer** |
| `avm2/away3d_advanced_shallow_water_demo` | 646,001 -> 646,007 | no capture; 6 px on row 11 of a scene that is wrong nearly everywhere |

So those goldens are not Flash's LOW picture, and only the `away3d` row cannot be checked. In the other direction, `avm2/loader_events` improves against its golden (98 -> 94) and moves 8 px away from an s28 LOW capture that shows different content (7,870 px differ either way).

### Against real FP32 LOW captures

None of these was used to find a rule. The captures are the `.low.png` files that sessions 28 to 31 left in the history repo.

| test | px before | px after |
|---|---|---|
| `masks`, `masks_equal_clipdepth` | 111 each | 0 |
| `doubleAndRegister` | 99 | 0 |
| `displayobject_opaque_background` | 18 | 0 |
| `MaskTest` | 16 | 0 |
| `avm2_button_scroll_rect` | 3 | 0 |
| `filters/drop_shadow_angles` | 12,722 | 5,698 |
| `filters/glow` | 9,093 | 4,980 |
| `filters/glow_without_composite_source` | 9,281 | 5,352 |
| `filters/glow_with_alpha_strength` | 90,618 | 72,622 |
| `filters/bevel_outer` | 166,215 | 147,638 |
| `filters/bevel_full` | 193,676 | 175,447 |

## Gate

- **LOW, whole set.** All 263 LOW tests of the corpus and `regression/` (382 images), on `da00181c6`, the base when I started: 337 images byte-identical, 45 changed, 0 verdicts changed on the trace axis, all 73 stored traces identical.
- **LOW, again on the newer base `6d130077`.** The 89 tests that could move (every test that moved above, plus the stroke, mask, gradient, acid, graphics and `regression/` rows): 47 of 92 images changed, 0 pass to fail. The other 174 tests were not run again there.
- **On `a3b285c0`** (current master, which also carries the bitmap-edges patch): the 30 headline and probe tests give byte-identical pictures to the run on `6d130077`, so the same scores.
- **HIGH.** The changed code compiles only at `MSAA_SAMPLES == 1`. `render_webgpu.c` built at 4 samples has byte-identical `.text` and `.rodata` with and without the patch, so no HIGH picture can change. I also rendered the first 30 of the 149 non-LOW canary tests both ways: 62 of 62 images identical. The other 119 were not rendered.
- **No new compiler warnings** (`-Wall -Wextra`).
- **Not run:** `render_canary.py compare`; I compared the capture folders with my own script (file bytes, then px). No CI run.
- Corpus mirror: 3,127 tests, downloaded this session. The download log does not name an upstream commit. `apply_flash_fixes.py` reports 112 fixes in place and 16 MISSING, all of them `from_avmplus`, which I did not download.

## Refuted

- **"Half the chord rounded down to 1/(2h) on rows 1 to 3" (s31, fitted).** It was an approximation of rule 1. A flat start is not special.
- **Half to even for the points of a split (s31).** Half up; see the table.
- **A tie rule for x (down, up, even, 1/65536 fixed point).** None is exact. The ties follow from float arithmetic.
- **Straight edges in floats.** Changing `lqs_line` the same way moved no pixel in 15 tests, so I left it alone.

## What is left

- **`graphics_simple_shapes`, 7 px.** The right side of the 4-px thick ellipse is 1 px short on rows 9 to 11 and 19 to 21. The curve walk is exact, so the offset points it runs between are wrong. I tried 64 roundings of the offset and control points, in both directions, on four versions of the centre line: best 5 px, none exact. One 10-px ellipse cannot separate them. *Completion: request 1.*
- **`graphics_draw_path`, 34 px.** All on `CUBIC_CURVE_TO` shapes. `gfx_add_cubic` in `avm2_display.c` approximates a cubic by Ruffle's quadratics; the walk can only be right if Flash's own subdivision is known. *Completion: request 2.*
- **`displayobject_scrollrect`, 43 px.** Straight skewed scroll-rect edges. *Completion: `w1-lowq-scenes`.*
- **`lowq_thin_curve_probe`, 5 px.** Five single pixels, at W = 2 and 3. *Completion: request 3 would settle the bend threshold too.*
- **Strips where I have no direct evidence.** A curve that enters from above the stage uses the strip rule at row 0 too. Cached and filtered surfaces use the stage's strip height; Flash may use the surface's own. *Completion: request 4.*

## New unclaimed leads

1. **`visual/avm2_button_scroll_rect` matches Flash exactly now, but its golden is not Flash's picture** (18 px off). Swapping it for `SWFRecomp-CC-history:SWFRecompDocs/plans/session28-fanout-reports/lowq-recapture/png/visual__avm2_button_scroll_rect__output.low.png` makes it pass.
2. **The filter rows' goldens are not Flash LOW either** (`bevel*`, `glow*`, `drop_shadow*`). LOW captures of most of them are in the same folder.
3. **Flash's rasteriser works in floats on absolute coordinates.** Any other LOW rule that still ends in "nearly all misses are ties" is worth trying in `float` before anything is fitted.
4. **The playbook row** for the LOW rasteriser needs the new rule and must lose its kill switch (see "The rules").
5. **`lowq_glyph_probe_df2` and `_df3`** improved to 5,181 and 1,200 channels; their budgets (5,350 and 1,240) can come down once `w1-lowq-scenes` is done with text.

## LOCAL ORACLE REQUESTS

All FP32, quality LOW, Linux, one tick, black on white, one shape per cell. No rows of earlier captures cover them.

1. **Thick curved strokes.** Single `curveTo` strokes with no caps, widths 4, 5, 6, 8 and 12, heights 8 to 40 px, 12 bends each, both directions; plus ellipses of radius 5 x 10, 10 x 5, 10 x 10 and 20 x 12 at widths 4 and 6. Decides how Flash rounds the offset of a curve (`graphics_simple_shapes`).
2. **`cubicCurveTo` fills.** 100 single cubics, end points on whole px, height 8 to 60 px: monotone, S-shaped and turning back. Decides how many quadratics Flash makes of one cubic, and how it rounds them (`graphics_draw_path`).
3. **Thin curved strokes that nearly turn a corner.** Widths 1 to 3, bends of 1 to 6 px, heights 3 to 12 px. Decides the bend threshold.
4. **Curves in a filtered sprite and in a `cacheAsBitmap` sprite**, 100 px tall on a 400-px stage, and curves that start 1 to 20 px above the stage. Decides the strip height there.
