**What is left of Stage3D, and the blurred brush (IMPLEMENTATION, fidelity).**

`w1-stage3d` moved Stage3D to the GPU (`62c45e3ef`); read its report whole, `w1-stage3d-report.md`. Left:
1. **Mip levels** are uploaded and never sampled. Flash samples them (`mipnearest`, `miplinear` in the AGAL sampler); a minified texture shimmers in ours. Also the sampler's `lod` bias. The oracle machine cannot show Stage3D, so take the rule from Adobe's published AGAL reference and the rows' goldens, and say in the report which part has no capture.
2. **`dispose()`** of textures, buffers and programs must release the GPU objects (`g_tex`, `g_buf`, `g_prog`, after `s3g_retire`); so must `Context3D.dispose()`. Show it with a movie that makes and disposes 1,000 textures: the number of live GPU objects and the memory stay flat.
3. **A clear with no draw before `present()`** is dropped. Read the rows that show it before you change anything; HOLD if no evidence says what Flash does.
4. **`BitmapData.draw` of a blurred gradient sprite** (`wave-2-captures/blur_brush/`: SWF, Flash's trace, ours). Six blurs at LOW and HIGH. Without a blur 20 pixels of 1,156 are off; begin there: it is the radial ramp's edge or the unpremultiplied colour of thin pixels. Then the blur. `away3d_advanced_shallow_water_demo` draws its ripples with such a brush (3,466 channels over its limit).
5. `wave-2-captures/memory_getters/` matches already: make it a trace fixture `regression/avm2_system_memory_getters`.
Headline rows: every `avm2/stage3d_*`, `stage3d/*`, `avm2/context3d_*`, `avm2/away3d_*`, the rows with a `BlurFilter` on a script-drawn sprite, and `avm2/bitmapdata_draw*`. `avm2/stage3d_ignore_sampler_override` sits exactly on its limit (1,935): it must not go over.
Siblings: `w2-gradient-spread` (follow-up) owns `cpu_walk_init` and the radial TRANSLATION in `avm2_cpu_raster.c`; do not change it, build on it. `w1-gpu-uploads` and `w1-high-scan-cost` move `render_webgpu.c`: keep out of its pass and upload code.
Stage3D's browser arm is shared: name what you changed under `__EMSCRIPTEN__`.
