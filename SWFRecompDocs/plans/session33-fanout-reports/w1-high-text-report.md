# w1-high-text: embedded text at quality HIGH

Base: origin/master `b853ce24` (with the curves, translucent paint, gradients, masks and text rows of this session). Oracle: Flash Player 32, `pre-launch-oracles/high_text/` (Linux; the Windows picture is identical).

## Verdicts

- **LAND: text at HIGH is on Flash's 4 x 4 grid.** The capture goes from 74,396 wrong channels to 4,136. Every letter of plain text is exact: both faces, sizes 8 to 48, all pens, turned, scaled, half transparent. Of the rest, 3,687 channels are the one "advanced" field and 449 are the red text on a blue box, one level off.
- **LAND: paint is cut to a whole level over the stage colour.** This moves nearly all HIGH pictures, not only text. 41 pictures that had a distance now have none, for example `acid-gc` (9,162 channels), `acid-clip-3`, `mask_reapply`, `avm2_timeline_solid` and `timeline_as2_5`.
- **LAND: "advanced" text at HIGH is what it is at LOW.** Flash draws the two byte for byte alike; ours had an own HIGH path. The capture contradicts that path, so it changed.
- **HOLD: text in `BitmapData.draw`.** No capture shows it. Mechanism below.
- **LOW: not one byte moved** in any of the 50 LOW pictures with text (and the LOW shape probes below).
- **No row goes from pass to fail**, trace or pixel, in 350 rows.

## Files

New: `ruffle-tests/tests/swfs/regression/avm2_text_high/` (`Test.as`, `test.swf`, `output.expected.png` = the Flash picture, `output.txt`, `test.toml`).

In the patch: `SWFRecomp/src/swf.cpp`, `SWFRecomp/src/abc/abc_timeline.cpp`, `SWFModernRuntime/` (`avm2_abc.h`, `swf.h`, `render_webgpu.h`, `renderer.h`, `render_webgpu.c`, `tag.c`, `avm2_display.c`), `ruffle-tests/verify_output.py`, `ruffle-tests/render_canary_tests.txt`, and `avm2_turned_text/test.toml`.
On the branch, not in the patch: rows in `regression/README.md` and an entry at the end of `RUFFLE_VS_FLASH_DIFFERENCES.md`.

**Grading:** the recompiler emits glyph outlines for HIGH too, so rebuild it and recompile. Grade with `categories=full` and `images=true`.

## The model

Fitted on block B (sizes 14 and 24). Held out, named before looking: sizes 8, 10, 12, 18, 36, 48, the Serif half, blocks C and D, and the corpus rows of the table.

1. **Grid:** 4 x 4 samples a pixel, no finer in x. A pixel is `floor((ground * (16 - n) + colour * n) / 16)`. There is no gamma and no contrast step.
2. **Pen:** the text object's origin rounds to 1/4 px, the pen from there rounds to 1/4 px, and the outline from the pen rounds to 1/4 px. Ties go to even. Advances are cut to whole twips and added up. Each glyph has its own pen; nothing is cached at whole pixels.
3. **Precision:** the outline is scaled in single precision, font units to twips and then twips to 1/4 px. That decides the ties. With exact ties 16 px were wrong, all on five letters; with this, none.
4. **Curves:** the steps are those of LOW, but a row takes x where the steps have got to, not on the chord. Slot `w1-high-curves` found the same rule for fills on its own; the glyphs now use its switch (`lqs_high`).
5. **Neighbours:** the letters of one text object are one shape. Where two share a pixel their sub-pixels add up; they are not blended one after the other.

| Rule for block B (120 glyphs) | Wrong px |
|---|---|
| LOW's chords | 1,106 |
| exact curves | 1,689 |
| ties up at crossings | 236 |
| x where the steps have got to, ties to even | **0** |

**How independent is this?** Rules 1, 2, 4 and 5 were fixed on block B. On the held-out sizes and faces they left 16 px, all ties on five large letters. Rule 3 was then found from those 16 px, so block A is no test of rule 3; with it, block A has 0 wrong px. The corpus rows were not used for any rule.

**Why session 32 moved rows away:** the curve rule. It used LOW's chords, which miss most round letters. The pen was right. Its blend was also one level off for dark text on white. The older guess, "slopes cut toward zero, ties go up", is refuted.

## What the code does

- `render_webgpu.c`: new `hqs_glyphs`, `hqs_glyph_run`, `hqs_text_flush`, `hqt_span_cmp`, `hqs_draw`, `render_webgpu_high_scan`, `render_webgpu_high_text_clip`, `high_put_ground`. Changed: `lqs_rhe` (its tolerance is a variable; same value at LOW), `lqs_edges`, `hqs_flush`, `hqs_dynamic`, `lowq_scan_glyphs` and `lowq_scan_advanced` (the clip is set by the caller), `lowq_upload_stage`, `render_webgpu_draw_shape`, and the shader macro `HQS_FS`.
- `tag.c`: `lowq_glyph_path`, new `tf_high_glyphs` and `tf_high_glyph_path`, `textfield_glyph_render_cb_impl`, and the two loops that draw static text (they open a group).
- `avm2_display.c`: `avm2_glyph_raw_add` and `avm2_render_text` (the clip); the guards of the glyph batch.
- Masks (`hqm_*`): plain letters are cut one sub-pixel at a time, like fills (`hqm_clip`). "Advanced" text is scaled by the mask's coverage, as before.
- A field's clip grows to whole pixels. It used to cut the last column of the last letter.
- Same switch as the scan: `HIGH_SCAN`, `SWF_HIGH_SCAN`. Real-time builds are unchanged. A run is scanned once and kept while nothing about it changes.

**Merging:** `w1-high-scan-cost` also edits `HQS_FS`. Keep the new last lines, which work out `hq_c` from `hq_stage[2].z`.

## Before and after

Channels off / channels more than 2 levels off / sum of the distance, against the golden in the test. Same box, both legs with `--recompile`. Fidelity (on the first base, `93dea42f`): 9 of 9 *before* pictures compared are byte-identical to CI's (`ruffle-image-results`), for example `acid-textfield` and `Video-EmbedSquareTest`.
Upstream Ruffle corpus `8ac301c9348f11229d988b301eec4727d758e2fe`.

### Headline rows

| Picture | Channels moved | Before | After | Result |
|---|---|---|---|---|
| `avm1/define_font_glyph_table_order/output` | 90 | 90 / 0 / 90 | 0 / 0 / 0 | pass |
| `from_gnash/misc-ming.all/Video-EmbedSquareTest/output` | 981 | 13501 / 758 / 41928 | 12574 / 113 / 15573 | fail |
| `from_shumway/acid/acid-clip-3/frame3` | 1040 | 1040 / 574 / 26146 | 0 / 0 / 0 | pass |
| `from_shumway/acid/acid-clip-3/output` | 532 | 532 / 292 / 12604 | 0 / 0 / 0 | pass |
| `from_shumway/acid/acid-clip/output` | 1350 | 1647 / 291 / 6797 | 569 / 279 / 5665 | pass |
| `from_shumway/acid/acid-gc/output` | 9162 | 9162 / 0 / 9162 | 0 / 0 / 0 | pass |
| `from_shumway/acid/acid-shapes/output` | 17 | 852 / 688 / 11860 | 852 / 687 / 11875 | pass |
| `from_shumway/acid/acid-text-2/output` | 5817 | 5825 / 4374 / 169601 | 434 / 434 / 15680 | pass |
| `from_shumway/flash_text_TextField2/output` | 2188 | 2205 / 1900 / 147901 | 2465 / 2131 / 81697 | pass |
| `regression/avm1_edittext_rotated_paragraph/output` | 11667 | 12366 / 12366 / 332349 | 699 / 699 / 11337 | pass |
| `regression/avm1_embed_mixed_style_v8/output` | 1353 | 1353 / 165 / 5400 | 0 / 0 / 0 | pass |
| `regression/avm1_long_text_layout/output` | 384 | 384 / 48 / 1872 | 0 / 0 / 0 | pass |
| `regression/avm1_textfield_scripted_edits_render/output` | 2314 | 2314 / 277 / 8998 | 0 / 0 / 0 | pass |
| `regression/avm2_child_shapes_high/output` | 4488 | 11488 / 2406 / 106108 | 7008 / 486 / 16280 | pass |
| `regression/avm2_text_high/output` | 74701 | 74384 / 55635 / 2560275 | 4136 / 3654 / 288314 | **fail -> pass** |
| `regression/avm2_timeline_solid/output` | 460 | 460 / 0 / 460 | 0 / 0 / 0 | pass |
| `regression/avm2_turned_text/output` | 19398 | 24090 / 14976 / 261444 | 17194 / 1456 / 24892 | **fail -> pass** |
| `text/br_at_start/output` | 1989 | 2010 / 1406 / 51851 | 232 / 232 / 3799 | pass |
| `visual/cache_as_bitmap/oversize/swf_9_masks/output` | 1634 | 1630 / 1324 / 69266 | 56 / 56 / 1152 | pass |
| `visual/edittext/edittext_negative_bounds/output` | 249 | 252 / 27 / 1317 | 3 / 3 / 141 | pass |
| `visual/fonts/leading_define_font/output` | 288 | 324 / 36 / 1404 | 36 / 36 / 1116 | pass |

Not moved among them: `define_font_glyph_table_overlap`, `edittext_hscroll` (both pictures), `lowq_avm2_text` (LOW).
The pass marks of `avm2_text_high` and `avm2_turned_text` are against their new budgets.

### Every other picture that moved

| Picture | Channels moved | Before | After | Result |
|---|---|---|---|---|
| `avm1/display_object_properties/output` | 362 | 362 / 0 / 362 | 0 / 0 / 0 | pass |
| `avm1/edittext_tag_indent/output` | 48 | 48 / 0 / 48 | 0 / 0 / 0 | pass |
| `avm1/mask_reapply/output` | 320 | 320 / 0 / 320 | 0 / 0 / 0 | pass |
| `avm2/blend_shader_luma_lighten/output` | 322 | 2727 / 2303 / 45727 | 3049 / 2303 / 46049 | pass |
| `avm2/displayobject_getbounds_shape/output` | 459 | 964 / 505 / 85890 | 505 / 505 / 85431 | pass |
| `avm2/edittext_tag_indent/output` | 96 | 96 / 0 / 96 | 0 / 0 / 0 | pass |
| `avm2/graphics_direct_commands/output` | 2000 | 2135 / 164 / 7776 | 203 / 162 / 5844 | pass |
| `avm2/mask_reapply/output` | 320 | 320 / 0 / 320 | 0 / 0 / 0 | pass |
| `from_shumway/3_joystick/output` | 10467 | 66587 / 1846 / 77700 | 67213 / 1871 / 78964 | pass |
| `from_shumway/acid/acid-bitmap-fill/output` | 1970 | 207231 / 54 / 207568 | 205359 / 54 / 205696 | pass |
| `from_shumway/acid/acid-blend-2/output.10` | 1502 | 37662 / 694 / 49040 | 36310 / 694 / 47678 | pass |
| `from_shumway/acid/acid-blend-2/output.15` | 1460 | 44995 / 832 / 58854 | 43697 / 838 / 57576 | pass |
| `from_shumway/acid/acid-blend-2/output.20` | 1465 | 69058 / 1116 / 86473 | 67853 / 1119 / 85235 | pass |
| `from_shumway/acid/acid-blend-2/output.26` | 1379 | 100068 / 1426 / 121062 | 99224 / 1424 / 120186 | pass |
| `from_shumway/acid/acid-blend-2/output.40` | 1083 | 202350 / 13068 / 276105 | 202198 / 13069 / 275920 | pass |
| `from_shumway/acid/acid-child/frame5` | 845 | 968 / 135 / 2615 | 159 / 135 / 1806 | pass |
| `from_shumway/acid/acid-child/output` | 760 | 772 / 27 / 934 | 45 / 27 / 210 | pass |
| `from_shumway/acid/acid-clip-2/output` | 735 | 735 / 0 / 735 | 0 / 0 / 0 | pass |
| `from_shumway/acid/acid-color-2/output` | 2059 | 2515 / 0 / 2515 | 2242 / 0 / 2242 | pass |
| `from_shumway/acid/acid-mask/output.01` | 2580 | 2552 / 60 / 3160 | 332 / 64 / 956 | fail |
| `from_shumway/acid/acid-mask/output.05` | 2564 | 2528 / 140 / 4680 | 552 / 132 / 2668 | fail |
| `from_shumway/acid/acid-mask/output.10` | 2372 | 2532 / 296 / 7440 | 580 / 300 / 5408 | fail |
| `from_shumway/acid/acid-morph/output` | 1887 | 1847 / 0 / 1847 | 40 / 0 / 40 | pass |
| `from_shumway/acid/acid-scale/output` | 3 | 77 / 73 / 916 | 80 / 73 / 919 | pass |
| `from_shumway/acid/acid-small/output.01` | 5958 | 12984 / 9927 / 241782 | 10191 / 9921 / 237843 | pass |
| `from_shumway/acid/acid-small/output.05` | 6573 | 13734 / 10224 / 260010 | 10515 / 10239 / 255192 | pass |
| `from_shumway/acid/acid-textfield-scroll/output` | 2514 | 3244 / 2194 / 198003 | 2535 / 1570 / 38547 | pass |
| `from_shumway/acid/acid-video/output.01` | 4655 | 60452 / 251 / 69748 | 60318 / 184 / 69043 | pass |
| `from_shumway/acid/acid-video/output.10` | 4513 | 57764 / 591 / 68523 | 57486 / 506 / 67706 | pass |
| `from_shumway/acid/acid-video/output.20` | 4477 | 59618 / 439 / 69175 | 59406 / 390 / 68478 | pass |
| `from_shumway/acid/acid/output.01` | 5105 | 5445 / 2165 / 100754 | 6775 / 2148 / 81049 | pass |
| `from_shumway/acid/acid/output.02` | 5756 | 8179 / 2165 / 103488 | 8862 / 2148 / 83136 | pass |
| `from_shumway/acid/acid/output.03` | 5701 | 6065 / 2165 / 101374 | 6785 / 2148 / 81059 | pass |
| `from_shumway/acid/acid/output.04` | 5703 | 8135 / 2165 / 103444 | 8843 / 2148 / 83117 | pass |
| `from_shumway/acid/acid/output.05` | 5633 | 6065 / 2165 / 101374 | 6859 / 2148 / 81133 | pass |
| `from_shumway/acid/acid/output.06` | 5694 | 8113 / 2165 / 103422 | 8876 / 2148 / 83150 | pass |
| `from_shumway/acid/acid/output.07` | 5732 | 6085 / 2165 / 101394 | 6820 / 2148 / 81094 | pass |
| `from_shumway/acid/acid/output.08` | 5828 | 6213 / 2165 / 101522 | 6878 / 2148 / 81152 | pass |
| `from_shumway/acid/acid/output.09` | 5794 | 8175 / 2165 / 103484 | 8866 / 2148 / 83140 | pass |
| `from_shumway/acid/acid/output.10` | 5795 | 6125 / 2165 / 101434 | 6795 / 2148 / 81069 | pass |
| `from_shumway/acid/acid/output.11` | 5844 | 8133 / 2165 / 103442 | 8886 / 2148 / 83160 | pass |
| `from_shumway/acid/acid/output.12` | 5692 | 8109 / 2165 / 103418 | 8832 / 2148 / 83106 | pass |
| `from_shumway/acid/acid/output.13` | 5802 | 8231 / 2165 / 103540 | 8910 / 2148 / 83184 | pass |
| `from_shumway/acid/acid/output.14` | 5772 | 8177 / 2165 / 103486 | 8896 / 2148 / 83170 | pass |
| `from_shumway/acid/acid/output.15` | 5749 | 8135 / 2165 / 103444 | 8937 / 2148 / 83211 | pass |
| `from_shumway/acid/acid/output.16` | 5532 | 8011 / 2165 / 103320 | 8950 / 2148 / 83224 | pass |
| `from_shumway/acid/acid/output.17` | 5748 | 8023 / 2165 / 103332 | 8918 / 2148 / 83192 | pass |
| `from_shumway/acid/acid/output.18` | 5729 | 8027 / 2165 / 103336 | 8875 / 2148 / 83149 | pass |
| `from_shumway/bitmapbuttons/output` | 33 | 21993 / 197 / 23240 | 22016 / 197 / 23263 | fail |
| `from_shumway/clipping/output` | 1000 | 1000 / 0 / 1000 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_as2_5/output.01` | 234 | 234 / 0 / 234 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_as2_5/output.02` | 136 | 136 / 0 / 136 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_as2_5/output.03` | 136 | 136 / 0 / 136 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_as2_5/output.04` | 234 | 234 / 0 / 234 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_as2_5/output.05` | 234 | 234 / 0 / 234 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_as2_5/output.06` | 238 | 238 / 0 / 238 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_as2_5/output.07` | 238 | 238 / 0 / 238 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_loop/output.02` | 132 | 132 / 0 / 132 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_loop/output.06` | 225 | 225 / 0 / 225 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_loop/output.07` | 132 | 132 / 0 / 132 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_loop/output.11` | 225 | 225 / 0 / 225 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_loop/output.12` | 132 | 132 / 0 / 132 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_loop/output.15` | 225 | 225 / 0 / 225 | 0 / 0 / 0 | pass |
| `from_shumway/timeline/timeline_loop/output.16` | 225 | 225 / 0 / 225 | 0 / 0 / 0 | pass |
| `import_assets/avm1_imports_avm1/output` | 357 | 418 / 0 / 418 | 109 / 0 / 109 | pass |
| `regression/avm1_child_shapes_high/output` | 4494 | 11628 / 2720 / 116588 | 7492 / 968 / 23462 | pass |
| `regression/avm1_drawapi_stroke_snap/output` | 2121 | 2166 / 81 / 3939 | 81 / 81 / 1854 | pass |
| `regression/avm1_drawing_stroke_scale/output` | 5856 | 5886 / 36 / 6705 | 36 / 36 / 861 | pass |
| `regression/avm1_edittext_border_subpixel/output` | 741 | 939 / 525 / 26268 | 198 / 192 / 10560 | pass |
| `regression/avm1_edittext_rotated_color/output` | 111 | 888 / 888 / 10972 | 777 / 777 / 9795 | pass |
| `regression/avm1_edittext_rotated_glyphs/output` | 111 | 594 / 594 / 11001 | 483 / 483 / 9225 | pass |
| `regression/avm1_edittext_scaled_glyphs/output` | 354 | 363 / 9 / 783 | 9 / 9 / 429 | pass |
| `regression/avm1_edittext_tab_render/output` | 483 | 561 / 198 / 10608 | 159 / 159 / 9447 | pass |
| `regression/avm1_edittext_tabstops_metric/output` | 951 | 1041 / 258 / 12744 | 171 / 171 / 10011 | pass |
| `regression/avm1_edittext_wordwrap_render/output` | 1293 | 1308 / 69 / 3645 | 15 / 15 / 705 | pass |
| `regression/avm1_hairline_scaled_instances/output` | 8 | 41 / 33 / 1003 | 33 / 33 / 995 | pass |
| `regression/avm1_mask_edges_high/output` | 2198 | 8653 / 0 / 8653 | 8233 / 0 / 8233 | pass |
| `regression/avm1_minified_bitmap_timeline_high/output` | 1773 | 65027 / 0 / 65330 | 63366 / 0 / 63669 | pass |
| `regression/avm1_stroke_hinting_caps/output` | 5040 | 5040 / 0 / 5040 | 0 / 0 / 0 | pass |
| `regression/avm1_stroke_join_cap_snap/output` | 12510 | 13131 / 1131 / 40320 | 1131 / 1131 / 28488 | pass |
| `regression/avm1_stroke_noscale_signed/output` | 21921 | 24585 / 4299 / 236715 | 4299 / 4299 / 218028 | pass |
| `regression/avm1_stroke_pixel_snap/output` | 1881 | 1881 / 0 / 1881 | 0 / 0 / 0 | pass |
| `regression/avm1_stroke_pixel_snap_matrix/output` | 11166 | 11217 / 84 / 13167 | 84 / 84 / 2025 | pass |
| `regression/avm1_stroke_seam_caps/output` | 924 | 1350 / 648 / 34782 | 648 / 648 / 34086 | pass |
| `regression/avm1_stroke_style_id_order/output` | 36 | 36 / 0 / 36 | 0 / 0 / 0 | pass |
| `regression/avm1_stroke_turned_curves/output` | 8274 | 8718 / 717 / 50886 | 717 / 717 / 43152 | pass |
| `regression/avm1_stroke_turned_hinting/output` | 4716 | 5571 / 1245 / 101769 | 1245 / 1245 / 97455 | pass |
| `regression/avm1_textfield_layout_v8/output` | 1101 | 1563 / 1065 / 38703 | 1629 / 1119 / 37152 | pass |
| `regression/avm1_thick_stroke/output` | 2573 | 2573 / 0 / 2573 | 0 / 0 / 0 | pass |
| `regression/avm2_cubic_split/output` | 7764 | 9208 / 2388 / 84328 | 2388 / 2388 / 77884 | pass |
| `regression/avm2_curve_split/output` | 10405 | 11965 / 2582 / 92121 | 2582 / 2582 / 83140 | pass |
| `regression/avm2_drawapi_stroke_snap/output` | 2145 | 2190 / 81 / 3963 | 81 / 81 / 1854 | pass |
| `regression/avm2_edittext_selection_cxform/output` | 1842 | 2639 / 1506 / 44709 | 1474 / 22 / 1718 | pass |
| `regression/avm2_graphics_runtime/output` | 32 | 32 / 0 / 32 | 0 / 0 / 0 | pass |
| `regression/avm2_layer_group_alpha_high/output` | 12 | 40157 / 474 / 48222 | 40145 / 474 / 48210 | pass |
| `regression/avm2_layer_group_erase_high/output` | 12 | 40677 / 458 / 48464 | 40665 / 458 / 48452 | pass |
| `regression/avm2_mask_edges_high/output` | 4096 | 12594 / 32 / 12865 | 11822 / 32 / 12093 | pass |
| `regression/avm2_minified_bitmap_timeline_high/output` | 1773 | 65027 / 0 / 65330 | 63366 / 0 / 63669 | pass |
| `regression/avm2_parent_child_render/output` | 992 | 992 / 0 / 992 | 0 / 0 / 0 | pass |
| `regression/avm2_pen_rounding/output` | 312 | 312 / 0 / 312 | 0 / 0 / 0 | pass |
| `regression/avm2_stroke_translucent_round/output` | 1414 | 1408 / 0 / 1408 | 82 / 0 / 82 | pass |
| `regression/avm2_thick_curve_paint/output` | 8369 | 9109 / 1280 / 51211 | 1280 / 1280 / 43066 | pass |
| `regression/avm2_thick_stroke_paint/output` | 2573 | 2573 / 0 / 2573 | 0 / 0 / 0 | pass |
| `regression/avm2_tight_quadratics/output` | 4935 | 5445 / 831 / 26028 | 831 / 831 / 21603 | pass |
| `regression/avm2_timeline_gradients/output` | 965 | 985 / 0 / 985 | 30 / 0 / 30 | pass |
| `regression/avm2_timeline_stroke_gradient/output` | 641 | 641 / 0 / 641 | 0 / 0 / 0 | pass |
| `regression/avm2_turned_vary_high/output` | 90 | 28452 / 18 / 29475 | 28468 / 18 / 29501 | pass |
| `visual/cache_as_bitmap/drawing_api/output` | 1300 | 708 / 0 / 708 | 808 / 0 / 808 | pass |
| `visual/cache_as_bitmap/masks/output.01` | 2438 | 2446 / 8 / 2566 | 8 / 8 / 128 | pass |
| `visual/cache_as_bitmap/masks/output.02` | 2430 | 2437 / 7 / 2542 | 7 / 7 / 112 | pass |
| `visual/cache_as_bitmap/masks/output.03` | 2430 | 2436 / 6 / 2526 | 6 / 6 / 96 | pass |
| `visual/cache_as_bitmap/masks/output.04` | 2434 | 2442 / 8 / 2562 | 8 / 8 / 128 | pass |
| `visual/cache_as_bitmap/masks/output.05` | 2448 | 2454 / 6 / 2544 | 6 / 6 / 96 | pass |
| `visual/cache_as_bitmap/masks/output.06` | 2554 | 2553 / 0 / 2553 | 1 / 0 / 1 | pass |
| `visual/cache_as_bitmap/masks/output.07` | 2598 | 2598 / 0 / 2598 | 0 / 0 / 0 | pass |
| `visual/cache_as_bitmap/oversize/swf_10_masks/output` | 1634 | 1630 / 1324 / 69266 | 56 / 56 / 1152 | pass |
| `visual/edittext/edittext_selection_font_size/output` | 251 | 422 / 118 / 7156 | 494 / 3 / 632 | pass |
| `visual/fonts/advance_u16/output` | 48 | 48 / 0 / 48 | 0 / 0 / 0 | pass |
| `visual/simple_shapes/strokes/scale/output` | 3957 | 3957 / 0 / 3957 | 0 / 0 / 0 | pass |

**Farther from the golden in total:** `from_shumway/3_joystick/output` (+1,264), `avm2/blend_shader_luma_lighten/output` (+322), `visual/cache_as_bitmap/drawing_api/output` (+100), `regression/avm2_turned_vary_high/output` (+26), `from_shumway/bitmapbuttons/output` (+23), `from_shumway/acid/acid-shapes/output` (+15), `from_shumway/acid/acid-scale/output` (+3). The channels moved by about one level. The likely cause is paint over something other than the stage colour, or a cached object; I did not trace each one.
`flash_text_TextField2` has more channels off but 45% less distance. Its text is "advanced".

### Checks

- **LOW:** 50 rows with text and 20 rows of shapes: every picture byte-identical.
- **Canary and regression suite:** 350 rows compared on both trees: all HIGH rows with a golden picture, and those LOW rows. That covers the HIGH members of `render_canary_tests.txt` with a golden. Its other LOW members and the regression rows without a picture were not run.
- **Bases:** the 350 rows ran on `62c45e3e`. After the last merge (`b853ce24`) all headline rows, the mask rows and the 50 LOW text rows ran again on both trees, 75 rows: every figure is the same.
- **Traces:** all rows pass before and after. `avm2_text_high` and `avm1_long_text_layout` also pass without graphics.
- **Switch:** with `SWF_HIGH_SCAN=0` six text rows are byte-identical to clean master.

## Expected-flip ledger

**Trace:** none.

**Pixels:**

| Row | Now | With this patch |
|---|---|---|
| `regression/avm2_text_high` | new | pass (budget 4,136 at tolerance 0, the measured distance) |
| `regression/avm2_turned_text` | pass | pass, with budgets cut from 5,700 to 3 (over 16) and from 150 to 0 (over 64) |

No other verdict changes. Still failing, but closer: `Video-EmbedSquareTest` (sum 41,928 -> 15,573) and `acid-mask` pictures 01, 05, 10. `bitmapbuttons` still fails, unmoved but for one level on a few channels.
Budgets that can be cut to 0 now: `avm1_embed_mixed_style_v8`, `avm1_long_text_layout`, `avm1_textfield_scripted_edits_render`, `avm2_pen_rounding`. I left them.

## Not finished

- **`BitmapData.draw` of text at HIGH.** It is painted by a separate CPU rasteriser (`avm2_bitmap.c` `glyph_raster_core`), which builds without a renderer use too, so `getPixel` traces depend on it. AVM1 draws no field text there at all. To finish it: get the capture below, move the scan (`lqs_*`, `hqs_compose`) to a file both can use, and hand it the same runs as `hqs_glyph_run`.
- **"Advanced" glyphs sit about 0.4 px right of and 0.45 px above Flash's** in the capture, at LOW as at HIGH (3,687 channels). The rule is `lqa_place`. LOW was not mine to change; HIGH shares it. For `w1-text-rows`.

## New unclaimed leads

- **LOW text may have the same tie rule.** `lqs_glyph_units` is used at HIGH only. In the LOW half of the capture 3 channels of block A are off, 1,842 of block B (pens at fractions of a pixel) and 1,473 of the half transparent text (measured on master `93dea42f`, before `w1-text-rows` and `w1-translucent`). For A and B try single-precision scaling and a tie without tolerance first.
- **Exact cuts over any ground** need the target read back, as `w1-translucent` does at LOW. That is what is left in the red text of the capture, and most of what is left in `avm2_edittext_selection_cxform` (22 of 1,474 channels are off by more than 2).
- **`avm1_edittext_tab_render`:** a tab stop is 1/4 px off (Flash golden).
- **Text as a mask** at HIGH: `hqm_tris` samples the triangles of a glyph. Its outline through `hqs_glyph_run` would give the pixels of drawn text.
- **`avm1_edittext_rotated_*`:** 161 to 259 px left, mostly by one sixteenth, in turned AVM1 fields and their borders. Turned AVM2 text is exact, so look at the AVM1 field's matrix or pen.

flash_fixes candidates: none.

## LOCAL ORACLE REQUESTS

- `BitmapData.draw` of embedded text at HIGH and at LOW: a field, a clip with static text, and a turned field, each drawn into a transparent and into an opaque bitmap, at whole and fractional positions. Wanted: a picture of the bitmaps and a `getPixel32` trace of one row. There is no SWF yet; `high_text/Test.as` with a `draw` of each field would do.
