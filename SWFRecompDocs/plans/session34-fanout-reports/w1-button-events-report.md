# s34 w1-button-events: the mouse in browser builds

## Verdicts

1. **The border: LAND** (`w1-button-events.patch`, one file, `render_webgpu.c`). The mouse is right to a third of a pixel in 56 of 56 cases (14 styles, two pixel ratios, two movies); on clean master it is off in 52 of the 56. The patch covers border, padding, `box-sizing`, `object-fit`, `object-position`, a scaled canvas, `transform: scale`, `zoom` and a device pixel ratio of 1.5. It also mends a second fault found on the way: in a movie whose frame rectangle does not start at 0,0 the mouse was off by that start.
2. **Buttons act at the event: WORKS, FOR THE MAINTAINER TO DECIDE** (`w1-button-events-prototype.patch`, on top of the first). Played in a browser, the trace equals Flash's in all ten button goldens (`_resting` needs mode 2, see "What to decide"). It is not on this branch's sources.
3. **A button entered with the mouse button held (w7, session 33): gone with item 2.** Without item 2 it remains.
4. **No graded row moves**, with either patch.

I recommend landing item 2 with mode 1 as the default, once the coordinator has played the four games. The plain reason: today a quick click is heard only in part, and a click plus a drag within one frame is lost.

**New files** (all in `SWFRecompDocs/plans/session34-fanout-reports/`; no new source or fixture):
`w1-button-events-report.md`, `w1-button-events.patch`, `w1-button-events-prototype.patch`, and in `w1-button-events/`:

| file | what it does |
|---|---|
| `make_probes.py` | makes the small movies: `where`, `where_origin`, `acts`, `many_400`, `many_800`, `many_1600` |
| `mouse_place.js` | item 1: moves a real mouse over 14 canvas styles on 2 screens |
| `replay_input.js` | plays a fixture's `input.json` in the browser and compares the trace with Flash's |
| `acts.js` | what a game sees, by mode |
| `cost.js` | the time the mouse takes (needs a build with timers, see "Cost") |

## What to decide about item 2

1. **Does it land?**
2. **Which mode is the default** (`LIVE_BUTTON_EVENTS_DEFAULT`, `swf.c:575` with the prototype applied)?

| mode | what it does |
|---|---|
| 0 | the old way: one look at the mouse a frame, buttons act while the frame is drawn |
| 1 (default in the patch) | every event is played on its own, between two frames. What is under a mouse that rests is looked up only before a press and in the three frames after an event |
| 2 | as 1, and the look-up happens in every frame, as in Flash |

Mode 2 is the only one equal to Flash in `avm1_mouse_resting`. Mode 1 misses 4 of its 126 lines: a clip that moves under a mouse at rest gets its `rollOver` late. Mode 0 misses the same 4 today. Mode 2 costs about 1.4 ms in every frame with 1,600 clips, against 0.2 ms.

**To compare on one page:** `?button_events=0`, `1` or `2` in the address. The address wins over the environment variable `SWF_BUTTON_EVENTS`.

## Item 2: which point of the tick

**Right after the frame loop's sleep, before the playhead goes on** (`swf.c:1920`): after the scripts and the picture of frame N, before the scripts of frame N+1.

- The browser delivers its events only while the loop sleeps, so this is the first point at which they can be handled.
- It is the slot of `input_events_pump_tick` in graded builds, whose order is Flash's.
- The top of the next tick would be wrong. The playhead has moved by then, so `play()` in an `on(release)` would take effect a frame late. For the same reason the two pieces of the loop that move the playhead now run after the replay (`ng_deferWrapPromotion`, `ng_advancePlayhead`, `swf.c:663` and `:690`; the code is moved, not changed).

**Same functions as graded builds.** The bodies of the move, press and release events were the same twice, in `input_events.c` and `swf_core.c`. They are now `mouseEventMove`, `mouseEventDown` and `mouseEventUp` (`ng_shared.c:3627`, `:3651`, `:3666`), and all three loops call them.

**The queue** (`swf.c:577-656`). The mouse callbacks add to it through `liveMouseEvent`. A move to the place where the mouse already is, is dropped, as browsers send such moves. A press at a place no move led to gets that move first. It holds 512 events; from 256 on, moves in a row are merged, so that presses still find room.

### Proof with the Flash goldens, in the browser

Chromium, emcc 5.0.0. "One by one" leaves 120 ms at each step of the file. "All at once" sends the whole file between two frames, the hardest case. The numbers are Flash's lines found, in order.

| fixture | clean master, one by one | prototype, one by one | clean master, all at once | prototype, all at once |
|---|---|---|---|---|
| `avm1_mouse_order` | 335 of 337 | **equal** | 24 | **equal** |
| `avm1_mouse_menu` | equal | **equal** | 9 of 333 | **equal** |
| `avm1_mouse_let_go` | 199 of 200 | **equal** | 2 | **equal** |
| `avm1_mouse_cover` | 160 of 161 | **equal** | 1 | **equal** |
| `avm1_mouse_drag` | equal | **equal** | 5 of 48 | 44 (note 1) |
| `avm1_mouse_resting` | 122 of 126 | mode 1: 122; mode 2: **equal** | not run | not run |
| `avm1_mouse_buttons` | 602 of 607 | **equal** | 2 | 559 (note 2) |
| `avm1_mouse_enabled` | equal | **equal** | 2 of 292 | **equal** |
| `avm1_mouse_menus_off` | 469 of 470 | **equal** | 3 | 448 (note 2) |
| `avm1_mouse_switch` | equal | **equal** | 2 of 431 | **equal** |

1. `_drag` expects a frame to be drawn between its steps.
2. These files hold 295 and 314 events, more than the 256 from which moves are merged. Sent 100 at a time, both are equal. No person moves a mouse that fast; it needs a page that stood still for seconds.

Clean master's "one by one" numbers vary with the load of the box, as two events sometimes share a frame: `_menu` gave 326 to 333 and `_drag` 37 to 48 in different runs of the old way. The prototype gave the same result in every run.

The first six rows of the clean master columns were measured one commit earlier (`38954d7e`). Everything else is on `f2d065a2`.

## What changes for a game with item 2

Measured with `acts.js`. "In one frame" means between two frames.

| case | today | mode 1 |
|---|---|---|
| move onto a button, press and let go in one frame | a down without `rollOver` or `press`, then `release` | `rollOver`, `press`, `release` |
| double click in one frame | one `press`, one `release` | two of each |
| the mouse crosses two buttons in one frame | nothing | `rollOver`, `rollOut` on each |
| press on a button and drag off it in one frame | the press is lost | `press`, `dragOut`, later `releaseOutside` |
| **item 3:** press beside a button, drag onto it in the same frame | the button is entered and goes down | it is not entered while the mouse button is held |
| click on a button that has just appeared under an unmoved mouse | no `rollOver`, no `press`; `release` works | all three |
| a button's action against `onEnterFrame` | after that frame's | before it |
| `play()` in `on(release)` | the next frame is the next one | the same |

From reading the code, not measured one by one:

- **Events per frame.** Today there is one look a frame. With item 2 a script hears every move the browser sends, one per screen refresh: about two a frame for a movie of 30 frames a second on a 60 Hz screen, about five at 144 Hz. `onMouseMove` handlers that count calls will count more.
- **The first tick.** Today a movie gets an `onMouseMove` at 0,0 that nobody made. With item 2 it does not.
- **`_xmouse`, `_ymouse`** change when an event is played, no longer in the middle of a frame.
- **`Key`.** Unchanged. The keyboard is still handled at the top of the next tick, so after the mouse events of the same gap, even if the key came first.
- **`startDrag`.** The clip follows each event, after its handlers, as in Flash (`avm1_mouse_drag`).
- **Hand cursor.** Set after each replay, by a fresh look at what is under the mouse, so it is right after a handler changed the screen. In today's builds it is set only when the mouse moved or its button changed.
- **`enabled`.** The change that landed today (`f2d065a2`) lets the methods of a button rely on the state machine having asked for `enabled` in the same event. In browsers that is only so with item 2; today they use the answer of the frame before. The two fixtures for it passed on clean master one by one, so the case needs `enabled` to change right at an event.

### Cost

The time of the replay, or of today's look, in a build with timers. The box has no GPU and draws slowly, so many moves fall in one frame; the time for **one move** is the figure that carries over. Movie `many_N`: N clips and 40 buttons.

| clips | mode | one move | a frame at rest |
|---|---|---|---|
| 400 | 0 | not per move: 1.9 ms a frame | 0.06 ms |
| 400 | 1 | 0.74 ms | 0.16 ms |
| 400 | 2 | 0.75 ms | 0.44 ms |
| 1,600 | 0 | not per move: 4.3 ms a frame | 0.20 ms |
| 1,600 | 1 | 1.7 ms | 0.21 ms |
| 1,600 | 2 | 1.9 ms | 1.4 ms |

At 30 frames a second and two moves a frame that is 3.4 ms a frame for 1,600 clips while the mouse moves, against 4.3 ms today, so I expect no game to feel it at 60 Hz. At 144 Hz it would be about 8 ms. The rows were measured before the merge of `f2d065a2`.

## Item 1: the place of the mouse

`canvas_mouse_pos` (`render_webgpu.c:2110`) works out where the canvas's picture is drawn on the page and takes the event's place inside that. `clientLeft` and `clientTop`, as the brief proposed, are not enough: they are rounded to whole CSS pixels, and they leave out padding and `object-fit`. `set_stage_mouse` (`:2160`) adds the start of the movie's frame rectangle.

Worst error in pixels of the movie, movie `where` (frame from 0,0). Every style was run at pixel ratios 1 and 1.5.

| style | clean master | patch |
|---|---|---|
| none; 300 x 100 | 0 | 0 |
| border 1 | 1.00 | 0.33 at ratio 1.5, else 0 |
| border 10 | 10.0 | 0 |
| borders 3, 7, 5, 9 | 9.0 | 0.33 at 1.5, else 0 |
| padding 12 | 5.5 | 0 |
| border, padding, `border-box` | 6.0 | 0 |
| width 400, border 5 | 2.5 | 0.17 at 1.5, else 0 |
| `contain`, `cover`, `none`, `contain left top` | 25.5, 30, 17, 75.5 | 0 |
| `transform: scale(2)`, border | 157 | 0 |
| `zoom: 1.5`, border | 78.7 | 0.22 at 1.5, else 0 |

The 0.33 is not our sum: browsers report the mouse in whole CSS pixels. With `where_origin` (frame from -30,20) clean master is off in all 28 cases, by 30 to 187 pixels; the patch gives the same numbers as above.

Not handled: a canvas that is **rotated or skewed** by CSS.

### Every other way a place gets in

| way | finding |
|---|---|
| AVM2 (`avm2_input_inject_mouse`) | uses the same function, so it is fixed too. It does not add the start of the frame rectangle, in no build: see the leads |
| touch | there is no touch callback. Browsers turn a tap into mouse events, which take the same path. They come together, so by the first row of "What changes" a tap loses its `press` today and keeps it with item 2. Not tried with a touch screen |
| wheel | there is no wheel callback: `onMouseWheel` never fires in a browser |
| `docs/recompiler/`, host and guest | no sum of their own: both use this callback and the one `#canvas` |
| replay tools (`replay_input.py`) | they place the mouse by the canvas's outer edge, so on a page with a border they are off by it now. The page of `child_probe` has none |
| native window (SDL) | no border there; unchanged |

## Checks

| check | result |
|---|---|
| all 110 rows of `regression`, `avm1` and `from_gnash` with an `input.json`, prototype (with item 1) against clean master `f2d065a2`, graphics | the same result in every row: 109 pass, `misc-ming.all/ButtonPropertiesTest` is `ruffle_matched` in both |
| the same, no-graphics | the same result in every row: 109 pass, `misc-ming.all/ButtonPropertiesTest` is `ruffle_matched` in both |
| the 27 `regression` rows among them, item 1 alone, graphics | 27 of 27 pass, as on clean master |
| graded source of item 1 | after `gcc -E` with the graded build's switches, only line numbers in 20 asserts differ from master |
| render canary, 9 rows, 26 pictures, prototype against clean master | all 26 identical |
| browser links with emcc | item 1 and prototype: `three_boxes`, `avm2_simplebutton_click`, an AVM1 mouse fixture; prototype: the ten fixtures above and `acts` |

Per headline test, graded: the ten `avm1_mouse_*` rows above pass on clean master, with item 1 and with the prototype.

## EXPECTED-FLIP LEDGER

| patch | trace | pixels |
|---|---|---|
| `w1-button-events.patch` | none | none |
| `w1-button-events-prototype.patch` | none | none |

**CI modes.** Item 1: graphics is enough. The prototype changes `swf_core.c`: graphics and no-graphics. Neither touches AVM2 or the recompiler's output.

**`#ifdef` arms.** Item 1 is wholly inside `__EMSCRIPTEN__`. The prototype changes the `__EMSCRIPTEN__` arms of `swf.c`, `tag.c` and `render_webgpu.c`, and shared code in `ng_shared.c`, `input_events.c`, `swf_core.c` and `swf.c`. **Not built:** the native window build (SDL). There `g_live_button_events` is a constant 0 in `swf.c`, which keeps the old way.

## Not done, and what finishes it

- **N, Snake, Doodle Jump and Seedling: not run.** Their SWFs are not in the repo. The coordinator plays them with `?button_events=0` and `=1`. In Snake look at the restart button, in N at quick clicks in the menus.
- **`replay_input.py` itself was not run.** This box has Playwright for Node only. `replay_input.js` does the same job.
- **A real GPU.** The costs above come from a CPU-drawn page. Time N while the mouse moves, modes 0 and 1.

## New unclaimed leads

1. **The mouse button let go outside the canvas is never heard** (`render_webgpu.c:2624` listens on `#canvas` only). The movie then believes the button is still down. Listening on the window would mend it.
2. **`onMouseWheel` never fires in browsers.** There is no wheel callback.
3. **AVM2 movies whose frame rectangle does not start at 0,0**: no build adds that start to the mouse.
4. **`verify_output.py --wasm` does not link on clean master**: `action.c` calls `avm2_cpu_raster_set_aa` (`:18147`), and an AVM1-only wasm build leaves out the file that defines it. `avm1_mouse_let_go --wasm` shows it.
5. **Keys and mouse events lose their order against each other** within a gap between two frames. One queue for both would mend it; that is a small step from item 2.

## LOCAL ORACLE REQUESTS

none
