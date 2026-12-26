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

# The second window, 2026-12-26 01:06 to 01:29 PT: games played, and the mouse again

The box was busy (load 11 to 12), so its numbers compare only with each other. Script `play.sh`, output `play.out`, plans in `plans/`.

**Played** with `button_events` 0, 1 and 2, clicks sent as move, press and release in one task (within one frame): N (menu, episode, level), Snake and Doodle Jump (start, game over, start again), Seedling (AVM2, not affected). No difference seen between the three, no error in the console.

**N with the mouse moving all the time**, 2 rounds; `fast` = master `38475b7f0` + the prototype rebased by `w2-browser-input` + the first interim of `w3-mouse-speed` (`92c8a5622`):

| build | mode | CPU of the frame p50 / p95 | frames a second, of 120 | longest gap |
|---|---|---|---|---|
| master + prototype | 0 (today) | 7.9 / 30.7 | 66 | 46 ms |
| | 1 | 7.6 / 10.1 | 53 | 49 ms |
| fast | 0 | 7.7 / 12.4 | 78 | 25 ms |
| | 1 | 7.5 / 9.7 | **71** | 28 ms |
| | 2 | 6.6 / 9.3 | 63 | 29 ms |

**Profile of N** (`prof_win.py`, function names kept, mode 0, 8 s): `tagMouseRoll` 4.5 s, in it the search for handler names 3.4 s (`takesMouse`, `propsHaveButtonHandler`), boxes of clips 1.0 s, sorting 0.5 s.

**`tools/browser-test/input_probe`** (landing 12, headless Chrome): 60 of 64, then `avm1_input` alone twice: 25 of 27. What fails is one drag: press and move fell into one slow frame, and the clip was picked up 6 to 13 px off. That is today's one look a frame; with the prototype each event is played. The two touch checks that failed first passed when the box was calmer.

# The third window, 2026-12-26 03:33 to 03:43 PT: N at the end of the session

Box quiet (load 0.3 to 0.6), 2 rounds each, medians. Script `timeN.sh`, output `timeN.out`. `s34` = master `8bffd1d6b` + browser-exact, buttons the old way (what the public page did); `s34c` = `519b70dc5` (landings 13 to 16); `s34d` = the same + `w3-scene-merge`.

| build | setting | CPU of the frame p50 / p95 | frames a second, of 120 | longest gap |
|---|---|---|---|---|
| **mouse moving all the time** | | | | |
| `s34` | `button_events=0` | 6.1 / 24.7 | 75.5 | 36 ms |
| `s34c` | default (1) | 5.6 / 7.1 | **83.3** | 23 ms |
| `s34d` | default (1) | 5.6 / 7.1 | **83.3** | 24 ms |
| **mouse at rest** | | | | |
| `s34` | `button_events=0` | 5.6 / 7.2 | 93.8 | 19 ms |
| `s34d` | default (1) | 5.7 / 7.4 | 93.2 | 20 ms |
| `s34d` | `scene=1&blend=1` | 11.3 / 13.4 | 63.0 | 26 ms |

The button change costs nothing, and the look-up pays for more than itself. `scene` and `blend` stay off: N would lose a third of its frames (57 before the scene merge, 63 now).

**Played the same night** (03:00 to 03:10, `playc.sh`, `s34c`): N, Snake, Doodle Jump, Tetris, Seedling look and act as before, no console errors. In Tetris a click within one frame now starts the game; the old way it was lost.
