SECOND DELIVERY. Base: origin/master `6cfe5341`, which holds the first. `w7-event-order.patch` holds the second only.

# s33 w7-event-order, second delivery: what the mouse is on, letting go, menus (AVM1)

## Verdicts

| lead | verdict |
|---|---|
| 1. what hides what | **DONE**, matches both captures. One clip or button takes the mouse. A clip with any mouse clip event covers what is below it and what is in it. |
| 2. `releaseOutside` of clip events | **DONE**, matches both captures. `release` comes only on the clip itself, `releaseOutside` everywhere else. |
| 3. `TrackAsMenu` | **DONE**, matches both captures. The recompiler emits the flag; a script's `trackAsMenu` wins over it, on or off. |
| 4. dragged clip in a parent that moves | **NO CHANGE.** We already do what Flash does: the clip rides along until the next mouse event. No golden, as the capture is a race; numbers below. |

No row was lost in 507, in either mode.

**CI modes: `graphics` and `no-graphics`** (`swf_core.c` is touched). `categories=all` is enough by the rule. The recompiler emits one new call, `tagSetButtonMenu`, for a button with the flag; besides my fixture, two mirrored movies have such a button (`avm1/movieclip_state_values`, `avm2/simplebutton_properties`). Both were run and are as in CI.

## New files

`ruffle-tests/tests/swfs/regression/avm1_mouse_cover`, `avm1_mouse_let_go`, `avm1_mouse_menu`: each `test.swf`, `test.toml`, `input.json`, `output.txt`. Goldens are the `.1` captures, unedited; the `.2` captures are equal.

The `input.json` of two of them differs from what was sent for capture, the movies do not. My request had moves to the point where the mouse already was, which an X server does not report, and two releases at a point it had not been moved to, which `xgrab` reaches with a move. The files now say what the pointer did.

Also in the patch: `regression/README.md` (three rows) and the policy entry of the first delivery (three points).

## Headline rows, same box

Matching lines of expected lines, the same in both modes. "Before" is clean origin/master `a9af2899`; what has landed since does not touch the mouse.

| row (`regression/`) | before | with the patch |
|---|---|---|
| `avm1_mouse_cover` | 21 / 162, fails | 162 / 162, passes |
| `avm1_mouse_let_go` | 166 / 201, fails | 201 / 201, passes |
| `avm1_mouse_menu` | 26 / 335, fails | 335 / 335, passes |

These three and the eleven headline rows of the first delivery were run again on the final tree: all pass in both modes.

## Expected-flip ledger

- **Trace, both modes:** the three new rows, passing. No other flip from this patch. Against the results committed with `6cfe5341`, every one of the 460 rows that CI also has is the same in both modes.
- **Pixels:** none.

## What Flash does

- **One target.** The topmost clip or button takes the mouse. A clip counts as soon as it has one of the mouse clip events (`onClipEvent(rollOut)` alone is enough) or a mouse method. It covers clips and buttons below it and inside it. `mouseMove` and `enterFrame` events do not make it count, nor does an invisible clip.
- **Letting go.** The pressed clip gets `release` when it is under the mouse and not covered, else `releaseOutside`, then its method. A clip that its own press handler takes away gets `dragOut` at once.
- **Menus**, with the mouse button held. When a menu or nothing was pressed, each menu the mouse comes on is entered (`dragOver`, `onDragOver`, `on(idle to down)`) and left (`dragOut`, `onDragOut`, `on(down to idle)`, but not `on(dragOut)`), and the one it is let go on gets the release. One that was left gets no `releaseOutside`. When something else was pressed, no menu is entered.
- Button conditions 0x80 and 0x100 do not make a menu. The first delivery took them for a sign of one; that is gone.

## Lead 4: the numbers

`w7_mouse_carry`, 126 lines. We differ from run 1 in 10 lines and from run 2 in 2; the runs differ from each other in 12.
- What varies is whether `onEnterFrame` after a move sees the clip before or after it followed the mouse. We always follow first.
- In run 1 the clip also followed once without a traced move, after its parent had moved (`f11`), and the lines after it carry that on. In run 2, and at every other move of a parent in both runs, it rode along, as ours does.

So the rule is the same and the rest is timing. I would not add a row for it.

## What changed

| file | change |
|---|---|
| `action.c` | `actionMousePick`, `actionMousePicked`: one pick for clip events and methods, repeated without getters after the handlers of a press or release. `takesMouse`, `actionTracksAsMenu`, `actionDispatchMCPressPicked` |
| `tag.c` | `clip_mouse_events` replaces the separate walks for press, release, roll and copies, and their own hit tests. `g_mouse_captured`, `btn_tracks_as_menu`, `btn_state_away`, `tagSetButtonMenu` |
| `swf_core.c`, `input_events.c`, `swf.c` | `tagMousePress` now does `onPress` too |
| `swf.cpp` | reads `TrackAsMenu`, emits `tagSetButtonMenu` |

**Live browser arm:** changed. `tag.c`, `swf.c` and `action.c` pass a syntax check with that arm on; nothing was linked (no `emcc`). Please link it and try a menu button there. Buttons are still looked at once a frame, so in that build a button that is no menu can still be entered with the mouse button held.

An AVM1 movie under AVM2 still gets no mouse clip events, as before; its clips that have them now cover others in the pick.

## Checks

| check | result |
|---|---|
| 507 rows (loads, mouse, hits; every movie with clip events; every row with `input.json`), recompiled, no-graphics | 502 pass; the other five are as in CI |
| the same 507, graphics | the same five, no loss |
| pictures of the 57 rows of these that have one | 53 pass; `Video-EmbedSquareTest` is a known failure; `mouse_events_visible_enabled`, `stage3d_texture` and `away3d_advanced_shallow_water_demo` fail with the same pixel counts on clean master |
| render canary, 19 standing rows, against clean master, recompiled | 42 pictures, all identical |
| AddressSanitizer (`detect_leaks=0`), six mouse rows and three others | clean |
| 119 AVM1 rows with `input.json`, after the merge with `95c0fdc5`, no-graphics | 118 pass, `ButtonPropertiesTest` as in CI |

The five: `avm1/movieclip_hittest_shapeflag`, `avm1/movieclip_library_state_values`, `avm2/avm1_root`, `misc-ming.all/ButtonPropertiesTest`, `mixed_avm/avm1_loads_avm2`. The 507-row gates and the canary ran on the merge with `a9af2899`; the full suites were not run here.

## New unclaimed leads

1. **Two buttons with methods that overlap:** `onRollOver` and `onPress` of a button ask its own hit area only, not whether another button covers it (`actionDispatchMCRoll`, `is_button_mc`). Its `on()` actions are right. Not captured.
2. `enabled = false` on a clip with clip events or `trackAsMenu`: not captured.

## LOCAL ORACLE REQUESTS

None. All four batches were answered.

---

# First delivery (on master as `234836988`)

## Verdicts

| item | verdict |
|---|---|
| 1. several loads in one script | **DONE.** Every capture is matched, line for line. |
| 2. `hitTest(x, y, true)` in the frame of a move | **DONE.** Every capture is matched; the red row passes. `_droptarget` follows the same rule. |
| 3. order of mouse events | **DONE.** Exact where Flash is stable. Where rolls stand among the calls of `Mouse` listeners is a race in Flash (three runs of one movie differ); we put the listeners first. |
| 4. bounds of an empty clip | **DONE, but for a rounding.** `w5_empty_bounds` is exact. In `w7_empty_bounds` 34 diff lines remain, each at most 1.6 px off in 20 million, all in turned clips nested in turned clips. |
| 5. `arrayTrackKey` | **DONE.** Linear. A movie that grows an array by key: 8,000 entries 0.23 s before, 0.01 s now; 32,000 entries 1.83 s before, 0.07 s now (run time on this box). |

No row was lost in the 357 I ran, in either mode where both were run.

**CI modes needed: `graphics` and `no-graphics`** (`swf_core.c` and `tag_stubs.c` are touched). `categories=all` is enough by the rule: no recompiler and no AVM2 file is changed. `mixed_avm` and `avm2` rows with an AVM1 movie inside pass through changed code (loads, mouse); I ran them, see below.

## New files

Ten fixtures in `ruffle-tests/tests/swfs/regression/`, each `test.swf`, `test.toml`, `output.txt`; the `loads` ones also `child.swf`, the `mouse` ones also `input.json`:

`avm1_loads_clips`, `avm1_loads_levels`, `avm1_loads_when`, `avm1_loads_first`, `avm1_hit_moves`, `avm1_hit_events`, `avm1_mouse_order`, `avm1_mouse_resting`, `avm1_mouse_drag`, `avm1_empty_bounds_seen`

All goldens are Flash Player 32 captures, unedited, named in the README rows. Beside this report: `w7-event-order/make_probes.py` and `w7-event-order/probes/` (13 movies). **The SWFs are binary: take the fixtures from the branch or apply the patch with `git apply` (it is a `--binary` diff).**

Also in the patch: `regression/README.md` (ten rows, two edited) and `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end).

## Headline rows, same box

Matching lines of expected lines. Both modes give the same numbers.

| row (`regression/`) | clean origin/master | with the patch |
|---|---|---|
| `avm1_root_place_after_loaded_movie` | 6 / 7, fails | 7 / 7, passes |
| `avm1_loads_clips` | 136 / 240, fails | 240 / 240, passes |
| `avm1_loads_levels` | 89 / 238, fails | 238 / 238, passes |
| `avm1_loads_when` | 86 / 129, fails | 129 / 129, passes |
| `avm1_loads_first` | 30 / 43, fails | 43 / 43, passes |
| `avm1_hit_moves` | 60 / 78, fails | 78 / 78, passes |
| `avm1_hit_events` | 63 / 73, fails | 73 / 73, passes |
| `avm1_mouse_order` | 8 / 338, fails | 338 / 338, passes |
| `avm1_mouse_resting` | 56 / 168, fails | 168 / 168, passes |
| `avm1_mouse_drag` | 3 / 49, fails | 49 / 49, passes |
| `avm1_empty_bounds_seen` | 1 / 7, fails | 7 / 7, passes |

## Expected-flip ledger

**Trace, both modes**
- fail to pass: `regression/avm1_root_place_after_loaded_movie`
- new and passing: the ten fixtures above
- **not mine:** `regression/avm1_loaded_clips_order` also turns green against the committed results. It passes on clean master already (w2's delivery); the committed results are older.

**Pixels:** no flip expected.

## What Flash does

**Loads.** One slot in a tick, after the frame scripts and `onEnterFrame`:
1. `onLoadInit` of the last tick's loads, newest first;
2. the events of the `loadClip`s that are due, oldest first, `onLoadError` in its place among them;
3. the frame 1s of all movies, newest first: `loadMovie` and `loadClip`, clips and levels alike.

A load arrives in the tick that asked for it, but a load of the root's first frame a tick later. Of two loads into one clip both fire their events, and only the later one runs and gets `onLoadInit`. Two captures of each movie are equal, so none of this hangs on the disk.

**`hitTest(x, y, true)`.** The point has to be in the present box *and* on the shape where it was last drawn, at every nested clip. So a clip that a tag moves onto the point is not hit until the next tick, and one that moves away is missed at once. It holds for tags, parents, gotos and scripts, turned and scaled. The forms with two arguments, with `false` and with a clip take the new place. No event of the same tick sees the new place first.

**Mouse.**
- `mouseMove`, `mouseDown`, `mouseUp`: clips newest first, each its `onClipEvent` and then its method; `_root` last (`_root.onMouseMove` never ran here before); then the listeners in the order they were added.
- Then releases, then every rollOut, then every rollOver, across clip events, `on()` and methods.
- With the button held down, no clip but the pressed one is entered. When it is let go outside, `onReleaseOutside` is followed at once by `onRollOver` of what is there.
- **A resting mouse** is looked up again every frame by the `hitTest` rule, once it has moved: `onRollOut` in the frame of the move, `onRollOver` a frame later. We fired nothing.
- **A dragged clip** follows after the handlers of the move, and `_droptarget` is renewed then and at no other time. `startDrag` moves nothing until the mouse moves.

**Empty bounds.** The point 0x7FFFFFF (twips) goes through each matrix up to the stage and back through that of the target, rounded as 16.16 at each step.

## What changed

| file | change |
|---|---|
| `action.c` | `deliverLoads`, `actionDeliverLoads` replace the three load drains; `htPrevWorldMatrix`, `htEntryBoxHas`; `actionDispatchMCRoll`, `actionDispatchMCReleasePart`, `actionDragTo`; `emptyBoundsSeenFrom` |
| `tag.c` | `dispatch_clip_event_flag` takes the methods along; `tagMouseRoll`, `tagMousePress`, `tagMouseRest`; `btn_held_from_elsewhere`; the drop target asks where a clip was drawn |
| `tag_stubs.c` | `ng_htGateMoved`: present box and drawn shape |
| `swf_core.c`, `input_events.c`, `swf.c` | call the above; the copies of the event order are gone |
| `object.c` | a hash over the keys of an array from 32 keys on |

**Live browser arm (`swf.c`):** changed, and **not built**: there is no `emcc` on this box. `swf.c`, `tag.c`, `tag_stubs.c` and `action.c` pass `gcc -fsyntax-only` with that arm switched on. Three things to know there:
- `Mouse` listeners now get `onMouseMove`; that arm never called them.
- The look-up under a resting mouse is left out, for its cost in every frame.
- A `DefineButton` keeps its old timing, as its state is sampled once a frame in `tagShowFrame`. So an `on(rollOver)` can still come after the `onRollOver` of a clip.

## Checks

| check | result |
|---|---|
| 343 rows on loads, mouse, hits and bounds, no-graphics | 340 pass, 2 `ruffle_matched`, 1 fails; no loss against the committed CI results |
| the same 343, graphics | no loss in traces |
| pictures of the 48 rows of these that have one | all pass but two: `misc-ming.all/Video-EmbedSquareTest` (marked as a known failure) and `avm1/mouse_events_visible_enabled` (3,610 pixels, the same number on clean master) |
| 14 more `avm2` and `mixed_avm` rows with an AVM1 movie, no-graphics | all as in CI (`avm2/avm1_root` and `mixed_avm/avm1_loads_avm2` fail there too) |
| render canary, 19 of the standing rows (loads, input, a spread of AVM1), before and after | 42 pictures, all identical |
| AddressSanitizer on the eleven headline rows | clean, with `detect_leaks=0`; with leak checks on, script strings alive at exit are reported |

The failing row in both modes is `avm1/movieclip_hittest_shapeflag`, 334 of 338 lines, as in CI. The rest of the canary set and the full suites were not run here.

## Not finished

- **Empty bounds of nested turned clips** (34 lines, `w7_empty_bounds`). Completion: find the rounding of the product of two turned matrices; the capture is in `wave-7-captures/w7-event-order/`, the code is `emptyBoundsStep`.
- **Browser build.** Completion: `bash SWFRecomp/scripts/build_test.sh graphics/three_boxes wasm --graphics` on a box with `emcc`.

## New unclaimed leads (all four are settled by the second delivery)

1. **A clip with only clip events hides nothing.** `onClipEvent(rollOver)` clips are each tested alone, so two that overlap both hear a roll, and one does not cover a button below it (`dispatch_clip_event_roll_dl`, `ng_roll_pick_candidate`). No capture yet.
2. **`onClipEvent(releaseOutside)` never fires,** and `release` fires wherever the button is let go (`dispatch_clip_event_release_dl`). Read in the code; my movies only let go on the clip.
3. **The recompiler drops `TrackAsMenu`** of DefineButton2 (`swf.cpp`). Which buttons can be entered with the button held is now told from the conditions of their actions and from `trackAsMenu`.
4. A dragged clip in a parent that moves by itself: we now leave it until the next mouse event, as the captures say for a resting mouse. The case itself was not captured.

Ruffle checkout used for the mirrors: `406411b2570d542934b45c2adad69d8db9bf4a5f`.
