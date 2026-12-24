# Interim 6 expected ledger (grows with each landing; grade against interim 5, code 28748fbfa)

- **coordinator** `301c80c61`: new rows, pass: regression/avm1_version_gating_writes_swf{6,7,8,9}. No existing row moves (14 rows run locally).
- **w3-avm2-display-followups** `6c04945a8`: new rows, pass: regression/avm2_display_followups, regression/avm2_thick_stroke_paint (also a new passing image). No status moves.
  17 images move by a few edge pixels (table in its report). Closer to Flash: graphics_simple_shapes 116 to 106, mouse_pick_dobj_mask 102 to 96, displayobject_scrollrect 158 to 154.
  Farther from a Flash golden: graphics_gradients 289 to 292, graphics_bitmaps 460 to 470 (limit 600), blend_shader_luma_lighten (0 to 0). Priced: the rounding itself is proven by capture.
