# w3-text-edges: where fields and static text are cut, and ids defined twice

## Verdicts

1. **Fields: built, and the lead was only part of it.** Flash does not cut ordinary letters at the field at all: they run over the border and past it, on all four sides. It cuts in four cases only:
   - the line is wider than the field, without word wrap or autoSize: 2 px inside the field, on all four sides;
   - the text is in a device font: also 2 px inside (seen at the left only);
   - the text is "advanced": 3 px outside, on all four sides (below SWF 8 the setting is ignored);
   - the field, or a clip above it, is cached or filtered: at its box and 1 px, on the screen.

   A line that does not fit whole is left out, except the first one shown. The missing corner of the border in AVM2 at LOW is there now. AVM1 fields that autoSize had moved (center, right) had their box in the old place; fixed.
2. **Static text: refuted as stated, built as measured.** The bounds of the tag never cut plain text. The cut seen in `avm{1,2}_text_cxform_child` was the region Flash had repainted. The bounds count in two cases: text that is itself cached or filtered (cut at them), and "advanced" text (cut 3 px outside them). The second explains the top row of `acid-text-6`; its first picture is now within one level of Flash. Static text as a mask (clipDepth) did nothing in AVM1; it masks now.
3. **Taken ids: confirmed for every pair of kinds, and built.** The first definition counts, also when the second comes in frame 2, in AVM1 and AVM2. No movie of the mirrored corpus defines an id twice (3,749 files scanned); only the six `text_cxform` fixtures do.
4. **A device-font field with an alpha in AVM2: not started.** See "Not finished".

**Rows:** the 17 new fixtures pass (all fail on master, two of them because the build breaks on a second definition); no row is lost in the 457 text and picture rows run.

**For the coordinator:** grade with `categories=full` (AVM2 and the recompiler changed), graphics and no-graphics. `include/rendering/text_clip.h` is a header, so no build list changes. The browser build was not linked here (no emcc).

## New files

- `SWFModernRuntime/include/rendering/text_clip.h`
- `ruffle-tests/tests/swfs/regression/_lib/text_edges.py` (generator of the 17 fixtures; uses `avm1_text_cxform_high/create_test_swf.py`)
- 17 fixtures in `ruffle-tests/tests/swfs/regression/`, each with `test.swf`, `test.toml`, `output.txt`, `output.expected.png`: `avm1_field_edges_{v8,v13}_{low,high}`, `avm2_field_edges_{low,high}`, `avm{1,2}_field_cuts_{low,high}`, `avm1_text_bounds_{low,high,v13_high}`, `avm2_text_bounds_{low,high}`, `avm{1,2}_taken_ids`
- in this directory, `w3-text-edges/`: `make_probes.py`, `text_probe_base.py`, `SHA256SUMS`, `probes/*/{output.txt,test.toml}`

Not in the patch (outside its paths), but on the branch: `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end, one sentence corrected in the s34 text entry).

## Before and after

Channels that differ from Flash by more than 20 levels, on one box. *Before* is `origin/master` at `670c0037`; what master gained since (`38475b7f`, mouse and touch input in browser builds, and new CI results) is merged into the branch and does not touch text. *After* is the delivered tree. Every trace passes, except that the two `taken_ids` rows do not compile on master.

| Row | Before | After |
|---|---:|---:|
| `avm1_field_edges_v8_low` | 254,119 | 3,772 |
| `avm1_field_edges_v8_high` | 258,914 | 5,457 |
| `avm1_field_edges_v13_low` | 253,734 | 466 |
| `avm1_field_edges_v13_high` | 252,607 | 744 |
| `avm2_field_edges_low` | 232,328 | 3 |
| `avm2_field_edges_high` | 233,814 | 442 |
| `avm1_field_cuts_low` | 100,382 | 247 |
| `avm1_field_cuts_high` | 100,824 | 392 |
| `avm2_field_cuts_low` | 120,384 | 4,641 |
| `avm2_field_cuts_high` | 115,296 | 128 |
| `avm1_text_bounds_low` | 41,102 | 470 |
| `avm1_text_bounds_high` | 43,923 | 0 |
| `avm1_text_bounds_v13_high` | 42,714 | 528 |
| `avm2_text_bounds_low` | 19,515 | 535 |
| `avm2_text_bounds_high` | 19,962 | 528 |
| `avm1_taken_ids` | does not compile | 0 |
| `avm2_taken_ids` | does not compile | 1,152 |
| `avm1_text_cxform_low` | 624 | 0 |
| `avm1_text_cxform_high` | 684 | 28 |
| `avm1_text_cxform_child` | 2,758 | 2,382 |
| `avm2_text_cxform_low` | 742 | 0 |
| `avm2_text_cxform_high` | 684 | 28 |
| `avm2_text_cxform_child` | 2,758 | 2,382 |
| `avm2_text_high` (all levels) | 45 | 36 |
| `from_shumway/acid/acid-text-6` `output` (all levels) | 42 | 18 |
| `from_shumway/acid/acid-text-6` `frame5` (all levels) | 447 | 360 |
| `from_shumway/acid/acid-textfield-scroll` (all levels) | 3 | 0 |
| `text/auto_size/height`, `return`, `width` (all levels) | 3, 12, 18 | 0, 0, 0 |

What is left in each fixture is named in its `test.toml`. The large counts at tolerance 0 are differences of one level.

Rows with a budget that got lower: the six `text_cxform` fixtures (past 20: 640, 700, 760, 700 to 0, 30, 0, 30; the two `child` ones 2,800 to 2,400) and `avm2_text_high` (45 to 36). The 2,382 left in each `child` fixture are the letters Flash had not repainted.

## Checks

- **Text rows:** the 147 rows of the corpus and of `regression/` that show text, all rebuilt with `--recompile`, compared with master by verdict and by picture (md5): 133 the same, 14 moved, all towards Flash or within the pass, none lost. 15 rows fail, and the same 15 fail on master.
- **Canary:** The other 310 rows with a picture in `avm1`, `avm2`, `visual` and `from_shumway` were run on the patch and compared with the graded results on master: 289 pass and 21 fail, the same ones. The 17 fixtures are appended to `render_canary_tests.txt`. The full canary set and the rows of `regression/` without text were not run here.
- **No-graphics:** six headline rows built and run without graphics (`avm{1,2}_taken_ids`, `avm1_field_edges_v8_low`, `avm2_field_cuts_high`, `avm{1,2}_text_cxform_low`): the traces pass.

## Expected-flip ledger

- **Traces:** none.
- **Pictures, new rows:** the 17 fixtures pass.
- **Pictures, pass to pass with other bytes:** the six `text_cxform` fixtures, `regression/avm2_text_high`, `from_shumway/acid/acid-textfield-scroll`, `text/auto_size/{height,return,width}`, `visual/edittext/edittext_underline` and `edittext_underline_scale2` (0 and 12 channels as before).
- **Still failing, but closer:** `from_shumway/acid/acid-text-6` (`output` 42 to 18 channels, all by one level; `frame5` 447 to 360); `visual/filters/bevel_{full,inner,outer}` and `glow_with_alpha_strength` (6 channels each).
- **Losses expected:** none. Any other text row that changes should be read against the four field rules above.

## How it works

- **`text_clip.h`** holds the rules: which cut a field gets, the cut of a cached field and of a cached static text. AVM1 (`tag.c` `textfield_render_cb`), AVM2 (`avm2_display.c` `avm2_render_text`) and `draw()` (`avm2_cpu_raster.c`) all ask it.
- **At HIGH the cut may fall inside a pixel.** At LOW it goes to whole pixels: the field's place first, then the edge from there, halves to even. The box of a field that cuts is placed the same way. So at LOW AVM1 lays out a field with a box twice per frame, to learn whether it cuts.
- **The recompiler** (`swf.cpp` `definesCharacter`, `abc_timeline.cpp`) skips a definition tag whose id is taken.
- **Whole-pixel advances at LOW** now apply only to fonts with the SmallText flag, as at HIGH.
- An input field counts as too wide earlier: Flash cuts a 28 px text in 36 px of room and not in 38. 9 px is used.

## Not finished

- **Item 4** (box of a device-font field with an alpha, AVM2, off by one level): not started. It needs one probe with several alphas and ground colours at LOW and HIGH, then the rounding in `avm2_render_textbox`.
- **Static text in a clip that is cached or filtered** is cut only by its own cache or filter, not by the parent's. The probes have no such row.

## New unclaimed leads

1. **AVM2 "advanced" letters that overlap** are lighter at their edges at LOW than in Flash (`avm2_field_cuts_low`, rows 2, 4 and 8; 4,641 channels, the largest leftover).
2. **In a SWF 8 movie `hscroll` moves a line only to the start of a letter** (`avm1_field_edges_v8_*`, row 10): 1 and 2 do nothing, 5 goes to the next letter. SWF 13 is exact by pixel.
3. **A filter on an AVM1 sprite leaves out the text field in it** (`avm1_field_edges_*`, row 21 column 2).
4. **A glow on static text with empty bounds** is not drawn in Flash; the text is (`avm*_text_bounds_*`, row 3 column 9).
5. **A bitmap character placed by the timeline in AVM2** shows nothing in Flash; ours draws it (`avm2_taken_ids`, row 7).
6. **AVM1 fields whose bounds start at .5 px** stand one pixel too far right at LOW (`avm1_field_edges_v13_low`, row 15).
7. **Border lines of turned and skewed fields** at LOW (`avm1_field_cuts_low`, row 5).
8. **At HIGH Flash inks one more column of a letter that starts at x = -8** (`*_field_edges_*high`, rows 0 to 4, column 2).
9. **`BitmapData.draw()` at HIGH** cuts a field at whole pixels; the stage cuts inside the pixel.

## LOCAL ORACLE REQUESTS

None is needed to land this. Two would settle what is assumed:
- FLASH, image, `direct_shot.py`, LOW and HIGH: an input field with letters of 12, 24 and 48 px, the field from 0 to 40 px wider than its text in steps of 2 px. It tells whether the 9 px of an input field grow with the font.
- The same for a device-font field whose letters pass each of the four edges. Only the left one is measured.

No movie for these is on the branch yet.
