**Small AVM2 rows (`ruffle_matched`, 1 to 15 lines) and two Flash-exact shape reads (IMPLEMENTATION).**

1. `swf/define_shape_style_count/swf1` and `swf2`, image `output.fp32`: 2,800 channels wrong each, and the golden is FP32 pixel for pixel (captured 2026-12-24, `pre-launch-oracles/`). The test asks how `DefineShape` / `DefineShape2` read a style count of 0xFF in SWF 1 and 2. A tag-reader rule in the recompiler (`SWFRecomp/src/swf.cpp`).
   Their `fp2` images are Flash Player 2: not a target. Expected: 2 images.
2. `avm2/blend_transform` (1 line, golden = FP32): `getPixel` gives 0x6c where Flash gives 0x6d. A rounding rule of blending with a colour transform; find the formula with the captures of the blend rows before you fit it.
3. `from_shumway/acid/acid-text-x` (1 line, golden = FP32): `session31-fanout-reports/w2-avm2-text-report.md` item 4 and the refuted readings in `w2-local-oracles/VERDICTS.md`. Its image fails too (591 channels).
4. `avm2/dictionary_weak_keys` (1 line, golden = FP32): when a weak key disappears. Flash's collector is incremental, so first say what rule the one line needs, and whether our collector can keep it between ticks (never collect inside a method).
5. `avm2/primitive_bound_methods` (1 line) and `avm2/coerce_to_primitive_side_effects_with_nulls` (4 lines): priced L in s31. Attack the price: is there a small rule that is right in general? If not, one paragraph each and move on.
6. `avm2/array_sort_swf10_64bit`: its twin `_32bit` has the same SWF and another golden; FP32 is 64-bit. The register names the completion: the `_32bit` golden swapped to FP32's output plus our measured 64-bit atom model. Re-derive the numbers, and deliver the change with the FP32 capture you need as a request, so that both rows can pass.
7. `avm2/simplebutton_childevents_script_order` (one moved line): one recording gives no rule. Build three or four SWFs with the button states placed in different orders over three frames (edit the tags of the test's own SWF) and put them under LOCAL ORACLE REQUESTS.

Gate: `categories=full` changes. AVM2 blend, dictionary, array-sort, button and text rows plus every shape row of `swf/` and `visual/`; both modes where shared code moves.
