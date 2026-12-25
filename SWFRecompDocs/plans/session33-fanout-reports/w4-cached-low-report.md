# w4-cached-low: cached clips, groups and masks that are bitmaps

**Final. Patch: `w4-cached-low.patch` beside this file, against `origin/master` `3974aed1`. Upstream mirror `406411b2570d`.**
"Captures" are the four Flash answers in `wave-4-captures/cached_low/`.

## Verdicts

1. **A stroke-only mask at LOW: landed.** Flash's LOW picture of the 16 kinds of mask: 13,997 channels off before, **21** now (7 px).
   The cached mask of a turned object at LOW came with `w1-clip-masks`, which is merged.
2. **`group_alpha_cab` and its AVM2 twin: exact** (19,200 off before). The two captures `cached_groups_{low,high}`, 11 kinds of cached clip, are exact too (102,500 and 111,500 off before).
3. **`cache_as_bitmap/masks` 1 to 6: nothing changed here.** The master I started from had 3 to 5 px left per picture, each one sixteenth off (the brief says 68 to 416 channels). What is left belongs to `hqs_*`.
4. **AVM1 `draw()` with a colorTransform: exact**, for a bitmap and for a clip: 86 of 86 lines. AVM1's integers are not AVM2's. ALPHA and ERASE came with `w3-draw-text`.
5. **A cached sprite on the AVM1 root: landed.** The timeline's cached sprites were right already; a script's `cacheAsBitmap` never reached the renderer. The trace is exact.
   The picture still lacks the `opaqueBackground` of clips a script made.

**One rule goes further than the task:** Flash cuts whatever a colour transform gives to a whole level, cached or not. We rounded. It improves eight more pictures (ledger).

## New files

`ruffle-tests/tests/swfs/regression/`: `avm2_mask_edges_low/`, `cached_groups_low/`, `cached_groups_high/`, `avm1_script_cached_low/`, `avm1_draw_colortransform/`, `_lib/cached_low.py` (writes the last four).
Every golden is a Flash Player 32 capture (Linux).

Limits changed: `group_alpha_cab` and `avm2_group_alpha_cab`, tolerance 2 -> 0. Lines added to `regression/README.md` and `render_canary_tests.txt`; the patch holds both.

## The rules, and the capture that proves each

- **A mask that is only a stroke hides everything.** `pre-launch-oracles/high_masks/low.lnx.png`, cell 14.
- **A colour transform's result is cut:** 255 * 128 >> 8 = 127. `cached_groups_*`, cells 0, 5 and 6 (cell 0 is not cached). In the shader: `CXFORM_OUT`, graded builds only.
- **A cached clip is painted into a transparent bitmap of its own, and that is laid over the stage once.** `cached_groups_*` and `group_alpha_cab`.
  - Children keep the clip's transform. Paint is stored as `c * (a + 1) >> 8`; every step over what is below is `s + (d * (256 - a) >> 8)`.
  - It holds without any transform (cell 3), and a LAYER that is cached as well behaves as the cached clip (cell 9), not as a group.
  - At HIGH the blend unit rounds, so translucent paint in a layer goes through a shader that reads a copy of the layer (`hqo_*`), as LOW does.
- **AVM1 `draw()` with a colorTransform** (`avm1_draw_colortransform.lnx.txt`):
  - multipliers are cut to 1/256 (AVM2 rounds them), and a clear pixel stays clear, whatever the alpha offset;
  - an alpha multiplier alone scales the stored levels, `p * m >> 8`;
  - anything else goes through the plain colour, `p * 255 / a`, then `(c * m >> 8) + offset`, then `c * (a + 1) >> 8`. All cut.
- **A script's `cacheAsBitmap` is an accessor** (`avm1_script_cached_low.lnx.txt`): true while there is a filter, and neither it nor `filters` shows up in `for..in`.
- **What a script caches is one band at LOW** (the same picture). Placed, attached and drawn clips, and clips below them.

## Before and after

Same box, `--mode=graphics`. Channels off / over 2 / largest error against the golden. "Before" is clean `3974aed1`.

| test | golden | before | after |
|---|---|---|---|
| `regression/group_alpha_cab` | Flash, HIGH | 19,200 / 0 / 2 | **0** |
| `regression/avm2_group_alpha_cab` | Flash, HIGH | 19,200 / 0 / 2 | **0** |
| `regression/cached_groups_low` (new) | Flash | 102,500 / 2,500 / 63 | **0** |
| `regression/cached_groups_high` (new) | Flash | 111,500 / 2,500 / 63 | **0** |
| `regression/avm2_mask_edges_low` (new) | Flash | 13,997 / 7,091 / 255 | **21 / 21 / 223** |
| `regression/avm1_script_cached_low` (new), picture | Flash | 22,502 / 22,502 / 255 | 22,478 / 22,478 / 255 |
| the same, trace | Flash | fails | **passes** |
| `regression/avm1_draw_colortransform` (new), trace | Flash | fails | **passes** |
| `visual/cache_as_bitmap/masks` 1 to 7 | Flash, HIGH | 8, 7, 6, 8, 6, 1, 0 off; largest 16 | the same pictures |
| `regression/cached_disc_low` | Flash | 0 | 0 |

## Checks

- **Render canary, whole list plus my rows:** 342 tests on both legs, 386 pictures. 370 identical, 16 moved, all named in the ledger. **No test lost its pass.**
  It ran before the last edit (six lines in `action.c`: `draw()`'s triangle path cuts too, which only no-graphics uses). After it I ran 13 rows again, the headline ones among them: all pass.
- **Trace rows:** 77 tests around `draw()`, `cacheAsBitmap`, attached and drawn clips, in both modes, both legs. None lost. The two new trace rows gain.
  In no-graphics `avm1_draw_colortransform` needed that last edit; it passes in both modes now.
- **One failure I did not explain:** `avm1_draw_text` failed once in graphics while its no-graphics run was going in the same folder. Without that it passed four times out of four, 0 off.
- **Real-time builds:** `render_webgpu.c` passes a syntax check with the graded switches off, at 1 and 4 samples. `tag.c`, `action.c` and `avm2_display.c` compile with the browser arms;
  that build does not link, nor does master's. **No browser was run.** The stroke-only mask and the script's `cacheAsBitmap` act there too; the other picture rules are for graded builds.
- **Cost:** every cached clip with children now opens a layer in graded builds. Not measured.

## EXPECTED-FLIP LEDGER

Run `categories=full`, graphics **and** no-graphics (`action.c` is shared).

**Trace, and pass/fail:** new rows, all pass: the five fixtures above. No other status changes expected.

**Pictures that move** (off / over 2 / largest):

| picture | golden | before | after |
|---|---|---|---|
| the six rows of the table above that change | Flash | | |
| `regression/avm1_placed_drawing_color` | Flash | 19,200 / 0 / 1 | **0** |
| `regression/avm2_mask_edges_high` | Flash | 11,822 / 32 / 29 | 4,970 / 32 / 29 |
| `regression/avm1_child_shapes_high` | Flash | 4,932 / 492 / 48 | 576 / 492 / 48 |
| `regression/avm1_child_shapes_low` | Flash | 5,222 / 222 / 255 | 230 / 222 / 255 |
| `regression/avm2_child_shapes_high` | Flash | 4,448 / 10 / 8 | 92 / 10 / 8 |
| `regression/avm2_child_shapes_low` | Flash | 5,051 / 45 / 255 | 53 / 45 / 255 |
| `regression/avm2_turned_layers_high` | Flash | 27,334 / 878 / 28 | 24,882 / 873 / 28 |
| `regression/avm2_turned_layers_low` | Flash | 3,028 / 68 / 208 | 428 / 68 / 208 |
| `regression/avm2_turned_masks_high` | Flash | 12,500 / 0 / 2 | 12,503 / 0 / 2 (3 worse, by one level) |
| `from_shumway/acid/acid-color-0` | **not Flash** | 252,739 / 44,659 / 255 | 266,065 / 45,268 / 255 (moves by one level) |

Pictures outside the canary list were not rendered. Expect more of them to move by one level wherever a colour transform or `alpha` is used; a move of more than one or two levels is not from this rule.

## Not finished

- **`opaqueBackground` of attached and drawn clips** paints nothing (22,426 of the 22,478 channels in `avm1_script_cached_low`). Capture: that picture, lower row. The code would call `draw_entry_opaque_background` from `render_attached_child` and its twin in `tagRerenderFrame`, and give drawn clips a box.
- **4 px at the top of each uncached disc there, 2 px of each cached one:** Flash's rows 14 and 15 differ from ours. Flash draws the uncached discs like the cached ones, so the 16 bands do not show here.
- **Cached single shapes, and cached clips that hold a blend, a filter or a mask,** open no group. The second needs nested layers.
- **The LAYER case in AVM2** follows AVM1's capture; it has none of its own.
- **3 to 5 px in `cache_as_bitmap/masks`** (e.g. picture 1 at (227,169), picture 2 at (214,51)): for whoever holds `hqs_*`.

## New unclaimed leads

1. **`hqs_cxform_alpha` reads 1 for a slot of the movie's own that lies below a noted one** (`hqs_note_cxform` fills the gap with 1.0), so a translucent transform counts as opaque in the HIGH scan. LOW's twin uses NAN. I look it up myself and did not edit `hqs_*`.
2. **A drawn clip that a script caches is not moved to whole px at HIGH,** as cached timeline clips are. No capture.
3. **`cacheAsBitmap` of a clip the timeline cached reads false** in AVM1. No capture.

## LOCAL ORACLE REQUESTS

None open. All four were answered.
