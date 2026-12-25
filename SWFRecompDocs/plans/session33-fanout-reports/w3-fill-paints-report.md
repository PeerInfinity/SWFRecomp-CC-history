# w3-fill-paints: gradients and bitmaps with the wrong matrix or colours

**Status: final.** Branch `fanout/w3-fill-paints`, patch `w3-fill-paints.patch`.

## Verdicts

1. **Gradient after a bitmap fill: fixed**, for fills, lines, morphs, loaded movies and gradients drawn by script. No movie of the corpus shows the fault, so no corpus row moves for it. The new fixture does: 17,341 to 25,625 channels were wrong, now 3 to 6 (rounding).
2. **Translucent bitmaps too dark: fixed** for DefineBitsLossless2 formats 3 and 5. The bitmap tables now hold colours multiplied by alpha, as Flash keeps them. That also repairs AVM1 `loadBitmap` of a JPEG or PNG with alpha, where `getPixel32`, `draw` and `copyPixels` gave wrong colours.
3. **Bitmap fills of a loaded AVM2 movie: drawn**, on the stage and by `BitmapData.draw`.
4. **Spread and interpolation of a morph gradient: done.** On clean master such a movie does not even recompile.
5. **One row flips: `from_shumway/bitmapbuttons`, image, fail to pass.** Its golden is Flash's. No row moved away from a golden, and no trace changed.

**Not proven against Flash:** there is no capture of the 16 new fixtures yet. The `getPixel32` lines in the four `translucent_bitmap` traces are our own values, not Flash's. Requests are at the end.

**Grade with `categories=full`, both modes:** the recompiler's output changes, and so does code that only the no-graphics build used to skip.

## How to apply

The patch is made against **`origin/master` `7bd84834` with `origin/fanout/w3-morph-scan` `8b9200b3` merged in**, as the brief asks. Land `w3-morph-scan` first. A diff against `origin/master` alone would contain that work too.

- `w3-morph-scan` now conflicts with master in one line of `hqs_scan_path` (`render_webgpu.c`), because `w3-blend-levels` shortened `hqs_item`. Take: `hqs_items[i] = hqs_item(ctx, p->sx, p->sy, g_hqs.cxform_id, p->stroke || !hqs_apart);`
- With `w3-scaled-window` applied as well, all code merges cleanly. Only the rows added at the end of `regression/README.md` collide: keep both.
- The patch holds binary files (20 SWFs): use `git apply`.

**New files**, all under `ruffle-tests/tests/swfs/regression/`:
- `_lib/fill_paints.py` (writes the fixtures and compares the parts of a picture that must be equal)
- `avm{1,2}_gradient_after_bitmap_{high,low}/`
- `avm{1,2}_translucent_bitmap_{high,low}/`
- `avm{1,2}_child_bitmap_fill_{high,low}/` (also `child.swf`)
- `avm{1,2}_morph_gradient_spread_{high,low}/`

Each directory has `test.swf`, `test.toml` and `output.txt`. Not in the patch: `w3-fill-paints/above_alpha_avm1.swf` and `above_alpha_avm2.swf`, the probes of request 5.

## What was wrong and what changed

**Matrix table.** A gradient's number was used both for its colours and for its matrix, but bitmap fills put matrices into the same table without counting. Now the gradients' matrices come first and the bitmap fills' after them (`swf.cpp` `putStyleIndex`, `shapeRows`). Table names, the child tables and the browser's getters are unchanged.

**Premultiplied tables.** All bitmap tables hold premultiplied levels, in both VMs. The renderer makes them straight when it uploads them (`bitmap_straight`). I checked all 32,895 pairs of colour and alpha: multiplying again gives every level back.
- JPEG with alpha is cut to its alpha and no longer divided. A PNG or GIF in a JPEG tag is multiplied once.
- AVM2's `BitmapData.draw` multiplied embedded bitmaps twice; it no longer does.
- A shrunk opaque bitmap could come out of `draw()` with alpha 254, from float noise. It is now 255.

**Loaded AVM2 movies.** The exclusion in `resolve_shape_geom` is gone. A child's bitmaps are uploaded before the pools are closed (it was done after, without effect), and `draw()` finds them through `ng_childBitmap`.

**Morph gradients.** Bits 6 and 7 (spread) and 4 and 5 (interpolation) are read and reach the renderer.

## Corpus rows whose picture moves

Channels off the golden at tolerance 0, clean master against the patched tree, on one box:

| row | golden | moved | before | after | verdict |
|---|---|---|---|---|---|
| `from_shumway/bitmapbuttons` | Flash | 2,331 | 22,016 (max 9) | 21,059 (max 2) | **fail → pass** (39 outliers → 0) |
| `avm2/pixelbender_dithering` | Flash since upstream `5128d3943` | 1 | 27 | 26 | pass, pass |
| `from_shumway/as3-loader/events/loader-events` | none | 76,758 | - | - | stage was blank, now shows its two pictures |
| `from_gnash/misc-ming.all/BitmapDataDraw` (3 variants) | none | 2,765, at most 2 levels | - | - | opaque pixels stay opaque in `draw()` |

I found the candidates by recompiling the 4,247 SWFs of the mirrors with the old and the new recompiler. 23 movies have translucent bitmaps; three of them move (the first three rows). `BitmapDataDraw` has only opaque ones and moves for the alpha of 254 described above. `from_avmplus` and `audio` were not downloaded, so they are not in the scan.
`w3-morph-scan` itself moves `avm{1,2}_child_shapes_*` and `avm2_morph`; that is in its own ledger.

## Fixtures: parts that must be equal

Channels that differ between the two parts:

| fixture | clean master | master + `w3-morph-scan` | patched |
|---|---|---|---|
| `avm1_gradient_after_bitmap_high` / `_low` | 25,625 / 25,312 | - / 17,341 | 3 / 6 |
| `avm2_gradient_after_bitmap_high` / `_low` | 17,651 / 17,338 | 17,654 / - | 3 / 6 |
| `avm1_child_bitmap_fill_high` / `_low` | 1,074 / 1,037 | - / 1,032 | 18 / 18 |
| `avm2_child_bitmap_fill_high` / `_low` | 33,411 / 29,673 | - / 44,358 | 18 / 18 |
| `avm1_morph_gradient_spread_high` / `_low` | does not recompile | - / 124,167 | 5 / 5 |
| `avm2_morph_gradient_spread_high` / `_low` | does not recompile | 124,167 / - | 5 / 5 |

A dash means not measured. What is left is rounding in the shader: a parent that draws the scene of `child_bitmap_fill` twice, 200 px apart, differs by the same 18 channels.

`translucent_bitmap` has no equal parts. The patch moves 63,168 to 80,751 channels of its pictures. On clean master its four traces mismatch, and so does the trace of `avm2_child_bitmap_fill_low`; all pass with the patch. For example, a JPEG pixel (200, 100, 40) copied with `mergeAlpha` at alpha 0 gave `ffdc8dc7` in AVM2, and now leaves the ground as it was.

## Checks

| what | result |
|---|---|
| 16 fixtures, graphics and no-graphics | all pass |
| 59 rows near the change, graphics, before the merge of master | same verdicts as before but for `bitmapbuttons`; only the four rows above moved |
| the same rows and seven more that draw bitmaps, no-graphics | all pass |
| those seven, and 12 loader, import and mixed-VM rows, graphics | same verdicts and same pictures as without the patch |
| after the merge of master: 12 headline rows, all fixtures (graphics), 8 fixtures (no-graphics), 4 blend and mask rows | pass, but for `acid-color-0` (image, fails before and after, same picture) |
| canary | a subset through the rows above, not the whole set. Both rows that cover translucent fills are members already |
| `git apply --check -R` on the branch, `git apply --check` on the base | clean |

Failing on clean master too, with the same output: `avm2/loader_load` and `mixed_avm/avm1_loads_avm2` (trace, known), and `regression/avm1_draw_blend_modes` (trace, 34 lines, landed with `7bd84834`; seen on this box, no CI run of it checked).
Upstream mirror: Ruffle `3901ab5e47c4b2e0d42abd686c3efa995754fad6`.
Not built here: the browser bundle, as there is no Emscripten on this box. By reading, the host already sets `bitmap_count` and the guest's getters keep their names.

## EXPECTED-FLIP LEDGER

| axis | row | change |
|---|---|---|
| image | `from_shumway/bitmapbuttons` | **fail → pass** |
| trace | the 16 new fixtures | new, pass, in both modes |
| trace | everything else | no change |
| image | everything else | no change of verdict; `pixelbender_dithering`, `loader-events` and `BitmapDataDraw` move as in the table |

`flash_fixes` candidates: none.

## Not finished

| what | what completes it |
|---|---|
| Golden pictures for the 16 fixtures | requests 1 to 4: add each capture as `output.expected.png` with an `[image_comparisons.output]` section, then add the rows to `render_canary_tests.txt` |
| A colour stored above its alpha in a DefineBitsLossless2 bitmap | request 5. We keep it in `BitmapData`, but a fill cuts it to the alpha, so the two differ today. If Flash shows it brighter in a fill too, the static pools must hold premultiplied levels |
| `copyPixels` of such a pixel with `mergeAlpha`: AVM2 wraps past 255 (`03`), AVM1 stops at 255 | request 5; `blend_over` in `avm2_bitmap.c` |

## New unclaimed leads

1. **An enlarged, turned, smoothed bitmap at HIGH is sampled slightly beside Flash's point.** In the new capture `wave-3-captures/morph/avm1_morph_paints_high.png` the bitmap cells hold almost all of the 13,224 channels that are more than 2 off; the gradients are right but for edge pixels. At ratio 0, moving the sample by 1/32 texel in u and 1/64 in v lowers the mean error from 2.36 to 0.61. At ratio 1 no shift fits better. The rule for a turned bitmap in the comment above `BITMAP_MIP_SNAP_FN` is not applied to enlarged smoothed ones, and may be the cause. `morph_matrix` rounding is the other candidate.
2. A morph stroke painted with a bitmap reads its bitmap number from the field of the stroke's width (`d[6]`). No corpus movie has one.
3. Bitmaps of imported movies (ImportAssets) may register before the root's and shift their numbers. Found by reading, not reproduced.
4. AVM2 does not decode DefineBitsLossless2 format 4.

## LOCAL ORACLE REQUESTS

FLASH, Linux, image with `direct_shot.py` after about 5 frames. The AVM2 movies set `stage.quality` themselves; `_high` and `_low` of an AVM1 fixture are the same SWF.

1. `regression/avm1_gradient_after_bitmap_high` at HIGH, `_low` at LOW, `avm2_gradient_after_bitmap_high`, `_low`. Is row 1 equal to row 3?
2. `regression/avm1_translucent_bitmap_high` at HIGH, `_low` at LOW, `avm2_translucent_bitmap_high`, `_low`. **Also the trace** (`run_trace.py`) of one movie per VM: it replaces `output.txt`.
3. `regression/avm1_child_bitmap_fill_high` at HIGH, `_low` at LOW, `avm2_child_bitmap_fill_high`, `_low`; each needs `child.swf` beside it, after about 12 frames.
4. `regression/avm1_morph_gradient_spread_high` at HIGH, `_low` at LOW, `avm2_morph_gradient_spread_high`, `_low`. The last row is a DefineMorphShape (not 2) with the same bits set: does Flash use them there?
5. `w3-fill-paints/above_alpha_avm1.swf` and `above_alpha_avm2.swf`: trace only. What does Flash make of a red level above alpha?
