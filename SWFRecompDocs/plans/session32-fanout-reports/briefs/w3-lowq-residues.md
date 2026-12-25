**The last differences at quality LOW (IMPLEMENTATION).**

Read `w2-lowq-strokes-report.md`, `w1-lowq-scenes-report.md`, and in `wave-1-captures/README.md` the paragraph on `lowq_limits`.

1. **`w2-lowq-strokes/lowq_limits`** (the SWF is there, or its source; capture `lowq_limits.low.lnx.png`): ours differs in 230 px. Rows 4 and 5 (halves that turn by 95 to 110 degrees), columns 0 to 3, 10 and 11: the limit for the second halving of a curve is not a plain angle. Three-arc joins: 14 of 96 cells, 1 to 10 px each. Rows 0 to 3: 6 px in column 5.
   Fit on half of the cells and test on the other half. Make it a `regression/` row.
2. **`regression/lowq_static_text`:** the "advanced" text (`CSMTextSettings`) stays anti-aliased at LOW in Flash; 2,815 px. Use the HIGH glyph path for that text only.
3. **`text/auto_size/return`** against its Flash capture (`session28-fanout-reports/lowq-corner-rule/flash_rest/text__auto_size__return__output.low.png`): one line, y 258 to 275, is placed differently; 849 px. A layout rule. `height` and `width` are within 1 and 6 px of theirs.
4. **`scrollRect` crop in AVM1** (`tag.c`) still draws triangles at LOW; AVM2 has the filled shape since `82cd3e5ae`. Do the same, with a probe and a capture request.
5. **A turned (3D) `Bitmap` at LOW** is read bilinearly by us; every other turned object is read by the nearest texel. Write the capture request (item 3 of `w2-3d-layers-report.md`) with a built SWF. Do not change it without the capture.
6. The remaining strokes: `regression/lowq_joins2_probe` (9 channels), `lowq_sample_point_probe` (450).

A stroke thinner than 1 px rounds its points to nearest like any other since `2ef4a2be8`. Do not bring `lqs_points_down` back. Gate: every row whose `test.toml` asks for `quality = "low"`, by md5 against clean master; 40 HIGH rows by md5 must not move.
