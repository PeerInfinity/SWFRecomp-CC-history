# Session 33: landing ledger

Baseline: trace 5,397 rows = 5,237 pass / 86 ruffle_matched / 74 output_mismatch; pictures 795 = 711 pass / 71 fail / 13 others. Code `d69e2afb5`.

| # | slot | commit | trace flips expected | picture flips expected | numbers that move |
|---|---|---|---|---|---|
| 1 | w1-pixel-tail | `fdecd7f87` (merged by accident, see below) | new `regression/cached_button_low` | the same row, new, pass | `avm2_turned_vary_low` by 1 px |
| 2 | w1-high-loaded-fills | `60b0a690e` | new, pass: `regression/avm{1,2}_child_shapes_{high,low}` | the same four, new, pass (goldens Flash LNX, budgets 3574, 342, 3288, 165) | `avm2_parent_child_render` 914 to 744 (limit 1000 to 800), `avm1_imports_avm1` |
| 3 | w1-trace-small + coordinator's extension | `b45faa5e3` | new, pass: `regression/avm1_root_goto_enterframe`, `avm1_root_nav_handler`, `avm1_root_nav_past_end`, `avm1_sprite_nav_past_end`, `avm1_sprite_nav_past_end_prev`; other flips: the ledger in its report | none | |
| 4 | w1-translucent | `b016b71bd` | new `regression/avm2_draw_translucent_gradient` | pass: `visual/filters/color_matrix`; `avm1/bitmapdata_applyfilter_colormatrix` against its new golden; the new row | the table in its report |
| 5 | w1-turned-gradients | `53fc8a94a` (budget `4d7166fe6`) | new `regression/avm{1,2}_turned_gradient_ties` | pass: `avm1/movieclip_begin_gradient_fill`, `avm1/movieclip_line_gradient_style`, the 2 new rows | `avm2_draw_translucent_gradient` 59 to 44 |
| 6 | w1-high-curves | `3a8fbcfd0` | new `regression/lowq_wide_joins_probe`, `avm1_stroke_turned_curves`, `avm1_stroke_turned_hinting` | pass: `visual/simple_shapes/strokes/scale`, `from_shumway/acid/acid-blend-2` #10, `visual/cache_as_bitmap/avm2_button`, the 3 new rows | 97 pictures, all closer |
| 7 | w1-high-masks | `a921213d9` | new `regression/avm{1,2}_mask_edges_high` | the 2 new rows, pass | with #6: `acid-mask` 01 40 over (limit 20), still fails; `acid-clip-2` within 1 |
| 8 | browser-loaded-clicks, branch 1 (loaded movies) | `f01e785ea` | new `regression/avm1_loaded_movie_{input,keys,outer_goto}` | none | |
| 9 | browser-loaded-clicks, branch 2 (bare properties in `tellTarget`) | `d57c4b43f` | new `regression/avm1_clip_state_reads` | none | reaches every AVM1 row that writes a bare property; a moved AVM1 trace row is first suspected here |
| 10 | w1-text-rows | `62f86f0c2` | none | pass: `text/style_changes_in_html` (new golden); 8 `air` pictures of `visual/edittext/edittext_selection_color`, missing before | `visual/definefont4` 15,975 to 3,474; `from_shumway/captions` 6,528 to 8,820 until its swap |
| 11 | w1-stage3d | `62c45e3ef` | none | `avm2/stage3d_raytrace` pass | table in its report; `avm2/stage3d_ignore_sampler_override` sits exactly on its limit (1,935) |
| 12 | w1-pixel-tail, second delivery | `7e439eec3` | new `regression/cached_disc_low`, `lowq_twip_round`, `lowq_avm2_twip_round` | the 3 new rows pass; **pass to fail: `visual/filters/displacement_map_scales_with_screen`** (2,609; 0 from Flash LNX, golden swap asked for) | `visual/filters/blur_size_grows` 45 to 27 |
| 13 | w1-frame-loop | `acd6e697e` | none | none | instructions only; `MovieClip` name, parent, depth, display_obj read-only from here on |
| | coordinator | `0b350c182` | none | none | browser only: the first Stage3D readback gave up after 3 s without a word |
| 14 | w1-high-text | `a02a2584e` | new `regression/avm2_text_high` | the new row passes (4,136, its limit); `avm2_turned_text` passes on limits cut from 5,700 to 3 and from 150 to 0; no other flips | about 100 HIGH pictures move, nearly all closer; lists in its report. `3_joystick` +1,264 and `blend_shader_luma_lighten` +322 in summed distance |
| 15 | w2-gradient-spread | `86167da26` | new `regression/avm2_gradient_spread_ties`, `avm2_gradient_wide_ties` (traces) | the 2 new rows pass; no other flips | `gradients/gradients`, `blend_modes/add`, `subtract` to 0; small moves in its table. Follow-up asked for: radial scale in `draw` |
| 16 | w2-arc-joins | `e89027e44` | new `regression/avm2_arc_joins_high`, `avm2_arc_joins_low`, `avm1_turned_widths_high` | the 3 new rows pass; no other flips | 17 limits lowered, ten to 0; `acid-shapes` 687 to 563, `graphics_direct_commands` 162 to 122 |
| 17 | w2-gradient-spread, second delivery | `5a43aa968` | new `regression/avm2_gradient_radial_spread`: **output_mismatch in both modes** (30 of 36,864 pixels, focal ramps with reflect and repeat; third delivery asked for) | none | `lowq_gradient_orient_probe` 139 to 4; list in its report. `acid-color-0` +203 and `3_joystick` +9 in summed distance |
| 18 | w2-definefont4 | `c373b97fa` | none | none | `visual/definefont4` 3,474 to 24 |
| 19 | w1-gpu-uploads | `241729ad5` | none | none | none: 26 graphics rows and 8 no-graphics rows as before. More than 128 bitmaps in a frame are now all drawn |
| 20 | coordinator: selection box and letters are one shape at HIGH | `cfe44c85a` | none | **gives back** the 16 pictures of `visual/edittext/edittext_selection_color` that landing 14 lost | none |
| 21 | w2-gradient-spread, third delivery | `113df143b` | `regression/avm2_gradient_radial_spread` fail to pass (it is new since #4); new `regression/avm2_gradient_focal_steps`: **output_mismatch in both modes** (1 of 81,920 pixels, kept: it alone covers `draw` placement at LOW) | none | `displacement_map` 56 to 54 outliers, `avm2_draw_translucent_gradient` 44 to 14 channels |
| 22 | w2-stage3d-tail | `046472452` | new `regression/avm2_draw_blurred_brush`, `regression/avm2_system_memory_getters`, both pass | the first of them passes (0 off); no other flips | `avm2/bitmapdata_draw` 503 to 480 and 4,663 to 2,645, `bitmapdata_drawwithquality` 2,917 to 2,034, `acid-bitmapData-draw` to 0, `acid-bitmap-draw_quality_high` 32,475 to 1,490, shallow water 3,866 to 3,082; **away from its golden:** `avm2/stage3d_bitmap` 177 to 1,320 (failed before; the golden is Ruffle's). Merged by hand with #21 in `grad_color` and `bd_draw` |
| 23 | w2-clip-tables | `4568598b5` | none | none | none: its 15 headline rows as before, in both modes (the picture row in graphics only) |
| 24 | coordinator: `targetPath()` wrote into a 17-byte buffer (found by w2-clip-tables' AddressSanitizer run) | `4250a33db` | none | none | none. Fixture `avm1_target_path_long` waits: Flash also resolves `eval("_level0.a.b")` inside a function, which we refuse |
| 25 | w1-avm2-ops | `dc42ae19b` | none | none | none. Landed for its speed on a real GPU: Seedling 11.8 to 10.3 ms, Robot Wants Kitty 13.3 to 10.5 ms per frame (`gpu-timing-2026-12-25/`). Its price: clang does up to 12 % more work on the generated C |
| 26 | w1-high-scan-cost, second delivery | `d0c6c6be5` | none | none | none in its 19 rows. The HIGH scan runs in the fragment shader, in bands of rows; real-GPU timing still open |
| 27 | coordinator: `_levelN` paths inside a function | `905936003` | new `regression/avm1_target_path_long` passes | none | - |
| 28 | w3-blend-levels, with two rules from its captures: a paint in a layer is `c * (a + 1) >> 8`; AVM1 `draw` with a null matrix returns -4 | `7bd84834b` | new `regression/avm1_draw_blend_modes`: **output_mismatch** (34 lines, a clip as source; for `w3-draw-text`) | new `blend_levels`, `blend_levels_high` (0 off Flash) and `text_curved_mask_high` (tolerance 1, 1,334 allowed) pass | `acid-blend` 43 to 53 outliers, `avm2_layer_group_alpha_high` 474 to 369, `_erase_high` 458 to 408, `blend_modes/{darken,invert}` to 0 |
| 29 | w3-scaled-window | `abcd77ed4` | two new rows pass | new `lowq_scaled_strokes` and `lowq_scaled_strokes_1_5x` pass (321 and 414 allowed) | `filters/blur_scales_with_screen` 73,025 to 59,171, now Flash's picture within its tolerance; the golden is Ruffle's (Linux evidence only) |
| 30 | w3-morph-scan | `ce8346f2b` | ten new rows pass | new `avm1_morph_ties_high` passes; `visual/cache_as_bitmap/morph` stays green by a golden swap (Linux = Windows) | `avm1_child_shapes_*` 966 to 492 and 342 to 294, `avm2_child_shapes_*` 484 to 10 and 165 to 117, `avm2_morph` and `morph_test1` to 0. The other nine new pictures are not graded: Flash places the points at ratios 1/3 and 1/2 differently (SECOND asked for) |
| 31 | w3-xml-enumerable, second delivery | `5c11161ae` | **`avm2/xml_property_is_enumerable` fail to pass**; new `avm2_xml_property_queries` passes | none | - |
| 32 | w3-xml-enumerable, third delivery | `3b98f0ce9` | new `avm2_xml_default_ns_names` passes | none | - |
| 33 | w3-fill-paints | `fb8712707` | twelve new rows pass; the four new `*_translucent_bitmap_*`: **output_mismatch** (12 lines each, golden = Flash; SECOND asked for) | **`from_shumway/bitmapbuttons` fail to pass** | `pixelbender_dithering` 27 to 26 |
| 34 | approved goldens (coordinator) | `20a9d325c` | gnash `argstest-v6`, `-v7`, `KeyEventOrder`, `DefineTextTest` to pass | to pass, each with a `flash_fixes` golden: `avm2/loader_events`, `from_shumway/` `MaskTest-2`, `captions`, `hardwrap`, `stylesheet`, `flash_text_TextField`, `visual/filters/` `displacement_map`, `drop_shadow`, `blur` `_scales_with_screen`, `visual/fonts/` `device-font`, `font_lookup_as3` | - |
| 35 | w1-clip-masks | `2ed752dc9` | six new rows pass | the six, new, pass (goldens Flash LNX; `avm1_scrollrect_made_clips` confirmed by a capture of 2026-12-25) | see its report |
| 36 | w3-morph-scan, second delivery | `71ee370c3` | `avm2_morph` stays pass with Flash's trace | nine morph fixtures get a picture, new, pass | `avm1_child_shapes_low` 294 to 222, `avm2_child_shapes_low` 117 to 45 |
| 37 | w3-draw-text | `3646b3cf2` | **`regression/avm1_draw_blend_modes` fail to pass**; new `avm1_draw_text`, `avm2_draw_text` pass | the two new ones pass | `away3d_advanced_shallow_water_demo` 3,082 to 2,547 |
| 38 | w2-loaded-spawn | `e56e29afd` | new `avm1_loaded_movie_spawn` passes | none | - |
| 39 | w3-delete-property | `df075de6c` | none | none | speed: 3 to 100 times fewer instructions at 3,200 properties or clips |
| 40 | w3-place-memory | `d0f9ae27c` | none | none | memory: `place_1600` flat at 94 MB instead of 29 MB more per frame |
| 41 | w2-enterframe-goto | `6167daff9` | new `avm1_enterframe_handler_goto`, `avm1_loaded_holder_enterframe_order` pass | none | - |
| 42 | w3-fill-paints, second delivery | `3bb72c77c` | **`regression/avm{1,2}_translucent_bitmap_{high,low}` fail to pass**; new `avm{1,2}_bitmap_above_alpha`, `avm{1,2}_invisible_paint_{high,low}` pass | the 16 fixtures and the four `invisible_paint` get Flash's pictures, new, pass | many bitmap rows at HIGH nearer to Flash, table in its report. With a rule found while landing (only the place of a morph's bitmap is rounded), `avm{1,2}_morph_paints_*` go from 11,546, 11,545, 2 and 2 to 0 over 2 levels |
| 43 | w4-scene-subpixels | `851fc30fc` | none | **`acid-mask` 01 and 10 fail to pass, `cache_as_bitmap/edittext_selection` 02 fail to pass**; `regression/avm{1,2}_edittext_placed_cxform` pass to **fail** (Ruffle exporter goldens; Flash's are captured, SECOND asked for) | 133 pictures at HIGH, mostly nearer; `acid-shapes` 709 to 36, `acid-video` 60,000 to about 100 |
| 44 | w1-clip-masks, second delivery | `d10ed48d9` | six new rows pass | four new pictures pass | - |
| 45 | w2-loaded-spawn, second delivery | `d9f4da8b2` | new `avm1_loaded_movie_spawn_deep` passes | the same row, new, pass | - |
| 46 | w2-definefont4, fourth delivery | `8db0a63b1` | four new `avm2_textline_*` rows pass | the four, new, pass; `visual/definefont4` stays red (24 to 21) | - |
| 47 | w4-scan-gradients | `b0b826f6c` | none | none (speed only: 300 gradient shapes 88.9 to 27.2 M instructions a frame at `HIGH_SCAN=2`) | - |
| 48 | w4-enlarged-bitmap | `40b8be441` | eleven new rows pass | the eleven, new, pass; `visual/define_bits_lossless2_rgb15` to 0 | bitmap rows at HIGH nearer: `avm2_turned_bitmap_high` 445 to 0, `acid-bitmap-fill` 54 to 0, `avm2/bitmap_pixelsnapping` (ignored) 5,727 to 4,233. 74 graphics rows run, 36 of 37 in no-graphics; `avm2/bitmapdata_accuracy` hit the local 300 s compile limit in both modes, CI is its check |
| 49 | w2-definefont4, fifth and sixth deliveries | `6cd9c8de8` | new `avm2_textline_cff_layer`, `avm2_textline_cff_steps` pass | the two, new, pass (379 and 1,124 at tolerance 2); no other moves | - |
| 50 | w2-enterframe-goto, second delivery | `43ac468ba` | new `avm1_loaded_goto_in_queue` passes; new `avm1_loaded_clips_order`: **output_mismatch** in both modes (62 of 64 lines; Flash runs the newest load first; THIRD asked for) | none | 121 rows run in each mode, no loss |
| 51 | w4-scene-subpixels, second delivery | `127386131` | new `scene_edges_high` (50 of 50); both `edittext_placed_cxform` pass again with Flash's goldens (8 of 8); `avm1_morph_shapes_high` passes at tolerance 0, limit 570; `avm2/displayobject_getbounds_shape` 505 to 15 off; seven limits lowered, six of them to exact | `acid-small` output.05 111 to 117 (passes) | 45 rows in graphics with pictures, no loss; `Video-EmbedSquareTest` 87 as at the baseline; no-graphics left to interim #10 |
| 52 | w5-memory-faults | `7273812f6` | new `avm1_gc_before_first_property` and `avm1_object_proto_array_receiver` pass (Flash's goldens); new `avm1_root_place_after_loaded_movie`: **output_mismatch** in both modes, 6 of 7 lines (Flash's golden; the hit test in the frame of a move is a new lead); no existing row moves | none | 72 rows run in each mode, no loss |
| 53 | w4-cached-low, second delivery | `3d0c42eaa` | five new fixtures pass (`cached_groups_{low,high}` exact, `avm2_mask_edges_low` 21, `avm1_script_cached_low` 856, `avm1_draw_colortransform`); `group_alpha_cab` and its twin at tolerance 0; `visual/cache_as_bitmap/color_transform` graded against Flash's picture (`flash_fixes`, LNX == WIN), passes | `acid-color-0` 25,220 to 25,641 against a golden that is not Flash's (fails before and after) | 96 rows in graphics with pictures, 45 in no-graphics, no loss |
| 54 | w5-clip-properties, second delivery, and the copy rule from SWF 9 on | `e6654c691` | twelve new fixtures (six pictures, six traces, with the coordinator's `avm1_clip_readback_swf9`); `avm1_script_cached_low` 856 to 454 | 174 rows in graphics with pictures: 170 pass, the other four red as at the baseline (`mouse_events_visible_enabled`, `movieclip_hittest_shapeflag`, `acid-color-0`, `edittext_scroll`). 95 in no-graphics: 94, `movieclip_hittest_shapeflag` red as at the baseline |
| 55 | coordinator: the matrix table of an AVM1 movie under an AVM2 host (loss of landing 52) | `68ca0b420` | none; brings `avm2/mouse_pick_loader_avm1` and `from_shumway/avm1movie` back | both, and 14 more rows with both machines, in both modes: only the two known reds (`avm1_loads_avm2`, `avm1_root_place_after_loaded_movie`) |
| 56 | coordinator: glyphs whose outline starts at the origin (the lost "i" of N's menu). Recompiler | `3592fb1c4` | two new fixtures `avm1_glyph_from_origin_high`, `_low`, 0 channels off Flash | all 125 picture rows with embedded fonts and the two new ones: no status and no count moved except `acid-color-0` (25,220 in CI, 25,641 here since landing 53 or 54, the same picture before and after this one) |
| 57 | from w6-edge-switch, ahead of its delivery: browser builds link again (broken by 53) | `0d31a7b94` | none | `graphics/three_boxes` links; three rows of landing 53 and 54 pass |

**Merged by hand:** 42 and 36 both changed `morph_matrix`: neither rule fitted all pictures, "only the place of a bitmap is rounded" does (`0dfb5f230`). 41 and 45 both added a queue field `held`; the second is `wait_load` now.

**Not landed yet:** `w1-avm2-ops` (delivered; no status moves expected). Its open point: clang does up to 12 % more work for the generated code. Time the browser build and the frame on a real GPU before deciding on the inline `add`.

**The accident:** the watcher's `git fetch` and a `git pull` ran at once and shared FETCH_HEAD, so the pull merged the slot branch. The code is that slot's final patch; the reports were deleted from main again. The watcher now fetches with `--no-write-fetch-head`, and the coordinator uses `git fetch origin master && git merge origin/master`, never a bare `git pull`.

**Changed while landing #2:** the fixtures crashed the real Flash Player (a morph with only FillStyle1; FileAttributes not first). The generator was corrected and the SWFs regenerated. Flash's two halves: 0 channels apart at HIGH, 12 and 9 at LOW.

**Second deliveries** (seen by `archive_branch.sh -n`, 2026-12-25): `w1-trace-small`, `w1-text-rows` and `w1-high-curves` only remade their patch against newer master; a 3-way merge adds nothing to master. `w1-pixel-tail` brought new code (#12).
**Archive one slug at a time:** a branch that merged another slot's work carries an old copy of that slot's report. Take only files whose name starts with the slug.

**Browser checks, 2026-12-25** (Chrome, software GPU; correctness only): `stage3d_rotating_cube` draws and its loop runs on; `context3d_draw_to_bitmap_data` prints Flash's values after `0b350c182`; AVM1 child-movie builds link with the frame loop in and `avm1_list_growth_queued_constructor` prints its golden. `away3d` not run.

## Interim gradings

- #1: run 51757031786 (graphics, full, images) on `e30d52b7d`: landings 1 and 2. Pictures 712 pass / 70 fail, 0 regressions, gain `regression/avm2_turned_vary_low`. Trace: one move, `from_shumway/as3-loader/bug1157243/empty` pass to output_mismatch; it also failed at `57908c1e2` and then passed, and passes locally: a row that is not deterministic, cause not found.
- After #1: three rows get a picture golden, all pass: `regression/avm2_graphics_runtime` (20), `avm2_morph` (0), `avm2_timeline_solid` (604).
- #2: graphics (full, images) 51765437653 and no-graphics (full) 51765450802, both on `3a8fbcfd0`: landings 3 to 6 (results `bf8c0f10f`, `f2e3b6e56`, merged). **0 regressions on both axes, every predicted flip there.**
  Trace: graphics 5,255 pass / 85 / 74 of 5,414, no-graphics 5,253 / 85 / 76. One old row gained (`avm2/sprite_dropTarget`); `bug1157243/empty` passes again. Pictures: 726 pass / 64 fail.
  Failing pictures that moved: `acid-mask` 01, 05, 10 by -76 %; `shape_test` -16 %; `fills_and_lines` +4 % and `acid-color-0` +3 %, whose goldens are not Flash's.
- #3: graphics (full, images) 51771155180 and no-graphics (full) 51771157730, both on `0b350c182`: landings 7 to 13 (results `faeb4005a`, `7ca341f0a`, merged). **Ledger-exact.**
  Trace: graphics 5,264 pass / 85 / 74 of 5,423, no-graphics 5,262 / 85 / 76; no old row moved, 9 new rows pass. Pictures: 741 pass / 55 fail / 9 ignored of 805 old ones, and 5 new ones pass.
  Pictures gained: `stage3d_raytrace`, `text/style_changes_in_html`, the 8 `air` pictures of `edittext_selection_color`. Lost, as predicted: `visual/filters/displacement_map_scales_with_screen` (ours is Flash's; golden swap asked for).
  Failing pictures that moved: `away3d` 1,065,300 to 3,466; `stage3d_fractal` 1,104,060 to 46,338; `acid-mask` 01, 05, 10 to 20, 84, 208; `definefont4` 15,975 to 3,474; `captions` 6,528 to 8,820.
- #4: graphics (full, images) 51782548875 on `e89027e44`: landings 14 to 16 (results `799846d9f`, merged; baseline `faeb4005a`).
  Trace: 5,270 pass / 85 / 75 of 5,430; no old row moved. New: the six predicted rows, and `avm2/xml_property_is_enumerable` (output_mismatch, 23 of 194 lines), a test upstream added on 2026-12-25. Not our regression; a lead.
  Pictures: **16 regressions, all in `visual/edittext/edittext_selection_color`, from landing 14** (HIGH text). Its headline rows had not included that row. Cause and fix: landing 20. No other picture was lost.
  Failing pictures that moved: `Video-EmbedSquareTest` 732 to 87; `acid-mask` 01 20 to 32, 10 208 to 192.
- #5: graphics (full, images) 51788589729 on `cfe44c85a`: landings 17 to 20 (results `c36662918`, merged; baseline `799846d9f`).
  Trace: 5,270 pass / 85 / 76 of 5,431; no old row moved, the new row is the predicted red `regression/avm2_gradient_radial_spread` (green again since #21).
  Pictures: 749 pass / 56 fail / 9 ignored. The 16 of `edittext_selection_color` are back. **1 loss, from landing 20:** `visual/cache_as_bitmap/edittext_selection` 02, 12 channels off by 1 level (limit 8).
  Cause: the soft edge of the selection box now goes through the scan, whose edges are exact over the stage's colour only and up to one level off over anything else; here it lies over the field's magenta border (204, ours 50, golden 51).
  The golden rounds where Flash cuts (217, 64 over white), so it looks like Ruffle's; not captured. To finish it: draw the field's border and background in the same group as the box and the letters, so that their sub-pixels add up.
  Failing pictures that moved: `definefont4` 3,474 to 24, `acid-color-0` 25,188 to 25,214.
- #6: graphics (full, images) 51799063774 and no-graphics (full) 51799083878, both on `97eb01fd0`: landings 21 to 25 (results `a453001bf`, `2cf733865`, merged; baselines `c36662918`, `7ca341f0a`). **Ledger-exact, 0 regressions in either mode.**
  Trace: graphics 5,273 pass / 85 / 76 of 5,434, no-graphics 5,271 / 85 / 78. `avm2_gradient_radial_spread` passes again; new: `avm2_draw_blurred_brush` and `avm2_system_memory_getters` pass, `avm2_gradient_focal_steps` red as predicted. No-graphics has no other new red row than the one upstream added (`avm2/xml_property_is_enumerable`).
  Pictures: no status moved, one new one passes. `edittext_selection` 02 still fails.

- #7: graphics (full, images) 51812075615 and no-graphics (full) 51812078560, both on `fb8712707`: landings 26 to 33 (results `0054206b9`, `a369303d2`; baselines `a453001bf` graphics, `2cf733865` no-graphics). **Ledger-exact, 0 regressions in either mode.**
  Trace: graphics 5,304 pass / 85 / 80 of 5,469, no-graphics 5,302 / 85 / 82. `avm2/xml_property_is_enumerable` passes; of the 35 new rows 30 pass, and the five that were to be red are.
  Pictures: 758 pass / 55 fail / 9 ignored of 822. `from_shumway/bitmapbuttons` passes, six new ones pass, none lost. `edittext_selection` 02 still fails.
  Locally the rows `loader_jpegxr` and `loader_jpegxr_alpha` fail (no JPEG XR library on the maintainer's machine); CI has it.

- #8: graphics (full, images) 51822222287 and no-graphics (full) 51822225276, both on `3974aed13`: landings 34 to 38 (results `d761fece2`, `e1009d825`; baselines `0054206b9`, `a369303d2`). **Ledger-exact, 0 regressions in either mode.**
  Trace: graphics 5,318 pass / 81 ruffle_matched / 79 output_mismatch of 5,478 (5,304 of 5,469 before), no-graphics 5,316 / 81 / 81. The four gnash rows and `avm1_draw_blend_modes` pass, nine new rows pass.
  Pictures: 786 pass / 44 fail / 9 ignored of 839 (758 / 55 / 9 of 822). Eleven fail to pass, all by the approved goldens; none lost.

- #9: graphics (full, images) 51829416395 and no-graphics (full) 51829419096, both on `8db0a63b1`: landings 39 to 46 (results `d5aa36ee3`, `9af2d4754`; baselines `d761fece2`, `e1009d825`). **0 trace regressions in either mode.**
  Trace: graphics 5,341 pass / 81 ruffle_matched / 75 output_mismatch of 5,497 (5,318 of 5,478 before), no-graphics 5,339 / 81 / 77. The four `translucent_bitmap` rows pass, 19 new rows pass.
  Pictures: 815 pass / 44 fail / 9 ignored of 868 (786 / 44 / 9 of 839). Gained: `acid-mask` 01 and 10, `cache_as_bitmap/edittext_selection` 02. Lost as predicted: the two `edittext_placed_cxform`. **Lost, not predicted: `regression/avm1_morph_shapes_high`, 543 to 548 (limit 543).** Priced: landing 43 moved 6,638 of its channels by one level, 7,167 to 570 channels off Flash in all (summed distance 19,266 to 12,668); five of them went from 2 levels to 3. The row is graded at tolerance 0 with limit 570 from landing 51 on.

- #10: graphics (full, images) 51842389556 and no-graphics (full) 51842392029, both on `7273812f6`: landings 47 to 52 (results `f706dd8b9`, `c1fa19022`; baselines `d5aa36ee3`, `9af2d4754`). **2 trace regressions, the same in both modes, both from landing 52.**
  Trace: graphics 5,356 pass / 82 ruffle_matched / 78 output_mismatch of 5,516 (5,341 of 5,497 before), no-graphics 5,354 / 82 / 80. 17 of the 19 new rows pass; the red ones are the two predicted (`avm1_loaded_clips_order`, `avm1_root_place_after_loaded_movie`).
  **Lost: `avm2/mouse_pick_loader_avm1` (3 of 42 lines) and `from_shumway/avm1movie` (3 of 13).** Both are AVM2 movies that load an AVM1 movie. A sprite now keeps the matrix table that is active when it is defined, and the start-up of an AVM1 child under an AVM2 host did not make the child's table the active one (`action.c`, the boot of `Avm1UnderAvm2Child`). Fixed by `68ca0b420` (landing 55); both rows pass again in both modes.
  Pictures: 832 pass / 41 fail / 9 ignored of 882 (815 / 44 / 9 of 868). Fail to pass: both `edittext_placed_cxform`, `avm1_morph_shapes_high`. None lost.

## Flash requests of wave 1, run 2026-12-25 (`wave-1-captures/`)

- **Turned gradients, reflect and repeat; wide ramps** (`w1-turned-gradients/`): the landed rule is right in most cells but not all. `spread_ties`: 5 of 42 cells wrong per spread (12, 15, 25, 28, 29; 19 to 61 of 1,152 pixels each). `wide_ties`: cases 1, 2, 3, 4, 5 and 7, mostly 2 to 20 of 2,800 pixels, but 164 to 168 in case 2 with reflect or repeat. Always one ramp entry. Refit in wave 2; `*.ours-diff.txt` has the lines.
- **Round-join arcs, turned widths, `shape_test` at HIGH** (`w1-high-curves/`): captured, not analysed.
- **`avm1_partial_line`** (`w1-text-rows/`): captured, trace and picture, not compared.
- **KeyEventOrder:** with a, b, a, b typed, Flash gives the golden exactly. **DefineTextTest:** with its mouse steps started after the first "Click" line, Flash gives the golden exactly. **ButtonPropertiesTest:** not replayed (three lines, the player had no window to click); open.
- **AVM2 operator edges** (`w1-avm2-ops/`): Flash rejects the movie, `VerifyError #1107`; the ABC written by `make_edges.py` is faulty. Fix the generator first.

## Questions for the maintainer, for the closeout

- Goldens that are not Flash's, with Linux evidence only (ours = Flash LNX, 0 channels): `visual/filters/drop_shadow_scales_with_screen` (1,200 off), `avm2/loader_events` (188 off). The Windows player's stage cannot be read without copying the desktop.
- Device text: `visual/fonts/device-font`, `visual/fonts/font_lookup_as3`, `from_shumway/{flash_text_TextField,hardwrap,MaskTest-2,stylesheet,captions}` match Flash on Linux once golden and `test.toml` are swapped (`w1-text-rows/flash_fixes/`). `flash_fixes/README.md` rule 4 leaves goldens that depend on the host's fonts alone.
- Corrected `input.json` for gnash `KeyEventOrder` and `DefineTextTest` (`w1-trace-small-inputs/`); `ButtonPropertiesTest` only once Flash was replayed.
- Linux goldens for gnash `argstest-v6` and `-v7`; a golden for `avm2/bitmapdata_applyfilter_colormatrix` (178,775 channels off Linux, and the two systems differ).
