**Bring `w2-browser-text` onto the master that has `w2-group-alpha` (IMPLEMENTATION, browser pixels and speed; no graded row may move).** `fanout/w2-browser-text` (report `w2-browser-text-report.md`, read its section 2 first) is finished and proven on `9255b79e`. Master has since got `w2-group-alpha` (`7cdcd1d28`), which edits the same scene functions of `render_webgpu.c`. `git merge origin/fanout/w2-browser-text` gives about eight conflicts, all there, and they are not only textual:

- group-alpha's hunks in `scn_lay`, `scn_lay_known`, `scn_flush`, `scn_break`, `scn_after`, `scn_note_draw`, `scn_push`, `scn_pop` belong into the `_now` functions and into `scn_compute`.
- Whatever they read must go into `ScnIn`, or a still scene misses its change: `scn_layer_mode`, `scn_cab_next` and `scn_cab_n`, `cut`, `count` and the paint numbers (`scn_paint_id`, `scn_marking`), `scn_last_pad`, `scn_last_cab`, `scn_filtered` with `g_ext_reach` (which is also written by the scene), `renderer_group_ground`. `scn_mark_layer` of one side and `mark = scn_layer_mode == 11` of the other are the same thing.
- What a target now holds more (`scn_count`, ...) must be saved and restored in `scn_copy_box`, `scn_save`, `scn_restore`.

**Proof wanted, on the merged tree:**
1. Graded builds: the whole render canary (it has group-alpha's 18 rows now) byte-equal to clean master.
2. Browser defines run natively, both switches on: every canary picture equal to the graded scan. Where group-alpha's cap of 16 exact layers a frame (`EXACT_LAYERS_MAX`) makes a difference, name the rows; the same rows on clean master with the browser defines.
3. `SWF_SCENE_KEEP=0` against on: your 17 movies, plus movies of several frames in which only ONE of these changes from frame to frame: the alpha of an ALPHA or ERASE child, its tint, its mode, `cacheAsBitmap` of its parent, a filter's strength. A still scene that misses a change is the danger here.
4. Both off: the list of pictures that change against clean master, as in the report.
5. The costs of `exact_static_blend_50`, `exact_blend_50`, `scan_moving_300`, `scan_static_20`, in instructions.
6. A browser link of `three_boxes`.

**If there is room:** the report's own next step, a mover at the bottom of the list (`exact_one_moves_below`, 106 M instructions a frame): compute again only the pixels that the mover touched, before and after. On a real GPU a playing game (N) falls from 92 to 57 frames a second with both switches on (`gpu-timing-2026-12-25/README.md`), which is what still speaks against the default.
`w2-browser-input` (mouse callbacks of `render_webgpu.c`) lands while you work; it does not touch the scene. Deliver the patch against `origin/master` as usual. Files: the scene part of `render_webgpu.c`, `tag.c` (`cm_choose`), `swf.h`. Siblings: `w3-script-clips` (`render_display_list` in `tag.c`).
