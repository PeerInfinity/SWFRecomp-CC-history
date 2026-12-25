# w4-high-raster: HIGH as the LOW rasteriser on a 4x grid

**Status: final.**

New files: this report and `w4-high-raster.patch`. No new fixture. No tolerance, golden or `fixes.json` entry was touched.

## Verdict

- **GO for graded builds.** Flash's HIGH is its LOW rasteriser on a grid 4 times finer, with the colours of the 16 sub-pixels averaged and cut to a whole level.
  Fills and strokes now follow that. Of 385 graded HIGH pictures, 123 move. Of the 89 with a Flash golden, 80 get closer, and their summed distance falls from 21.6 M to 7.4 M. The 9 others are within 0.2%, or 1 to 2 levels off by rounding.
- **OFF in real-time builds** (their default is unchanged). A scene of 300 moving shapes costs 14 to 26 ms more CPU per frame, far more than the 5% allowed.
- Image comparisons: 3 go from fail to pass, 3 from pass to fail (named below). No trace changes.
- `NO_GO_REGISTER.md`, "Flash-exact HIGH coverage AA": **retire it**. Session 29 tested another model (exact x on 4 sub-scanlines). See "Register".

## Decision for the coordinator

One macro, `HIGH_SCAN` (`SWFModernRuntime/include/stroke_snap.h`): 0 = not built in, 1 = as Flash does, 2 = the same, tuned for speed.
It is 1 for `OFFSCREEN_RENDER` and 0 for every other build. In an offscreen build the environment variable `SWF_HIGH_SCAN=0/1/2` overrides it.
At 0 the shader text, the generated path tables and the drawing API's raw paths are what they were, so a real-time build keeps its shaders, tables and pictures; what is left are two empty calls per object.
`-DHIGH_SCAN=2` for the runtime and the generated files turns it on in a real-time build. That configuration was only checked to compile (no SDL or emscripten on this machine).

CPU time in the draw calls, 120 frames, `-O2`, the renderer thread's own clock, two runs, lower one given:

| scene | off | 1 | 2 |
|---|---:|---:|---:|
| 300 shapes moving, 100 of them also turning | 2.0 ms/frame | 26.0 | 13.9 |
| 20 large static shapes | 0.25 ms/frame | 0.59 | 1.9 |

The kept vertices make a static scene nearly free on the CPU. The scan emits one rectangle per run of equal coverage, so there are about 10 times more vertices for the large shapes.
On this machine's software renderer the static scene's main thread goes from 110 to 280 ms per frame for that reason. No real GPU was available, so its cost there is **not measured**.

## The model

The fill rules were settled offline on Flash pictures. The stroke pen, the see-through fills and the rounding in layers were settled in the runtime, against Flash goldens. Rows used to fit: graphics_draw_triangles, lines_in_open_fill, acid-scale, stroke_curve_scale_s1s4.
Held out, named before their output was looked at: acid-shapes, -clip, -clip-2, -child, getbounds_shape (fills); stroke_curve_scale_s16 (4 rows), stroke_translucent_round, stroke_join_cap_snap, strokes/scale, define_shape_style_count (strokes);
acid-morph, gradient_radial_same_ratios, gradient_issue_9892 (gradients); define_font_glyph_table_order, _overlap, flash_text_TextField2 (text); acid-blend-2, -color-2, -mask, -small (objects). Smoke scene of `avm2/graphics_draw_triangles`, channels more than 1 level off:

| rule | channels off |
|---|---:|
| crossings to 1/4 px, ties to even; the 16 sub-pixel **colours** averaged, floored | **0** |
| same, ties up / ties down | 181 / 184 |
| exact x on 4 sub-scanlines (session 29's model) | 19 |
| 1/4 px crossings, coverages blended one fill after another | 163 to 168 |

| paint | settled? | rule |
|---|---|---|
| fills | yes | the LOW scan at 4x. Where two fills of one shape meet, each sub-pixel has one owner (the topmost) and colours are averaged |
| translucent fill or gradient over the same shape | yes | blended, not replaced |
| strokes | yes | pen of 2 x floor(u/2) sub-pixels, at least 4; a hinted or snapped stroke is 4W wide |
| very thick, tight curves that leave a hole | kept as is | the scan's joins close the hole that Flash leaves (`regression/avm2_thick_curve_paint`), so their outline triangles stay |
| gradients, bitmaps | edges yes, inside no | the scan gives the edge; the paint keeps its own sampling |
| rounding | yes | the paint's share is floored; in a transparent layer the alpha is floored too |
| text | **no** | sampling it at 4x moved rows away; untouched |
| masks | not done | a mask's edge is still the 4-sample stencil |

Of the held-out rows, every fill, stroke and object row that moves gets closer to its Flash golden. `acid-child` has a golden that is not established as Flash's (78476 to 934); its Flash capture shows another scene.
`acid-morph` gets closer; the two radial-gradient rows stay the same within 12 levels of summed distance. The text rows do not move, because text is untouched.

## Headline rows

Same machine; *before* = the same tree with `SWF_HIGH_SCAN=0` (see "Which tree"). Cells: channels more than 2 levels off / summed distance.

| row | reference | before | after |
|---|---|---:|---:|
| avm2/graphics_draw_triangles | Flash golden | 978 / 37564, fail | **0 / 3, pass** |
| visual/drawing_api/lines_in_open_fill | Flash golden | 385 / 5828, fail | **0 / 0, pass** |
| from_shumway/acid/acid-scale | golden | 45 outliers, fail | **0 outliers, pass** |
| from_shumway/acid/acid-shapes (held out) | Flash golden | 108133 / 2102196 | 29688 / 374246 |
| visual/simple_shapes/strokes/scale (held out) | Flash golden | 8130 / 345267 | 2262 / 56733 (still fails) |
| avm2/displayobject_getbounds_shape (held out) | Flash golden | 2937 / 301689 | 2194 / 158869 |
| from_shumway/acid/acid-mask .01 (held out) | Flash golden | 9336 / 191456 | 3588 / 51310 (still fails) |
| from_shumway/acid/acid-clip (held out) | Flash golden | 3081 / 61255 | 2135 / 31277 |
| from_shumway/acid/acid-clip-2 (held out) | Flash golden | 2475 / 69087 | 2301 / 60118 |
| from_shumway/acid/acid-color-2 (held out) | Flash golden | 1968 / 33543 | 657 / 8787 |
| regression/avm2_stroke_curve_scale_s16_w16_k0 (held out) | Flash golden | 25806 / 3272018 | 5706 / 134698 |
| regression/avm1_stroke_noscale_signed | Flash golden | 43557 / 1764612 | 6717 / 284967 |
| regression/avm1_drawing_stroke_scale | Flash golden | 11085 / 394950 | 489 / 15357 |
| from_shumway/3_joystick | Flash golden | 7695 / 170115 | 2741 / 86357 |
| visual/cache_as_bitmap/avm2_button | golden | 520 outliers | 274 outliers (still fails) |

## Expected-flip ledger

CI needed: `mode=graphics`, `categories=full` (AVM2 runtime and the recompiler's output change), `images=true`.

**Trace axis:** no flips.

**Pixel axis, fail to pass:** `avm2/graphics_draw_triangles`, `visual/drawing_api/lines_in_open_fill`, `from_shumway/acid/acid-scale`. All three carry `known_failure = true` upstream.

**Pixel axis, pass to fail:**

| comparison | golden | why |
|---|---|---|
| `from_shumway/acid/acid-blend-2` `output.10` | Flash | One channel is 131 off; the limit is 130 with no outliers. The picture as a whole is closer (127760 to 110936). The edge sits 0.1 to 0.5 px from Flash's, in a direction that changes over the picture: the placement of a turned blend layer, not the raster |
| `avm2/bitmapdata_draw_cab_quality` | not established | 240 channels are 1 level off (limit 80 at tolerance 0); before, 80 channels were 32 off. Lead 1 makes it exact |
| `regression/avm2_parent_child_render` | Ruffle's (its `test.toml`) | 961 channels off, limit 400. The golden's edge colours have only the levels of 4 samples (255, 191, 128, 64), so it cannot be a Flash picture |

**Same status, away from Flash by rounding:** `visual/cache_as_bitmap/avm1_color` (`known_failure`): 230 to 1800 channels, all 1 level off (Lead 1).
`avm1/mask_reapply` and `avm2/mask_reapply`: 4 pixels, 1 to 2 levels. `acid-bitmap-fill`, `gradient_radial_same_ratios`, `gradient_issue_9892`: under 0.2% more distance.

**Golden candidates:** none is proven, because no moved row has both a Ruffle golden and a comparable Flash capture. See the oracle requests.

## Which tree

| tree | what was measured there |
|---|---|
| A: `origin/master` of 02:00 UTC + `fanout/w3-pixel-tail` | the offline model, CPU times, the 345 regression tests without pictures, the first LOW gate (275 tests), "switch off = before" (382 pictures) |
| B: A + master's wave 3 (`c7f73917`) + the filter fix below | **all prices in this report**: the headline table, the ledger, the picture table; the second LOW gate |
| C: B + master `2058e7b8` = this branch | fresh builds of 20 rows (headlines, the three losses, four filter rows): same numbers as B |

**The filter fix.** Master's wave 3 crops filter passes to a box measured in `render_webgpu_draw_shape`, which the scan returned before reaching, so a filter cut scanned drawings away. The session's coordinator found it.
`hqs_flush` now calls `filter_ext_note_draw`. Every number of tree B has the fix. Without it, `avm2/bitmapdata_draw_filters` and `avm2/displacement_map_filter_disposed_map` were wrong among the first 89 tests; with it both equal *before*.

## Gates

| gate | tree | result |
|---|---|---|
| Switch off against *before* (merge `0373ac7f`) | A | 382 of 382 HIGH pictures identical |
| HIGH set, switch on against off, same build | B | 284 tests: 262 pictures identical, 123 moved (all in the table below); 2 more moved that have no golden (`regression/avm2_graphics_runtime`, `avm2_timeline_solid`) |
| Traces of those tests, on against off | B | 284 of 284 identical |
| LOW pictures, master's `render_webgpu.c` against mine | A | 275 of 275 tests identical, pictures and traces |
| the same, on a sample: every stroke, font, text, scroll, cache and shape row, each 8th of the rest, the new LOW fixtures | B | 89 of 89 identical |
| Regression suite without pictures | A | 345 of 345 pass. **Not run again on B or C** |
| Regression suite with pictures | B | in the gates above; one new failure, `avm2_parent_child_render` |
| Standing canary list (278 entries on A) | A, B | every entry with pictures is in a HIGH or LOW gate above; the 9 without pictures pass |
| Real-time configurations (`HIGH_SCAN` 0 and 2, LOW, HIGH) | A | the four changed runtime files compile with no new error, SDL stubbed out |
| No-graphics | A | `avm2/graphics_draw_triangles` and `avm1/mask_reapply` build and pass; the new calls are empty there |

Two regression traces fail with and without this patch: `avm2_graphics_runtime` (`grad_mid`) and `avm2_timeline_gradients` (`reflect`). A clean checkout of master `c7f73917` fails them here, and so do master's own CI results for that commit.
Local runs were single tests, but some sweeps on tree A ran 3 or 4 at once, above the briefs' limit of 2. Renders are byte-identical run to run, so the results are not affected.

**The patch** is `git diff origin/master` over the four paths; `w3-pixel-tail` has landed, so it holds only this slot's work. Changes inside `lqs_*` are small: `lqs_fill` sorts by row (same order), and the functions compile at every quality.

## What did not work

- **An unplanned held-out test.** `regression/avm2_timeline_gradients` and `avm2_timeline_stroke_gradient` moved away from their old goldens. Master then replaced those with Flash's pictures, and against these both get closer (33536 to 15286, 21891 to 9002).
- **Exact x (session 29's model):** 19 channels off where the 4x grid has 0.
- **Blending the coverages of two fills one after another:** 163 to 168 off.
- **Treating every gradient as opaque:** the red ball of `3_joystick` vanished, because a see-through highlight replaced it. The gradient's own ramp decides now.
- **Scaling only the alpha of a dynamic bitmap:** it is premultiplied, so its edges came out too bright (`graphics_bitmap_fill`: 5880 outliers). All four channels are scaled now, and that row went from 48 outliers to 7.
- **Rounding instead of flooring on the stage:** it keeps `acid-blend-2` `.10` at 129, but costs `graphics_draw_triangles` 176 levels and `acid-shapes` 43000. Not taken.
- **A finer threshold for halving thick curves:** the present rule is the best one tried.

## Register

- `NO_GO_REGISTER.md`, "Flash-exact HIGH coverage AA": strike it as DONE s32 for fills and strokes. Keep a line for glyphs, which are still unsettled, and one for mask edges (Lead 2).
- Its s31 note, "what is left needs 16-sample coverage", is confirmed: `graphics_draw_triangles` and `acid-scale` pass with it.
- `w3-pixel-tail-report.md`, Lead 1 says that 10/16 against 6/16 rules out exact x. That does not follow: exact x can give it too. The table above is what rules it out.

## New unclaimed leads

1. **Cached objects drawn straight to the stage need the layer's rounding.** An offline test of flooring the alpha everywhere makes `bitmapdata_draw_cab_quality` and `avm1_color` exact (0 off).
   Mechanism: mark the draws under a cacheAsBitmap entry at HIGH as `cab_snap_in_place` marks them at LOW (`tag.c`, `world[11]`), do the same in AVM2, and set `hqs_layer` for them in `hqs_hash_place`.
2. **Mask edges.** `render_webgpu_begin_clip_mask` still fills a 4-sample stencil. It is the likely rest of `acid-mask` (2168 to 3126 outliers) and `acid-clip-2`. It needs a coverage mask in place of a stencil.
3. **Thick round curves** are under one sub-pixel off (`strokes/scale`, 2262 left). Straight strokes are exact. The offset is in the shared `lqs_*` curve code, so it can be studied at LOW.
4. **Vertices for speed.** Drawing the full-coverage inside of a shape as triangles and only its edge as runs would cut the vertex count, which is what the static scene pays for.

## LOCAL ORACLE REQUESTS

A Flash Player 32 capture at HIGH of `regression/avm2_parent_child_render`: its golden is not Flash's, and it decides a new failure.
Also a real-GPU frame-time run of a game built with `-DHIGH_SCAN=2` against the default.

## Every HIGH picture that moved

Reference: F = the golden is a Flash picture (56 from the provenance list, 32 regression rows and `lines_in_open_fill` whose notes name the Flash Player 32 capture). C = a Flash capture exists but shows another moment or scene in several rows, so the distance to the golden is given too; all 30 get closer to it. G = another golden (Ruffle's or not established).
Cells: channels more than 2 off / summed distance. Status: P or F, outliers / limit.

| picture | ref | before | after | golden, for C | graded |
|---|---|---:|---:|---|---|
| avm1/display_object_properties `output` | F | 724 / 10264 | 0 / 362 |  | P 0/0 -> P 0/0 |
| avm1/mask_reapply `output` | F | 0 / 152 | 0 / 236 |  | P 0/0 -> P 0/0 |
| avm2/blend_shader_luma_lighten `output` | F | 2837 / 72729 | 2808 / 71884 |  | P 0/0 -> P 0/0 |
| avm2/displayobject_getbounds_shape `output` | F | 2937 / 301689 | 2194 / 158869 |  | P 3103/3800 -> P 2342/3800 |
| avm2/graphics_bitmap_fill `output` | F | 52 / 2779 | 11 / 962 |  | P 48/60 -> P 7/60 |
| avm2/graphics_bitmaps `output` | F | 719 / 15949 | 361 / 4749 |  | P 174/600 -> P 4/600 |
| avm2/graphics_direct_commands `output` | F | 3852 / 107421 | 1070 / 25052 |  | P 169/300 -> P 0/300 |
| avm2/graphics_draw_triangles `output` | F | 978 / 37564 | 0 / 3 |  | F 978/0 -> P 0/0 |
| avm2/mask_reapply `output` | F | 0 / 152 | 0 / 236 |  | P 0/0 -> P 0/0 |
| from_shumway/3_joystick `output` | F | 7695 / 170115 | 2741 / 86357 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-bitmap-fill `output` | F | 54 / 207356 | 54 / 207568 |  | P 54/54 -> P 54/54 |
| from_shumway/acid/acid-blend-2 `output.10` | F | 3496 / 127760 | 3232 / 110936 |  | P 0/0 -> F 1/0 |
| from_shumway/acid/acid-blend-2 `output.15` | F | 3340 / 114054 | 3053 / 94169 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-blend-2 `output.20` | F | 3601 / 138888 | 3258 / 118110 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-blend-2 `output.26` | F | 3674 / 163941 | 2906 / 142085 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-blend-2 `output.40` | F | 15017 / 336737 | 14737 / 311145 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-clip `output` | F | 3081 / 61255 | 2135 / 31277 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-clip-2 `output` | F | 2475 / 69087 | 2301 / 60118 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-color-2 `output` | F | 1968 / 33543 | 657 / 8787 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-filter-2 `output` | F | 2556 / 27890 | 1388 / 18094 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-mask `output.01` | F | 9336 / 191456 | 3588 / 51310 |  | F 8406/20 -> F 3126/20 |
| from_shumway/acid/acid-mask `output.05` | F | 7964 / 164042 | 2994 / 37640 |  | F 7222/20 -> F 2554/20 |
| from_shumway/acid/acid-mask `output.10` | F | 6692 / 144704 | 2480 / 36324 |  | F 6164/20 -> F 2168/20 |
| from_shumway/acid/acid-morph `output` | F | 2374 / 71894 | 687 / 20886 |  | P 176/2600 -> P 29/2600 |
| from_shumway/acid/acid-shapes `output` | F | 108133 / 2102196 | 29688 / 374246 |  | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-small `output.01` | F | 19767 / 418776 | 12072 / 271200 |  | P 267/3000 -> P 48/3000 |
| from_shumway/acid/acid-small `output.05` | F | 19329 / 379227 | 12666 / 297519 |  | P 201/3000 -> P 177/3000 |
| from_shumway/acid/acid-video `output.01` | F | 20621 / 230548 | 3114 / 87666 |  | P 13/300 -> P 0/300 |
| from_shumway/acid/acid-video `output.10` | F | 21869 / 238578 | 3564 / 87799 |  | P 34/300 -> P 0/300 |
| from_shumway/acid/acid-video `output.20` | F | 20182 / 227506 | 3248 / 87172 |  | P 26/130 -> P 0/130 |
| from_shumway/bitmapbuttons `output` | F | 197 / 23266 | 197 / 23240 |  | F 39/0 -> F 39/0 |
| from_shumway/timeline/Timeline4 `output` | F | 0 / 360 | 0 / 0 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_as2_5 `output.01` | F | 12 / 673 | 0 / 234 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_as2_5 `output.02` | F | 0 / 272 | 0 / 136 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_as2_5 `output.03` | F | 0 / 272 | 0 / 136 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_as2_5 `output.04` | F | 12 / 673 | 0 / 234 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_as2_5 `output.05` | F | 12 / 673 | 0 / 234 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_as2_5 `output.06` | F | 0 / 472 | 0 / 238 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_as2_5 `output.07` | F | 0 / 472 | 0 / 238 |  | P 0/0 -> P 0/0 |
| from_shumway/timeline/timeline_loop `output.02` | F | 544 / 6205 | 312 / 2509 |  | P 24/70 -> P 3/70 |
| import_assets/avm1_imports_avm1 `output` | F | 1503 / 55411 | 876 / 16990 |  | P 6/500 -> P 0/500 |
| regression/avm1_drawapi_stroke_snap `output` | F | 2424 / 89847 | 2244 / 82473 |  | P 2424/2800 -> P 2244/2800 |
| regression/avm1_drawing_stroke_scale `output` | F | 11085 / 394950 | 489 / 15357 |  | P 11085/14000 -> P 489/14000 |
| regression/avm1_hairline_scaled_instances `output` | F | 102 / 2401 | 102 / 2394 |  | P 102/366 -> P 102/366 |
| regression/avm1_lines_in_open_fill `output` | F | 385 / 5828 | 0 / 0 |  | P 385/450 -> P 0/450 |
| regression/avm1_minified_bitmap_timeline_high `output` | F | 0 / 65327 | 0 / 65330 |  | P 303/303 -> P 303/303 |
| regression/avm1_stroke_join_cap_snap `output` | F | 16026 / 562734 | 11328 / 363030 |  | P 16026/17000 -> P 11328/17000 |
| regression/avm1_stroke_noscale_signed `output` | F | 43557 / 1764612 | 6717 / 284967 |  | P 43557/47000 -> P 6717/47000 |
| regression/avm1_stroke_pixel_snap `output` | F | 225 / 5970 | 144 / 6186 |  | P 225/240 -> P 144/240 |
| regression/avm1_stroke_pixel_snap_matrix `output` | F | 10869 / 404643 | 4710 / 138444 |  | P 10869/12000 -> P 4710/12000 |
| regression/avm1_stroke_style_id_order `output` | F | 60 / 2362 | 16 / 661 |  | P 60/60 -> P 45/60 |
| regression/avm1_thick_stroke `output` | F | 3200 / 138322 | 3028 / 126236 |  | P 542/688 -> P 470/688 |
| regression/avm2_bitmap_objects_high `output` | F | 29 / 81722 | 29 / 80787 |  | P 6/6 -> P 6/6 |
| regression/avm2_bitmap_paint_snap `output` | F | 0 / 2857 | 0 / 2013 |  | P 0/0 -> P 0/0 |
| regression/avm2_cubic_split `output` | F | 10526 / 596896 | 10324 / 578426 |  | P 2646/2750 -> P 2530/2750 |
| regression/avm2_drawapi_stroke_snap `output` | F | 2532 / 98589 | 2352 / 91215 |  | P 2532/2950 -> P 2352/2950 |
| regression/avm2_layer_group_alpha_high `output` | F | 4226 / 94219 | 824 / 51808 |  | P 4226/4226 -> P 824/4226 |
| regression/avm2_layer_group_erase_high `output` | F | 3828 / 88086 | 773 / 51897 |  | P 3828/3828 -> P 773/3828 |
| regression/avm2_minified_bitmap_high `output` | F | 855 / 105276 | 330 / 94546 |  | P 855/855 -> P 0/0 |
| regression/avm2_minified_bitmap_timeline_high `output` | F | 0 / 65327 | 0 / 65330 |  | P 303/303 -> P 303/303 |
| regression/avm2_pen_rounding `output` | F | 372 / 23688 | 0 / 312 |  | P 318/318 -> P 0/122 |
| regression/avm2_stroke_curve_scale_s16_w16_k0 `output` | F | 25806 / 3272018 | 5706 / 134698 |  | P 25870/25870 -> P 12/11948 |
| regression/avm2_stroke_curve_scale_s16_w16_k1 `output` | F | 16479 / 1894870 | 5478 / 136219 |  | P 16501/16501 -> P 0/6648 |
| regression/avm2_stroke_curve_scale_s16_w4_k0 `output` | F | 9987 / 888335 | 4740 / 115976 |  | P 10086/10086 -> P 2/2664 |
| regression/avm2_stroke_curve_scale_s16_w4_k1 `output` | F | 5574 / 340728 | 3801 / 97887 |  | P 4445/4448 -> P 0/738 |
| regression/avm2_stroke_curve_scale_s1s4 `output` | F | 17724 / 1068090 | 8484 / 130548 |  | P 18110/18110 -> P 0/2216 |
| regression/avm2_stroke_translucent_round `output` | F | 2257 / 39009 | 1374 / 14170 |  | P 2/2 -> P 0/0 |
| regression/avm2_thick_stroke_paint `output` | F | 3174 / 139980 | 3002 / 127894 |  | P 582/728 -> P 510/728 |
| regression/avm2_tight_quadratics `output` | F | 12270 / 1001826 | 6822 / 185988 |  | P 13371/13371 -> P 0/2064 |
| regression/avm2_timeline_gradients `output` | F | 1084 / 33536 | 744 / 15286 |  | P 1084/1084 -> P 744/1084 |
| regression/avm2_timeline_stroke_gradient `output` | F | 736 / 21891 | 409 / 9002 |  | P 736/736 -> P 409/736 |
| regression/avm2_turned_layers_high `output` | F | 1888 / 48982 | 1508 / 43001 |  | P 2/4 -> P 0/4 |
| regression/avm2_turned_paint `output` | F | 115 / 42788 | 89 / 42189 |  | P 0/0 -> P 0/0 |
| visual/blend_modes/overlay_onto_stage `output` | F | 2260 / 57905 | 468 / 38416 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/avm1_color `output` | F | 0 / 230 | 0 / 1800 |  | F 230/0 -> F 1800/0 |
| visual/cache_as_bitmap/avm2_button_state `output` | F | 513 / 9044 | 0 / 34 |  | P 513/900 -> P 0/900 |
| visual/cache_as_bitmap/cab_mask_triangle `output` | F | 140 / 3074 | 120 / 2824 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/masks `output.01` | F | 1459 / 49195 | 416 / 10967 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/masks `output.02` | F | 1364 / 48079 | 366 / 10593 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/masks `output.03` | F | 1374 / 47146 | 328 / 10197 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/masks `output.04` | F | 1479 / 50605 | 395 / 11064 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/masks `output.05` | F | 1355 / 44706 | 351 / 9741 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/masks `output.06` | F | 910 / 29299 | 68 / 3982 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/masks `output.07` | F | 780 / 25140 | 0 / 2598 |  | P 0/0 -> P 0/0 |
| visual/cache_as_bitmap/scroll_rect_scaled `output` | F | 249 / 7247 | 108 / 1148 |  | P 22/900 -> P 0/900 |
| visual/drawing_api/lines_in_open_fill `output` | F | 385 / 5828 | 0 / 0 |  | F 385/0 -> P 0/0 |
| visual/gradient_issue_9892 `output` | F | 30145 / 387484 | 30146 / 387494 |  | P 959/2329 -> P 959/2329 |
| visual/gradient_radial_same_ratios `output` | F | 34276 / 865396 | 34280 / 865408 |  | P 3425/3860 -> P 3425/3860 |
| visual/simple_shapes/strokes/scale `output` | F | 8130 / 345267 | 2262 / 56733 |  | F 8130/0 -> F 2262/0 |
| from_shumway/acid/acid `output.01` | C | 6515 / 269350 | 3191 / 201880 | 5971 / 176080 -> 2647 / 108610 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.02` | C | 7483 / 297340 | 3183 / 204332 | 6939 / 204070 -> 2639 / 111062 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.03` | C | 7443 / 292598 | 3191 / 202446 | 6899 / 199328 -> 2647 / 109176 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.04` | C | 7209 / 289508 | 3171 / 204386 | 6665 / 196238 -> 2627 / 111116 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.05` | C | 7691 / 297970 | 3173 / 202240 | 7147 / 204700 -> 2629 / 108970 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.06` | C | 7597 / 299904 | 3183 / 204462 | 7053 / 206634 -> 2639 / 111192 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.07` | C | 7703 / 295488 | 3171 / 202314 | 7159 / 202218 -> 2627 / 109044 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.08` | C | 7709 / 293292 | 3203 / 202730 | 7165 / 200022 -> 2659 / 109460 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.09` | C | 7183 / 291830 | 3195 / 204622 | 6639 / 198560 -> 2651 / 111352 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.10` | C | 7665 / 304474 | 3195 / 202504 | 7121 / 211204 -> 2651 / 109234 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.11` | C | 7585 / 297600 | 3199 / 204586 | 7041 / 204330 -> 2655 / 111316 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.12` | C | 7119 / 292950 | 3195 / 204714 | 6575 / 199680 -> 2651 / 111444 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.13` | C | 7683 / 301746 | 3183 / 204736 | 7139 / 208476 -> 2639 / 111466 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.14` | C | 7675 / 299712 | 3183 / 204624 | 7131 / 206442 -> 2639 / 111354 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.15` | C | 7529 / 295862 | 3187 / 204460 | 6985 / 202592 -> 2643 / 111190 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.16` | C | 7931 / 298408 | 3185 / 204464 | 7387 / 205138 -> 2641 / 111194 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.17` | C | 7425 / 293028 | 3185 / 204252 | 6881 / 199758 -> 2641 / 110982 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid `output.18` | C | 7639 / 300642 | 3175 / 204324 | 7095 / 207372 -> 2631 / 111054 | P 198/360 -> P 198/360 |
| from_shumway/acid/acid-child `frame5` | C | 1416 / 157000 | 1992 / 159707 | 1335 / 35186 -> 135 / 2615 | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-child `output` | C | 1653 / 202261 | 2148 / 191937 | 1866 / 78476 -> 27 / 934 | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-gc `output` | C | 20052 / 1894650 | 20202 / 1888362 | 1320 / 43896 -> 0 / 9162 | P 0/0 -> P 0/0 |
| from_shumway/acid/acid-scale `output` | C | 7412 / 757859 | 7278 / 685230 | 4102 / 121293 -> 1638 / 32142 | F 45/0 -> P 0/0 |
| from_shumway/timeline/timeline_loop `output.06` | C | 70129 / 5878861 | 70328 / 5883526 | 937 / 10781 -> 574 / 4596 | P 41/90 -> P 3/90 |
| from_shumway/timeline/timeline_loop `output.07` | C | 69264 / 5820002 | 69384 / 5824564 | 544 / 6205 -> 312 / 2509 | P 24/70 -> P 3/70 |
| from_shumway/timeline/timeline_loop `output.11` | C | 69180 / 5819252 | 69363 / 5822559 | 937 / 10781 -> 574 / 4596 | P 41/90 -> P 3/90 |
| from_shumway/timeline/timeline_loop `output.12` | C | 69264 / 5820002 | 69384 / 5824564 | 544 / 6205 -> 312 / 2509 | P 24/70 -> P 3/70 |
| from_shumway/timeline/timeline_loop `output.15` | C | 38739 / 3211551 | 38950 / 3216866 | 937 / 10781 -> 575 / 4662 | P 41/90 -> P 4/90 |
| from_shumway/timeline/timeline_loop `output.16` | C | 70129 / 5878861 | 70328 / 5883526 | 937 / 10781 -> 574 / 4596 | P 41/90 -> P 3/90 |
| visual/cache_as_bitmap/avm2_button `output` | C | 504 / 65559 | 650 / 65640 | 520 / 15730 -> 274 / 5845 | F 520/0 -> F 274/0 |
| visual/cache_as_bitmap/drawing_api `output` | C | 7964 / 468785 | 7969 / 425039 | 2123 / 63776 -> 0 / 3192 | P 0/0 -> P 0/0 |
| avm2/bitmapdata_draw_cab_quality `output` | G | 80 / 2560 | 0 / 240 |  | P 80/80 -> F 240/80 |
| from_gnash/misc-ming.all/GradientFillTest `fp10__output` | G | 14660 / 173936 | 14660 / 173938 |  | P 37/1070 -> P 37/1070 |
| from_gnash/misc-ming.all/GradientFillTest `fp9__output` | G | 14660 / 173936 | 14660 / 173938 |  | P 37/1070 -> P 37/1070 |
| regression/avm2_parent_child_render `output` | G | 292 / 20628 | 752 / 33769 |  | P 292/400 -> F 961/400 |
