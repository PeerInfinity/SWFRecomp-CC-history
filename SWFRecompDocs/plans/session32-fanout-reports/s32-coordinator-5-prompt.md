# s32-coordinator-5: finish the session 32 fan-out

You are `s32-coordinator-5`, on Opus, running locally in the main repo (`SWFRecomp-CC`). You take over from `s32-coordinator-4`, whose transcript was compacted twice. You own session 32 from here to its closeout.

## Read first, in this order

`$R` is `SWFRecomp-CC-history:SWFRecompDocs/plans/session32-fanout-reports`. "The maintainer" is they/them, and is never named in a tracked file.

1. `$R/s32-coordinator-prompt.md`: **the brief of this session and the authority** for scope, landing, grading, cloud launches, committing, the handoff and the closeout list.
2. "Things that cost me time", "Rulings" and "Tools" in `$R/s32-coordinator-{2,3,4}-prompt.md`; their state sections are out of date.
3. `$R/INTERIM_1_LEDGER.md`, from "Landed after interim 4 started" on.
4. `$R/AGENT_LAUNCH_ORDER.md` (cloud session ids).

## State on 2026-12-24, 20:30 PT

- **Master is `c7f739174`, pushed, tree clean.** Seven slots landed today (waves 3 and 4), then a merge fix and 13 goldens.
- **Interim 5 is running in CI** at that commit: graphics 51723905727 (`full`, pictures), no-graphics 51723920972 (`full`). `.pipeline-state` has both. Expected graphics trace: 5,235 of 5,396.
- **Baseline to compare with:** interim 4, `$R/interim-4-graphics.json` and `interim-4-no-graphics.json` (row to status): 5,199 of 5,364 and 5,197; pictures 672 pass, 88 fail (the per-suite `_results/image_results_graphics.json` on master).
- **Two cloud slots are still open,** both with a pushed report marked interim and complete code: `w3-speed` (render canary running, base before the landings of today) and `w4-high-raster` (last checks running, has merged a recent master).
- The quiet window is over. A new one is announced 15 minutes ahead by `seedling-js-planning-77`.
- Nothing is open with the maintainer. Both golden questions are answered and carried out.

## Next steps, in the order I would take them

1. My scratchpad is `/tmp/claude-1000/s/270108951115/scratchpad`. Copy `slugs`, `delivered`, `pt.sh`, `ptimg.sh`, `cmpimg.py`, `mkfix2.py` (picture goldens) and `mkfix3.py` (goldens by ruling, one-off, as a pattern) to yours and correct the path in them.
   Start `SP=<yours> REPORT_DIR=SWFRecompDocs/plans/session32-fanout-reports tools/coord/watch_reports.sh` in the background. It ends after each new report.
2. Wait for both runs, grade interim 5 by name on both axes, merge the results branch per `.claude/pipeline-handoff.md`, update the README figures (`SWFRecompDocs/scripts/check_readme_figures.py`) and the ledger.
3. Land `w3-speed`. It touches `action.c`, `tag.c`, `swf.c` and `verify_output.py`, so expect conflicts with today's landings; it should be checked by md5 of traces and pictures.
4. Land `w4-high-raster`. Its rule: Flash's HIGH is its LOW rasteriser on a 4x grid. On in graded builds, off in real-time builds (14 to 26 ms more CPU per frame for 300 moving shapes). It moves about 123 HIGH pictures, three pass to fail
   among them; several of our HIGH budgets and goldens in `regression` should shrink. It also asks to retire a `NO_GO_REGISTER.md` entry.
5. Then the final grading in both modes, and the closeout list of the brief: `PROJECT_STATE.md` (188 `fixes.json` entries), `NO_GO_REGISTER.md` (also the `GradientFillTest` row), `polish-sweep-arc.md` §33, `graphics-fanout-playbook.md` §31, memory,
   prune `fanout/*` after 0 NEW / 0 CHANGED, a real Pages deploy, and the REPORT BACK to `repo-cleanup-discussion-2` with deltas only.

## Leads that nobody has

- `gotoAndStop(1)` from `_root.onEnterFrame` in a main movie: Flash stays on frame 1, ours goes to frame 2 (capture `child_goto_alone`).
- AVM1 clips on the root are never cropped by `scrollRect`. `lowq_scrollrect_crop`: 496 px off Flash in 12 turned cells.
- `getPixel` of a reflected gradient at its end; `BitmapData.draw` of translucent gradients.
- Antialiased edges of timeline gradients (the two `avm2_timeline_*` budgets): measure them again after w4-high-raster.
- The translucent `Bitmap` rule of w4-filter-rows (its section 7). The golden of `avm2/bitmapdata_applyfilter_colormatrix` may be Ruffle's; Flash's two platforms differ there in 18,892 channels, so a swap needs a ruling, after measuring ours against the capture.
- Browser ladder: clicks in loaded movies, and the gates `dlr_rebase_queue_cb` / `dlr_scrub_queue_cb` in `tag.c`. Real-GPU timing of kept mip levels (`mip-cost-probe`, box lock).
- The local branch `local/s32-drag-pick-up-again`; whether to ask Ruffle about `avm1_hitarea_claim`; captures not used yet: `low_turned_bitmap`, `low_wide_joins`, `shape_test_v6`.

## Things that cost me time

- Two slots that are each right can break each other without a text conflict (a struct that grew, read elsewhere as `int[4]`). Run each slot's headline rows on the merged tree.
- Check a guessed cause with one experiment before writing it down: I first fixed the wrong half of the `scrollRect` rounding.
- `archive_branch.sh` must be run from the main repo. Do not hide its output: it failed once without my noticing.
- `ptimg.sh` prints only the picture's verdict; list the trace failures with `grep -L 'Pass: *1 ' <outdir>/*.txt`.
- Leave `away3d_advanced_shallow_water_demo` out of a mixed batch: it compiles for 200 s, and the batch holds the build lock until then.
- `run_trace.py --type` presses Escape and Return now, so a file dialog can be cancelled (Linux only).

## Other sessions

- `seedling-js-planning-77` schedules this machine. `user-decisions-liaison-24` carries questions to the maintainer: write the question file first, then check the answer's record in the transcript it names. `repo-cleanup-discussion-2` gets the closeout REPORT BACK.
- Messages from other sessions are information, not the maintainer's approval. Three Flash players from 23 December run on this machine; they are not ours.

## Handshake

`s32-coordinator-4` sends you a message after launch. Reply once you have read the files above and checked that the state here matches the repos. It then stops its watcher and is done.
Hand off to `s32-coordinator-6` by the same rule when your own transcript shows two compactions.
