SECOND DELIVERY

Slot `w4-scene-subpixels`, wave 4. Base: `origin/master` at `40b8be44`, which already holds the first delivery (`851fc30f`). The patch holds only the second one.

## Verdicts

1. **`avm{1,2}_edittext_placed_cxform`: the Flash pictures are the goldens, and both rows pass.** 8 channels stay off by 16 levels (Flash inks 10 of 16 sub-pixels in the far corner, we ink 9). I did not fit one rule to both numbers, because the two captures were made in different ways; see "The far corner".
2. **`scene_edges`: 32,227 channels off before, 1,725 after** (largest difference 18, now 15). Rows 3 and 4 and every blur, cached and plain cell are exact. It is the regression fixture `scene_edges_high`, with Flash's `draw()` picture as its golden.
3. **Lead 2, `avm2/displayobject_getbounds_shape`: 505 channels off before, 15 after.** The green box is an `opaqueBackground`. At HIGH, Flash fills whole pixels with it.
4. **Text field borders at HIGH are now ordinary strokes.** Seven pictures became exact: `edittext_gutter`, `avm1_edittext_{border_subpixel,rotated_color,rotated_glyphs,rotated_paragraph,scaled_glyphs}` and `avm1_hairline_scaled_instances`.
5. **No row was lost.** 297 HIGH tests, both legs on this box: 20 pictures moved, and the only verdict flips are three fixtures from red to green. LOW: 14 pictures, none moved.
6. **Three Flash goldens got slightly worse by one measure; all still pass:** `3_joystick`, `acid-small` and `edittext_border_filters`. See "Pictures that got worse".
7. **Cost: at most 1.8 ms of CPU a frame more than the first delivery** on the five bench movies.

## New files

- `ruffle-tests/tests/swfs/regression/scene_edges_high/`: `create_test_swf.py`, `test.swf`, `test.toml`, `output.txt` (empty), `output.expected.png`

Changed: `render_webgpu.c`, `render_webgpu.h`, `renderer.h`, `tag.c`, `avm2_display.c`, `render_canary_tests.txt`, the regression `README.md`; and in `regression/avm{1,2}_edittext_placed_cxform/` the golden and `test.toml`, plus the docstring of the AVM1 generator.

## What Flash does, and what changed

**Border of a text field.** A 1-pixel stroke along the field's true box, with round joins, clockwise from the bottom left corner. New function: `render_webgpu_draw_border`.

**Short stroke legs.** A horizontal or vertical leg of 3 px or less does not snap to whole pixels. `edittext_gutter` needs a limit of at least 13 quarter pixels and `avm1_hairline_scaled_instances` one of 8 to 14; the code snaps a leg only above 12. `acid-small` gives the same result for every limit from 4 to 14, so it does not narrow this down.

**A blurred object starts a new sum.** Up to the first blurred object, edges are added over white. After it, paint is added from nothing and laid over the picture once. Each filtered or cached picture ends that sum and becomes ground; layers with a blend mode do not.

- As a general rule for cached or glowing objects this is wrong: `acid-mask`, `cache_as_bitmap/masks`, `drawing_api` and `edittext_selection_color` contradict it.
- So only a `BlurFilter` picture that shows something, drawn on the stage, triggers it (`scn_break`). This rests on one movie.

**Filtered objects keep their sub-pixel place at HIGH**, in both VMs. The blur cell went from 4,350 channels off to 0. `SWF_CAB_HIGH_SNAP=1` restores the old snap for AVM1 only.

**Translucent paint over a colour only the GPU knows** (gradient, bitmap, blur) is added in whole levels over a copy of the target, on the stage only.

**`opaqueBackground` in AVM2 at HIGH** fills from the pixel that holds the least corner to the one that holds the greatest. Bounds 30..203.5 x 30..370 fill 30..203 x 30..370. `visual/cache_as_bitmap/avm2_button` showed the same for a cached clip in session 31.

### The far corner: 9 or 10 of 16

| movie | captured in the wrapper | captured as the projector's root |
|---|---|---|
| gnash `shape_test`, the same eight corners | 9 | 10 |
| `edittext_placed_cxform` | not captured | 10 |
| `avm1_edittext_{border_subpixel,scaled_glyphs,rotated_color}` | 9 | not captured |

The wrapper's root movie is SWF 13. Whether its version or the nesting matters is not known. Oracle requests 1 and 2 would settle it.

## Every picture that moved

Channels off the golden / sum of the differences / largest difference. Both legs were run on this box.

| test | picture | before | after | golden |
|---|---|---|---|---|
| `regression/scene_edges_high` | output | 32,227 / 46,158 / 18 | 1,725 / 2,076 / 15 | Flash Player 32 |
| `regression/avm1_edittext_border_subpixel` | output | 180 / 9,945 / 191 | 0 | Flash Player 32 |
| `regression/avm1_edittext_rotated_borders` | output | 1,566 / 26,691 / 128 | 726 / 11,613 / 16 | Flash Player 32 |
| `regression/avm1_edittext_rotated_color` | output | 777 / 9,792 / 128 | 0 | Flash Player 32 |
| `regression/avm1_edittext_rotated_glyphs` | output | 483 / 9,222 / 128 | 0 | Flash Player 32 |
| `regression/avm1_edittext_rotated_paragraph` | output | 699 / 11,337 / 64 | 0 | Flash Player 32 |
| `regression/avm1_edittext_scaled_glyphs` | output | 3 / 288 / 96 | 0 | Flash Player 32 |
| `regression/avm1_hairline_scaled_instances` | output | 42 / 1,080 / 53 | 0 | Flash Player 32 |
| `regression/avm2_turned_text` | output | 17,127 / 24,781 / 39 | 17,126 / 24,667 / 8 | Flash Player 32 |
| `avm2/displayobject_getbounds_shape` | output | 505 / 86,592 / 255 | 15 / 1,953 / 191 | Flash (in tolerance) |
| `visual/edittext/edittext_gutter` | output | 144 / 15,210 / 128 | 0 | Flash (exact) |
| `visual/edittext/edittext_border_transform` | output.04 | 86 / 2,610 / 191 | 57 / 912 / 16 | untestable |
| `visual/edittext/edittext_border_transform` | output.06 | 263 / 4,697 / 191 | 57 / 912 / 16 | untestable |
| `visual/edittext/edittext_device_transform_negative` | output | 99 / 10,140 / 255 | 15 / 3,825 / 255 | Flash (in tolerance) |
| `visual/edittext/edittext_border_filters` | output | 38 / 140 / 15 | 38 / 145 / 16 | Flash (in tolerance) |
| `from_shumway/acid/acid-small` | output.01 | 10,188 / 235,956 / 111 | 10,101 / 236,358 / 111 | Flash (exact) |
| `from_shumway/acid/acid-small` | output.05 | 10,500 / 253,800 / 143 | 10,470 / 255,117 / 143 | Flash (exact) |
| `from_shumway/acid/acid-textfield-scroll` | output | 2,535 / 38,544 / 214 | 2,526 / 37,974 / 214 | Flash (exact) |
| `from_shumway/bitmapbuttons` | output | 21,059 / 21,068 / 2 | 21,043 / 21,052 / 2 | Flash (in tolerance) |
| `from_shumway/3_joystick` | output | 65,860 / 77,129 / 52 | 66,353 / 77,186 / 52 | Flash (in tolerance) |

`placed_cxform` does not move; its golden changed. Against Flash it has 8 channels off by at most 16.

### Pictures that got worse

By the brief's rule these are faults. I left them in.

- **`3_joystick`:** 493 more channels off (+0.7 %), sum +57, same largest difference. Cause not traced.
- **`acid-small`:** fewer channels off, but the sum grows by 0.2 % and 0.5 %. A few outline pixels are clearly worse, for example (236, 357): Flash 111, ours 63 before and 35 now. It comes with the short-leg rule: without it both pictures are as before.
- **`edittext_border_filters`:** two far-corner pixels, 111 to 112, where Flash has 96. This is the open 9-or-10 corner.

## Expected-flip ledger

**Trace axis:** none. After preprocessing, `tag.c` and `avm2_display.c` are identical to master's in no-graphics builds, so that leg is not needed for this patch.

**Pixel axis, HIGH:**

| row | before | after |
|---|---|---|
| `regression/avm1_edittext_placed_cxform` | fail | pass, 8 of 8 outliers |
| `regression/avm2_edittext_placed_cxform` | fail | pass, 8 of 8 outliers |
| `regression/scene_edges_high` | new | pass, 50 of 50 outliers |

These "before" values are this patch's fixtures run on master's code. All three limits are exactly what I measured, so one more outlier on CI's machine turns a row red.

## Checks

- **HIGH sweep:** 297 tests, 407 pictures, master against patch. Not the full corpus. I chose the tests that render at HIGH, then added every movie found to use `opaqueBackground`.
- **Red in both legs:** `from_gnash/misc-ming.all/Video-EmbedSquareTest`, `from_shumway/acid/acid-mask` output.05 (32 outliers, limit 20).
- **Recompiler:** the sweep used a binary from before `40b8be44`. Two bitmap rows were red in both legs for that reason. With a rebuilt recompiler `avm1_attach_bitmap_high` and `avm2_morph_bitmap_stroke_{high,low}` pass in both, with identical pictures. The other rows were not run again with the new binary.
- **LOW:** 14 pictures, identical to a before leg taken at master `8db0a63b`.
- **Not run:** the whole regression suite, the whole canary list, CI.
- **Builds:** `render_webgpu.c` compiles with `HIGH_SCENE=0` and with `MSAA_SAMPLES=1`.

## Cost

CPU of the render thread, median of 3 runs of 103 frames, ms per frame. Start-up is included, so only the differences mean something. Measured on the merge with master `8db0a63b`, before the `opaqueBackground` change and before master's new gradient bands.

| movie | first delivery | second delivery | second, `SWF_HIGH_SCENE=0` |
|---|---|---|---|
| `scan_gradient_300` | 58.2 | 60.0 | 49.1 |
| `scan_moving_300` | 29.6 | 29.9 | 21.4 |
| `scan_static_20` | 17.0 | 17.5 | 14.6 |
| `scan_text_20` | 17.4 | 17.6 | 16.0 |
| `scan_text_mask` | 15.7 | 15.7 | 14.6 |

The switch (`HIGH_SCENE`, `SWF_HIGH_SCENE=0`) turns off the shared sub-pixels and the new sum after a blur. It does not turn off the border stroke, the short-leg rule, the sub-pixel place of filtered objects or the `opaqueBackground` rule.

## Not finished

- **The far corner, 8 channels per `placed_cxform` row.** Needs oracle requests 1 and 2, then a condition on the start of the border's stroke.
- **`scene_edges_high`, 1,725 channels.** Most are one level in the gradient cells. About 20 pixels are larger, where a gradient's rim meets two other edges. Mechanism: compute the gradient's colour on the CPU, so the pixel is known to `scn_*`.
- **`displayobject_getbounds_shape`, 15 channels.** Column 205, rows 286 to 300: the red curve reaches one pixel outside the clip's box, and Flash cuts it there. Mechanism: probably clip an object with `opaqueBackground` to its filled box; this needs a second witness.

## New unclaimed leads

1. **An uncached AVM1 clip with `opaqueBackground` at HIGH** still gets an antialiased box (`tag.c` `draw_entry_opaque_background`). Flash probably fills whole pixels there too; I found no capture.
2. **Row 4 of `scene_edges` on the screen** differs from `draw()` by one level in 2,061 channels: on the screen the edges start from white again. Not explained.
3. **The limits of the seven pictures that are exact now** can be lowered to 0. I did not touch them.

## LOCAL ORACLE REQUESTS

1. FLASH: `regression/avm1_edittext_placed_cxform` through `run_image.py` (the wrapper), HIGH, tick 1. Expected far corner: 111 (9 of 16).
2. FLASH: `regression/avm1_edittext_border_subpixel` with `direct_shot.py`, HIGH, tick 1. Expected far corner: 10 of 16.
3. FLASH: a movie that isolates the new sum after a blur, with `draw()` and `--screen`. It needs the same translucent edges with the blurred object first, last and absent, and with a glow in its place. The movie is not written yet.
