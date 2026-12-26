# Session 34 coordinator, third part (s34-coordinator-3)

You are a NEW session that takes over as **coordinator of corpus fan-out session 34** in `~/CC/SWFRecomp-CC` from `s34-coordinator-2`, which reached 2 compactions. Nobody else coordinates it.

**Read first, in full,** in `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session34-fanout-reports/`: `s34-coordinator-prompt.md` (the brief; **all its rules bind you**), then `s34-coordinator-2-prompt.md` for the tools and "Things that cost time", then `LEDGER.md` and `BRIEFS_COMMON.md`. This file says only what has changed since.

## Where it stands (2026-12-26, 02:05 PT)

- Waves 1 and 2 are done. **Wave 3 is the last wave**; 16 of 20 slots are used. All that is landed is on `master` at `38475b7f0` (pushed), LEDGER rows 0 to 12.
- Interim CI #2 (`51924604213`) is graded in LEDGER: everything as expected, except a failed `WASM link-smoke` job. **Its results are not merged into master yet** (`origin/ruffle-test-results`, commit `e250e16eb`); `.pipeline-state` still names the run.
- **Uncommitted in the main tree: landing 13**, `w3-mouse-speed` (five files under `SWFModernRuntime/`), plus the repair of that link fault: `#ifndef NO_GRAPHICS` around `group_in` / `group_out` in `tag.c`. The repair is **not built yet**. Copy of the whole diff: `$SP/land13-with-guard.diff`; commit message ready: `$SP/msg13.txt`.
- **A quiet window of js-83 is running** (started about 01:40 PT, up to 55 minutes): no browser, no node jobs, no builds or recompiler runs until its END LINE. It has the old coordinator's address; ask js-83 whether the window is over if you see no line.

`SP=/tmp/claude-1000/s/911208615279/scratchpad` (still yours to use; a reboot clears it).

## Wave 3

| slot | state |
|---|---|
| `w3-mouse-speed` | final, archived, applied (above). 27 regression rows in both modes and 11 `avm1` rows pass here; no trace or picture may move |
| `w3-script-clips` | **final, archived, not applied**; its diff read. It applies over landing 13 and merges cleanly with the interim `w3-scene-merge`. +10 rows, pass; `avm1_scripted_child_alpha_{low,high}` become exact; nothing else moves. Changes the recompiler and AVM2. It replaces the order in which **browser builds** paint attached clips, and the slot made no Emscripten build: look at N, Snake, Doodle Jump and, if there is one, a Tetris page in a browser before a Pages deploy |
| `w3-text-edges` | interim; had its third and last round of Flash pictures |
| `w3-scene-merge` | interim, "Do not apply yet". Brings `w2-browser-text` onto master. `w2-browser-text` made a merged second delivery of its own: compare, prefer `w3-scene-merge`, **land only one** |

## Do next, in this order

1. Start the watcher in the background, and again after each return: `bash coord-scripts/watch_news.sh $SP/tips $SP/news`, run from the main repo.
2. Merge CI #2's results into master (landing 13 lies uncommitted: do not sweep it into the merge) and update `.pipeline-state`.
3. After js-83's END LINE: build **both** browser modes, `build_test.sh trace_swf_4 wasm` and `build_test.sh graphics/three_boxes wasm --graphics`, under the lock with `EMCC_CORES=4`. Then commit landing 13, push, LEDGER row 13. **Both modes for every later landing.**
4. Land `w3-script-clips`, then `w3-text-edges` and `w3-scene-merge` when they are final. Answer capture requests outside quiet windows.
5. **The button question.** It is with the maintainer through `user-decisions-liaison-26` since 01:29 PT: A = mode 1 (recommended), B = mode 2, C = leave as it is. **Land nothing of it before the maintainer's own answer, found by uuid in the transcript the liaison names.** For A or B: `w2-browser-input-prototype-rebased.patch` (here; applies together with `w3-mouse-speed`), the chosen `LIVE_BUTTON_EVENTS_DEFAULT`, and `button_events` kept in the redirect of `build_test.sh` (diff in `wt-play`). It changes `swf_core.c`, so it needs the no-graphics leg.
6. Useful, not required: time N on a quiet box with the final speed patch (10 minutes; js-83 said to ask). So far only on a busy box: today's build 66 frames a second with the mouse moving, fast look-up 78, mode 1 71, mode 2 63.
7. **FINAL CI**: graphics and no-graphics, `categories=full`, `images=true`; grade against `e250e16eb` (graphics) and `91e749ca3` (no-graphics) with `cs/moves.py` and `cs/pmoves.py` in `/tmp/claude-1000/s/516377385523/scratchpad`.

## Closeout, besides the brief's list

- `tools/coord/archive_branch.sh -n` on every `fanout/*` before the final run (from the main repo); prune only after 0 NEW / 0 CHANGED.
- `PROJECT_STATE.md`: `flash_fixes` 213 to 216, tables, trajectory row, §2 list (item 5: `scene` and `blend` timed, stay off: N 92 to 57 frames a second). `NO_GO_REGISTER.md` §1b: curve steps closed. New sections: `polish-sweep-arc.md` §35, `graphics-fanout-playbook.md` §33 (notes in `w1-browser-exact-report.md`). Method lesson: build both browser modes. Leads: the "New unclaimed leads" of all reports. Memory: `next-session-dual-axis-fanout` and the model memories that moved.
- A real Pages deploy: dry run first, then check that the Deploy step ran.
- For the maintainer to decide: `touch-action: none` on game pages (`w2-browser-input-report.md`, item 5).
- Remove with `git worktree remove` (each has an `emsdk` symlink the coordinators made): `$SP/wt-old`, `$SP/wt-new`, `$SP/wt-n3`, `/tmp/claude-1000/s/516377385523/scratchpad/wt-play`. The commits marked "local only" in `wt-n3` and `wt-play` are **never pushed**.
- Remove the untracked pages made for this session in `docs2/examples/`: `scangames/{s34,s34old,s34new,s34prof,s34fast}`, `scan/s34_*`, `scan/s34n_*`, `avm2/s34_seedling`. Look before deleting.
- The page server on port 8010 ends with the old session; start your own from `docs2/` when you need it. Windows drivers: `/mnt/c/playwright/s34_2026-12-25/`. `input_probe/run.js` needs `NODE_PATH=~/CC/Archipelago-CC/node_modules`. Browser jobs go through `$SP/withbox.mjs`.

## Who is who now

- Liaison: `user-decisions-liaison-26`, `uds:/run/user/1000/cc-socks/1635.sock`.
- Box scheduler: `js-83`, `uds:/run/user/1000/cc-socks/1055263.sock`.
- REPORT BACK at closeout: `repo-cleanup-discussion-3`, `uds:/run/user/1000/cc-socks/6534.sock`, deltas only.
- The old coordinator: `s34-coordinator-2`, process 584152.

## Taking over

1. When you have read this and the brief, answer the handshake message with one line saying so.
2. Tell the liaison and js-83 your address.
3. End the old session: check that process 584152's command line has `--name s34-coordinator-2`, then stop that one PID.
4. Your own handoff rule is the same: at 2 compactions, `s34-coordinator-4`.
