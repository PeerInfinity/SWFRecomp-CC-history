# w3-script-clips: clips made by scripts, painted in their holder's group; looks of button records

**Status: final.** Slot `w3-script-clips`, wave 3, session 34. *Before* is clean `origin/master` `38475b7f`; the branch is merged with it. Grade with **`categories=full`** (the recompiler's emission and AVM2 changed) and **both modes** (`BitmapData.draw` runs in both).

**New files in the patch:** the fixtures `ruffle-tests/tests/swfs/regression/` `avm1_script_clips_{groups,looks,draw}_{low,high}`, `avm1_button_looks_{low,high}`, `avm2_button_looks_{low,high}` (4 files each) and `regression/_lib/script_clips.py`, which makes them.
Not in the patch, on the branch: this report, `w3-script-clips/shoot_all.sh`, `w3-script-clips/browser_arms_picture.py`, `w3-script-clips/count_frame.py`.

## Verdicts

1. **Clips made by a script in a placed clip: GO.** They are now painted at their depth, inside the group of the clip that holds them. At LOW all three movies equal Flash within 2 levels (`draw` exactly); before, 45,000 to 63,000 channels were off by more. `avm1_scripted_child_alpha_{low,high}` are exact, from 9,774 and 9,958.
2. **Button records: GO, in AVM1 and AVM2.** Both ignored the blend mode and the filters of a record. All four movies now equal Flash within 3 levels, from 76,000 to 77,000 channels off.
3. **A filter and a blend mode on the same object: GO** (found on the way; not in the task). The blend mode was lost for MULTIPLY and most others, on any object, not only on records.
4. **OVERLAY of a cached child at half alpha: explained, not fixed.** See "What is left".
5. **Speed, 1,600 attached clips without a group:** draws, passes and uploads are the same. CPU instructions are the same in the CI build (+0.04 %) and **0.75 % higher in the browser arms** (about 53 per clip). With all 1,600 in one placed clip the browser arms take 7 % more.
6. **Nothing else moved** in 187 existing rows, nor in 20 rows painted through the browser arms.

## Before and after

Channels that differ from Flash Player 32 by more than 2 levels / largest difference, on one box. "All" counts every channel that is not equal; it is the limit in `test.toml`.

| test | before | after | after, all |
|---|---|---|---|
| `avm1_script_clips_groups_low` | 50,085 / 215 | 0 / 2 | 8,229 |
| `avm1_script_clips_groups_high` | 51,926 / 215 | 144 / 42 | 4,696 |
| `avm1_script_clips_looks_low` | 45,273 / 203 | 0 / 1 | 242 |
| `avm1_script_clips_looks_high` | 46,516 / 203 | 0 / 1 | 1,100 |
| `avm1_script_clips_draw_low` | 62,570 / 215 | 0 / 0 | 0 |
| `avm1_script_clips_draw_high` | 63,425 / 215 | 1,709 / 45 | 19,363 |
| `avm1_button_looks_low` | 75,948 / 220 | 0 / 2 | 3,816 |
| `avm1_button_looks_high` | 77,225 / 220 | 2 / 3 | 12,038 |
| `avm2_button_looks_low` | 75,948 / 220 | 0 / 2 | 3,524 |
| `avm2_button_looks_high` | 77,223 / 220 | 2 / 3 | 11,809 |
| `avm1_scripted_child_alpha_low` | 9,774 / 190 | 0 / 0 | 0 |
| `avm1_scripted_child_alpha_high` | 9,958 / 190 | 0 / 0 | 0 |

The trace of every row passes before and after.

**Browser arms**, compiled natively (see "Checks"), same measure:

| test | before | after |
|---|---|---|
| `avm1_script_clips_groups_low` | 73,850 / 215 | 0 / 2 |
| `avm1_script_clips_looks_low` | 33,455 / 190 | 0 / 1 |
| `avm1_script_clips_draw_low` | 62,570 / 215 | 0 / 0 |
| `avm1_button_looks_low` | not run | 0 / 2 |
| `avm1_script_clips_looks_high` | 35,465 / 190 | 3,603 / 60 |

The rest of the last row is edges: the browser build does not have the HIGH edge scan of the CI build.

## What was wrong, and the repair

**1. Made clips** (`tag.c`). A clip from `createEmptyMovieClip` stands in no display list, and in browser builds neither does an attached clip in a placed one. One pass painted them all after the timeline. So a made clip was outside its holder's LAYER, blend mode, filter, cache, mask and `scrollRect`; it covered higher placed children and later siblings of its holder; and in `_root` it covered placed clips above it.

- `units_build` decides once a frame, before anything is composed, who paints each such clip: the root loop, or the walk of the list of its nearest placed ancestor. `render_display_list` and the root loops then paint them between their entries, by depth (`made_draw`, `units_draw_root`).
- While they are painted, their matrix and colour start from what the holder is drawn with.
- `avm1_mc_owns_entry` found the entry of a created clip by name, so a clip could get the mask or crop of another clip of that name. Created clips no longer match by name.
- An attached bitmap is premultiplied, but its colour transform was applied as if it were not.
- A mask now takes shapes alone, and also the clips made inside a created masker.

`BitmapData.draw` (`action.c`) left out the colour of placed clips, attached bitmaps, `setMask`, blend modes and LAYER below the clip it paints. It has them now.

**2. Button records.** `swf.cpp` and `abc_timeline.cpp` skipped both fields. They now go through: AVM1 by `tagSetRecordLook` and the filter-list calls that PlaceObject3 uses, AVM2 in `Avm2ButtonRecordData`. A button without either field gets the same C as before in AVM1.

**3. Filter and blend mode.** The blend layer was closed to filtered objects. It opens first now, and the filter nests in it (`filter_blended`; the same in `avm2_display.c`).

## Speed

callgrind and a renderer that only counts; average of ticks 5 to 25 (last row: 5 to 15), movies of session 33's `w1-frame-loop-gen.py` (`attach`, 1,600).

| build, movie | instructions before | after | draws / passes / matrix uploads, both |
|---|---|---|---|
| CI graphics, `attach` | 5,008,163 | 5,010,180 | no paint on ticks without a capture |
| browser arms, `attach` | 11,326,581 | 11,411,330 | 1,601 / 1 / 1,601 |
| browser arms, the same in one placed clip | 11,896,593 | 12,758,530 | 1,601 / 1 / 1,601 |

The 7 % is the sorting of the clips by holder and depth. The two `attach` rows were measured just before the last source change, which only concerns clips in a placed holder; the last row is after it.

## Checks

| check | rows | result |
|---|---|---|
| `render_canary.py` against clean master, graphics: every image row of the corpus with AVM1 made clips, `attachBitmap`, `setMask` or a button (120), and rows for `BitmapData.draw`, filters, blend modes, buttons and gnash depths (67) | 187 | two pictures differ, both meant: `avm1_scripted_child_alpha_{low,high}`; no status changes |
| Final tree, against their limits: rows that hold a filter and a blend mode, turned AVM2 layers | 8 | pass, none over its old limit |
| No-graphics: six of the new rows and eight `BitmapData.draw` or button rows | 14 | pass (`ButtonPropertiesTest` is `ruffle_matched`, as in graphics on clean master) |
| Browser arms, clean master against the patch: every `regression/` image row that attaches or duplicates clips | 20 | all pictures equal |
| AddressSanitizer, graphics, leak reports off: `avm1_script_clips_{groups,looks,draw}_low` | 3 | clean, pictures equal |

- The sweep is larger than 40 rows because every AVM1 movie with made clips takes a new path.
- It ran before two later changes: the fixtures' files, and one that skips an identity colour for clips in a placed holder. The new rows were run again after that one, in both arms.
- `avm1_button_looks_low` also ran under AddressSanitizer with leak reports on: only the leaks at exit that the runtime always has.

**Browser arms changed:** `tag.c` (the interleave of attached clips in `tagShowFrame` is gone, the segments replace it). **No Emscripten build was made.** Instead all of the runtime but the renderer was compiled natively without `OFFSCREEN_RENDER` and painted through Dawn (`w3-script-clips/browser_arms_picture.py`). That runs the browser's `#else` arms, not its frame timing, input or WebGPU.

## EXPECTED-FLIP LEDGER

| axis | rows |
|---|---|
| trace | none; ten new rows pass |
| pixels, existing rows | none change status. `regression/avm1_scripted_child_alpha_{low,high}` become exact, and their limits (9,774 and 9,958) are gone |
| pixels, new rows | the ten fixtures pass |

New canary rows: `avm1_script_clips_groups_{low,high}`, `avm1_script_clips_looks_low`, `avm1_script_clips_draw_low`, `avm1_button_looks_low`, `avm2_button_looks_high`.

## What is left

1. **OVERLAY of a cached child at half alpha** (289 channels, one level; `avm1_child_rest_low`, second row). In Flash the whole rectangle of the child's bitmap is blended, its clear part too, and there the formula still takes 1 off: ground 200 gives (200 * 255 - 1) / 255 = 199, as measured. This fits all differing pixels. To finish: hand the bitmap's rectangle to `render_webgpu_end_child_layer` and let the OVERLAY shader run on clear pixels inside it.
2. **`BitmapData.draw` at HIGH** (1,709 channels). Most are antialiased edges over paint in a LAYER at half alpha: Flash keeps more of the ground there. I do not know its rule. The rest are edges under `setMask`.
3. **An attached bitmap under a mask at HIGH** (144 channels, `groups_high`): the edge of the mask.
4. **`BitmapData.draw`** still ignores filters, `cacheAsBitmap` and timeline clip depths of the clips inside.

## New unclaimed leads

Read in the code, not measured:

1. An AVM2 `Bitmap` with a colour transform may have the fault that attached bitmaps had: `avm2_alloc_cx_slot` gives a transform for colours that are not premultiplied.
2. A text field inside a placed LAYER sprite is painted at the depth of its ancestor in `_root`, so outside the group.

## LOCAL ORACLE REQUESTS

none (the ten pictures asked for came and are the goldens)
