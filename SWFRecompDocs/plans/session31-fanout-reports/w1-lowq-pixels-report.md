# s31 w1-lowq-pixels: HIGH FP32-exact rows, LOW text, scrollRect crop

Base `32a118a4` (code `48f6ca597`, images run `51429328803`). Upstream Ruffle `05ed8059a274860c4016a09e43f0d72356992107`.
CI fidelity: 8 of 8 clean-master renders are md5-identical to `origin/ruffle-image-results`.
Source is reverted in this commit; everything below is in `w1-lowq-pixels-prototype.patch`.

New files (all under `session31-fanout-reports/`): this report; `w1-lowq-pixels-prototype.patch`;
`w1-lowq-pixels-fixtures/ypen_justify_probe/{create_test_swf.py,test_v8.swf,test_v15.swf}`;
`w1-lowq-pixels-fixtures/crop_snap_probe/{create_test_swf.py,test_a.swf,test_b.swf}`.

## Verdicts

**3 flips measured, 0 pass-to-fail on the rows re-run** (89 HIGH/mixed comparisons, 160 LOW, 13 `regression/` LOW). No full
CI run was made, so the corpus-wide effect is unproven.

| # | rule | verdict | rows |
|---|---|---|---|
| 1 | ColorMatrix on a transparent pixel, and its cache rect (AVM2) | **GO** | **`visual/filters/color_matrix_transparent` fail → PASS** |
| 2 | f32 cancellation at a far translation | **GO** | **`visual/mask_far_translation` fail → PASS (exact)** |
| 3 | HIGH: a straight stroke segment's outline corners round to 1/4 px | **GO** | **`visual/cache_as_bitmap/drawing_api` fail → PASS**; `acid-shapes`, `acid-small`, 3 stroke fixtures closer |
| 4 | LOW glyph curves become `ceil(d / 0.5 px)` lines | **GO** (needs `--recompile`) | `morph_test1` f2–f6, `style_changes_in_html`, both glyph probes, `text_field_mask` closer; no flip |
| 5 | LOW DefineFont2 pens: an x tie rounds up | **GO** | `morph_test1` f2–f6, SWF 5/6 captures |
| 6 | LOW: a justified field keeps the world y | **GO, one FP32 field; request 1 confirms** | `style_changes_in_html` |
| 7 | HIGH: a cached clip's scrollRect crop is cut at whole px | **GO; request 2 bounds the scope** | `scroll_rect_scaled` 2328 → 261 |
| 8 | An open fill is closed by a line in the style current at closure (AVM2) | **GO** | `lines_in_open_fill` 1177 → 385, not a flip |
| 9 | Cached opaqueBackground rect covers whole px (HIGH) | **GO** | `avm2_button` 1310 → 534, not a flip |
| 10 | HIGH sample-grid bias of 1/16 px | **HOLD, in the patch but OFF** | 13 of 15 rows closer, 1 the same; `acid-child` frame5 would fail |
| 11 | `acid-scale` | **HOLD**, rule found | 44 channels, budget 0 |
| 12 | `acid-image`, and the rest of rows 8 and 9 | **NO-GO** (HIGH AA) | see "Priced residues" |

## Before / after vs FP32

Outliers per check, `tolerance: before → after (budget)`.

| row | result |
|---|---|
| `visual/filters/color_matrix_transparent` | 2: 9210 → **0** (0). **PASS** |
| `visual/mask_far_translation` | 0: 27648 → **0** (0). **PASS** |
| `visual/cache_as_bitmap/drawing_api` | 1: 2124 → 2124 (7800); 13: 1297 → 998 (1750); 51: 299 → **2** (220); 102: 0 → 0. **PASS** |
| `visual/drawing_api/lines_in_open_fill` | 0: 1177 → 385 (0); max 208 → 24 |
| `visual/cache_as_bitmap/avm2_button` | 1: 1310 → 534 (0); max 192 → 81 |
| `visual/cache_as_bitmap/scroll_rect_scaled` | 0: 2328 → 261 (2800); 64: 712 → 28 (900). Stays pass |
| `from_shumway/acid/acid-scale` | 130: 44 → 44 (0) |
| `from_shumway/acid/acid-image` | 11: 733 → 733 (9) |
| `from_shumway/acid/acid-small` .01 | 20: 10176 → 9951; 80: 606 → 594. Stays pass |
| `from_shumway/acid/acid-small` .05 | 20: 8916 → 8757; 80: 423 → 423. Stays pass |
| `from_shumway/acid/acid-shapes` | 16: 59069 → 58320; 32: 23568 → 23093; 64: 4615 → 4568. Stays pass |
| `visual/simple_shapes/strokes/scale` | 5: 8718 → 8454 (0) |
| `regression/avm1_drawing_stroke_scale` | 2: 11736 → 11358 |
| `regression/avm1_stroke_noscale_signed` | 2: 45783 → 45081 |
| `regression/avm1_stroke_pixel_snap_matrix` | 2: 11856 → 11853 |
| `gnash morph_test1` f2–f6 | 5: 198 → **48** each (0) |
| `gnash BeginBitmapFill` | 50: 393 → 336 (100) |
| `text/style_changes_in_html` vs the FP32 LOW capture | 16: 5254 → **1456** |
| the same row vs its non-Flash golden | 0: 4658 → 5104, fails before and after |
| `regression/lowq_glyph_probe_df2` | 2: 12891 → 11178 |
| `regression/lowq_glyph_probe_df3` | 2: 9024 → 8832 |
| `visual/simple_shapes/text_field_mask` | 0: 1336 → 1300 (0) |
| s30 `swfver_ceil_probe` v5 / v6 captures (held out) | 16: 1032 → 282 |
| s30 `swfver_ceil_probe` v7 / v8 captures (held out) | 16: 888 → 282 |
| s30 `ypen_scope_probe` capture (held out) | 16: 3489 → 1992 |

`style_changes_in_html` in steps: master 5254; justify rule alone 2890; plus the coarse curves 1456.
The two budgets pinned to our own counts (`lowq_glyph_probe_df2` / `_df3`) can be lowered when this lands.

## Mechanisms

**1. Transparent ColorMatrix.** On a pixel with alpha 0, Flash writes R = (R offset + G offset) mod 256, G = 0, B = B
offset, A = A offset. The tint covers only the cache rect (floor(min)..floor(max) inclusive, grown by earlier filters), not
the stage.
- Functions: `avm2_bitmap.c` `color_matrix_pixel`; `render_webgpu.c` `color_matrix_wgsl`; `avm2_display.c`
  `avm2_cm_set_cache_rect`, called from `avm2_render_filtered`. Switch: `SWF_AVM2_CM_RECT=0` (rect only).

**2. Far translation.** Two f32 losses.
- `stage * transform * pos` multiplies the matrices first. Past 1e7 twips it is now `stage * (transform * pos)`
  (`FAR_TRANSLATION_FIX`); every other draw keeps its bits.
- libtess2 returns nothing at 2e9 twips. `gfx_finalize_path` shifts such an input to its first vertex and back.

**3. Stroke outline corners (HIGH).** A 1-px 2:1 diagonal has 1.25 px of ink per column, i.e. outline corners on the 1/4-px
grid. `render_webgpu.c` `stroke_outline_select` / `stroke_outline_round`, used by `hairline_restage` and
`render_webgpu_stroke_snap`. Switch: `SWF_STROKE_OUTLINE_Q=0`. The scope is the whole result:

| what is rounded | effect |
|---|---|
| every outline vertex | `drawing_api` passes, but `acid-shapes` and 7 `regression/` stroke fixtures fail |
| every vertex of an uncurved centre | 3 fixtures fail |
| segment corners only | 2 fixtures fail |
| segment corners, only in runs with no curve | **no loss; shipped** |

This narrows s29's NO-GO on "1/4-px rounding of all vertices"; it does not contradict it.

**4. LOW glyph curves.** Flash draws a curve that is d device px off its chord as `ceil(d / 0.5)` equal-parameter lines.
Wrong pixels per row of `lowq_glyph_probe_df2`:

| px size | 12 | 18 | 24 | 36 | 48 | 72 | 96 |
|---|---:|---:|---:|---:|---:|---:|---:|
| today | 99 | 187 | 220 | 393 | 1894 | 552 | 653 |
| linear rule, exact | **36** | 116 | 182 | 339 | 1841 | **520** | **569** |
| shipped tiers {1, 2, 4, 8} | **36** | 117 | 179 | **329** | 1837 | 527 | 593 |
| one chord per curve | **36** | 112 | 182 | 437 | 2009 | 1380 | 1993 |

- `sqrt(d / tol)`, powers of two, "1 then 4" and fixed counts were all worse or equal overall. 48 px is s30's separate
  baseline problem: a +1 px shift takes that row to about 515.
- Recompiler: `swf.cpp`, the DefineFont glyph loop and the curve arm of `interpretShape`, emit `glyph_low_data` (a weak
  symbol, so old generated code still links). Runtime: `tag.c` `tf_low_glyph_soup`, called from
  `textfield_glyph_render_cb_impl`. Switch: `SWF_TF_LOW_GLYPH_TOL=0`.
- **Cost:** compiled `draws.o` for `style_changes_in_html` grows 161 KB → 324 KB. The tables are emitted for every movie
  with an embedded font, also when it never runs at LOW. The lander should decide whether browser builds want them.
- Only AVM1 / timeline EditText uses them, on an unrotated, unscaled field.

**5. DefineFont2 x tie.** `morph_test1`'s 'a' has its pen at exactly 68.5; FP32 draws it at 69, we drew 68. s30's
half-even evidence is all DefineFont3. `tag.c` `tf_glyph_quarter_snap`; switch `SWF_TF_LOW_PEN_DF2_UP=0`.

**6. Field 5 is the JUSTIFIED field.** The three DefineEditText records differ in `align` (field 5 = 3, fields 6 and 7 = 0),
the font id and the text; box, flags, size, margins and leading are identical. Fields 6 and 7 sit at whole-px y, where the
two rules agree, so the direct contrast is s30's `ypen_scope_probe`: left-aligned fields at an even + .5 y keep the local y.
With the rule on, all three fields have the same residue (958 / 958 / 974). The s30 probe was also SWF 8 and this file is
SWF 15, so the version is the one other candidate. Switch: `SWF_TF_LOW_PEN_JUSTIFY=0`.

**7. scrollRect crop.** The crop origin is at 33.4 px. FP32's straight edges are exactly 33 and 233, while the arc keeps its
sub-pixel place, so only the crop moves. Moving the content too was measured and is worse (396 vs 261). `tag.c`
`compose_children`; switch `SWF_CAB_CROP_SNAP=0`.

**8. Open fill.** `gfx_open_fill_close_on`, `gfx_flush_stroke_run`, `gfx_build_stroke` (`avm2_display.c`). A bare
`lineStyle()` closes nothing. Switch: `SWF_AVM2_OPEN_FILL_CLOSE=0`.

**9. Cached background.** `cab_bg_rect_local`, `entry_world_matrix`, `cm_world_note`, `draw_entry_opaque_background`
(`tag.c`). Switch: `SWF_CAB_BG_RECT=0`.

## Priced residues

- **HIGH sample bias (10), the best lead for wave 2.** `HIGH_SAMPLE_BIAS_TWIPS` 1.25 moves every HIGH vertex 1/16 px right
  and down. Edges on the 1/4-px grid do not change. With the patch, bias off → on:

  | row | off → on |
  |---|---|
  | `acid-image` (11) | 733 → 370 |
  | `acid-shapes` (64) | 4568 → 3696 |
  | `drawing_api` (13) | 998 → 602 |
  | `strokes/scale` (5) | 8454 → 8211 |
  | `avm1_drawing_stroke_scale` (2) | 11358 → 10857 |
  | `cache_as_bitmap/text` (128) | 1257 → 876 |
  | `gradient_issue_9892` (24) | 2317 → 2088 |

  - Costs: `acid-child` frame5 (32) 550 → 736 against 600; `avm2_stroke_curve_scale_s1s4` 18932 → 18965 against a budget
    pinned at our own count; `acid-mask` .01 is 2% worse; `from_shumway/acid/acid` is mixed.
  - Completion: a full `images=true` run at 1.25, then re-pin. The constant is in stage twips; a scaled viewport needs
    device px. It is a sample position, not the Flash-exact AA that is ruled out.
- **`acid-scale` (11).** Under a non-uniform matrix Flash strokes each quadratic as the band between its two **offset
  control-polygon quadratics in device space**, with no fill at the inner side of tight curves. At row 161, x 403..413:

  | | coverage /16 |
  |---|---|
  | Flash | 0 0 0 0 0 0 0 3 15 16 16 |
  | model | 0 0 0 0 0 0 0 4 16 16 16 |
  | ours | 0 0 0 0 8 12 16 … |

  Completion (M): `swf.cpp` stroke emission writes each stroke vertex's quadratic and t beside `stroke_centre_data`;
  `hairline_restage`'s `flash_dev` arm places vertices on the offset quadratic and drops flattening-internal joins. A flip
  is not certain, because the tolerance-130 budget is 0.
- **`acid-image`.** 733 over 11, budget 9: rotated bitmap edges plus nearest-texel ties. The best bias leaves 313. NO-GO;
  completion is Flash's 4x4 grid.
- **`lines_in_open_fill`** (385, max 24) is one 45° diagonal: Flash 10/16, ours 8/16. **`avm2_button`** (534) is circle
  edges. Both are HIGH AA. NO-GO, same completion.
- **`morph_test1` last 16 px.** Single pixels on slanted chords. 11 vertex grids and 7 sub-pixel offsets were tried; none
  beats the shipped rule on this row and the SWF 8 probe. HOLD; completion is Flash's scanline edge stepping.

## Premises and refutations

- **"xtrace residue after the 3rd glyph" is not glyph or kerning.** It is raster: coarse curves on 'a', 'c', 'e', 'n', 'b',
  plus one pen tie.
- **"Small glyphs become chords, d ≤ 0.35 px"** is one case of a rule that also improves 36, 72 and 96 px.
- **`place_object_test` was not used:** s30 showed its golden is not FP32.
- **"The timeline flatten made `scroll_rect_scaled` / `acid-small` worse":** true, but the owners were the crop and the
  stroke corners. Both are now better than before the flatten: `scroll_rect_scaled` (64) 697 → 28; `acid-small` (20)
  10098 → 9951 and 8775 → 8757.
- **"Unfiltered cacheAsBitmap is not snapped at HIGH" (s29) stands** for the content; only the scrollRect crop snaps.

## LOW ledger: every LOW comparison with a Flash golden

Source: s27 `merged.json` verdict "Flash", or a `flash_fixes` image. 139 comparisons in 108 tests, all re-run with
`--recompile`. **87 pass before and after, with no count changed.** The 52 failing (outliers at the first check):

| row | before | after | budget | owner / note |
|---|---:|---:|---:|---|
| `from_gnash/misc-ming.all/BeginBitmapFill` | 393 | 336 | 100 | text line now within 2 px of FP32; the rest is single pixels along the rotated bitmap-fill edges |
| `from_gnash/misc-ming.all/morph_test1` frame2 | 198 | 48 | 0 | text line only: 16 px, slanted chord edges |
| `from_gnash/misc-ming.all/morph_test1` frame3 | 198 | 48 | 0 | text line only: 16 px, slanted chord edges |
| `from_gnash/misc-ming.all/morph_test1` frame4 | 198 | 48 | 0 | text line only: 16 px, slanted chord edges |
| `from_gnash/misc-ming.all/morph_test1` frame5 | 198 | 48 | 0 | text line only: 16 px, slanted chord edges |
| `from_gnash/misc-ming.all/morph_test1` frame6 | 198 | 48 | 0 | text line only: 16 px, slanted chord edges |
| `visual/blend_modes/add` | 710 | 710 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/alpha_no_layer` | 1660 | 1660 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/darken` | 1069 | 1069 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/difference` | 812 | 812 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/erase_no_layer` | 1589 | 1589 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/hardlight` | 1521 | 1521 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/invert` | 1698 | 1698 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/layer_alpha` | 3731 | 3731 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/layer_erase` | 1509 | 1509 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/lighten` | 679 | 679 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/multiply` | 1092 | 1092 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/overlay` | 1440 | 1440 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/screen` | 694 | 694 | 0 | unchanged; not in this slot's items |
| `visual/blend_modes/subtract` | 717 | 717 | 0 | unchanged; not in this slot's items |
| `visual/cache_as_bitmap/nested_rotation` | 105 | 105 | 0 | unchanged; not in this slot's items |
| `visual/definefont4` | 15975 | 15975 | 0 | unchanged; not in this slot's items |
| `visual/drawing_api/cursor` | 2 | 2 | 0 | not examined |
| `visual/drawing_api/drawing_order` | 3016 | 3016 | 0 | unchanged; not in this slot's items |
| `visual/drawing_api/gradient_focal_point` | 24109 | 24109 | 0 | unchanged; not in this slot's items |
| `visual/filters/color_matrix` | 16674 | 16674 | 0 | unchanged; not in this slot's items |
| `visual/fonts/glyph` | 1470 | 1470 | 0 | unchanged; not in this slot's items |
| `visual/opaque_background` | 1948 | 1948 | 0 | unchanged; not in this slot's items |
| `visual/simple_shapes/gradients/reflect` | 2382 | 2382 | 0 | unchanged; not in this slot's items |
| `visual/simple_shapes/gradients/repeat` | 2382 | 2382 | 0 | unchanged; not in this slot's items |
| `visual/simple_shapes/heavy_tesselation` | 44486 | 44486 | 3 | unchanged; not in this slot's items |
| `visual/simple_shapes/layers` | 1754 | 1754 | 0 | unchanged; not in this slot's items |
| `visual/simple_shapes/overlaps` | 747 | 747 | 0 | unchanged; not in this slot's items |
| `visual/simple_shapes/text_field_mask` | 1336 | 1300 | 0 | glyph raster |
| `avm2/bitmapdata_opaque` | 4 | 4 | 0 | unchanged; not in this slot's items |
| `avm2/blend_scroll` | 391 | 391 | 0 | unchanged; not in this slot's items |
| `avm2/displayobject_mask` | 38 | 38 | 0 | unchanged; not in this slot's items |
| `avm2/displayobject_scrollrect` | 158 | 158 | 0 | unchanged; not in this slot's items |
| `avm2/graphics_bad_direct_commands` | 273 | 273 | 0 | unchanged; not in this slot's items |
| `avm2/graphics_draw_path` | 192 | 192 | 0 | unchanged; not in this slot's items |
| `avm2/graphics_gradients` | 289 | 289 | 0 | unchanged; not in this slot's items |
| `avm2/graphics_simple_shapes` | 116 | 116 | 0 | unchanged; not in this slot's items |
| `avm2/loader_loadbytes_events` | 104 | 104 | 0 | unchanged; not in this slot's items |
| `avm2/mouse_pick_dobj_mask` | 102 | 102 | 0 | unchanged; not in this slot's items |
| `avm2/mouse_pick_non_interactive_dobj_mask` | 93 | 93 | 0 | unchanged; not in this slot's items |
| `avm2/sprite_with_frames` | 4944 | 4944 | 0 | unchanged; not in this slot's items |
| `from_shumway/acid/acid-filter` | 104 | 104 | 0 | unchanged; not in this slot's items |
| `from_shumway/acid/acid-large` | 138478 | 138478 | 0 | unchanged; not in this slot's items |
| `from_shumway/acid/acid-shapes-testing` | 9183 | 9183 | 0 | unchanged; not in this slot's items |
| `from_shumway/acid/acid-stroke-0` | 3032 | 3032 | 0 | unchanged; not in this slot's items |
| `from_shumway/acid/acid-textfield` | 15838 | 15838 | 0 | unchanged; not in this slot's items |
| `from_shumway/gradientTransform` | 3 | 3 | 0 | unchanged; not in this slot's items |

The 13 `regression/` LOW rows (not in the s27 sweep) were also run: only the two glyph probes moved, both down.

## Sibling overlap

- w1-bitmap-filters: `avm2_bitmap.c` `color_matrix_pixel` is touched. No generateFilterRect, displacement, paletteMap,
  copyPixels or beginFill parsing.
- w1-avm2-transform: no transform setter or drawGraphicsData.
- `swf.cpp` changes need `--recompile`. No `swf_core.c` / `tag_stubs.c` change; `morph_test1` passes in no-graphics.

## RvF text (for `RUFFLE_VS_FLASH_DIFFERENCES.md`; Ruffle's own render was not run here)

Captures: `SWFRecomp-CC-history:SWFRecompDocs/plans/session31-fanout-reports/pre-launch-oracles/upstream-images-fp32/`.

- **ColorMatrix on transparent pixels** (`visual__filters__color_matrix_transparent.json`): Flash adds the green offset
  into red modulo 256 and leaves green 0.
- **Open fill with a line style** (`visual__drawing_api__lines_in_open_fill.json`): Flash draws the implicit closing edge in
  the style current when the fill closes.
- **Cached opaqueBackground** (`visual__cache_as_bitmap__avm2_button.json`): the background covers whole device px.

## New unclaimed leads

- **HIGH sample bias** (above): the largest one.
- **Timeline shapes at LOW** may use the same coarse curves. `SWFRECOMP_CURVE_TOL_TWIPS=10`: `blend_modes/add` 710 → 688,
  `multiply` 1092 → 1070, `overlaps` 747 → 720. Small, not in the patch.
- **AVM2 text and static DefineText at LOW** do not use the coarse glyphs. Not measured.
- **AVM1 `applyColorMatrixPixel`** (`action.c` ~15014) lacks the transparent-pixel rule, and the AVM1 drawing API lacks the
  open-fill close. Both need an FP32 capture; the evidence is AVM2 only.
- **An AVM2 scrollRect on a cached object** does not get the crop snap.

## LOCAL ORACLE REQUESTS

1. **FLASH: `w1-lowq-pixels-fixtures/ypen_justify_probe/test_v8.swf` and `test_v15.swf`, image, tick 1, direct, LNX LOW.**
   Compare each row's top and bottom ink rows.

   | row | field | local y | world y | patch predicts |
   |---|---|---|---|---|
   | r0 | left, HTML | 12–38 | 13–39 | local |
   | r1 | justify, tag + HTML (= field 5) | 52–78 | 53–79 | world |
   | r2 | justify, tag, plain | 92–118 | 93–119 | world |
   | r3 | justify, HTML only | 132–158 | 133–159 | world |
   | r4 | center | 172–198 | 173–199 | local |
   | r5 | right | 212–238 | 213–239 | local |
   | r6, line 1 | justify, wrapped | 252–278 | 253–279 | world |

   If v8 and v15 differ, the SWF version is the switch. If r4 / r5 are world, the rule is "not left-aligned".
2. **FLASH: `w1-lowq-pixels-fixtures/crop_snap_probe/test_a.swf` and `test_b.swf`, image, tick 1, direct, LNX HIGH.**
   Compare columns 30–37 of row 133.
   - `test_a` (crop edge at 33.8): solid from 34 = round (the patch); solid from 33 = floor.
   - `test_b` (cache off, edge at 33.4): a solid edge = every scrollRect snaps; a half-covered column 33 = only cached ones
     (the patch).
