**Thick round curves, wide joins and the last edge pixels, LOW and HIGH (IMPLEMENTATION).**

Straight strokes are exact at HIGH; curved thick ones are under one sub-pixel off. The offset is in the shared curve code (`lqs_bent`, `lqs_join`, caps, outlines of thick pens in `render_webgpu.c`), so it can be studied at LOW, where a pixel is whole.
Reports: `session32-fanout-reports/w4-high-raster-report.md` Lead 3, `w3-lowq-residues-report.md`, `w2-lowq-strokes-report.md`, `w1-lowq-caps-report.md`, `w1-lowq-curves-report.md`.

Captures (all Flash Player 32), not used by any slot yet:
- `session32-fanout-reports/wave-1-captures/after-wave-3/low_wide_joins.{lnx,win}.png`: 24 round joins 80 to 200 px wide and 232 small curves with bends of 8.5 to 15.5 px (`make_probes.py` beside it builds the SWF, its docstring has the layout);
- `.../after-wave-3/shape_test_v6.{lnx,win}.png`: `from_gnash/misc-ming.all/shape_test` with version byte 6;
- `.../w2-lowq-strokes/lowq_limits.low.lnx.png`: 230 px off when it was taken.

Headline rows: `visual/simple_shapes/strokes/scale` (HIGH, 2,262 channels, golden = Flash), `from_shumway/acid/acid-shapes` (29,688 channels over 2 levels), `regression/avm2_stroke_curve_scale_s16_*`, `avm2_tight_quadratics`, `avm2_cubic_split`, `avm1_stroke_join_cap_snap`, `avm1_drawapi_stroke_snap`, `avm1_thick_stroke`.
1. Rank what is left by cause, over all rows with a Flash golden: outline offset of a curve, number of steps, joins, caps, snap of the drawing API, order of overlapping strokes.
2. Fit each rule on one capture and hold another out. Report a rule that fails its held-out set; do not land it.
3. `from_gnash/misc-ming.all/shape_test` (9,166 channels): the known rest is a self-touching path whose fill spills to the right (`w3-pixel-tail-report.md` lead 2). With the version 6 picture beside the version 5 golden, say what the version changes, and whether the spill follows from the scan (coincident edges, winding at ties).

Price every LOW and HIGH picture that moves. No row whose golden is Flash may get worse without its name in the report.
Siblings: `w1-high-scan-cost` owns `hqs_compose` and vertices; you own the curve and join code of `lqs_*`.
