**Turned (3D) objects: the cells that Flash draws differently (IMPLEMENTATION).**

Continue `w2-3d-layers-report.md` (on master). Two new probes answer its oracle requests: `wave-1-captures/wave-4-prep/turned_more` (27 cells) and `turned_vary` (42 variants of the cells we get wrong). The header of each `Test.as` lists its cells.
`turned_more/ours.{low,high}.png` is our picture. Master has nothing newer in this area.

At HIGH these cells of `turned_more` are wrong; the other 20 have 0 to about 100 px off by more than 16 levels:

| cell | px | what the picture shows |
|---|---|---|
| 3 | 1,378 | `BlurFilter` on a masked turned card: position and strength differ |
| 5, 24 | 4,608, 4,096 | a turned mask on a turned card (24: inside `draw`): Flash draws nothing, we draw the card unmasked |
| 6 | 1,632 | a `perspectiveProjection` on the turned object itself: Flash uses it, we do not |
| 9 | 5,380 | a turned card in a turned parent with its own projection: another shape |
| 16 | 1,605 | a flat circle masking a turned container that holds a turned card: Flash does not mask |
| 21, 26 | 2,215, 2,548 | `BitmapData.draw(container, matrix)`: Flash seems to ignore the matrix for a turned child |

The trace differs in `localToGlobal`, `globalToLocal` and `getBounds` under a projection (cells 6 to 9), in the size and bounds of a turned object with a `scrollRect` (18 to 20), and in bounds that are 1 px too large on one side in many cells.

1. State the rule for each group, fitted on `turned_more` and checked on `turned_vary` cells that you name BEFORE you look at how they come out. A rule that fails its held-out cells is reported, not landed.
2. Implement them, cheapest first. The bounds rounding comes first: it touches the most lines.
3. Make both probes `regression/` rows, at LOW and at HIGH, with the Flash pictures and traces as goldens. Budgets are what you measure, and the README says what is left.
4. Add the rules to `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`, in the section "s32 ... turned objects" that is there.

Gate: every row with a `z`, `rotationX/Y/Z`, `transform.matrix3D` or `perspectiveProjection`, trace and picture against clean master; `categories=full`. `w3-pixel-tail` is editing `avm2_cpu_raster.c` and the `draw` walk in `avm2_bitmap.c` (`bd_draw`, `bd_draw_shape_walk`): keep changes there small.
Hand in an interim state within two hours.
