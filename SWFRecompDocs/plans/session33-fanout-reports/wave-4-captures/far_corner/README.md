# The far corner of a text field's border: how the capture was made decides (2026-12-25)

Requests 1 and 2 of `w4-scene-subpixels` (second delivery). Flash Player 32, Linux, HIGH. `.draw.png` = `run_image.py` (an AS3 wrapper calls `BitmapData.draw`), `.direct.png` = `direct_shot.py` (the movie is the projector's root, the window is photographed).

| movie | through the wrapper | as the root |
|---|---|---|
| `avm1_edittext_placed_cxform` | far corner 111, 9 of 16 sub-pixels | 95, 10 of 16 (= today's golden, 0 channels off) |
| `avm1_edittext_border_subpixel` | today's golden, 9 of 16 | 95, 10 of 16; 27 channels differ from the golden, all by 16 |

Both numbers the slot expected are confirmed: it is neither the movie nor its version. The question goes to `w5-version-edges`.
