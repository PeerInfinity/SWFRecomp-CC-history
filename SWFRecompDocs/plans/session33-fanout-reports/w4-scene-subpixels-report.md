# w4-scene-subpixels: Flash adds up a pixel at HIGH once for the whole scene (IMPLEMENTATION, pixels)

Status: final. Base: `origin/master` = `3974aed1`, merged into the branch. "Before" is that master, "after" the branch, both on the same box.

## Verdicts

1. **GO, separate opaque objects share the 16 sub-pixels.** `acid-mask` 01, 05, 10: 332 / 552 / 580 channels off to 0 / 48 / 0. `acid-shapes` 709 to 36.
2. **GO, translucent paint is blended per sub-pixel, in whole levels.** `text_curved_mask_high` 52,848 to 1,266, `acid-video` 60,318 / 57,486 / 59,406 to 70 / 72 / 116. In `edittext_selection_color`, Flash's field 6 goes from 13,410 to 3,018.
3. **GO, a field's border and background are in the same sum.** `cache_as_bitmap/edittext_selection` 02 goes from 12 to 0 and passes again.
4. **PARTIAL, over bitmaps and gradients.** `acid-blend-2` only goes from 74,518 to 74,220 (picture 40), `avm2_layer_group_alpha_high` from 8,155 to 6,539. Opaque edges over them are right; translucent paint over them is still blended by the GPU.
5. **Two pictures will turn red: `regression/avm1_edittext_placed_cxform` and its AVM2 twin** (19 to 27 outliers, limit 19). Their golden is Ruffle's exporter; Flash inks the pixel in question differently (see "The border's far corner").
6. **Two pictures move away from a Flash golden; both still pass.** `regression/avm2_turned_masks_high` goes from 12,500 to 12,503 channels, by one level. `avm2/displayobject_getbounds_shape` is the larger: its count stays at 505, but 316 of those channels get worse, by up to 57 levels. Our box there is half a pixel too narrow; see "Pictures that got worse".
7. **Cost: 0.9 to 8.5 ms of CPU a frame, so it stays off in real-time builds.** Build switch `HIGH_SCENE` (1 only with `OFFSCREEN_RENDER`), run-time switch `SWF_HIGH_SCENE=0`. LOW does not change.

## New files

- `w4-scene-subpixels-report.md`, `w4-scene-subpixels.patch`
- `w4-scene-subpixels/scene_edges.swf`, `make_scene.py`, `.gitignore` (the movie of the oracle request; the `.gitignore` is its allow rule)

No new source file and no new fixture. Changed: `render_webgpu.c`, `render_webgpu.h`, `renderer.h`, `stroke_snap.h`, `tag.c` (`textfield_render_cb`), `avm2_display.c` (`avm2_render_text`), `render_canary_tests.txt` (5 members).

## The model

Every target has 16 sub-pixels per pixel:

- opaque paint replaces the colour of each sub-pixel it covers;
- translucent paint of colour `c` and alpha `a` gives `p = c * (a + 1) >> 8`, then `d = p + (d * (256 - a) >> 8)`;
- at the end the pixel is the sum of its 16 colours, `>> 4` (cut, not rounded).

It was tried first in an offline script on the scanned spans of our own renderer, against Flash goldens. The script gave `acid-mask` 0 / 48 / 0 and `text_curved_mask_high` 1,266; the renderer then gave the same numbers.
The model has no fitted constant, so I did not split the goldens into a fitting and a held-out set. The check is the sweep below, over pictures the script never saw.

Where Flash averages:

- **A cached object (`cacheAsBitmap`) is averaged by itself**, then laid on the target. `avm2_group_alpha_cab` 19,200 to 0.
- **A layer (blend mode) is not averaged first: it carries its sub-pixels onto the target.** The brief allowed this only if a capture shows it. Both ways were built, and carrying was nearer Flash in all 7 layer pictures compared.
- Filters and `draw()` are averaged at their own end, as before.

## How it works

The GPU draws as before. Beside it, `scn_*` keeps a CPU copy of each open target: one colour per pixel, 16 at an edge, or "not known".
Where the GPU's colour is wrong, one instanced draw without blending sets the right one, before anything reads or covers those pixels (`scn_flush`).

What only the GPU knows (a filter's output, a bitmap, a gradient) is "not known". Before the first opaque edge falls on it, the target is copied once, and the shader adds the copy's sub-pixels to the known ones (`scn_hold`, at most 16 copies a frame).
Draws under a partial scissor and masks the scan does not follow also count as "not known" and keep the old picture.

## Results: the headline rows

Channels off the golden (sum of the differences). They were run on the merged tree.

| test | picture | before | after | golden |
|---|---|---|---|---|
| `from_shumway/acid/acid-shapes` | output | 709 (10,017) | 36 (282) | Flash |
| `regression/text_curved_mask_high` | output | 52,848 (61,798) | 1,266 (9,891) | Flash Player 32 |
| `regression/avm2_layer_group_alpha_high` | output | 8,155 (13,439) | 6,539 (6,764) | Flash Player 32 |
| `regression/avm2_layer_group_erase_high` | output | 7,740 (12,873) | 6,123 (6,309) | Flash Player 32 |
| `regression/avm2_mask_edges_high` | output | 11,822 (12,093) | 3,308 (3,579) | Flash Player 32 |
| `regression/avm2_child_shapes_high` | output | 4,448 (4,490) | 8 (8) | Flash Player 32 |
| `from_shumway/acid/acid-child` | frame5 | 159 (1,806) | 0 (0) | not Flash |
| `from_shumway/acid/acid-child` | output | 45 (210) | 0 (0) | not Flash |
| `from_shumway/acid/acid-blend-2` | output.10 | 23,811 (39,520) | 22,641 (36,804) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.15 | 45,072 (67,555) | 44,175 (64,115) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.20 | 39,870 (63,597) | 39,222 (59,790) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.26 | 45,903 (72,698) | 45,613 (71,159) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.40 | 74,518 (153,979) | 74,220 (152,181) | Flash (exact) |
| `visual/edittext/edittext_selection_color` | air__air.focused_1 | 13,140 (13,140) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_2 | 13,212 (13,212) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_3 | 13,140 (13,140) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_4 | 13,164 (13,164) | 168 (168) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_5 | 13,188 (13,188) | 96 (96) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_6 | 5,766 (5,766) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_7 | 16,902 (16,902) | 4,014 (4,014) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.unfocused | 13,140 (13,140) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_1 | 10,872 (10,890) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_2 | 10,800 (10,818) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_3 | 10,872 (10,890) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_4 | 10,848 (10,866) | 3,042 (3,042) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_5 | 10,902 (10,920) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_6 | 13,410 (13,410) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_7 | 8,970 (8,988) | 1,056 (1,056) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.unfocused | 10,872 (10,890) | 3,018 (3,018) | upstream, per player |
| `visual/cache_as_bitmap/edittext_selection` | output.02 | 12 (12) | 0 (0) | Flash (exact) |
| `from_shumway/acid/acid-mask` | output.01 | 332 (956) | 0 (0) | Flash |
| `from_shumway/acid/acid-mask` | output.05 | 552 (2,668) | 48 (708) | Flash |
| `from_shumway/acid/acid-mask` | output.10 | 580 (5,408) | 0 (0) | Flash |

Headline rows with no change: `regression/blend_levels_high`, `regression/avm2_arc_joins_high`, `from_shumway/acid/acid-clip-2`. `cache_as_bitmap/edittext_selection` 01 and 03 were 0 and stay 0.

## Cost

101 frames, frames 6 to 100 averaged, thread CPU time, `-O2`, median of 3 runs on an idle box. "Scene" is the time inside `scn_*`; "thread" is the whole main thread, software GPU submission included. Measured before the last merge, which did not touch `scn_*`.

| movie | thread, off (ms) | thread, on (ms) | scene alone (ms) | corrected runs a frame (16 bytes each) | copies |
|---|---|---|---|---|---|
| `scan_static_20` | 0.17 | 2.57 | 2.32 | 4,731 | 0 |
| `scan_text_20` | 1.75 | 3.37 | 1.46 | 1,677 | 0 |
| `scan_text_mask` | 0.33 | 1.36 | 0.92 | 5,914 | 0 |
| `scan_moving_300` | 7.45 | 16.60 | 8.42 | 19,971 | 0 |
| `scan_gradient_300` | 36.2 | 43.1 | 7.0 | 1,000 | 0 |

- With the scene off, the hooks cost 0.005 to 0.2 ms.
- The absolute times are not comparable with `w1-high-scan-cost`'s table: that one skipped the GPU draws.
- No movie here needs a ground copy, so the cost of a copy is not measured. Neither is the time on a real GPU.
- **Cheapest saving for a real-time build:** a still scene is worked out again every frame. Keeping the corrections while the frame's draws hash the same would take most of the 2.3 ms of `scan_static_20` away. I did not build it.

## Checks

| check | result |
|---|---|
| HIGH, 295 tests, before and after | 405 pictures, 133 move; pictures passing 393 to 394, failing 5 to 4, 7 ignored both times |
| LOW, 14 tests, 21 pictures | byte-identical (before the last merge) |
| LOW, compiled code against the new master | apart from one new function that returns 0 there, only its two callers differ: `textfield_render_cb` and `avm2_render_text` |
| no-graphics, `tag.c`, `tag_stubs.c`, `avm2_display.c` | object files identical, so no no-graphics leg is needed for this patch |
| `SWF_HIGH_SCENE=0`, 12 tests, 35 pictures | all equal master (before the last merge) |
| `-DHIGH_SCENE=0`, 5 tests, 9 pictures | all equal master (before the last merge) |
| `SWF_HIGH_SCAN=2`, the same 12 tests | same direction; less exact, as its edges are (`acid-shapes` 880, `text_curved_mask_high` 30,479) |

The regression rows at HIGH are part of the sweep, with their budgets. I did not run the canary tool over its whole list: its HIGH members are in the sweep, and LOW rests on the sample and the compiled code.

## EXPECTED-FLIP LEDGER

**Trace:** none. All 295 HIGH tests pass their trace before and after.

**Pixels:**

| picture | before | after | why |
|---|---|---|---|
| `from_shumway/acid/acid-mask` output.01 | fail (52 outliers, limit 20) | pass (0) | Flash golden |
| `from_shumway/acid/acid-mask` output.10 | fail (212, limit 20) | pass (0) | Flash golden |
| `visual/cache_as_bitmap/edittext_selection` output.02 | fail (12, limit 8) | pass (0) | Flash golden |
| `regression/avm1_edittext_placed_cxform` output | pass (19, limit 19) | **fail (27)** | exporter golden, request 1 |
| `regression/avm2_edittext_placed_cxform` output | pass (19, limit 19) | **fail (27)** | exporter golden, request 1 |

Every other picture keeps its verdict. Pictures that move without a flip are in the table at the end.

## The border's far corner

The bottom right pixel of a field's border was inked 12 of 16 sub-pixels. Flash's exact goldens (`avm2/edittext_autosize_align` and others) have 111 of 255 there, which is a square of 3 x 3 sub-pixels.
With that, `edittext_autosize_*`, `edittext_justify`, `edittext_negative_bounds`, `edittext_selection_font_size`, `leading_embedded_font` and `line_vertical_align` are exact.

- **Between two pixels Flash inks more, 10 to 16 sub-pixels**, so the square is used only for fields on whole pixels. The others keep the old corner. Measured table: lead 1.
- **Goldens from Ruffle have other values there** (95, or 64 from the exporter). That turns the two `placed_cxform` rows red. I did not raise their limit; they need a Flash golden (request 1).

## Pictures that got worse, in part

Channels that moved away from the golden, although the total of the picture fell (except in the first four rows, where it rose):

| test | picture | closer | farther | by at most | were right before |
|---|---|---|---|---|---|
| `avm2/displayobject_getbounds_shape` | output | 0 | 316 | 57 | 0 |
| `regression/avm1_edittext_placed_cxform` | output | 0 | 8 | 47 | 8 |
| `regression/avm2_edittext_placed_cxform` | output | 0 | 8 | 47 | 8 |
| `regression/avm2_turned_masks_high` | output | 121 | 131 | 1 | 121 |
| `from_shumway/3_joystick` | output | 1,523 | 125 | 2 | 83 |
| `from_shumway/acid/acid-blend-2` | output.10 | 1,231 | 22 | 1 | 10 |
| `from_shumway/acid/acid-blend-2` | output.15 | 1,065 | 177 | 11 | 86 |
| `from_shumway/acid/acid-blend-2` | output.20 | 961 | 362 | 5 | 201 |
| `from_shumway/acid/acid-blend-2` | output.26 | 721 | 486 | 42 | 215 |
| `from_shumway/acid/acid-blend-2` | output.40 | 765 | 223 | 10 | 55 |
| `from_shumway/acid/acid-video` | output.01 | 60,273 | 6 | 2 | 4 |
| `from_shumway/acid/acid-video` | output.20 | 59,308 | 2 | 1 | 1 |
| `regression/avm1_edittext_border_subpixel` | output | 69 | 6 | 1 | 0 |
| `regression/avm1_edittext_scaled_glyphs` | output | 6 | 3 | 47 | 0 |
| `regression/avm1_scrollrect_root_high` | output | 1,081 | 11 | 1 | 0 |
| `regression/avm1_textfield_layout_v8` | output | 453 | 189 | 33 | 36 |
| `regression/avm2_layer_group_alpha_high` | output | 1,778 | 97 | 1 | 90 |
| `regression/avm2_layer_group_erase_high` | output | 1,805 | 118 | 1 | 113 |
| `regression/avm2_turned_layers_high` | output | 3,127 | 3 | 1 | 3 |
| `regression/avm2_turned_text` | output | 162 | 3 | 17 | 0 |
| `regression/text_curved_mask_high` | output | 51,689 | 46 | 5 | 1 |
| `visual/edittext/edittext_border_transform` | output.05 | 112 | 48 | 16 | 24 |
| `visual/edittext/edittext_selection_color` | air__air.focused_1 | 13,044 | 96 | 1 | 96 |
| `visual/edittext/edittext_selection_color` | air__air.focused_2 | 13,116 | 96 | 1 | 96 |
| `visual/edittext/edittext_selection_color` | air__air.focused_3 | 13,044 | 96 | 1 | 96 |
| `visual/edittext/edittext_selection_color` | air__air.focused_4 | 13,092 | 96 | 1 | 96 |
| `visual/edittext/edittext_selection_color` | air__air.focused_6 | 5,670 | 96 | 1 | 96 |
| `visual/edittext/edittext_selection_color` | air__air.focused_7 | 12,984 | 96 | 1 | 96 |
| `visual/edittext/edittext_selection_color` | air__air.unfocused | 13,044 | 96 | 1 | 96 |

- **`displayobject_getbounds_shape`:** the green box from `getBounds` ends at x = 203.5 in ours and fills pixel 203 in Flash; its bottom row is short too. Red paint over it now hides our half-covered pixel fully. Flash's own pixel there, 63 red and 191 green, is 4 and 12 sub-pixels, so it follows the model. **Mechanism:** correct the size of that box (scaled shape bounds); the picture then follows.
- **`avm2_turned_masks_high`** (Flash golden, passes): 12,500 to 12,503 channels, one level each way, all at the edge of the half-transparent cached mask (column 4). Not explained.
- **`avm1_textfield_layout_v8`:** embedded glyphs that lie over each other in the first line, the known residual of that row.
- **`acid-blend-2`:** edges over the bitmap, whose own pixels differ (`w4-enlarged-bitmap`).

## Not finished, and what it would take

| what | size today | mechanism |
|---|---|---|
| translucent paint over a bitmap, gradient or filter | `avm2_layer_group_alpha_high` 6,539, `_erase_high` 6,123, mostly one level | let `fs_set` blend the held copy in whole levels, one step per translucent item; or work out gradients on the CPU, which makes them known |
| a slanted border and the background under it | `avm1_edittext_rotated_color` 777, `_rotated_glyphs` 483 | they keep their old painter. Handing the four sides to the scan as they are was worse (2,223): the width rule was fitted to the old coverage and has to be measured again |
| `acid-mask` 05 | 48 | not explained: all of it is at pixels with a single edge |
| `text_curved_mask_high` | 1,266 | not explained: glyph edges, up to 45 levels |
| `overlay_onto_stage` | 12,407, all one level | the golden has blue 255 where we have 254; the provenance table gives Flash itself the same 12,407, so probably nothing to do |

## New unclaimed leads

1. **The border's far corner between pixels.** Sub-pixels inked in Flash, read from `avm1_edittext_border_subpixel` (offsets in twips; columns x = 0, 5, 10, 15, 19): y 0: 9, 10, 12, 13, 9; y 5: 13, 13, 14, 15, 13; y 10: 15, 14, 15, 16, 15; y 15: 16 in all; y 19: 9, 10, 12, 13, 9. That row has 180 channels off.
2. **The size of a box from the bounds of a scaled shape** (`displayobject_getbounds_shape`, above): 505 channels.
3. **`edittext_selection_color`, one level on the ground of the field at y 352 to 401:** ours (171, 0, 42), Flash (170, 0, 42), in 1,854 pixels of each Flash picture looked at.

## LOCAL ORACLE REQUESTS

1. FLASH: `regression/avm1_edittext_placed_cxform` and `regression/avm2_edittext_placed_cxform`, image, tick 1, direct for AVM1. Replace the exporter's golden if the far corner of the borders is 111-like (9 of 16), as I expect. Until then both rows are red.
2. FLASH: `w4-scene-subpixels/scene_edges.swf`, image, frame 1, `--screen`, 640 x 480, HIGH. It asks: do opaque and translucent edges over a gradient, a blurred object, a cached object and a cached gradient share sub-pixels with that ground (rows 1 and 2), and does a layer carry its sub-pixels in every blend mode (rows 3 and 4)? Ours renders it; no golden exists.

## Every picture that moves

Channels off (sum of the differences). `acid/acid` is 18 pictures, all alike. Where the golden comes from: `session27-fanout-reports/golden-provenance.md`, or the test's own notes for `regression/`.
"Per player" means one golden each for Flash and AIR.

| test | picture | before | after | golden |
|---|---|---|---|---|
| `avm1/edittext_stylesheet` | output | 6 (186) | 6 (96) | Flash (in tolerance) |
| `avm2/displayobject_getbounds_shape` | output | 505 (85,431) | 505 (86,592) | Flash (in tolerance) |
| `avm2/edittext_autosize_align` | output | 18 (846) | 0 (0) | Flash (exact) |
| `avm2/edittext_autosize_height_dynamic` | output | 42 (1,974) | 0 (0) | Flash (exact) |
| `avm2/edittext_autosize_lazy_bounds_visual` | output | 6 (282) | 0 (0) | Flash (exact) |
| `avm2/graphics_direct_commands` | output | 157 (5,540) | 123 (5,506) | Flash (exact) |
| `avm2/graphics_draw_triangles` | output | 3 (3) | 0 (0) | Flash |
| `from_shumway/3_joystick` | output | 67,200 (79,020) | 65,860 (77,129) | Flash (in tolerance) |
| `from_shumway/acid/acid` | output.01 | 6,775 (81,049) | 4,238 (77,804) | not Flash |
| `from_shumway/acid/acid` | output.02 | 8,862 (83,136) | 4,275 (77,841) | not Flash |
| `from_shumway/acid/acid` | output.03 | 6,785 (81,059) | 4,255 (77,821) | not Flash |
| `from_shumway/acid/acid` | output.04 | 8,843 (83,117) | 4,270 (77,836) | not Flash |
| `from_shumway/acid/acid` | output.05 | 6,859 (81,133) | 4,326 (77,892) | not Flash |
| `from_shumway/acid/acid` | output.06 | 8,876 (83,150) | 4,280 (77,846) | not Flash |
| `from_shumway/acid/acid` | output.07 | 6,820 (81,094) | 4,267 (77,833) | not Flash |
| `from_shumway/acid/acid` | output.08 | 6,878 (81,152) | 4,312 (77,878) | not Flash |
| `from_shumway/acid/acid` | output.09 | 8,866 (83,140) | 4,256 (77,822) | not Flash |
| `from_shumway/acid/acid` | output.10 | 6,795 (81,069) | 4,243 (77,809) | not Flash |
| `from_shumway/acid/acid` | output.11 | 8,886 (83,160) | 4,252 (77,818) | not Flash |
| `from_shumway/acid/acid` | output.12 | 8,832 (83,106) | 4,257 (77,823) | not Flash |
| `from_shumway/acid/acid` | output.13 | 8,910 (83,184) | 4,302 (77,868) | not Flash |
| `from_shumway/acid/acid` | output.14 | 8,896 (83,170) | 4,283 (77,849) | not Flash |
| `from_shumway/acid/acid` | output.15 | 8,937 (83,211) | 4,294 (77,860) | not Flash |
| `from_shumway/acid/acid` | output.16 | 8,950 (83,224) | 4,315 (77,881) | not Flash |
| `from_shumway/acid/acid` | output.17 | 8,918 (83,192) | 4,293 (77,859) | not Flash |
| `from_shumway/acid/acid` | output.18 | 8,875 (83,149) | 4,283 (77,849) | not Flash |
| `from_shumway/acid/acid-blend-2` | output.10 | 23,811 (39,520) | 22,641 (36,804) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.15 | 45,072 (67,555) | 44,175 (64,115) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.20 | 39,870 (63,597) | 39,222 (59,790) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.26 | 45,903 (72,698) | 45,613 (71,159) | Flash (exact) |
| `from_shumway/acid/acid-blend-2` | output.40 | 74,518 (153,979) | 74,220 (152,181) | Flash (exact) |
| `from_shumway/acid/acid-child` | frame5 | 159 (1,806) | 0 (0) | not Flash |
| `from_shumway/acid/acid-child` | output | 45 (210) | 0 (0) | not Flash |
| `from_shumway/acid/acid-clip` | output | 569 (5,665) | 567 (5,663) | Flash (exact) |
| `from_shumway/acid/acid-color-2` | output | 2,242 (2,242) | 0 (0) | Flash (exact) |
| `from_shumway/acid/acid-mask` | output.01 | 332 (956) | 0 (0) | Flash |
| `from_shumway/acid/acid-mask` | output.05 | 552 (2,668) | 48 (708) | Flash |
| `from_shumway/acid/acid-mask` | output.10 | 580 (5,408) | 0 (0) | Flash |
| `from_shumway/acid/acid-scale` | output | 80 (919) | 70 (841) | not Flash |
| `from_shumway/acid/acid-shapes` | output | 709 (10,017) | 36 (282) | Flash |
| `from_shumway/acid/acid-textfield-scroll` | output | 2,535 (38,547) | 2,535 (38,544) | Flash (exact) |
| `from_shumway/acid/acid-video` | output.01 | 60,318 (69,043) | 70 (205) | Flash (exact) |
| `from_shumway/acid/acid-video` | output.10 | 57,486 (67,706) | 72 (328) | Flash (exact) |
| `from_shumway/acid/acid-video` | output.20 | 59,406 (68,478) | 116 (495) | Flash (exact) |
| `import_assets/avm1_imports_avm1` | output | 109 (109) | 0 (0) | Flash (exact) |
| `regression/avm1_child_shapes_high` | output | 4,932 (11,672) | 492 (7,190) | Flash Player 32 |
| `regression/avm1_edittext_border_subpixel` | output | 198 (10,560) | 180 (9,945) | Flash Player 32 |
| `regression/avm1_edittext_placed_cxform` | output | 19 (1,088) | 27 (1,416) | Ruffle exporter |
| `regression/avm1_edittext_rotated_color` | output | 777 (9,795) | 777 (9,792) | Flash Player 32 |
| `regression/avm1_edittext_rotated_glyphs` | output | 483 (9,225) | 483 (9,222) | Flash Player 32 |
| `regression/avm1_edittext_scaled_glyphs` | output | 9 (429) | 3 (288) | Flash Player 32 |
| `regression/avm1_edittext_tab_render` | output | 159 (9,447) | 150 (9,024) | Flash Player 32 |
| `regression/avm1_edittext_tabstops_metric` | output | 171 (10,011) | 150 (9,024) | Flash Player 32 |
| `regression/avm1_edittext_wordwrap_render` | output | 15 (705) | 0 (0) | Flash Player 32 |
| `regression/avm1_mask_edges_high` | output | 8,233 (8,233) | 0 (0) | Flash Player 32 |
| `regression/avm1_placed_drawing_color` | output | 19,200 (19,200) | 0 (0) | Flash Player 32 |
| `regression/avm1_scrollrect_root_high` | output | 1,470 (6,718) | 402 (5,648) | Flash Player 32 |
| `regression/avm1_stroke_pixel_snap_matrix` | output | 30 (789) | 0 (0) | Flash Player 32 |
| `regression/avm1_stroke_turned_curves` | output | 9 (120) | 3 (48) | Flash Player 32 |
| `regression/avm1_textfield_layout_v8` | output | 1,629 (37,152) | 1,521 (30,570) | Flash Player 32 |
| `regression/avm2_child_shapes_high` | output | 4,448 (4,490) | 8 (8) | Flash Player 32 |
| `regression/avm2_edittext_placed_cxform` | output | 19 (1,088) | 27 (1,416) | Ruffle exporter |
| `regression/avm2_group_alpha_cab` | output | 19,200 (20,800) | 0 (0) | not stated in the test |
| `regression/avm2_layer_group_alpha_high` | output | 8,155 (13,439) | 6,539 (6,764) | Flash Player 32 |
| `regression/avm2_layer_group_erase_high` | output | 7,740 (12,873) | 6,123 (6,309) | Flash Player 32 |
| `regression/avm2_mask_edges_high` | output | 11,822 (12,093) | 3,308 (3,579) | Flash Player 32 |
| `regression/avm2_stroke_translucent_round` | output | 82 (82) | 0 (0) | Flash Player 32 |
| `regression/avm2_text_high` | output | 4,136 (288,314) | 3,687 (287,865) | Flash Player 32 |
| `regression/avm2_turned_layers_high` | output | 27,334 (37,286) | 24,500 (33,993) | Flash Player 32 |
| `regression/avm2_turned_masks_high` | output | 12,500 (13,153) | 12,503 (13,163) | Flash Player 32 |
| `regression/avm2_turned_text` | output | 17,194 (24,892) | 17,127 (24,781) | Flash Player 32 |
| `regression/group_alpha_cab` | output | 19,200 (20,800) | 3,200 (3,200) | not stated in the test |
| `regression/text_curved_mask_high` | output | 52,848 (61,798) | 1,266 (9,891) | Flash Player 32 |
| `text/br_at_start` | output | 232 (3,799) | 232 (3,754) | Flash (in tolerance) |
| `visual/blend_modes/overlay_onto_stage` | output | 13,498 (17,319) | 12,407 (12,407) | Flash (in tolerance) |
| `visual/cache_as_bitmap/avm2_button_state` | output | 160 (160) | 106 (106) | Flash (exact) |
| `visual/cache_as_bitmap/drawing_api` | output | 808 (808) | 0 (0) | not Flash |
| `visual/cache_as_bitmap/edittext_selection` | output.02 | 12 (12) | 0 (0) | Flash (exact) |
| `visual/cache_as_bitmap/masks` | output.06 | 1 (1) | 0 (0) | Flash (in tolerance) |
| `visual/edittext/edittext_border_filters` | output | 38 (289) | 38 (140) | Flash (in tolerance) |
| `visual/edittext/edittext_border_transform` | output.04 | 86 (2,660) | 86 (2,610) | untestable |
| `visual/edittext/edittext_border_transform` | output.05 | 136 (5,144) | 48 (768) | untestable |
| `visual/edittext/edittext_border_transform` | output.06 | 263 (4,743) | 263 (4,697) | untestable |
| `visual/edittext/edittext_caret_empty` | output.01 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.02 | 36 (1,116) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.03 | 39 (1,119) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.04 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.05 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.06 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.07 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.08 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.09 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.10 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.11 | 39 (1,305) | 36 (576) | untestable |
| `visual/edittext/edittext_caret_empty` | output.12 | 39 (1,302) | 39 (579) | untestable |
| `visual/edittext/edittext_device_transform_basic` | embedded__output | 24 (3,624) | 12 (3,060) | not in the table |
| `visual/edittext/edittext_device_transform_basic` | freetype__output | 24 (3,624) | 12 (3,060) | not in the table |
| `visual/edittext/edittext_device_transform_negative` | output | 114 (10,845) | 99 (10,140) | Flash (in tolerance) |
| `visual/edittext/edittext_gutter` | output | 216 (19,440) | 144 (15,210) | Flash (exact) |
| `visual/edittext/edittext_justify` | output | 18 (846) | 0 (0) | Flash (exact) |
| `visual/edittext/edittext_negative_bounds` | output | 3 (141) | 0 (0) | Flash (exact) |
| `visual/edittext/edittext_selection_color` | air__air.focused_1 | 13,140 (13,140) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_2 | 13,212 (13,212) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_3 | 13,140 (13,140) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_4 | 13,164 (13,164) | 168 (168) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_5 | 13,188 (13,188) | 96 (96) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_6 | 5,766 (5,766) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.focused_7 | 16,902 (16,902) | 4,014 (4,014) | upstream, per player |
| `visual/edittext/edittext_selection_color` | air__air.unfocused | 13,140 (13,140) | 192 (192) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_1 | 10,872 (10,890) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_2 | 10,800 (10,818) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_3 | 10,872 (10,890) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_4 | 10,848 (10,866) | 3,042 (3,042) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_5 | 10,902 (10,920) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_6 | 13,410 (13,410) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.focused_7 | 8,970 (8,988) | 1,056 (1,056) | upstream, per player |
| `visual/edittext/edittext_selection_color` | flash__flash.unfocused | 10,872 (10,890) | 3,018 (3,018) | upstream, per player |
| `visual/edittext/edittext_selection_font_size` | output | 80 (218) | 0 (0) | Flash (exact) |
| `visual/edittext/edittext_selection_leading` | output.01 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.02 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.03 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.04 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.05 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.06 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.07 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.08 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.09 | 45 (9,603) | 36 (9,180) | untestable |
| `visual/edittext/edittext_selection_leading` | output.10 | 9 (423) | 0 (0) | untestable |
| `visual/edittext/edittext_selection_leading` | output.11 | 45 (9,603) | 36 (9,180) | untestable |
| `visual/edittext/edittext_selection_leading` | output.12 | 9 (423) | 0 (0) | untestable |
| `visual/fonts/leading_define_font` | output | 36 (1,116) | 36 (576) | Flash (in tolerance) |
| `visual/fonts/leading_embedded_font` | output | 18 (846) | 0 (0) | Flash (exact) |
| `visual/layout/line_vertical_align` | output | 3 (141) | 0 (0) | Flash (exact) |
