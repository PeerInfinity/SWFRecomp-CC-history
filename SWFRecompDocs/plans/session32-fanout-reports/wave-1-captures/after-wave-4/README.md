# FP32 captures after wave 4 (2026-12-24)

| file | what |
|---|---|
| `avm2_parent_child_render.high.lnx.png` | `direct_shot.py`, HIGH: the golden of the regression row (`run_image.py` loses the child movie) |
| `avm2_graphics_runtime.{lnx,win}.txt` | `grad_mid=807f00` on both |
| `avm2_timeline_{stroke_gradient,gradients}.{lnx,win}.txt` | the first is equal on both; the second differs in `rad_c` (`ff8600` / `ff8700`); the goldens are the Linux values |
| `avm2_gradient_ties.{lnx,win}.txt` | 1,612 ties of a linear ramp, equal on both; source in `ruffle-tests/tests/swfs/regression/avm2_gradient_ties/` |
