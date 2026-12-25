**Copies and attached clips made inside a loaded AVM1 movie (IMPLEMENTATION).**

Games that load another movie: Snake after SLUG draws copies of its menu, Doodle Jump after PLAY has no platforms. The native build fails the same probe, so this is no browser matter.
Probe with a Flash Player 32 golden: session 33 `browser-loaded-clicks/open-probes/avm1_loaded_movie_spawn/` (generator `browser-loaded-clicks/make_spawn_probe.py`); report `browser-loaded-clicks-report.md` section 5.
Known: `duplicateMovieClip` as a function gives nothing inside the holder `h`; clones lose their first script and `enterFrame`; `actionCloneSprite` looks for the source in the caller's `display_obj`, which a loaded holder does not have; `ng_cloneSprite` has no display-list slot for clones in the browser on purpose.
1. Make the probe equal Flash, for `duplicateMovieClip` (function, method and opcode), `attachMovie`, `createEmptyMovieClip` with a drawing, and `removeMovieClip`, one level deep in the holder and two.
2. Both modes, and the picture: do the copies draw, at the right depth and place?
3. Read the browser arms with `cpp` (`-D__EMSCRIPTEN__ -DUSE_WEBGPU`, without `OFFSCREEN_RENDER`) and carry the fix over; say which arms you could not run. The coordinator runs the browser.
4. The probe becomes `regression/avm1_loaded_movie_spawn`; add what it does not cover and ask for the Flash run.
0-loss gate: every row with `loadMovie`, `MovieClipLoader`, `duplicateMovieClip` or `attachMovie`, including the `__fpN` rows.
Sibling: `w2-enterframe-goto` (order of handlers, `action_queue.c`, `swf.c`, `swf_core.c`), `w2-clip-tables` (display-list name lookup in `action.c` and `tag.c`).
