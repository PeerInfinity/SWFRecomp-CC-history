# Answers to the LOCAL ORACLE REQUESTS of `w1-pixel-tail` (2026-12-25)

Flash Player 32; `lnx` = Linux, `win` = Windows. Counts are channels.

| request | answer |
|---|---|
| 1 scaled window (Linux only: `direct_shot.py --window WxH`, new, resizes the projector window just before the grab) | `drop_shadow_scales_with_screen`: **ours = Flash, 0**; the golden is 1,200 away. `any_blur_scales_with_screen`: Flash = golden = ours, 0. `displacement_map_scales_with_screen`: ours 2,615 from Flash (max 255); golden 14,647, of which 2,615 above 2. `blur_scales_with_screen`: ours 74,289 (max 27), golden 63,106 (max 30): **the scaled blur rule is wrong in both** |
| 2 `avm2/loader_events` at LOW (Linux, `direct_shot.py`) | **ours = Flash, 0**; the golden is 188 away |
| 3 twip rounding | the AVM1 and the AVM2 picture are identical, and Windows equals Linux: **AVM2 follows AVM1's rule** |
| 4 cached disc at LOW | see `avm1_cached_disc_low.*.png`; Linux and Windows differ in 24 channels (8 px) |
| 5 `avm2_graphics_runtime`, `avm2_morph`, `avm2_timeline_solid` at HIGH | Windows equals Linux in all three: usable as goldens |

"Ours" is the local `output.actual.png` of the main tree for these rows, not a fresh build of the branch.
