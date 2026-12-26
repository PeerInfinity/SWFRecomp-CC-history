FINAL. Slot `w3-scene-merge`, wave 3, session 34. Base: `origin/master` `519b70dc`. Grade with graphics, `categories=all`; no no-graphics-only code is touched.

# w3-scene-merge: exact browser pixels and still scenes, on the master that has cut groups

## Verdicts

1. **`w2-browser-text` is joined with `w2-group-alpha`: DONE.** Graded builds do not change: the whole render canary is byte-equal to clean `519b70dc` (526 pictures, 464 traces).
2. **Browser builds with both switches on give the graded picture**, except in 8 rows. In all 8, clean master with the same defines gives the same picture, byte for byte. Six of them open more than the 16 exact layers a frame that a browser build allows; the other two come from another shortcut of the browser build (section 2).
3. **A still scene misses no change.** 900 of 900 pictures are the same with `SWF_SCENE_KEEP=0` and without: the 17 bench movies, 44 movies in which only one thing changes from frame to frame, and 40 random ones.
4. **New: a mover below a still scene costs only the pixels it touches.** `exact_one_moves_below` with both switches on: 148.2 M instructions a frame on clean master, 116.6 with the merge alone, **14.3** now (4.3 with the switches off). `SWF_SCENE_PART=0` turns it off.
5. **The switches should still be off by default.** Scenes in which most things move still cost 3 to 9 times as much with them: `exact_blend_50` is 127.5 M against 14.5 with the switches off, `scan_moving_300` 86.7 against 28.6. No frame time was measured on a GPU here.

**New files:** none in the source, no new fixture. Beside this report: `w3-scene-merge/` (`mkchange.py`, `mkrandom.py`: the movies; `build4.py`, `keep.py`, `run.py`, `cmp.py`, `cg.py`, `prof.py`: building, running, comparing, counting).
**Changed:** `render_webgpu.c` (the scene), `tag.c` (`cm_choose`) and `swf.h` (two fields), the last two as in `w2-browser-text`. `verify_output.py`, `render_canary_tests.txt` and the recompiler are untouched. Master's `w3-script-clips`, `w3-text-edges` and `w2-browser-input` merged without a conflict; the lines of the patch are the same before and after.

**This patch replaces `w2-browser-text.patch`.** Do not apply both.

## 1. How the two were joined

- group-alpha's edits sit in the functions that compute (`scn_*_now`, `scn_compute`). The functions of the same names that the renderer calls only write down what was asked (`ScnIn`) and look whether last frame asked the same.
- What group-alpha reads is now part of that note: the layer's mode, the count of open cached clips, "the next layer is a cached clip's", "near" and "last cached", and the filter's reach box. `scn_mark_layer` is gone; it was the same as mode 11.
- `scn_last_pad` is written by the scene itself, so it is stored as a result and put back.
- The paint numbers only grow and never decide anything by their value, so they are no input. The per-pixel paint counts, `count` and `cut` are saved, copied and restored with the rest of a layer.
- The cached clip's mark belongs to the walk now, not to the layer, because a kept layer may be used under another walk.

### The mover below a still scene

When a frame's list differs from the last one in one place, the scene finds the pixels that the changed objects touch, before and after, runs the list again only there, and keeps the rest. It gives up and computes in full when it cannot be sure: more than a third of the stage touched, a cached object of its own appears or goes, a filter whose reach leaves the region, or too little left to save. After giving up it waits 8 frames or more before it tries again.

The random movies found one mistake in it (a cached object that goes away ends a sum outside its own pixels; 1,088 px in one picture). It is fixed, and all movies were run again afterwards.

## 2. Pixels

### Rows with both switches on that are not the graded picture

Same px on clean master with the browser defines, all 8.

| Row | px that differ from graded | more than 3 levels | Reason (tested by lifting each limit) |
|---|--:|--:|---|
| `avm2_empty_layer_high` | 44,985 | 42,751 | more than 16 exact layers a frame |
| `avm1_empty_layer_low` | 42,317 | 40,468 | the same; 1,990 px of it because a blended child inside a group gets no layer of its own (`tag.c` `lga_entry_groups`, `EXACT_BLEND == 1`) |
| `avm1_child_rest_low` | 19,739 | 19,070 | more than 16 |
| `avm2_child_rest_high` | 17,808 | 16,942 | more than 16 |
| `cached_groups_low` | 1,000 | 0 | more than 16 (1 level) |
| `cached_groups_high` | 6,500 | 0 | 1,000 px more than 16; the rest: the scene averages cached clips itself (`render_webgpu_cab_group`), 1 level |
| `group_alpha_cab` | 1,600 | 0 | the same averaging, 1 level |
| `avm1_script_clips_groups_high` | 157 | 117 | the same shortcut; see "New unclaimed leads" |

I left the limits as they are: they are there for speed.

### Headline rows against their golden (px that differ / by more than 3 levels), same box

"Graded" is what CI sees. The first block is on `519b70dc`, the second on `38475b7f`.

| Row | graded, master | graded, patch | both on, master | both on, patch | both off, master | both off, patch |
|---|---|---|---|---|---|---|
| `avm1_text_zones_static` | 56 / 0 | 56 / 0 | 56 / 0 | 56 / 0 | 56 / 0 | 56 / 0 |
| `avm2_text_zones` | 834 / 0 | 834 / 0 | 1203 / 363 | 834 / 0 | 1203 / 363 | 834 / 0 |
| `avm1_curve_steps_v13_high` | 0 / 0 | 0 / 0 | 88 / 88 | 0 / 0 | 88 / 88 | 0 / 0 |
| `avm1_nested_blend_crop_low` | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 6922 / 6554 | 6922 / 6554 |
| `avm1_nested_blend_crop_high` | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 9656 / 7620 | 9656 / 7620 |
| `avm1_child_alpha_low` | 19 / 13 | 19 / 13 | 19 / 13 | 19 / 13 | 29178 / 13 | 29178 / 13 |
| `avm1_child_alpha_high` | 543 / 109 | 543 / 109 | 569 / 129 | 543 / 109 | 34656 / 537 | 34656 / 524 |
| `avm2_child_alpha_high` | 543 / 109 | 543 / 109 | 543 / 109 | 543 / 109 | 34656 / 524 | 34656 / 524 |
| `avm1_child_places_low` | 4541 / 3486 | 4541 / 3486 | 4541 / 3486 | 4541 / 3486 | 34827 / 9693 | 34827 / 9693 |
| `avm2_child_places_high` | 9161 / 2300 | 9161 / 2300 | 9161 / 2300 | 9161 / 2300 | 45653 / 9483 | 45653 / 9483 |
| `avm1_empty_layer_low` | 210 / 20 | 210 / 20 | 42527 / 40488 | 42527 / 40488 | 53811 / 44358 | 53811 / 44358 |
| `avm2_empty_layer_high` | 542 / 0 | 542 / 0 | 45364 / 42751 | 45364 / 42751 | 57112 / 46273 | 57112 / 46273 |
| `avm1_child_rest_low` | 197 / 0 | 197 / 0 | 19936 / 19070 | 19936 / 19070 | 23110 / 19622 | 23110 / 19622 |
| `avm2_child_rest_high` | 229 / 0 | 229 / 0 | 18037 / 16942 | 18037 / 16942 | 24549 / 19422 | 24549 / 19422 |
| `avm1_script_clips_groups_high` | 3263 / 54 | 3263 / 54 | 3419 / 171 | 3419 / 171 | 19384 / 1160 | 19384 / 1160 |
| `avm2_textline_normal_high` | 1474 / 429 | 1474 / 429 | 1519 / 474 | 1474 / 429 | 1519 / 474 | 1474 / 429 |
| `avm2_advanced_text` | 1059 / 196 | 1059 / 196 | 1070 / 207 | 1059 / 196 | 1070 / 207 | 1059 / 196 |
| `cached_groups_high` | 0 / 0 | 0 / 0 | 6500 / 0 | 6500 / 0 | 72500 / 0 | 72500 / 0 |
| `cached_groups_low` | 0 / 0 | 0 / 0 | 1000 / 0 | 1000 / 0 | 72500 / 0 | 72500 / 0 |
| `group_alpha_cab` | 0 / 0 | 0 / 0 | 1600 / 0 | 1600 / 0 | 8800 / 0 | 8800 / 0 |

`avm1_text_zones_static` was the worst browser row (9,661 / 9,479 with both off on `38475b7f`). Master's text clip has fixed it since; on `519b70dc` it is right with and without this patch.

### Both switches off: what changes against clean master

39 of 503 pictures (on `38475b7f`); 441 traces are the same. 33 come closer to their golden, 6 go away from it, and those 6 now show what the graded build shows. On `519b70dc` I ran the 41 rows named below: `avm2_text_zones`, `avm1_curve_steps_v13_high` and `avm1_child_alpha_high` change, `avm1_text_zones_static` no longer does.

| Picture | px changed | > 3 levels | px off the golden, before → after (any / > 3) |
|---|--:|--:|---|
| `avm1_text_zones_static` | 9615 | 9479 | 9661/9479 → 56/0 |
| `avm2_text_zones` | 1230 | 1210 | 2055/1210 → 834/0 |
| `acid/acid-shapes` | 287 | 280 | 530/484 → 251/212 |
| `avm1_curve_steps_v13_high` | 88 | 88 | 88/88 → 0/0 |
| `avm2_textline_normal_high` | 45 | 45 | 1519/474 → 1474/429 |
| `avm2_text_high` | 34 | 34 | 497/37 → 464/3 |
| `avm2_cubic_split` | 24 | 24 | 46/46 → 22/22 |
| `avm2_thick_curve_paint` | 23 | 23 | 238/238 → 215/215 |
| `acid/acid-small.05` | 22 | 22 | 3509/3400 → 3490/3382 |
| `avm1_child_alpha_high` | 26 | 21 | 34656/537 → 34656/524 |
| `avm2_curve_split` | 19 | 19 | 30/30 → 12/12 |
| `avm2_tight_quadratics` | 19 | 19 | 33/33 → 14/14 |
| `acid/acid-blend-2.15` | 17 | 17 | 19573/504 → 19570/490 |
| `acid/acid-blend-2.40` | 13 | 12 | 32074/4515 → 32072/4513 |
| `avm2_thick_stroke_paint` | 12 | 12 | 12/12 → 0/0 |
| `acid/acid-blend-2.10` | 11 | 11 | 10340/395 → 10338/385 |
| `avm2_advanced_text` | 11 | 11 | 1070/207 → 1059/196 |
| `acid/acid-scale` | 10 | 10 | 51/47 → 41/37 |
| `avm1_imports_avm1` | 10 | 10 | 97/10 → 87/0 |
| `acid/acid-blend-2.20` | 9 | 9 | 20199/686 → 20199/679 |
| `acid/acid-blend-2.26` | 9 | 9 | 23497/792 → 23496/788 |
| `avm2_layer_group_alpha_high` | 9 | 8 | 22428/170 → 22428/161 |
| `cache_as_bitmap/masks.01` | 8 | 8 | 3/3 → 5/5 |
| `cache_as_bitmap/masks.03` | 7 | 7 | 3/3 → 4/4 |
| `displayobject_getbounds_shape` | 5 | 5 | 20/20 → 15/15 |
| `acid/acid-small.01` | 5 | 5 | 3372/3276 → 3367/3271 |
| `cache_as_bitmap/masks.04` | 5 | 5 | 0/0 → 5/5 |
| `cache_as_bitmap/masks.05` | 5 | 5 | 0/0 → 5/5 |
| `cache_as_bitmap/masks.02` | 4 | 4 | 1/1 → 5/5 |
| `acid/acid-morph` | 3 | 3 | 43/3 → 40/0 |
| `acid/acid-clip` | 6 | 2 | 265/106 → 259/104 |
| `timeline/timeline_loop.06` | 2 | 2 | 2/2 → 0/0 |
| `timeline/timeline_loop.11` | 2 | 2 | 2/2 → 0/0 |
| `timeline/timeline_loop.15` | 2 | 2 | 2/2 → 0/0 |
| `timeline/timeline_loop.16` | 2 | 2 | 2/2 → 0/0 |
| `avm2_child_shapes_high` | 2 | 2 | 1538/6 → 1536/4 |
| `simple_shapes/strokes/scale` | 2 | 2 | 2/2 → 0/0 |
| `acid/acid-filter-2` | 138 | 0 | 0/0 → 138/0 |
| `avm2_turned_text` | 4 | 0 | 7263/241 → 7263/240 |

## 3. Cost

Million instructions a frame, frames 5 to 16, no GPU work. "Merge" is without the mover below.

| Movie | master, off | patch, off | master, both on | merge, both on | patch, both on |
|---|--:|--:|--:|--:|--:|
| `exact_static_blend_50` | 9.1 | 4.0 | 146.5 | 4.3 | 4.3 |
| `exact_blend_50` | 15.5 | 14.5 | 153.2 | 123.5 | 127.5 |
| `scan_moving_300` | 29.4 | 28.6 | 92.6 | not run | 86.7 |
| `scan_static_20` | 0.2 | 0.2 | 21.6 | 0.2 | 0.2 |
| `exact_one_moves_above` | 9.3 | 4.2 | 147.0 | 7.6 | 7.6 |
| `exact_one_moves_below` | 9.4 | 4.3 | 148.2 | 116.6 | 14.3 |

- With both on, `exact_blend_50` costs about a tenth more after the merge than `w2-browser-text` reported on its own (113 M).
- Trying the mover's way and giving up costs `exact_blend_50` 3 %.
- `exact_one_moves_below` still uploads about 1.4 MB and draws 515,000 vertices a frame: the picture is computed in part but handed over whole. That is the next thing to save.

## Checks

| Check | Result |
|---|---|
| Graded build, whole render canary, clean `38475b7f` against that master with this patch | 503 of 503 pictures and 441 of 441 traces the same (441 tests; the list had 452 lines) |
| The same on `519b70dc` | 526 of 526 pictures and 464 of 464 traces the same (464 tests; the list has 475 lines) |
| Regression suite: the `regression/` tests of that canary | part of the two lines above; all the same as master |
| Browser defines, both on, against the graded build | `38475b7f`: 496 of 503 equal; `519b70dc`, the 23 new rows and the 18 of `w2-group-alpha` and text: 36 of 41. The rest are the 8 rows above |
| `SWF_SCENE_KEEP=0` against on, and against `SWF_SCENE_PART=2` (use the mover's way wherever possible) | 17 bench movies: 68 of 68 pictures both times; 44 one-change movies: 352 of 352 both times; 40 random movies: 480 of 480 both times |
| Compile check of `render_webgpu.c` with the scene and exact blending 0, 1 and 2, and LOW | no error or warning |
| Browser link of `three_boxes` (emscripten 5.0.0) on `519b70dc` | yes; 2,903,812 → 2,924,341 bytes (gzip 966,449 → 975,274) |

What changes in the 44 movies, one at a time: the alpha of an ALPHA or an ERASE child, its tint, its mode, the parent's mode, the parent's `cacheAsBitmap`, a glow's strength, and pairs with cached parents and children. In six of them (`cab_layer`, `cab_plain`, `cab_invert`, each in AVM1 and AVM2) all 8 frames look the same, so those six prove little.

Limits of the checks:
- Browser defines were run natively on a software GPU. No picture from a real browser and no frame time was taken.
- The one-change, random and bench movies were run on `7d621d88` (master `38475b7f`), not again on `519b70dc`: the patch's lines are the same there and master's change does not touch the scene.
- The whole browser canary (on and off) is from `38475b7f` too.
- `three_boxes/test.swf` was written by a small script with the shape records of its generator, because `swfmill` is not on this box.
- The whole regression suite and no-graphics mode were not run (rule against full suites; none of their files is touched).

## EXPECTED-FLIP LEDGER

- Trace: none. Pixel: none. Any row that moves is a defect of this patch.

## Not finished

- **Frame times on a real GPU.** N fell from 92 to 57 frames a second with both on. Mechanism: the coordinator's GPU box, N with `?scene=1&blend=1`, once as delivered and once with `ENV.SWF_SCENE_PART='0'`. N will gain only if few things move at once.
- **A real browser picture** with both on, with `ENV.SWF_SCENE_KEEP='0'` and without: they must be the same.
- **Handing over only the changed rows of the picture** (the 1.4 MB above). Mechanism: `scn_set` knows the touched box; the vertices outside it could stay in their buffer. Rounding the uploads was tried: it saved a third there and cost a sixth in `exact_blend_50`, so it is not in.

## New unclaimed leads

- **`avm1_script_clips_groups_high`, browser, both switches on:** clips made by a script inside a cached holder come out with wrong edges (117 px, up to 185 levels). Graded is right. The cause lies in the path of made clips and `render_webgpu_cab_group`, which leaves cached clips to the scene; the scene is probably not told that such a clip is cached (not proven). Without that shortcut the row is exact.
- **More than 16 exact layers a frame** is what separates the browser from the graded picture in 6 of the 8 rows. With both switches on the scene does the blending itself at HIGH, so the limit may not save anything there. Worth measuring before anyone raises it.
- Matrices inside clips attached by script are still not counted by `cm_choose`.

## LOCAL ORACLE REQUESTS

None.
