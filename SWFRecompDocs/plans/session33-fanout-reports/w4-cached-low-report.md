**SECOND DELIVERY, final.** Patch: `w4-cached-low.patch` beside this file. It holds everything of the first delivery and applies to `origin/master` `7273812f`. **It is already on master as `3d0c42ea`, with the same code as this branch;** the last sweep below finished after that. Upstream mirror `406411b2570d`.

# w4-cached-low: cached clips, groups and masks that are bitmaps

"Captures" are the four Flash answers in `wave-4-captures/cached_low/`.

## One golden to replace when this lands

**`visual/cache_as_bitmap/color_transform` needs Flash's golden, or it goes from pass to fail (tolerance 0).** Our new picture equals Flash in every channel, on Linux and on Windows (`wave-4-captures/cached_low/visual_color_transform.{lnx,win}.png`).
The upstream golden is one level off Flash in 364,500 channels, and so were we. The coordinator adds the `flash_fixes` entry; it is not in this patch.

## What the merge needed

1. **The scene (`scn_*`) owns a cached clip's layer at HIGH. `hqo_*` is gone.** The scene already blends in the same integers and averages a cached object by itself. All my HIGH rows are exact without the extra shader.
   Dropped with it: exact integers for a translucent bitmap or gradient inside a cached clip at HIGH. The GPU blends those, as it does everywhere else in the scene.
2. **The group around a cached clip stays, at HIGH too.** Without it `cached_groups_high` is 13,000 channels off: AVM1's scene averages child by child, and a cached LAYER is lost.
3. **`CXFORM_OUT` keeps a level above its alpha:** the cut is applied to master's `max(color, 1)` form. `cxform_level` is untouched. The scene's own paint (`scn_paint`) cuts the same way.
4. **`avm2_textline_cff_steps`, new on master, relied on the old rounding** (white times `f / 256`). It now names the level it wants, and its picture is master's again.

**A fault of the first delivery, found by a wider sweep and fixed:** `visual/cache_as_bitmap/scroll_rect_scaled` lost its crop (0 to 65,073 channels off).
A cached clip inside another sprite was drawn as a group before its own `scrollRect` or `setMask` was applied. Such clips open no group now. Both pictures above are new in the canary list.

## Verdicts on the five items

1. **A stroke-only mask at LOW: landed.** 13,997 channels off before, **21** now. The cached mask of a turned object came with `w1-clip-masks`.
2. **`group_alpha_cab`: exact in both VMs,** and so are the captures `cached_groups_{low,high}` (11 kinds of cached clip).
3. **`cache_as_bitmap/masks` 1 to 6: nothing changed here.** Master has 1 to 8 channels off per picture.
4. **AVM1 `draw()` with a colorTransform: exact** for a bitmap and for a clip, 86 of 86 lines, in both build modes. ALPHA and ERASE came with `w3-draw-text`.
5. **A cached sprite on the AVM1 root: landed.** A script's `cacheAsBitmap` reaches the renderer, and the trace is exact.
   **New: `opaqueBackground` of attached and drawn clips is painted.** The picture goes from 22,502 channels off to **856**.

## New files

`ruffle-tests/tests/swfs/regression/`: `avm2_mask_edges_low/`, `cached_groups_low/`, `cached_groups_high/`, `avm1_script_cached_low/`, `avm1_draw_colortransform/`, `_lib/cached_low.py` (writes the last four). Every golden is a Flash Player 32 capture (Linux).

Limits: `group_alpha_cab` and `avm2_group_alpha_cab`, tolerance 2 -> 0. None was raised. Lines added to `regression/README.md` and `render_canary_tests.txt`; the patch holds both.

## The rules, and the capture that proves each

- **A mask that is only a stroke hides everything.** `pre-launch-oracles/high_masks/low.lnx.png`, cell 14.
- **A colour transform's result is cut to a whole level:** 255 * 128 >> 8 = 127, cached or not. `cached_groups_*`, cells 0, 5 and 6. Graded builds only.
- **A cached clip is painted into a transparent bitmap of its own, and that is laid over the stage once.** `cached_groups_*`, `group_alpha_cab`.
  - Children keep the clip's transform. Paint is stored as `c * (a + 1) >> 8`; every step is `s + (d * (256 - a) >> 8)`.
  - It holds without a transform (cell 3). A LAYER that is cached as well behaves as the cached clip (cell 9).
- **AVM1 `draw()` with a colorTransform** (`avm1_draw_colortransform.lnx.txt`):
  - multipliers are cut to 1/256 (AVM2 rounds them); a clear pixel stays clear;
  - an alpha multiplier alone scales the stored levels, `p * m >> 8`;
  - anything else goes through the plain colour, `p * 255 / a`, then `(c * m >> 8) + offset`, then `c * (a + 1) >> 8`. All cut.
- **A script's `cacheAsBitmap` is an accessor** (`avm1_script_cached_low.lnx.txt`): true while there is a filter; neither it nor `filters` shows up in `for..in`.
- **The `opaqueBackground` of a script's clip** covers floor(min) to ceil(max) px of its box, at the clip's own whole-pixel place, cached or not (`avm1_script_cached_low.png`, lower row).

## Before and after

Same box, `--mode=graphics`, clean master against the patch. Channels off / over 2 / largest error.

| test | golden | before | after |
|---|---|---|---|
| `regression/group_alpha_cab` | Flash, HIGH | 3,200 / 0 / 1 | **0** |
| `regression/avm2_group_alpha_cab` | Flash, HIGH | 0 | 0 |
| `regression/cached_groups_low` (new) | Flash | 102,500 / 2,500 / 63 | **0** |
| `regression/cached_groups_high` (new) | Flash | 16,500 / 2,500 / 63 | **0** |
| `regression/avm2_mask_edges_low` (new) | Flash | 13,997 / 7,091 / 255 | **21 / 21 / 223** |
| `regression/avm1_script_cached_low` (new), picture | Flash | 22,502 / 22,502 / 255 | **856 / 856 / 255** |
| the same, trace | Flash | fails | **passes** |
| `regression/avm1_draw_colortransform` (new), trace | Flash | fails | **passes** |
| `visual/cache_as_bitmap/masks` 1 to 7 | Flash, HIGH | 8, 7, 6, 8, 6, 1, 0 off | the same pictures |
| `regression/cached_disc_low` | Flash | 0 | 0 |

## EXPECTED-FLIP LEDGER

Run `categories=full`, graphics **and** no-graphics (`action.c` is shared).

**Trace:** the five new rows pass. No other change expected.

**Pictures, pass/fail:** the five new rows pass; `group_alpha_cab` passes at its new tolerance of 0; **`visual/cache_as_bitmap/color_transform` passes only with Flash's golden** (see the top).

**Pictures that move, besides the table above.** All by one level.

| picture | golden | before | after |
|---|---|---|---|
| `visual/cache_as_bitmap/color_transform` | near Flash | 0 | 364,500 (**0 off Flash's captures**) |
| `visual/cache_as_bitmap/cab_mask_transform` | Flash | 73 | **0** |
| `visual/edittext/edittext_selection_color`, 8 `flash.*` | upstream, per player | 1,056 to 3,042 | 60 to 84 |
| the same, `air.focused_7` | upstream, per player | 4,014 | 192 |
| `regression/avm1_child_shapes_low` | Flash | 5,222 | 230 |
| `regression/avm2_child_shapes_low` | Flash | 5,051 | 53 |
| `regression/avm2_turned_layers_low` | Flash | 3,028 | 428 |
| `from_shumway/flash_geom_ColorTransform` | Flash within tolerance 1 | 0 | 2,400, still passes. Flash itself is off this golden in as many pixels (1,200) |
| `from_shumway/acid/acid-color-0` | **not Flash** | 252,737 | 266,056; against Flash's capture 56,340 -> **22,908**. Fails before and after |
| `from_shumway/acid/acid`, pictures 01 to 18 | **not Flash** | 4,238 to 4,326 | 256 fewer each, also against Flash's captures (01, 09 and 18 compared) |
| `from_shumway/acid/acid-gradient-2` | **not Flash** | 456 | 244 |

The rows the coordinator named (`acid-mask`, `acid-shapes`, `acid-video`, `acid-child`, `text_curved_mask_high`, `avm2_layer_group_*`, `avm2_child_shapes_high`, `avm*_translucent_bitmap_*`, `avm*_invisible_paint_*`, `cache_as_bitmap/edittext_selection`) are identical to master.

## Checks

- **Sweep 1**, on master `8db0a63b`: 453 tests on both legs. It is the canary list, the scene's rows, all of `cache_as_bitmap`, and the 63 other image tests whose SWF uses a colour transform or alpha. It found the lost crop.
- **Sweep 2**, on `d914961c` with that fault fixed: 249 tests on both legs, every row that moved in sweep 1 among them. Only what the ledger names moved, and `avm2_textline_cff_steps`, which is fixed since.
- **Sweep 3**, on the delivered tree (`7273812f`): 192 tests on both legs, every row that moved before, the filters, the text fields and the scene's rows among them. **Only what the ledger names moved.** The before and after numbers in this report are from it, or equal to it.
- **Trace rows:** 94 around `draw()`, `cacheAsBitmap`, attached and drawn clips, in both modes, both legs, on `d914961c`. 88 pass before, 90 after; the two new rows gain and none is lost. 19 of them ran again on the delivered tree, with the same result.
- **Not run:** 23 of the listed tests are not downloaded on this box (`fonts/*`, `stage3d/*`, `from_gnash/misc-*`, `import_assets/*`, `swf/define_shape_style_count/*`). `cache_as_bitmap/oversize` and `avm2_gradient_focal_steps` give no picture on either leg.
  193 image tests that use neither a colour transform nor alpha were left out.
- **Crop and mask probe** (ten cells: cached clips under masks, `scrollRect` and `setMask`, on the root and nested, LOW and HIGH): equal to master. The first delivery's code fails it by 11,600 channels.
- **Real-time builds:** `render_webgpu.c`, `tag.c` and `avm2_display.c` pass a syntax check with the graded switches off. **No browser was run.** The stroke-only mask, the script's `cacheAsBitmap` and `opaqueBackground` act there too.
- **Cost:** a cached clip with children opens a layer in graded builds. Not measured.

## Not finished

- **`opaqueBackground` of a drawn clip is one column and one row too large** (402 px in `avm1_script_cached_low`): Flash paints 10 to 109 where an attached clip of the same box gets 10 to 110. One capture at whole pixels does not say why; a drawing with fractional bounds would.
- **4 px at the top of each uncached disc there, 2 px of each cached one:** Flash draws the uncached discs like the cached ones.
- **Cached clips with a blend, a filter, a mask or a crop of their own** open no group.
- **3 to 5 px in `cache_as_bitmap/masks`:** for whoever holds `hqs_*`.

## New unclaimed leads

1. **A nested clip with a blend mode and its own `scrollRect` or `setMask` probably loses the crop.** It takes the same early way out of the display-list loop that broke `scroll_rect_scaled`. Read in the code, not run.
2. **`hqs_cxform_alpha` reads 1 for a slot of the movie's own that lies below a noted one,** so a translucent transform can count as opaque in the HIGH scan.
3. **`cacheAsBitmap` of a clip the timeline cached reads false** in AVM1. No capture.

## LOCAL ORACLE REQUESTS

None open. `color_transform` on Windows was asked for and answered.
