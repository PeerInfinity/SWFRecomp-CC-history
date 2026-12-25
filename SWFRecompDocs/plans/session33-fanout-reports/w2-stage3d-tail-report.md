# w2-stage3d-tail: what is left of Stage3D, and the blurred brush

Status: final. Baseline `origin/master` = `c373b97f` (merged; every number below is from the merged tree, both legs on the same box, `--recompile`).

## Verdicts

1. **Mip levels: GO, landed.** Every level is uploaded and sampled, with `mipnearest`, `miplinear` and the LOD bias. No capture exists; the rule is Adobe's AGAL reference.
2. **`dispose()`: GO, landed.** 1,000 textures, buffers and programs made and disposed: the live count stays at 0 textures, 1 buffer, 0 programs. `Context3D.dispose()` frees everything the context made.
3. **Clear without a draw: GO, landed, on documentation only.** No corpus row does it and there is no capture. Evidence below; it is easy to take out if you judge it too thin.
4. **Blurred gradient brush: GO, landed, exact.** All 12 draws (plain and five blurs, LOW and HIGH) match Flash Player 32 on all 1,156 pixels each. The cause was not the ramp's edge alone: `draw()` used another rasteriser than the stage, at the wrong quality. The shallow water demo improves but **still fails**.
5. **Memory getters: fixture added**, passes in both modes.

No corpus row changes status, on either axis. `avm2/stage3d_ignore_sampler_override` is still at 1,935 of 1,935, with an identical picture.
**One failing row moves away from its golden:** `avm2/stage3d_bitmap`, 177 to 1,320 channels over (limit 24). See item 1.

## New files

- `ruffle-tests/tests/swfs/regression/avm2_draw_blurred_brush/`: `Test.as`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png`
- `ruffle-tests/tests/swfs/regression/avm2_system_memory_getters/`: `Test.as`, `test.swf`, `test.toml`, `output.txt`
- `SWFRecompDocs/plans/session33-fanout-reports/w2-stage3d-tail/make_blurred_brush.py`, `make_stage3d_probes.py` (generators; the probe SWFs are ignored by git here, so run the script to get them)

The two SWFs and the PNG are real files on the branch, and the patch carries them too (`git diff --binary`).
Edited beside the source: `ruffle-tests/tests/swfs/regression/README.md` (two rows; not in the patch, take it from the branch) and `ruffle-tests/render_canary_tests.txt` (one entry at the end).

## How to grade

`categories=full` (AVM2 runtime), graphics, **plus a no-graphics leg**: `draw()` now follows the stage's quality at run time, and the plain rasteriser reads gradients at the pixel's corner in every build. The two touch no-graphics too.

## 1. Mip levels and the LOD bias

- Uploads of any level and cube face are kept, from BitmapData, ByteArray and ATF. A texture gets room for its levels only once one is uploaded.
- `mipnone` reads level 0 only, `mipnearest` the nearest level, `miplinear` blends two. The bias is the signed byte / 8 of the sampler word.
- If a level is missing, the unbroken run from level 0 is used. This is our choice: Adobe says every level is required (error 3700) and we do not throw it.
- `anisotropic` always blends between levels when mips are on. Also our choice.

**No capture for any of this.** Sources: Adobe's AGAL reference and the AGALMiniAssembler source inside the corpus tests. The probe `mips.swf` (one flat colour per level, every filter and several biases) gives what the reference says in each case.

`avm2/stage3d_bitmap` moves away from its golden. `w1-stage3d` found that golden to be Ruffle's, and Ruffle drops the uploaded levels. The row was failing before (text). That Flash's picture is the one with mips is an inference, not a measurement.

Not covered: cube maps from ATF keep level 0 and face 0, and the CPU backend of the no-graphics build reads level 0 only.

## 2. dispose()

`SWF_STAGE3D_LIVE=1` prints the live GPU objects at each present. Probes `dispose.swf` and `keep.swf`, 1,000 rounds of texture + vertex buffer + program:

| | live after 1,000 | process memory over the run |
|---|---|---|
| with `dispose()` | 0 textures, 1 buffer, 0 programs | 358 to 382 MB |
| without | 1,000 textures, 1,001 buffers, 1,000 programs | 430 to about 900 MB |
| with, one shared program | flat | 354 to 366 MB |

So the object count is flat, and the memory is nearly so: 24 MB in 1,000 rounds with a new program each time, 12 MB without. I did not find where the rest goes.
A 1,000-round run with a new program each time took 8.5 s against 2.5 s without `dispose()` (lavapipe; compare, do not quote): the driver builds each program again.
After `Context3D.dispose()` later calls do nothing. Adobe documents an exception; see the leads.

## 3. Clear without a draw

I instrumented all 44 Stage3D rows: none presents a clear without a draw, so no golden can confirm or contradict this. The evidence is:

- Adobe's Context3D reference: `present()` makes the results of all rendering operations since the last `present()` visible.
- A first-hand report on the OpenFL forum that Flash shows the clear colour after only `clear(); present();`.

The clear also lands when the render target is switched. Probe `clear.swf`: a green 64 x 64 square, exact; before, nothing.

## 4. The blurred brush

Pixels off, of 1,156, against `wave-2-captures/blur_brush/output.fp32-lnx.txt` (HIGH build):

| blur size, quality | none | 2, 3 | 4, 1 | 4, 3 | 5, 3 | 7.5, 2 |
|---|---|---|---|---|---|---|
| LOW before | 20 | 92 | 93 | 109 | 78 | 75 |
| LOW after | 0 | 0 | 0 | 0 | 0 | 0 |
| HIGH before | 21 | 49 | 36 | 44 | 41 | 34 |
| HIGH after | 0 | 0 | 0 | 0 | 0 | 0 |

The LOW build is exact in all 12 as well. The blur itself was right all along; its input was wrong, in three ways:

- **Quality.** `draw()` took the quality of the build. It now takes `stage.quality` at the time of the call. An explicit quality argument still wins.
- **Coverage.** HIGH used a 4-sample pattern. It now uses the stage's scan on a 4 x 4 grid (`cpu_high_flush`): 16 sub-pixels averaged, then cut.
- **Ramp.** New finding: in a partly covered pixel at HIGH, Flash cuts the distance of a padded radial ramp; the SSE approximation is for whole spans only (`grad_color`, argument `part`).

At LOW, `draw()` moves each level of the display list to whole pixels, as before; the choice is now made at run time.
I tried a quarter-pixel rounding at HIGH as well, by analogy with the stage, and **took it out**: it moved no other row and broke 16 lines of the new `regression/avm2_gradient_radial_spread`, whose capture shows that Flash cuts there. What Flash does to the outline at HIGH is open; see the oracle request. (The interim commit on this branch had this rounding.)

A blend shader paints its two inputs with the same rasteriser and now takes the stage's quality as well (`avm2_render_blend_shader`). Without that, `avm2/blend_shader_luma_lighten` got worse.

Against Flash's own recording of `avm2/bitmapdata_draw`, pixels off fall from 2,043 to 1,036. `acid-bitmapData-draw` is now exact. `acid-bitmap-draw_quality_high` keeps 13,437 channels, none more than 16 off and most of them 1. No cause found.

**Shallow water: not finished.** 3,866 to 3,082 channels over, limit 400. In an earlier measurement the `draw()` change alone gave 3,016, so mips cost a little here. The brush is exact, so what is left is in the 3D part or the text. Completion mechanism: split the picture by region and compare each with the golden; if the 3D part differs, first find out which player made the golden.

## Browser arm

No `__EMSCRIPTEN__` block was edited. What reaches the browser through shared code: mips and bias, `dispose()`, the clear, `draw()` at the run-time quality (without antialiasing when the movie sets LOW), and gradients read at the pixel's corner. The new HIGH scan does not: `HIGH_SCAN` is 0 there, so a HIGH `draw()` keeps the old 4 samples.
Checked with `SWF_BROWSER_ARMS_TU` for `avm2_stage3d.c`, `avm2_cpu_raster.c` and `avm2_bitmap.c` (builds, runs, passes). `render_webgpu.c` cannot be built that way here (no SDL); a syntax check with a stub header gives the same messages as master. **No real browser build was made.**

## What the siblings need to know

- `cpu_grad_init` and the radial translation (`w2-gradient-spread`) are used as they are. Their `grad_color` gained one argument, `part`.
- `render_webgpu.c`: the `draw()` scan is now `render_webgpu_draw_scan_path` / `_run` with a `high` flag, and its pen uses the new `stroke_scaled_px`. No pass or upload code was touched.

## Rows that move

"n of m at t": n channels differ by more than t, the limit is m.

| row | before | after |
|---|---|---|
| `avm2/away3d_advanced_shallow_water_demo` | trace pass<br>fail: 3866 of 400 at 30 (any difference: 1179534) | trace pass<br>fail: 3082 of 400 at 30 (any difference: 1197358) |
| `avm2/bitmapdata_draw` | trace pass<br>pass: 4663 of 5200 at 0; 503 of 1500 at 64; 48 of 600 at 128 (any difference: 4663) | trace pass<br>pass: 2645 of 5200 at 0; 480 of 1500 at 64; 48 of 600 at 128 (any difference: 2645) |
| `avm2/bitmapdata_drawwithquality` | trace pass<br>pass: 2917 of 3200 at 16 (any difference: 4750)<br>pass: 2494 of 3204 at 16 (any difference: 4663) | trace pass<br>pass: 2034 of 3200 at 16 (any difference: 2603)<br>pass: 1704 of 3204 at 16 (any difference: 2645) |
| `avm2/blend_shader_luma_lighten` | trace pass<br>pass: 2303 of 3300 at 2; 91 of 280 at 64; 0 of 0 at 180 (any difference: 3049) | trace pass<br>pass: 2211 of 3300 at 2; 73 of 280 at 64; 0 of 0 at 180 (any difference: 2833) |
| `avm2/stage3d_bitmap` | trace pass<br>fail: 177 of 24 at 4 (any difference: 177) | trace pass<br>fail: 1320 of 24 at 4 (any difference: 1781) |
| `from_shumway/acid/acid-bitmap-draw_quality_high` | trace pass<br>pass: 32475 of 35000 at 5; 586 of 700 at 32; 0 of 0 at 64 (any difference: 79995) | trace pass<br>pass: 1490 of 35000 at 5; 0 of 700 at 32; 0 of 0 at 64 (any difference: 13437) |
| `from_shumway/acid/acid-bitmapData-draw` | trace pass<br>pass: 550 of 650 at 0; 170 of 250 at 32; 16 of 50 at 64; 0 of 0 at 128 (any difference: 550) | trace pass<br>pass: 0 of 650 at 0; 0 of 250 at 32; 0 of 50 at 64; 0 of 0 at 128 (any difference: 0) |
| `regression/avm2_draw_blurred_brush` | trace pass<br>fail: 3072 of 0 at 0 (any difference: 3072) | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |

## Regression suite and canary

Every `regression/` row that draws into a BitmapData or uses a runtime filter or gradient was run: all pass but one that fails on master too (below), and every picture but the new fixture's is byte-identical (last table). The rest of the suite and the full canary list were not run here; CI grades both.
No-graphics: 141 of 142 trace rows pass. The last source edit after that run is inside an `#if` that the no-graphics build does not compile.

**One row fails on clean master too, in both modes: `regression/avm2_gradient_radial_spread`.** On this box 16 of its 385 lines are off by single ramp entries (reflect and repeat, cells 5 and 6: focal ramps). The lines are the same before and after my patch. It landed with `5a43aa96`; I do not know if it passes on CI. If it does, the focal formula depends on the machine's math library.

## EXPECTED-FLIP LEDGER

| axis | flips |
|---|---|
| trace, graphics | none; two new rows pass: `regression/avm2_draw_blurred_brush`, `regression/avm2_system_memory_getters` |
| trace, no-graphics | none; the same two new rows pass |
| not mine | `regression/avm2_gradient_radial_spread` may fail; it does on master here |
| pixel, pass to fail | none |
| pixel, fail to pass | none; new row `regression/avm2_draw_blurred_brush` passes |
| pixel, moves without a flip | closer: `avm2/away3d_advanced_shallow_water_demo` (still fails), `avm2/bitmapdata_draw`, `avm2/bitmapdata_drawwithquality` (both), `avm2/blend_shader_luma_lighten`, `from_shumway/acid/acid-bitmap-draw_quality_high`, `from_shumway/acid/acid-bitmapData-draw`. Further: `avm2/stage3d_bitmap` (still fails) |

Rows were chosen by searching the movies for `draw`, blur and `blendShader` calls. A picture outside this list that moves is not expected and should be read as a finding.

## New unclaimed leads

- AVM1 `BitmapData.draw` still uses the quality of the build (`AVM2_CPU_DRAW_AA` in `action.c`). The same fix should apply.
- After `Context3D.dispose()` Adobe documents error 3694 for later calls; ours are silent. Error 3700 (missing mip level) is not thrown either.
- ATF cube maps: the other faces and levels.
- The partial-pixel cut of a radial ramp may apply to the stage at HIGH as well; the shader does not do it.
- A HIGH `draw()` in the browser needs `HIGH_SCAN` there; its cost must be measured first.
- `avm2/stage3d_bitmap`: golden candidate, if a machine that shows Stage3D turns up.
- For `RUFFLE_VS_FLASH_DIFFERENCES.md`, marked unverified: Ruffle drops the mip levels that a movie uploads.

## LOCAL ORACLE REQUESTS

1. `BitmapData.draw` at HIGH, Flash Player 32, traced pixels: a disc and a 3 px stroke in a nested sprite at offsets of 0.1, 0.3 and 0.6 px, plus two overlapping translucent fills. It settles where the outline goes and the rule for overlapping paths.
2. If any machine can show Stage3D: `mips.swf` and `clear.swf` from `make_stage3d_probes.py`.

## Sources

- AGAL reference: https://help.adobe.com/en_US/as3/dev/WSd6a006f2eb1dc31e-310b95831324724ec56-8000.html
- Context3D reference: https://help.adobe.com/en_US/FlashPlatform/reference/actionscript/3/flash/display3D/Context3D.html
- OpenFL forum: https://community.openfl.org/t/context3d-present-dont-do-anyting/1929

## Rows whose picture is byte-identical (134 of 142)

| row | before = after |
|---|---|
| `avm1/bitmap_data` | trace pass |
| `avm1/bitmap_data_draw_cliprect` | trace pass |
| `avm1/bitmap_data_draw_return_value` | trace pass |
| `avm1/bitmap_data_draw_string_target` | trace pass |
| `avm2/agal_compiler` | trace pass |
| `avm2/bitmapdata_applyfilter_blur` | trace pass<br>fail: 26365 of 0 at 12 (any difference: 55371) |
| `avm2/bitmapdata_applyfilter_colormatrix` | trace pass<br>pass: 0 of 0 at 2 (any difference: 168638) |
| `avm2/bitmapdata_applyfilter_destpoint_edges` | trace pass<br>pass: 3 of 35 at 1 (any difference: 50335) |
| `avm2/bitmapdata_colortransform` | trace pass<br>pass: 0 of 0 at 5 (any difference: 48697) |
| `avm2/bitmapdata_draw_alpha_erase` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/bitmapdata_draw_cab_quality` | trace pass<br>pass: 0 of 80 at 0 (any difference: 0) |
| `avm2/bitmapdata_draw_colortransform` | trace pass<br>pass: 0 of 0 at 1 (any difference: 10000) |
| `avm2/bitmapdata_draw_cpu_overwrite_gpu` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/bitmapdata_draw_filters` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/bitmapdata_draw_masks` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/bitmapdata_draw_rotation` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/bitmapdata_draw_self_via_graphic` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/bitmapdata_draw_stage` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/bitmapdata_filter_sourcerect` | trace pass<br>pass: 0 of 1700 at 5 (any difference: 0) |
| `avm2/bitmapdata_generatefilterrect` | trace pass |
| `avm2/bitmapdata_opaque` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/blend_multiply_alpha` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/blend_scroll` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/blend_transform` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/blur_filter` | trace pass |
| `avm2/context3d_clear_mask` | trace pass |
| `avm2/context3d_creation` | trace pass |
| `avm2/context3d_draw_to_bitmap_data` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/displayobject_filters` | trace pass |
| `avm2/graphics_draw_graphics_data` | trace pass |
| `avm2/pixelbender_dithering` | trace pass<br>pass: 27 of 32500 at 1 (any difference: 27) |
| `avm2/stage3d_agal_cross_product` | trace pass<br>pass: 0 of 10 at 2 (any difference: 224) |
| `avm2/stage3d_agal_upload_errors` | trace pass |
| `avm2/stage3d_blend` | trace pass<br>pass: 35774 of 37000 at 3; 4970 of 5200 at 16 (any difference: 125916) |
| `avm2/stage3d_context3d_string_args` | trace pass |
| `avm2/stage3d_errors` | trace pass |
| `avm2/stage3d_errors_atf` | trace pass |
| `avm2/stage3d_errors_swf_29` | trace pass |
| `avm2/stage3d_float1_index` | trace pass<br>pass: 0 of 0 at 2 (any difference: 98849) |
| `avm2/stage3d_fractal` | trace pass<br>fail: 46438 of 100 at 2 (any difference: 53756) |
| `avm2/stage3d_ignore_sampler_override` | trace pass<br>pass: 1935 of 1935 at 8 (any difference: 4641) |
| `avm2/stage3d_missing_vertex_stream` | trace pass |
| `avm2/stage3d_multistage_triangle` | trace pass<br>pass: 0 of 0 at 1 (any difference: 807) |
| `avm2/stage3d_program_constants_bytearray_be` | trace pass<br>pass: 3521 of 5000 at 50 (any difference: 25850) |
| `avm2/stage3d_program_constants_bytearray_le` | trace pass<br>pass: 3521 of 5000 at 50 (any difference: 25850) |
| `avm2/stage3d_program_constants_invalid_input` | trace pass |
| `avm2/stage3d_raytrace` | trace pass<br>pass: 0 of 10 at 8 (any difference: 323591) |
| `avm2/stage3d_rotating_cube` | trace pass<br>pass: 2153 of 2160 at 3; 1223 of 1250 at 16; 235 of 250 at 32 (any difference: 2518) |
| `avm2/stage3d_sampler` | trace pass<br>pass: 484 of 850 at 1 (any difference: 782) |
| `avm2/stage3d_sampler_partial_upload` | trace pass<br>pass: 162 of 782 at 1 (any difference: 298) |
| `avm2/stage3d_stencil` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `avm2/stage3d_texture` | trace pass<br>fail: 4040 of 117 at 8 (any difference: 46856) |
| `avm2/stage3d_texture_bytearray` | trace pass<br>pass: 0 of 0 at 4 (any difference: 0) |
| `avm2/stage3d_texture_bytearray_compressed_alpha` | trace pass<br>pass: 0 of 66 at 4 (any difference: 552782) |
| `avm2/stage3d_texture_bytearray_compressed_raw_alpha` | trace pass<br>pass: 0 of 66 at 4 (any difference: 11396) |
| `avm2/stage3d_triangle` | trace pass<br>pass: 0 of 0 at 1 (any difference: 654) |
| `avm2/stage3d_triangle_bytes4` | trace pass<br>pass: 0 of 0 at 1 (any difference: 538) |
| `avm2/stage3d_triangle_float1` | trace pass<br>pass: 0 of 0 at 1 (any difference: 60) |
| `avm2/stage3d_triangle_index_upload` | trace pass<br>pass: 0 of 0 at 1 (any difference: 654) |
| `avm2/stage3d_x_y` | trace pass |
| `from_gnash/actionscript.all/BitmapData-v8` | trace pass |
| `from_gnash/misc-ming.all/BitmapDataDraw` | trace pass |
| `from_gnash/misc-ming.all/GradientFillTest` | trace pass<br>ignored: 35 of 1070 at 34 (any difference: 88467)<br>pass: 35 of 1070 at 34 (any difference: 88467) |
| `from_shumway/acid/acid-bitmap-draw_quality_low` | trace pass<br>pass: 0 of 35000 at 5; 0 of 700 at 32; 0 of 0 at 64 (any difference: 0) |
| `from_shumway/bitmapdata/draw-and-read` | trace pass |
| `regression/avm1_applyfilter_blur` | trace pass<br>pass: 0 of 0 at 1 (any difference: 0) |
| `regression/avm1_applyfilter_kernels` | trace pass |
| `regression/avm1_bitmap_keep` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `regression/avm1_bitmapdata_draw_child_color` | trace pass |
| `regression/avm1_bitmapdata_draw_edittext` | trace pass |
| `regression/avm1_bitmapdata_draw_text_glyph_cx` | trace pass |
| `regression/avm1_blur_edges_q1` | trace pass |
| `regression/avm1_blur_edges_q2` | trace pass |
| `regression/avm1_blur_no_pass_and_edges` | trace pass |
| `regression/avm1_flash_misc_capture` | trace pass |
| `regression/avm1_runtime_filters` | trace pass<br>pass: 0 of 0 at 1 (any difference: 54) |
| `regression/avm1_turned_gradient_ties` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `regression/avm1_turned_widths_high` | trace pass<br>pass: 255 of 255 at 2 (any difference: 255) |
| `regression/avm2_applyfilter_bevel_sample` | trace pass |
| `regression/avm2_applyfilter_gradient_opaque` | trace pass |
| `regression/avm2_arc_joins_high` | trace pass<br>pass: 0 of 0 at 2 (any difference: 0) |
| `regression/avm2_arc_joins_low` | trace pass<br>pass: 0 of 0 at 2 (any difference: 0) |
| `regression/avm2_bitmap_keep` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `regression/avm2_bitmapdata_draw_edittext_box` | trace pass |
| `regression/avm2_bitmapdata_draw_filtered` | trace pass |
| `regression/avm2_bitmapdata_draw_text_glyph_cx` | trace pass |
| `regression/avm2_bitmapdata_draw_textfield` | trace pass |
| `regression/avm2_blend_alpha` | trace pass |
| `regression/avm2_blend_transparent_ends` | trace pass |
| `regression/avm2_child_shapes_low` | trace pass<br>pass: 165 of 165 at 2 (any difference: 7355) |
| `regression/avm2_draw_translucent_gradient` | trace pass<br>pass: 44 of 44 at 0; 0 of 0 at 3 (any difference: 44) |
| `regression/avm2_gradient_radial_spread` | trace output_mismatch |
| `regression/avm2_gradient_spread_ties` | trace pass |
| `regression/avm2_gradient_ties` | trace pass |
| `regression/avm2_gradient_wide_ties` | trace pass |
| `regression/avm2_graphics_runtime` | trace pass<br>pass: 0 of 0 at 2 (any difference: 0) |
| `regression/avm2_mask_edges_high` | trace pass<br>pass: 29 of 2397 at 3; 0 of 0 at 64 (any difference: 11822) |
| `regression/avm2_morph` | trace pass<br>pass: 0 of 0 at 2 (any difference: 3600) |
| `regression/avm2_parent_child_render` | trace pass<br>pass: 0 of 0 at 2 (any difference: 0) |
| `regression/avm2_parent_child_static_text` | trace pass |
| `regression/avm2_static_text` | trace pass |
| `regression/avm2_system_memory_getters` | trace pass |
| `regression/avm2_text_high` | trace pass<br>pass: 4136 of 4136 at 0 (any difference: 4136) |
| `regression/avm2_timeline_gradients` | trace pass<br>pass: 0 of 1084 at 2 (any difference: 26) |
| `regression/avm2_timeline_solid` | trace pass<br>pass: 0 of 0 at 2 (any difference: 0) |
| `regression/avm2_timeline_stroke_gradient` | trace pass<br>pass: 0 of 736 at 2 (any difference: 0) |
| `regression/avm2_timeline_text` | trace pass |
| `regression/avm2_turned_gradient_ties` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `regression/avm2_turned_layers_high` | trace pass<br>pass: 149 of 420 at 16; 0 of 0 at 64 (any difference: 27334) |
| `regression/avm2_turned_layers_low` | trace pass<br>pass: 60 of 70 at 16; 39 of 50 at 64 (any difference: 3028) |
| `regression/avm2_turned_more_high` | trace pass<br>pass: 59 of 360 at 16; 0 of 0 at 64 (any difference: 27740) |
| `regression/avm2_turned_more_low` | trace pass<br>pass: 163 of 165 at 16; 142 of 145 at 64 (any difference: 6591) |
| `regression/avm2_turned_vary_high` | trace pass<br>pass: 0 of 745 at 16; 0 of 0 at 64 (any difference: 28468) |
| `regression/avm2_turned_vary_low` | trace pass<br>pass: 509 of 511 at 16; 157 of 158 at 64 (any difference: 1537) |
| `regression/cached_disc_low` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `regression/lowq_gradient_orient_probe` | trace pass<br>pass: 0 of 0 at 2 (any difference: 4) |
| `stage3d/agal_dp3_attribute_formats` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `stage3d/draw_to_bitmap_data_unconfigured` | trace pass |
| `stage3d/request_matching_profiles` | trace pass |
| `stage3d/request_profiles` | trace pass |
| `stage3d/sampler_odd_size` | trace pass<br>pass: 0 of 782 at 1 (any difference: 3) |
| `stage3d/scissor_rectangle` | trace pass<br>pass: 0 of 0 at 1 (any difference: 794) |
| `stage3d/scissor_rectangle_invalid` | trace pass<br>pass: 0 of 0 at 1 (any difference: 1246) |
| `stage3d/unbound_texture` | trace pass<br>pass: 0 of 0 at 1 (any difference: 0) |
| `stage3d/unbound_texture_multiple` | trace pass<br>pass: 0 of 0 at 1 (any difference: 0) |
| `visual/blend_modes/shader_as_mask` | trace pass<br>pass: 0 of 0 at 1 (any difference: 826) |
| `visual/bmd_draw_with_msaa_issue_10579` | trace pass<br>pass: 0 of 0 at 0 (any difference: 0) |
| `visual/cache_as_bitmap/cab_mask_filters` | trace pass<br>pass: 0 of 0 at 4 (any difference: 26) |
| `visual/filters/blur_fractional` | trace pass<br>pass: 0 of 0 at 5 (any difference: 0) |
| `visual/filters/blur_pass_scaling` | trace pass<br>pass: 0 of 0 at 3 (any difference: 0) |
| `visual/filters/blur_quality` | trace pass<br>pass: 0 of 0 at 6 (any difference: 0) |
| `visual/filters/displacement_map` | trace pass<br>pass: 56 of 72 at 20; n/a of 160 at 32 (any difference: 272) |
| `visual/filters/empty_child_filter_bounds` | trace pass<br>pass: 0 of 0 at 1 (any difference: 0) |
| `visual/static_text_offstage` | trace pass<br>pass: 0 of 0 at 2 (any difference: 0) |

