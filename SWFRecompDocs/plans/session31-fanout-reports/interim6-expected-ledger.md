# Interim 6 expected ledger (grows with each landing; grade against interim 5, code 28748fbfa)

Run `51522882586`, code `4335a51eb`, graphics, full, images. The browser-only commits `95b8dc072` and `c91f7a433` move nothing.

- **coordinator** `301c80c61`: new rows, pass: regression/avm1_version_gating_writes_swf{6,7,8,9}. No existing row moves (14 rows run locally).
- **w3-avm2-display-followups** `6c04945a8`: new rows, pass: regression/avm2_display_followups, regression/avm2_thick_stroke_paint (also a new passing image). No status moves.
  17 images move by a few edge pixels (table in its report). Closer to Flash: graphics_simple_shapes 116 to 106, mouse_pick_dobj_mask 102 to 96, displayobject_scrollrect 158 to 154.
  Farther from a Flash golden: graphics_gradients 289 to 292, graphics_bitmaps 460 to 470 (limit 600), blend_shader_luma_lighten (0 to 0). Priced: the rounding itself is proven by capture.
- **w3-oracle-followups** `014ae219a` (both modes; the recompiler changed): 21 new rows, all pass: regression/avm1_init_first_proto_read_v{6,7,8}, avm1_placed_onconstruct_inherited, avm1_rewind_instance_numbers_{button,sprite,text}{,_control},
  avm1_swf5_string_bytes, avm1_textsnapshot_runs, avm2_textfield_replace_caret_v{10,11}, avm2_textfield_replace_selection_v{10,38}, avm2_textline_recreate_reset, avm2_textfield_edit_selection_v{14,15},
  avm2_textfield_default_after_edit_v{9,11}. New image, pass: regression/avm1_embed_mixed_style_v8. avm1/form_loader_encoding_2 stays pass, on its new golden. No existing row or image moves.

**Graded: exact.** 27 new passes, no other status move in 5,235 shared rows and 741 shared images.
