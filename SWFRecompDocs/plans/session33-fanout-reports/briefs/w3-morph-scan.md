**Morph shapes are never scanned (IMPLEMENTATION, fidelity).**

Every other shape is drawn from its paths by Flash's own scan (`lqs_*` at LOW, `hqs_*` at HIGH, `render_webgpu.c`). Morph shapes still go through interpolated triangles, at both qualities, in every movie (`w1-high-loaded-fills-report.md`, lead 1): the recompiler writes no fill runs for them (`!is_morph` in `swf.cpp`), and `render_webgpu_draw_morph` draws the triangles.
1. Emit the paths of both ends with matching commands, interpolate the points at the ratio as Flash does, and hand the result to the scan as a path, fills and strokes. Read how Flash rounds the interpolated point (whole twips or not) from the goldens and captures; do not assume it.
2. Gradient and bitmap fills of a morph: their matrices are interpolated too. Keep to the one-ramp-entry rule (`gradient_ramp.h`).
3. A morph inside a loaded movie, in AVM1 and AVM2.
4. `regression/avm2_morph` has 3,600 channels that differ within its tolerance, and `regression/avm{1,2}_child_shapes_{high,low}` hold morphs with Flash goldens: these are your first oracles. A new fixture with ratios 0, 1/3, 1/2 and 1 needs a Flash capture: build the SWF, check it with `parse`, and put it under LOCAL ORACLE REQUESTS.
Headline rows: every row whose SWF has a DefineMorphShape or DefineMorphShape2 tag (scan the corpus), and the four `child_shapes` rows.
Siblings: `w1-high-scan-cost` is rewriting `hqs_compose` and the scan's vertex output. Hand your paths to the existing entry points (`render_webgpu_lowq_fill_path` and its stroke twin) and do not change what is behind them.
Recompiler emission changes: grade with `categories=full`, and say how much the generated C grows on a movie with many morphs. The browser build has no scan at HIGH (`HIGH_SCAN` is 0): nothing may get slower or larger there without a reason you name.
