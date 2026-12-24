**LOW: thick curved strokes, joins, square caps, mitres, and cubic fills (IMPLEMENTATION).**

Read `w1-lowq-curves-report.md` and `w1-lowq-caps-report.md` first; both are on master, and the LOW curve walk is exact on every capture they had. New FP32 LOW captures are in `wave-1-captures/wave-2-prep/` (each `Test.as` describes its grid; use the `test.swf` beside it as the fixture):

1. `thick_curves` (single curves of width 4 to 12 with no caps, and ellipses): how Flash rounds the offset of a curve. Then `avm2/graphics_simple_shapes` (20 channels) and `visual/simple_shapes/strokes/scale`.
2. `cubics` (120 single cubic fills: monotone, S-shaped, turning back): how many quadratics, and how they are rounded at LOW. The HIGH rule of `w1-3d-objects` is on master. Is `avm2/graphics_draw_path` exact now?
3. `thin_bends` (widths 1 to 3, bends of 1 to 6 px, heights 3 to 12): the bend threshold.
4. `joins2` (round joins, turns of 50 to 90 degrees, widths 6 to 24): the piece count and the radius rule.
5. `square_miter`: square caps and mitre joins on slanted legs. No capture had tested them.
6. `from_shumway/acid/acid-stroke-0`: 137 of its wrong pixels are one thin rotated rectangle whose corners land 1 px off (the path points of a thin pen).

Every capture that becomes exact becomes a `regression/` fixture with a budget of 0. Fit on part of each grid and hold the rest out. The wave 1 workers found that Flash steps in `float` on absolute coordinates: try that before you fit a tie rule. Gate: every LOW comparison (about 260 tests), HIGH byte-identical, no pass lost against a Flash golden.
`w1-lowq-scenes` owns LOW text and blending in the same file; keep your edits in the stroke and curve functions.
