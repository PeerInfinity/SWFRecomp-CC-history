# w2-gradients: gradient ramps, focal gradients and gradient strokes against Flash Player 32

**NEW files:** this report and `w2-gradients.patch`. No new source file, fixture or SWF.
**Changed, not in the patch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF; take it from the branch).

**Grading: `categories=full`** (AVM2 runtime and the recompiler's ramps change), graphics and no-graphics. Recompiler changed: rebuild.

## Verdicts

| item | verdict | flips now | flips after golden swaps |
|---|---|---|---|
| 1. `gradient_focal_point` | **GO, done** | 1 pixel row | - |
| 1. `avm2/graphics_gradients` | ramp done; 56 channels left are stroke edges, not gradient | 0 | 0 |
| 1. `avm2/graphics_draw_triangles`, 3. `lines_in_open_fill` | **NO-GO here**: neither has a gradient. HIGH edge coverage on diagonals (register: "Flash-exact HIGH coverage AA") | 0 | 0 |
| 2. `radial`, `from_shumway/gradient` | **GO, done**: 0 channels over tolerance against Linux FP32 | 0 | 2 pixel rows |
| 2. `acid-gradient`, `acid-gradient-0` | **GO, done**: 3 and 2 channels over tolerance | 0 | 2, with `max_outliers` 3 and 2 |
| 3. `movieclip_begin_gradient_fill`, `movieclip_line_gradient_style` | **GO, done**: 33 901 to 37 and 15 127 to 21 channels over tolerance | 0 | 2, with `max_outliers` 40 and 25 |
| 3. `gradientTransform` | not a ramp problem: LOW placement of a 1-px stroke | 0 | 0 |
| 5. gnash `GradientFillTest` (register NO-GO) | **GO, done**: 127 to 278 of 278 lines on fp9, 276 on fp10 | 1 trace row (`__fp9`) | 1 trace row, if Windows FP32 confirms (below) |
| extra: gradients at quality HIGH | **GO, done**: 3 FP32 goldens now exact | 0 (they passed on tolerance) | - |

## Before and after, same box

Channels that differ at all / by more than 2 levels / largest difference. *Before* = clean `origin/master` f774a516. *After* was
measured on that base; five rows re-rendered after merging `e59feaf2` are byte-identical.

| row | against | before | after |
|---|---|---|---|
| `visual/drawing_api/gradient_focal_point` | golden = LNX | 66 616 / 46 486 / 241 | **179 / 82 / 12** (0 over tol 13) |
| `avm2/graphics_gradients` | golden = LNX | 1 083 / 56 / 255 | 752 / 56 / 255 |
| `avm2/graphics_draw_triangles` (HIGH) | golden = LNX = WIN | 994 / 978 / 97 | same |
| `visual/simple_shapes/gradients/radial` | LNX | 4 989 / 114 / 8 | **222 / 0 / 1** |
| `from_shumway/acid/acid-gradient` | LNX | 12 756 / 1 074 / 36 | **1 302 / 3 / 5** |
| `from_shumway/acid/acid-gradient-0` | LNX | 484 / 3 / 3 | **4 / 0 / 2** |
| `from_shumway/acid/acid-gradient-2` | golden = LNX | 456 / 0 / 1 | same |
| `from_shumway/gradient` | LNX | 689 / 26 / 7 | **36 / 0 / 1** |
| `avm1/movieclip_begin_gradient_fill` | LNX | 113 566 / 48 577 / 241 | **42 824 / 251 / 242** |
| `avm1/movieclip_line_gradient_style` | LNX | 45 887 / 19 909 / 241 | **17 846 / 126 / 242** |
| `visual/drawing_api/lines_in_open_fill` (HIGH) | golden = LNX = WIN | 385 / 385 / 24 | same |
| `from_shumway/gradientTransform` | golden = LNX = WIN | 1 461 / 724 / 31 | same |
| `visual/simple_shapes/gradients/focal_radial` | golden = LNX | 197 221 / 1 / 4 | **655 / 1 / 3** |
| `.../reflect`, `.../repeat`, `.../gradients` | golden = LNX | 3 564, 2 376, 378 (max 1) | 2 376, 2 376, 378 (max 1) |
| `regression/lowq_gradient_orient_probe` | golden = LNX | 1 698 / 300 / 255 | **292 / 33 / 255** |
| `visual/gradient_same_ratios` (HIGH) | golden = LNX | 104 704 / 60 160 / 255 | **0** |
| `visual/gradient_nonsequential_ratios` (HIGH) | golden = LNX | 127 488 / 35 072 / 209 | **0** |
| `avm2/graphics_gradients_nulls` | golden = LNX | 4 200 / 4 200 / 4 | **0** |
| `from_shumway/acid/acid-morph` (HIGH) | golden = LNX | 43 784 differ | **2 869 differ** |

What is left in the item 2 and 3 rows: ±1 on rotated pad radials (a little precision in the inverse matrix), ±1 where a translucent ramp is
blended by the GPU (Flash: `floor(c (a+1) / 256) + floor(d (256-a) / 256)`; most of the two AVM1 rows' small differences), and 16 and 10 pixels over
tolerance, nearly all in the focal `repeat` cell, where the ramp wraps many times per pixel next to the focal point.

**Held out.** The HIGH rows `gradient_radial_same_ratios`, `gradient_issue_9892`, `acid-morph` and `acid-clip` were used for nothing until the code
was finished. The first two have Ruffle goldens for which s27 counted real Flash's distance: 3 425 and 965 channels over tolerance. Ours were 3 746
and 2 317 and are now **3 425** and 959. `GradientFillTest`'s picture: Flash 37, ours 936 (s29 ledger), **37** now.

## What Flash does

Code: `SWFModernRuntime/include/gradient_ramp.h`, `SWFModernRuntime/src/rendering/render_webgpu.c:650` (`GRADIENT_INDEX_FNS`).

1. **One entry of a 256-entry ramp per pixel, never interpolated, read at the pixel's top-left corner, at HIGH as at LOW.** We had this at LOW only;
   HIGH sampled the centre with a bilinear filter (`hq_grad`, `render_webgpu.c:273`).
2. **Linear:** `floor(256 t)`. **Focal, and reflect / repeat radials:** `round(256 t)`, ties to even. The spread wraps the entry number.
3. **Pad radials on Linux:** the distance is `rcpps(rsqrtps(r^2))`, rounded, never below entry 8. Those are the 12-bit SSE approximations; the shader
   has their closed form (0 mismatches over 393 216 operands on an Intel Xeon). **Windows cuts the plain square root.** This is why the platforms
   differ on `radial`, `acid-gradient` and `gradient_focal_point`. The gnash trace shows it at HIGH: radial centres read `0x0808ff` on Linux, `0x0000ff` on Windows.
4. **linearRGB ramp:** endpoints cut to 8-bit linear, mix cut to 8 bits, back to sRGB with another cut; full scale gives 254. We converted in the
   shader, after dividing by alpha, which was wrong for translucent ramps.
5. **Ramp walk** (`gradient_ramp.h:143`): the cursor starts before the first record (ratios `[50, 50]`: entry 51 still has the first colour); a decreasing pair keeps its
   first colour for one entry.
6. **Focal ratio from a script** (`gradient_ramp.h:100`): `trunc(255 f) / 256`, at most 250/256; NaN gives -250/256. This was the cause of item 1. A focal ratio on a linear gradient is
   ignored (AVM2 turned it into a radial one).
7. **Exact ties of a linear ramp:** Flash steps along the scanline in fixed point, 18 bits below one entry, start rounded up and step rounded
   down. Readback has the whole rule; the shader reads ties low unless the step is a round binary number (`render_webgpu.c:595`).
8. **AVM2 stop alpha** is cut, not rounded (50% is 127).

**AVM1 `BitmapData.draw`** (`action.c:16309`, `bd1_gradient_flush`) replaces a per-triangle macro that sampled the centre with `round(255 t)`, drew
focal radials as plain ones and dropped the alpha of a translucent ramp on an opaque bitmap. It follows **Windows** (item 3), because the trace golden is a Windows recording.
A gradient-filled clip used as a mask in `draw` now writes the mask, where it used to paint the bitmap (read, not tested).

## Checks

- **Gradient gate:** 65 rows, LOW and HIGH (every row with a gradient except `avm2/away3d_advanced_shallow_water_demo`, not run). No comparison that
  passed before fails now; no trace row changes except `GradientFillTest__fp9`.
- **Canary:** 23 members without gradients, spread over the list: 28 of 28 pictures byte-identical. The rest of the 251 members was not run.
- **Regression suite:** 14 rows with gradients or AVM1 drawing / `draw`: 14 pass.
- **No-graphics:** `GradientFillTest__fp9`, `movieclip_begin_gradient_fill`, `graphics_gradients` pass. `GradientFillTest` prints the same in both modes.
- Dawn status OK. Corpus: `ruffle-tests` download of 2026-12-24, 3 045 tests, 121 flash fixes applied; the script did not record the upstream SHA.

Three canary members added at EOF. `lowq_gradient_orient_probe`: `max_outliers` 1000 to 60 (33 used), README residual updated.

## EXPECTED-FLIP LEDGER

| row | axis | expected |
|---|---|---|
| `from_gnash/misc-ming.all/GradientFillTest__fp9` | trace, both modes | fail to **pass** |
| `visual/drawing_api/gradient_focal_point` | pixel | fail to **pass** |
| `from_gnash/misc-ming.all/GradientFillTest` | trace | still fails, 2 lines left |
| `avm1/movieclip_begin_gradient_fill` | pixel | still fails; 1 760 to 35 128 against a golden that is not Flash |
| `avm1/movieclip_line_gradient_style` | pixel | still fails; 848 to 15 697, same reason |

No pass to fail is expected. Many passing pictures with gradients change, by few levels.

## Golden swaps (item 4)

"Linux against Windows" counts channels over the row's own tolerance. No row agrees completely, so each needs a decision; I recommend the Linux picture.

| row | Linux against Windows | ours against Linux | picture (under `SWFRecomp-CC-history:SWFRecompDocs/plans/`) |
|---|---|---|---|
| `from_shumway/gradient` (tol 3) | 24 | 0 | `session32-fanout-reports/pre-launch-oracles/win-vs-lnx/` |
| `avm1/movieclip_line_gradient_style` (tol 6) | 34 | 21 | `session28-fanout-reports/lowq-recapture/png/` |
| `avm1/movieclip_begin_gradient_fill` (tol 6) | 125 | 37 | same |
| `visual/simple_shapes/gradients/radial` (tol 1) | 210 | 0 | `session32-fanout-reports/wave-1-captures/wave-2-prep/filters-gradients/` |
| `from_shumway/acid/acid-gradient` (tol 1) | 777 | 3 | same |
| `from_shumway/acid/acid-gradient-0` (tol 1) | 18 459, at most 3 levels | 2 | `session32-fanout-reports/pre-launch-oracles/win-vs-lnx/` |

Both platforms are captured for all six. **`GradientFillTest` `output.fp10.txt`** line 225 has `0xfffe00` where `output.fp9.txt` has `0xfefe00`; line 230
repeats it. Everything else matches us. s28 noted that Windows FP32 differs from this golden in exactly 2 lines, but that trace is not stored.

`NO_GO_REGISTER.md`: the `GradientFillTest` row's reopen condition is met; retire it.

## Refuted

- "Radials round `256 t`": only with a reflect / repeat spread or a focal point.
- Flooring all coefficients of the inverse matrix once for the whole shape: the 135-degree cells and two gnash cells contradict it. The step runs per scanline.
- `GradientFillTest` "cannot be matched, ramp precision": it needed the corner, the focal point, the alpha and the tie rule.

## Not finished

- **`graphics_gradients`, 22 pixels:** edges of the thick curved strokes in rows 101 to 129. Completion: the LOW curved-stroke outline (w2-lowq-strokes).
- **`gradientTransform`:** our outer 1-px stroke (0..2000 x 0..480 twips) is missing from column 0 and row 0 and present at the right and bottom; Flash has all
  four sides. Completion: the LOW thin-stroke rule for a stroke centred on a pixel boundary at the stage edge.
- **First pixels of a span on a tie (shader):** pass the step and the span start to the fragment stage as flat values.
- **AVM2 `BitmapData.draw` on the CPU** (`avm2_cpu_raster.c`, `grad_sample_ramp`) still interpolates at the pixel centre. `bd1_gradient_flush` is the
  model. I found no corpus row that shows it.

## New unclaimed leads

- GPU blending of translucent fills is up to 1 level from Flash's integer rule. Probably general, not only gradients.
- Goldens recorded on an AMD machine would differ on pad radials (other SSE tables).

## LOCAL ORACLE REQUESTS

1. `from_gnash/misc-ming.all/GradientFillTest`, FP32 **Windows**, trace: is line 225 `0xfefe00`? If yes, a `flash_fixes` entry makes the canonical row pass.
2. A static radial with a stored focal value of 252/256 and 255/256: is the 250 cap for scripts only?
3. `beginGradientFill("radial", ..., undefined)` as the focal ratio in AVM1, and `beginGradientFill("linear", ..., 0.75)` in AVM2.
