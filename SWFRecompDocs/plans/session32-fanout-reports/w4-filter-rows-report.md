# w4-filter-rows: display filters graded against Flash Player 32

New files: this report and `w4-filter-rows.patch`. No new fixture, no new test, no canary line.
Changed: `SWFModernRuntime/src/libswf/tag.c`, `SWFModernRuntime/src/rendering/render_webgpu.c`, `SWFModernRuntime/include/rendering/render_webgpu.h`, `SWFModernRuntime/src/avm2/avm2_display.c`.
Before leg: `7201a51d1`. Master has since moved to `5ca59214` with results files and `README.md` only, so the legs still hold. Upstream tests: Ruffle `8ac301c9`.

## 1. Verdicts

| # | Item | Verdict |
|---|---|---|
| 1 | Limit filter passes to the filtered object | **GO.** 13 to 15 times less per pass on the test movie; `away3d_advanced_shallow_water_demo` 13.4 s -> 5.8 s. No picture moves |
| 2 | `bevel`: tile edge one row late | **GO.** 801 channels move, 801 fewer over tolerance (7,075 -> 6,274). The row still fails |
| 3 | Any of the twelve rows passing | **NO-GO, 0 flips.** Nine are over budget on label text alone. The other three are source-edge pixels, not filters |
| 4 | Translucent `Bitmap` at LOW | **NO-GO for now.** The rule holds on the first row and is worse than ours on the second, whose golden is probably not Flash. Needs one capture |
| 5 | `displacement_map`, 932 channels | **Handed over.** The displacement is right; the picture it moves has wrong edge pixels |
| 6 | The two regression goldens | **Already Flash on master**, equal to both captures. Seven other fixtures are not (section 6) |

Grade with `categories=full`: the renderer and `avm2_display.c` changed.

## 2. The twelve rows

Channels off from the Flash (Linux) golden, same box, clean master then patch. Every trace passes on both sides.

| Row | Tolerance / budget | Off by any: before -> after | Over tolerance: before -> after | Result |
|---|---|---|---|---|
| `bevel` | 3 / 6 | 30,871 -> 30,092 | 7,075 -> 6,274 | fail -> fail |
| `bevel_full` | 4 / 18 | 51,817, same | 11,520, same | fail -> fail |
| `bevel_inner` | 4 / 18 | 20,171, same | 11,557, same | fail -> fail |
| `bevel_outer` | 3 / 18 | 43,807, same | 11,592, same | fail -> fail |
| `glow` | 2 / 0 | 3,367, same | 3,319, same | fail -> fail |
| `glow_with_alpha_strength` | 4 / 18 | 30,323, same | 11,657, same | fail -> fail |
| `glow_without_composite_source` | 3 / 0 | 3,429, same | 3,414, same | fail -> fail |
| `drop_shadow` | 2 / 0 | 7,393, same | 4,861, same | fail -> fail |
| `drop_shadow_angles` | 2 / 0 | 3,377, same | 3,364, same | fail -> fail |
| `displacement_map` | 20 / 72 | 2,390, same | 646, same | fail -> fail |
| `blur_size_grows` | 3 / 0 | 5,419, same | 45, same | fail -> fail |
| `avm2/bitmapdata_applyfilter_blur` | 12 / 0 | 160,810, same | 26,430, same | fail -> fail |

Where the channels over tolerance are, on clean master. "Rest" is the filter and the object's edges, which overlap and were not separated. The last column is Flash on Windows against Flash on Linux.

| Row | Labels | Background | Rest | Labels, share | Windows vs Linux |
|---|---|---|---|---|---|
| `bevel` | 4,596 | 666 | 1,813 | 65% | 4,144 |
| `bevel_full` | 10,875 | 0 | 645 | 94% | 7,742 |
| `bevel_inner` | 10,875 | 0 | 682 | 94% | 7,745 |
| `bevel_outer` | 10,878 | 0 | 714 | 94% | 7,748 |
| `glow` | 1,947 | 0 | 1,372 | 59% | 1,563 |
| `glow_with_alpha_strength` | 10,875 | 0 | 782 | 93% | 7,750 |
| `glow_without_composite_source` | 1,944 | 0 | 1,470 | 57% | 1,552 |
| `drop_shadow` | 1,947 | 0 | 2,914 | 40% | 1,664 |
| `drop_shadow_angles` | 0 | 0 | 3,364 | 0% | 176 |
| `displacement_map` | 0 | 0 | 646 | 0% | 2,576 |
| `blur_size_grows` | 0 | 0 | 45 | 0% | 39 |
| `bitmapdata_applyfilter_blur` | 26,430 | 0 | 0 | 100% (text in the bitmaps and its blurred copies) | 14,340 |

- **The labels alone exceed the budget in nine rows.** Completion mechanism: the capture host's fonts, or goldens captured with a font we ship.
- **The three rows without labels** differ at pixels on thin curved strokes and one disc edge, which the filter then spreads or moves. `displacement_map` shows about 30 of them in the tile it does not displace. `blur_size_grows` has 15 such pixels; Flash's own two platforms differ at 13, and 9 of those overlap ours. Six are wrong against both. Completion mechanism: the LOW curve scan, which belongs to `w3-pixel-tail`.

## 3. `bevel`: the edge at y = 305

A tile 11,000 twips down in a parent scaled by 0.55545 lies at 305.4977 px, so Flash starts it at row 305. We rounded the composed position to whole twips first, which made it 305.5, a tie, and the tie went to 306.

At LOW, `compose_children` now also passes on the position before that rounding (`g_tsnap_raw`), and the snap in `lowq_tsnap_delta` uses it. Noise is still filtered, at 1/64 twip (`TSNAP_FINE`). HIGH is unchanged. Of 436 rows compared, only `bevel` moved.

## 4. Filter passes limited to the object

**How it works.** `g_ext` in `render_webgpu.c` is the box of the vertices that were actually drawn into the layer, under their own matrices, plus 3 px. It is not taken from the object's declared bounds, so overflowing text and strokes are inside it. Each blur pass widens it by that pass's reach; shadow distance, bevel offset, displacement scale and the displaced object's rect are added too. Passes and composites are scissored and copies take only the rect.

**The full layer is kept** for a filter captured inside another capture, a turned (3D) layer, a perspective matrix, a vertex without a CPU copy, and a colour matrix whose alpha offset paints empty pixels. `SWF_FILTER_BOUNDS=0` turns the limit off.

**Time**, on software rendering (lavapipe, 4 cores). The movie has ten 100 x 100 objects with a blur on a 1,000 x 1,000 stage for 20 frames. The cost per pass is the difference between quality 15 and quality 1, over 5,600 passes. Master ran once, the others twice with nothing else running.

| | Clean master | Patch, limit off | Patch |
|---|---|---|---|
| Quality 1, whole run | 12.4 s | 11.2 to 11.9 s | 5.0 to 5.3 s |
| Quality 15, whole run | 80.5 s | 71.3 to 72.0 s | 9.7 to 10.0 s |
| **Per pass** | **12.2 ms** | **10.7 ms** | **0.83 ms** |
| `away3d_advanced_shallow_water_demo`, run time | 13.3, 13.4 s | not run | 5.7, 5.9 s |

What remains per pass is mostly clearing the whole target; that is inferred, not measured.

## 5. Gate

| Check | Result |
|---|---|
| Rows with a filter, `cacheAsBitmap`, `applyFilter`, displacement, mask or blend (227 rows) | 1 picture moved: `bevel` (section 3) |
| Remaining standing canary rows (150) and AVM1 LOW picture rows (59) | 0 moved |
| All 436 rows together | 593 of 594 pictures equal by md5; every trace result the same on both sides |
| Regression fixtures | Only those inside the 436 rows were run, not the whole suite |
| No-graphics leg, 57 rows naming `applyFilter` or a displacement map | same result on both sides, 56 pass |
| Limit on against limit off, the twelve headline rows | 12 of 12 equal |
| The same on 24 random movies (LOW and HIGH: strokes, rotation, nesting, blends, `cacheAsBitmap`, 1 to 3 filters, distances to 90 px, partly off stage) | 24 of 24 equal |

Four rows fail their trace on this box on both sides, so not from this patch: `regression/avm2_timeline_gradients`, `avm2_timeline_stroke_gradient`, `avm2_graphics_runtime`, and `avm1/globals_monkeypatch` (no-graphics). The three regression rows pass in CI's last results; I did not look for the cause of the difference.

**Can the random movies see a short bound?** I broke each part on purpose and ran 12 of them. No blur reach: 10 differ. No composite offset: 4. No inner-glow reach: 5. No shadow shift: 4. Removing the full layer for a filter inside another capture: none differ, so that guard is a precaution which no test here proves necessary.

The random movies are AVM1. Turned layers, text and displacement mode `color` are covered only by the corpus rows.

## 6. Filter fixtures in `regression/` without a Flash golden

Each golden was compared pixel by pixel with every picture in the history repo. `avm1_dynclip_color_transform` and `avm1_runtime_filters_cm_bitmap` equal both the Linux and Windows captures.

| Fixture | Golden now |
|---|---|
| `avm1_placed_drawing_color` | Ruffle's picture |
| `avm1_po3_color_matrix_live_clear` | Ruffle's picture |
| `layer_group_filtered_child`, `avm2_layer_group_filtered_child` | Ruffle's picture, also derived by hand |
| `avm2_parent_child_render`, `avm2_timeline_gradients`, `avm2_timeline_stroke_gradient` | no matching picture found; the last two have tolerance 255, so they check nothing |

`lowq_sample_point_probe` says its golden is Flash, but I found no matching file. `avm1_bitmap_keep` and `avm2_bitmap_keep` say theirs is computed, yet both equal a Flash capture, so their notes can be updated.

Trace-only filter fixtures that name no capture: `avm1_applyfilter_kernels`, `avm1_applyfilter_convolution_not_cm`, `avm1_filter_list_overflow` (Ruffle's trace), `avm2_applyfilter_bevel_sample`, `avm2_applyfilter_glow_kernels`, `avm2_applyfilter_gradient_opaque`, `avm2_bitmapdata_draw_filtered`.

## 7. The translucent `Bitmap` rule

I rendered two rows over black and over white to get each pixel's colour and alpha, then predicted the picture. A model of our own blend reproduces our picture with 0 misses, so the method is sound.

| Row | Translucent channels | We miss | `dst (256 - a) >> 8` misses |
|---|---|---|---|
| `avm2/bitmapdata_applyfilter_blur` (golden is Flash) | 785,262 | 158,803 | 53,364 (5,052 of them by 1; the rest is label text) |
| `avm2/bitmapdata_applyfilter_colormatrix` (source of golden unknown) | 464,505 | 32,158 | 96,088 |

At alpha 202 over 238, the first golden adds 50 and the second 49. Exact rounding gives 49, so the second golden is probably Ruffle's blend. Landing the rule now would put that passing row (tolerance 1) at risk, and no headline row would flip. It also needs a shader blend with a stage copy for each such bitmap, because the GPU rounds before it blends.

Completion mechanism: capture 1 below. If Flash gives 50 there, the rule is confirmed and that golden needs replacing.

## 8. EXPECTED-FLIP LEDGER

- Trace: none.
- Pixels, pass/fail: none.
- Picture that moves without flipping: `visual/filters/bevel`, 7,075 -> 6,274 outliers.
- Anything else that moves is a regression from this patch.

## 9. New unclaimed leads

1. **AVM2 has the same twip rounding before the LOW snap** (`avm2_display.c`). I left it because no AVM2 row shows the fault. It needs a capture of a scaled AVM2 parent with a child near x.4977 px.
2. The LOW curve scan is all that is left in `drop_shadow_angles`, `displacement_map` and `blur_size_grows`.
3. Each filter pass still clears the whole layer. A smaller layer would remove that.

## LOCAL ORACLE REQUESTS

1. `avm2/bitmapdata_applyfilter_colormatrix/test.swf`, frame 1, LOW, Linux and Windows. Decides section 7.
2. `regression/{avm1_placed_drawing_color,avm1_po3_color_matrix_live_clear,layer_group_filtered_child,avm2_layer_group_filtered_child,avm2_timeline_gradients,avm2_timeline_stroke_gradient}/test.swf`, frame 1, and `regression/avm2_parent_child_render/test.swf` with `child.swf` beside it, frame 6. At each test's own quality, Linux and Windows, to replace the goldens in section 6.
3. The trace of the seven trace-only fixtures in section 6, Linux.
