# w4-enlarged-bitmap: enlarged, turned bitmaps

**Status: final**

**Apply after `w3-fill-paints` (its SECOND DELIVERY).** The patch is the difference between `origin/fanout/w3-fill-paints` `872790ec` (which holds `origin/master` `3974aed1`) and this branch, which has merged it. Grade with `categories=full`, **both modes** (the recompiler's output changes), and one run with `images=true`.

**One filter is kept, mine:** it is closer to Flash than that of `w3-fill-paints` in every row where they differ, over the captures of both slots (table "The two filters"). Everything else of that slot is kept as it is.

Upstream Ruffle SHA of the mirrors: `406411b2570d542934b45c2adad69d8db9bf4a5f`.

## Verdicts

1. **Enlarged smoothed bitmaps: fixed, and confirmed by the new captures.** Channels more than 2 levels off Flash in `avm2_enlarged_bitmap_high`: 433,651 on clean master `fb871270` → **134**; `avm1_enlarged_bitmap_high`: 442,200 → **198**. All cells of fills, translucent and repeating fills and morphs, at x1.5 to x8 and every angle, are within 2 levels, but for two single pixels; what is left is edges of `Bitmap` objects.
2. **The cause was the rule for bitmaps, not the morph's matrix.** Enlarged smoothed bitmaps did not take our integer path. `w3-fill-paints` found the same; of the two filters I kept mine, which is closer in every row (table "The two filters").
3. **A morph's bitmap offset is whole twips.** I found this apart from `w3-fill-paints`, in the same captures. Its version stays; mine gave the same picture in 37 of 37 rows and is dropped.
4. **An enlarged clipped fill faded to nothing past its right and bottom edge** when the bitmap is smaller than its texture layer. Flash repeats the edge texels; now so do we.
5. **AVM1 `attachBitmap` of a transparent `BitmapData` is drawn as an AVM2 `Bitmap`** (antialiased edges, no black border). `transparent` follows the tag: false for DefineBitsLossless, true for DefineBitsLossless2, even if every texel is opaque.
6. **Item 2, a morph's stroke painted with a bitmap: fixed.** A bitmap line of a DefineShape4 was not drawn at all; it is now. Against Flash only edge pixels are left (30,253 → 61 channels at LOW in AVM1).
7. **Item 3, bitmaps of imported movies: refuted.** `avm1_import_bitmaps` is exact against Flash, and clean master already drew it right.
8. **Item 4, 15-bit bitmaps:** AVM2 decodes them now, opaque, as Flash does; the top bit has no effect. Flash widens the colours by way of 5-6-5 bits, in both VMs; ours were up to 6 levels off.

## New files

- `ruffle-tests/tests/swfs/regression/_lib/enlarged_bitmap.py` (generator of all the fixtures below)
- `regression/avm1_enlarged_bitmap_high`, `_low`, `avm2_enlarged_bitmap_high`, `_low`
- `regression/avm1_morph_bitmap_stroke_high`, `_low`, `avm2_morph_bitmap_stroke_high`, `_low`
- `regression/avm1_lossless2_rgb15`, `avm2_lossless2_rgb15` (`output.txt` = Flash's trace)
- `regression/avm1_import_bitmaps` (`test.swf`, `lib.swf`)

Each has `test.swf`, `test.toml`, `output.txt` and `output.expected.png`, the capture unchanged. Their limits are the numbers left over. **No limit of an existing row is changed by this patch.**

**Two patches:** `w4-enlarged-bitmap.patch` (code, canary list, fixtures; it holds binary data) and `w4-enlarged-bitmap-docs.patch` (four rows at the end of `regression/README.md`, one entry at the end of `RUFFLE_VS_FLASH_DIFFERENCES.md`).

## The rule of the filter

Fitted in whole numbers on `wave-3-captures` (`avm1_child_bitmap_fill_high`), then checked on `wave-4-captures/enlarged_bitmap/`, which it had not seen:

- **Place:** the shift of a turned bitmap, `(wu - |A| - |C|) / 2` texels, holds for enlarged ones too. The step along the row is rounded to 16.16.
- **Weights: 8 fraction bits, cut, not rounded.**
- **Two formulas.** Inside the bitmap: a lerp along each of the two rows and one between them, each cut to 8 bits. Near the border: four weights in 1/256, three of them cut, the fourth the rest of 256.
- **Which one:** a clamped fill takes the first for four pixels at a time, where all four samples lie in [1, size - 1) in u and v. The pixels before such a group go one by one with the second.
- **Repeating fills:** we always use the first. Flash leaves it for a few pixels at the seam; those are at most 2 levels off.

## Changes

- `render_webgpu.c`: `bilinear_flash` and `bilinear_walk` hold the rule and work on the premultiplied textures of `w3-fill-paints` (its `bilinear_once` is gone; `bilinear_cut` stays for the draws without the integer path). Every scaled `Bitmap` takes the integer path, which also ends lost ties of unsmoothed AVM2 ones (1,885 channels at LOW). The morph's stroke reads its bitmap number from its own field.
- `swf.cpp`: `lineBitmap`; DefineBitsLossless is marked as without alpha; 15-bit colours. `abc_timeline.cpp` `decodeLossless`: format 4 of version 2.
- `action.c`: `loadBitmap` takes `transparent` from the tag alone.

## The two filters

Channels off the Flash golden: all / more than 1 / more than 2 / largest. Left: `w3-fill-paints` `872790ec`; right: this branch. Same box.

| Row | `w3-fill-paints` | this branch |
|---|---|---|
| `avm1_enlarged_bitmap_high` | 213,687 / 11,923 / 8,811 / 255 | **22,969 / 473 / 198 / 255** |
| `avm2_enlarged_bitmap_high` | 208,504 / 3,321 / 250 / 255 | **22,919 / 408 / 134 / 255** |
| `avm2_enlarged_bitmap_low` | 1,891 / 1,888 / 1,888 / 255 | **6 / 6 / 6 / 255** |
| `avm1_enlarged_bitmap_low` | 208 / 208 / 208 / 255 | 206 / 206 / 206 / 255 |
| `avm2_turned_bitmap_high` | 10,594 / 882 / 547 / 30 | **7,482 / 720 / 537 / 29** |
| `avm1_attach_bitmap_high` | 29,011 / 678 / 39 / 106 | **22,944 / 60 / 39 / 106** |
| `avm2_bitmap_objects_high` | 16,627 / 126 / 6 / 10 | **15,814 / 94 / 6 / 10** |
| `from_shumway/acid/acid-bitmap-fill` | 60,177 / 175 / 54 / 11 | **59,589 / 171 / 53 / 11** |
| `avm1_child_bitmap_fill_high` | 3,541 / 256 / 99 / 16 | **1,204 / 192 / 99 / 16** |
| `avm2_child_bitmap_fill_high` | 3,429 / 136 / 1 / 3 | **1,088 / 72 / 1 / 3** |
| `avm2_mask_edges_high` | 10,469 / 59 / 32 / 29 | 10,459 / 59 / 32 / 29 |
| `avm{1,2}_translucent_bitmap_high` | 39,191 / 559 / 402 / 127 | 39,121 / 557 / 402 / 127 |
| `avm2_minified_bitmap_high`, `avm{1,2}_minified_bitmap_timeline_high`, `avm2_bitmap_paint_snap`, `avm{1,2}_translucent_bitmap_low`, `avm{1,2}_child_bitmap_fill_low`, `avm{1,2}_morph_paints_{high,low}`, `avm{1,2}_gradient_after_bitmap_{high,low}` | the same | the same |

`w3-fill-paints` left the border texels of turned and shrunk bitmaps as an unknown rule; the second formula is that rule.

## Before and after, rows moved by the other changes

Left: `w3-fill-paints` `872790ec`; right: this branch.

| Row | before | after |
|---|---|---|
| `avm1_morph_bitmap_stroke_high` | 34,148 / 34,123 / 34,074 / 255 | 388 / 385 / 367 / 64 |
| `avm1_morph_bitmap_stroke_low` | 30,253 / 30,253 / 30,253 / 255 | 61 / 61 / 61 / 255 |
| `avm2_morph_bitmap_stroke_high` | 34,118 / 34,094 / 34,044 / 255 | 177 / 176 / 167 / 32 |
| `avm2_morph_bitmap_stroke_low` | 30,246 / 30,246 / 30,246 / 255 | 49 / 49 / 49 / 255 |
| `avm1_lossless2_rgb15` | trace fails; 3,450 / 2,550 / 1,750 / 6 | trace passes; 250 / 150 / 50 / 3 |
| `avm2_lossless2_rgb15` | trace fails; 7,650 / 7,350 / 7,150 / 255 | trace passes; 250 / 150 / 50 / 3 |
| `avm1_import_bitmaps` | exact | exact |
| `visual/define_bits_lossless2_rgb15` | 766 / 766 / 0 / 2 | exact |
| `avm2/bitmap_pixelsnapping` (ignored upstream) | 5,727 / 5,727 / 5,727 / 255 | 4,233 / 4,233 / 4,233 / 255 |

On clean master `3974aed1`, without `w3-fill-paints`, `avm1_morph_paints_high` has 54,183 / 13,580 / 11,546 / 21.

## Checks

- **Before/after, graphics, 491 rows on both trees:** every image row whose movie holds a bitmap, names `BitmapData` or loads a movie, the fixtures of `w3-fill-paints`, every morph fixture, import_assets, every row whose generated C changes, and the rest of the render canary list. 470 are unchanged; no trace, no verdict and no Flash golden got worse.
- **These 491 ran on the first delivery of `w3-fill-paints`.** Its second one adds three lines of code (the offset of a morph's bitmap). After merging it I ran 55 rows again on both trees: all morph rows, its new fixtures, all of mine, and all rows in the tables except the unchanged `avm2_minified_bitmap_high` and `avm2_bitmap_paint_snap`. The numbers in the tables are from that run.
- **Rows that fail on both trees alike:** `avm2_gradient_focal_steps` (trace, one value of 1 in line 98 on this box; not looked into) and 27 picture rows (text, filters, stage3d, gradients; the pictures are identical on both trees).
- **Recompiler:** `recompiler_ab_sweep.sh` over 3,755 movies (every suite but from_avmplus): the generated C differs for 34, all of them in the runs above. Most only gain the "no alpha" line of DefineBitsLossless.
- **no-graphics:** all 11 new fixtures, and 11 rows that load or attach library bitmaps: all pass (run before the last merge, which changes only the renderer).
- **Not run:** the browser build (no Emscripten here), from_avmplus, the whole corpus. The cost of four texel reads instead of one filtered read for enlarged smoothed bitmaps was not measured.
- **Known limit:** builds without the scan (the browser) draw triangles. By reading, an AVM2 bitmap line that was black there is now not drawn, because that fallback paints solid lines only.

## EXPECTED-FLIP LEDGER

Against `w3-fill-paints` `872790ec`:

| Axis | Row | Change |
|---|---|---|
| trace, both modes | the 11 new fixtures | new, pass |
| trace, both modes | everything else | no change |
| picture | the 11 new fixtures | new, pass |
| picture | everything else | no change of verdict; numbers fall as in the tables |

`flash_fixes` candidates: none.

## Not finished

Nothing of the four items. Open details, each at most a few edge pixels, are the leads below.

## New unclaimed leads

1. **Slanted edges differ between a version 8 and a version 15 movie in Flash.** The same turned bitmaps and lines, drawn by AVM1 (SWF 8) and AVM2 (SWF 15), differ by single pixels at LOW and by one sub-sample at HIGH; ours fits version 15. `avm1_enlarged_bitmap_low` has 206 channels off, `avm2_` 6; `avm1_morph_bitmap_stroke_high` 388, `avm2_` 177. Lead 4 of `w3-fill-paints` (a gradient line) looks like the same thing.
2. **A transparent `attachBitmap` at 1:1 on a fraction of a pixel, and a shrunk smoothed one,** were never captured. At 1:1 we copy it as an opaque one; shrunk, we follow the AVM2 `Bitmap`.
3. On the stage, Flash shows some greens of a 15-bit bitmap up to 3 levels below what `getPixel32` reads. We show what it reads.
4. AVM2 lines painted with a bitmap in builds without the scan ("Known limit").
5. The limits of `avm1_attach_bitmap_high`, `avm2_turned_bitmap_high`, `avm2_bitmap_objects_high` and `avm{1,2}_child_bitmap_fill_high` can be lowered once CI shows the same numbers.

## LOCAL ORACLE REQUESTS

None is needed for this patch. For lead 2: a version 8 movie with `attachBitmap` of a `new BitmapData(w, h, true)` at 1:1 on .25, .4 and .5 px, and at 75, 50, 40 and 20 percent, smoothed and not, HIGH and LOW. The generator of `regression/avm1_attach_bitmap_high` (`make_swf.py`) draws these cells for an opaque bitmap; changing its tag 20 to tag 36 is enough.
