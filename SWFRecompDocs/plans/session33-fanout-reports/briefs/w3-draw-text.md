**`BitmapData.draw` of text, and AVM1's `draw` quality (IMPLEMENTATION, fidelity).**

Read `w1-high-text-report.md` ("Not finished" and "New unclaimed leads") and `w2-stage3d-tail-report.md` whole. AVM2's `draw()` now scans shapes as the stage does (`cpu_high_flush`, `render_webgpu_draw_scan_path`, landing `046472452`) and follows `stage.quality`. Text does not:
1. **AVM2 `draw` of text** is painted by `glyph_raster_core` (`avm2_bitmap.c`). Give it the stage's glyph rule (`hqs_glyph_run` at HIGH, the LOW glyph scan at LOW) where the graded graphics build has it; keep the plain rasteriser for builds without a renderer.
2. **AVM1 `BitmapData.draw`** uses the quality of the build (`AVM2_CPU_DRAW_AA` in `action.c`). It should follow `_quality` at the call, and draw shapes through the same scan. AVM1 draws no field text there at all: find out what Flash does before you add it.
3. A place-dependent edge at HIGH (`w1-high-loaded-fills-report.md`, lead 2): check whether the new scan has already closed it.
No capture exists yet. Build the SWF first: a field, a clip with static text and a turned field, each drawn into a transparent and into an opaque bitmap, at whole and fractional places, at LOW and HIGH, with a `getPixel32` trace; AVM1 and AVM2. Push it with an interim report within an hour and name it in the first lines: the coordinator runs it in Flash and puts the result in `wave-3-captures/draw_text/` of the history repo. `git -C /root/history pull` from time to time; go on with item 2 and 3 meanwhile.
Traces read these pixels (`getPixel`), in no-graphics as well: list every row that calls `draw` on text and keep all of them, both modes.
Headline rows: `regression/avm*_bitmapdata_draw*`, `avm2/bitmapdata_draw*`, `avm1/bitmap_data_draw*`, `from_shumway/acid/acid-bitmap*`, `from_gnash/misc-ming.all/BitmapDataDraw`.
Siblings: `w1-high-scan-cost` is rewriting `hqs_compose`; call it, do not change it.
