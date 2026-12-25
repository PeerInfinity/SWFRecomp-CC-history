**The five failing Stage3D pictures (DIAGNOSIS, then IMPLEMENTATION of what is ready).**

`avm2/stage3d_fractal` (1,104,160 channels over, everything), `avm2/stage3d_raytrace` (660,000, everything), `avm2/away3d_advanced_shallow_water_demo` (1,065,700), `avm2/stage3d_texture` (4,042, limit 117), `avm2/stage3d_bitmap` (177, limit 24).
All traces pass. No slot has looked at them since s26. Known statements, each a claim to test: fractal and raytrace fail on our CPU shading budget (a latch that stops drawing after a number of shaded pixels); `stage3d_texture` fails by one border whose place equals an FP32 capture (RvF entry), so its golden may be Ruffle's; `stage3d_bitmap` is a matter of sprite placement (random numbers and clock phase).

1. For each: whose picture is the golden (upstream commit of `output.expected.png` / `output.ruffle.png`, `known_failure`), what our picture shows, and the first difference.
2. How are AGAL programs run? If a CPU interpreter shades them in graded builds: what would WGSL translation of AGAL take (the renderer is WebGPU already)? Every opcode the corpus and `away3d` use, textures and their sampler flags, depth, stencil, culling, blend factors, scissor, render to texture, readback for `drawToBitmapData`. Give a size and a plan in steps that can land one by one.
3. **If the translation fits in this slot, build it** for `drawTriangles` with the opcodes of the five rows, with the CPU path kept behind a switch, and prove it against every passing `stage3d*` row (trace and picture). If it does not, deliver step 1 of the plan as a working prototype. What do real-time browser builds do with Stage3D now? If they shade on the CPU too, this is a speed item of the first order: say so with numbers.
4. `away3d`: the scene is wrong nearly everywhere; separate the 3D part from the 2D interface (gradient sprites at LOW) and name each cause.
5. The two small rows: fix what is ours; golden candidates go into the report with the reason. Real Stage3D cannot be captured on the coordinator's oracle machine (no picture), so do not ask for that.

Grade with `categories=full`. You own `avm2_stage3d*` and any new Stage3D pipeline; keep changes in shared parts of `render_webgpu.c` small and named.
