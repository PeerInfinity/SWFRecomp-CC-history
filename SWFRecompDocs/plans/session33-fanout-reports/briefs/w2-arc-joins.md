**Round-join arcs, widths of turned strokes, 3 px caps (IMPLEMENTATION).**

What is left of thick strokes at HIGH and LOW after `w1-high-curves` (read its report first, sections 2 and 7: what was tried and did not fit).
Captures: session 33 `wave-1-captures/w1-high-curves/`: `arc_joins.{high,low}.png` with `arc_joins.swf` (one arc per cell, 180 angles, so each control point of an arc can be read alone) and `turned_widths.high.png` with its SWF. The generators are in `w1-high-curves-probes/`.
1. **Control points of a round join's arcs** (8,845 channels at HIGH over `avm2_curve_split`, `avm2_cubic_split`, `s16_w16_k1`, `avm2_thick_curve_paint`, `avm2_tight_quadratics`; 531 at LOW in `lowq_wide_joins_probe`). Read every control point out of the capture as an interval first, then fit. Flash's offset is mostly the smaller one by 0.1 to 0.3 % of the radius; multiples of 22.5 degrees are exact.
   Think of how a player of 1996 would make the arc: eight or sixteen quadratic pieces of a unit circle from a table in 16.16 or 2.14, multiplied by the half width, turned by a unit vector from an integer square root.
2. **Width of a turned stroke** (about 6,200 channels: `avm1_stroke_noscale_signed`, `avm1_stroke_turned_hinting`, `avm1_stroke_turned_curves`): 17.889 px is drawn as 17.5, ours 18.
3. Then the caps and corners of a 3 px snapped stroke whose centre is on a whole px (about 2,000 channels). If it needs a capture, ship the built SWF.
4. `shape_test`: compare `shape_test.high.png` with ours and say whether an open contour runs to the end of the redrawn region at HIGH too.
Fit on half of the angles, hold out the other half and every exact stroke row. Fixtures from both captures.
Sibling: `w1-high-scan-cost` changes how scan runs are drawn; stay in the functions that build the outline (`lqs_join`, `lqs_bent`, caps).
