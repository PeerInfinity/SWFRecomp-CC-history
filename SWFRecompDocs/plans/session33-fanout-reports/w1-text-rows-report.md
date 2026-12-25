**SECOND DELIVERY** (replaces commit `8b9055ad`, whose patch was made against an older master and would have undone `b45faa5e`; the results are the same).

# w1-text-rows: text pictures that still fail

Status: final. The branch is merged with master `7dddf4c9`, and the patch applies to that.

## Verdicts

1. **`edittext_selection_color`, `air`: GO.** It was a harness gap. The 8 `air` pictures are now made in an AIR build and all pass (largest difference 4); the 8 `flash` ones still pass.
2. **"Device text of the recording host cannot be reproduced" is refuted.** Flash on Linux draws FreeType's hinted bitmaps on whole-pixel pens. With the capture's faces declared, all of them free fonts,
   **7 rows match Flash Player 32 within their own tolerances and limits**: `device-font`, `flash_text_TextField`, `hardwrap`, `MaskTest-2`, `stylesheet`, `captions`, `font_lookup_as3`.
   They flip only with the golden and `test.toml` swaps in `w1-text-rows/flash_fixes/`. ⚠️ **These 7 need the maintainer's ruling**: `flash_fixes/README.md` rule 4 leaves goldens that depend on the host's fonts alone.
3. **`style_changes_in_html`: GO, by a golden swap that needs no ruling** (embedded fonts, Ruffle's golden). We now have 0 channels off FP32. We painted `0xFF99CC` one level too dark, as Ruffle does.
4. **`definefont4`: 15,975 wrong channels to 3,474, still failing.** We drew no TLF text at all; it is now wrapped, placed and drawn.
5. **The 10 FlashType rows: HOLD.** Embedded text, not device text. Six have Flash goldens; tolerance 0 needs Flash's exact distance field.
6. **Nothing else flips.** Per row below.

## Before landing: what the coordinator has to do

- **CI needs `libfreetype-dev`.** Add it to `pkgs` in `.github/actions/graphics-apt-deps/action.yml`, or confirm that the runner image has it (I could not check; the file is outside my patch paths).
  Without it the harness prints a WARNING and draws outlines, and **`regression/avm1_textfield_layout_v8` fails**, because I lowered its limit from 2,100 to 700.
  Pictures were matched with FreeType 2.13.2; another version can move single levels.
- **Grade with `categories=full`** (AVM2 runtime), `images=true`, graphics and no-graphics. The recompiler does not change.
- **Swaps:** copy `w1-text-rows/flash_fixes/{fonts,from_shumway,text,visual}` over `ruffle-tests/flash_fixes/`, and merge `fixes-to-add.json` into `fixes.json`: 15 entries, of which
  `from_shumway/flash_text_TextField` `test.toml` replaces the existing one. Without the ruling, take only the `text/style_changes_in_html` entry. Then run `scripts/generate_upstream_reports.py`; I have not run it.
- **Take `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` from the branch** (three sections at the end; not in the patch).

## New files

In the patch:
- `SWFModernRuntime/src/rendering/device_freetype.c`, `SWFModernRuntime/include/rendering/device_freetype.h`: device text with FreeType. **Deliberately not in CMakeLists or the Emscripten build**: `verify_output.py` adds the
  `.c` file only for a test whose `test.toml` says `device_font_renderer = "freetype"`, and the runtime refers to it through weak symbols. Every other build is unchanged and links no FreeType.
- `ruffle-tests/tests/swfs/regression/avm1_textfield_layout_v8/SerifMetricSubset.ttf` (changed, binary): it has its hinting now.

On the branch only, under `SWFRecompDocs/plans/session33-fanout-reports/w1-text-rows/`:
- `flash_fixes/`: 8 goldens, 7 `test.toml`, 8 font subsets with `LICENSES.txt`, `fixes-to-add.json`.
- `avm1_partial_line/`: `create_test_swf.py`, `test.swf`, `test.toml` for request 1.

## 1. One line per row

LNX / WIN = Flash Player 32 captures. Counts are channels over the row's tolerance on the unpatched tree.

| row | golden | font | what differs | verdict |
|---|---|---|---|---|
| `acid-text` | Ruffle (18,522 from LNX; we are 10,077 from it) | embedded DefineFont3, FlashType | glyph edges | HOLD; golden candidate |
| `acid-text-4` | Flash | embedded, FlashType | glyph edges | HOLD |
| `acid-text-5` | neither: 162,135 from LNX, 68,543 from WIN | embedded, FlashType | glyph edges, whole page | HOLD; golden candidate, but the platforms differ |
| `acid-text-6` `frame5` | Ruffle (327 from Flash; we are 339) | embedded, FlashType | glyph edges | HOLD; golden candidate |
| `acid-text-6` `output` | Flash (s32 swap) | embedded, FlashType | glyph edges | HOLD |
| `acid-text-escape` | Flash | embedded, FlashType | glyph edges | HOLD |
| `acid-text-x` | Flash (s32 swap) | embedded, FlashType | glyph edges | HOLD |
| `acid-textfield` | Flash | embedded, FlashType | glyph edges | HOLD |
| `acid-chars` | Ruffle (3,024 from Flash; we are 1,473) | embedded, FlashType | glyph edges | HOLD; golden candidate |
| `duplicate_font` | Ruffle (8,070; we are 5,826; LNX = WIN) | embedded, FlashType | glyph edges | HOLD; golden candidate |
| `sprite_with_frames` | Flash | embedded, FlashType | the two "Frame 1" labels | HOLD |
| `style_changes_in_html` | Ruffle (24,446 from Flash) | embedded, plain | **colour, one level** | **fixed; swap** |
| `definefont4` | Flash (LNX = WIN) | embedded DefineFont4 (Exo 2) | **no text at all** | **mostly fixed**; the rest HOLD |
| `device-font` | Ruffle | device, Tinos (Liberation Serif) | glyph shape, pen | **fixed; swap (ruling)** |
| `flash_text_TextField` | Flash, Windows-like | device, Arial | face, glyph shape | **fixed; swap (ruling)** |
| `hardwrap` | Flash, Windows-like | device, `_sans` | face, glyph shape | **fixed; swap (ruling)** |
| `MaskTest-2` | Flash, Windows-like | device, `_sans` | face, glyph shape | **fixed; swap (ruling)** |
| `stylesheet` | Flash, Windows-like | device, Times New Roman | face, glyph shape, **kerning** | **fixed; swap (ruling)** |
| `captions` | Flash, Windows-like | device, Arial Bold Italic | face, and **line position: 4 px too low** | **fixed; swap (ruling)** |
| `font_lookup_as3` | Ruffle | device, unnamed and unknown faces | face, advances | **fixed; swap (ruling)** |
| `String_path_variable_button` | Ruffle | device, `_typewriter` | glyph shape | 89 px one level off: HOLD |
| `edittext_scroll` (2) | Ruffle | device, `_sans` | glyph shape | needs a capture with input |
| `match_style`, `fallback_preferences` | Ruffle | embedded, plain | glyph edges | needs a capture at LOW |
| `mouse_events_visible_enabled` | Ruffle | **not text**: a rectangle one px off | edge | needs a capture with input |
| `Video-EmbedSquareTest` | Flash, within tolerance | embedded, HIGH | glyph edges | slot `w1-high-text` |
| `edittext_selection_color` `air` (8) | Ruffle's test, AIR colours | embedded | picture never made | **fixed** |

**The old claim, tested:** "device text of the recording host" holds for 9 rows (the 7 above, `String_path_variable_button`, `edittext_scroll`), and for none of them is the picture out of reach. The FlashType rows,
`style_changes_in_html`, `definefont4`, `match_style` and `fallback_preferences` use fonts carried in the SWF.

## 2. What the patch changes

Changes for every build:
1. **AVM1 text colour** (`tag.c` `textfield_glyph_render_cb_impl`): the exact byte, not `Fixed8`. FP32: `style_changes_in_html`, and the W1 probe of s29.
2. **The empty line behind `</p>` under a style sheet** (`avm2_text.c` `spans_from_html`) keeps the paragraph's font. FP32, Linux and Windows: `captions`.
3. **TextLine of a DefineFont4 face** (`avm2_text.c` `tl_wrap`, `avm2_textline_collect_glyphs`, `tl_get_baseline_position`; `avm2_display.c` `avm2_render_textline`): breaks at `width`, is drawn, and answers
   `getBaselinePosition` for the ascent and the descent. FP32: `definefont4`. The line keeps its text, face and colour, because TLF releases its lines and leaves them on the stage.
4. **`embedFonts` without such a face in the movie:** laid out, not drawn (`avm2_edittext_collect_glyphs`). FP32: `font_lookup_as3`. It shows only where a test declares a device face.
5. **AIR builds** (`SWF_RUNTIME_AIR`): selection colours, and `Capabilities.playerType` is "Desktop".

Only for tests with `device_font_renderer = "freetype"`: bitmaps, whole-pixel pens, hinted advances, no kerning, and the names `_sans`, `_serif`, `_typewriter` (AVM1: `tf_ft_face`, `tf_ft_push`, `tf_ft_flush`; AVM2: `avm2_render_device_ft`).
This also draws the device text of `regression/avm1_textfield_layout_v8`, the lead in the brief.

In `verify_output.py`: a subtest that asks for the AIR runtime gets a build of its own (`_main_build_key`, `_comparison_build_key`, `_rerun_subtest_variants`); `get_freetype_fonts`.

## 3. Before and after

Same box, `origin/master` `2ebe3ad2` against the delivered tree. Channels over tolerance / limit. **Every trace passes on both sides.**

| row | before | after | after, with the swap |
|---|---|---|---|
| `edittext_selection_color` `air` (8) | not produced | **pass** | |
| `edittext_selection_color` `flash` (8) | pass | pass | |
| `style_changes_in_html` | 5,802 / 0 | 24,446 / 0 (golden is Ruffle's) | **pass**, 0 |
| `device-font` | 3,720 / 3 | same | **pass**, 0 |
| `flash_text_TextField` | 969 / 0 | same | **pass**, 0 |
| `hardwrap` | 3,099 / 0 | same | **pass**, 0 |
| `MaskTest-2` | 7,162 / 0 | same | **pass**, 0 (largest difference 2, tolerance 3) |
| `stylesheet` | 2,089 / 0 | same | **pass**, 0 (4, tolerance 5) |
| `captions` | 6,528 / 0 | 8,820 / 0 | **pass**, 0 (2, tolerance 3) |
| `font_lookup_as3` | 16,488 / 72 | same | **pass**, 0 (1, tolerance 1) |
| `definefont4` | 15,975 / 0 | **3,474** / 0 | |
| `avm1_textfield_layout_v8` | pass, 1,995 / 2,100 | pass, **669 / 700** | |
| `String_path_variable_button` | 78 / 12 | same | 267 / 12, all one level (not proposed) |
| `acid-text`, `-4`, `-5` | 17,874, 36,702, 398,574 / 6 | same | |
| `acid-text-6` `frame5`, `output` | 261, 8,565 | same | |
| `acid-text-escape`, `-x`, `acid-textfield`, `acid-chars` | 4,350, 3,834, 10,343, 2,916 | same | |
| `duplicate_font`, `sprite_with_frames` | 8,028, 4,624 | same | |
| `match_style`, `fallback_preferences` | 4,179, 25,647 / 6 | same | |
| `edittext_scroll` .01, .02 | 287 / 5, 289 / 5 | same | |
| `mouse_events_visible_enabled`, `Video-EmbedSquareTest` | 3,610, 732 | same | |

The swap column was measured with the files in `w1-text-rows/flash_fixes/`, font subsets included, laid out as the swap will be.

## 4. Checks

- **Render canary** (`2ebe3ad2` against the patch on the same base, 279 tests, 340 pictures): 336 identical, 4 moved, no status change on either axis. The 4 are `avm1_textfield_layout_v8`, `style_changes_in_html`,
  and, by one level from the exact text colour, `from_shumway/avm1/text-bind` and `regression/avm1_edittext_rotated_color`. I added `visual/definefont4` to the list, which could not see a TextLine.
- **39 neighbours**, 12 of them in `regression` (AVM2 style sheets, missing embedded faces, font lookup, selection, underline, justify, turned and scaled text), before and after: 77 results, all the same.
- **AVM1 rows whose text can hold a colour the new rule changes** (12, found by scanning the SWFs): no pass lost, and no count changed except in `style_changes_in_html` and `avm1_textfield_layout_v8`.
- **TextBlock and TextLine traces** (18 rows, `regression/avm2_textline_recreate_reset` among them): all pass.
- **AIR rows** (`system_capabilities_player_type`, `air_datagram_socket`, `air_ifilepromise`, `air_hidden_lookup`, `native_menu_basic`): all pass.
- **No-graphics** (15 rows; `avm2_text.c`, `action.c` and `ng_shared.c` are shared): all traces pass.
- **After the merge with `93dea42f`:** the 27 headline rows give the same results as before it, and the 8 swap rows pass.
- **After the second merge, with `7dddf4c9`:** 6 rows that my code touches (`definefont4`, `edittext_selection_color`, `style_changes_in_html`, `captions`, `avm1_textfield_layout_v8`, `textline_metrics`), 2 swap rows and 2 no-graphics rows give the same results.
- **Not run: a browser build** (no Emscripten here). Only the linking question was tested: with `clang` and `wasm-ld`, an absent weak function links and compares as NULL.

## 5. EXPECTED-FLIP LEDGER

**Patch alone**

| row | trace | pixels |
|---|---|---|
| `visual/edittext/edittext_selection_color`: `air.focused_1` to `_7`, `air.unfocused` | pass, stays | missing -> **pass** (8 pictures) |
| `text/style_changes_in_html` | pass, stays | fail, 5,802 -> 24,446 until its swap |
| `from_shumway/captions` | pass, stays | fail, 6,528 -> 8,820 until its swap |
| `visual/definefont4` | pass, stays | fail, 15,975 -> 3,474 |
| `regression/avm1_textfield_layout_v8` | pass, stays | pass, 1,995 -> 669, new limit 700 |
| `from_shumway/avm1/text-bind`, `regression/avm1_edittext_rotated_color` | pass, stays | pass, same counts; text one level brighter |

Pass to fail: none. **With the swaps**, fail to pass on the pixel axis: `text/style_changes_in_html`, and after the ruling `visual/fonts/device-font`, `visual/fonts/font_lookup_as3`, `from_shumway/captions`, `flash_text_TextField`,
`hardwrap`, `MaskTest-2`, `stylesheet`. Any other picture that moves is not mine.

## 6. Not finished, with the mechanism

- **`definefont4`, 1,158 px left:** the font's "fi" ligature (GSUB), after which the second line sits 1 px to the left; kerning (GPOS); and CFF stem hinting of the lower-case letters. The first capital, "T", is exact. The recompiler drops all three tables.
- **FlashType rows:** our field is an approximation of Flash's; glyphs without ascenders are up to 0.4 px off and need the alignment zones at run time. At tolerance 0 no row flips before the field is exact.
- **`String_path_variable_button`, 89 px, one level:** Flash blends `dst * (256 - a) >> 8`, cut; the GPU rounds. A two-pass blend made this row (678) and `device-font` (4,029) worse and was dropped. It needs a shader that reads the destination.
- **AVM1 lines that partly fit:** soft-wrapped fields already hide them. For hard breaks no capture exists; request 1. The change is the condition `sb_n > 0` at `cull_from` in `textfield_glyph_render_cb_impl`, plus line heights for fields that mix sizes.
- **Real-time builds** keep outlines for device text. FreeType there would add a library to the browser build; not proposed.

## 7. New unclaimed leads

1. **`flash_fixes/from_shumway/flash_text_TextField/SansMetricSubset.ttf` lost its hinting** when it was cut. Its metrics are right, its FreeType bitmaps are not. `flash_fixes/fonts/MetricSansSubset.ttf` here replaces it.
2. **AVM2 `BitmapData.draw` of a TextLine** still draws nothing (`avm2_bitmap.c` knows only TextField and StaticText).
3. **`NO_GO_REGISTER.md`** lines to correct: the device-font family (verdict 2), and `definefont4` (now 3,474; mechanism above).
4. **`flash_fixes/README.md` rule 4** calls device fonts unreproducible. That is true of Windows' faces, not of Linux Flash with free ones.

## LOCAL ORACLE REQUESTS

1. **`w1-text-rows/avm1_partial_line/test.swf`** (200 x 200, one frame, sets `_quality` LOW itself), Linux, direct, trace and picture. Question: is the line that only partly fits painted when the lines end in hard breaks?
   The capture host needs Liberation Serif as Times New Roman, as before. The `test.toml` beside it becomes the fixture, with `SerifMetricSubset.ttf` from `avm1_textfield_layout_v8`.
2. **`fonts/embed_matching/{match_style,fallback_preferences}` at LOW.** The AVM2 root ignores `quality=low`; set `stage.quality = "low"` in the SWF, or wrap it. Embedded fonts, so no `test.toml` line changes.
3. **`visual/cache_as_bitmap/edittext_scroll` with its input replayed.** The captures we have show "Test text" before any input; with these lines ours has the same glyphs in the same places, but 682 channels are 1 or 2 levels off (I suspect the filter's surface), so the row
   comes close and does not pass yet:
   ```toml
   [player_options]
   device_font_renderer = "freetype"
   with_renderer = { optional = false, quality = "low" }

   [default_fonts]
   sans = ["Host Sans"]

   [fonts.flash0]
   family = "Host Sans"
   path = "../../../../../flash_fixes/fonts/HostSansSubset.ttf"
   bold = false
   italic = false
   ```
4. **`avm1/mouse_events_visible_enabled` with its mouse input replayed**, LOW. Not text; is the rectangle one px off in Ruffle's golden or in ours?

The `test.toml` lines of the 7 rows of verdict 2 are the files in `w1-text-rows/flash_fixes/`; they need no new capture. No font has to be installed: DejaVu and Liberation were the faces of the Linux captures.
