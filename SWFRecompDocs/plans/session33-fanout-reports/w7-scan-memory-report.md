# w7-scan-memory: memory of accurate edges in browser builds

Status: final.

## Verdicts

| Item | Verdict |
|---|---|
| 1. The buffers grow | **GO.** Accurate now starts at the size of fast and grows only in a movie that needs it. `avm1_mask_edges_high` in Chromium, accurate: GPU buffers 32.42 -> **4.42 MB**, heap 368.75 -> **307.25 MB**. Both equal fast. |
| Nothing dropped or drawn twice | **Proved** for the frame that grows, native and in Chromium: every frame is byte-equal to clean master. Three deliberate faults in the growth code are caught. |
| More than the limit | **As before:** a frame that asks for 2,097,333 vertices (limit 2,097,152) is byte-equal to master. |
| Cost after growing | **None:** +0.00 % instructions in a movie that has grown; within 0.33 % either way on all nine movies, both modes. |
| 2. Other allocations for the scan | The vertex buffer was the only large one. One more was paid for by every movie, a table of 160 KB (224 KB native); it is now made with the first scanned shape. |
| 3. AVM2 builds | GPU buffers fall by 28 MB as well. **The heap does not change, and accurate never cost AVM2 more heap:** the copy fits into the 128 MB the page starts with; 512 MB of the 640 are the runtime's own arena. |
| Graded rows | None moves: 447 of 447 canary pictures are byte-equal to master in all five legs. Two of these legs start every frame at 64 vertices, so that every movie grows. |
| Extra item: circles of `avm1_mask_edges_high` | **No path difference.** The graded build misses the golden in the same 120 px. Six other rows do have one, by design; see "Extra item". No code changed for this. |

## New files

- `ruffle-tests/tests/swfs/regression/scan_vertices_grow/`: `create_test_swf.py`, `test.swf`, `test.toml`, `output.txt`, `output.01.expected.png` to `output.05.expected.png`
- Not in the patch: `SWFRecompDocs/plans/session33-fanout-reports/w7-scan-memory/` with `page.js` (GPU buffers, heap and every frame of a page), `big_movies.py`, `avm2ize.py`, `rows.py`, `curvefit.py`

Changed: `render_webgpu.c`, a comment in `render_webgpu.h`, `render_canary_tests.txt` (one row), the regression `README.md` (one row; the standard file list leaves it out of the patch, **take it from the branch**).

**Base:** `origin/master` at `358114c3`, merged; the measurements were made on `e9ecbed1`. **Upstream Ruffle:** `406411b2570d542934b45c2adad69d8db9bf4a5f`. **CI:** graphics; no recompiler or AVM2 change, so `categories=all` is enough.

## 1. The buffers grow

**What depends on `MAX_DYNAMIC_VERTICES`** (all in `render_webgpu.c`):

| What | Size before, accurate | Now |
|---|---|---|
| `ctx->vertex_buffer`: the shapes' vertices, then the dynamic ones | 32 MB + shapes | 4 MB + shapes, doubles |
| `ctx->dyn_vtx_staging`: the CPU copy, also the "now" of the upload layer (`up_*`) | 32 MB | 4 MB, doubles with it |
| `dirty` map of the upload layer, a byte per 4 KB | 8 KB | 1 KB, doubles with it |
| Checks "is there room" in 14 draw functions | against the constant | `dyn_vtx_room` (all or nothing), `dyn_vtx_fit` (as many as fit) |

**Who holds on to them, and what happens when the buffer grows** (`dyn_vtx_resize`):

| Holder | What happens |
|---|---|
| Vertices already written in this frame | The changed blocks are sent to the old buffer, and the old buffer is copied whole into the new one, in a submit of its own. Places do not move. |
| Draws already recorded | They keep the old buffer; the encoder holds it. |
| Group 0, `ctx->vertex_storage_bg` (the scan's bands read the vertex buffer as storage) | Made again. The open pass goes on with the new one (`g_rp`). |
| A draw that waits to be merged (`g_rp`) | Is sent with the old buffer before the first one with the new. |
| Callers that still read vertices they found in the old CPU copy (`lowq_scan_restage`, `hqs_restage`) | The old copy lives until the frame ends. |
| The old GPU buffer | Destroyed after the frame's submit. Released only, Chromium kept it: 29.40 MB instead of 17.06 after two steps. |

- Growing doubles the room, up to today's limit. Out of memory: the size reached becomes the limit. The buffers never shrink.
- The check comes before a draw takes its place, so a draw that is refused leaves nothing behind.
- For tests: `-DDYN_VTX_START=64` makes ordinary movies grow. `-DDYN_VTX_REGROW` goes back to the start before each frame.

**A trap for whoever tests this:** the harness draws a frame again to take its picture. By then the buffer has grown, so an ordinary graded picture never shows the frame that grows. My first deliberate fault passed for that reason. With `-DDYN_VTX_REGROW` it is caught.

| Deliberate fault, with `REGROW` | Result |
|---|---|
| The old buffer is not sent before the copy | Caught, frame 3 |
| The old bind group is kept | Caught, frame 3, 92,965 channels |
| The buffer never grows | Caught, frame 3 |

**The fixture `scan_vertices_grow`** needs 727, 285,391, 691,846, 285,391 and 727 vertices in its five frames, so it grows in frame 2 and in frame 3. Its pictures are known by construction.

| Build | Result |
|---|---|
| Graded, with and without `REGROW` | 5 of 5 exact |
| Browser defines, `REGROW`, against master | 5 of 5 byte-equal. In both, frames 2 to 4 are up to 3 levels off the exact picture (8,110 to 8,489 channels), because these defines leave out exact blending |
| Chromium, every frame that was shown | byte-equal to master; the buffer count shows that frames 2 and 3 grew |
| Above the limit (`big_movies.py`, `over.swf`) | 5 of 5 byte-equal to master, with and without `REGROW` |
| AddressSanitizer: fixture graded from 64 vertices, fixture and `over.swf` with the browser defines, all with `REGROW` | No memory error. LeakSanitizer reports the same 169 blocks at exit as on master, 5.1 MB instead of 34.5 MB, so the harness prints `runtime_error` for both |

## 2. What the scan allocates per movie

Browser defines, `avm1_mask_edges_high` and `scan_static_20`; blocks of 4 KB and more, after the patch.

| What | Fast | Accurate | When |
|---|---|---|---|
| Vertex buffer on the GPU | 4 MB | 4 MB (was 32) | start, then grows |
| Its CPU copy | 4 MB | 4 MB (was 32) | start, then grows |
| Table of kept shapes, `hqs_kept` | none (was 160 KB) | 160 KB; 224 KB native | **now with the first scanned shape** |
| Kept shapes | none | 4 to 16 KB each here, at most 48 MB in all | per shape |
| Work arrays (crossings, spans, bands) | none | 16 to 100 KB each | first use, kept |
| Mask coverage textures (`hqm_tex`) | none | 1 byte per px of the mask's box | first mask that needs one |
| Static tables, `hqm_level` and small ones | in the build | 13.6 KB (native) | always, both modes |
| Textures in all | 3.72 MB | 3.72 MB | |

There is no atlas and no extra layer for the scan. What is left in "always" is too small to be worth a branch.

## 3. Memory in Chromium, before and after

MB; heap = the size of the WebAssembly memory. "First" = the first frame, "end" = the last one measured.

| Movie, mode | GPU before | GPU after | Heap at load | Heap first and end, before | after |
|---|---|---|---|---|---|
| `avm1_mask_edges_high`, fast | 4.42 | 4.42 | 256 | 307.25 | 307.25 |
| the same, accurate | 32.42 | **4.42** | 256 | 368.75 | **307.25** |
| the same, `SWF_EDGE_SWITCH=0` | | 4.42 | 256 | | 307.25 |
| `scan_vertices_grow`, fast | 4.77 | 4.77 | 256 | 307.25 | 307.25 |
| the same, accurate | 32.77 | 4.77 first, 16.77 end, 25.09 at most | 256 | 368.75 | 307.25 first, 368.75 end |
| AVM2, 300 moving shapes, fast, 300 frames | 6.37 | 6.37 | 128 | 639.75 | 639.56 |
| the same, accurate | 34.37 | **6.37** | 128 | 639.75 | 639.56 |
| `avm2_enlarged_bitmap_high` (70 shapes), fast, 300 frames | 4.44 | 4.44 | 128 | 635.75 | 635.56 |
| the same, accurate | 32.44 | **4.44** | 128 | 635.75 | 635.56 |
| the same, `SWF_EDGE_SWITCH=0` | | 4.44 | 128 | | 635.56 |

- **61 MB for a 28 MB buffer:** Emscripten makes the memory 1.2 times as large when it runs out. The copy pushed it over one more step.
- **AVM2:** `build_wasm_avm2.sh`. The heap does not grow between the first frame and frame 300. 300 moving shapes is `scan_moving_300` of the bench with an AVM2 document class (`avm2ize.py`); `avm2_enlarged_bitmap_high` is the AVM2 movie of the corpus with the most shapes. Seedling itself is not in the repo, so it was not measured. For these pages the GPU's work was skipped (buffers are made and counted), because the software GPU needs minutes for 300 frames.
- The pages were built before the last edit, which only made a check inline.

**Links, both settings of `SWF_EDGE_SWITCH`:** `build_test.sh graphics/three_boxes wasm --graphics` (on the merged tree too), the child-movie probe, `build_wasm_avm2.sh`. The wasm grows by 3.8 KB (1.1 KB gzip).

## 4. Instructions per frame

Millions, callgrind, 13 steady frames, null backend, browser defines. Not times.

| Movie | Fast before | after | | Accurate before | after | |
|---|---|---|---|---|---|---|
| `blur_20x20` | 3.037 | 3.037 | +0.01 % | 3.087 | 3.091 | +0.13 % |
| `grown` | 0.937 | 0.937 | +0.02 % | 65.649 | 65.651 | 0.00 % |
| `redraw_1000x100` | 26.683 | 26.685 | +0.01 % | 57.986 | 57.986 | 0.00 % |
| `scan_gradient_300` | 23.238 | 23.233 | -0.02 % | 31.044 | 31.043 | 0.00 % |
| `scan_moving_300` | 23.232 | 23.227 | -0.02 % | 30.881 | 30.880 | 0.00 % |
| `scan_static_20` | 3.881 | 3.868 | -0.33 % | 0.443 | 0.443 | +0.11 % |
| `scan_text_20` | 0.659 | 0.659 | +0.03 % | 15.571 | 15.553 | -0.11 % |
| `shapes_1000x1` | 7.544 | 7.547 | +0.03 % | 36.533 | 36.539 | +0.02 % |
| `text_200x1` | 8.674 | 8.678 | +0.05 % | 29.471 | 29.471 | 0.00 % |

`grown` is the fixture's frame 3 with one tile moving: the buffer grew twice before the count starts.

## 5. Canary and rows

Clean master against the patch, 388 tests, 447 pictures, same box. Of the 389 rows of the list, 215 are of `regression/`, which stands for the regression suite here; the new fixture is the 389th. One row fails its trace on both sides: `regression/avm2_gradient_focal_steps`.

| Leg | Build and environment | Pictures equal to master | Trace or image verdicts changed |
|---|---|---|---|
| graded | as CI builds it | 447 of 447 | 0 |
| browser, accurate | browser defines, `SWF_HIGH_SCAN=2` | 447 of 447 | 0 |
| browser, fast | browser defines, `SWF_HIGH_SCAN=0` | 447 of 447 | 0 |
| graded, growing | also `-DDYN_VTX_START=64 -DDYN_VTX_REGROW`: every frame starts at 64 vertices | 447 of 447 | 0 |
| browser, accurate, growing | both | 447 of 447 | 0 |

The five legs ran on `e9ecbed1` with the final renderer. After merging `a9af2899` (two siblings) I ran the rows below again on both sides, recompiled. After merging `358114c3` (only `action.c`, `tag.c`, `tag.h`) I ran them once more: every picture byte-equal to that master as well, both settings.

**Headline rows**, clean `a9af2899` against the merged tree:

| Row | Trace, before / after | Graded: channels off, before / after | Browser defines: channels off, before / after | Pictures |
|---|---|---|---|---|
| `avm1/edittext_stylesheet` | pass / pass | 0 / 0 | 6 / 6 | byte-equal |
| `from_shumway/acid/acid-shapes` | pass / pass | 36 / 36 | 1,536 / 1,536 | byte-equal |
| `regression/avm1_child_shapes_high` | pass / pass | 38 / 38 | 4,478 / 4,478 | byte-equal |
| `regression/avm1_draw_text` | pass / pass | 0 / 0 | 0 / 0 | byte-equal |
| `regression/avm1_glyph_from_origin_high` | pass / pass | 0 / 0 | 0 / 0 | byte-equal |
| `regression/avm1_mask_edges_high` | pass / pass | 314 / 314 | 8,497 / 8,497 | byte-equal |
| `regression/avm1_morph_masks_high` | pass / pass | 60 / 60 | 60 / 60 | byte-equal |
| `regression/avm1_text_zones_static` | pass / pass | 31,803 / 31,803 | 55,929 / 55,929 | byte-equal |
| `regression/avm2_enlarged_bitmap_high` | pass / pass | 22,919 / 22,919 | 22,919 / 22,919 | byte-equal |
| `regression/avm2_mask_edges_high` | pass / pass | 1,945 / 1,945 | 10,459 / 10,459 | byte-equal |
| `regression/avm2_minified_bitmap_high` | pass / pass | 27,203 / 27,203 | 27,203 / 27,203 | byte-equal |
| `regression/avm2_text_high` | pass / pass | 45 / 45 | 595 / 595 | byte-equal |
| `regression/avm2_text_zones` | pass / pass | 8,232 / 8,232 | 8,232 / 8,232 | byte-equal |
| `regression/avm2_text_zones_big` | pass / pass | 66 / 66 | 66 / 66 | byte-equal |
| `regression/avm2_text_zones_hints` | pass / pass | 99 / 99 | 99 / 99 | byte-equal |
| `regression/avm2_turned_masks_low` | pass / pass | 15 / 15 | 15 / 15 | byte-equal |
| `regression/cached_groups_high` | pass / pass | 0 / 0 | 111,500 / 111,500 | byte-equal |
| `regression/scan_vertices_grow` | pass / pass | 0 / 0 | 24,709 / 24,709 | byte-equal |
| `regression/scene_edges_high` | pass / pass | 1,725 / 1,725 | 45,903 / 45,903 | byte-equal |
| `visual/simple_shapes/heavy_tesselation` | pass / pass | 0 / 0 | 0 / 0 | byte-equal |

## Expected-flip ledger

| Row | Trace | Pixels |
|---|---|---|
| Any existing row | no change | no change |
| `regression/scan_vertices_grow` (new) | pass | pass, 5 comparisons exact |

## Extra item: the circles of `avm1_mask_edges_high`

The coordinator asked why the browser defines give 120 px off the golden in this row while the graded build is exact.

- **The graded build is not exact.** Clean `e9ecbed1`, graded: the same 120 px, the same values, largest difference 16. The row passes because its budget is 1,133 channels at tolerance 3. The browser build has about 5,700 more px off by 1, from blending.
- **Both builds scan alike:** the same 48 curves go into `lqs_bent_fixed`, the same 11,730 crossings come out.
- **What is left is the rule itself.** 20 px per circle, each one sub-pixel too wide. I tried 768 combinations of precision and rounding for the steps offline (`curvefit.py`); the best leaves 14. Another change of rounding will not do it. Under `SWF_ROOT_VERSION=13` it is 138 px.

**Rows where the two paths do differ.** Px more than 1 off the golden; largest difference one or two sub-pixels:

| Row | Graded | Browser, `SWF_HIGH_SCAN=1` | Browser, as shipped (`2`) |
|---|---|---|---|
| `avm1_mask_edges_high` | 120 | 120 | 120 |
| `avm1_stroke_turned_curves` | 1 | 3 | 55 |
| `avm1_thick_stroke` | 0 | 0 | 11 |
| `avm2_thick_stroke_paint` | 0 | 0 | 12 |
| `avm2_cubic_split` | 22 | 22 | 46 |
| `avm2_tight_quadratics` | 14 | 14 | 33 |
| `avm2_curve_split` | 12 | 12 | 30 |

- **Cause:** at `2` a shape is scanned in a frame of its own, so that the result can be used again when the shape moves. Roots from version 13 on step curves in float at absolute positions, and a tie can then fall the other way. The comment above `hqs_on` names this loss. All six rows are drawn by that rule. Roots up to version 12 step in fixed point, which does not depend on the place.
- **I left it.** Scanning in place would mean scanning every moving curved shape again in each frame, which is what the setting is there to avoid.
- 69 of 437 pictures with a golden have more px over 3 levels off under the browser defines than graded (`rows.py`). The largest are edges over edges, which `HIGH_SCENE` and `EXACT_BLEND` put right and the browser leaves out. I looked into the seven rows above only.

## Not finished

- **Seedling itself:** build it with `build_wasm_avm2.sh` and run `node page.js <out dir> <page> accurate <out> --frames 300 --nogpu 1`.
- **A real GPU** was not used. How long the growing frame takes there is not known. It happens at most three times in a movie.

## New unclaimed leads

- **The start size could be smaller in both modes.** Starting at 32,768 vertices would save about 7 MB per movie (3.5 GPU, 3.5 heap) in fast as well. It only needs another `DYN_VTX_START`.
- **Kept shapes may take 48 MB** (`HQS_KEPT_MAX`) in a movie whose shapes turn or scale all the time, because each new position is kept. Nobody has measured a real game.
- **The heap of a browser build is mostly the arena:** 256 MB for AVM1 and 512 MB for AVM2, filled with zeros at the start (`heap.c`). That is where the next large saving is.
- **`dbgCaptureBoard` fails** on the child-movie probe page, on master as well ("used in submit while mapped"). `page.js` reads the canvas right after the submit instead.
- **The 16.16 curve rule** is 20 px off per circle on the new root golden (above).

## LOCAL ORACLE REQUESTS

None.
