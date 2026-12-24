**HIGH-quality rows whose expected image is Flash pixel for pixel, and one rule a capture disproved (IMPLEMENTATION).**

Read `w3-local-oracles/pixel-provenance/README.md`, `w2-high-sample-bias-report.md` (landed as `662097b28`) and the `w2-high-sample-bias` table in `w2-local-oracles/VERDICTS.md` first.

1. **Bitmap paint must follow the quarter-pixel translation snap at every scale.** `662097b28` keeps the paint unsnapped at scale 1; FP32 snaps it (`w2-local-oracles/w2-high-sample-bias/bitmap_paint_snap.{as,swf,lnx.png}`). Remove the exception.
   `from_shumway/acid/acid-bitmap-fill` then goes to 6,051 outliers over tolerance 64 against a budget of 6,000: find what else is off in that test and fix it, so that both hold. If you cannot, keep the exception and say what you tried.
   Turn the probe into a `regression/` fixture whichever way it ends.
2. **Tight curves under a non-uniform matrix** (`from_shumway/acid/acid-scale`, 45 channels over tolerance 130, budget 0). The missing capture now exists: `tight_quadratics.{as,swf,lnx.png}` with the cell list in `tight_quadratics.cells.txt`
   (12 whole cells plus a thin-line column; the last cell of the scale (4, 1) row runs off the stage). Fit the outer shoulder of the tight ends, then decide GO or NO-GO on emitting the curve's control points beside `stroke_centre_data`.
3. **`avm2/graphics_draw_triangles`** (golden exact, 623 px, none of them position ties): edge pixels are [0,128,128] in ours and [0,159,159] in Flash, so the coverage of a triangle edge is wrong, not its place.
4. **`visual/cache_as_bitmap/avm1_color`** (golden exact): 230 channels, each off by exactly 1 level. Find the rounding step.
5. **`from_gnash/misc-ming.all/Video-EmbedSquareTest`**: Flash is within 84 channels of the golden and we miss 1,818. `visual/cache_as_bitmap/avm2_button` (golden exact, 520), `from_shumway/acid/acid-image` (461 against a budget of 9),
   `acid-mask` (golden exact), `from_shumway/bitmapbuttons` (39). Re-measure each and take the ones with a rule you can state.
   Flash-exact 16-sample coverage for the whole renderer is a standing NO-GO; do not reopen it here.

Gate: every HIGH comparison in the corpus (about 356), 0 pass-to-fail against a Flash golden, and a list of every row that moves away from Flash. LOW must stay byte-identical: the sibling slot `w3-low-residues` owns it. `w2-avm2-display` is
still editing `avm2_display.c` (drawTriangles bounds, hit testing), so keep your edits there small and local. The browser uses the same `render_webgpu.c`: say in the report whether anything needs mirroring.

Code baseline: SWFRecomp-CC master `e0f9142bf` or later. Your pixels are graded by an `images=true`, `categories=full` run. The CI renders of every failing row are on the branch `ruffle-image-results` of SWFRecomp-CC.
