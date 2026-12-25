**What a frame costs outside of scripts: buffer uploads, passes and per-object work of the renderer (IMPLEMENTATION, speed; no picture may move).**

History: in the browser the renderer's `writeBuffer` calls dominated the frame of the AVM1 games until they were batched into one upload per frame (`079c0fefe`), and skipped when the bytes equal the last frame's (`485cab115`, browser only: `render_webgpu_close_pass`, `prev_dyn_vtx`). One object that moves makes that comparison fail, and then every dynamic vertex is sent again.

1. **Count first.** Generated movies at `quality=HIGH` with the scan off (`SWF_HIGH_SCAN=0`, as real-time builds are): 1,000 static drawing-API shapes with 0, 1 and 100 of them moving; 200 text fields with one changing; 300 `Bitmap` objects moving (AVM2); 20 blurred or cached clips.
   Per frame: bytes per buffer, `wgpuQueueWriteBuffer` calls, draw calls, pipeline and bind-group changes, render passes, CPU instructions by function. Do it natively with a counter behind a compile-time define; say where the browser arm differs.
2. **Send only what changed:** split the comparison into blocks (for example 16 KB) and send the changed ranges, merged where they are close; the same for colours, transforms and colour transforms. The browser copy costs memory: state how much. If the order of the dynamic slots shifts when one shape is added early in the frame, everything after it moves: say how common that is and whether stable slots are worth it.
3. **Merge draw calls** of neighbours with the same pipeline, bind group and clip state where the order allows it, if the counts of point 1 show that it matters.
4. **Filter and cached layers:** each filter pass still clears the whole layer (`w4-filter-rows-report.md`, lead 3). A layer the size of the object, or a scissored clear, would remove that.
5. Anything else the profile shows in the renderer or in the display walk of AVM2 (`avm2_render_node`) that takes over 5% of a frame.

Take the largest first, and stop when what is left is under 5%. Deliver a table before and after for each movie, with the movies and their generator, so that the coordinator can time them on a real GPU.
Gate: the standing canary list and every row with filters, masks, `cacheAsBitmap` and text fields, by md5 equal to clean master. Because the browser arm does not run here, add a native switch that turns the partial upload on, and run the gate with it on as well.
Siblings in `render_webgpu.c`: `w1-high-scan-cost` owns the scan's vertices, `w1-high-masks` the clip masks, `w1-translucent` the blend shaders.
