**HIGH: the edges of masks (IMPLEMENTATION).**

A mask's edge is still a 4-sample stencil (`render_webgpu_begin_clip_mask`), while Flash's fills have 16 levels. It is the likely rest of `from_shumway/acid/acid-mask` (three pictures, 2,168 to 3,126 channels over 20, limit 20), `acid-clip-2`, `visual/cache_as_bitmap/masks` and of the mask cells of `regression/avm2_turned_*_high` (about 40 px a cell).
Read `session32-fanout-reports/w4-high-raster-report.md` (Lead 2) and the s31 / s32 notes on masks in playbook §30 and §31.

1. **Settle the rule offline first**, on Flash goldens: is the mask a coverage of 16 sub-pixels that scales the covered paint (`floor`?), or are the sub-pixels of mask and content combined one by one (a sub-pixel is painted where both cover it)? What happens where a mask edge and a fill edge share a pixel, with two nested masks, and with a mask of several fills or a translucent fill?
   Fit on `acid-mask` frame 1 and `masks` frames 1 to 3. Hold out, named before you look: `acid-mask` 5 and 10, `acid-clip`, `acid-clip-2`, `masks` 4 to 7, `mask_reapply`, `cab_mask_triangle`, and the captures the coordinator takes for this slot (`session33-fanout-reports/pre-launch-oracles/`, names starting with `high_masks`; pull the history repo when you get here).
2. **Implement it** for graded builds, under the same switch as the scan (`HIGH_SCAN`, `SWF_HIGH_SCAN=0` gives the old picture). For example a one-channel coverage target per mask, drawn with the scan's runs and sampled by the content's fragment shader; or sub-pixel masks of 16 bits. Every paint must honour it: fills, strokes, bitmaps, text, gradients, filters, cached surfaces, layers with a blend mode, `scrollRect`, turned objects. A mask that nobody can see the edge of must cost nothing.
3. AVM1 (`setMask`, `clip depth` layers) and AVM2 (`mask`, clip depth, `scrollRect`) share the renderer entry; check both. LOW must not move by a byte.
4. Rectangles on whole pixels: keep them on the cheap path.

Price every HIGH picture with a mask by name, with its distance to Flash before and after.
Siblings in `render_webgpu.c`: `w1-high-scan-cost` (`hqs_compose`, vertex format), `w1-high-loaded-fills` (`hqs_restage`), `w1-translucent` (blend shaders), `w1-gpu-uploads` (uploads). Use the scan's functions, do not change them.
