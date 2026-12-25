# w2-clip-tables: the rest of the frame loop's quadratic work

**Status: final.** Needs `categories=full` and both modes: every build shares `action.c`, `action_queue.c`, `tag.c` and `tag_stubs.c`, and the patch touches no-graphics-only code.

**New file:** `SWFRecompDocs/plans/session33-fanout-reports/w2-clip-tables-gen.py` (makes the benchmark movies; not part of the patch). No new runtime file, no new fixture.
Changed: `action.h`, `swf.h`, `action.c`, `action_queue.c`, `tag.c`, `tag_stubs.c`, `ng_shared.c`. No recompiler change.

## Verdicts

1. **All four items: GO.** Every movie of the `w1-frame-loop` generator, and the movies that create all their clips in one frame, now cost less than 5 times as much at 1,600 clips as at 400, in all three builds.
2. **Re-placing every clip each frame:** 78 million instructions at 1,600 clips instead of 172 (no-graphics); 4.1 times the cost of 400 clips instead of 7.2.
3. **Attaching 1,600 clips in one frame:** 103 million instructions instead of 641 (no-graphics); 4.0 times the cost of 400 clips instead of 7.6.
4. **Not met by one movie I added:** a root that removes and re-attaches every clip in every frame costs 5.3 times as much (7.4 before, and 4 times fewer instructions at 1,600). What is left is in `deleteProperty`, see section 3.
5. **No change of behaviour.** Every trace and picture I compared equals clean master by md5: the gate (328 rows, both modes), the render canary, and the smaller gates on merged trees. Neither AddressSanitizer nor the self-check found a fault of this patch. AddressSanitizer did find an older bug in `targetPath` (lead 1).
6. **Expected flips: none**, on either axis.
7. **For siblings:** `DisplayObject.instance_name` and `DisplayObject.sprite_display_list` are read-only now. A patch that writes one of them, or copies an entry with `=` or `memcpy`, stops compiling. Use `dlSetName`, `dlSetList`, `dlEntryCopy`.

## 1. Instructions

callgrind, `-O2`. Per frame: average over ticks 5 to 8, or ticks 3 and 4 for the two movies that attach in each frame.
"Graphics" is the CI graphics build with a no-op renderer. "Browser arms" is the same without `OFFSCREEN_RENDER`, native. No Emscripten build was made.
"w1 report" marks the "after" figure of `w1-frame-loop-report.md`; that code is the master I started from. The three no-graphics `attachMovie` rows were measured on newer master (`cfe44c85`), before and after. I repeated two of its no-graphics movies on clean master, and both came out the same to within 0.01 %.

**No-graphics, per frame**

| movie | | 400 | 1,600 | ratio |
|---|---|---|---|---|
| timeline sprites, 2 deep | before (w1 report) | 1,086,703 | 4,325,906 | 4.0 |
|  | after | 1,082,168 | 4,306,752 | 4.0 |
| the same, unnamed | before (w1 report) | 1,178,140 | 4,743,984 | 4.0 |
|  | after | 1,173,736 | 4,724,396 | 4.0 |
| `attachMovie`, playing | before | 1,819,073 | 7,209,851 | 4.0 |
|  | after | 1,865,444 | 7,395,384 | 4.0 |
| `attachMovie`, one frame | before | 1,313,673 | 5,207,451 | 4.0 |
|  | after | 1,326,444 | 5,258,584 | 4.0 |
| `attachMovie` + `onEnterFrame` | before | 4,740,450 | 19,034,882 | 4.0 |
|  | after | 4,787,054 | 19,218,534 | 4.0 |
| every holder re-placed each frame | before (w1 report) | 23,997,061 | 171,823,958 | 7.2 |
|  | after | 18,932,360 | 78,223,545 | 4.1 |
| every clip attached again each frame | before | 76,629,284 | 678,755,689 | 8.9 |
|  | after | 22,871,269 | 89,857,668 | 3.9 |
| every clip removed and attached again | before | 112,533,748 | 829,211,073 | 7.4 |
|  | after | 38,704,891 | 205,169,895 | 5.3 |
| goto back over that many clones | before | 4,224,838 | 48,411,874 | 11.5 |
|  | after | 1,507,459 | 4,892,650 | 3.2 |

**Graphics, per frame**

| movie | | 400 | 1,600 | ratio |
|---|---|---|---|---|
| timeline sprites, 2 deep | before (w1 report) | 746,360 | 2,968,914 | 4.0 |
|  | after | 744,750 | 3,131,936 | 4.2 |
| the same, unnamed | before (w1 report) | 833,530 | 3,361,370 | 4.0 |
|  | after | 824,540 | 3,359,000 | 4.1 |
| `attachMovie`, playing | before (w1 report) | 1,232,399 | 4,865,039 | 3.9 |
|  | after | 1,256,633 | 4,992,067 | 4.0 |
| `attachMovie`, one frame | before (w1 report) | 726,999 | 2,862,639 | 3.9 |
|  | after | 726,319 | 2,703,000 | 3.7 |
| `attachMovie` + `onEnterFrame` | before (w1 report) | 4,054,980 | 16,300,813 | 4.0 |
|  | after | 3,895,810 | 16,897,044 | 4.3 |
| every holder re-placed each frame | before | 25,290,182 | 177,029,590 | 7.0 |
|  | after | 20,067,508 | 82,733,608 | 4.1 |
| every clip attached again each frame | before | 77,372,793 | 681,289,976 | 8.8 |
|  | after | 23,980,131 | 92,855,100 | 3.9 |
| every clip removed and attached again | before | 114,246,945 | 831,697,963 | 7.3 |
|  | after | 39,727,551 | 207,970,722 | 5.2 |
| goto back over that many clones | before | 7,467,201 | 58,519,023 | 7.8 |
|  | after | 4,766,103 | 14,928,876 | 3.1 |

**Browser arms, per frame**

| movie | | 400 | 1,600 | ratio |
|---|---|---|---|---|
| timeline sprites, 2 deep | before (w1 report) | 2,326,162 | 9,278,312 | 4.0 |
|  | after | 2,422,861 | 9,236,118 | 3.8 |
| the same, unnamed | before (w1 report) | 2,481,742 | 9,954,956 | 4.0 |
|  | after | 2,480,956 | 9,860,393 | 4.0 |
| `attachMovie`, playing | before (w1 report) | 2,635,632 | 10,481,658 | 4.0 |
|  | after | 2,686,692 | 10,849,832 | 4.0 |
| `attachMovie`, one frame | before (w1 report) | 2,121,014 | 8,423,450 | 4.0 |
|  | after | 1,780,124 | 8,287,744 | 4.7 |
| `attachMovie` + `onEnterFrame` | before (w1 report) | 5,562,185 | 22,179,929 | 4.0 |
|  | after | 5,615,442 | 22,306,663 | 4.0 |
| every holder re-placed each frame | before | 25,356,337 | 178,101,880 | 7.0 |
|  | after | 20,255,683 | 83,902,690 | 4.1 |
| every clip attached again each frame | before | 49,828,902 | 380,262,928 | 7.6 |
|  | after | 25,339,688 | 117,317,572 | 4.6 |
| every clip removed and attached again | before | 84,127,954 | 504,369,704 | 6.0 |
|  | after | 39,228,949 | 206,387,333 | 5.3 |
| goto back over that many clones | before | 5,506,676 | 51,798,788 | 9.4 |
|  | after | 2,877,104 | 7,948,516 | 2.8 |

**One frame that creates all the clips** (whole run to tick 2, less the same run with one clip)

| build | made with | | 400 | 1,600 | ratio |
|---|---|---|---|---|---|
| no-graphics | `attachMovie` | before | 84,797,409 | 641,293,723 | 7.6 |
|  |  | after | 25,544,307 | 102,771,042 | 4.0 |
| no-graphics | `duplicateMovieClip` | before | 95,797,511 | 399,214,045 | 4.2 |
|  |  | after | 24,086,624 | 105,536,140 | 4.4 |
| no-graphics | `createEmptyMovieClip` | before | 12,638,194 | 121,625,609 | 9.6 |
|  |  | after | 7,093,694 | 29,950,082 | 4.2 |
| graphics | `attachMovie` | before | 84,382,973 | 643,249,687 | 7.6 |
|  |  | after | 26,258,496 | 104,302,146 | 4.0 |
| graphics | `duplicateMovieClip` | before | 95,153,416 | 400,021,303 | 4.2 |
|  |  | after | 25,000,699 | 106,651,007 | 4.3 |
| graphics | `createEmptyMovieClip` | before | 13,580,454 | 123,982,721 | 9.1 |
|  |  | after | 6,839,152 | 30,885,779 | 4.5 |
| browser arms | `attachMovie` | before | 56,707,256 | 319,094,046 | 5.6 |
|  |  | after | 27,681,362 | 106,447,909 | 3.8 |
| browser arms | `duplicateMovieClip` | before | 97,024,505 | 405,805,700 | 4.2 |
|  |  | after | 26,587,317 | 112,000,901 | 4.2 |
| browser arms | `createEmptyMovieClip` | before | 13,017,370 | 124,305,225 | 9.5 |
|  |  | after | 8,726,039 | 31,477,839 | 3.6 |

- At 3,200 clips, no-graphics, after: re-placed each frame 163 million, attached again each frame 179 million, goto over clones 9.6 million, one frame of `attachMovie` 205 million. Each is 1.8 to 2.1 times the figure for 1,600.
- The AVM2 movie runs the same number of instructions as before, to within 60 in 270 million (no-graphics; whole run). It was not run in the other two builds, whose no-op renderer lacks functions that AVM2 calls.
- A playing attached clip is about 2.6 % dearer than before (no-graphics): its entry is copied every frame, and the copy now goes through `dlEntryCopy`.
- Graphics counts of a whole run vary by about 1 million. `createEmptyMovieClip` (after) and the one-clip run are averages of three runs there.
- The browser arms follow the wall clock, so their counts differ by up to about 13 % from run to run.
- callgrind counts a long `memcpy` or `memset` byte by byte (`rep movsb`). The figures for the movies that used to move the queue overstate the time that took.

## 2. How it works

**Names in a display list** (`action.c`, "List names"). `ciFindNamedEntry` replaces the scan `ciScanNamedEntry`. A list of 32 entries or more that is searched often gets a chain per name hash, in depth order; at most 16 lists have one.

Why a chain cannot miss an entry:
- `instance_name` and `sprite_display_list` are `const` members with a writable twin. A direct write is a compile error, and so is `*a = *b` on whole entries.
- `memcpy` and `memmove` onto a `DisplayObject*` are compile errors too (a `_Generic` macro in `swf.h`).
- `memset` to zero stays allowed. The chain then knows a name too many, never one too few, and every hit is tested again with the full condition of the scan.
- The setters find the index by the address of the entry. An index whose list was freed is therefore harmless: names in a list allocated at the same place arrive through the same setters.

The compile errors did their job once: one write in the code for an AVM1 child of an AVM2 movie broke 45 rows of my first gate until it used the setter.

**Freeing a child list** (`scrub_mc_display_obj_in_range`). The clip registry has a new chain, from a child list to the clips whose entry holds it (`clipListNext`).

**The action queue** (`action_queue.c`). Taking an entry out leaves one hole in the array, and neighbouring entries widen it, so a drain moves nothing. Counters per kind and priority, and "no entry of this kind before here", let the searches start and stop early. The order of the queue is unchanged.

**Clones and creation** (`tag_stubs.c`, `action.c`). `ng_clone_get_swf_depth` and the other searches of the clone table use chains by name and by depth. `createEmptyMovieClip`, `removeMovieClip`, `clone_depth_evict` and two loops in `actionGetMemberImpl` use registry chains instead of scans.

**Self-check:** `-DSWF_CLIP_INDEX_VERIFY` compares every answer of these indexes with the old scan, checks the queue's counters against a walk, and aborts on a difference.

**What the browser reaches:** all of `action_queue.c`, `action.c` and `tag_stubs.c`, and the changed functions of `tag.c`. That includes `actionRewindCleanup`, which `swf.c` calls too. All arms were compiled with gcc, with and without AVM2 and child movies; `render_webgpu.c` was not compiled for the browser arm, because SDL3 is not installed here. It names neither field.

## 3. What is left

**Removing many clips by script in one frame.** `deleteProperty` (`object.c`) closes the gap in the property array and rebuilds the whole name table at each delete, so deleting 1,600 names is quadratic. **To finish it:** delete from the hash table in place and mark the slot in the array as empty. `for..in` order and every walk over `properties` depend on the array having no gaps, so that is a patch of its own.

## 4. Checks

All comparisons are by md5 against clean master on the same box, traces, statuses and pictures.

| check | tree | rows | result |
|---|---|---|---|
| Gate, both modes: `avm1`, `regression`, `from_gnash` with 16 `__fpN` rows, `from_shumway`, `timeline`, `visual`, `avm2` | before merging | 328 | all traces and 92 pictures equal |
| Render canary, graphics (281 rows, plus those already in the gate) | before merging | 609 with the gate | all traces and 618 pictures equal |
| The gate without `visual` and `avm2`, both modes | merged once (`8af36205`) | 299 | all traces and 37 pictures equal |
| AddressSanitizer + self-check, no-graphics | merged once | 299 | 281 clean, traces equal; 18 stopped by faults that clean master has too (below) |
| AddressSanitizer + self-check, graphics, without the slow `MovieClip-v7` and `-v8` rows | merged once | 283 | 281 clean, traces and pictures equal; 2 stopped by the same faults |
| Self-check without AddressSanitizer: every row that was stopped, in the mode it was stopped in | merged | 18 + 2 | clean, traces equal |
| Self-check, browser arms, native, 40 ticks: the clip-moving rows | merged once | 58 | clean, traces equal |
| Remove, swap, clone, goto, attach and `__fpN` rows, both modes | merged twice (`cfe44c85`) | 120 | all traces and 13 pictures equal |
| Headline rows, both modes | final (`113df143`) | 15 | all traces and 3 pictures equal |

- **The 18 stopped rows:** 17 `MovieClip-v6/7/8` rows of `from_gnash` write past the 17 bytes of `str_buffer` in `actionTargetPath`, and `avm1/movieclip_depth_methods` asks for an allocation that AddressSanitizer refuses. I ran one `MovieClip-v6` row and `movieclip_depth_methods` on clean master with AddressSanitizer: same error, same output up to it. The other 16 stop at the same line; I did not repeat them on clean master.
- The gate and the canary have the missed setter (section 2). After them I took back a `memmove` in `deleteProperty` (`object.c` is master's again), and `dlEntryCopy` now skips relinking when the child list did not change. The canary was not repeated after that; every check from "merged once" down has both.
- Leak reports were off for AddressSanitizer. In the browser arms AddressSanitizer was not used, and two AVM2 rows did not link with the no-op renderer.
- I ran the canary's rows with my own loop, not with `render_canary.py`.
- One clean-master row (`MovieClip-v7`) hit the compile time limit while the box was busy; run again alone, it was equal.
- Upstream Ruffle corpus: `8ac301c9348f11229d988b301eec4727d758e2fe`.

**Not run:** a real browser build, the Dawn build under callgrind, and any whole suite.

## Before and after, headline rows

Status on the final tree, no-graphics / graphics.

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
| `regression/avm1_clone_depth_removed_reuse` | pass / pass | pass / pass |
| `regression/avm1_remove_unload_finalize_overflow` | pass / pass | pass / pass |
| `regression/avm1_root_nav_handler` | pass / pass | pass / pass |
| `visual/blend_modes/alpha_no_layer` | pass / pass | pass / pass |

Rows that fail here fail the same way on clean master.

## EXPECTED-FLIP LEDGER

| axis | rows |
|---|---|
| trace | none |
| pixels | none |

## New unclaimed leads

1. **`targetPath` overflows a buffer.** The recompiler gives `actionTargetPath` a `char str_buffer[17]` (`action.cpp`), and the function writes up to 256 bytes into it (`action.c`, `actionTargetPath`). Any clip path over 16 characters does it. AddressSanitizer reports it in 17 `MovieClip-v6/7/8` rows, and on clean master.
2. `deleteProperty` rebuilds the property table at each delete (section 3).
3. `ng_updateDisplayDepth`, `ng_swapDisplayDepths` and `ng_renameDisplayEntry` still scan a list. A script that swaps the depths of every clip in one frame is probably quadratic; I did not measure it.
4. `render_stub.c` still does not link by itself; the last merges added more renderer functions that it lacks.

## LOCAL ORACLE REQUESTS

none
