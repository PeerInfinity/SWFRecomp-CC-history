**HIGH quality: Flash's LOW rasteriser on a grid 4 times finer, averaged over 4 x 4 (IMPLEMENTATION).**

Continue Lead 1 of `w3-pixel-tail-report.md` (branch `fanout/w3-pixel-tail`; the coordinator is landing it). If `git log origin/master` does not have it yet, merge `origin/fanout/w3-pixel-tail` into your branch first,
use that merge as your *before* leg, and merge `origin/master` again before you deliver, so that your patch holds only your own work.

What is known: rendering a HIGH row through our LOW code (`lqs_*` in `render_webgpu.c`) in a 4x viewport and averaging, `floor(sum / 16)`, makes `visual/drawing_api/lines_in_open_fill` exact (385 channels to 0) and `acid-scale` pass (45 to 0),
and leaves 181 of 978 channels in `avm2/graphics_draw_triangles`. Rows with bitmaps, text or cached surfaces got worse in that crude test, because it sampled those at 4x too.
`NO_GO_REGISTER.md` has "Flash-exact HIGH coverage AA" as measured NO-GO: session 29 built another model (exact x coverage on 4 sub-scanlines) and lost 7 Flash goldens and 4 regression rows with it. Read that entry and its reports first. Your work decides whether it is retired.

1. **Settle the model offline first,** on Flash captures only (`session27-fanout-reports/golden-provenance/`, `session28-fanout-reports/lowq-recapture/`, `wave-1-captures/`). For fills, thick and thin strokes, gradients and text outlines separately: the sub-pixel grid and its ties, the averaging and rounding,
   and what happens where two fills of one shape share an edge (average the colours of the 16 sub-pixels, or blend coverages one after another?). Name the held-out rows BEFORE you look at them. A rule that fails them is reported, not landed.
2. **Implement it for vector fills and strokes** as the lead proposes: `lqs_*` on the 4x grid, runs of equal coverage, `renderer_draw_cov_runs`. Bitmaps and cached surfaces keep their own sampling. Text is a separate step; take it only if step 1 settles it.
3. **Speed decides how it ships.** Most games run at HIGH, and speed is what this project is for. Measure CPU time per frame before and after on a scene of many moving shapes and on one of large static shapes. Cache what does not change between frames.
   If a moving scene gets slower by more than about 5%, put the new path behind one switch, state the numbers for both settings, and leave the default for real-time builds as it is now. The coordinator decides.
4. **Price it by name:** every HIGH picture that moves, its distance to a Flash capture before and after, and whether its golden is Flash's or Ruffle's. Never trade a row that equals Flash. A row that passes on a Ruffle golden and moves toward Flash is a golden candidate: list it, do not edit `fixes.json`.

A tolerance is never raised. Gate: every picture graded above LOW by md5 against your *before* leg, with every moved picture in the table; every LOW picture unchanged; the trace status of all of them; the regression suite; the standing canary list.
Siblings: `w3-lowq-residues` edits the LOW scan (`lqs_*`): use those functions, and keep changes inside them small. `w4-filter-rows` has the filter passes, `w4-turned-objects` the turned layers.
Hand in an interim state within two hours: the model with its numbers, even if nothing is built.
