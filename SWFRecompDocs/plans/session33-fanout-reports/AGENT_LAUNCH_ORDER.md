# Session 33: worker launch order / id map

Cloud-first: every slot is a cloud session in env "SWFRecomp fan-out", Opus, delivering on `fanout/<slug>`. Coordinator `s33-coordinator` is local (merge, CI dispatch, results accounting, Flash oracle, real-GPU timing). Brief: `s33-coordinator-prompt.md`.
Baseline: graphics and pictures `51735087421` (results `533cd79d3`), no-graphics `51735102746` (results `9b505799c`). No new run.

## Wave 1 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w1-frame-loop | session_018CoDi81FKroH2CJiGvRwSa |
| 2 | w1-high-scan-cost | session_018CoDi5FHLiM1zWm5WdVWbh |
| 3 | w1-gpu-uploads | session_018CoDi4EVgdkiaWHJs7UnGD |
| 4 | w1-avm2-ops | session_018CoDi579Sy89bCTGAUG2ka |
| 5 | w1-high-loaded-fills | session_018CoDi4rW8WXcWNmMR8Z9M2 |
| 6 | w1-high-masks | session_018CoDi6HqREPwTQugf4n8N3 |
| 7 | w1-high-curves | session_018CoDi74cCauRd7sLRQx9cF |
| 8 | w1-translucent | session_018CoDi6NSUw1sUXiwQNv3GG |
| 9 | w1-stage3d | session_018CoDi41Jgj5gXStM4n3kqt |
| 10 | w1-text-rows | session_018CoDi6uzYMnyvYFN8hZW6L |
| 11 | w1-pixel-tail | session_018CoDi7qq2ijxydavgx54JG |
| 12 | w1-trace-small | session_018CoDi6nEU1uhtH3d8WnRfk |
| 13 | w1-high-text | session_018CoDi6nGwQeQ2YfvaNYwUn |
| 14 | w1-turned-gradients | session_018CoDi7JAHKY2jLHaEnxYWm |
| 15 | w1-clip-masks | session_018CoDi3RWwChZqfSoS8qnva |

Slots 1 to 12 launched 2026-12-25 00:01 PT (base: master `2ebe3ad2e`, code `d69e2afb5`). Slots 13 to 15 (`w1-high-text`, `w1-turned-gradients`, `w1-clip-masks`) launched about 00:35 PT, after the captures (`pre-launch-oracles/`).

## Local one-task sessions

- Browser ladder #1 `browser-loaded-clicks`: brief `browser-loaded-clicks-prompt.md`; launched 00:29 PT.
