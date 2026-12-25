# w1-stage3d: Stage3D on the GPU (AGAL translated to WGSL)

**Status: final.**

New files: this report and `w1-stage3d.patch`. No new fixture. No tolerance, golden or `fixes.json` entry was touched.
Changed files: `SWFModernRuntime/src/avm2/avm2_stage3d.c`, `avm2_globals.c`, `avm2_display.c` (one call),
`SWFModernRuntime/src/rendering/render_webgpu.c` and `render_webgpu.h` (one quad function), `ruffle-tests/render_canary_tests.txt` (5 rows).
Grade with `categories=full`.

## Verdicts

- **Built and on by default.** AGAL is now translated to WGSL and drawn by the WebGPU device. The CPU interpreter stays behind `SWF_STAGE3D_CPU=1`, and still draws when there is no device (no-graphics builds).
- **`stage3d_raytrace`: fail to pass** (660,000 channels over, now 0). It is the only row that flips.
- **`stage3d_fractal`: the 3D part is right, the row cannot pass.** Its golden is a Flash picture. Outside the text, 2 pixels of the whole 800x600 frame differ by more than the tolerance. The rest (18,105 pixels) is Flash's own font.
- **`away3d_advanced_shallow_water_demo`: 1,065,700 to 3,866 (limit 400), still failing.** The scene is right except one ripple. The logo and copyright line alone (about 2,000) keep it failing.
- **`stage3d_texture` and `stage3d_bitmap`: the 3D parts are right.** What is left is text and thin lines at LOW, where ours follows Flash and the golden is Ruffle's. Both are golden candidates.
- **Browser builds shaded on the CPU too, with the same cut-off.** A 640x480 quad with a 5-token shader stopped updating after about 11 frames. So this is a correctness fix for browsers as well as a speed one.
- **The browser build is not compiled or run.** There is no emcc here. See "Browser" before deploying.

| known statement | result |
|---|---|
| fractal and raytrace fail on the CPU shading budget | **confirmed**; `away3d` too |
| `stage3d_texture` fails by one border | **stale**; the button and label text at LOW now differs too |
| `stage3d_bitmap` is sprite placement (random numbers, clock phase) | **refuted**; 0 differing pixels in the sprites, all 59 are in the text line |

## 1. The five rows

Same machine, graphics mode. *Before* is clean `origin/master` `2ebe3ad2`; *after* is this branch with `origin/master` `fdecd7f8` merged in.
The clean-master pictures of these five are byte-identical to CI's. All five traces pass in both legs.

| row | limit | before | after | picture |
|---|---:|---:|---:|---|
| `avm2/stage3d_raytrace` | 10 | 660,000 | **0** | fail to **pass** |
| `avm2/stage3d_fractal` | 100 | 1,104,160 | 46,438 | fail |
| `avm2/away3d_advanced_shallow_water_demo` | 400 | 1,065,700 | 3,866 | fail |
| `avm2/stage3d_texture` | 117 | 4,042 | 4,040 | fail |
| `avm2/stage3d_bitmap` | 24 | 177 | 177 | fail |

Goldens (upstream Ruffle `8ac301c9348f11229d988b301eec4727d758e2fe`):

| row | whose picture | first difference that is left |
|---|---|---|
| fractal | **Flash** (added in `83aff3c7b`; `known_failure = true`, "text overlay differs from FP; fractal's channel values differ by 1-2"; Ruffle's own picture is `output.ruffle.png`) | the text at the top left |
| raytrace | Ruffle (`2748b95c8`) | none |
| away3d | Ruffle (`1cb24b41b`, last `c5a4eee56`) | the logo and the statistics panel |
| texture | Ruffle (`1e973af74`, `bd2be8871`, `59c0bcf07`) | the label text, row 6 |
| bitmap | Ruffle (`de8448e00`, last `d5a7e3006`) | the text line, rows 13 to 19 |

**Fractal against Flash.** All differing pixels are in rows 0 to 59 and 560 to 599 (the text), apart from 2.
Ruffle's picture misses the Flash golden by about as much as ours (46,611 channels).

**`stage3d_texture`.** The button borders sit at x=5 and y=394, where Flash Player 32 draws them (`RUFFLE_VS_FLASH_DIFFERENCES.md`, "Also `avm2/stage3d_texture`"). The golden has 4 and 393. The capture does not cover the text.

## 2. `away3d`, cause by cause

3,866 channels are over the tolerance.

| part | channels | cause | whose |
|---|---:|---|---|
| logo and copyright, bottom left | about 2,000 | text and shapes at LOW: Ruffle smooths, ours follows Flash's LOW rule | golden |
| ripple | 1,327 | see below; narrowed, **not proved** | open |
| minimise button, top right | about 300 | small shape at LOW | golden, not checked against Flash |
| FPS and average figures | the rest | the golden has the speed of the recording machine ("A: 9"), ours the test clock ("A: 41") | golden |
| slider knob | about 48 | 1 pixel | not investigated |
| RAM line | was about 340 | **ours, fixed**: `System.totalMemory` was missing and printed "NaNB" | fixed |

Skybox, water surface, light and reflection are within the tolerance everywhere else.

**The ripple.** It has the right shape and lies about 1 pixel off. Ruled out by experiment (channels over in the ripple area; ours is 1,327):

- one frame earlier or later: 2,018 and 2,113;
- one grid cell in any direction: 1,800 to 2,685;
- 10% weaker or stronger: 1,609 and 1,318.

So the frame, the picked cell and the strength are right. The ripple is stamped from a 30x30 brush, a gradient sprite with a `BlurFilter` drawn by `BitmapData.draw` at LOW.
Shifting that brush by one texel moves the count between 1,142 and 2,308, so a small difference in our blurred brush is the likely cause. It is 2D work, not Stage3D.

## 3. How AGAL runs now

The new section "The GPU backend: AGAL -> WGSL" is 1,344 lines (`avm2_stage3d.c:1627-2971`).

| part | how |
|---|---|
| programs | `s3g_wgsl` (`:2013`) writes one WGSL module per shader; `SWF_STAGE3D_DUMP=1` prints it |
| opcodes | all 40 that the upload check accepts (0x00 to 0x21, 0x27 to 0x2a, 0x2c, 0x2d), the same set as the CPU interpreter; relative constants too |
| draw state | one pipeline per combination of blend factors, culling, depth, stencil, colour mask, vertex formats and sample count (`s3g_pipeline`, `:2418`) |
| textures | 2D and cube, wrap and filter flags; **mip levels are ignored, as Ruffle does** |
| scissor, render to texture, back buffer clears | on the GPU |
| compositing | the front texture is copied to the stage by the GPU, with no readback |
| `drawToBitmapData` | the only readback |

Opcodes of the five rows: raytrace uses mov, mul, sub, ine, eif, add, slt, dp3, neg, sqt, nrm, seq, div, frc, els, sat, crs, cos, max, sin, tex (cube) and m44. `away3d` adds pow, kil, m33 and 2D tex. Fractal adds abs.

The constant limits went from 128 and 28 registers to 250 and 200.

**Shared renderer code.** `render_webgpu_draw_texture_quad` (`render_webgpu.c:8489`) sets a source texture that `draw_bitmap_quad` copies in place of uploading pixels. Every other caller takes the same path as before.

**Landing.** The plan was to land it in steps (translator, state, textures, render to texture, compositing). It fitted in one slot, so the patch is one piece. To back it out without reverting, make `s3g_new` (`:2924`) return NULL: every branch then takes the CPU path.

Known limits:

- a vertex stream wider than its stride, or with an offset past the buffer, skips the draw;
- a partial CPU upload into a texture that was rendered to overwrites the rendered contents;
- `dispose()` still does nothing, so GPU objects are freed only by the garbage collector;
- fragment textures 0 to 7 only.

## 4. Speed

CPU time of the main thread for the whole run, native `-O2`. The CPU column has the cut-off removed, which is what correct pictures would have cost.
The GPU here is a software one running on other threads, so only main-thread time is given; it includes start-up.

| row | frames | CPU shading | GPU path |
|---|---:|---:|---:|
| `stage3d_fractal` | 2 | 3.32 s | 0.91 s |
| `away3d` | 20 | 18.26 s | 3.52 s |
| `stage3d_raytrace` | 80 | stopped unfinished at 50 s | 1.17 s |

That is roughly 1.2 s per frame for fractal and 0.7 s per frame for `away3d` saved. No GPU time or frame rate was measured, because there is no real GPU here.

## 5. Checks

- **All 44 Stage3D rows** (`avm2/stage3d_*`, `avm2/context3d_*`, `avm2/agal_compiler`, `avm2/away3d_*`, `stage3d/*`): every trace passes before and after. Every picture that passed still passes.
- **CPU switch**: `SWF_STAGE3D_CPU=1` gives byte-identical pictures to clean master on fractal, raytrace, rotating_cube and blend.
- **Canary, a subset, not the full set**: 20 rows near bitmap quads, video and turned bitmaps. All traces pass, all verdicts are the same, and all 18 rows that have a picture (19 files) are byte-identical. This ran before merging `fdecd7f8`.
- **Regression suite**: 11 of those 20 rows. After the merge, `cached_button_low`, `avm2_rotation3d` and `avm2_turned_bitmap_low` were run again and pass.
- **No-graphics traces**: fractal, raytrace, texture, bitmap and `context3d_draw_to_bitmap_data` pass. The other rows were **not run** in that mode, so please add the no-graphics leg to the final run.
- The `System` getters have no test of their own (see the oracle request).

## EXPECTED-FLIP LEDGER

Trace: none.

Pixels: `avm2/stage3d_raytrace` fail to **pass**. Nothing else flips.

Rows whose count moves without flipping:

| row | limit | before | after |
|---|---:|---:|---:|
| `avm2/stage3d_ignore_sampler_override` | 1,935 | 6 | **1,935** |
| `avm2/stage3d_rotating_cube` (tolerance 3) | 2,160 | 2,148 | **2,153** |
| `avm2/stage3d_sampler` | 850 | 50 | 484 |
| `avm2/stage3d_sampler_partial_upload` | 782 | 0 | 162 |
| `avm2/stage3d_blend` | 5,200 | 5,064 | 4,970 |
| `avm2/stage3d_program_constants_bytearray_be`, `_le` | 5,000 | 3,523 | 3,521 |
| `avm2/stage3d_fractal`, `away3d`, `stage3d_texture` | | | table in 1 |

**Watch `stage3d_ignore_sampler_override`: it sits exactly on its limit.** In the sampler rows the difference is one column or row of pixels where a nearest-filter sample falls exactly between two texels.
The software GPU picks the other texel than the golden. Upstream's limit is the same number, so its CI most likely sees the same picture. A different lavapipe version could move it either way.

Priced losses: that headroom in the four sampler and cube rows. No row is lost.

## Browser

Changed or new `__EMSCRIPTEN__` code: the include at `avm2_stage3d.c:71` and the wait loop in `s3g_read_back_buffer`. The whole GPU section is also new to browser builds (`USE_WEBGPU`).

The coordinator should check, in this order:

1. It compiles with emcc for `build_test.sh`, `build_wasm_avm2.sh`, the bundle and the graphics host.
2. `stage3d_rotating_cube` and `away3d` draw and keep moving.
3. `context3d_draw_to_bitmap_data`. It calls `emscripten_sleep` from inside script code, so the whole call stack has to fit in the 64 KB `ASYNCIFY_STACK_SIZE`. It could also clash with an input handler that runs script during another wait. This is the riskiest part.

## Golden candidates

- `avm2/stage3d_texture`: borders proved by the capture above; text not captured.
- `avm2/stage3d_bitmap` and `avm2/away3d_advanced_shallow_water_demo`: text at LOW. The reason is our LOW rule, which other Flash captures support. No capture of these two rows exists, so mark them "unverified".
- Each needs a Flash picture of the 2D layer alone, since the oracle machine cannot show Stage3D.

`NO_GO_REGISTER.md`, "stage3d fractal/raytrace: a failing Context3D call": the cause it names (the CPU budget) no longer applies in graphics builds.

## Unfinished, and how to finish it

- **Ripple**: compare our 30x30 brush (blurred gradient sprite through `draw()` at LOW) with Flash's.
- **`dispose()`**: release `g_tex`, `g_buf` and `g_prog` from the three `dispose` natives, after `s3g_retire`.
- **Full canary set**: run by the coordinator.

## New unclaimed leads

- Mip levels are uploaded by content but never sampled. Flash uses them, so minified textures in games will shimmer.
- A clear with no draw before `present()` is dropped, as in Ruffle. In Flash the clear should show. Unverified.
- Sampler `lod` bias is ignored.

## LOCAL ORACLE REQUESTS

1. A small AS3 movie that traces `System.totalMemory is uint`, `System.totalMemory > 0`, and `is Number` and `> 0` for `totalMemoryNumber`, `freeMemory` and `privateMemory`. It would become the regression fixture for the four getters.
2. A 2D-only movie at LOW: a radial gradient sprite with `BlurFilter(b, b, 3)`, drawn by `BitmapData.draw` with a whole-pixel offset, its pixels traced. It would settle the ripple.
