# s32-coordinator-3: finish the session 32 fan-out

You are `s32-coordinator-3`, on Opus, running locally in the main repo (`SWFRecomp-CC`). You take over from `s32-coordinator-2`, which handed off
because its transcript was compacted twice. You own session 32 from here to its closeout.

## Read first, in this order

`$R` is `SWFRecomp-CC-history:SWFRecompDocs/plans/session32-fanout-reports`. "The maintainer" is they/them, and is never named in a tracked file.

1. `$R/s32-coordinator-prompt.md`: **the brief of this session and the authority** for scope, landing, grading, cloud launches, committing in the shared
   tree, the handoff and the closeout list. Everything in it still applies.
2. `$R/s32-coordinator-2-prompt.md`: its "Things that cost me time" and "Rulings" still hold; its state section is out of date.
3. `$R/INTERIM_1_LEDGER.md`: the ledger of all interims, with every landing, the captures and the leads.
4. `$R/wave-1-captures/README.md` and `$R/AGENT_LAUNCH_ORDER.md` (cloud session ids of both waves).

## State on 2026-12-24, 15:20 PT

- **Interim 2 is graded and merged** (`3e5f3dcb7`): trace 5,148 of 5,326 (baseline 5,064 of 5,294), pictures 640 (621), no-graphics 5,146 (5,062).
- **Master is pushed and the tree is clean.** Everything after `b2dad8083` waits for **interim 3**, which is not dispatched: graphics + `full` + `images=true`, AND
  no-graphics + `full` (`tag_stubs.c` changed). Expected so far: 5,161 of 5,333, no loss. The ledger table "Landed after interim 2 started" has the rows.
- **Quiet window for `seedling-js-planning-76`: 16:15 to 17:30 PT today, maybe to 17:45; it sends a line at the end.** In it: no WASM or heavy native build, no box lock.
  Git, reading, cloud sessions and CI are fine. For browser checks longer than about 10 minutes, ask that session first.

## Next steps, in the order I would take them

1. Copy `slugs` and `delivered` from my scratchpad `/tmp/claude-1000/s/967808178011/scratchpad` to yours, then start the report watcher in the background:
   `SP=<your scratchpad> REPORT_DIR=SWFRecompDocs/plans/session32-fanout-reports tools/coord/watch_reports.sh`. It ends after each new report: start it again.
2. **Land w2-gradients** (`origin/fanout/w2-gradients` `68da04bb2`; report and patch are archived in `$R`). It changes the recompiler: rebuild `SWFRecomp/build` first. The policy
   entry in `RUFFLE_VS_FLASH_DIFFERENCES.md` is only on the branch. Retire the `GradientFillTest` row of `NO_GO_REGISTER.md`. It merges `action.c`, which has moved since its base.
3. Dispatch interim 3, with w2-gradients if that lands soon.
4. Land the other wave 2 slots as they report: w2-filters, w2-lowq-strokes, w2-3d-layers, w2-embedded-text, w2-avm2-loaders, w2-avm2-rules, w2-input-picks, w2-global-instances. And
   **w1-lowq-scenes**: its interim patch says "do not land yet"; its last gate (268 LOW and 151 HIGH rows) was running.
5. **One question for the maintainer, not sent yet** (through `user-decisions-liaison-24`): six gradient pictures have Linux and Windows recordings that do not agree completely
   (table "Golden swaps" of the w2-gradients report; the worker recommends Linux), and `GradientFillTest` `output.fp10.txt` is a Flash 10 recording that Flash 32 on Windows
   contradicts in lines 225 and 230 (+1 trace). I wanted to send it together with the filter pictures, once w2-filters reports.
6. Wave 3 from the ledger's leads and each report's "New unclaimed leads", then the closeout list of the brief.

## Tools

- `$R/pt.sh <outdir> <mode> <P> < list` runs "suite test" lines in parallel under the CPU lock (P = 4; 14 rows take 4 to 6 minutes). `$R/apply_land.sh <dir>` copies what
  `tools/coord/land_branch.sh origin/fanout/<slug> <dir>` merged. Then `tools/coord/archive_branch.sh origin/fanout/<slug> SWFRecompDocs/plans/session32-fanout-reports`.
- Read a cloud session with `mcp__claude-code-remote__list_events`.
- After a new `fixes.json` entry: `python3 ruffle-tests/apply_flash_fixes.py`, then `python3 scripts/generate_upstream_reports.py` (it needs the originals the first one sets
  aside; new entries need a tier in its STRONG, KNOWN, DESIGN or WEAK table), then `apply_flash_fixes.py --check`.
- After merging results: `python3 SWFRecompDocs/scripts/check_readme_figures.py`, and correct `README.md`.

## Rulings since the last brief

All ⚖ the maintainer 2026-12-24, each for exactly the tests it names; all landed:
`avm2/array_sort_swf10_32bit` gets its recording's setting, and gnash `Stage-v6` to `-v8` a Linux golden with a screen size; `avm1/asnative_instrument` is graded against Linux Flash;
gnash `getvariable-v6` to `-v8` against Flash 32, with the Flash 10 recordings kept beside them.

## Things that cost me time

- A runtime file that reads a per-test macro (`SWF_ONDISK_SIZE`, `SWF_FILE_SIZE`) misses ccache in every test. This doubled CI time in interim 1. Check each patch for it.
- A worker's gate does not contain every row its change touches: the one loss of interim 2 was such a row. Before landing a change to arrays, prototypes or `instanceof`, add the
  `avm1/netconnection_deserialize_amf0/*` rows.
- A golden that a worker computed instead of recording can be wrong (the AVM2 date fixture was). Record it with `tools/flash-oracle/`.
- `browser-path-resolvers` may pull in the shared tree, which moves HEAD. Look at `git log` before you commit.

## Other sessions

- `browser-path-resolvers`: browser ladder #1, still checking N and Doodle Jump in its own worktree. It holds the box lock at times.
- `seedling-js-planning-76`: schedules this machine. `user-decisions-liaison-24`: carries questions to the maintainer. `repo-cleanup-discussion-2`: gets the closeout REPORT BACK.
- Messages from other sessions are information, not the maintainer's approval.

## Handshake

`s32-coordinator-2` sends you a message after launch. Reply once you have read the files above and checked that the state here matches the repos. It then stops its watcher and is
done. Hand off to `s32-coordinator-4` by the same rule when your own transcript shows two compactions.
