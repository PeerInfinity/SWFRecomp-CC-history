**THIRD DELIVERY, final.** Apply `w2-definefont4-3.patch` to master `fb871270` with `git apply --binary`. It replaces `w2-definefont4-2.patch`; do not use that one.

# w2-definefont4: DefineFont4 text

Status: final. Master did not move while I worked, so the branch is based on `fb871270`. The first patch is already on master (`c373b97fa`).

## Verdicts

1. **`cff` mode is drawn** (`renderingMode="cff"`, the default of `FontDescription`): hinted horizontal stems, 8-bit coverage, the same at every quality, and the same in `draw()`. `cffHinting="none"` is honoured. The hinter is my own code, written from Adobe's published algorithm; the source is named in `cff_raster.h`. No library was added.
2. **The captures, channels off at tolerance 0:**

   | capture | before | after | of those, more than 2 levels |
   |---|---|---|---|
   | `textline_shaping` (`cff`, LOW) | 35,603 | 11,917 | 609 |
   | `textline_shaping_high` | 37,991 | 11,701 | 609 |
   | `textline_normal` (`normal`, LOW) | 13,362 | 4,683 | 504 |
   | `textline_normal_high` | 60,093 | 5,637 | 1,458 |

   Most of what is left in `cff` mode is one level. All four traces are exact.
3. **`visual/definefont4`: 24 to 21 channels (7 px). It still fails** (limit 0). The new capture did not explain the last pixels of the curves.
4. **`normal` mode, two rules corrected by the new capture.** The pen is rounded to a whole twip before it is rounded to a pixel. The outline is *not* cut to 1/64 px, as my first patch had it; x is exact, and y rounds as if the points lay 0.007 px higher. That 0.007 is a fitted number and I do not know its cause.
5. **`normal` at HIGH** now takes the 4 x 4 grid of `w1-high-text`.
6. **Kerning:** GPOS counts, and its wrong pair-set count is ignored; the `kern` table counts only when GPOS has no kerning. All 24 widths of the two captures equal Flash.
7. **One part is a guess: the contrast curve for colours other than black and red.** See "What is not known".

## Before landing

- Grade with **`categories=full`** (recompiler emission and AVM2), graphics, `images=true`. `avm2_text.c`, `avm2_bitmap.c` and `avm2_abc.h` are shared with no-graphics, so add that leg to the final run.
- **I touched `render_webgpu.c`**, in one function: `render_webgpu_draw_cov_runs` reuses a colour that the frame's pool already holds. Without that, `cff` text used up the pool after about 20 lines. AVM1 LOW text fields and FreeType device text use the same function.
- I could not build the browser arms (no Emscripten here). `cff_raster.h` is a header under `include/avm2`, so no source list changes.
- Two edits outside this patch are yours: `NO_GO_REGISTER.md` (text below) and `fixes.json` (none needed).

## New files

In the patch:

- `SWFModernRuntime/include/avm2/cff_raster.h`: hint map, alignment zones, coverage fill.
- `SWFRecomp/include/abc/abc_cff_hints.hpp`: reads stems, hint masks and zones out of the CFF, which stb_truetype drops.
- `ruffle-tests/tests/swfs/regression/avm2_textline_shaping/{create_test_swf.py,output.expected.png,output.txt,test.swf,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm2_textline_normal/{create_test_swf.py,output.expected.png,output.txt,test.swf,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm2_textline_normal_high/{output.expected.png,output.txt,test.swf,test.toml}`

The three rows are also in `render_canary_tests.txt`. Beside this report, not graded: `w2-definefont4/textline_cff_color/{create_test_swf.py,test.toml}`, for the oracle request below, and the generators of the earlier probes. Their SWFs are not on the branch, because `.gitignore` covers them.

## How Flash draws `cff` mode

| step | rule | how sure |
|---|---|---|
| hints | horizontal stems and alignment zones by Adobe's algorithm, no stem darkening | my hinter gives FreeType's points to 0.03 px on 792 glyph and size pairs (22 sizes from 8 to 100 px); the other 44 are "G" and its dotted form, where the two list a different number of points |
| pen | x to the nearest quarter pixel | measured on all lines |
| curves | halved until both control points are within 0.2 px of the chord's thirds | fitted; 0.1975 to 0.2 is best |
| coverage | exact area | measured |
| curve | `level = 255 (1 - (1 - c)^(1/g))`, g = 1.8 for black, 1.6 for red | measured for those two |
| `draw()` | colours: `dst - (dst a >> 8)` plus ink; alpha: `a + (dst (256 - a) >> 8)` | within 1 level almost everywhere |

The model was fitted on three lines at 30 px. On two lines it had not seen it holds: at 46 px 82 of 4,416 inked pixels are off by more than 2 levels, and at 30 px without hinting 46 of 2,119.

## What is not known

- **The colour of the text changes the contrast curve.** Red text in the capture has more coverage than the curve of black text gives. I interpolate g by luminance between the two known colours and extend the line to white (1.13). **Every colour but black and red is unverified**, white on dark most of all.
- The baseline on a part of a pixel (I round it to a whole one), text scaled by its matrix, and text under a rotation (I draw that as `normal`).
- TestFont's squares have a column of level 2 on both sides, which we do not draw (864 channels of the 11,917). No letter of the real face shows it. TestFont gives its standard vertical stem width as 0 (the real face: 85), which may be the reason; I did not follow it up.

*Completion mechanism:* the oracle request at the end covers the first two.

## Limits

- **A frame holds about 2,000 `cff` glyphs at 10 px, 1,200 at 14 px and 450 at 30 px.** Lines beyond that are drawn with the old outline fill, which is jagged at LOW, so a full page of text can show both looks. *Completion mechanism:* draw a line from one coverage texture instead of rectangles; that needs an alpha-only texture path in the renderer.
- Glyphs are cached (1,024 of them), so a still page is not filled again each frame. I did not time it.
- Combining marks are not composed when kerning, and contextual GSUB lookups are not read. No corpus row needs them.

## Before and after

Same box, `--mode=graphics --recompile`; before is a clean `fb871270`.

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
| `regression/avm1_edittext_rotated_glyphs` | pass | pass | pass, 0 (limit 24) | pass, 0 (limit 24) |
| `regression/avm1_edittext_scaled_glyphs` | pass | pass | pass, 9 (limit 9) | pass, 9 (limit 9) |
| `regression/avm2_bitmapdata_draw_edittext_box` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_textfield` | pass | pass | none | none |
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
| `regression/avm2_textline_shaping` | new | pass | new | pass, 609 (limit 609, tolerance 2) |
| `regression/avm2_textline_normal` | new | pass | new | pass, 504 (limit 504, tolerance 2) |
| `regression/avm2_textline_normal_high` | new | pass | new | pass, 1,458 (limit 1,458, tolerance 2) |

The budgets of the new rows are what is really left at tolerance 2; most of the rest is a single level.

**No-graphics, after only:** all pass. `avm2/` `textline_metrics`, `textblock_recreate_text_line_width`, `textline_atom_index_at_char_index`, `textline_splitting_basic`, `textline_validity`, `textblock_createline_fte`, `bitmapdata_draw`; `visual/definefont4`; `regression/` `avm2_textline_recreate_reset`, `avm2_bitmapdata_draw_textfield`, `avm2_bitmapdata_draw_text_glyph_cx`, `avm2_textline_shaping`, `avm2_textline_normal`, `avm2_textline_normal_high`.

**Render canary:** 321 tests, 379 pictures, both legs captured on this box with `--recompile`. 378 are identical byte for byte; the one that differs is `visual/definefont4`, by 1 px. No trace or picture status changes. `stage3d/scissor_rectangle` could not run in either leg (its suite was not downloaded). The three new rows are not in this count.

I did not run the whole `regression` suite, only the rows above and the canary's members of it.

## `NO_GO_REGISTER.md`

In the row of `definefont4`, replace the text from "s33:" on with:

> s33: 15,975 to 3,474 (w1-text-rows: TLF text is drawn), to 24, then 21 channels, 7 px (w2-definefont4: the "fi" ligature, and the CFF outlines through Flash's LOW scan). Not kerning (the movie turns it off) and not stem hints (Flash draws `renderingMode="normal"`, which this movie sets, unhinted). Left: single pixels on curves. A capture of every letter at 8 sizes did not give the rule; 49 of 33,567 px differ over all sizes.

No line is needed for `renderingMode="cff"`: it is implemented.

## EXPECTED-FLIP LEDGER

| row | trace | pixels |
|---|---|---|
| `visual/definefont4` | pass, stays pass | fail, stays fail: 24 to 21 channels |
| `regression/avm2_textline_shaping` | new, pass | new, pass at its budget |
| `regression/avm2_textline_normal` | new, pass | new, pass at its budget |
| `regression/avm2_textline_normal_high` | new, pass | new, pass at its budget |

No other row should move on either axis. Among the movies I compared for the first patch, six use DefineFont4 (2,405 movies; `from_avmplus`, `from_gnash`, `avm1`, `audio` and `stage3d` were not in it), and only `visual/definefont4` has a picture.

## New unclaimed leads

- `render_webgpu_draw_cov_runs` spends six vertices on every run of equal coverage. A texture path would lift the limit above for all three users of the function.

## LOCAL ORACLE REQUESTS

1. **FLASH**, the movie of `w2-definefont4/textline_cff_color/`, picture, LOW, 420 x 530. Make it with `python3 create_test_swf.py` in that directory (needs the downloaded `visual` and `avm2` mirrors); `test.swf` must have md5 `b3bed6702acbf4b73b2fa2a7dfc3b52f`. Twelve colours, each on white and on black, for the contrast curve; then a baseline at 0.25, 0.5 and 0.75 px, red by colorTransform, alpha 0.5, scale 1.5 and a rotation by 10 degrees. If the curve is not by luminance, only `cff_gamma` in `cff_raster.h` changes.

---

# History

**Second delivery** (`w2-definefont4-2.patch`, superseded). It added the fixture and the width rule (cut up to a whole twip), and let the `kern` table count when GPOS kerned nothing. The second capture refuted that kerning rule: line 12 of `textline_normal` is 90 wide.

**First delivery** (`w2-definefont4.patch`, on master). `visual/definefont4` went from 3,474 to 24 channels:

- *"fi" ligature:* confirmed and landed; ligatures follow `ElementFormat.ligatureLevel`.
- *Kerning:* landed, but not a cause of this row, whose TextFlow sets `kerning="off"`.
- *Stem hints:* the letters of this row are unhinted. That is so for `renderingMode="normal"` only; I first wrote it as if it held in general.
- *`BitmapData.draw(TextLine)`:* landed; it drew nothing before.

**Shaping against HarfBuzz 15.0** (test only, nothing is linked): 4,000 random strings for each of 3 faces, at 5 ligature levels, with kerning on and off, 120,000 widths. At the default level and below all agree, except 75 cases with U+0307. The other 32 differences are "fft" at `uncommon` and `exotic`, where HarfBuzz gives `f` + `ft` and we give `ff` + `t`.
