# Real-GPU timing, 2026-12-25 (quiet window 05:48 to 06:10 PT)

Windows Chrome, adapter `intel / xe-3lpg`, three interleaved rounds, order reversed every other round, nothing else running. CPU per frame in ms from the page's `__swfPerf` ring; median of the rounds.
Drivers: `tools/divergence/perf/pb_ours_win.py` (games, 20 s of play) and `page_ab_win.py` (movies, 7 s after 5 s).

| what | before: p50 / p95 / frames per second | after | round ranges of p50 |
|---|---|---|---|
| `w1-avm2-ops`, Seedling | 11.8 / 14.1 / 57.8 | **10.3 / 12.9 / 63.9** (-13 %) | 11.6 to 12.1; 10.1 to 10.3 |
| `w1-avm2-ops`, Robot Wants Kitty | 13.3 / 15.8 / 53.6 | **10.5 / 12.7 / 63.3** (-21 %) | 12.7 to 13.7; 10.4 to 11.0 |
| `w1-frame-loop`, 1,600 timeline sprites | 71.5 / 77.7 / 14 | **4.1 / 5.2 / 111** (17 times) | 71.4 to 72.0; 4.1 to 4.2 |
| `w1-frame-loop`, 1,600 attached clips | 3.6 / 4.3 / 118 | 3.7 / 4.5 / 117 (as before) | 3.6 to 3.7 in both |
| `w1-gpu-uploads`, 1,000 shapes, one moves | 11.0 / 12.5 / 62 | **2.9 / 3.6 / 129** | 10.9 to 11.1; 2.9 |
| `w1-gpu-uploads`, 200 text fields, one changes | 4.7 / 5.5 / 103 | **2.1 / 2.9 / 143** | 4.6 to 4.7; 2.1 |
| `w1-gpu-uploads`, 1,000 shapes, 100 redrawn | 18.5 / 20.6 / 42 | **10.9 / 12.9 / 62** | 18.5 to 18.6; 10.6 to 11.1 |
| `w1-gpu-uploads`, 20 x 20 blurs | 1.8 / 7.3 / 127 | **1.5 / 3.3 / 150** | 1.8 to 2.0; 1.5 |
| `w1-gpu-uploads`, 300 bitmaps | 0.3 / 0.5 / 200 | 0.3 / 0.5 / 199 (as before) | 0.3 |

- "Before" of the upload rows is `c373b97fa`, "after" `cfe44c85a` (landings 19 and 20; 20 does nothing in a real-time build). Of the frame loop: `7e439eec3` and `b853ce249`. Of the operators: `b853ce249` without and with the patch.
- The games were driven with keys, not with a recording, so rounds differ in what is on screen; all three rounds agree.
- **No number:** the movie `place_1600` (every holder placed again each frame) stops after 9 frames, before and after, with `heap_alloc(24064) failed - out of memory`: memory of clips that are placed again is not given back. Slot `w3-place-memory`.
- Not timed: the HIGH scan (waits for `w1-high-scan-cost`) and the mip levels of shrunk bitmaps.
