# SECOND DELIVERY: w3-fill-paints, fill matrices and translucent bitmaps against Flash

**Status: final.** Branch `fanout/w3-fill-paints`, patch `w3-fill-paints.patch`, made against `origin/master` `fb871270`, which holds the first delivery.

## Verdicts

1. **All 16 fixtures are graded against Flash's pictures and pass.** `translucent_bitmap` at LOW is exact in both VMs. The others are not exact; their limits are the measured numbers.
2. **The four `translucent_bitmap` traces are Flash's and pass** (they fail on master). So do the two traces of the above-alpha probes, which are now fixtures.
3. **Lead 1 is mostly solved.** Flash smooths a bitmap with 8-bit weights and cuts after each of the two passes, enlarged or shrunk. `avm1_morph_paints_high` goes from 13,224 to 1,717 channels more than 2 off.
4. **The matrix of a morph gradient is not rounded:** 2,558 to 33 channels off.
5. **No row moved away from a golden, and no corpus verdict changes** against master.
6. **Not verified by Flash:** the four `invisible_paint` fixtures have no golden yet (request 1).

**Two claims in the request do not hold in the captures:**
- `copyPixels` with `mergeAlpha` **stops at 255** in both VMs. It does not wrap, as our AVM2 did.
- The colour of a PNG in a JPEG tag is `c * a >> 8`. Cutting `c * a / 255` fails at alpha 51 and 200.

**Grade with `categories=full`, both modes, and one run with `images=true`:** the bitmap shader changed for every movie. This box ran 441 rows, not the corpus.

## Files

The patch covers `SWFRecomp`, `SWFModernRuntime`, `ruffle-tests/render_canary_tests.txt`, `ruffle-tests/tests/swfs/regression` **and `ruffle-tests/policy`** (one new entry at the end of `RUFFLE_VS_FLASH_DIFFERENCES.md`). It holds binary files: use `git apply`.

**New files**, under `ruffle-tests/tests/swfs/regression/`:
- `output.expected.png` in each of the 16 fixtures (the captures, unchanged)
- `avm1_bitmap_above_alpha/`, `avm2_bitmap_above_alpha/` (the probes `above_alpha_*`, trace only)
- `avm{1,2}_invisible_paint_{high,low}/`

**Changed fixtures:** the four `translucent_bitmap` `output.txt`; `avm2_child_bitmap_fill_low` no longer prints the comparison of the two halves of `draw()`, as Flash prints an object there. Its picture is graded instead.

## What Flash does, and what changed

| rule | code |
|---|---|
| `getPixel32` of a level above its alpha: `c * 255 / a`, rounded, not limited; what does not fit in 8 bits is OR-ed into the channel above | `flash_color_matrix.h` `flash_unmul_pixel`, both VMs |
| Such a level is added to the ground in a fill, also at alpha 0. The bitmap textures now hold premultiplied levels | `render_webgpu.c` `fill_level`, `fs_fill_premul` |
| `copyPixels` with `mergeAlpha` stops at 255 | `avm2_bitmap.c` `blend_sat` |
| PNG or GIF in a JPEG tag: `c * a >> 8`, opaque pixels as they are | `jpeg_helpers.hpp` `straight_level` |
| `perlinNoise` in a transparent bitmap is limited to its alpha when stored. Inferred: it keeps the capture of `avm2_bitmap_points` true | `flash_limit_to_alpha` |
| A translucent PNG in a JPEG2 tag is transparent in AVM1 `loadBitmap` | `swf.cpp` |
| Only an opaque `attachBitmap` paints whole pixels at HIGH; a transparent one is antialiased | `draw_bitmap_object` |
| Smoothing: 8-bit weights, a cut after each pass | `bilinear_cut` |
| The matrix of a morph gradient is not rounded; that of a morph bitmap stays rounded, which is closer | `morph_paths.h` `morph_matrix` (one argument more; the points are untouched) |

**Kept as it was:** the border texels of a turned `Bitmap`, and of a shrunk bitmap that does not repeat. The new blend put `avm2_turned_bitmap_high` and `from_shumway/acid/acid-bitmap-fill` over their limits there. No limit was raised.

**A fault of mine, found by the canary and fixed:** an invisible solid fill (alpha 0) painted its full colour at LOW, seen as a yellow panel in `avm2/away3d_advanced_shallow_water_demo` (3,082 to 7,277 outliers, now 3,082 again). `invisible_paint` holds that case, and a bitmap in a clip at alpha 0.

## Fixtures against Flash

Channels off the capture: all / more than 2 / largest. Clean master `fb871270` against the patch, same box.

| fixture | master | patch |
|---|---|---|
| `avm1_translucent_bitmap_low` | 21,760 / 1,792 / 60 | **0** |
| `avm2_translucent_bitmap_low` | 21,888 / 1,920 / 252 | **0** |
| `avm1_translucent_bitmap_high` | 60,795 / 6,742 / 244 | 39,191 / 402 / 127 |
| `avm2_translucent_bitmap_high` | 59,019 / 3,390 / 252 | 39,191 / 402 / 127 |
| `avm1_child_bitmap_fill_high` | 20,724 / 8,523 / 17 | 3,541 / 99 / 16 |
| `avm2_child_bitmap_fill_high` | 20,624 / 8,433 / 12 | 3,429 / 1 / 3 |
| `avm1_child_bitmap_fill_low` | 151 / 135 / 255 | the same |
| `avm2_child_bitmap_fill_low` | 137 / 121 / 255 | the same |
| `avm1_gradient_after_bitmap_high` | 1,029 / 670 / 16 | 810 / 670 / 16 |
| `avm1_gradient_after_bitmap_low` | 513 / 192 / 255 | 294 / 192 / 255 |
| `avm2_gradient_after_bitmap_high`, `_low` | 303 / 0 / 2 | 84 / 0 / 1 |
| `avm{1,2}_morph_gradient_spread_{high,low}` | 2,558 / 141 / 12 | 33 / 1 / 3 |

**Spread and interpolation are right**, also for a `DefineMorphShape` with those bits set: the static and ratio 0 columns are exact.

## Rows whose picture moves

Channels off the golden, all / more than 2 / largest:

| row | golden | master | patch |
|---|---|---|---|
| `avm2/graphics_bitmaps` | Flash | 586 / 3 / 27 | 422 / 3 / 27 |
| `from_shumway/acid/acid-bitmap-fill` | Flash | 205,359 / 54 / 11 | 60,177 / 54 / 11 |
| `from_shumway/acid/acid-color-0` (fails before and after) | unknown | 252,739 / 44,659 / 255 | 252,737 / 44,656 / 255 |
| `regression/avm1_attach_bitmap_high` | Flash | 134,749 / 437 / 105 | 29,011 / 39 / 106 |
| `regression/avm2_bitmap_objects_high` | Flash | 75,067 / 29 / 10 | 16,627 / 6 / 10 |
| `regression/avm2_bitmap_paint_snap` | Flash | 2,013 / 0 / 1 | 1,393 / 0 / 1 |
| `regression/avm2_mask_edges_high` | Flash | 11,822 / 32 / 29 | 10,469 / 32 / 29 |
| `regression/avm2_minified_bitmap_high` | Flash | 90,085 / 8 / 11 | 27,203 / 7 / 11 |
| `regression/avm{1,2}_minified_bitmap_timeline_high` | Flash | 63,366 / 0 / 2 | 15,708 / 0 / 2 |
| `regression/avm2_turned_bitmap_high` | Flash | 73,768 / 545 / 30 | 10,594 / 547 / 30 |
| `regression/avm1_morph_paints_high` | capture, not graded | 56,088 / 13,224 / 255 | 31,525 / 1,717 / 255 |
| `regression/avm2_morph_paints_high` | capture, not graded | 55,856 / 12,997 / 255 | 31,288 / 1,486 / 255 |
| `regression/avm1_morph_paints_low` | capture, not graded | 2,587 / 2,283 / 255 | 2,307 / 2,283 / 255 |
| `regression/avm2_morph_paints_low` | capture, not graded | 2,524 / 2,220 / 255 | 2,244 / 2,220 / 255 |

Slot `w3-morph-scan` should measure its `morph_paints` limits again after this lands.

## Checks

| what | result |
|---|---|
| All 326 canary members and 115 other rows near the change, graphics, final code | the 16 fixtures' pictures pass, 14 of them failing on master; every other image verdict is as on master. 29 image rows fail on both |
| the same, against the numbers of master | `acid-color-0` 25,217 to 25,220 outliers (its golden is not Flash's); `avm{1,2}_minified_bitmap_timeline_high` 303 to 0; `avm1_attach_bitmap_high` largest difference 105 to 106 |
| 31 rows with the final code, no-graphics: all fixtures of this slot and the `BitmapData` tests next to them | all pass |
| 187 rows, no-graphics, before the merge of master and the fix for alpha 0 (renderer only) | same as master: only `avm2/loader_load` and `mixed_avm/avm1_loads_avm2` fail, known |
| `git apply --check -R` on the branch, `git apply --check` on master | clean |

- `regression/avm2_gradient_focal_steps` fails its trace on this box **on master too**, with the same output (not a new fault).
- In this last leg the master tree could reuse C code written by my recompiler. The two recompilers differ only for a translucent PNG or GIF in a JPEG tag. The fixture table comes from runs that recompiled everything.
- `from_shumway/acid/acid-large` did not compile on the master tree in that leg, for lack of memory on this box. Its picture is the same with the older master `5c11161a` and the patch.
- Not built: the browser bundle (no Emscripten here). **The SIMD arm of `blend_over_span_simd` changed too and is unbuilt**: a browser build should come before the release.
- Upstream mirror: Ruffle `3901ab5e47c4b2e0d42abd686c3efa995754fad6`.

## EXPECTED-FLIP LEDGER

| axis | row | change |
|---|---|---|
| trace, both modes | `regression/avm{1,2}_translucent_bitmap_{high,low}` | **fail → pass** |
| trace, both modes | `regression/avm{1,2}_bitmap_above_alpha`, `regression/avm{1,2}_invisible_paint_{high,low}` | new, pass |
| image | the 16 fixtures | newly graded, pass |
| both | everything else | no change of verdict; pictures move as in the table |

`flash_fixes` candidates: none.

## Not finished

| what | what completes it |
|---|---|
| Golden pictures of `invisible_paint` | request 1, then `output.expected.png`, `[image_comparisons.output]` at tolerance 0 and a canary row for `avm2_invisible_paint_low` |
| Tighter limits for captured fixtures that got better (`minified_bitmap_timeline_high`: 303 outliers allowed, 0 needed) | lower them once CI shows the same numbers |

## New unclaimed leads

1. **Translucent paint at HIGH is one level high on a coloured ground**: 39,000 channels of `translucent_bitmap_high`, never more than 1. Flash uses the integers of `flash_over`; the GPU's blend unit rounds. The fix needs a copy of the ground at HIGH, as LOW has.
2. At HIGH, a partly covered edge pixel of a paint with a level above alpha wraps past 255 in Flash. About 400 channels of the same fixture; no corpus row is known.
3. The border texels of a turned or shrunk bitmap at HIGH follow an unknown rule: 445 outliers in `avm2_turned_bitmap_high`, 54 in `acid-bitmap-fill`.
4. Flash draws the gradient line of `gradient_after_bitmap` differently in AVM1 and AVM2. Ours fits AVM2; AVM1 has 670 channels more than 2 off at HIGH, 192 at LOW.
5. Images loaded at run time cut `c * a / 255` (`image_decode.c`), where a PNG in a tag is `>> 8`. Not measured.
6. Still open from the first delivery: a morph stroke painted with a bitmap reads its bitmap number from `d[6]`, the width; bitmaps of imported movies may shift the numbers of the root's; AVM2 does not decode DefineBitsLossless2 format 4.

## LOCAL ORACLE REQUESTS

FLASH, Linux, image with `direct_shot.py` after about 5 frames.

1. `regression/avm1_invisible_paint_high` at HIGH, `_low` at LOW, `avm2_invisible_paint_high`, `_low`. We expect two colours only, (20, 40, 160) and (0, 160, 40). The third square is the interesting one: does a red level of 60 stored at alpha 0 vanish in a clip at alpha 0?
