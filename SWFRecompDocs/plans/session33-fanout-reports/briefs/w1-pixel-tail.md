**The other failing pictures, row by row (DIAGNOSIS with prototypes; land what is proved).**

Rows, from `s33-baseline-pixel-failing.txt`: `visual/drawing_api/fills_and_lines` (34,606), `visual/filters/drop_shadow_scales_with_screen` (1,200), `visual/filters/blur_scales_with_screen` (73,025, max 42), `visual/cache_as_bitmap/avm2_button` (274), `from_shumway/acid/acid-blend-2` `output.10` (one channel, 131 against 130),
`avm2/loader_events` (188), `from_shumway/acid/acid-color-0` (24,524), `visual/filters/drop_shadow_angles` (717), `blur_size_grows` (45), `drop_shadow` (2,805), `glow`, `bevel` (what is left without the labels), and the three fixtures without a golden picture (`regression/avm2_graphics_runtime`, `avm2_morph`, `avm2_timeline_solid`).

1. For each: golden from Flash or not (evidence), the first cause, its owner in the code, and what would finish it. Several goldens here are Ruffle's; Flash captures of many exist (`session27-fanout-reports/golden-provenance/`, `session28-fanout-reports/lowq-recapture/`, `session32-fanout-reports/wave-1-captures/`). A row where our picture equals Flash and the golden does not is a **`flash_fixes` candidate**: give the numbers for Linux and Windows.
2. **Rows with a viewport scale** (`*_scales_with_screen`): what does Flash do with filters when the stage is scaled by the window? The captures ignored the scale. Write the request so that the coordinator can capture the scaled window (`direct_shot.py` with a larger window), and check our rule against the Ruffle source and `glow_pass_scaling`.
3. `avm2_button`: the text of a cached button, or its edges? `acid-blend-2`: where is the turned blend layer placed (edges 0.1 to 0.5 px from Flash's, `w4-high-raster-report.md`)? A placement rule there would help more than this one channel.
4. The filter rows: the disc and the thin curved strokes at LOW are wrong at the source (`w4-filter-rows-report.md` §2). Name the pixels and the rule; `w1-high-curves` has the curve code, so give it to the coordinator as a finding instead of changing `lqs_*`.
5. `AVM2 has the same twip rounding before the LOW snap` (`w4-filter-rows-report.md` lead 1): build the probe and ask for the capture.

Land what a Flash picture proves. No tolerance is raised.
