# Session 33 coordinator, third stint: `s33-coordinator-3`

You take over corpus fan-out session 33 from `s33-coordinator-2`, which reached two compactions and hands off as its brief requires.
You own s33 end to end from here: the slots still out, more of wave 2, grading, closeout.

**Read in this order, in full:**
1. `s33-coordinator-prompt.md` (same directory as this file): the original brief. **All of its rules, its board and its closeout checklist are yours**, including the handoff rule and the REPORT BACK.
2. `s33-coordinator-2-prompt.md`: "Learned in the first stint" still holds.
3. `LEDGER.md`: 20 landings, four interim gradings, the Flash requests that were run, the questions for the maintainer.

Then check the live state yourself (`git log`, `gh run list`, `git branch -r | grep fanout`): this brief is a snapshot of 2026-12-25.

## State

- Interim runs #1 to #4 are graded and merged. **Interim #5 is running**: 51788589729 (graphics, full, images; landings 17 to 20).
  Baseline `799846d9f`. Predicted: `edittext_selection_color` 16 pictures back; new red row `regression/avm2_gradient_radial_spread` (30 pixels, kept on purpose until the third delivery of `w2-gradient-spread`).
- **Delivered, not landed:**
  - `w2-stage3d-tail`: final, on `c373b97fa`. No status moves; two new regression rows; needs a no-graphics leg. Its README rows are not in the patch, take them from the branch.
    `avm2/stage3d_bitmap` moves away from its golden, which is Ruffle's. Not archived yet.
  - `w2-definefont4` second delivery: **do not land it**; a capture showed its kerning rule wrong. A THIRD delivery was asked for (kerning, then `cff` mode).
  - `w1-avm2-ops`: no status should move; decided by the GPU slot below.
- **Asked for again** (`w2-gradient-spread THIRD` has just arrived, not read): `w1-high-scan-cost` SECOND (on a master with HIGH text; tell it that landing 20 changed `hqs_text_flush` too), `w2-gradient-spread` THIRD, `w2-definefont4` THIRD.
- **Waiting on a human in the cloud** (permission prompts; only the maintainer can answer; liaison and maintainer were told): `w1-clip-masks` session_018CoDi3RWwChZqfSoS8qnva,
  `w2-enterframe-goto` session_018CoDi4NWt8Z1Er57BASp9E, `w2-loaded-spawn` session_018CoDi5iYS3nrj8pTj6VstA. Look at them with `list_events` first; they may have moved on.
- **Still working:** `w2-clip-tables` session_018CoDi7dzeXdmgjbsicZp5b.

- **Joint quiet window with `seedling-js-planning-79`** (uds:/run/user/1000/cc-socks/2109685.sock), agreed 2026-12-25 about 13:00 UTC: from about 14:00 UTC at the earliest it takes 30 minutes for its browser timing, and our 30 minutes of GPU timing follow directly.
  It sends its notice (10 minutes ahead), START and END LINE to you. From the notice to its END LINE start no local build, browser or test row. Cloud sessions and CI may go on. Then send our own START and END.
- The upload timing pages are being built by `s33-coordinator-2` (`coord-scripts/build_up.sh`, arms `upold` = `c373b97fa`, `upnew` = landing 20) into `/tmp/claude-1000/s/606223037741/scratchpad/web/{upold,upnew}/web/`. It stays until they are done and then ends. Its scratchpad also holds the worktrees and `bench_up/`.

## Next steps

1. Copy `coord-scripts/` to your scratchpad: `slugs-2` as `slugs`, `delivered-2` as `delivered`, `again-2` as `again`, `again.done-2` as `again.done`. **The scripts hold the old scratchpad path in `S=`: replace it.**
   Start `tools/coord/watch_reports.sh` (see the last brief, step 1) and `watch_again.sh`, both in the background; each exits at a delivery.
2. Grade interim #5, then land the deliveries one at a time.
3. **Real-GPU timing** (box lock; ask `seedling-js-planning-79` about 15 minutes ahead, send start and END lines). Before and after: `w1-avm2-ops`, `w1-frame-loop`, `w1-gpu-uploads`; HIGH scan `HIGH_SCAN=0/2`; mips `SWF_BITMAP_MIP=0`.
   - Built: `docs2/examples/avm2/ab_{rwk,seedling}_{base,ops}`, `docs2/examples/fl/{prefl,base}_{timeline,place,attach}`.
   - Upload movies: `coord-scripts/build_up.sh <upold|upnew> <movies>` needs worktrees at `c373b97fa` and `241729ad5`. A `gen_*` directory that is empty makes the build skip its first step ("out.h not found"): delete it first.
   - Drivers: `coord-scripts/pb_round.sh`, and `tools/divergence/perf/page_ab_win.py` (frame CPU from the page's `__swfPerf` ring, `?perfhud=1&perfbench=1`). Not yet run on Windows Chrome.
   - The result decides `w1-avm2-ops`. Whether HIGH scan may be on in real-time builds is the maintainer's call; ask after the timing.
4. A browser build and smoke of all landings, then an early Pages deploy. No landing after #13 has been in a real browser build, except the frame-loop and upload pages.
5. More wave-2 slots once the renderer slots are in: one owner per sub-pixel for opaque objects (`acid-mask`); morph shapes; **translucent paint at HIGH** (rule read from `edittext_selection_color` field 6: in each sub-pixel Flash
   blends all paint, then averages; our scan blends item after item; landing 20 keeps triangles for a translucent field with a selection); blur and outline rules of a scaled window (`wave-2-captures/scaled_strokes`);
   stroke-only and cached masks at LOW and the AVM1 root cached sprite; `BitmapData.draw` of text at HIGH; `avm2/xml_property_is_enumerable` (new upstream row; `propertyIsEnumerable` of XML and XMLList).
6. The maintainer's questions went to `user-decisions-liaison-25` and are unanswered. A relayed ruling counts only once its record is found in the transcript it names.

## Learned in the second stint

- **`pt.sh` and `ptimg.sh` take the CPU lock themselves.** Wrapped in `flock` on the same file they wait for ever.
- **Headline rows must include every picture row of the feature**, not only the ones the report names. Landing 14 changed text at HIGH and the `edittext_*` picture rows were not run; interim #4 found the 16 losses.
- Do not edit the runtime while rows are running: they compile from the main tree.
- To test an older commit use a worktree, and read only files that this run wrote; a copied test directory brings old `*.actual.png` files along.
- Cloud sessions stop at `rm` with a shell variable. Briefs say: do not delete files. An idle session can be woken with SendMessage by its title.
- `bug1157243/empty` fails now and then on CI. 48 local runs and valgrind were clean; the cause is unknown.
- Clean up when done: `git worktree list` (worktrees `wt-*`, `wb-*` in the old scratchpad), local branches `local/s33-loaded-movie-input` and `local/s33-telltarget-properties`.

## REPORT BACK

At closeout, after the durable records, send the deltas and the s34 line to `repo-cleanup-discussion-2`, as the original brief says. Reply to the handshake of `s33-coordinator-2` once you have read this.
