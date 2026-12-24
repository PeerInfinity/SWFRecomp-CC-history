**Turned (3D) display objects: the last six query lines, two unread pictures, text (IMPLEMENTATION).**

s31 landed the model: a turned object is painted flat into a bitmap with a 2 px margin and stretched over the projected quad with a bilinear filter; queries have their own rounding (`session31-fanout-reports/w3-avm2-3d-strokes-report.md`, `w3-3d-queries-report.md`, `w3-3d-queries-oracle/VERDICTS.md`). Left:

1. `turned_container` (`w3-3d-queries-oracle/turned_container`, answer `.lnx.txt`): 6 of 17 lines. `hitTestObject` of a child sees its FLAT box; the size in the parent at scales 1.3 and 2.7 is 60.95 and 115.95 (ours 61 and 116); `localToGlobal` behind the eye gives (565, 532) and (189.2, 179.2), ours (0, 0). Then make it a `regression/` fixture.
2. `curve_split.lnx.png` (`w3-avm2-3d-strokes-oracle/`) and `cubic_split.lnx.png` (`w3-3d-queries-oracle/`): captured and never analysed. They decide where a thick curve or cubic is split (we take 90 degrees). Compare, fix, make fixtures.
3. Text on turned fields: `pre-launch-oracles/avm2_turned_text/` (source, SWF, picture at HIGH, bounds in `.lnx.txt`). Today we draw the glyphs through the nearest 2D matrix. Flash rasterises the field flat first, like any turned object.
4. The bitmap step itself: paint a turned object into an offscreen layer at one texel per pixel and draw it with the existing `render_webgpu_draw_bitmap_quad_turned` mapping. It gives the softness inside shapes (6,125 channels over 16 on `avm2_turned_paint`), and item 3 for free. Reuse the layer code of filters or `cacheAsBitmap`; no new surface per frame for a static object
   if you can help it. Untouched for every movie with no turned object: the canary must be byte-identical.
5. If time allows: a turned object under a filter, a mask, `cacheAsBitmap` and in `BitmapData.draw`; a `perspectiveProjection` set by the script. Send a probe SWF for whatever no capture answers.

Files: `avm2_display.c`, `render_webgpu.c` (only the turned-quad and layer functions: three siblings edit the LOW scan and the bitmap sampler there). Gate: `avm2/displayobject_z`, `geom_transform`, `matrix3d*`, `perspective*`, every `regression/avm2_*turned*` and `*3d*` fixture, the HIGH canary, `categories=full`.
