**SIXTH DELIVERY, final.** Apply `w2-definefont4-6.patch` with `git apply --binary` **on top of the fifth** (`w2-definefont4-5.patch`); checked on master `40b8be441` plus the fifth.

# w2-definefont4: the curves of `cff` text on a surface with an alpha

Status: final.

## Verdicts

1. **The capture does not confirm my bounds, so this is a fix and a fixture.** `textline_cff_steps` goes from 20,505 channels off by more than 2 levels (max 37) to 1,124 (max 5).
2. **There are seven curves, not five,** and they change at round tenths of the brightness of the premultiplied ink. `c` is the coverage.

   | brightness | alpha | before |
   |---|---|---|
   | under .1 | `1 - (1 - c)^(1/1.8)` | same curve |
   | .1 to .3 | `1 - (1 - c)^(1/1.6)` | same curve |
   | .3 to .5 | `1 - (1 - c)^(1/1.1)` | same curve |
   | .5 to .6 | `c^(1/1.1)` | new |
   | .6 to .7 | `c^(1/1.22)` | same curve |
   | .7 to .8 | `c^(1/1.36)` | new |
   | .8 and up | `c^(1/1.525)` | same curve |

3. **It goes by a brightness, but not quite by mine:** `.3 r + .6 g + .1 b`, not `.299 / .587 / .114`. Full red, green and blue sit exactly on the bounds .3, .6 and .1 and belong to the upper curve.
4. **The rule is exact on this capture:** with one coverage per pixel, it gives Flash's value on black for all 112 inks at every pixel. What is left in our picture comes from our coverage (curve flattening) and from the shared colour slots described in the fifth delivery.

## Before landing

- Only `cff_curve` in `cff_raster.h` changes in the code. Only `cff` TextLines on a surface with an alpha reach it.
- Grade as an AVM2 runtime change, together with the fifth: `categories=full`, graphics, `images=true`, plus no-graphics.

## New files

- `ruffle-tests/tests/swfs/regression/avm2_textline_cff_steps/{create_test_swf.py,output.expected.png,output.txt,test.swf,test.toml}`, also in `render_canary_tests.txt` and in the suite's README. The golden is Flash's picture; the movie has the md5 of the request.

## Before and after

Same box, `--mode=graphics --recompile`; before is `40b8be441` plus the fifth delivery. No shared row moves.

| row | trace before | trace after | picture before (channels) | picture after |
|---|---|---|---|---|
| `visual/definefont4` | pass | pass | fail, 21 (limit 0) | fail, 21 (limit 0) |
| `avm2/font_enumeratefonts` | pass | pass | none | none |
| `avm2/textblock_createline_errors` | pass | pass | none | none |
| `avm2/textblock_createline_fte` | pass | pass | none | none |
| `avm2/textblock_line_changes` | pass | pass | none | none |
| `avm2/textblock_properties` | pass | pass | none | none |
| `avm2/textblock_recreate_text_line_width` | pass | pass | none | none |
| `avm2/textblock_recreateline` | pass | pass | none | none |
| `avm2/textblock_releaselines` | pass | pass | none | none |
| `avm2/textline_atom_index_at_char_index` | pass | pass | none | none |
| `avm2/textline_has_tabs` | pass | pass | none | none |
| `avm2/textline_inapplicable_properties` | pass | pass | none | none |
| `avm2/textline_metrics` | pass | pass | none | none |
| `avm2/textline_name` | pass | pass | none | none |
| `avm2/textline_raw_text_length` | pass | pass | none | none |
| `avm2/textline_splitting_basic` | pass | pass | none | none |
| `avm2/textline_throwerror` | pass | pass | none | none |
| `avm2/textline_validity` | pass | pass | none | none |
| `regression/avm1_bitmapdata_draw_edittext` | pass | pass | none | none |
| `regression/avm1_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm1_draw_text` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `regression/avm1_edittext_rotated_glyphs` | pass | pass | pass, 0 (limit 24) | pass, 0 (limit 24) |
| `regression/avm1_edittext_scaled_glyphs` | pass | pass | pass, 3 (limit 9) | pass, 3 (limit 9) |
| `regression/avm2_bitmapdata_draw_edittext_box` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_textfield` | pass | pass | none | none |
| `regression/avm2_draw_text` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `regression/avm2_text_high` | pass | pass | pass, 3,687 (limit 4,136) | pass, 3,687 (limit 4,136) |
| `regression/avm2_textline_cff_color` | pass | pass | pass, 1,074 (limit 1,074) | pass, 1,074 (limit 1,074) |
| `regression/avm2_textline_cff_layer` | pass | pass | pass, 379 (limit 379) | pass, 379 (limit 379) |
| `regression/avm2_textline_normal` | pass | pass | pass, 450 (limit 450) | pass, 450 (limit 450) |
| `regression/avm2_textline_normal_high` | pass | pass | pass, 1,404 (limit 1,404) | pass, 1,404 (limit 1,404) |
| `regression/avm2_textline_recreate_reset` | pass | pass | none | none |
| `regression/avm2_textline_shaping` | pass | pass | pass, 367 (limit 367) | pass, 367 (limit 367) |
| `regression/lowq_avm2_text` | pass | pass | pass, 24 (limit 24) | pass, 24 (limit 24) |
| `regression/lowq_glyph_probe_df2` | pass | pass | pass, 4,767 (limit 4,800) | pass, 4,767 (limit 4,800) |
| `regression/lowq_glyph_probe_df3` | pass | pass | pass, 84 (limit 100) | pass, 84 (limit 100) |
| `regression/lowq_static_text` | pass | pass | pass, 6,195 (limit 6,195) | pass, 6,195 (limit 6,195) |
| `text/auto_size/height` | pass | pass | pass, 3 (limit 3) | pass, 3 (limit 3) |
| `text/auto_size/return` | pass | pass | pass, 12 (limit 18) | pass, 12 (limit 18) |
| `text/auto_size/width` | pass | pass | pass, 18 (limit 18) | pass, 18 (limit 18) |
| `text/br_at_start` | pass | pass | pass, 0 (limit 8) | pass, 0 (limit 8) |
| `text/html_entity_parsing` | pass | pass | none | none |
| `text/html_entity_whitespace` | pass | pass | none | none |
| `text/links_in_scrolled_text` | pass | pass | none | none |
| `text/style_changes_in_html` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `text/text_caret_placement_align` | pass | pass | none | none |
| `text/text_caret_placement_leading` | pass | pass | none | none |
| `text/text_caret_placement_scroll` | pass | pass | none | none |
| `text/text_caret_placement_translated_bounds` | pass | pass | none | none |
| `visual/edittext/edittext_justify` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `visual/fonts/device-font` | pass | pass | fail, 3,720 (limit 3) | fail, 3,720 (limit 3) |
| `regression/avm2_textline_cff_steps` | new | pass | 20,505 over (measured by hand) | pass, 1,124 (limit 1,124, tolerance 2) |

**No-graphics, after only:** all 19 pass: `avm2/textline_metrics`, `avm2/textblock_recreate_text_line_width`, `avm2/textline_atom_index_at_char_index`, `avm2/textline_splitting_basic`, `avm2/textline_validity`, `avm2/textblock_createline_fte`, `avm2/bitmapdata_draw`, `visual/definefont4`, `regression/avm2_textline_recreate_reset`, `regression/avm2_bitmapdata_draw_textfield`, `regression/avm2_bitmapdata_draw_text_glyph_cx`, `regression/avm2_textline_shaping`, `regression/avm2_textline_normal`, `regression/avm2_textline_normal_high`, `regression/avm2_textline_cff_color`, `regression/avm2_textline_cff_layer`, `regression/avm2_textline_cff_steps`, `regression/avm1_draw_text`, `regression/avm2_draw_text`.

**Not run:** the render canary, the whole `regression` suite and the browser build.

## EXPECTED-FLIP LEDGER

| row | trace | pixels |
|---|---|---|
| `regression/avm2_textline_cff_steps` | new, pass | new, pass at its budget |

Nothing else should move on either axis against the fifth.

## Unfinished

- Coloured ink with an alpha is chosen by its premultiplied brightness. Only one such ink is captured (red at alpha .5, in `textline_shaping`), and it fits.
- The other items of the fifth delivery's list stand, except the bounds, which are now known.

## New unclaimed leads

None.

## LOCAL ORACLE REQUESTS

None. The fifth delivery's request is answered.

---

# The fifth delivery, as handed in (its curve table, verdict 5 and oracle request are superseded)

**FIFTH DELIVERY, final.** Apply `w2-definefont4-5.patch` to master `b0b826f6c` with `git apply --binary`. The fourth delivery is on master (`8db0a63b1`); this patch is only what comes on top.


Status: final. The slot is finished.

## Verdicts

1. **The capture `textline_cff_layer` showed one difference, and it is fixed:** 43,403 to 11,309 channels off, 24,332 to 379 of them by more than 2 levels. What is left is mostly one level, on curves, as in the other captures.
2. **The rule:** a transparent BitmapData, a LAYER, a filter and `cacheAsBitmap` all look the same in Flash. There the coverage `c` becomes an alpha through one of five fixed curves, chosen by the luminance of the ink. My interpolated curve was wrong.

   | ink | luminance | alpha |
   |---|---|---|
   | black | 0 | `1 - (1 - c)^(1/1.8)` |
   | blue; red at alpha 0.5 | 29; 38 | `1 - (1 - c)^(1/1.6)` |
   | red; 0x666666 | 76; 102 | `1 - (1 - c)^(1/1.1)` |
   | green | 150 | `c^(1/1.22)` |
   | white | 255 | `c^(1/1.525)` |

   With Flash's own coverage as the input, each of the five colours of the capture is met at all of its 209 levels but the full one, which is one lower: Flash cuts the ink (`colour a >> 8`) there too.
3. **`cacheAsBitmap` was wrong in kind:** we blended such a line with the stage. It now counts as a surface with an alpha, also when the property is set on a parent.
4. **Two assumptions of the fourth delivery are confirmed and unchanged:** `draw()` into an opaque bitmap, and an ink of any colour at alpha 0.5, blend as on the stage.
5. **Still a guess: where one curve ends and the next begins.** The steps are known at seven inks only; I put the bounds halfway between them. A colour near a bound can get its neighbour's curve.

## Before landing

- Changed: `cff_raster.h`, `avm2_abc.h`, `avm2_text.c`, `avm2_bitmap.c`, `avm2_display.c`. The recompiler and `render_webgpu.c` are untouched, and only `cff` TextLines reach the changed code.
- Grade as an AVM2 runtime change: `categories=full`, graphics, `images=true`, plus no-graphics.
- I could not build the browser arms (no Emscripten here).

## New files

- `ruffle-tests/tests/swfs/regression/avm2_textline_cff_layer/{create_test_swf.py,output.expected.png,output.txt,test.swf,test.toml}`, also in `render_canary_tests.txt` and in the suite's README.

Beside this report, not graded: `w2-definefont4/textline_cff_layer/` and `w2-definefont4/textline_cff_steps/`, each `create_test_swf.py` and `test.toml`.

## Before and after

Same box, `--mode=graphics --recompile`; before is a clean `b0b826f6c`. No shared row moves.

| row | trace before | trace after | picture before (channels) | picture after |
|---|---|---|---|---|
| `visual/definefont4` | pass | pass | fail, 21 (limit 0) | fail, 21 (limit 0) |
| `avm2/font_enumeratefonts` | pass | pass | none | none |
| `avm2/textblock_createline_errors` | pass | pass | none | none |
| `avm2/textblock_createline_fte` | pass | pass | none | none |
| `avm2/textblock_line_changes` | pass | pass | none | none |
| `avm2/textblock_properties` | pass | pass | none | none |
| `avm2/textblock_recreate_text_line_width` | pass | pass | none | none |
| `avm2/textblock_recreateline` | pass | pass | none | none |
| `avm2/textblock_releaselines` | pass | pass | none | none |
| `avm2/textline_atom_index_at_char_index` | pass | pass | none | none |
| `avm2/textline_has_tabs` | pass | pass | none | none |
| `avm2/textline_inapplicable_properties` | pass | pass | none | none |
| `avm2/textline_metrics` | pass | pass | none | none |
| `avm2/textline_name` | pass | pass | none | none |
| `avm2/textline_raw_text_length` | pass | pass | none | none |
| `avm2/textline_splitting_basic` | pass | pass | none | none |
| `avm2/textline_throwerror` | pass | pass | none | none |
| `avm2/textline_validity` | pass | pass | none | none |
| `regression/avm1_bitmapdata_draw_edittext` | pass | pass | none | none |
| `regression/avm1_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm1_draw_text` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `regression/avm1_edittext_rotated_glyphs` | pass | pass | pass, 0 (limit 24) | pass, 0 (limit 24) |
| `regression/avm1_edittext_scaled_glyphs` | pass | pass | pass, 3 (limit 9) | pass, 3 (limit 9) |
| `regression/avm2_bitmapdata_draw_edittext_box` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_textfield` | pass | pass | none | none |
| `regression/avm2_draw_text` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `regression/avm2_text_high` | pass | pass | pass, 3,687 (limit 4,136) | pass, 3,687 (limit 4,136) |
| `regression/avm2_textline_cff_color` | pass | pass | pass, 1,074 (limit 1,074) | pass, 1,074 (limit 1,074) |
| `regression/avm2_textline_normal` | pass | pass | pass, 450 (limit 450) | pass, 450 (limit 450) |
| `regression/avm2_textline_normal_high` | pass | pass | pass, 1,404 (limit 1,404) | pass, 1,404 (limit 1,404) |
| `regression/avm2_textline_recreate_reset` | pass | pass | none | none |
| `regression/avm2_textline_shaping` | pass | pass | pass, 367 (limit 367) | pass, 367 (limit 367) |
| `regression/lowq_avm2_text` | pass | pass | pass, 24 (limit 24) | pass, 24 (limit 24) |
| `regression/lowq_glyph_probe_df2` | pass | pass | pass, 4,767 (limit 4,800) | pass, 4,767 (limit 4,800) |
| `regression/lowq_glyph_probe_df3` | pass | pass | pass, 84 (limit 100) | pass, 84 (limit 100) |
| `regression/lowq_static_text` | pass | pass | pass, 6,195 (limit 6,195) | pass, 6,195 (limit 6,195) |
| `text/auto_size/height` | pass | pass | pass, 3 (limit 3) | pass, 3 (limit 3) |
| `text/auto_size/return` | pass | pass | pass, 12 (limit 18) | pass, 12 (limit 18) |
| `text/auto_size/width` | pass | pass | pass, 18 (limit 18) | pass, 18 (limit 18) |
| `text/br_at_start` | pass | pass | pass, 0 (limit 8) | pass, 0 (limit 8) |
| `text/html_entity_parsing` | pass | pass | none | none |
| `text/html_entity_whitespace` | pass | pass | none | none |
| `text/links_in_scrolled_text` | pass | pass | none | none |
| `text/style_changes_in_html` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `text/text_caret_placement_align` | pass | pass | none | none |
| `text/text_caret_placement_leading` | pass | pass | none | none |
| `text/text_caret_placement_scroll` | pass | pass | none | none |
| `text/text_caret_placement_translated_bounds` | pass | pass | none | none |
| `visual/edittext/edittext_justify` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `visual/fonts/device-font` | pass | pass | fail, 3,720 (limit 3) | fail, 3,720 (limit 3) |
| `regression/avm2_textline_cff_layer` | new | pass | new | pass, 379 (limit 379, tolerance 2) |

**No-graphics, after only:** all 18 pass: `avm2/textline_metrics`, `avm2/textblock_recreate_text_line_width`, `avm2/textline_atom_index_at_char_index`, `avm2/textline_splitting_basic`, `avm2/textline_validity`, `avm2/textblock_createline_fte`, `avm2/bitmapdata_draw`, `visual/definefont4`, `regression/avm2_textline_recreate_reset`, `regression/avm2_bitmapdata_draw_textfield`, `regression/avm2_bitmapdata_draw_text_glyph_cx`, `regression/avm2_textline_shaping`, `regression/avm2_textline_normal`, `regression/avm2_textline_normal_high`, `regression/avm2_textline_cff_color`, `regression/avm2_textline_cff_layer`, `regression/avm1_draw_text`, `regression/avm2_draw_text`.

**Not run:** the render canary (only `cff` TextLines reach this change, and every row with one is in the table) and the whole `regression` suite.

## EXPECTED-FLIP LEDGER

| row | trace | pixels |
|---|---|---|
| `regression/avm2_textline_cff_layer` | new, pass | new, pass at its budget |

Nothing else should move on either axis. `visual/definefont4` stays failing at 21 channels.

## Unfinished

- The bounds of the five curves. *Completion mechanism:* the oracle request below; only the five numbers in `cff_curve` (`cff_raster.h`) would change.
- **Many colours in one frame.** On a surface with an alpha each colour of `cff` text takes up to 255 of the frame's 4,096 colour slots. My first version ran out after 58 short lines of different colours and drew the rest with the old jagged outline, which clean master does not do for `cacheAsBitmap`; no graded row showed it, `textline_cff_steps` did. Now, once half the pool is gone, lines share white slots and a colour transform tints them: all 224 lines of that movie are smooth. Forced on all of `textline_cff_layer`, this path is at most 2 levels from the exact one and leaves 559 channels more than 2 levels from Flash instead of 379. Each such line takes one of the frame's 256 spare colour transform slots. *Completion mechanism:* the texture path named in the fourth delivery.
- Grey ink in a LAYER or under a filter is one level off at 54 more pixels than in a cached bitmap: a colour of 8 bits times an alpha does not reach every level.
- `draw()` of a line with `cacheAsBitmap` into an opaque bitmap: not captured, treated as without it.

## New unclaimed leads

None.

## LOCAL ORACLE REQUESTS

1. **FLASH**, the movie of `w2-definefont4/textline_cff_steps/`, picture, LOW, 960 x 420. Make it with `python3 create_test_swf.py` in that directory (needs the downloaded `visual` and `avm2` mirrors); `test.swf` must have md5 `9aac769dbeadd7ff189d276a965d5b4d`. 64 greys and 16 steps each of red, green and blue, with `cacheAsBitmap`, on white and on black. It gives the bounds and shows whether they go by this luminance.

---

# The fourth delivery, as landed

**FOURTH DELIVERY, final.** Apply `w2-definefont4-4.patch` to master `3974aed13` with `git apply --binary`. It replaces `w2-definefont4-3.patch`; do not use that one.


Status: final, merged with master `3974aed13` (`w3-draw-text` included). The first patch is already on master (`c373b97fa`).

## Verdicts

1. **`cff` mode is drawn** (`renderingMode="cff"`, the default of `FontDescription`): hinted horizontal stems, 8-bit coverage, the same at every quality, and the same in `draw()`. `cffHinting="none"` is honoured. The hinter is my own code, written from Adobe's published algorithm; the source is named in `cff_raster.h`. No library was added.
2. **The colour capture showed that my contrast curve was the wrong kind of rule. It is replaced.** Flash blends `cff` text with what lies below it, per channel, in a space of gamma 1.8. The same coverage then explains all 12 colours on white and on black, at every pixel. For black text this is the curve I had; for every other colour that curve was wrong, most of all for light text on dark.
3. **The captures, channels off at tolerance 0:**

   | capture | master | third delivery | now | of those, more than 2 levels |
   |---|---|---|---|---|
   | `textline_cff_color` (`cff`, LOW) | not measured | 56,719 | 13,595 | 1,074 |
   | `textline_shaping` (`cff`, LOW) | 35,603 | 11,917 | 7,283 | 367 |
   | `textline_shaping_high` | 37,991 | 11,701 | 7,067 | 367 |
   | `textline_normal` (`normal`, LOW) | 13,362 | 4,683 | 3,468 | 450 |
   | `textline_normal_high` | 60,093 | 5,637 | 4,422 | 1,404 |

   The rest is mostly one level, on curves. All traces are exact (`textline_cff_color` traces nothing).
4. **Off the pixel grid, all from the capture:** an upright baseline goes to a whole pixel, a half up the screen. Text scaled by 1.5 is drawn as 45 px text. Turned text is hinted upright and then turned, with its pen on quarter pixels in x and y; the third delivery drew it as `normal`.
5. **Merge:** `w3-draw-text`'s `avm2_draw_glyph_rows` is the path of `normal` lines in `draw()`, and carries the 0.007 px. A `cff` line is not a scan, so `draw()` fills its coverage directly. `regression/avm1_draw_text` and `avm2_draw_text` stay exact.
6. **`visual/definefont4`: 24 to 21 channels (7 px). It still fails** (limit 0). The captures did not explain the last pixels of the curves.
7. **`normal` mode, two rules corrected by the `textline_normal` capture.** The pen is rounded to a whole twip before it is rounded to a pixel. The outline is *not* cut to 1/64 px, as my first patch had it; x is exact, and y rounds as if the points lay 0.007 px higher. That 0.007 is a fitted number and I do not know its cause.
8. **`normal` at HIGH** now takes the 4 x 4 grid of `w1-high-text`.
9. **Kerning:** GPOS counts, and its wrong pair-set count is ignored; the `kern` table counts only when GPOS has no kerning. All 24 widths of the two captures equal Flash.

## Before landing

- Grade with **`categories=full`** (recompiler emission and AVM2), graphics, `images=true`. `avm2_text.c`, `avm2_bitmap.c` and `avm2_abc.h` are shared with no-graphics, so add that leg to the final run.
- **I touched `render_webgpu.c`** in two places. `render_webgpu_draw_cov_runs` reuses a colour that the frame's pool already holds; AVM1 LOW text fields and FreeType device text use it too. New is `render_webgpu_begin_text_layer` / `_end_text_layer`, with the shader `fs_text` as one more entry of the blend-mode pipelines (`BLEND_TEXT`, 15).
- **Cost:** each `cff` line in a colour other than black takes one copy and one composite of the frame, like an object with a blend mode. Black lines take none. I did not time it.
- I could not build the browser arms (no Emscripten here). The new shader ran in Dawn only. `cff_raster.h` is a header under `include/avm2`, so no source list changes.
- Two edits outside this patch are yours: `NO_GO_REGISTER.md` (text below) and `fixes.json` (none needed).

## New files

In the patch:

- `SWFModernRuntime/include/avm2/cff_raster.h`: hint map, alignment zones, coverage fill.
- `SWFRecomp/include/abc/abc_cff_hints.hpp`: reads stems, hint masks and zones out of the CFF, which stb_truetype drops.
- `ruffle-tests/tests/swfs/regression/avm2_textline_shaping/{create_test_swf.py,output.expected.png,output.txt,test.swf,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm2_textline_normal/{create_test_swf.py,output.expected.png,output.txt,test.swf,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm2_textline_normal_high/{output.expected.png,output.txt,test.swf,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm2_textline_cff_color/{create_test_swf.py,output.expected.png,output.txt,test.swf,test.toml}` (new in this delivery)

The four rows are also in `render_canary_tests.txt`. Beside this report, not graded: the generators of the probes, in `w2-definefont4/`.

## How Flash draws `cff` mode

| step | rule | how sure |
|---|---|---|
| hints | horizontal stems and alignment zones by Adobe's algorithm, no stem darkening | my hinter gives FreeType's points to 0.03 px on 792 glyph and size pairs (22 sizes from 8 to 100 px); the other 44 are "G" and its dotted form, where the two list a different number of points |
| pen | upright: x to the nearest quarter pixel, y to a whole one, a half up the screen; turned: both to quarter pixels | measured on all lines |
| curves | halved until both control points are within 0.2 px of the chord's thirds | fitted; eight other rules and five fixed-point grids are no better |
| coverage | exact area, rounded to 0..255 | measured: at 968 of 1,255 inked pixels exactly ours, at 239 one off |
| blend | `out = INV[b + ((f - b) c >> 8)]`, with `f` and `b` the levels of ink and background through `LIN[v] = round(255 (v/255)^1.8)`, and `INV` its inverse, also rounded | measured on 23 pairs of ink level and background |
| alpha | the ink is mixed with the background in plain levels first, then blended as above | measured for black at 0.5 |
| `draw()` into a bitmap with an alpha | alpha by the curve `1 - (1 - c)^(1/g)`, g = 1.8 for black and 1.6 for red; colours: `dst - (dst a >> 8)` plus ink; alpha: `a + (dst (256 - a) >> 8)` | measured for those two colours |

## What is not known

- **`draw()` into a bitmap that has an alpha, for colours other than black and red.** Flash does not use the blend above there. I interpolate g by luminance. The same curve serves `cff` text inside a layer (a filter, a blend mode), where I have no capture at all.
- `draw()` into an opaque bitmap uses the stage's rule. That is my assumption.
- Turned text was captured at one angle, and an alpha for black only.
- TestFont's squares have a column of level 2 on both sides, which we do not draw (864 channels of the 7,283). No letter of the real face shows it. TestFont gives its standard vertical stem width as 0 (the real face: 85), which may be the reason; I did not follow it up.

*Completion mechanism:* the oracle request at the end covers the first two and an alpha in colour. Another angle needs a movie of its own.

## Limits

- **A frame holds about 2,000 `cff` glyphs at 10 px, 1,200 at 14 px and 450 at 30 px.** Lines beyond that are drawn with the old outline fill, which is jagged at LOW, so a full page of text can show both looks. *Completion mechanism:* draw a line from one coverage texture instead of rectangles; that needs an alpha-only texture path in the renderer.
- Glyphs are cached (1,024 of them), so a still page is not filled again each frame. I did not time it.
- Combining marks are not composed when kerning, and contextual GSUB lookups are not read. No corpus row needs them.

## Before and after

Same box, `--mode=graphics --recompile`; before is a clean `3974aed13`.

| row | trace before | trace after | picture before (channels) | picture after |
|---|---|---|---|---|
| `visual/definefont4` | pass | pass | fail, 24 (limit 0) | fail, 21 (limit 0) |
| `avm2/font_enumeratefonts` | pass | pass | none | none |
| `avm2/textblock_createline_errors` | pass | pass | none | none |
| `avm2/textblock_createline_fte` | pass | pass | none | none |
| `avm2/textblock_line_changes` | pass | pass | none | none |
| `avm2/textblock_properties` | pass | pass | none | none |
| `avm2/textblock_recreate_text_line_width` | pass | pass | none | none |
| `avm2/textblock_recreateline` | pass | pass | none | none |
| `avm2/textblock_releaselines` | pass | pass | none | none |
| `avm2/textline_atom_index_at_char_index` | pass | pass | none | none |
| `avm2/textline_has_tabs` | pass | pass | none | none |
| `avm2/textline_inapplicable_properties` | pass | pass | none | none |
| `avm2/textline_metrics` | pass | pass | none | none |
| `avm2/textline_name` | pass | pass | none | none |
| `avm2/textline_raw_text_length` | pass | pass | none | none |
| `avm2/textline_splitting_basic` | pass | pass | none | none |
| `avm2/textline_throwerror` | pass | pass | none | none |
| `avm2/textline_validity` | pass | pass | none | none |
| `regression/avm1_bitmapdata_draw_edittext` | pass | pass | none | none |
| `regression/avm1_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm1_draw_text` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `regression/avm1_edittext_rotated_glyphs` | pass | pass | pass, 0 (limit 24) | pass, 0 (limit 24) |
| `regression/avm1_edittext_scaled_glyphs` | pass | pass | pass, 9 (limit 9) | pass, 9 (limit 9) |
| `regression/avm2_bitmapdata_draw_edittext_box` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_textfield` | pass | pass | none | none |
| `regression/avm2_draw_text` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `regression/avm2_text_high` | pass | pass | pass, 4,136 (limit 4,136) | pass, 4,136 (limit 4,136) |
| `regression/avm2_textline_recreate_reset` | pass | pass | none | none |
| `regression/lowq_avm2_text` | pass | pass | pass, 24 (limit 24) | pass, 24 (limit 24) |
| `regression/lowq_glyph_probe_df2` | pass | pass | pass, 4,767 (limit 4,800) | pass, 4,767 (limit 4,800) |
| `regression/lowq_glyph_probe_df3` | pass | pass | pass, 84 (limit 100) | pass, 84 (limit 100) |
| `regression/lowq_static_text` | pass | pass | pass, 6,195 (limit 6,195) | pass, 6,195 (limit 6,195) |
| `text/auto_size/height` | pass | pass | pass, 3 (limit 3) | pass, 3 (limit 3) |
| `text/auto_size/return` | pass | pass | pass, 12 (limit 18) | pass, 12 (limit 18) |
| `text/auto_size/width` | pass | pass | pass, 18 (limit 18) | pass, 18 (limit 18) |
| `text/br_at_start` | pass | pass | pass, 0 (limit 8) | pass, 0 (limit 8) |
| `text/html_entity_parsing` | pass | pass | none | none |
| `text/html_entity_whitespace` | pass | pass | none | none |
| `text/links_in_scrolled_text` | pass | pass | none | none |
| `text/style_changes_in_html` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `text/text_caret_placement_align` | pass | pass | none | none |
| `text/text_caret_placement_leading` | pass | pass | none | none |
| `text/text_caret_placement_scroll` | pass | pass | none | none |
| `text/text_caret_placement_translated_bounds` | pass | pass | none | none |
| `visual/edittext/edittext_justify` | pass | pass | pass, 0 (limit 0) | pass, 0 (limit 0) |
| `visual/fonts/device-font` | pass | pass | fail, 3,720 (limit 3) | fail, 3,720 (limit 3) |
| `regression/avm2_textline_cff_color` | new | pass | new | pass, 1,074 (limit 1,074, tolerance 2) |
| `regression/avm2_textline_shaping` | new | pass | new | pass, 367 (limit 367, tolerance 2) |
| `regression/avm2_textline_normal` | new | pass | new | pass, 450 (limit 450, tolerance 2) |
| `regression/avm2_textline_normal_high` | new | pass | new | pass, 1,404 (limit 1,404, tolerance 2) |

The budgets of the new rows are what is really left at tolerance 2; most of the rest is a single level.

**No-graphics, after only:** all 17 pass: `avm2/textline_metrics`, `avm2/textblock_recreate_text_line_width`, `avm2/textline_atom_index_at_char_index`, `avm2/textline_splitting_basic`, `avm2/textline_validity`, `avm2/textblock_createline_fte`, `avm2/bitmapdata_draw`, `visual/definefont4`, `regression/avm2_textline_recreate_reset`, `regression/avm2_bitmapdata_draw_textfield`, `regression/avm2_bitmapdata_draw_text_glyph_cx`, `regression/avm2_textline_shaping`, `regression/avm2_textline_normal`, `regression/avm2_textline_normal_high`, `regression/avm2_textline_cff_color`, `regression/avm1_draw_text`, `regression/avm2_draw_text`.

**Render canary:** 338 tests, 396 pictures, both legs captured on this box with `--recompile`. 395 are identical byte for byte; the one that differs is `visual/definefont4`, by 1 px. No trace or picture status changes. `stage3d/scissor_rectangle` could not run in either leg (its suite was not downloaded). The four new rows are not in this count.

I did not run the whole `regression` suite, only the rows above and the canary's members of it.

## `NO_GO_REGISTER.md`

In the row of `definefont4`, replace the text from "s33:" on with:

> s33: 15,975 to 3,474 (w1-text-rows: TLF text is drawn), to 24, then 21 channels, 7 px (w2-definefont4: the "fi" ligature, and the CFF outlines through Flash's LOW scan). Not kerning (the movie turns it off) and not stem hints (Flash draws `renderingMode="normal"`, which this movie sets, unhinted). Left: single pixels on curves. A capture of every letter at 8 sizes did not give the rule; 49 of 33,567 px differ over all sizes.

No line is needed for `renderingMode="cff"`: it is implemented.

## EXPECTED-FLIP LEDGER

| row | trace | pixels |
|---|---|---|
| `visual/definefont4` | pass, stays pass | fail, stays fail: 24 to 21 channels |
| `regression/avm2_textline_cff_color` | new, pass | new, pass at its budget |
| `regression/avm2_textline_shaping` | new, pass | new, pass at its budget |
| `regression/avm2_textline_normal` | new, pass | new, pass at its budget |
| `regression/avm2_textline_normal_high` | new, pass | new, pass at its budget |

No other row should move on either axis. Among the movies I compared for the first patch, six use DefineFont4 (2,405 movies; `from_avmplus`, `from_gnash`, `avm1`, `audio` and `stage3d` were not in it), and only `visual/definefont4` has a picture.

## New unclaimed leads

- `render_webgpu_draw_cov_runs` spends six vertices on every run of equal coverage. A texture path would lift the limit above for all three users of the function.

## LOCAL ORACLE REQUESTS

1. **FLASH**, the movie of `w2-definefont4/textline_cff_layer/`, picture, LOW, 1000 x 320. Make it with `python3 create_test_swf.py` in that directory (needs the downloaded `visual` and `avm2` mirrors); `test.swf` must have md5 `9640abddb1b96e0c77781eb745f757dc`. `cff` text in five colours through `draw()` into a transparent and an opaque bitmap, then under a LAYER, a glow filter and `cacheAsBitmap`, and at alpha 0.5 in colour. Only `cff_gamma` in `cff_raster.h` and its callers would change.

---

# History

**Third delivery** (`w2-definefont4-3.patch`, superseded): the hinter, the coverage fill and `normal` mode as they are now, with one contrast curve per text colour instead of the blend.

**Second delivery** (`w2-definefont4-2.patch`, superseded). It added the fixture and the width rule (cut up to a whole twip), and let the `kern` table count when GPOS kerned nothing. The second capture refuted that kerning rule: line 12 of `textline_normal` is 90 wide.

**First delivery** (`w2-definefont4.patch`, on master). `visual/definefont4` went from 3,474 to 24 channels:

- *"fi" ligature:* confirmed and landed; ligatures follow `ElementFormat.ligatureLevel`.
- *Kerning:* landed, but not a cause of this row, whose TextFlow sets `kerning="off"`.
- *Stem hints:* the letters of this row are unhinted. That is so for `renderingMode="normal"` only; I first wrote it as if it held in general.
- *`BitmapData.draw(TextLine)`:* landed; it drew nothing before.

**Shaping against HarfBuzz 15.0** (test only, nothing is linked): 4,000 random strings for each of 3 faces, at 5 ligature levels, with kerning on and off, 120,000 widths. At the default level and below all agree, except 75 cases with U+0307. The other 32 differences are "fft" at `uncommon` and `exotic`, where HarfBuzz gives `f` + `ft` and we give `ff` + `t`.
