# Flash Player 32 answers to w3-avm2-3d-strokes (Linux, HIGH, 2026-12-23)

| request | file | result |
|---|---|---|
| 1 `turned_paint` | `turned_paint.lnx.png` | The perspective model is right: all ten shapes have Flash's outline and order of turns. Two differences. (a) Flash's picture lies about half a px right and down of `ours.png`: a (0.5, 0.5) shift is the best fit for 6 of the 8 shapes measured, (0.25, 0.5) for the turned child, none for `rotationX` 85. (b) Flash samples a turned `Bitmap` bilinearly, `smoothing` off or not, with a soft edge about half a texel wide; ours is nearest. |
| 2 `turned_query` | `turned_query.lnx.txt` | 86 lines: `getBounds`, `getRect`, `pixelBounds`, `localToGlobal`, `globalToLocal`, `hitTestPoint`, parent size; `pixelDissolve` on areas over 16 px. Compare with ours after landing |
| 3 `curve_split` | `curve_split.lnx.png` | picture only, not analysed here |
| 4 `hole_ties` | `hole_ties.lnx.txt` | 84 lines (square, circle, four), not analysed here |

Probes compiled with the Flex SDK's `mxmlc -target-player=11.1` (SWF 14), not `asc.jar`.
