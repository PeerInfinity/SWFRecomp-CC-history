# s34 w3-mouse-speed: finding what is under the mouse

Status: final. Branch `fanout/w3-mouse-speed`, on master 38475b7f.

## Verdicts

1. **The time was in the search for handler names.** 87 % of all instructions of the bench went into `takesMouse`: seven names looked up in the clip's own chain and seven more in `MovieClip.prototype`, for every clip, many times a look.
2. **Repaired.** One mouse move over 1,600 attached clips costs 3.4 M instructions instead of 107 M (31 times less) in the no-graphics build. With the browser's arms of `action.c` and the replay of `w2-browser-input`, mode 1 costs 13.0 times less and mode 2 13.3 times less.
3. **The same events.** All 133 compared rows give the same trace in both modes, and 205 of 205 pictures are the same to the byte.
4. **AVM2 needs nothing.** One `mouseMove` over 1,600 sprites costs 1.35 M instructions, 1/80 of AVM1 before.
5. **The patch and `w2-browser-input-prototype-rebased.patch` apply together**, without conflict. `w2-browser-input.patch` itself has landed on master (38475b7f) and is merged here.
6. **Not measured:** milliseconds on a real GPU, and a build with emcc.

New files (all in the report directory, none in the runtime): `w3-mouse-speed/make_bench.py`, `w3-mouse-speed/make_bench_avm2.py`, `w3-mouse-speed/native_modes.py`. No fixture, no canary row.

## Where the time was

`make_bench.py OUTDIR [FRAMES]` makes `clips_400` and `clips_1600`: attached clips on a grid, some four deep, 40 with mouse methods, 10 buttons in an attached menu, a mouse move in every frame, and a press and release in every tenth. Counted with callgrind, `-O2 -g1`, no-graphics, 40 frames, whole run. The table was made with an earlier version of the generator (one level of holders, holders without an `id`).

| | whole run | mouse | `tagMouseRoll`, 40 calls | `tagMouseRest`, 38 calls |
|---|---|---|---|---|
| 400 clips, master | 2101 M | 2031 M | 1038 M | 850 M |
| 400 clips, patch | 160 M | 90 M | 46 M | 30 M |
| 1,600 clips, master | 8657 M | 8359 M | 4269 M | 3512 M |
| 1,600 clips, names only | 1659 M | 1360 M | 624 M | 321 M |
| 1,600 clips, patch | 587 M | 288 M | 138 M | 99 M |

Both versions grow in line with the number of clips. The trace is the same before and after, for both sizes.

Of the candidates in the brief:

| candidate | measured |
|---|---|
| handler search up the prototype chain, `takesMouse` for every clip | 87 % of all instructions: repaired |
| `ng_update_button_states_attached` | second: a world matrix for every clip, in every phase. Repaired |
| `ng_mc_pick_visible` | never among the first |
| boxes made from the whole subtree | only in the browser's arm, third there. Repaired within one walk |
| three walks (PICK, LEAVE, ENTER) | left as they are: a clip with nothing for a phase now costs a table read |

## What changed

- **`object.h`, `object.c`:** an object remembers whether it was ever given a mouse handler or a `__proto__` (`mouse_names`, set in `setProperty`, never cleared). `chainHasMouseNames` answers "none" from that without a lookup. If it cannot say none, the old lookup runs, so a getter runs as often as before.
- **`action.c`:** the answer for `MovieClip.prototype` is kept while no script runs. `actionDispatchMCRoll` passes over a clip without handlers when its inside mark cannot change in this pass. `actionCallMouseMethod` returns at once for a clip without a method. In the browser's arm the box of a clip is kept while no script runs (`mc_box_kept`).
- **`tag.c`:** `ng_update_button_states_attached` passes over a clip whose list has nothing for the phase (`btn_list_has`), before it makes a matrix. `clip_event_flag_add_methods` returns when no clip can have a method, and reverses a list that is in order instead of sorting it.

What is kept is tied to the number of the clip lookup index (`clipIndexGen`), which changes whenever a script ran. Getters of `hitArea` run where they ran before; that code is not touched.

**The self-check:** built with `-DSWF_MOUSE_PICK_VERIFY`, the handler names, the prototype's answer and the kept boxes are computed both ways, and a difference aborts with `mouse pick: ...`. It does not cover `btn_list_has`; the rows below do.

## With the replay of w2-browser-input

The modes exist only under `__EMSCRIPTEN__`, so `native_modes.py` lets a scratch tree play them natively. It follows the rule of `live_mouse_replay`: a look before a press, in the 3 frames after an event (mode 1) or in every frame (mode 2), and the cursor's pick. `action.c` was built with the browser's arms (`SWF_BROWSER_ARMS_TU=action.c`, graphics). `tag.c` stayed in its CI arms. 10 frames, a move in almost every one, mouse functions only, traces equal.

| clips | mode | master + w2 | with this patch | |
|---|---|---|---|---|
| 400 | 1 | 128.6 M | 12.4 M | 10.4 times less |
| 400 | 2 | 210.7 M | 19.2 M | 10.9 times less |
| 1,600 | 1 | 511.5 M | 39.4 M | 13.0 times less |
| 1,600 | 2 | 840.7 M | 63.1 M | 13.3 times less |

With the patch, mode 2 costs 1/8 of what mode 1 costs without it. That is an argument for `button_events=2`, Flash's own rule, as the default. The real-GPU run of N should decide it.

## Movies it does not help

- **Clips on the timeline** (`many_1600` of `w1-button-events`, 10 frames, no-graphics): 63.4 M before, 58.5 M after, same trace. They were cheap already, about 3.4 M a look.
- **AVM2** (`make_bench_avm2.py`, 1,600 sprites, a quarter of them deeper, 40 moves, no-graphics): 54.1 M for 40 events. 55 % of it is `stage_to_local`, which makes each sprite's matrix from the top again.

## Rows: clean master and the patch, same box

Every `avm1`, `from_gnash` and `regression` row with an `input.json` (110), and the mouse and button rows of `regression` without one (23). The before leg ran on 670c0037. The after leg ran on the patch merged with 38475b7f, which landed meanwhile. The runner's logs, which hold every trace difference, are the same line for line in both modes.

| suite | rows | before, both modes | after, both modes |
|---|---|---|---|
| regression | 50 | 50 pass | 50 pass |
| avm1 | 70 | 70 pass | 70 pass |
| from_gnash | 13 | 12 pass, 1 `ruffle_matched` | 12 pass, 1 `ruffle_matched` |

More legs over the same rows:

| leg | result |
|---|---|
| no-graphics with `-DSWF_MOUSE_PICK_VERIFY`, 133 rows | no abort, logs as on master |
| graphics with the browser's arms of `action.c`, 71 mouse, button and `hitArea` rows: 38475b7f against the patch with the self-check | no abort, logs the same. 8 rows fail on both sides (limits of that harness): `focus_mouse`, `tab_ordering_events_mouse`, `ButtonEventsTest`, `avm1_mouse_buttons`, `avm1_mouse_menu`, `avm1_mouse_menus_off`, `avm1_mouse_order`, `avm1_mouse_switch` |
| render canary: the 178 members from `avm1`, `from_gnash` and `regression` whose names do not start with `avm2` or `stage3d`, 38475b7f against the patch | 205 of 205 pictures identical, no status change |

The canary's other members (`avm2`, `visual`, `from_shumway` and the small suites) were not rendered: those suites were not downloaded here. CI grades them.

The headline rows one by one (72; the other 61 are in the sums above):

| row | no-graphics before | after | graphics before | after |
|---|---|---|---|---|
| `regression/avm1_attached_clip_button_click` | pass | pass | pass | pass |
| `regression/avm1_button_members_swf6` | pass | pass | pass | pass |
| `regression/avm1_button_members_swf7` | pass | pass | pass | pass |
| `regression/avm1_button_members_swf8` | pass | pass | pass | pass |
| `regression/avm1_button_members_swf9` | pass | pass | pass | pass |
| `regression/avm1_button_pick_order` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_hitonly` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_hitonly_control` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_named` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_named_control` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_over` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_over_control` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_two` | pass | pass | pass | pass |
| `regression/avm1_button_rewind_two_control` | pass | pass | pass | pass |
| `regression/avm1_button_textfield_path_binding` | pass | pass | pass | pass |
| `regression/avm1_drag_pick_up_again` | pass | pass | pass | pass |
| `regression/avm1_hitarea_claim` | pass | pass | pass | pass |
| `regression/avm1_inherited_button_handlers` | pass | pass | pass | pass |
| `regression/avm1_loaded_movie_buttons` | pass | pass | pass | pass |
| `regression/avm1_mc_button_unified_pick` | pass | pass | pass | pass |
| `regression/avm1_mouse_buttons` | pass | pass | pass | pass |
| `regression/avm1_mouse_cover` | pass | pass | pass | pass |
| `regression/avm1_mouse_drag` | pass | pass | pass | pass |
| `regression/avm1_mouse_enabled` | pass | pass | pass | pass |
| `regression/avm1_mouse_let_go` | pass | pass | pass | pass |
| `regression/avm1_mouse_menu` | pass | pass | pass | pass |
| `regression/avm1_mouse_menus_off` | pass | pass | pass | pass |
| `regression/avm1_mouse_order` | pass | pass | pass | pass |
| `regression/avm1_mouse_resting` | pass | pass | pass | pass |
| `regression/avm1_mouse_switch` | pass | pass | pass | pass |
| `regression/avm1_rewind_instance_numbers_button` | pass | pass | pass | pass |
| `regression/avm1_rewind_instance_numbers_button_control` | pass | pass | pass | pass |
| `regression/avm1_scrolled_hits` | pass | pass | pass | pass |
| `regression/avm1_scrolled_mouse` | pass | pass | pass | pass |
| `regression/avm1_tabindex_clip_button_v6` | pass | pass | pass | pass |
| `regression/avm1_tabindex_clip_button_v8` | pass | pass | pass | pass |
| `regression/avm2_simplebutton_click` | pass | pass | pass | pass |
| `regression/cached_button_low` | pass | pass | pass | pass |
| `avm1/button_goto` | pass | pass | pass | pass |
| `avm1/button_key_events` | pass | pass | pass | pass |
| `avm1/button_key_events_special` | pass | pass | pass | pass |
| `avm1/button_keypress` | pass | pass | pass | pass |
| `avm1/button_keypress_vs_press` | pass | pass | pass | pass |
| `avm1/button_keypress_vs_tab` | pass | pass | pass | pass |
| `avm1/button_keypress_vs_textinput` | pass | pass | pass | pass |
| `avm1/button_nested` | pass | pass | pass | pass |
| `avm1/button_properties_special_cases` | pass | pass | pass | pass |
| `avm1/drag_drop` | pass | pass | pass | pass |
| `avm1/drag_over_from_outside` | pass | pass | pass | pass |
| `avm1/drag_over_without_startdrag` | pass | pass | pass | pass |
| `avm1/edittext_drag_select` | pass | pass | pass | pass |
| `avm1/focus_mouse` | pass | pass | pass | pass |
| `avm1/focus_mouse_focusable` | pass | pass | pass | pass |
| `avm1/focus_mouse_rollout` | pass | pass | pass | pass |
| `avm1/focusrect_mouse_swf8` | pass | pass | pass | pass |
| `avm1/focusrect_mouse_swf9` | pass | pass | pass | pass |
| `avm1/hitarea_lazy_getter` | pass | pass | pass | pass |
| `avm1/hitarea_remove_owner_drag` | pass | pass | pass | pass |
| `avm1/hitarea_remove_sibling` | pass | pass | pass | pass |
| `avm1/hitarea_sweep` | pass | pass | pass | pass |
| `avm1/mouse_events` | pass | pass | pass | pass |
| `avm1/mouse_events_visible_enabled` | pass | pass | pass | pass |
| `avm1/mouse_hover_events_while_dragging` | pass | pass | pass | pass |
| `avm1/mouse_pos` | pass | pass | pass | pass |
| `avm1/mouse_pos_with_scale_factor` | pass | pass | pass | pass |
| `avm1/root_button_mode` | pass | pass | pass | pass |
| `avm1/tab_ordering_events_mouse` | pass | pass | pass | pass |
| `from_gnash/misc-ming.all/ButtonEventsTest` | pass | pass | pass | pass |
| `from_gnash/misc-ming.all/ButtonPropertiesTest` | ruffle_matched | ruffle_matched | ruffle_matched | ruffle_matched |
| `from_gnash/misc-ming.all/DragDropTest` | pass | pass | pass | pass |
| `from_gnash/misc-ming.all/RollOverOutTest` | pass | pass | pass | pass |
| `from_gnash/misc-swfc.all/button_test1` | pass | pass | pass | pass |

## EXPECTED-FLIP LEDGER

- Trace: none, in either mode.
- Pixels: none.

A row that moves is a fault of this patch.

**CI:** both modes, as the runtime code is shared. `categories=all` is enough: nothing in the AVM2 runtime or the recompiler changed.

## Arms and builds

- Changed only for the browser's arm (`!NO_GRAPHICS && !OFFSCREEN_RENDER`): `mc_box_kept` and the holder's box in `action.c`. Built and run natively through `SWF_BROWSER_ARMS_TU=action.c`. All other changes are in shared code.
- `tag.c` compiles with the browser's arms too, but such a binary does not link: `swf.c` then misses functions of the CI arms.
- **Not done: a build with emcc.** emsdk 5.0.0 could not be fetched here. To finish: `bash SWFRecomp/scripts/build_test.sh graphics/three_boxes wasm --graphics`. No line of the patch is inside `__EMSCRIPTEN__`.
- **Not done: time on a real GPU.** To finish: N and `make_bench.py` with `?button_events=1` and `2`, by the protocol of `gpu-timing-2026-12-25/README.md`.

## Together with the siblings

A trial merge with `fanout/w3-script-clips` (08df57ad) and with `fanout/w3-text-edges` (ca62e5f1), each on its own, has no conflict. The merged trees were not built.

## New unclaimed leads

1. **Boxes are still half of a look in the browser** (46 % in mode 2, 1,600 clips). They are kept within one walk, but LEAVE and ENTER each make them again, because the lookup index gets a new number at every walk. A number that changes only when a script ran would save the second time.
2. **Timeline clips:** `ng_update_button_states_in_dl` makes a matrix for every sprite before it knows whether the sprite holds a button. That is about half of the walk. Asking `btn_list_has` first would leave it out.
3. **AVM2:** `mouse_pick` could hand the matrix down instead of making it from the top for each sprite. That is worth it only for movies with many thousands of sprites.

## LOCAL ORACLE REQUESTS

None.
