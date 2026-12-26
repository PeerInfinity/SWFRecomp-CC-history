# Real-GPU timing, 2026-12-25 23:49 to 2026-12-26 00:23 PT

Windows Chrome, adapter `intel / xe-3lpg`, box quiet (load 0.1 to 0.5), browser lock held. Interleaved rounds, order reversed every other round; medians. CPU of a frame in ms from the page's ring. Pictures of every bench page and of the games in play were looked at.
Pages: `master` = `8bffd1d6b` + the browser-exact landing (`6b6307ab5`) + the button prototype with `button_events=0`; `w2` = `w2-browser-text` in its interim state (`ac19e5d25`); `old` = `ecd4d7731` (end of session 33).
Script `window.sh`, output `window.out`.

## `scene=1&blend=1` against today's default (both 0), and "Fast"

| page | both 0: p50 / p95 / fps | both 1 | Fast |
|---|---|---|---|
| N, playing a level, of 120 | 5.8 / 7.6 / **92** | 12.4 / 16.8 / **57** | 6.4 / 8.4 / 87 |
| Snake, of 24 | 1.9 / 3.1 / 24 | 2.4 / 3.6 / 24 | 1.9 / 3.0 / 24 |
| Doodle Jump, of 20 | 2.2 / 3.6 / 19 | 3.5 / 5.3 / 19 | 2.3 / 3.9 / 20 |
| 50 blended clips | 4.9 / 9.6 / 79 | 35.7 / 41.8 / 23 | 4.2 / 9.5 / 94 |
| 300 translucent shapes | 7.1 / 8.7 / 82 | 57.6 / 63.6 / 15 | 3.1 / 3.7 / 125 |
| 50 cached clips | 3.7 / 5.2 / 111 | 20.9 / 25.7 / 36 | 2.2 / 2.8 / 143 |
| 50 blended clips that stand still | 4.0 / 8.9 / 76 | 41.9 / 44.4 / 20 | 4.8 / 9.9 / 90 |
| 300 moving shapes | 5.6 / 6.9 / 91 | 21.9 / 25.6 / 35 | not run |
| 20 text fields | 1.5 / 3.1 / 156 | 4.3 / 6.7 / 100 | not run |
| 20 shapes that stand still | 0.4 / 0.6 / 187 | 4.9 / 6.3 / 96 | not run |

**`HIGH_SCENE` and `EXACT_BLEND` stay off by default.** Games that draw little do not feel them; N loses 35 of its 92 frames a second, and a scene of a few hundred translucent shapes drops below 20.

## `w2-browser-text`, interim

| page | master, both 0 | w2, both 0 | master, both 1 | w2, both 1 |
|---|---|---|---|---|
| 20 shapes that stand still | 0.4 | 0.4 | 4.9 | **0.4** |
| 50 blended clips that stand still | 4.0 | 2.7 | 41.9 | **3.3** |
| 300 moving shapes | 5.6 | 5.7 | 21.9 | 22.3 |
| 20 text fields | 1.5 | **1.1** | 4.3 | 4.0 |
| N, of 120 frames a second | 5.6 (94) | not run | 12.4 (57, first run) | 11.2 (63) |

Scenes that stand still cost nothing more. What moves still does.

## N against the end of session 33 (`w1-avm1-names` looks up one name more for each global call)

`old` 5.65 / 7.85 / 92.7, master 5.6 / 7.0 / 94.4: **no loss.**

## The mouse moves over N all the time (about 100 moves a second)

| `button_events` | CPU of the frame p50 / p95 | frames a second, of 120 | late |
|---|---|---|---|
| 0 (today) | 6.0 / 24.3 | 76 | 17 % |
| 1 (replay) | 6.1 / 8.1 | 62 | 35 % |
| 2 (replay, and a look in every frame) | 6.8 / 8.5 | 32 | 100 % |

The replay runs outside the time that is counted as CPU of the frame, so its cost shows only in the frames. **One look at what is under the mouse takes about 18 ms in N in every mode** (p95 of mode 0), ten times what the bench movies of `w1-button-events` showed. With the mouse at rest N has 92 to 94.
