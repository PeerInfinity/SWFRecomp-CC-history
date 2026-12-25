**Faster mouse moves, and faster test builds (IMPLEMENTATION, no change of behaviour).**

1. **A mouse move costs the square of the number of clips** (`w2-input-picks-report.md`, section on cost and lead 5): `resolveMCDisplayEntry` and `findOrCreateMovieClip` walk the display list for every entry. Give each display-list entry its clip, kept right through placement, removal, `swapDepths`, reload and unload. Read the memory notes in
   `SWFRecompDocs/plans/PROJECT_STATE.md` on display-list storage that moves when it grows. Show instructions per mouse move at 100, 400 and 1,600 clips, before and after, and run the changed paths under AddressSanitizer.
2. **`verify_output.py` compiles `action.c` and `avm2_display.c` again for every row**, because per-test defines go to every file (`SWF_FILE_SIZE`, `SWF_ONDISK_SIZE`, `SWF_URL`, `MAX_FRAMES`, and the constants of `constants.h` that a file includes but does not use). `66ee80c7` and `9dd1e8446` moved the reads of some into `swf.c` and `swf_core.c`.
   Pass each define only to the files that name it, and take `constants.h` out of the big files where only a few values are needed. Aim: a second row of the same version and mode takes seconds, with ccache's direct mode hitting. Give `ccache -s` numbers and the wall time of 20 mixed rows before and after, both modes.
   The outputs must be the same by md5, and a changed define must never be missed: show that by changing each one in turn and checking that the result changes.
3. **CI time:** with item 2 done, does the cache key of `ruffle-tests.yml` still fit? Say what to change; do not edit the workflow.

Gate: 150 rows over all suites and both modes, traces and pictures equal by md5 to clean master.
