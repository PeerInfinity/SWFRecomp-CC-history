# w1-translucent: translucent paint in Flash's integer arithmetic

Status: final. Patch: `w1-translucent.patch`, against `origin/master` `2596f662` (merged; every number below is from that merge).

## Verdicts

1. **The rule is found: `out = stored + ((below * (256 - a)) >> 8)`.** `stored` is `(c * (a + 1)) >> 8` for an entry of a ramp and
   `round(c * a / 255)` for solid paint and for bitmaps. The paint below is always cut.
2. **One corpus row flips: `visual/filters/color_matrix`** (16,626 channels off -> 0). No row goes from pass to fail in 117 rows run.
3. **The gradient rows do not flip, and the brief's premise for them is wrong.** The blend was most of what was *off*, not of what is *over the tolerance*.
   `avm1/movieclip_begin_gradient_fill` goes from 42,824 channels off to 4,594, but over the tolerance from 37 to **43**;
   `avm1/movieclip_line_gradient_style` from 17,846 to 1,657, and from 21 to **25**. What is left over the tolerance reads the neighbouring entry of the ramp.
4. **At alpha 202 over 238 Flash adds 50**, not 49.
5. **One cousin is no longer exact.** `avm1/bitmapdata_applyfilter_colormatrix` goes from 0 to 45,000 channels off by 1. It still passes (tolerance 1).
   Its golden is not exactly Flash's: the s27 capture differs from it by 1 at all 22,500 pixels, the same pixels that move here. The table does not say in which
   channels, and the picture was not kept, so that the new values are Flash's is likely, not proved (Item 4, and the first oracle request).
6. **LOW only.** At HIGH nothing changes. `from_shumway/bitmapbuttons` was tried and left out (Item 5).
7. **Graded builds only** (`EXACT_BLEND` in `stroke_snap.h`). It costs one copy of the target per translucent object.

## New files

- `SWFModernRuntime/include/flash_color_matrix.h`
- `ruffle-tests/tests/swfs/regression/avm2_draw_translucent_gradient/` (`Test.as`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png`)
- `SWFRecompDocs/plans/session33-fanout-reports/w1-translucent/translucent_bench.py` (generator of the speed movie; not in the patch)

Also changed outside the patch, on the branch: `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end).

## Headline rows, before and after

Same box, `--mode=graphics`. "off" = channels that differ from the golden at all; "over" = channels over the row's tolerance. No run logged a GPU error.
The *before* pictures of `movieclip_begin_gradient_fill`, `color_matrix` and `bitmapbuttons` were byte-identical to CI's (`ruffle-image-results`
`99eecd9d`); that was checked at `2ebe3ad2`, before the merge.

| Test | off | over | Verdict |
|---|---|---|---|
| `visual/filters/color_matrix` | 16,626 -> 0 | 16,626 -> 0 | fail -> **pass** |
| `regression/avm2_draw_translucent_gradient` (new) | 24,277 -> 59 | budget 59 | fail -> **pass**, trace and picture |
| `avm1/movieclip_begin_gradient_fill` | 42,824 -> 4,594 | 37 -> 43 | fail |
| `avm1/movieclip_line_gradient_style` | 17,846 -> 1,657 | 21 -> 25 | fail |
| `from_shumway/acid/acid-gradient` | 1,302 -> 1,302 | 3 -> 3 | fail |
| `from_shumway/acid/acid-gradient-0` | 4 -> 4 | 2 -> 2 | fail |
| `from_shumway/bitmapbuttons` | 21,993 -> 21,993 | 39 -> 39 | fail |
| `visual/video/colorconversion/h263` | 3 -> 3 | 3 -> 3 | fail |
| `visual/filters/color_matrix_transparent` | 384 -> 0 | 0 -> 0 | pass |
| `avm1/bitmapdata_applyfilter_colormatrix` | 0 -> **45,000** (by 1; golden not exactly Flash's) | 0 -> 0 | pass |
| `avm2/bitmapdata_applyfilter_colormatrix` | 48,117 -> 168,638 (golden not Flash's) | 0 -> 0 | pass |
| `regression/avm1_runtime_filters_cm_bitmap` | 0 -> 0 | 0 -> 0 | pass |
| `regression/avm1_dynclip_color_transform` | 0 -> 0 | 0 -> 0 | pass |

## Every other picture that moves

The goldens of the blend-mode rows and of `applyfilter_blur` are Flash Player 32 captures from `flash_fixes`; the upstream golden of `graphics_gradients` equals Flash (s27 provenance).

| Test | off | better / worse |
|---|---|---|
| `visual/blend_modes/add` | 4,713 -> 26 | 4,687 / 0 |
| `visual/blend_modes/alpha_no_layer` | 17,506 -> 115 | 17,394 / 3 |
| `visual/blend_modes/darken` | 7,999 -> 5,621 | 4,524 / 0 |
| `visual/blend_modes/difference` | 10,528 -> 3,528 | 8,322 / 0 |
| `visual/blend_modes/layer_alpha` | 14,949 -> 3,616 | 11,649 / 105 |
| `visual/blend_modes/layer_erase` | 14,281 -> 3,667 | 11,082 / 219 |
| `visual/blend_modes/multiply` | 13,115 -> 9,408 | 5,146 / 0 |
| `visual/blend_modes/screen` | 12,422 -> 9,715 | 3,056 / 0 |
| `avm2/graphics_gradients` | 696 -> 40 | 656 / 0 |
| `avm2/bitmapdata_applyfilter_blur` (fails; over 26,430 -> 26,365) | 160,810 -> 55,371 | 110,722 / 3,149 |
| `regression/avm2_layer_group_alpha` (same movie as `layer_alpha`) | 14,949 -> 3,616 | 11,649 / 105 |

I ran a chosen list of 117 rows, not the corpus. A LOW row with translucent paint that is not in it can move by one level.

## The five items

**Item 1, `BitmapData.draw` of translucent gradients: done.** The ramp rule gives 360 of 360 values of `draw_grad`. The new fixture's trace is exact.
Its picture keeps 59 channels off, at most 3, in the radial and focal cells: positions in the ramp. The fixture's budget is that number, so it is ours and not a claim about Flash.

**Item 2, a translucent `Bitmap` at LOW: decided.** The rule fits 125,316 of 125,316 channels in the Linux capture and in the Windows one. Against the captures,
`avm2/bitmapdata_applyfilter_colormatrix` goes from 196,032 to 25,204 channels off (Linux) and from 194,077 to 22,898 (Windows). The rest is text and the identity cell.
Its golden is not Flash's (178,775 channels off Linux, 176,698 off Windows): a **`flash_fixes` candidate**, capture `session32-fanout-reports/wave-1-captures/after-wave-3/colormatrix.lnx.png`.

**Item 3, ramps on the stage: the blend is right now, no row flips.** The count over the tolerance rises because the old error of one or two levels happened to
hide some pixels on a seam of a `reflect` or `repeat` ramp, where one entry is a large step.

**Item 4, the colour matrix: solved for the capture.** Coefficients are held in 1/2048; products and offset are cut to 1/8; the sum is rounded; the result is multiplied by alpha afterwards and cut.
A pixel handled alone is computed in float and rounded. This form was *fitted* to 101,850 pixels of the capture. It is not proved: another fixed-point layout could give the same values there.
The recompiler folds a placed matrix into the colour transform, so `cm_unfold` (`tag.c`) turns it back into a filter pass in graded builds.
For `avm1/bitmapdata_applyfilter_colormatrix` the kernel gives (217, 255, 192) where the golden has (218, 255, 193). That is one level at each of the
22,500 pixels. `session27-fanout-reports/golden-provenance.md` (line 417, and `merged.json`) has Flash one level off the golden at each of the 22,500 pixels too, so the old
"exact" picture was not Flash's. If a new capture shows other values than 217, 255 and 192, the AVM1 path needs a rule of its own.

**Item 5: neither row flips.** `h263` does not move. `bitmapbuttons` runs at HIGH, where its shadow is a scanned bitmap fill. A prototype with the same cut there gave 21,993 -> 6,898
channels off (15,550 better, 930 worse), but 39 -> 45 over the tolerance; the 14 bad pixels of the shadow are something else. The same prototype moved `from_shumway/3_joystick`
(Flash golden) the wrong way: 167 better, 360 worse. I left it out.

## The held-out set

Named beforehand: translucent solid fills, `alpha` on clips, layers, `colorTransform` alpha, at LOW and at HIGH.

- **LOW, solid fills:** confirmed. `visual/blend_modes/alpha_no_layer` 17,506 -> 115.
- **LOW, layers:** the paint inside follows the rule. The composite of the layer itself does not use it yet; that is most of what `layer_alpha` and `layer_erase` have left.
- **LOW, `alpha` and `colorTransform` on clips:** no row I ran separates them. `avm2/displayobject_alpha` and `avm1/color_transform` have traces only. **Not confirmed on its own.**
- **HIGH:** mixed, see Item 5. **Not confirmed.**

## How it works, and what it does not cover

`over_draw` (`render_webgpu.c`) runs at the end of `render_webgpu_draw_shape`. For a translucent paint it closes the pass, copies the part of the target the draw covers, and reopens the pass with
a shader that reads the copy (`over_wgsl`). One copy serves the whole draw unless a paint overlaps what was painted since. Opaque draws take the old path. After 512 copies in a frame the rest
of the frame uses the old blend. `SWF_EXACT_BLEND=0` in the environment turns it off, for A/B runs.

Not covered: HIGH, turned layers, open nested filters, children in `ALPHA` layers, and the composite passes of filter and blend layers.

`w1-gpu-uploads` edits the same open/close of the pass: look there first if the two patches conflict.

## Speed

`w1-translucent/translucent_bench.py OUT N 30`: N squares of 60 px at alpha 0.5, a static scene, 550 x 400, LOW, 31 rendered frames. Graded build, software renderer, best of 4.

| N | copies | wall, off -> on | CPU, off -> on |
|---|---|---|---|
| 1 | 31 | 1,019 -> 1,019 ms | 1,011 -> 1,051 ms |
| 25 | 775 | 1,069 -> 1,270 ms | 1,124 -> 1,677 ms |
| 100 | 3,100 | 1,069 -> 2,172 ms | 1,255 -> 3,845 ms |
| 400 | 12,400 | 1,172 -> 5,081 ms | 1,693 -> 11,286 ms |

One copy per translucent object per frame, about 0.3 ms each here. **A real-time build would pay a pass break and a copy per translucent object.** How long that takes on a real GPU is
**not measured**; I also did not count instructions with callgrind. Among the 12 corpus rows I counted, the most was 24 copies in a run (counted before the last changes).

## Regression suite, canary, other builds

- **Regression:** 52 rows run. 51 pass on both legs; the new fixture goes from fail to pass.
- **Canary: not run as a whole.** 68 of its 286 rows are among the 117. CI grades the rest. One row added: `visual/blend_modes/alpha_no_layer`.
- **No graphics:** the new fixture, both `bitmapdata_applyfilter_colormatrix`, `avm2/color_matrix_filter` and `regression/avm1_flash_misc_capture` pass.
- **Real-time:** `render_webgpu.c` passes a syntax check with `EXACT_BLEND` 0 and 1. **No browser build was made** (no `emcc` here). There `tag.c` keeps the fold, but the new
  colour-matrix shader and the new CPU arithmetic are in every build, so a browser run of a colour matrix is worth a look.

## Expected-flip ledger

| Axis | Test | Expected |
|---|---|---|
| pixel | `visual/filters/color_matrix` | fail -> pass |
| pixel | `regression/avm2_draw_translucent_gradient` | new, pass (59 outliers, max 3) |
| trace | `regression/avm2_draw_translucent_gradient` | new, pass |
| pixel, still failing | `avm1/movieclip_begin_gradient_fill` | 37 -> 43 over |
| pixel, still failing | `avm1/movieclip_line_gradient_style` | 21 -> 25 over |
| pixel, still failing | `avm2/bitmapdata_applyfilter_blur` | 26,430 -> 26,365 over |
| trace | corpus | no flip expected |

**Grading:** `categories=full`, both modes (`action.c`, `avm2_bitmap.c` and `avm2_cpu_raster.c` are shared with no-graphics). No recompiler change. Upstream Ruffle here: `8ac301c9348f11229d988b301eec4727d758e2fe`.

## Not finished, and how to finish it

- **HIGH:** give each paint one copy for its whole box, then draw its whole pixels with the cut and its partly covered pixels with the old blend. Needs a capture of translucent fills at HIGH first.
- **Layer composites at LOW:** use `flash_over` in the composite pass, which already reads a copy of the target.
- **The gradient rows:** position in the ramp. `bd1_gradient_flush` walks a span in fixed point; the stage shader computes each pixel in float.

## New unclaimed leads

- `avm2/displayobject_blendmode`: 4,800 pixels, one box, are (215, 213, 86) in the golden and 212 in ours. The blend-mode shader rounds, probably.
- `darken`, `multiply` and `screen` keep 5,621 to 9,715 channels off by 1 or 2 after this patch: probably the same shader.
- The opaque case in `bd1_opaque_over` (`action.c`) still rounds twice. I did not test it against Flash.

## LOCAL ORACLE REQUESTS

- FLASH: `avm1/bitmapdata_applyfilter_colormatrix`, image, last frame, direct. Is every pixel (217, 255, 192)? The golden has (218, 255, 193). **This decides verdict 5**, and whether the row needs a `flash_fixes` entry.
- FLASH: `regression/avm2_draw_translucent_gradient` at HIGH, image, frame 1, direct. Compare the translucent cells with LOW on the stage.
- FLASH: `from_shumway/bitmapbuttons`, image, last frame, direct. Is the golden still Flash's in the shadow, columns 180-185, rows 129-136?
