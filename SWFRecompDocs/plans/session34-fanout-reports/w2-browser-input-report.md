# s34 w2-browser-input: mouse, wheel, cursor and touch in browser builds

**Status: complete.** `w2-browser-input.patch`, on `origin/master` `9255b79e`.

| # | Verdict | |
|---|---|---|
| 1 | **LAND** | A button let go outside the canvas is heard, AVM1 and AVM2: beside the canvas, outside the browser window, on a scrolled page, over a second movie. `blur` lets go once. A `mouseup` that never comes is made good by the next mouse event. |
| 2 | **LAND** | `onMouseWheel` and `MOUSE_WHEEL` fire, and fields scroll. 3 lines a notch, up is positive. The page scrolls unless the movie uses the wheel (rule below). |
| 3 | **LAND in browsers; graded path unchanged, CAPTURE ASKED** | The mouse counts from the frame rectangle's start in AVM2. Graded builds have the same fault; no AVM2 row with mouse input in `avm1`, `avm2` or `regression` has such a movie. |
| 4 | **LAND** | Arrow over what is switched off and over `useHandCursor = false`. AVM2 had no cursor at all: it has hand, I-beam, arrow, and `Mouse.hide`, `Mouse.show`, `Mouse.cursor`. |
| 5 | **REPORT + opt-in, ONE DECISION for the maintainer** | A tap works. A drag scrolls the page and the movie hears nothing. A page whose canvas has `touch-action: none` now gives the finger to the movie; no page of ours sets it. |
| 6 | **LAND** | `verify_output.py --wasm` links for AVM1. |
| + | **LAND, was broken on master** | The AVM2 host of `docs/recompiler/` did not compile on `origin/master` (`root_version.h:19`, a `const` that the loader's build does not have). **A Pages deploy would have failed.** Fixed in the same patch. |

**No graded row moves.** `render_webgpu.c`, `tag.c` and `swf.c` are the same text after the preprocessor in both graded modes.

**CI: `graphics` and `no-graphics`** (`action.c` is shared), `categories=full` (`avm2_display.c`, `avm2_text.c`). After landing, a Pages deploy (`dry_run=true` first) is worth its time, because of the last row.

## New files

| file | |
|---|---|
| `tools/browser-test/input_probe/{README.md,build.sh,make_movies.py,run.js}` | the test that can be run again: four movies, 64 checks. In the branch, not in the patch |
| `w2-browser-input-prototype-rebased.patch` | w1's prototype on top of this patch, with the wheel in its queue |
| `w2-browser-input/replay_input.js` | w1's player with the right `buttons` in `--burst` |
| `w2-browser-input/guest_page.sh` | a page of the `docs/recompiler` host and guest, for `run.js` |
| `w2-browser-input/requests/avm2_mouse_origin/` | the capture asked for |

No new file under `SWFRecomp/`, `SWFModernRuntime/` or `regression/`.

## Before and after in the browser

Chromium headless with software WebGPU, emcc 5.0.0, real input events. "Before" is clean master, same box.

| check | AVM1 before | AVM1 after | AVM2 before | AVM2 after |
|---|---|---|---|---|
| drag and let go inside | ok | ok | ok, but the place is wrong (item 3) | ok |
| let go beside the canvas | **never heard** | ok | **never heard** | ok |
| let go outside the browser window | **never heard** | ok | **never heard** | ok |
| scrolled page, let go beside the canvas | **never heard** | ok | **never heard** | ok |
| held in one movie, let go over another (two frames) | **never heard** | ok | **never heard** | ok |
| `mouseup` lost | **held for good** | ok | **held for good** | ok |
| `blur`, then the real `mouseup` | told once | told once | told once | told once |
| wheel, movie listens: a notch down, up | nothing, page scrolls | `-3`, `3`, page stays | nothing, page scrolls | `-3`, `3`, page stays |
| touchpad, 10 steps of 10 px | nothing | three times `-1` | nothing | three times `-1` |
| wheel over a field with more lines | page scrolls | field scrolls by 3 | page scrolls | field scrolls by 3 |
| wheel, nobody listens; Ctrl + wheel | the page's | the page's | the page's | the page's |
| cursor over a button | hand | hand | **arrow** | hand |
| cursor, `enabled = false` / `buttonMode = false` | **hand** | arrow | arrow | arrow |
| cursor, `useHandCursor = false` | **hand** | arrow | arrow | arrow |
| cursor, selectable field / `selectable = false` | I-beam / arrow | I-beam / arrow | **arrow** / arrow | I-beam / arrow |
| tap | click | click | click, wrong place | click |
| finger drag | page scrolls | page scrolls | page scrolls | page scrolls |
| finger drag, `touch-action: none` | **nothing at all** | drags in the movie | **nothing at all** | drags in the movie |

`run.js` as a whole: after, **64 of 64** (27 + 5 + 27 + 5).

**`docs/recompiler/`:** host built by `build_graphics_host.sh`, guest instantiated by `guest_loader.js`. AVM1 27 of 27, AVM2 27 of 27. The guest was compiled with emsdk's clang, as the 110 MB one that runs in the browser was not fetched. The page's own click path (upload, compile, run) was not played.

### The ten `avm1_mouse_*` fixtures, played in the browser

Lines equal to Flash's, one step at a time.

| fixture | clean master | this patch | rebased prototype |
|---|---|---|---|
| `buttons` | 602 of 607 | 602, same trace | equal |
| `cover` | 160 of 161 | 160 | equal |
| `drag` | equal | equal | equal |
| `enabled` | equal | equal | equal |
| `let_go` | 199 of 200 | 199 | equal |
| `menu` | equal | equal | equal |
| `menus_off` | 468 of 470 | 469 | equal |
| `order` | 335 of 337 | 335 | equal |
| `resting` | 122 of 126 | 122, same trace | 122; mode 2: equal |
| `switch` | equal | equal | equal |

Without the prototype a movie looks at the mouse once a frame, so on a busy box two events share a frame and lines are lost, on master as here (w1 saw the same). Quiet runs are shown, on the final code; one of three pages at a time gave 290 of 292 for `enabled` and 197 for `let_go`, which alone gave the numbers here. For `buttons`, `drag`, `resting` and `switch` the two traces were compared line by line in the same session: no difference.

## What was done

**1. Release (`render_webgpu.c`).** The window listens too, before the canvas, and only while a button that went down on the canvas is held. It never stops an event, so the page works as before. w1's three handlers keep their bodies; `mouse_event` is a layer above them that knows what is held. Every event says which buttons are down; if a held one is missing, it is let go where the mouse was last seen. Limits: two movies in ONE document cannot work, before or after, because every build looks for `#canvas`; tested with two frames.

**2. Wheel.** `on_wheel` calls what graded builds call: `actionDispatchMouseWheel` (AVM1, once a tick after the mouse) and the `IN_MOUSE_WHEEL` event (AVM2). Second fault found: AVM1 fields could not scroll in browsers at all, by wheel or by `scroll = n`, because the browser arms limited `scroll` to a stored `maxscroll` that is always 1. They now compute it as graded builds do.

| about `delta` | |
|---|---|
| Known (Adobe's reference, from memory) | it counts lines, up is positive, typical values are 1 to 3 |
| Known (measured here) | a notch is `deltaY` 100 in Chromium |
| From the brief | 3 a notch on Windows by default, from the mouse settings, which a page cannot read |
| Not tried | Firefox says 3 lines instead of pixels; the code handles it, but only Chromium was run |
| Guess | less than a line (touchpad) is kept until it makes one; a "page" step counts as 3 |
| Differs | Ruffle's web player gives 1 line for 100 px |

**When the page scrolls.** The movie keeps the wheel if (a) something would hear this event: a `Mouse` listener with `onMouseWheel`, or in AVM2 a `mouseWheel` listener on what is under the mouse, on something that holds it, or on the stage; or (b) the field under the mouse has more lines than it shows. Else the page scrolls. A field at its end keeps the wheel, so that the page does not jump. Ctrl + wheel is always the browser's zoom. The question runs no script.

**3. Frame start.** `live_mouse_origin` adds it, for browser events only. In graded builds the same movie reports `down 150 180` where Ruffle's source gives `120 200` (its view matrix holds the start), and a press on the button at -30,20 misses it. Rows searched: every `input.json` in `avm1`, `avm2`, `regression`. Only `avm1/frame_size_translated_{negative,positive}` start elsewhere, and they are AVM1. The other suites were not searched: `from_*` and the small ones were not downloaded.

**4. Cursor.** The nearest button above the mouse decides, as in Ruffle's source. For `enabled = false` that is Ruffle's rule for clips, not a capture. `Mouse.registerCursor` pictures show as the arrow.

**5. Touch, for the maintainer.**

| | today and by default | with `touch-action: none` on the canvas |
|---|---|---|
| tap | a click | a click |
| drag | scrolls the page | drags in the movie |
| a phone whose screen the movie fills | can scroll past | cannot |

Ruffle sets it on its canvas. I would set it on the game pages, where a drag is part of the play, and leave it off where a movie sits in a longer page. It is one CSS line in a template and needs no build.

## With the prototype

`w1-button-events-prototype.patch` still applies to master, and its patch and this one meet in two places: both add a block before `tagMain` in `swf.c`, and both rewrite the cursor in `tag.c`. `render_webgpu.c` merges by itself. **Use `w2-browser-input-prototype-rebased.patch`** on top of this one; it applies cleanly, and the wheel sits in the prototype's queue, in order with the mouse. Played: the ten fixtures (table), `run.js` for AVM1 32 of 32, and whole files sent between two frames (`cover`, `enabled`, `let_go`, `menu`, `order`, `switch`): all equal.

That last test found a fault in my first version, which told two events with the same time stamp apart badly and dropped one. Fixed before these numbers.

## Graded checks

Clean master `9255b79e` against this patch, same box, 29 tests in both modes. **No difference, no failure.**

| suite | tests | graphics before / after | no-graphics before / after |
|---|---|---|---|
| avm1 | `edittext_hscroll`, `edittext_onscroller`, `edittext_scroll`, `focus_mouse`, `frame_size_translated_negative`, `mouse_events_visible_enabled`, `mouse_listeners`, `mouse_pos`, `mouse_wheel_enabled`, `use_hand_cursor` | 10 / 10 of 10 | 10 / 10 |
| avm2 | `edittext_mousedown`, `edittext_scroll_event`, `flash_ui_mouse_cursor`, `mouse_click_events`, `mouse_pick_avm1_root`, `mouse_pick_scroll_rect`, `mouse_wheel_events` | 7 / 7 of 7 | 7 / 7 |
| regression | the ten `avm1_mouse_*`, `avm1_scrolled_hits`, `avm1_scrolled_mouse` | 12 / 12 of 12 | 12 / 12 |

`gcc -E` of the changed files, master against patch, in both modes: `render_webgpu.c`, `swf.c`, `tag.c` are identical. `action.c`, `avm2_display.c` and `avm2_text.c` differ only in `Mouse.hide` and `Mouse.show` (same result, they now set a flag), helpers split out of `actionDispatchMouseWheel` and `mcIsEnabled`, and functions only browsers call. The full canary was therefore not run. Eight of its text and mouse tests were: 14 pictures, all identical.

`verify_output.py --wasm`: `regression/avm1_mouse_let_go` COMPILE_FAIL before, WASM_BUILT after; `avm2/mouse_wheel_events` WASM_BUILT after. The option only builds.

## EXPECTED-FLIP LEDGER

| axis | expected |
|---|---|
| trace, `graphics` | none |
| trace, `no-graphics` | none |
| pixels | none |

## Not finished

| | how to finish |
|---|---|
| `build_test.sh graphics/three_boxes` | not built: its SWF needs `swfmill`. `build_child_probe.sh`, used here, has the same flags |
| The recompiler page with its own compiler | after the deploy: `tools/browser-test/live_recompiler_run.py` with an AVM2 fixture |
| Firefox, Safari, a real phone, a real second window for `blur` | by hand with the pages of `input_probe/build.sh` |
| Item 3 in graded builds | the capture below; then move `live_mouse_origin` to the file queue as well |

## New unclaimed leads

1. **Keys stay down after `blur`** in browsers: the `keyup` goes to the other window, as the `mouseup` did.
2. **`Event.MOUSE_LEAVE`**, and the roll out when the mouse leaves the canvas, are never told in browsers.
3. **AVM1 `hscroll` in browsers** is held to a stored `maxhscroll`, the same fault as `scroll` had.
4. The wheel does not reach an AVM1 movie loaded by an AVM2 one.
5. No hand over a link in a text field, AVM1 or AVM2.
6. Nothing builds the `docs/recompiler` hosts before a deploy, which is how the AVM2 one could break unseen.

## LOCAL ORACLE REQUESTS

**FLASH, trace with the mouse:** `w2-browser-input/requests/avm2_mouse_origin/`, playing its `input.json` after the line `ready`. The SWF is not in git (`*.swf` is ignored there): `python3 tools/browser-test/input_probe/make_movies.py SWFRecomp/build/origin` makes it as `avm2_wheel/test.swf`, the same bytes every time (sha256 `66395463a101...`). AVM2, frame rectangle from -30,20, size 300 x 200; positions in the file count from the window's top left. Wanted: the trace. It answers two things.
- `down` and `up` print `stage.mouseX stage.mouseY`: is the first one `120 200` (start added) or `150 180`? With the start added, the second press also prints `press hand`.
- `wheel`: the `delta` for one notch, if the player's window takes a wheel event.
