# Interim 7 expected ledger (grade against interim 6, code 4335a51eb, results b4112ff3d)

Run `51544458697`, code `da3470847`, graphics, full, images.

- **w3-minified-bitmaps** `250ef9a68` (with w3-high-residues items 2 to 5): 7 new rows, all pass, each with a passing image: regression/avm2_bitmap_paint_snap, avm2_tight_quadratics, avm2_minified_bitmap_{high,low},
  avm2_minified_bitmap_timeline_{high,low}, avm1_minified_bitmap_timeline_high. Image `from_shumway/acid/acid-large` fail to pass. `acid-bitmap-fill` stays pass on its new golden.
  Stay failing with more channels, both closer to FP32 LOW: `acid-blend` 1,107 to 8,851, `acid-color-0` 19,816 to 22,084. No trace row moves.
- **w3-avm2-3d-strokes** `06a6f0c45` (`action.c` and shared headers: include the no-graphics leg in FINAL): 5 new rows, all pass: regression/avm2_rotation3d, avm2_pen_rounding, avm2_thick_curve_paint, avm1_thick_stroke, avm2_pixel_dissolve_order;
  new images, pass: avm2_pen_rounding, avm2_thick_curve_paint, avm1_thick_stroke. `avm1/bitmap_data_thorough/pixelDissolve` mismatch to pass, and off the ignore list. No other move.
  Merged with the finer arcs of `250ef9a68` in `stroke_outline.h`: the hole images come out closer to Flash than in either report (avm1_thick_stroke 542, thick_curve_paint 2,592, thick_stroke_paint 582 channels over 64).
- **browser-text-and-pumps** `c837f7c86` (browser only): 2 new rows, pass: regression/avm1_textfield_scripted_edits_render (also an image, pass), avm1_loadvars_root_goto.
  `6f5746cb6` (native, both modes: `actionHasPendingLoadInits` is read by `swf_core.c` too): 1 new row, pass: regression/avm1_loadvars_root_goto_last_frame. 22 load rows run locally, none moves.
- **coordinator** `132f9da2a`: 6 new rows, pass: regression/avm1_textfield_restrict_empty_v{6,8,9,10}, avm1_textfield_delete_native_v{6,8}. The 15 gnash TextField rows stay ruffle_matched (fewer lines off). No other move.
- **w3-3d-queries** `da3470847`: 4 new rows, pass: regression/avm2_turned_query, avm2_hole_ties, avm2_turned_paint, avm2_curve_split; the last two also as new passing images. `avm2/displayobject_z` and `avm2/geom_transform` images stay pass, closer to Flash.

**Total expected:** 7 + 5 + 3 + 6 + 4 = 25 new rows, all pass; trace: `avm1/bitmap_data_thorough/pixelDissolve` mismatch to pass. Images: 7 + 3 + 1 + 2 = 13 new, all pass; `acid-large` fail to pass; 0 lost.
