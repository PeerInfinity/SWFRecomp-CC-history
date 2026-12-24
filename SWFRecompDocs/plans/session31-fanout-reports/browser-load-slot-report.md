# browser-load-slot: report (2026-12-23, browser ladder, s31 #2)

Code: master `f4720425d` (browser only). Local branch, not pushed: `local/s31-delete-remove-place-folding`
@ `c98bbca66`, two commits on top of `f4720425d` (`1efd6158a`, `c98bbca66`).

## Verdicts

| Item | Verdict |
|---|---|
| 1. Smokes owed | No regression found. One correction to an old note: the Doodle Jump "miss" is the game's own game-over frame |
| 2. `loop_test10`, `RegisterClassTest4` | FIXED in the browser, both print Flash's trace. `action_execution_order_extend_test` fixed too |
| 3. Unreachable folding code | DELETED on the local branch; generated C identical over 5,633 SWFs |
| Added by the coordinator: AVM2 HIGH shape | Browser draws what native draws |

## 1. Smokes (master 878a06fc1 unless said otherwise)

- **Doodle Jump**: 5/5 alive. In a later A/B, master and the port each scored 5/6 with the polling method. A per-tick log
  of the root frame (6 runs each) had all 12 runs reach gameplay (0 -> 1) at tick 4 and stay there. On the final port
  build 6/6 reached gameplay and one went 1 -> 2 at tick 16, 0.6 s later.
  - Root frame 2 is the **game-over** screen: its tags place the clip named `gameover` and remove `hero`. The probe does
    not steer, so on some random levels the hero falls at once. The old "0 -> 2 miss" is most likely this, with the
    0.7 s polling missing frame 1; the old misses themselves were not logged per tick.
  - Both builds pause after PLAY (up to about 3 s with few or no ticks) and recover. Seen on master and on the port, on
    software rendering with a busy machine. Cause not established.
- **DoInitAction + `Object.registerClass`**, browser = Flash golden: `InitActionTest` 17/17 lines, `InitActionTest2`
  29/29, `registerclass_test3` 27/27, `action_execution_order_test10` 16/16. Native was not re-run here.
- **N**: 984 lines. The first run differed in one `h=` field at t=444; a second run of the same build was identical.
- **HIGH shapes, AVM1**: `avm1_lines_in_open_fill` 385 channels differ (max 24), `avm1_stroke_style_id_order` 60. Both
  equal the native figures.
- **HIGH shape, AVM2**: the suggested `acid-child` and `acid-color-2` are AVM1 movies, so they do not run
  `avm2_display.c`. Used `regression/avm2_stroke_curve_scale_s16_w4_k0` (Flash golden). Channels off Flash: native
  10,110, browser 10,324. Browser against native: 1,474 pixels differ, 139 of them by more than one level. The browser
  figure is from a page screenshot, not a GPU readback.

## 2. The onLoad slot, the goto load slot and rewinds

`99162544a` and `d9e2d5856` put Flash's behaviour behind `#if defined(NO_GRAPHICS) || defined(OFFSCREEN_RENDER)`.
In `SWFModernRuntime/src/libswf/tag.c` (functions touched, for the slots editing the same file; lines at `f4720425d`):

| Function | Change |
|---|---|
| `advance_sprite_frames_impl` (1455, wrap at 1880) | a looping sprite raises `g_loopback_replay` in the browser too; the browser-only `g_nested_loopback_quiet` arm is gone |
| `queue_clip_load_events` (13668) | `load_deferred` ungated |
| `queue_placed_mc_onload` (13693) | ungated |
| `tagPlaceObject2` (13928) | "survives the rewind" block ungated |
| `tagPlaceObject2Ratio` (14899) | same, plus the browser-only same-character/same-ratio early return now takes the instance number during a rewind (15001) |
| `fire_entry_unloads` (16365) | a nested child's own `onUnload` method is queued in the browser too |

**Browser, before and after** (child_probe; all on the final source unless marked):

| Row | Before | After |
|---|---|---|
| gnash `loop_test10` | differs at line 6 | 28/28 = golden |
| gnash `RegisterClassTest4` | differs at line 3 | all 42 golden lines match, then the movie loops on |
| gnash `action_execution_order_extend_test` | 11 passed, 3 failed | = the FP10 golden (13 passed, 1 failed, as in Flash) |
| new `avm1_rewind_ratio_instance_number` | `instance4` at line 10 | 15/15 = Flash (`instance6`) |

- The **new fixture** (golden captured from Flash Player 32) covers the instance-number rule for tags with a ratio. It
  exposed the early return in `tagPlaceObject2Ratio`, which skipped the block the brief named. Native passes in both modes.
- **Wider browser rows**: 16 of 18 matched their goldens. These builds predate the `fire_entry_unloads` change, and
  loop_test2/5/6 also predate the `tagPlaceObject2Ratio` early-return change; `loop_test8` and `ActionOrderTest3` were
  repeated on the final source and match. The 17th is `action_execution_order_extend_test`, fixed above. The 18th,
  `place_and_remove_object_insane_test`, fails 3 checks with output identical to master's (see Next).
- **Games on the final source**: N 984/984 identical, Doodle Jump as above. No wasm-ld warnings.

**Native proof.** `gcc -E -P` of `tag.c`, before (878a06fc1) and after, same md5:
no-graphics `96710b8bb9f53e2ba7a72805b38909f0`, graphics `43e757d4e0115dc8d4e72648c1565268`. No CI grade is needed for the
runtime change. The new fixture adds one row, expected to pass in both modes.

## 3. Local branch (changes CI code, for the coordinator to land)

1. `1efd6158a` deletes the unreachable Remove + Place folding (`swf.cpp` -62, `swf.hpp` -13). Recompilers before and
   after gave identical C for all 5,633 mirrored SWFs (4 return rc 2 in both).
   `tagReplaceObject2RatioWithClipActions` in `tag.c` now has no emitter; it was left in place.
2. `c98bbca66` deletes `g_nested_loopback_quiet` and its two tests (`tag.c` -25). Nothing sets it since `f4720425d`. It
   changes the preprocessed `tag.c` of the test builds, so it needs a grading run; expected ledger: no row moves.

Native check of the branch: `avm1_rewind_ratio_instance_number` and `avm1_remove_place_clip_actions` pass in both modes. Nothing else was run on it.

## Next

- **Browser root loop wrap**: `swf.c:1475` keeps `g_pending_natural_wrap_promote` for the offscreen build only, "pending
  probe coverage". It is the likely reason for the three failures in browser `place_and_remove_object_insane_test`
  (inferred from the code comment, not tested). The Snake restart flow must be probed with it.
- `SWFRecompDocs/reference/browser-wasm-gate-inventory.md` was not regenerated; its line numbers and the gates removed
  here are stale.
- Judge Doodle Jump by the per-tick root-frame log (reached frame 1), not by polling for "not on frame 2".
