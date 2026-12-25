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

## Wave 2

| slot | files / functions |
|---|---|
| w2-global-instances | native constructors and `ensureGlobalInit` / `secondaryGlobalFill` in `action.c` |
| w2-avm1-media | NetStream (`action.c` `ns_*`), `date.c`, `avm2_date.c`, `Stage` resize events, `verify_output.py` (screen size) |
| w2-avm2-loaders | loader queue (`avm2_display.c`, `avm2_main.c`), `action_queue.c` holds, LocalConnection |
| w2-avm1-paths | path resolvers, `actionSetProperty`, `builtin_asnative` |
| w2-embedded-text | text layout: `textFormatGetTextExtent`, `tf_ww_*` in `tag.c`, `avm2_text.c` layout |
| w2-avm2-rules | `abc_emit.cpp` `concat_slot`, `avm2_value.c` nulls, `avm2_bitmap.c` `blend_complex`, `avm2_dictionary.c`, `avm2_gc.c` |
| w2-lowq-strokes | `render_webgpu.c`: `lqs_join`, caps, `lqs_bent`, thin pens |
| w2-filters | filter passes of `render_webgpu.c`, `avm2_bitmap.c` / `action.c` `applyFilter` |
| w2-gradients | gradient ramps and samplers (`render_webgpu.c`, shaders, `gfx_gen_ramp`), recompiler gradient tables |
| w2-3d-layers | turned-object functions of `avm2_display.c`, the turned quad in `render_webgpu.c` |
| w2-input-picks | `mc_get_pixel_aabb_ng` and AVM1 `hitTest` in `action.c`, `swf.cpp` button hit records |
| w1-lowq-scenes (still running) | LOW blending, masks and LOW text in `render_webgpu.c`, `tag.c`, `avm2_text.c` |

## Wave 3

| slot | files / functions |
|---|---|
| w3-avm1-children | loader queue and AVM1 children (`avm2_display.c`, `action_queue.c`, `actionUnloadAvm1ChildUnderAvm2` and mouse targets in `action.c`, hover in `tag.c`) |
| w3-avm1-small | XMLNode, FileReferenceList, string targets, object-method call frame in `action.c`; `applyFilter` alpha only |
| w3-lowq-residues | `render_webgpu.c`: `lqs_bent`, `lqs_join`, LOW glyph path choice; AVM1 scrollRect crop in `tag.c` |
| w3-pixel-tail | whatever its rows need at HIGH; not filters, not LOW paths |
| w3-avm2-media | `avm2_net.c` NetStream, `avm2_dictionary.c`, `avm2_gc.c`, `NO_GO_REGISTER.md` AVM2 lines |
| w3-speed | `resolveMCDisplayEntry`, `findOrCreateMovieClip`, `verify_output.py` compile flags |
| w2-filters (still running) | filter passes of `render_webgpu.c`, `avm2_bitmap.c` / `action.c` `applyFilter` |
