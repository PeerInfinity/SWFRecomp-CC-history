SECOND DELIVERY (**interim**): scrollRect in `BitmapData.draw()`, and text fields in scrolled clips

## LOCAL ORACLE REQUESTS (second delivery, open)

The movies are in `SWFRecompDocs/plans/session33-fanout-reports/w1-clip-masks-probes/<name>/test.swf`; the generator is `regression/_lib/scroll_rects.py`, whose head explains the cells.

1. FLASH: `avm1_draw_scrollrect_edges`, image, frame 1, one picture (either tool; it shows an opaque bitmap at 1:1). Fractional, scaled, turned and nested crops in `draw()` at LOW, MEDIUM and HIGH.
2. FLASH: `avm2_draw_scrollrect`, image, frame 1, one picture. The same for AVM2, plus a `Bitmap` with a `scrollRect`.
3. FLASH: `avm1_scrollrect_text`, image, frame 1, `run_image.py`, once at LOW and once at HIGH. Fields in scrolled clips.
4. FLASH: `avm1_attached_readback`, trace, frame 1, direct. Only to confirm lead 3, which our side refutes.

## State

- AVM1 `draw()` applies the scrollRect of the drawn clip and of the clips in it, not a parent's. It equals Flash's trace (`wave-3-captures/clip_masks/scrollrect_draw.lnx.txt`) in both build modes.
- AVM2 `draw()` did not apply it at all. It now follows the same rule; no Flash capture of AVM2 yet.
- How a crop on a fractional place is rounded and antialiased is a guess until requests 1 and 2 are answered.
- `w3-draw-text` was not on master, so `origin/fanout/w3-draw-text` (`1f384038`) is merged into this branch.
- Fields in scrolled clips: not started, waits for request 3.
- `w1-clip-masks.patch` is still that of the first delivery.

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
