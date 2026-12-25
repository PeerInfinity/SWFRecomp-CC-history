**Reflect, repeat and wide linear gradients: the last entry (IMPLEMENTATION).**

`w1-turned-gradients` found one walk for all linear gradients (`gradient_ramp.h`, the same arithmetic in WGSL). Its report asked for two captures; they are taken and the rule is not exact on them.
In `wave-1-captures/w1-turned-gradients/` (session 33 dir): `spread_ties.lnx.txt` and `wide_ties.lnx.txt` are Flash, `*.ours-diff.txt` what differed at `53fc8a94a`, sources in `w1-turned-gradients/*.as`.
- `spread_ties`: 42 cells of 48 x 24 px with reflect and with repeat. Wrong cells per spread: 12, 15, 25, 28, 29 (19 to 61 of 1,152 px each).
- `wide_ties`: spans of 700 px, pad, reflect and repeat, three left edges. Cases 1, 2, 3, 4, 5 and 7: mostly 2 to 20 of 2,800 px, but 164 to 168 in case 2 with reflect or repeat. Always one ramp entry.
Pad is exact in all 42 turned cells, so suspect rule 5 of the report (translation scaled by 255/256 and cut to 1/256 px): the order of its roundings, the sign of the cut for a negative translation, whether it is the translation or the inverse's that is cut, and in `wide_ties` where a span restarts (256 px counted from where?).

1. Refit offline. Fit on half of the cells of both captures, hold out the other half and every gradient golden that is exact today. A rule that gains here and loses one exact row is wrong.
2. Implement it in the one shared function and its WGSL twin.
3. Look at the 85 px of `regression/lowq_gradient_orient_probe` and the one pixel of `visual/simple_shapes/gradients/gradients` with the new rule.
4. Radial: `avm2_cpu_raster.c` does not scale the translation of reflect and repeat, the renderer and AVM1's `draw` do. Say which capture would decide it (write the AS3 source, built SWF included).
Turn both captures into `regression/` fixtures (names `avm2_gradient_spread_ties`, `avm2_gradient_wide_ties`).
Sibling: none in these functions.
