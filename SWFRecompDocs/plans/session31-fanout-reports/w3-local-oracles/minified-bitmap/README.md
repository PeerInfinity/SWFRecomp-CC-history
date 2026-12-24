# How Flash Player 32 draws a minified bitmap fill (Linux, 2026-12-23)

**The golden of `from_shumway/acid/acid-bitmap-fill` is a LOW recording graded at HIGH.** FP32 LOW differs from it in 3 channels; FP32 HIGH in 298,085 (Windows HIGH the
same within 4 channels). So the sampler that `w3-high-residues` fitted to it is Flash's LOW sampler. That patch was NOT landed.

| | LOW, every fill type | HIGH, unsmoothed (0x42, 0x43, `smooth=false`) | HIGH, smoothed (0x40, 0x41, `smooth=true`) |
|---|---|---|---|
| mip level | floor(log2(texels per device px)) | same | same |
| within the level | nearest texel | nearest texel | **bilinear** (wraps at the tile seam, result cut to 8 bits) |
| paint origin | rounded to a whole px | not fitted for a fractional placement (the fill-matrix cell fits the unsnapped origin) | the 1/4-px translation snap |

- Mip texel = floor(sum of 2 x 2 / 4) per channel, level by level. Levels do not stop at 3: 256 x 256 at 1/20 uses level 4.
- The level is capped by how often BOTH sizes halve evenly: 33 x 33 stays at level 0 at every scale, 50 x 30 stops at level 1.
- It makes no difference whether the bitmap is a library one or a `BitmapData`, whether the scale is in the fill matrix or in the placement, or whether the file is AVM1 or AVM2.
- Nested clips: the origin is the snapped sum of both translations (0.3 + 0.3 gives 0.5 at HIGH, 0.2 + 0.2 gives 0 at LOW).
- Fit quality (`fit_runtime.py`, `fit_timeline.py`): LOW is exact in every cell. HIGH smoothed is within 1 to 2 levels, with a few % of pixels more than 1 level off.
- `draw()` equals the screen capture. Not covered: non-uniform scale (which axis picks the level) and rotation at HIGH; use `acid-bitmap-fill.high.lnx.png`.

Files: `Test.as` / `test.swf` (runtime fills), `timeline_probe.py` (builds `tl_*/test.swf`), `*.lnx.png` = HIGH, `*.low.lnx.png` = LOW, `acid-bitmap-fill.{high,low}.lnx.png`.

## Enlarged fills and `Bitmap` objects (`magnify_and_objects/`, FP32 Linux, high and low, 2026-12-23)

`fit.py` tries nearest / bilinear, levels 0 to 3 and three origins on each cell. Flash uses ONE sampler for all of them:

- **LOW, any scale, fill or `Bitmap`, smoothing on or off:** nearest texel of the level, whole-px origin. That includes enlarged smoothed fills (x1.25, x1.5, x3, x8): 0 channels off.
- **HIGH, smoothing on:** bilinear inside the level, 1/4-px origin, enlarged or not: 0 channels off (`Bitmap` at 1, .75, .5, .4, .2, 1.1; fills at 1.25, 1.5, 3, 8).
- **HIGH, smoothing off:** nearest texel of the level: 0 off, except the exact-tie cells at .75 and at .4 on a fraction, where `fit.py` lacks the 16.16 step rule.

Not covered: video, rotated `Bitmap` objects, AVM1 `attachBitmap`.
