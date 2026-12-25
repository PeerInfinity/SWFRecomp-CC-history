**Cached clips, transparency groups and masks that are bitmaps (IMPLEMENTATION, pixels, five small faults found by siblings).**

1. **LOW, a stroke-only mask, and a cached mask of a turned object:** Flash's LOW captures show the same as at HIGH (`high_masks` cell 14; the blur and the ramp in `turned_masks`; `pre-launch-oracles/`, README there), ours does not. `w1-high-masks-report.md` ("Not finished") names the two places: `avm2_flat_alpha_mask` and the test for a stroke in `render_webgpu_draw_shape`.
2. **`group_alpha_cab`** (`w3-blend-levels-report.md`, "New unclaimed leads"): a cached clip under a transparency group is off by 1 or 2 levels in 19,200 channels, in both VMs. Find the integers Flash uses.
3. **`visual/cache_as_bitmap/masks` 1 to 6** (68 to 416 channels over 2): differences of one to three sixteenths on the edges of the content. Not masks (`w1-high-masks-report.md`, lead 2).
4. **AVM1 `BitmapData.draw` ignores `colorTransform` for a bitmap source,** and draws ALPHA and ERASE of a clip as normal. `w3-draw-text` works in the same function: wait for it on master, or keep your change to the bitmap-source branch and say so.
5. **A sprite on the AVM1 root that is cached** is not drawn as one band (see `w1-high-masks-report.md` and `w1-pixel-tail-report.md` for what a cached disc does at LOW).
Items are independent: hand in what is done, price what is not. For every item name the capture that proves the rule. Where there is none, push the SWF with an interim report within the first hour, and the coordinator puts the result in `wave-4-captures/cached_low/` of the history repo.
Name every picture that moves, before and after, and whose golden it is (`session27-fanout-reports/golden-provenance.md`).
Siblings: `w1-clip-masks` (running: `scrollRect`, `avm2_turned_layer` masks at HIGH, `tag.c` root loops; merge it if it is on master before you finish), `w4-scene-subpixels` (`hqs_*`: do not edit).
