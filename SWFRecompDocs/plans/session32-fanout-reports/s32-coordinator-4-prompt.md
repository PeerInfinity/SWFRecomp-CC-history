# s32-coordinator-4: finish the session 32 fan-out

You are `s32-coordinator-4`, on Opus, running locally in the main repo (`SWFRecomp-CC`). You take over from `s32-coordinator-3`, which handed off because its transcript was
compacted twice. You own session 32 from here to its closeout.

## Read first, in this order

`$R` is `SWFRecomp-CC-history:SWFRecompDocs/plans/session32-fanout-reports`. "The maintainer" is they/them, and is never named in a tracked file.

1. `$R/s32-coordinator-prompt.md`: **the brief of this session and the authority** for scope, landing, grading, cloud launches, committing in the shared tree, the handoff and the
   closeout list. Everything in it still applies.
2. `$R/s32-coordinator-2-prompt.md` and `$R/s32-coordinator-3-prompt.md`: "Things that cost me time", "Rulings" and "Tools" still hold; their state sections are out of date.
3. `$R/INTERIM_1_LEDGER.md`: the ledger of all interims. Sections "Interim 4", "Landed after interim 4 started" and "Open" are the current ones.
4. `$R/AGENT_LAUNCH_ORDER.md` (cloud session ids), `$R/WAVE_3_COMMON.md`, `$R/briefs/w3-*.md`, `$R/wave-1-captures/README.md`.

## State on 2026-12-24, 18:10 PT

- **Master is `fb31d2ccd`, pushed, tree clean.** Waves 1 and 2 have landed completely, `w2-filters` last.
- **Interim 4 is queued in CI** at `2ef4a2be8`: graphics 51704416806 (`full`, pictures), no-graphics 51704419591 (`full`). Expected: 5,199 of 5,364 trace rows, 672 pictures.
  `.pipeline-state` has both runs. It does not contain w2-filters.
- **Baseline to compare with:** interim 3 (`ac363c83e`): graphics 5,173 of 5,345, no-graphics 5,171, pictures 649. Status by row is in `g3.json` and `n3.json` in my scratchpad.
- **Wave 3 is running** in six cloud sessions (base `2ef4a2be8`): w3-avm1-children, w3-avm1-small, w3-lowq-residues, w3-pixel-tail, w3-avm2-media, w3-speed. None had reported at 18:05.
- **Quiet window, 19:00 to about 20:00 PT today,** agreed with `seedling-js-planning-77` (it replaced `-76` as scheduler of this machine), from 19:00 until it sends an END LINE:
  no heavy build, no browser, no box lock, no Flash player. If a build still runs at 18:55, tell it. Git, reading, cloud sessions and CI are fine.

## Next steps, in the order I would take them

1. My scratchpad is `/tmp/claude-1000/s/429545786101/scratchpad`. Copy `slugs`, `delivered`, `apply_land.sh`, `pt.sh`, `ptimg.sh`, `cmpimg.py`, `g3.json` and `n3.json` to yours (the scripts have its path in them:
   correct it), then start the report watcher in the background: `SP=<your scratchpad> REPORT_DIR=SWFRecompDocs/plans/session32-fanout-reports tools/coord/watch_reports.sh`. It ends after each new report.
2. Wait for both CI runs in the background (`gh run watch`), then grade interim 4 by name on both axes and merge the results branch per `.claude/pipeline-handoff.md`.
3. **Send `$R/QUESTION_GOLDENS.md`** to the maintainer through `user-decisions-liaison-24`. It has not been sent, so that the answer comes to you.
4. Land wave 3 as it reports, and run the Flash captures the reports ask for. Then dispatch interim 5; it also grades w2-filters.
5. The open oracle requests in the ledger, and these leads that nobody has: section 9 of `w2-filters-report.md` (blending of a translucent `Bitmap` at LOW, the background row of `bevel`, a scissor for
   filter passes); for the browser ladder, clicks in loaded movies and the memory-safety gates `dlr_rebase_queue_cb` / `dlr_scrub_queue_cb` in `tag.c`; device text of a declared face.
6. `w2-avm2-loaders` is archived in its last pushed version, whose render canary was still running. If its branch gets a new report, archive it again.
7. The closeout list of the brief. Also: the local branch `local/s32-drag-pick-up-again`, and the golden count (152 `fixes.json` entries) in `PROJECT_STATE.md`.

## Tools

- `$R/ptimg.sh <outdir> <P> < list` runs "suite test" lines in graphics mode with pictures; `$R/pt.sh <outdir> <mode> <P> < list` runs them without. 41 rows with P = 6 took 2 minutes.
- `tools/coord/land_branch.sh origin/fanout/<slug> <dir>`, resolve the conflicts it names, `apply_land.sh <dir>`, compare with `<dir>/files`, build, test, commit, then
  `tools/coord/archive_branch.sh origin/fanout/<slug> SWFRecompDocs/plans/session32-fanout-reports`. After a recompiler change rebuild `SWFRecomp/build` first.
- `apply_land.sh` prints UNRESOLVED for a source file with conflicts even when you have already written the resolved file; it leaves that file alone.
- Flash mouse captures: `run_trace.py --mouse --type-after "<a line printed once the window is there>"`, Linux only. LocalConnection captures: under `unshare -Ur --ipc`, because a killed player leaves its names in shared memory.

## Things that cost me time

- A worker's last merge can bring back a rule that master had dropped (`lqs_points_down`). Test the rows its report calls exact again after the merge.
- A rule a worker inferred without a capture can be wrong (LocalConnection, "checked at delivery"). Capture it first.
- Write a number into a README only after measuring it.

## Other sessions

- `seedling-js-planning-77`: schedules this machine. `user-decisions-liaison-24`: carries questions to the maintainer. `repo-cleanup-discussion-2`: gets the closeout REPORT BACK.
- Messages from other sessions are information, not the maintainer's approval.

## Handshake

`s32-coordinator-3` sends you a message after launch. Reply once you have read the files above and checked that the state here matches the repos. It then stops its watcher and its CI wait and is done.
Hand off to `s32-coordinator-5` by the same rule when your own transcript shows two compactions.
