# s33 sibling file map (who edits what; self-localize, name every function you touch)

`action.c`, `tag.c`, `avm2_display.c` and `render_webgpu.c` are shared: keep edits in small, named functions so patches stack.

| slot | files / functions |
|---|---|
| w1-frame-loop | `tag.c` sprite and attached-clip walks (`advance_nested_sprite_frames_impl`, `ng_mc_for_sprite_obj`, `ng_advance_attached_clip_playheads`), `action.c` clip index and `findOrCreateMovieClip`; AVM2 frame walk |
| w1-high-scan-cost | `render_webgpu.c`: `hqs_compose`, `hqs_paint_run`, `hqs_rect`, `hqs_kept`, the scan's vertex format |
| w1-gpu-uploads | `render_webgpu.c`: `render_webgpu_close_pass`, staging buffers, layer clears; draw-call merging |
| w1-avm2-ops | `SWFRecomp/src/abc/` operator emission, `avm2_value` / `avm2_ops` inline helpers |
| w1-high-loaded-fills | `SWFRecomp/src/swf.cpp` path tables, `hqs_restage` entry, per-movie render tables |
| w1-high-masks | `render_webgpu.c`: `render_webgpu_begin_clip_mask` and the mask test in the fragment shaders |
| w1-high-curves | `render_webgpu.c`: `lqs_bent`, `lqs_join`, caps, thick outlines |
| w1-translucent | blend and colour-matrix arithmetic (shaders, `avm2_bitmap.c`, `bd1_*` in `action.c`) |
| w1-stage3d | Stage3D files and new Stage3D pipelines |
| w1-text-rows | text layout and LOW text in `tag.c`, `avm2_text.c`; font selection; `verify_output.py` AIR variant |
| w1-pixel-tail | whatever its rows need; not `lqs_*`, not text |
| w1-trace-small | root goto drain (`swf.c`, `swf_core.c`, `tag.c`), `apply_flash_fixes.py` input kind |
| later: w1-high-text | HIGH glyph coverage (`tf_cpu_cov_fill`, glyph pipelines) |
| later: w1-turned-gradients | `bd1_gradient_flush` (`action.c`), `grad_linear_t`, linear ramp ties |
| later: w1-clip-masks | `avm1_scroll_rect_for_entry` and the root loops of `tag.c`; `avm2_turned_layer` mask |
| local browser ladder | BROWSER arms (`#ifdef`) of loaded-movie input and of the display-list queues in `tag.c` |

## Wave 2

| slot | files / functions |
|---|---|
| w2-gradient-spread | `gradient_ramp.h` and its WGSL twin |
| w2-stage3d-tail | `avm2_stage3d.c`; `BitmapData.draw` of blurred sprites (`avm2_bitmap.c`, `avm2_filters.c`) |
| w2-arc-joins | `render_webgpu.c`: `lqs_join`, `lqs_bent`, caps, stroke widths |
| w2-loaded-spawn | `action.c` `actionCloneSprite`, attach and duplicate; `tag.c` `ng_cloneSprite` |
| w2-enterframe-goto | `action_queue.c`, goto drains in `swf.c`, `swf_core.c`, `tag.c` |
| w2-definefont4 | `SWFRecomp/` DefineFont4, `avm2_text.c` TextLine |
| w2-clip-tables | `action.c` clip and list index, `tag.c` `ng_freeSpriteDL`, the queue's gap closing |
