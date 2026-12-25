# w2-definefont4: ligatures, kerning and curves of DefineFont4 text

Status: final. The branch is merged with master `86167da2`, and the patch applies to that.

## Verdicts

1. **`visual/definefont4`: 3,474 wrong channels (1,158 px) to 24 (8 px), still failing** (limit 0, tolerance 0). The trace still passes. No row changes status.
2. **Stem hinting: refuted.** Flash draws these letters unhinted, so no hinter is needed and nothing has to be priced. The wrong stems came from us: a DefineFont4 face had no glyph path, so its glyphs were sampled at pixel centres and not with Flash's LOW scan.
3. **"fi" ligature: confirmed, landed.** The golden has the font's own `fi` glyph. Ligatures follow `ElementFormat.ligatureLevel` (default `common`).
4. **Kerning: landed, but it is not a cause of this row.** The movie's TextFlow sets `kerning="off"`, and all 25 glyph pens of the golden are the rounded sums of the unkerned advances. Kerning when it is on is checked against HarfBuzz only, **not against Flash**.
5. **`BitmapData.draw(TextLine)`: landed.** It drew nothing. It has no Flash capture yet.
6. **The last 8 px need more captures, not more code**: 7 of them sit on one curve of the letter `e`. See "What is left".

## Before landing

- Grade with **`categories=full`** (recompiler emission and AVM2), graphics, `images=true`. `avm2_text.c`, `avm2_bitmap.c` and `avm2_display.c` are shared with no-graphics, so add that leg to the final run.
- `NO_GO_REGISTER.md` line 80 needs an edit; the text is below.
- I could not build the browser arms (no Emscripten here). I changed no `__EMSCRIPTEN__` or `BROWSER_WASM` arm. The new glyph paths exist only under `MSAA_SAMPLES == 1`, like the existing ones; shaping and `draw()` are in every build.

- **The last merge had a conflict with `w1-high-text`**, in `avm2_glyph_raw_add` (`avm2_display.c`) and one comment in `avm2_abc.h`. Both changes are kept: the row count now adds that slot's two HIGH rows and my cubic rows.

## New files

In the patch: none. All edits are in existing files, and there is no new library or `.c` file.

Beside this report, not graded: `w2-definefont4/textline_shaping/{create_test_swf.py,test.toml}`, the generator of the movie for the oracle request at the end. **The movie itself is not on the branch**: `.gitignore` covers it there, and `git add -f` is not allowed for a SWF.

## What changed

| file | change |
|---|---|
| `SWFRecomp/src/abc/abc_devicefont.cpp`, `.hpp`, `abc_timeline.cpp` | Reads GSUB ligatures (type 4; `rlig`, `liga`, `clig`, `dlig`, `hlig`) and GPOS pair kerning (type 2, formats 1 and 2, extension lookups), or the `kern` table if GPOS has no `kern` lookup. Emits small tables, with the ligature glyphs appended to the face's outlines, and the exact cubic path of every glyph |
| `avm2_abc.h`, `avm2_globals.h` | `Avm2Cff4Shaping`; trailing fields for the shaping table, the ligature level and the kerning setting |
| `avm2_text.c` | `tl_shape_next` steps through a line glyph by glyph; line breaking, drawing and the layout box all use it, so they agree on widths |
| `avm2_display.c` | `avm2_glyph_cff_rows` turns each cubic into two quads and hands the glyph to the existing LOW scan |
| `avm2_bitmap.c` | `bd_raster_textline`, for `BitmapData.draw` of a TextLine |

`render_webgpu.c` is untouched, as are `swf_core.c`, `tag_stubs.c` and `verify_output.py`.

**Who can be affected.** I ran the old and the new recompiler over 2,405 movies (`avm2`, `visual`, `fonts`, `text`, `swf`, `import_assets`, `mixed_avm`, `timeline`, `from_shumway`, `regression`). 2,399 give identical C. The 6 that differ are the DefineFont4 users: `visual/definefont4` and `avm2/` `textblock_recreate_text_line_width`, `textline_atom_index_at_char_index`, `textline_metrics`, `textline_splitting_basic`, `textline_validity`. `from_avmplus`, `from_gnash`, `avm1`, `audio` and `stage3d` were not in that comparison.

## How the golden shows unhinted letters

I modelled 11 letters of the golden with the LOW scan (whole-pixel points and pens) and counted wrong pixels over all of them:

| outline fed to the scan | wrong px |
|---|---|
| Adobe CFF hinting | 160 |
| FreeType light mode | 106 |
| unhinted, coordinates rounded to 1/64 px by FreeType | 52 |
| unhinted, exact font units | 21 |
| unhinted, exact font units floored to 1/64 px | 12 |

Each cubic is cut into exactly two quads, however flat it is. In the build the row is at 8 px.

## Before and after

Same box, `--mode=graphics --recompile`. Before is a clean `origin/master` at `acd6e697`; after is the delivered tree, merged with `86167da2`. Master gained a Stage3D fix, HIGH text and gradient rounding in between; none of these rows moved with them.

| row | trace before | trace after | picture before (channels) | picture after |
|---|---|---|---|---|
| `visual/definefont4` | pass | pass | fail, 3,474 (limit 0) | fail, 24 (limit 0) |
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
| `regression/avm2_bitmapdata_draw_edittext_box` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_text_glyph_cx` | pass | pass | none | none |
| `regression/avm2_bitmapdata_draw_textfield` | pass | pass | none | none |
| `regression/avm2_textline_recreate_reset` | pass | pass | none | none |
| `regression/lowq_avm2_text` | pass | pass | pass, 24 (limit 24) | pass, 24 (limit 24) |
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
| `text/auto_size/height` | pass | pass | pass, 3 (limit 3) | pass, 3 (limit 3) |
| `text/auto_size/return` | pass | pass | pass, 12 (limit 18) | pass, 12 (limit 18) |
| `text/auto_size/width` | pass | pass | pass, 18 (limit 18) | pass, 18 (limit 18) |

**Other text rows of the `regression` suite, after only:** all pass, on the delivered tree. `avm1_edittext_rotated_glyphs`, `avm1_edittext_scaled_glyphs`, `avm2_text_high`, `lowq_glyph_probe_df2`, `lowq_glyph_probe_df3`, `lowq_static_text`.

**No-graphics, after only:** all pass, on the delivered tree. `avm2/` `textline_metrics`, `textblock_recreate_text_line_width`, `textline_atom_index_at_char_index`, `textline_splitting_basic`, `textline_validity`, `textblock_createline_fte`, `bitmapdata_draw`; `regression/` `avm2_textline_recreate_reset`, `avm2_bitmapdata_draw_textfield`.

**Render canary:** 304 tests, 366 pictures, both legs captured on this box. 365 are identical byte for byte; the one that differs is `visual/definefont4`. No trace or picture status changes. `stage3d/scissor_rectangle` could not run in either leg (its suite was not downloaded). The after leg ran on this branch merged with `b853ce24`, **before** the last merge; I did not repeat it on `86167da2`.

I did not run the whole `regression` suite, only the rows above and the canary's members of it.

**Shaping against HarfBuzz 15.0** (test only, nothing is linked): 4,000 random strings for each of 3 faces, at 5 ligature levels, with kerning on and off, 120,000 cases in all; the measure is the width of the line.

- At the default level `common` and below, every case agrees except the ones with a combining mark (next point).
- 75 cases with U+0307 and kerning on differ, by up to 110 font units: we do not compose marks, nor skip them when kerning.
- The other 32 are "fft" at `uncommon` and `exotic`: HarfBuzz gives `f` + `ft`, we give `ff` + `t`. Both levels are off by default.
- HarfBuzz rejects the movie's own GSUB table whole, for a reason I did not find, and then applies no ligature. I gave it a fresh table holding the face's own two ligature lookups, so this checks how we read and apply those lookups, not how we choose script and feature. The golden confirms that choice for `liga`.

## What is left

**The 8 px.** 7 are on one curve of the two `e`s, (54,245) (54,183) (62,133) (78,96) in font units: Flash's midpoint is one pixel lower in x than ours, as if that curve were a single quad. The eighth, on the `u`, is a midpoint almost on a rounding tie (14.5015). I tried a flatness limit, a midpoint from rounded controls, integer halving, tangent-intersection controls, and 3, 4 and 8 pieces; none of them gives the golden. I did not fit a rule to the single `e` curve.

*Completion mechanism:* a Flash LOW capture of one DefineFont4 face at several sizes, which gives many more curves to pin the rounding of the midpoint. The probe movie below adds letters at a second size.

**Not known for Flash** (we follow the OpenType rules): kerning when on or `auto`; the levels other than `common`; whether a face whose GPOS names no default language is kerned (we do not); whether the `kern` table is used when GPOS has a `kern` feature that kerns nothing (we do not); antialiasing of `draw()` at LOW.

## `NO_GO_REGISTER.md`, line 80

The line now says: "Left: the font's "fi" ligature (GSUB), kerning (GPOS) and CFF stem hints, which the recompiler drops". Two of those three causes are wrong. Replace that sentence with:

> s33 (w2-definefont4): 3,474 to 24 channels (8 px). It was the "fi" ligature and the wrong sampling of the CFF outlines, not kerning (the movie turns it off) and not stem hints (Flash draws these outlines unhinted). Left: how Flash rounds the midpoint of one curve of the "e" at LOW.

Reopen criterion: a Flash LOW capture of more DefineFont4 glyphs.

## EXPECTED-FLIP LEDGER

| row | trace | pixels |
|---|---|---|
| `visual/definefont4` | pass, stays pass | fail, stays fail: 3,474 to 24 channels |

No status flips on either axis, and no other row should move. `BitmapData.draw` of a TextLine now draws, so a row that does this without my having found it could move; none of the rows I ran did.

## New unclaimed leads

- DefineFont4 text at quality HIGH still takes the old coverage path. `w1-high-text` put DefineFont2/3 glyphs on the 4 x 4 grid through the glyph path; a DefineFont4 face gets that path at LOW only. A Flash HIGH capture of DefineFont4 text would show whether the same rule holds.
- Kerning across combining marks, and contextual (type 6) GSUB lookups, are not implemented. No corpus row needs them.

## LOCAL ORACLE REQUESTS

1. **FLASH**, the movie of `w2-definefont4/textline_shaping/`, trace and picture, LOW, 400 x 450. Make it first with `python3 create_test_swf.py` in that directory (needs the downloaded `visual` and `avm2` mirrors); `test.swf` must have md5 `3d5a41df0048722eca8b2509f776555c`. Eleven TextLines with their widths, over three faces, with kerning on, off and `auto` and all five ligature levels; then the first line drawn twice into a bitmap, the second time red at alpha 0.5. It answers every "not known" above. Then make it a `regression/` fixture, with Flash's output as the golden; I made none, because the only output I have is ours.

   Our widths, to compare with: Exo2K `on` 234.35, `auto` 234.35, `off` 251.8; Exo2 `on` 251.8; Exo2K `off` at `none` and `minimum` 256.6, at `uncommon` and `exotic` 250.75; TestFont `ab` 60 with kerning on or off, `abcd` 120.
