**The rest of the frame loop's quadratic work (IMPLEMENTATION, speed).**

`w1-frame-loop` made a frame linear in its timeline clips. Read its report: section 2 (the clip registry), section 4 (what is left) and the leads. Its benchmark generator is `w1-frame-loop-gen.py`. Left:
1. **`ciScanNamedEntry`** (75 of 172 million instructions a frame at 1,600 clips re-placed every frame): `findOrCreateMovieClip` searches the display list by instance name, once per call. The report's plan: `DisplayObject.instance_name` read-only, one setter, chains per list. Whole entries are copied and cleared by `memcpy` and `memset`, which the compiler does not catch: find another way to make a stale chain impossible, or detectable at once (a generation number per list, a self-check build).
2. **`ng_freeSpriteDL`** (20 million): `scrub_mc_display_obj_in_range`.
3. **Creating many clips in one frame** is quadratic: `memcpy` in `actionDrainAllInPriorityOrder` and `aq_drain_one_onload_or_script` closes the gap in the queue after each entry. 493 million instructions for 1,600 attached clips.
4. `actionRewindCleanup` calls `ng_clone_get_swf_depth`, a linear search, once per root clip.
Target: every movie of the generator, and one that creates clips in one frame, below 5 times the cost from 400 to 1,600 clips. Measure instructions as that report did, for no-graphics, graphics and the browser's arms.
No row may move: trace and picture md5 over the same kind of gate, both modes, `__fpN` rows included; AddressSanitizer and a self-check build over the clip-moving rows.
Sibling: `w2-loaded-spawn` and `w2-enterframe-goto` change behaviour in the same files: small named functions, no moves of code you do not change.
