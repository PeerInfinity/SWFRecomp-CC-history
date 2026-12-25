# Flash captures taken for wave 2 (session 33)

| directory | what |
|---|---|
| `scaled_strokes/` | request 1 of `w1-pixel-tail` (second delivery): 20 px outlines under eight scales, plain, cached and blurred, quality LOW, Flash Player 32 on Linux, `direct_shot.py --window` 640x240 (native), 960x360, 1280x480. Not analysed. The window is resized just before the grab; a run with the final size from the start was not made. |
| `radial_spread/` | the request of `w2-gradient-spread`: 48 cells, trace, Linux, HIGH, direct, 2 frames; beside it our trace with the landed patch. **Read:** reflect and repeat scale a radial or focal translation too (cells 0 to 7: 121 to 768 of 768 pixels off; pad is exact). Linear cells 11, 13 and 14 are off by one level (16, 42, 24 pixels; cell 14 in pad too: 40), so the rounding is not where we do it. Cells 8 and 9 are exact: a negative translation is cut toward zero. |
