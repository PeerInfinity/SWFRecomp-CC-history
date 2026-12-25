SECOND DELIVERY: interim. Waiting unload handlers are held too; the AddressSanitizer rows and the gate are running. The text below is the first delivery.

# s33 w2-enterframe-goto: a goto inside `onEnterFrame`, and the order after a load

Base: `origin/master` `fb871270` (merged on 2026-12-25). Status: final.

## Verdicts

1. **A goto inside `onEnterFrame`: fixed, LAND.** The new fixture fails on master and passes in both modes.
   The brief's "any clip" is too wide: only a clip that **holds a loaded movie** is affected.
   The two symptoms have one cause. The waiting root script ran too early, and it ran in the loaded movie's scope, so its `h.onEnterFrame = undefined` missed the clip.
2. **Order of `onEnterFrame` after a load: fixed, LAND.** The new fixture fails on master and passes in both modes.
3. **`gotoAndStop("label")` behaves like the number.** 13 variants of the `w1-trace-small` probes with a frame label, as a method and as an opcode, match the Flash captures of the numbered probes. The label variants themselves were not captured.
4. **No other row moved:** 403 existing rows of the order gate, both modes, and 11 pictures.

**CI: run both modes; `categories=all` is enough.** `action.c` and `action_queue.c` are in every build. There is no recompiler or AVM2 change.
`swf.c` and `swf_core.c` are **not** changed: neither cause is in the frame loops. No timer code is changed.

**New files:**
- `ruffle-tests/tests/swfs/regression/avm1_enterframe_handler_goto/{test.swf,child.swf,test.toml,output.txt}`
- `ruffle-tests/tests/swfs/regression/avm1_loaded_holder_enterframe_order/{test.swf,child.swf,test.toml,output.txt}`
- in this directory: `w2-enterframe-goto.patch`, `w2-enterframe-goto/make_variant_probes.py`

The patch is made with `--binary`, so it carries the SWFs of the fixtures too.
**Changed:** `action.h`, `action_queue.h`, `action.c`, `action_queue.c`, and two rows in `regression/README.md`.

## Before and after

Clean `origin/master` (`fb871270`) against the delivered code, same machine. Matching lines / golden lines. Both goldens are the Flash Player 32 captures of the probes.

| row | mode | before | after |
|---|---|---|---|
| `regression/avm1_enterframe_handler_goto` (new) | graphics | mismatch 2/11 | **pass** 11/11 |
| | no-graphics | mismatch 2/11 | **pass** 11/11 |
| `regression/avm1_loaded_holder_enterframe_order` (new) | graphics | mismatch 8/10 | **pass** 10/10 |
| | no-graphics | mismatch 8/10 | **pass** 10/10 |

## Mechanism

**1. The goto.** `actionChildMovieGoto` (`action.c`) replays the frame functions of the loaded movie. Each one ends in `tagShowFrame`, which drains the shared script queue. So everything that was waiting ran inside the handler.
Now `actionQueueHoldPending` (`action_queue.c`) hides the entries that are queued at that moment from every drain, and `actionQueueReleasePending` shows them again after the replay. What the replay queues itself still runs in it. The calls nest.
- Unload handlers are not held: `actionFirePendingUnloads` destroys their clips right after its drain.
- The root's deferred `onEnterFrame` waits as well (`actionFireDeferredRootEnterFrame`).
- The path for a movie loaded into a level is unchanged; it had its own hold.
- An empty clip or a sprite has no replay with a `tagShowFrame`, so it never had this fault.

**2. The order.** `actionDispatchEnterFrameHandlers` walked the clip slots, which is creation order. A clip now has an age on the clock of `place_seq` (`exec_seq`), and a load renews it (`clipLoadedNewest`).
The dispatcher moves such a clip ahead of the clips that are older than the load (`ef_loaded_order`). A movie without a clip that got a load takes the old path.
The slots themselves stay as they are, because hit tests, name lookup and mouse events read them.

## Checks

All on the merged tree, whose code is the delivered code.

- **Order gate, both modes: 405 rows each, 0 unintended changes** in status or matching lines against the committed CI results. The two differences are the new fixtures, which have no committed result.
  The gate holds every row of `avm1`, `regression` (not AVM2) and the gnash suites whose name has `order`, `enterframe`, `goto`, `load`, `level`, `frame`, `timeline` and the like, or whose movie calls `loadMovie` or `loadClip`; with the variant rows.
  126 of the 405 are `regression` rows. The other `regression` rows were not run.
- **Held-out Flash captures: 45 of 45 pass in both modes** (13 `w1-trace-small` goto probes, 13 edge probes, 6 sprite probes, 13 label variants). For 11 of them I cut the golden to the length of our run, because the capture ran on for more ticks. They also pass on clean master, so they guard this patch and do not show a gain.
- **Pictures:** `render_canary.py` on the 11 members of the canary list whose movie loads another movie or image, clean master against this patch: 11 of 11 identical. The rest of the canary list was **not** run; no drawing code changed.
- **Not run:** a browser build, and any full suite. The changed code is shared by all builds and has no `#ifdef`, but nobody has seen it run in a browser.

## EXPECTED-FLIP LEDGER

| axis | rows |
|---|---|
| trace, new and passing | `regression/avm1_enterframe_handler_goto`, `regression/avm1_loaded_holder_enterframe_order` (graphics and no-graphics) |
| trace, pass to fail | none |
| trace, fail to pass among existing rows | none |
| pixel | none |

## What rests on the rule and not on a capture

The Flash captures cover one load into a clip made by `createEmptyMovieClip`, and one goto from `onEnterFrame`. The patch applies the same two rules to these cases too:
- a load into a clip of the timeline, a `MovieClipLoader` target, and an image load: all make the clip the newest;
- for a placed clip the renewed age also moves its clip events and frame scripts, which go by `place_seq`;
- a goto on a loaded movie from a frame script, not only from `onEnterFrame`.

A movie loaded into a level keeps its place in the order. The probes below settle the first and third case (not image loads). If Flash disagrees, the calls to `clipLoadedNewest` in `actionFirePendingLoadInits` and `actionFirePendingDirectLoadsImpl` are the places to narrow.

## LOCAL ORACLE REQUESTS

`python3 w2-enterframe-goto/make_variant_probes.py <browser-loaded-clicks directory> <output directory>` writes both movies. Capture: trace, direct, Linux.

| probe | question | ours before | ours after |
|---|---|---|---|
| `load_order` | order of `onEnterFrame` after loads into a created clip `h`, a timeline clip `t` and a `MovieClipLoader` target `m` | `n m e h u t` | `n m t h e u` |
| | the same after a second load into `h` | `n m e h u t` | `h n m t e u` |
| `goto_in_queue` | `h.gotoAndStop(2)` in the first of two root scripts, with an unload handler and an attached clip waiting | `A`, `x unload`, `B`, `A end`, `h c2` | `A`, `x unload`, `A end`, `B`, `y attached`, `h c2` |
| | a goto on `h` from the frame script of a sprite | `s2`, `r9`, `s2 end`, `root ef`, `h c3` | `s2`, `s2 end`, `r9`, `h c3`, `root ef` |

In `goto_in_queue` on master the script of the attached clip `y` never runs.

## New unclaimed leads

1. `onUnload` of a removed clip still runs inside the goto (`x unload` before `A end` above), because unload handlers are not held. `goto_in_queue` shows whether Flash does that.
2. A clip made in a freed slot takes the place of the old clip in the order, not the newest place. Read from the code, not measured.
3. `onMouseDown`, `onMouseUp` and `onMouseMove` still go by slot order after a load. If a load makes the clip the newest for them too, they need the same step.
