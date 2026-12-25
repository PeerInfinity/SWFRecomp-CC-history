# w2-loaded-spawn: copies and attached clips made inside a loaded AVM1 movie

## Verdicts

- **GO.** `avm1_loaded_movie_spawn` (Flash Player 32 golden) goes from MISMATCH to PASS in both modes, in both holders.
- **The fault is wider than the brief says.** A movie that was never loaded has it too: a copy of a clip was no real
  instance. In a sprite of a plain movie, `c1` and `c2` never ran their first script.
- **The picture:** all copies draw at the right place, with their colour, scale and drawing, one and two levels deep.
  This is judged against the player's rules (Ruffle's `clone_sprite`), not a capture.
- **No loss:** 276 rows with `loadMovie`, `MovieClipLoader`, copies or `attachMovie`, and their 30 variant rows, give the same output as
  without the patch. 161 of 163 canary pictures are identical; the two others are the new probe's.
- **Not run:** the browser. Its code compiles; see "Browser arms".
- **Waiting for Flash:** two probes that cover the rest of the task (removal, two levels, clip events, picture).

## New files

- `ruffle-tests/tests/swfs/regression/avm1_loaded_movie_spawn/`: `test.swf`, `child.swf`, `test.toml`, `output.txt` (the
  Flash Player 32 golden of the open probe). The patch is written with `--binary`, so it carries the two SWFs.
- `SWFRecompDocs/plans/session33-fanout-reports/w2-loaded-spawn-oracle/avm1_loaded_movie_spawn_deep/` and
  `.../avm1_clone_clip_events/`: generator, SWFs, `test.toml`, `input.json` (second one), `our_trace.txt` (our output, **not a golden**).
- Edited outside the patch: `regression/README.md` (one row) and `.gitignore` (a rule that allows SWFs in this report directory).
  The coordinator can drop the `.gitignore` rule if the probes go to the history repo.

## Before and after

Clean `origin/master` `fb871270` against the delivered tree, same box.

| row | mode | before | after |
|---|---|---|---|
| `regression/avm1_loaded_movie_spawn` | graphics | MISMATCH | **PASS** |
| `regression/avm1_loaded_movie_spawn` | no-graphics | MISMATCH | **PASS** |
| 28 other rows with a copy (`clone_sprite_*`, `duplicate_movie_clip*`, gnash, Shumway, `regression/avm1_clone_*`) | both | PASS | PASS |
| `avm1/globals_monkeypatch` | both | MISMATCH | MISMATCH |
| `avm1_loaded_movie_spawn_deep`, `avm1_clone_clip_events` | both | no golden | no golden; the output changes |

`avm1/globals_monkeypatch` fails on both sides with the same output.

## What was wrong, and what does it now

| # | fault | owner now |
|---|---|---|
| 1 | A copy got a struct and a child list, but no playhead, first script or place in the attached-clip pump | `tag_stubs.c:2893` `ng_cloneLibrarySprite`: the copy goes through `ng_attachMovie`, then takes matrix, colour, drawing and clip events |
| 2 | The function and opcode forms looked for the source only in the caller's `display_obj` list. A holder made by `createEmptyMovieClip` has only the loaded movie's shell; a timeline holder's list length was stale while the movie's own frame ran | `action.c` `actionCloneSprite` (`:75368`), reachability check |
| 3 | A clip attached by a loaded movie's own frame script was not drawn when the holder stands on the timeline: its entry in the parent's list was overwritten when the list was swapped out | `tag_stubs.c:979`, `parent_active` |
| 4 | Copies did not take the source's drawing, or lost its alpha | `action.c:40010` `actionCopyDrawing`; `:40689` `actionFindMCForDisplayObj` ties the entry to its clip by the shared child list, not by a unique name |
| 5 | The clip events of a copy that stands in no list never fired | `tag.c:8140` `clone_with_events_next`, `:8157` (enterFrame), `:13629` (press, release, roll); unload in `tag_stubs.c:2869` |
| 6 | `RemoveSprite` took the first clip of that name anywhere: `c1` in `h` removed the one in `t` | `action.c:75596` `removeSpriteTarget`: the running clip's child, or the path |
| 7 | A clip attached or copied to an occupied depth of a clip other than `_root` left the old one there; one of the same name kept the old variables and drawing | `tag_stubs.c:552` `attach_evict_sibling` |
| 8 | A lookup that met the parent's alias entry bound the clip to it, and the clip lost its events | `action.c:26571` `mcSetDisplayObj` |
| 9 | `_x` of a script-placed clip read 0 between its removal and its unload | `action.c`, `_x` read of a clip with `pending_removal` |

Copies that keep the old way: buttons, text fields, a raw opcode depth below 16384 and a negative (timeline) depth. Shumway
`dontremove` and gnash `displaylist_depths_test9` pin the last two.

## Gate

Tests as downloaded at Ruffle `8ac301c93`. Every *after* run is on the delivered tree with `--recompile`, except the variant rows
(built from the same sources, without the flag).

| run | rows | result |
|---|---|---|
| headline rows, clean master `fb871270` against the patch, both modes | 32 | only the three probes differ |
| gate, graphics | 276 | 271 PASS, 2 ruffle_matched, 3 MISMATCH |
| variant rows (`__fpN`, `allow_networking`), graphics | 30 | same output as clean master `c373b97f` |
| render canary, `fb871270` against the patch | 115 tests, 163 pictures, 67 traces | identical but for `avm1_loaded_movie_spawn_deep` |

- **The gate's *before* leg is older:** it ran on `acd6e697`, master as first fetched. The 276 rows had the same traces and verdicts then.
  Not passing on both sides: `avm1/globals_monkeypatch`, `avm1/movieclip_hittest_shapeflag`, `mixed_avm/avm1_loads_avm2` (MISMATCH),
  `avm1/movieclip_library_state_values`, gnash `TextFieldTest` (ruffle_matched).
- 10 variant rows do not match their golden on either side (`MovieClip-v6/7/8` at fp13, fp16, fp21; `action_execution_order_test12__fp9`).
- `allow_networking__internal` failed once on a shared build directory (two variants of one test at a time). Alone, and in the last run, it passes.
- Not run: the whole regression suite. The gate holds its rows that load a movie, attach or copy a clip; CI runs the rest.
- The no-graphics leg ran on the 32 headline rows only. `tag_stubs.c` is shared, so CI should grade both modes.

## EXPECTED-FLIP LEDGER

| axis | test | change |
|---|---|---|
| trace | `regression/avm1_loaded_movie_spawn` | new row: PASS (graphics and no-graphics) |
| trace | any other row | none |
| pixel | any row | none |

## Browser arms

Read with `cpp -D__EMSCRIPTEN__ -DUSE_WEBGPU`, without `OFFSCREEN_RENDER`; `gcc -fsyntax-only` on `tag.c`, `tag_stubs.c` and `action.c`
gives no diagnostic that clean master does not give. **None of these ran:**

| arm | what I read |
|---|---|
| `ng_attachMovie`, live first frame | A copy takes it as an attached clip does: its first script is queued behind the calling script |
| drawing | `render_attached_child` draws a copy from its own struct. No entry is written to a display list, as before |
| clip events | `load` drains from the same queue as before; enterFrame, mouse and unload code is compiled in |
| `hasClipEnterFrameHandlers` | Left out in the browser on purpose: its loop does not stop |
| re-attach under the same name | The struct is still reused, so a particle ring (Metanet N) should not leak |

To check in the browser: the probe; Snake after SLUG (menu copies); Doodle Jump after PLAY (platforms); Snake in play (a copy and a
removal each tick).

## Refuted

- *"Clones only fail inside a loaded movie."* See the second verdict.
- *All copies can take the new way.* Negative depths replace timeline entries; `displaylist_depths_test9` failed until they were left out.

## New unclaimed leads

- **Order of enterFrame in a holder without an entry (`h`):** we run a tick's clip events first and its frame scripts after; elsewhere
  the two are interleaved. In `t` the loaded movie's placed clips run before its copies. By creation order the copies come first. This is
  `w2-enterframe-goto`'s ground; the deep probe's Flash trace decides it.
- A drawing-only copy reads `_currentframe` 1 where its `createEmptyMovieClip` source reads 0. The deep probe shows it.
- A clip re-attached under its name keeps the children that scripts attached to it (native; the browser drops them).
- An AS `onUnload` of a clip replaced at its depth is not called.
- The removal paths still leave the removed clip's struct and child list allocated, as before.

## LOCAL ORACLE REQUESTS

Both directories are in `w2-loaded-spawn-oracle/`; once captured they can become `regression/` fixtures (add `output.txt`).

- FLASH: `avm1_loaded_movie_spawn_deep`, trace, 30 frames, direct. Compare with `our_trace.txt`: which copies exist, `_x`, `_xscale`,
  `_currentframe`, and the order of the `enterFrame`, `s1` and `s2` lines.
- FLASH: `avm1_loaded_movie_spawn_deep`, image, HIGH, frames 10 and 30, direct (it loads `child.swf`). Expected at 30: five equal rows, each
  with the scaled half-transparent red clip and its blue mark at x 10 and 70, red with a green mark at 110, purple at 150 and 190, red at 170.
- FLASH: `avm1_clone_clip_events`, trace with `--mouse`, 62 frames, screen. Compare: the events of `c1`, `v undefined` after `again`,
  one `unload` per removed copy.
