**Display transform storage in 16.16 fixed point, AVM2 and AVM1 (M; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-avm2-transform.patch`.

Failing rows (goldens all FP32-exact, `wave1-new-failing.txt`): `avm2/displayobject_scale_fixed_point`, `displayobject_rotation_fixed_point`,
`displayobject_rotation_nan_mirrored`, `displayobject_globaltolocal`, `avm1/rotation_table`, and `avm2/graphics_draw_graphics_data` (`drawGraphicsData`
bounds read 0×0). `avm2/displayobject_rotation_z` passes: keep.
The rule, from Ruffle's own commits (read them first: `80ce46b00` scale setters, `12387d1c6` rotation setter, `d210a4aa8` matrix inverse):
- Setting scaleX/scaleY rewrites a, b, c, d from scale, rotation and skew in 16.16: values TRUNCATED, out-of-range → most negative, products rounded.
  The getter returns the value that was set. Setting the value it already has leaves the matrix alone. The rotation setter uses a table (−33.4 → `a 54665 b -35969`).
- Inverse has no determinant cutoff: a pure scale inverts per axis and is refused only for a zero or subnormal scale; any other matrix only when its float32
  determinant is exactly 0. Refused → the point comes back unchanged and hitTestPoint is false.
Ours stores floats. s29 landed "rotation matrix 16.16" on the AVM1 side (`polish-sweep-arc.md` §30): find it and see whether one helper can serve both VMs.
Ruffle says `set_property_values`, gnash `matrix_test` and `matrix_accuracy_test1` moved closer with its change: measure those too (`matrix_test` drifted upstream).
Pin trap: `globaltolocal`'s FP32 output equals the golden only UNPINNED; the golden is right.
Transform storage feeds rendering. Gate: render canary md5-identical outside your ledger, every pixel move priced against its golden (Flash-ward or not), and every
avm1/avm2/gnash/shumway row whose golden traces a matrix, scale, rotation, width or height (scan the goldens, name the set). Actual output diff, not only status.
Siblings: w1-avm2-classes owns enum strings and value classes; w1-avm2-lifecycle owns goto/loader/frame events in `avm2_display.c`.
