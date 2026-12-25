**The frame loop costs the square of the number of clips: make it linear (IMPLEMENTATION, speed, no change of behaviour).**

Start: `session32-fanout-reports/w3-speed-report.md` (sections 1 and "New unclaimed leads" 1 and 2). That slot made a mouse move linear with an index that lives only between `clipIndexBegin` and `clipIndexEnd` (`action.c`). What is left, per frame:
`advance_nested_sprite_frames_impl` and `ng_mc_for_sprite_obj` (`tag.c`) call `actionFindMovieClipByName` for every sprite, placement calls the scanning `findOrCreateMovieClip`, and `s_hit_area_tbl` is searched once per clip. The attached-clip pump (`ng_advance_attached_clip_playheads`) makes two scans of `child_mc_cache` and one `run_tree` call per stopped root.

1. **Measure the growth law first.** Generated movies with 100, 400, 1,600 and 3,200 clips: (a) timeline sprites nested 2 deep, (b) clips from `attachMovie`, (c) the same with `onEnterFrame` on each, (d) an AVM2 display list of the same sizes with an ENTER_FRAME listener on each. Instructions per frame (callgrind, `-O2`, both modes), and which functions grow faster than linearly.
2. **Remove every super-linear term** that the measurements show, largest first. Two known ways: the index with more `Suspend` points (scripts run in this loop), or a registry kept by the few functions that create, move and free clips. Read why the s32 slot refused a pointer in every display entry before you choose one.
   Memory rules: a display list moves when it grows (`ng_spriteDLRealloc`, `ng_freeSpriteDL`); a script can remove any clip, the running one included.
3. **Prove equality:** a verify define that runs old and new side by side and aborts when they differ (as `SWF_CLIP_INDEX_VERIFY` does), AddressSanitizer on the rows with `swapDepths`, unload, `loadMovie`, `duplicateMovieClip`, `removeMovieClip` and goto.
4. The browser build takes other `#ifdef` arms of the same loop (read them with `cpp`): say for each changed function whether the browser reaches it, and make the browser arms linear too where they share the scan.

Gate: 200 rows over all suites with clips, both modes, every trace and picture equal by md5 to clean master, plus the rows of point 3. Expected flips: none.
Table: instructions per frame before and after, at each size, for each movie. Target: 1,600 clips cost at most 5 times what 400 cost.
Sibling: `w1-trace-small` may touch the root goto drain in `tag.c` / `swf.c`; `w1-gpu-uploads` edits upload code in `render_webgpu.c` only.
