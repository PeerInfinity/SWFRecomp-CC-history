# w1-frame-loop: a frame costs in proportion to its clips

**Status: final.** Needs `categories=full` and both modes (`action.c` and `tag.c` are shared by every build).

**New file:** `SWFRecompDocs/plans/session33-fanout-reports/w1-frame-loop-gen.py` (makes the benchmark movies; not part of the patch). No new runtime file, no new fixture.
Changed: `action.h`, `action.c`, `tag.c`, `tag_stubs.c`, `swf.c`, `swf_core.c`. No recompiler change.

## Verdicts

1. **Timeline sprites: GO.** At 1,600 clips a frame takes 4.3 million instructions instead of 152.5 million (no-graphics), 3.0 instead of 154.9 (graphics) and 9.3 instead of 353.8 (browser arms). 1,600 clips cost 4.0 times what 400 cost; the target was 5.
2. **Attached clips, `onEnterFrame` and AVM2: nothing to fix.** They were already linear per frame on clean master, in all three builds. The brief's claim about the attached-clip pump does not hold: its two passes over `child_mc_cache` are per frame, not per clip. The patch makes a playing attached clip up to 3.6 % dearer (usually 1 to 2 %).
3. **A movie that removes and re-places every clip in every frame is not linear yet.** I added this movie; it is not one of the brief's four. 1,600 clips cost 7.2 times what 400 cost (12.7 before), and 4.5 to 5.9 times fewer instructions than before. What is left, and how to finish it, is in section 4.
4. **No change of behaviour.** Every trace and picture I compared is equal by md5 to clean master: the gate (287 rows, both modes, 64 pictures), the render canary (287 rows, 362 pictures), and 107 rows in both modes after merging newer master. The self-check and AddressSanitizer found nothing.
5. **Expected flips: none**, on either axis.

## 1. Instructions per frame

callgrind, `-O2`, average of ticks 5 to 8. "Before" is clean master `2ebe3ad2`.
"Graphics" is the CI graphics build with the no-op renderer (`render_stub.c`), because a Dawn build hangs under callgrind: the counts hold the frame loop, not the GPU work.
"Browser arms" is the same without `OFFSCREEN_RENDER`, so it compiles the `#if` arms of the browser, natively. No Emscripten build was made.

**No-graphics**

| movie | | 100 | 400 | 1,600 | 3,200 | 1,600 / 400 |
|---|---|---|---|---|---|---|
| (a) timeline sprites, 2 deep | before | 821,682 | 10,497,994 | 152,516,844 | 603,001,210 | 14.5 |
|  | after | 272,378 | 1,086,703 | 4,325,906 | 8,700,231 | 4.0 |
| (a) the same, unnamed | before | 1,260,322 | 17,513,789 | 264,166,516 | 1,049,619,893 | 15.1 |
|  | after | 292,886 | 1,178,140 | 4,743,984 | 9,638,054 | 4.0 |
| (b) `attachMovie`, playing | before | 480,448 | 1,904,248 | 7,552,432 | 15,299,802 | 4.0 |
|  | after | 487,013 | 1,928,661 | 7,648,239 | 15,490,775 | 4.0 |
| (b) `attachMovie`, one frame | before | 360,648 | 1,425,048 | 5,654,832 | 11,255,002 | 4.0 |
|  | after | 360,663 | 1,423,261 | 5,645,839 | 11,236,375 | 4.0 |
| (c) `attachMovie` + `onEnterFrame` | before | 1,237,431 | 4,946,514 | 19,747,161 | 39,855,822 | 4.0 |
|  | after | 1,240,830 | 4,970,794 | 19,828,360 | 39,925,755 | 4.0 |
| (d) AVM2 list + ENTER_FRAME | before | 147,321 | 560,168 | 2,212,561 | 4,415,759 | 3.9 |
|  | after | 147,321 | 560,168 | 2,212,561 | 4,415,759 | 3.9 |
| (extra) every holder re-placed each frame | before | 6,929,201 | 60,913,140 | 773,691,199 | 2,963,213,209 | 12.7 |
|  | after | 4,850,752 | 23,997,061 | 171,823,958 | 545,516,063 | 7.2 |

**Graphics**

| movie | | 100 | 400 | 1,600 | 3,200 | 1,600 / 400 |
|---|---|---|---|---|---|---|
| (a) timeline sprites, 2 deep | before | 752,468 | 10,338,652 | 154,944,136 | 613,711,537 | 15.0 |
|  | after | 187,332 | 746,360 | 2,968,914 | 5,994,686 | 4.0 |
| (a) the same, unnamed | before | 1,046,124 | 15,128,656 | 230,520,148 | 917,682,884 | 15.2 |
|  | after | 206,910 | 833,530 | 3,361,370 | 6,871,556 | 4.0 |
| (b) `attachMovie`, playing | before | 305,226 | 1,204,476 | 4,793,316 | 9,743,716 | 4.0 |
|  | after | 311,399 | 1,232,399 | 4,865,039 | 9,925,039 | 3.9 |
| (b) `attachMovie`, one frame | before | 186,326 | 728,876 | 2,871,716 | 5,689,316 | 3.9 |
|  | after | 186,249 | 726,999 | 2,862,639 | 5,670,639 | 3.9 |
| (c) `attachMovie` + `onEnterFrame` | before | 1,005,655 | 4,031,808 | 16,215,217 | 32,307,620 | 4.0 |
|  | after | 1,011,828 | 4,054,980 | 16,300,813 | 32,362,084 | 4.0 |
| (d) AVM2 list + ENTER_FRAME | before | 246,500 | 952,958 | 3,778,950 | 7,546,950 | 4.0 |
|  | after | 246,500 | 952,958 | 3,778,950 | 7,546,950 | 4.0 |
| (extra) every holder re-placed each frame | before | 8,057,403 | 76,088,394 | 999,059,250 | 3,857,858,706 | 13.1 |
|  | after | 5,135,272 | 25,193,801 | 178,296,667 | 559,716,858 | 7.1 |

**Browser arms**

| movie | | 100 | 400 | 1,600 | 3,200 | 1,600 / 400 |
|---|---|---|---|---|---|---|
| (a) timeline sprites, 2 deep | before | 1,884,759 | 24,296,372 | 353,769,583 | 1,405,358,634 | 14.6 |
|  | after | 587,030 | 2,326,162 | 9,278,312 | 18,728,560 | 4.0 |
| (a) the same, unnamed | before | 2,184,738 | 29,135,628 | 429,294,684 | 1,709,973,904 | 14.7 |
|  | after | 623,324 | 2,481,742 | 9,954,956 | 20,199,609 | 4.0 |
| (b) `attachMovie`, playing | before | 663,440 | 2,614,636 | 10,389,822 | 21,021,318 | 4.0 |
|  | after | 670,924 | 2,635,632 | 10,481,658 | 21,783,700 | 4.0 |
| (b) `attachMovie`, one frame | before | 540,078 | 2,121,220 | 8,435,230 | 16,862,518 | 4.0 |
|  | after | 542,286 | 2,121,014 | 8,423,450 | 16,834,902 | 4.0 |
| (c) `attachMovie` + `onEnterFrame` | before | 1,392,240 | 5,540,308 | 22,127,088 | 44,415,134 | 4.0 |
|  | after | 1,399,732 | 5,562,185 | 22,179,929 | 44,543,218 | 4.0 |
| (d) AVM2 list + ENTER_FRAME | before | 146,737 | 559,794 | 2,212,186 | 4,415,386 | 4.0 |
|  | after | 146,737 | 559,794 | 2,212,186 | 4,415,386 | 4.0 |
| (extra) every holder re-placed each frame | before | 8,265,593 | 79,085,634 | 1,045,423,837 | 4,044,593,202 | 13.2 |
|  | after | 5,183,742 | 25,381,984 | 178,058,003 | 558,048,187 | 7.0 |

Mouse moves (session 32's index now uses the registry): 4.01 million instructions a move at 1,600 clips, 4.22 million before.

## 2. How it works

**The clip registry** (`action.c`, below `child_mc_cache`). Four sets of chains over the slots of the clip table, always in slot order: by name (live clips), by name and parent, by parent, by display entry.
A scan `for (i = 0; i < child_mc_count; i++)` becomes `for (i = clipNameNext(name, -1); i >= 0; i = clipNameNext(name, i))` (also `clipNamedChildNext`, `clipChildNext`, `clipEntryNext`).
The loop body keeps the full condition of the scan. The chains only pass over slots that could not match, so the first match is the same clip, also when the body creates or removes clips.

**Why this can be kept current when session 32 refused a pointer in every entry.** The danger was one missed write among about a hundred. Now the compiler finds it: `name`, `parent`, `depth` and `display_obj` of `MovieClip` read as `const`, and a raw write is a compile error in every build.
They are written by `mcSetName`, `mcSetParent`, `mcSetDepth` and `mcSetDisplayObj`; a slot is written by `clipSlotSet`. The registry points at no display list and holds no clip pointer, so a list that moves or a clip that dies leaves nothing dangling.
**For siblings:** a patch that writes one of these fields directly stops compiling after this one lands. Replace `mc->depth = x` by `mcSetDepth(mc, x)`, and so on.

**It falls back to the old scans** when any cached clip has a non-ASCII name (name lookups only), or when a clip is given a second slot (never seen).

**Other terms removed**
- The two walks sort sprites newest first. The insertion sort met them oldest first, its worst case (up to the cap of 512). `depths_newest_first` walks down from the top depth and gives the same order.
- Graphics and browser: `ng_get_original_transform_id` and `build_attached_mc_local_xform` searched a table once per drawn child; both use a hash that lives for one rendered frame.
- Browser: the pass that draws attached clips after their parent scanned all clips once per root depth (`entry_child_next`).
- `presync_nested_sprite_currentframe` and `actionRewindCleanup` run inside session 32's list index.
- The mouse pick's hit-area table is looked up through a field of the clip, not searched.

The registry and the two hash tables take about 0.9 MB of static memory.

## 3. Which changed functions the browser reaches

Read from `cpp` with the browser's defines. The local browser ladder edits neighbouring arms.

| arms | functions |
|---|---|
| every build | all changed functions of `action.c` but one; in `tag.c`: `ng_mc_for_sprite_obj`, `exec_sprite_frame`, `advance_sprite_frames_impl`, `advance_nested_sprite_frames_impl`, `ng_attached_child_mc`, `ng_attached_run_tree`, `ng_apply_pending_sprite_self_gotos`, `presync_nested_sprite_currentframe`, `dispatch_enterframe_clip_actions_recursive`, `dispatch_enterframe_clip_actions_impl`, `tagShowFrame`, `ng_place_under_restore`, `ng_spriteDLRealloc`, `clear_display_entry`, `invalidate_descendants_of_mc`; all eight of `tag_stubs.c` |
| CI graphics and browser | `otf_find_child_mc` (`action.c`); `compose_children`, `build_attached_mc_local_xform`, `attached_entry_next`, `ng_get_original_transform_id`, the `xform_overrides_*` functions |
| browser only | `entry_child_next` and the pass in `tagShowFrame` that uses it, `invalidate_mc_for_dl_entry`, `ng_link_attached_named_children` (setter only) |

The other changed functions only had a raw write replaced by its setter.

## 4. What is left

**Re-placing every clip in every frame.** Per frame at 1,600 clips, no-graphics, about 95 of 172 million instructions are still quadratic:
- `ciScanNamedEntry` (75 million with its string compares): `findOrCreateMovieClip` looks the new clip's name up in the display list, once per call. **To finish it:** treat `DisplayObject.instance_name` as `MovieClip`'s fields are treated here (a read-only view, one setter, chains per list). There are 14 direct writes, but whole entries are also copied and cleared by `memcpy` and `memset`, which the compiler does not catch. That is a patch of its own, in code that several slots are editing.
- `ng_freeSpriteDL` (20 million): `scrub_mc_display_obj_in_range` looks for clips whose entry shares the list being freed. **To finish it:** keep a chain of the entries that copy another entry's list (attached and cloned clips).

## 5. Checks

All comparisons are by md5 against clean master on the same box. "Self-check" is `-DSWF_CLIP_INDEX_VERIFY`: at every step of a lookup it also walks the slots that were passed over, and aborts if one of them could have matched.

| check | tree | rows | result |
|---|---|---|---|
| Gate, both modes: `avm1` 100, `regression` 75, `from_gnash` 42, `from_shumway` 18, `visual` 18, `timeline` 12, `avm2` 12, others 10 | before merging | 287 | all traces and 64 pictures equal |
| Render canary (all rows it had before the merge), graphics | before merging | 287 | all traces and 362 pictures equal |
| Self-check + AddressSanitizer, both modes: `swapDepths`, unload, `loadMovie`, `duplicateMovieClip`, `removeMovieClip`, goto, attach, hit area | before merging | 167 | clean, traces equal |
| The same, browser arms, native | before merging | 45 | clean, traces equal as far as both ran |
| The same, mouse input, no-graphics | merged once | 60 | clean, traces equal |
| Move, unload and goto rows, and the new fixtures of master, both modes | merged twice (`3b46326d`) | 78 | all traces and 17 pictures equal |
| The same with self-check + AddressSanitizer, no-graphics | merged twice | 78 | clean, traces equal |
| Smoke rows, and 16 per-version rows (`__fpN`), both modes | final (`3a8fbcfd`) | 29 | all equal |

- Leak reports were off for AddressSanitizer: the runtime leaves memory allocated at exit.
- The browser-arm builds never end, so I stopped each run after some seconds and compared the lines that both had printed.
- I ran the canary's rows with my own loop, not with `render_canary.py`. It covers the tree before the merge; the final tree has only the smaller checks above.
- The instruction counts were repeated at 400 and 1,600 clips on `3b46326d` plus the patch for all movies but `attachstop`: within 0.6 % of the table. The last merge (stroke scanning in the renderer) was not measured again.
- Upstream Ruffle corpus: `8ac301c9348f11229d988b301eec4727d758e2fe`.

**Not run:** a real browser build, and the Dawn build under callgrind.

## Before and after, headline rows

Status on the final merged tree, no-graphics / graphics, clean master against the patch (traces and pictures equal by md5).

| row | before | after |
|---|---|---|
| `avm1/duplicate_movie_clip` | pass / pass | pass / pass |
| `avm1/goto_execution_order` | pass / pass | pass / pass |
| `avm1/hitarea_remove_sibling` | pass / pass | pass / pass |
| `avm1/loadmovie` | pass / pass | pass / pass |
| `avm1/unload_nested_child` | pass / pass | pass / pass |
| `regression/avm1_attached_clip_holder_render` | pass / pass | pass / pass |
| `regression/avm1_attached_clip_natural_timeline` | pass / pass | pass / pass |
| `regression/avm1_button_rewind_named` | pass / pass | pass / pass |
| `regression/avm1_child_timeline_advance` | pass / pass | pass / pass |
| `regression/avm1_list_growth_queued_constructor` | pass / pass | pass / pass |
| `regression/avm1_nested_child_swapdepths_remove` | pass / pass | pass / pass |
| `regression/avm1_root_nav_handler` | pass / pass | pass / pass |
| `visual/blend_modes/alpha_no_layer` | pass / pass | pass / pass |

Rows that fail here fail the same way on clean master.

## EXPECTED-FLIP LEDGER

| axis | rows |
|---|---|
| trace | none |
| pixels | none |

## New unclaimed leads

1. **Creating many clips in one frame is still quadratic.** The frame that attaches 1,600 clips costs 493 million instructions (693 before). Most of it is `memcpy` in `actionDrainAllInPriorityOrder` / `aq_drain_one_onload_or_script`, which close the gap in the queue after each entry they take out.
2. `render_stub.c` no longer links: it lacks renderer functions that `tag.c` calls and repeats some of `graphics_stubs.c`. My build script fills the gaps outside the repo.
3. More than 512 occupied depths in one list switch both walks from newest-first to depth order. That is the old behaviour, kept exactly. It may give a wrong script order in large movies (not tested), and the cap is no longer needed for speed.
4. `actionRewindCleanup` calls `ng_clone_get_swf_depth`, a linear search of the clone table, for each root clip.

## LOCAL ORACLE REQUESTS

none
