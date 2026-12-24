**Gradient ramps, focal gradients and gradient strokes against real Flash (IMPLEMENTATION).**

1. `visual/drawing_api/gradient_focal_point` (24,109 channels, golden = FP32 exactly): the largest failing row with an exact Flash golden and a simple cause. Then `avm2/graphics_gradients` and `avm2/graphics_draw_triangles` (golden exact).
2. Rows where ours is close to FP32 but the golden is not Flash (`session31-fanout-reports/w3-local-oracles/pixel-provenance/README.md`; channels ours against FP32): `visual/simple_shapes/gradients/radial` 1,386, `from_shumway/acid/acid-gradient` 1,686, `acid-gradient-2` 266, `acid-gradient-0` 61, `from_shumway/gradient` 16. Explain what is left in each and make
   it exact. For `acid-gradient-0` and `gradient` Linux and Windows Flash differ by 1 to 3 levels (`pre-launch-oracles/win-vs-lnx/`), and the golden is neither.
   FP32 pictures of seven of these rows on both platforms, with a comparison table, are in `wave-1-captures/wave-2-prep/filters-gradients/` (`RESULTS.txt`): the platforms differ on `gradient_focal_point` (10,056 channels over 2 levels; the golden is Linux), `radial`, `acid-gradient` and `graphics_gradients`, so the ramp or its coordinates are computed differently there. Fit Linux.
3. `avm1/movieclip_begin_gradient_fill`, `avm1/movieclip_line_gradient_style`, `visual/drawing_api/lines_in_open_fill`, `from_shumway/gradientTransform`: ours against FP32, by cause. FP32 LOW pictures of the first two are in `session28-fanout-reports/lowq-recapture/png/`, on both platforms.
4. List the rows whose golden should be replaced, with Linux and Windows pictures where they agree, and the ones that need a Windows capture.
5. gnash `GradientFillTest` (register: NO-GO, ramp precision): if your ramp becomes exact, count its lines again.

Derive the ramp from pictures, not from Ruffle: table size, rounding of the interpolation, and the fixed-point step of the coordinate. Hold two rows out. Gate: every row with a gradient, LOW and HIGH; `categories=full` if AVM2 changes.
