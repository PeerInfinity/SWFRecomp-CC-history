# THIRD DELIVERY. w2-gradient-spread: the step of radial and focal ramps, and the translation of a `draw` at LOW

**FINAL.** Slot `w2-gradient-spread`, session 33, wave 2. This section is the third delivery, `w2-gradient-spread-3.patch`, on master at `c373b97f` (your landing of the second one, `5a43aa96`, is in it). The two earlier reports follow unchanged below.

**NEW files**
- `ruffle-tests/tests/swfs/regression/avm2_gradient_focal_steps/`: `Test.as`, `test.swf`, `test.toml`, `output.txt` (your Linux capture, unedited)
- in the report directory: `w2-gradient-spread-3.patch`

**Changed, not in the patch; take them from the branch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (last gradient entry), `ruffle-tests/tests/swfs/regression/README.md` (one row changed, one new), `SWFRecompDocs/plans/graphics-fanout-playbook.md` (one row, §31).

**Grading: `categories=full`**, graphics and no-graphics (AVM2 runtime). The recompiler does not change.

## Verdicts

| asked | verdict |
|---|---|
| Focal step with reflect and repeat | **GO, solved.** All 12 focal cells are exact, 11 at HIGH and one at LOW. `avm2_gradient_radial_spread` is **green** in both modes (30 wrong pixels before). |
| `focal_06` of the LOW probe | **The rule is exact on it; our picture is not.** 2 pixels stay one entry off, because the renderer does not walk the ramp (see "Left open"). |
| Negative translation at LOW | **GO, and the rule was wrong.** The matrix of the `draw` is cut toward zero to a whole px (0.9 and -0.9 are 0, -3.35 is -3), not rounded. All 14 LOW cells are exact. |
| Snap at HIGH on the 14 new translations | **Confirmed.** Cut toward zero to 1/4 px on both signs. The 11 linear cells were already exact before this patch. |
| `avm2_gradient_focal_steps` as a fixture | Added. **It fails on 1 of 81,920 pixels** (line `high 12 1`, x = 398: Flash 99, ours 100). |

**Your call:** the new row is red for that one pixel. I did not edit the golden. If a red row is unwelcome, leave the fixture and its canary line out; nothing else depends on them.

## The rule (`gradient_ramp.h` `gradient_radial_init`, `gradient_radial_seek`)

With r = 1 / (1 - f^2), q = u - f and the rim at 1, the entry is 256 (f q r + sqrt(D)), D = q^2 r^2 + v^2 r. A plain radial is the case f = 0.

1. The inverse matrix and its translation are single precision.
2. The start values and steps are computed from it in double, and rounded to single once (r^2 before that).
3. Along the row, D is stepped by its two differences and f q r by one, in single precision.
4. After 256 px everything starts afresh, as in a linear ramp.

The sums drift, by up to 0.38 of an entry after 256 px. That is the growing gap of the second report. Plain radials drift too; 96 px rows were too short to show it.

**How sure**
- The structure is not in doubt. The exact formula misses 477 of the 24,576 pixels of the 12 focal cells. Stepping the sums *before* the division by 1 - f^2 misses about 520. Stepping them after it missed 14 at the first try, before any choice of precision.
- The precision of step 2 was chosen on `focal_steps`, among several hundred forms. It was then checked on what the choice did not use: the 24 radial and focal cells of `radial_spread`, and the 6 radial and focal cells of the LOW probe. All have 0 wrong pixels. The radial of `avm2_timeline_gradients` has 1.
- Some neighbouring forms tie with it, so the last bit is not proven.
- The pixel that is left has the value 5219.5 exactly. Some 1,500 variants of the arithmetic, other ways to round a tie among them, either keep it or break other pixels. This is not two open rules, so I did not stop there.

## Other changes

- **`BitmapData.draw` follows `stage.quality` as it is at the call** (AVM2). It used the quality the movie was built with; the capture switches to LOW half way.
- **AVM1's `draw` at LOW** gets the same cut of its matrix. No capture shows it for AVM1; I assumed the same painter.

## Before and after, same box

*Before* = clean `origin/master` at `c373b97f`. Pictures: channels that differ from the golden / summed distance / largest distance.

| row | before | after | status |
|---|---|---|---|
| `regression/avm2_gradient_radial_spread` (trace) | 30 px wrong | 0 | **fail -> pass** |
| `regression/avm2_gradient_focal_steps` (new, trace) | 25,043 px wrong (24,550 of them at LOW) | 1 px wrong | **fail -> fail** |
| `visual/filters/displacement_map` | 272 / 3,500 / 101 | 145 / 3,214 / 101 | pass |
| `regression/avm2_draw_translucent_gradient` | 44 / 76 / 3 | 14 / 22 / 2 | pass |
| `regression/lowq_gradient_orient_probe` | 4 / 4 / 1 | 4 / 4 / 1 | pass |

- Canary, 80 rows, 66 pictures: these two pictures moved, both closer to Flash; 64 are identical. One status changed, the first row of the table.
- 14 gradient rows in no-graphics, 17 `draw` rows and 4 rows that depend on the stage's quality in graphics: all pass.

## Expected-flip ledger

| axis | rows |
|---|---|
| trace, fail -> pass | `regression/avm2_gradient_radial_spread`, both modes |
| trace, new row | `regression/avm2_gradient_focal_steps`: **fails**, both modes, on one line |
| picture, status | none |
| picture, closer, no flip | `visual/filters/displacement_map`, `regression/avm2_draw_translucent_gradient` |

A row outside this table that moves is not expected.

## Left open, and how to finish it

| open | completion |
|---|---|
| The renderer (stage, and pictures of the LOW probe) uses the exact formula, without the drift. 2 pixels of the probe | It needs up to 255 additions per pixel, and start values in double, which WGSL lacks. Single-precision start values leave the same 2 pixels wrong. A CPU-filled texture of start values per row would do it; I do not think 2 pixels are worth it. |
| Does a `draw` at LOW also cut the place of the shape's EDGES? | Your capture shows the gradient only. Ours rounds edges to the nearest px, as before. Capture: a solid rect drawn at LOW through `Matrix(1, 0, 0, 1, t, 0)`, t = -0.9 to 0.9, reading the left edge. |
| AVM1's radial `draw` | Its goldens are Windows recordings, which cut the entry. The walk is not applied there; a Windows capture of `focal_steps.swf` would say whether it should be. |
| The snap on the stage at HIGH | Unchanged from the second report. |

---

# SECOND DELIVERY. w2-gradient-spread: radial and focal ramps, and the order for a `draw` with its own matrix

**FINAL.** Slot `w2-gradient-spread`, session 33, wave 2. This section is the second delivery, `w2-gradient-spread-2.patch`, on top of the first one as landed (`86167da2`). The first report follows unchanged below.

**NEW files**
- `ruffle-tests/tests/swfs/regression/avm2_gradient_radial_spread/`: `Test.as`, `test.swf`, `test.toml`, `output.txt` (your Linux capture, unedited)
- in the report directory: `w2-gradient-spread-2.patch`, `w2-gradient-spread/focal_steps.{as,swf}`, `w2-gradient-spread/make_focal_steps.py` (the capture asked for below)

**Changed, not in the patch; take them from the branch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one new entry at EOF, two lines corrected), `ruffle-tests/tests/swfs/regression/README.md` (one new row, one name), `SWFRecompDocs/plans/graphics-fanout-playbook.md` (one row, §31), `regression/lowq_gradient_orient_probe/test.toml` (its comment only).

**Grading: `categories=full`**, graphics and no-graphics. The recompiler does not change.

## Verdicts

| item | verdict |
|---|---|
| 1. Radial scale in AVM2's `draw` | **GO, done.** Cells 0 to 4 and 7: 0 wrong pixels in all three spreads (121 to 768 before). |
| 1. AVM1's `draw` and the stage shader | They had the 255/256 already. Both lacked the rounding to 1/256 px; they have it now. |
| 2. Linear cells 11, 13, 14 | **GO, solved.** All 8 linear cells have 0 wrong pixels, and no row that was exact moved. |
| 3. The 47 pixels of `lowq_gradient_orient_probe` | **45 closed**; 2 are left, both in the cell `focal_06`. |
| Focal cells 5 and 6 | Pad is exact. **HOLD: 2 and 13 pixels are left with reflect, and the same with repeat.** So the **new row fails**, on 30 of 36,864 pixels. |

**Your call:** the new row is red until the focal step is found. I kept the capture whole and did not edit the golden. If a red row is unwelcome, leave the fixture out; nothing else depends on it.

## The rule (`gradient_ramp.h` `gradient_place`, one function for linear, radial and focal)

1. The gradient's translation in whole twips, times 255/256 with reflect and repeat.
2. The object's matrix.
3. Plus the object's translation, snapped for the paint: at HIGH **cut toward zero to 1/4 px** (0.35 is 0.25, 3.35 is 3.25, -0.65 is -0.5, -1.05 is -1); at LOW rounded to a whole px, x.5 down.
4. The sum to the nearest 1/256 px, ties to even. The first delivery did this before step 2.
5. Radial and focal: the inverse matrix in single precision, its translation as `(c ty - d tx) / det`, then `a x + c y + t` (`gradient_radial_at`).

Also: AVM2 rounds a script's focal ratio to the nearest 1/256 (0.5 is 128). AVM1 cuts it, as before.

**How sure**
- Step 3 at HIGH rests on cells 13, 14 and 15. Of five ways to snap, only the cut gives 0 in all three. Nearest and down miss 192 pixels in cell 13; no snap misses 24 to 42 in cells 13 and 14.
- Step 3 at LOW comes from `lowq_gradient_orient_probe`, a Flash `draw()` at LOW. The shader had it; our CPU `draw` did not. A negative translation at LOW is in no capture.
- Step 4 for radial ramps: without it cells 2 and 3 miss 13 and 21 pixels.
- Step 5 was chosen from 576 combinations of inverse, translation, order, grid and unit. It gives 0 on the radial cells of the capture and of the probe, and 1 pixel on the radial of `avm2_timeline_gradients`. Other forms tie with it, so its exact order is not proven.
- On the stage at HIGH the snap of step 3 is not known, and I did not change it.

## Before and after, same box

*Before* = clean `origin/master` at `86167da2`. *After* = this patch on it. Channels that differ from the golden / summed distance / largest distance.

| row | before | after | status |
|---|---|---|---|
| `regression/avm2_gradient_radial_spread` (new, trace) | 10,496 px wrong | 30 px wrong | **fail -> fail** |
| `regression/lowq_gradient_orient_probe` | 139 / 139 / 1 | 4 / 4 / 1 | pass |
| `regression/lowq_sample_point_probe` | 62 / 3,110 / 255 | 12 / 3,060 / 255 | pass (12 outliers of 12, as before) |
| `regression/avm2_timeline_gradients` | 30 / 30 / 1 | 26 / 26 / 1 | pass |
| `visual/simple_shapes/gradients/radial` | 222 / 222 / 1 | 174 / 174 / 1 | pass |
| `visual/filters/displacement_map` | 418 / 3,711 / 101 | 272 / 3,500 / 101 | pass (57 -> 56 outliers of 72) |
| `from_shumway/gradient` | 36 / 36 / 1 | 8 / 8 / 1 | pass |
| `avm1/movieclip_begin_gradient_fill` | 51 / 62 / 2 | 48 / 59 / 2 | pass |
| `avm1/movieclip_line_gradient_style` | 17 / 20 / 2 | 18 / 20 / 2 | pass |
| `visual/drawing_api/gradient_focal_point` | 179 / 623 / 12 | 179 / 622 / 12 | pass |
| `visual/drawing_api/fills_and_lines` | 113,921 / 968,114 / 255 | 113,921 / 968,109 / 255 | picture fails before and after |
| `from_gnash/misc-ming.all/GradientFillTest`, both variants | 37 outliers | 35 outliers | pass |
| `from_shumway/3_joystick` | 67,193 / 78,944 / 52 | 67,200 / 78,953 / 52 | pass; 9 further away in sum |
| `from_shumway/acid/acid-color-0` | 252,725 / 821,018 / 255 | 252,739 / 821,221 / 255 | picture fails before and after; 25,191 -> 25,217 outliers |

The last two are the only rows whose summed distance grew. I did not check who recorded their goldens.

## Checks

- **Canary:** 80 rows, 66 pictures (every row with a gradient that I found, and the 9 control rows): 52 identical, 14 moved, all in the table. No trace or picture changed status. `away3d_advanced_shallow_water_demo` was run separately with a longer limit: identical. For the pictures that did not move, the *before* leg is the first delivery on its own base (`acd6e697`); the 25 that differed from it were rendered again on `86167da2`, and that is the leg in the table.
- **Exact rows stay exact:** `gradients/gradients`, `reflect`, `repeat`, both turned rows, `blend_modes/add` and `subtract`, `avm2_timeline_stroke_gradient`, `avm2_graphics_runtime`.
- **No-graphics** (*after* leg only), 18 rows pass: `avm2_gradient_ties`, `avm2_gradient_spread_ties`, `avm2_gradient_wide_ties`, `avm1_turned_gradient_ties`, `avm2_turned_gradient_ties`, `avm2_graphics_runtime`, `avm2_misc_rules`, `avm2_draw_translucent_gradient`, `movieclip_begin_gradient_fill`, `movieclip_line_gradient_style`, `graphics_gradients`, `graphics_draw_graphics_data`, `GradientFillTest`, `DrawingApiTest`, `BitmapDataDraw`, `bitmap_data_draw_cliprect`, `bitmap_data_draw_return_value`, `bitmap_data_draw_string_target`. The new row has the same 30 wrong pixels there.
- **Regression suite:** only the rows named here; the rest is for CI.
- **Not built here:** the browser arms. They share the changed shader.

## EXPECTED-FLIP LEDGER

| axis | flips |
|---|---|
| trace, fail -> pass | none |
| trace, pass -> fail | none |
| trace, new row | `regression/avm2_gradient_radial_spread`: **fails**, in both modes |
| pixel, fail -> pass and pass -> fail | none |
| pixel, moves without a flip | the other rows of the table |

## Not finished

1. **Focal ramps with reflect and repeat** (cells 5 and 6, `focal_06`; probably part of `gradient_focal_point`). What is known: Flash's value falls behind the exact one along the row, by about 0.0003 entries per pixel in cell 6. So it seems to add a rounded step from pixel to pixel, which radial ramps do not do. Adding a single-precision step in entries fixes cell 5 but leaves 16 pixels in cell 6. In a finer or coarser unit both can be made exact, but 5 of 150 random units did that too, so this capture cannot tell which is right. *Completion:* request 1, then the same search on 10 focal cells.
2. **The snap on the stage at HIGH** (step 3). *Completion:* a picture of gradients in objects at fractional positions of both signs, taken at HIGH.
3. **`avm2_timeline_gradients`:** one pixel of the radial is still one entry off, a tie of the `rcpps` table.

## LOCAL ORACLE REQUEST

1. FLASH: `w2-gradient-spread/focal_steps.swf` (source `focal_steps.as`; built by `make_focal_steps.py <repo root>`), trace, 2 frames, direct, Linux at HIGH; the movie switches to LOW itself. 161 lines. Lines `focal`: 10 focal ramps far from their middle and 2 radial ones as control. Lines `high` and `low`: 14 `draw` translations of both signs at each quality. It runs in our runtime.

---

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
