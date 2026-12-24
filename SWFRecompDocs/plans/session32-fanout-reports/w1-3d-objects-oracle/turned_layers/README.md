# turned_layers: turned (3D) objects under filters, masks, caches, blends and in draw()

`python3 make_swf.py test.swf` builds the SWF, without a compiler (700 x 560, one frame; the cells are listed in its docstring).
It has not been run in Flash yet. Wanted: the picture at HIGH and at LOW (`run_image.py`, and
`--screen` once for the multiply cell) and the trace (`run_trace.py`).

`ours.high.png` and `ours.txt` are OUR output, for comparison only. They are not a golden.

What each answer decides:

- cells 1, 2: is the filter applied to the flat bitmap (blur turned with it) or to the projection (ours);
- cells 3, 11: is the mask applied to the finished quad (ours), in stage space;
- cell 5: is alpha .5 applied to the bitmap as a group, or to each shape;
- cells 6, 7: a filtered or masked child inside a turned parent (6 is drawn as geometry in ours);
- cell 8: has a turned child in a turned parent a bitmap of its own, and does the depth order hold;
- cells 12, 13: how many texels per pixel under a scale of 4 (ours: one per own unit, so blurred);
- cells 14, 15: `draw()` (ours: 14 flat, 15 under its 2D matrix, no perspective);
- cells 16, 17: `perspectiveProjection` set by the script (ours: ignored);
- cell 18: `opaqueBackground` inside the bitmap (ours) or under the quad;
- trace 20, 21: does an object off the stage read its flat size (ours: a TextField does, a Shape does not);
- cell 19: an object partly behind the eye.
