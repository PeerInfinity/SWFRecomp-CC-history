# w1-browser-exact: the whole scene's sub-pixels and exact blending in browser builds

## Verdicts

- **GO, built in and off.** `HIGH_SCENE` and `EXACT_BLEND` are in every browser build that has the "Accurate" edges. `?scene=1` and `?blend=1` turn them on (`SWF_HIGH_SCENE`, `SWF_EXACT_BLEND`); `SCENE_DEFAULT` and `BLEND_DEFAULT` in `edge_switch.js` are the one constant each. "Fast" never has them, whatever the address says.
- **No graded row moves:** render canary on the merged tree (master `f2d065a2`), graded build: 460 of 460 pictures byte-equal, every trace verdict equal.
- **Both off, a browser frame is today's:** 143 of 143 pictures of the 113 tests that can show it are byte-equal to master's browser build (459 of 459 over the whole canary, before the merge); same draws, vertices, bytes and passes. Copies for blended clips are now cut to the clip's box, so 100 clips copy 0.41 M px a frame where master copies 10.4 M.
- **Both on, the picture is the graded one but for the scan itself:** a browser page draws `exact_blend_50` byte-equal to the graded build in the four frames I compared (before the merge); today it has about 48,000 px off there, about 480 of them by more than 3 levels. Of the 68 pictures that are worse than graded today, 36 become equal to it, 30 keep what `HIGH_SCAN=2` does to them (2 to 285 px; in `avm1_text_zones_static` whole text lines, 9,674 px), 2 are one level off by my choice.
- **The price is CPU, not copies.** 50 blended clips: 15 M to 140 M instructions a frame; 300 translucent shapes: 28 M to 169 M. Target copies: **0** in both (master and both off: 17 and 0). Whether a real machine can afford that, the timing has to say.
- **One premise was wrong:** there is no copy of the target per translucent object in a browser build. That code (`over_*`) exists only at `MSAA_SAMPLES` 1, and browser builds draw with 4 samples in both modes.
- **`EXACT_BLEND` alone is cheap on the CPU but buys little:** with the scene off it costs about 1 M instructions a frame at most here, but up to one copy per blended clip.
- **A defect found on the way and fixed:** with the scene on at `HIGH_SCAN=2`, waiting text and script-drawn shapes were laid in the frame of the object that came after them (`avm1_glyph_from_origin_high`, `avm1_child_shapes_high`: 16 and 18 px, up to 239 levels). Graded builds do not take that path.

## New files (none under `SWFRecomp/`, `SWFModernRuntime/` or `ruffle-tests/`)

All in `SWFRecompDocs/plans/session34-fanout-reports/w1-browser-exact/`:

| File | What it is |
|---|---|
| `make_movies.py` | makes the 16 bench movies: `python3 make_movies.py OUTDIR` |
| `scan_bench.py` | the shapes and paths it uses (session 33's `make_bench.py`, unchanged) |
| `counts.py` | draws, vertices, bytes, passes, copies per frame in the four settings |
| `cg.py` | callgrind instructions per frame in the four settings |
| `legs.py` | compares two `render_canary.py` captures and the goldens |

## For the timing on the real GPU

- One build serves all four settings: `?edges=accurate&scene=0&blend=0`, `scene=1&blend=0`, `scene=0&blend=1`, `scene=1&blend=1`; `?edges=fast` as the fifth. The redirect pages pass the parameters on.
- Movies: `exact_translucent_300`, `exact_blend_50` (multiply, screen, layer in turn), `exact_cached_50`, `exact_blend_grad_50` (colours only the GPU knows, so copies remain), `exact_static_blend_50`, and session 33's four `scan_*`. With them N, Snake and Doodle Jump.
- **My recommendation if the timing is close:** decide on `scene=1&blend=1` against `0&0` only. `scene` alone leaves the wrong group order in cached clips of mode LAYER, and `blend` alone keeps the copies.

## The places of `EXACT_BLEND`

Line numbers are master's (`0a73f053`). "Asks" = `exact_blend_on()`, new in `stroke_snap.h`: reads `SWF_EXACT_BLEND` once; 0 when the scan is off.

| Place | Effect | What I did |
|---|---|---|
| `render_webgpu.c` 1362, shader text `CXFORM_OUT` | a colour transform's result is cut to a whole level instead of rounded | both texts are in the build; `create_shader` picks one at the start |
| 1708, `OVER_ON` (and nine places that test it) | translucent paint over a copy of the target, one copy per object | needs `MSAA_SAMPLES` 1, so it is in no browser build. Left as it is |
| 15113, `SCREEN_SHADER` | SCREEN by a shader that reads the backdrop, not by the blend unit | asks; costs one copy per clip |
| 15114, `LAYER_SHADER` | the same for LAYER | asks; the same |
| 15275, shader and pipelines of those modes | | made only when this run wants them |
| 15834, `child_under_copy` | the group below a nested layer, copied for its shader | copies only the layer's box |
| 15880, 15918, 15973, blend modes inside a layer | drawn in a layer of their own instead of ignored | asks; at most 16 a frame in a browser build (`EXACT_LAYERS_MAX`) |
| `tag.c` 5056, `cab_group_note` (AVM1) and `avm2_display.c` 25039 (AVM2) | a cached clip goes through a layer of its own | asks; with the scene on not needed, because the scene averages the clip itself; without it at most 16 a frame. A cached clip in mode LAYER always gets its group: it has a layer either way |
| `tag.c` 20082, `cm_unfold` | a folded ColorMatrix is run as the filter pass it is | asks. **Not bounded:** one filter pass per such object |

`HIGH_SCENE` was a compile-time 0 or 1 with a start setting. Both macros are now 0 (not built in), 1 (on: graded builds) or 2 (built in, off until the setting says 1: browser builds with the scan). No build script had to change; `SWF_EDGE_SWITCH=0` builds have neither.

## Copies: how they are bounded

- **The backdrop is copied when the layer is complete,** and then only its box. That holds with both off too.
- **The composite is drawn with a scissor to the same box.**
- **When the scene knows every pixel of a layer, neither the copy nor the composite is made** (`scn_lay_known`): the CPU's colours are set. Browser builds only.
- **`scn_hold`** (an edge over a colour that only the GPU knows) copies the box of the pixels it holds, at most 16 times a frame.
- One copy for several clips that do not overlap is not possible as things are: all clips share one layer texture, so each is composited before the next is drawn. The two passes per clip are master's.

## Pictures: the 69 rows

- Method: `render_canary.py`, native. "Today" = master with `-DHIGH_SCAN=2 -DHIGH_SCENE=0 -DEXACT_BLEND=0`; "both on" = my tree with `-DHIGH_SCAN=2 -DHIGH_SCENE=2 -DEXACT_BLEND=2` and both settings 1; `SWF_HIGH_SCAN=2` in both.
- On `0a73f053` I found session 33's number again: **69** pictures with more px over 3 levels off than graded. On `f2d065a2` it is **68** (`avm1_thick_stroke` left the list with the new curve steps).
- Px over 3 levels off the golden, summed over the pictures that differ from graded today: graded 94,220, today 110,836.
- **The 39 pictures that still differ from graded with both on, and why.** I ran them again on the same build with `SWF_HIGH_SCAN=1`, the graded way to scan: 36 of the 39 are then byte-equal to graded.
  - 36: `HIGH_SCAN=2` scans a shape in a frame of its own so that the result can be used again when it moves; a tie then falls the other way. Known since session 33 (`w7-scan-memory`), and all of those px are off in today's build too. Five of them (`cache_as_bitmap/masks` 01 to 05) are nearer the golden that way.
  - 3: `cached_groups_high`, `cached_groups_low`, `group_alpha_cab`, one level off. With the scene on a cached clip gets no layer of its own. It would cost two passes per clip.
- **No picture is worse than today's build because of a fault in the two parts.** Four have more px over 3 levels off than today (`away3d_advanced_shallow_water_demo`, `acid-color-0`, `bitmapdata_applyfilter_blur`, `fills_and_lines`); in all four "both on" is byte-equal to the graded build, and all four are quality LOW, one sample, which no browser build draws.

Px off the golden, any / over 3 levels. Last column: what is left with both on.

| Picture | Quality | Graded | Today's browser | Both on | Left |
|---|---|---|---|---|---|
| `regression/avm1_text_zones_static/output` | high | 10601 / 4708 | 18643 / 14114 | 18643 / 14114 | scan |
| `regression/avm1_translucent_bitmap_low/output` | low | 0 / 0 | 21248 / 1792 | 0 / 0 | = graded |
| `regression/cached_groups_high/output` | high | 0 / 0 | 65500 / 1000 | 6500 / 0 | one level |
| `regression/cached_groups_low/output` | low | 0 / 0 | 65500 / 1000 | 1000 / 0 | one level |
| `regression/scene_edges_high/output` | default | 1329 / 14 | 31227 / 654 | 1329 / 14 | = graded |
| `regression/avm1_edittext_rotated_borders/output` | default | 0 / 0 | 522 / 522 | 0 / 0 | = graded |
| `from_shumway/acid/acid-shapes/output` | high | 12 / 12 | 530 / 484 | 297 / 291 | scan |
| `regression/avm1_edittext_rotated_color/output` | default | 0 / 0 | 477 / 454 | 0 / 0 | = graded |
| `regression/avm1_edittext_rotated_glyphs/output` | default | 0 / 0 | 379 / 379 | 0 / 0 | = graded |
| `regression/avm1_clip_backgrounds_high/output` | high | 1378 / 540 | 9503 / 777 | 1378 / 540 | = graded |
| `regression/avm1_edittext_rotated_paragraph/output` | default | 0 / 0 | 233 / 233 | 0 / 0 | = graded |
| `regression/avm1_scrollrect_text_high/output` | high | 2365 / 1615 | 2899 / 1820 | 2365 / 1615 | = graded |
| `regression/avm2_layer_group_alpha_high/output` | high | 3899 / 3 | 22428 / 170 | 3905 / 12 | scan |
| `visual/edittext/edittext_border_transform/output.06` | high | 0 / 0 | 185 / 140 | 0 / 0 | = graded |
| `from_shumway/acid/acid-mask/output.10` | high | 0 / 0 | 308 / 120 | 0 / 0 | = graded |
| `from_shumway/acid/acid-blend-2/output.20` | high | 19774 / 572 | 20199 / 686 | 19781 / 579 | scan |
| `regression/avm1_textfield_layout_v8/output` | high | 507 / 263 | 543 / 355 | 507 / 263 | = graded |
| `visual/edittext/edittext_border_transform/output.04` | high | 0 / 0 | 86 / 86 | 0 / 0 | = graded |
| `from_shumway/acid/acid-blend-2/output.15` | high | 19048 / 419 | 19573 / 504 | 19062 / 434 | scan |
| `visual/edittext/edittext_gutter/output` | high | 0 / 0 | 72 / 72 | 0 / 0 | = graded |
| `from_shumway/acid/acid-blend-2/output.10` | high | 9699 / 335 | 10340 / 395 | 9709 / 345 | scan |
| `visual/edittext/edittext_border_transform/output.05` | high | 0 / 0 | 68 / 56 | 0 / 0 | = graded |
| `from_shumway/acid/acid-blend-2/output.26` | high | 23313 / 747 | 23497 / 792 | 23315 / 751 | scan |
| `from_shumway/acid/acid-child/frame5` | high | 0 / 0 | 57 / 45 | 0 / 0 | = graded |
| `regression/avm2_textline_normal_high/output` | high | 1474 / 429 | 1519 / 474 | 1519 / 474 | scan |
| `from_shumway/acid/acid-mask/output.05` | high | 16 / 16 | 344 / 60 | 16 / 16 | = graded |
| `regression/avm2_text_high/output` | high | 15 / 3 | 497 / 37 | 49 / 37 | scan |
| `visual/edittext/edittext_device_transform_negative/output` | high | 5 / 5 | 38 / 38 | 5 / 5 | = graded |
| `from_shumway/3_joystick/output` | high | 43732 / 480 | 44402 / 504 | 43732 / 480 | = graded |
| `regression/avm2_cubic_split/output` | high | 22 / 22 | 46 / 46 | 46 / 46 | scan |
| `regression/text_curved_mask_high/output` | high | 3 / 3 | 26566 / 26 | 3 / 3 | = graded |
| `regression/avm2_thick_curve_paint/output` | high | 215 / 215 | 238 / 238 | 238 / 238 | scan |
| `from_shumway/acid/acid-mask/output.01` | high | 0 / 0 | 240 / 20 | 0 / 0 | = graded |
| `regression/avm2_tight_quadratics/output` | high | 14 / 14 | 33 / 33 | 33 / 33 | scan |
| `from_shumway/acid/acid-small/output.05` | high | 3490 / 3382 | 3509 / 3400 | 3509 / 3400 | scan |
| `regression/avm2_curve_split/output` | high | 12 / 12 | 30 / 30 | 30 / 30 | scan |
| `from_shumway/acid/acid-blend-2/output.40` | high | 31995 / 4499 | 32074 / 4515 | 31997 / 4501 | scan |
| `avm2/edittext_autosize_height_dynamic/output` | high | 0 / 0 | 14 / 14 | 0 / 0 | = graded |
| `from_shumway/acid/acid-scale/output` | high | 35 / 35 | 51 / 47 | 45 / 45 | scan |
| `regression/avm2_thick_stroke_paint/output` | high | 0 / 0 | 12 / 12 | 12 / 12 | scan |
| `regression/avm2_advanced_text/output` | high | 1584 / 196 | 1595 / 207 | 1595 / 207 | scan |
| `import_assets/avm1_imports_avm1/output` | high | 0 / 0 | 97 / 10 | 10 / 10 | scan |
| `from_shumway/acid/acid-child/output` | high | 0 / 0 | 18 / 9 | 0 / 0 | = graded |
| `visual/edittext/edittext_border_filters/output` | high | 0 / 0 | 16 / 9 | 0 / 0 | = graded |
| `regression/avm1_stroke_pixel_snap_matrix/output` | default | 0 / 0 | 10 / 8 | 0 / 0 | = graded |
| `regression/avm2_child_shapes_high/output` | high | 8 / 0 | 1538 / 6 | 10 / 2 | scan |
| `avm2/edittext_autosize_align/output` | high | 0 / 0 | 6 / 6 | 0 / 0 | = graded |
| `avm2/displayobject_getbounds_shape/output` | high | 15 / 15 | 20 / 20 | 20 / 20 | scan |
| `from_shumway/acid/acid-small/output.01` | high | 3367 / 3271 | 3372 / 3276 | 3372 / 3276 | scan |
| `regression/avm1_edittext_wordwrap_render/output` | default | 0 / 0 | 5 / 5 | 0 / 0 | = graded |
| `regression/avm1_child_shapes_high/output` | high | 8 / 0 | 1536 / 4 | 8 / 0 | = graded |
| `from_shumway/acid/acid-morph/output` | high | 40 / 0 | 43 / 3 | 43 / 3 | scan |
| `regression/avm1_edittext_placed_cxform/output` | default | 0 / 0 | 3 / 3 | 0 / 0 | = graded |
| `regression/avm1_edittext_scaled_glyphs/output` | default | 0 / 0 | 3 / 3 | 0 / 0 | = graded |
| `regression/avm2_turned_text/output` | high | 7248 / 239 | 7263 / 241 | 7248 / 240 | scan |
| `from_shumway/acid/acid-clip/output` | high | 257 / 104 | 265 / 106 | 263 / 106 | scan |
| `avm1/edittext_stylesheet/output` | high | 0 / 0 | 2 / 2 | 0 / 0 | = graded |
| `from_shumway/timeline/timeline_loop/output.06` | high | 0 / 0 | 2 / 2 | 2 / 2 | scan |
| `from_shumway/timeline/timeline_loop/output.11` | high | 0 / 0 | 2 / 2 | 2 / 2 | scan |
| `from_shumway/timeline/timeline_loop/output.15` | high | 0 / 0 | 2 / 2 | 2 / 2 | scan |
| `from_shumway/timeline/timeline_loop/output.16` | high | 0 / 0 | 2 / 2 | 2 / 2 | scan |
| `regression/avm1_stroke_turned_curves/output` | high | 0 / 0 | 2 / 2 | 0 / 0 | = graded |
| `visual/simple_shapes/strokes/scale/output` | high | 0 / 0 | 2 / 2 | 2 / 2 | scan |
| `regression/avm2_turned_more_high/output` | high | 12364 / 131 | 13327 / 132 | 12364 / 131 | = graded |
| `regression/avm1_clip_blends_high/output` | high | 1205 / 0 | 2162 / 1 | 1205 / 0 | = graded |
| `visual/edittext/edittext_selection_font_size/output` | high | 0 / 0 | 78 / 1 | 0 / 0 | = graded |
| `text/br_at_start/output` | high | 0 / 0 | 1 / 1 | 0 / 0 | = graded |
| `visual/layout/line_vertical_align/output` | high | 0 / 0 | 1 / 1 | 0 / 0 | = graded |

Also different from graded with both on, though not worse today: `group_alpha_cab` (0 / 0, today 8800 / 0, both on 1600 / 0), `acid-filter-2` (138 / 0, 0 / 0 today and with both on) and `cache_as_bitmap/masks` 01 to 05 (scan).

One part alone (14 tests, before the merge): `scene=1` gives nearly all of it (`acid-blend-2`, `avm1_clip_blends_high`, the group rows), `blend=1` corrects groups and cached clips.

## Cost

Instructions: callgrind, whole process with Dawn's null backend, mean of the 11 frames from the fourth on, in millions. Compare the settings, not the sums. The other columns are per frame. Merged tree and master `f2d065a2`; `SWF_PARTIAL_UPLOAD=1`, as in the browser. Vertices of the scene are instanced rectangles, 6 each.

| Movie | Setting | M instr. | Draws | Vertices | KB written | Passes | Copies | k px copied |
|---|---|---|---|---|---|---|---|---|
| `exact_translucent_300` | master | 28.0 | 300 | 7342 | 685 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | both off | 28.0 | 300 | 7342 | 685 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | `scene=1` | 168.7 | 301 | 560335 | 2126 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | `blend=1` | 28.0 | 300 | 7342 | 685 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | both on | 168.7 | 301 | 560335 | 2126 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | Fast | 22.2 | 300 | 192750 | 2098 | 1 | 0.0 | 0.0 |
| `exact_blend_50` | master | 15.4 | 170 | 3701 | 249 | 101 | 17.0 | 5222.4 |
| `exact_blend_50` | both off | 15.4 | 170 | 3701 | 249 | 101 | 17.0 | 203.3 |
| `exact_blend_50` | `scene=1` | 139.9 | 221 | 498488 | 1457 | 101 | 0.0 | 0.0 |
| `exact_blend_50` | `blend=1` | 15.6 | 170 | 3701 | 249 | 101 | 50.0 | 408.9 |
| `exact_blend_50` | both on | 140.0 | 221 | 498488 | 1457 | 101 | 0.0 | 0.0 |
| `exact_blend_50` | Fast | 17.6 | 170 | 95490 | 813 | 101 | 17.0 | 155.3 |
| `exact_blend_grad_50` | master | 15.4 | 170 | 4385 | 246 | 101 | 17.0 | 5222.4 |
| `exact_blend_grad_50` | both off | 15.4 | 170 | 4385 | 246 | 101 | 17.0 | 203.3 |
| `exact_blend_grad_50` | `scene=1` | 118.6 | 262 | 256409 | 903 | 101 | 15.7 | 184.1 |
| `exact_blend_grad_50` | `blend=1` | 15.6 | 170 | 4385 | 246 | 101 | 50.0 | 408.9 |
| `exact_blend_grad_50` | both on | 119.1 | 262 | 256409 | 903 | 101 | 47.0 | 379.7 |
| `exact_blend_grad_50` | Fast | 17.6 | 170 | 95490 | 813 | 101 | 17.0 | 155.3 |
| `exact_static_blend_50` | master | 9.0 | 170 | 3702 | 0 | 101 | 17.0 | 5222.4 |
| `exact_static_blend_50` | both off | 9.1 | 170 | 3702 | 0 | 101 | 17.0 | 113.5 |
| `exact_static_blend_50` | `scene=1` | 133.2 | 221 | 504348 | 0 | 101 | 0.0 | 0.0 |
| `exact_static_blend_50` | `blend=1` | 9.3 | 170 | 3702 | 0 | 101 | 50.0 | 319.8 |
| `exact_static_blend_50` | both on | 133.2 | 221 | 504348 | 0 | 101 | 0.0 | 0.0 |
| `exact_static_blend_50` | Fast | 17.4 | 170 | 95490 | 0 | 101 | 17.0 | 111.9 |
| `exact_cached_50` | master | 24.5 | 120 | 3397 | 246 | 1 | 0.0 | 0.0 |
| `exact_cached_50` | both off | 24.5 | 120 | 3397 | 246 | 1 | 0.0 | 0.0 |
| `exact_cached_50` | `scene=1` | 92.6 | 121 | 179783 | 705 | 1 | 0.0 | 0.0 |
| `exact_cached_50` | `blend=1` | 25.6 | 136 | 3493 | 246 | 33 | 16.0 | 130.5 |
| `exact_cached_50` | both on | 92.6 | 121 | 179783 | 705 | 1 | 0.0 | 0.0 |
| `exact_cached_50` | Fast | 12.7 | 120 | 95190 | 810 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | master | 29.2 | 300 | 5293 | 674 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | both off | 29.2 | 300 | 5293 | 674 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | `scene=1` | 90.7 | 301 | 124868 | 986 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | `blend=1` | 29.2 | 300 | 5293 | 674 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | both on | 90.7 | 301 | 124868 | 986 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | Fast | 23.2 | 300 | 195900 | 2150 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | master | 29.3 | 300 | 7850 | 743 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | both off | 29.4 | 300 | 7850 | 743 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | `scene=1` | 83.5 | 444 | 13746 | 758 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | `blend=1` | 29.4 | 300 | 7850 | 743 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | both on | 83.5 | 444 | 13746 | 758 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | Fast | 23.2 | 300 | 195900 | 2150 | 1 | 0.0 | 0.0 |
| `scan_text_20` | master | 15.1 | 20 | 2419 | 191 | 1 | 0.0 | 0.0 |
| `scan_text_20` | both off | 15.1 | 20 | 2419 | 191 | 1 | 0.0 | 0.0 |
| `scan_text_20` | `scene=1` | 25.5 | 21 | 14917 | 224 | 1 | 0.0 | 0.0 |
| `scan_text_20` | `blend=1` | 15.1 | 20 | 2419 | 191 | 1 | 0.0 | 0.0 |
| `scan_text_20` | both on | 25.5 | 21 | 14917 | 224 | 1 | 0.0 | 0.0 |
| `scan_text_20` | Fast | 0.7 | 480 | 30063 | 30 | 1 | 0.0 | 0.0 |
| `scan_static_20` | master | 0.2 | 20 | 1302 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | both off | 0.2 | 20 | 1302 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | `scene=1` | 21.2 | 21 | 29718 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | `blend=1` | 0.2 | 20 | 1302 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | both on | 21.2 | 21 | 29718 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | Fast | 3.3 | 20 | 26988 | 0 | 1 | 0.0 | 0.0 |
| `exact_blend_12` | master | not run | 56 | 1887 | 63 | 25 | 4.0 | 1228.8 |
| `exact_blend_12` | both off | not run | 56 | 1887 | 63 | 25 | 4.0 | 44.5 |
| `exact_blend_12` | `scene=1` | not run | 69 | 130575 | 318 | 25 | 0.0 | 0.0 |
| `exact_blend_12` | `blend=1` | not run | 56 | 1887 | 63 | 25 | 12.0 | 93.8 |
| `exact_blend_12` | both on | not run | 69 | 130575 | 318 | 25 | 0.0 | 0.0 |
| `exact_blend_12` | Fast | not run | 56 | 41631 | 194 | 25 | 4.0 | 35.1 |
| `exact_blend_100` | master | not run | 320 | 6088 | 490 | 201 | 34.0 | 10444.8 |
| `exact_blend_100` | both off | not run | 320 | 6088 | 490 | 201 | 34.0 | 409.5 |
| `exact_blend_100` | `scene=1` | not run | 421 | 1033763 | 3088 | 201 | 0.0 | 0.0 |
| `exact_blend_100` | `blend=1` | not run | 320 | 6088 | 490 | 201 | 100.0 | 819.1 |
| `exact_blend_100` | both on | not run | 421 | 1033763 | 3088 | 201 | 0.0 | 0.0 |
| `exact_blend_100` | Fast | not run | 320 | 164352 | 1619 | 201 | 34.0 | 311.5 |
| `exact_translucent_600` | master | not run | 600 | 14723 | 1370 | 1 | 0.0 | 0.0 |
| `exact_translucent_600` | both off | not run | 600 | 14723 | 1370 | 1 | 0.0 | 0.0 |
| `exact_translucent_600` | `scene=1` | not run | 601 | 873629 | 3607 | 1 | 0.0 | 0.0 |
| `exact_translucent_600` | `blend=1` | not run | 600 | 14723 | 1370 | 1 | 0.0 | 0.0 |
| `exact_translucent_600` | both on | not run | 601 | 873629 | 3607 | 1 | 0.0 | 0.0 |
| `exact_translucent_600` | Fast | not run | 600 | 385500 | 4132 | 1 | 0.0 | 0.0 |

- **Both off = master** in every column but the copied px, which are 26 times fewer for blended clips.
- **What the scene costs is the CPU's own picture:** every painted px is painted again on the CPU, and what the GPU has wrong is sent as rectangles (up to 1.4 MB a frame more for the 300 shapes, 1.2 MB for the 50 clips).
- **I made that cheaper.** Same movies, before and after, both on: `exact_blend_50` 252 to 140 M, `exact_translucent_300` 205 to 169 M, `exact_cached_50` 124 to 93 M. The rules are the same (graded pictures byte-equal): a blend is looked up instead of computed again, neighbours of one colour are done once, a cached clip is laid by runs.
- **A picture that stands still costs as much as one that moves** (`scan_static_20` 0.2 to 21 M, `exact_static_blend_50` 9 to 133 M). See "Not finished".
- Not timed. I used the software GPU for pictures only.

## `EXACT_BLEND` in "Fast"

- As delivered it does nothing there: with the scan off `exact_blend_on()` is 0. The page in "Fast" with `scene=1&blend=1` in the address draws every captured frame byte-equal to master's "Fast"; so did the 15 pictures at HIGH that finished natively (one of `acid-blend-2` ran into its time limit on master).
- **What it would do** (`-DEXACT_BLEND=1`, `SWF_HIGH_SCAN=0`, 14 tests): it changes 4 pictures at HIGH, all nearer the golden: `cached_groups_high` 65,500 to 6,000 px off, `avm2_layer_group_alpha_high` 27,392 to 13,273, `group_alpha_cab` and its AVM2 twin 8,800 to 1,600. Translucent paint is not touched. `avm1_clip_blends_high` ran into its time limit in that leg: no result.
- It would cost 50 copies instead of 17 for `exact_blend_50`, and 101 passes instead of 1 for `exact_cached_50`.

## Size and memory

| | Master | This patch | Added |
|---|---|---|---|
| `exact_blend_50.wasm` | 3,497,805 (gzip 1,095,664) | 3,535,213 (gzip 1,111,572) | 37.4 KB (15.9 KB) |
| `three_boxes.wasm` | 2,804,064 (gzip 932,017) | 2,841,459 (gzip 946,809) | 37.4 KB (14.8 KB) |

- **GPU:** 5.16 MB of buffers and 22.33 MB of textures at `exact_blend_50` in all four settings and in "Fast".
- **Heap:** 307.25 MB in all settings (its start size). Inside it the scene needs about 3 MB for `scan_static_20`, 8 MB for `exact_blend_50` and 12 to 13 MB for `exact_translucent_300` (resident size of the native process). `EXACT_BLEND` needs nothing measurable.

## Checks

| Check | Result |
|---|---|
| Graded build against master, render canary (397 tests, 232 of them `regression/`) on the merged tree | 460 of 460 pictures equal, all verdicts equal. `avm2_layer_group_alpha_transparency` first failed to compile from a half-written generated folder of an earlier run of mine; with `--recompile` it passes |
| Both off against master's browser defines | 143 of 143 on the merged tree (113 tests); 459 of 459 before the merge |
| Browser, headless, no GPU errors | four settings and "Fast"; both off and "Fast" byte-equal to master's pages |
| Links | `build_test.sh graphics/three_boxes wasm --graphics`, `build_wasm_avm2.sh` (with `avm2_group_alpha_cab`), child probe with `avm1_parent_child_render`: all build |

- The child probe stopped with status 1 for `avm2_child_shapes_high` and no message; I did not look into it, and did not try it on master.
- Not run: the full suites (CI), games, and any page on a real GPU.
- Corpus: upstream Ruffle master as downloaded on 2026-12-26; the download log names no SHA.

## EXPECTED-FLIP LEDGER

- **Trace: none.**
- **Pixels: none.** Graded builds have both parts as before.
- **Grade with** `mode=graphics`. The patch touches AVM2 runtime code (`avm2_display.c`), so `categories=full`.
- `SWF_EXACT_BLEND=0` in a native run now turns off all of exact blending, not only the copies at LOW.

## Not finished

- **Still scenes.** The scene is built again each frame. If a frame's draws are the same as the last one's, its rectangles could be sent again. Mechanism: hash each `scn_before` / `scn_after` / layer event, keep the events of the frame, and compute only from the first one that differs.
- **`cm_unfold` has no limit.** With `blend=1` each object with a folded ColorMatrix is a filter pass. If a game shows it, let it ask `exact_layer_room()`.
- **More than 16 exact layers in a frame** fall back to today's drawing. The limit is a guess, not measured.

## New unclaimed leads

- **`avm1_text_zones_static` in today's browser build:** 9,488 px more than 3 levels off graded; some text lines stand one px lower. Not from this patch. Text scanned in the frame of its first run (`hqs_text_flush`, `hqt_phase_key`) is where I would look.
- `scn_paint_item` walks the empty inside of an outline px by px. Skipping four at a time saved 12 % of `scan_static_20` and 1 % of `exact_translucent_300`; I left it out.

## For the state documents

- `graphics-fanout-playbook.md`, "Browser builds": `HIGH_SCENE` and `EXACT_BLEND` are in, off; `?scene=1&blend=1`, `SCENE_DEFAULT` and `BLEND_DEFAULT` in `edge_switch.js`. `PROJECT_STATE.md` item 5 likewise.

## LOCAL ORACLE REQUESTS

None. The timing above is the only thing asked for.
