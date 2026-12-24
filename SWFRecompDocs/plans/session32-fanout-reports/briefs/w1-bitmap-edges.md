**Bitmap edges at HIGH, loaded images, and a cache for shrunk bitmaps (IMPLEMENTATION).**

One sampler draws fills, AVM2 `Bitmap` objects and AVM1 `attachBitmap` since s31 (`session31-fanout-reports/w3-{minified-bitmaps,bitmap-objects,attach-bitmap}-report.md`; read their "Left over" sections). New captures, all FP32 Linux, in `pre-launch-oracles/`:

1. **`attachBitmap` 1:1 at a fraction of a pixel** (`avm1_loaded_image.{high,low}.lnx.png`, rows 4 and 5): copied unchanged to a whole pixel at both qualities, smoothed or not; HIGH moves by one from offset .4, LOW from .6. We antialias the edges there at HIGH. The README states the rule.
2. **Images loaded with `loadMovie`** (same pictures, rows 1 to 3): scales 20 to 150 %, whole and fractional positions, rotated by 30 degrees. They keep the old quad today. Does the `attachBitmap` rule fit them, edges included? Then remove the exception.
3. **Turned bitmaps**: the outline of turned `attachBitmap` clips at HIGH (`regression/avm1_attach_bitmap_high`, most of its 4,390 channels) and turned AVM2 `Bitmap`s (`avm2_turned_bitmap.{high,low}.lnx.png`: 10 to 200 degrees, scales 1, .4, 1.15). The s31 change for turned AVM2 bitmaps was inferred from AVM1 cells: check it.
4. **The first column and row of shrunk smoothed bitmaps** (measured weights in `w3-bitmap-objects-report.md`: .375, .625 and .125/.75/.125), and the **black pixels** Flash paints where an unsmoothed edge falls exactly on a pixel centre (it reads past the bitmap).
5. **Cost.** A bitmap shrunk 2x or more has its mip levels built on the CPU and uploaded again on EVERY draw: about 0.5 ms for 512 x 512 on a real GPU (`mip-cost-probe/README.md`). Keep the levels until the `BitmapData` (or the static bitmap) changes, is disposed or is freed; bound the memory; every writer must invalidate (setPixel, draw, copyPixels, fillRect, applyFilter,
   lock/unlock, `noise`, paletteMap, scroll, threshold, setVector, loaded images). Prove it with a counter in a native test and a fixture that changes the bitmap between frames. The coordinator times it on a real GPU.
6. `from_shumway/acid/acid-image` (277 channels, budget 9; golden = FP32): cause not found in s31; s31 also filed it under 16-sample coverage. Diagnose only.

Turn items 1 to 3 into `regression/` fixtures. Gate: all bitmap, `attachBitmap` and `beginBitmapFill` rows, `loadmovie*` image rows, both canary qualities, `categories=full`. Files: the bitmap functions of `render_webgpu.c`, `attached_bitmap_render_cb` in `tag.c`, `avm2_bitmap.c`. Siblings edit the LOW scan and the turned-object quad in the same file.
