**Crops and masks that Flash applies and we do not (IMPLEMENTATION).**

1. **AVM1 clips on the root timeline are never cropped by `scrollRect`,** at any quality: `avm1_scroll_rect_for_entry` is asked only in `compose_children`, not in the root loops (`tagShowFrame`, `tagRerenderFrame` in `tag.c`; `w3-lowq-residues-report.md` lead 1). Captures: `session33-fanout-reports/pre-launch-oracles/scrollrect_root_low/` and `_high/` (32 clips on the root, the same cells as `regression/lowq_scrollrect_crop`).
   Apply the crop in the root loops, for timeline, attached and dynamic clips, and in `BitmapData.draw` and hit tests if Flash's rules there are known. Both native modes; say what the browser arm does.
2. **The 12 turned cells of `regression/lowq_scrollrect_crop`** (496 px): the slanted edge of a turned crop at LOW. Fit the rule on the LOW root capture or on the row, hold the other out.
3. **A mask that is a bitmap** (it has a filter or `cacheAsBitmap`) cuts a turned object by its alpha, not by a stencil: `regression/avm2_turned_vary_*` cell 35, `w4-turned-objects-report.md` "Not finished" (mechanism and functions named there). Capture: `session33-fanout-reports/pre-launch-oracles/turned_masks/` (24 cells, HIGH and LOW: filter, cached, half transparent, a ramp; turned about x and y, flat, flat and cached). The flat rows are the control: our present alpha mask of the stage must equal Flash there.
4. **A turned `Bitmap` at LOW:** `after-wave-3/low_turned_bitmap.{lnx,win}.png` (built by `make_probes.py` beside it). Ours reads rows 1 and 2 bilinearly and row 3 by the nearest texel; what does Flash do? Land the rule.
5. `regression/avm2_turned_vary_low` failed its first check by one channel (511 against 510) in the last run; item 3 should bring it down.

Each capture becomes a `regression/` fixture. Price every picture that moves.
Siblings: `w1-high-masks` changes the edge of stencil masks at HIGH (`render_webgpu_begin_clip_mask`): do not edit it. `w1-frame-loop` changes the sprite walks of `tag.c`.
