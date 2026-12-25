Status: FINAL. Base: origin/master `e9ecbed1` (holds the third delivery of `w2-enterframe-goto`).

# s33 w7-event-order: order of loads and mouse events, hit tests in the frame of a move (AVM1)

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

## New unclaimed leads

1. **A clip with only clip events hides nothing.** `onClipEvent(rollOver)` clips are each tested alone, so two that overlap both hear a roll, and one does not cover a button below it (`dispatch_clip_event_roll_dl`, `ng_roll_pick_candidate`). No capture yet.
2. **`onClipEvent(releaseOutside)` never fires,** and `release` fires wherever the button is let go (`dispatch_clip_event_release_dl`). Read in the code; my movies only let go on the clip.
3. **The recompiler drops `TrackAsMenu`** of DefineButton2 (`swf.cpp`). Which buttons can be entered with the button held is now told from the conditions of their actions and from `trackAsMenu`.
4. A dragged clip in a parent that moves by itself: we now leave it until the next mouse event, as the captures say for a resting mouse. The case itself was not captured.

## LOCAL ORACLE REQUESTS

None. All three batches were answered.

Ruffle checkout used for the mirrors: `406411b2570d542934b45c2adad69d8db9bf4a5f`.
