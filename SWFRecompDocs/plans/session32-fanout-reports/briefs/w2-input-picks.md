**Mouse picks on glyphs and shapes, `onScroller`, and the hit state of a button (IMPLEMENTATION).**

Read `w1-gnash-input-report.md` first (on master as `a52a823fe`).

1. gnash `misc-ming.all/DefineTextTest` (4 lines, golden = Flash): a button-mode clip with a text child is picked on the glyphs, not on its box, and the middle of an "O" is a hole. `mc_get_pixel_aabb_ng` in `action.c` is a box for every clip. Build an exact pick for shapes, glyphs and morphs from what `hitTest(x, y, true)` already does, use it for button-mode
   clips, and measure the cost of one mouse move in a movie with many clips. The last 5 clicks need a frame advance that `input.json` lacks: say whether the row can pass, and what the file would need.
2. The hit state of a button is the union of all its HIT records; `swf.cpp` keeps the best single one. Fix the recompiler.
3. `onScroller` from other causes: `maxscroll` or `text` changes, `hscroll`. No capture exists. Build the probe of oracle request 2 of that report with `regression/_lib/avm1asm.py` and also probes for requests 1 (the hidden clip) and 3 (`onUnload` and a bare `getDepth()`), put the SWFs under `w2-input-picks-oracle/` in the session dir, and list them as requests. Change nothing there.
4. Strokes in picks and `hitTest`: caps and joins are not in the capture of `w1-avm1-captured-rules`. Build the probe of its oracle requests 1 and 2 as well.

Gate: every row with an `input.json`, all `hitTest` rows, the button rows of `regression/`; `categories=full` because the recompiler changes.
