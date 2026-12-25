# w3-lowq-residues: the last differences at quality LOW

**New files**

- `ruffle-tests/tests/swfs/regression/lowq_limits_probe/`: `Test.as`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png` (Flash)
- `ruffle-tests/tests/swfs/regression/lowq_scrollrect_crop/`: `make_probe.py`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png` (**our own render**, see request 1)
- beside this report, not in the patch: `w3-lowq-residues-probes/` with `make_probes.py`, `low_turned_bitmap.swf.b64`, `low_wide_joins.swf.b64`

**Changed besides `SWFRecomp` and `SWFModernRuntime`, in the patch:** `regression/README.md` (two rows),
`regression/lowq_static_text/test.toml` (budget 12,564 to 6,195), `regression/lowq_sample_point_probe/test.toml`
(760 to 12), `render_canary_tests.txt` (three rows at the end).

**Grading:** `images=true`, `categories=full`, and add the no-graphics leg. The recompiler changed: rebuild it and use `--recompile`.

## Verdicts

| item | verdict |
|---|---|
| 1. halving limit | **GO, exact**: every one of the 72 curves of `lowq_limits` |
| 1. three-arc joins | **GO in part**: 58 px to 24, in 8 of 96 joins. Request 2 is for the rest |
| 2. "advanced" text | **GO, close but not exact.** The brief's way is refuted: our HIGH glyphs are further from Flash than today's LOW ones. Flash draws this text from a distance field, now modelled |
| 3. `text/auto_size/return` | **GO**: 849 px to 4. Flash does not paint a line that only partly fits the field |
| 4. AVM1 `scrollRect` crop | **GO, without a Flash check** (request 1) |
| 5. turned `Bitmap` at LOW | capture request with a built SWF (request 3). No code change |
| 6. `lowq_sample_point_probe` | **GO**: 450 channels to 12. Static lines of width 0 were not drawn, at any quality |
| 6. `lowq_joins2_probe` | unchanged, 9 channels. Same cause as the joins left in item 1 |

## Before and after

"Master" is `2ef4a2be8`. "Patch" is the delivered tree, rerun after the last merge (`5ca59214`), same machine, local Dawn. Wrong channels at the fixture's tolerance:

| fixture | master | patch | budget |
|---|---|---|---|
| `regression/lowq_limits_probe` (new) | 690, fail | **72, pass** | 72 |
| `regression/lowq_static_text` | 12,564 | **6,195** | 12,564 to 6,195 |
| `regression/lowq_sample_point_probe` | 450 | **12** | 760 to 12 |
| `regression/lowq_joins2_probe` | 9 | 9 | 9 |
| `regression/lowq_scrollrect_crop` (new; golden is ours) | 3,858 | 0 | 0 |

Against Flash Player 32's own picture at LOW. "Summed" adds up the largest channel difference of every pixel:

| test | text | px over 64 levels off, master | patch | summed, master | patch |
|---|---|---|---|---|---|
| `text/auto_size/return` | plain | 849 | **4** | 216,495 | **1,020** |
| `visual/fonts/glyph` | very large | 490 | **0** | 124,950 | **0, exact** |
| `visual/fonts/duplicate_font` | 12 px, thick | 1,997 | **123** | 369,016 | **60,299** |
| `avm2/sprite_with_frames` | 30 px, medium | 758 | **548** | 126,237 | **76,970** |
| `from_shumway/acid/acid-textfield` | 37 px, thin | 2,736 | **1,035** | 536,158 | **231,403** |
| `from_shumway/acid/acid-text` | | 2,032 | **1,405** | 375,246 | **208,451** |
| `from_shumway/acid/acid-text-6` | | 1,800 | **1,266** | 360,333 | **203,658** |
| `from_shumway/acid/acid-text-escape` | 60 px | 1,734 | **691** | 334,739 | **133,708** |
| `from_shumway/acid/acid-text-x` | 100 px | 595 | **499** | 118,482 | **66,407** |
| `from_shumway/acid/acid-chars` | | 298 | **215** | 52,483 | **37,367** |
| `from_shumway/acid/acid-text-6` `frame5` | about 3 px | 60 | 73, worse | 11,212 | 12,420, worse |

`auto_size/height` and `width` stay at 1 and 6 px. The captures are those of `session28-fanout-reports/lowq-corner-rule/flash_rest`,
`session28-fanout-reports/lowq-recapture`, `session27-fanout-reports/golden-provenance` and
`session31-fanout-reports/w3-local-oracles/low-residues`; `acid-textfield` and `sprite_with_frames` have Flash goldens.
The number of pixels that are off at all barely falls, and rises in a few rows: every edge pixel now has a level, and few are exact.

## Gate

Pictures by md5, master `2ef4a2be8` against the patch before the merges:

| set | rows | pictures | identical | differ |
|---|---|---|---|---|
| every `quality = "low"` row | 296 | 393 | 377 | **16**, all intended |
| HIGH | 42 | 63 | 63 | 0 |
| HIGH with AVM2 text | 25 | 60 | 52, and 8 that neither side renders | 0 |

No trace status changes in any of them. The two new fixtures are not in these sets.
- **After the gate** one fix went in: the origin of an "advanced" field drawn by `tag.c`, in twips instead of pixels. It reaches only such fields, and every LOW row that has "advanced" text is among the 16. It moved `acid-text` and `acid-text-escape` closer to Flash.
- **Hairlines:** the 12 `misc-swfc.all` tests pass in graphics and in no-graphics.
- **No-graphics:** `lowq_limits_probe`, `lowq_scrollrect_crop`, `lowq_static_text` and `text/auto_size/return` pass.
- **Not run:** the whole regression suite, and the canary list as such. After the merge only the headline rows, `lowq_avm2_text`, `lowq_thick_curves_probe` and `lowq_thin_curve_probe` were rerun; all pass.

## Expected-flip ledger

**Trace:** none. Two new rows pass: `regression/lowq_limits_probe`, `regression/lowq_scrollrect_crop`.

**Pixels, status:**

| picture | expected |
|---|---|
| `visual/fonts/glyph` | fail to **pass** |
| `regression/lowq_limits_probe`, `regression/lowq_scrollrect_crop` | new, pass |
| any other | no change of status |

**Pixels, new picture with the same status:**
- still pass: `regression/lowq_static_text`, `regression/lowq_sample_point_probe`
- still fail: `avm2/sprite_with_frames`, `text/auto_size/return`, `visual/fonts/duplicate_font`, and under `from_shumway/acid/`: `acid-chars`, `acid-color-0`, `acid-text`, `acid-text-4`, `acid-text-5`, `acid-text-6` (`output` and `frame5`), `acid-text-escape`, `acid-text-x`, `acid-textfield`

Some of these goldens are not Flash's, so their outlier counts can rise. `acid-color-0` and `acid-text-5` have no Flash picture to judge them by.

**`flash_fixes` candidate:** `text/auto_size/return`, with the capture named above. We are 4 px from it.

## Mechanisms

**1. Thick curves** (`render_webgpu.c` `lqs_thick_halve`). With `bend` the length of the second difference
`p0 - 2c + p1` and `chord` that of `p1 - p0`, both in the scan's quick length, a side is halved while
`bend > 12 && bend > chord`, at every depth. The stroke's width plays no part. The old rule was an angle.
- Of 312 curves (72 here, 240 in `lowq_thick_curves_probe`) the captures decide 181 distinct cases; the rule fits all: 79 of 79 in even columns, 102 of 102 in odd ones.
- **This is not a blind hold-out.** The brief asked to fit on half and test on the other; the rule was found on the whole set, and the split only shows that neither half carries it alone.
- 12 is a choice: the captures put the limit for small curves anywhere from 10 to 14 px.

**1. Joins** (`lqs_fan`). An arc that turns back in y is one curve like any other; it is no longer halved first. 58 px to 24.
What is left has control points within about .04 px of a half. Refuted for them: angles in fixed units (64 to 4,096 per turn),
interpolated sine tables (8 to 399 entries), fixed-point sines and repeated rotation, a fractional radius.

**2. "Advanced" text** (`lowq_scan_advanced`, `lqa_place`, `lqa_level`). Each pixel gets a level from the signed distance `d`
(px, inside > 0) between its centre and the outline: `at_edge + per_px d`, cut to 0 .. 254.
- The pair depends on the weight that the font's `DefineFontAlignZones` tag states, not on the size: thin or no tag 153 / 270, medium 118 / 215, thick 70 / 250. The recompiler now passes that weight on (`tagDefineFontZones`, `Avm2FontData.zones`); medium and thick rest on one font each.
- Place: half a pixel right and up of the pen. Upright text with a grid fit has its baseline on a whole px, or half a px higher when the font has no zones; "pixel" fit also puts the pen on 1/8 px.
- AVM2 fields: Flash adds up exact advances here, we whole twips (`avm2_glyph_late`); 1 px over a line of `duplicate_font`.
- Past 127 px the text is aliased. Flash's limit lies between 100 px (`acid-text-x`) and `visual/fonts/glyph`, whose capitals are 130 px high.
- Fitted on `lowq_static_text`, `acid-textfield`, `sprite_with_frames`, `duplicate_font`. **Not used for the fit:** `acid-text`, `-6`, `-escape`, `-x` and `acid-chars`; all five move toward Flash, by 29 to 60 % of the summed difference. The one picture that moves away is `acid-text-6` `frame5`, text a few px high.
- As a mask, such text is cut at level 128. A guess: no capture has it.

**3. Lines** (`avm2_text.c` `et_line_painted`). A line of an AVM2 field that ends below the field is not painted, the top one aside:
the lines `bottomScrollV` already counted. Applies at every quality, to glyphs and underlines.

**4. Crop** (`tag.c` `render_display_list`). The crop is handed to the LOW scan as a filled path, as in AVM2.

**6. Hairlines** (`swf.cpp` `drawLines`, `drawLinesLyon`). A static line of width 0 is 1 px wide, as in Ruffle, **at every quality**.
A scan of the 4,162 movies under `tests/swfs` finds it in 12 `from_gnash/misc-swfc.all` tests and this probe.

## Not finished

- **Letters without ascenders sit up to 0.4 px off** (`acid-textfield`, `sprite_with_frames`): Flash stretches them so that the baseline and the x-height both meet the grid. Needs the zones themselves, not only the weight, in the runtime. This is most of what is left in item 2.
- **The scaled cell of `lowq_static_text`:** the recompiler rounds a static glyph's pen to whole twips after the text matrix; "a" lands 1/8 px off. Needs the unrounded pen in the tables; an upper bound is 137 px.
- **Joins, and the 12 px limit:** request 2.

## New unclaimed leads

1. **AVM1 clips on the root timeline are never cropped by `scrollRect`**, at any quality. The first version of `lowq_scrollrect_crop` had its clips there, and nothing was cropped; inside a holder clip all 32 are. `avm1_scroll_rect_for_entry` is asked only in `compose_children`, not in the two root loops (`tagShowFrame`, `tagRerenderFrame`).
2. **AVM1 fields** still paint a line that only partly fits. No capture; `tag.c` `textfield_glyph_render_cb_impl`.
3. **`NO_GO_REGISTER.md`, `acid-textfield`:** its reopen condition ("a FlashType text rasteriser") is now met in part. The row still fails at tolerance 0.

## LOCAL ORACLE REQUESTS

FP32 LNX, quality LOW, picture. Requests 2 and 3 set `stage.quality` themselves; `base64 -d` the files, or run `make_probes.py <dir>`.

1. `regression/lowq_scrollrect_crop/test.swf` (1140 x 580). Its picture should replace the golden.
2. `low_wide_joins.swf` (2400 x 2000): 24 round joins 80 to 200 px wide, where the radius shows Flash's directions more finely, and 232 small curves with bends of 8.5 to 15.5 px, for the 12 px limit.
3. `low_turned_bitmap.swf` (640 x 520), item 3 of `w2-3d-layers-report.md`: a turned `Bitmap`, `smoothing` off (row 1) and on (row 2), and the same inside a turned `Sprite` (row 3). Ours reads rows 1 and 2 bilinearly and row 3 by the nearest texel.
4. If time allows: "advanced" text at 110, 120, 128, 140, 160 and 190 px, and as a mask, for the size limit and the mask level.
