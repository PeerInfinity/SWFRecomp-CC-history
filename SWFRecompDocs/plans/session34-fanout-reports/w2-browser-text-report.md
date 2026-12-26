# w2-browser-text — browser builds: text 1 px low, and still pictures computed every frame (session 34, wave 2)

**SECOND DELIVERY.** The first one did not apply after `w2-group-alpha` had landed. This one is merged with it and with `w2-browser-input` (master `38475b7f`) and checked again; it replaces the first.

## Verdicts

1. **Text and shapes: DONE, exact and not slower.** With `?scene=1&blend=1`, a browser build (`HIGH_SCAN=2`) now gives the same bytes as the graded way of scanning in all 488 pictures of the canary (426 tests). Before, 36 of 437 were not equal (`w1-browser-exact-report.md`). `avm1_text_zones_static` goes from 9,661 px that differ from Flash (9,479 by more than 3 levels) to 56 and 0.
   With both switches off (today's default) 38 of 488 pictures change: 32 come closer to their golden. Six (`cache_as_bitmap/masks` 01 to 05 by up to 5 px, `acid-filter-2` by 138 px of at most 3 levels) go away from it, and there the browser build now shows **exactly what the graded build shows**; it was closer to Flash by luck.
   Moving shapes and text cost 1 to 3 % fewer instructions than before; under a root of version 13 or more moving shapes cost 7 % more (limit in the brief: a tenth).
2. **Still scenes with `?scene=1`: DONE.** A scene in which nothing changes costs what it costs with the scene off: `scan_static_20` 21.2 → 0.2 M instructions a frame (off: 0.2), `exact_static_blend_50` 133.2 → 4.3 (off: 4.0). If one shape moves above a still ground: 133.6 → 7.6. If it moves below everything: 134.8 → 106.3.
   **Can it be the default?** Standing cost is no longer a reason against it. What remains is a scene where most things move: `exact_blend_50` 14.5 → 124 M (with the scene off → on), `exact_translucent_300` 27 → 158 M, `scan_moving_300` 28.5 → 88 M, about 3 to 9 times the CPU work of the scene off, and up to 0.56 M vertices a frame. I left it off.
3. **`cm_unfold`: DONE.** With `?blend=1` at most 16 colour matrices a frame run as filter passes; the rest are folded as without the switch. `exact_matrix_50`: 151 → 49 passes, 4.5 → 1.6 M instructions.
4. **Graded builds: the whole render canary is byte-equal (441 tests, 504 pictures, no trace or status change).** No graded row should move.

**New files:** none in the source. Beside this report: `w2-browser-text/` (movie generators, measuring scripts, the full table).
**Changed:** `render_webgpu.c`, `tag.c` (item 3 only), `swf.h` (two fields for item 3). No new define. The recompiler, `verify_output.py` and `render_canary_tests.txt` are untouched. The file `stroke_snap.h` needed no change.

## 1. The frame of the scan

Flash's scan depends on a translation only through whole quarter px, with halves rounded to even. The browser build scanned each shape around its own corner, so a half could land on an odd quarter where the stage has an even one, and "advanced" glyphs, which round to whole px, went to the other px: the lines that stood 1 px low.

- **The frame is now a whole number of px of the stage.** Four quarters keep even and odd as they are, so every tie falls as in the graded scan. The key holds the shape's linear part and its quarter-px phase (4 × 4 cases); a shape that moves finds its picture again when it is back on the same phase, as before.
- **"Advanced" glyphs** are placed on the stage and the frame is taken off afterwards. Their key also holds whether the px is even or odd.
- **The old key rounded the place to 1/1024 px**, which made ties of its own. Gone.
- **Roots of version 13 or more** add up curves in single precision at the place on the stage. The sum is the same at another place while the curve stays between the same two powers of two; across one, it is not. The picture's place is therefore part of its name there. This is the one case where exact and fast do not go together. In `scan_moving_300_v13` 82 of 300 shapes a frame would need a new picture for that reason alone, on top of about 100 scans. So while more than 16 shapes a frame need a new picture, one that moves uses the picture from its last place for up to three frames, a few sub-pixels off on its curves (16 levels on single edge px). Lighter movies, and whatever stands, are exact. No canary picture is touched by it.
- **The store of scanned shapes lost pictures**: two shapes of one frame could drive each other out, so a still `exact_static_blend_50` scanned 8 shapes every frame. Each key now has two places. That alone is why `exact_static_blend_50` and `exact_cached_50` halve with everything off.

### Reuse and cost with both switches off

| Movie | Found again, before | after | over 60 frames, before | after | M instr. before | after |
|---|--:|--:|--:|--:|--:|--:|
| `scan_moving_300` | 68.3 % | 69.4 % | 66.2 % | 67.0 % | 29.4 | 28.5 |
| `scan_text_20` | 22.3 % | 24.1 % | 24.2 % | 28.5 % | 15.1 | 14.9 |
| `scan_gradient_300` | 68.3 % | 69.4 % | 66.2 % | 67.0 % | 29.6 | 28.7 |
| `scan_advanced_20` (own: "advanced" text) | 9.1 % | 14.5 % | 1.8 % | 5.8 % | 29.8 | 29.1 |
| `scan_moving_300_v13` | 68.3 % | 66.4 % | 66.2 % | 64.5 % | 27.6 | 29.6 |
| `scan_gradient_300_v13` | | | | | 27.8 | 29.8 |
| `scan_text_20_v13` | 22.3 % | 24.1 % | 24.2 % | 28.5 % | 14.7 | 14.6 |
| `scan_static_20` | 100 % | 100 % | 100 % | 100 % | 0.2 | 0.2 |

### Headline rows

Pixels that differ from the golden / by more than 3 levels; clean master `9255b79e` → this patch on it, same box. (On the delivered tree the pictures with both on, and the graded ones, are byte-equal to the graded scan of master, see Checks.)

| Test | Browser, both off | Browser, both on | Graded |
|---|--:|--:|--:|
| `regression/avm1_text_zones_static` | 9661 / 9479 → 56 / 0 | 9661 / 9479 → 56 / 0 | 56 / 0 → 56 / 0 |
| `regression/avm2_text_zones` | 2055 / 1210 → 834 / 0 | 2055 / 1210 → 834 / 0 | 834 / 0 → 834 / 0 |
| `regression/avm1_curve_steps_v13_high` | 88 / 88 → 0 / 0 | 88 / 88 → 0 / 0 | 0 / 0 → 0 / 0 |
| `regression/avm2_textline_normal_high` | 1519 / 474 → 1474 / 429 | the same | 1474 / 429 → 1474 / 429 |
| `regression/avm2_advanced_text` | 1070 / 207 → 1059 / 196 | the same | 1059 / 196 → 1059 / 196 |

(The brief's 14,114 and 4,708 for `avm1_text_zones_static` were measured on an earlier master; I did not look for what changed them since.)

### The pictures that change with both switches off

Pixels that differ from the golden / by more than 3 levels. Every tie that moved is in this list; nothing else changed in 488 pictures, and no trace changed.

| Picture | Before | After |
|---|--:|--:|
| `regression/avm1_text_zones_static/output` | 9661 / 9479 | 56 / 0 |
| `regression/avm2_text_zones/output` | 2055 / 1210 | 834 / 0 |
| `from_shumway/acid/acid-shapes/output` | 530 / 484 | 251 / 212 |
| `regression/avm1_curve_steps_v13_high/output` | 88 / 88 | 0 / 0 |
| `regression/avm2_textline_normal_high/output` | 1519 / 474 | 1474 / 429 |
| `regression/avm2_text_high/output` | 497 / 37 | 464 / 3 |
| `regression/avm2_cubic_split/output` | 46 / 46 | 22 / 22 |
| `regression/avm2_thick_curve_paint/output` | 238 / 238 | 215 / 215 |
| `from_shumway/acid/acid-small/output.05` | 3509 / 3400 | 3490 / 3382 |
| `regression/avm2_curve_split/output` | 30 / 30 | 12 / 12 |
| `regression/avm2_tight_quadratics/output` | 33 / 33 | 14 / 14 |
| `from_shumway/acid/acid-blend-2/output.15` | 19573 / 504 | 19570 / 490 |
| `from_shumway/acid/acid-blend-2/output.40` | 32074 / 4515 | 32072 / 4513 |
| `regression/avm2_thick_stroke_paint/output` | 12 / 12 | 0 / 0 |
| `from_shumway/acid/acid-blend-2/output.10` | 10340 / 395 | 10338 / 385 |
| `regression/avm2_advanced_text/output` | 1070 / 207 | 1059 / 196 |
| `from_shumway/acid/acid-scale/output` | 51 / 47 | 41 / 37 |
| `import_assets/avm1_imports_avm1/output` | 97 / 10 | 87 / 0 |
| `from_shumway/acid/acid-blend-2/output.20` | 20199 / 686 | 20199 / 679 |
| `from_shumway/acid/acid-blend-2/output.26` | 23497 / 792 | 23496 / 788 |
| `regression/avm2_layer_group_alpha_high/output` | 22428 / 170 | 22428 / 161 |
| `visual/cache_as_bitmap/masks/output.01` | 3 / 3 | 5 / 5 |
| `visual/cache_as_bitmap/masks/output.03` | 3 / 3 | 4 / 4 |
| `avm2/displayobject_getbounds_shape/output` | 20 / 20 | 15 / 15 |
| `from_shumway/acid/acid-small/output.01` | 3372 / 3276 | 3367 / 3271 |
| `visual/cache_as_bitmap/masks/output.04` | 0 / 0 | 5 / 5 |
| `visual/cache_as_bitmap/masks/output.05` | 0 / 0 | 5 / 5 |
| `visual/cache_as_bitmap/masks/output.02` | 1 / 1 | 5 / 5 |
| `from_shumway/acid/acid-morph/output` | 43 / 3 | 40 / 0 |
| `from_shumway/acid/acid-clip/output` | 265 / 106 | 259 / 104 |
| `from_shumway/timeline/timeline_loop/output.06` | 2 / 2 | 0 / 0 |
| `from_shumway/timeline/timeline_loop/output.11` | 2 / 2 | 0 / 0 |
| `from_shumway/timeline/timeline_loop/output.15` | 2 / 2 | 0 / 0 |
| `from_shumway/timeline/timeline_loop/output.16` | 2 / 2 | 0 / 0 |
| `regression/avm2_child_shapes_high/output` | 1538 / 6 | 1536 / 4 |
| `visual/simple_shapes/strokes/scale/output` | 2 / 2 | 0 / 0 |
| `from_shumway/acid/acid-filter-2/output` | 0 / 0 | 138 / 0 |
| `regression/avm2_turned_text/output` | 7263 / 241 | 7263 / 240 |

## 2. The scene keeps its events

Everything that changes the scene, or asks it something, is now an event: what it depends on (the scanned record's name, place, paints, masks, scissor, blend mode), and what came of it (rectangles, a copy, an answer). The last frame's events stay. While this frame's are the same, one after another, the old results are given out and nothing is computed. At the first one that differs, the targets are brought back to where they stood before it, from a stored state if that is worth having, and the rest is computed.

- **Exact by construction, and tested:** `SWF_SCENE_KEEP=0` computes every frame anew. 17 movies, 5 frames each, 85 pictures: equal with and without. The 22 canary tests that used to differ: 33 pictures, equal as well. The whole canary with the scene on (488 pictures) is equal to the graded scan with the events in use.
- **Graded builds never reuse** (`HIGH_SCENE=1`): they take the same path but compute every frame.
- **Memory** (resident, native process): `exact_one_moves_above` 54.6 → 59.6 MB, `exact_blend_50` 56.9 → 59.8, the others within 0.2 MB.
- What is drawn is unchanged: same rectangles, so vertices and draws stay as they were. With partial upload a still scene uploads 0 KB.
- **Merged with `w2-group-alpha`**, which had landed in the same functions. What its code reads from outside (an open cached group, whether the last layer was one, `ground_cached()`, the blend mode of the next layer, a filter's reach) is now an input of the events, and its paint counts and cuts are part of the stored targets.
- **For whoever edits the scene next:** the bodies are now in `scn_compute` and the `scn_*_now` functions. Anything new they read from outside the targets must go into `ScnIn`, and any new field of `ScnTarget` into `scn_copy_box`. Otherwise a still scene misses its change. `SWF_SCENE_KEEP=0` against `1` shows such a mistake.

### Cost, same table as in `w1-browser-exact-report.md`

Instructions a frame in millions, Dawn's null backend, partial upload on. "→" marks a counter that changed. "Fast" uses none of this code and was not measured again. All 17 movies: `w2-browser-text/table.md`.

| Movie | Setting | M instr. before | after | | Draws | Vertices | KB written | Passes | Copies | k px copied |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `exact_translucent_300` | off | 28.0 | 27.3 | -3 % | 300 | 7342 | 685 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | scene | 168.7 | 157.6 | -7 % | 301 | 560335 | 2126 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | blend | 28.0 | 27.3 | -3 % | 300 | 7342 | 685 | 1 | 0.0 | 0.0 |
| `exact_translucent_300` | both | 168.7 | 157.6 | -7 % | 301 | 560335 | 2126 | 1 | 0.0 | 0.0 |
| `exact_blend_50` | off | 15.5 | 14.4 | -7 % | 170 | 3701 | 249 | 101 | 17.0 | 203.3 |
| `exact_blend_50` | scene | 139.9 | 113.3 | -19 % | 221 | 498488 | 1457 | 101 | 0.0 | 0.0 |
| `exact_blend_50` | blend | 15.7 | 14.7 | -6 % | 170 | 3701 | 249 | 101 | 50.0 | 408.9 |
| `exact_blend_50` | both | 140.0 | 113.3 | -19 % | 221 | 498488 | 1457 | 101 | 0.0 | 0.0 |
| `exact_blend_grad_50` | off | 15.5 | 14.5 | -6 % | 170 | 4385 | 246 | 101 | 17.0 | 203.3 |
| `exact_blend_grad_50` | scene | 118.7 | 97.4 | -18 % | 262 | 256409 | 903 | 101 | 15.7 | 184.1 |
| `exact_blend_grad_50` | blend | 15.7 | 14.7 | -6 % | 170 | 4385 | 246 | 101 | 50.0 | 408.9 |
| `exact_blend_grad_50` | both | 119.2 | 97.9 | -18 % | 262 | 256409 | 903 | 101 | 47.0 | 379.7 → 379.9 |
| `exact_static_blend_50` | off | 9.1 | 4.0 | -56 % | 170 | 3702 | 0 | 101 | 17.0 | 113.5 |
| `exact_static_blend_50` | scene | 133.2 | 4.3 | -97 % | 221 | 504348 | 0 | 101 | 0.0 | 0.0 |
| `exact_static_blend_50` | blend | 9.3 | 4.2 | -55 % | 170 | 3702 | 0 | 101 | 50.0 | 319.8 → 320.1 |
| `exact_static_blend_50` | both | 133.2 | 4.3 | -97 % | 221 | 504348 | 0 | 101 | 0.0 | 0.0 |
| `exact_cached_50` | off | 24.6 | 11.3 | -54 % | 120 | 3397 | 246 | 1 | 0.0 | 0.0 |
| `exact_cached_50` | scene | 92.8 | 58.8 | -37 % | 121 | 179783 | 705 | 1 | 0.0 | 0.0 |
| `exact_cached_50` | blend | 25.7 | 12.4 | -52 % | 136 | 3493 | 246 | 33 | 16.0 | 130.5 → 130.6 |
| `exact_cached_50` | both | 92.8 | 58.8 | -37 % | 121 | 179783 | 705 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | off | 29.4 | 28.5 | -3 % | 300 | 5293 | 674 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | scene | 91.0 | 85.9 | -6 % | 301 | 124868 | 986 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | blend | 29.4 | 28.5 | -3 % | 300 | 5293 | 674 | 1 | 0.0 | 0.0 |
| `scan_moving_300` | both | 91.0 | 85.9 | -6 % | 301 | 124868 | 986 | 1 | 0.0 | 0.0 |
| `scan_text_20` | off | 15.1 | 14.9 | -1 % | 20 | 2419 | 191 | 1 | 0.0 | 0.0 |
| `scan_text_20` | scene | 25.5 | 24.6 | -4 % | 21 | 14917 | 224 | 1 | 0.0 | 0.0 |
| `scan_text_20` | blend | 15.1 | 14.9 | -1 % | 20 | 2419 | 191 | 1 | 0.0 | 0.0 |
| `scan_text_20` | both | 25.5 | 24.6 | -4 % | 21 | 14917 | 224 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | off | 29.6 | 28.7 | -3 % | 300 | 7850 | 743 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | scene | 83.7 | 78.7 | -6 % | 444 | 13746 | 758 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | blend | 29.6 | 28.7 | -3 % | 300 | 7850 | 743 | 1 | 0.0 | 0.0 |
| `scan_gradient_300` | both | 83.7 | 78.7 | -6 % | 444 | 13746 | 758 | 1 | 0.0 | 0.0 |
| `scan_static_20` | off | 0.2 | 0.2 | +0 % | 20 | 1302 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | scene | 21.2 | 0.2 | -99 % | 21 | 29718 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | blend | 0.2 | 0.2 | +0 % | 20 | 1302 | 0 | 1 | 0.0 | 0.0 |
| `scan_static_20` | both | 21.2 | 0.2 | -99 % | 21 | 29718 | 0 | 1 | 0.0 | 0.0 |
| `exact_one_moves_above` | off | 9.2 | 4.1 | -55 % | 171 | 3725 | 8 | 101 | 17.0 | 113.5 |
| `exact_one_moves_above` | scene | 133.6 | 7.6 | -94 % | 222 | 505873 | 32 | 101 | 0.0 | 0.0 |
| `exact_one_moves_above` | blend | 9.4 | 4.3 | -54 % | 171 | 3725 | 8 | 101 | 50.0 | 319.8 → 320.1 |
| `exact_one_moves_above` | both | 133.6 | 7.6 | -94 % | 222 | 505873 | 32 | 101 | 0.0 | 0.0 |
| `exact_one_moves_below` | off | 9.4 | 4.3 | -54 % | 171 | 3725 | 193 | 101 | 17.0 | 113.5 |
| `exact_one_moves_below` | scene | 134.8 | 106.3 | -21 % | 222 | 509223 | 1562 | 101 | 0.0 | 0.0 |
| `exact_one_moves_below` | blend | 9.6 | 4.5 | -53 % | 171 | 3725 | 193 | 101 | 50.0 | 319.8 → 320.1 |
| `exact_one_moves_below` | both | 134.9 | 106.3 | -21 % | 222 | 509223 | 1562 | 101 | 0.0 | 0.0 |
| `exact_matrix_50` | off | 0.3 | 0.3 | +0 % | 50 | 828 | 0 | 1 | 0.0 | 0.0 |
| `exact_matrix_50` | scene | 11.5 | 0.3 | -97 % | 51 | 23424 | 0 | 1 | 0.0 | 0.0 |
| `exact_matrix_50` | blend | 4.5 | 1.6 | -64 % | 150 → 82 | 1428 → 1020 | 0 | 151 → 49 | 51.0 → 16.0 | 486.2 → 58.2 |
| `exact_matrix_50` | both | 29.8 | 1.8 | -94 % | 200 → 100 | 64008 → 57870 | 0 | 151 → 50 | 51.0 → 17.0 | 486.2 → 317.7 |

The table was measured on `6b6307ab`. On master `670c0037`, whose scene costs more by itself, six of the movies again (clean master → delivered tree):

| Movie | Both off | Both on |
|---|--:|--:|
| `scan_moving_300` | 29.4 → 28.5 | 92.6 → 87.5 |
| `scan_text_20` | 15.1 → 14.9 | 25.7 → 24.8 |
| `scan_static_20` | 0.2 → 0.2 | 21.7 → 0.2 |
| `exact_blend_50` | 15.5 → 14.5 | 153.2 → 123.6 |
| `exact_static_blend_50` | 9.1 → 4.0 | 146.5 → 4.3 |
| `exact_one_moves_above` | 9.3 → 4.2 | 147.0 → 7.6 |

## 3. Colour matrices

`cm_unfold` still turns a folded matrix into a filter pass at placement. Once a frame, before anything is composed, `cm_choose` goes over the list and the clips in it: the first 16 stay passes, the others get their folded transform back. Clips attached by script are not gone over, so matrices inside those stay unbounded.

## Checks

| Check | Result |
|---|---|
| Graded build, whole render canary, master `670c0037` against the merged patch | 504 of 504 pictures identical, 441 tests, trace and picture status the same |
| Regression suite: the 267 `regression/` tests in that canary | all as on master; `avm2_gradient_focal_steps` is red in both, on purpose |
| Browser defines, both on, against clean master scanned the graded way (`SWF_HIGH_SCAN=1`), `670c0037`, 98 tests with text, curves, layers and blend modes, the 20 new fixtures of `w2-group-alpha` among them | 119 of 119 equal |
| The same, whole canary, patch on `6b6307ab` | 488 of 488 pictures equal, 426 traces equal |
| The same 98 tests with the kept events and without (`SWF_SCENE_KEEP=0`) | 119 of 119 equal |
| Browser defines, both off, before against after, whole canary, `6b6307ab` | 38 of 488 pictures change (list above), 426 traces equal |
| The same on `670c0037`, 98 tests | those 38 and two of the new fixtures, both closer to their golden: `avm1_child_alpha_high` (more than 3 levels off: 537 → 524 px) and `avm1_empty_layer_high` (44,959 → 44,941). 10 go from fail to pass, none from pass to fail |
| **Delivered tree (master `38475b7f` merged), 30 headline tests** | graded: 47 of 47 identical to master; browser defines, both on: 47 of 47 equal to the graded scan |
| Browser build links (`three_boxes`, emscripten 5.0.0) | yes, on the delivered tree. Size on `670c0037`: 2,868,570 → 2,880,644 bytes (gzip 957,740 → 963,205) |
| Pages of `avm1_text_zones_static` (switches off) and `exact_one_moves_above` (off and on) in headless Chromium, an earlier state of this patch | run 9 s without a trap or an error; **the canvas stays black here on clean master as well**, so no browser picture was checked |

The browser defines were run natively (`-DHIGH_SCAN=2 -DHIGH_SCENE=2 -DEXACT_BLEND=2`). Linking found one mistake that native builds cannot see (a function inside a native-only `#if`); it is fixed. The whole regression suite was not run, by the rule against full suites. The no-graphics mode was not run: none of its files is touched.

The first cost table, the reuse rates and the 85 pictures of section 2 are from `6b6307ab`, before the last source edit there (the limit of 16 new pictures). After that edit the instructions of all 17 movies were counted again with both off and both on, and came out the same.

## EXPECTED-FLIP LEDGER

- Trace: none. Pixel: none. Any row that moves is a defect of this patch.
- `mode=graphics`, `categories=all` is enough; no AVM2 runtime or recompiler code is touched.

## Not finished

- **A picture from a real browser.** Mechanism: open `three_boxes` or any game page with `?scene=1&blend=1` on a machine with a GPU, and the same with `ENV.SWF_SCENE_KEEP='0'`; they must look the same.
- **Real frame times.** The movies `exact_static_blend_50`, `exact_one_moves_above` and `exact_blend_50` are the three to time before anyone turns the scene on by default.
- **A mover at the bottom of the list** still costs nearly the full scene, because everything above it is computed again. Limiting that to the px the mover touches is the next step.

## New unclaimed leads

- `exact_static_blend_50` with the scene on draws half a million vertices each frame though nothing changes. Keeping the finished target and drawing it as one picture would remove that.
- The store of scanned shapes has 4,096 places whatever the movie; I did not look at movies with more shapes than that.

## LOCAL ORACLE REQUESTS

None.
