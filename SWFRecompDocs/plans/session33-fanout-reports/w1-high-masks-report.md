# w1-high-masks: the edges of masks at HIGH

Slot `w1-high-masks`, session 33, wave 1. *Before* = `origin/master` at `e30d52b7`; delivered on `3b46326d` (master moved twice meanwhile; merged).

**New files**: `ruffle-tests/tests/swfs/regression/avm2_mask_edges_high/` and `avm1_mask_edges_high/`, each with `Test.as`, `test.swf`,
`test.toml`, `output.txt`, `output.expected.png` (the coordinator's FP32 Linux captures `high_masks` and `high_masks_avm1`).
**Changed**: `SWFModernRuntime/src/rendering/render_webgpu.c`, `SWFModernRuntime/src/avm2/avm2_display.c`, `ruffle-tests/render_canary_tests.txt`, `regression/README.md`.

## Verdicts

1. **The rule: the 16 sub-pixels of the mask and of the content are combined one by one.** A sub-pixel is painted where
   both cover it. Scaling the paint by the mask's coverage is worse on every frame of `acid-mask`, fitted and held out.
   Nested masks intersect sub-pixel by sub-pixel in the same way.
2. **Built, on by default where the HIGH scan is** (`HIGH_SCAN`; new sub-switch `SWF_HIGH_MASK=0`). In the coordinator's
   capture `high_masks` (held out: looked at only after the code was done) the triangle, fractional rectangle, `scrollRect` and
   filtered cells become exact, and the picture goes from 16,289 to 2,817 channels over 2. `cab_mask_triangle` is within one level everywhere.
   No picture gets worse, except `mask_reapply` (80 px by one level) and 2 channels of `acid-clip-3`.
3. **Refuted premise: masks are not "the likely rest" of `acid-mask`, and are no part of the rest of `masks`.**
   `acid-mask` goes from 3,126 / 2,554 / 2,168 outliers to 2,454 / 2,048 / 1,880 against a limit of 20 and still fails. The rest lies
   away from every mask edge and looks like curves (`w1-high-curves`). The maskers of
   `visual/cache_as_bitmap/masks` are rectangles on whole pixels, so its seven pictures do not move by a byte.
4. **A cached mask (`cacheAsBitmap` or a filter) of a turned object cuts by its alpha at HIGH** (`avm2_turned_vary_high` cell 35,
   capture `turned_masks` rows 0 and 1). ⚠ **This is also item 3 of `w1-clip-masks`.** I needed it: with sharp edges alone, cell 35
   pushes `avm2_turned_vary_high` to 56 channels over 64 against a limit of 55. If that slot lands first, take its version of `avm2_display.c` and drop mine.
5. **A mask that is only a stroke hides everything, at HIGH** (capture `high_masks`, cell 14).
6. **LOW does not move, and `SWF_HIGH_SCAN=0` gives the old picture** (checks below).

## Measured rule (offline, Flash goldens; pixels on a mask's edge only)

Channels are not counted here: pixels over 2 levels / summed distance.

| picture | coverage scales the paint | sub-pixel by sub-pixel | the same, objects too (lead 1) | 4-sample stencil (master) |
|---|---|---|---|---|
| `acid-mask` 01 (fit) | 92 / 3,072 | 20 / 676 | 20 / 448 | 264 / 17,340 |
| `acid-mask` 05 (held out) | 112 / 3,124 | 48 / 1,956 | 16 / 192 | 316 / 10,436 |
| `acid-mask` 10 (held out) | 120 / 5,468 | 80 / 4,476 | 8 / 104 | 208 / 8,796 |
| `acid-clip-2` (held out) | 352 / 18,731 | 341 / 18,214 | 341 / 17,924 | 669 / 54,250 |

- `masks` 01 to 03 were named as fit pictures but cannot tell the rules apart: every masker there is on whole pixels.
- `acid-clip`: my offline model misses some of its objects, so it gave no verdict. The renderer's result is below.
- A mask edge and a fill edge in one pixel (cells 2 and 4), and two nested masks (cell 5): the same rule. Cell 2 is exact;
  cell 5 goes from 270 to 40 channels over 2, all of them on its circle (405 to 60 on dark blue).
- A mask of several fills (cell 6): the union of the fills, no seam. Its rest is the steps of the circles.
- A translucent mask: its alpha counts only when both it and the content are bitmaps (`turned_masks`: row 2 is cut by the plain outline
  whatever the mask has).
- What is left in the circle cells is one or two sixteenths either way, on the circle only: curves.

## How it works (`render_webgpu.c`, block `hqm_*`, self-contained)

- The masker's draws are collected, not drawn, and scanned with the scan's own functions (`lqs_path`, `lqs_fill`,
  `lqs_poly`; none changed). If all its edges lie on whole pixels, or the scan cannot take it (a perspective, vertices
  only the GPU has), the same draws go into the stencil as before: that is the cheap path.
- Else the stencil gets every pixel the mask touches, and the mask is kept as intervals per sub-row, already cut by the
  mask around it. Fills and strokes that `hqs_*` scans are cut on the CPU, before `hqs_compose`, so `hqs_compose` is
  unchanged. The mask's hash is part of the key of `hqs_kept`.
- Everything else is **scaled** by the mask's coverage: text, bitmaps the scan leaves, filters, layers with a blend mode, the alpha
  mask, child layers, turned objects. Their shaders read a one-byte texture (group 3 of the main pipelines, group 1 of the compositing ones),
  made at the first such draw and kept by content (64 slots). With no such mask a 1 x 1 texture is bound.
- `scrollRect`, `setMask`, `DisplayObject.mask` and clip depths all come through `render_webgpu_begin_clip_mask`.
- Passes inside a mask (filter captures, turned layers) start their own levels, as with the stencil.
- Real-time builds have `HIGH_SCAN 0`: none of this is compiled in.

Touched outside the block: `hqs_on` (returns 1 instead of 2 under such a mask), `hqs_compose_all` (cuts first),
`hqs_hash_place` (adds the mask's key), `HQS_VS` / the layer test (bit 28 of `v_cxform_id` = cut already). For `w1-high-scan-cost`: a merge
conflict is likely in `hqs_compose_all` and `HQS_VS` only; keep both sides.

In `avm2_display.c`: `avm2_flat_alpha_mask` (new), one line in `avm2_flat_paintable` (such a bitmap needs filter surfaces), one arm in
`avm2_render_node`, and the mask's offset as a parameter of `avm2_render_alpha_masked`.

## Every HIGH picture with a mask, before and after

Channels over 2 / channels over 20 / largest / summed distance to the golden, same box. I looked for clip depths, `mask`, `setMask` and `scrollRect`
in the SWF of every test with a picture: 43 tests are not at LOW. These move:

| picture | before | after |
|---|---|---|
| `avm1/mask_reapply` | 0 / 0 / 1 / 236 | 0 / 0 / 1 / 320 |
| `avm2/mask_reapply` | 0 / 0 / 1 / 236 | 0 / 0 / 1 / 320 |
| `from_shumway/acid/acid-clip-2` | 2301 / 1233 / 81 / 60118 | 1305 / 315 / 54 / 23371 |
| `from_shumway/acid/acid-clip-3` | 290 / 204 / 128 / 12686 | 292 / 204 / 128 / 12604 |
| `from_shumway/acid/acid-clip` | 2135 / 431 / 97 / 31277 | 1410 / 243 / 64 / 20936 |
| `from_shumway/acid/acid-mask` 01 | 3588 / 612 / 76 / 51310 | 2876 / 272 / 55 / 34650 |
| `from_shumway/acid/acid-mask` 05 | 2994 / 346 / 55 / 37640 | 2358 / 220 / 55 / 29172 |
| `from_shumway/acid/acid-mask` 10 | 2480 / 440 / 59 / 36324 | 2096 / 308 / 55 / 29116 |
| `from_shumway/acid/acid` 01 | 2647 / 1434 / 204 / 108610 | 2511 / 1412 / 204 / 106342 |
| `from_shumway/acid/acid` 02 | 2639 / 1422 / 204 / 111062 | 2503 / 1400 / 204 / 108794 |
| `from_shumway/acid/acid` 18 | 2631 / 1430 / 204 / 111054 | 2495 / 1408 / 204 / 108786 |
| `from_shumway/clipping` | 0 / 0 / 1 / 1984 | 0 / 0 / 1 / 1000 |
| `regression/avm1_mask_edges_high` | 3833 / 1732 / 128 / 115624 | 1310 / 100 / 49 / 23789 |
| `regression/avm2_mask_edges_high` | 16289 / 9905 / 255 / 1369838 | 2817 / 289 / 33 / 45189 |
| `regression/avm2_turned_layers_high` | 1508 / 111 / 63 / 43001 | 1391 / 76 / 52 / 41055 |
| `regression/avm2_turned_more_high` | 2029 / 256 / 52 / 49686 | 1218 / 90 / 52 / 39104 |
| `regression/avm2_turned_vary_high` | 2615 / 546 / 88 / 67171 | 1022 / 40 / 52 / 36792 |
| `visual/cache_as_bitmap/cab_mask_triangle` | 120 / 84 / 32 / 2824 | 0 / 0 / 1 / 52 |

`acid/acid` 03 to 17 move like 01, 02 and 18: about 136 channels fewer over 2 each.

These do not move by a byte: `avm1/mask_with_drawing`; `avm2/` `bitmapdata_copychannel`, `bitmapdata_draw_masks`, `context3d_draw_to_bitmap_data`,
`graphics_bitmap_fill`, `stage3d_{blend,program_constants_bytearray_be,program_constants_bytearray_le,rotating_cube,sampler,sampler_partial_upload}`;
`from_shumway/3_joystick`, `acid-clip-3` frame 3; `regression/` `avm2_parent_child_render`, `avm2_timeline_{gradients,solid,stroke_gradient}`,
`mask_nested_intersect`, `mask_sibling_union`; `visual/blend_modes/{masked_layer_cached_children,shader_as_mask}`;
`visual/cache_as_bitmap/` `cab_mask_{alpha,filters,transform}`, `masks` 1 to 7, `oversize/swf_{9,10}_{masks,too_big}`, `scroll_rect_scaled`;
`visual/mask_far_translation`, `visual/scroll_rect_culling`. Their masks lie on whole pixels, or are alpha masks already.
(Most of the names come from a string search; the `stage3d` tests only contain the word.)

Capture `turned_masks` at HIGH, channels over 2 / over 20 / largest, before -> after (not made a fixture: `w1-clip-masks` has it):

| mask | none | blur 8 | cached | cached, alpha .5 | cached, ramp | blur 4, alpha .5 |
|---|---|---|---|---|---|---|
| turned about x | 319/25/40 -> 183/2/24 | 2727/1118/93 -> 66/0/4 | 303/30/40 -> 171/4/28 | 4013/3235/124 -> 104/0/13 | 3885/2814/206 -> 85/0/18 | 3640/2784/144 -> 26/0/4 |
| turned about y | 155/14/47 -> 84/4/29 | 1833/830/96 -> 59/0/4 | 280/32/47 -> 159/9/42 | 4040/3276/125 -> 110/2/24 | 4593/3264/207 -> 117/5/36 | 5869/4418/149 -> 66/0/4 |
| flat | 259/85/66 -> 153/15/51 | 259/85/66 -> 153/15/51 | 259/85/66 -> 153/15/51 | 259/85/66 -> 153/15/51 | 259/85/66 -> 148/15/51 | 259/85/66 -> 148/15/51 |
| flat, cached | 254/80/65 -> 153/15/52 | same | same | same | same | same |

## Checks

- **Render canary** (the whole list at `e30d52b7` plus the mask pictures: 315 tests, both trees on this box): 390 pictures, 33 of them changed,
  all 33 in the table above. Every other one is identical, every LOW picture included. No trace changed. Four members sat in suites I had not downloaded at first;
  fetched later, their 6 pictures are identical.
- **After the merges** both trees again: on `70b5bdba` the 46 mask tests (72 pictures), on `3b46326d` (the delivered tree) every test of the table above and seven
  neighbours (47 pictures). Both times the same 33 pictures move against master and no other, and ours are byte for byte those of the first run. The full canary was not repeated on `3b46326d`.
- **`SWF_HIGH_SCAN=0`**: 11 pictures of 9 mask tests identical to master's with the same variable.
- **LOW**: the block is compiled only for `MSAA_SAMPLES != 1`, and the `avm2_display.c` arm asks for the same.
- **Trace tests that use masks** (23, graphics mode): 21 pass, `movieclip_library_state_values` passes as Ruffle-matched, `globals_monkeypatch` fails; it is
  `output_mismatch` in master's committed results too. No-graphics: `displayobject_mask`, `displayobject_scrollrect` and `mask_reapply` pass.
- **Regression suite**: its picture tests are in the canary (all pass) and its two trace tests with masks pass. The whole suite was not run locally.
- **Cost**: `acid-mask` 1.58 to 1.70 s with the new masks, 1.64 to 2.18 s without; `avm2_mask_edges_high` 1.74 to 2.28 s and 1.64 to 2.40 s (whole process,
  3 runs each, start-up included). No difference above the noise. A moving slanted mask is scanned again each frame, and its texture made again if something unscanned is under it.

## EXPECTED-FLIP LEDGER

CI: `mode=graphics categories=full` (AVM2 render code).

- **Pixels, failing to passing**: none in the corpus.
- **New rows, passing on both axes**: `regression/avm2_mask_edges_high`, `regression/avm1_mask_edges_high` (their limits are today's counts: 2,397 and 1,133).
- **Still failing, fewer outliers**: `from_shumway/acid/acid-mask` 3,126 / 2,554 / 2,168 -> 2,454 / 2,048 / 1,880.
- **Trace**: none. **Passing to failing**: none. A picture that is not in the table above and moves is not expected.

## Not finished

- **`acid-mask` does not pass.** What is left is the steps of curves. Completion: `w1-high-curves`, then grade it again; lead 1 after that.
- **What the scan does not take is scaled by coverage, not cut sub-pixel by sub-pixel** (text, turned bitmaps, layers). Right inside such a paint; where its own edge
  meets the mask's edge the pixel is an estimate. Completion: `w1-high-text` gives glyphs sub-pixel coverage; cut those spans with `hqm_clip`.
- **LOW, stroke-only masks and cached masks of turned objects**: Flash's LOW captures show the same (`high_masks` cell 14; the blur and the ramp in `turned_masks`), ours does not. Completion: drop `MSAA_SAMPLES != 1 &&`
  in `avm2_flat_alpha_mask` (one line; not run), and test for a stroke in `render_webgpu_draw_shape` at LOW as `hqm_is_stroke` does.
- **A stroke-only mask in AVM1** follows the same code, but the AVM1 capture has no such cell.
- **`mask_reapply`**, 80 px by one level: `HQS_FS` rounds an opaque half-covered pixel over white to 254. The same at every unmasked edge. Not touched.

## New unclaimed leads

1. **Separate opaque objects share the 16 sub-pixels as well.** Where two objects meet inside a pixel, Flash keeps one owner per sub-pixel over the whole scene;
   we blend one object after another. Offline this takes `acid-mask` 05 from 1,956 to 192 and 10 from 4,476 to 104 on the mask's edges, and `acid-clip-2` hardly at all.
   It refutes s32's "separate objects are blended by coverage". Completion: keep a sub-pixel owner per edge pixel on the CPU for opaque scanned objects.
2. **`visual/cache_as_bitmap/masks` 1 to 6** (68 to 416 channels over 2): differences of one to three sixteenths on content edges. Not masks.

## LOCAL ORACLE REQUESTS

none.
