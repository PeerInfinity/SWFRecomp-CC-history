# w1-bitmap-filters: filter geometry, displacement components, paletteMap, merge/compare/copyPixels rounding, fill parsing

Slot `w1-bitmap-filters`, wave 1 (implementation). Code baseline `f5e4b8a4d` (`origin/master`). Upstream Ruffle read at `3e5914c74`.

**NEW files:** none in the source tree (no new `.c`/`.h`, fixture or canary member). Only this report and
`w1-bitmap-filters.patch`. `RUFFLE_VS_FLASH_DIFFERENCES.md` gains three entries at EOF.

## Verdicts and priced flips

**GO, all twelve failing rows: +12 trace, +2 pixel, 0 losses measured; `_offset_up` goes `ruffle_matched` -> pass.**

| row | before | after |
|---|---|---|
| `avm1/bitmapdata_generatefilterrect` | output_mismatch | pass |
| `avm2/bitmapdata_generatefilterrect` | output_mismatch | pass |
| `avm2/bitmapdata_generatefilterrect_offset_up` | ruffle_matched | pass |
| `avm1/displacementmapfilter_components` | output_mismatch | pass |
| `avm2/displacementmapfilter_components` | output_mismatch | pass |
| `avm2/bitmapdata_palettemap_coercion` | output_mismatch | pass |
| `avm2/bitmapdata_palettemap_index` | output_mismatch | pass |
| `avm1/bitmapdata_copypixels_alpha_point` | output_mismatch | pass |
| `avm1/bitmapdata_copypixels_alpha_point_properties` | output_mismatch | pass |
| `avm2/bitmapdata_compare` | output_mismatch | pass |
| `avm2/bitmapdata_merge` | output_mismatch | pass |
| `visual/avm1_beginfill_undefined` | trace fail, image fail (550 outliers) | trace pass, image pass (0 outliers, max diff 0) |
| `visual/avm2_fill_u32max` | trace fail, image fail (150 outliers) | trace pass, image pass (0 outliers, max diff 0) |
| `avm1/bitmapdata_palettemap_values` | pass | pass |
| `avm1/displacement_map_filter_disposed_map` | pass, image pass | pass, image pass |
| `avm2/displacement_map_filter_disposed_map` | pass, image pass | pass, image pass |

Same box, `--mode=graphics`; the before column is a clean `origin/master` worktree. Every golden is FP32-EXACT
(`pre-launch-oracles/new-rows-fp32/verdicts.txt`).

**Report-only rows (goldens owned by the coordinator, not touched).** Unchanged between the legs:

| row | trace | image |
|---|---|---|
| `visual/cache_as_bitmap/drawing_api` | pass | fail: 299 outliers over the limit of 220, max diff 90, 1 of 4 checks |
| `visual/cache_as_bitmap/avm2_button` | pass | fail: 1310 outliers, max diff 192 (`known_failure`) |

## Expected-flip ledger (check CI against this)

- **Trace, fail -> pass (12):** `avm1/bitmapdata_generatefilterrect`, `avm1/displacementmapfilter_components`,
  `avm1/bitmapdata_copypixels_alpha_point`, `avm1/bitmapdata_copypixels_alpha_point_properties`,
  `avm2/bitmapdata_generatefilterrect`, `avm2/displacementmapfilter_components`, `avm2/bitmapdata_palettemap_coercion`,
  `avm2/bitmapdata_palettemap_index`, `avm2/bitmapdata_compare`, `avm2/bitmapdata_merge`,
  `visual/avm1_beginfill_undefined`, `visual/avm2_fill_u32max`.
- **Trace, `ruffle_matched` -> pass (1):** `avm2/bitmapdata_generatefilterrect_offset_up`.
- **Pixels, fail -> pass (2):** `visual/avm1_beginfill_undefined`, `visual/avm2_fill_u32max`.
- **Losses:** none measured in the 498-row gate below.

- **Moves without flipping (1):** `avm2/graphics_draw_graphics_data` stays `output_mismatch`, 24 -> 38 matching lines.
  Lines that differ from the golden by `diff`: 217 -> 169. **For `w1-avm2-transform`, which owns that row:** the bounds of
  a filled or unstyled path are done here, and `gfx_draw_graphics_data` itself is untouched. Left there: strokes whose
  fill is null or not a fill (no stroke), thickness 0.5 and above 255, and the `#2007` errors.

- **Pixels, moves without flipping (1):** `visual/drawing_api/fills_and_lines` still fails, 41244 -> 39983 outliers, max
  diff 255 both ways. Its 50% `beginFill` is now alpha 127/255 (it was 127.5/255): 17606 px moved, of which 12276 are now
  exact and 128 were exact before. What is left is mostly its strokes, which we draw thinner.

## Mechanisms

**generateFilterRect (both VMs).** We returned the source rect unchanged. New `bd_filter_rect`
(`avm2_bitmap.c`, kernel block, so AVM1 gets the same code through `avm1_filter_kernels_rect`). Fitted against the
goldens before any C was written: blur 400/400 cells, glow 400/400, offset rows 132/132.
- Growth per size and quality: `0, 1, 2.1, 2.7, 3.1, 3.5, 3.8, 4, 4.2, 4.4, 4.6, 5, 6, 6, 7, 7`, with the size at least 1.
  Blur is `round(round(size*G)/2)`; glow, shadow, bevel and gradients are `round_ties_even(size*G/2 + 0.5)`.
- The offset rounds to 1/256 px, then floors (truncates below -256). It uses the filter's own degrees: Ruffle's
  truncated Fixed16 radians miss 10 of the 132 offset rows, exactly the `_offset_up` test.
- Displacement: the largest distance from 128 of the chosen straight channel over the WHOLE map, whatever the map point.
- **Reported rect and kernel padding stay two rules.** No golden ties them together and the `fb_*` padding is untouched.
  The GPU display-filter growth item (register §1b) was not opened.

**Displacement components.** AVM2 stored the component in a `uint8_t`, so 257 aliased to 1; it is now the whole `uint`.
AVM1 `applyFilter` did not support the filter at all (returned -1); it now runs the same kernel, and the component
coerces with ToInt32 (4294967295 is -1, NaN is 0).

**paletteMap (AVM2).** The array's length is taken once per channel, each entry is coerced before the next is read, and
a hole reads through `Array.prototype`.

**merge (AVM2).** See refutation 1. `bd_merge` is new.

**compare (AVM2).** An alpha-only difference is white at the alpha delta (`xxffffff`), not the delta in all four channels.
A null argument is `#2007`, a disposed receiver `#2015`.

**copyPixels (AVM1).** A mask alpha of 255 leaves the source exact; every other alpha keeps the FP32-pinned `>> 8`.
The alphaPoint rules are in the RvF entry.

**beginFill (AVM1).** The colour was read as raw bits. New `drawingBeginSolidFill` serves both call paths: undefined is no
fill, everything else coerces to a number (so `valueOf` runs), and the alpha is a truncated byte.

**Fills (AVM2).** `0xFFFFFFFF` is "no fill" in `beginFill` and as the current `GraphicsSolidFill`, but not inside
`GraphicsStroke.fill`.

## Refutations of the brief

1. **"`merge` rounds down where we round up" is wrong: `merge` was not implemented.** It was registered as a no-op, so the
   destination never changed. The Flash formula also does not clamp multipliers to 0..256, as Ruffle does.
2. **`avm2_fill_u32max` is not only fill parsing.** Six of its lines failed because `drawPath` / `drawGraphicsData`
   geometry never extended the shape's bounds, so `hitTestPoint` rejected every point before looking at the stroke.
   Fixed in `gfx_decode_path` (`avm2_display.c`). A second FP32-EXACT golden, `avm2/graphics_draw_graphics_data`, checks
   the rule and corrected my first version: a path counts towards the bounds even with NO fill and NO line, and such a
   shape is never hit. The second half needed one more line, in the "has this object a shape" test that decides whether
   `hitTestPoint` may fall back to the bounding box.

## Gate and canary

**498 tests, both legs on this box, `--mode=graphics`, captured with `render_canary.py`: 0 losses.** The set is the whole
standing canary (205 entries), 100 `regression/` rows, all 6 `bitmapdata_applyfilter*` rows, all 25 `visual/filters/*` rows,
and every other row found to use `BitmapData`, filters, AVM1 `beginFill`, `drawPath` or `drawGraphicsData`, from_gnash and
from_shumway included.

- **Trace:** 12 rows differ: 11 of the headline rows, all to `pass`, and `avm2/graphics_draw_graphics_data` (24 -> 38
  matching lines). `avm2/bitmapdata_compare` and `avm2/bitmapdata_merge` are not in the 498; they were run as headline
  rows, before and after.
- **Pixels:** 3 of 373 PNGs differ in md5: the two ledger rows and `visual/drawing_api/fills_and_lines` (in the ledger).

The final code was captured in two parts. The 110 `avm1/` and `from_gnash/` rows outside the headline list ran before the
last two edits, which are both in `avm2_display.c` (AVM2 `Graphics` only); every other row ran on the committed source.
I did not repeat those 110: no AVM1 movie reaches that code.

**On the newer master.** `origin/master` moved to `9c67478d` during the session. The patch is a diff against my base
`f5e4b8a4d`; it applies to `9c67478d` with plain `git apply`. The patched tip was built and 34 rows run on it: all headline
rows, `graphics_draw_graphics_data`, `fills_and_lines`, every `bitmapdata_applyfilter*`, the gnash `BitmapData` rows and the
AVM1 filter regression rows. Status, matching lines and image outliers are the same as on the base. The other rows of
the 498 were not repeated there.

## Patch scope

- `SWFModernRuntime/src/avm2/avm2_bitmap.c`: rect helpers, `generateFilterRect`, `merge`, `compare`, `paletteMap`, `dm_component`.
- `SWFModernRuntime/src/avm2/avm2_filters.c`, `include/avm2/avm2_filters.h`: 32-bit components, `avm2_filter_angle_degrees`;
  the now unused `avm2_filter_is_shader_filter` is gone.
- `SWFModernRuntime/src/avm2/avm2_display.c`: `gfx_begin_solid_fill`, path bounds, the shape test for drawn-but-unstyled paths.
- `SWFModernRuntime/src/actionmodern/action.c`: `bitmapDataReadAlphaPoint`, copyPixels mask, `bitmapDataGenerateFilterRect`,
  filter type 9, `avm1FkDisplacement`, `drawingBeginSolidFill`. `setupNativeFuncOwnProps` untouched.
- `SWFModernRuntime/src/actionmodern/avm1_filter_kernels.c`, `include/actionmodern/avm1_filter_kernels.h`: the rect entry point
  and the displacement arm.
- `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`: three entries at EOF.

Runtime only: no recompiler change, no `swf_core.c`, `tag_stubs.c` or `NO_GRAPHICS` arm.

## Unfinished

- **AVM1 `DisplacementMapFilter` as a display filter** still does not render (as before). Completion mechanism: a
  runtime-filter arm in `avm1LowerFilterObject` feeding the existing displacement pass, with a corpus row to grade it.
- **No regression fixture was added.** The new behaviour no corpus row grades (AVM1 `applyFilter` with a missing or
  disposed map) needs a Flash capture first; it is requested below.

## New unclaimed leads

1. **`drawTriangles` has the same bounds hole** as `drawPath` had: `gfx_append_triangles` (`avm2_display.c`) never extends
   the bounds, so `hitTestPoint`, `width` and `getBounds` see nothing. Read from the code, not measured.
2. **AVM1 `merge` clamps its multipliers to 0..256** (`action.c` `bitmapDataMerge`). FP32's AVM2 does not.
3. **AVM2 `perlinNoise` is still registered as a no-op** (`avm2_bitmap.c`), as `merge` was.
4. **`destPoint` in the other AVM2 `BitmapData` methods** goes through ToInt32 (NaN is 0). For `merge`, FP32 treats NaN and
   out-of-range as "copy nothing"; `copyPixels`, `copyChannel` and `paletteMap` may share that rule.

## LOCAL ORACLE REQUESTS

1. **Bounds after `drawTriangles` (AVM2), lead 1.** On a fresh `Shape`, trace `width`, `height`, `getBounds(this)` and
   `hitTestPoint` inside, after `beginFill` + `drawTriangles`, after `lineStyle(4)` + `drawTriangles`, and with neither.
2. **AVM1 `merge` multipliers** 257, 512, -1 and 0x80000000 on one opaque pixel pair (lead 2).
3. **AVM1 `applyFilter` with a `DisplacementMapFilter`** whose map is undefined, then disposed: return value and
   destination pixels. We return 0 and leave the pixels alone.
4. **AVM2 `copyPixels`, `copyChannel` and `paletteMap`** with `destPoint.x` NaN, Infinity and 0x80000000 (lead 4).
