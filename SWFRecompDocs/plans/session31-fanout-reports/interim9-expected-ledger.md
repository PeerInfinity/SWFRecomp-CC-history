# Interim 9 / FINAL expected ledger (grade against interim 8, code d1d5ee7ae)

- **browser-loaded-movies** `963ffaea2`: browser only (its report has the native proof). Moves nothing.
- **w3-attach-bitmap** `95cf7c04b` (both modes: `action.c`, `render_stub.c`): 2 new rows, pass, each with a passing image: regression/avm1_attach_bitmap_high, avm1_attach_bitmap_low. No existing trace row or image moves.
- **attached-clip onEnterFrame** `363f5cc96` (both modes): 1 new row, pass: regression/avm1_attached_one_frame_enterframe. The 14 other rows with `attachMovie` and `onEnterFrame` keep their status (`movieclip_library_state_values` stays rm; checked in graphics on the merged tree).
