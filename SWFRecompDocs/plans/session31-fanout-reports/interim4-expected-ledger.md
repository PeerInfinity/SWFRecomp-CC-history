# Interim 4 expected ledger (grows with each landing; grade against interim 3, code a6c2271e3)

- **w2-avm1-rows** `c912f2536`, to pass: avm1/jump_to_unknown_tag, avm1/sandbox_type_remote, avm2/sandbox_type_remote, regression/avm1_hittest_hairline (output_mismatch, 4); avm1/jump_to_header,
  gnash levels, Transform-v8, BitmapData-v8, LoadBitmapTest, masks_test, DrawingApiTest (ruffle_matched, 7). New, pass: regression/avm1_flash_misc_capture.
  Pixels: avm1/bitmapdata_applyfilter_colormatrix moves 1 level onto its golden; no status change.
- **w2-avm2-core** `716d0d201`, to pass: from_avmplus/as3/Array/length_mods, avm2/number_convert_errors, from_avmplus/regress/bug_539328, avm2/bytearray_read_write_bytes (ruffle_matched, 4);
  avm2/all_classes/display/swf10, swf11, swf12, swf13, swf30 (output_mismatch, 5: repairs interim 3's loss). New, pass: regression/avm2_misc_rules.
- **w2-avm1-text** `37c72eed3`, to pass (ruffle_matched, 3): from_gnash misc-ming.all/TextSnapshotTest, actionscript.all/String-v5, actionscript.all/XML-v5. New, pass: regression/avm1_embed_mixed_style_v8,
  avm1_embed_mixed_style_v15, avm1_embed_smalltext_textwidth_v6.
- **w2-avm2-text** `98b040a6f`, to pass (ruffle_matched, 4): avm2/edittext_tab_stops, avm2/textblock_line_changes, avm2/textblock_recreateline, from_shumway/acid/acid-textfield. New, pass:
  regression/avm2_textfield_script_edits. Pixels: avm2/stage3d_fractal moves and stays failing.
- **w2-init-action-order** `d9e2d5856`, to pass (ruffle_matched, 5): from_gnash misc-ming.all/init_action/InitActionTest, misc-swfc.all/action_execution_order_test10, misc-swfc.all/registerclass_test3,
  misc-swfc.all/movieclip_destruction_test1, misc-ming.all/loop/loop_test10. Landed with one change: the first `__proto__` read quirk is SWF 7 only.
- **w2-high-sample-bias** `662097b285`. Trace: only the new row regression/avm1_lines_in_open_fill, pass. Pixels: no status change; 108 HIGH comparisons move (87 closer, 21 away; table in the report), new comparison
  avm1_lines_in_open_fill passes (385 of 450), avm1_stroke_style_id_order and avm2_stroke_curve_scale_s16_w4_k0 pass on re-pinned budgets.
- Losses: none expected.
