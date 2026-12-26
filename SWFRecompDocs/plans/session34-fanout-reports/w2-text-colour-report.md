# w2-text-colour: text takes the colours its transforms give it

## Verdicts

1. **Static text: fixed, exact.** Every way of drawing it that the probes hold (root, sprite, button, move, mask, cached, LAYER, loaded movie; AVM1 and AVM2; LOW and HIGH) matches Flash Player 32 to the pixel, except LAYER (off by 1 level, once 7), text in a script-tinted sprite at HIGH (off by 1), and "advanced" text (3).
2. **Two colours in one DefineText: fixed.** It failed in EVERY AVM1 movie, not only in `tints`: `tagDefineText` is called once per text record, and only the first call's colour was kept. AVM2 kept the colours but dropped the alpha of DefineText2.
3. **"Advanced" text: the light/dark choice is made on the colour after the transform.** Left: the known differences of its grey ramps, up to 18 levels at edges.
4. **Fields: fixed but for 8 to 12 px each.** Alpha (factor and offset) now reaches letters, ground and border. `avm1_edittext_placed_cxform` covered only RGB factors and offsets, in an embedded font. Left: where a letter touches the bottom border, Flash draws the letter over it, we do not (leads, 1).
5. **Found on the way and fixed:** AVM1 text with a filter was invisible at LOW; its alpha was applied before the filter instead of after; an AVM2 glow, shadow or bevel ignored its object's tint; the text fields of a loaded AVM2 movie were not drawn at all; a colour transform in an AVM2 button record did not reach the button's content; a text whose id is taken replaced the first definition (Flash keeps the first).
6. **Existing tests: 123 rows compared with clean master in the graphics build, 9 of them Gnash rows; none moved,** trace or picture. No-graphics: 10 rows, all pass.

**New files** (everything else is an edit):
- `ruffle-tests/tests/swfs/regression/avm1_text_cxform_low/`, `avm1_text_cxform_high/`, `avm2_text_cxform_low/`, `avm2_text_cxform_high/`: each `test.swf`, `test.toml`, `output.txt`, `output.expected.png`; `avm1_text_cxform_high/create_test_swf.py` writes all six movies.
- `ruffle-tests/tests/swfs/regression/avm1_text_cxform_child/`, `avm2_text_cxform_child/`: the same four files and `child.swf`.
- `SWFRecompDocs/plans/session34-fanout-reports/w2-text-colour/` (probes, sent with the interim report; not in the patch).

Edited outside the sources: `regression/README.md` (2 lines) and `ruffle-tests/render_canary_tests.txt` (6 lines). The patch holds both, and is made with `--binary` (it carries the SWFs and pictures).

## Before and after

Same box, graphics build, `origin/master` `6b6307ab5` against the patch. Goldens are Flash Player 32 pictures. For the first six rows the numbers are colour channels that differ by more than 0 / 2 / 20 levels.

| movie | master | patch |
|---|---|---|
| `avm1_text_cxform_low` | 179,033 / 166,006 / 144,796 | 15,340 / 2,675 / 624 |
| `avm1_text_cxform_high` | 179,676 / 165,367 / 142,971 | 17,698 / 3,213 / 684 |
| `avm2_text_cxform_low` | 95,294 / 58,668 / 39,728 | 18,578 / 2,833 / 742 |
| `avm2_text_cxform_high` | 93,765 / 60,308 / 40,808 | 21,029 / 3,205 / 684 |
| `avm1_text_cxform_child` | 113,857 / 95,155 / 77,358 | 3,321 / 3,201 / 2,758 |
| `avm2_text_cxform_child` | 121,009 / 120,673 / 107,238 | 3,321 / 3,201 / 2,758 |
| `tints` (wave 1), px that differ | 1,942, by up to 254 | 2, by 1 |
| `later_text` (wave 1), px that differ | 582, by up to 116 | 0 |
| `later_glow_text` (wave 1), px that differ | 711, by up to 116 | 129, by 1 |
| `avm1_edittext_placed_cxform`, `avm1_edittext_placed_cxform_script` | pass | pass, same picture |
| `avm1_advanced_text`, `avm2_advanced_text` | 3,293 and 3,174 channels off, pass | same picture |

What the patched fixtures still miss: most channels are off by 1 (filter rows, and the device-font box under an alpha in AVM2). More than 2 levels: "advanced" text and the border px of the fields. In the two `child` movies most of it is one text of the parent whose tag gives bounds of 50 px while its letters run further: Flash shows only the part inside. That is a flaw of the probe, or a rule we lack (leads, 2).

## Checks

- **Regression suite:** not run whole (the rules forbid it). I ran 114 existing rows in three lists (regression, `visual`, `avm1`, `avm2`, `from_shumway`), chosen for text, fields, buttons, filters, groups, `BitmapData.draw`, loaded movies and colour transforms: trace verdict, picture verdict and picture md5 are the same on both sides for all 114. About 25 of them ran before the last source edit (the AVM2 filter colours); two of those are AVM2 rows, and neither has a filter. Rows that already fail their picture on master (for example `acid-color-0`, `visual/filters/glow`) fail with the same md5.
- **Gnash:** `Color-v5/v6/v8`, `ColorTransform-v8`, `Transform-v8`, `TextField-v8`, `MovieClip-v8`, `DefineTextTest`, `TextFieldTest`: same verdicts. They matter because a script's percentage now keeps its fraction (55.078125 % is 141/256, not 140; from the captures).
- **Canary:** `render_canary.py` itself was not run; the md5 comparison above is the same test on a chosen list. Six new lines are at the end of its list.
- **No-graphics:** four of the new movies and six existing rows pass their traces.
- **Browser:** there is no `emcc` here, so **no browser build was made and no page was looked at**. I ran `gcc -fsyntax-only` with `__EMSCRIPTEN__`, `USE_WEBGPU`, `HIGH_SCAN` 0 and 2 and stub Emscripten headers over the six changed runtime files that draw or place text: the only errors are the stub headers' own, the same on master and patch. `gcc -E` shows the new text code is compiled into the browser build. The LOW letter blending (`render_webgpu_text_paint`) has no effect there: it acts on the LOW path only. The browser's picture of these movies is unchecked.

## What changed

- `tag.c`: `text_run_cxform` composes a record's own colour with the placement's transform; `draw_static_text` is now the one path for both callers (`render_single_object`, `render_display_list`). Alpha of a filtered text goes to the composite (`root_filtered_leaf_split`), as it did for shapes.
- `ng_shared.c`, `tag.h`: each text record keeps its colour slot.
- `action.c`: field colours in whole levels with alpha (`tf_cx_*`); device-font fields take no transform in AVM1, as in Flash; `BitmapData.draw` uses the record colours.
- `avm2_display.c`, `avm2_text.c`, `avm2_bitmap.c`: the same for AVM2; button records; filter colours; fields of loaded movies.
- `render_webgpu.c`: LOW letters and field boxes blend as Flash cuts them; `lowq_scan_glyphs` moves the letter origin into the filter's frame (this was the invisible text).
- Recompiler: `swf.cpp` and `abc_timeline.cpp` skip a DefineText whose id is taken; `abc_timeline.cpp` keeps DefineText2 alpha and button-record transforms.

**Siblings:** `w2-group-alpha` may touch the callers of `lga_split_entry` in `tag.c` and the filter function `avm2_render_filtered_in_surface`; `w2-browser-text` may touch code near `over_draw` and `lowq_scan_glyphs` in `render_webgpu.c`. My edits there are a few lines each.

## EXPECTED-FLIP LEDGER

| test | trace | picture |
|---|---|---|
| the six `regression/avm{1,2}_text_cxform_{low,high,child}` | new, PASS in both modes | new, PASS (graphics) |
| every other row | no change expected | no verdict change expected |

Pictures may move, in Flash's direction, for rows I did not run that hold a tinted or faded static text, a faded field, a DefineText of several colours, or a tinted AVM2 object with a filter. A pass that turns to fail is a regression.

**Grading:** `categories=full` (recompiler and AVM2 changes), graphics and no-graphics (`tag.c`, `ng_shared.c`, `action.c` are shared).

## Not finished

| what | how to finish |
|---|---|
| browser check | build `avm1_text_cxform_high` and `avm2_text_cxform_high` for the web and compare with their goldens |
| field letters at the border | lead 1; the four stage fixtures' "past 20" budgets then drop to about 0 |

## New unclaimed leads

1. **A field's letters are cut one px too early at the bottom.** Flash draws them over the border's bottom row; 8 px (LOW) or 12 px (HIGH) per field in the probes, with no transform too. AVM2 at LOW also misses the border's bottom right corner px.
2. **Flash shows a DefineText only inside the bounds its tag gives** (seen once, in the `child` movies' parent text). It may be only its redraw region. One probe with too small bounds, drawn in frame 1 and again later, would tell.
3. **Duplicate ids:** only DefineText keeps the first definition now. Ruffle does so for every character. No capture for other tags.
4. **AVM2 button records:** blend mode and filters of a record are still ignored (read in the code, not measured).
5. **AVM2 device-font field with alpha:** its box is off by 1 level; Flash rounds the group differently.
6. **LAYER on tinted text:** up to 7 levels at a few px in the last column, where the glow of the row below reaches in.

## LOCAL ORACLE REQUESTS

None.
