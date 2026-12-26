Status: FINAL. Slot `w1-pixel-small`, wave 1, session 34. Base: `origin/master` `f2d065a2`, merged; every headline number below was measured on that merged tree.

# w1-pixel-small: four small picture faults at HIGH and LOW

## Verdicts

1. **`hqs_cxform_alpha`: a real fault, repaired.** A noted colour transform above one of the movie's own slots made that slot count as opaque. A translucent pen over a gradient was wrong by up to 64 levels; now by 2 at most.
2. **A nested clip with a blend mode loses its `scrollRect` and its `setMask`: true for every mode but normal, repaired.** About 155,000 channels wrong before, some 300 now. The two crop goldens leave out ALPHA and ERASE children with an alpha of their own, which differ for another reason (lead 1).
3. **"Blur alone": refuted.** Every filter starts a new sum: blur, a blur of 0, colour matrix, drop shadow and glow, in AVM1 and AVM2, at root version 8 and 13. An object that is only cached does not. Repaired. **It costs two pictures a little:** see "Priced losses".
4. **x.45 px at LOW: the root's version does not explain it, and there is no difference between a direct capture and the wrapper.** .45 goes down in both, .5 goes to the even px. Text fields in movies of version 10 or more are the exception: there .5 goes up, on the stage, in clips and in `BitmapData.draw`. Repaired. One .45 still goes up, in a field whose font has alignment zones (`avm2/sprite_with_frames`); I kept the 1/8 px step for that case alone, and one movie is all it rests on.

## New files

All under `ruffle-tests/tests/swfs/regression/`:
- `_lib/small_pixels.py`, the generator of every fixture below. It keeps an existing `test.toml`, because the budgets are written by hand.
- 15 fixtures, each with `test.swf`, `test.toml`, `output.txt`, `output.expected.png`: `regression/avm1_field_places_low`, `regression/avm1_field_places_v8_low`, `regression/avm1_nested_blend_crop_high`, `regression/avm1_nested_blend_crop_low`, `regression/avm1_sum_after_blur_high`, `regression/avm1_sum_after_glow_high`, `regression/avm1_sum_after_matrix_high`, `regression/avm1_sum_after_shadow_high`, `regression/avm1_sum_before_blur_high`, `regression/avm1_translucent_fills_high`, `regression/avm1_twip_places_v13_low`, `regression/avm1_twip_places_v8_low`, `regression/avm2_sum_after_blur0_high`, `regression/avm2_sum_after_matrix_high`, `regression/avm2_twip_places_low`.

Beside this report: `w1-pixel-small/make_probes.py` (67 movies), `shoot_all.sh`, and `test.toml` and `output.txt` of the first 50 movies.

Changed: `render_webgpu.c`, `render_webgpu.h`, `renderer.h`, `root_version.h`, `tag.c`, `action.c`, `avm2_bitmap.c`, `avm2_display.c`; `regression/README.md` (5 rows), `regression/_lib/abcasm.py` (`sealed=` for `Movie`), `render_canary_tests.txt` (15 lines).
The patch was made with `--binary`, so it holds the fixtures' PNG and SWF files too.

## Headline rows, before and after

Channels that differ from the golden, in brackets those off by more than 2 levels. Before = clean `f2d065a2`, after = this branch, same box, `--mode=graphics`. Every golden of a new row is a Flash Player 32 picture taken with `direct_shot.py` (the movie is the root). On clean master the new rows pass on the trace, and 11 of the 15 fail on the picture; `sum_after_blur`, `sum_before_blur`, `field_places_v8` and `twip_places_v8` pass there too and guard what was already right.

| Row | before | after |
|---|---|---|
| `regression/avm1_field_places_low` | 6,048 (6,012) | 0 (0) |
| `regression/avm1_field_places_v8_low` | 0 (0) | 0 (0) |
| `regression/avm1_nested_blend_crop_high` | 158,257 (157,745) | 343 (279) |
| `regression/avm1_nested_blend_crop_low` | 155,506 (155,440) | 264 (198) |
| `regression/avm1_sum_after_blur_high` | 0 (0) | 0 (0) |
| `regression/avm1_sum_after_glow_high` | 2,463 (0) | 108 (0) |
| `regression/avm1_sum_after_matrix_high` | 2,228 (0) | 49 (0) |
| `regression/avm1_sum_after_shadow_high` | 2,538 (1) | 135 (0) |
| `regression/avm1_sum_before_blur_high` | 273 (0) | 273 (0) |
| `regression/avm1_translucent_fills_high` | 5,812 (4,587) | 2,377 (0) |
| `regression/avm1_twip_places_v13_low` | 4,932 (4,914) | 864 (864) |
| `regression/avm1_twip_places_v8_low` | 504 (504) | 504 (504) |
| `regression/avm2_sum_after_blur0_high` | 2,561 (0) | 0 (0) |
| `regression/avm2_sum_after_matrix_high` | 2,228 (0) | 49 (0) |
| `regression/avm2_twip_places_low` | 4,530 (4,512) | 744 (744) |
| `from_shumway/bitmapbuttons` | 21,042 (0) | 21,063 (0) |
| `from_shumway/acid/acid-chars` | 3,075 (2,568) | 3,024 (2,484) |
| `from_shumway/acid/acid-text` | 18,954 (12,219) | 18,954 (12,219) |
| `from_shumway/acid/acid-text-5` | 350,526 (156,888) | 347,076 (153,450) |
| `avm2/sprite_with_frames` | 3,983 (2,515) | 3,983 (2,515) |
| `regression/avm2_text_zones_static` | 11,748 (10,740) | 11,748 (10,740) |
| `visual/edittext/edittext_selection_color`, 16 pictures together | 1,920 | 12,270 |

## Priced losses

Both come from verdict 3, both stay inside their limits (tolerance 4), so no row flips.
- `visual/edittext/edittext_selection_color`: over its 16 pictures 1,920 channels off before, 12,270 after, by 1 or 2 levels. The glow's own surroundings became exact; the fields drawn after it became one level too light.
- `from_shumway/bitmapbuttons`: 21 channels more, by 1 level.

The reason, as far as the pictures show it: Flash repaints only what changed. In the 12 `later_*` movies everything drawn in one frame follows the new rule (0 off for the blur), also when the picture is taken five frames later. What is drawn in a later frame than the filtered object does not (258 channels off when one disc moves, 478 when the shapes are placed later, by 1 level). For a blur clean master is off by exactly the same 258 and 478, so this gap is older than my change; my change extends it to the other filters. To close it, the scene's sum would have to follow Flash's repaint rectangles. The comment at `scn_break` says so.

## Item 3, movie by movie

Outside the filtered square Flash's pictures with any filter first are equal byte for byte. A filter drawn last changes nothing outside its square. What is left after the repair lies inside the square, by one level: glow first 108, glow last 307, drop shadow last 340 (557 before), colour matrix last 97 (unchanged), blur of 0 last 0 in AVM2 (348 before) and 26 in AVM1.

## Item 4, advanced text fields

`advfield_*` (fonts without zones): versions 10, 12, 13 and AVM2 are equal byte for byte, in all three grid fits: .45 down, .5 up. Version 8 sends .5 to the even px. Ours is exact at 8 and 13. At 10 and 12 it is not (47,628 off): `lqa_glyph` still moves everything by half a px below version 13, and that should be below 9. I left it, because `w1-text-ties` has that change on its branch.

## Regression suite and canary

- Before the merge, against clean `0a73f053`: 287 tests that hold a filter, a blend mode, a crop or text. All pass. Of the old rows five moved: the four named in the ledger, and one fault of mine (next line).
- The same for the 220 canary tests left over: 254 pictures, all equal to clean master's. All pass but `regression/avm2_gradient_focal_steps`, which is red on purpose, before and after.
- The fault: `regression/avm2_text_zones_static` went from 11,748 to 28,356, because I sent a half to the even px for static text at HIGH as well. Repaired; it is back at 11,748.
- After that repair and the merge of the curve steps (`38954d7e`) I ran again all rows that can hold advanced text, the LOW text rows and the new rows, 78 tests. All pass. No old row moved except the four; `avm1_advanced_text` and `avm1_text_mask` differ from the old base because of the curve steps now on master, not because of this patch.
- After the merge of `f2d065a2` I ran the 22 headline rows once more on both trees: the same numbers, all pass; `regression/avm1_mouse_switch` passes too.
- In no-graphics mode `avm1_field_places_low` and `avm2_twip_places_low` pass on the final tree, `avm1_twip_places_v13_low` before the merges. The rest was not run there.
- **Not checked: the browser build** (no emcc here). Changed code that a browser compiles: all of `render_webgpu.c`, `tag.c` and `avm2_display.c` above; no `#ifdef` arm was added or removed. Please run the `three_boxes` link test.
- No recompiler change. `avm2_display.c` and `avm2_bitmap.c` changed, so grade with `categories=full`. `action.c` and `avm2_bitmap.c` are also compiled without graphics, so add the no-graphics leg.

## EXPECTED-FLIP LEDGER

- **Trace axis:** no flips. 15 new rows, all pass.
- **Picture axis:** no old row flips. 15 new rows, all pass: `regression/avm1_field_places_low`, `regression/avm1_field_places_v8_low`, `regression/avm1_nested_blend_crop_high`, `regression/avm1_nested_blend_crop_low`, `regression/avm1_sum_after_blur_high`, `regression/avm1_sum_after_glow_high`, `regression/avm1_sum_after_matrix_high`, `regression/avm1_sum_after_shadow_high`, `regression/avm1_sum_before_blur_high`, `regression/avm1_translucent_fills_high`, `regression/avm1_twip_places_v13_low`, `regression/avm1_twip_places_v8_low`, `regression/avm2_sum_after_blur0_high`, `regression/avm2_sum_after_matrix_high`, `regression/avm2_twip_places_low`.
- **Pictures that move without a flip:** `from_shumway/acid/acid-chars`, `acid-text-5` (closer to the golden), `visual/edittext/edittext_selection_color` and `from_shumway/bitmapbuttons` (further away, above).

## Where this meets the siblings

- **`w1-text-ties`** rewrites the same lines of `lqa_glyph` (`own[c] = ...`). Take theirs for HIGH and for the half px below version 9. At LOW their branch sends every half to the even px. That is right for static text and wrong for text fields of version 10 or more, where Flash goes up: `regression/avm1_field_places_low` shows it. Keep that part of mine.
- `w1-browser-exact`: I renamed `scn_blur_ran` and `scn_blurred` to `scn_filter_ran` and `scn_filtered`; the `HIGH_SCENE` switches are untouched.
- `w1-curve-steps`: merged, no overlap in code.

## Unfinished

Nothing of the four items is open except what is named above: the repaint rectangles (needs a model of Flash's dirty regions) and the .45 of fields with zones (needs a twip movie like `advfield_*` with a font that has zones; `w1-text-ties` may already have the answer in "baselines round to the even px of the stage").

## New unclaimed leads

1. **ALPHA and ERASE children with an alpha of their own.** Flash treats the child as one group, we go shape by shape. Last row of the `crop_*` movies, about 5,000 channels. Place: `fs_alpha` and `fs_alpha_erase` in `child_layer_wgsl`, `lga_blend_groups`.
2. **Static text and text fields placed straight on the root with a colour transform are drawn opaque.** `later_text`: placed at alpha .55, Flash's darkest channel is 116, ours 0, before and after this patch. For static text `render_single_object` passes `ch->cxform_id` and never the placement's; `render_display_list` composes the two. The field's path I did not trace.
3. INVERT in an empty LAYER shows the content's colour in Flash, white here.
4. Inside a filtered square we are off by one level (item 3).
5. Static text on the stage at LOW: 1 to 2 px of the letters' outline differ (the 864, 744 and 504 left in `*_twip_places_*`).
6. Cached clips with a crop may now open a group of their own (`cab_group_note`): read in the code, not run.

## LOCAL ORACLE REQUESTS

None. All three rounds arrived and are used above.
