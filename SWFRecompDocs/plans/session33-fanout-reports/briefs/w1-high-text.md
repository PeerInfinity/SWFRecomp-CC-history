**HIGH: embedded text on Flash's grid (DIAGNOSIS first, then IMPLEMENTATION of what is proved).**

Flash's HIGH draws fills and strokes on a 4 x 4 grid (`hqs_*`, s32). Text was tried on the same grid and moved rows AWAY from Flash; the cause is unknown, so text still has the older coverage (`tf_cpu_cov_fill` and the comment above it in `tag.c`; the glyph pipelines of `render_webgpu.c`). Reports: `w4-high-raster-report.md` ("text: no"), `w3-pixel-tail-report.md` Lead 1:
offline, the line of text in `Video-EmbedSquareTest` was exact on the 4 x 4 grid for every straight-sided letter, and 39 px at the flat tops of round letters were one or two steps off ("the edges have 16.16 slopes cut toward zero, ties go up").

Capture made for you: `session33-fanout-reports/pre-launch-oracles/high_text/` (Flash Player 32, Linux, HIGH and LOW): Liberation Sans and Serif, sizes 8 to 48, pens at fractions of a pixel, turned, scaled, half transparent, "advanced"; the layout is in the header of `Test.as`. Other Flash pictures with embedded text at HIGH: `pre-launch-oracles/avm2_turned_text`, `flash_text_TextField2`, `define_font_glyph_table_order`, `_overlap`, `acid-clip` (all s32 or in the corpus).
1. **Offline model first.** Read the outlines out of the SWF (DefineFont3, 20 x 1024 units), and predict every glyph of block B and D pixel by pixel. Which grid (4 x 4? finer in x?), where is the pen (which rounding, per glyph or per line, before or after the scale), how are curves split at glyph scale, is there a contrast or gamma step between coverage and colour, are ties up or to even, are glyphs cached at whole or quarter pixels?
   Fit on sizes 14 and 24. Hold out sizes 10, 18, 36, 48, the Serif half, and the corpus rows above, named before you look at them.
2. Say why the attempt of s32 moved rows away: a wrong pen, a wrong curve rule, or a different blend.
3. **Implement it** if the held-out set follows: graded builds, same switch as the scan. Static text, AVM1 fields, AVM2 fields, `BitmapData.draw`, turned and cached text. "Advanced" text has its own path (s32); do not change it unless the capture contradicts it.
4. LOW must not move by a byte. Price every HIGH picture with text by name.

Siblings: `w1-text-rows` (layout and LOW text), `w1-high-scan-cost` (`hqs_compose`), `w1-high-masks` (masks).
