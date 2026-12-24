**LOW: about 45 wrong pixels shared by a dozen blend rows, and LOW text (IMPLEMENTATION).**

1. `visual/blend_modes/{add, darken, difference, hardlight, invert, lighten, multiply, overlay, screen, subtract}` all draw one scene, and each misses its budget by 46 to 126 channels: about 42 to 49 px off FP32 per row (`w3-low-curves-report.md`, table; `hardlight` 1,389 with 1-level differences). The pictures are nearly the same scene, so the same few pixels are
   wrong in every row. Map them (position, our colour, Flash's), name the object and the edge, and find the one or two rules. All ten goldens are FP32 LOW
   exactly (checked 2026-12-24: `pre-launch-oracles/win-vs-lnx/RESULTS.txt`; Windows differs from Linux by one level on part of `hardlight` and `overlay`, inside their tolerance), so grade against the golden.
   Then the rounding of blending on bitmap colours (1 to 2 levels) where it counts against a budget. `visual/blend_modes/{erase_no_layer, alpha_no_layer, layer_erase, layer_alpha}` and `regression/avm2_layer_group_{alpha,erase}` share the scene too; those need the `--screen` captures named in `session30-fanout-reports/`. Expected: up to 10 rows.
2. Masks and backgrounds: `visual/simple_shapes/masks` and `masks_equal_clipdepth` (111 px off FP32), `from_shumway/MaskTest` (16), `avm2/displayobject_opaque_background` (18), `from_shumway/doubleAndRegister` (99), `avm2/symbol_class_conflict`. `symbol_class_conflict`'s golden is FP32. The goldens of the others are NOT, and Windows and Linux agree on them (0 to 21 channels apart): grade them against `win-vs-lnx/*.lnx.png`; the coordinator
   swaps those goldens through `flash_fixes`.
3. LOW text in AVM2 fields: `pre-launch-oracles/low_avm2_text.low.lnx.png` (flat, at a fraction of a pixel, scaled, rotated). AVM2 text, static text and scaled or rotated fields still draw triangles at LOW; the path rasteriser with whole-px points (rule 4 of `session31-fanout-reports/w3-low-residues-report.md`) should hold for them.
   Implement it, make the capture a fixture, and price every text row that moves.
4. `avm2/graphics_gradients` (one level of ramp rounding) and `from_shumway/acid/acid-gradient-2` (473 px off FP32), if time allows.

Gate: every LOW comparison (255 tests), 0 pass to fail against a Flash golden, HIGH byte-identical. Siblings: `w1-lowq-curves` owns the curve walk, `w1-lowq-caps` the caps and joins. If a pixel of yours is a curve or a cap, say so and leave it.
