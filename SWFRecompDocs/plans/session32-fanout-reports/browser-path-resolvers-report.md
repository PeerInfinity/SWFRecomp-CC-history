# s32 browser-path-resolvers: path lookup, dropped children and dragging in the browser

On `master`: `4881b9bb2` (runtime, browser-only), `35b262efc` (Flash oracle mouse replay), `e59feaf2a` (one-frame movies,
browser-only, plus the docs). The coordinator landed the native change (§4) as
`966510082`.
No CI was dispatched.

## Verdicts

| Item | Verdict |
|---|---|
| 1. `string_paths_other` | Done. Equal to its golden; so is every other `string_paths_*` and `target_path*` row |
| 2. Children a looping sprite drops | Done. `action_execution_order_test12` equal |
| 3. `startDrag` | Done, with real mouse drags in Chrome. `_droptarget` is written too |
| 4. `unload_movie_removed_clip_targets` | Already equal before this session's port; nothing to port |
| Not in the brief | A one-frame movie that only waits for a click was dead in the browser. Fixed |
| Not in the brief | In every build, a clip dropped off-centre could not be picked up again. Fixed (`966510082`) |

## 1. Paths and variables

Line numbers are at `4881b9bb2`. In `action.c` the gates in `resolveSlashPathToMCImpl` (line 24387), `actionGetVariableImpl`
(56057) and `actionSetVariable` (57932) are gone, and with them the browser's own resolver (59 lines).

| Row | Browser before | After |
|---|---|---|
| `string_paths_other` | line 18 (removed clip still resolves) | equal (35 lines) |
| `string_paths_hidden` | line 12: a path to a shape gave the shape, not its clip | equal (54) |
| `path_string` | line 9: `undefined` for `clip2` variables and for paths ending in a clip | equal (237) |
| `target_paths_swf4` / `swf5` / `swf6` | line 178 / 746 / 746 | equal (818 / 854 / 854) |
| `string_paths_eval` | nothing printed (§5) | equal (3) |

Equal before and after: `string_paths_{basic,eval2,keyevents,reference_launder,timer,unload,variable_alias,variable_scopes}`,
`target_path`, `slash_syntax`, `getvariable-v6`, `get_variable_in_scope`, `set_variable_scope`, `set_target_2_swf6`,
`removed_target_clip_scope`, `removed_base_clip_tell_target`, `target_clip_removed`, `unload_nested_child`,
`avm1_{loaded_shell_root_lookup,onunload_setvar_scope}`. `tell_target` and `unload_movie_removed_clip` are equal after; their
"before" build did not load (§7).

## 2. Children a looping sprite drops

The wrap in `advance_sprite_frames_impl` (`tag.c`) queued their unloads in the native builds only. The block and its helper
`lb_skip_surviving_child` now compile everywhere. `action_execution_order_test12`: line 10 (three unload lines missing)
before, equal after. Still equal: `action_execution_order_test10`, `avm1_two_frame_loop_rate`, `looping_child_swf9`,
`avm1_child_timeline_loop`, `avm1_rewind_ratio_instance_number`, `avm1_attached_one_frame_enterframe`.

## 3. Dragging

`dragMoveBegin`, `dragMoveUpdate`, `actionStartDrag`, `actionEndDrag` and the `_droptarget` functions in `action.c` and `tag.c` now
compile for the browser, and `swf.c`'s mouse-move branch sets the drag point as `input_events.c` does.

| Row, replayed with a real mouse | Browser before | After |
|---|---|---|
| `drag_drop` | 2 of 10 lines | equal |
| Gnash `DragDropTest` | not measured | equal (44) |
| `hitarea_remove_owner_drag` | 8 of 10 lines | equal |
| `droptarget_scripted` (no golden) | empty | `/b`, as native |
| `avm1_drag_pick_up_again` (new) | 1 of 7 lines | equal to Flash Player 32 |

`mouse_drag_test` is equal before and after.

## 4. Every build: a clip dropped off-centre cannot be picked up again

`dispatch_clip_event_press_dl` and `dispatch_clip_event_roll_dl` (`tag.c`) hit-tested the last dragged clip as if it were at the
pointer, so after a drop off the clip's centre the next `on(press)` missed it. Flash Player 32 finds the clip where it was
dropped (two identical captures). Every build now uses the clip's own position. New fixture: `regression/avm1_drag_pick_up_again`
(native failed it before).

**Checked on the branch before it landed (`8880a4ed4`), both native modes, 7 of 7 pass:** the fixture, `drag_drop`, `DragDropTest`, `hitarea_remove_owner_drag`,
`mouse_hover_events_while_dragging`, `drag_over_from_outside`, `mouse_drag_test`. No corpus run.

**Expected on grading:** +1 (the fixture).

The capture used a new option: `tools/flash-oracle/run_trace.py --mouse` replays the left-button events of `input.json` in the
projector. `avm1/hitarea_remove_owner_drag` replayed this way is byte-identical to its golden.

## 5. Browser: a one-frame movie that waits for a click was dead

`tagMain` left its main loop once nothing was left to run. The loop after it keeps sprites going but sends scripts no mouse or
key event. So a one-frame movie whose clip has only an `onPress` never reacted. Native waits for its queued input; the browser
has a user instead, so it now stays in the main loop (`swf.c`).

`string_paths_eval`, `mouse_hover_events_while_dragging` and `drag_over_from_outside` printed nothing before; all three are equal
now. `drag_drop` and `hitarea_remove_owner_drag` were re-run on this build and are still equal.

## 6. `unload_movie_removed_clip_targets`

Equal (14 lines) on the base build `f774a5165` as well as with the port. The earlier session saw most lines missing. The likely
cause is that attached one-frame clips never got `onEnterFrame` in the browser, which `363f5cc96` fixed; not bisected.

## 7. Checks

- **Native unchanged** by `4881b9bb2` and `e59feaf2a`: preprocessed `action.c`, `tag.c`, `tag_stubs.c`, `swf.c` and `swf_core.c` have
  the same md5 as without them in three define sets (no-graphics, graphics, graphics with child movies), no preprocessor errors.
- **Browser:** 46 rows, each built from the generated C of the base and run in headed Chrome. The "before" builds are `f774a5165`;
  the "after" builds are the port on `b2dad8083` (4 of them on `f774a5165`), 22 with the §5 edit and 24 without it.
- **Still different:** `path_format_test` prints one extra stderr line ("Failed to place object at depth 21"), before and after.
- **No "before" result:** `tell_target` and `unload_movie_removed_clip`: that build was linked at `-O1`, which Chrome refuses
  ("local count too large"). `DragDropTest` was cut off by a time limit.
- **Probe fixes:** the replay now waits until the movie ticks before the first event, and up to 45 s for each step. Without that, a busy
  machine merges two clicks into one tick and `DragDropTest` fails at line 4 for no reason in the runtime.
- **N:** 984 trace lines, identical to the reference.
- **Doodle Jump, real GPU (Windows Chrome), PLAY clicked, 3 runs each:** the game starts and runs at 20 ticks per second, as in this
  morning's build; longest gap 60 to 90 ms against 60 to 68 ms (the 90 is the first load). Under software rendering it
  stops after PLAY for about 21 s, this morning's build for 12 to 16 s (two runs each, busy machine). The real GPU shows no such stop.
- **A game that loads a child movie:** local wrappers load Doodle Jump and Snake into a clip. Both load and draw, and the Doodle Jump
  title animates. **Clicks on their buttons do nothing, on the base build either:** a gap that was there before.
- N and Doodle Jump were built from `e59feaf2a` without `966510082`; the wrappers from the same tree or the commit before it.

## 8. Gate inventory

357 sites after `966510082`, 95 flagged: 5 `OPEN` (focus rectangle; legacy charsets in ByteArray, four sites), 72 closed, 18 `unprobed`.

## Next

1. `dlr_rebase_queue_cb` and `dlr_scrub_queue_cb` (`tag.c`), the two memory-safety gates: a display list that grows can leave
   queued constructors with a stale pointer.
2. Clicks inside a loaded movie: PLAY in Doodle Jump and SLUG in Snake do nothing when the game is loaded into a clip in the
   browser. Cause unknown; not checked natively.
3. The other 16 `unprobed` gates, one probe movie each.
