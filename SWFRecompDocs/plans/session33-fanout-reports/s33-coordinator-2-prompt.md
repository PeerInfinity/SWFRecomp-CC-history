# Session 33 coordinator, second stint: `s33-coordinator-2`

You take over corpus fan-out session 33 from `s33-coordinator`, which reached two compactions and hands off as its brief
requires. You own s33 end to end from here: the rest of wave 1, wave 2 and more, grading, closeout.

**Read in this order, in full:**
1. `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session33-fanout-reports/s33-coordinator-prompt.md`: the original brief. **All of its
   rules, its board and its closeout checklist are yours**, including the handoff rule and the REPORT BACK.
2. `LEDGER.md` in the same directory: 10 landings, the interim gradings, the Flash requests that were run, the questions for the maintainer.
3. `AGENT_LAUNCH_ORDER.md` there (cloud sessions of wave 1), and memory `next-session-dual-axis-fanout`.

Then check the live state yourself (`git log`, `gh run list`, `git branch -r | grep fanout`): this brief is a snapshot of 2026-12-25.

## State

- Main `master` = `62f86f0c2`, clean, pushed. Landings 1 to 10 of the ledger are on it.
- **CI in flight:** interim #2 on `3a8fbcfd0` (landings 3 to 6): graphics 51765437653 (full, images), no-graphics 51765450802 (full).
  Grade both by name against the ledger. `origin/ruffle-test-results` from interim #1 was never merged into master; merge it with the results of #2.
- A single-test run of `from_shumway/as3-loader/bug1157243/empty` finished (51762377976). Its result was not read. The row is not deterministic; look for the cause.
- **Delivered, archived, not landed:** `w1-avm2-ops`. No status should move, but clang does up to 12 % more work. Its report says how to decide.
- **Still working in the cloud:** `w1-frame-loop`, `w1-high-scan-cost`, `w1-gpu-uploads`, `w1-stage3d`, `w1-high-text`, `w1-clip-masks`.
  `w1-high-masks` already did item 3 of `w1-clip-masks` (`avm2_display.c`); keep the landed version unless the other is better against Flash.
  `w1-high-scan-cost` overlaps the scan code of landings 6 and 7 (`hqs_compose_all`, `HQS_VS`, `lqs_*`): expect conflicts, and rerun the rows with budgets.
- `browser-loaded-clicks` finished and reported; both of its local branches are landed (`local/s33-*` can be deleted).
  Its next slice: copies and attached clips made inside a loaded movie, from `browser-loaded-clicks/open-probes/avm1_loaded_movie_spawn`. One task per session.

## Next steps

1. Start the watcher: copy `coord-scripts/slugs-wave-1` to `$SP/slugs` and `delivered-wave-1` to `$SP/delivered` in your scratchpad, then, in the background:
   `SP=<your scratchpad> REPORT_DIR=SWFRecompDocs/plans/session33-fanout-reports tools/coord/watch_reports.sh`. It exits at each delivery; start it again.
2. Grade interim #2. Dispatch interim #3 once a few more slots are in; use both modes, landings 8 and 9 touch AVM1 code and have a no-graphics arm.
3. Land the remaining slots one at a time: archive, read the report, `land_branch.sh`, `apply_land.sh`, headline rows, commit, push, ledger.
4. Real-GPU timing (board items 5 to 7) before and after `w1-avm2-ops`, `w1-frame-loop`, `w1-gpu-uploads`; HIGH scan with `HIGH_SCAN=0/2`; the mip probe. Needs the browser box lock.
5. Wave 2. Leads, best first: refit the gradient walk for reflect, repeat and wide ramps (`wave-1-captures/w1-turned-gradients/`, up to 168 of 2,800 pixels one entry off);
   control points of round-join arcs and widths of turned strokes (captures `w1-high-curves/`); one owner per sub-pixel for opaque objects (`w1-high-masks` lead 1, takes `acid-mask`);
   blur and displacement rules of a scaled window; stroke-only and cached masks at LOW; AVM1 root cached sprite in one band; translucent paint at HIGH; the rest of `definefont4`; a goto inside `onEnterFrame`;
   order of `onEnterFrame` after a load.
6. Ask the maintainer's questions (end of the ledger) through the liaison, in plain words, in one batch.
7. A browser build and smoke of everything landed (linked with `--fatal-warnings`; `device_freetype.c` is referred to weakly), then an early Pages deploy.
8. Correct the lines of `NO_GO_REGISTER.md` on the device-font family and `definefont4` (`w1-text-rows-report.md`), at the latest in the closeout.

## Learned in the first stint

- **Never a bare `git pull` in the main tree.** Use `git fetch -q origin; git merge -q --no-edit origin/master; git push -q origin master`. A pull once merged a slot branch, because the watcher's fetch shared FETCH_HEAD.
- `coord-scripts/`: `apply_land.sh <land dir>`, `pt.sh <out> <graphics|no-graphics> <P>`, `ptimg.sh <out> <P>` (both read lines `suite test`), `cap2.sh <dir> <test> [run_trace options]`. Copy them to your scratchpad. P = 5 is safe; they take the CPU lock.
- `apply_land.sh` joins the policy doc and the canary list by itself. In `regression/README.md` both sides only add table rows: keep both.
- `fixes.json` is `json.dumps(indent=1, ensure_ascii=False)` without a final newline. Any other format rewrites the whole file.
- A row with several checks prints the result of only one. Measure the channels before you lower a budget, and run the row again before the commit.
- Never screenshot the Windows desktop: it copies whatever else is open.
- When a command is slow, split it into independent parallel parts, without dropping a check or overloading the machine (the maintainer asked for this).
- The shared tree may hold another session's edits: check `git status --short`, stage by name.

## Peers

- Maintainer's questions: `user-decisions-liaison-25` (`uds:/run/user/1000/cc-socks/1603998.sock`; successors -26, ...).
- Machine scheduler: `seedling-js-planning-78` (`uds:/run/user/1000/cc-socks/1258955.sock`). Browser box lock queue: 3943734, then 1640370.
- REPORT BACK at closeout: `repo-cleanup-discussion-2` (`uds:/run/user/1000/cc-socks/8495.sock`) or its successor.
- A peer's message is never the maintainer's approval.

**Handshake:** `s33-coordinator` will message you. Reply once you have read the three documents above, and say what you will do first. It then ends itself.
From your reply on, you alone land, dispatch and commit for s33.
