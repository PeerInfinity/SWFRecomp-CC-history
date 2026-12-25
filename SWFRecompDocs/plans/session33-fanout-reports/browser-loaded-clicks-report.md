# s33 browser-loaded-clicks: mouse, keys and gotos in a loaded movie; the display-list queue gates

On `master` (browser-only, native source unchanged): `93dea42f0` (queued constructors) and `4497c2d5c` (scale and `this`
read back, gate inventory). **Not pushed, change native builds, to be graded and landed by the coordinator**:
`local/s33-loaded-movie-input` (`d9da8209b`) and `local/s33-telltarget-properties` (`7fc871139`), both branches of the
main repo on this machine, based on `93dea42f0`. No CI was dispatched.

## Verdicts

| Item | Verdict |
|---|---|
| 1. Clicks in a loaded movie | A shared bug, not a browser arm: the native build fails the same probes. Fixed on the local branch; three fixtures equal Flash Player 32 (FP32) natively and in the browser. PLAY and SLUG start their games, which then do not play right (§5) |
| 2. `dlr_rebase_queue_cb`, `dlr_scrub_queue_cb` | Ported. The probe stopped at line 12 of 23 in the browser, now equal |
| 3. Other `unprobed` gates | 4 ported, 4 closed by a probe; 8 left |
| Not in the brief | `tellTarget("a"){ _x = 12 }` did not move the clip, in any build. Fixed on the second local branch |

## 1. Loaded movies (local branch)

One child is loaded into a clip of the timeline (`t`) and into a `createEmptyMovieClip` clip (`h`), whose clips live in a
shell (`mc->loaded_dl_shell`) that no walk of the root list reaches. What was wrong, in native and browser alike:

| Symptom | Cause | Fix (lines at `d9da8209b`) |
|---|---|---|
| `stop()` in the loaded movie stopped the clip that holds it; the movie ran on | the current sprite is the holder's | `loadedMovieTimeline` (`action.c:29801`), asked first by `actionStop` and `actionPlay` (44147, 44110) |
| A button's `gotoAndStop` in the loaded movie did nothing | `actionChildMovieBareGoto` only knew the movie whose frame script is running | same helper (30388) |
| A goto from outside never ran the target frame's script | the script was dropped on purpose | `actionChildMovieGoto` (30238) defers it to the movie's next slot, as FP32 does |
| That script ran as the root's | it was queued without a clip | `childMovieRunDeferredScript` (30180) drains it while the movie is current |
| `onClipEvent(press, release, rollOver, rollOut, keyDown, keyUp)` silent in `h` | the walks start at the root list | `collect_loaded_shells`, `loaded_shell_alive` (`tag.c:13199`, 13234), used by `dispatch_clip_event_press`, `_release`, `_roll`, `_flag` |
| `on(keyPress)` only fired for a button on the root | same | `button_key_actions_dl` (18003), `dispatch_button_key_actions` (18050) |

| Fixture (golden = FP32 LNX) | Browser before | After, browser | After, native graphics |
|---|---|---|---|
| `avm1_loaded_movie_input` | 27 of 47 lines, first difference at 3 | equal | pass |
| `avm1_loaded_movie_keys` | first difference at 3 | equal | pass |
| `avm1_loaded_movie_outer_goto` | first difference at 7 | equal | pass |
| `avm1_loaded_movie_buttons` (s32) | equal | equal | pass |

Flash's rule for a goto the parent issues: the target script runs in the same tick, after the parent's scripts. From the
movie's own slot it runs in the next tick.

Native runs. The fixtures pass in graphics and no-graphics on `91d52886f` plus both branches. 39 loaded-movie, button and
drag rows of `regression/` and 24 mirror rows pass with this branch alone
(`avm2_avm1_child_goto` and `avm2_avm1_child_unload` were cut off by a time limit at first and rerun on `3a8fbcfd0`); 73 mirror rows (mouse, key, focus, goto, load,
`tellTarget`) with both: 72 pass, `globals_monkeypatch` fails as it did before. All in graphics, single tests. Expected
flips in the suites: none predicted beyond the new fixtures.

Landing: as of `3a8fbcfd0` each branch conflicts with master only in `regression/README.md`, where all sides append rows
(keep all).

## 2. Queued constructors and a list that moves (`93dea42f0`)

The queue exists in the browser (`queue_register_ctor`), so both callbacks were live gaps: after a placement at a high
depth the queued constructor kept a pointer into the freed list. Fixture `avm1_list_growth_queued_constructor`: root list
1024, clip list 64.

## 3. Other gates (`4497c2d5c`)

Probe `avm1_clip_state_reads`, FP32 golden. Ported: `this` by name inside `tellTarget` (`actionGetVariableImpl`), and
`_xscale`, `_yscale`, `_rotation` of a clip the timeline scaled (`actionGetMemberImpl`; they read 100, 100, 0). Closed, equal
to FP32: `tellTarget` through a variable, and the three catch-up gates (`advance_sprite_frames`,
`advance_nested_sprite_frames`, `presync_nested_sprite_currentframe`).

**Do not port the `getDepth` gates as they are.** FP32 gives -16384 for a named shape in SWF 8 (it is `_level0`); the native
arm gives `undefined`. The browser value was not measured.

Native proof for both pushed commits: preprocessed source of `action.c`, `tag.c`, `swf.c`, `swf_core.c`, `tag_stubs.c`
under three define sets, 15 of 15 equal.

## 4. Bare property writes inside `tellTarget` (local branch 2)

`actionSetVariable` stored `_x` as a variable on the target clip. It now goes through `setMCBuiltinProperty`; `_name` goes
through `actionSetMember`; `_alpha` written this way also updates the colour `Color.getTransform` reads. `with` was already
right except for that colour. `avm1_clip_state_reads` lands with this branch: it fails natively without it. This reaches
every AVM1 row that writes a bare property from a sprite, so grade it apart from §1 if a row moves.

## 5. Open

1. **Copies made inside a loaded movie.** Snake after SLUG draws copies of its menu; Doodle Jump after PLAY has no
   platforms and stands still (watched for 50 s, frames keep counting; alone it plays). Snake's cause by reading: `actionCloneSprite` looks for the source in the caller's
   `display_obj`, which a shell holder does not have, and `ng_cloneSprite` has no display-list slot for clones in the
   browser on purpose. Doodle Jump was not traced. Probe with FP32 golden, failing natively too:
   `browser-loaded-clicks/open-probes/avm1_loaded_movie_spawn` (`duplicateMovieClip` as a function gives nothing in `h`;
   clones lose their first script and `enterFrame`).
2. `open-probes/enterframe_handler_goto`: a goto inside `onEnterFrame` runs the root's queued script inside the handler, and
   `clip.onEnterFrame = undefined` then has no effect. Any clip, every build. Still so after `b45faa5e3`.
3. `open-probes/loaded_holder_enterframe_order`: after a load, `h` runs its `onEnterFrame` before a clip made later (a load
   makes the clip the newest); we keep the creation order.

Pictures: `browser-loaded-clicks/zz_dj_child_cmp.png`, `zz_snake_child_cmp.png` (three before, three after).

## 6. Smokes

Built from `91d52886f` plus both local changes, linked with `--fatal-warnings`, no linker warning.

| Movie | Result |
|---|---|
| N alone, scripted run | 984 of 984 `NF` lines equal to the reference |
| Doodle Jump alone | PLAY starts it, platforms and score move (8112 after 40 s) |
| Doodle Jump and Snake in a loader | the click works, the game does not play right (§5.1) |

## Next

**Clones and attached clips inside a loaded movie** (§5.1): start natively from `avm1_loaded_movie_spawn`, then the browser
arm of `ng_cloneSprite`; done when both wrappers play.
