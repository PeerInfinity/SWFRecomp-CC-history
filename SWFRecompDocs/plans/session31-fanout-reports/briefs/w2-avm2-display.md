**AVM2 BitmapData, Graphics bounds and picking (IMPLEMENTATION, S to M each; `avm2_display.c`, `avm2_bitmap.c`).**

Read `w1-local-oracles/w2-prep/VERDICTS.md` and its `avm2_misc/lnx.txt` + `Test.as` first: FP32 answered most of what follows.
1. **`drawTriangles` bounds** (`gfx_append_triangles` never extends them), including unused and culled vertices, no fill, and line width.
2. **NaN, infinite and out-of-int-range `destPoint` / `sourceRect`** copy nothing in copyPixels, copyChannel, paletteMap, threshold and merge. Check the other methods that take a point or a rect by the same rule, marked
   "unverified" where the capture does not cover them.
3. **`perlinNoise`** is a no-op in AVM2 while AVM1 has an implementation. Port it and match all eight dumps exactly, seeds, stitch, fractal, greyscale, channel masks and offsets included.
4. **Filter strength** (255 cap, negative and huge values 0, 1/256 steps) as captured.
5. **Hit testing thick closed strokes**: `avm2/graphics_draw_graphics_data` (last 6 lines). FP32 data: `w1-local-oracles/w1-avm2-transform/thick_stroke_hit_probe.lnx.txt` (source beside the report in `w1-avm2-transform-oracle/`).
   A thick closed outline is not hit in the hole at its centre from some width up. Try nonzero against even-odd winding of the inner offset loop, and the joins, before you fit constants. The rule must explain all 100 lines or
   you say which it misses.
6. `avm2/displayobject_rotation_z` (`ruffle_matched`): `transform.matrix` is null once `rotationZ` is set; `rotationZ` reads 0 after `rotation` is set. `from_shumway/getobjectsunderpoint`, `avm2/bounds_mode`,
   `from_shumway/acid/acid-shapes-testing`, `avm2/simplebutton_childevents_script_order`: re-measure, then take the ones with a rule you can state.
7. `Sprite.hitArea` in mouse picking (stored but unused): implement from Flash's documented rule (the hitArea sprite replaces the sprite's own area for mouse events, visible or not); `hitTestPoint` ignores it (captured).
Turn `avm2_misc` into one or two `regression/` tests (split by topic; leave out sections other slots own: text edits, E4X, RegExp). Input-driven rows and `L1'` loader timing are out of scope.
