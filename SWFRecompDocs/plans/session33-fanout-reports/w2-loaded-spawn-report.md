SECOND DELIVERY: copies in a loaded movie now run in Flash's order, trace and picture.

# w2-loaded-spawn: copies and attached clips made inside a loaded AVM1 movie

## What this delivery adds

- **GO.** `avm1_loaded_movie_spawn_deep` equals Flash Player 32: all 273 lines, both modes, and the picture at frame 30
  (0 outliers, largest difference 1). It is now a regression fixture with Flash's trace and picture as goldens.
- **The order holds in all three holders.** The rules below came from comparing all three, so `t` and `h` are not an independent check.
- **`avm1_clone_clip_events`:** the script lines and all mouse lines of `src` in your second capture are equal to ours. They showed
  two faults the deep probe does not: a replaced copy keeps its name until its `unload` has run (`v one`), and two loaded movies both
  run their frame scripts before either's `unload`. **The mouse lines of the copies are not measured:** in the capture the mouse came
  after the copies were removed.
- **No loss** in the rows run; see "Gate". The browser was not run.

| what Flash does | owner now |
|---|---|
| A copy's `load` runs right before its own first script | `tag_stubs.c:330`; the browser: `:1141` |
| A clip made by a loaded movie's frame plays on from the next tick, not one later | `tag.c:2485`, called in `swf.c` and `swf_core.c` after the loaded movies' frames |
| In `h`, each clip's `enterFrame` runs right before its own script, newest first | `tag.c:8526`: the shell joins the root pass while one of its clips has a script waiting |
| An `unload`, and the first script of an attached clip, wait until the last loaded movie's frame script is queued | `action_queue.c:329` (`held`), `action.c:31125` |
| A replaced clip with an unload stays for the tick, and its name means it | `action.c:33009` |
| A copy of an empty clip reads `_currentframe` 0 | the three clone functions in `tag_stubs.c` |

**Not decided by the probe:** the root has no script in the ticks compared, so where a loaded clip's `enterFrame` stands against a root
script in the same tick is not measured. In `h` it now runs before that script when a script of a clip in the holder waits, and after it otherwise.

## Verdicts of the first delivery

- **GO.** `avm1_loaded_movie_spawn` (Flash Player 32 golden) goes from MISMATCH to PASS in both modes, in both holders.
- **The fault is wider than the brief says.** A movie that was never loaded has it too: a copy of a clip was no real
  instance. In a sprite of a plain movie, `c1` and `c2` never ran their first script.
- **The picture:** all copies draw at the right place, with their colour, scale and drawing, one and two levels deep. Flash's picture agrees.
- **Not run:** the browser. Its code compiles; see "Browser arms".
- **Waiting for Flash:** the mouse events of a copy (`avm1_clone_clip_events`).

## New files

- `ruffle-tests/tests/swfs/regression/avm1_loaded_movie_spawn/` (first delivery, landed): `test.swf`, `child.swf`, `test.toml`, `output.txt` (the
  Flash Player 32 golden of the open probe). The patch is written with `--binary`, so it carries the two SWFs.
- `ruffle-tests/tests/swfs/regression/avm1_loaded_movie_spawn_deep/` (second delivery): `create_test_swf.py`, `test.swf`, `child.swf`,
  `test.toml`, `output.txt` and `end.expected.png` (both Flash Player 32).
- `SWFRecompDocs/plans/session33-fanout-reports/w2-loaded-spawn-oracle/avm1_loaded_movie_spawn_deep/` and
  `.../avm1_clone_clip_events/`: generator, SWFs, `test.toml`, `input.json` (second one), `our_trace.txt` (our output, **not a golden**).
- Edited outside the patch: `regression/README.md` (two rows) and `.gitignore` (a rule that allows SWFs in this report directory).
  The coordinator can drop the `.gitignore` rule if the probes go to the history repo.

## Before and after

Clean `origin/master` `fb871270`, before either delivery, against the delivered tree. "Gate" compares with the master that holds the first.

| row | mode | before | after |
|---|---|---|---|
| `regression/avm1_loaded_movie_spawn` | graphics | MISMATCH | **PASS** |
| `regression/avm1_loaded_movie_spawn` | no-graphics | MISMATCH | **PASS** |
| 28 other rows with a copy (`clone_sprite_*`, `duplicate_movie_clip*`, gnash, Shumway, `regression/avm1_clone_*`) | both | PASS | PASS |
| `avm1/globals_monkeypatch` | both | MISMATCH | MISMATCH |
| `regression/avm1_loaded_movie_spawn_deep` | graphics | not a fixture then; after the first delivery MISMATCH, picture PASS | **PASS**, picture PASS |
| `regression/avm1_loaded_movie_spawn_deep` | no-graphics | not a fixture then; after the first delivery MISMATCH | **PASS** |
| `avm1_clone_clip_events` (not a fixture yet) | both | no golden | equals the capture, but for the mouse lines of the copies, which it lacks |

`avm1/globals_monkeypatch` fails on both sides with the same output.

## What was wrong, and what does it now

| # | fault | owner now |
|---|---|---|
| 1 | A copy got a struct and a child list, but no playhead, first script or place in the attached-clip pump | `tag_stubs.c:2972` `ng_cloneLibrarySprite`: the copy goes through `ng_attachMovie`, then takes matrix, colour, drawing and clip events |
| 2 | The function and opcode forms looked for the source only in the caller's `display_obj` list. A holder made by `createEmptyMovieClip` has only the loaded movie's shell; a timeline holder's list length was stale while the movie's own frame ran | `action.c` `actionCloneSprite` (`:75721`), reachability check |
| 3 | A clip attached by a loaded movie's own frame script was not drawn when the holder stands on the timeline: its entry in the parent's list was overwritten when the list was swapped out | `tag_stubs.c:1019`, `parent_active` |
| 4 | Copies did not take the source's drawing, or lost its alpha | `action.c:40358` `actionCopyDrawing`; `:41035` `actionFindMCForDisplayObj` ties the entry to its clip by the shared child list, not by a unique name |
| 5 | The clip events of a copy that stands in no list never fired | `tag.c:8293` `clone_with_events_next`, `:8310` (enterFrame), `:13959` (press, release, roll); unload in `tag_stubs.c:2948` |
| 6 | `RemoveSprite` took the first clip of that name anywhere: `c1` in `h` removed the one in `t` | `action.c:75950` `removeSpriteTarget`: the running clip's child, or the path |
| 7 | A clip attached or copied to an occupied depth of a clip other than `_root` left the old one there; one of the same name kept the old variables and drawing | `tag_stubs.c:572` `attach_evict_sibling` |
| 8 | A lookup that met the parent's alias entry bound the clip to it, and the clip lost its events | `action.c:26839` `mcSetDisplayObj` |
| 9 | `_x` of a script-placed clip read 0 between its removal and its unload | `action.c`, `_x` read of a clip with `pending_removal` |

Copies that keep the old way: buttons, text fields, a raw opcode depth below 16384 and a negative (timeline) depth. Shumway
`dontremove` and gnash `displaylist_depths_test9` pin the last two.

## Gate

Tests as downloaded at Ruffle `8ac301c93`. Every *after* run is on this delivery's native code. The recompiler is not changed.
*Before* is clean `origin/master` `3974aed1`, which holds my first delivery (`e56e29af`). Both sides ran on the same box with the same goldens.

| run | rows | before against after |
|---|---|---|
| headline rows, graphics and no-graphics | 32 | only `avm1_loaded_movie_spawn_deep` (MISMATCH to PASS) and `avm1_clone_clip_events` (no golden) differ |
| gate, graphics | 276 | same traces and verdicts: 271 PASS, 2 ruffle_matched, 3 MISMATCH |
| variant rows (`__fpN`, `allow_networking`), graphics | 30 | same traces and verdicts: 12 PASS, 18 ruffle_matched |
| render canary | 115 tests, 162 pictures, 67 traces | all pictures identical; only the trace of `avm1_loaded_movie_spawn_deep` differs |

- Not passing on either side: `avm1/globals_monkeypatch`, `avm1/movieclip_hittest_shapeflag`, `mixed_avm/avm1_loads_avm2` (MISMATCH),
  `avm1/movieclip_library_state_values`, gnash `TextFieldTest` (ruffle_matched).
- Not run: the whole regression suite, and the gate without graphics. This delivery changes the shared action queue and `swf_core.c`, so
  **CI should grade both modes.**

## EXPECTED-FLIP LEDGER

| axis | test | change against master |
|---|---|---|
| trace | `regression/avm1_loaded_movie_spawn_deep` | new row: PASS (graphics and no-graphics) |
| pixel | `regression/avm1_loaded_movie_spawn_deep` `end` | new picture: PASS (the landed code draws it right already) |
| trace, pixel | any other row | none |

## Browser arms

Read with `cpp -D__EMSCRIPTEN__ -DUSE_WEBGPU`, without `OFFSCREEN_RENDER`; `gcc -fsyntax-only` on `tag.c`, `tag_stubs.c`, `action.c`,
`action_queue.c` and `swf.c` gives no diagnostic that clean master does not give. **None of these ran:**

| arm | what I read |
|---|---|
| `ng_attachMovie`, live first frame | A copy takes it as an attached clip does: its first script is queued behind the calling script |
| drawing | `render_attached_child` draws a copy from its own struct. No entry is written to a display list, as before |
| clip events | A copy's `load` is queued just before its live first script (`clone_queue_live_load`, browser only, so no test here ran it); enterFrame, mouse and unload code is compiled in |
| scripts of attached clips made by a loaded movie's clip | Queued live, so they are held as scripts (`g_aq_attach_live`) |
| `hasClipEnterFrameHandlers` | Left out in the browser on purpose: its loop does not stop |
| re-attach under the same name | The struct is still reused, so a particle ring (Metanet N) should not leak. A clip with an unload is parked for the tick instead |

To check in the browser: both spawn fixtures; Snake after SLUG (menu copies); Doodle Jump after PLAY (platforms); Snake in play (a copy and a
removal each tick).

## Refuted

- *"Clones only fail inside a loaded movie."* See the second verdict.
- *All copies can take the new way.* Negative depths replace timeline entries; `displaylist_depths_test9` failed until they were left out.

## New unclaimed leads

- A clip re-attached under its name keeps the children that scripts attached to it (native; the browser drops them).
- An AS `onUnload` of a clip replaced at its depth is now called, by the same rule as `onClipEvent(unload)`. No capture shows it.
- `enterFrame` of a loaded clip against a root script of the same tick: see "Not decided by the probe".
- The removal paths still leave the removed clip's struct and child list allocated, as before.

## LOCAL ORACLE REQUESTS

- FLASH: `w2-loaded-spawn-oracle/avm1_clone_clip_events`, once more, with the mouse steps before the movie's frame 45, where the copies
  are made anew (they are removed at 56). A lower frame rate, or more empty frames in `create_test_swf.py` (`* 44` and `* 54`), gives the
  room. Compare the lines of `c1` with `our_trace.txt`. It can then become a `regression/` fixture; until then the mouse events of a
  copy follow the player's rules as I read them in Ruffle, not a capture.
- Done: `avm1_loaded_movie_spawn_deep`, trace and picture.
