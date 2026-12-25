# w3-draw-text: `BitmapData.draw` of text, and the quality of AVM1's `draw`

**Final.** Base: `origin/master` `fb871270`, already merged into the branch. Patch: `w3-draw-text.patch`.

## Verdicts

Compared with the two Flash Player 32 captures (`wave-3-captures/draw_text/`), 161 cells per movie besides the "advanced" ones:

| | cells exact, clean master | cells exact, patch | wrong px, clean master | wrong px, patch |
|---|---|---|---|---|
| AVM2 LOW | 4 of 79 | **79 of 79** | 4884 | 0 |
| AVM2 HIGH | 7 of 79 | **78 of 79** | 9830 | 1 |
| AVM2 MEDIUM | 0 of 3 | **3 of 3** | 271 | 0 |
| AVM1 LOW | 0 of 79 | **79 of 79** | 7329 | 0 |
| AVM1 HIGH | 0 of 79 | **67 of 79** | 11063 | 14 |
| AVM1 MEDIUM | 0 of 3 | **1 of 3** | 345 | 2 |

1. **AVM2 `draw` of embedded text: done, matches Flash** except one px. Device fonts, and builds without a renderer, keep the plain rasteriser.
2. **AVM1 `draw` follows `_quality`: done.** Shapes, drawings and text go through the same scan. The 16 px left are one sub-pixel each.
3. **AVM1 does draw embedded field text in Flash**, so that part stays in. No corpus row draws one.
4. **The place-dependent edge at HIGH was already closed on clean master**: x = 2.3 and x = 202.3 give the same pixels, in Flash too.
5. **`regression/avm1_draw_blend_modes`, which landed failing, now passes in both modes** (91 -> 125 of 125 lines).
6. **"Advanced" fields are not exact.** AVM2 now has the right place, with levels up to 48 off. AVM1 does not draw them as advanced at all (leads 1 and 2).

No row gets worse in either mode.

## New files

- `ruffle-tests/tests/swfs/regression/avm1_draw_text/`: `test.swf`, `test.toml`, `output.txt`, `output.expected.png`
- `ruffle-tests/tests/swfs/regression/avm2_draw_text/`: the same four, and `create_test_swf.py`, which makes both movies and both goldens
- `SWFRecompDocs/plans/session33-fanout-reports/w3-draw-text/avm1_draw_text_trace.swf` and `avm2_draw_text_trace.swf`: the two captured movies (not in the patch)

**Not in the patch, take it from the branch:** the new line in `ruffle-tests/tests/swfs/regression/README.md`.

## For the coordinator

- Grade with **`categories=full`** and add a **no-graphics** leg: the patch changes the AVM2 runtime and code that no-graphics uses.
- The recompiler does not change.

## What Flash does

- **The translation of `draw()`'s matrix is cut toward zero** to the grid of the quality: a whole px at LOW, 1/2 at MEDIUM, 1/4 at HIGH. Paint moves with it. The children's own offsets are added after that. This replaces the "paint shift" at LOW.
- **MEDIUM is a 2 x 2 grid.** Strokes at MEDIUM still use the 4 x 4 grid, because no capture has one.
- **At HIGH a glyph's pen is placed in single precision**: 195 x 0.3 is just above 58.5 and rounds up.
- **AVM1's `draw` steps edges in 16.16 fixed point**, cut toward zero, and an exact half goes up. AVM2's `draw` steps in float. The same outlines differ by up to 13 px a cell in Flash itself.
- **This is not true of the stage.** Tried there, fixed point breaks `regression/lowq_flat_probe` (0 -> 2424 px), `lowq_curve_probe` (0 -> 204) and gnash's `morph_test1` (0 -> 27). It is therefore switched on only around AVM1's `draw`.
- **A colour drawn by AVM1 is stored as `c * (a + 1) >> 8`**, and ALPHA and ERASE blend when the source is a clip.
- **`beginFill`'s alpha is cut from a more exact product**: 99.60784 % is 253, not 254. Every whole percentage gives the same byte as before. This one also reaches the stage.
- **AVM2's `draw` puts "advanced" glyphs (1/2, -1/2) px from where the stage does.** AVM1's keeps the stage's place.

## The two fixtures

Each movie draws every cell into one bitmap and shows it. The golden picture is put together from Flash's `getPixel32` traces, at tolerance 0. The fixture movies themselves have not run in Flash; only the trace movies have.

Pictures and not traces, because a build without the scan cannot give these pixels, so a trace golden would fail in no-graphics.

Left out (the `SKIP` list in `create_test_swf.py`):
- all "advanced" cells;
- AVM1 at HIGH: the turned field, and `F` and `S` at scale 1.5 and turned by the matrix;
- AVM1 at MEDIUM: `F` and `S`;
- AVM2 at HIGH: `S` turned by the matrix.

## Before and after (clean `fb871270` against the patch, same box)

A number after "picture" is the count of outliers.

| row | graphics before | graphics after | no-graphics before | after |
|---|---|---|---|---|
| `avm1/bitmap_data_draw_cliprect` | pass 13/13 | pass 13/13 | pass 13/13 | pass 13/13 |
| `avm1/bitmap_data_draw_return_value` | pass 9/9 | pass 9/9 | pass 9/9 | pass 9/9 |
| `avm1/bitmap_data_draw_string_target` | pass 40/40 | pass 40/40 | pass 40/40 | pass 40/40 |
| `avm2/away3d_advanced_shallow_water_demo` | pass 0/0; picture fail 3082 | pass 0/0; picture fail 2547 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_applyfilter_blur` | pass 0/0; picture fail 26365 | pass 0/0; picture fail 26365 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_applyfilter_colormatrix` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw` | pass 0/0; picture pass 48 | pass 0/0; picture pass 48 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_alpha_erase` | pass 8/8; picture pass 0 | pass 8/8; picture pass 0 | pass 8/8 | pass 8/8 |
| `avm2/bitmapdata_draw_cab_quality` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_colortransform` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_cpu_overwrite_gpu` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_filters` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_masks` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_rotation` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_self_via_graphic` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_draw_stage` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `avm2/bitmapdata_drawwithquality` | pass 0/0; picture pass 2034; picture pass 1704 | pass 0/0; picture pass 2034; picture pass 1704 | pass 0/0 | pass 0/0 |
| `from_gnash/misc-ming.all/BitmapDataDraw` | pass 56/56 | pass 56/56 | pass 56/56 | pass 56/56 |
| `from_gnash/misc-ming.all/GradientFillTest` | pass 278/278; picture ignored 35; picture pass 35 | pass 278/278; picture ignored 35; picture pass 35 | pass 278/278 | pass 278/278 |
| `from_shumway/acid/acid-bitmap-draw_quality_high` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `from_shumway/acid/acid-bitmap-draw_quality_low` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `from_shumway/acid/acid-bitmapData-draw` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |
| `regression/avm1_bitmapdata_draw_child_color` | pass 5/5 | pass 5/5 | pass 5/5 | pass 5/5 |
| `regression/avm1_bitmapdata_draw_edittext` | pass 3/3 | pass 3/3 | pass 3/3 | pass 3/3 |
| `regression/avm1_bitmapdata_draw_text_glyph_cx` | pass 4/4 | pass 4/4 | pass 4/4 | pass 4/4 |
| `regression/avm1_draw_blend_modes` | output_mismatch 91/125 | pass 125/125 | output_mismatch 91/125 | pass 125/125 |
| `regression/avm1_draw_text` | pass 1/1; picture fail 48513 | pass 1/1; picture pass 0 | pass 1/1 | pass 1/1 |
| `regression/avm2_bitmapdata_draw_edittext_box` | pass 5/5 | pass 5/5 | pass 5/5 | pass 5/5 |
| `regression/avm2_bitmapdata_draw_filtered` | pass 13/13 | pass 13/13 | pass 13/13 | pass 13/13 |
| `regression/avm2_bitmapdata_draw_text_glyph_cx` | pass 16/16 | pass 16/16 | pass 16/16 | pass 16/16 |
| `regression/avm2_bitmapdata_draw_textfield` | pass 5/5 | pass 5/5 | pass 5/5 | pass 5/5 |
| `regression/avm2_child_shapes_low` | pass 2/2; picture pass 117 | pass 2/2; picture pass 117 | pass 2/2 | pass 2/2 |
| `regression/avm2_draw_blurred_brush` | pass 1/1; picture pass 0 | pass 1/1; picture pass 0 | pass 1/1 | pass 1/1 |
| `regression/avm2_draw_text` | pass 1/1; picture fail 44574 | pass 1/1; picture pass 0 | pass 1/1 | pass 1/1 |
| `regression/avm2_draw_translucent_gradient` | pass 25/25; picture pass 0 | pass 25/25; picture pass 0 | pass 25/25 | pass 25/25 |
| `regression/avm2_draw_triangles_bounds` | pass 9/9 | pass 9/9 | pass 9/9 | pass 9/9 |
| `regression/avm2_parent_child_static_text` | pass 12/12 | pass 12/12 | pass 12/12 | pass 12/12 |
| `regression/avm2_static_text` | pass 6/6 | pass 6/6 | pass 6/6 | pass 6/6 |
| `regression/avm2_timeline_text` | pass 4/4 | pass 4/4 | pass 4/4 | pass 4/4 |
| `visual/static_text_offstage` | pass 0/0; picture pass 0 | pass 0/0; picture pass 0 | pass 0/0 | pass 0/0 |

All 159 rows that call `draw`, or use its code, ran in both modes:
- graphics: 155 identical; the other 4 are in the ledger below;
- no-graphics: 158 identical; the other is `avm1_draw_blend_modes`.

Five of them fail, with the same lines on clean master: the four `regression/avm*_translucent_bitmap_*` (12 lines each, left for the second delivery of `w3-fill-paints`) and `regression/avm2_gradient_focal_steps` (1 line of 161).

**Canary:** 93 text, layer, stroke, morph and blend rows, graphics. All traces pass. 77 have every picture passing or no picture; the other 16 give the same result as clean master. The full canary was not run.

## Rows that draw text into a bitmap

Found by logging the calls. All keep their result in both modes.

| kind | rows |
|---|---|
| field | `avm2/bitmapdata_draw_cpu_overwrite_gpu`, `regression/avm2_bitmapdata_draw_text_glyph_cx`, `regression/avm2_bitmapdata_draw_textfield`, `regression/avm2_timeline_text` |
| static | `avm2/away3d_advanced_shallow_water_demo`, `regression/avm2_child_shapes_low`, `regression/avm2_parent_child_static_text`, `regression/avm2_static_text`, `visual/static_text_offstage` (AVM1) |
| device font | `avm2/bitmapdata_applyfilter_blur`, `avm2/bitmapdata_applyfilter_colormatrix`, `avm2/bitmapdata_draw`, `avm2/bitmapdata_drawwithquality` |

## EXPECTED-FLIP LEDGER

| row | trace | picture (graphics) |
|---|---|---|
| `regression/avm1_draw_blend_modes` | fail -> **pass**, both modes | none |
| `regression/avm1_draw_text` | new, pass, both modes | new, **pass**, 0 outliers |
| `regression/avm2_draw_text` | new, pass, both modes | new, **pass**, 0 outliers |
| `avm2/away3d_advanced_shallow_water_demo` | no change | fail -> fail, 3082 -> 2547 outliers |

Nothing else should move, on either axis. The away3d golden is Ruffle's antialiased text at LOW; what Flash draws there is unverified.

## Browser arms

`action.c`'s browser arm builds and passes `avm1_bitmapdata_draw_edittext`. The `tag.c` arm fails to link in that harness on clean master as well, so it is not checked. A browser build at LOW now scans text in `draw()`; one at HIGH has no scan and keeps the plain rasteriser, but its matrix is cut as well. No browser was run.

## New unclaimed leads

1. **AVM1: `antiAliasType` set at run time does nothing.** Flash draws such a field as "advanced", at the stage's place. Next: carry the property into `tf_glyph_csm_advanced` (`tag.c`).
2. **The edge ramp of "advanced" glyphs at small sizes.** At 14 px, without alignment zones, a steeper ramp (165 + 340 d) halves the error against `lqa_level`'s 153 + 270 d. One size cannot settle it; needs a capture at several sizes.
3. **The last 16 px of AVM1.** Near-ties on curves; rounding the curve step instead of cutting it fixes the turned field and breaks others. Next: a probe with single curves.
4. **SWF 5 on the stage may be the fixed-point raster.** `lqs_add` sends a half up in SWF 5 only, and gnash's `place_object_test` (SWF 5) also passes with fixed point. Its picture is a known failure at tolerance 50, so this is weak evidence.
5. **MEDIUM on the stage** may need the 2 x 2 grid as well. No capture.
6. **AVM1 `draw` of a `beginBitmapFill` shape** paints it as a solid colour.
7. **The stage's `hqs_glyph_run`** places the pen in double precision, with a tolerance of 1/2048. The single-precision rule found here probably holds there too; not tried.

## LOCAL ORACLE REQUESTS

None needed for this patch. If there is time: run `regression/avm1_draw_text` and `regression/avm2_draw_text` as pictures (HIGH, 640 px wide), to confirm the goldens as a whole.
