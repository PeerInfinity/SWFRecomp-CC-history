# Interim 7 expected ledger (grade against interim 6, code 4335a51eb, results b4112ff3d)

- **w3-minified-bitmaps** `250ef9a68` (with w3-high-residues items 2 to 5): 7 new rows, all pass, each with a passing image: regression/avm2_bitmap_paint_snap, avm2_tight_quadratics, avm2_minified_bitmap_{high,low},
  avm2_minified_bitmap_timeline_{high,low}, avm1_minified_bitmap_timeline_high. Image `from_shumway/acid/acid-large` fail to pass. `acid-bitmap-fill` stays pass on its new golden.
  Stay failing with more channels, both closer to FP32 LOW: `acid-blend` 1,107 to 8,851, `acid-color-0` 19,816 to 22,084. No trace row moves.
