# w3-avm1-children: AVM1 movies under an AVM2 `Loader`, and the mouse in loaded movies

Session 32, wave 3, slot `w3-avm1-children`. Merged with `origin/master` `5ca592147`; the clean leg is `9f8562f4c`, which has the same runtime. Runtime only: no recompiler change,
no `--recompile` needed. **Grade it with `categories=full`.** `timer.c` and `tag.c` are compiled in no-graphics too, so
the final run needs both modes.

**New files on this branch** (real files; the patch is made with `--binary`, so it carries the SWFs too)

- `ruffle-tests/tests/swfs/regression/avm2_avm1_child_unload/`: `UnloadProbe.as`, `make_children.py`, `test.swf`, `a.swf`,
  `b.swf`, `c.swf`, `output.txt`, `test.toml`
- `ruffle-tests/tests/swfs/regression/avm2_avm1_child_goto/`: `test.swf`, `child.swf`, `output.txt`, `test.toml`
- `ruffle-tests/tests/swfs/regression/avm1_loaded_movie_buttons/`: `test.swf`, `child.swf`, `input.json`, `output.txt`, `test.toml`
- `ruffle-tests/tests/swfs/regression/avm1_inherited_button_handlers/`, `.../avm1_hitarea_claim/`: `test.swf`, `input.json`,
  `output.txt`, `test.toml`
- in `SWFRecompDocs/plans/session32-fanout-reports/`: this report, `w3-avm1-children.patch`, and `w3-avm1-children-oracle/`
  (`avm1asm.py`, `make_mouse_probes.py`, `make_child_probes.py`, and `test.toml` / `input.json` of five probes; their SWFs
  are git-ignored, the two scripts write them)

**Changed outside the patch's path list, take it from the branch:** five rows in `ruffle-tests/tests/swfs/regression/README.md`.

## 0. Verdicts

| item | verdict |
|---|---|
| 1. order of two loads, order of the children | **GO.** Newest load first, for completion and for the scripts of every tick |
| 2. order in a tick | **GO.** Parent `enterFrame`; each child; then the timers |
| 3. `_root.onEnterFrame` of a child | **GO** |
| 4. `unload`, `unloadAndStop`, `removeChild` | **GO.** Every line of the capture that is not a timer line matches |
| 5. gotos on the child's own root | **GO.** The root has the rules of a main timeline. 79 of 79 lines of the capture (26 ticks) |
| 6. eight children per run | **GO.** No limit per run. At one time 127 (the `_levelN` table, `MAX_LEVELS` 128); a level is free again when its movie is unloaded. A 128th at once does not run, as the 9th did before. AddressSanitizer: section 5 |
| 7. `avm2/avm1_root` | **stays a mismatch.** 21 -> 32 of 59 lines match in order (18 -> 18 by position). L for the rest (section 4) |
| 7. `mixed_avm/avm1_loads_avm2` | **HOLD**, not attempted: M to L for one row, the host switch of `w1-avm2-loaders-report.md` section 4 |
| 8a. mouse in a movie in a `createEmptyMovieClip` clip | **GO.** 27 of 27 lines of the capture |
| 8b. inherited handlers | **GO.** 22 of 22 lines, once the input waits where the replay did |
| 8c. `hitArea` and buttons | **GO.** 17 of 17 lines |

## 1. What the captures show

All are Flash Player 32 (Linux), in the history repo under `wave-1-captures/`.

**A tick of the children** (`after-interim-3/unload.lnx.txt`, `w3-avm1-children/child_goto.lnx.txt`): parent `enterFrame`;
then the children, newest load first; in each, the frame scripts of its sprites, `_root.onEnterFrame`, the frame script of
the root; then the timers of all of them.

**The child's root is a main timeline**, not a movie loaded into a clip. A goto's target script runs in the same tick,
after the handler and after the script that was already due. A sprite placed in frame 1 survives a jump back and the loop,
and goes on with its own frames.
I had first built the other rule (the target script in the next tick, frame 1 placing its children again), which is what a
movie loaded by AVM1 does. The capture refuted it.

**Mouse.** A handler on the prototype of a registered class, or on `MovieClip.prototype`, makes the clip a target; a button
inside it then gets nothing. A `hitArea` elsewhere wins over a button below it. A button inside the clip's own art stays
silent when the `hitArea` is elsewhere: Ruffle's `mouse_pick_avm1` looks inside in that case, by its source. That is a
difference between Ruffle and Flash for `RUFFLE_VS_FLASH_DIFFERENCES.md`; I did not run Ruffle, and did not edit the file.

## 2. What was wrong in ours, beyond the brief

- The buttons in the movie of a `createEmptyMovieClip` clip live in the holder's shell, which the button walk never visited.
- Two movies that hold a clip of the same name (`s`) shared one display entry: `ng_mc_for_sprite_obj` took the first clip
  with that name anywhere.
- In the first frame of a movie loaded into a timeline clip, a bare clip name (`c`) resolved to a second clip under `_root`:
  the list was read with a depth of 0.
- In graphics, the button walk also ran at the end of a loaded movie's frame, over that movie's list as if it were the
  root's, and made such second clips too.

## 3. Fixtures and what their goldens are

`avm2_avm1_child_goto`, `avm1_loaded_movie_buttons`, `avm1_inherited_button_handlers` and `avm1_hitarea_claim`: the
captures as they are (`child_goto` cut to 26 ticks). `inherited` needed one change to its *input*: Flash replays one step in 250 ms, so frame
22 fell inside the first click there. `input.json` waits 18 ticks at that place.

**`avm2_avm1_child_unload` is not a plain capture.** Its lines without `timer` are Flash's, in Flash's order. Its 86 `timer`
lines are where OUR clock puts them (Flash has 81 before its cut): a 40 ms interval at 24 fps follows the wall clock in Flash, and some
lines fall one or two places from ours. So the row pins order, frames and unloading against Flash, and the timer positions
only against ourselves. `test.toml` says so.

## 4. `avm2/avm1_root`

On master the movie that the child loads with `loadMovie` (`child_via_loadmovie`) never ran: nothing fired the child's
`_root.onEnterFrame`, which issues the load. Now it runs, and after `child_via_mcl`, as in Flash: a `loadClip` of the last
tick is older than a `loadMovie` of this one. CI's count is by position, so it still says 18.

What is left needs AVM2 objects to be seen as AVM1 clips: `_level0` as the AVM2 root, the `Loader` as `_level0.as3Loader`,
clips created on them. L for one row. The register's "do not build a third gate" stands.

## 5. Before and after (same box; before = clean master, after = the final code)

The number is the matching lines; `image FAIL n` gives the outliers. The clean leg of the first five rows used the same fixture files.

| row | before, graphics | after, graphics | after, no-graphics |
|---|---|---|---|
| `regression/avm1_hitarea_claim` | MISMATCH (no-graphics: MISMATCH) | PASS 17 | PASS 17 |
| `regression/avm2_avm1_child_goto` | MISMATCH (no-graphics: MISMATCH) | PASS 79 | PASS 79 |
| `regression/avm1_inherited_button_handlers` | MISMATCH (no-graphics: MISMATCH) | PASS 22 | PASS 22 |
| `regression/avm2_avm1_child_unload` | MISMATCH (no-graphics: MISMATCH) | PASS 230 | PASS 230 |
| `mixed_avm/avm1_loads_avm2_doaction` | PASS 2 | PASS 2 | PASS 2 |
| `mixed_avm/avm2_loads_avm1_events` | PASS 26 | PASS 26 | PASS 26 |
| `regression/avm1_loaded_movie_buttons` | MISMATCH (no-graphics: MISMATCH) | PASS 27 | PASS 27 |
| `mixed_avm/avm2_loads_avm1_loads_avm2_doabc` | PASS 3 | PASS 3 | PASS 3 |
| `mixed_avm/avm2_loads_avm1_loads_into_root` | PASS 2 | PASS 2 | PASS 2 |
| `mixed_avm/avm1_loads_avm2` | MISMATCH 3 | MISMATCH 3 | MISMATCH 3 |
| `mixed_avm/avm2_loads_avm1` | PASS 14 | PASS 14 | PASS 14 |
| `mixed_avm/avm2_loads_avm1_doabc` | PASS 4 | PASS 4 | PASS 4 |
| `mixed_avm/avm2_loads_avm1_v9` | PASS 8 | PASS 8 | PASS 8 |
| `mixed_avm/avm2_loads_avm1_v10` | PASS 8 | PASS 8 | PASS 8 |
| `avm2/avm1_root` | MISMATCH 18 | MISMATCH 18 | MISMATCH 18 |
| `avm2/mouse_pick_avm1_root` | PASS 2 | PASS 2 | PASS 2 |
| `avm2/mouse_pick_loader_avm1` | PASS 42 | PASS 42 | PASS 42 |
| `avm2/avm1movie_addcallback_call` | PASS 14 | PASS 14 | PASS 14 |
| `avm2/loader_events` | PASS 92, image FAIL 188 | PASS 92, image FAIL 188 | PASS 92 |
| `avm2/localconnection` | PASS 890 | PASS 890 | PASS 890 |
| `avm2/loader_events_2` | PASS 35 | PASS 35 | PASS 35 |
| `from_shumway/avm1movie` | PASS 13 | PASS 13 | PASS 13 |
| `from_shumway/localconnection` | PASS 12 | PASS 12 | PASS 12 |
| `regression/avm2_load_order` | PASS 205 | PASS 205 | PASS 205 |
| `regression/avm2_loader_stub` | PASS 5 | PASS 5 | PASS 5 |
| `regression/avm2_localconnection_domain` | PASS 4 | PASS 4 | PASS 4 |
| `regression/avm2_localconnection_no_listener` | PASS 64 | PASS 64 | PASS 64 |
| `regression/avm2_localconnection_from_complete` | PASS 67 | PASS 67 | PASS 67 |
| `from_gnash/actionscript.all/TextFormat-v7` | PASS 174 | PASS 174 | PASS 174 |
| `from_gnash/actionscript.all/argstest-v7` | RUFFLE_MATCHED 1533 | RUFFLE_MATCHED 1533 | RUFFLE_MATCHED 1533 |
| `from_gnash/actionscript.all/argstest-v8` | RUFFLE_MATCHED 1906 | RUFFLE_MATCHED 1906 | RUFFLE_MATCHED 1906 |
| `from_gnash/actionscript.all/TextFormat-v8` | PASS 172 | PASS 172 | PASS 172 |
| `from_gnash/actionscript.all/argstest-v6` | RUFFLE_MATCHED 1673 | RUFFLE_MATCHED 1673 | RUFFLE_MATCHED 1673 |
| `from_gnash/misc-ming.all/DefineTextTest` | RUFFLE_MATCHED 13 | RUFFLE_MATCHED 13 | RUFFLE_MATCHED 13 |
| `visual/cache_as_bitmap/edittext_scroll` | PASS 0, image FAIL 287 | PASS 0, image FAIL 287 | PASS 0 |
| `_rando/rando_item_application` | MISMATCH 0 | MISMATCH 0 | MISMATCH 1 |
| `avm2/stage3d_texture` | PASS 0, image FAIL 4042 | PASS 0, image FAIL 4042 | PASS 0 |
| `avm2/stage3d_raytrace` | PASS 0, image FAIL 660000 | PASS 0, image FAIL 660000 | PASS 0 |
| `avm1/mouse_events_visible_enabled` | PASS 12, image FAIL 3610 | PASS 12, image FAIL 3610 | PASS 12 |
| `avm2/sprite_dropTarget` | RUFFLE_MATCHED 7 | RUFFLE_MATCHED 7 | RUFFLE_MATCHED 7 |
| `avm2/away3d_advanced_shallow_water_demo` | PASS 0, image FAIL 1064414 | PASS 0, image FAIL 1064414 | PASS 0 |
| `avm1/globals_monkeypatch` | MISMATCH 53 | MISMATCH 53 | MISMATCH 53 |

The 23 loader rows, the six `from_gnash` rows and the five new rows give the same at `-O2` (graphics). The table is `-O0`.

## 6. Other checks

- **Gate, graphics `-O0`, 616 rows:** 355 (`mixed_avm`, the rows that load a movie, `from_shumway/avm1movie`, the rows with an
  `input.json`; 61 of them `regression` rows) and 261 of `from_gnash`. No row is worse than the committed results. The rows
  that are better are master's (section 7). The rows whose image fails, and `_rando/rando_item_application`, are in the table: clean master
  gives the same numbers.
  This gate ran **before** the last edit (the `loadClip` order of section 4). That edit acts only when an AVM1 child under a
  `Loader` has called `loadClip`; every row of the table was run again after it.
- **Render canary:** 267 tests, 322 renders, clean master against the patch: 322 identical, no change of status.
- **AddressSanitizer** (graphics, leak check off, final code): the five new rows and a probe with 20 children: no report, and
  the output is the golden's. With the leak check on, an earlier run listed memory still held at exit, the renderer's included.
- **Browser arms:** `gcc -fsyntax-only` with `USE_WEBGPU`, with and without `SWF_AVM2`, for `tag.c`, `action.c`, `timer.c`: no
  error. Not built with Emscripten and not run in a browser.
- **Merge.** Master moved to `5ca592147` during the checks: results and goldens, no runtime source. `misc-ming.all/ButtonEventsTest`,
  `loading/loadMovieTest`, `GradientFillTest`, `avm1/get_variable_in_scope` and `avm1/global_proto_decls_delete` have new
  goldens there. Our output for them is byte-identical with and without the patch.

## 7. Expected-flip ledger (against `origin/master`)

**Trace, new rows, all PASS in graphics and no-graphics:** `regression/avm2_avm1_child_unload`,
`regression/avm2_avm1_child_goto`, `regression/avm1_loaded_movie_buttons`, `regression/avm1_inherited_button_handlers`,
`regression/avm1_hitarea_claim`.

**Trace, existing rows:** no flip. `avm2/avm1_root` stays MISMATCH at 18 lines with other text. `mixed_avm/avm1_loads_avm2` as it was.

**Pixels:** no flip.

The committed results are older than master. A run will also show `from_gnash` `TextFormat-v7`, `TextFormat-v8` (pass),
`argstest-v6`, `-v7`, `-v8` (ruffle_matched), `misc-ming.all/DefineTextTest` (+1 line), `from_shumway/avm1movie` and
`mixed_avm/avm2_loads_avm1_events` (pass). **Those are master's, not this patch's**: clean master gives the same here.

## 8. New unclaimed leads

1. **`gotoAndStop(1)` from `_root.onEnterFrame` of an ordinary AVM1 movie.** Flash shows `tick 7 in 1` after it in the child of `child_goto.lnx.txt`; the same
   SWF run by us as the main movie goes on playing (`tick 7 in 2`, `tick 8 in 3`). Clean master does it too. Flash has not
   been asked about the main movie itself: `make_child_probes.py` writes `child_goto/child.swf`, play it alone. S to M.
2. **Buttons in a movie loaded into a clip, in an AVM1 child under an AVM2 `Loader`.** `ng_update_button_states_in_level`
   does not visit the shells of loaded movies. Read in the code. S.
3. **Focus and Tab** read a clip's own handlers only (`mcHasButtonHandler`, `mc_is_tabbable`), where the mouse now also
   takes inherited ones. Read in the code; needs a capture first. S.
4. **`Loader.loadBytes` of an AVM1 SWF** never runs the movie. Read in the code. S to M.
5. **`_root._url` of twenty children** (`child_many.lnx.txt`): Flash gives a string to the first script only and `undefined`
   to the other nineteen; ours gives twenty strings. Not understood, so not imitated.
6. **Memory of unloaded children.** The clip of an unloaded child stays allocated, because its timers go on using it. A
   movie that loads and unloads for hours grows.

## LOCAL ORACLE REQUESTS

None needed to land this. For lead 1: `w3-avm1-children-oracle/child_goto/child.swf` (written by `make_child_probes.py`; also
`regression/avm2_avm1_child_goto/child.swf`) played as the main movie, trace, 3 seconds.

## 9. Not finished

- `mixed_avm/avm1_loads_avm2` and the rest of `avm2/avm1_root`: the mechanisms are in `w1-avm2-loaders-report.md` sections 4 and 5.
- A Flash clock for the timer lines of `avm2_avm1_child_unload`: the runner's clock counts frames, not milliseconds.
- `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`: the entry on `hitArea` (section 1), after someone runs Ruffle on
  `regression/avm1_hitarea_claim`.
