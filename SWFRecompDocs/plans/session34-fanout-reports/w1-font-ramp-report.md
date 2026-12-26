# w1-font-ramp: the levels of "advanced" text by font name

**SECOND DELIVERY** (the first patch, in commit `cdcda375`, was made against a master one commit older and would undo that commit; use this one).

Status: final. Base: `origin/master` `f2d065a2`, merged. The *before* figures are of `0a73f053`, two commits earlier; the *after* figures of the table and the fixtures were run again on the merged tree. Grade request: `categories=full` (AVM2 runtime changed), graphics and no-graphics (`tag.c` and `ng_shared.c` are shared).

## Verdicts

1. **Flash knows fonts by name: 43 names out of about 1,290 tried have a table of levels of their own.** "Impact" is one. The name replaces the levels only; the place of the glyphs and their outlines stay. The renamed `duplicate_font` movies follow the known thick and medium ramps.
2. **Implemented in one place** (`font_ramps.h`) for AVM1, AVM2, fields and static text. Against Flash's own LOW capture `duplicate_font` goes from 6,105 wrong channels to 84. The probe sheets go to 157 to 720 wrong channels of 3 million, all off by 1.
3. **Two more rules came out of the captures and are implemented:** light text has tables of its own, and Flash mixes a level with the ground by a rule the blend unit cannot follow. Together they take `sprite_with_frames` from 3,983 to 3 and `acid-text-6` from 6,735 to 42.
4. **For most of the priced rows a name explains nothing.** `acid-text-4`, `-5`, `-x`, `-escape`, `acid-chars`, `acid-color-0` and `flash_text_TextField2` do not change by a single channel. See "The priced rows".
5. **No row changes its verdict, trace or pixel.** `sprite_with_frames` still fails: one pixel, a corner of a stroke, not text.

## New files

- `SWFModernRuntime/include/rendering/font_ramps.h` (header only, on the include path already: nothing to add to `verify_output.py`, CMake or the Emscripten lists)
- `ruffle-tests/tests/swfs/regression/`: `avm2_text_ramps_names`, `avm2_text_ramps_names_b`, `avm2_text_ramps_styles`, `avm2_text_ramps_colors`, `avm2_text_ramps_colors_white`, `avm1_text_ramps`, `avm1_text_ramps_static` (each `test.swf`, `test.toml`, `output.txt`, `output.expected.png`)
- Beside this report: `w1-font-ramp/` (five probe scripts, `w7_make_probes.py`, `SHA256SUMS*`, and `cells.txt`, `output.txt`, `test.toml` per movie)

Changed: `render_webgpu.c`, `avm2_cpu_raster.c`, `avm2_display.c`, `ng_shared.c`, `tag.c`, `tag.h`; `regression/README.md`; three rows at the end of `render_canary_tests.txt`; an entry at the end of `RUFFLE_VS_FLASH_DIFFERENCES.md`; lower limits in `avm1_advanced_text` (3,834 → 3,293; 3,317 from this patch, the rest from `38954d7e`) and `avm2_advanced_text` (3,644 → 3,174).

## What Flash does

A level is `floor(255 (d - lo) / (hi - lo))`, d = distance to the outline in px. `lo` and `hi` are linear between sizes in pt; thickness and sharpness shift them as before.

**The five `duplicate_font` movies** (12 px; exact edge pixels / all edge pixels, the rest one level off):

| movie | line 1 (hint thick) | line 2 |
|---|---|---|
| `orig` (both Impact) | -.29 / .77, 767 / 778 | -.29 / .77, 845 / 855 |
| `same` (both Imqact) | -.42 / .56, 725 / 738 | -.42 / .56, 803 / 813 |
| `first` (line 1 Imqact) | -.42 / .56, 725 / 738 | Impact with hint medium: -.29 / .77, 624 / 627 |
| `second` (line 2 Imqact) | -.29 / .77, 767 / 778 | hint medium: -.42 / .56, 712 / 717 |
| `two` | -.42 / .56, 725 / 738 | -.42 / .56, 712 / 717 |

**Names.** A name with a table wins over the hint. It must match in every letter and blank ("impact" and "Impact Regular" have none), and it is the one in DefineFont3, not in DefineFontName. The 43:
Andale Mono IPA, Arial, Arial Black, Arial Italic, Bell MT, Bernard MT Condensed, Bodoni MT, Calisto MT, Castellar, Centaur, Century Gothic, Century Schoolbook, Comic Sans MS, Courier New, Curlz MT, Engravers MT, Felix Titling, Footlight MT Light, Forte, Garamond, Georgia, Gill Sans MT, Helvetica, Impact, Imprint MT Shadow, Lucida Console, Lucida Sans Regular, Matura MT Script Capitals, OCR A Extended, Old English Text MT, Onyx, Palace Script MT, Perpetua, Perpetua Titling MT Light, Rockwell, Script MT Bold, Tahoma, Times New Roman, Trebuchet MS, Tw Cen MT, Verdana, Webdings, "default".
The last round's 385 names had none, but a name nobody tried can still have one.

**Styles.** Italic alone changes Arial, Times New Roman and Georgia. Bold italic counts as upright.

**Light text** has other tables. Text is light when .3 r + .59 g + .11 b > 200, taken after the colour transform and alpha, per run (200.0 is dark, 200.55 light). The ground does not count.

**The mix with the ground**, level l of 0 to 255: `ground + ((colour - ground + (ground == 255 ? 1 : 0)) * l >> 8)`. Fits 12,528 of 12,528 channel values in the two colour sheets.

AVM1 and AVM2, fields and static text, and all three grid fits follow the same tables.

## Before and after

Same box, graphics mode, wrong channels (largest difference). All traces pass before and after.

| row | before | after | limit | verdict |
|---|---|---|---|---|
| `visual/fonts/duplicate_font`, upstream golden | 8,292 (255) | 8,079 (255) | 0 | FAIL, FAIL |
| the same against Flash's LOW capture (`orig`) | 6,105 (122) | **84** (80) | - | - |
| `same` / `first` / `second` / `two`, LOW captures | 123 / 2,400 / 2,937 / 129 | 123 / **123** / **114** / 129 | - | - |
| the five at HIGH (`orig`, `same`, `first`, `second`, `two`) | not measured | 84 / 87 / 108 / 114 / 114 | - | - |
| `avm2/sprite_with_frames` | 3,983 (111) | **3** (111) | 0 | FAIL, FAIL |
| `acid/acid-text-6` output | 6,735 (28) | **42** (38) | 0 | FAIL, FAIL |
| `acid/acid-text-6` frame5 | 276 (255) | 447 (254) | 0 | FAIL, FAIL |
| `acid/acid-textfield` | 7,259 (254) | 5,443 (254) | 0 | FAIL, FAIL |
| `acid/acid-textfield-scroll` | 3 (182) | 3 (207) | 600 | PASS, PASS |
| `acid/acid` (first four checks) | 0 (14) | 0 (2) | 360 | PASS, PASS |
| `acid/acid-text` | 18,954 | 18,954 | 0 | FAIL, FAIL |
| `acid/acid-text-4` | 1,611 | 1,611 | 0 | FAIL, FAIL |
| `acid/acid-text-5` | 350,526 | 350,526 | 6 | FAIL, FAIL |
| `acid/acid-text-x` | 894 | 894 | 0 | FAIL, FAIL |
| `acid/acid-text-escape` | 560 | 560 | 0 | FAIL, FAIL |
| `acid/acid-chars` | 3,075 | 3,075 | 0 | FAIL, FAIL |
| `acid/acid-color-0` | 25,911 | 25,911 | 3 | FAIL, FAIL |
| `flash_text_TextField2` | 0 (1) | 0 (1) | 10 | PASS, PASS |
| `visual/fonts/glyph` | 0 | 0 | 0 | PASS, PASS |
| `away3d_advanced_shallow_water_demo` | 3,612 (251) | 3,678 (251) | 400 | FAIL, FAIL |

**New fixtures** (Flash goldens, HIGH; every difference is 1; the limit is this distance):

| row | wrong channels |
|---|---|
| `avm2_text_ramps_names` (master: 24,975, max 93) | 645 |
| `avm2_text_ramps_names_b` | 648 |
| `avm2_text_ramps_styles` | 633 |
| `avm2_text_ramps_colors` | 157 |
| `avm2_text_ramps_colors_white` | 289 |
| `avm1_text_ramps` | 231 |
| `avm1_text_ramps_static` | 720 |

**The size sheets** (static text) judge the tables between the nodes. Our static text in movies below version 13 stands half a pixel off Flash's, which is `w1-text-ties`' subject, so I measured them once with that shift switched off in a copy (not delivered): 99 to 591 wrong channels, at most 1 off, on six sheets; `new_light`, `sizes_light_2`, `end_light` 330 to 726 with 2, 2 and 12 px further off; below 6 pt `small_dark` 435 and `small_light` 3,684, with 10 and 74 px further off. In the delivered tree these sheets still fail by place (58,000 to 212,000 channels); they are not fixtures.

**Regression suite:** 59 argued rows on the tree merged with `38954d7e` (all 19 existing "advanced" and embedded-text rows, and 40 on blends, layers, group alpha, scan edges, masks, `BitmapData.draw`, LOW text): all pass. Most of these limits are the measured distance, so a row that got worse would fail.
**No-graphics:** `avm1_text_ramps_static` and `avm2_text_mask` pass (trace).
**Canary:** the full `render_canary.py` capture was **not** run; the brief says not to wait for it. The 59 rows stand in for it.
**Browser link: not checked.** There is no emcc here. The shaders of `MSAA_SAMPLES == 1` and of HIGH changed; please build `graphics/three_boxes wasm --graphics`.

## The priced rows

| row | fonts | does a name explain what is left? |
|---|---|---|
| `acid-text` | Tahoma, MetaBold-Roman | No. Tahoma has a table, but it is the medium one its hint gives already. Against Flash's capture 4,149, not 18,954. |
| `acid-text-4` | Futura Medium | No table. Four glyphs 1 px off (s33 `w7-align-zones`). |
| `acid-text-5` | InputMono | No table. |
| `acid-text-6` | InputMono | No table; its text is light, which explains nearly all of it. Left: 8 px of row 474, which Flash cuts off and we draw, and 6 px off by 1. |
| `acid-textfield` | InputMono | No table; light text and the mix with the ground explain a quarter. The rest is mostly large differences. |
| `acid-text-x`, `acid-color-0` | "Verdana Bold" | That name has none (only "Verdana"). |
| `acid-text-escape`, `acid-chars` | "Arial Bold" | That name has none. |
| `flash_text_TextField2` | "Times Roman" | That name has none; exact within its limit. |
| `sprite_with_frames` | Times New Roman | **Yes**, with the mix. |
| `away3d_advanced_shallow_water_demo` | Verdana, PF Ronda Seven | Verdana has a table, but the text stands about 1 px right of and below the golden's, so levels cannot be judged there. |

`acid-color-0` against Flash's capture: 20,049 channels, none more than 23 off. I did not look for the cause.

## Expected-flip ledger

- **Trace:** none.
- **Pixel verdicts of existing rows:** none.
- **New rows, all PASS (trace and pixel):** `avm1_text_ramps`, `avm1_text_ramps_static`, `avm2_text_ramps_colors`, `avm2_text_ramps_colors_white`, `avm2_text_ramps_names`, `avm2_text_ramps_names_b`, `avm2_text_ramps_styles`.
- **Pictures that change without a verdict:** the rows whose figures differ above, `avm1_advanced_text`, `avm2_advanced_text`, and any row with "advanced" text that is light, coloured or in a named font.

The AVM2 name sheets take 5 to 8 s each on this box with a software GPU. With eight tests at once and three ticks they ran into the 30 s limit; they have one tick now.

**Losses:**
- `acid-text-6` frame5, 276 → 447 channels. Its golden has only the levels 0 and 255, which Flash's "advanced" text does not. There is no Flash capture of frame 5. The text there is about 2 px high, below the smallest size I read (3 px).
- `away3d_advanced_shallow_water_demo`, 3,612 → 3,678, in the misplaced line of text.
- `acid-textfield-scroll`: the largest difference goes from 182 to 207, still 3 channels.

## `flash_fixes` candidates (I did not edit `fixes.json`)

- `visual/fonts/duplicate_font` `output.expected.png` → `pre-launch-oracles/duplicate_font/orig/flash.low.png`. It would still fail, by 84 channels: one glyph stands 1 px off.
- `acid/acid-text` and `acid/acid-chars`: we are at 4,149 and 726 against `session27-fanout-reports/golden-provenance/`, and at 18,954 and 3,075 against the goldens. The quality of those captures is for the coordinator to confirm.
- `acid/acid-text-6` `frame5.expected.png`: needs a capture of frame 5 at LOW first.

## Not finished

- **Georgia italic, light, below 6 pt:** the ends step from -.725 / .025 (5.25 pt and less) to -.745 / .105 (6 pt). Where between is not known. Completion: one light sheet of Georgia italic at 5.25 to 6 pt in steps of .05.
- **12 px of "Perpetua Titling MT Light", light**, up to 15 levels off (`end_light`, one glyph in each of four cells), and the thin table below 6 pt. Completion: fit those glyphs alone from the captures in hand.
- **LOW has no fixture of its own.** The levels at LOW are proven by the five `duplicate_font` captures only, and that font cannot be committed. Completion: capture `avm2_names_a` at LOW.

## New unclaimed leads

- **Static text ignores the colour transform it is placed with, and a DefineText with two colours is drawn in one.** Master does the same. See the last row of `tints` (capture and `make_probes2.py`): PlaceObject with a transform to white, grey, red or half alpha, and two text records of different colour.
- **Static text is cut at its bounds:** in `acid-text-6` Flash leaves out the top pixel row of the first line only, and we draw it.
- **"Pixel" and "subpixel" grid fits place some glyphs differently from Flash** in `avm2_mix` and `avm2_mix_dark` (up to 500 px per cell). For `w1-text-ties`.
- **LOW drifts by a pixel further down a sheet** compared with the HIGH pictures. Without LOW captures I cannot say who is right.
- **`sprite_with_frames`, last pixel:** where the right and bottom edges of a black stroke meet, Flash has 111 at (269, 374) and we have 0.

## LOCAL ORACLE REQUESTS

none
