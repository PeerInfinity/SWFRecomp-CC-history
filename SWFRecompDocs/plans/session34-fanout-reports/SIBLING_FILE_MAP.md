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
