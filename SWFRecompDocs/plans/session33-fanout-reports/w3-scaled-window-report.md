# w3-scaled-window: outlines and blurs in a scaled window

**Status: final.** Branch `fanout/w3-scaled-window`, patch `w3-scaled-window.patch` against `origin/master` `67753e2e`.

## Verdicts

1. **Outline width at LOW: solved.** It is the known rule for turned strokes, found in whole px, not in quarter px. With the bitmap edge below it gives 144 of 144 measured edges of the capture, in all three windows.
2. **Place of a cached or blurred outline at LOW: solved.** Flash paints such an object into a bitmap as large as its bounds, rounded to whole px. A stroke that is wider than the bounds is cut there.
3. **Size of a blur: ours was already right.** `(b - 1) * s + 1` holds at 1x, 1.5x and 2x. What looked like a wrong blur was the outline under it.
4. **`visual/filters/blur_scales_with_screen` now equals Flash** within its own tolerance: 74,069 channels over tolerance 2 before, 0 after (1,060 are off by 1). **CI will still show it failing**, because its golden is Ruffle's picture and is itself 63,106 channels from Flash. It needs a golden swap (see the ledger).
5. **The late resize of the capture's window did not matter.** One rule fits all three windows, so no second run is needed.
6. Of 417 pictures at LOW, only that one moved. No picture of the 175 other canary members moved, and no trace changed.

Not proven against Flash: AVM2, objects at a fractional place, turned objects, and whether HIGH cuts at the bitmap's edge too. HIGH is not changed by this patch. The requests are at the end.

**New files:**
- `ruffle-tests/tests/swfs/regression/lowq_scaled_strokes/` (`test.swf`, `test.toml`, `output.txt`, `output.expected.png`)
- `ruffle-tests/tests/swfs/regression/lowq_scaled_strokes_1_5x/` (the same four)
- `SWFRecompDocs/plans/session33-fanout-reports/w3-scaled-window/make_probes.py` (not in the patch; writes the SWFs of the oracle requests)

The patch holds binary files (two SWFs, two PNGs): use `git apply`, not `patch`. It also adds two rows to `regression/README.md` and two members to `render_canary_tests.txt`.

## The rules

**Width.** For a stroke of `w` px under the matrix `a b c d`, at LOW: `x = round(w * |a + c|)`, `y = round(w * |b + d|)`, `L = round(sqrt(x*x + y*y))`, `W = round(L / sqrt(2))`, all in whole px. HIGH does the same in quarter px, and we used quarter px for both. Example: 20 px under 0.8234 x 1.1114 is 16 and 22, so 27, so 19, which the scan draws 18 px wide. We drew 20.

**Bitmap edge.** The bitmap covers `round(min)` to `round(max)` of the object's bounds, both included, with a tie going outward. The bounds are those *before* the object is snapped to whole px. Example: 20 px under 0.7 x 0.3 is drawn 10 px wide in both directions, but the bounds reach only 3 px out in y, so Flash cuts the rest when the object is cached or blurred. A plain object is not cut.

**Offline fit.** Each variant was scored on all 48 measured edges of each window:

| Rule | 640x240 | 960x360 | 1280x480 |
|---|---|---|---|
| quarter px, no edge (before) | 10 wrong | 10 wrong | 26 wrong |
| quarter px, edge | 0 | 0 | 24 |
| whole px, no edge | 10 | 10 | 10 |
| whole px, edge (landed) | **0** | **0** | **0** |

**There was no split into fitted and held-out cells, which the brief asked for.** The variants were compared on all cells at once. Only the 2x window tells whole px from quarter px (24 edges); the bitmap edge shows in all three. The variants have no free number to tune, but this is weaker evidence than a held-out test.

Evidence from outside the capture is Flash's pictures of other movies, and two of them corrected the first version:
- `visual/filters/blur_scales_with_screen` showed that the bounds are those before the snap (the left edge was 1 px short). It now matches.
- `regression/lowq_stroke_probe` has 5.5 px outlines, whose float matrix gives 5.4999998, and that rounded down (1,332 channels). An exact half is now rounded up with a margin of 1/1024 px, and the row is back at 0.

The other regression rows at LOW, most of them with Flash goldens, did not move.

## Code

- `render_webgpu.c`: `stroke_scaled_px` takes the grid (1 at LOW, 4 at HIGH). `g_lowq_box` holds the current bitmap's edges, and `lowq_box_clip` cuts the two stroke scans of LOW with it. The scan itself is not touched.
- `tag.c`: `cab_box_note` notes the bounds where an entry is snapped; `lowq_bitmap_box` hands them to the renderer. There is no cut where the bounds are uncertain: script drawings or clips, a script's matrix on a part, masks, morphs, buttons, text.
- `avm2_display.c`: `avm2_bitmap_box`, the same for AVM2. None for 3D objects.

## Against Flash

Channels that differ at tolerance 0, same box:

| Picture | Before | After |
|---|---|---|
| capture, 640x240 | 6,075 | 507 |
| capture, 960x360 (`regression/lowq_scaled_strokes_1_5x`) | 11,748 | 414 |
| capture, 1280x480 (`regression/lowq_scaled_strokes`) | 43,482 | 321 |
| `visual/filters/blur_scales_with_screen` | 74,289 | 1,060 (max 1) |
| `visual/filters/any_blur_scales_with_screen` | 0 | 0 |
| `visual/filters/drop_shadow_scales_with_screen` | 0 | 0 |
| `visual/filters/displacement_map_scales_with_screen` | 0 | 0 |

What is left in the capture is 1 to 6 px per cell at round corners, and in the blurred row the spread of those px. They are off at native scale and under uniform scales too, so they are not about the window. The budgets of the two new rows are exactly these counts.

## Every headline row

Before = clean `origin/master` `97eb01fd`; after = the patch on the same commit; same box, `--mode=graphics --recompile`. The three commits on master since then change only CI result files. The goldens here are the corpus's, so a "fail" is not always a difference from Flash.

| Row | Trace, before / after | Picture before (outliers / limit) | Picture after |
|---|---|---|---|
| `avm1/capabilities_resolution` | pass / pass | none | same |
| `avm1/mouse_pos` | pass / pass | none | same |
| `avm1/mouse_pos_with_scale_factor` | pass / pass | none | same |
| `avm1/stage_scale_mode` | pass / pass | none | same |
| `avm2/bitmapdata_draw_cab_quality` | pass / pass | pass 0 / 80 | same |
| `avm2/capabilities_resolution` | pass / pass | none | same |
| `avm2/edittext_get_char_index_at_point` | pass / pass | pass 0 / 0 | same |
| `avm2/pixelbender_effect_BlurredFocus` | pass / pass | pass 0 / 1,003 | same |
| `avm2/pixelbender_effect_glassDisplace` | pass / pass | pass 17 / 1,003 | same |
| `avm2/pixelbender_effect_twirl` | pass / pass | pass 0 / 1,003 | same |
| `avm2/stage3d_program_constants_bytearray_be` | pass / pass | pass 3,521 / 5,000 | same |
| `avm2/stage3d_program_constants_bytearray_le` | pass / pass | pass 3,521 / 5,000 | same |
| `avm2/stage_scale_factor` | pass / pass | pass 0 / 0 | same |
| `visual/edittext/edittext_background_basic_scale2` | pass / pass | pass 0 / 0 | same |
| `visual/edittext/edittext_border_basic_scale2` | pass / pass | pass 0 / 0 | same |
| `visual/edittext/edittext_underline_scale2` | pass / pass | pass 12 / 16 | same |
| `visual/filters/any_blur_scales_with_screen` | pass / pass | pass 0 / 0 | same |
| `visual/filters/avm1_convolution_initialization` | pass / pass | none | same |
| `visual/filters/bevel` | pass / pass | fail 4,638 / 6 | same |
| `visual/filters/bevel_full` | pass / pass | fail 10,947 / 18 | same |
| `visual/filters/bevel_inner` | pass / pass | fail 10,962 / 18 | same |
| `visual/filters/bevel_outer` | pass / pass | fail 10,970 / 18 | same |
| `visual/filters/blur_fractional` | pass / pass | pass 0 / 0 | same |
| `visual/filters/blur_pass_scaling` | pass / pass | pass 0 / 0 | same |
| `visual/filters/blur_quality` | pass / pass | pass 0 / 0 | same |
| `visual/filters/blur_scales_with_screen` | pass / pass | fail 73,025 / 0 | **fail 59,171 / 0** |
| `visual/filters/blur_size_grows` | pass / pass | fail 27 / 0 | same |
| `visual/filters/color_matrix` | pass / pass | pass 0 / 0 | same |
| `visual/filters/color_matrix_transparent` | pass / pass | pass 0 / 0 | same |
| `visual/filters/displacement_map` | pass / pass | pass 54 / 72 | same |
| `visual/filters/displacement_map_scales_with_screen` | pass / pass | fail 2,609 / 0 | same |
| `visual/filters/displacement_map_through_applyFilter` | pass / pass | pass 0 / 0 | same |
| `visual/filters/displacement_map_through_filters` | pass / pass | pass 0 / 0 | same |
| `visual/filters/drop_shadow` | pass / pass | fail 2,805 / 0 | same |
| `visual/filters/drop_shadow_angles` | pass / pass | fail 717 / 0 | same |
| `visual/filters/drop_shadow_scales_with_screen` | pass / pass | fail 1,200 / 0 | same |
| `visual/filters/empty_child_filter_bounds` | pass / pass | pass 0 / 0 | same |
| `visual/filters/glow` | pass / pass | fail 2,259 / 0 | same |
| `visual/filters/glow_pass_scaling` | pass / pass | pass 0 / 0 | same |
| `visual/filters/glow_with_alpha_strength` | pass / pass | fail 10,979 / 18 | same |
| `visual/filters/glow_without_composite_source` | pass / pass | fail 2,296 / 0 | same |

## Checks

- **LOW pictures:** 304 tests, 417 pictures: every row with a picture at LOW except `from_avmplus`, plus all headline rows. 416 identical, 1 moved (`blur_scales_with_screen`). Both sides on `a41ad895`.
- **Regression suite:** its 49 rows in that list all pass on the merged tree. The two new rows pass at their budgets (321 and 414). I did not run the regression rows outside these lists; CI will.
- **Canary:** the 175 members not in the list above, on `97eb01fd`: 0 differ, 0 trace changes, 0 verdict changes.
- **HIGH strokes:** `regression/avm1_turned_widths_high` passes at 255 of 255, as before.
- **No-graphics build:** compiles and passes on `visual/filters/drop_shadow`, `visual/filters/blur_scales_with_screen`, `avm1/mouse_pos_with_scale_factor` and both new rows.
- **AVM2 twin:** the capture's movie rebuilt in AVM2 gives the same pictures as ours in AVM1, 0 channels apart.
- **Mirrors:** upstream Ruffle `8ac301c9348f11229d988b301eec4727d758e2fe`.

## EXPECTED-FLIP LEDGER

| Row | Trace | Picture |
|---|---|---|
| `regression/lowq_scaled_strokes` | new, pass | new, pass (321 of 321) |
| `regression/lowq_scaled_strokes_1_5x` | new, pass | new, pass (414 of 414) |
| `visual/filters/blur_scales_with_screen` | no change | stays **fail**, 73,025 to 59,171 outliers; **pass** once its golden is Flash's |
| every other row | no change | no change |

**For the coordinator:** swap the golden of `visual/filters/blur_scales_with_screen` for `SWFRecomp-CC-history:SWFRecompDocs/plans/session33-fanout-reports/wave-1-captures/w1-pixel-tail/blur_scales_with_screen.lnx.png` through `ruffle-tests/flash_fixes/`. Ours is then at 0 outliers with the row's tolerance of 2. The evidence is from Flash on Linux only. `fixes.json` is not edited here, as the brief asks.

## Not finished

- **Round corners of outlines, 1 to 6 px each.** Flash paints for example (288, 13) and (286, 48) at 1x, and we do not. Two ideas were tried and refuted: rounding midpoints up on left turns (no change) and another origin of the raster (none gives 0). In the 2x window, rows 19 and 20 fit if a step of the curve ends just short of the row. Completion: replay `lqs_quad` / `lqs_bent` by hand on one 20 px corner, with float instead of double steps.
- **Objects whose bounds are uncertain are not cut** (list under Code). Completion: a capture of `box_edges` with script drawings and a morph, then widen `bounds_from_list`.

## New unclaimed leads

- HIGH may cut at the bitmap's edge as well. `box_edges` at HIGH would show it.
- Fills, bitmaps and text are not cut at the bitmap's edge by this patch, only strokes. No row shows a difference.

## LOCAL ORACLE REQUESTS

Run `python3 SWFRecompDocs/plans/session33-fanout-reports/w3-scaled-window/make_probes.py` first; it writes the three directories next to itself.

1. FLASH: `box_edges` and `box_edges_avm2` (500x250), image, frame 1, direct, LNX, at LOW and at HIGH. Shows: the cut for fractional places and turned objects, in both VMs, and whether HIGH cuts.
2. FLASH: `strokes_avm2` (640x240), image, frame 1, direct, LNX, at LOW, in windows of 640x240 and 1280x480 (`direct_shot.py --window`). Shows: that AVM2 follows the same two rules.
