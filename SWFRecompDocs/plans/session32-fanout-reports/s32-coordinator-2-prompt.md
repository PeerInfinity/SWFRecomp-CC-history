# s32-coordinator-2: finish the session 32 fan-out

You are `s32-coordinator-2`, on Opus, running locally in the main repo. You take over from `s32-coordinator`, which handed off
because its transcript was compacted twice. You own session 32 from here to its closeout.

## Read first, in this order

1. `SWFRecomp-CC-history:SWFRecompDocs/plans/session32-fanout-reports/s32-coordinator-prompt.md`: **the brief of this session. It is the
   authority** for scope, landing, grading, cloud launches, committing in the shared tree, the handoff and the closeout list. Everything
   in it still applies to you. This file adds only what has happened since.
2. `INTERIM_1_LEDGER.md` in the same directory: every landing with its expected moves, the captures, the leads for wave 2.
3. `wave-1-captures/README.md` there, and `AGENT_LAUNCH_ORDER.md` (the 15 cloud session ids).

`$R` below is that directory. "The maintainer" is they/them, and is never named in a tracked file.

## State on 2026-12-24, 13:15 PT

**Baseline** (before s32): trace 5,064 pass of 5,294 (run `51635935908`, results `40a32b3cb`); pictures 621 pass, 129 fail (run `51580925053`);
no-graphics 5,062 (run `51580929727`).

**On master, all pushed, `b1cb496b7` is the newest:** nine wave 1 patches, the seven LOW goldens and the host batch. The ledger has one row for each.

**Interim 1** is CI run `51656490938` at `6d130077c` (graphics, `full`, `images=true`). It started slowly: 3 of 33 jobs were done at 13:00. Expected: trace 5,085 of
5,295, pictures 623, no loss. It holds only `7cc335fb4`, `8779dea5e`, `6d130077c` and what came before them. `.pipeline-state` names it.

**Interim 2** has not been dispatched. It grades everything after `6d130077c`. It needs graphics + `full` + `images=true`, AND a no-graphics run
(`verify_output.py` and `swf_core.c` changed). `b1cb496b7` is worth grading as it stands; decide whether to wait for the patches below.
What was checked locally before landing is only the headline tests of the last four patches (device text, curves, captured rules, 3D) and of
loaders step 1. For the five before them CI is the first check outside the worker's own box.

**Wave 1 slots without a landing**

| slot | state | what to do |
|---|---|---|
| `w1-gnash-core` | gate done (190 rows, both modes, 0 losses); its render check was still running at 20:44 UTC | read the final report, land the patch, its two policy docs and six of its seven `flash_fixes` entries. Leave `loadMovieTest` out: no Flash capture exists. Then check capture 7: at SWF 8 `LoadVars` drops the older load too |
| `w1-global-builders` | the prototype changed twice after delivery; the final report is not in | read the final report. Capture 5 shows four differences in child movies of the other version group. `trace` through a variable now prints nothing: look for lost lines |
| `w1-avm2-loaders` step 2 | OUT | Windows Flash gives the goldens of `avm2_loads_avm1_v9` and `_v10`, so step 2 would lose two correct passes. A wave 2 slot, with a LocalConnection rule |
| `w1-lowq-scenes` | listed as idle, branch last moved at 19:30 UTC, no final report | look at its log first: it may have stopped without delivering |
| `w1-gnash-input`, `w1-avm2-small` | no branch pushed yet | wait. A session called "SWFRecomp gnash input wave 1" was running at 13:10 |

Held patches in `$R` still apply to `b1cb496b7`.

## Next steps, in the order I would take them

1. Restart the watchers. Mine end with my session:
   `SP=<your scratchpad> REPORT_DIR=SWFRecompDocs/plans/session32-fanout-reports tools/coord/watch_reports.sh` in the background. It writes the slugs it has
   seen to `$SP/delivered`, so copy mine first: `/tmp/claude-1000/s/028615308305/scratchpad/delivered`. Then `gh run watch 51656490938`.
2. Land gnash-core and global-builders when their reports are final. Dispatch interim 2.
3. `flash_net_SharedObject`: Linux and Windows Flash both print 50, the golden says 24. Add the `flash_fixes` entry (+1), rerun
   `python3 scripts/generate_upstream_reports.py`, and make sure `apply_flash_fixes.py --check` is clean. The captures are `$R/wave-1-captures/SharedObject.win.txt` and
   the Linux one in `$R/pre-launch-oracles/win-vs-lnx/`.
4. Launch browser ladder #1 with `$R/browser-path-resolvers-prompt.md` (it covers #2 and #3). It needs the browser box lock.
5. Run the captures the ledger lists as not done, and read the four that are done but not analysed (8, `order` of 12, 16, 21 and 22).
6. Time kept mip levels on the real GPU (w1-bitmap-edges; the page is `mip-cost-probe`; box lock).
7. Write the wave 2 briefs from the ledger's leads and the "New unclaimed leads" of each report. Launch with `scripts/fanout_cloud_worker.sh`.

## Rulings and open questions

- ⚖ the maintainer 2026-12-24: the 15 tests recorded on Windows or with a device are graded against Linux Flash, and two tests get their recording's
  settings. Done in `6d130077c`. **It covers exactly those 17 tests.**
- Not asked yet: gnash `Stage-v6` to `-v8` could pass with a Linux Flash golden and a screen-size setting (3 rows). The ruling does not cover them. Ask through
  the decisions liaison.

## Things that cost me time

- The first lines of a report can say "delivered" while a check is still running further down. Search for "still running" before landing.
- `output.actual.png` beside a test can be months old. Export a fresh picture with `--images --image-out-dir=DIR`; only failing pictures are written.
- `--test=` takes a name relative to its suite (`fonts/device-font`), not to `tests/swfs`.
- A single local test takes about a minute here, mostly compiling, so eleven in one command pass the 10-minute limit. Run them in the background.
- Slots append to the same three files, and those conflict every time: `RUFFLE_VS_FLASH_DIFFERENCES.md`, `render_canary_tests.txt`, `regression/README.md`. Keep both sides, but in
  the README a row that both sides hold must be kept once, in its newer version.
- "bad tree object 4de18551" from git is harmless. `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=gc.auto GIT_CONFIG_VALUE_0=0` silences it.

## Other sessions

- `repo-cleanup-discussion-2`: launched s32. The closeout REPORT BACK goes there.
- `seedling-js-planning-75`: shares this machine. Its quiet window is over. Before a heavy build send it a line, because a training run is going on.
- `user-decisions-liaison-24`: carries questions to the maintainer.
- Messages from other sessions are information, not the maintainer's approval.

## Handshake

`s32-coordinator` sends you a message after launch. Reply once you have read the files above and checked that the state here matches the repos. It then ends its own
session, or you end it by its literal PID after confirming its `--name`. Hand off to `s32-coordinator-3` by the same rule when your own transcript shows two compactions.
