THIRD DELIVERY, final

# s33 w2-enterframe-goto: loads and gotos of loaded movies in Flash's order

Base: `origin/master` `0d31a7b9`, which holds the first two deliveries (`6167daff`, `43ac468b`). The patch here holds only the third. Status: final.

## Verdicts

1. **Lead 1, `loadMovie` and `loadClip` in one script: LAND.** They run in one tick, the newest first. `load_ticks` prints Flash's 21 lines, and `regression/avm1_loaded_clips_order`, which failed with 62 of 64 lines, now passes.
2. **Lead 2, unload handlers that a replay queues: LAND.** They run behind the script that did the goto, inner clips first, with their full paths. The frame script of each goto is now an entry of its own in the queue. `goto_unloads` prints Flash's 36 lines, `goto_from_loaded` its 16.
3. **Lead 3, a goto backwards: LAND, but the rule is another one than I wrote.** Flash's lines show a rewind like that of a main timeline: a clip whose depth the frames up to the target fill again lives on, and one whose depth they leave empty is unloaded behind the target's script. We cleared every clip of the movie first.
4. **No lead cost a row that matches Flash now.** Nothing is left out.

**CI: run both modes; `categories=all` is enough.** `action.c`, `action_queue.c` and `tag.c` are in every build. No recompiler or AVM2 change.

**New files** (each `test.swf`, `child.swf`, `test.toml`, `output.txt`; the goldens are Flash's traces, uncut):
- `ruffle-tests/tests/swfs/regression/avm1_load_ticks/`
- `ruffle-tests/tests/swfs/regression/avm1_loaded_goto_unloads/`
- `ruffle-tests/tests/swfs/regression/avm1_loaded_goto_from_loaded/`

**Changed:** `action_queue.h`, `swf.h` (one byte in `DisplayObject`), `action.c`, `action_queue.c`, `tag.c`, `regression/README.md` (three rows, and the row of `avm1_loaded_clips_order`). The patch is made with `--binary` and carries the SWFs.

## Before and after

Clean `origin/master` (`0d31a7b9`) against the delivered code, same machine. Matching lines / golden lines; graphics and no-graphics gave the same in every row.

| row | before | after |
|---|---|---|
| `regression/avm1_load_ticks` (new) | mismatch 19/21 | **pass** 21/21 |
| `regression/avm1_loaded_goto_unloads` (new) | mismatch 6/36 | **pass** 36/36 |
| `regression/avm1_loaded_goto_from_loaded` (new) | mismatch 10/16 | **pass** 16/16 |
| `regression/avm1_loaded_clips_order` | mismatch 62/64 | **pass** 64/64 |
| `regression/avm1_loaded_goto_in_queue` | pass 14/14 | pass |

## Mechanism

- **Loads** (`directLoadsWithMcl`, `action.c`): each load gets a number when it is issued. When a tick has a `loadMovie` and a `loadClip`, both into clips, the `loadClip` moves into the drain of the `loadMovie`, and the frame 1s run newest first. A tick with only one kind keeps its old path, so the `MovieClipLoader` captures (`avm1_mcl_load_tick`, `avm1_mcl_holder_totalframes`) do not change. Several `loadClip`s next to a `loadMovie` still run together, in their old order among themselves: Flash was not asked about that.
- **The script of a goto** (`childGotoScriptQueue`): behind what the running script queued before it. Until now only the last goto of a tick kept its script, and it ran in the movie's next slot. A goto from a mouse, key or timer event still takes the old path.
- **Removals in a replay** take the normal path of `tagRemoveObject2`. Their handlers and the removal itself are held until the goto ends, so the depth is free for the next Place (`ng_vacate_pending_removal`, which exists since s31).
- **A goto backwards** (`ng_childRewindBegin`, `ng_childRewindPlace`, `ng_childRewindEnd`): marks the movie's clips, replays, then removes the marked ones that no frame placed again. A clip that the replay places and removes never exists. The natural loop of a loaded movie is not changed.
- **A clip of a loaded movie that moves another one** (`childMovieStepAhead`): in Flash all movies take their next frame before the first script of the tick. The moved movie now takes it first, and its script runs in its own slot. Not done at the loop back to frame 1.
- **Unloaded movies:** a goto after `unloadMovie` in the same script still works (`g_dying_movies`, emptied at the end of the tick and known to the clip sweep).
- **Two smaller faults on the way:** the `onUnload` of a clip was looked up by name and depth only, so `h.b` could find `g.b`; and `removeMovieClip` on a holder did not run the `onClipEvent(unload)` of the clips in its movie.

## Checks

- **Order gate, 622 rows in each mode: no unintended change** against the committed CI results. The list is the 415 rows of the second delivery, plus every row of the AVM1, gnash, Shumway, `mixed_avm`, `timeline`, `swf` and `import_assets` suites that has a second SWF or a load or unload in its name. It ran before the merge with `12738613`. The differences are nine rows without a committed result at that time, all passing, and gnash `KeyEventOrder`, which fails here only because my copy of the test has the old `input.json` (clean master gives the same 5/26).
- **Again on master `68ca0b42`,** which changed `action.c` and `tag.c` a lot: 441 of these rows in each mode (without the plain gnash `actionscript.all` rows that the second delivery did not have either), no unintended change. AddressSanitizer again on the three new rows, `avm1_loaded_clips_order`, `avm1_loaded_goto_in_queue` and `avm1_loaded_movie_spawn_deep`: no fault.
- **On the base of the patch,** `0d31a7b9`: the 29 loaded-movie rows of `regression` pass in both modes.
- **Held-out Flash captures of the first delivery:** 45 of 45 pass (no-graphics).
- **AddressSanitizer with the clip sweep before every frame** (`SWF_CLIP_SWEEP=1`), no-graphics: 64 rows, no fault: 21 before the merge with `12738613` and 43 after it. They are the rows that load a movie and name an unload handler, the `avm1_loaded_*`, `avm1_child_*`, `avm1_remove_*` and `onUnload` rows of `regression`, and the three new ones. gnash `MovieClip-v6`, `-v7` and `-v8` were left out, as in the second delivery. Leak reports were off.
- **Render canary**, the 11 rows with loaded movies: 11 of 11 identical to clean master, on `12738613`. Not repeated on the later commits.

**Not run:** a browser build, any full suite.

## EXPECTED-FLIP LEDGER

| axis | rows |
|---|---|
| trace, fail to pass | `regression/avm1_loaded_clips_order` (both modes) |
| trace, new and passing | `regression/avm1_load_ticks`, `regression/avm1_loaded_goto_unloads`, `regression/avm1_loaded_goto_from_loaded` (both modes) |
| trace, pass to fail | none |
| pixel | none |

## LOCAL ORACLE REQUESTS

None are needed for this delivery.

## New unclaimed leads

1. **Order of several `loadClip`s in one script.** Ours run oldest first, and `loadMovie`s newest first. `load_ticks` suggests that Flash runs all of them newest first. Completion: one capture with two `loadClip`s, with and without a `loadMovie` beside them; then the loop "Phase 2" of `firePendingLoadInits` (`action.c`).
