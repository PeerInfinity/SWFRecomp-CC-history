# s31 w1-exec-order (wave 1): Remove+Place identity, onLoad slots, goto replay order

Slot `w1-exec-order`, branch `fanout/w1-exec-order`, measured on origin/master `f5e4b8a4`. Upstream Ruffle at download: `3e5914c74`.
Deliverables: this report and `w1-exec-order-prototype.patch` (source only; nothing is applied on this branch). **The patch is rebased onto
origin/master `12953aa2`** (two adjacent-insertion conflicts, both sides kept) and re-measured there, see §6.

## 1. Verdict: GO on seven small mechanisms. 9 rows flip to a Flash pass, 3 more need only a tick cut, no losses

| row (`from_gnash/`) | master | patch | mechanism (kill switch) |
|---|---|---|---|
| `misc-ming.all/action_order/ActionOrderTest5` | output_mismatch | **pass** | A `SWF_REMOVE_PLACE_VACATE` + B `SWF_PLACE_ONLOAD` |
| `misc-ming.all/action_order/action_execution_order_extend_test` | output_mismatch | **pass** | B + C `SWF_NESTED_ONUNLOAD` |
| `misc-ming.all/action_order/action_execution_order_test` | ruffle_matched | **pass** | F `SWF_FUNC_BASE_HALT` |
| `misc-ming.all/action_order/action_execution_order_test6` | ruffle_matched | **pass** | E `SWF_GOTO_LOAD_SLOT` |
| `misc-ming.all/loop/loop_test6` | ruffle_matched | **pass** | D `SWF_REPLAY_REMOVE` |
| `misc-ming.all/loop/loop_test7` | ruffle_matched | **pass** | D |
| `misc-ming.all/displaylist_depths/displaylist_depths_test2` | ruffle_matched | **pass** | G `SWF_GOTO_CONSTRUCT_EARLY` |
| `misc-ming.all/displaylist_depths/displaylist_depths_test3` | ruffle_matched | **pass** | G |
| `misc-ming.all/register_class/registerClassTest2` | ruffle_matched | **pass** | B |
| `misc-ming.all/action_order/ActionOrderTest3` | output_mismatch | ruffle_matched; **pass at num_ticks 9 or 10** | A (+ tick cut, §5) |
| `misc-ming.all/action_order/ActionOrderTest4` | output_mismatch | ruffle_matched; **pass at num_ticks 10** | A (+ tick cut) |
| `misc-ming.all/register_class/RegisterClassTest4` (not in the brief) | output_mismatch | ruffle_matched; **pass at num_ticks 8 or 9** | A/B (+ tick cut) |
| `action_execution_order_extend_test__fp9` | output_mismatch | ruffle_matched | B + C |

`PlaceAndRemove` and `PlaceAndRemove__fp9` need **no code**, only a tick cut (§5). HOLD: `InitActionTest`, misc-swfc `_test10`, `loop_test10` (§4).
`action_execution_order_test4` was already a pass and stays one.

**One ruling needed.** Mechanism F is right for FP10+ and wrong for FP9: the fp9 golden of `action_execution_order_test` lacks the line it adds.
The patch therefore switches F off when `PLAYER_VERSION < 10`, which keeps `action_execution_order_test__fp9` a pass. That would be the
runtime's first reader of `PLAYER_VERSION`, and `variant-grading.md` records step 2 (honouring it) as deferred. If the maintainer does not want
that, drop the `#if` and accept one fp9 row going pass → fail, or drop F and lose the `_test` flip.

## 2. Brief premise corrected

"Prototype the clip-event merge (the named next half)" was already done: it is req 3 of `17bc522de`, on master behind `SWF_EXEC_ORDER_EF`
(turning it off changes `_test4` and `extend_test`). None of the residue rows is a clip-event-merge row. The time went to the real mechanisms.

## 3. Mechanisms

Attribution is a one-switch-off ablation on the same binaries (no-graphics; lines differing from the golden, all-on → that switch off):
Test3 40→97 (A), Test4 40→84 (A), Test5 0→47 (A) / 22 (B), extend_test 0→7 (B) / 7 (C), `_test` 0→1 (F), `_test6` 0→8 (E),
loop_test6 0→8 (D), loop_test7 0→1 (D), depths_test2 and _test3 0→14 (G), registerClassTest2 0→12 (B). No other switch affects any of these rows.

**A. A Remove frees its depth at once** (`tag.c` `ng_vacate_pending_removal`). Remove2 of a clip with an unload handler, then Place at the same depth and
name in the same frame. We deferred the whole removal, so the Place found the old entry and merged with it: the old clip object was reused, and no
constructor ran. Now the dying entry moves out of its slot, the Place builds a new clip, and `run_pending_finalize` frees the old entry. Until the
tick ends, the name still resolves to the dying clip (lowest depth), as the goldens show. First divergence on master: T3 `static unload: undefined`
vs ours `0` (Test3), the T3 `dynamic load` slot (Test5), T5 missing `ctor: 1` (Test4/5).

**B. onLoad slots of placed clips** (`tag.c` `queue_placed_mc_onload`), read off registerClassTest2, extend_test and ActionOrderTest5:
- a clip with any clip event runs its `onLoad` method right after `onClipEvent(load)`, before its own frame-1 script. No class is needed, and the
  handler is looked up at that moment;
- a class clip without clip events runs `onLoad` after every script of the tick, and so does a clip attached by a DoInitAction;
- a goto starting inside a script runs the waiting loads before the target frame's scripts.
- Refuted on the way: resolving the handler through `actionDispatchMCOnLoad` finds `_root.onLoad` by bare variable and broke `_test4`.

**C. A nested child's own `onUnload` method** runs before its parent's (`tag.c` `fire_entry_unloads`). The child was invalidated before anyone queued it.

**D. A backward replay that places and then removes a clip** (`tagRemoveObject2`, `aq_drain`). With an unload handler, Flash initializes and constructs
it, keeps it reachable for the rest of the tick, then unloads it. We returned early and left it on stage for good. Without a handler it is destroyed at
once and never constructs. Limited to frames before the target: in `_test6` (9 → 5 → 4), frame 5's own Remove neither unloads nor re-constructs.

**E. Load slot of a goto-placed clip**: right before its own frame-1 script (`4+x+5+xx`), not in a block of loads (`4+5+x+xx`). A clip the sweep
removes again keeps the load in its placement slot.

**F. Halt check** (`action.c` `actionBaseClipRemoved`). A SWF6+ function whose own base clip is alive was aborted because the *calling* frame script
belongs to a removed clip, so `_root.note()` called from the dying `mc_blu` printed nothing. Ruffle checks only the running function's base clip.

**G. Constructs of goto-placed clips** run when the first `CallFunction` after the goto returns, not at the end of the tick. In depths_test2 that is
after `note()`; in _test3, after `check_equals()`. "On first reference to the clip" was tried and refuted by _test3, which reads `static3.myThing`
first. This is the **narrowest-evidence rule**: two goldens, both a GotoFrame opcode followed by CallFunction. CallMethod is not hooked. Capture requested.

## 4. HOLDs, with the completion mechanism

- **`init_action/InitActionTest`, misc-swfc `action_execution_order_test10` (2 rows, M).** The recompiler hoists every DoInitAction to the top of its
  frame (`swf.cpp`, `current_frame_init_actions`). InitActionTest needs `mc1.onClipInitialize` before `mc2.init_actions`; test10 needs `mc4` to exist
  when its init actions run. One rule fits both: a sprite's init actions run when it is first instantiated (the clip object already exists, before its
  initialize event), or at the tag if it was already placed. Completion: emit DoInitAction in tag order, and have the Place run the init actions of a
  not-yet-initialized symbol. Risk: every AS2 class movie depends on this order, so it needs a full A/B and an FP32 capture first.
- **`loop/loop_test10` (1 row, M).** First divergence: the second `mc1 initialized`. The replayed Place of `mc1` meets the surviving `mc3` at depth 100 and
  is folded into it. Flash replays mc1 and mc2 as transient clips (initialize, then unload) and still keeps mc3 (matched by ratio). The later
  `/instanceN` failures are the same cause: the transient clips consume instance numbers. Completion: replay into a shadow depth list and merge at the end.
- **`action_execution_order_extend_test__fp9`** (now ruffle_matched): FP9 does not run a second `mc_blu enterFrame`. Needs variant-grading step 2.

## 5. Tick cuts (`flash_fixes` test.toml candidates; `fixes.json` not edited)

Each golden is a finite recording of a movie that loops forever. Measured with the patch by temporarily changing only `num_ticks` (now 30):

| test | num_ticks | result |
|---|---|---|
| `ActionOrderTest3` | 10 (9 also passes) | pass |
| `ActionOrderTest4` | 10 | pass |
| `RegisterClassTest4` | 8 (9 also passes; 7 and 10 do not) | pass |
| `PlaceAndRemove` | 192 | pass |
| `PlaceAndRemove__fp9` | 182 or 183 | pass |

Without the patch, on `f5e4b8a4`, both PlaceAndRemove rows pass at these values too; the other three stay `output_mismatch`, so they need both.

`num_ticks` is per test, so the two PlaceAndRemove variants cannot both pass from one value; 192 serves the canonical fp10 row. PlaceAndRemove prints
one `Done` every two ticks, so 30 ticks can give at most 15 of the golden's 96 lines. Precedent: `from_shumway/timeline/nav/clipDepth` (3 → 4).

## 6. Evidence

- **Candidate scan.** 646 AVM1 rows have a clip event, `onEnterFrame`, `onLoad`/`onUnload`/`onConstruct`, `attachMovie`, `registerClass`,
  `removeMovieClip`, a Remove tag or at least two scripted sprites (the s29 scan had about 174). The scan covers avm1, from_gnash, from_shumway,
  timeline, import_assets, visual and 81 `regression` rows.
- **A/B method.** One binary per row and mode, run with all seven switches on, then all off, and the raw outputs compared (-O0 builds).
- **No-graphics: all 646 rows.** 12 differ: exactly the 12 non-variant rows of §1. Every one moves toward the golden.
- **Graphics: 387 of the 646**: all 381 rows with a trigger other than `onEnterFrame` alone, plus 6 `onEnterFrame`-only goto rows. The same 12 rows
  differ, the same way. **Not run in graphics:** the other 259 `onEnterFrame`-only rows (none moved in no-graphics).
- **`__fp9` rows: all 62 from_gnash variants, no-graphics.** One differs, `extend_test__fp9` (mismatch → ruffle_matched). In graphics only
  `action_execution_order_test__fp9` was run (pass).
- **Against the committed CI results:** no row in either mode is worse than its committed status.
- **On the newer master `12953aa2`** (the delivered patch), no-graphics: the 387 graphics-sweep rows again. The same
  12 differ on/off, with the same verdicts, and no row is worse than its committed status. Graphics was not repeated on this tip.
- **-O2 check.** The brief rows, `_test11`, `RegisterClassTest4` and `_test__fp9` at the default optimization, both modes: the verdicts in §1.
- **Switches off = origin/master.** Raw no-graphics output of a clean `f5e4b8a4` build is byte-identical to the all-off output on 18 of 18 rows
  (the brief rows, `_test11`, `RegisterClassTest4`).
- **Pixels.** 160 rows with a Remove tag, clip event or `onUnload`, ticks 1-12 captured on and off (3 rows captured nothing: `goto_rewind_movieclip_replace`,
  `onunload_type1_args`, `onunload_type1_local_frame`). 11 differ, all of them rows of §1. I viewed three: `displaylist_depths_test2` and
  `registerClassTest2` change only in their on-stage trace text; in `loop_test6` master leaves `movieClip2`'s square on the stage for good and the
  patch removes it, in line with the golden's `movieClip2 unloaded`. The 22 image-graded rows of the graphics sweep keep their status: 3 fail, with
  the same outlier counts as the committed baseline.
- **Not done:** full CI, emcc or browser runs, AVM2 and the other misc suites. The patch touches shared placement code, so run `categories=full` once on landing.

## 7. Functions touched (for the browser-ladder session)

- `swf.c`, `swf_core.c`: `ng_executeGotoCatchUp` only (one call, `actionAQSettleLate`, at the top).
- `tag.c`: **`tagPlaceObject2`, `tagPlaceObject2Ratio`** (the vacate at the top, one call after the clip pre-create: possible overlap with the browser
  ladder), `tagRemoveObject2` (catch-up arm), `process_sprite_init_at_depth`, `aq_dispatch_clip_load`, `queue_clip_load_events`, `fire_entry_unloads`,
  `ng_depth_has_pending_finalize`, `queue_pending_finalize_mc`, `run_pending_finalize`, `tagDoInitActionGuarded`. New: the `ng_*_enabled` switches,
  `ng_live_entry_mc`, `queue_placed_mc_onload`, `ng_vacate_pending_removal`, `clip_load_is_for`.
- `action_queue.c`: `actionQueueCallbackEx`, `aq_drain`, and the entry pickers (`actionDrainAllInPriorityOrder`, `aq_drain_one_onload_or_script`,
  `actionAQExecHasPending`, `actionAQRunExecNewer`, `actionDrainOnloadScriptAbove`, `actionDrainOnloadAndScript`: each now skips a `late` entry).
  New: `actionAQMarkLastLate`, `actionAQSettleLate`, `actionAQMoveMatchingToBack`, `actionAQDrainGotoConstructs`.
- `action.c`: `findOrCreateMovieClip`, `resolveSlashPathToMCImpl` and three arms of `actionGetMemberImpl` (a dying clip is not re-bound to the new entry's
  depth), `actionFinalizePendingRemovals`, `actionBaseClipRemoved`, `actionQueueMCOnLoad`, `actionCallFunction` (now a wrapper). New:
  `aq_dispatch_placed_onload`, `actionQueuePlacedMCOnLoad`, `actionQueueOwnOnUnload`. Nothing in `setupNativeFuncOwnProps`.
- `swf.h`: two trailing `u8` fields on `DisplayObject`. **`tag_stubs.c`: not touched.**

**Browser build.** A, B, C and E sit in the CI arms (`NO_GRAPHICS || OFFSCREEN_RENDER`). D, F, G and the queue changes are in shared
code, so they reach the browser too. No emcc here: a host-gcc syntax pass over the four files with the browser defines (stubbed emscripten headers)
gives the same diagnostics as master, but nothing was run in a browser. Each switch has a `-D<NAME>_OFF` form for a browser A/B.

`child_probe` requests, patch vs master:
1. `loop_test6` and `loop_test7` (D is live in the browser: is the replayed clip gone from the stage after the tick?);
2. `displaylist_depths_test2/3` (G) and `action_execution_order_test` (F);
3. `ActionOrderTest5`, `registerClassTest2`, `action_execution_order_extend_test`: expected unchanged until A/B/C are ported;
4. one real game with a backward `gotoAndPlay` over clips that have unload handlers, for D.

## 8. Upstream drift: `action_execution_order_test4`

Ruffle `fa93ad79f` ("avm1: Fire the root's load event after its first frame's actions") made it pass, together with `root_onload` rows, and applies only
to the initial root. We already passed test4 on master, and the patch keeps it. `ec0cb89c2` (frame scripts run from the cleanup queue in nested goto
frames) is the other behaviour change in that range.

## 9. New unclaimed leads

- DoInitAction timing (§4) is one recompiler + Place change worth two Flash rows, and may explain other init-order rows.
- Shadow-list goto replay (§4, loop_test10) is the general form of D and E; it would replace both special cases.
- `HitTest-v8` (`from_gnash/actionscript.all`) and `matrix_accuracy_test1__fp9` (misc-swfc) grade better here than in the committed no-graphics
  results with my switches on or off, so the committed file predates an earlier fix.

## LOCAL ORACLE REQUESTS

- FLASH: `ActionOrderTest3`, `ActionOrderTest4`, `RegisterClassTest4`, trace, 10 and 30 frames, direct: is the golden a prefix of the longer run? (supports the tick cuts)
- FLASH: `PlaceAndRemove`, trace, 192 and 200 frames, direct: 96 `Done` lines at 192, and still printing after.
- FLASH: a small variant of `displaylist_depths_test3`, trace, 10 frames, direct: after the backward `gotoAndStop`, (a) no function call, (b) a
  CallMethod on `_root`, (c) `gotoAndStop()` as a method instead of the opcode. Compare where `onClipConstruct` prints. Decides how far G generalizes.
- FLASH: a small variant of `loop_test7`, trace + image, 10 frames, direct: the Remove on the goto's target frame instead of the frame before it, no
  second goto. Is the clip unloaded and off the stage? Decides D's target-frame limit.
