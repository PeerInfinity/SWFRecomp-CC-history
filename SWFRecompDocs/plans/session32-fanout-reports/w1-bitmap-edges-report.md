# s32 w1-bitmap-edges: bitmap edges, loaded images, and kept mip levels

`w1-bitmap-edges.patch` applies to master `6d130077`, which is merged into this branch. It was made with `--binary`, so `git apply` restores the SWFs and pictures too.
Besides the source it changes `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end) and `regression/README.md`. The A/B gate ran on `da00181c`,
where the work started; on the merged code the 11 headline rows and 5 neighbours were run again (see "Gate").

New files:
- `SWFRecompDocs/plans/session32-fanout-reports/w1-bitmap-edges-report.md` (this file), `w1-bitmap-edges.patch`
- `ruffle-tests/tests/swfs/regression/avm1_loaded_image_high/{Test.as,tex.png,test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm1_loaded_image_low/{tex.png,test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm2_turned_bitmap_high/{Test.as,test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm2_turned_bitmap_low/{test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm1_bitmap_keep/{create_test_swf.py,test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm2_bitmap_keep/{create_test_swf.py,test.swf,test.toml,output.txt,output.expected.png}`

## Verdicts

| # | item | verdict |
|---|---|---|
| 1 | `attachBitmap` 1:1 at a fraction of a pixel | **GO**, exact at both qualities |
| 2 | loaded images | **GO**, the old quad is gone. They do **not** fit the `attachBitmap` rule: they follow an unsmoothed AVM2 `Bitmap`, without mip levels |
| 3 | turned bitmaps | **GO**. LOW is exact; HIGH within 3 levels but for a few outline pixels. s31 was wrong twice (below) |
| 4 | first column and row, black pixels | **GO** for everything along the axes and for `attachBitmap`. **HOLD** for turned, shrunk, smoothed AVM2 `Bitmap`s |
| 5 | keeping mip levels | **GO**: 0 uploads on a frame without writes. Not timed on a GPU |
| 6 | `acid-image` | **solved**, not only diagnosed: 277 channels to 0 (budget 9) |

## Before and after

Channels over the tolerance, clean `da00181c` against the patch on it, same box, `--mode=graphics`, `-O2`.

| test | tolerance | before | after |
|---|---|---|---|
| `regression/avm1_loaded_image_high` (new) | 3 | 148,402 | 35 |
| `regression/avm1_loaded_image_low` (new) | 0 | 40,441, and trace mismatch | 6, trace pass |
| `regression/avm2_turned_bitmap_high` (new) | 3 | 95,669 | 445 |
| `regression/avm2_turned_bitmap_low` (new) | 0 | 25,848 | 0 |
| `regression/avm1_attach_bitmap_high` | 3 | 4,390 | 37 |
| | 64 | 1,269 | 4 |
| `regression/avm1_attach_bitmap_low` | 0 | 306 | 0 |
| `regression/avm2_bitmap_objects_high` | 3 | 1,121 | 6 |
| `regression/avm2_bitmap_objects_low` | 0 | 0 | 0 |
| `from_shumway/acid/acid-image` | 11 | 277 | 0 |
| `regression/avm1_bitmap_keep`, `avm2_bitmap_keep` (new) | 0 | see "Keeping the levels" | 0 |

The budgets of the three `avm1_attach_bitmap_*` / `avm2_bitmap_objects_high` rows are tightened to the "after" column, so those rows fail on the old code.

## What Flash does

1. **`attachBitmap` at 1:1**: the origin rounds to 1/4 px at HIGH (whole px at LOW), then to a whole pixel, halves up. Texels are copied.
2. **Loaded images** (`loadMovie`): nearest texel of the full-size image at every scale, no mip level. Edges are antialiased at HIGH, unlike `attachBitmap`'s.
3. **Turned bitmaps.**
   - *Outline at HIGH.* The four corners round to 1/4 px. Coverage counts 4 x 4 points per pixel, at x + (k + 1/2)/4 and y + j/4. 4 MSAA samples cannot
     give those 16 levels, so the shader counts, on a quad drawn 2 px larger (`BITMAP_OBJ_FNS`, `obj_cover`).
   - *Outline at LOW.* The rule of shape outlines, so the LOW scan draws it (`draw_bitmap_quad` calls `render_webgpu_lowq_fill_path`).
   - *Unsmoothed `attachBitmap` at HIGH.* Every partly covered pixel is black, blended by its coverage. Smoothed ones keep the texture.
   - *Sample shift.* s31's (w - |A| - |C|) / 2 holds except where A and C are both negative (200 degrees): there it is (w - ||A| - |C||) / 2.
   - **s31 was wrong on two points**: turned `attachBitmap` clips *are* antialiased at HIGH, and the shift at 200 degrees.
4. **Edges of a shrunk, smoothed bitmap.** Where one of the texels to blend is the first or lies past the last, Flash does not blend. `attachBitmap` takes the
   upper left texel. An AVM2 `Bitmap` takes the mean over the pixel's area, which gives s31's measured weights .375, .625 and .125 / .75 / .125.
   An unsmoothed `attachBitmap` reads black outside the bitmap; this shows where an edge falls exactly on a pixel centre.
5. **`acid-image`** is a photo in a turning `Bitmap`: the cause was the 16-point outline. Two pixels are still off, by at most 9 levels.

## Keeping the levels

`render_webgpu.c`, comment "Kept layers"; `dynamic_bitmap_acquire`, `bitmap_keep_key`, `bitmap_hash`.

- **Where.** A shrunk bitmap keeps the pool layer it was uploaded to. The next draw of the same pixels reuses it and uploads nothing, not even the base level.
- **Memory.** Nothing is added on the GPU: the layers are the pool's own. An upload takes a layer that keeps nothing first, then the one unused for longest.
  A pool only grows when one frame needs more layers, as before. The CPU side is 32 bytes per layer.
- **What says "unchanged".** AVM2: `BitmapData.version`, a number no other bitmap ever has, renewed by every writer (`BD_MUTATOR` lists 20 methods; also
  ShaderJob and `drawToBitmapData`). AVM1 bitmaps and bitmap fills: a 64-bit hash of the pixels, so no writer has to report anything.
  The hash takes 0.07 ms for 512 x 512 on this box; the coordinator measured about 0.5 ms for the levels and 0.9 ms for the upload it replaces.
- **Dispose and free.** A disposed bitmap is not drawn, and its version never returns. The layer is reused in time.
- **Loaded images** read no mip level, so they are never kept.
- `bd_*__mut` now renews the version after the call as well: `draw()` can render the receiver's own old pixels before it writes the new ones.

Counter (`SWF_BITMAP_KEEP_STATS=1`), `regression/avm2_bitmap_keep`, 24 shrunk bitmaps:

| frame | what happens | uploads, mip builds | reused |
|---|---|---|---|
| 4 | nothing | 0 | 24 |
| 5 | 20 cells change, 1 is disposed | 20 | 3 |
| 6 | nothing | 0 | 23 |
| 7 | 9 cells change | 9 | 14 |
| 8, 9 | nothing | 0 | 23 |
| every frame with `SWF_BITMAP_KEEP=0` | | 23 | 0 |

**The fixture can fail.** With the version bump disabled it is off by 6,788 channels, and `SWF_BITMAP_KEEP_CHECK=1` (compares the pixels on every reuse) aborts.
The whole AFTER leg below ran with that check on: no abort.

**To time it:** the page of `mip-cost-probe` (16 `Bitmap`s of one 512 x 512 bitmap) should go from 16 uploads and mip builds per frame to none. `SWF_BITMAP_KEEP=0` gives
the old cost in a native build.

## Gate

333 rows on each leg, 401 pictures: every member of `render_canary_tests.txt` (LOW and HIGH) and every image row whose SWF or name mentions a bitmap, `attachBitmap`,
`beginBitmapFill`, `loadMovie` or an image. Both legs were built at `-O0` to save time; the headline table above is `-O2`, and gives the same numbers.

- **393 of 401 pictures are identical byte for byte.** The other 8 are the intended ones: `acid-image`, `avm1_attach_bitmap_{high,low}`, `avm1_loaded_image_{high,low}`,
  `avm2_bitmap_objects_high`, `avm2_turned_bitmap_{high,low}`. All 8 are nearer to Flash.
- **No status move** but `acid-image` (image fail to pass) and the new rows. `avm2_bitmap_objects_low`, the minified fills and all `loadmovie*` image rows are unchanged.
- **This box renders what CI renders:** all 397 comparisons of the clean leg that CI has published give CI's own message, outlier count included.
- `regression/`: 102 members ran in both legs, no loss. The rest of the suite was not run here.
- No-graphics, patch only: 24 of 24 pass (the six new fixtures, four LOW rows whose SWF mentions the quality, and 14 other sampled rows).
- 41 trace-only rows (AVM1 `bitmap_data*`, `bitmapdata_*`, `loadmovie*`, `unloadmovie*`, gnash `BitmapData-v*`, `BitmapDataDraw`, `LoadBitmapTest`), patch only: 41 of 41 have the status CI last published.
- **Merged code** (`-O2`): the 11 headline rows give the "after" numbers again; `lowq_join_probe`, `lowq_stroke_probe`, `avm2_minified_bitmap_{high,low}` and
  `avm1/movieclip_methods_with_loaded_image` pass. No wider gate was run after the merge.
- `from_avmplus` was not downloaded and not run.

The canary could not see this change class, so the six fixtures are appended to `render_canary_tests.txt`.

## EXPECTED-FLIP LEDGER

Trace axis:
- New rows, pass in both modes: `regression/avm1_loaded_image_high`, `avm1_loaded_image_low`, `avm2_turned_bitmap_high`, `avm2_turned_bitmap_low`, `avm1_bitmap_keep`, `avm2_bitmap_keep`.
- No other status move.

Pixel axis:
- fail to pass: `from_shumway/acid/acid-image` (`output`).
- New, pass: the six rows above.
- Stay pass on tighter budgets: `regression/avm1_attach_bitmap_high`, `avm1_attach_bitmap_low`, `avm2_bitmap_objects_high`.
- No picture moves outside these rows.
- Losses: none.

Grading needs `categories=full` and `images=true`, plus the **no-graphics leg**: `action.c` and `verify_output.py` changed for it (next section).

## Functions touched

- `render_webgpu.c`: macros `BITMAP_MIP_VS`, `BITMAP_MIP_ENLARGED`, `BITMAP_MIP_FNS` (`mip_sample`), new `BITMAP_OBJ_*`; new `bitmap_keep_opt`, `bitmap_hash`, `bitmap_keep_key`, `bitmap_frame_begin`,
  `bitmap_obj_in_range`; `bitmap_pool_alloc`, `dynamic_bitmap_acquire`, `draw_bitmap_quad`, `render_webgpu_draw_bitmap_object`, `render_webgpu_draw_bitmap_tris`; two lines at the end of the
  main fragment shader; the per-frame pool reset; pool release. **No `lqs_*` function changed**; one new caller of `render_webgpu_lowq_fill_path`. The 3D quad
  (`render_webgpu_draw_bitmap_quad_turned`) only passes one more argument.
- `render_webgpu.h`, `renderer.h`, `render_stub.c`: `kind` and `version` parameters, `BitmapLayer`, two fields at the end of `BitmapPool`'s dynamic part.
- `tag.c`: `attached_bitmap_render_cb`; the origin snap in `apply_dynamic_mc_transforms` now covers loaded images.
- `avm2_display.c`: the one call. `avm2_bitmap.c`: `BD_MUTATOR`.
- `action.c`: `attachBitmap` stores whether the bitmap has alpha; `loadBitmap` records it; `bitmapDataDispose`; `g_stage_quality`. `image_decode.c`: the free.
- `verify_output.py`: no-graphics builds of LOW tests get `-DMSAA_SAMPLES=1`, as graphics builds always did.

Fixed on the way:
- `dispose()` freed pixels that clips still pointed at (`attached_bitmap_pixels`), a use after free. Those clips now show nothing.
- Loading an image into a clip that held an `attachBitmap` freed the `BitmapData`'s pixels.
- AVM1 `_quality` started as "HIGH" in a LOW movie; the capture reads "LOW".

## Refuted

- "Loaded images follow the `attachBitmap` rule": their edges are antialiased, and they never read a mip level.
- Area coverage for turned outlines: about 45 wrong edge pixels per cell, against 0 to 7 with 16 points.
- For the HOLD (turned, shrunk, smoothed AVM2): the mean rule makes the four cells worse (160 to 175, 58 to 239, 0 to 229 and 155 to 237 channels), the point rule too (281, 266, 230, 278).

## Left over

- **HOLD: first and last texels of turned, shrunk, smoothed AVM2 `Bitmap`s**: 370 of the 445 channels in `avm2_turned_bitmap_high`, mostly under 20 levels. Drawn with plain blending.
  Completion: a capture that isolates one border texel at several angles (request 3), then a term in `obj_border`.
- 14 edge pixels of `avm1_loaded_image_high`, one coverage step each, and 2 outline pixels of `avm1_loaded_image_low`: a sample point lies exactly on an edge.
- An odd-sized smoothed AVM2 `Bitmap` shrunk 3x or more has no mip level to read; its border keeps plain blending. No capture.
- A turned bitmap used as a mask keeps the 4-sample outline.

## New unclaimed leads

1. **Keep every AVM2 `Bitmap`, not only shrunk ones.** The version makes a hit free, and an unshrunk 512 x 512 upload costs about 0.9 ms per draw. In `render_webgpu_draw_bitmap_object` only
   the `mips == 0` test in `bitmap_keep_key` stands in the way. Measure a blitting game first: bitmaps that change every frame gain nothing.
2. AVM1 `applyFilter` with a `BlurFilter(0, 0)` leaves the target unchanged in ours; Flash may copy the source. No capture (found while writing `avm1_bitmap_keep`).
3. `BitmapData.loadBitmap` of a lossless image without alpha: we answer `transparent == true`, but Flash draws it like an opaque bitmap (item 4), so `false` is likely.

## LOCAL ORACLE REQUESTS

The first two confirm computed pictures; the others are open questions.

1. FLASH: `regression/avm2_bitmap_keep`, image and trace, frame 8, direct, HIGH: compare with `output.expected.png` (computed, tolerance 0).
2. FLASH: `regression/avm1_bitmap_keep`, the same.
3. FLASH: `avm2_turned_bitmap` with the smoothed .4 cells at 5, 15, 60, 120, 240 and 300 degrees, image, HIGH and LOW. Settles the HOLD, and the sample shift where both coefficients are
   negative (only 200 degrees is captured). Needs a build: change the angle list in `regression/avm2_turned_bitmap_high/Test.as`.
4. FLASH: `avm1_attach_bitmap_high` with a transparent `BitmapData` (`new BitmapData(64, 64, true)` filled by `draw`), image, HIGH: are the edge pixels black, or clear? Needs a build with `mtasc`.
