# w5-text-runtime: "advanced" text, text as a mask, `_alpha` of AVM1 fields

Status: final. Base: `origin/master` `68ca0b42`, merged. Patch: `w5-text-runtime.patch`. Please grade with **`categories=full`** (AVM2 text changes). Upstream corpus: Ruffle `406411b2570d542934b45c2adad69d8db9bf4a5f`.
All five captures were used. Numbers are `channels off / off by more than 2 / summed difference` at tolerance 0, both legs measured on one box after the last merge.

## Verdicts

1. **`antiAliasType` at run time in AVM1: done.** Flash also uses `gridFitType`, `thickness` and `sharpness`, and a value set in a later frame. All are carried. `regression/avm1_advanced_text`: 28,392,696 → 643,542.
2. **Edge ramp of small "advanced" glyphs: done, in both VMs.** The ramp hangs on the size on the screen and on the font's weight hint; it is now a table read off Flash's pictures (8 to 48 px). The place of the glyphs was wrong too, and is fixed. `avm2_advanced_text`: 13,300,348 → 603,932. `avm2_advanced_hints`: 7,158,198 → 366,516 (largest difference 220 → 32).
3. **`avm1_edittext_rotated_*`: closed by `w4-scene-subpixels`** (`12738613`), whose borders are better than mine; I dropped mine at the merge. Three rows are exact, `_borders` has 726 channels off by one sixteenth on both legs.
4. **Text as a mask at HIGH: done.** The outline is used. "Advanced" text masks as plain text does. `avm2_text_mask`: 389,954 → 3,546.
5. **LOW text at fractions of a pixel: no change, the idea is refuted.** Single precision and a tie without tolerance do not explain it. The pixels left are fields at exactly .5 px, and the two capture tools disagree there: window captures send the half up, `draw()` to even. See the oracle request.
6. **The two extra faults are fixed; the pictures confirm both.** An AVM1 clip whose content is a text field works as a mask (`avm1_text_mask`: 2,860,743 → 21,974). `_alpha` fades an AVM1 field with an embedded font.

No trace verdict and no pixel verdict of an upstream row flips in 224 rows. Six rows get worse against Flash in the summed difference; they are listed under "Prices".

## New files

- `ruffle-tests/tests/swfs/regression/`: `avm1_advanced_text/` (with `make_probes.py`), `avm2_advanced_text/`, `avm2_advanced_hints/`, `avm1_text_mask/`, `avm2_text_mask/`, `avm1_draw_advanced/`, `avm2_draw_advanced/`. Each has `test.swf`, `test.toml`, `output.txt`, `output.expected.png`. All goldens are Flash Player 32's. The five stage pictures are the captures; the two `draw` pictures are built from the traces in `wave-3-captures/draw_text/`.
- `w5-text-runtime/` beside this report: the probes as sent to the oracle.

Changed besides the runtime: `regression/README.md`, `render_canary_tests.txt` (7 rows), `regression/avm2_draw_text/create_test_swf.py` (option `advanced`; the existing movies come out the same), an entry in `RUFFLE_VS_FLASH_DIFFERENCES.md`, and tighter budgets: `avm2_text_high` 4,136 → 1,974, `lowq_static_text` 6,195 → 5,835, `avm1_scrollrect_text_high` 7,001 → 6,141 (what master now gives).

## What changed in the runtime

- `render_webgpu.c`: `lqa_ramp` (tables per weight), `lqa_glyph` (place, one function for LOW, HIGH and `draw()`), `lowq_scan_advanced` reaches as far as the ramp does; `hqs_glyph_run` can feed a mask; `hqm_scan` uses it.
- `tag.c`: AVM1 "advanced" glyphs keep the fractions of a twip of their advances, as AVM2's did; fields inside a masker clip add to the mask (joined with the masker change of `e6654c69` in `masked_drawing_render_cb`); the alpha of a field. `lowq_advanced_row` takes the size from the y axis.
- `action.c`: `tf_glyph_csm_advanced` reads the properties; `_alpha` is composed beside the colour transform and stops at an entry whose group applies it.
- `swf.h`: `textAdvancedCode`, the setting as one number. `avm2_text.c`, `avm2_display.c` pass it on; cff `TextLine`s are untouched.

**Browser:** the same code runs there; no `#ifdef` arm was added. Not run in a browser. **No-graphics:** no code of that mode alone changes. 28 rows were run in it and pass: the 7 new ones and 21 AVM1 and AVM2 text and mask rows; the same 28 pass their traces with graphics.

## Before and after

Headline rows and every other row that moves. Golden: F = Flash Player 32, R = Ruffle's.

| Row | golden | base | patch |
|---|---|---|---|
| `regression/avm1_advanced_text` | F | 278109 / 238588 / 28392696 | 105353 / 56687 / 643542 |
| `regression/avm2_advanced_text` | F | 189392 / 184672 / 13300348 | 101723 / 52506 / 603932 |
| `regression/avm2_advanced_hints` | F | 152910 / 125022 / 7158198 | 72486 / 33474 / 366516 |
| `regression/avm1_text_mask` | F | 15382 / 15382 / 2860743 | 950 / 950 / 21974 |
| `regression/avm2_text_mask` | F | 10362 / 10362 / 389954 | 88 / 88 / 3546 |
| `regression/avm1_draw_advanced` | F | 8670 / 8316 / 1179354 | 3960 / 3168 / 42336 |
| `regression/avm2_draw_advanced` | F | 6120 / 5616 / 105120 | 4152 / 2880 / 39264 |
| `regression/avm2_text_high` | F | 3687 / 3654 / 287865 | 1974 / 1206 / 13611 |
| `regression/lowq_static_text` | F | 6195 / 4905 / 137109 | 5835 / 4182 / 128211 |
| `regression/avm1_edittext_rotated_glyphs`, `_color`, `_paragraph` | F | 0 | 0 |
| `regression/avm1_edittext_rotated_borders` | F | 726 / 726 / 11613 | 726 / 726 / 11613 |
| `avm2/sprite_with_frames` | F | 4624 / 3801 / 138353 | 4299 / 3511 / 75347 |
| `from_shumway/flash_text_TextField2` | F | 2465 / 2131 / 81697 | 2118 / 1768 / 77591 |
| `from_shumway/acid/acid-text-x` | F | 3834 / 3765 / 199221 | 3552 / 3087 / 94875 |
| `from_shumway/acid/acid-text-6` `output` | F | 8565 / 7941 / 610974 | 7821 / 7125 / 307533 |
| `from_shumway/acid/acid-text-escape` | F | 4350 / 4236 / 267416 | 4414 / 4176 / 215064 |
| `from_shumway/acid/acid-text-4` | near F | 36702 / 35388 / 1572690 | 34959 / 33633 / 1990467 |
| `from_shumway/acid/acid-textfield` | F | 10343 / 9231 / 482911 | 10798 / 9408 / 490688 |
| `from_shumway/acid/acid-textfield-scroll` | F | 2526 / 1561 / 37974 | 2590 / 1556 / 40751 |
| `from_shumway/acid/acid-text-6` `frame5` | R | 261 / 258 / 36777 | 378 / 378 / 29610 |
| `from_shumway/acid/acid-text` | R | 17874 / 10173 / 1478553 | 17439 / 9861 / 1370871 |
| `from_shumway/acid/acid-chars` | R | 2916 / 2520 / 472719 | 2967 / 2433 / 447135 |
| `from_shumway/acid/acid-text-5` | R | 398577 / 203472 / 27721437 | 397782 / 200127 / 26644275 |
| `from_shumway/acid/acid-color-0` | R | 266056 / 45265 / 832727 | 266335 / 45488 / 845997 |
| `from_shumway/acid/acid` `output.01` (`.02` to `.18` alike) | R | 3982 / 2106 / 77548 | 3957 / 2062 / 78580 |
| `visual/fonts/duplicate_font` | R | 8028 / 6711 / 1095534 | 8271 / 6738 / 1027866 |
| `avm2/away3d_advanced_shallow_water_demo` | R, untestable | 1197377 / 66474 / 1849519 | 1197682 / 67463 / 1912555 |

The rows with Ruffle's golden, measured against the Flash captures in the history repo instead (`session27-fanout-reports/golden-provenance/`; `acid-text`: `session31-fanout-reports/w3-local-oracles/low-residues/`):

| Row | base | patch |
|---|---|---|
| `acid-chars` | 1473 / 1389 / 112101 | 1272 / 1194 / 46737 |
| `acid-color-0` | 22908 / 5058 / 167780 | 22876 / 4917 / 108396 |
| `acid-text-5` | 383985 / 186585 / 21059409 | 383136 / 182967 / 19955745 |
| `acid-text-6` `frame5` | 339 / 339 / 37278 | 399 / 390 / 26337 |
| `acid` `output.01` | 4526 / 2650 / 170818 | 4501 / 2606 / 171850 |
| `acid-text` | 10077 / 9693 / 625353 | 10113 / 9831 / 658599 |
| `duplicate_font` | 5826 / 5694 / 180897 | 6198 / 6030 / 240969 |

## Prices

Worse against Flash in the summed difference:

- **`acid-text-4`, +27%** (fewer channels are off). Its `gridFitType` "pixel" lines want half a pixel more to the right. The captured fonts with empty alignment zones, and `acid-text-x`, do not. The font has real zones, which we do not read.
- **`duplicate_font`, +33%, and `acid-text`, +5%** (against the Flash captures). Every shift by half a pixel or a pixel that I tried makes both worse, so the place is right and the ramp is not. The old ramps for medium and thick fonts were fitted to such rows; the new ones come from fonts with empty zones.
- **`acid-textfield` +2%, `acid-textfield-scroll` +7%, `acid` +1%**: not looked into.

Two rules rest on thin evidence, and the code says so: how a text object at .40 to .45 px is rounded at LOW (`sprite_with_frames`, `acid-textfield`, `acid-text`), and that a half goes down in static text with zones (`acid-text`, `acid-chars`, the first tuned on Ruffle's golden and then checked against Flash's picture).

## Regression suite and canary

- **Sweep:** 224 rows with text, masks or cached clips, among them the regression rows that draw text and the ones master added today, both legs, on the delivered tree. No verdict differs; every row that moves is in the table above. The movers (without `away3d`) were run again with a rebuilt recompiler and freshly generated C: the same numbers. The whole `regression` suite was not run.
- **Canary:** the 254 canary tests outside the sweep, 288 pictures: all identical. This ran on the tree merged with `3d0c42ea`, before the last merge of master (`e6654c69`, `68ca0b42`); `render_webgpu.c` of this slot did not change after it, `tag.c` only in the joined function named above. Not run: `stage3d/scissor_rectangle` and `swf/define_shape_style_count/swf1` (their suites were not downloaded here).
- **Not mine, fails on clean master on this box too:** `regression/avm2_gradient_focal_steps` (trace, single levels) and `avm1/movieclip_hittest_shapeflag` without graphics (points 171, 173, 175).

## Expected-flip ledger

- **Trace:** none.
- **Pixels, upstream rows:** none. The rows above keep their verdicts; their outlier counts move as listed.
- **New rows, all pass:** `regression/avm1_advanced_text`, `avm2_advanced_text`, `avm2_advanced_hints`, `avm1_text_mask`, `avm2_text_mask`, `avm1_draw_advanced`, `avm2_draw_advanced`. Their budgets are the exact residuals measured here at tolerance 0, so CI's renderer has to give the same bytes; if one fails by a few channels, that is the reason.

## Not finished

- **LOW text at exactly .5 px** (item 5): needs the capture named below.
- **Levels at corners and in curves of "advanced" text**, up to 25 of 255: Flash samples a stored distance field. Finishing needs a model of that field (its cell size is not known).
- **`avm1_text_mask`, 950 channels off by one to four sixteenths:** the same half-pixel ties as other SWF 8 pictures.

## New unclaimed leads

1. Alignment zones: `DefineFontAlignZones` is read for its hint only. The zones would explain `acid-text-4`, and probably the ramps of `duplicate_font` and `acid-text`.
2. LOW, half-transparent text: 491 px of the `high_text` movie are off by one level each.
3. Drawing-API children nested in an AVM1 masker clip are not in the mask; only the clip's own drawing, its timeline children and its fields are.
4. "Advanced" static text in AVM2 ignores `thickness` and `sharpness` of its tag; AVM1 uses them.
5. From which size on "advanced" text is aliased: above 144 px, below about 180.
6. The box of an AVM1 field ignores `_alpha`; no capture shows what Flash does.

## LOCAL ORACLE REQUESTS

1. FLASH: `pre-launch-oracles/high_text/`'s movie at **LOW**, once with `direct_shot.py` and once through the `draw()` wrapper (`run_image.py`), Linux. It settles whether the half pixel is Flash's or the capture's.
