SECOND DELIVERY, replaces the patch of `af3970aa` (made against an older master; do not use that one). FINAL. Slot `w2-group-alpha`, wave 2, session 34. Base: `origin/master` `9255b79e`. Grade with **`categories=full`** (AVM2 runtime changed), graphics; no no-graphics-only code is touched.

# w2-group-alpha: children in ALPHA and ERASE with an alpha of their own; all modes in an empty LAYER; the sum after a filter

## Verdicts

1. **ALPHA and ERASE: confirmed and fixed.** Flash treats such a child as one group: its shapes are painted over each other first, its own alpha and tint count once. The wave-1 `crop_*` movies went from 6,099 (HIGH) and 5,406 (LOW) channels off to **0**, in AVM1 and AVM2.
   - Outside a LAYER the mode is not simply ignored. Flash applies it to **any bitmap the parent has of its own**: a parent in another blend mode, with a filter, or cached. Only without one is the child not drawn.
2. **INVERT in an empty LAYER: half right, and fixed.** SUBTRACT, INVERT and HARDLIGHT show the child's own colour over the clear part, but where two paints of the child overlap the mode's formula holds (black, white). The other modes already matched there. In a **cached** clip that has no blend mode the formula holds everywhere.
3. **The sum after a filter: two causes found and fixed, a third named.** See "Item 3".

Nothing in the checked rows got worse. Before the merge with `9255b79e`, 238 of 240 pictures are byte-identical to clean master, the other two became exact.

**Not done:** four gaps, under "What is still off". The browser build was not made (no emcc here); its variants were compiled and run natively, see "Browser arms".

## New files

- `ruffle-tests/tests/swfs/regression/_lib/group_alpha.py` (generator)
- 18 fixtures in `ruffle-tests/tests/swfs/regression/`, each `test.swf`, `test.toml`, `output.txt`, `output.expected.png` (= the Flash capture): `avm1_child_alpha_{low,high}`, `avm2_child_alpha_{low,high}`, `avm1_child_places_{low,high}`, `avm2_child_places_{low,high}`, `avm1_empty_layer_{low,high}`, `avm2_empty_layer_{low,high}`, `avm1_child_rest_{low,high}`, `avm2_child_rest_{low,high}`, `avm1_scripted_child_alpha_{low,high}`
- In this directory: `w2-group-alpha-report.md`, `w2-group-alpha.patch`, `w2-group-alpha/shoot_all.sh`, `w2-group-alpha/shoot_second.sh`

Changed: `render_webgpu.c`, `render_webgpu.h`, `renderer.h`, `tag.c`, `avm2_display.c`; `regression/README.md`, `render_canary_tests.txt` (9 lines at the end), `RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end), and the `test.toml` of `avm1_nested_blend_crop_{low,high}`: their allowance (264, 343) is gone because they are exact now.

## Before and after

Colour channels that differ from the Flash capture; same machine; before = clean `origin/master` at `6b6307ab`, the master of that time. The fixtures were run again after merging `9255b79e` and stay within limits equal to the "after" counts; the `crop` and `child_cuts` rows were not run again. Trace output passes in every row, before and after.

| movie | AVM1 before | AVM1 after | AVM2 before | AVM2 after |
|---|---|---|---|---|
| `crop_high` (wave 1) | 6,099 | **0** | 6,099 | **0** |
| `crop_low` (wave 1) | 5,406 | **0** | 5,406 | **0** |
| `child_alpha_high` | 42,578 | 1,072 | 33,356 | 1,072 |
| `child_alpha_low` | 38,554 | 51 | 29,491 | 51 |
| `child_places_high` | 117,738 | 20,169 | 98,553 | 15,936 |
| `child_places_low` | 103,761 | 21,950 | 80,623 | 7,554 |
| `empty_layer_high` | 35,025 | 706 | 28,501 | 706 |
| `empty_layer_low` | 32,667 | 253 | 26,829 | 253 |
| `child_rest_high` | 18,673 | 319 | 23,931 | 319 |
| `child_rest_low` | 15,826 | 289 | 20,731 | 289 |
| `child_cuts_high` (not a fixture) | 67,000 | 690 | 65,198 | 690 |
| `child_cuts_low` (not a fixture) | 60,395 | 635 | 59,159 | 635 |
| `scripted_child_alpha_high` | 12,602 | 9,958 | – | – |
| `scripted_child_alpha_low` | 18,486 | 9,774 | – | – |
| `nested_blend_crop_high` | 343 | **0** | – | – |
| `nested_blend_crop_low` | 264 | **0** | – | – |

`child_cuts` was last measured before the final change (the filter's surroundings, item 3), which its movies, having no filter, do not reach. The version 8 variants of `child_alpha_high` and `empty_layer_high` gave 1,070 and 706; they are no fixtures.

## How it works

- **One group.** The child gets a layer of its own; its alpha row is applied when that layer cuts the group (`fs_alpha`, `fs_alpha_erase`). For ALPHA the layer also records what was painted (red), so an uncovered pixel is kept, a half-covered one is cut in part, and a clip at alpha 0 still cuts. A shape placed at alpha 0 does not cut.
- **Which parents are cut:** `opens_bitmap` in `tag.c`, `avm2_cab_plain` and `avm2_cab_group` in `avm2_display.c`. A cached clip with a blended child now gets a layer; before, that child acted on the stage.
- **Two paints.** The CPU scene counts paints per sub-pixel (`scn_count`). At LOW, and wherever the scene is off, the child's draws are repeated into a stencil that counts them, and pixels with two or more are marked (`cnt_*`). This costs one extra pass, only for a child in those three modes over a copied group. A shape's fill and stroke are two paints.
- **Cached or not** is told to the renderer by `renderer_group_ground`.

## Item 3: the sum after a filter

**Fixed:**
- A filtered child inside a LAYER made the scene forget the whole stage, so every later edge was averaged. Now it forgets only the filter's surroundings (`g_ext_reach`): 4,537 channels in each `child_places_high`.
- A **cached clip with a blended child** starts a new sum as a filter does. An object that is only cached still does not.
- A LAYER that an ALPHA or ERASE child has cut is summed over the stage's colour, also after such a start; other groups start from nothing.

**Left, by one level:** 5 to 12 channels per cell where the edge of an ALPHA or ERASE child falls on a clear part of the LAYER. The values fit this rule, worked out by hand on a few pixels and not implemented: only the sub-pixels the child touched are summed over the stage's colour, and the rest of the pixel comes from the colour before the break. It needs a "touched" bit per sub-pixel in `ScnCell`.

**Repaint rectangles (lead 4):** not modelled. A rule needs, per frame, the union of the old and new bounds of every changed object, and which objects Flash then paints again. The movies here have one frame and say nothing about it; the `later_*` captures of `w1-pixel-small` are the evidence to fit. The one level inside a filtered square was not looked at.

## What is still off

| where | channels | what it is | how to finish |
|---|---|---|---|
| `child_places_*`, MULTIPLY in a LAYER | about 5,800 HIGH, 5,200 LOW | where that inner group is clear, the ALPHA or ERASE child leaves its own colour | A top-level MULTIPLY does not do this, so the rule is unknown. Needs a movie with every mode as the inner parent |
| `child_places_*`, filtered LAYER | AVM1 more than AVM2 | in AVM1 a child of a filtered LAYER goes shape by shape: a padded filter capture refuses child layers (`g_lga_block`, `filter_pad`). In AVM2 it is the blurred edge | let `begin_child_layer` work in a padded capture |
| `avm1_scripted_child_alpha_*`, middle row | 9,958 / 9,774 (unchanged) | a clip made with `createEmptyMovieClip` in a placed LAYER is painted by the pass for attached clips, outside the LAYER | paint attached clips inside their parent's group in `render_display_list` |
| gradient and text edges | 51 to 1,072 | gradient edges, mostly by 1 level; one column at the edge of a text's rectangle | small, not pursued |

## Checks

- **Fixtures:** all 18 new rows and both `avm1_nested_blend_crop_*` pass at their limits with the final build, on top of `9255b79e` (`w2-text-colour`).
- **After the merge:** 125 rows (the fixtures, the six `*_text_cxform_*` rows of `w2-text-colour`, and the rows about blending, caching, layers, text and scenes): 124 pass. The other is `visual/cache_as_bitmap/edittext_scroll`, which fails with the same count as on master before.
- **Regression sweep, before the merge:** 288 rows (181 around blending, layers, caching, crops and filters in `regression`, `visual`, `avm1`, `avm2`; 107 more `regression` rows with HIGH, filters, masks, bitmaps or drawings). 277 pass. The 11 that fail do so on clean master with the same counts: `visual/cache_as_bitmap/edittext_scroll` and `visual/filters/{bevel,bevel_full,bevel_inner,bevel_outer,blur_size_grows,drop_shadow,drop_shadow_angles,glow,glow_with_alpha_strength,glow_without_composite_source}`.
- **Byte comparison with clean master** over those 288 rows (240 have a picture): 238 identical; the other two are `avm1_nested_blend_crop_*`.
- After those sweeps only one comment in `tag.c` changed, and master was merged. The merge conflicted in two list files (`render_canary_tests.txt`, `regression/README.md`), where both sides are kept, and in no source file.
- **Canary:** `render_canary.py` itself was not run; the byte comparison above takes its place for `visual`, `avm1`, `avm2` and `regression`. `from_shumway`, `from_gnash`, `from_avmplus` and the small categories were not downloaded and are **not checked**. `from_shumway/acid/acid-mask` is the one to look at: `scn_break` names it.
- **No-graphics:** `avm1_child_rest_high` and `avm2_child_rest_high` build and pass (trace), before the merge.
- Mirrors: upstream Ruffle `406411b2570d542934b45c2adad69d8db9bf4a5f`.

## Browser arms

- `render_webgpu.c` compiles for LOW and for 4 samples with `HIGH_SCENE`/`EXACT_BLEND` at 1/1, 2/2 and 0/0, with `HIGH_SCAN=0`, and for LOW with `EXACT_BLEND=0`. That is a compile check of this file only.
- Built natively with both at 2 and run on `avm1_child_rest_high` and `avm1_empty_layer_high`: with the switches on, the first columns are as good as the graded build. After 16 exact layers in a frame (`EXACT_LAYERS_MAX`, unchanged) the rest is drawn the old way, so these crowded movies end at 56,166 and 117,093. That cap was not compared with clean master.
- **Not built:** the wasm and WebGL builds. Not measured: speed.

## EXPECTED-FLIP LEDGER

- **Trace:** no flips.
- **Pixels, new rows, all PASS:** the 18 fixtures above.
- **Pixels, pass to pass with a tighter limit:** `regression/avm1_nested_blend_crop_low`, `regression/avm1_nested_blend_crop_high`.
- **Pixels, fail to pass:** none expected.
- Any other pixel change, above all in a suite not checked here, is unexpected; please report it.

## New unclaimed leads

1. OVERLAY of a cached child at half alpha is one level too light (279 to 289 channels, `child_rest`, second row).
2. The four rows of "What is still off".
3. LOW text inside a filter that is itself in a LAYER loses glyphs in AVM1 (`avm1_child_places_low`, the filtered child's row).

## LOCAL ORACLE REQUESTS

None. Both sets arrived and are used.
