# What the mip levels of a shrunk `Bitmap` cost (real GPU, 2026-12-24)

`19bf231ed` builds mips on every draw of an AVM2 `Bitmap` shrunk 2x or more. Windows Chromium, WebGPU on an Intel xe-3lpg, code `d1d5ee7ae`, three interleaved visits per page, 5 s each.
The movie moves 16 unsmoothed `Bitmap` objects (one 512 x 512 bitmap) every frame. `Mip4` is `Mip5` with scale 0.4.

| scale | mips | median frame time from `__swfPerf`, ms (three visits) |
|---|---|---|
| 0.6 | no | 16.4, 14.4, 13.7 |
| 0.5 | yes | 23.0, 24.4, 22.6 |
| 0.4 | yes | 23.1, 23.1, 22.5 |

So about 8 to 9 ms more for 16 draws: **roughly 0.5 ms per draw of a 512 x 512 bitmap, or 2 ms per million source pixels**, on top of about 0.9 ms per draw that the upload already costs.
The 0.6 page may be held back by the display's refresh, so the true difference can be larger. No game was timed: this is the worst case, built to show the cost.
A game that shrinks many large bitmaps by 2x or more every frame would notice; caching the levels until the `BitmapData` changes would remove most of it. The switch is `bitmap_mips_needed` in `render_webgpu_draw_bitmap_object`.
