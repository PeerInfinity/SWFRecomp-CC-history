**AVM1 clips made by scripts: opaqueBackground, blendMode, cacheAsBitmap, and hit tests of scrolled clips (IMPLEMENTATION, pixels and trace).**

1. **`opaqueBackground` of attached and drawn clips** is not drawn. It is all that is missing in the picture of `regression/avm1_script_cached_low` (`w4-cached-low-report.md`, verdict 5; the fixture is on `origin/fanout/w4-cached-low` until that slot lands).
2. **`blendMode`, `cacheAsBitmap` and `opaqueBackground` of an attached clip may read back `undefined`** for the same reason `scrollRect` did (`w1-clip-masks-report.md`, lead 3: the prototype's placeholder wins). Test all three on placed, attached, duplicated and drawn clips.
3. **`cacheAsBitmap` of a clip the timeline cached reads false** in AVM1 (`w4-cached-low-report.md`, lead 3), and a drawn clip that a script caches is not moved to whole px at HIGH (lead 2). Neither has a capture.
4. **Hit tests of scrolled clips:** does `hitTest`, `_droptarget` and a button inside a clip with a `scrollRect` use the scrolled and cropped place? Ask Flash first.
5. `getBounds` of an empty clip that holds a clip attached in the same frame gives 6710886.4 four times and `hitTest` is false (`w1-clip-masks-report.md`, lead 2). Ask Flash.
Build one probe SWF per item in your first hour and push them with an interim report under "LOCAL ORACLE REQUESTS"; the answers come to `wave-5-captures/w5-clip-properties/`. Do the rest of the work meanwhile.
Siblings: `w4-cached-low` (its second delivery: cached clips' layers; merge master once it has landed), `w5-memory-faults` (`action.c`, object methods).
