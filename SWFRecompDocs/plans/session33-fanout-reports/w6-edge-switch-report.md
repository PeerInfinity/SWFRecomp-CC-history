# w6-edge-switch: the Fast / Accurate switch for edges in browser builds

Status: final. The patch is on `874af067`. It landed on master as `d457425b`, the same but for one line: `EDGES_DEFAULT` is `accurate` there. So the 28 MB of GPU memory and 61 MB of heap that "accurate" takes are now what a visitor gets by default.

## Verdicts

| Item | Verdict |
|---|---|
| 1. "Fast" in a build with both is today's drawing | **GO.** All canary pictures drawn at HIGH are byte-equal to a build without the scan. Of 447 pictures 2 differ; both are LOW builds, which no browser script makes, and master has the same two differences. Buffers and heap in the browser are the same to the byte. |
| 1. Speed of "fast" | **GO.** At most 2.1 % more instructions than without the scan (200 text fields); under 0.7 % on the other seven movies. |
| 2. One option for "both modes in" | **GO.** `SWF_EDGE_SWITCH`, on by default, `0` = off, in all five browser builds. A guest takes its value from its host. |
| 3. The switch on the page | **GO**, on three pages. **One line is missing in the gallery's `demo.html`**, which is in `docs2/` (off limits here): see "Not finished". `?edges=` works there already. |
| 4. Movies at LOW | **The switch does change them,** because a browser build draws the stage at HIGH whatever the movie asks. See section 4. |
| Browser link | OK. `3d0c42ea` broke it on master and `0d31a7b9` repaired it; the patch holds no `tag.c` guard of its own. |
| Graded rows | None should move. The default of a native build is unchanged. |

**To change the default:** one line, `EDGES_DEFAULT` in `SWFRecomp/wasm_wrappers/edge_switch.js`.

**New files:** `SWFRecomp/wasm_wrappers/edge_switch.js`, and this report with its patch.

**Upstream Ruffle:** `406411b2570d542934b45c2adad69d8db9bf4a5f`. **Base:** `origin/master` at `874af067`, merged.

## 1. "Fast" is today's drawing

There is one question now, `edge_scan_on()` in `stroke_snap.h`. It reads `SWF_HIGH_SCAN` once: `0` = no, unset or anything else = yes. Without the scan compiled in it is the constant 0, in a LOW build the constant 1.

| Place | What it did in "fast" | Now |
|---|---|---|
| Shader text (`HQS_*`, `HQM_*`, turned layer, premultiplied fills) | More work per vertex and per pixel | Both texts are in the build, `create_shader` keeps one. In "fast" the text is byte for byte that of a build without the scan |
| Bind group layouts and the mask group | One more group per pass and per pipeline | Only with the scan |
| `MAX_DYNAMIC_VERTICES` | 32 MB instead of 4 MB, for the GPU buffer and for each CPU copy of it | 262,144 vertices in "fast", 2,097,152 with the scan |
| `hqs_on`, `draw_scan_on`, scan tables of loaded movies | Tables joined and kept for nothing | Not taken |
| `hqs_flush`, `hairline_restage`, `tf_high_glyphs` | Calls that found nothing to do, per shape and per letter | Checked before the call |
| Raw paths of drawings: `lowq_raw_add` (AVM1), `gfx_raw_cmds` and stroke paths (AVM2) | Memory and time per command | Not stored |
| `cab_snap_*` marks in `tag.c` | A mark in the matrix of a cached clip | Not set |
| Winding in `gfx_triangles_raw`, `avm2_render_node`, glyph rows (`avm2_display.c`) | Another path through the tree, a later text pass | Today's path |
| `bd_tsnap` (`avm2_bitmap.c`), `bd1_tsnap`, text and drawings in `BitmapData.draw()` (`action.c`) | Another place and another raster | Today's |
| `avm2_cpu_raster.c` | Scan spans instead of the sampled raster | Today's |
| Outline tables in the generated C | Data in the file | Stay: see below |

**What cannot go away** (the option off against on, same tree `68ca0b42`, `-O2`; the probe on `874af067` gives 2,836,821 -> 2,970,914, the same step):

| Build | wasm | gzip |
|---|---|---|
| Child-movie probe, `avm1_mask_edges_high` | 2,824,568 -> 2,959,364 (+135 KB, 4.8 %) | 931,329 -> 986,592 (+55 KB) |
| Recompiler's host, AVM1 | 3,188,917 -> 3,306,787 (+118 KB, 3.7 %) | 827,403 -> 874,299 (+47 KB) |
| Recompiler's host, AVM2 | 5,163,902 -> 5,292,100 (+128 KB, 2.5 %) | 1,526,599 -> 1,577,709 (+51 KB) |

- Outlines in the generated C come on top: 0.3 to 0.6 KB in the small guests here. They grow with the movie's shapes; no large game was measured.
- Static memory: about 185 KB more.

**Memory in use** (`avm1_mask_edges_high` in Chromium):

| Build | GPU buffers | Heap |
|---|---|---|
| Without the scan | 4.42 MB | 307.25 MB |
| Both, "fast" | 4.42 MB | 307.25 MB |
| Both, "accurate" | 32.42 MB | 368.75 MB |

**Instructions.** callgrind, 13 steady frames, Dawn's null backend, with the browser's defines (`HIGH_SCENE=0`, `EXACT_BLEND=0`). They include the movie's scripts and Dawn, and are not times. The two `mip_*` movies were left out, because the timing README says that they draw nothing.

| Movie | Without the scan | Both, "fast" | Both, "accurate" |
|---|---|---|---|
| `scan_moving_300` | 23.21 M | 23.22 M (+0.04 %) | 27.51 M |
| `scan_gradient_300` | 23.21 M | 23.22 M (+0.05 %) | 27.68 M |
| `scan_static_20` | 3.88 M | 3.88 M (+0.01 %) | 0.44 M |
| `scan_text_20` | 0.65 M | 0.66 M (+0.63 %) | 14.66 M |
| `shapes_1000x1` | 7.43 M | 7.44 M (+0.19 %) | 36.03 M |
| `redraw_1000x100` | 26.51 M | 26.52 M (+0.04 %) | 57.40 M |
| `text_200x1` | 8.16 M | 8.33 M (+2.05 %) | 28.90 M |
| `blur_20x20` | 3.03 M | 3.03 M (-0.04 %) | 3.09 M |

A frame each. What is left in "fast" is about 100 instructions for each letter of a text field. These counts are from the tree before the last three merges of master and before the small change to `draw_scan_on`, which none of these movies calls each frame as far as I know; they were not taken again. `874af067` changed the scan itself, so the "accurate" counts may have moved.

**Pictures.** Render canary, all rows, md5 of every PNG:

| Compared | Pictures | Differ |
|---|---|---|
| `HIGH_SCAN=2` with `SWF_HIGH_SCAN=0` against `HIGH_SCAN=0` (this patch) | 447 | **2**, both LOW builds, below |
| Graded build, this patch against master | 447 | **0**; no trace or image status changed |
| `HIGH_SCAN=0`, this patch against master | 447 | **0** |

- The two are `regression/avm2_turned_masks_low` (6 px) and `regression/avm2_turned_vary_low` (1 px). Their LOW build differs between `HIGH_SCAN` compiled in and not. Master's two builds give the same two pairs of pictures. The switch does not cause it: "fast" gives the graded picture there.
- **A leak that this check found:** an earlier run had 4 differences. `draw_scan_on` read `SWF_HIGH_SCAN` a second time, in a LOW build too, so "fast" changed `BitmapData.draw()` at HIGH inside LOW builds (`avm2/away3d_advanced_shallow_water_demo`, `avm2/bitmapdata_drawwithquality` low). Fixed, and all five runs were repeated, the last time on `874af067`.

## 2. The build option

`SWF_EDGE_SWITCH` (default on, `0` = off) adds `-DHIGH_SCAN=2` for every file, the generated C included, and links `edge_switch.js` with `--pre-js`.

- **Scripts:** `build_test.sh` (wasm with `--graphics`), `build_wasm_avm2.sh`, `build_graphics_host.sh`, `wasm_wrappers/bundle/build.sh`, `tools/browser-test/child_probe/build_child_probe.sh`.
- **Off is not byte-equal to an older master's wasm** (98 bytes smaller in the probe).
- **Incremental builds** (`build_wasm_avm2.sh`, the bundle) keep the last setting in their object folder and compile everything again when it changes. Checked with the bundle: 45 files, then 0, then 45 after switching off. The first build after this lands is a full one.
- **Guests:** `deploy_wasm_demo.sh` writes `host/edges.json` beside the host, and `pipeline_graphics.js` compiles the guest with the defines in it. No file means a host from before, and no define. A loaded movie's C is compiled in one call with its parent's.
- **The recompiler's host had no outlines of the movie.** They are in the guest, so "Accurate" would have changed only shapes drawn by script. The guest now hands its tables over (`get_scan_tables`, `setScanTables`, `guest_loader.js`); in "fast" they are ignored. An old guest on a new host, or the reverse, still runs.

## 3. The switch on the page

`edge_switch.js` chooses in this order: `?edges=fast` or `?edges=accurate`, the last choice (`localStorage`), `EDGES_DEFAULT`. It sets `ENV.SWF_HIGH_SCAN` in `preRun`, so before the runtime starts. A page shows the control where it has an empty element with the id `swf-edges`.

- **It is on** `index_template_graphics.html`, `runner_template.html` and `swf_bridge_game_page.html` (`game.html` of the AVM2 deploy).
- **The redirect pages** that `deploy_wasm_avm2.sh` and `build_test.sh` write now pass `edges=` on.
- **The recompiler page itself has no control,** because a reload would lose the dropped SWF. `?edges=` and the last choice count there.

Checked in Chromium with software rendering, function only:

| Check | Result |
|---|---|
| Nothing given; an unknown value in the address | Default; ignored |
| Choose Accurate | Page reloads, Accurate, kept for the next visit |
| `?edges=fast` after that | Fast; the kept choice stays |
| Choose while `?edges=` is in the address | The address changes too |
| No `localStorage` | Works; the choice goes into the address |
| `EDGES_DEFAULT` changed to `accurate` | Accurate without a choice |
| `SWF_EDGE_SWITCH=0` | No control, `?edges=` does nothing |

Pictures read back from the canvas, against the fixture's Flash recording (pixels that differ, largest difference):

| Page and fixture | Without the switch | "fast" | "accurate" |
|---|---|---|---|
| Probe page, `avm1_mask_edges_high` | 4,570, 113 | the same bytes | 3,407, 16 |
| Probe page, `avm1_child_shapes_high`, last frame | 3,652, 143 | the same bytes | 94, 16 |
| Recompiler, `avm1_mask_edges_high` | 4,578, 129 | the same bytes | 3,337, **1** |
| Recompiler, `avm1_morph_masks_high` | 1,231, 85 | the same bytes | 21, 41 |
| Recompiler, `avm2_mask_edges_high` | 11,553, 255 | the same bytes | 5,130, 29 |

- "Without the switch" is this tree with `SWF_EDGE_SWITCH=0`, because master did not link when these were made. An older master that did (`d914961c`, before the merges) gave the same bytes for the two recompiler `mask_edges` rows.
- The two probe rows are from the final tree and against its recording. The three recompiler rows are from `68ca0b42`; their hosts were built again on the final tree and link, but were not run again. `874af067` replaced the recording of `avm1_mask_edges_high` and changed edges by the root's version.
- 16 on `avm1_mask_edges_high` is the graded build's own difference there, on master too.
- "Accurate" is not all of what the graded build does: `HIGH_SCENE` and `EXACT_BLEND` stay off.
- The AVM2 page of `build_wasm_avm2.sh` ran as `game.html` with both values and gave two different pictures. That was before the last merges, and it was not compared with a recording: that script does not build child movies.
- The guests were compiled with emsdk's clang and the page's arguments, not with the page's own compiler, which is downloaded from the network.
- **For the next person:** in headless Chromium the device is lost at the first frame unless the flags of `webgpu_headless_smoke.py --gl=vulkan` are given. With them a fast loop still swamps the software renderer, on master too.

## 4. Movies at LOW, and movies that change `_quality`

- **A browser build has one stage quality, fixed when it is built: HIGH.** `_quality = "LOW"` or `stage.quality` changes what the property returns and how `BitmapData.draw()` paints, not the stage. So the stage of such a movie is drawn at HIGH as today, and the switch changes its edges like any other's.
- **`BitmapData.draw()` at LOW:** "accurate" uses Flash's whole-pixel scan, "fast" today's raster.
- **A LOW build** (`MSAA_SAMPLES=1`, which no browser script makes) ignores the switch, `BitmapData.draw()` included.
- To make the switch do nothing at LOW, the stage would first have to be drawn at LOW in a browser. That is new work. This is from reading the code: I ran no LOW movie in the browser, and did not measure which setting is nearer to Flash for one.

## Tests

Before = clean `874af067`, after = this patch, same box. Picture = largest difference and channels off against the expected PNG.

| `regression/` test | Trace, before / after | Picture, before | Picture, after |
|---|---|---|---|
| `avm1_mask_edges_high` | pass / pass | pass, 16, 314 | pass, 16, 314 |
| `avm1_child_shapes_high` | pass / pass | pass, 16, 38 | pass, 16, 38 |
| `avm1_morph_masks_high` | pass / pass | pass, 41, 60 | pass, 41, 60 |
| `avm2_mask_edges_high` | pass / pass | pass, 29, 1,945 | pass, 29, 1,945 |
| `avm1_draw_text` | pass / pass | pass, 0, 0 | pass, 0, 0 |
| `avm2_text_high` | pass / pass | pass, 46, 1,974 | pass, 46, 1,974 |
| `avm2_minified_bitmap_high` | pass / pass | pass, 11, 27,203 | pass, 11, 27,203 |
| `avm2_turned_masks_low` | pass / pass | pass, 207, 15 | pass, 207, 15 |
| `avm2_turned_vary_low` | pass / pass | pass, 207, 574 | pass, 207, 574 |

- **Render canary, 388 tests** (214 of them from the regression suite, which is my regression-suite check): 387 pass their trace before and after. `regression/avm2_gradient_focal_steps` fails its trace on both sides.
- **No-graphics:** the first seven of the table pass before and after (on `0d31a7b9`; not repeated on `874af067`). The rest of the corpus was not run in that mode.
- **CI's two link commands** (`trace_swf_4 wasm`, `graphics/three_boxes wasm --graphics`): both exit 0. The graphics one was run again on the final tree.

## EXPECTED-FLIP LEDGER

- **Trace:** none.
- **Pixels:** none, in graphics and no-graphics.

## Not finished, and how to finish it

1. **The control on the gallery's `demo.html`** (AVM1 demos and the AVM2 `index.html` end there). Add `<span id="swf-edges"></span>` next to its canvas in `docs2/demo.html`. The script fills it. Until then `demo.html?test=...&edges=accurate` works: I ran it with a scratch copy.
2. **The recompiler's own compile step with `edges.json`** was not run in the page (its clang comes from the network). `tools/browser-test/live_recompiler_run.py` does that on the maintainer's machine after `deploy_wasm_demo.sh`.
3. **Real games and a real GPU:** the coordinator's timing.

## New unclaimed leads

1. "Accurate" takes 28 MB more GPU memory and about 61 MB more heap, nearly all for 2,097,152 dynamic vertices. A buffer that grows would remove most of it.
2. The recompiler could offer the control if the dropped SWF were kept over the reload.

## LOCAL ORACLE REQUESTS

None.

## Functions touched

- `stroke_snap.h`: `edge_scan_on` (new), `lowq_raw_add`.
- `render_webgpu.c`: `create_shader`, buffer and layout creation, `scan_tables_init`, `morph_scan_find`, `hqs_on`, `draw_scan_on`, `hqs_flush`, `render_webgpu_draw_shape`, the `HQS_*` and `HQM_*` macros.
- `tag.c`: `lowq_glyph_tables`, `LOWQ_STATIC_GLYPH`, `cab_snap_in_place`, `cab_snap_world`, `cab_snap_root_leaf`, `tf_high_glyphs`; in `render_webgpu.c` also `draw_scan_on`.
- `action.c`: `bd1_tsnap`, the text and drawing arms of `rasterizeMovieClipToBitmap`, the raw path loop.
- `avm2_display.c`, `avm2_bitmap.c`, `avm2_cpu_raster.c`: the places in the table.
- `generated_data.h` (`GuestScanTables`), `host_main_graphics.c`, `guest_main_graphics.c`.

**Merge note:** in `render_webgpu.c` the `HQM_*` macros conflicted with landing `3d0c42ea`; `HQM_TAKE` is kept as it is there.
