**HIGH sample position, and the stroke and drawing-API pixel residues (IMPLEMENTATION, pixels; graded by a full images run).**

Read `w1-lowq-pixels-report.md` ("Priced residues", "New unclaimed leads"), `w1-local-oracles/w1-lowq-pixels/VERDICTS.md`, and playbook §28 and §29 (the Flash HIGH and LOW models).
1. **`HIGH_SAMPLE_BIAS_TWIPS`** exists and is off. At 1.25 it moves every HIGH vertex 1/16 px right and down, and the report's table shows large drops on seven rows and small costs on three
   (`acid-child` frame 5: 550 to 736 against a tolerance of 600). Work out what it stands for in the model (sub-scanlines at y + j/4, exact x coverage, vertices on the 1/4-px grid), make it device px so a scaled
   viewport is right, and find out why `acid-child` and `acid-mask` get worse: a bias that should apply to only some draw kinds (fills, strokes, bitmaps, masks, glyphs) would explain it.
   Decide by outliers against FP32 goldens, not Ruffle goldens; `golden-provenance.md` (session 27) and the flash_fixes entries say which goldens are Flash.
   Deliver it ON if the measured set gains, with an exact pixel ledger: run EVERY image row that currently fails, plus a sample of at least 60 passing ones near their tolerance, on lavapipe, before and after.
   Any pass that would be lost is a named, priced loss or a reason to narrow the rule.
2. **`acid-scale`.** Under a non-uniform matrix Flash strokes each quadratic as the band between its two offset control-polygon quadratics in device space, with no fill at the inner side of tight curves (numbers in the
   report). Implement it only for non-uniform matrices; every other stroke must stay md5-identical.
3. **LOW curves.** `SWFRECOMP_CURVE_TOL_TWIPS=10` for timeline shapes at LOW improved three blend rows by about 20 px each. Land it only if no LOW row gets worse.
4. **AVM1 drawing API open fill.** FP32 (`w2-prep/VERDICTS.md`, `avm1_misc`) paints an open fill without endFill and strokes its closing edge. Check ours and fix it with a regression fixture.
Out of scope: Flash-exact HIGH AA, convex stroke excess (NO_GO_REGISTER §1b). `MSAA_SAMPLES`, never a literal 4. Keep `render_webgpu.c` and the browser renderer in step.
