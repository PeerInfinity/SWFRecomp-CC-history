# s32 sibling file map (who edits what; self-localize, name every function you touch)

`action.c`, `tag.c`, `avm2_display.c` and `render_webgpu.c` are shared: keep edits in small, named functions so patches stack.

| slot | files / functions |
|---|---|
| w1-gnash-textfield | `action.c` TextField members, soft references to fields, `replaceSel`, field bounds and widths |
| w1-gnash-input | input dispatch (`tag.c`, `swf.c`), button / key / listener order; `verify_output.py` input feeding |
| w1-gnash-core | Date casts (`action.c` / `math.c`), XML load, NetStream events |
| w1-platform-rows | `builtin_asnative` table, `MovieClipLoader` media loads, `Microphone` / `Camera` objects |
| w1-avm1-target-paths | `resolveSlashPathToMCImpl`, `actionGetVariableImpl`, `actionSetVariable`, SWF 4 `setProperty` |
| w1-global-builders | `ensureGlobalInit` and the native-object builders, `scripts/gen_avm1_native_table.py` |
| w1-avm1-captured-rules | AVM1 `hitTest`, `ng_rewind_take_instance_number`, button members (`avm1MinSwf*`), `swf_core.c` root loop |
| w1-avm2-small | recompiler shape reader, `avm2_dictionary` / array sort / blend rounding |
| w1-avm2-loaders | loader queue and loaded-child ticks (`avm2_display.c`, `avm2_loader*`, `swf.c`) |
| w1-device-text | device-font metrics (`avm2_text.c`, shared font tables) |
| w1-3d-objects | turned-object functions of `avm2_display.c`; the turned quad and layers in `render_webgpu.c` |
| w1-lowq-curves | `render_webgpu.c`: `lqs_bent` and the curve walk, thin pens |
| w1-lowq-caps | `render_webgpu.c`: `lqs_join`, caps |
| w1-lowq-scenes | LOW blending, masks, backgrounds, LOW text paths in AVM2 fields |
| w1-bitmap-edges | bitmap functions of `render_webgpu.c`, `attached_bitmap_render_cb`, `avm2_bitmap.c` mips |
| local browser ladder | BROWSER arms (`#ifdef`) of the path resolvers in `action.c` and of `tag.c` |
