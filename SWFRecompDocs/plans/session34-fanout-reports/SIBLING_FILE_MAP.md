# Session 34: who edits what

## Wave 1

| slot | files / functions |
|---|---|
| w1-text-ties | `font_zones.hpp`, PLACE of "advanced" glyphs (`lqa_place` and callers in `tag.c`, `avm2_text.c`) |
| w1-font-ramp | LEVELS of "advanced" glyphs (the ramp of `lqa_*`), a table of font names |
| w1-mouse-rest | `action.c` `actionMousePick`, `takesMouse`, `actionDispatchMC*`; `tag.c` `clip_mouse_events`, button state |
| w1-button-events | `swf.c` live input arm, `render_webgpu.c` mouse callbacks, `input_events.c` |
| w1-curve-steps | `render_webgpu.c` curve stepper of the scan and its CPU twins |
| w1-pixel-small | `render_webgpu.c` `scn_*`, `hqs_cxform_alpha`; display-list loops of `tag.c` (blend mode with a crop) |
| w1-browser-exact | `stroke_snap.h` switches, the `#if EXACT_BLEND` places, `edge_switch.js` |
| w1-avm1-names | `action.c` name and path resolution |

## Wave 2

| slot | files / functions |
|---|---|
| w2-text-colour | text paths of `tag.c` (`render_single_object`, `render_display_list`), `avm2_display.c`, `avm2_text.c`: which colour a text gets |
| w2-group-alpha | `render_webgpu.c` `child_layer_wgsl`, `lga_*`, `scn_lay_*`; blend groups of `tag.c` and `avm2_display.c` |
| w2-browser-input | `render_webgpu.c` mouse callbacks, `__EMSCRIPTEN__` arms of `swf.c`, input entry points of AVM2, `wasm_wrappers/` |
| w2-browser-text | `render_webgpu.c` `hqs_*`, `hqt_*`, `scn_before` / `scn_after`; `stroke_snap.h`; `HIGH_SCAN == 2` arms of `tag.c` |

## Wave 3

| slot | files / functions |
|---|---|
| w3-script-clips | `tag.c` `render_display_list`, the pass for attached clips, `draw_holder_group`; button records in `avm2_display.c` |
| w3-text-edges | clipping of fields and static text in `action.c`, `avm2_text.c`, `tag.c`; taken ids in the recompiler |
| w3-mouse-speed | the pick: `ng_update_button_states*`, `actionMousePick`, `ng_roll_pick_*`, `clip_mouse_events` (`tag.c`, `action.c`) |
| w3-scene-merge | the scene part of `render_webgpu.c` (`scn_*`), `cm_choose` in `tag.c`, `swf.h` |
