# w5-version-edges: why one edge is drawn in two ways

**Status: final.** Base: `origin/master` at `68ca0b42`, which holds the second delivery of `w4-scene-subpixels`.

## Verdicts

1. **It is the SWF version of the movie the player runs as its ROOT.** Not the VM, not the quality or who set it, not the version of a loaded movie. One rule, for LOW and HIGH alike:

   | root | edges | a tie | an object placed at x.5 px, LOW |
   |---|---|---|---|
   | up to 7 (seen: 5, 6) | 16.16 fixed point, slopes and steps cut | up | up |
   | 8 to 11 (seen: 8, 9, 11) | the same | up | to the even px |
   | from 12 (seen: 13, 15) | float | to even | to the even px |

2. **Our stage is now exact on the version 8 and the version 15 scene** as Flash draws them without the window pin: 0 channels off in both.
3. **The capture wrapper is what shifted our goldens.** `run_image.py` is a root of version 13. A movie of version 11 or less photographed through it is drawn by the later rule. The stage of a normal player shows the picture taken as root (`direct_shot.py`). 38 rows have such a golden; see "Goldens made through the wrapper".
4. **9 or 10 of 16 sub-pixels in the far corner of a field border is the same rule.** The player's stage shows 10 for a movie of version 11 or less. All four pictures of `wave-4-captures/far_corner/` (two movies, both ways) come out with 0 channels off, and nothing was fitted to them.
5. **No picture gets worse, no verdict is lost, no limit was raised.** 45 pictures in 32 rows move; 27 of them end exact.
6. **The window pin adds a second, smaller error:** it moves rows of curves at LOW (45 and 42 channels in the scene). Flash cuts the stage into 16 strips; my first report's "4 to 6 strips" came from pinned pictures and is withdrawn.

Held out, not used for the rule: `visual/cache_as_bitmap/oversize/swf_9_masks` (an AVM2 movie of **version 9**, corpus golden, 56 to 4), `regression/avm1_edittext_rotated_borders` (recorded as a root shot, 726 to 0), the four corner pictures, `text/br_at_start` (232 to 0), 12 pictures of `edittext_caret_empty`.

## New files

- `SWFModernRuntime/include/rendering/root_version.h`: the rule, in one place
- `ruffle-tests/wrapper_goldens.txt`: the 38 rows of verdict 3
- `ruffle-tests/tests/swfs/regression/_lib/root_edges.py`
- `ruffle-tests/tests/swfs/regression/{avm1_root_edges_v05_low,avm1_root_edges_v08_low,avm2_root_edges_v15_low}/`: `create_test_swf.py`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png` each
- `SWFRecompDocs/plans/session33-fanout-reports/w5-version-edges/`: the probe movies' scripts (not in the patch)

Changed: `render_webgpu.c`, `tag.c`, `verify_output.py`, `render_canary_tests.txt`, the regression `README.md`, 16 `test.toml` (budgets lowered), `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`, `tools/flash-oracle/README.md`. **The patch holds all of these**, so it is wider than the standard file list.

## What changed

- **`lqs_add`, `lqs_line`, `lqs_bent`:** ask `flash_scan_fixed()` instead of three special cases (SWF 5, morphs below version 9, AVM1's `draw()`). AVM1's `draw()` keeps the first way under every root (`avm1_draw_scrollrect_edges`).
- **`lqs_bent_fixed`:** steps of a curve in 16.16: point and speed cut down to 1/65536, the step itself finer (24 bits or more). Fitted on `avm1_child_shapes_high`; the scene and 240 curves are held out at LOW.
- **`lowq_tsnap_round` (`tag.c`):** half a px goes up for roots up to 7.
- **`SWF_ROOT_VERSION=n`** draws as under a root of version n. `verify_output.py` sets 13 for the rows in `wrapper_goldens.txt`.

## Goldens made through the wrapper

These rows are drawn as under a version 13 root, so **they test that and not the player's stage**, until their picture is replaced (request 2). Without the list 38 rows would have been compared with the wrong picture. "Recorded" = the way it was taken is written down; "fits" = only the picture says so.

- **Recorded (14):** `avm1_edittext_border_subpixel`, `avm1_edittext_rotated_color`, `avm1_edittext_scaled_glyphs`, `avm1_mask_edges_high`, `avm1_scrollrect_made_clips`, `avm1_stroke_turned_curves`, `avm1_stroke_turned_hinting`, `avm2_edittext_selection_cxform`, `cached_disc_low`, `lowq_scrollrect_crop`, `lowq_static_text`, `lowq_stroke_probe`, `lowq_tsnap_tie_probe`, `misc-ming.all/morph_test1`
- **Fits (24):** `avm1_drawapi_stroke_snap`, `avm1_drawing_stroke_scale`, `avm1_edittext_rotated_glyphs`, `avm1_edittext_rotated_paragraph`, `avm1_hairline_scaled_instances`, `avm1_scrollrect_text_high`, `avm1_scrollrect_text_low`, `avm1_stroke_hinting_caps`, `avm1_stroke_join_cap_snap`, `avm1_stroke_noscale_signed`, `avm1_stroke_pixel_snap`, `avm1_stroke_pixel_snap_matrix`, `avm1_stroke_seam_caps`, `avm1_stroke_style_id_order`, `avm1_thick_stroke`, `avm1_turned_widths_high`, `lowq_glyph_probe_df2`, `lowq_glyph_probe_df3`, `lowq_pen_ties`, `lowq_sample_point_probe`, `avm1_edittext_tab_render`, `avm1_edittext_tabstops_metric`, `avm1_edittext_wordwrap_render`, `avm1_textfield_layout_v8`

`morph_test1` is the only corpus row: its six pictures are ours, in `fixes.json`, taken through `draw()`. The root picture of frame 6 exists (`session28-fanout-reports/w1-local-oracles/w1-text-glyph-aa/png/from_gnash__misc-ming.all__morph_test1__frame6.direct.newstub.png`) and ours equals it without the list. The root pictures of frames 1 to 5 there show another tick, so I propose no swap yet.

## Before and after, every picture that moved

Clean `origin/master` against the patch, same box. Channels off the golden / off by more than 2 / largest difference. "Budget" = the limit in `test.toml`, lowered to what is left. Where "before" fails, it fails only against the lowered budget or on a new fixture. "Flash, root / in tolerance" is what `session27-fanout-reports/golden-provenance.md` says; "corpus" = no entry I could use.

| row | before | after | verdict | golden |
|---|---|---|---|---|
| `avm1/edittext_stylesheet`  | 6 / 6 / 16 | 0 / 0 / 0 | pass | Flash, in tolerance |
| `from_gnash/misc-ming.all/BeginBitmapFill`  | 24 / 24 / 255 | 0 / 0 / 0 | pass | Flash, in tolerance |
| `from_gnash/misc-ming.all/Video-EmbedSquareTest`  | 12574 / 113 / 63 | 12517 / 56 / 63 | fail, fail | not checked (video) |
| `from_shumway/3_joystick`  | 66353 / 1681 / 52 | 66200 / 1473 / 52 | pass | Flash, root |
| `from_shumway/bitmapbuttons`  | 21043 / 0 / 2 | 21042 / 0 / 2 | pass | corpus |
| `regression/avm1_child_bitmap_fill_high`  | 1204 / 99 / 16 | 1088 / 1 / 3 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_child_shapes_high`  | 492 / 482 / 48 | 38 / 30 / 16 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_child_shapes_low`  | 230 / 222 / 255 | 56 / 48 / 255 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_draw_scrollrect_edges`  | 2881 / 1982 / 255 | 2826 / 1912 / 255 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_edittext_placed_cxform`  | 8 / 8 / 16 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_edittext_rotated_borders`  | 726 / 726 / 16 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_gradient_after_bitmap_high`  | 810 / 670 / 16 | 84 / 0 / 1 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_gradient_after_bitmap_low`  | 294 / 192 / 255 | 84 / 0 / 1 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_loaded_image_low`  | 6 / 5 / 255 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_morph_masks_high`  | 63 / 61 / 41 | 60 / 58 / 41 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_morph_masks_low`  | 6 / 6 / 223 | 6 / 6 / 223 | pass | ours, Flash Player 32 |
| `regression/avm1_morph_shapes_high`  | 570 / 548 / 214 | 324 / 304 / 214 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_morph_shapes_low`  | 6562 / 45 / 255 | 6562 / 45 / 255 | pass | ours, Flash Player 32 |
| `regression/avm1_root_edges_v05_low`  | 2286 / 1893 / 255 | 438 / 45 / 255 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_root_edges_v08_low`  | 633 / 624 / 255 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm1_scrollrect_root_high`  | 402 / 402 / 64 | 183 / 183 / 64 | pass | ours, Flash Player 32 |
| `regression/avm1_scrollrect_root_low`  | 114 / 114 / 255 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/avm2_edittext_placed_cxform`  | 8 / 8 / 16 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/lowq_scaled_strokes`  | 321 / 321 / 255 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/lowq_scaled_strokes_1_5x`  | 414 / 414 / 255 | 0 / 0 / 0 | fail (new budget), pass | ours, Flash Player 32 |
| `regression/text_curved_mask_high`  | 1266 / 1165 / 45 | 111 / 111 / 14 | fail (new budget), pass | ours, Flash Player 32 |
| `text/br_at_start`  | 232 / 232 / 32 | 0 / 0 / 0 | pass | Flash, in tolerance |
| `visual/cache_as_bitmap/oversize/swf_9_masks`  | 56 / 56 / 48 | 4 / 4 / 16 | pass | Flash, root |
| `visual/edittext/edittext_border_filters`  | 38 / 9 / 16 | 0 / 0 / 0 | pass | Flash, in tolerance |
| `visual/edittext/edittext_border_transform` output.04 | 57 / 57 / 16 | 0 / 0 / 0 | pass | corpus, exact now |
| `visual/edittext/edittext_border_transform` output.05 | 48 / 48 / 16 | 0 / 0 / 0 | pass | corpus, exact now |
| `visual/edittext/edittext_border_transform` output.06 | 57 / 57 / 16 | 0 / 0 / 0 | pass | corpus, exact now |
| `visual/fonts/leading_define_font`  | 36 / 36 / 16 | 0 / 0 / 0 | pass | corpus, exact now |
| `visual/edittext/edittext_caret_empty` output.01 to .12 | 36 (.12: 39) | 0 (.12: 3, by 1 level) | pass | corpus, exact now |

## Checks

- **Rows run both ways:** 252 rows: all 203 picture rows of the downloaded suites with a root below version 12, and 49 others (the new fixtures, text fields, and a sample of versions 12 and later). The 98 that moved, are listed, or hold cached objects were run on the delivered tree and its base; the other 154 one merge earlier (base `12738613`), where all their pictures were identical. The 38 listed rows give the same picture as on master, byte for byte.
- **Version 12 and later:** the code takes the same path as before; none of the rows run at those versions moved.
- **Canary:** these rows include 157 of the canary list; I did not run the whole list.
- **no-graphics:** `avm1_root_edges_v08_low`, `avm1/edittext_stylesheet` and `avm2_edittext_placed_cxform` compile and pass on the delivered tree. The change is in the renderer, so no trace should move.
- **Not run:** `import_assets`, `mixed_avm`, `fonts`, `timeline`, `swf` and `audio` were not downloaded here. AVM1 pictures of version 11 or less in them may move; CI shows it.
- **Speed was not measured.** The scan does one more test per edge and row.

## EXPECTED-FLIP LEDGER

| axis | row | expected |
|---|---|---|
| trace | none | no change |
| pixels, new | `regression/avm1_root_edges_v05_low`, `avm1_root_edges_v08_low`, `avm2_root_edges_v15_low` | pass |
| pixels, fail to pass | none on the board. `regression/avm1_morph_shapes_high` was at its limit here before the budget changed | |
| pixels, pass to fail | none | |
| pixels, still failing but closer | `from_gnash/misc-ming.all/Video-EmbedSquareTest` | 113 to 56 off by more than 2 |

If a row with a lowered budget goes red on CI by a few channels, the cause is that box, not the rule: the budgets are measured here.

## Unfinished

- **The borders between versions.** 7, 10, 12 and 14 have not been seen; I put the borders at 8 and 12. Request 1 settles it, and only the two numbers in `root_version.h` change.
- **38 goldens to replace.** For each: root picture in, line out of `wrapper_goldens.txt`.
- **AVM2's `draw()` under a root of version 11 or less** now takes the 16.16 way with the stage. No capture shows it.

## LOCAL ORACLE REQUESTS

FLASH, Linux, image, LOW unless said. The probe SWFs are not in git: run `python3 w5-version-edges/gen.py` and `gen_curves.py` first (`swf.md5`). `nopin` = the movie as the projector's first root, as for `avm1_v08_script.nopin`.

1. **Borders:** `nopin` of `avm1_v07_script`, `avm1_v10_script`, `avm1_v11_script`, `avm1_v12_script`, `avm1_v13_script`, `avm1_v14_script`; also `avm1_v05_script` (it becomes the golden of `avm1_root_edges_v05_low`) and `avm1_v06_script`.
2. **New goldens** for the 38 rows above: `direct_shot.py` at the row's quality and tick; `nopin` where the movie sets its own quality.
3. **Pinned goldens:** `nopin` of `regression/avm1_child_shapes_low` and `avm2_child_shapes_low` (what is left there looks like the pin).
4. **Curves at HIGH:** `curves_avm2` through `run_image.py --quality high`, and `curves_avm1` `nopin` at HIGH if that can be done.

## New unclaimed leads

1. **Steps of curves at HIGH.** In `curves_avm1.direct_high.png`, 1,206 of 7,059 rows are one or a few sub-pixels off, with either arithmetic, mostly in curves that turn back in x. Other step counts, splits (at the middle, at the turn) and roundings all fit worse. It may be the pin; request 4 tells.
2. **The gradient line of a DefineShape4 in a version 5 or 6 movie** differs from version 8 by up to 2 levels at LOW. Such movies hardly exist.

## Scratch left on the box

Nothing was deleted. The disk, and later the memory, ran full during the sweeps. I moved old results of my own, replaced identical copies among them by hard links, and ran every affected row again.
