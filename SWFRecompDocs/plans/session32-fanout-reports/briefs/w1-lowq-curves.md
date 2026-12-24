**LOW: curves that start flat, curves that turn back, and thin curved strokes (IMPLEMENTATION).**

You continue `session31-fanout-reports/w3-low-curves-report.md`: read it whole. The walk it landed (`lqs_bent` in `render_webgpu.c`) has two fitted details, and thin strokes were never tested on it. The three captures it asked for exist, plus one for thin strokes (`pre-launch-oracles/`, layout in each `Test.as` header, FP32 LOW, black on white, one tick):

| capture | cells | decides |
|---|---|---|
| `low_flat.low.lnx.png` | 800: h = 3 to 12, control 4 to 40 px sideways, both directions, flat at the start or at the end | "half the chord rounded down to 1/(2h) on rows 1 to 3 of a flat start" (fitted) |
| `low_turnback.low.lnx.png` | 216: end offset 0, 3, 8; depth 6 to 40; two control positions, both directions | how the turning point rounds (chosen on one held-out row) |
| `low_thin_curves.low.lnx.png` | 288: widths 1, 2, 3 | whether the pen of a thin stroke follows the same walk (today: the old chord counts) |

The earlier captures are `w3-local-oracles/low-residues/curves*`. Fit on a part of the cells and report the wrong rows on the held-out rest, with the count before and after for every law you try. One law with no fitted constant is worth more than fewer wrong rows.

Targets: `avm2/graphics_simple_shapes` (10 px; its misses are flat arcs 3 and 4 px high), `avm2/mouse_pick_dobj_mask` and `_non_interactive_` (1 px each), `visual/simple_shapes/overlaps` (4 px), `avm2/loader_loadbytes_events` (8), `avm2/graphics_draw_path` (34), `avm2/displayobject_scrollrect` (46),
`visual/simple_shapes/heavy_tesselation` (3,199). All these goldens are Flash. Make the captures `regression/` fixtures (tight budgets, measured).
Gate: every LOW comparison of the corpus and `regression/` (255 tests), 0 pass to fail, every row that moves away from Flash listed; HIGH byte-identical. Siblings: `w1-lowq-caps` owns `lqs_join` and caps; `w1-lowq-scenes` owns blend, mask and text rows. Your code baseline moves only through the coordinator: keep edits inside the curve functions.
