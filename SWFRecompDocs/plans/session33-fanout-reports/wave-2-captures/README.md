# Flash captures taken for wave 2 (session 33)

| directory | what |
|---|---|
| `scaled_strokes/` | request 1 of `w1-pixel-tail` (second delivery): 20 px outlines under eight scales, plain, cached and blurred, quality LOW, Flash Player 32 on Linux, `direct_shot.py --window` 640x240 (native), 960x360, 1280x480. Not analysed. The window is resized just before the grab; a run with the final size from the start was not made. |
| `radial_spread/` | the request of `w2-gradient-spread`: 48 cells, trace, Linux, HIGH, direct, 2 frames; beside it our trace with the landed patch. **Read:** reflect and repeat scale a radial or focal translation too (cells 0 to 7: 121 to 768 of 768 pixels off; pad is exact). Linear cells 11, 13 and 14 are off by one level (16, 42, 24 pixels; cell 14 in pad too: 40), so the rounding is not where we do it. Cells 8 and 9 are exact: a negative translation is cut toward zero. |
| `memory_getters/` | request 1 of `w1-stage3d`: types and signs of the four memory getters of `System`, trace, Linux, direct. Ours prints the same. |
| `blur_brush/` | request 2 of `w1-stage3d`: a radial gradient disc with `BlurFilter`, drawn by `BitmapData.draw`, `getPixel32` of 34 x 34 px at LOW and HIGH, six blurs each, trace, Linux, direct. **Ours** (`86167da26`) is off in 75 to 109 of 1,156 pixels per blurred case at LOW and 34 to 49 at HIGH; without a blur 20 and 21. Large channel differences are mostly the colour of nearly transparent pixels (not looked into). |
