# Interim 2 expected ledger (code 0d4c9e000, graphics run 51462133614 with images, no-graphics run 51462153452)

Grade against interim 1 (run 51449751016, code 12953aa24); if interim 1 is not graded yet, against baseline 51429328803 plus both ledgers.

Trace, to pass:
- **w1-avm2-transform** (6; before: {'output_mismatch': 6}): avm2/displayobject_scale_fixed_point, avm2/displayobject_rotation_fixed_point, avm2/displayobject_globaltolocal, avm2/displayobject_rotation_nan_mirrored, avm1/rotation_table, from_gnash/misc-swfc.all/matrix_accuracy_test1
- **w1-fonts-embed** (2; before: {'output_mismatch': 2}): fonts/embed_name_font_info_brute_force, fonts/embed_name_font_info_priority
- **w1-exec-order** (13; before: {'output_mismatch': 6, 'ruffle_matched': 7}): from_gnash/misc-ming.all/action_order/ActionOrderTest5, from_gnash/misc-ming.all/action_order/action_execution_order_extend_test, from_gnash/misc-ming.all/action_order/action_execution_order_test, from_gnash/misc-ming.all/action_order/action_execution_order_test6, from_gnash/misc-ming.all/loop/loop_test6, from_gnash/misc-ming.all/loop/loop_test7, from_gnash/misc-ming.all/displaylist_depths/displaylist_depths_test2, from_gnash/misc-ming.all/displaylist_depths/displaylist_depths_test3, from_gnash/misc-ming.all/register_class/registerClassTest2, from_gnash/misc-ming.all/action_order/ActionOrderTest3, from_gnash/misc-ming.all/action_order/ActionOrderTest4, from_gnash/misc-ming.all/register_class/RegisterClassTest4, from_gnash/misc-ming.all/action_order/PlaceAndRemove
- **w1-bitmap-filters** (13; before: {'output_mismatch': 12, 'ruffle_matched': 1}): avm1/bitmapdata_generatefilterrect, avm1/displacementmapfilter_components, avm1/bitmapdata_copypixels_alpha_point, avm1/bitmapdata_copypixels_alpha_point_properties, avm2/bitmapdata_generatefilterrect, avm2/displacementmapfilter_components, avm2/bitmapdata_palettemap_coercion, avm2/bitmapdata_palettemap_index, avm2/bitmapdata_compare, avm2/bitmapdata_merge, visual/avm1_beginfill_undefined, visual/avm2_fill_u32max, avm2/bitmapdata_generatefilterrect_offset_up
- **w1-avm1-amf0** (28; before: {'output_mismatch': 27, 'ruffle_matched': 1}): avm1/localconnection_deserialize_amf0_constructor_probe, avm1/localconnection_deserialize_amf0_date_argument_order, avm1/localconnection_deserialize_amf0_date_constructor_throwing_callback, avm1/localconnection_deserialize_amf0_date_constructor_throws, avm1/localconnection_deserialize_amf0_date_mutating_global_getter, avm1/localconnection_deserialize_amf0_date_native_constructor, avm1/localconnection_deserialize_date_invalid_binding, avm1/localconnection_serialize_deep_prototype_error, avm1/localconnection_serialize_strict_array_xml_stringification_error, avm1/localconnection_serialize_top_level_array_references, avm1/localconnection_serialize_xml_node, avm1/localconnection_serialize_xml_node_array, avm1/localconnection_shared_reference_table, avm1/localconnection_sibling_reference_state, avm1/localconnection_xml_reference_slot_behavior, avm1/netconnection_deserialize_amf0/array_constructor_unavailable, avm1/netconnection_deserialize_amf0/constructor_probe, avm1/netconnection_deserialize_amf0/date_constructor_throws, avm1/netconnection_deserialize_amf0/date_xml_edge_cases, avm1/netconnection_deserialize_amf0/ecma_array_length, avm1/netconnection_serialize_argument_order, avm1/netconnection_serialize_strict_array_xml_stringification_error, avm1/netconnection_serialize_xml_node, avm1/shared_object_serialize_amf0_xml_array_stringification_error, avm1/shared_object_serialize_amf0_xml_stringification_error, avm1/shared_object_serialize_amf0_xml_stringification_error_persists, avm1/xml_stringification_error_stops_later_attribute_conversions, avm2/amf0_date_xml_reference

Trace, output_mismatch to ruffle_matched (2): avm2/graphics_draw_graphics_data, gnash action_execution_order_extend_test__fp9.

**Priced loss (1):** gnash action_execution_order_test__fp9, pass to output_mismatch or ruffle_matched. It records Flash Player 9; the target is FP32.

New rows: regression/avm1_replace_sprite_keeps_clip (browser session, 9c67478dc), pass.

Expected totals, before that new row: pass 4907, ruffle_matched 188, output_mismatch 115, of 5,210.

Pixels, fail to pass (5): visual/avm1_beginfill_undefined, visual/avm2_fill_u32max, visual/cache_as_bitmap/drawing_api,
visual/filters/color_matrix_transparent, visual/mask_far_translation.
Pixels, moves without a flip: from_shumway acid-image slightly farther (transform), visual/drawing_api/fills_and_lines closer (bitmap filters).
Losses: none expected.

Checked locally on the combined tree (graphics): drawing_api, scroll_rect_scaled (28 outliers), color_matrix_transparent, mask_far_translation,
style_changes_in_html (5104, as the worker reported), lines_in_open_fill, avm2_fill_u32max, bitmapdata_merge, allow_networking, three AMF0 rows.
NOT run locally on the combined tree: the exec-order rows. This run is their first check there.
