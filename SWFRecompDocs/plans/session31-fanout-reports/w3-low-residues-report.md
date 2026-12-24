# s31 w3-low-residues: Flash's quality-LOW rasteriser, scan-converted from raw paths

Slot `w3-low-residues`, wave 3 (implementation). First measured on `e0f9142bf`; merged with and re-gated on master `da347084`.

**New files:** this report; `w3-low-residues.patch`. No new source file, no new fixture. Five existing
`regression/lowq_*/test.toml` budgets are lowered: those files are in the patch and must land with it.

**Needs a rebuilt recompiler and `--recompile`** (new generated tables). Grade with `images=true`, `categories=full`.

## Verdicts

- **GO.** 12 pixel rows go fail to PASS and 0 go pass to fail over all 375 LOW comparisons.
- **HIGH is byte-identical**: 129 HIGH tests, 168 of 168 images on `06a6f0c4`; 25 of 25 again on `da347084`. The new code and tables compile only at LOW.
- Eight of the fourteen headline rows are not finished. They went from 19..1,089 wrong pixels to 6..188.
- One part is fitted, not derived: how Flash steps a bent curve (rule 5). It causes most of what is left on fills.

| # | rule | status |
|---|---|---|
| 1 | Every path point (corners and curve control points) rounds to a whole device px, ties to even | **proved** |
| 2 | Row r is sampled at y = r; a span covers columns round(x_left) .. round(x_right) - 1, ties to even | **proved** |
| 3 | A curve is one straight line when abs(floor(Ax/2)) + abs(floor(Ay/2)) <= 1, with A = p0 - 2c + p1 in px | **proved** (11 wrong rows of 517) |
| 4 | Glyphs of embedded-font fields follow rules 1 to 3 | **proved** (`morph_test1`: the whole line, 0 px) |
| 5 | A bent curve is stepped down the rows by its slope and is never corrected | direction proved, **constants fitted, and known wrong for some large curves** |
| 6 | Stroke: centre points as rule 1; W <= 3 is a pen on the minor axis; W >= 4 is an outline with whole-px offsets | proved on axis-aligned and 45 degree strokes; round joins and caps are approximate |
| 7 | A cached or filtered entry is rasterised BEFORE its blit snap (its own translation still rounds, ties to even) | **proved** (`scroll_rect` 0, `lowq_sample_point_probe` cell exact) |
| 8 | `opaqueBackground` of a cached entry fills from the unsnapped bounds | **proved** (974 to 0) |

## Before / after

Wrong pixels at tolerance 0 against the row's expected image, same box, trace status / pixel status. "Before" is clean
`e0f9142bf`, except eight rows re-measured on clean `06a6f0c4` (`cursor`, `graphics_simple_shapes`, `graphics_gradients`, `multiply`,
`acid-large`, `acid-blend`, `acid-color-0`, `acid-shapes-testing`). "After" is the patch on `da347084`.
`morph_test1` frames 2 to 5 hold about 10,200 px inside the row's tolerance; the 16 beyond it are now 0.

| row | wrong px before | after | trace / pixel before | after |
|---|---|---|---|---|
| `visual/drawing_api/cursor` | 1 | **0** | PASS / fail | **PASS / PASS** |
| `from_gnash/misc-ming.all/morph_test1:frame2` | 10217 | **10201** | PASS / fail | **PASS / PASS** |
| `from_gnash/misc-ming.all/morph_test1:frame3` | 10217 | **10201** | PASS / fail | **PASS / PASS** |
| `from_gnash/misc-ming.all/morph_test1:frame4` | 10217 | **10201** | PASS / fail | **PASS / PASS** |
| `from_gnash/misc-ming.all/morph_test1:frame5` | 10217 | **10201** | PASS / fail | **PASS / PASS** |
| `from_gnash/misc-ming.all/morph_test1:frame6` | 16 | **0** | PASS / fail | **PASS / PASS** |
| `avm2/displayobject_mask` | 19 | 8 | PASS / fail | PASS / fail |
| `avm2/mouse_pick_dobj_mask` | 34 | 20 | PASS / fail | PASS / fail |
| `avm2/mouse_pick_non_interactive_dobj_mask` | 31 | 17 | PASS / fail | PASS / fail |
| `visual/cache_as_bitmap/nested_rotation` | 35 | **0** | PASS / fail | **PASS / PASS** |
| `avm2/graphics_simple_shapes` | 53 | 6 | PASS / fail | PASS / fail |
| `avm2/displayobject_scrollrect` | 73 | 56 | PASS / fail | PASS / fail |
| `avm2/graphics_bad_direct_commands` | 91 | **0** | PASS / fail | **PASS / PASS** |
| `avm2/graphics_draw_path` | 96 | 36 | PASS / fail | PASS / fail |
| `visual/simple_shapes/overlaps` | 266 | 6 | PASS / fail | PASS / fail |
| `visual/opaque_background` | 974 | **0** | PASS / fail | **PASS / PASS** |
| `visual/simple_shapes/layers` | 1080 | 31 | PASS / fail | PASS / fail |
| `from_shumway/acid/acid-stroke-0` | 1089 | 188 | PASS / fail | PASS / fail |
| `visual/drawing_api/drawing_order` | 1506 | **0** | PASS / fail | **PASS / PASS** |
| `visual/simple_shapes/heavy_tesselation` | 14900 | 6344 | PASS / fail | PASS / fail |
| `avm2/graphics_gradients` | 890 | 798 | PASS / fail | PASS / fail |
| `visual/drawing_api/gradient_focal_point` | 66616 | 66616 | PASS / fail | PASS / fail |
| `visual/blend_modes/multiply` | 7787 | 7312 | PASS / fail | PASS / fail |
| `visual/blend_modes/darken` | 4964 | 4467 | PASS / fail | PASS / fail |
| `from_shumway/acid/acid-text-4` | 17277 | 17277 | PASS / fail | PASS / fail |
| `from_shumway/acid/acid-large` | 0 | 0 | PASS / PASS | PASS / PASS |
| `regression/lowq_stroke_probe` | 1872 | 70 | PASS / PASS | PASS / PASS |
| `regression/lowq_tsnap_tie_probe` | 286 | 61 | PASS / PASS | PASS / PASS |
| `regression/lowq_sample_point_probe` | 543 | 412 | PASS / PASS | PASS / PASS |
| `regression/lowq_glyph_probe_df2` | 3726 | 1891 | PASS / PASS | PASS / PASS |
| `regression/lowq_glyph_probe_df3` | 2944 | 408 | PASS / PASS | PASS / PASS |
| `regression/lowq_gradient_orient_probe` | 721 | 566 | PASS / PASS | PASS / PASS |

CI fidelity: 6 of 6 clean-master renders equal `origin/ruffle-image-results` pixel for pixel.

### Against the FP32 LOW captures (session 28 recapture)

Pixels more than 2 levels from Flash. Several of these rows have an expected image that is not Flash.

| row | before | after |
|---|---|---|
| `avm1/movieclip_begin_gradient_fill` | 25569 | 25478 |
| `avm1/movieclip_line_gradient_style` | 10580 | 10502 |
| `avm2/displayobject_mask` | 19 | 8 |
| `avm2/displayobject_opaque_background` | 215 | 52 |
| `avm2/displayobject_scrollrect` | 73 | 56 |
| `avm2/graphics_bad_direct_commands` | 91 | 0 |
| `avm2/loader_loadbytes_events` | 52 | 20 |
| `avm2/mouse_pick_dobj_mask` | 34 | 20 |
| `avm2/mouse_pick_non_interactive_dobj_mask` | 31 | 17 |
| `from_gnash/misc-ming.all/morph_test1/frame2` | 16 | 0 |
| `from_gnash/misc-ming.all/morph_test1/frame3` | 16 | 0 |
| `from_gnash/misc-ming.all/morph_test1/frame4` | 16 | 0 |
| `from_gnash/misc-ming.all/morph_test1/frame5` | 16 | 0 |
| `from_gnash/misc-ming.all/morph_test1/frame6` | 16 | 0 |
| `visual/avm2_button_scroll_rect` | 5 | 2 |
| `visual/blend_modes/add` | 584 | 49 |
| `visual/blend_modes/alpha_no_layer` | 57812 | 57601 |
| `visual/blend_modes/darken` | 576 | 50 |
| `visual/blend_modes/difference` | 630 | 57 |
| `visual/blend_modes/erase_no_layer` | 57970 | 57772 |
| `visual/blend_modes/hardlight` | 1964 | 1397 |
| `visual/blend_modes/invert` | 566 | 50 |
| `visual/blend_modes/layer_alpha` | 28347 | 27950 |
| `visual/blend_modes/layer_erase` | 27571 | 27175 |
| `visual/blend_modes/lighten` | 586 | 50 |
| `visual/blend_modes/multiply` | 576 | 50 |
| `visual/blend_modes/overlay` | 552 | 48 |
| `visual/blend_modes/screen` | 587 | 51 |
| `visual/blend_modes/subtract` | 576 | 50 |
| `visual/cache_as_bitmap/nested_rotation` | 35 | 0 |
| `visual/drawing_api/drawing_order` | 1506 | 0 |
| `visual/drawing_api/fills_and_lines` | 2206 | 1832 |
| `visual/filters/bevel` | 52549 | 38595 |
| `visual/filters/bevel_full` | 69816 | 43268 |
| `visual/filters/bevel_inner` | 43588 | 31165 |
| `visual/filters/bevel_outer` | 58402 | 38850 |
| `visual/filters/blur_size_grows` | 36871 | 26163 |
| `visual/filters/color_matrix` | 17 | 27 |
| `visual/filters/displacement_map` | 36974 | 36477 |
| `visual/filters/drop_shadow` | 14589 | 9922 |
| `visual/filters/drop_shadow_angles` | 20822 | 11973 |
| `visual/filters/glow` | 13002 | 8003 |
| `visual/filters/glow_with_alpha_strength` | 29243 | 13186 |
| `visual/filters/glow_without_composite_source` | 13227 | 8297 |
| `visual/opaque_background` | 974 | 0 |
| `visual/simple_shapes/gradients/radial` | 436 | 38 |
| `visual/simple_shapes/gradients/reflect` | 794 | 0 |
| `visual/simple_shapes/gradients/repeat` | 794 | 0 |
| `visual/simple_shapes/heavy_tesselation` | 14900 | 6344 |
| `visual/simple_shapes/layers` | 1080 | 31 |
| `visual/simple_shapes/masks` | 1607 | 321 |
| `visual/simple_shapes/masks_equal_clipdepth` | 1607 | 321 |
| `visual/simple_shapes/overlaps` | 266 | 6 |
| `visual/simple_shapes/scroll_rect_mask` | 5707 | 5698 |
| `visual/simple_shapes/text_field_mask` | 650 | 62 |

`text/style_changes_in_html` against its FP32 LOW capture (session 30): 727 to 35.

## EXPECTED-FLIP LEDGER

**Pixel, fail to PASS:**

- `avm2/graphics_bad_direct_commands:output`
- `from_gnash/misc-ming.all/morph_test1:frame2`
- `from_gnash/misc-ming.all/morph_test1:frame3`
- `from_gnash/misc-ming.all/morph_test1:frame4`
- `from_gnash/misc-ming.all/morph_test1:frame5`
- `from_gnash/misc-ming.all/morph_test1:frame6`
- `visual/cache_as_bitmap/nested_rotation:output`
- `visual/drawing_api/cursor:output`
- `visual/drawing_api/drawing_order:output`
- `visual/opaque_background:output`
- `visual/simple_shapes/gradients/reflect:output`
- `visual/simple_shapes/gradients/repeat:output`

**Pixel, pass to fail:** none.

**Trace:** none.

**Not mine:** `acid-large` (pixels) and `acid-shapes-testing` (RUFFLE_MATCHED to PASS, trace) changed between `e0f9142bf` and
`06a6f0c4`; clean master already has both.

**HIGH rows:** no pixel moves.

### Rows that move away from their expected image

None of these expected images is Flash. Rows that also
have a usable FP32 capture move TOWARD Flash, with one exception: **`visual/filters/color_matrix` is 17 to 27 px from Flash**,
10 px of a curved 1 px stroke. It fails before and after.

| row | before | after |
|---|---|---|
| `avm1/movieclip_begin_gradient_fill` | 41837 | 41927 |
| `avm1/movieclip_line_gradient_style` | 15192 | 15234 |
| `avm2/displayobject_opaque_background` | 139 | 270 |
| `avm2/loader_events` | 62 | 106 |
| `from_shumway/MaskTest` | 115 | 203 |
| `from_shumway/acid/acid-blend` | 33441 | 33517 |
| `from_shumway/acid/acid-color-0` | 131089 | 131113 |
| `from_shumway/acid/acid-filter` | 16720 | 16756 |
| `from_shumway/acid/acid-gradient` | 34625 | 34626 |
| `from_shumway/acid/acid-gradient-2` | 2816 | 2848 |
| `from_shumway/acid/acid-text` | 101 | 956 |
| `from_shumway/doubleAndRegister` | 127 | 397 |
| `text/style_changes_in_html` | 2552 | 2890 |
| `visual/avm2_button_scroll_rect` | 15 | 16 |
| `visual/filters/bevel` | 91991 | 99906 |
| `visual/filters/bevel_full` | 178529 | 206776 |
| `visual/filters/bevel_inner` | 57303 | 68356 |
| `visual/filters/bevel_outer` | 149973 | 177176 |
| `visual/filters/blur_scales_with_screen` | 30186 | 30214 |
| `visual/filters/blur_size_grows` | 39057 | 47542 |
| `visual/filters/displacement_map` | 33094 | 38772 |
| `visual/filters/drop_shadow` | 14875 | 17403 |
| `visual/filters/drop_shadow_angles` | 16654 | 26261 |
| `visual/filters/glow` | 9081 | 14801 |
| `visual/filters/glow_with_alpha_strength` | 89962 | 114324 |
| `visual/filters/glow_without_composite_source` | 9602 | 14905 |
| `visual/simple_shapes/gradients/radial` | 49709 | 50108 |
| `visual/simple_shapes/masks` | 1587 | 2266 |
| `visual/simple_shapes/masks_equal_clipdepth` | 1587 | 2266 |
| `visual/simple_shapes/scroll_rect_mask` | 137 | 266 |

- `avm2/loader_events`: its FP32 capture is blank (the load had not finished), so it proves nothing. The same picture in
  `loader_loadbytes_events` goes 52 to 20.
- `visual/filters/blur_scales_with_screen`: its capture has another size, so it was not compared. **Unverified.**
- `acid-text`: its 2 px lines sit at y = 21.5 and 57.5. Flash rounds such ties to even (`drawing_order` 0 px, against 1,502 with
  either other tie rule; `lowq_stroke_probe` 70 against 126). The expected image rounds them down.
- `MaskTest`, `doubleAndRegister`, `acid-blend`, `acid-filter`, `acid-gradient`, `acid-gradient-2`, `acid-color-0`, `acid-text`: I
  have no FP32 image of these on disk, so "toward Flash" is **unverified** for them. See the oracle request.

## Mechanism

- **`render_webgpu.c`, `lowq_scan`** (inside `#if MSAA_SAMPLES == 1`): before a draw, `lowq_scan_restage` (timeline shapes) or
  `lowq_scan_dynamic` (drawing API, field glyphs) replaces a fill's or stroke's triangles with one pixel-aligned rect per span.
  The rects keep the run's own style words, so paint, masks and layers work as before. A path the scan cannot take keeps its triangles.
- **Why not in the vertex shader:** it sees the tessellated fill, whose flattened and intersection points are not path points.
- **Recompiler** (`swf.cpp`): `fill_run_data`, `stroke_path_data`, `glyph_path_index`, `glyph_path_data`, all under
  `#if MSAA_SAMPLES == 1`. The runtime declares them weak, so older generated code still links.
- **Drawing API** (`action.c`, `avm2_display.c`): each finished path keeps its raw commands at LOW (`LowqRawPath`, `stroke_snap.h`).
- **`tag.c`:** glyph hand-over, `cab_tie_exempt` (carries the snap in m[10]), `cab_bg_unsnap`.
- **Bitmap sampling is untouched:** no shader line changes, and it merges cleanly with `w3-minified-bitmaps`.
- **Thick outlines with a hole** (`stroke_outline.h`, new on master) are left to master's painter: the scan skips them, or it would
  fill the hole. Objects turned in 3D keep their triangles too.
- Kill switches: `SWF_LOWQ_SCAN=0`, `SWF_LOWQ_SCAN_STROKE=0`, `SWF_LOWQ_SCAN_GLYPH=0`, `SWF_LOWQ_SCAN_SEGS=n`, `SWF_LOWQ_HAIR_UNSNAP=1`.

### Rule 5, what is fitted

Data: the bent glyph curves of `lowq_glyph_probe_df2` (2,777 rows of the FP32 LOW capture), plus circles in corpus rows.

| stepping of a small curve | wrong rows of 2,777 |
|---|---|
| best plain chord count (7) | 247 |
| **slope taken 0.22 px below the row (shipped)** | **147** |

- `heavy_tesselation` was not used in the fit and confirms it: 14,900 to 7,285 with rule 3, to 6,350 with the slope step.
- Large curves use a power-of-two chord count >= |A| / 1.5. **No constant fits every row, so this law is not Flash's:**

| wrong px from Flash | master | / 1.5 (shipped) | / 1.7 |
|---|---|---|---|
| `avm2/displayobject_mask` | 19 | 8 | 2 |
| `avm2/mouse_pick_dobj_mask` | 34 | 20 | 8 |
| `avm2/mouse_pick_non_interactive_dobj_mask` | 31 | 17 | 10 |
| `visual/avm2_button_scroll_rect` | 5 | 2 | 27 |

  1.5 is shipped because no row of this table then ends further from Flash than on master. The first three rows need 16 chords and
  the smaller circle of the fourth needs 32.
- Refuted: recursive halving with integer points, rounded knots, DDA to the next knot, correcting x at a chord end.

### Refusals re-tested

- Session 31 w1 left "`morph_test1` last 16 px" open after 11 vertex grids. Whole-px points together with rows
  sampled at their top (rules 1 and 2) give 0.
- The session 29 "stroke W = 4..6" band lines are superseded by rule 6.

## Gates

| gate | result |
|---|---|
| LOW corpus, 255 tests / 375 comparisons, `--recompile`, on the merged tree | 0 pass to fail, 12 fail to pass |
| LOW `regression/` fixtures (15, in the above) | 13 pass, 5 of them at the lowered budgets. `avm2_layer_group_alpha` and `avm2_layer_group_erase` fail on pixels on master too, and are slightly closer now |
| HIGH canary: the 126 HIGH members plus `avm1_thick_stroke`, `avm2_thick_stroke_paint` and `avm1_minified_bitmap_timeline_high`, `--recompile` | 168 / 168 images md5-identical on master `06a6f0c4`, with and without the patch. After the merge of `da347084`: a subset of 25 drawing, mask, cache and stroke tests, including master's three new `avm2_turned_paint`, `avm2_curve_split` and `avm2_hole_ties`, 25 / 25 |
| `regression/` drawing, stroke, mask, layer and glyph tests outside the HIGH canary (31 pairs) | same trace verdict, with and without the patch, before the last two merges |
| no-graphics parity (4 tests) | same verdict, before the last two merges |
| LOW members of the canary | covered by the LOW corpus leg; every mover is listed above |
| browser build | not run; it uses 4 samples, where this code is compiled out |

New budgets (channels): `lowq_stroke_probe` 5745 to 210, `lowq_tsnap_tie_probe` 3152 to 190, `lowq_sample_point_probe` 2000 to
760, `lowq_glyph_probe_df2` 12891 to 5700, `lowq_glyph_probe_df3` 9024 to 1240. Measured on local Dawn, with a small margin.

## Not finished, and how to finish it

| rows | what is left | completion mechanism |
|---|---|---|
| `graphics_draw_path`, `graphics_simple_shapes`, both `mouse_pick`, `displayobject_mask`, `overlaps`, `heavy_tesselation` | curve stepping (rule 5) | request 1, then replace `lowq_scan_segs` / `lqs_chain` |
| `displayobject_scrollrect` | 56 px, all on curves | request 1 |
| `layers` | 31 px: round joins at W = 10, the middle of the arc | request 2, then `lqs_join` |
| `acid-stroke-0` | 188 px: 71 are one rotated band 1 px off (x 239 to 256, y 114 to 164), the rest are mostly tips of 45 degree joins | request 2 |
| `graphics_gradients` | 777 px are 1 level of paint, 21 px are edges | gradient ramp rounding, not edges |
| `gradient_focal_point` | unchanged by this patch: paint, not edges | HOLD: a focal-radial paint probe at LOW |
| `blend_modes/multiply`, `darken` | edges done (576 to 50 px from Flash beyond 2 levels); the rest is 1 to 2 levels of the photo's colour | HOLD: blend rounding on bitmap colours, not edges |
| `acid-large` (diagnosis) | a photo drawn at about 0.19 scale: a sampling difference, no shift | **done** by `w3-minified-bitmaps` (0 px on master and with this patch) |
| `acid-text-4` (diagnosis) | the expected text is anti-aliased (8,932 grey px; we draw none), and our letters drift left of it by up to 3 px along the last spaced line | HOLD: anti-aliased text at LOW and `letterSpacing` advances; a separate text task |

## New unclaimed leads

- **AVM2 text, static DefineText and scaled or rotated fields** still draw triangles at LOW. Rule 4 should hold for them. No LOW
  row with static text has a Flash expected image, so it needs a capture (request 3).
- **`lowq_glyph_probe_df2` 48 px row** sits 1 px lower in Flash (known since session 30).
- **Filters at LOW:** rule 7 brings eleven filter rows closer to Flash (`glow_with_alpha_strength` 29,243 to 13,186; `displacement_map`
  barely). I did not investigate what is left.
- **`away3d_advanced_shallow_water_demo`** runs close to the 30 s limit and timed out once on a loaded box; alone it renders.

## LOCAL ORACLE REQUESTS

1. **Isolated LOW curves.** One SWF, quality LOW, black on white, each cell one filled quadratic closed by a vertical line on whole px.
   Heights 4 to 60 px, A over all four sign pairs with components 0 to 40. FP32 capture. It gives a clean x per row per curve and
   settles rule 5.
2. **Round joins and caps at LOW.** W = 4 to 12, joins at 30, 45, 60, 90, 120 and 135 degrees in all four quadrants, whole-px corners.
3. **LOW text without a field:** static DefineText and an AVM2 TextField with the `lowq_glyph_probe_df3` font at 12, 24 and 48 px.
4. **The FP32 LOW images themselves** (not only the counts) for `MaskTest`, `doubleAndRegister`, `acid-text`, `acid-blend`, `acid-filter`,
   `acid-gradient`, `acid-gradient-2` and `acid-color-0`, to verify the moves listed above.
