# Interim 3 expected ledger (code a6c2271e3; graphics + no-graphics, full, no images)

Grade against interim 2 (code 0d4c9e000). Landed since: w1-avm2-lifecycle `da5017eeb`, w1-avm2-classes `dcdf7534c`, w1-avm1-lazy-proto `a6c2271e3`.

To pass:
- **w1-avm2-lifecycle**, ruffle_matched (11): avm2/swf_9_goto_in_{added_handler,added_handler_order,added_to_stage_handler,frame_constructed_handler}, avm2/simplebutton_childevents_multichild,
  avm2/gradient_values_readback, avm2/edittext_set_text_same_after_edits, avm2/slot_holes_fail, timeline/frame_script_button_order, from_avmplus/e4x/XML/setNotification, from_avmplus/as3/Array/bug_535446
- **w1-avm2-lifecycle**, output_mismatch (5): timeline/frame_script_cleanup_replace_then_goto, avm2/loader_image_root, avm2/swz, avm2/loader_applicationDomain, avm2/verify_method_info_duplicate
- **coordinator**, ruffle_matched (1): avm2/slot_id_exceeds_trait_count (one log-only blank line removed from the stored golden)
- **w1-avm2-classes**, output_mismatch (13): avm2/enum_string_values, graphics_data_properties, stage_align_scale_mode, date_parse_formats, date_invalid, regexp_input_anchors, regexp_split_empty_match, xml_list_put,
  get_qualified_class_name, get_qualified_super_class_name, sprite_properties, simplebutton_properties, graphics_path_swf_12
- **w1-avm1-lazy-proto**, output_mismatch (9): avm1/button_prototype_lazy, lazy_prototype_primitive, print_job_prototype_lazy, text_field_prototype_lazy, xml_prototype_lazy, xml_loaded,
  text_field_movie_clip_loader_own_listeners, button_nested, unload_movie_removed_clip_targets; ruffle_matched (1): avm1/netstream_prototype_lazy

New rows, pass (3): regression/avm1_native_residue_probe_swf5, _swf6, _swf8.
Losses: none expected. Net: pass +40 +3 new, ruffle_matched -13, output_mismatch -27.

## Correction before the run finished (2026-12-23)

**Losses expected (5): avm2/all_classes/display/swf10, swf11, swf12, swf13, swf30, pass to output_mismatch.** A real regression from w1-avm2-classes (`dcdf7534c`): describeType prints GraphicsPath's `commands`
and `data` twice. Neither the slot's gate nor the coordinator's local rows covered it; w2-avm2-core found it and its landing fixes it, so interim 4 must show all five passing.
Net for interim 3: pass +35 +3 new, output_mismatch -22.
