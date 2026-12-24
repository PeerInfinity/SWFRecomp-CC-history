# s31 w3-low-curves: how Flash steps a curve at quality LOW, and round joins

Base: `origin/master` `67d2ab58`; the patch also applies cleanly to `b4876e82` (checked, not built or graded there). Patch: `w3-low-curves.patch`. Runtime only: one file, `SWFModernRuntime/src/rendering/render_webgpu.c`. No recompiler change.

**New files**

- `ruffle-tests/tests/swfs/regression/lowq_curve_probe/Test.as`
- `ruffle-tests/tests/swfs/regression/lowq_curve_probe/test.swf`
- `ruffle-tests/tests/swfs/regression/lowq_curve_probe/test.toml`
- `ruffle-tests/tests/swfs/regression/lowq_curve_probe/output.txt`
- `ruffle-tests/tests/swfs/regression/lowq_curve_probe/output.expected.png`
- `ruffle-tests/tests/swfs/regression/lowq_join_probe/Test.as`
- `ruffle-tests/tests/swfs/regression/lowq_join_probe/test.swf`
- `ruffle-tests/tests/swfs/regression/lowq_join_probe/test.toml`
- `ruffle-tests/tests/swfs/regression/lowq_join_probe/output.txt`
- `ruffle-tests/tests/swfs/regression/lowq_join_probe/output.expected.png`

Also edited: `ruffle-tests/render_canary_tests.txt` (two members at the end) and `ruffle-tests/tests/swfs/regression/README.md` (two table rows), and the budgets of `regression/lowq_glyph_probe_df2` and `regression/avm2_minified_bitmap_low`.

## Verdicts

| goal | verdict |
|---|---|
| 1. One rule for the 144 curves and the 2,777 glyph rows | **LANDED, with one fitted detail.** It replaces the fitted rule 5 on every fill curve and thick-stroke edge. Isolated curves: 299 wrong rows -> 52 of 3,300. Glyph rows: 152 -> 118 of 2,777. |
| 1b. The held-out rows | **Confirmed.** `displayobject_mask` 8 -> 0 px, the two mouse_pick rows 20 -> 1 and 17 -> 1, `heavy_tesselation` 6,344 -> 3,199. |
| 2. Round joins | **Small gain, landed.** Each 45-degree arc is now a curve, not a chord. Join probe 419 -> 396 px, `acid-stroke-0` 188 -> 174, `layers` unchanged at 31. |
| 2b. Round caps off the 45-degree directions | **NOT SOLVED.** See "What is not explained". |
| 3. Both captures as fixtures | **DONE**: `regression/lowq_curve_probe` and `regression/lowq_join_probe`. |

## The rule

A curve that goes one way in y is walked down from its top end, one row at a time. Its control points are whole pixels. Write X = x'(t), Y = y'(t), a = y''/2, ax = x''/2, h = its height, and d for a look-ahead in t:

    slope = (X + ax d) / (Y + a d)
    x += slope,  t += 1 / (Y + a d)

Neither x nor t is ever put back on the curve, so errors accumulate, as they do in Flash. The look-ahead d is:

- **first row, curve steepening (a > 0):** the whole chord that covers the row, `2 / (Y + sqrt(Y^2 + 4a))`, rounded to the nearest 1/(2h);
- **first row, curve flattening (a < 0):** zero;
- **every other row, and a = 0:** half that chord;
- **rows 1 to 3 of a curve that starts flat:** half that chord, rounded down to a multiple of 1/(2h).

The last line is the fitted detail: "3" was chosen on the two fit sets (170 wrong rows, against 176 with no limit). Without a limit every held-out row still improves on the old law, by a little less.

A curve that turns back in y is split at the turning point, and the split's three new points round to whole pixels, half to even, like every other path point. **This part was chosen on a held-out row.** No curve in either capture turns back, so only `heavy_tesselation` could choose between the variants: 3,220 px when rounded this way, 3,275 to 3,598 with other roundings, 5,726 if those curves keep the old law, 6,557 if the split is not rounded (all measured on one build, before a tie fix that brought 3,220 to 3,199). Request 1 below would test it independently.

## What was tried on the curves

Wrong rows, ties to even. "Curves" is the 132 bent cells (3,300 rows), "glyphs" the 377 glyph curves (2,777 rows). The last five lines share the first-row rule above.

| rule | curves | glyphs |
|---|---|---|
| shipped: 32 chords with a 0.22 px lead (its small-curve arm, applied to every curve) | 299 | 152 |
| first row a full unrounded chord, later rows half a chord | 73 | 203 |
| `1 / (Y + sqrt(Y^2 + a))` on every row | 104 | 186 |
| t put back on the curve after each row | 129 to 143 | 205 to 211 |
| first-row chord rounded to 1/(2h), no rounding later | 66 | 145 |
| the same, later rows rounded down on every curve | 146 | 207 |
| the same, only on curves with a > 0 | 120 | 129 |
| the same, only on flat starts | 58 | 118 |
| **the same, only on rows 1 to 3 of flat starts (landed)** | **52** | **118** |

Nearly all the remaining errors are 1 px. A third of them (56 of 170) are in flat starts.

## Pixels, clean master against the patch, same box

Every LOW row that changes, plus the rows of the original brief. "Golden" is the test's expected image; "Flash" is the Flash Player 32 LOW capture where one exists (a pixel counts when a channel differs by more than 2).

| row | golden, before | after | Flash, before | after |
|---|---|---|---|---|
| `avm1/movieclip_begin_gradient_fill` | 41,927 | 41,942 | 25,478 | 25,463 |
| `avm1/movieclip_line_gradient_style` | 15,234 | 15,247 | 10,502 | 10,492 |
| `avm2/away3d_advanced_shallow_water_demo` | 646,007 | 646,001 | - | - |
| `avm2/displayobject_mask` | 8 | 0 **PASS** | 8 | 0 |
| `avm2/displayobject_opaque_background` | 270 | 228 | 52 | 18 |
| `avm2/displayobject_scrollrect` | 56 | 46 | 56 | 46 |
| `avm2/graphics_draw_path` | 36 | 34 | - | - |
| `avm2/graphics_gradients` | 798 | 800 | - | - |
| `avm2/graphics_simple_shapes` | 6 | 10 | - | - |
| `avm2/loader_events` | 106 | 98 | 7,894 | 7,870 |
| `avm2/loader_loadbytes_events` | 20 | 8 | 20 | 8 |
| `avm2/mouse_pick_dobj_mask` | 20 | 1 | 20 | 1 |
| `avm2/mouse_pick_non_interactive_dobj_mask` | 17 | 1 | 17 | 1 |
| `from_shumway/MaskTest` | 203 | 177 | - | - |
| `from_shumway/acid/acid-blend` | 33,517 | 33,527 | - | - |
| `from_shumway/acid/acid-color-0` | 131,113 | 131,108 | - | - |
| `from_shumway/acid/acid-gradient-2` | 2,848 | 2,841 | - | - |
| `from_shumway/acid/acid-shapes-testing` | 1,495 | 623 | - | - |
| `from_shumway/acid/acid-stroke-0` | 188 | 174 | - | - |
| `from_shumway/doubleAndRegister` | 397 | 383 | - | - |
| `regression/avm2_layer_group_alpha` | 24,982 | 24,977 | - | - |
| `regression/avm2_layer_group_erase` | 24,593 | 24,587 | - | - |
| `regression/avm2_minified_bitmap_low` | 28 | 0 | - | - |
| `regression/lowq_glyph_probe_df2` | 1,891 | 1,772 | - | - |
| `regression/lowq_tsnap_tie_probe` | 61 | 59 | - | - |
| `text/style_changes_in_html` | 2,890 | 2,905 | - | - |
| `visual/avm2_button_scroll_rect` | 16 | 17 | 2 | 3 |
| `visual/blend_modes/add` | 2,259 | 2,252 | 49 | 42 |
| `visual/blend_modes/alpha_no_layer` | 12,695 | 12,687 | 57,601 | 57,598 |
| `visual/blend_modes/darken` | 4,467 | 4,461 | 50 | 44 |
| `visual/blend_modes/difference` | 4,916 | 4,908 | 57 | 49 |
| `visual/blend_modes/erase_no_layer` | 12,695 | 12,687 | 57,772 | 57,769 |
| `visual/blend_modes/hardlight` | 49,185 | 49,184 | 1,397 | 1,389 |
| `visual/blend_modes/invert` | 6,308 | 6,300 | 50 | 42 |
| `visual/blend_modes/layer_alpha` | 24,982 | 24,977 | 27,950 | 27,942 |
| `visual/blend_modes/layer_erase` | 24,593 | 24,587 | 27,175 | 27,167 |
| `visual/blend_modes/lighten` | 4,180 | 4,173 | 50 | 43 |
| `visual/blend_modes/multiply` | 7,312 | 7,306 | 50 | 44 |
| `visual/blend_modes/overlay` | 43,480 | 43,477 | 48 | 42 |
| `visual/blend_modes/screen` | 7,042 | 7,035 | 51 | 44 |
| `visual/blend_modes/subtract` | 2,265 | 2,259 | 50 | 44 |
| `visual/filters/bevel` | 99,906 | 100,282 | 38,595 | 37,648 |
| `visual/filters/bevel_full` | 206,776 | 208,215 | 43,268 | 43,524 |
| `visual/filters/bevel_inner` | 68,356 | 69,200 | 31,165 | 30,736 |
| `visual/filters/bevel_outer` | 177,176 | 178,188 | 38,850 | 39,412 |
| `visual/filters/blur_scales_with_screen` | 30,214 | 30,218 | - | - |
| `visual/filters/blur_size_grows` | 47,542 | 47,661 | 26,163 | 26,526 |
| `visual/filters/color_matrix` | 16,637 | 16,627 | 27 | 1 |
| `visual/filters/displacement_map` | 38,772 | 38,765 | 36,477 | 36,385 |
| `visual/filters/drop_shadow` | 17,403 | 17,434 | 9,922 | 9,388 |
| `visual/filters/drop_shadow_angles` | 26,261 | 26,335 | 11,973 | 11,356 |
| `visual/filters/glow` | 14,801 | 14,807 | 8,003 | 7,591 |
| `visual/filters/glow_with_alpha_strength` | 114,324 | 115,287 | 13,186 | 13,106 |
| `visual/filters/glow_without_composite_source` | 14,905 | 14,905 | 8,297 | 7,878 |
| `visual/simple_shapes/heavy_tesselation` | 6,344 | 3,199 | 6,344 | 3,199 |
| `visual/simple_shapes/masks` | 2,266 | 2,139 | 321 | 111 |
| `visual/simple_shapes/masks_equal_clipdepth` | 2,266 | 2,139 | 321 | 111 |
| `visual/simple_shapes/overlaps` | 6 | 4 | 6 | 4 |
| `visual/simple_shapes/scroll_rect_mask` | 266 | 224 | 5,698 | 5,698 |
| `avm2/graphics_bad_direct_commands` | 0 | 0 | 0 | 0 |
| `from_gnash/misc-ming.all/morph_test1:frame1` | 0 | 0 | 0 | 0 |
| `from_gnash/misc-ming.all/morph_test1:frame2` | 10,201 | 10,201 | 0 | 0 |
| `from_gnash/misc-ming.all/morph_test1:frame3` | 10,201 | 10,201 | 0 | 0 |
| `from_gnash/misc-ming.all/morph_test1:frame4` | 10,201 | 10,201 | 0 | 0 |
| `from_gnash/misc-ming.all/morph_test1:frame5` | 10,201 | 10,201 | 0 | 0 |
| `from_gnash/misc-ming.all/morph_test1:frame6` | 0 | 0 | 0 | 0 |
| `visual/cache_as_bitmap/nested_rotation` | 0 | 0 | 0 | 0 |
| `visual/drawing_api/cursor` | 0 | 0 | - | - |
| `visual/drawing_api/drawing_order` | 0 | 0 | 0 | 0 |
| `visual/opaque_background` | 0 | 0 | 0 | 0 |
| `visual/simple_shapes/layers` | 31 | 31 | 31 | 31 |

`morph_test1` frames 2 to 6 pass the grader before and after; the 10,201 is this table's raw count of differing pixels, which ignores the test's own tolerance settings, and it does not change.

The eight corpus rows that had no Flash image before, against the new captures (any difference counts):

| row | before | after |
|---|---|---|
| `MaskTest` | 34 | 16 |
| `acid-blend` | 217,691 | 217,681 |
| `acid-color-0` | 67,308 | 67,304 |
| `acid-filter` | 16,756 | 16,756 |
| `acid-gradient-2` | 477 | 473 |
| `acid-gradient` | 4,252 | 4,252 |
| `acid-text` | 5,339 | 5,339 |
| `doubleAndRegister` | 115 | 99 |

## Gate

| leg | base | result |
|---|---|---|
| LOW: 255 tests, 375 image comparisons, clean master against the patch, everything recompiled | `67d2ab58` | **finished**: 316 images identical, 59 changed, 1 fail to pass, **0 pass to fail**, no trace verdict changed |
| The same LOW leg | `b204cc4d` | **finished**: same counts |
| HIGH: the 129-test canary list, 168 comparisons | `b204cc4d` | **finished**: 166 of 166 images byte-identical, all 168 verdicts equal |
| HIGH: a 25-comparison subset, repeated after the last merge | `67d2ab58` | **finished**: 24 of 24 images byte-identical, all verdicts equal |
| Regression fixtures inside those legs | both | 17 LOW comparisons and 62 HIGH ones: no pass to fail; the two new fixtures pass at their budgets |
| no-graphics | `b204cc4d` | only the two new fixtures, trace: pass |

**Not run:** the whole `regression` suite, `render_canary.py` itself (the HIGH leg compares the same kind of renders, by bytes), any test outside these lists, and anything on a master later than `67d2ab58`. The changed functions are only reached from the LOW scan.

## Rows that move away from Flash

Further from an image that is Flash:

| row | before | after | why |
|---|---|---|---|
| `avm2/graphics_simple_shapes` (golden EXACT) | 6 | 10 | flat arcs 3 and 4 px high, see below |
| `avm2/graphics_gradients` (golden EXACT) | 798 | 800 | not looked into |
| `visual/avm2_button_scroll_rect` (Flash capture) | 2 | 3 | the golden count goes 16 to 17 |
| `visual/filters/bevel_full` (Flash capture) | 43,268 | 43,524 | total colour error falls, 3,804,011 to 3,751,753 |
| `visual/filters/bevel_outer` (Flash capture) | 38,850 | 39,412 | total colour error falls, 3,889,347 to 3,819,611 |
| `visual/filters/blur_size_grows` (Flash capture) | 26,163 | 26,526 | total colour error falls, 591,260 to 574,680 |

(The colour-error sums are from the `b204cc4d` leg.)

Further from the golden, with no Flash image to judge by: `text/style_changes_in_html` 2,890 to 2,905, `visual/filters/blur_scales_with_screen` 30,214 to 30,218 (its capture has another size).

Further from a golden that is not Flash, and closer to Flash: `avm1/movieclip_begin_gradient_fill`, `avm1/movieclip_line_gradient_style`, `visual/filters/bevel`, `visual/filters/bevel_inner`, `visual/filters/drop_shadow`, `visual/filters/drop_shadow_angles`, `visual/filters/glow`, `visual/filters/glow_with_alpha_strength`, `from_shumway/acid/acid-blend`.

## Expected-flip ledger

**Trace axis:** no flips.

**Pixel axis, fail to pass:** `avm2/displayobject_mask`.

**Pixel axis, pass to fail:** none.

**New rows, pass on both axes:** `regression/lowq_curve_probe` (156 channels, budget 156) and `regression/lowq_join_probe` (1,188, budget 1,188).

**Budgets tightened:** `regression/lowq_glyph_probe_df2` 5,700 to 5,350 channels (measured 5,316) and `regression/avm2_minified_bitmap_low` 138 to 0 (measured 0). Both must still pass.

**Pixels change without a flip:** the other 58 rows of the table above. Any LOW row not in it, and every HIGH row, should be byte-identical.

## What is not explained

- **Round caps on legs that are not at a multiple of 45 degrees.** The arc in 45-degree steps from the leg is the right structure: 161 wrong px over 60 end caps, against 189 or more for 24 other subdivisions. At multiples of 45 degrees little is left. At 30, 60 and 120 degrees three whole-pixel points reproduce each single cap (0 or 1 px off), but no one set of points, turned and mirrored, fits the six equivalent directions: the best miss is 4 to 11 px at widths 4, 8 and 10, and more than 12 at widths 6 and 12. Truncating or flooring the offsets, a finer or coarser arc, an arc from a fixed angle and a radius 10% or more smaller are all worse; a radius 5% smaller ties (160). **HOLD**; completion mechanism: request 2.
- **`graphics_simple_shapes` 6 -> 10.** Four new misses, on the circle's 3 px high flat arc and on the outline of the thick ellipse, whose outer edge starts with a flat arc 4 px high.

## New unclaimed leads

1. Thin strokes (3 px and less) still use the old chord counts; this slice did not test the walk on them.
2. Flat starts 4 to 8 px high: the second row steps as if there were no look-ahead at h = 4 and 8, and one unit at h = 3 and 5.

## LOCAL ORACLE REQUESTS

1. **Curves that turn back in y** (LOW): isolated cells like `curves/Test.as`, p0 = (0, 0), p1 = (6 or 20, e) with e = 0, 3 and 8, control point 6 to 40 px below, both x directions. It decides how the turning point rounds.
2. **One round cap per cell, direction in steps of 7.5 degrees over 360** (LOW), 28 px legs, widths 6, 8, 10 and 12. It decides the off-axis caps.
3. **Flat starts, h = 3 to 12 in steps of 1** (LOW), control point 4 to 40 px sideways in steps of 4, both x directions. It would replace the fitted "rows 1 to 3".
