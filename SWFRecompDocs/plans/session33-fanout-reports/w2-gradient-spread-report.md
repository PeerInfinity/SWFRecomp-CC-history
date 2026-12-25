# w2-gradient-spread: the translation and the steps of a linear gradient, exactly

**FINAL.** Slot `w2-gradient-spread`, session 33, wave 2 (implementation).

**NEW files**
- `ruffle-tests/tests/swfs/regression/avm2_gradient_spread_ties/`: `Test.as`, `test.swf`, `test.toml`, `output.txt`
- `ruffle-tests/tests/swfs/regression/avm2_gradient_wide_ties/`: the same four files
- in the report directory: this report, `w2-gradient-spread.patch`, `w2-gradient-spread/radial_spread.{as,swf}` and `make_radial_spread.py` (the capture asked for below)

**Changed, not in the patch; take them from the branch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF), `ruffle-tests/tests/swfs/regression/README.md` (two rows), `SWFRecompDocs/plans/graphics-fanout-playbook.md` (one table row, §31), `regression/lowq_gradient_orient_probe/test.toml` (its comment only).

**Grading: `categories=full`**, graphics and no-graphics: the AVM2 runtime, AVM1's `draw` and the shader change. The recompiler does not.

## Verdicts

| item | verdict |
|---|---|
| 1. The rule | **GO, found.** 0 wrong pixels in both captures (it was 1,559), in the 42 older cells, in all 64 linear cells I could model of `lowq_gradient_orient_probe`, and in the turned reflect ramp of `gradients/gradients`. |
| 2. One function and its WGSL twin | **GO, done.** |
| 3. The 85 pixels of `lowq_gradient_orient_probe` | **Linear: closed, 38 to 0.** The other 47 are in **radial and focal** cells, so the old report's "gradients of a SWF tag, last bit" was the wrong name for them. HOLD, see "Not finished". |
| 3. The pixel of `gradients/gradients` | **Closed**, the picture is exact. |
| 4. Radial, reflect and repeat, in AVM2's `draw` | **HOLD on a capture.** `w2-gradient-spread/radial_spread.swf` decides it; built, and it runs in our runtime. |
| New: `visual/blend_modes/add`, `subtract` | exact now. They were 26 and 54 channels off. |

## The rule

Rule 5 of `w1-turned-gradients` was wrong in three ways, and rule 1 lacked two roundings. The spans were right: 256 px, counted from the span's own first pixel.

1. **The translation is cut to whole twips.** AVM1 did this already; AVM2 did not (`wide_ties` case 2: 274.875 px is 5,497 twips, not 5,497.5). This made the 164 to 168 pixels.
2. **With reflect and repeat it is multiplied by 255/256, then rounded to the NEAREST 1/256 px, ties to even.** We cut it. This made the wrong cells of `spread_ties`.
3. **Pad is rounded to 1/256 px too.** We did not round it. This made the 2 to 20 pixels in pad.
4. **Twips become px by a single-precision product with `0.05f`**, before the inversion. We divided by 20 exactly. This made the pixel of `gradients/gradients`.
5. **The inverse's two steps are then rounded to 16.16 numbers in gradient twips.** The translation is computed before that, from the unrounded inverse. This made the 32 pixels of the 0.8 entries per px ramp.

The old `1e-6` for `cos(270 degrees)` is gone; rule 5 explains it.

## How it was fitted

Offline model in Python, every operation in 32 bits. It reproduced the coordinator's error counts first (cells 12, 15, 25, 28, 29; case 2: 164 to 168).

- **Rules 1 to 3** were read off the interval of translations that each cell allows, then checked against 100 combinations of cut and rounding. Hold-out: the rules that fit the even cells have 0 errors on the odd ones. The odd cells alone fix every rounding but not the cut to whole twips, because only case 2 of `wide_ties` has a fraction of a twip; that rule rests on one case, and on AVM1 doing the same.
- **Unique optimum:** a grid of 1/128 or 1/512 px misses 458 or 175 pixels; a span of 255 or 257 px misses 5 or 11.
- **Ties to even** was confirmed on data outside the fit: in `gradients/gradients` the translation is exactly 70,558.5. Rounding up there misses 273 pixels.
- **Rule 5** was fitted on the probe and holds in the captures. 1/128 of the unit fits as well as 1/256; I took 16.16.
- **Rule 4** was fitted on one pixel, so it rests on little. But of five ways to scale, three give 0 everywhere (all products with a single-precision constant) and the two divisions miss that pixel. The two extra exact rows, `blend_modes/add` and `subtract`, were in no fit.
- **Refuted:** other orders for a tag's matrix (inverted in twips, by reciprocal, with fused products). Each breaks captured cells.

## Before and after, same box

*Before* = clean `origin/master` at `acd6e697`. *After* = this patch on it. Channels that differ from the golden / summed distance / largest distance.

| row | golden | before | after | status |
|---|---|---|---|---|
| `regression/avm2_gradient_spread_ties` (new, trace) | FP32 | mismatch | exact | fail -> pass |
| `regression/avm2_gradient_wide_ties` (new, trace) | FP32 | mismatch | exact | fail -> pass |
| `visual/simple_shapes/gradients/gradients` | FP32 | 3 / 3 / 1 | **0** | pass |
| `regression/lowq_gradient_orient_probe` | FP32 | 253 / 253 / 1 | 139 / 139 / 1 | pass |
| `visual/simple_shapes/gradients/reflect`, `repeat` | FP32 | 0 | 0 | pass |
| `regression/avm1_turned_gradient_ties`, `avm2_turned_gradient_ties` | FP32 | 0 | 0 | pass |
| `regression/avm2_gradient_ties` (trace) | FP32 | pass | pass | pass |
| `avm1/movieclip_begin_gradient_fill` | FP32 | 51 / 62 / 2 | 51 / 62 / 2 | pass, identical |
| `avm1/movieclip_line_gradient_style` | FP32 | 17 / 20 / 2 | 17 / 20 / 2 | pass, identical |
| `visual/blend_modes/add` | as mirrored | 26 / 52 / 2 | **0** | pass |
| `visual/blend_modes/subtract` | as mirrored | 54 / 108 / 2 | **0** | pass |
| `visual/blend_modes/darken` | as mirrored | 5,621 / 5,621 / 1 | 5,594 / 5,594 / 1 | pass |
| `visual/blend_modes/difference` | as mirrored | 3,528 / 3,581 / 2 | 3,529 / 3,529 / 1 | pass |
| `visual/blend_modes/hardlight` | as mirrored | 58,273 / 58,299 / 2 | 58,277 / 58,277 / 1 | pass |
| `visual/blend_modes/invert` | as mirrored | 9,129 / 9,129 / 1 | 9,076 / 9,076 / 1 | pass |
| `visual/blend_modes/lighten` | as mirrored | 3,577 / 3,603 / 2 | 3,528 / 3,528 / 1 | pass |
| `visual/blend_modes/multiply` | as mirrored | 9,408 / 9,408 / 1 | 9,404 / 9,404 / 1 | pass |
| `visual/blend_modes/overlay` | as mirrored | 75,086 / 75,086 / 1 | 75,067 / 75,067 / 1 | pass |
| `visual/blend_modes/screen` | as mirrored | 9,715 / 9,741 / 2 | 9,743 / 9,743 / 1 | pass |
| `from_shumway/3_joystick` | upstream | 66,587 / 77,700 / 53 | 66,567 / 77,680 / 53 | pass |
| `from_gnash/misc-ming.all/GradientFillTest`, both variants | upstream | 88,837 / 173,680 / 255 | 88,477 / 173,320 / 255 | trace pass; picture unchanged in status |
| `avm2/away3d_advanced_shallow_water_demo` | upstream | 1,179,534 off | 1,179,534 off; 50 channels moved, by at most 3 | trace pass; picture fails before and after |

I did not check who recorded the `blend_modes` goldens. No row's summed distance grew except `screen` (+2).

## Checks

- **Fidelity:** my *before* pictures of `from_shumway/acid/acid-gradient-0` and `from_shumway/MaskTest-2` are byte-identical to CI's, so this box grades as CI does.
- **Canary, rows with a gradient:** I scanned the corpus for DefineShape linear fills and gradient calls and rendered 71 rows, 57 pictures on both legs: 42 identical, 15 moved, all in the table. No row went from pass to fail, trace or picture. `away3d_advanced_shallow_water_demo` and `3_joystick` timed out in the *before* leg while the box was loaded; run again, both traces pass there too.
- **Canary, rows without a gradient:** 9 rows, 9 of 9 pictures identical. The rest of the standing list was not rendered.
- **Regression suite:** every row with a linear gradient, and 5 of the 9 rows above. The rest is for CI.
- **After merging master** (`b853ce24`): 21 rows rendered again, both new fixtures and all headline rows included. All pass, and the pictures are identical to those of the table.
- **No-graphics** (*after* leg only): the two new fixtures, `avm2_gradient_ties`, `avm1_turned_gradient_ties`, `avm2_turned_gradient_ties`, `avm2_graphics_runtime`, `avm2_misc_rules`, `GradientFillTest`, `movieclip_begin_gradient_fill`, `movieclip_line_gradient_style`, `graphics_gradients`, `graphics_draw_graphics_data`, `DrawingApiTest` pass.
- **Not run:** `avm2/all_classes/display*`, `actionscript.all/MovieClip-v5` to `-v7`, `avm1_version_gating_presence_*`, `movieclip_invalid_get_bounds_6`. They name gradient functions but read no pixels.
- **Not built here:** the browser arms (`BROWSER_WASM`). The changed shader is shared with them.

## EXPECTED-FLIP LEDGER

| axis | flips |
|---|---|
| trace, fail -> pass | none in the corpus; **2 new rows**: `regression/avm2_gradient_spread_ties`, `regression/avm2_gradient_wide_ties` |
| trace, pass -> fail | none |
| pixel, fail -> pass | none (the new rows have no picture) |
| pixel, pass -> fail | none |
| pixel, moves without a flip | the other rows of the table |

## Where it is

- `SWFModernRuntime/include/gradient_ramp.h`: `gradient_walk_init` (its a to d are now device twips), `gradient_linear_translate` (was `gradient_spread_translate`; now for pad too).
- `SWFModernRuntime/src/rendering/render_webgpu.c`: `GRAD_WALK_VS`, `GRAD_WALK_FN`.
- `SWFModernRuntime/src/actionmodern/action.c`: `bd1_gradient_flush`.
- `SWFModernRuntime/src/avm2/avm2_cpu_raster.c`: `cpu_walk_init`.
- `SWFModernRuntime/src/avm2/avm2_display.c`: `gfx_gradient_twips`, used by `gfx_build_gradient_style`. It applies to radial and focal ramps as well; no capture shows a radial one with a fraction of a twip.

## Not finished

1. **Radial in AVM2's `draw`** (item 4). *Completion:* request 1. If Flash scales the translation, add `(0.5 - itx) / 256` to `R.itx` and the same to `R.ity` in `avm2_cpu_raster_tris` when the spread is not pad. I tried that: 121 to 768 of 768 pixels change in each radial cell of the probe, so the answer cannot be missed.
2. **47 pixels of `lowq_gradient_orient_probe`**, one level off: `rad_c` 34, `rad_frac` 6, `rad_place_rot30` 3, `focal_06` 2, `refl_rad` 2. *Completion:* fit the radial distance offline on the cells of that golden, as done here for the linear ones. It needs no capture. The shader's `rcpps`/`rsqrtps` tables are the first suspect; I did not look further.
3. **Is the translation rounded before or after the object's own matrix?** We round before. I built the other order too: all 30 pictures I rendered with it are identical, so no golden decides. *Completion:* request 1, cells 11 and 13.
4. **A negative translation with a fraction of a twip:** we cut toward zero, as AVM1 does; down is possible. *Completion:* request 1, cells 8 and 9.
5. Points 3 and 4 of `w1-turned-gradients`' "Not finished" (slanted edges at HIGH, real-time builds) are unchanged.

## New unclaimed leads

- **Bitmap fills** may use the same `0.05f` product and the same 256 px restart. Not tested.

## LOCAL ORACLE REQUESTS

1. FLASH: `w2-gradient-spread/radial_spread.swf` (source `radial_spread.as`; built by `make_radial_spread.py <repo root>`), trace, 2 frames, direct, Linux at HIGH. 48 cells of 96 x 8 px, 385 lines; compare with our trace of the same movie. Reflect and repeat, cells 0 to 7: is a radial translation scaled? Cells 8 and 9: the cut of a negative translation. Cells 11 and 13: rounding before or after the object's matrix.
