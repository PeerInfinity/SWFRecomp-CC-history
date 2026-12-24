# s31 browser-root-wrap: the browser's root loop wrap, and what is still CI-only

Commits on `master`: `95b8dc072` (runtime, browser-only), `c91f7a433` (gate inventory and its tool).
No local branch: nothing changes native code. No CI was dispatched.

## 1. Root loop wrap: hypothesis proven, ported

**Mechanism.** At the root's natural end-of-movie wrap with later-frame clips still on the display list, the test
builds set `g_pending_natural_wrap_promote` and let the next tick replay frame 1 as a backward goto, so clips that are
also on frame 1 survive with their script-written state. That code was `OFFSCREEN_RENDER`-only. The browser took the
light path (`ng_display_clear_after` at the end of the tick), which placed the survivors again from scratch.

**Change.** `SWFModernRuntime/src/libswf/swf.c`, `tagMain` and two file-scope statics: the declarations, the
top-of-tick consumption, both close-outs, the promotion itself, and the light path's skip now compile in every `swf.c`
build. `tag.c` and `tag_stubs.c` are not touched.

**Native proof.** Preprocessed `swf.c`, `swf_core.c` and `tag.c` have the same md5 before and after in no-graphics,
graphics, and graphics with the `MAX_FRAMES`/`SWF_BYTES_LOADED` defines. Repeated on `c91f7a433`, where the insane test was also rebuilt and passes in the
browser. The other browser rows and games were run on `c98bbca66` plus the port, not on current master.

| Browser check | Before | After |
|---|---|---|
| `place_and_remove_object_insane_test` | 3 FAILED | equal to the golden (22/22), 1 promotion |
| 18 other looping or rewinding rows | not run | equal to their goldens |
| `simple_loop_test`, `text-bind` pixels | - | same frame sequence as before |
| Snake, two full title/play/game over/title cycles | works | same display lists |
| N | 984 lines | 984 lines, identical to before and to the earlier reference |
| Doodle Jump, root-frame log | reached frame 1 at tick 4, 4/4 | same, 4/4 |

Limits of that evidence:
- Of the rows with a trace, only the insane test, `place_and_remove_object_test` and `default_names` take the new path.
  `simple_loop_test` (3 promotions) and `text-bind` (13) take it too but print nothing, hence the pixel check.
- Snake, one screenshot region differed because the two runs were captured one frame apart.
- Input: the browser dispatches pointer and key events after the top-of-tick consumption, so a handler on the wrap
  tick runs while `catch_up_backward` is 1. No probe covers it.

**Overturned:** the brief (and the comment in `swf.c`) had Snake's restart as a natural wrap. It is a goto from frame
index 56 to 3 and promotes nothing. The comment now says so.

## 2. Gate inventory

`SWFRecompDocs/reference/browser-wasm-gate-inventory.md`: 387 sites, 121 where the browser lacks code. Verdicts: 32
open, 71 closed, 18 unprobed. `tools/gate_inventory.py` now keys verdicts by gate content, not line number, so they
survive unrelated edits.

**The ladder should go on.** Browser rows that differ (run on the ported build; except for
`string_paths_variable_scopes` they were not run on the old one):

| Gap | Rows |
|---|---|
| `setTextFormat`, `replaceSel`, `replaceText` do nothing | `textfield_set_text_format_args`, `edittext_set_text_same`, `selection`; `replaceText` by reading |
| `LoadVars.onData`, `LocalConnection.onStatus` never fire | `lv_ondata_type1_args`, `lc_onstatus_type1_args` |
| `call("/mc:frame")` runs in the root | `call` |
| Loaded movies: shell `enterFrame`, `_root` lookup, MovieClipLoader events | `avm1_loaded_shell_consumers_seq`, `avm1_loaded_shell_root_lookup`, `avm1_mcl_load_tick` |
| Looping sprite drops children without an unload | `action_execution_order_test12` |
| `_droptarget` never written | `droptarget_scripted` (earlier session) |

Differ, cause not traced to a gate: `string_paths_other`, `string_paths_variable_scopes` (prints nothing, before and
after), `unload_movie_removed_clip_targets`, `stage_object_properties` (`_width` 702.150024), `clone_sprite_types`
(video clip has no name). The two `lc_`/`lv_` runs also logged WebGPU errors for a texture 4294967258 wide,
unexplained.

## Next

1. Text-field methods (`actionCallMethod`: `setTextFormat`, `replaceSel`, `replaceText`): three gates, three failing
   rows, any game with formatted text can hit them.
2. The LoadVars / LocalConnection / sound-complete / NetStream pumps missing from the browser loop (`swf.c` tagMain).
3. Loaded-movie group.
4. `string_paths_variable_scopes`: find why an attached clip's `onEnterFrame` prints nothing.
5. `ng_runPendingRootGoto` (`swf.c`) skips `actionRewindCleanup` in the browser on the grounds that it is not defined
   there; it is. Unprobed.
