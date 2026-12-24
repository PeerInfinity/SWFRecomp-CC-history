# s31 browser-loaded-movies: loaded movies and `call()` now work in the browser

On `master`: `963ffaea2` (browser-only; preprocessed native sources unchanged). Local branch, not pushed:
`local/s31-attached-clip-enterframe` @ `d02ac0d8c` (native change, needs a graded run; see §3). No CI was dispatched.

## 1. Loaded-movie group: done

Three separate gates, each hiding one row's behaviour:

| Row | Before (first wrong line) | Cause | After |
|---|---|---|---|
| `avm1_mcl_load_tick` | line 3: no MovieClipLoader event at all, `h._currentframe` stays 0 | `tagMain` never moved queued loads to the current tick while the movie played | equal (15 lines) |
| `avm1_loaded_shell_consumers_seq` | line 4 | `ng_dispatch_loaded_shell_enterframe` (`tag.c`) and its call in `actionAdvancePlayingLevels` (`action.c`) were gated | equal (12) |
| `avm1_loaded_shell_root_lookup` | line 1 | `_root.x` and `/x` searched the loaded movie's display list, not the root's | equal (4) |

- The tick-top block in `swf.c` `tagMain` (deferred unloads, pending removals, dead-slot reclaim, load promotion) now
  compiles in every `swf.c` build. The browser's partial copy is deleted.
- The root lookup needed three edits in `action.c` (`resolveSlashPathToMC`, `actionGetMember`, and the
  `ROOTDL_PUSH`/`ROOTDL_POP` macros, which the browser defined as `0`) and one in `swf.c` (`swfStart`: the root clip had
  no `display_obj`; its `url` and byte size are set there too).

Visible effect: with Doodle Jump loaded into a clip, the hero on the title screen stood still. It now bounces.

## 2. `call("/mc:frame")`: done

`actionCall` had three gates, not two: sprite context, target path, label lookup. Row `call`: 48 of 49 lines and wrong
from line 19 before; equal after.

## 3. `string_paths_variable_scopes`: not a gate. Every build has the bug

A clip made by `attachMovie` is in no display list, so the pass that re-arms `onEnterFrame` never reaches it. If its
playhead does not move (one frame, or stopped), its handler ran on **one tick only** natively and never in the browser.
Flash Player 32 calls it on every tick. The corpus row passes natively because its movie needs only one call.

New fixture `regression/avm1_attached_one_frame_enterframe` (Flash Player 32 golden, five clips, four ticks):

| Clip | Flash | Native before | Browser before |
|---|---|---|---|
| Attached, one frame or stopped, on the root or inside another attached clip | ticks 2-5 | tick 2 only | never |
| Timeline child of an attached clip | ticks 2-5 | never | never |

The branch adds `ng_set_attached_enterframe_eligible` (`tag.c`; called from `tag.c`, `swf.c`, `swf_core.c`) and extends
`ng_promote_attached_playheads` (`tag.c`). With it, the fixture is equal to Flash in no-graphics, native graphics and
the browser, and `string_paths_variable_scopes` is equal in the browser.

**Expected on grading:** +1 (the fixture). A byte search of the AVM1, Gnash, Shumway, timeline, visual and regression
SWFs found 14 rows that contain both `attachMovie` and `onEnterFrame`. In both native modes
13 of them pass and `movieclip_library_state_values` stays `ruffle_matched`, all as in the current results. Those runs
used the fix on `da3470847`; on the rebased branch only the fixture was run (passes in both modes).
The search cannot see names built at run time or inside LZMA-compressed files.

## Checks

- **Native unchanged by `963ffaea2`:** preprocessed `swf.c`, `tag.c`, `swf_core.c` and `action.c` have the same md5 as
  `master` without it, in three define sets, with no preprocessor errors.
- **Other browser rows equal to their goldens (18, first port build, before the merge with `25c40b654`):**
  `avm1_loaded_{unload_deferred,bare_goto_seq,goto_play_deferred,order_create_vs_load,timeline_holder}`,
  `avm1_mcl_holder_totalframes`, `avm1_child_timeline_loop`, `avm1_parent_child_modify_place`, Shumway `moviecliploader`,
  `mcl_loadclip`, `mcl_getprogress`, `loadmovie_method`, `load_cancel_via_{unloadmovie,removemovieclip}`,
  `string_paths_{eval2,unload}`, `tell_target`, `frame_label_test`. They were not run on the build before the port.
- **The four target rows and both game smokes ran on the merged code that was pushed.** N: 984 lines, identical to the
  reference. Doodle Jump: one click reaches the game in 4 of 4 runs.
- **Game that loads a child movie:** no game we have does that locally, so two local wrappers load Doodle Jump and Snake
  into a clip. Traces equal before and after; Snake's pictures identical; Doodle Jump differs only by the bouncing hero.
- All of this is SwiftShader Chrome: valid for behaviour, not for speed.

## Noticed, not changed

- **Doodle Jump pauses longer after PLAY than it did in the November build** under software rendering: master with and
  without this port stops ticking for several seconds, then runs at about 30 per second; the November build pauses about
  one second. Not investigated, and not measured on a real GPU.
- `string_paths_other` still differs at line 18 (a removed clip still resolves by path). Its resolver gates in
  `resolveSlashPathToMCImpl`, `actionGetVariableImpl` and `actionSetVariable` are `OPEN` in the inventory.

Inventory after this session: 371 sites; of 109 flagged, 20 `OPEN`, 71 `closed`, 18 `unprobed`.

## Next

1. `string_paths_other`: the resolver gates named above.
2. Children a looping sprite drops get no unload (`action_execution_order_test12`).
3. `unload_movie_removed_clip_targets` (most lines missing, cause unknown).
