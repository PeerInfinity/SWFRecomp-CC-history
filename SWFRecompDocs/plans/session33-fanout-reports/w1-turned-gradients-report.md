# w1-turned-gradients: one walk for every linear gradient, straight and turned

**FINAL.** Slot `w1-turned-gradients`, session 33, wave 1 (implementation).

**NEW files**
- `ruffle-tests/tests/swfs/regression/avm1_turned_gradient_ties/`: `Test.as`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png`
- `ruffle-tests/tests/swfs/regression/avm2_turned_gradient_ties/`: the same five files
- in the report directory: this report, `w1-turned-gradients.patch`, `w1-turned-gradients/spread_ties.as` and `wide_ties.as` (sources for the captures asked for below; never compiled here)

No new source file, so no build list changes.

**Changed, not in the patch; take them from the branch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF),
`ruffle-tests/tests/swfs/regression/README.md` (two new rows, one edited).

**Grading: `categories=full`**, graphics and no-graphics: the AVM2 runtime, AVM1's `draw` and the renderer change. The recompiler does not.

## Verdicts

| item | verdict |
|---|---|
| 1. AVM1 against AVM2 | **The same numbers** in all 42 cells, for `matrixType: "box"` and for matrix objects. HIGH and LOW are the same too (AVM2). |
| 1. Stage against `draw` | One rule, but 13 of 42 cells differ: the shape stands elsewhere, so the single-precision translation is another number. |
| 1. Windows against Linux | Equal but for cell 14 (a box turned by 53.13 degrees): 4 pixels in AVM2, 3 in AVM1. We follow Linux. |
| 2. The rule | **GO, found.** 0 wrong pixels of 96,768 (42 cells in `draw`, 42 on the stage, both VMs) and of the 1,612 box ties. `GradientFillTest` was held out and is right. |
| 3. One function | **GO, done.** `gradient_ramp.h` for both VMs, the same arithmetic in WGSL for the stage at LOW and HIGH. Both old rules are deleted (`bd1_gradient_flush`'s 18 bits, `grad_linear_t`'s 19 bits). |
| Spans over 256 px | **GO, new finding.** Flash starts a new span every 256 pixels. Without this, full-width ramps are one entry off in whole columns. |
| 4. Reflect and repeat | **GO for the stage** (2 goldens exact, 1 pixel left in a third). In `draw` it is the same code, but no capture proves it: requests 1 and 2. |
| Gradients of a SWF tag, last bit | **HOLD.** 85 pixels of `lowq_gradient_orient_probe` are one entry off (request 3). |

## The rule

The unit is 1/32768 of a ramp entry. `(a, b, c, d)` = one ramp entry along the gradient's x and y in device px; `(tx, ty)` = the gradient's middle in device px.

1. The inverse is single precision, every operation rounded: `det = a*d - b*c`, `ia = d/det`, `ic = -c/det`, `it = -(ia*tx + ic*ty)`. The input matrix is **not** 16.16; the cells at 45 degrees refute that.
2. A span starts at `round(ia*x0 + ic*y)`, half away from zero, plus `round(it)`, half to even, plus 128 entries. `x0` is the span's own first pixel, not x = 0 of the bitmap.
3. Every next pixel adds `floor(ia)`. After 256 pixels the next span starts, by rule 2.
4. The entry is `floor(position / 32768)`. Pad, reflect or repeat then wraps the entry.
5. Reflect and repeat first scale the translation of the gradient's own matrix by 255/256 and cut it to 1/256 px.

AVM1's `matrixType: "box"` takes cos and sin in double and cuts them to single precision before it multiplies (cell 14 on AVM1's stage).

## How it was fitted

- **Family:** precision of the inverse, reciprocal or division, rounding of start, translation and product, bits of the step.
- **Hold-out:** fitted on even cells and tested on odd ones, the reverse, and random halves. The rule is among the best fits of every half and has 0 errors on the other half and on the box ties. The rivals that also fit a half (the translation rounded up or down, the product rounded half down) then miss 1 or 2 held-out pixels, or 1 box tie. So those roundings rest on few pixels.
- **Cell 14** was left out of the fit, because Windows and Linux differ there. It passes on both stages.
- **256 pixels and 1/256 px** were fitted on the turned reflect field of `gradients/gradients` (110,742 pixels, 1 wrong). Other lengths miss more there: 128 misses 36, 250 misses 6, 255 misses 4, 260 misses 4. 257 also misses 1; I took the round number. `reflect`, `repeat` and `acid-gradient-1` were not in that fit and became exact.

## Before and after, same box

*Before* = clean `origin/master` at `93dea42f`. *After* = this patch on the same base; 14 headline rows were rendered again after merging the two later master commits, and gave the same numbers.
Channels that differ from the golden / summed distance / largest distance.

| row | golden | before | after | status |
|---|---|---|---|---|
| `regression/avm1_turned_gradient_ties` (new) | FP32 | 1,135 / 1,135 / 1 | **0** | trace and picture fail -> pass |
| `regression/avm2_turned_gradient_ties` (new) | FP32 | 616 / 616 / 1 | **0** | trace and picture fail -> pass |
| `avm1/movieclip_begin_gradient_fill` | FP32 | 42,824 / 50,162 / 242 | 40,501 / 40,509 / 2 | picture **fail -> pass** |
| `avm1/movieclip_line_gradient_style` | FP32 | 17,846 / 21,430 / 242 | 17,083 / 17,089 / 2 | picture **fail -> pass** |
| `visual/simple_shapes/gradients/reflect` | FP32 | 2,376 / 2,376 / 1 | **0** | pass |
| `visual/simple_shapes/gradients/repeat` | FP32 | 2,376 / 2,376 / 1 | **0** | pass |
| `visual/simple_shapes/gradients/gradients` | FP32 | 378 / 378 / 1 | 3 / 3 / 1 | pass |
| `from_shumway/acid/acid-gradient-1` | FP32 | 768 / 768 / 1 | **0** | pass |
| `regression/lowq_gradient_orient_probe` | FP32 | 292 / 8,674 / 255 | 253 / 253 / 1 | pass; `max_outliers` lowered 60 -> 0 |
| `avm2/graphics_gradients` | FP32 | 696 / 696 / 1 | 656 / 656 / 1 | pass |
| `regression/avm2_timeline_gradients` | FP32 | 1,502 / 15,286 / 63 | 1,422 / 15,206 / 63 | pass |
| `regression/avm2_timeline_stroke_gradient` | FP32 | 1,026 / 9,002 / 64 | 866 / 8,842 / 64 | pass |
| `avm2/blend_shader_luma_lighten` | upstream | 25,920 / 71,498 / 114 | 3,322 / 48,874 / 114 | pass |
| `from_gnash/misc-ming.all/GradientFillTest` (picture, both variants) | upstream | 88,789 / 173,938 / 255 | 88,837 / 173,680 / 255 | unchanged |
| `from_shumway/3_joystick` | upstream | 67,477 / 86,357 / 60 | 67,475 / 86,357 / 60 | pass |
| `visual/drawing_api/fills_and_lines` | not Flash's (policy doc) | 112,083 / 960,670 / 255 | 112,692 / 963,581 / 255 | fails before and after |
| `from_shumway/gradientTransform` | FP32 | 1,461 / 1,902 / 2 | 1,461 / 1,904 / 2 | pass; 2 channels moved by 1 |
| `regression/avm2_gradient_ties` (trace) | FP32 | pass | pass, 1,612 ties | - |
| `regression/avm2_graphics_runtime` | FP32 | pass | pass, picture identical | - |
| `GradientFillTest`, `GradientFillTest__fp9` (trace) | Windows recording | pass | pass | - |

These are all the rows I rendered whose picture moved. In the two `movieclip_*` rows a few pixels move away from Flash by one level (312 and 119, against 2,215 and 821 that move closer).

## Checks

- **Canary, rows with a linear gradient and a few neighbours:** 63 rows, 54 pictures: 37 identical, 17 differ (all in the table). No row went from pass to fail, trace or picture.
- **Canary, rows without a gradient:** a sample of 24 rows from the standing list, 31 pictures: 30 identical; `gradientTransform` moved as above. The other rows of the standing list were not rendered.
- **Regression suite:** the rows with a linear gradient and the draw, bitmap and LOW probes of the sample. The rest is for CI.
- **No-graphics:** 12 rows, all pass: both new fixtures, `avm2_gradient_ties`, `avm2_graphics_runtime`, `avm2_misc_rules`, `GradientFillTest` and `__fp9`, `movieclip_begin_gradient_fill`, `movieclip_line_gradient_style`, `graphics_gradients`, `graphics_draw_graphics_data`, `DrawingApiTest`. I ran only the *after* leg in this mode.
- `avm2/away3d_advanced_shallow_water_demo`: trace passes (graphics); its picture was not compared.
- **Not built here:** the browser arms (`BROWSER_WASM`). The changed shader is shared with them.

## EXPECTED-FLIP LEDGER

| axis | flips |
|---|---|
| trace, fail -> pass | none in the corpus; **2 new rows**: `regression/avm1_turned_gradient_ties`, `regression/avm2_turned_gradient_ties` |
| trace, pass -> fail | none |
| pixel, fail -> pass | `avm1/movieclip_begin_gradient_fill`, `avm1/movieclip_line_gradient_style`; the 2 new rows |
| pixel, pass -> fail | none |
| pixel, moves without a flip | the other rows of the table |

The upstream SHA is not named by the download script, so I cannot state it.

## Where it is

- `SWFModernRuntime/include/gradient_ramp.h`: `gradient_walk_init`, `gradient_walk_at`, `gradient_spread_translate`, `gradient_spread_entry`; `gradient_radial_entry` is the radial half of the old `gradient_ramp_entry`.
- `SWFModernRuntime/src/actionmodern/action.c`: `bd1_gradient_flush`; `drawingBuildGradientBoxMatrix` takes the angle as a double. The 16.16 copy of the matrix is gone (`drawingGradientMatrixFixed16` and two fields of `action.h`).
- `SWFModernRuntime/src/avm2/avm2_cpu_raster.c`: `cpu_walk_init`, `cpu_spans_begin`, `cpu_spans_add`, `cpu_linear_t`.
- `SWFModernRuntime/src/rendering/render_webgpu.c`: `GRAD_WALK_VS`, `GRAD_WALK_FN`, `grad_forward`.

**For the merge**
- `w1-translucent` conflicts in one place, the comment above `bd1_gradient_flush`. Keep our sentences about the walk and theirs about the blend. The code merges by itself.
- `w1-high-masks` conflicts in `regression/README.md` only.
- The shader relies on the first vertex of both triangles of a scan rect being its top-left corner. If `w1-high-scan-cost` changes that order, or cuts a rect in x, `avm2_turned_gradient_ties` will show it.
- `avm1_turned_gradient_ties` runs at LOW, but its picture was captured at HIGH. Flash's AVM2 pictures of the same cells are byte-identical at both, and this row is the only cover of turned ramps in our LOW shader.
- `SWFRecompDocs/plans/graphics-fanout-playbook.md` §31, row "Ties of a linear ramp", is out of date. Replace "19 bits below an entry" by: "15 bits below an entry, single-precision inverse, step cut, a new span every 256 px (`gradient_ramp.h` `gradient_walk_init`)".

## Not finished

1. **85 pixels of `lowq_gradient_orient_probe`, one entry off.** Three cells I modelled miss 38 of them. The clearest is a ramp of 0.8 entries per pixel, which needs an inverse one last bit smaller than ours. I tried 40 matrix-and-inverse orders, in twips and px, combined with the roundings: none repairs it without breaking captured cells. *Completion:* request 3.
2. **One pixel of `gradients/gradients`** (182, 264): the position falls exactly on an entry. Probably the same last bit.
3. **HIGH, slanted edges:** a rect of the HIGH scan starts where the mix of the 16 sub-pixels changes, so inside a slanted edge our walk starts up to a few px late. *Completion:* request 4, then pass the span's true start in the unused upper half of `style.y`.
4. **Real-time builds at HIGH** have no scan, so they keep the old estimate (`linear_t`). It decides ties only. *Completion:* a flat attribute with the span start; I would not pay for it.

## New unclaimed leads

- **Radial reflect and repeat in AVM2's `draw`:** the renderer and AVM1's `draw` scale the translation by 255/256, `avm2_cpu_raster.c` does not. Request 1 with `"radial"` would decide it.
- **Does the renderer's radial spread cut the translation to 1/256 px as well?** The linear one does. Not tested.
- **Bitmap fills** may also restart every 256 px. Their step is 16.16, so an error would show only in wide, scaled bitmaps.

## LOCAL ORACLE REQUESTS

All on Linux at HIGH, trace plus picture; Windows only for request 1.

1. `w1-turned-gradients/spread_ties.as`: the 42 cells with reflect and repeat, read from `draw`. Proves rule 5 for turned boxes, and that `draw` follows it.
2. `w1-turned-gradients/wide_ties.as`: 700 px spans, pad, reflect and repeat, three left edges. Tells 256 from 257, and proves the cut to 1/256 px, also for a negative translation (down, or toward zero?).
3. A SWF with DefineShape linear pad gradients, one 32 x 32 square each, `draw` at LOW: `a = d` in {1280, 2560, 5120, 6400, 10240, 12800, 20480, 25600}, turned by 0, 30, 45 and 135 degrees. Shows the last bit for matrices of a tag.
4. The shape of `avm2_turned_gradient_ties` cell 6 as a triangle (0,0), (48,0), (0,24) and as its mirror image, on the stage at HIGH. Shows where a span starts on a slanted edge.
