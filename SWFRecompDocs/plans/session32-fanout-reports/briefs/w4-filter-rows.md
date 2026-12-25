**Display filters: twelve pictures whose goldens are Flash's now (IMPLEMENTATION).**

Continue `w2-filters-report.md` (on master as `37efbe90c`). Since `7201a51d1` these rows are graded against Flash Player 32 on Linux, so they can pass: `visual/filters/` `bevel`, `bevel_full`, `bevel_inner`, `bevel_outer`, `glow`, `glow_with_alpha_strength`, `glow_without_composite_source`, `drop_shadow`, `drop_shadow_angles`,
`displacement_map`, `blur_size_grows`, and `avm2/bitmapdata_applyfilter_blur`. A second Flash picture of each, from Windows, is in `wave-1-captures/wave-2-prep/filters-gradients/`.

1. **Measure all twelve** on clean master: channels over the row's own tolerance, and where they are (filter, label text, background, edges). One table. Labels are device text in the capture host's font: say how much of each row they are, because that part cannot be matched without the font.
2. **Fix what is not label text,** by mechanism, cheapest first. Known leads (section 9 of the report):
   - a translucent `Bitmap` drawn on the stage at LOW: `round(c a / 255) + (dst (256 - a) >> 8)` gives Flash's picture with 0 misses for tile 1 of `bitmapdata_applyfilter_blur`; we miss 13,806 channels by 1. Check the rule on another row before you land it;
   - the background of `visual/filters/bevel`: a horizontal edge at y = 305 switches one row later than Flash across the whole width, probably a tie;
   - `displacement_map` has 932 channels off by more than 2 levels since `9f8562f4c`, which made displacement itself exact (`regression/avm2_displacement_modes`), so look at the map and the picture around it.
3. **Speed:** filter passes run over the whole stage-sized layer. Limit each pass to the object's bounds plus the reach of its filters, with a scissor or a smaller draw. The bounds must never fall short: text that overflows its field, strokes, turned (3D) children, nested filters, `cacheAsBitmap`, `DropShadow` distance, `displace`
   mode `color`. If you cannot bound a case, keep the full layer for it. The pictures must be equal by md5 to the unlimited version on every filter row and every `cacheAsBitmap` row. Report the time per filter pass before and after for a 100 x 100 object on a 1,000 x 1,000 stage, and for `avm2/away3d_advanced_shallow_water_demo`, which is near the CI time limit.
4. **Two regression goldens** may still be Ruffle's pictures from another run: list every filter fixture in `regression/` whose golden does not name a Flash capture, and write one capture request for them.

A tolerance is never raised. Gate: every row with a filter, `cacheAsBitmap`, `applyFilter` or a displacement map, at the quality each test sets, by md5 against clean master with every moved picture explained; the no-graphics leg for `applyFilter` rows.
`w3-pixel-tail` is editing `avm2_cpu_raster.c`, the `draw` walk of `avm2_bitmap.c` and the LOW scan code of `render_webgpu.c`; `w3-avm1-small` the AVM1 blur in `avm1_filter_kernels.c`; `w4-turned-objects` the turned layers. Keep out of those parts.
Hand in an interim state within two hours.
