# Session 34 coordinator, second part (s34-coordinator-2)

You are a NEW session that takes over as **coordinator of corpus fan-out session 34** in `~/CC/SWFRecomp-CC` from `s34-coordinator`, which reached 2 compactions. Nobody else coordinates it.

**Read first, in full:** `s34-coordinator-prompt.md` (beside this file, `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session34-fanout-reports/`). It is the session's brief and **all its rules bind you**: size, cloud-only Opus slots, locks, staging by name, no personal info, Flash over Ruffle, handoff, closeout list, REPORT BACK. This file says only what has changed. Then `LEDGER.md`, `BRIEFS_COMMON.md`, `SIBLING_FILE_MAP.md` and `wave-1-captures/README.md` here.

## Where it stands (2026-12-25, 23:00 PT)

- **Wave 1 is done:** 8 cloud slots, all reported, archived, and landed on `master` (`6b6307ab5`, pushed), except the button-timing prototype. **At most 12 slots and 2 waves are left.**
- **Interim CI #1 is running:** `51911466002`, graphics, `categories=full`, `images=true`. The expected moves are LEDGER rows 0 to 9. Baseline: results commit `d97cfacaf` (graphics), `91e749ca3` (no-graphics). `.pipeline-state` names the run.
- **Page builds are running** in a separate worktree (below).

## Do next, in this order

1. **Grade CI #1 by name**: merge `origin/ruffle-test-results`, then `moves.py`, `pmoves.py` (scratchpad `cs/`) and `scripts/image_status_diff.py --band-floor 0 --max-list 300`; every move against the ledger. Read the `flash-fix` lines of the download log (STALE / UPSTREAMED) and grade new upstream rows. Record it in `LEDGER.md`.
2. **One browser session for two questions** (pages below): (a) time `w1-browser-exact` on the real GPU, (b) play the games with the button prototype.
3. **Send the button question to the maintainer** through the liaison, as final text: land it or not, and which default. **Do not land it before the maintainer's own answer**, found by uuid in the transcript the liaison names.
4. **Wave 2**, from the leads in `LEDGER.md` and the board. Size it to what is worth doing; stop and close out if it lands little.
5. **Closeout** as in the brief. Also: register §1b is closed by the curve steps; `PROJECT_STATE.md` says 213 `flash_fixes` entries, now 216; the notes for the state documents in `w1-browser-exact-report.md`.

## The pages, the timing and the games

- Scratchpad of the old session, still yours to use: `SP=/tmp/claude-1000/s/516377385523/scratchpad`. Copy what you want to keep: a reboot clears it.
- Worktree `$SP/wt-play`: detached, `8bffd1d6b` + the browser-exact landing + the button prototype (`w1-button-events-prototype.patch`; the same file is `$SP/proto.patch`). Two commits there say "local only": **never push them**. Remove the worktree at closeout with `git worktree remove`.
- `$SP/build_pages.sh` (copy in `coord-scripts/`) builds Snake, Doodle Jump and N into `docs2/examples/scangames/s34/` and nine bench movies into `$SP/web/web/<name>/`. It runs in the background of the OLD session; its log is the output file of task `b8qwous7p`, the per-page logs are `$SP/page_*.log`. If the old session ends first, run the rest yourself.
- **Not built yet:** Seedling (`SWFRecomp/scripts/build_wasm_avm2.sh`, recompiled tree `~/CC/seedling_teleport_build/recompiled`), wanted for the button play only. The bench pages must still be put where the server on port 8010 finds them.
- **Timing:** settings `?edges=accurate&scene=0|1&blend=0|1` and `?edges=fast`. Decide on `1&1` against `0&0`. Drivers: `tools/divergence/perf/page_ab_win.py` for the bench movies; for the games session 33's `game_ab_win.py` and `game_steps.json` (`session33-fanout-reports/gpu-timing-2026-12-25/`), whose arm syntax knows only `edges` and must learn `scene` and `blend`. Check a picture of each page before you believe its number. Time N also against a build of `ecd4d7731` if you can: `w1-avm1-names` added a look-up to every global call.
- **Buttons:** `?button_events=0|1|2`; 0 is today's way, 1 the slot's recommended default, 2 looks up the button every frame as Flash does. In the ten `avm1_mouse_*` fixtures the trace equals Flash in all ten with 2, in nine with 1. Today a quick click is heard only in part. The patch changes `swf_core.c`, so a landing needs the no-graphics leg. Costs and leads: `w1-button-events-report.md`.
- **Window agreed with js-82** (box scheduler): 40 minutes quiet for the timing, from about 23:50 PT or later, and 30 minutes not quiet for the playing. Write to js-82 when the pages are built, **open no browser before its START** (5 minutes' notice agreed), send END as soon as you are done. Tell js-82 your address first.

## Tools made in this session (`coord-scripts/`)

- Landing: `tools/coord/land_branch.sh` only prepares merged files; then `apply_land.sh <scratch>`, `append_merge.py` (policy, README and canary files; check that every RvF entry kept its "**Decision:**" line), `commit_land.sh <scratch> <message file>`, `archive_branch.sh`, `push_caps.sh "<subject>" <paths>`.
- `rows.sh <tests dir> <names file> <out dir>` runs rows 4 at a time under the lock; `pix.py <out dir>` prints trace AND picture verdicts ("pass" in the runner's log is trace only).
- Captures: `shot.sh`, `mouse.sh`, `np.sh`, `cap_trace.sh`, `font_round.sh`, `small_round.sh`. At most 4 Linux Flash runs at once.
- `watch_push.sh <state file>` returns at the next push on a `fanout/*` branch; keep exactly one running. It reads the branch list from the state file (`$SP/tips`): look at the script before wave 2.
- `$SP/cs/` holds session 33's scripts; `ci.sh` there still carries the old session link in its trailer.

## Things that cost time

- Local checks wait for other sessions' jobs on `/tmp/swfrecomp-cpu.lock`: allow half an hour for a combined check.
- An AVM2 probe that adds properties to a sealed class throws #1056 in Flash: make the class dynamic.
- A tolerance is never raised to make a row pass. `duplicate_font` movies hold a commercial font: do not commit them.
- `avm1/globals_monkeypatch` (trace) fails on the baseline too; `avm1/mouse_events_visible_enabled` keeps 3,610 pixels off.

## Who is who now

- Liaison for the maintainer: `user-decisions-liaison-26`, `uds:/run/user/1000/cc-socks/1635.sock`.
- Box scheduler: `seedling-js-planning-82`, `uds:/run/user/1000/cc-socks/183925.sock`.
- REPORT BACK at closeout goes to `repo-cleanup-discussion-3`, `uds:/run/user/1000/cc-socks/6534.sock`.
- The old coordinator is `s34-coordinator`, process 5374.

## Taking over

1. When you have read this and the brief, answer the handshake message with one line saying so.
2. Tell the liaison and js-82 your address.
3. When `b8qwous7p`'s output shows all twelve pages (or you have decided to build the rest yourself), end the old session: check that process 5374's command line has `--name s34-coordinator`, then stop that one PID.
4. Your own handoff rule is the same: at 2 compactions, `s34-coordinator-3`.
