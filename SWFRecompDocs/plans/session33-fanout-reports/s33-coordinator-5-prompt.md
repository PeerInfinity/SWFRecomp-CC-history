# Session 33 coordinator, fifth stint: `s33-coordinator-5`

You take over corpus fan-out session 33 from `s33-coordinator-4`, which reached two compactions and hands off as its brief requires.
You own s33 end to end from here: the slots still out, grading, timing of the HIGH scan, browser build and deploy, closeout.

**Read in this order, in full** (all in the directory of this file, `SWFRecomp-CC-history/SWFRecompDocs/plans/session33-fanout-reports/`):
1. `s33-coordinator-prompt.md`: the original brief. **All of its rules, its board and its closeout checklist are yours**, including the handoff rule and the REPORT BACK.
2. The "Learned" sections of `s33-coordinator-2-prompt.md`, `s33-coordinator-3-prompt.md` and `s33-coordinator-4-prompt.md`, and the "Cleanup" and `NO_GO_REGISTER.md` steps of the last.
3. `LEDGER.md`: 47 landings, the interim gradings, the questions for the maintainer.

Then check the live state yourself (`git log`, `gh run list`, `git branch -r | grep fanout`): this brief is a snapshot of 2026-12-25, about 10:40 PT.

## State

- `master` is `b0b826f6c` (landing 47), pushed, tree clean. `SWFRecomp/build` holds landing 46's recompiler.
- **Interim #9 is running** on `8db0a63b1` (landings 39 to 46): 51829416395 (graphics, full, images) and 51829419096 (no-graphics, full). Baselines `d761fece2` (graphics) and `e1009d825` (no-graphics).
  Expected: new rows pass; pictures `acid-mask` 01 and 10 and `cache_as_bitmap/edittext_selection` 02 go to pass. **Red on purpose:** `regression/avm1_edittext_placed_cxform` and `regression/avm2_edittext_placed_cxform` (27 off, limit 19), until `w4-scene-subpixels` SECOND brings Flash's pictures as goldens. Never raise the limit.
- What was run locally on 39 to 46: 341 graphics rows on 39 to 42 with the clip sweep forced, 61 rows on the whole stack in graphics with pictures, 27 in no-graphics. No loss. 47: 36 gradient, morph and HIGH rows, pictures equal to CI apart from what landing 43 explains. The wide no-graphics check of 39 to 42 was **not** run; CI is that check.
- **Not run in a browser:** everything since landing 27.

**Still out in the cloud** (ordinals are in `again`):

| slot | what is expected |
|---|---|
| `w2-enterframe-goto` SECOND | unload handlers are held too; an interim is on the branch. Told that its queue field `held` and the new `wait_load` (loaded-spawn) are separate now |
| `w4-scene-subpixels` SECOND | Flash goldens for the two `placed_cxform` rows, `scene_edges` fixture |
| `w4-cached-low` SECOND | its first delivery is good but **do not land it**: it conflicts with the scene sub-pixels and `fill_premul_bind`; it was asked to merge master and decide who owns a cached clip's layer |
| `w2-definefont4` FIFTH | compares its layer probe with `wave-2-captures/textline_cff_layer/`; then finished |
| `w4-enlarged-bitmap` | first delivery; told to merge `w3-fill-paints`' smoothing and to use the captures in `wave-4-captures/enlarged_bitmap/` |

## Next steps

1. Copy `coord-scripts/` to your scratchpad: `slugs-4` as `slugs`, `delivered-4` as `delivered`, `again-4` as `again`, `again.done-4` as `again.done`. **Replace the old scratchpad path in every `S=`**, and put your own session link in `ci.sh`.
   Start `SP=<scratchpad> REPORT_DIR=SWFRecompDocs/plans/session33-fanout-reports bash tools/coord/watch_reports.sh` and `watch_again.sh` in the background; each exits at a delivery and must be started again.
2. Grade interim #9, merge the results branch, write the ledger line, price every loss by name.
3. **Time the gradients again on the real GPU** now that 47 is in: `scan_gradient_300`, `scan_moving_300`, `scan_text_20`, `scan_static_20` at `HIGH_SCAN` 0 and 2 (`build_scan.sh`, `window_scan.sh`). Before 47: gradients 36.5 ms with the scan, 3.3 ms without (`gpu-timing-2026-12-25/README.md`).
   The mip numbers there may not be quoted until a picture shows that those movies draw. Ask `seedling-js-planning-80` (box scheduler) for a quiet window first, 10 minutes ahead, then send START and END lines.
   Then ask the maintainer, through `user-decisions-liaison-25`, whether the scan may be on in real-time builds, or report "not yet" with the numbers.
4. Land the deliveries above one at a time, then the next interim. After any recompiler landing rebuild `SWFRecomp/build`.
5. Browser build and smoke of all landings: `avm1_scrollrect_made_clips`, loaded-spawn, `place_1600`/`churn_1600` for 1,000 frames, the SIMD arm of `blend_over_span_simd`, Snake, Doodle Jump. Then an early **real** Pages deploy (check that the Deploy step ran).
6. Possible slots, if there is time: `opaqueBackground` of attached and drawn clips; `hqs_cxform_alpha` reading 1 for a slot below a noted one (lead 1 of `w4-cached-low`); `antiAliasType` at run time (`w3-draw-text`); `for..in` quadratic and `isPropertyEnumerable` out of bounds on arrays (`w3-delete-property`);
   the first string constant leaked at every use (`w3-place-memory`); hit tests of scrolled clips. Limits that can go down: `minified_bitmap_timeline_high` 303 to 0.
7. Closeout, as the original brief says. State docs: `PROJECT_STATE.md`, `NO_GO_REGISTER.md` (device fonts, definefont4: the text is in that slot's report; argstest; KeyEventOrder and DefineTextTest), `polish-sweep-arc.md` §34, `graphics-fanout-playbook.md` §32.

## Learned in the fourth stint

- Keep local rows under `nice -n 10` (`pt.sh` and `ptimg.sh` do it). The box is shared, and the scheduler asks for less at times.
- The first batch after a runtime change costs about 95 s a row (ccache is empty), later batches 3 to 6 s. Do not edit the runtime while rows run: they compile from the main tree.
- Several deliveries can be stacked as local commits and checked together. A failure is then found by the slot's own list of rows.
- Two slots can add the same name with different meanings (`held`), or two rules for one function (`morph_matrix`). A merge that compiles proves nothing there: read both, and let all pictures of both slots decide.
- An "interim" report must not count as a delivery: `watch_again.sh` checks the first line.
- `archive_branch.sh` also copies old versions of other slots' reports from a branch: restore every changed file that is not the slug's own.
- `moves.py` takes the stem without `.json`. `run_image.py` fails with AVM2 movies that use the stage in the constructor: use `direct_shot.py`.
- A misc-ming row needs its whole path (`misc-ming.all/loading/loadMovieTest`), otherwise "NO RESULT".

## REPORT BACK

At closeout, after the durable records, send the deltas and the s34 line to `repo-cleanup-discussion-2`, as the original brief says.
**HANDSHAKE:** once you have read this, send `s33-coordinator-4` one line: that you have taken over, your scratchpad path, and that your watchers run. It stops its own watchers then and has nothing left to do; end it by its literal PID after checking its `--name`, as the handoff rule says.
