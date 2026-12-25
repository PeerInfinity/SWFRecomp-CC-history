**An enlarged, turned, smoothed bitmap at HIGH is read slightly beside Flash's point (IMPLEMENTATION, pixels).**

Read `w3-fill-paints-report.md` ("New unclaimed leads" 1 to 4), the comments above `BITMAP_MIP_SNAP_FN` in `render_webgpu.c`, and playbook §31.
1. In `wave-3-captures/morph/avm1_morph_paints_high.png` the bitmap cells hold nearly all of the 13,224 channels that are more than 2 levels off. At ratio 0 a sample moved by 1/32 texel in u and 1/64 in v brings the mean error from 2.36 to 0.61; at ratio 1 no shift is better. Two candidates: the rule for a turned bitmap is not applied to enlarged smoothed ones, or the matrix of the morph is rounded differently. **Separate them first** with a movie that has no morph: one bitmap fill and one `Bitmap` object, enlarged 1.5, 2, 3.7 and 8 times, straight and turned by 10, 30, 45 and 200 degrees, smoothed and not, HIGH and LOW, AVM1 and AVM2.
   Flash filters with few bits: fit the number of fraction bits of the texel weights and of the step along the row as well as the place, in whole numbers.
2. A morph's stroke painted with a bitmap reads its bitmap number from the field of the stroke's width (`d[6]`): fix it.
3. Bitmaps of imported movies (ImportAssets) may register before the root's and shift their numbers: reproduce it or refute it, fix it if it is real.
4. AVM2 does not decode `DefineBitsLossless2` format 4 (15-bit has no alpha, so find out first what Flash does with it).
**There is no capture of item 1 without a morph yet.** Push the SWFs with an interim report within the first hour and name them in the first lines; the coordinator runs them in Flash and puts the pictures in `wave-4-captures/enlarged_bitmap/` of the history repo. `git -C /root/history pull` from time to time; do items 2 to 4 meanwhile.
Rows with bitmaps whose golden is Flash's must not move away: `regression/avm*_turned_bitmap_*`, `avm2_bitmap_objects_*`, `lowq_*bitmap*`, `from_shumway/acid/acid-bitmap*`, `from_shumway/bitmapbuttons`, `visual/bitmap*`.
Siblings: `w3-fill-paints` (running: `DefineBitsJPEG3`, bitmap tables), `w4-scene-subpixels` (`hqs_*`). Do not edit either.
