# FP32 answers for wave 2 (coordinator, 2026-12-23)

FP32 Linux, direct, pinned, one capture each. Sources, SWFs and full traces: `avm2_misc/` (SWF built with mxmlc, target 11.1), `avm1_misc/` (mtasc, SWF 8).

## avm2_misc
- **drawTriangles bounds:** every vertex counts, used by the index list or not, drawn or culled, and even with no fill and no line (w = h = 40). A 4 px line
  widens them by 2 on each side. The shape hit test follows the paint: true for a fill, false for a line alone at an inside point and for a culled triangle.
- **`destPoint.x` or `sourceRect.x` = NaN, +/-Infinity, 0x80000000, below that, or 2^32 + 1:** copyPixels, copyChannel, paletteMap, threshold and merge all copy nothing.
  1.6 acts as 1 and -0.6 as 0 (truncation). For `copyPixels`, `sourceRect` was tried too.
- **perlinNoise:** eight pixel dumps (seeds 0, 1, 3, 5, 9, 77, -3; stitch, fractal, greyscale, channels 1/7/15, offsets).
- **RegExp `\Z`:** end of text, or before one final newline (`0 0 -1 -1`).
- **URLStream.endian:** a bad value is #2008 with `type`; null is #2007 with "Parameter String must be non-null".
- **IGraphicsData classes:** all eight are sealed (#1056 on a new property). `Graphics.cubicCurveTo` exists at this SWF version.
- **XML.setNotification:** full `value` / `detail` table in the trace. `setChildren` on a text sends textSet and nodeAdded; `removeNamespace` notifies once for each descendant
  element, then for the node; `nodeChanged` carries the old node as detail; attribute commands carry the old value.
- **Filter strength** set by script: 255 is the maximum (256 and 300 read 255); -1 and 1e10 read 0; 1.234 reads 1.23046875 (1/256 steps).
- **TextField edits:** a displayed field behaves as one off the stage. An insertion takes the format of the character before it (at 0: the default format), also in text with several
  paragraphs, except right after a line break, where it takes the default format of the field at that moment (black). `defaultTextFormat` afterwards: see `def=`.
  `replaceSelectedText` with a selection of 1..3 DOES replace the selection (the lifecycle report says it removes nothing for a field off the stage) and leaves the selection indices alone.
- **Sprite.hitArea** does not change `hitTestPoint`. Mouse picking was not tested.

## avm1_misc
- **BitmapData.merge multipliers** clamp to 0..256: 257, 512 act as 256; -1, 0x80000000 act as 0. 4294967297 acts as 0 as well. Ours was right.
- **applyFilter with a DisplacementMapFilter** whose map is undefined or disposed: returns 0 and copies the source unchanged. Ours leaves the destination alone.
- **ColorMatrixFilter on transparent pixels:** output is 0 when the result alpha is 0; with an alpha offset of 64 a transparent pixel gives 402c0034 (the matrix applied to 0,0,0,0, premultiplied rounding).
- **Drawing API, open fill with a line and no endFill:** the fill is painted, and the closing edge is stroked black at the diagonal. `endFill` changes nothing.
