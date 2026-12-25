# w2-filters: display filters at LOW against real Flash

Session 32, wave 2, implementation. Clean leg and patch base: `origin/master` `7d1a66d7`; the runs used `ae76aa8f`, from which it differs only in result files and `README.md`. Upstream Ruffle: `8ac301c93`.
**This changes AVM2 rendering and `avm2_bitmap.c`: grade it with `categories=full`.** Counts below are colour channels
(3 per pixel) over 0 / over 2 levels / largest difference, unless a line says px.

**New files:** this report and `w2-filters.patch`. No new source file, no new fixture directory.
**Existing regression files edited (they are in the patch):** `regression/{avm1_runtime_filters, avm1_display_filter_growth_edge_scale,
avm1_nested_po3_filters, avm1_runtime_filters_cm_bitmap, avm1_dynclip_color_transform}/test.toml`, `regression/README.md` (two rows), and
`ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry, at the end).

## 1. Verdicts

| Subject | Verdict |
|---|---|
| Filter arithmetic against Flash Player 32 | **GO.** Blur, glow, shadow, bevel, displacement and the final blend are now Flash's integer arithmetic |
| Rows that become exact against Flash | `glow_pass_scaling`, `displacement_map_through_filters`, `displacement_map_through_applyFilter`, `empty_child_filter_bounds` (joining `blur_fractional`, `blur_quality`, `blur_pass_scaling`) |
| Largest remaining gaps | The host's device font in the labels, a few source pixels of curved strokes, and one background row. None is in a filter |
| Pixel flips on the corpus | None. Every corpus row keeps its verdict on both axes |
| Rows failing against Ruffle's goldens | The bevel, glow and drop shadow rows still fail. Their goldens are not Flash, and Flash's own two platforms differ there, so they cannot be replaced (section 5) |
| `NO_GO_REGISTER` line "GPU display-filter growth" | **Reopen and close as done.** Its one visible part, the kernel's tail length, is fixed: `regression/avm1_display_filter_growth_edge_scale` went from 9,216 / 1,148 / 255 to 987 / 0 / 1 |

## 2. The rows, before and after

LNX and WIN are the Flash Player 32 captures. `size` = the test scales its window, so the capture cannot be compared.

| row | golden:LNX | WIN:LNX | before ours:golden | after ours:golden | before ours:LNX | after ours:LNX | before ours:WIN | after ours:WIN |
|---|---|---|---|---|---|---|---|---|
| any_blur_scales_with_screen | size | 0/0/0 | 5/0/1 | 0/0/0 | size | size | size | size |
| avm1_convolution_initialization | - | 0/0/0 | - | - | - | - | - | - |
| bevel | 290427/145782/254 | 46243/4568/254 | 247805/129748/254 | 286475/141305/254 | 221440/60298/254 | 30871/10209/254 | 221298/59830/254 | 64999/9986/254 |
| bevel_full | 597873/194325/254 | 84365/8537/254 | 480590/145433/254 | 586332/182766/254 | 424568/84358/254 | 51817/11793/254 | 425570/85171/254 | 114810/11896/254 |
| bevel_inner | 243345/115463/254 | 72764/8948/254 | 175703/66474/254 | 233146/105189/254 | 192150/67837/254 | 20171/11600/254 | 190709/68892/254 | 78776/12032/254 |
| bevel_outer | 523910/169779/255 | 76777/8009/254 | 405427/115003/255 | 512338/158342/255 | 360435/80653/255 | 43807/11857/254 | 367051/81871/255 | 104235/11306/254 |
| blur_fractional | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| blur_pass_scaling | 73140/0/2 | 0/0/0 | 73140/0/2 | 73140/0/2 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| blur_quality | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| blur_scales_with_screen | size | 0/0/0 | 74375/73025/42 | 74375/73025/42 | size | size | size | size |
| blur_size_grows | 132509/107455/230 | 9487/39/230 | 131717/105882/230 | 132571/107528/230 | 53375/253/230 | 5541/171/230 | 53002/221/230 | 4308/144/230 |
| color_matrix | 0/0/0 | 0/0/0 | 16626/0/1 | 16626/0/1 | 16626/0/1 | 16626/0/1 | 16626/0/1 | 16626/0/1 |
| color_matrix_transparent | 0/0/0 | 0/0/0 | 384/0/1 | 384/0/1 | 384/0/1 | 384/0/1 | 384/0/1 | 384/0/1 |
| displacement_map | 183043/100840/254 | 78538/10233/101 | 110378/52111/254 | 182909/100758/254 | 174811/88527/254 | 2456/998/236 | 175844/86667/254 | 79734/10997/236 |
| displacement_map_scales_with_screen | size | 0/0/0 | 241/0/1 | 12570/0/1 | size | size | size | size |
| displacement_map_through_applyFilter | 0/0/0 | 0/0/0 | 8142/0/2 | 0/0/0 | 8142/0/2 | 0/0/0 | 8142/0/2 | 0/0/0 |
| displacement_map_through_filters | 3600/0/2 | 0/0/0 | 8110/0/2 | 3600/0/2 | 7320/0/2 | 0/0/0 | 7320/0/2 | 0/0/0 |
| drop_shadow | 52911/49187/255 | 1709/1664/255 | 50917/48365/255 | 51095/47334/255 | 27365/10234/255 | 7393/4861/255 | 27211/9978/255 | 7110/4596/255 |
| drop_shadow_angles | 71386/68725/255 | 176/176/255 | 71403/69554/255 | 71369/68843/255 | 16120/10468/255 | 3377/3364/255 | 15956/10292/255 | 3201/3188/255 |
| drop_shadow_scales_with_screen | size | 0/0/0 | 1200/1200/255 | 1200/1200/255 | size | size | size | size |
| empty_child_filter_bounds | 0/0/0 | 0/0/0 | 1644/0/1 | 0/0/0 | 1644/0/1 | 0/0/0 | 1644/0/1 | 0/0/0 |
| glow | 32857/31905/255 | 1598/1563/255 | 30409/30083/255 | 31129/30199/255 | 10555/6718/255 | 3367/3319/255 | 10412/6557/255 | 3186/3158/255 |
| glow_pass_scaling | 280/280/100 | 0/0/0 | 0/0/0 | 280/280/100 | 280/280/100 | 0/0/0 | 280/280/100 | 0/0/0 |
| glow_with_alpha_strength | 327159/94842/254 | 9347/7758/254 | 270256/84951/254 | 316110/84205/254 | 178332/20680/254 | 30323/11710/254 | 176853/19846/254 | 27858/10876/254 |
| glow_without_composite_source | 31715/30910/255 | 1614/1587/255 | 29190/29034/255 | 29990/29224/255 | 11357/7427/255 | 3429/3417/255 | 11202/7242/255 | 3232/3232/255 |
| avm2/bitmapdata_applyfilter_blur | 329809/131298/246 | 50992/39042/246 | 233301/86332/238 | 233301/86332/238 | 160810/46906/246 | 160810/46906/246 | 156050/41006/246 | 156050/41006/246 |
| from_shumway/acid/acid-filter | 0/0/0 | 0/0/0 | 38470/200/255 | 16/16/255 | 38470/200/255 | 16/16/255 | 38470/200/255 | 16/16/255 |

`glow_pass_scaling`, before against LNX: the row was exactly Ruffle's golden, which is 280 channels off Flash.
`bitmapdata_applyfilter_blur` is unchanged: its remainder is the host font and lead 1, not the blur.

## 3. What was wrong, stage by stage

Each rule was fitted on the rows in the second column and then checked on the held-out rows, which took no part in the fit.

| Rule | Fitted on | Held out |
|---|---|---|
| **1. Source bitmap (LOW).** A filtered object is rasterised in its own bitmap: point ties and the curve walk use the bitmap's frame, and the bitmap is one band, not the stage's 16 strips | `drop_shadow_angles` | `glow`, `drop_shadow`, `bevel` |
| **2. Placement (LOW).** The object's own translation is rounded to whole pixels, ties to even, and the whole matrix moves with it (125.5 to 126, 204.5 to 204) | `drop_shadow_angles` | `bevel`, `glow` |
| **3. Blur.** Each pass is `floor(sum / size)`; all X passes, then all Y; the size keeps 6 significant bits. An inner glow or shadow blurs the inverted alpha | the CPU `applyFilter` model (earlier captures) | `glow_pass_scaling` (0), `avm1_runtime_filters` (54 / 0 / 1), `avm1_display_filter_growth_edge_scale`, `avm1_nested_po3_filters` |
| **4. Bevel and shadow sample.** Bilinear at 1/256 px, floored | the CPU model | `bevel_outer`, `bevel_full` |
| **5. Filter colour.** `mul8(mul8(rgb, alpha), amount)`, `mul8(x, a) = (x a + 127) / 255` | `glow_with_alpha_strength`: 0 misses in 18 cells | `bevel_full`, `applyfilter_glow` and `_bevel` fixtures (0) |
| **6. Composite.** Outer: `(o (256 - da) >> 8) + d`. Knockout: `mul8(o, 255 - da)`. Inner: source-atop on the straight colour | `bevel` | `bevel_inner`, `bevel_outer` |
| **7. Final blend on the stage (LOW).** `src + (dst (256 - a) >> 8)`, floored. The GPU's fixed blend rounds, so the stage is copied and a shader blends | `acid-filter`: 5,031 wrong channels in the prototype to 16 | `bevel`, and tile 1 of `bitmapdata_applyfilter_blur` (offline: 0 misses) |
| **8. Translucent gradient inside a filter bitmap (LOW).** Premultiplied as `c (a + 1) >> 8` | `bevel` | `bevel_outer`, `bevel_inner` |
| **9. Group alpha on a filtered bitmap.** `c floor(256 alpha) >> 8` | `empty_child_filter_bounds` (0) | `group_alpha_shadow_shape_a50` and its AVM2 twin: 10,668 to 132 channels, all off by 1 |
| **10. Displacement tap.** Bilinear at 1/256 px, each of the four weights floored to 8 bits, alpha included, so an opaque source comes out at alpha 253 to 255. Outside the map nothing moves | left half of `displacement_map_through_filters` | its ten other bitmaps, at ten scales (0); all of `displacement_map_through_applyFilter` (0) |
| **11. Displacement modes.** `color`: each tap outside the source is the colour, and a band of half the scale is painted around it. `ignore`: one axis at a time | `displacement_map`, one tile each | **none**: no other capture uses these modes (request 2) |
| **12. Gradient drawn by `BitmapData.draw` at LOW (AVM2).** One ramp entry, read at the pixel's corner: the law `w2-gradients` landed for the stage and for AVM1, which had not reached `avm2_cpu_raster.c` | nothing: the law is `w2-gradients`' own, fitted on other rows | the map in `displacement_map`: 26 of 120,000 channels miss (31,578 before) |

Rule 11 falls short of the brief's two held-out rows. It is in the patch because the capture leaves little room (tile `color`: 3,249 channels off with
one test per pixel, 734 with one per tap; `ignore`: 1,492 against 767 axis by axis), but the coordinator can drop it alone: it is the `band`, `oob` and
`mode == 3.0` lines of `displace_wgsl` and their twins in `dm_sample` and `bd_displace_source_region`.

**Where.** `render_webgpu.c`: `lowq_copy_stage`, `lowq_stage_draw`, `render_webgpu_resume_pass_filtered`, `g_filter_surface`, `lowq_surface_frame`, `lowq_scan_style`, `LOWQ_PREMUL_*`, `blur_wgsl`, `blur_box_kernel`,
`render_webgpu_run_blur`, `render_webgpu_bevel_offset`, `compose_wgsl`, `composite_wgsl`, `lowq_composite*`, `displace_wgsl`. `tag.c`: `lowq_whole_px`,
`cab_snap_delta`, `render_filtered_core`. `avm2_display.c`: `avm2_filter_screen_rect`, `avm2_render_filtered`. `avm2_bitmap.c`: `fb_ink`,
`fb_glow_composite`, `dm_sample`, `bd_displace_source_region` (AVM1 `applyFilter` compiles the same code). `avm2_cpu_raster.c`: `ramp_pos`.
Owners by line: `render_webgpu.c:545` (`LOWQ_PREMUL_VS`), `:5962` to `:6014` (frame), `:7893` (blur shader), `:8031` (stage blend), `:8078` (compose), `:9532`
(resume), `:9857` and `:9883` (kernel, blur), `:9984` (bevel offset), `:10063` (stage copy), `:10405` (displacement); `tag.c:4029`, `:4038`, `:5915`;
`avm2_display.c:22423`, `:22704`; `avm2_bitmap.c:3639`, `:3663`, `:4155`, `:4234`; `avm2_cpu_raster.c:192`.

**Cost.** The gate found this one. `avm2/away3d_advanced_shallow_water_demo` (LOW, 462 filtered objects in 20 frames) takes 11.8 s here on master.
My first version more than doubled its time, which on CI (13.9 s today, limit 30 s) would have lost its trace. It now takes 15.4 s here, so expect about 18 s on CI. What
fixed it, with the picture unchanged: the un-premultiply table only in the shader that needs it, no blur pass for a 1 px window, a plain blur entry point,
and one stage copy taken while the main pass is already closed. The rest is per-pixel work over a stage-sized layer (lead 5). No GPU here, so no GPU timing.

## 4. Where Linux and Windows differ

- **Bevel, glow and drop shadow rows: the labels.** Differences over 60 levels are the `_sans` text ("Knockout", "In", "Out", "Full"), which uses the
  host's font. On `bevel`, 1,228 of the 1,824 px over 2 levels are over 60.
- **`bevel*`: 1 or 2 levels inside the disc** (19,881 to 31,120 px). It is filled with a gradient, which Windows computes differently.
- **`displacement_map`: the map is a gradient too.** Windows cuts to a ramp entry where Linux rounds; the shift then moves displaced edges.
- **`blur_size_grows`, `drop_shadow_angles`:** 13 and 60 px, at stroke edges, some then spread by the blur.

## 5. Goldens to replace

Linux equals Windows on these three, and the golden is Ruffle's. Not edited here (`fixes.json` is the coordinator's).

| Row | Golden against Flash | Ours against Flash | Picture |
|---|---|---|---|
| `visual/filters/glow_pass_scaling` | 280 / 280 / 100 | **0** | `visual__filters__glow_pass_scaling.low.lnx.png` |
| `visual/filters/displacement_map_through_filters` | 3,600 / 0 / 2 | **0** | `visual__filters__displacement_map_through_filters.low.lnx.png` |
| `visual/filters/blur_pass_scaling` | 73,140 / 0 / 2 | **0** | `visual__filters__blur_pass_scaling.low.lnx.png` |

All are in `wave-1-captures/wave-2-prep/filters-gradients/`. **`glow_pass_scaling` should be replaced with this patch**: see the ledger.
Not replaceable (Linux and Windows differ): `bevel*`, `glow`, `glow_with_alpha_strength`, `glow_without_composite_source`, `drop_shadow`,
`drop_shadow_angles`, `displacement_map`, `blur_size_grows`, `avm2/bitmapdata_applyfilter_blur`.

## 6. Gate

Same box, both trees at the same master commit, recompiler rebuilt (identical binaries), generated C cleared first.

| Check | Result |
|---|---|
| **267 rows** that use a filter, `cacheAsBitmap`, `applyFilter` or a displacement map, at the quality each test sets, graphics mode (includes 74 `regression` rows) | **No verdict changed.** 183 pictures identical. The rest are the headline table and the list below |
| **Canary**, the 163 members not among those 267 | 207 pictures, **all byte-identical**; no status changed |
| **No-graphics**, the 22 `applyFilter` and displacement rows | 22 of 22 pass |
| `avm2/away3d_advanced_shallow_water_demo` | timed out in **both** trees while four jobs ran, so rerun alone: 11.8 s before, 15.4 s after, no timeout; fails on pixels as before |

**Regression suite:** 145 of its 486 rows were run (74 here, 71 in the canary). The other 341 were not: none uses a filter, a cached bitmap or a displacement map. Two
fail in both trees, `avm2_layer_group_alpha` (2,320 outliers) and `avm2_layer_group_erase` (117), with the same picture before and after.

**Qualities:** 92 rows are LOW and 175 use another or the default quality. Each row ran at its own quality only: none was re-run at the other one.

**Nothing left out by name:** a string scan of every other `test.swf` in the corpus found no picture row that names a filter class, `cacheAsBitmap` or
`applyFilter`, and no LOW row that draws a gradient through `BitmapData.draw` (rule 12). A filter placed only by a `PlaceObject3` tag has no such string.

Rows outside the headline table whose picture moved (counts against the test's golden, before to after):

| Row | Before | After |
|---|---|---|
| `from_shumway/acid/acid-filter-2` | 83,894 / 3,262 / 12 | 17,062 / 2,556 / 11 |
| `from_shumway/bitmapbuttons` | 22,058 / 214 / 9 | 22,016 / 197 / 9 |
| `regression/avm1_runtime_filters` | 34,714 / 3,056 / 56 | 54 / 0 / 1 |
| `regression/avm1_display_filter_growth_edge_scale` | 9,216 / 1,148 / 255 | 987 / 0 / 1 |
| `regression/avm1_nested_po3_filters` | 6,928 / 0 / 2 | 144 / 0 / 1 |
| `regression/{,avm2_}group_alpha_filter_cm`, `{,avm2_}group_alpha_layer_inner`, `{,avm2_}layer_group_alpha_transparency` | 17,600 / 0 / 1 | 0 |
| `regression/{,avm2_}group_alpha_shadow_shape_a50` | 10,668 / 0 / 1 | 132 / 0 / 1 |
| `visual/cache_as_bitmap/cab_mask_filters` | 228 / 0 / 2 | 26 / 0 / 1 |
| `visual/edittext/edittext_border_filters` | 505 / 23 / 32 | 38 / 23 / 32 |
| `visual/cache_as_bitmap/contains_grown_filter` (golden is Ruffle's) | 176 / 0 / 1 | 388 / 0 / 1 |
| `regression/avm1_dynclip_color_transform` (golden is Ruffle's) | 0 | 856 / 856 / 4 |
| `regression/avm1_runtime_filters_cm_bitmap` (golden is Ruffle's) | 0 | 1,112 / 1,112 / 3 |

`visual/edittext/edittext_selection_color` and `visual/cache_as_bitmap/edittext_scroll` also moved, with no verdict change.

**Tolerances edited.** Tightened to 1 level, 0 outliers, because we now match: `avm1_runtime_filters`, `avm1_display_filter_growth_edge_scale`,
`avm1_nested_po3_filters`. **Loosened**, because their goldens are Ruffle's and we now follow Flash's glow: `avm1_dynclip_color_transform` (to 4) and
`avm1_runtime_filters_cm_bitmap` (to 3). No Flash picture of those two exists, so that they moved the right way is inferred from the other glow rows
(request 1). Without the looser budgets both would fail.

## 7. Expected-flip ledger

| Axis | Row | Expected |
|---|---|---|
| Trace | all | **no change** |
| Pixels, corpus | all | **no pass / fail change** |
| Pixels, `regression` | all | no change **with this patch's `test.toml` edits**; without them `avm1_dynclip_color_transform` and `avm1_runtime_filters_cm_bitmap` fail |

Outlier counts that move without a flip: every row marked changed in sections 2 and 6. The bevel rows and `displacement_map` get **further** from their Ruffle
goldens (`bevel` 129,748 to 141,305 channels over 2 levels) while getting closer to Flash (60,298 to 10,209). That is not a regression.

Watch:
- `visual/filters/glow_pass_scaling` keeps passing only because its tolerance is 100 and its largest difference from the golden becomes exactly 100. Replace the golden.
- `avm2/away3d_advanced_shallow_water_demo`: a trace timeout would come from this patch's cost. Expected about 18 s against the 30 s limit.

## 8. Not finished, and what would finish it

- **Stroke pixels in the source bitmap**: `drop_shadow_angles` has 1,168 px left, about 28 source pixels per copy of the shape and the squares the blur makes
  of them. They are on thin curved strokes, and `w2-lowq-strokes`' landing did not move them. It did fix `blur_size_grows`: with it that row is 5,541 / 171 / 230, where the same filter code gave 108,725 / 49,445 on the older strokes. Needs
  a LOW capture of that shape's strokes with no filter.
- **`color_matrix` (16,626 / 0 / 1) and `color_matrix_transparent` (384 / 0 / 1)** pass and were left alone. Flash floors where we round (7.58 gives
  7). An 8.8 coefficient floored before the sum fits, but two rows cannot tell it from other forms. Needs a capture with a coefficient sweep.
- **The band of mode `color`** uses half the scale. The captured `generateFilterRect` rule uses the map's largest distance from 128, which is the same for any
  map that reaches 0. Needs a capture with a weak map.
- **`acid-filter`: 8 px** left: the bottom corner pixels of unblurred shapes (y = 236 and 308), white in Flash, filled in ours. A raster tie, not a filter.

## 9. New unclaimed leads

1. **A translucent `Bitmap` on the stage at LOW uses rule 7 too.** For tile 1 of `avm2/bitmapdata_applyfilter_blur`, `round(c a / 255) + (dst (256 - a) >> 8)`
   gives Flash's picture with 0 misses; we miss 13,806 channels by 1. Also the 123 channels left in `regression/avm1_applyfilter_dropshadow`. Owner: LOW
   blending. It needs the shader blend of `lowq_composite`, or a fixed-blend trick (output `rgb - 0.5/255` with alpha `a / 256`), which fails where `rgb` is 0.
2. **`visual/filters/bevel`, background row y = 305:** a horizontal checkerboard edge switches one row later than Flash (white dashes across the whole width).
   Nothing to do with filters; probably a tie in the background's own raster.
3. **Translucent gradients drawn straight on the stage** do not follow rule 8: applied to `avm2/graphics_gradients` it turns a random 1-level error into a
   steady one. A second rule is hiding there (`w2-gradients`).
4. **`regression/avm1_runtime_filters_cm_bitmap` and `avm1_dynclip_color_transform` still have Ruffle goldens** (exporter `0ddd12b6a`), as may other filter fixtures of that run.
5. **Filter passes run over the whole stage-sized layer.** A scissor to the object's bounds plus its reach would make small filtered objects nearly free, in the
   browser too. It needs bounds that never fall short (text overflow, turned children).
6. **`BitmapData.draw` gradients at HIGH (AVM2)** still interpolate. `w2-gradients` found one entry per pixel at every quality on the stage; request 3 settles it here.

## LOCAL ORACLE REQUESTS

1. `ruffle-tests/tests/swfs/regression/{avm1_runtime_filters_cm_bitmap,avm1_dynclip_color_transform}/test.swf`, frame 1, HIGH, Linux and Windows: to replace their goldens.
2. `DisplacementMapFilter` on a 40 x 40 bitmap with sharp edges at integer coordinates, LOW: modes `color` and `ignore` at scales 15, 16 and 50, once with a map
   that spans 0 to 255 and once with one that spans 100 to 156. It holds out rule 11 and settles the band.
3. `BitmapData.draw` of a linear, a radial and a focal gradient (opaque and translucent), LOW and HIGH, read back with `getPixel32`: it checks rule 12's linear and focal arms and settles lead 6.
