# Browser speed scoreboard, 2026-11-28: raw data

The raw measurements behind the SWFRecomp-CC README's speed bullet and the "SCOREBOARD 2026-11-28" section of
[`tools/divergence/perf/RWK_AB_STATUS.md`](https://github.com/PeerInfinity/SWFRecomp-CC/blob/master/tools/divergence/perf/RWK_AB_STATUS.md)
in the main repo. That section has the versions, the rig, the protocol and the reading of these numbers. This
directory only holds the data.

## What was measured

Five AVM2 games, each run in SWFRecomp's WebAssembly build and in a current Ruffle master web build, on one
Windows 11 machine with an Intel integrated GPU (WebGPU adapter `intel / xe-3lpg`), through Playwright-driven
Chromium 149. Five strictly interleaved rounds; in each round every game ran once on each engine, ours first. Each
arm records about 30 s of gameplay after a scripted click has been shown to reach the game state.

| Title | Public? |
|---|---|
| Seedling | Yes: [play it](https://peerinfinity.github.io/seedling-wasm/seedling_original/game.html) (source: [ConnorUllmann/Seedling](https://github.com/ConnorUllmann/Seedling)) |
| Robot Wants Kitty, Puppy, Fishy, Ice Cream | **No.** Commercial SWFs. They are never committed or published, and neither are our builds of them |

So only the Seedling rows can be reproduced from public material. The other four are the project's own measurement,
offered as data, not as something a reader can rerun.

## Files

| File | What it is |
|---|---|
| `ours_<title>_r<N>.json` | One SWFRecomp arm: per-frame CPU ms for the menu and gameplay windows (`__swfPerf.cpu`), clicks, the state marker, the wasm size, a console tail |
| `ruffle_<title>_r<N>.json` | One Ruffle arm: per-frame tick and render ms from the profiling shim, draw counts used as the state marker, a console tail |
| `analysis.txt` | `pb_analyze.py` output over all 50 arms: pooled stats, per-round spread, paired ratios |
| `rounds.log` | The driver log of the five rounds, including the machine-load line recorded before every arm |
| `round.sh` | The script that ran one round |

`<title>` is `seedling`, `rwk` (Kitty), `rwp` (Puppy), `rwf` (Fishy) or `rwic` (Ice Cream).

The drivers are in the main repo: `tools/divergence/perf/pb_ours_win.py`, `pb_ruffle_win.py` and `pb_analyze.py`.
The Ruffle side is Ruffle master `579a2cbbd` built with `CARGO_FEATURES=profiling` plus
`tools/divergence/perf/ruffle-perf-shim.patch`, which adds the tick/render timers. The shim only times; it does not
change how Ruffle runs.

## Not here, on purpose

- **No screenshots.** The run also saved menu, post-click and final screenshots of every arm. They show the games'
  art, so they stay on the measuring machine.
- **No SWFs and no wasm builds.**
- Two earlier attempts that were discarded whole (see `RWK_AB_STATUS.md`, "Quiet machine").

## Edits made to the raw files

- In the five `ruffle_rwf_r*.json` console tails, a third-party game-analytics beacon URL that Robot Wants Fishy
  requests was replaced with `<redacted: third-party game-analytics beacon URL>`.
- Nothing else was changed. The files contain no host home paths. `C:\playwright\pb_2026-11-28\` in `rounds.log` and
  `round.sh` is the shared Windows output folder that `WINDOWS_PLAYWRIGHT_FROM_WSL.md` sets up on any machine.
- `http://localhost:8010/` is the local server the drivers use. The Fishy and Ice Cream games check which site they
  are on and show a blank stage unless it is the site they were licensed to, so the Ruffle page for those two was
  served under that site's host name, and our builds were given the same host name at build time. Both engines saw
  the same host name.
