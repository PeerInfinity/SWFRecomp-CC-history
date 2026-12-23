**BitmapData filter geometry, displacement components, paletteMap and fill parsing, AVM1 + AVM2 (M; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-bitmap-filters.patch`.

Rows (exact list: `wave1-new-failing.txt`):
- `avm1/bitmapdata_generatefilterrect` (44/52 lines), `avm2/bitmapdata_generatefilterrect` (242/275), `avm2/…_offset_up` (rm):
  the per-quality blur/glow growth table, convolution matrix growth, offsets. We return the unexpanded rect for most filters. The AVM2
  golden prints a dense growth table (blur × quality): fit the closed form from it and check every cell. Read Ruffle's
  implementation for structure, but where Ruffle is wrong (`_offset_up` is `known_failure`), the golden rules.
- `avm1/displacementmapfilter_components`, `avm2/displacementmapfilter_components`: components outside 1/2/4/8 (0, 3, 5, 257, …)
  mean "none" or combine; the golden lists every case. Also `*_displacement_map_filter_disposed_map` (passing; keep).
- `avm2/bitmapdata_palettemap_coercion`, `_index` (holes read `Array.prototype`; an element getter that mutates the array while
  it is read), and `avm1/bitmapdata_palettemap_values` (passing).
- **Rounding rules**, all failing, goldens FP32-exact: `avm1/bitmapdata_copypixels_alpha_point` and `_properties` (we give `feff0000` for `ffff0000`: an alpha
  multiply by 255 must be exact), `avm2/bitmapdata_compare` (alpha-only differences print `xxffffff`), `avm2/bitmapdata_merge` (rounds down where we round up).
- `visual/avm1_beginfill_undefined` (15 lines) and `visual/avm2_fill_u32max` (15 lines): fill style/colour argument parsing seen
  through hitTest: `beginFill(undefined)` starts no fill, and so on. Trace AND image comparison: report both axes.
- The drifted `visual/cache_as_bitmap/{drawing_api,avm2_button}`: ONLY report status; the coordinator owns those goldens.

Caution: **filter growth is shared** by `applyFilter`, the display filters and cacheAsBitmap. Changing the rect helper can move render rows.
Separate "what `generateFilterRect` returns" from "how much the kernel pads" unless the goldens prove they are one rule, and
run the render canary plus every `bitmapdata_applyfilter*` and `visual/filters/*` row. The GPU display-filter growth item is a
standing NO-GO (register §1b): do not reopen it here.
