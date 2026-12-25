# w1-gpu-uploads: what a frame costs outside of scripts

**Status: FINAL.** The patch is against `origin/master` `e89027e4`. The full gate ran one commit earlier, on `86167da2`; `e89027e4` only changes stroke geometry in the scan, and 81 stroke rows were checked on it.

Base of the "before" numbers: `origin/master` `2ebe3ad2`, the master this work started from. Upstream Ruffle of the tests: `8ac301c9`. IMPLEMENTATION.

New files (all under `SWFRecompDocs/plans/session33-fanout-reports/`): `w1-gpu-uploads-report.md`, `w1-gpu-uploads.patch`, `w1-gpu-uploads-movies/make_movies.py`. No new source file, no new fixture.

## 1. Verdicts

| # | Question | Verdict |
|---|---|---|
| 1 | Send only what changed | **GO.** With one of 1,000 clips moving, a frame sends 4.4 KB in 2 calls; it sent 3.02 MB in 1,007 (native count; section 3 says what the browser did) |
| 2 | Merge draws, drop repeated state | **GO.** 2,000 draws -> 1,000, and one vertex buffer bind per pass instead of one per draw. 200 text fields: 1,890 draws -> 600 |
| 3 | Stroke cache | **GO, the largest CPU item.** 1,000 strokes threw each other out of a 1,024-slot cache every frame: three quarters of that movie's CPU work |
| 4 | Filter layers: copies | **GO.** 20 blurred clips copied 19.2 M px per frame, now 0.79 M |
| 5 | Filter layers: whole-layer clears, object-sized layers | **NO-GO for now, priced in section 5.** Completion mechanism: a real-GPU timing of `blur_20x20` |
| 6 | Kept bitmap layers | **GO.** 300 `Bitmap`s on 10 `BitmapData`: 128 uploads per frame -> 0 |
| 7 | Text field walk | **GO.** It was quadratic in the number of fields |
| 8 | Stable dynamic slots | **NO-GO.** No shift in the corpus rows measured; text that changes length does cause it (section 4) |
| 9 | `avm2_render_node` | **No single line to fix.** About 580 instructions per node, spread over the whole function |

**One picture does change, on purpose:** a movie that shows more than 128 `Bitmap`s in one frame, on shared or unchanged pixels, now shows all of them. Before, every bitmap past the 128th was silently dropped. No gate row does this. It is a behaviour change to accept or refuse: it comes with verdict 6.

**Not verified:** the browser build. There is no emscripten here. Its branch was only syntax-checked, with stub headers (section 7). No frame time was measured on a GPU.

Grade with `categories=full`: AVM2 bitmaps draw through the changed code. `object.c` and `action.c` are also in the no-graphics build, so run both modes.

## 2. Before and after, per movie

Per frame, steady state, `quality=HIGH`, `SWF_HIGH_SCAN=0`, 800 x 600, native build on lavapipe. "Before" is clean master plus the counters. Three values are before -> after -> after with `SWF_PARTIAL_UPLOAD=1`, which is what the browser does.

| Movie | writeBuffer calls | KB written | writeTexture (KB) | Draws | Pipeline sets | Bind groups | Vertex buffer binds | Passes | Copied M px | CPU, M instructions |
|---|---|---|---|---|---|---|---|---|---|---|
| `shapes_1000x0` | 1007 -> 8 -> 0 | 3024.2 -> 3025.1 -> 0.0 | 0 | 2000 -> 1000 | 1 | 3 | 2000 -> 1 | 1 | 0 | 46.11 -> 7.21 -> 6.66 |
| `shapes_1000x1` | 1007 -> 8 -> 2 | 3024.2 -> 3025.1 -> 4.4 | 0 | 2000 -> 1000 | 1 | 3 | 2000 -> 1 | 1 | 0 | 46.12 -> 7.24 -> 6.69 |
| `shapes_1000x100` | 1007 -> 8 -> 101 | 3024.2 -> 3025.1 -> 715.0 | 0 | 2000 -> 1000 | 1 | 3 | 2000 -> 1 | 1 | 0 | 48.37 -> 9.71 -> 9.36 |
| `shapes_250x1` | 257 -> 8 -> 2 | 756.2 -> 757.7 -> 4.4 | 0 | 500 -> 250 | 1 | 3 | 500 -> 1 | 1 | 0 | 6.67 -> 2.57 -> 1.76 |
| `redraw_1000x1` | 1007 -> 8 -> 1 | 3024.2 -> 3025.1 -> 4.1 | 0 | 2000 -> 1000 | 1 | 3 | 2000 -> 1 | 1 | 0 | 46.28 -> 7.42 -> 6.87 |
| `redraw_1000x100` | 1007 -> 8 -> 100 | 3024.2 -> 3025.1 -> 696.3 | 0 | 2000 -> 1000 | 1 | 3 | 2000 -> 1 | 1 | 0 | 62.99 -> 27.56 -> 27.14 |
| `shapes_toggle` | 1007 -> 8 -> 2 | 3024.2 -> 3025.1 -> 2960.6 | 0 | 2000 -> 1000 | 1 | 3 | 2000 -> 1 | 1 | 0 | 46.07 -> 7.22 -> 7.03 |
| `text_200x1` | 7 -> 7 -> 1 | 1047.8 -> 1051.4 -> 8.2 | 0 | 1890 -> 600 | 801 -> 600 | 3 | 1690 -> 1 | 1 | 0 | 14.77 -> 8.06 -> 6.95 |
| `blur_20x0` | 107 -> 29 -> 20 | 65.8 -> 80.6 -> 1.3 | 0 | 100 -> 80 | 121 -> 80 | 243 -> 160 | 40 -> 20 | 81 | 19.20 -> 0.79 | 2.86 -> 2.57 -> 2.47 |
| `blur_20x20` | 107 -> 29 -> 22 | 65.8 -> 80.6 -> 64.3 | 0 | 100 -> 80 | 121 -> 80 | 243 -> 160 | 40 -> 20 | 81 | 19.20 -> 0.79 | 3.61 -> 3.06 -> 3.02 |
| `cache_20x0` | 27 -> 8 -> 0 | 60.7 -> 64.0 -> 0.0 | 0 | 40 -> 20 | 1 | 3 | 40 -> 1 | 1 | 0 | 0.36 -> 0.29 -> 0.21 |
| `cache_20x20` | 27 -> 8 -> 2 | 60.7 -> 64.0 -> 63.0 | 0 | 40 -> 20 | 1 | 3 | 40 -> 1 | 1 | 0 | 1.10 -> 0.79 -> 0.77 |
| `bitmaps_300x0` | 562 -> 9 -> 0 | 44.0 -> 81.4 -> 0.0 | 128 -> 0 (557.6 -> 0.0) | 128 -> 300 | 257 -> 1 | 3 | 128 -> 1 | 1 | 0 | 5.46 -> 1.14 -> 1.00 |
| `bitmaps_300x300` | 562 -> 9 -> 1 | 44.0 -> 81.4 -> 19.5 | 128 -> 0 (557.6 -> 0.0) | 128 -> 300 | 257 -> 1 | 3 | 128 -> 1 | 1 | 0 | 5.83 -> 1.51 -> 1.41 |
| `as3shapes_1000x1` | 1007 -> 8 -> 1 | 2400.2 -> 2402.5 -> 0.3 | 0 | 2000 -> 1000 | 1 | 3 | 2000 -> 1 | 1 | 0 | 7.36 -> 4.84 -> 4.35 |

- CPU is callgrind over 13 steady frames on Dawn's null backend (`RENDER_NULL=1`): our code and Dawn's front end, no rasteriser. It includes the movie's scripts and Dawn; it is not a time.
- Build: `SWF_HIGH_SCAN=0 SWF_DEBUG_INFO=1 SWFRECOMP_EXTRA_DEFINES="-DRENDER_COUNTERS -DRENDER_CALLGRIND"`. Each frame prints one `RC` line on stderr with the calls and bytes per buffer. Without the define nothing is compiled in.
- `make_movies.py OUT_DIR` writes every movie as a test directory with a `test.swf`. The SWFs are not in the commit, because `*.swf` is ignored at this path and the briefs forbid `git add -f`. The generator is deterministic; md5 sums are in section 8.

- **Counted again on `86167da2` plus the patch**, all 15 movies, with and without the switch: the same, except for bind groups. There is one more per pass on the stage and per blurred object (3 -> 4, `blur_20x20` 160 -> 200), from master's new mask group at HIGH. CPU there, partial upload: `shapes_1000x1` 6.93, `text_200x1` 7.30, `blur_20x20` 3.09, `as3shapes_1000x1` 4.61, `bitmaps_300x300` 1.45. The other CPU values, and "before" on the newer master, were not repeated.

What is left over 5% of a frame, and why I stopped:

| Movie | What | Share | Why it stays |
|---|---|---|---|
| `shapes_1000x1` | Comparing and staging 183,000 vertices | 30% | 11 instructions per vertex. Lead 3 would skip it |
| `shapes_1000x1` | Property lookups for `onEnterFrame` | 14% | Script dispatch, `w1-frame-loop` |
| `redraw_1000x100` | Snapping 100 new strokes | 17% | New shapes: the work has to be done. The rest is spread over tessellation, memory and scripts |
| `text_200x1` | Glyph layout and placing | 20% | About 1,500 glyphs per frame. Only keeping whole laid-out fields would remove it |
| `text_200x1` | Property reads of the fields | about 14% | Same |
| `as3shapes_1000x1` | Staging vertices | 37% | As above |
| `as3shapes_1000x1` | `avm2_render_node_in` | 13% | 584 instructions per node; no line has more than 16 |
| `blur_20x20` | Dawn, for 81 passes | 50% | Four passes per object (section 5) |
| `cache_20x20` | Snapping 20 moving strokes | 26% | The whole frame is 0.77 M |

## 3. What changed

All in `render_webgpu.c` unless named.

- **`up_*`: one list of changed blocks per buffer.** Every `wgpuQueueWriteBuffer` below it writes into a CPU copy and marks blocks (4 KB for vertices, 256 bytes for the rest). The frame's end sends the marked ranges, joined when under 4 KB apart. The frame has one submit, so the GPU sees the same data as before.
  - Browser: a write that changes nothing marks nothing. Native: every write marks, unless `SWF_PARTIAL_UPLOAD=1`.
  - Where the browser differed before: it already skipped unchanged transforms, and skipped the vertices when the whole frame was equal. One changed vertex sent all 2.93 MB again.
  - **Memory in the browser: about 3.8 MB less.** The second copy of the vertices (4 MB) and colours (64 KB) is gone, because the staging array is itself the copy. New copies: filter uniforms 256 KB, bitmap matrices 37 KB, colour transforms 21 KB, bitmap sizes 16 KB (for a movie without its own tables; static entries add to these).
- **`rp_*`: state and draws of the open pass.** Pipeline, bind group and stencil reference are sent only when a draw needs another. A draw that continues the last one's vertices, with the same state and transform, extends it. Triangle order is unchanged.
- **Stroke cache:** 8 places per stroke instead of 1, grows from 1,024 to at most 16,384 entries when all candidates are in use, frees what 120 frames did not use. The test for a stroke's outline points is kept per stroke, so a moving stroke does not repeat it.
- **Kept bitmap layers** (`bitmap_keep_key`): now for every bitmap, not only shrunk ones.
- **`pad_finish`:** copies the part of the padded layer that holds something, joined with what the target still holds of the previous object, instead of the whole stage. The source snapshot is copied only if one was taken.
- **Text** (`action.c`, `tag.c`): the pass for one clip's fields walks only those fields; glyph outlines on the quarter-pixel grid are kept; property names are hashed once.
- **`action.c` `drawingInlineDone`:** a hash instead of a list search per clip. **`object.c`:** the hash of `__proto__` is computed once.

**A moving clip does not change its vertices.** They are in the clip's own space, so only its matrix changes. The exception is its strokes, whose snapping depends on the position. That is why 100 moving clips still send 0.7 MB.

## 4. Slot shift

- `shapes_toggle` is the worst case: the first of 1,000 clips is shown and hidden in turn, so everything after it moves and 2,961 KB are sent, as before the change.
- I ran the 23 corpus rows with pictures and 30 frames or more, except two very slow acid tests, and counted vertex runs that changed place without changing content. Nine of them draw such runs, over 448 frames: no run moved. The same counter does see moves: 14 of 17 frames of `shapes_toggle`, and 2 of 17 frames of `text_200x1`, when the counter text grows by a digit.
- **Stable slots are not worth it on this evidence.** They would need gaps in the vertex buffer, which also stops neighbouring draws from merging. The corpus holds few real games. Completion mechanism: run the `RC` counter on two or three game captures and look at `vertex_buffer=` in frames where little moves.

## 5. Filter layers

Per blurred object the frame has 4 passes, each on the whole padded layer (800 x 600 plus the pad): one capture (4 samples, colour and stencil), two blur passes, one composite on the stage.

- The draws of the blur passes were already limited to the object (`w4-filter-rows`). What is left is the clear at the start of each pass.
- Replacing the clear by a load: equal on a desktop GPU, and worse on a tile-based one, which would then read the whole layer.
- An object-sized layer needs another projection, so vertex positions round differently and pictures can move. Every filter kind also computes its texture coordinates from the layer size.
- WebGPU has no scissored clear.

So this part is a NO-GO until a GPU timing shows that clears matter.

## 6. Gate

Same box, md5 of every picture and of the trace, clean master against the patch. Master moved six times during the work, so the gate was repeated, in full or in part, each time.

| Run | Clean master | Rows | Pictures | Different |
|---|---|---|---|---|
| Default switches | `2ebe3ad2` | 436 | 555 | **0** |
| Partial upload and keep check | `2ebe3ad2` | 436 | 555 | **0** |
| `SWF_HIGH_SCAN=0` (the real-time path), partial upload in the patch only | `2ebe3ad2` | 40 | 47 | **0** |
| Partial upload and keep check | `93dea42f` | 577 | 789 | **0** |
| Default switches | `3b46326d` | 585 | 792 | **0** |
| Partial upload and keep check | `3b46326d` | 585 | 792 | **0** |
| Default switches | `7e439eec` | 600 | 808 | **0** |
| Partial upload and keep check | `7e439eec` | 600 | 808 | **0** |
| Partial upload and keep check, rows that are not AVM2 by name | `b853ce24` | 406 | 610 | **0** |
| Default switches | `86167da2` | 603 | 809 | **0** |
| Partial upload and keep check | `86167da2` | 603 | 809 | **0** |
| `SWF_HIGH_SCAN=0` (the real-time path), partial upload in the patch only | `86167da2` | 40 | 46 | **0** |
| Partial upload and keep check, stroke rows | `e89027e4` (**delivered**) | 81 | 107 | **0** |

- "Partial upload and keep check" is `SWF_PARTIAL_UPLOAD=1 SWF_BITMAP_KEEP_CHECK=1` on the patch. The second aborts when a bitmap changed without a new version; it never did.
- The 436 rows are the canary list plus every corpus row with a picture whose SWF holds a filter, clip layer, mask, `cacheAsBitmap`, scroll rectangle or text field. From `93dea42f` on, all other corpus rows with a picture are in too, and from `7e439eec` on all 31 `stage3d` rows.
- 24 of the 603 rows have no picture; their traces are equal.
- Regression suite: its rows with pictures and the canary's trace-only rows are in the runs above. The other trace-only rows were not run and are left to CI.
- No-graphics mode: 7 rows on `86167da2` plus the patch (6 AVM1, 1 AVM2), 7 pass. A smoke test only, for `object.c` and `action.c`.
- The benchmark movies: 13 of 15 give the same picture as before. The two `bitmaps_300` movies differ, because all 300 bitmaps are drawn instead of 128.

Merging with `w1-high-text` gave one conflict in `tag.c`: both sides added functions at the same place, and both are kept. Two more things were needed although git reported no conflict:

- **Translucent blend** (`b016b71b`): it binds group 3 and draws one mesh in several runs. The state layer knew three groups and one draw per vertex bind.
- **Stage3D quads** (`62c45e3e`): they pass a one-word dummy as their pixels. Keeping every bitmap would have hashed past its end and could have shown an old picture. Such quads are never kept now.

## 7. Browser branches

Changed under `__EMSCRIPTEN__`: `up_diff = 1`; `xform_mirror` now points at the registered copy (`tag.c` `entry_world_matrix` reads it as before); `prev_dyn_*` removed. The rest is shared code, which the gate ran natively with the switch on.

Checked: `clang -fsyntax-only -D__EMSCRIPTEN__ -DBROWSER_WASM`, `MSAA_SAMPLES` 4 and 1, with stub emscripten headers and Dawn's `webgpu.h`. Repeated on the delivered tree: clean master and the patch give the same errors (names missing from the stubs, and `ng_find_textfield` in `action.c`, which clean master has too). **Not checked:** a real emscripten build, its own WebGPU header, and any run in a browser.

## 8. Expected-flip ledger

| Axis | Expected flips |
|---|---|
| Trace, both modes | none |
| Pixel, HIGH and LOW | none |

If a row does flip, look first for a frame with more than 128 bitmaps, then for a writer that changes `BitmapData` pixels without a new version (`SWF_BITMAP_KEEP_CHECK=1` names it).

Movies (md5 of `test.swf`):

```
8a2642ea561a8713c569999db1a280c0  as3shapes_1000x1
8fc663b14c3e0e138c61a51f29a9b9a1  bitmaps_300x0
c2c0cf0ccb36fb8d9ea32e2cf4eb2df1  bitmaps_300x300
c8fbaa55977aff2976d26acd39dad05a  blur_20x0
6fdf7201844ed7b5b22b3f855a745c4e  blur_20x20
139b1faebc36f7bd787d10c32bf41d35  cache_20x0
13306dca5289c5818787f133e464311f  cache_20x20
622d06dee27171e79ac804f1887ee7b9  redraw_1000x1
01a13edc0008465730f67de1d7f62dc2  redraw_1000x100
4b366c58c2215409fd6f2b52193cc4db  shapes_1000x0
0f37f658d035bd771301140303d3bb62  shapes_1000x1
5902783b55a175e65226e826f0756b34  shapes_1000x100
b3b8fbc958a85b1b8721ebba85fe68c6  shapes_250x0
903ef24cf64f039c3126a116c9bffb65  shapes_250x1
bb800d66cfe021815fb0bf9eb9792f6b  shapes_250x100
32a27600d32d84c6f01739fa9379fea1  shapes_toggle
e2130bb8434b2b6e37b2f5c91af8b69f  text_200x1
```

## 9. Overlap with siblings

- `w1-frame-loop` (landed): its clip index and this patch's text and drawing walks touch different loops; both are in the delivered tree.
- `w1-text-rows`: `tf_glyph_quarter_snap` in `tag.c` has a new helper in front of it.
- `w1-high-scan-cost`, `w1-high-masks`, `w1-translucent`: no shader, scan or mask rule changed. New pass, draw or buffer calls in their patches go through `rp_*` and `up_*` by macro, if they are below those blocks. **Rules for later patches:** a mesh vertex shader that starts to read `vertex_index` must not be merged; every mesh draw needs its own `SetVertexBuffer`; a caller of `draw_bitmap_quad` without real pixels must pass key 0.

## 10. New unclaimed leads

1. `DRAW_INLINE_MAX` is 256 (`action.c`): from the 257th clip on, a clip's own drawing is painted in the late pass, possibly over its children. Read in the code, not tested against Flash.
2. `onEnterFrame` is looked up in three separate walks per clip and frame: about 15% of what is left in `shapes_1000x1`. It is in `w1-frame-loop`'s area.
3. Drawings that did not change are still compared vertex by vertex. A content number per drawing would skip that.
4. A blurred object creates 3 bind groups per frame, about 5% of `blur_20x20`. One group per layer with a dynamic offset would do.
5. Each text field is clipped through the stencil: 3 pipeline changes per field. A scissor would do for an unrotated field.

## LOCAL ORACLE REQUESTS

None for Flash. One timing on a real GPU, for verdict 5: the movies above, master against patch, in the browser. `blur_20x20`, `shapes_1000x1` and `text_200x1` first.
