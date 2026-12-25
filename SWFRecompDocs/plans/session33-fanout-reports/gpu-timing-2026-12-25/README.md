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

## Second window: the HIGH scan and the mip levels (08:46 to 08:59 PT)

Same machine and driver (`page_ab_win.py`), five interleaved rounds of 7 s after 4 s, nothing else running. Script and output: `window_scan.sh`, `window_scan.out`. Built from landing 27 (`905936003`). The scan movies are those of `w1-high-scan-cost-bench/`.

| movie | scan off: p50 / p95 / frames per second | scan on (`HIGH_SCAN=2`) | round ranges of p50 |
|---|---|---|---|
| 300 moving shapes | 3.3 / 4.3 / 121 | 5.4 / 6.7 / 97 | 3.2 to 3.4; 5.3 to 5.5 |
| 20 shapes that stand still | 0.8 / 1.1 / 181 | **0.4 / 0.6 / 197** | 0.8; 0.4 |
| 20 text fields | 0.4 / 0.7 / 195 | 1.9 / 2.7 / 150 | 0.4; 1.9 to 2.0 |
| 300 moving shapes with gradients | 3.3 / 4.2 / 121 | **36.5 / 52.3 / 23** | 3.3 to 3.4; 36.3 to 36.7 |

- Plain shapes cost about 7 us more each when they move, and nothing when they stand still. **Gradients are the obstacle:** eleven times the frame. As it is, the scan cannot be on in every real-time build.
- **Mip levels: no usable number.** `mip_static_300` and `mip_dirty_10` (`make_mip.py`, 300 bitmaps of 256 px at scale 0.07; in the second all ten `BitmapData` get a pixel each frame) take 0.3 ms with and without levels.
  It was not checked that the movies draw what they should, and 0.3 ms for ten new textures of 256 px a frame looks too little. Check a picture first.

## Third window: the HIGH scan again, with gradients as bands (11:46 to 11:55 PT)

The same machine, driver and movies; five interleaved rounds of 7 s after 4 s. Built from `40b8be441` (landing 48), so with the pixel sum of the whole scene (43) and gradients as bands (47), before landing 51. Script and output: `window_scan2.sh`, `window_scan2.out`.

| movie | scan off: p50 / p95 / frames per second | scan on (`HIGH_SCAN=2`) | round ranges of p50 | on, before 43 and 47 |
|---|---|---|---|---|
| 300 moving shapes with gradients | 3.4 / 4.2 / 120 | **5.5 / 6.7 / 95** | 3.4 to 3.5; 5.4 to 5.7 | 36.5 |
| 300 moving shapes | 3.4 / 4.1 / 121 | 5.3 / 6.4 / 99 | 3.3 to 3.4; 5.3 to 5.4 | 5.4 |
| 20 text fields | 0.5 / 1.3 / 184 | 1.7 / 3.3 / 136 | 0.4 to 0.5; 1.5 to 2.0 | 1.9 |
| 20 shapes that stand still | 0.9 / 1.3 / 176 | 0.4 / 0.7 / 192 | 0.9; 0.4 | 0.4 |

- **The obstacle is gone:** a gradient shape costs no more than a plain one now. The scan costs about 7 us for each moving shape and saves time where nothing moves.
- A picture of the gradient page was taken with the scan off and on (`shot_pages.py`): both draw their 300 shapes.
- These are CPU times of small test movies. No real game was timed with the scan on, and GPU time was not measured by itself.
- **The mip numbers of the second window are void:** `mip_static_300` and `mip_dirty_10` show an empty white stage on the real GPU, so they timed nothing.

## Fourth window: three real games, accurate against fast (13:15 to 13:25 PT)

Real GPU (Intel, xe-3lpg), Windows Chrome, the box held for this run alone. Four rounds, the two modes in turn first; "fast" is `HIGH_SCAN=0`, "accurate" `HIGH_SCAN=2`, both from `127386131` (landing 51), `HIGH_SCENE` off. Two builds, not one with a switch.
Script `game_ab_win.py` with `game_steps.json`, pages from `build_games.sh`, output `window_games.out`. The numbers are the medians of the rounds; CPU time of a frame in ms.

| game | wanted | fast: p50 / p95 / fps / late | accurate: p50 / p95 / fps / late |
|---|---|---|---|
| N, playing a level | 120 | 6.4 / 8.2 / 86.6 / 14.5 % | 6.1 / 8.0 / 88.6 / 11.7 % |
| Snake | 24 | 1.7 / 2.8 / 24.0 / 0 | 2.0 / 3.1 / 24.0 / 0 |
| Doodle Jump | 20 | 2.1 / 4.2 / 20.0 / 0 | 2.4 / 4.3 / 19.6 / 0 |

- **No game loses frames through accurate mode.** Doodle Jump's 19.6 is 78 to 80 frames counted in 4 s; none came late and the longest gap is the same. By the maintainer's rule (2026-12-25) accurate is then the default.
- N does not reach its 120 frames per second on this machine **in either mode**. In its rounds accurate had 88.5 to 90.9 and fast 85.9 to 88.1.
- The screenshots show play in both modes. In the accurate build N's menu lacked the letter "i"; the cause was in the recompiler's glyph outlines and is fixed since (landing 56). It does not touch the timing of the level.
- **Not measured:** the menu of N, "fast" inside a build that holds both modes against today's build (slot `w6-edge-switch`), and any other machine.

## The build with the edge switch (15:18 to 15:31 PT, `window_sw.sh`, `window_sw.out`)

Three rounds, interleaved; `nosw` = `SWF_EDGE_SWITCH=0`, `sw-fast` and `sw-accurate` = one build with `&edges=`. Master `e9ecbed1f`.

| Game | without the switch | fast | accurate |
|---|---|---|---|
| N, frames a second (CPU ms a frame, median) | 87.5 (6.3) | 86.2 (6.5) | 90.4 (6.0) |
| Snake, of 24 | 24 (1.6) | 24 (1.6) | 24 (1.7) |
| Doodle Jump, of 20 | 20 (2.0) | 20 (1.9) | 20 (1.9) |

The rounds of N spread by 5 frames a second and more, so its three numbers are equal as far as this can tell.
`smoke_win.py`: `place_1600` ran 1,013 frames with the heap flat at 369 MB (it stopped after 9 frames before landing of `w3-place-memory`); `churn_1600` ran 1,000 frames, 369 to 442 MB (script strings, as that report expects).
