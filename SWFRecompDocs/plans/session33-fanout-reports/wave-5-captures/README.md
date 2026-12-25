# Flash captures of wave 5 (2026-12-25, Flash Player 32, Linux)

Made with `tools/flash-oracle/` from the movies on the slots' branches. In the file names: `.direct.png` = `direct_shot.py` at LOW (or the movie's own quality), `.direct_high.png` = the same at HIGH, `.draw.png` = `run_image.py` (an AS3 wrapper calls `BitmapData.draw`), `.draw.screen.png` = the window of that wrapper, `.lnx.txt` = `run_trace.py`, direct.

- `w5-version-edges/`: all requests of its interim report. `.nopin.png` = the movie as the projector's first root, without the window pin.
- `w5-clip-properties/`: requests 1 to 7. `avm1_scrolled_mouse` was replayed with its mouse steps.
- `w5-clip-properties/requests-2/`: the four requests of its second delivery, with their SWFs. **`duplicateMovieClip` copies `blendMode`, `cacheAsBitmap` and `opaqueBackground` from SWF 9 on** (9 and 10 print the same); a background set by the timeline reads back at SWF 11 only. `w5_empty_bounds`: Flash's box of an empty clip seen from a scaled or turned clip is not the constant 6710886.4.
- `w5-memory-faults/`: traces of its three fixtures and of `probe_receivers`. All as predicted but one line: **in the frame in which a timeline tag moves a clip, `hitTest(x, y, true)` still uses the clip's old place** (`_x` and `getBounds` give the new one). A clip placed in that frame is hit at once.
- `w5-text-runtime/`: all five movies. Flash took `avm2_adv_hints` as well.

## What the scene of `w5-version-edges` says at LOW (pixels that differ, 400 x 300)

The movies fall into three classes by the SWF version of the ROOT movie; the VM and who set the quality do not matter:

| root | captures that are equal to each other |
|---|---|
| version 5, 6 | all four `direct` |
| version 8, 9 | `avm1_v08_*`, `avm1_v09_*`, `avm2_v09_*` `direct` |
| version 15, and the wrapper (SWF 13) | `avm1_v15_*`, `avm2_v15_*` `direct`; every `draw`, whatever the version of the movie it loads |

- Version 8 against 15: 211 px without the pin. Version 5 against 8: 814 px or so.
- **The pin adds an error of its own:** `direct` differs from `nopin` by 15 px (`avm1_v08_script`) and 14 px (`avm2_v15_script`). `avm2_v15_script.nopin` is equal to `draw`, pixel for pixel.
- The window of the wrapper (`draw.screen`) is 8 px from its `draw`.
