**AVM1 text: antiAliasType at run time, small "advanced" glyphs, turned fields, text as a mask (IMPLEMENTATION, pixels).**

1. **`antiAliasType` set at run time does nothing in AVM1.** Flash draws such a field as "advanced", at the stage's place (`w3-draw-text-report.md`, lead 1). Carry the property into `tf_glyph_csm_advanced` (`tag.c`), with `thickness`, `sharpness` and `gridFitType` if Flash uses them.
2. **The edge ramp of "advanced" glyphs at small sizes** (lead 2 there): a steeper ramp halves the error at 14 px, one size cannot settle it. Make a probe with several sizes (8 to 40 px) in both VMs.
3. **`regression/avm1_edittext_rotated_*`:** 161 to 259 px left, mostly one sixteenth, in turned AVM1 fields and their borders. Turned AVM2 text is exact, so look at the AVM1 field's matrix or pen (`w1-high-text-report.md`, leads). `w4-scene-subpixels` changes the borders: merge master once its second delivery has landed.
4. **Text as a mask at HIGH:** `hqm_tris` samples the triangles of a glyph; its outline through `hqs_glyph_run` would give the pixels of drawn text (same leads). Captures: `pre-launch-oracles/high_masks/`.
5. **LOW text at fractions of a pixel** (same leads, first item): try single-precision scaling and a tie without tolerance.
Push the probes of items 1 and 2 with an interim report in your first hour ("LOCAL ORACLE REQUESTS"); the answers come to `wave-5-captures/w5-text-runtime/`.
Siblings: `w2-definefont4` (cff `TextLine`s in `avm2_text.c`, do not edit), `w4-scene-subpixels` (field borders).
