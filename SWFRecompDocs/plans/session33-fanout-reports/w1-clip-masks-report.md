SECOND DELIVERY: scrollRect in `BitmapData.draw()`, and text fields in scrolled clips

Status: **FINAL**. Base: `origin/master` `3974aed1`, which holds the first delivery and `w3-draw-text`. The patch holds only the second delivery. Both legs were measured on the same box (lavapipe).

## Verdicts

1. **AVM1 `draw()`: landed**, at LOW, MEDIUM and HIGH. The drawn clip's own `scrollRect` and those of the clips in it move and crop; a parent's does not. Equal to Flash's trace.
2. **AVM2 `draw()` did not do it at all. Landed**, the same rule, also for a `Bitmap` with its own `scrollRect`.
3. **Text fields in a scrolled clip on the stage: landed.** They were neither moved nor cropped.
4. **Lead 3 is refuted.** `blendMode`, `cacheAsBitmap` and `opaqueBackground` read back right from an attached clip, in Flash and in ours.

Rules read off the captures:

- Above LOW the scroll is rounded to the grid of the quality (1/2 or 1/4 px), then taken **up** to a whole px, as on the stage.
- Above LOW `draw()` puts **every child** on the grid of the quality. The old comment "a child's fraction stays there" was wrong; `avm*_draw_text` stay exact.
- Above LOW all that a scrolled clip holds is **one object**: each of a pixel's 16 sub-pixels takes the topmost path of any child, and the average is floored.
- A `Bitmap` in AVM2 `draw()`: a pixel centre exactly on the border of two texels takes the first, with the inverse matrix in 16.16.

**CI needed:** `graphics`, `categories=full`, `images=true` (pictures move), and a `no-graphics` leg.

## New files

In `ruffle-tests/tests/swfs/regression/`: `avm1_draw_scrollrect/`, `avm1_draw_scrollrect_edges/`, `avm2_draw_scrollrect/`, `avm1_scrollrect_text_low/`, `avm1_scrollrect_text_high/`, `avm1_attached_readback/`, `_lib/scroll_rects.py` (writes the last five).
Not in the patch: `w1-clip-masks-probes/` beside this report.

Changed: `avm2_cpu_raster.{c,h}`, `avm2_bitmap.c`, `action.c`, `tag.c`, `render_canary_tests.txt` (4 rows at the end), `regression/README.md` (4 rows).

## Before and after

Channels off / over 16 / over 64 / largest, against Flash's picture.

| regression row | master | patch |
|---|---|---|
| `avm1_draw_scrollrect_edges` | 616,209 / 604,316 / 279,231 / 255 | **2,881 / 1,338 / 682 / 255** (1,070 px) |
| `avm2_draw_scrollrect` | 676,413 / 664,093 / 302,852 / 255 | **2,991 / 1,469 / 822 / 255** (1,106 px) |
| `avm1_scrollrect_text_low` | 17,553 / 16,852 / 13,877 / 255 | **4,800 / 4,095 / 3,094 / 255** (1,600 px) |
| `avm1_scrollrect_text_high` | 22,916 / 20,386 / 14,877 / 255 | **7,001 / 4,380 / 3,103 / 255** (2,899 px) |
| `avm1_draw_scrollrect` (trace) | fails, both modes | passes, both modes |
| `avm1_attached_readback` (trace) | passes, both modes | passes, both modes |
| the 9 headline rows of the first delivery | | same channel counts in both legs |

The budgets of the four pictures are the counts above, at tolerance 0. Most of what is left in the two text rows is glyphs of a device font that this build does not have (columns 2 and 3).

## Checks

- 37 neighbour rows (54 pictures: `draw()`, drawing API, edit text, `scrollRect`) captured on both trees: **all byte-identical**, no status change.
- Graphics: 52 of 52 `draw` and scroll rows pass. No-graphics: 105 of 105 rows pass (text, `draw`, scroll).
- **Not run:** the full canary and regression suites, and a browser build. The browser arm compiles the same code, but nothing was tested there.

## EXPECTED-FLIP LEDGER (second delivery)

- New rows, all pass, trace axis: the six above. Pixel axis: the four pictures.
- No other row is expected to flip on either axis. Pictures that may move: any that `draw()` at MEDIUM or HIGH a container whose children stand on fractions off the grid, or an AVM2 `Bitmap` at exact half pixels. None of the 54 did.

## Not finished

1. **LOW, exact .5 ties** in cells scaled by 1.3 or turned by (.9, .3): 63 to 83 px a cell, a shift of one px. Flash's 16.16 matrices fall just off the tie; ours round to 1/1280 px first (`bd_tsnap`, `bd1_tsnap`). To finish: compose the matrices of `draw()` in 16.16 and drop that rounding, against these two pictures.
2. **Turned text above LOW**: 79 to 125 px a cell, nearly all one level. It is painted through a layer of its own, not as part of the one object. To finish: clip its glyph spans in `avm2_cpu_raster_glyphs` instead.
3. **The crop border above LOW**: 1 to 14 px a cell. We multiply coverages where Flash cuts sub-pixels. To finish: cut the spans in `cpu_high_add` with the crop's.
4. **A field scaled by 1.3 in a holder at (.3, .6), HIGH**: about 170 px, largest 80. Cause not found.
5. **The crop border on the stage at HIGH** (`avm1_scrollrect_text_high`, row 2): each object is cut on its own, so what lies under it shows through. That is the stencil of `render_webgpu.c`, which I was told not to edit.
6. Hit tests and `getBounds` of scrolled clips: still open from the first delivery.

## LOCAL ORACLE REQUESTS

None open.

---

The first delivery, as it was:

# w1-clip-masks: crops and masks that Flash applies and we did not

Status: **FINAL**. Measured on `origin/master` `fb871270`, merged into the branch. Both legs were rendered on the same box (lavapipe).

## Verdicts

1. **Root `scrollRect`: landed**, at LOW and HIGH, for timeline, attached and script-made clips.
   Rule found: **the scroll is a snap level of its own.** Its offset on the stage goes to a whole px (LOW: rounded, ties to even;
   HIGH: to 1/4 px, then up to the whole px), and the clip's own place snaps after it. This fits 32 of 32 cells at each quality.
2. **The 496 px of `lowq_scrollrect_crop`: gone, the row is exact.** The same rule did it; it was fitted on the root captures and this row was held out.
   **Refuted premise:** the slanted edge was not the cause.
3. **Bitmap masks of turned objects: landed at LOW; HIGH was already in from `w1-high-masks`.** I merged the two into one rule.
   My version is kept because it covers LOW and is slightly closer at HIGH (`turned_masks`: largest error 2 levels against 3).
4. **Turned `Bitmap` at LOW: landed.** Flash reads it by the nearest texel, through the flat bitmap of a turned object that ends 2 px past it. 66,234 px wrong -> 5 px.
5. **`avm2_turned_vary_low`: 509 -> 11 channels over 16** (limit was 511, now 11).
6. **Not done:** `BitmapData.draw`, hit tests and `getBounds` of scrolled clips (Flash's rule is not known; probe below), and text fields inside a scrolled clip.

**CI needed:** `graphics`, `categories=full`, `images=true` (pictures move), and a `no-graphics` leg (see "A break the no-graphics leg caught").

## New files

- `ruffle-tests/tests/swfs/regression/`: `avm1_scrollrect_root_low/`, `avm1_scrollrect_root_high/`, `avm1_scrollrect_made_clips/`,
  `avm2_turned_masks_low/`, `avm2_turned_masks_high/`, `lowq_turned_bitmap/`
- `SWFRecompDocs/plans/session33-fanout-reports/w1-clip-masks-probes/avm1_scrollrect_draw/` (probe for an oracle request; not in the patch)

Changed, not new: 7 runtime files, `render_canary_tests.txt` (6 rows, before the `w1-stage3d` block), `regression/README.md` (4 new rows, 2 edited), the budgets of 3 old fixtures.

## Before and after

Channels off / over 16 / over 64 / largest, against the golden. The trace passes in both legs unless noted.

| regression row | master | patch |
|---|---|---|
| `avm1_scrollrect_root_low` | 225,549 / 225,549 / 157,874 / 255 | **114 / 114 / 98 / 255** (38 px) |
| `avm1_scrollrect_root_high` | 239,303 / 234,279 / 159,863 / 255 | **1,470 / 70 / 0 / 64** |
| `avm1_scrollrect_made_clips` (golden is **ours**) | 245,544 / 245,544 / 172,032 / 255, trace fails | 0, trace passes |
| `avm2_turned_masks_low` | 31,776 / 22,647 / 11,661 / 207 | **15 / 13 / 8 / 207** (5 px) |
| `avm2_turned_masks_high` | 12,811 / 0 / 0 / 3 | 12,500 / 0 / 0 / 2 |
| `lowq_turned_bitmap` | 174,799 / 70,056 / 55,582 / 255 | **10 / 5 / 5 / 255** (5 px) |
| `lowq_scrollrect_crop` | 1,488 / 1,488 / 1,488 / 204 | **0** |
| `avm2_turned_vary_low` | 1,537 / 509 / 157 / 207 | **574 / 11 / 7 / 207** |
| `avm2_turned_vary_high` | 28,468 / 0 / 0 / 11 | the same picture |

Budgets are what is left, to the channel. `avm2_turned_vary_high` goes from 745 to 0 over 16: master already earned that, only the limit was stale.

What is left:
- `root_low`, 38 px: a slanted edge that crosses a row at exactly half a px. Flash rounds these up here and to even in `lowq_scrollrect_crop`, which has the same cells.
  The first picture is a direct shot of the window, the second comes from `draw()`, so I think the capture path decides, not the crop. Not proven (oracle request 1).
  A rule "up, for crops" makes this row exact and breaks 16 px of the other; I did not land it.
- `root_high`: 35 px in one cell. Cause not found.
- `lowq_turned_bitmap`, 5 px: Linux and Windows Flash differ from each other by 5 px too.

## Checks

- **Neighbours, picture and trace:** 60 tests (65 pictures) on master and patch. 64 are byte-identical; the other is `avm1_scrollrect_root_high`, a headline row that was drawn again. No trace status changed.
  They include every `scroll_rect` and `cab_mask_*` row, `masks`, `oversize/*_masks`, `shader_as_mask`, all `avm2_turned_*` rows, and 18 AVM1 rows of the canary list.
  This was before the last commit, which changes only code under `NO_GRAPHICS`.
- **Not run:** the whole canary list and the whole regression suite. CI has to grade those.
- **Final tree, 9 headline rows:** 9 of 9 pass on trace and picture in graphics mode, and 9 of 9 on trace without graphics.
- **No graphics, neighbours:** `displayobject_mask`, `displayobject_scrollrect`, `hit_test_scroll_rect`, `mouse_pick_scroll_rect`, `movieclip_state_values`, `movieclip_default_state`,
  `duplicate_movie_clip_drawing`, `mask_with_drawing`, `avm2_turned_container` pass. `movieclip_library_state_values` does not match Flash on master either (Ruffle-matched).
- **A break the no-graphics leg caught:** after the merge no AVM2 test linked without graphics, because the mask rule called a function that exists only with graphics. Fixed in the last commit.
- **Browser arm:** no browser build was made (no emsdk here). The browser takes the same code in `tag.c`; that arm compiles with `SWF_BROWSER_ARMS_TU=tag.c` but cannot be linked natively.
  The `action.c` arm runs, and three crop rows pass with it. **Script-made clips go through the browser's own interleave, so look at `avm1_scrollrect_made_clips` in a real browser.**

## How it works

- `tag.c`: `scroll_rect_enter` (moves the content, records the crop) is now shared by nested clips and both root loops (`scroll_rect_world`). `scroll_crop_push` sets the crop.
  `scroll_chain_push` does it for clips a script made, with the crops of their parents. `tag_scroll_offset_twips` holds the snap rule.
- `action.c`: `actionMCRenderMatrixTwips` replaces `actionGetMCWorldMatrixTwips` and includes the scroll. `scrollRect` of an attached clip read back `undefined`; fixed.
- `avm2_display.c`: `avm2_flat_alpha_mask` (one rule for both qualities), `avm2_mask_parent_matrix`, `avm2_mask_surface` (LOW: a filtered mask has its own bitmap); a filtered mask's alpha counts after its filters.

## EXPECTED-FLIP LEDGER

| test | trace | picture |
|---|---|---|
| `regression/avm1_scrollrect_root_low`, `_root_high`, `avm2_turned_masks_low`, `_high`, `lowq_turned_bitmap`, `avm1_scrollrect_made_clips` | new, pass | new, pass |
| `regression/lowq_scrollrect_crop` | pass | pass -> pass, picture moves (limit 1,488 -> 0) |
| `regression/avm2_turned_vary_low` | pass | pass -> pass, picture moves (limits 511 / 158 -> 11 / 7); it failed at 511 on CI before |
| `regression/avm2_turned_vary_high` | pass | pass -> pass, same picture (limit 745 -> 0) |

No upstream row is expected to flip on either axis. A row with an AVM1 clip that has a `scrollRect` on the root, or a turned `Bitmap` at LOW, may move.

## Not finished

- **`BitmapData.draw`, hit tests, `getBounds` of a scrolled AVM1 clip:** unchanged. Completed by oracle requests 2 and 3; the code would go in `scroll_chain_push` and the hit walk (`btn_attached_world_xform`, which passes `scrolled` = 0).
- **Text fields inside a scrolled clip** are neither moved nor cropped, on the root or nested. They are drawn in windows of their own; needs a capture and the crop in that path.

## New unclaimed leads

1. The gate "SWF 5 rounds up" in `lqs_add` came from a golden that is a direct window shot, so it may also be the capture path and not the version. Oracle request 1 would tell.
2. `getBounds` of an empty clip that holds a clip attached in the same frame gives 6710886.4 four times, and `hitTest` is false. Master does the same.
3. `blendMode`, `cacheAsBitmap` and `opaqueBackground` of an attached clip may read back `undefined` for the same reason `scrollRect` did (`action.c`, the prototype's placeholder wins). Not tested.
4. AVM2 `scrollRect`: whether its scroll snaps on its own as in AVM1 was not looked at.

## LOCAL ORACLE REQUESTS

1. FLASH: `regression/avm1_scrollrect_root_low`, image, frame 1, with `run_image.py` (draw); and `regression/lowq_scrollrect_crop`, image, frame 1, with `direct_shot.py` (screen). Compare each with its golden: do the half-px ties follow the capture path?
2. FLASH: `regression/avm1_scrollrect_made_clips`, trace and image, frame 1, direct. Compare with our golden (rows 1, 3, 5 should equal row 0). The trace also gives bounds and hit tests of a scrolled clip.
3. FLASH: `w1-clip-masks-probes/avm1_scrollrect_draw/test.swf`, trace, frame 1, direct. Does `draw()` apply the clip's own `scrollRect` (`own`), a child's (`parent`), a parent's (`under`)? Ours crops none of them today.
