# Interim 9 / FINAL expected ledger (grade against interim 8, code d1d5ee7ae)

- **browser-loaded-movies** `963ffaea2`: browser only (its report has the native proof). Moves nothing.
- **w3-attach-bitmap** `95cf7c04b` (both modes: `action.c`, `render_stub.c`): 2 new rows, pass, each with a passing image: regression/avm1_attach_bitmap_high, avm1_attach_bitmap_low. No existing trace row or image moves.
- **attached-clip onEnterFrame** `363f5cc96` (both modes): 1 new row, pass: regression/avm1_attached_one_frame_enterframe. The 14 other rows with `attachMovie` and `onEnterFrame` keep their status (`movieclip_library_state_values` stays rm; checked in graphics on the merged tree).
- **w3-low-curves** `4ac92a155` (graphics, LOW only): 2 new rows, pass, each with a passing image: regression/lowq_curve_probe, lowq_join_probe. Image `avm2/displayobject_mask` fail to pass. Tightened budgets that must still pass:
  regression/lowq_glyph_probe_df2, avm2_minified_bitmap_low. No other status move. Rows already failing that move away from a Flash image: graphics_simple_shapes 6 to 10 px, graphics_gradients 798 to 800, avm2_button_scroll_rect 2 to 3,
  bevel_full, bevel_outer and blur_size_grows (more pixels, less total colour error). `filters/color_matrix` 27 to 1 px off FP32 LOW; `acid-filter` stays as priced at interim 8.

**Totals expected:** 5,294 rows; graphics 5,064 pass + 147 rm + 83 failing; no-graphics 5,062 + 147 + 85. Images: 616 + 1 + 4 new = 621 pass, 129 fail.
