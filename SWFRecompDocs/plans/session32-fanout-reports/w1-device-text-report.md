# w1-device-text: device-font metrics (diagnosis with a prototype)

Baseline `da00181c6`; upstream Ruffle at `8ac301c93`. Dawn and apt OK. Files: this report, `w1-device-text-prototype.patch`, `w1-device-text-oracle/device_metrics/{Test.as,test.toml}` (new).

## Verdict

**GO for the AVM2 half. The prototype gains 3 trace rows and 1 image, with no pass lost in the 55 graphics rows run.**

| row | before | after |
|---|---|---|
| `fonts/device_font_no_ink` | rm, 14 lines | **pass** |
| `visual/edittext/edittext_device_transform_metrics` | rm, 8 | **pass** |
| `visual/edittext/edittext_device_transform_negative` | rm, 41 | **pass** (depends on one choice, see "Two platforms") |
| `avm2/bitmapdata_draw` (image) | fail, 753 at tolerance 128 (limit 600) | **pass**, all 3 checks |
| `avm2/edittext_device_transform_layout` | rm, 20 golden lines | rm, **8**. All 8 are EMBEDDED-font lines, which the brief put off limits |

**"One family, about ten rows" is refuted.** Only these 5 trace rows, `TextFieldTest` and two images depend on a known device-font file. `TextFormat-v7/-v8`, `text/auto_size/*`, `duplicate_font` and `flash_text_TextField2` use fonts carried in a SWF.

## Which font each row uses

| row | font | recorded on | derivable |
|---|---|---|---|
| `device_font_no_ink` | `TestFontNoInk.ttf` | FP32 Linux (capture = golden) | yes, done |
| `edittext_device_transform_layout`, `_metrics` | `TestFont.ttf` | FP32 (s28: golden = Flash) | yes, done |
| `edittext_device_transform_negative` | `TestFont.ttf` | Flash, but NOT the Linux projector: the s28 capture differs on the turned and y-flipped fields | yes, done |
| `bitmapdata_draw`, `bitmapdata_drawwithquality` (images) | `NotoSans.ttf` as serif | upstream says Flash output for the second (`1d1ccc63e`); the first is only labelled "not depend on the default font" (`02a16f8af`) | yes; they were held out and confirm the rule |
| `misc-mtasc.all/TextFieldTest` | `NotoSans.ttf` through the test's `fonts.conf`, so Linux | the s28 capture (18) ran without that `fonts.conf`: another font | 17 of the 17.05 |
| gnash `TextFormat-v7`, `-v8` | **Bitstream Vera Sans, DefineFont2 in `Dejagnu.swf`, imported as `dejafont`** | identical on Linux and Windows for every `getTextExtent` line | yes, but not a device font |
| `flash_text_TextField` | Arial, not in the corpus | FP32 Linux | no file |
| `flash_text_TextField2` | embedded `Times Roman` (14 glyphs) | FP32 Windows | not device metrics: we wrap `FIRST LINE` after two letters |
| `text/auto_size/{width,height,return}` | embedded Droid Sans | not Flash | not device |
| `visual/fonts/duplicate_font` | embedded, two fonts named Impact | not Flash | not device |
| `visual/fonts/device-font` | `tinos.ttf`, `tinos-bold.ttf` | not Flash | file known, golden is Ruffle's |
| `String_path_variable_button` | device `_typewriter`, host font | unknown | no |
| `avm2/loader_events` | no text field or font tag in its main SWF; children not examined | not Flash | no |

## The rule

Flash lays device text out in SCREEN pixels, then converts to field units. With the field's concatenated matrix (a, b, c, d):

1. **Size on the screen** S = size x |d|, never under 2 px. Turned by 90 degrees, d = 0 and S = 2.
2. **Ascent and descent come from `hhea` as it stands**, even with descender 0 and USE_TYPO_METRICS set. `no_ink` (hhea 800/0, typo 800/-200) gives 8, not 10. `lineGap` is not used. `OS/2 usWin*` has the same values in every corpus font file checked for this, so `hhea` against `usWin` is NOT separated.
3. **Rounding: whole screen pixels, not twips.** On Linux ascent and descent each round UP, as FreeType's size metrics do. Each advance rounds to the nearest pixel. Line height is ascent + descent.
4. **Back to the field:** character boxes go through the inverse matrix from the field's top left corner on the screen, so flipped and turned fields report negative sizes. The gutter is 2 LOCAL px.
5. **`getLineMetrics`, `textWidth` and `textHeight` are screen lengths divided by the X scale, heights too.** `metrics.x` is the field's left edge on the stage / X scale + 2 + the line's x.
6. **Right-aligned device text stops 1 SCREEN pixel short** of the right gutter.
7. A new scale lays the text out again (the `center` lines).
8. `getCharIndexAtPoint` uses only a and d: a flipped field misses, a field turned by 90 degrees always answers 0.

### What was held out of the fit

Rules 2 and 3 were first fitted on `no_ink` and TestFont at 10 and 20 px, where up and nearest agree. Then:

- `TextFieldTest`: Noto at 12 px is 9.19 / 2.89. Up gives 10 + 3 + 4 = 17 (golden 17.05); nearest gives 16.
- The s28 Linux capture of `_negative`: TestFont at 2 px is 1.6 / 0.4. Up gives 2 / 1, as captured.
- `bitmapdata_draw`: 753 before, **789 with nearest, 0 of the excess left with up**. `drawwithquality`: 3094 / 3073 before, 3190 / 3154 with nearest, **2932 / 2515 with up**.

### Two platforms

The `_negative` golden needs 2 / 0 at 2 px (nearest) and |d| for a field flipped in y. The Linux FP32 capture has 2 / 1 and treats negative d as no scale (2 px text). Both are Flash; Windows is the likely source of the golden but nobody has run it there.
The prototype rounds up everywhere except in text with no y scale, where it follows the golden. That is a mixture chosen to match the golden, not one platform's rule. Pure Linux rounding loses only this row's flip; I ran that variant.

## Prototype

`avm2_text.c`: `resolve_font` (wrapper), `device_units_to_twips`, `font_ascent/_descent`, `char_advance`, `lc_fixup_line` (right align), `et_global_matrix`, `et_dev_state`, `et_relayout`, `et_layout` (new layout on a new scale), `txt_get_text_width/_height`, `txt_get_line_metrics`, `txt_get_char_boundaries`, `et_line_index_at_point`, `txt_get_char_index_at_point`.
`abc_devicefont.cpp`: `readVMetrics` takes `hhea` for `[fonts.*]` faces only (DefineFont4 and the default Noto are unchanged).

- Rules 1 to 3 apply only to faces declared in `test.toml`. The default Noto stands in for an unknown host font, so its twip metrics stay. I did not price lifting that gate.
- Rules 4 to 8 apply to every AVM2 device field.
- Layout stays in layout twips divided by the scale, so a scale such as 1.5 can be off by a twip.
- Drawing of turned text is unchanged, and so are caret and selection under a scale.

## Price

55 graphics rows run with the change, in two batches: 45 with the nearest-pixel variant, then 13 of the declared-font rows again with the final patch plus 10 new rows. The two variants differ only for declared fonts. Chosen by scanning every AVM2 SWF for device fields with metrics calls, right alignment or a scale. This is not a full suite: **grade with `categories=full`** (recompiler and AVM2).

- **No trace pass lost, no passing image lost.**
- `visual/fonts/device-font` (image, already failing): **711 to 3720**, a loss by count. Its golden is Ruffle's own render, so it cannot say which is nearer Flash (request 3).
- A/B by md5, unchanged: `stage3d_bitmap`, `acid-textfield-scroll`, `flash_text_TextField`, `flash_text_TextField2`, `auto_size/width`, `leading_device_font`, `font_lookup_as3`, `away3d_advanced_shallow_water_demo`.
- Same count as the CI baseline, md5 not compared: `stage3d_texture`, `stage3d_fractal`, `acid-text-5`, `captions`, `duplicate_font`, `definefont4`.
- No-graphics: the three trace flips pass, `device_font_glyph_fallback` and `bitmapdata_draw` pass, `_layout` is `ruffle_matched`.
- Local renders were not compared byte for byte with CI's PNGs. The *before* counts of all seven failing A/B rows checked against the baseline list equal CI's.

## What is left

| row | verdict | completion |
|---|---|---|
| `edittext_device_transform_layout` (8 lines) | HOLD | **right-aligned EMBEDDED text stops 1 TWIP short** (41.95 against 42), the same rule in the embedded unit. One line beside the device case in `lc_fixup_line`. Needs permission to touch embedded text, and pricing of all right-aligned embedded rows |
| gnash `TextFormat-v7`, `-v8` | GO as its own small slot, not implemented (embedded font) | below |
| `TextFieldTest` | HOLD | AVM1 prints 20.3: its default font ignores `[default_fonts]`. Rules 2 and 3 in AVM1 give 17; the last .05 is unexplained (request 2). Conflict: the `TextField-v*` goldens say height 12 for text in the same font, where rounding up gives 13 |
| `flash_text_TextField` (4 lines) | NO-GO | Arial's file |
| `flash_text_TextField2` (9) | not this family | why our embedded `Times Roman` field wraps after two letters |
| `String_path_variable_button`, `loader_events` | NO-GO | host font / golden not Flash |

### `TextFormat-v7/-v8`: cause found

`textFormatGetTextExtent` (`action.c`) calls `ng_findFontIdByName("dejafont")`, which compares font names; `dejafont` is an import name, so it falls back to Noto. The font has ascent 950, descent 241, em 1024 and the SmallText flag. Computed from the file:

- ascent and descent truncated to twips: 11.1 / 2.8 at 12 px, 18.55 / 4.7 at 20 px. Exact.
- each advance rounded UP to a pixel (the SmallText rule we already have as `ng_small_text_ceil_mode`): `Hello` = 9+8+4+4+8 = 33, `aa` 16, `aaa` 24, `oo` 16, `ool` 20 and, at 20 px, 32. Exact.
- heights are lines x 13.9: 73.5 = 5 lines + 4, 125.1 = 9 lines, 152.9 = 11 lines. The 9 and 11 were read off the golden; I did not run the wrap.

Open: whether the imported font's metrics reach the runtime at all (950 does not appear in the test's generated files), so the size may be M, not S.

## For the sibling on `TextField-v6..v8`

- **63 is the whole-pixel advance rule**: `Hello world` in Noto at 12 px, each glyph rounded to the nearest pixel, is 63. We already print 63 for `textWidth`; only the `autoSize = "center"` width gives 60, so that path measures differently.
- **10 against 9 is not explained by it**: the widest glyph, `w`, rounds to 9.

## New unclaimed leads

- FP32 on Linux ignores USE_TYPO_METRICS, unlike Ruffle's FreeType renderer (10.1 in `output.freetype.ruffle.txt`). RvF candidate, capture = the `no_ink` golden.
- `NO_GO_REGISTER.md` lists `TextFormat-v7/8` under device-font metrics: wrong, see above.

## LOCAL ORACLE REQUESTS

1. **FLASH (Linux AND Windows): `w1-device-text-oracle/device_metrics`**, trace, 1 frame, direct. Copy the two fonts named in its `test.toml`; the build command is in `Test.as`. **I could not compile it here**, so there is no SWF. It settles up against nearest per platform, `hhea` against `usWin`, the minimum size, centred odd widths, and angles other than 90.
2. **FLASH Linux: `from_gnash/misc-mtasc.all/TextFieldTest`**, trace, with the test's `fonts.conf` in the temporary HOME's `.config/fontconfig/`. Expected 17.05.
3. **FLASH Linux: `visual/fonts/device-font`**, image, LOW, direct (so that both Tinos files are installed). Compare with the golden and with our render before and after the patch.
4. **FLASH Windows: `visual/edittext/edittext_device_transform_negative`**, trace, with `TestFont.ttf` installed. Compare with the golden.
