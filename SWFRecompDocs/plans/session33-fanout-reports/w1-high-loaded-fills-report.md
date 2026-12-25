# w1-high-loaded-fills: the shapes of a loaded movie are drawn as the parent's are

Session 33 (dual-axis #25), wave 1, implementation. Base: `origin/master` `120e2b23` (measured against `2ebe3ad2`; the commit between touches one tool script). Status: final

## New files

- `ruffle-tests/tests/swfs/regression/_lib/child_shapes.py` (writes the four fixtures; `--halves PNG` checks a picture)
- `ruffle-tests/tests/swfs/regression/avm1_child_shapes_high/{test.swf,child.swf,output.txt,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm1_child_shapes_low/{test.swf,child.swf,output.txt,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm2_child_shapes_high/{test.swf,child.swf,output.txt,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm2_child_shapes_low/{test.swf,child.swf,output.txt,test.toml}`

The patch holds the SWFs as binary hunks (`git diff --binary`).

## Verdicts

1. **Fixed: a loaded movie's fills and strokes are scanned like the parent's, at HIGH and at LOW.** In four new fixtures
   the right half (child) equals the left half (parent) by pixel; before, 979 to 4,828 channels differed.
2. **The cause is the per-movie tables, not the recompiler and not a guard.** The recompiler emits the child's tables correctly, and no guard in
   `hqs_restage` stops a child. `verify_output.py`, which turns the child's `draws.c` into `movie_<child>.c`, dropped the tables, and
   the renderer read the root's generated symbols, where a child's vertex offset finds no row. **No recompiler change.**
3. **The same gap was wider than HIGH fills.** It also held for LOW fills and strokes, for `BitmapData.draw` at LOW, for the pixel
   snap and 1 px minimum of strokes at every quality, and for the glyph outlines of AVM1 text at LOW.
4. **A second bug, found by the fixture and fixed:** a button of an AVM1 movie loaded into an empty clip was drawn twice, the second
   time without the matrix of its button record (2,004 channels of the AVM1 HIGH fixture).
5. **Headline row `regression/avm2_parent_child_render`: 914 to 744 channels off** (largest difference 95 to 63). It is 372 on each circle now,
   so the child is exactly as good as the parent. The remainder is how HIGH steps a curve (`w1-high-curves`).
6. **Few pictures move:** eight rows of the corpus load a movie and compare a picture; two of them change, both towards their golden.
   No verdict flips.
7. Morphs are not scanned in any movie, the root's included. Equal halves, still 4 samples: a lead, not a bug of loading.

## Why they were missed

`ng_buildMovieRenderTables` (`ng_shared.c`) joins the vertices, colours, gradients, matrices, glyphs, text and morph ends of all
linked movies into one table, the root's first, and shifts each child's ids. The tables made for the scans came later and were
never added: `path_data` as the scans read it, `fill_run_data`, `stroke_path_data`, `stroke_run_data` with centres, flags and snap, `glyph_low_data`,
`glyph_path_*`. A run is found by its vertex offset in the JOINED table, so a child's offset lay past the root's last row, the
search found nothing, and the triangles were kept.

| source of shapes | missed before? | now |
|---|---|---|
| `Loader.load` (AVM2), `loadMovie` (AVM1) | yes | scanned (fixtures) |
| `import_assets` | yes | scanned (`import_assets/avm1_imports_avm1` moves) |
| `Loader.loadBytes`, embedded SWFs | yes, same `MovieEntry` | scanned by the same join; no picture with a curve exists, not measured on its own |
| the root loading itself | no: it uses the root's rows | unchanged |
| buttons of a child | yes, and drawn twice in AVM1 | scanned, drawn once (fixtures) |
| static text (DefineText) of a child | HIGH: as the root's; AVM1 LOW: no outlines | equal (fixtures) |
| static text of an AVM2 child at LOW | no (`Avm2FontData.glyph_path` is per movie) | unchanged |
| morph shapes | never scanned, in the root either | unchanged, equal halves |
| LOW fills and strokes (`lowq_scan_restage`), LOW `draw()` | yes | scanned (fixtures; the AVM2 one also compares `draw()`) |

## The change

- `verify_output.py` `generate_child_movie_file`: carries the tables over, with their row counts, under the same `#if` as the generated
  `draws.c`. In a real-time build (`HIGH_SCAN` 0) the child has no `fill_run_data` or `stroke_path_data` (checked with `nm`).
- `swf.h` `MovieEntry`: 13 trailing fields.
- `render_webgpu.c` `scan_tables_init` / `scan_tables_join`: one joined table in the vertex numbering of the render tables. Without a loaded
  movie that has shapes, the pointers are the generated tables themselves. `hqs_restage`, `lowq_scan_restage` and `render_webgpu_lowq_draw_run`
  read `scan_*`. `hqs_compose` and the vertex format are untouched.
- `tag.c` `lowq_glyph_tables`: finds the movie that defines a glyph. `offscreen_attached_pass_member` and `render_attached_child`: an entry that
  stands in the list of a holder's shell is drawn with the holder only.

The tables are fixed for the program. A probe with two copies of the child, one of them unloaded and loaded again, and the other replaced in place,
gives the fixture's picture byte for byte (md5 `2459a20a`).

## Before / after (same box; `origin/master` against the patch, `--mode=graphics`)

| test | before | after |
|---|---|---|
| `regression/avm2_parent_child_render` | trace pass; 914 channels > 2, max 95 | trace pass; 744, max 63 |
| `import_assets/avm1_imports_avm1` | pass; 1,088 channels differ, sum 16,990, max 77 | pass; 1,038, sum 14,413, max 64 |
| `regression/avm1_child_shapes_high` | halves differ in 4,828 channels | **0** |
| `regression/avm1_child_shapes_low` | 2,989 | **0** |
| `regression/avm2_child_shapes_high` | 3,121 | **0** |
| `regression/avm2_child_shapes_low` | 979; trace fails (`draw()` halves differ) | **0**; trace passes |
| `avm2/loader_events` | picture fails, 188 | identical md5 |
| `avm2/loader_loadbytes_events` | 0 | identical md5 |
| `regression/avm1_parent_child_{render,bitmap_fill,morph,text}` | 0 | identical md5 |

The *before* numbers of the four corpus rows are CI's own (914 / 95, 1,088 / 77, 188, 0), so this box renders as CI does.

## Checks

All on the delivered code, `--mode=graphics` unless said otherwise.

| check | result |
|---|---|
| 199 rows that load a movie (every such row found in `regression`, `avm1`, `avm2`, `mixed_avm`, `timeline`, `from_shumway`; of gnash all of `misc-ming`, `misc-mtasc` and five of `actionscript.all`) | every trace status equals CI's run of record; `avm1/globals_monkeypatch` fails in both |
| the pictures of those rows | only the two rows of the table above move |
| 18 rows without a child, before against after: 8 `from_shumway/acid` (shapes, stroke, gradient, text, mask, morph, filter), 9 `regression` (7 of them LOW), `avm2/graphics_draw_triangles` | every picture has the same md5 |
| no-graphics, 7 rows: the four fixtures, `avm2_parent_child_render`, `avm1_parent_child_render`, `avm1_imports_avm1` | pass |
| `render_webgpu.c` compiled as a real-time build, at `MSAA_SAMPLES` 1, and offscreen with `HIGH_SCAN` 0 | no errors |

**Not run:** the full render canary (292 rows; CI grades every picture), the other 239 loading rows (238 of `from_gnash/actionscript.all` and one of `_rando`;
none compares a picture), a browser build. Five rows are added to `render_canary_tests.txt`.

## EXPECTED-FLIP LEDGER

Grade with `categories=full`: the harness writes other C for every row that loads a movie (no recompiler change, no `--recompile` needed).

- **Trace:** no flips. New rows, all pass: `regression/avm1_child_shapes_high`, `regression/avm1_child_shapes_low`,
  `regression/avm2_child_shapes_high`, `regression/avm2_child_shapes_low`.
- **Pictures:** no flips. Numbers that move: `regression/avm2_parent_child_render` 914 to 744 (its limit goes from 1,000 to 800),
  `import_assets/avm1_imports_avm1` 1,088 to 1,038 differing channels. The four new rows have no golden picture yet and are not graded on
  this axis until the captures are in.
- Every other picture: identical md5. Anything else that moves is not from this patch, or is a bug in it.

## LOCAL ORACLE REQUESTS

FLASH, image, `direct_shot.py` with `test.swf` and `child.swf` from the fixture directory, after about 12 frames:

1. `regression/avm1_child_shapes_high`, HIGH
2. `regression/avm1_child_shapes_low`, LOW
3. `regression/avm2_child_shapes_high`, HIGH
4. `regression/avm2_child_shapes_low`, LOW (the SWF sets `stage.quality` itself)

First run `python3 ruffle-tests/tests/swfs/regression/_lib/child_shapes.py --halves <capture>`: it should print 0. **That Flash's halves are
equal is assumed, not measured.** Then the captures become `output.expected.png`; set the budget from the difference of the LEFT half. The font is
the one of `lowq_avm2_text`. FLASH, trace: request 4 also prints `halves of draw() differ: 0`; confirm it.

## New unclaimed leads

1. **Morph shapes are never scanned**, at HIGH or LOW, in any movie. The recompiler writes no fill runs for them (`!is_morph`, `swf.cpp`) and
   `render_webgpu_draw_morph` draws interpolated triangles. To finish: emit both ends' paths with matching commands, interpolate the points at the
   ratio, and hand the result to `hqs_*` / `lqs_*` as a path.
2. **`BitmapData.draw` at HIGH depends on the place:** one triangle of the ROOT placed twice 200 px apart gives different edge pixels (box 8 x 21 px).
   The cause was not looked for further than that loading plays no part; the CPU rasteriser's float coordinates are the suspect. The HIGH fixture does not
   ask for it.
3. **A loaded AS3 movie without a document class draws nothing** (its `content` is not null), before and after the patch. Whether Flash draws it was
   not checked.
4. `deploy_wasm_demo.sh` and the in-browser recompiler are not touched: the browser has no scan at HIGH, and this patch gives LOW children nothing there.
