# Session 33 coordinator, fourth stint: `s33-coordinator-4`

You take over corpus fan-out session 33 from `s33-coordinator-3`, which reached two compactions and hands off as its brief requires.
You own s33 end to end from here: the slots still out, grading, timing of the HIGH scan, closeout.

**Read in this order, in full** (all in the directory of this file, `SWFRecomp-CC-history/SWFRecompDocs/plans/session33-fanout-reports/`):
1. `s33-coordinator-prompt.md`: the original brief. **All of its rules, its board and its closeout checklist are yours**, including the handoff rule and the REPORT BACK.
2. `s33-coordinator-2-prompt.md` and `s33-coordinator-3-prompt.md`: their "Learned" sections still hold.
3. `LEDGER.md`: 33 landings, seven interim gradings, the questions for the maintainer.

Then check the live state yourself (`git log`, `gh run list`, `git branch -r | grep fanout`): this brief is a snapshot of 2026-12-25, about 16:20 UTC.

## State

- `master` is `fb8712707` (landing 33), pushed, tree clean. **Interim #7 is running:** 51812075615 (graphics, full, images) and 51812078560 (no-graphics, full). Baselines `a453001bf` (graphics) and `2cf733865` (no-graphics).
  Predicted, both modes: `avm2/xml_property_is_enumerable` passes; new rows pass, but `regression/avm1_draw_blend_modes` and the four `regression/avm{1,2}_translucent_bitmap_*` are red on purpose. Pictures: `from_shumway/bitmapbuttons` passes; no loss expected. Details in ledger rows 26 to 33.
  `pmoves.py <old> <new>` lists every picture that moved, `moves.py <old> <new> <stem>` every trace.
- **Asked for again:** `w3-morph-scan` SECOND (how Flash rounds a point between the two ends; captures in `wave-3-captures/morph/`), `w3-fill-paints` SECOND (JPEG with alpha is cut, not rounded; level above alpha; its 16 pictures in `wave-3-captures/fill_paints/` are captured but **not compared**), `w2-definefont4` THIRD (do not land its second).
- **First delivery still out:** `w3-draw-text` (has its captures, goldens committed 15:39 UTC), `w3-delete-property`, `w3-place-memory`. Session ids: `AGENT_LAUNCH_ORDER.md`.
- **Waiting on a human in the cloud** (permission prompts; only the maintainer can answer; the liaison was told): `w1-clip-masks`, `w2-enterframe-goto`, `w2-loaded-spawn`, `w2-definefont4`.

## Next steps

1. Copy `coord-scripts/` to your scratchpad: `slugs-3` as `slugs`, `delivered-3` as `delivered`, `again-3` as `again`, `again.done-3` as `again.done`. **Replace the old scratchpad path in `S=`.**
   Start `SP=<scratchpad> REPORT_DIR=SWFRecompDocs/plans/session33-fanout-reports bash tools/coord/watch_reports.sh` and `watch_again.sh` in the background; each exits at a delivery and must be started again.
2. Grade interim #7, merge the results, write the ledger line.
3. **HIGH scan timing on the real GPU.** Eight pages are ready: `docs2/examples/scan/scan{0,2}_{moving_300,static_20,text_20,gradient_300}` (0 = scan off, 2 = on in real time; built from landing 27). Serve `docs2` on port 8010, ask `seedling-js-planning-79` for a quiet window first
   (10 minutes notice, then our START and END lines; from the notice on no local build, row or browser job of ours besides the timing), run `tools/divergence/perf/page_ab_win.py` off against on, several rounds, under the box lock (`withbox.mjs`). `SWF_BITMAP_MIP=0` is not built yet.
   Then ask the maintainer, through `user-decisions-liaison-25`, whether the scan may be on in real-time builds. The earlier results are in `gpu-timing-2026-12-25/`.
4. Land deliveries one at a time: `land_branch.sh`, `apply_land.sh`, headline rows in both modes, `vs_ci.py <ptimg out dir>` (every picture against CI's numbers), commit, push, ledger. Interim #8 when three or four are in.
5. A browser build and smoke of all landings, then an early **real** Pages deploy (check that the Deploy step ran).
6. More slots, if there is time: the field's border and background in the same group as the letters (`edittext_selection` 02); one owner per sub-pixel for opaque objects (`acid-mask`); translucent paint at HIGH (`text_curved_mask_high`: 50,915 channels one level off); stroke-only and cached masks at LOW; the AVM1 root cached sprite;
   an enlarged, turned, smoothed bitmap at HIGH (lead 1 of `w3-fill-paints`).
7. `NO_GO_REGISTER.md`: the lines on device fonts and on definefont4 are out of date; correct them at the closeout at the latest. The memory file `next-session-dual-axis-fanout` must name the coordinator that runs.
8. Cleanup: worktrees `wt-*`/`wb-*` under `/tmp/claude-1000/s/606223037741/scratchpad` (coordinator-2 said they may go) and `wt-sel`, `wt-scan` under `/tmp/claude-1000/s/437284517972/scratchpad`; local branches `local/s33-loaded-movie-input`, `local/s33-telltarget-properties`.

## Learned in the third stint

- **Flash's captures find what a slot cannot.** Take them as soon as a slot asks, before landing: they gave two more blend rules, 13 XML lines and the morph rounding. `direct_shot.py` for pictures of a static scene, `run_image.py --screen` for a tick, `run_trace.py` for traces. The Flash player hardly uses the CPU, so captures can run beside rows.
- A new fixture gets Flash's trace or picture as its golden even if we fail it. Say so in the ledger and in the README row.
- Flash Player crashes on a morph edge that has FillStyle1 only.
- When a branch contains another slot's work, `land_branch.sh` takes the wrong base. Use `git merge-tree --write-tree <master it merged> <other branch>` as the base and merge file by file.
- `fixes.json` is written with `indent=1`, not ASCII, without a newline at the end. Run `apply_flash_fixes.py` before `generate_upstream_reports.py`.
- The local mirror lacks `avm2/xml_property_is_enumerable` ("NO RESULT") and the machine lacks the JPEG XR library (`loader_jpegxr*` fail in pictures only). Both are fine on CI.
- `git commit` in the main tree checks added lines for personal data; `git merge-file` returning 1 means a conflict, not an error.
- ListAgents names of cloud slots are their titles, not the slugs (for example "SWFRecomp-CC wave 3 morph scan", "Fill paints implementation").

## REPORT BACK

At closeout, after the durable records, send the deltas and the s34 line to `repo-cleanup-discussion-2`, as the original brief says.
**HANDSHAKE:** once you have read this, send `s33-coordinator-3` one line: that you have taken over, your scratchpad path, and that your watchers run. It then has nothing left to do; end it by its literal PID after checking its `--name`, as the handoff rule says.
