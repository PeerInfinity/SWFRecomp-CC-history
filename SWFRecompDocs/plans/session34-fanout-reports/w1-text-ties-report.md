# w1-text-ties: where an "advanced" glyph goes to the next pixel (FINAL)

Session 34, wave 1. Branch `fanout/w1-text-ties`, patch `w1-text-ties.patch` beside this file. *Before* = `origin/master` `38954d7e` (with w1-curve-steps), *after* = the same plus the patch, same box. Master `f2d065a2` (mouse events) was merged afterwards; all rows of the patched leg but `away3d_advanced_shallow_water_demo` were run again and gave the same pictures, byte for byte. **Grade with `categories=full`: AVM2 runtime changed.**

## New files

Six rows in `ruffle-tests/tests/swfs/regression/`, each `test.swf`, `output.txt`, `output.expected.png`, `test.toml`: `avm2_text_ties`, `avm1_text_ties_v9`, `avm1_text_ties_v10`, `avm1_text_same_fonts`, `avm2_text_same_fonts`, `avm2_text_clip`. No other new file but this report and the patch.

## Verdicts

1. **The switch is found, and it needs no bias.** In a "pixel" field the pen goes to 1/8 px, then the stretched left edge to a whole px, and the move goes on to the next pen before that is rounded. All 194 glyphs of the "pixel" lines are right; "RS" and `avm2_zone_pens` were held out of the fit. "subpixel" (1/4 px, then 1/3 px): 156 of 156.
2. **Version 9 changes the half pixel, version 10 the direction of a half.** Up to 8, all text stands half a px further right and up. Up to 9, a half in the field's own place goes to the even px; from 10 on, and in AVM2, up. Session 33's "12 or less" is refuted.
3. **Fonts with equal outlines share the zones of the one drawn first**: done in both VMs. The 168 to 336 channels by which the second text seemed to differ are the row above reaching into the compared window; the texts are equal.
4. **The last two columns of both `_static` rows are right** (31,803 to 168 and 11,748 to 345 channels; every one left is off by one level).
5. **`acid-text` is Flash's picture exactly, `acid-chars` but for 3 channels off by one level.** `acid-text-4` and `acid-text-escape` have only single levels left. They still FAIL: their limit is 0, and the first two have goldens that are not Flash's.
6. **`acid-text-x` is unchanged and `acid-text-6` frame 5 slightly worse** (sum +744 against Flash). See "Not finished".
7. **No verdict flips** on either axis. One failing row gets worse against its golden and better against Flash: `avm2/sprite_with_frames`.
8. Found on the way: **"advanced" text is cut 3 px below its field**, not at it.

## Mechanism

- **Place**, `lqa_glyph` (`SWFModernRuntime/src/rendering/render_webgpu.c:8248`). T = place of the text object, pen = place of the glyph in it, zones in px, sx = stretch in x.
  - T to a whole px (`:8261`). HIGH: to 1/4 px, then a half up (version 10 or more) or to even (9 or less). LOW: straight to a whole px, a half to even, at every version.
  - `edge = round8(pen + late) + sx * left + .5`, `p = round(edge)` (`:8277`); `late += p - edge + (sx - 1) * advance`, "pixel" in fields only. "subpixel" and static text hand nothing on.
  - The base line goes to a whole px of the stage, a half to the even one, not relative to the field.
  - Version 8 with zones and a grid fit: the edge is rounded from .505 px further right, and the glyph drawn .005 px back on both axes. With "none" it is .5 px.
- **What reaches it:** `tag.c:11484` and `avm2_glyph_late` no longer cut a "pixel" pen to whole twips; the exact advances count.
- **Shared zones:** `lowq_zone_font` (`tag.c:112`), `avm2_zone_font` (`avm2_display.c:22647`): same glyph count, same em, every outline equal; first use decides. `ng_font_zone_row` and `ng_font_get_glyph_count` (`ng_shared.c:741`, `:746`) replace `ng_font_has_zones`. The weight stays each font's own (`avm2_text_zones_hints` agrees).
- **Lower edge:** `tag.c:10725`, `avm2_display.c:23020`.
- `font_zones.hpp` and the rest of `SWFRecomp/` are unchanged.

## Evidence

All `text_ties` and session 33 zone captures are `direct_shot.py` (the movie is the root), HIGH, Linux. Wrong channels against Flash; every channel still wrong is off by one level. Measured before the merge of w1-curve-steps; the rows below repeat some of them after it with the same counts.

| capture | before | after | | capture | before | after |
|---|---|---|---|---|---|---|
| ties_Tl_as3 | 7,788 | 288 | | same_1 to same_5_as3 | up to 13,968 | 0 |
| ties_gf_as3 | 20,004 | 312 | | same_1_v8 | 3,120 | 96 |
| ties_RS_as3 (held out) | 4,020 | 240 | | same_2_v8 | 48 | 48 |
| ties_gf_v10 | 181,044 | 312 | | same_3_v8 | 19,632 | 192 |
| ties_RS_v10 (held out) | 196,086 | 240 | | same_4_v8, same_5_v8 | 16,536 | 96 |
| ties_Tl_v9 | 106,920 | 504 | | avm1_zone_sizes | 52,368 | 138 |
| ties_gf_v9 | 181,260 | 366 | | avm2_zone_sizes | 34,614 | 195 |
| ties_RS_v9 (held out) | 197,040 | 240 | | avm2_zone_parts | 20,880 | 0 |
| ties_Tl_v8 | 41,262 | 267 | | avm2_zone_big | 66 | 66 |
| ties_gf_v8 | 45,960 | 240 | | avm2_zone_hints | 99 | 99 |
| ties_RS_v8 (held out) | 48,060 | 360 | | | | |

**LOW:** `acid-text` and `acid-chars` fix the rule (383.45 is 383, 199.5 is 200, 12.5 is 12). Held out: the LOW capture `session30-fanout-reports/pre-launch-oracles/sprite_with_frames/lnx.low.png`, whose text at .45 px goes from 2,410 wrong channels (sum 102,896) to 1,990 (9,500), like the block beside it.

### Refuted

- **The columns show the switch:** they do not. The field is on a whole px before its glyphs are placed, so the 20 columns say only how T is rounded. The 14 sizes give the switch.
- **The bias of .04 px**, and pens on 1/4, 1/6, 1/10, 1/12, 1/16, 1/20 or 1/32 px: each misses some glyphs. Leaving the left edge unstretched misses 6 of 63 lines.
- **"1/256 px or 2/256 px less far"** in old movies (session 33): it is .005 px.
- **"LOW: .45 px goes up"** (session 33): that came from the golden of `sprite_with_frames`, which was recorded at HIGH (its square is our HIGH picture exactly).

## Headline rows

Wrong channels / off by more than 10 / sum of the differences. All traces PASS on both legs.

| row | against | before | after | verdict |
|---|---|---|---|---|
| acid/acid-text | Flash | 4149 / 3870 / 437526 | **0 / 0 / 0** | |
| | golden | 18954 / 11952 / 2067366 | 18522 / 10965 / 1748760 | FAIL, FAIL |
| acid/acid-chars | Flash | 726 / 681 / 84621 | **3 / 0 / 3** | |
| | golden | 3075 / 2523 / 496623 | 3024 / 2430 / 474021 | FAIL, FAIL |
| acid/acid-text-4 | Flash (Linux) | 1605 / 1497 / 169803 | 57 / 0 / 57 | |
| | golden | 1611 / 1497 / 169809 | 63 / 0 / 63 | FAIL, FAIL |
| acid/acid-text-escape | golden = Flash | 560 / 520 / 47844 | 8 / 0 / 8 | FAIL, FAIL |
| acid/acid-text-x | golden = Flash | 894 / 831 / 44694 | the same | FAIL, FAIL |
| acid/acid-text-6 `output` | golden = Flash | 6735 / 675 / 31851 | the same | FAIL, FAIL |
| acid/acid-text-6 `frame5` | Flash | 357 / 339 / 23895 | 357 / 345 / 24639 | |
| | golden | 276 / 276 / 33972 | 276 / 276 / 34440 | FAIL, FAIL |
| acid/acid-textfield | golden | 7259 / 5193 / 490635 | 5723 / 3663 / 266703 | FAIL, FAIL |
| acid/acid-text-5 | golden | 350526 / 153906 / 25547670 | 346209 / 149817 / 25127265 | FAIL, FAIL |
| avm2/sprite_with_frames | golden (HIGH) | 3983 / 373 / 19333 | 4493 / 1690 / 113379 | FAIL, FAIL |

## Regression rows

Wrong channels; all PASS. The first four limits are lowered to the *after* figure.

| row | before | after |
|---|---|---|
| avm1_text_zones | 42087 | 2499 |
| avm2_text_zones | 8232 | 2502 |
| avm1_text_zones_static | 31803 | 168 |
| avm2_text_zones_static | 11748 | 345 |
| avm2_text_ties (new) | | 288 |
| avm1_text_ties_v9 (new) | | 366 |
| avm1_text_ties_v10 (new) | | 312 |
| avm1_text_same_fonts (new) | | 96 |
| avm2_text_same_fonts (new) | | 0 |
| avm2_text_clip (new) | | 195 |

**Byte-equal pictures on both legs:** `lowq_static_text` (version 8, 2277, so the version rule holds there), `lowq_avm2_text`, `avm1_` and `avm2_advanced_text`, `avm1_` and `avm2_draw_advanced`, `avm1_` and `avm2_draw_text`, `avm1_` and `avm2_text_mask`, `avm2_advanced_hints`, `avm2_text_high`, `avm2_text_zones_hints`, `avm2_text_zones_big`, `avm2_turned_text`, `avm1_textfield_layout_v8`; `acid` (18 pictures), `acid-color-0`, `acid-textfield-scroll`, `flash_text_TextField2`, `visual/fonts/duplicate_font`, `visual/fonts/glyph`, `visual/definefont4`.

**Completeness:** I searched every SWF of the corpus for "advanced" text (CSMTextSettings, `antiAliasType`). All 34 existing rows that have such text and a picture were run on both legs, so the ledger should be whole.

**Render canary, a part of it:** 63 `regression/` members outside the ledger, before against after: 63 identical, no change of a trace or picture verdict. The 25 whose names speak of text, fonts or fields, and 38 others drawn at random from its shapes, masks and strokes. The whole list was not run. Members: `avm1_edittext_placed_cxform`, `avm1_edittext_rotated_borders`, `avm1_edittext_rotated_color`, `avm1_edittext_rotated_glyphs`, `avm1_edittext_rotated_paragraph`, `avm1_edittext_scaled_glyphs`, `avm1_edittext_wordwrap_render`, `avm1_field_variable_loaded`, `avm1_field_variable_v8`, `avm1_glyph_from_origin_high`, `avm1_glyph_from_origin_low`, `avm1_long_text_layout`, `avm1_parent_child_text`, `avm1_scrollrect_text_high`, `avm1_scrollrect_text_low`, `avm2_definetext_matrix`, `avm2_edittext_selection_cxform`, `avm2_textline_cff_color`, `avm2_textline_cff_layer`, `avm2_textline_cff_steps`, `avm2_textline_normal`, `avm2_textline_normal_high`, `avm2_textline_shaping`, `lowq_glyph_probe_df3`, `text_curved_mask_high`, `avm1_applyfilter_glow`, `avm2_morph_paints_low`, `avm2_mask_edges_low`, `avm1_clip_blends_low`, `lowq_curve_probe`, `lowq_tsnap_tie_probe`, `avm1_loaded_image_high`, `avm1_root_edges_v05_low`, `avm1_clip_backgrounds_low`, `avm1_curve_steps_v13_high`, `lowq_pen_ties`, `avm2_bitmap_objects_high`, `avm2_turned_layers_high`, `avm2_turned_layers_low`, `avm1_cxform_override_overflow`, `avm2_invisible_paint_low`, `avm1_morph_ties_low`, `avm1_script_cached_low`, `avm2_turned_masks_high`, `avm2_translucent_bitmap_high`, `avm1_scrollrect_root_high`, `lowq_flat_probe`, `avm1_many_curves_low`, `avm2_turned_vary_low`, `scene_edges_high`, `avm2_child_shapes_high`, `avm2_morph_bitmap_stroke_high`, `avm2_turned_vary_high`, `avm1_morph_shapes_low`, `avm1_attach_bitmap_high`, `avm2_enlarged_bitmap_low`, `lowq_joins2_probe`, `avm2_turned_bitmap_high`, `lowq_scrollrect_crop`, `avm2_minified_bitmap_high`, `lowq_cap_probe`, `lowq_scaled_strokes_1_5x`, `avm1_morph_gradient_spread_high`.

**No-graphics:** 41 of the rows above (all but `acid-color-0`, `definefont4`, `glyph` and `away3d_advanced_shallow_water_demo`) pass their traces with the patch. This was before master was merged.

**Browser:** not linked. The packaged emcc here is 3.1.6, which does not know `STACK_SIZE`. The four changed files compile with it (`tag.c`, `avm2_display.c`, `render_webgpu.c` with `USE_WEBGPU`; `ng_shared.c` both ways; WebGPU headers from the Dawn install). **The coordinator should run the link.**

## EXPECTED-FLIP LEDGER

- **Trace axis:** nothing.
- **Pixel axis, verdicts:** nothing flips. Six new rows PASS.
- **Pixel axis, `outliers` that move:** `from_shumway/acid/` `acid-text` 18954 to 18522, `acid-chars` 3075 to 3024, `acid-text-4` 1611 to 63, `acid-text-escape` 560 to 8, `acid-text-5` 350526 to 346209, `acid-textfield` 7259 to 5723; `acid-text-6` `frame5` keeps 276 with another picture; `avm2/sprite_with_frames` 3983 to **4493**; `avm2/away3d_advanced_shallow_water_demo` 3612 to **3615** (measured before the merge); the four `_text_zones` rows as above.

## Not finished

- **`acid-text-x`** (100 px, "pixel", `xXx`). Flash draws the first `x` with its left edge at 177 2/3 px (that place leaves 2 wrong channels, 177.65 leaves 238), which is the third of a pixel of "subpixel". The other letters stand on whole px. By our rule the first goes from 177.643 to 178. One glyph is no basis for a rule; the capture below is.
- **`acid-text-6` `frame5` and `acid-textfield`:** what is left was not analysed. `acid-text-6` has "subpixel" static text of about 3 px, smaller than anything in the captures (8 px).
- **When fonts are "the same"** is implemented as equal outlines, glyph count and em. The captures fit that, but they hold no pair that differs in one of these.
- **Version 9 or less in AVM2** follows the rule of AVM1. No capture has it.

## Candidate for `flash_fixes`

`avm2/sprite_with_frames`: the test asks for LOW, the golden shows HIGH. Session 30's `lnx.low.png` shows LOW but is of another frame, so it needs a LOW capture of the graded frame.

## New unclaimed leads

- The single levels left (48 to 504 channels per picture) and the ramp of `duplicate_font` belong to `w1-font-ramp`.
- The side and upper edges of a field with "advanced" text may be 3 px further out as well.

## LOCAL ORACLE REQUESTS

No SWFs are attached; `make_probes.py` of `text_ties` makes 1, 3 and 4 with small changes. All with `direct_shot.py`.

1. **Large "pixel" text:** `ties_Tl` with sizes 48 to 140 px in steps of 4, AVM2, HIGH; and the same with the first letter repeated ("TlT"). Settles `acid-text-x`.
2. **Fonts that are nearly the same**, as `same_3`: one point of one glyph moved; one glyph more; other advances only; another em with scaled outlines.
3. **A half at LOW:** `ties_Tl` at LOW, versions 8, 9, 10 and AVM2.
4. **Field edges:** "advanced" text that overhangs its field on the left, right and top.
5. **`avm2/sprite_with_frames`** at LOW, the graded frame.
