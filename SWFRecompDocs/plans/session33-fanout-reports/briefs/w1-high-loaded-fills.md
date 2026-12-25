**HIGH: the shapes of a loaded movie are drawn with 4 samples, not with Flash's 16 (IMPLEMENTATION).**

`HIGH_SCAN` (s32, `w4-high-raster-report.md`) scans fills and strokes on a 4 x 4 grid. It needs each shape's paths. The generated path table exists for the main movie; the timeline shapes of a movie loaded into it do not reach the scan, so they keep 4-sample edges.
Row: `regression/avm2_parent_child_render` (about 900 channels). Flash's picture of it: `session32-fanout-reports/wave-1-captures/after-wave-4/avm2_parent_child_render.high.lnx.png`; check against `fixes.json` / the row's `test.toml` which picture is the golden now.

1. Say exactly why they are missed: the table (`SWFRecomp/src/swf.cpp` near line 1621, `scan` range tables of the generated `draws.c`), its offset per movie (the per-movie render tables: character ids, transforms, vertex and path offsets of a child), or a guard in `hqs_restage`. The same question for the other sources of shapes: AVM1 `loadMovie` children, `Loader.loadBytes`, `import_assets`, morph shapes, buttons of a child, static text of a child, and at LOW (`lqs_*`: is a child's LOW shape scanned from paths?).
2. Fix them all through one path: a child's shapes must use the child's own path table. Mind children loaded twice, unloaded, and replaced.
3. New fixtures, AVM1 and AVM2, HIGH and LOW: a child with a diagonal fill, a curve, a thick stroke, a gradient and a morph, beside the same shapes in the parent; the two halves must be equal by pixel. Ask for the Flash captures (LOCAL ORACLE REQUESTS) and ship the SWFs; `direct_shot.py` can play a parent with its child.
4. Price every picture that moves: all rows that load movies (`from_shumway` loaders, `mixed_avm`, `import_assets`, `avm2/loader*`, `avm1/loadmovie*`, gnash `loading/*`).

Recompiler output may change: grade with `categories=full`, rebuild, `--recompile`. Keep the generated tables out of real-time builds as they are now (`HIGH_SCAN` 0).
Siblings in `render_webgpu.c`: `w1-high-scan-cost` owns `hqs_compose` and the vertex format; stay in the entry (`hqs_restage`) and in the tables.
