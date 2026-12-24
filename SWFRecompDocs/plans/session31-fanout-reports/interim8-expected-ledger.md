# Interim 8 / FINAL expected ledger (grade against interim 7, code da3470847)

- **w3-low-residues** `25c40b654` (recompiler changed): no trace row moves. Images fail to pass, 12: avm2/graphics_bad_direct_commands, from_gnash/misc-ming.all/morph_test1 frame2 to frame6, visual/cache_as_bitmap/nested_rotation,
  visual/drawing_api/cursor, visual/drawing_api/drawing_order, visual/opaque_background, visual/simple_shapes/gradients/reflect, visual/simple_shapes/gradients/repeat. None pass to fail.
  30 rows, all failing already, move away from expected images that are not Flash's (table in the report). Priced against FP32 LOW:

  | row the worker could not price | px more than 2 levels off FP32 LOW, scan off to on | its golden is off by |
  |---|---|---|
  | MaskTest | 176 to 34 | 187 |
  | doubleAndRegister | 267 to 115 | 386 |
  | acid-text | 2,965 to 2,965 | 3,783 |
  | acid-blend | 9,462 to 9,353 | 25,996 |
  | acid-gradient | 358 to 358 | 10,151 |
  | acid-gradient-2 | 156 to 21 | 2,839 |
  | acid-color-0 | 3,812 to 3,673 | 28,393 |
  | **acid-filter** | **60 to 100: away from Flash** | 0 (its golden is the FP32 capture) |

  Accepted losses, both on rows that already fail: `acid-filter` 60 to 100 px and `filters/color_matrix` 17 to 27 px, on curves (the fitted rule 5).
- **w3-bitmap-objects** `19bf231ed` (`render_stub.c` too: both modes): 2 new rows, pass, each with a passing image: regression/avm2_bitmap_objects_high, avm2_bitmap_objects_low. Image `from_gnash/misc-ming.all/BeginBitmapFill` fail to pass.
  `acid-image` stays failing (461 to 277). No other status move.
