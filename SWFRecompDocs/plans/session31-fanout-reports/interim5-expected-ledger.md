# Interim 5 expected ledger (grows with each landing; grade against interim 4, code 662097b28)

- **browser-replace-setname** `878a06fc1`: new rows, pass: regression/avm1_remove_place_rename_pending_unload, regression/avm1_remove_place_clip_actions. No existing row moves. Its runtime half was priced on 30 rows only, so this run is
  its real price. (`avm1_replace_sprite_keeps_clip` is already in interim 2.)
- **coordinator golden swaps** `e0f9142bf`, pixels: visual/filters/blur_quality fail to pass; avm2/symbol_class_conflict stays failing, 5,022 to 449 channels.
- **browser-load-slot** `f4720425d` (browser only) and `c98bbca66` (dead-code removal, CI-compiled): new row, pass: regression/avm1_rewind_ratio_instance_number. No existing row moves.
- **w2-avm2-display** `095d1db62`: ruffle_matched to pass: avm2/displayobject_rotation_z, avm2/graphics_draw_graphics_data, avm2/bounds_mode, from_shumway/getobjectsunderpoint, from_shumway/acid/acid-shapes-testing (its image stays failing).
  New rows, pass: regression/avm2_bitmap_points, regression/avm2_draw_triangles_bounds, regression/avm2_thick_stroke_hit. Images move without a flip: avm2/displayobject_getbounds_shape, from_shumway/acid/acid-shapes.
- **w2-version-gating-land** `28748fbfa`: new rows, pass: regression/avm1_version_gating_observers_swf{5,6,7}, regression/avm1_version_gating_presence_swf{5,6,7,8,10}. Text moves, status does not: avm1/global_proto_decls,
  avm1/global_proto_decls_delete, avm1/global_instance_decls, gnash argstest-v6 (all variants), argstest-v7, argstest-v8. No pixel moves.
- Losses: none expected.
