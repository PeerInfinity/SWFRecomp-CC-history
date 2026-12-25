# w3-place-memory: a movie that places its clips again each frame runs out of memory

**Verdicts**
1. **GO.** `place_1600` now stays flat: 93.9 MB at frame 10 and 93.9 MB at frame 1,000. Clean master keeps 29.3 MB more in every frame (5.87 GB at frame 200).
2. **The browser fault is reproduced and gone.** With the native arena cut to the browser's 256 MB (`SWF_HEAP_MB=256`), clean master stops in `place_1600` and `churn_1600` with `heap_alloc(31744) failed - out of memory`. The patch runs both to frame 1,000. I had no browser: see the oracle request.
3. **What master keeps** is the display lists and the `MovieClip` structs of removed clips. It is not their properties and not the queue.
4. **Not flat: script strings.** Movies whose script runs per clip still grow by 49 to 508 bytes per clip per frame. That is text, not clip memory, and master has it too (section 4).
5. **No graded row moves.** Expected flips: none, trace or pixel. Every comparison with clean master is equal, with a sweep forced before every frame.

**New files:** none in the source trees. Beside this report: `w3-place-memory-gen.py` (a copy of `w2-clip-tables-gen.py`) and `w3-place-memory/` (the measuring tools and the row lists). No new fixture (section 7).

**CI:** both modes (`swf_core.c` changed). `categories=all` is enough: AVM2 movies never sweep; 186 AVM2 rows were checked anyway.

Built on `origin/master` `fb871270`. Ruffle corpus `3901ab5e4`.

## 1. What is kept (clean master, no-graphics)

Every live `malloc` of the process, with the arena passed through to `malloc`. Growth is per frame, between frames 50 and 200.

| movie | clips | live at frame 10 / 50 / 200 | growth per frame |
|---|---|---|---|
| place (each holder placed again) | 100 | 27.6 / 100.9 / 376 MB | 1.83 MB |
| | 400 | 81.9 / 375 / 1,475 MB | 7.33 MB |
| | 1,600 | 299 / 1,472 / 5,872 MB | 29.3 MB |
| churn (remove, attach again) | 100 | 45.4 / 186 / 715 MB | 3.52 MB |
| | 400 | 141 / 704 / 2,818 MB | 14.1 MB |
| | 1,600 | 523 / 2,777 MB / tracker full | 56.4 MB (frames 10 to 50) |

By call site at 400 clips, per frame:
- **place:** 6.35 MB in 200 display lists of the inner clips (`ng_on_place_object2`), and 0.98 MB in 400 `MovieClip` structs. Freeing a holder's list does not free the lists its entries own.
- **churn:** 12.9 MB in the entry and the list that `attachMovie` makes for each clip, and 400 structs. The rest is strings.

One list of 64 entries is 31,744 bytes natively and 24,064 bytes in the browser: the size in the reported error.

## 2. What may be freed

Nothing may be freed at the removal itself. The script of that very clip can be running on the list, copies of the pointers are on the C stack, and queued actions, unload handlers and pending gotos point at the clip. So the patch leaves removal as it is and frees **between two frames**, by marking:

- **Recorded:** every list (`dlNewList`, `tag.c:17038`), every entry outside a list (`dlNewEntry`), every clip (`clipAlloc`, `action.c:26262`).
- **Marked:** what the clips in the registry reach, every clip that script still reaches (the garbage collector's own mark phase, `swfGcVisitClips`, `object.c:2263`), and the C variables that hold clips (`clipSweepRoots`, `action.c:96917`).
- **Freed:** the rest, in `actionSweepClipMemory` (`action.c:96983`) and `dlSweepEnd` (`tag.c:17155`). It is called from `swf.c` and `swf_core.c`, right after `actionReclaimDeadChildMCSlots`.
- **Kept:** a removed clip that script still holds stays readable, with its lists.
- **Skipped** while anything is queued or pending (actions, unloads, loads, a goto rewind, a finalize), while script runs, with the collector off, and in AVM2 movies.
- **When:** after 8 MB of new clip memory, or half of what is live, at most 32 MB. A small movie never sweeps.
- **Reuse:** a freed struct is only used again as a clip. A pointer the marking missed would find a clip, not foreign memory. Under AddressSanitizer it is really freed, so that a miss shows.

`SWF_CLIP_SWEEP=1` sweeps before every frame, `=0` never; `-DSWF_CLIP_SWEEP_OFF` for a browser build. A new C variable that keeps a clip between frames must be added to `clipSweepRoots`; the comment there says so.

## 3. After the patch

| movie | clips | live at frame 10 / 50 / 200 / 1,000 | growth per frame |
|---|---|---|---|
| place | 100 | 18.5 / 15.4 / 15.4 / 18.5 MB | 0 (moves within one sweep) |
| | 400 | 30.7 / 30.7 / 30.7 / 30.7 MB | 0 |
| | 1,600 | 93.9 / 93.9 / 93.9 / 93.9 MB | 0 |
| churn | 100 | 21.9 / 27.1 / 34.7 / 71.9 MB | 46.5 KB, strings |
| | 400 | 44.0 / 52.1 / 82.6 MB / tracker full | 203 KB, strings |
| | 1,600 | 134 / 167 MB / tracker full | 813 KB, strings |
| respawn | 100 | 17.2 / 18.3 / 22.3 / 43.4 MB | 26.4 KB, strings (as master) |
| | 1,600 | 74.8 / 91.7 / 155 MB / tracker full | 422 KB, strings (as master) |
| attach each frame (`attachef`) | 1,600 | 69.2 / 72.4 / 84.2 / 147 MB | 79 KB, strings (as master) |
| goto back over clones | 1,600 | 70.3 / 70.3 / 70.3 / 70.3 MB | 24 bytes (as master) |
| timeline | 1,600 | 64.5 MB throughout | 0 (as master) |
| AVM2 | 1,600 | 5.65 / 5.71 / 5.94 / 7.14 MB | 1.5 KB, at any clip count (as master) |

"Tracker full": my tool holds 4.2 million blocks. The 1,600-clip rows of place, churn, respawn and clones were measured again on the delivered tree up to frame 200, with the same numbers.

Graphics mode, `place_100`, whole process: master 284 / 356 / 628 MB at frames 10 / 50 / 200, patched 275 / 280 / 270 MB.

**Cost** (60 frames, no-graphics, CPU time and peak memory). The sweep costs less than the memory it saves:

| movie | master | patched | patched, sweep every frame |
|---|---|---|---|
| place_1600 | 0.92 s, 1,756 MB | 0.66 s, 88 MB | 0.71 s, 89 MB |
| churn_1600 | 1.96 s, 3,348 MB | 1.51 s, 185 MB | 1.99 s, 185 MB |

One run each, on a busy box: read them as "not slower".

## 4. What stays, and why

- **Script strings: per clip per frame 508 bytes in churn (20 strings), 264 in respawn (11), 49 in attachef.** AVM1 strings have no owner, so results of `actionAdd2` are never freed. That is runtime-wide and not clip memory. Most of it has a small cause:
  - `push_str_id_fn` (`action.c`) keeps the UTF-16 form of a constant only when its id is above 0. The recompiler numbers from 0, so **the first string constant of every movie is converted again, and leaked, at every use**. In respawn that is 9 of the 11 strings.
  - Completion: number the constants from 1 in `SWFRecomp/src/action/action.cpp`. A cache for id 0 in the runtime is not enough, because `PUSH_STR` passes 0 for computed strings too. Not done here: it changes the generated code of every AVM1 movie.
- **Clips that script still holds:** one struct (about 2.5 KB) and its lists, for as long as script holds them.
- **The browser loop after the timeline has ended** (end of `swf.c`) neither reclaims clip slots nor sweeps, as before. The main loop goes on while clips play or handlers exist, so none of the movies above reaches it.

## 5. Checks

All against clean master on the same box: status, line counts, the printed differences, and the md5 of every picture. "Forced" is `SWF_CLIP_SWEEP=1` on the patched side.

| check | tree | rows | result |
|---|---|---|---|
| Gate, no-graphics, forced | before merging | 689 | all equal, 683 pass |
| Gate, graphics, forced | before merging | 689 | all equal, 165 pictures |
| AVM2 rows, both modes | before merging | 186 | all equal |
| Render canary rows outside the gate, graphics, forced | before merging | 245 | all equal |
| Smaller gate with the 81 version variants, no-graphics, forced | merged at `5c11161a` | 382 | all equal |
| The same, graphics, forced | **delivered tree** | 382 | all equal, 59 pictures |
| AddressSanitizer, no-graphics, forced, collector every frame | before merging | 689 | no new report |
| AddressSanitizer, graphics, forced, rows that free clips | **delivered tree** | 104 | one, on master too (`movieclip_depth_methods`) |

- **The gate** is every row of `avm1`, `from_gnash`, `from_shumway`, `timeline`, `visual`, `mixed_avm` and `regression` whose generated code removes, replaces, attaches, clones, unloads or loads a clip, or places twice at one depth (`gate_rows.txt`). It has 211 `regression` rows. The smaller gate keeps those, the `timeline` and `mixed_avm` rows and the 104 rows in which a forced sweep frees something (`rows_that_free.txt`).
- **By default** a row sweeps only after 8 MB of new clip memory. The forced runs are the stricter test, so I made no separate run at the default.
- **8 canary rows were not run:** their categories were not downloaded. Regression rows that are in neither the gate nor the canary were not run either.
- **Search for missed pointers.** A test build (`-DSWF_CLIP_SWEEP_AUDIT` with `aud.c`) searched all heap blocks and globals, before each free, for pointers to what was about to go, on the 689 rows without graphics. What it found was unused buffer space, tables rebuilt before use, or script objects the collector also counts as dead. For the graphics-only variables I read the code instead.
- **The generator's movies under AddressSanitizer** (place, churn, respawn, clones, attachef, dup; 100 clips, 60 frames, delivered tree, forced and default): no report.
- **AddressSanitizer reports, all the same on clean master:** `avm1/movieclip_depth_methods` (asks for 1 TB), `avm1/issue_2870`, `from_gnash/misc-swfc.all/stackscope`, `avm1/loadvariables2`, `visual/cache_as_bitmap/text`, `regression/avm1_textfield_x_bounds_offset`. The last three and the first pass with the patch at the normal collector rate and `allocator_may_return_null=1`. The `MovieClip-v6/7/8` rows did not stop on my box.

**Browser code.** No `#ifdef` arm changed. I could not build with Emscripten. Compiled with the browser's macros by gcc, the runtime files give the same errors as master (missing SDL header and the like) and the patch adds no unresolved symbol.

**Expected-flip ledger:** trace axis none, pixel axis none.

## 6. New unclaimed leads

1. **A collection before the first property read frees native functions that are still needed.** `installAsBroadcaster` makes them for a dynamic text field, the collector does not know them until `ensureGlobalInit` has run, and that then reads freed memory (`findPropertyRaw` from `avm1NativeTableApply`). The three rows above show it with a collection every frame. At the normal rate of 60 frames, a movie with a dynamic text field whose script first reads a property after frame 60 should hit it; I did not build one.
2. `avm1/issue_2870`: `ng_update_button_states_in_dl` (`tag.c`) reads a matrix through a pointer to freed memory.
3. `from_gnash/misc-swfc.all/stackscope`: `actionSetVariable` reads 4 bytes past the end of the VM stack, apparently with the stack empty.
4. The first string constant (section 4).

## 7. LOCAL ORACLE REQUESTS

- **Windows Chrome:** `place_1600` and `churn_1600` from `w3-place-memory-gen.py`, 1,000 frames each. Expected: `place_1600` runs on (it stopped after 9 frames) with a flat heap; `churn_1600` runs on and grows by strings only.
- No Flash capture is needed. I made no fixture: the fault is memory, not output, and a trace golden would only repeat what the gate shows.
