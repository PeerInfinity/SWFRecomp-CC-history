# Interim 4 expected ledger (grows with each landing; grade against interim 3, code a6c2271e3)

- **w2-avm1-rows** `c912f2536`, to pass: avm1/jump_to_unknown_tag, avm1/sandbox_type_remote, avm2/sandbox_type_remote, regression/avm1_hittest_hairline (output_mismatch, 4); avm1/jump_to_header,
  gnash levels, Transform-v8, BitmapData-v8, LoadBitmapTest, masks_test, DrawingApiTest (ruffle_matched, 7). New, pass: regression/avm1_flash_misc_capture.
  Pixels: avm1/bitmapdata_applyfilter_colormatrix moves 1 level onto its golden; no status change.
- **w2-avm2-core** `716d0d201`, to pass: from_avmplus/as3/Array/length_mods, avm2/number_convert_errors, from_avmplus/regress/bug_539328, avm2/bytearray_read_write_bytes (ruffle_matched, 4);
  avm2/all_classes/display/swf10, swf11, swf12, swf13, swf30 (output_mismatch, 5: repairs interim 3's loss). New, pass: regression/avm2_misc_rules.
- Losses: none expected.
