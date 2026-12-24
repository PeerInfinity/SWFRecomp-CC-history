# w2-lowq-strokes: thick curves, joins, square caps, mitres and cubic fills at quality LOW

Session 32, wave 2. Before leg: `origin/master` at `f774a516`. The branch was then merged with `4b277e1c`
(no change to the recompiler), and the headline tests were rerun on the merged tree with the same results.

**New files** (all under `ruffle-tests/tests/swfs/regression/`, each with `Test.as`, `test.swf`, `test.toml`,
`output.txt`, `output.expected.png`): `lowq_thick_curves_probe`, `lowq_cubics_probe`, `lowq_thin_bends_probe`,
`lowq_joins2_probe`, `lowq_square_miter_probe`. Also `w2-lowq-strokes-oracle/lowq_limits/Test.as` beside this
report (a probe source, not in the patch).

## Verdicts

| goal | verdict |
|---|---|
| 1. thick curves | **GO, exact**: 240 curves and 8 ellipses, 4,046 px wrong to 0. `avm2/graphics_simple_shapes` exact. `visual/simple_shapes/strokes/scale` is a HIGH test: unchanged, see "Not done" |
| 2. cubic fills | **GO, exact**: 123 px to 0. `avm2/graphics_draw_path` is exact, and was already exact on master |
| 3. thin bends | **GO, exact**: 16 px to 0. The threshold of 2 on master was right; the joint between pieces was not |
| 4. joins | **GO, 139 of 140 exact**: 356 px to 3 |
| 5. square caps, mitres | **GO, exact**: 1,998 px to 0 |
| 6. `acid-stroke-0` | **GO, exact**: 147 px to 0 |

Three corpus tests turn green on the pixel axis: `avm2/graphics_simple_shapes`, `avm2/graphics_gradients`
(not in the brief) and `from_shumway/acid/acid-stroke-0`. No trace moves.

## Before and after

Wrong channels at tolerance 0 against the Flash picture, same machine, local Dawn.

| test | master | patch | budget |
|---|---|---|---|
| `regression/lowq_thick_curves_probe` (new) | 12,138 | **0** | 0 |
| `regression/lowq_cubics_probe` (new) | 369 | **0** | 0 |
| `regression/lowq_thin_bends_probe` (new) | 48 | **0** | 0 |
| `regression/lowq_joins2_probe` (new) | 1,068 | 9 | 9 |
| `regression/lowq_square_miter_probe` (new) | 5,994 | **0** | 0 |
| `regression/lowq_thin_curve_probe` | 15 | **0** | 15 to 0 |
| `regression/lowq_tsnap_tie_probe` | 36 | **0** | 36 to 0 |
| `avm2/graphics_simple_shapes` | 14, fail | **0, pass** | |
| `avm2/graphics_gradients` (tolerance 1) | 56 over, fail | **0 over, pass** | |
| `from_shumway/acid/acid-stroke-0` | 441, fail | **0, pass** | |
| `avm2/graphics_draw_path` | 0 | 0 | |
| `visual/simple_shapes/strokes/scale` (HIGH, tolerance 5) | 8,130 over | 8,130 over, same bytes | |

The brief gives 20 channels for `graphics_simple_shapes`; this machine measures 14 on master. The 137 px of the thin
rectangle are part of the 147 px (441 channels) of `acid-stroke-0`.

## The rules

Flash's LOW stroker works in whole pixels and 16.16 fixed point. All in `render_webgpu.c` unless named.

1. **Offset of a thick curve** (`lqs_offset_ctl`, `lqs_seg_thick`). Each side is one quadratic between the rounded
   side offsets of the end tangents. Its control point is one leg of the centre curve, scaled by new chord / old
   chord. Both chord lengths round to a whole px, the ratio rounds to 1/65536, the product rounds half up.
   The leg is the longer one by the quick length max + min / 2, the second one on a tie (`lqs_quick_len`). This is
   the rule `stroke_outline.h` already had for HIGH; it was found again here from the ellipses, where an (8, 0) and
   a (6, 4) leg tie. It fits all 498 sides that the picture constrains; the true length, max + 0.45 min and
   max + 0.55 min each miss two.
2. **Halving** (`lqs_thick_halve`). A curve that turns by more than 90 degrees is halved, midpoints rounded down.
3. **One outline per curve** (`lqs_piece`). The left sides of the pieces and the right sides back are one contour, so
   where a tight curve folds the windings cancel and leave a hole. Thin pens do the same (`lqs_seg_thin`); this
   replaces the bevels between their pieces and removes the 5 px left in `lowq_thin_curve_probe`.
   For this, a shape with a "holed" outline now also goes through the LOW scan (`avm2_display.c`
   `avm2_render_graphics`, `tag.c` `render_drawing_path`); it used to be painted as built.
4. **Round joins** (`lqs_join`, `lqs_fan`). ceil(sweep / 45 degrees) arcs, radius round(h / cos(half an arc)). Ends at
   most 4 px apart get a bevel. These replace a fixed radius, a special case for h = 2 and a fitted count for h <= 4.
5. **Square caps** (`lqs_cap`): the side offset turned by exactly 90 degrees. **Mitres** (`lqs_join`): the tip is
   where the two moved legs meet, half up.
6. **Cubics** (`avm2_display.c` `gfx_add_cubic_part`). Halved while |p3 - 3 c2 + 3 c1 - p0| is over 12 px. Only the
   points of the pieces round to a twip, not the midpoints on the way.
7. **Thin pen points** (`lqs_points_down`). The rectangle of `acid-stroke-0` has a no-scale stroke whose width comes to
   exactly 0 under its turned matrix. Its points round to the nearest px like a 1 px pen's, not down like those
   of a stroke between 0 and 1 px.

**A HIGH bug the cubic rule exposed** (`stroke_outline.h` `stroke_hole_covered`, new). Flash's outline was painted only
if its area was smaller than the triangle soup's. In the loop of `regression/avm2_cubic_split` the soup falls short at
the bottom, so the comparison missed a visible hole, and master passed only through a joint rounded to 337 instead of
338 twips. With rule 6 alone that test failed (3,500 channels over 64, budget 2,750). The outline is now also painted
when the soup covers one of its holes of more than a square px. The test passes with 2,646 (master 2,662).

## Gate

- **LOW**: all 257 LOW tests with a picture in avm1, avm2, visual, from_shumway and regression, and the 14 in
  from_gnash, text and fonts. The only differences are those in the table above and one more:
  `visual/filters/blur_size_grows` moves away from its golden, which is Ruffle's (83,982 to 96,740 channels over 3).
  Against the FP32 LOW capture (`wave-1-captures/wave-2-prep/filters-gradients/`) it improves from **40,658 to 171**
  channels over 3, and the total colour error from 560,878 to 87,630.
- **HIGH**: `render_webgpu.c` at 4 samples compiles to identical `.text`, `.rodata` and `.data`. Of the HIGH pictures
  run (the canary, every test that names `cubicCurveTo`, and all 30 that draw lines by script) two change, both
  closer to Flash: `avm2/graphics_direct_commands` (173 to 169 over its tolerance) and `regression/avm2_cubic_split`.
  So HIGH is **not** fully byte-identical: those two come from the cubic rule.
- **Canary**: all 256 members ran in both legs; nothing else moved. **Total: 440 tests compared, 427 identical** in
  every picture and trace, 13 different, all named in this report.
- **No-graphics**: the five new fixtures, `avm2_thick_stroke_hit`, `avm2_hole_ties` and `avm1_thick_stroke` pass.
- The whole regression suite was not run (about 470 directories); what ran is the canary's members and the tests above.

To save time the gate compiled `action.c` and `avm2_display.c` at `-O0` in both legs. All LOW tests that draw lines
were rerun at `-O2` with the patch, with the same results. The hole check was added after the LOW gate; the
30 HIGH line tests and those LOW ones ran with it, the rest of the gate did not.

## Expected-flip ledger

| axis | test | expected |
|---|---|---|
| pixel | `avm2/graphics_simple_shapes` | fail to pass (marked `known_failure` upstream) |
| pixel | `avm2/graphics_gradients` | fail to pass (marked `known_failure`) |
| pixel | `from_shumway/acid/acid-stroke-0` | fail to pass (marked `known_failure`) |
| pixel | `visual/filters/blur_size_grows` | stays fail; more channels against Ruffle's golden, far fewer against Flash |
| pixel | `avm2/graphics_direct_commands`, `regression/avm2_cubic_split` | stay pass, bytes change |
| pixel | `regression/lowq_thin_curve_probe`, `lowq_tsnap_tie_probe` | stay pass, budget now 0 |
| pixel, trace | the five new fixtures | new, pass |
| trace | everything else | no change |

## How far the evidence goes

- **Fitting and hold-out.** I looked at every cell of `thick_curves` while finding rule 1, so that grid has no hold-out
  of its own. What the rules were not fitted to: seven of the eight ellipses, `lowq_thin_curve_probe`,
  `lowq_tsnap_tie_probe`, `lowq_join_probe`, `lowq_cap_probe`, and the corpus tests. All are exact.
- **Limits known only as ranges.** A thick curve with a bend of 5 is not halved and one of 7 is (coded: over 5). A half
  that turns by 98 degrees is not halved again, one of 107 is (coded: cosine below -0.2). For cubics any limit from
  11.5 to 14 px fits both captures; 12 is my choice.
- **The step rounding of cubics** is not unique: rounding each level once from the unrounded points fits too.

## Refuted

- Thick curves: rounding the true offset (3,935 px), meeting the moved tangents, offsetting the midpoint, a `float`
  ratio (30 px), rounding the ratio down (17 px) or up (30 px).
- Cubics: rounding to the nearest twip at each halving (60 px), half up (27 px), down (33 px).
- `acid-stroke-0`: a width just under 1 px that should count as 1. The width is 0.

## Not done

- **`lowq_joins2_probe`, 3 px**: one join, 24 px wide, 90 degrees between two 45 degree legs, three arcs. The third
  control point is 6.5014 and rounds to 7; Flash seems to use 6. Quantised angles and stepwise rotation do not explain
  it, and a shift that fixes it breaks another join. Completion: capture `lowq_limits`, rows 6 to 13.
- **`visual/simple_shapes/strokes/scale`** is HIGH; none of the LOW rules reach it. Completion: a HIGH stroke task.
- **`visual/filters/blur_size_grows`**, 57 px left against Flash: single px on curved red edges, on both sides of the
  picture alike. Not analysed.

## New unclaimed leads

- `avm2/graphics_simple_shapes`, `graphics_gradients` and `acid-stroke-0` can lose their
  `known_failure` mark upstream if Ruffle takes the same rules.
- `visual/filters/blur_size_grows` has a Ruffle golden that differs from Flash, and we now match Flash to 171 channels:
  a candidate for `flash_fixes` with the capture named above. `w2-filters` may be changing the same test.

## Patch scope

`SWFModernRuntime/src/rendering/render_webgpu.c` (the functions named above and the calls in `lqs_stroke`,
`lowq_scan_restage`, `lowq_scan_dynamic`), `src/avm2/avm2_display.c` (`gfx_add_cubic_part`, one condition in
`avm2_render_graphics`), `src/libswf/tag.c` (one condition in `render_drawing_path`), `include/stroke_outline.h`
(`stroke_hole_covered`, one condition in `stroke_outline_paint`), `ruffle-tests/render_canary_tests.txt`,
`regression/README.md`, the two budgets above and the five fixtures. `lowq_thin_curve_probe`, `lowq_tsnap_tie_probe`
and the README are existing files outside the brief's patch command; they are in the patch.
Ruffle's upstream commit was not recorded by the download script.

## LOCAL ORACLE REQUESTS

1. `w2-lowq-strokes-oracle/lowq_limits/Test.as` (needs mxmlc), FP32 at LOW, one picture. It narrows the three limits
   given as ranges above and has 96 three-arc joins at widths 24 and 40. It has not been compiled.
