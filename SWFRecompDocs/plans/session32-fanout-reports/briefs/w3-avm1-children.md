**AVM1 movies under an AVM2 `Loader`: order, frames, timers and mouse (IMPLEMENTATION).**

Read `w2-avm2-loaders-report.md` (sections 4 to 9) and `w2-input-picks-report.md` ("New unclaimed leads") first. The first patch is on master as `e3150f545`; `2ef4a2be8` replaced its LocalConnection rule after a Flash check.

The probe `w2-avm2-loaders-probes/unload/` (source `UnloadProbe.as`, children from `make_children.py`) has a Flash trace now: `wave-1-captures/after-interim-3/unload.lnx.txt` (cut after `33 end`). Build the children with the script. `test.swf` needs
`mxmlc`, which the cloud lacks: decode it from the source's behaviour with another assembler of the repo (`regression/_lib`), or work from the trace and say so. Flash shows, and ours does not:

1. Two loads that finish in one tick complete in the reverse of the order in which we complete them (`b` before `a`), and the first scripts and the frames of the children run newest first (`c1`, `b1`, `a1`). Hold `regression/avm2_load_order` and the seven `mixed_avm` and `from_shumway/avm1movie` rows fixed while you find the rule.
2. The order within a tick: `enterFrame` of the parent, then each child's `onEnterFrame` and frame script, then the timers. Our timers run elsewhere.
3. `_root.onEnterFrame` of a child fires in Flash (`a tick`), never in ours.
4. After `unload()` the child finishes the script that is due, then its frames stop; its `setInterval` goes on. After `unloadAndStop()` one interval stops. After `removeChild(loader)` everything goes on.
5. `gotoAndPlay` / `gotoAndStop` on the child's own root (read in the code by the wave-2 worker, not graded).
6. At most 8 AVM1 children for each run (`g_avm1_child_levels`), and no level is used again after an unload. Lift the limit or reuse levels. Check with AddressSanitizer.
7. `avm2/avm1_root` (mismatch, 18 of 58 lines) and `mixed_avm/avm1_loads_avm2` (mismatch): price them, and fix what your rules reach.
8. A button in a movie loaded into a `createEmptyMovieClip` clip never gets the mouse; in a clip of the timeline it does. Handlers a clip inherits from a registered class do not make it a mouse target (`actionMCHasButtonHandlers` reads own properties). The hover claim in `tag.c` ignores `hitArea`. Build a probe with `input.json` for each and ask for the capture; fix the first one now.

Fixtures: the unload trace as a `regression/` row once it matches. Gate: `mixed_avm`, all rows that load a movie, `from_shumway/avm1movie`, all rows with an `input.json`. `categories=full`.
