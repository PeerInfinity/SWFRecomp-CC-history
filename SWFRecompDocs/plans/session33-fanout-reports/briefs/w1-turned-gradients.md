**One rule for ties of linear gradients, straight and turned, AVM1 and AVM2 (IMPLEMENTATION).**

A linear ramp steps along the scanline in fixed point. For boxes that are not turned the rule is settled (`regression/avm2_gradient_ties`, 1,612 of 1,612): 19 bits below one entry, span start to the nearest, step cut. `grad_linear_t` (AVM2) has it. AVM1's `bd1_gradient_flush` (`action.c`) uses 18 bits, start up, step down, and only that passes gnash `GradientFillTest`, whose boxes are turned.
Read `w2-gradients-report.md`, `w4-high-raster-report.md`, and playbook §31.

Captures made for you: `session33-fanout-reports/pre-launch-oracles/turned_ties/` (AVM2) and `turned_ties_avm1/`: 42 cells of 48 x 24 px, blue = the ramp entry of every pixel, as text, read out of `BitmapData.draw`, plus a picture with the shape drawn on the stage. Linux and Windows. The cells are listed in the header of each `Test.as`.
1. First: do AVM1 and AVM2 give the same numbers for the same matrix? (The matrix may differ: `matrixType: "box"` against `createGradientBox`; compare the cells that use a `Matrix` first.) Does the stage agree with `draw`? Does Windows?
2. Find the rule: the inverse matrix's own precision (16.16? float?), the start of the span (its first pixel, or x = 0 of the bitmap), the bits of the step, the rounding of each, the row term. Fit on half of the cells, hold out the other half and `GradientFillTest`.
3. One function for both VMs and for the stage's shader where it can be expressed there; delete the losing rule. `GradientFillTest__fp9`, `avm2_gradient_ties` and every exact gradient row of s32 must stay exact.
4. The two cells of the table that are radial or repeated do not exist here; if your rule should cover reflect and repeat, say what capture would prove it.

Turn both captures into `regression/` fixtures with Flash's text as the golden. Price every picture that moves.
Sibling: `w1-translucent` works on translucent ramps in the same functions: keep your change in the index computation, away from the blend.
