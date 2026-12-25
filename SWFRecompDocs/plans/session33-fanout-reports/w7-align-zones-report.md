# w7-align-zones: alignment zones of "advanced" text

Status: final. Base: `origin/master` `e9ecbed1`. Grade request: `categories=full` (recompiler and AVM2 emission changed), graphics and no-graphics.

## Verdicts

1. **Zones: read and used, in both VMs, for fields, static text and `BitmapData.draw`.** They move and stretch a glyph with `gridFitType` "pixel" and "subpixel", and do nothing with "none". `acid-text-4` goes from 34,959 wrong channels to 1,605, and what is left is four glyphs that stand 1 px off with the right shape.
2. **There is no stored distance field, so no cell size.** The levels in curves come from how Flash flattens curves: the fewest chords that stay within .1 px. With that and a new ramp table, 96 to 100 % of the edge pixels are exact per size and hint, the rest one level off. `avm2_advanced_hints` goes from 72,486 wrong channels to 480.
3. **AVM2 static text uses `thickness` and `sharpness` now.** A field is "advanced" at 140 px and aliased from 150. Static text is still "advanced" at 190 px, the largest size asked.
4. **Of the three rows, two are nearer to Flash and one is not.** `acid-text-4` and `acid-text` are; `duplicate_font`, which I held out, has its glyphs in place (55 of 58) but a ramp of its own that I cannot explain. By sum it is 3 % further away, by wrong channels 2 % nearer.
5. **No verdict of an existing row changes, trace or pixel.** Six new rows pass; seven existing rows get much lower limits.

One finding corrects master: text at HIGH came out one level too dark, because the coverage was rounded up twice.

## New files

- `SWFRecomp/include/font_zones.hpp` (header only, on the include path already: nothing to add to `verify_output.py`, CMake or the Emscripten lists)
- `ruffle-tests/tests/swfs/regression/`: `avm1_text_zones`, `avm2_text_zones`, `avm1_text_zones_static`, `avm2_text_zones_static`, `avm2_text_zones_hints`, `avm2_text_zones_big` (each `test.swf`, `test.toml`, `output.txt`, `output.expected.png`)
- Beside this report: `w7-align-zones/make_probes.py` and the nine movies

Changed besides the sources: `regression/README.md`, `render_canary_tests.txt` (6 rows at the end), an entry at the end of `RUFFLE_VS_FLASH_DIFFERENCES.md`, and lower limits in seven `test.toml`: `avm1_advanced_text` 105,353 → 3,834, `avm2_advanced_text` 101,723 → 3,644, `avm2_advanced_hints` 72,486 → 480, `avm1_draw_advanced` 3,960 → 1,056, `avm2_draw_advanced` 4,152 → 1,248, `avm2_text_high` 1,974 → 45, `lowq_static_text` 5,835 → 2,271. These files, the README, the policy entry and the canary list are in the patch too.

## What Flash does

Read off the nine pictures in `wave-7-captures/w7-align-zones/`.

**The record.** Four half floats per glyph, in em, in the order left edge, base line (always 0), width from there to the right zone, height. They have no hidden bit: m / 1024 · 2^(e − 16). A mask byte says which axis counts.

**Upright text with "pixel" or "subpixel":**

| | rule |
|---|---|
| height | becomes floor(h + .75) px, the glyph is stretched with it |
| right zone | its width goes to the nearest 1 px ("pixel") or 1/3 px ("subpixel"), the glyph is stretched with it |
| left edge | then goes to the nearest 1 px or 1/3 px |
| next glyph | in a field with "pixel", what the glyph was moved by and grew by is handed on; in static text and with "subpixel", nothing is |
| base line | whole px, a half goes to the even one (18.5 → 18, 19.5 → 20, 23.5 → 24) |

**The half pixel "further right and up"** that `w5-text-runtime` gave to AVM1 and to static text without zones hangs on the SWF version of the movie that holds the text: 12 or less has it. It is not the root's version, as for edges: `lowq_static_text` is a movie of version 8 recorded under a root of version 13, and has it. In such a movie a stretched glyph also stands 1/256 px less far up and 1/256 or 2/256 px less far right.

**Curves.** Chords of equal parameter steps; n chords for a curve n² / 10 px high over its chord. On an "o" at 8 to 48 px the switch lies between .098 and .103 px (1 to 2 chords), .392 and .405 (2 to 3), .899 and .902 (3 to 4).

**Levels.** floor(255 (d − lo) / (hi − lo)) of 256, d the distance to the outline in px. The ends are round numbers, straight between these sizes (pt = 3/4 of the px):

| hint | ends lo / hi |
|---|---|
| thin | 6 pt −.53 / .25, 9 pt −.44 / .20, 10 pt −.438 / .238, from 20 pt −.60 / .40 |
| medium | 6 pt −.44 / .436, 7 pt −.435 / .465, 8 pt −.43 / .494, 9 to 13 pt −.42 / .56, from 20 pt −.47 / .61 |
| thick | to 12 pt −.42 / .56, from 20 pt −.47 / .61 |

**Kerning.** AVM2 now emits the kerning table of DefineFont2 and 3 and "advanced" embedded fields use it, because `acid-text-4` needs it.

## Before and after

Wrong channels / off by more than 10 / sum of the differences. Before is clean `origin/master`, after is the delivered runtime, same box, C freshly generated for both. "Flash capture" is the picture in `session27-fanout-reports/golden-provenance/`.

| row | before, wrong / >10 / sum | after | against |
|---|---|---|---|
| `avm2/away3d_advanced_shallow_water_demo` | 1197682 / 7771 / 1912555 | 1197741 / 7913 / 1931959 | golden (not shown to be Flash) |
| `avm2/sprite_with_frames` | 4299 / 1977 / 75347 | 3983 / 373 / 19333 | golden = Flash |
| `from_shumway/acid/acid` output.01 | 4501 / 1983 / 171850 | 4111 / 733 / 102487 | Flash capture |
| `from_shumway/acid/acid` output.01 | 3957 / 1439 / 78580 | 3567 / 189 / 9217 | golden (not shown to be Flash) |
| `from_shumway/acid/acid-chars` | 1272 / 948 / 46737 | 726 / 681 / 84621 | Flash capture |
| `from_shumway/acid/acid-chars` | 2967 / 2370 / 447135 | 3075 / 2523 / 496623 | golden (not shown to be Flash) |
| `from_shumway/acid/acid-color-0` | 22876 / 2245 / 108396 | 20049 / 57 / 30189 | Flash capture |
| `from_shumway/acid/acid-color-0` | 266335 / 6298 / 845997 | 266439 / 6314 / 860870 | golden (not shown to be Flash) |
| `from_shumway/acid/acid-text` | 10113 / 8808 / 658599 | 4149 / 3870 / 437526 | Flash capture |
| `from_shumway/acid/acid-text` | 17439 / 9585 / 1370871 | 18954 / 11952 / 2067366 | golden (not shown to be Flash) |
| `from_shumway/acid/acid-text-4` | 34959 / 29604 / 1990461 | 1605 / 1497 / 169803 | Flash capture |
| `from_shumway/acid/acid-text-5` | 369556 / 159601 / 19666338 | 320347 / 123886 / 18535023 | Flash capture |
| `from_shumway/acid/acid-text-5` | 397782 / 188289 / 26644275 | 350526 / 153906 / 25547670 | golden (not shown to be Flash) |
| `from_shumway/acid/acid-text-6` frame5 | 399 / 318 / 26337 | 357 / 339 / 23895 | Flash capture |
| `from_shumway/acid/acid-text-6` frame5 | 378 / 279 / 29610 | 276 / 276 / 33972 | golden (not shown to be Flash) |
| `from_shumway/acid/acid-text-6` | 7821 / 5520 / 307533 | 6735 / 675 / 31851 | Flash capture |
| `from_shumway/acid/acid-text-escape` | 4414 / 3554 / 215064 | 560 / 520 / 47844 | Flash capture |
| `from_shumway/acid/acid-text-x` | 3552 / 2373 / 94875 | 894 / 831 / 44694 | Flash capture |
| `from_shumway/acid/acid-textfield` | 10798 / 7031 / 490688 | 7259 / 5193 / 490635 | golden = Flash |
| `from_shumway/acid/acid-textfield-scroll` | 2590 / 1043 / 40751 | 2076 / 848 / 41862 | golden (not shown to be Flash) |
| `from_shumway/flash_text_TextField2` | 2118 / 1481 / 77591 | 789 / 0 / 789 | golden (not shown to be Flash) |
| `regression/avm1_advanced_text` | 104306 / 22483 / 624816 | 3834 / 543 / 17547 | golden = Flash |
| `regression/avm1_draw_advanced` | 3960 / 1872 / 42336 | 1056 / 0 / 1056 | golden = Flash |
| `regression/avm2_advanced_hints` | 72486 / 12690 / 366516 | 480 / 6 / 648 | golden = Flash |
| `regression/avm2_advanced_text` | 101723 / 21366 / 603932 | 3644 / 477 / 15242 | golden = Flash |
| `regression/avm2_draw_advanced` | 4152 / 1632 / 39264 | 1248 / 0 / 1248 | golden = Flash |
| `regression/avm2_text_high` | 1974 / 540 / 13611 | 45 / 9 / 315 | golden = Flash |
| `regression/lowq_static_text` | 5835 / 2040 / 128211 | 2271 / 576 / 94938 | golden = Flash |
| `visual/fonts/duplicate_font` | 6198 / 5229 / 240969 | 6105 / 5832 / 247671 | Flash capture |
| `visual/fonts/duplicate_font` | 8271 / 6594 / 1027866 | 8292 / 6651 / 1043658 | golden (not shown to be Flash) |

`from_shumway/acid/acid` stands for its 18 pictures, which move alike and pass on both legs. The same picture on both legs: `visual/fonts/glyph`, `visual/definefont4`, `fonts/embed_matching/fallback_preferences`, `avm1_draw_text`, `avm2_draw_text`, `avm1_text_mask`, `avm2_text_mask`.

**New rows** (wrong channels, all at their limit): `avm1_text_zones` 42,087, `avm2_text_zones` 8,232, `avm1_text_zones_static` 31,803, `avm2_text_zones_static` 11,748, `avm2_text_zones_hints` 99, `avm2_text_zones_big` 66. On clean master the first four differ by 188,439, 139,572, 223,935 and 190,152 channels.

## Prices

- **Further from goldens that are not Flash's:** `acid-text`, `acid-chars`, `acid-color-0`, `duplicate_font`, and `acid-text-6` `frame5` by sum. All failed before and fail now.
- **`away3d_advanced_shallow_water_demo`:** 3,458 → 3,612 outliers of 400 allowed; fails on both. The golden's provenance file calls it untestable, so nobody can say which is nearer.
- **`acid-chars` and `acid-text`:** by sum `acid-chars` is further from its Flash capture (46,737 → 84,621), with fewer wrong channels (1,272 → 726). The rest is whole glyphs that stand 1 px off: an object at x.45 px goes up in our LOW rule and down in the captures, and one at 12.5 px in y goes down there. Those captures went through `BitmapData.draw` in a wrapper. `sprite_with_frames`, taken directly, has .45 going up, so I left the rule alone.
- **Near ties.** A few glyphs in "pixel" fields stand 1 px off because their edge lies within .09 px of a tie. No single bias separates the hits from the misses; .04 px is the best one found. It rests on fit, not on an explanation.

## Regression suite and canary

- **The 45 headline rows and 6 new rows:** graphics, delivered runtime, all traces pass. The limits of the seven tightened rows were set from this run.
- **Sweep:** the 97 other picture rows with an embedded DefineFont2 or 3, both legs: 145 pictures, all identical.
- **No graphics:** the same 51 rows with `--mode=no-graphics` on the delivered runtime: all pass.
- **Not mine, fail on clean master on this box too:** the traces of `regression/avm1_textfield_layout_v6` and `_v7`.
- **Not run:** the render canary beyond the rows above, the whole `regression` suite, and the browser link check (no emcc here). No C file and no shader text was added.

## Expected-flip ledger

- **Trace:** none.
- **Pixels, upstream rows:** none change their verdict; counts move as in the table.
- **New rows, all pass:** the six above.
- **At risk:** the limits of the six new rows and the seven tightened ones are exact residuals at tolerance 0, so CI's renderer has to give the same bytes. If one fails by a few channels, that is the reason.

## Not finished

- **Near ties in "pixel" fields.** Completion: one picture of a single line per glyph pair (`Tl`, `gf`, `RS`) with pens at 1/20 px steps, which gives the exact place where each one switches.
- **The ramp of `duplicate_font`.** Impact, thick, 12 px: −.29 / .775 for every glyph, exact to one level, where the thick ramp says −.42 / .56. Its `thickness` and `sharpness` are 0 and its text is black. A guess, not tested: Flash knows some fonts by name. Completion: the same movie with the font renamed.
- **Fonts with the same outlines.** Flash draws the second one with the zones of the first, so the columns with emptied zones in the probes are void as a control (that "none" ignores zones is seen from the text itself). Not implemented. That is what is left in the two `_static` rows' last two columns.
- **AVM1 in "pixel" and "subpixel":** single levels are left on some edge pixels, a few thousandths of a px.

## New unclaimed leads

1. How an object at x.45 px is rounded at LOW differs between a direct capture and one through `draw`.
2. The limit of 255 px for "advanced" static text is Adobe's documented number, not measured.
3. `visual/fonts/glyph`'s golden is not Flash's, so it never supported the "below 180 px" of `w5-text-runtime`.

## LOCAL ORACLE REQUESTS

None needed to land this. For the open points: `duplicate_font` with its font renamed, and the pair lines named above.
