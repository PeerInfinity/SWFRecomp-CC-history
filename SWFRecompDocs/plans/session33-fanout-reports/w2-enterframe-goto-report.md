SECOND DELIVERY

# s33 w2-enterframe-goto: unload handlers that wait during a goto

Base: `origin/master` `b0b826f6`, which holds the first delivery (`6167daff`; its report is in commit `4a853948` of this branch). The patch here holds only the second delivery. Status: final.

## Verdicts

1. **Waiting unload handlers are held too: LAND.** `goto_in_queue` now prints Flash's 14 lines, in both modes. It is the new fixture `regression/avm1_loaded_goto_in_queue`.
2. **No clip is destroyed early or twice** in the rows with unload handlers: 61 rows ran under AddressSanitizer without a fault, and each handler ran once in the new stress movies.
3. **`load_order` does not match Flash completely.** The order of `onEnterFrame` does, before and after the second load. But Flash prints `m c1` before `t c1` (lines 2 and 3), and we print them the other way round.
   It is the fixture `regression/avm1_loaded_clips_order` with Flash's lines, so **that row fails, 62 of 64 lines, in both modes.** I did not change the loader, see lead 1.
4. **With `wait_load`: no conflict.** `actionAQReleaseHeld` moves whole entries, so a held unload stays held and comes back at the end of the goto. `goto_from_loaded` is a movie for this case: both handlers run once, after the script that did the goto, as on master.

**CI: run both modes; `categories=all` is enough.** `action_queue.c` and `tag.c` are in every build. No recompiler or AVM2 change.

**New files:**
- `ruffle-tests/tests/swfs/regression/avm1_loaded_goto_in_queue/{test.swf,child.swf,test.toml,output.txt}`
- `ruffle-tests/tests/swfs/regression/avm1_loaded_clips_order/{test.swf,child.swf,test.toml,output.txt}` (Flash's trace, cut to the 64 lines of our 19 ticks; the movie runs on)

**Changed:** `action_queue.h`, `action_queue.c`, `tag.c`, two rows in `regression/README.md`, and beside this report `w2-enterframe-goto/make_variant_probes.py` (three more movies). The patch is made with `--binary` and carries the SWFs.

## Before and after

Clean `origin/master` (`b0b826f6`) against the delivered code, same machine. Matching lines / golden lines; graphics and no-graphics gave the same in every row.

| row | before | after |
|---|---|---|
| `regression/avm1_loaded_goto_in_queue` (new) | mismatch 11/14 | **pass** 14/14 |
| `regression/avm1_loaded_clips_order` (new) | mismatch 62/64 | mismatch 62/64 |
| `regression/avm1_enterframe_handler_goto` | pass 11/11 | pass |
| `regression/avm1_loaded_holder_enterframe_order` | pass 10/10 | pass |
| `regression/avm1_loaded_movie_spawn` | pass 33/33 | pass |
| `regression/avm1_loaded_movie_spawn_deep` | pass 273/273 | pass |

On master without the first delivery (`3974aed1`) the two new rows had 8/14 and 20/64.

## Mechanism

- `actionQueueHoldPending` (`action_queue.c`) now holds every entry.
- A removed clip stays on the stage until `run_pending_finalize` (`tag.c`), which runs after the unload handlers. The replay of a goto calls it too, so it would destroy a clip whose handler still waits. The waiting removals are therefore held with the handlers (`ngPendingFinalizeHold`) and stay in their table.
- "No unload is left" (`aq_has_unload`) does not count held ones, so a removal that the replay itself queues is still finished there.
- A held removal of another display list no longer counts as a removal at the same depth of the loaded movie (`ng_depth_has_pending_finalize`).
- A removal whose display list was freed meanwhile is skipped. Before, it would have cleared the same depth of whatever list was active.

For the clip sweep (`w3-place-memory`): the patch adds no variable that holds a clip between frames. A hold ends inside the goto, and the sweep does not run while anything is queued.

## Checks

On the merged tree:

- **Order gate, 415 rows in each mode: no unintended change** against the committed CI results. The differences are the 5 rows that have no committed result yet (all in the table above) and gnash `KeyEventOrder`.
  That one fails here only because my copy of the test has the old `input.json`: clean master gives the same 5/26, and with the corrected input of `flash_fixes` it passes with this patch.
- **AddressSanitizer with the clip sweep before every frame** (`SWF_CLIP_SWEEP=1`), no-graphics: `goto_unloads`, `goto_from_loaded`, `goto_in_queue` and `avm1_loaded_movie_spawn_deep`. No fault.

Before the last merge, with the same change on `3974aed1`:

- **AddressSanitizer, no-graphics, 61 rows, no fault:** the gate rows that load a movie and name an unload handler, and the `avm1_loaded_*`, `avm1_child_*`, `avm1_remove_*` and `onUnload` rows of `regression`. In graphics: `goto_in_queue` and `goto_unloads`, no fault.
  gnash `MovieClip-v6`, `-v7` and `-v8` were left out: `w2-clip-tables` found that AddressSanitizer stops them at an older fault in `targetPath`. Leak reports were off.
- **Held-out Flash captures of the first delivery:** 45 of 45 pass (no-graphics).

**Not run:** the render canary for this delivery (no drawing code changed), a browser build, any full suite.

## EXPECTED-FLIP LEDGER

| axis | rows |
|---|---|
| trace, new and passing | `regression/avm1_loaded_goto_in_queue` (both modes) |
| trace, new and **failing** | `regression/avm1_loaded_clips_order`, 62/64 (both modes) |
| trace, existing rows | none |
| pixel | none |

## LOCAL ORACLE REQUESTS

Made by `w2-enterframe-goto/make_variant_probes.py`. Capture: trace, direct, Linux.

| probe | question |
|---|---|
| `load_ticks` | In which tick, and in which order, do a `loadMovie` and a `loadClip` of one script run? The root traces every frame. Ours: `p4`, `t c1`, `m c1`, `p5`, and the same when `loadClip` comes first. Needed for lead 1 |
| `goto_unloads` | Unload handlers that the replay itself queues: ours run inside the goto (`A`, `a unload event`, `onUnload`, `A1`). By Flash's rule for waiting handlers they would run after the script. Needed for lead 2 |
| `goto_from_loaded` | The case of verdict 4 |

## New unclaimed leads

1. **`loadClip` and `loadMovie` in one script:** Flash runs the `loadClip` movie first (`load_order`). Two causes fit: movies that finish together run newest first, or a `loadClip` is delivered earlier than ours. The capture does not show the tick, and the delivery of `loadClip` orders all `MovieClipLoader` events, so I left it. Completion: capture `load_ticks`, then change `actionFirePendingLoadInits` or its place in the frame loops.
2. **Removals inside the replay** still run their handlers in the goto, and their paths are wrong: `goto_unloads` prints `_level0.a` for `_level0.h.a`, and an empty path for `_level0.h.b`. Master does the same.
3. **A goto backwards on a loaded movie may keep a clip that a passed frame removes.** `tagRemoveObject2` skips a removal in the frame that placed the clip, and it compares `current_frame`, which the replay does not advance for a loaded movie. Read from the code; `goto_unloads` prints a `Failed to place object at depth 1` that fits it.
