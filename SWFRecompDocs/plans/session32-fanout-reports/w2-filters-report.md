# w2-filters: display filters at LOW against real Flash

Session 32, wave 2, implementation. Upstream Ruffle: `8ac301c93`.

**This is a second delivery.** Master already has the first one (`37efbe90`, with its follow-up `9f8562f4`). `w2-filters.patch` is only what master lacks: a
small rule that makes two more rows pass, and two guards for filters inside turned (3D) objects. Patch base: `origin/master` `5ca59214`. The runs used
`7201a51d`, which differs from it only in result files and `README.md`.
**AVM2 rendering changes: grade with `categories=full`.** Counts are colour channels over 0 / over 2 levels / largest difference, unless a line says px.

**New files:** this report and `w2-filters.patch`. No new source file, no new fixture.
**Files the patch edits:** `SWFModernRuntime/src/rendering/render_webgpu.c`, `SWFModernRuntime/src/avm2/avm2_display.c`,
`ruffle-tests/render_canary_tests.txt` (one member at the end, `from_shumway/acid/acid-filter`), and one line in this slot's own entry of
`ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`.

## 1. Verdicts

| Subject | Verdict |
|---|---|
| This patch | **GO.** `from_shumway/acid/acid-filter` and `visual/filters/displacement_map` go from FAIL to PASS on pixels. Nothing is lost |
| Filter arithmetic against Flash Player 32 | **Done, except the colour matrix.** Eight of the rows in section 2 are exact |
| What is left on the bevel, glow and shadow rows | Mostly the label text, drawn in the host's font, and 3 or 4 source pixels per shape |
| `visual/filters/color_matrix` | **Not finished:** one colour is off by one level, and the captures cannot settle the rule (section 7) |
| `NO_GO_REGISTER` line "GPU display-filter growth" | Reopened and closed as done; master already says so |

## 2. The rows, before and after

LNX and WIN are the Flash Player 32 captures. "Ruffle golden" is the golden this slot started with; it is not Flash on most of these rows. Master now grades
against the Linux capture, so there "ours against the golden" equals "ours : LNX". `size` = the test scales its window, so the capture cannot be compared.
"Before any filter work" is master at `ae76aa8f`; the last two "ours" columns were run on the same box, one after the other.

| Row | Ruffle golden : LNX | WIN : LNX | Ours : LNX, before any filter work | Ours : LNX, master now | **Ours : LNX, this patch** | Ours : WIN, this patch | Verdict, master to patch |
|---|---|---|---|---|---|---|---|
| `any_blur_scales_with_screen` | size | 0 / 0 / 0 | size | size | size | size | PASS |
| `bevel` | 290427 / 145782 / 254 | 46243 / 4568 / 254 | 221440 / 60298 / 254 | 30871 / 10209 / 254 | 14321 / 6330 / 254 | 51406 / 5914 / 254 | FAIL |
| `bevel_full` | 597873 / 194325 / 254 | 84365 / 8537 / 254 | 424568 / 84358 / 254 | 51817 / 11793 / 254 | 26724 / 10968 / 254 | 95603 / 10931 / 254 | FAIL |
| `bevel_inner` | 243345 / 115463 / 254 | 72764 / 8948 / 254 | 192150 / 67837 / 254 | 20171 / 11600 / 254 | 15100 / 10988 / 254 | 76026 / 11347 / 254 | FAIL |
| `bevel_outer` | 523910 / 169779 / 255 | 76777 / 8009 / 254 | 360435 / 80653 / 255 | 43807 / 11857 / 254 | 22980 / 10988 / 254 | 87021 / 10409 / 254 | FAIL |
| `blur_fractional` | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | PASS |
| `blur_pass_scaling` | 73140 / 0 / 2 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | PASS |
| `blur_quality` | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | PASS |
| `blur_scales_with_screen` | size | 0 / 0 / 0 | size | size | size | size | FAIL |
| `blur_size_grows` | 132509 / 107455 / 230 | 9487 / 39 / 230 | 53375 / 253 / 230 | 5419 / 45 / 230 | 5419 / 45 / 230 | 4194 / 30 / 228 | FAIL |
| `color_matrix` | 0 / 0 / 0 | 0 / 0 / 0 | 16626 / 0 / 1 | 16626 / 0 / 1 | 16626 / 0 / 1 | 16626 / 0 / 1 | FAIL |
| `color_matrix_transparent` | 0 / 0 / 0 | 0 / 0 / 0 | 384 / 0 / 1 | 384 / 0 / 1 | 384 / 0 / 1 | 384 / 0 / 1 | PASS |
| `displacement_map` | 183043 / 100840 / 254 | 78538 / 10233 / 101 | 174811 / 88527 / 254 | 2390 / 932 / 236 | 1421 / 114 / 101 | 79016 / 10309 / 101 | **FAIL to PASS** |
| `displacement_map_scales_with_screen` | size | 0 / 0 / 0 | size | size | size | size | PASS |
| `displacement_map_through_applyFilter` | 0 / 0 / 0 | 0 / 0 / 0 | 8142 / 0 / 2 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | PASS |
| `displacement_map_through_filters` | 3600 / 0 / 2 | 0 / 0 / 0 | 7320 / 0 / 2 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | PASS |
| `drop_shadow` | 52911 / 49187 / 255 | 1709 / 1664 / 255 | 27365 / 10234 / 255 | 7393 / 4861 / 255 | 5326 / 2805 / 255 | 5043 / 2540 / 255 | FAIL |
| `drop_shadow_angles` | 71386 / 68725 / 255 | 176 / 176 / 255 | 16120 / 10468 / 255 | 3377 / 3364 / 255 | 717 / 717 / 255 | 541 / 541 / 255 | FAIL |
| `drop_shadow_scales_with_screen` | size | 0 / 0 / 0 | size | size | size | size | FAIL |
| `empty_child_filter_bounds` | 0 / 0 / 0 | 0 / 0 / 0 | 1644 / 0 / 1 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | PASS |
| `glow` | 32857 / 31905 / 255 | 1598 / 1563 / 255 | 10555 / 6718 / 255 | 3367 / 3319 / 255 | 2279 / 2259 / 255 | 2098 / 2098 / 255 | FAIL |
| `glow_pass_scaling` | 280 / 280 / 100 | 0 / 0 / 0 | 280 / 280 / 100 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | PASS |
| `glow_with_alpha_strength` | 327159 / 94842 / 254 | 9347 / 7758 / 254 | 178332 / 20680 / 254 | 30323 / 11710 / 254 | 18511 / 11004 / 254 | 16046 / 10170 / 254 | FAIL |
| `glow_without_composite_source` | 31715 / 30910 / 255 | 1614 / 1587 / 255 | 11357 / 7427 / 255 | 3429 / 3417 / 255 | 2311 / 2299 / 255 | 2114 / 2114 / 255 | FAIL |
| `avm2/bitmapdata_applyfilter_blur` | 329809 / 131298 / 246 | 50992 / 39042 / 246 | 160810 / 46906 / 246 | 160810 / 46906 / 246 | 160810 / 46906 / 246 | 156050 / 41006 / 246 | FAIL |
| `from_shumway/acid/acid-filter` | 0 / 0 / 0 | 0 / 0 / 0 | 38470 / 200 / 255 | 16 / 16 / 255 | 0 / 0 / 0 | 0 / 0 / 0 | **FAIL to PASS** |

`bitmapdata_applyfilter_blur` does not move: what is left is the host's font and the blending of a translucent `Bitmap` (lead 1), not the blur.

## 3. The new rule

At LOW, Flash draws a filtered object into its own bitmap. **A span end that falls exactly between two columns goes to the even column of that bitmap, and the
bitmap's left edge is an odd number of pixels from the object.** The first delivery put that edge at an even distance.

| Row | Role | Wrong px, even edge | Wrong px, odd edge |
|---|---|---|---|
| `visual/filters/drop_shadow_angles` | fitted | 1,168 | **245** |
| `from_shumway/acid/acid-filter` | held out | 8 | **0** |
| `visual/filters/bevel` | held out | 4,541 | **2,380** |
| `visual/filters/drop_shadow` | held out | 1,646 | **937** |
| `visual/filters/glow` | held out | 1,325 | **805** |
| `visual/filters/glow_with_alpha_strength` | held out | 3,907 | **3,668** |
| `visual/filters/bevel_inner` | held out | 3,903 | **3,668** |
| `visual/filters/blur_size_grows` | held out | 15 | 15 (no ties) |

- Only the parity shows: edges at -1, 1, 3, 21 and 257 px give the same count.
- It is odd for objects whose left edge is at 0 and at -0.5 px, and for blurs of 5 to 50 px. Why it is odd is not known; a 1 px margin would explain it.
- No row shows a parity in y.
- The bitmap is one band. With strips, as on the stage, `drop_shadow_angles` has 456 or 483 wrong px instead of 245.
- The first report listed the last 8 px of `acid-filter` as "a raster tie, not a filter". It was this rule.

**Owner:** `render_webgpu.c:6022` (`g_filter_surface`, with the rule) and `:6042` (`render_webgpu_filter_surface_at`).

**Two guards for turned objects.** `3385d513` runs filters inside the flat bitmap of a turned object, which is not the stage:
- `render_webgpu.c:9677`: the stage is no longer copied for the final blend while such a bitmap is open. The copy took the wrong texture, at the bitmap's size.
- `render_webgpu.c:11567` and `:11660`: the bitmap is drawn in its own frame, not in that of a filtered parent. `avm2_display.c:23211`: the rounding uses
  the matrix the object is drawn with (`avm2_drawn_matrix`).

These follow from reading the code. No test row changes because of them.

## 4. What the first delivery changed (already on master)

Blur, glow, shadow, bevel, displacement, group alpha and the final blend in whole levels, as in the entry "s32 Display filters" of
`RUFFLE_VS_FLASH_DIFFERENCES.md`. Each rule was held out on at least two rows, except the displacement modes `color` and `ignore`, which had none;
`9f8562f4` has since corrected them against a capture made for that.

## 5. Where Linux and Windows differ

- **Bevel, glow and shadow rows: the labels** ("Knockout", "In", "Out", "Full"), in the host's font. On `bevel`, 1,228 of the 1,824 px over 2 levels are over 60.
- **`bevel*`: 1 or 2 levels inside the disc** (19,881 to 31,120 px), a gradient that Windows computes differently.
- **`displacement_map`**: its map is a gradient too, and the shift then moves edges.
- **`blur_size_grows`, `drop_shadow_angles`:** 13 and 60 px at stroke edges.

**Goldens.** Nothing is left to replace. `glow_pass_scaling`, `displacement_map_through_filters` and `blur_pass_scaling` (Linux equals Windows) were replaced
when the first delivery landed. The bevel, glow and shadow rows, whose platforms differ, now use the Linux capture by the maintainer's ruling (`7201a51d`).

## 6. Gate

Same box, clean `7201a51d` against this patch. Identical recompilers, generated C cleared, Flash goldens applied in both trees.

| Check | Result |
|---|---|
| **270 rows** that use a filter, `cacheAsBitmap`, `applyFilter` or a displacement map, graphics mode | **2 rows FAIL to PASS, none the other way.** 11 pictures move, all closer to Flash; 221 are identical |
| **Canary**, the 167 members not among those 270 | 211 pictures, **all byte-identical**; no status changes |
| **Regression suite** | 152 of its 507 rows (77 in the gate, 75 in the canary). No status changes. One fails in both trees (lead 2). The other 355 were not run: none that has a picture names a filter or a cached bitmap |
| **No-graphics**, 22 `applyFilter` and displacement rows | 22 pass. Run before the last merge; this patch does not touch that code |

- 94 of the 270 rows are LOW, 176 use another or the default quality. Each ran at its own quality only; none was re-run at the other one.
- The rows were found by a string scan of every `test.swf`. A filter placed only by a `PlaceObject3` tag has no such string and could be missing.
- **Cost.** This patch adds no pass. The first delivery did: `avm2/away3d_advanced_shallow_water_demo` (LOW, 462 filtered objects) went from 11.8 to 15.4 s
  here, against a 30 s limit. Four jobs at once made it time out here in some runs, in both trees. On CI it took 12.5 s before the first delivery, so expect
  about 16 s. No GPU here, so no GPU timing.

## 7. Expected-flip ledger

| Axis | Row | Expected |
|---|---|---|
| Pixels | `from_shumway/acid/acid-filter` | **FAIL to PASS** (0 outliers, limit 0) |
| Pixels | `visual/filters/displacement_map` | **FAIL to PASS** (57 outliers, limit 72). Close to its limit |
| Pixels | everything else | no change |
| Trace | all | no change |

Outlier counts that fall without a flip: `bevel`, `bevel_full`, `bevel_inner`, `bevel_outer`, `drop_shadow`, `drop_shadow_angles`, `glow`,
`glow_with_alpha_strength`, `glow_without_composite_source`.

## 8. Not finished, and what would finish it

- **`visual/filters/color_matrix` (16,626 channels off by 1, tolerance 0) fails, before and after.** One colour is wrong: a green of 7.58 is 7 in Flash and 8 in
  ours. Rounding down is not the rule either: in the same picture 240.77 gives 241 and 232.80 gives 233, and in `color_matrix_transparent` an alpha of 127.75
  gives 128. The same red even gives 8 in 201 px, all in 7 columns at the shape's edges. Seven values and one real matrix leave nothing to hold out, so I
  did not fit a formula. Needs request 1.
- **3 or 4 source px per shape** on `drop_shadow_angles` and `glow`: thin curved strokes, at the same places in every copy. Needs request 2.

## 9. New unclaimed leads

1. **A translucent `Bitmap` on the stage at LOW** follows `round(c a / 255) + (dst (256 - a) >> 8)`: on tile 1 of `avm2/bitmapdata_applyfilter_blur` that gives
   Flash's picture with 0 misses, and we miss 13,806 channels by 1. It needs the shader blend of `lowq_composite`.
2. **`regression/avm2_graphics_runtime` fails its trace on master** (`grad_mid=7f8000`, expected `7c8300`), without this patch. It passed at `2ef4a2be`. `9f8562f4`
   made `BitmapData.draw` read one ramp entry at HIGH too. The expected value is our own old output, not Flash, so the golden probably has to change.
3. **`visual/filters/bevel`, background row y = 305:** a horizontal checkerboard edge switches one row later than Flash. Not a filter.
4. **Filter passes run over the whole stage-sized layer.** A scissor to the object's bounds plus its reach would make small filtered objects nearly free, in the
   browser too. It needs bounds that never fall short (text overflow, turned children).

## LOCAL ORACLE REQUESTS

1. `ColorMatrixFilter` on an opaque 64 x 64 bitmap that holds 64 colours, LOW, as a display filter and through `applyFilter`, read back with `getPixel32`: one
   coefficient swept from 0 to 2 in steps of 1/16, then an offset swept from -128 to 128 in steps of 0.25, then two coefficients at once. Print every
   column of a row, because the edge columns may round differently.
2. The shape of `visual/filters/drop_shadow_angles` at (0, 0) and at (1, 0), LOW, with an identity `ColorMatrixFilter` and with no filter: the source bitmap alone.
