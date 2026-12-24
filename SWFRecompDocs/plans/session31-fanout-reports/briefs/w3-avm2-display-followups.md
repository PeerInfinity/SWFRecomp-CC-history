**AVM2 display rules that Flash Player 32 just settled (IMPLEMENTATION).**

Read the `w2-avm2-display` table in `w2-local-oracles/VERDICTS.md`, its captures in `w2-local-oracles/w2-avm2-display/`, and `w2-avm2-display-report.md` (landed as `095d1db62`). The probe sources are in `w2-avm2-display-oracle/`.

1. **Pen coordinates round to the nearest twip.** `gfx_quantize_twips` / `gfx_add_cmd` in `avm2_display.c` truncate, after Ruffle. The capture proves `moveTo` and `drawRect` bounds only. `drawCircle`, `drawEllipse`, `drawRoundRect`, `curveTo` controls,
   `cubicCurveTo` and `drawPath` go through the same function and are NOT captured: measure them against the corpus goldens the provenance table marks EXACT (`w3-local-oracles/pixel-provenance/README.md`), and write a LOCAL ORACLE REQUEST for
   whatever stays unproven. Exact half twips and the paint (as opposed to the bounds) are also uncaptured. This moves pixels at both qualities, so it is the item with a price: list every image that moves, and which way.
2. **The hole in a thick closed outline is painted as background.** Hit testing already has it (`gfx_build_pick_outline`). Make the paint agree with `thick_stroke_paint.lnx.png`, for AVM2 first; say whether AVM1 strokes and AVM1 `hitTest` share the
   defect, and request a capture rather than assume it.
3. **`pixelBounds`**: origin truncated toward zero, size rounded up from the unrounded size.
4. **`rotationZ`**: drops a skew; NaN reads 0; 400 reads 400, and so does `rotation`. `rotationX`, `rotationY` and `scaleZ` still ignore writes: probe source for them, no guess.
5. **`pixelDissolve`**: read what the probe passes before you change anything; the capture returns 1 everywhere and changes none of the dumped pixels.

Make `display_probe` a `regression/` fixture with its Flash golden, and the thick-stroke probe an image fixture.

Gate: every AVM2 row that draws, trace and image, 0 pass-to-fail against a Flash golden; list each row that moves away from Flash. The siblings `w3-low-residues` and `w3-high-residues` edit the paint arms of `avm2_display.c` and `render_webgpu.c`:
keep item 1 to the recording functions, keep edits small, and merge master before the last measurement. The browser uses the same files: say whether anything needs mirroring.

Code baseline: SWFRecomp-CC master `28748fbfa` or later. Graded by an `images=true`, `categories=full` run.
