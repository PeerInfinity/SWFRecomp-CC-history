# w3-blend-levels: whole levels in the blend modes

Status: final. Patch: `w3-blend-levels.patch`, against `origin/master` `97eb01fd` (merged; every *after* number below is from that merge).

## Verdicts

1. **The eight rows go to nothing or almost nothing.** `darken` 5,594 -> 0, `invert` 9,076 -> 0, `screen` 9,743 -> 1, `multiply` 9,404 -> 2, `difference` 3,529 -> 3,
   `lighten` 3,528 -> 3, `hardlight` 58,277 -> 3, `overlay` 75,067 -> 1,490 channels off. Their goldens are Flash Player 32's.
2. **No row changes its verdict on either axis.** 78 picture rows and 22 trace rows (both modes) pass before and after. This is a fidelity gain, not a pass-rate gain.
3. **The formulas were not fitted to the pictures.** They are the ones the CPU twin already had from Flash's trace (`regression/avm2_blend_alpha`):
   `(s * (255 - da) + d * (255 - sa) + t) / 255`, cut, on premultiplied levels. So all eight pictures were a held-out test.
   Only ALPHA and ERASE inside a LAYER were chosen on the pictures (`d * f / 255`, cut, best of four forms).
4. **One set of formulas in three places:** the composite shader, the CPU twin, and AVM1 `draw`, which ignored its `blendMode` argument until now and calls the twin.
5. **`avm2/displayobject_blendmode` is unchanged (4,800 pixels) and nothing was fitted to it:** its golden is not Flash's exact picture. It waits for request 4.
6. **`from_shumway/acid/acid-blend-2` is better in total, but not everywhere.** At frame 15 it is worse (43,697 -> 45,072 off; sum of differences 57,576 -> 67,555), and in all five frames
   more channels are off by 2 or more. Channels over its tolerance of 20 go down in all five. What is left there is translucent paint at HIGH, which is not in Flash's integers yet.
7. **No captures had arrived when this was finished** (`wave-3-captures/` did not exist). Three new fixtures are on the branch but **not in the patch**, because they have no golden.

## New files

None in the patch. On the branch only, each waiting for its Flash capture (see "Not finished", 1):

- `ruffle-tests/tests/swfs/regression/blend_levels/` (`create_test_swf.py`, `test.swf`, `test.toml`, empty `output.txt`)
- `ruffle-tests/tests/swfs/regression/blend_levels_high/` (`test.swf`, the same movie; `test.toml`, empty `output.txt`)
- `ruffle-tests/tests/swfs/regression/avm1_draw_blend_modes/` (`create_test_swf.py`, `test.swf`, `test.toml`)

The patch edits seven runtime files and adds four rows at the end of `ruffle-tests/render_canary_tests.txt`.

## Whose goldens these are

| Rows | Golden |
|---|---|
| `visual/blend_modes/{add,subtract,darken,multiply,screen,lighten,difference,invert,hardlight,overlay}` | **Flash, LOW.** Golden, `draw()` capture and `--screen` capture (s28) are one picture, so `draw()` does not paint these ten wrongly. Windows is the same, except `hardlight` and `overlay`: 2,833 channels one level off |
| `visual/blend_modes/{alpha_no_layer,erase_no_layer,layer_alpha,layer_erase}` | Flash, `--screen` |
| `from_shumway/acid/{acid-blend,acid-blend-2}` | Flash |
| `avm2/displayobject_blendmode` | **Not exactly Flash's:** the s27 capture is within 1 at 11,200 pixels |
| `visual/blend_modes/overlay_onto_stage` | **Not exactly Flash's:** the s27 capture differs by 1 at 12,407 channels |

## What changed

`s`, `d` = premultiplied levels of the object and of what is below it; `sa`, `da` = their alphas. Every division cuts.

| Mode | t in `(s * (255 - da) + d * (255 - sa) + t) / 255` |
|---|---|
| multiply | `s * d` |
| screen | `s * (da - d) + d * sa` |
| lighten, darken | the larger, the smaller of `s * da` and `d * sa` |
| difference | the size of `s * da - d * sa` |
| invert | `(da - d) * sa + (sa - s) * (255 - da)` |
| overlay | `2 * s * d` if `2 * d <= da`, else `sa * da - 2 * (da - d) * (sa - s) - 1` |
| hardlight | the same, split on `2 * s <= sa` |

- Alpha: `sa + da * (255 - sa) / 255`. ADD and SUBTRACT: the alphas add up (seen inside a LAYER only).
- LAYER: `s + (d * (256 - sa) >> 8)`, now at HIGH too. An ALPHA or ERASE child: `d * f / 255`. The transparency of a group is cut as well.
- **A blend mode inside a LAYER or another blend mode** is now composed as one group by the same shader (`tag.c`, `avm2_display.c`, `render_webgpu_begin_child_layer`). It was drawn piece by piece.
- **AVM1 `BitmapData.draw`** honours `blendMode`, by name and by number. A transparent bitmap, or a translucent fill or line on a transparent target, is now laid over what is there. Before, it replaced it.

## Headline rows, before and after

Same box, `--mode=graphics`. "Off" = colour channels that differ from the golden at all. *Before* = `origin/master` `a41ad895`; the four commits since then
do not touch the renderer. Every row passes on both sides.

| Row that moves | Off | Better / worse |
|---|---|---|
| `visual/blend_modes/darken` | 5,594 -> 0 | 5,594 / 0 |
| `visual/blend_modes/invert` | 9,076 -> 0 | 9,076 / 0 |
| `visual/blend_modes/screen` | 9,743 -> 1 | 9,743 / 1 |
| `visual/blend_modes/multiply` | 9,404 -> 2 | 9,404 / 2 |
| `visual/blend_modes/difference` | 3,529 -> 3 | 3,526 / 0 |
| `visual/blend_modes/lighten` | 3,528 -> 3 | 3,525 / 0 |
| `visual/blend_modes/hardlight` | 58,277 -> 3 | 58,275 / 1 |
| `visual/blend_modes/overlay` | 75,067 -> 1,490 | 73,579 / 2 |
| `visual/blend_modes/overlay_onto_stage` (golden not exactly Flash's) | 33,081 -> 13,498 | 32,460 / 12,834 |
| `visual/blend_modes/layer_alpha` | 3,616 -> 87 | 3,532 / 3 |
| `visual/blend_modes/layer_erase` | 3,667 -> 78 | 3,589 / 0 |
| `from_shumway/acid/acid-blend` | 631,531 -> 68,120 | 586,919 / 22,410 |
| `from_shumway/acid/acid-blend-2` frame 10 | 36,310 -> 23,811 (over 20: 168 -> 162) | 21,152 / 12,994 |
| ... frame 15 | 43,697 -> **45,072** (176 -> 173) | 15,380 / 25,312 |
| ... frame 20 | 67,853 -> 39,870 (236 -> 232) | 45,206 / 23,274 |
| ... frame 26 | 99,224 -> 45,903 (245 -> 244) | 73,114 / 26,150 |
| ... frame 40 | 202,198 -> 74,518 (420 -> 406) | 150,288 / 28,344 |
| `regression/avm2_layer_group_alpha` | 3,616 -> 87 | 3,532 / 3 |
| `regression/avm2_layer_group_erase` | 3,667 -> 78 | 3,589 / 0 |
| `regression/avm2_layer_group_alpha_high` | 40,145 -> 17,425 | 26,767 / 2,345 |
| `regression/avm2_layer_group_erase_high` | 40,665 -> 16,944 | 27,881 / 2,363 |
| `regression/avm2_turned_more_low` | 6,591 -> 476 | 6,115 / 0 |
| `regression/avm2_turned_more_high` | 27,740 -> 21,317 | 6,717 / 157 |

Rows whose picture does not move at all (0 off unless a number is given):

- `visual/blend_modes`: `add`, `subtract`, `masked_layer_cached_children`, `shader_without_shader`, `alpha_no_layer` 115, `erase_no_layer` 115, `shader_as_mask` 826
- `avm2`: `blend_multiply_alpha`, `blend_scroll`, `blend_transform`, `bitmapdata_draw_alpha_erase`, `blend_shader_luma_lighten` 2,833, `displayobject_blendmode` 4,800
- `visual/blend_across_masks_issue_24549`

## Regression suite and canary

- **Not run as a whole** (standing rule). Every `regression/*blend*` and `*layer*` row, every `*group_alpha*` row and seven others (34 in all) were run one by one; all pass. The ones that move are in the table above.
  The other 23 do not move: `avm2_layer_group_{alpha_transparency,filtered_child,overlap_alpha}`, `layer_group_{alpha_transparency,filtered_child,in_add_alpha,overlap_alpha,overlap_erase}`, `bitmap_pool_layer_cap`,
  and `group_alpha_{filter_cm,layer_inner,multiply}` with their `avm2_` twins at 0; `group_alpha_cab` and twin 19,200; `group_alpha_layer_aadd` and twin 1,600; `group_alpha_shadow_shape_a50` and twin 132;
  `avm2_turned_layers_low` 3,028; `avm2_turned_layers_high` 27,334.
- **Canary:** not run as a whole. 22 further rows that use bitmaps, masks, filters, cached clips and `draw()` were run with `render_canary.py`; no picture moves:
  `avm2/{bitmap_subclass_properties,bitmapdata_draw_masks,graphics_bitmap_fill,stage3d_bitmap}`, `from_shumway/acid/{acid-bitmap-draw_quality_high,acid-bitmap-draw_quality_low,acid-bitmapData-draw}`,
  `visual/{bmd_draw_with_msaa_issue_10579,definefont4,scroll_rect_culling,static_text_offstage}`, `visual/cache_as_bitmap/{cab_mask_alpha,cab_mask_filters,cab_mask_transform,cab_mask_triangle}`,
  `visual/filters/{color_matrix_transparent,displacement_map}`, `regression/{avm1_bitmap_keep,avm1_turned_gradient_ties,avm2_parent_child_render,avm2_timeline_gradients,avm2_timeline_solid}`.
- **Canary list:** `darken`, `screen`, `hardlight` and `overlay` are added at the end, tier 1. `multiply` was the only one of the eight in it.
- **After the last edit** (a guard for mode numbers above 14) ten rows were run again: same pictures.

## Traces

All pass in graphics **and** in no-graphics, as they do in master's committed results; the *before* leg was not run again here.

- `avm2`: `bitmapdata_draw`, `bitmapdata_draw_alpha_erase`, `bitmapdata_draw_colortransform`, `bitmapdata_copypixels_blend`, `bitmapdata_copypixels_blend_over`, `blend_mode_null`
- `avm1`: `bitmap_data`, `bitmap_data_draw_cliprect`, `bitmap_data_draw_return_value`, `bitmap_data_draw_string_target`
- `regression`: `avm2_blend_alpha`, `avm2_blend_transparent_ends`, `avm1_flash_misc_capture`, `avm1_bitmapdata_draw_child_color`, `avm1_bitmapdata_draw_edittext`, `avm1_bitmapdata_draw_text_glyph_cx`
- `from_shumway/bitmapdata/draw-and-read`; `from_gnash/actionscript.all/BitmapData-v5` to `-v8`; `from_gnash/misc-ming.all/BitmapDataDraw`

Two checks of the new code without a golden:

- `regression/avm1_draw_blend_modes`: AVM1 draws the colours of `avm2_blend_alpha`. Of the 396 values both movies have, **396 equal what Flash traced for AVM2**; before, 24. That AVM1 does the same as AVM2 is likely, not proved (request 3).
- `regression/blend_levels` and `_high`: ten modes, over the stage and inside a LAYER, compared with the formulas above written again in Python: 0 channels off. This checks the shader, not Flash.

## Cost per pixel

- **Shader, counted by hand in the WGSL** (vector operations, multiply): about 26 before, about 27 after. Two float divisions per channel (to straight colour) go, one integer division by 255 comes. Not timed.
- **Real-time builds copy nothing more.** SCREEN, and LAYER at HIGH, stay on the blend unit there. The blend mode inside a group is refused there and drawn as before.
- **Graded builds** (`EXACT_BLEND`) copy the stage once more per SCREEN object and per LAYER at HIGH, and the group once per blended object inside a group.
- **Real-time arms checked** with `-DEXACT_BLEND=0` in the native build, before and after: `multiply` 13,111 -> 5,086 off, `acid-blend` 631,531 -> 68,120, `screen` and `layer_alpha` do not move. A browser build was not made: no emscripten here.

## EXPECTED-FLIP LEDGER

| Axis | pass -> fail | fail -> pass |
|---|---|---|
| Trace, graphics | none | none |
| Trace, no-graphics | none | none |
| Pixel | none | none |

- Grade with `categories=full`, both modes: `avm2_bitmap.c`, `avm2_display.c` and `action.c` are shared code. The recompiler is not touched, so `--recompile` is not needed.
- Pictures move in the 19 rows of the table above. A row outside it that has a blend mode or a LAYER may also move by a level or two.
- The three new fixtures are not in the patch, so no new rows. Upstream mirror used: `3901ab5e47c4b2e0d42abd686c3efa995754fad6`.

## Not finished

1. **Goldens of the three fixtures.** When the captures are in: copy the directories from this branch, put the capture in as `output.expected.png` (requests 1 and 2) or `output.txt` (request 3),
   and add a line for each to `regression/README.md`. The two pictures have tolerance 0. If one is off, compare per mode: columns are modes, the upper row is over the stage, the lower one inside a LAYER.
2. **`overlay`, 1,490 channels.** Where the object painted colour of alpha 0 (the clear end of its gradient), Flash still takes 1 off a bright backdrop. We skip such pixels.
   To finish: mark paint of alpha 0 in the layer, as `fs_alpha_mark` does for ALPHA, without putting the mark into the colour.
3. **`displayobject_blendmode`, 4,800 pixels.** Needs request 4 first.
4. **Translucent paint at HIGH** (`acid-blend-2`, `avm2_layer_group_*_high`). `EXACT_BLEND`'s `over_draw` is LOW only; the same integers are needed at HIGH.

## New unclaimed leads

- **Translucent `DefineBitsLossless2` bitmaps come out too dark.** The recompiler (`SWFRecomp/src/swf.cpp`, about line 2660 to 2745, formats 3 and 5) passes on premultiplied colours as if they were straight, and the renderer multiplies again. Found while making the first fixture.
- **AVM1 `draw` still ignores `colorTransform` for a bitmap source,** and draws ALPHA and ERASE of a clip as normal.
- **`overlay_onto_stage` may need a `flash_fixes` entry.** Of the 13,498 channels left, exactly 12,407 are 254 in ours and 255 in the golden, the number by which Flash's s27 capture differed from it. Request 5 would settle it.
- **`group_alpha_cab`, 19,200 channels** off by 1 or 2, in both twins: a cached clip under a transparency group. Not looked into.

## LOCAL ORACLE REQUESTS

All at the quality of the row's `test.toml`, tick 1, Linux. Results go to `wave-3-captures/blend_modes/`. **Use the SWFs as they are on this branch now;** the movie of 1 and 2 changed after the first push (16,607 bytes).

1. FLASH: `ruffle-tests/tests/swfs/regression/blend_levels`, image, direct, `--screen`, LOW. Golden.
2. FLASH: `ruffle-tests/tests/swfs/regression/blend_levels_high`, image, direct, `--screen`, HIGH. Golden.
3. FLASH: `ruffle-tests/tests/swfs/regression/avm1_draw_blend_modes`, trace, direct. Golden.
4. FLASH: `avm2/displayobject_blendmode`, image, direct, `--screen`, LOW.
5. FLASH: `visual/blend_modes/overlay_onto_stage`, image, direct, `--screen`, HIGH.
