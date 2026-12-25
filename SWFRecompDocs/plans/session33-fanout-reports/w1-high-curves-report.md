# w1-high-curves: thick curves, joins and the last edge pixels

## Verdicts

- **GO, one patch.** Thick curves, joins, caps and snapped strokes at HIGH now go through the same scan as at LOW. **No picture gets worse**: of 782 pictures in 570 tests, 97 move, and every one moves closer to its golden.
- **Three pictures flip from fail to pass**: `visual/simple_shapes/strokes/scale`, `from_shumway/acid/acid-blend-2` #10, `visual/cache_as_bitmap/avm2_button`. No trace changes.
- **Headlines:** `strokes/scale` 2,262 to 0; `acid-shapes` 29,688 to 688; four of the five `s1s4`/`s16_*` rows are pixel-exact, `s16_w16_k1` 5,478 to 1,764.
- **GO, small:** open contours of a timeline fill at LOW (`shape_test` 9,166 to 7,722). **HOLD** the rest of that row: it needs the redrawn region.
- **HOLD: the control points of round-join arcs**, the largest cause left. No rule I tried fits, so nothing was landed.
- **HOLD: 3 px snapped caps, and the width of some turned strokes.** Same reason.

**New files**

- `ruffle-tests/tests/swfs/regression/lowq_wide_joins_probe/` (LOW), `avm1_stroke_turned_curves/`, `avm1_stroke_turned_hinting/` (HIGH): `test.swf`, `test.toml`, `output.txt`, `output.expected.png` each; goldens are Flash Player 32 captures
- `SWFRecompDocs/plans/session33-fanout-reports/w1-high-curves-probes/`: `make_probes.py`, `arc_joins.swf`, `turned_widths.swf` (not in the patch)

**Changed files:** `SWFModernRuntime/src/rendering/render_webgpu.c`, `src/libswf/tag.c`, `src/avm2/avm2_display.c`; `ruffle-tests/render_canary_tests.txt`; `regression/README.md`; the `test.toml` of 21 stroke fixtures (budgets lowered, tolerances untouched). The patch covers all of `ruffle-tests/tests/swfs/regression`, so it includes the last two.

## 1. What the rules are, what fitted them and what held them out

All in `SWFModernRuntime/src/rendering/render_webgpu.c`. At HIGH the unit is a quarter pixel, at LOW a pixel; the code is the same.

| Rule | Where | Fitted on | Held out | Applies to |
|---|---|---|---|---|
| **No chord at HIGH.** A quarter row takes x of the first curve step at or below it. No 16 strips either | `lqs_bent`, `hqs_begin` | 112 isolated curved fills of `acid-shapes`: 2,700 wrong px to 0 | `strokes/scale`, `avm2_tight_quadratics` | HIGH |
| **Long curves are halved** when they span more than 256 units in x or y, new points rounded down | `lqs_bent` | `avm2_stroke_curve_scale_s1s4` | `s16_*`, `strokes/scale` | both |
| **A thick stroke is one outline**: legs, joins and caps in one loop, so its windings cancel where it folds | `lqs_piece`, `lqs_join`, `lqs_fan`, `lqs_cap` | no constant to fit; replaces the special case for strokes with holes | `avm2_thick_curve_paint`, `avm2_thick_stroke_paint`, `avm1_thick_stroke` (section 4) | both |
| **When a thick curve is halved**: the control point lies more than half a chord, and more than 6 units, from the chord's middle rounded down; distance = longer side + half the shorter, rounded up | `lqs_thick_halve` | 181 small LOW curves of the earlier fixtures, the 232 of `low_wide_joins`, the S of `avm2_cubic_split`: no exception | the old capture `curve` (HIGH): 850 to 1, in sixteenths of a px | both |
| **Snapped strokes are scanned too.** A leg that is horizontal or vertical after rounding moves sideways onto whole px. The join spans the gap: arc centred on the first leg's end, sweep measured to the second leg's moved side. Where a closed path's two ends move apart, it gets two caps | `lqs_stroke`, `lqs_join`, `lqs_band` | `avm1_stroke_join_cap_snap`: all strokes of 1 and 2 px exact | `avm1_stroke_pixel_snap_matrix`, `avm1_stroke_seam_caps`, the old captures (table in section 4) | HIGH |
| **pixelHinting moves every point** of the path to whole px, along both axes, under any matrix | `lqs_snap_pts` | `avm1_stroke_join_cap_snap` | `avm1_stroke_hinting_caps` (6,816 to 0), old captures `w2_hint` and `w_v4hint` (to 0), `rot_hint` (11,742 to 1,245) | HIGH |
| **An open contour of a timeline fill stays open** (section 3) | `lqs_fill`, `lqs_path` | the version 5 golden | the version 6 capture: exact | LOW only |

The style bit `HQS_HOLED` (0x80) is gone, with its two writers in `tag.c` and `avm2_display.c`.

## 2. What is left, ranked by cause

Channels off by more than 2, after the patch, over the rows with a Flash golden that this slot owns.

| Cause | Channels | Rows |
|---|---:|---|
| **Joins: the control points of a round join's arcs**, 1 unit off | 8,845 + 531 at LOW | `avm2_curve_split` 2,582, `avm2_cubic_split` 2,388, `s16_w16_k1` 1,764, `avm2_thick_curve_paint` 1,280, `avm2_tight_quadratics` 831; LOW: `lowq_wide_joins_probe` 531, `lowq_limits_probe` 72, `lowq_joins2_probe` 9 |
| **Region of an open fill** beyond the shape's own box | 7,722 | `shape_test` |
| **Width of a turned stroke**, one step of 1/2 px too wide | about 6,200 | `avm1_stroke_noscale_signed` 4,299 (three strokes of 17.889 px make up nearly all), `avm1_stroke_turned_hinting` 1,245, `avm1_stroke_turned_curves` 717 |
| **Caps and corners of a 3 px snapped stroke** whose centre is exactly on a whole px | about 2,000 | `avm1_stroke_join_cap_snap` 1,131, `avm1_stroke_seam_caps` 648, `avm1_stroke_pixel_snap_matrix` 84, the two `drawapi_stroke_snap` rows 81 each |
| Not split up further: a few px at each outlined shape | 688 | `acid-shapes` |
| Skewed noScale stroke | 36 | `avm1_drawing_stroke_scale` |
| Number of curve steps; outline offset of a curve; order of overlapping strokes | 0 | nothing left that isolated cells show |

The joins row is an attribution from isolated cells: moving only arc control points by one unit makes most of them exact.

## 3. `shape_test`: what the version changes, and the spill

- **The version changes only the script side.** With version byte 6 two of the script's checks fail (`expected undefined obtained number`), the text lines move, and the shapes on the left are not on the stage. The shapes on the right are drawn by the same rules: with the change below they match to the pixel, and they were not used for fitting. The Linux and Windows captures are equal.
- **The spill does follow from the scan, but not from coincident edges or winding ties.** The two green shapes have an **open path** (it starts at (20, 10) and ends at (20, 30)) and Flash does not close it. Its rows then have three crossings: on, off, on. The last run ends only where the redrawn region ends.
- **Ties are normal.** In the closed shapes of the same picture coincident edges each count. I tried "coincident edges count once"; it breaks the red shapes.
- In version 5 the spill runs from x = 161 to 280, across the second shape, as if the region covers both.
- **Landed:** the row is filled up to the shape's own right side, which any region covers. Version 5 goes from 9,166 to 7,722.
- **HOLD, the leak beyond the box.** Completion mechanism: the renderer must know the redrawn region (the union of the boxes of what changed in the frame, as Flash merges them), which needs a hook in the display list and a capture that shows how Flash merges boxes. Until then the row stays a known failure.
- At HIGH an open contour still gets our closed triangles: no capture shows it. Oracle request 3.

## 4. Before and after

Channels off by more than 2 / summed distance / largest difference. *Before* = clean origin/master (`93dea42f`), same box, same build.
"0/…/1" means only colour rounding is left. The headline rows were run again on the delivered tree (merged with `3b46326d`).

| Headline row | before | after |
|---|---:|---:|
| `from_gnash/misc-ming.all/shape_test` | 9166/2337330/255 | 7722/1969110/255 |
| `from_shumway/acid/acid-shapes` | 29688/374246/121 | 688/11860/63 |
| `regression/avm1_drawapi_stroke_snap` | 2244/82473/143 | 81/3939/32 |
| `regression/avm1_drawing_stroke_scale` | 489/15357/64 | 36/6705/64 |
| `regression/avm1_stroke_hinting_caps` | 6816/236736/97 | 0/5040/1 |
| `regression/avm1_stroke_join_cap_snap` | 11328/363030/143 | 1131/40320/65 |
| `regression/avm1_stroke_noscale_signed` | 6717/284967/111 | 4299/236715/112 |
| `regression/avm1_stroke_pixel_snap_matrix` | 4710/138444/127 | 84/13167/56 |
| `regression/avm1_stroke_seam_caps` | 1866/109248/255 | 648/34782/192 |
| `regression/avm1_thick_stroke` | 3028/126236/159 | 0/2573/1 |
| `regression/avm2_cubic_split` | 10324/578426/255 | 2388/84328/112 |
| `regression/avm2_curve_split` | 12674/516722/128 | 2582/92121/112 |
| `regression/avm2_drawapi_stroke_snap` | 2352/91215/143 | 81/3963/32 |
| `regression/avm2_stroke_curve_scale_s16_w16_k0` | 5706/134698/135 | 0/0/0 |
| `regression/avm2_stroke_curve_scale_s16_w16_k1` | 5478/136219/121 | 1764/48458/94 |
| `regression/avm2_stroke_curve_scale_s16_w4_k0` | 4740/115976/134 | 0/0/0 |
| `regression/avm2_stroke_curve_scale_s16_w4_k1` | 3801/97887/108 | 0/0/0 |
| `regression/avm2_stroke_curve_scale_s1s4` | 8484/130548/81 | 0/0/0 |
| `regression/avm2_stroke_translucent_round` | 1374/14170/32 | 0/1408/1 |
| `regression/avm2_thick_curve_paint` | 10994/572928/255 | 1280/51211/112 |
| `regression/avm2_thick_stroke_paint` | 3002/127894/159 | 0/2573/1 |
| `regression/avm2_tight_quadratics` | 6822/185988/112 | 831/26028/80 |
| `regression/lowq_joins2_probe` | 9/2295/255 | 9/2295/255 |
| `regression/lowq_limits_probe` | 72/18360/255 | 72/18360/255 |
| `visual/simple_shapes/strokes/scale` | 2262/56733/95 | 0/3957/1 |

**Pictures from old captures that no fixture used** (`n-stroke-snap-captures/`; none was used for fitting; `curve` and `rot_hint` are now fixtures):

| Capture | before | after |
|---|---:|---:|
| `combo` | 4710/138444/127 | 84/13167/56 |
| `curve` | 9855/267801/160 | 717/50886/143 |
| `rot` | 885/48714/112 | 741/44805/112 |
| `rot_hint` | 11742/822141/223 | 1245/101769/255 |
| `sc_2` | 2850/113760/127 | 270/14250/32 |
| `sc_2_noh` | 1545/58965/127 | 135/7110/32 |
| `sc_2_none` | 1050/39840/127 | 0/2385/1 |
| `sc_2_nov` | 1545/58965/127 | 135/7110/32 |
| `sc_half` | 2895/116625/143 | 270/12675/32 |
| `sc_x2` | 330/17745/111 | 0/6795/1 |
| `sc_x2_none` | 1035/39930/113 | 0/2385/1 |
| `sc_y2` | 330/17745/111 | 0/6795/1 |
| `w2_hint` | 8850/337860/113 | 0/6300/1 |
| `w2_v1` | 6660/258420/127 | 675/33375/32 |
| `w_v1` | 1080/44013/127 | 81/9222/32 |
| `w_v4` | 1080/44013/127 | 81/9222/32 |
| `w_v4hint` | 2058/76386/113 | 0/1800/1 |

`low_wide_joins` at LOW: 501 wrong px before, 177 after, all in the 24 wide joins (offline scan of the same code; the rendered fixture has 531 channels = 177 px).

### Every other picture that moved

All are HIGH. The LOW pictures that move are `shape_test` and the new `lowq_wide_joins_probe`.

| Picture | before | after |
|---|---:|---:|
| `avm2/blend_shader_luma_lighten` | 2808/71498/114 | 2300/68351/114 |
| `avm2/displayobject_getbounds_shape` | 2194/158869/255 | 505/85890/255 |
| `avm2/graphics_bitmaps` | 361/4749/39 | 3/641/27 |
| `avm2/graphics_direct_commands` | 1070/25052/64 | 164/7776/63 |
| `from_shumway/3_joystick` | 2741/86357/60 | 1845/77700/53 |
| `from_shumway/acid/acid-blend-2 #10` | 3232/110936/131 | 694/49040/70 |
| `from_shumway/acid/acid-blend-2 #15` | 3053/94169/83 | 832/58854/83 |
| `from_shumway/acid/acid-blend-2 #20` | 3258/118110/91 | 1116/86473/70 |
| `from_shumway/acid/acid-blend-2 #26` | 2906/142085/113 | 1426/121062/71 |
| `from_shumway/acid/acid-blend-2 #40` | 14737/311145/120 | 13068/276105/90 |
| `from_shumway/acid/acid-clip` | 2135/31277/97 | 1172/19792/97 |
| `from_shumway/acid/acid-filter-2` | 1388/18094/11 | 6/334/3 |
| `from_shumway/acid/acid-mask #01` | 3588/51310/76 | 804/19920/76 |
| `from_shumway/acid/acid-mask #05` | 2994/37640/55 | 796/13216/54 |
| `from_shumway/acid/acid-mask #10` | 2480/36324/59 | 696/14812/59 |
| `from_shumway/acid/acid-morph` | 687/20886/111 | 0/1847/1 |
| `from_shumway/acid/acid-scale` | 1638/32142/64 | 73/916/32 |
| `from_shumway/acid/acid-small #01` | 12072/271200/108 | 9927/241782/110 |
| `from_shumway/acid/acid-small #05` | 12666/297519/140 | 10224/260010/142 |
| `from_shumway/timeline/timeline_loop #02` | 312/2509/40 | 0/132/1 |
| `from_shumway/timeline/timeline_loop #06` | 574/4596/40 | 0/225/1 |
| `from_shumway/timeline/timeline_loop #07` | 312/2509/40 | 0/132/1 |
| `from_shumway/timeline/timeline_loop #11` | 574/4596/40 | 0/225/1 |
| `from_shumway/timeline/timeline_loop #12` | 312/2509/40 | 0/132/1 |
| `from_shumway/timeline/timeline_loop #15` | 575/4662/40 | 0/225/1 |
| `from_shumway/timeline/timeline_loop #16` | 574/4596/40 | 0/225/1 |
| `import_assets/avm1_imports_avm1` | 828/14413/64 | 0/418/1 |
| `regression/avm1_child_shapes_high` | 3574/130902/128 | 2720/116592/128 |
| `regression/avm2_child_shapes_high` | 3288/120966/113 | 2406/106112/113 |
| `regression/avm2_graphics_runtime` | 20/408/33 | 0/32/1 |
| `regression/avm2_minified_bitmap_high` | 330/94546/34 | 8/90982/11 |
| `regression/avm2_timeline_gradients` | 744/15286/63 | 0/1065/1 |
| `regression/avm2_timeline_stroke_gradient` | 409/9002/64 | 0/801/1 |
| `regression/avm2_turned_layers_high` | 1508/43001/63 | 1123/40620/63 |
| `regression/avm2_turned_paint` | 89/42189/13 | 65/42041/4 |
| `visual/cache_as_bitmap/masks #01` | 416/10350/64 | 8/2566/16 |
| `visual/cache_as_bitmap/masks #02` | 366/9933/64 | 7/2542/16 |
| `visual/cache_as_bitmap/masks #03` | 328/9523/64 | 6/2526/16 |
| `visual/cache_as_bitmap/masks #04` | 395/10355/48 | 8/2562/16 |
| `visual/cache_as_bitmap/masks #05` | 351/9078/48 | 6/2544/16 |
| `visual/cache_as_bitmap/masks #06` | 68/3769/32 | 0/2553/1 |
| `avm2/graphics_bitmap_fill` | 11/962/13 | 0/867/1 |
| `from_shumway/acid/acid-clip-2` | 2301/60118/81 | 2082/56040/81 |
| `from_shumway/acid/acid-color-2` | 657/8787/38 | 0/2515/1 |
| `from_shumway/acid/acid-video #01` | 3114/87666/46 | 251/69748/27 |
| `from_shumway/acid/acid-video #10` | 3564/87799/49 | 591/68523/19 |
| `from_shumway/acid/acid-video #20` | 3248/87172/49 | 439/69175/17 |
| `regression/avm1_hairline_scaled_instances` | 102/2394/67 | 33/1003/54 |
| `regression/avm1_stroke_pixel_snap` | 144/6186/102 | 0/1881/1 |
| `regression/avm1_stroke_style_id_order` | 16/661/112 | 0/36/1 |
| `regression/avm2_layer_group_alpha_high` | 824/51808/63 | 474/48222/63 |
| `regression/avm2_layer_group_erase_high` | 773/51897/63 | 458/48464/63 |
| `regression/avm2_parent_child_render` | 744/15690/63 | 0/992/1 |
| `regression/avm2_timeline_solid` | 604/9412/64 | 0/460/1 |
| `visual/blend_modes/overlay_onto_stage` | 468/38416/26 | 270/36945/26 |
| `visual/cache_as_bitmap/avm2_button` | 274/5961/65 | 0/321/1 |
| `visual/cache_as_bitmap/scroll_rect_scaled` | 114/1070/32 | 0/0/0 |
| `from_shumway/acid/acid` #01 to #18 (range) | 2,627 to 2,659 / 108,610 to 111,466 / 204 | 2,301 / 103,022 to 105,808 / 204 |

## 5. Gates

- **Render canary** (both legs on one box, `--mode=graphics`): the canary list plus every other test with a picture check, 570 tests, 782 pictures. 97 differ, all closer to the golden. No trace status changes. Image status: the three flips above. The canary ran at `4c1b435d` plus a comment-only edit, against `93dea42f`. When `w1-translucent` landed (`70b5bdba`), the pictures that moved and every LOW picture (342 tests, 499 pictures) were captured again on both sides: the same 97 differ, by the same numbers.
- **Regression suite:** the 383 rows without a picture check pass on the merged tree (`7dddf4c9`); the rows with one are in the canary, and all pass. The headline rows, the new fixtures and nine gradient rows (38 in all) were run again on the delivered tree (`3b46326d` merged): the numbers in section 4 did not change, and all pass but `shape_test` (expected) and lead 4. 
- **No-graphics:** `avm1_thick_stroke` and `avm2_cubic_split` pass. The patch touches no code that only the no-graphics build uses.
- **Compile check:** `HIGH_SCAN` 0 and 2 and one sample per pixel give no error and no unused function in the changed code.
- **Speed was not measured.** More strokes are scanned than before (snapped ones, and those with holes), so a movie with many of them does more CPU work at HIGH.

## 6. Expected-flip ledger

**Traces:** none.

**Pixels, fail to pass:**

- `visual/simple_shapes/strokes/scale` (marked known_failure; its check has tolerance 5, and the largest difference is now 1)
- `from_shumway/acid/acid-blend-2`, `output.10` only
- `visual/cache_as_bitmap/avm2_button`

**Pixels, pass to fail:** none expected.

**Same status, smaller residual:** every row in section 4. `shape_test` still fails.

**New rows, pass:** `lowq_wide_joins_probe`, `avm1_stroke_turned_curves`, `avm1_stroke_turned_hinting`.

**Budgets lowered to the measured residual.** If a sibling's patch changes the scan or its vertices (`w1-high-scan-cost`), these are the first rows to go red, by a few channels:

```
avm1_drawapi_stroke_snap tol 2: 2800 -> 81
avm1_drawing_stroke_scale tol 2: 14000 -> 36
avm1_stroke_hinting_caps tol 2: 7300 -> 0
avm1_stroke_join_cap_snap tol 2: 17000 -> 1131
avm1_stroke_noscale_signed tol 2: 47000 -> 4299
avm1_stroke_pixel_snap tol 2: 240 -> 0
avm1_stroke_pixel_snap_matrix tol 2: 12000 -> 84
avm1_stroke_seam_caps tol 2: 1900 -> 648
avm1_thick_stroke tol 16: 2644 -> 0; tol 64: 688 -> 0
avm2_cubic_split tol 16: 8300 -> 1368; tol 64: 2750 -> 148
avm2_curve_split tol 16: 9200 -> 1424; tol 64: 1950 -> 114
avm2_drawapi_stroke_snap tol 2: 2950 -> 81
avm2_stroke_curve_scale_s16_w16_k0 tol 0: 25870 -> 0; tol 16: 24854 -> 0; tol 64: 19672 -> 0; tol 128: 11948 -> 0
avm2_stroke_curve_scale_s16_w16_k1 tol 0: 16501 -> 1764; tol 16: 15372 -> 923; tol 64: 11365 -> 196; tol 128: 6648 -> 0
avm2_stroke_curve_scale_s16_w4_k0 tol 0: 10086 -> 0; tol 16: 9109 -> 0; tol 64: 5214 -> 0; tol 128: 2664 -> 0
avm2_stroke_curve_scale_s16_w4_k1 tol 0: 5629 -> 0; tol 16: 4448 -> 0; tol 64: 1925 -> 0; tol 128: 738 -> 0
avm2_stroke_curve_scale_s1s4 tol 0: 18110 -> 0; tol 16: 13958 -> 0; tol 64: 5905 -> 0; tol 128: 2216 -> 0
avm2_stroke_translucent_round tol 0: 2626 -> 1408; tol 16: 969 -> 0; tol 64: 2 -> 0; tol 128: 0 -> 0
avm2_thick_curve_paint tol 16: 8836 -> 796; tol 64: 2722 -> 110
avm2_thick_stroke_paint tol 16: 2632 -> 0; tol 64: 728 -> 0
avm2_tight_quadratics tol 0: 13371 -> 5445; tol 16: 10383 -> 375; tol 64: 4440 -> 3; tol 128: 2064 -> 0
lowq_wide_joins_probe tol 0: 531 (new)
avm1_stroke_turned_curves tol 2: 717 (new)
avm1_stroke_turned_hinting tol 2: 1245 (new)
```

## 7. Not finished

| Verdict | What is known | What would finish it |
|---|---|---|
| HOLD: control points of round-join arcs | Moving only these points by one unit makes most cells exact. Flash's offset from the centre is mostly the smaller one, by 0.1 to 0.3 % of the radius. Angles that are multiples of 22.5 degrees are exact, and the radius is a whole number. Did not fit: sine tables, truncated sines, whole-number angle units, cheap arctangents, rounded radii, a common rotation | Capture `arc_joins.swf`: one arc per cell at 180 angles, so each control point can be read alone |
| HOLD: 3 px snapped caps and corners | Only strokes whose centre is exactly on a whole px are wrong (72 of 192), by 1 to 11 sixteenths of a px. No single shift of the centre, the ends or the radius fits | Capture of single 3 px caps at that offset, in many directions |
| HOLD: width of turned strokes | A stroke of 17.889 px is drawn as 17.5 px, ours 18. At 30 degrees, widths of 40 and 60 twips look alike. Cutting the width to whole twips explains the first, not the second | Capture `turned_widths.swf` |
| HOLD: `shape_test` beyond the shape's box | Section 3 | The redrawn region at draw time, plus a capture of how Flash merges boxes |
| NO-GO: "coincident edges count once" | Breaks the closed red shapes of `shape_test` | Reopen only if a capture shows a tie that counts once |

## 8. New unclaimed leads

1. `visual/cache_as_bitmap/masks` now differs from Flash by 6 to 8 channels in five of its six pictures. The rest is small enough to read by hand.
2. `acid/acid` keeps exactly 2,301 channels in all 18 pictures. A constant rest suggests one still object, not strokes.
3. `acid-small` keeps about 10,000 channels and its largest difference grew by 2 (108 to 110, 140 to 142), although its total fell. A second cause sits on the same pixels there.

4. `regression/avm2_draw_translucent_gradient` fails its picture check on clean master `3b46326d` on this box: 44 channels off by up to 3, where its budget is 0. Its picture is byte-identical with and without this patch. A red row there is not from this patch; `w1-turned-gradients` lowered that budget last.

## LOCAL ORACLE REQUESTS

1. FLASH: `w1-high-curves-probes/arc_joins.swf`, image, frame 1, quality **LOW and HIGH**, stage 2400 x 1920. For the control points of round-join arcs.
2. FLASH: `w1-high-curves-probes/turned_widths.swf`, image, frame 1, quality **HIGH**, stage 1140 x 1120. For the width of turned strokes.
3. FLASH: `from_gnash/misc-ming.all/shape_test` at quality **HIGH**, image, last frame. Does an open contour also run to the end of the redrawn region there?

