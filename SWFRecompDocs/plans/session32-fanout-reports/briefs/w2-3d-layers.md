**Turned (3D) objects under filters, masks, blends and scales (IMPLEMENTATION).**

Continue `w1-3d-objects-report.md` (on master as `b1cb496b7`). Its probe of 18 cells has been captured: `wave-1-captures/wave-2-prep/turned_layers.{high,low}.lnx.png` and `turned_layers.lnx.txt`; the probe, `ours.high.png` and `ours.txt` are in `w1-3d-objects-oracle/turned_layers/`, whose README says what each cell decides.

1. **Trace:** three of the lines differ (16 and 17: `perspectiveProjection` set by the script, which we ignore; 20: the size of an object that is off the stage). Fix them.
2. **Picture:** at HIGH 20,152 px differ by more than 16 levels. Go cell by cell: filters (on the flat bitmap or on the projection), masks, alpha as a group, a filtered or masked child in a turned parent, a turned child in a turned parent, texels per pixel under a scale of 4, `draw()`, `opaqueBackground`, an object partly behind the eye.
   State the rule each cell shows, then implement the ones that are S or M.
3. Then LOW: which cells differ for a reason that HIGH does not have.
4. Make the probe a `regression/` fixture (HIGH and LOW) with FP32's pictures as goldens and honest budgets.

Gate: every row with a `z`, `rotationX/Y`, `transform.matrix3D` or `perspectiveProjection`; `categories=full`.
