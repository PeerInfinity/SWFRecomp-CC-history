**Display filters at LOW against real Flash (IMPLEMENTATION).**

The bevel, glow and drop shadow rows are the largest failing group with a simple scene. `wave-1-captures/wave-2-prep/filters-gradients/` holds FP32 pictures of every `visual/filters/` row, `avm2/bitmapdata_applyfilter_blur` and `acid-filter`, at the test's own quality, from Linux and Windows
(`<suite>__<test>.<quality>.{lnx,win}.png`); `RESULTS.txt` there compares the platforms and the goldens. What it shows already: seven rows have an exact Flash golden (`blur_fractional`, `blur_quality`, `color_matrix`, `color_matrix_transparent`, `displacement_map_through_applyFilter`, `empty_child_filter_bounds`, `acid-filter`); the bevel, `glow*`, `drop_shadow*`,
`displacement_map` and `blur_size_grows` goldens are far from Flash; the platforms differ by a few hundred to 9,000 channels over 2 levels on the bevels, probably at text or edges: find out where. For rows marked `size` the test sets a window or viewport scale, which the capture ignores: those pictures are not comparable.

1. For every failing row under `visual/filters/`, and for `avm2/bitmapdata_applyfilter_blur` and `from_shumway/acid/acid-filter`: a table of golden against FP32, ours against the golden, and ours against FP32. 
2. Diagnose the largest shared difference by stage: source bitmap (its LOW raster, its margin, its origin), blur (kernel, rounding, passes), the bevel's offset and difference, the gradient or strength table, the final compositing. Test each stage alone against the capture; exact arithmetic is the aim, as for `blur_quality`.
3. Implement what you can prove. Hold at least two rows out of every rule.
4. List the rows whose golden should be replaced, with the picture for each. A golden is replaced only when Linux and Windows agree.

`SWFRecompDocs/plans/NO_GO_REGISTER.md` has priced verdicts on filters: read them, and attack them if the new pictures say otherwise. Filters on scaled objects are a separate matter. Gate: every row that uses a filter, `cacheAsBitmap` or `applyFilter`, at LOW and HIGH.
